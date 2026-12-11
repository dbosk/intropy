# Module slide decks

**Load the `didactic-decks` skill before touching a deck**, and its
`references/house-style-sv.md`: every deck here is in Swedish. That skill
holds everything about how a deck is built, authored and checked; the
pedagogy lives in `try-first-tell-later`, `variation-theory` and
`didactic-notes`, the citations and appendices in `backing-claims`, the
review loop in `remarkable` and `worktree-subagents`. This file holds only
what is true of this course. Before writing a new rule here, ask: would it
hold in another course too? Then it belongs in a skill, not here. A rule
in two places is a defect.

## The decks

Each module has one or more deck directories (`slides*/`) building
`slides.pdf` and `notes.pdf` from one `contents.nw`. The model deck is
`computational-thinking/slides` (tracking issue #269); `helloworld/slides`
is the build template the skill's `assets/deck-template/` was copied from
(re-sync the template when its wiring changes). `modules/Makefile`
excludes functions, scipy and debug from the course-wide build (and
`recap/gallery`, the picture gallery, which `recap/Makefile` leaves out).
Three decks still lack a backed-claim chapter: `containers/slides-lists`,
`slides-tuples` and `slides-dicts` — run the claim audit there in their
next rounds.

The course book (`book/`) binds the decks (skill `didactic-decks`,
`references/book-binding.md`). Its last part, *Den vetenskapliga
grunden*, holds the shared method chapter (`modules/metodkapitel.tex`)
and one foundation chapter per backed claim (a deck's
`bilagor/<name>.tex`, listed in its `sokprotokoll.tex`); each deck's
claims table and *Fortsatt arbete* close its own text chapter, in a
section "Svaren, med förbehåll" (author, 2026-11-18). Volume 2 starts at
that part (`\bokvolym` in `book-body.tex`). A deck's notes print the
book's numbers from `book/bok-xref.tex`: after a book build that moves a
number, commit the new export (`make -C book bok-xref.tex`, which checks
it with `check_xref.py` before it replaces the committed one) and run
`make -C book check-xref`; the student edition runs that check before
it builds, so build the teacher edition and its export first (`make -C
book`). `modules/bokxref.sty`, which every deck and the book load, needs
the `refcount` package (`\getrefnumber`, for the exported numbers); a
TeX installation without it fails every deck's notes.

Canonical deck titles, used when one deck names another in prose (a
pointer to another deck's chapter or section is not prose: it follows
`didactic-decks/references/house-style-sv.md`, "The appendix pointer";
the four week-44 decks
that are no longer lectured --- *Behållare: Mängder, stackar och köer*,
*Behållare: Ett gissningsspel*, *Operatoröverlagring*, *Praktiska
tillämpningar av klasser* --- are "anteckningarna \emph{X}" instead,
author 2026-10-10: "Yes, please say anteckningarna"): *Algoritmiskt
tänkande*;
*Hello, World!*; *Variabler och utskrifter*; *Funktioner*; *Inmatning och
felhantering*; *Villkor och styrstrukturer*; *Upprepningar*; *Behållare:
Listor*, *Behållare: Tupler*; *Moduler och paket*; *Behållare:
Uppslagslistor*; *Klasser och objekt*; *Behållare: Mängder, stackar och
köer*, *Behållare: Ett gissningsspel*; *Operatoröverlagring*; *Praktiska
tillämpningar av klasser*; *Arbeta med filer*; *Grafiska
användargränssnitt*; *Repetition: kursens grunder* (`recap/slides`, the
whole course with one running example, a bank). The tutorial decks
(`modules/<module>/tutorial/`, one per week, one chapter, one exercise per
section followed by a literate solution) are titled *Övning: Funktioner och
variabler*; *Övning: Inmatning, felhantering och styrstrukturer*; *Övning:
Upprepningar, listor och moduler*; *Övning: Klasser och objekt*; *Övning:
Fler behållare och mer om klasser*; *Övning: Filhantering*; *Övning:
Grafiskt gränssnitt*.

**Reading order** (what "an earlier deck" means, for the rule that a
pointer goes only to the current deck or an earlier one; a pointer into
the book's last part, *Den vetenskapliga grunden*, is the exception in
`backing-claims/references/appendix-guide.md`, "Point only backwards"):
week by week, and within a week the lectures in the order listed above,
then the week's tutorial. Week 37: *Algoritmiskt tänkande*, *Hello,
World!*. Week 38: *Variabler och utskrifter*, *Funktioner*, *Övning:
Funktioner och variabler*. Week 39: *Inmatning och felhantering*, *Villkor
och styrstrukturer*, its Övning. Week 40: *Upprepningar*, *Behållare:
Listor*, *Behållare: Tupler*, *Moduler och paket*, its Övning. Week 41:
*Behållare: Uppslagslistor*, *Klasser och objekt*, its Övning (moved
from week 44 on 2026-09-23: *Klasser och objekt* and its Övning build on
dictionaries). Week 44: *Repetition: kursens grunder* (the whole
lecture, before the week's other decks; in the book it is the last
chapter, after week 46, in a part of its own, author, 2026-10-22),
*Behållare: Mängder, stackar och köer*,
*Behållare: Ett gissningsspel*, *Operatoröverlagring*, *Praktiska
tillämpningar av klasser*, its Övning.
Week 45: *Arbeta med filer*, its Övning. Week 46: *Grafiska
användargränssnitt*, its Övning. A tutorial deck is named in prose by
its title: "i \emph{Övning: Funktioner och variabler}".

The reMarkable review family of a deck is `<Titel> — notes (review) vN`
(the Hello World family keeps its old spelling); a tutorial deck's family
is `Övning: <Vecka> — notes (review) vN`. On the tablet they live in `/prgi/<week
folder>/`, named after the Canvas module with the week first (`v39
Inmatning, felhantering och styrstrukturer`); upload a new version there
(`parent_folder`) and move the version it replaces into that folder's
`Äldre versioner` (author, 2026-09-22: "It's getting a bit crowded in the
root") — a version with ink only once its comments are fully addressed
in a newer version (the `remarkable` skill, versioned review workflow,
step 2). Every learning
objective carries a Lo-code in a comment before it (`% Lo08 (design
interactive programs)`), the week page's codes (`learning-outcomes.md` at
the repository root, `vecka.md`); an objective the course plan's codes do
not cover gets a new code, added to `learning-outcomes.md` under
"Learning outcomes not derived from the course plan" (author, 2026-12-10;
the method chapter's Lo12--Lo14 were the first).

## Course-specific rules

- Example data names: never the author's. "Malvina" is the default single
  name; when several are needed, Astrid Lindgren's strong characters in
  order — Ronja, Pippi, Madicken — then their side characters (Birk,
  Annika, Lisabet). "Ada" (Lovelace) is also fine (author, 2026-09-06);
  "Beda" was only ever its one-letter partner.
- Hidden cultural facts in example data: the birth year 1927 is the
  founding year of Kvinnliga Teknologers Sammanslutning, today Malvina, at
  KTH (bib key `MalvinaHistoria`); the place name in *Funktioner*'s
  welcome example is Valhallavägen, KTH's own address (author,
  2026-09-15: "Why Kungsängen?"). The fact stays out of the student text
  and is recorded, with its source, in an `\ltnote`. The spelled-out
  wrong answer to "vilket år är du född?" is `nittonhundratjugosju`.
- The author's own misconceptions manuscript is cited as
  `SooriBosk2026` (`@unpublished`, provenance block in the decks that use
  it), never by nickname.
- Every foundation chapter (not the shared method chapter) opens with
  the verbatim
  `\chapterprecis{Författaren har ännu inte granskat resultaten i det här
  kapitlet i sin helhet.}`.
- "Laboration (0): Hello, world och remix! (kamratgranskning)" is the name
  of a Canvas item; it keeps its spelling.
- Practise what has been taught (author, 2026-09-18: "once we've said
  it's better to use functions, we'd better be non-hypocritical and use
  the function version everywhere"): from *Funktioner* (week 38) on,
  every program in every deck and tutorial is the function version.
  *Funktioner* introduces `main()` right after scope, motivated by a
  function with a forgotten parameter that silently reads the main
  program's global of the same name and fails with `NameError` once the
  main program is in `main` (author, 2026-09-24: "no painful bugs
  waiting to happen"); every program from that section on, in that deck
  and every later one, is written with `main`. From
  *Moduler och paket* (week 40) on, a program that needs a function an
  earlier deck already wrote imports that file instead of re-implementing
  it; the wiring is in `didactic-decks/references/build-and-gotchas.md`
  ("Reusing a program another deck tangles"). The start call follows the
  same rule: a bare `main()` until *Moduler och paket* introduces
  `if __name__ == "__main__":`, the guard from then on (week 40's
  *Upprepningar*, *Behållare: Listor* and *Behållare: Tupler* are
  lectured before it and call `main()` bare).
  The function version means that a computation gets its own named
  function: `main` reads, calls and prints, and a formula never sits
  inline in a `print` (author, 2026-09-23, beside an inline BMI formula:
  "Use a function for computing BMI").
- Tutorial tasks are `exercise`, never `activity` (author, 2026-09-18).
- A program a tutorial task gives the student to run, read or build on
  (e.g. `bomben.py`) is linked from the Canvas page `tutorial.md`, so the
  student downloads it instead of typing it from the PDF (author,
  2026-09-23). Such tangled files are therefore **committed** (an
  exception in the deck's `.gitignore`), and committed in the same commit
  as the `contents.nw` change that alters them; the links point to
  `https://github.com/dbosk/intropy/blob/master/<path>`, which is stable
  once the branch is merged to `master`.
- A tutorial may introduce a small new thing the lectures did not teach,
  if the student can find it with what was taught, e.g. `str.replace`
  through `pydoc str` (author, 2026-09-23: "It's fine if we introduce new
  things in the tutorials too. But only small things."). Say where to
  look, not just the name.
- A construct no earlier lecture taught is explained where a deck first
  uses it, in a sentence or two of the prose, not only by a pointer to
  the tutorial where it appeared (author, 2026-09-23, circling `:.1f`:
  "Explain this too").
- Commands follow *Hello, World!*, which has the student type `python3`:
  the same holds for `pydoc3` (and `python3 -m pip`). A deck that shows
  the unsuffixed form, or a run made with it, says once that the student
  may have to type the suffixed name, just as with `python3` (author,
  2026-09-22, beside `pydoc input`: "they might have to type pydoc3 just as
  they have to write python3").
- *Övning: Klasser och objekt* covers the comparison dunders (`__str__`,
  `__lt__`, `__eq__`) and then inheritance as the generalisation, since
  overloading `__eq__` or `__str__` already overrides a method inherited
  from `object` (author, 2026-09-18: "probably the same phenomenon").
  Arithmetic operator overloading and *En bråkig klass* belong to week
  44, *Operatoröverlagring* and its Övning (author, 2026-09-28: the
  fraction class was built three times, and arithmetic was practised
  before it was taught).

## Backed claims (the ledger)

A claim already backed in another deck is not redone when that chapter's
check fits the claim exactly (the same claim, as broad and as strong):
cite the same source with the provenance block copied (plus `% FOUND-VIA
(here): backed in <deck>, <label>`) and point to it as
`house-style-sv.md`, "The appendix pointer", says. When the claim here
differs in scope or strength and it is not clear the source applies,
re-read the source for it and say so in the block (author, 2026-11-19:
"If it fits perfectly and we've already done the work, reuse it. But
sometimes we might have to reread the source to see if it applies.";
the student-facing form is `metodkapitel.tex`, sec:metod-aterbruk). Older provenance lines name the decks'
appendices by their letters before the book (`book-binding.md`).

Backed so far (question → answer):
- *Algoritmiskt tänkande* `app:sokprotokoll`: algorithm components → sequence, selection,
  repetition, data hold across three traditions, two reservations on
  use; `app:stegvis-forfining`: stepwise refinement → Wirth's, established for getting
  started, a simplification as a full design method; `app:literate-programming`: literate
  programming → Knuth's, noweb is Ramsey's form, never dominant; `app:dry`: DRY →
  Hunt and Thomas, the risk is real when copies change inconsistently,
  but no absolute rule (both origin and benefit are covered);
  `app:sprakmodeller-kallor` (backs the method chapter's
  §27.7): do language models invent sources, and do tools help? →
  yes: asked from memory they invent references and get real ones
  wrong, from none in running text to nearly all depending on model,
  year, field and prompt, falling with newer models; search, retrieval
  and checking against a register reduce the errors but leave several
  kinds, among them sources that exist but do not say what they are
  cited for, found only by comparing the source with the claim
  (people, or model judges checked against people, with mixed
  agreement); a human still reads every cited source because the
  author answers for the content, not because the checkers are always
  worse.  Mostly medicine and law, many preprints; the screen of
  36,808 records was done by a language model and AI agents and is
  not yet reviewed by the author.
- *Funktioner* `app:srp`: SRP → Martin 2003 (not 2000), established, "one
  responsibility" is a judgement; `app:kiss`: KISS → NOT Kelly Johnson's (in
  print 1958, attribution rests on a memoir), simplicity as a design
  value is established.
- *Inmatning och felhantering* `app:missuppfattningar`: input and type misconceptions →
  backed, frequencies in this population unknown; `app:nyborjare`: exception
  misconceptions → backed (Java, late-stage students); `app:catchall`: catch-all → a
  known bad habit, but the actual bugs are rarer than the habit, so the
  advice is "fånga det du vet hur du ska svara på", not "aldrig".
  `app:lgr22`: when pupils meet integer division and decimals → both Lgr11 (the
  cohort's curriculum, `Skolverket2019Lgr11`) and Lgr22
  (`Skolverket2022Lgr22`) place the four operations with natural numbers
  in årskurs 1–3 and decimal form in 4–6; "rest" does not occur, the
  curriculum names content not outcomes, schooling abroad is the caveat.
  *Variabler och utskrifter* makes the same `/` vs `//` contrast and
  should point here.
- *Övning: Funktioner och variabler* `app:produktivt`: productive failure → moderate
  effect, from comparing the attempt with the answer, not from delay
  itself (moved here from *Upprepningar* on 2026-09-22, the first deck
  that makes the claim).
- *Upprepningar* `app:missuppfattningar-upprepningar`: loop misconceptions → five of six backed in primary
  sources.
- *Hello, World!* `app:hello-world`: origin → Kernighan (B tutorial), tradition
  questioned since 1996; `app:python-tolkat`: interpreter reads statement by statement →
  yes, but bytecode first; `app:felmeddelanden`: error messages → a real obstacle, first
  errors are mostly typos, rewritten messages not shown to help; `app:sprakhistoria`:
  chronology → holds, only two of seven years are clean release dates.
- *Villkor* `app:missuppfattningar-villkor`: misconceptions → backed, frequencies in this population
  unknown.
- *Arbeta med filer* `app:missuppfattningar-filer`: misconception backed (one source no longer open);
  `app:minne`: memory hierarchy orders of magnitude → textbook values; `app:dokumentation`: Python's
  file functions → as stated, default encoding platform-dependent; `app:format`:
  CSV is not a standard (informational RFC), JSON is; `app:jpeg`: JPEG's leading
  bytes → FF D8 FF always (T.81), the fourth depends on the file format
  (JFIF E0, Exif E1), and the bytes do not prove a file is an image;
  `app:rundgang`: write-and-read-back → a simple and common test (property-based
  testing practice studies), NOT backed as "the simplest", and it only
  shows writer and reader agree; `app:standardformat`: established format + ready module
  instead of own parsing → partly: ad hoc parsing is a known bug source
  and reused code mostly has fewer defects (sparse, industrial), but CSV
  files often deviate from RFC 4180, JSON parsers disagree, and the
  modules do not stop formula injection; no study of novices (added
  2026-10-23).
- *Övning: Filhantering* `app:rovarspraket`: rövarspråket → NOT verified against the
  books (nytid #549); tertiary sources point to the 1951 sequel and an
  older origin, so the deck says only that the children in the Blomkvist
  books speak it; `app:eafp`: EAFP → the Python glossary calls it common, nobody
  has measured it.
- *Moduler och paket* `app:moduler`: modules/import as a novice difficulty → NOT
  backed (no direct study).
- *Klasser och objekt* `app:missuppfattningar-klasser`: class/object misconceptions → three backed
  (Java, Smalltalk); `app:fenomenografi-klasser`: novices' conceptions of class and object
  (phenomenography, variation theory) → three levels (program text,
  active at run time, model of reality) with their critical aspects;
  small Java studies, the levels need not be reached in order, and the
  reality level can mislead (added 2026-10-03);
  `app:inkapsling`: encapsulation → established, from Parnas, loosely defined and
  contested in its classic form; `app:komposition`: composition over inheritance →
  Design Patterns, established, maintenance experiments on inheritance
  point both ways (moved here from *Praktiska tillämpningar av klasser*
  on 2026-09-22; *Klasser och objekt* is the first deck that recommends
  composition).
- *Variabler och utskrifter* `app:pep8`: PEP 8 helps the reader → partly and
  weaker than assumed: names, short lines, indentation supported; the
  guide as a whole and several rules (four spaces) not.
- *Repetition: kursens grunder* `app:recap-retrieval`: retrieval practice → backed in
  classrooms (g ≈ 0.5, more with feedback), mostly for what was asked,
  untested in programming; `app:recap-spacing`: spacing → moderate (d = 0.54), varies
  between courses; `app:recap-pretest`: prequestions (preview) → only for the concept
  asked, ≈ 5 points in 30 real classes, fades in 1–2 weeks; `app:recap-polls`: response
  systems → small, contested; the gain is retrieval plus the explanation
  after the vote; `app:recap-flippat`: flipped vs lecture → ≈ 0.2 SD after bias
  correction, shrinks when the lecture is active (from the Delutvärdering
  prgi26 report).  Not audited: är-en/har-en, "ett särfall kan inte
  glömmas bort" (the deque-as-queue claim left the deck on 2026-10-18,
  with its sets, stacks and queues, 7b61910).
- *Operatoröverlagring* `app:egenskaper`: properties ↔ uniform access → Meyer's
  principle, the benefit is changeability, readability unmeasured;
  `app:overlagring`: overloading readability → unmeasured, designer consensus "for
  number-like types, when the meaning is obvious"; `app:kanonisk`: canonical form →
  equality and hashing easier, debugging unbacked (only the deck's own
  run); the sign in the numerator is the convention of libraries and
  language standards (no mathematical source read).
- *Praktiska tillämpningar av klasser* `app:underhall`: classes give better structure
  and maintainability → partly: early experiments and field studies yes,
  the most cited comparison no general advantage, novices both ways,
  "especially as the program grows" untested; `app:tumregel`: the rule of thumb
  dictionary → class → Fowler's data clumps, a practitioner heuristic,
  not tested; `app:ateranvandning`: reuse → yes with reservations, mostly when a class is
  used as is, it does not come by itself; `app:abstraktion`: abstraction → established,
  the benefit supported but thinly.
- *Behållare: Mängder, stackar och köer* `app:valja-behallare`: choose the container by the
  operations the program needs, not by what the data is about → yes:
  the textbook procedure (Shaffer) with roots in ADTs, and the choice
  measurably matters (Java energy and performance studies, mostly read
  in abstract), but swapping implementations of one abstraction gains
  little in the median, the right choice is hard to predict, no study
  concerns Python, and how novices choose is barely studied (one
  interview study with six students).  To move to *Behållare:
  Uppslagslistor* (`sec:valja-uppslag`), which makes the claim first,
  when that deck is audited (nytid #511, prgi27).
- *Behållare: Ett gissningsspel*: audited 2026-10-12, no chapter of its
  own: its advice is reused (container choice → `app:valja-behallare`;
  named constants in one place → DRY, `app:dry`, as in *Upprepningar*;
  SRP → `app:srp`), the rest is Python's docs or
  shown by running the program.
- *Grafiska användargränssnitt* `app:grafik-handelser`: event-driven programs and callbacks →
  partly: novices' uncertainty about who calls a handler and when, and
  taking attaching a handler for running it, are documented (JavaScript,
  adult novices); "event-driven programming is hard" per se is not (the
  mapping review finds no consensus and blames the tools; events-first
  CS1 reports success); the `mainloop` and `command=f()` forms are
  unstudied. `app:grafik-separation`: keeping UI and logic apart → established (MVC,
  Reenskaug 1979, Krasner and Pope 1988; separation of concerns is
  Dijkstra's broader idea), but that it makes a program easier to test
  and debug is backed only indirectly (GUI testing is costly and
  fragile); no controlled study measures it. The tutorial's open
  questions on the `mainloop`/callback misconceptions and on debugging
  without the GUI can point here.
- No backed-claim chapters yet: *Behållare: Listor*, *Behållare: Tupler*
  and *Behållare: Uppslagslistor* (closing section only) — run the claim
  audit there.

## Build environment

The **makefiles submodule must be on the `tominted-default-weave`
lineage** (currently fe00f3b; it makes the highlighted weave the
default, and its `latexmkrc`, linked into every deck that sets
`TEX_PYTHONTEX`, lets latexmk run ten times: since marginfix#14 the
notes of `recap/slides` take six). In a fresh worktree run `git
submodule update --init --checkout makefiles` (`--checkout` because
the repo config has `submodule.makefiles.update=none`). The main
checkout's `makefiles` is not on that lineage: after the campaign
branch is merged to master, run `git submodule update` there. Tracked
hand-written activity inputs such as
`files/slides/examples/scb/*.py` are exempt from `black --check`, and so
is `conditionals/slides-conditionals/examples/villkor.py`, a deliberately
unparsable program (its tangle rule in that deck's Makefile skips black;
build with `--exempt 'examples/villkor.py'`), and so is
`containers/slides-tuples/examples/fullname-alt.py`, whose optional
parentheses black would strip (tangled raw; build with
`--exempt 'examples/fullname-alt.py'`), and so are
`variables/slides/examples/long-line.py` and `long-line-space.py`, the
backslash continuation black would rewrite into parentheses and the
deliberately unparsable space after the backslash (tangled raw, the
Makefile checks that the trailing space survives; build with
`--exempt examples/long-line.py --exempt examples/long-line-space.py`); the
tangled `hello.lean` needs the elan toolchain `+leanprover/lean4:v4.25.1`.

## Where the general rules went (2026-09-07)

| Was in this file | Now in |
|---|---|
| Deck anatomy, drivers, preamble, build wiring, gotchas, checks | `didactic-decks` (SKILL.md + `references/`) |
| Chunk rules, `\runpython`, floats and captions, `\ltnote` queue | `didactic-decks/references/` |
| Swedish term first, no week or course-event references, exekverar/utför, "tagit del av", name the action, appendix-pointer wording | `didactic-decks/references/house-style-sv.md` |
| Exercises that do not narrate the answer, the open question | `try-first-tell-later` |
| Generalisation sequences, labels matching what varies | `variation-theory` |
| Note visibility, margin queue, summary vs remark, side captions | `didactic-notes/references/` |
| Citations in floats, unnumbered crefs, two-line displays | `latex-writing/references/` |
| latexmk/PythonTeX/biber gotchas, tangle rules | `literate-programming/references/` |
| Pointers beside the claim, cross-deck reuse, no nicknames, claim audit, Fortsatt arbete | `backing-claims/references/` |
| Review rounds, transcription, fix and reader agents, cleanup | `remarkable`, `worktree-subagents` |
