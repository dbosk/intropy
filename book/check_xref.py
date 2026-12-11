#!/usr/bin/env python3
"""Check that the exported book numbers (bok-xref.tex) still fit the sources.

A deck's standalone notes print the numbers the last book build exported
(export_xref.py, read by modules/bokxref.sty).  A deck added, moved or
removed in book-body.tex, a foundation chapter added, moved or removed in
a deck's sokprotokoll.tex, or a label renamed makes those numbers stale,
and no deck build notices.  This check needs no book build.  It fails on

- a deck whose chapter is missing from the export, or whose place among
  the decks differs from book-body.tex (a moved deck), and an exported
  deck the book no longer binds;
- foundation chapters that are not, in the export, the method chapter's
  successors in the order the sources give: deck by deck in book order,
  each deck's \\grundkapitel lines in order, the teacher-only ones
  (\\grundkapitel[ltnote]) after all the others (a new, moved or removed
  chapter);
- a foundation chapter whose label is not exported with that chapter's
  number (a renamed label);
- an \\xcref or \\xCref, in a deck or in the shared method chapter
  (modules/metodkapitel.tex), to a label no deck defines (an unknown
  label), or to another deck's label the export does not have yet;
- a section whose number the sources give differently from the export (a
  section added, removed or moved inside a chapter): it counts the
  \\section, \\subsection and \\subsubsection headings of each chapter
  as the teacher's edition sets them (the documentation chunks of a
  deck's contents.nw, without \\mode<presentation> and the false branch
  of \\ifbool{ltnote}), and numbers each sec: label by the heading
  before it.

The labels a deck defines come from its woven contents.tex
(check_labels.deck_labels), so the check fails when a deck's
contents.tex is older than its contents.nw; `make check-xref` weaves the
decks first, a direct run needs current weaves.

It does not number tables, figures or the didactic environments, and it
cannot see a chapter that is not a deck (a part added to the book from
elsewhere): those shifts show only after a book build, which
compare_numbers.py then holds against the decks' notes.

Usage: check_xref.py [book-body.tex] [bok-xref.tex]
"""
import pathlib
import re
import sys

import check_labels

EXPORTED = re.compile(r"^\\newlabel\{bok-([^}@]*)\}\{\{([^}]*)\}", re.M)
GRUND = re.compile(r"^\\bokxrefgrund\{([^}]*)\}\{([^}]*)\}\{([^}]*)\}",
                   re.M)
GRUNDKAPITEL = re.compile(r"\\grundkapitel\s*(\[[^\]]*\])?\s*\{([^}]*)\}")
XCREF = re.compile(r"\\x[cC]ref\{([^}]*)\}")
CHAPTER_LABEL = re.compile(
    r"\\chapter(?![a-zA-Z]).*?\\label\{([^}]*)\}", re.S)
METHOD_LABEL = "app:verifiera"


def foundation_chapters(deck_dir):
    """Return [(file, teacher_only)] from the deck's sokprotokoll.tex."""
    path = deck_dir / "sokprotokoll.tex"
    if not path.exists():
        return []
    text = check_labels.strip_comments(path.read_text(encoding="utf-8"))
    return [(name, bool(opt)) for opt, name in GRUNDKAPITEL.findall(text)]


def chapter_label(path):
    """Return the label of the chapter a foundation chapter file opens."""
    text = check_labels.strip_comments(path.read_text(encoding="utf-8"))
    m = CHAPTER_LABEL.search(text)
    return m.group(1) if m else None


def xcref_targets(deck_dir):
    """Return the labels the deck's \\xcref's name, with the file."""
    sources = [deck_dir / "contents.nw", deck_dir / "abstract.tex"]
    sources += sorted((deck_dir / "bilagor").glob("*.tex"))
    return file_xcref_targets(sources)


def file_xcref_targets(sources):
    """Return the labels the files' \\xcref's name, with the file."""
    targets = []
    for path in sources:
        if not path.exists():
            continue
        text = check_labels.strip_comments(path.read_text(encoding="utf-8"))
        for group in XCREF.findall(text):
            for label in group.split(","):
                targets.append((label.strip(), path.name))
    return targets


def source(deck, name):
    """Name a file that holds an \\xcref: a deck's file, or the method
    chapter."""
    return name if deck == name else f"{deck}/{name}"


def group_end(text, start):
    """Return the index after the brace group that opens at text[start]."""
    depth, i = 0, start
    while i < len(text):
        if text[i] == "\\":
            i += 2
            continue
        depth += (text[i] == "{") - (text[i] == "}")
        i += 1
        if depth == 0:
            return i
    raise ValueError("unbalanced braces")


MODE = re.compile(r"\\(?:mode|only)<presentation>\s*\{|"
                  r"\\ifbool\{ltnote\}\s*\{")


def teacher_text(text):
    """The text as the teacher's edition sets it: without
    \\mode<presentation>{...} and \\only<presentation>{...}, and with the
    true branch of \\ifbool{ltnote}{...}{...}."""
    out, i = [], 0
    while True:
        m = MODE.search(text, i)
        if not m:
            out.append(text[i:])
            return "".join(out)
        out.append(text[i:m.start()])
        j = group_end(text, m.end() - 1)
        if m.group(0).startswith("\\ifbool"):
            out.append(teacher_text(text[m.end():j - 1]))
            k = j
            while k < len(text) and text[k].isspace():
                k += 1
            if k < len(text) and text[k] == "{":
                j = group_end(text, k)
        i = j


def documentation(nw):
    """The documentation chunks of a noweb file, without the code it
    quotes ([[...]], \\mintinline) or holds (pycode, minted)."""
    out, code = [], False
    for line in nw.split("\n"):
        if re.match(r"^<<.*>>=\s*$", line):
            code = True
            continue
        if code and re.match(r"^@(\s|$)", line):
            code, line = False, line[1:]
        if not code:
            out.append(line)
    text = "\n".join(out)
    text = re.sub(r"\\begin\{(pycode|minted|pyfig|verbatim)\}.*?"
                  r"\\end\{\1\}", "", text, flags=re.S)
    text = re.sub(r"\[\[.*?\]\]", "", text)
    return re.sub(r"\\mintinline\{[^}]*\}(\{[^{}]*\}|\|[^|]*\||!.*?!)", "",
                  text)


HEADING = re.compile(r"\\(section|subsection|subsubsection)(\*?)\s*"
                     r"(?:\[[^\]]*\])?\s*\{|\\label\{(sec:[^}]*)\}")


def section_numbers(text, chapter):
    """Return {sec: label: number} as the headings of one chapter's text
    number them, the chapter being number chapter."""
    text = teacher_text(check_labels.strip_comments(text))
    count, level, found = [0, 0, 0], 0, {}
    for m in HEADING.finditer(text):
        if m.group(1):
            if m.group(2):
                continue
            level = ("section", "subsection",
                     "subsubsection").index(m.group(1)) + 1
            count[level - 1] += 1
            count[level:] = [0] * (3 - level)
        else:
            parts = [chapter] + [str(n) for n in count[:level]]
            found[m.group(3)] = ".".join(parts)
    return found


def main():
    body = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "book-body.tex")
    export = pathlib.Path(sys.argv[2] if len(sys.argv) > 2 else "bok-xref.tex")
    if not export.exists():
        print(f"{export}: missing; build the book to export its labels")
        return 1
    text = export.read_text(encoding="utf-8")
    numbers = dict(EXPORTED.findall(text))
    exported_grund = [(deck, name, int(number))
                      for deck, name, number in GRUND.findall(text)]
    decks = check_labels.DECK.findall(
        check_labels.strip_comments(body.read_text(encoding="utf-8")))
    modules = check_labels.modules_dir(body)
    stale = []

    # The decks' chapters, in book order.
    previous = None
    for deck in decks:
        chapter = numbers.get(f"book:{deck}")
        if chapter is None:
            stale.append(f"{deck}: not in the export (a new deck?)")
            continue
        if previous is not None and int(chapter) <= previous:
            stale.append(f"{deck}: exported as chapter {chapter}, "
                         f"before the deck preceding it (a moved deck?)")
        previous = int(chapter)
    for label in numbers:
        if label.startswith("book:") and label[5:] not in decks:
            stale.append(f"{label[5:]}: exported, but not in {body.name} "
                         "(a removed deck?)")

    # The foundation chapters: the method chapter's successors, in the
    # order the sources give.
    expected, last = [], []
    for deck in decks:
        for name, teacher_only in foundation_chapters(modules / deck):
            (last if teacher_only else expected).append((deck, name))
    expected += last
    method = numbers.get(METHOD_LABEL)
    if method is None:
        stale.append(f"{METHOD_LABEL}: the method chapter is not exported")
    else:
        got = [(deck, name) for deck, name, _ in
               sorted(exported_grund, key=lambda g: g[2])]
        want_numbers = list(range(int(method) + 1,
                                  int(method) + 1 + len(exported_grund)))
        if sorted(n for *_, n in exported_grund) != want_numbers:
            stale.append("the exported foundation chapters do not follow "
                         f"the method chapter ({method}) without gaps")
        for deck, name in expected:
            if (deck, name) not in got:
                stale.append(f"{deck}: bilagor/{name}.tex not in the "
                             "export (a new foundation chapter?)")
        for deck, name in got:
            if (deck, name) not in expected:
                stale.append(f"{deck}: bilagor/{name}.tex exported, but "
                             "not in its sokprotokoll.tex (a removed "
                             "chapter?)")
        # The same chapters in another order: a moved deck or chapter.
        common = [c for c in expected if c in got]
        for i, (want, have) in enumerate(
                zip(common, [c for c in got if c in expected])):
            if want != have:
                stale.append(f"the {i + 1}th foundation chapter: the "
                             f"sources give {'/'.join(want)}, the export "
                             f"{'/'.join(have)} (a moved chapter?)")
                break
    for deck, name, number in exported_grund:
        path = modules / deck / "bilagor" / f"{name}.tex"
        if not path.exists():
            continue
        label = chapter_label(path)
        if label is None:
            stale.append(f"{deck}: bilagor/{name}.tex has no chapter label")
        elif numbers.get(label) != str(number):
            stale.append(f"{deck}: {label} exported as "
                         f"{numbers.get(label)}, its chapter as {number} "
                         "(a renamed label?)")

    # The sections inside each chapter: numbered from the sources as the
    # export numbers them.
    grund_numbers = {(deck, name): str(number)
                     for deck, name, number in exported_grund}
    chapters = []
    for deck in decks:
        if f"book:{deck}" in numbers:
            chapters.append((modules / deck / "contents.nw",
                             numbers[f"book:{deck}"], True))
        for name, _ in foundation_chapters(modules / deck):
            if (deck, name) in grund_numbers:
                chapters.append((modules / deck / "bilagor" / f"{name}.tex",
                                 grund_numbers[deck, name], False))
    if method is not None:
        chapters.append((modules / "metodkapitel.tex", method, False))
    sections = 0
    for path, chapter, noweb in chapters:
        if not path.exists():
            continue
        text = path.read_text(encoding="utf-8")
        try:
            found = section_numbers(documentation(text) if noweb else text,
                                    chapter)
        except ValueError:
            stale.append(f"{path.relative_to(modules)}: cannot number its "
                         "sections (unbalanced braces)")
            continue
        sections += len(found)
        for label, number in found.items():
            if label in numbers and numbers[label] != number:
                stale.append(f"{path.relative_to(modules)}: {label} is "
                             f"section {number} in the sources, "
                             f"{numbers[label]} in the export (a moved "
                             "section?)")

    # Every \xcref names a label some deck defines, and one in another deck
    # is in the export.
    owners = {}
    for deck in decks:
        for label in check_labels.deck_labels(modules / deck):
            owners.setdefault(label, set()).add(deck)
    method_file = modules / "metodkapitel.tex"
    if method_file.exists():
        for label in check_labels.LABEL.findall(check_labels.strip_comments(
                method_file.read_text(encoding="utf-8"))):
            owners.setdefault(label, set()).add("metodkapitel.tex")
    unknown = 0
    referrers = [(deck, xcref_targets(modules / deck)) for deck in decks]
    referrers.append(("metodkapitel.tex",
                      file_xcref_targets([method_file])))
    for deck, targets in referrers:
        for label, where in targets:
            if label not in owners:
                stale.append(f"{source(deck, where)}: \\xcref to {label}, "
                             "which no deck defines (an unknown label)")
                unknown += 1
            elif deck not in owners[label] and label not in numbers:
                stale.append(f"{source(deck, where)}: \\xcref to {label} "
                             "(defined in "
                             f"{', '.join(sorted(owners[label]))}), "
                             "not in the export")

    for line in stale:
        print(line)
    print(f"{len(decks)} decks, {len(expected)} foundation chapters, "
          f"{sections} section labels, {len(stale)} problems "
          f"({unknown} unknown labels) in {export}")
    return 1 if stale else 0


if __name__ == "__main__":
    sys.exit(main())
