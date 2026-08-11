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

    if "S_flat" not in df.columns:
        raise ValueError(f"Missing required column: S_flat. Found: {list(df.columns)}")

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
