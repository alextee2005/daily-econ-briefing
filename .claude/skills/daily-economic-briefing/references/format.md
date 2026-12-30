# Format, layout and charts

## Document structure (locked)

1. Title + meta line (date, window, research cutoff, edition number)
2. Correction box — **corrections only**, and only on an edition that has one.
   A figure published in an earlier edition that turned out to be wrong, or a
   premise-level correction (a date, a person, an event that did or didn't
   happen). Terse: what was published, what it should have been. Most
   editions omit the box entirely. Assumptions and status notes do **not**
   belong here any more — they go to Annex A, where a reader can find them if
   they want them. A correction stays on page 1 because a reader who acted on
   yesterday's wrong number will not go looking in an annex for the news.
3. **60-second read** — exactly 5 ranked items, the interpretation layer
4. **1 Market recap** — snap-grid tiles + paragraph, then **sector
   performance**: the SPDR sector-ETF chart and the narration of how each
   sector did. All sector and ETF material lives here.
5. **2 Equities and earnings** — LEAD, largest section, and **purely
   single-stock**: movers chart, movers table, earnings, guidance, analyst
   actions. No sector or ETF commentary — if a sentence is about a sector
   rather than a name, it belongs in section 1.
6. **3 Macro, policy and rates** — condensed: policy-rate table + prose
7. **4 Commodities and FX** — levels table + prose. Hard assets and FX only
8. **5 Derivatives, volatility and positioning** — condensed, no credit
9. **6 The day ahead** — catalysts table + "sector setup we take into
   [session]" bullets. Forward-looking, so it stays here rather than moving
   to section 1 with the rest of the sector material.
10. *(page break — see "Where the annex starts" below; present on most
    editions, dropped on a spillover edition)*
11. **Annex A** — assumptions, status notes, and the full record of any
    correction, two columns
12. **Annex B** — what could not be verified, two columns
13. **Annex C** — numbered sources, three columns
14. Method note

Sources are numbered inline as small blue superscript `[n]` pointing to Annex C.
Never put URLs in the body.

## CSS baseline

Stable across many editions; don't tighten it without evidence of overflow.

- Letter; margins `1in` top/bottom, `13mm` left/right. **Set margins in exactly
  one place** — either CSS `@page` or Playwright's `page.pdf()` option, never
  both, or they stack and double.
- Body 8.0pt / line-height 1.20, serif, `text-align: justify`; `p` margin-bottom
  2.4px
- Reset `text-align: left` on h1/h2/h3, table cells, tiles, the meta line and
  the Annex column lists — justifying short cells or narrow multi-column lists
  looks worse, not cleaner
- h1 14.5pt; h2 9.1pt (margin 4px 0 1.6px 0); h3 7.9pt (margin 2.4px 0 1px 0)
- Tables 7.4pt, 1.8px cell padding, margin-bottom 3px
- Tiles: 7.4pt label / 9.4pt value / 7.3pt change; padding 2px 4px; grid
  margin-bottom 3.5px
- `ul.bullets li` margin-bottom 1.4px
- Annex A and Annex B: 2 columns @ 7.1pt, `break-inside: avoid` per `li`
- Annex C: 3 columns @ 5.5pt

`assets/template.html` has this as a working skeleton.

## Layout traps

- **At most one forced `page-break-before` in the document** — immediately
  before Annex A, and on a spillover edition not even that (see "Where the
  annex starts"). Sections 1–6 always flow naturally. A stray *extra* break
  shows up as a 5-page PDF where one page is mostly blank with a section
  starting fresh on the next despite obvious room remaining. `grep -n
  pagebreak` before troubleshooting anything else: the count should be 1, or 0
  on a spillover edition, never 2.
- **Every table's header row goes in `<thead>`**, so that a table running onto
  a second page repeats its header there. Without it the continuation page
  shows bare rows and the reader has to page back to learn what the columns
  are.

  This reverses an older rule in this file, which said `<thead>` pushed the
  layout to five pages and that header rows must stay plain `<tr>`. Measured
  against the Chromium this pipeline actually renders with, on a document
  whose table straddles a page break: plain `<tr>` and `<thead>` both produce
  the same page count, and only `<thead>` repeats the header. The note was
  true of an older build; it is not true now, and leaving it would have kept a
  real defect in place to avoid a cost that no longer exists. Re-measure before
  reversing it again.
- The `~` character renders as a minus-like glyph at these point sizes. Write
  "approx." from the start; the late-added line outside the main drafting pass
  is where a stray one usually slips in.

## Dates and numbers in the body

**Dates: `d MMM yyyy`.** Day as written with no leading zero, three-letter
month, four-digit year — `9 Dec 2026` and `17 Dec 2026`, not `9 December 2026`
and not `Dec 9`. A date range inside one month states the month once:
`3–4 Dec 2026`. In a table's Date column the year may be dropped where every
row is in the current year, but the `d MMM` order never changes.

**A weekday prefix does not exempt a date.** The first edition under this rule
left exactly one long-form date in its body — "confirmed for Thursday 17
December 2026" — which suggests the weekday made it read as the masthead's
form. Write `17 Dec 2026`, or `Thu 17 Dec 2026` where the weekday earns its
place, as the window line already does.

**This applies to the body only.** The document's title block — the `<h1>` and
the `.meta` line under it carrying the edition date, window, cutoff and edition
number — keeps the long form it has always used (`Tuesday 15 September 2026`).
That line is the masthead and reads as one; the rule exists for the dates
scattered through sections 1–6 and the annexes, where a consistent short form
is what makes them scannable.

**Numbers: decimals, never fractions.** A quantity is written `0.50`, not `½`;
`0.875`, not `7/8`. A Treasury quote in 32nds is converted before it is
printed — `99-16` becomes `99.50` — because the 32nds convention is unreadable
to anyone who does not already know it, and this briefing is read by someone
who wants the number.

Three things are fraction-*shaped* and are deliberately left alone, because
they are not quantities:

| left as-is | why |
|---|---|
| `25/25 sources clean` | a tally. "1.00 sources clean" says nothing |
| `Dec 7/8` | two dates, not one number |
| `Friday half-day` | a kind of trading session, not a measurement |

## A figure you doubt is not a figure you publish

**If you hedge a number in writing, that number does not appear as a figure.**
Write the caveat in the Note column, render the Level or Chg cell as
`see note`, and add an Annex B line. Never put a hedged number in the
60-second read.

This is the one rule with a page-1 correction behind it. Edition 92 published
Henry Hub at `-11.80%` and Brent at `-2.68%`, and in the same table called them
"not taken at face value" with "no independent confirmation found" — naming
contract-roll distortion as the likely cause and publishing anyway, deferring
verification to the following session. Edition 93 corrected both on page 1. The
Henry Hub figure had compared January's base against February's print; Brent's
real move was `+0.17%`, not `-2.68%`.

Edition 91 had met the identical question one day earlier and answered it
correctly: Chg read `see note`, the row said "day-over-day change is
indeterminate pending reconciliation", and the level — a sound close — stayed.
That edition has never needed a correction. A reader lost one cell out of
roughly sixty figures and nothing else.

So the choice is never between a wrong number and no briefing. **The unit of
suppression is the figure, not the edition.** A briefing with one cell reading
`see note` is a complete briefing; do not hold the report back over a doubtful
number, and do not publish the number to avoid holding back the report.

Hedging a change does not oblige you to withhold the level, and withholding one
cell does not oblige you to withhold the row. Say in the note which figure is in
doubt and why.

`scripts/check_figures.py --html build/briefing.html` finds these before the
render; it must exit clean before you finish.

## Futures: one contract, both dates

**Every futures change comes from `scripts/futures_change.py`.** Pass the dated
contract ticker, never a continuous series:

```
python3 scripts/futures_change.py --ticker NGG27.NYM --base 2026-12-23 --compare 2026-12-24
```

A continuous series (`NG=F`, `CL=F`, `BZ=F`) stitches successive contracts
together and rolls between them without flagging the roll, so two prints from it
can belong to two different contracts. That is exactly how edition 92's
`(Jan/NGF7)` label ended up over a February price. The script refuses those
tickers rather than answering with a number that might span a roll.

Every row of the commodities table already carried a contract month before this
happened — the discipline was written down and visible. What was missing is that
the label was *asserted*, never checked against the fetch, so it lent false
confidence to the figure and handed the next edition a base it had no right to
trust. The script removes the choice: a change is returned only when both dates
come from the same ticker.

When a roll is plausible, ask which contract is actually trading:

```
python3 scripts/futures_change.py --front NGF27.NYM NGG27.NYM --on 2026-12-28
```

The operational front month is the one with the volume, not the one the calendar
names. On 28 Dec 2026 the January contract printed `$2.949` on 13 lots while
February traded 1,923 — quoting January as "front month" would have been the
next instance of the same family.

## The policy-rate table (Section 3)

Other central banks' rates go in a table, not in prose. A paragraph that walks
the reader through six banks' levels is the least readable thing in the
document and the easiest to leave stale.

| Central bank | Policy rate | Last change | Next decision |
|---|---|---|---|

The Fed goes first as the anchor to compare against, then whichever of the
BoE, BoJ, ECB, SNB, Norges Bank, Riksbank, RBA, BoC and Banxico the window
actually touches. Eight to ten rows is the working range. A bank with no
verified current rate gets the row with that cell marked unavailable and an
Annex B entry — dropping the row hides the gap.

**This replaces the prose that used to carry those levels; it is not added on
top of it.** Section 3's prose keeps what a table cannot hold: what moved
inside the window, vote splits, the divergence that matters, the one bank
whose guidance changed. Net page impact should be roughly neutral. If page 3
overflows anyway, cut rows that had no news in the window before cutting any
prose.

Policy rate and next decision are live facts — verify both fresh every run.
Last change is settled history once its date has passed, so it carries
forward. See "Verify before you build" in SKILL.md.

## Where the annex starts

Four pages is the hard limit, and it has not moved. What has changed is where
the briefing is allowed to put them.

- **Sections 1–6 end on page 3** (the common case): keep the forced break. The
  annex opens a clean page 4, exactly as before.
- **Sections 1–6 spill onto page 4**: **delete the `pagebreak` div and
  re-render.** The annex then follows the spillover down the same page instead
  of being shoved onto a fifth. Space on page 4 is shared between the two
  rather than reserved for the annex.
- **Still five pages with the break gone**: now trim, in this order — sector
  table rows with no news in the window, then the optional third chart, then
  prose. Trimming is the last resort, not the first.

This cannot be expressed in CSS: no print rule says "break only if what
follows would otherwise start a new page anyway". It is a decision taken at
render time, which is why step 5 of the workflow reads the page images rather
than trusting the page count. Get it the wrong way round and the failure is
quiet — a 5-page PDF with a half-empty page 4, which is also what a stray
extra break looks like.

## Filling a short page 3

Two blocks belong at the end of Section 6 by default on any single-session or
weekend-window edition: the known-catalysts table and the sector-setup bullets.
If page 3 still runs short after those, add an optional "Commodities & FX
levels" table (~13 rows) at the end of Section 4. It's genuinely
general-purpose — reach for it when content alone doesn't fill the page, not on
a schedule.

Expect to need this less often now that section 1 carries the sector chart and
narration. A short page 3 and a spillover onto page 4 are opposite problems
with opposite fixes, and this section is only ever the answer to the first.

## Chart selection

Two charts are fixed, and their placement is no longer editorial:

| Chart | Section | Always? |
|---|---|---|
| SPDR sector-ETF performance | **1 Market recap** | yes |
| Single-stock movers bar | **2 Equities** | yes |

The sector chart lives with the sector narration, which is the whole point of
it being in section 1. The movers bar stays with the names.

Cap an outlier movers bar at a fixed axis max with a value-label annotation
only when one mover is an order of magnitude larger than the rest; a 2–3x
spread doesn't need it. For the sector chart, a single-day bar is the default;
use a grouped day-over-day bar on a multi-session or weekend window.

### The optional third chart

Only when positioning or volatility is genuinely the day's dominant story —
not merely present, and not as a way to fill a short page. It goes in the
section it belongs to, not in section 1 or 2:

| Situation | Third chart | Section |
|---|---|---|
| Fresh CFTC CoT data (Mon/weekend window) | Asset-manager vs. leveraged-funds net position across ES/NQ/RTY, normalized as % of open interest so the indices are comparable | 5 Derivatives |
| One dominant earnings print with clean implied-vs-realized data | Three-bar implied / historical-average / realized move | 2 Equities |
| Holiday/preview edition, no fresh data | VIX futures term structure with event annotations | 5 Derivatives |

Three charts is real pressure on a four-page document. It is the first thing
to drop when the page budget is tight — before any prose, after sector table
rows with no news. No chart may duplicate a table, which applies to the third
one most of all.
