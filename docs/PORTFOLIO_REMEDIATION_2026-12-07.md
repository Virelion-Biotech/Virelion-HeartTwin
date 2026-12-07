# Virelion portfolio remediation and evidence refresh

**Assessment date:** 7 December 2026  
**Portfolio direction:** Integrated cardiovascular research and computational platform, with cardiac regeneration as the flagship scientific programme  
**Execution constraint:** Public data and open-source tooling; Colab-first; no private datasets or locally available commercial simulation licences assumed

## Executive finding

The weekly status report correctly identified a conversion problem: Virelion has substantial software and discovery infrastructure, but several programmes still lack the independently defensible scientific evidence needed for their stated claims. However, the report was too pessimistic about some completed engineering work and too broad in a few descriptions of unresolved functionality.

The portfolio must now distinguish five separate states:

1. **Software implemented and tested** — code contracts and automated behavior pass.
2. **Numerically verified** — an implementation reproduces an analytical, manufactured or published numerical reference within a declared scope.
3. **Data ready** — source identity, biological units, labels, metadata and leakage controls are adequate for a defined analysis.
4. **Empirically qualified** — a frozen method performs against independent measured data using a prespecified evaluation.
5. **Clinical/therapeutic qualification** — intended-use evidence, safety, clinical utility and regulatory requirements have been met where applicable.

Passing one state never implies the next. Repository activity, dependency updates, a successful download, a passing synthetic test, or an open pull request cannot be represented as empirical or clinical validation.

## Portfolio direction and architecture

The selected direction is an integrated cardiovascular platform, not a collection of unrelated cardiac apps and not a regeneration-only software stack. Cardiac regeneration is the flagship scientific programme; other capabilities support measurement, evidence reconciliation, patient-specific modelling, safety assessment and therapeutic translation.

The architecture should remain layered:

| Layer | Principal systems | Responsibility |
|---|---|---|
| Evidence and data | CardiAtlas, CardiBench, CardiTrace, CardiBridge | Source identity, biological units, study families, evidence provenance, benchmark admission, durable exchange |
| Measurement and phenotyping | ElectroTrace, MyoTrace, OptiCell, CardioScore | ECG/EP annotation, image/video-derived mechanics, microscopy QC, MEA feature extraction |
| Forward and inverse modelling | CardiAnatomy, CardiEP, CardiMech, CardiFlow, CardiInfer, CardiSim | Geometry, electrical propagation, mechanics, hemodynamics, calibration/uncertainty, synthetic dynamics |
| Challenge and independent evaluation | CardiEval, CardiAgent, CardiVex, DCCP, CardiStudio | Benchmark execution, synthetic challenges, OOD/recovery evaluation, experiment design |
| Intervention and programmes | CardiTherapy, VB-101, VB-204, CardiLearn | Restricted virtual interventions, regenerative target discovery, graft integration research and molecular representation learning |
| Orchestration and discovery | HeartTwin, Virelion-Intelligence, Regenerative Lab Autocrawler | Cross-service workflows, research monitoring, lab discovery and provenance-preserving handoffs |

Do not add another repository to solve a problem that belongs in an existing layer. Prefer typed interfaces, versioned evidence records, immutable run provenance and explicit capability limits.

## Verified corrections to the 7 December report

### 1. CardiBench catalogue growth is real but is not benchmark progress

The 6 December release reports 4,733 records, up from 4,311 on 29 November (+422; 9.8%). It also reports 4,731 records with strong identifiers, two without strong identifiers, zero cross-artifact links, one benchmark, one model and one result, and a largest comparability group of one. The catalogue is growing, but it is not yet a comparative therapeutic evidence benchmark.

CardiAtlas currently contains ten linked therapeutic-product bundle records: three product records and seven source-evidence records referenced by the three casebook candidates. The CardiBench casebook remains `curation_required`; linked product/source metadata must not be described as independently adjudicated or admitted therapeutic evidence.

- [6 December CardiBench release manifest](https://github.com/Virelion-Biotech/Virelion-CardiBench/blob/main/data/intelligence/release.json)
- [CardiAtlas therapeutic evidence bundle](https://github.com/Virelion-Biotech/Virelion-CardiAtlas/blob/main/data/therapeutic_products/curated_evidence.v1.jsonl)
- [CardiBench cardiac-regeneration casebook](https://github.com/Virelion-Biotech/Virelion-CardiBench/blob/main/benchmarks/therapeutic_products/cardiac_regeneration_casebook.v1.json)

The three current cases are CardiAMP, ProtheraCytes and SGT-501. Their source questions and interpretation guardrails are useful, but the source records still require page/field-level checking, study-family reconciliation, two independent reviews, adjudication, denominator and endpoint extraction, and risk-of-bias assessment.

**Remediation started:** [CardiBench PR #19](https://github.com/Virelion-Biotech/Virelion-CardiBench/pull/19) adds a CPU-only Colab source-capture and human-adjudication workflow, hash-verified source snapshots, a two-reviewer workpaper validator, tests and admission documentation. The PR deliberately does not admit records or rank candidates.

### 2.1. HeartTwin service dependency lock is stale

The 7 December PR check passed the universal Python lock verification, full Python dependency export and PyPI dependency audit. It then failed at `Resolve and audit HeartTwin service dependency graph`, because the committed `requirements-services.lock` differs from a fresh universal `uv pip compile` result. The candidate resolver output includes `tifffile==2026.11.26` where the committed lock still has `2026.11.12`. The service dependency audit did not run after the lock comparison failed, and the later secret-history scan was skipped by the workflow's fail-fast behavior.

This is a real maintenance blocker, not caused by the documentation change. Do not bypass the diff check or copy an old resolver artifact. Regenerate `requirements-services.lock` from the current `requirements-services.txt`, review VCS pins and transitive changes, run the service `pip-audit`, then commit the regenerated lock in a separate PR. Keep the current dependency-hygiene failure visible until that gate passes.

### 2. HeartTwin current-main integration passed, but the whole regenerative stack is not qualified

The current-main integration workflow completed successfully on 6 December across Python 3.10, 3.11 and 3.12. It ran the service doctor, test suite, mechanistic-continuity canary and single-subject superstack canary.

- [6 December current-main integration run](https://github.com/Virelion-Biotech/Virelion-HeartTwin/actions/runs/47660273820)
- [Frozen compatibility matrix v4 and integration-refresh record](INTEGRATION_REFRESH_2026-10-18.md)
- [Setup-Python action-pinning PR #98](https://github.com/Virelion-Biotech/Virelion-HeartTwin/pull/98)

This is a meaningful engineering qualification of the moving current-main stack. It does not retroactively qualify the frozen 21-commit matrix, the cancelled 16 November nine-component regenerative workflow, an independently measured patient-specific twin, or the full scientific evidence pipeline. Keep those gates separate. PR #98 is supply-chain hardening, not a scientific validation milestone.

### 3. CardiEP's Case 3 pilot completed a sealed spatial holdout, but the prediction quality is weak

The 19 October Case 3 workflow successfully completed the public-data preflight, a 519-node / 1,565-tetrahedron ventricular mesh, a fast calibration, and the sealed-model / 108-electrode spatial holdout assertions. The model hash was verified and the holdout was checked as unopened before model sealing.

The 108-electrode holdout reported mean correlation 0.416, minimum correlation -0.678, and mean NRMSE 0.222. The fitted propagation used an isotropic Eikonal speed and four roots from a heuristic. This is an engineering demonstration with weak and heterogeneous predictive agreement, not successful patient-specific reconstruction.

- [Case 3 workflow run](https://github.com/Virelion-Biotech/Virelion-CardiEP/actions/runs/39333463623)
- [Case 3 run artifact](https://github.com/Virelion-Biotech/Virelion-CardiEP/actions/runs/39333463623/artifacts/12226057310)
- [Five-lead calibration proposal, PR #25](https://github.com/Virelion-Biotech/Virelion-CardiEP/pull/25)
- [Twelve-lead / 108-electrode spatial holdout proposal, PR #27](https://github.com/Virelion-Biotech/Virelion-CardiEP/pull/27)
- [Case 3 limitations assessment PR #40](https://github.com/Virelion-Biotech/Virelion-CardiEP/pull/40)

The 5-lead ECG and 12-lead / 108-electrode designs are not interchangeable. Freeze one primary estimand, calibration set, holdout, unit of independence and model-selection protocol. A spatial holdout within one acquisition is not independent patient/visit validation.

### 4. CardioScore's lockfile problem has a proposed engineering fix, not a scientific fix

The main-branch dependency-hygiene run failed because `uv.lock` was out of date. Open dependency PR #57 updates the lockfile and its branch's dependency-hygiene check passed. It remains an open PR, so the repair is not yet present on main.

- [Main-branch failing dependency check](https://github.com/Virelion-Biotech/Virelion-CardioScore/actions/runs/46431456987)
- [Lockfile update PR #57](https://github.com/Virelion-Biotech/Virelion-CardioScore/pull/57)
- [Action-pinning PR #55](https://github.com/Virelion-Biotech/Virelion-CardioScore/pull/55)
- [CardioScore execution gates](https://github.com/Virelion-Biotech/Virelion-CardioScore/blob/main/docs/CARDIOSCORE_EXECUTION_GATES.md)

The lockfile repair is independent of the remaining requirements: independent beat annotation, raw-waveform truth, frozen external drug validation, compound-level evaluation, uncertainty and clinical-utility boundaries. Do not use the browser demo or workbook-derived scores as predictive validation.

### 5. VB-204 has an implementation proposal but no qualified graft-ranking engine

The current main README still describes a research scaffold and explicitly says no architecture ranking should be inferred. Open PR #2 introduces additional software scaffolding and its Python tests passed, but its own scientific limits remain: no reproduced independent graft solver benchmarks, no validated host/graft meshes, and no decision-grade ranking evidence.

- [VB-204 PR #2](https://github.com/Virelion-Biotech/Virelion-VB-204/pull/2)

Keep VB-204 on HOLD. Continue only bounded software work that improves reproducibility, geometry/solver interfaces or benchmark ingestion. Do not publish or use architecture rankings until independent numerical benchmarks and biological outcome comparisons pass.

### 6. CardiTherapy has restricted executable backends, but not validated therapeutic benefit

The current README describes executable pacing, prescribed-graph-lesion ablation and IV PK/PD model-proxy backends. It is therefore inaccurate to label all execution as unresolved. The actual limitation is that unsupported regenerative/surgical/device interventions must fail closed, and the existing model-proxy outputs are not measured patient benefit.

- [CardiTherapy intervention models and limits](https://github.com/Virelion-Biotech/Virelion-CardiTherapy/blob/main/docs/INTERVENTION_MODELS.md)

Do not expose an unsupported intervention type as though it has a validated execution backend.

## Portfolio status and unresolved acceptance gates

| Workstream | Current evidence-backed status | Required next gate |
|---|---|---|
| CardiBench | 4,733-record discovery catalogue; therapeutic casebook has three candidates and seven linked source-evidence records; no admitted comparative therapeutic records | Source-hashed, page-level adjudication; two independent reviewers; exact biological units, denominators, endpoints, comparators and study families; explicit non-comparability rules |
| CardiAtlas | Metadata/schema/source checks and linked therapeutic products/evidence exist; biomedical claim interpretation remains incomplete | Claim/source-location review, biological identifier reconciliation, contradiction handling and reviewed retrieval benchmark |
| CardiEval | Synthetic/contract/statistical evaluator verification | Frozen real benchmark packages and independently generated submissions, appropriate subject/cluster units, subgroup and calibration evaluation |
| HeartTwin | Live current-main Python 3.10–3.12 integration passed 6 December; frozen matrix and empirical twin qualification remain distinct | Preserve green current-main workflow; refresh exact pins deliberately; re-run full component jobs; establish independently measured end-to-end workflow |
| CardiEP | One public Case 3 fast calibration and sealed spatial holdout executed; observed holdout agreement is weak | Choose one protocol; obtain independent patient/acquisition; pre-register justified thresholds; verify fibre-informed solver and measured activation/ECG agreement |
| CardiInfer | Synthetic and analytical inference checks; historical noisy direct-rejection coverage failure retained | Simulation-based calibration and coverage for supported models; empirical held-out observations; calibrated uncertainty |
| CardiAnatomy | Mesh/geometry contracts and numerical tests; no independently labelled patient-image reconstruction qualification | Public licensed scans with trusted labels; segmentation/registration/mesh truth; topology, fiber, scar and convergence evaluation |
| CardiMech | Restricted lumped/spatial numerical checks; improved mixed formulation; myocardial accuracy not qualified | Broader mesh/material convergence and independent measured displacement/strain/pressure validation |
| CardiFlow | Verified 0D Windkessel and restricted rigid-pipe numerical reference | Branched anatomy, moving wall/FSI, measured flow, mesh convergence and uncertainty |
| CardiSim | Bounded numerical surrogate results on selected simulations; latent variables remain abstractions | New geometry/subject-independent holdout, stronger baselines, empirical trajectory calibration |
| MyoTrace | Public video/TIFF reproducibility and generated-trace accuracy work; no independent beat/force references | Independent beat/timing annotations and calibrated force/deformation measurements across batches/labs |
| CardioScore | Historical workbook audit and raw-signal tooling; lockfile PR #57 proposed | Merge only after review; secure independent waveform annotations, external drug cohorts and frozen evaluation |
| VB-101 | Discovery-stage multi-omic target prioritization | Public dataset curation with biological-unit-aware replication, causal/mechanistic evidence and an independently reviewed target shortlist; no efficacy claims without experimental work |
| VB-204 | Main remains a research scaffold; PR #2 is software implementation scaffolding | Reproduce independent mesh/solver/graft-study benchmarks before any ranking; keep HOLD until complete |
| CardiTherapy | Restricted model-proxy backends for selected intervention types | Measured-response validation, explicit comparator/calibration and uncertainty; unsupported therapies remain unavailable |
| CardiTrace | Hash, lineage, recovery and runtime-observation checks | Verify observed execution environment/device/backend, signatures, retention and replay; integrity is not scientific truth |
| CardiBridge | Typed exchange/local transport contract evidence | Real broker failure/replay, auth, key rotation and delivery-observability tests |
| CardiLearn | Research architectures and metadata locks; raw-count rescue exceeds current Colab capacity (prior estimate: >321 GB compressed reads) | Do not attempt full read rescue on ordinary Colab; use a funded suitable compute/storage host or restrict to small eligible cohorts |
| ElectroTrace | External algorithmic characterization; no clinical or streaming qualification | Truly unused external cohort, subject-clustered uncertainty, independent reference review and intended-use performance gates |
| OptiCell | Research workbench and scoped public-data image measurements | Independent lab/domain labels, learned backend/GPU matrix, dim-object/division-lineage and confidence calibration |
| CardiAgent | Synthetic challenge generation checks | Independent empirical domains, live integrations and blinded challenge validation |
| CardiVex | Limited real-data/numerical characterization with small external groups | Larger independent subject-level benchmark, calibrated OOD thresholds and longitudinal recovery validation |
| DCCP | Data-readiness evidence; biological identity and severity labels unresolved | Resolve sample/animal/condition mapping, expert severity labels and independent host-axis benchmark |
| CardiStudio | Synthetic/statistical study-design checks | Calibrate dependence/hierarchy and power/coverage against measured cohorts and reviewed protocols |
| Regenerative Lab Autocrawler | Multi-source discovery pipeline; exhaustive coverage unestablished | Reviewed lab/PI gold standard, precision/recall, identity-merge audit and dated primary-source activity checks |
| Biosafety Assessment | Rule-based planning aid | Qualified biosafety expert review, guidance versioning, escalation and institutional sign-off |
| CARDIAC-BREACH | Game/software QA scope | Browser/device/accessibility/usability QA; no clinical or physiological validation claim |
| Virelion-Intelligence | Source discovery/extraction pipeline; reviewed extraction/ranking accuracy incomplete | Gold-standard entity/source set, precision/recall, pagination/retry/outage QA and human review of scored opportunities |
| .github | Organization metadata/documentation | Keep service roles, repository links, status and intended-use claims synchronized |

## Resource policy for the current development environment

The available compute is Google Colab only and there are no private datasets or commercial simulation licences available. Therefore:

- Use CPU first; request GPU only when a benchmark or model actually requires it.
- Prefer public data with explicit licensing and documented access conditions.
- Keep large multi-omic read rescue, expensive 3D meshing and high-fidelity cardiac solvers behind feasibility gates.
- Do not use synthetic data as a substitute for independent biological or clinical validation.
- Do not copy, redistribute or embed public data unless the source licence permits it. Store source identifiers, URLs, hashes and derived metadata when redistribution is not allowed.
- Never upload identifiable patient data to Colab or commit secrets, credentials or gated-source tokens.

## Recommended execution order

### P0 — Convert existing evidence into an auditable foundation

1. Complete review and CI for CardiBench PR #19; run the Colab curation notebook and produce source receipts/workpapers for the existing three cases.
2. Review the current-main HeartTwin integration evidence and action-pinning PR #98; preserve a green cross-version integration baseline without describing it as clinical validation.
3. Resolve the CardioScore lockfile issue by reviewing PR #57; separately retain its independent annotation/external validation gates.
4. Freeze the CardiEP pilot protocol and publish the Case 3 metrics/limitations. Do not reuse its inspected spatial holdout as an untouched external test.

### P1 — Use public data to qualify one bounded scientific workflow

1. Select one public, licensed, sufficiently labelled imaging or ECG cohort with clear patient/sample identifiers.
2. Validate one end-to-end workflow only: source and subject identity → data QC → anatomy/EP or ECG inference → independent holdout → uncertainty and provenance.
3. Preserve failure accounting and make the intended estimand and acceptance criteria explicit before fitting.

### P2 — Advance regenerative therapeutic intelligence without overclaiming

1. Adjudicate CardiAMP, ProtheraCytes and SGT-501 source claims before expanding the candidate list.
2. Build a biologically interpretable benchmark with strata separated by mechanism, species, model, biological unit and endpoint.
3. Use VB-101 for evidence-backed public multi-omic target discovery; output hypotheses for experimental consideration, not therapeutic efficacy claims.
4. Keep VB-204 on HOLD until solver, mesh and graft-study benchmarks exist.

### P3 — Qualify the remaining platform

Advance CardiAnatomy, CardiMech, CardiFlow, CardiInfer, MyoTrace, OptiCell, CardiEval, CardiAgent, CardiVex, CardiStudio, DCCP and the discovery systems against the explicit acceptance gates above. Do not expand repository count or add model complexity ahead of these gates.

## Reporting standard from this date forward

Every weekly update must separate:

- merged main-branch code from open PR work;
- dependency/maintenance changes from scientific implementation;
- software tests from numerical verification;
- synthetic or same-acquisition results from independent empirical validation;
- primary-source metadata from source-adjudicated evidence;
- model-proxy intervention output from measured therapeutic outcomes.

Every status claim should link to the commit, CI run, immutable artifact, source record or validation report that supports it. When no such evidence exists, say so. Count accepted scientific gates, not commits, PRs or catalogue records.
