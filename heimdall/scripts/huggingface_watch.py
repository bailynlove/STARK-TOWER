#!/usr/bin/env python3
"""Fetch HuggingFace trending models and daily papers via hf CLI."""
import subprocess
import json
import argparse
import datetime as dt
import sys


def fetch_trending_models(limit=20):
    """Fetch trending models from HuggingFace Hub."""
    cmd = [
        'hf', 'models', 'list',
        '--sort', 'trending_score',
        '--limit', str(limit),
        '--format', 'json',
        '--expand', 'downloads,likes,trendingScore,tags,createdAt,lastModified,library_name,pipeline_tag'
    ]
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
        if result.returncode == 0 and result.stdout:
            return json.loads(result.stdout)
        else:
            print(f"Warning: hf models list failed: {result.stderr[:100]}", file=sys.stderr)
            return []
    except subprocess.TimeoutExpired:
        print("Warning: hf models list timed out", file=sys.stderr)
        return []
    except json.JSONDecodeError as e:
        print(f"Warning: JSON decode error: {e}", file=sys.stderr)
        return []


def fetch_daily_papers(limit=50):
    """Fetch daily papers from HuggingFace Hub."""
    cmd = ['hf', 'papers', 'list', '--format', 'json']
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
        if result.returncode == 0 and result.stdout:
            papers = json.loads(result.stdout)
            return papers[:limit]
        else:
            print(f"Warning: hf papers list failed: {result.stderr[:100]}", file=sys.stderr)
            return []
    except subprocess.TimeoutExpired:
        print("Warning: hf papers list timed out", file=sys.stderr)
        return []
    except json.JSONDecodeError as e:
        print(f"Warning: JSON decode error: {e}", file=sys.stderr)
        return []


def format_model_item(model):
    """Format model data for digest compatibility."""
    return {
        "kind": "huggingface_model",
        "title": model.get('id', ''),
        "url": f"https://huggingface.co/{model.get('id', '')}",
        "published_at": model.get('createdAt', '') or model.get('lastModified', ''),
        "summary": f"Downloads: {model.get('downloads', 0):,}, Likes: {model.get('likes', 0):,}",
        "downloads": model.get('downloads', 0),
        "likes": model.get('likes', 0),
        "trending_score": model.get('trendingScore', 0),
        "tags": model.get('tags', []),
        "library": model.get('library_name', ''),
        "pipeline_tag": model.get('pipeline_tag', ''),
    }


def format_paper_item(paper):
    """Format paper data for digest compatibility."""
    arxiv_id = paper.get('arxiv_id', '') or paper.get('id', '')
    return {
        "kind": "huggingface_paper",
        "title": paper.get('title', ''),
        "url": f"https://arxiv.org/abs/{arxiv_id}" if arxiv_id else '',
        "hf_url": f"https://huggingface.co/papers/{arxiv_id}" if arxiv_id else '',
        "published_at": paper.get('publishedAt', '') or paper.get('published_at', ''),
        "summary": paper.get('abstract', '')[:500] if paper.get('abstract') else '',
        "arxiv_id": arxiv_id,
        "authors": paper.get('authors', []),
    }


def main():
    parser = argparse.ArgumentParser(description='Fetch HuggingFace trending data')
    parser.add_argument('--out', required=True, help='Output JSON file path')
    parser.add_argument('--models-limit', type=int, default=20, help='Max models to fetch')
    parser.add_argument('--papers-limit', type=int, default=30, help='Max papers to fetch')
    parser.add_argument('--json', action='store_true', help='Output to stdout')
    args = parser.parse_args()

    print("Fetching HuggingFace trending models...", file=sys.stderr)
    models_raw = fetch_trending_models(args.models_limit)
    models = [format_model_item(m) for m in models_raw]

    print("Fetching HuggingFace daily papers...", file=sys.stderr)
    papers_raw = fetch_daily_papers(args.papers_limit)
    papers = [format_paper_item(p) for p in papers_raw]

    output = {
        "generated_at": dt.datetime.now(dt.timezone.utc).isoformat(),
        "source": "huggingface",
        "count": len(models) + len(papers),
        "items": models + papers,  # 统一为 items 数组
    }

    if args.out:
        with open(args.out, 'w', encoding='utf-8') as f:
            json.dump(output, f, ensure_ascii=False, indent=2)
        print(f"Wrote {len(models)} models + {len(papers)} papers ({len(models)+len(papers)} items) to {args.out}", file=sys.stderr)

    if args.json or not args.out:
        json.dump(output, sys.stdout, ensure_ascii=False, indent=2)
        sys.stdout.write('\n')


if __name__ == '__main__':
    main()