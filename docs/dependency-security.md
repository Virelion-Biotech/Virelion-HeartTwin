# Dependency security notes

## CVE-2026-137940: removed from the default service dependency graph

**Status:** remediated for the standard HeartTwin service installation by removing Pillow from that install graph. This does not claim that the upstream Pillow release itself has been patched.

- CVE-2026-137940 affects Pillow versions through 13.0.0 when an application executes ImageMath integer division or modulo against a mode-`I` image containing `INT32_MIN` with a divisor of `-1`. The resulting hardware exception can terminate the process.
- Pillow entered the HeartTwin service lock through Matplotlib, which CardioScore had declared as a mandatory dependency. A repository-wide source search found Matplotlib used in CardioScore's validation plotting script, not its core scoring package.
- CardioScore now moves Matplotlib and Seaborn to an explicit `visualization` extra. The normal HeartTwin component installation does not request component extras, so the production service graph does not install Matplotlib or Pillow.
- The standard Python 3.10–3.12 support matrix is retained. No unpatched Pillow source is vendored, and the service vulnerability audit no longer suppresses CVE-2026-137940.
- Dependency hygiene now fails if Pillow re-enters `requirements-services.lock`, and runs `pip-audit --strict` against the complete PyPI portion of that lock without an advisory ignore.

**Scope boundary:** an operator who separately installs CardioScore's optional `visualization` extra may bring Matplotlib and Pillow back into that separate environment until the upstream fixed Pillow release is available. That is not part of the supported default HeartTwin service image. The stack itself does not use Pillow's `ImageMath` API; do not use that API on untrusted TIFF-derived mode-`I` images in any environment until the package-level fix is installed.
