# 开发环境与工具链

受众：运行项目的工具操作者，以及准备贡献代码或案例的维护者。

本页区分运行必需项和按需工具。安装额外工具不是使用 `mcp-lab` 的前置条件。

## 必需环境

| 项目 | 要求 | 用途 |
| --- | --- | --- |
| Python | 3.12+ | CLI、fixture 和测试 |
| 操作系统 | Windows 为主要本地场景；CI 覆盖 Windows/Ubuntu | stdio、HTTP 与跨平台回归 |
| Git | 仅克隆或贡献代码时需要 | 版本管理 |

项目环境可以通过同一组幂等命令创建或修复：

```powershell
python -m venv .venv
.\.venv\Scripts\python -m pip install -e ".[dev]"
.\.venv\Scripts\python -m pytest -q -p no:cacheprovider
.\.venv\Scripts\python -m ruff check --no-cache .
```

缺少依赖时重复安装命令即可，不要求先删除环境，也不重复校验未变化安装包的哈希。

## 0.2.0 发布验收

需要验证发布产物时，在临时环境安装打包工具，然后构建、检查元数据，并把 wheel 安装到一个全新的虚拟环境：

```powershell
python -m pip install "build>=1,<2" "twine>=6,<8"
python -m build
python -m twine check dist/*
$releaseVenv = Join-Path $env:TEMP "mcp-interop-lab-release-020"
python -m venv $releaseVenv
$wheel = (Get-ChildItem dist\*.whl).FullName
& "$releaseVenv\Scripts\python.exe" -m pip install $wheel
& "$releaseVenv\Scripts\mcp-lab.exe" version
```

最后一条命令应输出 `0.2.0`。CI 在 Ubuntu 上执行同一验收，Windows/Ubuntu 的原有测试矩阵保持不变。此流程只验证发布包，不会发布到包索引；上传仍是单独的维护者操作。

## 按需工具

### GitHub CLI

[GitHub CLI](https://cli.github.com/) 用于维护 Issue、PR、Actions 和 Release；运行探测器不需要它。

```powershell
gh --version
gh auth status
```

认证是当前仓库操作者的独立动作。安装 `gh` 不代表已经登录，也不授予仓库写权限。

### uv

[uv](https://docs.astral.sh/uv/) 可用于更快地创建和同步 Python 环境。当前 `.venv + pip` 工作流仍受支持，因此迁移包管理器应作为独立改动处理。

```powershell
uv --version
```

### Node.js 和 MCP Inspector

Node.js/npm 只在运行官方 MCP Inspector 等外部对照工具时需要。Windows 新安装命令行工具后，应先打开新终端刷新 `PATH`；如果当前 Codex 隔离终端仍看不到工具，应检查该执行上下文继承的 `PATH`，不要把环境刷新问题误判为项目依赖损坏。

```powershell
node --version
npx --version
npx --yes @modelcontextprotocol/inspector --cli --help
```

仅使用 `npx.cmd` 的绝对路径不一定足够，因为 npm 的安装脚本仍可能通过 `PATH` 查找 `node`。

### Python 3.14

Python 3.14 适合作为未来兼容矩阵的一项，不应替换已经工作的 Python 3.12 环境，也不是当前 MVP 的前置条件。

### Docker Desktop

[Docker Desktop](https://docs.docker.com/desktop/setup/install/windows-install/) 只在以下场景需要：

- 多个 MCP 服务的可重复编排；
- DNS、代理、端口和网络中断实验；
- 本地复现 Linux 容器环境；
- 需要隔离的第三方服务 fixture。

当前 stdio 和本地 HTTP fixture 均不依赖 Docker。

## 宿主差异证据采集

Codex 健康基线只需要现有 Python 环境和 Codex Desktop/CLI：

- fixture 使用用户级 MCP 配置，不要求项目级 `.codex`；
- `/mcp` 用于查看连接状态，不应假设列表项或编辑页中的无变化按钮可点击；
- 工具发现应在新的 Codex 任务中单独验证；
- 原始截图、日志和配置保存在被 Git 忽略的 `.local-cases/`。

完整步骤见[宿主差异证据采集指南](host-evidence-guide.md)。
