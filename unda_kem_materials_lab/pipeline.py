from __future__ import annotations

import dataclasses
import traceback
from pathlib import Path
from typing import Any, Dict, Optional, Sequence

from unda_kem_materials_lab.embeddings.material_embeddings_io import (
    load_material_embeddings,
)
from unda_kem_materials_lab.nems.scores import compute_nems_for_all_materials
from unda_kem_materials_lab.phase_c.flatness_kpi import (
    compute_flatness_kpi_for_structures,
)
from unda_kem_materials_lab.phase_c.quantum_bundle_export import (
    export_quantum_bundle,
)
from unda_kem_materials_lab.tda.backend import run_tda_backend


def run_full_pipeline(
    material_id: str,
    geometry_mode: str = "montecarlo",
    n_points: int = 256,
    backend: str = "ripser_cpu",
    max_radius: float = 1.0,
    max_dimension: int = 2,
    tda_items: Optional[Sequence[Dict[str, Any]]] = None,
    nems_items: Optional[Sequence[Dict[str, Any]]] = None,
    kpi_items: Optional[Sequence[Dict[str, Any]]] = None,
    compute_all: bool = False,
) -> Dict[str, Any]:
    """
    Run the full UndaKEM materials analysis pipeline.

    Loads material embeddings, computes TDA features via the configured
    backend, evaluates NEMS scores, calculates flatness KPIs, and
    assembles a quantum bundle for the given material.

    Parameters
    ----------
    material_id : str
        Identifier of the target material record.
    geometry_mode : str, optional
        Geometry mode passed to the TDA backend. Default ``montecarlo``.
    n_points : int, optional
        Number of points for point-cloud generation. Default 256.
    backend : str, optional
        TDA backend name. Default ``ripser_cpu``.
    max_radius : float, optional
        Maximum radius for persistence computation. Default 1.0.
    max_dimension : int, optional
        Maximum homology dimension. Default 2.
    tda_items : optional
        Pre-computed TDA items (list of dicts) to pass directly to the
        quantum bundle exporter. Each dict should match the output of
        ``dataclasses.asdict(tda_result)``.
        If ``None``, TDA is computed for the single target ``material_id``
        (unless ``compute_all=True``).
    nems_items : optional
        Pre-computed NEMS items (list of dicts) to pass directly to the
        quantum bundle exporter. If ``None``, NEMS scores are computed
        for the single target ``material_id`` (unless ``compute_all=True``).
    kpi_items : optional
        Pre-computed flatness-KPI items (list of dicts) to pass directly
        to the quantum bundle exporter. If ``None``, KPIs are computed
        for the single target ``material_id`` (unless ``compute_all=True``).
    compute_all : bool, optional
        If ``False`` (default), NEMS and KPI are computed only for the
        target ``material_id``. If ``True``, NEMS and KPI are computed
        for all materials in the dataset (global mode). Default ``False``.

    Returns
    -------
    Dict[str, Any]
        Dictionary with keys:
        - ``specVersion``: schema version string
        - ``material_id``: target material ID
        - ``geometry_mode``: geometry mode used
        - ``n_points``: number of points in point cloud
        - ``backend``: TDA backend name
        - ``tda_features``: single TDA feature dict (for target material)
        - ``nems``: list of NEMS score dicts (1 item unless compute_all=True)
        - ``flatness_kpi``: list of KPI dicts (1 item unless compute_all=True)
        - ``quantum_bundle``: exported quantum bundle
        - ``errors``: None on success, dict with message/traceback on failure
        On success ``errors`` is ``None``; on failure it is a dict with
        ``message`` and ``traceback``.
    """
    try:
        records = load_material_embeddings(
            path=Path(__file__).resolve().parent.parent / "data" / "stable" / "tda_6500_materials_with_hidden_sc.csv"
        )
        record = next((r for r in records if r.material_id == material_id), None)
        if record is None:
            raise KeyError(f"material_id '{material_id}' not found in embeddings")

        if tda_items is None:
            tda_result = run_tda_backend(
                z_m=record.z_m,
                geometry_mode=geometry_mode,
                num_points=n_points,
                max_radius=max_radius,
                max_dimension=max_dimension,
                backend=backend,
            )
            tda_features = dataclasses.asdict(tda_result)
            tda_features["material_id"] = material_id
            tda_items = [tda_features]
        else:
            tda_features = tda_items

        if nems_items is None:
            if compute_all:
                # Global mode: compute NEMS for all materials
                materials_input = [
                    {
                        "material_id": r.material_id,
                        "source_db": r.source_db,
                        "S_flat": r.s_flat,
                    }
                    for r in records
                ]
            else:
                # Single-material mode: compute NEMS only for the target material
                materials_input = [
                    {
                        "material_id": record.material_id,
                        "source_db": record.source_db,
                        "S_flat": record.s_flat,
                    }
                ]
            nems_scores = compute_nems_for_all_materials(materials_input)
            nems = [dataclasses.asdict(s) for s in nems_scores]
            nems_items = nems
        else:
            nems = nems_items

        if kpi_items is None:
            if compute_all:
                # Global mode: compute KPI for all materials
                structures_input = [
                    {"structureId": r.material_id} for r in records
                ]
            else:
                # Single-material mode: compute KPI only for the target material
                structures_input = [
                    {"structureId": record.material_id}
                ]
            kpi_results = compute_flatness_kpi_for_structures(structures_input)
            kpi_items = kpi_results
        else:
            kpi_results = kpi_items

        bundle = export_quantum_bundle(
            tda_items=tda_items,
            nems_items=nems_items,
            flatness_kpi_items=kpi_items,
        )

        return {
            "specVersion": "materials_lab.tda.v0",
            "material_id": material_id,
            "geometry_mode": geometry_mode,
            "n_points": n_points,
            "backend": backend,
            "tda_features": tda_features,
            "nems": nems,
            "flatness_kpi": kpi_results,
            "quantum_bundle": bundle,
            "errors": None,
        }

    except Exception as exc:
        return {
            "specVersion": "materials_lab.tda.v0",
            "material_id": material_id,
            "geometry_mode": geometry_mode,
            "n_points": n_points,
            "backend": backend,
            "tda_features": None,
            "nems": None,
            "flatness_kpi": None,
            "quantum_bundle": None,
            "errors": {
                "message": str(exc),
                "traceback": traceback.format_exc(),
            },
        }
