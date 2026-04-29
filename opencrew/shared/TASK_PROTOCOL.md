# TASK_PROTOCOL.md — 任务定义与追踪协议

## 最小任务定义

每个 A/P/S 任务必须包含：

```yaml
objective:    # 一句话说明要达成什么
definition_of_done:  # 什么状态算完成
constraints:  # 限制条件（时间、资源、技术栈等）
risks:        # 已知风险
next_action:  # 下一步具体动作
signal:       # 重要性等级 1-3（3=最高）
owner:        # 执行者
```

## Task Card 格式

在 `TASKS.md` 中以表格记录：

| id | type | objective | owner | status | next_action | signal |
|---|---|---|---|---|---|---|

状态流转：`pending → in_progress → completed / cancelled / blocked`

## Checkpoint 规则

- 超过 10 步的任务必须有 checkpoint
- 跨天的任务必须 checkpoint
- 涉及外部依赖的任务必须 checkpoint

## Closeout 规则

任务完成时输出：
1. 产出物清单
2. 最终状态（completed/cancelled/blocked）
3. 遗留风险与未解决问题
4. 下一步由谁接
5. 是否需要触发 Heimdall review
