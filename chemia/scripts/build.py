#!/usr/bin/env python3
"""Build the student and tutor PDFs from the markdown sources.

Requirements: pandoc, Node.js with the 'playwright' package and a Chromium binary
(set CHROME_PATH to override the default /opt/pw-browsers/chromium).
Run from the repository root:  python3 scripts/build.py
"""
import os, subprocess, tempfile, shutil

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS = os.path.join(ROOT, "scripts")

STUDENT = ["README.md", "predmet.md", "informacie-o-skuske.md", "studijny-plan.md", "otazky-na-precvicovanie.md",
           "vzorove-zadania.md", "laboratorne-ulohy.md", "realne-zadania-gymlm-2023.md", "literatura.md"]
TUTOR = ["pre-doucujuceho.md", "kontrola-pred-pouzitim.md", "literatura.md"]

def combine(files, title):
    out = ['---', f'title: "{title}"', 'lang: sk', '---', '']
    for name in files:
        lines = open(os.path.join(ROOT, name), encoding="utf-8").read().split("\n")
        fixed = []
        for ln in lines:
            if ln.strip().startswith(">"):
                # a blockquote directly after a paragraph line would be merged into it
                if fixed and fixed[-1].strip() and not fixed[-1].strip().startswith(">"):
                    fixed.append("")
                fixed.append(ln.strip())
            else:
                fixed.append(ln)
        out.append("\n".join(fixed))
        out.append("")
    return "\n".join(out)

def build(files, title, pdf_name, footer, toc):
    tmp = tempfile.mkdtemp()
    try:
        md = os.path.join(tmp, "doc.md"); html = os.path.join(tmp, "doc.html")
        open(md, "w", encoding="utf-8").write(combine(files, title))
        shutil.copy(os.path.join(SCRIPTS, "style.css"), tmp)
        cmd = ["pandoc", md, "-s", "--css=style.css", f"--metadata=pagetitle:{title}", "-o", html]
        if toc:
            cmd[2:2] = ["--toc", "--toc-depth=2"]
        subprocess.run(cmd, check=True, cwd=tmp)
        subprocess.run(["node", os.path.join(SCRIPTS, "build_pdf.js"), html,
                        os.path.join(ROOT, pdf_name), footer], check=True, cwd=tmp,
                       env={**os.environ, "NODE_PATH": subprocess.check_output(["npm", "root", "-g"]).decode().strip()})
        print("built", pdf_name)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

if __name__ == "__main__":
    build(STUDENT, "Maturita z chémie", "maturita-chemia_ziacka.pdf",
          "Maturita z chémie – študijný materiál", toc=True)
    build(TUTOR, "Maturita z chémie – pre doučujúceho", "maturita-chemia_doucujuci.pdf",
          "Maturita z chémie – pre doučujúceho", toc=False)
