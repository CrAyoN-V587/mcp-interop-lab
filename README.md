# MCP Interop Lab

[![CI](https://github.com/CrAyoN-V587/mcp-interop-lab/actions/workflows/ci.yml/badge.svg)](https://github.com/CrAyoN-V587/mcp-interop-lab/actions/workflows/ci.yml)

`mcp-interop-lab` 是一个面向 Windows/WSL 本地开发的 MCP 兼容性实验室。已实现部分通过可控故障夹具和只读探测，把“连不上 MCP”拆分为可达性、协议、访问和契约问题；下一阶段将比较真实 Codex/VS Code 宿主观察与直接探测，定位宿主特有故障。

> 当前状态：`v0.1.0` 是稳定发布点；`main` 的 `0.2.0.dev0` 多目标回归已完成。0.3 Host Differential Doctor 目前只有研究、ADR 和证据采集指南，尚未实现。

## 为什么不是另一个 Inspector

[MCP Inspector](https://github.com/modelcontextprotocol/inspector) v2 已提供 Web/CLI/TUI、CI、OAuth、真实 fixture 和错误分类；[MCP Conformance](https://github.com/modelcontextprotocol/conformance) 负责规范一致性；[MCPJam](https://github.com/MCPJam/inspector) 与 [MCP Observatory](https://github.com/KryptosAI/mcp-observatory) 也覆盖测试、评测、漂移和发布门禁。本项目不再以通用 Inspector 或 Observatory 为目标。

0.2 已完成的直接探测基线关注：

- 相同探测能否稳定复现；
- 401/403、429、5xx、timeout、错误 transport 和非 MCP 页面能否正确归因；
- 2026 `server/discover` 与 2025 `initialize` 服务能否自动识别；
- 上次和本次的工具目录是否发生语义漂移；

0.3 只研究一个更窄的问题：

- 同一 MCP Server 直接探测正常时，真实 Codex/VS Code 宿主究竟在配置、会话、transport 还是工具注入层失败；
- 能否把宿主现象、直接探测、版本和时间差整理成可重放、可脱敏的证据包；
- 能否把官方 Inspector/Conformance 作为外部 oracle，而不是复制它们。

默认只执行发现与目录查询，**不会调用业务工具**。

自动兼容路径已经由独立 legacy-only fixture 验证：客户端先尝试 2026 `server/discover`，收到 method-not-found 后回退 2025 `initialize`，随后只列出目录。fixture 的消息轨迹测试会断言没有出现 `tools/call`。

## 安装

当前实测环境为 Windows 11 + Python 3.12.7。官方 MCP Python SDK v2 支持 Python 3.10+；项目选择 3.12 作为当前最低版本，待本机具备 Python 3.14 后再补验证。

```powershell
python -m venv .venv
.\.venv\Scripts\python -m pip install -e ".[dev]"
```

重复执行安装命令会更新缺失项，不需要删除已有环境。

## 使用

最快演示（约 1 分钟）会批量探测现代与 legacy fixture、保存两个相同快照并确认没有漂移：

```powershell
.\scripts\demo.ps1
```

也可以逐条运行：

```powershell
.\.venv\Scripts\mcp-lab check http://127.0.0.1:8000/mcp
.\.venv\Scripts\mcp-lab check .\.venv\Scripts\python.exe `
  --transport stdio `
  --arg tests\fixtures\healthy_stdio_server.py
.\.venv\Scripts\mcp-lab check http://127.0.0.1:8000/mcp `
  --format json `
  --output artifacts\probe.json
.\.venv\Scripts\mcp-lab check http://127.0.0.1:8000/mcp `
  --database artifacts\history.sqlite3 `
  --name local-server
.\.venv\Scripts\mcp-lab diff local-server `
  --database artifacts\history.sqlite3
.\.venv\Scripts\mcp-lab check http://127.0.0.1:8000/mcp `
  --format junit `
  --output artifacts\probe.xml
.\.venv\Scripts\mcp-lab clean
```

批量回归使用版本化 TOML；仓库提供可直接运行的 [`mcp-lab.example.toml`](mcp-lab.example.toml)：

```powershell
.\.venv\Scripts\mcp-lab run `
  --config mcp-lab.example.toml `
  --database artifacts\history.sqlite3 `
  --format junit `
  --output artifacts\batch.xml
```

配置中的 `@python` 表示当前 `mcp-lab` 所在的 Python 解释器，避免虚拟环境在 Windows (`Scripts`) 与 Linux (`bin`) 的路径差异；普通 `python` 仍按系统 `PATH` 解析。首版按声明顺序执行，不引入后台调度或并发 worker。

`diff` 只比较协议协商成功且目录契约有效的快照。失败探测仍会保存在历史中，但不会被误判成“所有工具被删除”；同一 `--name` 指向多个端点时会要求改用唯一名称。`clean` 只删除由本工具新建或接管的带标记产物目录，不会接管已有内容的同名文件夹；请不要在已标记的 `artifacts` 中混放需要长期保留的手工文件。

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

## 0.3 路线：Host Differential Doctor

0.3 不会直接开始编码。第一道门槛是同一健康 fixture 在直接探测和 Codex `/mcp` 中都成功；第二道门槛是至少一份“直接成功、宿主失败”的真实案例。

第一版只会支持：

- 一个由真实案例决定的宿主，默认优先 Codex；
- 一个显式选择、已经脱敏的宿主证据格式；
- 配置失败、会话失败、目录注入失败、一致失败或证据不足中的一个真实状态；
- 终端/JSON 结果和适合附在 GitHub Issue 中的 Markdown 证据摘要。

不会增加 Dashboard、OAuth Debugger、安全评分、Registry 扫描、通用客户端模拟或宿主插件框架。具体决策见 [ADR 0003](docs/decisions/0003-host-differential-doctor.md)。

开始前请完成[宿主差异证据采集指南](docs/host-evidence-guide.md)中的 Codex 健康基线。原始截图、配置和日志保存在被 Git 忽略的 `.local-cases/`，不会进入普通提交。

## 本机环境建议

当前 Windows 环境已经具备完成 MVP 所需的 Python、Git 和 Node.js。下一阶段最值得补的是 GitHub CLI；其余工具按场景安装，不需要为了“完整技术栈”一次性堆满环境：

- **建议现在安装：** [GitHub CLI](https://cli.github.com/)，用于直接查看 Actions、Issue、Release 和仓库状态；当前本机尚未安装 `gh`。
- **建议随后安装：** [uv](https://docs.astral.sh/uv/getting-started/installation/)，用于更快地创建、同步和锁定 Python 环境；当前 `venv + pip` 已能工作，因此不阻塞开发。
- **已经足够：** Python 3.12.7。项目要求 Python 3.12+；Python 3.14 适合以后作为兼容性验证项，不建议现在替换可工作的主环境。
- **已经安装：** Node.js 24.19.0、npm/npx 11.17.0，可运行官方 MCP Inspector。Codex 隔离终端若找不到命令，先重启终端刷新 `PATH`；仍不可见时只为当前 PowerShell 把 `C:\Program Files\nodejs` 加入 `PATH`，无需重装。
- **暂不需要：** [Docker Desktop](https://docs.docker.com/desktop/setup/install/windows-install/)。等项目进入多服务编排、网络故障注入或 Linux 容器 CI 复现时再安装。

更具体的用途和验收命令见[本机环境说明](docs/local-environment.md)。

## 文档

- [项目状态](PROJECT.md)
- [持续进度](docs/PROGRESS.md)
- [需求与竞品研究](docs/research.md)
- [架构与状态模型](docs/architecture.md)
- [关键决策](docs/decisions/0001-fixture-driven-observatory.md)
- [0.2 多目标配置决策](docs/decisions/0002-multi-target-config.md)
- [0.3 宿主差异诊断决策](docs/decisions/0003-host-differential-doctor.md)
- [宿主差异证据采集指南](docs/host-evidence-guide.md)
- [本机环境说明](docs/local-environment.md)
- [0.1 项目复盘](docs/retrospective.md)
- [版本变更](CHANGELOG.md)

## 许可证

[MIT](LICENSE)
