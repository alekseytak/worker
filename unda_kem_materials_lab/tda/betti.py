from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, List, Sequence, Tuple

import numpy as np


@dataclass(frozen=True)
class VRComplexSummary:
    """
    Placeholder summary for a Vietoris–Rips complex.

    In Phase A we avoid heavy TDA dependencies. This structure is meant to
    be replaced by a real VR complex representation later.
    """

    n_points: int
    max_radius: float
    max_dimension: int
    point_cloud_stats: Dict[str, float]


def compute_vr_complex(
    points: np.ndarray,
    max_radius: float = 1.0,
    max_dimension: int = 2,
) -> VRComplexSummary:
    """
    Deterministic placeholder for VR complex construction.

    Parameters
    ----------
    points:
        Array of shape (n_points, dim).
    max_radius:
        Placeholder parameter (not used for real complex building yet).
    max_dimension:
        Placeholder parameter.

    Returns
    -------
    VRComplexSummary
    """
    pts = np.asarray(points, dtype=float)
    if pts.ndim != 2:
        raise ValueError(f"points must have shape (n_points, dim), got {pts.shape}")
    if pts.shape[0] == 0:
        raise ValueError("points must contain at least 1 point")

    # Simple deterministic stats
    # (Used later to seed synthetic persistence.)
    mean = float(np.mean(pts))
    std = float(np.std(pts))
    mins = np.min(pts, axis=0)
    maxs = np.max(pts, axis=0)
    span = float(np.mean(maxs - mins))

    return VRComplexSummary(
        n_points=int(pts.shape[0]),
        max_radius=float(max_radius),
        max_dimension=int(max_dimension),
        point_cloud_stats={
            "mean": mean,
            "std": std,
            "span": span,
        },
    )


@dataclass(frozen=True)
class PersistenceDiagram:
    """
    Persistence diagram placeholder.

    Each diagram is represented as a list of (birth, death) pairs.
    For k=0,1,2 we expect diagrams[k] to be a list of pairs.
    """

    k: int
    intervals: List[Tuple[float, float]]


def compute_persistence_diagrams(
    points: np.ndarray,
    max_radius: float = 1.0,
    max_dimension: int = 2,
) -> Dict[int, PersistenceDiagram]:
    """
    Deterministic placeholder for persistence diagrams.

    We create synthetic (birth, death) intervals using simple point-cloud
    statistics so downstream code can already be wired and unit-tested.

    Returns
    -------
    Dict[int, PersistenceDiagram] for k in {0,1,2} (bounded by max_dimension).
    """
    summary = compute_vr_complex(points, max_radius=max_radius, max_dimension=max_dimension)
    stats = summary.point_cloud_stats

    # Deterministic "seed" from stats (no randomness).
    seed = abs(stats["mean"]) + 2.0 * abs(stats["std"]) + 3.0 * abs(stats["span"])
    base = float(seed) / (float(summary.n_points) + 1.0)

    diagrams: Dict[int, PersistenceDiagram] = {}
    upper = float(max_radius) if max_radius > 0 else 1.0

    for k in range(0, max_dimension + 1):
        n_intervals = {0: 3, 1: 2, 2: 1}.get(k, 1)
        intervals: List[Tuple[float, float]] = []
        for i in range(n_intervals):
            birth = base * (k + 1) * (i + 1)
            # Ensure death >= birth and bounded by max_radius-ish range
            # while keeping deterministic spread.
            width = (0.15 + 0.05 * (k + 1)) * (i + 1) * (1.0 + 0.1 * k)
            death = min(upper, birth + width + 0.01 * seed)
            if death < birth:
                death = birth

            intervals.append((float(birth), float(death)))

        diagrams[k] = PersistenceDiagram(k=k, intervals=intervals)

    return diagrams


def compute_betti_profile(
    persistence_pairs: Dict[int, List[Tuple[float, float]]],
    epsilons: Sequence[float] | None = None,
) -> Dict[int, List[int]]:
    """
    Compute Betti profiles β_k(ε) from persistence pairs.

    Parameters
    ----------
    persistence_pairs:
        Dict mapping homology dimension k to a list of (birth, death)
        intervals. Accepts raw output from ripser (``dgms``) or
        placeholder ``PersistenceDiagram.intervals``.
    epsilons:
        Grid of epsilon values. Default: linspace(0, 1, 25).

    Returns
    -------
    Dict[int, List[int]]: {k: betti_curve}
    """
    if epsilons is None:
        eps = np.linspace(0.0, 1.0, 25)
    else:
        eps = np.asarray(list(epsilons), dtype=float)

    betti: Dict[int, List[int]] = {}
    for k, intervals in persistence_pairs.items():
        curve: List[int] = []
        for e in eps:
            count = 0
            for birth, death in intervals:
                if birth <= e < death:
                    count += 1
            curve.append(int(count))
        betti[k] = curve

    return betti


def extract_stable_hole_features(betti_profile: Dict[int, List[int]]) -> Dict[str, float]:
    """
    Feature extraction for the 'stable holes' heuristic.

    Reward stable β1 intervals: here approximated by measuring how many
    epsilon points have β1 > 0, and penalize highly spiky profiles.

    Returns
    -------
    Dict[str, float] with keys:
      - beta1_occupancy
      - beta1_peakiness
    """
    beta1 = betti_profile.get(1)
    if not beta1:
        return {"beta1_occupancy": 0.0, "beta1_peakiness": 0.0}

    arr = np.asarray(beta1, dtype=float)
    occupancy = float(np.mean(arr > 0.0))  # fraction of eps with at least one hole
    # Peakiness: normalized L1 relative to max count
    maxv = float(np.max(arr)) if len(arr) else 0.0
    if maxv <= 0:
        peakiness = 0.0
    else:
        peakiness = float(np.sum(arr) / (len(arr) * maxv))

    return {"beta1_occupancy": occupancy, "beta1_peakiness": peakiness}
