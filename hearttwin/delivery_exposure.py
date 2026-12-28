"""Uncalibrated spatial myocardial delivery-exposure field.

This is a relative Gaussian-kernel bookkeeping model. It is not a validated
pharmacokinetic, tissue-retention, transduction, electrophysiology, or clinical
response model. Every dose, length scale, retention, and clearance parameter
must be supplied by the caller and independently justified.
"""
from __future__ import annotations

import math
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator


class ContractModel(BaseModel):
    model_config = ConfigDict(extra="forbid", allow_inf_nan=False, str_strip_whitespace=True)


class MyocardialNode(ContractModel):
    node_id: str = Field(min_length=1)
    coordinates_mm: tuple[float, float, float]


class InjectionSite(ContractModel):
    site_id: str = Field(min_length=1)
    coordinates_mm: tuple[float, float, float]
    relative_dose: float = Field(gt=0)
    injection_volume_ul: float | None = Field(default=None, gt=0)
    injection_pressure_kpa: float | None = Field(default=None, gt=0)


class DeliveryExposureRequest(ContractModel):
    subject_id: str = Field(min_length=1)
    myocardial_nodes: list[MyocardialNode] = Field(min_length=1)
    injection_sites: list[InjectionSite] = Field(min_length=1)
    gaussian_kernel_sigma_mm: float = Field(gt=0)
    retention_fraction: float = Field(ge=0, le=1)
    clearance_half_life_h: float = Field(gt=0)
    timepoints_h: list[float] = Field(min_length=1)
    coverage_threshold_fraction: float = Field(default=0.1, gt=0, le=1)
    parameter_provenance: dict = Field(default_factory=dict)

    @model_validator(mode="after")
    def validate_geometry_and_time(self):
        node_ids = [item.node_id for item in self.myocardial_nodes]
        site_ids = [item.site_id for item in self.injection_sites]
        if len(node_ids) != len(set(node_ids)):
            raise ValueError("myocardial node IDs must be unique")
        if len(site_ids) != len(set(site_ids)):
            raise ValueError("injection site IDs must be unique")
        if any(value < 0 for value in self.timepoints_h):
            raise ValueError("timepoints_h must be non-negative")
        if any(b <= a for a, b in zip(self.timepoints_h, self.timepoints_h[1:])):
            raise ValueError("timepoints_h must be strictly increasing")
        if not self.parameter_provenance:
            raise ValueError("parameter_provenance must identify how model inputs were obtained")
        return self


class DeliveryExposureResult(ContractModel):
    contract_version: str = "1.0.0"
    subject_id: str
    model_id: str = "gaussian_kernel_relative_exposure_v1"
    node_ids: list[str]
    timepoints_h: list[float]
    relative_exposure_by_timepoint: list[list[float]]
    coverage_fraction_by_time: list[float]
    validation_status: Literal["unvalidated"] = "unvalidated"
    evidence_state: Literal["simulated"] = "simulated"
    parameter_provenance: dict = Field(default_factory=dict)
    warnings: list[str] = Field(default_factory=list)
    limitations: list[str] = Field(default_factory=list)


def estimate_delivery_exposure(request: DeliveryExposureRequest) -> DeliveryExposureResult:
    """Calculate relative spatial exposure using supplied sites and decay assumptions.

    E(x,t) = retention * 2**(-t/half_life) *
             sum_i dose_i * exp(-||x-site_i||^2 / (2*sigma^2)).

    The result is a dimensionless relative exposure index, not tissue concentration.
    """
    sigma2_twice = 2.0 * request.gaussian_kernel_sigma_mm ** 2
    node_ids = [node.node_id for node in request.myocardial_nodes]
    rows: list[list[float]] = []
    coverage: list[float] = []

    for time_h in request.timepoints_h:
        decay = request.retention_fraction * math.pow(2.0, -time_h / request.clearance_half_life_h)
        values: list[float] = []
        for node in request.myocardial_nodes:
            total = 0.0
            for site in request.injection_sites:
                distance_squared = sum(
                    (node.coordinates_mm[axis] - site.coordinates_mm[axis]) ** 2
                    for axis in range(3)
                )
                total += site.relative_dose * math.exp(-distance_squared / sigma2_twice)
            values.append(total * decay)
        peak = max(values, default=0.0)
        coverage.append(
            sum(value >= request.coverage_threshold_fraction * peak for value in values) / len(values)
            if peak > 0 else 0.0
        )
        rows.append(values)

    return DeliveryExposureResult(
        subject_id=request.subject_id,
        node_ids=node_ids,
        timepoints_h=list(request.timepoints_h),
        relative_exposure_by_timepoint=rows,
        coverage_fraction_by_time=coverage,
        parameter_provenance=request.parameter_provenance,
        warnings=[
            "Simulated relative exposure only; not a measured myocardial concentration.",
            "No gene expression, vector transduction, cell uptake, or therapeutic effect is inferred.",
        ],
        limitations=[
            "Gaussian kernel is a phenomenological spatial approximation, not catheter fluid dynamics or tissue transport.",
            "Retention fraction and clearance half-life are caller-supplied assumptions unless linked to measured data.",
            "The model does not represent tissue anisotropy, fibrosis barriers, perfusion, reflux, pressure-driven spread, or lymphatic clearance.",
            "Coverage is relative to the maximum modelled value at each timepoint and depends on the caller-selected threshold.",
            "Injection volume and pressure fields are metadata only in this version and do not affect the kernel calculation.",
        "No electrophysiological, structural, safety, or clinical response is calculated.",
            "Validation status remains unvalidated until independently calibrated and verified against spatial measurements.",
        ],
    )


def assess_delivery_platform_measurement_readiness(platform_record: dict) -> dict:
    """Inspect whether an Atlas platform record has measured inputs for calibration review.

    This function never creates exposure parameters. Company-reported equipment
    capability or a preclinical programme is insufficient without measured,
    source-linked spatial-distribution and retention data.
    """
    if not isinstance(platform_record, dict) or platform_record.get("record_type") != "delivery_platform":
        raise ValueError("platform_record must be a CardiAtlas delivery_platform object")
    platform_id = platform_record.get("id")
    if not isinstance(platform_id, str) or not platform_id.strip():
        raise ValueError("delivery platform id is required")
    evidence_ids = platform_record.get("evidence_ids") or []
    if not isinstance(evidence_ids, list) or any(not isinstance(item, str) for item in evidence_ids):
        raise ValueError("delivery platform evidence_ids must be an array of strings")

    distribution = platform_record.get("distribution_characterization") or {}
    retention = platform_record.get("retention_characterization") or {}
    if not isinstance(distribution, dict) or not isinstance(retention, dict):
        raise ValueError("distribution and retention characterization must be objects")

    sigma = distribution.get("gaussian_kernel_sigma_mm")
    retained = retention.get("retention_fraction")
    half_life = retention.get("clearance_half_life_h")
    distribution_evidence = distribution.get("evidence_ids") or []
    retention_evidence = retention.get("evidence_ids") or []
    if not isinstance(distribution_evidence, list) or any(not isinstance(item, str) for item in distribution_evidence):
        raise ValueError("distribution evidence_ids must be an array of strings")
    if not isinstance(retention_evidence, list) or any(not isinstance(item, str) for item in retention_evidence):
        raise ValueError("retention evidence_ids must be an array of strings")

    distribution_measured = (
        distribution.get("status") in {"measured", "source_verified", "expert_reviewed"}
        and type(sigma) in (int, float) and math.isfinite(sigma) and sigma > 0
        and bool(distribution_evidence)
        and set(distribution_evidence) <= set(evidence_ids)
    )
    retention_measured = (
        retention.get("status") in {"measured", "source_verified", "expert_reviewed"}
        and type(retained) in (int, float) and math.isfinite(retained) and 0 <= retained <= 1
        and type(half_life) in (int, float) and math.isfinite(half_life) and half_life > 0
        and bool(retention_evidence)
        and set(retention_evidence) <= set(evidence_ids)
    )
    curated = platform_record.get("curation_status") in {"source_checked", "expert_reviewed"}
    ready = distribution_measured and retention_measured and curated
    return {
        "platform_id": platform_id,
        "distribution_parameters_measured": distribution_measured,
        "retention_parameters_measured": retention_measured,
        "source_reviewed": curated,
        "readiness_status": (
            "parameters_available_for_independent_calibration_review"
            if ready else "insufficient_characterized_data"
        ),
        "patient_specific_calibration_status": "not_established",
        "limitations": [
            "Readiness for calibration review is not validation or clinical qualification.",
            "All measured parameters require independent source and acquisition review.",
            "A company-reported delivery programme without measured distribution and retention remains insufficient.",
        ],
    }
