"""Script and project creation/update logic."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path


def _run(cmd: list[str], dry_run: bool, dry_msg: str) -> int:
    if dry_run:
        print(f"[dry-run] {dry_msg}")
        return 0
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        print(result.stderr.strip(), file=sys.stderr)
    return result.returncode


# ---------------------------------------------------------------------------
# Script subcommand
# ---------------------------------------------------------------------------

def script_init(name: str, dry_run: bool) -> int:
    cmd = ["uv", "init", "--script", name]
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        if "is already a PEP 723 script" in result.stderr or "is already a PEP 723 script" in result.stdout:
            return 0
        print(result.stderr.strip(), file=sys.stderr)
        return result.returncode
    if dry_run:
        print(f"[dry-run] uv init --script {name}")
    return 0


def script_policy(name: str, dry_run: bool) -> int:
    p = Path(name)
    if not p.exists():
        if dry_run:
            print(f"[dry-run] would apply script policy to (not yet created): {name}")
            return 0
        print(f"Error: script file not found: {name}", file=sys.stderr)
        return 1

    shebang = "#!/usr/bin/env -S uv run --script"
    mode_line = "# -*- python -*-"
    is_py = name.endswith(".py")

    lines = p.read_text().splitlines()
    new_lines = []
    changed = False
    idx = 0

    if lines and lines[0].startswith("#!"):
        if lines[0] != shebang:
            changed = True
        idx = 1
    else:
        changed = True

    new_lines.append(shebang)

    if not is_py:
        if idx < len(lines) and lines[idx] == mode_line:
            new_lines.append(mode_line)
            idx += 1
        else:
            new_lines.append(mode_line)
            changed = True

    new_lines.extend(lines[idx:])

    if not changed:
        if not p.stat().st_mode & 0o111:
            if dry_run:
                print(f"[dry-run] would chmod +x {name}")
            else:
                p.chmod(p.stat().st_mode | 0o755)
                print(f"Made executable: {name}")
        return 0

    if dry_run:
        print(f"[dry-run] would update shebang/mode line in: {name}")
        return 0

    p.write_text("\n".join(new_lines) + "\n")
    p.chmod(p.stat().st_mode | 0o755)
    print(f"Policy applied: {name}")
    return 0


def script_deps(name: str, deps: tuple[str, ...], dry_run: bool) -> int:
    if not deps:
        return 0
    return _run(
        ["uv", "add"] + list(deps) + ["--script", name],
        dry_run,
        f"uv add {' '.join(deps)} --script {name}",
    )


def init_script(name: str, deps: tuple[str, ...], dry_run: bool) -> int:
    if (rc := script_init(name, dry_run)) != 0:
        return rc
    if (rc := script_policy(name, dry_run)) != 0:
        return rc
    return script_deps(name, deps, dry_run)


# ---------------------------------------------------------------------------
# Project subcommand
# ---------------------------------------------------------------------------

def project_init(name: str, dry_run: bool) -> int:
    if dry_run:
        print(f"[dry-run] uv init {name} --package --app --build-backend setuptools")
        return 0
    result = subprocess.run(
        ["uv", "init", name, "--package", "--app", "--build-backend", "setuptools"],
        capture_output=True, text=True,
    )
    if result.returncode != 0:
        if "Project is already initialized" in result.stderr or "Project is already initialized" in result.stdout:
            return 0
        print(result.stderr.strip(), file=sys.stderr)
        return result.returncode
    return 0


def project_policy(name: str, dry_run: bool) -> int:
    toml = Path(name) / "pyproject.toml"
    if not toml.exists():
        if dry_run:
            print(f"[dry-run] would apply project policy to (not yet created): {toml}")
            return 0
        print(f"Error: {toml} not found", file=sys.stderr)
        return 1

    old_entry = 'readme = "README.md"'
    new_entry = 'readme = {file = "README.org", content-type = "text/org"}'
    text = toml.read_text()
    if old_entry in text:
        if dry_run:
            print(f"[dry-run] would update readme entry in {toml}")
        else:
            toml.write_text(text.replace(old_entry, new_entry))
            print(f"Updated readme entry in {toml}")

    readme_org = Path(name) / "README.org"
    if not readme_org.exists():
        if dry_run:
            print(f"[dry-run] would create empty {readme_org}")
        else:
            readme_org.touch()
            print(f"Created empty {readme_org}")

    readme_md = Path(name) / "README.md"
    if readme_md.exists():
        if readme_md.stat().st_size == 0:
            if dry_run:
                print(f"[dry-run] would remove empty {readme_md}")
            else:
                readme_md.unlink()
                print(f"Removed empty {readme_md}")
        else:
            print(f"Note: {readme_md} has content, leaving in place")

    gitignore = Path(name) / ".gitignore"
    required_entries = [".claude", ".beads", ".venv", "*.egg-info","*.py[oc]",
                        "__pycache__",".envrc",".direnv","dist","wheels","build",
                        "uv.lock",".python-version"]
    existing_lines = gitignore.read_text().splitlines() if gitignore.exists() else []
    missing_entries = [e for e in required_entries if e not in existing_lines]
    if missing_entries:
        if dry_run:
            print(f"[dry-run] would add to {gitignore}: {', '.join(missing_entries)}")
        else:
            with gitignore.open("a") as f:
                if existing_lines and existing_lines[-1] != "":
                    f.write("\n")
                for entry in missing_entries:
                    f.write(f"{entry}\n")
            print(f"Added to {gitignore}: {', '.join(missing_entries)}")

    return 0


def project_deps(name: str, deps: tuple[str, ...], dry_run: bool) -> int:
    if not deps:
        return 0
    return _run(
        ["uv", "add"] + list(deps) + ["--directory", name],
        dry_run,
        f"uv add {' '.join(deps)} --directory {name}",
    )


def init_project(name: str, deps: tuple[str, ...], dry_run: bool) -> int:
    if (rc := project_init(name, dry_run)) != 0:
        return rc
    if (rc := project_policy(name, dry_run)) != 0:
        return rc
    return project_deps(name, deps, dry_run)
