# Grok Bot: custom MCP connection guide

English · [简体中文](README-CN.md) · [All hosts](../../docs/agent-hosts.md)

## Deployment and data boundaries

Grok Bot commands run on its cloud computer, not automatically on your laptop or VPN. Local MCP is not a local model: prompts, arguments, tool results/errors and host-accessible files/screenshots may reach model, log/trace or sharing recipients. Read the [shared preparation and risk table](../../docs/mcp-preparation.md) first. Fix executor, read-only account/target, model/provider, minimal outbound fields, recipients/retention, hard budgets, import side effects and rollback. STDIO normally needs no port/dedicated VM; read/offline/TLS do not imply zero egress or host isolation. Check dependencies and GUI PATH before approved startup, tools/list and one bounded request; none was performed here.


Official-document snapshot: 2026-11-30; no Grok Bot build, account, installation or live connection was tested. This is **Grok Bot**, not ordinary Grok chat, Grok Build or the Remote-MCP API. Their configuration and entitlement do not automatically transfer.

## Native route documented by the vendor

[Computer and apps](https://docs.x.ai/grok-bot/computer-and-apps) documents desktop **Connect apps → Add a custom connector**. Supply a Name and either **Command** plus Arguments, or **Remote HTTPS** plus Server URL (with optional headers/OAuth fields). Save with Add plugin. A command runs on the Bot's computer and is available account-wide. Do not paste a Codex TOML or WorkBuddy JSON here.

[How Grok Bot works](https://docs.x.ai/grok-bot/how-grok-bot-works) (updated 2026-11-23) describes custom tooling on a cloud computer. Our candidate **Command** is `uvx`; separate Arguments, in order:

```text
--offline
--from
vmware-monitor==2.6.2
--with
vmware-policy==1.25.0
vmware-monitor
mcp
--expose
read
--transport
stdio
```

This is a field mapping to review before saving, not proof that `uvx`, Python, packages, config or dependencies exist on that cloud computer. Offline mode cannot populate a missing cache; it does not block later backend/model traffic. A local desktop cache is not cloud preparation. No remote endpoint or credential-bearing URL is supplied. Saving may start a server; do not save until its actions and data flow are approved.

## Private-network prerequisites

The [private-network guide](https://docs.x.ai/grok-bot/private-networks) distinguishes desktop IP routing from access to private/VPN addresses. Enterprise Team Setup Scripts and Network Controls require an administrator, supported Linux networking client and an existing approved network architecture; they do not create a private route automatically. Do not expose vCenter publicly or add a tunnel merely to make this example connect. Unknown reachability, private CA or team policy is a stop condition, not permission to bypass it.

## Prepare, verify and revoke

1. Bind the requester, exact Bot account/build and executor, backend read-only account, one target/object/window and result recipient. Bots on an account share computer files and command credentials; separate Bot names are not credential isolation. Use the vendor's secure secret workflow, never ordinary chat; verify which process can access the backend secret without disclosing it here.
2. Confirm exact selected Monitor 2.6.2 / Policy 1.25.0 bytes, Python/uv, complete offline dependencies and configuration on that executor using the [component setup guide](https://github.com/vmware-skills/VMware-Monitor/blob/main/skills/vmware-monitor/references/setup-guide.md). Then approve configuration writes/startup, minimum fields entering model/cloud, recipients, retention and hard time/call/cost limits. No cloud install or connection was performed for this guide.
3. In an approved trial, inspect actual tools/runtime/target before one bounded Monitor health summary. Preserve source/time/scope, missing data, pagination, denial and unknown. Read exposure is not host-shell isolation or backend authorization; RBAC/Policy remain. Audit persistence is best-effort, not an execution prerequisite.
4. Stop on refusal, unexpected tools/target/identity, drift or budget. No browser/shell/API fallback, account switching or TLS weakening. Remove only the new app/connector through the actual account controls, verify tools/processes and revoke its new grants; required team apps may need the administrator. Retain unrelated settings/audit records. Removal behavior for this custom server still needs a real trial.

Aria is not enabled: 2.4.7 / Policy 1.25.0 has unresolved artifact/constraint identity; 2.4.8 / 1.26.0 is declared-version-compatible only, not a verified runtime. Canonical Skills stay upstream; no new Bot-specific original or automatic tool wrapper is generated. Actual import, runtime, private route, tools/RBAC, model data handling and costs remain NOT_TESTED.
