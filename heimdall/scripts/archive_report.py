#!/usr/bin/env python3
import argparse
import datetime as dt
import os
import re
import sys
from zoneinfo import ZoneInfo


DEFAULT_OUTPUT_DIR = (
    "/Users/bailynlove/Library/Mobile Documents/"
    "iCloud~md~obsidian/Documents/JarvisProject/4-Archives/STARKS/DailyPaper"
)
DEFAULT_TZ = "Asia/Shanghai"


def parse_args():
    parser = argparse.ArgumentParser(
        description="Write a Heimdall report to the DailyPaper archive."
    )
    parser.add_argument("--slot", help="HHMM archive slot, for example 0830 or 2000.")
    parser.add_argument(
        "--timestamp",
        help="Explicit local timestamp. Accepts YYYY-MM-DD-HHMM or ISO-8601.",
    )
    parser.add_argument(
        "--report-type",
        default="report",
        help="Short label such as morning-brief, noon-paper, or radar-refresh.",
    )
    parser.add_argument(
        "--output-dir",
        default=DEFAULT_OUTPUT_DIR,
        help="Destination directory for the markdown note.",
    )
    parser.add_argument(
        "--stdin",
        action="store_true",
        help="Read report body from stdin. This is the default if no --input is set.",
    )
    parser.add_argument(
        "--input",
        help="Path to a markdown/text file that contains the final report body.",
    )
    parser.add_argument(
        "--file",
        dest="input",
        help="Alias for --input.",
    )
    parser.add_argument(
        "--overwrite",
        action="store_true",
        help="Overwrite an existing note with the same timestamp.",
    )
    return parser.parse_args()


def resolve_timestamp(args):
    tz = ZoneInfo(DEFAULT_TZ)
    if args.timestamp:
        raw = args.timestamp.strip()
        if re.fullmatch(r"\d{4}-\d{2}-\d{2}-\d{4}", raw):
            return dt.datetime.strptime(raw, "%Y-%m-%d-%H%M").replace(tzinfo=tz)
        parsed = dt.datetime.fromisoformat(raw)
        if parsed.tzinfo is None:
            return parsed.replace(tzinfo=tz)
        return parsed.astimezone(tz)
    now = dt.datetime.now(tz)
    if args.slot:
        if not re.fullmatch(r"\d{4}", args.slot):
            raise SystemExit("--slot must use HHMM, for example 0830.")
        hour = int(args.slot[:2])
        minute = int(args.slot[2:])
        return now.replace(hour=hour, minute=minute, second=0, microsecond=0)
    return now.replace(second=0, microsecond=0)


def load_body(args):
    if args.input:
        with open(args.input, "r", encoding="utf-8") as fh:
            body = fh.read()
    else:
        body = sys.stdin.read()
    body = body.strip()
    if not body:
        raise SystemExit("Report body is empty. Provide --input or pipe stdin.")
    return body


def build_document(stamp, report_type, body):
    generated_at = dt.datetime.now(ZoneInfo(DEFAULT_TZ)).isoformat(timespec="minutes")
    if body.startswith("---\n") or body.startswith("# "):
        return body + "\n"
    header = [
        f"# {stamp}",
        "",
        f"- Agent: Heimdall",
        f"- Report Type: {report_type}",
        f"- Generated At: {generated_at}",
        "",
    ]
    return "\n".join(header) + body + "\n"


def main():
    args = parse_args()
    body = load_body(args)
    stamp_dt = resolve_timestamp(args)
    stamp = stamp_dt.strftime("%Y-%m-%d-%H%M")
    output_dir = os.path.abspath(args.output_dir)
    os.makedirs(output_dir, exist_ok=True)
    output_path = os.path.join(output_dir, f"{stamp}.md")
    if os.path.exists(output_path) and not args.overwrite:
        raise SystemExit(
            f"Archive already exists: {output_path}. Re-run with --overwrite if needed."
        )
    document = build_document(stamp, args.report_type, body)
    with open(output_path, "w", encoding="utf-8") as fh:
        fh.write(document)
    sys.stdout.write(output_path + "\n")


if __name__ == "__main__":
    main()
