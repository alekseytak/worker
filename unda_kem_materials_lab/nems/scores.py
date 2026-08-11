from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, Iterable, List, Mapping, Optional, Sequence, Tuple

import numpy as np


def _normalize_1d(x: np.ndarray, eps: float = 1e-12) -> np.ndarray:
    """
    Min-max normalize to [0,1] with deterministic fallback for constant arrays.
    """
    x = np.asarray(x, dtype=float)
    if x.size == 0:
        return x
    xmin = float(np.min(x))
    xmax = float(np.max(x))
    if abs(xmax - xmin) < eps:
        return np.zeros_like(x)
    return (x - xmin) / (xmax - xmin)


def _extract_betti_placeholder_feature(betti_features: Optional[Mapping[str, Any]]) -> float:
    """
    Converts placeholder betti heuristic features into a single scalar in [0,1]-ish range.
    """
    if not betti_features:
        return 0.0
    beta1_occ = float(betti_features.get("beta1_occupancy", 0.0))
    beta1_peak = float(betti_features.get("beta1_peakiness", 0.0))
    # Weighted but deterministic squash.
    raw = 0.65 * beta1_occ + 0.35 * beta1_peak
    return float(np.clip(raw, 0.0, 1.0))


def _extract_kem_placeholder_feature(kem_features: Optional[Mapping[str, Any]]) -> float:
    """
    Placeholder coherence/decogerence feature.

    For Phase A/B we don't have the real DeCogerencSignature signal yet.
    """
    if not kem_features:
        return 0.0
    # If user passes a precomputed scalar, use it; else fall back.
    v = kem_features.get("S_kem_decogerenc")
    if v is None:
        return 0.0
    return float(np.clip(float(v), 0.0, 1.0))


def _extract_t2_placeholder_feature(s_t2: Optional[float]) -> float:
    """
    Placeholder for S_T2(M). Deterministic and bounded.
    """
    if s_t2 is None:
        return 0.0
    return float(np.clip(float(s_t2), 0.0, 1.0))


@dataclass(frozen=True)
class NEMSScores:
    material_id: str
    source_db: str
    s_flat: float
    s_betti: float
    s_t2: float
    s_kem_decogerenc: float
    nems: float


def compute_nems_for_all_materials(
    materials: Sequence[Mapping[str, Any]],
    *,
    weights: Tuple[float, float, float, float] = (0.45, 0.35, 0.10, 0.10),
    assume_s_flat_scaled_01: bool = True,
    global_s_flat_min: Optional[float] = None,
    global_s_flat_max: Optional[float] = None,
) -> List[NEMSScores]:
    """
    Compute placeholder NEMS scores.

    Expected input material dict keys (minimal):
      - material_id
      - source_db
      - S_flat
    Optional:
      - betti_features: dict with keys from betti.extract_stable_hole_features()
      - S_T2 or t2_feature
      - kem_features: dict with S_kem_decogerenc

    Normalization of S_flat (choose one):

    1. **Default (assume_s_flat_scaled_01=True, recommended):**
       S_flat is assumed to be in [0, 1] range already (e.g., from flatness CNN).
       Values are clipped to [0, 1]. **This is stable** — adding new materials
       does not change existing scores.

    2. **assume_s_flat_scaled_01=False with global_s_flat_min/max:**
       Uses fixed global min/max for min-max normalization.
       Adding new materials does not change existing scores, because
       the normalization range is fixed.

    3. **assume_s_flat_scaled_01=False with global_s_flat_min/max=None (legacy):**
       Uses dataset-dependent min-max normalization via _normalize_1d().
       **WARNING:** This is unstable — adding a new material with an
       extreme S_flat value will change all existing scores. This mode
       is kept only for backward compatibility.

    Returns deterministic list of NEMSScores.
    """
    if not materials:
        return []

    w1, w2, w3, w4 = weights
    wsum = float(w1 + w2 + w3 + w4)
    if wsum <= 0:
        raise ValueError("weights must sum to a positive number")
    w1, w2, w3, w4 = (w1 / wsum, w2 / wsum, w3 / wsum, w4 / wsum)

    # Build arrays for normalization of S_flat.
    s_flat_arr = np.asarray([float(m.get("S_flat", 0.0)) for m in materials], dtype=float)

    if assume_s_flat_scaled_01:
        # Stable mode: S_flat is already in [0,1], just clip.
        s_flat_scaled = np.clip(s_flat_arr, 0.0, 1.0)
    elif global_s_flat_min is not None and global_s_flat_max is not None:
        # Stable mode: fixed global range for min-max normalization.
        denom = float(global_s_flat_max - global_s_flat_min)
        if abs(denom) < 1e-12:
            s_flat_scaled = np.zeros_like(s_flat_arr)
        else:
            s_flat_scaled = (s_flat_arr - float(global_s_flat_min)) / denom
        s_flat_scaled = np.clip(s_flat_scaled, 0.0, 1.0)
    else:
        # Legacy unstable mode: dataset-dependent min-max.
        # WARNING: this changes when new materials are added.
        s_flat_scaled = _normalize_1d(s_flat_arr)

    out: List[NEMSScores] = []
    for i, m in enumerate(materials):
        material_id = str(m.get("material_id", f"material_{i}"))
        source_db = str(m.get("source_db", "unknown"))

        s_flat = float(s_flat_arr[i])
        s_flat_scaled_i = float(s_flat_scaled[i])

        betti_features = m.get("betti_features")
        s_betti = _extract_betti_placeholder_feature(betti_features)

        s_t2 = _extract_t2_placeholder_feature(
            s_t2=m.get("S_T2", m.get("t2_feature", None))  # deterministic fallback
        )

        kem_features = m.get("kem_features")
        s_kem_decogerenc = _extract_kem_placeholder_feature(kem_features)

        nems = (
            w1 * s_flat_scaled_i
            + w2 * s_betti
            + w3 * s_t2
            + w4 * s_kem_decogerenc
        )
        nems = float(np.clip(nems, 0.0, 1.0))

        out.append(
            NEMSScores(
                material_id=material_id,
                source_db=source_db,
                s_flat=s_flat,
                s_betti=float(np.clip(s_betti, 0.0, 1.0)),
                s_t2=float(np.clip(s_t2, 0.0, 1.0)),
                s_kem_decogerenc=float(np.clip(s_kem_decogerenc, 0.0, 1.0)),
                nems=nems,
            )
        )

    return out


def sort_materials_by_nems(scores: Sequence[NEMSScores], *, descending: bool = True) -> List[NEMSScores]:
    """Sort materials by NEMS score.

    Args:
        scores: Sequence of NEMSScores namedtuples.
        descending: If True (default), highest NEMS first.

    Returns:
        New sorted list of NEMSScores.
    """
    return sorted(scores, key=lambda s: s.nems, reverse=descending)
