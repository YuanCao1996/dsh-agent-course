# 00 环境与学习地图

## 本章目标

- 知道这门课怎么学
- 装好 Git 和 Node.js
- 克隆仓库并跑通第一个示例

## 前置要求

- 一台 Windows / macOS / Linux 电脑
- 能使用终端
- 不需要 AI API Key

## 学习地图

- 想先体验：路径 A
- 想学 Agent 开发：路径 B
- 想写 DSH 插件：路径 C
- 想研究游戏 Agent：路径 D

详见 [learning-paths.md](../../learning-paths.md)。

## 环境准备

### 1. 安装 Git

- Windows：安装 Git for Windows
- macOS：`xcode-select --install`
- Ubuntu：`sudo apt install git`

### 2. 安装 Node.js

需要 Node.js 22+。

```bash
node --version
```

### 3. 克隆课程

```bash
git clone https://github.com/YuanCao1996/dsh-agent-course.git
cd dsh-agent-course
```

### 4. 跑通第一个示例

```bash
node examples/hello-agent/index.mjs
```

你应该看到：

```text
[observation] 目标：计算 2 + 3，然后报告结果
[thought] 目标只需要一次加法
[action] add({"a":2,"b":3})
[observation] {"result":5}
[answer] 结果是 5
```

## 练习

把目标改成「计算 10 + 7」，再运行一次。

## 自测

- [ ] 我能跑通示例
- [ ] 我知道这门课有哪几条学习路径
- [ ] 我知道游戏 Agent 只使用 fixture + 假 API

## 下一步

[01 Agent 是什么](../01-what-is-agent/README.md)
