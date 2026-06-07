Develop a new Bash script using argc for argument parsing.

The script path is: $ARGUMENTS

If `$ARGUMENTS` is empty, ask the user for the destination path before continuing.

## Step 1: Load the argc reference

Run the following and read its output — this is the argc annotation reference you will use when writing the script:

```bash
cladev compose -s argc --package PLACEHOLDER
```

## Step 2: Choose additional stanzas

Present the following non-Python stanzas to the user and ask which (if any) to include alongside `argc`. (`argc` is always included; Python-specific stanzas are omitted from this list.)

- `beads` — Beads (bd) task-driven development: create tasks before implementing
- `git-local` — local-only commit policy: commit freely, never push without request
- `xdg-config` — XDG config file convention: `~/.config/<name>/config.toml`, layered resolution

## Step 3: Ask for development instructions

Ask the user to describe what the script should do. Gather:

1. **One-line description** — used in the `@describe` annotation
2. **Subcommands** — list each subcommand name and what it does; if none, the script uses top-level options/args only
3. **Global flags/options** — e.g. `--dry-run`, `--verbose`, `--config`
4. **Dependencies** — any PyPI packages needed (the script is a `uv`-managed PEP 723 script)
5. **Implementation instructions** — full description of the desired behavior; ask as many clarifying questions as needed before proceeding

## Step 4: Scaffold and implement

Derive `<name>` as the basename of the path without extension. Then run:

```bash
cladev script <path> [dep1 dep2 ...]
cladev compose -s argc[,selected-stanzas] -p <name> -d "<description>" -o CLAUDE.md
```

Show the generated CLAUDE.md.

Before writing any annotations, remind yourself of the critical argc gotcha: **short option (`-s`) must come before long option (`--long`) in every `@option` and `@flag` line.** Reversed order silently drops the short alias with no error.

Then replace the uv-generated stub with the complete script implementation based on the user's instructions. The script must include:

- `#!/usr/bin/env -S uv run --script` shebang (already applied by `cladev script`)
- `# @describe` annotation with the description
- `SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"` if the script references sibling files
- `# @flag -n --dry-run  Print what would be done without making changes` (if the script mutates anything)
- `_dry() { [[ "${argc_dry_run:-0}" -eq 1 ]]; }` helper
- Fully annotated and implemented subcommand functions (not stubs)
- `eval "$(argc --argc-eval "$0" "$@")"` dispatch at the end

Implement the full logic — do not leave placeholder stubs or TODO comments.
