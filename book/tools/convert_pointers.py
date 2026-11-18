#!/usr/bin/env python3
"""Rewrite the decks' appendix pointers as references to chapter labels.

One-shot conversion (2026-11-18).  Before the course book's foundation
chapters, a deck pointed to another deck's appendix by the deck's title and
the appendix letter, "föreläsningen \\emph{Funktioner}, bilaga~C", since
\\cref cannot cross documents.  Now every deck's notes carry the book's
numbers (modules/bokxref.sty), so the pointer is \\xcref{app:kiss}, which
prints "kapitel 41", without the deck's name (author, 2026-11-18).  A
pointer to the deck's own appendix by letter becomes \\cref.

The letters are the ones the decks had before the split, read from git at
BASE: A the method appendix (now the shared app:verifiera), then the
chapters of sokprotokoll.tex (and, in recap/slides, of the files it
\\input) in order.

Forms rewritten (whitespace and line breaks anywhere, "~" or a space
before a letter; letters "B", "B och C", "B, C och D"):

  [föreläsningen|anteckningarna|övningen] \\emph{<title>}, bilaga X
  [föreläsningen|anteckningarna|övningen] \\emph{<title>}, bilagorna X och Y
  bilaga X i [föreläsningen|...] \\emph{<title>}
  bilaga X                     (no title: the deck's own appendix)

Only text outside % comments is rewritten.  Every rewrite is printed with
its context and the target chapter's title, for review.

Usage: convert_pointers.py <repo root> [--write] [deck ...]
"""
import pathlib
import re
import subprocess
import sys

BASE = "06607b0"
TITLE_ARG = r"\\emph\{((?:[^{}]|\{[^{}]*\})*)\}"
LETTER = r"[A-H]"
LETTERS = (rf"({LETTER}(?:(?:,\s*|[\s~]+(?:och|respektive)[\s~]+)"
           rf"{LETTER})*)(?![\w\-])")
# The word before the title is dropped with it; capitalised, it opened a
# sentence, and so does the reference that replaces it (\xCref).
PREFIX = r"(?:([Ff]öreläsningen|[Aa]nteckningarna|[Öö]vningen)\s+)?"
DECK = re.compile(r"^\s*(?:\\deck(?:\[[^\]]*\])?|\])\{([^}]*)\}"
                  r"\{((?:[^{}]|\{[^{}]*\})*)\}", re.M | re.S)


def git_show(root, path):
    return subprocess.run(["git", "-C", str(root), "show", f"{BASE}:{path}"],
                          capture_output=True, text=True).stdout


def old_labels(root, deck):
    """{letter: label} of the deck's appendices before the split."""
    text = git_show(root, f"modules/{deck}/sokprotokoll.tex")
    for name in re.findall(r"^[^%\n]*\\input\{(bilaga-[^}]*)\}", text, re.M):
        text += git_show(root, f"modules/{deck}/{name}.tex")
    text = re.sub(r"(?<!\\)%.*", "", text)
    labels = {}
    for i, part in enumerate(re.split(r"\\chapter(?![a-zA-Z])", text)[1:]):
        m = re.search(r"\\label\{([^}]*)\}", part[:800])
        labels[chr(ord("A") + i)] = m.group(1) if m else None
    labels["A"] = "app:verifiera"
    return labels


def norm(s):
    return re.sub(r"\s+", " ", s).strip()


def chapter_titles(root, decks):
    """{label: title} of every foundation chapter, for the review."""
    titles = {"app:verifiera": "Att kontrollera ett påstående"}
    for deck in decks:
        for f in (root / "modules" / deck / "bilagor").glob("*.tex"):
            t = f.read_text(encoding="utf-8")
            m = re.search(r"\\chapter\s*(?:\[[^\]]*\])?\s*"
                          r"\{((?:[^{}]|\{[^{}]*\})*)\}"
                          r"\s*\\label\{([^}]*)\}", t)
            if m:
                titles[m.group(2)] = norm(m.group(1))
    return titles


def segments(text):
    """Split text into (is_code, piece): code is outside % comments."""
    out = []
    for line in text.split("\n"):
        m = re.search(r"(?<!\\)%", line)
        if m:
            out.append((True, line[:m.start()]))
            out.append((False, line[m.start():] + "\n"))
        else:
            out.append((True, line + "\n"))
    return out


def main():
    root = pathlib.Path(sys.argv[1])
    write = "--write" in sys.argv
    body = (root / "book" / "book-body.tex").read_text(encoding="utf-8")
    body = re.sub(r"(?<!\\)%.*", "", body)
    decks = [(d, norm(t)) for d, t in DECK.findall(body)]
    only = [a for a in sys.argv[2:] if not a.startswith("--")]
    by_title = {t: d for d, t in decks}
    letters = {d: old_labels(root, d) for d, _ in decks}
    titles = chapter_titles(root, [d for d, _ in decks])
    title_re = "|".join(
        re.escape(t).replace(r"\ ", " ").replace(" ", r"\s+")
        for t in sorted(by_title, key=len, reverse=True))
    titled = re.compile(
        PREFIX + r"\\emph\{(" + title_re + r")\}(,?\s*(?:i\s+)?)"
        r"([Bb]ilag(?:a|an|orna))[~\s]+" + LETTERS)
    reverse = re.compile(
        r"([Bb]ilag(?:a|an|orna))[~\s]+" + LETTERS +
        r"(\s+i\s+)" + PREFIX + r"\\emph\{(" + title_re + r")\}")
    bare = re.compile(r"([Bb]ilag(?:a|an|orna))[~\s]+" + LETTERS)
    count, problems = 0, []
    for deck, own_title in decks:
        if only and deck not in only:
            continue
        files = [root / "modules" / deck / "contents.nw",
                 root / "modules" / deck / "abstract.tex"]
        files += sorted((root / "modules" / deck / "bilagor").glob("*.tex"))
        for path in files:
            if not path.exists():
                continue
            text = path.read_text(encoding="utf-8")
            # Join the code parts so a pointer may span lines; comments
            # are kept in place by working line-wise on a masked copy.
            masked = []
            for is_code, piece in segments(text):
                masked.append(piece if is_code else
                              re.sub(r"[^\n]", "\0", piece))
            masked = "".join(masked)[:len(text)]

            def target(title_deck, spec, word):
                """The reference for the letters spec of title_deck; "X
                respektive Y" keeps its word between two references."""
                if "respektive" in spec:
                    a, b = re.findall(LETTER, spec)
                    first = target(title_deck, a, word)
                    second = target(title_deck, b, "b")
                    if first is None or second is None:
                        return None
                    return f"{first} respektive {second}"
                labs = [letters[title_deck].get(l)
                        for l in re.findall(LETTER, spec)]
                if None in labs:
                    return None
                own = title_deck == deck
                if word[0] == "B":
                    cmd = "Cref" if own else "xCref"
                else:
                    cmd = "cref" if own else "xcref"
                return f"\\{cmd}{{{','.join(labs)}}}"

            edits = []
            for m in titled.finditer(masked):
                t = norm(m.group(2))
                word = "B" if (m.group(1) or "x")[0].isupper() else "b"
                rep = target(by_title[t], m.group(5), word)
                if rep is None:
                    problems.append(f"{path}: no label for {m.group(0)!r}")
                    continue
                edits.append((m.start(), m.end(), rep))
            for m in reverse.finditer(masked):
                if any(s <= m.start() < e for s, e, _ in edits):
                    continue
                t = norm(m.group(5))
                rep = target(by_title[t], m.group(2), m.group(1))
                if rep is None:
                    problems.append(f"{path}: no label for {m.group(0)!r}")
                    continue
                edits.append((m.start(), m.end(), rep))
            # A letter without a title is not rewritten: it may be the
            # deck's own appendix or one of a deck named earlier in the
            # sentence ("i bilaga C i samma föreläsning").  Listed for
            # rewriting by hand.
            for m in bare.finditer(masked):
                if any(s <= m.start() < e for s, e, _ in edits):
                    continue
                line = text.count("\n", 0, m.start()) + 1
                problems.append(f"{path.relative_to(root)}:{line}: by hand: "
                                f"{norm(text[max(0, m.start() - 60):m.end() + 20])!r}")
                continue
                rep = target(deck, m.group(2), m.group(1))
                if rep is None:
                    problems.append(f"{path}: no label for {m.group(0)!r}")
                    continue
                edits.append((m.start(), m.end(), rep + "%BARE"))
            if not edits:
                continue
            edits.sort()
            new, last = [], 0
            for s, e, rep in edits:
                bare_flag = rep.endswith("%BARE")
                rep = rep.removesuffix("%BARE")
                line = text.count("\n", 0, s) + 1
                labs = re.findall(r"ref\{([^}]*)\}", rep)
                labs = ",".join(labs).split(",")
                where = "; ".join(titles.get(l, "?") for l in labs)
                ctx = norm(text[max(0, s - 70):min(len(text), e + 50)])
                print(("BARE " if bare_flag else "") +
                      f"{path.relative_to(root)}:{line}: "
                      f"{norm(text[s:e])!r} -> {rep}  [{where}]\n"
                      f"    ...{ctx}...")
                new.append(text[last:s])
                new.append(rep)
                last = e
                count += 1
            new.append(text[last:])
            if write:
                path.write_text("".join(new), encoding="utf-8")
    for p in problems:
        print("PROBLEM", p)
    print(f"{count} pointers rewritten, {len(problems)} problems")


if __name__ == "__main__":
    main()
