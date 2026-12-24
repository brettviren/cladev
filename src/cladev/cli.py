"""cladev CLI — Click command group and subcommands."""

from __future__ import annotations

import os
import sys

import click

from cladev import compose as _compose
from cladev import install as _install
from cladev import scaffold as _scaffold
from cladev.completers import complete_dir, complete_file, complete_prompt, complete_stanzas
from cladev.completions import add_completions


@click.group()
@click.option("-n", "--dry-run", is_flag=True, help="Print what would be done without making any changes.")
@click.pass_context
def cli(ctx: click.Context, dry_run: bool) -> None:
    """Create and maintain Python scripts, packages, and CLAUDE.md via uv.

    Commands are idempotent: re-running on existing files is safe.
    """
    ctx.ensure_object(dict)
    ctx.obj["dry_run"] = dry_run


@cli.command()
@click.argument("name", shell_complete=complete_file)
@click.argument("deps", nargs=-1)
@click.pass_context
def script(ctx: click.Context, name: str, deps: tuple[str, ...]) -> None:
    """Create or update a self-contained Python script file.

    Runs uv init --script, enforces the uv run shebang, inserts a Python
    mode line for non-.py files, and installs any dependencies.
    """
    rc = _scaffold.init_script(name, deps, ctx.obj["dry_run"])
    sys.exit(rc)


@cli.command()
@click.argument("name", shell_complete=complete_dir)
@click.argument("deps", nargs=-1)
@click.pass_context
def project(ctx: click.Context, name: str, deps: tuple[str, ...]) -> None:
    """Create or update a Python package directory.

    Runs uv init --package, sets the README entry to README.org format,
    removes an empty README.md if present, and installs any dependencies.
    """
    rc = _scaffold.init_project(name, deps, ctx.obj["dry_run"])
    sys.exit(rc)


@cli.command("stanzas")
@click.option("--stanzas-dir", "stanzas_dir", default=None, envvar="CLADEV_STANZAS_DIR",
              shell_complete=complete_dir,
              help="Directory containing stanza files.")
def list_stanzas(stanzas_dir: str | None) -> None:
    """List available stanzas for CLAUDE.md composition."""
    items = _compose.list_stanzas(stanzas_dir)
    if not items:
        click.echo("No stanzas found.")
        return
    if stanzas_dir or os.environ.get("CLADEV_STANZAS_DIR"):
        d = _compose.stanzas_dir(stanzas_dir)
        click.echo(f"Available stanzas ({d}):")
    else:
        click.echo("Available stanzas:")
    for item in items:
        click.echo(f"  {item['name']:<20}  {item['description'] or '(no description)'}")


@cli.command()
@click.option("-s", "--stanzas", "stanza_names", required=True, shell_complete=complete_stanzas,
              help="Comma-separated stanza names to include.")
@click.option("-p", "--package", default="PACKAGE",
              help="Package name, substituted for {{PACKAGE}}.")
@click.option("-c", "--command", default=None,
              help="CLI command name for {{COMMAND}} (defaults to package name).")
@click.option("-d", "--description", default="",
              help="One-line project description (added as header).")
@click.option("-o", "--out", default=None, shell_complete=complete_file,
              help="Output file path (default: stdout).")
@click.option("--stanzas-dir", "stanzas_dir", default=None, envvar="CLADEV_STANZAS_DIR",
              shell_complete=complete_dir,
              help="Directory containing stanza files.")
@click.pass_context
def compose(
    ctx: click.Context,
    stanza_names: str,
    package: str,
    command: str | None,
    description: str,
    out: str | None,
    stanzas_dir: str | None,
) -> None:
    """Compose a CLAUDE.md from stanzas.

    Use 'cladev stanzas' to see available options.
    """
    if ctx.obj["dry_run"]:
        names = [n.strip() for n in stanza_names.split(",")]
        dest = out or "stdout"
        click.echo(f"[dry-run] would write {len(names)} stanzas to {dest}")
        return

    cmd = command or package
    names = [n.strip() for n in stanza_names.split(",")]
    try:
        content = _compose.compose(names, package, cmd, description, stanzas_dir)
    except FileNotFoundError as e:
        click.echo(str(e), err=True)
        sys.exit(1)

    if out:
        with open(out, "w") as f:
            f.write(content)
        click.echo(f"Wrote CLAUDE.md to: {out}", err=True)
    else:
        click.echo(content, nl=False)


@cli.command()
@click.argument("name", required=False, shell_complete=complete_prompt)
@click.option("-l", "--list", "list_prompts", is_flag=True,
              help="List available prompts instead of showing one.")
@click.option("-p", "--package", default="PACKAGE",
              help="Package name for {{PACKAGE}} substitution.")
@click.option("-c", "--command", default=None,
              help="CLI command name for {{COMMAND}} (defaults to package name).")
@click.option("--prompts-dir", "prompts_dir", default=None, envvar="CLADEV_PROMPTS_DIR",
              shell_complete=complete_dir,
              help="Directory containing prompt files.")
def prompt(
    name: str | None,
    list_prompts: bool,
    package: str,
    command: str | None,
    prompts_dir: str | None,
) -> None:
    """Show a prompt template, with variable substitution applied.

    Use --list to see available prompts.
    """
    if list_prompts:
        items = _compose.list_prompts(prompts_dir)
        if not items:
            click.echo("No prompts found.")
            return
        if prompts_dir or os.environ.get("CLADEV_PROMPTS_DIR"):
            d = _compose.prompts_dir(prompts_dir)
            click.echo(f"Available prompts ({d}):")
        else:
            click.echo("Available prompts:")
        for item in items:
            click.echo(f"  {item['name']:<20}  {item['description'] or '(no description)'}")
        return

    if not name:
        click.echo("Error: provide a prompt name or use --list to see options.", err=True)
        sys.exit(1)

    cmd = command or package
    try:
        content = _compose.render_prompt(name, package, cmd, prompts_dir)
    except FileNotFoundError as e:
        click.echo(str(e), err=True)
        sys.exit(1)

    click.echo(content, nl=False)


@cli.command()
@click.option("--user", is_flag=True,
              help="Install into ~/.claude/ instead of ./.claude/")
@click.option("-f", "--force", is_flag=True,
              help="Overwrite existing files.")
@click.pass_context
def setup(ctx: click.Context, user: bool, force: bool) -> None:
    """Install cladev's Claude Code commands into a .claude/ directory.

    By default installs into ./.claude/commands/ (current project scope).
    Use --user to install into ~/.claude/commands/ (user-global scope).
    """
    rc = _install.setup(user=user, force=force, dry_run=ctx.obj["dry_run"])
    sys.exit(rc)


add_completions(cli, "cladev")
