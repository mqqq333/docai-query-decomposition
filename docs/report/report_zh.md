# 换说法只会重复，拆问题才能换页：长文档检索中问题分解的作用机制

<p class="meta">Qi Ma、Zhenbang Lyu、Xingxuan Shen ｜ 中文草稿 v3.0（引言 + 方法 + 结果 + 补充材料）｜ 2026-12-04</p>

## 摘要

长文档问答需要先检索到证据页。问题分解是常用的检索增强方法，但已有实证结果并不一致，而且分解同时改变了查询的条数与内容。本文为分解配置条数逐题相同的改写对照，在 MMLongBench-Doc 与 LongDocURL 的 927 道跨页题（308 份文档）上比较二者对前 5 页检索结果的影响，查询生成与读页作答均使用 deepseek-v4.1-flash。分解使证据页命中率提高 1.6 个百分点（95% 区间 [+0.3, +2.9]），等量改写提高 0.4 个百分点。按证据页分解净变化后可见，改写主要保留原问题已取回的页，分解换入更多新页；对原问题漏检的证据页，分解的找回率约为改写的两倍（7.6% vs 4.3%）。小问题对这些漏检页的贴近度高于改写，且贴近度增量越大，漏检页越容易被找回；但在贴近度相同的漏检页上分解仍保留部分优势，贴近只解释了部分找回差异。该机制预测证据越分散，分解的增益越大；检验排除了 ≥ 5 个百分点的分散度调节效应，原因是分散度与小问题贴近度之间的关联较弱（r = 0.135），不足以带来更多找回。检索增益在答案正确率上方向一致，但幅度更小（+1.2 个百分点，区间含 0）；直接提供标注证据页时正确率为 64.9%，比分解高 14.9 个百分点。分解相对改写的优势依赖取最大值的多查询合并方式；在排名融合下，分解低于改写。此外，近半数题目（473 / 927）只被拆出 1 条小问题，分解的命中优势集中在拆出至少 2 条小问题的题目上，现有结果可能低估了充分分解的作用。

## 1 引言

基于长 PDF 文档的问答要求系统先从数十页的报告、手册或论文中定位包含作答依据的页面（下称证据页），再整合多页信息生成答案。长文档理解基准 MMLongBench-Doc 的文档平均长度为 47.5 页，其中 33.7% 的问题需要跨页证据；基准作者将其主要难点归为证据定位与跨页理解 [1]。由于整篇文档难以直接输入生成模型，主流方案采用检索增强生成（RAG）：先从文档中检索若干相关页面，再由生成模型仅依据这些页面作答 [2]。在这一架构中，检索阶段决定了生成模型能够看到哪些证据。

检索阶段的证据页漏检仍然严重。在 MMLongBench-Doc 上取前 5 页时，BM25 与 BGE-M3 的证据页召回率分别只有 42.0% 和 51.3% [3]，即约一半的证据页在作答之前已经丢失；在本文的 927 道跨页题上，基于 BGE-M3 的原问题检索也只命中 54.3% 的证据页（§3.2）。针对跨页问题，常用的改进方法是问题分解（question decomposition）：由大语言模型将原问题拆分为若干自包含的小问题，对每条小问题分别检索后合并候选结果。然而，问题分解的实证效果并不一致。在多跳问答检索中，保留原问题并结合重排序的分解带来增益 [4]；在一个长文档问答系统中，移除层级式分解使整体得分下降 2.4 分 [5]；但将同类分解方法应用于 MMLongBench-Doc 时，跨页题得分低于不分解的单查询基线（25.35 vs 30.61）[6]；在已有结构化检索与答案验证的企业文档系统中，加入分解没有带来显著增益 [7]；分解在第一阶段检索中降低性能、仅在重排序阶段有益 [11]；用分解缓解证据被切分到多个文本块的问题，在三个语料上均无效或降低表现 [12]。问题分解何时、以何种方式改善检索，目前尚无一致结论。

问题分解属于多查询检索的一种。多查询检索的另一类常见做法是查询改写（query paraphrasing），即在不改变原问题语义的前提下生成多种表述 [9]。两者都增加查询条数，但作用对象不同：改写改变查询的措辞，分解改变每条查询所针对的信息。分解的设计依据是，若跨页问题拆分后的每条小问题只对应一处证据，每处证据都更容易被某条查询检索到。与这一依据一致，Chen 等 [10] 在维基百科段落检索中发现，目标段落彼此越分散，经训练的多查询检索器相对单查询检索的增益越大。

现有工作尚不能说明分解的检索增益从何而来。第一，上述评估都将分解与单查询基线比较，而分解同时改变了查询条数与查询内容；仅增加查询条数同样可能扩大候选范围 [9]，因此无法确定增益来自更多的查询，还是来自按信息需求拆分的内容。第二，改写结果彼此冗余这一判断此前只作为方法设计的定性动机出现 [9]，没有在相同查询预算下测量。第三，"每条小问题更接近一处证据"这一机制没有在证据页层面检验过；分散度规律 [10] 是在经训练的检索器和维基百科段落上得到的，尚未在长 PDF 文档、由大语言模型零样本生成小问题的设定中检验。MMLongBench-Doc 与 LongDocURL 为每道题提供页面级证据标注 [1, 8]，使这些问题可以在公开数据上逐页测量。

本文为问题分解配置逐题等量的改写对照：每道题的改写条数与小问题条数严格相同，原问题保留，切块、检索器、多查询合并与取页规则完全相同。在这一设定下，分解与等量改写之间的差异只能来自查询内容。本文的核心问题是：**在查询条数相同的条件下，问题分解为何比等量改写更有助于长文档检索召回证据页。** 围绕这一问题，本文依次回答四个研究问题：

- RQ1（检索收益）：问题分解是否提高证据页命中率（证据页进入检索前 5 页的比例），且高于等量改写？
- RQ2（结果去向）：等量改写与问题分解分别如何改变原问题的前 5 页候选？
- RQ3（贴近机制）：问题分解找回的原问题漏检证据页，是否正是小问题比原问题更接近的页面（文档内相对相似度，下称贴近度）？在按通用语义模型计算二者贴近度相同的页面上，分解的找回率是否仍然更高？
- RQ4（分散调节）：同一题各证据页在内容上越分散（下称证据分散度），分解的增益是否越大？若不成立，"证据分散 → 小问题贴近度提高 → 漏检页找回率上升"中哪一步不成立？

此外，本文考察检索层面的差异在多大程度上体现于答案正确率。查询生成、读页作答与答案抽取均使用 deepseek-v4.1-flash。

在 MMLongBench-Doc 与 LongDocURL 的 927 道跨页题上，分解使证据页命中率提高 1.6 个百分点，等量改写提高 0.4 个百分点。改写主要保留原问题已取回的页，分解换入更多新页，并以约两倍于改写的比例找回原问题漏检的证据页；小问题对这些页的贴近度更高，但贴近只解释了部分找回优势。证据分散度与小问题贴近度之间只有弱关联，不足以产生可检测的调节效应。本文的主要贡献如下：

1. **等量对照下的候选页变化。** 在查询条数逐题相同的条件下，等量改写平均保留原问题前 5 页中的 4.51 页，问题分解保留 4.25 页。此前"改写彼此冗余"只作为方法设计的定性动机 [9]，本文给出等量预算下的测量。
2. **漏检页找回的贴近度机制及其边界。** 对原问题漏检的证据页，分解的找回率约为改写的两倍（7.6% vs 4.3%）；小问题对这些页的贴近度增量高于改写，且增量越大越容易被找回。在按通用语义模型计算二者贴近度相同的页面上，分解仍保留优势（6.3% vs 3.1%）；改按文档内分位拉平后，无论用通用语义模型还是检索器自身的分数，剩余差异都缩小到 0.4–1.6 个百分点。贴近是分解找回漏检页的主要线索，但剩余差异来自测量误差还是其他作用，尚无法区分。
3. **证据分散度调节假设的证伪与不成立步骤定位。** 在 15%–85% 分位的分散度范围内，可排除 ≥ 5 个百分点的正向调节效应；分散度与小问题贴近度提升只有弱正相关，未能转化为更高的找回率。在合成两页题上，分解对远距证据页的增益明显更大，说明测量流程能够检出这一效应；真实跨页题的多处证据多围绕同一主题，缺少可分离的子问题结构。维基百科段落检索中的分散度规律 [10] 不能直接推广到长 PDF 文档上的零样本问题分解。
4. **受控评估与复现材料。** 在两个长文档基准的 927 道跨页题上完成受控评估，并公开全部代码与实验记录。

## 2 方法

### 2.1 总体设计

<div class="flow">
<div class="box">题目与证据页</div><div class="arrow">→</div>
<div class="box">计算分散度 X</div><div class="arrow">→</div>
<div class="box">生成三种问法</div><div class="arrow">→</div>
<div class="box">5 种检索流程取前 5 页</div><div class="arrow">→</div>
<div class="box">证据页命中 → 统计检验</div><div class="arrow">→</div>
<div class="box">读页作答 → 官方评分</div>
</div>

本研究采用受控对照设计：所有检索流程共用同一 PDF 文本解析器（PyMuPDF）与同一组查询；向量检索流程共用检索向量模型 BAAI/bge-m3，流程之间只改变切块方式与查询方式，以将检索表现的差异归因于这两个因素。参照流程 B25 改用 BM25 打分（§2.5.6）。

### 2.2 数据

Table: Evaluation data after filtering.

| | MMLongBench-Doc [1] | LongDocURL [8] | Total |
|---|---|---|---|
| Questions / documents | 136 / 62 | 791 / 246 | **927 / 308** |
| Evidence pages | 374 | 2113 | 2487 |

两个数据集采用统一的题目筛选标准：题目须具备标准答案；证据来源于正文、版式或表格（排除纯图像题）；至少涉及 2 个不同的证据页，以确保证据分散度有定义；且所有证据页均具备可用文本层。表格仅作为解析后的纯文本使用。各类题目的示例见补充材料 S4。

开发调试与正式分析在文档层面严格分离：另取部分文档（MMLongBench-Doc 28 份、LongDocURL 随机抽取 40 份）构成练习集，仅用于代码调试、统计功效估计与阳性对照构造，不纳入正式分析。正式分析启动前，未检视正式题目上的任何结果。

### 2.3 证据分散度 X（用于 RQ4）

证据分散度 X 度量同一题目各证据页之间的内容差异程度。对每道题，使用向量模型（e5-large-v2）将各证据页的整页文本分别编码为向量，X 定义为该题所有证据页向量两两之间余弦距离的平均值；X 越大，各证据页在内容上的差异越大。

- 计算 X 的向量模型独立于检索向量模型（bge-m3），以避免使用检索模型的相似度度量来解释同一模型的检索表现。
- 换用另一向量模型（gte-large）重新计算时，两者相关系数为 r = 0.86，表明 X 对特定向量模型的选择具有稳健性。
- 在正式评测题目上，X 的第 15 与第 85 百分位分别为 0.060 和 0.144。

### 2.4 查询生成

为在查询条数受控的条件下比较问题分解与改写，语言模型针对每道题分别生成两组查询（提示词全文见代码）：

Table: Query sets generated for each question.

| Query type | Instruction (summary) | Role |
|---|---|---|
| Sub-questions (k) | Split the question into the smallest set of self-contained sub-questions, each asking for one piece of information found in one place; at most 5 | Method under test |
| Paraphrases (k) | Exactly k paraphrases that ask for the same information, without splitting | Matched control: same count as sub-questions for each question |

- 查询条数 k 由模型分解得到的小问题条数决定（1–5）；改写查询条数逐题与之相等，使两种方法的查询数量预算完全相同。
- 每道题生成 3 次：第 0 次采用温度 0（确定性生成，正式分析仅使用该次结果），第 1、2 次采用温度 0.7，仅用于评估结果对生成随机性的敏感程度。
- 当模型输出无法解析时，该题的分解与改写检索流程均回退为仅使用原问题，不剔除任何题目。
- 小问题与改写查询由 deepseek-v4.1-flash（经 API 调用）生成，读页作答与答案抽取也使用该模型。

### 2.5 检索流程

所有检索流程均执行相同的检索任务：给定一道问题，从源文档中检索并返回 **5 个不同的页**。各流程之间在文本切块方式、查询方式与打分方式上存在差异；以下依次说明各处理环节，并于末节汇总五种检索流程。

#### 2.5.1 文本解析

所有检索流程共用同一份文档解析结果。系统使用 PyMuPDF 按阅读顺序提取每一行文本，并记录其所在页码、所属文本块（由 PyMuPDF 识别的段落单元）、字号及加粗属性；表格同样按解析所得纯文本处理，不进行图像识别。整篇文档据此展开为一条带页码标注的词序列，后续切块操作均在该序列上执行。

#### 2.5.2 两种切块方式

检索在文本块级别计算相关性得分、在页面级别返回结果（§2.5.4），以避免页内无关内容降低局部相关段落的匹配度。单页文档通常包含多个不同主题的内容；若将整页文本编码为单一向量，目标段落的语义表征会与页内其余文本混合，从而降低其与查询的相似度。将文档切分为约 300 词的文本块后，相关段落可被独立编码与检索。本文比较以下两种切块方式：

(1) 定长切块（P1）：该方式不依赖文档内容结构，沿全文词序列按每块 300 词、相邻两块重叠 50 词（即每次前移 250 词）的固定窗口依次切分，以减少句子在切块边界处被截断造成的信息缺失。单个文本块允许跨越页面边界。

(2) 结构化切块（P2、P2m、P3、B25）：该方式依据文档自身的章节层级与段落边界进行切分，具体规则如下：

1. 标题行识别：一行文本需同时满足长度为 1–15 个词、包含字母、不以句号结尾，且满足以下任一条件，方可判定为标题：字号 ≥ 正文字号的 1.15 倍；字体加粗且字号不小于正文字号；文本与 PDF 书签（目录）中的某一标题一致。其中，正文字号定义为全文出现频次最高的字号。
2. 章节边界切分：识别到标题行时即起始新文本块；连续出现的多级标题（如"第 3 章 > 3.1 节"）合并为单条多级标题前缀。
3. 段落完整性保持：同一章节内，按阅读顺序将完整段落依次并入当前文本块，累计词数达到约 300 词时起始下一文本块，不在段落内部断开；单个段落超过 300 词时，按每 300 词切分。
4. 标题前缀拼接：标题不单独成块，而是与其后的第一段合并为同一文本块；该章节的每个文本块在参与检索时均于开头拼接所属标题（格式为 "标题: 正文"），以保留文本块所属的章节主题信息。

两种切块方式生成的文本块粒度存在差异：在 MMLongBench-Doc 正式文档上，单篇文档的文本块数量中位数在结构化切块下为 81 块，在定长切块下为 36 块。因此，P2 与 P1 的差异同时包含切分边界位置与文本块大小两方面因素；探索性分析 E3 仅作描述性报告，不将该差异单独归因于文档结构本身。此外，基于规则的标题识别存在误差（人工抽查精确率：MMLongBench-Doc 约 0.52–0.70，LongDocURL 约 0.36），但由于 P2、P2m 与 P3 使用同一份切块结果，该误差不影响问题分解与改写之间的比较。

#### 2.5.3 查询构造与打分方式

各检索流程采用受控的查询集合构造与相关性打分设计，以分离查询内容对检索结果的影响：

(1) 原问题（P1、P2、B25）：直接使用题目原始文本作为查询执行检索。

(2) 原问题 + k 条改写（P2m）：由语言模型生成 k 条语义与原问题完全相同、措辞不同的改写查询（提示词见下文），与原问题共同构成查询集合。该流程作为受控对照，其查询条数与 P3 逐题严格相等；仅当 P3 优于 P2m 时，检索增益方可归因于按信息需求拆分问题，而非查询条数的增加。

(3) 原问题 + k 条小问题（P3，待检验的方法）：由语言模型将原问题拆分为数量最少的一组自包含小问题，每条小问题仅针对文档中单处即可定位的一项信息。原问题始终保留在查询集合中（已有文献表明移除原问题会损害问题分解的检索效果 [4]）。

问题分解与改写使用固定的英文提示词，实验过程中未作修改，原文如下：

> 分解：Question about a long document: {q}. Break this question into the smallest set of self-contained sub-questions whose answers are needed to answer it. Each sub-question should ask for one piece of information that could be found in one place in the document. If only one piece of information is needed, return one sub-question. Use at most 5. Do not answer the question. Output only a JSON list of strings.
>
> 改写：Question about a long document: {q}. Write exactly {k} different paraphrases of this question. Each paraphrase must ask for exactly the same information as the original, as one complete question. Do not split it into parts, and do not add or drop details. Do not answer the question. Output only a JSON list of {k} strings.

以原问题"调查中，外国出生的拉丁裔和用手机受访的拉丁裔，哪个人数更多？"为例，各向量检索流程的查询集合如下：

Table: Example query sets (illustrative) for the question "According to the report, which group is larger in the survey: foreign-born Latinos or Latinos interviewed by cellphone?"

| Pipeline | Query set |
|---|---|
| P2 | ① original question |
| P2m (k = 2) | ① original question; ② "According to the report, which group has more people: foreign-born Latinos or Latinos interviewed by cellphone?"; ③ "Between foreign-born Latinos and Latinos interviewed by cellphone, which group is larger in the survey?" |
| P3 (k = 2) | ① original question; ② "How many foreign-born Latinos are in the survey?"; ③ "How many Latinos were interviewed by cellphone in the survey?" |

(4) 相关性打分方式：查询与文本块之间的相关性得分采用以下两种方式计算：

- 向量检索（P1、P2、P2m、P3）：使用 BAAI/bge-m3 将每个文本块与每条查询分别编码为经 L2 归一化的稠密向量，文本块得分定义为查询向量与文本块向量的余弦相似度。该方式基于语义表示计算相关性，在查询与文本块用词不一致时仍可完成语义匹配。
- 关键词检索（B25）：采用 BM25 算法，依据查询词在文本块中的出现次数及其在全文中的稀有程度计算得分（参数 k1 = 0.9、b = 0.4；预处理包括转为小写、按字母与数字切词，不执行词干提取）。该方式仅依据词面重合度计算匹配得分，作为传统关键词检索参照基线。

#### 2.5.4 文本块到页面的映射

页面级检索结果由各页内最高得分文本块的排序决定。系统将所有文本块按得分由高到低排序，依次读取各文本块所在的页码并跳过已入选页码，直至取满 5 个不同的页；因此，任一页面的排序名次取决于该页内得分最高的文本块。若单个文本块跨越两页，则两页均计入其所属页码。所有检索流程的页面预算均固定为 5 页以保证比较条件一致，且均不引入重排模型，以避免重排模型自身的增益与问题分解的作用相互混淆。

#### 2.5.5 多查询得分合并（P2m、P3）

多查询检索流程（P2m、P3）**取各查询相似度的最大值**作为文本块的合并得分。具体而言，每个文本块分别与查询集合中的每条查询计算余弦相似度，取其中的最大值作为该文本块的最终得分，再按 §2.5.4 的规则映射至页面。在该规则下，任一文本块只需与查询集合中的至少一条查询高度相似，即可获得较高的合并得分并进入候选前列。

Table: Max fusion example (cosine similarity; chunk g contains the cellphone count).

| Chunk | Page | Original question | Sub-question ② | Sub-question ③ | Max-fused score |
|---|---|---|---|---|---|
| a | 3 | 0.82 | 0.60 | 0.55 | 0.82 |
| b | 7 | 0.75 | 0.50 | 0.48 | 0.75 |
| g | 15 | 0.52 | 0.45 | 0.88 | 0.88 |

最大值合并使针对单一证据的小问题能够独立提升目标页面的排序位置。如上表所示，第 15 页包含"用手机受访的人数"的相关内容：文本块 g 与原问题的相似度仅为 0.52，仅使用原问题时未能进入前 5 页；针对该项信息的小问题 ③ 与文本块 g 的相似度达到 0.88，经最大值合并后第 15 页排名第一。这一局部匹配过程对应于 H1、H3 所假定的作用机制。此外，当查询集合仅含一条查询时，取最大值运算等价于单查询检索，因此不会改变 P2 的检索结果。

本文未采用多查询检索中常用的排名融合（Reciprocal Rank Fusion, RRF）。RRF 先按每条查询独立排序，再按各查询下的名次倒数相加计算合并得分；练习集上的阳性对照诊断（§2.8）显示，该方式会使在多条查询下均排名靠前的页面获得更高的累加得分，从而排在仅与单条小问题高度匹配的页面之前，抵消了问题分解的作用，因此本文改用取最大值合并。RRF 下的结果见补充材料 S2。

#### 2.5.6 五种检索流程汇总

Table: The five retrieval pipelines.

| Pipeline | Chunking | Query set | Scoring and fusion | Role |
|---|---|---|---|---|
| P1 | Fixed-size, 300 words, 50-word overlap | Original question | bge-m3 cosine | Chunking comparison with P2 (E3) |
| P2 | Structure-aware | Original question | bge-m3 cosine | Single-query baseline |
| P2m | Structure-aware | Original + k paraphrases | bge-m3 cosine, max fusion | Matched paraphrase control (RQ1–RQ3) |
| P3 | Structure-aware | Original + k sub-questions | bge-m3 cosine, max fusion | Decomposition under test (RQ1–RQ4) |
| B25 | Structure-aware | Original question | BM25 | Lexical reference (E4) |

### 2.6 评价指标

检索性能与下游问答表现通过以下指标度量：

- 证据页命中（主指标）：对每个（题目，证据页，检索流程）组合，记录该证据页是否进入检索返回的前 5 页（命中记为 1，未命中记为 0）。汇总时按题目加权（每个证据页权重 = 1 / 该题证据页数），使每道题的总权重相等。
- 找回（用于 H3）：限定于 P2 未命中的证据页（下称漏检页），记录该页是否被 P3 命中；该子集上的命中比例定义为漏检页找回率。
- 答案正确率（次要指标）：度量基于检索页面所生成最终答案的正确比例，具体流程见 §2.9。

### 2.7 统计分析

**检索命中率差异（RQ1）。** 两条检索流程的整体性能差异通过题级证据页命中率之差度量。对每道题计算两条检索流程在题内证据页上的命中比例之差（等价于对每个证据页按 1 / 证据页数加权），报告样本均值及按文档聚类的 bootstrap 95% 置信区间（1,999 次重抽样），以处理同一文档内题目间的非独立性。

**统计推断方法。** 927 道题嵌套于 308 份文档（每份 1–18 题，其中 111 份仅含 1 题），同一文档内的题目共享版式、解析质量与切块结果，彼此不独立；因此本文的区间估计与假设检验均以文档为重抽样单位。区间估计采用文档聚类 bootstrap：每次从 308 份文档中有放回地抽取 308 份，被抽中的文档带上其全部题目，重新计算统计量，重复 1,999 次，取第 2.5 与第 97.5 百分位作为 95% 置信区间。假设检验（阳性对照与 H1、H1b、H3）采用受限的 wild cluster bootstrap：先在原假设下拟合模型并取残差，每轮对每份文档独立地以等概率乘以 +1 或 −1（Rademacher 权重，同一文档内的全部题目同号），重建因变量后重新计算以聚类稳健标准误（CR1）标准化的 t 统计量，重复 9,999 次；单侧 *p* 值取随机 t 不小于观测 t 的比例 (k + 1) / (B + 1)。对配对均值差而言，这一过程相当于在每份文档内随机对调两条检索流程的结果标签。文档数较少、各文档题目数不等时，聚类稳健标准误配合 t 分布查表所得的 *p* 值往往偏小，而 wild cluster bootstrap 直接由数据构造原假设下的分布，实际第一类错误率更接近名义水平。

**检索结果变动分析（RQ2）。** 多查询对单查询基线检索结果的改变通过返回页面的重合度与新增页面构成度量。在每道题上分别将 P2m、P3 的前 5 页与 P2 的前 5 页对照，比较两项机制指标：与 P2 重合页数之差（M2），以及新进入前 5 的页面中证据页所占比例之差（M3）。

**漏检页找回与查询贴近度（RQ3）。** 该分析限定于 P2 的漏检页，检验问题分解找回漏检页是否源于小问题与目标页具有更高的语义贴近度（下称贴近度）。贴近度采用独立于检索器的向量模型（e5-large-v2）计算：在同一文档内将查询与各页的相似度标准化，取同一查询集合中的最大值，再减去该题非证据页的平均水平。小问题相对原问题的贴近度增量记为 Δ_sub，改写相对原问题的贴近度增量记为 Δ_para。分析采用文档内相对位置而非原始相似度，原因在于小问题文本较短，对所有页面的相似度整体偏低，而多条查询取最大值又对所有页面整体偏高，且检索结果仅取决于文档内的相对名次。具体包含以下检验：

- H3(a)：以 P3 是否找回漏检页为因变量，对 Δ_sub、原问题本身的贴近度及协变量建立加权线性回归（采用按文档聚类的 wild cluster bootstrap，9,999 次重抽样），效应量定义为 Δ_sub 从第 15 到第 85 百分位时找回率的变化；
- H3(b)：检验 Δ_sub − Δ_para 的均值是否大于 0；
- M1：在两类查询贴近度增量相近（|Δ_sub − Δ_para| ≤ 0.2）的漏检页子集上，计算 P3 与 P2m 的找回率之差。

**证据分散度调节分析（RQ4）。** 该分析分两步考察证据分散度是否放大问题分解的增益，并检验其潜在作用机制的具体步骤：

- 分散度调节检验（H1、H1b）：对每个证据页计算命中差 d（H1 为 P3 − P2，H1b 为 P3 − P2m；取值 −1、0、1），以 d 为因变量、证据分散度 X 为自变量建立加权线性回归（权重 1 / 证据页数），控制证据页数、是否涉及表格、文档页数和数据集；效应量定义为回归斜率 × (X 第 85 百分位 − 第 15 百分位)，单位为百分点，区间估计采用按文档聚类的 wild cluster bootstrap（9,999 次重抽样）。最小有意义效应设定为 5 个百分点：问题分解每题需额外执行 k 次模型调用和 k 次检索，若增益小于此值，专门针对高分散题目启用分解不具实际收益。若效应量显著小于 5 个百分点且不显著大于 0，则判定"调节不存在"。
- 具体步骤检验（M4）：计算题级分散度 X 与 Δ_sub 的相关系数（M4a），以及按 X 三等分后各组漏检页上 P3 的找回率（M4b）。

### 2.8 阳性对照

本研究在正式实验前利用练习集文档上的合成题开展阳性对照，以验证检索实现与评价指标能否检出已知的问题分解效应。合成题的两处证据在构造上彼此可分，答案所在页在出题时即已知，问题分解理应有效。题目构造流程如下：

1. 在同一份练习集文档中随机抽取两页，按两页 e5 向量的余弦距离分为"近"（低于正式题分散度 X 的第 15 百分位 0.060）与"远"（高于第 85 百分位 0.144）两类；
2. 由语言模型（Qwen3.5-9B）分别仅依据其中一页生成一道该页即可回答的事实题；
3. 由同一模型将两道题合并为一个必须同时找到两页信息才能回答的问题，要求读起来是一个问题而非两问拼接（不得使用 `and also`、`respectively`、`both`、分号、编号或多个问号），并以规则过滤显式并列；"近""远"各保留 40 题，共 80 题（52 份文档）。

原计划合并练习集中现成的单页题，但练习集仅有 76 道此类题目，无法凑足近、远各 40 对，因此在查看任何结果之前改为逐页生成。小问题与改写查询的生成方式与正式实验相同。

通过标准为：在全部合成题上，P3 与 P2m 证据页命中之差的加权均值显著大于 0（单侧 wild cluster bootstrap，按文档聚类，*p* < .05）；近、远两类只作描述，不单独检验。

### 2.9 答案生成与评分

下游问答评测基于各检索流程检索到的 5 页生成答案并计算正确率。具体而言，每页截取前 1,500 词并按检索顺序排列后输入语言模型（deepseek-v4.1-flash），限定仅依据所给页面文本作答；若页面中不含所需信息，则按提示词约束明确声明无法回答。随后采用两个基准官方的答案抽取提示词与评分脚本计算正确率 [1, 8]（官方抽取步骤原用 GPT-4o，本研究统一改用上述同一语言模型）。

此外，本研究开展以下探索性分析（均作描述性报告，不设证伪标准）：

- E1：在 MMLongBench-Doc 的 95 道文档内无答案题目上，考察各检索流程下生成答案的正确拒答率；
- E2：比较各检索流程按证据页命中与按答案正确率所得排序的一致性；
- E3：考察结构化切块与定长切块（P2 vs P1）的命中差异随证据分散度的变化情况；
- E4：评估关键词检索与向量检索（B25 vs P2）在证据页命中上的互补程度；
- 证据页上限：不经检索，直接向同一模型提供该题的全部标注证据页（按页码顺序，每页同样截取前 1,500 词；平均 2.68 页，42 题超过 5 页），其余设置不变，以估计检索完全正确时的答案正确率。

## 3 结果

本节围绕问题分解的检索增益、作用机制与适用条件按递进逻辑展开。§3.1 首先通过阳性对照确认检索与测量流程能够检出问题分解的作用；§3.2 验证真实跨页问题上问题分解的检索增益，并与等量改写对照；§3.3 与 §3.4 依次解析这一增益的作用机制，分别考察问题分解如何改变候选页集合，以及小问题为何能够找回原问题漏检的证据页。§3.4 的机制分析引出一项可检验推论，即证据越分散则问题分解的增益越大，§3.5 对该推论加以检验；§3.6 考察检索层面的增益在多大程度上体现于最终答案正确率；§3.7 界定上述结论成立的条件。所有实验的查询生成与读页作答均使用 deepseek-v4.1-flash；除另行说明外，区间均为按文档聚类的 bootstrap 95% 置信区间。

### 3.1 阳性对照：测量流程能够检出问题分解的增益

练习集合成两页题上的阳性对照表明，本文的检索与测量流程能够有效检出问题分解相对等量改写的检索增益。该组合成题的两处证据在构造上彼此可分，符合问题分解的适用前提：在全部合成题上，P3 的证据页命中率高于 P2m 达 3.7 个百分点（单侧 *p* = .029，达到通过标准）；按两页证据分散度作描述性分层（未作检验），分散度较高时点估计增益为 6.2 个百分点，分散度较低时为 1.3 个百分点。因此，真实问题上的结果不能归因于检索流程或评价指标灵敏度不足；该结果为下文在真实跨页问题上评估效应幅度及检验分散度调节关系提供了测量依据。

### 3.2 RQ1：问题分解提高证据页命中率，等量改写几乎无增益

Table: Top-5 evidence-page hit rates across the five retrieval pipelines (927 questions, %). P1, P2, and B25 do not use the language model.

| Pipeline | Evidence-page hit | All evidence found | At least one found |
|---|---|---|---|
| P1 (fixed-size chunks) | 49.9 | 32.6 | 68.5 |
| P2 (structure-aware chunks) | 54.3 | 34.3 | 76.3 |
| P2m (+ paraphrases) | 54.7 | 34.5 | 76.7 |
| P3 (+ sub-questions) | **55.8** | **35.1** | **78.4** |
| B25 (BM25) | 49.5 | 30.4 | 70.2 |

在真实跨页问题上，以原问题单查询检索流程（P2）为基线，问题分解（P3）使证据页命中率提高 1.6 个百分点 [+0.3, +2.9]，而等量改写（P2m）相对基线的点估计变化仅为 0.4 个百分点 [−0.5, +1.3]（区间含 0；图 2a）。直接比较两条多查询检索流程，P3 − P2m 的点估计为 +1.1 个百分点 [−0.1, +2.4]（区间含 0）；取前 10 页时 P3 高于 P2m 达 +1.9 个百分点 [+0.7, +3.0]，取前 3 页时点估计为 +0.6 个百分点 [−0.7, +1.9]（S2）。作为单查询检索流程间的参照，结构化切块比定长切块高 4.4 个百分点 [+1.9, +7.0]，关键词检索 BM25 比向量检索低 4.7 个百分点 [−7.5, −1.9]。这两项差异均不随证据分散度系统变化（E3：结构化切块相对定长切块的命中差在 X 的第 15 至第 85 百分位之间变化 +2.7 个百分点，*p* = .28；E4：BM25 相对向量检索为 −3.0 个百分点，*p* = .26）。关键词检索与向量检索存在一定互补（E4）：按 1/n_ev 加权，10.8% 的证据页仅被 BM25 命中，15.5% 仅被向量检索命中，38.8% 被二者同时命中，二者并集覆盖 65.0% 的证据页，高于任一单一检索方式。

按生成的小问题条数作描述性分层，P3 相对 P2m 的正向点估计集中在语言模型实际拆出至少 2 条小问题的题目上：在该子集（454 题）中 P3 − P2m 为 +2.0 个百分点 [−0.1, +4.1]（区间含 0），而在仅生成 1 条小问题的子集（473 题）中仅为 +0.3 个百分点 [−0.8, +1.6]；因小问题条数由语言模型决定，该分层仅作描述性分析（讨论见 §3.8）。由于两条多查询检索流程的查询条数逐题严格相等，P3 与 P2m 在检索结果上的任何差异均只能归因于查询内容的不同；下文据此进一步检验查询内容差异如何改变返回的候选页集合。

### 3.3 RQ2：等量改写主要保留原有候选页，问题分解换入更多新页

查询内容差异对检索结果的直接影响，首先体现为问题分解比等量改写更大程度地替换了 P2 的前 5 页候选集合。等量改写平均保留 P2 前 5 页中的 4.51 页，问题分解保留 4.25 页，重合页数之差为 +0.26 [+0.20, +0.33]（M2）；69.1% 的题目在加入改写查询后前 5 页与 P2 完全一致，而加入小问题后该比例降至 57.5%。在温度 0.7 下重新生成两次查询时，上述重合页数之差分别为 +0.20 与 +0.23，与第 0 次生成结果一致。

Table: Evidence pages entering and leaving the top 5 relative to P2 (% of evidence pages, weighted by 1/n_ev).

| Pipeline | Gained | Lost | Net change | Pages swapped per question |
|---|---|---|---|---|
| P2m | 2.3 [+1.6, +3.1] | 1.9 [+1.2, +2.7] | +0.4 [−0.5, +1.3] | 0.49 |
| P3 | 4.4 [+3.3, +5.5] | 2.8 [+2.0, +3.7] | +1.6 [+0.3, +2.9] | 0.75 |

按证据页进入与移出前 5 页拆分净变化后可见（图 2b），问题分解的正向净变化源于新找回更多原问题漏检的证据页，而非减少原有命中页的移出。相对单查询基线，问题分解新找回占全部证据页 4.4% 的页面、使 2.8% 移出前 5 页，等量改写对应比例分别为 2.3% 与 1.9%；在点估计上，问题分解比等量改写多找回 2.1 个百分点，同时也多移出 0.9 个百分点。与此同时，新进入前 5 页的候选页中证据页所占比例在两条检索流程间相近（P3 为 14.2%，P2m 为 12.3%；P2m − P3 = −1.8 个百分点 [−5.5, +1.9]，区间含 0，M3）。这表明问题分解并未提高新增候选页中证据页的命中比例，而是通过替换更多候选页，使更多原问题漏检的证据页进入前 5 页。由此引出下一步待检验的机制问题：问题分解通过何种打分变化使原问题漏检的证据页进入前 5 页。

### 3.4 RQ3：小问题更贴近原问题漏检的证据页，但贴近只解释部分找回优势

针对上节观察到的漏检证据页换入现象，本节检验查询贴近度机制：当小问题对原问题漏检页的贴近度高于原问题与等量改写时，目标页得分更可能超过第 5 名页面的分数从而被找回。该检验限定于 P2 漏检的证据页子集：P2 共漏检 1,296 个证据页，排除 10 个无法计算贴近度的页面（不含可用文本或相似度恒定）后剩余 1,286 页；在该子集上，P3 的找回率为 7.6%，P2m 为 4.3%。主检验采用独立于检索器的向量模型 e5-large-v2 计算贴近度（定义见 §2.7）。

Table: Closeness tests on P2-missed evidence pages. Δ_sub and Δ_para denote the within-document closeness gains of sub-questions and paraphrases over the original question (e5).

| Test | Result |
|---|---|
| H3(a): change in P3 recovery for Δ_sub from P15 to P85 | **+4.8** pp, *p* = .016 |
| H3(b): mean of Δ_sub − Δ_para | **+0.044**, *p* = .004 |
| H3 decision ((a) and (b) both significant, Holm threshold .0167) | Supported (*p* = .016) |
| M1: P3 − P2m recovery where \|Δ_sub − Δ_para\| ≤ 0.2 | **+3.1** [+1.3, +5.1] pp, 701 pages (6.3% vs. 3.1%) |

基于独立语义模型的两项贴近度预测均得到支持：小问题对漏检页的贴近度增量越大，该页被找回的概率越高（H3(a)）；同时，小问题的贴近度增量平均高于等量改写（H3(b)）。其中，H3(b) 的成立依赖文档内标准化：若直接按未经标准化的原始余弦相似度计算，两者均值差的点估计仅为 +0.0006（*p* = .24），未呈显著差异。

然而，e5 度量的贴近度只能解释部分找回率差异。在按 e5 计算小问题与等量改写贴近度增量相近（|Δ_sub − Δ_para| ≤ 0.2）的 701 个漏检页上，问题分解的找回率仍约为等量改写的两倍（6.3% vs 3.1%，M1，经 Holm 校正后显著）。这一剩余差异可能源于两方面：一是问题分解存在贴近度以外的作用，二是贴近度的测量未能完全拉平两类查询。

为区分这两种解释，本文在相同的匹配标准下比较了不同的贴近度口径（图 3，S3）。改按文档内分位排名界定"同样贴近"时，剩余差异明显缩小：e5 口径下分位差 ≤ 1% 与 ≤ 2% 时分别为 +1.6 [−1.7, +5.0]（313 页）与 +1.2 [−1.5, +3.8]（480 页），检索器 BGE-M3 自身得分口径下分别为 +0.4 [+0.0, +1.1]（487 页）与 +1.5 [+0.5, +2.7]（617 页）。相同门槛下两种口径的结果相近，因此不能认为换用检索器自身的分数即可消除剩余差异；差异的缩小主要来自更严格的分位匹配。此外，按 BGE-M3 口径匹配的漏检页上两条流程的找回率仅为 3%–4%（e5 口径约为 6%–8%），这些页对两种方法都难以找回，较小的差值部分反映了地板效应。综上，小问题更贴近原问题漏检的证据页（H3 支持），这是问题分解找回漏检页的主要线索；但贴近只解释了部分找回优势，剩余差异来自贴近度测量的误差还是贴近以外的作用，本文的数据尚不能区分（见 §3.8）。检索器原始得分的分解作为描述性结果列于 S3。

上述局部贴近机制引出一项关于证据结构的可检验推论：若问题分解通过使各条小问题分别提高单一证据页的贴近度而生效，则同一题目的证据页在内容上越分散，单条原问题越难对各处证据同时保持较高贴近度，问题分解的检索增益理应越大。§3.5 检验这一推论。

### 3.5 RQ4：证据分散度不调节问题分解的检索增益

针对上节提出的分散度推论，尽管 §3.1 的人工合成题符合问题分解增益随证据距离增大而上升的预期（远距 +6.2 个百分点，近距 +1.3 个百分点），但在 927 道真实跨页题上，问题分解相对原问题（H1）与相对等量改写（H1b）的命中率增益均不随证据分散度 X 增大：

Table: Moderation by evidence dispersion X (change from the 15th to the 85th percentile of X, pp; ±1.96 cluster-robust SE).

| Quantity | Estimate |
|---|---|
| H1: change in P3 − P2 | −0.8 [−3.0, +1.4] |
| H1b: change in P3 − P2m | −0.4 [−2.6, +1.8] |
| P3 − P2 by X tercile (low / middle / high) | +2.2 / +1.7 / +0.8 |

两项调节效应的置信区间均未显著偏离零值，且区间上限均低于 5 个百分点的最小有意义效应阈值，按 §2.7 的判定规则均判为证伪（图 4）。将样本限定于拆出至少 2 条小问题的题目子集时，结论保持不变（−0.9 [−4.4, +2.4]）；十项稳健性分析的效应估计均未超出 −1.7 至 +1.6 个百分点的范围（S1）。

分步检验表明，“证据分散度更高 → 小问题贴近度增量更大 → 漏检页找回率上升”这一三步推论在第一步即因关联过弱而无法产生可检测的找回增益：

Table: Stepwise tests from dispersion to closeness and recovery (P2-missed evidence pages).

| Quantity | Estimate |
|---|---|
| M4a: r(X, Δ_sub) | **+0.135** [+0.055, +0.206] |
| M4a with X from gte-large | +0.105 [+0.025, +0.173] |
| M4b: P3 recovery by X tercile (low / middle / high) | 8.0% / 8.7% / 6.3% |
| M4b: high − low | −1.7 [−7.6, +2.9] pp |

定量换算显示，上述微弱的正相关不足以在检索层面形成可检测的调节效应。在同一批漏检页上，X 从第 15 百分位升至第 85 百分位仅使 Δ_sub 平均增加 0.11；按 §3.4 估计的贴近度与找回率关系折算，漏检页找回率仅相应提高约 0.7 个百分点，折算至全部证据页的命中率增幅不足 1 个百分点，低于本研究的统计检出能力。这一量级与 M4b 中找回率未随 X 上升及 H1 未检出正向调节效应的结果一致。

合成题与真实跨页题的上述差异源于两者的证据结构不同。合成题由两道涉及独立事实的单页题合并构造而成，分解所得两条小问题分别对应单一证据页；而真实跨页题的多处证据通常涉及同一主题，X 的第 15 与第 85 百分位仅为 0.06 与 0.14（余弦距离），分解生成的小问题在语义上依然相近，且 473 / 927 道题目仅被拆为 1 条小问题。按数据集分别考察，MMLongBench-Doc 上的 H1 点估计为 −4.9（136 题，置信区间较宽），LongDocURL 上为 −0.3，两个数据集的 X 分布相近（中位数分别为 0.089 与 0.099），均未呈现正向调节趋势。因此，Chen 等 [10] 在维基百科段落检索中发现的目标越分散、经训练的多查询检索器增益越大的规律，不能直接推广至长 PDF 文档内由大语言模型零样本生成小问题的检索设定。至此，检索层面的作用机制与调节效应已明确，下一步需考察上述检索命中率增益在多大程度上体现于下游问答结果。

### 3.6 检索增益在答案层面方向一致，但幅度更小

为考察检索阶段的命中率增益能否转化为最终作答表现的提升，本文将各检索流程取回的 5 页输入同一语言模型生成答案并按官方评分脚本评测；探索性分析显示，各检索流程在答案正确率上的排序与证据页命中率排序一致：

Table: Answer accuracy with the official scorers (%; reader and answer extraction: deepseek-v4.1-flash).

| Pipeline | MMLongBench-Doc (136) | LongDocURL (791) | All (927) |
|---|---|---|---|
| P1 | 30.8 | 48.3 | 45.7 |
| B25 | 29.2 | 48.1 | 45.3 |
| P2 | 32.2 | 51.7 | 48.9 |
| P2m | 34.6 | 51.7 | 49.2 |
| P3 | **35.3** | **52.5** | **50.0** |
| Gold evidence pages (upper bound) | 58.8 | 65.9 | 64.9 |

本文只使用两个基准中证据跨页且具备文本层的题目子集，且每题只向模型提供 5 页文本，因此上述正确率不能与基准排行榜上完整测试集的结果直接比较。在两个数据集上，问题分解（P3）的答案正确率点估计均为最高，其后依次为 P2m、P2、P1 与 B25（LongDocURL 上 P2m 与 P2 持平），但多查询方法的正确率增幅未达统计显著。在题目层面，证据页命中率与答案得分变化方向相反的情况极少出现（P3 对比 P2 为 9 / 927，P3 对比 P2m 为 12 / 927）。全集上，P3 相对 P2 的正确率点估计变化为 +1.2 个百分点 [−0.7, +2.9]，相对 P2m 为 +0.8 个百分点 [−0.9, +2.4]，置信区间均包含 0。由于检索阶段的命中率增益仅为 1–2 个百分点，且进入候选集的证据页仍需经生成模型准确提取并整合信息，检索增益在答案层面的点估计幅度进一步缩小。与证据页上限相比，检索仍有较大损失：直接提供标注证据页时正确率为 64.9%，比 P3 高 14.9 个百分点 [+11.5, +18.4]（MMLongBench-Doc +23.5，LongDocURL +13.4；仅含不超过 5 个证据页的 885 题时为 +14.0）。P3 相对 P2 的增益只覆盖了 P2 与上限之间差距的约 7%。同时，即使提供全部证据页，仍有约 35% 的题目答错，说明阅读与跨页整合同样是主要误差来源。此外，在 95 道文档内无答案题目上，各检索流程的正确拒答率介于 82%–86% 之间，P3 与 P2 未见显著差异（P3 − P2 = −1.1 [−7.3, +5.4]），未发现问题分解降低无答案题目的正确拒答率。本节下游问答结果均作为探索性描述报告，不设假设检验判定标准；综合检索与作答结果后，下文进一步界定上述结论成立所依赖的前提条件。

### 3.7 结论成立的条件

本文关于问题分解优于等量改写的结论依赖于多查询得分合并方式与题目证据形态两项条件。第一是多查询结果的合并方式：本文主分析对每页取各查询得分的最大值；若改用排名融合（RRF），问题分解的证据页命中率反而显著低于等量改写（前 5 页为 −2.6 个百分点 [−3.8, −1.3]；S2）。其可能原因在于，RRF 按各查询下的名次倒数求和，等量改写的各条查询所得页面排序高度一致，同一页面的得分相互累加；而问题分解的各条小问题分别将不同页面排在前列，单页累加得分相对较低；取最大值合并则使仅与单条小问题高度匹配的页面凭该查询下的得分即可进入前 5，这正是 §3.4 所述局部贴近机制生效的必要条件。第二是证据形态：上述结论仅针对证据分布于至少 2 页且具备可用文本层的跨页题目，单页题目与纯图像题不在本研究范围内。

此外，本文将表格按解析所得纯文本处理，未保留行列结构。由于所有检索流程共用同一份解析结果，这一处理不影响流程之间的比较，但会影响结果的适用范围。检索后作答时，涉及表格的题目（314 题）正确率比不涉及表格的题目（613 题）低 13.0 个百分点（P3：41.4% vs 54.4%；[−20.1, −5.8]）；直接提供标注证据页时，差距缩小为 4.4 个百分点（62.0% vs 66.4%；[−11.4, +2.2]），两类题目的逐页证据命中率相差 3.5 个百分点（53.6% vs 57.0%；[−9.7, +2.9]）。可见表格题在检索后作答时的额外损失既不主要来自对压平表格文本的阅读，也不能由逐页命中率的差异完全解释，其来源有待进一步分析。按是否涉及表格作描述性分层（非事先设定）时，P3 相对 P2m 的命中优势集中在表格题上（+3.7 个百分点 [+1.1, +6.4]；非表格题 −0.2 [−1.4, +1.1]；控制证据页数、文档页数、数据集与分散度后，交互项为 +3.4 个百分点，*p* = .02）。进一步拆分显示，这一优势主要来自 LongDocURL 中要求列出相关表格名称的题型（104 题；+8.1 [+2.8, +13.8]），其余表格题仅为 +1.5 [−1.0, +4.3]。该题型多以并列的两项主题提问，并附带固定的作答格式说明；小问题通常拆开并列主题且不含格式说明，而部分改写保留了格式说明。因此，这一差异更可能反映题型，而非表格结构本身。保留表格结构的解析方式（如将表格转换为 Markdown）是否改变问题分解的增益，本文未作检验。

### 3.8 局限与后续研究

**分解是否充分。** 927 道题均为跨页题，但语言模型对其中 473 题只拆出 1 条小问题，相当于未作分解。分解提示词要求"若只需要一条信息，则返回一条小问题"，模型常把证据跨页的题目也判断为只需一条信息。按拆出条数作描述性分层，只拆出 1 条的题目上 P3 − P2m 为 +0.3 个百分点 [−0.8, +1.6]，拆出至少 2 条的题目上为 +2.0 [−0.1, +4.1]，而在每题固定可拆为两问的合成题上为 +3.7（§3.1）；条数分布为 1 条 473 题、2 条 302 题、3 条 81 题、4 条 43 题、5 条 28 题。由于条数由模型自行决定，拆得多的题目可能本身更适合分解，上述差异不等于强制多拆的因果效应；但近半数题目未被拆开会稀释整体估计，现有结果可能低估了充分分解的作用。后续研究可将小问题条数作为实验因素（模型自定、至少 2 条、按标注证据页数拆分作为上限），改写条数仍逐题匹配；并改进分解器，例如提供拆分示例，或先判断作答需要哪些页面的信息再拆分。

**贴近之外的剩余差异。** §3.4 的剩余找回差异尚不能归因。后续研究应事先定义检索器口径的贴近度，在相同匹配标准下比较不同测量，并处理低找回率带来的地板效应。

**表格结构。** 将表格转换为 Markdown 后重新作答的探索性实验尚未完成（1,310 行中已作答 1,054 行，尚未评分），结果待补。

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
11. Yin, Lu, Qi, Shen. When Should Queries Be Decomposed? A Stage-Aware Study. EMNLP 2026 Findings. arXiv:2606.08577.
12. Aloteibi. Evidence Fragmentation Is a Distinct Failure Mode in Chunked Retrieval. Information 17(11):1129, 2026.

## 补充材料

### S1 分散度调节检验的判定规则与稳健性

**判定规则。** H1 预测分解相对原问题的命中增益（P3 − P2）随证据分散度 X 增大；H1b 预测扣除查询条数的作用后（P3 − P2m）仍然如此。回归设定见 §2.7。

Table: Decision rules for H1 and H1b (effect: change from the 15th to the 85th percentile of X).

| Outcome | Condition |
|---|---|
| Supported | Effect significantly > 0; an effect ≥ 5 pp not excluded |
| Positive, below threshold | Effect significantly > 0 and significantly < 5 pp |
| Falsified | Effect not significantly > 0 and significantly < 5 pp |
| Inconclusive | Otherwise |

H1、H1b、H3 的"支持"判定采用 Holm 校正（总 α = .05）。事先模拟表明，真实效应为 5 个百分点时 H1 判为支持的概率约为 0.81，真实效应为 0 时判为证伪的概率约为 0.93。

Table: H1 and H1b results (pp).

| Test | Estimate |
|---|---|
| H1: change in P3 − P2 | −0.8 (SE 1.1), falsified |
| H1b: change in P3 − P2m | −0.4 (SE 1.1), falsified |
| Predicted P3 − P2 at the 85th percentile of X | +1.2 [−0.4, +2.7] |

- 稳健性：改用 gte-large 计算 X、仅非表格题、证据页 ≤ 5 的题、不加权、第 1 与第 2 次生成、等查询预算等十项分析中，H1 与 H1b 的效应均在 −1.7 到 +1.6 个百分点之间。
- 分数据集：MMLongBench-Doc 上 H1 为 −4.9（136 题，区间较宽），LongDocURL 上为 −0.3。H1b 的"数据集 × X"交互项 *p* = .44。
- 仅含至少 2 个小问题的题（454 题）：P3 − P2 随 X 的变化为 −0.9 [−4.4, +2.4]，P3 − P2m 为 +0.7。此处使用不含协变量的加权线性回归，区间为文档聚类 bootstrap 95% 区间，与 S3 口径相同。

### S2 排名融合（RRF）版本

本文改用取最大值合并的原因见 §2.5.5。RRF 改变了 RQ1 的结论（§3.7）。

Table: Paired hit-rate differences by page budget K and fusion method (pp; bold: interval excludes 0).

| K | Fusion | P3 − P2 | P3 − P2m |
|---|---|---|---|
| 3 | max | +1.2 [−0.1, +2.5] | +0.6 [−0.7, +1.9] |
| 5 | max | **+1.6** [+0.3, +2.9] | +1.1 [−0.1, +2.4] |
| 10 | max | **+2.6** [+1.4, +4.0] | **+1.9** [+0.7, +3.0] |
| 3 | RRF | −0.4 [−2.0, +1.2] | **−1.8** [−3.2, −0.3] |
| 5 | RRF | −1.1 [−2.6, +0.2] | **−2.6** [−3.8, −1.3] |
| 10 | RRF | +1.2 [−0.3, +2.7] | −1.0 [−2.4, +0.3] |

**仅用小问题、不含原问题（P3s）。** 前 5 页命中率为 55.6%（P3 为 55.8%）。去掉原问题后，漏检页的找回率更高（13.3%），但原问题已取回的证据页也移出更多，净效果与 P3 相近。

### S3 敏感性分析（仅作描述）

以下分析不改变正文的判定，仅检验正文结论是否依赖于某一种算法。命中、贴近度与回退题均已与主实验逐条核对，未发现不一致；检索器原始分数与第 5 名页分数未单独复核。

Table: M1 under alternative closeness measures: P3 − P2m recovery difference on P2-missed evidence pages where sub-questions and paraphrases are equally close (pp).

| Closeness measure | Estimate |
|---|---|
| Main definition (e5, mean-centred, gap ≤ 0.2) | +3.1 [+1.3, +5.1], 701 pages |
| Main definition, weighted 1/n_ev | +4.0 [+1.7, +6.4] |
| Wider or narrower band (gap ≤ 0.05 to 0.5) | +2.9 to +3.9 |
| Divided by SD | +3.1 to +3.7 |
| Within-document percentile (gap ≤ 1%, 2%, 5%) | +1.6 [−1.7, +5.0], 313 pages; +1.2 [−1.5, +3.8], 480; +2.5 [+0.1, +4.9], 767 |
| Percentile, original question included | +2.3, +2.3 |
| Regression intercept (all missed pages) | +3.1 [+1.3, +4.8] |
| BGE-M3 within-document percentile (gap ≤ 1%, 2%) | +0.4 [+0.0, +1.1], 487 pages; +1.5 [+0.5, +2.7], 617 |

按相同的分位门槛比较时，e5 与 BGE-M3 口径的剩余差异相近（≤ 1%：+1.6 vs +0.4；≤ 2%：+1.2 vs +1.5）；BGE-M3 口径匹配页的找回率较低（P3 3.7%–4.5%，P2m 3.1%–3.3%）。

**检索器分数分解（P2 漏检的 1,296 个证据页）。** 目标页的平均分数从 P2 的 0.513 升至 P2m 的 0.523 与 P3 的 0.529；第 5 名页的分数从 0.561 升至 0.568 与 0.573。分解使目标页分数提高 0.017，大于第 5 名页分数的提高（0.013）；改写的两项提高都更小（0.010 与 0.007）。只被 P3 找回的 71 页中有 90%、只被 P2m 找回的 28 页中有 89%，用另一种方法的第 5 名页分数作比较时仍能进入前 5。

**多重比较。** 对机制指标 M1–M4 作 Holm 校正后，M1、M2 与 M4a（Holm *p* = .004）显著，M3 不显著。

### S4 各类题目示例

正式评测的 927 道题分属五类：MMLongBench-Doc 的跨页问答（136 道），以及 LongDocURL 的自由问答（free，478 道）、按主题找章节标题（topic2title，118 道）、按摘要找章节标题（summary2title，91 道）和按摘要列出表名（summary2tab，104 道，即 §3.7 所述的列出表名题）。每类示例按固定随机种子抽取，而非按结果挑选；候选题限定为证据页 2–3 个、题目长度不超过该类中位数，且小问题与改写均生成成功。小问题与改写查询为第 0 次生成（温度 0）的原始输出；命中数指该流程检索到的前 5 页中所含的证据页数。题目与查询保留英文原文（生成脚本：`scripts/s4_examples.py`）。

#### S4.1 MMLongBench-Doc：跨页问答

- 题号：MM_109（从 51 道候选题中抽取）
- 题目：What is total liabilities for costco in FY 2021?
- 标准答案：41190
- 证据页：36, 38（全文 76 页）
- 小问题（k = 1）：(1) What is Costco's total liabilities for fiscal year 2021?
- 改写查询：(1) What were Costco's total liabilities in fiscal year 2021?
- 前 5 页命中的证据页数：P2 0，P2m 0，P3 0（共 2 页）

#### S4.2 LongDocURL：自由问答（free）

- 题号：free_gemini15_pro_4078345_56_85_6（从 214 道候选题中抽取）
- 题目：What is the moving average used in Cajner et al. (2020)'s ADP series?
- 标准答案：14-day
- 证据页：58, 59（全文 109 页）
- 小问题（k = 1）：(1) What moving average is used in Cajner et al. (2020)'s ADP series?
- 改写查询：(1) What moving average is employed in the ADP series of Cajner et al. (2020)?
- 前 5 页命中的证据页数：P2 2，P2m 2，P3 2（共 2 页）

#### S4.3 LongDocURL：按主题找章节标题（topic2title）

- 题号：topic2title_4051057_65_66_6（从 57 道候选题中抽取）
- 题目：Where can we find information on species traits and their role in habitat quality and adaptation? Select titles from the doc that best answer the question, do not alter or analyze the titles themselves.
- 标准答案：["3.1.1F Functional Traits", "3.1.1AAdaptive Tree Traits"]
- 证据页：65, 66（全文 122 页）
- 小问题（k = 1）：(1) Which title in the document covers information on species traits and their role in habitat quality and adaptation?
- 改写查询：(1) Where can information be found about species traits and their role in habitat quality and adaptation?
- 前 5 页命中的证据页数：P2 2，P2m 2，P3 2（共 2 页）

#### S4.4 LongDocURL：按摘要找章节标题（summary2title）

- 题号：summary2title_4066338_71_100_6（从 39 道候选题中抽取）
- 题目：Which section best matches the follwing description: <description>The text primarily discusses the LPQ (Local Phase Quantization) method for texture description, which is robust to image blurring and unaffected by uniform illumination changes. It describes the LPQ process, which involves a Discrete Fourier Transform (DFT) on an image, resulting in a transform matrix and coefficient vector. This vector is then processed, decorrelated, whitened, and quantized, resulting in a feature vector comprising 256 elements per patch. The method has been used successfully for facial recognition.</description> Select titles from the doc that best answer the question, do not alter or analyze the titles themselves.
- 标准答案：5.1.3 Local Phase Quantization
- 证据页：81, 82（全文 130 页）
- 小问题（k = 4）：(1) Which section describes the LPQ (Local Phase Quantization) method for texture description?；(2) Which section states that LPQ is robust to image blurring and unaffected by uniform illumination changes?；(3) Which section describes the LPQ process involving a Discrete Fourier Transform, coefficient vector processing, decorrelation, whitening, and quantization to a 256-element feature vector per patch?；(4) Which section mentions that LPQ has been used successfully for facial recognition?
- 改写查询：(1) Which section in the document best matches the following description: The text mainly discusses the LPQ (Local Phase Quantization) method for texture description, which is robust to image blurring and unaffected by uniform illumination changes; it describes the LPQ process, which applies a Discrete Fourier Transform (DFT) to an image, resulting in a transform matrix and coefficient vector, and then processes, decorrelates, whitens, and quantizes that vector to yield a feature vector comprising 256 elements per patch, and the method has been used successfully for facial recognition?；(2) Which section of the document corresponds most closely to this description: The text primarily covers the LPQ (Local Phase Quantization) method for texture description, which is robust to image blurring and unaffected by uniform illumination changes; it explains the LPQ process, which involves a Discrete Fourier Transform (DFT) on an image that produces a transform matrix and coefficient vector, after which the vector is processed, decorrelated, whitened, and quantized to produce a feature vector of 256 elements per patch, and this method has been used successfully for facial recognition?；(3) Which section in the document is the best match for the following description: The text chiefly addresses the LPQ (Local Phase Quantization) method for texture description, which is robust to image blurring and unaffected by uniform illumination changes; it describes the LPQ process, in which a Discrete Fourier Transform (DFT) is performed on an image to give a transform matrix and coefficient vector, and that vector is then processed, decorrelated, whitened, and quantized, resulting in a feature vector comprising 256 elements per patch, with the method having been used successfully for facial recognition?；(4) Which section of the document most closely matches this description: The text mainly concerns the LPQ (Local Phase Quantization) method for texture description, which is robust to image blurring and unaffected by uniform illumination changes; it describes the LPQ process, which involves performing a Discrete Fourier Transform (DFT) on an image to obtain a transform matrix and coefficient vector, then processing, decorrelating, whitening, and quantizing that vector to create a feature vector comprising 256 elements per patch, and the method has been used successfully for facial recognition?
- 前 5 页命中的证据页数：P2 2，P2m 2，P3 2（共 2 页）

#### S4.5 LongDocURL：按摘要列出表名（summary2tab）

- 题号：summary2tab_4088207_60_61_7（从 56 道候选题中抽取）
- 题目：Which tables provide details on the segment performance of the group? Select table names from the doc that best answer the question, do not alter or analyze the table names themselves.
- 标准答案：["SEGMENT INFORMATION FOR OPERATING SEGMENTS", "BUSINESS SEGMENT SALES BY THE GEOGRAPHICAL LOCATION OF CUSTOMERS"]
- 证据页：60, 61（全文 76 页）
- 小问题（k = 1）：(1) What are the names of the tables in the document that provide details on the segment performance of the group?
- 改写查询：(1) Which tables contain information on the group's segment performance?
- 前 5 页命中的证据页数：P2 0，P2m 0，P3 2（共 2 页）

## 更新记录

- v1（2026-12-02）：首版，引言 + 方法。
- v1.1（2026-12-02）：§2.5 扩写：文本解析、切块规则、查询方式与提示词、块到页规则、取最大值合并示例、检索流程汇总表。
- v1.2（2026-12-02）：补写 §3 结果（检索、假设、机制）。
- v2.0（2026-12-02）：标题与引言改为围绕"分解为何优于等量改写"；§2.7 与 §3 按 RQ1–RQ4 重排；新增文献 [9][10]。
- v2.1（2026-12-02）：按审阅意见修改：分散度结果作为 RQ4；§3.4 结论改为"对检索器更贴近"；§3.3 加逐页记账表；§3.6 补答案正确率；新增文献 [11][12]；新增 S2 RRF 表、P3s 与 S3 敏感性分析。
- v2.2（2026-12-02）：改为顶会体例：§3 改为论证链；表格改为英文并加表题；引言与方法经 Carbon 逐段修订（数字已核对）。
- v2.3（2026-12-02）：全文只报告 deepseek-v4.1-flash 这一组实验。
- v2.4（2026-12-02）：删去 §2.10 及相关引用；§2.5.5 改为说明未采用 RRF 的原因，RRF 结果仍见 S2。详细决策记录见 experiments/theory.md。
- v2.5（2026-12-02）：§3 经 Carbon 按顶会文风润色（数字逐项核对），并收窄若干措辞（"证实"→"支持"等）。
- v2.6（2026-12-02）：引言按“大背景 → 大背景 gap → 小背景 → 小背景 gap → 本文”重写，去掉小节标题，加结果概述；§3.6 加子集不可与排行榜直接比较的说明。
- v2.7（2026-12-02）：新增证据页上限实验（§2.9、§3.6 表与正文、摘要）：直接提供标注证据页时正确率 64.9%，比 P3 高 14.9 个百分点。
- v2.8（2026-12-02）：§3.2 补充探索性分析 E3、E4 的结果；引言补充本文数据上 P2 的证据页命中率（54.3%）；§3.7 新增表格处理的局限：检索后作答时表格题低 13.0 个百分点，提供标注证据页时低 4.4 个百分点，P3 相对 P2m 的命中优势集中在表格题上（描述性）。
- v2.9（2026-12-03）：新增补充材料 S4：五类题目各一例（固定随机种子抽取），含题目、标准答案、证据页、小问题、改写查询与前 5 页命中数；§2.2 加指引；更正组员姓名为 Xingxuan Shen。
- v3.0（2026-12-04）：按项目幻灯片修订：§3.4 结论改为"贴近只解释部分找回优势"（相同分位门槛下 e5 与 BGE-M3 结果相近，删去"换用检索器分数后差异基本消失"），图 3 改为同标准对比，摘要、引言与贡献 2 同步；§2.7 新增统计推断方法（文档聚类 bootstrap 与 wild cluster bootstrap）；§2.8 按实际做法重写阳性对照构造（删去未执行的人工抽查，改正合并规则描述）；新增 §3.8 局限与后续研究（分解不充分、剩余差异、Markdown 表格实验）；*p* 值改为 APA 7 格式。
