"""Tests for install module."""

import io
import sys
from pathlib import Path

import pytest

from cladev.install import setup, _commands_source


def test_commands_source_has_md_files():
    src = _commands_source()
    names = [f.name for f in src.iterdir() if f.name.endswith(".md")]
    assert len(names) > 0
    assert "pkg-init.md" in names
    assert "sh-argc.md" in names


def test_setup_error_when_no_claude_dir(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    rc = setup(user=False, force=False, dry_run=False)
    assert rc == 1


def test_setup_installs_files(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)
    (tmp_path / ".claude").mkdir()

    rc = setup(user=False, force=False, dry_run=False)

    assert rc == 0
    commands_dir = tmp_path / ".claude" / "commands"
    assert commands_dir.is_dir()
    md_files = list(commands_dir.glob("*.md"))
    assert len(md_files) > 0


def test_setup_skips_existing_without_force(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)
    (tmp_path / ".claude" / "commands").mkdir(parents=True)
    existing = tmp_path / ".claude" / "commands" / "pkg-init.md"
    existing.write_text("old content")

    setup(user=False, force=False, dry_run=False)

    assert existing.read_text() == "old content"


def test_setup_force_overwrites(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    (tmp_path / ".claude" / "commands").mkdir(parents=True)
    existing = tmp_path / ".claude" / "commands" / "pkg-init.md"
    existing.write_text("old content")

    setup(user=False, force=True, dry_run=False)

    assert existing.read_text() != "old content"


def test_setup_dry_run_writes_nothing(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    (tmp_path / ".claude").mkdir()

    setup(user=False, force=False, dry_run=True)

    assert not (tmp_path / ".claude" / "commands").exists()
