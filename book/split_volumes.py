#!/usr/bin/env python3
"""Cut a typeset edition of the book into its two volumes.

The book is one document; \\bokvolym{2}{...} (preamble.tex) starts volume
2 with a title page and the volume's table of contents, and records the
physical page it starts on in the .aux: \\bokvolymsida{2}{<page>}.  This
script cuts the PDF there with pdftk, keeps each volume's bookmarks
(moved to the volume's own pages) and its page labels, so that a viewer
shows the book's page numbers, which continue into volume 2.  A link
from one volume into the other stays in the PDF as an annotation without
a destination (a viewer says "Bad annotation destination" and the link
does nothing): pdftk cannot remove annotations, and no PDF library for
it (pikepdf, pypdf) is installed here (intropy#418).  The full PDF keeps
every link.  Volume 1 keeps the book's table of contents, which lists
volume 2 too; volume 2 should carry it as well (intropy#417).

Usage: split_volumes.py <edition.pdf> <edition.aux> <volume1.pdf> <volume2.pdf>
"""
import re
import subprocess
import sys


def pdftk(*args, stdin=None):
    return subprocess.run(["pdftk", *args], input=stdin, capture_output=True,
                          text=True, check=True).stdout


def records(info, name):
    """The info's records of one kind (Bookmark, PageLabel) as dicts."""
    out = []
    for block in info.split(f"{name}Begin\n")[1:]:
        record = {}
        for line in block.split("\n"):
            m = re.match(rf"({name}\w+): (.*)", line)
            if not m:
                break
            record[m.group(1)] = m.group(2)
        out.append(record)
    return out


def write_records(name, recs):
    lines = []
    for rec in recs:
        lines.append(f"{name}Begin")
        lines += [f"{k}: {v}" for k, v in rec.items()]
    return "\n".join(lines) + "\n"


def main():
    pdf, aux, first, second = sys.argv[1:5]
    with open(aux, encoding="utf-8", errors="surrogateescape") as f:
        m = re.search(r"\\bokvolymsida\{2\}\{(\d+)\}", f.read())
    if not m:
        sys.exit(f"{aux}: no \\bokvolymsida{{2}}: is \\bokvolym in the book?")
    start = int(m.group(1))
    info = pdftk(pdf, "dump_data_utf8")
    pages = int(re.search(r"NumberOfPages: (\d+)", info).group(1))
    bookmarks = records(info, "Bookmark")
    labels = records(info, "PageLabel")

    # The printed number of the cut page, from the arabic page labels.
    arabic = [l for l in labels
              if l.get("PageLabelNumStyle") == "DecimalArabicNumerals"
              and int(l["PageLabelNewIndex"]) <= start]
    if not arabic:
        sys.exit(f"{pdf}: no arabic page numbers before page {start}")
    last = max(arabic, key=lambda l: int(l["PageLabelNewIndex"]))
    printed = (int(last["PageLabelStart"]) + start
               - int(last["PageLabelNewIndex"]))

    volumes = [(first, 1, start - 1), (second, start, pages)]
    for out, lo, hi in volumes:
        tmp = out + ".tmp"
        pdftk(pdf, "cat", f"{lo}-{hi}", "output", tmp)
        marks = []
        for b in bookmarks:
            page = int(b["BookmarkPageNumber"])
            if lo <= page <= hi:
                b = dict(b, BookmarkPageNumber=str(page - lo + 1))
                marks.append(b)
        if lo == 1:
            pagelabels = [l for l in labels
                          if int(l["PageLabelNewIndex"]) < start]
        else:
            pagelabels = [{"PageLabelNewIndex": "1",
                           "PageLabelStart": str(printed),
                           "PageLabelNumStyle": "DecimalArabicNumerals"}]
        update = write_records("Bookmark", marks) + \
            write_records("PageLabel", pagelabels)
        pdftk(tmp, "update_info_utf8", "-", "output", out, stdin=update)
        subprocess.run(["rm", "-f", tmp], check=True)
        print(f"{out}: pages {lo}-{hi} of {pdf}, {len(marks)} bookmarks")


if __name__ == "__main__":
    main()
