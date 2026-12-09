"""Copy the study's aggregate tables into the report, layout only.

The tables of the section "Who passed" are the output of the analysis
exam-patterns.nw (repository vt-prog-misconceptions), written to its
data directory's out/.  This script copies the tables the report
inputs, unchanged except for one layout change in the tables that are
wider than the notes' text block at the source's small font: they are
set flush left in a box that reaches from the text block's left edge
into the margin column, at the largest of small and footnotesize that
fits text block and margin (measured, see WIDE).  A table that fits the
text block keeps the source's layout, centred in the text block.  The
script then checks that every copied file differs from its source only
in those layout lines, and fails otherwise, so that a recopy can never
carry stale or edited numbers.

Usage: python3 patterns/recopy.py OUT_DIRECTORY
"""

import difflib
import pathlib
import sys

TABLES = [
    "consent",
    "flow",
    "instruments",
    "lab-history",
    "bivariate_graded",
    "bivariate_q20",
    "models",
    "within",
    "reliability",
    "terminal",
    "missing",
    "schools-contrasts-graded",
    "schools-followup-models",
    "zoom-contrasts-graded",
    "zoom-followup-graded",
]
# Natural widths, measured on 1 December 2026 against the notes' text
# block of 360pt and text block plus margin of 524pt: flow 406pt,
# within 408pt and missing 390pt at small; bivariate_graded 572pt at
# small, 523pt at footnotesize; bivariate_q20 561pt and 513pt.  On
# 2 December 2026: schools-contrasts-graded 543pt and 497pt;
# schools-followup-models 390pt at small; zoom-contrasts-graded 478pt
# and zoom-followup-graded 420pt at small.
WIDE = {
    "flow": "small",
    "within": "small",
    "missing": "small",
    "bivariate_graded": "footnotesize",
    "bivariate_q20": "footnotesize",
    "schools-contrasts-graded": "footnotesize",
    "schools-followup-models": "small",
    "zoom-contrasts-graded": "small",
    "zoom-followup-graded": "small",
}
OPEN_OLD = "  \\centering\n  \\small\n  \\begin{tabular}"
ADJUST = (
    "  \\begin{adjustwidth}{0pt}"
    "{-\\dimexpr\\marginparwidth+\\marginparsep\\relax}"
)
CLOSE_OLD = "  \\end{tabular}\n\\end{table}"
CLOSE_NEW = "  \\end{tabular}\n  \\end{adjustwidth}\n\\end{table}"
LAYOUT_LINES = {
    "\\centering",
    "\\footnotesize",
    "\\small",
    "\\end{adjustwidth}",
    ADJUST.strip(),
}


def widen(text, name):
    """Return text set flush left into the margin, or fail if it differs."""
    if text.count(OPEN_OLD) != 1 or text.count(CLOSE_OLD) != 1:
        sys.exit(f"{name}: the table's layout lines are not as expected")
    open_new = f"  \\{WIDE[name]}\n{ADJUST}\n  \\begin{{tabular}}"
    return text.replace(OPEN_OLD, open_new).replace(CLOSE_OLD, CLOSE_NEW)


def changed_lines(old, new):
    """Return the lines that differ between old and new, stripped."""
    diff = difflib.ndiff(old.splitlines(), new.splitlines())
    return [line[2:].strip() for line in diff if line[:2] in ("- ", "+ ")]


def main():
    """Copy the tables and check that only layout lines changed."""
    source = pathlib.Path(sys.argv[1])
    target = pathlib.Path(__file__).parent
    for name in TABLES:
        text = (source / f"{name}.tex").read_text(encoding="utf-8")
        copy = widen(text, name) if name in WIDE else text
        rest = [
            line
            for line in changed_lines(text, copy)
            if line not in LAYOUT_LINES
        ]
        if rest:
            sys.exit(f"{name}: non-layout changes: {rest}")
        (target / f"{name}.tex").write_text(copy, encoding="utf-8")
        print(
            f"{name}: copied"
            f"{', flush left into the margin' if name in WIDE else ''}"
        )


if __name__ == "__main__":
    main()
