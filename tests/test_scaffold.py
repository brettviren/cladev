"""Tests for scaffold module."""

from pathlib import Path

from cladev.scaffold import project_policy


def _make_project(tmp_path: Path) -> Path:
    proj = tmp_path / "myapp"
    proj.mkdir()
    (proj / "pyproject.toml").write_text('readme = "README.md"\n')
    return proj


def test_project_policy_creates_gitignore_with_required_entries(tmp_path):
    proj = _make_project(tmp_path)

    rc = project_policy(str(proj), dry_run=False)

    assert rc == 0
    lines = (proj / ".gitignore").read_text().splitlines()
    assert ".claude" in lines
    assert ".beads" in lines
    assert ".venv" in lines
    assert "uv.lock" in lines
    assert ".python-version" in lines


def test_project_policy_adds_missing_entries_to_existing_gitignore(tmp_path):
    proj = _make_project(tmp_path)
    (proj / ".gitignore").write_text("*.pyc\n.venv\n")

    project_policy(str(proj), dry_run=False)

    lines = (proj / ".gitignore").read_text().splitlines()
    assert lines.count(".venv") == 1
    assert ".claude" in lines
    assert ".beads" in lines
    assert "*.pyc" in lines


def test_project_policy_leaves_gitignore_untouched_when_entries_present(tmp_path):
    proj = _make_project(tmp_path)
    project_policy(str(proj), dry_run=False)
    original = (proj / ".gitignore").read_text()

    project_policy(str(proj), dry_run=False)

    assert (proj / ".gitignore").read_text() == original


def test_project_policy_dry_run_does_not_write_gitignore(tmp_path):
    proj = _make_project(tmp_path)

    project_policy(str(proj), dry_run=True)

    assert not (proj / ".gitignore").exists()
