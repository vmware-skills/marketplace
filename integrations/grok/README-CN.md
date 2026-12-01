# Grok Bot：自定义 MCP 接入指南

[English](README.md) · 简体中文 · [全部宿主](../../docs/agent-hosts-CN.md)

## 部署位置与数据边界

Grok Bot 命令在云电脑运行，不自动落在笔记本或其 VPN 内。 本地 MCP 不等于本地模型；提示词、参数、工具结果/错误及宿主可读文件/截图可能发送给模型、日志/跟踪或分享接收者。先读[共用准备与风险表](../../docs/mcp-preparation-CN.md)，明确实际执行机、只读账号/target、模型/provider、最小出站字段、接收者/留存、硬预算、导入副作用与撤销。STDIO 通常无需端口/独立 VM；read/offline/TLS 均不代表零外发或宿主隔离。先核依赖与 GUI PATH，获准后才启动、列工具和做一次有界请求；本轮未实施。


官方文档观察日期 2026-11-30；未测 Grok Bot build、账号、安装或连接。这里是 **Grok Bot**，不是普通 Grok 聊天、Grok Build 或 Remote-MCP API，配置与套餐权益不能互相推定。

## 官方原生入口

[Computer and apps](https://docs.x.ai/grok-bot/computer-and-apps)说明桌面 **Connect apps → Add a custom connector**：填 Name，选 **Command** 与 Arguments，或 **Remote HTTPS** 与 Server URL（可选 headers/OAuth 字段），Add plugin 保存。命令运行于 Bot 云电脑，账号内可共用；不要在此粘贴 Codex TOML 或 WorkBuddy JSON。

[How Grok Bot works](https://docs.x.ai/grok-bot/how-grok-bot-works)（2026-11-23 更新）说明云电脑自定义工具。候选 **Command** 为 `uvx`，Arguments 按顺序逐项填写：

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

这是保存前需核的字段映射，不证明云端已有 uvx/Python、包、配置或依赖。offline 不补下载缺失缓存，也不禁止后续后端/模型网络；本机缓存不代表云端准备。本页不提供远程 endpoint 或带凭据 URL。保存可能启动服务，具体动作/数据流批准前不要保存。

## 内网前提

[Private networks](https://docs.x.ai/grok-bot/private-networks)区分桌面 IP 路由与私有/VPN 地址访问。Enterprise Team Setup Scripts/Network Controls 需管理员、受支持 Linux 网络客户端及已有获准网络架构，不自动生成内网路线。不要为接通示例将 vCenter 暴露公网或建隧道；未知可达性、私有 CA 或团队策略应停下，不能绕过。

## 准备、验证和撤销

1. 绑定请求者、准确 Bot 账号/build/执行机、后端只读账号、单 target/对象/窗口和接收者。同账号 Bots 共用文件与命令凭据，Bot 名称不是隔离边界。使用官方安全秘密流程，不进普通聊天；核哪个进程可取后端秘密，不在此披露。
2. 按[组件配置指南](https://github.com/vmware-skills/VMware-Monitor/blob/main/skills/vmware-monitor/references/setup-guide.md)核执行机实际 Monitor 2.6.2 / Policy 1.25.0 字节、Python/uv、完整离线依赖与配置，再批准配置写入/启动、进模型/云的最小字段、接收者、留存和时间/调用/费用硬界。本轮未做云端安装或连接。
3. 获准走查先核工具/运行身份/target，再做一次有界 Monitor 摘要，保留来源/时间/范围、缺数据、分页、拒绝和未知。read 不隔离宿主 shell，不替后端授权；保留 RBAC/Policy，审计持久化 best-effort，不是执行前提。
4. 拒绝、工具/target/身份异常、漂移或超预算即停，不 browser/shell/API 回退、换账号或弱化 TLS。通过实际账号控制仅移除新增 app/connector，核工具/进程并撤新增授权；团队必装 app 可能需管理员，保留其他设置和审计。本自定义服务的实际移除行为仍待走查。

不启 Aria：2.4.7 / Policy 1.25.0 产物/约束身份未解，2.4.8 / 1.26.0 只在声明版本层面相容，不是运行通过。Skill 正本留上游，不生成 Bot 第二正本或自动工具包装。实际导入、运行、内网、工具/RBAC、模型数据处理和费用均 NOT_TESTED。
