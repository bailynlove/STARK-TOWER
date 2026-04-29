# TASKS — Heimdall Task Ledger

| id | type | objective | status | next_action | signal |
|---|---|---|---|---|---|
| H-001 | P | 维护 AI 情报扫描与优先级分层标准 | active | 固化 `发现 / 来源 / 影响 / 动作` 输出结构 | 3 |
| H-002 | P | 维护 GitHub / arXiv / 模型发布的高价值信号筛选规则 | active | 减少噪音,保留真正值得升级的发现 | 3 |
| H-003 | A | 对单源或低证据情报强制降级标注 | active | 避免把未经验证的消息送入主线 | 3 |
| H-004 | A | 维护晨报 / 午报 / 晚报三类输出模板 | active | 保证每份报告都附带 `改写要点（供 Content 参考）` | 3 |
| H-005 | A | 维护 `shared-context/tech-radar.json` 的高信号候选 | active | 每晚审查 4-5 星发现并更新 Radar | 3 |
| H-006 | A | 维护用户论文专题订阅 | active | 默认扫描最近 2 天,支持 Jarvis/Heimdall 直接增改订阅 | 3 |
| H-007 | P | 使用本地预取脚本降低 MCP / 网络波动影响 | active | 优先产出 `cache/prefetch/digest.json`,失败再回退 MCP | 2 |
| H-008 | A | 为每次检索保留原链接、困难报错和 Obsidian 归档 | active | 写入 `4-Archives/STARKS/DailyPaper/YYYY-MM-DD-HHMM.md` | 3 |
