# Documentation release notes

## MCP introduction and connection guide / MCP 介绍与连接指南

- Added paired English/Chinese explanations of host/client/server/Skill/Policy responsibilities, stdio and Streamable HTTP connection modes, first-query verification, remote endpoint prerequisites, safety and audit limits, and layered troubleshooting.
- 新增对应中英文说明，覆盖角色定位、两类连接、首次查询验证、远程端点前提、安全审计边界及分层排障；首页、宿主配置和制备文档互相导航。
- Documentation only. No component pin/version changes, live configuration, backend calls or releases. Internal reference material is not included in public documentation.
- 仅文档：不改组件 pin/版本、真实配置，不调用后端或发布；公开文档不包含内部参考原文。

## 2026-12-01 — MCP preparation and data boundaries / MCP 制备与数据边界

- Added shared English/Chinese deployment, data-flow risk/control/validation and staged Monitor preparation guidance, linked before configuration in all four host guides and README/navigation.
- 新增双语部署/数据流风险控制验证表与分阶段 Monitor 制备说明，四宿主指南和 README/导航前置入口。
- Documentation only: no installation, runtime/configuration, credentials, tunnels, backend/model calls or component releases. 仅文档，未安装、改真实配置、读秘密、建隧道或调用后端/模型，不发组件。

## 2026-11-30 — Multi-host guides (docs only) / 多宿主指南（仅文档）

- Added [Codex](integrations/codex/README.md), [Meta Muse](integrations/muse/README.md) and [Grok Bot](integrations/grok/README.md) English/Chinese guides and host-navigation links. Codex includes disabled MCP TOML and an unexecuted SDK example. Muse schema gaps and Grok Bot cloud/private-network requirements are explicit.
- 新增 Codex、Meta Muse、Grok Bot 双语指南及宿主导航；Codex 提供禁用 MCP TOML 与未执行 SDK 示例，明确 Muse schema 缺口和 Grok Bot 云端/内网前提。
- Documentation/static examples only; no installed runtime, native compatibility, backend/model result or cost is verified. No component/package release or live configuration change. 仅文档/静态示例，不证明实际运行、兼容、后端/模型或费用，不改组件发行或真实配置。

## 2026-11-30 — WorkBuddy read-only workflow guide (docs only)

- Added the [English guide](integrations/workbuddy/README.md), [Chinese guide](integrations/workbuddy/README-CN.md) and a Monitor-only MCP configuration example.
- Added README discovery links. The guide covers independent Connector and Expert approaches, host/runtime identity, private configuration versus public submission, read-exposure/RBAC and bounded evidence checks.
- Native WorkBuddy import, runtime compatibility, backend/model behavior and cost remain unverified. Aria 2.4.7 / Policy 1.25.0 must not be treated as a ready dependency recipe; a different compatible version constraint is not a new packaged release.
- No component version, software package, native Expert/Connector asset or historical demo Release was changed by this documentation update.

## 2026-11-30 — WorkBuddy 只读工作流指南（仅文档）

- 新增[英文指南](integrations/workbuddy/README.md)、[中文指南](integrations/workbuddy/README-CN.md)及仅 Monitor 的 MCP 配置示例。
- README 新增发现入口；说明独立 Connector/Expert 两种方式、宿主和运行时身份、私有配置与公开提交的区别，以及只读暴露/RBAC和有界证据验证。
- 实际 WorkBuddy 导入、运行兼容、后端/模型行为与费用仍未验。Aria 2.4.7 / Policy 1.25.0 不能当已就绪配方；另一静态相容版本约束不代表新发包装。
- 本次不改组件版本/软件包、不发布原生 Expert/Connector 附件、不修改历史演示 Release。
