"""Double-blind submission package for TMLR, generated from the JMLR-style sources (nothing is sent anywhere).

  paper/tmlr/submission.pdf   article + appendix in one PDF, TMLR style, anonymous
  <out>/supplementary.zip     anonymized code, Lean sources, protocols and results
Usage: python scripts/make_tmlr_anonymous.py --out DIR
The build fails if any identifying or traceable term survives in the sources, PDF, or archive."""
import argparse
import io
import re
import shutil
import subprocess
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC, DST = ROOT / "paper", ROOT / "paper/tmlr"
RENAME = [                                    # order matters; names searchable on GitHub become neutral ones
    (r"https?://github\.com/untiojovial/[\w-]+", "[repository withheld]"), (r"untiojovial", "withheld"),
    (r"10169685[0-9a-f]*|1016968[0-9a-f]*", "[revision withheld]"),
    (r"coupled_harm_bo", "companion_study"), (r"(?i:coupled-harm-bo)", "companion-study"),
    (r"coupling_paper", "companion_paper"), (r"research_grasping", "companion_ref"),
    (r"(?i:axisforgebo|axisforge3d|axisforge|axisbo-ml|prism-bo|new_bo_idea|bo_charge_battery)", "other-project"),
    (r"HETERO-BO", "HETCERT"), (r"HeteroBO", "HetCert"), (r"HETEROBO", "HETCERT"), (r"heterobo", "hetcert"),
    (r"(?:el |del )?\bJMLR\b", "[journal]"),
]
FORBIDDEN = re.compile(r"p(?:e|é|\\'e|\{\\'e\})rez|gonz(?:a|á|\\'a|\{\\'a\})lez|\beduardo\b|untiojovial|leagueofnerds|hetero-?bo\b|heterobo|"
                       r"coupled.harm|coupling_paper|research_grasping|axisforge|axisbo|prism-bo|new_bo_idea|bo_charge|1016968|"
                       r"\bjmlr\b(?!\.org)|is transfer safe|claude|anthropic|/home/user", re.I)
INCLUDE = ("src", "tests", "formal", "experiments", "protocols", "reference", "results", "audits/POPPER_report.md",
           "scripts/make_paper_assets.py", "pyproject.toml", "requirements-lock.txt")
README = """# Anonymized supplementary material

Code, Lean 4 sources, frozen protocols, raw episode records and results for the submission.

| Directory | Content |
|---|---|
| `src/hetcert`, `tests` | exact rational engine, certificates, solvers; unit and property tests |
| `formal` | Lean 4.19.0 + Mathlib v4.19.0 (`lake exe cache get && lake build`) |
| `experiments/exact` | exact worlds, coverage, scalability |
| `experiments/confirm`, `results/confirm` | confirmatory study: selection manifests, tables, 3,000-episode records, analysis, post-hoc audits |
| `protocols` | frozen protocol, hypotheses, analysis plan, all deviations (working documents, in Spanish) |

## Run

    python3.12 -m venv .venv && . .venv/bin/activate
    pip install -r requirements-lock.txt "matplotlib==3.10.*" && pip install -e .
    pytest
    python experiments/exact/validate_theory.py 60
    python experiments/confirm/analyse_confirm.py        # confirmatory analysis from the raw records
    python experiments/confirm/descriptive_confirm.py
    python experiments/confirm/overlap_audit.py
    python scripts/make_paper_assets.py                  # every table and figure

## Withheld or changed for double-blind review

* Project, package and repository names, revision identifiers and author fields were replaced. The frozen files are
  otherwise unchanged, but because of these replacements the SHA-256 lists in `protocols/` do NOT verify on this copy.
  The commit history that time-stamps the freeze before the data is also withheld; it will be public after the review.
* The companion study's code (optimizers, table builder, data loader) identifies the authors and is not included, so
  dataset selection, utility tables and new episodes cannot be regenerated from this archive. Everything downstream of
  the stored tables and episode records can.
"""


def anon(text):
    for a, b in RENAME:
        text = re.sub(a, b, text)
    return text


def body(tex):
    return tex.split("\\maketitle", 1)[1].split("\\bibliography{references}")[0]


def article():
    main, sup = (SRC / "main.tex").read_text(), (SRC / "supplement.tex").read_text()
    m, s = body(main), body(sup)
    m = re.sub(r"\\begin\{keywords\}.*?\\end\{keywords\}", "", m, flags=re.S)
    m = re.sub(r"\\acks\{.*?\n\n", "", m, flags=re.S)
    m = m.replace("\\begin{abstract}%", "\\begin{abstract}")
    a = "are in the project repository;"
    assert m.count(a) == 1
    m = m.replace(a, "are in the anonymized supplementary archive (the companion study's code is withheld because it\n"
                     "identifies the authors);")
    m = m.replace("are recorded in the repository:", "are recorded in the archive:")
    m = m.replace("(Table~\\ref{tab:e1} in the supplement;", "(Table~\\ref{tab:e1};").replace("~\\ref{lem:invariance} in the supplement:", "~\\ref{lem:invariance}:")
    m = m.replace("Supplement~\\ref", "Appendix~\\ref")
    s = s[s.index("\\section{Invariance"):]
    for a, b in (("\\section{Details for Section 3}", "\\section{Details for Section~\\ref{sec:ident}}"),
                 ("\\section{Proofs for Section 4}", "\\section{Proofs for Section~\\ref{sec:partial}}"),
                 ("\\section{Proofs for Section 5}", "\\section{Proofs for Section~\\ref{sec:reuse}}"),
                 ("\\subsection{The pair of Theorem 2: joint law}", "\\subsection{The pair of Theorem~\\ref{thm:nonid}: joint law}"),
                 ("\\section{Computation}", "\\section{Computation: details}"),
                 ("is in the text above, not formalized", "is in the proof of Theorem~\\ref{thm:trunc}, not formalized")):
        assert s.count(a) == 1 or a.endswith("formalized"), a
        s = s.replace(a, b)
    s = s.replace("chaining between the\nstopped and unstopped processes is in the text above,", "chaining between the\nstopped and unstopped processes is in the proof of Theorem~\\ref{thm:trunc},")
    s = re.sub(r"Selection, tables and episodes use the pinned upstream environment.*?cores\.",
               "Dataset selection, tables and episodes took about 4 hours on four cores and need the companion study's code,\n"
               "which is withheld for anonymity; the stored tables and episode records are in the archive.", s, flags=re.S)
    macros = main[main.index("\\newcommand{\\E}"):main.index("\\ShortHeadings")]
    title = re.search(r"\\title\{(.*?)\}\n", main, re.S).group(1)
    pre = r"""\documentclass[10pt]{article}
% GENERATED by scripts/make_tmlr_anonymous.py -- anonymous version for double-blind review. Not submitted.
\usepackage{tmlr}
\usepackage[T1]{fontenc}
\usepackage{lmodern}
\usepackage{amsmath,amssymb,amsthm}
\usepackage{graphicx,booktabs,array,enumitem}
\usepackage[hidelinks,pdfauthor={},pdftitle={}]{hyperref}
\newtheorem{theorem}{Theorem}
\newtheorem{lemma}[theorem]{Lemma}
\newtheorem{proposition}[theorem]{Proposition}
\newtheorem{definition}[theorem]{Definition}
""" + macros + r"""\emergencystretch=4em
\let\origunderscore\_
\renewcommand{\_}{\origunderscore\allowbreak}
\title{""" + title + r"""}
\author{Anonymous}
\begin{document}
\maketitle
"""
    out = pre + m + "\n\\bibliography{references}\n\\bibliographystyle{tmlr}\n\n\\newpage\n\\appendix\n\\sloppy\n" + s + "\n\\end{document}\n"
    out = anon(out.replace("perezgonzalez2026coupled", "anonymous2026companion"))
    (DST / "main.tex").write_text(out)
    bib = (SRC / "references.bib").read_text()
    bib = re.sub(r"@misc\{perezgonzalez2026coupled.*?year = \{2026\}\}", lambda _: """@misc{anonymous2026companion,
  author = {{Anonymous}},
  title = {Companion manuscript on scalar couplings},
  note = {Unpublished manuscript; details withheld for double-blind review},
  year = {2026}}""", bib, flags=re.S)
    bib = "\n".join(x for x in bib.splitlines() if not x.lstrip().startswith("%")) + "\n"
    (DST / "references.bib").write_text(bib)
    for d in ("figures", "generated"):
        shutil.rmtree(DST / d, ignore_errors=True)
        shutil.copytree(SRC / d, DST / d)
    for cmd in (["pdflatex"], ["bibtex"], ["pdflatex"], ["pdflatex"], ["pdflatex"]):
        args = ["-interaction=nonstopmode", "-halt-on-error", "main.tex"] if cmd == ["pdflatex"] else ["main"]
        r = subprocess.run(cmd + args, cwd=DST, capture_output=True, text=True, errors="replace")
        if r.returncode:
            raise SystemExit(r.stdout[-2500:])
    log = (DST / "main.log").read_text(errors="replace")
    bad = re.findall(r".*(?:undefined|multiply defined).*", log)
    if bad:
        raise SystemExit("\n".join(bad))
    (DST / "main.pdf").rename(DST / "submission.pdf")
    for f in DST.glob("main.*"):
        if f.suffix != ".tex":
            f.unlink()


def archive(out):
    tree = out / "supplementary"
    shutil.rmtree(tree, ignore_errors=True)
    files = subprocess.run(["git", "ls-files", *INCLUDE], cwd=ROOT, capture_output=True, text=True, check=True).stdout.split("\n")
    for f in filter(None, files):
        if f == "reference/upstream_manifest.json":
            continue
        dst = tree / anon(f)
        dst.parent.mkdir(parents=True, exist_ok=True)
        raw = (ROOT / f).read_bytes()
        try:
            text = anon(raw.decode())
            if f == "pyproject.toml":
                text = re.sub(r"authors = .*\n", "", text)
                text = text.replace('readme = "README.md"\n', "")
            if f == "protocols/DEVIATIONS.md":
                text = re.sub(r"`[0-9a-f]{7}`", "`[revision withheld]`", text)
            dst.write_text(text)
        except UnicodeDecodeError:
            dst.write_bytes(raw)
    (tree / "README.md").write_text(README)
    return tree


def pack(tree, out):
    z = out / "supplementary.zip"
    with zipfile.ZipFile(z, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as f:
        for p in sorted(x for x in tree.rglob("*") if x.is_file()):
            info = zipfile.ZipInfo("supplementary/" + str(p.relative_to(tree)), (2026, 1, 1, 0, 0, 0))
            info.compress_type, info.external_attr = zipfile.ZIP_DEFLATED, 0o644 << 16
            f.writestr(info, p.read_bytes())
    return z


def leaks(z):
    found = []

    def scan(where, text):
        found.extend(f"{where}: {m.group(0)!r} ... {text[max(0, m.start() - 30):m.end() + 30]!r}" for m in FORBIDDEN.finditer(text))
    pdf = DST / "submission.pdf"
    scan("pdf text", subprocess.run(["pdftotext", pdf, "-"], capture_output=True, text=True).stdout)
    scan("pdf info", subprocess.run(["pdfinfo", pdf], capture_output=True, text=True).stdout)
    scan("pdf links", subprocess.run(["pdfinfo", "-url", pdf], capture_output=True, text=True).stdout)
    scan("pdf raw", pdf.read_bytes().decode("latin-1"))
    for f in [DST / "main.tex", DST / "references.bib"] + list((DST / "generated").iterdir()) + list((DST / "figures").iterdir()):
        scan(f.name, f.read_bytes().decode("latin-1"))
    with zipfile.ZipFile(z) as f:
        for n in f.namelist():
            scan("zip name", n)
            raw = f.read(n)
            scan(n, raw.decode("utf-8", "replace"))
            if n.endswith(".npz"):
                scan(n, " ".join(zipfile.ZipFile(io.BytesIO(raw)).namelist()))
    return found


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, required=True)
    a = ap.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)
    article()
    z = pack(archive(a.out), a.out)
    bad = leaks(z)
    if bad:
        raise SystemExit(f"{len(bad)} IDENTITY LEAKS\n" + "\n".join(bad[:40]))
    print(f"no leaks; {DST / 'submission.pdf'}; {z} ({z.stat().st_size / 1e6:.1f} MB)")


if __name__ == "__main__":
    main()
