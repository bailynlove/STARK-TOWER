#!/usr/bin/env python3
import argparse
import datetime as dt
import json
import math
import os
import sys


def load_json(path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def flatten(paths):
    items = []
    for path in paths:
        if not os.path.exists(path):
            continue
        payload = load_json(path)
        items.extend(payload.get("items", []))
    return items


def recency_bonus(published_at):
    if not published_at:
        return 0.4
    try:
        parsed = dt.datetime.fromisoformat(published_at.replace("Z", "+00:00"))
    except Exception:
        return 0.4
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=dt.timezone.utc)
    age_hours = max((dt.datetime.now(dt.timezone.utc) - parsed.astimezone(dt.timezone.utc)).total_seconds() / 3600, 0)
    if age_hours <= 6:
        return 2.0
    if age_hours <= 12:
        return 1.6
    if age_hours <= 24:
        return 1.2
    if age_hours <= 48:
        return 0.8
    return 0.3


def score_item(item, rubric):
    score = rubric["source_weights"].get(item.get("kind", ""), 1.0)
    score += rubric["category_weights"].get(item.get("category", ""), 0.8)
    score += recency_bonus(item.get("published_at", ""))
    haystack = f"{item.get('title', '')} {item.get('summary', '')}".lower()
    for keyword, boost in rubric["keyword_boosts"].items():
        if keyword.lower() in haystack:
            score += boost
    if item.get("stars"):
        score += min(math.log(max(item["stars"], 1), 10), 1.2)
    
    # HuggingFace downloads/likes bonus
    if item.get("downloads"):
        score += min(math.log(max(item["downloads"], 1), 10), 1.5)
    if item.get("likes"):
        score += min(math.log(max(item["likes"], 1), 10), 0.8)
    
    # HackerNews score (upvotes) bonus
    if item.get("score") and item.get("kind") == "hackernews":
        score += min(math.log(max(item["score"], 1), 10), 1.2)
    
    return round(score, 2)


def stars_for(score, thresholds):
    for star in ("5", "4", "3", "2", "1"):
        if score >= thresholds[star]:
            return int(star)
    return 1


def rewrite_points(item):
    return [
        f"聚焦 {item.get('title', '').strip()} 的核心变化，不要只转述标题。",
        "明确这条信号对 AI agent / coding / research workflow 的影响边界。",
        "若证据不足，只写趋势，不写确定性结论。"
    ]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--rss")
    parser.add_argument("--github")
    parser.add_argument("--arxiv")
    parser.add_argument("--huggingface")
    parser.add_argument("--hackernews")  # NEW: HN top stories AI filtered
    parser.add_argument("--platforms")   # NEW: Platform hotlists
    parser.add_argument("--x-hotspots")  # NEW: X/Twitter 5-basket radar
    parser.add_argument("--rubric", default=os.path.join(os.path.dirname(__file__), "..", "pipeline", "scoring.json"))
    parser.add_argument("--max-total", type=int, default=50)
    parser.add_argument("--out")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()

    items = flatten([p for p in [
        args.rss, args.github, args.arxiv, args.huggingface,
        args.hackernews, args.platforms, args.x_hotspots
    ] if p])
    rubric = load_json(os.path.abspath(args.rubric))
    enriched = []
    for item in items:
        score = score_item(item, rubric)
        stars = stars_for(score, rubric["star_thresholds"])
        urgency = "P0" if stars == 5 else "P1" if stars == 4 else "P2" if stars == 3 else "noise"
        enriched.append(
            {
                **item,
                "score": score,
                "stars": stars,
                "urgency": urgency,
                "rewrite_points": rewrite_points(item),
            }
        )
    dedup = {}
    for item in enriched:
        dedup[item["url"]] = item
    
    # 多样性配额：确保每个 kind 都有入选
    all_items = list(dedup.values())
    kind_quota = {
        "github": 20,
        "arxiv": 10,
        "huggingface_model": 5,
        "huggingface_paper": 5,
        "hackernews": 5,
        "rss": 5,
    }
    
    # 按评分排序后，按配额选取
    by_kind = {}
    for item in all_items:
        kind = item.get("kind", "unknown")
        if kind not in by_kind:
            by_kind[kind] = []
        by_kind[kind].append(item)
    
    # 对每个 kind 按评分排序
    for kind in by_kind:
        by_kind[kind].sort(key=lambda x: (-x["stars"], -x["score"]))
    
    # 按配额选取
    selected = []
    for kind, quota in kind_quota.items():
        if kind in by_kind:
            selected.extend(by_kind[kind][:quota])
    
    # 补充剩余名额（从所有条目中按评分选取）
    remaining = args.max_total - len(selected)
    if remaining > 0:
        # 排除已选条目
        selected_urls = set(i["url"] for i in selected)
        leftover = [i for i in all_items if i["url"] not in selected_urls]
        leftover.sort(key=lambda x: (-x["stars"], -x["score"]))
        selected.extend(leftover[:remaining])
    
    # 最终按评分排序
    sorted_items = sorted(selected, key=lambda item: (-item["stars"], -item["score"]))[: args.max_total]
    output = {"generated_at": dt.datetime.now(dt.timezone.utc).isoformat(), "count": len(sorted_items), "items": sorted_items}
    if args.out:
        with open(args.out, "w", encoding="utf-8") as f:
            json.dump(output, f, ensure_ascii=False, indent=2)
    if args.json or not args.out:
        json.dump(output, sys.stdout, ensure_ascii=False, indent=2)
        sys.stdout.write("\n")


if __name__ == "__main__":
    main()
