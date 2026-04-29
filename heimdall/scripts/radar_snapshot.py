#!/usr/bin/env python3
import argparse
import json
import os
import sys
from collections import Counter
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_DIGEST = ROOT / "cache" / "prefetch" / "digest.json"
DEFAULT_RADAR = ROOT.parent / "shared-context" / "tech-radar.json"


def load_json(path):
    with open(path, "r", encoding="utf-8") as fh:
        return json.load(fh)


def top_digest_items(items, limit):
    ranked = sorted(
        items,
        key=lambda item: (
            item.get("stars", 0),
            item.get("score", 0),
            item.get("published_at", ""),
        ),
        reverse=True,
    )
    picked = []
    seen = set()
    for item in ranked:
        marker = item.get("url") or item.get("title")
        if marker in seen:
            continue
        seen.add(marker)
        picked.append(
            {
                "title": item.get("title", ""),
                "url": item.get("url", ""),
                "kind": item.get("kind", ""),
                "source_label": item.get("source_label", ""),
                "stars": item.get("stars", 0),
                "urgency": item.get("urgency", ""),
                "published_at": item.get("published_at", ""),
                "summary": (item.get("summary") or "")[:280],
            }
        )
        if len(picked) >= limit:
            break
    return picked


def top_trends(trends, limit):
    ranked = sorted(
        trends,
        key=lambda item: (item.get("stars", 0), item.get("first_observed", "")),
        reverse=True,
    )
    return [
        {
            "title": item.get("title", ""),
            "stars": item.get("stars", 0),
            "urgency": item.get("urgency", ""),
            "suggested_owner": item.get("suggested_owner", ""),
            "pattern_summary": (item.get("pattern_summary") or "")[:260],
            "action_required": (item.get("action_required") or "")[:200],
        }
        for item in ranked[:limit]
    ]


def top_radar_items(items, limit):
    ranked = sorted(
        items,
        key=lambda item: (item.get("stars", 0), item.get("updated_at", "")),
        reverse=True,
    )
    return [
        {
            "title": item.get("title", ""),
            "url": item.get("url", ""),
            "source_label": item.get("source_label", ""),
            "stars": item.get("stars", 0),
            "urgency": item.get("urgency", ""),
            "suggested_owner": item.get("suggested_owner", ""),
            "why_it_matters": (item.get("why_it_matters") or "")[:220],
        }
        for item in ranked[:limit]
    ]


def build_summary(digest, radar, digest_limit, trend_limit, radar_limit):
    digest_items = digest.get("items", [])
    radar_trends = radar.get("trends", [])
    radar_items = radar.get("items", [])
    category_counter = Counter(item.get("kind", "unknown") for item in digest_items)
    urgency_counter = Counter(item.get("urgency", "unknown") for item in digest_items)
    return {
        "generated_from": {
            "digest": str(DEFAULT_DIGEST),
            "tech_radar": str(DEFAULT_RADAR),
        },
        "digest_generated_at": digest.get("generated_at"),
        "tech_radar_updated_at": radar.get("updated_at"),
        "counts": {
            "digest_items": len(digest_items),
            "radar_trends": len(radar_trends),
            "radar_items": len(radar_items),
        },
        "digest_breakdown": {
            "by_kind": dict(category_counter),
            "by_urgency": dict(urgency_counter),
        },
        "top_digest_items": top_digest_items(digest_items, digest_limit),
        "top_trends": top_trends(radar_trends, trend_limit),
        "top_radar_items": top_radar_items(radar_items, radar_limit),
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--digest", default=str(DEFAULT_DIGEST))
    parser.add_argument("--tech-radar", default=str(DEFAULT_RADAR))
    parser.add_argument("--digest-limit", type=int, default=8)
    parser.add_argument("--trend-limit", type=int, default=5)
    parser.add_argument("--radar-limit", type=int, default=8)
    parser.add_argument("--out")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()

    digest = load_json(os.path.abspath(args.digest))
    radar = load_json(os.path.abspath(args.tech_radar))
    payload = build_summary(
        digest,
        radar,
        args.digest_limit,
        args.trend_limit,
        args.radar_limit,
    )

    if args.out:
        with open(args.out, "w", encoding="utf-8") as fh:
            json.dump(payload, fh, ensure_ascii=False, indent=2)
            fh.write("\n")
    if args.json or not args.out:
        json.dump(payload, sys.stdout, ensure_ascii=False, indent=2)
        sys.stdout.write("\n")


if __name__ == "__main__":
    main()
