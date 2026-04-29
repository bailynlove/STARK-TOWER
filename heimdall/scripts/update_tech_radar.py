#!/usr/bin/env python3
import argparse
import datetime as dt
import json
import os
import sys


def load_json(path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--digest", required=True)
    parser.add_argument("--radar", default=os.path.join(os.path.dirname(__file__), "..", "..", "shared-context", "tech-radar.json"))
    parser.add_argument("--min-stars", type=int, default=4)
    parser.add_argument("--out")
    args = parser.parse_args()

    digest = load_json(os.path.abspath(args.digest))
    radar_path = os.path.abspath(args.radar)
    radar = load_json(radar_path) if os.path.exists(radar_path) else {"version": 1, "items": []}
    index = {item.get("url"): item for item in radar.get("items", [])}
    for item in digest.get("items", []):
        if item.get("stars", 0) < args.min_stars:
            continue
        index[item["url"]] = {
            "id": item["url"],
            "title": item["title"],
            "url": item["url"],
            "kind": item.get("kind", ""),
            "category": item.get("category", ""),
            "stars": item.get("stars", 0),
            "urgency": item.get("urgency", "P2"),
            "source_label": item.get("source_label", ""),
            "why_it_matters": item.get("summary", "")[:500],
            "suggested_owner": "Jarvis",
            "status": "new",
            "updated_at": dt.datetime.now(dt.timezone.utc).isoformat(),
            "rewrite_points": item.get("rewrite_points", []),
        }
    radar["updated_at"] = dt.datetime.now(dt.timezone.utc).isoformat()
    radar["items"] = sorted(index.values(), key=lambda item: (item.get("stars", 0), item.get("updated_at", "")), reverse=True)
    out_path = os.path.abspath(args.out or radar_path)
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(radar, f, ensure_ascii=False, indent=2)
    json.dump(radar, sys.stdout, ensure_ascii=False, indent=2)
    sys.stdout.write("\n")


if __name__ == "__main__":
    main()
