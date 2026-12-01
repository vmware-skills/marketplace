# Meta 个人 Muse：接入前提

[English](README.md) · 简体中文 · [全部宿主](../../docs/agent-hosts-CN.md)

## 部署位置与数据边界

Muse 使用云电脑，私有自定义 Connector schema 仍未知。 本地 MCP 不等于本地模型；提示词、参数、工具结果/错误及宿主可读文件/截图可能发送给模型、日志/跟踪或分享接收者。先读[共用准备与风险表](../../docs/mcp-preparation-CN.md)，明确实际执行机、只读账号/target、模型/provider、最小出站字段、接收者/留存、硬预算、导入副作用与撤销。STDIO 通常无需端口/独立 VM；read/offline/TLS 均不代表零外发或宿主隔离。先核依赖与 GUI PATH，获准后才启动、列工具和做一次有界请求；本轮未实施。


观察日期 2026-11-30。产品是 Meta 个人 **Muse**，不是 Muse Code 或通用 Meta API。未检查账号/build 或 VMware 原生连接；本页是准备指南，不是可运行导入配方。

## 官方资料能说明什么

[Meta 介绍](https://about.fb.com/news/2026/09/introducing-muse-personal-ai-agent/)（2026-09-08 发布，2026-11-10 更新）描述专用云电脑 Muse Secure VM；这不证明本机 Python、凭据和内网路线可在云端使用。

公开 [Connector Platform](https://platform.muse.ai/)说明提交、审核和目录上架；提交入口转登录页，本轮未登录/提交。[Connector Terms](https://platform.muse.ai/terms)（2026-09-18 生效）范围含 MCP 集成，但法律定义不提供 transport、启动格式、个人私有导入、秘密注入或运行时规范。

已读公开页字段不足以形成核准的个人自定义 Connector 配置。因此**不编造 Muse JSON、本地 uvx 安装命令或私有导入菜单**。目录审核是独立发布流程，不授权上传私有基础设施资料。版本/套餐、私有 Connector 支持、运行时/transport 和撤销控制仍 UNKNOWN。

## 先准备单 Monitor，不创建连接

1. 确认 Muse 准确账号/产品/build 与云电脑管理者，取得官方私有/自定义 Connector 流程和 transport/schema。若只有公开上架入口，停下另定批准的分发方案。
2. 先选 Monitor。候选为 Monitor 2.6.2 / Policy 1.25.0，显式 `mcp --expose read --transport stdio`；这些是组件参数，**不是 Muse 配置**。执行前核精确包/依赖字节与受支持运行时；云 VM 不继承本机缓存、配置或 VPN。
3. 绑定请求者→进程→单个后端只读账号→批准的 target/对象/窗口→接收者。定义可进入 Muse/模型/云存储的最小健康字段与留存。秘密只在批准存储，不向聊天/Skill/示例粘贴 `.env`、密码、原始拓扑或 token。
4. 明确获准内网/信任路线。本页不包含公网隧道、防火墙开放、TLS 绕过或云端安装；若需托管远程 MCP，要单独设计认证服务/外发，本仓不提供该 endpoint。

## 另获具体试点决定后

先核 Connector/工具、后端身份和目标，再做一次有界只读摘要，预设时间/调用/费用硬界。保留来源/时间/范围、缺数据、拒绝、截断和未知；无数据不冒健康。工具/身份/路线异常、拒绝或超预算即停，不换账号或 shell/API 回退。

MCP read 不隔离宿主 shell，也不替后端授权。保留 RBAC/Policy 与 best-effort 审计，不保证持久化后才执行。移除须走实际支持的私有 Connector 撤销流程、停进程、核不再列出并仅撤新增授权；Muse 确切撤销路径未验，删除聊天不保证撤掉凭据。

Aria 延后：2.4.7 / Policy 1.25.0 产物/依赖身份未解，2.4.8 / 1.26.0 仅声明版本约束静态相容。安装、导入、网络/模型/后端、采用与成本均未测。宿主格式明确后复用组件 canonical Skill，不另建 Muse 第二正本。
