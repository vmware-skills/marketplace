# Meta Muse personal agent: connection prerequisites

English · [简体中文](README-CN.md) · [All hosts](../../docs/agent-hosts.md)

## Deployment and data boundaries

Muse uses a cloud computer; private custom-connector schema is still unknown. Local MCP is not a local model: prompts, arguments, tool results/errors and host-accessible files/screenshots may reach model, log/trace or sharing recipients. Read the [shared preparation and risk table](../../docs/mcp-preparation.md) first. Fix executor, read-only account/target, model/provider, minimal outbound fields, recipients/retention, hard budgets, import side effects and rollback. STDIO normally needs no port/dedicated VM; read/offline/TLS do not imply zero egress or host isolation. Check dependencies and GUI PATH before approved startup, tools/list and one bounded request; none was performed here.


Observed 2026-11-30. This is Meta's personal **Muse**, not Muse Code or a generic Meta API. No account, build or native VMware connection was inspected. This page is a preparation guide, not a working import recipe.

## What the official sources establish

The [Meta introduction](https://about.fb.com/news/2026/09/introducing-muse-personal-ai-agent/) (published 2026-09-08, updated 2026-11-10) describes a dedicated cloud computer, Muse Secure VM. This does not establish that our desktop's Python, credentials or private routes are available there.

The public [Connector Platform](https://platform.muse.ai/) describes submission, review and directory listing. Its submission link leads to sign-in; no sign-in or submission was attempted. [Connector Terms](https://platform.muse.ai/terms) (effective 2026-09-18) include MCP integrations in their scope. Legal inclusion of MCP does not specify a transport, launcher schema, personal/private import, secret injection or supported runtime.

The public pages read did not provide enough fields to produce a verified personal custom Connector configuration. Therefore this guide provides **no invented Muse JSON, local `uvx` install command or claimed private import menu**. The directory review route is a separate publication process, not permission to upload private infrastructure material. Version/edition eligibility, private connector support, runtime/transport and revoke controls remain UNKNOWN.

## Prepare a Monitor-only connection without opening one

1. Identify the exact Muse account/product/build and the administrator responsible for its cloud computer. Obtain an official private/custom connector procedure and supported transport/schema. If only public listing is available, stop and seek a separately approved distribution plan.
2. Select Monitor first. Our candidate is Monitor 2.6.2 with Policy 1.25.0 and explicit `mcp --expose read --transport stdio`; these are component arguments, **not a Muse configuration**. Confirm exact package/dependency bytes and a supported runtime before proposing execution. A cloud VM does not inherit a laptop's cache, local config or VPN.
3. Bind requester → execution process → one read-only backend account → approved target/object/window → result recipient. Define which minimum health fields may reach Muse/model/cloud storage and their retention. Keep secrets in the approved secret store; do not paste `.env`, passwords, raw topology or tokens into chat/Skill/config examples.
4. Establish an approved private-network and trust route. No public tunnel, firewall opening, TLS bypass or cloud-side install is included here. If a managed remote MCP endpoint is required, it needs its own authenticated service/egress design; no such endpoint is supplied by this repository.

## After a separate trial decision

Confirm the exact connector and tools, backend identity and target before one bounded read-only summary. Set time, call and cost limits first. Preserve source/time/scope, missing data, denials, truncation and unknown; never turn absence into a healthy result. Stop on unexpected tools/identity/routes, refusal or budget, with no account switch or shell/API fallback.

MCP exposure is not host-shell isolation or backend authorization. Retain RBAC/Policy and audit best-effort semantics; persistence is not guaranteed before execution. Removal must use the actual supported private-connector revoke procedure, stop its processes, verify it no longer appears, and revoke only new grants. The exact Muse removal path is unverified; do not promise that deleting a chat removes credentials.

Aria is deferred: 2.4.7 / Policy 1.25.0 has unresolved artifact/dependency identity; 2.4.8 / 1.26.0 is only statically compatible at declared-version level. No installation, native import, network/model/backend behavior, adoption or cost has been tested. Reuse the upstream canonical Skill only after the host format is established; do not create a Muse-specific second original.
