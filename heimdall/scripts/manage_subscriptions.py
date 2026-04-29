#!/usr/bin/env python3
import argparse
import datetime as dt
import json
import os
import sys


DEFAULT_PATH = os.path.join(
    os.path.dirname(__file__),
    "..",
    "..",
    "shared-context",
    "paper-topic-subscriptions.json",
)


def load_payload(path):
    if os.path.exists(path):
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    return {
        "version": 1,
        "updated_at": "",
        "default_window_days": 2,
        "subscriptions": [],
    }


def save_payload(path, payload):
    payload["updated_at"] = dt.datetime.now(dt.timezone.utc).astimezone().isoformat()
    with open(path, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=2)
        f.write("\n")


def normalize_categories(raw):
    if not raw:
        return []
    return [part.strip() for part in raw.split(",") if part.strip()]


def list_subscriptions(payload):
    json.dump(payload, sys.stdout, ensure_ascii=False, indent=2)
    sys.stdout.write("\n")


def upsert_subscription(payload, args):
    subscriptions = payload.setdefault("subscriptions", [])
    record = None
    for sub in subscriptions:
        if sub.get("id") == args.id:
            record = sub
            break
    if record is None:
        record = {"id": args.id}
        subscriptions.append(record)
    record.update(
        {
            "label": args.label,
            "enabled": not args.disabled,
            "source": args.source,
            "window_days": args.window_days,
            "limit": args.limit,
            "query": args.query,
            "categories": normalize_categories(args.categories),
            "delivery_slot": args.delivery_slot,
            "owner": args.owner,
        }
    )


def disable_subscription(payload, args):
    for sub in payload.get("subscriptions", []):
        if sub.get("id") == args.id:
            sub["enabled"] = False
            return
    raise SystemExit(f"Subscription not found: {args.id}")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--path", default=DEFAULT_PATH)
    subparsers = parser.add_subparsers(dest="command", required=True)

    subparsers.add_parser("list")

    upsert = subparsers.add_parser("upsert")
    upsert.add_argument("--id", required=True)
    upsert.add_argument("--label", required=True)
    upsert.add_argument("--query", required=True)
    upsert.add_argument("--categories", default="")
    upsert.add_argument("--limit", type=int, default=6)
    upsert.add_argument("--window-days", type=int, default=2)
    upsert.add_argument("--delivery-slot", default="noon")
    upsert.add_argument("--owner", default="bailynlove")
    upsert.add_argument("--source", default="arxiv")
    upsert.add_argument("--disabled", action="store_true")

    disable = subparsers.add_parser("disable")
    disable.add_argument("--id", required=True)

    args = parser.parse_args()
    path = os.path.abspath(args.path)
    payload = load_payload(path)

    if args.command == "list":
        list_subscriptions(payload)
        return
    if args.command == "upsert":
        upsert_subscription(payload, args)
        save_payload(path, payload)
        list_subscriptions(payload)
        return
    if args.command == "disable":
        disable_subscription(payload, args)
        save_payload(path, payload)
        list_subscriptions(payload)
        return
    raise SystemExit(f"Unknown command: {args.command}")


if __name__ == "__main__":
    main()
