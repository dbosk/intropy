.PHONY: all
all: notes.pdf slides.pdf

LATEXFLAGS+=	-shell-escape
# The example programs are executed and their output embedded with
# PythonTeX, so the code shown and the output shown cannot drift apart.
TEX_PYTHONTEX=	yes
PYTHONTEXFLAGS=	--interpreter python:python3 --rerun=always

# The deck is a literate program: contents.nw is the single source.
# contents.tex is woven from it and every example program is tangled from
# it, so examples/ is entirely generated.  See modules/CLAUDE.md.

SRC+=		preamble.tex
SRC+=		abstract.tex contents.tex
SRC+=		sokprotokoll.tex $(wildcard bilagor/*.tex)
# The method chapter every deck shares, and the course book's numbers
# (bokxref.sty): a new export from the book, or one that appears where
# there was none, rebuilds the notes.
SRC+=		metodkapitel.tex bokxref.sty metodkapitel.bib
SRC+=		$(wildcard ../../../book/bok-xref.tex)
# The appendix \inputs the generated hit-list table; a regenerated table
# must trigger a rebuild even when no .tex source changed.
SRC+=		$(wildcard litteratursokning/*.tex)
SRC+=		ltnotes.bib

EXAMPLES+=	examples/age-repeat.py examples/age-funcs.py
EXAMPLES+=	examples/add.py
EXAMPLES+=	examples/sum-variable.py examples/sum-function.py
EXAMPLES+=	examples/greet1.py examples/greet2.py examples/greet3.py
EXAMPLES+=	examples/return1.py examples/return2.py
EXAMPLES+=	examples/return3.py examples/return4.py
EXAMPLES+=	examples/report1.py examples/report2.py
EXAMPLES+=	examples/degrees.py
EXAMPLES+=	examples/degrees-help.py examples/degrees-comments.py
EXAMPLES+=	examples/welcome.py
EXAMPLES+=	examples/scope-same-names.py examples/scope-other-names.py
EXAMPLES+=	examples/welcome1.py examples/welcome2.py
EXAMPLES+=	examples/hello.py examples/hello-default.py
EXAMPLES+=	examples/hello-keyword.py
EXAMPLES+=	examples/linear.py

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
