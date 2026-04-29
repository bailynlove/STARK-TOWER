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
    "heimdall-feedback.json",
)


def now_iso():
    return dt.datetime.now(dt.timezone.utc).astimezone().isoformat()


def load_payload(path):
    if os.path.exists(path):
        with open(path, "r", encoding="utf-8") as fh:
            return json.load(fh)
    return {
        "version": 1,
        "updated_at": now_iso(),
        "style_reference_path": "",
        "active_adjustments": [],
        "recent_user_feedback": [],
        "recent_self_reviews": [],
    }


def save_payload(path, payload):
    payload["updated_at"] = now_iso()
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(payload, fh, ensure_ascii=False, indent=2)
        fh.write("\n")


def trim(items, max_items=20):
    if len(items) > max_items:
        del items[:-max_items]


def add_unique_adjustment(payload, text):
    if not text:
        return
    items = payload.setdefault("active_adjustments", [])
    if text not in items:
        items.append(text)
    trim(items, 20)


def show(payload):
    json.dump(payload, sys.stdout, ensure_ascii=False, indent=2)
    sys.stdout.write("\n")


def add_user_feedback(payload, args):
    entry = {
        "ts": now_iso(),
        "source": args.source,
        "summary": args.summary,
        "adjustment": args.adjustment,
        "report_path": args.report_path,
        "rating": args.rating,
    }
    items = payload.setdefault("recent_user_feedback", [])
    items.append(entry)
    trim(items)
    add_unique_adjustment(payload, args.adjustment)


def add_self_review(payload, args):
    entry = {
        "ts": now_iso(),
        "report_type": args.report_type,
        "summary": args.summary,
        "keep": args.keep,
        "change_next": args.change_next,
        "report_path": args.report_path,
        "mcp_status": args.mcp_status,
    }
    items = payload.setdefault("recent_self_reviews", [])
    items.append(entry)
    trim(items)
    add_unique_adjustment(payload, args.change_next)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--path", default=DEFAULT_PATH)
    subparsers = parser.add_subparsers(dest="command", required=True)

    subparsers.add_parser("show")

    user_feedback = subparsers.add_parser("user-feedback")
    user_feedback.add_argument("--summary", required=True)
    user_feedback.add_argument("--adjustment", default="")
    user_feedback.add_argument("--report-path", default="")
    user_feedback.add_argument("--rating", default="")
    user_feedback.add_argument("--source", default="user")

    self_review = subparsers.add_parser("self-review")
    self_review.add_argument("--report-type", required=True)
    self_review.add_argument("--summary", "--notes", dest="summary", required=True)
    self_review.add_argument("--keep", default="")
    self_review.add_argument("--change-next", default="")
    self_review.add_argument("--report-path", default="")
    self_review.add_argument("--mcp-status", default="")

    args = parser.parse_args()
    path = os.path.abspath(args.path)
    payload = load_payload(path)

    if args.command == "show":
        show(payload)
        return
    if args.command == "user-feedback":
        add_user_feedback(payload, args)
        save_payload(path, payload)
        show(payload)
        return
    if args.command == "self-review":
        add_self_review(payload, args)
        save_payload(path, payload)
        show(payload)
        return
    raise SystemExit(f"Unknown command: {args.command}")


if __name__ == "__main__":
    main()
