Recompose or update CLAUDE.md for the current project using `cladev`.

## Step 1: Run the stanza list

Run `cladev stanzas` to get the current list. Do NOT ask the user to read the tool output
directly — read it yourself and present the options formatted in your own response text.

## Step 2: Read any existing CLAUDE.md

If a CLAUDE.md already exists, read it to infer which stanzas are currently active and
suggest them as the starting selection.

## Step 3: Ask the user (in a single message)

Present the stanza options formatted in your own words (not a raw tool dump). Ask for:

1. **Package name** — for `{{PACKAGE}}` substitution
2. **CLI command name** — for `{{COMMAND}}`; defaults to package name
3. **Stanzas to include** — show the list from your own text

## Step 4: Compose and show the result

```bash
cladev compose -s <stanzas> -p <name> -c <cmd> -o CLAUDE.md
```

Show the full contents of the generated CLAUDE.md.
