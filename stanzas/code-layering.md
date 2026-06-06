---
name: code-layering
description: Layered architecture - no business logic in CLI or UI modules
vars: []
---

The implementation is well factored and layered. CLI and UI modules contain no data processing logic; that logic lives in separate Python modules. As new functionality is added or reused across commands, it is factored out — follow DRY, not copy-paste.
