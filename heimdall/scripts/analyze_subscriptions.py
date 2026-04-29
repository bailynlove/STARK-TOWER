#!/usr/bin/env python3
import json

with open('/Users/bailynlove/.openclaw/STARK_TOWER/heimdall/cache/prefetch/arxiv.json', 'r') as f:
    d = json.load(f)

items = d.get('items', [])
print(f"Total papers: {len(items)}")
print(f"Generated at: {d.get('generated_at', '')}")

# Keywords for vision-to-code
vision_kw = ['ui2code', 'design2code', 'image to code', 'screenshot', 'vision to code', 'frontend generation', 'code generation', 'multimodal code', 'visual to code']

# Keywords for fault localization
fault_kw = ['fault localization', 'bug localization', 'fault', 'debug', 'localization', 'error detection', 'repair']

vision_hits = []
fault_hits = []

for item in items:
    title = item.get('title', '').lower()
    summary = item.get('summary', '').lower()
    
    # Vision-to-code check
    for kw in vision_kw:
        if kw in title or kw in summary:
            vision_hits.append({
                'title': item['title'],
                'url': item.get('url', ''),
                'published': item.get('published_at', ''),
                'summary': item.get('summary', '')[:500]
            })
            break
    
    # Fault localization check (must have LLM context)
    has_llm = 'llm' in title or 'llm' in summary or 'language model' in title or 'language model' in summary
    if has_llm:
        for kw in fault_kw:
            if kw in title or kw in summary:
                fault_hits.append({
                    'title': item['title'],
                    'url': item.get('url', ''),
                    'published': item.get('published_at', ''),
                    'summary': item.get('summary', '')[:500]
                })
                break

print("\n=== Vision-to-code hits ===")
print(f"Count: {len(vision_hits)}")
for h in vision_hits[:5]:
    print(f"\nTitle: {h['title'][:80]}")
    print(f"URL: {h['url']}")
    print(f"Published: {h['published']}")

print("\n=== Fault localization hits ===")
print(f"Count: {len(fault_hits)}")
for h in fault_hits[:10]:
    print(f"\nTitle: {h['title'][:80]}")
    print(f"URL: {h['url']}")
    print(f"Published: {h['published']}")

# Also find agent-related papers
agent_kw = ['agent', 'multi-agent', 'autonomous', 'memory', 'mcp', 'tool use', 'openclaw']
agent_hits = []
for item in items:
    title = item.get('title', '').lower()
    summary = item.get('summary', '').lower()
    for kw in agent_kw:
        if kw in title or kw in summary:
            agent_hits.append({
                'title': item['title'],
                'url': item.get('url', ''),
                'kw': kw,
                'published': item.get('published_at', '')
            })
            break

print(f"\n=== Agent/Memory hits: {len(agent_hits)} ===")
for h in agent_hits[:20]:
    print(f"- [{h['kw']}] {h['title'][:70]}... | {h['url']}")

# Output as JSON for further processing
output = {
    'vision_hits': vision_hits,
    'fault_hits': fault_hits,
    'agent_hits': agent_hits
}
print("\n=== JSON OUTPUT ===")
print(json.dumps(output, indent=2, ensure_ascii=False))