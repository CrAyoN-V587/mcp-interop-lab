# 本机环境说明

本页区分“当前开发必需”和“未来场景可选”，避免因安装工具本身打断项目推进。

## 当前已满足

| 项目 | 本机状态 | 用途 | 结论 |
| --- | --- | --- | --- |
| Windows 11 | 已有 | 主要开发与 Windows 兼容验证 | 保持 |
| Python 3.12.7 | 已有 | CLI、fixture、测试 | 当前主环境 |
| Git 2.55.0 | 已有 | 版本管理与推送 | 当前足够 |
| Node.js 24.19.0 | 已有 | 官方 MCP Inspector | 无需重装 |
| npm/npx 11.17.0 | 已有 | 临时运行 Inspector 等 Node CLI | 无需升级追新 |

Codex 启动的隔离终端可能没有继承新安装的 Node `PATH`。先重启终端或 Codex；仍不可见时把已安装目录只加入**当前 PowerShell 进程**，不应重复安装 Node：

```powershell
$env:Path = "C:\Program Files\nodejs;$env:Path"
node --version
npx --version
npx --yes @modelcontextprotocol/inspector --cli --help
```

只用绝对路径启动 `npx.cmd` 还不够：npm 的安装脚本仍会从 `PATH` 查找 `node`。本项目已用上述方式实际运行 Inspector 2.3.0，无需修改系统级环境变量。

## 建议现在安装

### GitHub CLI

下载：[GitHub CLI](https://cli.github.com/)

它能把 Actions、Issue、Release、PR 和仓库检查放进同一工作流，是当前最明显的效率缺口。安装后打开新终端并验收：

```powershell
gh --version
gh auth status
```

登录属于一次性用户操作；之后常规仓库读写仍按工作区授权执行。

## 建议随后安装

### uv

安装说明：[uv 官方文档](https://docs.astral.sh/uv/getting-started/installation/)

`uv` 适合后续增加锁文件、CI 和多 Python 版本验证。现阶段的 `.venv + pip` 已可重复安装，所以它是提效项而不是阻塞项。安装后验收：

```powershell
uv --version
```

在迁移到 `uv` 前应单独提交依赖工作流变更，避免一边开发功能一边替换包管理方式。

## 按需安装

### Python 3.14

仅在准备建立 3.12/3.14 兼容矩阵时安装。不要删除 Python 3.12，也不要把验证新版本变成 MVP 前置条件。

### Docker Desktop

安装说明：[Docker Desktop for Windows](https://docs.docker.com/desktop/setup/install/windows-install/)

只有在实现以下任一场景时再安装：

- 多个 MCP 服务的可重复编排；
- DNS、代理、端口和网络中断故障实验；
- 本地复现 Linux CI；
- 需要隔离的第三方服务夹具。

当前 stdio 与本地 HTTP fixture 均不依赖 Docker。

## 项目环境重建

```powershell
python -m venv .venv
.\.venv\Scripts\python -m pip install -e ".[dev]"
.\.venv\Scripts\python -m pytest -q -p no:cacheprovider
.\.venv\Scripts\python -m ruff check --no-cache .
```

同一安装命令可以重复运行；缺少依赖时补齐即可，不需要先删除环境或重复校验安装包哈希。

## 0.3 证据采集不需要新增环境

Host Differential Doctor 的第一步只需要现有 Python 环境和 Codex Desktop/CLI，不需要安装 Docker、数据库服务或日志平台。

- Codex MCP 配置使用用户级设置；MyAttempt 不创建项目级 `.codex`；
- 可以通过桌面端“设置 → MCP servers”添加健康 fixture；
- 使用 `/mcp` 查看连接和目录状态；
- CLI 用户先运行 `codex mcp --help`、`codex mcp list`，再按[官方 Codex MCP 文档](https://developers.openai.com/codex/mcp/)操作；
- 原始截图和日志保存在被 Git 忽略的 `.local-cases/`。

完整步骤见[宿主差异证据采集指南](host-evidence-guide.md)。
