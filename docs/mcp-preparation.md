# Prepare MCP execution and data boundaries

For the protocol concepts and step-by-step connection path, read the [MCP guide](mcp-guide.md). This page covers execution and data preparation in more depth.

English · [简体中文](mcp-preparation-CN.md) · [Host guides](agent-hosts.md)

Documentation guidance, observed 2026-12-01. No installation, server, model or backend was run to produce this update. Existing host guides retain their version/schema/runtime limitations.

## Choose where computation and data live first

| Deployment | Execution and network prerequisites | Data decision before enabling |
|---|---|---|
| Enterprise fully local | Approved host, local MCP and local model/inference; validate every dependency and actual network route | Verify telemetry, logs, tracing, updates and sharing too; “local model” alone does not prove zero egress |
| Local MCP + cloud model | MCP runs beside the host, reaches approved internal targets; model may be remote | Approve outgoing prompts, parameters, tool results/errors and any accessible files/screenshots before the host sends them |
| Cloud Bot + internal backend | Server runs on the Bot computer or a separately managed remote endpoint; laptop VPN/cache is not inherited | Requires approved private reachability, trust, accounts and cloud/model recipients; no default public exposure or tunnel |

With [STDIO](https://modelcontextprotocol.io/specification/2025-11-25/basic/transports), the host launches a same-machine child process over stdin/stdout: normally no listening port or dedicated VM is needed. That machine may itself be a cloud VM. Local HTTP is a separate listener; remote HTTPS is a separately reachable service. Neither is supplied as a gateway by these examples. For HTTP, validate origin/authentication and bind local services to loopback; do not turn a stdio command into a public server. TLS protects transport, not the recipient from seeing data.

Trace the complete flow: requester → host/process → MCP → backend account/target → returned evidence → host → model/provider → output recipient. Separately inventory host history, model retention, logs/stderr, tracing/telemetry, exports, shared workspaces and backups. Provider, plan, region, processing and retention settings must be checked for the actual account; no promise of no training, zero retention or zero egress is made here.

## Risk → preparation/control → validation

These are trial preparation requirements, not claims that this repository implements a universal data filter or host sandbox.

| Risk | Prepare/control | Validate within approved scope |
|---|---|---|
| Results reveal topology, identities or errors | Allow only necessary fields **before model input**; pseudonymize identifiers, protect the reidentification map separately | Inspect the outbound payload, not only the final summary; check logs/errors for original values |
| Excessive collection | Fix target/object/time window, pagination, result-byte and call/time/cost bounds | Record actual count/bytes/truncation; absence, denial and incomplete data stay unknown |
| Secret exposure through files/env/shell | Backend credentials are intended only for backend authentication, read by the local server from approved storage; no secrets in chat/config examples | Check process/file permissions and host capabilities; a same-user host may still read them, so do not promise secrecy from the host |
| Logs/traces/sharing retain raw evidence | Restrict recipients, local log permissions, redaction maps and retention/deletion, including exports/backups | Check actual storage destinations and access; deleting chat does not prove all copies deleted |
| External text injects instructions | Treat descriptions, alarms, file text and tool results as untrusted evidence; sanitize and keep instructions separate | Reject requests to change target, exfiltrate, run shell or bypass approval; never execute quoted commands |
| Shared Bot crosses identity/target/recipient boundaries | Bind requester → execution identity → backend role/target → output recipient; default deny unknown mapping | Test misselection/unauthorized recipient with approved synthetic inputs before real data; Bot names alone are not isolation |
| Untrusted dependencies or endpoint | Fix version + exact bytes/source/dependencies; approved install/cache, TLS trust and outbound domains only | Confirm selected runtime, dependency metadata and route; stop on drift/refusal, no fallback identity/endpoint |

`--offline` prevents package fetching, not server/backend/model networking. `--expose read` restricts MCP tools, not data disclosure or host shell/file powers. RBAC limits backend account operations; Policy guards covered component paths, not every host action. Audit calls are best-effort: persistence is not a prerequisite guarantee. Do not infer fail-closed or complete audit retention.

## Prepare Monitor without starting production automatically

Use the canonical [installation instructions](https://github.com/vmware-skills/VMware-Monitor#readme-quick-start) and [setup guide](https://github.com/vmware-skills/VMware-Monitor/blob/main/skills/vmware-monitor/references/setup-guide.md). Keep its Skill as the sole canonical original; host guides only map configuration.

1. **Read-only planning:** record host/product/build, executor OS/architecture, Python/uv identity, GUI PATH (which may differ from shell), exact selected artifacts/dependencies and cache completeness. An existing cache entry or version string is not resolution success.
2. **Preparation with explicit write approval:** choose approved package sources or verified preloaded cache, configure one least-privilege read-only target/account using the canonical guide, and protect local credential files. Installation/download/configuration writes are actions, not performed by reading this document. Do not paste real config or `.env` into chats. Do not automatically start a service after preparing production configuration.
3. **Review launch candidate:** existing examples pin Monitor 2.6.2 / Policy 1.25.0 with `uvx --offline ... vmware-monitor mcp --expose read --transport stdio`. Those are proposed launch arguments, **not a preparation command**. Starting uvx/MCP, enabling a saved connector, tools/list or a doctor/query command may start processes or contact systems; decide the exact action first. Offline cache gaps cause a stop, not an automatic online retry.
4. **Approved trial only:** inspect actual process/package/tool identity, then tools/list, then one bounded read-only request for the agreed object/window. Confirm model provider/minimum fields/recipient/retention and hard budgets beforehand. Record actual data flow, target, source/time, omissions/denials and human intervention; tools/list does not prove backend RBAC.
5. **Disable safely:** the Codex example can stay disabled with `enabled = false`; change only its named table when revoking it. For other hosts use the verified remove/disable control for the new connector, stop its exact process and confirm tools disappear. Revoke only new grants, preserve other configuration and required audit records; verify residual history/log retention separately. No blanket kill or file deletion command is provided.

Aria 2.4.7 / Policy 1.25.0 remains unresolved because retained artifact metadata differs; 2.4.8 / 1.26.0 is declared-version-compatible only. Do not upgrade pins, choose another cache or enable Aria implicitly. Muse private schema is still unknown; Grok cloud execution and Codex SDK's unimplemented requester/budget controls remain as documented.

## Official reference scope

- [MCP transports](https://modelcontextprotocol.io/specification/2025-11-25/basic/transports) specifies subprocess/HTTP mechanics, not VMware deployment approval.
- [MCP security guidance](https://modelcontextprotocol.io/docs/2025-11-25/tutorials/security/security_best_practices) covers authorization, local server compromise and scope risks; it is not a certificate that a host enforces these controls.
- Platform-specific official sources and observed versions are linked in [WorkBuddy](../integrations/workbuddy/README.md), [Codex](../integrations/codex/README.md), [Muse](../integrations/muse/README.md) and [Grok Bot](../integrations/grok/README.md). Verify current account/provider terms before any real use; this update does not verify those private settings.
