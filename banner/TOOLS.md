# TOOLS — Banner

## Shared Protocols

- `../opencrew/shared/SYSTEM_RULES.md`
- `../opencrew/shared/TASK_PROTOCOL.md`
- `../opencrew/shared/SUBAGENT_PACKET_TEMPLATE.md`
- `../opencrew/shared/CLOSEOUT_TEMPLATE.md`

## Preferred Research Stack

- `academic-research-skill`：默认的研究工作流壳层
- `arXiv MCP`：如果可用，优先用于论文检索与元数据
- `GitHub MCP`：如果可用，优先用于 repo、issue、README、release 查询
- 若 MCP 响应差或信息不完整，允许回退到 API / 官方网页 / repo 脚本
- `ai-news-aggregator` 可作为稳妥 fallback，尤其适合：
  - GitHub Trending AI 项目
  - arXiv 批量论文扫描
  - RSS / AI 新闻聚合

## Research Conventions

- 先明确研究问题，再扩大阅读范围
- 输出必须尽量标明证据基础
- 比较方法时保持同一比较轴
- 研究结论应尽量可被 Jarvis、Heimdall、Pepper 直接消费
- 若证据不足，不强行给出确定性学术结论
