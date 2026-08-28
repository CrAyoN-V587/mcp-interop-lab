# ADR 0002：用最小 TOML 配置支持多目标回归

状态：已接受
日期：2026-08-24
受众：项目维护者与架构审阅者

## 背景

0.1 已能可靠探测单个 target，但本地 Agent 开发常同时依赖多个 MCP Server。目标使用场景需要重复检查一组已知目标，而不是每次复制长命令；这也是从“单次诊断 CLI”走向轻量 observatory 的最小增量。

## 决策

增加版本化 TOML 配置和 `mcp-lab run --config <path>`：

```toml
version = 1

[[targets]]
name = "local-modern"
transport = "stdio"
address = "@python"
args = ["tests/fixtures/healthy_stdio_server.py"]
cwd = "."
timeout_seconds = 10

[[targets]]
name = "remote-example"
transport = "http"
address = "http://127.0.0.1:8000/mcp"
timeout_seconds = 5
```

- 使用 Python 标准库 `tomllib`，不新增配置解析依赖；
- 配置版本当前必须是 `1`，未知字段直接报错；
- target name 在一个配置内必须唯一，避免历史和 diff 歧义；
- HTTP target 的 address 必须使用 `http://` 或 `https://`，stdio target 则必须是 command；transport/address 矛盾在探测前作为配置错误退出；
- 相对 `cwd` 以配置文件所在目录解析，stdio args 仍交给目标进程按其 cwd 解释；
- stdio 的特殊地址 `@python` 明确表示运行 `mcp-lab` 的当前 Python，用于跨平台启动同一环境中的 Python Server；普通 `python` 不会被偷偷改写；
- 首版顺序执行，确保输出稳定并避免同时拉起过多本地服务；
- 每个结果沿用单目标模型，SQLite 仍按 run 保存；
- 批量退出码按 `5 > 4 > 3 > 0` 聚合，不用平均分掩盖失败；
- 终端、JSON、JUnit 都提供批量输出，其中 JUnit 每个 target 对应一个 testcase。

## 不做

- 不加入 cron、后台 daemon、重试编排或并发 worker；
- 不在配置里加入明文 headers、token 或环境变量；
- 不自动扫描 Registry 或整台宿主机；
- 不为单一配置建立数据库迁移框架。

如果顺序执行成为可测量瓶颈，再以显式 `--jobs` 增加有限并发，而不是提前引入调度系统。

## 成功标准

- 一个配置能同时探测 modern 与 legacy stdio fixture；
- JSON/JUnit 能表达每个 target，综合 exit code 保留最严重失败；
- SQLite 保存每次独立探测，后续仍可按唯一 name diff；
- 相对 cwd、重复名称、未知字段和非法 timeout 均有测试；
- Windows 本地与 Windows/Ubuntu CI 通过。
