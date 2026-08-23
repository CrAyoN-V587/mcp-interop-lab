# MCP Interop Lab

`mcp-interop-lab` 是一个面向本地开发与小团队的 MCP 部署兼容性实验室。它通过可控故障夹具和只读探测，把“连不上 MCP”拆分为可达性、协议、访问、契约和宿主集成问题，并保存可比较的证据。

> 当前状态：研究与设计完成，CLI MVP 正在实现。可执行命令会随第一个代码里程碑补充。

## 为什么不是另一个 Inspector

[MCP Inspector](https://github.com/modelcontextprotocol/inspector) 已经适合单次交互调试；[MCP Conformance](https://github.com/modelcontextprotocol/conformance) 负责规范一致性。本项目关注的是：

- 相同探测能否稳定复现；
- 401/403、429、5xx、timeout、错误 transport 和非 MCP 页面能否正确归因；
- 2026 `server/discover` 与 2025 `initialize` 服务能否自动识别；
- 上次和本次的工具目录是否发生语义漂移；
- MCP 直接探测正常而 Codex/VS Code 等宿主失败时，能否保留对照证据。

默认只执行发现与目录查询，**不会调用业务工具**。

## 预期使用

```powershell
mcp-lab check http://127.0.0.1:8000/mcp
mcp-lab check --stdio python tests/fixtures/legacy_server.py
mcp-lab diff --target local-demo
mcp-lab report --format junit --output artifacts/results.xml
```

## 核心输出

每次探测保留具体状态，不生成模糊的综合健康分数：

```text
reachability : reachable
protocol     : modern_2026
access       : open
contract     : valid
integration  : not_checked
confidence   : confirmed
```

失败时附带有限、脱敏且可复现的证据；`unknown` 不会被计作宕机。

## 文档

- [项目状态](PROJECT.md)
- [持续进度](docs/PROGRESS.md)
- [需求与竞品研究](docs/research.md)
- [架构与状态模型](docs/architecture.md)
- [关键决策](docs/decisions/0001-fixture-driven-observatory.md)

## 许可证

[MIT](LICENSE)

