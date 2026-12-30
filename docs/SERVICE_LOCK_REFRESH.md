# HeartTwin dependency locks and production installation

HeartTwin deliberately uses two committed lockfiles because it has two dependency layers:

- `uv.lock` freezes HeartTwin's own runtime and optional extras.
- `requirements-services.lock` freezes the 21 external Virelion components and their transitive PyPI dependencies, while keeping the direct component Git references pinned to immutable commits.

## Authoritative install paths

The production Docker image and the frozen full-stack integration workflow use the same sequence:

1. Install the repository-pinned uv version (`0.13.6`).
2. Run `uv sync --locked` against `uv.lock`.
3. Install `requirements-services.lock` into that exact environment.
4. Run `uv pip check` to detect incompatible distributions.

Production includes the `patient-native` extra. CI includes both `dev` and `patient-native` extras. The live-current-main and regenerative-candidate workflows intentionally use their separate explicit requirements manifests because they test moving component mains and selected candidate commits, respectively; they are not production lock inputs.

## Refresh and review

The `.github/workflows/dependency-hygiene.yml` workflow is the authoritative lock verifier. It uses uv 0.13.6 to recompile the service graph, compares the result with the committed lock, checks immutable full-SHA VCS references, runs strict `pip-audit` against the PyPI portion without advisory suppressions, and scans the complete Git history for exposed secrets.

For a deliberate refresh:

- update `requirements-services.txt` only when intentionally changing a component commit;
- generate the service lock with the exact resolver command in the workflow;
- review all PyPI version changes and all direct VCS pins;
- update `configs/compatibility-lock.json` to match the component SHAs in the source manifest;
- require the strict security audit and frozen-stack integration matrix to pass before promotion.

The Colab notebook at `notebooks/colab/HeartTwin_Service_Lock_Refresh.ipynb` remains a manual evidence/export aid. It is not the production installation path and must not replace the CI gate.

## Scope boundaries

A passing lock audit proves only the audited PyPI package graph and frozen VCS reference inventory. It does not audit the source code at VCS commits, prove empirical/scientific validity, or qualify the live-current-main graph. Those are handled by source review and the separate live-main/candidate integration workflows.
