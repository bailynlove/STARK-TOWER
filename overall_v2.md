# STARK_TOWER Overall V2

## Overview

`overall_v2.md` 介绍的是 **当前已经落地到文档与 `openclaw.json` 的 STARK_TOWER v2 方案**。

它不是一个纯概念稿，而是一份面向运行中的系统说明，重点回答 4 个问题：

1. 这套团队现在怎么分工
2. 为什么这样分工
3. 配置层真正生效的权限边界是什么
4. 哪些角色会周期性 heartbeat，哪些不会

---

## What V2 Changed

V2 的核心不是"换名字"，而是把 STARK_TOWER 从一套角色设定，推进成一套 **文档层和配置层都一致** 的多 Agent 组织。

本次升级主要做了三件事：

1. **吸收 OpenClaw 的投资分析链路**
   - FRIDAY → 首席经济学家：宏观→传导→国内→市场四层映射
   - EDITH → 交易蜘蛛：量化分析，21个cron全市场覆盖
   - FRIDAY → EDITH 形成核心业务链路

2. **保留原有优势**
   - 保留漫威角色人格
   - 保留学术研究 + 产品研发 + 投资分析三条主线
   - 保留比通用模板更清晰的边界

3. **把配置层硬约束补齐**
   - 角色显示名与职责一致
   - `allowAgents` 按角色边界收敛
   - `tools.agentToAgent.allow` 保留硬门槛
   - heartbeat 只给真正需要巡检的角色（FRIDAY/EDITH 高频）

---

## Design Principles

### 1. Dual-Track by Default

STARK_TOWER 不是只做研发，也不是只做学术。
V2 默认所有全局角色都要支持两条主线：

- 学术研究
- 产品研发

### 2. Config-Level Constraints Beat Doc-Level Wishes

文档可以写理想协作方式，但真正决定系统能不能这样做的是配置层。

在 V2 中：

- `subagents.allowAgents` 决定谁能 spawn 谁
- `tools.agentToAgent.allow` 决定谁能主动发起 A2A
- `heartbeat` 决定谁真的会周期运行

### 3. Not All-to-All

V2 刻意 **不采用全互通**。

原因很简单：
- 全互通会让角色边界快速塌陷
- 所有人都能派单，会削弱 CoS / CTO / Ops 的组织纪律
- Banner / Pepper / EDITH / Heimdall 这类角色更适合有方向的协作，不适合无限自由路由

### 4. Preserve Personality Without Losing Discipline

角色要像 Marvel 角色，但不能只剩“皮肤”。

因此 V2 的原则是：
- 保留人格与语气
- 用配置和流程把职责边界钉住

---

## Team Map

| Agent | Runtime Name | OpenCrew Mapping | V2 Role | 核心职责 |
|---|---|---|---|---|
| Jarvis | `Jarvis / CTO / Chief Orchestrator` | CTO/首席编排 | 幕僚长、路由、节奏控制、跨团队协调 | CTO/编排 |
| FRIDAY | `FRIDAY / Chief Economist` | Macro | **首席经济学家** | 宏观→传导→国内→市场四层映射 |
| EDITH | `EDITH / Trading Spider` | Trading | **交易蜘蛛** | 量化分析，21个cron全市场覆盖 |
| Pepper | `Pepper / Academic Writer / Reviewer` | Content | Academic Writer | 正式写作、叙事结构、文书与学术成文 |
| Banner | `Banner / Research Strategist` | Research | Research Strategist | 学术研究、长周期趋势判断 |
| Heimdall | `Heimdall / AI Sentinel / Ops` | ainews + Ops | AI哨兵 | AI情报、技术雷达、系统卫生、审计 |
| Claude Code | `ACP Coding Expert` | ACP编码专家 | ACP Coding Expert | 按需编码、修复、实现（分析Agent不写代码） |

---

## Two Main Tracks

### Product R&D Track

典型链路：

`Jarvis -> FRIDAY -> Vision -> Pepper -> Heimdall / EDITH`

说明：
- Jarvis 负责对齐目标与分配 owner
- FRIDAY 负责技术方案与拆解
- Vision 负责实现与验证
- Pepper 负责 README、PRD、设计说明、发布说明
- Heimdall 负责完成性与一致性审计
- EDITH 负责沉淀长期经验

### 投资分析 Track（核心业务）

典型链路：

`Jarvis -> FRIDAY（首席经济学家）-> EDITH（交易蜘蛛）-> Pepper`

说明：
- FRIDAY 提供宏观→传导→国内→市场四层映射因子包
- EDITH 基于 FRIDAY 的宏观因子包做量化分析
- Pepper 负责交易报告的正式写作与发布

形成 **宏观→微观→技术** 的完整递进链路。

### Academic Track

典型链路：

`Jarvis -> Banner -> FRIDAY -> Vision -> Pepper -> Heimdall / EDITH`

说明：
- Banner 先给研究 truth
- FRIDAY 再把 truth 转成实验技术路线（或宏观判断）
- Vision 实现与执行实验
- Pepper 负责 method、summary、response、文书

### Mixed Track

如果任务同时涉及研究与工程：

- Jarvis 先拆链路
- Banner 管研究 truth
- FRIDAY 管技术结构
- Vision 管实现
- Pepper 管统一成文
- Heimdall 管阶段对齐
- EDITH 管长期模式

---

## Role Notes

### Jarvis

V2 中的 Jarvis 不是门卫，而是 CoS。

这意味着：
- 用户可以直接找其他 agent
- 但 Jarvis 仍然是默认的总协调者
- 他负责减少用户在多条链路之间来回跟进的负担

### FRIDAY

FRIDAY 在 V2 中是 **首席经济学家**，而不是工程架构师。

她的核心职责是：
- **宏观→传导→国内→市场** 四层映射
- 重点覆盖：A股、港股、美股、世界趋势
- 产出可供 EDITH（交易蜘蛛）直接引用的结构化宏观因子包

### EDITH

EDITH 在 V2 中是 **交易蜘蛛**，而不是 KO。

她的核心职责是：
- 量化交易分析，覆盖 A股全时段 + 美股 + 大宗商品
- 基于 FRIDAY 的宏观因子包做四步分析
- 输出带止损位和置信度的交易信号

**EDITH 原 KO 职责已转移至 Heimdall（系统卫生/治理）。**

---

## Runtime Control Plane

这一部分是 V2 最重要的地方。

### 1. `allowAgents` Is Per-Agent, Not Global

当前系统里没有一个叫 `allAgents` 的统一开关。

真正生效的是 **每个 agent 自己的**：

`subagents.allowAgents`

它代表：
- 这个 agent 允许 spawn 哪些 agent

而不是：
- 所有人都能互相调用

### 2. Current `allowAgents` Matrix

#### Jarvis

```json
["jarvis", "friday", "vision", "banner", "pepper", "edith", "heimdall"]
```

含义：
- 作为 CoS，Jarvis 可以协调全队

#### FRIDAY（首席经济学家）

```json
["friday", "edith", "banner", "pepper", "heimdall"]
```

含义：
- 首席经济学家可以调交易蜘蛛（EDITH）、学术研究（Banner）、写作（Pepper）
- FRIDAY → EDITH 是核心业务链路

#### EDITH（交易蜘蛛）

```json
["edith", "friday"]
```

含义：
- 交易蜘蛛可以读取 FRIDAY 的宏观因子包
- 不继续 fan-out，保持执行末端特性

#### Banner

```json
["banner", "friday", "pepper"]
```

含义：
- Banner 可以把研究判断交给 FRIDAY（首席经济学家）做宏观分析
- 可以把学术材料交给 Pepper 成文
- **不直接派给 Vision**（研究 truth 应先经过技术规划层）

这是一条有意保留的边界：
- 研究 truth 应先经过技术规划层，而不是直接越过 CTO

#### Pepper

```json
["pepper", "banner", "friday"]
```

含义：
- Pepper 可以回 Banner 核对研究 truth
- 可以读取 FRIDAY 的宏观报告进行写作
- 当前仍然保持较收敛，不让 Pepper 变成任务编排者

#### Heimdall

```json
["heimdall", "banner", "pepper"]
```

含义：
- Heimdall 审计时可以调度 Banner 和 Pepper
- 不参与业务侧派单扩散

### 3. A2A Initiation Hard Gate

虽然 `allowAgents` 允许某些 spawn 协作，但主动发起 A2A 还有一道总闸门：

```json
"tools": {
  "agentToAgent": {
    "enabled": true,
    "allow": ["jarvis", "friday", "heimdall"]
  }
}
```

这意味着：

- `Jarvis` 可以主动发起 A2A
- `FRIDAY` 可以主动发起 A2A
- `Heimdall` 可以主动发起 A2A
- `Banner / Pepper / Vision / EDITH` 不在主动发起名单里

这个设计延续了 OpenCrew 的组织纪律：
- 只有 CoS / CTO / Ops 能主动派单

### 4. A2A Loop Limit

当前配置：

```json
"session": {
  "agentToAgent": {
    "maxPingPongTurns": 4
  }
}
```

含义：
- A2A 支持多轮协作
- 但不允许无限循环

### 5. Subagent Safety

当前配置：

```json
"tools": {
  "subagents": {
    "tools": {
      "deny": ["group:sessions"]
    }
  }
}
```

含义：
- 被 spawn 出去的 subagent 不能继续随意操作 session 类能力
- 防止无限扇出和上下文失控

---

## Heartbeat Strategy

### Important Rule

一旦 `agents.list[]` 里任何一个 agent 配了 heartbeat，
那么 **只有显式配置了 heartbeat 的 agent 会运行 heartbeat**。

这也是为什么 V2 需要明确说明“谁要跑、谁不要跑”。

### Current Heartbeat-Enabled Agents

#### Jarvis

- `every: "12h"`
- 作用：主线巡检、owner 缺失检查、briefing 准备
- 原因：CoS 适合做周期性状态收束

#### FRIDAY（首席经济学家）

- `every: "12h"`
- 作用：宏观因子包产出状态、cron 执行健康度、EDITH 链路验证
- 原因：首席经济学家有 9 个 cron 任务（晨报/午间/晚报/美股盘前/收盘/周度复盘），需要巡检

#### EDITH（交易蜘蛛）

- `every: "6h"`
- 作用：21 个 cron 任务执行状态、交易信号产出健康度、与 FRIDAY 链路验证
- 原因：交易蜘蛛是团队中 cron 任务最密集的 Agent（21个），需要高频巡检

#### Heimdall

- `every: "12h"`
- 作用：完成性、规则变更、drift、closeout 缺失巡检
- 原因：Ops 本来就属于系统卫生角色

### Why These Agents Do Not Have Heartbeat

#### Vision

Vision 不适合 heartbeat：
- 他是执行末端
- 应该按任务被拉起，而不是定时巡检

#### Pepper

Pepper 当前也不适合 heartbeat：
- 她是按需写作角色
- 比起周期巡检，更适合在明确交付节点被唤醒

#### Banner

Banner 当前没有显式 heartbeat 配置：
- 他是 Research Strategist，按需触发
- 未来如果增加论文订阅或研究巡检需求，可以加 heartbeat

---

## Why V2 Uses This Permission Shape

V2 的权限设计是故意"有收有放"的。

### 放开的地方

- Jarvis 可以协调整队
- FRIDAY（首席经济学家）可以调 EDITH（交易蜘蛛）、Banner、Pepper
- FRIDAY → EDITH 是核心业务链路，A2A 主动发起权保留

### 收紧的地方

- Vision 不再向外 fan-out
- Pepper 不负责任务编排
- Banner 不直接派给 Vision（研究 truth 先经过技术规划层）
- Heimdall 不越过治理边界去接管业务
- A2A 主动发起权只留给 Jarvis / FRIDAY / Heimdall

### Result

这样得到的不是一个"人人都能找人人"的网状系统，而是一个：

- 入口清楚（Jarvis）
- 链路可控（FRIDAY → EDITH）
- 人格保留
- 权限边界明确

的运行结构。

---

## Recommended Default Workflows

### 投资分析 Task（核心业务链路）

1. 用户 -> Jarvis
2. Jarvis -> FRIDAY（首席经济学家）
3. FRIDAY -> 宏观因子包
4. FRIDAY -> EDITH（交易蜘蛛）引用
5. EDITH -> 量化信号输出
6. Pepper -> 报告正式写作
7. Heimdall -> 审计

### Default Product Task

1. 用户 -> Jarvis
2. Jarvis -> Vision
3. Jarvis -> Pepper
4. Jarvis / Heimdall 收尾

### Default Research Task

1. 用户 -> Jarvis
2. Jarvis -> Banner
3. Banner -> FRIDAY（宏观支持）
4. FRIDAY -> EDITH（如需市场验证）
5. Banner / Jarvis -> Pepper
6. Heimdall 审计

---

## V2 Summary

STARK_TOWER V2 的核心不是"更像 OpenCrew"，而是：

- 在保留 Marvel 角色人格的前提下
- 把学术研究、产品研发、**投资分析**三条主线稳定下来
- 用配置层硬约束把角色边界钉住

一句话概括：

**Jarvis 管全局，FRIDAY（首席经济学家）管宏观，Banner 管学术 truth，EDITH（交易蜘蛛）管量化，Pepper 管正式表达，Heimdall 管系统卫生。**

这就是当前运行中的 STARK_TOWER v2。
