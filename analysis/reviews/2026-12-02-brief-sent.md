You are reviewing the method of a course research project (Document AI, text-only RAG on long PDFs) before its midterm checkpoint. Be a critical methods reviewer. Answer in English.

Attached below: (A) the current report draft (Chinese; sections 1-3 + supplement), (B) a results summary with both model arms.

Key facts (in case the Chinese is hard to parse):
- Data: MMLongBench-Doc 136 + LongDocURL 791 = 927 answerable questions with >=2 distinct evidence pages, text/layout/table evidence only, text layer present; 308 docs. Practice docs held out.
- Pipelines (all return K=5 distinct pages): P1 fixed 300-word chunks; P2 heading-based structure chunks; P2m = P2 + k paraphrases; P3 = P2 + k LLM sub-questions (k = number of sub-questions, 1-5, paraphrase count matched per question); B25 = BM25 on structure chunks. Dense retriever bge-m3; page score = best chunk; multi-query fusion = max over queries (changed from pre-registered RRF after a failed positive control, deviation D11).
- LLM (main arm): deepseek-v4.1-flash generates sub-questions/paraphrases (temperature 0, rep 0 primary), reads the 5 pages (full page text, <=1500 words each) and extracts answers with the official extraction prompts; official scorers. A second arm uses Qwen3.5-9B for query generation (pre-registered arm); retrieval/analysis code identical.
- Pre-registered primary hypotheses H1/H1b: evidence dispersion X (mean pairwise e5-large-v2 cosine distance between evidence pages) moderates P3-P2 / P3-P2m page-hit gain. Weighted LPM + wild cluster bootstrap, SESOI 5 pp, Holm. Result: falsified in both arms. Positive control (synthetic 2-page questions): passed in DeepSeek arm (p=0.029), failed in Qwen arm (p=0.089), same effect +0.037.
- After results, the user decided (D16) to make DeepSeek the main arm and to reframe the paper around the mechanism findings, moving H1/H1b to the supplement; section 2.10 discloses this.
- Mechanism findings M1-M4 were found post hoc on the Qwen arm, their definitions/criteria were frozen (D15) before the DeepSeek arm ran: M1 (equal closeness |dsub-dpara|<=0.2, P3 recovers 6.3% vs P2m 3.1% of P2-missed evidence pages, +3.1 [+1.3,+5.1]); M2 (P2m keeps 4.51 of P2's top-5 pages vs P3 4.25); M3 not replicated; M4a r(X, dsub)=+0.135 [+0.055,+0.206], M4b recovery flat across X terciles. Closeness = within-document z-scored e5 similarity, max over query set, centred on the question's non-evidence pages. The 0.2 threshold in M1 was chosen after looking at several thresholds on the Qwen arm.
- Page hit P3-P2 +1.6 [+0.3,+2.9], P3-P2m +1.1 [-0.1,+2.4], P2m-P2 +0.4. Answer accuracy (Qwen-arm pages, DeepSeek reader): P3-P2 +0.8 [-1.0,+2.5]; LongDocURL has many yes/no and title-locating questions; MMLongBench-Doc is numeric/table heavy (60% table evidence; tables flattened by PyMuPDF).

Questions:
1. What are the most serious threats to the validity of the main claims ("paraphrases reinforce old pages, decomposition swaps in new pages"; "decomposition's advantage is not only closeness"; "dispersion does not moderate the gain")? Rank by severity (blocking / major / minor) and give a concrete fix or an analysis that would address each.
2. Is anything in the design itself flawed or confounded (K=5 only, max fusion, matched-k paraphrase control when DeepSeek gives k=1 for 473/927 questions, same LLM for queries/reader/extraction, LongDocURL questions generated from ~30-page windows, structure-chunk size confound, closeness measure, M1 threshold, multiple comparisons, reporting)?
3. How should the reframing (D16 + moving the pre-registered null to the supplement) be handled so the paper stays credible?
4. What 3 additions would most strengthen the work before the midterm (within ~1 day of compute)?
Be specific and concise; no generic advice.


=== (A) REPORT DRAFT ===
# 换说法只会重复，拆问题才能换页：长文档检索中问题分解的作用机制



## 1 引言

### 1.1 背景：长 PDF 问答难在"找证据"

对长 PDF（几十页的报告、手册、论文）提问时，系统要先在全文中找到包含答案的页，再把这些页上的信息拼成答案。MMLongBench-Doc 的文档平均 47.5 页，其中 33.7% 的问题需要跨页证据；作者把难点归为两件事：**定位证据**和**跨页理解** [1]。由于文档太长，难以整篇交给模型，主流做法是**检索增强生成（RAG）**：先从文档里检索出最相关的几页，再让模型只读这几页作答 [2]。

问题在于检索这一步本身就会漏掉证据。在 MMLongBench-Doc 上只取 5 页时，关键词检索 BM25 和向量检索 BGE-M3 的证据页召回率只有 42.0% 和 51.3% [3]；也就是说，约一半的证据页在第一步就丢了，后面的模型再强也无从作答。

### 1.2 现有工作：问题分解的效果相互矛盾

一个常见的补救办法是**问题分解**：让大语言模型把原问题拆成几个小问题，每个小问题各自去检索，再把结果合并。直觉上，一个需要多页信息的问题，拆开后每个小问题只需对准其中一处，应当更容易找全证据。

但已有结果并不一致：

- 在多跳问答检索中，分解（并保留原问题、加重排）带来了增益 [4]；
- 一个长文档系统去掉层级分解后，分数下降 2.4 分 [5]；
- 而把类似的分解方法搬到 MMLongBench-Doc 上，跨页题的成绩反而低于不分解的基线（25.35 vs 30.61）[6]；
- 在 8 份企业文档上，在已有结构检索与答案验证的基础上加入分解，没有显著增益 [7]。

这些研究只比较"分解 vs 不分解"的平均分。但分解同时改变了两件事：查询的**条数**变多了，查询的**内容**也变了。只要多问几遍，例如换几种说法，检索也可能找到更多页 [9]。因此一个更基本的问题没有回答：**分解的收益究竟来自哪里？**

### 1.3 我们的切入点：把"多问几遍"和"拆开问"分开

多查询检索有两种常见做法：**改写**（换一种说法，意思不变）和**分解**（拆成各问一项信息的小问题）。改写改变的是"怎么问"，分解改变的是"问什么"。已有工作提出过一个直觉：相似的改写会取回相似的文档，因而彼此冗余 [9]；但这一直觉只作为方法设计的动机，没有受控的测量。

我们给分解配一个**等量改写对照**：每道题，改写的条数与小问题的条数严格相同，检索、合并、取页的流程完全相同。这样，分解与改写之间的任何差别，都只能来自查询内容的不同。在此基础上，我们追问这一差别从何而来：

- 改写和分解分别把检索结果推向哪里——是加固原问题已经找到的页，还是换进新页？
- 分解找回原问题漏掉的证据页，是因为小问题"更贴近"这些页，还是另有原因？
- 当一道题的几处证据在内容上相距较远（证据分散）时，小问题的作用是否不同？

MMLongBench-Doc 与 LongDocURL 都为每道题标注了证据所在页 [1, 8]，使这些问题可以在公开数据上逐页回答。

### 1.4 研究问题

**研究问题：** 在查询条数相同的条件下，问题分解为什么比改写更能帮助长文档检索找到证据页？

- **RQ1（收益）：** 分解是否提高证据页命中率，并且高于等量改写？
- **RQ2（去向）：** 改写与分解对原问题的检索结果分别做了什么改变？
- **RQ3（贴近）：** 分解找回的证据页，是否正是小问题比原问题更贴近的页？在小问题与改写同样贴近时，分解是否仍然找回更多？
- **RQ4（分散）：** 证据分散时，小问题是否更贴近漏检的证据页？这是否转化为更多的找回？

此外，我们考察检索层面的差异是否传导到最终答案的正确率，以及换用另一个语言模型（Qwen3.5-9B）生成查询时结论是否不变。

### 1.5 贡献

1. **据我们检索所及，首次受控量化"改写冗余、分解换页"：** 在查询条数相同时，改写平均保留原问题前 5 页中的 4.5 页，分解只保留 4.25 页，换进更多新页；
2. **分解的优势不只是"更贴近"：** 在小问题与改写对漏检证据页同样贴近时，分解的找回率仍约为改写的两倍（6.3% vs 3.1%）；
3. **解释了分散证据上分解为何没有额外收益：** 证据越分散，小问题越贴近漏检页，但找回率并不随之上升；
4. **在两个长文档基准（927 道跨页题）和两种语言模型上重复成立；** 公开全部代码与实验记录。

## 2 方法

### 2.1 总体设计

<div class="flow">
<div class="box">题目与证据页</div><div class="arrow">→</div>
<div class="box">计算分散度 X</div><div class="arrow">→</div>
<div class="box">生成三种问法</div><div class="arrow">→</div>
<div class="box">5 条检索管线取前 5 页</div><div class="arrow">→</div>
<div class="box">证据页命中 → 统计检验</div><div class="arrow">→</div>
<div class="box">读页作答 → 官方评分</div>
</div>

所有管线共享同一个 PDF 文本解析器（PyMuPDF）、同一个检索向量模型（BAAI/bge-m3）和同一个语言模型，**只改变切块方式和查询方式**，从而把差异归因到这两个因素。研究设计、假设、判定规则在看到正式数据结果之前已写定并冻结（2026-12-02）；之后的所有改动都记录在偏离记录中（§2.10）。

### 2.2 数据

| | MMLongBench-Doc [1] | LongDocURL [8] | 合计 |
|---|---|---|---|
| 题目 / 文档 | 136 / 62 | 791 / 246 | **927 / 308** |
| 证据页 | 374 | 2113 | 2487 |

筛选规则（两个数据集相同）：有标准答案；证据来自正文、版式或表格（不含纯图片题）；至少涉及 **2 个不同的证据页**（分散度才有定义）；所有证据页都有可用的文本层。表格只作为解析出的纯文本使用。

另外取出一部分文档（MMLongBench-Doc 28 份、LongDocURL 随机 40 份）作为**练习集**，只用于调试代码、估计统计功效和构造阳性对照，**不进入正式分析**。正式分析前，没有在正式题目上看过任何结果。

### 2.3 证据分散度 X（用于 RQ4 与补充材料 S1）

对每道题，把每个证据页的**整页文本**用一个向量模型（e5-large-v2）转成向量，X 定义为这些证据页两两之间**余弦距离的平均值**。X 越大，几处证据在内容上越不相同。

- 用于计算 X 的模型与检索用的模型（bge-m3）**刻意不同**，避免"用检索器自己的尺度去解释检索器的表现"。
- 换用另一个模型（gte-large）重算，两者相关系数 r = 0.86，说明 X 不依赖于特定模型。
- 正式题目上 X 的第 15 与第 85 百分位为 0.060 和 0.144。

### 2.4 查询生成

对每道题，语言模型生成两组查询（提示词全文见代码）：

| 查询 | 生成方式 | 用途 |
|---|---|---|
| 小问题（k 条） | "拆成最少的一组自包含小问题，每条只问一处可找到的信息，最多 5 条" | 被检验的方法 |
| 改写问法（k 条） | "写出恰好 k 条意思完全相同、不拆分的改写" | 对照：条数与小问题逐题相同 |

- k 由模型拆出的小问题条数决定（1–5）；改写条数逐题与之相等，两种方法的"查询条数预算"完全相同。
- 每题生成 3 次：第 0 次用温度 0（确定性，正式分析只用这一次），第 1、2 次用温度 0.7，只用来衡量结果对生成随机性的敏感程度。
- 输出无法解析时，该题的分解与改写管线都**退回只用原问题**，不丢题。
- **语言模型：** 主线使用 deepseek-v4.1-flash（经 API 调用），生成小问题、改写问法，并负责读页作答与答案抽取。预登记版本使用开源 Qwen3.5-9B 生成查询；该版本检索代码与判定规则完全相同，结果并列报告（§2.10、§3）。

### 2.5 检索管线

每条管线做同一件事：**给定一道题，从文档中挑出 5 页。** 管线之间只在两处不同：文档**怎么切块**，以及**用什么查询**去检索。下面分步说明，最后汇总成五条管线。

#### 2.5.1 文本解析

所有管线共用同一份解析结果：用 PyMuPDF 按阅读顺序读出每一行文字，并记下它所在的页、所属的文本块（PyMuPDF 识别出的段落）、字号和是否加粗。表格也按解析出的纯文本处理，不做图像识别。全文被展开成一条带页码的词序列，切块就在这条序列上进行。

#### 2.5.2 两种切块方式

为什么要切块：一页常常同时讲好几件事，若把整页压成一个向量，与问题相关的那一小段会被其余内容"平均掉"；切成约 300 词的小块后，相关段落能单独被识别。检索按块打分，结果仍按页返回（§2.5.4）。

**(1) 定长切块（P1）。** 不看内容，沿全文词序列每 300 词切一块，相邻两块重叠 50 词（即每次前移 250 词），以免一句话恰好被切断后两边都不完整。块可以跨页。

**(2) 结构化切块（P2、P2m、P3、B25）。** 按文档自身的章节与段落切：

1. **识别标题行。** 一行被视为标题，需同时满足：长 1–15 个词、含字母、不以句号结尾；并且字号 ≥ 正文字号的 1.15 倍，或加粗且字号不小于正文，或与 PDF 书签（目录）中的某个标题相同。正文字号取全文出现最多的字号。
2. **遇到标题就开新块。** 连续多级标题（如"第 3 章 > 3.1 节"）合并为一条标题链。
3. **段落整段装入。** 同一节内，按顺序把整段文字装进当前块，装满约 300 词就开下一块；不在段落中间断开。单个段落超过 300 词时，每 300 词切一刀。
4. **标题不单独成块。** 标题与其后的第一段放在同一块；并且该节的每一块在检索时都在开头加上所属标题（"标题: 正文"），为脱离上下文的块补回主题信息。

两种方式的块大小不同：在 MMLongBench-Doc 正式文档上，每份文档的块数中位数为结构化 81 块、定长 36 块。因此 P2 与 P1 的差异同时包含"在哪里断开"和"块有多大"两方面，E3 只作描述，不归因于结构本身。标题识别并不完美（人工抽查精确率：MMLongBench-Doc 约 0.52–0.70，LongDocURL 约 0.36），但 P2、P2m、P3 使用同一份切块，这不影响分解与改写之间的比较。

#### 2.5.3 查询方式

**(1) 原问题（P1、P2、B25）。** 直接用题目原文检索。

**(2) 原问题 + k 条改写（P2m）。** 由语言模型生成 k 条意思与原问题完全相同、但措辞不同的问法（提示词见下）。它的作用是**对照**：P2m 与 P3 的查询条数逐题相同，如果 P3 仍优于 P2m，增益才能归因于"按信息需求拆开"，而不是"多问了几遍"。

**(3) 原问题 + k 条小问题（P3，被检验的方法）。** 由语言模型把原问题拆成最少的一组自包含小问题，每条只问能在文档某一处找到的一项信息。**原问题始终保留**在查询集合中（文献表明丢掉原问题会损害分解的效果 [4]）。

两段提示词（英文原文，冻结后未改）：

> **分解：** Question about a long document: {q}. Break this question into the smallest set of self-contained sub-questions whose answers are needed to answer it. Each sub-question should ask for one piece of information that could be found in one place in the document. If only one piece of information is needed, return one sub-question. Use at most 5. Do not answer the question. Output only a JSON list of strings.
>
> **改写：** Question about a long document: {q}. Write exactly {k} different paraphrases of this question. Each paraphrase must ask for exactly the same information as the original, as one complete question. Do not split it into parts, and do not add or drop details. Do not answer the question. Output only a JSON list of {k} strings.

例：原题"调查中，外国出生的拉丁裔和用手机受访的拉丁裔，哪个人数更多？"

| 管线 | 查询集合 |
|---|---|
| P2 | ① 原题 |
| P2m（k = 2） | ① 原题；② "按报告，哪一组人数更多：外国出生的拉丁裔，还是用手机受访的拉丁裔？"；③ "外国出生的拉丁裔与用手机受访的拉丁裔，哪一组在调查中人数更多？" |
| P3（k = 2） | ① 原题；② "调查中外国出生的拉丁裔有多少人？"；③ "调查中用手机受访的拉丁裔有多少人？" |

**(4) 两种打分方式。**

- **向量检索（P1、P2、P2m、P3）：** 用 BAAI/bge-m3 把每个块和每条查询各编码成一个向量（L2 归一化），块的得分 = 查询向量与块向量的余弦相似度。它比较的是"意思像不像"，即使用词不同也能匹配。
- **关键词检索（B25）：** BM25 算法，按查询中的词在块里出现的次数、以及这些词在全文中的稀有程度打分（参数 k1 = 0.9、b = 0.4；小写、按字母数字切词、不做词干化）。它只看"用词重不重合"，是传统搜索引擎的做法，作为参照基线。

#### 2.5.4 从块到页

把所有块按得分从高到低排序，依次取出各块所在的页，跳过已取过的页，直到取满 **5 个不同的页**。也就是说，一页的名次由它**得分最高的那一块**决定。一个块若跨越两页，两页都算。所有管线的预算都是 5 页，比较才公平；不加重排模型，以免它自身的增益与分解的作用混在一起。

#### 2.5.5 多条查询的合并（P2m、P3）

每个块分别与集合中的每条查询计算相似度，**取其中的最大值**作为该块的得分，然后按 §2.5.4 取页。直观地说：只要有一条查询强烈认为某块相关，这块就能排上来。

| 块 | 所在页 | 原题 | 小问题 ② | 小问题 ③ | 取最大值 |
|---|---|---|---|---|---|
| a | 3 | **0.82** | 0.60 | 0.55 | 0.82 |
| b | 7 | **0.75** | 0.50 | 0.48 | 0.75 |
| g | 15 | 0.52 | 0.45 | **0.88** | **0.88** |

第 15 页讲的是"用手机受访的人数"。原题对它只有 0.52，排不进前 5；小问题 ③ 恰好问这件事，给出 0.88，合并后该页排到第一。这正是 H1、H3 所设想的机制。只有一条查询时，取最大值等于单查询检索，因此不会改变 P2 的结果。

预登记的合并方式是**排名融合（RRF）**：每条查询各排一次名，再按名次倒数相加，相当于让各查询"投票"。阳性对照诊断发现，这种方式会让多条查询共同认可的页压过只有一条小问题认出的页，恰好抵消了分解的作用，因此改为取最大值（§2.8、§2.10）。两种合并方式的结果都报告。

#### 2.5.6 五条管线汇总

| 代号 | 切块 | 查询 | 打分 | 用途 |
|---|---|---|---|---|
| P1 | 定长 300 词，重叠 50 | 原问题 | bge-m3 向量 | 与 P2 比较切块方式（E3） |
| P2 | 结构化 | 原问题 | bge-m3 向量 | 单查询基线 |
| P2m | 结构化 | 原问题 + k 条改写 | bge-m3 向量，取最大值合并 | 等量改写对照（RQ1–RQ3） |
| P3 | 结构化 | 原问题 + k 条小问题 | bge-m3 向量，取最大值合并 | 被研究的方法（RQ1–RQ4） |
| B25 | 结构化 | 原问题 | BM25 关键词 | 传统检索参照（E4） |

### 2.6 评价指标

- **主指标：证据页命中。** 对每个（题目，证据页，管线），该证据页是否出现在检索到的前 5 页中（是 = 1，否 = 0）。按题加权（每个证据页权重 = 1 / 该题证据页数），使每道题总权重相同。
- **找回（用于 H3）：** 只看 P2 漏掉的证据页，P3 是否把它找回。
- **答案正确率（次要）：** 见 §2.9。

### 2.7 统计分析

**管线差（RQ1）。** 对每道题计算两条管线的命中率之差（题内证据页命中比例之差，等价于每个证据页按 1 / 证据页数加权），报告均值及按文档聚类的 bootstrap 95% 区间（1,999 次重抽样；同一文档内的题不独立）。

**结果的去向（RQ2）。** 每题把 P2m、P3 的前 5 页与 P2 的前 5 页比较：重合页数之差（M2），以及新进入前 5 的页中证据页所占比例之差（M3）。

**找回与贴近（RQ3）。** 只看 P2 漏掉的证据页。贴近程度用与检索器不同的向量模型（e5-large-v2）计算：在同一文档内把查询与各页的相似度标准化，取查询集合中的最大值，再减去本题非证据页的平均水平。"小问题比原问题更贴近多少"记为 Δ_sub，"改写比原问题更贴近多少"记为 Δ_para。之所以只比较文档内的相对位置，是因为小问题较短、对所有页的相似度都偏低，而多条查询取最大值又对所有页偏高；检索结果只取决于文档内的名次。

- **H3(a)：** P3 是否找回 ~ Δ_sub + 原问题本身的贴近程度 + 协变量（加权线性回归，wild cluster bootstrap 9,999 次）；效应为 Δ_sub 从第 15 到第 85 百分位时找回率的变化；
- **H3(b)：** Δ_sub − Δ_para 的均值是否大于 0；
- **M1：** 在 |Δ_sub − Δ_para| ≤ 0.2（两者同样贴近）的页上，P3 与 P2m 的找回率之差。

**分散（RQ4）。** 题级分散度 X 与 Δ_sub 的相关（M4a），以及按 X 三等分后 P3 的找回率（M4b）。

M1–M4 的定义与"重复成立"的标准（与 Qwen 臂同号，且 95% 区间不含 0）在 DeepSeek 臂运行之前写定（§2.10）。

### 2.8 阳性对照：先检验"尺子"是否灵敏

如果分解真的有效，我们的实现与测量能否看出来？为此在**练习文档**上人工构造一批"理应受益于分解"的题：

1. 从同一文档的两页各生成一道只需该页就能回答的事实题；
2. 让语言模型把两道题合成一个自然的问题（不允许用"和""分别"等明显的并列词）；
3. 按两页之间的分散度，取"近"和"远"两类各 40 题，并人工抽查 20 题。

**过关规则（预先写定）：** 在全部合成题上，P3 的证据页命中显著高于 P2m（单侧 p < .05）。若不过关，只允许修改一次实现，并用新生成的一批题重测。

### 2.9 答案生成与评分

对每条管线检索到的 5 页（每页截取前 1,500 词，按检索顺序排列），让语言模型（deepseek-v4.1-flash）只根据这些页回答问题；若页中没有所需信息，要求其明确说明无法回答。随后按两个基准**官方的**答案抽取提示与评分脚本给出正确率 [1, 8]（官方抽取步骤原用 GPT-4o，此处用同一语言模型代替）。

在这一层上做探索性分析（不设证伪标准）：

- **E1：** MMLongBench-Doc 中 95 道"文档里没有答案"的题，各管线下模型能否正确拒答；
- **E2：** 按证据页命中和按答案正确率给出的管线排序是否一致；
- **E3：** 结构化切块与定长切块（P2 vs P1）的差异是否随分散度变化；
- **E4：** 关键词检索与向量检索（B25 vs P2）的互补程度；
- **E5：** 换用另一语言模型（Qwen3.5-9B）生成的小问题，是否改变分解的效果及其对分散度的依赖（两臂对照，见 §3）。

### 2.10 预登记与偏离

研究设计于 2026-12-02 冻结（文件哈希清单留存）。预登记的主要假设是证据分散度调节分解的增益（H1、H1b），在两种语言模型下均被证伪，结果见补充材料 S1；§3.3–3.5 的机制分析最初在 Qwen 臂上事后发现，随后按 DeepSeek 臂运行前写定的标准（D15）检验。主要偏离如下：

| 编号 | 偏离 | 原因 |
|---|---|---|
| D11 | 多查询合并由排名融合（RRF）改为取最大值 | 第一次阳性对照未过关；诊断发现排名融合会让多条查询"投票"压过原问题。这是规则允许的唯一一次实现修改 |
| D12 | Qwen 臂结果只作描述性解读 | Qwen 臂修改后的第二次阳性对照仍未过关（+3.7 个百分点，p = 0.089） |
| D13 | 读页作答与答案抽取改用 deepseek-v4.1-flash；查询全部用它重新生成（DeepSeek 臂） | 9B 模型拆分能力有限；检索与分析代码不变 |
| D15 | DeepSeek 臂运行前，写定 Qwen 版上事后发现的 4 个机制模式（M1–M4）的定义与"重复成立"标准 | 把事后发现变成可检验的预测 |
| D16 | 报告主线改为 DeepSeek 臂，Qwen 臂并列 | 在看过两臂结果之后决定；DeepSeek 臂所有规则在运行前写定；两臂结果都给出 |

## 3 结果

主线为 DeepSeek 臂；括号内或并列给出 Qwen 臂的结果。区间均为按文档聚类的 95% bootstrap 区间。

### 3.1 阳性对照：设计能检出分解的优势

| | DeepSeek 臂 | Qwen 臂（第三批） |
|---|---|---|
| 命中(P3) − 命中(P2m) | +3.7 个百分点，p = 0.029 → **通过** | +3.7 个百分点，p = 0.089 → 未通过 |
| 两页相距远 / 近时的差 | +6.2 / +1.3 | — |

在人工构造的、理应受益于分解的两页题上，分解比等量改写多命中 3.7 个百分点，两页内容相距越远增益越大。实现与测量足够灵敏。

### 3.2 RQ1：分解提高命中，改写几乎不提高

| 管线 | 页命中 | 证据全部找到 | 至少找到一页 |
|---|---|---|---|
| P1 定长切块 | 49.9 | 32.6 | 68.5 |
| P2 结构化切块 | 54.3 | 34.3 | 76.3 |
| P2m 改写 | 54.7（55.0） | 34.5（34.7） | 76.7（77.2） |
| P3 分解 | **55.8**（56.4） | **35.1**（36.2） | **78.4**（78.3） |
| B25 关键词检索 | 49.5 | 30.4 | 70.2 |

（%；括号内为 Qwen 臂；P1、P2、B25 不用语言模型，两臂相同。）

| 差（百分点） | DeepSeek 臂 | Qwen 臂 |
|---|---|---|
| P3 − P2（分解 vs 原问题） | **+1.6** [+0.3, +2.9] | +2.1 [+0.8, +3.4] |
| P3 − P2m（分解 vs 等量改写） | +1.1 [−0.1, +2.4] | +1.4 [+0.1, +2.6] |
| P2m − P2（改写 vs 原问题） | +0.4 [−0.5, +1.3] | +0.7 [−0.5, +1.9] |
| P2 − P1（结构化 vs 定长切块） | +4.4 [+1.9, +7.0] | 同左 |
| B25 − P2（关键词 vs 向量检索） | −4.7 [−7.5, −1.9] | 同左 |

分解带来稳定的命中增益；条数相同的改写几乎没有增益。

### 3.3 RQ2：改写加固旧页，分解换进新页

| | P2m 改写 | P3 分解 | 差（P2m − P3） |
|---|---|---|---|
| 与 P2 前 5 页的平均重合页数 | 4.51（4.30） | 4.25（4.12） | **+0.26** [+0.20, +0.33]（Qwen +0.17 [+0.10, +0.26]） |
| 前 5 页与 P2 完全相同（不计顺序）的题 | 69.1%（58.1%） | 57.5%（52.4%） | — |
| 新进入前 5 的页中证据页的比例 | 12.3%（12.3%） | 14.2%（14.8%） | −1.8 [−5.5, +1.9]（Qwen −2.4 [−5.7, +0.7]） |

改写的几条查询意思相同，取回的页也几乎相同，主要是在加固原问题已经找到的页；分解的每个小问题只问一项信息，更多地把新页换进前 5。新页中证据页的比例分解略高，但两臂区间都含 0。

### 3.4 RQ3：分解找回更多，且不只是因为更贴近

在 P2 漏掉的证据页上（DeepSeek 臂 1,286 页），P3 找回 7.6%，P2m 找回 4.3%（Qwen：9.3% 与 6.2%）。

| | DeepSeek 臂 | Qwen 臂 |
|---|---|---|
| H3(a) Δ_sub 从第 15 到第 85 百分位，P3 找回率的变化 | **+4.8** 个百分点，p = 0.016 | +11.7，p = 0.0001 |
| H3(b) 小问题比改写更贴近（Δ_sub − Δ_para 的均值） | **+0.044**，p = 0.004 | +0.030，p = 0.064 |
| H3 判定（(a)、(b) 同时显著，Holm 阈值 0.0167） | 支持（p = 0.0162） | 不确定 |
| **M1** 同样贴近（\|Δ_sub − Δ_para\| ≤ 0.2）时，P3 − P2m 的找回率差 | **+3.1** [+1.3, +5.1]，701 页（6.3% vs 3.1%） | +4.0 [+1.5, +6.9]，494 页（8.5% vs 4.5%） |

小问题越贴近被漏掉的证据页，越容易把它找回（两臂都显著）；小问题平均比改写更贴近这些页（DeepSeek 臂显著）。但**在两者同样贴近的页上，分解的找回率仍约为改写的两倍**，两臂一致。贴近只解释了一部分优势，另一部分来自分解把新页换进前 5（§3.3）。

### 3.5 RQ4：证据分散时，小问题瞄得更准，但没有打中更多

| | DeepSeek 臂 | Qwen 臂 |
|---|---|---|
| **M4a** 分散度 X 与 Δ_sub 的相关 | **r = +0.135** [+0.055, +0.206] | +0.114 [−0.038, +0.247] |
| **M4b** P3 找回率，X 低 / 中 / 高 | 8.0 / 8.7 / 6.3% | 9.0 / 9.0 / 9.8% |

证据越分散，小问题越贴近被漏掉的页（DeepSeek 臂显著，Qwen 臂方向相同），但找回率并不随之上升。与此一致，分解相对原问题的命中增益在低、中、高分散三组为 +2.2 / +1.7 / +0.8 个百分点，没有随分散度增大（补充材料 S1）。

### 3.6 答案正确率（E1、E2）

DeepSeek 臂 P2m、P3 的读页作答尚在进行，完成后补写。

### 3.7 两种语言模型的比较

DeepSeek 拆得更少：第 0 次生成中 473 / 927 题只拆出 1 个小问题（Qwen 为 136 题），平均 1.76 条（Qwen 2.45 条）。两臂 P3 的命中差为 +0.5 [−0.6, +1.6] 个百分点，无法区分；Qwen 臂的增益集中在拆出 ≥ 2 个小问题的题上（+2.4 vs +0.6）。M1、M2、M4 两臂一致；新页中证据页比例（M3）两臂均不显著。

## 参考文献

1. Ma et al. MMLongBench-Doc: Benchmarking Long-context Document Understanding with Visualizations. NeurIPS 2024 Datasets & Benchmarks. arXiv:2407.01523.
2. Gao et al. Scaling Beyond Context: A Survey of Multimodal Retrieval-Augmented Generation for Document Understanding. ACL 2026. arXiv:2510.15253.
3. Lin et al. MM-Doc-R1: Training Agents for Long Document Visual Question Answering through Multi-turn Reinforcement Learning. arXiv:2604.13579, 2026.
4. Ammann, Golde, Akbik. Question Decomposition for Retrieval-Augmented Generation. ACL SRW 2025. arXiv:2507.00355.
5. Xiong et al. HiEvi-RAG: Hierarchical Evidence-Driven Reasoning for Long Document Understanding. arXiv:2607.04625, 2026.
6. Jain et al. SimpleDoc: Multi-Modal Document Understanding with Dual-Cue Page Retrieval and Iterative Refinement. arXiv:2506.14035, 2025.
7. Chong. Three Sides of Retrieval: Factorial Evidence for Document-Side, Query-Side, and Answer-Side Complementarity in RAG. arXiv:2607.24781, 2026.
8. Deng et al. LongDocURL: a Comprehensive Multimodal Long Document Benchmark Integrating Understanding, Reasoning, and Locating. ACL 2025.
9. Li et al. DMQR-RAG: Diverse Multi-Query Rewriting for Retrieval-Augmented Generation. arXiv:2411.13154, 2024.
10. Chen, Liu, Ravfogel, Choi. Beyond Single Embeddings: Capturing Diverse Targets with Multi-Query Retrieval. arXiv:2511.02770, 2025.

## 补充材料

### S1 证据分散度对分解增益的调节（预登记的主要假设 H1、H1b）

**假设。** H1：分解相对原问题的命中增益（P3 − P2）随证据分散度 X 增大——证据集中时分解有害或无用，越分散越有用。H1b：扣除"多问几遍"的效果后（P3 − P2m）仍然如此。

**方法。** 对每个证据页计算命中差 d（取值 −1、0、1），以 d 为因变量、X 为自变量做加权线性回归（权重 1 / 证据页数），控制证据页数、是否涉及表格、文档页数和数据集；效应 = 斜率 × (X 第 85 百分位 − 第 15 百分位)，单位百分点；按文档聚类的 wild cluster bootstrap（9,999 次）。最小有意义效应 5 个百分点（分解每题要多花 k 次模型调用和 k 次检索）。四种结局：

| 结局 | 条件 |
|---|---|
| 支持 | 效应显著大于 0，且不能排除 ≥ 5 个百分点 |
| 为正但低于阈值 | 效应显著大于 0，但显著小于 5 个百分点 |
| 证伪 | 效应不显著大于 0，且显著小于 5 个百分点 |
| 不确定 | 其余情况 |

H1、H1b、H3 的"支持"判断用 Holm 法校正（总 α = .05）。事先模拟：真实效应为 5 个百分点时 H1 判为"支持"的概率约 0.81，真实效应为 0 时判为"证伪"的概率约 0.93。

**结果。**

| 检验 | DeepSeek 臂 | Qwen 臂 |
|---|---|---|
| H1（P3 − P2 随 X 的变化） | −0.8（SE 1.1）→ 证伪 | −0.2（SE 1.3）→ 证伪 |
| H1b（P3 − P2m 随 X 的变化） | −0.4（SE 1.1）→ 证伪 | +0.1（SE 1.1）→ 证伪 |
| X 第 85 百分位处的预测增益（P3 − P2） | +1.2 [−0.4, +2.7] | +2.0 [−0.1, +4.0] |
| 按 X 三等分的 P3 − P2 命中差（低 / 中 / 高） | +2.2 / +1.7 / +0.8 | +2.8 / +1.3 / +2.2 |

- **稳健性：** 另一向量模型（gte-large）算 X、仅非表格题、证据页 ≤ 5 的题、不加权、第 1、2 次生成、等查询预算等十项分析，两臂、H1 与 H1b 的效应均在 −1.7 到 +1.6 之间。
- **分数据集：** MMLongBench-Doc 上效应为负（DeepSeek −4.9，Qwen −6.1；136 题，区间宽），LongDocURL 上接近 0（−0.3 与 +0.6）。Qwen 臂 H1b 的"数据集 × X"交互项 p = 0.0098，在 DeepSeek 臂未重复（p = 0.44）。
- **与已有工作的关系：** Chen 等 [10] 发现，目标文档彼此越分散，单向量检索越差，而学习得到的多向量检索在分散时增益更大。对大语言模型的问题分解，我们没有观察到这种调节。

### S2 预登记的排名融合（RRF）版本

预登记的多查询合并方式为排名融合（RRF），后因第一次阳性对照未通过改为取最大值（D11）。RRF 下 Qwen 臂 H1 = −0.8、H1b = −0.1，结论相同；H3(a) = +7.5 个百分点。


## 更新记录

- v1（2026-12-02）：首版，引言 + 方法；结果待 DeepSeek 版。
- v1.1（2026-12-02）：§2.5 扩写：文本解析、两种切块的具体规则、四种查询方式与提示词、块到页的规则、取最大值合并的例子、管线汇总表。
- v1.2（2026-12-02）：主线改为 DeepSeek 臂（D16）；补写 §3 结果（检索、假设、机制；答案得分待补）。
- v2.0（2026-12-02）：按用户决定改写主线：标题、引言 §1.2–1.5 围绕"分解为何优于等量改写"；§2.7 改为 RQ1–RQ4 的分析；§3 按 RQ 重排；分散度调节检验（预登记 H1、H1b）移至补充材料 S1，§2.10 注明。新增文献 [9]（只核对过摘要，引用前需读全文）、[10]（部分核对）。


=== (B) RESULTS SUMMARY ===
# DeepSeek 臂结果（D13 / D15）— 2026-12-02

DeepSeek 臂：子问题与改写全部由 `auto/deepseek-v4.1-flash` 重新生成（`scripts/queries_api.py`，`runs_local/ds/`），检索、H3 与分析代码和 Qwen 版完全相同（最大值融合，第 0 次，927 题 / 308 文档）。
按 D13，Qwen 版是预注册的确认性结果，DeepSeek 臂只作**描述性重复**。
集群作业：489454（检索、H3、页表）、489463（阳性对照）、489464（分析）。原始输出：`runs_local/ds/conf/conf_analysis.md`。

状态：确认性分析、阳性对照、M1–M4 全部完成（13:00）。

## 1. 预注册检验，两臂对照

| 检验 | Qwen | DeepSeek |
|---|---|---|
| H1（X 调节 P3 − P2） | −0.2 pp（SE 1.3）→ **证伪** | −0.8 pp（SE 1.1）→ **证伪** |
| H1b（X 调节 P3 − P2m） | +0.1 pp（SE 1.1）→ **证伪** | −0.4 pp（SE 1.1）→ **证伪** |
| H3(a) 子问题越贴近越易找回 | +11.7 pp，p = 0.0001 | +4.8 pp，p = 0.016 |
| H3(b) 子问题比改写更贴近 | +0.030，p = 0.064 | +0.044，p = 0.004 |
| H3 判定（p = max(a, b)，Holm 阈值 0.0167） | **不确定**（b 未过） | **支持**（0.0162，刚过阈值） |

- 两臂 H1 / H1b 结论一致：**分散度不调节分解的增益**。
- H3 在 DeepSeek 臂刚好过阈值，但按 D13 这是描述性结果，不改写确认性结论（仍为"不确定"）。可以写成"方向在两臂一致，(a) 两臂都显著，(b) 仅 DeepSeek 臂显著"。
- H3(a) 在 DeepSeek 臂小很多（+4.8 vs +11.7）；logistic 稳健性：+4.6 pp [+0.6, +8.0]。

## 1b. 阳性对照（作业 489463，`runs_local/ds/pc/pc_summary.md`）

合成两页题 80 道（近 40 / 远 40），DeepSeek 子问题与改写，最大值融合，解析失败 0。

| | Qwen（第三批） | DeepSeek |
|---|---|---|
| 预注册检验 d = 命中(P3) − 命中(P2m) | +0.037，p = 0.089 → **未过** | +0.037，p = 0.029 → **通过** |
| 远题 P3 − P2m（第 0 / 1 / 2 次） | — | +0.062 / +0.062 / +0.088 |
| 近题 P3 − P2m | — | +0.013 / +0.037 / +0.000 |

- 效应大小与 Qwen 第三批几乎相同，DeepSeek 臂的 p 过了 .05。按 D11，Qwen 版主结果仍按"阳性对照失败"处理；DeepSeek 臂通过只作描述，说明检测设计本身能检出预期方向的效应（远题增益大于近题）。

## 2. 页命中率与平均差（按 1/n_ev 加权，按文档 bootstrap 95% 区间）

| | P1 | P2 | P2m | P3 | B25 |
|---|---|---|---|---|---|
| Qwen | 49.9 | 54.3 | 55.0 | 56.4 | 49.5 |
| DeepSeek | 49.9 | 54.3 | 54.7 | 55.8 | 49.5 |

（P1、P2、B25 不用 LLM 查询，两臂相同。）

| 差 | Qwen | DeepSeek |
|---|---|---|
| P3 − P2 | +2.1 [+0.8, +3.4] | +1.6 [+0.3, +2.9] |
| P3 − P2m | +1.4 [+0.1, +2.6] | +1.1 [−0.1, +2.4] |
| P2m − P2 | +0.7 [−0.5, +1.9] | +0.4 [−0.5, +1.3] |
| P3 − P2，按 X 三分位 低 / 中 / 高 | +2.8 / +1.3 / +2.2 | +2.2 / +1.7 / +0.8 |

- DeepSeek 拆得更少（第 0 次 k = 1 的题 473 / 927；Qwen 157），P3 增益略小，但方向和量级相同。
- P3 − P2m 在 DeepSeek 臂区间刚好含 0。

## 3. 机制重复检验（D15，`scripts/e_mech.py`）

重复成立 = 与 Qwen 同号且 95% 区间不含 0。

| | Qwen | DeepSeek | 重复？ |
|---|---|---|---|
| M1 贴近程度相同（\|Δ\| ≤ 0.2）时 找回(P3) − 找回(P2m) | +4.0 [+1.5, +6.9]，494 页（8.5% vs 4.5%） | +3.1 [+1.3, +5.1]，701 页（6.3% vs 3.1%） | **成立** |
| M2 改写比分解多保留 P2 的页 | +0.17 [+0.10, +0.26] | +0.26 [+0.20, +0.33]（保留 4.51 vs 4.25 页；前 5 页集合相同 69.1% vs 57.5%） | **成立** |
| M3 新页中答案页比例 P3 − P2m | +0.024 [−0.007, +0.057] | +0.018 [−0.019, +0.055]（14.2% vs 12.3%） | **不成立**（同号，区间含 0） |
| M4a r(X, dsim_sub) | +0.114 [−0.038, +0.247] | +0.135 [+0.055, +0.206] | **成立**（Qwen 本身区间含 0） |
| M4b P3 找回率 低 / 中 / 高 X（\|高 − 低\| < 3 pp） | 9.0 / 9.0 / 9.8 | 8.0 / 8.7 / 6.3（差 1.7） | **成立** |

- 小结：M1、M2、M4 两臂一致（M4a 仅 DeepSeek 臂显著）；M3 两臂都不可靠。机制解释可写成：**换说法主要加固原问题已找到的页（M2），分解换进新页，在同等贴近程度下找回更多（M1）**；新页的答案页比例是否更高没有证据（M3）。
- P2 漏检页上的总体找回率：Qwen P3 9.3% / P2m 6.2%；DeepSeek P3 7.6% / P2m 4.3%。
- M4 合起来的含义：分散度越大，子问题确实越贴近漏检页（M4a 在 DeepSeek 臂显著），但这没有转化为更高的找回率（M4b）——这是 H1 不成立的直接原因之一。
- 页数差异：DeepSeek 臂无回退题（所有题都解析出子问题），所以漏检页 1286 > Qwen 的 1216。

## 4. 端到端得分 E1 / E2（Qwen 臂的页，DeepSeek 读并抽取答案，官方评分脚本；作业 489466）

阅读 5110 行（927 确认性题 + 95 不可回答题，各 5 条管线），抽取失败 0；读者页与 conf_max 命中核对一致（0 / 4635 不符）。完整输出：`runs_local/d/e_analysis_qwen.md`。

| 管线 | 页命中 | 得分（全部，95% 文档区间） | MMLongBench-Doc | LongDocURL |
|---|---|---|---|---|
| P1 | 49.9 | 45.7 [42.1, 49.2] | 30.8 | 48.3 |
| P2 | 54.3 | 48.9 [44.9, 52.7] | 32.2 | 51.7 |
| P2m | 55.0 | **50.4** [46.6, 53.9] | 32.2 | **53.5** |
| P3 | 56.4 | 49.7 [46.1, 53.2] | **36.7** | 51.9 |
| B25 | 49.5 | 45.3 [41.5, 49.0] | 29.2 | 48.1 |

| 得分差（pp） | 实际 | D14 预期 | 对上了吗 |
|---|---|---|---|
| P3 − P2 | +0.8 [−1.0, +2.5] | +0.5 到 +1.5，区间含 0 | 是 |
| P3 − P2m | −0.7 [−2.4, +1.0] | 0 到 +1 | 略低（方向反了，区间含 0） |
| P2m − P2 | +1.5 [−0.2, +3.2] | — | — |
| P2 − P1 | +3.1 [+0.7, +5.7] | +1 到 +3 | 是（上沿，区间不含 0） |
| B25 − P2 | −3.5 [−6.1, −0.9] | −1 到 −3 | 略大（区间不含 0） |
| P3 总分 | 49.7 | 30–45（各数据集 25–50） | **高于预期**：MMLB 36.7 在范围内，LDU 51.9 略超 |

- 得分排名与页命中排名不完全一致：页命中 P3 第一，得分 P2m 第一（LongDocURL 上 P2m 53.5 > P3 51.9；MMLongBench-Doc 上 P3 明显最高）。
- 页命中与得分反向变化的题很少（P3 vs P2：9 / 927）。

**按数据集分开（得分差与页命中差，pp，95% 文档区间）：**

| 差 | MMLongBench-Doc 得分 | MMLB 页命中 | LongDocURL 得分 | LDU 页命中 |
|---|---|---|---|---|
| P3 − P2 | +4.6 [−0.6, +10.0] | +2.0 [−1.0, +5.1] | +0.2 [−1.6, +2.1] | +2.1 [+0.7, +3.5] |
| P3 − P2m | +4.5 [+0.0, +9.5] | +3.4 [+0.4, +6.5] | −1.6 [−3.5, +0.3] | +1.0 [−0.4, +2.4] |
| P2m − P2 | +0.1 [−6.0, +5.3] | −1.3 [−4.3, +0.8] | +1.8 [−0.0, +3.7] | +1.1 [−0.2, +2.4] |
| P2 − P1 | +1.4 [−5.9, +8.3] | +3.4 [−2.3, +9.5] | +3.5 [+0.8, +6.0] | +4.6 [+1.6, +7.4] |
| B25 − P2 | −3.0 [−9.5, +3.8] | −7.1 [−15.7, +1.1] | −3.6 [−6.3, −0.9] | −4.3 [−7.2, −1.5] |

- MMLongBench-Doc（136 题 / 62 文档）：分解的得分增益最大（+4.5 左右），但题少、区间宽。
- LongDocURL（791 题 / 246 文档）：P3 页命中更高，但得分没有跟上（P3 − P2 +0.2；P3 − P2m −1.6）。

**E1 不可回答题（95 道，MMLongBench-Doc）正确拒答率：** P1 82.1，P2 85.3，P2m 85.3，P3 82.1，B25 86.3。P3 − P2 = −3.2 [−9.5, +2.8] pp，与 D14 预期一致（略低、区间含 0）。

## 待补

1. DeepSeek 臂 P2m / P3 页的第二轮阅读（`runs_local/ds/d_pages.json`，只需 P2m、P3 两条管线）。

## 运行记录

- 11:2x 本机内存不足（剩 4.5 / 23.4 GB），Claude Code 回收了三个后台 shell：两个集群等待脚本、阅读看门狗的外层 shell。阅读进程本身仍在运行并继续写入；集群作业不受影响。页表下载与 M2 / M3 需手动重新触发。

=== ADDITIONAL QUESTIONS (answer these too) ===
5. NOVELTY. Judge whether the contributions are new, which one is most defensible, and what comparison to prior work is still missing. Closest prior work we found (depth of reading in brackets):
 - Chen, Liu, Ravfogel, Choi 2025, "Beyond Single Embeddings: Capturing Diverse Targets with Multi-Query Retrieval", arXiv 2511.02770 [partial full text]: mean pairwise embedding distance among target documents as a continuous dispersion measure; single-vector retrieval degrades with dispersion; their learned multi-query retriever (AMER) gains more on dispersed targets; Wikipedia passages (AmbigQA, QAMPARI) + synthetic; no LLM decomposition, no paraphrase control.
 - Aloteibi 2026, "Evidence Fragmentation Is a Distinct Failure Mode in Chunked Retrieval", Information 17(11):1129 [partial]: binary concentrated/fragmented manipulation; fragmentation causally lowers complete-evidence recall; decomposition as a remedy is null or harmful on three corpora; no continuous measure, no paraphrase control.
 - Yin, Lu, Qi, Shen 2026, "When Should Queries Be Decomposed? A Stage-Aware Study", arXiv 2606.08577 (EMNLP 2026 Findings) [partial]: decomposition hurts first-stage retrieval, helps reranking; explained by number of conditions; no long PDFs, no paraphrase control.
 - Li et al. 2024, DMQR-RAG, arXiv 2411.13154 [abstract only]: motivation that similar rewrites retrieve similar documents; multi-strategy rewriting; no controlled measurement.
 - Ammann, Golde, Akbik 2025, "Question Decomposition for RAG", ACL SRW, arXiv 2507.00355: decomposition + keeping original question + reranking helps multi-hop retrieval.
 - MM-Doc-R1 (arXiv 2604.13579): text retrievers on MMLongBench-Doc, page recall@5 BM25 42.0 / BGE-M3 51.3; a Plan*RAG-style decomposition baseline scores below single-query on cross-page questions (25.35 vs 30.61).
6. OVERALL DESIGN SOUNDNESS. Independently of the details above: is evidence-page hit@5 an adequate primary outcome for these claims; is the matched-count paraphrase pipeline the right control for "decomposition vs asking more times"; does the text-only, cross-page-only scope undermine the claims; is anything essential missing (e.g. a sub-questions-only pipeline without the original question, a k-matched random/duplicate-query control, an oracle)?
