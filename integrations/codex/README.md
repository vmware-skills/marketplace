# Codex: local MCP and a self-built Bot

English · [简体中文](README-CN.md) · [All hosts](../../docs/agent-hosts.md)

## Deployment and data boundaries

Local desktop/CLI MCP runs on the Codex executor; the SDK controls local Codex, not a deployed chat service. Local MCP is not a local model: prompts, arguments, tool results/errors and host-accessible files/screenshots may reach model, log/trace or sharing recipients. Read the [shared preparation and risk table](../../docs/mcp-preparation.md) first. Fix executor, read-only account/target, model/provider, minimal outbound fields, recipients/retention, hard budgets, import side effects and rollback. STDIO normally needs no port/dedicated VM; read/offline/TLS do not imply zero egress or host isolation. Check dependencies and GUI PATH before approved startup, tools/list and one bounded request; none was performed here.


Documentation snapshot: 2026-11-30. Locally observed: Codex CLI **0.169.0**, `mcp` and `mcp add --help` only. No configuration, login, server startup, SDK/model call or VMware connection was performed. Actual SDK version, desktop build and runtime compatibility are untested.

## Route A — desktop / CLI MCP

The [official MCP guide](https://developers.openai.com/codex/mcp/) documents local STDIO and Streamable HTTP, user `~/.codex/config.toml`, and trusted-project `.codex/config.toml`. Local clients on the same Codex host share configuration; hosted/cloud access needs separate connectivity. Current documentation calls the desktop surface ChatGPT desktop; names and menus can differ in older Codex builds.

Use [monitor-mcp.example.toml](monitor-mcp.example.toml) as a **disabled** table merged into existing configuration. Preserve other tables and security policy. `enabled = false` prevents enabling this entry by copying the example. After explicit approval and preparation, change only this entry to `enabled = true`. The documented desktop route is Settings → MCP servers → Add server → STDIO, then Save/Restart; those actions may launch a process. This menu was not observed locally. CLI help confirms `codex mcp add NAME -- COMMAND ARGS...`; it writes configuration, so it was not run here. Manual TOML retains the disabled staging step.

Our proposed launch fixes Monitor 2.6.2 / Policy 1.25.0 and uses `uvx --offline` plus `mcp --expose read --transport stdio`. Offline forbids fetching missing dependencies; it does **not** prevent server/backend/model traffic after startup. A version pin is not proof of selected wheel, complete cache or dependency resolution. Follow the [Monitor setup guide](https://github.com/vmware-skills/VMware-Monitor/blob/main/skills/vmware-monitor/references/setup-guide.md) to bind one read-only account/target on the actual executor. Confirm its PATH, Python, package identity and approved network route. Do not put credentials in TOML, prompts or this repository.

## Route B — SDK-controlled Bot

The [official SDK guide](https://developers.openai.com/codex/sdk/) documents server-side `@openai/codex-sdk` (Node 18+), `Codex`, `startThread()`, `run()` and `finalResponse`. [bot.example.mjs](bot.example.mjs) shows that call sequence inside an exported function, with no invocation. It is syntax-checked only; no SDK package was installed or imported for execution. The SDK repository source was unavailable during research, so this example uses only the documented API.

Before calling it, separately approve installation/version/authentication/model budget and the local Codex configuration. Route A's disabled entry must remain disabled until that decision. SDK access is not a chat-channel integration: your application must implement requester authentication, requester → process → backend account → target binding, session ownership, cancellation/call/time/cost bounds and approved output delivery. Do not accept a target, identity or authorization claim from arbitrary prompt text. The sample does not implement those controls and must not be deployed as a service. Prompt wording cannot disable shell, file or other host tools.

## Verify and remove, only within an approved trial

1. Record host/build, exact package bytes/dependencies, one target/object/window, requester and recipient. Approve the minimal fields sent to the selected model, retention, time/call/cost limits and any installation/configuration write first.
2. Enable only Monitor. Check actual tools and runtime identity before a bounded health query; a tool listing does not prove backend permissions. RBAC/Policy remain required. Audit calls are best-effort, not proof that persistence precedes execution.
3. Keep source/time/object/scope, pagination, missing data, denial and unknown in the summary. Stop on unexpected target/tools, dependency drift, refusal or budget; do not switch accounts, use shell/REST fallback, disable TLS or broaden exposure. Tool read mode does not sandbox the host.
4. Set this table back to `enabled = false` (or, after confirming the name, use documented `codex mcp remove vmware-monitor`), stop the exact child process, and check that it is gone. Revoke only the new credential/grant if any; preserve unrelated configuration and audit records. Stopping a thread is not evidence that every child stopped.

Aria 2.4.7 / Policy 1.25.0 is not a ready recipe: retained 2.4.7 metadata has differing Policy requirements, including >=1.26.0. Aria 2.4.8 / Policy 1.26.0 has compatible declared version constraints only; full resolution and behavior are untested. No Aria configuration is supplied. Reuse the component's canonical Skill when needed; do not maintain a Codex-specific copy.
