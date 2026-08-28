# 宿主差异证据采集指南

受众：复现 MCP 宿主问题的操作者、案例贡献者和项目维护者。

本指南规定 0.3 实现所需的最小输入。目标不是收集大量日志，而是回答：

> 同一 MCP Server 在直接探测和 Codex/VS Code 宿主中，究竟在哪一层开始出现不同结果？

仓库维护者已经完成 Codex 健康基线。其他环境只有在贡献新宿主或复现差异时才需要重复基线流程。

## 身份和公开边界

- **宿主操作者**运行直接探测和宿主验证，并在故障恢复前保存现场。
- **案例贡献者**只提交脱敏后的最小材料，不提交完整 PATH、账号、凭据或原始会话。
- **项目维护者**决定材料是否足以形成 fixture，并负责公开前的最终检查。
- **Coding Agent**可以协助归约和验证证据，但不能代替材料所有者授权公开。

原始材料应保存在被 Git 忽略的 `.local-cases/`。仓库只接受能够自动重放的最小脱敏 fixture。

## 建立健康基线

以下 PowerShell 命令从仓库根目录运行，不依赖固定盘符或个人目录：

```powershell
python -m venv .venv
.\.venv\Scripts\python -m pip install -e ".[dev]"

$repoRoot = (Resolve-Path .).Path
$python = Join-Path $repoRoot ".venv\Scripts\python.exe"
$fixture = Join-Path $repoRoot "tests\fixtures\healthy_stdio_server.py"
$caseDir = Join-Path $repoRoot ".local-cases\baseline-codex"
New-Item -ItemType Directory -Force $caseDir

& (Join-Path $repoRoot ".venv\Scripts\mcp-lab.exe") check `
  $python `
  --transport stdio `
  --arg $fixture `
  --name interop-lab-fixture `
  --format json `
  --output (Join-Path $caseDir "direct.json")
```

预期：exit code 为 `0`，状态为 reachable/open/valid，并发现 fixture 提供的一个 tool、resource 和 prompt。

按照[官方 Codex MCP 文档](https://developers.openai.com/codex/mcp/)添加用户级 STDIO Server。若同名配置已经存在，不要重复添加：

```powershell
codex mcp add interop-lab-fixture -- $python $fixture
codex mcp get interop-lab-fixture
```

桌面端保存或 CLI 添加后，应按界面提示 Restart，或者完全重启桌面应用。不要根据旧教程猜测配置字段。

在 Codex 中分两层验证：

1. 使用 `/mcp` 确认 Server 已启用或已连接；该列表不一定展示工具，也不要求列表项可以点击。
2. 新建一个任务，要求只列出 `interop-lab-fixture` 提供的工具；若允许无副作用验证，再调用 `echo` 并保存返回结果。

在 `.local-cases/baseline-codex/notes.md` 中记录：

```markdown
# Codex healthy baseline

- Evidence time:
- Codex Desktop/CLI version:
- Operating system and topology:
- Direct probe summary:
- Host configuration status:
- Host tool discovery result:
- Optional echo result:
- Context differences or limitations:
```

## 遇到真实故障时

当某个 MCP Server 在 Codex 或 VS Code 中失败时，先不要立即重启或重装：

1. 记录本地时间、宿主名称和版本、Windows/WSL/Remote SSH 拓扑；
2. 保存宿主显示的完整错误、连接状态和相关日志片段；
3. 只复制该 Server 的配置，token、Cookie、Authorization、账号和个人目录值替换为 `<redacted>`；环境变量只保留变量名；
4. 在同一台机器、尽量相同的环境中立即运行 `mcp-lab check`；
5. 记录直接探测是成功、访问受限、不可达还是协议失败，以及两次观察相隔多久；
6. 保存重启宿主、重建会话或修正 PATH 等恢复动作前后的结果；
7. 把原始材料放入 `.local-cases/case-YYYYMMDD-short-name/`，不要直接提交。

建议的 `notes.md`：

```markdown
# Case title

- Evidence time:
- Host and version:
- Operating system and topology: Windows / WSL / Remote SSH / local
- MCP transport: stdio / Streamable HTTP
- Target identity:
- Host observation:
- Direct probe result:
- Observation time delta:
- Recovery action and result:
- Redacted configuration excerpt:
- Evidence file list:
```

## 第一份故障案例的限制

当前 `mcp-lab` 不向远程 Server 提供凭据。第一份案例应优先选择：

- 本地 stdio Server；或
- 不需要认证的本地 HTTP Server。

不要把“直接探测得到 401，而宿主带凭据后成功”当成宿主差异故障。两次观察的访问上下文不同，不能形成有效对照。

只有同时满足以下条件，维护者才会把案例归约为公开 fixture：

- 已删除 token、账号、个人绝对路径和无关会话内容；
- 保留问题所需的最小事件顺序；
- 能由自动化测试重放；
- 材料所有者明确同意公开脱敏版本。

案例贡献者不需要自行设计 JSON schema 或编写解析器；数据模型由第一份真实、可验证的故障证据决定。
