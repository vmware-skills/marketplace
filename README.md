# VMware Skills

New to MCP? Read the [MCP introduction, connection modes and safety/audit guide](docs/mcp-guide.md), then choose a [host configuration](docs/agent-hosts.md).

Read [deployment, data-egress risks and MCP preparation](docs/mcp-preparation.md) before configuring a host; local MCP does not guarantee local-only data.

AI-assisted automation for VMware operations teams: streamline repetitive checks, investigate with evidence, and follow reviewed workflows. Start with read-only Monitor; add focused modules when needed.

English · [简体中文](README-CN.md)

**15 skills · 14 MCP servers · one shared Policy library.** Community-maintained, MIT-licensed, and not an official VMware, Broadcom or Omnissa product.

[![24-second read-only investigation demo](assets/demos/vmware-skills-en.gif)](https://github.com/vmware-skills/marketplace/releases/download/demos-2026-11-13-operations/vmware-skills-en.mp4)

GIF: synthetic data. Videos: redacted historical screenshots. [Video notes](assets/demos/README.md).

[Download the narrated introduction (~3 minutes)](https://github.com/vmware-skills/marketplace/releases/download/demos-2026-11-13-operations/vmware-skills-en.mp4) · [Download captions](assets/demos/vmware-skills-en.srt)

Tried a module? [Share your setup progress or first useful result](https://github.com/vmware-skills/marketplace/issues/new?template=setup-feedback.yml). Installed, blocked, or using it again: each stage helps improve onboarding. If it helps your work, star this family portal.

## What can I do with it?

- **Find what needs attention:** cluster health, alarms, snapshots, storage and surrounding events.
- **Investigate with evidence:** connect VM, host and datastore observations; keep missing evidence visible.
- **Plan operational workflows:** assess, review, execute and verify across focused modules.

## Start with one read-only module

In Claude Code, add the marketplace and install Monitor:

```text
/plugin marketplace add vmware-skills/marketplace
/plugin install vmware-monitor@vmware-skills
```

Requires Claude Code, Python 3.10+ and uv/uvx. PrivateAI requires Python 3.11+. Each plugin retains its component’s pinned runtime configuration. For the first real query, follow the [Monitor first-result path](#first-use): install the CLI, then use `init` → `doctor` → `attention` with one locally configured target. Keep credentials local; plugin installation alone does not establish a connection. Pilot also needs the companion MCP executables for the workflows you run.


<a id="first-use"></a>

<details>
<summary>Get your first useful read-only result</summary>

Install the CLI for local setup, including when you installed only the agent plugin:

```sh
uv tool install vmware-monitor==2.6.2
vmware-monitor init
vmware-monitor doctor
vmware-monitor attention
```

Start with one vCenter and a dedicated account with the **Read-Only** role on the intended inventory scope. `init` writes configuration and credentials locally and offers a connection test. Keep TLS verification enabled and trust your organization's CA. Existing configuration is kept unless you choose to overwrite it.

After `doctor` passes, check that `attention` returns readable facts for the intended target. An unreachable target or missing permissions is a setup blocker, not a healthy result. [Share the stage you reached](https://github.com/vmware-skills/marketplace/issues/new?template=setup-feedback.yml); keep addresses, account names, credentials and raw logs local.

</details>

<details>
<summary>Optional: install the entire plugin catalog</summary>

After cloning this repository, run one command to install all 15 catalog entries:

```sh
bash scripts/install-plugins.sh --all
```

Use --dry-run to inspect the commands first. Without --all, the helper installs only Monitor. It delegates marketplace and plugin installation to Claude Code without bypassing trust prompts; this is not a new installer for arbitrary agents. All-module installation exposes more tools and requires separate module configuration.

</details>

<details>
<summary>Cursor, Codex, Gemini CLI, Cline and local-model hosts</summary>

Use the [host setup guide](docs/agent-hosts.md) for copyable JSON/TOML examples and configuration locations. These hosts do not require the Claude Code plugin marketplace. Configure targets locally, then verify one read-only query.

</details>

## WorkBuddy read-only workflows

Use the [WorkBuddy guide](integrations/workbuddy/README.md) for a Monitor-first health summary, an optional Expert route and later Aria investigation. Native import/runtime remain unverified; check the documented dependency and data limits before enabling a connection. See [documentation release notes](RELEASE_NOTES.md).

## How the family fits together

![Family overview](assets/family-overview-en.svg)

Pilot coordinates workflows; 13 domain skills handle focused tasks; Policy is a shared library used by the servers, not a standalone MCP server. The 15 repositories remain independently versioned.

| Component | Plugin | Purpose |
|---|---|---|
| [VMware-Monitor](https://github.com/vmware-skills/VMware-Monitor) | `vmware-monitor` | Read-only health, inventory, alarms and evidence-based investigation |
| [VMware-AIops](https://github.com/vmware-skills/VMware-AIops) | `vmware-aiops` | VM lifecycle, deployment, guest operations and plans |
| [VMware-Aria](https://github.com/vmware-skills/VMware-Aria) | `vmware-aria` | Metrics, alerts, capacity and rightsizing |
| [VMware-NSX](https://github.com/vmware-skills/VMware-NSX) | `vmware-nsx` | Networking, gateways, NAT, BGP and IPAM |
| [VMware-NSX-Security](https://github.com/vmware-skills/VMware-NSX-Security) | `vmware-nsx-security` | Firewall policies, groups, Traceflow and IDPS |
| [VMware-Storage](https://github.com/vmware-skills/VMware-Storage) | `vmware-storage` | Datastores, iSCSI and FC/device-path diagnostics |
| [VMware-VKS](https://github.com/vmware-skills/VMware-VKS) | `vmware-vks` | Supervisor, namespaces and Kubernetes lifecycle |
| [VMware-AVI](https://github.com/vmware-skills/VMware-AVI) | `vmware-avi` | Load balancing, pools, service engines and AKO |
| [VMware-Harden](https://github.com/vmware-skills/VMware-Harden) | `vmware-harden` | Compliance scans, vulnerability evidence and drift |
| [VMware-Debug](https://github.com/vmware-skills/VMware-Debug) | `vmware-debug` | Offline incident timelines and evidence correlation |
| [VMware-Log-Insight](https://github.com/vmware-skills/VMware-Log-Insight) | `vmware-log-insight` | Read-only log search, aggregation and spike investigation |
| [VMware-VDI](https://github.com/vmware-skills/VMware-VDI) | `vmware-vdi` | Horizon pools, sessions, machines and images |
| [VMware-PrivateAI](https://github.com/vmware-skills/VMware-PrivateAI) | `vmware-privateai` | GPU/vGPU readiness, profiles and PAIS queries |
| [VMware-Pilot](https://github.com/vmware-skills/VMware-Pilot) | `vmware-pilot` | Multi-step workflows, checkpoints and verification |
| [VMware-Policy](https://github.com/vmware-skills/VMware-Policy) | `vmware-policy` | Shared governance library and vmware-audit CLI; no MCP server |

## Evidence, permissions and local data

Monitor does not mutate VMware infrastructure. It can still write local configuration, audit logs and exported reports; optional daemon/webhook behavior is documented in its setup guide. Other modules include writes. Existing VMware RBAC and local Policy still apply. Destructive tools have preview/confirmation gates, but a caller-supplied confirmation flag is not independent human approval. Rollback is best effort. Keep TLS verification enabled.

Use the shared [model-fit self-test](MODEL_FIT_SELF_TEST.md) to validate a read-only task with your model and agent host. Scope and real-environment compatibility are recorded in each component’s documentation; availability of a package or a demo is not a live-platform validation claim.

Choose a model with the [shared model-fit workflow](https://github.com/vmware-skills/marketplace/blob/main/model-fit/RUNNER.md): compare the same tasks, review quality and safety, then select the smallest tested passing configuration per task group; this is not a production guarantee.

## Demos, feedback and community

- [English narrated video](https://github.com/vmware-skills/marketplace/releases/download/demos-2026-11-13-operations/vmware-skills-en.mp4) · [Chinese narrated video](https://github.com/vmware-skills/marketplace/releases/download/demos-2026-11-13-operations/vmware-skills-zh.mp4)
- [Reproduce the animations and audio](media/vmware-skills-demo/README.md).
- [Share an issue or suggestion](https://github.com/vmware-skills/marketplace/issues). Component bugs belong in the relevant component repository.
- GitHub: https://github.com/vmware-skills · MIT license.

Testing: [test entry points and evidence boundaries](TESTING.md).
