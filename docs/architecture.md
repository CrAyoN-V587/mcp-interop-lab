# 架构与状态模型

## 最小架构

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
