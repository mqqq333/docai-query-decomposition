# Table questions and the P3 vs P2m hit difference (exploratory, not pre-specified)

| comparison | subset | n | diff (pp) [95% CI] |
|---|---|---|---|
| P3 - P2m | table | 314 | +3.7 [+1.1, +6.4] |
| P3 - P2m | non-table | 613 | -0.2 [-1.4, +1.1] |
| P3 - P2 | table | 314 | +2.6 [-0.1, +5.3] |
| P3 - P2 | non-table | 613 | +1.1 [-0.2, +2.4] |
| P2m - P2 | table | 314 | -1.1 [-3.0, +0.9] |
| P2m - P2 | non-table | 613 | +1.2 [+0.2, +2.3] |

Interaction (page-level weighted LPM; d on has_table | log n_ev, log doc pages, dataset, X_e5; wild cluster bootstrap):

| d | effect of has_table (pp) | CR1 SE (pp) | two-sided p | n_q | docs |
|---|---|---|---|---|---|
| P3 - P2m | +3.4 | 1.5 | 0.0214 | 927 | 308 |
| P3 - P2 | +1.1 | 1.5 | 0.4930 | 927 | 308 |
| P2m - P2 | -2.3 | 1.1 | 0.0384 | 927 | 308 |

Table questions with an evidence page found by P3 but missed by P2m: 41 (of 314). First 15 in seeded random order:

### free_gpt4o_4152712_28_57_1 (LongDocURL; evidence pages [28, 31, 32, 33, 34, 35, 36, 37]; P3-only: [35])

- Q: How many Jamaican vegetable dishes were prepared in total during the events? 
- sub: Which events are described in the document?
- sub: For each event described, how many Jamaican vegetable dishes were prepared?
- para: What was the total number of Jamaican vegetable dishes prepared during the events?
- para: During the events, how many Jamaican vegetable dishes were prepared in all?

### free_gpt4o_4066167_21_50_2-2 (LongDocURL; evidence pages [23, 24, 26]; P3-only: [24])

- Q: What is the range of Operating voltage in Table 14 and Table 13?
- sub: What is the range of Operating voltage listed in Table 14?
- sub: What is the range of Operating voltage listed in Table 13?
- para: In Table 14 and Table 13, what range is given for Operating voltage?
- para: For Table 14 and Table 13, what is the range of the Operating voltage?

### summary2tab_4137832_61_67_3 (LongDocURL; evidence pages [61, 67]; P3-only: [61])

- Q: Which tables highlight the increase in renewable energy capacity over the years?
Select table names from the doc that best answer the question, do not alter or analyze the table names themselves.
- sub: Which tables in the document include renewable energy capacity data?
- sub: Which tables in the document present renewable energy capacity data over multiple years or show year-over-year changes?
- para: Which table names from the document best answer the question of which tables show the increase in renewable energy capacity over the years, without altering or analyzing the table names themselves?
- para: From the document, which table names should be selected as the best answer to identify the tables that highlight growth in renewable energy capacity across the years, without changing or analyzing the table names themselves?

### summary2tab_4176142_48_50_3 (LongDocURL; evidence pages [48, 50]; P3-only: [48])

- Q: Which tables discuss the factors influencing career decisions and the challenges faced by Jewish educators?
Select table names from the doc that best answer the question, do not alter or analyze the table names themselves.
- sub: Which tables in the document discuss factors influencing career decisions?
- sub: Which tables in the document discuss the challenges faced by Jewish educators?
- para: Which tables in the document address the factors that influence career decisions and the challenges Jewish educators face?
- para: Which tables cover the factors affecting career decisions and the challenges encountered by Jewish educators?

### free_gpt4o_4124243_28_41_2 (LongDocURL; evidence pages [35, 39, 41]; P3-only: [35])

- Q: Count the total number of items listed under 'FUEL SYSTEM' and 'GEAR BOX' categories.
- sub: How many items are listed under the 'FUEL SYSTEM' category?
- sub: How many items are listed under the 'GEAR BOX' category?
- para: What is the combined number of items listed in the 'FUEL SYSTEM' and 'GEAR BOX' categories?
- para: How many items in total are listed under the 'FUEL SYSTEM' and 'GEAR BOX' categories?

### MM_115 (MMLongBench-Doc; evidence pages [40, 43]; P3-only: [40])

- Q: what is sales to stockholder equity ratio  of Neflix in FY 2015? Round your answer to three decimal places.
- sub: What was Netflix's sales (revenue) for FY 2015?
- sub: What was Netflix's stockholders' equity at the end of FY 2015?
- para: What is Netflix's sales-to-stockholder-equity ratio for FY 2015, rounded to three decimal places?
- para: For fiscal year 2015, what was Netflix's ratio of sales to stockholders' equity, rounded to three decimal places?

### free_gemini15_pro_4097933_12_41_1 (LongDocURL; evidence pages [28, 29]; P3-only: [29])

- Q: What is the total expenditure for the Tree Growth Regulator project across all three licence areas (EPN, LPN, SPN) in the current financial year?
- sub: What is the expenditure for the Tree Growth Regulator project in the EPN licence area in the current financial year?
- sub: What is the expenditure for the Tree Growth Regulator project in the LPN licence area in the current financial year?
- sub: What is the expenditure for the Tree Growth Regulator project in the SPN licence area in the current financial year?
- para: What is the total expenditure in the current financial year on the Tree Growth Regulator project across all three licence areas, EPN, LPN, and SPN?
- para: Across all three licence areas EPN, LPN, and SPN, what is the total amount spent in the current financial year on the Tree Growth Regulator project?
- para: For the Tree Growth Regulator project, what is the combined expenditure in the current financial year across all three licence areas—EPN, LPN, and SPN?

### summary2tab_4137832_61_67_5 (LongDocURL; evidence pages [61, 67]; P3-only: [61])

- Q: Which tables show the global efforts to transition to cleaner energy sources?
Select table names from the doc that best answer the question, do not alter or analyze the table names themselves.
- sub: Which tables in the document show the global efforts to transition to cleaner energy sources?
- para: Which tables in the document present the worldwide efforts aimed at shifting to cleaner energy sources?

### summary2tab_4022454_52_56_3 (LongDocURL; evidence pages [52, 56]; P3-only: [52])

- Q: Which tables discuss the health-related economic impacts of air pollution?
Select table names from the doc that best answer the question, do not alter or analyze the table names themselves.
- sub: What are the names of the tables in the document that discuss the health-related economic impacts of air pollution?
- para: Which table names from the document most appropriately answer which tables cover the economic impacts on health associated with air pollution, without modifying or analyzing the table names themselves?

### MM_116 (MMLongBench-Doc; evidence pages [59, 61]; P3-only: [59])

- Q: what is the FY2021 inventory turnover ratio for Nike?Round your answer to two decimal places.
- sub: What is Nike's FY2021 cost of goods sold?
- sub: What is Nike's inventory at the end of FY2021?
- sub: What is Nike's inventory at the end of FY2020?
- para: What is Nike's inventory turnover ratio for FY2021, rounded to two decimal places?
- para: For FY2021, what is Nike's inventory turnover ratio when rounded to two decimal places?
- para: What was Nike's FY2021 inventory turnover ratio, rounded to two decimal places?

### summary2tab_4051057_30_47_1 (LongDocURL; evidence pages [30, 47]; P3-only: [47])

- Q: Which tables provide insights into the relationship between disturbance levels and peat depth in tree plots?
Select table names from the doc that best answer the question, do not alter or analyze the table names themselves.
- sub: Which tables in the document report peat depth in tree plots?
- sub: Which tables in the document report disturbance levels in tree plots?
- para: Which tables offer insights into how disturbance levels relate to peat depth in tree plots?
- para: What tables provide information about the relationship between disturbance levels and peat depth within tree plots?

### summary2tab_4115594_6_29_1 (LongDocURL; evidence pages [6, 7, 28, 29]; P3-only: [29])

- Q: Which tables provide detailed information on the duration and requirements of various apprenticeship programs in the culinary and hospitality sectors?
Select table names from the doc that best answer the question, do not alter or analyze the table names themselves.
- sub: Which tables in the document provide detailed information on the duration of various apprenticeship programs in the culinary and hospitality sectors?
- sub: Which tables in the document provide detailed information on the requirements of various apprenticeship programs in the culinary and hospitality sectors?
- para: Which tables contain detailed information about the length and prerequisites of different apprenticeship programs in the culinary and hospitality industries?
- para: What tables offer detailed information regarding the duration and requirements of various apprenticeship programs within the culinary and hospitality sectors?

### summary2tab_4088207_60_61_7 (LongDocURL; evidence pages [60, 61]; P3-only: [60, 61])

- Q: Which tables provide details on the segment performance of the group?
Select table names from the doc that best answer the question, do not alter or analyze the table names themselves.
- sub: What are the names of the tables in the document that provide details on the segment performance of the group?
- para: Which tables contain information on the group's segment performance?

### MM_117 (MMLongBench-Doc; evidence pages [59, 61]; P3-only: [59])

- Q: What is receive turnover in FY2021 for Nike? Round your answer to two decimal places.
- sub: What were Nike's total revenues for FY2021?
- sub: What was Nike's accounts receivable, net, at the end of FY2021?
- sub: What was Nike's accounts receivable, net, at the end of FY2020?
- para: What is Nike's receive turnover for FY2021, rounded to two decimal places?
- para: For FY2021, what is Nike's receive turnover if rounded to two decimal places?
- para: What is the receive turnover for Nike in FY2021 when rounded to two decimal places?

### MM_107 (MMLongBench-Doc; evidence pages [36, 38, 40, 53]; P3-only: [53])

- Q: what is total debt to EBITDA ratio of COSTCO in FY2021?round your answer to three decimal places.
- sub: What is Costco's short-term borrowings at the end of FY2021?
- sub: What is Costco's current portion of long-term debt at the end of FY2021?
- sub: What is Costco's long-term debt excluding current portion at the end of FY2021?
- sub: What is Costco's operating income for FY2021?
- sub: What is Costco's depreciation and amortization for FY2021?
- para: What was COSTCO's total debt to EBITDA ratio in FY2021, rounded to three decimal places?
- para: For COSTCO, what is the total debt-to-EBITDA ratio in FY2021 when rounded to three decimal places?
- para: In FY2021, what was COSTCO's total debt-to-EBITDA ratio, rounded to three decimal places?
- para: What is COSTCO's FY2021 total debt to EBITDA ratio expressed to three decimal places?
- para: Rounded to three decimal places, what was COSTCO's total debt-to-EBITDA ratio in fiscal year 2021?

