各位好，项目进展和需要大家确认的三件事：

1. **研究重点**：三条 pipeline（定长切块 / 结构化切块 / 问题分解）都保留，但确认性检验只针对**问题分解**：分解带来的证据页召回增益，是否随"证据页之间的内容距离"增大。结构化切块作探索性分析。报告标题是否调整，请大家定。
2. **加入 LongDocURL**（第二数据集）：只用 MMLongBench-Doc 时功效太低（0.39）。加入后共 927 题，δ = 5 pp 时功效 0.81。注意：LongDocURL 的 PDF 来自 Common Crawl，版权不清，只作研究使用、不再分发。
3. **数据版本**：MMLongBench-Doc 采用 HF revision `2ff6aa92`（已核对与 GitHub 的确认性证据一致）。

其他：模型用 Qwen3.5-9B（Colab），检索在集群上跑；pilot 只用了练习文档。计划和预注册稿在 `experiments/plan.md`、`experiments/theory.md`。

请在冻结前回复：同意 / 有意见。
