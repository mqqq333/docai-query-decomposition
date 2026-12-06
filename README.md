# 长文档检索中的问题分解：等量改写对照研究

Document AI 课程小组项目（Qi Ma、Zhenbang Lyu、Xingxuan Shen）。

在 MMLongBench-Doc 与 LongDocURL 的 927 道跨页题上，比较问题分解（P3）与逐题等量的查询改写（P2m）对证据页检索与答案正确率的影响。论文草稿：`docs/report/report_zh.md`（PDF：`docs/paper/paper_zh.pdf`）。

## 目录

| 路径 | 内容 |
|---|---|
| `docs/report/` | 论文中文草稿（Markdown 源文件、图、PDF） |
| `docs/paper/` | LaTeX 版本（`md2tex.py` 由草稿生成） |
| `docs/intro_slides/` | 组内介绍幻灯片 |
| `experiments/` | 研究设计、假设与决策记录（`theory.md`、`plan.md`） |
| `analysis/` | 文献调研、结果汇总、审稿意见 |
| `pilot/` | 数据筛选、切块、检索、作答、评分脚本（集群上运行） |
| `scripts/` | 统计分析脚本 |
| `runs_local/` | 实验结果（检索命中、查询、作答与评分） |
| `data/` | 两个基准的题目元数据 |

## 流程

1. 题目筛选：`pilot/conf_items.py`
2. 查询生成（改写 / 小问题）：`pilot/llm_queries.py`
3. 检索（P1、P2、P2m、P3、B25）：`pilot/conf_retrieval.py`
4. 取页文本：`pilot/d_pages.py`（证据页上限：`pilot/oracle_pages.py`）
5. 作答：`pilot/d_reader.py`、`scripts/d_reader_api.py`；评分：`pilot/d_score.py`（官方评分脚本含 `eval()`，只在集群上运行）
6. 分析：`scripts/conf_analysis.py`、`scripts/e_analysis.py`、`scripts/e_oracle.py`

重建论文 PDF：

```bash
python docs/build_pdf.py docs/report/report_zh.md
cd docs/paper && PYTHONIOENCODING=utf-8 python md2tex.py
```

## 未包含的文件

- PDF 原文与从 PDF 提取的整页文本（`d_pages*.json`、`oracle_pages.json`）：原文档版权不明确，不在仓库中分发，可用上面第 4 步的脚本重新生成。
- 官方基准代码（`ref_code/`）与参考论文（`ref_paper/`）：请从原始来源获取。

## 数据来源

- MMLongBench-Doc：Ma et al., NeurIPS 2024 Datasets & Benchmarks（arXiv:2407.01523）
- LongDocURL：Deng et al., ACL 2025（arXiv:2412.18424；HF `dengchao/LongDocURL`）

题目元数据的使用遵循各基准自身的许可证。

## 协作

- 开始工作前先 `git pull`，换机器前先 `git push`。
- 一项改动开一个分支，通过 Pull Request 合并到 `main`。
- 不要提交 API 密钥、令牌或 `.env` 文件。
