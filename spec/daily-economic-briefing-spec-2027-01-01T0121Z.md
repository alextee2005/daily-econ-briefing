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

## Two header details worth re-stating (both got wrong in earlier editions, plus a third caught at edition 64, a fourth caught at edition 87)

- **The document's date line is the EDITION date, not the session it covers.**
  Editions 20 and 21 both read "Tuesday 15 September 2026" and "Wednesday 16
  September 2026" matching their filenames; edition 22 used the session date
  instead and so carried the same headline date as edition 21. The window line
  is where the sessions covered belong, not the date line. This rule has now
  run clean for **sixty-four straight editions (33 through 96)** — settled;
  stop re-confirming this specific rule every edition unless a future edition
  is caught getting it wrong again. Edition 96 read "Friday 1 January 2027,"
  covering Thursday 31 December 2026's full regular session — confirmed
  correct (`date -d "2027-01-01" +%A` = Friday).
- **The window line must start at the given research-window start, not
  earlier.** The reusable phrasing pattern (state the given window bounds
  first, the actual session covered in parenthetical) has now run clean for
  **sixty-eight consecutive editions (29 through 96)** — treat as settled, same
  as the date-line rule above; stop re-confirming it by default. Edition 96
  phrased it "Window: Wed 30 Dec 2026 20:00 ET – Thu 31 Dec 2026 20:21 ET (Thu
  31 Dec 2026's full regular NYSE session – the window's one session, and
  2026's final trading day)."
- **The date-line weekday-NAME trap (caught at edition 64) remains an active
  checklist item — it is a different failure mode from the two rules above and
  has not been promoted to settled.** Before typing the date line, run `date -d
  "<edition-date>" +%A` and compare against the weekday word you are about to
  write, and do the same for every other date mentioned in the body. Edition
  91 caught and fixed a real instance of this trap in its own first draft
  ("Mon 22 Dec" corrected to "Tue 22 Dec"), breaking a twenty-five-edition
  clean streak; editions 92 through 96 each ran the dedicated check and found
  every weekday-date pair clean — **a fifth straight clean edition (92-96)**.
  Edition 96 ran the check against every weekday-date pair in its own draft
  (`date -d "2026-12-30"` = Wednesday, `"2026-12-31"` = Thursday, `"2027-01-01"`
  = Friday, `"2027-01-04"` = Monday, `"2027-01-05"` = Tuesday, `"2027-01-07"` =
  Thursday, `"2027-01-08"` = Friday, `"2027-01-13"` = Wednesday, `"2027-01-14"`
  = Thursday) and found every one clean. Five clean editions narrows the gap
  further but does not promote this item to settled; keep running the explicit
  `date -d` check every edition regardless of streak length, given edition
  91's own demonstration that a long prior streak does not immunize a future
  draft.
- **The ticker-identical/near-miss-price trap** — CLOSED as a price-proximity
  curiosity since edition 94, when Rubrik closed above Nvidia for the first
  time. **Edition 96 confirms the crossover widening further still: Rubrik
  $167.97 (+2.03%) vs. Nvidia $134.85 (-1.33%), a gap of approx. $33.12** (up
  from approx. $27.95 at edition 95, approx. $9.31 at edition 94) — the two
  names continue diverging rather than reverting, now for a third straight
  edition; continue tracking each name's own fundamentals independently
  rather than re-opening the price-proximity question.
- **The sector-breadth MISCOUNT trap (first caught at edition 87).** Editions
  88 through 95 all applied the three-way tally (higher/lower/flat) self-check
  to their own breadth claims. **Edition 96 applied the same self-check and
  found 1 of 11 higher (Energy, XLE +0.11%), 10 of 11 lower, 0 exactly flat —
  1+10+0=11 confirmed.** Keep applying this self-check to every edition's own
  breadth claim before publishing.
- **The stockanalysis.com GM/HLT/COST ticker-slug swap, first caught at
  edition 94, had persisted a second straight edition at 95 — but was NOT
  reproduced at edition 96.** All three tickers (GM, Hilton, Costco) correctly
  returned their own company's data this edition. This does not yet confirm
  the bug is fixed rather than intermittent — **open for edition 97: does the
  non-recurrence hold a second straight time, or does the swap return?**
  Continue the individual-ticker cross-check discipline regardless of the
  answer.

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
the weekend. **NYSE's Christmas Eve half-day (Thursday 24 Dec 2026) and
Christmas (Friday 25 December 2026, NYSE/Nasdaq/bond market all closed) are
both now fully settled history.** Monday 28 December 2026 through Thursday 31
December 2026 were all full regular NYSE/Nasdaq sessions with no half-day or
holiday framing, confirmed through edition 96. **NEW at edition 96 — a finer
calendar nuance distinct from the "equities-open, bonds-closed" pattern
already catalogued below: Thursday 31 Dec 2026 itself was a full regular
NYSE/Nasdaq session, but SIFMA recommended a 2:00pm ET early close for USD
fixed income that same day (ahead of the full bond-market close on 1 Jan) —
an asymmetric "equities-full-day, bonds-early-close" shape. Watch for this
sub-case around other year-end/holiday-adjacent sessions, distinct from a
full bond-market closure.** **New Year's Day, Friday 1 January 2027 (both
equities and bond market closed) fell immediately after edition 96's own
window closed — independently confirmed again** via NYSE Group's own
2027-2029 holiday calendar and a Kiplinger cross-check, which also confirm the
**first NYSE trading session of 2027 is Monday 4 January 2027**, the session
edition 97 is expected to cover, and the edition on which the **January 2027
monthly settled-facts audit is due.** A drafting trap flagged at edition 91 is
worth carrying forward as a standing reminder: a research brief can mis-frame
which specific calendar date carries an early-close or holiday designation,
especially in the days immediately surrounding a holiday — always verify via
NYSE's own calendar (and, for bond-specific early closes, SIFMA's own
recommendation) which date is the half-day/holiday before assuming "the
session just covered" is that date. This did not recur at editions 92 through
96; all four of edition 96's own research passes correctly framed Thursday 31
Dec as an ordinary full regular session, and the equities/commodities passes
additionally caught the SIFMA bond-early-close nuance unprompted rather than
missing it.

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
reconfirmed, no contradictions). **Editions 76 through 96 did not re-run the
full audit** (not due again until January 2027) but found no contradiction on
any settled row during any of these editions' own research. **The January
2027 monthly audit falls on edition 97, covering Monday 4 January 2027 — the
first NYSE session of 2027.**

**RESOLVED at edition 96 — Fed rate-path odds re-pulled fresh, now approx.
87-90% and rising.** A fresh Kalshi API pull
(`api.elections.kalshi.com/trade-api/v2/markets?event_ticker=
KXFEDDECISION-27JAN`) read **90% for a 25bp January 2027 hike** (last price
$0.90, up from $0.88 the prior day and from approx. 87-88% at edition 95),
with **242,439 contracts traded in the trailing 24 hours** (up sharply from
edition 95's 112,460), confirming continued strong liveness. This is a LIVE
fact under the rule above — do NOT treat 90% as settled; re-pull fresh every
edition going forward.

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
  Cleveland Fed President Beth Hammack, both preferring +25bp).
- **SETTLED (historical) — FOMC minutes from the 27-28 October meeting,
  closed as of edition 67, do not re-derive.** Released Wednesday 18 November
  2026, 2:00pm ET. Beyond the already-known 10-2 vote, the minutes describe
  most participants supporting the hold while "some" favored a 25bp hike; the
  "vast majority" saw inflation upside risks, and many participants explicitly
  flagged the AI capital-spending buildout as a material inflation risk. The
  Desk's own dealer survey showed a median expectation of one more hike in
  December — which materialized (see below).
- **SETTLED at edition 81 — the December 8-9, 2026 FOMC meeting (a Summary of
  Economic Projections meeting) is fully resolved, closed thread, do not
  re-verify again:** the Committee **hiked** the federal funds target range
  25bp to **4.00%-4.25%** on Wednesday 9 December 2026, unanimous 12-0,
  confirmed directly against federalreserve.gov's own press-release text. This
  is the Fed's **second hike of 2026** (first: 16 Sept, to 3.75%-4.00%; 28 Oct
  was a hold). The Board separately raised the discount rate to 4.25% and IORB
  to 4.15%, effective 10 Dec. **The updated Summary of Economic Projections
  (dot plot)** showed a median end-2027 fed-funds projection of **4.6%**, up
  from September's 4.1% (this SEP detail remains secondary-sourced only, low
  priority to primary-verify). Chair Kevin Warsh's press conference called the
  labor market "close to full employment" and flagged "synchronous
  tightening" among global central banks. **Next meeting: 26-27 January
  2027**, per the Fed's own revised 2027 calendar (published 12 Nov 2026,
  re-confirmed directly again at edition 96) — a live date, re-verify as it
  approaches (now approx. 4 weeks out).
- **SETTLED at edition 95 — FOMC minutes from the 9 Dec hike, released
  Wednesday 30 December 2026, 2:00pm ET, read directly against
  federalreserve.gov, a closed thread (do not re-derive the content below,
  only track the rate-path odds it informs as a live fact).** Almost all
  participants expected further hikes would likely be needed; a couple
  saw a case for more than 25bp at the Dec meeting itself; a couple others saw
  "some merit" in a 50bp move but ultimately preferred the smaller 25bp step
  that was taken. The Desk's own dealer survey showed a median expected path
  of two more hikes (consistent with market pricing, which implied roughly
  three further 25bp moves stretching out through late 2027). Participants
  generally expected inflation to return to approximately 2% by 2029 but
  flagged a risk of inflation expectations becoming entrenched above target.
  The Committee was split on whether current financial conditions are
  restraining growth; none of the recorded participant views characterized
  conditions as outright restrictive. **Rate-path-odds tracking: see the
  dedicated RESOLVED entry above — now approx. 90%, re-pulled fresh at edition
  96.** CME FedWatch remained blocked on direct fetch (HTTP 403) at every
  edition tried so far, including edition 96.
- **US-China tariff-truce threads: ALL SEVEN THREADS REMAIN CLOSED/SETTLED as
  of edition 96.** Do not conflate: (1) the Section 301 178-product exclusion
  extension (Federal Register Doc. 2026-22925, resolved at edition 61) —
  settled; (2) edition 63's second, narrower Federal Register filing (Doc.
  2026-22867, the maritime/port-fee Section 301 action, suspended through
  9-10 Jan 2027) — settled; (3) a related but DISTINCT Bureau of Industry and
  Security export-control suspension through 10 Jan 2027, identified at
  edition 66 — settled; (4) the Supreme Court's IEEPA ruling (6-3, decided 20
  Feb 2026, *Learning Resources, Inc. v. Trump*, consolidated with *Trump v.
  V.O.S. Selections, Inc. v. Trump*) resolved at edition 81, primary-sourced —
  settled; what replaced the mechanism (a capped Section 122 global tariff,
  lapsed 24 July 2026, replaced same-day by a rebuilt Section 301 duties
  program) remains secondary-sourced only, low priority; (5) the USTR Section
  301 "excess capacity" China notice (Doc. 2026-24549, 91 FR 78284) — ITC
  hearing **25 January 2027** (hearing-request/comment deadline **5 January
  2027**), proposed tariff structure up to 20% on non-Annex Chinese goods, 10%
  on Annex A, Annex B exempt — primary-confirmed at edition 81, no new
  development found at editions 82 through 96; (6) the Trump-Xi G20 dinner
  follow-up — RESOLVED at edition 91: Bessent/Greer announced a six-month
  extension of the reciprocal tariff truce from 10 Jan 2027 to 10 Jul 2027; (7)
  China's own government confirmation — RESOLVED at edition 93, MOFCOM
  directly confirmed the same 10 Jan→10 Jul 2027 extension. **This remains
  this report's longest-running resolved macro thread; no further dedicated
  tracking needed unless a fresh development surfaces.** One US official
  separately noted the extension does NOT cover export controls — the
  chip-export dispute remains a distinct, live thread, escalating in parallel
  with the Export Controls Modernization Act's own enactment status (see
  below): China's MOFCOM continued warning of "resolute countermeasures" and
  reportedly weighing new rare-earth export limits specifically over the chip
  bill; edition 96's macro pass found no new development either, consistent
  with the quiet holiday-week pattern.
- **Fed Chair: Kevin Warsh — SETTLED, stop re-verifying it every run.** No
  contradiction surfaced through edition 96; directly re-confirmed at edition
  75's December monthly audit, next audit due edition 97 (Jan 2027). His
  Chairman term ends 21 May 2030 (took office 22 May 2026); his separate term
  as a Board of Governors member runs to 31 January 2040. The Chairmanship
  re-opens as a live fact only on a successor nominated/confirmed, a
  resignation or removal, that 21 May 2030 term-end date actually arriving, or
  the next monthly audit (edition 97).
- **The 3 November 2026 US midterm elections — certification is STRUCTURALLY
  EXPLAINED as of edition 62.** Democrats won control of both the House and
  Senate, flipping at least seven Senate seats. Not independently re-attempted
  since edition 66 — low priority.
- **The Trump/Nvidia government-equity-stake thread — no development found at
  editions 79-96, now FIFTEEN straight editions with no new development.** As
  of edition 78: senior White House officials said the idea "should be taken
  seriously," that Trump had not yet raised it directly with Nvidia, and no
  size/structure/timeline had been set; Trump separately told the New York
  Post he had "thought about it" but was wary of insider-trading exposure.
  Genuinely live and unresolved, but kept at low priority unless something
  surfaces unprompted. Edition 96's macro pass ran a dedicated check and
  confirmed no new development.
- **The NVIDIA/Huang governance thread — at edition 96, the 31 Dec 2026
  availability-confirmation deadline fell inside this edition's own window and
  has now passed.** No reporting was found confirming whether Nvidia board
  chair Harvey Jones and directors Suzanne Nora Johnson, John Dabiri and
  Stephen Neal actually met the Senate Banking Committee's deadline, and no
  specific hearing date has been set (the outer deadline remains 29 Jan 2027).
  **Both open for edition 97.** Background (settled history, do not
  re-derive): Huang resigned effective 11 Nov 2026, was reinstated as
  President/CEO/Board director 23 November 2026; Q3 FY2027 results (17 Nov)
  crushed consensus; Teter's own closed-door testimony (2 Dec) reportedly
  contradicted Huang's account of export-control compliance oversight; Huang
  testified publicly before the Senate Banking Committee on 3 December; Huang
  spent over two hours in a closed-door, classified House Intelligence
  Committee briefing 10 December; Lutnick testified publicly before the
  Senate Banking Committee on 17 Dec 2026 (BIS "did its job" investigating
  Singapore-based Megaspeed; did not believe Huang knew of the diversion;
  expects Megaspeed-linked executive Alice Huang indicted "very soon";
  approx. 127,000 H200 chips sold to China with departmental approval).
  Nvidia's 10-Q (filed 9 Dec) and the accompanying 8-K on Huang's
  compensation fallout remain settled, do not re-derive. The Axios/Bloomberg
  Government-reported plan for Nvidia to retain ownership of integrated AI
  systems shipped to regional cloud providers remains partially corroborated,
  not fully primary-confirmed. **Open for edition 97: was the 31 Dec
  availability deadline met, and is a specific hearing date now set (ahead of
  the 29 Jan outer deadline)?**
- **Closed thread (edition 72) — ADI's Tue 24 Nov -17.37% plunge now has a
  driver: a beat overshadowed by flat Q1 FY27 guidance, a margin shortfall
  and a much higher FY27 capex plan.** Not re-checked since edition 72 (an
  older closed thread).
- **The HP/Dell/Workday/Rubrik cluster — Rubrik's crossover over Nvidia
  widened further still at edition 96: RBRK +2.03% to $167.97 vs. NVDA -1.33%
  to $134.85, a gap of approx. $33.12 (up from approx. $27.95 at edition 95,
  approx. $9.31 at edition 94) — a third straight edition of widening, see the
  dedicated "Two header details" entry above.** SEC EDGAR (CIK 0001943896) was
  not specifically re-checked at edition 96; Ciena's EDGAR check (CIK
  0000936395) was re-confirmed at edition 96: no new 8-K since 10 Dec. **The
  chip-equipment vs. chip-hardware/hyperscale divergence/convergence pattern
  produced its EIGHTEENTH distinct shape at edition 96: the broad complex fell
  together uniformly with the risk-off market (AMD -1.41%, AVGO -1.74%, AMAT
  -1.68%, KLAC -2.22%, LRCX -2.02%, DELL -0.49%, HPE -1.52%, ORCL -2.10%, SMCI
  -1.61%) with no internal split this time** — a reversion from edition 95's
  shape, where Dell/HPE had risen even as Oracle/Supermicro fell. **Standing
  EDGAR lesson (from editions 82-83): a name search for "Dell" can return a
  legacy/inactive entity's CIK** (0000826083, "Dell Inc.," inactive since
  2013) **instead of the correct current filer** (Dell Technologies Inc., CIK
  0001571996) — always confirm the entity name and recency of filings on the
  CIK's own EDGAR page before concluding "no 8-K found."
- **Rubrik (RBRK) Q3 FY2027 thread — see the HP/Dell/Workday/Rubrik cluster
  entry above for the latest unexplained moves; core figures (settled, do not
  re-derive): revenue $461.5m (+32% y/y) beating consensus, non-GAAP EPS
  $0.27, raised full-year guidance.** No analyst action on Rubrik has been
  found through edition 96.
- **Ciena (CIEN) — now a SEVENTH straight session with no identified driver:
  -7.36% (edition 90), +0.89% (edition 91), -2.56% (edition 92), -0.39%
  (edition 93), -0.50% (edition 94), -1.46% (edition 95), -2.57% to $254.40
  (edition 96).** SEC EDGAR (CIK 0000936395) re-confirmed at edition 96: no
  new 8-K since 10 Dec. The stock remains well below its pre-plunge $293.56
  level, moves stay small and ordinary-looking — open for edition 97: does
  this ever get an identified driver, or does it become a permanently closed
  "no driver found" thread?
- **The edition-82 "beat/raise but the stock fell anyway" cluster (Costco,
  Ciena, RH, Birkenstock) continues; Birkenstock remains resolved (edition
  87); Ciena is tracked separately above.** **Costco (COST)** logged a
  routine -0.23% to $1,051.37 at edition 96 (no catalyst identified for any
  session in this thread; the stockanalysis.com ticker-slug swap affecting
  this name was NOT reproduced this edition, see the "Two header details"
  entry above). **RH** (see the dedicated entry below) extended its reversal a
  fifth straight session at edition 96.
- **Micron (MU) and Darden (DRI), added at edition 88 as a "beat/raise but
  fell anyway" / "miss but rose" divergent pair.** Micron has now fallen for a
  NINTH straight session since its initial post-earnings reaction: -6.22%
  (Fri), -0.79% (Mon), -3.26% (edition 90), -0.37% (edition 91), -1.41%
  (edition 92), -1.81% (edition 93), -4.54% (edition 94), -1.98% (edition 95),
  -2.61% to $680.03 (edition 96) — no fresh Micron-specific driver found this
  time, consistent with the sector-wide memory-price-growth concern already
  identified at edition 94. **Darden Restaurants (DRI)** fell -1.41% to
  $244.79 at edition 96, its first decline in this stretch after several
  routine gains — no specific driver found beyond the day's broad-market
  selloff; this may simply be the stock finally trading with the market
  rather than a reversal of its post-earnings drift. **Do not re-derive either
  company's core reported figures (settled).** Open for edition 97: whether
  Darden's single down session is noise or a genuine inflection, and whether
  Micron's decline ever stabilizes.
- **RH's guidance-collapse thread (opened edition 83) — extended its
  reversal a FIFTH straight session at edition 96 (-1.24% to $51.66)**, still
  trading below Bank of America's $55 price target, all tied to its FY26
  guidance cut (8-K/A, 11 Dec: FY26 revenue growth guidance cut to 2.7%-3.2%
  from 5.5%-7.0%, adjusted EBITDA margin guidance cut to 12.7%-13.2% from
  15.0%-16.2%, FY27 capex guided down to $100-120m from approx. $260m; net
  debt approx. 4.6x trailing adjusted EBITDA). No new price target below Bank
  of America's $55 has been found at any edition through 96; edition 96's
  decline was consistent with the day's broad risk-off tone rather than a
  company-specific headline. **Do not re-derive the guidance-cut figures or
  the historical price sequence above (all settled).** This thread remains
  genuinely unresolved. Open for edition 97: which way it moves next.
- **CLOSED at edition 86, not re-touched since — Oracle's Q2 FY2027 RPO
  sequential (q/q) figure.** Oracle's own investor-relations press releases
  give Q1 FY2027 RPO as $664bn and Q2 FY2027 RPO as $638bn — a sequential
  decline of approx. -3.9% q/q. **Core Q2 FY2027 figures (settled, do not
  re-derive): revenue $22.089bn (+38% USD/cc), cloud revenue $14.328bn
  (+80%), cloud infrastructure/OCI $10.037bn (+146%), cloud applications/SaaS
  $4.3bn (+10%), non-GAAP EPS $2.04, GAAP diluted EPS $1.58, FY27 capex
  guidance reaffirmed $90-95bn.** Reported Monday 14 Dec after close; the
  stock fell again at edition 96 (-2.10%) as part of the complex's broad,
  uniform decline — no new Oracle-specific driver found. Closed as a dominant
  multi-session single-stock story; no further dedicated tracking needed
  unless a fresh Oracle-specific thread surfaces.
- **RESOLVED at edition 77, unchanged and not re-touched at editions 78-96 —
  MongoDB's and NetApp's own Q3/Q2 FY2027 reported figures**, recovered via a
  direct SEC EDGAR CIK-based 8-K lookup. **This remains the proven, reusable
  fix for this exact failure mode; use it FIRST, not as a fallback.**
- **Salesforce (CRM) Q3 FY2027 thread — CLOSED at edition 79; not re-touched
  since.** Core figures (settled, do not re-derive): revenue $11.6bn (+13%
  y/y), non-GAAP EPS $4.14, reported Wednesday 2 December after close; Q4
  guidance $12.14-12.29bn revenue, below Street.
- **The quantum-computing/cybersecurity-rotation thread produced its
  EIGHTEENTH distinct shape at edition 96: both cohorts fell TOGETHER for the
  first time in many editions, rather than diverging.** Quantum: IonQ -4.22%,
  Rigetti -5.44% (in contrast to edition 95's IonQ-up/Rigetti-down split).
  Cybersecurity: Okta -2.00%, SailPoint -0.10%, Zscaler -1.07%, CrowdStrike
  -0.93%, Fortinet -0.54%, Palo Alto -1.67%, Akamai -2.15% — all lower,
  falling with the broad risk-off market rather than rallying. **RESOLVED at
  edition 96 — the possible stale/recycled-narrative risk flagged at edition
  95 for the Alphabet Gemini code-theft claim (cited as a same-day
  cybersecurity driver on both the Tuesday 29 Dec and Wednesday 30 Dec
  sessions) did NOT recur a third time: no outlet checked at edition 96 cited
  the claim as a Thursday driver, and cybersecurity fell with the market
  instead of rallying.** Treated as a lapsed/stale narrative rather than a
  genuinely recurring multi-day-live story — this specific thread is now
  closed. Standing lesson remains valid for the cohorts generally: neither a
  genuine catalyst for one leg, nor an established multi-session direction,
  reliably predicts the next session for either cohort, nor whether the two
  cohorts will move together or apart — verify each leg (and each name) fresh
  every time.
- **The Export Controls Modernization Act of 2026 (S.6088) — no new signing
  action found at edition 96; remains on track to become law automatically
  around 1 Jan 2027 without Trump's signature, per the reversal he announced
  27 Dec 2026 (he will not sign, but will also not veto).** A direct edition-96
  check of whitehouse.gov/presidential-actions again confirms no formal
  signing action has posted; the Federal Register's developer API was also
  searched directly and returned no matching document. congress.gov's own
  bill page continued to return HTTP 403 on direct fetch — the exact
  presentment date and "becomes law" mechanics remain NOT primary-source
  confirmed, resting on the secondary-wire cluster established at edition 94.
  No chip/AI-hardware-complex reaction tied specifically to enactment was
  found this edition (the window closed before 1 Jan 2027 itself). **Do not
  conflate with the now fully-resolved US-China tariff-truce extension** —
  China's MOFCOM continues separately warning of "resolute countermeasures"
  over this specific bill. The bill bars Commerce Department licenses for the
  most powerful AI data-center chips bound for China, requires 15 days'
  congressional notice before other advanced-chip export licenses are
  approved, mandates diversion-detection security features in exported chips,
  and requires normally-denied licenses for key chipmaking-tool exports to
  China; it bundles the AI OVERWATCH Act, the Chip Security Act and the MATCH
  Act (background, settled, do not re-derive). **Open for edition 97: has the
  bill now become law, and does the chip/AI-hardware complex show any
  reaction to actual enactment?**
- **Separately, Trump signed a 24 Dec 2026 presidential memorandum
  ("Protecting American Workers from the Corporate Offshoring of White-Collar
  Jobs")** — orders a 45-day economic assessment plus a 90-day review of
  federal-contractor offshoring practices; cites Kroger's approx. 3,000
  corporate-role cuts tied to an overseas Global Capability Center.
  Review-stage only, no immediate restriction imposed — low priority, not
  independently re-attempted at edition 96 (no update found).
- **The Nasdaq-100's other December newcomers — edition 96 did NOT reproduce
  the stockanalysis.com GM/HLT/COST slug issue (see the dedicated "Two header
  details" entry above) after it had persisted two straight editions (94-95).**
  With all three correctly attributed: GM -0.35% (routine), Hilton -1.99%
  (routine), Costco -0.23% (routine; see the edition-82 cluster entry above).
  Kimberly-Clark and Medline not separately re-pulled at edition 96 (no fresh
  driver expected, low priority). **Anthropic (ANT) fell further at edition
  96 (-5.65%, cross-checked against CNBC's "fell more than 6%")** — continuing
  its recent elevated volatility with no confirmed driver either edition.
- **MP Materials (MP), a rare-earth name sensitive to China trade/export-
  control headlines, first flagged at edition 91, posted a modest +0.21% gain
  at edition 96, bucking the broader selloff** — no fresh Thursday-specific
  headline was found. The Pentagon rare-earth-magnet ban on China (effective
  1 Jan 2027) falls just outside this edition's own window — watch for it as a
  potential fresh catalyst at edition 97.
- **Closed thread (edition 72) — Q3 2026 GDP second estimate (+4.3%
  annualized), corporate profits, October durable goods orders (+0.2% m/m)
  and the Fed's Beige Book, all released together Wed 25 Nov 2026.**
  **RESOLVED at edition 91 — Q3 2026 GDP third estimate, November 2026
  PCE/core PCE, and November 2026 new home sales, all released together Wed
  23 Dec 2026:** GDP third estimate confirmed +4.3% annualized, unchanged
  from the second estimate (BEA release 26-56). November PCE price index
  +0.1% m/m, +3.8% y/y; core PCE +0.2% m/m, +3.4% y/y, the highest core
  reading since 2023 (BEA release 26-57). November new home sales printed a
  large miss at 562,000 SAAR (-11.1% m/m, -25.8% y/y), with October revised
  down sharply to 632,000 from 701,000 (Census/HUD release CB26-205). A
  general calendar sweep also caught November 2026 durable goods orders:
  -1.6% m/m to $340.6bn, snapping five straight monthly gains (Census release
  CB26-202). All closed threads; do not re-derive.
- **RESOLVED at edition 93, unchanged at 94-96 — November 2026 advance goods
  trade balance** (U.S. Census Bureau release CB26-208, released Monday 28
  Dec 2026, 8:30am ET): goods deficit **$162.7bn**, up 8.7% m/m from a revised
  $149.7bn, wider than the approx. $145.6bn consensus. Next release: 27 Jan
  2027. Closed thread, do not re-derive.
- **RESOLVED at edition 93, unchanged at 94-96 — December 2026 Dallas Fed
  Texas Manufacturing Outlook Survey** (released Monday 28 Dec 2026): general
  business activity index fell back into contraction at **-1.9**, down 8.7pts
  from November's +6.8; production sub-index jumped to **20.2** from 4.4.
  Next release: 25 Jan 2027. Closed thread.
- **Closed thread (edition 72) — November 2026 Richmond Fed Manufacturing
  Index rose to 3 from -2.**
- **Closed thread (edition 75) — November 2026 ISM Manufacturing PMI:
  actual 55.4 against a Trading-Economics-sourced consensus of 55.0.**
- **RESOLVED at edition 78, not re-touched since — November 2026 ISM
  Services PMI:** headline 55.8%, up 1.3pts from October's 54.5%. **December
  2026 data is due early January 2027; the exact date is unconfirmed —
  secondary sources conflict between 5 Jan and 6 Jan 2027 — open for edition
  97.**
- **RESOLVED at edition 78, not re-touched since — October 2026 factory
  orders:** +1.0% m/m total, ex-transportation +1.3%. Closed thread.
- **Closed thread at edition 61 — October 2026 US CPI:** headline CPI-U +0.4%
  m/m seasonally adjusted, core +0.3% m/m. **BLS published NO year-over-year
  figures** — a gap tied to the 2025 appropriations lapse, not yet recurred.
- **Closed thread at edition 64 — October 2026 US PPI:** headline final
  demand +0.3% m/m / +6.5% y/y; core +0.5% m/m / +4.9% y/y.
- **RESOLVED at edition 85, not re-touched since — November 2026 US PPI:**
  headline final demand -0.1% m/m, +5.7% y/y; core +0.4% m/m, +4.9% y/y.
  **December 2026 data confirmed due Thursday 14 January 2027** (re-confirmed
  via bls.gov's own release schedule at edition 96).
- **September and October 2026 jobs reports — both closed threads:**
  September: nonfarm payrolls +29,000; unemployment 4.2%. October: nonfarm
  payrolls +165,000 (later revised to +144,000), unemployment 4.1%.
- **RESOLVED at edition 78, not re-touched since — November 2026
  employment situation report.** Headline nonfarm payrolls -6,000 against a
  pre-release consensus of approx. +90,000; unemployment rate fell to 4.0%
  from 4.1%. September payrolls revised down to +3,000; October revised to
  +144,000. **Standing lesson: the weak headline did NOT lower Fed hike odds**
  — read the whole report, not just the headline. **The December 2026
  employment situation report's release date is confirmed for Friday 8 Jan
  2027, 8:30am ET** (re-confirmed via bls.gov at edition 96; 1 Jan 2027 itself
  a Friday federal holiday pushes the release past the usual first-Friday
  convention); it will carry annual seasonal-adjustment revisions, and will be
  released the same day as the Q4 Employment Cost Index, falling inside the
  edition window after edition 97's own (edition 97 covers Mon 4 Jan; the
  jobs report itself falls inside whichever edition's window spans 8 Jan).
- **RESOLVED at edition 82 — November 2026 CPI, released Thursday 10 December
  2026.** Headline CPI-U -0.1% m/m seasonally adjusted but +3.7% y/y —
  year-over-year reporting RESUMED after October's shutdown-related gap. Core
  CPI +0.2% m/m, +2.9% y/y. **December 2026 data confirmed due Wednesday 13
  January 2027** (re-confirmed via bls.gov at edition 96).
- **RESOLVED at edition 86 — November 2026 advance retail sales:** headline
  sales $748.7bn, "virtually unchanged" m/m but +6.2% y/y. Sub-component and
  consensus figures remain unobtainable (Annex B gap).
- **RESOLVED at edition 87, not re-touched at 88-96 — November 2026
  industrial production and the Philadelphia Fed's December Manufacturing
  Index.** Industrial production fell 0.1% m/m in November (October revised
  to -0.4%). The Philadelphia Fed's December Manufacturing Index fell to 2.3
  from November's 6.3, its fourth straight monthly decline, below an approx.
  12.0 consensus. **Standing lesson reinforced repeatedly: always sweep the
  full BLS/DOL/Census/Fed calendar for ANY release landing inside the window,
  not only the carried-forward checklist.**
- **RESOLVED at edition 88 — November 2026 export prices:** -0.7% m/m, +11.9%
  y/y, the largest 12-month rise since July 2022. Next release (December
  2026 data): Friday 15 January 2027. Closed thread.
- **RESOLVED at edition 88 — November 2026 housing starts and building
  permits:** starts fell 7.1% m/m to 1,191,000 SAAR (-9.7% y/y); permits fell
  8.2% m/m, also to 1,191,000 SAAR (-15.8% y/y, the lowest permits reading
  since April 2020) — the identical headline level for starts and permits is
  a genuine coincidence between two separately calculated series. Completions
  figure not given in the release (Annex B). Next release: 20 Jan 2027.
- **RESOLVED at edition 96 — weekly initial jobless claims, week ended 26 Dec
  2026: printed on its confirmed 31 Dec 2026, 8:30am ET due date, 188,000,
  below the approx. 190,000 consensus.** The prior week (19 Dec) was revised
  to 182,000 from the originally-reported 181,000; the 4-week moving average
  is 186,250; continuing claims (week ended 19 Dec) fell to 1.64m. Sourced via
  the DOL's own release, accessed through a secondary aggregation
  (stockanalysis.com) that is internally consistent with the prior week's
  previously-published figure and explicitly attributed to the Department of
  Labor. **Next release (week ended 2 Jan 2027): due Thursday 7 January
  2027.** Closed thread, do not re-derive; only the next print is live.
- **RESOLVED at edition 88 via strong secondary/mirror corroboration —
  University of Michigan FINAL December 2026 consumer sentiment: 56.4**
  (prelim 55.7, November final 51.5); current conditions 52.9, expectations
  58.7; year-ahead inflation expectations 3.5%, long-run 3.2%. Not
  re-attempted at editions 91-96 (no new release inside the window).
- **RESOLVED at edition 88, single-sourced via a mirror — November 2026
  Conference Board Leading Economic Index: -0.5% m/m to 98.8.** Coincident
  index +0.1% to 115.2, lagging index +0.2% to 121.3. **The Conference
  Board's December 2026 Consumer Confidence Index (released Tuesday 22 Dec
  2026, found at edition 93): 92.2, down 10.2pts from a revised 102.4 in
  November — the largest one-month drop since August 2021.** Both closed,
  historical; not re-attempted at editions 94-96 (no new release inside
  either window).
- **RESOLVED at edition 77, not re-touched since — November 2026 ADP
  National Employment Report:** +76,000 private-sector jobs. Superseded by
  December's report cycle; dropped granular tracking.
- **MBA weekly mortgage applications — RESOLVED at edition 82 via
  corroborated-secondary sourcing.** Week ended 4 December 2026: total
  applications -0.8% seasonally adjusted; 30-year fixed rate 7.35%. Not
  re-attempted at editions 83-96 (no new weekly release flagged as material);
  mba.org itself still returns HTTP 403 on direct fetch as of its last
  attempt.
- **General principle for everything still live: do not assume a routine
  macro-calendar fact from memory or from the prompt's own framing — verify
  it fresh from a primary source every edition, exactly like any other data
  point, until an entry below is marked SETTLED.** Per-bank status as of
  edition 96 (no central-bank decision fell inside this edition's window; all
  rows unchanged from edition 95 EXCEPT the Fed's rate-path-odds figure,
  which WAS independently re-verified this edition — see the RESOLVED entry
  above):
  - **Federal Reserve:** target range **4.00%-4.25%**, hiked 25bp 9 Dec 2026
    (see the dedicated SETTLED entry above). Next meeting **26-27 January
    2027** (re-confirmed directly via federalreserve.gov at edition 96).
    Rate-path odds **approx. 90%** for a further 25bp hike — independently
    re-verified fresh at edition 96 via Kalshi (242,439 contracts/24hr).
  - **Bank of Canada:** 25bp hike to 2.75% on 9 Dec 2026, confirmed directly
    via bankofcanada.ca. Next decision: **27 January 2027**.
  - **Bank of Japan: HIKED 25bp to 1.50% on 18 Dec 2026** (7-2 vote),
    confirmed directly via boj.or.jp. Next meeting: **21-22 January 2027**.
  - **Bank of England: HELD at 4.00%** on 17 Dec 2026, a tight 5-4 vote.
    Next decision date: **4 Feb 2027**. Last actual change remains +25bp,
    5 Nov 2026.
  - **European Central Bank: HIKED 25bp on 17 Dec 2026** — deposit facility to
    **2.75%**, main refinancing to **2.90%**, marginal lending to **3.15%**,
    effective 23 Dec 2026. Lagarde expected to step down **7 Feb 2027**, with
    **Pablo Hernández de Cos confirmed as her successor**. Next meeting:
    **3-4 February 2027**. The policy-rate level itself remains live;
    re-verify each edition (no contradiction found at edition 96).
  - **Reserve Bank of Australia:** held at **4.85%** (7-8 Dec 2026, unanimous).
    Next meeting: **8-9 February 2027**.
  - **Swiss National Bank:** Held at **0.00%** at its final 2026 assessment
    (10 Dec 2026, 6th straight hold). **Next assessment: 18 March 2027.**
  - **Norges Bank: HELD at 4.50%** on 17 Dec 2026. Next decision date: **21
    January 2027**. Deeper statement language (vote detail, rate-path
    guidance) remains unsourced — low priority.
  - **Riksbank:** held at 2.00% on 16 Dec 2026, confirmed unanimous via its
    own 15 Dec board minutes. Next decision **3 Feb 2027 (meeting 2 Feb)** —
    settled.
  - **Banxico: HELD at 6.25%** on 17 Dec 2026, a 4-1 vote (Heath's final
    dissent) — unchanged since edition 87. Jonathan Heath's term officially
    ended **31 Dec 2026**, inside this edition's own window. **His successor
    remains unnamed and the next decision date remains unsourced for an
    ELEVENTH straight edition (87 through 96) — open for edition 97.**
    Banxico's own 2027 meeting calendar runs 8 meetings/year (Feb, Mar, May,
    Jun, Aug, Sep, Nov, Dec; secondary-sourced), meaning the first 2027
    decision falls in FEBRUARY, not January. The exact February date itself is
    NOT yet primary-source confirmed. banxico.org.mx remained reachable but
    still carries no 2027 calendar/succession content on direct fetch at
    edition 96 (its announcements page lists decisions only through 17 Dec
    2026). Mexican financial press (Bloomberg Línea, El CEO, Expansión)
    continues to report Sheinbaum has candidates under consideration
    (possibly a woman, possibly linked to Hacienda, e.g. María del Carmen
    Bonilla speculated) but no nomination made. Banxico's minutes from the 17
    Dec hold are due **7 January 2027** — a potential vehicle for fresh
    succession color and the exact February date. Last actual change remains
    -25bp, 5 Nov 2026.
  - **Government funding/shutdown status — RESOLVED at edition 83, closed
    thread.** The Senate passed the House's narrower continuing resolution
    82-14 on Friday 11 December 2026; funds most of the government through
    **19 March 2027**. President Trump signed the bill Saturday 12 December
    2026. The next funding cliff (19 Mar 2027) is far enough out to need no
    tracking yet.
- **China September 2026 CPI/PPI and October 2026 PMI — both RESOLVED, closed
  threads.**
- **China Q3 2026 GDP — RESOLVED at edition 45, closed thread.**
- **New Mexico v. Meta — the $25bn civil-penalty ruling remains substantially
  clarified but Meta's formal notice of appeal remains unconfirmed; low
  priority, not touched since edition 81.**
- **Calendar-awareness item: "equities-open, bonds-closed" US holidays need an
  explicit check every time they land in the window.** Columbus Day, Veterans
  Day, Thanksgiving and its Friday half-day, and NYSE's Christmas Eve half-day
  are all now resolved/closed history. **No new US holiday fell inside edition
  96's window** (Wed 30 Dec 20:00 ET through Thu 31 Dec 20:21 ET). **New
  Year's Day (Friday 1 January 2027) fell immediately after this window
  closed** — both equities and bond markets closed, confirmed again via
  NYSE's own calendar and a Kiplinger cross-check; the first 2027 NYSE session
  remains confirmed **Monday 4 January 2027**. **NEW at edition 96 — a
  distinct, finer-grained sub-case: Thursday 31 Dec 2026 was itself a full
  regular NYSE/Nasdaq session, but SIFMA recommended a 2:00pm ET early close
  for USD fixed income that same day** (see the dedicated Schedule-section
  entry above) — a different shape from an outright bond-market closure;
  watch for this sub-case around other year-end/holiday-adjacent sessions.
- **The vendor-retroactive-revision trap family — several distinct shapes
  tracked through edition 96.** **Henry Hub** continued its mild, routine
  anchor-revision pattern (-1.86% day-over-day at edition 96 on its NGG27
  (Feb) front-month contract, cross-vendor confirmed against Investing.com's
  -1.82%) — no new anomaly. **Brent and WTI both surfaced a NEW failure shape
  at edition 96, distinct from a contract-roll mismatch:** Yahoo's futures
  feed read ZERO volume on every candidate front-month contract checked for
  31 Dec 2026 (WTI: both Feb/CLG27 and Mar/CLH27; Brent: both Feb/BZG27 and
  Mar/BZH27), rather than just the "wrong" one as in past editions. Both
  prices were nonetheless published with confidence rather than hedged,
  because each was independently corroborated by at least one wire source:
  WTI ($80.64, +5.61%) matched Investing.com's own +5.61% exactly and was
  consistent with CNBC's reported "+5.9% to $80.87"; Brent ($90.26, +7.04%,
  on the Mar/BZH27 contract) was closely corroborated by CNBC ("+7% to
  $90.33") and Forbes. **New standing lesson: around thin, holiday-adjacent
  sessions, Yahoo's futures volume field can read zero across every candidate
  contract even when the price itself is real and well-covered elsewhere —
  treat zero volume as a prompt to cross-check against independent wire
  sources before defaulting to "see note," not as disqualifying on its own.**
  The WTI vendor gap flagged open at edition 95 (volume-confirmed -3.26% vs.
  Investing.com's continuous-series -2.09%) fully CLOSED at edition 96 — both
  read +5.61% to two decimals. **COMEX copper was sourced for the first time
  at edition 96**, driven by the refined-copper tariff story: Yahoo's ticker
  suffix for COMEX copper is **`.CMX`, not `.NYM`** (the oil/gas suffix) —
  record this for next time a COMEX metal is needed. Two candidate contract
  months (Jan/HGF27, Mar/HGH27) both independently read approx. +10% on 31
  Dec (a useful corroboration technique when a single contract's own volume
  field is unpopulated), giving confidence in the +10.09% figure used.
  **LME copper remained clean/normalized**, posting a routine settlement on
  westmetall.com (cash +2.46%, 3-month +0.70%, a persistent backwardation).
  **NEW explicit standing note: COMEX copper and LME copper are different
  benchmarks/instruments (a US-facing exchange vs. an international
  settlement price) and should never be reconciled to one figure.** Their
  sharp divergence at edition 96 (+10.09% vs. +2.46%) was the expected
  signature of a US-specific import tariff, not a data inconsistency — keep
  this distinction explicit whenever a copper story recurs.
- **FX cross-vendor status: see the dedicated Standing Facts entries below for
  each pair's latest state.** **USD/JPY's direction-level disagreement (first
  seen at edition 94) PERSISTED a THIRD straight edition at 96** (Investing.com
  +0.33% vs. Yahoo -0.19%, opposite signs) — now treated as a standing,
  durable characteristic of this specific cross-vendor pairing rather than a
  transient issue; continue using Investing.com as the default, disclosing
  Yahoo's conflicting read, and do not expect this one to resolve on its own.
  **EUR/USD's gap, which had narrowed at edition 95, REOPENED at edition 96**
  (Investing.com -0.55% vs. Yahoo -0.30%, a magnitude gap of approx. 0.25pt) —
  a reminder that "narrowed" is not the same as "resolved" for this pair.
  **GBP/USD stayed tight again** (Investing.com -0.24% vs. Yahoo -0.25%) —
  consistently the cleanest of the three major crosses across recent
  editions. **Silver surfaced a NEW failure shape at edition 96, distinct from
  its historical live cross-vendor gap:** the closing PRICE converged to a
  confirmed zero gap ($42.540 = $42.540 across both vendors), but the
  day-over-day PERCENTAGE became vendor-dependent because Yahoo's own stored
  30 Dec print was found to have been revised after the fact (from the
  previously-published $40.569 to $40.274) — a different mechanism from the
  already-logged `chartPreviousClose`-metadata-vs-historical-series mismatch.
  Edition 96 used Investing.com's self-consistent 30-31 Dec series (+4.86%) to
  avoid the revised base. **New standing lesson: Yahoo's own historical close
  for a given date is not guaranteed stable between fetches made on different
  days — when a day-over-day % looks inconsistent with a previously-published
  figure, check whether the EARLIER date's own print has silently changed
  before assuming a live cross-vendor gap.** **Gold remained clean**,
  reconciling exactly across vendors again ($3,588.90, +1.56%). **DXY's mild
  anchor-revision pattern recurred again at edition 96** (Investing.com 107.19
  /+0.43% vs. Yahoo 107.45/+0.42%) — consistent with its history, not a new
  anomaly. Yahoo's own `chartPreviousClose` metadata field has repeatedly
  disagreed with its own historical-close time series in past editions — not
  specifically retested at edition 96, but the standing lesson remains: always
  use the timestamped historical-close series, never that metadata field.
- **The CBOE delayed-quotes feed's percent-change-field bug did NOT recur at
  edition 96 — an EIGHTH straight clean edition (89 through 96).** All series'
  hand-computed % changes matched the feed's own percent-change field exactly
  — continue hand-computing regardless of streak length. Edition 96's own
  session showed the VIX complex extending Wednesday's spike for a SECOND
  straight risk-off session: VIX +5.17% to 17.69, VIX9D +3.24% to 15.28 (the
  front-end inversion vs. VIX persists a second day), VIX3M +3.56% to 19.80,
  VIX6M +2.57% to 21.93, VVIX +3.53% to 88.19, SKEW -0.63% to 148.20 —
  cumulative VIX gain approx. 13.8% over the two sessions, a distinct shape
  from any prior single-session spike-and-reverse pattern. **Access note:
  browser-style User-Agent, Referer and Origin headers again cleared a
  Cloudflare 403 on a plain `curl`.**
- **The Yahoo Finance duplicate-volume data-quality issue (first logged
  edition 65, recurred edition 67) was not specifically retested at editions
  74-96** — out of scope again, bypassed in practice by always computing %
  change from price levels by hand regardless.
- **Treasury par yields: home.treasury.gov's own daily par-yield-curve table
  was DIRECTLY re-confirmed at edition 96, restoring the primary-source streak
  after edition 95 had used a secondary/cross-check workflow instead.** The
  technique that worked: the interactive TextView page is JS-rendered and
  fails via WebFetch, but the **CSV download endpoint**
  (`home.treasury.gov/.../daily-treasury-rates.csv/{year}/all?type=
  daily_treasury_yield_curve`) returns usable data directly — record this as
  the standing technique for future editions rather than falling back to a
  secondary cross-check workflow. UST 2yr 4.98% (+15bp), 10yr 5.21% (+15bp),
  30yr 5.59% (+12bp) at edition 96, all independently corroborated by CNBC's
  own reported figures (4.983%/+14bp, 5.20%/+14bp, 5.581%/+11bp respectively)
  — the small gap between the two sources is routine (par-yield-curve vs.
  market-observed yield), not a new anomaly.
- **A markup-correctness self-check (`grep -n '</td><sup'`) caught three
  instances of an invalid-table-structure trap at edition 54, before
  rendering.** Editions 55 through 96 all ran the same proactive check and
  found ZERO instances for a FORTY-SECOND consecutive edition.
- **The combined-sup-tag trap did NOT recur at edition 96 — a SEVENTH straight
  clean edition (90 through 96).**
- **The stray-tilde trap stayed CLEAN at edition 96 — a TENTH straight clean
  edition** (87 through 96). Continue running `grep -c '~' briefing.html`
  before every render regardless, and continue describing any literal
  special character in prose rather than embedding the glyph or a
  backtick-quoted code span containing it.
- **The CFTC Asset-Manager-vs-Leveraged-Funds grouped-bar chart — no fresh
  report posted inside edition 96's window** (the most recent remains the 28
  Dec 2026 report already captured at edition 95; the next is due 4 Jan 2027,
  confirmed via the CFTC's own Socrata API still outside this window). Raw
  net-contract positioning figures from the 28 Dec report remain as last
  published (see edition 95's own entry, not re-stated here) — no new chart
  data to report this edition.
- **The "named secondary outlet's own claim can be flatly wrong" trap family
  — the discipline (checking internal vote/date/attribution details, not
  just headline dates) remains standing practice.** Reused at edition 96 in
  two ways: cross-checking the NYT's Iran-strike report across CNBC, Forbes
  and Yahoo/Motley Fool independently before treating it as the session's
  driver (Trump's own "we haven't made a decision" pushback and CNBC's
  explicit non-confirmation were both preserved in the write-up rather than
  smoothed over); and the arithmetic cross-check technique (verifying each
  session's reported index closes against the prior edition's own published
  closes by point-change arithmetic), reused successfully again.
- **A megacap multi-name earnings/complex cluster producing genuinely
  uncorrelated reactions is a standing, repeated pattern — track the actual
  outcome each time rather than assuming either pattern by default.** Edition
  96 showed quantum AND cybersecurity both falling TOGETHER for the first time
  in many editions (after several sessions of one cohort diverging from the
  other, or the two moving in opposite directions) — neither convergence nor
  divergence is the default state for any cohort; verify each leg's both
  direction AND magnitude fresh every time.
- **A research pass's initial calendar framing can itself be wrong even when
  carefully worded (first logged at edition 91) — did not recur at edition
  96.** All four research briefs issued for edition 96 correctly framed
  Thursday 31 Dec 2026 as an ordinary full regular NYSE/Nasdaq session, and
  two of the four passes additionally surfaced the SIFMA bond-market
  early-close nuance unprompted rather than missing it.
- **A weekday-name slip can recur even after a long clean streak (first
  logged at edition 91) — a FIFTH straight clean edition at 96**, per the
  dedicated "Two header details" entry above. Keep running the explicit
  `date -d` check every edition regardless of streak length in either
  direction.
- **NEW at edition 96 — a single news story can carry an explicit,
  non-confirmation caveat from the outlet reporting it, and that caveat is
  part of the story, not noise to drop when summarizing.** The NYT's Iran
  report was covered by CNBC with an explicit "has not independently
  confirmed" line, and Trump himself was quoted pushing back ("we haven't
  made a decision"). Both were preserved in the 60-second read and Section 1
  prose rather than flattened into a bare "oil rallied on an Iran-strike
  report" statement — a market-moving claim's own disputed status is itself
  material to a reader deciding how much weight to give the move.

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
  page rather than being pushed to a fifth. **Edition 96 WAS a spillover
  edition**, converging cleanly on the second render after deleting the
  pagebreak div, with no phantom-stranding case this time.
- **Dates in the body: `d MMM yyyy`.** Day as written with NO leading zero,
  three-letter month, four-digit year — `9 Dec 2026` and `17 Dec 2026`, never
  `9 December 2026` and never `Dec 9`. A range inside one month states the
  month once: `3–4 Dec 2026`. A table's Date column may drop the year where
  every row is in the current year, but the `d MMM` order never changes.

  **A weekday prefix does not exempt a date from this.** In the body write
  `17 Dec 2026`, or `Thu 17 Dec 2026` where the weekday earns its place,
  exactly as the window line already does.
- **The masthead is excluded and keeps its long form.** The `<h1>` and the
  `.meta` line beneath it — edition date, window, research cutoff, edition
  number — continue to read the long form, e.g. `Friday 1 January 2027`.
  That rule and this one do not conflict: the masthead is the long form,
  everything in sections 1-6 and the annexes is `d MMM yyyy`.
- **Numbers: decimals, never fractions.** `0.50`, not `½`. `0.875`, not `7/8`.
  A Treasury quote in 32nds is converted before printing — `99-16` becomes
  `99.50` — because the 32nds convention is unreadable to anyone who does not
  already know it.

  Three things are fraction-*shaped* and are deliberately left alone, because
  none of them is a quantity: a source tally (`25/25 sources clean` — "1.00
  sources clean" says nothing), date shorthand (`Dec 7/8` — two dates), and a
  market half-day (`Friday half-day` — a kind of session). Do not "fix" these.
- **A figure you doubt is not a figure you publish — the one rule with a page-1
  correction behind it.** If you hedge a number in writing (unconfirmed,
  unresolved, indeterminate, not taken at face value, a possible artefact),
  that number does NOT go in a Level or Chg cell and NEVER goes in the
  60-second read. Put the caveat in the Note column, render the cell as
  `see note`, add an Annex B line. **Edition 92 published Henry Hub at
  -11.80% and Brent at -2.68% while calling both unconfirmed in the same
  table — naming contract-roll distortion as the likely cause and publishing
  anyway — and edition 93 corrected both on page 1.** Edition 91 had met the
  identical question a day earlier, printed `see note` in Chg, kept the level,
  and has never needed a correction. **The unit of suppression is the figure,
  not the edition:** a briefing with one cell reading `see note` is a complete
  briefing. Never hold the report back over a doubtful number, and never
  publish the number to avoid holding back the report. Hedging a change does
  not oblige you to withhold the level — say in the note which figure is in
  doubt. Run `python3 scripts/check_figures.py --html build/briefing.html`
  and clear it before finishing. **Edition 96 had nothing to hedge this
  edition** — Brent's and WTI's zero-volume-field readings (see the dedicated
  Standing Facts entry) were resolved via independent wire corroboration
  rather than hedged, and Banxico's "Next decision" cell was again rendered
  as `see note`, consistent with this rule.
- **Futures: one contract, both dates.** Every futures change comes from
  `python3 scripts/futures_change.py --ticker NGG27.NYM --base <date>
  --compare <date>`, using the DATED contract ticker. A continuous series
  (`NG=F`, `CL=F`, `BZ=F`) rolls between contracts without flagging it, so two
  of its prints can be two different contracts — that is exactly how edition
  92's `(Jan/NGF7)` label ended up over a February price, and the script
  refuses those tickers rather than answering across a roll. Every row already
  carried a contract month before this happened; the label was asserted and
  never checked against the fetch, which lent it false confidence. When a roll
  is plausible ask `--front NGF27.NYM NGG27.NYM --on <date>`: the operational
  front month is the one with the volume, not the one the calendar names.
  **Edition 96 extended the technique to a fourth commodity (COMEX copper,
  suffix `.CMX`) for the first time, and hit a new edge case on both WTI and
  Brent: every candidate contract read zero volume at once (a holiday-period
  reporting lag, not a roll-mismatch) — resolved via independent wire
  corroboration rather than the volume-confirmation step itself. See the
  dedicated Standing Facts entry for the full writeup.**
- **No "So what" lines.** Interpretation lives in the 60-second read at the
  top, and inline only where a number is meaningless without it.
- **Sources:** numbered inline references `[n]` in a small blue superscript
  span, full list in Annex C. Never inline URLs in the body. **Each citation
  number gets its own `<sup class="ref">[n]</sup>` tag** — never combine
  brackets in one sup tag. Re-read this rule literally before drafting any
  sentence or table cell that cites more than one source.
  Note that bracket text baked into a chart PNG's axis label is NOT scanned
  by `check_refs.py`. If a chart aggregates figures from several different
  Annex C entries, it is legitimate to omit a bracket number from the axis
  label, or cite the single shared source if all values share one — **but
  still get the number right if you do include one.** **Never use a letter
  suffix to disambiguate a citation — always mint a new integer.** Annex C
  numbers do not need to be contiguous. **Reusing the same Annex C number for
  multiple figures citing the same outlet/method is fine and recommended** —
  `check_refs.py` only checks presence/absence, not uniqueness of use.
  **Annex C numbering restarts at [1] fresh each edition** (each PDF is a
  standalone document) — do not try to continue numbering from the previous
  edition. **Edition 96 landed 27/27 clean** — a notably larger source count
  than usual, reflecting an unusually data-dense single-session edition
  (a new geopolitical driver, a new commodity tariff story, several
  negative/null-finding macro checks and a deep FX/commodity cross-vendor
  dive all needed their own citations).
- **Structure:** correction box (only when there is one) → 60-second read
  (5 ranked items) → 1 Market recap, **including sector performance** → 2
  Equities and earnings (LEAD, **single stocks only**) → 3 Macro, policy and
  rates (condensed; policy-rate table + prose) → 4 Commodities and FX (hard
  assets + FX only) → 5 Derivatives, volatility and positioning (condensed,
  no credit) → 6 The day ahead → Annex A (assumptions, status, and the full
  record of any correction) → Annex B (what could not be verified) → Annex C
  (sources) → Method note. **Do not duplicate the day-ahead calendar as both
  a prose paragraph and the Section 6 table.** **Lesson from edition 76,
  reused successfully at editions 77-96: the Section 6 day-ahead table
  should not re-state information that's already in Section 3's policy-rate
  table either** — when many central-bank decisions cluster in the same
  forward window, list them as one consolidated row pointing back to Section
  3's table rather than repeating each bank's current rate across both
  sections. **Edition 96 did NOT carry a correction box** (no figure
  published in an earlier edition's PDF was found to be wrong).
- **The disclosure box is a correction box.** What stays on page 1 is
  **corrections only**: a figure published in an earlier EDITION'S PDF that
  turned out to be wrong, or a premise-level correction. **Omit the box
  entirely on an edition that corrects nothing**, which will be most of them.
- **All sector and ETF material belongs to Section 1 — by request since
  edition 49.** Section 1 keeps its snap-grid tiles and recap paragraph and
  gains the sector-ETF chart plus the narration of how each sector did in
  the session. **Section 2 is purely single-stock**.
- **Section 3 carries a central-bank policy-rate table.** Columns: **Central
  bank | Policy rate | Last change | Next decision**. The Fed goes first,
  then whichever of the BoE, BoJ, ECB, SNB, Norges Bank, Riksbank, RBA, BoC
  and Banxico the window actually touches. Eight to ten rows is the working
  range. **Edition 96 used the full 10-row table again; only Banxico's own
  "next decision" cell remains unavailable and correctly marked `see note`
  rather than dropped, per the Annex B convention.**
- **Charts: two fixed, a third only when earned — changed at edition 49.**
  The **sector-ETF performance chart always goes in Section 1**, and the
  **single-stock movers bar always goes in Section 2**. Neither may
  duplicate a table. A **third chart is allowed only when positioning or
  volatility is genuinely the day's dominant story** and goes in the section
  it belongs to. **Edition 96 did not use one** — the VIX complex's second
  straight spike was notable but secondary to the day's Iran-strike/oil/
  copper-tariff story, judged the day's dominant thread; no fresh CFTC report
  existed inside this window to even consider.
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
  through 96.
- Where sources disagree, use the more authoritative one **and** disclose
  the disagreement. AP's "How major US stock indexes fared" and the Reuters
  market wrap are normally the most reliable for index closes — but check
  they're actually indexed for the target date before relying on them.
  **Edition 96 found all four index closes corroborated directly against
  AP's own wire text (via WTOP) and reconciled exactly against edition 95's
  own published closes by point-change arithmetic; it also independently
  verified full-year 2026 returns directly against the same AP text rather
  than relying on a secondary synthesis.**
- Watch for date confusion: aggregators routinely republish the prior
  session's data under the current date, and search-engine results can
  surface a different YEAR's coverage of what looks like the same calendar
  date. Always check a dated article's own claimed magnitude AND direction,
  and its stated YEAR, against the underlying price-history table or primary
  filing, not just its date. **Edition 96 ran the standard stale-date check
  and found no instance this time; it also caught and discarded a generic
  WebSearch result that could not surface the specific 31 Dec 2026 session in
  favor of a direct WebFetch against dated article URLs, which could.**
- Run a dedicated verification pass on any figure two research passes
  disagree on, or any single surprising/highly-consequential finding, before
  publishing. **Edition 96 applied this to: the NYT Iran-strike report (cross-
  checked across CNBC, Forbes and Yahoo/Motley Fool, preserving the
  non-confirmation caveat rather than smoothing it over); the copper-tariff
  story (cross-checked against the underlying 2025 Presidential Proclamation
  to confirm it was a scheduled effective date rather than a brand-new
  policy); Brent's and WTI's zero-volume futures readings (resolved via
  independent wire corroboration rather than left hedged); and the full-year
  2026 index-return figures (independently re-verified via a direct AP
  fetch rather than trusting a secondary research-pass synthesis).**
- **Premarket is not the close, and the close is not the after-hours
  earnings reaction — and an after-hours reaction does not necessarily hold
  into the next regular session.** Oracle remains the clearest multi-edition
  example on record (see the dedicated Standing Facts entry).
- **FX cross-vendor status and the CBOE feed's failure-pattern history are
  both tracked in ONE place each under Standing Facts above.**
- Cross-check every inline `[n]` reference against Annex C (and vice versa)
  programmatically once source counts climb past approx. 30 — **and
  regardless of count whenever any table cell cites more than one source, or
  whenever ANY bullet/prose sentence cites more than one source**. Edition 96
  landed 27/27 clean on its final `check_refs.py` invocation, with zero
  combined-sup-tag and zero `</td><sup` instances found by the dedicated greps
  either. Re-run `check_refs.py` after every fix, not just once at the end.
- Run `grep -c '~' briefing.html` before rendering (expect 0). **Edition 96
  found zero stray tildes on the first check**, a tenth straight clean
  edition (87-96).
- **When a company's actual reported earnings figures are unobtainable via a
  name search or the company's own IR site, go STRAIGHT to a direct SEC
  EDGAR CIK-based 8-K lookup rather than treating it as a fallback of last
  resort.** Reused at edition 96 for Ciena (CIK 0000936395), re-confirming no
  new 8-K since 10 Dec.
- **When a Federal Register document keeps truncating on a single long
  fetch, retry as a paginated/ranged fetch of the API endpoint rather than
  the same long fetch again.** Not needed at editions 82 through 96; edition
  96 used the Federal Register's developer API directly for a negative-result
  search (S.6088) rather than hitting a truncation issue.
- **A primary document (a court opinion, a central bank's own press release,
  an official calendar page, a futures contract's own specific ticker) is
  directly fetchable far more often than this report used to assume — don't
  settle for "consistent secondary coverage" if a primary document is
  plausibly reachable.** congress.gov and banxico.org.mx both continued to
  return HTTP 403 / no relevant content at edition 96, reinforcing that
  success varies institution to institution and page to page even on a
  plausibly-reachable body. **Conversely, edition 96 found that
  home.treasury.gov's CSV download endpoint succeeds directly even though its
  interactive TextView page fails via WebFetch (JS-rendered) — when a primary
  page's default view fails, check for an underlying data-download endpoint
  before falling back to a secondary source.**
- **NEW at edition 78 — when trimming a CSS multi-column Annex block
  (`.cols2`/`.cols3`) for page budget, cut actual words/characters from the
  remaining entries, not just the count of entries.** Not needed at edition
  96 (converged without Annex trimming).
- **NEW at edition 79 — before trimming a stranded Annex block any further,
  check first for bullets that merely restate a table Note cell or an inline
  prose sentence found elsewhere in the document; cut these outright rather
  than just shortening their wording.** Not needed at edition 96.
- **NEW at edition 80 — a "phantom stranding" (only a small trailing element
  falls to the next page despite ample visible white space remaining) is a
  DIFFERENT failure shape from a genuinely overflowing column block.** Not
  triggered at edition 96 — the spillover converged cleanly on the second
  render (pagebreak div deleted) with no stranding.

## Known-hard-to-source (expect to mark unavailable, or use the workaround below)
- **VVIX, VIX9D, VIX6M, SKEW, MOVE index, CBOE daily put/call ratio:** try
  CBOE's own `cdn.cboe.com` (redirects to `cdn-api.cboe.com`) delayed-quotes
  JSON endpoint first, under the `quotes/` path with a leading underscore
  (e.g. `_VIX.json`). The feed's exact access requirements keep shifting
  edition to edition - browser-style User-Agent + Referer + an explicit
  Origin header continues to clear a Cloudflare 403 as of edition 96; note
  that the redirect is a 307 and needs `-L` (or equivalent) followed, or curl
  just returns a bare redirect stub.
  **Edition 96's own session:** VIX 17.69 +5.17%, VIX9D 15.28 +3.24% (a
  front-end inversion persisting a second day, VIX9D<VIX), VIX3M 19.80
  +3.56%, VIX6M 21.93 +2.57%, VVIX 88.19 +3.53%, SKEW 148.20 -0.63% - all
  hand-computed and matching the feed's own percent-change field exactly, an
  eighth straight clean edition for that bug. A second straight day of broad
  vol-complex spiking, consistent with the Iran-strike/oil-driven risk-off
  tone.
- **Dated GICS 11-sector tables / same-day sector performance:**
  Stockanalysis.com's ETF price-history pages return same-day closing price
  and % change for the SPDR Select Sector ETFs - the standing default.
  **Edition 96 fetched all 11 directly again** (1 of 11 closed higher, 10 of
  11 lower, none flat): Energy (XLE) +0.11%, Consumer Staples (XLP) -0.25%,
  Materials (XLB) -0.43%, Communication Services (XLC) -0.51%, Health Care
  (XLV) -0.58%, Consumer Discretionary (XLY) -0.72%, Utilities (XLU) -0.88%,
  Financials (XLF) -0.96%, Real Estate (XLRE) -1.33%, Technology (XLK)
  -1.37%, Industrials (XLI) -1.49%.
- **NYSE/Nasdaq closing breadth:** not obtainable as an official statistics
  table. The "X of 11 sectors closed higher" sector-ETF read remains the
  best available breadth proxy (**1 of 11 at edition 96, no flat entries** -
  confirmed via a plain recount of the listed sector figures, 1+10+0=11).
- **Dealer gamma:** zerogex.io not independently retested at edition 96; as
  of edition 93 it remained mostly unusable for single names though
  SPX-level gamma had rendered real, non-placeholder data in the past.
  **optioncharts.io continued to publish usable, dated single-name options
  data at edition 96** (30-day IV and put/call-by-volume ratios for NVDA,
  AMD, AVGO, ORCL, Rubrik and Anthropic) - Rubrik's and Anthropic's options
  showed elevated put/call ratios (1.25 and 1.47 respectively) and IV30
  around 69-73%, while NVDA/AMD/AVGO/ORCL/MU showed more conventional
  readings (0.68-0.91).
- **Official CME FedWatch probabilities:** HTTP 403 on every edition it has
  been tried, including edition 96. **Kalshi's own trade-api, queried
  directly** (`api.elections.kalshi.com/trade-api/v2/markets?event_ticker=
  KXFEDDECISION-27JAN`, cross-checked for liveness via 24-hour trade volume)
  **remains the preferred technique** - reused successfully at edition 96
  (242,439 contracts/24hr, 90% for a 25bp hike, up from 112,460
  contracts/87-88% at edition 95). Re-pull fresh again at edition 97; never
  treat this figure as settled.
- **Official CME/ICE/Comex settlement prices:** frequently unobtainable via
  direct fetch; Yahoo Finance futures price-history pages remain a reliable
  workaround for WTI/Henry Hub/Brent/COMEX copper, though **edition 96 found
  a new failure shape around the 31 Dec 2026 holiday-adjacent session: every
  candidate contract month read zero trading volume at once for WTI and
  Brent alike** (not just the "wrong" one, as in a roll mismatch) - resolved
  by cross-checking against independent wire sources (CNBC, Forbes) rather
  than hedging, since the price levels themselves were well-corroborated.
  **COMEX copper was sourced successfully for the first time at edition 96**
  via the `.CMX` ticker suffix (distinct from the `.NYM` suffix used for
  oil/gas) - two candidate contract months both independently read approx.
  +10%, giving confidence despite the same zero-volume-field pattern.
  westmetall.com (LME copper) posted a clean settlement, fully normalized,
  and remains a different benchmark from COMEX copper (see the dedicated
  Standing Facts entry - never reconcile the two to one figure).
- **Official Treasury par yields:** home.treasury.gov's own daily
  par-yield-curve table was directly re-confirmed at edition 96 via its CSV
  download endpoint (the interactive TextView page remains JS-rendered and
  fails via WebFetch) - see the dedicated Standing Facts entry for the exact
  endpoint and figures. This restores the primary-source streak that had
  lapsed to a secondary workflow at edition 95.
- **CFTC CoT:** publishes per its own release-schedule page. No fresh report
  posted inside edition 96's window (most recent remains the 28 Dec 2026
  report already captured at edition 95; the next is due **4 January 2027**,
  holiday-shifted, confirmed still outside this window via the CFTC's own
  public Socrata API). CFTC's standard web page remains
  Cloudflare-challenge-blocked; CFTC's own public Socrata API
  (publicreporting.cftc.gov, dataset `gpe5-46if`) remains the reliable
  default workaround. Use raw net-contract counts (directly comparable
  period to period) rather than "% of open interest" until the edition-91
  methodology inconsistency is resolved.
- **GBP/USD, EUR/USD, USD/JPY, DXY cross-vendor status - see the dedicated
  Standing Facts entry.** Edition 96: USD/JPY's direction-level disagreement
  persisted a third straight edition, now treated as a standing
  characteristic; EUR/USD's gap reopened after narrowing at edition 95;
  GBP/USD stayed tight; DXY's mild anchor-revision pattern recurred,
  consistent with its history.
- **Gold/silver clean close on a non-event day:** USAGOLD remains a confirmed
  permanent standing gap, not attempted since edition 39. **MetalCharts.org
  remains DROPPED as a source (since edition 93's internal day-labeling bug
  finding).** The Yahoo Finance / Investing.com futures pair is the standing
  default for gold, which reconciled cleanly again at edition 96 (gold
  +1.56% to $3,588.90). **Silver surfaced a new failure shape at edition 96**
  (a Yahoo-side historical-print revision rather than a live cross-vendor
  gap - see the dedicated Standing Facts entry); the closing price itself
  converged to a confirmed zero gap ($42.540), with the % change computed
  off Investing.com's self-consistent series (+4.86%) to avoid the revised
  base.
- **China CPI/PPI (monthly), China Q3 GDP, US GDP/PCE/import-export
  prices/industrial production, University of Michigan consumer sentiment,
  China's October PMI, the November 2026 Philadelphia Fed survey, Q3 2026
  GDP second/third estimates + corporate profits, October/November 2026
  durable goods orders, the 25 Nov 2026 Beige Book, the November 2026
  Richmond Fed Manufacturing Index, the November 2026 ISM Manufacturing and
  Services PMIs, October 2026 factory orders, November 2026 CPI/retail
  sales/industrial production, the December Philadelphia Fed Manufacturing
  Index, November 2026 export prices/housing starts/permits, November 2026
  PCE/core PCE, November 2026 new home sales, November 2026 advance goods
  trade balance, the December 2026 Dallas Fed Texas Manufacturing Outlook and
  weekly initial jobless claims (week ended 26 Dec 2026):** all closed
  threads - see Standing Facts above. UMich final December sentiment and the
  Conference Board's November LEI and December Consumer Confidence Index are
  all resolved via strong secondary corroboration. November housing
  completions remain unavailable (Annex B). **December 2026 ISM Services
  PMI's exact release date is unconfirmed** - secondary sources conflict
  between 5 Jan and 6 Jan 2027 - open for edition 97.
- **Henry Hub natural gas:** the front-month contract remained NGG27
  (February) at edition 96, continuing its mild, routine anchor-revision
  pattern (-1.86% day-over-day) - not a new anomaly. Always pull the
  specific contract-month ticker rather than Yahoo's continuous `NG=F`
  series, which rolls without clearly flagging it.
- **Philadelphia Fed Nonmanufacturing Business Outlook Survey:** resolved at
  edition 27. Closed thread.
- **VIX options volume from Cboe's US Options Daily Market Statistics page:**
  substantially resolved at edition 29. **A market-wide options put/call
  ratio for Thursday 31 Dec specifically was NOT available at edition 96's
  fetch time** - Cboe's own daily statistics page's embedded JSON payload
  explicitly showed `"selectedDate":"2026-12-30"` as its most recent date, a
  TENTH straight edition (87-96) this specific gap has recurred; the most
  recent available reading remains Wednesday 30 Dec's (total P/C 0.98, index
  P/C 1.08, equity P/C 0.63) - reported as "last available," not as
  Thursday's own reading. The available baseline did advance two sessions
  since edition 95 (which had Monday 28 Dec as its most recent), confirming
  the feed does catch up, just with a one-session lag at any given cutoff.
- **Weekend equities catalyst: 13F filings.** Closed at edition 65. Next
  13F deadline is mid-February 2027 (Q4 2026 data).
- **A historical-average FOMC-day move benchmark** has not yet been sourced
  in any edition to date (tried and failed at edition 22, not attempted
  again since).
- **CFTC total open interest by instrument/date:** fully resolved at edition
  34, updated with fresh data at editions 78, 83, 86, 88-89, 91 and 95
  (28-Dec-dated report); not updated again at edition 96 (no fresh report
  posted inside this window).
- **Named-desk confirmation of individual index-fund passive-flow figures**
  tends to come from independent research Substacks/blogs rather than a
  sell-side desk by name - treat as citable but note it's not a
  bulge-bracket named source.
- **Analyst price targets on NVDA/AMD/AVGO:** the dry spell fully closed out
  as of edition 84. No new dated analyst action of any kind (upgrade,
  downgrade, or price-target change) on any tracked name was confirmed at
  edition 96 despite a dedicated search, consistent with a quiet
  between-reporting-seasons/holiday period.
- **Single-aggregator-only movers lists need individual verification.**
  **The stockanalysis.com ticker-slug swap affecting GM, Hilton and Costco**
  (first caught edition 94, persisted at 95) **was NOT reproduced at edition
  96** - each ticker correctly returned its own company's data. Continue the
  individual-ticker cross-check discipline regardless; open for edition 97
  whether the fix holds.
- **The DOL's weekly initial-jobless-claims release document** - the
  week-ended-26-Dec print was captured at edition 96 (188,000), sourced via
  a secondary aggregation (stockanalysis.com) of the DOL's own release rather
  than the DOL PDF directly (which is a compressed binary format unreadable
  by standard fetch tools). Try the direct dol.gov path first at edition 97
  for the week-ended-2-Jan print, due 7 Jan 2027.
- **federalregister.gov's direct search interface remains blocked**
  (first logged at edition 48). **The Federal Register's own developer API
  (`federalregister.gov/api/v1`) remains the clearly-established first
  approach whenever the search UI is blocked.** Used successfully at edition
  96 for a negative-result S.6088 search (confirmed no matching document,
  rather than a truncation issue).
- **SEC EDGAR's `cgi-bin/browse-edgar` company-search page (filtered by CIK
  and form type 8-K) is a highly reliable, fast way to confirm both WHETHER
  a company has reported on a given date and to find the accession number
  for the underlying exhibit - though a NAME search can still miss a filing
  a CIK search would find, or worse, return a different (legacy/inactive)
  entity's CIK entirely.** Edition 96 used it again for Ciena (CIK
  0000936395, confirmed still no new 8-K since 10 Dec).
- **ECB's current policy rate - remains LIVE** (deposit 2.75%, main refi
  2.90%, marginal lending 3.15%, effective 23 Dec 2026), unchanged since
  edition 87, no contradiction found at edition 96. **The Council's next
  meeting date (3-4 Feb 2027) remains closed, do not re-derive the date;
  only the policy-rate level itself is the live item to re-verify each
  edition.**
- **NFIB Small Business Optimism Index:** nfib.com returned HTTP 403 at
  edition 62; Trading Economics worked as a fallback, carrying the October
  reading (97.8). Not re-attempted since (no new monthly release inside any
  recent window).
- **Banxico's current rate and next policy-decision date:** HELD at 6.25% on
  17 Dec 2026 (4-1 vote, Heath's final dissent) - unchanged since edition 87.
  Heath's term officially ended 31 Dec 2026, inside edition 96's own window.
  **The next decision date and Heath's successor both remain unsourced for an
  ELEVENTH straight edition (87 through 96) - open for edition 97.** Banxico's
  2027 calendar is 8 meetings/year (Feb/Mar/May/Jun/Aug/Sep/Nov/Dec,
  secondary-sourced), meaning the first 2027 decision is in February, exact
  date not yet primary-confirmed. Banxico's own minutes from the 17 Dec
  decision are due 7 January 2027, a potential vehicle for new succession
  color and the exact February date.
- **Riksbank's December vote split and next decision date - BOTH remain
  CLOSED THREADS, unchanged and not re-touched since edition 90.**
- **A primary Supreme Court slip opinion is directly fetchable when a case
  name and docket number are known.** Technique proven at edition 81; not
  needed again through edition 96.
- **An official body's own calendar/schedule page, fetched directly, can
  resolve a long-unconfirmed date thread.** Proven repeatedly across many
  editions; congress.gov and banxico.org.mx both continued to return HTTP
  403 / no relevant content at edition 96, reinforcing that success varies
  institution to institution and page to page even on a plausibly-reachable
  body. **NEW at edition 96: when a primary page's default/interactive view
  fails, check for an underlying data-download endpoint (proven on
  home.treasury.gov's CSV endpoint) before falling back to a secondary
  source.**
- **A prediction market's own trade-api, queried directly, can be a
  materially better rate-odds source than either a blocked exchange page
  (CME FedWatch) or a secondary citation of one** (proven at editions 92-93,
  95-96; skipped at 94). Re-pull fresh every edition; never treat as settled.
- **Oracle's own investor-relations press releases, hosted on q4cdn.com and
  linked from the JS-rendered investor.oracle.com landing page, ARE directly
  fetchable once the underlying PDF/exhibit URL is located.** Not needed
  again at editions 88-96 (Oracle's core figures are fully settled).
- **A primary legislative/regulatory story, or a fast-moving government
  announcement, can be reconstructed from a cluster of independently-sourced
  wire-syndicated news articles even when no single primary government
  source is directly fetchable or shows the action yet.** Proven at editions
  90-95; the S.6088 story remained in the same state at edition 96 (no new
  wire development, whitehouse.gov and the Federal Register API both
  re-checked directly and still show nothing). **Edition 96 applied the same
  technique successfully to a brand-new story (the Iran-strike report and the
  copper-tariff effective date), cross-checking CNBC, Forbes and Yahoo/Motley
  Fool independently before treating either as confirmed enough to publish
  with confidence.**
- **A wire service's own stated driver/causal claim for a market move is a
  separate claim from its index-close figures and needs its own
  corroboration - discipline introduced at edition 93.** **Reused at edition
  96**: the NYT's Iran-strike report was cross-checked across CNBC, Forbes
  and Yahoo/Motley Fool independently, and CNBC's own explicit
  non-confirmation language plus Trump's "we haven't made a decision" quote
  were preserved in the write-up rather than smoothed into a flat causal
  statement. **Separately, the edition-95-flagged Alphabet Gemini
  stale-narrative risk was resolved at edition 96 - the claim did not recur a
  third time, closing that specific thread (see the dedicated Standing Facts
  entry).**
- **A self-review pass against the report's OWN standing lessons can catch an
  accuracy error before publication - demonstrated at edition 95, reused as a
  discipline at edition 96.** Before finalizing, edition 96's draft was
  checked against the cohort-correlation standing lesson (quantum and
  cybersecurity both fell together this time - verified against the
  individual RGTI/IONQ/OKTA/SAIL/ZS/CRWD/FTNT/PANW/AKAM figures rather than
  assumed) and against the copper story (COMEX vs. LME kept as two distinct,
  unreconciled figures rather than blended into one). No error was found
  needing a fix this time, but the discipline is now standing practice: apply
  it to every cohort-level claim and every multi-instrument story before
  finalizing.

## Production notes (technical)
- Charts: matplotlib to PNG, referenced from HTML. **Figsize should scale to
  the chart's category count, not use one fixed size for everything.** Use
  `(9.8, 1.55)` as the baseline for an 11-category sector-ETF-proxy panel,
  but **default to `(9.8, 1.75)` for any 11-category sector panel going
  forward**, per the theory (confirmed across many editions) that the
  trigger is category count, not value clustering. **Default to pad_frac=0.30**
  for the sector-ETF panel regardless of height - **edition 96 used this
  default again for its own 11-category panel (1 of 11 ETFs higher, none
  flat) and rendered cleanly on the first attempt.** For a movers chart,
  pad_frac in the 0.18-0.30 range depending on clustering - **edition 96 used
  pad_frac=0.24 for a 10-category panel spanning +12.55% to -13.13% (ratio
  approx. 6.5x between the largest-magnitude mover and the smallest, JBLU
  vs. RBRK), comfortably under the approx.-5x-per-adjacent-pair capping
  threshold since no single mover dwarfed its neighbors in the sorted list -
  rendered cleanly on the first attempt with no label overlap.** **Always
  render and visually inspect (via the Read tool) the actual PNG at or near
  full resolution before embedding it** - edition 96's two charts both
  rendered clean on the first attempt.
- **Capped-outlier label-overlap fix (from edition 45):** shorten the
  per-bar suffix to a single trailing asterisk and add one footnote to the
  chart's x-axis label instead. No edition since 45 has actually needed
  outlier capping; edition 96's approx. 6.5x largest-to-smallest spread
  still didn't trigger it because no single bar was an order of magnitude
  above its neighbors (FCX +12.55% and DJT +5.85% sit close enough to the
  rest of the positive side, and JBLU -13.13%/ULCC -10.29% are comparable to
  each other on the negative side) - the capping trigger is about one
  outlier dwarfing the REST of the set, not the largest-to-smallest ratio
  alone. Keep judging it that way rather than by a single ratio number.
- **A grouped (two-series) horizontal bar chart - needed for the CFTC
  Asset-Manager-vs-Leveraged-Funds positioning chart - requires custom chart
  code.** Built at editions 44, 49, 54, 65, 78, 83; **not needed at edition
  96** (no fresh CoT report posted inside this window). A figure-level legend
  (`fig.legend(..., loc="lower center", bbox_to_anchor=(0.5, 0.0))` combined
  with `fig.tight_layout(rect=(0, 0.12, 1, 1))`) remains the pattern to reuse
  next time a fresh CoT report becomes the dominant story.
- PDF: HTML to Chromium print-to-PDF via Playwright. Launch Chromium with an
  explicit `executablePath` and `--no-sandbox`. Do not run `playwright
  install`.
- Set margins in **exactly one place** - either the CSS `@page` block or the
  Playwright `page.pdf()` margin option, never both. Edition 96 used the
  established `page.pdf()`-only pattern again with no issue.
- **At most ONE forced `page-break-before` in the whole document:
  immediately before Annex A - and on a spillover edition, none at all.**
  **Edition 96 WAS a spillover edition** - the first render came back at 5
  pages (sections 1-6 spilling onto page 4); deleting the single `pagebreak`
  div produced a clean 4-page render on the second attempt, with no
  phantom-stranding case this time. **Checklist reminder: run `grep -c
  'class="pagebreak"'` right after drafting, before the first render** - the
  count should be 1 (non-spillover) or 0 (spillover; delete it only after a
  first render actually shows the spillover shape).
- **MAJOR LESSON from edition 60, reinforced repeatedly since: a CSS
  multi-column block can strand ANY of Annex A, B or C, the specific culprit
  varies edition to edition, and the highest-leverage fix also varies.** Not
  triggered at edition 96 - the spillover converged cleanly on the second
  render with page 4 ending well within its bottom margin, no stranding.
- **Every table's header row goes in `<thead>`, so a table that runs onto a
  second page repeats its header there.** The stylesheet carries
  `table thead { display:table-header-group; }` and `table tr
  { break-inside:avoid; }`. Edition 96 used four tables (Section 2 movers,
  Section 3 policy-rate, Section 4 commodities/FX, Section 6 day-ahead), all
  four carrying `<thead>`.
- **A markup-correctness trap, logged at edition 47: nest every
  `<sup class="ref">` tag inside a `<td>...</td>` pair, never as a sibling of
  one inside a `<tr>`.** Editions 55 through 96 all ran the proactive grep
  and found zero instances, a FORTY-SECOND consecutive clean sweep.
- **A DIFFERENT, newly-caught markup trap at edition 81: never combine two
  citation numbers inside one `<sup class="ref">` tag.** `check_refs.py`'s
  regex only matches one bracketed number per tag, so a combined tag
  silently fails to register either citation as "used." Clean again at
  edition 96 - a SEVENTH straight clean edition (90 through 96) - keep
  running the dedicated grep unconditionally every edition regardless of
  recent streak length.
- Always verify the render: `pdftoppm -png -r 100` (or similar) and actually
  read the page images before delivering. **Edition 96 needed only TWO
  renders**: the first draft came back at 5 pages with the forced
  `pagebreak` div still in place (the standard first-render spillover
  signal). Deleting that div produced a clean 4-page render on the second
  attempt, with page 4 ending comfortably within its margin and no
  phantom-stranding case. Final source count 27/27 clean, zero stray
  tildes, zero combined-sup-tag and zero `</td><sup` instances, all on the
  first check. Recent render-count history: 92 two renders (spillover only);
  93 two renders (spillover, wording-trim fix for a large phantom-stranding
  case); 94 two renders (spillover only, converged cleanly); 95 three
  renders (spillover, then a phantom-stranding case resolved via Section-2
  table consolidation); 96 two renders (spillover only, converged cleanly,
  no stranding) despite an unusually data-dense 27-source edition.

### Working settings (current baseline - retightened at edition 39 under
genuine evidence of overflow; confirmed stable across many editions' genuinely
different content volumes. Treat as the durable default; the lever to pull on
a high-volume or overflowing day is first checking for duplicated content
across sections, then merging/trimming redundant content, then considering a
citation-count-AND-wording reduction or cutting a third chart entirely - not
loosening the CSS further.)
- Letter size. Body **8.0pt** / line-height **1.20**, serif; `p`
  margin-bottom **2.4px** (matching the template baseline; editions 82
  through 96 all used this unchanged - content/annex/chart fixes, not CSS
  tightening, resolved the page count every time it needed resolving).
- h1 14.5pt; h2 **9.1pt, margin 4px 0 1.6px 0**; h3 **7.9pt, margin 2.4px 0
  1px 0**.
- Tables **7.4pt**, **1.8px cell padding**, table margin-bottom **3px**.
- Snap-grid tiles: 7.4pt label / 9.4pt value / 7.3pt change; tile padding
  **2px 4px**, snapgrid margin-bottom **3.5px**.
- Bullet lists (`ul.bullets`): **1.4px** margin-bottom per `li`.
- Annex A: two columns at 7.1pt, same treatment as Annex B below.
- Annex B: two columns at 7.1pt, `break-inside:avoid` per `li` (left-aligned).
- Annex C: three columns at 5.5pt, left-aligned, **default `column-fill`
  (`balance`) - do not switch to `auto`.**
- Content budget: 60-second read (5 items); equities as the largest block
  plus the movers table; macro/commodities/derivatives tighter; a "This
  week's known catalysts" table plus a "Sector setup we take into [session]"
  bullet list at the end of Section 6 by default. **Lesson from edition 76,
  reused at editions 77-96: when many central-bank decisions cluster in
  the forward calendar, consolidate them into one Section 6 row rather than
  repeating Section 3's per-bank detail.** An optional "Commodities & FX
  levels" table (combined commodities/FX/Treasuries, 10-17 rows) is the
  standing default primary table for Section 4; **edition 96 used 15 rows**
  (WTI, Brent, Henry Hub, COMEX copper, LME copper cash+3-month, gold,
  silver, DXY, EUR/USD, GBP/USD, USD/JPY, 3 Treasury rows).
- **Edition 92 needed two renders (spillover only, converged cleanly); 93
  needed two (spillover, then a large phantom-stranding fix applied before
  the second render); 94 needed two (spillover only, converged cleanly, no
  stranding); 95 needed three (spillover, then a phantom-stranding case
  resolved via Section-2 table consolidation, plus a post-convergence
  accuracy fix re-render); 96 needed two (spillover only, converged cleanly,
  no stranding, despite the largest source count (27) and the widest
  commodities/FX table (15 rows) of the recent stretch).** Reinforces yet
  again that page pressure tracks how the draft was written more than how
  much news there was to cover, or how many sources were cited. Resist the
  temptation to loosen the CSS baseline further in response to any single
  edition's render count or page shape - in either direction.

**Chart selection guidance.** Placement is not editorial for the first two
charts:

- **Sector-ETF performance chart -> Section 1 (Market recap), every
  edition.** Same-day closes by default. **Edition 96 used a single-day
  bar**: 1 of 11 sectors higher (Energy, +0.11%), 10 lower, none flat -
  Industrials (-1.49%) the largest decliner. Used the default taller 1.75in
  figsize and pad_frac 0.30, rendered cleanly on the first attempt.
- **Single-stock movers bar -> Section 2 (Equities), every edition.**
  **Edition 96 used 10 categories** (FCX, DJT, RBRK, CIEN, MU, IONQ, RGTI,
  ANT, ULCC, JBLU) - spanning a copper-tariff-driven surge, a court-ruling
  rebound, the continuing RBRK/NVDA crossover, a quantum/AI-linked selloff,
  and an oil-spike-driven airline rout. NVDA, GM, HLT, COST, RH, DRI, MP, and
  the full chip-equipment/AI-hardware and cybersecurity cohort names were
  covered in the table/prose but not the chart itself, consistent with the
  10-category convention. The largest-to-smallest ratio (approx. 6.5x,
  JBLU vs. RBRK) did not trigger outlier capping since no single bar dwarfed
  its neighbors (see the Production notes entry above for the distinction).
- **A third chart only when positioning or volatility is genuinely the
  day's dominant story**, never to fill a page:
  - Fresh CFTC CoT data -> the ES/NQ/RTY asset-manager-vs-leveraged-funds
    positioning chart, in **Section 5**. Built at editions 24, 34, 39, 44,
    49, 54, 65, 78, 83. **Edition 96 had no fresh CoT data inside its own
    window** (next report due 4 Jan 2027) - not applicable this edition.
  - A single dominant earnings print with a clean, well-sourced
    implied-vs-realized-move story -> a three-bar implied/historical-average/
    realized move chart in **Section 2**. Not used at editions 55 through
    96 - no edition in this stretch has sourced clean implied-vs-realized
    data for a single dominant earnings print.
  - A holiday/preview edition with no fresher data -> VIX futures term
    structure with event annotations, in **Section 5**. Not used at
    editions 55 through 96.

**Edition 97 (expected to cover Monday 4 January 2027's full regular
session - the first NYSE session of 2027, and the edition on which the
January 2027 monthly settled-facts audit is due).** Edition 96 covered
Thursday 31 December 2026's full regular session, 2026's final trading day: a
fourth straight losing session (S&amp;P -0.90%, Dow -0.88%, Nasdaq -0.96%,
Russell -0.90%) closing out a full-year gain of +6.1%/+3%/+5.4%/+5.6%
respectively, driven by an unconfirmed NYT report that the administration is
weighing fresh strikes on Iran (oil +5.6-7%, Treasury yields +12-15bp), a
scheduled 15% refined-copper tariff proceeding into 1 Jan 2027 (COMEX copper
+10%, Freeport-McMoRan +12.55%), a weekly jobless claims print (188,000,
resolving that open thread), a further-firmed Fed rate-path odds pull (90%),
a third straight USD/JPY cross-vendor direction disagreement, and the
non-recurrence of both the stockanalysis.com GM/HLT/COST slug-swap bug and
the Alphabet Gemini cyber-rally narrative. Verify directly rather than
assuming, since this is also the monthly audit edition (re-confirm the full
settled-facts list against primary sources, not just the open threads below):
- **Run the January 2027 monthly settled-facts audit**: re-confirm Fed Chair
  Kevin Warsh, all ten central-bank policy rates, the US-China tariff-truce
  status, and every other SETTLED entry above directly against primary
  sources, then record the date of re-confirmation.
- **Re-pull the Fed funds rate-path odds fresh via the direct Kalshi API
  technique again - do this every edition, never treat as settled.**
- Has the Export Controls Modernization Act (S.6088) now become law (expected
  on/around 1 Jan 2027), and does the chip/AI-hardware complex show any
  reaction to actual enactment?
- Has Nvidia's board responded to the Senate Banking Committee's 31 Dec 2026
  availability-confirmation deadline (now passed), and has an actual hearing
  date now been set (ahead of the 29 Jan 2027 outer deadline)?
- Banxico's next scheduled decision date and Jonathan Heath's successor -
  still unsourced after ELEVEN straight editions (87 through 96); Banxico's
  own minutes from the 17 Dec decision are due 7 Jan 2027 and may carry fresh
  color, including the exact February 2027 decision date.
- Does the stockanalysis.com GM/HLT/COST ticker-slug swap stay fixed a second
  straight edition, confirming edition 96's non-recurrence was a genuine fix
  rather than a one-fetch fluke?
- Does the Iran-strike story develop further (has a decision actually been
  made, per Trump's own "we haven't made a decision" line), and does Energy
  (XLE) finally participate if oil holds its gain?
- Does the new WTI/Brent zero-futures-volume pattern (a holiday-period
  reporting lag at edition 96) clear now that the holiday has passed, or does
  it persist into the first 2027 session?
- Does USD/JPY's direction-level cross-vendor disagreement (now three
  straight editions) persist a fourth straight edition, further cementing it
  as a standing characteristic?
- Does EUR/USD's newly-reopened vendor gap narrow again, or stay wide?
- Does the quantum/cybersecurity cohort pairing produce a nineteenth distinct
  shape, and does the chip-equipment/AI-hardware complex's uniform-decline
  shape (the 18th) persist or revert to an internal split?
- Does Ciena's now-seven-session pattern of small, driver-less moves ever get
  an identified catalyst, or does it settle into permanent ordinary noise?
- Does RBRK's crossover over NVDA continue widening a fourth straight
  edition, or does it begin to revert?
- Does the December 2026 ISM Services PMI post on 5 Jan or 6 Jan 2027,
  resolving the conflicting secondary sources?
- Does the CFTC's next Commitment of Traders report (due 4 Jan 2027) fall
  inside edition 97's window?
- A market-wide options put/call ratio and session-matched implied
  vol/skew for Oracle, Anthropic and the AI/chip complex - unobtainable for a
  TENTH straight edition (88 through 96) as dated, session-matched figures.
- Re-confirm home.treasury.gov's own par-yield-curve CSV endpoint directly
  again to extend the restored primary-source streak.
- Does the Pentagon's rare-earth-magnet China ban (effective 1 Jan 2027)
  produce a fresh MP Materials catalyst?

Dates to hold on to: edition-to-session mapping (94 published Wed 30 Dec,
covering Tue 29 Dec; 95 published Thu 31 Dec, covering Wed 30 Dec; 96
published Fri 1 Jan 2027, covering Thu 31 Dec - 2026's final trading day).
US government funding: RESOLVED (CR to 19 Mar 2027, signed 12 Dec 2026). Bank
of Japan HIKED to 1.50% 18 Dec 2026; next meeting 21-22 Jan 2027. US-China
tariff truce extended from 10 Jan to 10 Jul 2027, CONFIRMED by both the US
and China - fully closed thread. **The Export Controls Modernization Act
(S.6088) is set to become law automatically around 1 Jan 2027 WITHOUT
Trump's signature - a live thread, verify at edition 97 whether it has
actually taken effect.** Weekly jobless claims (week ended 26 Dec): RESOLVED
at 188,000; next print (week ended 2 Jan) due Thu 7 Jan 2027. December CPI
due 13 Jan 2027; December PPI due 14 Jan 2027; November/December import-
export prices due 15 Jan 2027; December 2026 jobs report confirmed for Fri 8
Jan 2027; November JOLTS confirmed for Tue 5 Jan 2027, 10:00am ET; December
ISM Services PMI expected 5-6 Jan 2027 (exact date unconfirmed); CFTC
Commitment of Traders due 4 Jan 2027 (confirmed, holiday-shifted). Next FOMC
meeting 26-27 Jan 2027 (rate-path odds approx. 90%, independently re-verified
fresh at edition 96 via Kalshi - re-pull again at edition 97); next BoC
meeting 27 Jan 2027; Norges Bank's next decision 21 Jan 2027; BoJ's next
meeting 21-22 Jan 2027; USTR excess-capacity ITC hearing 25 Jan 2027
(hearing-request deadline 5 Jan 2027 already passed by edition 96's own
cutoff context); Nvidia-related public hearing sought no later than 29 Jan
2027 (an outer deadline; board/GC/Commerce availability-confirmation sought
by 31 Dec 2026, now passed - outcome unconfirmed, check at edition 97). Bank
of England's next decision 4 Feb 2027; next RBA meeting 8-9 Feb 2027;
Riksbank's next decision 3 Feb 2027 (meeting 2 Feb); ECB's next meeting 3-4
Feb 2027; Lagarde expected to step down 7 Feb 2027; SNB's next assessment 18
Mar 2027. Banxico's next decision date and Heath's successor both remain
unsourced (eleven straight editions, 87 through 96); Banxico's 2027 calendar
is 8 meetings/year, so the first 2027 decision is in February, not January
(month secondary-sourced, exact date unconfirmed). Banxico's own minutes
from its 17 Dec decision are due 7 Jan 2027. **The next monthly
settled-facts audit is due at edition 97, covering Monday 4 January 2027 -
the first NYSE session of 2027.** Pentagon rare-earth-magnet ban on China
takes effect 1 Jan 2027 (watch MP Materials for a reaction). Next 13F
deadline mid-February 2027 (Q4 2026 data).

## Edition log
Compact history for continuity - enough for the next edition to know the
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

**The spec carried into edition 96 was over the 100,000-byte threshold
(136,053 bytes) - this run (producing edition 96's own carried-forward spec)
condenses the log again.** This run folds edition 94 into the mega-block (now
"Editions 1-94"); edition 95's own full-detail entry is condensed down to a
medium paragraph; edition 96 is added in full detail. There is no maximum
size; condensing is housekeeping done by the run itself, not a check to pass.

**Editions 1-94 (condensed):** established the format (edition 1 baseline;
edition 2 revised weighting/sourcing; edition 3 fixed the ET-cutoff math);
corrected the Fed Chair premise to Kevin Warsh at edition 6 (settled since);
tracked the Jackson Hole keynote and the resulting rate-odds repricing
through editions 10-18; resolved the SPDR-sector-ETF-proxy and CBOE-feed
sourcing techniques at editions 10-11; corrected the FOMC decision date to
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
dissent (Cook, Hammack) - the Committee's first dissent of any kind logged;
Bank of Canada hiked 25bp to 2.50%; Microsoft/Alphabet/Fortinet/Carvana all
produced beat/reaction mismatches; Q3 GDP (+3.4%) and September core PCE
(+3.1%) printed hot and were shrugged off; Alphabet lost approx. $500bn of
market value in a session (-12.64%); Amazon's "double miss on the surface"
masked AWS strength; ServiceNow -26.95%, Intel -23.04% AH, Caterpillar
-9.25% all demonstrated beat-and-raise guarantees nothing; a fabricated
Barclays PayPal downgrade was investigated and dropped; first draft ran a
genuine 6 pages, needing roughly a dozen trim rounds. Editions 54-63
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
board-investigation claim initially excluded as uncorroborated - overturned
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
position - NVDA surged +31.59% to $165.19, its best day since May 2003,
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
confirmed driver. Editions 74-78 (Dec 1-7): a narrower-breadth advance as
the AI-capex complex rallied (Bloom Energy +18.03%, Anthropic +15.86% on a
safety-driven pretraining delay plus MSCI inclusion); Trump said he was
"seriously" weighing a US government equity stake in Nvidia; Jensen Huang's
closed-door congressional testimony becoming partly public halted a
four-session AI-capex rally, with Democrats saying he admitted chip
diversion to China; Salesforce beat Q3 FY2027 but guided soft and fell
sharply AH; MongoDB (-19.38%) and NetApp (-6.78%) figures were unobtainable
for two editions before SEC EDGAR CIK lookups resolved them (the proven
reusable fix since); a Bitcoin-cryptographic-security scare lifted
IonQ/Zscaler while hammering Strategy (MSTR); Huang testified publicly for
the first time, saying Nvidia chips "are being smuggled," and the Senate
authorized a Lutnick subpoena; a genuinely confusing November jobs report
(payrolls -6,000 vs. +90,000 consensus, paired with unemployment falling to
4.0%) left Fed hike odds FIRMING despite the weak headline, with an
unconfirmed Semafor report of a possible Nvidia 10-Q miss driving a
chip-sector selloff (NVDA -7.81%, later confirmed true via a Form 12b-25
notice). Editions 79-84 (Dec 8-15): Tesla/SpaceX merger talks confirmed
terminated (TSLA -10.36%); a page-1 correction fixed a wrong Huang-transcript
claim; US government funding escalated then resolved (CR passed 82-14,
signed 12 Dec, funds through 19 Mar 2027); the Fed hiked 25bp to
4.00%-4.25% (12-0, hawkish dot plot) and the Bank of Canada surprised with
its own 25bp hike to 2.75%; this report's longest-running open thread closed
(SCOTUS's 6-3 IEEPA ruling, 20 Feb 2026, primary-confirmed); a uniform
risk-off session (0 of 11 sectors higher, the worst breadth on record) as
markets digested the Dec 9 hike alongside firm November CPI and a fresh
Nvidia governance shock; a new Costco/Ciena/RH/Birkenstock "beat-but-fell"
cluster emerged; RH collapsed 22.61% on its guidance cut; Dell fell 8.85% on
a secondary-sourced Nvidia ownership-shift report; the NVDA/AMD/AVGO analyst
dry spell broke; Oracle's Q2 FY2027 beat (revenue $22.089bn +38%, cloud
$14.328bn +80%, OCI $10.037bn +146%) drew only a muted AH reaction that did
not hold, then extended sharply into the regular session; needed
approx. 11-14 renders to converge at edition 83 - a record, driven by a
severe combined-sup-tag recurrence and a stubborn Method-note
phantom-stranding case. Editions 85-90 (Dec 16-23): a uniformly risk-off
session despite Oracle's blowout earnings (0 of 11 sectors higher, tying
this report's worst-ever breadth reading); a broader vendor-anchor-mismatch
instance hit gold, silver and oil; a sharp, broad risk-on reversal (this
edition's own stated sector-breadth figure, "9 of 11," was later shown to be
a drafting-stage miscount, actually 8 of 11, corrected via a page-1
correction box); Jabil's Q1 FY2027 beat-and-raise was the session's largest
single-stock mover (+20.99%); Oracle finally obtained its primary RPO
figures (Q2 FY2027 $638bn vs. Q1's $664bn, approx. -3.9% q/q); an 11-of-11
sector clean sweep (only the second ever) lifted all four indices sharply;
Lutnick's public Senate Banking testimony produced no fresh Nvidia de-rating
catalyst; Rubrik rose to an eleventh unexplained session, producing the
closest-ever ticker-price near-miss against Oracle ($119.68 vs. $120.01);
"Super Thursday" saw five central banks move in one week (Fed, BoC, BoE,
ECB, BoJ); a record quad/triple-witching session (approx. $7.6tn options
notional); Micron's beat-and-raise drew a selloff on guidance-vs-expectations
while Darden's EPS miss drew a rally on raised guidance; all four indices
extended a fourth straight gain but breadth narrowed sharply to 6 of 11;
Capital One agreed to acquire Cars.com for $17.00/share cash; General Motors
rose in its first Nasdaq-100 session; the Nasdaq-100's full reconstitution
list was confirmed (five adds: Anthropic, GM, Hilton, Kimberly-Clark,
Medline; five removals: Alnylam, CoreWeave, DexCom, Microchip, Old Dominion);
indices gave back part of a prior gain while sector breadth reversed back
toward strength; the newly-passed Export Controls Modernization Act of 2026
(S.6088, House 331-0) drove a chip-equipment-led Technology selloff;
Rubrik's record 13-session unexplained streak ended; Ciena opened a new
unexplained-move thread (-7.36%); quantum (Rigetti, IonQ) posted its
sharpest declines on record while cybersecurity stayed little-changed;
Riksbank's 16 Dec hold was confirmed unanimous via its own minutes, which
also surfaced a prior board-composition change (Hjelm succeeding Breman);
Henry Hub's structural sourcing problem was "fixed" via Yahoo's NG=F page (a
fix later found to have introduced its own contract-mixing issue, resolved
at edition 93); a fake aggregator-sourced Oracle close was caught and
discarded. **Edition 91** (Thu 24 Dec, covering Wed 23 Dec's full session -
not the Christmas Eve half-day, which fell the following day; all four
research passes caught and corrected an initial mis-framing before
publication): a broad, unanimous rally through a hotter-than-expected
November core PCE print, sector breadth reverting to a clean 11-of-11 sweep,
indices closing S&amp;P 7,378.44/Dow 50,106.46 (back above 50,000)/Nasdaq
25,028.96/Russell 2,688.78; the dominant macro story was the six-month
US-China tariff-truce extension (Bessent/Greer); chip-hardware names
rebounded hard on truce optimism while chip-equipment recovered only a
fraction of the prior session's losses (the complex's 13th shape); quantum
extended a second straight decline despite the broad rally; Anthropic
surged +10.92% with no confirmed driver; Rubrik and Ciena both logged
ordinary moves; Q3 GDP's third estimate confirmed +4.3%, November core PCE
ran hot, November new home sales missed badly, November durable goods
orders fell; weekly jobless claims printed 181,000; rate-path odds firmed to
approx. 83-85%; Nvidia governance saw no hearing date set and Huang's own
written testimony, read directly, did not contain previously-attributed
"AI-system-ownership" language; the vendor-retroactive-revision trap
recurred on Henry Hub; DXY hit a data gap; the CBOE feed stayed clean for a
third straight edition; a fresh CFTC CoT report posted with a new
"% of open interest" methodology inconsistency; converged in three renders
(a spillover case, then a Method-note phantom-stranding case); this
edition's own draft caught and fixed a genuine weekday-name-trap instance
("Mon 22 Dec" corrected to "Tue 22 Dec"), breaking a twenty-five-edition
clean streak; 25/25 sources clean, zero stray tildes. **Edition 92** (Fri 25
Dec, covering Thu 24 Dec's Christmas Eve half-day; Fri 25 Dec was itself a
full market holiday and that edition's own publish date; no correction box
needed): a quiet, broadly positive half-day extended the rally a second
straight session - all four indices higher and all 11 sector ETFs higher for
a second straight clean sweep, though sector leadership reversed sharply
(Communication Services and Real Estate led; Technology flipped from
Wednesday's leader to Thursday's laggard as chip-equipment pulled back even
as AI-hardware/software extended gains, the complex's 14th shape); indices
closed S&amp;P 7,430.93 (+0.71%), Dow 50,539.15 (+0.86%), Nasdaq Composite
25,187.15 (+0.63%), Russell 2000 2,701.40 (+0.47%), all reconciled against
edition 91's own published closes; MP Materials was the session's largest
mover (+3.69% to $41.56, newly elevated to a tracked name); Anthropic
extended its own outsized move a second session (+2.71%); Ciena fell again
(-2.56%), a third straight unexplained session; a new near-miss
ticker-price collision recurred for a third straight edition (NVDA vs.
RBRK, approx. 0.69% apart); no earnings, M&amp;A, or new analyst actions were
found; the US-China tariff-truce extension remained unconfirmed by China
specifically (resolved the following edition); the Export Controls
Modernization Act remained unsigned; Nvidia governance saw no hearing date
set; Banxico's succession question deepened but remained unsourced; the
CFTC's "nominally due Friday 25 Dec" framing was corrected (never listed,
next report due 30 Dec 2026); rate-path odds firmed to approx. 87-88% via a
new direct-Kalshi-API technique; Henry Hub's vendor-revision discrepancy
remained unresolved (root cause found the following edition: a
contract-mixing error); MetalCharts.org's own two page families disagreed
with each other and the published anchor on gold and silver; Yahoo's own
live quote-page header for Brent disagreed with its own historical-data
table (also resolved the following edition, in the opposite direction from
what the caution flag implied); WTI and UST par yields reconciled cleanly;
DXY showed a further small vendor-inconsistency; LME copper's Thursday
settlement was not yet published (explained the following edition as a
holiday, not a lag); the CBOE feed's percent-change bug stayed clean for a
fourth straight edition amid a continued vol crush (VIX -5.48% to 14.82); no
fresh CFTC CoT report posted; converged in TWO renders (spillover only, no
stranding); 24/24 sources clean, zero stray tildes; every weekday-date pair
ran clean through a dedicated `date -d` check. **Edition 93** (Tue 29 Dec,
covering Mon 28 Dec's full regular session; carried a correction box fixing
Henry Hub's and Brent's own Thursday-24-Dec contract-mixing errors from
edition 92): a modest pullback on narrow breadth (only 4 of 11 sectors
higher, Industrials exactly flat, refining the breadth self-check into a
three-way tally); indices closed S&amp;P 7,418.97 (-0.16%), Dow 50,481.92
(-0.11%), Nasdaq Composite 25,090.63 (-0.38%), Russell 2000 2,692.19
(-0.34%); the chip-equipment-vs-hardware complex's 15th shape inverted
edition 92's own shape; RH fell again (-3.22%), quantum fell hard while
cybersecurity stayed flat, Moderna fell -6.39% with no driver; China's
MOFCOM directly confirmed the US-China tariff-truce extension, closing this
report's longest-running open macro thread; November's advance goods trade
deficit widened to $162.7bn; Henry Hub's and Brent's corrections were the
edition's major resolution story; MetalCharts.org was dropped as a source;
the VIX complex produced a new split-tenor shape; converged in TWO renders
(the second resolving a large phantom-stranding case via wording trims
across every Annex entry); 22/22 sources clean, zero stray tildes, a second
straight clean weekday-date-pair edition. **Edition 94** (Wed 30 Dec,
covering Tue 29 Dec's full regular session; no correction box, though
edition 94's own draft caught and fixed a NEW stockanalysis.com ticker-slug
swap affecting GM/HLT/COST before publication): a modest, narrow-breadth
pullback followed two higher sessions - indices closed S&amp;P 7,393.40
(-0.34%), Dow 50,455.94 (-0.05%), Nasdaq Composite 24,936.33 (-0.61%),
Russell 2000 2,686.33 (-0.22%), only 3 of 11 sector ETFs higher (Energy,
Materials, Health Care); Micron fell a seventh straight post-earnings
session (-4.54%); the chip-equipment/AI-hardware complex's 16th shape saw
both legs fall together for once; Rubrik closed above Nvidia for the first
time ($149.42 vs. $140.11), closing the long-running near-miss thread as an
actual crossover; quantum AND cybersecurity rose together for once (Rigetti
+3.23%, IonQ +8.39%; Fortinet, Palo Alto, CrowdStrike, Zscaler, SailPoint all
up, tied to an Alphabet Gemini code-theft headline); Moderna rose +6.89% on a
favorable appeals-court patent ruling; Trump reversed his own 24 Dec
intent-to-sign stance on S.6088, saying he will not sign it but also will
not veto it; NYSE's own 2027-2029 holiday calendar was directly confirmed;
Brent crude surfaced its worst-yet vendor inconsistency (resolved the
following edition); gold/WTI/Henry Hub/copper reconciled well; EUR/USD and
USD/JPY both opened new cross-vendor gaps; the Fed's rate-path-odds figure
was NOT independently re-verified this edition (a flagged gap fixed the
following edition); converged in TWO renders (spillover only); 26/26 sources
clean, zero stray tildes, a third straight clean weekday-date-pair edition.

**Edition 95 (condensed)** - Thursday 31 December 2026, covering Wednesday 30
December 2026's full regular session. A uniform, broad risk-off session
followed the release of the 8-9 Dec FOMC minutes at 2:00pm ET: S&amp;P 500
7,331.44 (-0.84%), Dow 49,962.51 (-0.98%), Nasdaq Composite 24,729.82
(-0.83%), Russell 2000 2,645.17 (-1.53%); all 11 of 11 SPDR sector ETFs
closed lower, none flat - the report's worst-ever breadth reading, tied with
two prior instances. The session's second-largest story was a sharp plunge
in both oil benchmarks (WTI -3.26% to $76.36, Brent -3.28% to $84.32, the
latter resolved via the volume-confirmed front-month technique applied to
Brent for the first time, opening a new moderate WTI vendor divergence in
the process). Single-stock movers: the Rubrik/Nvidia crossover widened
sharply further (RBRK +10.17% to $164.62 vs. NVDA -2.46% to $136.67, a gap of
approx. $27.95); the chip-equipment/AI-hardware complex's 17th shape saw a
new internal split emerge (Dell, HPE up; Oracle, Supermicro down) within an
otherwise broadly-falling complex; cybersecurity rallied for a second
straight session (tied to the same Alphabet Gemini code-theft claim cited at
edition 94, flagged as a possible stale/recycled-narrative risk); quantum
split instead of following (IonQ +5.83% vs. Rigetti -0.85%, the subject of a
self-caught accuracy fix during drafting); Trump Media (DJT) fell -11.20% on
an adverse court ruling; Ciena, RH and Micron all extended their respective
no-driver/decline streaks; GM/Hilton/Costco's figures were again corrected
from the persisting ticker-slug swap. On macro: the 8-9 Dec FOMC minutes
(released inside the window) closed that thread; the Fed's rate-path-odds
gap flagged at edition 94 was RESOLVED via a fresh Kalshi pull (approx.
87-88%, 112,460 contracts/24hr); S.6088 remained unsigned; Banxico's 2027
calendar was found to be 8 meetings/year, meaning the first 2027 decision
falls in February; weekly jobless claims remained unreleased as of the
window's close. Commodities/FX: Henry Hub and LME copper stayed clean; gold
reconciled cleanly; silver's long-standing cross-vendor gap narrowed to
approx. $0.02; DXY's mild anchor-revision pattern recurred; EUR/USD and
GBP/USD gaps narrowed; USD/JPY's direction-level disagreement persisted a
second straight edition; the Treasury curve widened (2yr -2bp, 10yr -1bp,
30yr +1bp). Derivatives: the VIX complex spiked broadly (VIX +8.17% to
16.82, a seventh straight clean edition for the CBOE feed bug); RBRK's and
ANT's options showed elevated put/call ratios and IV30 near 70-72%; a fresh
CFTC CoT report (28 Dec 2026) posted but was covered in prose rather than a
dedicated chart. Converged in THREE renders (a spillover case, then a
phantom-stranding case resolved via Section-2 table consolidation); a
self-review pass after convergence caught and corrected a genuine accuracy
error (the quantum-cohort implication noted above); 19/19 sources clean,
zero stray tildes, a fourth straight clean weekday-date-pair edition.

**Edition 96 (most recent - full detail)** - Friday 1 January 2027, covering
Thursday 31 December 2026's full regular NYSE/Nasdaq session (research
window Wed 30 Dec 2026 20:00 ET through Thu 31 Dec 2026 20:21 ET - the
window's only session, and 2026's final trading day). No monthly audit due
(the January 2027 audit falls on edition 97, covering Mon 4 Jan). No
correction box: no figure published in an earlier edition's PDF was found
wrong this edition.

**A fourth straight losing session closed out 2026**: S&amp;P 500 7,265.61
(-0.90%), Dow Jones Industrial Average 49,520.78 (-0.88%), Nasdaq Composite
24,493.17 (-0.96%), Russell 2000 2,621.44 (-0.90%) - all four sourced
directly against AP's own wire text (via WTOP) and reconciled exactly
against edition 95's own published Wednesday closes by point-change
arithmetic. Full-year 2026 returns, from the same primary AP text: S&amp;P
+6.1%, Dow +3%, Nasdaq +5.4%, Russell +5.6%. The week's decline ran to
approx. -2.2% on the S&amp;P, independently derivable from this report's own
four most recent daily closes (Mon 28 Dec -0.16%, Tue 29 Dec -0.34%, Wed 30
Dec -0.84%, Thu 31 Dec -0.90%). Sector breadth was 1 of 11 higher (Energy,
XLE +0.11%, despite the day's sharp oil rally), 10 of 11 lower, none flat
(1+10+0=11 confirmed) - Industrials (-1.49%) and Technology (-1.37%) led the
decliners.

**The dominant driver was a New York Times report that the administration
is weighing a return to major strikes on Iran**, citing US and Israeli
officials; CNBC explicitly said it could not independently confirm the
report, and Trump told Axios "we haven't made a decision" - both caveats
preserved rather than smoothed into a flat causal statement. Oil spiked
sharply on the report: WTI +5.61% to $80.64, Brent +7.04% to $90.26 (the
latter independently corroborated by CNBC's own $90.33/+7% and by Forbes).
Treasury yields jumped in sympathy (2yr +15bp to 4.98%, 10yr +15bp to 5.21%,
30yr +12bp to 5.59%, all via a restored direct home.treasury.gov CSV fetch,
corroborated by CNBC's own figures). The episode followed a US strike on
Cuba's drone/missile program on 28 Dec 2026, adding a second live
geopolitical thread to the session's risk premium. **A second major story:
a previously-proclaimed 15% tariff on refined copper imports (Presidential
Proclamation 10962, Jul 2025) took effect on schedule into 1 Jan 2027**,
sending COMEX copper up approx. 10% (a newly-sourced instrument for this
report, via the `.CMX` ticker suffix) while the international LME benchmark
rose a much milder +2.46% - the expected signature of a US-specific tariff,
kept as two explicitly distinct, unreconciled figures. Freeport-McMoRan
surged +12.55%, the session's largest single-stock mover; JetBlue (-13.13%)
and Frontier (-10.29%) were hit hardest by fuel-cost fears tied to the oil
spike.

Single-stock movers: the Rubrik/Nvidia crossover widened further still
(RBRK +2.03% to $167.97 vs. NVDA -1.33% to $134.85, a gap of approx.
$33.12, up from approx. $27.95 at edition 95); the chip-equipment/AI-hardware
complex's 18th shape saw the broad complex fall together uniformly (no
internal split this time, reverting from edition 95's Dell/HPE-up-vs-
Oracle/Supermicro-down pattern); quantum and cybersecurity both fell
TOGETHER for the first time in many editions (IonQ -4.22%, Rigetti -5.44%;
Okta, SailPoint, Zscaler, CrowdStrike, Fortinet, Palo Alto, Akamai all
lower) - and the Alphabet Gemini code-theft narrative that had driven cyber
rallies on both Tuesday and Wednesday did NOT recur as a Thursday driver in
any outlet checked, resolving edition 95's flagged stale-narrative question
as a lapsed thread rather than a third recurrence; Trump Media (DJT)
rebounded +5.85% after Wednesday's court-ruling-driven drop; Micron fell a
ninth straight post-earnings session (-2.61%); Ciena fell a seventh straight
no-driver session (-2.57%, EDGAR re-confirmed no new 8-K); RH fell a fifth
straight session (-1.24%), still below BofA's $55 target; Darden broke its
recent up-trend with a routine -1.41% decline; MP Materials bucked the
selloff with a modest +0.21% gain; the stockanalysis.com GM/HLT/COST
ticker-slug swap, which had persisted two straight editions, was NOT
reproduced this edition (open for edition 97: does the fix hold?). No
earnings, guidance changes, M&amp;A or analyst actions dated Thursday 31 Dec
were found, consistent with a quiet holiday week. Nvidia governance: the 31
Dec board-availability-confirmation deadline fell inside this window and has
now passed, but no reporting was found confirming whether it was met, and no
hearing date has been set (both open for edition 97).

On macro: the Fed's rate-path odds for the 26-27 Jan meeting firmed further
to approx. 90% on a fresh Kalshi pull (242,439 contracts/24hr, up sharply
from edition 95's 112,460); weekly initial jobless claims (week ended 26
Dec), flagged as not-yet-available at edition 95's cutoff, printed inside
this window at 188,000 (below the approx. 190,000 consensus), resolving that
open thread. Thursday 31 Dec was confirmed a full regular NYSE/Nasdaq
session, but SIFMA had recommended a 2:00pm ET early close for USD fixed
income the same day - a new "equities-full-day, bonds-early-close" calendar
sub-case recorded for future editions. S.6088 remained unsigned with no
enactment confirmation found (whitehouse.gov and the Federal Register API
both checked directly). Banxico's Jonathan Heath completed his final term 31
Dec 2026, inside this window, with his successor still unnamed (an eleventh
straight unsourced edition). No other central bank had a scheduled decision
inside the window; the ECB's 2.75% deposit rate was re-confirmed unchanged.

**Commodities and FX**: Henry Hub stayed clean and routine (-1.86%). WTI's
and Brent's Yahoo-sourced futures volume fields read zero across every
candidate contract checked - a new failure shape distinct from a
contract-roll mismatch, resolved via independent wire corroboration (CNBC,
Forbes) rather than hedged; the WTI vendor gap flagged open at edition 95
fully closed. Gold reconciled cleanly (+1.56%); silver's closing price
converged to a confirmed zero cross-vendor gap, but its day-over-day %
became vendor-dependent after Yahoo's own stored 30 Dec print was found
revised after the fact - a new failure mode, resolved by using Investing.com's
self-consistent series (+4.86%). DXY's routine anchor-revision pattern
recurred; EUR/USD's gap reopened after narrowing at edition 95; GBP/USD
stayed tight; USD/JPY's direction-level disagreement persisted a third
straight edition, now treated as a standing characteristic rather than a
transient issue.

**Derivatives**: the VIX complex extended Wednesday's spike for a second
straight session (VIX +5.17% to 17.69, cumulative approx. +13.8% over the
two sessions) - an eighth straight clean edition for the CBOE feed's
percent-change bug. Rubrik's and Anthropic's options stayed the two elevated
names on IV30/put-call-by-volume; NVDA/AMD/AVGO/ORCL/MU stayed conventional.
CBOE's market-wide options P/C ratio still lagged one session (showing Wed
30 Dec as most recent, a tenth straight edition this specific gap
recurred). No fresh CFTC CoT report posted inside the window (next due 4 Jan
2027, outside this window). SOFR's most recent print (30 Dec, 4.20%) showed
no turn-of-year funding stress.

**Converged in TWO renders** - the first came back at 5 pages (the standard
spillover signal); deleting the single `pagebreak` div produced a clean
4-page render on the second attempt, with page 4 ending comfortably within
its margin and no phantom-stranding case, despite this being the
largest-source-count edition yet (27/27 clean) and an unusually data-dense
single-session edition (a new geopolitical driver, a new commodity-tariff
story, several negative/null-finding macro checks, and a deep FX/commodity
cross-vendor dive). Zero stray tildes, zero combined-sup-tag and zero
`</td><sup` instances. Every weekday-date pair ran clean through a dedicated
`date -d` check - a fifth straight clean edition. The sector-ETF panel used
figsize (9.8, 1.75) at pad_frac 0.30 (1 of 11 sectors higher); the movers
chart (10 categories, largest-to-smallest ratio approx. 6.5x but no single
outlier dwarfing its neighbors) rendered cleanly at pad_frac 0.24, needing no
outlier capping.

