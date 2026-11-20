.PHONY: all
all: notes.pdf slides.pdf

LATEXFLAGS+=	-shell-escape
# The example programs' terminal sessions are run and embedded with
# PythonTeX (didactic's \runpython[transcript]), so code and output cannot
# drift apart.
TEX_PYTHONTEX=	yes
# The two jobs share ltxobj, so the second job would otherwise reuse the
# first job's PythonTeX cache.
PYTHONTEXFLAGS=	--interpreter python:python3 --rerun=always

# The deck is a literate program: contents.nw is the single source.
# contents.tex is woven from it and the example programs are tangled from
# it (the examples/ directory is all generated files).  noweb.mk provides
# the weave (tominted, which finds its bundled Pygments lexer itself) and
# the tangle rules.

# noweb.mk knows tangle rules only for some suffixes; declare any others
# this deck uses before including it.  (default_tangling gives each of
# them empty NOTANGLEFLAGS, which is what a teaching example wants.)
# autolang infers the minted lexer from the chunk name.
# NOWEB_SUFFIXES+=	.s .js .lean

# Teaching examples must match the slides byte for byte: no #line
# directives in the tangled sources.  Add one line per compiled language
# the deck shows.
# NOTANGLEFLAGS.c=
# NOTANGLEFLAGS.cpp=
# NOTANGLEFLAGS.hs=

SRC+=		preamble.tex
SRC+=		abstract.tex contents.tex
SRC+=		sokprotokoll.tex $(wildcard bilagor/*.tex)
# The method chapter every deck shares, and the course book's numbers
# (bokxref.sty): a new export from the book, or one that appears where
# there was none, rebuilds the notes.
SRC+=		metodkapitel.tex bokxref.sty metodkapitel.bib
SRC+=		$(wildcard ../../../book/bok-xref.tex)
# The appendices \input the generated hit-list tables; a regenerated table
# must trigger a rebuild even when no .tex source changed.
SRC+=		$(wildcard litteratursokning/*-full.tex)
SRC+=		ltnotes.bib

# One line per tangled example program.  Recaps re-display these files
# with \inputminted, so they must be built before the PDFs.
EXAMPLES+=	examples/walk.py
EXAMPLES+=	examples/dance.py
EXAMPLES+=	examples/dishes.py
EXAMPLES+=	examples/dishes-nested.py
EXAMPLES+=	examples/dance-step.py
EXAMPLES+=	examples/wash-step.py
EXAMPLES+=	examples/tiles.py
EXAMPLES+=	examples/rounding.py
EXAMPLES+=	examples/house-chores.py
EXAMPLES+=	examples/house-chores-fixed.py
EXAMPLES+=	examples/bmi.py
EXAMPLES+=	examples/bmi-units.py

# The tile figures live with the module, not with the deck: they are the
# course's own drawings and the retired markdown tutorial linked to the
# same files.  Listed here so a redrawn tile rebuilds the PDFs.
FIGS+=		../fig/kakel1.png
FIGS+=		../fig/kakel2.png
FIGS+=		../fig/kakel3.png

# noweb names every chunk label after the woven file (NW<hash of name>-...),
# and every deck's source is called contents.nw, so in the course book
# (book/), which binds the decks into one document, all decks would get
# the same labels.  Weave the file under its path from modules/ instead:
# it is the same file, but the name, and so the labels, are the deck's own.
NOWEB_NAME=	../../$(notdir $(abspath ..))/$(notdir ${CURDIR})/contents.nw
contents.tex: contents.nw
	noweave ${NOWEAVEFLAGS.tex} ${NOWEB_NAME} > $@

# The generic %.py: %.nw pattern does not match across the examples/
# directory boundary, so spell out one rule per suffix.
examples/%.py: contents.nw
	@mkdir -p ${@D}
	${NOTANGLE.py}

.PHONY: examples
examples: ${EXAMPLES}

# The programs a task hands the student to run, read or build on are
# committed, because the tutorial's Canvas page (../tutorial.md) links
# them for download.  check-committed tangles each one afresh, formats it
# as the tangle rule does, and compares it with the committed copy, so a
# copy left stale by a change to contents.nw is caught.
COMMITTED+=	examples/walk.py
COMMITTED+=	examples/house-chores.py

.PHONY: check-committed
check-committed:
	@status=0; for f in ${COMMITTED}; do \
	  notangle -R"[[$$(basename $$f)]]" contents.nw | \
	    black -q --stdin-filename $$f - | \
	    diff -u $$f - || { echo "$$f: stale" >&2; status=1; }; \
	done; exit $$status

notes.pdf: notes.tex
slides.pdf: slides.tex

notes.pdf slides.pdf: ${SRC} ${EXAMPLES} ${FIGS}


.PHONY: clean
clean:
	${RM} notes.pdf slides.pdf
	${RM} contents.tex
	${RM} $(filter-out ${COMMITTED},${EXAMPLES})


# PROJECT: adjust the relative path to the shared makefiles submodule.
INCLUDE_MAKEFILES=../../../makefiles
include ${INCLUDE_MAKEFILES}/tex.mk
include ${INCLUDE_MAKEFILES}/noweb.mk
