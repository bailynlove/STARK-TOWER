#!/usr/bin/env python3
"""X/Twitter 热点雷达 - 五篮子配额抓取

来源参考：OceanBase ainews X 五篮子热点雷达
配额规则：AI/科技 ≤40%，其他四个篮子按热度

篮子定义：
1. AI/科技 - OpenAI/Claude/Agent/LLM - ≤40%
2. 产品/创业 - startup/founder/product launch - 按热度
3. 一人公司/效率 - solopreneur/productivity/automation - 按热度
4. 投资/市场/宏观 - stocks/macro/bitcoin/fed - 按热度
5. 社会情绪/国际 - geopolitics/layoffs/tariffs - 按热度

实现方式：RSSHub Twitter 搜索 RSS
"""
import argparse
import datetime as dt
import json
import sys
import urllib.request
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

# 五篮子配置
BASKETS = {
    "ai-tech": {
        "name": "AI/科技",
        "keywords": ["OpenAI", "Claude", "Agent", "LLM", "GPT", "AI", "LLM"],
        "max_quota": 0.4,  # ≤40%
        "search_queries": [
            f"{RSSHUB_BASE}/twitter/search/OpenAI",
            f"{RSSHUB_BASE}/twitter/search/Claude%20AI",
            f"{RSSHUB_BASE}/twitter/search/LLM%20Agent",
        ],
    },
    "product-startup": {
        "name": "产品/创业",
        "keywords": ["startup", "founder", "product", "launch", "YC"],
        "max_quota": None,  # 按热度
        "search_queries": [
            f"{RSSHUB_BASE}/twitter/search/startup",
            f"{RSSHUB_BASE}/twitter/search/product%20launch",
            f"{RSSHUB_BASE}/twitter/search/founder",
        ],
    },
    "solopreneur-efficiency": {
        "name": "一人公司/效率",
        "keywords": ["solopreneur", "productivity", "automation", "no-code", "AI tools"],
        "max_quota": None,
        "search_queries": [
            f"{RSSHUB_BASE}/twitter/search/solopreneur",
            f"{RSSHUB_BASE}/twitter/search/productivity",
            f"{RSSHUB_BASE}/twitter/search/automation",
        ],
    },
    "invest-market": {
        "name": "投资/市场/宏观",
        "keywords": ["stocks", "macro", "bitcoin", "fed", "market", "trading"],
        "max_quota": None,
        "search_queries": [
            f"{RSSHUB_BASE}/twitter/search/stocks",
            f"{RSSHUB_BASE}/twitter/search/bitcoin",
            f"{RSSHUB_BASE}/twitter/search/macro%20economics",
        ],
    },
    "social-geopolitics": {
        "name": "社会情绪/国际",
        "keywords": ["geopolitics", "layoffs", "tariffs", "policy", "election"],
        "max_quota": None,
        "search_queries": [
            f"{RSSHUB_BASE}/twitter/search/geopolitics",
            f"{RSSHUB_BASE}/twitter/search/layoffs",
            f"{RSSHUB_BASE}/twitter/search/tariffs",
        ],
    },
}

# 高影响力账户（RSS 格式）
INFLUENTIAL_ACCOUNTS = [
    {"name": "Sam Altman", "url": f"{RSSHUB_BASE}/twitter/user/sama"},
    {"name": "Karpathy", "url": f"{RSSHUB_BASE}/twitter/user/karpathy"},
    {"name": "LeCun", "url": f"{RSSHUB_BASE}/twitter/user/ylecun"},
    {"name": "Demis Hassabis", "url": f"{RSSHUB_BASE}/twitter/user/demishassabis"},
    {"name": "Elon Musk", "url": f"{RSSHUB_BASE}/twitter/user/elonmusk"},
    {"name": "Paul Graham", "url": f"{RSSHUB_BASE}/twitter/user/paulg"},
]


def fetch_rss(url, timeout=15):
    """获取 RSS 内容（带备用实例轮询）"""
    rsshub_urls = [url]
    if "rsshub" in url:
        for instance in RSSHUB_INSTANCES[1:]:
            backup_url = url.replace(RSSHUB_BASE, instance)
            rsshub_urls.append(backup_url)
    
    for try_url in rsshub_urls:
        try:
            req = urllib.request.Request(try_url, headers={
                "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36",
            })
            resp = urllib.request.urlopen(req, timeout=timeout)
            return resp.read().decode("utf-8")
        except Exception as e:
            print(f"Error fetching {try_url}: {e}", file=sys.stderr)
            continue
    
    return None


def parse_rss_items(xml_content):
    """解析 RSS 提取条目"""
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
            author = item.findtext("author", "")
            
            # 清理 HTML
            desc_clean = re.sub(r"<[^>]+>", "", desc).strip() if desc else ""
            
            items.append({
                "title": title,
                "url": link,
                "summary": desc_clean[:200] if desc_clean else "",
                "published_at": pub_date,
                "author": author,
            })
        return items
    except Exception as e:
        print(f"Error parsing RSS: {e}", file=sys.stderr)
        return []


def fetch_basket(basket_key, limit=10):
    """获取单个篮子的热点"""
    basket = BASKETS.get(basket_key)
    if not basket:
        return []
    
    all_items = []
    for query_url in basket["search_queries"]:
        xml = fetch_rss(query_url)
        items = parse_rss_items(xml)
        for item in items:
            item["basket"] = basket["name"]
            item["basket_key"] = basket_key
            item["kind"] = "x_hotspot"
        all_items.extend(items)
    
    return all_items[:limit]


def fetch_all_baskets(limit_per_basket=10, enforce_quota=True):
    """获取所有篮子热点，应用配额规则"""
    all_items = []
    
    for basket_key in BASKETS:
        items = fetch_basket(basket_key, limit_per_basket)
        all_items.extend(items)
        print(f"Fetched {len(items)} from {BASKETS[basket_key]['name']}", file=sys.stderr)
    
    # 应用 AI/科技 ≤40% 配额
    if enforce_quota:
        ai_items = [x for x in all_items if x["basket_key"] == "ai-tech"]
        non_ai_items = [x for x in all_items if x["basket_key"] != "ai-tech"]
        
        # 确保 AI/科技不超过 40%
        max_ai = int(len(all_items) * 0.4)
        if len(ai_items) > max_ai:
            ai_items = ai_items[:max_ai]
        
        all_items = ai_items + non_ai_items
    
    return all_items


def fetch_influential_accounts(limit_per_account=5):
    """获取高影响力账户的最新推文"""
    all_items = []
    
    for account in INFLUENTIAL_ACCOUNTS:
        xml = fetch_rss(account["url"])
        items = parse_rss_items(xml)
        for item in items[:limit_per_account]:
            item["source_account"] = account["name"]
            item["kind"] = "x_influencer"
        all_items.extend(items[:limit_per_account])
        print(f"Fetched {len(items[:limit_per_account])} from @{account['name']}", file=sys.stderr)
    
    return all_items


def main():
    parser = argparse.ArgumentParser(description="X/Twitter 热点雷达")
    parser.add_argument("--basket", default=None,
                        choices=list(BASKETS.keys()),
                        help="指定篮子，默认获取全部")
    parser.add_argument("--influencers", action="store_true",
                        help="获取高影响力账户推文")
    parser.add_argument("--limit", type=int, default=10,
                        help="每个篮子/账户的条目数")
    parser.add_argument("--enforce-quota", action="store_true", default=True,
                        help="应用 AI/科技 ≤40% 配额")
    parser.add_argument("--json", action="store_true",
                        help="JSON 格式输出")
    parser.add_argument("--out", default=None,
                        help="输出文件路径")
    args = parser.parse_args()

    items = []
    
    if args.influencers:
        items.extend(fetch_influential_accounts(args.limit))
    elif args.basket:
        items.extend(fetch_basket(args.basket, args.limit))
    else:
        items.extend(fetch_all_baskets(args.limit, args.enforce_quota))
    
    # 统计各篮子数量
    basket_counts = {}
    for item in items:
        basket = item.get("basket", item.get("source_account", "unknown"))
        basket_counts[basket] = basket_counts.get(basket, 0) + 1
    
    output_data = {
        "generated_at": dt.datetime.now(dt.timezone.utc).isoformat(),
        "basket": args.basket or "all",
        "influencers": args.influencers,
        "quota_enforced": args.enforce_quota,
        "basket_counts": basket_counts,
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
            basket = item.get("basket", item.get("source_account", ""))
            title = item.get("title", "")
            url = item.get("url", "")
            print(f"{i}. [{basket}] {title}")
            print(f"   {url}")


if __name__ == "__main__":
    main()