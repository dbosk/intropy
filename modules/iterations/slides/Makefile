.PHONY: all
all: notes.pdf slides.pdf

LATEXFLAGS+=	-shell-escape
# The example programs are run and their output embedded with PythonTeX.
TEX_PYTHONTEX=	yes
# notes and slides share one output directory, so they share PythonTeX's
# cache (ltxobj/pythontex_data.pkl).  Without --rerun=always the second job
# built finds everything cached, writes no <job>.pytxmcr, and latexmk's
# custom dependency then fails with "did not make the destination" on every
# subsequent run.  The programs are tiny, so rerunning them is cheap.
PYTHONTEXFLAGS=	--interpreter python:python3 --rerun=always

# The deck is a literate program: contents.nw is the single source.
# contents.tex is woven from it and every example program is tangled
# from it, so examples/ is entirely generated.  See modules/CLAUDE.md
# for the pattern.

SRC+=		preamble.tex
SRC+=		abstract.tex contents.tex
SRC+=		sokprotokoll.tex $(wildcard bilagor/*.tex)
# The method chapter every deck shares, and the course book's numbers
# (bokxref.sty): a new export from the book, or one that appears where
# there was none, rebuilds the notes.
SRC+=		metodkapitel.tex bokxref.sty metodkapitel.bib
SRC+=		$(wildcard ../../../book/bok-xref.tex)
# The appendix \inputs the generated hit-list tables; a regenerated
# table must trigger a rebuild even when no .tex source changed.
SRC+=		$(wildcard litteratursokning/*-full.tex)
SRC+=		ltnotes.bib

EXAMPLES+=	examples/hej.py
EXAMPLES+=	examples/hej_while.py
EXAMPLES+=	examples/hej_rekursion.py
EXAMPLES+=	examples/hej_rekursion2.py
EXAMPLES+=	examples/loop1.py
EXAMPLES+=	examples/loop2.py
EXAMPLES+=	examples/loop_range.py
EXAMPLES+=	examples/loop_strang.py
EXAMPLES+=	examples/hundra.py
EXAMPLES+=	examples/streck1.py
EXAMPLES+=	examples/streck2.py
EXAMPLES+=	examples/multtable.py
EXAMPLES+=	examples/rakna.py
EXAMPLES+=	examples/rakna_valross.py
EXAMPLES+=	examples/fakultet.py
EXAMPLES+=	examples/siffersumma.py
EXAMPLES+=	examples/fraga_rekursivt.py
EXAMPLES+=	examples/fraga_tal.py
EXAMPLES+=	examples/guess.py

# noweb names every chunk label after the woven file (NW<hash of name>-...),
# and every deck's source is called contents.nw, so in the course book
# (book/), which binds the decks into one document, all decks would get
# the same labels.  Weave the file under its path from modules/ instead:
# it is the same file, but the name, and so the labels, are the deck's own.
NOWEB_NAME=	../../$(notdir $(abspath ..))/$(notdir ${CURDIR})/contents.nw
contents.tex: contents.nw
	noweave ${NOWEAVEFLAGS.tex} ${NOWEB_NAME} > $@

# The generic %.py: %.nw pattern rule does not match across the
# examples/ directory boundary, so the tangle rule is spelled out.
examples/%.py: contents.nw
	@mkdir -p ${@D}
	${NOTANGLE.py}

.PHONY: examples
examples: ${EXAMPLES}

notes.pdf: notes.tex
slides.pdf: slides.tex

notes.pdf slides.pdf: ${SRC} ${EXAMPLES}


.PHONY: clean
clean:
	${RM} notes.pdf slides.pdf
	${RM} contents.tex noweb_lexer.py
	${RM} ${EXAMPLES}


INCLUDE_MAKEFILES=../../../makefiles
include ${INCLUDE_MAKEFILES}/tex.mk
include ${INCLUDE_MAKEFILES}/noweb.mk
