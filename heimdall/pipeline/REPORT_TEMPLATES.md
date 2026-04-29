# Heimdall Report Templates

## Global Rules

- Every discovery must include its original source link.
- Every run must end with a short section named `### 本次搜索的困难与报错`.
- Every report should visually follow `pipeline/CANONICAL_REPORT_STYLE.md`.
- Every run must also be written to:
  `/Users/bailynlove/Library/Mobile Documents/iCloud~md~obsidian/Documents/JarvisProject/4-Archives/STARKS/DailyPaper`
- Obsidian note title format:
  `YYYY-MM-DD-HHMM`
- Preferred archive command:
  `python3 STARK_TOWER/heimdall/scripts/archive_report.py --slot HHMM --report-type <kind>`
- If cron already has a `delivery.to` target, return the final report only and do not call `message` manually.
- Before writing any MCP status note, run:
  `python3 STARK_TOWER/heimdall/scripts/check_mcp_health.py`
- After each report, persist one self-review entry via:
  `python3 STARK_TOWER/heimdall/scripts/manage_feedback.py self-review ...`

## Morning Brief

- Goal: compress the most important AI news from the last 24 hours
- Focus: company posts, GitHub movement, shipping signals, infra changes
- Sections:
  - Top 5 signals
  - What changed overnight
  - What likely matters to STARK_TOWER
  - Action queue

## Noon Paper Decode

- Goal: scan last 2 days of papers plus custom topic subscriptions
- Focus: arXiv, paper watchlists, user subscriptions
- Sections:
  - New papers by topic
  - Subscription hits
  - Which papers deserve Banner or Pepper follow-up

## Evening Trend Analysis

- Goal: connect same-day findings into trends
- Focus: what is becoming a pattern, what should enter tech radar
- Sections:
  - Pattern summary
  - Why this matters
  - Candidate Tech Radar items
  - Recommended next owner

## Required Ending Block

Every report should end with:

### 改写要点（供 Content 参考）

- 3 to 5 concise bullets that Pepper or another content workflow can reuse.
- Focus on angle, claim boundary, and audience fit.

### 本次搜索的困难与报错

- List failed sources, MCP/API failures, timeout, empty-result topics, or parsing problems.
- If there were no issues, write `无明显报错，本次检索链路正常。`
