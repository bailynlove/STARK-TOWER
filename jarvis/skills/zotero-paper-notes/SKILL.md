---
name: zotero-paper-notes
description: Fetch Zotero items with "ob-note" tag, use Codex CLI to read PDFs and generate reading notes, then save to Obsidian.
---

# zotero-paper-notes

从 Zotero 获取带有 "ob-note" 标签的论文，使用 Codex CLI 阅读 PDF 并生成阅读笔记，保存到 Obsidian。

## 前置条件

1. **Zotero 数据库**：位于 `~/Zotero/zotero.sqlite`
2. **Zotero Storage**：位于 `~/Zotero/storage`
3. **Codex CLI**：已安装并验证
4. **Obsidian Vault**：位于 iCloud Drive

## 工作流程

### Step 1: 查询 Zotero

运行 fetch 脚本获取带 "ob-note" 标签的论文：

```bash
./fetch-ob-note-items.sh --dry-run  # 预览模式
./fetch-ob-note-items.sh --limit 5 # 限制数量
```

### Step 2: 处理论文

使用 Codex CLI 阅读 PDF 并生成笔记：

1. Codex 读取 PDF 文件
2. 根据模板生成阅读笔记
3. 在 Obsidian 中创建对应文件夹
4. 保存笔记文件

### Step 3: 输出位置

```
Obsidian/2-Area/Papers/
├── classical/           # 对应 Zotero subcollection
│   └── Paper Title.md
├── deep-learning/
│   └── Paper Title.md
└── Paper Title.md      # 无 collection 的论文
```

## 使用示例

```bash
# 预览模式
./batch-process.sh --dry-run

# 实际处理 (使用默认模型 gpt-4o)
./batch-process.sh

# 指定模型
./batch-process.sh --model "gpt-4o"
```

## 脚本文件

| 文件 | 功能 |
|------|------|
| `fetch-ob-note-items.sh` | 查询 Zotero 数据库 |
| `batch-process.sh` | 批量处理脚本（使用 Codex CLI） |
| `process-paper.sh` | 处理单篇论文 |

## 注意事项

- PDF 路径从 Zotero storage 目录查找
- Collection 名称来自 Zotero subcollection
- Codex CLI 会读取 PDF 并生成笔记
- 笔记模板位于 `2-Area/Papers/Summary Template.md`
- Codex 会自动处理速率限制
