# ADR 0003：把 0.3 收窄为真实宿主差异诊断

状态：已接受
日期：2026-08-27
受众：项目维护者与架构审阅者

## 背景

0.2 已具备 HTTP/stdio 只读探测、协议时代识别、分层状态、历史和目录语义 diff。重新调研后，通用 MCP 测试领域的重合明显增加：

- 官方 MCP Inspector v2 已提供 Web、CLI、TUI、CI、真实测试 Server、现代/旧协议和错误分类；
- MCPJam 已提供 doctor、snapshot、断言、CI 和跨客户端评测；
- KryptosAI MCP Observatory 已提供 schema drift、历史趋势和 CI 报告；
- mcp-contracts 已专门处理契约快照和破坏性变更；
- operatorsheets/mcp-observatory 与本项目共享“只读、区分 gated 与 failed、避免误报”的测量原则。

继续扩展通用 Inspector、契约框架或 Observatory 会增加维护成本，却不会形成清晰的项目差异化价值。与此同时，真实 Issue 仍反复出现一种未被轻量工具完整解决的故障：Server 直接探测正常，但 Codex、VS Code 或其远程运行环境发生配置拒绝、会话挂起、transport 退化或工具未注入。

## 决策

0.3 的唯一产品方向改为 **MCP Host Differential Doctor**：

> 对同一 MCP Server 的直接探测结果和一个真实 Agent 宿主观察进行对照，判断问题更可能位于 Server、协议/transport、宿主配置、宿主会话，还是工具注入层，并输出可复现、可脱敏的证据包。

具体约束：

- 先支持一个有真实样本的宿主；默认优先 Codex，只有证据来自 VS Code 时才改为 VS Code；
- 直接探测继续复用现有 `check`/`run`，不重写 MCP 客户端；
- 官方 Inspector 和 Conformance 作为可选外部验证器或对照证据，不复制其场景；
- 首版由宿主操作者显式选择日志或粘贴必要片段，不扫描整台机器；
- 原始证据保存在被 Git 忽略的 `.local-cases/`，只有人工脱敏后的最小 fixture 才能进入仓库；
- 不在证据充分前设计通用插件体系、宿主抽象层或日志解析框架；
- 0.3 不增加 OAuth 调试、业务工具调用、Dashboard、Registry 扫描、安全评分或完整契约系统。

## 实现门槛

满足以下条件前，不开始 0.3 业务代码：

1. 完成一个 Codex 健康基线：同一 fixture 的直接探测与 Codex `/mcp` 均成功；
2. 收集至少一个真实的“直接成功、宿主失败”案例，包含时间、版本、运行拓扑、脱敏配置、宿主现象和直接探测结果；
3. 能把案例归入一个具体且可自动验证的状态，而不是笼统的 `host_failed`；
4. 为该状态先写 fixture 和验收测试，再实现最小导入与对照逻辑。

## 首批候选状态

- `host_config_failure`：宿主在启动前拒绝配置，例如 transport 缺失或字段不兼容；
- `host_session_failure`：独立直接会话成功，但既有宿主会话超时、挂起或 transport closed；
- `host_catalog_injection_failure`：宿主已连接并发现目录，但工具没有进入 Agent 可用集合；
- `consistent_failure`：直接探测和宿主观察指向相同 Server/transport 故障；
- `insufficient_evidence`：证据不足，不强行归因。

状态名称只有在真实样本和测试共同证明需要时才进入公开模型。

## 成功标准

- 一个命令能读取一份显式选择、已脱敏的宿主观察，并与刚完成的直接探测关联；
- 输出保留宿主、宿主版本、操作系统/远程拓扑、目标身份、时间差和证据来源；
- 至少三个 fixture 分别覆盖配置失败、会话失败和目录注入失败，其中至少一个来自真实案例；
- 缺少关键证据时输出 `insufficient_evidence`，不把未知情况判为 Server 故障；
- Windows 本地和 Windows/Ubuntu CI 保持通过；
- README 能用一个真实案例解释该工具相对 Inspector、Conformance 和通用 Observatory 的边界。
