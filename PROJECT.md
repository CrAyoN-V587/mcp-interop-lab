# MCP Interop Lab

- 状态：0.2.0 仓库里程碑与标签已推送，不发布 GitHub Release 或 PyPI；0.3 宿主差异诊断暂停等待真实案例
- 类型：P3 Agent
- 受众：项目维护者与 Coding Agent
- 开始日期：2026-08-24
- 最近更新：2026-08-29
- 时间箱：首个可用版本 1 个夜间工作段；作品集版本 2–3 周

## 30 秒上下文

一句话目标：比较同一 MCP Server 的直接探测与真实 Codex/VS Code 宿主观察，把宿主特有故障转化为分层、可复现、可脱敏的证据。

当前阶段：0.2.0 仓库里程碑已完成公开入口、30 秒 fixture 演示、包构建检查和案例 Issue 模板；提交、标签和远程 CI 均完成。按当前发布策略不创建 GitHub Release，也不上传 PyPI。0.3 暂停等待真实案例，尚未开始编码。

下一步唯一动作：观察外部使用并等待、保存一个真实的“直接探测成功、宿主失败”案例；不要为了推进路线而破坏已经工作的配置。

最近验证：0.2.0 的完整回归为 54 passed，Ruff 通过；真实 demo 通过并清理产物；wheel/sdist 构建与 `twine check` 通过；全新临时 venv 安装 wheel 后 `mcp-lab version` 输出 `0.2.0`，帮助中包含 `check`。

## 问题和价值

- 要解决的问题：同一 MCP Server 直接探测正常，但在 Codex、VS Code、WSL 或 Remote 环境中发生配置拒绝、会话挂起、transport 退化或工具未注入。
- 目标用户：主要在 Windows/WSL 使用 Agent 宿主的 MCP Server 作者和 Agent 应用开发者。
- 为什么值得做：Inspector、Conformance、MCPJam 和 Observatory 已覆盖大量通用测试能力，但真实宿主观察与独立直接探测之间仍缺少轻量、分层、可复现的证据关联。

## 学习与作品集信号

- 重点练习能力：协议兼容设计、状态建模、测试夹具、CLI/CI 工程和 Git 里程碑管理。
- 希望证明的工程能力：能把模糊的“连不上”拆成有证据的分层诊断，并以确定性测试约束行为。
- 可能的个人增量：把真实 Codex/VS Code 宿主故障转化为可重放 fixture，并证明故障位于 Server、宿主配置、会话生命周期还是工具注入层。

## 范围

包含：

- stdio 与 Streamable HTTP 探测；
- 2026 `server/discover`，失败后回退 2025 `initialize`；
- tools/resources/prompts 只读目录快照；
- reachability、protocol、access、contract、integration 五层诊断；
- JSON、JUnit、终端输出；
- SQLite 历史与语义漂移；
- 正常、认证、错误路径、限流、超时、非法 JSON-RPC、stdio 污染等夹具。

0.3 计划包含：

- 案例贡献者显式提供的一个真实宿主观察；
- 同一目标、相近时间的直接探测对照；
- 宿主配置失败、会话失败、目录注入失败和证据不足等最小差异状态；
- 可脱敏的 JSON/Markdown 证据包；
- 官方 Inspector/Conformance 的可选外部对照。

不包含：

- 自动调用业务工具；
- Gateway、透明代理、OAuth Server、RBAC、多租户或 SaaS；
- 完整安全审计、漏洞扫描或 Registry 全量扫描；
- 重做官方 Inspector/Conformance；
- 综合信任分数和复杂哈希链。
- 通用客户端模拟、LLM eval、宿主插件框架或自动扫描整机日志；
- 扩建完整契约框架、Dashboard、OAuth Debugger 或生产控制面。

## 成功标准

- [x] 一条命令能检查 HTTP 或 stdio target，并输出稳定状态、协议时代和阶段耗时。
- [x] 401/403、402、407、429、5xx、timeout、not-MCP、invalid JSON-RPC 与 process exit 有独立证据和状态。
- [x] 正常 2026/2025 夹具均能发现目录，且轨迹证明默认不调用业务工具。
- [x] 相邻有效快照能报告工具新增、删除和 schema 变化，失败运行不会制造假删除。
- [x] JSON/JUnit 输出可供自动化使用，失败状态返回明确 exit code。
- [x] Windows 本地完整测试、Windows/Ubuntu CI 通过，README 提供已实际运行的一键演示。
- [x] 0.2.0 仓库里程碑有英文公开入口、中文入口、自包含演示、包构建检查和结构化案例入口。

0.3 开工门槛：

- [x] 同一健康 fixture 的直接探测与 Codex 宿主工具发现均成功；
- [ ] 收集至少一个“直接成功、宿主失败”的真实脱敏案例；
- [ ] 案例包含宿主版本、拓扑、时间、目标身份、配置片段和恢复动作；
- [ ] 先形成失败 fixture 与验收测试，再实现第一个宿主差异状态。

## 计划

- [x] 1. 调研现有工具、官方协议变化和真实故障需求。
- [x] 2. 固定定位、分层状态模型和非目标。
- [x] 3. 实现 fixture 驱动的 HTTP/stdio 探测与分类器。
- [x] 4. 增加快照持久化、语义 diff 和机器报告。
- [x] 5. 完成审阅、测试、公开 README 和复盘。
- [x] 6. 以严格 TOML 配置运行多个已知目标，不引入后台调度。
- [x] 7. 重新评估竞品并把 0.3 收窄为 Host Differential Doctor。
- [x] 8. 完成 Codex 健康基线。
- [x] 9. 整理并推送 0.2.0 仓库里程碑、公开入口、包构建检查和案例 Issue 模板。
- [ ] 10. 收集一个真实宿主故障案例。
- [ ] 11. 实现一个宿主、一个输入格式和一个差异状态。
- [ ] 12. 审阅、回归测试并用真实案例更新公开演示。

## 技术和环境

- 操作系统：Windows 11。
- 语言与版本：维护环境使用 Python 3.12.7；项目要求 Python 3.12+。Python 3.14 尚未进入兼容矩阵。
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
- 0.2.0 仓库里程碑的英文/中文公开入口、自包含终端演示、包装元数据、CI 包构建检查和 Host mismatch Issue 模板。
- 2026-08-27 重新审阅 Inspector、Conformance、MCPJam、Observatory、契约与 Gateway 项目；
- 接受 ADR 0003，停止扩展通用诊断功能，改为真实宿主差异诊断；
- 新增宿主证据采集指南和被 Git 忽略的 `.local-cases/`。
- 完成 Codex 健康基线：直接探测、宿主加载、工具发现和无副作用调用均成功。

当前阻塞：

- 0.3 仍缺少一个真实宿主特有故障案例；这不会影响 0.2 的使用。

下一步：

- 保持健康 fixture 配置不变；先观察外部使用；真实故障发生时，在重启或修复前按证据指南保存两侧观察。

未提交修改：

- 本次发布策略说明待提交；0.2.0 功能、公开入口、打包元数据、CI 和 Issue 模板已经推送，未修改业务探测逻辑。

## 关键决策

| 决策 | 原因 | 日期 |
| --- | --- | --- |
| 使用 `mcp-interop-lab` 而非 `MCP Observatory Lite` | 避免与现有同名项目和通用观测平台混淆，突出兼容性实验室 | 2026-08-24 |
| fixture 驱动、CLI 优先 | 先建立可重复的工程证据，不把首版变成前端项目 | 2026-08-24 |
| 2026 优先、2025 回退 | 当前规范已取消握手和 session，但真实部署仍存在旧时代服务 | 2026-08-24 |
| 官方 SDK 负责协议，项目负责归因与历史 | 避免重写协议栈，把个人增量放在诊断模型 | 2026-08-24 |
| 0.3 收窄为真实宿主差异诊断 | 通用 Inspector、漂移、契约和 Observatory 已高度重合；真实宿主与直接探测的分层对照仍有空间 | 2026-08-27 |

## 验证证据

| 日期 | 验证内容 | 命令或步骤 | 结果 |
| --- | --- | --- | --- |
| 2026-08-24 | 维护者工具链 | `python --version`、`git --version` | Python 3.12.7、Git 2.55.0 |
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
| 2026-08-27 | 竞品与需求重评 | 官方仓库 README、公开 Issue 与本项目边界对照 | 通用定位重合高；接受 ADR 0003 |
| 2026-08-27 | 证据指南直接探测 smoke | 按指南探测 healthy stdio fixture | exit 0；modern_2026；目录各 1 |
| 2026-08-28 | Codex 健康基线 | 主机配置、进程、任务工具目录和 `echo` 调用 | 配置启用；工具发现成功；调用返回预期文本 |
| 2026-08-29 | 0.2.0 仓库里程碑验收 | 版本一致性测试、完整 pytest、Ruff、真实 demo、构建、twine check、干净 wheel 安装、远程 CI | 1 passed；54 passed；Ruff 通过；demo exit 0；wheel/sdist 通过；临时安装输出 0.2.0；三项 CI success |

## 暂停检查点

- 当前分支：`main`，跟踪 `origin/main`。
- 最近稳定仓库点：远程标签 `v0.2.0` 指向 `d86d7ab`；最新策略文档以随后推送的 `origin/main` 为恢复入口。
- 不能丢失的本地数据：`.local-cases/` 中的原始案例证据被 Git 忽略；公开源码和文档可从远程恢复。
- 临时假设：顺序执行足以覆盖本地小团队首版；只有出现可测量耗时问题时才增加显式有限并发。
- 恢复时第一步：读取本文件、`docs/host-evidence-guide.md` 和 ADR 0003；确认 `.local-cases/baseline-codex/` 仍保留私有基线记录。

## 已知限制和后续

- 当前本地证据为 Windows + Python 3.12；远程 CI 已覆盖 Windows/Ubuntu Python 3.12，尚未建立多 Python 版本矩阵。
- 0.3 尚无真实宿主案例，不能把计划状态写成已实现能力。
- 当前仓库的外部采用需求尚未验证；0.2.0 只改善首屏演示、安装可见性和案例收集入口，不把展示材料当作真实宿主证据。
- 真实 OAuth 登录与多宿主自动对照不进入首个里程碑。
- 开发依赖与按需工具见 `docs/local-environment.md`；运行项目不要求 GitHub CLI、Node.js 或 Docker。
