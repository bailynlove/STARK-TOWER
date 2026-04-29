#!/bin/zsh
set -euo pipefail

ROOT="/Users/bailynlove/.openclaw/STARK_TOWER/heimdall"
OUT_DIR="$ROOT/cache/prefetch"
mkdir -p "$OUT_DIR"

echo "🔄 Starting Heimdall data prefetch..."

# 核心数据源 - 并行抓取
# RSS feeds aggregation
python3 "$ROOT/scripts/rss_aggregator.py" --days 2 --out "$OUT_DIR/rss.json" &
RSS_PID=$!

# GitHub watchlist + trending
python3 "$ROOT/scripts/github_watch.py" --days 2 --out "$OUT_DIR/github.json" &
GH_PID=$!

# arXiv papers + subscriptions
python3 "$ROOT/scripts/arxiv_papers.py" --days 2 --include-subscriptions --out "$OUT_DIR/arxiv.json" &
AX_PID=$!

# HuggingFace trending models + daily papers
python3 "$ROOT/scripts/huggingface_watch.py" --out "$OUT_DIR/huggingface.json" &
HF_PID=$!

# HackerNews best stories (直接 API，稳定)
python3 "$ROOT/scripts/hn_watch.py" --mode best --limit 30 --out "$OUT_DIR/hackernews.json" &
HN_PID=$!

# 等待核心数据源完成
wait $RSS_PID
wait $GH_PID
wait $AX_PID
wait $HF_PID
wait $HN_PID

echo "Core sources fetched. Building digest..."

# 平台热榜和 X 热点 - RSS 公共实例不稳定，仅作为可选补充
# 可通过 cron 单独调用：
# python3 "$ROOT/scripts/platform_hotlists.py" --ai-only --limit 10 --out "$OUT_DIR/platforms.json"
# python3 "$ROOT/scripts/x_hotspots.py" --limit 10 --out "$OUT_DIR/x_hotspots.json"

# Merge all sources into digest
python3 "$ROOT/scripts/build_digest_input.py" \
  --rss "$OUT_DIR/rss.json" \
  --github "$OUT_DIR/github.json" \
  --arxiv "$OUT_DIR/arxiv.json" \
  --huggingface "$OUT_DIR/huggingface.json" \
  --hackernews "$OUT_DIR/hackernews.json" \
  --out "$OUT_DIR/digest.json"

# Update tech radar from digest
python3 "$ROOT/scripts/update_tech_radar.py" \
  --digest "$OUT_DIR/digest.json" \
  --out "$ROOT/../shared-context/tech-radar.json" >/dev/null

echo "✅ Digest ready: $OUT_DIR/digest.json"
echo "$OUT_DIR/digest.json"
