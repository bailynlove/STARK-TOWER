#!/usr/bin/env python3
import argparse
import datetime as dt
import email.utils
import json
import os
import socket
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
CONFIG = ROOT / "config" / "mcporter.json"
SUBSCRIPTIONS = ROOT.parent / "shared-context" / "paper-topic-subscriptions.json"
PROXY_HOST = "127.0.0.1"
PROXY_PORT = 7897


def now_utc():
    return dt.datetime.now(dt.timezone.utc)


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


def within_days(value, days):
    parsed = parse_date(value)
    if parsed is None:
        return True
    return parsed >= now_utc() - dt.timedelta(days=days)


def proxy_reachable(host, port, timeout=0.3):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except OSError:
        return False


def build_env():
    env = os.environ.copy()
    env["NO_PROXY"] = "127.0.0.1,localhost,::1"
    env["no_proxy"] = "127.0.0.1,localhost,::1"
    if not proxy_reachable(PROXY_HOST, PROXY_PORT):
        for key in (
            "http_proxy",
            "https_proxy",
            "all_proxy",
            "HTTP_PROXY",
            "HTTPS_PROXY",
            "ALL_PROXY",
        ):
            env.pop(key, None)
    return env


def load_subscriptions(path):
    with open(path, "r", encoding="utf-8") as fh:
        payload = json.load(fh)
    return payload.get("subscriptions", [])


def normalize_result(proc):
    stdout = (proc.stdout or "").strip()
    stderr = (proc.stderr or "").strip()
    text = "\n".join(part for part in (stdout, stderr) if part).lower()
    ok = proc.returncode == 0 and not text.startswith("error:") and "\nerror:" not in text
    return {
        "returncode": proc.returncode,
        "ok": ok,
        "stdout": stdout,
        "stderr": stderr,
    }


def call_arxiv(subscription, env, days_override=None):
    window_days = days_override or subscription.get("window_days") or 2
    date_from = (now_utc() - dt.timedelta(days=window_days)).date().isoformat()
    limit = subscription.get("limit", 6)
    categories = subscription.get("categories", [])
    args = [
        "mcporter",
        "call",
        "arxiv.search_papers",
        f"query:{subscription['query']}",
        f"max_results:{limit}",
        f"categories:{json.dumps(categories, ensure_ascii=False, separators=(',', ':'))}",
        f"date_from:{date_from}",
        "--config",
        str(CONFIG),
    ]
    try:
        proc = subprocess.run(
            args,
            env=env,
            text=True,
            capture_output=True,
            timeout=90,
        )
    except subprocess.TimeoutExpired as exc:
        return {
            "subscription_id": subscription["id"],
            "label": subscription["label"],
            "window_days": window_days,
            "ok": False,
            "items": [],
            "error": "timeout",
            "stdout": (exc.stdout or "").strip() if isinstance(exc.stdout, str) else "",
            "stderr": (exc.stderr or "").strip() if isinstance(exc.stderr, str) else "",
        }

    result = normalize_result(proc)
    if not result["ok"]:
        return {
            "subscription_id": subscription["id"],
            "label": subscription["label"],
            "window_days": window_days,
            "ok": False,
            "items": [],
            "error": result["stderr"] or result["stdout"] or "mcporter call failed",
            "stdout": result["stdout"],
            "stderr": result["stderr"],
        }

    try:
        payload = json.loads(result["stdout"])
    except json.JSONDecodeError:
        return {
            "subscription_id": subscription["id"],
            "label": subscription["label"],
            "window_days": window_days,
            "ok": False,
            "items": [],
            "error": "invalid-json",
            "stdout": result["stdout"],
            "stderr": result["stderr"],
        }

    items = []
    for item in payload.get("papers", []):
        published = item.get("published") or item.get("updated") or ""
        if within_days(published, window_days):
            items.append(
                {
                    "kind": "arxiv",
                    "subscription_id": subscription["id"],
                    "subscription_label": subscription["label"],
                    "window_days": window_days,
                    "title": item.get("title", "").strip(),
                    "url": item.get("pdf_url") or item.get("entry_id") or item.get("arxiv_url") or "",
                    "published_at": published,
                    "summary": (item.get("summary") or "").strip(),
                    "authors": item.get("authors") or [],
                    "categories": item.get("categories") or categories,
                }
            )
    return {
        "subscription_id": subscription["id"],
        "label": subscription["label"],
        "window_days": window_days,
        "ok": True,
        "items": items,
        "count": len(items),
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--subscriptions", default=str(SUBSCRIPTIONS))
    parser.add_argument("--subscription-id", action="append", default=[])
    parser.add_argument("--enabled-only", action="store_true", default=True)
    parser.add_argument("--window-days", type=int)
    parser.add_argument("--out")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()

    wanted = set(args.subscription_id or [])
    subscriptions = []
    for sub in load_subscriptions(args.subscriptions):
        if sub.get("source") != "arxiv":
            continue
        if args.enabled_only and not sub.get("enabled"):
            continue
        if wanted and sub.get("id") not in wanted:
            continue
        subscriptions.append(sub)

    env = build_env()
    results = [call_arxiv(sub, env, days_override=args.window_days) for sub in subscriptions]
    payload = {
        "generated_at": now_utc().isoformat(),
        "config": str(CONFIG),
        "subscriptions_path": str(Path(args.subscriptions).resolve()),
        "count": sum(result.get("count", 0) for result in results if result.get("ok")),
        "results": results,
    }

    if args.out:
        with open(args.out, "w", encoding="utf-8") as fh:
            json.dump(payload, fh, ensure_ascii=False, indent=2)
            fh.write("\n")
    if args.json or not args.out:
        json.dump(payload, sys.stdout, ensure_ascii=False, indent=2)
        sys.stdout.write("\n")


if __name__ == "__main__":
    main()
