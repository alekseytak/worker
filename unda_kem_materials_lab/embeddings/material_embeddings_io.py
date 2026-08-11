from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Tuple, Union

import numpy as np
import pandas as pd


@dataclass(frozen=True)
class MaterialEmbeddingRecord:
    material_id: str
    source_db: str
    s_flat: float
    z_m: np.ndarray
    tags: Dict[str, Any]


def _require_columns(df: pd.DataFrame, required: Iterable[str]) -> None:
    missing = [c for c in required if c not in df.columns]
    if missing:
        raise ValueError(f"Missing required columns: {missing}. Found: {list(df.columns)}")


def _parse_zm_cell(v: Any) -> np.ndarray:
    """
    Accepts:
      - numpy array
      - list of numbers
      - string like "[0.1, 0.2, ...]"
    """
    if isinstance(v, np.ndarray):
        return v.astype(float)
    if isinstance(v, (list, tuple)):
        return np.asarray(v, dtype=float)

    if isinstance(v, str):
        s = v.strip()
        # try to interpret a python-like list
        if (s.startswith("[") and s.endswith("]")) or (s.startswith("(") and s.endswith(")")):
            try:
                # safe-ish for numeric lists
                import ast

                parsed = ast.literal_eval(s)
                return np.asarray(parsed, dtype=float)
            except Exception as e:
                raise ValueError(f"Failed to parse z_M string: {v!r}") from e

    raise ValueError(f"Unsupported z_M cell type: {type(v)}")


def load_material_embeddings(
    path: Optional[Union[str, Path]] = None,
    *,
    dataframe: Optional[pd.DataFrame] = None,
) -> List[MaterialEmbeddingRecord]:
    """
    Load embeddings from a CSV/parquet into a unified list of records.

    Expected schema (minimal):
      - material_id (string-like)
      - source_db (string-like)
      - S_flat (numeric)
      - z_M (vector per row) OR z_m_dim_0..N columns

    Notes:
    - If `path` is a parquet file but parquet deps are missing, this function raises
      a clear error message (graceful fallback).
    - If `path` is None and `dataframe` is None -> returns [].
    """
    if path is None and dataframe is None:
        return []

    if dataframe is None:
        p = Path(path)  # type: ignore[arg-type]
        if not p.exists():
            raise FileNotFoundError(f"Embeddings file not found: {p}")
        suffix = p.suffix.lower()

        if suffix in [".parquet", ".pq"]:
            try:
                df = pd.read_parquet(p)
            except Exception as e:
                raise RuntimeError(
                    "Failed to read parquet. Install parquet engine support for pandas "
                    "(e.g. 'pyarrow' or 'fastparquet') or convert to CSV. "
                    f"Original error: {e}"
                ) from e
        else:
            # default to CSV
            df = pd.read_csv(p)
    else:
        df = dataframe

    if df is None or len(df) == 0:
        raise ValueError("Embeddings dataset is empty.")

    # Required columns: either z_M column or expanded dims.
    required_base = ["material_id", "source_db"]
    _require_columns(df, required_base)

    # S_flat can be named differently in different data sources
    s_flat_col = None
    for candidate in ["S_flat", "s_flat_original", "flatness_score"]:
        if candidate in df.columns:
            s_flat_col = candidate
            break
    if s_flat_col is None:
        raise ValueError(f"Missing flatness score column. Found: {list(df.columns)}")

    # Handle z_M column (standard format)
    if "z_M" in df.columns:
        needed = required_base + ["S_flat", "z_M"]
        _require_columns(df, needed)

        records: List[MaterialEmbeddingRecord] = []
        for row in df.itertuples(index=False):
            # collect tags if present
            r_tags: Dict[str, Any] = {}
            if "tags" in df.columns:
                cell = getattr(row, "tags")
                if isinstance(cell, dict):
                    r_tags = dict(cell)
                else:
                    r_tags = {}

            z_m = _parse_zm_cell(getattr(row, "z_M"))
            if z_m.size == 0:
                raise ValueError(f"Empty z_M vector for material_id={getattr(row,'material_id')!r}")

            records.append(
                MaterialEmbeddingRecord(
                    material_id=str(getattr(row, "material_id")),
                    source_db=str(getattr(row, "source_db")),
                    s_flat=float(getattr(row, "S_flat")),
                    z_m=z_m,
                    tags=r_tags,
                )
            )
        return records

    # Handle z_M_parsed column (TDA materials CSV format)
    if "z_M_parsed" in df.columns:
        # TDA CSV uses s_flat_original or flatness_score instead of S_flat
        s_flat_col = "S_flat" if "S_flat" in df.columns else ("s_flat_original" if "s_flat_original" in df.columns else "flatness_score")
        needed = required_base + [s_flat_col, "z_M_parsed"]
        _require_columns(df, needed)

        records = []
        for row in df.itertuples(index=False):
            r_tags: Dict[str, Any] = {}
            if "hidden_sc_candidate" in df.columns:
                val = getattr(row, "hidden_sc_candidate")
                if pd.notna(val):
                    r_tags["hidden_sc_candidate"] = int(val)
            if "hidden_sc_note" in df.columns:
                val = getattr(row, "hidden_sc_note")
                if pd.notna(val) and str(val).strip():
                    r_tags["hidden_sc_note"] = str(val)

            z_m = _parse_zm_cell(getattr(row, "z_M_parsed"))
            if z_m.size == 0:
                continue

            records.append(
                MaterialEmbeddingRecord(
                    material_id=str(getattr(row, "material_id")),
                    source_db=str(getattr(row, "source_db")) if "source_db" in df.columns else "tda_6500",
                    s_flat=float(getattr(row, s_flat_col)),
                    z_m=z_m,
                    tags=r_tags,
                )
            )
        return records

    # Expanded dimensions fallback: z_m_dim_0..N
    dim_cols = [c for c in df.columns if c.startswith("z_m_dim_")]
    if not dim_cols:
        raise ValueError(
            "Missing z_M vector column and no expanded columns found with prefix 'z_m_dim_'. "
            f"Found columns: {list(df.columns)}"
        )

    # sort by index
    def _idx(c: str) -> int:
        return int(c.split("_")[-1])

    dim_cols = sorted(dim_cols, key=_idx)
    records = []
    _require_columns(df, required_base + ["S_flat"] + dim_cols)

    for row in df.itertuples(index=False):
        r_tags: Dict[str, Any] = {}
        z_m = np.asarray([float(getattr(row, c)) for c in dim_cols], dtype=float)
        if z_m.size == 0:
            raise ValueError(f"Empty z_M vector built from expanded columns for material_id={getattr(row,'material_id')!r}")

        records.append(
            MaterialEmbeddingRecord(
                material_id=str(getattr(row, "material_id")),
                source_db=str(getattr(row, "source_db")),
                s_flat=float(getattr(row, "S_flat")),
                z_m=z_m,
                tags=r_tags,
            )
        )
    return records


def material_embeddings_to_dataframe(
    records: List[MaterialEmbeddingRecord],
    *,
    include_tags_columns: bool = False,
) -> pd.DataFrame:
    """
    Helper to convert records back to a DataFrame.
    """
    rows: List[Dict[str, Any]] = []
    for r in records:
        rows.append(
            {
                "material_id": r.material_id,
                "source_db": r.source_db,
                "S_flat": float(r.s_flat),
                "z_M": r.z_m.tolist(),
            }
        )

        if include_tags_columns and r.tags:
            for k, v in r.tags.items():
                # flatten tags
                rows[-1][k] = v

    return pd.DataFrame(rows)


def load_tda_embeddings(
    tda_csv_path: Union[str, Path] = None,
    stable_csv_path: Union[str, Path] = None,
    *,
    dataframe: Optional[pd.DataFrame] = None,
) -> List[MaterialEmbeddingRecord]:
    """
    Load embeddings from the TDA materials CSV (Phase B data IO).

    Reads the TDA 6500 materials CSV (with hidden SC labels) and the
    stable TDA materials CSV (with 30 canonical features), merges them,
    and returns a list of MaterialEmbeddingRecord objects.

    Expected columns in tda_csv_path:
      - material_id, source_db, s_flat_original, flatness_score,
        binary_flat, space_group, formula, z_M_parsed, hidden_sc_candidate, hidden_sc_note

    Expected columns in stable_csv_path:
      - material_id, formula, dataset, space_group, sublattice_element,
        flatness_score, binary_flat, TSNE1, TSNE2, TSNE3,
        global_H0_count..ulam_H1_sum_persistence, z_M

    Args:
        tda_csv_path: Path to tda_6500_materials_with_hidden_sc.csv
        stable_csv_path: Path to tda_6500_materials.csv
        dataframe: Optional pre-loaded DataFrame (for testing)

    Returns:
        List of MaterialEmbeddingRecord objects.
    """
    if dataframe is not None:
        df = dataframe
    else:
        tda_path = Path(tda_csv_path) if tda_csv_path else None
        stable_path = Path(stable_csv_path) if stable_csv_path else None

        # Try to find the CSV files relative to the package
        if tda_path is None:
            tda_path = Path(__file__).resolve().parent.parent.parent / "data" / "stable" / "tda_6500_materials_with_hidden_sc.csv"
        if stable_path is None:
            stable_path = Path(__file__).resolve().parent.parent.parent / "data" / "stable" / "tda_6500_materials.csv"

        if not tda_path.exists():
            raise FileNotFoundError(f"TDA embeddings file not found: {tda_path}")
        if not stable_path.exists():
            raise FileNotFoundError(f"Stable TDA materials file not found: {stable_path}")

        tda_df = pd.read_csv(tda_path)
        stable_df = pd.read_csv(stable_path)

        # Merge on material_id
        df = stable_df.merge(
            tda_df[["material_id", "hidden_sc_candidate", "hidden_sc_note"]],
            on="material_id",
            how="left",
        )

    if df is None or len(df) == 0:
        raise ValueError("TDA embeddings dataset is empty.")

    # Build records from the merged DataFrame
    records: List[MaterialEmbeddingRecord] = []
    for row in df.itertuples(index=False):
        # Parse z_M from either z_M column (stable) or z_M_parsed column (tda)
        z_m = None
        if "z_M" in df.columns:
            z_m = _parse_zm_cell(getattr(row, "z_M"))
        elif "z_M_parsed" in df.columns:
            z_m = _parse_zm_cell(getattr(row, "z_M_parsed"))

        if z_m is None or z_m.size == 0:
            continue  # Skip rows without z_M

        # Use flatness_score or s_flat_original as S_flat
        s_flat = None
        if "S_flat" in df.columns:
            s_flat = float(getattr(row, "S_flat"))
        elif "s_flat_original" in df.columns:
            s_flat = float(getattr(row, "s_flat_original"))
        elif "flatness_score" in df.columns:
            s_flat = float(getattr(row, "flatness_score"))

        if s_flat is None:
            continue  # Skip rows without flatness score

        # Collect tags
        r_tags: Dict[str, Any] = {}
        if "hidden_sc_candidate" in df.columns:
            r_tags["hidden_sc_candidate"] = int(getattr(row, "hidden_sc_candidate")) if pd.notna(getattr(row, "hidden_sc_candidate")) else 0
        if "hidden_sc_note" in df.columns:
            note = getattr(row, "hidden_sc_note")
            if pd.notna(note) and str(note).strip():
                r_tags["hidden_sc_note"] = str(note)

        records.append(
            MaterialEmbeddingRecord(
                material_id=str(getattr(row, "material_id")),
                source_db=str(getattr(row, "source_db")) if "source_db" in df.columns else "tda_6500",
                s_flat=s_flat,
                z_m=z_m,
                tags=r_tags,
            )
        )

    return records

