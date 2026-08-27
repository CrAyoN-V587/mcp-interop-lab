# 宿主差异证据采集指南

本指南是 0.3 开始编码前的输入要求。目标不是收集大量日志，而是保存足以回答下面问题的最小证据：

> 同一 MCP Server 在直接探测和 Codex/VS Code 宿主中，究竟在哪一层开始出现不同结果？

## 你现在需要完成的第一件事

先建立一个 **Codex 健康基线**。MyAttempt 当前不能创建项目级 `.codex`，因此只使用 Codex 用户级配置或桌面端设置页。

1. 确认项目环境仍可用：

   ```powershell
   cd D:\MyAttempt\projects\mcp-interop-lab
   .\.venv\Scripts\python --version
   .\.venv\Scripts\mcp-lab version
   ```

2. 创建本地私有证据目录。它已被 Git 忽略，不会进入普通提交：

   ```powershell
   New-Item -ItemType Directory -Force .local-cases\baseline-codex
   ```

3. 对健康 fixture 运行直接探测：

   ```powershell
   .\.venv\Scripts\mcp-lab check `
     .\.venv\Scripts\python.exe `
     --transport stdio `
     --arg tests\fixtures\healthy_stdio_server.py `
     --name interop-lab-fixture `
     --format json `
     --output .local-cases\baseline-codex\direct.json
   ```

   预期：exit code 为 `0`，并发现 `echo` 工具以及 fixture 提供的 resource/prompt。

4. 按[官方 Codex MCP 文档](https://developers.openai.com/codex/mcp/)在桌面端打开“设置 → MCP servers → Add server”，添加一个用户级 **STDIO** Server：

   - 名称：`interop-lab-fixture`
   - command：`D:\MyAttempt\projects\mcp-interop-lab\.venv\Scripts\python.exe`
   - args：`D:\MyAttempt\projects\mcp-interop-lab\tests\fixtures\healthy_stdio_server.py`

   保存后按界面提示重启。不要为此创建 `D:\MyAttempt\.codex` 或项目内 `.codex`。

5. 在 Codex 中使用 `/mcp` 查看状态，只确认以下事实：

   - Server 是否显示为已连接；
   - 是否能看到 `echo`；
   - 首次连接大约用了多久；
   - 如果失败，复制完整错误文字并记录发生时间。

   健康基线不需要调用 `echo`。确认目录可见已经足够。

6. 将截图或复制的文字放入 `.local-cases\baseline-codex\`，并新建一个 `notes.md`，写明 Codex Desktop/CLI 版本、Windows 版本以及结果。完成后告诉 Agent“Codex 基线已完成”，并附上结果路径。

不想使用设置页时，也可以先运行 `codex mcp --help`，再按官方文档使用 `codex mcp add` 和 `codex mcp list`；不要根据旧教程猜测配置字段。

## 遇到真实故障时怎么做

当某个 MCP Server 在 Codex 或 VS Code 中失败时，先不要立即重启或重装。按以下顺序保存证据：

1. 记录本地时间、宿主名称和版本、Windows/WSL/Remote SSH 拓扑；
2. 保存宿主显示的完整错误、连接状态和相关日志片段；
3. 只复制该 Server 的配置，token、Cookie、Authorization、账号和个人目录值替换为 `<redacted>`；环境变量只保留变量名；
4. 在同一台机器、尽量相同的环境中立即运行 `mcp-lab check`；
5. 记录直接探测是成功、访问受限、不可达还是协议失败，以及两次观察相隔多久；
6. 保存采取恢复动作前后的结果，例如重启宿主、重建会话或修正 PATH；
7. 把材料放在 `.local-cases\case-YYYYMMDD-short-name\`，不要直接提交原始日志。

建议的 `notes.md` 内容：

```markdown
# Case 标题

- 发生时间：
- 宿主与版本：
- 操作系统与拓扑：Windows / WSL / Remote SSH / local
- MCP transport：stdio / Streamable HTTP
- 目标名称：
- 宿主现象：
- 直接探测结果：
- 时间差：
- 恢复动作及结果：
- 已脱敏的配置片段：
- 证据文件清单：
```

## 第一份案例的选择限制

当前 `mcp-lab` 不向远程 Server 提供凭据。因此第一份案例优先选择：

- 本地 stdio Server；或
- 不需要认证的本地 HTTP Server。

不要把“直接探测得到 401，而宿主带凭据后成功”当成宿主差异故障。两次观察的访问上下文不同，无法形成有效对照。

## 什么时候把证据加入仓库

原始材料始终保留在 `.local-cases/`。只有同时满足以下条件，才由 Agent 制作公开 fixture：

- 已删除 token、账号、个人绝对路径和无关会话内容；
- 保留问题所需的最小事件顺序；
- 能由自动化测试重放；
- 用户再次确认该脱敏版本可以公开。

完成健康基线后，不需要自行设计 JSON schema 或编写解析器；把结果交给 Agent，由真实证据决定 0.3 的最小数据模型。

