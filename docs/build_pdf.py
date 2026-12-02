"""Render a Markdown file to PDF next to it (headless Chrome/Edge).
Usage: python docs/build_pdf.py docs/report/report_zh.md"""
import os
import pathlib
import subprocess
import sys

import markdown

CSS = """
@page { size: A4; margin: 16mm 15mm; }
body { font-family: "Microsoft YaHei", "PingFang SC", "Noto Sans CJK SC", sans-serif; font-size: 10.5pt;
       line-height: 1.6; color: #1f2328; }
h1 { font-size: 20pt; margin: 0 0 4px; color: #0b3d91; }
h4 { font-size: 11pt; margin: 12px 0 4px; color: #1f2328; break-after: avoid; }
blockquote { margin: 6px 0; padding: 6px 10px; border-left: 3px solid #0b3d91; background: #f6f8fa; font-size: 9pt; }
h2 { font-size: 13.5pt; margin: 18px 0 6px; padding-bottom: 3px; border-bottom: 2px solid #d0d7de; color: #0b3d91;
     break-after: avoid; }
.meta { color: #57606a; font-size: 9pt; margin: 0 0 12px; }
table { border-collapse: collapse; width: 100%; margin: 6px 0 8px; font-size: 9.5pt; break-inside: avoid; }
th, td { border: 1px solid #d0d7de; padding: 4px 7px; text-align: left; vertical-align: top; }
th { background: #f0f4fa; }
ul, ol { margin: 4px 0 6px; padding-left: 22px; }
li { margin: 2px 0; }
.flow { display: flex; flex-wrap: wrap; align-items: center; gap: 4px; margin: 6px 0 2px; }
.box { background: #eef3fb; border-color: #0b3d91; color: #0b3d91; }
.box { border-radius: 6px; padding: 6px 8px; font-size: 9pt; font-weight: 600; border: 1.5px solid; }
.done { background: #e6f4ea; border-color: #2e7d32; color: #1b5e20; }
.doing { background: #fff4e0; border-color: #e08a00; color: #8a4b00; }
.arrow { color: #8c959f; font-weight: 700; }
.legend { font-size: 8.5pt; color: #57606a; margin: 2px 0 8px; }
.k { display: inline-block; width: 10px; height: 10px; border: 1.5px solid; border-radius: 2px; vertical-align: -1px; }
"""
BROWSERS = [r"C:\Program Files\Google\Chrome\Application\chrome.exe",
            r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"]


def main(md):
    md = pathlib.Path(md).resolve()
    body = markdown.markdown(md.read_text(encoding="utf-8"), extensions=["tables"])
    title = next((l[2:].strip() for l in md.read_text(encoding="utf-8").splitlines() if l.startswith("# ")), md.stem)
    html = md.with_suffix(".html")
    html.write_text(f'<!doctype html><html lang="zh"><head><meta charset="utf-8"><title>{title}</title>'
                    f"<style>{CSS}</style></head><body>{body}</body></html>", encoding="utf-8")
    exe = next(b for b in BROWSERS if os.path.exists(b))
    pdf = md.with_suffix(".pdf")
    subprocess.run([exe, "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
                    f"--print-to-pdf={pdf}", html.as_uri()], check=True, capture_output=True, timeout=120)
    html.unlink()
    print("wrote", pdf)


if __name__ == "__main__":
    main(sys.argv[1])
