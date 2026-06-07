"""cladev setup: install Claude Code command files into a .claude/ directory."""

from __future__ import annotations

import importlib.resources
import sys
from pathlib import Path


def _commands_source():
    """Return a Traversable for the package's commands/ directory.

    Works for both editable (uv run cladev) and installed (cladev) contexts
    because setuptools resolves importlib.resources to src/cladev/ in both.
    """
    return importlib.resources.files("cladev").joinpath("commands")


def setup(user: bool, force: bool, dry_run: bool) -> int:
    target_base = Path.home() / ".claude" if user else Path(".claude")

    if not target_base.is_dir():
        scope = "~/.claude" if user else "./.claude"
        print(f"Error: {scope} not found. Create it first or run from a project root.", file=sys.stderr)
        return 1

    commands_dir = target_base / "commands"
    if not commands_dir.exists():
        if dry_run:
            print(f"[dry-run] would create {commands_dir}")
        else:
            commands_dir.mkdir()
            print(f"Created {commands_dir}")

    source = _commands_source()
    would_install = []
    would_skip = []
    installed = []
    skipped = []

    for item in sorted(source.iterdir(), key=lambda p: p.name):
        if not item.name.endswith(".md"):
            continue
        dest = commands_dir / item.name
        if dest.exists() and not force:
            would_skip.append(item.name)
            skipped.append(item.name)
            if dry_run:
                print(f"[dry-run] would skip (exists): {item.name}  (use --force to overwrite)")
            continue
        action = "overwrite" if dest.exists() else "install"
        would_install.append(item.name)
        if dry_run:
            print(f"[dry-run] would {action}: {item.name} → {dest}")
        else:
            dest.write_bytes(item.read_bytes())
            installed.append(item.name)

    if dry_run:
        total = len(would_install) + len(would_skip)
        print(f"\n[dry-run] {len(would_install)}/{total} would be installed into {commands_dir}")
        return 0

    for name in installed:
        print(f"  installed: {name}")
    for name in skipped:
        print(f"  skipped (exists): {name}  (use --force to overwrite)")

    total = len(installed) + len(skipped)
    print(f"\n{len(installed)}/{total} command(s) installed into {commands_dir}")
    return 0
