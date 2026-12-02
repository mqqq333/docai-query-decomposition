# LongDocURL as a second dataset: feasibility check (2026-12-01)

**Verdict: feasible, and it gives far more than we need.** Under our confirmatory filter (answerable, >=2 distinct evidence pages, text-like evidence only), it has **967 questions, 295 docs and 2,625 (question, page) units**. Main risks: (a) the PyMuPDF text loses table structure (the paper's own finding), (b) questions were written from a ~30-page window, not the whole document, and (c) the PDFs have no clear license.

## 1. Where it lives, license, size
- Paper: arXiv **2412.18424** (v3, 15 Jul 2025), ACL 2025 main, pp. 1135-1159. The arXiv page licenses the *paper* as CC BY-NC-SA 4.0.
- Code: github.com/dengc2023/LongDocURL. The GitHub API reports `"license": null`, so the code has **no license**.
- Data: HF `dengchao/LongDocURL` (not gated, sha 5c96dbe, last modified 2025-09-03). The repo is tagged **apache-2.0** in the card YAML (`license: apache-2.0`).
- PDFs: `pdf_files.tar.gz` is a single **2,628,973,496 B (~2.63 GB)** LFS file (HF tree API). There are also PNG tarballs of 2.99 GB + 2.11 GB, which we don't need.
- Corpus: **396 docs, 2,325 QA**. Pages per doc: min 51 / median 78 / mean 85.6 / max 149; 33,913 pages in total (computed from `total_pages`; matches the paper's §3.2.1 and Table 2).
- PDF provenance: Common Crawl, specifically digitalcorpora `CC-MAIN-2021-31-PDF-UNTRUNCATED` (paper §3.2.1, footnote 1). `doc_no` values are that corpus's 7-digit file names (range 4000045-4199218). So each PDF can also be re-fetched from digitalcorpora zips `4000.zip`-`4199.zip`, though each zip is 1-2.8 GB.
- **PDF copyright: UNVERIFIED / unclear.** These are third-party web PDFs, and digitalcorpora only points to Common Crawl's terms of use. Apache-2.0 on the HF repo probably does not re-license the PDFs. Treat it as fine for research use only, and don't redistribute the PDFs.

## 2. Downloaded metadata
In `data/longdocurl_meta/`: `LongDocURL_public.jsonl` (8,144,843 B), `LongDocURL_public_with_subtask_category.jsonl` (8,246,612 B; the same 2,325 question_ids plus `subTask`), and `README_hf.md`. No PDFs were downloaded. Stats script (outside the data folder): scratchpad `ldu_stats.py`, run with `python -I`.

## 3. Schema and counts (all computed from `LongDocURL_public.jsonl`)
- Fields: question_id, doc_no, total_pages, start_end_idx, question_type, question, answer, detailed_evidences, evidence_pages, evidence_sources, answer_format, task_tag, images, pdf_path (+ subTask in the second file).
- **Page indexing:** `evidence_pages` are **1-based physical page indices** in the raw PDF. The HF README says "indexes of the pages in the json file are sorted starting from 1, except for the 'images' list which starts from 0", and paper App. D.2 says "All page ids ... are based on the order in the raw document".
  - Data checks: min evidence page = 1, zero pages equal 0, zero pages exceed `total_pages`.
  - Cross-check: the "page N" mentions in `detailed_evidences` are a subset of `evidence_pages` for 1,420 rows, 15 rows mismatch, and 890 have no mention.
  - *UNVERIFIED without PDFs:* that these indices never follow printed page labels. Spot-check about 10 docs after download.
- **Evidence labels** (counts are label occurrences): Text 994, Table 871, Layout 779, Figure 556, Others 8. Paper Table 2 swaps the Table and Figure counts (556 vs 871); Table 7 and the jsonl agree with each other. In the paper, Figure means "chart & image" and Layout means layout elements such as titles and headers.
- **Mapping to our labels:** Text -> Pure-text; Layout -> Layout/Generalized-text; Table -> Table; **Figure and Others are excluded**.
- **Answerability:** `answer_format` = None for 11 rows (answers include "Not answerable" ×8 and "Fail to answer" ×1); the paper's Table 2 claims only 2 unanswerable. I treat `answer_format != None` as answerable, which gives 2,314 answerable. 2 rows have empty `evidence_pages`.
- Distinct evidence pages per question, all 2,325 rows: 0:2, 1:1096, 2:911, 3:183, 4:68, 5:21, 6:9, 7:9, 8:9, 9:2, 12:1, 13:1, 16:4, 17:3, 26:2, 27:1, 28:1, 30:2.
- Answerable with >=2 pages: **1,219 questions / 320 docs**.
- **...and text-like only (confirmatory analogue): 967 questions / 295 docs / 2,625 (q, page) units.**
  - #pages: 2:712, 3:150, 4:54, 5:13, 6:7, 7:8, 8:7, 9:1, 12:1, 13:1, 16:4, 17:3, 26:2, 27:1, 28:1, 30:2.
  - Label combinations: Text 285, Layout+Text 209, Layout 192, Layout+Table 135, Table 108, Table+Text 36, Layout+Table+Text 2.
  - task_tag: Understanding 454, Locating 370, Reasoning 143. Questions per doc: median 2, max 18.
- Stricter variants:
  - Without Locating questions (topic2title / summary2title / summary2tab, which have title- or table-locating answers): **597 q / 243 docs / 1,704 units**.
  - Text and Layout only (no Table): 686 q / 250 docs.
  - Either variant still clears the 60 docs / 130 q target several times over. Consider capping the 16-30-page questions, which would dominate the unit count.

## 4. Overlap with MMLongBench-Doc
- **By file name: 0.** None of the 135 `doc_id`s in `mmlongbench_meta/samples.json` matches `<doc_no>.pdf`. This check is weak, because the two naming schemes are disjoint (7-digit CC numbers vs descriptive names and arXiv ids).
- **By title: UNVERIFIED.** Checking needs the PDFs or digitalcorpora's provenance CSV of source URLs.
- Overlap is a priori unlikely: LongDocURL comes from a 2021 Common Crawl snapshot filtered to 50-150 pages, while MMLongBench-Doc is hand-collected (arXiv, manuals, reports, etc.). Paper App. C compares the two datasets' attributes only; it says nothing about overlap.

## 5. Known issues from the paper
- **Text-only baselines exist.** The main tables (Table 3 and Table 7) include "OCR (PyMuPDF) + LLMs". Top text-only totals: O1-preview 35.8 and GPT-4o 34.7, against GPT-4o image-input 64.5. The paper puts the gap at about 30 points and blames information lost in PyMuPDF plain text (§4.3).
- **Table 4 ablation (20% subset)**, GPT-4o: image cut-off 64.4 / merge 44.9 / **text-pymupdf 36.5** / text-docmind 66.2. For O1-preview: pymupdf 38.0 vs docmind 63.4. Docmind (markdown tables) beats PyMuPDF by >=25 points on proprietary models and about 15 on open-source models (§4.4): "table structure information significantly degrades when parsed by PyMuPDF".
  - These are QA accuracy numbers, not retrieval hit@k. The effect on page retrieval should be smaller, but **Table-labelled questions (281 of the 967) are the at-risk subgroup**. Report Text/Layout-only as a sensitivity analysis.
- **Text-layer coverage** (scanned PDFs without a text layer) is **not reported** in the paper (UNVERIFIED). Check PyMuPDF character counts per evidence page after download.
- **QA generation** was GPT-4o-based, from Docmind text-type-bbox triples, with automated plus human verification (§3.2-3.3). Evidence labels therefore come from Docmind element types, not from human tagging like MMLongBench's.
- **Window artefact:** questions were generated from the page window `start_end_idx` (30 pages for 1,355 rows), and LVLMs were fed 30 pages around the evidence. Over the full document, a question may also be answerable from pages outside the window, so the gold page set may be incomplete when retrieval runs over the whole doc. 4 rows already have evidence outside their window.

## Next steps (not done here)
Fetch `pdf_files.tar.gz` (2.6 GB) on a remote or USB workspace (`F:\workspace\datasets`), extract only the 295 (or 243) docs we need, then check text-layer coverage and spot-check page indices on about 10 docs.
