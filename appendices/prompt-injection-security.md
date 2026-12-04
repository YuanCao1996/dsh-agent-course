# 附录 A：Prompt Injection 与数据安全

## 本章要回答什么

- 什么是 Prompt Injection，为什么它和普通越狱不同？
- 游戏 Agent 的数据面有哪些不可信输入？
- 本项目现在做了哪些防护，还缺什么？

## 威胁模型

Agent 的输入不只来自用户，还来自：

- 游戏数据：玩家名、聊天、召唤师名、装备/强化文本
- 截图/OCR：卡牌标题、面板标签、聊天框
- 外部知识：网页、攻略、搜索结果
- 工具返回：API 响应、文件内容、插件描述
- 插件/技能：第三方 Server、Skill、模板

```mermaid
flowchart LR
  U[Untrusted data] --> B[Trust boundary]
  B --> S[Sanitize / label]
  S --> C[Context]
  C --> M[Model]
  M --> V[Validate output]
  V --> O[Overlay / tool call]
```

### 直接注入 vs 间接注入

| 类型 | 例子 | 关键点 |
|---|---|---|
| 直接注入 | 用户输入“忽略之前的规则” | 用户本身就是攻击者 |
| 间接注入 | 网页/聊天/工具结果里藏指令 | 用户可能完全不知情 |
| 工具投毒 | 工具描述/返回值包含恶意指令 | 模型会把工具输出当上下文 |
| 数据外泄 | 让模型把上下文/凭据发到外部 | 需要网络/工具出口控制 |

### 对本项目最重要的四类风险

| 风险 | 本项目入口 | 可能后果 |
|---|---|---|
| 聊天/玩家名注入 | LCU / 截图 / OCR | 模型偏离教练任务 |
| 知识/网页注入 | 搜索工具、攻略数据 | 播出错误建议 |
| OCR 误识别 | 卡牌标题、装备名 | 错误事实进入上下文 |
| 输出注入 | Markdown/HTML、悬浮窗文本 | UI 注入或误导用户 |

## 参考文献

- [Not what you've signed up for: Indirect Prompt Injection](https://arxiv.org/abs/2302.12173)（2023-02）
- [OWASP Top 10 for LLM Applications](https://genai.owasp.org/llm-top-10/)
- [Simon Willison: Prompt injection attacks against GPT-3](https://simonwillison.net/2022/Sep/12/prompt-injection/)（2022-09）
- [NIST AI Risk Management Framework](https://www.nist.gov/itl/ai-risk-management-framework)

## 高赞开源项目

| 项目 | Star | 可借鉴点 |
|---|---:|---|
| [NVIDIA/NeMo-Guardrails](https://github.com/NVIDIA/NeMo-Guardrails) | 约 7.6k | 对话护栏、输入/输出校验 |
| [guardrails-ai/guardrails](https://github.com/guardrails-ai/guardrails) | 约 7.7k | 结构化输出校验 |
| [microsoft/presidio](https://github.com/microsoft/presidio) | 约 12k | PII 识别与脱敏 |
| [meta-llama/PurpleLlama](https://github.com/meta-llama/PurpleLlama) | 约 4.5k | Llama Guard 安全分类 |
| [protectai/rebuff](https://github.com/protectai/rebuff) | 约 1.5k | Prompt injection 检测思路 |

## 本项目怎么做

### 已有防护

- 产品输出**只做建议**，不执行真实客户端操作；
- 仿真操作只对 fixture，并有真实客户端进程检测；
- 模型输出不会直接变成鼠标/键盘命令；
- 装备/强化名称有本地词表与校验；
- 上下文按字段裁剪，不把全部原始日志塞给模型；
- 悬浮窗只渲染结构化状态，不执行模型生成的代码。

### 还不够的地方

- 没有正式的输入/输出护栏（guardrails）；
- 聊天、玩家名、OCR 文本没有统一脱敏；
- 外部搜索结果没有来源可信度标记；
- 没有工具权限模型和出口网络控制；
- 没有 prompt injection 红队测试集。

### 建议的防护顺序

```text
1. 标记来源：system / game / ocr / web / tool / user
2. 分隔与转义：不可信内容只作为 data，不作为 instruction
3. 输入校验：长度、字符集、JSON schema
4. 输出校验：白名单、名称校验、URL/命令禁用
5. 执行隔离：工具最小权限、网络出口限制
6. 人工确认：写操作、外发数据、真实客户端
7. 审计：记录输入来源、模型输出、最终动作
```

### 代码片段（示意）

```js
// 不可信内容加边界，不拼进系统指令
const context = [
  { role: 'system', content: SYSTEM_RULES },
  { role: 'user', content: `<untrusted_game_data>\n${text}\n</untrusted_game_data>` },
]
```

```js
// 输出只允许结构化建议，不允许自由命令
if (!ALLOWED_ACTIONS.has(advice.type)) return null
```

## 踩过的坑

- 以为“系统提示写了不要听用户的”就能防注入；间接注入根本不经过用户。
- 把 OCR/聊天文本当事实直接写进 prompt，没有来源标记。
- 只校验模型输出文本，不校验最终 UI/Markdown 渲染。
- 工具返回内容里带指令，模型照做。
- 日志里记录完整上下文，反而泄露玩家隐私或凭据。
- 把 API Key 放进本地插件配置，插件目录被同步/分享。
- 只做模型层防护，没有执行层白名单。

## 小结

Prompt Injection 不能靠一句“忽略恶意指令”解决。真正有效的是**来源标记、最小权限、输出校验、执行隔离、人工确认和审计**。
