from __future__ import annotations

"""
Phase C: Flatness KPI computation.

**This module is currently a stub.** The flatness KPI is NOT a physically
exact Stotal computation. It uses approximate/physics-inspired formulas and
deterministic hash-based stubs for demonstration and testing purposes only.
Do NOT use these values for scientific conclusions or production evaluation.
"""

from dataclasses import dataclass
from typing import Any, Dict, Iterable, List, Mapping, Optional, Sequence

import numpy as np


@dataclass(frozen=True)
class FlatnessKPI:
    structureId: str
    kagomeFlag: bool
    flatnessScoreApprox: float
    specVersion: str
    notes: str


def _flatness_stub_hash_based(structure_id: str, kagome_flag: bool) -> float:
    """
    Artificial deterministic hash-based generator for flatness KPI demonstrations.

    WARNING: This is a **stub**, NOT a physical model. It should NOT be used
    for scientific conclusions or production evaluation.

    This function is an artificial deterministic generator that produces
    reproducible float values in [0, 1] by hashing the structure_id string.
    It exists solely for demonstration and testing purposes.

    Known limitation of the hash-based approach:
    - Two structurally similar materials with different IDs will get different
      flatness values, even though their physical properties may be nearly
      identical. This is an inherent limitation of the hash-based approach and
      does not reflect any real physical difference between the materials.
    """
    h = 0
    for ch in structure_id:
        h = (h * 31 + ord(ch)) % 10_000_019
    base = (h % 10_000) / 10_000.0
    boost = 0.06 if kagome_flag else 0.0
    return float(np.clip(base + boost, 0.0, 1.0))


def _cos_transform_like_threshold(x: float, *, threshold: float = 0.3) -> float:
    """
    Deterministic "cosine transform" inspired by the task requirement.

    We want:
      - low bandwidthApprox => high score
      - high bandwidthApprox => low score
    without pulling exact Wang et al. formulas.

    Mapping:
      - normalize by threshold: t = x / threshold
      - score = cos( clamp(t, 0, 2) * pi/2 ) shifted to [0,1]
    """
    x = float(x)
    if not np.isfinite(x):
        raise ValueError(f"bandwidthApprox must be finite, got {x!r}")

    if threshold <= 0:
        raise ValueError("threshold must be > 0")

    t = x / float(threshold)  # ~1 around the threshold
    t = float(np.clip(t, 0.0, 2.0))
    # t=0 -> cos(0)=1, t=1 -> cos(pi/2)=0, t=2 -> cos(pi)= -1 => clamp to [0,1]
    raw = float(np.cos(t * (np.pi / 2.0)))
    return float(np.clip((raw + 1.0) / 2.0, 0.0, 1.0))


def _normalized_dos_peak(dos_peak: float) -> float:
    """
    Simple deterministic normalization of DOS peak proxy.

    Assumption:
      - higher dosPeakApprox => flatter => higher DOS score

    Mapping:
      S_DOS = dosPeak / (dosPeak + C)
    with fixed C for stability.
    """
    dos_peak = float(dos_peak)
    if not np.isfinite(dos_peak):
        raise ValueError(f"dosPeakApprox must be finite, got {dos_peak!r}")
    if dos_peak < 0:
        # DOS peak proxy should not be negative; keep deterministic behavior
        dos_peak = 0.0
    C = 1.0  # fixed scale; keeps output in a stable range
    return float(np.clip(dos_peak / (dos_peak + C), 0.0, 1.0))


def _combine_scores(S_bandwidth: float, S_DOS: float, *, kagome_flag: bool) -> float:
    """
    Combine bandwidth and DOS scores into a single flatnessScoreApprox in [0,1].

    Use a gentle weighting:
      - default: 0.6 bandwidth, 0.4 DOS
      - kagome_flag adds a tiny deterministic lift (still approx/stub-like)
    """
    S_bandwidth = float(np.clip(S_bandwidth, 0.0, 1.0))
    S_DOS = float(np.clip(S_DOS, 0.0, 1.0))
    base = 0.6 * S_bandwidth + 0.4 * S_DOS
    lift = 0.03 if kagome_flag else 0.0
    return float(np.clip(base + lift, 0.0, 1.0))


def compute_flatness_kpi_for_structures(
    structures: Sequence[Mapping[str, Any]],
    *,
    spec_version: str = "materials_lab.flatness-kpi.v0",
) -> List[Dict[str, Any]]:
    """
    Phase C first non-stub KPI (physics-inspired approximate score).

    Input structures: list of dicts with keys:
      - structureId (required)
      - kagomeFlag (optional; default False)
      - bandwidthApprox (optional; required for non-stub computation)
      - dosPeakApprox (optional; required for non-stub computation)
      - flatnessScoreApprox (optional; if present, validated & clipped)

    Output: list of KPI dicts matching contract:
      specVersion, structureId, kagomeFlag, flatnessScoreApprox, notes

    Notes:
      - This is an approx / stub score, NOT physically exact Stotal.
      - No ML/DFT is used.
      - If bandwidthApprox/dosPeakApprox are missing -> fallback to hash-based stub (_flatness_stub_hash_based).
      - The hash-based stub is artificial and should NOT be used for scientific conclusions or production evaluation.
    """
    if not structures:
        return []

    out: List[Dict[str, Any]] = []
    for i, s in enumerate(structures):
        if not isinstance(s, Mapping):
            raise ValueError(f"structures[{i}] must be an object/dict")

        if "structureId" not in s:
            raise ValueError(f"structures[{i}] missing required key: 'structureId'")

        structure_id = str(s["structureId"])
        kagome_flag = bool(s.get("kagomeFlag", False))

        bandwidth = s.get("bandwidthApprox", None)
        dos_peak = s.get("dosPeakApprox", None)

        if "flatnessScoreApprox" in s and s["flatnessScoreApprox"] is not None:
            flatness_val = float(s["flatnessScoreApprox"])
            flatness_score = float(np.clip(flatness_val, 0.0, 1.0))
            notes = "input-provided value (validated & clipped)"
        else:
            if bandwidth is None or dos_peak is None:
                flatness_score = _flatness_stub_hash_based(structure_id, kagome_flag)
                notes = "hash-based stub value (no bandwidthApprox/dosPeakApprox provided; no ML/physics)"
            else:
                # Physics-inspired approximate computation
                S_bandwidth = _cos_transform_like_threshold(float(bandwidth), threshold=0.3)
                S_DOS = _normalized_dos_peak(float(dos_peak))

                flatness_score = _combine_scores(
                    S_bandwidth,
                    S_DOS,
                    kagome_flag=kagome_flag,
                )
                notes = (
                    "physics-inspired approximate score (approx, not exact Stotal): "
                    "bandwidthApprox via cosine-transform threshold=0.3 + normalized dosPeakApprox; "
                    "inspired by Wang et al., Sci. Adv. 12, eaea3611 (2026), bandwidth+DOS style"
                )

        item: Dict[str, Any] = {
            "specVersion": spec_version,
            "structureId": structure_id,
            "kagomeFlag": kagome_flag,
            "flatnessScoreApprox": flatness_score,
            "notes": notes,
        }
        if bandwidth is not None and dos_peak is not None:
            item["bandwidthApprox"] = float(bandwidth)
            item["dosPeakApprox"] = float(dos_peak)

        out.append(item)
    return out


# Alias requested by task wording (keep CLI-compatible name above).
def compute_flatness_kpi(
    structures: Sequence[Mapping[str, Any]],
    *,
    spec_version: str = "materials_lab.flatness-kpi.v0",
) -> List[Dict[str, Any]]:
    """Compute flatness KPI for a sequence of structures.

    Convenience alias for `compute_flatness_kpi_for_structures` with a
    CLI-friendly name.

    Args:
        structures: Sequence of structure dicts (must contain keys expected
            by the flatness KPI computation).
        spec_version: Schema version string for the output contract.

    Returns:
        List of flatness KPI result dicts.
    """
    return compute_flatness_kpi_for_structures(structures, spec_version=spec_version)
