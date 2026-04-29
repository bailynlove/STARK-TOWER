# Zotero 阅读时间追踪插件 — 产品规划

**文档版本**: v1.0
**制定日期**: 2026-03-31
**状态**: 规划完成，待 Vision 实施
**负责人**: FRIDAY (CTO)

---

## 1. 产品定位

### 1.1 目标用户

| 用户群体 | 描述 |
|---|---|
| 学术研究人员 | 需要精确追踪论文阅读时间，配合 Zotero 管理文献 |
| 研究生 / 博士生 | 大量阅读 PDF，需量化阅读量用于汇报或自我管理 |
| 知识工作者 | 使用 Zotero + 第三方 PDF 阅读器（如 PDFGear）构建个人知识管理系统 |
| Zotero Style 插件用户 | 依赖阅读时间数据做文献展示、排序或筛选（如 `better-bibtex` 用户） |

### 1.2 核心价值主张

> **"在不改变阅读器习惯的前提下，让任何 PDF 阅读器都具备 Zotero 原生的阅读时间追踪能力。"**

- 核心差异点：解耦阅读器与数据记录，用户可自由选择轻量 PDF 阅读器
- 数据与 Zotero 无缝打通，style 插件零改动即可读取

### 1.3 MVP 定义

**MVP 范围**（满足「可用」门槛）：

1. 检测 PDF 文件被打开 / 关闭的时机（通过文件监听或阅读器插件）
2. 记录累计阅读时间（秒级精度），关联到 Zotero item_id
3. 支持单页停留时间记录（以页为单位聚合）
4. 数据写入 Zotero SQLite 数据库（或独立 sidecar 文件）
5. 提供 JS-hook / Zotero API endpoint，供 style 插件读取 `readTime` 字段

**MVP 外**（明确不在首版范围）：

- 多设备同步
- 云端备份
- 阅读统计面板
- 多阅读器自动识别

---

## 2. 技术方案选型

### 方案 A：Zotero 插件方案（拦截 PDF 打开事件）

#### 原理

开发一个 Zotero 插件（基于 Zotero Plugin SDK），通过以下方式触发计时：

1. 监听 `zotero.items.open` 事件，当打开的 item 是 PDF 附件时启动计时器
2. 在 Zotero 内部 PDF 阅读器中注入 JS 脚本，监听 `pagechange` 事件记录页码
3. 定时（如每 30 秒）将数据写入 Zotero SQLite 数据库的 `itemAnnotations` 或自定义表

#### 实现细节

- **技术栈**: Node.js + Zotero Plugin SDK (基于 XUL/Jetpack 遗留架构) 或新的 Zotero Plugin Framework（2024+ 推荐 `zotero-plugin` 模板）
- **PDF 内核**: 使用 Zotero 内置 PDF.js 或 PDF-Tools 插件
- **数据写入**: 直接写 Zotero SQLite (`zotero.sqlite`)，绕过 HTTP 层
- **触发条件**: `zotero.items.open` + `zotero.items.close`，精度由 PDF.js `pagechange` 事件保障

#### 评估

| 维度 | 评分 | 说明 |
|---|---|---|
| 实现复杂度 | ★★★☆☆ (中等) | Zotero 插件有成熟 SDK，但 PDF 阅读器拦截需熟悉 Zotero 内部事件系统 |
| 数据准确性 | ★★★★★ (高) | PDF 在 Zotero 内核渲染，page 事件直接来自 PDF.js，无跨进程误差 |
| Style 兼容性 | ★★★★★ (高) | 同一进程直接写库，无接口兼容问题 |
| 用户切换成本 | ❌ 高（关键缺陷） | **用户必须使用 Zotero 内置阅读器**，无法解决「用 PDFGear 替代」的核心痛点 |

#### 结论

**不推荐**。方案 A 完全无法解决「不用 Zotero 阅读 PDF」的场景，用户依然被绑定在 Zotero 重型阅读器上。

---

### 方案 B：PDFGear 插件方案（记录阅读行为）

#### 原理

PDFGear 基于 Electron 开发（Chromium + Node.js）。开发一个 PDFGear 内置插件（或外置桥接服务），记录阅读行为并同步到 Zotero：

1. **PDFGear 插件层**: 监听 WebContents 的 `did-navigate` 和自定义 `pagechange` 事件
2. **PDF 元数据关联**: 通过文件路径反向查询 Zotero SQLite（PDF 路径 → itemID）
3. **数据持久化**: 将时间数据写入本地 sidecar JSON 文件或直接写入 Zotero SQLite
4. **进程通信**: 通过 Electron IPC 或本地 HTTP 服务与 Zotero 通信

#### 实现细节

- **技术栈**: Electron（PDFGear 基于此），插件用 WebExtensions 或原生 Electron 模块
- **PDF 渲染**: PDFGear 内部使用 PDF.js，事件监听方式与浏览器一致
- **文件路径映射**: PDFGear 打开 PDF 时可获取文件路径，查询 Zotero SQLite `itemAttachments` 表匹配 `path` 字段
- **数据写入**: 优先写 sidecar JSON（`{item_key}_reading.json`），避免直接修改 Zotero SQLite；sidecar 可被 Zotero 插件读取

#### 评估

| 维度 | 评分 | 说明 |
|---|---|---|
| 实现复杂度 | ★★★☆☆ (中等) | Electron 插件开发相对成熟，但需解析 Zotero SQLite 文件路径映射逻辑 |
| 数据准确性 | ★★★★☆ (较高) | PDF.js page 事件精度高，但跨进程写文件存在小概率丢失（需 WAL 或追加写入） |
| Style 兼容性 | ★★★★☆ (高) | 数据最终落入 Zotero 可读格式，style 插件无感知 |
| 用户切换成本 | ★★★★★ (低) | **完美契合用户习惯**，用户继续用 PDFGear，无需改变任何工作流 |

#### 结论

**推荐作为 MVP 主方案**。PDFGear 的 Electron 架构为插件开发提供了天然的扩展性，且完全解耦了阅读器与追踪系统。

---

### 方案 C：独立桥接工具方案（监听文件系统 / HTTP 代理）

#### 原理

一个独立运行的守护进程（daemon），不依赖任何阅读器，通过操作系统层事件或网络层代理感知 PDF 阅读行为：

**子方案 C1: Filesystem Watcher（FSEvents / inotify）**
- 监听 PDF 文件的 `open` / `close` / `read` 文件描述符事件
- 结合 macOS 「隐私」或 Linux `/proc` 推断阅读器进程
- 通过进程名识别「正在阅读」的动作

**子方案 C2: HTTP 代理（针对 PDF.js 远程渲染）**
- 如果 PDF 通过 Zotero Web 端或内嵌 PDF.js 渲染，可代理 HTTP 请求感知读取
- 精度低，适用范围窄

**子方案 C3: Tika + 启发式（学术级）**
- 使用 Apache Tika 分析 PDF 内容访问模式
- 通过 OS 层面文件句柄 + 时间戳推算阅读时间
- 精度最低，不推荐

#### 评估

| 维度 | 评分 | 说明 |
|---|---|---|
| 实现复杂度 | ★★★★★ (高) | 跨平台文件系统监控逻辑复杂，macOS SIP 会阻止部分 FSEvents；进程识别不可靠 |
| 数据准确性 | ★★☆☆☆ (低) | 无法区分「打开看了一秒」和「认真阅读」，只能做粗糙的 open-close 计时 |
| Style 兼容性 | ★★★★☆ (高) | 最终数据写入 Zotero SQLite，兼容性好 |
| 用户切换成本 | ★★★★★ (最低) | 任意阅读器均可用，但精度极差 |

#### 结论

**不推荐作为主方案**。可以作为「兜底方案」对付不支持插件的 PDF 阅读器（如系统预览），但精度问题使其无法满足「页级追踪」需求。

---

### 方案 D：Zotero Web 端 + 浏览器扩展方案

#### 原理

利用 Zotero 的 Web API（`zotero.org/api`）配合浏览器扩展（Chrome/Firefox）：

1. 浏览器扩展在 PDF.js 渲染的页面注入 content script，监听 page 事件
2. 当用户通过 Zotero Web Library 打开 PDF 时触发记录
3. 数据通过 Zotero Web API (`POST /items/{itemKey}/children`) 或直接写入用户本地的 Zotero SQLite

#### 实现细节

- **技术栈**: Browser Extension (Manifest V3) + Zotero Web API
- **触发条件**: Zotero Web 端 PDF 预览（`zotero.org/library/items/{id}` 渲染的 PDF.js）
- **认证**: Zotero API Key（用户在 Zotero 官网获取）
- **数据写入**: Web API 或本地 SQLite（SMB 挂载场景）

#### 评估

| 维度 | 评分 | 说明 |
|---|---|---|
| 实现复杂度 | ★★★☆☆ (中等) | 浏览器扩展开发成熟，Zotero Web API 有完善文档 |
| 数据准确性 | ★★★★☆ (较高) | PDF.js page 事件直接捕获，精度高 |
| Style 兼容性 | ★★★★★ (高) | 数据通过官方 API 写入，100% 兼容 |
| 用户切换成本 | ★★★☆☆ (中等) | 仅覆盖 Zotero Web 端使用场景，桌面应用 PDF 阅读不适用 |

#### 结论

**适合作为补充方案**（Phase 2+），覆盖 Zotero Web 端使用场景。

---

### 方案综合对比

| 维度 | A. Zotero 插件 | B. PDFGear 插件 | C. 文件监听桥接 | D. 浏览器扩展 |
|---|---|---|---|---|
| **核心痛点解决** | ❌ 不解决 | ✅ 完美解决 | ⚠️ 低精度 | ⚠️ 仅 Web 端 |
| **实现复杂度** | 中 | 中 | 高 | 中 |
| **数据准确性** | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐ | ⭐⭐ | ⭐⭐⭐⭐ |
| **Style 兼容性** | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐ | ⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ |
| **用户切换成本** | ❌ 高 | ✅ 无成本 | ✅ 无成本 | ⚠️ 仅 Web |
| **推荐程度** | 不推荐 | **MVP 主方案** | 兜底补充 | Phase 2 补充 |

**最终推荐**: 以 **方案 B（PDFGear 插件）** 为 MVP 主方案，方案 C 文件监听作为无插件阅读器的 fallback，方案 D 覆盖 Web 端场景。

---

## 3. 数据模型设计

### 3.1 设计原则

- **不直接修改 Zotero 核心表**（`items`, `itemAttachments` 等），避免升级兼容性问题
- **优先使用 sidecar 文件**，通过 Zotero 插件读取，零侵入
- sidecar 文件命名：`{attachment_key}_reading.json`，与附件同目录

### 3.2 JSON Schema（sidecar 文件）

```json
{
  "$schema": "http://json-schema.org/draft-07/schema#",
  "type": "object",
  "required": ["version", "itemKey", "totalTimeSeconds", "updatedAt"],
  "properties": {
    "version": {
      "type": "string",
      "const": "1.0",
      "description": "数据格式版本，用于未来迁移"
    },
    "itemKey": {
      "type": "string",
      "description": "Zotero item key（9位字母，如 'B4KTU4T9'）"
    },
    "totalTimeSeconds": {
      "type": "integer",
      "minimum": 0,
      "description": "累计阅读时间（秒），由 pages 聚合得出"
    },
    "lastReadAt": {
      "type": "string",
      "format": "date-time",
      "description": "ISO 8601，最后一次阅读的 UTC 时间"
    },
    "pages": {
      "type": "array",
      "description": "每页阅读记录",
      "items": {
        "type": "object",
        "required": ["pageIndex", "timeSeconds"],
        "properties": {
          "pageIndex": {
            "type": "integer",
            "minimum": 0,
            "description": "0-based 页码索引"
          },
          "timeSeconds": {
            "type": "integer",
            "minimum": 0,
            "description": "该页累计停留时间（秒）"
          },
          "lastReadAt": {
            "type": "string",
            "format": "date-time",
            "description": "该页最后一次阅读时间"
          },
          "visitCount": {
            "type": "integer",
            "minimum": 1,
            "description": "访问该页次数（用于区分跳读和精读）"
          }
        }
      }
    },
    "sessions": {
      "type": "array",
      "description": "阅读会话记录（用于去重和精度恢复）",
      "items": {
        "type": "object",
        "required": ["sessionId", "startedAt", "durationSeconds"],
        "properties": {
          "sessionId": {
            "type": "string",
            "format": "uuid",
            "description": "会话唯一 ID"
          },
          "startedAt": {
            "type": "string",
            "format": "date-time"
          },
          "endedAt": {
            "type": "string",
            "format": "date-time"
          },
          "durationSeconds": {
            "type": "integer",
            "minimum": 0
          },
          "pageSnapshots": {
            "type": "array",
            "description": "会话内页码快照（用于精细重建）",
            "items": {
              "type": "object",
              "properties": {
                "pageIndex": { "type": "integer" },
                "enteredAt": { "type": "string", "format": "date-time" },
                "exitedAt": { "type": "string", "format": "date-time" }
              }
            }
          }
        }
      }
    },
    "updatedAt": {
      "type": "string",
      "format": "date-time"
    }
  }
}
```

### 3.3 SQLite Schema（Zotero 插件端缓存表）

> 如果选择直接写 Zotero SQLite，推荐在 `readingTime` 自定义表，不修改 Zotero 原生表。

```sql
-- 建议在 Zotero SQLite 中创建独立表（插件私有）
CREATE TABLE IF NOT EXISTS readingTime (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    itemKey         TEXT    NOT NULL,           -- Zotero item key
    attachmentPath  TEXT,                        -- 原始 PDF 路径（反向查询用）
    totalSeconds    INTEGER DEFAULT 0,
    lastReadAt      TEXT,                        -- ISO 8601
    createdAt       TEXT    NOT NULL,
    updatedAt       TEXT    NOT NULL,

    UNIQUE(itemKey)
);

CREATE INDEX idx_rt_itemKey ON readingTime(itemKey);

-- 页级明细
CREATE TABLE IF NOT EXISTS readingTimePages (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    itemKey         TEXT    NOT NULL,
    pageIndex       INTEGER NOT NULL,
    timeSeconds     INTEGER DEFAULT 0,
    visitCount      INTEGER DEFAULT 1,
    lastReadAt      TEXT,

    UNIQUE(itemKey, pageIndex)
);

CREATE INDEX idx_rtp_itemPage ON readingTimePages(itemKey, pageIndex);
```

### 3.4 Zotero Database 中的存储位置

Zotero SQLite 路径（macOS 示例）：
```
~/Library/Application Support/Zotero/Profiles/{profile_id}/zotero.sqlite
```

关键表：

| Zotero 原生表 | 用途 | 说明 |
|---|---|---|
| `items` | 获取 itemKey | `itemKey = items.key`，`items.libraryID` 定位库 |
| `itemAttachments` | 路径映射 | `itemAttachments.path` = PDF 文件路径（如 `storage:XXXXXXXX/xxx.pdf`） |
| `itemData` / `itemDataValues` | 自定义字段 | 可在 Zotero 中注册 `readingTime` 自定义字段，但需要修改原生表 |
| `readingTime` (新建) | 插件私有表 | 不修改原生表，插件独立管理 |

**路径映射查询**：

```sql
-- 从 PDF 文件路径找到 Zotero itemKey
SELECT
    i.key AS itemKey,
    ia.path AS attachmentPath
FROM items i
JOIN itemAttachments ia ON ia.parentItemID = i.itemID
WHERE ia.path LIKE '%filename.pdf%';
```

---

## 4. 与 Zotero Style 插件的接口设计

### 4.1 核心挑战

Style 插件（如 `zotero-better-bibtex`, `zotero-citations`）通常通过以下方式获取 item 数据：

1. **Zotero JS API**: `Zotero.Items.get(itemID)` 读取原生字段
2. **Custom Fields**: `item.getField('readingTime')` 读取自定义字段
3. **Database Direct Read**: 直接读 SQLite（`better-bibtex` 曾用此方式）

### 4.2 推荐方案：Zotero JS API Hook

#### 方案 1：注入自定义 item field（推荐）

通过 Zotero 插件注册自定义字段：

```js
// 在插件的 boot.js 或 schema.ts 中注册
Hooks.register('itemFields', {
  // 注册 'readingTime' 字段，类型为 'integer'（秒）
  fieldID: Zotero.ItemFields.getID('readingTime'),
  type: Zotero.ItemFields.TYPE_INTEGER,
});
```

然后在读取时：

```js
// 读取某个 item 的阅读时间
const item = Zotero.Items.get(itemID);
const readTime = item.getField('readingTime'); // 返回秒数（integer）
```

#### 方案 2：暴露同步 API（HTTP 服务）

在 PDFGear 插件或桥接工具中启动本地 HTTP 服务（端口 51913）：

```
GET http://localhost:51913/api/v1/reading-time/{itemKey}
Response: { "totalSeconds": 3600, "pages": [...] }
```

Style 插件通过 `Zotero.HTTP.request` 调用此端点获取数据。

#### 方案 3：共享 SQLite 直接查询（最简）

约定 sidecar JSON 路径，style 插件直接读取文件：

```js
// 在 Zotero 插件中
const path = item.getAttachmentPath();
const sidecarPath = path.replace(/\.pdf$/, '_reading.json');
const data = JSON.parse(await Zotero.File.getContentsAsync(sidecarPath));
```

### 4.3 API Endpoint 详细设计（方案 2）

**本地 HTTP API（PDFGear 插件或桥接工具提供）**

```
Base URL: http://localhost:51913

GET  /api/v1/ping
     → 200 { "status": "ok", "version": "1.0" }

GET  /api/v1/reading-time/:itemKey
     → 200 { "totalSeconds": 3600, "lastReadAt": "...", "pages": [...] }
     → 404 { "error": "not_found" }

POST /api/v1/reading-time/:itemKey/sessions
     Body: { "sessionId": "uuid", "pageSnapshots": [...] }
     → 200 { "acknowledged": true }
```

**权限要求**：

- 允许 `http://localhost:51913` 的 CORS 请求
- 无需认证（本地服务，天然隔离）

### 4.4 Hook 机制（Zotero JS）

```js
// Zotero 插件中暴露 hook，供其他插件使用
class ReadingTimeHook {
  static getReadTime(itemKey) {
    // 1. 尝试从 sidecar JSON 读取
    // 2. 尝试从 SQLite 缓存读取
    // 3. fallback: 返回 null
  }

  static getReadTimeByItemID(itemID) {
    const item = Zotero.Items.get(itemID);
    const itemKey = item.key;
    return this.getReadTime(itemKey);
  }
}

// 注册全局 hook
Zotero.Plugins.registerHook('readingTime.get', ReadingTimeHook.getReadTime);
```

其他 style 插件调用方式：

```js
const readTime = Zotero.Plugins.invokeHandler('readingTime.get', [itemKey], null);
```

---

## 5. MVP 路线图

### Phase 1（MVP）— 最小可用功能

**目标**: 在 PDFGear 中打开 PDF，能记录并展示总阅读时间

#### 功能范围

| 功能 | 描述 | 优先级 |
|---|---|---|
| PDF 打开检测 | PDFGear 打开 PDF 时识别文件路径 | P0 |
| 文件路径 → itemKey 映射 | 查询 Zotero SQLite 将路径映射到 itemKey | P0 |
| 基础计时器 | 记录累计打开时长（秒），忽略页码 | P0 |
| 写入 sidecar JSON | `path/to/xxx.pdf` → `path/to/xxx_reading.json` | P0 |
| Zotero 插件读取 sidecar | 小型 Zotero 插件读取 JSON 并展示字段 | P0 |
| 进程退出保存 | PDFGear 关闭时 flush 数据（WAL 写入） | P1 |
| 多 session 合并 | 多次打开同一 PDF，时间累加而非覆盖 | P1 |

#### 交付物

- [ ] PDFGear Electron 插件（`.zip` 或独立安装器）
- [ ] Zotero 阅读时间读取插件（`.xpi`）
- [ ] 数据格式规范文档
- [ ] MVP 测试用例（5-10 个主流 PDF 场景）

#### 技术约束

- PDFGear Electron 版本需 ≥ 3.x（确认 PDFGear 技术栈）
- Zotero 版本 ≥ 6.0（6.0+ 支持插件私有表）
- 不支持 DRM 加密 PDF（PDF.js 限制）

#### 验收标准

1. 打开一个已导入 Zotero 的 PDF，阅读 60 秒后关闭，数据写入 sidecar JSON
2. Zotero 插件读取该 JSON，在 item 的备注或自定义字段中显示阅读时间
3. 重复打开，时间累加而非重置
4. 未导入 Zotero 的 PDF（无 itemKey 映射）不报错，静默跳过

---

### Phase 2 — 增强（多页追踪 + 统计面板）

**目标**: 精细化到页级数据，提供阅读统计视图

#### 新增功能

| 功能 | 描述 | 优先级 |
|---|---|---|
| 页级时间追踪 | 监听 PDF.js `pagechange` 事件，记录每页停留时间 | P0 |
| 阅读进度可视化 | 在 Zotero item 面板显示「已读 X/Y 页」 | P1 |
| session 断点续读 | 记录每次阅读的页码位置，重开时提示「上次读到 P123」 | P1 |
| 多阅读器兼容 | 抽象 reader interface，支持 Sumatrapdf / Foxit（若有插件 API） | P2 |
| Zotero 内置 reader 兼容 | 同时支持 Zotero 内置 PDF reader 的 page 事件 | P1 |
| 统计面板 | 独立页面展示：本周阅读时长、日均阅读页数、热点文献 | P2 |

#### 交付物

- [ ] Phase 2 完整功能包
- [ ] 阅读历史时间线（按天聚合）
- [ ] 页级 heatmap（可视化哪些页被仔细阅读）

---

### Phase 3 — 生态（跨阅读器同步 + 云端备份）

**目标**: 构建完整的阅读时间数据生态

#### 新增功能

| 功能 | 描述 | 优先级 |
|---|---|---|
| Zotero Web API 同步 | 将 sidecar 数据通过 Zotero API 同步到云端 | P1 |
| Obsidian/Notion 插件 | 将阅读时间嵌入知识库笔记 | P1 |
| Readwise 集成 | 导出阅读高亮 + 时间到 Readwise | P2 |
| 多设备同步 | 跨 Mac/Windows/Linux 同步 sidecar（通过 Dropbox/OneDrive） | P2 |
| CLI 工具 | `rtcli stat --item {key}` 输出阅读报告 | P2 |

---

## 6. 风险评估

### 6.1 技术风险

| 风险 | 概率 | 影响 | 缓解策略 |
|---|---|---|---|
| PDFGear Electron 版本升级导致 API 不兼容 | 中 | 高 | 锁定 Electron 版本范围；抽象 reader interface；关键路径加 fallback |
| PDF.js `pagechange` 事件在快速翻页时漏发 | 中 | 中 | 增加轮询采样（每 5s 检查当前页）作为补充；页面停留 < 2s 的不计入 |
| sidecar JSON 并发写冲突（多 session 同时写同一文件） | 低 | 中 | 使用文件锁（`flock`/`LockFileEx`）；或切换为追加写入模式 |
| PDF 文件被移动 / 重命名导致路径映射失效 | 中 | 高 | 启动时重建路径映射缓存；Zotero 插件监听 `item.modify` 事件更新 path |
| Zotero SQLite 版本升级导致 schema 不兼容 | 低 | 高 | 插件私有表，不修改 Zotero 原生表；使用 semantic versioning + 迁移脚本 |

### 6.2 用户体验风险

| 风险 | 概率 | 影响 | 缓解策略 |
|---|---|---|---|
| 用户不知道需要安装 Zotero 插件才能读取数据 | 高 | 中 | PDFGear 插件首次启动显示引导提示；提供「一鍵安装 Zotero 插件」入口 |
| sidecar 文件占用额外存储（每个 PDF 一个 JSON） | 低 | 低 | JSON 平均大小 < 1KB，可忽略；提供清理工具 |
| 计时精度误差（系统休眠、切换应用） | 中 | 低 | 使用 `Date.now()` 差值而非绝对时间；休眠唤醒后检查 session 有效性 |
| PDFGear 崩溃导致未 flush 的数据丢失 | 中 | 中 | 增加定时 flush（每 60s 写一次磁盘）；使用 WAL 模式追加写入 |

### 6.3 Zotero 版本兼容性风险

| Zotero 版本 | 兼容性 | 说明 |
|---|---|---|
| Zotero 6.x | ✅ 兼容 | 当前主流版本，API 稳定 |
| Zotero 7.x | ⚠️ 待验证 | Zotero 7 于 2023-2024 发布，API 有 breaking change；需要测试 |
| Zotero Beta | ⚠️ 不保证 | 不推荐针对 Beta 开发 |

**缓解措施**:

- 插件启动时检测 Zotero 版本，不兼容时提示用户
- 使用 `try/catch` 包裹所有 Zotero API 调用，降级处理
- CI 矩阵覆盖 Zotero 6.0 / 7.x 至少两个版本

### 6.4 PDFGear 插件开发风险（需补充调研）

> ⚠️ **关键信息缺失**：PDFGear 是否开放插件 API？其 Electron 版本是否支持 WebExtensions？

**需 Vision 实施前确认**:

1. PDFGear 的插件扩展机制（是否有公开的 extension API？）
2. PDFGear 的 PDF.js 集成方式（原生 PDF.js 还是魔改版？）
3. PDFGear 是否支持 `chrome.runtime` API？

若 PDFGear 不支持插件，则退化为方案 C（文件监听）。

---

## 7. 下一步行动（Vision Handoff）

### Vision 任务包

**Objective**: 实现 Phase 1 MVP — PDFGear 阅读时间追踪

**DoD**:

- [ ] PDFGear Electron 插件可检测 PDF 打开事件并记录时长
- [ ] 数据正确写入 sidecar JSON 文件，格式符合 JSON Schema v1.0
- [ ] Zotero 插件可读取 sidecar JSON 并通过 `item.getField('readingTime')` 返回秒数
- [ ] MVP 测试用例 100% 通过（附录 A）

**File / Module Scope**:

```
pdfgear-reading-time/
├── src/
│   ├── main/                  # Electron main process
│   │   ├── index.ts           # 入口，监听 app.on('ready')
│   │   ├── pdf-open-detector.ts  # 检测 PDF 打开
│   │   ├── session-manager.ts   # 计时 + session 管理
│   │   └── sqlite-mapper.ts     # 路径 → itemKey 映射
│   ├── renderer/               # Electron renderer (PDF viewer)
│   │   ├── page-tracker.ts     # PDF.js pagechange 监听
│   │   └── preload.ts          # 安全 IPC bridge
│   └── shared/
│       ├── schema.ts           # JSON Schema + TypeScript types
│       └── constants.ts        # 端口、路径常量
├── zotero-plugin/
│   ├── plugin.ts              # Zotero 插件主入口
│   ├── reading-time-hook.ts   # hook 实现
│   └── schema.ts              # Zotero DB schema
└── docs/
    ├── API.md                 # Local HTTP API 文档
    └── SIDEKAR_SPEC.md        # sidecar JSON 规范
```

**Constraints**:

- 不修改 Zotero SQLite 原生表
- sidecar JSON 路径 = PDF 路径 + `_reading.json`
- Local HTTP API 固定端口 `51913`
- 不支持 DRM 加密 PDF

**Validation**:

- 运行 `npm test`，覆盖率 ≥ 80%
- 手动测试：Zotero 6.0 + PDFGear 3.x，打开 3 篇不同 PDF，累计时间误差 < 3s

---

## 附录

### A. MVP 测试用例

| # | 场景 | 输入 | 预期输出 | 优先级 |
|---|---|---|---|---|
| 1 | 打开 PDF，阅读 30s，关闭 | PDF 已导入 Zotero | `totalTimeSeconds = 30 (±1s)` | P0 |
| 2 | 同一 PDF 再次打开，阅读 60s | sidecar 已存在 | `totalTimeSeconds = 90 (±1s)` | P0 |
| 3 | 打开未导入 Zotero 的 PDF | PDF 路径无 itemKey | 静默跳过，无报错，无 sidecar | P0 |
| 4 | 快速翻页（每页 < 2s） | 10 页各停留 1s | 低于 2s 的页不计入页级数据 | P1 |
| 5 | PDFGear 崩溃未正常关闭 | session 未 flush | 最多丢失 ≤ 60s 数据 | P1 |

### B. Zotero API 关键端点（方案 D 浏览器扩展用）

```
Base: https://api.zotero.org

认证: Header: Zotero-API-Key: {key}

GET  /users/{userID}/items/{itemKey}
     → 获取 item 元数据（含 children，可找附件）

GET  /users/{userID}/items/{itemKey}/children
     → 获取附件列表

PATCH /users/{userID}/items/{itemKey}
      Body: { "data": { "readingTime": 3600 } }
      → 更新自定义字段（需字段已在 Zotero 中注册）
```

### C. PDFGear 技术栈（待 Vision 补充调研）

> ⚠️ 根据公开信息，PDFGear 基于 Electron + PDF.js 构建，但具体版本和插件 API 需 Vision 实施前通过官方文档或逆向工程确认。

---

## 补充章节：跨阅读器适配分析

### 1. 主流 PDF 阅读器技术栈梳理

| 阅读器 | 技术栈 | 插件/扩展支持 | 插件类型 | 可行性 |
|---|---|---|---|---|
| **PDFGear** | Electron (Chromium + Node.js) | ⚠️ 理论上可扩展 | WebExtensions 或 Electron 原生模块 | ✅ MVP 主方案 |
| **UPDF** | Flutter（移动端）+ Native（桌面端） | ❌ 无公开插件 SDK | — | ⚠️ 需重建 |
| **Xodo** | Native（Windows/UWP） | ❌ 无桌面插件 API | Chrome 扩展（仅浏览器内） | ⚠️ 无法做桌面插件 |
| **Foxit PDF Reader** | Native C++ | ✅ 正式 Plugin SDK | `.fpi` DLL 插件（C/C++ SDK） | ✅ 技术可行，但工作量大 |
| **Sumatrapdf** | Native C++（Win32） | ❌ 无公开插件 SDK | 仅外部命令行集成 | ❌ 不支持 |
| **PDF Expert** | Native macOS（Readdle） | ❌ 无公开插件 SDK | URL Schemes + AcroForms 脚本 | ❌ 不支持 |
| **Preview** | Native macOS（AppKit） | ❌ 无插件架构 | 系统级 QuickLook 框架 | ❌ 完全不支持 |
| **Adobe Acrobat** | Native C++ / PDF Library | ✅ 正式 Plugin SDK | `.api` / `.plugin`（C/C++） | ✅ 技术可行，门槛极高 |

**结论摘要：**

- **Electron based**: PDFGear — 唯一支持类 WebExtensions 插件生态的候选
- **Native with SDK**: Foxit、Adobe — 可开发插件，但需 Native C++ 能力，门槛高
- **Native without SDK**: UPDF、Xodo（桌面）、Sumatra、PDF Expert、Preview — **完全不支持第三方插件**
- 能做"阅读时间追踪"的阅读器极为有限，**PDFGear 是目前最具插件可行性的选择**

---

### 2. 跨阅读器移植难度评估

> 假设：PDFGear 插件 MVP 已完成，现在要迁移到其他阅读器。

#### 2.1 UPDF（Native + Flutter，无插件 API）

**结论：无法复用，必须重建。**

| 维度 | 说明 |
|---|---|
| 技术栈差异 | PDFGear（Electron/Web）→ UPDF（Flutter 移动 + Native 桌面）|
| 插件 API | ❌ UPDF 无任何公开的插件扩展接口 |
| 代码复用率 | **0%** — 没有任何可移植的代码资产 |
| 重建工作量 | **XL（Extra Large）** |
| 重建内容 | 需为 UPDF 重新实现完整的 Tracker，数据模型不变，但前端代码 100% 需重写 |
| 关键风险 | UPDF 的桌面版和移动版技术栈可能不一致，需要分别研究，额外增加不确定性 |

**明确答复用户担忧**：基于 PDFGear 插件开发 UPDF 插件 **完全不可行**。这不是移植，而是从头开发另一个独立产品。

#### 2.2 Xodo（Windows/Android Native，无插件 API）

**结论：无法做可靠的页级追踪。**

- Xodo 的 Chrome 扩展只能编辑/转换 PDF，无法获取页级阅读事件
- 桌面版无插件 API
- 若用户使用 Xodo 桌面版，只能退化为**方案 C（文件系统监听）**，精度降至秒级 open-close，无法做到页级
- 重建工作量：**L（Large）** — 即使做文件监听方案，仍需适配 Xodo 的进程名识别和文件句柄行为

#### 2.3 macOS Preview

**结论：完全无法开发插件。**

- Preview 是 macOS 系统应用，无任何插件扩展点
- 只能通过系统级 Accessibility API 或文件监听（FSEvents）推断阅读行为
- 精度极低，且 macOS SIP 可能阻止部分 FSEvents 事件
- 重建工作量：**L-XL**（系统级 hack，稳定性差，不建议投入）

---

### 3. "阅读器抽象层"方案可行性分析

#### 3.1 Phase 2 前置到 MVP 的建议：**强烈建议**

**当前规划中抽象层放在 Phase 2，但这是一个重大架构失误。**

#### 理由 1：接口抽象的成本在 MVP 阶段极低

MVP 阶段的核心 Tracking 逻辑（计时、session 管理、数据写入）与具体阅读器无关。只需要：

```typescript
// 抽象接口（极简）
interface ReaderAdapter {
  /** 当前打开的 PDF 文件路径 */
  getCurrentPDFPath(): string | null;
  /** 当前页码（0-based），-1 表示未知 */
  getCurrentPage(): number;
  /** 监听页码变化事件 */
  onPageChange(callback: (page: number) => void): void;
  /** 监听文档关闭事件 */
  onDocumentClose(callback: () => void): void;
}
```

PDFGear 对应的 Adapter 实现不过 50-80 行代码。**推迟到 Phase 2 等于在已经有完整实现之后再做重构，浪费更大。**

#### 理由 2：用户担忧（PDFGear → UPDF）本质上是架构问题

用户在选 PDFGear 时就在担心"万一要换"，这说明抽象层不是"未来优化"，而是**降低用户决策风险的关键信任锚点**。

如果在 MVP 里把 `ReaderAdapter` 接口做进去，用户会感知到："我的阅读时间数据是 ReaderAdapter 的产出，切换阅读器只是换个 adapter，数据不动"。这比 Phase 2 再做对用户的价值高得多。

#### 理由 3：Phase 2 本身就有"多阅读器兼容"任务

Phase 2 计划里明确写了：
> "抽象 reader interface，支持 Sumatrapdf / Foxit（若有插件 API）"

既然 Phase 2 注定要做这件事，提前到 Phase 1 的成本几乎为零（不过是多一个 interface 文件 + 一个 adapter），但收益显著。

#### 3.2 抽象层前置的具体建议

**MVP 阶段实现：**

```
src/
├── adapters/
│   ├── reader-adapter.interface.ts   # 接口定义（10-15 行）
│   └── pdfgear.adapter.ts            # PDFGear 实现（50-80 行）
├── core/
│   ├── session-manager.ts             # 核心计时逻辑（与阅读器无关）
│   └── data-writer.ts                # sidecar JSON 写入（与阅读器无关）
```

**Phase 2 新增：**
- `foxit.adapter.ts`（若 Foxit SDK 可用）
- `filesystem-fallback.adapter.ts`（对应方案 C，作为无插件阅读器的兜底）

**数据模型不变**：所有 adapter 输出统一的 session/page 数据格式，adapter 可插拔，Zotero 端无感知。

---

### 4. 方案修正建议

#### 修正 1：将 ReaderAdapter 接口前置到 Phase 1（M）

这是本补充分析**最重要的建议**。

**改动量**：极小（1 个 interface 文件 + 1 个 adapter 实现文件）
**收益**：
- 消除用户"被 PDFGear 锁定"的顾虑
- 为 Phase 2 扩展 Foxit 等阅读器铺平道路
- 核心逻辑（计时、session、数据写入）从第一天就与阅读器解耦

#### 修正 2：重新评估 UPDF 作为目标阅读器

**UPDF 不适合作为任何阶段的插件目标**，原因：
- 无插件 API
- 技术栈（Flutter + Native）与 Electron 不兼容
- Superace 官方无任何开发者生态文档

如果用户将 UPDF 视为长期首选阅读器，当前方案（PDFGear 插件）**完全无法满足**，需要在产品层面与用户明确：
> "Zotero 阅读时间追踪插件目前仅支持 PDFGear。如果你的主力阅读器是 UPDF，需要等到 UPDF 官方推出插件生态，或者接受纯文件系统监听的低精度方案。"

**这不是技术债务，是产品定位问题。**

#### 修正 3：Foxit 是除 PDFGear 之外唯一有正式 Plugin SDK 的阅读器（L）

如果 Phase 2 要做多阅读器，Foxit 是唯一有商业级 SDK 支持的选项：
- 优点：正式 C/C++ Plugin SDK，文档完整，功能稳定
- 缺点：需要 Native C++ 能力，与 Electron 技术栈完全不同，代码无法复用
- 建议：Phase 2 评估 Foxit 时，需要单独评估投入产出比

#### 修正 4：macOS Preview 用户无解

如果用户是 macOS Preview 重度用户，当前方案对其完全不适用。需要在产品文档中明确 **macOS Preview 不支持**。

---

### 5. 综合结论

| 问题 | 结论 |
|---|---|
| PDFGear → UPDF 是否容易？ | ❌ **完全不可能**，技术栈不同，无插件 API，需 100% 重建 |
| PDFGear → Xodo 是否容易？ | ❌ 不支持，无法做页级追踪 |
| PDFGear → macOS Preview？ | ❌ 不支持 |
| Phase 2 抽象层是否应前置？ | ✅ **强烈建议**，成本极低，收益显著 |
| MVP 方案是否需要调整？ | 建议小调整：增加 ReaderAdapter 接口，PDFGear adapter 作为默认实现，Phase 2 扩展时直接新增 adapter |
| UPDF 用户怎么办？ | 诚实告知：当前方案不支持 UPDF，若坚持需等待 UPDF 开放插件生态或接受低精度 fallback |

---

**执行建议**：Vision 在 Phase 1 实施时，将 ReaderAdapter 接口作为第一个交付物，PDFGear adapter 作为第一个实现，核心计时逻辑完全与 adapter 解耦。这样 Phase 2 新增 Foxit/Sumatra adapter 时，核心代码零改动。

建议 Vision 执行以下调研任务：

1. `pdfgear --version` 或 About PDFGear 确认 Electron 版本
2. 解压 `PDFGear.app/Contents/Resources` 检查 `manifest.json` 或 `chrome-extension` 配置
3. 搜索 `pdfgear extension api` 或 `pdfgear plugin development` 官方文档
4. 若无公开 API，考虑基于 PDFGear 的 Electron fork 方式（需确认许可证）
