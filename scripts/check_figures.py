"""Stop a figure the edition itself doubts from being printed as fact.

Why this exists
---------------
Edition 92 published Henry Hub at -11.80% and Brent at -2.68%. Both were wrong,
and both had to be corrected on edition 93's page 1. The failure was not that
the research missed something. Edition 92 said, in the same table as the
numbers: "not taken at face value", "no independent confirmation found", and —
for Brent — "flagged as a possible front-month contract-roll artifact". It
named the correct cause and published anyway, deferring verification to Monday.

Edition 91 had faced the identical question one day earlier and answered it
correctly: its Chg column read "see note", with "day-over-day change is
indeterminate pending reconciliation". It shipped a complete four-page briefing
that has never needed a correction. The reader lost one cell out of roughly
sixty figures and nobody noticed.

That is the rule this script enforces: **the unit of suppression is the figure,
not the edition.** A number the edition hedges in writing is rendered "see note"
and explained in Annex B. The briefing always ships.

Nothing here may withhold an edition. The exit code is advisory to a human and
to the generation step; `--repair` fixes the one case that can be fixed
mechanically. This repo learned once already — the CORE/CHANNELS split in
scripts/test_all.sh exists because a check that could stop the briefing did
stop it — that a fault in one cell must not cost the product.

Usage:
    python3 scripts/check_figures.py --html build/briefing.html
    python3 scripts/check_figures.py --html build/briefing.html --repair

Exit codes: 0 clean; 3 findings that need a person or the generation step;
2 could not read the file. Never 1.
"""

import argparse
import re
import sys
from pathlib import Path

# Drawn from the wording editions 91 and 92 actually used, not invented. If a
# row says one of these, the edition has told its reader the figure is doubtful,
# and a doubtful figure does not belong in a Level or Chg cell.
# Every entry here says "this NUMBER may be wrong". Words that say "this CAUSE
# is unknown" are deliberately absent, and that distinction was not obvious
# until the list was replayed over seven real editions: "unresolved",
# "unconfirmed" and "not confirmed" flagged edition 90, whose item 2 read
# "Ciena plunged -7.36% with no catalyst found anywhere, a new unresolved
# single-stock thread". The -7.36% was right and was never corrected; what was
# unresolved was why the stock moved.
#
# Flagging that would have been worse than not checking at all. The remedy the
# generation step is handed is "withhold the figure or drop the hedge", and on
# a sentence like Ciena's the cheap way to clear it is to delete the word
# "unresolved" — training the briefing out of saying plainly that it does not
# know something. An unexplained move honestly labelled is good practice, not a
# defect. Edition 92 is still caught here by "contract-roll distortion" and
# "treated with caution", which are claims about the number itself.
HEDGES = [
    "not taken at face value",
    "no independent confirmation",
    "flagged as a possible",
    "pending reconciliation",
    "cannot be reconciled",
    "does not reconcile",
    "treated with caution",
    "caution flag",
    "indeterminate",
    "unverified",
    "may be a genuine",
    "possible front-month",
    "contract-roll artifact",
    "contract-roll distortion",
]
HEDGE_RE = re.compile("|".join(re.escape(h) for h in HEDGES), re.I)

# A precise, quotable number: a signed/decimal percentage or a price. Prose
# about a figure is fine; a figure presented as the answer is what this finds.
FIGURE_RE = re.compile(r"[-+]?\d[\d,]*\.?\d*\s*%|\$\s?\d[\d,]*(?:\.\d+)?")

# A continuous/front-month series. It rolls between contracts without saying
# so, which is exactly how edition 92's January label ended up over a February
# price. See scripts/futures_change.py.
CONTINUOUS_TICKER_RE = re.compile(r"\b[A-Z]{1,3}=F\b")
# A row that claims a specific contract month, e.g. "(Jan/NGF7)", "(Mar/H7)".
CONTRACT_LABEL_RE = re.compile(r"\((?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)"
                               r"\s*/\s*[A-Z]{1,3}?[FGHJKMNQUVXZ]?\d{1,2}\)", re.I)

TR_RE = re.compile(r"<tr\b[^>]*>.*?</tr>", re.I | re.S)
CELL_RE = re.compile(r"<(t[dh])\b([^>]*)>(.*?)</\1>", re.I | re.S)
TAG_RE = re.compile(r"<[^>]+>")

SUPPRESSED = "see note"
# What gets written into the cell. A Level or Chg column is narrow, and a plain
# space let "see note" wrap to two lines in the render — legible but scruffy in
# a document whose whole point here is looking deliberate rather than broken.
SUPPRESSED_HTML = "see&nbsp;note"

# What a correctly-handled row looks like. Edition 91 hedged its Henry Hub
# change and wrote "see note" in the Chg column while still publishing the
# level — the level was a sound NGF7 close, and only the day-over-day change
# was in doubt. That edition needed no correction, so its shape is the target,
# not a finding.
#
# This matters more than it looks: flagging edition 91's row would nag the
# generation step every time it did the right thing, which is how a check
# teaches the opposite of what it is for. A row that has already withheld a
# figure has applied the remedy, and the note explains which figure and why.
SUPPRESSION_MARKERS = {"see note", "see notes", "see annex b", "n/a", "na",
                       "indeterminate", "unavailable", "—", "–", "-", ""}


def is_suppressed_cell(txt: str) -> bool:
    """Has this cell already been withheld rather than published?"""
    t = (txt or "").strip().lower().rstrip(".")
    return t in SUPPRESSION_MARKERS or (len(t) <= 24 and not any(c.isdigit() for c in t)
                                        and "see note" in t)


def text_of(fragment: str) -> str:
    """Visible text of an HTML fragment, whitespace collapsed.

    &nbsp; becomes a normal space: repair writes "see&nbsp;note" to stop the
    marker wrapping in a narrow column, and a re-scan has to recognise its own
    output as a suppressed cell rather than as a new finding.
    """
    txt = TAG_RE.sub(" ", fragment).replace("&nbsp;", " ").replace("\xa0", " ")
    return re.sub(r"\s+", " ", txt).strip()


def sixty_second_items(html: str) -> list:
    """The <li> items of the 60-second read, as (index, inner html).

    Returns [] when the section is absent — a missing section is
    verify_edition.py's business, not this script's.
    """
    m = re.search(r"<h2[^>]*>\s*60-second read\s*</h2>(.*?)(?=<h2|\Z)", html, re.I | re.S)
    if not m:
        return []
    return [(i, li) for i, li in
            enumerate(re.findall(r"<li\b[^>]*>(.*?)</li>", m.group(1), re.I | re.S), 1)]


def table_rows(html: str) -> list:
    """Every table's rows as (table_index, row_html, header_texts)."""
    out = []
    for ti, table in enumerate(re.findall(r"<table\b[^>]*>.*?</table>", html, re.I | re.S), 1):
        rows = TR_RE.findall(table)
        headers = []
        for r in rows:
            cells = CELL_RE.findall(r)
            if cells and all(c[0].lower() == "th" for c in cells):
                headers = [text_of(c[2]) for c in cells]
                break
        for r in rows:
            cells = CELL_RE.findall(r)
            if cells and all(c[0].lower() == "th" for c in cells):
                continue  # a header row carries no figures to suppress
            if cells:
                out.append((ti, r, headers))
    return out


def note_column(headers: list, cells: list) -> int:
    """Which cell is the explanatory note.

    Preferably by its own column header, which the house table format gives as
    "Note". Without headers, the longest cell: notes are prose and figures are
    short. A hedge in the note is correct and expected — that is what the note
    is for — so this is about not mistaking the explanation for the claim.
    """
    for i, h in enumerate(headers):
        if h.strip().lower() in ("note", "notes"):
            return i
    texts = [text_of(c[2]) for c in cells]
    return max(range(len(texts)), key=lambda i: len(texts[i])) if texts else -1


def is_figure_cell(txt: str) -> bool:
    """A short cell whose content is a quotable number.

    The length bound keeps a sentence that merely mentions a price from being
    read as a published figure.
    """
    return bool(txt) and len(txt) <= 48 and bool(FIGURE_RE.search(txt))


def scan(html: str) -> list:
    """Every finding, worst first. Each is a dict the caller renders."""
    findings = []

    # Layer 0 — the five ranked items are the most-read lines in the document.
    # Edition 92 put the hedged -11.80% at item 2. Prose cannot be repaired
    # mechanically without risking incoherence, so this one always needs the
    # generation step or a person.
    for idx, li in sixty_second_items(html):
        t = text_of(li)
        hedge = HEDGE_RE.search(t)
        if hedge and FIGURE_RE.search(t):
            findings.append({
                "kind": "hedged-figure-in-60-second-read",
                "repairable": False,
                "where": f"60-second read, item {idx}",
                "hedge": hedge.group(0),
                "detail": t[:220],
                "remedy": ("Move the figure into its section's table with the caveat in "
                           "the Note column and an Annex B line, and state the item "
                           "without the number — or substantiate the figure and drop "
                           "the hedge. The ranked items state facts."),
            })

    # Layer 2 — a hedge in the Note beside a hard number in Level or Chg. This
    # is the edition-91-versus-92 difference exactly, and it is repairable:
    # the note already explains the doubt, so blanking the figure leaves a
    # coherent row.
    for ti, row, headers in table_rows(html):
        cells = CELL_RE.findall(row)
        if not cells:
            continue
        texts = [text_of(c[2]) for c in cells]
        ni = note_column(headers, cells)
        row_text = " ".join(texts)
        hedge = HEDGE_RE.search(row_text)
        # A row that has already withheld one of its figures is the edition-91
        # shape: the remedy is applied and the note says which figure is in
        # doubt. Flagging it would punish the correct behaviour.
        handled = any(is_suppressed_cell(t) for i, t in enumerate(texts) if i != ni)
        if hedge and not handled:
            bad = [i for i, t in enumerate(texts) if i != ni and is_figure_cell(t)]
            if bad:
                findings.append({
                    "kind": "hedged-figure-in-table",
                    "repairable": True,
                    "where": f"table {ti}, row starting {texts[0][:40]!r}",
                    "hedge": hedge.group(0),
                    "detail": " | ".join(texts[:4])[:220],
                    "cells": bad,
                    "row": row,
                    "remedy": (f"Render those cells as {SUPPRESSED!r} and add an Annex B "
                               f"line. Edition 91 did exactly this and needed no "
                               f"correction."),
                })

        # A row that names a contract month while citing a series that rolls.
        # The label is then a claim about a contract the price may not be from.
        if CONTRACT_LABEL_RE.search(row_text) and CONTINUOUS_TICKER_RE.search(row_text):
            findings.append({
                "kind": "contract-label-over-continuous-series",
                "repairable": False,
                "where": f"table {ti}, row starting {texts[0][:40]!r}",
                "hedge": CONTINUOUS_TICKER_RE.search(row_text).group(0),
                "detail": row_text[:220],
                "remedy": ("A continuous series rolls between contracts without "
                           "flagging it, so it cannot support a contract-month label. "
                           "Pull the dated ticker via scripts/futures_change.py."),
            })

    order = {"hedged-figure-in-60-second-read": 0,
             "contract-label-over-continuous-series": 1,
             "hedged-figure-in-table": 2}
    findings.sort(key=lambda f: order.get(f["kind"], 9))
    return findings


def repair(html: str, findings: list) -> tuple:
    """Blank the figure cells of repairable findings. Returns (html, count).

    Deliberately conservative: every non-note figure cell in a flagged row is
    suppressed, not just the one that is wrong. Over-suppression costs a reader
    one cell that the note already explains; under-suppression is the failure
    this script exists to stop.

    On page count: "see note" is eight characters and can be a byte or two
    longer than the figure it replaces, so this does not guarantee a shorter
    document — an earlier version of this comment claimed it did, which the
    tests disproved. What makes it safe is that the caller re-renders and
    verify_edition.py then re-checks the four-page requirement, so an overflow
    is caught the same way any other overflow is. The growth is at most a few
    bytes per cell and is bounded by the test suite.
    """
    changed = 0
    for f in findings:
        if not f.get("repairable") or f["row"] not in html:
            continue
        row = f["row"]
        new_row, cursor = [], 0
        for i, m in enumerate(CELL_RE.finditer(row)):
            if i in f["cells"]:
                new_row.append(row[cursor:m.start(3)])
                new_row.append(SUPPRESSED_HTML)
                cursor = m.end(3)
        new_row.append(row[cursor:])
        rebuilt = "".join(new_row)
        if rebuilt != row:
            html = html.replace(row, rebuilt, 1)
            changed += 1
    return html, changed


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--html", default="build/briefing.html")
    ap.add_argument("--repair", action="store_true",
                    help="blank the figure cells of repairable findings in place")
    args = ap.parse_args()

    path = Path(args.html)
    if not path.is_file():
        print(f"  no HTML at {path} — nothing to check")
        return 2
    html = path.read_text(encoding="utf-8", errors="replace")

    findings = scan(html)
    if not findings:
        print("  PASS  no figure is published against its own caveat")
        return 0

    print(f"  {len(findings)} figure finding(s):\n")
    for f in findings:
        print(f"  [{f['kind']}] {f['where']}")
        print(f"      hedge:  {f['hedge']!r}")
        print(f"      row:    {f['detail']}")
        print(f"      remedy: {f['remedy']}")
        print()

    if args.repair:
        html, n = repair(html, findings)
        if n:
            path.write_text(html, encoding="utf-8")
            print(f"  repaired {n} row(s) in {path} — re-render before publishing")
        unrepairable = [f for f in findings if not f.get("repairable")]
        if unrepairable:
            print(f"  {len(unrepairable)} finding(s) cannot be repaired mechanically "
                  f"and still need attention")
            return 3
        return 0

    return 3


if __name__ == "__main__":
    raise SystemExit(main())
