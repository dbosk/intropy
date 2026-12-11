.PHONY: all
# In this order: the student edition is checked against the export the
# teacher edition makes (check-xref, below).
all: bok-larare.pdf bok-xref.tex bok.pdf

# The decks the book binds, read from the \deck lines of book-body.tex, so
# there is one list: a \deck{<module>/<deck>}{...} line, or, when \deck has
# an optional argument over several lines, its closing ]{<module>/<deck>}.
# Paths from modules/.
DECKS:=		$(shell sed -n 's/^\(\\deck\|\]\){\([^}]*\)}.*/\2/p' \
		  book-body.tex)

DECK_DIRS=	$(addprefix ../modules/,${DECKS})

LATEXFLAGS+=	-shell-escape
# didactic decides from the previous pass whether a repeated citation gets
# a margin note of its own, and a decision can move the pages after it.
# Since didactic 2.11 (footnotereuse=compact by default) and marginfix
# anchoring notes by their place in the source, a clean build of the
# student edition took 7 pdflatex passes at 603 pages and a small edit 4;
# at 1110 pages (2026-11-16, #408) a clean build still had "Label(s) may
# have changed" after 10.  latexmk stops at five by default.  tex.mk's own
# command, with a higher limit.
PDFLATEX=	latexmk -pdf -use-make -8bit -e '$$max_repeat=30'

# The book outgrew pdfTeX's main memory (TeX Live's main_memory=5000000
# words): at 1110 pages the student edition used 4699211 words and the
# teacher edition stopped with "TeX capacity exceeded, sorry [main memory
# size=5000000]" (#408).  kpathsea reads these two from the environment
# at run time, so they add memory to the book's runs only, without
# rebuilding the format or changing anyone's texmf.cnf.  Exported, they
# are in the environment of latexmk and so of every pdflatex it starts.
export extra_mem_top=	3000000
export extra_mem_bot=	3000000
TEX_PYTHONTEX=	yes
# Mentipy decks (Algoritmiskt tänkande, Hello, World!, Repetition: kursens
# grunder) import mentipy in their PythonTeX code, and the system python3
# cannot (pipx isolates it), so PythonTeX runs in a virtualenv of the
# book's own, made on the first build.  --rerun=always: both editions
# share ltxobj.
MENTIPY_VENV=	$(CURDIR)/.venv
PYTHONTEXFLAGS=	--interpreter python:${MENTIPY_VENV}/bin/python3 --rerun=always

${MENTIPY_VENV}/bin/python3:
	mentipy init --venv ${MENTIPY_VENV}

# The recap deck imports ContextSnippet and file_snippet, which mentipy
# has since 0.13, and 0.14 shows the options before that context on the
# student's phone.  All three decks pass locale=, which 0.15 is the first
# to take (0.14 stops on it with a TypeError).  0.16 records the QR
# codes' paths relative to each deck's store, so a book built in a
# worktree no longer writes the worktree's absolute paths into the
# recap deck's committed mentipy.json.
# 0.17 links each PythonTeX run's questions instead of counting them,
# so rebuilding an unchanged deck leaves the store byte-identical.
# The rule above makes the
# venv only once, so a venv keeps the mentipy of its first build; a
# stamp named after the version upgrades it once.  The upgrade rebuilds
# the book and removes the PythonTeX output, which latexmk otherwise
# reruns only when the code changed.  Order-only on the venv: its
# timestamp must not trigger an upgrade.
MENTIPY_VERSION=	0.17
MENTIPY_STAMP=	${MENTIPY_VENV}/mentipy-${MENTIPY_VERSION}

${MENTIPY_STAMP}: | ${MENTIPY_VENV}/bin/python3
	${MENTIPY_VENV}/bin/python3 -m pip install 'mentipy>=${MENTIPY_VERSION}'
	${RM} ${TEX_OUTDIR}/*.pytxmcr
	touch $@

bok.pdf bok-larare.pdf: ${MENTIPY_STAMP}

# minted looks up its cache files with \IfFileExists, which under
# \subimport tries the deck's directory first.  With the decks' cache
# name, ltxobj/_minted, the book read a built deck's style and highlights:
# <MINTED> placeholders, or "grouping levels=255" on a clean build (#368).
# The book's cache is ltxobj/_minted-bok (preamble.tex).  The check: after
# a book build, the recorder's .fls lists no file read from a _minted/
# directory.  It means something only when some deck was built first:
#   make -C ../modules/recap/slides notes.pdf
#   rm -rf ltxobj && make bok-larare.pdf && make check-minted-cache
.PHONY: check-minted-cache
check-minted-cache:
	@fls="$(wildcard ltxobj/bok.fls ltxobj/bok-larare.fls)"; \
	  test -n "$$fls" || { echo "no ltxobj/bok*.fls: build the book first"; \
	    exit 1; }; \
	  if grep -H '^INPUT .*/_minted/' $$fls; then \
	    echo "the book read another document's minted cache"; exit 1; \
	  else echo "minted cache: only ltxobj/_minted-bok ($$fls)"; fi

# Each deck weaves its contents.tex and tangles its examples/ with its own
# Makefile, so the book reads exactly what the deck's notes read.
DECK_TEX=	$(addsuffix /contents.tex,${DECK_DIRS})
${DECK_TEX}: %/contents.tex: %/contents.nw
	${MAKE} -C $* contents.tex examples

# Force the decks' weave and tangle, e.g. after examples/ was removed.
.PHONY: decks
decks:
	$(foreach d,${DECK_DIRS},${MAKE} -C ${d} contents.tex examples &&) true

DECK_SRC=	$(foreach d,${DECK_DIRS},\
		  $(wildcard ${d}/*.tex ${d}/bilagor/*.tex \
		    ${d}/litteratursokning/*.tex ${d}/figs/*))
DECK_SRC:=	$(filter-out %/slides.tex %/notes.tex,${DECK_SRC})

# One bibliography for the book: tex.mk's ARCHIVE.bib merges each deck's
# ltnotes.bib into this one with bibtool (sorted, duplicate keys dropped).
# It appends to what is there, so start from an empty file, or an entry
# changed in a deck would lose to its old copy.  bibtool keeps one entry
# per key without looking at the others, so a key must mean the same in
# every deck: check_bib.py fails the merge when it does not.
DECK_BIBS=	$(addsuffix /ltnotes.bib,${DECK_DIRS})
# The shared method chapter's sources (modules/metodkapitel.bib).
DECK_BIBS+=	../modules/metodkapitel.bib
ltnotes.bib: ${DECK_BIBS} book-body.tex
	python3 check_bib.py book-body.tex
	${RM} $@
	${MAKE} merge-bib
.PHONY: merge-bib
merge-bib: ltnotes.bib(${DECK_BIBS})

# A label defined in two decks resolves to the wrong one in the book.
.PHONY: check-labels
check-labels: ${DECK_TEX}
	python3 check_labels.py book-body.tex

bok.pdf bok-larare.pdf: preamble.tex book-body.tex ltnotes.bib
bok.pdf bok-larare.pdf: ${DECK_TEX} ${DECK_SRC} | check-labels
# The method chapter every deck shares, and the cross-deck references.
bok.pdf bok-larare.pdf: ../modules/metodkapitel.tex ../modules/bokxref.sty
bok.pdf: bok.tex
bok-larare.pdf: bok-larare.tex


# The two volumes of each edition (author, 2026-11-18), cut from the
# typeset edition at the page \bokvolym{2} starts (split_volumes.py,
# which reads it from the edition's .aux); the full PDF stays.
VOLUMES=	bok-volym1.pdf bok-volym2.pdf
VOLUMES+=	bok-larare-volym1.pdf bok-larare-volym2.pdf
.PHONY: volumes
volumes: ${VOLUMES}
%-volym1.pdf %-volym2.pdf: %.pdf split_volumes.py
	python3 split_volumes.py $< ltxobj/$*.aux $*-volym1.pdf $*-volym2.pdf

# The labels the decks' standalone notes read (modules/bokxref.sty), so
# that a deck's notes carry the book's chapter numbers without a book
# build: exported from the teacher's edition, whose chapters are the
# student edition's plus the teacher-only ones at the end.  Committed.
# The export is made from ltxobj/bok-larare.aux, which is never a target
# of its own: tex.mk's pattern rules would build it with pdflatex in this
# directory, clobbering the PDF and leaving PythonTeX files behind.
bok-xref.tex: bok-larare.pdf export_xref.py
	python3 export_xref.py ltxobj/bok-larare.aux book-body.tex > $@.tmp \
	  || { ${RM} $@.tmp; exit 1; }
	python3 check_xref.py book-body.tex $@.tmp \
	  || { ${RM} $@.tmp; exit 1; }
	mv $@.tmp $@

# The export still fits the sources: no deck moved, no foundation chapter
# added or removed since the last book build, and every \xcref names a
# label some deck defines.  Needs no book build.
.PHONY: check-xref
check-xref: ${DECK_TEX}
	python3 check_xref.py book-body.tex bok-xref.tex

# Both editions are checked.  The student edition before it is built,
# against the committed export.  The teacher edition after it is built,
# when its export is checked before it replaces bok-xref.tex (above): a
# moved deck or a new foundation chapter makes the committed export stale
# until the teacher edition is rebuilt, so a check before that build
# would block the build that mends it.  In the book \xcref is \cref, so
# the teacher edition itself does not read the export.
bok.pdf: | check-xref

# make -j would build the two editions at once, but they share ltxobj/
# (the minted cache, PythonTeX's files), and the student edition is
# checked against the export the teacher edition writes.  So the targets
# here run one at a time even under -j.
.NOTPARALLEL:

.PHONY: clean
clean:
	${RM} bok.pdf bok-larare.pdf ltnotes.bib ${VOLUMES}

.PHONY: distclean
distclean: clean
	${RM} -r ltxobj ${MENTIPY_VENV}


INCLUDE_MAKEFILES=../makefiles
include ${INCLUDE_MAKEFILES}/tex.mk
