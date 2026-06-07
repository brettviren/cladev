"""Stanza and prompt file loading, frontmatter parsing, and composition."""

from __future__ import annotations

import importlib.resources
import os
import re
from pathlib import Path
from typing import Iterator

import platformdirs
import tomllib


def _config_path() -> Path:
    return Path(platformdirs.user_config_dir("cladev")) / "config.toml"


def _load_config() -> dict:
    p = _config_path()
    if p.exists():
        return tomllib.loads(p.read_text())
    return {}


def _resolve_dir(cli_value: str | None, env_var: str, config_key: str, package_subdir: str) -> Path:
    if cli_value:
        return Path(cli_value)
    env = os.environ.get(env_var)
    if env:
        return Path(env)
    cfg = _load_config()
    if config_key in cfg:
        return Path(cfg[config_key])
    return importlib.resources.files("cladev").joinpath(package_subdir)


def stanzas_dir(cli_value: str | None = None) -> Path:
    return _resolve_dir(cli_value, "CLADEV_STANZAS_DIR", "stanzas_dir", "stanzas")


def prompts_dir(cli_value: str | None = None) -> Path:
    return _resolve_dir(cli_value, "CLADEV_PROMPTS_DIR", "prompts_dir", "prompts")


def _strip_frontmatter(text: str) -> str:
    if not text.startswith("---\n"):
        return text
    end = text.find("\n---\n", 4)
    if end == -1:
        return text
    return text[end + 5:]


def _get_fm_field(text: str, field: str) -> str:
    if not text.startswith("---\n"):
        return ""
    end = text.find("\n---\n", 4)
    if end == -1:
        return ""
    fm = text[4:end]
    for line in fm.splitlines():
        if line.startswith(f"{field}:"):
            return line[len(field) + 1:].strip()
    return ""


def _apply_vars(text: str, package: str, command: str) -> str:
    text = text.replace("{{PACKAGE}}", package)
    text = text.replace("{{COMMAND}}", command)
    return text


def _iter_md_files(directory: Path) -> Iterator[Path]:
    try:
        # Works for both real Path and importlib.resources Traversable
        items = sorted(directory.iterdir(), key=lambda p: p.name)
    except (FileNotFoundError, NotADirectoryError):
        return
    for item in items:
        if item.name.endswith(".md"):
            yield item


def list_stanzas(cli_stanzas_dir: str | None = None) -> list[dict]:
    d = stanzas_dir(cli_stanzas_dir)
    results = []
    for f in _iter_md_files(d):
        text = f.read_text()
        results.append({
            "name": f.name[:-3],
            "description": _get_fm_field(text, "description"),
            "vars": _get_fm_field(text, "vars"),
        })
    return results


def list_prompts(cli_prompts_dir: str | None = None) -> list[dict]:
    d = prompts_dir(cli_prompts_dir)
    results = []
    for f in _iter_md_files(d):
        text = f.read_text()
        results.append({
            "name": f.name[:-3],
            "description": _get_fm_field(text, "description"),
        })
    return results


def compose(
    stanza_names: list[str],
    package: str,
    command: str,
    description: str = "",
    cli_stanzas_dir: str | None = None,
) -> str:
    d = stanzas_dir(cli_stanzas_dir)
    parts = []

    if description:
        parts.append(f"# {package}\n\n{description}\n")

    for name in stanza_names:
        f = d / f"{name}.md"
        if not f.is_file():
            raise FileNotFoundError(f"Stanza not found: '{name}' (looked in {d})")
        text = f.read_text()
        parts.append(_apply_vars(_strip_frontmatter(text), package, command))

    return "\n".join(parts)


def render_prompt(
    name: str,
    package: str,
    command: str,
    cli_prompts_dir: str | None = None,
) -> str:
    d = prompts_dir(cli_prompts_dir)
    f = d / f"{name}.md"
    if not f.is_file():
        raise FileNotFoundError(f"Prompt not found: '{name}' (looked in {d})")
    text = f.read_text()
    return _apply_vars(_strip_frontmatter(text), package, command)
