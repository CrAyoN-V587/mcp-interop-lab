# 需求与竞品研究

研究日期：2026-08-24

## 结论

通用“MCP Observatory”已经拥挤，且存在同名开源项目。更有价值的切口是：

> 面向 Windows、本地开发和小团队的 MCP 部署可靠性与兼容性诊断工具：持续探测真实 MCP 服务，区分服务端、协议、认证、transport 和宿主客户端故障，并保存历史、漂移与可复现证据。

项目公开名使用 `mcp-interop-lab`，中文可称“MCP 兼容性实验室”。

## 真实需求

1. **HTTP 可达不等于 MCP 可用。** 官方 Registry 的端点调查曾发现返回普通 HTML、错误路径、受认证保护、限流和不确定错误的多种情况，说明只看状态码会产生大量误报。[Registry #1487](https://github.com/modelcontextprotocol/registry/issues/1487)
2. **协议处于迁移期。** 2026-07-28 规范取消 `initialize`/`initialized` 和协议 session，引入可选 `server/discover`；官方 Python SDK v2 的客户端会先尝试现代发现并回退到旧握手。[规范说明](https://blog.modelcontextprotocol.io/posts/2026-07-28/) · [Python SDK 变化](https://github.com/modelcontextprotocol/python-sdk/blob/main/docs/whats-new.md)
3. **“服务正常、宿主失败”真实存在。** Codex 问题中出现过直接探测成功，而 VS Code 扩展或既有会话超时/挂起的案例。[Codex #13831](https://github.com/openai/codex/issues/13831) · [Codex #32470](https://github.com/openai/codex/issues/32470)
4. **动态目录会漂移。** Server 升级、授权上下文和通知丢失都可能导致宿主看到过期或不完整的工具目录，因此快照必须绑定时间、协议与访问上下文。

上述比例只代表对应调查样本，不作为整个 MCP 生态的稳定统计。

## 目标用户和场景

### MCP Server 作者

- 发布前验证 stdio/HTTP 能启动并完成协议交互；
- SDK 升级后检查协议时代、capability 与工具 schema 是否意外改变；
- 在 CI 中生成 JSON/JUnit 证据。

### Agent 应用开发者

- 判断问题在 Server、transport、认证、协议还是宿主缓存；
- 保存直接探测结果，与 Codex、VS Code 等宿主失败进行对照；
- 检查长期运行后目录或认证状态是否变化。

### 小型团队维护者

- 周期性探测少量自有 Server；
- 只查看新故障、恢复和契约变化；
- 保留趋势，但不引入完整 SaaS 运维平台。

## 相似项目与边界

| 项目 | 已有能力 | 本项目不重复的边界 |
| --- | --- | --- |
| [MCP Inspector](https://github.com/modelcontextprotocol/inspector) | Web/CLI/TUI、单次连接、目录和工具调用 | 不重做交互调试 UI；侧重历史、漂移和分层归因 |
| [MCP Conformance](https://github.com/modelcontextprotocol/conformance) | 官方协议一致性场景与 CI | 不重写规范测试套件；必要时作为外部 oracle |
| [mcp-endpoint-census](https://github.com/siliroid/mcp-endpoint-census) | Registry 规模端点调查、checkpoint、限速 | 不默认扫描公共 Registry；面向用户自己的目标和 CI |
| [mcp-observatory](https://github.com/KryptosAI/mcp-observatory) | 已使用 Observatory 名称 | 避免同名，突出 interop lab 和故障夹具 |
| [mcp-contracts](https://github.com/mcp-contracts/mcp-contracts) | 契约测试 | 契约 diff 只是本项目一层，不成为完整契约框架 |
| [mcp-stdio-guard](https://github.com/1Utkarsh1/mcp-stdio-guard) | stdio 污染与启动检查 | 将 stdio 作为 transport 之一，不扩展为静态源码扫描器 |

## 首版路线

### 里程碑 1：确定性协议探测

- 可控 2026/2025、认证、HTML、限流、超时、非法 JSON-RPC、stdio 污染夹具；
- HTTP/stdio 只读探测；
- 分层分类与明确 exit code；
- 终端和 JSON 输出。

### 里程碑 2：历史与漂移

- SQLite 保存 observation 与规范化目录；
- 工具新增、删除、schema 变化；
- JUnit/Markdown 报告；
- 探针版本随结果保存，避免升级探针造成伪漂移。

### 里程碑 3：真实集成

- Inspector CLI 对照；
- Codex/Claude/VS Code 配置导入；
- 轻量定时执行和失败恢复；
- 只有真实需求出现后才考虑本地 Dashboard。

## 明确不做

- Gateway、代理、路由、RBAC、多租户；
- 自动调用任意业务工具；
- OAuth Server；
- 安全扫描、信任评分或 Registry 全量爬取；
- Redis、Celery、微服务或首版 React 前端；
- 每个输出建立哈希链或无消费者的制品固定。

