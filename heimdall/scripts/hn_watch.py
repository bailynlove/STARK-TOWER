#!/usr/bin/env python3
"""HackerNews 抓取脚本 - 直接调用 HN API 获取热门帖子

来源参考：ai-news-aggregator (lanyasheng/ai-news-aggregator)
ainews 使用 RSS 源 hnrss.org/frontpage，但直接 API 更精准无延迟

HN API 文档：https://github.com/HackerNews/API
"""
import argparse
import datetime as dt
import json
import sys
import urllib.request
import urllib.error

HN_API_BASE = "https://hacker-news.firebaseio.com/v0"


def fetch_json(url, timeout=10):
    """获取 JSON 数据"""
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Heimdall-Sentinel/1.0"})
        resp = urllib.request.urlopen(req, timeout=timeout)
        return json.loads(resp.read().decode("utf-8"))
    except Exception as e:
        print(f"Error fetching {url}: {e}", file=sys.stderr)
        return None


def fetch_top_stories(limit=30):
    """获取 Top Stories ID 列表"""
    data = fetch_json(f"{HN_API_BASE}/topstories.json")
    if not data:
        return []
    return data[:limit]


def fetch_best_stories(limit=30):
    """获取 Best Stories ID 列表"""
    data = fetch_json(f"{HN_API_BASE}/beststories.json")
    if not data:
        return []
    return data[:limit]


def fetch_new_stories(limit=30):
    """获取 New Stories ID 列表"""
    data = fetch_json(f"{HN_API_BASE}/newstories.json")
    if not data:
        return []
    return data[:limit]


def fetch_item(item_id):
    """获取单个 story/comment 详情"""
    return fetch_json(f"{HN_API_BASE}/item/{item_id}.json")


def filter_ai_stories(stories):
    """筛选 AI/ML 相关的故事"""
    ai_keywords = [
        "ai", "ml", "llm", "gpt", "agent", "transformer", "diffusion",
        "neural", "deep-learning", "machine-learning", "nlp", "cv",
        "rag", "embedding", "vector", "langchain", "autogen", "crewai",
        "openai", "anthropic", "gemini", "claude", "ollama", "llama",
        "stable-diffusion", "midjourney", "workflow", "memory", "mcp",
        "copilot", "cursor", "agentic", "reasoning", "cot",
        "chatgpt", "artificial intelligence", "neural network",
        "language model", "computer vision", "natural language",
    ]
    
    filtered = []
    for story in stories:
        if not story:
            continue
        title = story.get("title", "").lower()
        url = story.get("url", "").lower()
        text = f"{title} {url}"
        if any(kw in text for kw in ai_keywords):
            filtered.append(story)
    return filtered


def enrich_stories(story_ids):
    """批量获取 story 详情"""
    stories = []
    for sid in story_ids:
        item = fetch_item(sid)
        if item and item.get("type") == "story":
            # Convert Unix timestamp to ISO format for scoring
            time_ts = item.get("time", 0)
            published_at = ""
            if time_ts:
                try:
                    published_at = dt.datetime.fromtimestamp(time_ts, tz=dt.timezone.utc).isoformat()
                except:
                    pass
            
            stories.append({
                "id": sid,
                "kind": "hackernews",  # 添加 kind 字段用于 digest 聚合
                "title": item.get("title", ""),
                "url": item.get("url", f"https://news.ycombinator.com/item?id={sid}"),
                "score": item.get("score", 0),
                "by": item.get("by", ""),
                "time": time_ts,
                "published_at": published_at,  # 添加 ISO 时间用于评分
                "descendants": item.get("descendants", 0),
                "hn_url": f"https://news.ycombinator.com/item?id={sid}",
            })
    return stories


def format_output(stories, fmt="json"):
    """格式化输出"""
    if fmt == "json":
        return json.dumps(stories, ensure_ascii=False, indent=2)
    
    lines = []
    lines.append(f"🔥 HackerNews ({len(stories)} items)")
    lines.append("=" * 60)
    for i, s in enumerate(stories, 1):
        score_str = f"⭐ {s['score']}" if s.get("score") else ""
        comments_str = f"💬 {s['descendants']}" if s.get("descendants") else ""
        lines.append(f"\n{i}. **{s['title']}** {score_str} {comments_str}")
        lines.append(f"   {s['url']}")
        lines.append(f"   HN: {s['hn_url']}")
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description="HackerNews 抓取")
    parser.add_argument("--mode", default="top", choices=["top", "best", "new"],
                        help="获取模式: top/best/new")
    parser.add_argument("--ai-only", action="store_true",
                        help="仅显示 AI 相关帖子")
    parser.add_argument("--limit", type=int, default=30,
                        help="最多显示数量")
    parser.add_argument("--json", action="store_true",
                        help="JSON 格式输出")
    parser.add_argument("--out", default=None,
                        help="输出文件路径")
    args = parser.parse_args()

    # 获取 story IDs
    if args.mode == "top":
        story_ids = fetch_top_stories(args.limit)
    elif args.mode == "best":
        story_ids = fetch_best_stories(args.limit)
    else:
        story_ids = fetch_new_stories(args.limit)

    if not story_ids:
        print("未获取到 HackerNews 数据", file=sys.stderr)
        return

    # 获取详情
    stories = enrich_stories(story_ids)

    # AI 过滤
    if args.ai_only:
        stories = filter_ai_stories(stories)

    # 添加时间戳和元数据
    output_data = {
        "generated_at": dt.datetime.now(dt.timezone.utc).isoformat(),
        "mode": args.mode,
        "ai_only": args.ai_only,
        "count": len(stories),
        "items": stories,
    }

    # 写入文件时总是使用 JSON 格式
    if args.out:
        result = json.dumps(output_data, ensure_ascii=False, indent=2)
        with open(args.out, "w", encoding="utf-8") as f:
            f.write(result)
        print(f"Wrote {len(stories)} items to {args.out}")
    else:
        # stdout 输出根据 --json 参数决定格式
        if args.json:
            print(json.dumps(output_data, ensure_ascii=False, indent=2))
        else:
            print(format_output(stories, "text"))


if __name__ == "__main__":
    main()