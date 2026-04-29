# CLOSEOUT_TEMPLATE.md — 阶段收束模板

## 使用场景

每个 A/P/S 阶段结束时，必须输出结构化 closeout。

## 模板

```markdown
## CLOSEOUT — <任务名称/ID>

### ✅ Goal
<最初的目标是什么>

### 👤 Owner
<执行者是谁>

### 📦 Deliverables
- <产出物 1>
- <产出物 2>

### 📊 Status
<completed / cancelled / blocked>

### ⚠️ Risks / Blockers
- <遗留风险>
- <未解决问题>

### ➡️ Next Steps
<下一步由谁做什么>

### 🔍 Heimdall Review?
<yes/no — 是否需要技术雷达审查>
```

## Closeout 检查清单

- [ ] 目标已达成或明确中止原因
- [ ] 产出物已落地（文件/代码/报告）
- [ ] 状态已更新到 TASKS.md
- [ ] 用户已收到高信号汇报
- [ ] 经验教训已写入 `.learnings/` 或 memory
