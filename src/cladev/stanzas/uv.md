---
name: uv
description: uv-based development workflow (sync, test, run)
vars: [PACKAGE, COMMAND]
---

{{PACKAGE}} uses `uv` for development.

```
uv sync              # update development area after changes to pyproject.toml
uv run pytest        # run unit tests
uv run {{COMMAND}}  # run CLI
```
