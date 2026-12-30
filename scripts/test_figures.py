"""Pin the figure-accuracy checks. Run: python3 scripts/test_figures.py

The cases are built from what editions 91, 92 and 93 actually published, not
from invented examples. Edition 92 printed Henry Hub at -11.80% and Brent at
-2.68%, both wrong, both corrected on edition 93's page 1 — while saying in the
same table that neither was taken at face value. Edition 91 had faced the same
question a day earlier and printed "see note" instead, and never needed a
correction.

So the fixtures below are those two rows. A change that lets the edition-92
shape through, or that rejects the edition-91 shape, has broken the thing these
scripts exist for.

The network call in futures_change.py is the one part not exercised here: the
briefing fetches Yahoo from the GitHub runner every morning, and the chart
payload is injected as a fixture so every decision is tested offline.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_figures as CF  # noqa: E402
import futures_change as FC  # noqa: E402

failures = 0


def ok(label, passed, detail=""):
    global failures
    failures += not passed
    print(f"{'PASS' if passed else 'FAIL'}  {label}")
    if not passed and detail:
        print(f"      {detail}")


# --- futures_change: the comparison that caused the correction ---------------
# Real figures from edition 93's own explanation: NGF7 (January) $3.543 -> $3.444
# and NGG27 (February) $3.181 -> $3.125. Edition 92 compared $3.543 against
# $3.125 and got -11.80%.
NGF7 = {"2026-12-23": (3.543, 41_000), "2026-12-24": (3.444, 18_000),
        "2026-12-28": (2.949, 13)}
NGG27 = {"2026-12-23": (3.181, 55_000), "2026-12-24": (3.125, 30_000),
         "2026-12-28": (2.746, 1_923)}

r = FC.change_within_contract("NGF27.NYM", "2026-12-23", "2026-12-24", NGF7)
ok("January contract compares against itself: -2.79%",
   r["status"] == "ok" and abs(r["pct"] + 2.794) < 0.01, str(r))

r = FC.change_within_contract("NGG27.NYM", "2026-12-23", "2026-12-24", NGG27)
ok("February contract compares against itself: -1.76%",
   r["status"] == "ok" and abs(r["pct"] + 1.761) < 0.01, str(r))

# The -11.80% is not expressible: every call is scoped to one ticker, so there
# is no argument shape that pairs January's base with February's print.
r = FC.change_within_contract("NG=F", "2026-12-23", "2026-12-24", NGF7)
ok("the continuous series is refused outright",
   r["status"] == "refused" and "rolls between contracts" in r["reason"], str(r))
ok("and the refusal names the specific fix",
   "NGG27.NYM" in r.get("reason", ""), str(r))

r = FC.change_within_contract("NGG27.NYM", "2026-12-23", "2026-12-25", NGG27)
ok("a date with no close is indeterminate, not substituted",
   r["status"] == "indeterminate" and "see note" in r["reason"], str(r))

r = FC.change_within_contract("natgas", "2026-12-23", "2026-12-24", NGG27)
ok("a ticker with no month letter is refused",
   r["status"] == "refused" and "month letter" in r["reason"], str(r))

# Edition 93 found NGF7 printing $2.949 on 13 lots while NGG27 traded 1,923.
r = FC.change_within_contract("NGF27.NYM", "2026-12-24", "2026-12-28", NGF7)
ok("an expiring contract's thin print is flagged",
   r["status"] == "ok" and "thin" in r, str(r))
ok("a large same-contract move asks for a reason, not a rejection",
   "note_required" in r and r["status"] == "ok", str(r))

f = FC.pick_front(["NGF27.NYM", "NGG27.NYM"], "2026-12-28",
                  {"NGF27.NYM": NGF7, "NGG27.NYM": NGG27})
ok("front month is decided by volume, not the calendar",
   f["status"] == "ok" and f["front"] == "NGG27.NYM", str(f))

ok("contract month reads off the ticker",
   FC.contract_month("NGG27.NYM") == "February"
   and FC.contract_month("NGF27.NYM") == "January"
   and FC.contract_month("NG=F") is None)

# --- check_figures: the edition-92 row versus the edition-91 row -------------
ED92_ROW = """
<table>
<thead><tr><th>Instrument</th><th>Level</th><th>Chg</th><th>Note</th></tr></thead>
<tbody>
<tr><td>WTI crude (Feb/G7)</td><td>$80.93</td><td>-0.44%</td>
    <td>Wed anchor $81.29 re-confirmed exactly; a clean reconciliation.</td></tr>
<tr><td>Henry Hub natgas (Jan/NGF7)</td><td>$3.125</td><td>-11.80%</td>
    <td>Unusually large for a session whose volume fell only approx. 35% - may be a
        genuine weather-driven move or a front-month-expiry effect; no independent
        confirmation found.</td></tr>
</tbody>
</table>
"""

ED91_ROW = """
<table>
<thead><tr><th>Instrument</th><th>Level</th><th>Chg</th><th>Note</th></tr></thead>
<tbody>
<tr><td>Henry Hub nat gas (Jan/NGF7)</td><td>$3.543/mmBtu</td><td>see note</td>
    <td>A fresh vendor pull showed Tue's own base at $3.579, not the $3.489 this
        report published last edition - day-over-day change is indeterminate pending
        reconciliation</td></tr>
</tbody>
</table>
"""

f92 = CF.scan(ED92_ROW)
ok("edition 92's row is caught",
   any(x["kind"] == "hedged-figure-in-table" for x in f92), str(f92))
ok("and the clean WTI row in the same table is not",
   len([x for x in f92 if x["kind"] == "hedged-figure-in-table"]) == 1, str(f92))
ok("the catch is marked repairable",
   all(x["repairable"] for x in f92 if x["kind"] == "hedged-figure-in-table"))

f91 = CF.scan(ED91_ROW)
ok("edition 91's row passes — the figure was already withheld",
   not [x for x in f91 if x["kind"] == "hedged-figure-in-table"], str(f91))

# The note legitimately quotes prices while explaining the doubt. That must not
# be read as the published claim, or every correctly-handled row would trip.
ok("a price inside the explanatory note is not the published figure",
   not [x for x in f91 if x["kind"] == "hedged-figure-in-table"])

# --- the 60-second read, where edition 92 did the damage --------------------
SIXTY = """
<h2>60-second read</h2>
<ol>
<li>Major indices pulled back modestly, S&amp;P 500 -0.16% to 7,418.97.</li>
<li>Henry Hub natural gas plunged approx. -11.80% on very thin holiday-session
    volume; Brent's own -2.68% also carries a flagged risk of contract-roll
    distortion - both treated with caution rather than taken at face value.</li>
</ol>
<h2>1. Market recap</h2>
"""
fs = CF.scan(SIXTY)
hed = [x for x in fs if x["kind"] == "hedged-figure-in-60-second-read"]
ok("a hedged figure in the 60-second read is caught", len(hed) == 1, str(fs))
ok("it points at the right item", hed and "item 2" in hed[0]["where"], str(hed))
ok("and it is NOT auto-repairable (prose needs judgment)",
   hed and hed[0]["repairable"] is False)

CLEAN_SIXTY = """
<h2>60-second read</h2>
<ol>
<li>Major indices pulled back modestly, S&amp;P 500 -0.16% to 7,418.97.</li>
<li>A contract-mixing error explains two editions' worth of flagged Henry Hub
    anomalies (see correction above).</li>
</ol>
<h2>1. Market recap</h2>
"""
ok("a ranked item that cites a correction without quoting a doubtful figure is clean",
   not [x for x in CF.scan(CLEAN_SIXTY)
        if x["kind"] == "hedged-figure-in-60-second-read"],
   str(CF.scan(CLEAN_SIXTY)))

# --- a contract label resting on a series that rolls ------------------------
ROLLING = """
<table>
<thead><tr><th>Instrument</th><th>Level</th><th>Chg</th><th>Note</th></tr></thead>
<tbody><tr><td>Henry Hub (Jan/NGF7)</td><td>$3.125</td><td>-11.80%</td>
<td>Pulled from NG=F daily history.</td></tr></tbody>
</table>
"""
fr = CF.scan(ROLLING)
ok("a contract label over a continuous series is caught",
   any(x["kind"] == "contract-label-over-continuous-series" for x in fr), str(fr))

# --- false-positive guard: an unknown CAUSE is not a doubtful NUMBER --------
# Edition 90's real item 2. The -7.36% was correct and was never corrected;
# "unresolved" described why the stock moved, not whether the figure was right.
# An earlier hedge list flagged this, and the cheapest way for the generation
# step to clear such a flag is to delete the word "unresolved" — which would
# train the briefing out of admitting what it does not know. Replaying the list
# over seven real editions is what surfaced it.
ED90_ITEM = """
<h2>60-second read</h2>
<ol>
<li>Quantum names took the session's sharpest hits (Rigetti -10.88%, IonQ -9.74%);
    Ciena plunged -7.36% with no catalyst found anywhere, a new unresolved
    single-stock thread.</li>
</ol>
<h2>1. Market recap</h2>
"""
ok("an unexplained move honestly labelled is not flagged",
   not CF.scan(ED90_ITEM), str(CF.scan(ED90_ITEM)))

# And the edition-92 item must still be caught after that narrowing.
ok("edition 92's item 2 is still caught by claims about the number itself",
   [x for x in CF.scan(SIXTY) if x["kind"] == "hedged-figure-in-60-second-read"],
   str(CF.scan(SIXTY)))

# --- false-positive guard ---------------------------------------------------
PROSE = """
<table>
<thead><tr><th>Item</th><th>Status</th><th>Note</th></tr></thead>
<tbody><tr><td>Banxico successor</td><td>pending</td>
<td>Unconfirmed speculation naming Finance Secretary Edgar Amador Zamora; Banxico's
own site remained unreachable.</td></tr></tbody>
</table>
"""
ok("a hedged row carrying no published figure does not trip the check",
   not CF.scan(PROSE), str(CF.scan(PROSE)))

# --- repair -----------------------------------------------------------------
repaired, n = CF.repair(ED92_ROW, f92)
ok("repair rewrites exactly one row", n == 1, f"n={n}")
# Assert what the reader sees, not the raw markup: repair writes a
# non-breaking marker so it cannot wrap in a narrow column, and text_of is what
# turns that back into "see note".
ok("the doubtful figures become 'see note' as rendered",
   CF.text_of(repaired).count("see note") == 2 and "-11.80%" not in repaired
   and "$3.125" not in repaired, repaired)
ok("and the marker is non-breaking so it cannot wrap mid-phrase",
   repaired.count(CF.SUPPRESSED_HTML) == 2 and "&nbsp;" in repaired, repaired)
ok("the explanatory note survives untouched",
   "no independent\n        confirmation found" in repaired
   or "no independent" in repaired, repaired)
ok("the clean WTI row is untouched",
   "$80.93" in repaired and "-0.44%" in repaired, repaired)
ok("re-scanning the repaired table is clean",
   not [x for x in CF.scan(repaired) if x["kind"] == "hedged-figure-in-table"],
   str(CF.scan(repaired)))
# The marker can be longer than the figure it replaces, so repair is bounded
# rather than strictly shrinking; the four-page requirement is re-checked by
# verify_edition.py after the re-render. What is guaranteed is that each
# repaired cell writes at most the marker and removes whatever was there, so
# growth cannot exceed the markers themselves. This pins that, so a future
# change cannot turn a suppression into a page-filling expansion.
_cells_repaired = 2
ok("repair cannot grow the document beyond the markers it writes",
   len(repaired) - len(ED92_ROW) <= _cells_repaired * len(CF.SUPPRESSED_HTML),
   f"{len(ED92_ROW)} -> {len(repaired)}")

# Prose findings must survive a repair pass rather than be silently dropped.
_, n0 = CF.repair(SIXTY, CF.scan(SIXTY))
ok("repair leaves 60-second-read prose alone", n0 == 0, f"n={n0}")

print(f"\n{failures} failure(s)")
sys.exit(1 if failures else 0)
