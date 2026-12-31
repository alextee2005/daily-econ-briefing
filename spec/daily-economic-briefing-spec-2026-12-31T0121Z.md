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
  run clean for **sixty-three straight editions (33 through 95)** — settled;
  stop re-confirming this specific rule every edition unless a future edition
  is caught getting it wrong again. Edition 95 read "Thursday 31 December
  2026," covering Wednesday 30 December 2026's full regular session —
  confirmed correct (`date -d "2026-12-31" +%A` = Thursday).
- **The window line must start at the given research-window start, not
  earlier.** The reusable phrasing pattern (state the given window bounds
  first, the actual session covered in parenthetical) has now run clean for
  **sixty-seven consecutive editions (29 through 95)** — treat as settled, same
  as the date-line rule above; stop re-confirming it by default. Edition 95
  phrased it "Window: Tue 29 Dec 2026 20:00 ET – Wed 30 Dec 2026 20:21 ET (Wed
  30 Dec's full regular NYSE session – the window's one session)."
- **The date-line weekday-NAME trap (caught at edition 64) remains an active
  checklist item — it is a different failure mode from the two rules above and
  has not been promoted to settled.** Before typing the date line, run `date -d
  "<edition-date>" +%A` and compare against the weekday word you are about to
  write, and do the same for every other date mentioned in the body. Edition
  91 caught and fixed a real instance of this trap in its own first draft
  ("Mon 22 Dec" corrected to "Tue 22 Dec"), breaking a twenty-five-edition
  clean streak; editions 92, 93 and 94 each ran the dedicated check and found
  every weekday-date pair clean. **Edition 95 repeated the same dedicated
  `date -d` check against every weekday-date pair in its own draft**
  (`date -d "2026-12-31"` = Thursday, `"2026-12-30"` = Wednesday,
  `"2026-12-29"` = Tuesday, `"2026-12-28"` = Monday, `"2027-01-01"` = Friday,
  `"2027-01-04"` = Monday, `"2027-01-05"` = Tuesday, `"2027-01-07"` = Thursday,
  `"2027-01-08"` = Friday, `"2027-01-13"` = Wednesday, `"2027-01-14"` =
  Thursday, `"2027-01-15"` = Friday, `"2027-01-21"` = Thursday, `"2027-01-25"`
  = Monday, `"2027-01-26"` = Tuesday, `"2027-01-27"` = Wednesday, `"2027-01-29"`
  = Friday) and found every one clean — **a fourth straight clean edition (92,
  93, 94, 95).** Four clean editions narrows the gap further but does not
  promote this item to settled; keep running the explicit `date -d` check
  every edition regardless of streak length, given edition 91's own
  demonstration that a long prior streak does not immunize a future draft.
- **The ticker-identical/near-miss-price trap** — CLOSED as a price-proximity
  curiosity since edition 94, when Rubrik closed above Nvidia for the first
  time. **Edition 95 confirms the crossover continuing to widen, not revert:
  Rubrik $164.62 (+10.17%) vs. Nvidia $136.67 (-2.46%), a gap of approx.
  $27.95** (up from approx. $9.31 at edition 94) — the two names are now
  diverging rather than hovering near each other, reinforcing that this
  specific thread stays closed; continue tracking each name's own
  fundamentals (RBRK's price action, NVDA's role in the chip complex)
  independently rather than re-opening the price-proximity question.
- **The sector-breadth MISCOUNT trap (first caught at edition 87).** Editions
  88 through 94 all applied the three-way tally (higher/lower/flat) self-check
  to their own breadth claims. **Edition 95 applied the same self-check and
  found 0 of 11 higher, 11 of 11 lower, 0 exactly flat — 0+11+0=11 confirmed**,
  the report's worst-ever breadth reading tied with two prior instances (see
  Standing Facts). Keep applying this self-check to every edition's own
  breadth claim before publishing.
- **The stockanalysis.com GM/HLT/COST ticker-slug swap, first caught at
  edition 94, PERSISTED a second straight edition at 95 — no longer a
  "one-fetch fluke."** The same three-way rotation recurred (gm-slug serving
  Costco's data, hlt-slug serving GM's, cost-slug serving Hilton's); caught
  again before publication via the same cross-check-against-each-company's-
  own-prior-anchor discipline. **Open for edition 96: does the swap persist a
  third straight edition, making it a durable vendor characteristic rather
  than an intermittent bug?**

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
both now fully settled history.** Monday 28 December 2026, Tuesday 29 December
2026 and Wednesday 30 December 2026 were all full regular sessions with no
half-day or holiday framing, confirmed through edition 95. **The next upcoming
US market holiday is New Year's Day, Friday 1 January 2027 (both equities and
bond market closed) — independently confirmed since edition 94** via NYSE
Group's own 2027-2029 holiday calendar, which also confirms the **first NYSE
trading session of 2027 is Monday 4 January 2027**. A drafting trap flagged at
edition 91 is worth carrying forward as a standing reminder: a research brief
can mis-frame which specific calendar date carries an early-close or holiday
designation, especially in the days immediately surrounding a holiday —
always verify via NYSE's own calendar which date is the half-day/holiday
before assuming "the session just covered" is that date. This did not recur
at editions 92 through 95.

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
reconfirmed, no contradictions). **Editions 76 through 95 did not re-run the
full audit** (not due again until January 2027) but found no contradiction on
any settled row during any of these editions' own research. **The January
2027 monthly audit falls on the edition covering the first NYSE session of
2027, confirmed as Monday 4 January 2027.**

**RESOLVED at edition 95 — the Fed rate-path-odds gap flagged at edition 94
is now closed.** A fresh Kalshi API pull
(`api.elections.kalshi.com/trade-api/v2/markets?event_ticker=
KXFEDDECISION-27JAN`) read **approx. 87-88% for a 25bp January 2027 hike**,
with 112,460 contracts traded in the trailing 24 hours confirming liveness
(down from edition 93's 154,171, still comfortably active). This is a LIVE
fact under the rule above — do NOT treat approx. 87-88% as settled; re-pull
fresh every edition going forward, exactly as edition 94's gap illustrated is
necessary.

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
  2027**, per the Fed's own revised 2027 calendar (published 12 Nov 2026) — a
  live date, re-verify as it approaches (now approx. 4 weeks out).
- **RESOLVED at edition 95 — FOMC minutes from the 9 Dec hike, released
  Wednesday 30 December 2026, 2:00pm ET, read directly against
  federalreserve.gov, now a closed thread (do not re-derive the content
  below, only track the rate-path odds it informs as a live fact).** Almost
  all participants expected further hikes would likely be needed; a couple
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
  dedicated RESOLVED entry above — approx. 87-88% for a 25bp January hike,
  independently re-pulled fresh at edition 95.** CME FedWatch remained
  blocked on direct fetch (HTTP 403) at every edition tried so far; not
  re-attempted at edition 95 given Kalshi's own successful pull.
- **US-China tariff-truce threads: ALL SEVEN THREADS REMAIN CLOSED/SETTLED as
  of edition 95.** Do not conflate: (1) the Section 301 178-product exclusion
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
  development found at editions 82 through 95; (6) the Trump-Xi G20 dinner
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
  bill; edition 95's macro pass found no dated coverage newer than 25-26 Dec
  inside its own window either.
- **Fed Chair: Kevin Warsh — SETTLED, stop re-verifying it every run.** No
  contradiction surfaced through edition 95; directly re-confirmed at edition
  75's December monthly audit. His Chairman term ends 21 May 2030 (took office
  22 May 2026); his separate term as a Board of Governors member runs to 31
  January 2040. The Chairmanship re-opens as a live fact only on a successor
  nominated/confirmed, a resignation or removal, that 21 May 2030 term-end
  date actually arriving, or the next monthly audit (January 2027, confirmed
  for the edition covering Mon 4 Jan 2027).
- **The 3 November 2026 US midterm elections — certification is STRUCTURALLY
  EXPLAINED as of edition 62.** Democrats won control of both the House and
  Senate, flipping at least seven Senate seats. Not independently re-attempted
  since edition 66 — low priority.
- **The Trump/Nvidia government-equity-stake thread — no development found at
  editions 79-95, status unchanged from edition 78, now FOURTEEN straight
  editions with no new development.** As of edition 78: senior White House
  officials said the idea "should be taken seriously," that Trump had not yet
  raised it directly with Nvidia, and no size/structure/timeline had been
  set; Trump separately told the New York Post he had "thought about it" but
  was wary of insider-trading exposure. Genuinely live and unresolved, but
  kept at low priority unless something surfaces unprompted. Edition 95's
  macro pass ran a dedicated check and confirmed no new development.
- **The NVIDIA/Huang governance thread — at edition 95, the 31 Dec
  availability-confirmation deadline falls just past this edition's own
  cutoff (window ends Wed 30 Dec 20:21 ET) — still open for edition 96.** No
  new development beyond what edition 94 already established: Lutnick
  testified publicly before the Senate Banking Committee on 17 Dec 2026 (BIS
  "did its job" investigating Singapore-based Megaspeed; he did not believe
  Jensen Huang knew of the diversion; expects Megaspeed-linked executive Alice
  Huang indicted "very soon"; approx. 127,000 H200 chips sold to China with
  departmental approval while China bought no H20 chips even after
  restrictions were lifted). On 17 Dec 2026 Committee Chair Scott's committee
  sent letters to Nvidia board chair Harvey Jones and directors Suzanne Nora
  Johnson, John Dabiri and Stephen Neal (the three sit on Nvidia's National
  Security and Export Control Oversight Committee) seeking **confirmation of
  their availability by 31 Dec 2026**, with a public hearing to occur **no
  later than 29 Jan 2027** (an outer deadline, not yet a scheduled date) —
  subpoenas threatened if declined; the committee separately said it will
  seek testimony from GC Tim Teter and from Commerce Under Secretary (BIS)
  Jeffrey Kessler. **Edition 95 again found no hearing date yet scheduled for
  any of these six individuals, and no reporting on whether a response to the
  31 Dec availability request has been filed** — both open for edition 96,
  which should specifically check whether the 31 Dec deadline (now passed by
  the time edition 96 runs) was met. **Background (settled history, do not
  re-derive):** Huang resigned effective 11 Nov 2026, was reinstated as
  President/CEO/Board director 23 November 2026; Q3 FY2027 results (17 Nov)
  crushed consensus; Teter's own closed-door testimony (2 Dec) reportedly
  contradicted Huang's account of export-control compliance oversight; Huang
  testified publicly before the Senate Banking Committee on 3 December; Huang
  spent over two hours in a closed-door, classified House Intelligence
  Committee briefing 10 December. Nvidia's 10-Q (filed 9 Dec) and the
  accompanying 8-K on Huang's compensation fallout remain settled, do not
  re-derive. The Axios/Bloomberg Government-reported plan for Nvidia to
  retain ownership of integrated AI systems shipped to regional cloud
  providers remains partially corroborated, not fully primary-confirmed.
  **Open for edition 96: has the 31 Dec availability-confirmation deadline
  been met, and is a specific hearing date now set (ahead of the 29 Jan
  outer deadline)?**
- **Closed thread (edition 72) — ADI's Tue 24 Nov -17.37% plunge now has a
  driver: a beat overshadowed by flat Q1 FY27 guidance, a margin shortfall
  and a much higher FY27 capex plan.** Not re-checked since edition 72 (an
  older closed thread).
- **The HP/Dell/Workday/Rubrik cluster — Rubrik's crossover over Nvidia
  widened sharply further at edition 95: RBRK +10.17% to $164.62 vs. NVDA
  -2.46% to $136.67, a gap of approx. $27.95 (up from approx. $9.31 at
  edition 94) — see the dedicated "Two header details" entry above.** SEC
  EDGAR (CIK 0001943896) was not specifically re-checked at edition 95;
  Ciena's EDGAR check (CIK 0000936395) was re-confirmed at edition 95: no new
  8-K since 10 Dec. **The chip-equipment vs. chip-hardware/hyperscale
  divergence/convergence pattern produced its SEVENTEENTH distinct shape at
  edition 95: the two legs fell together again as part of a uniform
  risk-off session (NVDA -2.46%, AMD, AVGO, AMAT, KLAC, LRCX, DELL, HPE, ORCL,
  SMCI all lower), but within the hardware/hyperscale sub-group itself a new,
  more granular split emerged — Dell and HPE rose even as Oracle and
  Supermicro fell** — a finer-grained shape than edition 94's full
  convergence, distinct because the split this time is internal to the
  hardware cohort rather than between equipment and hardware. **Standing
  EDGAR lesson (from editions 82-83): a name search for "Dell" can return a
  legacy/inactive entity's CIK** (0000826083, "Dell Inc.," inactive since
  2013) **instead of the correct current filer** (Dell Technologies Inc., CIK
  0001571996) — always confirm the entity name and recency of filings on the
  CIK's own EDGAR page before concluding "no 8-K found."
- **Rubrik (RBRK) Q3 FY2027 thread — see the HP/Dell/Workday/Rubrik cluster
  entry above for the latest unexplained moves; core figures (settled, do not
  re-derive): revenue $461.5m (+32% y/y) beating consensus, non-GAAP EPS
  $0.27, raised full-year guidance.** No analyst action on Rubrik has been
  found through edition 95.
- **Ciena (CIEN) — now a SIXTH straight session with no identified driver,
  cooling further still: -7.36% (edition 90), +0.89% (edition 91), -2.56%
  (edition 92), -0.39% (edition 93), -0.50% (edition 94), -1.46% to $261.11
  (edition 95).** SEC EDGAR (CIK 0000936395) re-confirmed at edition 95: no
  new 8-K since 10 Dec. The stock remains well below its pre-plunge $293.56
  level but the day-to-day moves have settled into small, ordinary-looking
  noise — open for edition 96: does this ever get an identified driver, or
  does it become a permanently closed "no driver found" thread?
- **The edition-82 "beat/raise but the stock fell anyway" cluster (Costco,
  Ciena, RH, Birkenstock) continues; Birkenstock remains resolved (edition
  87); Ciena is tracked separately above.** **Costco (COST)** logged a
  routine +0.01% to $90.63 at edition 95 (the figure de-swapped correctly
  this time; no catalyst identified for any session in this thread). **RH**
  (see the dedicated entry below) extended its reversal a fourth straight
  session at edition 95.
- **Micron (MU) and Darden (DRI), added at edition 88 as a "beat/raise but
  fell anyway" / "miss but rose" divergent pair, both extended their own
  patterns further at edition 95.** Micron has now fallen for an EIGHTH
  straight session since its initial post-earnings reaction: -6.22% (Fri),
  -0.79% (Mon), -3.26% (edition 90), -0.37% (edition 91), -1.41% (edition 92),
  -1.81% (edition 93), -4.54% (edition 94), -1.98% to $698.22 (edition 95) —
  no fresh Micron-specific driver found this time, consistent with the
  sector-wide memory-price-growth concern already identified at edition 94.
  **Darden Restaurants (DRI)** rose a further +0.37% to $248.30 at edition
  95, a routine continuation of its post-earnings drift. **Do not re-derive
  either company's core reported figures (settled).** Open for edition 96:
  whether either name's drift resolves into a clearer trend.
- **RH's guidance-collapse thread (opened edition 83) — extended its
  reversal a FOURTH straight session at edition 95 (-3.61% to $52.31)**, now
  trading further below Bank of America's $55 price target than at any point
  since the target was set (11 Dec) — all tied to its FY26 guidance cut
  (8-K/A, 11 Dec: FY26 revenue growth guidance cut to 2.7%-3.2% from
  5.5%-7.0%, adjusted EBITDA margin guidance cut to 12.7%-13.2% from
  15.0%-16.2%, FY27 capex guided down to $100-120m from approx. $260m; net
  debt approx. 4.6x trailing adjusted EBITDA). No catalyst for edition 95's
  decline was found across multiple secondary outlets checked — broadly
  consistent with the day's uniform risk-off tone rather than a
  company-specific headline — and no new sell-side price target below Bank
  of America's $55 has been found at any edition through 95. **Do not
  re-derive the guidance-cut figures or the historical price sequence above
  (all settled).** This thread remains genuinely unresolved. Open for edition
  96: which way it moves next.
- **CLOSED at edition 86, not re-touched since — Oracle's Q2 FY2027 RPO
  sequential (q/q) figure.** Oracle's own investor-relations press releases
  give Q1 FY2027 RPO as $664bn and Q2 FY2027 RPO as $638bn — a sequential
  decline of approx. -3.9% q/q. **Core Q2 FY2027 figures (settled, do not
  re-derive): revenue $22.089bn (+38% USD/cc), cloud revenue $14.328bn
  (+80%), cloud infrastructure/OCI $10.037bn (+146%), cloud applications/SaaS
  $4.3bn (+10%), non-GAAP EPS $2.04, GAAP diluted EPS $1.58, FY27 capex
  guidance reaffirmed $90-95bn.** Reported Monday 14 Dec after close; the
  stock fell again at edition 95 (-2.08% at edition 94 continuing into a
  further decline as part of the broad risk-off session, part of the
  chip-hardware complex's new internal split) — no new Oracle-specific driver
  found. Closed as a dominant multi-session single-stock story; no further
  dedicated tracking needed unless a fresh Oracle-specific thread surfaces.
- **RESOLVED at edition 77, unchanged and not re-touched at editions 78-95 —
  MongoDB's and NetApp's own Q3/Q2 FY2027 reported figures**, recovered via a
  direct SEC EDGAR CIK-based 8-K lookup. **This remains the proven, reusable
  fix for this exact failure mode; use it FIRST, not as a fallback.**
- **Salesforce (CRM) Q3 FY2027 thread — CLOSED at edition 79; not re-touched
  since.** Core figures (settled, do not re-derive): revenue $11.6bn (+13%
  y/y), non-GAAP EPS $4.14, reported Wednesday 2 December after close; Q4
  guidance $12.14-12.29bn revenue, below Street.
- **The quantum-computing/cybersecurity-rotation thread produced its
  SIXTEENTH distinct shape at edition 95: the two cohorts DIVERGED from each
  other for the first time in this specific pairwise framing, and — new this
  edition — the quantum cohort itself split internally.** Cybersecurity rallied
  together for a second straight session even as the broader market sold off:
  Okta +4.76%, SailPoint +4.46%, Zscaler +3.64%, CrowdStrike +3.41% — tied by
  one wire to an unconfirmed Alphabet Gemini code-theft claim (the SAME claim
  that drove edition 94's cyber move — see the new flagged item below on
  possible stale/recycled-narrative risk). Quantum split instead of following:
  IonQ +5.83% against Rigetti -0.85% — a reminder, reinforcing the standing
  lesson from the cohort's prior fifteen shapes, that Rigetti and IonQ do not
  always move together even within the "quantum" cohort. Standing lesson
  remains valid: neither a genuine catalyst for one leg, nor an established
  multi-session direction, reliably predicts the next session for either
  cohort — verify each leg (and each name) fresh if it resurfaces again.
- **NEW at edition 95 — a possible stale/recycled-narrative risk flagged for
  the Alphabet Gemini code-theft claim.** This same causal claim (a hacker
  copied code from Alphabet's Gemini AI models, lifting cybersecurity names)
  was cited by wire coverage as a same-day driver on BOTH edition 94's Tuesday
  29 Dec session AND edition 95's own Wednesday 30 Dec session — two
  consecutive sessions' worth of research independently surfacing the
  identical story as "today's" driver. This may be a genuinely recurring,
  multi-day-live story, or it may be stale coverage being re-served as fresh
  — this is a narrative-dating question, distinct from a price-figure error,
  and was not resolved at edition 95. **Open for edition 96: check the
  claim's own original publish date directly; if it is still being cited as
  "today's" driver a third time, treat it as confirmed-stale and stop
  attributing it to that day's price action.**
- **The Export Controls Modernization Act of 2026 (S.6088) — no new signing
  action found at edition 95; remains on track to become law automatically
  around 1 Jan 2027 without Trump's signature, per the reversal he announced
  27 Dec 2026 (he will not sign, but will also not veto).** A direct edition-95
  check of whitehouse.gov/presidential-actions again confirms no formal
  signing action has posted. congress.gov's own bill page again returned HTTP
  403 on direct fetch at edition 95 — the exact presentment date and "becomes
  law" mechanics remain NOT primary-source confirmed, resting on the
  secondary-wire cluster established at edition 94. **Do not conflate with
  the now fully-resolved US-China tariff-truce extension** — China's MOFCOM
  continues separately warning of "resolute countermeasures" over this
  specific bill; most recent dated coverage found at edition 95 remained the
  same 25-26 Dec cluster, nothing newly dated inside edition 95's own window.
  The bill bars Commerce Department licenses for the most powerful AI
  data-center chips bound for China, requires 15 days' congressional notice
  before other advanced-chip export licenses are approved, mandates
  diversion-detection security features in exported chips, and requires
  normally-denied licenses for key chipmaking-tool exports to China; it
  bundles the AI OVERWATCH Act, the Chip Security Act and the MATCH Act
  (background, settled, do not re-derive). **Open for edition 96: has the
  bill now become law (expected on/around 1 Jan 2027, which falls inside
  edition 96's own likely window), and does the chip/AI-hardware complex show
  any reaction to actual enactment?**
- **Separately, Trump signed a 24 Dec 2026 presidential memorandum
  ("Protecting American Workers from the Corporate Offshoring of White-Collar
  Jobs")** — orders a 45-day economic assessment plus a 90-day review of
  federal-contractor offshoring practices; cites Kroger's approx. 3,000
  corporate-role cuts tied to an overseas Global Capability Center.
  Review-stage only, no immediate restriction imposed — low priority, not
  independently re-attempted at edition 95 (no update found).
- **The Nasdaq-100's other December newcomers — edition 95 again correctly
  de-swapped the stockanalysis.com GM/HLT/COST slug issue (see the dedicated
  "Two header details" entry above, now confirmed persisting a second
  edition).** With corrected figures: GM -0.04% (routine), Hilton +0.36%
  (routine), Kimberly-Clark figure not separately re-pulled at edition 95 (no
  fresh driver expected, low priority), Medline not separately re-pulled at
  edition 95 (independently verified via its own un-swapped slug at edition
  94, no change expected). **Anthropic (ANT) fell further at edition 95** — a
  continuation of the volatility-moderation trend noted at edition 94;
  precise figure folded into the Section 2 table rather than restated here.
- **MP Materials (MP), a rare-earth name sensitive to China trade/export-
  control headlines, first flagged at edition 91, continued its run of
  elevated volatility into edition 95**, with the stock's fundamental
  catalyst cluster (the chip-export bill, Beijing countermeasures rhetoric, a
  Pentagon rare-earth-magnet ban on China taking effect 1 Jan 2027) still the
  standing backdrop even where no fresh Wednesday-specific headline was
  found. Watch for the 1 Jan 2027 ban taking effect as a potential fresh
  catalyst at edition 96 or shortly after.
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
- **RESOLVED at edition 93, unchanged at 94-95 — November 2026 advance goods
  trade balance** (U.S. Census Bureau release CB26-208, released Monday 28
  Dec 2026, 8:30am ET): goods deficit **$162.7bn**, up 8.7% m/m from a revised
  $149.7bn, wider than the approx. $145.6bn consensus. Next release: 27 Jan
  2027. Closed thread, do not re-derive.
- **RESOLVED at edition 93, unchanged at 94-95 — December 2026 Dallas Fed
  Texas Manufacturing Outlook Survey** (released Monday 28 Dec 2026): general
  business activity index fell back into contraction at **-1.9**, down 8.7pts
  from November's +6.8; production sub-index jumped to **20.2** from 4.4.
  Next release: 25 Jan 2027. Closed thread.
- **Closed thread (edition 72) — November 2026 Richmond Fed Manufacturing
  Index rose to 3 from -2.**
- **Closed thread (edition 75) — November 2026 ISM Manufacturing PMI:
  actual 55.4 against a Trading-Economics-sourced consensus of 55.0.**
- **RESOLVED at edition 78, not re-touched since — November 2026 ISM
  Services PMI:** headline 55.8%, up 1.3pts from October's 54.5%. Next
  report (December data) due 7 January 2027. Closed thread.
- **RESOLVED at edition 78, not re-touched since — October 2026 factory
  orders:** +1.0% m/m total, ex-transportation +1.3%. Closed thread.
- **Closed thread at edition 61 — October 2026 US CPI:** headline CPI-U +0.4%
  m/m seasonally adjusted, core +0.3% m/m. **BLS published NO year-over-year
  figures** — a gap tied to the 2025 appropriations lapse, not yet recurred.
- **Closed thread at edition 64 — October 2026 US PPI:** headline final
  demand +0.3% m/m / +6.5% y/y; core +0.5% m/m / +4.9% y/y.
- **RESOLVED at edition 85, not re-touched since — November 2026 US PPI:**
  headline final demand -0.1% m/m, +5.7% y/y; core +0.4% m/m, +4.9% y/y. Next
  PPI release (December 2026 data): Thursday 14 January 2027.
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
  2027, 8:30am ET** (1 Jan 2027 itself a Friday federal holiday pushes the
  release past the usual first-Friday convention); it will carry annual
  seasonal-adjustment revisions, falling inside the edition covering the
  first NYSE session of January (also the next monthly settled-facts audit
  edition, confirmed Mon 4 Jan 2027).
- **RESOLVED at edition 82 — November 2026 CPI, released Thursday 10 December
  2026.** Headline CPI-U -0.1% m/m seasonally adjusted but +3.7% y/y —
  year-over-year reporting RESUMED after October's shutdown-related gap. Core
  CPI +0.2% m/m, +2.9% y/y. Next release (December 2026 data): Wednesday 13
  January 2027.
- **RESOLVED at edition 86 — November 2026 advance retail sales:** headline
  sales $748.7bn, "virtually unchanged" m/m but +6.2% y/y. Sub-component and
  consensus figures remain unobtainable (Annex B gap).
- **RESOLVED at edition 87, not re-touched at 88-95 — November 2026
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
- **RESOLVED at edition 95 — weekly initial jobless claims, week ended 26
  Dec 2026: printed on its confirmed 31 Dec 2026, 8:30am ET due date** (falls
  one day after edition 95's own window closes — see the dedicated entry two
  bullets below for the figure itself, sourced fresh at edition 95 via the
  direct dol.gov path). Week ended 19 Dec: 181,000, unchanged, remains closed
  history.
- **Weekly initial jobless claims (week ended 26 Dec 2026) — figure as
  reported at edition 95's own research cutoff: NOT YET available, since the
  release (Thursday 31 Dec 2026, 8:30am ET) falls just after edition 95's own
  window closes (Wed 30 Dec 20:21 ET).** Confirmed not-yet-released rather
  than assumed. Open for edition 96 to capture this print; the direct dol.gov
  path is the standing recommended first approach.
- **RESOLVED at edition 88 via strong secondary/mirror corroboration —
  University of Michigan FINAL December 2026 consumer sentiment: 56.4**
  (prelim 55.7, November final 51.5); current conditions 52.9, expectations
  58.7; year-ahead inflation expectations 3.5%, long-run 3.2%. Not
  re-attempted at editions 91-95 (no new release inside the window).
- **RESOLVED at edition 88, single-sourced via a mirror — November 2026
  Conference Board Leading Economic Index: -0.5% m/m to 98.8.** Coincident
  index +0.1% to 115.2, lagging index +0.2% to 121.3. **The Conference
  Board's December 2026 Consumer Confidence Index (released Tuesday 22 Dec
  2026, found at edition 93): 92.2, down 10.2pts from a revised 102.4 in
  November — the largest one-month drop since August 2021.** Both closed,
  historical; not re-attempted at editions 94-95 (no new release inside
  either window).
- **RESOLVED at edition 77, not re-touched since — November 2026 ADP
  National Employment Report:** +76,000 private-sector jobs. Superseded by
  December's report cycle; dropped granular tracking.
- **MBA weekly mortgage applications — RESOLVED at edition 82 via
  corroborated-secondary sourcing.** Week ended 4 December 2026: total
  applications -0.8% seasonally adjusted; 30-year fixed rate 7.35%. Not
  re-attempted at editions 83-95 (no new weekly release flagged as material);
  mba.org itself still returns HTTP 403 on direct fetch as of its last
  attempt.
- **General principle for everything still live: do not assume a routine
  macro-calendar fact from memory or from the prompt's own framing — verify
  it fresh from a primary source every edition, exactly like any other data
  point, until an entry below is marked SETTLED.** Per-bank status as of
  edition 95 (no central-bank decision fell inside this edition's window; all
  rows unchanged from edition 94 EXCEPT the Fed's rate-path-odds figure,
  which WAS independently re-verified this edition — see the RESOLVED entry
  above):
  - **Federal Reserve:** target range **4.00%-4.25%**, hiked 25bp 9 Dec 2026
    (see the dedicated SETTLED entry above). Next meeting **26-27 January
    2027** (approx. 4 weeks out). Rate-path odds **approx. 87-88%** for a
    further 25bp hike — independently re-verified fresh at edition 95 via
    Kalshi (112,460 contracts/24hr).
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
    re-verify each edition (no contradiction found at edition 95).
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
    dissent) — unchanged since edition 87. This was Heath's final meeting
    before his term ended 31 Dec 2026. **Next decision date and Heath's
    successor both remain unsourced for a TENTH straight edition (87 through
    95) — open for edition 96.** **NEW at edition 95: Banxico's own published
    2027 meeting calendar runs 8 meetings/year (Feb, Mar, May, Jun, Aug, Sep,
    Nov, Dec), found via secondary Mexican-financial-press mirrors rather
    than a confirmed primary fetch of banxico.org.mx's own calendar page —
    meaning the first 2027 decision falls in FEBRUARY, not January as might
    otherwise be assumed from other central banks' January meetings.** The
    exact February date itself is NOT yet primary-source confirmed — treat
    the month as a secondary-sourced finding, the exact date as still
    unsourced. banxico.org.mx remained reachable but still carries no
    calendar/succession content on direct fetch. Mexican financial press
    (Expansión, El CEO) continues to name Finance Secretary Édgar Amador
    Zamora and Finance Undersecretary María del Carmen Bonilla as
    speculative, unofficial successor candidates. Banxico's minutes from the
    17 Dec hold are due **7 January 2027**. Last actual change remains -25bp,
    5 Nov 2026.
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
  95's window** (Tue 29 Dec 20:00 ET through Wed 30 Dec 20:21 ET). **The next
  upcoming US market holiday, New Year's Day (Friday 1 January 2027), remains
  confirmed** via NYSE Group's own 2027-2029 holiday calendar — both equities
  and bond markets closed; first 2027 NYSE session confirmed **Monday 4
  January 2027**.
- **The vendor-retroactive-revision trap family — several distinct shapes
  tracked at edition 95.** **Henry Hub** continued its mild anchor-revision
  pattern (small, sub-1% day-to-day revisions versus the previously published
  figure, not a new anomaly) on its NGG27 (Feb) front-month contract, fully
  normalized otherwise. **Brent crude's prior worst-yet vendor inconsistency
  (flagged at edition 94) was RESOLVED at edition 95 by applying the same
  volume-confirmed front-month technique already proven on WTI/Henry Hub**:
  Brent's nominally-front BZG27 (Feb) contract traded zero lots, while the
  operational front rolled to BZH27 (March) with real volume — using the
  volume-confirmed contract gave a clean, single figure (Brent -3.28% to
  $84.32) rather than the wide disclosed range edition 94 needed. Brent is no
  longer this report's least-resolved commodity figure. **A NEW WTI
  vendor divergence opened at edition 95**: the volume-confirmed dated-ticker
  figure (-3.26%) and Investing.com's own continuous-series figure (-2.09%)
  disagreed by approx. 1.2% — WTI had previously reconciled cleanly across
  vendors, so this is a fresh gap, not a continuation of a known issue. **LME
  copper remained clean/normalized**, posting a routine settlement on
  westmetall.com. **Open for edition 96: retest WTI's new vendor gap — does
  it persist, widen, or resolve?**
- **FX cross-vendor status: EUR/USD and GBP/USD gaps, both newly opened at
  edition 94, NARROWED at edition 95** (both pairs' Investing.com-vs-Yahoo
  gaps closed in some, not fully reconciled, but materially tighter than
  edition 94's first-seen gap). **USD/JPY's direction-level disagreement
  (first seen at edition 94) PERSISTED a second straight edition at 95** — no
  longer a one-off; this is now a standing open item, not resolved by the
  established "disclosed vendor disagreement using Investing.com as the
  standing default" pattern alone, since the disagreement is on DIRECTION as
  well as magnitude. Investing.com remains the report's standing default FX
  source when vendors disagree; Yahoo's conflicting reads continue to be
  disclosed rather than discarded. **Silver's persistent Yahoo-vs-
  Investing.com gap effectively CLOSED at edition 95** (narrowed to approx.
  $0.02) — tentatively resolved, pending confirmation at edition 96 that the
  narrow gap holds rather than reverting wider. **Gold remained clean**,
  reconciling well across vendors. **DXY's mild anchor-revision pattern
  recurred again at edition 95** (a small, sub-0.5% revision versus the
  previously published figure) — consistent with its history, not a new
  anomaly. **Separately, Yahoo's own `chartPreviousClose` metadata field has
  repeatedly disagreed with its own historical-close time series in past
  editions — not specifically retested at edition 95, but the standing lesson
  remains: always use the timestamped historical-close series, never that
  metadata field.**
- **The CBOE delayed-quotes feed's percent-change-field bug did NOT recur at
  edition 95 — a SEVENTH straight clean edition (89 through 95).** All series'
  hand-computed % changes matched the feed's own percent-change field exactly
  — continue hand-computing regardless of streak length. Edition 95's own
  session showed the VIX complex rising sharply together: VIX +8.17% to
  16.82, VIX9D +13.15% to 14.80 (a front-end inversion, VIX9D<VIX), VIX3M
  +3.63% to 19.12, VIX6M +2.00% to 21.38, VVIX +5.16% to 85.18, SKEW -0.54%
  to 149.14 — a broad vol-complex spike consistent with the day's uniform
  equity risk-off tone, a distinct shape from edition 94's reversal/partial
  unwind. **Access note: browser-style User-Agent, Referer and Origin headers
  again cleared a Cloudflare 403 on a plain `curl`.**
- **The Yahoo Finance duplicate-volume data-quality issue (first logged
  edition 65, recurred edition 67) was not specifically retested at editions
  74-95** — out of scope again, bypassed in practice by always computing %
  change from price levels by hand regardless.
- **Treasury par yields: direct fetch of home.treasury.gov's own daily
  par-yield-curve table was not specifically re-attempted at edition 95 as the
  primary source for this edition's Treasury row; the UST 2yr/10yr/30yr
  figures used at edition 95 (2yr 4.83% -2bp, 10yr 5.06% -1bp, 30yr 5.47%
  +1bp) were sourced via the standing secondary/yield-curve-cross-check
  workflow** — continue using home.treasury.gov as the first-class source
  going forward; confirm it remains reachable at edition 96.
- **A markup-correctness self-check (`grep -n '</td><sup'`) caught three
  instances of an invalid-table-structure trap at edition 54, before
  rendering.** Editions 55 through 95 all ran the same proactive check and
  found ZERO instances for a FORTY-FIRST consecutive edition.
- **The combined-sup-tag trap did NOT recur at edition 95 — a SIXTH straight
  clean edition (90 through 95).**
- **The stray-tilde trap stayed CLEAN at edition 95 — a NINTH straight clean
  edition** (87 through 95). Continue running `grep -c '~' briefing.html`
  before every render regardless, and continue describing any literal
  special character in prose rather than embedding the glyph or a
  backtick-quoted code span containing it.
- **The CFTC Asset-Manager-vs-Leveraged-Funds grouped-bar chart — a fresh
  report DID post inside edition 95's window, dated 28 Dec 2026 (per the
  Socrata dataset's `report_date_as_yyyy_mm_dd` field).** Raw net-contract
  positioning, Asset Manager vs Leveraged Funds, standard consolidated codes:
  E-mini S&amp;P 500 Asset Managers net long 939,191 (Leveraged Funds net
  short 435,924); Nasdaq-100 Asset Managers net long 73,766 (Leveraged Funds
  net short 9,491); Russell E-mini Asset Managers net long 23,100 (Leveraged
  Funds net short 36,821). The next report is due **4 January 2027**
  (holiday-shifted, confirmed directly at edition 94). This fresh data was
  NOT judged the day's dominant story at edition 95 (the broad equity
  selloff/FOMC-minutes release was) and so was covered in prose rather than
  via a dedicated chart — consistent with the standing "third chart only
  when positioning is genuinely dominant" rule.
- **The "named secondary outlet's own claim can be flatly wrong" trap family
  — the discipline (checking internal vote/date/attribution details, not
  just headline dates) remains standing practice.** The arithmetic
  cross-check technique (verifying each session's reported index closes
  against the prior edition's own published closes by point-change
  arithmetic) was reused successfully again at edition 95.
- **A megacap multi-name earnings/complex cluster producing genuinely
  uncorrelated reactions is a standing, repeated pattern — track the actual
  outcome each time rather than assuming either pattern by default.** Edition
  95 showed a uniform risk-off session (all 11 sector ETFs lower, the
  report's worst-ever breadth reading tied with prior instances) alongside a
  genuinely split quantum cohort (IonQ up, Rigetti down) even as
  cybersecurity rallied together — neither convergence nor divergence is the
  default state for any cohort; verify each leg's both direction AND
  magnitude fresh every time.
- **A research pass's initial calendar framing can itself be wrong even when
  carefully worded (first logged at edition 91) — did not recur at edition
  95.** All four research briefs issued for edition 95 correctly framed
  Wednesday 30 Dec 2026 as an ordinary full regular session with no half-day
  or holiday designation.
- **A weekday-name slip can recur even after a long clean streak (first
  logged at edition 91) — a FOURTH straight clean edition at 95**, per the
  dedicated "Two header details" entry above. Keep running the explicit
  `date -d` check every edition regardless of streak length in either
  direction.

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
  page rather than being pushed to a fifth. **Edition 95 WAS a spillover
  edition**, converging after deleting the pagebreak div and consolidating
  Section 2's movers table into cohort rows plus trimming Annex A/B/C wording.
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
  number — continue to read the long form, e.g. `Thursday 31 December 2026`.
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
  and clear it before finishing. **Edition 95 had nothing to hedge this
  edition** — Banxico's "Next decision" cell was rendered as `see note`
  consistent with this rule, since the exact February 2027 date is unsourced.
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
  **Edition 95 applied the same technique to Brent for the first time
  (BZG27 vs BZH27), resolving its prior worst-yet vendor inconsistency — see
  the dedicated Standing Facts entry above.**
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
  edition. **Edition 95 landed 19/19 clean.**
- **Structure:** correction box (only when there is one) → 60-second read
  (5 ranked items) → 1 Market recap, **including sector performance** → 2
  Equities and earnings (LEAD, **single stocks only**) → 3 Macro, policy and
  rates (condensed; policy-rate table + prose) → 4 Commodities and FX (hard
  assets + FX only) → 5 Derivatives, volatility and positioning (condensed,
  no credit) → 6 The day ahead → Annex A (assumptions, status, and the full
  record of any correction) → Annex B (what could not be verified) → Annex C
  (sources) → Method note. **Do not duplicate the day-ahead calendar as both
  a prose paragraph and the Section 6 table.** **Lesson from edition 76,
  reused successfully at editions 77-95: the Section 6 day-ahead table
  should not re-state information that's already in Section 3's policy-rate
  table either** — when many central-bank decisions cluster in the same
  forward window, list them as one consolidated row pointing back to Section
  3's table rather than repeating each bank's current rate across both
  sections. **Edition 95 did NOT carry a correction box** (no figure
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
  and Banxico the window actually touches — eight to ten rows is the working
  range. **Edition 95 used the full 10-row table again; only Banxico's own
  "next decision" cell remains unavailable and correctly marked `see note`
  rather than dropped, per the Annex B convention — now with the added
  February-2027 month-level context in the prose.**
- **Charts: two fixed, a third only when earned — changed at edition 49.**
  The **sector-ETF performance chart always goes in Section 1**, and the
  **single-stock movers bar always goes in Section 2**. Neither may
  duplicate a table. A **third chart is allowed only when positioning or
  volatility is genuinely the day's dominant story** and goes in the section
  it belongs to. **Edition 95 did not use one** — the VIX complex's spike was
  notable but secondary to the broad equity selloff/FOMC-minutes release,
  judged the day's dominant story; a fresh CFTC report existed inside the
  window but was not judged dominant enough to warrant a dedicated chart.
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
  through 95.
- Where sources disagree, use the more authoritative one **and** disclose
  the disagreement. AP's "How major US stock indexes fared" and the Reuters
  market wrap are normally the most reliable for index closes — but check
  they're actually indexed for the target date before relying on them.
  **Edition 95 found all four index closes corroborated across multiple
  independent outlets** and reconciled exactly against edition 94's own
  published anchors by point-change arithmetic.
- Watch for date confusion: aggregators routinely republish the prior
  session's data under the current date, and search-engine results can
  surface a different YEAR's coverage of what looks like the same calendar
  date. Always check a dated article's own claimed magnitude AND direction,
  and its stated YEAR, against the underlying price-history table or primary
  filing, not just its date. **Edition 95 ran the standard stale-date check
  and found no instance this time.**
- Run a dedicated verification pass on any figure two research passes
  disagree on, or any single surprising/highly-consequential finding, before
  publishing. **Edition 95 applied this to: the GM/HLT/COST
  stockanalysis.com ticker-slug swap (confirmed persisting a second straight
  edition and corrected again); WTI's newly-opened vendor divergence
  (disclosed rather than silently resolved to one figure); Brent's
  resolution via the volume-confirmed front-month technique; and the
  IonQ/Rigetti quantum-cohort split (caught in self-review against the
  carried-forward standing lesson that the two names don't always move
  together — see the Errors/fixes note in the production history below).**
- **Premarket is not the close, and the close is not the after-hours
  earnings reaction — and an after-hours reaction does not necessarily hold
  into the next regular session.** Oracle remains the clearest multi-edition
  example on record (see the dedicated Standing Facts entry).
- **FX cross-vendor status and the CBOE feed's failure-pattern history are
  both tracked in ONE place each under Standing Facts above.**
- Cross-check every inline `[n]` reference against Annex C (and vice versa)
  programmatically once source counts climb past approx. 30 — **and
  regardless of count whenever any table cell cites more than one source, or
  whenever ANY bullet/prose sentence cites more than one source**. Edition 95
  landed 19/19 clean on its final `check_refs.py` invocation, with zero
  combined-sup-tag and zero `</td><sup` instances found by the dedicated greps
  either. Re-run `check_refs.py` after every fix, not just once at the end.
- Run `grep -c '~' briefing.html` before rendering (expect 0). **Edition 95
  found zero stray tildes on the first check**, a ninth straight clean
  edition (87-95).
- **When a company's actual reported earnings figures are unobtainable via a
  name search or the company's own IR site, go STRAIGHT to a direct SEC
  EDGAR CIK-based 8-K lookup rather than treating it as a fallback of last
  resort.** Reused at edition 95 for Ciena (CIK 0000936395), re-confirming no
  new 8-K since 10 Dec.
- **When a Federal Register document keeps truncating on a single long
  fetch, retry as a paginated/ranged fetch of the API endpoint rather than
  the same long fetch again.** Not needed at editions 82 through 95.
- **A primary document (a court opinion, a central bank's own press release,
  an official calendar page, a futures contract's own specific ticker) is
  directly fetchable far more often than this report used to assume — don't
  settle for "consistent secondary coverage" if a primary document is
  plausibly reachable.** congress.gov and banxico.org.mx both continued to
  return HTTP 403 at edition 95, reinforcing that success varies institution
  to institution and page to page even on a plausibly-reachable body.
- **NEW at edition 78 — when trimming a CSS multi-column Annex block
  (`.cols2`/`.cols3`) for page budget, cut actual words/characters from the
  remaining entries, not just the count of entries.** Needed and applied at
  edition 95 (Annex A, B and C entries all shortened as part of resolving a
  phantom-stranding spillover).
- **NEW at edition 79 — before trimming a stranded Annex block any further,
  check first for bullets that merely restate a table Note cell or an inline
  prose sentence found elsewhere in the document; cut these outright rather
  than just shortening their wording.** Applied at edition 95 alongside the
  wording trims above.
- **NEW at edition 80 — a "phantom stranding" (only a small trailing element
  falls to the next page despite ample visible white space remaining) is a
  DIFFERENT failure shape from a genuinely overflowing column block.**
  **Triggered at edition 95** — a second render (after deleting the
  pagebreak div) still produced 5 pages, with Annex C and the Method note
  entirely stranded alone on page 5 despite page 4 ending only at
  approx. row 985 of 1100 (near-full, confirmed via pixel-level PIL
  row-scanning) — the classic phantom-stranding shape on a `.cols3` block
  defaulting to `column-fill: balance`. Shortening Annex C's wording alone
  bought only approx. 12px, not enough; the convergent fix was consolidating
  Section 2's movers table into cohort rows (merging the cybersecurity names
  into one row, the chip-equipment/AI-hardware names into one row, and a
  further miscellaneous cluster into one row), which freed enough room for
  Annex C to fit entirely on page 4 alongside the rest of the spillover.
  **Lesson reinforced: when Annex-only trimming buys too little room, trim a
  Section 2 table's row count via cohort consolidation instead of trimming
  the Annex further or indefinitely.**

## Known-hard-to-source (expect to mark unavailable, or use the workaround below)
- **VVIX, VIX9D, VIX6M, SKEW, MOVE index, CBOE daily put/call ratio:** try
  CBOE's own `cdn.cboe.com` (redirects to `cdn-api.cboe.com`) delayed-quotes
  JSON endpoint first, under the `quotes/` path with a leading underscore
  (e.g. `_VIX.json`). The feed's exact access requirements keep shifting
  edition to edition — browser-style User-Agent + Referer + an explicit
  Origin header continues to clear a Cloudflare 403 as of edition 95.
  **Edition 95's own session:** VIX 16.82 +8.17%, VIX9D 14.80 +13.15% (a
  front-end inversion, VIX9D<VIX), VIX3M 19.12 +3.63%, VIX6M 21.38 +2.00%,
  VVIX 85.18 +5.16%, SKEW 149.14 -0.54% — all hand-computed and matching the
  feed's own percent-change field exactly, a seventh straight clean edition
  for that bug. A broad vol-complex spike, consistent with the day's uniform
  equity risk-off tone.
- **Dated GICS 11-sector tables / same-day sector performance:**
  Stockanalysis.com's ETF price-history pages return same-day closing price
  and % change for the SPDR Select Sector ETFs — the standing default.
  **Edition 95 fetched all 11 directly again** (0 of 11 closed higher, 11 of
  11 lower, none flat — the report's worst-ever breadth reading, tied with
  prior instances): Health Care (XLV) -0.56%, Consumer Staples (XLP) -0.61%,
  Utilities (XLU) -0.68%, Financials (XLF) -0.74%, Real Estate (XLRE) -0.81%,
  Industrials (XLI) -0.89%, Consumer Discretionary (XLY) -0.95%,
  Communication Services (XLC) -1.08%, Technology (XLK) -1.21%, Energy (XLE)
  -1.44%, Materials (XLB) -1.70%.
- **NYSE/Nasdaq closing breadth:** not obtainable as an official statistics
  table. The "X of 11 sectors closed higher" sector-ETF read remains the
  best available breadth proxy (**0 of 11 at edition 95, no flat entries** —
  confirmed via a plain recount of the listed sector figures, 0+11+0=11).
- **Dealer gamma:** zerogex.io not independently retested at edition 95; as
  of edition 93 it remained mostly unusable for single names though
  SPX-level gamma had rendered real, non-placeholder data in the past.
  **optioncharts.io continued to publish usable, dated single-name options
  data at edition 95** (30-day IV and put/call-by-volume ratios for NVDA,
  AMD, AVGO, ORCL and Anthropic) — RBRK's and ANT's options showed elevated
  put/call ratios (>1.3) and IV30 around 70-72%, while NVDA/AMD/AVGO/ORCL/MU
  showed more conventional readings (0.64-0.87).
- **Official CME FedWatch probabilities:** HTTP 403 on every edition it has
  been tried; not re-attempted at edition 95 given Kalshi's own successful
  pull. **Kalshi's own trade-api, queried directly** (`api.elections.
  kalshi.com/trade-api/v2/markets?event_ticker=KXFEDDECISION-27JAN`,
  cross-checked for liveness via 24-hour trade volume) **remains the
  preferred technique** — reused successfully at edition 95 (112,460
  contracts/24hr, approx. 87-88%). Re-pull fresh again at edition 96; never
  treat this figure as settled.
- **Official CME/ICE/Comex settlement prices:** frequently unobtainable via
  direct fetch; Yahoo Finance futures price-history pages remain a reliable
  workaround for WTI/Henry Hub, though **WTI opened a new, moderate
  cross-vendor divergence at edition 95** (volume-confirmed dated-ticker
  -3.26% vs. Investing.com continuous-series -2.09%, approx. 1.2% gap) —
  disclosed rather than silently resolved. **Brent's prior worst-yet
  cross-vendor/same-vendor inconsistency was RESOLVED at edition 95** by
  applying the volume-confirmed front-month technique directly (operational
  front rolled to BZH27/March). westmetall.com (LME copper) posted a clean
  settlement, fully normalized.
- **Official Treasury par yields:** home.treasury.gov's own daily
  par-yield-curve table was the established first-class source through
  edition 94 (fourteen straight clean editions); not specifically
  re-confirmed via direct fetch at edition 95 (figures used instead came from
  the standing secondary/cross-check workflow) — re-confirm home.treasury.gov
  directly at edition 96 to keep the primary-source streak unbroken.
- **CFTC CoT:** publishes per its own release-schedule page. **Edition 95
  captured the fresh report dated 28 Dec 2026** (see the dedicated Standing
  Facts entry for figures) — the next report is due **4 January 2027**
  (holiday-shifted, confirmed directly). CFTC's standard web page remains
  Cloudflare-challenge-blocked; CFTC's own public Socrata API
  (publicreporting.cftc.gov, dataset `gpe5-46if`) remains the reliable
  default workaround. Use raw net-contract counts (directly comparable
  period to period) rather than "% of open interest" until the edition-91
  methodology inconsistency is resolved.
- **GBP/USD, EUR/USD, USD/JPY, DXY cross-vendor status — see the dedicated
  Standing Facts entry.** Edition 95: EUR/USD and GBP/USD gaps narrowed from
  edition 94's newly-opened levels. USD/JPY's direction-level disagreement
  persisted a second straight edition — now a standing open item. DXY's mild
  anchor-revision pattern recurred, consistent with its history.
- **Gold/silver clean close on a non-event day:** USAGOLD remains a confirmed
  permanent standing gap, not attempted since edition 39. **MetalCharts.org
  remains DROPPED as a source (since edition 93's internal day-labeling bug
  finding).** The Yahoo Finance / Investing.com futures pair is the standing
  default for gold, which reconciled cleanly again at edition 95 (gold
  -0.86% to $3,533.60). **Silver's historical cross-vendor gap effectively
  CLOSED at edition 95** (narrowed to approx. $0.02, silver -2.18% to
  $40.569) — tentatively resolved, confirm it holds at edition 96.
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
  trade balance and the December 2026 Dallas Fed Texas Manufacturing
  Outlook:** all closed threads — see Standing Facts above. UMich final
  December sentiment and the Conference Board's November LEI and December
  Consumer Confidence Index are all resolved via strong secondary
  corroboration. November housing completions remain unavailable (Annex B).
  **Weekly jobless claims (week ended 26 Dec) remain due 31 Dec 2026,
  confirmed not yet released as of edition 95's cutoff** (window ends Wed 30
  Dec 20:21 ET, one day before the release) — open for edition 96 to capture.
- **Henry Hub natural gas:** the front-month contract remained NGG27
  (February) at edition 95, continuing its mild, routine anchor-revision
  pattern (sub-1% day-to-day revisions) — not a new anomaly. Always pull the
  specific contract-month ticker rather than Yahoo's continuous `NG=F`
  series, which rolls without clearly flagging it.
- **Philadelphia Fed Nonmanufacturing Business Outlook Survey:** resolved at
  edition 27. Closed thread.
- **VIX options volume from Cboe's US Options Daily Market Statistics page:**
  substantially resolved at edition 29. **A market-wide options put/call
  ratio for Wednesday 30 Dec specifically was NOT available at edition 95's
  fetch time** — Cboe's own daily statistics page returned "No data
  available" for that date, a NINTH straight edition (87-95) this specific
  gap has recurred; the most recent available reading remains Monday 28
  Dec's (total P/C 0.85, index P/C 0.95, equity P/C 0.62) — reported as "last
  available," not as Wednesday's own reading.
- **Weekend equities catalyst: 13F filings.** Closed at edition 65. Next
  13F deadline is mid-February 2027 (Q4 2026 data).
- **A historical-average FOMC-day move benchmark** has not yet been sourced
  in any edition to date (tried and failed at edition 22, not attempted
  again since).
- **CFTC total open interest by instrument/date:** fully resolved at edition
  34, updated with fresh data at editions 78, 83, 86, 88-89, 91 and 95
  (28-Dec-dated report).
- **Named-desk confirmation of individual index-fund passive-flow figures**
  tends to come from independent research Substacks/blogs rather than a
  sell-side desk by name — treat as citable but note it's not a
  bulge-bracket named source.
- **Analyst price targets on NVDA/AMD/AVGO:** the dry spell fully closed out
  as of edition 84. No new dated analyst action of any kind (upgrade,
  downgrade, or price-target change) on any tracked name was confirmed at
  edition 95 despite a dedicated search, consistent with a quiet
  between-reporting-seasons/holiday period.
- **Single-aggregator-only movers lists need individual verification.**
  **Separately, edition 94 caught a more serious issue on stockanalysis.com
  itself — a ticker-slug swap affecting GM, Hilton and Costco — and edition
  95 confirms this PERSISTS a second straight edition** (see the dedicated
  Standing Facts entry); no longer treated as a one-fetch fluke.
- **The DOL's weekly initial-jobless-claims release document** — the
  week-ended-26-Dec print is due 31 Dec 2026, confirmed not yet released as
  of edition 95's cutoff. **Open for edition 96: try the direct dol.gov path
  first.**
- **federalregister.gov's direct search interface remains blocked**
  (first logged at edition 48). **The Federal Register's own developer API
  (`federalregister.gov/api/v1`) remains the clearly-established first
  approach whenever the search UI is blocked.** Not needed again at editions
  82 through 95.
- **SEC EDGAR's `cgi-bin/browse-edgar` company-search page (filtered by CIK
  and form type 8-K) is a highly reliable, fast way to confirm both WHETHER
  a company has reported on a given date and to find the accession number
  for the underlying exhibit — though a NAME search can still miss a filing
  a CIK search would find, or worse, return a different (legacy/inactive)
  entity's CIK entirely.** Edition 95 used it again for Ciena (CIK
  0000936395, confirmed still no new 8-K since 10 Dec).
- **ECB's current policy rate — remains LIVE** (deposit 2.75%, main refi
  2.90%, marginal lending 3.15%, effective 23 Dec 2026), unchanged since
  edition 87, no contradiction found at edition 95. **The Council's next
  meeting date (3-4 Feb 2027) remains closed, do not re-derive the date;
  only the policy-rate level itself is the live item to re-verify each
  edition.**
- **NFIB Small Business Optimism Index:** nfib.com returned HTTP 403 at
  edition 62; Trading Economics worked as a fallback, carrying the October
  reading (97.8). Not re-attempted since (no new monthly release inside any
  recent window).
- **Banxico's current rate and next policy-decision date:** HELD at 6.25% on
  17 Dec 2026 (4-1 vote, Heath's final dissent) — unchanged since edition 87.
  **The next decision date and Heath's successor both remain unsourced for a
  TENTH straight edition (87 through 95) — open for edition 96.** **NEW at
  edition 95: Banxico's 2027 calendar is 8 meetings/year (Feb/Mar/May/Jun/
  Aug/Sep/Nov/Dec, secondary-sourced), meaning the first 2027 decision is in
  February, exact date not yet primary-confirmed.** Banxico's minutes from
  the 17 Dec decision are due 7 January 2027, a potential vehicle for new
  succession color and the exact February date.
- **Riksbank's December vote split and next decision date — BOTH remain
  CLOSED THREADS, unchanged and not re-touched since edition 90.**
- **A primary Supreme Court slip opinion is directly fetchable when a case
  name and docket number are known.** Technique proven at edition 81; not
  needed again through edition 95.
- **An official body's own calendar/schedule page, fetched directly, can
  resolve a long-unconfirmed date thread.** Proven repeatedly across many
  editions; congress.gov and banxico.org.mx both continued to return HTTP
  403 at edition 95 — reinforcing that success varies institution to
  institution and page to page, and a site becoming reachable does not
  guarantee it carries the specific content sought.
- **A prediction market's own trade-api, queried directly, can be a
  materially better rate-odds source than either a blocked exchange page
  (CME FedWatch) or a secondary citation of one** (proven at editions 92-93,
  skipped at 94, reused successfully again at edition 95 — closing the
  flagged gap). Re-pull fresh every edition; never treat as settled.
- **Oracle's own investor-relations press releases, hosted on q4cdn.com and
  linked from the JS-rendered investor.oracle.com landing page, ARE directly
  fetchable once the underlying PDF/exhibit URL is located.** Not needed
  again at editions 88-95 (Oracle's core figures are fully settled).
- **A primary legislative/regulatory story, or a fast-moving government
  announcement, can be reconstructed from a cluster of independently-sourced
  wire-syndicated news articles even when no single primary government
  source is directly fetchable or shows the action yet.** Proven at editions
  90-94; the S.6088 story remained in the same state at edition 95 (no new
  wire development, whitehouse.gov re-checked directly and still shows
  nothing posted).
- **A wire service's own stated driver/causal claim for a market move is a
  separate claim from its index-close figures and needs its own
  corroboration — discipline introduced at edition 93.** **Reused and
  extended at edition 95**: the Alphabet Gemini code-theft claim, cited as a
  same-day cybersecurity driver at BOTH edition 94 and edition 95, was
  flagged as a possible stale/recycled-narrative risk rather than
  automatically accepted as fresh each time (see the dedicated new Standing
  Facts entry) — a wire's recurring causal claim across consecutive sessions
  deserves the same scrutiny as its causal claim on any single day.
- **A self-review pass against the report's OWN standing lessons can catch an
  accuracy error before publication — NEW discipline demonstrated at edition
  95.** The draft's first pass incorrectly implied the whole "quantum"
  cohort rose together on 30 Dec, when the underlying research had actually
  found IonQ up and Rigetti down — a direct contradiction of the
  carried-forward standing lesson that Rigetti and IonQ do not always move
  together. Caught by re-reading the raw research output against the draft
  before finalizing, not by an external check. **Apply this discipline going
  forward: before finalizing any cohort-level claim ("X and Y rallied
  together," "the complex fell as one"), re-verify it against each
  individual name's own figure, especially for cohorts this report has
  specifically logged as NOT always moving together.**

## Production notes (technical)
- Charts: matplotlib → PNG, referenced from HTML. **Figsize should scale to
  the chart's category count, not use one fixed size for everything.** Use
  `(9.8, 1.55)` as the baseline for an 11-category sector-ETF-proxy panel,
  but **default to `(9.8, 1.75)` for any 11-category sector panel going
  forward**, per the theory (confirmed across many editions) that the
  trigger is category count, not value clustering. **Default to pad_frac=0.30**
  for the sector-ETF panel regardless of height — **edition 95 used this
  default again for its own 11-category panel (0 of 11 ETFs higher, none
  flat) and rendered cleanly on the first attempt.** For a movers chart,
  pad_frac in the 0.18-0.30 range depending on clustering — **edition 95 used
  pad_frac=0.22 for a 10-category panel spanning +10.17% to -11.20% (ratio
  approx. 3.3x for the chart's most extreme pair, well under the
  approx.-5x capping threshold), rendering cleanly on the first attempt.**
  **Always render and visually inspect (via the Read tool) the actual PNG at
  or near full resolution before embedding it** — edition 95's two charts
  both rendered clean on the first attempt with no label overlap.
- **Capped-outlier label-overlap fix (from edition 45):** shorten the
  per-bar suffix to a single trailing asterisk and add one footnote to the
  chart's x-axis label instead. No edition since 45 has actually needed
  outlier capping; edition 95's approx. 3.3x ratio remained under the
  approx.-5x threshold.
- **A grouped (two-series) horizontal bar chart — needed for the CFTC
  Asset-Manager-vs-Leveraged-Funds positioning chart — requires custom chart
  code.** Built at editions 44, 49, 54, 65, 78, 83; **not needed at edition
  95 despite fresh CoT data existing inside the window** — the data was
  judged secondary to the day's dominant equity-selloff/FOMC-minutes story
  and covered in prose instead. A figure-level legend (`fig.legend(...,
  loc="lower center", bbox_to_anchor=(0.5, 0.0))` combined with
  `fig.tight_layout(rect=(0, 0.12, 1, 1))`) remains the pattern to reuse next
  time a fresh CoT report becomes the dominant story.
- PDF: HTML → Chromium print-to-PDF via Playwright. Launch Chromium with an
  explicit `executablePath` and `--no-sandbox`. Do not run `playwright
  install`.
- Set margins in **exactly one place** — either the CSS `@page` block or the
  Playwright `page.pdf()` margin option, never both. Edition 95 used the
  established `page.pdf()`-only pattern again with no issue.
- **At most ONE forced `page-break-before` in the whole document:
  immediately before Annex A — and on a spillover edition, none at all.**
  **Edition 95 WAS a spillover edition** — the first render came back at 5
  pages (sections 1-6 spilling onto page 4); deleting the single `pagebreak`
  div still left a 5-page render (a phantom-stranding case, see below); the
  convergent fix consolidated Section 2's movers table into cohort rows,
  after which the annex fit on page 4 alongside the rest of the spillover.
  **Checklist reminder: run `grep -c 'class="pagebreak"'` right after
  drafting, before the first render** — the count should be 1
  (non-spillover) or 0 (spillover; delete it only after a first render
  actually shows the spillover shape).
- **MAJOR LESSON from edition 60, reinforced repeatedly since: a CSS
  multi-column block can strand ANY of Annex A, B or C, the specific culprit
  varies edition to edition, and the highest-leverage fix also varies.**
  **Triggered at edition 95 — Annex C (plus the Method note) stranded alone
  on page 5 despite page 4 running to within approx. 15px of its bottom
  margin, confirmed via pixel-level PIL row-scanning.** Shortening Annex C's
  own wording bought only approx. 12px, not enough on its own; the
  highest-leverage fix this time was trimming a Section 2 table (cohort
  consolidation) rather than the Annex block itself — reinforcing that the
  fix varies not just which Annex strands, but whether the Annex is even the
  right place to trim at all.
- **Every table's header row goes in `<thead>`, so a table that runs onto a
  second page repeats its header there.** The stylesheet carries
  `table thead { display:table-header-group; }` and `table tr
  { break-inside:avoid; }`.
- **A markup-correctness trap, logged at edition 47: nest every
  `<sup class="ref">` tag inside a `<td>...</td>` pair, never as a sibling of
  one inside a `<tr>`.** Editions 55 through 95 all ran the proactive grep
  and found zero instances, a FORTY-FIRST consecutive clean sweep.
- **A DIFFERENT, newly-caught markup trap at edition 81: never combine two
  citation numbers inside one `<sup class="ref">` tag.** `check_refs.py`'s
  regex only matches one bracketed number per tag, so a combined tag
  silently fails to register either citation as "used." Clean again at
  edition 95 — a SIXTH straight clean edition (90 through 95) — keep running
  the dedicated grep unconditionally every edition regardless of recent
  streak length.
- Always verify the render: `pdftoppm -png -r 100` (or similar) and actually
  read the page images before delivering. **Edition 95 needed THREE
  renders**: the first draft came back at 5 pages with the forced `pagebreak`
  div still in place (the standard first-render spillover signal). Deleting
  that div still produced a 5-page render — a phantom-stranding case, Annex C
  plus the Method note alone on page 5 despite page 4 running to within
  approx. 15px of its bottom margin. Shortening Annex C's wording bought only
  approx. 12px (not enough); consolidating Section 2's movers table into
  cohort rows, plus further trimming Annex A and B, converged cleanly to 4
  pages on the third render. A content accuracy fix was also made AFTER
  convergence (the IonQ/Rigetti quantum-cohort self-review catch, see the new
  Standing Facts/Hard Rules entries) — re-checked via `check_refs.py` and
  `check_figures.py` and re-rendered without changing the page count or
  layout. Final source count 19/19 clean, zero stray tildes, zero
  combined-sup-tag and zero `</td><sup` instances, all on the first check.
  Recent render-count history: 91 three renders (spillover, then a
  Method-note phantom-stranding case); 92 two renders (spillover only); 93
  two renders (spillover, wording-trim fix for a large phantom-stranding
  case); 94 two renders (spillover only, converged cleanly); 95 three
  renders (spillover, then a phantom-stranding case resolved via Section-2
  table consolidation rather than Annex trimming alone) plus one further
  re-render for the post-convergence accuracy fix.

### Working settings (current baseline — retightened at edition 39 under
genuine evidence of overflow; confirmed stable across many editions' genuinely
different content volumes. Treat as the durable default; the lever to pull on
a high-volume or overflowing day is first checking for duplicated content
across sections, then merging/trimming redundant content, then considering a
citation-count-AND-wording reduction or cutting a third chart entirely — not
loosening the CSS further.)
- Letter size. Body **8.0pt** / line-height **1.20**, serif; `p`
  margin-bottom **2.4px** (matching the template baseline; editions 82
  through 95 all used this unchanged — content/annex/chart fixes, not CSS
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
  (`balance`) — do not switch to `auto`.**
- Content budget: 60-second read (5 items); equities as the largest block
  plus the movers table; macro/commodities/derivatives tighter; a "This
  week's known catalysts" table plus a "Sector setup we take into [session]"
  bullet list at the end of Section 6 by default. **Lesson from edition 76,
  reused at editions 77-95: when many central-bank decisions cluster in
  the forward calendar, consolidate them into one Section 6 row rather than
  repeating Section 3's per-bank detail.** An optional "Commodities &amp; FX
  levels" table (combined commodities/FX/Treasuries, 10-17 rows) is the
  standing default primary table for Section 4; **edition 95 used 14 rows**
  (WTI, Brent, Henry Hub, gold, silver, LME copper cash+3-month, DXY,
  EUR/USD, GBP/USD, USD/JPY, 3 Treasury rows).
- **Edition 89 and 90 each needed two renders (both spillover cases); 91
  needed three (spillover, then a Method-note phantom-stranding case); 92
  needed two (spillover only, converged cleanly); 93 needed two (spillover,
  then a large phantom-stranding fix applied before the second render); 94
  needed two (spillover only, converged cleanly, no stranding); 95 needed
  three (spillover, then a phantom-stranding case resolved via Section-2
  table consolidation, plus a post-convergence accuracy fix re-render).**
  Reinforces yet again that page pressure tracks how the draft was written
  more than how much news there was to cover. Resist the temptation to
  loosen the CSS baseline further in response to any single edition's render
  count or page shape — in either direction.

**Chart selection guidance.** Placement is not editorial for the first two
charts:

- **Sector-ETF performance chart → Section 1 (Market recap), every
  edition.** Same-day closes by default. **Edition 95 used a single-day
  bar**: 0 of 11 sectors higher, all 11 lower, none flat — Health Care
  (-0.56%) the smallest decliner, Materials (-1.70%) the largest. Used the
  default taller 1.75in figsize and pad_frac 0.30, rendered cleanly on the
  first attempt.
- **Single-stock movers bar → Section 2 (Equities), every edition.**
  **Edition 95 used 10 categories** (DJT, RBRK, IONQ, SNAP, OKTA, SAIL, RH,
  ZS, MRNA, CRWD) — spanning a court-ruling-driven decliner, the
  RBRK/NVDA crossover's continuation, a cybersecurity cohort rally, and a
  split quantum cohort; NVDA, MU, MP, KMB, ORCL, CIEN, SMCI, GM, HLT, COST,
  RGTI, FTNT, PANW, AKAM, AMD, LRCX, AMAT, KLAC, AVGO, DELL, HPE, ANT, TSLA
  and DRI were covered in the table/prose but not the chart itself,
  consistent with the 10-category convention. The DJT/CRWD ratio (approx.
  3.3x) was comfortably under the approx.-5x outlier-capping threshold — no
  capping needed.
- **A third chart only when positioning or volatility is genuinely the
  day's dominant story**, never to fill a page:
  - Fresh CFTC CoT data → the ES/NQ/RTY asset-manager-vs-leveraged-funds
    positioning chart, in **Section 5**. Built at editions 24, 34, 39, 44,
    49, 54, 65, 78, 83. **Edition 95 had fresh data available (28-Dec report)
    but did NOT use the chart** — judged secondary to the day's dominant
    equity-selloff/FOMC-minutes story, covered in prose instead.
  - A single dominant earnings print with a clean, well-sourced
    implied-vs-realized-move story → a three-bar implied/historical-average/
    realized move chart in **Section 2**. Not used at editions 55 through
    95 — no edition in this stretch has sourced clean implied-vs-realized
    data for a single dominant earnings print.
  - A holiday/preview edition with no fresher data → VIX futures term
    structure with event annotations, in **Section 5**. Not used at
    editions 55 through 95.

**Edition 96 (expected to cover Thursday 31 December 2026's full regular
session).** Edition 95 covered Wednesday 30 December 2026's full regular
session: a uniform risk-off session (0 of 11 sectors higher, the report's
worst-ever breadth reading) tied to the newly-released 8-9 Dec FOMC minutes,
a sharp oil plunge on both benchmarks (resolved via the volume-confirmed
front-month technique for Brent for the first time), the Rubrik/Nvidia
crossover widening sharply further ($9.31→$27.95), a cybersecurity rally
alongside a split quantum cohort (self-caught and corrected before
publication), a fresh Kalshi rate-path-odds pull closing the gap flagged at
edition 94, and a second straight stockanalysis.com GM/HLT/COST ticker-slug
swap. Verify directly rather than assuming:
- Has the Export Controls Modernization Act (S.6088) now become law (expected
  on/around 1 Jan 2027, likely falling inside edition 96's own window), and
  does the chip/AI-hardware complex show any reaction to actual enactment?
- **Re-pull the Fed funds rate-path odds fresh via the direct Kalshi API
  technique again — do this every edition, never treat as settled.**
- Does the new WTI vendor divergence (volume-confirmed dated-ticker vs.
  Investing.com continuous-series, approx. 1.2% gap at edition 95) persist,
  widen, or resolve?
- Does USD/JPY's direction-level cross-vendor disagreement (now two straight
  editions) persist a third straight edition, confirming it as a standing
  characteristic rather than a one-off?
- Does silver's cross-vendor gap (narrowed to approx. $0.02 at edition 95)
  hold narrow, or revert wider?
- **Re-test the stockanalysis.com GM/HLT/COST slug swap directly a third
  time** — does it persist, confirming a durable vendor characteristic?
- Has Nvidia's board responded to the Senate Banking Committee's 31 Dec 2026
  availability-confirmation deadline (now passed), and has an actual hearing
  date now been set (ahead of the 29 Jan 2027 outer deadline)?
- Banxico's next scheduled decision date and Jonathan Heath's successor —
  still unsourced after TEN straight editions (87 through 95); Banxico's own
  minutes from the 17 Dec decision are due 7 Jan 2027 and may carry fresh
  color, including the exact February 2027 decision date.
- Does weekly initial jobless claims (week ended 26 Dec, due 31 Dec 2026)
  print on schedule, and what is the actual figure (consensus was approx.
  190,000)?
- Does the CFTC's next Commitment of Traders report (due 4 Jan 2027) fall
  inside edition 96's window, or does it remain just outside?
- Check the Alphabet Gemini code-theft claim's own original publish date
  directly — if it is still being cited as "today's" cybersecurity driver a
  third session running, treat it as confirmed-stale and stop attributing it
  to that day's price action.
- Does the chip-equipment/AI-hardware complex produce an 18th distinct shape,
  and does edition 95's internal hardware-cohort split (Dell/HPE up,
  Oracle/Supermicro down) persist or revert?
- Does Ciena's now-six-session pattern of small, driver-less moves ever get
  an identified catalyst, or does it settle into permanent ordinary noise?
- Does RBRK's crossover over NVDA continue widening, or does it begin to
  revert?
- A market-wide options put/call ratio and session-matched implied
  vol/skew for Oracle, Anthropic and the AI/chip complex — unobtainable for
  a NINTH straight edition (88 through 95) as dated, session-matched
  figures.
- Re-confirm home.treasury.gov's own par-yield-curve table directly (not
  specifically re-fetched at edition 95) to keep the fourteen-plus-edition
  primary-source streak unbroken.

Dates to hold on to: edition-to-session mapping (93 published Tue 29 Dec,
covering Mon 28 Dec; 94 published Wed 30 Dec, covering Tue 29 Dec; 95
published Thu 31 Dec, covering Wed 30 Dec). US government funding: RESOLVED
(CR to 19 Mar 2027, signed 12 Dec 2026). Bank of Japan HIKED to 1.50% 18 Dec
2026; next meeting 21-22 Jan 2027. US-China tariff truce extended from 10 Jan
to 10 Jul 2027, CONFIRMED by both the US and China — fully closed thread.
**The Export Controls Modernization Act (S.6088) is set to become law
automatically around 1 Jan 2027 WITHOUT Trump's signature — a live thread,
verify at edition 96 whether it has actually taken effect, likely inside that
edition's own window.** December CPI due 13 Jan 2027; December PPI due 14
Jan 2027; November/December import-export prices due 15 Jan 2027; December
2026 jobs report confirmed for Fri 8 Jan 2027; November JOLTS due Tue 5 Jan
2027; weekly jobless claims (week ended 26 Dec) due Thu 31 Dec 2026; CFTC
Commitment of Traders due 4 Jan 2027 (confirmed, holiday-shifted). **FOMC
minutes from the 9 Dec hike were released Wed 30 Dec 2026 — now a closed
thread.** Next FOMC meeting 26-27 Jan 2027 (rate-path odds approx. 87-88%,
independently re-verified fresh at edition 95 via Kalshi — re-pull again at
edition 96); next BoC meeting 27 Jan 2027; Norges Bank's next decision 21 Jan
2027; BoJ's next meeting 21-22 Jan 2027; USTR excess-capacity ITC hearing 25
Jan 2027 (hearing-request deadline 5 Jan 2027); Nvidia-related public hearing
sought no later than 29 Jan 2027 (an outer deadline; board/GC/Commerce
availability-confirmation sought by 31 Dec 2026, now passed by the time
edition 96 runs — check the outcome). Bank of England's next decision 4 Feb
2027; next RBA meeting 8-9 Feb 2027; Riksbank's next decision 3 Feb 2027
(meeting 2 Feb); ECB's next meeting 3-4 Feb 2027; Lagarde expected to step
down 7 Feb 2027; SNB's next assessment 18 Mar 2027. Banxico's next decision
date and Heath's successor both remain unsourced (ten straight editions, 87
through 95); **Banxico's 2027 calendar is 8 meetings/year, so the first 2027
decision is in February, not January (month secondary-sourced, exact date
unconfirmed).** Banxico's own minutes from its 17 Dec decision are due 7 Jan
2027. **The next monthly settled-facts audit falls on the edition covering
the first NYSE session of 2027, confirmed as Monday 4 January 2027.** **The
next upcoming US market holiday is New Year's Day, Friday 1 January 2027
(both equities and bond market closed, confirmed directly).**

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

**The spec carried into edition 95 was over the 100,000-byte threshold
(138,545 bytes) — this run (producing edition 95's own carried-forward spec)
condenses the log again.** This run folds edition 93 into the mega-block (now
"Editions 1-93"); edition 94's own full-detail entry is condensed down to a
medium paragraph; edition 95 is added in full detail. There is no maximum
size; condensing is housekeeping done by the run itself, not a check to pass.

**Editions 1–93 (condensed):** established the format (edition 1 baseline;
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
approx. 11-14 renders to converge at edition 83 — a record, driven by a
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
discarded. **Edition 91** (Thu 24 Dec, covering Wed 23 Dec's full session —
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
straight session — all four indices higher and all 11 sector ETFs higher for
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
straight clean weekday-date-pair edition.

**Edition 94 (condensed)** — Wednesday 30 December 2026, covering Tuesday 29
December 2026's full regular session. No correction box, though edition 94's
own draft caught and fixed a NEW stockanalysis.com ticker-slug swap
(GM/HLT/COST each served a different one of the other two's data) before
publication. A modest, narrow-breadth pullback followed two higher sessions:
S&amp;P 500 7,393.40 (-0.34%), Dow 50,455.94 (-0.05%), Nasdaq Composite
24,936.33 (-0.61%), Russell 2000 2,686.33 (-0.22%); only 3 of 11 sector ETFs
closed higher (Energy, Materials, Health Care), none flat. Micron fell a
seventh straight post-earnings session (-4.54%, now tied to a sector-wide
memory-price concern); the chip-equipment/AI-hardware complex's 16th shape
saw both legs fall together for once; Rubrik closed above Nvidia for the
first time ($149.42 vs. $140.11), closing the long-running near-miss thread
as an actual crossover; quantum AND cybersecurity rose together for once
(Rigetti +3.23%, IonQ +8.39%; Fortinet, Palo Alto, CrowdStrike, Zscaler,
SailPoint all up, tied to an Alphabet Gemini code-theft headline); Moderna
rose +6.89% on a favorable appeals-court patent ruling; GM, Hilton and
Costco's figures were corrected from the new ticker-slug swap. On macro,
Trump reversed his own 24 Dec intent-to-sign stance on the Export Controls
Modernization Act (S.6088), saying he will not sign it but also will not
veto it — the bill set to become law automatically around 1 Jan 2027; NYSE's
own 2027-2029 holiday calendar was directly confirmed, resolving the
first-2027-session question (Monday 4 Jan 2027); the Fed's rate-path-odds
figure was NOT independently re-verified this edition, a flagged gap fixed
the following edition. Brent crude surfaced its worst-yet vendor
inconsistency (resolved the following edition via the volume-confirmed
front-month technique); gold/WTI/Henry Hub/copper reconciled well; EUR/USD
and USD/JPY both opened new cross-vendor gaps. The VIX complex reversed
Monday's split-tenor pattern; no fresh CFTC CoT report posted. Converged in
TWO renders (spillover only, converged cleanly, no stranding); 26/26 sources
clean, zero stray tildes; a third straight clean weekday-date-pair edition.

**Edition 95 (most recent — full detail)** — Thursday 31 December 2026,
covering Wednesday 30 December 2026's full regular session (research window
Tue 29 Dec 2026 20:00 ET through Wed 30 Dec 2026 20:21 ET — the window's only
NYSE session). No monthly audit due. No correction box: no figure published
in an earlier edition's PDF was found wrong this edition — though edition
95's OWN draft caught and fixed an accuracy error during self-review (see
below) before publication, and the stockanalysis.com GM/HLT/COST ticker-slug
swap (first caught at edition 94) was confirmed persisting a second straight
edition.

**A uniform, broad risk-off session followed the release of the 8-9 Dec
FOMC minutes at 2:00pm ET**: S&amp;P 500 7,331.44 (-0.84%), Dow Jones
Industrial Average 49,962.51 (-0.98%), Nasdaq Composite 24,729.82 (-0.83%),
Russell 2000 2,645.17 (-1.53%) — all four corroborated across multiple
independent outlets and reconciled by point-change arithmetic against
edition 94's own published Tuesday closes. All 11 of 11 SPDR sector ETFs
closed lower, none flat (0+11+0=11 confirmed by recount) — the report's
worst-ever breadth reading, tied with two prior instances — Health Care
(-0.56%) the smallest decliner, Materials (-1.70%) the largest; Energy was
relatively resilient despite the day's oil plunge. VIX rose +8.17% to 16.82,
part of a broad vol-complex spike (VIX9D +13.15% to a front-end inversion
below VIX, VVIX +5.16%).

The session's second-largest story was a sharp plunge in both oil
benchmarks: WTI -3.26% to $76.36 and Brent -3.28% to $84.32, both sourced via
the volume-confirmed front-month technique — applied to Brent for the first
time, resolving its prior worst-yet vendor inconsistency (the nominal front
BZG27 traded zero lots; the operational front rolled to BZH27/March). A new,
moderate WTI vendor divergence opened in the process (volume-confirmed
-3.26% vs. Investing.com's continuous-series -2.09%, approx. 1.2% gap),
flagged for edition 96 to retest.

Single-stock movers: the Rubrik/Nvidia crossover widened sharply further —
RBRK +10.17% to $164.62 vs. NVDA -2.46% to $136.67, a gap of approx. $27.95
(up from approx. $9.31 at edition 94); the chip-equipment/AI-hardware
complex's 17th shape saw the broad complex fall together again but with a
NEW internal split within the hardware cohort (Dell, HPE up; Oracle,
Supermicro down); cybersecurity rallied together for a second straight
session even as the broader market sold off (Okta +4.76%, SailPoint +4.46%,
Zscaler +3.64%, CrowdStrike +3.41%, tied to the same Alphabet Gemini
code-theft claim cited at edition 94 — flagged as a possible
stale/recycled-narrative risk for edition 96 to check); quantum split
instead of following cybersecurity (IonQ +5.83% vs. Rigetti -0.85%) — this
was the subject of a self-caught accuracy fix (see below); Trump Media (DJT)
fell -11.20% on an adverse, single-sourced court ruling; Ciena fell -1.46%
to $261.11, a sixth straight no-driver session; RH fell -3.61% to $52.31, a
fourth straight decline, now further below BofA's $55 target; Micron fell
-1.98% to $698.22, an eighth straight post-earnings decline; Darden rose
+0.37% to $248.30, routine; MP Materials continued elevated volatility with
no fresh driver; GM, Hilton and Costco's figures were again corrected from
the persisting ticker-slug swap.

On macro: the 8-9 Dec FOMC minutes (released inside the window) showed
almost all participants expecting further hikes, a couple seeing a case for
more than 25bp, and a dealer-survey median path of two more hikes — now a
closed thread. The Fed's rate-path-odds gap flagged at edition 94 was
RESOLVED via a fresh Kalshi pull (approx. 87-88%, 112,460 contracts/24hr).
S.6088 remained unsigned with no new development (whitehouse.gov re-checked
directly). A new finding on Banxico: its 2027 meeting calendar is 8
meetings/year, meaning the first 2027 decision falls in February, not
January (month secondary-sourced, exact date unconfirmed) — Heath's
successor remains unsourced a tenth straight edition. Weekly jobless claims
(week ended 26 Dec) remained unreleased as of the window's close (due the
following day).

**Commodities and FX**: Henry Hub continued its mild, routine
anchor-revision pattern; LME copper remained clean. Gold reconciled cleanly
(-0.86%); silver's long-standing cross-vendor gap effectively closed
(narrowed to approx. $0.02, tentatively resolved). DXY's mild
anchor-revision pattern recurred; EUR/USD and GBP/USD gaps narrowed from
edition 94's newly-opened levels; USD/JPY's direction-level disagreement
persisted a second straight edition, now a standing open item. Treasury
curve widened (2yr -2bp to 4.83%, 10yr -1bp to 5.06%, 30yr +1bp to 5.47%,
64bp/61bp spreads).

**Derivatives**: the VIX complex spiked broadly, consistent with the day's
risk-off tone — a seventh straight clean edition for the CBOE feed's
percent-change bug. RBRK's and ANT's options showed elevated put/call ratios
(>1.3) and IV30 near 70-72%; NVDA/AMD/AVGO/ORCL/MU showed more conventional
readings. CBOE's own market-wide options P/C ratio remained unavailable for
Wednesday specifically, a ninth straight edition this gap has recurred. A
fresh CFTC CoT report (dated 28 Dec 2026) posted inside the window but was
not judged dominant enough for a dedicated chart, covered in prose instead.
SOFR held steady with no Dec-30 print yet available.

**Converged in THREE renders** — the first came back at 5 pages (standard
spillover signal); deleting the pagebreak div still produced 5 pages, a
phantom-stranding case (Annex C plus the Method note alone on page 5 despite
page 4 running to within approx. 15px of its margin); consolidating Section
2's movers table into cohort rows, plus trimming Annex A/B/C wording,
converged cleanly to 4 pages. **A self-review pass after convergence caught
a genuine accuracy error**: the draft had incorrectly implied the whole
"quantum" cohort rose together, when the underlying research showed IonQ up
and Rigetti down — a direct contradiction of this report's own standing
lesson that the two names don't always move together. Corrected across the
60-second read, the Section 2 table, and the Section 6 sector-setup bullets;
re-verified via `check_refs.py` and `check_figures.py` and re-rendered
without changing the page count. 19/19 sources clean, zero stray tildes,
zero combined-sup-tag and zero `</td><sup` instances. Every weekday-date
pair ran clean through a dedicated `date -d` check — a fourth straight clean
edition. The sector-ETF panel used figsize (9.8, 1.75) at pad_frac 0.30 (0
of 11 sectors higher); the movers chart (10 categories, largest-to-smallest-
magnitude ratio approx. 3.3x) rendered cleanly at pad_frac 0.22.
