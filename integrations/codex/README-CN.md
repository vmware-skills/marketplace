# Codex：本地 MCP 与自建 Bot

[English](README.md) · 简体中文 · [全部宿主](../../docs/agent-hosts-CN.md)

## 部署位置与数据边界

桌面/CLI MCP 在 Codex 执行机运行；SDK 控制本地 Codex，不是已部署聊天服务。 本地 MCP 不等于本地模型；提示词、参数、工具结果/错误及宿主可读文件/截图可能发送给模型、日志/跟踪或分享接收者。先读[共用准备与风险表](../../docs/mcp-preparation-CN.md)，明确实际执行机、只读账号/target、模型/provider、最小出站字段、接收者/留存、硬预算、导入副作用与撤销。STDIO 通常无需端口/独立 VM；read/offline/TLS 均不代表零外发或宿主隔离。先核依赖与 GUI PATH，获准后才启动、列工具和做一次有界请求；本轮未实施。


文档观察日期：2026-11-30。本机仅核 Codex CLI **0.169.0** 及 `mcp` / `mcp add --help`。未改配置、登录、启动服务、调用 SDK/模型或连接 VMware；SDK 实际版本、桌面 build 和运行兼容未测。

## 路线 A：桌面 / CLI MCP

[官方 MCP 指南](https://developers.openai.com/codex/mcp/)说明本地 STDIO、Streamable HTTP、用户级 `~/.codex/config.toml` 及受信任项目 `.codex/config.toml`。同一 Codex 主机上的本地客户端共享配置；云端仍需单独核网络。现行文档称桌面入口为 ChatGPT desktop，旧 Codex build 名称/菜单可能不同。

将 [monitor-mcp.example.toml](monitor-mcp.example.toml) 的**禁用**条目合并进现有配置，保留其他表和安全策略。`enabled = false` 使复制示例不会启用该条目；具体准备和批准完成后才改本条为 `true`。官方桌面路径是 Settings → MCP servers → Add server → STDIO，随后 Save/Restart；这些动作可能启动进程，本轮未观察该菜单。本机帮助确认 `codex mcp add NAME -- COMMAND ARGS...`，它会写配置，故未执行；手工 TOML 可保留先禁用的阶段。

候选命令固定 Monitor 2.6.2 / Policy 1.25.0，使用 `uvx --offline` 和 `mcp --expose read --transport stdio`。offline 禁止补下载依赖，**不**禁止启动后的后端/模型网络。pin 不证明选中 wheel、缓存完整或解析成功。按 [Monitor 配置指南](https://github.com/vmware-skills/VMware-Monitor/blob/main/skills/vmware-monitor/references/setup-guide.md) 在实际执行机绑定单个只读账号/target，核 PATH、Python、包身份和批准网络路线；秘密不进 TOML、提示词或仓库。

## 路线 B：SDK 控制的 Bot

[官方 SDK 指南](https://developers.openai.com/codex/sdk/)说明服务端 `@openai/codex-sdk`（Node 18+）及 `Codex`、`startThread()`、`run()`、`finalResponse`。[bot.example.mjs](bot.example.mjs) 将此顺序放在导出函数中，没有调用；仅查语法，未安装 SDK 或执行导入。研究时 SDK 源码仓不可读，故仅采用文档明确 API。

调用前另明确安装/版本/认证/模型预算和本地 Codex 配置；路线 A 条目在此之前保持禁用。SDK 不是聊天渠道集成：应用仍须实现请求者认证，请求者→进程→后端账号→target 绑定，会话归属、取消/调用/时间/费用硬界及批准的输出投递。不得采信任意提示词自报的身份/target/授权。示例未实现这些控制，不能当上线服务；提示词无法关闭 shell、文件或其他宿主工具。

## 仅在批准走查内验证和撤销

1. 记录宿主/build、精确包字节/依赖、单 target/对象/窗口、请求者与接收者；先批准发往所选模型的最小字段、留存、时间/调用/费用及安装/配置写入。
2. 只启 Monitor，先核实际工具/运行身份再做有界摘要；工具清单不证明后端权限。保留 RBAC/Policy；审计 best-effort，不保证持久化成功才执行。
3. 摘要保留来源/时间/对象/范围、分页、缺数据、拒绝和未知。target/工具/依赖漂移、拒绝或超预算即停；不换账号，不 shell/REST 回退，不关 TLS 或扩大暴露。MCP read 不隔离宿主。
4. 将本表改回 `enabled = false`，或核准名称后使用文档中的 `codex mcp remove vmware-monitor`；停准确子进程并核已退出。仅撤销新增凭据/授权，保留其他配置与审计；线程停止不证明所有子进程退出。

Aria 2.4.7 / Policy 1.25.0 不是就绪配方：留存 2.4.7 元数据有不同 Policy 要求，含 >=1.26.0。2.4.8 / 1.26.0 仅声明版本约束相容，完整解析/行为未测，因此不提供 Aria 配置。需要 Skill 时复用组件唯一正本，不另维护 Codex 副本。
