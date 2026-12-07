# HeartTwin service dependency lock refresh

The committed `requirements-services.lock` is not currently reproducible from `requirements-services.txt` using the repository's pinned universal resolver. The 7 December 2026 dependency-hygiene run passed the project-level `uv.lock` check and PyPI advisory audit, then failed when the fresh service lock differed from the committed file.

Use the Colab notebook at `notebooks/colab/HeartTwin_Service_Lock_Refresh.ipynb` to produce a current candidate. It uses CPU only and requires public package-index access from Colab.

## What the notebook does

1. Checks out the current public HeartTwin main branch and records its commit.
2. Installs the exact uv version pinned by the dependency-hygiene workflow (0.13.6).
3. Runs the exact universal service-lock compile command used by CI.
4. Compares the candidate with the committed lock, ignoring only the two generated header lines as CI does.
5. Extracts direct VCS requirements and flags any that are not pinned to a full immutable commit SHA.
6. Exports a stage-1 ZIP containing the inputs, generated lock and diff before auditing.
7. Runs the strict pip-audit command against the PyPI requirements, excluding direct VCS packages exactly as the CI workflow does.
8. Checks the universal project lock and export, then emits a final ZIP with the candidate, audit output, diffs, SHA-256 hashes and run metadata.

The notebook never pushes, commits, merges, edits `requirements-services.txt`, or replaces the main-branch lock. It does not suppress failed audits.

## Promotion criteria

A lockfile PR may be proposed only when:

- the generated candidate is non-empty and produced with uv 0.13.6;
- the source `requirements-services.txt` hash and source main commit are recorded;
- the project `uv.lock` check and locked export pass;
- the PyPI pip-audit passes with no untriaged advisory;
- every direct Git dependency uses an immutable full commit SHA and has been reviewed separately;
- the dependency diff is reviewed for unintended additions, removals and VCS pin changes.

A passing PyPI audit does not audit VCS code. The notebook reports those dependencies separately for manual source review.

If the candidate is already identical to the committed lock, do not create an empty PR. If any audit or pin check fails, retain the diagnostics and keep the dependency-hygiene gate red until the cause is resolved.

## Colab handoff

Open the notebook in Google Colab, run all cells, and return `hearttwin_service_lock_refresh_bundle.zip`. The bundle contains the exact candidate lockfile and verification evidence needed to review a separate lock-only PR. Do not paste tokens or credentials into the notebook.
