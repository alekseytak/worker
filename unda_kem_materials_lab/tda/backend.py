from __future__ import annotations

import logging
import csv
import json
import os
from dataclasses import dataclass
from typing import Any, Dict, List, Literal, Optional, Tuple

import numpy as np

logger = logging.getLogger(__name__)

# Cache path for TDA pivot results. Configurable via TDA_PIVOT_CACHE_PATH env var.
TDA_PIVOT_CACHE_PATH = os.environ.get(
    "TDA_PIVOT_CACHE_PATH",
    "data/stable/tda_6500_pivot.csv",
)

TdaBackendName = Literal["ripser_cpu", "ripser_gpu", "placeholder"]


def _resolve_backend(backend: str) -> str:
    """Resolve a backend alias to a canonical name.

    Acceptable values:
      - ``"ripser"`` → ``"ripser_cpu"`` (alias)
      - ``"ripser_cpu"`` → ``"ripser_cpu"`` (canonical)
      - ``"ripser_gpu"`` → ``"ripser_gpu"`` (if cupy is available) or ``"ripser_cpu"`` (fallback)
      - ``"placeholder"`` → ``"placeholder"`` (deterministic stub)

    Any other value raises ``ValueError``.
    """
    if backend == "ripser":
        return "ripser_cpu"
    if backend == "ripser_gpu":
        try:
            import cupy  # noqa: F401
            return "ripser_gpu"
        except ImportError:
            logger.warning(
                "ripser_gpu requested but cupy is not installed. "
                "Falling back to ripser_cpu."
            )
            return "ripser_cpu"
    # Acceptable values: "ripser", "ripser_cpu", "ripser_gpu", "placeholder"
    if backend in ("ripser_cpu", "placeholder"):
        return backend
    raise ValueError(f"Unknown backend: {backend!r}")


@dataclass(frozen=True)
class TdaBackendResult:
    specVersion: str
    backend: str
    max_radius: float
    max_dimension: int
    pointsCount: int
    betti0: int
    betti1: int
    betti2: int
    persistencePairs: List[Dict[str, Any]]
    bettiProfile: Dict[int, List[int]]
    stableHoleFeatures: Dict[str, float]





_CACHE_FIELDNAMES = [
    "material_id",
    "geometry_mode",
    "n_points",
    "backend",
    "betti0",
    "betti1",
    "betti2",
    "stableHoleFeatures",
    "persistencePairs",
]


def _read_cache_rows(cache_path: str) -> List[Dict[str, str]]:
    if not os.path.exists(cache_path):
        return []
    try:
        with open(cache_path, "r", newline="") as f:
            reader = csv.DictReader(f)
            return list(reader)
    except Exception:
        return []


def _write_cache_rows(cache_path: str, rows: List[Dict[str, str]]) -> None:
    dir_name = os.path.dirname(cache_path)
    if dir_name:
        os.makedirs(dir_name, exist_ok=True)
    with open(cache_path, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=_CACHE_FIELDNAMES)
        writer.writeheader()
        for row in rows:
            writer.writerow(row)


def _find_cache_entry(
    cache_path: str,
    material_id: Optional[str],
    geometry_mode: str,
    n_points: int,
    backend: str,
) -> Optional[Dict[str, str]]:
    rows = _read_cache_rows(cache_path)
    mid = material_id if material_id is not None else ""
    for row in rows:
        if (
            row.get("material_id", "") == mid
            and row.get("geometry_mode", "") == geometry_mode
            and row.get("n_points", "") == str(n_points)
            and row.get("backend", "") == backend
        ):
            return row
    return None


def _append_cache_entry(
    cache_path: str,
    material_id: Optional[str],
    geometry_mode: str,
    n_points: int,
    backend: str,
    result: TdaBackendResult,
) -> None:
    rows = _read_cache_rows(cache_path)
    mid = material_id if material_id is not None else ""
    rows.append(
        {
            "material_id": mid,
            "geometry_mode": geometry_mode,
            "n_points": str(n_points),
            "backend": backend,
            "betti0": str(result.betti0),
            "betti1": str(result.betti1),
            "betti2": str(result.betti2),
            "stableHoleFeatures": json.dumps(result.stableHoleFeatures),
            "persistencePairs": json.dumps(result.persistencePairs),
        }
    )
    _write_cache_rows(cache_path, rows)


def invalidate_cache(
    material_id: Optional[str] = None,
    geometry_mode: Optional[str] = None,
    n_points: Optional[int] = None,
    backend: Optional[str] = None,
) -> None:
    """Remove cache entries matching the given filters.

    Parameters
    ----------
    material_id : str, optional
        Material ID to invalidate.
    geometry_mode : str, optional
        Geometry mode to invalidate.
    n_points : int, optional
        Number of points to invalidate.
    backend : str, optional
        Backend name to invalidate.
    """
    cache_path = TDA_PIVOT_CACHE_PATH
    rows = _read_cache_rows(cache_path)
    filtered: List[Dict[str, str]] = []
    for row in rows:
        match = True
        if material_id is not None and row.get("material_id", "") != material_id:
            match = False
        if geometry_mode is not None and row.get("geometry_mode", "") != geometry_mode:
            match = False
        if n_points is not None and row.get("n_points", "") != str(n_points):
            match = False
        if backend is not None and row.get("backend", "") != backend:
            match = False
        if match:
            filtered.append(row)
    if len(filtered) != len(rows):
        _write_cache_rows(cache_path, filtered)


def run_tda_backend(
    *,
    points: Optional[np.ndarray] = None,
    z_m: Optional[np.ndarray] = None,
    max_radius: float,
    max_dimension: int,
    backend: TdaBackendName = "placeholder",
    geometry_mode: Literal["simple", "montecarlo", "ulam"] = "simple",
    num_points: int = 64,
    random_seed: Optional[int] = None,
    material_id: Optional[str] = None,
    cache_path: str = TDA_PIVOT_CACHE_PATH,
    cache_lookup: bool = False,
) -> TdaBackendResult:
    """Run TDA backend computation with optional caching.

    Parameters
    ----------
    points : np.ndarray, optional
        Pre-computed point cloud (n_points, dim).
    z_m : np.ndarray, optional
        Material embedding vector used to generate point cloud.
    max_radius : float
        Maximum radius for persistence computation.
    max_dimension : int
        Maximum homology dimension.
    backend : str
        TDA backend name: ``ripser_cpu``, ``ripser_gpu``, or ``placeholder``.
    geometry_mode : str
        Geometry generation mode: ``simple``, ``montecarlo``, or ``ulam``.
    num_points : int
        Number of points in the generated point cloud.
    random_seed : int, optional
        Random seed for point cloud generation.
    material_id : str, optional
        Material identifier for cache lookup/entry.
    cache_path : str, optional
        Path to the CSV cache file. Defaults to TDA_PIVOT_CACHE_PATH env var
        or ``data/stable/tda_6500_pivot.csv``.
        Cache keys: (material_id, geometry_mode, n_points, backend).
        TODO: Replace CSV with Parquet/SQLite/JSONL for larger datasets.
    cache_lookup : bool
        If ``True``, check cache before computing and store result after.

    Returns
    -------
    TdaBackendResult
        Persistence diagram, Betti profile, and stable hole features.
    """
    backend = _resolve_backend(backend)  # type: ignore[assignment]

    if cache_lookup:
        cached = _find_cache_entry(
            cache_path, material_id, geometry_mode, num_points, backend
        )
        if cached is not None:
            return TdaBackendResult(
                specVersion="materials_lab.tda.v0",
                backend=backend,
                max_radius=max_radius,
                max_dimension=max_dimension,
                pointsCount=num_points,
                betti0=int(cached["betti0"]),
                betti1=int(cached["betti1"]),
                betti2=int(cached["betti2"]),
                persistencePairs=json.loads(cached["persistencePairs"]),
                bettiProfile={},
                stableHoleFeatures=json.loads(cached["stableHoleFeatures"]),
            )

    if points is None:
        if z_m is None:
            raise ValueError("Either `points` or `z_m` must be provided.")
        from unda_kem_materials_lab.tda.geometry import generate_point_cloud_from_z

        pts = generate_point_cloud_from_z(
            z_m,
            mode=geometry_mode,
            num_points=num_points,
            random_seed=random_seed,
        )
    else:
        pts = points

    pts = np.asarray(pts, dtype=float)
    if pts.ndim != 2:
        raise ValueError(f"points must have shape (n_points, dim), got {pts.shape}")
    if pts.shape[0] == 0:
        raise ValueError("points must contain at least 1 point")

    if backend == "placeholder":
        from unda_kem_materials_lab.tda.betti import (
            compute_betti_profile,
            compute_persistence_diagrams,
            extract_stable_hole_features,
        )

        diagrams = compute_persistence_diagrams(
            pts, max_radius=max_radius, max_dimension=max_dimension
        )
        # Convert PersistenceDiagram objects to raw (birth, death) pairs
        # so compute_betti_profile works with both placeholder and ripser output.
        raw_pairs: Dict[int, List[Tuple[float, float]]] = {
            int(k): [(float(b), float(d)) for b, d in diag.intervals]
            for k, diag in diagrams.items()
        }
        betti = compute_betti_profile(raw_pairs)
        features = extract_stable_hole_features(betti)

        persistencePairs: List[Dict[str, Any]] = []
        for k, diag in diagrams.items():
            for birth, death in diag.intervals:
                persistencePairs.append(
                    {"dim": int(k), "birth": float(birth), "death": float(death)}
                )

        betti0 = int(betti.get(0, [0])[-1]) if betti.get(0) else 0
        betti1 = int(betti.get(1, [0])[-1]) if betti.get(1) else 0
        betti2 = int(betti.get(2, [0])[-1]) if betti.get(2) else 0

        result = TdaBackendResult(
            specVersion="materials_lab.tda.v0",
            backend="placeholder",
            max_radius=float(max_radius),
            max_dimension=int(max_dimension),
            pointsCount=int(pts.shape[0]),
            betti0=betti0,
            betti1=betti1,
            betti2=betti2,
            persistencePairs=persistencePairs,
            bettiProfile={int(k): list(map(int, v)) for k, v in betti.items()},
            stableHoleFeatures=features,
        )

        if cache_lookup:
            _append_cache_entry(
                cache_path, material_id, geometry_mode, num_points, backend, result
            )

        return result

    if backend == "ripser_cpu":
        try:
            from ripser import ripser  # type: ignore
        except Exception as e:  # pragma: no cover
            raise RuntimeError(
                "TDA backend 'ripser_cpu' selected but ripser is not installed. "
                "Install it (e.g. `pip install ripser`) or use --tda-backend placeholder."
            ) from e

        thresh = float(max_radius)
        dgms = ripser(pts, maxdim=int(max_dimension), thresh=thresh)["dgms"]

        persistencePairs: List[Dict[str, Any]] = []
        pairs_by_dim: Dict[int, List[Tuple[float, float]]] = {}

        for dim, dgm in enumerate(dgms):
            arr = (
                np.asarray(dgm, dtype=float)
                if dgm is not None
                else np.zeros((0, 2), dtype=float)
            )
            pairs: List[Tuple[float, float]] = []
            for birth, death in arr:
                birth_f = float(birth)
                death_f = float(death) if np.isfinite(death) else float(max_radius)
                pairs.append((birth_f, death_f))
                persistencePairs.append(
                    {"dim": int(dim), "birth": birth_f, "death": death_f}
                )
            pairs_by_dim[int(dim)] = pairs

        from unda_kem_materials_lab.tda.betti import (
            compute_betti_profile,
            extract_stable_hole_features,
        )

        betti = compute_betti_profile(pairs_by_dim)

        features = extract_stable_hole_features(betti)

        betti0 = int(betti.get(0, [0])[-1]) if betti.get(0) else 0
        betti1 = int(betti.get(1, [0])[-1]) if betti.get(1) else 0
        betti2 = int(betti.get(2, [0])[-1]) if betti.get(2) else 0

        result = TdaBackendResult(
            specVersion="materials_lab.tda.v0",
            backend="ripser_cpu",
            max_radius=float(max_radius),
            max_dimension=int(max_dimension),
            pointsCount=int(pts.shape[0]),
            betti0=betti0,
            betti1=betti1,
            betti2=betti2,
            persistencePairs=persistencePairs,
            bettiProfile={int(k): list(map(int, v)) for k, v in betti.items()},
            stableHoleFeatures=features,
        )

        if cache_lookup:
            _append_cache_entry(
                cache_path, material_id, geometry_mode, num_points, backend, result
            )

        return result

    raise ValueError(f"Unknown tda backend: {backend}")