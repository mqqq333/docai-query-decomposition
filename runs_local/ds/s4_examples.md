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
