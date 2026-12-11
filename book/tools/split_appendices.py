#!/usr/bin/env python3
"""Split each deck's appendices into one file per foundation chapter.

One-shot conversion (2026-11-18) from the layout where a deck's
sokprotokoll.tex held all its appendix chapters to the layout of the
book's foundation chapters: bilagor/<name>.tex per chapter, named after
its label app:<name>, and sokprotokoll.tex a list of \\grundkapitel lines
(modules/bokxref.sty), which the deck's notes and the book both read.

- Comment lines just above a \\chapter belong to that chapter.
- What stands before the first \\chapter goes to the top of the first
  chapter's file; a \\setcounter{LTchunksize} there, which held for every
  chapter of the old file, is repeated at the top of each chapter file.
- recap/slides: sokprotokoll.tex \\input bilaga-repetition.tex and, for the
  teacher's edition only, bilaga-flippat.tex; those chapters are split
  too, the latter as \\grundkapitel[ltnote], and the two files removed.

Usage: split_appendices.py <modules dir> <deck> ...   (decks from modules/)
Run it from a git checkout: it uses git mv for the first chapter of each
file, so that history follows the largest part.
"""
import pathlib
import re
import subprocess
import sys

CHAPTER = re.compile(r"^\\chapter(?![a-zA-Z])", re.M)
LABEL = re.compile(r"\\label\{app:([^}]*)\}")
LTCHUNK = re.compile(r"^\\setcounter\{LTchunksize\}\{\d+\}$", re.M)
INPUT = re.compile(r"^(\\ifbool\{ltnote\}\{)?\\input\{(bilaga-[^}]*)\}(\}\{\})?"
                   r"\s*$", re.M)

HEADER = """\
% The deck's foundation chapters, in order: one \\grundkapitel per chapter,
% bilagor/<name>.tex, named after its label app:<name> (bokxref.sty).  The
% deck's notes and the course book both read this file, so it holds
% nothing else.  A chapter for the teacher's edition only is
% \\grundkapitel[ltnote]; the book puts it last.
"""


def chapters(text):
    """Split text into (preamble, [chapter text]); comment lines just above
    a \\chapter go with it."""
    starts = [m.start() for m in CHAPTER.finditer(text)]
    if not starts:
        return text, []
    cuts = []
    for s in starts:
        # Move the cut up over the comment lines directly above.
        lines = text[:s].split("\n")[:-1]
        cut = s
        while lines and lines[-1].lstrip().startswith("%"):
            cut -= len(lines.pop()) + 1
        cuts.append(cut)
    pieces = [text[a:b] for a, b in zip(cuts, cuts[1:] + [len(text)])]
    return text[:cuts[0]], pieces


def name_of(piece):
    m = LABEL.search(piece[CHAPTER.search(piece).start():][:800])
    if not m:
        sys.exit(f"no app: label after a \\chapter:\n{piece[:300]}")
    return m.group(1)


def write(deck, name, text, source):
    out = deck / "bilagor" / f"{name}.tex"
    out.parent.mkdir(exist_ok=True)
    text = text.strip("\n") + "\n"
    if source is not None:
        subprocess.run(["git", "mv", str(source), str(out)], check=True)
    out.write_text(text, encoding="utf-8")


def split_file(deck, path, teacher_only, first_moves):
    """Split one appendix file; return [(name, teacher_only)]."""
    text = path.read_text(encoding="utf-8")
    preamble, pieces = chapters(text)
    chunk = LTCHUNK.findall(preamble)
    setting = ""
    if chunk:
        setting = ("% Let the generated longtables start on the page where"
                   " they are input.\n" + chunk[0] + "\n\n")
        preamble = LTCHUNK.sub("", preamble)
    result = []
    for i, piece in enumerate(pieces):
        name = name_of(piece)
        if i == 0 and preamble.strip():
            piece = preamble.strip("\n") + "\n\n" + piece
        if setting and "LTchunksize" not in piece:
            piece = setting + piece
        source = path if (i == 0 and first_moves) else None
        write(deck, name, piece, source)
        result.append((name, teacher_only))
    return result


def main():
    modules = pathlib.Path(sys.argv[1])
    for rel in sys.argv[2:]:
        deck = modules / rel
        sok = deck / "sokprotokoll.tex"
        text = sok.read_text(encoding="utf-8")
        inputs = INPUT.findall(text)
        text = INPUT.sub("", text)
        tmp = deck / "sokprotokoll.split.tmp"
        tmp.write_text(text, encoding="utf-8")
        found = split_file(deck, tmp, False, False)
        tmp.unlink()
        for cond, name, _ in inputs:
            found += split_file(deck, deck / f"{name}.tex", bool(cond), True)
        lines = [f"\\grundkapitel{'[ltnote]' if t else ''}{{{n}}}"
                 for n, t in found]
        sok.write_text(HEADER + "\n" + "\n".join(lines) + "\n",
                       encoding="utf-8")
        print(f"{rel}: {', '.join(n for n, _ in found)}")


if __name__ == "__main__":
    main()
