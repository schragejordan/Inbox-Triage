import os
from pathlib import Path

import pytest
import yaml


REPO_ROOT = Path(__file__).resolve().parents[1]
GENERATED_DIRECTORIES = {
    ".git", ".venv", "venv", "node_modules", "__pycache__", "build", "dist",
    ".pytest_cache", ".mypy_cache", ".ruff_cache", ".tox", ".nox",
}


def find_manifests(pattern):
    for directory, subdirectories, filenames in os.walk(REPO_ROOT):
        if "pyvenv.cfg" in filenames:
            subdirectories.clear()
            continue
        subdirectories[:] = [
            name for name in subdirectories if name not in GENERATED_DIRECTORIES
        ]
        for filename in filenames:
            if Path(filename).match(pattern):
                yield (Path(directory) / filename).relative_to(REPO_ROOT)


@pytest.fixture(scope="module")
def dependabot():
    config = REPO_ROOT / ".github" / "dependabot.yml"
    return yaml.safe_load(config.read_text(encoding="utf-8"))


def test_dependabot_version(dependabot):
    assert type(dependabot["version"]) is int
    assert dependabot["version"] == 2


def test_pip_manifest_coverage(dependabot):
    expected_directories = {
        Path("/", manifest.parent).as_posix()
        for manifest in find_manifests("requirements*.txt")
    }
    updates = dependabot["updates"]
    assert expected_directories, "Expected at least one pip requirements file"
    assert all(update["package-ecosystem"] == "pip" for update in updates)
    assert sorted(update["directory"] for update in updates) == sorted(expected_directories)


def test_weekly_schedule(dependabot):
    for update in dependabot["updates"]:
        assert update["schedule"]["interval"] == "weekly"


def test_pull_request_limit(dependabot):
    for update in dependabot["updates"]:
        limit = update["open-pull-requests-limit"]
        assert type(limit) is int
        assert limit == 5


def test_minor_and_patch_group(dependabot):
    for update in dependabot["updates"]:
        update_types = update["groups"]["minor-and-patch"]["update-types"]
        assert sorted(update_types) == ["minor", "patch"]


def test_npm_audit_applicability():
    manifests = sorted(path.as_posix() for path in find_manifests("package.json"))
    assert not manifests, (
        f"Found npm manifests: {', '.join(manifests)}. "
        "Add npm Dependabot coverage and a CI audit gate using "
        "npm audit --omit=dev --audit-level=high."
    )
