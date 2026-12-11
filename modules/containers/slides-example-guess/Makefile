.PHONY: all
all: notes.pdf slides.pdf

LATEXFLAGS+=	-shell-escape
# The example program is run and its output embedded with PythonTeX.
TEX_PYTHONTEX=	yes
# notes and slides share one output directory, so they share PythonTeX's
# cache (ltxobj/pythontex_data.pkl).  Without --rerun=always the second job
# built finds everything cached, writes no <job>.pytxmcr, and latexmk's
# custom dependency then fails with "did not make the destination" on every
# subsequent run.  The programs are tiny, so rerunning them is cheap.
PYTHONTEXFLAGS=	--interpreter python:python3 --rerun=always

# The deck is a literate program: contents.nw is the single source.
# contents.tex is woven from it and the example program is tangled from
# it (the examples/ directory is all generated files).  See
# modules/CLAUDE.md for the pattern.

SRC+=		preamble.tex
SRC+=		abstract.tex contents.tex
SRC+=		sokprotokoll.tex $(wildcard bilagor/*.tex)
# The method chapter every deck shares, and the course book's numbers
# (bokxref.sty): a new export from the book, or one that appears where
# there was none, rebuilds the notes.
SRC+=		metodkapitel.tex bokxref.sty metodkapitel.bib
SRC+=		$(wildcard ../../../book/bok-xref.tex)
SRC+=		ltnotes.bib

EXAMPLES+=	examples/guess.py
EXAMPLES+=	examples/gissning.py
EXAMPLES+=	examples/slump.py
# The transcript is produced by feeding the program this file, with a
# fixed seed, so the run in the notes is exactly reproducible.
EXAMPLES+=	examples/guess.in

# noweb names every chunk label after the woven file (NW<hash of name>-...),
# and every deck's source is called contents.nw, so in the course book
# (book/), which binds the decks into one document, all decks would get
# the same labels.  Weave the file under its path from modules/ instead:
# it is the same file, but the name, and so the labels, are the deck's own.
NOWEB_NAME=	../../$(notdir $(abspath ..))/$(notdir ${CURDIR})/contents.nw
contents.tex: contents.nw
	noweave ${NOWEAVEFLAGS.tex} ${NOWEB_NAME} > $@

# The generic %.py: %.nw pattern does not match across the examples/
# directory boundary, so the rule is spelled out here.
examples/%.py: contents.nw
	@mkdir -p ${@D}
	${NOTANGLE.py}

# .in is not one of noweb.mk's suffixes, and the file must not be piped
# through black.
examples/guess.in: contents.nw
	@mkdir -p ${@D}
	notangle -R'[[guess.in]]' $< > $@

# guess.py imports input_int from typed_input.py, which is written in the
# lecture Moduler och paket; build it there and copy it here.  The copy is
# generated, like everything in examples/, and is never re-tangled here.
examples/typed_input.py: ../../packages/slides/contents.nw
	$(MAKE) -C $(<D) examples/typed_input.py
	@mkdir -p ${@D}
	cp $(<D)/examples/typed_input.py $@
EXAMPLES+=	examples/typed_input.py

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


INCLUDE_MAKEFILES=../../../makefiles
include ${INCLUDE_MAKEFILES}/tex.mk
include ${INCLUDE_MAKEFILES}/noweb.mk
