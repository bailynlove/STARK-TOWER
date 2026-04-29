#!/usr/bin/env python3
import argparse
import datetime as dt
import json
import os
import sys
import urllib.parse
import urllib.request


TOKEN_FILE = "~/.github_token"  # Place your GitHub token path here


def load_json(path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def token():
    if os.environ.get("GITHUB_PERSONAL_ACCESS_TOKEN"):
        return os.environ["GITHUB_PERSONAL_ACCESS_TOKEN"]
    if os.path.exists(TOKEN_FILE):
        with open(TOKEN_FILE, "r", encoding="utf-8") as f:
            return f.read().strip()
    raise SystemExit("Missing GitHub token")


def search(query, per_page):
    url = "https://api.github.com/search/repositories?" + urllib.parse.urlencode(
        {"q": query, "sort": "updated", "order": "desc", "per_page": per_page}
    )
    req = urllib.request.Request(
        url,
        headers={
            "Authorization": f"Bearer {token()}",
            "Accept": "application/vnd.github+json",
            "User-Agent": "openclaw-heimdall/1.0 (+github)",
        },
    )
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8"))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--watchlist", default=os.path.join(os.path.dirname(__file__), "..", "pipeline", "github_watchlist.json"))
    parser.add_argument("--days", type=int, default=2)
    parser.add_argument("--limit", type=int, default=120)
    parser.add_argument("--out")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()

    cutoff = (dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=args.days)).date().isoformat()
    items = []
    for entry in load_json(os.path.abspath(args.watchlist)):
        query = entry["query"]
        if "pushed:" not in query:
            query = f"{query} pushed:>={cutoff}"
        try:
            payload = search(query, entry.get("limit", 6))
        except Exception:
            continue
        for repo in payload.get("items", []):
            items.append(
                {
                    "kind": "github",
                    "source_id": entry["id"],
                    "source_label": entry["label"],
                    "category": entry["category"],
                    "title": repo["full_name"],
                    "url": repo["html_url"],
                    "published_at": repo.get("pushed_at", ""),
                    "summary": repo.get("description") or "",
                    "language": repo.get("language") or "",
                    "stars": repo.get("stargazers_count", 0),
                }
            )
    dedup = {}
    for item in items:
        dedup[item["url"]] = item
    sorted_items = sorted(
        dedup.values(),
        key=lambda item: (item.get("published_at", ""), item.get("stars", 0)),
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
