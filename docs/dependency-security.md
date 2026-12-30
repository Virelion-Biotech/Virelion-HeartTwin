# Dependency security notes

## Pillow CVE-2026-137940

**Status:** temporarily mitigated with an immutable upstream source pin pending a published fixed PyPI release.

- Affected published package: Pillow through 13.0.0.
- Failure condition: an application evaluates Pillow `ImageMath` integer division or modulo on a mode-`I` image containing `INT32_MIN`, with a divisor of `-1`. A crafted TIFF can supply the pixel value; the operation can trigger a hardware exception and terminate the process.
- Upstream fix: [Pillow PR #10641](https://github.com/python-pillow/Pillow/pull/10641), merged 2026-11-27 as [`f1d7ae17507a9131ee5f7599dd045a6ef4d40e08`](https://github.com/python-pillow/Pillow/commit/f1d7ae17507a9131ee5f7599dd045a6ef4d40e08).
- The source at that exact commit identifies itself as `13.1.0.dev0` and contains the merged integer-overflow guards and regression test. As of 2026-12-30, no fixed PyPI release is available; the upstream advisory lists no patched release.
- `requirements-services.txt` therefore pins Pillow to the immutable upstream commit. Do not replace it with `pillow==13.0.0` or a floating branch reference.
- The dependency-hygiene workflow checks that the exact commit is present in the compiled lock. Because `pip-audit` does not audit direct VCS source entries in this workflow, that explicit pin check is required; the remaining PyPI dependencies continue through the strict audit.
- A Virelion-wide code search found no direct `ImageMath` usage at the time this pin was added. The upstream fix is nevertheless used rather than relying solely on that reachability assessment.

**Removal condition:** when Pillow publishes a release that includes this fix, replace the VCS pin with that release, regenerate `requirements-services.lock`, and remove the special commit assertion after confirming the new release is outside the advisory's affected range.
