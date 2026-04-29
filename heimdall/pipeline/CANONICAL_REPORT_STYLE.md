# Heimdall Canonical Report Style

Heimdall reports should follow the style of:

`/Users/bailynlove/Library/Mobile Documents/iCloud~md~obsidian/Documents/JarvisProject/4-Archives/STARKS/DailyPaper/2026-04-10-19:21.md`

## Required Shape

1. YAML front matter
2. Strong title line
3. Scan time + scan window
4. Priority buckets (`P0 / P1 / P2`)
5. Tables where tables improve scan speed
6. Subscription hits section when relevant
7. Statistics summary
8. `本次搜索遇到的困难和报错`
9. `改写要点 (供 Content 参考)`
10. `待处理事项`

## Canonical Skeleton

```md
---
created: 2026-04-11T20:00:00+08:00
tags: [heimdall, ai-sentinel, daily-scan]
agent: heimdall
scan_window: 24h
report_type: evening-trend-analysis
delivery_target: discord:1487116232397422622
---

# Heimdall 情报扫描报告
**扫描时间**: 2026-04-11 20:00 CST | **窗口**: 过去 24 小时

---

## P0 / 5★ — 需要立即关注

### 1. Title
- **Source**: https://example.com
- **Why it matters**: ...
- **Score**: ★★★★★ | **Priority**: P0
- **Next**: ...

## P1 / 4★ — 值得深入了解

| 项目 | Stars | 链接 | 说明 |
|------|-------|------|------|
| Example | 12K | https://example.com | ... |

## P2 / 3★ — 值得知道

| 论文 / 项目 | 链接 | 亮点 |
|------|------|------|
| Example | https://example.com | ... |

## RSS / 社区热点

| 标题 | 点赞 | 评论 | 链接 |
|------|------|------|------|
| Example | 100 | 20 | https://example.com |

## 订阅命中 (最近 2 天)

### vision-to-code
- **状态**: ✅ 有命中
- **论文**: ...
  - 链接: ...
  - 摘要: ...

## 统计摘要

| 类别 | 数量 | 高价值 (4-5★) |
|------|------|---------------|
| GitHub 项目 | 0 | 0 |
| arXiv 论文 | 0 | 0 |
| RSS/HN | 0 | 0 |
| 订阅命中 | 0/0 | - |

## 本次搜索遇到的困难和报错

1. ...

## 改写要点 (供 Content 参考)

1. ...

## 待处理事项

- [ ] ...

**交付**: Discord channel `1487116232397422622`
```

## Rules

- Reports pushed to Discord should be rich enough to stand alone.
- Internal scans may be shorter than morning/noon/evening reports, but they still must keep the same visual rhythm and section naming.
- Do not downgrade to a sparse memo unless the task explicitly asks for heartbeat-only output.
- Never claim MCP is unavailable unless `scripts/check_mcp_health.py` recorded an actual failure in this run.
