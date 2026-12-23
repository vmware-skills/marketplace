# 准备 MCP 执行环境与数据边界

协议概念与分步连接路径见 [MCP 指南](mcp-guide-CN.md)；本页进一步说明执行和数据制备。

[English](mcp-preparation.md) · 简体中文 · [宿主指南](agent-hosts-CN.md)

观察日期 2026-12-01，仅文档指导；本次未安装、启动服务、调用模型或后端。各平台原有版本/schema/运行限制继续保留。

## 先选计算和数据放在哪里

| 部署 | 执行和网络前提 | 启用前的数据决定 |
|---|---|---|
| 企业内网全本地 | 获准宿主、本地 MCP 与本地模型推理；逐项核依赖和实际路线 | 同时核遥测、日志、跟踪、更新、分享；本地模型本身不证明零外发 |
| 本地 MCP + 云模型 | MCP 在宿主旁运行并访问获准内网目标；模型可远程 | 提示词、参数、工具结果/错误及有权限读取的文件/截图，均须在发送前确认 |
| 云 Bot + 内网后端 | 服务在 Bot 云电脑或独立托管远程 endpoint；不继承笔记本 VPN/缓存 | 需获准内网可达性、信任、账号及云/模型接收方；不默认公网开放或隧道 |

[STDIO](https://modelcontextprotocol.io/specification/2025-11-25/basic/transports)由宿主启动同机子进程，通过 stdin/stdout 通信，通常无需监听端口或独立 VM；该机器也可能是云 VM。local HTTP 是单独监听服务，remote HTTPS 是独立可达服务；本示例不提供网关。HTTP 需核 Origin/认证，本地绑定 loopback，不把 stdio 命令改造成公网服务。TLS 保护传输，不阻止接收方看到数据。

完整数据流：请求者→宿主/进程→MCP→后端账号/target→证据→宿主→模型/provider→输出接收者。另登记宿主历史、模型留存、日志/stderr、跟踪/遥测、导出、共享 workspace 和备份。必须核实际账号的 provider、套餐、区域、处理及保留设置；本页不承诺不训练、零留存或零外发。

## 风险→准备/控制→验证

以下是试点准备要求，不表示仓库已实现通用数据过滤器或宿主沙箱。

| 风险 | 准备/控制 | 在批准范围内验证 |
|---|---|---|
| 结果泄露拓扑、身份或错误 | **入模型前**只留必要字段；标识假名化，回映射表分开保护 | 查实际出站 payload，不只查最终摘要；核日志/错误有无原值 |
| 采集过量 | 固定 target/对象/窗口、分页、结果字节、调用/时间/费用硬界 | 记录实际次数/字节/截断；空、拒绝、不完整保持未知 |
| 文件/env/shell 泄密 | 后端凭据仅用于后端认证，由本地服务从批准存储读取；秘密不入聊天/示例 | 核进程/文件权限和宿主能力；同用户宿主可能仍能读取，不承诺对宿主保密 |
| 日志/分享留存原文 | 限接收者、日志权限、映射表、保留/删除及导出/备份 | 核实际位置/访问；删聊天不证明副本全删 |
| 外部文本提示注入 | 描述、告警、文件、工具结果视为不可信证据，消毒并与指令隔离 | 拒绝换目标、外发、shell、绕批准等要求，不执行引用命令 |
| 共享 Bot 串身份/目标/收件人 | 请求者→执行身份→后端角色/target→接收者明确绑定；未知默认拒绝 | 先用获准合成输入核误选/越权接收者；Bot 名称不代表隔离 |
| 依赖/endpoint 不可信 | 固定版本+准确字节/来源/依赖，批准安装或缓存、TLS 信任、出站域 | 核实际运行/依赖元数据/路线；漂移或拒绝即停，不换身份/endpoint 回退 |

`--offline` 禁止包下载，不是后端/模型网络沙箱。`--expose read` 限 MCP 工具，不防数据泄露或宿主 shell/文件权限。RBAC 限后端账号操作，Policy 覆盖组件路径，不覆盖全部宿主动作。审计 best-effort，不保证持久化成功才执行；不推 fail-closed 或完整留存。

## 准备 Monitor，不自动启动生产连接

使用 canonical [安装说明](https://github.com/vmware-skills/VMware-Monitor#readme-quick-start)与[配置指南](https://github.com/vmware-skills/VMware-Monitor/blob/main/skills/vmware-monitor/references/setup-guide.md)。Skill 仍是唯一正本，宿主指南仅映射配置。

1. **只读规划：**记录宿主/产品/build、执行机 OS/架构、Python/uv、GUI PATH（可能不同于 shell）、选定产物/依赖和完整缓存；命中缓存或版本号不代表解析成功。
2. **明确批准写入后的准备：**选批准包源或核准预置缓存，按 canonical 指南配置单个最小权限只读 target/账号，保护本地凭据文件。下载/安装/配置写入是动作，读本文不执行；不把真实配置或 `.env` 发聊天，生产配置准备后不自动启动。
3. **复核启动候选：**既有示例固定 Monitor 2.6.2 / Policy 1.25.0，`uvx --offline ... vmware-monitor mcp --expose read --transport stdio` 是**启动参数，不是准备命令**。uvx/MCP、启用保存的 Connector、tools/list、doctor/查询可能启动进程或访问系统，先确定准确动作；缺缓存即停，不自动在线重试。
4. **仅获准试点：**先核进程/包/工具身份，再 tools/list，再对约定对象/窗口做一次有界只读请求。预先确定模型/provider、最小字段、接收者/保留和硬预算。记录实际数据流、target、来源/时间、缺失/拒绝与人工介入；列工具不证明后端 RBAC。
5. **安全停用：**Codex 示例 `enabled = false` 可保持禁用；撤销时仅改该命名表。其他宿主用已核新增 Connector 移除/禁用入口，停准确进程并核工具消失。仅撤新增授权，保留其他配置与必要审计，另核残留历史/日志；不提供批量 kill/删除命令。

Aria 2.4.7 / Policy 1.25.0 因留存元数据差异仍未解；2.4.8 / 1.26.0 只声明版本约束相容。不自动升级 pin、换缓存或启 Aria。Muse 私有 schema 仍未知，Grok 云执行、Codex SDK 未实现请求者/预算控制限制不变。

## 官方依据范围

- [MCP transports](https://modelcontextprotocol.io/specification/2025-11-25/basic/transports)说明子进程/HTTP 机制，不授权 VMware 部署。
- [MCP security](https://modelcontextprotocol.io/docs/2025-11-25/tutorials/security/security_best_practices)讨论授权、本地服务和 scope 风险，不证明宿主已落实。
- 平台官方资料和观察版本见 [WorkBuddy](../integrations/workbuddy/README-CN.md)、[Codex](../integrations/codex/README-CN.md)、[Muse](../integrations/muse/README-CN.md)、[Grok Bot](../integrations/grok/README-CN.md)。真实使用前核当前账号/provider 条款；本轮未核私有设置。
