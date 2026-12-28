# Spatial myocardial delivery exposure (research prototype)

`hearttwin.delivery_exposure` computes a spatially heterogeneous **relative exposure index** from explicit myocardial node coordinates, injection-site coordinates and caller-supplied parameters.

## Model

For myocardial node x and time t:

`E(x,t) = f_retention · 2^(-t / t_half) · Σ_i d_i exp(-||x-s_i||² / (2 σ²))`

where d_i is a relative dose weight, s_i is an injection-site coordinate, σ is a Gaussian spatial length scale, f_retention is a supplied retained fraction and t_half is a supplied clearance half-life. Values have no concentration units. The output also reports the fraction of nodes above a caller-selected fraction of the maximum exposure at each timepoint.

All parameters are explicit. The contract records parameter provenance but cannot determine whether the values are biologically justified.

## Intended use

This is a first computational seam for representing nonuniform myocardial exposure. It can later accept measured injection-site geometry, contrast/imaging-derived coverage, tissue distribution and retention measurements. Such data must be linked to the patient/animal acquisition and source provenance before calibration.

## Strict limitations

- The Gaussian kernel is not catheter fluid dynamics, finite-element transport or a validated tissue pharmacokinetic model.
- No fluid reflux, injection pressure, perfusion, anisotropy, fibrosis barriers, tissue uptake, vector transduction, cell uptake or lymphatic clearance are represented.
- The result is not drug/vector concentration, gene expression, protein expression, electrophysiological response, structural benefit, safety, or clinical outcome.
- Coverage depends on mesh/node sampling and the selected relative threshold.
- A company announcement describing delivery equipment does not provide the numerical distribution or retention parameters required for calibration.

`validation_status` remains `unvalidated`. A calibrated or empirical status is deliberately not emitted by this module. Before linking exposure to HeartTwin EP or mechanics, require spatial measurements, uncertainty estimates, calibration/holdout separation and independent numerical verification.

## CardiAtlas handoff gate

`assess_delivery_platform_measurement_readiness` inspects a CardiAtlas
`delivery_platform` record. It only reports
`parameters_available_for_independent_calibration_review` when distribution
and retention parameters are explicitly measured, linked to evidence IDs, and
the platform record is source-reviewed. It still returns
`patient_specific_calibration_status: not_established`; independent calibration
and held-out validation are separate work.
