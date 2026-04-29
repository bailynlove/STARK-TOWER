#!/usr/bin/env python3
import argparse
import concurrent.futures
import datetime as dt
import email.utils
import json
import os
import sys
import urllib.request
import xml.etree.ElementTree as ET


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


def text_of(elem, *names):
    for name in names:
        found = elem.find(name)
        if found is not None and found.text:
            return found.text.strip()
    return ""


def link_of(elem):
    link = elem.find("link")
    if link is None:
        return ""
    href = link.attrib.get("href")
    if href:
        return href.strip()
    if link.text:
        return link.text.strip()
    return ""


def fetch_feed(source, cutoff, timeout):
    req = urllib.request.Request(
        source["url"],
        headers={"User-Agent": "openclaw-heimdall/1.0 (+rss)"},
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        payload = resp.read()
    root = ET.fromstring(payload)
    items = []
    entries = root.findall(".//item")
    if not entries:
        entries = root.findall("{http://www.w3.org/2005/Atom}entry")
    for entry in entries:
        title = text_of(entry, "title", "{http://www.w3.org/2005/Atom}title")
        link = link_of(entry)
        published_raw = text_of(
            entry,
            "pubDate",
            "published",
            "updated",
            "{http://www.w3.org/2005/Atom}published",
            "{http://www.w3.org/2005/Atom}updated",
        )
        published = parse_date(published_raw)
        if cutoff and published and published < cutoff:
            continue
        summary = text_of(
            entry,
            "description",
            "summary",
            "{http://www.w3.org/2005/Atom}summary",
        )
        if not title or not link:
            continue
        items.append(
            {
                "kind": "rss",
                "source_id": source["id"],
                "source_label": source["label"],
                "category": source["category"],
                "title": title,
                "url": link,
                "published_at": published.isoformat() if published else "",
                "summary": summary[:1000],
            }
        )
    return items


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--sources", default=os.path.join(os.path.dirname(__file__), "..", "pipeline", "rss_sources.json"))
    parser.add_argument("--days", type=int, default=2)
    parser.add_argument("--limit", type=int, default=120)
    parser.add_argument("--category", default="all")
    parser.add_argument("--timeout", type=int, default=12)
    parser.add_argument("--out")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()

    sources = load_json(os.path.abspath(args.sources))
    if args.category != "all":
        sources = [s for s in sources if s["category"] == args.category]
    cutoff = dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=args.days)
    items = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=12) as pool:
        futures = [pool.submit(fetch_feed, source, cutoff, args.timeout) for source in sources]
        for future in concurrent.futures.as_completed(futures):
            try:
                items.extend(future.result())
            except Exception:
                continue
    dedup = {}
    for item in items:
        dedup[item["url"]] = item
    sorted_items = sorted(
        dedup.values(),
        key=lambda item: item.get("published_at", ""),
        reverse=True,
    )[: args.limit]
    output = {"generated_at": dt.datetime.now(dt.timezone.utc).isoformat(), "count": len(sorted_items), "items": sorted_items}
    if args.out:
        with open(args.out, "w", encoding="utf-8") as f:
            json.dump(output, f, ensure_ascii=False, indent=2)
    if args.json or not args.out:
        json.dump(output, sys.stdout, ensure_ascii=False, indent=2)
        sys.stdout.write("\n")


if __name__ == "__main__":
    main()
