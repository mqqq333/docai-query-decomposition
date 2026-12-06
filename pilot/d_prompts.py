"""Frozen stage-D reader prompt and extraction message layouts, shared by d_reader.py (vLLM) and
scripts/d_reader_api.py (Magpie API).
Extraction layouts follow the official code: MMLongBench-Doc eval/extract_answer.py @ d73f0dc (user = prompt,
assistant = "\n\nQuestion:..\nAnalysis:..\n"); LongDocURL eval/extract_concise_answer_from_vllm.py @ df8f044 (one user
message = system prompt + prompt + question + analysis)."""

import re

PAGE_WORDS = 1500
READ = ("You are given pages from a PDF document and a question about the document.\n\n{pages}\n\n"
        "Question: {q}\n\nAnswer the question using only the information on these pages. If the pages do not "
        "contain the information needed, say that the question is not answerable from them. Give a short "
        "explanation and then the final answer.")
LDU_SYSTEM = "You are an expert in visual document question-answering, please answer our questions based on the given images.\n"


def cut_page(t):
    """First PAGE_WORDS words of a page. Flattened text (no newline: every page of the main runs) is cut exactly as
    before, " ".join(t.split()[:PAGE_WORDS]). Text with newlines (Markdown-table variant, md_pages.py) keeps its lines:
    a plain line is cut word by word; a table row ("|...") counts the words inside its cells (split on "|", "<br>" and
    whitespace; separator cells such as "---" are not words) and is kept whole or not at all, so no page goes over
    the budget and no row loses its delimiters."""
    if "\n" not in t:
        return " ".join(t.split()[:PAGE_WORDS])
    out, n = [], 0
    for line in t.split("\n"):
        if not line.strip():   # block boundary (e.g. between two tables): kept, costs no words
            if out and out[-1]:
                out.append("")
            continue
        if line.lstrip().startswith("|"):
            w = sum(1 for x in re.split(r"\||<br>|\s+", line) if x.strip("-: "))
            if n + w > PAGE_WORDS:
                break
            out.append(" ".join(line.split()))
            n += w
        else:
            keep = line.split()[:PAGE_WORDS - n]
            if keep:
                out.append(" ".join(keep))
            n += len(keep)
        if n >= PAGE_WORDS:
            break
    return "\n".join(out).strip("\n")


def reader_prompt(texts, row, question):
    """The pipeline's top-5 pages in retrieval order, each cut to PAGE_WORDS words."""
    cut = cut_page
    pages = "\n\n".join(f"--- Page {p} ---\n{cut(texts[row['doc_id'] + '|' + str(p)])}" for p in row["pages"])
    return READ.format(pages=pages, q=question)


def extraction_messages(dataset, question, answer, pm, pl):
    if dataset == "MMLongBench-Doc":
        return [{"role": "user", "content": pm},
                {"role": "assistant", "content": "\n\nQuestion:{}\nAnalysis:{}\n".format(question, answer)}]
    return [{"role": "user", "content": LDU_SYSTEM + pl + "\nQuestion: " + question + "\nAnalysis: " + answer}]
