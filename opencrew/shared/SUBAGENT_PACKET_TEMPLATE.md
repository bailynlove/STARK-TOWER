# SUBAGENT_PACKET_TEMPLATE.md — 子代理委派模板

## 使用场景

当任务需要 spawn 子代理（delegate_task / subagent）时，使用此模板。

## 模板

```markdown
## SUBAGENT PACKET

### Context
<背景信息：项目结构、相关文件路径、已尝试的方案、错误信息>

### Goal
<明确的、自包含的目标。子代理不知道你的对话历史，必须一次性说清。>

### Constraints
- <技术约束>
- <输出格式要求>
- <禁止事项>

### Deliverables
- <期望产出的具体文件或结果>
- <产出物存放路径>

### Verification
<如何验证任务完成：运行什么命令、检查什么输出>
```

## 注意事项

- 子代理没有当前会话的上下文，所有信息必须通过 context 传入
- 子代理不能使用 clarify、delegate_task 等工具
- 编码类任务优先使用 delegate_task 委派给 ACP 专家
- 子代理完成后结果回传给你，由你决定是否向用户汇报
