"""Frozen stage-D reader prompt and extraction message layouts, shared by d_reader.py (vLLM) and
scripts/d_reader_api.py (Magpie API).
Extraction layouts follow the official code: MMLongBench-Doc eval/extract_answer.py @ d73f0dc (user = prompt,
assistant = "\n\nQuestion:..\nAnalysis:..\n"); LongDocURL eval/extract_concise_answer_from_vllm.py @ df8f044 (one user
message = system prompt + prompt + question + analysis)."""

PAGE_WORDS = 1500
READ = ("You are given pages from a PDF document and a question about the document.\n\n{pages}\n\n"
        "Question: {q}\n\nAnswer the question using only the information on these pages. If the pages do not "
        "contain the information needed, say that the question is not answerable from them. Give a short "
        "explanation and then the final answer.")
LDU_SYSTEM = "You are an expert in visual document question-answering, please answer our questions based on the given images.\n"


def reader_prompt(texts, row, question):
    """The pipeline's top-5 pages in retrieval order, each cut to PAGE_WORDS words."""
    cut = lambda t: " ".join(t.split()[:PAGE_WORDS])
    pages = "\n\n".join(f"--- Page {p} ---\n{cut(texts[row['doc_id'] + '|' + str(p)])}" for p in row["pages"])
    return READ.format(pages=pages, q=question)


def extraction_messages(dataset, question, answer, pm, pl):
    if dataset == "MMLongBench-Doc":
        return [{"role": "user", "content": pm},
                {"role": "assistant", "content": "\n\nQuestion:{}\nAnalysis:{}\n".format(question, answer)}]
    return [{"role": "user", "content": LDU_SYSTEM + pl + "\nQuestion: " + question + "\nAnalysis: " + answer}]
