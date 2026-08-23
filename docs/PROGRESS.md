# 持续进度

本文件记录可验收阶段，不记录逐命令流水账。最新阶段始终放在最上方。

## 2026-08-24 01:15 — 阶段 1：研究与工程边界

状态：已完成，等待提交。

完成：

- 项目命名为 `mcp-interop-lab`；
- 对比官方 Inspector、Conformance、endpoint census 和同类项目；
- 确认 2026 `server/discover` 与 2025 `initialize` 的迁移需求；
- 固定五层诊断模型、核心对象、退出码与非目标；
- 建立 README、PROJECT、架构、研究和决策文档；
- 检查本机 Python、Git 和提交身份。

验证：

- Python 3.12.7、Git 2.55.0 可用；
- Git 身份使用 `CrAyoN-V587` 与 GitHub noreply 邮箱；
- 项目未创建 `.codex` 目录；
- 未加入密钥、缓存、生成物或个人绝对路径（工作区规则引用除外）。

当前风险：

- 官方 Python SDK v2 的实际可安装版本与 API 需要在独立虚拟环境中确认；
- 本机没有 GitHub CLI，远程仓库将通过已登录页面创建。

下一步唯一动作：实现最小 HTTP/stdio 故障夹具和分层分类测试。

