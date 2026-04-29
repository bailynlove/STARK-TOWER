---
name: academic-researcher
description: |
  Workspace-local academic research workflow for Banner. Use when conducting literature reviews,
  paper analysis, research-gap discovery, methodology comparison, or evidence-backed scholarly summaries.
license: MIT
metadata:
  author: STARK_TOWER
  version: "1.0.0"
---

# Academic Researcher

## Purpose

This local Banner skill keeps academic research capability available even when Jarvis-local skills
are not visible from Banner's workspace.

## Default Workflow

1. Clarify the research question and evaluation axis.
2. If available, prefer `arXiv MCP` for paper discovery and metadata.
3. If available, prefer `GitHub MCP` for repo, README, release, and implementation context.
4. If MCP is incomplete or unstable, fall back to official paper pages, official repos, and trusted APIs.
5. Distinguish:
   - facts
   - inferences
   - research judgments
6. End with evidence strength, open gaps, and recommended next action.

## Output Structure

```markdown
## Research Question

## Sources

## Key Findings

## Method / Evidence Comparison

## Gaps and Risks

## Recommendation
```

## Guardrails

- Never fabricate citations, results, or implementation status.
- Prefer academic or official sources over blogs.
- If using a single source, label it as single-source and recommend verification.
