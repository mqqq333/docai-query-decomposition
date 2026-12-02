# MMLongBench-Doc: GitHub vs HF

- GitHub 1082 items (1081 unique keys); HF 1091 items (1090 unique keys); HF columns: ['answer', 'answer_format', 'doc_id', 'doc_type', 'evidence_pages', 'evidence_sources', 'question']
- Only in GitHub: 17; only in HF: 26
- Changed `answer` on shared items: 10
- Changed `evidence_pages` on shared items: 8
- Changed `evidence_sources` on shared items: 10
- Changed `answer_format` on shared items: 10
- Changed `doc_type` on shared items: 0
- Confirmatory set: GitHub 160, HF 160, shared 158; only GitHub 2, only HF 2

## Examples
- only HF: 12-15-15-ISIS-and-terrorism-release-final.pdf | How many bar charts are in the report?Please write the answer in float format. | pages [3] | src ['Generalized-text (Layout)', 'Chart']
- only HF: 2021-Apple-Catalog.pdf | Are there 11 different iPad solutions shown in the document? | pages [] | src []
- only HF: 2023.acl-long.386.pdf | How many complete in-context examples are shown in the figure at the bottom of page 6985?  | pages [] | src []
- only HF: 2306.05425v1.pdf | How many line plots are shown in the slides? | pages [] | src []
- only HF: 2310.07609v1.pdf | How many prompts instruction examples are listed in the main body of the paper? Please wri | pages [3, 4] | src ['Generalized-text (Layout)', 'Pure-text (Plain-text)']
- only GitHub: 12-15-15-ISIS-and-terrorism-release-final.pdf | How many bar charts are in the report?Please write the answer in integer format.
- only GitHub: 2023.acl-long.386.pdf | How many complete in-context examples are shown in the figure at the bottom of page 6985? 
- only GitHub: 2310.07609v1.pdf | How many prompts instruction examples are listed in the main body of the paper? Please wri
- only GitHub: 2401.18059v1.pdf | In Figure 1's demonstration, what are the color of the nodes that appear in all three clus
- only GitHub: 3276a5b991c49cf5f9a4af0f7d6fce67.pdf | How many signatures are appeared on the page 15 and page 16? Write the answer in the integ
- `evidence_pages` changed: 2305.13186v3.pdf | How many green and grey triangles in the first figure of the paper? Pl | GH '[2]' -> HF '[]'
- `evidence_pages` changed: obs-productdesc-en.pdf | How many "subjects" with black color does the figure in Page 2 contain | GH '[6]' -> HF '[]'
- `evidence_pages` changed: digitalmeasurementframework22feb2011v6novideo-110221233835-phpapp01_95.pdf | How many shapes and colors of the shapes in the Slide 9? Please write  | GH '[9]' -> HF '[5]'
- `evidence_sources` changed: 2305.13186v3.pdf | How many green and grey triangles in the first figure of the paper? Pl | GH "['Figure', 'Pure-text (Plain-text)']" -> HF '[]'
- `evidence_sources` changed: chapter8-geneticscompatibilitymode-141214140247-conversion-gate02_95.pdf | How many cats appear in the slide? | GH "['Figure']" -> HF '[]'
- `evidence_sources` changed: obs-productdesc-en.pdf | How many "subjects" with black color does the figure in Page 2 contain | GH "['Figure', 'Pure-text (Plain-text)']" -> HF '[]'
- `answer` changed: 2305.13186v3.pdf | How many green and grey triangles in the first figure of the paper? Pl | GH "['0', '0']" -> HF 'Not answerable'
- `answer` changed: chapter8-geneticscompatibilitymode-141214140247-conversion-gate02_95.pdf | How many cats appear in the slide? | GH '0' -> HF 'Not answerable'
- `answer` changed: obs-productdesc-en.pdf | How many "subjects" with black color does the figure in Page 2 contain | GH '0' -> HF 'Not answerable'
- confirmatory differs: 2310.07609v1.pdf | How many prompts instruction examples are listed in the main body of the paper?  | in HF
- confirmatory differs: 2310.07609v1.pdf | How many prompts instruction examples are listed in the main body of the paper?  | in GH
- confirmatory differs: tacl_a_00660.pdf | For the papers that adopted the Model Debate strategy in Table 2, how many of th | in HF
- confirmatory differs: tacl_a_00660.pdf | For the papers that adopted the Model Debate strategy in Table 2, how many of th | in GH

## Conclusion (2026-12-01, Claude)
- The 2 "confirmatory differs" pairs are the same questions: only the answer-format instruction changed
  ("integer format" -> "float format"); evidence pages, sources and answers are identical.
- So for the confirmatory outcome (evidence-page hit) the two versions are equivalent: 160 questions,
  identical evidence. Only the query text of 2 questions differs by the format phrase.
- Proposal for v1: use the HF version (newer, corrected), record its revision hash, and keep this diff
  as the record. Needs the group's OK; the pilot so far used the GitHub file.
- HF revision checked: 2ff6aa9237fc777b6627dc57a486e9225ac5fb86 (lastModified 2025-11-06).
