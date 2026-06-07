Initialize a new Python package with scaffold and CLAUDE.md.

## Step 1: Run the stanza list

Run `cladev stanzas` to get the current list. Do NOT ask the user to read the tool output
directly — read it yourself and present the options formatted in your own response text.

## Step 2: Ask the user (in a single message)

Gather everything in one ask. In your message, present the stanzas as a formatted list
(not a raw tool dump) using the descriptions from the `cladev stanzas` output. For example:

**Core (recommended for almost all packages):**
- `uv` — uv-based development workflow
- `click-cli` — Click CLI structure and conventions
- `code-layering` — layered architecture, no business logic in CLI modules

**Testing / config:**
- `pytest` — pytest conventions
- `xdg-config` — XDG config file at `~/.config/<pkg>/config.toml`

**UI extensions (add only if the project needs one):**
- `textual-tui` — TUI via Textual
- `flask-web` — web UI via Flask

**Workflow:**
- `beads` — task-driven development with `bd`
- `git-local` — local-only commit policy

Then ask for:

1. **Package name** — Python identifier (e.g. `mypackage`)
2. **CLI command name** — if different from the package name; leave blank to use the same
3. **One-line description** — used as the CLAUDE.md header
4. **Stanzas to include** — suggest `uv,click-cli,code-layering` as the minimum; the user
   can add from the list above based on their project's needs

Proceed with defaults (minimum stanzas, command = package name) without asking again.

## Step 3: Scaffold the package

```bash
cladev project <name>
cladev compose -s <stanzas> -p <name> -c <cmd> -d "<desc>" -o <name>/CLAUDE.md
```

Show the full contents of the generated `<name>/CLAUDE.md`.

## Step 4: Offer a starter prompt

In your response, ask the user which template fits:

- **build-first** — design is already clear, ready to implement
- **design-first** — architecture questions still open, planning phase first

Run `cladev prompt <choice> -p <name>` and show the output.

Then tell the user explicitly in your response:

> Copy the prompt above. Replace the `[Replace this section...]` line with a description
> of what **<name>** should do. Open a new Claude Code session inside the `<name>/`
> directory and paste the filled-in prompt as your **first message**.
