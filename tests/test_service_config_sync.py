import json
import os
import subprocess
from pathlib import Path

ROOT = Path(__file__).parents[1]


def test_external_and_packaged_service_registries_are_identical() -> None:
    packaged = (ROOT / "hearttwin" / "services.yaml").read_text(encoding="utf-8")
    external = (ROOT / "configs" / "services.yaml").read_text(encoding="utf-8")
    assert external == packaged


def test_bootstrap_clones_the_complete_compatibility_inventory(tmp_path) -> None:
    fake_bin = tmp_path / "bin"
    fake_bin.mkdir()
    commands = tmp_path / "git-commands.txt"
    git = fake_bin / "git"
    git.write_text('#!/usr/bin/env bash\nprintf "%s\\n" "$*" >> "$BOOTSTRAP_GIT_LOG"\n')
    git.chmod(0o755)
    env = {**os.environ, "PATH": str(fake_bin) + os.pathsep + os.environ["PATH"],
           "BOOTSTRAP_GIT_LOG": str(commands)}
    subprocess.run(["bash", str(ROOT / "scripts/bootstrap_services.sh"), str(tmp_path / "services")],
                   cwd=tmp_path, env=env, check=True, capture_output=True, timeout=15)
    expected = json.loads((ROOT / "configs/compatibility-lock.json").read_text())["repositories"]
    urls = [command.split()[5] for command in commands.read_text().splitlines()]
    assert urls == [f"https://github.com/Virelion-Biotech/{item['name']}.git" for item in expected]



def test_render_config_persists_cardibridge_event_store() -> None:
    import yaml

    config = yaml.safe_load((ROOT / "render.yaml").read_text(encoding="utf-8"))
    services = config["services"]
    service = next(item for item in services if item.get("name") == "hearttwin-virelion")
    env = {
        item["key"]: item.get("value")
        for item in service.get("envVars", [])
        if "value" in item
    }
    disk = service["disk"]
    path = env["CARDIBRIDGE_STORE_PATH"]
    assert path.startswith(disk["mountPath"].rstrip("/") + "/")
    assert path != ":memory:"



def test_production_image_installs_both_committed_locks() -> None:
    dockerfile = (ROOT / "Dockerfile").read_text(encoding="utf-8")
    assert "uv sync --locked" in dockerfile
    assert "--extra patient-native" in dockerfile
    assert "requirements-services.lock" in dockerfile
    assert "uv pip check" in dockerfile
    assert "requirements-services.txt" not in dockerfile


def test_frozen_stack_uses_python_compatible_locked_service_graphs() -> None:
    workflow = (ROOT / ".github" / "workflows" / "hearttwin-integration.yml").read_text(encoding="utf-8")
    assert "uv sync --locked --extra dev --extra patient-native" in workflow
    assert 'service_lock="requirements-services.lock"' in workflow
    assert 'uv pip compile' in workflow
    assert '--python-version "$MATRIX_PYTHON_VERSION"' in workflow
    assert "uv pip check" in workflow
    assert "production-image:" in workflow
    assert "docker build" in workflow
