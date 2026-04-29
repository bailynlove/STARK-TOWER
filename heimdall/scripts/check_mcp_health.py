#!/usr/bin/env python3
import datetime as dt
import json
import os
import socket
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
CONFIG = ROOT / "config" / "mcporter.json"
CACHE_PATH = ROOT / "cache" / "prefetch" / "mcp-health.json"
PROXY_HOST = "127.0.0.1"
PROXY_PORT = 7897


def now_iso():
    return dt.datetime.now(dt.timezone.utc).astimezone().isoformat()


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


def run_command(args, env):
    try:
        proc = subprocess.run(
            args,
            env=env,
            text=True,
            capture_output=True,
            timeout=60,
        )
        return {
            "args": args,
            "returncode": proc.returncode,
            "stdout": proc.stdout.strip()[:4000],
            "stderr": proc.stderr.strip()[:4000],
            "ok": proc.returncode == 0,
            "timed_out": False,
        }
    except subprocess.TimeoutExpired as exc:
        return {
            "args": args,
            "returncode": 124,
            "stdout": (exc.stdout or "").strip()[:4000] if isinstance(exc.stdout, str) else "",
            "stderr": (exc.stderr or "").strip()[:4000] if isinstance(exc.stderr, str) else "",
            "ok": False,
            "timed_out": True,
            "error": "timeout",
        }
    except Exception as exc:
        return {
            "args": args,
            "returncode": 1,
            "stdout": "",
            "stderr": str(exc)[:4000],
            "ok": False,
            "timed_out": False,
            "error": type(exc).__name__,
        }


def normalize_ok(result):
    text = "\n".join(
        part for part in (result.get("stdout", ""), result.get("stderr", "")) if part
    ).strip().lower()
    if result.get("timed_out"):
        result["ok"] = False
        return result
    if text.startswith("error:") or text.startswith("failed"):
        result["ok"] = False
        return result
    if "\nerror:" in text or "\nfailed" in text:
        result["ok"] = False
        return result
    return result


def classify(list_result, smoke_result):
    if list_result["ok"] and smoke_result["ok"]:
        return "ready"
    if list_result["ok"]:
        return "degraded"
    return "down"


def main():
    env = build_env()
    checks = {}

    github_list = run_command(
        ["mcporter", "list", "github", "--config", str(CONFIG)],
        env,
    )
    github_list = normalize_ok(github_list)
    github_smoke = run_command(
        ["mcporter", "call", "github.get_me", "--config", str(CONFIG)],
        env,
    )
    github_smoke = normalize_ok(github_smoke)
    checks["github"] = {
        "status": classify(github_list, github_smoke),
        "list": github_list,
        "smoke": github_smoke,
    }

    arxiv_list = run_command(
        ["mcporter", "list", "arxiv", "--config", str(CONFIG)],
        env,
    )
    arxiv_list = normalize_ok(arxiv_list)
    arxiv_smoke = run_command(
        [
            "mcporter",
            "call",
            "arxiv.search_papers",
            'query:"vision to code" OR "screenshot to code"',
            "max_results:1",
            'categories:["cs.CV","cs.AI","cs.SE"]',
            "--config",
            str(CONFIG),
        ],
        env,
    )
    arxiv_smoke = normalize_ok(arxiv_smoke)
    checks["arxiv"] = {
        "status": classify(arxiv_list, arxiv_smoke),
        "list": arxiv_list,
        "smoke": arxiv_smoke,
    }

    overall = "ready"
    if any(item["status"] == "down" for item in checks.values()):
        overall = "down"
    elif any(item["status"] == "degraded" for item in checks.values()):
        overall = "degraded"

    payload = {
        "generated_at": now_iso(),
        "config": str(CONFIG),
        "proxy_reachable": proxy_reachable(PROXY_HOST, PROXY_PORT),
        "overall_status": overall,
        "checks": checks,
    }
    CACHE_PATH.parent.mkdir(parents=True, exist_ok=True)
    with open(CACHE_PATH, "w", encoding="utf-8") as fh:
        json.dump(payload, fh, ensure_ascii=False, indent=2)
        fh.write("\n")
    json.dump(payload, sys.stdout, ensure_ascii=False, indent=2)
    sys.stdout.write("\n")
    raise SystemExit(0)


if __name__ == "__main__":
    main()
