---
name: academic-writing
description: |
  Workspace-local academic writing workflow for Pepper. Use for paper drafting, reviewer feedback,
  rebuttals, literature reviews, and scholarly editing.
license: MIT
metadata:
  author: STARK_TOWER
  version: "1.0.0"
---

# Academic Writing

## Purpose

This local Pepper skill keeps academic writing behavior available from Pepper's own workspace.

## Default Workflow

1. Confirm audience, venue, and document type.
2. Confirm source of truth from Jarvis, Banner, Heimdall, or experiment owners.
3. Draft in a formal academic tone.
4. Separate:
   - claim
   - evidence
   - limitation
5. Run a reviewer-style pass before final output.

## Output Structure

```markdown
## Context

## Draft

## Claims That Need Verification

## Reviewer Notes
```

## Guardrails

- Never invent citations, data, metrics, or experimental outcomes.
- Compress wording only after logic is sound.
- If evidence is thin, downgrade the claim explicitly.
