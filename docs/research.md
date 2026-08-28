# 需求与竞品研究

受众：项目维护者、架构审阅者和评估采用边界的开发者。

首次研究：2026-08-24
重新评估：2026-08-27

## 更新结论

问题仍然真实，但通用解法已经拥挤：

> “MCP Server 是否可达、是否合规、目录是否漂移”已经有多种成熟或快速发展的工具；本项目不再以通用 Inspector、Observatory 或契约测试框架为目标。

0.3 收窄为：

> 面向 Windows/WSL 本地开发的 MCP Host Differential Doctor：比较同一 Server 的直接探测与真实 Codex/VS Code 宿主观察，区分 Server、协议/transport、宿主配置、宿主会话和工具注入故障，并输出可复现、可脱敏的证据包。

现有 0.2 能力继续作为直接探测基线，不丢弃，也不继续横向扩展为完整平台。

## 为什么问题仍然成立

1. **HTTP 可达不等于 MCP 可用。** Registry 的 1,200 个远程端点样本中，11.2% 在登记 URL 上没有说 MCP；26.5% 则只是正常的认证/付费访问门槛，说明把非 200 一律判成故障会制造大量误报。[Registry #1487](https://github.com/modelcontextprotocol/registry/issues/1487)
2. **错误路径和错误 transport 很常见。** Registry 调查发现大量 URL 返回 HTML、405 或过期路径，Server 可能存在，但登记入口不能被真实 MCP 客户端使用。[Registry #1488](https://github.com/modelcontextprotocol/registry/issues/1488)
3. **“Server 正常、宿主失败”有直接证据。** Codex Issue 出现过独立探测立即成功，但 VS Code Codex 扩展超时并退化为 transport closed/stdin destroyed；也出现过 Codex Desktop 的既有 HTTP session 永久挂起，而新会话仍正常。[Codex #13831](https://github.com/openai/codex/issues/13831) · [Codex #32470](https://github.com/openai/codex/issues/32470)
4. **工具发现与工具可用不是同一步。** VS Code Remote SSH 曾成功启动 Server 并发现 38 个工具，但这些工具没有注入 Agent 会话。[VS Code #324993](https://github.com/microsoft/vscode/issues/324993)
5. **宿主自己的实现也可能成为故障点。** 官方 Inspector 存在 Server 在 Claude Desktop 正常、但 Inspector legacy/stdio 路径因进度通知而超时的案例。[Inspector #2028](https://github.com/modelcontextprotocol/inspector/issues/2028)
6. **协议仍在快速演进。** 官方 Inspector 和 Conformance 同时维护 2025 stateful lifecycle 与 2026 stateless/draft 场景，宿主、SDK 和 Server 的升级节奏并不一致。

上述比例只代表对应调查样本，不作为整个 MCP 生态的稳定统计。

## 2026-08-27 竞品重评

| 项目 | 已有能力 | 与本项目重合 | 新边界 |
| --- | --- | --- | --- |
| [MCP Inspector](https://github.com/modelcontextprotocol/inspector) | Web/CLI/TUI、CI、OAuth、现代/旧协议、真实 fixture、网络错误分类、schema portability lint | 高 | 作为外部验证器；不重做交互 UI、OAuth 和规范 fixture |
| [MCP Conformance](https://github.com/modelcontextprotocol/conformance) | core、backcompat、auth、metadata、draft 等官方规范场景 | 中 | 作为协议 oracle；本项目只解释真实部署与宿主差异 |
| [MCPJam Inspector](https://github.com/MCPJam/inspector) | doctor、snapshot、断言、CI、OAuth、E2E、跨客户端配置评测 | 高 | 不做客户端模拟或 LLM eval；只比较真实宿主运行证据 |
| [KryptosAI MCP Observatory](https://github.com/KryptosAI/mcp-observatory) | CI、schema drift、历史、健康评分、SARIF、攻击模拟 | 高 | 不进入安全与评分；保持只读、分层事实和本地证据 |
| [operatorsheets/mcp-observatory](https://github.com/operatorsheets/mcp-observatory) | 只读远程测量，区分 LIVE/GATED/DEAD/INCONCLUSIVE，计划长期观测 | 理念高 | 它偏公共远程端点；本项目偏本地开发环境与真实宿主对照 |
| [mcp-contracts](https://github.com/mcp-contracts/mcp-contracts) | schema 快照、破坏性变更、基线、签名、多 Server、CI | 中高 | 不扩建完整契约框架；现有 diff 只服务诊断上下文 |
| [mcp-stdio-guard](https://github.com/1Utkarsh1/mcp-stdio-guard) | stdio 污染、握手、目录与源码检查 | 中 | stdio 只是本项目的一种直接探测 transport |
| [mcp-endpoint-census](https://github.com/siliroid/mcp-endpoint-census) | Registry 规模真实握手、误报研究和可复现数据 | 中 | 不扫描公共 Registry；借鉴其测量与未知状态原则 |
| [MCP Tools](https://github.com/f/mcptools) / [IBM MCP CLI](https://github.com/IBM/mcp-cli) | 通用连接、目录、调用、配置和健康命令 | 中 | 不再增加通用交互 CLI 功能 |
| [ToolHive](https://github.com/stacklok/toolhive) / [ContextForge](https://github.com/IBM/mcp-context-forge) | Gateway、运行时、身份、策略、OTel 和企业治理 | 低 | 不做生产控制面或代理 |

## 重合度判断

- 如果继续宣传为“诊断 + 漂移的 MCP CLI”，功能重合为高，缺少清晰采用理由。
- 如果收窄为“真实宿主与直接探测的差异诊断”，重合降为中等；现有项目多集中在协议测试、客户端模拟或运行时平台。
- MCPJam 的跨客户端评测最接近新方向，但其公开定位偏模拟、行为 eval 和完整测试平台；本项目必须用真实宿主日志/状态而不是再做一套模拟器。
- 当前仓库没有 star、fork、Issue 或 GitHub Release，因此只能证明工程完成度，不能宣称已验证外部采用需求。

## 更新后的用户与场景

### Agent 应用开发者

- MCP Server 在直接 CLI 中正常，但 Codex/VS Code 中超时、挂起或不可见；
- Windows、WSL、Remote SSH 和隔离终端之间的 PATH、cwd、env 或进程生命周期不同；
- 需要一份能附在 Issue 中的脱敏证据，而不是“重启后好了”。

### MCP Server 作者

- 需要证明 Server 自身在同一时刻可达、协议有效、目录完整；
- 需要区分 Server 回归和某个宿主版本/会话的回归；
- 可以把官方 Inspector/Conformance 结果与真实宿主现象并列。

### 小型团队

- 不希望部署 Gateway 或完整 observability 平台；
- 只需要少量关键 Server 的直接基线和宿主故障证据；
- 希望把不稳定问题变成可重放 fixture 和 CI 回归。

## 0.3 路线

### 阶段 A：真实证据门槛

- 完成一个 Codex 健康基线（已于 2026-08-28 完成）；
- 收集一个直接成功、宿主失败的真实案例；
- 保存版本、拓扑、脱敏配置、时间和恢复动作；
- 在证据到位前不写宿主抽象层。

### 阶段 B：最小差异模型

- 增加 HostObservation 和 DifferentialDiagnosis；
- 先支持证据对应的一个宿主和一个输入格式；
- 区分配置失败、会话失败、目录注入失败、一致失败和证据不足；
- 把原始材料转成最小 fixture。

### 阶段 C：可复现证据包

- 关联直接探测、宿主观察、版本与时间差；
- 输出终端和 JSON；是否需要 JUnit 由真实 CI 使用场景决定；
- 生成适合 GitHub Issue 的脱敏 Markdown 摘要；
- 用官方 Inspector/Conformance 作为可选外部证据，不将其设为硬依赖。

## 明确不做

- 新 Inspector UI、Dashboard 或托管 SaaS；
- 通用客户端模拟和 LLM eval；
- OAuth Debugger、自动业务工具调用或凭据管理；
- 安全扫描、攻击模拟、健康评分或 Registry 全量扫描；
- 完整契约框架、签名、哈希链；
- Gateway、代理、RBAC、多租户、Redis、Celery 或微服务；
- 没有真实样本支撑的 Codex/VS Code/Claude 通用适配层。

## 需求验证标准

0.3 只有达到以下任一条件，才继续扩大宿主支持：

- 本项目稳定复现至少三个不同的真实宿主故障类别；或
- 收到至少一个外部用户提交的可重现案例；或
- 有真实 CI/Issue 工作流持续消费证据包。

否则在完成一个高质量案例后停止扩展，把项目保持为作品集中的诊断工程样例。
