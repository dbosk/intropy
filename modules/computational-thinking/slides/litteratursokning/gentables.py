#!/usr/bin/env python3
"""Generate the chapter's printed tables and the audit CSVs from the
final scholar sessions book-llm-*:

- spk-flode.tex: the records per search, who decided them and how, with
  the borderline bearing records (spk-gransfall.csv) counted apart;
- spk-citerade.tex: the cited works and the searches that found them;
- sok-spk-<session>.csv: one row per record, with the columns an auditor
  needs (no abstracts, one author); a session of more than 4,000 records
  is split into sok-spk-<session>-1.csv, -2.csv, ...

spk-gransfall.csv lists the records whose final decision rests on an
adjudicator's ruling with confidence below 0.6 that nobody read again;
it is written once from the screening files and kept here, since the
sessions do not record rulings that left the model's decision as it was.

Run in the deck directory, with scholar's sessions book-llm-* present:

    python3 litteratursokning/gentables.py litteratursokning \\
        ltnotes.bib ../../metodkapitel.bib

The full export of a session, with abstracts, all authors and the reset
history of each record, is

    scholar sessions export book-llm-<session> -f csv
"""
import collections
import csv
import json
import os
import re
import sys

D = sys.argv[1]
SESSIONS = os.path.expanduser("~/.local/share/scholar/review_sessions")
CODES = [("S1", "c1-q1"), ("S2", "c1-q2"), ("S3", "c1-q3"),
         ("S3a", "c1-q3-arxiv"), ("S4", "c1-q4"), ("M1", "c1-cnt1"),
         ("M1s", "c1-cnt1-s2"), ("S5", "c2-q1"), ("S6", "c2-q2"),
         ("M2", "c2-cnt1"), ("M2s", "c2-cnt1-s2"), ("M3", "c2-cnt2"),
         ("M4", "c2-cnt3"), ("M5", "c2-cnt4"), ("M6", "c2-cnt5"),
         ("M6s", "c2-cnt5-s2")]
CATS = ("supports-claim", "qualifies-claim", "adjacent-subtopic",
        "off-topic-false-hit")
SHORT = {"supports-claim": "S", "qualifies-claim": "K",
         "adjacent-subtopic": "A", "off-topic-false-hit": "O"}
CITED = ["WaltersWilder2023", "ChelliEtAl2024", "Topaz2026BiomedRefs",
         "Malikian2026MetaAnalysis", "ZhaoEtAl2026InTheWild",
         "Denny2026ComputingEd", "TextPulse2026", "An2026",
         "MageshEtAl2025LegalRAG", "RaoCallisonBurch2026BibTeX",
         "RaoEtAl2026URLs", "WuEtAl2024SourceCheckup",
         "LiuEtAl2023Verifiability", "VenkitEtAl2025DeepTRACE",
         "BuchmannGurevych2026", "WaltersChenToni2026"]
# Other ids under which the sessions hold a cited work: the preprint's
# DOI where the bib entry now gives the published version's DOI and
# title (Wu et al. were found as arXiv:2402.02008 by S3, S3a and M4).
ALIASES = {"WuEtAl2024SourceCheckup": ["10.48550/arxiv.2402.02008"]}

PART = 4000
# The deciders, shortened in the audit CSVs (README.md gives the names).
BY = {"anthropic/claude-sonnet-5-5": "model",
      "screening subagent (sonnet), book-llm screen": "screener",
      "screening subagent (sonnet), book-llm re-screen": "rescreener",
      "book-chapters (review, Opus adjudicator)": "adjudicator",
      "book-chapters (review)": "review"}


def norm(title):
    return re.sub(r"[^a-z0-9]", "", (title or "").lower())


def cited_ids(bibtext):
    """Map each cited key to its (DOIs, normalised title)."""
    ids = {}
    for key in CITED:
        m = re.search(r"@\w+\{" + key + r",(.*?)\n\}", bibtext, re.S)
        if not m:
            sys.exit(f"{key}: not in the bib files")
        body = m.group(1)
        doi = re.search(r"doi\s*=\s*\{([^}]*)\}", body, re.I)
        title = re.search(r"title\s*=\s*\{(.*?)\},\s*\n", body, re.S)
        dois = {doi.group(1).lower()} if doi else set()
        dois.update(ALIASES.get(key, []))
        ids[key] = (dois, norm(re.sub(r"[{}]", "", title.group(1))))
    return ids


def category(decision):
    for tag in reversed(decision.get("tags") or []):
        if tag in CATS:
            return tag
    return None


def main():
    bib = "".join(open(f).read() for f in sys.argv[2:])
    cited = cited_ids(bib)
    with open(f"{D}/spk-gransfall.csv") as f:
        borderline = {(r["session"], r["paper_id"])
                      for r in csv.DictReader(f)}
    rows, found = [], collections.defaultdict(set)
    for code, s in CODES:
        name = f"book-llm-{s}"
        with open(f"{SESSIONS}/{name}.json") as f:
            decisions = json.load(f)["decisions"]
        count, source = collections.Counter(), collections.Counter()
        audit = []
        for x in decisions:
            cat = category(x)
            tags = x.get("tags") or []
            noab = "no-abstract" in tags and x["status"] != "kept"
            soft = (name, x["paper_id"]) in borderline
            source[x.get("source")] += 1
            if noab:
                count["noab"] += 1
            else:
                count[cat] += 1
                if cat in CATS[:2] and soft:
                    count["soft"] += 1
            paper = x.get("paper") or {}
            doi = (paper.get("doi") or "").lower()
            for key, (cdois, ctitle) in cited.items():
                if doi in cdois or norm(paper.get("title")) == ctitle:
                    found[key].add((code, SHORT.get(cat, "?")))
            authors = paper.get("authors") or []
            audit.append({
                "paper_id": x["paper_id"],
                "title": paper.get("title") or "",
                "first_author": authors[0] if authors else "",
                "year": paper.get("year") or "",
                "doi": paper.get("doi") or "",
                "status": x["status"],
                "category": cat or "",
                "tags": ";".join(t for t in tags if t not in CATS),
                "source": x.get("source") or "",
                "confidence": x.get("llm_confidence") or "",
                "reason": x.get("agent_reason") or x.get("llm_reason") or "",
                "by": BY[x.get("agent_by") or x.get("llm_model")],
                "borderline": "yes" if soft else "",
            })
        # A large session is split into parts of at most PART rows, so
        # that no file in the repository is much over a megabyte.
        parts = [audit[i:i + PART] for i in range(0, len(audit), PART)]
        for n, part in enumerate(parts, 1):
            suffix = f"-{n}" if len(parts) > 1 else ""
            with open(f"{D}/sok-spk-{s}{suffix}.csv", "w", newline="") as f:
                w = csv.DictWriter(f, fieldnames=list(audit[0]))
                w.writeheader()
                w.writerows(part)
        rows.append((code, len(decisions), source["llm"], source["agent"],
                     count["supports-claim"], count["qualifies-claim"],
                     count["soft"], count["adjacent-subtopic"],
                     count["off-topic-false-hit"], count["noab"]))

    def fmt(n):
        return f"{n:,}".replace(",", "\\,")
    with open(f"{D}/spk-flode.tex", "w") as f:
        f.write("% Generated by gentables.py from the final sessions;"
                " do not edit.\n")
        for r in rows:
            f.write(f"    {r[0]} & {' & '.join(fmt(x) for x in r[1:])} \\\\\n")
        total = [sum(r[i] for r in rows) for i in range(1, len(rows[0]))]
        f.write("    \\midrule\n    Summa & "
                + " & ".join(fmt(x) for x in total) + " \\\\\n")
        # The rule is in this file: an \input after the last row of a
        # tabular would come before \bottomrule's \noalign and break it.
        f.write("    \\bottomrule\n")
    with open(f"{D}/spk-citerade.tex", "w") as f:
        f.write("% Generated by gentables.py from the final sessions;"
                " do not edit.\n")
        for key in CITED:
            where = ", ".join(f"{c}~({k})" for c, k in sorted(found[key]))
            f.write(f"    \\citeauthor{{{key}}} (\\citeyear{{{key}}}) & "
                    f"{where or 'ingen'} \\\\\n")
    print("totals", total)
    print("cited not found:", [k for k in CITED if not found[k]])


if __name__ == "__main__":
    main()
