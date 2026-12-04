// 最小可预测 Agent 循环：不调用大模型，只演示 observation -> action -> observation -> answer。
// 运行：node examples/hello-agent/index.mjs "计算 2 + 3"

const goal = process.argv[2] || '计算 2 + 3，然后报告结果'

const tools = {
  add(a, b) {
    return { result: a + b }
  },
  multiply(a, b) {
    return { result: a * b }
  },
}

function observe(text) {
  console.log('[observation] ' + text)
  return text
}

function think(text) {
  console.log('[thought] ' + text)
}

function act(name, args) {
  const fn = tools[name]
  if (!fn) throw new Error('Unknown tool: ' + name)
  const result = fn(args.a, args.b)
  console.log('[action] ' + name + '(' + JSON.stringify(args) + ')')
  console.log('[observation] ' + JSON.stringify(result))
  return result
}

observe('目标：' + goal)

if (goal.includes('乘以')) {
  think('需要先计算加法，再做乘法')
  const first = act('add', {a: 2, b: 3})
  const second = act('multiply', {a: first.result, b: 4})
  console.log('[answer] 结果是 ' + second.result)
} else {
  think('目标只需要一次加法')
  const result = act('add', {a: 2, b: 3})
  console.log('[answer] 结果是 ' + result.result)
}
