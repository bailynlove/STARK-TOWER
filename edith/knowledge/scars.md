# Scars

---

## chrome:// URL Content Script Injection (Manifest V3)

**Title**: Manifest V3 blocks chrome:// URL content script injection

**Source**: TECH_PROPOSAL.md §9 Q1 (FRIDAY Tech Review, 2026-04-02)

**Type**: Scar (technical constraint)

**Content**:
Chrome's PDF viewer page (`chrome://pdf-viewer/*`) is a privileged internal page. Manifest V3 security policy explicitly prohibits content script injection into `chrome://` protocol URLs. Declaring `chrome://pdf-viewer/*` in `content_scripts.matches` will not error but the script will never execute.

**Why it matters**:
Any Chrome extension attempting to interact with browser internals (PDF viewer, settings pages, devtools) will fail silently. This is a hard constraint that cannot be bypassed.

**Reuse boundary**:
- Applies to all Chrome extension projects targeting Manifest V3
- Firefox/Safari may have different constraints — verify per-browser

**Counterexample**:
Original proposal assumed `chrome://pdf-viewer` injection was possible → tech review identified this as a blocker → forced architecture change to `file://` PDF approach

**Rollback note**:
If targeting older Chrome with Manifest V2, `chrome://` injection may still be blocked (security policy existed before V3). Always verify with actual browser testing.

---

## file:// Matches Pattern Error

**Title**: `file:///*.pdf` only matches root directory files

**Source**: TECH_PROPOSAL.md §9 (FRIDAY Tech Review, 2026-04-02)

**Type**: Scar (pattern error)

**Content**:
Chrome extension `content_scripts.matches` pattern `file:///*.pdf` only matches PDF files in the root directory. Subdirectory files require `file:///**/*.pdf` (double wildcard).

**Why it matters**:
Users typically store PDFs in nested folder structures. Single wildcard pattern will silently fail to detect most PDFs, causing "extension not working" confusion.

**Reuse boundary**:
- Applies to any Chrome extension targeting local file URLs
- Similar pattern logic applies to other URL schemes (http, https)

**Counterexample**:
Original draft used `file:///*.pdf` → tech review caught the pattern error → corrected to `file:///**/*.pdf`

---

## Zotero Custom Field Limitation

**Title**: Zotero does not support arbitrary custom fields via API

**Source**: TECH_PROPOSAL.md §9 Q4 (FRIDAY Tech Review, 2026-04-02)

**Type**: Scar (platform limitation)

**Content**:
`item.setField('customField', value)` will fail silently or throw. Zotero has no official API for creating arbitrary custom fields. The `extra` field is the standard workaround.

**Why it matters**:
Plugin developers may assume Zotero allows custom field creation like other platforms. This assumption leads to broken plugins and frustrated debugging.

**Reuse boundary**:
- Applies to all Zotero 6.x and 7.x plugin development
- `extra` field format: `@keyName value` (Zotero recognizes this pattern)

**Counterexample**:
Original proposal assumed `readingTime` custom field → tech review identified this would fail → corrected to use `extra` field with `@readingTime {...}` format
