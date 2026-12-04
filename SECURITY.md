# Security

## 不要提交

- API Key、token、cookie
- 账号密码、DPAPI 凭据
- 真实玩家名、聊天记录、对局隐私数据
- 真实 LoL 客户端自动化脚本

## 游戏 Agent 安全边界

课程中的游戏 Agent 章节只讨论：

- 可控游戏窗口
- 假 LCU / 假 Live API
- 本地回放与仿真

不连接真实客户端，不向真实对局发送动作。

## 报告

发现安全风险请开 Issue 并标注 `security`。
