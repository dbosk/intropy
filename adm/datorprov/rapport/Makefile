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
SRC+=		sokprotokoll.tex
# The appendices \input the generated hit-list tables; a regenerated table
# must trigger a rebuild even when no .tex source changed.
SRC+=		$(wildcard litteratursokning/*-full.tex)
SRC+=		ltnotes.bib
# The three example exams, typeset from their Canvas exports.
SRC+=		$(wildcard exempelprov/*.tex)
# The tables of the study of who passed, copied from the analysis's output.
SRC+=		$(wildcard patterns/*.tex)

# One line per tangled example program.  Recaps re-display these files
# with \inputminted, so they must be built before the PDFs.
EXAMPLES+=	examples/vowels.py
EXAMPLES+=	examples/parsons.py
EXAMPLES+=	examples/before.py
EXAMPLES+=	examples/after.py
EXAMPLES+=	examples/show_draw.py
EXAMPLES+=	examples/guess.py
EXAMPLES+=	examples/versions.py
EXAMPLES+=	examples/pair.py
EXAMPLES+=	examples/recount.py
# The real before-and-after pair shows two items of the public practice
# exams; their code is cut from the typeset exams of Appendix G, so the
# frame and the run show exactly the text printed there.
EXAMPLES+=	examples/ep1-q6.txt
EXAMPLES+=	examples/ep3-q4.txt

# The draw example runs the real drawing program, tangled from ../dra.nw,
# on the invented exam in draw/ (tracked inputs, invented for the report).
DRAW+=		../dra.py
DRAW+=		draw/template.json
DRAW+=		$(wildcard draw/banks/*.json)

../dra.py: ../dra.nw
	${MAKE} -C .. dra.py

contents.tex: contents.nw

# The generic %.py: %.nw pattern does not match across the examples/
# directory boundary, so spell out one rule per suffix.
examples/%.py: contents.nw
	@mkdir -p ${@D}
	${NOTANGLE.py}

# The code block of the question labelled LABEL, from the line after its
# \begin{minted} to the line before its \end{minted}.
CODE_OF=	awk -v label='$(1)' 'index($$0, "\\label{" label "}") {f = 1} \
		f && index($$0, "\\end{minted}") {exit} f && p {print} \
		f && index($$0, "\\begin{minted}") {p = 1}'

examples/ep1-q6.txt: exempelprov/exempelprov1.tex
	@mkdir -p ${@D}
	$(call CODE_OF,ep1:q6) $< > $@

examples/ep3-q4.txt: exempelprov/exempelprov3.tex
	@mkdir -p ${@D}
	$(call CODE_OF,ep3:q4) $< > $@

.PHONY: examples
examples: ${EXAMPLES}

notes.pdf: notes.tex
slides.pdf: slides.tex

notes.pdf slides.pdf: ${SRC} ${EXAMPLES} ${DRAW}


.PHONY: clean
clean:
	${RM} notes.pdf slides.pdf
	${RM} contents.tex
	${RM} ${EXAMPLES}


INCLUDE_MAKEFILES=../../../makefiles
include ${INCLUDE_MAKEFILES}/tex.mk
include ${INCLUDE_MAKEFILES}/noweb.mk
