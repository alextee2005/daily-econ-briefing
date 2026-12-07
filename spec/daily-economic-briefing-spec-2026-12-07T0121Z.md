# Daily Economic Briefing — Standing Spec (v3)

Source of truth for the recurring Daily Economic Briefing. This version is
driven by a **GitHub Actions workflow** in `alextee2005/daily-econ-briefing`
(`.github/workflows/briefing.yml`), which runs Claude Code headlessly, commits
the PDF, and lets the existing delivery workflow forward it to Telegram.

Everything about *content*, *format*, *sourcing*, and *production* below is
carried forward unchanged from v2 — it took 21 editions to work out and remains
correct. Only the "how this runs" section has been rewritten to match the
pipeline that now executes it.

## How this runs (do not re-derive — this is already wired up)

Each weekday the workflow fires, decides whether there is anything to cover,
installs the toolchain, and invokes the `/daily-economic-briefing` skill
(vendored at `.claude/skills/daily-economic-briefing/`) with this spec as its
instructions. The run is **non-interactive** — there is nobody to ask. If a
figure cannot be verified, it goes in Annex B.

What the workflow hands each run, and what each run must produce:

1. **Inputs, supplied in the prompt:** the path to this spec (always the newest
   `spec/daily-economic-briefing-spec-<ISO>.md`), the edition date, the research
   window, and the list of NYSE sessions covered. Trust these over your own
   date arithmetic — but still run `date -u` and sanity-check.
2. **Output 1 — the PDF:** written to
   `editions/Daily_Economic_Briefing_YYYY-MM-DD.pdf`. A verification step then
   checks it is exactly 4 pages, that `check_refs.py` passes, and that there are
   zero stray `~` characters. Fix these before finishing, not after.
3. **Output 2 — the next spec:** written to a new
   `spec/daily-economic-briefing-spec-<ISO>.md` (the exact path is given in the
   prompt). This is the full spec carried forward, with standing facts
   re-verified, a new edition-log row appended, older editions condensed per the
   log's own convention, and open threads updated. You have free rein over its
   content — but it is the *only* instructions the next run will get, so never
   truncate a section or drop a rule you did not deliberately decide to change.
4. **Do not run any `git` command.** A later workflow step commits and pushes.
   Delivery to Telegram is handled downstream; there is no in-chat delivery step
   and no file to send.
5. **The environment is already prepared.** Chromium is installed and
   `CHROMIUM_PATH`/`PLAYWRIGHT_BROWSERS_PATH` is set — do **not** run
   `playwright install`. matplotlib and `pdftoppm` (poppler-utils) are present.

Operational setup (secrets, how to trigger a manual run, how to recover from a
failed run) lives in `docs/RUNBOOK.md`, not here.

## Two header details worth re-stating (both got wrong in earlier editions, plus a third caught at edition 64)

- **The document's date line is the EDITION date, not the session it covers.**
  Editions 20 and 21 both read "Tuesday 15 September 2026" and "Wednesday 16
  September 2026" matching their filenames; edition 22 used the session date
  instead and so carried the same headline date as edition 21. The window line
  is where the sessions covered belong, not the date line. This has now been
  applied correctly for **fifty-six straight editions (33 through 78)** —
  treat as settled. Edition 78 read "Monday 7 December 2026," covering Friday
  4 December's session (plus the intervening, trade-free weekend) — confirmed
  correct (`date -d "2026-12-07" +%A` = Monday).
- **The window line must start at the given research-window start, not
  earlier.** Edition 23 was given a window starting 2026-09-16 20:00 ET and
  printed "Tue 15 Sept close/AH," which claimed a session the previous edition
  already covered. Edition 29 phrased this as "Window: Thu 24 Sept 20:00 ET –
  Sun 27 Sept 20:22 ET (Fri 25 Sept close/AH + weekend)" — stating the given
  window bounds first and the actual session covered in parenthetical, which
  reads cleanly and avoids both traps. Editions 30 through 78 all reused the
  same pattern — now confirmed clean across **fifty consecutive editions**.
  Edition 78 phrased it "Window: Thu 3 Dec 2026 20:00 ET – Sun 6 Dec 2026
  20:21 ET (Fri 4 Dec close/AH + weekend, the window's one NYSE session)" —
  continuing the pattern cleanly on a weekend-gap edition. No further
  confirmation needed; treat this as settled.
- **NEW trap caught at edition 64: the date line's weekday NAME can be wrong
  even when the date itself and the date-vs-session rule above are both
  followed correctly.** Edition 63's own PDF (re-read directly at edition 64
  by extracting its first page) printed the date line "Thursday 13 November
  2026." 13 November 2026 is actually a **Friday**, confirmed directly via
  the system calendar (`date -d "2026-11-13" +%A`). Edition 64 disclosed this
  via a correction box on page 1 and the full record in Annex A. **Add a
  direct weekday-vs-date sanity check to the production checklist on every
  edition going forward:** before typing the date line, run `date -d
  "<edition-date>" +%A` and compare the result to the weekday word you are
  about to write. Editions 66 through 78 all ran this check and found it
  clean every time — **edition 78 confirmed `date -d "2026-12-07" +%A` =
  Monday, `date -d "2026-12-04" +%A` = Friday (session covered), `date -d
  "2026-12-03" +%A` = Thursday (previous cutoff), and `date -d "2026-12-06"
  +%A` = Sunday (window end), all matching the date line and window
  parenthetical.** This trap is not confined to a prior edition's published
  PDF — it can also live in this spec's own carried-forward research prose
  (edition 76 found and corrected one such instance in its own notes about
  Huang's testimony date). **Lesson reinforced: sanity-check weekday names
  generally wherever they appear in prose, not only on the date line.**
  Continue running this check every edition.
- **Trap caught at edition 68, reinforced at edition 77 in a new shape: this
  report's own drafting process (or an independently-fetched price) can
  produce a coincidental collision that looks like a ticker-swap error but
  isn't.** Edition 67 reported Wednesday 18 November's chip-rally movers as
  "Broadcom +5.31% to $530.14 and AMD +3.64% to $354.05" when the two names
  were actually **swapped** (confirmed and corrected at edition 68). Edition
  77 hit a related-looking but genuinely different trap: Broadcom (AVGO) and
  Applied Materials (AMAT) closed Thursday 3 December at the **identical
  price, $344.08** — a coincidence this report's own ticker-swap history made
  worth independently re-verifying. Two separate direct fetches confirmed
  both prices were genuinely correct and distinct closes that happened to
  land on the same number — not a swap. **Lesson for every future edition:
  when two different tickers show the identical price, don't assume either a
  swap or a coincidence — verify each independently from its own prior-close
  basis before publishing either way.** **Edition 78 found no new instance of
  either flavor of this trap** (AVGO and AMAT diverged again Friday to
  $317.18 and $321.60 respectively, so the coincidence did not recur); the
  per-ticker individual-fetch discipline continues to be applied on every
  dense multi-name cluster regardless.

## Schedule
Run every weekday. Pick the trigger's local time so the effective research
cutoff lands roughly 4 hours after the US market close (20:15 ET) — during
US daylight time that's 00:00 UTC; adjust for standard time. **US daylight
time ended Sunday 1 November 2026, as scheduled — remains a resolved, settled
transition.** **From edition 54 onward, use EST (UTC-5) for all ET/UTC
conversions** until DST resumes — conventionally the second Sunday in March
(expected March 2027; still not independently verified this far out, so don't
cite it as confirmed until closer to the event). On Mondays (or after any
gap), cover the full window back to the previous edition's cutoff, including
the weekend. **Edition 78 was itself such a Monday/weekend-gap edition**: its
window (Thu 3 Dec 20:00 ET – Sun 6 Dec 20:21 ET) spanned Friday 4 December's
session plus the trade-free weekend, with no missed prior session to catch up
on. **Thanksgiving (Thursday 26 November 2026) and the following half-day
session (Friday 27 November) remain SETTLED.** **Veterans Day (Wednesday 11
November 2026) remains resolved/closed history.** **No new US holiday fell
inside editions 74 through 78's windows** (30 November through 6 December
were all ordinary trading days or a trade-free weekend); the next US market
holiday is Christmas (Friday 25 December 2026, NYSE closed) — now about
eighteen days out as of this edition's date (7 Dec), inside the three-week
mark. Worth a dedicated early-December half-day-schedule confirmation
attempt at the next edition or two (NYSE's own calendar already lists the
holiday itself, per edition 65's prior confirmation, but the preceding
half-day, if any, hasn't been independently reconfirmed recently).

## Standing facts — settled ones carry forward, live ones verify fresh

**Read this before working the list below.** Standing facts are in two tiers
and they get different treatment. The old rule — re-verify everything, every
edition — was right about the live ones and wasteful about the rest: by
edition 47 the Fed Chair had been directly re-confirmed eighteen editions
running, unchanged every time, and that fetch displaced research that had
somewhere to go.

- **Live — verify fresh from a primary source every edition.** A moving value
  or a scheduled next change: current policy rates, upcoming meeting dates,
  rate-path odds, whether a scheduled event has happened yet, government
  funding status and its expiry, and every open thread below.
- **Settled — carry forward, do not re-verify.** Qualifies only when both
  hold: directly confirmed unchanged on three or more consecutive editions,
  *and* changeable only through a discrete announced event that the day's own
  research would surface anyway. Entries below marked SETTLED are done;
  do not spend a fetch on them.

A settled entry re-opens on exactly three triggers, and otherwise not at all:
a **contradiction** surfaced by any research pass (verify before drafting);
its **named expiry** landing; or the **monthly audit** — on the first edition
of each calendar month, re-confirm every settled entry directly, then record
the date. That is one sweep a month instead of one a day, so a change nobody
reported still surfaces within weeks rather than never. **The December 2026
monthly audit was completed at edition 75** (all ten central-bank rows
reconfirmed, no contradictions; two sourcing refinements only — BoJ's latest
decision clarified as a HOLD, Norges Bank's decision-date clarified as 23
Sept). The Fed Chair was also re-confirmed directly via federalreserve.gov as
part of the same sweep. **Editions 76 through 78 did not re-run the audit**
(not due again until January 2027) and found no contradiction on any settled
row during any of the three editions' own research. **The January 2027
monthly audit falls on whichever edition covers the first NYSE session on or
after 1 January 2027.**

A date does not promote itself. A future meeting date stays live until it
passes; only afterwards is it settled history. When you do promote something,
write the date and source of its last direct confirmation and the event that
would invalidate it — a tier with no audit trail is just an assumption.

- **SETTLED — the September 2026 FOMC meeting (15–16 Sept) is fully resolved
  and does not need re-verifying again:** the Committee raised the federal funds
  target range 25bp to 3.75%–4.00% on Wednesday 16 Sept 2026, unanimous 12-0, the
  first hike since 2023.
- **SETTLED — FOMC minutes from the Sept 15-16 meeting, closed as of edition
  37, do not re-derive:** released Wednesday 7 October 2026, 2:00pm ET, read
  directly against federalreserve.gov. Vote was unanimous 12-0 with no dissent
  recorded.
- **SETTLED — the October 27-28, 2026 FOMC meeting is fully resolved, closed
  thread, do not re-verify again:** the Committee **held** the federal funds
  target range at 3.75%-4.00% on Wednesday 28 October 2026, confirmed directly
  against federalreserve.gov's own press release text at edition 52,
  re-confirmed again at edition 54's and edition 75's monthly audits, no
  change either time. Vote 10-2 — a hawkish dissent (Governor Lisa Cook and
  Cleveland Fed President Beth Hammack, both preferring +25bp). **Next
  meeting: 8-9 December 2026, an SEP meeting — now imminent, falling just
  past edition 78's own window (which ended Sunday 6 Dec); very likely to
  land inside edition 79's or 80's window instead.**
- **SETTLED (historical) — FOMC minutes from the 27-28 October meeting,
  closed as of edition 67, do not re-derive.** Released Wednesday 18 November
  2026, 2:00pm ET. Beyond the already-known 10-2 vote, the minutes describe
  most participants supporting the hold while "some" favored a 25bp hike; the
  "vast majority" saw inflation upside risks, and many participants explicitly
  flagged the AI capital-spending buildout as a material inflation risk. The
  Desk's own dealer survey showed a median expectation of one more hike in
  December.
- **Rate-path odds: approx. 97% for a December 25bp hike as of edition 78, up
  from approx. 95% at edition 77 — firming further despite a weak jobs
  print (see the November jobs entry below).** DeFi Rate's own blended
  prediction-market page (Kalshi, Polymarket), snapshot timestamped Sunday 6
  Dec 2026 7:31pm ET, read 97% (Kalshi approx. 96.5%, Polymarket approx.
  96.9%) with hold splitting the small remainder. **The Fed's own blackout
  period for the 8-9 Dec meeting runs 28 Nov–10 Dec 2026** — no FOMC-voter
  speeches were found or expected inside edition 78's window either; next
  scheduled Fed speeches are 11 Dec (Waller, Cook), after the decision.
  **CME FedWatch was attempted again at edition 78** (one quick attempt, per
  the standing budget) and again produced no clean, directly-fetchable
  figure, extending its practical failure streak past 37 straight editions.
  Secondary citations of FedWatch found via general search at edition 78
  ranged 92.9%-98% depending on the outlet and date — none independently
  verified as an actual FedWatch pull, so not used. **DeFi Rate's blended
  page remains the primary number.**
- **US-China tariff threads: still FIVE distinct threads as of edition 78
  (no new thread surfaced this edition); the broader reciprocal-tariff truce
  remains unconfirmed by any US primary source for a NINETEENTH straight
  edition.** Do not conflate: (1) the Section 301 178-product exclusion
  extension (Federal Register Doc. 2026-22925, resolved at edition 61) —
  settled; (2) edition 63's second, narrower Federal Register filing (Doc.
  2026-22867, the maritime/port-fee Section 301 action, suspended through
  9-10 Jan 2027) — settled; (3) a related but DISTINCT Bureau of Industry and
  Security export-control suspension through 10 Jan 2027, identified at
  edition 66 — settled; (4) **the broader 10%-rate "reciprocal tariff" IEEPA
  truce with China** (reportedly extended by Treasury Secretary Bessent on 23
  September to 10 January 2027) — still unconfirmed by any US primary
  document after nineteen straight editions of trying (60-78); edition 78's
  three separate Federal Register API queries again returned no matching
  document; (5) **the USTR Section 301 "excess capacity" investigation
  determination** (Federal Register Doc. 2026-24549, published 3 December
  2026, surfaced at edition 77) — confirmed to set **5 January 2027** as the
  deadline for interested parties to request to appear at a hearing; no
  specific hearing date has itself been set yet. China's own extension (9 Nov
  2026) of the reciprocal-tariff truce remains primary-confirmed on its side
  only.
- **Fed Chair: Kevin Warsh — SETTLED, stop re-verifying it every run.** No
  contradiction surfaced through edition 78; directly re-confirmed at edition
  75's December monthly audit. His Chairman term ends 21 May 2030 (took office
  22 May 2026); his separate term as a Board of Governors member runs to 31
  January 2040. The Chairmanship re-opens as a live fact only on a successor
  nominated/confirmed, a resignation or removal, that 21 May 2030 term-end
  date actually arriving, or the next monthly audit (January 2027).
- **The 3 November 2026 US midterm elections — certification is STRUCTURALLY
  EXPLAINED as of edition 62.** Democrats won control of both the House and
  Senate, flipping at least seven Senate seats. Not independently re-attempted
  since edition 66 (not touched at 74-78 either — low priority).
- **The Trump/Nvidia government-equity-stake thread — a modest incremental
  update at edition 78, but still no formal development.** Semafor reporting
  (relayed via secondary coverage, 1-2 Dec) has senior White House officials
  saying the idea "should be taken seriously," that Trump has not yet raised
  it directly with Nvidia, and that no size, structure or timeline has been
  set; separately, Trump told the New York Post he has "thought about it" but
  is wary of insider-trading exposure. Still no formal White House/Treasury
  proposal, confirmation, denial, or specific mechanism. **Genuinely live and
  unresolved: continue watching for formal confirmation, denial or a specific
  mechanism.**
- **The NVIDIA/Huang governance thread — a substantive update at edition 78:
  Tim Teter's (Nvidia's General Counsel) own closed-door testimony outcome is
  now known, and it reportedly conflicts with Huang's own account.** Per
  committee characterizations (Bloomberg Law, thenextweb.com), Teter testified
  Wednesday 2 December that he was **not** the executive in charge of
  export-control compliance — contradicting Huang's Tuesday 1 December
  account, which had named Teter as responsible. Committee leadership from
  both parties described the two accounts as conflicting in several places;
  Nvidia said Teter's testimony "builds upon" Huang's and disclosed new
  compliance measures (compliance reportedly being moved out of the GC's
  office). **Background (settled history, do not re-derive):** Huang resigned
  effective 11 Nov 2026, was reinstated as President/CEO/Board director 23
  November 2026 (Nvidia 8-K, accession 0001045810-26-000090); Q3 FY2027
  results (17 Nov) crushed consensus; Huang gave an 11-plus-hour closed-door,
  transcribed House interview on Tuesday 1 December 2026 in which Democrats
  say he admitted chip diversion to China and Republicans quote him calling
  smuggling a "complex problem"; the WSJ's SEC-probe claim on Nvidia's
  disclosures was independently corroborated by Reuters at edition 76; Huang
  then testified PUBLICLY for the first time before the Senate Banking
  Committee on Thursday 3 December, saying he believes Nvidia chips "are
  being smuggled" and is "not sure" he still holds a security clearance; the
  committee voted to authorize a subpoena of Commerce Secretary Howard
  Lutnick if he didn't appear within two weeks, and **Lutnick has since
  agreed to testify publicly on 17 December 2026** (reconfirmed again at
  edition 78, no change). **Still genuinely open for edition 79:** the full
  transcript of Huang's own Tuesday 1 December House testimony remains
  unreleased despite an expectation (per ABC News) it would surface
  "midweek" — now well past that; no further leaks have surfaced either.
- **Closed thread (edition 72) — ADI's Tue 24 Nov -17.37% plunge now has a
  driver: a beat overshadowed by flat Q1 FY27 guidance, a margin shortfall
  and a much higher FY27 capex plan.** Not re-checked since edition 72 (an
  older closed thread).
- **Closed thread (edition 72), updated through edition 78 — the HP/Dell/
  Workday/Rubrik cluster's post-earnings drift continues with NO confirmed
  driver for any of the four across many sessions now; Dell's own unexplained
  rally streak finally broke at edition 78.** HP (Q4 FY26, settled core
  figures, do not re-derive): -0.13% Friday to $31.50, essentially a
  non-event with no news found. Dell (Q3 FY27, settled core figures): its own
  unexplained eight-session rally **ended** Friday, -5.59% to $355.17 (a
  secondary source, TradingKey, put this at -4.55%; unreconciled, the
  historical-close-table figure used as primary) — still no company-specific
  catalyst verified for either the run-up or its reversal, across three
  editions' dedicated search attempts now. Workday (Q3 FY27, settled core
  figures): +1.74% Friday to $173.52, no driver found. Rubrik (RBRK, Q3
  FY2027 — see its own dedicated entry below) added a further +3.29% Friday
  to $122.65, a fading continuation of Thursday's +16.40% bounce. **Do not
  re-derive any of the four companies' core earnings figures; the open
  question for edition 79 is whether Dell's reversal or any of the other
  three's drift ever acquires a confirmed catalyst, or remains permanently
  unexplained.**
- **Rubrik (RBRK) Q3 FY2027 thread, updated at edition 78 — the sharp
  post-earnings rebound is fading, still with no confirmed driver for any
  leg of the move.** Core figures (settled, do not re-derive): revenue
  $461.5m (+32% y/y) beating consensus; non-GAAP EPS $0.27; raised full-year
  guidance; the stock fell a cumulative approx. -27% across the two sessions
  following the report (Mon 30 Nov AH, Tue 1 Dec regular) on soft Q4 revenue
  guidance, then +1.15% Wed 2 Dec, then +16.40% Thu 3 Dec to $118.74, then a
  further **+3.29% Fri 4 Dec to $122.65** — now clearly above most of the
  analyst price-target cuts issued in late November/early December (CIBC
  $120, Piper Sandler, Mizuho, Morgan Stanley, Wedbush, DA Davidson). No
  December-2026-dated analyst action on Rubrik was found at edition 78
  either. A direct SEC EDGAR CIK-based 8-K lookup for Rubrik specifically
  (flagged as worth trying at edition 77) was **not attempted at edition 78**
  — low priority now, since Rubrik's core earnings figures are already fully
  resolved and the open question is a post-earnings price-drift driver, not
  a missing financial figure, which an 8-K lookup would not help with.
- **RESOLVED at edition 77, unchanged and not re-touched at edition 78 —
  MongoDB's and NetApp's own Q3/Q2 FY2027 reported figures**, recovered via a
  direct SEC EDGAR CIK-based 8-K lookup. **This remains the proven, reusable
  fix for this exact failure mode; use it FIRST, not as a fallback, whenever
  a company's own IR site and a general search both come up empty.** MongoDB
  (CIK 0001441816): Q3 FY2027 revenue $781.7m (+24% y/y), non-GAAP EPS $1.68,
  Atlas guided to decelerate to approx. 26% growth in Q4 from 29% in Q3 (the
  actual driver of its rout). NetApp (CIK 0001002047): Q2 FY2027 record
  revenue $2.30bn (+35% y/y), non-GAAP EPS $2.84 (+39% y/y), FY27 guidance
  raised — despite the clean beat-and-raise, NTAP fell on both the report
  and the day after, then rebounded, with no driver confirmed for either
  move across two editions now.
- **Salesforce (CRM) Q3 FY2027 thread, updated at edition 78 — the
  post-earnings slide extended a FOURTH straight session.** Core figures
  (settled, do not re-derive): revenue $11.6bn (+13% y/y), non-GAAP EPS
  $4.14, reported Wednesday 2 December after close; Q4 guidance $12.14-
  12.29bn revenue, below Street. CRM fell -1.09% in Wednesday's regular
  session, a further approx. -10-13% after hours (vendors disagree on the
  exact AH magnitude, undisclosed), -4.93% Thursday 3 Dec, and a further
  **-1.45% Friday 4 Dec to $180.23**. This is the latest instance of this
  report's standing "beat-and-raise guarantees nothing" lesson.
- **The quantum-computing/cybersecurity-rotation thread (new at edition 77)
  — a MAJOR update at edition 78: the unwind split sharply by sub-theme
  rather than reversing uniformly, a genuinely new pattern worth tracking.**
  Pure-play quantum names gave back essentially all of Thursday's gains:
  IonQ -10.54% to $30.99 (from Thursday's +20.32%), Rigetti -11.26% to
  $10.68 (from +16.12%). By contrast, the cybersecurity names the same
  scare had lifted (seen as post-quantum-encryption-upgrade beneficiaries)
  mostly HELD or EXTENDED their Thursday gains: Fortinet +8.31% to $178.25
  (on top of Thursday's +11.32%), Cloudflare +2.77% (on top of +13.23%),
  Palo Alto Networks +1.02% (on top of +14.17%), Lattice Semiconductor flat
  (holding Thursday's +18.09%); only Zscaler (-1.92%) and Okta (-1.62%) gave
  back a modest amount. Bitcoin-proxy Strategy (MSTR) extended its own
  decline, -9.24% to $64.40, as bitcoin itself fell below $49,000 (a
  two-year low). **Lesson: a thematic rotation triggered by a single news
  event can contain two genuinely distinct legs that move independently once
  the initial shock fades — track each sub-basket separately rather than
  assuming the whole theme fades or holds together.** Exact Friday prints for
  Rigetti, Lattice, Palo Alto, Fortinet, Cloudflare and Okta remain
  single-vendor sourced (stockanalysis.com); direction was corroborated
  qualitatively but not re-verified figure-by-figure at edition 78 given time
  constraints.
- **Closed thread (edition 72) — Q3 2026 GDP second estimate (+4.3%
  annualized), corporate profits, October durable goods orders (+0.2% m/m)
  and the Fed's Beige Book, all released together Wed 25 Nov 2026.** Next GDP
  release (third estimate): 23 Dec 2026. Do not re-derive.
- **Closed thread (edition 72) — November 2026 Richmond Fed Manufacturing
  Index rose to 3 from -2.**
- **Closed thread (edition 75) — November 2026 ISM Manufacturing PMI:
  actual 55.4 against a Trading-Economics-sourced consensus of 55.0 (October:
  55.5).**
- **RESOLVED at edition 78 — November 2026 ISM Services PMI:** headline
  **55.8%**, up 1.3pts from October's 54.5% and above the approx. 54.5%
  consensus. Business Activity 59.4, New Orders 61.9, Employment 48.9 (the
  lone contracting sub-index), Prices Paid 68.5 (down from 73.0). Released
  Thursday 3 December 2026; recovered via a secondary wire (investinglive.com)
  rather than ISM's own SSO-walled site. Next report (December data) due 7
  January 2027. Closed thread.
- **RESOLVED at edition 78 — October 2026 factory orders:** **+1.0% m/m**
  total (vs. approx. +0.4% consensus), ex-transportation +1.3%, decelerating
  from September's upwardly-revised approx. +1.8-2.0%. Released Thursday 3
  December 2026 (a notably long lag, consistent with lingering shutdown-era
  BLS/Census backlog effects); recovered via secondary wires
  (investinglive.com, roic.ai). Closed thread.
- **Closed thread at edition 61 — October 2026 US CPI:** headline CPI-U +0.4%
  m/m seasonally adjusted, core +0.3% m/m. **BLS published NO year-over-year
  figures** — a gap tied to the 2025 appropriations lapse, not yet recurred.
- **Closed thread at edition 64 — October 2026 US PPI:** headline final
  demand +0.3% m/m / +6.5% y/y; core +0.5% m/m / +4.9% y/y. Next PPI release:
  15 December 2026 — now a live, approaching item.
- **September and October 2026 jobs reports — both closed threads:**
  September: nonfarm payrolls +29,000; unemployment 4.2%. October: nonfarm
  payrolls +165,000 (later revised to +144,000, see below) vs. approx.
  +65,000 consensus; unemployment 4.1%.
- **RESOLVED at edition 78 — November 2026 employment situation report
  (released Friday 4 December 2026, 8:30am ET), the dominant macro print of
  the session.** Headline nonfarm payrolls **-6,000** (first decline since
  July 2026), against a pre-release consensus of approx. +90,000 (FactSet) /
  approx. +86,000 (a Dow Jones survey of 80 estimates, which the actual print
  missed entirely). Unemployment rate fell to **4.0%** from 4.1% (consensus:
  unchanged). Average hourly earnings +0.2% m/m / +3.0% y/y (both a touch
  below consensus). September payrolls revised down sharply, from +60,000 to
  +3,000; October revised from +165,000 to +144,000 — a combined 78,000
  downward revision. **Notable and worth flagging as a standing lesson: the
  weak headline did NOT lower Fed hike odds** — DeFi Rate's blended read
  firmed to approx. 97% from approx. 95%, apparently because the
  unemployment-rate improvement and a persistent inflation backdrop
  outweighed the payrolls miss in the market's read. Market reaction was
  bifurcated rather than a broad risk-off move: cap-weighted indices fell,
  concentrated in mega-cap AI/tech names hit by a separate, Nvidia-specific
  story (see the chip-sector entry), while the broader, equal-weighted market
  rose per AP's own framing. **Lesson: a weak jobs headline does not
  automatically mean lower hike odds or a broad equity selloff if other
  components of the same report point the other way — read the whole report,
  not just the headline, before inferring a market direction.** Next report
  (December 2026 data) due the first Friday of January 2027, outside any
  near-term window.
- **RESOLVED at edition 77 — weekly initial jobless claims, stuck for four
  straight editions on the week-ended-21-November figure (DOL returning HTTP
  403).** The week ended 21 Nov 2026 printed 189,000 (vs. approx. 200k
  consensus), per Trading Economics/investinglive — since revised to approx.
  191,000, a normal next-week revision. The week ended 28 Nov 2026 printed
  **181,000** (vs. approx. 195,000 consensus), released Thursday 3 December —
  a second straight low print, 4-week moving average approx. 194,000.
  **Correcting a dating error in this spec's own prior text: the
  week-ended-5-December figure is due Thursday 10 December 2026, NOT
  "Thursday 11 December" as an earlier draft of this spec said** —
  `date -d "2026-12-11" +%A` = Friday, `date -d "2026-12-10" +%A` = Thursday,
  confirmed directly at edition 78. (This was a spec-internal planning note,
  never a published PDF figure, so no reader-facing correction box is
  needed — noted here only so the error does not propagate further.) DOL's
  own site continues to return HTTP 403 on direct fetch; Trading Economics
  and investinglive.com remain the reliable aggregator workaround.
- **University of Michigan FINAL November 2026 consumer sentiment — closed
  thread as of edition 69.** Headline Index **51.5**.
- **November 2026 Conference Board Consumer Confidence — closed thread as of
  edition 71.** Headline **103.3**.
- **RESOLVED at edition 77, not re-touched at 78 — November 2026 ADP
  National Employment Report:** +76,000 private-sector jobs, per ADP's own
  mediacenter release. Pay-growth sub-figures were never corroborated by a
  second source and are now superseded by December's report cycle; dropping
  granular tracking of this gap going forward.
- **General principle for everything still live: do not assume a routine
  macro-calendar fact from memory or from the prompt's own framing — verify
  it fresh from a primary source every edition, exactly like any other data
  point, until an entry below is marked SETTLED.** Per-bank status as of
  edition 78 (all re-verified fresh; no contradictions found against the
  December monthly audit completed at edition 75):
  - **Federal Reserve:** target range 3.75%-4.00%. Next meeting **8-9
    December 2026** (SEP meeting) — now imminent, just past edition 78's own
    window.
  - **Bank of Japan:** current rate approx. **1.25%**. Most recent decision a
    HOLD (29-30 Oct 2026, 8-1 vote). Next meeting **17-18 December 2026**.
  - **Bank of England:** rate **4.00%**, hiked 25bp 5 November 2026 (8-1
    vote). Next decision **17 December 2026**.
  - **European Central Bank:** rate complex (deposit facility 2.50%, main
    refi 2.65%, marginal lending 2.90%) **SETTLED**; next Governing Council
    meeting **16-17 December 2026**.
  - **Bank of Canada:** SETTLED. Current rate 2.50%, hiked 25bp 28 October
    2026. Next decision **9 December 2026** (same date as the Fed's), 10:30am
    ET press conference confirmed directly against the Bank of Canada's own
    site at edition 78.
  - **Reserve Bank of Australia:** current rate **4.85%**, hiked 25bp 3
    November 2026 (6-3 split). Next decision **7-8 December 2026** — now
    imminent, falling just past edition 78's own window. Bank economists
    (CommBank, NAB, Westpac) expect a hold after two straight hikes; ANZ
    expects a cut — the first genuine pre-meeting economist split found for
    this decision (prior editions' searches kept returning stale 2025
    content).
  - **Swiss National Bank:** current rate 0.00%, SETTLED. Next assessment
    **10 December 2026**.
  - **Norges Bank:** current rate **4.50%**. Decision dated 23 September
    2026. Next full decision **17 December 2026**.
  - **Riksbank:** current rate **2.00%**, hiked 25bp 4 November 2026. Next
    decision **approx. 16 December 2026**.
  - **Banxico — the rate and vote remain primary-source confirmed; the
    next-decision date remains unresolved for a TWENTIETH straight
    edition.** Banxico cut its overnight interbank rate 25bp, from 6.50% to
    6.25%, decision dated 5 November, 3-2 vote — primary-confirmed. A
    secondary aggregator (MNI Markets calendar), further echoed by a BBVA
    Research 2026 calendar, continues to point to approx. **17 December
    2026** as the next decision. **Edition 78's fetch again found both the
    Spanish and English calendar URL paths dead** (connection reset on one,
    404 on the other). Try banxico.org.mx's own site search box directly, or
    a PDF search for "Banxico calendario 2027.pdf", at edition 79.
  - **Government funding/shutdown status:** H.R. 6500 funds federal agencies
    through 11 December 2026, no shutdown in effect — **now FOUR days away
    as of edition 78 (down from 7 days at edition 77).** None of the 12
    FY2027 appropriations bills has been enacted (House passed 3, Senate 0);
    sticking points are disputes over restrictions on military action
    against Iran and defense/non-defense topline spending. No new CR or
    funding deal was found in edition 78's own window. This is now the single
    most urgent live item in the report — check first, every edition, until
    resolved.
- **China September 2026 CPI/PPI and October 2026 PMI — both RESOLVED, closed
  threads.**
- **China Q3 2026 GDP — RESOLVED at edition 45, closed thread.**
- **New Mexico v. Meta — the $25bn civil-penalty ruling remains substantially
  clarified but Meta's formal notice of appeal remains unconfirmed; low
  priority, not touched at 74-78.**
- **Calendar-awareness item: "equities-open, bonds-closed" US holidays need an
  explicit check every time they land in the window.** Columbus Day, Veterans
  Day, Thanksgiving and its Friday half-day are all now resolved/closed
  history. **No new US holiday fell inside editions 74 through 78's
  windows.** The DST transition remains resolved/settled. Christmas (25 Dec
  2026) is now inside the three-week mark — worth a dedicated half-day-
  schedule check soon.
- **The vendor-retroactive-revision trap: a notably CLEAN session at edition
  78 for oil, a continuing single-vendor gap for gas, and fresh instances for
  silver.** WTI and Brent both showed rare **3-way vendor agreement**
  (Investing.com, Yahoo Finance, Newsquawk's own settlement wrap) on Friday's
  closes — the cleanest cross-validation this pair of benchmarks has had in
  several editions, likely because all three independently settle to the
  exchange print rather than estimating. Henry Hub remained single-vendor
  sourced (Investing.com only) for a second attempt running — Trading
  Economics, Barchart and a dedicated news search all failed to corroborate.
  Gold hit a textbook snapshot-vs-close trap: several pre-jobs-report/Asian-
  session narrative pieces described a down session (reflecting a real
  intraday approx. $100 drop), but the US close reversed higher on the weak
  payrolls print — resolved via a two-vendor agreement on the actual close
  plus CME Group's own headline framing. Silver showed a fresh, unresolved
  vendor gap (Investing.com $46.123 vs. Yahoo Finance $45.683, both
  reporting a similar small decline but at different absolute levels) — both
  figures disclosed, not reconciled. LME copper (westmetall.com) broke its
  five-session no-driver streak with a genuine, sizeable decline (cash -1.4%,
  3-month -1.2%) consistent with the same dollar/jobs channel hitting other
  hard assets; lme.com direct access remains blocked (HTTP 403). Continue
  expecting any of these instruments to disagree, revise, or surface a new
  flavor of vendor-side inconsistency at any edition; disclose as a vendor
  data-quality issue, not a reader-facing correction.
- **FX cross-vendor status at edition 78: Yahoo Finance was the outlier on
  ALL THREE major pairs simultaneously, the most pronounced instance yet of
  a developing pattern.** DXY: both vendors agreed on direction/magnitude
  (-0.1%). EUR/USD, GBP/USD and USD/JPY: Investing.com showed a weaker dollar
  across all three pairs (consistent with DXY's own fall on both vendors);
  Yahoo Finance's individual pair-level data showed a STRONGER dollar across
  all three — directly inconsistent with Yahoo's own DXY print, which fell.
  xe.com's mid-market snapshots (17:00 UTC, both Thursday and Friday) agreed
  with Investing.com's direction on all three pairs, and were used as the
  tiebreaker. **This is now the third of the last four editions in which
  Yahoo's FX cross data has been the identified outlier** (USD/JPY at edition
  76, GBP/USD at edition 77, all three pairs at edition 78) — a developing
  pattern, not yet a settled rule. **Working guidance for edition 79 onward:
  continue checking all vendors fresh every edition (do not skip Yahoo's
  fetch), but treat a Yahoo FX figure that conflicts with Yahoo's own DXY
  print, or with a second vendor's direction, as presumptively suspect
  pending xe.com's tiebreak** — the same check that has now resolved three
  conflicts running.
- **The CBOE delayed-quotes feed's failure pattern logged a THIRD straight
  clean read at edition 78, using the identical access pattern that worked at
  editions 76 and 77** — browser User-Agent + Referer header, plus capturing
  and resending the feed's Cloudflare bot-management cookie across its
  redirect, via a raw `curl` call (WebFetch cannot set custom headers or a
  cookie jar). Updated failure history: clean 55-58, recurred 59, clean
  60-63, recurred 64, clean 65-68, recurred 69, clean 70, total Cloudflare
  block 71, clean 72, CloudFront block 73, clean-via-new-redirect 74,
  clean-via-User-Agent/Referer-headers 75, clean-via-UA/Referer-headers-
  plus-cookie-capture 76, **clean via the identical 76 approach for 77 and
  78 as well** — now three straight editions with the exact same method
  working, the longest unbroken streak for a single access pattern on record
  for this feed. Continue checking `last_trade_time` on each series
  individually regardless; edition 78's hand-computed percentages matched
  the feed's own displayed field exactly on the series checked, with
  same-day timestamps confirmed throughout.
- **The Yahoo Finance duplicate-volume data-quality issue (first logged
  edition 65, recurred edition 67) was not specifically retested at editions
  74-78** — out of scope again, bypassed in practice by always computing %
  change from price levels by hand regardless.
- **Treasury par yields: Thursday 3 December's levels are now fully resolved
  via a NEW method (a Newsquawk Treasury Wrap independently corroborated by
  FRED), closing a two-edition gap; Friday 4 December's own levels were
  unobtainable by any method for a THIRD straight edition, with a specific
  new failure signature.** Edition 78 tried a fresh approach (per edition
  77's own recommendation) rather than repeating the same Fiscal Data API
  slug guesses, and succeeded for Thursday's figures: 2yr 4.86% (-0.6bp),
  10yr 5.08% (+0.8bp), 30yr 5.42% (+0.6bp), matching between Newsquawk and
  FRED (DGS2/DGS10/DGS30). For Friday, a same-named Newsquawk page appeared
  to carry over Thursday's exact figures despite describing a different
  futures settlement move (a 12-tick futures rally paired with identical
  yields to Thursday's half-tick decline is internally inconsistent) — this
  was treated as a stale/duplicate-content artifact and excluded rather than
  published; FRED had not yet posted a Friday observation at fetch time
  either. **Recommend for edition 79: retry the Newsquawk Treasury Wrap
  method fresh (it worked for Thursday) rather than assuming it will
  duplicate again — the staleness may have been a one-off publishing lag,
  not a structural problem with the source.**
- **A markup-correctness self-check (`grep -n '</td><sup'`) caught three
  instances of an invalid-table-structure trap at edition 54, before
  rendering.** Editions 55 through 78 all ran the same proactive check and
  found **ZERO instances for a TWENTY-FOURTH consecutive edition.**
- **The CFTC Asset-Manager-vs-Leveraged-Funds grouped-bar chart was BUILT at
  edition 78 — the first fresh CFTC data since 24 November, exactly as
  edition 77 anticipated.** Report date 1 December 2026 (a Tuesday), released
  Friday 4 December — already a three-day-old snapshot as of release, a
  six-day-old one as of edition 78's own cutoff. Figures (via CFTC's public
  Socrata API, dataset gpe5-46if): ES (S&P 500) open interest 2,093,279,
  asset managers net +44.5% of open interest long, leveraged funds net -11.9%
  short; NQ (Nasdaq-100) open interest 311,327, asset managers +26.5%,
  leveraged funds -5.8%; RTY (Russell 2000) open interest 452,051, asset
  managers +3.4%, leveraged funds -6.9%. Open interest eased modestly across
  all three from the 24 November report (ES -3.9%, NQ -1.7% to -2.5%, RTY
  -3.1%), consistent with some de-risking ahead of the jobs print. The chart
  used the grouped-bar pattern from editions 44/49/54/65/74 (figsize (9.8,
  2.15), figure-level legend via `fig.legend(loc="lower center",
  bbox_to_anchor=(0.5, 0.0))` plus `fig.tight_layout(rect=(0, 0.12, 1, 1))`)
  and rendered cleanly on the first attempt. **The next report, covering 8
  December futures data, is expected around 11 December 2026** — likely to
  fall inside edition 79's or 80's window depending on the exact cutoff.
- **The "named secondary outlet's own claim can be flatly wrong" trap
  family** — continued being applied at edition 78 with no new flavor, but a
  clean instance worth logging: a market digest (stockmarketwatch.com,
  self-flagged as an automated, not manually reviewed, summary) was used to
  cross-validate index closes and the VIX print (where it matched
  independently-sourced figures exactly), but a separate, uncorroborated
  claim from the SAME digest — that OpenAI had missed an internal Q4 revenue
  target by approx. 20% — had no independent corroboration anywhere else and
  was excluded rather than published. **Lesson reinforced: a source can be
  reliable for the figures it's merely relaying (which can be independently
  checked) while being unreliable for a claim it originates or editorializes
  on its own — judge each claim from a given source individually, not the
  source as a monolith.**
- **A megacap multi-name earnings cluster producing genuinely uncorrelated
  reactions is a standing, repeated pattern — track the actual outcome each
  time rather than assuming either pattern by default.** Edition 78 added a
  new data point: Dell's own eight-session unexplained rally, the cluster's
  longest-running mystery, finally broke (-5.59% Friday) with no more
  explanation for its end than for its run — a reminder that even a
  long-running unexplained pattern eventually reverses without ever
  acquiring a confirmed catalyst.
- **New production lesson from edition 53, with further data points at
  editions 76, 77 and a SIGNIFICANT new one at 78: CSS multi-column
  (`.cols3`/`.cols2`) pagination under Chromium print-to-PDF can strand ANY
  of Annex A, B or C, and the highest-leverage fix varies edition to
  edition.** Edition 78 needed FOUR renders to converge (vs. edition 77's
  single-render edition) and surfaced a genuinely new, specific lesson:
  **merging Annex C citations into fewer entry NUMBERS does not by itself
  reduce the column block's rendered height if the merged entries' TEXT
  stays equally long or gets longer** — the browser's `column-fill:balance`
  algorithm computes column height from total text content, and will happily
  absorb small upstream trims (shortening Annex A/B bullets, consolidating a
  day-ahead table row) without changing where a short trailing element (here,
  the Method note, only 3 lines) breaks to a new page, because the freed
  space gets redistributed across the existing columns rather than shrinking
  the block's total footprint. **The fix that actually worked: rewriting
  Annex C's entries tersely — cutting actual words and character count, not
  merely citation-number count — alongside a genuine reduction in entry
  count (33 down to 29 at edition 78, on top of an earlier same-edition cut
  from 39 to 33).** Four renders at edition 78: render 1 (6 pages) had a
  drafting-stage bug — two forced `.pagebreak` divs were present instead of
  one (an extra one had been added, apparently by mistake, before Annex C);
  render 2 (5 pages, after removing both divs per the spillover rule) showed
  sections 1-6 plus the full annex overflowing by about a page; render 3 (5
  pages, after substantial Annex A/B trims and citation-NUMBER-only merges)
  still stranded the trailing Method note alone, despite real upstream cuts —
  the column-balance absorption effect described above; render 4 (4 pages,
  after rewriting Annex C's entries tersely) finally converged. **New
  checklist addition: run `grep -c 'class="pagebreak"'` immediately after
  drafting the HTML, before the first render — don't wait until
  troubleshooting a bad page count to discover an extra forced break.**
  `column-fill`'s default (`balance`) remains the right choice.
- **The VIX feed's thin-series-stale bug status, updated through edition 78:
  clean 55-58, recurred 59, clean 60-63, recurred 64, clean 65-68, recurred
  69, clean 70, total Cloudflare block 71, clean 72, CloudFront block 73,
  clean-via-new-redirect 74, clean-via-User-Agent/Referer-headers 75,
  clean-via-UA/Referer-headers-plus-cookie-capture 76, clean via the
  identical approach 77 and 78.** Continue the manual-calculation discipline
  unconditionally; edition 78's own hand-computed percentages matched the
  feed's displayed field exactly, with same-day `last_trade_time` confirmed.
- **A markup-correctness trap, logged at edition 47: a `<sup class="ref">`
  citation tag placed immediately after a table row's last `</td>` but still
  inside the `<tr>` is invalid table structure.** `check_refs.py` will NOT
  catch this. **Always nest every `<sup class="ref">` tag inside a
  `<td>...</td>` pair.** Editions 55 through 78 all ran the same proactive
  grep and found zero instances, a TWENTY-FOURTH consecutive clean sweep.
- **Dollar price targets on non-headline analyst actions are frequently
  unobtainable even when the rating direction is clear.** Editions 58
  through 78 all found zero verifiable analyst actions specifically on
  NVDA/AMD/AVGO (now a TWENTY-FIRST straight edition for that trio, despite
  edition 72 breaking the dry spell for ADI specifically and Goldman's own
  Micron upgrade at edition 77 landing without a disclosed dollar target —
  that same Goldman upgrade's covering analyst was still not named in any
  secondary source as of edition 78).
- **Single-aggregator-only movers lists need individual verification, not
  bulk acceptance — and a research pass's clean negative result needs the
  same scrutiny.** This discipline has caught numerous fabrications and
  errors across editions 49-77. **Edition 78 continued it**, independently
  re-verifying several of the quantum/cybersecurity-basket names
  (stockanalysis.com history tables cross-checked against news coverage for
  IonQ, Rigetti, Strategy/MSTR) while explicitly disclosing that a handful of
  smaller names in the same basket (Lattice, Palo Alto, Fortinet, Cloudflare,
  Okta) remained single-vendor sourced for their exact percentages, even
  though the broader directional pattern was separately corroborated.
- **The edition-49 "forward-looking calendar aggregator" trap remains closed
  as a general pattern.** Not specifically retested at editions 74-78 (no
  new instance surfaced unprompted either).
- **The 2-year Treasury yield conflict from edition 36 remains resolved
  historically — the dedicated Treasury-par-yields entry above has the full,
  current account of this edition's live reconciliation status.**
- **Cross-check every inline `[n]` reference against Annex C (and vice versa)
  programmatically. Run `check_refs.py` before, not just after, calling it
  done.** Editions 33 through 78 have all run clean (or clean after quick
  fixes). **Edition 78 landed 29/29 clean after several rounds of citation
  merges/renumbering made mid-edition** — more citation churn than usual,
  driven by the page-budget pressure described in the production-notes entry
  above; re-run `check_refs.py` after every citation merge, not just once at
  the end, exactly as done this edition.
- **Run `grep -c '~' briefing.html` before rendering (expect 0) — write
  "approx." from the start.** Editions 29 through 78 have all rendered with
  zero stray tildes on the first draft, bar editions 56 and 57. **Edition 78
  was clean on the first draft too.** **Reminder: `grep -c` exits with status
  1 (not 0) when the count is zero — read the printed count, not just the
  exit code.**
- **When a chart needs a normalized/relative figure and the underlying
  denominator can't be sourced, use a different, honestly-labelled
  normalization rather than dropping the chart or fabricating the missing
  figure.** Relevant again at edition 78: the CFTC positioning chart
  normalized net position as a % of each instrument's own open interest
  (rather than, say, a cross-instrument dollar notional, which wasn't
  cleanly sourceable) so that ES/NQ/RTY stayed comparable on one axis.
- **The diffuse-overflow lesson from editions 44-45 and the duplicated-
  content lesson from edition 47 are both still worth checking first on any
  overflow** — edition 78's own overflow traced to a genuinely new cause
  (the column-balance absorption effect logged above), not either of these
  older ones, but both remain worth checking first since the diagnosis
  isn't always obvious up front.
- **Movers-chart outlier capping:** cap an extreme outlier bar at a fixed
  axis max only when the ratio between the largest and second-largest mover
  crosses approx. 5x. No capping has been needed in any edition since 45.
  **Edition 78's movers chart (10 categories, Rigetti -11.26% the largest
  mover, IonQ -10.54% the second-largest) had a ratio of approx. 1.07x**,
  comfortably under the 5x threshold. Used `pad_frac=0.22` with figsize (9.8,
  1.95) for the movers chart and `pad_frac=0.30` with figsize (9.8, 1.55) for
  the 11-category sector panel, both rendering cleanly on the first attempt,
  consistent with recent editions.

## Role framing
Write as a top-tier economist / equity, commodity and derivatives investor,
sector-agnostic. Plain English. Single-stock focus (see coverage below).

## Coverage and weighting
Single stocks are the centre of gravity. Weight roughly: **~45% single
stocks & earnings, ~20% macro, ~20% commodities/FX, ~15% derivatives.**

**These percentages describe the shape of the briefing, not a cap on its
length.** Market recap's sector coverage, added at edition 49, is **on top of
them** rather than carved out of equities: the sector material moved out of
section 2, but section 2's share did not move with it. Give the freed space
back to single stocks as more names and more read-across depth. If the result
runs long, that is what the page-4 spillover rule is for — do not cut
single-stock coverage to make room for the sector section.

0. **Market recap** — index closes in the snap-grid tiles, the recap
   paragraph, and **all sector and ETF coverage**: the sector-ETF chart and
   the narration of how each sector performed in the session. Sized by what
   the sector story actually warrants, not by a percentage.
1. **US equities & earnings (LEAD, largest section) — single stocks only** —
   single-stock movers, earnings since last cutoff, guidance changes,
   analyst actions. **No sector rotation or ETF commentary here; that is
   section 1's from edition 49.** **Bias name selection toward:**
   Technology, SaaS/software, consumer staples, consumer discretionary,
   telcos, and large industrials. This is the section the user reads first —
   give it the most column space and the most "why it moved / read-across"
   depth.
2. **Macro & policy (condensed)** — keep only macro that plausibly moves
   single stocks or sectors: inflation prints, jobs, the Fed rate path,
   major central-bank and trade/tariff decisions, and the day-ahead calendar
   with consensus. Drop general-interest macro colour with no equity
   read-through.
3. **Commodities & FX (trimmed)** — oil, gas, gold, copper; DXY and major
   crosses. **No soft commodities/agriculture.** Hard assets and FX only.
4. **Derivatives & positioning (condensed further)** — VIX and vol term
   structure, options flow/single-stock gamma or skew, CFTC CoT, funding in
   one line. **No credit spreads.**

## Confirmed format (locked)
- **Length: 4 pages total, hard. Do not exceed.** Sections 1-6 may spill onto
  page 4 and the annex follows immediately below the spillover, sharing that
  page rather than being pushed to a fifth. **Edition 78 needed four
  renders** to converge (the most since edition 76's seven-render ordeal) —
  see the dedicated Standing Facts entry above for the specific new lesson
  this edition surfaced about citation-text length vs. citation-count when
  trimming Annex C.
- **No "So what" lines.** Interpretation lives in the 60-second read at the
  top, and inline only where a number is meaningless without it.
- **Sources:** numbered inline references `[n]` in a small blue superscript
  span, full list in Annex C. Never inline URLs in the body. **Each citation
  number gets its own `<sup class="ref">[n]</sup>` tag** — never combine
  brackets in one sup tag. Note that bracket text baked into a chart PNG's
  axis label is NOT scanned by `check_refs.py`. If a chart aggregates figures
  from several different Annex C entries, it is legitimate to omit a bracket
  number from the axis label, or cite the single shared source if all values
  share one. **Never use a letter suffix to disambiguate a citation — always
  mint a new integer.** Annex C numbers do not need to be contiguous.
  **Reusing the same Annex C number for multiple figures citing the same
  outlet/method is fine and recommended** — `check_refs.py` only checks
  presence/absence, not uniqueness of use. Edition 76 used this rule
  deliberately to solve a page-budget problem by merging six single-method
  citations into one; **edition 78 used it again, more aggressively (39
  sources down to 29) and learned that the citation TEXT itself also needs
  trimming, not just the entry count — see the dedicated production-notes
  lesson.**
- **Structure:** correction box (only when there is one) → 60-second read
  (5 ranked items) → 1 Market recap, **including sector performance** → 2
  Equities and earnings (LEAD, **single stocks only**) → 3 Macro, policy and
  rates (condensed; policy-rate table + prose) → 4 Commodities and FX (hard
  assets + FX only) → 5 Derivatives, volatility and positioning (condensed,
  no credit) → 6 The day ahead → Annex A (assumptions, status, and the full
  record of any correction) → Annex B (what could not be verified) → Annex C
  (sources) → Method note. **Do not duplicate the day-ahead calendar as both
  a prose paragraph and the Section 6 table.** **Lesson from edition 76,
  reused successfully at editions 77 and 78: the Section 6 day-ahead table
  should not re-state information that's already in Section 3's policy-rate
  table either** — when many central-bank decisions fall in the same forward
  window, list them as one consolidated row pointing back to Section 3's
  table (current rates, exact dates) rather than repeating each bank's
  current rate across both sections. **Edition 78 extended this further by
  also merging adjacent day-ahead rows that shared a date or a near date**
  (e.g. the funding deadline and the next CFTC report, both "approx. 11
  Dec," merged into one row; November PPI and the mid-December central-bank
  cluster merged into one "15-18 Dec" row) — worth doing by default whenever
  the day-ahead table is running long, not only as a last resort.
- **The disclosure box is a correction box.** What stays on page 1 is
  **corrections only**: a figure published in an earlier EDITION'S PDF that
  turned out to be wrong, or a premise-level correction. **Omit the box
  entirely on an edition that corrects nothing**, which will be most of them.
  Editions 54 through 63, 65 through 67, 69 through 78 all omitted the box
  (edition 76's weekday-name fix was a research-record correction, not a
  reader-facing one, so it went to Annex A, not the box; editions 77 and 78
  likewise had nothing to correct in a prior published PDF — edition 78's
  one internal correction, a mis-dated jobless-claims release day, was a
  spec-text error never published in a PDF, so it was fixed in this spec's
  own standing-facts entry rather than a reader-facing box). Editions 64 and
  68 each used it once.
- **All sector and ETF material belongs to Section 1 — by request since
  edition 49.** Section 1 keeps its snap-grid tiles and recap paragraph and
  gains the sector-ETF chart plus the narration of how each sector did in
  the session. **Section 2 is purely single-stock**.
- **Section 3 carries a central-bank policy-rate table.** Columns: **Central
  bank | Policy rate | Last change | Next decision**. The Fed goes first,
  then whichever of the BoE, BoJ, ECB, SNB, Norges Bank, Riksbank, RBA, BoC
  and Banxico the window actually touches — eight to ten rows is the working
  range. Editions 54 through 78 have all run the same full 10-row table.
  Banxico's next-decision date remains the table's one unavailable-by-
  primary-source cell, now for a twentieth straight edition.
- **Charts: two fixed, a third only when earned — changed at edition 49.**
  The **sector-ETF performance chart always goes in Section 1**, and the
  **single-stock movers bar always goes in Section 2**. Neither may
  duplicate a table. A **third chart is allowed only when positioning or
  volatility is genuinely the day's dominant story** and goes in the section
  it belongs to. Editions 66 through 77 did not use a third chart; **edition
  78 finally did** — the CFTC positioning chart in Section 5, built on the
  first fresh CoT data since 24 November, exactly as edition 77 anticipated.
  It rendered cleanly on the first chart-generation attempt and was NOT cut
  for page-budget reasons even though edition 78 needed four renders overall
  — the page-budget fix came from Annex trims instead (see the production
  notes), a useful counter-example to "the third chart is always the first
  thing cut": try annex/prose trims first when the chart is genuinely
  earning its place. **The next CFTC-data opportunity is likely edition 79
  or 80**, whichever window reaches the approx. 11 December release.
- **Tilt:** market-wide. No portfolio tilt, no holdings commentary.
- **Window:** everything since the previous edition's cutoff. On Mondays
  (or after any gap) this includes the weekend/missed sessions.
- **Data gaps:** keep Annex B. State plainly what could not be verified.
  Never estimate, infer, or fill from memory.
- **Page margins:** 1 inch (25.4mm) top and bottom, 13mm left and right.
- **Text alignment:** body prose justified. Tables, headers, the snap-grid
  tiles, the meta line, and Annex B's narrow 2-column source list stay
  left-aligned.

## Hard rules
- Every data point needs a named source. If unverifiable, say so in Annex B.
  **Never report a derived/aggregate figure that was not itself directly
  sourced.** No violation of this rule was found needing a fix at editions 56
  through 78.
- Where sources disagree, use the more authoritative one **and** disclose
  the disagreement. AP's "How major US stock indexes fared" and the Reuters
  market wrap are normally the most reliable for index closes — but check
  they're actually indexed for the target date before relying on them. The
  wtop.com AP-mirror page pattern (`wtop.com/news/<year>/<month>/how-major-
  us-stock-indexes-fared-<weekday>-<m>-<d>-<year>`) worked directly again at
  edition 78, reconciling arithmetically against the prior edition's closes;
  edition 78 also found a second independent AP mirror (ajc.com) carrying
  the same wire story with additional framing color ("most stocks rose even
  as the cap-weighted indices fell") — worth checking for a second mirror
  when one is available, not just relying on wtop.com alone.
- Watch for date confusion: aggregators routinely republish the prior
  session's data under the current date. Edition 76 hit this directly; at
  editions 77 and 78 the index closes were verified fresh by checking the
  day-over-day arithmetic reconciled against the prior edition's own
  published numbers, confirming a genuine new dataset both times. Always
  check a dated article's own claimed magnitude AND direction against the
  underlying price-history table or primary filing, not just its date. Treat
  ANY surprising secondary claim as needing a genuine, thorough verification
  attempt before either accepting or rejecting it — including, per edition
  77's lesson, when that claim contradicts a directly-sourced LIVE fact
  established elsewhere in the SAME edition.
- Run a dedicated verification pass on any figure two research passes
  disagree on, or any single surprising/highly-consequential finding, before
  publishing. **Edition 78 applied this to the Dell Friday-close discrepancy
  (stockanalysis.com -5.59% vs. TradingKey -4.55%) and the silver vendor gap
  (Investing.com vs. Yahoo Finance)** — both disclosed rather than silently
  resolved, since neither had a clean tiebreaker available.
- **Premarket is not the close, and the close is not the after-hours
  earnings reaction — and an after-hours reaction does not necessarily hold
  into the next regular session.** Edition 78 continued this discipline
  across the chip-sector selloff and the quantum/cybersecurity-basket split,
  treating all figures as the actual Friday regular-session close rather
  than any intraday or AH snapshot.
- **FX cross-vendor status and the CBOE feed's failure-pattern history are
  both tracked in ONE place each under Standing Facts above.**
- **The 2-year Treasury yield conflict from edition 36 remains resolved
  historically — see the dedicated Treasury-par-yields entry under Standing
  Facts for this edition's live status.**
- Cross-check every inline `[n]` reference against Annex C (and vice versa)
  programmatically once source counts climb past ~30. **Edition 78 landed
  29/29 clean after several rounds of mid-edition citation merges** driven by
  page-budget pressure — re-run `check_refs.py` after every merge, not just
  once at the end.
- Run `grep -c '~' briefing.html` before rendering (expect 0).
- **Movers-chart outlier capping:** cap only when the ratio between the
  largest and second-largest mover crosses approx. 5x. Edition 78's ratio
  (approx. 1.07x) was comfortably under threshold.
- **When a company's actual reported earnings figures are unobtainable via a
  name search or the company's own IR site, go STRAIGHT to a direct SEC
  EDGAR CIK-based 8-K lookup rather than treating it as a fallback of last
  resort.** This resolved both MongoDB's and NetApp's two-edition-old gaps in
  a single attempt at edition 77; not needed again at edition 78 (no new
  earnings-figure gaps of this kind surfaced).
- **NEW at edition 78 — when trimming a CSS multi-column Annex block
  (`.cols2`/`.cols3`) for page budget, cut actual words/characters from the
  remaining entries, not just the count of entries.** Merging several
  citations into one entry number without shortening the combined entry's
  text can leave the block's total rendered height unchanged (the
  column-balance algorithm redistributes freed space across columns rather
  than shrinking the block), which can strand a short trailing element (like
  the Method note) on its own page even though the entry count dropped
  substantially. See the dedicated Standing Facts entry for the full account.

## Known-hard-to-source (expect to mark unavailable, or use the workaround below)
- **VVIX, VIX9D, VIX6M, SKEW, MOVE index, CBOE daily put/call ratio:** try
  CBOE's own `cdn.cboe.com` (redirects to `cdn-api.cboe.com`) delayed-quotes
  JSON endpoint first, under the `quotes/` path with a leading underscore
  (e.g. `_VIX.json`). The feed's exact failure/access pattern keeps changing
  edition to edition — see the dedicated Standing Facts entry for the
  current (cookie-capture via raw `curl`, not WebFetch) behavior, clean for
  a third straight edition at 78. **Edition 78's own session (CBOE feed,
  Friday 4 Dec close):** VIX 21.67 +17.39%, VIX9D 22.55 +25.35%, VIX3M 22.54
  +10.98%, VIX6M 23.48 +7.17%, VVIX 101.44 +15.04%, SKEW 152.23 -1.83%. The
  term structure flipped from Thursday's full contango into a front-end kink
  (VIX below VIX3M, which sits almost level with VIX9D) — consistent with
  concentrated event risk being priced into the FOMC/BoC/SNB cluster just
  past the window.
- **Dated GICS 11-sector tables / same-day sector performance:**
  Stockanalysis.com's ETF price-history pages return same-day closing price
  and % change for the SPDR Select Sector ETFs — the standing default.
  **Edition 78 fetched all 11 directly again** (5 of 11 closed higher, down
  from Thursday's 6 of 11). Health Care +1.57% the new leader (a defensive
  tilt on the weak jobs headline, no single dated catalyst found for its
  specific leadership); Technology -3.76% by far the worst (the chip-sector
  selloff).
- **NYSE/Nasdaq closing breadth:** not obtainable as an official statistics
  table. The "X of 11 sectors closed higher" sector-ETF read remains the
  best available breadth proxy (**5 of 11 at edition 78**, down from 6 of
  11). No constituent-level breadth figure was found at edition 78 either.
- **Dealer gamma:** zerogex.io remains fully unusable at edition 78 (GEX
  widgets still show placeholder "--" values), extending its failure streak
  further. SpotGamma gave only qualitative, undated commentary (a negative-
  gamma strike flagged on SPX) rather than a usable point-in-time figure.
  **New at edition 78: marketrebellion.com gave usable single-stock
  implied-volatility context for NVDA (approx. 61, call/put 1.5:1) and AMD
  (approx. 71, call/put 1:1)** — a new source worth trying again at future
  editions, though it did not cover AVGO, Micron, IonQ or Zscaler this time.
  Anthropic (ANT) options: multiple conflicting, mostly undated reads found
  at edition 78 (86.7%, approx. 95.6%, approx. 100% from different pages with
  no reliable common timestamp) — the approx. 89% baseline from edition 76
  was NOT updated given the lack of a clean fresh read.
- **Official CME FedWatch probabilities:** attempted again at edition 78 and
  again produced no clean, directly-fetchable figure, extending the failure
  streak past 37 straight editions. **Use DeFi Rate's own blended page as
  the primary read instead.**
- **Official CME/ICE/Comex settlement prices:** frequently unobtainable via
  direct fetch. **westmetall.com (LME copper) at edition 78**: cash
  $12,106.50/t (-1.38%); 3-month $12,175.00/t (-1.19%) — a genuine, sizeable
  move after five straight no-driver sessions, consistent with the
  jobs-report dollar channel. lme.com itself not successfully reached at
  edition 78 (two attempts, both HTTP 403); copper remains single-vendor-
  sourced for the official settlement.
- **Official Treasury par yields:** Thursday 3 December 2026's levels are
  now resolved via a Newsquawk Treasury Wrap independently corroborated by
  FRED (2yr 4.86%, 10yr 5.08%, 30yr 5.42%). **Friday 4 December's own par
  yields were unobtainable at edition 78** — see the dedicated Standing
  Facts entry for the suspected stale-content/duplicate-publishing issue
  encountered and the recommended fresh retry for edition 79.
- **CFTC CoT:** publishes with the prior Tuesday's data. CFTC's standard web
  page remains Cloudflare-challenge-blocked; CFTC's own public Socrata API
  (publicreporting.cftc.gov, dataset `gpe5-46if`) remains the reliable
  default workaround — **it delivered a full fresh dataset cleanly at
  edition 78** (report date 1 December 2026; see the dedicated Standing
  Facts entry and the grouped-bar chart built from it). Next report expected
  around 11 December 2026 (covers 8 December futures data).
- **GBP/USD, EUR/USD, USD/JPY, DXY cross-vendor status — see the dedicated
  Standing Facts entry.** All three major pairs showed a Yahoo-vs-
  Investing.com/xe.com conflict at edition 78, the most pronounced instance
  of a developing three-of-four-editions pattern.
- **Gold/silver clean close on a non-event day:** USAGOLD remains a confirmed
  permanent standing gap, not attempted since edition 39. Silver's own
  vendor gap (Investing.com vs. Yahoo Finance) recurred at edition 78 with no
  clean tiebreaker found.
- **China CPI/PPI (monthly), China Q3 GDP, US GDP/PCE/import-export
  prices/industrial production, University of Michigan consumer sentiment,
  China's October PMI, the November 2026 Philadelphia Fed survey, Q3 2026
  GDP second estimate + corporate profits, October 2026 durable goods
  orders, the 25 Nov 2026 Beige Book, the November 2026 Richmond Fed
  Manufacturing Index, the November 2026 ISM Manufacturing PMI, the November
  2026 ISM Services PMI, and October 2026 factory orders:** all closed
  threads — see Standing Facts above (the last two resolved at edition 78
  itself). MBA weekly mortgage applications remained unretrieved at edition
  78 — a FIFTH straight miss (mba.org and mortgagenewsdaily.com both
  unreachable or stale for any December 2026 week; most recent figure found
  was the week ended 27 November, -3.6% w/w, 30-yr fixed rate 7.28%).
- **Henry Hub natural gas:** the front-month contract remains **NGF7
  (January)**, confirmed still front-month at edition 78 — no roll yet
  (next roll not due until approx. 29 December 2026). Friday 4 Dec's move
  was approx. -2.1% (Investing.com; single-vendor sourced, no second vendor
  corroborated despite three attempts).
- **Philadelphia Fed Nonmanufacturing Business Outlook Survey:** resolved at
  edition 27. Closed thread.
- **VIX options volume from Cboe's US Options Daily Market Statistics page:**
  substantially resolved at edition 29.
- **Weekend equities catalyst: 13F filings.** Closed at edition 65. Next
  13F deadline is mid-February 2027 (Q4 2026 data).
- **A historical-average FOMC-day move benchmark** has not yet been sourced
  in any edition to date (tried and failed at edition 22, not attempted
  again since).
- **CFTC total open interest by instrument/date:** fully resolved at edition
  34, **updated with fresh data at edition 78** (report date 1 Dec 2026): ES
  open interest 2,093,279; NQ open interest 311,327 (NQ Consolidated
  332,018); RTY open interest 452,051. Next report due covering 8 December
  data, expected around 11 December 2026.
- **Named-desk confirmation of individual index-fund passive-flow figures**
  tends to come from independent research Substacks/blogs rather than a
  sell-side desk by name — treat as citable but note it's not a
  bulge-bracket named source.
- **Analyst price targets on NVDA/AMD/AVGO:** now a TWENTY-FIRST straight
  edition with zero verifiable actions found (editions 58-78), despite ADI
  breaking its own dry spell at edition 72 specifically and Micron (not part
  of this trio in the strictest sense, but tracked alongside it) drawing a
  Goldman upgrade at edition 77 with no disclosed dollar target, the
  covering analyst's name still not found as of edition 78.
- **Single-aggregator-only movers lists need individual verification.** See
  the dedicated Standing Facts entry for edition 78's continuation of this
  discipline on the quantum/cybersecurity-basket names.
- **The DOL's weekly initial-jobless-claims release document could not be
  parsed at edition 47** — DOL's own site continues to return HTTP 403 on
  direct fetch as of edition 78; Trading Economics and investinglive.com
  remain the reliable aggregator workaround. **Note the corrected release-day
  arithmetic in the dedicated Standing Facts entry** (the week-ended-5-
  December figure is due Thursday 10, not 11, December).
- **federalregister.gov's direct search interface remains blocked**
  (first logged at edition 48). **The Federal Register's own developer API
  (`federalregister.gov/api/v1`) remains the clearly-established first
  approach whenever the search UI is blocked** — used again at edition 78
  for three separate queries (all returning a genuine negative result on the
  reciprocal-tariff truce) and to confirm the USTR excess-capacity
  determination's hearing-request deadline.
- **SEC EDGAR's `cgi-bin/browse-edgar` company-search page (filtered by CIK
  and form type 8-K) is a highly reliable, fast way to confirm both WHETHER
  a company has reported on a given date and to find the accession number
  for the underlying exhibit — though a NAME search can still miss a filing
  a CIK search would find.** Resolved MongoDB's and NetApp's gaps at edition
  77; not needed again at edition 78 (no new earnings-figure gaps of this
  kind). Still worth trying FIRST, not as a fallback, whenever a company's
  own IR site and a general search both come up empty.
- **ECB's current policy rate: SETTLED since edition 55**, re-confirmed again
  at edition 75's December monthly audit. The Council's own next-meeting date
  is SETTLED at 16-17 December 2026.
- **NFIB Small Business Optimism Index:** nfib.com returned HTTP 403 at
  edition 62; Trading Economics worked as a fallback, carrying the October
  reading (97.8). Not re-attempted since (no new monthly release inside any
  recent window).
- **Banxico's next policy-decision date remains unresolved for a TWENTIETH
  straight edition as of edition 78; both the Spanish and English calendar
  URL paths remain dead ends.** An aggregator (MNI Markets calendar), also
  echoed by a BBVA Research 2026 calendar, continues to point to approx. 17
  December 2026. Try banxico.org.mx's own site search box directly, or a PDF
  search for "Banxico calendario 2027.pdf", at edition 79.

## Production notes (technical)
- Charts: matplotlib → PNG, referenced from HTML. **Figsize should scale to
  the chart's category count, not use one fixed size for everything.** Use
  `(9.8, 1.95)` as the ceiling for an 11-category sector-ETF-proxy panel —
  confirmed clean again at edition 78 (thirty-nine editions total: 37-43,
  45-50, 52-78). **Default to pad_frac=0.30 from the start for an
  11-category sector-ETF panel** — now confirmed across thirty-one straight
  small-magnitude 11-category panels (45-50, 52-78). For a movers chart with
  a double-digit-percent outlier, continue trying pad_frac in the 0.22-0.30
  range from the start — edition 78 used 0.22 for its 10-category movers
  chart (Rigetti -11.26% the largest mover, approx. 1.07x ratio to the
  second-largest), rendering cleanly on the first attempt. **Always render
  and visually inspect (via the Read tool) the actual PNG at or near full
  resolution before embedding it.**
- **Capped-outlier label-overlap fix (from edition 45):** shorten the
  per-bar suffix to a single trailing asterisk and add one footnote to the
  chart's x-axis label instead. No edition since 45 has actually needed
  outlier capping, including edition 78's approx. 1.07x ratio.
- **A grouped (two-series) horizontal bar chart — needed for the CFTC
  Asset-Manager-vs-Leveraged-Funds positioning chart — requires custom chart
  code.** First built at edition 44, reused at 49, 54, 65, built then cut at
  74, **built and KEPT at edition 78**. Figsize `(9.8, 2.15)` and a
  figure-level legend (`fig.legend(..., loc="lower center",
  bbox_to_anchor=(0.5, 0.0))` combined with `fig.tight_layout(rect=(0, 0.1,
  1, 1))`) rendered cleanly again at edition 78 (edition 78 used `rect=(0,
  0.12, 1, 1)`, a very close variant) — reuse this exact pattern next time.
  The next opportunity is likely edition 79 or 80.
- PDF: HTML → Chromium print-to-PDF via Playwright. Launch Chromium with an
  explicit `executablePath` and `--no-sandbox`. Do not run `playwright
  install`.
- Set margins in **exactly one place** — either the CSS `@page` block or the
  Playwright `page.pdf()` margin option, never both. Edition 78 used the
  established `page.pdf()`-only pattern again with no issue.
- **At most ONE forced `page-break-before` in the whole document:
  immediately before Annex A — and on a spillover edition, none at all.**
  **Edition 78 is a spillover edition** (sections 1-6 plus the full annex all
  ended up fitting on page 4 once both forced breaks were removed) — note
  the drafting-stage bug this edition: a SECOND forced break had accidentally
  been added before Annex C in the first draft, which is why render 1 came
  out at 6 pages instead of the expected ~5. **New checklist addition: run
  `grep -c 'class="pagebreak"'` right after drafting, before the first
  render** — the count should be 1 (non-spillover) or 0 (spillover) before
  you even attempt a render, not discovered after troubleshooting a bad page
  count.
- **MAJOR LESSON from edition 60, reinforced repeatedly since, with a
  SIGNIFICANT new wrinkle at edition 78: a CSS multi-column block can
  strand ANY of Annex A, B or C, the specific culprit varies edition to
  edition, and the highest-leverage fix also varies — and, newly, trimming
  citation COUNT alone can fail to fix it if the remaining citations' TEXT
  doesn't also shrink.** See the dedicated Standing Facts entry for the full
  four-render account. `column-fill`'s default (`balance`) remains the right
  choice; the `auto` experiment from edition 60 remains reverted.
- `<thead>` on the two-column tables pushes the layout to 5 pages — leave
  header rows as plain `<tr>`.
- **A markup-correctness trap, logged at edition 47: nest every
  `<sup class="ref">` tag inside a `<td>...</td>` pair, never as a sibling of
  one inside a `<tr>`.** Editions 55 through 78 all ran the proactive grep
  and found zero instances, a TWENTY-FOURTH consecutive clean sweep.
- Always verify the render: `pdftoppm -png -r 100` (or similar) and actually
  read the page images before delivering. **Edition 78 needed FOUR renders**
  to converge — more than edition 77's single render, though still well
  short of edition 76's seven-render ordeal. Final source count 29 (reduced
  from an initial 39 for page-budget reasons — the largest single-edition
  citation-count reduction on record, achieved via both merging AND
  wording-trims together), zero stray tildes, zero `</td><sup` instances.
  Recent render-count history: edition 74 six renders; 75 three renders; 76
  seven renders; 77 one render; **78 four renders**.

### Working settings (current baseline — retightened at edition 39 under
genuine evidence of overflow; confirmed stable across many editions'
genuinely different content volumes. Treat as the durable default; the lever
to pull on a high-volume or overflowing day is first checking for duplicated
content across sections, then merging/trimming redundant content, then
considering a citation-count-AND-wording reduction (editions 76 and 78) or
cutting a third chart (edition 74) entirely — not loosening the CSS further.)
- Letter size. Body **8.0pt** / line-height **1.20**, serif; `p`
  margin-bottom **2.4px** (matching the template baseline; edition 78 used
  this unchanged, no further tightening applied — and needed none).
- h1 14.5pt; h2 **9.1pt, margin 4px 0 1.6px 0**; h3 **7.9pt, margin 2.4px 0
  1px 0**.
- Tables **7.4pt**, **1.8px cell padding**, table margin-bottom **3px**.
- Snap-grid tiles: 7.4pt label / 9.4pt value / 7.3pt change; tile padding
  **2px 4px**, snapgrid margin-bottom **3.5px**.
- Bullet lists (`ul.bullets`): **1.4px** margin-bottom per `li`.
- Annex A: two columns at 7.1pt, same treatment as Annex B below.
- Annex B: two columns at 7.1pt, `break-inside:avoid` per `li` (left-aligned).
- Annex C: three columns at 5.5pt, left-aligned, **default `column-fill`
  (`balance`) — do not switch to `auto`.**
- Content budget: 60-second read (5 items); equities as the largest block
  plus the movers table; macro/commodities/derivatives tighter; a "This
  week's known catalysts" table plus a "Sector setup we take into [session]"
  bullet list at the end of Section 6 by default. **Lesson from edition 76,
  reused at editions 77 and 78: when many central-bank decisions cluster in
  the forward calendar, consolidate them into one Section 6 row rather than
  repeating Section 3's per-bank detail** — see "Confirmed format" above.
  **Edition 78 extended this to also merge adjacent same-or-near-date
  day-ahead rows generally**, not only central-bank ones. An optional
  "Commodities &amp; FX levels" table (combined commodities/FX/Treasuries,
  10-17 rows) is the standing default primary table for Section 4. **Edition
  78 used 13 rows.** **Always re-render immediately after adding (or
  removing) any content to confirm the page count.**
- **Edition 78 was a moderate page-budget-pressure edition** — four renders,
  more than edition 77's single-render edition but well short of edition
  76's seven-render ordeal. The specific new lesson (citation TEXT length
  mattering as much as citation COUNT when trimming Annex C) is logged in
  Standing Facts and worth applying proactively on any future dense edition,
  rather than waiting to discover it again via trial and error. Resist the
  temptation to tighten the CSS baseline further in response to any single
  dense edition; the fix is always content- or citation-level, never
  shrinking type or margins further.

**Chart selection guidance.** Placement is not editorial for the first two
charts:

- **Sector-ETF performance chart → Section 1 (Market recap), every
  edition.** Same-day closes by default. **Edition 78 used a single-day
  bar**: 5 of 11 sectors higher, Health Care (+1.57%) the new leader (a
  defensive tilt on the weak jobs headline), Technology (-3.76%) the worst
  (the chip-sector selloff).
- **Single-stock movers bar → Section 2 (Equities), every edition.**
  **Edition 78 used 10 categories** (RGTI, IONQ, MSTR, AMD, AVGO, NVDA, INTC,
  DELL, RBRK, FTNT) — deliberately spanning the session's distinct
  storylines (the quantum-reversal/cybersecurity-extension split, the
  chip-sector selloff tied to the Nvidia 10-Q-delay report, Dell's broken
  rally streak, Rubrik's fading post-earnings bounce, and the bitcoin/crypto
  continuation via Strategy).
- **A third chart only when positioning or volatility is genuinely the
  day's dominant story**, never to fill a page:
  - Fresh CFTC CoT data → the ES/NQ/RTY asset-manager-vs-leveraged-funds
    positioning chart, in **Section 5**. Editions 24, 34, 39, 44, 49, 54, 65
    and **78** have all placed it there; edition 74 built it but cut it at
    render time for page-budget reasons. **Edition 78 built it and kept it**
    — the first fresh CFTC data since 24 November, exactly as anticipated.
    **Neither edition 75's, 76's nor 77's window reached a fresh CFTC
    report**; the next one (covering 8 December futures data) is expected
    around 11 December 2026 — **edition 79's or 80's window is the most
    likely next opportunity.**
  - A single dominant earnings print with a clean, well-sourced
    implied-vs-realized-move story → a three-bar implied/historical-average/
    realized move chart in **Section 2**. Not used at editions 55 through
    78 — no edition in this stretch has sourced clean implied-vs-realized
    data for a single dominant earnings print.
  - A holiday/preview edition with no fresher data → VIX futures term
    structure with event annotations, in **Section 5**. Not used at
    editions 55 through 78 — edition 78's VIX spike (+17.39%) was itself
    newsworthy but was judged better served in prose alongside the chip-
    sector-selloff and quantum-rotation storylines, which were clearly the
    session's dominant single-stock stories.

**Edition 79 (expected to cover Friday 4 December 2026's day-ahead items and
whichever NYSE session(s) the next trigger's window actually reaches — most
likely Monday 7 December's session, possibly extending to Tuesday 8 December
if the cutoff lands late enough to catch the RBA's decision reaction).**
Edition 78 saw a confusing jobs report (a shock payrolls miss paired with an
improving unemployment rate) that still left Fed hike odds higher, a
chip-sector selloff tied to an unconfirmed Nvidia 10-Q-filing-delay report, a
quantum-computing/cybersecurity rotation that split rather than reversed
uniformly, Dell's eight-session unexplained rally finally breaking, and a
genuine update to the Huang/Nvidia governance thread (Teter's testimony
reportedly contradicting Huang's). Verify directly rather than assuming:
- **The RBA's actual 7-8 December decision** — not yet announced as of
  edition 78's cutoff; economists split between a hold (CommBank, NAB,
  Westpac) and a cut (ANZ).
- **The Fed's 8-9 December decision (an SEP meeting) and the Bank of
  Canada's 9 December decision** — both now imminent; the Fed's blackout
  period (through 10 Dec) means no further Fed-speaker signal is expected
  before the decision itself. DeFi Rate's blended read stood at approx. 97%
  for a hike as of edition 78's cutoff (Sunday 6 Dec 7:31pm ET) — re-verify
  fresh, don't assume it holds.
- **US government funding** — H.R. 6500 expires 11 December 2026, now just
  days away at edition 78's own date; check urgently for any new CR, deal,
  or escalation.
- **Whether the chip-sector selloff (NVDA, AMD, AVGO, INTC, AMAT, MU) tied to
  the Nvidia 10-Q-filing-delay report extends, reverses, or gets a company
  response/confirmation/denial** — the report was secondary-sourced
  (Semafor) and unconfirmed by Nvidia as of edition 78's cutoff.
- **Whether the quantum-vs-cybersecurity split (quantum names reversing
  hard, cybersecurity beneficiaries mostly holding) continues to diverge or
  converges** — both legs need independent per-ticker re-verification, not a
  single "fading" or "holding" label.
- **Whether Dell's post-rally reversal, or any of the HP/Workday/Rubrik
  cluster's moves, finally acquires a confirmed driver** — all remain
  completely unexplained after three editions' dedicated search attempts for
  Dell specifically.
- **The full transcript of Jensen Huang's Tuesday 1 December House
  testimony** — still unreleased as of edition 78's cutoff despite an
  expectation (per ABC News) it would surface "midweek," now well past that.
- **Formal White House/Treasury confirmation, denial, or a specific
  mechanism for a possible Nvidia government equity stake** — still only
  informally floated as of edition 78.
- **Friday 4 December's own Treasury par yields (2yr/10yr/30yr)** — retry the
  Newsquawk Treasury Wrap method fresh (it worked cleanly for Thursday's
  figures at edition 78); don't assume a repeat of Friday's suspected
  stale-content issue.
- **MBA weekly mortgage applications** — unretrieved for a fifth straight
  edition.
- **Banxico's next-decision date** — both calendar URL paths dead for a
  twentieth straight edition; try banxico.org.mx's own site search box or a
  PDF search for "Banxico calendario 2027.pdf."
- **A US primary-source document confirming the reciprocal-tariff IEEPA
  truce extension to 10 January 2027** — nineteen straight editions of
  trying with nothing found.
- **The next CFTC CoT report (covering 8 December futures data)** — expected
  around 11 December 2026; build the ES/NQ/RTY positioning chart again if it
  falls inside the window.
- **Silver's vendor gap (Investing.com vs. Yahoo Finance)** and **Yahoo's
  broader FX-cross-data reliability pattern** (now 3 of the last 4 editions
  as the identified outlier) — both worth a fresh look to see if either
  resolves or recurs.
Dates to hold on to (edition-to-session mapping: 76 published Thu 3 Dec,
covering Wed 2 Dec; 77 published Fri 4 Dec, covering Thu 3 Dec; 78 published
Mon 7 Dec, covering Fri 4 Dec + the trade-free weekend). RBA decision 7-8 Dec
2026; the Fed and BoC both meet 8-9/9 Dec 2026; SNB 10 Dec 2026; weekly
jobless claims (week ended 5 Dec) due Thu 10 Dec; US funding deadline 11 Dec
2026; next CFTC CoT report approx. 11 Dec 2026; November PPI 15 Dec 2026;
Riksbank approx. 16 Dec 2026; the ECB and BoJ both meet 16-18 Dec 2026; BoE
and Norges Bank both 17 Dec 2026; Lutnick's Senate testimony 17 Dec 2026;
Banxico approx. 17 Dec 2026 (unconfirmed). **The next monthly settled-facts
audit falls on whichever edition covers the first NYSE session on or after 1
January 2027.**

## Edition log
Compact history for continuity — enough for the next edition to know the
last cutoff, avoid repeating items, and see any standing open threads. Older
editions are condensed; keep the most recent edition in full detail, the
prior one condensed to a medium paragraph, and fold editions further back
into the running mega-block once they've had their turn as the condensed
paragraph.

**Condense on a schedule, not on a whim. Once this spec exceeds 100,000
bytes, condense the log as part of that run.** Condensing means folding the
OLDEST full-detail and medium entries further back into the mega-block; it
never means dropping a rule, a standing fact or an open thread, which live
outside the log and are not space to reclaim.

**The spec carried into edition 78 was over the 100,000-byte threshold again
— this run (producing edition 78's own carried-forward spec) condenses the
log again.** This run folds edition 76 into the mega-block (now "Editions
1-76"); edition 77's own full-detail entry is condensed down to a medium
paragraph; edition 78 is added in full detail. There is no maximum size;
condensing is housekeeping done by the run itself, not a check to pass.

**Editions 1–76 (condensed):** established the format (edition 1 baseline;
edition 2 revised weighting/sourcing; edition 3 fixed the ET-cutoff math);
corrected the Fed Chair premise to Kevin Warsh at edition 6 (settled since);
tracked the Jackson Hole keynote and the resulting rate-odds repricing
through editions 10–18; resolved the SPDR-sector-ETF-proxy and CBOE-feed
sourcing techniques at editions 10–11; corrected the FOMC decision date to
Wednesday 16 Sept at edition 18. Major single-name events across editions
1-21: Moderna's melanoma-data spike/unwind, Nvidia's Q2 FY27 beat/Hugging
Face acquisition, Walmart/Advance Auto Parts/Deere earnings, the
PayPal-Stripe deal collapse, California SB 492 hitting utilities, an
Iran/Hormuz escalation cycle repeatedly driving oil, Lululemon's
guidance-slash collapse, Canada's approx. $27.6bn retaliatory tariffs,
Apple's first Ternus-era product event, Oracle's Q1 FY27 vol-crush beat, the
Fed debate flipping from "hold vs. cut" to "hold vs. hike," and Anthropic
CEO Dario Amodei's AI-safety essay driving a chip-selloff/cybersecurity
rotation. **The Sept 15-16 FOMC meeting and its aftermath (editions
21-23):** the Fed hiked 25bp to 3.75%-4.00% unanimous 12-0; BoE held at
3.75% (6-3). Editions 24-33: a record September triple-witching, Xenon
Pharmaceuticals -30.7%, Buffett stepped down as Berkshire chairman, BoJ
hiked to approx. 1.25%, a chip rally to a then-record Nasdaq, a
financials-led rotation, a 19-year 10-year yield high, MGM -10.99% on a
withdrawn take-private bid, the Trump-Xi summit and the US-China $30bn
tariff-cut agreement, an Iran Hormuz offer rejection, Kodiak Sciences
+177.96% (first capping case), a volatile round-trip close, a hot ISM Prices
Paid print and Nike's missed guidance. Editions 34-43 (early-mid October):
a badly-missed September jobs report drove a broad risk-on rally and powered
the first CFTC positioning chart; two same-day cash buyouts (PTC, RXO);
Nasdaq Composite records; a hot September ISM Services print; FOMC minutes
showed unanimous 12-0 but only "most" backing a further move; the
Paramount Skydance/Warner Bros. Discovery merger closed; a 2-year Treasury
33bp gap and a three-way GBP/USD conflict both resolved; SpaceX's approx.
$8bn spectrum purchase; Goldman upgraded Palantir; a value/growth split on
memory-chip weakness; big-bank and UnitedHealth/J&amp;J earnings (JNJ's GAAP
EPS collapsed on a one-time talc charge); Bumble's +56.58% (an Ithaca
Holdings buyout); the first vendor-retroactive-revision trap hit
WTI/Brent/Henry Gas; September CPI printed hot, triggering the broadest
risk-off session in weeks; a second straight blowout PPI barely moved Fed
odds; an overnight memory-chip rout reversed on Nvidia's CoreWeave defense;
Ericsson's beat drove +11.80%. Editions 44-53 (mid-late October): equities
fell broadly on renewed AI-infra doubts (Nasdaq's worst week since June);
both CBOE feed bugs appeared simultaneously; a FreightWaves "+12%" J.B. Hunt
headline was flatly wrong; equities rebounded on narrow breadth with biotech
extremes (Silence Therapeutics +125.58%, EyePoint -85.28%); the chart's
first outlier-capping use surfaced a label-overlap bug (fixed via
asterisk+footnote); China's Q3 GDP release-date dispute resolved; a sharp
rotation reversal with Salesforce's $47.50/share Braze buyout (BRZE
+51.70%); equities extended a rally a second session with a dense
Tue-close/Wed-open earnings cluster, New Mexico's Judge Mathew ruling Meta
owes $25bn; a tech-led rotation (Meta -6.98% post-earnings); a modest narrow
risk-off session; a broad risk-on reversal (Surgery Partners +47.62%,
Range Resources +17.66% on confirmed M&amp;A; the largest-yet Brent
vendor-revision trap); a third straight up session on narrow breadth with
AP's own wire saying "most S&amp;P 500 stocks fell" even as the index rose;
a dense pre-FOMC earnings morning (Boeing -10.69% miss, JetBlue +18.99%
despite missing); the Oct 28 FOMC held at 3.75%-4.00% on a 10-2 hawkish
dissent (Cook, Hammack) — the Committee's first dissent of any kind logged;
Bank of Canada hiked 25bp to 2.50%; Microsoft/Alphabet/Fortinet/Carvana all
produced beat/reaction mismatches; Q3 GDP (+3.4%) and September core PCE
(+3.1%) printed hot and were shrugged off; Alphabet lost approx. $500bn of
market value in a session (-12.64%); Amazon's "double miss on the surface"
masked AWS strength; ServiceNow -26.95%, Intel -23.04% AH, Caterpillar
-9.25% all demonstrated beat-and-raise guarantees nothing; a fabricated
Barclays PayPal downgrade was investigated and dropped; first draft ran a
genuine 6 pages, needing roughly a dozen trim rounds (the clearest
page-overflow cautionary tale on record until edition 74). Editions 54-63
(Nov 2-13): a tech-led selloff on Intel's historic -28.58% collapse (worst
day since 1974); the November monthly settled-facts audit completed
cleanly; crude collapsed 7-11% on an Iran/US thaw signal; Apple fell on a
soft margin outlook; Marvell agreed to acquire Lumentum; a megacap/AI
bounce; RBA's fifth 2026 hike (first-ever split vote); AMD's Q3 beat drew a
genuinely positive AH reaction; the 3 November US midterm elections
(Democrats won both chambers) drove the Dow to 53,356.12; Riksbank's
surprise hike to 2.00%; a full reversal on an AI-capex/data-center-
moratorium scare (S&amp;P -4.4%, zero of 11 sectors higher, VIX's sharpest
one-day increase on record); BoE hiked to 4.00%, Banxico reportedly cut to
6.25% (later primary-confirmed); a much-stronger-than-expected October jobs
report snapped December hike odds back up; an 11-of-11-sector relief rally
on an Iran de-escalation oil crash, with Nvidia alone falling on a dramatic
board-investigation claim initially excluded as uncorroborated — overturned
as TRUE the very next edition; October's hot CPI (no y/y figures, an
appropriations-lapse gap) firmed hike odds; Veterans Day's broad
CoreWeave-led relief rally (+24.71% on its own Q3); SEC EDGAR resolved a
SKYD/PSKY ticker-identity confusion; midterm certification clarified as
having no single national step at all; **NVIDIA's own 8-K confirmed Jensen
Huang's resignation** as President/CEO/board member, the dominant story by a
wide margin (NVDA -4.34%); this edition's own date line contained a
weekday-name error, caught and corrected the next edition. Editions 64-73
(Nov 16-30): a sharp reversal into Nvidia's chip-sector rivals on
profit-taking; October PPI mixed; first correction box since edition 53; the
post-Huang-resignation chip slide extended a third session ahead of
NVIDIA's own earnings, powering a fresh CFTC positioning chart;
Thanksgiving/Friday-half-day promoted to SETTLED; NVIDIA's Q3 FY2027 beat
crushed consensus but the AH reaction was disputed across vendors, and new
Board Chair Harvey Jones said the board did not intend to reinstate Huang;
Home Depot's beat-and-raise nonetheless fell; NVIDIA's AH pop fully
round-tripped, the chip-sector read-across rally broadened (AMD/Broadcom's
figures were originally published SWAPPED, corrected the next edition via a
second correction box); FOMC minutes flagged AI-capex as an inflation risk
for the first time; Anthropic's (ANT) record-breaking Nasdaq debut ($81.3bn
raised) was the dominant story against a sharply selling-off broader market
(a sixth straight loss, worst breadth of the stretch); AMD fell on
short-seller Hunterbrook's China/IEIT allegations; a severe, broad AI-sector
capitulation put the S&amp;P and Dow into correction territory (worst week
since March 2020), the PHLX Semiconductor Index fell 10.7% with no single
catalyst; two new Nvidia government-scrutiny threads surfaced; UMich final
November sentiment rose sharply to 51.5; **Nvidia's board reinstated Jensen
Huang as President/CEO effective immediately**, reversing its own 17 Nov
position — NVDA surged +31.59% to $165.19, its best day since May 2003,
powering this report's largest single-session index reversal yet, with
December FOMC hike odds re-firming to approx. 94%; a broad reversal of the
Huang-reinstatement rally even as the Dow closed above 50,000 for the first
time, Analog Devices plunging -17.37% on a beat with soft guidance (an
unresolved "no driver" instance at the time); a violent but short-lived
intraday AI-capex whipsaw mostly reversed into a calm close, ADI's mystery
plunge resolved (soft guidance, higher capex plan, three price-target cuts),
a four-name earnings cluster (HP, Dell, Workday, Deere) drew four correlated
positive reactions, Q3 GDP's second estimate revised up sharply to +4.3%; a
broad, unanimous post-holiday rally (all 11 sector ETFs higher, a record
$13.1bn Black Friday online-spending day) with the AI-capex complex
reaccelerating across the board, SanDisk (+15.96%) the session's largest
mover, December FOMC hike odds resolved cleanly to approx. 94%, CBOE's feed
hitting a third distinct failure mode, LME copper rebounding sharply with no
confirmed driver. **Edition 74** (Tue 1 Dec, covering Mon 30 Nov): a
narrower-breadth advance (5 of 11 sectors) as the AI-capex complex rallied a
second straight day, Bloom Energy +18.03% the session's largest move,
Anthropic +15.86% on a safety-driven pretraining delay plus MSCI inclusion;
HP's rally reversed while Dell extended its own unexplained rally to a
fifth session; December FOMC hike odds firmed to approx. 95%; a
Thanksgiving-delayed CFTC report showed asset managers near-record net long
S&amp;P 500 futures; needed six renders (only cutting a built third chart
entirely converged it), the first time Annex-text trimming alone proved
insufficient; 29/29 sources clean. **Edition 75** (Wed 2 Dec, covering Tue 1
Dec): triggered and completed the December monthly settled-facts audit
cleanly (two sourcing refinements only — BoJ clarified as a HOLD, Norges
Bank's decision-date clarified as 23 Sept). The dominant story was
macro-political: Trump said he was "seriously" weighing a US government
equity stake in Nvidia, lifting the whole AI-capex complex a third straight
session; per AP's wire, S&amp;P 500 +0.81% to 7,404.20, Nasdaq +1.31% to
24,800.05, Dow +0.22% to 50,935.33, Russell 2000 +0.54% to 2,766.06; breadth
narrowed to 6 of 11 sectors higher. Rubrik's post-earnings selloff deepened
to a cumulative approx. -27% two-session decline despite a clean beat; HP
and Dell's divergent unexplained post-earnings patterns continued; zero
verifiable analyst actions found on NVDA/AMD/AVGO/MU, an 18th straight dry
spell. Commodities posted unusually large oil/gas moves (driver
unconfirmed) while Brent's own Investing.com page showed an internal
inconsistency; USD/JPY broke a three-edition clean cross-vendor streak;
Treasury par yields for Tuesday could not be verified by any method (later
resolved via FRED's lag at edition 76). The VIX complex compressed sharply
(-12.30%, flipping into contango). No third chart. Needed three renders to
converge; 35/35 sources clean after one quick fix. **Edition 76** (Thu 3
Dec, covering Wed 2 Dec): no monthly audit due. The dominant story was
Jensen Huang's closed-door congressional testimony becoming partly public,
halting a four-session AI-capex rally — his 11-plus-hour House interview saw
Democrats say he admitted chip diversion to China for the first time, while
Republicans quoted him calling smuggling a "complex problem"; NVDA fell
-3.00% and every other tracked AI-capex name also closed lower. The WSJ's
SEC-probe claim was independently corroborated by Reuters, closing a
five-edition non-corroboration streak. Salesforce beat Q3 FY2027 estimates
but guided soft, falling -1.09% regular session then a further -10.70% AH;
MongoDB collapsed -19.38% (figures unobtainable this edition, later resolved
at 77); NetApp fell -6.78%. Per AP's wire: S&amp;P 500 -0.04% to 7,401.26,
Nasdaq -0.45% to 24,689.01, Dow +0.63% to 51,257.32, Russell 2000 +0.55% to
2,781.24 (confirmed after catching a stale-date republish). Breadth improved
to 7 of 11 sector ETFs higher: Health Care +1.69% best, Technology -0.89%
worst. The HP/Dell/Workday/Rubrik cluster showed all four posting modest
same-direction moves for the first time (a pattern that did NOT hold into
Thursday). Commodities: WTI's cross-vendor gap resolved; Henry Hub's
Tuesday move was revised down on recheck; Brent's conflict got worse (a
direction flip, later resolved at 77); LME copper posted a fourth straight
no-driver session; USD/JPY's cross-vendor gap narrowed sharply. Treasury par
yields: Tuesday's levels resolved via FRED's lag, but Wednesday's own levels
remained unverified. The VIX complex extended its vol-crush a second
straight session (-4.57% to 18.38, full contango). No third chart. Needed
seven renders to converge — the overflow traced to Annex C again, fixed via
a citation-COUNT reduction (merging six single-method commodity/FX
citations into one shared number) rather than a text trim. Also
consolidated Section 6's day-ahead table into Section 3's policy-rate table
(a reusable lesson, reused again at editions 77 and 78). 25/25 sources clean
after deliberately reducing from an initial 31; zero stray tildes; zero
`</td><sup` instances.

**Edition 77 (condensed)** — Friday 4 December 2026, covering Thursday 3
December 2026's full session. No monthly audit due. The dominant story was
actually a quantum-computing scare over Bitcoin's long-term cryptographic
security — genuinely bigger than the ongoing Huang/Nvidia governance thread:
IonQ +20.32% to $34.64 and Zscaler +14.27% to $302.75 (both independently
re-verified), while Bitcoin-proxy Strategy (MSTR) fell -15.49% to $70.96 on
the same fear, lifting Technology to the session's best sector (+1.84%).
Jensen Huang testified PUBLICLY for the first time, before the Senate
Banking Committee, saying he believes Nvidia chips "are being smuggled" and
is "not sure" he still holds a security clearance; the committee voted to
authorize a subpoena of Commerce Secretary Lutnick, who has since agreed to
testify 17 December. NVDA itself fell -0.76% to $150.57 even as the rest of
the AI-capex basket rallied hard on unrelated news (AMD +7.14%, Micron
+5.78% on a same-day Goldman upgrade, Intel +4.23%, Applied Materials +3.88%
— the latter closing, by genuine coincidence, at the identical price to
Broadcom, $344.08 each, independently re-verified as not a ticker swap).
MongoDB's and NetApp's actual Q3/Q2 FY2027 figures, unobtainable for two
straight editions, were recovered via direct SEC EDGAR CIK-based 8-K
lookups — now the proven default method for this failure mode. Salesforce's
post-earnings slide extended a third straight session (-4.93% to $182.88);
Rubrik surged +16.40% to $118.74 with no confirmed catalyst; Dell extended
an eighth straight unexplained rally (+5.33% to $376.18). Per AP's wire (via
wtop.com mirror): S&amp;P 500 +0.1% to 7,405.98, Nasdaq +0.3% to 24,773.02,
Dow -0.2% to 51,156.87, Russell 2000 -0.1% to 2,778.70 — all four deltas
reconciled arithmetically against Wednesday's closes. Breadth narrowed to 6
of 11 sector ETFs higher. Weekly jobless claims closed a four-edition
sourcing gap (DOL's 403): week ended 21 Nov printed 189,000, week ended 28
Nov printed 181,000, both via Trading Economics/investinglive. A new, fifth
US-China tariff thread surfaced (USTR's Section 301 excess-capacity
determination). Commodities: Brent's direction-flip conflicts (Wed and a
fresh Thu one) both resolved via a third source; GBP/USD produced a fresh
direction-flip conflict resolved via xe.com siding with Investing.com,
mirroring edition 76's USD/JPY resolution; LME copper posted a fifth
straight no-driver session with a news-vs-price mismatch. Treasury par
yields: Wednesday's levels resolved via FRED's lag, but Thursday's own
levels hit a harder failure mode (the Fiscal Data API's own dataset catalog
confirmed to expose no par-yield-curve endpoint at all). The VIX complex
ticked up modestly (+0.44% to 18.46) after two vol-crush sessions, full
contango holding a third session. No third chart (CFTC's next report fell
just outside the window). Needed only ONE render to converge — the easiest
edition since 72. 25/25 sources clean on the first check; zero stray
tildes; zero `</td><sup` instances. One drafting-stage error was caught and
fixed before finalizing: an edition-count miscount briefly conflated the
tariff-truce thread's count with Banxico's, corrected before the PDF was
finalized.

**Edition 78 (most recent — full detail)** — Monday 7 December 2026,
covering Friday 4 December 2026's full session (research window Thu 3 Dec
2026 20:00 ET through Sun 6 Dec 2026 20:21 ET — Friday's close/AH plus the
trade-free weekend, the window's one NYSE session). No monthly audit due
(completed at edition 75; next falls on the first edition covering a
session on or after 1 January 2027).

**The dominant macro print was a genuinely confusing November 2026 jobs
report.** Nonfarm payrolls fell -6,000 (first decline since July 2026)
against a pre-release consensus of approx. +90,000, yet the unemployment
rate improved to 4.0% from 4.1% and average hourly earnings growth
decelerated slightly. September and October payrolls were both revised down
sharply (a combined 78,000). Despite the weak headline, DeFi Rate's blended
Fed-odds read FIRMED to approx. 97% for a December hike, up from approx.
95% — a notable divergence from the usual "weak jobs print lowers hike odds"
pattern, apparently because the unemployment improvement and a persistent
inflation backdrop dominated the market's read. Market reaction was
bifurcated: cap-weighted indices fell (S&amp;P -1.5%, Nasdaq -2.4%) while
the broader, equal-weighted market rose, per AP's own framing — the decline
was concentrated entirely in a separate story, a chip-sector selloff tied to
secondary (Semafor) reports, unconfirmed by Nvidia, that it may miss its
10-Q filing deadline: NVDA -7.81%, AMD -8.01%, AVGO -7.82%, Intel -7.22%,
Applied Materials -6.53%, Micron -4.47%.

**The quantum-computing/cybersecurity rotation (new at edition 77) split
sharply rather than reversing as one block** — a genuinely new pattern worth
tracking going forward. Pure-play quantum names gave back essentially all of
Thursday's gains (IonQ -10.54% to $30.99, Rigetti -11.26% to $10.68) while
the cybersecurity names the same scare had lifted mostly held or extended
(Fortinet +8.31%, Cloudflare +2.77%, Palo Alto Networks +1.02%, Lattice
flat). Bitcoin-proxy Strategy (MSTR) extended its own decline (-9.24% to
$64.40) as bitcoin fell below $49,000, a two-year low.

**The Nvidia/Huang governance thread saw a substantive update**: Tim
Teter's (Nvidia's General Counsel) own closed-door House testimony outcome
became known, reportedly contradicting Huang's prior-day account of who
oversaw export-control compliance — committee leadership from both parties
described the two accounts as conflicting. Huang's own full transcript
remains unreleased despite an earlier expectation it would surface
"midweek." Lutnick's 17 December Senate testimony date was reconfirmed, no
change.

The HP/Dell/Workday/Rubrik cluster's drift continued with Dell's own
eight-session unexplained rally finally BREAKING (-5.59% Friday, no driver
found for either the run or its end); Rubrik added a further +3.29% (a
fading continuation of Thursday's +16.40% bounce); Salesforce extended its
post-earnings slide a fourth straight session (-1.45% to $180.23).

Per AP's wire (via wtop.com and a second mirror, ajc.com): S&amp;P 500 -1.5%
to 7,297.07, Nasdaq Composite -2.4% to 24,186.78, Dow -0.8% to 50,760.79,
Russell 2000 -0.2% to 2,772.90 — all four deltas reconciled arithmetically
against Thursday's closes and independently corroborated by a third market
digest. Breadth narrowed to 5 of 11 sector ETFs higher (from 6 of 11):
Health Care +1.57% the new leader (defensive tilt, no specific dated
catalyst found), Technology -3.76% by far the worst (the chip-sector
selloff).

November 2026 ISM Services PMI (55.8%, beating consensus) and October 2026
factory orders (+1.0% m/m) were both RESOLVED this edition via secondary
wires, closing two gaps open since edition 77. A spec-internal dating error
was caught and corrected: the week-ended-5-December jobless claims figure is
due Thursday 10, not 11, December (11 December 2026 is a Friday).

Commodities: WTI and Brent both showed rare 3-way vendor agreement
(Investing.com, Yahoo Finance, Newsquawk) — a notably clean session; Henry
Hub remained single-vendor sourced; gold hit a clean snapshot-vs-close trap
(an intraday approx. $100 drop fully reversed by the close on the weak jobs
print); silver showed a fresh, unresolved vendor gap; LME copper broke its
five-session no-driver streak with a genuine, sizeable decline. FX: Yahoo
Finance was the outlier on ALL THREE major pairs simultaneously (the most
pronounced instance yet of a developing 3-of-4-editions pattern), resolved
via Investing.com+xe.com agreement. Treasury par yields: Thursday's levels
were finally resolved via a NEW method (Newsquawk Treasury Wrap + FRED),
closing a two-edition gap; Friday's own levels hit a suspected stale-
content/duplicate-publishing issue and were excluded.

The VIX complex spiked +17.39% to 21.67 (the sharpest jump since the
November AI-capex scare), flipping the term structure into a front-end
kink. **The CFTC positioning chart was BUILT (and kept) for the first time
since edition 65/74** — the first fresh CoT data since 24 November,
showing asset managers heavily net long and leveraged funds net short
across ES/NQ/RTY.

**Needed FOUR renders to converge to 4 pages** — a moderate-pressure
edition. Render 1 (6 pages) had a drafting-stage bug: two forced pagebreak
divs instead of one. Render 2 (5 pages, both breaks removed per the
spillover rule) showed sections 1-6 plus the full annex overflowing by
about a page. Render 3 (5 pages, after substantial Annex A/B trims and
Annex-C citation-NUMBER-only merges) still stranded only the trailing
3-line Method note — a genuinely new lesson: merging citation numbers
without shortening the merged entries' TEXT doesn't shrink the column
block's rendered height, because `column-fill:balance` redistributes freed
space across columns rather than shrinking the block's footprint. Render 4
(4 pages) finally converged after rewriting Annex C's entries tersely
(cutting actual words, not just citation-number count) on top of reducing
entry count from 39 to 29 total. 29/29 sources clean after several rounds of
mid-edition citation merges; zero stray tildes; zero `</td><sup` instances.
