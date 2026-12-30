# HeartTwin dependency locks and production installation

HeartTwin deliberately separates its two dependency layers:

- `uv.lock` locks HeartTwin's own runtime and optional extras.
- `requirements-services.lock` locks the 21 external Virelion components and their transitive PyPI dependencies for the production Python 3.12 image. Direct Git references are immutable full commit SHAs.

## Authoritative install paths

**Production:** The Dockerfile uses pinned uv 0.13.6, installs HeartTwin from `uv.lock` with the `patient-native` extra, installs the committed Python 3.12 `requirements-services.lock`, then runs `uv pip check`. The frozen full-stack integration workflow builds this actual image and runs `hearttwin doctor` inside it.

**Frozen integration matrix:** HeartTwin's own `uv.lock` is installed with both `dev` and `patient-native` extras on Python 3.10, 3.11 and 3.12. The service graph is resolved compatibly for each interpreter:

- Python 3.12 installs the committed production lock, `requirements-services.lock`.
- Python 3.10 and 3.11 compile temporary requirements locks from the same immutable `requirements-services.txt` component-SHA manifest using uv 0.13.6, then install and check those locks.

This distinction is intentional. The committed service lock is the Python 3.12 production lock. Transitive packages such as `annotated-types` and `rpds-py` have different compatible releases on Python 3.10/3.11; installing the Python 3.12 lock unchanged on older interpreters is not valid.

**Live-current-main and candidate-stack workflows** intentionally use their own component manifests because their purpose is to test current component mains and selected candidate commits. They are compatibility/drift tests, not production lock inputs.

## Refresh and review

The `.github/workflows/dependency-hygiene.yml` workflow is the authoritative committed-lock verifier. It uses uv 0.13.6 to recompile the production service graph, compares the result with the committed lock, checks immutable full-SHA VCS references, runs strict `pip-audit` against the PyPI portion with no advisory suppressions, and scans complete Git history for exposed secrets.

For a deliberate refresh:

- update `requirements-services.txt` only when intentionally changing a component commit;
- regenerate the Python 3.12 production lock with the exact resolver command in CI;
- review all PyPI version changes and all direct VCS pins;
- update `configs/compatibility-lock.json` to match the component SHAs in the source manifest;
- require strict dependency hygiene, the Python-version matrix and production Docker build to pass before promotion.

The Colab notebook at `notebooks/colab/HeartTwin_Service_Lock_Refresh.ipynb` remains a manual evidence/export aid. It is not the production installation path and must not replace the CI gate.

## Scope boundaries

A passing PyPI audit proves only the audited package graph. It does not audit source code at VCS commits, prove empirical/scientific validity, or qualify the live-current-main graph. Those require separate source review and integration evidence.
