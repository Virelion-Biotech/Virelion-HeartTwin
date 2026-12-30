# Dependency security notes

## Temporary exception: Pillow CVE-2026-137940

**Status:** narrowly scoped, time-limited advisory exception; this is not a claim that the published Pillow package is patched.

- The service dependency graph resolves Pillow 13.0.0 through a transitive dependency.
- The advisory affects Pillow through 13.0.0 when an application evaluates `ImageMath` integer division or modulo on a mode-`I` image containing `INT32_MIN`, with a divisor of `-1`. A crafted TIFF can supply that pixel value and trigger a process crash.
- The upstream correction is merged in [Pillow PR #10641](https://github.com/python-pillow/Pillow/pull/10641), commit [`f1d7ae17507a9131ee5f7599dd045a6ef4d40e08`](https://github.com/python-pillow/Pillow/commit/f1d7ae17507a9131ee5f7599dd045a6ef4d40e08). That commit reports version `13.1.0.dev0`, but it is not a published fixed PyPI release.
- A direct source pin was tested and rejected: the upstream source requires Python >=3.11 (HeartTwin's test matrix includes Python 3.10), and building the native extension failed in the stack runner because JPEG development headers were absent. That approach would break the supported installation matrix, so it is not retained.
- A Virelion-wide source search found no direct `ImageMath` usage. OptiCell's located `PIL.Image` use is ordinary image handling; that alone does not invoke the vulnerable math operators.
- The dependency-hygiene workflow ignores **only** `CVE-2026-137940` for the service audit, while it continues to fail on other known vulnerabilities. It also fails if Python source begins importing or evaluating `ImageMath`, or after the review deadline of **2027-01-15**.

**Required follow-up:** reassess this exception by 2027-01-15, and remove it as soon as a fixed Pillow release is published or any Virelion code begins using `ImageMath`. Until then, do not run Pillow `ImageMath` division/modulo against untrusted TIFF-derived mode-`I` images.
