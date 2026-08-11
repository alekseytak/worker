from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, List, Mapping, Optional, Sequence

import numpy as np


@dataclass(frozen=True)
class QuantumBundleSummary:
    specVersion: str
    tdaItemCount: int
    nemsItemCount: int
    flatnessKpiCount: int


def _ensure_list_json(payload: Any, *, name: str) -> List[Any]:
    if not isinstance(payload, list):
        raise ValueError(f"{name} JSON must be a list.")
    return payload


def export_quantum_bundle(
    *,
    tda_items: Sequence[Mapping[str, Any]],
    nems_items: Sequence[Mapping[str, Any]],
    flatness_kpi_items: Sequence[Mapping[str, Any]],
    spec_version: str = "materials_lab.quantum-bundle.v0",
) -> Dict[str, Any]:
    """
    Phase C minimal stub export.

    Inputs:
      - tda_items: Phase B output items (specVersion materials_lab.tda.v0)
      - nems_items: compute-nems output items (placeholder NEMS)
      - flatness_kpi_items: output items from compute-flatness-kpi (stub)

    Output:
      - a single JSON object with stable schema + placeholders for:
        DeCogerencSignature / TemporalTransitionMetrics / KEMContext

    This is schema + wiring only (no real physics yet).
    """
    tda_list = list(tda_items)
    nems_list = list(nems_items)
    kpi_list = list(flatness_kpi_items)

    if len(kpi_list) == 0:
        raise ValueError("no flatness KPI data (flatness_kpi_items is empty); refusing to export empty quantum bundle.")
    if len(nems_list) == 0:
        raise ValueError("nems_items is empty; refusing to export empty quantum bundle.")

    # minimal validations
    for i, item in enumerate(tda_list):
        if not isinstance(item, Mapping):
            raise ValueError(f"tda_items[{i}] must be an object/dict.")
        if "material_id" not in item:
            raise ValueError(f"tda_items[{i}] missing 'material_id'.")
        if item.get("specVersion") != "materials_lab.tda.v0":
            # keep strict to avoid silent contract drift
            raise ValueError(
                f"tda_items[{i}] has specVersion={item.get('specVersion')!r}, expected 'materials_lab.tda.v0'."
            )

    for i, item in enumerate(nems_list):
        if not isinstance(item, Mapping):
            raise ValueError(f"nems_items[{i}] must be an object/dict.")
        if "material_id" not in item:
            raise ValueError(f"nems_items[{i}] missing 'material_id'.")
        # compute-nems outputs include "NEMS" in Phase A CLI, but allow either
        if "NEMS" not in item and "nems" not in item:
            raise ValueError(f"nems_items[{i}] missing 'NEMS' (or 'nems') metric field.")

    for i, item in enumerate(kpi_list):
        if not isinstance(item, Mapping):
            raise ValueError(f"flatness_kpi_items[{i}] must be an object/dict.")

        # Contract tolerance:
        # Accept either:
        # - structureId (expected)
        # - materialId (what our current flatness_kpi.json generator uses)
        # - material_id (possible alternative naming)
        if "structureId" not in item:
            alias_value = None
            if "materialId" in item:
                alias_value = item.get("materialId")
            elif "material_id" in item:
                alias_value = item.get("material_id")

            if alias_value is None:
                raise ValueError(f"flatness_kpi_items[{i}] missing 'structureId' (or materialId/material_id alias).")

            # inject alias key into a mutable copy
            item = dict(item)
            item["structureId"] = alias_value
            kpi_list[i] = item  # type: ignore[index]

        if item.get("specVersion") != "materials_lab.flatness-kpi.v0":
            raise ValueError(
                f"flatness_kpi_items[{i}] has specVersion={item.get('specVersion')!r}, expected 'materials_lab.flatness-kpi.v0'."
            )

    # Placeholder quantum signature / transition metrics / context
    # We keep them deterministic and schema-stable.
    bundle_id = "bundle_" + str(len(tda_list)) + "_" + str(len(nems_list)) + "_" + str(len(kpi_list))

    # Simple deterministic aggregation
    def _safe_mean(vals: Sequence[float]) -> float:
        if not vals:
            return 0.0
        return float(np.mean(np.asarray(vals, dtype=float)))

    flatness_scores = [float(x.get("flatnessScoreApprox", 0.0)) for x in kpi_list]
    nems_scores = [float(x.get("NEMS", x.get("nems", 0.0))) for x in nems_list]

    avg_flatness = _safe_mean(flatness_scores)
    avg_nems = _safe_mean(nems_scores)

    summary = QuantumBundleSummary(
        specVersion=spec_version,
        tdaItemCount=int(len(tda_list)),
        nemsItemCount=int(len(nems_list)),
        flatnessKpiCount=int(len(kpi_list)),
    )

    # Root contract fields (required by Phase C):
    # - temporalEnvelope
    # - metricsStub
    temporal_envelope = {
        "startTime": 0.0,
        "endTime": float(np.clip(1.0 + 0.25 * avg_flatness, 0.5, 2.0)),
        "temporalComplexityStub": float(np.clip(avg_nems * 0.7 + avg_flatness * 0.3, 0.0, 1.0)),
    }

    metrics_stub = {
        "coherenceApprox": float(np.clip(avg_nems, 0.0, 1.0)),
        "topologicalComplexityApprox": float(np.clip(avg_flatness, 0.0, 1.0)),
        "candidateChronoHotspots": int(max(0, round((avg_flatness + avg_nems) * 10))),
    }

    return {
        "specVersion": summary.specVersion,
        "bundleId": bundle_id,
        "temporalEnvelope": temporal_envelope,
        "metricsStub": metrics_stub,
        "sourceArtifacts": {
            "tda": {"specVersion": "materials_lab.tda.v0", "count": summary.tdaItemCount},
            "nems": {"specVersion": "material-score.v0_or_compute-nems_v0", "count": summary.nemsItemCount},
            "flatnessKpi": {"specVersion": "materials_lab.flatness-kpi.v0", "count": summary.flatnessKpiCount},
        },
        "quantumPayload": {
            # placeholder sections with stable keys
            "DeCogerencSignature": {
                "version": "decoherence.signature.v0-placeholder",
                "avgFlatnessScoreApprox": avg_flatness,
                "avgNemsScore": avg_nems,
            },
            "TemporalTransitionMetrics": {
                "version": "temporal.transition.metrics.v0-placeholder",
                "coherenceProxy": float(np.clip(avg_nems * 0.5 + avg_flatness * 0.5, 0.0, 1.0)),
            },
            "KEMContext": {
                "version": "kem.context.v0-placeholder",
                "notes": "Phase C stub payload; real mapping will be implemented in Phase C follow-ups.",
            },
        },
        "debug": {
            "tdaMaterialIds": [str(x.get("material_id")) for x in tda_list[:5]],
            "nemsMaterialIds": [str(x.get("material_id")) for x in nems_list[:5]],
            "structureIds": [str(x.get("structureId")) for x in kpi_list[:5]],
        },
    }
