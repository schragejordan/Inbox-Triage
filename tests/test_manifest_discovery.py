from pathlib import Path

from evals import test_dependabot as dependabot_eval


def test_manifest_discovery_includes_nested_project_files(tmp_path, monkeypatch):
    monkeypatch.setattr(dependabot_eval, "REPO_ROOT", tmp_path)
    project = tmp_path / "services" / "triage"
    project.mkdir(parents=True)
    (project / "package.json").touch()
    (project / "requirements-dev.txt").touch()
    (project / "package-lock.json").touch()

    assert list(dependabot_eval.find_manifests("package.json")) == [
        Path("services/triage/package.json"),
    ]
    assert list(dependabot_eval.find_manifests("requirements*.txt")) == [
        Path("services/triage/requirements-dev.txt"),
    ]


def test_manifest_discovery_skips_dependencies_and_virtualenvs(tmp_path, monkeypatch):
    monkeypatch.setattr(dependabot_eval, "REPO_ROOT", tmp_path)
    virtualenv = tmp_path / "custom-python-env"
    virtualenv.mkdir()
    (virtualenv / "pyvenv.cfg").touch()
    for directory in (tmp_path / "node_modules" / "dependency", virtualenv / "lib"):
        directory.mkdir(parents=True)
        (directory / "package.json").touch()
        (directory / "requirements.txt").touch()

    assert list(dependabot_eval.find_manifests("package.json")) == []
    assert list(dependabot_eval.find_manifests("requirements*.txt")) == []
