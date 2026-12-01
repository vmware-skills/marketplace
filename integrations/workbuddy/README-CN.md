# 在 WorkBuddy 中使用 VMware 只读工作流

[English](README.md) · 简体中文 · [文档发布说明](../../RELEASE_NOTES.md)

## 部署位置与数据边界

WorkBuddy 在所配置宿主执行，先核实际机器/build 和 GUI PATH。 本地 MCP 不等于本地模型；提示词、参数、工具结果/错误及宿主可读文件/截图可能发送给模型、日志/跟踪或分享接收者。先读[共用准备与风险表](../../docs/mcp-preparation-CN.md)，明确实际执行机、只读账号/target、模型/provider、最小出站字段、接收者/留存、硬预算、导入副作用与撤销。STDIO 通常无需端口/独立 VM；read/offline/TLS 均不代表零外发或宿主隔离。先核依赖与 GUI PATH，获准后才启动、列工具和做一次有界请求；本轮未实施。


把腾讯 WorkBuddy 作为现有 VMware MCP 服务的本机入口：先完成一个限定范围的 Monitor 健康摘要，再单独规划 Aria 虚拟机性能调查。
这是社区集成指南，不是 VMware/Broadcom 或腾讯认证。

**当前状态：** 配置结构和读取工具暴露机制仅经过离线静态/合成检查；尚未验证实际 WorkBuddy 导入、已安装运行时/权限、后端查询或模型费用。
包存在、源码版本相同或工具注册成功，都不代表真实兼容。本次文档更新不提供新的原生 Expert/Connector 下载或市场上架；组件及其 canonical Skill 仍在各自仓库维护。

## 选择入口

| 入口 | 职责 | 适用起点 |
|---|---|---|
| 独立 MCP Connector | 配置一个服务的本地 stdio 命令 | 最小首次检查：仅 Monitor |
| Expert | 为明确声明的 MCP 依赖提供工作流 | 已核宿主权限和依赖自动启动行为 |
| 组件 canonical Skill | 描述完整组件，可能包含 CLI/写操作 | 作为参考资料，不是只读权限策略 |

```mermaid
flowchart LR
    Operator[明确的操作者] --> WB[WorkBuddy：获准模型及数据范围]
    WB --> M[Monitor MCP：显式读取暴露]
    M --> V[只读后端账号和target]
    WB -. 单独批准的性能阶段 .-> A[Aria MCP：读取暴露]
    A --> O[Aria只读账号和已核资源身份]
```

官方 [Connector 规范](https://open.workbuddy.cn/en/docs/connector)规定一个 Connector 对应一个服务，stdio 使用 command/args，MCP Skill 可选。
[Expert 规范](https://open.workbuddy.cn/en/docs/expert)给出 plugin/Agent 文件和内置 MCP 依赖；宿主系统分配工具权限。
托管 Node MCP 运行时与本地 Python/uv 进程不同，CLI 支持托管 Python 不等于 MCP 也支持。
使用新字段时按实际字段核客户端最低版本，不以产品名称猜兼容。

## 1. 记录客户端并明确允许范围

启用前记录准确 WorkBuddy 产品/edition/build、OS/架构及操作者。本指南不保证每个 build 都有私有 ZIP 导入按钮；先观察实际本机设置。
公开上传/提交页面不是私有导入入口。

使用一个后端只读账号、一个 target 和限定主机/集群或 VM 范围。显式绑定操作者→本地进程→账号→target；显示名不是身份。
明确模型/provider、允许离开本机的最小字段、接收者/留存，以及有限时间/工具调用/费用上限。对象名、健康片段、指标标签也可能敏感；
在**进入模型之前**最小化，不只在最终报告脱敏。

密码/token 保留在操作者原有本机秘密存储，不写聊天、截图、JSON 示例、Skill 或公开 issue。
本地 stdio 传输与后端认证是两回事。按 [Monitor 配置指南](https://github.com/vmware-skills/VMware-Monitor/blob/main/skills/vmware-monitor/references/setup-guide.md)
设置 target、最小权限及 TLS。配置/安装可能写文件或连接后端，应在自己明确允许的变更窗口内做。

## 2. 检查本地运行时与精确产物

只读版本，不启动组件：

```sh
uv --version
uvx --version
python3 --version
```

Monitor 声明 Python 3.10+，不代表所有依赖都兼容所选解释器或已在离线缓存中。
GUI PATH 可能不同于终端；核实际 WorkBuddy 进程使用的 uvx。若组织要求绝对路径，应在目标机选择，不能复制他人路径。
逐组件记录精确 wheel/发行、摘要、Requires-Python、Requires-Dist、CLI 入口和 Policy 版本。
源码检出/editable 安装不是已发布 wheel；缓存目录名不是发行出处，缓存存在不等于依赖解析成功。不要静默使用 PATH 中未固定的旧可执行程序。

**Aria 依赖停止条件：** 不要把 `Aria 2.4.7 + Policy 1.25.0` 当可直接运行配方。
本地前置核查在同一 Aria 版本下发现不同依赖元数据：要求 Policy `>=1.26.0,<2.0` 的记录不能满足固定 `1.25.0`。
另有允许 `>=1.22.0` 的旧记录，也不能证明解析器会选哪份产物，必须先核准精确发行。
Aria `2.4.8` 与 Policy `1.26.0` 只是版本约束静态相容候选，**不是**本次新发 WorkBuddy 包、完整传递依赖锁或已测运行组合。
该选择未解决前，不把 Aria 接入首次 Monitor-only 连接。

## 3. 配置一个 Monitor MCP 连接

[monitor-mcp.example.json](monitor-mcp.example.json) 为**候选配置**：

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

该例显式限定 read 和精确主包/Policy 版本，不是完整传递依赖锁或预装环境。
`--offline` 防止缺缓存时下载；准备不足则停止并规划准确的包/缓存变更，不以删除 offline 模式作绕行。
实际 CLI 是 `vmware-monitor mcp`；旧 `vmware-monitor-mcp` Python 入口不解析此配方的 CLI flag。

在已打开客户端中查看本地 MCP/自定义连接器设置。官方 Expert 文档给出的内置 MCP 管理位置是 **Connectors → Custom Connectors**；
手动添加或私有导入方法仍需在实际安装 build 核实。保留原有设置，先检查命令和导入预览，明确保存/启用会不会立即启动 stdio、注册工具或把 schema 发往模型。
只有这些影响符合第 1 步范围后才继续，不为找设置而发起对话。如果客户端没有私有配置入口，记录 build/缺失入口并停止，不改走公开市场上传。

原生 Connector 目录还需官方 schema 的 connector-meta.json、mcp.json、图标和可选 Skill，单个 JSON 不是完整原生包。
先按规范准备并复核；本指南不会替你上传或发布包。

## 4. 可选 Expert 方式

原生布局包括 `.codebuddy-plugin/plugin.json`、`agents/*.md` 定义、头像/README；Agent 前文与显示字段须符合官方规范。
Expert 可用以下 **plugin 片段** 引用本地 MCP 配置，它不是完整 Expert 包：

```json
{
  "dependencies": {
    "mcpServers": "./mcp.json"
  }
}
```

首次健康流程引用的配置只含 Monitor。加入 Aria 依赖可能在首摘要前启动第二连接，不能隐式启用。
选择内置 MCP 或独立 Connector 之一，避免重复；若依赖市场 Connector，必须是实际已上架的 source ID，不能假设未发布 ID 已存在。

需要生成参考副本时仍以组件唯一 canonical Skill 为源，不另维护平台专用第二正文。
MCP-only 健康流程可省略 Skill。Aria 完整 Skill 含写/安装/Bash 指令，不属于只读工作流；“read only”提示词不能关闭宿主 Bash/Write 或授权后端账号。
不要在 Agent 定义中虚构 tools 权限字段。

## 5. 验证一个小范围只读结果

使用独立可观察的宿主/工具轨迹，而非模型自称“已调用”。分阶段推进，注册成功不等于后端查询：

1. **身份/配置：** 记录宿主 build、组件/Policy 产物身份、可执行路径、预期 target，以及导入创建的文件和自动启动影响。
2. **工具表：** 核实际 tools/list；显式 --expose read 不应暴露任何 readOnlyHint 不严格为 true 的工具；不加 --allow-write。
   显式参数优先于环境中的写扩展。当前源码表为 Monitor33读取、Aria36读取/10非读；不同产物按自己的工具表核。
   read 暴露是所有注解读取工具，不是更小的任务名称白名单。
3. **后端权限：** 用专用只读账号验证一个明确的越范围请求被拒，且不泄露另一 target。
   不要向生产发写操作来证明负向；任何负向测试均需自己的安全范围。
4. **健康证据：** 按实际工具 schema 对获准 target 做一次有界 get_cluster_health_summary；保留来源、时区时间、对象身份、范围/新鲜度和缺口。
   告警/事件只能在剩余调用预算内补读。
5. **判定：** 关键事实可追溯且操作者认为有用才接受摘要；unknown、拒绝、空/不全、过期、取消、截断均保留，不解释为健康。
   target/身份冲突、未准接收者、缺工具、预算超限或任何写/降级要求均停止。

后端 RBAC、Policy 和审计路径继续生效；审计持久化 best-effort，成功操作不证明记录已持久化，模型 confirm=True 不是独立人工审批。
Shell/HTTP/CLI 绕行和自动修复不属于本流程。
后续 VM 调查须先接受 Aria 精确产物/依赖及范围，再增加独立连接；将带类型的 vSphere 标识对应到 Aria resource ID，对齐 UTC 时间窗/间隔/单位，先查指标 key 再读序列。
名字相同不足以证明同一对象；缺映射时只呈现独立观察，不给因果结论。

## 只撤销本次创建内容

变更前记录新 Expert/Connector ID 和实际本地配置路径。先停止新连接，再按客户端文档删除它的本地条目；先确认移除是否触发远端撤销或其它动作。
保留既有账号/设置，不自动删除秘密、日志和留存证据。回滚方案不等于回滚已实测。

## 安全反馈

在[接入反馈 issue](https://github.com/vmware-skills/marketplace/issues/new?template=setup-feedback.yml)中可提供 build/OS、组件版本、已到阶段、脱敏错误类别及结果是否有用。
地址、账号标识、拓扑、token 和原始日志留在本地；不从离线检查推出原生兼容、节省费用或成功部署。
