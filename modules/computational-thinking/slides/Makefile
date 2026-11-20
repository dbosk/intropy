.PHONY: all
all: notes.pdf slides.pdf

LATEXFLAGS+=	-shell-escape
# The assembled program's output is executed and embedded with PythonTeX.
TEX_PYTHONTEX=	yes
# Both jobs share ltxobj, so the second job would otherwise reuse the
# first job's cache and renumber its transcripts.
# The exercises' poll questions are rendered by Mentipy from PythonTeX,
# and `import mentipy` fails in the system python3 (pipx isolates the
# CLI), so PythonTeX runs in a deck-local virtualenv.  mentipy init
# creates it (and installs mentipy into it) on the first build.
MENTIPY_VENV=	$(CURDIR)/.venv
PYTHONTEXFLAGS=	--interpreter python:${MENTIPY_VENV}/bin/python3 --rerun=always

${MENTIPY_VENV}/bin/python3:
	mentipy init --venv ${MENTIPY_VENV}

# The rule above makes the venv only once, so a venv keeps the mentipy
# of its first build; a stamp named after the version the deck is built
# with upgrades it once.  The deck depends on the stamp, so an upgrade
# also rebuilds it, and the PythonTeX output goes with the upgrade:
# latexmk reruns PythonTeX only when that output is missing or the code
# changed, and another mentipy may typeset the questions differently.
# 0.15 is the first to take locale=, which makes the labels Swedish.
# 0.16 records the QR codes' paths relative to the store, so a build
# in another checkout (a worktree) no longer writes that checkout's
# absolute paths into the store.
# 0.17 links each PythonTeX run's questions instead of counting them,
# so rebuilding an unchanged deck leaves the store byte-identical.
MENTIPY_VERSION=	0.17
MENTIPY_STAMP=	${MENTIPY_VENV}/mentipy-${MENTIPY_VERSION}

# Order-only on the venv: the venv must exist before the upgrade, but its
# timestamp must not trigger one.
${MENTIPY_STAMP}: | ${MENTIPY_VENV}/bin/python3
	${MENTIPY_VENV}/bin/python3 -m pip install 'mentipy>=${MENTIPY_VERSION}'
	${RM} ${TEX_OUTDIR}/*.pytxmcr
	touch $@

notes.pdf slides.pdf: ${MENTIPY_STAMP}

# mentipy serve rewrites the QR images and their .pdf_tex sidecars (the
# address under each QR code) when the poll's address changes, so a
# rebuilt slide deck must follow them.  The wildcard is empty until the
# first build has written them, which is fine: that build makes them.
notes.pdf slides.pdf: $(wildcard mentipy-obj/Q-*.pdf_tex)

# The deck is a literate program: contents.nw is the single source.
# contents.tex is woven from it and the example program is tangled from
# it.  See modules/CLAUDE.md for the pattern.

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

EXAMPLES+=	examples/pannkakor.py
# The dishwashing pseudocode is tangled too, so the notes can show the
# fully assembled algorithm (\inputminted) next to its refined form.  The
# root chunks carry no filename, so the generic [[...]] rule cannot apply.
EXAMPLES+=	examples/handdisk.txt examples/handdisk-funktion.txt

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

examples/handdisk.txt: contents.nw
	@mkdir -p ${@D}
	notangle -R'diska allt' $< > $@

examples/handdisk-funktion.txt: contents.nw
	@mkdir -p ${@D}
	notangle -R'diska allt, med funktion' $< > $@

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
