# VMware Skills MCP：理解、连接与验证

[English](mcp-guide.md) · 简体中文 · [宿主配置](agent-hosts-CN.md) · [数据制备](mcp-preparation-CN.md)

## MCP 带来什么

Model Context Protocol（模型上下文协议，MCP）是 AI 应用连接外部工具和上下文的标准接口。在本家族中，兼容的 Agent 可以发现专业 VMware 工具、发送结构化参数并获取运维证据。宿主与模型负责选择问题和解释结果；服务进程通过配置的后端账号执行已实现的操作。

| 组成 | 在家族中的职责 |
|---|---|
| 模型 | 理解需求、提出工具调用；不会自行完成 vCenter 身份认证 |
| 宿主与 MCP client | Agent 应用为每个 server 管理客户端连接、模型上下文、用户同意和工具调用 |
| Skill | 唯一正本 `SKILL.md` 指导任务选择、工具顺序、证据与限制；文字指令不是授权边界 |
| MCP server | 组件进程提供工具并校验调用；通过后端账号访问 vCenter、NSX、Avi 等产品 |
| Policy | 为覆盖的调用提供策略、审计、工具暴露和网络调用者控制；没有独立 Policy MCP server |
| 后端平台 | 原生 RBAC 仍是平台权限的最终边界 |

模型的 tool/function calling 与 MCP 配合：模型提出调用，MCP 标准化宿主与服务之间的能力发现和通信。仅安装 Skill，既不代表服务已启动，也不代表后端已连接。

家族是一组专业 server，不是通用 MCP 网关，也不替代 VMware API。服务前方的 Avi 负载均衡器/网关，与提供负载均衡操作的 VMware-AVI server，职责不同。协议还定义 resources、prompts，但不能推定每个组件都实现全部原语，应读取实际能力。

```mermaid
flowchart LR
    U[用户] --> H[Agent 宿主 / MCP client]
    H <--> M[模型 / 推理服务商]
    H --> S[选定的 VMware MCP server]
    S --> P[共享 Policy 检查与审计]
    P --> B[配置的后端账号 / 原生 RBAC]
    B --> V[vCenter / NSX / Avi / 其他产品]
```

证据返回宿主后可能继续发给模型服务商。本地执行不等于本地推理或数据不出域；接入真实清单前先审核[完整数据路径](mcp-preparation-CN.md)。

## 选择连接方式

| 方式 | 客户端配置 | 家族行为与前提 |
|---|---|---|
| 本地 stdio（建议起点） | command 和参数数组 | 宿主在自己的执行机器启动子进程，通过 stdin/stdout 通信，不监听 MCP 端口；该机器需要运行时、目标配置及后端连通性 |
| 远程 HTTPS | MCP URL、Bearer 凭据和可信 CA | 管理员维护服务、token、证书/私钥、允许的主机名及内网访问路径；后端配置保存在服务机器 |
| TLS 代理后的回环 HTTP | 客户端连接代理的 HTTPS URL | 家族 `http` 模式只监听回环地址，仍要求 token；代理、认证转发和流式传输另行配置 |

家族的 `http`、`https` 标签均使用 **Streamable HTTP**，不是旧的双端点 HTTP+SSE。Streamable HTTP 本身仍可使用 SSE 流。旧教程的 `/sse` 不能直接替换成 `/mcp`；只支持旧 SSE 的客户端需要单独验证兼容性。HTTPS 增加 TLS，不是另一种 MCP 应用协议。参见[固定修订版传输规范](https://modelcontextprotocol.io/specification/2025-11-25/basic/transports)。

远程访问不等于公开互联网。不要仅为让云端宿主连上就开放监听或创建隧道，应先建立获准的网络路径。远程 MCP 不自动提供 OAuth/OIDC、AD 单点登录、OBO 身份委托或集中网关；本家族当前文档描述的是管理员签发的 Bearer token 认证。

## 先连接一个只读 server

1. 选定组件发行版和准确依赖环境，按照组件正本配置一个目标及最小权限后端账号。Monitor 使用其[配置指南](https://github.com/vmware-skills/VMware-Monitor/blob/main/skills/vmware-monitor/references/setup-guide.md)。凭据放组件的本地凭据存储，不进入聊天或提交到 Git 的宿主 JSON。
2. 按宿主格式合并一个 server 条目，使用可复制的[宿主配置示例](agent-hosts-CN.md)。命令属于执行机器，该机器可能不是你的笔记本。保留其他条目。已有示例保留其记录的发行版 pin，不要求全家族一起升级。
3. 通过宿主复核并启用连接。GUI 的 PATH 可能与终端不同，必要时指定获准的绝对可执行路径。本地 `command` 启动进程；远程 `url` 连接已运行的服务，是两类不同配置。
4. 客户端初始化、协商能力，再发现工具（`tools/list`）。先问一个有边界的只读问题，例如：“在配置的实验室目标上，调查这台 VM 最近一小时的情况，并列出缺失证据。”客户端通过 `tools/call` 发送结构化参数。
5. 接受模型结论前，核实际 target、对象、时间窗、分页/覆盖范围、工具错误与审计结果。能列出工具只证明协议发现成功，不证明后端登录或指定对象的读取权限。

协议发现、后端访问和模型回答正确性分别验证。MCP 连接正常时，后端调用仍可能被拒绝；HTTP 200 中也可能包含失败的工具结果。列表按组件当前返回契约及 `next_offset`/覆盖字段处理，不把局部页当全环境。模型选择另做[自测](../MODEL_FIT_SELF_TEST.md)。

写操作先明确准确目标和变更，读取预览、取得人工批准，再调用对应确认操作并验证后端结果。`confirm=true` 只表达执行意图，不是独立人工批准的证明。Pilot 的执行/分发及尽力回滚遵守其自身契约。

## 有意识地运维共享端点

通过组件 `mcp --help` 与 [Policy 网络指南](https://github.com/vmware-skills/VMware-Policy/blob/main/skills/vmware-policy/references/detailed-guide.md#serving-mcp-over-https) 核支持的参数。启动前由管理员准备：

- 可信证书/私钥、可达域名及内网防火墙/代理路径。HTTPS 要求 `--cert`、`--key`、`--public-name`；不匹配的 Host/Origin 会被拒绝。
- 每位调用者独立 token，通过 `vmware-audit token create NAME` 创建，经秘密渠道交付。客户端发送 `Authorization: Bearer <token>`；这是 MCP 调用者凭据，**不是**后端密码。停用 connector 时按 token CLI 撤销。
- 若需按调用者限制工具和 target，应显式启用角色。旧 token 不会自动成为最小权限 reader。角色收窄端点后端账号的使用范围，不会为每位用户建立不同后端登录。更强隔离使用独立端点/账号；授权前审核来宾执行、凭据签发和宿主文件访问等逃逸工具。
- 持久且受访问控制的 Policy/审计存储。容器应挂载预期配置和审计目录，否则可能使用不同身份，或在删除容器后丢失记录。

客户端按其支持的字段填写准确 HTTPS MCP 端点（通常为 `/mcp`）、Bearer 认证和 CA 信任；不提供通用于所有宿主的远程 JSON，也不暗示 OAuth discovery。`/healthz` 是无需 token 的进程探针，不检查 VMware 访问。代理应保留 MCP 路径、认证、协议/会话头和流式响应，用实际客户端核对缓冲、超时与重连。加网关或负载均衡器不会让内存中的 MCP 会话自动跨副本共享。

## 安全与审计：各层实际做什么

| 层次 | 已实现的用途 | 必须保留的边界 |
|---|---|---|
| 工具暴露 | `--expose read` 减少提供给 MCP 的工具；按组件选项选择开放写工具 | 不是宿主 shell/文件沙箱、通用数据过滤器，也不替代后端 RBAC |
| Policy 与调用者角色 | 覆盖路径执行本地策略；显式启用的网络角色限制工具/target 并标识调用者 | 已认证不等于已授权；共享端点仍使用配置的后端账号 |
| 预览与确认 | 破坏性工具在确认执行前报告预期影响 | 模型填写的批准文字或确认标记本身不是人工审批系统 |
| 审计与关联 | 覆盖调用写共享 SQLite，记录工具、状态、耗时、调用者/入口/关联 ID 及适用风险/角色字段 | 落盘尽力而为；操作成功不证明记录已持久保存。关联 ID 用于串联追踪，不用于认证用户 |
| 消毒与脱敏 | 已实现的清洗减少参数、结果和错误中的敏感内容暴露 | 不保证所有基础设施标识都被去除，也不保证宿主/模型不保留证据 |

在本机用 `vmware-audit log --last 20`、`vmware-audit log --status denied` 查记录。定位共享存储时核对 `OPS_HOME`，默认 `~/.vmware/audit.db`。审计丢失警告表示缺失证据；使用受保护的保留/导出流程，不把本地 SQLite 描述成防篡改存储或合规认证。不要把原始日志、token 或目标清单贴进 issue。

## 三条运维路径：范围与验收

安全能力聚焦只读接入、受控变更和可核实审计。下表区分已有基础与仍需实现、集成和验收的工作，不表示新增运行时保证。

| 路径 | 已有基础 | 完成条件 / 待补强工作 |
|---|---|---|
| 只读接入 | Monitor 只读工具、后端 RBAC、只读暴露及显式启用的网络角色 | 在明确允许的目标上验证有边界的任务，验证未授权目标被拒；保留缺失/局部证据，核实际外发字段。工具暴露本身不能限制宿主 shell/文件权限 |
| 受控变更 | 变更预览、显式确认、Policy 检查、Pilot 检查点和显式尽力回滚 | 可信人工批准应绑定准确目标、操作、参数和有效期；批准请求变化后拒绝执行。当前确认标记不能被描述成这套审批机制。异步/效果未知时先核实再决定重试，并核后端实际结果 |
| 可核实审计 | 共享 SQLite、调用者/入口/关联信息、查询导出 CLI，以及可见的审计丢失报告 | 证明某次批准请求可追到执行、实际结果和已落盘记录；核保留/导出及丢失行为。独立的批准到执行绑定、可配置的审计故障阻止高风险操作，仍是设计/集成工作，不是当前保证 |

先走通一次只读调查，再走通一次范围明确的资源变更，验证对应审计链。真实验收前用合成用例检查拒绝和失败。源码核查、本地测试、实际客户端/后端试用和人工评审分别署证据；保留拒绝、失败、超时和未知结果。身份、原生 RBAC、秘密存储和集中保留仍由部署方管理。三条路径不把家族扩展成通用网关或企业身份平台。

## 复现源码检查并识别交付物

本批已审文档基线是 marketplace `747e43a3`；组件导航属于 Git 文档更新，未改包版本或发布。因此已安装 wheel、Skill 归档或 MCPB 可能仍带旧说明。分别记录组件 Git commit、安装的 distribution 版本及工件 SHA256；在准确源码 checkout 运行检查，不以同名公开包替代。

先在选定仓执行 `make test-setup`，再用 `uv run --no-sync python -m pytest` 加下面的源码路径。这些是本地/合成检查，保留实际退出与平台跳过；上文有边界的客户端/后端验收另做。

| 路径 | 可执行源码检查 | 仍需单独验证 |
|---|---|---|
| 只读接入 | Monitor [`tests/eval/regression/test_read_only_enforcement.py`](https://github.com/vmware-skills/VMware-Monitor/blob/62a5e54c2d951aa75e9e18090c39b0edce0b93a0/tests/eval/regression/test_read_only_enforcement.py)；Policy [`tests/test_exposure.py`](https://github.com/vmware-skills/VMware-Policy/blob/c04668de5e11e6f015c4638c3c28dda7fb4c7077/tests/test_exposure.py) 和 `tests/test_roles_e2e.py` | 真实 target RBAC、实际外发字段、宿主 shell/文件权限 |
| 受控变更 | Pilot [`tests/test_confirm_needs_approval.py`](https://github.com/vmware-skills/VMware-Pilot/blob/eba3073efdbede73a105e55ab8215169a1e529c5/tests/test_confirm_needs_approval.py) 和 `tests/test_executor_preview_is_not_success.py` | 可信独立批准绑定、真实后端后置条件、异步效果核实 |
| 可核实审计 | Policy [`tests/test_audit_loss_visible.py`](https://github.com/vmware-skills/VMware-Policy/blob/c04668de5e11e6f015c4638c3c28dda7fb4c7077/tests/test_audit_loss_visible.py)、`tests/test_audit_resolved_target.py` 和 `tests/test_cli_audited.py` | 本次调用真实落盘记录、保留/导出及批准到执行绑定。丢失检查验证可见的尽力降级，不是高风险失败停止 |

Windows 权限证据按平台区分：POSIX mode 断言不建立 NTFS ACL 保护。Policy 无法核实 token 权限时报告 unknown；自定义角色文件权限 unknown 时拒绝。保留这些结果和组件已验原生 Windows 范围，见已审 Policy [`fsperms.py`](https://github.com/vmware-skills/VMware-Policy/blob/c04668de5e11e6f015c4638c3c28dda7fb4c7077/vmware_policy/fsperms.py) 与 `roles.py` 契约。

## 按层排障

| 现象 | 下一步检查 |
|---|---|
| 服务不能启动 | 执行机器上的可执行文件/Python 路径、固定依赖/缓存和配置；stdout 只放 MCP 消息 |
| 远程 401 / TLS 失败 | 调用者 token、撤销状态和 CA/主机名信任；停止，不关闭 TLS 或切换身份 |
| 已连接但没有工具 | 组件选择、工具暴露、角色有效性和注册表发现；不为填充列表直接提权为 admin |
| 能列工具但查询失败 | target、后端凭据/原生 RBAC、连通性和结构化错误 |
| 只返回部分证据 | 分页、时间窗、截断、不支持/不可读范围，明确报告缺口 |
| 部署/操作只返回预览或 task ID | 确认是否执行，再查询权威操作状态；两者都不等于完成 |

本指南描述核过的源码契约和配置步骤，不是新增的真实客户端或平台验收结果。组件原有发行版、操作系统、运行时和验证限制仍保留。公开协议参考：[架构](https://modelcontextprotocol.io/specification/2025-11-25/architecture)、[传输](https://modelcontextprotocol.io/specification/2025-11-25/basic/transports)。
