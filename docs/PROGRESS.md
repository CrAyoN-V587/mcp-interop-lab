# 持续进度

受众：项目维护者与 Coding Agent。本文件记录可验收阶段，不记录逐命令流水账；最新阶段始终放在最上方。

## 2026-08-29 — 阶段 9：0.2.0 仓库里程碑与公开展示冲刺

状态：仓库提交、`v0.2.0` 标签与远程 CI 已完成；按当前策略不发布 GitHub Release 或 PyPI 包。0.3 Host Differential Doctor 暂停等待真实、脱敏的直接成功/宿主失败案例。

完成：

- README 改为英文公开主入口，首屏说明价值、展示自包含 modern/legacy fixture 演示，并提供中文入口；
- 新增 `docs/assets/terminal-demo.svg`，不依赖外部截图或服务即可理解运行结果；
- 新增 `README.zh-CN.md` 和结构化 `.github/ISSUE_TEMPLATE/host-mismatch.yml`，Issue 表单包含隐私确认；
- 将 `pyproject.toml` 与包内 `__version__` 统一为 `0.2.0`，补充关键词、分类器和项目 URL；
- 新增版本一致性测试，并在 CI 保留 Windows/Ubuntu 测试矩阵的基础上增加打包、元数据、干净 wheel 安装和 CLI 版本 job；
- 同步公开文档的仓库里程碑状态，不把 0.3 计划写成已实现能力。

验证：

- 版本一致性测试：`1 passed`；完整 pytest：`54 passed in 20.03s`；Ruff：`All checks passed`；
- `scripts/demo.ps1` 实际运行：modern/legacy 均健康，第二次目录 diff 为空，exit code 0，随后清理生成物；
- 构建：生成 `mcp_interop_lab-0.2.0.tar.gz` 与 `mcp_interop_lab-0.2.0-py3-none-any.whl`；`twine check` 均通过；
- 全新临时 venv 安装 wheel：`mcp-lab version` 输出 `0.2.0`，帮助中包含 `check`，临时目录已清理；
- 本阶段没有修改探测业务逻辑；公开展示提交 `372734c`、版本准备提交 `d86d7ab` 和标签 `v0.2.0` 已推送；
- GitHub Actions run `33244337938` 的 Windows、Ubuntu 和 package 三项均为 success；
- 根据维护者当前决定，不创建 GitHub Release，不上传 PyPI；仓库源码和标签是公开分发入口。

下一步唯一动作：观察仓库使用，等待真实宿主差异案例，不为涨功能而人为破坏健康配置。

## 2026-08-28 — 阶段 8：Codex 健康基线与公开文档受众治理

状态：健康基线已通过；0.3 等待一个真实宿主故障案例，业务代码尚未开始。

完成：

- 直接探测 healthy stdio fixture：reachable、modern_2026、open、valid、confirmed，tools/resources/prompts 各 1；
- 在 Codex 主机上下文确认 `interop-lab-fixture` 配置启用并启动对应进程；
- 当前 Codex 任务发现 `mcp__interop_lab_fixture__echo`，无副作用调用返回预期文本；
- 确认 Agent 隔离终端看不到用户级 MCP 配置是执行上下文可见性差异，不是本次宿主失败；
- 将公开说明按访客、工具操作者、案例贡献者、维护者和 Coding Agent 区分受众；
- 移除 README 中维护者机器的安装状态，并把证据指南改为可移植流程。

验证：

- 私有原始证据保存在 `.local-cases/baseline-codex/`，继续由 Git 忽略；
- 公开文档只保留归约后的基线结论，不公开个人绝对路径或会话材料；
- 本阶段不修改业务代码，不重复运行未变化的 53 个测试。

下一步唯一动作：真实 MCP 宿主故障发生时，在重启或修复前保存宿主观察和相近时间的直接探测；不要人为破坏健康配置。

## 2026-08-27 — 阶段 7：竞品重评与 0.3 路线收窄

状态：研究与设计文档已完成；当时 0.3 代码尚未开始，健康基线仍待维护者完成。

完成：

- 重新检查官方 Inspector、Conformance、MCPJam、KryptosAI/OperatorSheets Observatory、mcp-contracts、stdio guard、通用 CLI 与 Gateway；
- 确认官方 Inspector v2 已覆盖 CLI/CI、真实 fixture、现代/旧协议、错误分类和 schema portability，通用诊断不再是清晰差异点；
- 确认 MCPJam、KryptosAI Observatory 和 mcp-contracts 已分别覆盖跨客户端评测、漂移/历史/CI 和专业契约 diff；
- 公开 Issue 仍证明“直接探测正常、真实宿主失败”存在，包括 Codex 会话挂起、VS Code Remote 工具未注入和宿主配置装配错误；
- 接受 ADR 0003，将 0.3 收窄为 MCP Host Differential Doctor；
- 新增宿主证据采集指南，规定先完成 Codex 健康基线，再收集一个真实故障；
- 新增被 Git 忽略的 `.local-cases/`，原始日志、截图和配置不会进入普通提交；
- 明确 0.3 不做 Dashboard、OAuth Debugger、安全评分、Registry 扫描、通用客户端模拟和宿主插件框架。

验证：

- 逐项检查 README、PROJECT、research、architecture、ADR 和证据指南是否区分“0.2 已实现”和“0.3 计划”；
- Codex 配置步骤依据[官方 Codex MCP 文档](https://developers.openai.com/codex/mcp/)；
- 实际运行指南中的直接探测命令：exit 0，modern_2026，tools/resources/prompts 各 1；随后清除 Agent 生成的临时 smoke case；
- 本阶段没有业务代码变化，不重复运行未变化的 53 个测试。

下一步唯一动作：已由阶段 8 完成。

## 2026-08-24 02:40 — 阶段 6：0.2 多目标配置回归

状态：已完成、独立审阅、提交并推送（`626c1f0`）；双平台 CI 通过。

完成：

- 采用 `version = 1` 的严格 TOML schema，未知字段、重复名称、非法 timeout 均拒绝；
- 支持 HTTP/stdio target，禁止 HTTP 配置 args/cwd；
- 相对 cwd 以配置目录解析；显式 `@python` 跨平台解析为当前解释器；
- 新增 `mcp-lab run`，按声明顺序探测并可分别持久化到 SQLite；
- 新增批量终端、JSON、JUnit 输出和 `5 > 4 > 3 > 0` 综合退出码；
- 真实 modern+legacy 双目标配置通过，SQLite 保存 2 行，legacy 轨迹仅含协商与目录 list；
- 首次公开示例失败暴露系统 Python 与 venv Python 混用，改用不歧义的 `@python` 后实际运行成功。
- Terra high 首轮发现 transport/address 与 artifact 接管两个 P1，修复后复核确认均关闭，无新 P0/P1；
- 新增混合批次 E2E：健康、401、404、缺失进程全部继续执行，SQLite 保存 4 行，JUnit 为 2 failures/1 skipped；
- 既有非空且未标记的 `artifacts` 不会被接管，写入报告后 `clean` 仍拒绝删除并保留原文件。

验证：

- 多目标与清理边界针对性测试：`12 passed`；
- 完整测试：`53 passed in 21.49s`；
- Ruff：`All checks passed`；
- `mcp-lab run --config mcp-lab.example.toml`：2 healthy、0 gated、0 failed，协议为 modern_2026 与 legacy_2025；
- 生成的 SQLite/JSON 由所有权标记保护，并通过 `clean` 清除。
- 远程：[Actions run 32676190588](https://github.com/CrAyoN-V587/mcp-interop-lab/actions/runs/32676190588) 的 Windows/Ubuntu job 均为 success。

下一步唯一动作：下次会话选择一个真实宿主故障样本，先定义最小对照证据，再决定 0.3 实现范围。

## 2026-08-24 02:27 — 阶段 5：0.1 演示、外部对照与发布收尾

状态：已完成并发布 `v0.1.0`；标签和交接提交已推送，双平台 CI 通过。

完成：

- Terra high 再次只读复审阶段 4：无 P0/P1，提出的轨迹与慢 runner 两项 P2 已修复；
- legacy 测试现在断言完整消息集合只能包含协商与 tools/resources/prompts list；
- stdio timeout 启动窗口从 0.5 秒调至 2 秒，并区分 fixture 未启动和子进程未回收；
- 官方 Inspector 2.3.0 对现代和 legacy fixture 的 `tools/list` 均成功；
- 找到 Inspector 首次启动失败的根因：Codex 终端 PATH 没有 Node，而非项目协议错误；
- GitHub Actions run `32657249360` 的 Windows 与 Ubuntu job 均成功；
- 增加一键 `scripts/demo.ps1`、CHANGELOG、复盘和开发环境说明；
- README 演示实际运行成功，生成物由带所有权标记的 `clean` 清除；
- 在全新临时 venv 中从项目构建并安装 wheel，`mcp-lab version` 输出 `0.1.0`。

验证：

- 本地：`44 passed in 14.09s`，Ruff `All checks passed`；
- 远程：[Actions run 32657249360](https://github.com/CrAyoN-V587/mcp-interop-lab/actions/runs/32657249360) Windows/Ubuntu 均为 success；
- 标签推送验证：[Actions run 32676193892](https://github.com/CrAyoN-V587/mcp-interop-lab/actions/runs/32676193892) Windows/Ubuntu 均为 success；
- Inspector：现代目录含 `echo`，legacy 目录含 `legacy_echo`；两者均未调用工具；
- 干净安装：成功构建 `mcp_interop_lab-0.1.0-py3-none-any.whl` 并运行入口命令。

下一步唯一动作：已由阶段 6 完成，不再扩展 0.1。

## 2026-08-24 02:10 — 阶段 4：legacy 回退、完整访问状态与跨平台 CI

状态：已完成并提交推送（`25f5372`）。

完成：

- 新增纯标准库 legacy-only stdio fixture，避免未来 SDK server 默认行为掩盖兼容性；
- 证明 auto 模式先发 `server/discover`，收到 method-not-found 后回退 `initialize` 并协商 `2025-11-25`；
- legacy fixture 的 tools/resources/prompts 均可列出，轨迹中不存在 `tools/call`；
- 新增真实 HTTP 402、403、407 route，分别归因为 payment、auth 和 proxy-auth；
- 新增整体 timeout 后 stdio 子进程回收测试，并在维护者 Windows 环境通过；
- 新增 GitHub Actions，在 Windows 与 Ubuntu 的 Python 3.12 上运行完整测试和 Ruff。

验证：

- `python -m pytest -q -p no:cacheprovider`：`44 passed in 12.79s`；
- `python -m ruff check --no-cache .`：`All checks passed`；
- legacy 消息序列：`server/discover`、`initialize`、`notifications/initialized`；
- Windows timeout fixture 的 PID 在探测返回后已不存在。

下一步唯一动作：推送本阶段并确认 GitHub Actions 的 Windows/Ubuntu 两项运行结果。

## 2026-08-24 02:05 — 阶段 3：HTTP 故障归因、历史与语义 diff

状态：已完成并提交推送（`d8c3391`）。

完成：

- 建立真实 Streamable HTTP fixture，覆盖健康、401、404、429、503、HTML、非法 JSON-RPC 和响应头后超时；
- 通过响应 hook 保留实际 HTTP 状态和 content type，同时让成功 2xx 响应后的真实协议异常优先参与分类；
- 实现 SQLite 运行历史、observation 与 tools/resources/prompts 目录快照；
- 实现目录新增、删除和语义变化 diff，保留 `prefixItems` 的位置语义；
- 实现 JSON diff 和 JUnit 探测报告；
- 失败探测不参与目录 diff；同名不同端点不会交叉比较；
- `clean` 只删除带项目所有权标记的产物目录，拒绝未标记目录；
- 完成 Terra high 只读审阅并修复全部 P1 问题。

验证：

- `python -m pytest -q -p no:cacheprovider`：`39 passed in 8.38s`；
- `python -m ruff check --no-cache .`：`All checks passed`；
- 真实 CLI 测试同时生成 JUnit、SQLite 和产物所有权标记；
- 回归测试证明失败运行不会产生“全部删除”的假 diff，且同名不同端点会被拒绝。

审阅后保留的 P2 增强项：

- 增加真实 2025 legacy-only fixture；
- 增加 402、403、407 的真实 HTTP route；
- 增加 Windows 超时子进程回收断言；
- 增加 Windows/Linux GitHub Actions。

下一步唯一动作：实现 legacy-only stdio fixture，证明 SDK auto 模式从 2026 discover 回退到 2025 initialize。

## 2026-08-24 01:37 — 阶段 2：可运行 CLI 与真实 stdio 探测

状态：已完成并提交推送（`57c8ef1`）。

完成：

- 建立 `src` Python 包、`pyproject.toml` 和 `mcp-lab` 命令；
- 使用官方 MCP Python SDK 2.0.0 的 `Client(..., mode="auto")`；
- 支持 HTTP URL 与 stdio command，两者共用自动协议协商；
- 只读分页收集 tools、resources 和 prompts，不调用业务工具；
- 实现 reachability、protocol、access、contract、integration 与 confidence 分层模型；
- 实现 401/403、402、407、429、5xx、404/415、timeout、DNS、TLS、进程退出等分类；
- 输出终端表格或 JSON，并提供适合自动化的 exit code；
- 错误摘要对 Authorization/Bearer 值做最小脱敏；
- 提供 `clean` 命令清理本项目生成的 `artifacts`。

验证：

- `.\.venv\Scripts\python -m pytest -q -p no:cacheprovider`：`15 passed in 1.93s`；
- `.\.venv\Scripts\python -m ruff check --no-cache .`：`All checks passed`；
- 真实 stdio fixture：协商 `2026-07-28`，tools/resources/prompts 各发现 1 项，exit code 0；
- 不可达 HTTP 目标：在限定时间内归类为 `timeout`，PowerShell `$LASTEXITCODE` 为 4；
- `mcp-lab version` 和 `mcp-lab --help` 实际可运行。

遇到并解决：

- 首次依赖安装在 Windows 文件占用时只完成部分包；停止占用进程后重复同一幂等安装，并用实际 `import mcp` 验收为 2.0.0；
- 沙箱不能创建 `.ruff_cache`，因此检查显式使用 `--no-cache`，没有为此修改项目逻辑；
- 首轮 stdio 断言错误地把资源 URI 当作资源 name；查看真实 SDK 结果后修正验收，而不是修改正确输出。

下一步唯一动作：实现本地 HTTP 故障夹具，验证真实 HTTP 状态和响应形态的分类。

## 2026-08-24 01:15 — 阶段 1：研究与工程边界

状态：已完成并提交推送（`f8590df`）。

完成：

- 项目命名为 `mcp-interop-lab`；
- 对比官方 Inspector、Conformance、endpoint census 和同类项目；
- 确认 2026 `server/discover` 与 2025 `initialize` 的迁移需求；
- 固定五层诊断模型、核心对象、退出码与非目标；
- 建立 README、PROJECT、架构、研究和决策文档；
- 检查维护者环境的 Python、Git 和提交身份。

验证：

- Python 3.12.7、Git 2.55.0 可用；
- Git 身份使用 `CrAyoN-V587` 与 GitHub noreply 邮箱；
- 项目未创建 `.codex` 目录；
- 未加入密钥、缓存、生成物或个人绝对路径（工作区规则引用除外）。

当前风险：

- 官方 Python SDK v2 的实际可安装版本与 API 需要在独立虚拟环境中确认；
- 当时维护者环境没有 GitHub CLI，远程仓库通过已登录页面创建。

下一步唯一动作：实现最小 HTTP/stdio 故障夹具和分层分类测试。
