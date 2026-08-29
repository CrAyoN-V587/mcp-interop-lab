# mcp-interop-lab Agent 规则

通用规则由工作区上级 `AGENTS.md` 提供；本文件只补充项目特有约定。

## 项目概述

- 目标：以可控故障夹具验证 MCP 部署的协议兼容性，并输出可重复、可解释的分层诊断。
- 核心入口：`mcp-lab check`、`mcp-lab diff`。
- 当前阶段：0.2.0 仓库里程碑与标签已完成，不发布 GitHub Release 或 PyPI；0.3 暂停等待真实宿主故障案例。

## 环境和命令

- 安装/准备：`python -m venv .venv`，然后 `.\.venv\Scripts\python -m pip install -e ".[dev]"`
- 运行：`.\.venv\Scripts\mcp-lab --help`
- 针对性测试：`.\.venv\Scripts\python -m pytest <test-file> -q`
- 完整测试：`.\.venv\Scripts\python -m pytest -q`
- 构建或检查：`.\.venv\Scripts\python -m ruff check .`
- 清理缓存：`.\.venv\Scripts\mcp-lab clean`
- 包构建验收：`.\.venv\Scripts\python -m build`；`.\.venv\Scripts\python -m twine check dist/*`

## 项目约定

- `src/mcp_interop_lab/`：探测、分类、存储和输出。
- `tests/fixtures/`：确定性的正常/故障 MCP 服务；夹具是验收标准，不是演示装饰。
- `docs/PROGRESS.md`：阶段成果、验证和下一步，必须随里程碑更新。
- 探测器默认只调用发现和目录方法，不调用任何业务工具。
- 诊断保留具体状态和证据，不生成掩盖原因的综合健康分数。
- 401/403 表示访问受限，不直接判为宕机；429、5xx 和 timeout 保持独立状态。
- 不创建项目级 `.codex` 目录。

## 修改边界

- 当前允许调整目录结构，但必须同步更新 `PROJECT.md` 和本文件命令。
- 首版只支持 stdio 与 Streamable HTTP；不建设 gateway、代理、RBAC、SaaS 或安全扫描。
- 不重写官方 Inspector 或 Conformance；需要时输出可复现命令或对接结果。
- 不兼容已废弃的旧 HTTP+SSE transport；兼容范围只覆盖 2025-era initialize 与 2026-era server/discover。

## Git

- 默认分支：`main`。
- 提交粒度：研究与骨架、核心探测、历史与报告、审计与文档各自形成可验证提交。
- 提交前至少运行与本次改动直接相关的测试；稳定里程碑运行完整测试。
- 提交、推送和其他远程写入必须来自当前操作者或会话的明确授权；本文件本身不授予外部写入权限。
