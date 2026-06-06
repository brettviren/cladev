Recompose or update CLAUDE.md for the current project using `pyinit`.

1. Run `pyinit stanzas` and show the available stanzas.
2. Ask the user which stanzas to include. If a CLAUDE.md already exists, read it to suggest which stanzas are currently active.
3. Confirm the package name and CLI command name for variable substitution.
4. Run: `pyinit compose --stanzas <list> --package <name> --command <cmd> --out CLAUDE.md`
5. Show the resulting CLAUDE.md.
