#!/usr/bin/env python3
"""Fail when two decks bound into the book define the same label.

Every deck builds standalone, where its labels only have to be unique within
the deck.  The book puts all decks into one document, so a label such as
`sec:fortsatt` defined in two decks makes every `\\cref` to it resolve to
whichever definition LaTeX saw last.  LaTeX only warns about that, so this
script turns it into a build failure, and says which decks collide.

It reads the decks from `book-body.tex` (the `\\deck{<dir>}{<title>}` lines),
then scans each deck's sources for

- `\\label{...}` and `\\label[type]{...}`;
- the label argument of memoir's side captions,
  `\\begin{sidecaption}[<toc>]{<caption>}[<label>]`;
- the names of `restatable` environments, which define a macro each
  (`\\begin{restatable}{lo}{HelloLOProgram}` defines `\\HelloLOProgram`);
- noweb's chunk labels in the woven `contents.tex` (`NW<prefix>-...`), which
  collide when two decks are woven under the same file name.

The shared method chapter, `modules/metodkapitel.tex`, which the book and
every deck's notes include, is scanned as one more owner, so a deck label
that clashes with one of its labels fails too.

It reads the woven `contents.tex`, not `contents.nw`, so it fails when a
deck's `contents.tex` is missing or older than its `contents.nw`: a stale
weave would hide a label renamed in the source.  `make check-labels` and
`make check-xref` weave the decks first; run directly, weave them
yourself (`make -C <deck> contents.tex`).

Usage: check_labels.py [book-body.tex]
       check_labels.py -h | --help
"""

import pathlib
import re
import sys
from collections import defaultdict

DECK = re.compile(r"^\s*\\deck(?:\[[^\]]*\])?\{([^}]*)\}", re.MULTILINE)
LABEL = re.compile(r"\\label(?:\[[^\]]*\])?\{([^}]*)\}")
RESTATABLE = re.compile(r"\\begin\{restatable\}(?:\[[^\]]*\])?\{[^}]*\}\{([^}]*)\}")
NOWEB = re.compile(r"\\sublabel\{([^}]*)\}")
SIDECAPTION = re.compile(r"\\begin\{sidecaption\}\s*(?:\[[^\]]*\])?\s*\{")
# The deck's sources as the book reads them.  contents.tex is woven from
# contents.nw, so it carries the deck's own labels and noweb's; the
# foundation chapters are bilagor/*.tex, listed in sokprotokoll.tex.
SOURCES = ["abstract.tex", "contents.tex", "sokprotokoll.tex"]
FOUNDATION = "bilagor/*.tex"
# The shared method chapter, relative to modules/.
METHOD = "metodkapitel.tex"


def strip_comments(text):
    """Drop TeX comments, so a commented-out label does not count."""
    return re.sub(r"(?<!\\)%.*", "", text)


def sidecaption_labels(text):
    """Return the labels given as sidecaption's last optional argument."""
    labels = []
    for m in SIDECAPTION.finditer(text):
        i, depth = m.end(), 1
        while depth and i < len(text):
            depth += (text[i] == "{") - (text[i] == "}")
            i += 1
        label = re.match(r"\s*\[([^\]]*)\]", text[i:])
        if label:
            labels.append(label.group(1))
    return labels


def file_labels(path, found):
    """Add {label: kind} for the labels one source file defines."""
    text = strip_comments(path.read_text(encoding="utf-8"))
    for label in LABEL.findall(text) + sidecaption_labels(text):
        found[label] = "label"
    for label in RESTATABLE.findall(text):
        found["\\" + label] = "restatable"
    for label in NOWEB.findall(text):
        found[label] = "noweb chunk"
    return found


def deck_labels(deck):
    """Return {label: kind} for one deck directory."""
    found = {}
    paths = [deck / name for name in SOURCES]
    paths += sorted(deck.glob(FOUNDATION))
    for path in paths:
        name = path.name
        if not path.exists():
            if name == "contents.tex":
                sys.exit(f"{path}: not woven yet; run make -C {deck} first")
            continue
        if name == "contents.tex":
            source = deck / "contents.nw"
            if (source.exists()
                    and path.stat().st_mtime < source.stat().st_mtime):
                sys.exit(f"{path}: older than contents.nw; run "
                         f"make -C {deck} contents.tex first")
        file_labels(path, found)
    return found


def modules_dir(body):
    """The decks' paths in book-body.tex are relative to modules/."""
    return body.parent / ".." / "modules"


def main():
    if any(arg in ("-h", "--help") for arg in sys.argv[1:]):
        print(__doc__)
        return 0
    body = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "book-body.tex")
    decks = DECK.findall(strip_comments(body.read_text(encoding="utf-8")))
    owners = defaultdict(list)
    kinds = {}
    for deck in decks:
        for label, kind in deck_labels(modules_dir(body) / deck).items():
            owners[label].append(deck)
            kinds[label] = kind
    method = modules_dir(body) / METHOD
    for label, kind in file_labels(method, {}).items():
        owners[label].append(METHOD)
        kinds[label] = kind
    clashes = {label: where for label, where in owners.items()
               if len(where) > 1}
    for label in sorted(clashes):
        print(f"{kinds[label]} {label}: {', '.join(clashes[label])}")
    print(f"{len(decks)} decks, {len(owners)} labels, "
          f"{len(clashes)} defined in more than one deck")
    return 1 if clashes else 0


if __name__ == "__main__":
    sys.exit(main())
