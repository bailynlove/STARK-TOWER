# A2A_PROTOCOL.md — Agent-to-Agent 通信协议 V2

## 三态通信（V2 带 ack_id）

```
request → confirmed → final → 静默
```

### 强制模板

```
[request]    @agent [state=request] [ack_id=<topic>-v<version>-<YYYYMMDDHHmm>] <期望动作> by <截止时间>
[confirmed]  @requester [state=confirmed] [ack_id=<相同id>] 版本=v<version> 关键结论: <摘要>
[final]      @相关方 [state=final] [ack_id=<相同id>] <结论>
```

### ack_id 规则
- 格式：`<topic>-v<version>-<YYYYMMDDHHmm>`
- 例：`weekly-strategy-v3-202604201825`
- 同一 ack_id 追踪一次完整通信链路
- final 后该 ack_id 生命周期结束

### DRI 原则
**一个问题只有一个 Directly Responsible Individual 出最终结论。**
非 DRI 只能补充，不能覆盖。Jarvis 组织和归档，不替代专业 Agent 出专业意见。

### 超时升级
| 阶段 | 超时时间 | 动作 |
|------|---------|------|
| request → confirmed | 5 分钟 | 催办 1 次 |
| request → confirmed | 10 分钟 | 升级 Jarvis 仲裁 |
| confirmed → final | 30 分钟 | 主动推送结果 |

### 静默规则
- final 后 3 分钟无新消息，自动进入静默
- **静默期间禁止**：收到、感谢、OK、好的、👍
- 必须补充时 → **edit 既有 final 消息**，不发新消息
- 静默后只有 Jarvis 或 request 发起方可 request 新 ack_id

## V1 线程协议（2026-04-20 起）

- 同一线程只允许一个 ack_id，新一轮必须新开 thread
- final 后**禁止续话**；必须补充时优先 edit 既有消息
- sessions_send 超时 ≠ 失败 → 同一 ack_id **不得重试**
- 同一内容最多重试 1 次；第二次超时 → shared-context/ 文件投递

## 任务包（Packet）格式

```markdown
## TASK PACKET
- **From**: <发起方>
- **To**: <接收方>
- **Type**: Q / A / P / S
- **ack_id**: <唯一追踪ID>
- **DRI**: <最终负责人>
- **Objective**: <一句话目标>
- **DoD**: <完成标准>
- **Inputs**: <输入信息/文件路径>
- **Constraints**: <限制条件>
- **Expected Output**: <期望输出格式>
- **Return Path**: <结果回传给谁>
- **Deadline**: <时间要求（如有）>
```

## A2A 权限

- 仅 Jarvis / FRIDAY / Heimdall 可主动发起 A2A
- maxPingPongTurns = 4（超过需 Jarvis 仲裁）
- 分析型 agent 不直接调用编码 agent，需经 Jarvis 路由

## 三种通信机制

| 机制 | 用途 | 例子 |
|------|------|------|
| sessions_send / message | 实时任务分派/圆桌讨论 | Jarvis → FRIDAY "发布宏观框架" |
| shared-context/ | 异步状态共享 | FRIDAY 写入宏观因子包 → EDITH 直接读取 |
| 知识归档 | 结构化素材接口 | Heimdall 报告末尾留"改写要点" → 下游消费 |

**核心原则**：shared-context/ 是协作基石。sessions_send 不可靠（超时、重复），关键数据走文件才可追溯。

## 异步回调

Agent 无法实现真正的异步回调。
替代方案：
- 发起方在 packet 中指定交付位置（文件路径或频道）
- 接收方完成后写入指定位置
- Task Watcher（cron 级，每 30 分钟）定期检查交付位置是否有新产出
