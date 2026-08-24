# MCP Interop Lab

状态：0.1 已发布，0.2 多目标回归里程碑已完成
类型：P3 Agent  
开始日期：2026-08-24  
最近更新：2026-08-24  
时间箱：首个可用版本 1 个夜间工作段；作品集版本 2–3 周

## 30 秒上下文

一句话目标：为 Windows 本地开发和小团队提供 fixture 驱动的 MCP 部署兼容性诊断、契约快照与漂移检测工具。

当前阶段：`v0.1.0` 已推送；0.2 多目标 TOML 回归已实现、独立审阅、完整验证并推送到 `main`。

下一步唯一动作：下次会话先选择一个真实 Codex 或 VS Code 宿主故障样本，定义最小对照证据，再决定是否进入 0.3 实现。

最近验证：53 个测试和 Ruff 通过；Terra high 复核无 P0/P1；真实配置同时识别 modern_2026/legacy_2025；GitHub Actions run `32676190588` 的 Windows/Ubuntu job 均成功。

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

- [x] 一条命令能检查 HTTP 或 stdio target，并输出稳定状态、协议时代和阶段耗时。
- [x] 401/403、402、407、429、5xx、timeout、not-MCP、invalid JSON-RPC 与 process exit 有独立证据和状态。
- [x] 正常 2026/2025 夹具均能发现目录，且轨迹证明默认不调用业务工具。
- [x] 相邻有效快照能报告工具新增、删除和 schema 变化，失败运行不会制造假删除。
- [x] JSON/JUnit 输出可供自动化使用，失败状态返回明确 exit code。
- [x] Windows 本地完整测试、Windows/Ubuntu CI 通过，README 提供已实际运行的一键演示。

## 计划

- [x] 1. 调研现有工具、官方协议变化和真实故障需求。
- [x] 2. 固定定位、分层状态模型和非目标。
- [x] 3. 实现 fixture 驱动的 HTTP/stdio 探测与分类器。
- [x] 4. 增加快照持久化、语义 diff 和机器报告。
- [x] 5. 完成审阅、测试、公开 README 和复盘。
- [x] 6. 以严格 TOML 配置运行多个已知目标，不引入后台调度。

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
- `mcp-lab` CLI、分层 Pydantic 模型和官方 SDK v2 探测器；
- 终端/JSON 输出、明确 exit code 与项目 artifacts 清理入口；
- 真实 stdio fixture 和 15 个自动化测试。
- 真实 HTTP 故障 fixture、SQLite 历史、语义 diff、JSON/JUnit 报告；
- 审阅后修复成功 HTTP 掩盖协议错误、失败快照假删除、同名端点混比和越界清理。
- legacy-only stdio fixture、402/403/407 route、Windows 子进程回收测试和双平台 CI。
- 官方 Inspector 外部对照、一键演示、干净 wheel 安装和 0.1 复盘。
- 0.2 严格 TOML 配置、顺序多目标运行、聚合报告与混合状态 E2E。

当前阻塞：

- 无。

下一步：

- 收集一个“直接探测正常、宿主接入失败”的真实样本，先定义证据边界，不预先建设宿主适配框架。

未提交修改：

- 无；当前功能里程碑和交接资料均已形成可恢复的提交。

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
| 2026-08-24 | CLI/模型/分类单元测试 | `python -m pytest -q -p no:cacheprovider` | 15 passed |
| 2026-08-24 | 代码检查 | `python -m ruff check --no-cache .` | All checks passed |
| 2026-08-24 | 真实 stdio 探测 | `mcp-lab check ... --transport stdio --format json` | 2026-07-28；tools/resources/prompts 各 1 |
| 2026-08-24 | HTTP、历史、diff、报告完整测试 | `python -m pytest -q -p no:cacheprovider` | 39 passed |
| 2026-08-24 | 阶段 3 代码检查 | `python -m ruff check --no-cache .` | All checks passed |
| 2026-08-24 | legacy、访问状态与子进程回收 | `python -m pytest -q -p no:cacheprovider` | 44 passed |
| 2026-08-24 | 阶段 4 代码检查 | `python -m ruff check --no-cache .` | All checks passed |
| 2026-08-24 | 0.1 最终本地测试 | `python -m pytest -q -p no:cacheprovider` | 44 passed |
| 2026-08-24 | 跨平台 CI | Actions run `32657249360` | Windows/Ubuntu success |
| 2026-08-24 | 官方 Inspector 对照 | Inspector 2.3.0 `tools/list` | modern/legacy fixture 均成功 |
| 2026-08-24 | 干净安装 | 全新临时 venv 执行 `pip install .`、`mcp-lab version` | wheel 构建成功，输出 0.1.0 |
| 2026-08-24 | 0.2 配置与批量完整测试 | `python -m pytest -q -p no:cacheprovider` | 53 passed |
| 2026-08-24 | 0.2 代码检查 | `python -m ruff check --no-cache .` | All checks passed |
| 2026-08-24 | 0.2 独立复核 | Terra high 只读审阅两轮 | 两个 P1 已关闭，无 P0/P1 |
| 2026-08-24 | 0.1 标签 CI | Actions run `32676193892` | Windows/Ubuntu success |
| 2026-08-24 | 0.2 主分支 CI | Actions run `32676190588` | Windows/Ubuntu success |

## 暂停检查点

- 当前分支：`main`，跟踪 `origin/main`。
- 最近稳定发布点：远程 `v0.1.0` 指向 `335ff5c`；0.2 阶段提交 `626c1f0` 已推送到 `origin/main`。
- 不能丢失的本地数据：无，项目只包含可重建的源码与文档。
- 临时假设：顺序执行足以覆盖本地小团队首版；只有出现可测量耗时问题时才增加显式有限并发。
- 恢复时第一步：读取本文件、`docs/PROGRESS.md` 和 ADR 0002，确认工作区与 CI 状态；选定一个真实宿主故障样本后再写 0.3 验收标准。

## 已知限制和后续

- 当前本地证据为 Windows + Python 3.12；远程 CI 已覆盖 Windows/Ubuntu Python 3.12，尚未建立多 Python 版本矩阵。
- 真实 OAuth 登录与宿主客户端自动对照不进入首个里程碑。
- 本机环境建议见 `docs/local-environment.md`：优先安装 GitHub CLI，其次可选 uv；Node 已安装，Docker 暂不需要。
