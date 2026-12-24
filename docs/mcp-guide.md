# MCP for VMware Skills: understand, connect and verify

English · [简体中文](mcp-guide-CN.md) · [Host configuration](agent-hosts.md) · [Data preparation](mcp-preparation.md)

## What MCP adds

Model Context Protocol (MCP) is a standard interface between an AI application and external tools and context. In this family it lets a compatible agent discover focused VMware tools, send structured arguments and receive operational evidence. The host/model still chooses what to ask and how to explain it; the server executes its implemented operations against the configured backend.

| Piece | Responsibility in this family |
|---|---|
| Model | Interprets the request and proposes tool calls; it does not authenticate to vCenter by itself |
| Host and MCP client | The agent application manages a client connection per server, model context, user consent and tool invocation |
| Skill | Canonical `SKILL.md` instructions explain task selection, tool order, evidence and limitations; instructions are not an authorization boundary |
| MCP server | A component process exposes tools and validates calls; its backend account reaches vCenter, NSX, Avi or another configured product |
| Policy | Shared library for covered calls: policy, audit, exposure and network-caller controls; no standalone Policy MCP server |
| Backend | Its native RBAC remains the final platform permission boundary |

Model tool/function calling and MCP work together: the model proposes a call, while MCP standardizes discovery and communication between the host and server. Installing a Skill alone neither starts a server nor connects a backend.

The family is a set of focused servers, not a generic MCP gateway or a replacement for VMware APIs. An Avi load balancer/gateway in front of a service has a different role from the VMware-AVI server that offers load-balancer operations. MCP also defines resources and prompts; do not assume every component implements every primitive. Inspect the actual server capabilities.

```mermaid
flowchart LR
    U[User] --> H[Agent host / MCP client]
    H <--> M[Model / inference provider]
    H --> S[Selected VMware MCP server]
    S --> P[Shared Policy checks and audit]
    P --> B[Configured backend account / native RBAC]
    B --> V[vCenter / NSX / Avi / other product]
```

Returned evidence travels back through the host and may be sent to its model provider. Local execution does not imply local inference or local-only data. Review the [complete data path](mcp-preparation.md) before using real inventory.

## Choose a connection mode

| Mode | What the client configures | Family behavior and prerequisites |
|---|---|---|
| Local stdio (start here) | Command and argument array | Host starts the server on the host's execution machine; messages use stdin/stdout, with no MCP listening port. That machine needs runtime, target configuration and backend reachability |
| Remote HTTPS | MCP URL, bearer credential and trusted CA | Operator runs a managed service with tokens, certificate/key, permitted host names and private reachability; the service machine holds backend configuration |
| Loopback HTTP behind TLS proxy | Client uses the proxy's HTTPS URL | Family `http` mode binds loopback only and still requires tokens; configure the proxy, authentication forwarding and streaming behavior separately |

The family labels `http` and `https` select **Streamable HTTP**, not the legacy two-endpoint HTTP+SSE transport. Streamable HTTP may itself return SSE streams. A `/sse` URL from an old tutorial is not interchangeable with `/mcp`, and a client that only supports legacy SSE needs separate compatibility verification. HTTPS adds TLS; it is not a different MCP application protocol. See the [pinned transport specification](https://modelcontextprotocol.io/specification/2025-11-25/basic/transports).

Remote access does not mean public internet exposure. Do not add a tunnel or open a listener just to make a cloud host connect. Establish approved network reachability first. Remote MCP does not automatically provide OAuth/OIDC, AD SSO, on-behalf-of delegation or a central gateway: this family's documented network authentication uses operator-issued bearer tokens.

## Connect one read-only server first

1. Select the exact component release and dependency environment. Follow its canonical setup guide for one target and a least-privilege backend account. For Monitor, use the [setup guide](https://github.com/vmware-skills/VMware-Monitor/blob/main/skills/vmware-monitor/references/setup-guide.md). Keep credentials in its local credential storage, not in chat or committed host JSON.
2. Merge a single server entry using your host's schema. Use the copyable [host configuration examples](agent-hosts.md); the command belongs to the execution machine, which may differ from your laptop. Preserve existing entries. These examples retain their recorded release pins and are not a request to upgrade every component together.
3. Review and enable the connection in the host. GUI applications may have a different PATH from your terminal; use an approved absolute executable path if needed. A local `command` starts a process; a remote `url` connects to an already-running service. They are different configuration types.
4. The client initializes and negotiates capabilities, then discovers tools (`tools/list`). Ask for one bounded read, for example: “For the configured lab target, investigate this VM over the last hour. Report missing evidence.” The client supplies structured arguments with `tools/call`.
5. Check the actual target, returned object, time window, pagination/coverage, tool error and audit outcome before accepting the model's answer. Listing tools proves protocol discovery, not backend login or permission to read the requested object.

Keep discovery, backend access and model correctness as separate checks. A healthy MCP connection can coexist with a denied backend call; an HTTP 200 can contain a failed tool result. For list results, use the component's current result contract and `next_offset`/coverage fields; never turn a partial page into an estate-wide conclusion. Model selection has its own [self-test](../MODEL_FIT_SELF_TEST.md).

For writes, agree the exact target and change first, read the preview, obtain human approval, then invoke the matching confirmed operation and verify the backend result. A `confirm=true` argument expresses execution intent; it is not independent proof of human approval. Pilot execution/dispatch and best-effort rollback follow its own documented contract.

## Operate a shared endpoint deliberately

Use the component's `mcp --help` and the [Policy network guide](https://github.com/vmware-skills/VMware-Policy/blob/main/skills/vmware-policy/references/detailed-guide.md#serving-mcp-over-https) for supported flags. Before starting it, an operator prepares:

- A trusted certificate/key, reachable DNS name and private firewall/proxy path. HTTPS requires `--cert`, `--key` and `--public-name`; unexpected Host/Origin values are refused.
- One token per caller, created through `vmware-audit token create NAME` and delivered through a secret channel. The client sends `Authorization: Bearer <token>`. This token authenticates the MCP caller; it is **not** the backend password. Revoke it with the documented token CLI when retiring the connector.
- Explicit role opt-in if caller-specific tool/target limits are required. Legacy tokens are not automatically least-privilege reader tokens. Roles narrow use of the endpoint's backend account; they do not create a different backend login for each user. Use separate endpoints/accounts for stronger privilege separation. Review escape tools such as guest execution, credential issuance and host-file access before granting them.
- Persistent, access-controlled Policy/audit storage. A container needs the intended config and audit mounts; otherwise it can use a different identity or lose records when removed.

Configure the client with the exact HTTPS MCP endpoint (normally `/mcp`), bearer authentication and CA trust through that client's supported fields. No universal remote JSON or OAuth discovery flow is implied. `/healthz` is an unauthenticated process probe; it does not test VMware access. A proxy must preserve the MCP path, authentication, protocol/session headers and streamed responses; validate buffering/timeouts and reconnect behavior with the actual client. A gateway or load balancer does not make an in-memory MCP session portable across replicas.

## Safety and audit: what each layer actually does

| Layer | Implemented purpose | Boundary to retain |
|---|---|---|
| Tool exposure | `--expose read` reduces the offered MCP tool set; enable writes selectively using component options | Not a sandbox for host shell/files, a universal data filter or a substitute for backend RBAC |
| Policy and caller roles | Covered paths apply local policy; opted-in network roles restrict tools/targets and identify callers | An authenticated caller is not automatically authorized; shared endpoints still use their configured backend accounts |
| Preview and confirmation | Destructive tools report intended effects before confirmed execution | Model-supplied approval text or a confirmation flag alone is not a human approval system |
| Audit and correlation | Shared SQLite audit records for covered calls, with tool, status, timing, caller/surface/correlation and applicable risk/role fields | Audit persistence is best effort; a successful operation does not prove its row persisted. Correlation IDs join traces, not authenticate users |
| Sanitization and redaction | Implemented scrubbing reduces sensitive parameter/result/error exposure | Does not guarantee all infrastructure identifiers are removed or that the host/model cannot retain evidence |

Inspect records locally with `vmware-audit log --last 20` and `vmware-audit log --status denied`. Check `OPS_HOME` when locating the shared store (default `~/.vmware/audit.db`). Treat an audit-loss warning as missing evidence; use protected retention/export procedures rather than describing local SQLite as tamper-proof or a compliance certification. Do not paste raw logs, tokens or target inventories into an issue.

## Three operational paths: scope and acceptance

The security roadmap focuses on read-only access, controlled changes and verifiable audit. The table separates current building blocks from integration work that still needs implementation and acceptance; it does not announce new runtime guarantees.

| Path | Existing building blocks | Completion criteria / remaining work |
|---|---|---|
| Read-only access | Monitor read-only tools, backend RBAC, read exposure and opted-in network roles | Verify a bounded task on an explicitly permitted target; test that an unauthorized target is refused; retain missing/partial evidence and check the actual outbound fields. Exposure alone does not contain host shell/file access |
| Controlled changes | Change previews, explicit confirmation, Policy checks, Pilot checkpoints and explicit best-effort rollback | Bind trusted human approval to the exact target, operation, parameters and validity period; reject changes to that approved request. Do not describe the current confirmation flag as this approval mechanism. Reconcile asynchronous/unknown effects before retrying and verify the backend postcondition |
| Verifiable audit | Shared SQLite records, caller/surface/correlation metadata, query/export CLI and visible audit-loss reporting | Demonstrate that a specific approved request can be traced to execution, actual result and a persisted record; check retention/export and record-loss behavior. Independent approval-to-execution binding and a configurable high-risk stop on audit failure remain design/integration work, not current guarantees |

Start with one read-only investigation, then one bounded resource change, and verify the corresponding audit trail. Use synthetic refusal/failure cases before live acceptance. Keep source checks, local tests, actual client/backend trials and human review as separately identified evidence. Preserve denied, failed, timed-out and unknown outcomes. Operator-managed identities, native RBAC, secret storage and central retention remain deployment responsibilities. These paths do not expand the family into a generic gateway or enterprise identity platform.

## Reproduce the source checks and identify the artifact

The reviewed documentation base is marketplace `747e43a3`; the component onboarding links are Git documentation updates, with no package-version or release change. An installed wheel, Skill archive or MCPB can therefore contain earlier instructions. Record the component Git commit, installed distribution version and artifact SHA256 separately; use the source checks from that exact checkout, not a similarly named public package.

After the selected repository's `make test-setup`, run `uv run --no-sync python -m pytest` with the following source paths. These are local/synthetic checks; retain their actual exit and platform skips, then separately execute the bounded client/backend acceptance described above.

| Path | Executable source checks | What remains separate |
|---|---|---|
| Read-only access | Monitor [`tests/eval/regression/test_read_only_enforcement.py`](https://github.com/vmware-skills/VMware-Monitor/blob/62a5e54c2d951aa75e9e18090c39b0edce0b93a0/tests/eval/regression/test_read_only_enforcement.py); Policy [`tests/test_exposure.py`](https://github.com/vmware-skills/VMware-Policy/blob/c04668de5e11e6f015c4638c3c28dda7fb4c7077/tests/test_exposure.py) and `tests/test_roles_e2e.py` | Real target RBAC, outbound fields and host shell/file permissions |
| Controlled changes | Pilot [`tests/test_confirm_needs_approval.py`](https://github.com/vmware-skills/VMware-Pilot/blob/eba3073efdbede73a105e55ab8215169a1e529c5/tests/test_confirm_needs_approval.py) and `tests/test_executor_preview_is_not_success.py` | Trusted independent approval binding, actual backend postcondition and asynchronous reconciliation |
| Verifiable audit | Policy [`tests/test_audit_loss_visible.py`](https://github.com/vmware-skills/VMware-Policy/blob/c04668de5e11e6f015c4638c3c28dda7fb4c7077/tests/test_audit_loss_visible.py), `tests/test_audit_resolved_target.py` and `tests/test_cli_audited.py` | A real persisted record for the specific call, retention/export and approval-to-execution binding. The loss tests exercise visible best-effort degradation, not high-risk fail-closed behavior |

Windows permission evidence is platform-specific: POSIX mode assertions do not establish NTFS ACL protection. Policy reports unknown token permissions where it cannot verify them; custom-role files with unknown permissions are refused. Preserve those outcomes and the component's native Windows validation scope. See the reviewed Policy [`fsperms.py`](https://github.com/vmware-skills/VMware-Policy/blob/c04668de5e11e6f015c4638c3c28dda7fb4c7077/vmware_policy/fsperms.py) and `roles.py` contracts.

## Troubleshoot in order

| Observation | Check next |
|---|---|
| Server will not start | Executable/Python path, pinned dependencies/cache and configuration on the execution machine; keep stdout reserved for MCP frames |
| Remote 401 / TLS failure | Caller token, revocation and CA/host-name trust; stop rather than disabling TLS or switching identity |
| Connected but tools absent | Component choice, exposure, role validity and registry discovery; do not widen to admin just to populate the list |
| Tools listed but query fails | Target selection, backend credentials/native RBAC, reachability and the structured error |
| Only some evidence returned | Pagination, time window, truncation and unsupported/unreadable scopes; report the gap |
| Deployment/operation returned a preview or task ID | Confirm whether anything executed, then query the authoritative operation state; neither is completion |

This guide describes checked source contracts and configuration steps, not a new live-client or platform acceptance result. Component guides retain their release, OS, runtime and verification limitations. Public protocol references: [architecture](https://modelcontextprotocol.io/specification/2025-11-25/architecture) and [transports](https://modelcontextprotocol.io/specification/2025-11-25/basic/transports).
