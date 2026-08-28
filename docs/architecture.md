# 架构与状态模型

受众：项目维护者、架构审阅者和准备贡献 fixture 的开发者。本页明确区分已经发布的 0.2 直接探测架构和尚未实现的 0.3 宿主差异诊断；不能把路线图描述成现有能力。

## 0.2 已实现架构

```text
Target config
   |
   v
Probe runner ----> HTTP transport
   |               stdio transport
   v
Protocol adapter (2026 discover -> 2025 initialize fallback)
   |
   v
Catalog collector (tools/resources/prompts, read-only)
   |
   v
Layered classifier ----> terminal / JSON / JUnit
   |
   v
SQLite observations ----> semantic diff
```

单目标 `check` 和 TOML 驱动的多目标 `run` 复用同一探测路径。`run` 首版按配置顺序执行，把每个结果分别写入 SQLite，再生成终端、JSON 或 JUnit 聚合；综合 exit code 取最严重的 `5 > 4 > 3 > 0`，不计算平均健康分。

Transport 和协议时代是两个独立维度；HTTP 成功不能推导协议成功，认证要求也不能推导服务宕机。

## 诊断层

| 层 | 示例状态 | 回答的问题 |
| --- | --- | --- |
| reachability | reachable, dns_error, refused, timeout | 网络或子进程能否到达 |
| protocol | modern_2026, legacy_2025, not_mcp, invalid_jsonrpc, mismatch | 对端是否正确说 MCP，以及使用哪个时代 |
| access | open, auth_required, payment_required, rate_limited | 服务是否存在但受访问条件限制 |
| contract | valid, capability_mismatch, schema_invalid, drifted | 声明与目录是否一致、契约是否改变 |
| integration | not_checked, host_only_failure, consistent_failure | 直接探测与宿主结果是否一致 |

`confidence` 独立表示证据强度：`confirmed`、`probable`、`unknown`。它不是健康分数。

首版把 HTTP 401 和 403 都归入 `auth_required`，其含义是“访问受认证或授权条件限制”：403 也可能表示身份已知但 scope/策略不足，而不一定是尚未登录。两者都会返回访问受限的 exit code 3，证据中仍保留实际 HTTP 状态。

## 核心对象

- `Target`：显示名称、transport、URL 或 command、参数和工作目录。
- 探测参数：当前包含全流程 timeout；默认不重试，也不调用业务工具。
- `ProbeRun`：时间、探针版本、结果、各阶段耗时、有限证据。
- `CatalogSnapshot`：协议时代、server identity、capabilities、规范化目录。
- `Observation`：一次阶段的原始事实，例如 HTTP 状态或 JSON-RPC error。
- `Incident`：由 observation 推导的分层诊断。

## 兼容协商

```text
try 2026 server/discover
  success -> modern_2026
  method-not-found / legacy signal -> initialize + initialized
  success -> legacy_2025
  authentication gate -> access=auth_required, protocol=unknown
  HTTP but HTML/wrong path -> protocol=not_mcp
  timeout/5xx -> keep original reachability/access evidence, confidence=unknown
```

实际实现优先使用官方 SDK 的自动协商；手写夹具只用于控制响应和验证分类，不复制完整协议栈。

## 数据与漂移

SQLite 首版只需要：

- `probe_runs`：目标、开始/结束、状态、协议、探针版本；
- `observations`：阶段、类别、证据摘要；
- `catalog_items`：run、kind、name、规范化 JSON。

语义比较忽略对象键顺序，且把 `required`、`enum`、`allOf`、`anyOf`、`oneOf` 视为顺序无关；`prefixItems` 等具有位置语义的数组保留原始顺序。比较关注新增、删除、类型、required、default、description 等变化。只有可达、协议协商成功、访问开放且契约有效的快照参与 diff；失败运行仍保留历史，但不会被解释为目录清空。同一显示名如果对应多个 transport identity，则拒绝自动交叉比较。只在保存快照时生成一次稳定 fingerprint 作为索引；不反复验证哈希，也不建立签名链。

## 退出码

| 代码 | 含义 |
| --- | --- |
| 0 | 协议与目录检查成功 |
| 2 | 使用方式或配置错误 |
| 3 | 访问受限，需要调用方决定是否接受 |
| 4 | 不可达、timeout 或服务端错误 |
| 5 | 协议/契约无效或发生不允许的漂移 |

JSON/JUnit 会保留更具体状态，exit code 只服务自动化分支。

## 0.3 计划架构：Host Differential Doctor

~~~text
Operator-selected host evidence
  config excerpt / status / log excerpt / version / topology
                    |
                    v
            Host observation
                    |
                    +------------------+
                                       v
Direct mcp-lab probe ----------> Differential classifier
          |                            |
          +--> optional Inspector -----+
               / Conformance evidence  |
                                       v
                    terminal / JSON / redacted Markdown bundle
~~~

官方 Inspector 和 Conformance 是外部 oracle，不是运行时硬依赖。首版只接收宿主操作者显式选择的证据，不扫描整台机器，也不自动读取其他应用的全部日志。

### 计划核心对象

- HostObservation：宿主名称和版本、操作系统/远程拓扑、目标身份、观察时间、阶段和有限证据；
- DirectObservation：复用现有 ProbeResult，增加与宿主观察关联所需的目标身份和时间差；
- DifferentialDiagnosis：两侧事实、差异状态、证据充分度和下一步；
- EvidenceBundle：直接结果、宿主观察、可选外部 oracle、脱敏摘要和生成版本。

这些对象尚未进入代码。字段以第一份真实案例为准，不提前建立通用宿主插件接口。

### 首批候选状态

| 状态 | 最小证据 | 含义 |
| --- | --- | --- |
| host_config_failure | 宿主在启动前明确拒绝配置，直接命令或端点本身可用 | 配置字段、transport 或宿主配置装配错误 |
| host_session_failure | 新的直接会话成功，既有宿主会话超时、挂起或 transport closed | 故障位于宿主会话或桥接生命周期 |
| host_catalog_injection_failure | 宿主日志确认目录发现成功，但 Agent 可用工具集合缺失 | 发现之后、注入 Agent 上下文之前失败 |
| consistent_failure | 两侧在相近时间指向同一不可达或协议错误 | 没有证据支持宿主特有故障 |
| insufficient_evidence | 缺少版本、时间、目标身份或其中一侧结果 | 保持未知，不猜测根因 |

### 证据关联规则

- 两侧必须对应同一 transport identity；只有 display name 相同不够；
- 必须保存观察时间和时间差，避免把 Server 状态变化误判为宿主差异；
- 认证上下文不同的结果不可直接比较；当前首个案例优先选择无认证 stdio 或本地 HTTP；
- 只保存与归因有关的有限日志片段，token、Cookie、Authorization、账号和个人路径必须在 fixture 中脱敏；
- 原始材料位于 Git 忽略的 .local-cases/；仓库只接受可自动重放的最小脱敏 fixture；
- 一个宿主状态只有同时存在真实样本和自动化测试时，才进入公开模型。

### 0.3 验收顺序

1. Codex 健康基线（已于 2026-08-28 完成）；
2. 收集一份真实的直接成功、宿主失败案例；
3. 先把案例压缩为 fixture，并写失败测试；
4. 实现一个宿主、一个输入格式、一个差异状态；
5. 运行现有 53 个回归测试，再决定是否增加第二种宿主。
