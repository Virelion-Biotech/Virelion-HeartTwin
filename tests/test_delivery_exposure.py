import pytest
from pydantic import ValidationError

from hearttwin.delivery_exposure import (
    DeliveryExposureRequest,
    estimate_delivery_exposure,
)


def request(**overrides):
    value = {
        "subject_id": "SYNTH-DELIVERY-1",
        "myocardial_nodes": [
            {"node_id": "near", "coordinates_mm": [0.0, 0.0, 0.0]},
            {"node_id": "far", "coordinates_mm": [10.0, 0.0, 0.0]},
        ],
        "injection_sites": [
            {"site_id": "site-1", "coordinates_mm": [0.0, 0.0, 0.0], "relative_dose": 1.0},
        ],
        "gaussian_kernel_sigma_mm": 2.0,
        "retention_fraction": 0.8,
        "clearance_half_life_h": 12.0,
        "timepoints_h": [0.0, 12.0, 24.0],
        "coverage_threshold_fraction": 0.1,
        "parameter_provenance": {"kind": "synthetic_test_parameters"},
    }
    value.update(overrides)
    return DeliveryExposureRequest.model_validate(value)


def test_exposure_is_spatially_heterogeneous_and_falls_with_distance():
    result = estimate_delivery_exposure(request())
    at_zero = result.relative_exposure_by_timepoint[0]
    assert at_zero[0] > at_zero[1]
    assert result.validation_status == "unvalidated"
    assert result.evidence_state == "simulated"
    assert result.coverage_fraction_by_time[0] == 0.5


def test_relative_exposure_decays_by_supplied_half_life():
    result = estimate_delivery_exposure(request())
    assert result.relative_exposure_by_timepoint[1][0] == pytest.approx(
        result.relative_exposure_by_timepoint[0][0] * 0.5
    )
    assert result.relative_exposure_by_timepoint[2][0] == pytest.approx(
        result.relative_exposure_by_timepoint[0][0] * 0.25
    )


def test_overlapping_injection_sites_superimpose():
    base = request()
    combined = request(injection_sites=[
        {"site_id": "site-1", "coordinates_mm": [0.0, 0.0, 0.0], "relative_dose": 1.0},
        {"site_id": "site-2", "coordinates_mm": [0.0, 0.0, 0.0], "relative_dose": 1.0},
    ])
    one = estimate_delivery_exposure(base)
    two = estimate_delivery_exposure(combined)
    assert two.relative_exposure_by_timepoint[0][0] == pytest.approx(
        2 * one.relative_exposure_by_timepoint[0][0]
    )


def test_timepoints_must_be_strictly_increasing():
    with pytest.raises(ValidationError, match="strictly increasing"):
        request(timepoints_h=[0.0, 12.0, 12.0])


def test_empty_anatomy_and_invalid_retention_are_rejected():
    with pytest.raises(ValidationError):
        request(myocardial_nodes=[])
    with pytest.raises(ValidationError):
        request(retention_fraction=1.1)


def test_result_does_not_claim_measured_concentration_or_efficacy():
    result = estimate_delivery_exposure(request())
    assert any("not a measured myocardial concentration" in item for item in result.warnings)
    assert any("No electrophysiological" in item for item in result.limitations)


def test_company_reported_platform_is_not_ready_for_patient_specific_calibration():
    from hearttwin.delivery_exposure import assess_delivery_platform_measurement_readiness

    platform = {
        "id": "delivery-platform-biocardia-helix-heart3d",
        "record_type": "delivery_platform",
        "curation_status": "company_reported",
        "evidence_ids": ["company-update"],
        "distribution_characterization": {"status": "not_reported"},
        "retention_characterization": {"status": "not_reported"},
    }
    readiness = assess_delivery_platform_measurement_readiness(platform)
    assert readiness["readiness_status"] == "insufficient_characterized_data"
    assert readiness["patient_specific_calibration_status"] == "not_established"


def test_readiness_requires_measured_source_linked_distribution_and_retention():
    from hearttwin.delivery_exposure import assess_delivery_platform_measurement_readiness

    platform = {
        "id": "delivery-measured",
        "record_type": "delivery_platform",
        "curation_status": "source_checked",
        "evidence_ids": ["dist-evidence", "retention-evidence"],
        "distribution_characterization": {
            "status": "measured",
            "gaussian_kernel_sigma_mm": 3.2,
            "evidence_ids": ["dist-evidence"],
        },
        "retention_characterization": {
            "status": "measured",
            "retention_fraction": 0.7,
            "clearance_half_life_h": 8.0,
            "evidence_ids": ["retention-evidence"],
        },
    }
    readiness = assess_delivery_platform_measurement_readiness(platform)
    assert readiness["readiness_status"] == "parameters_available_for_independent_calibration_review"
    assert readiness["patient_specific_calibration_status"] == "not_established"


def test_readiness_rejects_unlinked_measurement_evidence():
    from hearttwin.delivery_exposure import assess_delivery_platform_measurement_readiness

    platform = {
        "id": "delivery-invalid",
        "record_type": "delivery_platform",
        "curation_status": "source_checked",
        "evidence_ids": ["e1"],
        "distribution_characterization": {
            "status": "measured", "gaussian_kernel_sigma_mm": 2,
            "evidence_ids": ["missing"],
        },
        "retention_characterization": {
            "status": "measured", "retention_fraction": 0.8,
            "clearance_half_life_h": 10, "evidence_ids": ["e1"],
        },
    }
    readiness = assess_delivery_platform_measurement_readiness(platform)
    assert readiness["readiness_status"] == "insufficient_characterized_data"
