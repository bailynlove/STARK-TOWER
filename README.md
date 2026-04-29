# STARK_TOWER — Multi-Agent AI Team

STARK_TOWER 是一个基于 Hermes Agent Gateway 的多智能体系统，面向金融投资、学术研究和产品研发。

## 团队架构

| Agent | 角色 | 职责 |
|-------|------|------|
| **Jarvis** | CTO / Chief Orchestrator | 默认入口，技术规划，任务编排，团队协调 |
| **FRIDAY** | Macro Analyst | 宏观环境分析，策略 framing，趋势判断 |
| **EDITH** | Quantitative Analyst | 量化信号，市场数据，统计建模 |
| **Heimdall** | AI Sentinel | 技术情报扫描，论文追踪，GitHub 趋势 |
| **Banner** | Research Lead | 深度研究，方法论设计，赛道判断 |
| **Pepper** | Academic Writer | 论文写作，文献综述，学术表达 |
| **Vision** | Multimodal Agent | 图像分析，视觉理解 |

## 目录结构

```
├── jarvis/          # CTO 配置、身份、技能
├── friday/          # 宏观分析师
├── edith/           # 量化分析师
├── heimdall/        # AI 哨兵、情报系统
├── banner/          # 研究负责人
├── pepper/          # 学术写作
├── vision/          # 视觉分析
├── opencrew/        # 多智能体编排框架
├── shared-context/  # 共享数据和协议
├── config/          # Hermes 配置模板
└── overall_v2.md    # 系统总览
```

## 快速开始

1. Clone 仓库
2. 复制 `.env.example` 为 `.env`，填入你的 API Keys
3. 复制 `config/hermes-config.yaml` 到 Hermes profiles 目录
4. 使用 Hermes Agent Gateway 启动各 Agent

## 圆桌协议

STARK_TOWER 使用 Roundtable V5.1 协议进行多 Agent 协作讨论，详见各 Agent 的 AGENTS.md 和 `shared-context/` 目录。

## 注意事项

- 本仓库是公开版本，已移除所有 API Key 和敏感信息
- 请勿将真实 `.env` 文件提交到仓库
- 使用前需自行配置 LLM Provider API Keys
