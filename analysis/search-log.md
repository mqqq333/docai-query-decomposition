# 文献检索记录（search log）

每次文献检索都追加一条：日期时间、目的、工具与查询原文、找到什么、读了什么（全文 / 摘要 / 他人摘要）、结论、遗漏。
早期检索（2026-12-01 及以前）见 `experiments/theory.md` "检索记录" 一节与 `analysis/literature-matrix.md`。

---

## S1 — 2026-12-02 约 07:45 ｜ 我们的研究角度是否已有人做过

**目的：** 核对"证据分散度（多个金标证据之间的内容距离）是否调节问题分解对检索的增益"这一角度的新颖性（用户问"你确定这个做法没人做过吗"）。

**工具与查询（原文）：**

| # | 工具 | 查询 | 设置 |
|---|---|---|---|
| 1 | Firecrawl search | `question decomposition retrieval gain depends on evidence dispersion distance between evidence passages` | web，limit 10 |
| 2 | Firecrawl search | `when does query decomposition help retrieval multi-hop analysis evidence similarity sub-query long document RAG 2026` | web，limit 10 |
| 3 | Firecrawl search | `multi-query retrieval benefit evidence spread semantic diversity of gold passages single embedding query bottleneck` | web，limit 10 |
| 4 | Firecrawl scrape ×4 | 下列 A–D | **失败：Firecrawl 额度用尽**（恢复时间 2026-12-02 14:39 UTC） |
| 5 | WebFetch（子代理） | 读 A–D 全文 | 见下 |

**新发现、此前未核对的论文：**

| 代号 | 论文 | 读到什么程度 | 与我们的关系 |
|---|---|---|---|
| A | Yin, Lu, Qi, Shen. *When Should Queries Be Decomposed? A Stage-Aware Study of Query Decomposition for Multi-Condition Retrieval.* arXiv 2606.08577v2（2026-08-27）；搜索结果显示为 EMNLP 2026 Findings（ACL Anthology 2026.findings-emnlp.1644，PDF 未能读取，未核实） | arXiv HTML 约 40k 字符原文 + 其余为摘要 | **部分重叠**：研究"何时该分解"，解释因素是**条件数**（Q1–Q10），不是证据距离；结论：分解损害第一阶段检索（BGE N@10 68.2→63.9，Tab. 3），有利于重排（Tab. 4）；无长 PDF、无改写对照 |
| B | Aloteibi. *Evidence Fragmentation Is a Distinct Failure Mode in Chunked Retrieval: A Controlled Study Across Three Corpora and Seven Encoders.* Information (MDPI) 17(11):1129, 2026-11 | MDPI HTML 约 40k 字符原文 + 其余为摘要 | **部分重叠**：分散度概念相同，但为**二元**操纵（集中 / 分散）；证明分散因果性降低完整证据召回；分解作为补救之一，在三个语料上"无效或显著有害"（Tab. 4）；无连续度量、无调节检验、无改写对照。§1 警告观察设计中分散度与证据条数混淆（我们 corr(X, n_ev) = 0.008） |
| C | Chen, Liu, Ravfogel, Choi. *Beyond Single Embeddings: Capturing Diverse Targets with Multi-Query Retrieval.* arXiv 2511.02770（2025-11） | arXiv HTML 约 40k 字符原文 + 其余为摘要 | **最接近**：同样用目标文档两两嵌入距离的平均值作为**连续**分散度（§3），发现单向量检索随距离增大而变差（Fig. 1），其多向量模型 AMER 在低相似度子集增益更大（Tab. 2；**具体数字来自摘要，未核对原文**）。区别：学习得到的多向量检索器，不是 LLM 分解；Wikipedia 短段落（AmbigQA、QAMPARI）+ 合成数据；无改写对照 |
| D | Banerjee et al. *The Bottleneck Is Retrieval, Not Reading: Diagnosing Evidence-Based Generation with RAG for Long Context QA.* Findings of EMNLP 2026 | **仅摘要**（PDF 返回二进制，未解析） | 不同：多事实查询中相似度检索更易找到"任一"而非"全部"所需块；无分解 |

**结论：**
- theory.md / report_zh.md 中"尚无研究把证据之间的内容距离当作连续变量来测量"**不再成立**（C 已做）。需改写 intro。
- 仍未见：连续分散度 × **LLM 问题分解** × 长 PDF 按页证据 × 等量改写对照 的组合。

**遗漏：** ACL Anthology、Semantic Scholar 未系统检索；A 的 EMNLP 版本、D 的全文、C 的 Tab. 2 数字未核实。

---

## S2 — 2026-12-02 约 08:00 ｜ "等贴近程度下分解仍多找回"是否有先例

**目的：** 核对探索性发现"子问题与改写查询对漏检证据页贴近程度相同时，P3 仍比 P2m 多找回约 4 pp（|Δ| ≤ 0.2：8.5% vs 4.5%，差 +4.0 [+1.5, +6.9]）"以及解释"改写查询加固原问题已找到的页"是否已有人提出。

**工具与查询（原文）：**

| # | 工具 | 查询 | 设置 |
|---|---|---|---|
| 1 | WebSearch | `question decomposition vs paraphrase query rewriting multi-query retrieval comparison redundancy diverse sub-queries recall` | extended |
| 2 | WebSearch | `DMQR-RAG diverse multi-query rewriting paraphrase queries redundant retrieval results` | standard |
| 3 | WebSearch | `paraphrase queries reinforce same top documents query expansion crowding out diversity sub-question retrieval analysis` | extended |

**找到（均只读搜索摘要，未读全文）：**

| 论文 / 来源 | 要点 | 与我们的关系 |
|---|---|---|
| Li et al. *DMQR-RAG: Diverse Multi-Query Rewriting for RAG.* arXiv 2411.13154（2024-11） | 相似的改写查询会取回相似文档、可能漏掉其他相关文档；设计多层次改写 + 自适应选择；优于 RAG-Fusion（数字未核对） | **解释②的核心直觉已有人提出**，但作为设计动机，未做受控测量 |
| *Benchmarking Retrieval Strategies for Biomedical RAG.* arXiv 2605.02520（2026） | 多查询扩展使召回率从 0.887 降到 0.839 | "换说法可能帮倒忙"的旁证 |
| *Retrieval-Augmented Generation in the Agentic Era.* arXiv 2611.30181（综述） | "Multi-Query 改变怎么问，Decomposition 改变问什么" | 概念区分 |
| *CQC-RAG.* arXiv 2606.13438 | 将 DMQR-RAG 描述为产生更宽 / 更窄的查询变体 | 背景 |
| 博客（dev.to RAG Series 13；tianpan.co；alpeshnakrani.com） | 实践者报告：分解提升召回、单纯改写无提升；分解可能产生冗余子查询 | 非学术，仅作背景 |

**结论：** 方向性直觉（相似改写冗余、分解带来互补）已有人提出；**未见**"控制查询–证据贴近程度后比较分解与等量改写的找回率"的受控分析。报告中定位为"对已知直觉的受控定量验证"，并引用 DMQR-RAG。

**遗漏：** 以上均为搜索摘要；DMQR-RAG 全文未读；未检索 Semantic Scholar / ACL Anthology。

**后续：** 用 d_pages.json 比较 P2m、P3 与 P2 的前 5 页重合度，检验解释②。

---

## 写作用汇总（每次检索后更新）

核实程度：**全文** = 读过原文对应段落；**部分** = 读了部分原文、其余靠摘要；**摘要** = 只读摘要或搜索摘要，引用前须再核对。

| 论文 | 可在报告哪里用 | 可写的一句话 | 核实程度 | 首次出现 |
|---|---|---|---|---|
| Chen et al. 2025, arXiv 2511.02770 | 引言 1.3（相关工作）；讨论 | 目标文档两两距离越大，单向量检索越差；多向量检索在分散时增益更大 | 部分（Tab. 2 数字未核对） | S1 |
| Aloteibi 2026, Information 17(11):1129 | 引言 1.2–1.3；讨论（与"分解无效"对照） | 证据分散因果性降低完整证据召回；分解作为补救在三个语料上无效或有害 | 部分 | S1 |
| Yin et al. 2026, arXiv 2606.08577 | 引言 1.2（"何时该分解"的已有答案）；讨论 | 分解损害第一阶段检索、有利于重排；以条件数解释何时有用 | 部分（EMNLP 版本未核实） | S1 |
| Banerjee et al. 2026, Findings of EMNLP | 引言 1.1（检索是瓶颈） | 多事实查询中，相似度检索更易找到任一而非全部所需块 | 摘要 | S1 |
| Li et al. 2024, DMQR-RAG, arXiv 2411.13154 | 讨论（等贴近程度下 P3 > P2m 的解释） | 相似的改写查询倾向于取回相同文档 | 摘要 | S2 |
| Biomedical RAG benchmark 2026, arXiv 2605.02520 | 讨论（改写查询可能降低召回） | 多查询扩展使召回从 0.887 降到 0.839 | 摘要 | S2 |
| RAG in the Agentic Era 2026, arXiv 2611.30181 | 引言（概念区分） | 改写改变"怎么问"，分解改变"问什么" | 摘要 | S2 |

早期已读文献（MMLongBench-Doc、LongDocURL、MM-Doc-R1、Ammann et al.、HiEvi-RAG、SimpleDoc、Three Sides 等）见 `analysis/literature-matrix.md` 与 `experiments/theory.md` 检索记录。

---

## 附：S2 后续（数据核对，非文献检索）— 2026-12-02 08:10

`scripts/e_overlap.py`（Qwen 版，第 0 次，取最大值合并；排除 P3 / P2m 退回原问题的题，887 / 927 题）：
- 与 P2 前 5 页的重合页数：P2m 4.30 [4.21, 4.38]，P3 4.12 [4.03, 4.21]；差 +0.17 [+0.10, +0.26]。前 5 页集合与 P2 相同（不计顺序）的比例：P2m 58.1%，P3 52.4%。
- 新进入前 5 的页：P2m 624 个，其中答案页 12.3%；P3 779 个，其中答案页 14.8%。
- 支持 DMQR-RAG 的直觉（改写查询更多地保留原问题已找到的页），并显示分解带入的新页更多、命中率也更高。
