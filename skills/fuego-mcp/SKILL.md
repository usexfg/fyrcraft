---
name: fuego-mcp
description: Maintain, diagnose and verify the Fuego source MCP server. Use for fuego-mcp tools, MCP stdio/schema failures, source-root configuration, secure file access or tool context drift.
---

# Fuego MCP

Use the developer plugin's MCP 2.0 runtime. Set FUEGO_ROOT to the absolute suite checkout and optionally FUEGO_VALISE_ROOT to Valise. Run `npm ci --ignore-scripts --no-audit --no-fund` in the plugin's mcp directory, then `npm test`. Node 22+ and ripgrep are required. Keep all twelve tools read-only and do not expose live transaction or arbitrary command execution.

Preserve existing tool names. Use source-backed context tools and `fuego_retrieve_context`; old embedded documentation is not authoritative. Check `fuego_health` for configured projects. Use `project: valise` for Valise file/search/retrieval tools. An absent source root must produce an explicit error.

Enforce realpath containment, separator-aware boundaries, sensitive-file exclusion, no followed symlinks in enumeration, input limits, bounded output and timeouts. Execute ripgrep with argument arrays and shell disabled. Return MCP errors with isError, validate arguments through the current SDK's raw schema shape, and keep stdout exclusively for the protocol.

Run stdio discovery/call tests and regressions for injection, sibling-prefix traversal, symlink escape, dotenv/wallet files, malformed arguments and read limits after changes. Recheck dependencies before an upgrade, preserve a lockfile, and test with the official SDK client.

Read [current-protocol.md](references/current-protocol.md) and [workflow.md](references/workflow.md). Run `python3 scripts/harness.py --root /absolute/plugin-mcp --execute-gates` for runtime gates.
