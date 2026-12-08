"""make_md.py -- write stokes_sphere.md from stokes_sphere.tex.

The TeX is the source of record. This script keeps the Markdown in step with
it: theorem, equation, section and citation numbers are read from the .aux
file, so they match the PDF. Display mathematics is emitted as fenced
```math blocks (see ../tools/MATH_RENDERING_CONVENTION.md).

Usage: python make_md.py        (needs tectonic and pandoc on the PATH)
"""
import re, subprocess, sys

SRC = "stokes_sphere"
subprocess.run(["tectonic", "--keep-intermediates", SRC + ".tex"], check=True, capture_output=True)
aux = open(SRC + ".aux").read()
num = {m.group(1): m.group(2) for m in re.finditer(r"\\newlabel\{([^}]+)\}\{\{([^}]*)\}", aux)}
bib = {m.group(1): m.group(2) for m in re.finditer(r"\\bibcite\{([^}]+)\}\{([^}]+)\}", aux)}
tex = open(SRC + ".tex").read()

title = "Intelligence as a Forest of Minimal Surfaces"
subtitle = ("Stokes' Theorem on the High-Dimensional Sphere, the Forward = Backward Equation, "
            "and Where the Energy of Training Goes")
abstract = re.search(r"\\begin\{abstract\}(.*?)\\end\{abstract\}", tex, re.S).group(1).replace("\\noindent", "")
body = tex[tex.index("\\vspace{0.4em}"):tex.index("\\begin{thebibliography}")]
refs = tex[tex.index("\\begin{thebibliography}"):tex.index("\\end{thebibliography}")]

def cite(m):
    keys = [bib[k.strip()] for k in m.group(2).split(",")]
    note = f"; {m.group(1)}" if m.group(1) else ""
    return "{[}" + ", ".join(sorted(keys, key=int)) + note + "{]}"

def prep(s):
    s = re.sub(r"\\cite(?:\[([^\]]*)\])?\{([^}]+)\}", cite, s)
    s = re.sub(r"\\eqref\{([^}]+)\}", lambda m: "(" + num[m.group(1)] + ")", s)
    s = re.sub(r"~?\\ref\{([^}]+)\}", lambda m: (" " if m.group(0).startswith("~") else "") + num[m.group(1)], s)
    # equations: numbered ones get \tag
    s = re.sub(r"\\begin\{equation\}\\label\{([^}]+)\}", lambda m: "\\[\\tag{" + num[m.group(1)] + "}", s)
    s = s.replace("\\end{equation}", "\\]")
    def align(m):
        rows = m.group(1)
        rows = re.sub(r"\\label\{([^}]+)\}", lambda k: "\\tag{" + num[k.group(1)] + "}", rows)
        return "\\[\\begin{aligned}" + re.sub(r"\\tag\{(\d+)\}", r"\\qquad(\1)", rows) + "\\end{aligned}\\]"
    s = re.sub(r"\\begin\{align\}(.*?)\\end\{align\}", align, s, flags=re.S)
    # theorem-like environments -> bold run-in heads with the PDF's numbers
    names = {"theorem": "Theorem", "proposition": "Proposition", "lemma": "Lemma", "corollary": "Corollary",
             "definition": "Definition", "hypothesis": "Hypothesis", "heuristic": "Heuristic",
             "remark": "Remark", "openq": "Open Questions", "objection": "Objection"}
    count = {"objection": 0}
    def env(m):
        kind, opt, rest = m.group(1), m.group(2), m.group(3)
        lab = re.match(r"\s*\\label\{([^}]+)\}", rest)
        if lab:
            n, rest = num[lab.group(1)], rest[lab.end():]
        elif kind == "objection":
            count["objection"] += 1; n = str(count["objection"])
        else:
            sys.exit(f"unlabelled {kind}: add a \\label so the Markdown can number it")
        head = f"\\textbf{{{names[kind]} {n}}}" + (f" ({opt})" if opt else "") + ". "
        return "\n\n" + head + rest.strip() + "\n\n"
    for kind in names:
        s = re.sub(r"\\begin\{(" + kind + r")\}(?:\[((?:[^\[\]]|\[[^\]]*\])*)\])?(.*?)\\end\{" + kind + r"\}", env, s, flags=re.S)
    s = re.sub(r"\\begin\{proof\}(.*?)\\end\{proof\}", lambda m: "\n\n\\emph{Proof.} " + m.group(1).strip() + " $\\square$\n\n",
               s, flags=re.S)
    s = re.sub(r"\\label\{[^}]+\}", "", s)
    s = re.sub(r"(figures/[\w]+)\.pdf", r"\1.png", s)
    s = s.replace("\\Sd", "\\Sph^{d-1}(\\sqrt d)")
    return s

macros = r"""\newcommand{\R}{\mathbb{R}}\newcommand{\Sph}{\mathbb{S}}\newcommand{\E}{\mathbb{E}}
\newcommand{\He}{\mathrm{He}}\newcommand{\LL}{\mathcal{L}}\newcommand{\Eu}{\mathsf{E}}
\newcommand{\DS}{\Delta_{\mathbb{S}}}\newcommand{\Hvec}{\vec{H}}\newcommand{\tr}{\operatorname{tr}}
\newcommand{\dv}{\operatorname{div}}"""
doc = ("\\documentclass{article}\\usepackage{amsmath,amssymb,graphicx,booktabs}" + macros +
       "\\begin{document}\n\\textbf{Abstract.} " + prep(abstract) + "\n\n" + prep(body) + "\n\\end{document}")
md = subprocess.run(["pandoc", "-f", "latex", "-t", "gfm+tex_math_dollars", "--wrap=none"],
                    input=doc, capture_output=True, text=True, check=True).stdout
md = re.sub(r"\s*\{#[^}]+\}", "", md)
md = re.sub(r"^(#+) ", lambda m: "#" + m.group(1) + " ", md, flags=re.M)        # sections start at ##
# number the sections as in the PDF
sec = [0, 0]
def number(m):
    if m.group(1) == "##":
        sec[0] += 1; sec[1] = 0; return f"## {sec[0]}. {m.group(2)}"
    sec[1] += 1; return f"### {sec[0]}.{sec[1]} {m.group(2)}"
main, _, app = md.partition("## Reproducibility")
main = re.sub(r"^(##|###) (.+)$", number, main, flags=re.M)
md = main + ("## Appendix A. Reproducibility" + app if app else "")

items = re.findall(r"\\bibitem\{([^}]+)\}\s*(.*?)(?=\\bibitem|\Z)", refs, re.S)
reftex = "\\documentclass{article}\\begin{document}" + "\n\n".join(
    "{[}" + bib[k] + "{]} " + t.strip() for k, t in items) + "\\end{document}"
refmd = subprocess.run(["pandoc", "-f", "latex", "-t", "gfm+tex_math_dollars", "--wrap=none"],
                       input=reftex, capture_output=True, text=True, check=True).stdout

head = (f"# {title}\n\n**{subtitle}**\n\nSaxon Nicholls · December 2026\n\n"
        f"*This Markdown file is generated from `{SRC}.tex` by `make_md.py`; the PDF is the version of record.*\n\n")
open(SRC + ".md", "w").write(head + md.strip() + "\n\n## References\n\n" + refmd.strip() + "\n")
print(f"wrote {SRC}.md ({len(md.splitlines())} lines)")
