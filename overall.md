# STARK_TOWER vNext

## Overview

STARK_TOWER 现在收敛为一个 **1 + 5 + ACP** 阵型，核心围绕 **A股、港股、美股、世界趋势** 展开：

- `Jarvis`：你日常直接对话的前台，也是 CTO / 编排者
- `FRIDAY`：**首席经济学家**，负责宏观→传导→国内→市场四层映射
- `EDITH`：**交易蜘蛛**，量化分析，覆盖A股全时段+美股+大宗商品
- `Heimdall`：`AI 哨兵`，负责 AI 情报与技术雷达
- `Pepper`：学术内容与论文写作 / reviewer
- `Banner`：`Research Strategist`，学术研究与长周期趋势判断
- `ACP 编码专家`：`Claude` + `Codex`

这版设计直接吸收 OceanBase OpenClaw 实战的核心取舍：

- 前台 agent 负责设计、编排、判断，不把团队拆得过细
- **宏观（FRIDAY）→ 交易（EDITH）形成完整链路**
- 分析型 agent 默认不直接承担主编码
- 真正的编码落到 ACP 专家阵型
- 发现 -> 判断 -> 委派 -> closeout 要形成完整链路
- **Agent 自己在进化**——犯过的错被记住，自主迭代

## Core Rules

1. 保留漫威人格，但职责必须一眼可辨。
2. `Jarvis` 是主入口，也是默认 CTO。
3. `FRIDAY（首席经济学家）` 与 `EDITH（交易蜘蛛）` 是核心业务链路。
4. 代码实现默认委派给 `Claude` 或 `Codex`，而不是让分析 agent 硬写。
5. Discord token 和 channel 配置保留，重构只改 active agent 层和工作区角色定义。
6. 心跳 / 健康检查继续走 API，不引入 Ollama 本地模型依赖。

## Team Map

| Agent | Role | Main Responsibility |
|---|---|---|
| Jarvis | CTO / Chief Orchestrator | 技术方案、任务编排、用户前台、ACP 委派 |
| FRIDAY | **首席经济学家** | 宏观→传导→国内→市场四层映射，A/港/美/世界趋势 |
| EDITH | **交易蜘蛛** | 量化分析，四步框架，21个cron任务覆盖全市场 |
| Heimdall | AI Sentinel / Tech Radar | GitHub / arXiv / 模型 / 工具链情报扫描与影响评估 |
| Pepper | Academic Writer / Reviewer | 论文写作、学术内容整理、review、rebuttal |
| Banner | Research Strategist | 学术研究、长周期趋势判断 |
| Claude + Codex | ACP Coding Experts | 按需并发编码、修复、实现、验证 |

## Routing

- 模糊需求、技术路线、系统编排 -> `Jarvis`
- **A股/港股/美股/宏观判断** -> `FRIDAY`（首席经济学家）
- **交易信号、量化分析、止损建议** -> `EDITH`（交易蜘蛛）
- 行业 / 政策 / 研究环境 / 长周期判断 -> `Banner`
- AI 新闻、开源、论文、模型更新、雷达告警 -> `Heimdall`
- 论文初稿、review、rebuttal、学术表达 -> `Pepper`
- 需要实际写代码 -> `Jarvis` 委派 `Claude` / `Codex`

## 核心业务链路

### 宏观 → 交易链路

```
FRIDAY（首席经济学家）
  ↓ 宏观因子包
EDITH（交易蜘蛛）
  ↓ 量化信号
用户执行
```

- **07:50** FRIDAY A股晨报 → EDITH 盘中引用
- **18:00** FRIDAY 财经晚报
- **22:00** FRIDAY 美股盘前 → EDITH 美股盘中跟踪
- **次日05:20** FRIDAY 美股收盘复盘
- **周日18:30** FRIDAY 周度宏观复盘（率先产出）
- **周日19:30** EDITH 市场复盘（引用 FRIDAY 结论）

形成 **宏观→微观→技术** 的完整递进链路。

## MCP + Skills Notes

- `Banner` 应优先使用可用的 `arXiv MCP`、`GitHub MCP` 和 academic research skill
- `Heimdall` 适合参考 `ai-news-aggregator` 的 GitHub / arXiv / RSS 聚合脚本思路
- 若 MCP 不稳定，允许退回 API + 官方网页 + skill 的混合工作流
- MCP 的目标是提效，不是强制替代可靠的数据源

## ACP Discipline

- `Jarvis` 持有编码委派权
- `FRIDAY` / `EDITH` / `Banner` / `Heimdall` / `Pepper` 发现需要实现时，回传 `Jarvis`
- ACP 编码专家只做编码与验证，不接管产品/业务方向判断
- 分析型 Agent（FRIDAY/EDITH/Banner/Heimdall/Pepper）**不写代码**
- ACP 专家阵型目前只配置了 `Claude Code`（按需扩展其他编码专家）
- 最大 6 并发实例、120min TTL

## Working Model

- `Q`：直接答复
- `A`：单次交付，默认 closeout
- `P`：多阶段任务，要求 checkpoint
- `S`：角色 / 系统变更，要求 Heimdall 审视

没有 closeout，不算正式完成。
