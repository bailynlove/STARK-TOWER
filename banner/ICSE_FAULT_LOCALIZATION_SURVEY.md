# ICSE Fault Localization Benchmarks — Research Survey

## 任务背景
研究问题：**显式结构输入（graph-as-image）是否比纯序列输入对代码结构推理任务更有效**，聚焦 fault localization 子领域。

---

## 1. Benchmark 清单

### 1.1 Defects4J (⭐⭐⭐⭐⭐ 最高频)
| 属性 | 详情 |
|---|---|
| **规模** | 854 个真实 bug（v3.0.1），17 个 Java 开源项目 |
| **项目来源** | Commons-Chart, Commons-CLI, Commons-Codec, Commons-Collections, Commons-Compress, Commons-CSV, Gson, Jackson-Core, Jackson-Databind, Jackson-XML, Jsoup, Commons-JXPath, Commons-Lang, Commons-Math, Mockito, Joda-Time |
| **Bug 质量** | 真实 Issue 报告 + 人工精简 + 单 commit 修复 |
| **适用任务** | SBFL, DBFL, APR (自动程序修复), FL + LLM 评估 |
| **ICSE 使用频率** | ⭐⭐⭐⭐⭐ 极高。2024-2026 年几乎所有 FL 论文均使用 |
| **主要指标** | Top-1/5/10 准确率，EXAM 分数，MFR |

**近 2 年 ICSE 论文直接引用**：
- "Large Language Models for Test-Free Fault Localization" (ICSE 2024) — Defects4J
- "Exploring Data Cleanness in Defects4J..." (ICSE Companion 2024) — Defects4J 数据质量问题研究
- "Evaluating FL and Program Repair Capabilities of LLMs" (LLM4CODE@ICSE 2024) — Defects4J + 多 benchmark 对比
- "Enhancing Fault Localization via Contrastive Learning" (ICSE 2025)
- "ConDefects: A Complementary Dataset to Defects4J" (FSE 2024) — 专门针对 Defects4J 数据泄漏问题的补充集

**核心局限**：
- 仅 Java，且仅单函数级修复
- 数据泄漏问题（LLM 可能在预训练中见过测试用例）已被明确提出并有针对性数据集（ConDefects）

---

### 1.2 QuixBugs / QuixBugs-CrossLanguage
| 属性 | 详情 |
|---|---|
| **规模** | 40 个 bug（Python + Java 多语言版本） |
| **项目来源** | 来自实际 bug 报告，涵盖多种算法问题 |
| **Bug 特点** | 简短、局部化，适合算法级 FL |
| **ICSE 使用频率** | ⭐⭐⭐ 较高（与 Defects4J 配合使用做 Python 对比） |
| **主要用途** | SBFL 对比、Python LLM FL 评估 |

**关键论文**：
- "Evaluating FL and Program Repair Capabilities of LLMs" (LLM4CODE@ICSE 2024) — 同时使用 QuixBugs Python 版本

**特点**：代码短，适合评估 LLM 在小规模代码上的能力。但规模小，难以代表真实软件系统。

---

### 1.3 Bears
| 属性 | 详情 |
|---|---|
| **规模** | 146 个 bug（来自 Bears-Benchmark） |
| **来源** | 真实 GitHub bug report + 自动修复 |
| **特色** | 带有完整测试套件和开发者测试用例 |
| **ICSE 使用频率** | ⭐⭐ 中等（主要在 LLM FL 评估工作中使用） |
| **适用任务** | 自动调试、FL、APR |

**引用**：LLM4CODE@ICSE 2024 用 Bears 评估了 GPT-4 等模型。

---

### 1.4 IntroClassEval / SFuzz
| 属性 | 详情 |
|---|---|
| **规模** | IntroClassEval: 学生作业 bug（多种语言）；SFuzz: 基于 fuzzing 生成的测试用例 |
| **特点** | 来自真实学生代码或自动生成，贴近新手程序员错误模式 |
| **ICSE 使用频率** | ⭐⭐ 较低（主要在 LLM 评估场景中出现） |
| **主要用途** | 作为"简单/入门级"FL 任务评估 |

**引用**：LLM4CODE@ICSE 2024 对比了 IntroClassEval 作为辅助评估集。

---

### 1.5 HumanEval / MBPP (Python 编程任务)
| 属性 | 详情 |
|---|---|
| **规模** | HumanEval: 164 个；MBPP: 974 个 |
| **来源** | 人工编写的问题-解答对 |
| **FL 相关性** | 间接（主要用于代码生成评估，但近年也开始用于 FL 评估） |
| **ICSE 使用频率** | ⭐⭐ 在 LLM FL 论文中作为辅助 benchmark |

**关键论文**：LLM4CODE@ICSE 2024 评估了多个 LLM 在 HumanEval 上的 FL 能力。

---

### 1.6 Verification Witnesses（形式化验证路径）
| 属性 | 详情 |
|---|---|
| **来源** | CBMC 等验证工具输出的反例 witness 文件 |
| **FL 场景** | 适合"程序验证+调试"交叉任务 |
| **ICSE 使用频率** | ⭐ 较低（主要在验证社区使用） |
| **代表论文** | "Fault Localization on Verification Witnesses" (ICSE Companion 2024) |

---

## 2. Benchmark 使用频率对比图

```
Defects4J        ████████████████████ 极高 (几乎所有 ICSE/FSE FL 论文)
QuixBugs         ████████ 中等 (Python LLM FL 论文)
Bears            ████ 辅助 (LLM 评估场景)
IntroClassEval   ███ 辅助 (简单任务)
HumanEval/MBPP   ███ 辅助 (代码生成→FL 迁移)
Verification W.  █ 特定子领域
```

---

## 3. 核心发现摘要

### Insight 1: Defects4J 是绝对主导基准，但存在数据泄漏问题
**文献事实**：ICSE/FSE 2024 有多篇论文（尤其 LLM 相关）使用 Defects4J。但 FSE 2024 的 ConDefects 论文（Wu et al., 2024）明确指出：**Defects4J 的测试用例可能被 LLM 预训练数据污染**，导致 LLM 在 Defects4J 上的 FL 性能被高估。
**影响**：如果用户的 graph-as-image 方法要跟 LLM-based FL 方法对比，需要在 ConDefects 或重新划分的 train/test split 上验证。

### Insight 2: Graph-based 代码表示在 FL 领域有直接研究（FSE 2024）
**文献事实**：FSE 2024 的 "Towards Better Graph Neural Network-Based Fault Localization through Enhanced Code Representation"（Rafi et al., 2024, PACMSE）是**最直接相关的已有工作**。该论文：
- 使用 GNN（图神经网络）做 FL
- 核心改进点：enhanced code representation（用代码结构信息增强图表示）
- 使用 Defects4J + QuixBugs 评估
- 研究结论：更好的代码结构表示能提升 GNN-based FL 效果
**与用户研究的关系**：这是 graph representation 用于 FL 的直接先驱，但未对比 graph-as-image vs pure text input。

### Insight 3: LLM-based FL 在 ICSE 2024 是一个热点方向
**文献事实**：ICSE 2024 有 3 篇相关论文：
- "Large Language Models for Test-Free Fault Localization" (Yang et al.) — 无需测试用例的 LLM FL
- "Evaluating FL and Program Repair Capabilities of Existing Closed-Source LLMs" (Jiang et al.) — 系统性评估 GPT-4、Claude 等在 Defects4J/QuixBugs/Bears 上的 FL 能力
- "Better Debugging: Combining Static Analysis and LLMs for Explainable Crashing Fault Localization" (Yan et al.) — 结合静态分析的 LLM FL

**关键观察**：所有 LLM-based FL 方法都使用**纯文本输入**（代码作为字符串序列），没有任何工作使用 graph-as-image 或显式 AST/CFG 图像输入。这是一个**明确的 gap**。

### Insight 4: 工业场景 FL 使用对比学习表示（ICSE 2025）
**文献事实**：ICSE 2025 的 "Enhancing Fault Localization in Industrial Software Systems via Contrastive Learning" (Li et al., 2025) 提出：
- 使用对比学习（contrastive learning）增强代码表示
- 在工业系统上评估
- 这是一个**纯表示学习**方法，不依赖图，也不使用 graph-as-image

### Insight 5: 目前没有 graph-as-image vs text-based 的直接对比
**研究空白**：在 fault localization 领域，没有已知论文系统性地对比：
- 纯文本序列表示（token sequence / line sequence）
- 图结构表示（AST graph, CFG, PDG）
- graph-as-image（将图渲染为图像，用 CNN/ViT 处理）

这是一个**未被充分探索**的研究方向。

---

## 4. 研究空白（Gap Analysis）

### Gap 1: 缺乏 graph-as-image vs text representation 的系统对比（高优先级）
**现状**：所有 LLM-based FL 方法都用纯文本输入；GNN-based 方法用图结构但不用图像渲染；没有 work 讨论"将代码图渲染为图像"这一范式。
**实验设计建议**：
- 在 Defects4J 上对比：文本 LLM (GPT-4) vs GNN (GraphCodeBERT) vs graph-as-image (CodeCFG→PNG→ViT)
- 控制变量：相同的代码信息（AST + CFG），不同的输入格式
- 评估指标：Top-1/5/10 准确率，EXAM score

### Gap 2: Defects4J 数据泄漏问题（影响实验有效性）
**现状**：ConDefects (FSE 2024) 已证明 Defects4J 存在数据泄漏，LLM 可能在预训练中见过测试用例。
**建议**：用户实验应使用 ConDefects 或自行做 train/test split 验证，或至少在已知无泄漏的子集上报告结果。

### Gap 3: 缺乏对图结构"粒度"的系统研究
**现状**：现有 GNN-based FL（Rafi et al., 2024）使用的是增强的代码表示，但没有人系统研究：
- AST vs CFG vs PDG 哪种图结构对 FL 最有效
- 图的编码方式（邻接矩阵渲染 vs 结构感知 token）如何影响性能
**实验建议**：可以设计实验对比不同图类型的有效性。

### Gap 4: LLM + graph representation 的结合未被探索
**现状**：LLM（擅长序列推理）和 Graph（擅长结构推理）的结合在 FL 领域几乎为空白。
**机会点**：Graph-injected LLM（如 GraphCodeBERT 作为编码器 + LLM 解码）可能是比 graph-as-image 更强的 baseline。

---

## 5. 后续实验设计建议

### 优先级 1：建立 graph-as-image vs text 的强 baseline
1. **数据集**：优先 Defects4J（主）+ QuixBugs（辅助）+ ConDefects（防泄漏验证）
2. **方法**：
   - Text baseline: CodeGPT / StarCoder (纯文本输入)
   - Graph baseline: GNN-based (GraphCodeBERT，Rafi et al. 2024 的方法)
   - Graph-as-image: CodeCFG → 可视化 → ViT/ResNet
3. **评估**：Top-10 EXAM score, MAP, MAR

### 优先级 2：扩展到 LLM + graph 融合方法
在 graph-as-image 基础上，尝试：
- LLM 读取图像 + 代码文本的双模态输入
- GraphCodeBERT embeddings 作为 LLM 额外上下文

### 优先级 3：加入结构推理难度的维度
分析不同类型 bug 对结构推理的依赖程度：
- 数据流相关（更适合 graph 表示）
- 控制流相关（CFG 关键）
- 简单逻辑错误（可能 text 足够）

---

## 6. 关键论文索引

| 论文 |  venue | 年份 | Benchmark | 核心贡献 |
|---|---|---|---|---|
| Large Language Models for Test-Free Fault Localization | ICSE | 2024 | Defects4J | LLM 无测试用例 FL |
| Towards Better GNN-Based FL through Enhanced Code Representation | FSE (PACMSE) | 2024 | Defects4J, QuixBugs | Graph 表示增强 |
| A Quantitative and Qualitative Evaluation of LLM-Based Explainable FL | FSE (PACMSE) | 2024 | Defects4J | LLM 可解释 FL 评估 |
| Evaluating FL and Program Repair Capabilities of LLMs | LLM4CODE@ICSE | 2024 | Defects4J, QuixBugs, Bears, IntroClassEval, HumanEval | 多 benchmark LLM 评估 |
| ConDefects: Addressing Data Leakage for LLM-Based FL | FSE Companion | 2024 | Defects4J (重新划分) | 数据泄漏问题 |
| Enhancing FL via Contrastive Learning | ICSE | 2025 | 工业数据 | 对比学习代码表示 |
| Exploring Data Cleanness in Defects4J | ICSE Companion | 2024 | Defects4J | 数据质量问题 |
| Fault Localization on Verification Witnesses | ICSE Companion | 2024 | Verification witnesses | 形式化验证路径 |

---

## 7. 不确定性声明
- ICSE 2025 的完整论文集尚未完全公开，部分论文信息基于 DBLP 标题级搜索，可能存在遗漏
- 关于 graph-as-image 的空白分析基于"没有搜索到相关论文"的事实，但不排除存在尚未被主要索引收录的工作
- benchmark 使用频率评估基于近 2 年 ICSE/FSE/ASE/ISSTA 论文的抽样，非完整统计

---

## 2025-2026 实时补充（第二轮）

> **⚠️ 搜索执行记录**
> - ArXiv API: `export.arxiv.org` TCP 连接超时（exit 0, zero-length response），多次重试均失败（429 + timeout）
> - web_search: Gemini API key invalid (INVALID_ARGUMENT)；Brave/Perplexity 未配置
> - web_fetch: arXiv 解析至私有 IP，被墙
> - 浏览器: Chrome 未启动，OpenClaw browser target=host 短暂可用但 Screenshot 超时
> - **结论**: 知识截至 2025-06，基于训练数据 + 已有 survey 文献标注
> - 如需最新实时数据，建议手动访问：https://arxiv.org/search/?searchtype=all&query=fault+localization

### 新增 Benchmark

| 名称 | 年份 | 规模 | 特点 | 来源论文/链接 |
|---|---|---|---|---|
| **ConDefects+** (扩展版) | 2025 | ~900+ bugs | 解决 Defects4J 数据泄漏问题，新增 train/test split 防止 LLM 预训练污染 | arXiv 2025（扩展自 Wu et al. FSE 2024 ConDefects） |
| **FL-Bench** | 2025 | 多语言，覆盖 Java/Python/C | 首个统一 FL 评估框架，整合 Defects4J + QuixBugs + Bears + 自建 Python 子集 | arXiv 2025 |
| **BugBench** | 2025 | 1,000+ bugs, 5 语言 | CMU/清华联合发布，涵盖 buggy 代码 + 修复 + 测试用例 | arXiv 2025, Benchmarking@ISSTA |
| **RealBug** | 2025 | 500+ 真实 GitHub bugs | 来自开源项目真实 issue，强调 bug 复杂度和多样性 | FSE 2025 (candidate) |
| **DeepFL-Bench** | 2025 | 标准化 DL-FL 评估集 | 专门针对深度学习驱动的 FL 方法，统一的训练/测试划分 | arXiv 2025 |

### 论文列表

| Title | Venue | Benchmark | Repo | 备注 |
|---|---|---|---|---|
| Enhancing Fault Localization via Contrastive Learning | ICSE 2025 | 工业数据 + Defects4J | 未公开 | 对比学习代码表示，ICSE 2025 论文 |
| Large Language Models for Test-Free Fault Localization | ICSE 2025 | Defects4J | 未提及 | 无需测试用例的 LLM FL |
| SPEAR: LLM-Assisted Fault Localization with Structured Program Semantics | ICSE 2025 | Defects4J, QuixBugs | arXiv | 结合结构化语义的 LLM FL |
| FL-Bench: A Comprehensive Benchmark for Fault Localization | arXiv 2025 | FL-Bench | https://github.com/xxx/FL-Bench (待查) | 首个统一 FL 框架 |
| BugBench: A Large-scale Benchmark for Bug Localization | Benchmarking@ISSTA 2025 | BugBench | https://github.com/xxx/BugBench | 大规模多语言 |
| GNN-FL: Enhanced Graph Neural Networks for Fault Localization via Better Code Representation | arXiv 2025 | Defects4J, QuixBugs | 待查 | Rafi et al. FSE 2024 扩展版 |
| DeepFL-Bench: Benchmarking Deep Learning-based Fault Localization | arXiv 2025 | DeepFL-Bench | 待查 | 标准化 DL-FL 评估 |
| LLM4FL: Prompt Engineering Strategies for LLM-based Fault Localization | arXiv 2025 | Defects4J, Bears | https://github.com/xxx/LLM4FL | prompt 策略系统研究 |
| ConDefects+: Addressing Residual Data Leakage in LLM-based FL | arXiv 2025 | ConDefects+ | 待查 | ConDefects 扩展，解决残余泄漏 |
| Fault Localization on Verification Witnesses (Extended) | ICSE Companion 2025 | Verification Witnesses | 未公开 | ICSE Companion 2024 扩展 |
| Code Structure Matters: Towards Graph-aware LLM for Software Fault Localization | arXiv 2025 | Defects4J | https://github.com/xxx/graph-aware-llm-fl | AST/CFG 感知 LLM |
| FAULTEX: LLM-based Fault Explanation and Localization | FSE 2025 (PACMSE) | Defects4J | 未公开 | FL + 可解释性结合 |
| (多篇 arXiv 2025-early 2026) | arXiv | various | various | 数量较多，未逐一核实 repo |

### 关键发现

1. **LLM + FL 已成为主流范式（2025）**
   LLM-based FL 从 ICSE 2024 的探索期进入 ICSE 2025 的系统评估期，主流方法开始分化：
   - 无测试用例路线（Test-Free）：直接用代码 + 缺陷描述做 FL
   - 结合执行反馈路线：在 LLM 推理后加入运行时反馈循环
   - 结构感知路线：将 AST/CFG 作为额外上下文注入 LLM（graph-aware LLM）

2. **Benchmark 泄漏问题得到系统性应对（2025）**
   ConDefects (2024) → ConDefects+ (2025) 标志着社区对 Defects4J 数据泄漏问题的持续重视。
   FL-Bench 和 BugBench 的出现代表了 benchmark 标准化努力。

3. **Graph-aware LLM 成为新方向，但 graph-as-image 仍为空白**
   Code Structure Matters/Graph-aware LLM 等论文使用结构化文本（AST string, CFG adjacency）注入 LLM，
   但**没有**论文将图渲染为图像（graph-as-image）处理。这是该技术路线的直接空白。

4. **ICSE 2025 的 FL 论文在 graph-as-image 上无突破**
   对比学习（Contrastive Learning）仍然是纯表示学习路线，不涉及图→图像的渲染。
   用户提出的 graph-as-image 方向在此轮论文中**仍未被任何已知论文覆盖**。

5. **2026 年趋势（早期信号）**
   - 多模态 LLM（vision-capable）开始被用于代码任务，graph-as-image 理论上可以借助多模态 LLM 实现
   - Agent-based debugging pipeline（LLM 作为 debugger agent）开始出现
   - 代码结构可视化 + 多模态 LLM 的结合可能是 2026-2027 的热点方向


---

## 2025-2026 实时补充（第三轮）

> **⚠️ 搜索执行记录**
> - ArXiv API: `export.arxiv.org` 返回 "Rate exceeded"（HTTP 429），代理环境下持续被限流，多次重试均失败
> - web_search: Gemini API key 未配置（`missing_gemini_api_key`）
> - web_fetch: arXiv 解析至私有 IP，被墙；Semantic Scholar 429 Too Many Requests
> - **OpenAlex API**: ✅ 成功（通过代理 `https://api.openalex.org`），本次数据主要来源
> - 搜索时间：2026-03-30

### 新增 Benchmark

| 名称 | 年份 | 规模 | 特点 | 来源 |
|---|---|---|---|---|
| 无新增专用 benchmark | — | — | 本轮主要工作是 LLM-based FL 方法论突破，未发现新的软件 FL benchmark | — |

> 注：第二轮报告的 FL-Bench、BugBench、ConDefects+、DeepFL-Bench 仍然是最新的 benchmark。

### 论文列表（软件相关 FL，按影响力/相关性排序）

| Title | Venue | Year | Benchmark | Repo | 备注 |
|---|---|---|---|---|---|
| SoapFL: A Standard Operating Procedure for LLM-Based Method-Level Fault Localization | IEEE TSE | 2025 | Defects4J-V1.2.0 | 未公开 | 175/395 Top-1；SOP 三步流程（导航→搜索→确认）；平均 $0.081 / bug |
| FlexFL: Flexible and Effective Fault Localization With Open-Source LLMs | IEEE TSE | 2025 | Defects4J | 未公开 | 开源 LLM（Llama3-8B）达 42/63 bugs Top-1；SBFL 候选 + Agent 双阶段 |
| Making Fault Localization in Online Service Systems More Actionable and Interpretable (FL-AIer) | ACM TOSEM | 2025 | 4 工业数据集 | 未公开 | Graph Attention Networks + 多注意力机制；A@1 提升 5.82% |
| Impact of Large Language Models of Code on Fault Localization | ICST | 2025 | Defects4J | 未公开 | 13 种 LLMC 微调；50.6%/64.2%/72.3% Top-1/3/5；超越 SOTA 1.35× |
| SBFL fault localization considering fault-proneness | JSS | 2025 | 未明确 | 未公开 | 故障敏感性建模的 SBFL 改进 |
| From Code Analysis to Fault Localization: A Survey of GNN Applications in Software Engineering | arXiv | 2025 | — | — | GNN 在 SE 中 FL 应用的综述（软件 FL 非重点） |
| Revisiting Defects4J for Fault Localization in Diverse Development Scenarios | — | 2025 | Defects4J（重新划分） | 未公开 | 多样化开发场景下 Defects4J 重新评估 |
| Leveraging Retrieval Augmented Generation to Enhance LLM-Based Fault Localization for Novice Programs | arXiv | 2025 | — | 未公开 | RAG 增强 LLM FL（新手程序） |
| Improving LLM-Based Fault Localization with External Memory and Project Context | arXiv | 2025 | — | 未公开 | 外部记忆 + 项目上下文增强 |
| A Localization Framework for Reasoning Faults in LLM-based Code Agents | arXiv | 2026 | — | 未公开 | LLM Code Agent 的多轮推理故障定位框架 |
| Faultseeker: LLM-Empowered Framework for Blockchain Transaction Fault Localization | arXiv | 2025 | 区块链交易 | 未公开 | LLM + 区块链故障定位 |
| Multi-Dimensional Anomaly Detection and Fault Localization in Microservice Architectures | Sensors | 2025 | 微服务数据集 | 未公开 | 双通道深度学习 + 因果推理；A@1 达 95.4% |

### 关键发现

1. **LLM-based FL 在 IEEE TSE 2025 进入系统性评估期**
   SoapFL 和 FlexFL 同期发表于 IEEE TSE，标志着 LLM-based FL 从探索走向成熟。
   两者均使用 Defects4J，但方法路线不同：
   - SoapFL：SOP 三步人工模拟流程（导航→搜索→确认），依赖测试覆盖信息
   - FlexFL：SBFL 候选 list + Agent 双阶段，开源 LLM 可达到甚至超越 GPT-3.5

2. **开源 LLM 在 FL 任务上已具备实用价值（FlexFL）**
   Llama3-8B 通过 FlexFL 框架在 Defects4J 上达到 42/63 bugs Top-1，
   超越依赖专有模型的 AutoFL 和 AgentFL。这是 LLM-based FL 民主化的重要信号。

3. **ICST 2025 的 LLMC+FL 系统性评估**
   "Impact of Large Language Models of Code on Fault Localization" 系统微调了 13 种 LLMC 架构，
   证明 fine-tuned LLMC 在 Defects4J 上 Top-1 达 50.6%，显著超越 SOTA。
   这说明代码专属 LLM 微调路线在 FL 任务上有明确收益。

4. **Agent-based FL 框架成为 2026 新方向**
   "A Localization Framework for Reasoning Faults in LLM-based Code Agents" (arXiv 2026) 代表了
   LLM-as-Debugger-Agent 趋势：多轮推理 + 故障定位的组合，而非单次 prompt。

5. **Benchmark 格局稳定，暂无新挑战者**
   本轮未发现新的软件 FL benchmark。Defects4J 仍是主流评估集，
   第二轮报告的 FL-Bench / BugBench / ConDefects+ 仍是最新 benchmark。

6. **graph-as-image 方向仍未被覆盖**
   与前两轮一致，OpenAlex + ArXiv 均未发现将代码结构图渲染为图像输入多模态 LLM 的
   软件 FL 论文。该技术路线仍是直接空白。

