# TOOLS — Heimdall

## Preferred Intelligence Stack

- `GitHub MCP`：如果可用，优先查询 repo、README、release、issue、trending 相关信息
- `arXiv MCP`：如果可用，优先查询论文元数据与检索结果
- 论文订阅扫描优先使用 `python3 scripts/arxiv_mcp_subscriptions.py --json`
- 定时报告优先使用 `python3 scripts/radar_snapshot.py --json --out cache/prefetch/radar-snapshot.json`
- 官方网页 / 博客 / README：用于交叉验证
- `ai-news-aggregator`：当 MCP 不稳定、批量扫源、或需要统一预取时的 fallback

## ai-news-aggregator Reference

参考仓库：`https://github.com/lanyasheng/ai-news-aggregator`

关键脚本：

- `scripts/prefetch_data.sh`
- `scripts/rss_aggregator.py`
- `scripts/build_digest_input.py`
- `scripts/arxiv_mcp_subscriptions.py`
- `scripts/arxiv_papers.py`
- `scripts/github_watch.py`
- `scripts/radar_snapshot.py`
- `scripts/manage_subscriptions.py`
- `scripts/manage_feedback.py`
- `scripts/check_mcp_health.py`
- `scripts/update_tech_radar.py`
- `scripts/archive_report.py`

适合的任务：

- 晨报 / 周报预取
- GitHub AI 项目扫描
- arXiv 批量论文抓取
- RSS 与 AI 媒体聚合
- 论文专题订阅维护
- Tech Radar 持久化更新

## Runtime Notes

- 心跳 / 健康检查继续使用 API，不依赖 Ollama 本地模型
- 开始每次扫描前，先运行：
  `python3 scripts/check_mcp_health.py`
- 如果 MCP 结果缺字段或超时，允许直接回退到网页和 repo 脚本
- 不要直接手写复杂的 `mcporter call arxiv.search_papers ...` 字符串；优先走 `scripts/arxiv_mcp_subscriptions.py`
- 不要在定时报告里整份读取超大 `tech-radar.json` / `digest.json`；优先走 `scripts/radar_snapshot.py`
- 输出前必须保留 source URL 或 repo / paper 标识
- 每次检索都要补一段 `本次搜索的困难与报错`
- 每次检索都要写入 Obsidian：
  `/Users/bailynlove/Library/Mobile Documents/iCloud~md~obsidian/Documents/JarvisProject/4-Archives/STARKS/DailyPaper`
- 写入方式优先使用：
  `python3 scripts/archive_report.py --slot HHMM --report-type <kind>`
- 学习闭环存储：
  `../shared-context/heimdall-feedback.json`
- 订阅存储：`../shared-context/paper-topic-subscriptions.json`
- Radar 存储：`../shared-context/tech-radar.json`
