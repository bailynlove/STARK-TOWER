#!/usr/bin/env python3
import argparse
import datetime as dt
import email.utils
import json
import os
import sys
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET


ATOM = "{http://www.w3.org/2005/Atom}"


def load_json(path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def parse_date(value):
    if not value:
        return None
    value = value.strip()
    for parser in (
        lambda v: email.utils.parsedate_to_datetime(v),
        lambda v: dt.datetime.fromisoformat(v.replace("Z", "+00:00")),
    ):
        try:
            parsed = parser(value)
            if parsed.tzinfo is None:
                parsed = parsed.replace(tzinfo=dt.timezone.utc)
            return parsed.astimezone(dt.timezone.utc)
        except Exception:
            continue
    return None


def fetch_api(query, limit):
    url = "http://export.arxiv.org/api/query?" + urllib.parse.urlencode(
        {
            "search_query": query,
            "start": 0,
            "max_results": limit,
            "sortBy": "lastUpdatedDate",
            "sortOrder": "descending",
        }
    )
    req = urllib.request.Request(url, headers={"User-Agent": "openclaw-heimdall/1.0 (+arxiv)"})
    with urllib.request.urlopen(req, timeout=20) as resp:
        return resp.read()


def fetch_rss(category):
    url = f"http://export.arxiv.org/rss/{category}"
    req = urllib.request.Request(url, headers={"User-Agent": "openclaw-heimdall/1.0 (+arxiv-rss)"})
    with urllib.request.urlopen(req, timeout=20) as resp:
        return resp.read()


def parse_entries(raw, mode, source):
    root = ET.fromstring(raw)
    items = []
    if mode == "api":
        for entry in root.findall(f"{ATOM}entry"):
            item_id = entry.findtext(f"{ATOM}id", "")
            title = (entry.findtext(f"{ATOM}title", "") or "").strip().replace("\n", " ")
            summary = (entry.findtext(f"{ATOM}summary", "") or "").strip().replace("\n", " ")
            published = entry.findtext(f"{ATOM}published", "")
            authors = [a.findtext(f"{ATOM}name", "") for a in entry.findall(f"{ATOM}author")]
            items.append(
                {
                    "kind": "arxiv",
                    "source_id": source["id"],
                    "source_label": source["label"],
                    "category": source["category"],
                    "subscription_id": source.get("subscription_id", ""),
                    "window_days": source.get("window_days"),
                    "title": title,
                    "url": item_id,
                    "published_at": published,
                    "summary": summary[:1200],
                    "authors": authors,
                }
            )
    else:
        for entry in root.findall(".//item"):
            title = (entry.findtext("title", "") or "").strip()
            link = (entry.findtext("link", "") or "").strip()
            published = (entry.findtext("pubDate", "") or "").strip()
            summary = (entry.findtext("description", "") or "").strip()
            if title and link:
                parsed = parse_date(published)
                items.append(
                    {
                        "kind": "arxiv",
                        "source_id": source["id"],
                        "source_label": source["label"],
                        "category": source["category"],
                        "subscription_id": source.get("subscription_id", ""),
                        "window_days": source.get("window_days"),
                        "title": title,
                        "url": link,
                        "published_at": parsed.isoformat() if parsed else published,
                        "summary": summary[:1200],
                        "authors": [],
                    }
                )
    return items


def within_days(value, days):
    if not value:
        return True
    parsed = parse_date(value)
    if parsed is None:
        return True
    cutoff = dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=days)
    return parsed.astimezone(dt.timezone.utc) >= cutoff


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--watchlist", default=os.path.join(os.path.dirname(__file__), "..", "pipeline", "arxiv_watchlist.json"))
    parser.add_argument("--subscriptions", default=os.path.join(os.path.dirname(__file__), "..", "..", "shared-context", "paper-topic-subscriptions.json"))
    parser.add_argument("--include-subscriptions", action="store_true")
    parser.add_argument("--days", type=int, default=2)
    parser.add_argument("--window-days", type=int, dest="days")
    parser.add_argument("--limit", type=int, default=120)
    parser.add_argument("--out")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()

    watchlist = load_json(os.path.abspath(args.watchlist))
    if args.include_subscriptions:
        subs = load_json(os.path.abspath(args.subscriptions)).get("subscriptions", [])
        for sub in subs:
            if sub.get("enabled"):
                watchlist.append(
                    {
                        "id": f"sub-{sub['id']}",
                        "category": "subscription",
                        "label": f"Subscription: {sub['label']}",
                        "mode": "api",
                        "subscription_id": sub["id"],
                        "window_days": sub.get("window_days", args.days),
                        "query": sub["query"],
                        "limit": sub.get("limit", 6),
                    }
                )

    items = []
    for source in watchlist:
        try:
            raw = fetch_rss(source["query"]) if source["mode"] == "rss" else fetch_api(source["query"], source.get("limit", 6))
            items.extend(parse_entries(raw, source["mode"], source))
        except Exception:
            continue

    dedup = {}
    for item in items:
        window_days = item.get("window_days") or args.days
        if within_days(item.get("published_at", ""), window_days):
            dedup[item["url"]] = item
    sorted_items = sorted(dedup.values(), key=lambda item: item.get("published_at", ""), reverse=True)[: args.limit]
    output = {"generated_at": dt.datetime.now(dt.timezone.utc).isoformat(), "count": len(sorted_items), "items": sorted_items}
    if args.out:
        with open(args.out, "w", encoding="utf-8") as f:
            json.dump(output, f, ensure_ascii=False, indent=2)
    if args.json or not args.out:
        json.dump(output, sys.stdout, ensure_ascii=False, indent=2)
        sys.stdout.write("\n")


if __name__ == "__main__":
    main()
