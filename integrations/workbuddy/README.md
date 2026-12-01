# VMware read-only workflows in WorkBuddy

English · [简体中文](README-CN.md) · [Documentation release notes](../../RELEASE_NOTES.md)

## Deployment and data boundaries

WorkBuddy executes on its configured host; verify its actual machine/build and GUI PATH. Local MCP is not a local model: prompts, arguments, tool results/errors and host-accessible files/screenshots may reach model, log/trace or sharing recipients. Read the [shared preparation and risk table](../../docs/mcp-preparation.md) first. Fix executor, read-only account/target, model/provider, minimal outbound fields, recipients/retention, hard budgets, import side effects and rollback. STDIO normally needs no port/dedicated VM; read/offline/TLS do not imply zero egress or host isolation. Check dependencies and GUI PATH before approved startup, tools/list and one bounded request; none was performed here.


Use Tencent WorkBuddy as a local entry point to existing VMware MCP servers: start
with one scoped Monitor health summary, then separately plan an Aria VM performance
investigation. This is a community integration guide, not a VMware/Broadcom or
Tencent certification.

**Status:** configuration structure and read-exposure controls have offline static
and synthetic checks. Actual WorkBuddy import, installed runtime/permissions,
backend queries and model cost have not been validated for this guide. A package,
source version or successful tool registration is not a live compatibility result.
No native Expert/Connector download or marketplace listing is introduced by this
documentation update. Existing components and their canonical Skills remain in their
own repositories.

## Choose an entry point

| Entry point | Role | Start here when |
|---|---|---|
| Independent MCP Connector | Configures one server's local stdio command | You want the smallest first health check: Monitor only |
| Expert | Adds a guided workflow over explicitly declared MCP dependencies | You have reviewed the host permissions and dependency startup behavior |
| Canonical component Skill | Documents the complete component, including CLI and possible writes | You need reference material; it is not a read-only permission policy |

```mermaid
flowchart LR
    Operator[Named operator] --> WB[WorkBuddy: approved model and data scope]
    WB --> M[Monitor MCP: explicit read exposure]
    M --> V[Read-only backend account and target]
    WB -. separately approved performance phase .-> A[Aria MCP: read exposure]
    A --> O[Aria read-only account and verified resource identity]
```

The official [Connector specification](https://open.workbuddy.cn/en/docs/connector)
describes one server per Connector, stdio command/args configuration and optional
MCP Skill content. The [Expert specification](https://open.workbuddy.cn/en/docs/expert)
describes plugin/Agent files and built-in MCP dependencies; the system assigns host
tool permissions. Its hosted Node MCP runtime is different from a local Python/uv
process; CLI Python hosting does not establish hosted MCP Python support. Check the
field-specific client requirements for the exact configuration you use.

## 1. Record the client and decide the permitted scope

Before enabling a connection, record the exact WorkBuddy product/edition/build,
OS/architecture and operator. This guide does not assert that a private ZIP import
button exists on every build. Observe your actual local settings before using it;
a public upload/submission screen is not a private import route.

Use one backend read-only account, one target and a bounded host/cluster or VM scope.
Bind operator → local process → account → target explicitly; a display name is not
identity. Agree on the model/provider, minimum fields that may leave the machine,
recipients and retention, plus finite time/tool-call/cost limits. Object names,
health fragments and metric labels can still be sensitive. Minimize fields **before**
they enter the model, not just in the final report.

Keep passwords/tokens in the operator's existing local secret storage. Do not put
credentials in chat, screenshots, JSON examples, Skills or a public issue. Local stdio
transport and backend authentication are separate concerns. Follow the component's
[Monitor setup guide](https://github.com/vmware-skills/VMware-Monitor/blob/main/skills/vmware-monitor/references/setup-guide.md)
for target configuration, least privilege and TLS. Setup/installation may write files
or contact a backend; perform it only within your own approved change window.

## 2. Check local runtime and exact artifacts

Read runtime versions without starting a component:

```sh
uv --version
uvx --version
python3 --version
```

Monitor declares Python 3.10+, but that minimum does not prove every dependency works
with your selected interpreter or exists in the offline cache. The GUI's PATH can
differ from your terminal. Identify the `uvx` executable your actual WorkBuddy process
will use; if your organization requires an absolute path, select it on that machine
rather than copying another user's path.

For each component record the exact wheel/distribution, digest, `Requires-Python`,
`Requires-Dist`, CLI entrypoint and Policy version. A source checkout or editable
installation is different from a published wheel. Cache directory names are not
publication provenance, and cache presence is not successful dependency resolution.
Do not silently use an older unpinned executable from PATH.

**Aria dependency stop:** do not treat `Aria 2.4.7 + Policy 1.25.0` as a ready recipe.
Local preflight found different dependency metadata under the same Aria version;
records requiring Policy `>=1.26.0,<2.0` cannot satisfy a fixed `1.25.0` pin. An older
record allowing `>=1.22.0` does not prove which artifact a resolver will select.
Select and verify the precise distribution first. Aria `2.4.8` with Policy `1.26.0`
is a statically compatible version-constraint candidate, **not** a newly released
WorkBuddy package, a complete dependency lock or a tested runtime combination.
Keep Aria out of the first Monitor-only connection until that choice is resolved.

## 3. Configure one Monitor MCP connection

[monitor-mcp.example.json](monitor-mcp.example.json) is a **candidate configuration**:

```json
{
  "mcpServers": {
    "vmware-monitor": {
      "type": "stdio",
      "command": "uvx",
      "args": [
        "--offline", "--from", "vmware-monitor==2.6.2",
        "--with", "vmware-policy==1.25.0",
        "vmware-monitor", "mcp", "--expose", "read", "--transport", "stdio"
      ]
    }
  }
}
```

The example keeps explicit read exposure and exact main/Policy version pins; it is
not a full transitive lock or a pre-populated environment. `--offline` prevents a
missing-cache case from fetching dependencies. If preparation is incomplete, stop
and plan the exact package/cache changes; do not remove offline mode as a workaround.
The actual CLI is `vmware-monitor mcp`: the legacy `vmware-monitor-mcp` Python
entrypoint is not a command-line flag parser for this recipe.

On an already open client, inspect the local MCP/custom-connector settings. The
official Expert documentation identifies built-in MCP management under
**Connectors → Custom Connectors**; manually adding or importing a private configuration
must be confirmed on your installed build. Preserve existing settings. First inspect
the command and any import preview; determine whether Save/Enable immediately starts
stdio, registers tools or sends schemas to a model. Continue only after those effects
fit the scope from step 1. Do not create a conversation just to find a settings entry.
If the local client cannot expose a private configuration path, stop and record the
build and missing entry instead of uploading to a public marketplace.

A native Connector directory follows the vendor schema (`connector-meta.json`,
`mcp.json`, icon, optional Skill). Packaging this JSON alone does not make a complete
native Connector. Follow the official fields and review any native package before
import. This guide does not upload or publish one for you.

## 4. Optional Expert route

The official native layout uses `.codebuddy-plugin/plugin.json`, an `agents/*.md`
definition and avatar/README resources. Agent frontmatter and display fields must
match the vendor specification. An Expert can refer to a local MCP config with this
**plugin fragment**, not a complete Expert package:

```json
{
  "dependencies": {
    "mcpServers": "./mcp.json"
  }
}
```

For the first health workflow that referenced config should contain only Monitor.
Adding Aria as another dependency may start a second connection before the first
summary; do not enable it implicitly. Choose built-in MCP dependencies **or** separately
configured Connectors, avoiding duplicate connections. A dependency on a marketplace
Connector requires its real listed `source` ID; do not assume an unpublished ID exists.

Use the same canonical component Skill as the source if you need a generated reference
copy; do not maintain a second platform-specific SKILL body. For an MCP-only health
workflow the optional Skill can be omitted. The full Aria Skill includes write,
installation and Bash instructions, which are outside a read-only workflow. A prompt
saying “read only” cannot disable host Bash/Write tools or authorize a backend account.
Do not invent a `tools` permission field in the Agent definition.

## 5. Validate a small read-only result

Use independently observed host/tool traces, not the model's claim that it used a tool.
Proceed in distinct stages; registration alone is not a backend check.

1. **Identity/configuration:** record host build, component/Policy artifact identities,
   executable path and intended target. Check import-created files and auto-start effects.
2. **Tools:** inspect actual `tools/list`; explicit `--expose read` must offer no tool
   lacking `readOnlyHint: true`. Do not include `--allow-write`. Explicit exposure flags
   take precedence over widening environment values. Current source inventory is 33
   Monitor reads; Aria has 36 reads and ten non-read tools, but a different artifact must
   be checked against its own list. Read exposure includes all annotated reads, not a
   smaller task-specific name allowlist.
3. **Backend permission:** use the dedicated read-only account and verify a defined
   out-of-scope request is denied without exposing another target. Do not test a write
   against production to prove a negative case. Any negative test needs its own safe scope.
4. **Health evidence:** make one bounded `get_cluster_health_summary` request for the
   approved target, using the actual tool schema. Retain source, timestamp/timezone,
   object identity, scope/freshness and gaps. Add alarms/events only within the call budget.
5. **Decision:** accept the summary only when facts are traceable and the operator finds
   it useful. Unknown, denial, empty/partial data, stale observations, cancellation and
   truncation must stay visible; none is a healthy result. Stop on target/identity mismatch,
   an unapproved recipient, missing tools, exceeded budget or any write/fallback request.

Existing backend RBAC, Policy and audit paths remain in force. Audit persistence is
best-effort; a successful operation does not prove a persistent audit record. A model's
`confirm=True` is not independent human approval. Shell/HTTP/CLI bypasses and automated
remediation are outside this workflow.

For a later VM investigation, add a separate Aria connection only after its exact
artifact/dependencies and scope are accepted. Map typed vSphere identifiers to the Aria
resource ID, align UTC window/interval/units and look up metric keys before fetching
series. Matching names alone do not establish object identity; without a valid mapping,
report separate observations and avoid causal claims.

## Remove only what this trial created

Record the new Expert/Connector IDs and actual local configuration paths before changing
anything. Stop the newly created connection, then remove only its local entry through the
client's documented mechanism. First check whether removal invokes remote revocation or
other effects. Preserve pre-existing accounts/settings and do not delete secrets, logs or
retained evidence automatically. A rollback plan is not proof that rollback has been tested.

## Share feedback safely

Report the WorkBuddy build/OS, selected component versions, reached stage, redacted error
category and whether the result was useful in a [setup feedback issue](https://github.com/vmware-skills/marketplace/issues/new?template=setup-feedback.yml).
Keep addresses, account identifiers, topology, tokens and raw logs local. Do not report
native compatibility, measured cost savings or successful deployment from offline checks.
