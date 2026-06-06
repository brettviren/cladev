---
name: pytest
description: pytest conventions - tests in tests/, run with uv run pytest
vars: [PACKAGE]
---

Tests live in `tests/` and run with `uv run pytest`. Write tests for new functionality. Keep tests focused and independent; avoid mocking internals.
