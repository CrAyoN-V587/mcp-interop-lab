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

Codex 启动的隔离终端可能没有继承新安装的 Node `PATH`。先重启终端或 Codex；仍不可见时用以下绝对路径确认，不应重复安装 Node：

```powershell
& "C:\Program Files\nodejs\node.exe" --version
& "C:\Program Files\nodejs\npx.cmd" --version
```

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
