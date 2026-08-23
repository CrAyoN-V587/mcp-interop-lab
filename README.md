# MCP Interop Lab

`mcp-interop-lab` 是一个面向本地开发与小团队的 MCP 部署兼容性实验室。它通过可控故障夹具和只读探测，把“连不上 MCP”拆分为可达性、协议、访问、契约和宿主集成问题，并保存可比较的证据。

> 当前状态：`0.1.0` CLI 核心路径可运行；真实 stdio fixture 已通过，HTTP 故障夹具、历史和漂移检测正在继续实现。

## 为什么不是另一个 Inspector

[MCP Inspector](https://github.com/modelcontextprotocol/inspector) 已经适合单次交互调试；[MCP Conformance](https://github.com/modelcontextprotocol/conformance) 负责规范一致性。本项目关注的是：

- 相同探测能否稳定复现；
- 401/403、429、5xx、timeout、错误 transport 和非 MCP 页面能否正确归因；
- 2026 `server/discover` 与 2025 `initialize` 服务能否自动识别；
- 上次和本次的工具目录是否发生语义漂移；
- MCP 直接探测正常而 Codex/VS Code 等宿主失败时，能否保留对照证据。

默认只执行发现与目录查询，**不会调用业务工具**。

## 安装

当前实测环境为 Windows 11 + Python 3.12.7。官方 MCP Python SDK v2 支持 Python 3.10+；项目选择 3.12 作为当前最低版本，待本机具备 Python 3.14 后再补验证。

```powershell
python -m venv .venv
.\.venv\Scripts\python -m pip install -e ".[dev]"
```

重复执行安装命令会更新缺失项，不需要删除已有环境。

## 使用

```powershell
.\.venv\Scripts\mcp-lab check http://127.0.0.1:8000/mcp
.\.venv\Scripts\mcp-lab check .\.venv\Scripts\python.exe `
  --transport stdio `
  --arg tests\fixtures\healthy_stdio_server.py
.\.venv\Scripts\mcp-lab check http://127.0.0.1:8000/mcp `
  --format json `
  --output artifacts\probe.json
```

运行验证：

```powershell
.\.venv\Scripts\python -m pytest -q -p no:cacheprovider
.\.venv\Scripts\python -m ruff check --no-cache .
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
