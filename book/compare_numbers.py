#!/usr/bin/env python3
"""Compare a deck's standalone numbers with the book's.

A deck's standalone notes carry the course book's numbers
(modules/bokxref.sty, from the export bok-xref.tex).  This check holds
them against a book build, two ways:

- labels: every label the deck's notes define (ltxobj/notes.aux) must
  have the number the book's .aux gives it: chapters, sections, tables,
  figures, the numbered didactic environments, ...;
- printed text: chapter by chapter (the deck's text chapter, the method
  chapter, the deck's foundation chapters), the numbers the PDF prints
  after "kapitel", "avsnitt", "tabell", "figur", "övningsuppgift" and the
  like, as pdftotext reads them, must be the same in the deck's notes as
  on the book's pages of that chapter: the headings and every \\cref and
  \\xcref, the latter to other decks' chapters included.

Compare with the edition the deck's notes match: the teacher's edition
(the decks' notes show the \\ltnote's).

Usage: compare_numbers.py <book aux> <book pdf> <deck dir> ...
       (deck dirs as modules/<module>/<deck>, each built: notes.pdf and
        ltxobj/notes.aux)
Exit status 1 if any deck differs, or defines a label the book lacks.
"""
import collections
import pathlib
import re
import subprocess
import sys

# Footnotes are numbered per chapter, and the book's chapter holds the
# deck's abstract, which the notes set before the chapter: a footnote's
# number may differ by the abstract's footnotes, and only within the PDF.
LAYOUT = re.compile(r"^fn:|footnote")
NEWLABEL = re.compile(r"\\newlabel\{([^}]*)\}\{\{([^}]*)\}\{([^}]*)\}")
SKIP = re.compile(r"(^bok-|@cref$|^thmt@@|^NW|^LT|^tab:sok-|^tab:hits|"
                  r"^sub@|^mentipy|^pytx)")
WORDS = (r"kapit(?:el|len|lets?)|avsnitt(?:et|en)?|tabell(?:en|erna)?|"
         r"figur(?:en|erna)?|övningsuppgift(?:en|erna)?|exempel|"
         r"definition(?:en)?|sats(?:en)?")
# A list of references is "4.1, 4.2 och 4.3" (a space after the comma: a
# footnote mark after a comma has none); a number followed by a letter is
# a noweb chunk's page tag ("tabellen 31c"), not a reference.
NUMBER = r"\d+(?:\.\d+)*(?![\d.]*[a-zåäö])"
REFERENCE = re.compile(
    rf"\b(?:{WORDS})\s+({NUMBER}(?:(?:,\s+|\s+och\s+|\s*[–-]\s*)"
    rf"{NUMBER})*)", re.I)


def labels(aux):
    """{label: (number, page)} of a .aux, internal labels left out."""
    found = {}
    text = pathlib.Path(aux).read_text(encoding="utf-8",
                                       errors="surrogateescape")
    for name, number, page in NEWLABEL.findall(text):
        if not SKIP.search(name):
            found[name] = (number, page)
    return found


def chapter_starts(aux):
    """{chapter label: start page}, and the sorted start pages of every
    chapter (from cleveref's [chapter] records)."""
    text = pathlib.Path(aux).read_text(encoding="utf-8",
                                       errors="surrogateescape")
    starts = {}
    # Only the chapters' own labels: the decks' text chapters (book:) and
    # the foundation chapters (app:).  A section's label set before its
    # \section, right after the heading, has the chapter's type too.
    for name, page in re.findall(
            r"\\newlabel\{([^}]*)@cref\}\{\{\[(?:chapter|appendix)\]"
            r"\[[^\]]*\]\[[^\]]*\][^}]*\}\{\[\d+\]\[(\d+)\]", text):
        if name.startswith(("book:", "app:")):
            starts[name] = int(page)
    return starts


def pdf_pages(pdf, first, last):
    # -raw: in the order of the content stream, so that a margin note is
    # not read into the lines of the body text beside it.
    out = subprocess.run(["pdftotext", "-raw", "-f", str(first),
                          "-l", str(last), str(pdf), "-"],
                         capture_output=True, text=True, check=True).stdout
    # A page's running head ("Kapitel 4. Funktioner 5") is not a
    # reference; a chapter's first page has none.  A long title may wrap
    # onto a second line, and the page number may follow without a space.
    head = re.compile(r"^(?:Kapitel|Bilaga) \S+\. [^\n]*?(?:\n[^\n]*?)? ?"
                      r"\d+\n")
    out = "\f".join(head.sub("", page) for page in out.split("\f"))
    out = re.sub(r"(\w)-\n(\w)", r"\1\2", out)
    # pdftotext sometimes runs a margin note into the body text
    # ("arguExempel 4.29"): split such words.
    # A footnote mark sticks to the next word ("5Kapitel 54").
    out = re.sub(r"([a-zåäö\d])([A-ZÅÄÖ])", r"\1 \2", out)
    return out


# How many parts each kind of number has: a chapter one, a section up to
# three (4.3.2), the numbered environments, tables and figures two
# (4.12).  A footnote mark printed right after a number ("15.21.2") is
# not part of it.
PARTS = {"kapit": 1, "avsni": 3}


def references(text):
    found = collections.Counter()
    for m in REFERENCE.finditer(text):
        # A long table's heading repeated on each page it runs over.
        if re.match(r"\s*\(forts\.\)", text[m.end():]):
            continue
        word = re.match(r"\w+", m.group(0)).group(0).lower()[:5]
        for number in re.findall(r"\d+(?:\.\d+)*", m.group(1)):
            number = ".".join(number.split(".")[:PARTS.get(word, 2)])
            found[f"{word} {number}"] += 1
    return found


def arabic_offset(pdf):
    """Physical page minus printed page for the PDF's arabic page numbers
    (the book's front matter is numbered in roman numerals), from the
    page labels pdftk reports; 0 without page labels."""
    out = subprocess.run(["pdftk", str(pdf), "dump_data_utf8"],
                         capture_output=True, text=True, check=True).stdout
    for block in out.split("PageLabelBegin")[1:]:
        if "DecimalArabicNumerals" in block:
            index = int(re.search(r"PageLabelNewIndex: (\d+)", block)[1])
            start = int(re.search(r"PageLabelStart: (\d+)", block)[1])
            return index - start
    return 0


def page_range(starts, label, last_page, offset):
    """Physical pages of the chapter that label opens: to the next one."""
    first = starts[label]
    later = sorted(p for p in set(starts.values()) if p > first)
    end = later[0] - 1 if later else last_page - offset
    return first + offset, end + offset


def pages(pdf):
    out = subprocess.run(["pdfinfo", str(pdf)], capture_output=True,
                         text=True, check=True).stdout
    return int(re.search(r"Pages:\s+(\d+)", out).group(1))


def main():
    book_aux, book_pdf = sys.argv[1], pathlib.Path(sys.argv[2])
    book = labels(book_aux)
    book_starts = chapter_starts(book_aux)
    book_last = pages(book_pdf)
    book_offset = arabic_offset(book_pdf)
    failed = 0
    for deck in sys.argv[3:]:
        deck = pathlib.Path(deck)
        aux = deck / "ltxobj" / "notes.aux"
        pdf = deck / "notes.pdf"
        own = labels(aux)
        wrong = [(n, num, book[n][0]) for n, (num, _) in own.items()
                 if n in book and book[n][0] != num
                 and not LAYOUT.search(n)]
        missing = sorted(n for n in own if n not in book)
        starts = chapter_starts(aux)
        last = pages(pdf)
        offset = arabic_offset(pdf)
        text_diff = []
        chapters = sorted(starts, key=starts.get)
        for label in chapters:
            if label not in book_starts:
                text_diff.append(f"  chapter {label}: not a chapter in "
                                 "the book")
                continue
            a = references(pdf_pages(pdf, *page_range(starts, label,
                                                       last, offset)))
            b = references(pdf_pages(book_pdf, *page_range(
                book_starts, label, book_last, book_offset)))
            if a != b:
                only_a = a - b
                only_b = b - a
                text_diff.append(
                    f"  chapter {label} ({own.get(label, ('?',))[0]}): "
                    f"standalone only {dict(only_a)}, "
                    f"book only {dict(only_b)}")
        same = len(own) - len(wrong) - len(missing)
        print(f"{deck}: {len(own)} labels, {same} as in the book, "
              f"{len(wrong)} different, {len(missing)} not in the book; "
              f"{len(chapters)} chapters compared in the text, "
              f"{len(text_diff)} differ")
        for name, num, want in sorted(wrong):
            print(f"  label {name}: {num} standalone, {want} in the book")
        if missing:
            print(f"  not in the book: {', '.join(missing[:12])}"
                  + (" ..." if len(missing) > 12 else ""))
        for line in text_diff:
            print(line)
        # A label the book lacks is a label renamed or added since the
        # book build: its number is not checked, so it fails too.
        failed += bool(wrong or text_diff or missing)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
