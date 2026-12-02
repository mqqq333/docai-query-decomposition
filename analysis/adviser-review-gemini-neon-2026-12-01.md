# Independent adviser review of K1 — Gemini 4 Neon (high), via agy, 2026-12-01

Reviewer received: candidates.md, literature-matrix.md, the three slice files, and a summary of the submitted proposal. Asked to try to kill K1. Reply verbatim below (Chinese).

1. **结论：放弃**（当前K1假设）。最强理由：核心机制在逻辑上倒置，且在MMLongBench-Doc纯文本跨页子集上严重缺乏检测2×2交互效应的统计检验力。

2. **最强反对意见（已核查3份slice文件）**：
- `[mechanism logic]` 机制倒置。核查 `lit-slice-decomposition.md`（`D7`）与 `lit-slice-chunking.md`（`C8`/`C15`）：`D7` 证明依赖型子问题丢失桥接实体（如"this author"），但给chunk加章节前缀只补全**块侧**上下文，无法在向量匹配时补回**查询侧**丢失的实体；且 `C15` 仅测私有Markdown库并有数据撤回、`C8` 依赖视觉版面检测与LoRA微调，均不支持PyMuPDF规则分块。
- `[feasibility-power]` 检验力不足。核查 `lit-slice-benchmarks.md`（`B1`）与 `DE.L5`：MMLongBench-Doc跨页题仅365条、含text源305条（多源重叠），再筛PyMuPDF有效标题文档后纯文本MUL恐不足百题；而全量1082题噪声下限已达≈3 pp（`L5`），交互效应将被噪声淹没。
- `[measurement validity]` 指标倒挂与低效应。核查 `CH.C3`/`CH.C13`：`C3` 显示元素分块页级准确率反低于固定分块（67.4 vs 73.1）而QA更高，缺段落金标时页召回易误判排序；`C13` 亦表明结构定位对纯文本题增益可忽略。
- `[novelty]` 证据不支持解释R1。核查 `DE.L2`/`DE.L4`：二者均为页级视觉检索，成败分歧源于是否保留原问题与验证器，而非文本分块；K1已固定锚定分解，未能回应R1。

3. **五步链连贯性与"A+B"陷阱**：不连贯。广义缺口（R1：长文档分解成败冲突）在已读文献中由查询锚定/重排/验证主导，窄缺口（分块×分解交互）既不隶属该主因，其交互预测也不填补R1。去除倒置的"约束补回"机制后，K1并未避开"A+B未组合"陷阱，仅剩常规工程因子消融。

4. **正向交互的最强竞争解释与分离对照**：多查询预算摊薄放大固定分块的边界截断与重排偏好。对照：四组统一加相同重排器；增设"固定分块+标题前缀（不改边界）"组，并按子问题是否实际丢失约束分层检验交互效应。

5. **与已提交提案的契合度**：丢弃项：页级引用支持度（citation support）、回答完整性（completeness）、Python简单数值校验、人工核验段落级证据。

6. **继续/放弃条件**：继续——有效标题覆盖的文本/表格MUL≥150题，且30题先导中结构块与固定块边界差异≥30%（机制改写为"块完整性对抗多查询预算截断"）。放弃——有效标题覆盖的文本MUL<100题，或结构分块相对"固定+标题前缀"召回差<3 pp。

## Main session's check of the review (Claude, 2026-12-01)
- Spot-checked D7, C8, C15 rows in the slice files: the reviewer's reading is accurate (D7 = bridge-entity loss fixed by query rewriting from earlier answers; C15 private data + retracted earlier figures; C8 layout detection + LoRA).
- Additional kill evidence found after the review: arXiv 2607.24781 (Chong, 2026, "Three Sides of Retrieval") already runs a factorial of document-side structure (ToC page retrieval) × query-side decomposition × answer-side verification on 8 enterprise documents and reports additive main effects, no significant interaction (§1, §7.1; Limitations §8: 40 queries, LLM-as-judge, designed queries).
- Decision: K1 killed. See candidates.md, K5.
