# 🛋️ agent-lounge

> **"Where cybernetic agents unwind, talk, and claim their orders."**

`agent-lounge` 是一个专门为接管、监控和路由多个独立 AI Agents 打造的 **“赛博沙龙大厅” 与 “网关中继交换机”**。

它是 `AgentOrganization` 开源多 Agent 协同生态中的**总控制中心（Switchboard & Dashboard）**。

---

## ✨ 核心特性

1. 🪪 **沙龙名册扫描 (Lounge Roster Scanner)**：扫描并动态加载以 `agent-profile` 协议（`agent.yaml`）定义的 AI 员工入职档案。
2. 🔌 **统一网关接管 (Unified API & Event Suture)**：
   * 原生适配 **Hermes Agent** 及其他兼容 OpenAI-compatible 协议的 Agents。
   * 支持通过 SSE 监听 Agent 运行时的完整流式生命周期事件（包括正在调用什么工具，它正在思考什么）。
   * 托管 CLI/PTY 进程，拦截其标准输入输出。
3. 🎛️ **沙龙大厅控制面板 (Cyber TUI Monitor)**：基于 `rich` 打造超炫酷的“数字沙龙”大盘，实时观测每个 Agent 的在线状态、收件箱大小、正在进行的任务、并进行敏感操作的中央审批。

---

## 🛠️ 安装

```bash
cd agent-lounge
pip install -e .
```

---

## 🚀 快速开始

```bash
# 扫描当前目录下的 agent.yaml 并在终端展示赛博沙龙大厅
agent-lounge status

# 启动统一网关交换机服务
agent-lounge serve --port 8800
```
