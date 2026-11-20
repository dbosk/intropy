.PHONY: all
all: notes.pdf slides.pdf

LATEXFLAGS+=	-shell-escape
# The example programs are run and their real terminal sessions (the
# FileNotFoundError traceback included) embedded with PythonTeX, so a
# shown output cannot drift from the program that produces it.
TEX_PYTHONTEX=	yes
# Both jobs share ltxobj, so PythonTeX would otherwise reuse the first
# job's cache for the second one.
PYTHONTEXFLAGS=	--interpreter python:python3 --rerun=always

# The deck is a literate program: contents.nw is the single source.
# contents.tex is woven from it and the example programs are tangled
# from it.  Only the tangled files under examples/ are generated: the
# SCB data files and the two SCB programs under examples/scb/ are
# committed inputs for the SCB activity, and examples/Makefile cleans
# the files the example programs write.  noweb.mk provides the weave
# (tominted, which finds its own bundled Pygments lexer, so no
# noweb_lexer.py copy is needed here) and the tangle rules.  See
# modules/CLAUDE.md for the pattern.

SRC+=		preamble.tex
SRC+=		abstract.tex contents.tex
SRC+=		sokprotokoll.tex $(wildcard bilagor/*.tex)
# The method chapter every deck shares, and the course book's numbers
# (bokxref.sty): a new export from the book, or one that appears where
# there was none, rebuilds the notes.
SRC+=		metodkapitel.tex bokxref.sty metodkapitel.bib
SRC+=		$(wildcard ../../../book/bok-xref.tex)
SRC+=		$(wildcard litteratursokning/*-full.tex)
SRC+=		ltnotes.bib
SRC+=		$(wildcard figs/*.png)

EXAMPLES+=	examples/open_close.py
EXAMPLES+=	examples/tal.txt
EXAMPLES+=	examples/ask_for_file.py
EXAMPLES+=	examples/text.txt
EXAMPLES+=	examples/close1.py
EXAMPLES+=	examples/close2.py
EXAMPLES+=	examples/write_text.py
EXAMPLES+=	examples/read_all.py
EXAMPLES+=	examples/write_read.py
EXAMPLES+=	examples/read_lines1.py
EXAMPLES+=	examples/read_lines.py
EXAMPLES+=	examples/write_append.py
EXAMPLES+=	examples/bytes_as_text.py
EXAMPLES+=	examples/value.py
EXAMPLES+=	examples/xy.py
EXAMPLES+=	examples/xy_csv.py
EXAMPLES+=	examples/contacts_lines.py
EXAMPLES+=	examples/name_search.py
EXAMPLES+=	examples/contacts_csv.py
EXAMPLES+=	examples/contacts_json.py

# noweb names every chunk label after the woven file (NW<hash of name>-...),
# and every deck's source is called contents.nw, so in the course book
# (book/), which binds the decks into one document, all decks would get
# the same labels.  Weave the file under its path from modules/ instead:
# it is the same file, but the name, and so the labels, are the deck's own.
NOWEB_NAME=	../../$(notdir $(abspath ..))/$(notdir ${CURDIR})/contents.nw
contents.tex: contents.nw
	noweave ${NOWEAVEFLAGS.tex} ${NOWEB_NAME} > $@

examples/%.py: contents.nw
	@mkdir -p ${@D}
	${NOTANGLE.py}

# The one-line data files the open/close examples read are tangled too,
# so the transcripts in the notes read exactly the files the slides show.
examples/tal.txt: contents.nw
	@mkdir -p ${@D}
	notangle -R'[[tal.txt]]' $< > $@

examples/text.txt: contents.nw
	@mkdir -p ${@D}
	notangle -R'[[text.txt]]' $< > $@

.PHONY: examples
examples: ${EXAMPLES}

notes.pdf: notes.tex
slides.pdf: slides.tex

notes.pdf slides.pdf: ${SRC} ${EXAMPLES}


.PHONY: clean
clean:
	${RM} notes.pdf slides.pdf
	${RM} contents.tex
	${RM} ${EXAMPLES}
	${MAKE} -C examples clean


INCLUDE_MAKEFILES=../../../makefiles
include ${INCLUDE_MAKEFILES}/tex.mk
include ${INCLUDE_MAKEFILES}/noweb.mk
