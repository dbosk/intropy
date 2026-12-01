"""Copy the study's aggregate tables into the report, layout only.

The tables of the section "Who passed" are the output of the analysis
exam-patterns.nw (repository vt-prog-misconceptions), written to its
data directory's out/.  This script copies the tables the report
inputs, unchanged except for one layout change in the wide ones: a
smaller font and a width that reaches into the margin, so that they
fit the notes' text block.  It then checks that every copied file
differs from its source only in those layout lines, and fails
otherwise, so that a recopy can never carry stale or edited numbers.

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
]
WIDE = {"bivariate_graded", "bivariate_q20", "flow", "within", "missing"}
OPEN_OLD = "  \\centering\n  \\small\n  \\begin{tabular}"
OPEN_NEW = (
    "  \\footnotesize\n"
    "  \\begin{adjustwidth}{0pt}"
    "{-\\dimexpr\\marginparwidth+\\marginparsep\\relax}\n"
    "  \\centering\n  \\begin{tabular}"
)
CLOSE_OLD = "  \\end{tabular}\n\\end{table}"
CLOSE_NEW = "  \\end{tabular}\n  \\end{adjustwidth}\n\\end{table}"
LAYOUT_LINES = {
    "\\footnotesize",
    "\\small",
    "\\end{adjustwidth}",
    OPEN_NEW.split("\n")[1].strip(),
}


def widen(text, name):
    """Return text with the wide-table layout, or fail if it does not fit."""
    if text.count(OPEN_OLD) != 1 or text.count(CLOSE_OLD) != 1:
        sys.exit(f"{name}: the table's layout lines are not as expected")
    return text.replace(OPEN_OLD, OPEN_NEW).replace(CLOSE_OLD, CLOSE_NEW)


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
            f"{name}: copied" f"{', layout widened' if name in WIDE else ''}"
        )


if __name__ == "__main__":
    main()
