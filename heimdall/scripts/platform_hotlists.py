#!/usr/bin/env python3
"""平台热榜聚合脚本 - 抓取国内平台热搜热榜

来源参考：OceanBase ainews 54 个平台热榜
- 微博热搜、知乎热榜、B站热门、抖音热点、百度热搜、头条热榜
- 通过 RSSHub 或直接 API 获取

RSSHub 公共实例：https://rsshub.rssforever.com
文档：https://docs.rsshub.app
"""
import argparse
import datetime as dt
import json
import sys
import urllib.request
import urllib.error
import re
import xml.etree.ElementTree as ET

# RSSHub 公共实例（可能不稳定，备用多个实例）
RSSHUB_INSTANCES = [
    "https://rsshub.rssforever.com",
    "https://rsshub.app",
    "https://hub.rat.dev",
]

# 当前活跃实例
RSSHUB_BASE = RSSHUB_INSTANCES[0]

# 平台热榜 RSS 源配置
PLATFORM_FEEDS = {
    # 国内平台
    "weibo-hot": {
        "name": "微博热搜",
        "url": f"{RSSHUB_BASE}/weibo/search/hot",
        "category": "cn_social",
    },
    "zhihu-hot": {
        "name": "知乎热榜",
        "url": f"{RSSHUB_BASE}/zhihu/hotlist",
        "category": "cn_social",
    },
    "bilibili-hot": {
        "name": "B站热门",
        "url": f"{RSSHUB_BASE}/bilibili/ranking/0/3",
        "category": "cn_video",
    },
    "douyin-hot": {
        "name": "抖音热点",
        "url": f"{RSSHUB_BASE}/douyin/trending",
        "category": "cn_video",
    },
    "baidu-hot": {
        "name": "百度热搜",
        "url": f"{RSSHUB_BASE}/baidu/topwords/realtime",
        "category": "cn_search",
    },
    "toutiao-hot": {
        "name": "头条热榜",
        "url": f"{RSSHUB_BASE}/toutiao/hot",
        "category": "cn_news",
    },
    "douban-movie-hot": {
        "name": "豆瓣电影热榜",
        "url": f"{RSSHUB_BASE}/douban/movie/playing",
        "category": "cn_entertainment",
    },
    "douban-group-hot": {
        "name": "豆瓣小组热议",
        "url": f"{RSSHUB_BASE}/douban/group/explore",
        "category": "cn_social",
    },
    "36kr-hot": {
        "name": "36氪热榜",
        "url": f"{RSSHUB_BASE}/36kr/hot",
        "category": "cn_tech",
    },
    "infoq-hot": {
        "name": "InfoQ 推荐",
        "url": f"{RSSHUB_BASE}/infoq/recommend",
        "category": "cn_tech",
    },
    # 海外平台
    "hn-frontpage": {
        "name": "HackerNews 前页",
        "url": "https://hnrss.org/frontpage",
        "category": "global_community",
    },
    "producthunt": {
        "name": "Product Hunt",
        "url": "https://www.producthunt.com/feed",
        "category": "global_product",
    },
    "lobsters": {
        "name": "Lobsters",
        "url": "https://lobste.rs/rss",
        "category": "global_community",
    },
    "reddit-programming": {
        "name": "Reddit Programming",
        "url": f"{RSSHUB_BASE}/reddit/subreddit/programming/hot",
        "category": "global_community",
    },
    "reddit-machinelearning": {
        "name": "Reddit MachineLearning",
        "url": f"{RSSHUB_BASE}/reddit/subreddit/MachineLearning/hot",
        "category": "global_ai",
    },
    "reddit-artificial": {
        "name": "Reddit Artificial",
        "url": f"{RSSHUB_BASE}/reddit/subregion/artificial/hot",
        "category": "global_ai",
    },
}


def fetch_rss(url, timeout=15):
    """获取 RSS feed 内容（带备用实例轮询）"""
    # 如果是 RSSHub URL 且失败，尝试备用实例
    rsshub_urls = [url]
    if "rsshub" in url:
        # 生成备用实例 URL
        for instance in RSSHUB_INSTANCES[1:]:
            backup_url = url.replace(RSSHUB_BASE, instance)
            rsshub_urls.append(backup_url)
    
    for try_url in rsshub_urls:
        try:
            req = urllib.request.Request(try_url, headers={
                "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36",
                "Accept": "application/rss+xml, application/xml, text/xml",
            })
            resp = urllib.request.urlopen(req, timeout=timeout)
            return resp.read().decode("utf-8")
        except Exception as e:
            print(f"Error fetching {try_url}: {e}", file=sys.stderr)
            continue
    
    return None


def parse_rss_items(xml_content):
    """解析 RSS XML 提取条目"""
    if not xml_content:
        return []
    
    try:
        root = ET.fromstring(xml_content)
        items = []
        for item in root.findall(".//item"):
            title = item.findtext("title", "")
            link = item.findtext("link", "")
            desc = item.findtext("description", "")
            pub_date = item.findtext("pubDate", "")
            
            # 清理 HTML 标签
            desc_clean = re.sub(r"<[^>]+>", "", desc).strip() if desc else ""
            
            items.append({
                "title": title,
                "url": link,
                "summary": desc_clean[:200] if desc_clean else "",
                "published_at": pub_date,
            })
        return items
    except Exception as e:
        print(f"Error parsing RSS: {e}", file=sys.stderr)
        return []


def fetch_platform_hotlist(platform_key, limit=20):
    """获取单个平台热榜"""
    config = PLATFORM_FEEDS.get(platform_key)
    if not config:
        print(f"Unknown platform: {platform_key}", file=sys.stderr)
        return []
    
    xml = fetch_rss(config["url"])
    items = parse_rss_items(xml)
    
    # 添加平台元数据
    for item in items:
        item["platform"] = config["name"]
        item["category"] = config["category"]
        item["kind"] = "hotlist"
    
    return items[:limit]


def fetch_all_platforms(limit_per_platform=10, categories=None):
    """获取所有平台热榜"""
    all_items = []
    
    for key, config in PLATFORM_FEEDS.items():
        if categories and config["category"] not in categories:
            continue
        
        items = fetch_platform_hotlist(key, limit_per_platform)
        all_items.extend(items)
        print(f"Fetched {len(items)} from {config['name']}", file=sys.stderr)
    
    return all_items


def filter_ai_items(items):
    """筛选 AI 相关条目"""
    ai_keywords = [
        "ai", "ml", "llm", "gpt", "agent", "人工智能", "机器学习",
        "深度学习", "神经网络", "大模型", "chatgpt", "claude",
        "openai", "anthropic", "gemini", "copilot", "cursor",
        "transformer", "diffusion", "rag", "mcp", "automation",
    ]
    
    filtered = []
    for item in items:
        text = f"{item.get('title', '')} {item.get('summary', '')}".lower()
        if any(kw in text for kw in ai_keywords):
            filtered.append(item)
    return filtered


def main():
    parser = argparse.ArgumentParser(description="平台热榜聚合")
    parser.add_argument("--platform", default=None,
                        choices=list(PLATFORM_FEEDS.keys()),
                        help="指定平台，默认获取全部")
    parser.add_argument("--category", default=None,
                        help="指定分类过滤")
    parser.add_argument("--ai-only", action="store_true",
                        help="仅显示 AI 相关条目")
    parser.add_argument("--limit", type=int, default=10,
                        help="每个平台最多条目数")
    parser.add_argument("--json", action="store_true",
                        help="JSON 格式输出")
    parser.add_argument("--out", default=None,
                        help="输出文件路径")
    args = parser.parse_args()

    if args.platform:
        items = fetch_platform_hotlist(args.platform, args.limit)
    else:
        items = fetch_all_platforms(args.limit, 
                                     categories=[args.category] if args.category else None)

    if args.ai_only:
        items = filter_ai_items(items)

    # 按热度排序（简单按标题长度和来源排序）
    items.sort(key=lambda x: (x.get("category", ""), x.get("title", "")))

    output_data = {
        "generated_at": dt.datetime.now(dt.timezone.utc).isoformat(),
        "platform": args.platform or "all",
        "category": args.category,
        "ai_only": args.ai_only,
        "count": len(items),
        "items": items,
    }

    result = json.dumps(output_data, ensure_ascii=False, indent=2)

    if args.out:
        with open(args.out, "w", encoding="utf-8") as f:
            f.write(result)
        print(f"Wrote {len(items)} items to {args.out}")
    elif args.json:
        print(result)
    else:
        for i, item in enumerate(items, 1):
            platform = item.get("platform", "")
            title = item.get("title", "")
            url = item.get("url", "")
            print(f"{i}. [{platform}] {title}")
            print(f"   {url}")


if __name__ == "__main__":
    main()