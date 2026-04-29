# Patterns

---

## ReaderAdapter Early Abstraction

**Title**: Abstract reader/platform interface from Day 1 for multi-platform integrations

**Source**: ZOTERO_READING_TIME_PLUGIN_PLAN.md §3.1 (FRIDAY Product Planning, 2026-03-31)

**Type**: Pattern (architectural)

**Content**:
When building integrations that may span multiple platforms/readers/APIs, define an abstraction interface before any concrete implementation. The cost of adding an interface at MVP stage is minimal (10-15 lines), but the cost of retrofitting abstraction later is high.

```typescript
// Minimal abstraction interface
interface ReaderAdapter {
  getCurrentPDFPath(): string | null;
  getCurrentPage(): number;
  onPageChange(callback: (page: number) => void): void;
  onDocumentClose(callback: () => void): void;
}
```

**Why it matters**:
Users often worry about platform lock-in ("what if I switch from X to Y?"). Early abstraction signals architectural flexibility and reduces user decision risk. It also makes Phase 2+ expansion cheaper.

**Reuse boundary**:
- Applicable to any multi-platform/multi-reader/multi-API integration project
- Not needed for single-platform, single-use tools

**Example applications**:
- PDF reader integration (PDFGear → Foxit → others)
- Cloud storage sync (Dropbox → OneDrive → Google Drive)
- Note-taking app bridges (Obsidian → Notion → Logseq)

**Implementation guidance**:
1. Define interface before writing any concrete implementation
2. First adapter is the "default implementation" for MVP
3. Core logic (timing, data processing, storage) lives in `core/` module, not in adapter
4. Phase 2+ adds new adapters without touching core code

**Counterexample**:
Zotero reading time plugin initially planned ReaderAdapter for Phase 2 → planning review recommended moving to Phase 1 → avoids costly retrofit
