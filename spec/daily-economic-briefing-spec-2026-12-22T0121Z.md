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
  is where the sessions covered belong, not the date line. This has now been
  applied correctly for **sixty-seven straight editions (33 through 89)** —
  settled; stop re-confirming this specific rule every edition unless a future
  edition is caught getting it wrong again. Edition 89 read "Tuesday 22
  December 2026," covering Monday 21 December 2026's session — confirmed
  correct (`date -d "2026-12-22" +%A` = Tuesday).
- **The window line must start at the given research-window start, not
  earlier.** The reusable phrasing pattern (state the given window bounds
  first, the actual session covered in parenthetical) has now run clean for
  **sixty-one consecutive editions (29 through 89)** — treat as settled, same
  as the date-line rule above; stop re-confirming it by default. Edition 89
  phrased it "Window: Sun 20 Dec 2026 20:00 ET – Mon 21 Dec 2026 20:21 ET (Mon
  21 Dec close/AH, the window's one NYSE session)" — a weekend-spanning window
  with exactly one NYSE session inside it, continuing the pattern.
- **The date-line weekday-NAME trap (caught at edition 64) remains an active
  checklist item — it is a different failure mode from the two rules above and
  has not been promoted to settled.** Before typing the date line, run `date -d
  "<edition-date>" +%A` and compare against the weekday word you are about to
  write, and do the same for every other date mentioned in the body. Editions
  66 through 88 have all run this check and found it clean every time —
  **twenty-three straight editions.** Edition 88 confirmed: `date -d
  "2026-12-21" +%A` = Monday (date line), `date -d "2026-12-18" +%A` = Friday
  (session covered / quad-triple witching), `date -d "2026-12-17" +%A` =
  Thursday (window start), `date -d "2026-12-20" +%A` = Sunday (window end),
  `date -d "2026-12-24" +%A` = Thursday (NYSE early close), `date -d
  "2026-12-25" +%A` = Friday (Christmas), `date -d "2027-01-21" +%A` = Thursday
  (Norges Bank's newly confirmed next decision), `date -d "2027-02-04" +%A` =
  Thursday (the Bank of England's newly confirmed next decision — the same
  calendar date as the ECB's own secondary-sourced approx. meeting date) — all
  matched the words used in the document. Continue running this check every
  edition; it has never been promoted to settled because the failure mode (a
  correct date with a wrong weekday word attached) is a drafting slip that can
  recur at any time, independent of whether the two higher-level rules above
  are being followed. Edition 89's own date checks (`date -d "2026-12-22"
  +%A` = Tuesday for the date line; `date -d "2026-12-21" +%A` = Monday for
  the session covered; `date -d "2026-12-20" +%A` = Sunday for the window
  start; `date -d "2026-12-24" +%A` = Thursday and `date -d "2026-12-25"
  +%A` = Friday for the two upcoming holidays; `date -d "2027-01-21" +%A` =
  Thursday for Norges Bank's next decision; `date -d "2027-02-04" +%A` =
  Thursday for the BoE's next decision; `date -d "2027-01-26" +%A` = Tuesday
  and `date -d "2027-01-27" +%A` = Wednesday for the Fed's and BoC's own next
  meetings) all matched the words used in the document — **twenty-fourth
  straight clean edition (66 through 89).**
- **The ticker-identical/near-miss-price trap** (first caught at edition 67,
  reinforced at 77, tested narrowly at 79, clean at 80, a new closer near-miss
  caught at 81, clean at 82-86, its closest-ever instance at edition 87 — Rubrik
  $119.68 vs. Oracle $120.01, approx. 0.28% apart, both correctly attributed)
  **found no new sub-$1 same-session collision at edition 88 or 89** (edition
  89's own near-miss check flagged XLB $48.85 vs. HPE $48.46, DIA $497.38 vs.
  PANW $493.26, and XLK $168.59 vs. XLI $166.75 — all under approx. 1.1% apart
  but all independently re-verified correct against separate source pulls, not
  a collision). Not a basis for complacency: continue the per-ticker
  individual-fetch discipline on every dense multi-name cluster regardless of
  recent streak length.
- **The sector-breadth MISCOUNT trap (first caught at edition 87, when edition
  86's own "9 of 11" claim was shown to sum to 8 of 11 on a plain recount).**
  Editions 88 and 89 both applied the same self-check to their own breadth
  claims — recounting the eleven sector figures actually listed in the same
  paragraph each time — and confirmed edition 88's "11 of 11" and edition 89's
  "6 of 11" both sum correctly. **Third straight clean recount after the
  edition-87 correction.** Keep applying this self-check to every edition's own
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
the weekend. **No new US holiday fell inside editions 79 through 89's
windows.** The next US market holiday is Christmas (Friday 25 December 2026,
NYSE closed) — now **three days out** as of this edition's date (22 Dec).
**NYSE's Christmas Eve half-day remains confirmed (Thursday 24 December
2026, 1:00pm ET, 1:15pm ET for eligible options; bond market 2:00pm ET) —
primary-sourced at edition 84 via nyse.com, re-confirmed in passing at
edition 86 — closed thread, do not re-derive — now two days out.**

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
reconfirmed, no contradictions). **Editions 76 through 89 did not re-run the
full audit** (not due again until January 2027) but found no contradiction on
any settled row during any of these fourteen editions' own research. **The
January 2027 monthly audit falls on whichever edition covers the first NYSE
session on or after 1 January 2027.**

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
  live date, re-verify as it approaches (now approx. 5 weeks out).
  **Rate-path-odds tracking (DeFi Rate / CME FedWatch) remains DORMANT**
  until the Jan 26-27 2027 meeting approaches — resume active tracking once
  within approx. 2-3 weeks of that meeting.
- **US-China tariff threads: four of five threads remain closed/settled; the
  fifth (the Trump-Xi G20 dinner follow-up) remains unresolved after three
  straight editions of direct checking.** Do not conflate: (1) the
  Section 301 178-product exclusion extension (Federal Register Doc.
  2026-22925, resolved at edition 61) — settled; (2) edition 63's second,
  narrower Federal Register filing (Doc. 2026-22867, the maritime/port-fee
  Section 301 action, suspended through 9-10 Jan 2027) — settled; (3) a
  related but DISTINCT Bureau of Industry and Security export-control
  suspension through 10 Jan 2027, identified at edition 66 — settled; (4) the
  Supreme Court's IEEPA ruling (6-3, decided 20 Feb 2026, *Learning Resources,
  Inc. v. Trump*, consolidated with *Trump v. V.O.S. Selections, Inc. v.
  Trump*) resolved at edition 81, primary-sourced — settled; what replaced the
  mechanism (a capped Section 122 global tariff, lapsed 24 July 2026 on its
  150-day statutory limit, replaced same-day by a rebuilt Section 301
  duties-on-approx.-60-trading-partners program) remains secondary-sourced
  only, low priority; (5) the USTR Section 301 "excess capacity" China notice
  (Doc. 2026-24549, 91 FR 78284) — ITC hearing **25 January 2027**
  (hearing-request/comment deadline **5 January 2027**), proposed tariff
  structure up to 20% on non-Annex Chinese goods, 10% on Annex A, Annex B
  exempt, escalation clause to 40% — primary-confirmed at edition 81, no new
  development found at editions 82 through 88. **The Trump-Xi G20 dinner
  (Tuesday evening 15 Dec 2026, Trump National Doral, Miami) remains stuck at
  its edition-86 partial, one-sided (Chinese Xinhua-only) readout: editions 88
  and 89 both again found no US government readout and no confirmed
  truce-extension action** (the reciprocal-tariff truce still expires 10 Jan
  2027) — **now FOUR straight editions checking whitehouse.gov directly and
  finding nothing.** A single Newsquawk headline surfaced at edition 88 saying
  Trump "is expecting" to extend the trade pact beyond 10 Jan — this is a
  forecast/expectation framing, not a confirmed resolution, and is not treated
  as one; edition 89 found no further development on this framing either. This
  is now the single most genuinely open macro-political thread in the report;
  keep checking for a US readout or truce action every edition until one
  appears.**
- **Fed Chair: Kevin Warsh — SETTLED, stop re-verifying it every run.** No
  contradiction surfaced through edition 88; directly re-confirmed at edition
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
  editions 79-88, status unchanged from edition 78.** As of edition 78: Semafor
  reporting had senior White House officials saying the idea "should be taken
  seriously," that Trump had not yet raised it directly with Nvidia, and that
  no size, structure or timeline had been set; separately, Trump told the New
  York Post he had "thought about it" but was wary of insider-trading
  exposure. Genuinely live and unresolved, but now TEN straight editions
  with no new development — kept at low priority unless something surfaces
  unprompted.
- **The NVIDIA/Huang governance thread — substantively resolved for the 17 Dec
  Lutnick hearing, with the next live date 29 Jan 2027.** Lutnick testified
  publicly before the Senate Banking Committee on 17 Dec 2026, defending
  Commerce's record on Nvidia chip exports (BIS "did its job" investigating
  Singapore-based Megaspeed; he did not believe Jensen Huang knew of the
  diversion; expects Megaspeed-linked executive Alice Huang indicted "very
  soon"; approx. 127,000 H200 chips sold to China with departmental approval
  while China bought no H20 chips even after restrictions were lifted).
  Committee Chair Scott said the panel will seek further public testimony from
  Nvidia's board, general counsel Tim Teter and a Commerce under secretary by
  **29 Jan 2027** — the live date to track. **Edition 89 advanced this thread:
  Newsquawk reported that on 17 Dec 2026 Scott's committee sent letters to
  Nvidia board chair Harvey Jones and directors Suzanne Johnson, John Dabiri
  and Stephen Neal requesting voluntary public testimony by the 29 Jan 2027
  deadline (subpoenas threatened if declined), and separately said it will
  seek testimony from Teter and from Commerce Under Secretary (BIS) Jeffrey
  Kessler specifically** — no hearing date has actually been confirmed/
  scheduled for any of them yet, only the voluntary-appearance deadline.
  Jensen Huang's written congressional statement on Nvidia's AI-system-
  ownership plan (partially corroborated via Bloomberg Government/
  Silicon.co.uk at edition 87) still has not become directly readable; edition
  89 attempted a direct PDF fetch of a related 1 Dec statement (local12.com-
  hosted) but it returned only raw PDF binary structure, not extractable text.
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
  regional cloud providers (explicitly framed as curbing chip diversion to
  China) remains partially corroborated, not fully primary-confirmed; this
  produced a clean single-stock read-across on Dell/HPE/Supermicro in
  mid-December (settled, do not re-derive). **Open for edition 90: whether a
  hearing date is set for Jones/Johnson/Dabiri/Neal, Teter or Kessler ahead of
  the 29 Jan 2027 deadline, and whether the written-statement document itself
  becomes directly readable.**
- **Closed thread (edition 72) — ADI's Tue 24 Nov -17.37% plunge now has a
  driver: a beat overshadowed by flat Q1 FY27 guidance, a margin shortfall
  and a much higher FY27 capex plan.** Not re-checked since edition 72 (an
  older closed thread).
- **The HP/Dell/Workday/Rubrik cluster — Rubrik's unexplained-move streak
  extended to a THIRTEENTH straight session at edition 89, still with
  literally zero attributed driver (re-confirmed via EDGAR CIK 0001943896, no
  new 8-K since 30 Nov).** Rubrik rose +6.21% to $139.40 Monday 21 Dec,
  direction-agnostic (the streak has included both up and down sessions) —
  unambiguously the longest-running unresolved single-stock-move thread in
  this report's history. The broader AI/chip-complex names were MIXED at
  edition 89 rather than extending Friday's third straight rally session:
  Broadcom (+2.42%), Supermicro (+1.50%), HPE (+0.29%) and Dell (+0.40%) rose,
  Nvidia was roughly flat (+0.16%), Jabil slipped (-0.48%), and AMD fell
  (-1.54%) as part of a broader chip-EQUIPMENT selloff (KLA -3.78%, Applied
  Materials -3.20%, Lam Research -3.07%, Qualcomm -2.19%, per secondary
  market commentary, not independently corroborated against a primary
  catalyst) — a new divergence between the chip-equipment and chip-hardware/
  hyperscale legs of the complex, worth watching whether it persists or
  re-converges. **Do not re-derive either company's core earnings figures
  (settled).** **Standing EDGAR lesson (from editions 82-83): a name search
  for "Dell" can return a legacy/inactive entity's CIK** (0000826083, "Dell
  Inc.," inactive since 2013) **instead of the correct current filer** (Dell
  Technologies Inc., CIK 0001571996) — always confirm the entity name and
  recency of filings on the CIK's own EDGAR page before concluding "no 8-K
  found." No new ticker-price near-miss was found at editions 88 or 89 (see
  the dedicated "Two header details" entry above).
- **Rubrik (RBRK) Q3 FY2027 thread — see the HP/Dell/Workday/Rubrik cluster
  entry above for the latest unexplained moves; core figures (settled, do not
  re-derive): revenue $461.5m (+32% y/y) beating consensus, non-GAAP EPS
  $0.27, raised full-year guidance.** No analyst action on Rubrik has been
  found through edition 89.
- **The edition-82 "beat/raise but the stock fell anyway" cluster (Costco,
  Ciena, RH, Birkenstock) continues to diverge; Birkenstock remains resolved
  (edition 87); Micron and Darden (added edition 88) both extended their
  reactions a further session at edition 89.** **Costco (COST)** broke its own
  multi-session unexplained drift at edition 89 with a down session (-1.00%
  to $1,030.56 Monday 21 Dec), the session's largest single drag on the
  Consumer Staples sector; no catalyst found for the reversal either. **Ciena
  (CIEN)** went essentially flat Monday (+0.09% to $293.56), neither resuming
  nor further breaking its own prior unexplained streak. **RH** (see the
  dedicated entry below) sharply reversed its three-session bounce at edition
  89. **Birkenstock** remains closed, do not re-open absent a genuinely new
  action.
- **Micron (MU) and Darden (DRI), added at edition 88 as a "beat/raise but
  fell anyway" / "miss but rose" divergent pair, both extended their Friday
  reactions a further session at edition 89, in the SAME direction as
  Friday.** Micron reported Q1 FY2027 results after Thursday 17 Dec's close:
  revenue $63.61bn (+366% y/y, above its own guidance midpoint of $61.5bn),
  non-GAAP EPS $39.93 (vs. approx. $38.50 consensus), GAAP EPS $41.19, a Q2
  FY2027 guide of revenue $68.0bn &plusmn;$1.5bn at approx. 87% gross margin
  (another record), and a $36bn buyback increase — the stock fell -6.22% to
  $806.37 Friday (attributed to the forward outlook falling short of elevated
  expectations, not the numbers) and extended the decline Monday at a milder
  pace (-0.79% to $800.00). **Darden Restaurants (DRI)** reported Q2 FY2027
  results Friday 18 Dec: revenue $3.29bn (+6% y/y, Olive Garden-driven,
  beating an approx. $3.27bn consensus) despite an EPS miss ($2.21 vs. $2.26
  consensus, from continuing operations); FY27 EPS guidance was raised at the
  low end to $11.20-$11.35, and a new Olive Garden/Uber Eats delivery
  partnership was announced starting early 2027 — the stock rose +5.99% to
  $245.37 Friday, then gave back part of that gain Monday (-1.45% to
  $241.80). **Do not re-derive either company's core reported figures
  (settled).** Open for edition 90: whether either name's drift continues.
- **RH's guidance-collapse thread (opened edition 83) — the three-session
  bounce reversed sharply at edition 89: RH fell -7.21% to $56.53 Monday 21
  Dec**, giving back a large part of the Wed-Thu-Fri bounce (+4.66%, +1.53%,
  +1.69%) that had followed three straight declines (-22.61% Fri 11 Dec,
  -9.91% Mon 14 Dec, -2.91% Tue 15 Dec) — all tied to its FY26 guidance cut
  (8-K/A, 11 Dec: FY26 revenue growth guidance cut to 2.7%-3.2% from
  5.5%-7.0%, adjusted EBITDA margin guidance cut to 12.7%-13.2% from
  15.0%-16.2%, FY27 capex guided down to $100-120m from approx. $260m; net
  debt approx. 4.6x trailing adjusted EBITDA). No catalyst for Monday's
  reversal was found across multiple secondary outlets checked, and no new
  sell-side price target below Bank of America's $55 has been found at any
  edition through 89. **Do not re-derive the guidance-cut figures or the
  Fri-Mon-Tue-Wed-Thu-Fri-Mon price sequence above (all settled).** This
  thread is now genuinely unresolved in BOTH directions — neither the bounce
  nor the reversal has an identified driver. Open for edition 90: which way it
  moves next.
- **CLOSED at edition 86, not re-touched since — Oracle's Q2 FY2027 RPO
  sequential (q/q) figure.** Oracle's own investor-relations press releases
  (investor.oracle.com, via the underlying q4cdn.com-hosted PDF) give Q1
  FY2027 RPO as $664bn and Q2 FY2027 RPO as $638bn — a sequential decline of
  approx. $26bn, or approx. -3.9% q/q. **Core Q2 FY2027 figures (settled, do
  not re-derive): revenue $22.089bn (+38% USD/cc), cloud revenue $14.328bn
  (+80%), cloud infrastructure/OCI $10.037bn (+146%), cloud
  applications/SaaS $4.3bn (+10%), non-GAAP EPS $2.04, GAAP diluted EPS
  $1.58, FY27 capex guidance reaffirmed $90-95bn, six-month free cash flow
  -$29.814bn.** Reported Monday 14 Dec after close; regular-session close
  $98.60 (+1.46%) with a muted AH reaction (+1.37%) that did NOT hold: ORCL
  closed +9.86% at $108.32 Tuesday, +3.79% at $112.42 Wednesday, +6.75% at
  $120.01 Thursday, and **extended a FIFTH straight session Friday (+0.37% to
  $120.46)** — its smallest gain of the run, with implied vol continuing to
  cool (30-day IV approx. 52% Friday, down from approx. 57% Thursday and 63%
  Wednesday). Closed as a dominant multi-session single-stock story; no
  further dedicated tracking needed unless a fresh Oracle-specific thread
  surfaces.
- **RESOLVED at edition 77, unchanged and not re-touched at editions 78-88 —
  MongoDB's and NetApp's own Q3/Q2 FY2027 reported figures**, recovered via a
  direct SEC EDGAR CIK-based 8-K lookup. **This remains the proven, reusable
  fix for this exact failure mode; use it FIRST, not as a fallback.** Not
  needed again at edition 88 (Micron's and Darden's figures were both
  available directly via investor-relations releases/earnings calls).
- **Salesforce (CRM) Q3 FY2027 thread — CLOSED at edition 79; not re-touched
  since.** Core figures (settled, do not re-derive): revenue $11.6bn (+13%
  y/y), non-GAAP EPS $4.14, reported Wednesday 2 December after close; Q4
  guidance $12.14-12.29bn revenue, below Street.
- **The quantum-computing/cybersecurity-rotation thread produced its EIGHTH
  distinct shape at edition 89: the two cohorts split.** Friday 18 Dec saw
  CrowdStrike and Zscaler each rise over 5% and Palo Alto Networks +4.61%
  (its seventh shape); Monday 21 Dec, the cybersecurity names extended only
  modestly (CrowdStrike +0.38%, Zscaler +0.61%, Palo Alto Networks +1.19%,
  Fortinet +2.80%, SailPoint +4.89%) while the quantum names reversed (IonQ
  -1.33%, Rigetti -3.26%) — no fresh catalyst identified for either leg on
  either day. Standing lesson from its eight logged shapes remains valid:
  neither a genuine catalyst for one leg, nor an established multi-session
  direction, reliably predicts the next session for either cohort, and the
  two cohorts (cyber vs. quantum) do not reliably move together even when
  grouped under one "rotation" narrative — verify each leg fresh if/when it
  resurfaces again, with no default assumption of a hold, continuation, or
  reversal.
- **Closed thread (edition 72) — Q3 2026 GDP second estimate (+4.3%
  annualized), corporate profits, October durable goods orders (+0.2% m/m)
  and the Fed's Beige Book, all released together Wed 25 Nov 2026.** Next GDP
  release (third estimate), alongside November PCE/core PCE and November new
  home sales, is confirmed for 23 Dec 2026 via bea.gov directly — a live date
  now squarely inside edition 90's likely window.
- **Closed thread (edition 72) — November 2026 Richmond Fed Manufacturing
  Index rose to 3 from -2.**
- **Closed thread (edition 75) — November 2026 ISM Manufacturing PMI:
  actual 55.4 against a Trading-Economics-sourced consensus of 55.0 (October:
  55.5).**
- **RESOLVED at edition 78, not re-touched since — November 2026 ISM
  Services PMI:** headline **55.8%**, up 1.3pts from October's 54.5% and above
  the approx. 54.5% consensus. Next report (December data) due 7 January
  2027. Closed thread.
- **RESOLVED at edition 78, not re-touched since — October 2026 factory
  orders:** **+1.0% m/m** total (vs. approx. +0.4% consensus), ex-transportation
  +1.3%. Closed thread.
- **Closed thread at edition 61 — October 2026 US CPI:** headline CPI-U +0.4%
  m/m seasonally adjusted, core +0.3% m/m. **BLS published NO year-over-year
  figures** — a gap tied to the 2025 appropriations lapse, not yet recurred.
- **Closed thread at edition 64 — October 2026 US PPI:** headline final
  demand +0.3% m/m / +6.5% y/y; core +0.5% m/m / +4.9% y/y.
- **RESOLVED at edition 85, not re-touched since — November 2026 US PPI**
  (bls.gov, released 8:30am ET 15 Dec 2026): headline final demand **-0.1%
  m/m, +5.7% y/y**; core (ex-food, energy, trade services) **+0.4% m/m, +4.9%
  y/y**. No reliably sourced pre-release consensus figure was ever found.
  Next PPI release (December 2026 data): mid-January 2027, exact date not yet
  sourced.
- **September and October 2026 jobs reports — both closed threads:**
  September: nonfarm payrolls +29,000; unemployment 4.2%. October: nonfarm
  payrolls +165,000 (later revised to +144,000), unemployment 4.1%.
- **RESOLVED at edition 78, not re-touched since — November 2026
  employment situation report (released Friday 4 December 2026).** Headline
  nonfarm payrolls **-6,000** (first decline since July 2026) against a
  pre-release consensus of approx. +90,000; unemployment rate fell to **4.0%**
  from 4.1%. September payrolls revised down to +3,000; October revised to
  +144,000. **Standing lesson: the weak headline did NOT lower Fed hike odds**
  — read the whole report, not just the headline. **RESOLVED at edition 89 —
  the December 2026 employment situation report's release date is confirmed
  for Friday 8 Jan 2027, 8:30am ET**, directly via the BLS's own 2027 release
  calendar (1 Jan 2027, itself a Friday, is a federal holiday, pushing the
  release past the usual first-Friday convention); it will carry annual
  seasonal-adjustment revisions. This falls inside the window for the edition
  covering the first NYSE session of January, which will also be the next
  monthly settled-facts audit edition.**
- **RESOLVED at edition 82 — November 2026 CPI, released Thursday 10 December
  2026, 8:30am ET.** Headline CPI-U **-0.1% m/m** seasonally adjusted but
  **+3.7% y/y** — year-over-year reporting RESUMED after October's
  shutdown-related gap. Core CPI **+0.2% m/m, +2.9% y/y**. **Next release
  (December 2026 data): Wednesday 13 January 2027.**
- **RESOLVED at edition 86 — November 2026 advance retail sales**
  (Census Bureau, release CB26-203, released 16 Dec 2026): headline sales
  **$748.7bn, "virtually unchanged" m/m** but **+6.2% y/y**. Sub-component
  and consensus figures remain unobtainable (Annex B gap, not re-attempted at
  edition 88 since no new release fell inside the window).
- **RESOLVED at edition 87, not re-touched at 88 — November 2026 industrial
  production and the Philadelphia Fed's December Manufacturing Index.**
  Industrial production fell **0.1% m/m** in November (October revised to
  -0.4%). The Philadelphia Fed's December Manufacturing Index fell to **2.3**
  from November's 6.3, its fourth straight monthly decline though still
  positive, well below an approx. 12.0 consensus. **Standing lesson
  reinforced repeatedly (editions 82, 86, 87): always sweep the full
  BLS/DOL/Census/Fed calendar for ANY release landing inside the window, not
  only the carried-forward checklist.**
- **RESOLVED at edition 88 — November 2026 export prices, now primary-
  confirmed via bls.gov directly:** **-0.7% m/m, +11.9% y/y**, the largest
  12-month rise since July 2022 — closes a thread carried as secondary-only
  since edition 87 (-0.7% m/m, +11.9% y/y secondary figure, now matched
  exactly by the primary source). Closed thread.
- **NEW at edition 88 — November 2026 housing starts and building permits**
  (Census Bureau/HUD, New Residential Construction release, released 17 Dec
  2026, census.gov direct): starts fell **7.1% m/m to 1,191,000 SAAR**
  (-9.7% y/y, from a revised October 1,282,000); permits fell **8.2% m/m, also
  to 1,191,000 SAAR** (-15.8% y/y, from October's 1,297,000, the lowest permits
  reading since April 2020). **The identical headline level for starts and
  permits is a genuine coincidence between two separately calculated series,
  confirmed via two independent sources — not a copy-paste error; verify this
  explicitly again if it recurs, since it will look like a drafting mistake.**
  Single-family starts 786,000 (-6.5% m/m), permits 743,000 (-4.4% m/m);
  multifamily starts 389,000 (-8.9% m/m), permits 396,000 (-15.9% m/m).
  Completions figure not given in the release found this edition (Annex B).
  Next release: 20 Jan 2027.
- **Weekly initial jobless claims: week ended 12 Dec printed 181,000**, down
  from an upwardly revised 195,000, below an approx. 195,000 consensus, with
  the 4-week average at 187,000 and continuing claims at 1.683m. **The
  primary dol.gov document returned unparseable content at edition 87**, a
  regression from edition 82's direct-fetch breakthrough. No new weekly claims
  release fell inside edition 88's window (next due 24 Dec, Christmas Eve, for
  the week ended 19 Dec) — not re-tested this edition. Try the direct dol.gov
  path again first at edition 89 once a fresh release falls in-window, since
  this source's reliability has proven inconsistent rather than cleanly broken
  or cleanly fixed.
- **RESOLVED at edition 88 via strong secondary/mirror corroboration (not
  independently fetched from umich.edu/sca.isr.umich.edu this edition) —
  University of Michigan FINAL December 2026 consumer sentiment: 56.4**
  (prelim 55.7, November final 51.5); current conditions 52.9, expectations
  58.7; year-ahead inflation expectations 3.5% (unrevised), long-run 3.2%.
  Consistent across several secondary outlets (stockanalysis.com, TheStreet,
  Newsquawk, investinglive.com); a generic search separately surfaced a
  isr.umich.edu hit for the STALE PRIOR YEAR's (2025) release, correctly
  avoided. Treat the sourcing tier as secondary until a primary fetch
  succeeds; not urgent to re-attempt given the strong multi-outlet agreement.
- **RESOLVED at edition 88, single-sourced via a mirror — November 2026
  Conference Board Leading Economic Index: -0.5% m/m to 98.8** (2016=100;
  October revised to -0.2% from -0.3%). Coincident index +0.1% to 115.2,
  lagging index +0.2% to 121.3. Sourced this edition via a fedprimerate.com
  mirror; conference-board.org's own page did not surface the November
  release directly on this attempt — re-try the primary site next convenient
  opportunity, not urgent given no contradiction found.
- **RESOLVED at edition 77, not re-touched since — November 2026 ADP
  National Employment Report:** +76,000 private-sector jobs. Superseded by
  December's report cycle; dropped granular tracking.
- **MBA weekly mortgage applications — RESOLVED at edition 82 via
  corroborated-secondary sourcing.** Week ended 4 December 2026: total
  applications -0.8% seasonally adjusted; 30-year fixed rate 7.35%. Not
  re-attempted at editions 83-88 (no new weekly release flagged as material
  to this report's scope); mba.org itself still returns HTTP 403 on direct
  fetch as of its last attempt.
- **General principle for everything still live: do not assume a routine
  macro-calendar fact from memory or from the prompt's own framing — verify
  it fresh from a primary source every edition, exactly like any other data
  point, until an entry below is marked SETTLED.** Per-bank status as of
  edition 89 (the Bank of Japan's and ECB's own newly-confirmed next-meeting
  dates are this edition's updates; the rest, including the Bank of Japan's
  Friday hike itself and the Bank of England's and Norges Bank's own
  next-decision dates, landed inside edition 87's or 88's windows and is
  unchanged):
  - **Federal Reserve:** target range **4.00%-4.25%**, hiked 25bp 9 Dec 2026
    (see the dedicated SETTLED entry above). Next meeting **26-27 January
    2027** (approx. 5 weeks out).
  - **Bank of Canada:** **25bp hike to 2.75%** on 9 Dec 2026, confirmed
    directly via bankofcanada.ca. Next decision: **27 January 2027**.
  - **Bank of Japan: HIKED 25bp to 1.50% on 18 Dec 2026** (7-2 vote,
    dissenters Asada Toichiro and Sato Ayano preferring a hold), confirmed
    directly via boj.or.jp's own press release (`k261218a.pdf`) — Japan's
    highest policy rate since 1995, effective 21 Dec 2026. Governor Ueda gave
    no explicit timing guidance on the next move at his press conference.
    BoJ's own Summary of Opinions is due 28 Dec 2026, minutes due 27 Jan
    2027. **Next meeting date RESOLVED at edition 89: 21-22 January 2027**
    (a quarterly Outlook for Economic Activity and Prices meeting), via
    boj.or.jp's own schedule page directly — closing a standing open thread.
    Summary of opinions from that meeting due 1 Feb 2027, minutes 24 Mar
    2027.
  - **Bank of England: HELD at 4.00%** on 17 Dec 2026, a tight 5-4 vote
    (Greene, Lombardelli, Mann and Pill dissenting for a hike to 4.25%),
    confirmed directly via bankofengland.co.uk (unchanged from edition 87).
    **Next decision date RESOLVED at edition 88: 4 Feb 2027**, via
    bankofengland.co.uk's own schedule — closing a standing open thread.
    Last actual change remains +25bp, 5 Nov 2026.
  - **European Central Bank: HIKED 25bp on 17 Dec 2026** — deposit facility
    to **2.75%**, main refinancing to **2.90%**, marginal lending to
    **3.15%**, effective 23 Dec 2026 — its third 2026 hike, unchanged from
    edition 87. Lagarde gave no commitment to a fourth hike and is expected
    to step down **7 Feb 2027** (one secondary source said 8 Feb), with
    **Pablo Hernández de Cos confirmed as her successor**. **Next ECB meeting
    RESOLVED at edition 89: 3-4 February 2027** (Governing Council meets 3
    Feb, decision/press conference 4 Feb), via ecb.europa.eu's own calendar
    directly — sharpening the prior secondary-sourced approx.-4-Feb estimate
    and closing a standing open thread.
  - **Reserve Bank of Australia:** held at **4.85%** (7-8 Dec 2026, unanimous).
    Next meeting: **8-9 February 2027**.
  - **Swiss National Bank:** Held at **0.00%** at its final 2026 assessment
    (10 Dec 2026, 6th straight hold). **Next assessment: 18 March 2027.**
  - **Norges Bank: HELD at 4.50%** on 17 Dec 2026, unchanged from edition 87.
    **Next decision date RESOLVED at edition 88: 21 January 2027**, via
    norges-bank.no's own calendar page — closing a standing open thread.
    Deeper statement language (vote detail, rate-path guidance) from the 17
    Dec decision remains unsourced — low priority, not re-attempted at
    edition 89, open for edition 90 (Annex B) if still of interest.
  - **Riksbank:** held at 2.00% on 16 Dec 2026 (last actual change +25bp on 4
    Nov 2026). **Its board vote split from the 16 Dec decision remains
    unpublished** (minutes due 22 Dec 2026, confirmed at edition 89 via a
    direct riksbank.se check — this is the day AFTER edition 89's own window
    closed, so still live, open for edition 90). Next decision **3 Feb 2027
    (meeting 2 Feb)**, resolved at edition 87 via riksbank.se directly —
    settled.
  - **Banxico: HELD at 6.25%** on 17 Dec 2026, a 4-1 vote (Deputy Governor
    Jonathan Heath's sole dissent, wanting +25bp to 6.50%) — unchanged from
    edition 87. This was Heath's final meeting before his term ends 31 Dec
    2026. **Next decision date and Heath's successor both remain unsourced —
    open for edition 90 (Annex B); edition 89 found banxico.org.mx and its
    English mirror both return HTTP 404 on direct attempts (both the calendar
    page and a guessed PDF path), and a single Spanish-language secondary
    source (fxnx.com) claims Banxico's 2027 calendar holds decisions only in
    Feb, Mar, May, Jun, Aug, Sep, Nov and Dec (no January meeting), implying a
    first-2027 decision in February — unconfirmed against a primary source,
    not used. On Heath's successor, Bloomberg Línea/El CEO reporting says
    President Sheinbaum "has not yet decided" and is in no apparent hurry; no
    name has surfaced anywhere.** Last actual change remains -25bp, 5 Nov
    2026.
  - **Government funding/shutdown status — RESOLVED at edition 83, closing
    the report's single most urgent live thread after escalating right up to
    the deadline.** The Senate passed the House's narrower continuing
    resolution **82-14 on Friday 11 December 2026**; funds most of the
    government through **19 March 2027**. President Trump signed the bill
    Saturday 12 December 2026. **Closed thread — do not re-derive.** The next
    funding cliff (19 Mar 2027) is far enough out to need no tracking yet.
- **China September 2026 CPI/PPI and October 2026 PMI — both RESOLVED, closed
  threads.**
- **China Q3 2026 GDP — RESOLVED at edition 45, closed thread.**
- **New Mexico v. Meta — the $25bn civil-penalty ruling remains substantially
  clarified but Meta's formal notice of appeal remains unconfirmed; low
  priority, not touched since edition 81.**
- **Calendar-awareness item: "equities-open, bonds-closed" US holidays need an
  explicit check every time they land in the window.** Columbus Day, Veterans
  Day, Thanksgiving and its Friday half-day, and NYSE's Christmas Eve half-day
  are all now resolved/closed history. **No new US holiday fell inside
  editions 79 through 89's windows.** The DST transition remains
  resolved/settled. Christmas (25 Dec 2026, NYSE closed) is now 3 days out,
  and NYSE's Christmas Eve half-day (24 Dec) is 2 days out, as of this
  edition's date (22 Dec).
- **The vendor-retroactive-revision trap did NOT recur at edition 89,
  breaking a run of 6 of the prior 7 tracked editions affected (82, 83, 85,
  86, 87, 88; clean only at 84 and now 89).** WTI's Monday settle ($81.67)
  reconciled cleanly against Friday's own $80.69 anchor on a same-contract
  (G7) basis — and a research pass this edition discovered that Friday's
  $80.69 anchor had ITSELF already been the G7 (February) contract (per
  Newsquawk's own settlement wire: "WTI (G7) SETTLES USD 0.22 LOWER AT USD
  80.69/BBL"), resolving a standing ambiguity in how this report has tracked
  WTI's front month. **Separately, Brent produced a NEW, unresolved instance
  of the contract-labeling trap first flagged at edition 88**: three
  independently checked Monday-dated wires (Rigzone, Jiji Press,
  globaloilshock.com) all labeled their Brent quote "February" at approx.
  $90.6, a level inconsistent with Friday's tracked H7 (March) anchor of
  $87.80 under any plausible roll found this edition — carried to edition 90
  as an open thread rather than asserted as a specific day-over-day move (see
  Annex A treatment in edition 89's own briefing). Gold and silver were
  sourced via a new vendor this edition (MetalCharts.org, with Kitco
  cross-checked and rejected as a later/Asia-session snapshot) after
  USAGOLD's standing unavailability; MetalCharts' own Friday baseline
  differed by approx. 0.1-0.2% from this report's previously published
  Friday anchor, a minor vendor-baseline gap rather than a full
  vendor-revision-trap instance. LME copper and Treasury par yields stayed
  clean at edition 89, a NINTH straight clean edition each.
- **FX cross-vendor status: the DXY-specific internal-inconsistency trap
  (new at edition 87, recurred at 88) was UNTESTABLE at edition 89 — neither
  Investing.com nor babypips.com indexed a Monday-dated DXY figure at all, so
  the three-straight-edition question is neither confirmed clean nor
  confirmed recurring.** The two-vendor cross-check technique (does a second
  vendor's own anchor match ours, even when the first vendor's doesn't)
  remains the reusable fix for whenever a dated figure IS available; it
  simply had nothing to check against this edition. EUR/USD, GBP/USD and
  USD/JPY were instead sourced from Yahoo Finance at edition 89 (a known
  small vendor offset on absolute level, with % change treated as the
  reliable part) — Investing.com/babypips were not specifically re-tested for
  the FX crosses. Yahoo's standing status (the FX-crosses outlier in 11 of
  13 tracked editions through 87) is otherwise unchanged pending a direct
  Investing.com/Yahoo comparison when both are available for the same
  session.
- **The CBOE delayed-quotes feed's percent-change-field bug did NOT recur at
  edition 89 — one clean edition since the edition-88 recurrence broke the
  prior four-straight clean streak (84-87).** All six series' hand-computed %
  changes matched the feed's own `price_change_percent` field exactly on
  Monday, confirming the bug is intermittent rather than a fixed property of
  the feed — **continue hand-computing regardless of streak length in either
  direction.** Edition 89's own session (CBOE feed, via `cdn-api.cboe.com`
  directly — this time no Cloudflare cookie-capture was needed, a plain
  browser User-Agent + Referer header sufficed): VIX 17.00 (-2.24%), VIX9D
  14.83 (+3.78%), VIX3M 19.89 (-1.97%), VIX6M 22.18 (-0.63%), VVIX 87.38
  (-0.23%), SKEW 150.70 (+2.25%) — the term structure held clean, monotonic
  contango throughout the first session after the record quad/triple-witching
  unwound.
- **The Yahoo Finance duplicate-volume data-quality issue (first logged
  edition 65, recurred edition 67) was not specifically retested at editions
  74-88** — out of scope again, bypassed in practice by always computing %
  change from price levels by hand regardless.
- **Treasury par yields: home.treasury.gov's official daily par-yield-curve
  table continued to work cleanly at edition 89, now a NINTH straight
  edition as the preferred first-class source** (Monday 21 Dec: 2yr 4.86%
  +5bp, 10yr 5.02% +4bp, 30yr 5.41% +4bp, vs. Friday's clean 4.81%/4.98%/
  5.37% anchor). Continue using home.treasury.gov as the first-class source
  going forward.
- **A markup-correctness self-check (`grep -n '</td><sup'`) caught three
  instances of an invalid-table-structure trap at edition 54, before
  rendering.** Editions 55 through 89 all ran the same proactive check and
  found **ZERO instances for a THIRTY-FIFTH consecutive edition.**
- **The combined-sup-tag trap RECURRED at edition 89 (one instance — a
  two-citation prose sentence written as a single `[13][14]` tag), caught and
  fixed by the dedicated grep before the final render, breaking the prior
  five-straight clean streak (84 through 88).** This resets the "needed no
  fix" streak to zero (one fix was needed this edition), though the final
  document itself tested clean after the fix. Keep running the dedicated grep
  (`grep -noE '<sup class="ref">(\[[0-9]+\])+</sup>' briefing.html | grep -E
  '\]\['`) on every draft regardless of recent streak length in either
  direction; this trap is unpredictable edition to edition, and multi-source
  sentences are consistently where it slips in — write each citation as its
  own `<sup>` tag from the first draft, not just at the fix-up stage.
- **The stray-tilde trap stayed CLEAN at edition 89 — a THIRD straight clean
  edition** (after 87 and 88, following two straight catches at 85 and 86).
  Continue running `grep -c '~' briefing.html` before every render
  regardless, and continue describing any literal special character in prose
  rather than embedding the glyph or a backtick-quoted code span containing
  it.
- **The CFTC Asset-Manager-vs-Leveraged-Funds grouped-bar chart — no fresh
  report posted since edition 88, but the NQ/RTY reconciliation failure
  flagged at edition 88 is now EXPLAINED and resolved at edition 89.** The
  CFTC's Wed 16 Dec report (dataset `gpe5-46if`) remains the latest available
  (next report due Wed 23 Dec under the twice-weekly cadence); a fresh pull
  this edition found that both the Nasdaq-100 and Russell complexes carry
  MULTIPLE distinct contract codes (standard/consolidated, micro, value and
  dividend variants) under the same headline "NQ"/"RTY" label, which is why
  two independent pulls at edition 88 produced incompatible figures. Using
  the standard consolidated codes specifically, Asset Managers held a net
  long position of 73,379 Nasdaq-100 E-mini contracts (approx. 31% of open
  interest) and 8,853 Russell E-mini contracts (approx. 2% of open interest)
  in the 16 Dec report — alongside the already-published 890,877-contract net
  long in the E-mini S&amp;P 500 — reconciled cleanly on two independent
  pulls this time. **New standing lesson: always state which specific
  contract code was used for the Nasdaq-100/Russell legs, not just the
  headline instrument name, to keep this reconciliation reproducible.** No
  third chart was built at edition 89 either, since positioning was not the
  day's dominant story and no fresh report existed. **Standing production
  note unchanged: expect CFTC reports roughly twice weekly (Wed and Fri
  afternoons).** The next opportunity is the Wed 23 Dec report, likely inside
  edition 90's window.
- **The "named secondary outlet's own claim can be flatly wrong" trap family
  — the discipline (checking internal vote/date/attribution details, not
  just headline dates) remains standing practice.** Edition 88 applied it
  twice: a Newsquawk headline figure for Darden's EPS ($2.05/$2.06) conflicted
  with four other corroborating sources (stockanalysis.com, quiverquant,
  panabee, finviz) and was discarded in favor of the better-corroborated
  $2.21; and an apparent Brent price inconsistency (a stated +$0.09
  day-over-day change alongside a seemingly unrelated settlement level) was
  resolved by identifying a front-month contract roll (G7→H7) rather than
  either figure being wrong — see the dedicated vendor-revision-trap entry
  above. **The arithmetic cross-check technique** (verifying each session's
  reported index closes against the prior edition's own published closes by
  point-change arithmetic) **was reused successfully again at edition 88**:
  all four indices' Friday closes were cross-checked against edition 87's own
  published Thursday closes, an exact match on all four, reinforced by
  SPY/IWM ETF-proxy triangulation and by a direct AP-wire fetch (via its
  lanacion.com.ar mirror) that matched both the research pass's own figures
  and the cross-check exactly — continue using this as a standard, cheap
  corroboration step every edition. A separate incidental ETF-proxy figure
  sourced from an options-flow article (SPY "+1.1%") turned out to be a
  stale/intraday snapshot rather than the actual close ($727.39, +1.48%) —
  a reminder to prefer a dedicated price-history source over an incidental
  mention inside an unrelated article, even when it is tempting to reuse a
  figure already in hand. **Edition 89 applied the same discipline to a
  cluster of secondary-aggregator-only movers** (AST SpaceMobile, Rivian,
  Stellantis, Ford, CoStar Group, Roblox, Vistra, Reddit, Astera Labs,
  Hasbro, Nebius) — each had a plausible-sounding catalyst cited only by
  non-wire-service sites (swingfolio.com, unusualwhales.com) with dates that
  could not be independently confirmed, and all were omitted from the
  published briefing's Section 2 table/prose rather than used on
  single-source secondary attribution; the arithmetic cross-check technique
  was reused successfully again, with all four indices' Monday closes
  reconciling exactly against edition 88's own published Friday closes.
- **A megacap multi-name earnings/complex cluster producing genuinely
  uncorrelated reactions is a standing, repeated pattern — track the actual
  outcome each time rather than assuming either pattern by default.** Edition
  89 produced a sharper instance than usual: the AI/chip complex SPLIT along a
  new fault line (equipment names AMD, KLA, Applied Materials, Lam Research
  and Qualcomm all fell together, while hardware/hyperscale names Broadcom,
  Supermicro, HPE and Dell all rose), and the cybersecurity/quantum cohort
  also split (cyber extended modestly, quantum reversed) — reinforcing that a
  "complex" is not one trade even when it has moved as a block recently; watch
  for sub-cohort fault lines, not just whether the complex as a whole is up or
  down.
- **Production lesson from editions 80, 83, 85, 86 and 87 (the Method-note-
  alone phantom-stranding sub-variant) did NOT recur at edition 89 either —
  second straight clean one-render convergence.** Edition 89's draft spilled
  sections 1-6 onto page 4 (not the Method-note-alone phantom-stranding
  shape); the standard spillover fix (delete the single `pagebreak` div,
  re-render) resolved it in one additional render, with the annex converging
  cleanly below the spillover and ample white space remaining. Not evidence
  the underlying CSS pressure has eased permanently — continue budgeting for
  either failure shape every edition regardless of how the previous one went.
- **Streak-count arithmetic (the edition-81 lesson) was re-applied carefully
  at edition 89**: the Treasury-par-yields clean-source streak incremented
  from eighth to ninth straight edition, the markup-correctness clean sweep
  from 34th to 35th, Rubrik's unexplained-move streak from twelfth to
  thirteenth, the weekday-name-trap clean streak from 23rd to 24th straight
  edition, and the sector-breadth-recount clean streak from second to third
  straight edition — all derived by adding one to the prior edition's own
  stated figure, while the combined-sup-tag "needed no fix" streak was RESET
  to zero (one instance recurred and was fixed before render, breaking the
  prior five-straight streak), the CBOE feed's clean-read streak was RESET to
  one (the percent-change bug, which had recurred at edition 88, did NOT
  recur at edition 89), and the stray-tilde clean streak incremented from
  second to third straight edition. **Continue this discipline every
  edition, including resetting a counter to zero when a trap that had been
  clean recurs, or restarting a streak at one when a trap that had been
  recurring stops recurring.**
- **Movers-chart outlier capping:** cap only when the ratio between the
  largest and second-largest mover crosses approx. 5x. Edition 89's ratio
  (CARS +31.96% vs. GM +7.44%, approx. 4.3x) was close to but still under
  threshold — no capping needed in any edition since 45; re-check this ratio
  carefully on any edition with a large M&amp;A-driven mover, since it is the
  largest ratio logged in this report's history without crossing the cap
  threshold.
- **Sector-panel figsize:** edition 89 used the default `(9.8, 1.75)` figsize
  for its 11-category sector panel (6 of 11 ETFs higher, breaking the prior
  two-session 11-of-11 clean-sweep streak) and rendered cleanly on the first
  attempt at pad_frac 0.30, continuing the "11 categories, full stop" default
  established at edition 83. The movers chart (10 categories,
  largest-to-second-largest ratio approx. 4.3x) also rendered cleanly at
  pad_frac 0.18 on the first attempt.
- **NEW at edition 82 — all three research passes (equities, macro,
  commodities) independently located the same unflagged data release even
  though the written research brief for one of those passes did not
  explicitly list it as a checklist item.** **Recurred again at edition 87**
  (November industrial production and the Philadelphia Fed index), **again at
  edition 88** (November housing starts/permits), **and again at edition 89**
  (the Chicago Fed National Activity Index release date, surfaced by the
  macro pass's general calendar sweep even though its actual figure could not
  be retrieved) — reinforcing the standing guidance: always include an
  explicit instruction to check the full macro-data calendar (BLS, DOL,
  Census, Fed) for ANY release landing inside the stated window, not only the
  items carried forward from the previous edition's open-threads list.
- **NEW at edition 89 — a research pass resolving a long-standing
  reconciliation gap (the CFTC NQ/RTY mismatch) found the root cause was
  simply "the same label covers multiple distinct contract codes," not a bad
  pull.** Worth generalizing: when two independent pulls of the same
  nominally-single series disagree, check for multiple underlying instruments
  sharing one colloquial name before concluding either pull is wrong.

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
  page rather than being pushed to a fifth. **Edition 88 was NOT a spillover
  edition — sections 1-6 ended cleanly on page 3 and the annex opened a clean
  page 4, converging in a single render (see the dedicated Standing Facts
  entry; breaks the three-straight 85/86/87 phantom-stranding streak).**
- **Dates in the body: `d MMM yyyy`.** Day as written with NO leading zero,
  three-letter month, four-digit year — `9 Dec 2026` and `17 Dec 2026`, never
  `9 December 2026` and never `Dec 9`. A range inside one month states the
  month once: `3–4 Dec 2026`. A table's Date column may drop the year where
  every row is in the current year; the `d MMM` order never changes.

  **A weekday prefix does not exempt a date from this.** Edition 82 produced
  one long-form date in its body — "Banxico's next decision date is now
  confirmed for Thursday 17 December 2026" — and it was the only one, which
  suggests the weekday made it read as the masthead's form rather than as body
  prose. In the body write `17 Dec 2026`, or `Thu 17 Dec 2026` where the
  weekday earns its place, exactly as the window line already does. **Edition
  88's own draft briefly used full weekday names ("Friday 18 Dec 2026,"
  "Thursday 17 Dec's") in the Section 1 recap paragraph and the meta line's
  window portion before this was caught and fixed to the abbreviated form
  ("Fri 18 Dec 2026," "Thu 17 Dec's," and "Thu 17 Dec 2026 ... Sun 20 Dec
  2026" in the meta line) ahead of final render — re-read the draft
  specifically for this before the first render, not just as a post-hoc
  catch, since it has now surfaced in two different editions' drafting
  passes (82 and 88).**
- **The masthead is excluded and keeps its long form.** The `<h1>` and the
  `.meta` line beneath it — edition date, window, research cutoff, edition
  number — continue to read `Friday 18 December 2026` exactly as the header
  rule above requires. That rule and this one do not conflict: the masthead is
  the long form, everything in sections 1-6 and the annexes is `d MMM yyyy`.
  **Clarification from edition 88: within the SAME `.meta` line, the edition
  date itself stays long-form (`Monday 21 December 2026`) while the window
  portion uses the short abbreviated form (`Thu 17 Dec 2026 20:00 ET – Sun 20
  Dec 2026 22:16 ET`), exactly as edition 87's own window-line example in the
  "Two header details" section already showed — do not let the edition date's
  long form bleed into the window dates next to it on the same line.**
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
  still get the number right if you do include one.** Edition 88's two charts
  both correctly cited the shared stockanalysis.com source number ([2]) in
  both axis labels, visually re-checked against the final Annex C numbering,
  no error found. **Never use a letter suffix to disambiguate a citation —
  always mint a new integer.** Annex C numbers do not need to be contiguous.
  **Reusing the same Annex C number for multiple figures citing the same
  outlet/method is fine and recommended** — `check_refs.py` only checks
  presence/absence, not uniqueness of use.
- **Structure:** correction box (only when there is one) → 60-second read
  (5 ranked items) → 1 Market recap, **including sector performance** → 2
  Equities and earnings (LEAD, **single stocks only**) → 3 Macro, policy and
  rates (condensed; policy-rate table + prose) → 4 Commodities and FX (hard
  assets + FX only) → 5 Derivatives, volatility and positioning (condensed,
  no credit) → 6 The day ahead → Annex A (assumptions, status, and the full
  record of any correction) → Annex B (what could not be verified) → Annex C
  (sources) → Method note. **Do not duplicate the day-ahead calendar as both
  a prose paragraph and the Section 6 table.** **Lesson from edition 76,
  reused successfully at editions 77-88: the Section 6 day-ahead table
  should not re-state information that's already in Section 3's policy-rate
  table either** — when many central-bank decisions cluster in the same
  forward window, list them as one consolidated row pointing back to Section
  3's table (current rates, exact dates) rather than repeating each bank's
  current rate across both sections. Edition 88 reused the same merged-row
  pattern (one row for the central-bank-decisions cluster in late Jan/early
  Feb 2027).
- **The disclosure box is a correction box.** What stays on page 1 is
  **corrections only**: a figure published in an earlier EDITION'S PDF that
  turned out to be wrong, or a premise-level correction. **Omit the box
  entirely on an edition that corrects nothing**, which will be most of them.
  Editions 54 through 67, 69 through 78, 80 through 86, and 88 all omitted the
  box (edition 88 corrected nothing from a prior edition's published figure).
  Edition 79 used the box to correct edition 78's wrong claim about Huang's
  testimony transcript; edition 87 used the box to correct edition 86's
  sector-breadth miscount.
- **All sector and ETF material belongs to Section 1 — by request since
  edition 49.** Section 1 keeps its snap-grid tiles and recap paragraph and
  gains the sector-ETF chart plus the narration of how each sector did in
  the session. **Section 2 is purely single-stock**.
- **Section 3 carries a central-bank policy-rate table.** Columns: **Central
  bank | Policy rate | Last change | Next decision**. The Fed goes first,
  then whichever of the BoE, BoJ, ECB, SNB, Norges Bank, Riksbank, RBA, BoC
  and Banxico the window actually touches — eight to ten rows is the working
  range. Editions 54 through 88 have all run the same full 10-row table —
  three cells (Bank of Japan's next-meeting date, the ECB's exact next
  meeting date, and Banxico's own "next decision" date) are currently
  unavailable and correctly marked so rather than dropped, per the Annex B
  convention: a row with an unavailable cell still gets printed, not dropped.
  **Edition 88 resolved two of the three cells that were unavailable at
  edition 87 (the Bank of England's and Norges Bank's own next-decision
  dates) while the Bank of Japan's own next hike reopened a new unavailable
  cell in its place** — a reminder that resolving open threads and opening
  new ones from the same session is normal, not a sign something went wrong.
- **Charts: two fixed, a third only when earned — changed at edition 49.**
  The **sector-ETF performance chart always goes in Section 1**, and the
  **single-stock movers bar always goes in Section 2**. Neither may
  duplicate a table. A **third chart is allowed only when positioning or
  volatility is genuinely the day's dominant story** and goes in the section
  it belongs to. Editions 79 through 82 and 84 through 88 did not use one
  (edition 88's fresh CFTC data existed but positioning wasn't the day's
  dominant story — see the dedicated Standing Facts entry); edition 83 did
  (the CFTC positioning chart). The next CFTC-data opportunity is likely
  edition 89's window, under the twice-weekly cadence.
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
  through 88.
- Where sources disagree, use the more authoritative one **and** disclose
  the disagreement. AP's "How major US stock indexes fared" and the Reuters
  market wrap are normally the most reliable for index closes — but check
  they're actually indexed for the target date before relying on them. The
  AP-wire-via-aggregator-mirror pattern (krmg.com, lanacion.com.ar, wtop.com,
  thetelegraph.com, etc.) worked directly again at edition 88, cross-checked
  against SPY/IWM ETF tracking AND against arithmetic consistency with the
  prior edition's own published close — no disagreement found by any of the
  three checks once an incidental, stale SPY snapshot figure from an unrelated
  options-flow article was replaced with a dedicated price-history fetch (see
  the dedicated "named secondary outlet" entry above).
- Watch for date confusion: aggregators routinely republish the prior
  session's data under the current date, and search-engine results can
  surface a different YEAR's coverage of what looks like the same calendar
  date. Always check a dated article's own claimed magnitude AND direction,
  and its stated YEAR, against the underlying price-history table or primary
  filing, not just its date. **Edition 88 reinforced this again: a generic
  search for UMich's December sentiment release briefly surfaced an
  isr.umich.edu page for the PRIOR YEAR's (Dec 2025) release before the
  correct 2026 figure was confirmed via corroborated secondary outlets
  instead — always check the stated year explicitly, not just assume the
  most prominent result is current.**
- Run a dedicated verification pass on any figure two research passes
  disagree on, or any single surprising/highly-consequential finding, before
  publishing. Edition 88 applied this to three items before drafting: an
  apparent S&amp;P-500-vs.-SPY divergence (resolved — the SPY figure in hand
  was a stale/intraday snapshot from an unrelated article, not the actual
  close), an apparently duplicated housing starts/permits figure (resolved —
  a genuine coincidence between two distinct series, confirmed via a direct
  Census fetch), and Micron's earnings date/which-session's-reaction (resolved
  — reported Thursday 17 Dec after close, so the -6.22% move belongs to
  Friday 18 Dec's regular session, this edition's own window, not a
  duplicate of edition 87's).
- **Premarket is not the close, and the close is not the after-hours
  earnings reaction — and an after-hours reaction does not necessarily hold
  into the next regular session.** Oracle remains the clearest multi-edition
  example on record, now extended to FIVE consecutive sessions: Monday's
  regular close ($98.60), Monday's muted AH reaction (+1.37%), and four
  further regular-session extensions of increasingly smaller size (+9.86%,
  +3.79%, +6.75%, +0.37%) — six distinct, non-contradictory price points
  across five sessions, easy to conflate if not read carefully. **Edition 88
  added a second example of the adjacent trap: an earnings report's own
  calendar date can be misreported during drafting (Micron's was initially
  logged as "Wednesday" when it was actually Thursday), which then
  mis-attributes which regular session's price reaction belongs to which
  edition — always verify both the report date AND which session's close is
  being described, not just the stock-move magnitude.**
- **FX cross-vendor status and the CBOE feed's failure-pattern history are
  both tracked in ONE place each under Standing Facts above.**
- Cross-check every inline `[n]` reference against Annex C (and vice versa)
  programmatically once source counts climb past approx. 30 — **and
  regardless of count whenever any table cell cites more than one source, or
  whenever ANY bullet/prose sentence cites more than one source**. Edition 88
  landed 26/26 clean on its only `check_refs.py` invocation, with zero
  combined-sup-tag and zero `</td><sup` instances found by the dedicated
  greps either. Re-run `check_refs.py` after every fix, not just once at the
  end.
- Run `grep -c '~' briefing.html` before rendering (expect 0). **Edition 88
  found zero stray tildes on the first check**, a second straight clean
  edition after edition 87 broke the two-edition streak of catching one (85,
  86). This now stands at 6 of the last 33 editions needing a fix pass.
- **When a company's actual reported earnings figures are unobtainable via a
  name search or the company's own IR site, go STRAIGHT to a direct SEC
  EDGAR CIK-based 8-K lookup rather than treating it as a fallback of last
  resort.** Not needed at edition 88 (Micron's and Darden's figures were both
  available directly via investor-relations releases/earnings calls); EDGAR
  was still used to re-confirm Rubrik's (CIK 0001943896) continued absence of
  a new 8-K.
- **When a Federal Register document keeps truncating on a single long
  fetch, retry as a paginated/ranged fetch of the API endpoint rather than
  the same long fetch again.** Not needed at editions 82 through 88.
- **A primary document (a court opinion, a central bank's own press release,
  an official calendar page) is directly fetchable far more often than this
  report used to assume — don't settle for "consistent secondary coverage"
  if a primary document is plausibly reachable.** Edition 88 reused this
  discipline successfully for the Bank of Japan's own press release (its
  `k261218a.pdf`, directly fetched and read for the vote detail and
  dissenters), the Bank of England's own schedule page, Norges Bank's own
  calendar page, the Census Bureau's own New Residential Construction
  release, and the BLS's own export-price release — while Banxico's and the
  ECB's own sites remained less directly reachable, needing secondary
  corroboration instead, continuing the pattern that this technique's success
  rate varies institution to institution and edition to edition.
- **NEW at edition 78 — when trimming a CSS multi-column Annex block
  (`.cols2`/`.cols3`) for page budget, cut actual words/characters from the
  remaining entries, not just the count of entries.** Not needed at edition
  88 (no trimming was required; the edition converged in a single render with
  ample white space remaining on page 4).
- **NEW at edition 79 — before trimming a stranded Annex block any further,
  check first for bullets that merely restate a table Note cell or an inline
  prose sentence found elsewhere in the document; cut these outright rather
  than just shortening their wording.** Not needed at edition 88 (no
  stranding occurred).
- **NEW at edition 80 — a "phantom stranding" (only a small trailing element
  falls to the next page despite ample visible white space remaining) is a
  DIFFERENT failure shape from a genuinely overflowing column block, and
  needs a correspondingly smaller fix.** Not triggered at edition 88 — see
  the dedicated Standing Facts entry noting the three-straight (85, 86, 87)
  phantom-stranding streak broke this edition.

## Known-hard-to-source (expect to mark unavailable, or use the workaround below)
- **VVIX, VIX9D, VIX6M, SKEW, MOVE index, CBOE daily put/call ratio:** try
  CBOE's own `cdn.cboe.com` (redirects to `cdn-api.cboe.com`) delayed-quotes
  JSON endpoint first, under the `quotes/` path with a leading underscore
  (e.g. `_VIX.json`). The feed's exact failure/access pattern keeps changing
  edition to edition — see the dedicated Standing Facts entry for the
  current (cookie-capture via raw `curl`, not WebFetch) behavior. **Edition
  88's own session (CBOE feed, Friday 18 Dec close):** VIX 17.39 -14.67%,
  VIX9D 14.29 -26.64%, VIX3M 20.29 -7.81%, VIX6M 22.32 -4.37%, VVIX 87.58
  -5.82%, SKEW 147.39 +4.52% (all hand-computed; the feed's own
  percent-change field mis-stated every series' magnitude this edition — see
  the dedicated Standing Facts entry). The term structure held clean,
  monotonic contango throughout despite the session's quad/triple-witching
  expiry.
- **Dated GICS 11-sector tables / same-day sector performance:**
  Stockanalysis.com's ETF price-history pages return same-day closing price
  and % change for the SPDR Select Sector ETFs — the standing default.
  **Edition 88 fetched all 11 directly again** (11 of 11 closed higher, a
  second straight clean sweep): Communication Services (XLC) +2.58%,
  Energy (XLE) +2.32%, Consumer Discretionary (XLY) +2.00%, Technology
  (XLK) +1.69%, Industrials (XLI) +1.43%, Consumer Staples (XLP) +1.27%,
  Financials (XLF) +1.22%, Materials (XLB) +1.01%, Utilities (XLU) +0.59%,
  Real Estate (XLRE) +0.20%, Health Care (XLV) +0.13%.
- **NYSE/Nasdaq closing breadth:** not obtainable as an official statistics
  table. The "X of 11 sectors closed higher" sector-ETF read remains the
  best available breadth proxy (**11 of 11 at edition 88**, a second straight
  clean sweep — confirmed via a plain recount of the listed sector figures,
  see the dedicated "Two header details" entry).
- **Dealer gamma:** zerogex.io remains fully unusable (not re-queried in
  depth at edition 88, consistent with prior editions' notes), extending its
  failure streak further. **optioncharts.io and unusualwhales.com both
  continued to publish usable, dated single-name options data at edition
  88** (call/put ratios and 30-day IV for NVDA, AMD, AVGO, SMCI, DELL, HPE,
  ORCL and ANT) — marketrebellion.com was not re-attempted this edition;
  treat its availability as inconsistent edition to edition rather than a
  reliable standing source.
- **Official CME FedWatch probabilities:** NOT attempted at editions 82
  through 88 — still moot/dormant until the Jan 26-27 2027 FOMC meeting
  approaches (now approx. 5 weeks out). Resume active tracking (DeFi Rate
  as the standing primary read) once within approx. 2-3 weeks of that
  meeting.
- **Official CME/ICE/Comex settlement prices:** frequently unobtainable via
  direct fetch; not attempted at edition 88. **westmetall.com (LME copper) at
  edition 88**: cash $11,866.00/t (-0.22%), 3-month $11,920.00/t (-0.35%) —
  Thursday's cash anchor matched edition 87's own published figure exactly, a
  clean anchor confirmation, now an EIGHTH straight clean edition on this
  exchange-direct source. No confirmed driver for the fresh move.
- **Official Treasury par yields:** RESOLVED at edition 81, confirmed clean
  for an EIGHTH straight edition at 88 via home.treasury.gov's own daily
  par-yield-curve table (2yr 4.81% flat, 10yr 4.98% -1bp, 30yr 5.37% -1bp for
  18 Dec, from Thursday's 4.81%/4.99%/5.38% anchor, which matched exactly) —
  the standing first-class source ahead of FRED.
- **CFTC CoT:** publishes under the twice-weekly cadence (Monday data the
  following Wednesday, Wednesday data the following Friday), confirmed via
  CFTC press release 9336-26. CFTC's standard web page remains
  Cloudflare-challenge-blocked; CFTC's own public Socrata API
  (publicreporting.cftc.gov, dataset `gpe5-46if`) remains the reliable
  default workaround. **Edition 88 confirmed the Wednesday 16 Dec
  futures-data report HAS now posted** — Asset Manager ES net long position
  890,877 contracts (33.64% of OI); the NQ and RTY legs could not be
  reconciled between two independent pulls this edition (likely differing
  contract codes) and were not used. Re-pull both legs fresh at the next
  opportunity rather than reusing edition 88's unreconciled figures.
- **GBP/USD, EUR/USD, USD/JPY, DXY cross-vendor status — see the dedicated
  Standing Facts entry.** Edition 88: DXY 105.97 (+0.23% on Investing.com's
  own day-over-day read, though its own Thursday anchor itself mismatched —
  see the dedicated entry), EUR/USD 1.0666 (-0.54%), GBP/USD 1.2771 (-0.15%),
  USD/JPY 161.79 (+0.16%), all Investing.com, with EUR/USD/GBP/USD/USD-JPY's
  Thursday anchors all matching exactly. Yahoo was not specifically
  re-tested this edition.
- **Gold/silver clean close on a non-event day:** USAGOLD remains a confirmed
  permanent standing gap, not attempted since edition 39. **Edition 88 found
  gold and silver both clean** (gold $3,657.89/oz -0.99%, Thursday anchor
  $3,694.52 matching edition 87's published $3,694.80 closely; silver
  $42.90/oz -1.20%, Thursday anchor matching edition 87's published $43.42
  exactly) — no vendor-revision trap on either metal this edition, a
  reversal from the pattern seen in 5 of the 6 previous tracked editions.
- **China CPI/PPI (monthly), China Q3 GDP, US GDP/PCE/import-export
  prices/industrial production, University of Michigan consumer sentiment,
  China's October PMI, the November 2026 Philadelphia Fed survey, Q3 2026
  GDP second estimate + corporate profits, October 2026 durable goods
  orders, the 25 Nov 2026 Beige Book, the November 2026 Richmond Fed
  Manufacturing Index, the November 2026 ISM Manufacturing PMI, the November
  2026 ISM Services PMI, October 2026 factory orders, November 2026 CPI,
  November 2026 retail sales, November 2026 industrial production, the
  December Philadelphia Fed Manufacturing Index, and now November 2026
  export prices plus November 2026 housing starts/permits (both resolved at
  edition 88):** all closed threads — see Standing Facts above. UMich final
  December sentiment and the Conference Board's November LEI are both
  resolved at edition 88 via strong secondary corroboration rather than a
  direct primary fetch (see the dedicated entries) — low priority to
  re-attempt a primary fetch absent a contradiction. November housing
  completions remain unavailable (Annex B). Jobless claims (week ended 12
  Dec) resolved at edition 87; no new weekly release fell inside edition 88's
  window.
- **Henry Hub natural gas:** the front-month contract remains **NGF7
  (January)**, confirmed still front-month at edition 87 — no roll yet (next
  roll not due until approx. 29 December 2026). **Root cause identified at
  edition 89: EIA's own spot-price series updates WEEKLY, not daily** (its
  coverage at edition 89 ran only through 18 Dec, with the next update due 23
  Dec) — this structurally explains the inability to source a same-day
  settle at editions 88 and 89 and is not a one-off access failure. Secondary
  sources at edition 89 conflicted sharply (one continuous-contract feed
  showed $3.571 for 18 Dec and $3.50 for 22 Dec, far from edition 88's
  $3.25-3.28 secondary cluster) and were not used. **Standing fix for edition
  90 onward: stop expecting a daily EIA read and try an exchange-direct NYMEX
  settlement source instead**, since the EIA page will structurally never
  have same-day data.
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
  34, updated with fresh data at editions 78, 83, 86 and 88 (ES leg only at
  88 — see the dedicated Standing Facts entry for the NQ/RTY reconciliation
  gap).
- **Named-desk confirmation of individual index-fund passive-flow figures**
  tends to come from independent research Substacks/blogs rather than a
  sell-side desk by name — treat as citable but note it's not a
  bulge-bracket named source.
- **Analyst price targets on NVDA/AMD/AVGO:** the dry spell fully closed out
  as of edition 84. No new dated action was found on any of the three at
  edition 88 beyond the broad rally itself (a price move, not a fresh
  analyst note).
- **Single-aggregator-only movers lists need individual verification.**
  Editions 88 and 89 both continued this discipline, individually
  re-verifying each tracked ticker via stockanalysis.com history tables and
  SEC EDGAR CIK-based lookups (and, at edition 89, flagging a cluster of
  secondary-aggregator-only movers as unusable rather than using them — see
  the dedicated Standing Facts entry); no new ticker-price near-miss was
  found at either edition (see the dedicated "Two header details" entry).
- **The DOL's weekly initial-jobless-claims release document** — a direct
  fetch SUCCEEDED at edition 82 but returned unparseable content at edition
  87; not re-tested at editions 88 or 89 since no new release fell inside
  either window (next due 24 Dec, for the week ended 19 Dec — likely inside
  edition 90's window). Try the direct dol.gov path first at edition 90 once
  that release is in-window, keeping
  Trading Economics and investinglive.com ready as the fallback.
- **federalregister.gov's direct search interface remains blocked**
  (first logged at edition 48). **The Federal Register's own developer API
  (`federalregister.gov/api/v1`) remains the clearly-established first
  approach whenever the search UI is blocked.** Not needed again at editions
  82 through 88.
- **SEC EDGAR's `cgi-bin/browse-edgar` company-search page (filtered by CIK
  and form type 8-K) is a highly reliable, fast way to confirm both WHETHER
  a company has reported on a given date and to find the accession number
  for the underlying exhibit — though a NAME search can still miss a filing
  a CIK search would find, or worse, return a different (legacy/inactive)
  entity's CIK entirely.** Edition 88 used it again for Rubrik (CIK
  0001943896, confirmed still no new 8-K since 30 Nov — now a 12th straight
  unexplained session).
- **ECB's current policy rate — remains LIVE** (deposit 2.75%, main refi
  2.90%, marginal lending 3.15%, effective 23 Dec 2026), unchanged from
  edition 87, confirmed via cross-corroborated secondary sourcing. **The
  Council's next meeting date (approx. 4 Feb 2027) remains secondary-sourced
  only — ecb.europa.eu was not independently re-attempted at edition 88, open
  for edition 89 to confirm if it becomes directly reachable.**
- **NFIB Small Business Optimism Index:** nfib.com returned HTTP 403 at
  edition 62; Trading Economics worked as a fallback, carrying the October
  reading (97.8). Not re-attempted since (no new monthly release inside any
  recent window).
- **Banxico's current rate and next policy-decision date:** HELD at 6.25% on
  17 Dec 2026 (4-1 vote, Heath's final dissent) — unchanged from edition 87.
  **The next decision date and Heath's successor both remain unsourced — open
  for edition 89 (Annex B); banxico.org.mx not independently re-attempted at
  edition 88.**
- **Riksbank's December vote split and next decision date:** the vote split
  from the 16 Dec hold remains unpublished (minutes due 22 Dec 2026, likely
  inside edition 89's window); the next decision date **remains RESOLVED**
  (meeting 2 Feb 2027, decision 3 Feb 2027, via riksbank.se directly,
  confirmed at edition 87) — closed thread, do not re-derive the date.
- **A primary Supreme Court slip opinion is directly fetchable when a case
  name and docket number are known: `supremecourt.gov/opinions/<term>pdf/
  <docket>_<hash>.pdf`, readable via `pdftotext`.** Technique proven at
  edition 81; not needed again through edition 88, but kept in mind for any
  future legal/regulatory thread where a specific case is identifiable.
- **An official body's own calendar/schedule page, fetched directly, can
  resolve a long-unconfirmed date thread.** Proven repeatedly (SCOTUS at 81,
  Banxico and the Lutnick format at 82, Riksbank and the ECB timing at 86,
  the BoE and Riksbank at 87). **Edition 88 reused this again for the Bank of
  Japan (its own press release PDF, directly fetched, confirmed the 7-2 hike
  outright), the Bank of England (its own schedule page, confirmed the next
  decision date outright) and Norges Bank (its own calendar page, confirmed
  the next decision date outright)** — while the ECB's and Banxico's own
  sites remain less directly reachable, needing secondary corroboration
  instead. **Standing guidance reinforced: try the direct fetch first, but
  success rate varies institution to institution and is not guaranteed even
  for a body that has worked directly in a prior edition.**
- **Oracle's own investor-relations press releases, hosted on q4cdn.com and
  linked from the JS-rendered investor.oracle.com landing page, ARE directly
  fetchable once the underlying PDF/exhibit URL is located.** Not needed
  again at edition 88 (Oracle's core figures are fully settled); the
  technique remains available for any future earnings-release sourcing
  problem of the same shape. A similar direct-fetch approach worked cleanly
  at edition 88 for Micron's and Darden's own investor-relations releases.

## Production notes (technical)
- Charts: matplotlib → PNG, referenced from HTML. **Figsize should scale to
  the chart's category count, not use one fixed size for everything.** Use
  `(9.8, 1.55)` as the baseline for an 11-category sector-ETF-proxy panel,
  but **default to `(9.8, 1.75)` for any 11-category sector panel going
  forward**, per the theory (confirmed across many editions since 83) that
  the trigger is category count, not value clustering. **Default to
  pad_frac=0.30** for the sector-ETF panel regardless of height. For a
  movers chart with a moderate cluster of values (edition 88: 10 categories,
  largest-to-second-largest ratio approx. 1.55x), pad_frac 0.18 rendered
  cleanly on the first attempt — continue trying pad_frac in the 0.18-0.30
  range from the start depending on how tightly clustered the values are.
  **Always render and visually inspect (via the Read tool) the actual PNG at
  or near full resolution before embedding it** — edition 88's two charts
  both rendered clean on the first attempt with no label overlap and
  correctly cited Annex C source [2] in both axis labels, re-checked against
  the final numbering as the edition-86 lesson requires.
- **Capped-outlier label-overlap fix (from edition 45):** shorten the
  per-bar suffix to a single trailing asterisk and add one footnote to the
  chart's x-axis label instead. No edition since 45 has actually needed
  outlier capping, including edition 88's approx. 1.55x ratio.
- **A grouped (two-series) horizontal bar chart — needed for the CFTC
  Asset-Manager-vs-Leveraged-Funds positioning chart — requires custom chart
  code.** Built at editions 44, 49, 54, 65, 78, 83; **not needed at editions
  84 through 88** (fresh CoT data existed at edition 88 — see the dedicated
  Standing Facts entry — but positioning was not the day's dominant story).
  A figure-level legend (`fig.legend(...,
  loc="lower center", bbox_to_anchor=(0.5, 0.0))` combined with
  `fig.tight_layout(rect=(0, 0.12, 1, 1))`) remains the pattern to reuse next
  time a fresh CoT report becomes the dominant story.
- PDF: HTML → Chromium print-to-PDF via Playwright. Launch Chromium with an
  explicit `executablePath` and `--no-sandbox`. Do not run `playwright
  install`.
- Set margins in **exactly one place** — either the CSS `@page` block or the
  Playwright `page.pdf()` margin option, never both. Edition 88 used the
  established `page.pdf()`-only pattern again with no issue.
- **At most ONE forced `page-break-before` in the whole document:
  immediately before Annex A — and on a spillover edition, none at all.**
  **Edition 88 was NOT a spillover edition** — sections 1-6 ended cleanly on
  page 3, the single `pagebreak` div was kept, and the annex opened a clean
  page 4 with ample white space remaining. **Checklist reminder: run `grep
  -c 'class="pagebreak"'` right after drafting, before the first render** —
  the count should be 1 (non-spillover) or 0 (spillover).
- **MAJOR LESSON from edition 60, reinforced repeatedly since: a CSS
  multi-column block can strand ANY of Annex A, B or C, the specific culprit
  varies edition to edition, and the highest-leverage fix also varies.**
  Edition 88 had no stranding at all — the first clean one-render edition
  since 84, breaking the three-straight (85, 86, 87) Method-note-alone
  phantom-stranding streak. `column-fill`'s default (`balance`) remains the
  right choice; the `auto` experiment from edition 60 remains reverted.
- **Every table's header row goes in `<thead>`, so a table that runs onto a
  second page repeats its header there.** The stylesheet carries
  `table thead { display:table-header-group; }` and `table tr
  { break-inside:avoid; }`.
- **A markup-correctness trap, logged at edition 47: nest every
  `<sup class="ref">` tag inside a `<td>...</td>` pair, never as a sibling of
  one inside a `<tr>`.** Editions 55 through 88 all ran the proactive grep
  and found zero instances, a THIRTY-FOURTH consecutive clean sweep.
- **A DIFFERENT, newly-caught markup trap at edition 81: never combine two
  citation numbers inside one `<sup class="ref">` tag.** `check_refs.py`'s
  regex only matches one bracketed number per tag, so a combined tag
  silently fails to register either citation as "used." Clean again at
  edition 88 (a FIFTH straight clean edition after edition 83's severe
  recurrence) — keep running the dedicated grep unconditionally every
  edition regardless of recent streak length.
- Always verify the render: `pdftoppm -png -r 100` (or similar) and actually
  read the page images before delivering. **Edition 88 needed only ONE
  render to converge**: the draft came back at exactly 4 pages on the first
  attempt, with sections 1-6 ending cleanly on page 3 and the annex occupying
  a comfortably under-full page 4 — no spillover, no stranding, no chart or
  CSS issue. A small number of cosmetic text fixes (replacing a few full
  weekday names with the house style's abbreviated form in the meta line and
  Section 1's opening sentence — see the dedicated "Confirmed format" entry)
  were made and the document was re-rendered to confirm the page count held
  at 4, which it did. Final source count 26/26 clean, zero stray tildes,
  zero combined-sup-tag and zero `</td><sup` instances. Recent render-count
  history: 85 two renders; 86 three renders; 87 two renders; 88 one render
  (plus one confirmatory re-render after a cosmetic text fix, not a layout
  fix) — the cleanest convergence since edition 84.

### Working settings (current baseline — retightened at edition 39 under
genuine evidence of overflow; confirmed stable across many editions'
genuinely different content volumes. Treat as the durable default; the lever
to pull on a high-volume or overflowing day is first checking for duplicated
content across sections, then merging/trimming redundant content, then
considering a citation-count-AND-wording reduction or cutting a third chart
entirely — not loosening the CSS further.)
- Letter size. Body **8.0pt** / line-height **1.20**, serif; `p`
  margin-bottom **2.4px** (matching the template baseline; editions 82
  through 88 all used this unchanged — content/annex/chart fixes, not CSS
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
  reused at editions 77-88: when many central-bank decisions cluster in
  the forward calendar, consolidate them into one Section 6 row rather than
  repeating Section 3's per-bank detail.** An optional "Commodities &amp; FX
  levels" table (combined commodities/FX/Treasuries, 10-17 rows) is the
  standing default primary table for Section 4. **Edition 88 used 12 rows**
  (WTI, Brent, Henry Hub [marked unavailable], gold, silver, LME copper cash
  and 3-month, DXY, EUR/USD, GBP/USD, USD/JPY, combined Treasury row).
- **Edition 88 needed only one render to converge** — a clean, non-spillover
  edition with no stranding of any kind, the first such clean convergence
  since edition 84, despite covering a genuinely dense session (a BoJ hike,
  quad/triple witching, two index reconstitutions, a freshly-posted CFTC
  report, and a divergent Micron/Darden earnings pair, on top of the
  standing Rubrik/RH/Costco/Ciena threads). Reinforces yet again that page
  pressure tracks how the draft was written more than how much news there
  was to cover. Resist the temptation to loosen the CSS baseline further in
  response to any single edition's render count or page shape — in either
  direction.

**Chart selection guidance.** Placement is not editorial for the first two
charts:

- **Sector-ETF performance chart → Section 1 (Market recap), every
  edition.** Same-day closes by default. **Edition 89 used a single-day
  bar**: only 6 of 11 sectors higher, breaking the prior two-session 11-of-11
  clean-sweep streak — Communication Services (+1.09%) led, Consumer Staples
  (-2.11%) the clear outlier/weakest. Used the default taller 1.75in figsize
  and pad_frac 0.30, rendered cleanly on the first attempt.
- **Single-stock movers bar → Section 2 (Equities), every edition.**
  **Edition 89 used 10 categories** (CARS, GM, RBRK, ORCL, CIEN, MU, COST,
  DRI, AMD, RH) — spanning the Cars.com M&amp;A deal, GM's Nasdaq-100 debut,
  Rubrik's 13th unexplained session, and RH's sharp reversal; the broader
  AI/chip-equipment names (KLA, Applied Materials, Lam Research, Qualcomm,
  Broadcom, Supermicro, HPE, Dell, Nvidia, Jabil) were covered in prose/table
  but not the chart itself, consistent with the 10-category convention. The
  CARS/GM ratio (approx. 4.3x) was the closest this report has come to the
  approx.-5x outlier-capping threshold without crossing it.
- **A third chart only when positioning or volatility is genuinely the
  day's dominant story**, never to fill a page:
  - Fresh CFTC CoT data → the ES/NQ/RTY asset-manager-vs-leveraged-funds
    positioning chart, in **Section 5**. Built at editions 24, 34, 39, 44,
    49, 54, 65, 78, 83. **Not needed at editions 84 through 89** — no fresh
    report posted since edition 88's Wed 16 Dec data (next due Wed 23 Dec),
    and edition 89's own contribution was resolving the NQ/RTY reconciliation
    method, not fresh data. The next opportunity is the Wed 23 Dec report,
    likely inside edition 90's window — use the now-identified standard
    consolidated contract codes for the Nasdaq-100 and Russell legs.
  - A single dominant earnings print with a clean, well-sourced
    implied-vs-realized-move story → a three-bar implied/historical-average/
    realized move chart in **Section 2**. Not used at editions 55 through
    89 — no edition in this stretch has sourced clean implied-vs-realized
    data for a single dominant earnings print.
  - A holiday/preview edition with no fresher data → VIX futures term
    structure with event annotations, in **Section 5**. Not used at
    editions 55 through 89.

**Edition 90 (expected to cover whichever NYSE session(s) the next trigger's
window reaches — most likely Tuesday 22 December 2026's session).** Edition
89 saw breadth narrow sharply (6 of 11 sectors higher, breaking the prior
two-session 11-of-11 clean-sweep streak) even as all four indices extended a
fourth straight gain; Capital One agreed to acquire Cars.com (+31.96%); GM
rose +7.44% debuting in the Nasdaq-100; Rubrik's unexplained streak reached a
13th session; RH sharply reversed its three-session bounce (-7.21%, no
driver); the chip complex split between equipment names (down) and
hardware/hyperscale names (up); the BoJ's and ECB's next meeting dates both
resolved, as did the December jobs report's release date; the CFTC's NQ/RTY
reconciliation puzzle from edition 88 was explained (multiple contract codes
sharing one label); the CBOE feed's percent-change bug did NOT recur; and the
combined-sup-tag trap recurred once (caught and fixed pre-render). Verify
directly rather than assuming:
- **Whether Brent's Monday contract-labeling conflict resolves** — three
  wires called it "February" at approx. $90.6, inconsistent with the H7
  (March) anchor this report has tracked; confirm Brent's actual front-month
  contract code directly against an exchange-level source.
- **Henry Hub's actual settle, now that EIA's weekly update (due 23 Dec) may
  have caught up** — root cause (EIA's spot series updates weekly, not daily)
  was identified at edition 89; consider trying an exchange-direct NYMEX
  source instead of continuing to expect a daily EIA read.
- **DXY's close, to see whether the Investing.com-specific internal-
  inconsistency (new at 87, recurred at 88) recurs a third time** — edition
  89 found no Monday-dated figure from either Investing.com or babypips.com
  to test; the two-vendor cross-check technique remains the tool whenever a
  dated figure becomes available.
- **The Riksbank's 16 Dec board vote split** — minutes were due 22 Dec 2026,
  the day after edition 89's window closed; check riksbank.se directly.
- **Banxico's next scheduled decision date and Deputy Governor Jonathan
  Heath's successor** (his term ended 31 Dec 2026) — both still unsourced;
  banxico.org.mx returned HTTP 404 on direct attempts at edition 89; an
  unconfirmed secondary source suggests no January 2027 meeting.
- **Whether a hearing date is set for Nvidia board members Harvey Jones/
  Suzanne Johnson/John Dabiri/Stephen Neal, GC Tim Teter, or Commerce Under
  Secretary Jeffrey Kessler** ahead of the 29 Jan 2027 deadline, and whether
  Jensen Huang's written statement on Nvidia's AI-system-ownership plan
  becomes directly readable.
- **Any US government readout or confirmed truce-extension action on the
  Trump-Xi G20 dinner** — still pending after FOUR straight editions of
  direct checking against whitehouse.gov; the reciprocal-tariff truce expires
  10 Jan 2027.
- **November housing completions** — not given in the Census release found
  at edition 88; not re-attempted at 89.
- **The November 2026 Chicago Fed National Activity Index figure** — its
  21 Dec 2026 release date is confirmed but the published value could not be
  retrieved at edition 89 (chicagofed.org returned stale cached content).
- **Monday's market-wide options put-call ratio and session-matched implied
  vol/skew for Oracle, Anthropic and the AI/chip complex** — none could be
  sourced as dated, session-matched figures at edition 89.
- **Whether a confirmed, dated figure for Friday 18 Dec's quad/triple-
  witching realized volume or volatility ever surfaces** — still only
  pre-event desk estimates through edition 89.
- **RH's reversal** — does Monday's -7.21% drop extend or does the bounce
  resume; still no driver found for either direction.
- **Costco's reversal, and whether Ciena resumes an unexplained streak**
  after both went quiet/reversed Monday.
- **Rubrik's now-13-straight-session unexplained streak** — keep checking
  EDGAR directly (CIK 0001943896).
- **Whether Micron's or Darden's continued drift (both extended Friday's
  direction Monday, at a milder pace) persists.**
- **Whether the chip-equipment/chip-hardware split (AMD, KLA, Applied
  Materials, Lam Research, Qualcomm down vs. Broadcom, Supermicro, HPE, Dell
  up) persists or re-converges**, and whether the cybersecurity/quantum
  cohort's eighth distinct shape (cyber modestly up, quantum down) continues
  or fades.
- **Whether GM's, Hilton's, Kimberly-Clark's, Medline's and Anthropic's
  reactions to their first Nasdaq-100 sessions prove durable** on a second
  session's evidence.

Dates to hold on to (edition-to-session mapping: 87 published Fri 18 Dec,
covering Thu 17 Dec; 88 published Mon 21 Dec, covering Fri 18 Dec, a
weekend-spanning single-session window; 89 published Tue 22 Dec, covering Mon
21 Dec). US government funding: RESOLVED (CR to 19 Mar 2027, signed 12 Dec
2026 — no tracking needed until that date approaches). Bank of Japan HIKED to
1.50% 18 Dec 2026; next meeting 21-22 Jan 2027 (NEW, resolved edition 89).
NYSE early close (1:00pm ET) 24 Dec 2026, now 2 days out; Christmas (NYSE
closed) 25 Dec 2026, now 3 days out. Riksbank December meeting minutes due
22 Dec 2026. Q3 2026 GDP third estimate (plus Nov PCE/core PCE, Nov new home
sales) due 23 Dec 2026. USTR hearing-request deadline 5 Jan 2027. December
2026 jobs report confirmed for Fri 8 Jan 2027 (NEW, resolved edition 89). Next
FOMC meeting 26-27 Jan 2027; next BoC meeting 27 Jan 2027; Norges Bank's next
decision 21 Jan 2027; USTR excess-capacity ITC hearing 25 Jan 2027;
Nvidia-related further Senate testimony sought by 29 Jan 2027; Bank of
England's next decision 4 Feb 2027; next RBA meeting 8-9 Feb 2027; Riksbank's
next decision 3 Feb 2027 (meeting 2 Feb); ECB's next meeting 3-4 Feb 2027
(NEW, resolved edition 89, sharpened from the prior approx.-4-Feb estimate);
Lagarde expected to step down 7 Feb 2027 (one source said 8 Feb); SNB's next
assessment 18 Mar 2027. Banxico's next decision date and Heath's successor
both remain unsourced.
**The next monthly settled-facts audit falls on whichever edition covers
the first NYSE session on or after 1 January 2027.**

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

**The spec carried into edition 89 was over the 100,000-byte threshold
(131,338 bytes) — this run (producing edition 89's own carried-forward spec)
condenses the log again.** This run folds edition 87 into the mega-block
(now "Editions 1-87"); edition 88's own full-detail entry is condensed down
to a medium paragraph; edition 89 is added in full detail. There is no
maximum size; condensing is housekeeping done by the run itself, not a check
to pass.

**Editions 1–87 (condensed):** established the format (edition 1 baseline;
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
notice). Edition 79 (Tue 8 Dec, covering Mon 7 Dec): Tesla/SpaceX merger
talks were confirmed terminated (TSLA -10.36%); the Nvidia-linked chip
selloff extended as the Semafor-reported premise was itself confirmed; a
page-1 correction fixed edition 78's wrong Huang-transcript claim; US
government funding escalated (a pulled procedural vote). Edition 80 (Wed 9
Dec, covering Tue 8 Dec): a narrow-breadth bounce led by a genuine
cybersecurity catalyst (SailPoint's beat, a Mizuho sector note lifting
Fortinet/Cloudflare/Palo Alto); Synopsys posted a record beat-and-raise; RBA
held as expected; Riksbank's date conflict resolved; a not-yet-primary-
confirmed report suggested the Supreme Court had struck down IEEPA tariffs
(resolved next edition). Edition 81 (Thu 10 Dec, covering Wed 9 Dec): the
Fed hiked 25bp to 4.00%-4.25% (12-0, hawkish dot plot) and the Bank of
Canada surprised with its own 25bp hike to 2.75%; the S&amp;P round-tripped
an intraday 1.4% dip to close essentially flat; Broadcom and Synopsys
extended cleanly; Nvidia's 10-Q was finally filed; this report's
longest-running open thread closed (SCOTUS's 6-3 IEEPA ruling,
20 Feb 2026, primary-confirmed); 25/25 sources clean after fixing a
combined-sup-tag trap (nine instances). Edition 82 (Fri 11 Dec, covering
Thu 10 Dec): a uniform risk-off session (0 of 11 sectors higher, the worst
breadth on record) as markets digested the Dec 9 hike alongside firm
November CPI and a fresh Nvidia governance shock (Huang's House
Intelligence briefing); a new Costco/Ciena/RH/Birkenstock "beat-but-fell"
cluster emerged; Banxico's next-decision date and Lutnick's hearing format
both resolved via primary calendar pages; EUR/USD and GBP/USD both flipped
sign between vendors, resolved via a new internal-DXY-consistency
diagnostic. Edition 83 (Mon 14 Dec, covering Fri 11 Dec, a weekend-spanning
single-session window): a narrow tech-led bounce as government funding
resolved (CR passed 82-14, signed 12 Dec) and oil crashed on a bearish IEA
surplus revision; RH collapsed 22.61% on its guidance cut; Dell fell 8.85%
on a secondary-sourced Nvidia ownership-shift report; the NVDA/AMD/AVGO
analyst dry spell broke for two of three names; needed approx. 11-14
renders to converge — a record, driven by a severe combined-sup-tag
recurrence and a stubborn Method-note phantom-stranding case resolved only
by shrinking chart3's figsize. Edition 84 (Tue 15 Dec, covering Mon 14 Dec):
a risk-off Monday ahead of Oracle's report (only 2 of 11 sectors higher);
Oracle's Q2 FY2027 beat (revenue $22.089bn +38%, cloud $14.328bn +80%, OCI
$10.037bn +146%) drew only a muted AH reaction (+1.37%) that did not hold;
RH's slide extended a second session on a wider downgrade cascade; the
NVDA/AMD/AVGO analyst dry spell closed out completely; Rubrik's unexplained
streak reached an eighth session; Birkenstock's disputed analyst action got
MORE complicated (two competing downgrades surfaced); NYSE's Christmas Eve
half-day was primary-confirmed as Thursday 24 Dec; converged in ONE render,
27/27 sources clean. Edition 85 (Wed 16 Dec, covering Tue 15 Dec): a
uniformly risk-off session despite Oracle's blowout earnings (0 of 11
sectors higher, tying this report's worst-ever breadth reading); Oracle
extended sharply into the regular session (+9.86% to $108.32) rather than
fading; November PPI cooled on the month but held elevated y/y; the Trump-Xi
G20 dinner occurred with no readout by cutoff; Nvidia fell a second straight
session with no driver while AMD/Broadcom rebounded; Rubrik's unexplained
streak reached a ninth session; a broader vendor-anchor-mismatch instance
hit gold, silver and (for the first time) oil, while LME copper and Treasury
par yields stayed clean; VIX rose a second session to 25.40, a tenth
straight clean CBOE read; converged in TWO renders (spillover plus a Method-
note phantom-stranding fix via cutting twelve duplicate Annex A bullets down
to two); 28/28 sources clean, one stray tilde caught and fixed. **Edition
86** (Thu 17 Dec, covering Wed 16 Dec): a sharp, broad risk-on reversal —
this edition's own stated sector-breadth figure ("9 of 11") was later shown
to be a drafting-stage miscount of its own listed sector figures, which
actually summed to 8 of 11 (corrected the next edition via a page-1
correction box) — led by Technology (XLK +2.99%). S&amp;P 500 6,974.08
(+1.2%), Dow 47,916.42 (+0.4%), Nasdaq Composite 23,448.50 (+1.5%), Russell
2000 2,606.77 (+0.8%), all cross-checked cleanly against edition 85's own
published Tuesday closes. Jabil's (JBL) Q1 FY2027 beat-and-raise was the
session's largest single-stock mover (+20.99% to $287.42, SEC-EDGAR-
confirmed), with a broad, largely uncatalyzed rebound across the AI/cloud/
hardware complex (Ciena +13.68%, AMD +9.30%, Supermicro +9.25%, Dell +8.18%,
HPE +4.03%, Nvidia +3.41%, Broadcom +3.07%). Oracle extended its post-
earnings pop a second session (+3.79% to $112.42) and this edition finally
obtained its primary RPO figures (Q2 FY2027 $638bn vs. Q1's $664bn, approx.
-3.9% q/q), closing a three-edition-old open thread. Rubrik rose +6.27% to
$113.48, a TENTH consecutive unexplained session. RH rose +4.66% to $59.01,
its first up session after three straight declines tied to its guidance-cut
collapse. Riksbank held its policy rate at 2.00% on 16 Dec, easing its own
tightening bias; the ECB's standing 16-vs-17-Dec decision-timing ambiguity
resolved to day 2 (17 Dec); the Trump-Xi G20 dinner produced only a partial,
one-sided (Chinese-only) readout with no US readout and no confirmed
truce-extension action. November retail sales printed (headline $748.7bn,
"virtually unchanged" m/m, +6.2% y/y), caught via a general macro-calendar
sweep. The vendor-retroactive-revision trap recurred a 4th time in 5 tracked
editions, newly (if lightly) touching oil, while LME copper and Treasury par
yields stayed clean. The VIX complex fell sharply (-6.42% to 23.77) to an
ELEVENTH straight clean CBOE read, with the term structure returning to
clean contango; the CFTC announced a structural move to twice-weekly CoT
publication. Converged in THREE renders (a spillover case plus the same
Method-note phantom-stranding shape as edition 85, fixed via wording trims,
plus a confirmatory fourth re-render for a chart-citation-number fix caught
on visual inspection); 21/21 sources clean, one stray tilde caught and
fixed (the same failure shape as edition 85 — quoting a literal
tilde-containing code span rather than describing it in prose).

**Edition 87** (Fri 18 Dec, covering Thu 17 Dec): a page-1 correction fixed
edition 86's own sector-breadth miscount (8 of 11, not 9). An 11-of-11
sector clean sweep (only the second ever) lifted S&amp;P 500 7,196.60
(+3.2%), Dow 48,973.79 (+2.2%), Nasdaq Composite 24,420.18 (+4.1%), Russell
2000 2,667.86 (+2.3%). Lutnick's public Senate Banking testimony produced no
fresh Nvidia de-rating catalyst and a broad chip rally dominated (NVDA
+11.75%, AMD +11.60%, SMCI +10.42%, DELL +8.39%, AVGO +7.87%, JBL +7.16%,
ORCL +6.75% its fourth straight post-earnings extension); Rubrik rose +5.46%
to $119.68, an eleventh unexplained session, producing the closest-ever
ticker-price near-miss against Oracle's $120.01. Birkenstock's
analyst-attribution dispute resolved. "Super Thursday" split: BoE held 4.00%
(5-4), Norges Bank held 4.50%, Banxico held 6.25% (4-1, Heath's final
dissent), ECB hiked 25bp to 2.75% deposit (its third 2026 hike, Lagarde's
expected last before stepping down 7 Feb 2027, de Cos confirmed successor).
Riksbank's next decision resolved to 3 Feb 2027. The Trump-Xi G20 follow-up
stayed stuck at a partial, one-sided readout. November industrial production
-0.1% m/m, the Philadelphia Fed index fell to 2.3, November import prices
+0.8% m/m/+9.7% y/y, jobless claims 181,000. The vendor-revision trap
recurred a fifth time in six editions, with a new DXY-specific mismatch; VIX
crushed to 20.38, a twelfth straight clean CBOE read. Converged in two
renders, 27/27 sources clean, zero stray tildes.

**Edition 88 (condensed)** — Monday 21 December 2026, covering Friday 18
December 2026's full session (weekend-spanning single-session window). No
correction box needed. The Bank of Japan hiked 25bp to 1.50% (7-2 vote),
its highest rate since 1995, effective 21 Dec — capping a week in which five
central banks moved (Fed, BoC, BoE, ECB, BoJ). A record quad/triple-witching
session (Citigroup estimated approx. $7.6tn of options notional) extended
the rally into a second consecutive 11-of-11 sector clean sweep: S&amp;P 500
7,301.33 (+1.46%), Dow 49,574.63 (+1.23%), Nasdaq Composite 24,888.18
(+1.92%), Russell 2000 2,687.17 (+0.72%). Two index reconstitutions took
effect ahead of Monday's open (S&amp;P 500's December rebalance; the
Nasdaq-100's annual reconstitution adding Anthropic, GM, Hilton and
Kimberly-Clark, with the full removals list not yet confirmed). Rubrik's
unexplained streak reached a twelfth session (+9.67% to $131.25); Oracle
extended to a fifth straight post-earnings session (+0.37%, its smallest
gain); Ciena broke its up-streak (-1.55%); Costco extended its drift
(+2.09%); RH's bounce extended a third session (+1.69%). Micron's record
beat-and-raise drew a -6.22% sell-off on guidance-vs-expectations while
Darden's EPS miss drew a +5.99% rally on raised guidance and a new Olive
Garden/Uber Eats tie-up, the same session. The cybersecurity/quantum cohort
resurfaced (CrowdStrike, Zscaler &gt;5%, Palo Alto Networks +4.61%). The
BoE's and Norges Bank's next-decision dates both resolved (4 Feb 2027, 21
Jan 2027); November export prices, housing starts/permits, UMich final
sentiment and the Conference Board's LEI all resolved. The CFTC's Wed 16 Dec
CoT report posted (ES leg reconciled, NQ/RTY did not) but wasn't the
dominant story. The vendor-retroactive-revision trap recurred on WTI a
second straight edition while an apparent Brent anomaly proved a contract
roll; Henry Hub's settle could not be sourced; gold/silver/LME
copper/Treasury yields stayed clean; the DXY-specific internal-inconsistency
trap recurred a second straight edition, isolated via a two-vendor
cross-check. The VIX complex crushed to 17.39 (-14.67%) but the CBOE feed's
percent-change bug recurred, breaking a four-straight clean streak.
Converged in a single render — the first clean, non-spillover edition since
edition 84; 26/26 sources clean, zero stray tildes.

**Edition 89 (most recent — full detail)** — Tuesday 22 December 2026,
covering Monday 21 December 2026's full session (research window Sun 20
Dec 2026 20:00 ET through Mon 21 Dec 2026 20:21 ET — a weekend-spanning
window with exactly one NYSE session inside it, the first session after
Friday's quad/triple-witching expiry). No monthly audit due (next falls on
the first edition covering a session on or after 1 January 2027). No
correction box was needed — nothing from a prior edition's published figure
turned out to be wrong.

**All four major indices extended Friday's rally into a FOURTH straight
gain, but sector breadth narrowed sharply from Friday's second consecutive
11-of-11 clean sweep to just 6 of 11 sectors higher.** S&amp;P 500 7,349.16
(+47.83, +0.66%), Dow 49,799.83 (+225.20, +0.45%), Nasdaq Composite
25,017.28 (+129.10, +0.52%), Russell 2000 2,695.66 (+8.49, +0.32%) — all
four confirmed via AP's own wire (two independent mirrors) and cross-checked
exactly by point-change arithmetic against edition 88's own published
Friday closes. ETF proxies broadly confirmed the move (SPY +0.56%, DIA
+0.41%, IWM +0.29%) except QQQ, flat at +0.01% against the Nasdaq
Composite's +0.52% — plausibly reflecting the Nasdaq-100's own annual
reconstitution reweighting at Monday's open. Communication Services (XLC
+1.09%) and Energy (XLE +0.83%) led; Consumer Staples (XLP -2.11%) was by a
wide margin the session's weakest sector, dragged by Costco's reversal, with
Real Estate (XLRE -0.81%) next-weakest.

**Capital One agreed to acquire Cars.com for $17.00/share cash (approx.
$993m equity value), sending CARS up +31.96% — confirmed directly via
Capital One's own 8-K.** General Motors rose +7.44% in its first session
inside the Nasdaq-100 following Monday's annual reconstitution (driver
attributed only by a single secondary source to the index inclusion
itself). Rubrik's unexplained-move streak reached a THIRTEENTH consecutive
session (+6.21% to $139.40), still with zero EDGAR-confirmed driver (CIK
0001943896, no new 8-K since 30 Nov) — unambiguously the longest-running
open thread in this report's history. RH sharply REVERSED its three-session
post-guidance-cut bounce with a -7.21% drop to $56.53, again with no
catalyst found across multiple secondary outlets checked — this thread is
now genuinely unresolved in both directions. Costco broke its own
multi-session unexplained drift with a -1.00% decline to $1,030.56, the
session's largest single drag on Consumer Staples; Ciena went essentially
flat (+0.09% to $293.56). Micron and Darden both extended Friday's reactions
a further session in the SAME direction (Micron -0.79% to $800.00; Darden
-1.45% to $241.80, giving back part of Friday's pop). **The AI/chip complex
split along a new fault line**: chip-equipment names fell together (AMD
-1.54%, alongside Applied Materials, Lam Research, KLA and Qualcomm all down
3%+, per secondary commentary not independently corroborated against a
primary catalyst) while chip-hardware/hyperscale names rose (Broadcom
+2.42%, Supermicro +1.50%, HPE +0.29%, Dell +0.40%, Nvidia roughly flat
+0.16%, Jabil -0.48%). The cybersecurity/quantum cohort produced its EIGHTH
distinct shape: cyber extended only modestly (CrowdStrike +0.38%, Zscaler
+0.61%, Palo Alto Networks +1.19%, Fortinet +2.80%, SailPoint +4.89%) while
quantum reversed (IonQ -1.33%, Rigetti -3.26%). Anthropic, trading its first
Nasdaq-100 session, fell -4.24%. The Nasdaq-100's full reconstitution list
is now confirmed via Nasdaq's own release: five additions (Anthropic, GM,
Hilton, Kimberly-Clark, Medline) and five removals (Alnylam Pharmaceuticals,
CoreWeave, DexCom, Microchip Technology, Old Dominion Freight Line),
completing edition 88's partial list. A cluster of other large moves (AST
SpaceMobile, Rivian, Stellantis, Ford, CoStar Group, Roblox, Vistra, Reddit,
Astera Labs, Hasbro, Nebius, Target, Clorox, Charter Communications,
GameStop) were sourced only via non-wire-service aggregators with catalysts
that could not be independently date-confirmed and were omitted from the
published briefing pending confirmation.

**Two long-open central-bank threads closed: the Bank of Japan's next
meeting is now confirmed for 21-22 January 2027** (via boj.or.jp directly)
**and the ECB's for 3-4 February 2027** (via ecb.europa.eu directly,
sharpening the prior approx.-4-Feb estimate). **The December 2026 US jobs
report is now confirmed for Friday 8 January 2027**, via the BLS's own 2027
release calendar. The Riksbank's 16 Dec board vote split remains unpublished
(minutes due 22 Dec, a day after this window closed). Banxico's next
decision date and Deputy Governor Jonathan Heath's successor remain
unsourced — banxico.org.mx returned HTTP 404 on direct attempts, and an
unconfirmed secondary source (fxnx.com) suggests no January 2027 meeting.
The Trump-Xi G20 dinner follow-up remains empty for a FOURTH straight
edition of direct whitehouse.gov checking. On Nvidia governance, Senate
Banking Chair Scott's committee sent letters on 17 Dec to board chair Harvey
Jones and directors Suzanne Johnson, John Dabiri and Stephen Neal requesting
voluntary testimony by 29 Jan 2027, and will separately seek testimony from
GC Tim Teter and Commerce Under Secretary Jeffrey Kessler — no hearing date
is yet confirmed for any of them. The Chicago Fed National Activity Index
for November 2026 was due 21 Dec but its published value could not be
retrieved (chicagofed.org returned stale cached content).

**Commodities and FX: the vendor-retroactive-revision trap did NOT recur,
breaking a run of 6 of the prior 7 tracked editions affected.** WTI $81.67
(+1.2%) reconciled cleanly on a same-contract (G7) basis against Friday's
own anchor; a research pass also discovered Friday's $80.69 anchor had
itself already been the G7 (February) contract, resolving a standing
front-month ambiguity. Brent produced a NEW, unresolved contract-labeling
conflict instead: three independently checked Monday-dated wires all
labeled their quote "February" at approx. $90.6, inconsistent with Friday's
tracked H7 (March) anchor of $87.80 — carried to edition 90 as an open
thread. Henry Hub's root cause was identified: EIA's spot-price series
updates weekly, not daily, structurally explaining the inability to source
a same-day settle. Gold (approx. $3,619/oz, -0.95%) and silver (approx.
$42.10/oz, -1.68%) were sourced via a new vendor (MetalCharts.org) with a
minor (approx. 0.1-0.2%) baseline gap against the prior anchor. LME copper
($11,961.00/t cash, +0.80%) and Treasury par yields (2yr 4.86% +5bp, 10yr
5.02% +4bp, 30yr 5.41% +4bp) both extended clean streaks to a NINTH straight
edition. The DXY-specific internal-inconsistency trap was untestable this
edition — neither Investing.com nor babypips.com indexed a Monday-dated
figure. Oil firmed on renewed Strait of Hormuz tanker-attack reports.

**The CFTC's NQ/RTY reconciliation failure from edition 88 is now EXPLAINED:
both the Nasdaq-100 and Russell complexes carry multiple distinct contract
codes (standard, micro, value, dividend variants) under one headline label —
using the standard consolidated codes produced a clean, repeatable figure on
two independent pulls.** No fresh CFTC report posted since edition 88 (next
due Wed 23 Dec). **The CBOE delayed-quotes feed's percent-change bug did NOT
recur** — all six VIX-complex series matched hand-calculation exactly (VIX
17.00, -2.24%; VIX9D 14.83, +3.78%; VIX3M 19.89, -1.97%; VIX6M 22.18,
-0.63%; VVIX 87.38, -0.23%; SKEW 150.70, +2.25%), with clean monotonic
contango holding through the first session after the record quad-witching
unwound. Monday's market-wide put-call ratio and session-matched
implied-vol/skew readings for Oracle, Anthropic and the AI/chip complex
could not be sourced. Friday's SOFR print (4.18%) showed no stress signal.

**Converged in TWO renders** — the first draft spilled sections 1-6 onto
page 4 (not the Method-note-alone phantom-stranding shape seen at 85-87);
deleting the single `pagebreak` div and re-rendering resolved it cleanly,
with the annex converging below the spillover and ample white space
remaining on page 4. The combined-sup-tag trap recurred once (a two-citation
sentence written as a single tag), caught and fixed before the final render,
breaking the prior five-straight clean streak. 24/24 sources clean on the
final `check_refs.py` invocation; zero stray tildes (a third straight clean
edition); zero `</td><sup` instances. The sector-ETF panel used the default
taller 1.75in figsize and rendered cleanly at pad_frac 0.30; the movers
chart (10 categories, largest-to-second-largest ratio approx. 4.3x, the
closest this report has come to the 5x capping threshold without crossing
it) rendered cleanly at pad_frac 0.18 on the first attempt.
