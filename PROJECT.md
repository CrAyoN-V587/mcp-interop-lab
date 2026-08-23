# MCP Interop Lab

状态：进行中  
类型：P3 Agent  
开始日期：2026-08-24  
最近更新：2026-08-24  
时间箱：首个可用版本 1 个夜间工作段；作品集版本 2–3 周

## 30 秒上下文

一句话目标：为 Windows 本地开发和小团队提供 fixture 驱动的 MCP 部署兼容性诊断、契约快照与漂移检测工具。

当前阶段：研究和架构已收敛，开始建立可执行 MVP。

下一步唯一动作：实现可控 HTTP/stdio 夹具与分层状态分类测试。

最近验证：本机 Python 3.12.7、Git 2.55.0 可用；GitHub CLI 未安装。

## 问题和价值

- 要解决的问题：HTTP 可达不等于 MCP 可用；认证、协议时代、transport、服务端和宿主客户端故障经常被混为一谈。
- 目标用户：MCP Server 作者、Agent 应用开发者、小型平台维护者，以及首先会使用它的项目作者本人。
- 为什么值得做：现有 Inspector 擅长单次交互调试，Conformance 验证规范实现；部署状态历史、漂移和故障归因仍有独立空间。

## 学习与作品集信号

- 重点练习能力：协议兼容设计、状态建模、测试夹具、CLI/CI 工程和 Git 里程碑管理。
- 希望证明的工程能力：能把模糊的“连不上”拆成有证据的分层诊断，并以确定性测试约束行为。
- 可能的个人增量：2026/2025 协议时代自动识别、Host 集成对照证据、目录语义 diff。

## 范围

包含：

- stdio 与 Streamable HTTP 探测；
- 2026 `server/discover`，失败后回退 2025 `initialize`；
- tools/resources/prompts 只读目录快照；
- reachability、protocol、access、contract、integration 五层诊断；
- JSON、JUnit、终端输出；
- SQLite 历史与语义漂移；
- 正常、认证、错误路径、限流、超时、非法 JSON-RPC、stdio 污染等夹具。

不包含：

- 自动调用业务工具；
- Gateway、透明代理、OAuth Server、RBAC、多租户或 SaaS；
- 完整安全审计、漏洞扫描或 Registry 全量扫描；
- 重做官方 Inspector/Conformance；
- 综合信任分数和复杂哈希链。

## 成功标准

- [ ] 一条命令能检查 HTTP 或 stdio target，并输出稳定状态、协议时代和阶段耗时。
- [ ] 401/403、429、5xx、timeout、not-MCP、invalid JSON-RPC 与 process exit 不会被混为同一失败。
- [ ] 正常 2026/2025 夹具均能发现目录，且默认不调用业务工具。
- [ ] 相邻快照能报告工具新增、删除和 schema 变化。
- [ ] JSON/JUnit 输出可供自动化使用，失败状态返回明确 exit code。
- [ ] Windows 本地完整测试通过，README 提供可复制演示。

## 计划

- [x] 1. 调研现有工具、官方协议变化和真实故障需求。
- [x] 2. 固定定位、分层状态模型和非目标。
- [ ] 3. 实现 fixture 驱动的 HTTP/stdio 探测与分类器。
- [ ] 4. 增加快照持久化、语义 diff 和机器报告。
- [ ] 5. 完成审阅、测试、公开 README 和复盘。

## 技术和环境

- 操作系统：Windows 11。
- 语言与版本：本机实际 Python 3.12.7；官方 MCP Python SDK v2 支持 Python 3.10+。待 Python 3.14 安装后再验证，不建立版本矩阵。
- 主要依赖：官方 `mcp` Python SDK v2、Typer、Pydantic、pytest、pytest-asyncio、Ruff；SQLite 使用标准库。
- 安装/准备命令：`python -m venv .venv`；`.\.venv\Scripts\python -m pip install -e ".[dev]"`
- 运行命令：`.\.venv\Scripts\mcp-lab check <target>`
- 针对性验证命令：`.\.venv\Scripts\python -m pytest tests/test_<area>.py -q`
- 完整验证命令：`.\.venv\Scripts\python -m pytest -q`；`.\.venv\Scripts\python -m ruff check .`

## 当前状态

已完成：

- 竞品与需求调研；
- 项目定位、MVP 范围和状态模型草案；
- 工具链与 Git 身份检查。

当前阻塞：

- GitHub CLI 未安装；计划使用已登录的 GitHub 页面创建仓库，然后用 Git 推送。

下一步：

- 实现确定性故障夹具和分类器测试。

未提交修改：

- 首阶段文档与工程骨架。

## 关键决策

| 决策 | 原因 | 日期 |
| --- | --- | --- |
| 使用 `mcp-interop-lab` 而非 `MCP Observatory Lite` | 避免与现有同名项目和通用观测平台混淆，突出兼容性实验室 | 2026-08-24 |
| fixture 驱动、CLI 优先 | 先建立可重复的工程证据，不把首版变成前端项目 | 2026-08-24 |
| 2026 优先、2025 回退 | 当前规范已取消握手和 session，但真实部署仍存在旧时代服务 | 2026-08-24 |
| 官方 SDK 负责协议，项目负责归因与历史 | 避免重写协议栈，把个人增量放在诊断模型 | 2026-08-24 |

## 验证证据

| 日期 | 验证内容 | 命令或步骤 | 结果 |
| --- | --- | --- | --- |
| 2026-08-24 | 本机工具链 | `python --version`、`git --version` | Python 3.12.7、Git 2.55.0 |
| 2026-08-24 | Git 提交身份 | 全局配置检查 | `CrAyoN-V587` 与 GitHub noreply 邮箱 |

## 暂停检查点

- 当前分支：尚未初始化。
- 最近稳定提交：无。
- 不能丢失的本地数据：无，项目只包含可重建的源码与文档。
- 临时假设：官方 SDK v2 的自动协商 API 可满足两代协议；安装后以实际 API 测试修正。
- 恢复时第一步：读取本文件和 `docs/PROGRESS.md`，运行完整测试。

## 已知限制和后续

- 当前只有 Windows + Python 3.12 证据，尚未建立 Linux CI。
- 真实 OAuth 登录与宿主客户端自动对照不进入首个里程碑。

