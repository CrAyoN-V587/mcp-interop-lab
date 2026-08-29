# MCP Interop Lab（中文说明）

[English README](README.md)

`mcp-interop-lab` 是一个面向 MCP 集成边界的只读诊断 CLI。它直接探测 MCP Server，记录可达性、协议协商、访问状态、目录契约和工具目录漂移，把“连不上 MCP”变成可复现的结果。项目不会调用业务工具。

当前仓库里程碑为 `0.2.0`，不发布 GitHub Release 或 PyPI 包；支持 stdio 与 Streamable HTTP、2026 `server/discover`、2025 `initialize` 回退、tools/resources/prompts 目录快照、SQLite 历史、语义 diff，以及终端/JSON/JUnit 输出。

## 快速开始

```powershell
python -m venv .venv
.\.venv\Scripts\python -m pip install -e ".[dev]"
.\scripts\demo.ps1
```

演示使用仓库内真实的 modern 与 legacy stdio fixture，不依赖外部 MCP Server。完整命令见[英文 README](README.md)，架构、环境和当前进度见：

- [项目状态](PROJECT.md)
- [持续进度](docs/PROGRESS.md)
- [架构说明](docs/architecture.md)
- [开发环境与工具链](docs/local-environment.md)
- [宿主差异证据采集指南](docs/host-evidence-guide.md)

## 0.3 计划

Host Differential Doctor 暂停开发，等待一个真实且脱敏的案例：同一目标直接探测成功，但在 Codex、VS Code 或其他 MCP 宿主中失败。若要贡献案例，请先阅读[证据指南](docs/host-evidence-guide.md)，再使用[Host mismatch Issue 模板](https://github.com/CrAyoN-V587/mcp-interop-lab/issues/new?template=host-mismatch.yml)。

## 许可证

[MIT](LICENSE)
