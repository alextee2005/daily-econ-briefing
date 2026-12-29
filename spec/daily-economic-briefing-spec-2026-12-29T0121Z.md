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
  run clean for **sixty-one straight editions (33 through 93)** — settled;
  stop re-confirming this specific rule every edition unless a future edition
  is caught getting it wrong again. Edition 93 read "Tuesday 29 December 2026,"
  covering Monday 28 December 2026's full regular session — confirmed correct
  (`date -d "2026-12-29" +%A` = Tuesday).
- **The window line must start at the given research-window start, not
  earlier.** The reusable phrasing pattern (state the given window bounds
  first, the actual session covered in parenthetical) has now run clean for
  **sixty-five consecutive editions (29 through 93)** — treat as settled, same
  as the date-line rule above; stop re-confirming it by default. Edition 93
  phrased it "Window: Thu 24 Dec 2026 20:00 ET – Mon 28 Dec 2026 20:21 ET (Mon
  28 Dec, the first full regular session after the Christmas holiday – the
  window's one NYSE session)."
- **The date-line weekday-NAME trap (caught at edition 64) remains an active
  checklist item — it is a different failure mode from the two rules above and
  has not been promoted to settled.** Before typing the date line, run `date -d
  "<edition-date>" +%A` and compare against the weekday word you are about to
  write, and do the same for every other date mentioned in the body. Editions
  66 through 90 ran this check clean every time (twenty-five straight
  editions); edition 91 caught and fixed a real instance of exactly this trap
  in its own first draft ("Mon 22 Dec" corrected to "Tue 22 Dec"), breaking
  that streak. Edition 92 ran every weekday-date pair in its own draft through
  the same dedicated check and found every weekday word already matched — a
  first clean edition following edition 91's own caught instance. **Edition 93
  repeated the same dedicated `date -d` check against every weekday-date pair
  in its own draft** (`date -d "2026-12-29"` = Tuesday, `"2026-12-28"` =
  Monday, `"2026-12-24"` = Thursday, `"2026-12-30"` = Wednesday, `"2026-12-31"`
  = Thursday, `"2027-01-01"` = Friday, `"2027-01-05"` = Tuesday, `"2027-01-07"`
  = Thursday, `"2027-01-08"` = Friday, `"2026-12-09"` = Wednesday,
  `"2026-12-17"` = Thursday, `"2026-12-18"` = Friday, `"2026-12-11"` = Friday,
  `"2026-12-21"` = Monday, `"2026-12-22"` = Tuesday, `"2026-12-23"` =
  Wednesday) and found every one clean — **a second straight clean edition
  (92, 93).** One more clean edition narrows the gap but does not promote this
  item to settled; keep running the explicit `date -d` check every edition
  regardless of streak length, given edition 91's own demonstration that a
  long prior streak does not immunize a future draft.
- **The ticker-identical/near-miss-price trap** (first caught at edition 67,
  reinforced at 77, tested narrowly at 79, clean at 80, a new closer near-miss
  caught at 81, clean at 82-86, its closest-ever instance at edition 87 —
  Rubrik $119.68 vs. Oracle $120.01 — then a second-closest-ever instance at
  edition 91 (Nvidia $140.81 vs. Rubrik $141.25, approx. 0.31% apart) and a
  third straight recurrence of the SAME pair at edition 92 (Nvidia $141.83 vs.
  Rubrik $142.82, approx. 0.69% apart)) **did NOT recur at edition 93 — the
  NVDA/RBRK gap widened to approx. 1.3% (NVDA $141.85 vs. RBRK $143.73),
  breaking the pair's three-straight-edition recurrence (91, 92).** Both
  tickers were still individually re-verified via stockanalysis.com per the
  standing discipline, consistent with the lesson regardless of whether a
  close call actually materializes. Continue the per-ticker individual-fetch
  discipline on every dense multi-name cluster regardless of recent streak
  length, and keep an eye on the NVDA/RBRK pair specifically given its
  recurrence history.
- **The sector-breadth MISCOUNT trap (first caught at edition 87, when edition
  86's own "9 of 11" claim was shown to sum to 8 of 11 on a plain recount).**
  Editions 88 through 92 all applied the same self-check to their own breadth
  claims — recounting the eleven sector figures actually listed in the same
  paragraph each time — and confirmed each edition's tally summed correctly.
  **Edition 93 applied the same self-check and found a new wrinkle: one
  sector ETF (Industrials, XLI) closed EXACTLY flat (0.00%) on Monday 28 Dec,
  which cannot be folded into either the "higher" or "lower" bucket without
  misstating the tally.** The correct recount is 4 of 11 higher (XLE, XLP,
  XLB, XLRE), 6 of 11 lower (XLV, XLK, XLU, XLF, XLY, XLC), and 1 exactly flat
  (XLI) — 4+6+1=11 confirmed. **Standing lesson refined: the self-check must
  explicitly test for exact-zero entries and report a three-way tally
  (higher/lower/flat) whenever one appears, not just recount a binary
  higher-vs-lower split.** Keep applying this self-check to every edition's own
  breadth claim before publishing, not only when revisiting a prior edition's
  figure.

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
both now fully settled history, correctly characterized as such through
edition 92.** **Edition 93 covered Monday 28 December 2026's full regular
session — the first full session after the Christmas holiday, with no
half-day or holiday framing applying to it — exactly as edition 92 expected.**
The next upcoming US market holiday is **New Year's Day, Friday 1 January
2027** (both equities and bond market closed) — this falls just past edition
93's own window and will need an explicit check for whichever edition's window
first reaches it (likely the edition covering Wednesday 30 or Thursday 31
December 2026's session, depending on exact publish cadence over the turn of
the year). **A drafting trap flagged at edition 91 and worth carrying forward
as a standing reminder: a research brief can mis-frame which specific
calendar date carries an early-close or holiday designation, especially in
the days immediately surrounding a holiday** — always verify via NYSE's own
calendar which date is the half-day/holiday before assuming "the session just
covered" is that date. This did not recur at edition 92 or 93.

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
reconfirmed, no contradictions). **Editions 76 through 93 did not re-run the
full audit** (not due again until January 2027) but found no contradiction on
any settled row during any of these editions' own research. **The January
2027 monthly audit falls on whichever edition covers the first NYSE session on
or after 1 January 2027** (i.e. edition 93's own Monday 28 December session
was NOT it — the next session after that, which falls in January, is; by
simple calendar arithmetic, with 1 Jan 2027 itself a Friday holiday and the
following days a weekend, the first NYSE session of 2027 is plausibly Monday 4
Jan 2027, though this has not yet been independently confirmed against NYSE's
own 2027 holiday calendar).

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
  live date, re-verify as it approaches (now approx. 4 weeks out). **FOMC
  minutes from this 9 Dec hike remain unreleased as of edition 93's cutoff**
  (federalreserve.gov returns no page yet); multiple calendars (TD Economics,
  Newsquawk) confirm they are scheduled for **Wednesday 30 December 2026,
  2:00pm ET** — three weeks after the decision, matching the usual cadence,
  and just outside edition 93's window. **Rate-path-odds tracking: edition 93
  re-verified via the same direct-Kalshi-API technique established at edition
  92** (`api.elections.kalshi.com/trade-api/v2/markets?event_ticker=
  KXFEDDECISION-27JAN`, cross-checked for liveness via 24-hour trade volume —
  154,171 contracts, confirming a live, liquid market) **and found the market
  pricing a 25bp January hike at approx. 88-89%** (last price $0.89, bid
  $0.88/ask $0.89), essentially unchanged from edition 92's 87-88% read.
  CME FedWatch remained blocked on direct fetch (HTTP 403) at edition 93, as
  at every edition tried so far. **Treat approx. 88-89% as the current working
  figure**, and keep trying a direct CME fetch each edition as the meeting
  approaches (now approx. 4 weeks out).
- **US-China tariff-truce threads: ALL SEVEN THREADS ARE NOW CLOSED/SETTLED as
  of edition 93.** Do not conflate: (1) the Section 301 178-product exclusion
  extension (Federal Register Doc. 2026-22925, resolved at edition 61) —
  settled; (2) edition 63's second, narrower Federal Register filing (Doc.
  2026-22867, the maritime/port-fee Section 301 action, suspended through
  9-10 Jan 2027) — settled; (3) a related but DISTINCT Bureau of Industry and
  Security export-control suspension through 10 Jan 2027, identified at
  edition 66 — settled; (4) the Supreme Court's IEEPA ruling (6-3, decided 20
  Feb 2026, *Learning Resources, Inc. v. Trump*, consolidated with *Trump v.
  V.O.S. Selections, Inc. v. Trump*) resolved at edition 81, primary-sourced —
  settled; what replaced the mechanism (a capped Section 122 global tariff,
  lapsed 24 July 2026 on its 150-day statutory limit, replaced same-day by a
  rebuilt Section 301 duties-on-approx.-60-trading-partners program) remains
  secondary-sourced only, low priority; (5) the USTR Section 301 "excess
  capacity" China notice (Doc. 2026-24549, 91 FR 78284) — ITC hearing
  **25 January 2027** (hearing-request/comment deadline **5 January 2027**),
  proposed tariff structure up to 20% on non-Annex Chinese goods, 10% on
  Annex A, Annex B exempt, escalation clause to 40% — primary-confirmed at
  edition 81, no new development found at editions 82 through 93; (6) **the
  Trump-Xi G20 dinner follow-up (Tuesday evening 15 Dec 2026, Trump National
  Doral, Miami) — RESOLVED at edition 91:** Treasury Secretary Scott Bessent
  and USTR Jamieson Greer announced, in a joint statement Wednesday 23 Dec
  2026 (approx. 4:05pm ET per one outlet's own publication timestamp), a
  **six-month extension of the reciprocal tariff truce from its 10 Jan 2027
  deadline to 10 July 2027**, tied to the underlying Busan Agreement
  framework, with Trump separately telling press at a Mar-a-Lago bill-signing
  that "both sides will avoid further escalation." Corroborated independently
  across at least five outlets (CNBC, Al Jazeera, South China Morning Post,
  Yahoo Finance, Breitbart) all citing the same named officials and consistent
  terms; (7) **China's own government confirmation — RESOLVED at edition 93.**
  Edition 92 had found only MOFCOM spokesperson Huang Ling's 17-18 Dec remark
  (predating the US announcement, no specific date given) — not a
  confirmation. **Edition 93 found China's Ministry of Commerce (MOFCOM)
  directly confirmed the specific 10 Jan→10 Jul 2027 extension on 23-24 Dec
  2026**, a day after the Bessent/Greer announcement, corroborated across ITV
  News, China Daily HK and Al Jazeera (cross-checked against
  stockanalysis.com) — MOFCOM said it would "implement" the extension and
  flagged further implementation announcements to come. **One US official
  separately noted (per Reuters, cited in stockanalysis.com) that the
  extension does NOT cover export controls — the chip-export dispute remains
  a distinct, live thread (see the Export Controls Modernization Act entry
  below); do not conflate the two.** This closes this report's longest-running
  open macro thread; no further dedicated tracking needed on the truce itself
  unless a fresh development surfaces.
- **Fed Chair: Kevin Warsh — SETTLED, stop re-verifying it every run.** No
  contradiction surfaced through edition 93; directly re-confirmed at edition
  75's December monthly audit. His Chairman term ends 21 May 2030 (took office
  22 May 2026); his separate term as a Board of Governors member runs to 31
  January 2040. The Chairmanship re-opens as a live fact only on a successor
  nominated/confirmed, a resignation or removal, that 21 May 2030 term-end
  date actually arriving, or the next monthly audit (January 2027).
- **The 3 November 2026 US midterm elections — certification is STRUCTURALLY
  EXPLAINED as of edition 62.** Democrats won control of both the House and
  Senate, flipping at least seven Senate seats. Not independently re-attempted
  since edition 66 — low priority.
- **The Trump/Nvidia government-equity-stake thread — no development found at
  editions 79-93, status unchanged from edition 78.** As of edition 78: Semafor
  reporting had senior White House officials saying the idea "should be taken
  seriously," that Trump had not yet raised it directly with Nvidia, and that
  no size, structure or timeline had been set; separately, Trump told the New
  York Post he had "thought about it" but was wary of insider-trading
  exposure. Genuinely live and unresolved, but now TWELVE straight editions
  with no new development — kept at low priority unless something surfaces
  unprompted. Not independently re-attempted at edition 93 specifically (no
  dedicated search this run); treat as unchanged rather than re-confirmed.
- **The NVIDIA/Huang governance thread — substantively resolved for the 17 Dec
  Lutnick hearing, with the next live date 29 Jan 2027; no hearing date yet
  set for any of the other named individuals as of edition 93.** Lutnick
  testified publicly before the Senate Banking Committee on 17 Dec 2026,
  defending Commerce's record on Nvidia chip exports (BIS "did its job"
  investigating Singapore-based Megaspeed; he did not believe Jensen Huang
  knew of the diversion; expects Megaspeed-linked executive Alice Huang
  indicted "very soon"; approx. 127,000 H200 chips sold to China with
  departmental approval while China bought no H20 chips even after
  restrictions were lifted). Committee Chair Scott said the panel will seek
  further public testimony from Nvidia's board, general counsel Tim Teter and
  a Commerce under secretary by **29 Jan 2027** — the live date to track.
  Edition 89 found that on 17 Dec 2026 Scott's committee sent letters to
  Nvidia board chair Harvey Jones and directors Suzanne Nora Johnson, John
  Dabiri and Stephen Neal (the three sit on Nvidia's National Security and
  Export Control Oversight Committee, established 17 Nov 2026) requesting
  voluntary public testimony by the 29 Jan 2027 deadline (subpoenas threatened
  if declined), and separately said it will seek testimony from Teter and
  from Commerce Under Secretary (BIS) Jeffrey Kessler specifically;
  rollcall.com separately reported that responses to the committee's 17 Dec
  letters are sought by **31 Dec 2026**. **Edition 93 again found no hearing
  date yet scheduled for any of Jones/Johnson/Dabiri/Neal, Teter or Kessler;
  the 31 Dec board-response deadline had STILL not passed as of edition 93's
  own research cutoff (Mon 28 Dec 20:21 ET, three days before the deadline)**
  — both still open for edition 94, with the deadline now imminent (falls
  just past this cutoff). **Edition 91 directly read Jensen Huang's 3 Dec
  2026 written Senate testimony (banking.senate.gov, fetched directly) and
  did NOT find the "AI-system-ownership plan" language that prior editions
  had attributed to him via partial secondary corroboration (Bloomberg
  Government/Silicon.co.uk at edition 87)** — treat that specific
  characterization as unconfirmed going forward rather than repeating it.
  **Background (settled history, do not re-derive):** Huang resigned effective
  11 Nov 2026, was reinstated as President/CEO/Board director 23 November
  2026; Q3 FY2027 results (17 Nov) crushed consensus; Teter's own closed-door
  testimony (2 Dec) reportedly contradicted Huang's account of export-control
  compliance oversight; Huang testified publicly before the Senate Banking
  Committee on 3 December; Huang spent over two hours in a closed-door,
  classified House Intelligence Committee briefing 10 December. Nvidia's 10-Q
  (filed 9 Dec) and the accompanying 8-K on Huang's compensation fallout
  remain settled, do not re-derive. The Axios/Bloomberg Government-reported
  plan for Nvidia to retain ownership of integrated AI systems shipped to
  regional cloud providers remains partially corroborated, not fully
  primary-confirmed; this produced a clean single-stock read-across on
  Dell/HPE/Supermicro in mid-December (settled, do not re-derive). **Open for
  edition 94: whether a hearing date is set for any of the named individuals,
  and whether Nvidia's board responds by (or shortly after) the 31 Dec
  deadline.**
- **Closed thread (edition 72) — ADI's Tue 24 Nov -17.37% plunge now has a
  driver: a beat overshadowed by flat Q1 FY27 guidance, a margin shortfall
  and a much higher FY27 capex plan.** Not re-checked since edition 72 (an
  older closed thread).
- **The HP/Dell/Workday/Rubrik cluster — Rubrik's unexplained-move streak
  remains ended; edition 93 logged a fourth straight ordinary session (+0.64%
  to $143.73).** SEC EDGAR (CIK 0001943896) re-confirmed again at edition 93:
  no new 8-K since 30 Nov. **The chip-equipment vs. chip-hardware/hyperscale
  divergence/convergence pattern produced its FIFTEENTH distinct shape at
  edition 93: the two legs split apart again but with the opposite sign from
  edition 92** — equipment/chip-major names rose (AMD +0.63%, KLAC +2.28%,
  AMAT +2.17%, Broadcom +1.44%, Lam Research +3.84%) while AI-hardware/
  software and memory names fell (Dell -3.27%, HPE -1.96%, Oracle -1.94%,
  Supermicro -3.43%, Micron -1.81%), with Nvidia flat (+0.01%) — a clean
  inversion of edition 92's own shape, with no identified catalyst for either
  leg, continuing the fifteen-edition-long pattern where neither direction nor
  magnitude of either leg predicts the next session. **Standing EDGAR lesson
  (from editions 82-83): a name search for "Dell" can return a legacy/inactive
  entity's CIK** (0000826083, "Dell Inc.," inactive since 2013) **instead of
  the correct current filer** (Dell Technologies Inc., CIK 0001571996) —
  always confirm the entity name and recency of filings on the CIK's own
  EDGAR page before concluding "no 8-K found." **The NVDA/RBRK near-miss
  ticker-price collision (a recurring pattern across editions 87, 91 and 92)
  did NOT recur at edition 93 — see the dedicated "Two header details" entry
  above for the full detail (gap widened to approx. 1.3%).**
- **Rubrik (RBRK) Q3 FY2027 thread — see the HP/Dell/Workday/Rubrik cluster
  entry above for the latest unexplained moves; core figures (settled, do not
  re-derive): revenue $461.5m (+32% y/y) beating consensus, non-GAAP EPS
  $0.27, raised full-year guidance.** No analyst action on Rubrik has been
  found through edition 93.
- **Ciena (CIEN) — now a FOURTH straight session with no identified driver,
  but the magnitude has cooled sharply: -7.36% (edition 90), +0.89% (edition
  91), -2.56% (edition 92), -0.39% to $266.31 (edition 93).** SEC EDGAR (CIK
  0000936395) re-confirmed at edition 93: no new 8-K since 10 Dec (the last
  earnings-related filing). The stock remains well below its pre-plunge
  $293.56 level but the day-to-day moves are no longer unusually large —
  open for edition 94: does the pattern settle into ordinary noise, or does a
  driver (or a new large move) finally surface?
- **The edition-82 "beat/raise but the stock fell anyway" cluster (Costco,
  Ciena, RH, Birkenstock) continues to diverge; Birkenstock remains resolved
  (edition 87); Ciena is tracked separately above.** **Costco (COST)** broke
  its multi-session small-drift pattern at edition 93 with a somewhat larger
  move (-0.92% to $90.83) — still no catalyst identified for any session in
  this thread. **RH** (see the dedicated entry below) reversed its two-session
  bounce at edition 93 (-3.22% to $55.06). **Birkenstock** remains closed, do
  not re-open absent a genuinely new action.
- **Micron (MU) and Darden (DRI), added at edition 88 as a "beat/raise but
  fell anyway" / "miss but rose" divergent pair, diverged further at edition
  93.** Micron reported Q1 FY2027 results after Thursday 17 Dec's close:
  revenue $63.61bn (+366% y/y, above its own guidance midpoint of $61.5bn),
  non-GAAP EPS $39.93 (vs. approx. $38.50 consensus), GAAP EPS $41.19, a Q2
  FY2027 guide of revenue $68.0bn plus-or-minus $1.5bn at approx. 87% gross
  margin (another record), and a $36bn buyback increase — the stock has now
  fallen for a SIXTH straight session since the initial reaction: -6.22%
  (Fri), -0.79% (Mon), -3.26% (edition 90), -0.37% (edition 91), -1.41%
  (edition 92), -1.81% to $746.26 (edition 93) — no new driver found at any
  point since the initial guidance-vs-elevated-expectations reaction.
  **Darden Restaurants (DRI)** reported Q2 FY2027 results Friday 18 Dec:
  revenue $3.29bn (+6% y/y, Olive Garden-driven, beating an approx. $3.27bn
  consensus) despite an EPS miss ($2.21 vs. $2.26 consensus, from continuing
  operations); FY27 EPS guidance was raised at the low end to $11.20-$11.35,
  and a new Olive Garden/Uber Eats delivery partnership was announced
  starting early 2027 — the stock rose +5.99% Friday, gave back part Monday
  (-1.45%), bounced at edition 90 (+0.70%), settled essentially flat at
  edition 91 (-0.06%), rose at edition 92 (+0.63%), and extended a further
  small gain at edition 93 (+0.46% to $245.98). **Do not re-derive either
  company's core reported figures (settled).** Open for edition 94: whether
  either name's drift resolves into a clearer trend or keeps alternating.
- **RH's guidance-collapse thread (opened edition 83) — the milder-paced
  reversal GAVE BACK its two-session bounce at edition 93 (-3.22% to $55.06,
  after +0.62% and +0.64% at editions 91-92)**, leaving the stock still well
  below both its pre-plunge level and its brief bounce peak that had followed
  three straight declines (-22.61% Fri 11 Dec, -9.91% Mon 14 Dec, -2.91% Tue
  15 Dec) — all tied to its FY26 guidance cut (8-K/A, 11 Dec: FY26 revenue
  growth guidance cut to 2.7%-3.2% from 5.5%-7.0%, adjusted EBITDA margin
  guidance cut to 12.7%-13.2% from 15.0%-16.2%, FY27 capex guided down to
  $100-120m from approx. $260m; net debt approx. 4.6x trailing adjusted
  EBITDA). No catalyst for edition 93's reversal was found across multiple
  secondary outlets checked, and no new sell-side price target below Bank of
  America's $55 has been found at any edition through 93. **Do not re-derive
  the guidance-cut figures or the historical price sequence above (all
  settled).** This thread remains genuinely unresolved in both directions.
  Open for edition 94: which way it moves next.
- **CLOSED at edition 86, not re-touched since — Oracle's Q2 FY2027 RPO
  sequential (q/q) figure.** Oracle's own investor-relations press releases
  give Q1 FY2027 RPO as $664bn and Q2 FY2027 RPO as $638bn — a sequential
  decline of approx. $26bn, or approx. -3.9% q/q. **Core Q2 FY2027 figures
  (settled, do not re-derive): revenue $22.089bn (+38% USD/cc), cloud revenue
  $14.328bn (+80%), cloud infrastructure/OCI $10.037bn (+146%), cloud
  applications/SaaS $4.3bn (+10%), non-GAAP EPS $2.04, GAAP diluted EPS
  $1.58, FY27 capex guidance reaffirmed $90-95bn, six-month free cash flow
  -$29.814bn.** Reported Monday 14 Dec after close; the stock rose for five
  further straight sessions after a muted initial AH reaction, then the win
  streak broke at edition 90 (-2.41%, tied to the chip-export-bill selloff),
  extended a second straight down session at edition 91 (-0.20%), turned
  positive at edition 92 (+1.88% to $120.04), and fell again at edition 93
  (-1.94% to $117.71) — no new Oracle-specific driver found at any of these
  sessions. Closed as a dominant multi-session single-stock story; no further
  dedicated tracking needed unless a fresh Oracle-specific thread surfaces.
- **RESOLVED at edition 77, unchanged and not re-touched at editions 78-93 —
  MongoDB's and NetApp's own Q3/Q2 FY2027 reported figures**, recovered via a
  direct SEC EDGAR CIK-based 8-K lookup. **This remains the proven, reusable
  fix for this exact failure mode; use it FIRST, not as a fallback.**
- **Salesforce (CRM) Q3 FY2027 thread — CLOSED at edition 79; not re-touched
  since.** Core figures (settled, do not re-derive): revenue $11.6bn (+13%
  y/y), non-GAAP EPS $4.14, reported Wednesday 2 December after close; Q4
  guidance $12.14-12.29bn revenue, below Street.
- **The quantum-computing/cybersecurity-rotation thread produced its
  FOURTEENTH distinct shape at edition 93: quantum sold off hard with no
  identified catalyst (Rigetti -5.10% to $10.23, IonQ -4.67% to $29.57) while
  cybersecurity, independently rechecked after edition 92's own gap, stayed
  flat to mixed (Fortinet +0.32%, Palo Alto Networks -0.17%, CrowdStrike
  -0.14%, Zscaler +0.15%, SailPoint +0.07%)** — confirming this is a genuinely
  quantum-specific decline, not a rotation into or out of cybersecurity.
  Standing lesson from its now fourteen logged shapes remains valid: neither a
  genuine catalyst for one leg, nor an established multi-session direction,
  reliably predicts the next session for either cohort, and Rigetti/IonQ
  themselves do not always move together even within the "quantum" cohort —
  verify each leg (and each name) fresh if/when it resurfaces again, with no
  default assumption of a hold, continuation, or reversal.
- **The Export Controls Modernization Act of 2026 (S.6088) remains UNSIGNED
  as of edition 93's cutoff**, a full week after House passage (331-0, Mon 21
  Dec) and Senate passage by unanimous consent (Sun 20 Dec). Edition 93 again
  checked whitehouse.gov/presidential-actions directly and found no signature
  entry. **New this edition: Trump told NBC News on 24 Dec 2026 that he
  intends to sign the bill "soon," reversing his 22-23 Dec noncommittal tone**
  (per Washington Times, Bloomberg Government, SiliconANGLE and SCMP
  coverage); one outlet separately noted a constitutional ten-day signing
  clock (excluding Sundays) running from the bill's 21 Dec presentment,
  implying action is likely by approx. 1 Jan 2027 (Congress remains in
  session, so no pocket veto applies). The bill bars Commerce Department
  licenses for the most powerful AI data-center chips bound for China,
  requires 15 days' congressional notice before other advanced-chip export
  licenses are approved, mandates diversion-detection security features in
  exported chips, and requires (normally-denied) licenses for key
  chipmaking-tool exports to China. It bundles the AI OVERWATCH Act, the Chip
  Security Act and the MATCH Act. **Do not conflate this still-unsigned bill
  with the now fully-resolved US-China tariff-truce extension (see above) —
  multiple outlets flagged the truce as vulnerable to a Chinese reaction once
  this bill is actually signed.** **Open for edition 94: has the bill now been
  signed (plausible given the approx. 1 Jan 2027 constitutional deadline), and
  does any chip-sector reaction extend or fade on signing news?**
- **Separately, Trump signed a 24 Dec 2026 presidential memorandum
  ("Protecting American Workers from the Corporate Offshoring of White-Collar
  Jobs")**, confirmed via whitehouse.gov's own fact sheet (also reported by
  Bloomberg Law, Just the News, Townhall): orders a 45-day economic
  assessment (Domestic Policy Council/OMB/CEA) of white-collar offshoring job
  and wage losses, plus a 90-day review of federal-contractor offshoring
  practices; explicitly cites Kroger's approx. 3,000 corporate-role cuts tied
  to an overseas Global Capability Center. Review-stage only, no immediate
  restriction imposed — low priority, not a live rate-moving thread unless the
  review produces a concrete action.
- **The Nasdaq-100's other December newcomers — GM and Hilton extended modest
  positive drift at edition 93's session (GM +0.30% to $358.35, Hilton +0.12%
  to $1,053.08) while Kimberly-Clark broke from its own recent positive drift
  (-0.45% to $102.89).** **Anthropic (ANT) fell -1.84% to $154.16 at edition
  93**, after three volatile prior sessions (-7.17%, +10.92%, +2.71%) — still
  an unusually wide range for a newly-indexed mega-cap, with no confirmed
  driver for any of the last four sessions; open for edition 94 whether this
  settles into a normal range. **Medline's Nasdaq-100 membership, uncertain as
  of edition 92, is now RESOLVED at edition 93:** Nasdaq's own 11 Dec 2026
  reconstitution notice (cross-checked against Morningstar, PR Newswire and
  Kalkine coverage) confirms Medline (ticker MDLN) joined the Nasdaq-100
  effective 21 Dec 2026, alongside Anthropic, GM, Hilton and Kimberly-Clark,
  replacing Alnylam, CoreWeave, DexCom, Microchip and Old Dominion Freight
  Line — closed thread, resume including Medline in this cluster's coverage
  going forward (its specific Monday 28 Dec move was not separately verified
  this edition and can be picked up next time).
- **MP Materials (MP), a rare-earth name sensitive to China trade/export-
  control headlines, first flagged at edition 91, extended a THIRD straight
  large-move session at edition 93 (+1.28% to $42.09, smaller in magnitude
  than editions 91-92's own moves of -1.84% and +3.69%).** Secondary coverage
  continues to cite the same underlying catalyst cluster (the house chip-
  export bill, a Beijing "countermeasures" pledge, and a Pentagon rare-earth-
  magnet ban on China taking effect 1 Jan 2027). Now a well-established
  tracked name given three large moves across three consecutive editions —
  continue following it alongside the other rare-earth/China-trade-sensitive
  threads, and watch for the 1 Jan 2027 ban taking effect as a potential
  fresh catalyst.
- **Closed thread (edition 72) — Q3 2026 GDP second estimate (+4.3%
  annualized), corporate profits, October durable goods orders (+0.2% m/m)
  and the Fed's Beige Book, all released together Wed 25 Nov 2026.**
  **RESOLVED at edition 91 — Q3 2026 GDP third estimate, November 2026
  PCE/core PCE, and November 2026 new home sales, all released together Wed
  23 Dec 2026:** GDP third estimate confirmed +4.3% annualized, unchanged from
  the second estimate (BEA release 26-56). November PCE price index +0.1%
  m/m, +3.8% y/y; core PCE +0.2% m/m, +3.4% y/y, the highest core reading
  since 2023 (BEA release 26-57). November new home sales printed a large
  miss at 562,000 SAAR (-11.1% m/m, -25.8% y/y), with October revised down
  sharply to 632,000 from 701,000 (Census/HUD release CB26-205). A general
  calendar sweep also caught November 2026 durable goods orders: -1.6% m/m to
  $340.6bn, snapping five straight monthly gains (Census release CB26-202).
  All closed threads; do not re-derive.
- **RESOLVED at edition 93 — November 2026 advance goods trade balance**
  (U.S. Census Bureau release CB26-208, Advance Economic Indicators, released
  Monday 28 Dec 2026, 8:30am ET, direct pull): goods deficit **$162.7bn**, up
  8.7% m/m from a revised $149.7bn, wider than the approx. $145.6bn
  consensus — exports fell $6.6bn to $210.9bn, imports rose $6.5bn to
  $373.6bn. The same release carried wholesale inventories ($1,028.0bn,
  +0.2%) and retail inventories ($891.6bn, -0.1%). Next release: 27 Jan 2027.
  Closed thread, do not re-derive.
- **RESOLVED at edition 93 — December 2026 Dallas Fed Texas Manufacturing
  Outlook Survey** (dallasfed.org, released Monday 28 Dec 2026, direct pull):
  general business activity index fell back into contraction at **-1.9**,
  down 8.7pts from November's +6.8, even as the production sub-index jumped
  to **20.2** from 4.4; the future general business activity index eased to
  23.9 from 30.3 but stayed positive. Next release: 25 Jan 2027. Closed
  thread, do not re-derive.
- **Closed thread (edition 72) — November 2026 Richmond Fed Manufacturing
  Index rose to 3 from -2.**
- **Closed thread (edition 75) — November 2026 ISM Manufacturing PMI:
  actual 55.4 against a Trading-Economics-sourced consensus of 55.0 (October:
  55.5).**
- **RESOLVED at edition 78, not re-touched since — November 2026 ISM
  Services PMI:** headline 55.8%, up 1.3pts from October's 54.5% and above the
  approx. 54.5% consensus. Next report (December data) due 7 January 2027.
  Closed thread.
- **RESOLVED at edition 78, not re-touched since — October 2026 factory
  orders:** +1.0% m/m total (vs. approx. +0.4% consensus), ex-transportation
  +1.3%. Closed thread.
- **Closed thread at edition 61 — October 2026 US CPI:** headline CPI-U +0.4%
  m/m seasonally adjusted, core +0.3% m/m. **BLS published NO year-over-year
  figures** — a gap tied to the 2025 appropriations lapse, not yet recurred.
- **Closed thread at edition 64 — October 2026 US PPI:** headline final
  demand +0.3% m/m / +6.5% y/y; core +0.5% m/m / +4.9% y/y.
- **RESOLVED at edition 85, not re-touched since — November 2026 US PPI**
  (bls.gov, released 8:30am ET 15 Dec 2026): headline final demand -0.1%
  m/m, +5.7% y/y; core (ex-food, energy, trade services) +0.4% m/m, +4.9%
  y/y. Next PPI release (December 2026 data): Thursday 14 January 2027,
  confirmed via BLS's own 2027 release calendar.
- **September and October 2026 jobs reports — both closed threads:**
  September: nonfarm payrolls +29,000; unemployment 4.2%. October: nonfarm
  payrolls +165,000 (later revised to +144,000), unemployment 4.1%.
- **RESOLVED at edition 78, not re-touched since — November 2026
  employment situation report (released Friday 4 December 2026).** Headline
  nonfarm payrolls -6,000 (first decline since July 2026) against a
  pre-release consensus of approx. +90,000; unemployment rate fell to 4.0%
  from 4.1%. September payrolls revised down to +3,000; October revised to
  +144,000. **Standing lesson: the weak headline did NOT lower Fed hike odds**
  — read the whole report, not just the headline. **The December 2026
  employment situation report's release date is confirmed for Friday 8 Jan
  2027, 8:30am ET** (1 Jan 2027 itself a Friday federal holiday pushes the
  release past the usual first-Friday convention); it will carry annual
  seasonal-adjustment revisions. This falls inside the window for the edition
  covering the first NYSE session of January, which will also be the next
  monthly settled-facts audit edition.
- **RESOLVED at edition 82 — November 2026 CPI, released Thursday 10 December
  2026, 8:30am ET.** Headline CPI-U -0.1% m/m seasonally adjusted but +3.7%
  y/y — year-over-year reporting RESUMED after October's shutdown-related
  gap. Core CPI +0.2% m/m, +2.9% y/y. Next release (December 2026 data):
  Wednesday 13 January 2027.
- **RESOLVED at edition 86 — November 2026 advance retail sales**
  (Census Bureau, release CB26-203, released 16 Dec 2026): headline sales
  $748.7bn, "virtually unchanged" m/m but +6.2% y/y. Sub-component and
  consensus figures remain unobtainable (Annex B gap).
- **RESOLVED at edition 87, not re-touched at 88-93 — November 2026
  industrial production and the Philadelphia Fed's December Manufacturing
  Index.** Industrial production fell 0.1% m/m in November (October revised
  to -0.4%). The Philadelphia Fed's December Manufacturing Index fell to 2.3
  from November's 6.3, its fourth straight monthly decline though still
  positive, well below an approx. 12.0 consensus. **Standing lesson
  reinforced repeatedly: always sweep the full BLS/DOL/Census/Fed calendar
  for ANY release landing inside the window, not only the carried-forward
  checklist** — edition 93's own advance-goods-trade-balance and Dallas Fed
  finds are the latest instance.
- **RESOLVED at edition 88 — November 2026 export prices:** -0.7% m/m, +11.9%
  y/y, the largest 12-month rise since July 2022. Next release (December 2026
  data): Friday 15 January 2027. Closed thread.
- **RESOLVED at edition 88 — November 2026 housing starts and building
  permits** (Census Bureau/HUD, released 17 Dec 2026): starts fell 7.1% m/m to
  1,191,000 SAAR (-9.7% y/y); permits fell 8.2% m/m, also to 1,191,000 SAAR
  (-15.8% y/y, the lowest permits reading since April 2020) — the identical
  headline level for starts and permits is a genuine coincidence between two
  separately calculated series, confirmed via two independent sources.
  Single-family starts 786,000 (-6.5% m/m), permits 743,000 (-4.4% m/m);
  multifamily starts 389,000 (-8.9% m/m), permits 396,000 (-15.9% m/m).
  Completions figure not given in the release (Annex B). Next release: 20 Jan
  2027.
- **Weekly initial jobless claims — week ended 19 Dec (181,000, unchanged)
  is now settled history. Week ended 26 Dec had NOT yet been released as of
  edition 93's cutoff** — per TD Economics and Newsquawk calendars, it is due
  **Thursday 31 December 2026, 8:30am ET** (consensus approx. 190,000, prior
  181,000) and is NOT expected to be holiday-shifted this time (New Year's Day
  falls the following Friday, not the Thursday itself). Open for edition 94:
  try the direct dol.gov path first; the source's reliability has been
  inconsistent edition to edition.
- **RESOLVED at edition 88 via strong secondary/mirror corroboration — University
  of Michigan FINAL December 2026 consumer sentiment: 56.4** (prelim 55.7,
  November final 51.5); current conditions 52.9, expectations 58.7;
  year-ahead inflation expectations 3.5% (unrevised), long-run 3.2%. Not
  re-attempted at editions 91-93 (no new release inside the window).
- **RESOLVED at edition 88, single-sourced via a mirror — November 2026
  Conference Board Leading Economic Index: -0.5% m/m to 98.8** (2016=100;
  October revised to -0.2% from -0.3%). Coincident index +0.1% to 115.2,
  lagging index +0.2% to 121.3. Not re-attempted at editions 91-93 (no new
  release inside the window). **A general calendar sweep at edition 93
  independently found the Conference Board's December 2026 Consumer
  Confidence Index (released Tuesday 22 Dec 2026, before edition 91's window
  opened): 92.2, down a sharp 10.2pts from a revised 102.4 in November — the
  largest one-month drop since August 2021, missing every Bloomberg-surveyed
  estimate** (Present Situation 119.9, -11.4; Expectations 73.8, -9.2;
  12-month inflation expectations 5.4%, a third straight monthly decline but
  still elevated). **This print fell in the gap between editions 90 and 91's
  own windows and was not covered by either — not a published error (no
  figure was ever reported wrong), but a near-miss on window-boundary
  coverage worth a standing reminder: always check whether a release lands
  just before a window's stated start, not only inside it, when a research
  pass stumbles across one.** No further tracking needed on this specific
  print; it is now historical.
- **RESOLVED at edition 77, not re-touched since — November 2026 ADP
  National Employment Report:** +76,000 private-sector jobs. Superseded by
  December's report cycle; dropped granular tracking.
- **MBA weekly mortgage applications — RESOLVED at edition 82 via
  corroborated-secondary sourcing.** Week ended 4 December 2026: total
  applications -0.8% seasonally adjusted; 30-year fixed rate 7.35%. Not
  re-attempted at editions 83-93 (no new weekly release flagged as material);
  mba.org itself still returns HTTP 403 on direct fetch as of its last
  attempt.
- **General principle for everything still live: do not assume a routine
  macro-calendar fact from memory or from the prompt's own framing — verify
  it fresh from a primary source every edition, exactly like any other data
  point, until an entry below is marked SETTLED.** Per-bank status as of
  edition 93 (no central-bank decision fell inside this edition's window; all
  rows unchanged from edition 92):
  - **Federal Reserve:** target range **4.00%-4.25%**, hiked 25bp 9 Dec 2026
    (see the dedicated SETTLED entry above). Next meeting **26-27 January
    2027** (approx. 4 weeks out). Rate-path odds now approx. 88-89% for a
    further 25bp hike — a direct Kalshi API pull at edition 93, essentially
    unchanged from edition 92's 87-88%.
  - **Bank of Canada:** 25bp hike to 2.75% on 9 Dec 2026, confirmed directly
    via bankofcanada.ca. Next decision: **27 January 2027**.
  - **Bank of Japan: HIKED 25bp to 1.50% on 18 Dec 2026** (7-2 vote,
    dissenters Asada Toichiro and Sato Ayano preferring a hold), confirmed
    directly via boj.or.jp's own press release — Japan's highest policy rate
    since 1995, effective 21 Dec 2026. Next meeting: **21-22 January 2027**
    (a quarterly Outlook for Economic Activity and Prices meeting).
  - **Bank of England: HELD at 4.00%** on 17 Dec 2026, a tight 5-4 vote
    (Greene, Lombardelli, Mann and Pill dissenting for a hike to 4.25%),
    confirmed directly via bankofengland.co.uk. Next decision date: **4 Feb
    2027**. Last actual change remains +25bp, 5 Nov 2026.
  - **European Central Bank: HIKED 25bp on 17 Dec 2026** — deposit facility to
    **2.75%**, main refinancing to **2.90%**, marginal lending to **3.15%**,
    effective 23 Dec 2026 — its third 2026 hike. Lagarde gave no commitment to
    a fourth hike and is expected to step down **7 Feb 2027** (one secondary
    source said 8 Feb), with **Pablo Hernández de Cos confirmed as her
    successor**. Next meeting: **3-4 February 2027**. The policy-rate level
    itself remains live; re-verify each edition.
  - **Reserve Bank of Australia:** held at **4.85%** (7-8 Dec 2026, unanimous).
    Next meeting: **8-9 February 2027**.
  - **Swiss National Bank:** Held at **0.00%** at its final 2026 assessment
    (10 Dec 2026, 6th straight hold). **Next assessment: 18 March 2027.**
  - **Norges Bank: HELD at 4.50%** on 17 Dec 2026. Next decision date: **21
    January 2027**. Deeper statement language (vote detail, rate-path
    guidance) from the 17 Dec decision remains unsourced — low priority.
  - **Riksbank:** held at 2.00% on 16 Dec 2026 (last actual change +25bp on 4
    Nov 2026), **confirmed unanimous via its own 15 Dec board minutes
    (published 22 Dec 2026, resolved at edition 90)** — a previously untracked
    board change surfaced in the same document: Göran Hjelm succeeded Anna
    Breman as Deputy Governor, effective 2 Mar 2026 (Breman left to become
    Governor of New Zealand's central bank). Next decision **3 Feb 2027
    (meeting 2 Feb)** — settled.
  - **Banxico: HELD at 6.25%** on 17 Dec 2026, a 4-1 vote (Deputy Governor
    Jonathan Heath's sole dissent, wanting +25bp to 6.50%) — unchanged since
    edition 87. This was Heath's final meeting before his term ended 31 Dec
    2026. **Next decision date and Heath's successor both remain unsourced
    for an EIGHTH straight edition (87 through 93) — open for edition 94.**
    banxico.org.mx remained reachable at edition 93 but still carries no
    calendar/succession content on its homepage or the pages checked;
    Sheinbaum has said a nominee is being evaluated (unnamed "candidatas y
    candidatos," likely a woman) and may not reach the Senate until into
    2027; rumored names remain Édgar Amador Zamora, Maricarmen Bonilla and
    Alejandrina Salcedo, all unconfirmed. Banxico's minutes from the 17 Dec
    hold are due **7 January 2027**. Last actual change remains -25bp, 5 Nov
    2026.
  - **Government funding/shutdown status — RESOLVED at edition 83, closing
    the report's single most urgent live thread after escalating right up to
    the deadline.** The Senate passed the House's narrower continuing
    resolution 82-14 on Friday 11 December 2026; funds most of the government
    through **19 March 2027**. President Trump signed the bill Saturday 12
    December 2026. **Closed thread — do not re-derive.** The next funding
    cliff (19 Mar 2027) is far enough out to need no tracking yet.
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
  93's window** (Thu 24 Dec 20:00 ET through Mon 28 Dec 20:21 ET; Christmas
  itself, 25 Dec, is already resolved/closed history and fell on the previous
  edition's own publish date, not inside this window). **The next upcoming US
  market holiday is New Year's Day, Friday 1 January 2027 (both equities and
  bond market closed)** — this falls just past edition 93's window and will
  need an explicit NYSE-calendar check from whichever edition's window first
  reaches it.
- **The vendor-retroactive-revision trap family — MAJOR PROGRESS at edition
  93: two of the three open instances were explained/resolved, not merely
  flagged.** **Henry Hub (open since edition 91) is now EXPLAINED, not just
  flagged:** the large, confusing moves logged at editions 91-92 were caused
  by inadvertently comparing two different contract months across
  Wednesday/Thursday — the January contract (NGF7, Wed 23 Dec base $3.543)
  against the February contract (NGG27, which happened to print $3.125,
  matching the "Thursday" figure this report had published). True
  within-contract moves: NGF7 -2.79% to $3.444 (Wed→Thu); NGG27 -1.76% to
  $3.125 from its own $3.181 Wednesday base. **By Monday 28 Dec, NGF7 (Jan)
  had become an illiquid expiring contract (last print $2.949 on just 13
  lots) while NGG27 (Feb) was the operationally liquid front month, closing
  $2.746 (-12.1% vs. its own Thursday base)** — use NGG27 going forward as
  "front month" once NGF7's volume drops to a token level, and always pull
  the SPECIFIC contract-month ticker (e.g. `NGF27.NYM`, `NGG27.NYM`) rather
  than Yahoo's continuous `NG=F` series, which rolls between contracts without
  clearly flagging the roll. **Brent's Thursday 24 Dec move, previously
  published as -2.68% with an explicit caution flag over a header-vs-table
  mismatch, is now CORRECTED to approx. +0.17% (flat, $90.65→$90.80)** on a
  clean direct re-pull from Yahoo's chart API that also resolved the prior
  mismatch — see the edition 93 correction box/Annex A for the full
  disclosure. **Gold's two-vendor (Yahoo/Investing.com) gap narrowed to
  within 0.17% at edition 93 and is treated as resolved for now.**
  **MetalCharts.org is DROPPED as a source for gold/silver going forward**
  after edition 93 found a NEW internal day-labeling bug on top of its
  already-known dual-page-family inconsistency: its Monday 28 Dec
  "market-report" page referenced a "Friday" close for its % change
  calculation, but Friday 25 Dec was a market holiday with no close to
  reference — the site's own internal date logic is unreliable. **Silver's
  Yahoo-vs-Investing.com gap (approx. 0.7-0.8%) did NOT resolve at edition
  93 and remains open** — persisted across all three dates checked (23, 24,
  28 Dec), with no arbitrating third source found (Kitco and EIA/Trading
  Economics pages did not render usable historical data at fetch time). **LME
  copper's apparent publication lag, suspected at editions 91-92, is now
  EXPLAINED rather than assumed: Monday 28 Dec was a substitute Boxing Day
  holiday on the LME** (Boxing Day fell Saturday 26 Dec), confirmed directly
  via LME's own Notice 26/231 — a genuine market closure, not a vendor delay.
  westmetall.com's last valid settlement is Thursday 24 Dec ($11,946.00/t
  cash, $12,000.00/t 3-month); the next settlement is Tuesday 29 Dec,
  outside this window. **Standing lesson reinforced and refined: this family
  of vendor-inconsistency problems now has at least four distinct shapes
  (retroactive revision of a prior date; two pages from the SAME vendor
  disagreeing; a live snapshot header disagreeing with the vendor's own
  historical table; and, new at edition 93, two DIFFERENT contract months
  being inadvertently compared across adjacent sessions) — for any futures
  instrument, always confirm the SPECIFIC contract-month ticker being pulled
  on both the base and comparison dates, not just the instrument name.**
- **FX cross-vendor status: the DXY-specific internal-inconsistency trap
  (new at edition 87, recurred at 88, untestable at 89, clean at 90,
  untestable at 91, recurred in smaller form at 92) narrowed further at
  edition 93 to the closest the two vendors have agreed in many editions:**
  Yahoo's live Monday snapshot (106.363) and Investing.com's dated close
  (106.39) differed by only approx. 0.03pt (approx. 0.025%). EUR/USD
  (1.0669, -0.27%), GBP/USD (1.2773, -0.10%) and USD/JPY (162.76, +0.52%),
  all sourced to Investing.com, showed no equivalent cross-vendor gap this
  edition (Yahoo's FX chart API was not used as a direct cross-check this
  time because its daily "close" buckets roll over at 17:00 ET rather than
  calendar midnight, making day-to-day mapping ambiguous versus
  Investing.com's calendar-labeled rows — noted as a methodology choice, not
  a new problem). **Separately, Yahoo's own `chartPreviousClose` metadata
  field disagreed with its own historical-close series on every instrument
  checked this edition (DXY, WTI, Brent, Henry Hub, gold) — treat this field
  as stale/cached and always use the timestamped close series instead,
  regardless of instrument.** DXY remains this report's most persistently
  inconsistent single data point across vendors historically, even though
  this particular edition's gap was unusually small — continue flagging any
  discrepancy explicitly rather than silently picking one figure.
- **The CBOE delayed-quotes feed's percent-change-field bug did NOT recur at
  edition 93 — a FIFTH straight clean edition (89 through 93)** after the
  edition-88 recurrence broke the prior four-straight clean streak (84-87).
  All six series' hand-computed % changes matched the feed's own
  percent-change field exactly, and `last_trade_time` on every series read a
  genuine Monday 16:15 ET regular-session close (not a half-day this time) —
  continue hand-computing regardless of streak length in either direction.
  Edition 93's own session showed a split-tenor move: VIX/VIX9D spiked
  intraday then fully round-tripped lower by the close (front end reversing
  higher net on the day) while VIX3M/VIX6M/VVIX continued compressing to
  fresh lows — a genuinely new shape (front end and back end moving in
  opposite net directions on the same session), worth noting as yet another
  distinct pattern in this complex's history. **Access note: browser-style
  User-Agent, Referer and Origin headers again cleared a Cloudflare 403 on a
  plain `curl`**, consistent with recent editions' header requirements.
- **The Yahoo Finance duplicate-volume data-quality issue (first logged
  edition 65, recurred edition 67) was not specifically retested at editions
  74-93** — out of scope again, bypassed in practice by always computing %
  change from price levels by hand regardless.
- **Treasury par yields: home.treasury.gov's official daily par-yield-curve
  table continued to work cleanly at edition 93, now a THIRTEENTH straight
  edition as the preferred first-class source** (Monday 28 Dec: 2yr 4.85% flat,
  10yr 5.04% flat, 30yr 5.44% +1bp, vs. Thursday 24 Dec's clean 4.85%/5.04%/
  5.43% anchor, which re-confirmed exactly). Continue using home.treasury.gov
  as the first-class source going forward.
- **A markup-correctness self-check (`grep -n '</td><sup'`) caught three
  instances of an invalid-table-structure trap at edition 54, before
  rendering.** Editions 55 through 93 all ran the same proactive check and
  found ZERO instances for a THIRTY-NINTH consecutive edition.
- **The combined-sup-tag trap did NOT recur at edition 93 — a fourth straight
  clean edition (90 through 93)**, after edition 89's single recurrence had
  reset the "needed no fix" streak to zero (90 restarted it at one).
- **The stray-tilde trap stayed CLEAN at edition 93 — a SEVENTH straight clean
  edition** (87 through 93, following two straight catches at 85 and 86).
  Continue running `grep -c '~' briefing.html` before every render regardless,
  and continue describing any literal special character in prose rather than
  embedding the glyph or a backtick-quoted code span containing it.
- **The CFTC Asset-Manager-vs-Leveraged-Funds grouped-bar chart — no fresh
  report posted inside edition 93's window** (Socrata dataset's most recent
  `report_date_as_yyyy_mm_dd` remains 21 Dec 2026, consistent with the
  confirmed 30 Dec 2026 next-release date, which falls just outside this
  window). Last-known (21 Dec 2026) raw net-contract positioning, Asset
  Manager vs Leveraged Funds, standard consolidated codes: E-mini S&amp;P 500
  Asset Managers net long 899,685 (Leveraged Funds net short 376,183);
  Nasdaq-100 Asset Managers net long 74,413 (Leveraged Funds net short
  13,777); Russell E-mini Asset Managers net long 14,553 (Leveraged Funds net
  short 26,229) — unchanged from edition 91-92's own figures, no new report to
  re-test the "% of open interest" methodology inconsistency against.
- **The "named secondary outlet's own claim can be flatly wrong" trap family
  — the discipline (checking internal vote/date/attribution details, not
  just headline dates) remains standing practice.** Edition 93 applied a
  related discipline to AP's own Monday market-wrap text: AP's copy
  attributed part of the session's weakness to reports of US action
  concerning Cuba's drone and missile program, but an independent search
  found only pre-decision PLANNING-stage coverage dated 22-23 Dec — not
  confirmation that any action actually occurred. **Treat a wire service's
  own causal/driver framing with the same scrutiny as any other claim; a
  wire's index-close figures can be highly reliable while its stated "why"
  for a move is a separate claim requiring its own corroboration.** The
  arithmetic cross-check technique (verifying each session's reported index
  closes against the prior edition's own published closes by point-change
  arithmetic) was reused successfully again at edition 93: all four indices'
  Monday closes reconciled exactly against edition 92's own published
  Thursday closes, further corroborated by three independent outlets (AP,
  stl.news, swingfolio.com) citing identical figures — a separate Yahoo
  Finance item citing Dow 50,539.15 for "Dec 28" was identified as a
  stale-date republish of Thursday's own close and discarded.
- **A megacap multi-name earnings/complex cluster producing genuinely
  uncorrelated reactions is a standing, repeated pattern — track the actual
  outcome each time rather than assuming either pattern by default.** Edition
  93 showed the chip-equipment/chip-hardware complex split apart for a
  fifteenth distinct shape, this time a clean inversion of edition 92's own
  shape (equipment up, hardware/software down, having been the reverse at
  edition 92) — while quantum and cybersecurity showed yet another shape
  (quantum down hard, cyber genuinely flat/mixed, not an inverse rotation).
  Neither convergence nor divergence, and neither symmetric nor asymmetric
  movement within a converged cluster, is the default state for any cohort —
  verify each leg's both direction AND magnitude fresh every time.
- **A research pass's initial calendar framing can itself be wrong even when
  carefully worded (first logged at edition 91) — did not recur at edition
  93.** All four research briefs issued for edition 93 correctly framed
  Monday 28 Dec 2026 as an ordinary full regular session with no half-day or
  holiday designation, and no research pass flagged a contradiction. Keep
  treating a prompt's own calendar framing with the same scrutiny as any
  other claim regardless of this clean result.
- **A weekday-name slip can recur even after a long clean streak (first
  logged at edition 91, one clean edition logged at 92) — a second straight
  clean edition at 93, per the dedicated "Two header details" entry above.**
  Keep running the explicit `date -d` check every edition regardless of
  streak length in either direction.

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
  page rather than being pushed to a fifth. **Edition 93 WAS a spillover
  edition**, converging only after trimming Annex wording (see Production
  notes below).
- **Dates in the body: `d MMM yyyy`.** Day as written with NO leading zero,
  three-letter month, four-digit year — `9 Dec 2026` and `17 Dec 2026`, never
  `9 December 2026` and never `Dec 9`. A range inside one month states the
  month once: `3–4 Dec 2026`. A table's Date column may drop the year where
  every row is in the current year; the `d MMM` order never changes.

  **A weekday prefix does not exempt a date from this.** In the body write
  `17 Dec 2026`, or `Thu 17 Dec 2026` where the weekday earns its place,
  exactly as the window line already does.
- **The masthead is excluded and keeps its long form.** The `<h1>` and the
  `.meta` line beneath it — edition date, window, research cutoff, edition
  number — continue to read the long form, e.g. `Thursday 24 December 2026`.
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
  still get the number right if you do include one.** Edition 93's two charts
  both correctly cited the shared stockanalysis.com source number ([4]) in
  both axis labels. **Never use a letter suffix to disambiguate a citation —
  always mint a new integer.** Annex C numbers do not need to be contiguous.
  **Reusing the same Annex C number for multiple figures citing the same
  outlet/method is fine and recommended** — `check_refs.py` only checks
  presence/absence, not uniqueness of use. **Annex C numbering restarts at
  [1] fresh each edition** (each PDF is a standalone document) — do not try
  to continue numbering from the previous edition.
- **Structure:** correction box (only when there is one) → 60-second read
  (5 ranked items) → 1 Market recap, **including sector performance** → 2
  Equities and earnings (LEAD, **single stocks only**) → 3 Macro, policy and
  rates (condensed; policy-rate table + prose) → 4 Commodities and FX (hard
  assets + FX only) → 5 Derivatives, volatility and positioning (condensed,
  no credit) → 6 The day ahead → Annex A (assumptions, status, and the full
  record of any correction) → Annex B (what could not be verified) → Annex C
  (sources) → Method note. **Do not duplicate the day-ahead calendar as both
  a prose paragraph and the Section 6 table.** **Lesson from edition 76,
  reused successfully at editions 77-93: the Section 6 day-ahead table
  should not re-state information that's already in Section 3's policy-rate
  table either** — when many central-bank decisions cluster in the same
  forward window, list them as one consolidated row pointing back to Section
  3's table (current rates, exact dates) rather than repeating each bank's
  current rate across both sections.
- **The disclosure box is a correction box.** What stays on page 1 is
  **corrections only**: a figure published in an earlier EDITION'S PDF that
  turned out to be wrong, or a premise-level correction. **Omit the box
  entirely on an edition that corrects nothing**, which will be most of them.
  Edition 93 DID carry a correction box (the Henry Hub contract-mixing
  explanation and the Brent Thursday-figure correction, both against edition
  92's own published figures).
- **All sector and ETF material belongs to Section 1 — by request since
  edition 49.** Section 1 keeps its snap-grid tiles and recap paragraph and
  gains the sector-ETF chart plus the narration of how each sector did in
  the session. **Section 2 is purely single-stock**.
- **Section 3 carries a central-bank policy-rate table.** Columns: **Central
  bank | Policy rate | Last change | Next decision**. The Fed goes first,
  then whichever of the BoE, BoJ, ECB, SNB, Norges Bank, Riksbank, RBA, BoC
  and Banxico the window actually touches — eight to ten rows is the working
  range. **Edition 93 used the full 10-row table again; only Banxico's own
  "next decision" cell remains unavailable and correctly marked so rather
  than dropped, per the Annex B convention** (all other banks' next-decision
  dates are now resolved, closed threads).
- **Charts: two fixed, a third only when earned — changed at edition 49.**
  The **sector-ETF performance chart always goes in Section 1**, and the
  **single-stock movers bar always goes in Section 2**. Neither may
  duplicate a table. A **third chart is allowed only when positioning or
  volatility is genuinely the day's dominant story** and goes in the section
  it belongs to. **Edition 93 did not use one** — the VIX complex's
  split-tenor move was notable but not judged the day's dominant story (the
  China tariff-truce confirmation and the Henry Hub/Brent sourcing
  corrections were), and no fresh CFTC data existed inside the window.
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
  through 93.
- Where sources disagree, use the more authoritative one **and** disclose
  the disagreement. AP's "How major US stock indexes fared" and the Reuters
  market wrap are normally the most reliable for index closes — but check
  they're actually indexed for the target date before relying on them.
  **Edition 93 found AP's wrap WAS indexed and cross-corroborated cleanly
  (stl.news, swingfolio.com) for the just-closed Dec 28 session** — a
  cleaner outcome than edition 91's own experience, where the wrap was not
  yet indexed at research time.
- Watch for date confusion: aggregators routinely republish the prior
  session's data under the current date, and search-engine results can
  surface a different YEAR's coverage of what looks like the same calendar
  date. Always check a dated article's own claimed magnitude AND direction,
  and its stated YEAR, against the underlying price-history table or primary
  filing, not just its date. **Edition 93 hit this again: a Yahoo Finance item
  titled "Stock Market News for Dec 28" cited Dow 50,539.15 — that figure
  exactly matches Thursday 24 Dec's own close, confirming a stale-date
  republish, caught by cross-checking against the Dow's own point-change
  arithmetic rather than trusting the headline date.**
- Run a dedicated verification pass on any figure two research passes
  disagree on, or any single surprising/highly-consequential finding, before
  publishing. **Edition 93 applied this to: the Henry Hub contract-mixing
  discovery (traced to a specific root cause rather than left as a flagged
  anomaly); the Brent Thursday-figure correction (re-pulled directly rather
  than assumed from the prior caution flag); and AP's own Cuba-related driver
  claim (corroboration attempted and found insufficient, disclosed
  explicitly rather than either asserted or silently dropped).**
- **Premarket is not the close, and the close is not the after-hours
  earnings reaction — and an after-hours reaction does not necessarily hold
  into the next regular session.** Oracle remains the clearest multi-edition
  example on record (see the dedicated Standing Facts entry).
- **FX cross-vendor status and the CBOE feed's failure-pattern history are
  both tracked in ONE place each under Standing Facts above.**
- Cross-check every inline `[n]` reference against Annex C (and vice versa)
  programmatically once source counts climb past approx. 30 — **and
  regardless of count whenever any table cell cites more than one source, or
  whenever ANY bullet/prose sentence cites more than one source**. Edition 93
  landed 22/22 clean on its final `check_refs.py` invocation, with zero
  combined-sup-tag and zero `</td><sup` instances found by the dedicated greps
  either. Re-run `check_refs.py` after every fix, not just once at the end.
- Run `grep -c '~' briefing.html` before rendering (expect 0). **Edition 93
  found zero stray tildes on the first check**, a seventh straight clean
  edition (87-93).
- **When a company's actual reported earnings figures are unobtainable via a
  name search or the company's own IR site, go STRAIGHT to a direct SEC
  EDGAR CIK-based 8-K lookup rather than treating it as a fallback of last
  resort.** Reused at edition 93 for Rubrik (CIK 0001943896) and Ciena (CIK
  0000936395), both re-confirming no new 8-K.
- **When a Federal Register document keeps truncating on a single long
  fetch, retry as a paginated/ranged fetch of the API endpoint rather than
  the same long fetch again.** Not needed at editions 82 through 93.
- **A primary document (a court opinion, a central bank's own press release,
  an official calendar page, a futures contract's own specific ticker) is
  directly fetchable far more often than this report used to assume — don't
  settle for "consistent secondary coverage" if a primary document is
  plausibly reachable, and don't settle for a continuous/rolled series if the
  specific contract-month ticker is plausibly reachable.** **Edition 93
  reused this discipline for Census Bureau's own goods-trade-balance PDF and
  the Dallas Fed's own Texas Manufacturing release, both fetched and read
  directly, and extended it to Henry Hub by pulling the specific NGF27/NGG27
  contract tickers instead of the continuous NG=F series — which is what
  surfaced the contract-mixing root cause.** Banxico's own site remained
  reachable but without the specific content sought, continuing the pattern
  that this technique's success rate varies institution to institution and
  page to page even on a reachable site.
- **NEW at edition 78 — when trimming a CSS multi-column Annex block
  (`.cols2`/`.cols3`) for page budget, cut actual words/characters from the
  remaining entries, not just the count of entries.** **Reused at edition 93:
  a phantom-stranding case (see Production notes below) was resolved by
  shortening wording across every Annex A/B bullet and every Annex C source
  entry, not by deleting any entry.**
- **NEW at edition 79 — before trimming a stranded Annex block any further,
  check first for bullets that merely restate a table Note cell or an inline
  prose sentence found elsewhere in the document; cut these outright rather
  than just shortening their wording.** Not needed at edition 93 (every Annex
  A/B bullet trimmed carried information not otherwise stated).
- **NEW at edition 80 — a "phantom stranding" (only a small trailing element
  falls to the next page despite ample visible white space remaining) is a
  DIFFERENT failure shape from a genuinely overflowing column block, and
  needs a correspondingly smaller fix.** **Triggered again at edition 93, in
  a larger-than-usual form: roughly HALF of Annex C (entries 12-22) plus the
  Method note stranded alone on page 5 despite ample white space on page 4.**
  Resolved the same way as previous instances — shortening wording across
  Annex A, B and C (not deleting any entry) — but this instance needed more
  aggressive trimming across all three annexes than the single-paragraph fixes
  seen in prior editions, confirming the fix scales to a larger stranded
  block without needing a different technique.

## Known-hard-to-source (expect to mark unavailable, or use the workaround below)
- **VVIX, VIX9D, VIX6M, SKEW, MOVE index, CBOE daily put/call ratio:** try
  CBOE's own `cdn.cboe.com` (redirects to `cdn-api.cboe.com`) delayed-quotes
  JSON endpoint first, under the `quotes/` path with a leading underscore
  (e.g. `_VIX.json`). The feed's exact access requirements keep shifting
  edition to edition — browser-style User-Agent + Referer + an explicit
  Origin header continues to clear a Cloudflare 403 as of edition 93.
  **Edition 93's own session (CBOE feed, Monday 28 Dec regular close, all six
  series' `last_trade_time` reading 16:15:01 ET except SKEW at 17:00:20,
  normal):** VIX 15.43 +4.12%, VIX9D 13.37 +14.18%, VIX3M 18.25 -2.46%, VIX6M
  20.95 -0.90%, VVIX 78.61 -0.64%, SKEW 153.73 +0.89% (all hand-computed and
  matching the feed's own percent-change field exactly — a fifth straight
  clean edition for that bug). A split-tenor move: front end spiked intraday
  then fully round-tripped lower by the close even as the belly/back end and
  vol-of-vol kept grinding to fresh lows.
- **Dated GICS 11-sector tables / same-day sector performance:**
  Stockanalysis.com's ETF price-history pages return same-day closing price
  and % change for the SPDR Select Sector ETFs — the standing default.
  **Edition 93 fetched all 11 directly again** (4 of 11 closed higher, one
  exactly flat): Energy (XLE) +0.35%, Consumer Staples (XLP) +0.31%,
  Materials (XLB) +0.28%, Real Estate (XLRE) +0.02%, Industrials (XLI) 0.00%
  (exactly flat — see the dedicated "Two header details" entry on the breadth
  self-check's new three-way-tally refinement), Health Care (XLV) -0.07%,
  Technology (XLK) -0.13%, Utilities (XLU) -0.14%, Financials (XLF) -0.21%,
  Consumer Discretionary (XLY) -0.42%, Communication Services (XLC) -0.87%.
  Eight of the eleven figures cross-checked exactly against swingfolio.com's
  own sector recap; XLRE, XLU and XLV remain single-sourced to
  stockanalysis.com this edition.
- **NYSE/Nasdaq closing breadth:** not obtainable as an official statistics
  table. The "X of 11 sectors closed higher" sector-ETF read remains the
  best available breadth proxy (**4 of 11 at edition 93, with 1 exactly
  flat** — confirmed via a plain recount of the listed sector figures).
- **Dealer gamma:** zerogex.io remains mostly unusable for single names
  (re-confirmed at edition 93 — NVDA/SPY/QQQ single-name links exist but
  render no populated data), though SPX-level gamma DID render real,
  non-placeholder data at edition 93 (call wall 7,400→7,500 as spot rose
  7,396→7,419, gamma flip approx. 7,346-7,348, flat all session, explicitly
  labeled "modeled, not directly observed"). **optioncharts.io continued to
  publish usable, dated single-name options data at edition 93** (30-day IV
  and put/call-by-volume ratios for NVDA, AMD, AVGO, SMCI, DELL, HPE, ORCL,
  RBRK and ANT, all dated "Dec 28, 2026" in the page's own text); Anthropic's
  (ANT) page showed a 0% IV rank, consistent with its still-short listing
  history (confirmed via Nasdaq Trader notice DTN2026-28: ANT began trading
  19 Nov 2026). marketrebellion.com was not re-attempted this edition; treat
  its availability as inconsistent edition to edition rather than a reliable
  standing source.
- **Official CME FedWatch probabilities:** direct fetch again failed at
  edition 93 (unreachable, as at every edition tried so far, HTTP 403).
  **Kalshi's own trade-api, queried directly** (`api.elections.kalshi.com/
  trade-api/v2/markets?event_ticker=KXFEDDECISION-27JAN`, cross-checked for
  liveness via 24-hour trade volume — 154,171 contracts at edition 93,
  confirming a live, liquid market even where metadata timestamps looked
  older) **remains the preferred technique**, returning approx. 88-89% for a
  25bp January 2027 hike at edition 93 (essentially unchanged from edition
  92's 87-88%). Keep trying a direct CME fetch each edition too, as the
  26-27 Jan meeting approaches, in case it becomes reachable.
- **Official CME/ICE/Comex settlement prices:** frequently unobtainable via
  direct fetch; Yahoo Finance futures price-history pages remain the
  reliable workaround for WTI/Brent/Henry Hub, but **as of edition 93, always
  pull the SPECIFIC contract-month ticker (e.g. `NGF27.NYM`, `NGG27.NYM`,
  `CLG27`) rather than the continuous `CL=F`/`NG=F`/`BZ=F` series when a
  roll is plausible** — this is what surfaced and resolved the Henry Hub
  contract-mixing root cause this edition. **westmetall.com (LME copper) at
  edition 93: Thursday 24 Dec's figures remained the last valid settlement
  ($11,946.00/t cash, $12,000.00/t 3-month); Monday 28 Dec had no settlement
  at all, now EXPLAINED directly via LME's own Notice 26/231 as a substitute
  Boxing Day holiday** (Boxing Day fell Saturday 26 Dec) — not a publication
  lag as previously suspected. Next settlement: Tuesday 29 Dec 2026, outside
  this window.
- **Official Treasury par yields:** RESOLVED at edition 81, confirmed clean
  for a THIRTEENTH straight edition at 93 via home.treasury.gov's own daily
  par-yield-curve table (2yr 4.85% flat, 10yr 5.04% flat, 30yr 5.44% +1bp for
  28 Dec, from Thursday's clean 4.85%/5.04%/5.43% anchor, which matched
  exactly) — the standing first-class source ahead of FRED.
- **CFTC CoT:** publishes per its own release-schedule page (confirmed
  directly at edition 92: December's dates are 4, 11, 16, 18, 23, 30 — no 25
  Dec entry ever existed). CFTC's standard web page remains
  Cloudflare-challenge-blocked; CFTC's own public Socrata API
  (publicreporting.cftc.gov, dataset `gpe5-46if`) remains the reliable
  default workaround. **Edition 93 confirmed no new report posted inside its
  window (most recent `report_date_as_yyyy_mm_dd` is still 2026-12-21),
  consistent with the next report being due 30 Dec 2026, just outside this
  window.** Use raw net-contract counts (directly comparable period to
  period) rather than "% of open interest" until the edition-91 methodology
  inconsistency is resolved.
- **GBP/USD, EUR/USD, USD/JPY, DXY cross-vendor status — see the dedicated
  Standing Facts entry.** Edition 93: DXY 106.39 (Investing.com, +0.31% vs.
  the published Thursday anchor of 106.06), with Yahoo's live snapshot
  (106.363) within approx. 0.03pt — the closest the two vendors have agreed
  in many editions. EUR/USD 1.0669 (-0.27%), GBP/USD 1.2773 (-0.10%), USD/JPY
  162.76 (+0.52%), all via Investing.com with no equivalent cross-vendor gap
  checked this edition.
- **Gold/silver clean close on a non-event day:** USAGOLD remains a confirmed
  permanent standing gap, not attempted since edition 39. **MetalCharts.org
  is now DROPPED as a source after edition 93 found a new internal
  day-labeling bug on top of its already-known dual-page-family
  inconsistency** (see the dedicated vendor-revision-trap entry above). The
  Yahoo Finance / Investing.com futures pair is now the standing default for
  gold, reconciling within 0.17% at edition 93; silver's own Yahoo/Investing
  gap (approx. 0.7-0.8%) remains open and unresolved.
- **China CPI/PPI (monthly), China Q3 GDP, US GDP/PCE/import-export
  prices/industrial production, University of Michigan consumer sentiment,
  China's October PMI, the November 2026 Philadelphia Fed survey, Q3 2026
  GDP second/third estimates + corporate profits, October/November 2026
  durable goods orders, the 25 Nov 2026 Beige Book, the November 2026
  Richmond Fed Manufacturing Index, the November 2026 ISM Manufacturing and
  Services PMIs, October 2026 factory orders, November 2026 CPI/retail
  sales/industrial production, the December Philadelphia Fed Manufacturing
  Index, November 2026 export prices/housing starts/permits, November 2026
  PCE/core PCE, November 2026 new home sales, and now November 2026 advance
  goods trade balance and the December 2026 Dallas Fed Texas Manufacturing
  Outlook (both resolved at edition 93):** all closed threads — see Standing
  Facts above. UMich final December sentiment and the Conference Board's
  November LEI are both resolved via strong secondary corroboration; the
  Conference Board's December Consumer Confidence Index was also
  independently found at edition 93 (see the dedicated Standing Facts entry)
  though it predates this report's own window and needed no fresh sourcing.
  November housing completions remain unavailable (Annex B). Jobless claims
  (week ended 26 Dec) remain due 31 Dec 2026, not yet released as of edition
  93's cutoff.
- **Henry Hub natural gas:** **the front-month contract ROLLED from NGF7
  (January) to NGG27 (February) between editions 92 and 93** — confirmed via
  direct volume comparison (NGF7's Monday volume fell to 13 lots vs. NGG27's
  1,923). Always pull the specific contract-month ticker rather than Yahoo's
  continuous `NG=F` series, which rolls without clearly flagging it; this is
  what resolved two editions' worth of flagged anomalies at edition 93 (see
  the dedicated vendor-revision-trap entry above). EIA's daily Henry Hub spot
  series (eia.gov/dnav/ng/hist/rngwhhdD.htm) had no update past 22 Dec at
  edition 93's fetch time — useful for directional confirmation only, not as
  an arbitrating source for an exact daily print.
- **Philadelphia Fed Nonmanufacturing Business Outlook Survey:** resolved at
  edition 27. Closed thread.
- **VIX options volume from Cboe's US Options Daily Market Statistics page:**
  substantially resolved at edition 29. **A market-wide options put/call
  ratio remained unobtainable for Monday 28 Dec specifically at edition 93**
  — Cboe's own daily statistics page returned no data for the date (likely a
  holiday-week publishing lag); the last available reading (22 Dec, via a
  cmelitegroup.com aggregator citing Cboe data) was total P/C 0.89, index P/C
  1.04, equity P/C 0.57 — reported as "last available," not as Monday's own
  reading.
- **Weekend equities catalyst: 13F filings.** Closed at edition 65. Next
  13F deadline is mid-February 2027 (Q4 2026 data).
- **A historical-average FOMC-day move benchmark** has not yet been sourced
  in any edition to date (tried and failed at edition 22, not attempted
  again since).
- **CFTC total open interest by instrument/date:** fully resolved at edition
  34, updated with fresh data at editions 78, 83, 86, 88-89 and 91. No fresh
  data to update at edition 93 (no new report posted inside its window).
- **Named-desk confirmation of individual index-fund passive-flow figures**
  tends to come from independent research Substacks/blogs rather than a
  sell-side desk by name — treat as citable but note it's not a
  bulge-bracket named source.
- **Analyst price targets on NVDA/AMD/AVGO:** the dry spell fully closed out
  as of edition 84. No new dated analyst action of any kind (upgrade,
  downgrade, or price-target change) on any tracked name was confirmed at
  edition 93 despite a dedicated search, consistent with a quiet
  between-reporting-seasons period.
- **Single-aggregator-only movers lists need individual verification.**
  Edition 93 continued this discipline, individually re-verifying each
  tracked ticker via stockanalysis.com history tables (and SEC EDGAR
  CIK-based lookups for Rubrik/Ciena specifically); several smaller-cap
  movers (NLST, YOU, CIFR, BOOT, AGLT, BILI, QNT, XXI) were sourced only to
  swingfolio.com and flagged as lower-confidence rather than individually
  re-verified, consistent with the standing discipline of disclosing
  single-sourced figures rather than silently upgrading their confidence.
- **The DOL's weekly initial-jobless-claims release document** — not
  re-attempted at edition 93 since no new release fell inside its window
  (the week-ended-26-Dec print is due 31 Dec 2026, confirmed via TD
  Economics/Newsquawk calendars rather than a direct dol.gov fetch this
  time). **Open for edition 94: try the direct dol.gov path first for the
  week-ended-26-Dec release.**
- **federalregister.gov's direct search interface remains blocked**
  (first logged at edition 48). **The Federal Register's own developer API
  (`federalregister.gov/api/v1`) remains the clearly-established first
  approach whenever the search UI is blocked.** Not needed again at editions
  82 through 93.
- **SEC EDGAR's `cgi-bin/browse-edgar` company-search page (filtered by CIK
  and form type 8-K) is a highly reliable, fast way to confirm both WHETHER
  a company has reported on a given date and to find the accession number
  for the underlying exhibit — though a NAME search can still miss a filing
  a CIK search would find, or worse, return a different (legacy/inactive)
  entity's CIK entirely.** Edition 93 used it again for Rubrik (CIK
  0001943896, confirmed still no new 8-K since 30 Nov) and Ciena (CIK
  0000936395, confirmed still no new 8-K since 10 Dec) — neither filing
  status explains its respective session's move.
- **ECB's current policy rate — remains LIVE** (deposit 2.75%, main refi
  2.90%, marginal lending 3.15%, effective 23 Dec 2026), unchanged since
  edition 87, no contradiction found at edition 93. **The Council's next
  meeting date (3-4 Feb 2027) remains closed, do not re-derive the date;
  only the policy-rate level itself is the live item to re-verify each
  edition.**
- **NFIB Small Business Optimism Index:** nfib.com returned HTTP 403 at
  edition 62; Trading Economics worked as a fallback, carrying the October
  reading (97.8). Not re-attempted since (no new monthly release inside any
  recent window).
- **Banxico's current rate and next policy-decision date:** HELD at 6.25% on
  17 Dec 2026 (4-1 vote, Heath's final dissent) — unchanged since edition 87.
  **The next decision date and Heath's successor both remain unsourced for an
  EIGHTH straight edition (87 through 93) — open for edition 94; Banxico's
  minutes from the 17 Dec decision are due 7 January 2027, a potential
  vehicle for new succession color.**
- **Riksbank's December vote split and next decision date — BOTH remain
  CLOSED THREADS, unchanged and not re-touched since edition 90.**
- **A primary Supreme Court slip opinion is directly fetchable when a case
  name and docket number are known: `supremecourt.gov/opinions/<term>pdf/
  <docket>_<hash>.pdf`, readable via `pdftotext`.** Technique proven at
  edition 81; not needed again through edition 93.
- **An official body's own calendar/schedule page, fetched directly, can
  resolve a long-unconfirmed date thread.** Proven repeatedly across many
  editions. **Edition 93 reused this for the Census Bureau's own
  goods-trade-balance release and the Dallas Fed's own Texas Manufacturing
  Outlook, both fetched and read directly — while Banxico's own site, newly
  reachable since edition 92, still did not carry the specific content
  sought, now across eight straight editions.** Standing guidance
  reinforced: try the direct fetch first, but success rate varies institution
  to institution and is not guaranteed even for a body that has worked
  directly in a prior edition, and a site becoming reachable does not
  guarantee it carries the specific content sought.
- **A prediction market's own trade-api, queried directly, can be a
  materially better rate-odds source than either a blocked exchange page
  (CME FedWatch) or a secondary citation of one** (first proven at edition
  92, reused successfully at edition 93 — Kalshi's trade-api, cross-checked
  via 24-hour trade volume for freshness, gave a live approx. 88-89% reading
  for the Jan 2027 FOMC hike odds).
- **Oracle's own investor-relations press releases, hosted on q4cdn.com and
  linked from the JS-rendered investor.oracle.com landing page, ARE directly
  fetchable once the underlying PDF/exhibit URL is located.** Not needed
  again at editions 88-93 (Oracle's core figures are fully settled); the
  technique remains available for any future earnings-release sourcing
  problem of the same shape.
- **A primary legislative/regulatory story, or a fast-moving government
  announcement, can be reconstructed from a cluster of independently-sourced
  wire-syndicated news articles even when no single primary government
  source is directly fetchable or shows the action yet.** Proven at editions
  90-91; **reused again at edition 93 for China's MOFCOM confirmation of the
  tariff-truce extension** (ITV News, China Daily HK and Al Jazeera, all
  cross-checked against stockanalysis.com, with no single MOFCOM/Xinhua
  primary-source page directly fetched) — when a government tracking page
  shows blank/no-session results or is simply unreachable, and strong
  independent wire corroboration exists, trust the corroborated wire
  reporting rather than treating the blocked or blank government page as
  authoritative silence.
- **A wire service's own stated driver/causal claim for a market move is a
  separate claim from its index-close figures and needs its own
  corroboration — NEW discipline applied at edition 93.** AP's own index
  closes for Monday 28 Dec were highly reliable (triple-corroborated), but
  its claim that travel stocks fell on reports of US action concerning Cuba
  was NOT independently corroborated beyond pre-decision planning coverage —
  disclosed explicitly in the briefing and Annex A rather than either
  asserted as fact or silently dropped. Apply the same scrutiny to any wire
  service's stated "why" for a move going forward, independent of how
  reliable that same wire is for the underlying price figures.

## Production notes (technical)
- Charts: matplotlib → PNG, referenced from HTML. **Figsize should scale to
  the chart's category count, not use one fixed size for everything.** Use
  `(9.8, 1.55)` as the baseline for an 11-category sector-ETF-proxy panel,
  but **default to `(9.8, 1.75)` for any 11-category sector panel going
  forward**, per the theory (confirmed across many editions) that the
  trigger is category count, not value clustering. **Default to pad_frac=0.30**
  for the sector-ETF panel regardless of height — **edition 93 used this
  default again for its own 11-category panel (4 of 11 ETFs higher, one
  exactly flat) and rendered cleanly on the first attempt.** For a movers
  chart, pad_frac in the 0.18-0.30 range depending on clustering — **edition
  93 used pad_frac=0.22 for a 10-category panel spanning +13.13% to -6.39%
  (ratio approx. 2.05x, well under the approx.-5x capping threshold),
  rendering cleanly on the first attempt.** **Always render and visually
  inspect (via the Read tool) the actual PNG at or near full resolution
  before embedding it** — edition 93's two charts both rendered clean on the
  first attempt with no label overlap and correctly cited the shared Annex C
  source [4] in both axis labels.
- **Capped-outlier label-overlap fix (from edition 45):** shorten the
  per-bar suffix to a single trailing asterisk and add one footnote to the
  chart's x-axis label instead. No edition since 45 has actually needed
  outlier capping; edition 93's approx. 2.05x ratio remained far under the
  approx.-5x threshold, same as most recent editions.
- **A grouped (two-series) horizontal bar chart — needed for the CFTC
  Asset-Manager-vs-Leveraged-Funds positioning chart — requires custom chart
  code.** Built at editions 44, 49, 54, 65, 78, 83; **not needed at editions
  84 through 93** (no fresh CoT data existed inside edition 93's window). A
  figure-level legend (`fig.legend(..., loc="lower center",
  bbox_to_anchor=(0.5, 0.0))` combined with `fig.tight_layout(rect=(0, 0.12,
  1, 1))`) remains the pattern to reuse next time a fresh CoT report becomes
  the dominant story.
- PDF: HTML → Chromium print-to-PDF via Playwright. Launch Chromium with an
  explicit `executablePath` and `--no-sandbox`. Do not run `playwright
  install`.
- Set margins in **exactly one place** — either the CSS `@page` block or the
  Playwright `page.pdf()` margin option, never both. Edition 93 used the
  established `page.pdf()`-only pattern again with no issue.
- **At most ONE forced `page-break-before` in the whole document:
  immediately before Annex A — and on a spillover edition, none at all.**
  **Edition 93 WAS a spillover edition** — sections 1-6 spilled onto page 4
  (the tail of the day-ahead table plus the sector-setup bullets), the single
  `pagebreak` div was deleted, and the annex converged below the spillover on
  page 4 after a further trim (see below). **Checklist reminder: run `grep
  -c 'class="pagebreak"'` right after drafting, before the first render** —
  the count should be 1 (non-spillover) or 0 (spillover; delete it only after
  a first render actually shows the spillover shape).
- **MAJOR LESSON from edition 60, reinforced repeatedly since: a CSS
  multi-column block can strand ANY of Annex A, B or C, the specific culprit
  varies edition to edition, and the highest-leverage fix also varies.**
  **Edition 93 hit an unusually LARGE phantom-stranding case** — roughly half
  of Annex C (entries 12-22) plus the Method note stranded alone on page 5
  despite ample white space on page 4. Resolved by shortening wording across
  every Annex A, B and C entry (cutting actual words, not entry count, per
  the edition-78 lesson), not by deleting any content — a larger-scale
  application of the same fix seen in smaller form at editions 80, 85, 86,
  89, 90 and 91. `column-fill`'s default (`balance`) remains the right
  choice; the `auto` experiment from edition 60 remains reverted.
- **Every table's header row goes in `<thead>`, so a table that runs onto a
  second page repeats its header there.** The stylesheet carries
  `table thead { display:table-header-group; }` and `table tr
  { break-inside:avoid; }`.
- **A markup-correctness trap, logged at edition 47: nest every
  `<sup class="ref">` tag inside a `<td>...</td>` pair, never as a sibling of
  one inside a `<tr>`.** Editions 55 through 93 all ran the proactive grep
  and found zero instances, a THIRTY-NINTH consecutive clean sweep.
- **A DIFFERENT, newly-caught markup trap at edition 81: never combine two
  citation numbers inside one `<sup class="ref">` tag.** `check_refs.py`'s
  regex only matches one bracketed number per tag, so a combined tag
  silently fails to register either citation as "used." Clean again at
  edition 93 — a fourth straight clean edition (90 through 93) — keep running
  the dedicated grep unconditionally every edition regardless of recent
  streak length.
- Always verify the render: `pdftoppm -png -r 100` (or similar) and actually
  read the page images before delivering. **Edition 93 needed TWO renders**:
  the first draft came back at 5 pages, sections 1-6 spilling onto page 4
  (the day-ahead table's tail and the sector-setup bullets) with the forced
  `pagebreak` div still pushing the annex to a fifth page — the standard
  first-render spillover signal, not itself an error. Deleting that single
  div converged cleanly to 4 pages, but with roughly half of Annex C plus the
  Method note initially stranded alone on page 5 before a wording-trim pass
  (applied before the second render) fixed it. Trimming wording across Annex
  A, B and C (without deleting entries) and re-rendering converged cleanly
  to 4 pages with visible white space to spare. Final source count 22/22
  clean, zero stray tildes, zero combined-sup-tag and zero `</td><sup`
  instances, all on the first check. Recent render-count history: 89 two
  renders (spillover); 90 two renders (spillover); 91 three renders
  (spillover, then Method-note phantom-stranding); 92 two renders (spillover
  only, no stranding); 93 two renders (spillover; the wording-trim fix for
  the large phantom-stranding case was applied before the second render,
  which then converged cleanly).

### Working settings (current baseline — retightened at edition 39 under
genuine evidence of overflow; confirmed stable across many editions' genuinely
different content volumes. Treat as the durable default; the lever to pull on
a high-volume or overflowing day is first checking for duplicated content
across sections, then merging/trimming redundant content, then considering a
citation-count-AND-wording reduction or cutting a third chart entirely — not
loosening the CSS further.)
- Letter size. Body **8.0pt** / line-height **1.20**, serif; `p`
  margin-bottom **2.4px** (matching the template baseline; editions 82
  through 93 all used this unchanged — content/annex/chart fixes, not CSS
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
  reused at editions 77-93: when many central-bank decisions cluster in
  the forward calendar, consolidate them into one Section 6 row rather than
  repeating Section 3's per-bank detail.** An optional "Commodities &amp; FX
  levels" table (combined commodities/FX/Treasuries, 10-17 rows) is the
  standing default primary table for Section 4; **edition 93 used 12 rows**
  (WTI, Brent, Henry Hub, gold, silver, LME copper cash+3-month, DXY,
  EUR/USD, GBP/USD, USD/JPY, combined Treasury row), with LME copper's two
  rows marked "no settlement" (holiday-explained) rather than dropped.
- **Edition 88 needed only one render to converge; 89 and 90 each needed two
  (both spillover cases); 91 needed three (spillover, then a Method-note
  phantom-stranding case); 92 needed two (spillover only, converged cleanly);
  93 needed two (spillover, then a large phantom-stranding fix applied before
  the second render).** Reinforces yet again that page pressure tracks how
  the draft was written more than how much news there was to cover. Resist
  the temptation to loosen the CSS baseline further in response to any
  single edition's render count or page shape — in either direction.

**Chart selection guidance.** Placement is not editorial for the first two
charts:

- **Sector-ETF performance chart → Section 1 (Market recap), every
  edition.** Same-day closes by default. **Edition 93 used a single-day
  bar**: 4 of 11 sectors higher, one exactly flat (Industrials) — Energy
  (+0.35%) and Consumer Staples (+0.31%) led, Communication Services
  (-0.87%) the laggard. Used the default taller 1.75in figsize and pad_frac
  0.30, rendered cleanly on the first attempt.
- **Single-stock movers bar → Section 2 (Equities), every edition.**
  **Edition 93 used 10 categories** (USAR, DLTR, LRCX, MU, TSLA, RH, SMCI,
  IONQ, RGTI, MRNA) — spanning the rare-earth/export-curb theme, the
  chip-equipment rally, the AI-hardware/software and quantum declines, and a
  Big Tech pullback; CIEN, RBRK, NVDA, MP, GM, HLT, KMB, ORCL, DRI and COST
  were covered in the table/prose but not the chart itself, consistent with
  the 10-category convention. The USAR/MRNA ratio (approx. 2.05x) was
  comfortably under the approx.-5x outlier-capping threshold — no capping
  needed.
- **A third chart only when positioning or volatility is genuinely the
  day's dominant story**, never to fill a page:
  - Fresh CFTC CoT data → the ES/NQ/RTY asset-manager-vs-leveraged-funds
    positioning chart, in **Section 5**. Built at editions 24, 34, 39, 44,
    49, 54, 65, 78, 83. **Not needed at edition 93** — no fresh report
    posted inside its window (next report due 30 Dec 2026, just outside the
    window). Likely opportunity: edition 94's window may include the 30 Dec
    report depending on exactly when it runs — check at edition 94.
  - A single dominant earnings print with a clean, well-sourced
    implied-vs-realized-move story → a three-bar implied/historical-average/
    realized move chart in **Section 2**. Not used at editions 55 through
    93 — no edition in this stretch has sourced clean implied-vs-realized
    data for a single dominant earnings print.
  - A holiday/preview edition with no fresher data → VIX futures term
    structure with event annotations, in **Section 5**. Not used at
    editions 55 through 93.

**Edition 94 (expected to cover Tuesday 29 December 2026's full regular
session).** Edition 93 covered Monday 28 December 2026's full regular
session: a modest pullback on narrow breadth (4 of 11 sectors higher, one
flat) after two higher sessions, a chip-equipment-vs-AI-hardware inversion
(the complex's 15th distinct shape), China's direct confirmation of the
US-China tariff-truce extension (closing this report's longest-running open
macro thread), a Henry Hub contract-mixing discovery that explained two
editions' worth of flagged anomalies, a Brent figure correction, a quantum
selloff decoupled from a flat cybersecurity cohort, and a split-tenor VIX
move. Verify directly rather than assuming:
- **Has President Trump signed the Export Controls Modernization Act of 2026
  (S.6088) yet** — a constitutional ten-day signing clock from its 21 Dec
  presentment implies action by approx. 1 Jan 2027; check whitehouse.gov
  directly, and whether any chip-sector reaction follows signing news (or its
  continued absence).
- **Has Nvidia's board responded to the Senate Banking Committee's 31 Dec
  2026 deadline** (falls just past edition 93's own cutoff), and has a
  hearing date been set for any of the named individuals (board chair Harvey
  Jones; directors Suzanne Nora Johnson, John Dabiri, Stephen Neal; GC Tim
  Teter; Commerce's Jeffrey Kessler)?
- **Does Ciena's (CIEN) now four-session pattern of moves (-7.36%, +0.89%,
  -2.56%, -0.39%) settle into ordinary noise, or does a driver finally
  surface** — magnitude has cooled sharply but no catalyst has been found for
  any of the four sessions.
- **Does the chip-equipment/hardware-hyperscale complex produce a 16th
  distinct shape**, and does the NVDA/RBRK ticker-price near-miss pattern
  (which broke at edition 93 after three editions running) recur or stay
  broken?
- **Whether Anthropic's volatility (-7.17%, +10.92%, +2.71%, -1.84% across
  its last four sessions) settles into a normal range, or remains unusually
  elevated for a newly-indexed mega-cap.**
- **Banxico's next scheduled decision date and Deputy Governor Jonathan
  Heath's successor** — both still unsourced after EIGHT straight editions
  (87 through 93); Banxico's minutes from the 17 Dec decision are due 7
  January 2027 and may carry fresh color.
- **Whether weekly initial jobless claims (week ended 26 Dec) print on their
  confirmed 31 Dec 2026 due date, and the consensus figure (approx. 190,000)
  holds up.**
- **Whether Henry Hub's NGG27 front-month contract and the corrected Brent
  figure both reconcile cleanly against Tuesday's own print, or whether a
  fresh vendor-inconsistency shape surfaces on any commodity.**
- **Whether silver's persistent Yahoo-vs-Investing.com vendor gap (approx.
  0.7-0.8%) resolves, or recurs again.**
- **A market-wide options put/call ratio and session-matched implied
  vol/skew for Oracle, Anthropic and the AI/chip complex** — unobtainable
  for a seventh straight edition (88 through 93) as dated, session-matched
  figures.
- **Whether the CFTC's next Commitment of Traders report (due 30 Dec 2026
  per cftc.gov's own schedule) actually posts on that date, and whether
  edition 94's window captures it.**
- **The upcoming New Year's Day holiday (Friday 1 Jan 2027)** — confirm via
  NYSE's own calendar which session(s) are affected as edition 94's (or a
  subsequent edition's) window approaches it.

Dates to hold on to: edition-to-session mapping (91 published Thu 24 Dec,
covering Wed 23 Dec; 92 published Fri 25 Dec, covering Thu 24 Dec's half-day;
93 published Tue 29 Dec, covering Mon 28 Dec). US government funding:
RESOLVED (CR to 19 Mar 2027, signed 12 Dec 2026). Bank of Japan HIKED to
1.50% 18 Dec 2026; next meeting 21-22 Jan 2027. US-China tariff truce
extended from 10 Jan to 10 Jul 2027, CONFIRMED by both the US (Bessent/Greer,
23 Dec) and China (MOFCOM, 23-24 Dec) — fully closed thread as of edition 93.
December CPI due 13 Jan 2027; December PPI due 14 Jan 2027; November/December
import-export prices due 15 Jan 2027; December 2026 jobs report confirmed for
Fri 8 Jan 2027; November JOLTS due Tue 5 Jan 2027; FOMC minutes (from the 9
Dec hike) due Wed 30 Dec 2026; weekly jobless claims (week ended 26 Dec) due
Thu 31 Dec 2026. Next FOMC meeting 26-27 Jan 2027 (rate-path odds approx.
88-89% for a hike per a direct Kalshi API read at edition 93); next BoC
meeting 27 Jan 2027; Norges Bank's next decision 21 Jan 2027; BoJ's next
meeting 21-22 Jan 2027; USTR excess-capacity ITC hearing 25 Jan 2027
(hearing-request deadline 5 Jan 2027); Nvidia-related further Senate
testimony sought by 29 Jan 2027 (board/GC/Commerce response to committee
letters reportedly sought by 31 Dec 2026, not yet due as of edition 93's
cutoff); Bank of England's next decision 4 Feb 2027; next RBA meeting 8-9 Feb
2027; Riksbank's next decision 3 Feb 2027 (meeting 2 Feb); ECB's next meeting
3-4 Feb 2027; Lagarde expected to step down 7 Feb 2027 (one source said 8
Feb); SNB's next assessment 18 Mar 2027. Banxico's next decision date and
Heath's successor both remain unsourced (eight straight editions, 87 through
93). Banxico's own minutes from its 17 Dec decision are due 7 Jan 2027.
**The next monthly settled-facts audit falls on whichever edition covers the
first NYSE session on or after 1 January 2027** (plausibly Monday 4 Jan 2027,
not yet independently confirmed against NYSE's own 2027 holiday calendar).
**The next upcoming US market holiday is New Year's Day, Friday 1 January
2027 (both equities and bond market closed).**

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

**The spec carried into edition 93 was over the 100,000-byte threshold
(156,386 bytes) — this run (producing edition 93's own carried-forward spec)
condenses the log again.** This run folds edition 91 into the mega-block (now
"Editions 1-91"); edition 92's own full-detail entry is condensed down to a
medium paragraph; edition 93 is added in full detail. There is no maximum
size; condensing is housekeeping done by the run itself, not a check to pass.

**Editions 1–91 (condensed):** established the format (edition 1 baseline;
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
clean streak; 25/25 sources clean, zero stray tildes.

**Edition 92 (condensed)** — Friday 25 December 2026, covering Thursday 24
December 2026's Christmas Eve half-day session (NYSE closed 1:00pm/1:15pm
ET; today, Friday 25 Dec, was itself a full market holiday and that
edition's own publish date). No correction box needed. A quiet, broadly
positive holiday half-day extended the rally a second straight session: all
four major indices higher and all 11 sector ETFs higher for a second
straight clean sweep, though sector leadership reversed sharply — S&amp;P 500
7,430.93 (+0.71%), Dow 50,539.15 (+0.86%), Nasdaq Composite 25,187.15
(+0.63%), Russell 2000 2,701.40 (+0.47%), all reconciled against edition 91's
own published closes. Communication Services and Real Estate led;
Technology flipped from Wednesday's leader to Thursday's laggard as
chip-equipment/chip-majors pulled back even as AI-hardware/software names
extended gains — the complex's fourteenth distinct shape. MP Materials was
the session's largest mover (+3.69% to $41.56, a second straight large move,
newly elevated to a tracked name). Anthropic extended its own outsized move
a second session (+2.71% to $157.05). Ciena fell again (-2.56% to $267.35), a
third straight unexplained session. Rubrik logged an ordinary +1.11%. A new
near-miss ticker-price collision recurred for a third straight edition, again
Nvidia vs. Rubrik (approx. 0.69% apart). No earnings, M&amp;A, or new
analyst actions were found inside the window. The US-China tariff-truce
extension remained unconfirmed by China (MOFCOM's closest remark predated
the US announcement and gave no specific date — resolved the following
edition). The Export Controls Modernization Act remained unsigned. Nvidia
governance: no hearing date set; the 31 Dec board-response deadline had not
yet passed. Banxico's succession question deepened (Sheinbaum: unnamed
candidates, likely a woman, possible 2027 slip) but remained unsourced.
The CFTC's "nominally due Friday 25 Dec" framing was corrected: cftc.gov's
own schedule never listed a 25 Dec date; the next report is due 30 Dec 2026.
Rate-path odds for the Jan 2027 FOMC firmed to approx. 87-88% via a new
direct-Kalshi-API technique, superseding secondary CME FedWatch citations.
Henry Hub's vendor-revision discrepancy remained unresolved and Thursday's
own level showed an unusually large, flagged-but-unconfirmed approx. -11.80%
move (root cause found the following edition: a contract-mixing error, not a
genuine anomaly). MetalCharts.org's own two page families disagreed with
each other and the published anchor on gold and silver; Yahoo's own live
quote-page header for Brent disagreed with its own historical-data table
(also resolved the following edition, in the opposite direction from what the
caution flag implied). WTI and UST par yields reconciled cleanly; DXY showed
a further small vendor-inconsistency; LME copper's Thursday settlement was
not yet published (explained the following edition as a holiday, not a lag).
The CBOE feed's percent-change bug stayed clean for a fourth straight
edition amid a continued vol crush (VIX -5.48% to 14.82). No fresh CFTC CoT
report posted. optioncharts.io showed only one small internal inconsistency.
Converged in TWO renders (spillover only, no stranding); 24/24 sources clean,
zero stray tildes, zero combined-sup-tag and zero `</td><sup` instances. Every
weekday-date pair ran clean through a dedicated `date -d` check.

**Edition 93 (most recent — full detail)** — Tuesday 29 December 2026,
covering Monday 28 December 2026's full regular session (research window
Thu 24 Dec 2026 20:00 ET through Mon 28 Dec 2026 20:21 ET — a weekend- and
holiday-spanning window whose only NYSE session is Monday 28 Dec; Friday 25
Dec was Christmas, a full market holiday, already resolved/closed history).
No monthly audit due. **This edition DID carry a correction box** — two
items against edition 92's own published figures, both resolved rather than
merely re-flagged: Henry Hub's Thursday 24 Dec move, published as approx.
-11.80% to $3.125, was found to have mixed the January (NGF7) and February
(NGG27) contracts across its Wednesday/Thursday bases; true within-contract
moves were far smaller (NGF7 -2.79%, NGG27 -1.76%). Brent's Thursday 24 Dec
move, published as approx. -2.68% with a caution flag, was corrected to
approx. +0.17% (flat) on a clean direct re-pull.

**A modest pullback on narrow breadth ended a two-session rally**: S&amp;P
500 7,418.97 (-11.96, -0.16%), Dow Jones Industrial Average 50,481.92
(-57.23, -0.11%), Nasdaq Composite 25,090.63 (-96.52, -0.38%), Russell 2000
2,692.19 (-9.20, -0.34%) — all four triple-sourced (AP's "How major US stock
indexes fared," stl.news, swingfolio.com, all matching exactly) and
reconciled by point-change arithmetic against edition 92's own published
Thursday closes. A separate Yahoo Finance item citing Dow 50,539.15 for "Dec
28" was identified as a stale-date republish of Thursday's own close and
discarded. AP's own wrap attributed weakness to a Big Tech pullback,
continued chip-export-to-China tensions, and a decline in travel-related
names on reports of unspecified US action concerning Cuba's drone and
missile program — the Cuba claim is sourced solely to AP's own wrap copy and
was NOT independently corroborated beyond pre-decision planning coverage
dated 22-23 Dec, disclosed explicitly rather than asserted or dropped. Only 4
of 11 SPDR sector ETFs closed higher, with one (Industrials, XLI) exactly
flat — Energy, Consumer Staples and Materials led; Communication Services
and Consumer Discretionary lagged furthest.

Single-stock movers: USAR +13.13% (rare-earth/export-curb speculation), MP
Materials +1.28% to $42.09 (a third straight large-move session), DLTR
+4.26% (driver single-sourced, unconfirmed), LRCX +3.84%/AMAT +2.17%/KLAC
+2.28% (chip-equipment strength), SMCI -3.43%/HPE -1.96%/ORCL -1.94%/DELL
-3.27%/MU -1.81% (AI-hardware/software and memory weakness, Nvidia flat) —
the chip-equipment-vs-hardware complex's FIFTEENTH distinct shape, a clean
inversion of edition 92's own shape. RH -3.22% (reversed its two-session
bounce, no new catalyst). TSLA -1.95% (Big Tech pullback). RGTI -5.10% and
IONQ -4.67% (quantum selloff, no catalyst found), while cybersecurity,
independently rechecked after edition 92's own gap, stayed flat to mixed —
confirming a genuinely quantum-specific decline, not a rotation. MRNA -6.39%
with no driver found. Ciena -0.39% (a fourth straight session with no
driver, but magnitude cooling sharply; no new 8-K). Rubrik +0.64% (ordinary
session, no new 8-K). The NVDA/RBRK near-miss ticker-price pattern (three
straight editions, 91-92) broke at edition 93 — the gap widened to approx.
1.3%. No earnings, guidance changes, M&amp;A, or new analyst actions were
found inside the window. Medline's Nasdaq-100 membership, uncertain at
edition 92, was RESOLVED via Nasdaq's own 11 Dec reconstitution notice.
GM/Hilton extended modest positive drift; Kimberly-Clark broke from it.
Anthropic fell -1.84% to $154.16 after three volatile prior sessions, still
an unusually wide range for a newly-indexed mega-cap.

On macro: **China's Commerce Ministry directly confirmed the US-China
tariff-truce extension** (10 Jan→10 Jul 2027) on 23-24 Dec, closing this
report's longest-running open macro thread (one US official noted the
extension excludes export controls, a distinct live dispute). The Export
Controls Modernization Act (S.6088) remained unsigned, though Trump told NBC
News on 24 Dec he intends to sign it "soon" (a reversal from his 22-23 Dec
noncommittal tone); a constitutional ten-day signing clock implies action by
approx. 1 Jan 2027. Trump separately signed a 24 Dec memorandum on
white-collar-offshoring review. Nvidia governance: no hearing date set; the
31 Dec board-response deadline had not yet passed as of cutoff. Banxico's
succession question remained unsourced an eighth straight edition. November's
advance goods trade deficit widened to $162.7bn, above consensus (RESOLVED,
new this edition); the December Dallas Fed Texas Manufacturing Outlook also
printed inside the window (RESOLVED, new this edition). Weekly jobless claims
(week ended 26 Dec) had not yet been released, due 31 Dec. Rate-path odds for
the Jan 2027 FOMC firmed marginally to approx. 88-89% via the same direct
Kalshi-API technique, essentially unchanged from edition 92.

**Commodities and FX saw major resolution progress.** Henry Hub's
week-long anomaly was explained: a contract-mixing error (NGF7 vs. NGG27),
not a genuine spike; NGG27 is now the operationally liquid front month.
Brent's Thursday figure was corrected to flat. Gold's Yahoo/Investing.com
gap narrowed to within 0.17% (resolved); MetalCharts.org was dropped as a
source after a new internal day-labeling bug was found. Silver's
Yahoo/Investing.com gap (approx. 0.7-0.8%) remained open. LME copper's
Monday absence was explained directly via LME's own holiday notice (a
substitute Boxing Day holiday, not a publication lag). DXY's two-vendor gap
narrowed to its closest in many editions (approx. 0.03pt). UST par yields
reconciled cleanly for a thirteenth straight edition.

**The VIX complex produced a genuinely new split-tenor shape**: the front
end (VIX, VIX9D) spiked intraday then fully round-tripped lower by the
close, even as the belly/back end (VIX3M, VIX6M) and vol-of-vol (VVIX) kept
grinding to fresh lows — a fifth straight clean edition for the CBOE feed's
percent-change-field bug. No fresh CFTC CoT report posted (next due 30 Dec,
outside the window). Year-end funding costs firmed modestly (SOFR approx.
4.17%) with no acute stress.

**Converged in TWO renders**, the second resolving an unusually large
phantom-stranding case (roughly half of Annex C plus the Method note
stranded on page 5 despite ample page-4 white space) by trimming wording
across every Annex A, B and C entry rather than deleting any. 22/22 sources
clean, zero stray tildes, zero combined-sup-tag and zero `</td><sup`
instances, all on the first check. Every weekday-date pair in the draft ran
clean through a dedicated `date -d` check — a second straight clean edition.
The sector-ETF panel used figsize (9.8, 1.75) at pad_frac 0.30 (4 of 11
sectors higher, one exactly flat — a new three-way-tally breadth-check
wrinkle); the movers chart (10 categories, largest-to-second-largest ratio
approx. 2.05x) rendered cleanly at pad_frac 0.22.
