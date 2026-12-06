# 待完成的 DeepSeek 运行

实验调用只走 Open Design（不用 WorkBuddy）。额度用完时，在这里登记，等额度恢复后续跑。

## 1. Markdown 表格作答重跑（探索性，计划 A）

- 状态：**暂停**（2026-12-03 07:35，Open Design 返回 HTTP 402，额度用完；读者连续失败 8 次后自动停止）
- 进度：1,054 / 1,310 行已完成，剩 256 行。已完成的行全部由 Open Design 返回（已核对 `~/.config/magpie/usage.jsonl`）。
- 输入：`runs_local/md/md_run_pages.json`（v8 Markdown：合并格不填充；外部表头仅在其文字未出现在正文时使用；代码审查第 8 轮通过）
- 断点：`runs_local/md/d_answers_md.jsonl`（695 行沿用自 v6 运行，输入逐字节相同；来源记录在 `runs_local/md/reused_from.json`）
- 续跑命令（会自动跳过已完成的行）：

  ```bash
  PYTHONIOENCODING=utf-8 python scripts/d_reader_api.py runs_local/md/md_run_pages.json runs_local/conf/conf_items.json runs_local/md/d_answers_md.jsonl auto/deepseek-v4.1-flash 4 >> runs_local/md/reader_md.log 2>&1
  ```

- 续跑前后：在 `usage.jsonl` 中确认新请求的 provider 为 `open-design`。
- 跑完后：
  1. `python scripts/md_run.py merge runs_local/md/d_answers_md.jsonl runs_local/md/d_answers_md.json`
  2. 传到集群，用 `pilot/d_score.py` 评分（官方评分脚本只在集群上运行）
  3. `python scripts/md_run.py analyse runs_local/conf/conf_items.json runs_local/md/md_run_pages.json <评分结果> runs_local/ds/d_scored_ds.json runs_local/oracle/d_scored_oracle.json`
  4. 结果和局限写进论文 §3.7
