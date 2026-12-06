"""Convert docs/report/report_zh.md into an ACL-style two-column LaTeX paper (Chinese, XeLaTeX + xeCJK) and build it.
Usage: python docs/paper/md2tex.py [REPORT_MD] [OUT_DIR]   (defaults: docs/report/report_zh.md, docs/paper)
Writes OUT_DIR/paper_zh.tex and, if xelatex is on PATH, OUT_DIR/paper_zh.pdf. ACL style files: OUT_DIR/acl_dl/."""
import os
import re
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
FIG_AT = {"3.2": ("fig2", "figure*"), "3.4": ("fig3", "figure"), "3.5": ("fig4", "figure")}
FIGDIR = os.path.normpath(os.path.join(HERE, "..", "report", "figs")).replace(os.sep, "/")
FIG_CAP = {
    "fig2": r"Retrieval results. (a) Paired differences in top-5 evidence-page hit rate; bars are 95\% "
            r"document-cluster bootstrap intervals. (b) Evidence pages entering (solid) and leaving (hatched) the top 5 "
            r"relative to P2; error bars are 95\% intervals.",
    "fig3": r"Recovery difference P3 $-$ P2m on P2-missed evidence pages, among pages where sub-questions and "
            r"paraphrases are equally close (95\% intervals). Above the dashed line: the general-purpose embedding model e5 "
            r"(main definition, then within-document percentile gap $\le$ 1\% / 2\%); below: the retriever's own scores "
            r"(BGE-M3) under the same percentile gaps.",
    "fig4": r"Change in the decomposition gain from the 15th to the 85th percentile of dispersion $X$. Shaded: "
            r"effects of at least 5 points in magnitude. H1/H1b: $\pm 1.96$ cluster-robust SE; subset: 95\% "
            r"document-cluster bootstrap interval.",
}
FIG1 = r"""\begin{figure*}[t]
\centering
\resizebox{\textwidth}{!}{%
\begin{tikzpicture}[font=\small, node distance=4mm,
  box/.style={draw, rounded corners=2pt, align=center, inner sep=3pt, line width=0.6pt},
  arr/.style={-{Latex[length=1.6mm]}, line width=0.6pt, color=black!60}]
\node[box, fill=black!4] (q) {Question $q_0$};
\node[box, draw=black!45, fill=black!4, right=12mm of q, yshift=9mm, minimum width=40mm] (p2) {P2: $q_0$};
\node[box, draw=black!45, fill=black!4, right=12mm of q, minimum width=40mm] (p2m) {P2m: $q_0$ + $k$ paraphrases};
\node[box, draw=cBlue, fill=cBlue!8, right=12mm of q, yshift=-9mm, minimum width=40mm] (p3) {P3: $q_0$ + $k$ sub-questions};
\node[box, fill=black!4, right=10mm of p2m, minimum width=27mm] (score) {Structure-aware chunks\\bge-m3 score per chunk};
\node[box, fill=black!4, right=6mm of score] (fuse) {Page score = best chunk\\max over queries};
\node[box, fill=black!4, right=6mm of fuse] (top) {Top-5 pages};
\node[box, fill=black!4, right=6mm of top] (eval) {Evidence-page hit\\statistical tests\\reader + official scorer};
\node[box, fill=black!4, below=6mm of eval] (disp) {Evidence pages $\rightarrow$ dispersion $X$};
\draw[arr] (q.east) -- ++(4mm,0) |- (p2.west);
\draw[arr] (q.east) -- (p2m.west);
\draw[arr] (q.east) -- ++(4mm,0) |- (p3.west);
\draw[arr] (p2.east) -- ++(4mm,0) |- (score.west);
\draw[arr] (p2m.east) -- (score.west);
\draw[arr] (p3.east) -- ++(4mm,0) |- (score.west);
\draw[arr] (score) -- (fuse); \draw[arr] (fuse) -- (top); \draw[arr] (top) -- (eval); \draw[arr] (disp) -- (eval);
\node[font=\scriptsize, text=black!60, below=1mm of p3] {Paraphrases and sub-questions are matched in number ($k$ = number of sub-questions)};
\end{tikzpicture}}
\caption{Study design. The three query sets differ only in query content; chunking, scoring, fusion and page selection
are identical. Two reference pipelines use the original question only: fixed-size chunks (P1) and BM25 (B25).}
\label{fig:design}
\end{figure*}"""

PREAMBLE = r"""\documentclass[11pt]{article}
\usepackage[preprint]{acl}
\usepackage{fontspec}
\usepackage{xeCJK}
\setmainfont{Times New Roman}
\setCJKmainfont[BoldFont=SimHei]{SimSun}
\setCJKsansfont{SimHei}
\xeCJKsetup{CJKecglue={\hskip 0.15em plus 0.05em}}
\xeCJKDeclareCharClass{CJK}{"2460 -> "2473}
\usepackage{amsmath,amssymb}
\usepackage{graphicx}
\usepackage{booktabs}
\usepackage{tabularx}
\usepackage{array}
\usepackage{enumitem}
\usepackage{placeins}
\usepackage{xcolor}
\usepackage{tikz}
\usetikzlibrary{positioning,arrows.meta}
\definecolor{cBlue}{HTML}{257DE0}
\definecolor{cOrange}{HTML}{F47230}
\setlist{nosep,leftmargin=1.2em}
\renewcommand{\tablename}{表}
\renewcommand{\figurename}{图}
\renewcommand{\refname}{参考文献}
\renewcommand{\abstractname}{摘要}
\newcolumntype{Y}{>{\raggedright\arraybackslash}X}
\linespread{1.08}
"""


def esc(s):
    s = s.replace("\\|", "|")
    out = []
    for ch in s:
        out.append({"\\": r"\textbackslash{}", "&": r"\&", "%": r"\%", "$": r"\$", "#": r"\#", "_": r"\_",
                    "{": r"\{", "}": r"\}", "~": r"$\sim$", "^": r"\^{}"}.get(ch, ch))
    return "".join(out)


def cites(s, bib):
    def rep(m):
        nums = [n.strip() for n in m.group(1).split(",")]
        if not all(n.isdigit() and n in bib for n in nums):
            return m.group(0)
        return "\\citep{" + ",".join(f"r{n}" for n in nums) + "}"
    return re.sub(r"\[(\d+(?:\s*,\s*\d+)*)\]", rep, s)


def inline(s, bib):
    segs = re.split(r"(\$[^$]+\$)", s)            # keep inline math spans verbatim
    if len(segs) > 1:
        return "".join(g if len(g) > 1 and g[0] == "$" == g[-1] else inline(g, bib) for g in segs)
    s = esc(s)
    s = re.sub(r"Δ\\_(sub|para)", r"$\\Delta_{\\text{\1}}$", s)
    s = re.sub(r"\*\*(.+?)\*\*", r"\\textbf{\1}", s)
    s = re.sub(r"(?<![*\w])\*([^*\s][^*]*?)\*(?![*\w])", r"\\textit{\1}", s)   # *p* -> italic (APA)
    s = re.sub(r"`(.+?)`", r"\\texttt{\1}", s)
    s = cites(s, bib)
    parts, n = s.split('"'), 0       # straight double quotes -> Chinese curly quotes, alternating
    s = parts[0]
    for p in parts[1:]:
        s += ("“" if n % 2 == 0 else "”") + p
        n += 1
    return s


def bibitems(lines):
    bib, items = {}, []
    for l in lines:
        m = re.match(r"(\d+)\.\s+(.*)", l)
        if not m:
            continue
        n, body = m.groups()
        auth = body.split(". ")[0]
        first = re.split(r",| and ", auth)[0].replace(" et al", "").strip()
        many = "et al" in auth or auth.count(",") >= 2
        two = auth.count(",") == 1 and not many
        if two:
            short = first + " and " + auth.split(",")[1].strip()
        else:
            short = first + (" et~al." if many else "")
        years = re.findall(r"\b(20\d\d)\b", body)
        bib[n] = True
        items.append(f"\\bibitem[{{{short}({years[-1] if years else 'n.d.'})}}]{{r{n}}}\n{esc(body)}")
    return bib, items


def split_row(r):
    """Split a pipe-table row on unescaped pipes; only the outer delimiters are removed."""
    cells = re.split(r"(?<!\\)\|", r.strip())
    if cells and cells[0].strip() == "":
        cells = cells[1:]
    if cells and cells[-1].strip() == "":
        cells = cells[:-1]
    return [c.strip() for c in cells]


def outer_paren_end(s):
    """Index just past the full-width parenthesis closing the one that opens s, or -1."""
    depth = 0
    for k, ch in enumerate(s):
        depth += ch in "（("
        depth -= ch in "）)"
        if depth == 0:
            return k + 1
    return -1


def table_tex(hdr, body, raw, caption, label, pos="t"):
    ncol = len(hdr)
    width = max(sum(len(c) for c in r) for r in raw)
    wide = ncol >= 5 or width > 48 or (ncol >= 4 and any(len(c) > 14 for r in raw for c in r))
    env = "table*" if wide else "table"
    tw = r"\textwidth" if wide else r"\columnwidth"
    # a column is short if its body cells are short; a longer header alone does not force a stretched column
    short = [all(len(r[c]) <= 14 for r in raw[1:] if c < len(r)) and len(raw[0][c]) <= 22 for c in range(ncol)]
    natural = sum(max(len(r[c]) if c < len(r) else 0 for r in raw) for c in range(ncol))
    plain = all(short) and natural <= (80 if wide else 34)   # fits at natural width: no stretched columns
    if all(short) and not plain:
        short[0] = False
    fmt = "".join("l" if s else "Y" for s in short)
    opener = f"\\begin{{tabular}}{{{fmt}}}" if plain else f"\\begin{{tabularx}}{{{tw}}}{{{fmt}}}"
    out = [f"\\begin{{{env}}}[{pos}]", "\\centering\\small", opener, "\\toprule",
           " & ".join(f"\\textbf{{{c}}}" if c else "" for c in hdr) + r" \\", "\\midrule"]
    out += [" & ".join(r) + r" \\" for r in body]
    out += ["\\bottomrule", "\\end{tabular}" if plain else "\\end{tabularx}", f"\\caption{{{caption}}}", f"\\label{{{label}}}", f"\\end{{{env}}}"]
    return "\n".join(out)


def convert(md):
    L = md.split("\n")
    title = L[0].lstrip("# ").strip()
    meta = re.search(r'<p class="meta">(.*?)</p>', md, re.S)
    authors = meta.group(1).split("｜")[0].strip() if meta else ""
    i_ref = next(i for i, l in enumerate(L) if l.startswith("## 参考文献"))
    i_end = next((i for i, l in enumerate(L) if l.startswith("## 更新记录")), len(L))
    i_sup = next((i for i, l in enumerate(L) if l.startswith("## 补充材料")), i_end)
    bib, items = bibitems(L[i_ref + 1:i_sup])
    body = L[1:i_ref] + L[i_sup:i_end]
    out = [PREAMBLE, f"\\title{{{inline(title, bib)}}}",
           "\\author{" + " \\and ".join(esc(a.strip()) for a in re.split("[、,，]", authors) if a.strip()) + "}",
           "\\begin{document}", "\\maketitle"]
    sec = ""
    ntab = 0
    tcap = []
    appx = False
    i = 0
    para = []

    def flush():
        if para:
            out.append(inline(" ".join(para), bib) + "\n")
            para.clear()
    while i < len(body):
        l = body[i]
        s = l.strip()
        if s.startswith('<p class="meta">'):
            i += 1
            continue
        if s.startswith('<div class="flow">'):
            flush()
            while not body[i].strip().startswith("</div>") or body[i].strip().startswith("<div"):
                i += 1
            out.append(FIG1)
            i += 1
            continue
        m = re.match(r"(#{2,4})\s+(.*)", s)
        if m:
            flush()
            lvl, txt = len(m.group(1)), m.group(2)
            if txt.startswith("摘要"):
                j = i + 1
                abs_lines = []
                while j < len(body) and not body[j].startswith("## "):
                    if body[j].strip():
                        abs_lines.append(body[j].strip())
                    j += 1
                out.append("\\begin{abstract}\n" + inline(" ".join(abs_lines), bib) + "\n\\end{abstract}")
                i = j
                continue
            if txt.startswith("补充材料"):
                appx = True
                out.append("\\clearpage\n\\onecolumn\n\\appendix\n\\renewcommand{\\thesection}{S\\arabic{section}}\n"
                           "\\setcounter{section}{0}")
                i += 1
                continue
            mnum = re.match(r"(S?\d+(?:\.\d+)*)\s+(.*)", txt)
            num, name = (mnum.group(1), mnum.group(2)) if mnum else ("", txt)
            cmd = {2: "section", 3: "subsection", 4: "subsubsection"}[lvl]
            if num.startswith("S"):   # S4 = supplementary section, S4.1 = its subsection (numbered S4.1 by LaTeX)
                cmd = "section" if "." not in num else "subsection"
            sec = num
            out.append(f"\\{cmd}{{{inline(name, bib)}}}\\label{{sec:{num}}}")
            if num in FIG_AT:
                f, env = FIG_AT[num]
                w = r"\textwidth" if env == "figure*" else r"\columnwidth"
                out.append(f"\\begin{{{env}}}[t]\n\\centering\n\\includegraphics[width={w}]{{{FIGDIR}/{f}.pdf}}\n"
                           f"\\caption{{{FIG_CAP[f]}}}\n\\label{{fig:{f}}}\n\\end{{{env}}}")
            i += 1
            continue
        if s.startswith("Table:"):
            flush()
            tcap.append(inline(s[len("Table:"):].strip(), bib) + " ")
            i += 1
            continue
        if s.startswith("|"):
            flush()
            rows = []
            while i < len(body) and body[i].strip().startswith("|"):
                rows.append(body[i])
                i += 1
            rows = [rows[0], rows[1]] + rows[2:]
            j = i
            while j < len(body) and not body[j].strip():
                j += 1
            note = ""
            if j < len(body) and body[j].strip()[:1] in "（(":
                sj = body[j].strip()
                k = outer_paren_end(sj)
                if k == len(sj):
                    note, i = sj, j + 1
                elif k > 0:                       # leading parenthetical note followed by a sentence: split them
                    note, body[j], i = sj[:k], sj[k:], j
            ntab += 1
            raw = [split_row(r) for r in rows[:1] + rows[2:]]
            cells = [[inline(c, bib) for c in r] for r in raw]
            cap = tcap.pop() if tcap else f"§{sec}"
            if note:
                cap += inline(note, bib)
            out.append(table_tex(cells[0], cells[1:], raw, cap, f"tab:{ntab}", "!htbp" if appx else "t"))
            continue
        if s.startswith(">"):
            flush()
            q = []
            while i < len(body) and body[i].strip().startswith(">"):
                t = body[i].strip()[1:].strip()
                if t:
                    q.append(inline(t, bib))
                i += 1
            out.append("\\begin{quote}\\small\n" + "\n\n".join(q) + "\n\\end{quote}")
            continue
        mi = re.match(r"(-|\d+\.)\s+(.*)", s)
        if mi:
            flush()
            env = "itemize" if mi.group(1) == "-" else "enumerate"
            out.append(f"\\begin{{{env}}}")
            while i < len(body):
                mm = re.match(r"(-|\d+\.)\s+(.*)", body[i].strip())
                if not mm:
                    break
                out.append("\\item " + inline(mm.group(2), bib))
                i += 1
            out.append(f"\\end{{{env}}}")
            continue
        if not s:
            flush()
        else:
            para.append(s)
        i += 1
    flush()
    # bibliography goes before the appendix
    k = next((n for n, x in enumerate(out) if x.startswith("\\clearpage\n\\onecolumn\n\\appendix")), len(out))
    out.insert(k, "\\FloatBarrier\n\\begin{thebibliography}{99}\n" + "\n\n".join(items) + "\n\\end{thebibliography}")
    out.append("\\end{document}")
    return "\n".join(out)


def main(md_path=os.path.join(HERE, "..", "report", "report_zh.md"), out_dir=HERE):
    tex = convert(open(md_path, encoding="utf-8").read())
    tp = os.path.join(out_dir, "paper_zh.tex")
    open(tp, "w", encoding="utf-8").write(tex)
    print("wrote", tp)
    if shutil.which("xelatex"):
        env = dict(os.environ, TEXINPUTS=os.path.join(HERE, "acl_dl") + os.pathsep)
        for _ in range(2):
            r = subprocess.run(["xelatex", "-interaction=nonstopmode", "-halt-on-error", "paper_zh.tex"], cwd=out_dir,
                               env=env, capture_output=True, text=True, encoding="utf-8", errors="replace")
        print("xelatex exit", r.returncode)
        if r.returncode:
            print(r.stdout[-3000:])
            sys.exit(r.returncode)


if __name__ == "__main__":
    main(*sys.argv[1:3])
