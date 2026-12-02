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
  applied correctly for **fifty-three straight editions (33 through 75)** —
  treat as settled; edition 72 was dated Thursday 26 November 2026 (the
  Thanksgiving holiday itself) while covering Wednesday 25 November's normal
  session, and edition 73 was dated Monday 30 November 2026 while covering
  Friday 27 November's half-day session. Edition 74 read "Tuesday 1 December
  2026," covering Monday 30 November's session — correct both on the
  date-vs-session rule and on the weekday-name pairing. **Edition 75 read
  "Wednesday 2 December 2026," covering Tuesday 1 December's session** —
  confirmed correct on both counts (`date -d "2026-12-02" +%A` = Wednesday).
- **The window line must start at the given research-window start, not
  earlier.** Edition 23 was given a window starting 2026-09-16 20:00 ET and
  printed "Tue 15 Sept close/AH," which claimed a session the previous edition
  already covered. Edition 29 phrased this as "Window: Thu 24 Sept 20:00 ET –
  Sun 27 Sept 20:22 ET (Fri 25 Sept close/AH + weekend)" — stating the given
  window bounds first and the actual session covered in parenthetical, which
  reads cleanly and avoids both traps. Editions 30 through 75 all reused the
  same pattern — now confirmed clean across **forty-seven consecutive
  editions**. **Edition 75 phrased it "Window: Mon 30 Nov 2026 20:00 ET – Tue
  1 Dec 2026 20:21 ET (Tue 1 Dec close/AH, the window's one NYSE session)"** —
  continuing the pattern cleanly on a simple single-session window. No
  further confirmation needed; treat this as settled.
- **NEW trap caught at edition 64: the date line's weekday NAME can be wrong
  even when the date itself and the date-vs-session rule above are both
  followed correctly.** Edition 63's own PDF (re-read directly at edition 64
  by extracting its first page) printed the date line "Thursday 13 November
  2026." 13 November 2026 is actually a **Friday**, confirmed directly via
  the system calendar (`date -d "2026-11-13" +%A`). The edition's choice of
  *date* was correct (13 Nov, its own edition date, not 12 Nov, the session
  it covered) and the window line was correct too — only the day-of-week word
  attached to that date was wrong. Edition 64 disclosed this via a correction
  box on page 1 and the full record in Annex A — the first correction box used
  since edition 53. **Add a direct weekday-vs-date sanity check to the
  production checklist on every edition going forward, not just when
  something looks off:** before typing the date line, run `date -d
  "<edition-date>" +%A` and compare the result to the weekday word you are
  about to write. This is cheap and would have caught edition 63's error
  immediately. Editions 66 through 75 all ran this check and found it clean
  every time — **edition 75 confirmed `date -d "2026-12-02" +%A` = Wednesday,
  matching its own date line.** Continue running this check every edition.
- **NEW trap caught at edition 68: this report's own drafting process can
  swap two similarly-sized single-stock movers' tickers, not just mis-cite a
  secondary outlet.** Edition 67 reported Wednesday 18 November's chip-rally
  movers as "Broadcom +5.31% to $530.14 and AMD +3.64% to $354.05." A direct
  ticker-by-ticker re-fetch of stockanalysis.com's own price-history pages at
  edition 68, done before reusing the prior edition's numbers as the Wed-vs-Thu
  base, found the two names were **swapped**: AMD actually closed +5.31% to
  $530.14, and Broadcom (AVGO) closed +3.64% to $354.05. The cause is not
  established (most likely a copy-paste mix-up while drafting, not a vendor
  error — both figures were individually correct, just attached to the wrong
  ticker). Disclosed via edition 68's correction box and Annex A. **Lesson for
  every future edition: when two names in the same cluster move by similar
  magnitudes, fetch each ticker's own price-history page individually rather
  than trusting a bundled one-line summary carried over from drafting notes —
  and spot-check at least one surprising same-session pairing by ticker
  before publishing.** Editions 70 through 74 all applied this from the start
  on dense multi-name AI-capex clusters, with no swap or mismatch found.
  **Edition 75 continued the discipline**: all nine AI-capex names (NVDA, MU,
  AMD, INTC, SMCI, AMAT, BE, GLW, AVGO) were individually re-fetched from
  their own stockanalysis.com price-history pages, as were Dell, Rubrik,
  SanDisk, Anthropic, Salesforce, ServiceNow, Adobe, Workday, Atlassian,
  Intuit and HP Inc — no swap or mismatch found.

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
the weekend. **Thanksgiving (Thursday 26 November 2026) and the following
half-day session (Friday 27 November) remain SETTLED** — directly confirmed
at edition 65 via nyse.com's own 2026/2027/2028 holiday-calendar announcement
and sifma.org's 2026 holiday-schedule recommendation, and directly observed
(not just calendar-confirmed) as of edition 73: equities closed 1:00pm ET
Friday as expected, and the session traded normally otherwise. No further
re-confirmation needed unless a contradiction surfaces. **Veterans Day
(Wednesday 11 November 2026) remains resolved/closed history** — directly
observed at edition 62. **No new US holiday fell inside edition 74's or
edition 75's windows** (Monday 30 November and Tuesday 1 December were both
ordinary full trading days); the next US market holiday is Christmas (Friday
25 December 2026, NYSE closed) — not yet worth a dedicated check until closer
to the date.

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
reported still surfaces within weeks rather than never. **The November 2026
monthly audit was completed at edition 54** (the first edition of November) —
all ten central-bank rows in Section 3 were reconfirmed directly against
their own primary sources, with no contradictions, except Riksbank's rate
value (resolved genuinely at edition 57 via a real hike) and Banxico (resolved
genuinely at edition 58 via a real cut) — both are now settled on the rate
itself, though Banxico remains secondary-sourced on confirmation tier (see
below). **The December 2026 monthly audit was completed at edition 75** (the
first edition covering a session on or after 1 December 2026) — all ten
central-bank rows were reconfirmed directly against their own primary
sources, with no contradictions found; two sourcing refinements only (the
Bank of Japan's latest decision was clarified as a HOLD rather than a hike,
and Norges Bank's own committee-decision date was clarified as 23 September
rather than the 24 September press-release date previously cited — neither
changes a rate or a next-decision date). The Fed Chair was also re-confirmed
directly via federalreserve.gov as part of the same sweep. **The January
2027 monthly audit falls on whichever edition covers the first NYSE session
on or after 1 January 2027.**

A date does not promote itself. A future meeting date is live until it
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
  recorded ("all participants viewed a higher target range... as
  appropriate"). The one internal-division signal: "most participants" (not
  all) assessed that another increase would likely be appropriate by year-end,
  with the Committee stressing data-dependency meeting to meeting.
- **SETTLED — the October 27-28, 2026 FOMC meeting is fully resolved, closed
  thread, do not re-verify again:** the Committee **held** the federal funds
  target range at 3.75%-4.00% on Wednesday 28 October 2026 (not an SEP
  meeting, no fresh dot plot), confirmed directly against
  federalreserve.gov's own press release text at edition 52, re-confirmed
  again directly at edition 54's monthly audit and again at edition 75's
  December audit, no change either time. Vote 10-2 — a hawkish dissent, the
  first dissent of either kind logged in this report's history: Governor Lisa
  Cook and Cleveland Fed President Beth Hammack both preferred raising the
  target range 25bp. Statement language: activity "expanding at a strong
  pace," inflation "remains elevated," further moves data-dependent. A
  companion implementation note set IORB at 3.90% (eff. 29 Oct), ON RRP at
  3.75%, primary credit rate 4.0%, standing repo rate 4.0%. Kevin Warsh's
  actual press-conference remarks remain unverified and not worth a dedicated
  search this far out. Blackout (Oct 17-29, 2026) held clean through the
  decision, as expected. **Next meeting: 8-9 December 2026, an SEP meeting.**
- **SETTLED (historical) — FOMC minutes from the 27-28 October meeting,
  closed as of edition 67, do not re-derive.** Released on schedule
  Wednesday 18 November 2026, 2:00pm ET, confirmed directly against
  federalreserve.gov. Beyond the already-known 10-2 vote (Cook/Hammack
  hawkish dissent, both named), the minutes describe most participants
  supporting the hold while "some" favored a 25bp hike as insufficiently
  restrictive; a few hike-leaning participants said they could have accepted
  a hold if markets understood further tightening was likely, and a few
  hold-backers called it a "close call." The "vast majority" saw inflation
  upside risks, and **many participants explicitly flagged the AI capital-
  spending buildout as a material inflation risk**. "Almost all" judged
  further hikes broadly consistent with the September dot plot would likely
  be appropriate under their baselines; the Desk's own dealer survey showed a
  median expectation of one more hike in December.
- **Rate-path odds: approx. 94% for a December 25bp hike as of edition 75,
  essentially flat versus edition 74's approx. 95%.** DeFi Rate's own blended
  page (Tuesday 1 Dec, 8:12pm ET) read approx. 94% hike (average of Kalshi
  93.5% and Polymarket 94.3%) / approx. 1-2% hold / approx. 2% cut. **Treat
  DeFi Rate's blended page as the primary read** — it has been more reliable
  than Kalshi's own site for several editions running. **Kalshi's direct
  fetch returned HTTP 429 for a second straight edition** (74-75) — use it
  only as a directional cross-check, never the primary number. **CME
  FedWatch was not attempted at edition 75** (consistent with the
  standing-failure budget of at most one quick attempt per edition; it had
  failed for 35 consecutive editions, 41-74, through edition 74's last
  attempt, and was not independently re-tried at 75) — budget at most one
  quick attempt per edition going forward too.
- **US-China tariff threads: the Section 301 178-product exclusion extension
  remains resolved with a precise deadline; the second, narrower USTR
  port-fee action remains resolved; the broader reciprocal-tariff truce
  remains unconfirmed by any US primary source for a SIXTEENTH straight
  edition.** Four distinct threads, do not conflate: (1) the Section 301
  178-product exclusion extension (Federal Register Doc. 2026-22925,
  resolved at edition 61, cited to 91 FR 72610 at edition 64) — stands,
  settled; (2) edition 63's second, narrower Federal Register filing (Doc.
  2026-22867, the maritime/port-fee Section 301 action, suspended through
  9-10 Jan 2027) — stands, settled; (3) a related but DISTINCT Bureau of
  Industry and Security export-control suspension through 10 Jan 2027,
  identified at edition 66 — settled, not conflated with (2); (4) **the
  broader 10%-rate "reciprocal tariff" IEEPA truce with China** (reportedly
  extended by Treasury Secretary Bessent on 23 September to 10 January
  2027) — still unconfirmed by any US primary document after sixteen
  straight editions of trying (60-75). **Edition 75 found Bessent's own 23
  Sept remarks now extremely strongly corroborated across independent wires
  (Bloomberg Government, Trading Economics, Korea Times, SCMP, The
  Standard)** — stronger secondary sourcing than any prior edition — but
  still zero primary USG legal document confirming the extension. The gap's
  cause remains undetermined (edition 74's "informal arrangement" theory
  found no support either). China's own extension (9 Nov 2026) remains
  primary-confirmed on its side only.
- **Fed Chair: Kevin Warsh — SETTLED, stop re-verifying it every run.** No
  contradiction surfaced through edition 75; directly re-confirmed via
  federalreserve.gov's own bios page at edition 54's November monthly audit
  and again at edition 75's December monthly audit, both clean. His
  Chairman term ends 21 May 2030 (took office 22 May 2026, a four-year term);
  his separate term as a Board of Governors member runs to 31 January 2040.
  The Chairmanship re-opens as a live fact only on a successor nominated/
  confirmed, a resignation or removal, or that 21 May 2030 term-end date
  actually arriving, or the next monthly audit (January 2027).
- **The 3 November 2026 US midterm elections — certification is STRUCTURALLY
  EXPLAINED as of edition 62, which changes what "watch again" even means
  going forward.** Democrats won control of both the House and Senate —
  called by AP/CNBC/NBC/PBS by Wednesday 4 November morning — ending unified
  Republican control of Washington. Democrats flipped at least seven Senate
  seats; a handful of races were still uncalled as of edition 57's cutoff and
  this was not independently re-checked since — do not cite a final seat count
  without re-checking. Edition 62's dedicated search found there is no single
  national certification step for midterm elections at all — certification is
  inherently state-by-state, with deadlines running into December. Not
  independently re-attempted since edition 66 (not touched at 74 or 75
  either — low priority); continue watching specific state deadlines as they
  land rather than searching for a single national resolution event that
  does not exist.
- **NEW thread opened at edition 75 — President Trump said he is "seriously"
  weighing a US government equity stake in Nvidia, echoing the government's
  own approx. 9.9% stake in Intel; the headline drove a broad AI-capex rally
  and is the dominant open thread heading into edition 76.** Independently
  corroborated across Forbes, Benzinga, Townhall and Motley Fool, all citing
  the same on-the-record remarks; NVDA rose as much as 4% premarket per
  Forbes before closing a more modest +2.70%. Treasury Secretary Bessent was
  separately reported pushing back against the idea — the two reports were
  not reconciled further this edition. No government document, executive
  order, or official White House statement was found confirming any concrete
  step toward such a stake (e.g. an equity-warrant mechanism as with Intel).
  **Genuinely live and unresolved: watch for formal confirmation, denial, or
  a specific mechanism at future editions, and whether the AI-capex complex's
  now-three-session rally extends or reverses once the headline is tested
  further.**
- **The NVIDIA/Huang governance thread: the board reinstated Huang as
  President/CEO/Board director Monday 23 November 2026, effective
  immediately; a testimony-schedule question and the WSJ's SEC-probe claim
  are the only inherited live pieces now, alongside the new Trump-stake
  thread above.** Background (settled history, do not re-derive): Huang
  resigned effective 11 Nov 2026 (8-K, accession 0001045810-26-000082); CFO
  Colette Kress became interim CEO, director Harvey C. Jones became
  first-ever independent Board Chair; Q3 FY2027 results (17 Nov, 8-K
  accession 0001045810-26-000088) crushed consensus (revenue $115.8bn +103%
  y/y, non-GAAP EPS $2.68, Q4 guidance $130.0bn &plusmn;3%); the board's
  unanimous 23 November reinstatement vote (8-K accession
  0001045810-26-000090) cited being "satisfied with respect to Mr. Huang's
  candor and ability to lead." A new independent-directors committee
  continues investigating the original foreign-intelligence-targeting
  reports "to conclusion"; a separate National Security and Export Control
  Committee has been formed; Nvidia is searching for a first-ever Chief
  Compliance Officer. Two government-scrutiny threads remain open: (1)
  **confirmed, government-sourced** — a joint Commerce (BIS)/DOJ statement
  confirmed a criminal investigation into Nvidia customer Megaspeed, with no
  allegations against Nvidia itself (settled, do not re-derive); (2)
  **unconfirmed, single-sourced** — the Wall Street Journal's claim of an SEC
  civil inquiry into Nvidia's own disclosures, still not independently
  corroborated by Reuters, AP, Bloomberg, CNBC or the NYT as of edition 75 (a
  FIFTH straight edition with no change). **Congressional testimony picture
  as of edition 75**: whether Jensen Huang's Monday 1 December closed-door
  House Foreign Affairs/Intelligence/China Select Committee testimony
  actually occurred, or what it covered, could not be confirmed — genuinely
  open. GC Tim Teter's own testimony is scheduled for Wednesday 2 December
  and has very likely not yet occurred as of this edition's cutoff. A Senate
  Banking Committee hearing, "Protecting America's AI Advantage: Oversight of
  U.S. Export Controls," is now **confirmed directly via banking.senate.gov**
  for Thursday 3 December, 10am ET, Dirksen 106 — but the committee has not
  published a witness list, so Huang's and Under Secretary Kessler's
  participation remain unconfirmed. Commerce Secretary Lutnick's own
  testimony is separately reported for 10 December, sourced only to CBS News
  citing a US official and Chairman Scott's letter — no official committee
  notice yet. **Still genuinely open for edition 76**: the outcome/content of
  Monday's Huang testimony (if it happened); whether Teter's Wednesday
  testimony occurs and what it covers; an official Senate Banking witness
  list naming Huang and/or Kessler; WSJ SEC-probe corroboration (still none
  found after five editions); severance/compensation disclosure for the
  resignation-to-reinstatement period; and the Rosen Law Firm shareholder
  class action's status (not checked recently).
- **Closed thread (edition 72) — ADI's Tue 24 Nov -17.37% plunge now has a
  driver: a beat overshadowed by flat Q1 FY27 guidance, a margin shortfall
  and a much higher FY27 capex plan ($1.6-1.9bn vs. $0.7bn), read as a
  signal the industrial chip cycle may be peaking.** TD Cowen/Truist/
  Bernstein cut PTs (to $375/$323/$410) while keeping ratings. ADI rebounded
  +6.44% Wed 25 Nov, then +3.87% Fri 27 Nov to $346.00; not re-checked at
  either edition 74 or 75 (an older closed thread, not every edition needs a
  fresh look once a mechanism is resolved and no new research surfaced it
  unprompted).
- **Closed thread (edition 72), UPDATED again at edition 75 — a dense
  pre-Thanksgiving earnings cluster (HP, Dell, Workday, Deere), all confirmed
  via primary 8-Ks; HP's and Dell's reaction mechanisms remain genuinely
  open and have now diverged for a second straight session.** HP (Q4 FY26):
  revenue $16.0bn +9.3% y/y, non-GAAP EPS $0.83 beat; FY27 EPS guide
  $3.15-3.45. Fell -3.32% the report day, then rallied three straight
  sessions (+11.49%, +3.21%, and a third unlogged intervening session) with
  no mechanism ever found, reversed outright at edition 74 (-4.63% Monday 30
  Nov, again unexplained), and was **roughly flat at edition 75 (-0.39%
  Tuesday 1 Dec)** — still no dated mechanism found for any of the three most
  recent moves. Dell (Q3 FY27): record revenue $54.9bn, AI backlog $132.3bn,
  FY27 guide raised to $202.0bn (+78% y/y). Fell -11.83% the report day, then
  rallied into edition 74 (a fifth straight session, +3.61% Monday 30 Nov),
  and **extended the streak to a SIXTH straight session at edition 75
  (+7.49% Tuesday 1 Dec), accelerating rather than fading** — still with no
  verified company-specific catalyst; secondary commentary ties the move to
  broad AI-server/data-center sector enthusiasm (Vertiv, Arista and Quanta
  Services also gained in the same basket) rather than Dell-specific news.
  Workday (Q3 FY27): revenue $2.705bn +11.2%, EPS $2.82 — a clean beat, clean
  muted positive reaction, not repeating last year's post-earnings slide, but
  fell a further -2.48% at edition 75 (a second straight decline, -2.38% the
  session before), again with no dated mechanism found. Deere (Q4 FY26):
  revenue $12.115bn -2%, EPS $3.89; rallied +4.44% same session. Do not
  re-derive any of the four companies' core figures; keep HP's, Dell's and
  now Workday's rally/reversal mechanisms as Annex B items each edition until
  resolved.
- **New closed thread (edition 75) — Rubrik (RBRK) Q3 FY2027 results, a clean
  beat that nonetheless produced a severe two-session selloff on soft
  forward guidance.** Revenue $461.5m (+32% y/y), beating a consensus of
  approx. $430.4m; non-GAAP EPS $0.27 (vs. $0.10 a year earlier), also a
  beat; subscription ARR $1.78bn (+32% y/y), Cloud ARR $1.59bn (+36%);
  full-year FY2027 guidance was raised (revenue $1.732bn-$1.734bn, non-GAAP
  EPS $0.70-$0.72). The stock nonetheless fell -15.21% after-hours Monday 30
  Nov and a further -13.60% in Tuesday 1 Dec's regular session — a cumulative
  approx. -27% across the two sessions — on Q4 revenue guidance of
  $456m-$458m, below Q3's own $461.5m level, attributed by secondary sources
  to an APAC hardware-business exit and declining material-rights revenue.
  Figures are corroborated across six independent secondary financial-news
  aggregators reproducing the company's own press release (Business Wire via
  stocktitan.net/gurufocus.com and others); a direct SEC EDGAR company-search
  lookup did NOT locate the filing at edition 75 — worth retrying with the
  exact CIK (rather than a name search) at a future edition if the company
  reports again or if time allows a dedicated retry.
- **Closed thread (edition 72) — Q3 2026 GDP second estimate (+4.3%
  annualized), corporate profits (+$206.0bn), October durable goods orders
  (+0.2% m/m) and the Fed's Beige Book (8 of 12 districts slight-to-moderate
  growth, AI-capex cited as an inflation risk), all released together Wed 25
  Nov 2026 and resolved directly via bea.gov/census.gov/federalreserve.gov.**
  Next GDP release (third estimate): 23 Dec 2026. Do not re-derive.
- **Closed thread (edition 72) — November 2026 Richmond Fed Manufacturing
  Index rose to 3 from -2, corroborated via Trading Economics.**
- **New closed thread (edition 75) — November 2026 ISM Manufacturing PMI, the
  first edition to obtain a sourced consensus for this release.** Released
  Tuesday 1 December: actual 55.4 against a Trading-Economics-sourced
  consensus of 55.0 (October: 55.5) — a slight deceleration from October but
  a genuine beat. Editions 55 through 74 could not source a consensus figure
  for this release at all.
- **Closed thread at edition 61 — October 2026 US CPI, a genuinely unusual
  wrinkle worth remembering for future months.** Released 8:30am ET Tuesday
  10 November 2026 (BLS release USDL-26-1685): headline CPI-U +0.4% m/m
  seasonally adjusted (+0.2% unadjusted), core +0.3% m/m seasonally adjusted.
  **BLS published NO year-over-year figures for either series** — a gap tied
  to the 2025 appropriations lapse, not yet recurred in any later release
  checked. (October's PPI, resolved at edition 64, did NOT have this
  problem.)
- **Closed thread at edition 64 — October 2026 US PPI, a genuinely mixed
  print.** Released Friday 13 November 2026: headline final demand +0.3% m/m
  (seasonally adjusted) / +6.5% y/y (NSA); core +0.5% m/m / +4.9% y/y. Next
  PPI release: 15 December 2026.
- **September 2026 and October 2026 jobs reports — both closed threads, do not
  re-derive, but watch for revisions in later BLS releases:** September:
  nonfarm payrolls +29,000 vs. approx. 84,000-90,000 consensus; unemployment
  4.2%. October: nonfarm payrolls **+165,000** vs. a FactSet median consensus
  of **+65,000**; unemployment held at **4.1%**; average hourly earnings
  +0.4% m/m / +3.1% y/y; August revised up 53,000, September revised up
  31,000.
- **University of Michigan FINAL November 2026 consumer sentiment — closed
  thread as of edition 69.** Headline Index of Consumer Sentiment **51.5**
  (vs. preliminary 51.0 and October's final 48.0); year-ahead inflation
  expectations eased to 3.7% (from 4.7%), long-run 3.3% (from 3.5%).
- **November 2026 Conference Board Consumer Confidence — closed thread as of
  edition 71.** Headline **103.3**, up 11.4 points from October's 91.9.
- **General principle for everything still live: do not assume a routine
  macro-calendar fact (meeting dates, symposium schedules, other central
  banks' policy rates, government funding status) from memory or from the
  prompt's own framing — verify it fresh from a primary source
  (federalreserve.gov, bankofengland.co.uk, boj.or.jp, kansascityfed.org,
  norges-bank.no, riksbank.se, banxico.org.mx, snb.ch, rba.gov.au,
  ecb.europa.eu, bankofcanada.ca, whitehouse.gov, etc.) every edition, exactly
  like any other data point, until an entry below is marked SETTLED.** These
  are the rates and dates that feed Section 3's policy-rate table. Per-bank
  status as of edition 75's December monthly audit (all ten directly
  re-confirmed, no contradictions):
  - **Federal Reserve:** target range 3.75%-4.00%, confirmed directly via
    federalreserve.gov. Next meeting **8-9 December 2026** (SEP meeting).
  - **Bank of Japan:** current rate approx. **1.25%**. **Refined at edition
    75: the most recent decision was a HOLD, not a hike** (29-30 Oct 2026,
    8-1 vote, board member Takata dissenting in favor of a 25bp hike),
    confirmed via boj.or.jp's own decision/schedule pages. Next meeting
    **17-18 December 2026**.
  - **Bank of England:** rate **4.00%**, hiked 25bp on Thursday 5 November
    2026 (8-1 vote, Mann dissenting for +50bp) — SETTLED pending the next
    decision, **17 December 2026**.
  - **European Central Bank:** rate complex (deposit facility 2.50%, main
    refi 2.65%, marginal lending 2.90%) **SETTLED**; next Governing Council
    meeting **16-17 December 2026**.
  - **Bank of Canada:** SETTLED. Current rate 2.50%, hiked 25bp 28 October
    2026. Next decision **9 December 2026** (same date as the Fed's).
  - **Reserve Bank of Australia:** current rate **4.85%**, hiked 25bp on
    Tuesday 3 November 2026 (6-3 split vote, its fifth hike of 2026) —
    SETTLED pending the RBA's own next decision, **7-8 December 2026**.
  - **Swiss National Bank:** current rate 0.00%, SETTLED. Next assessment
    **10 December 2026**.
  - **Norges Bank:** current rate **4.50%**. **Refined at edition 75: the
    Committee's own decision is dated 23 September 2026, one day ahead of
    the 24 September press release previously cited** — a sourcing nuance,
    not a change to the rate. Next full decision remains **17 December
    2026**.
  - **Riksbank:** current rate **2.00%**, hiked 25bp on Wednesday 4 November
    2026. The 5-0 unanimous vote split was confirmed via the bank's own
    primary minutes at an earlier edition; **edition 75's re-audit attempt
    could not re-extract text from the minutes PDF, so the vote split was
    not independently re-confirmed this round — no contradiction found,
    carried forward unchanged.** Next decision **approx. 16 December 2026**.
  - **Banxico — the rate and vote remain primary-source confirmed; the
    next-decision date remains unresolved for a SEVENTEENTH straight
    edition, though a new secondary lead refines the picture.** Banxico cut
    its overnight interbank rate 25bp, from 6.50% to 6.25%, decision dated 5
    November, effective 6 November 2026, a 3-2 vote — primary-confirmed via
    Banxico's own 5 November press-release PDF. **Edition 75's new lead**: an
    aggregator (MNI Markets calendar) now places the next decision at approx.
    **17 December 2026**, with **11 February 2027** the meeting after that —
    a more internally coherent reading than the previously-isolated,
    explicitly-caveated 11 Feb figure (which had been reported alone, with no
    context for what came before it). Still not corroborated by Banxico's
    own site. Worth testing 17 Dec 2026 directly against banxico.org.mx once
    its own calendar actually updates.
  - **Government funding/shutdown status:** H.R. 6500 funds federal agencies
    through 11 December 2026, no shutdown in effect. As of edition 75, no
    confirmed new House/Senate floor action was found on the twelve FY2027
    appropriations bills since Monday 30 Nov (the House had passed three of
    twelve on its floor, the Senate Appropriations Committee had released
    committee-stage text for five) — treated as an information gap, not
    confirmed inaction. The deadline is now **10 days away** as of this
    edition. Continue the standard re-check-every-edition discipline
    regardless.
- **China September 2026 CPI/PPI and October 2026 PMI — both RESOLVED, closed
  threads:** CPI +0.9% y/y (+0.2% m/m), PPI +5.0% y/y; October manufacturing
  PMI 49.3 (down from 50.1), non-manufacturing PMI 49.7 (down from 50.2).
- **China Q3 2026 GDP — RESOLVED at edition 45, closed thread:** Q3 alone
  +4.5% y/y, +1.2% q/q; first-three-quarters cumulative +4.6% y/y.
- **New Mexico v. Meta — the $25bn civil-penalty ruling remains substantially
  clarified but Meta's formal notice of appeal remains unconfirmed; low
  priority, re-checked only occasionally (most recently edition 70, not
  touched at 74 or 75).** Meta owes **$25bn** in civil penalties. Distinct
  from three other, separate Meta legal/regulatory matters (see prior specs
  for the full breakdown if needed) — do not conflate. Out of scope for most
  editions.
- **Calendar-awareness item: "equities-open, bonds-closed" US holidays need an
  explicit check every time they land in the window, not an assumption from
  memory.** Columbus Day, Veterans Day, Thanksgiving and its Friday half-day
  are all now resolved/closed history. **No new US holiday fell inside either
  edition 74's or edition 75's windows.** The DST transition (ended Sunday 1
  November 2026) remains itself resolved/settled.
- **The vendor-retroactive-revision trap continued at edition 75, in a new
  shape for most instruments: WTI's cross-vendor gap reopened via outright
  vendor unavailability (not a disagreement), Henry Hub stayed clean, Brent's
  own internal Investing.com inconsistency deepened, and gold's edition-74
  arithmetic bug did NOT recur.** Investing.com's WTI historical-data page
  404'd throughout edition 75's entire session (not merely a mismatched
  figure, as in prior disagreements) — WTI was reported on a Yahoo-only basis
  (+4.87% to $86.41), a genuine, not partial, data gap for that vendor.
  Henry Hub (NGF7, January, confirmed still front-month) again showed clean,
  closely-matching agreement across vendors (within approx. 0.3%), a large
  approx. +4% move either way. Brent's own Investing.com page displayed TWO
  internally-inconsistent figures (a historical-table close of $92.18 and a
  live-quote close of $94.96, approx. 2.7% apart) even as the historical
  close converged with Yahoo's to within 0.1% — a new flavor of the
  persistent Friday-base-level mismatch logged across several editions, this
  time manifesting as an intra-vendor rather than purely cross-vendor
  conflict; no Brent % change was asserted in the briefing given this. Gold's
  edition-74 internal-arithmetic bug (Investing.com's own displayed % not
  matching its own price-level math) did **NOT recur** at edition 75 —
  Investing's own math checked out cleanly this time, and price levels
  agreed closely across vendors as usual. Silver's direction conflict (which
  had reopened at edition 74) resolved again (both vendors down), though the
  magnitude gap between them persists. Continue expecting any of these
  instruments to disagree, revise, or surface a new flavor of vendor-side
  inconsistency at any edition; disclose as a vendor data-quality issue, not
  a reader-facing correction.
- **FX cross-vendor status at edition 75: direction agreement held across all
  four tracked pairs/indices, but magnitude gaps shifted shape again, and
  USD/JPY broke its three-edition clean streak.** DXY stayed clean for a
  second straight session (approx. +0.33-0.35% both vendors). EUR/USD: both
  vendors down, but the magnitude gap WIDENED versus Monday (Yahoo -0.46% vs.
  Investing -0.22%, roughly double). GBP/USD: both vendors down, but the
  magnitude-gap DIRECTION FLIPPED versus Monday (Yahoo's move is now the
  larger one, the reverse of Monday's pattern where Investing's was larger).
  **USD/JPY broke its three-edition clean cross-vendor streak**, opening a
  new approx. 0.76% gap (Investing.com 160.82 vs. Yahoo 159.61) — the first
  meaningful USD/JPY divergence logged in several editions. The lesson from
  edition 73 continues to hold: a vendor reconciliation reported "resolved"
  is a snapshot, not a permanent state — track all four pairs/indices fresh
  every edition regardless of the prior reading.
- **The CBOE delayed-quotes feed's failure pattern gained a FIFTH distinct
  behavior at edition 75: a clean pass via a NEW access pattern (a browser
  User-Agent plus Referer header against cdn-api.cboe.com directly), after
  edition 74's plain-redirect-follow approach was itself Cloudflare-
  challenge-blocked this time.** Updated failure history: clean 55-58,
  recurred 59, clean 60-63, recurred 64, clean 65-68, recurred 69, clean 70,
  total Cloudflare block 71, clean 72, CloudFront block 73, clean-via-new-
  redirect 74, clean-via-User-Agent/Referer-headers 75. The feed's behavior
  keeps changing shape edition to edition; continue checking
  `last_trade_time` on each series individually regardless of which access
  pattern succeeds.
- **The Yahoo Finance duplicate-volume data-quality issue (first logged
  edition 65, recurred edition 67) was not specifically retested at either
  edition 74 or 75** — out of scope again, bypassed in practice by always
  computing % change from price levels by hand regardless.
- **westmetall.com (LME copper) rebounded sharply at edition 75, recovering
  roughly all of Monday's giveback plus a bit more, with no confirmed driver
  found again.** Cash $12,292.00/t (+0.94% from Monday's $12,177.00/t);
  3-month $12,310.00/t (+1.13% from Monday's $12,173.00/t). This no-driver-
  found pattern is now recurring (edition 73's unexplained rebound, edition
  74's unexplained giveback, edition 75's unexplained rebound again) — the
  prior editions' structural context (Chinese smelter cuts, a record
  Yangshan import premium) was not freshly re-confirmed this edition either,
  so treat it as stale background rather than an active driver if cited
  again. lme.com itself remains unreachable (HTTP 403, retried directly at
  edition 75, confirmed still blocked); copper remains single-vendor-sourced.
- **Treasury par yields hit a NEW, more severe failure mode at edition 75:
  the daily fetch that succeeded at edition 74 failed completely this time.**
  home.treasury.gov's official daily par-yield-curve TextView page returned
  only a "Loading selected Treasury rates" placeholder with zero rows on
  every direct-fetch attempt (the page is JavaScript-rendered and a plain
  HTTP fetch cannot execute its data call) — a worse outcome than edition
  74's successful fetch of a fresh Monday print from the exact same page.
  Direct CSV/XML endpoint guesses (`daily-treasury-rates.csv`, legacy
  `TextView.aspx`, etc.) all 404'd. FRED's DGS2/DGS10/DGS30 series had not
  yet posted a 1 December observation by the research cutoff (its usual
  one-day publication lag) — FRED's own Monday print (2-yr 4.74%, 10-yr
  4.93%, 30-yr 5.31%) did independently corroborate edition 74's own figures
  exactly, so the historical reconciliation discipline itself remains intact;
  only the SAME-DAY fetch failed this time. **Tuesday 1 December's par
  yields could not be verified by any method at edition 75 — the first time
  this specific data point was fully unavailable rather than merely late.**
  Retry at edition 76 with a different approach (e.g. hunting for the page's
  underlying JSON/CSV data-export endpoint specifically, rather than the
  human-facing TextView URL) before assuming the page is now permanently
  unparseable.
- **A markup-correctness self-check (`grep -n '</td><sup'`) caught three
  instances of an invalid-table-structure trap at edition 54 (documented
  under Production notes below), before rendering.** Editions 55 through 75
  all ran the same proactive check and found **ZERO instances for a
  TWENTY-FIRST consecutive edition** — worth continuing on every edition
  with a table that has an empty trailing cell or a cell containing only a
  citation.
- **The CFTC Asset-Manager-vs-Leveraged-Funds grouped-bar chart was built and
  then cut purely for page-budget reasons at edition 74; edition 75's window
  did not reach a fresh CFTC report at all, so no third chart was built or
  considered this time.** The next report, covering 1 December futures data,
  is confirmed via CFTC's own release-schedule page (cftc.gov) for **Friday
  4 December 2026** — the standard weekly cadence resuming as expected after
  the Thanksgiving-delayed report — but that date falls outside edition 75's
  own research window. The figures used at edition 75 (Section 5 prose and
  the standing CFTC open-interest figures below) are identical to edition
  74's own 24 November report; nothing newer has posted. The next
  opportunity to build (and hopefully publish) the CFTC positioning chart is
  whichever edition's window includes the Friday 4 December release. A
  separate CFTC announcement (Chairman Michael Selig, 27 October 2026) of a
  planned shift to twice-weekly CoT publication by end of 2026 has still not
  taken effect per the schedule page itself as of edition 75 — keep
  rechecking as December progresses.
- **The "named secondary outlet's own claim can be flatly wrong" trap
  family** — the pattern to keep applying: treat any surprising secondary
  claim AND any surprisingly clean negative result as needing a genuine
  verification attempt before accepting or rejecting it. **Edition 75 added
  three more instances.** (1) A scraped Investing.com headline fragment
  ("Oil jumps nearly 5% to kick off December as Trump says Iran deal not
  needed") attributing WTI's +4.87% jump to fresh Iran-related remarks could
  not be matched to any independently-dated 1 December article — the
  closest confirmed reporting on that theme was from mid-November — so the
  driver was reported as unconfirmed rather than asserted. (2) NVDA's own
  stockanalysis.com page displayed two different percentage changes for the
  same Tuesday session (a +2.70% header figure vs. +2.86% on its own
  historical table) — an internal inconsistency on the vendor's own page,
  similar in flavor to edition 74's gold-arithmetic bug but now affecting a
  single stock rather than a commodity. (3) A Bloomberg-reported SpaceX
  Starbase city-hearing notice, which might have been expected to relate to
  Bloom Energy's unconfirmed fuel-cell-permit story, instead described an
  unrelated 750MW natural-gas-fired plant with no fuel-cell supplier named —
  neither confirming nor denying the original Bloom Energy linkage, which
  remains exactly as unconfirmed as before despite BE extending its rally a
  second straight approx. +18% session on no new news either way.
- **A megacap multi-name earnings cluster producing genuinely uncorrelated
  reactions is a standing, repeated pattern — track the actual outcome each
  time rather than assuming either pattern by default.** Edition 75's
  HP/Dell pairing diverged further still: HP settled into a roughly-flat
  session (-0.39%) after Monday's unexplained reversal, while Dell's own
  unexplained rally ACCELERATED to a sixth straight session (+7.49%, its
  largest single-session gain of the streak) — continuing to demonstrate
  that even within one already-tracked pair, the pattern from the most
  recent session does not reliably predict the next one, and that an
  unexplained multi-session streak can accelerate rather than fade.
- **New production lesson from edition 53: CSS multi-column (`.cols3`/
  `.cols2`) pagination under Chromium print-to-PDF can plateau stubbornly on
  marginal content trims; edition 60 found a clearer fix (trim Annex C's own
  citation text, documented under Production Notes below), reused
  successfully at editions 65, 70 and 73, but NOT sufficient at edition 74
  (which instead needed a third chart cut entirely) nor, in a new twist, at
  edition 75 either.** **Edition 75's own account**: (1) forced break kept
  → 5 pages, sections 1-6 spilled onto page 4; (2) break deleted → still 5
  pages, but this time the stranded block was **Annex B's own two-column
  list**, not Annex C's — trimming Annex C's own citation text first (the
  fix that worked at 65/70/73) did NOT move the break point AT ALL, since
  Annex C wasn't the block actually overflowing; (3) trimming Annex B from
  18 to 15 items (merging several related entries), tightening prose across
  sections 2-5, and cutting two redundant Annex A items converged it cleanly
  to 4 pages. **New nuance for future editions: identify WHICH block is
  actually overflowing (by checking how much blank space remains at the
  bottom of the spillover page, e.g. via a pixel-row content-detection
  script) before assuming Annex C's own citations are automatically the
  lever to pull — the stranded block can just as easily be Annex B, or in
  principle Annex A.** Edition 75 needed three renders total, a return to
  the typical one-to-three range after edition 74's six-render outlier. A
  `column-fill: auto` experiment was tried at edition 60 and made things
  WORSE, not better — it remains reverted; `column-fill`'s default
  (`balance`) remains the right choice.
- **The VIX feed's thin-series-stale bug status, updated through edition
  75: clean 55-58, recurred 59, clean 60-63, recurred 64, clean 65-68,
  recurred 69, clean 70, total Cloudflare block 71, clean 72, CloudFront
  block 73, clean-via-new-redirect 74, clean-via-User-Agent/Referer-headers
  75.** Continue the manual-calculation discipline unconditionally regardless
  of how many bug-free editions precede the current one; always hand-compute
  from the feed's own raw levels rather than trusting its percent field, and
  always check `last_trade_time` on each individual series.
- **A markup-correctness trap, logged at edition 47: a `<sup class="ref">`
  citation tag placed immediately after a table row's last `</td>` but still
  inside the `<tr>` (i.e. not nested inside any `<td>`) is invalid table
  structure.** `check_refs.py` will NOT catch this. **Always nest every
  `<sup class="ref">` tag inside a `<td>...</td>` pair, never as a sibling of
  one inside a `<tr>`** — grep for `</td><sup` as a quick self-check if a
  table was built with a lot of copy-paste.
- **Dollar price targets on non-headline analyst actions are frequently
  unobtainable even when the rating direction is clear.** Editions 58
  through 75 all found zero verifiable analyst actions specifically on
  NVDA/AMD/AVGO/MU (now an EIGHTEENTH straight edition for those four names
  collectively, despite edition 72 breaking the dry spell for ADI
  specifically). **Edition 75 again found nothing new on any of the four
  despite checking**, and also found reported Mizuho price-target changes on
  Broadcom and Dell could not be pinned to a dated Tuesday action.
- **Single-aggregator-only movers lists need individual verification, not
  bulk acceptance — and a research pass's clean negative result needs the
  same scrutiny.** This discipline has caught numerous fabrications and
  errors across editions 49-74 (full list in earlier specs, not repeated
  here to avoid drift). **Edition 75 continued the discipline**: all nine
  AI-capex names plus Dell, Rubrik, SanDisk, Anthropic, Salesforce,
  ServiceNow, Adobe, Workday, Atlassian, Intuit and HP Inc were each fetched
  individually from stockanalysis.com's own ticker pages; Rubrik's own Q3
  FY2027 financials were separately corroborated across six independent
  secondary aggregators before being reported as high-confidence-but-not-
  EDGAR-confirmed.
- **The edition-49 "forward-looking calendar aggregator" trap (names falsely
  listed as past or future reporters when the actual date differs) remains
  closed as a general pattern.** No new instance surfaced at edition 75
  either (Salesforce's Wednesday 2 December earnings date was cross-checked
  across two independent calendar aggregators, a clean use rather than a new
  instance of the trap).
- **The 2-year Treasury yield conflict from edition 36 remains resolved
  historically, but edition 75 hit an entirely new failure mode on the
  DAILY reconciliation discipline itself** — see the dedicated Treasury
  par-yields entry above for the full account (home.treasury.gov returned no
  parseable data, FRED had not yet posted a 1 December observation). FRED's
  own Monday print did independently corroborate edition 74's own figures
  exactly, so only the SAME-DAY fetch failed this time, not the historical
  reconciliation.
- **Cross-check every inline `[n]` reference against Annex C (and vice versa)
  programmatically (compare sorted sets) rather than eyeballing it once
  source counts climb past ~30. Run `check_refs.py` before, not just
  after, calling it done.** Editions 33 through 75 have all run clean (or
  clean after quick fixes). **Edition 75 needed ONE fix on the first check**
  (an Annex C entry, [35], initially unused — immediately cited inline in
  the Section 6 day-ahead table and re-checked clean, 35/35).
- **Run `grep -c '~' briefing.html` before rendering (expect 0) — write
  "approx." from the start rather than typing `~` and cleaning up after.**
  Editions 29 through 75 have all rendered with zero stray tildes on the
  first draft, bar editions 56 and 57 which each needed one fix. **Edition
  75 was clean on the first draft too.** **Reminder: `grep -c` exits with
  status 1 (not 0) when the count is zero, since no lines matched — don't
  chain it with `&&` into a longer command and assume a silent failure means
  the check itself failed; read the printed count, not just the exit code.**
- **When a chart needs a normalized/relative figure (e.g. "% of open
  interest") and the underlying denominator can't be sourced, use a
  different, honestly-labelled normalization rather than dropping the chart
  or fabricating the missing figure.** Not relevant at edition 74 or 75 (no
  third chart was built at either edition for reasons unrelated to
  normalization — see the dedicated CFTC entry above).
- **The diffuse-overflow lesson from editions 44-45 and the duplicated-
  content lesson from edition 47 are both still worth checking first on any
  overflow** — but edition 53 showed overflow can also be genuinely dense
  content requiring real trimming, edition 60 showed a third distinct cause
  (an Annex-C column-balance effect, recurred at 65, 70 and 73), edition 74
  showed the most severe case yet (requiring a third chart's removal), and
  **edition 75 showed the stranded block can be Annex B rather than Annex C**
  — see the dedicated CSS multi-column entry above for the full account.
  Several editions (66, 68, 71) showed a genuine page-4 spillover converging
  as soon as the break was deleted with no further symptom at all — always
  check which situation you're in before assuming a particular fix is the
  answer.
- **Movers-chart outlier capping:** cap an extreme outlier bar at a fixed
  axis max with a value-label annotation only when one mover is a genuine
  order of magnitude larger than the rest — specifically, when the RATIO
  between the largest and second-largest mover crosses approx. 5x, not when
  the largest mover's raw magnitude looks large in isolation. No capping
  has been needed in any edition since 45. **Edition 75's movers chart (10
  categories, Bloom Energy +18.09% the largest positive mover, Rubrik -13.60%
  the largest-magnitude decliner) had a ratio of approx. 1.33x**, comfortably
  under the 5x threshold. Used `pad_frac=0.24` with figsize (9.8, 1.95) for
  the movers chart and `pad_frac=0.30` with the same figsize for the
  11-category sector panel, both rendering cleanly on the first attempt.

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
   crosses. **No soft commodities/agriculture** (no corn/wheat/soybeans/
   WASDE — user not interested). Hard assets and FX only.
4. **Derivatives & positioning (condensed further)** — VIX and vol term
   structure, options flow/single-stock gamma or skew, CFTC CoT, funding in
   one line. **No credit spreads** (IG/HY OAS, issuance — user not
   interested).

## Confirmed format (locked)
- **Length: 4 pages total, hard. Do not exceed.** The split inside those
  four changed at edition 49: sections 1-6 are no longer confined to the
  first three. If they run past page 3 they may spill onto page 4 and the
  annex follows immediately below the spillover, sharing that page rather
  than being pushed to a fifth. See the page-break bullet under Production
  notes for exactly when the forced break stays and when it goes. Trimming
  is still the answer once four pages genuinely will not hold it, just no
  longer the first answer. **Edition 53 remains the clearest cautionary
  tale**: a genuinely dense single-session day rendered at 6 pages on the
  first draft and needed roughly a dozen trim/merge rounds to converge.
  **Edition 74 is the next-most severe case on record**, needing six
  renders and ultimately cutting its own third chart entirely to converge.
  **Edition 75 needed three renders**, a return to the typical range — see
  Production Notes for the full account and the per-edition render-count
  history.
- **No "So what" lines.** Interpretation lives in the 60-second read at the
  top, and inline only where a number is meaningless without it — never as a
  standalone labelled line.
- **Sources:** numbered inline references `[n]` in a small blue superscript
  span, full list in Annex C. Never inline URLs in the body. **Each citation
  number gets its own `<sup class="ref">[n]</sup>` tag** — do not write
  `[26][27]` inside one sup tag; write `<sup class="ref">[26]</sup><sup
  class="ref">[27]</sup>`. `check_refs.py`'s regex only matches one bracket
  per sup tag, so combined-bracket citations silently fail the cross-check.
  Note that bracket text baked into a chart PNG's axis label (e.g. `[6]`) is
  NOT scanned by `check_refs.py` (it only reads the HTML, not image pixels) —
  keep those numbers consistent with Annex C by hand; the tool can't catch a
  mismatch there. If a chart aggregates figures from several different Annex
  C entries (as a movers chart often does), it is legitimate to omit a
  bracket number from the axis label entirely rather than force a single
  potentially-misleading citation, or to cite the single shared source if
  all values genuinely share one — and legitimate to additionally cite that
  same shared source inline (e.g. in the sentence introducing the movers
  table) purely so `check_refs.py` doesn't flag the Annex C entry as unused.
  **Also watch for a stray bracket typed outside a `<sup>` tag entirely** —
  `check_refs.py` will not flag it since its regex only matches inside `sup
  class="ref"` tags, so a bare `[n]` slips through silently. Proofread
  citation-heavy sentences visually, not just via the script, when a
  sentence carries two or more consecutive citations. A related trap, worth
  naming explicitly: placeholder ref text (e.g. `[note1]`) typed during
  drafting and never swapped for a real number. `check_refs.py`'s regex
  requires `\d+` inside the brackets, so a non-numeric placeholder simply
  won't match either the inline or Annex-B regex — it won't show up as
  "missing" or "unused," it just silently doesn't count. **Never use a
  letter suffix to disambiguate a citation — always mint a new integer.**
  Annex C numbers do not need to be contiguous, only matched 1:1 against
  inline citations — deleting an unused reserved number and leaving a gap is
  completely fine and simpler than renumbering everything after it.
  **Reusing the same Annex C number for multiple movers/figures citing the
  same outlet/method is fine and recommended** — `check_refs.py` only checks
  presence/absence, not uniqueness of use. **Citing the prior edition itself
  as a source** (e.g. "logged prior-session baseline figures," or re-citing a
  prior edition's own already-primary-confirmed fact) is a legitimate,
  already-used pattern — editions 72, 73 and 74 all used this for their
  central-bank table intro sentence, citing a dedicated "previously
  confirmed, carried forward" Annex C entry.
- **Structure:** correction box (only when there is one) → 60-second read
  (5 ranked items) → 1 Market recap, **including sector performance** → 2
  Equities and earnings (LEAD, **single stocks only**) → 3 Macro, policy and
  rates (condensed; policy-rate table + prose, see below) → 4
  Commodities and FX (hard assets + FX only) → 5 Derivatives, volatility and
  positioning (condensed, no credit) → 6 The day ahead → Annex A
  (assumptions, status, and the full record of any correction) → Annex B
  (what could not be verified) → Annex C (sources) → Method note. **Do not
  duplicate the day-ahead calendar as both a prose paragraph (e.g. at the end
  of Section 3) and the Section 6 table — Section 6's table is the one and
  only place the day-ahead calendar belongs.**
- **The disclosure box is a correction box.** Assumptions and status live in
  **Annex A**. What stays on page 1 is **corrections only**: a figure
  published in an earlier edition that turned out to be wrong, or a
  premise-level correction. Terse — what was published, what it should have
  been — with the full record in Annex A if it needs more than a line.
  **Omit the box entirely on an edition that corrects nothing**, which will
  be most of them. Editions 54 through 63, 65 through 67, and 69 through 75
  all omitted the box — in each case nothing published in a prior edition
  was found to be wrong. Editions 64 and 68 each used it once — both
  premise-level corrections about the document itself rather than a market
  figure, but still exactly the kind of thing the box exists for.
- **All sector and ETF material belongs to Section 1 — by request since
  edition 49.** Section 1 keeps its snap-grid tiles and recap paragraph and
  gains the sector-ETF chart plus the narration of how each sector did in
  the session. **Section 2 is purely single-stock**: movers chart, movers
  table, earnings, guidance, analyst actions. The test is simple — if a
  sentence is about a sector rather than about a named company, it goes in
  Section 1.
- **Section 3 carries a central-bank policy-rate table.** Columns: **Central
  bank | Policy rate | Last change | Next decision**. The Fed goes first as
  the anchor to compare against, then whichever of the BoE, BoJ, ECB, SNB,
  Norges Bank, Riksbank, RBA, BoC and Banxico the window actually touches —
  eight to ten rows is the working range. A bank whose current rate could
  not be verified still gets its row, with that cell marked unavailable and
  a matching Annex B entry. Editions 54 through 75 have all run the same
  full 10-row table (Fed, BoJ, BoE, ECB, BoC, RBA, SNB, Norges Bank,
  Riksbank, Banxico). Banxico's rate and vote are primary-source confirmed;
  its next-decision date remains the table's one unavailable-by-primary-
  source cell, now for a seventeenth straight edition, though a secondary
  lead (MNI, approx. 17 Dec 2026) is noted in a table footnote. Follow the
  usual table convention — plain `<tr>` header rows, no `<thead>`.
- **Charts: two fixed, a third only when earned — changed at edition 49.**
  The **sector-ETF performance chart always goes in Section 1**, beside the
  sector narration it illustrates, and the **single-stock movers bar always
  goes in Section 2**, with the names. Neither may duplicate a table.
  A **third chart is allowed only when positioning or volatility is
  genuinely the day's dominant story** — not merely present, and never to
  fill a short page — and it goes in the section it belongs to: CFTC
  asset-manager vs. leveraged-funds positioning or a VIX term structure in
  Section 5, an implied-vs-realized earnings bar in Section 2. Editions 66
  through 73 and 75 did not use a third chart; edition 74 built the CFTC
  positioning chart (fresh data had posted, matching the trigger condition)
  but cut it at render time purely for page-budget reasons. Edition 75's
  window did not include a fresh CFTC release at all (next one confirmed for
  Friday 4 December, outside the window), so the question did not arise.
  The next opportunity for an actually-published third chart is whichever
  edition's window includes that Friday 4 December CFTC release.
- **Tilt:** market-wide. No portfolio tilt, no holdings commentary.
- **Window:** everything since the previous edition's cutoff. On Mondays
  (or after any gap) this includes the weekend/missed sessions.
- **Data gaps:** keep Annex B. State plainly what could not be verified.
  Never estimate, infer, or fill from memory.
- **Page margins:** 1 inch (25.4mm) top and bottom, 13mm left and right.
- **Text alignment:** body prose (paragraphs, bullet lists) justified.
  Tables, headers (h1/h2/h3), the snap-grid tiles, the meta line, and Annex
  B's narrow 3-column source list stay left-aligned — justifying short table
  cells or a dense multi-column list produces ugly ragged spacing.

## Hard rules
- Every data point needs a named source. If unverifiable, say so in Annex B
  rather than producing a plausible-sounding number. **Never report a
  derived/aggregate figure (e.g. a combined dollar value) that was not
  itself directly sourced** — treat any sentence that computes or combines
  two sourced figures into a new number as needing its own source or a cut,
  not an estimate. No violation of this rule was found needing a fix at
  editions 56 through 75.
- Where sources disagree, use the more authoritative one **and** disclose
  the disagreement. AP's "How major US stock indexes fared" and the Reuters
  market wrap are normally the most reliable for index closes — but check
  they're actually indexed for the target date before relying on them. The
  WTOP.com/lanacion.com.ar AP-wire-mirror approach remains the established
  first-choice workaround when apnews.com/Reuters are blocked directly.
- Watch for date confusion: aggregators routinely republish the prior
  session's data under the current date. Verify the session date on every
  figure. **Always check a dated article's own claimed magnitude AND
  direction against the underlying price-history table or primary filing,
  not just its date, before repeating it** — this trap has now hit
  magnitude, direction/framing, claimed drivers that don't hold up, a
  claimed analyst action that appears outright fabricated, the claimed
  DATE/YEAR itself, the claimed DAY-OF-WEEK NAME attached to a correct date,
  a disclosed cross-source percentage-methodology discrepancy, a figure with
  no corroborating primary filing at all, a wholesale stale-date republish,
  a dramatic claim that one research pass reported as apparently true
  before a direct follow-up found no support, the mirror-image lesson that a
  dramatic claim re-checked with fuller search effort turned out to be true
  after all, and (at edition 74) a Yahoo Finance live-blog claim correctly
  excluded as single-sourced alongside a dramatic claim (Bloom Energy's
  +18.03% move) successfully re-verified across multiple outlets. **Edition
  75 hit three more**: a scraped Investing.com Iran-driver headline that
  couldn't be matched to a dated article; NVDA's own stockanalysis.com page
  showing two different Tuesday percentage changes (2.70% vs. 2.86%); and a
  Bloomberg-reported SpaceX hearing notice that neither confirmed nor denied
  the Bloom Energy fuel-cell story it might have been expected to relate to.
  Treat ANY surprising secondary claim (price move, driver, analyst
  action, date, or computed percentage) — AND any surprisingly clean
  negative result for a single-session search — as needing a genuine,
  thorough verification attempt before either accepting or rejecting it.
- Run a dedicated verification pass on any figure two research passes
  disagree on, or any single surprising/highly-consequential finding, before
  publishing — cheap, and has caught real errors before.
- **Premarket is not the close, and the close is not the after-hours
  earnings reaction — and an after-hours reaction does not necessarily hold
  into the next regular session, uniformly or at all. A strong beat-and-raise
  does not guarantee a positive reaction even within the SAME session —
  though it does not guarantee a negative one either.** Reinforced at
  essentially every edition since 44. Edition 74 showed an unexplained
  multi-session rally can reverse as abruptly as it began (HP); **edition 75
  showed the mirror image — Dell's own unexplained rally not only persisted
  but ACCELERATED to its largest single-session gain of the streak on its
  sixth straight session (+7.49%)**, while Rubrik demonstrated the
  beat-and-raise lesson in its starkest form yet: a clean Q3 beat and raised
  full-year guidance nonetheless produced a cumulative approx. -27% two-
  session decline on soft next-quarter guidance alone. Always fetch the
  verified close, the after-hours reaction, AND (when the window allows) the
  next regular session's close as three separate, clearly labelled figures.
- **FX cross-vendor status (DXY, EUR/USD, GBP/USD, USD/JPY) and the
  Investing.com Monday-reopen displayed-% mechanism are both tracked in ONE
  place each under Standing Facts above.** Check both dedicated entries
  every edition regardless of which way any pair goes. **USD/JPY broke its
  three-edition clean streak at edition 75** — see the dedicated entry.
- **The Kitco live-spot-vs-headline cross-check status is tracked under
  Standing Facts above.**
- **The 2-year Treasury yield conflict from edition 36 remains resolved
  historically, but edition 75 hit a new, more severe failure mode on the
  SAME-DAY fetch itself** — see the dedicated Treasury-par-yields entry
  under Standing Facts.
- **The distinct Yahoo Finance stale-%-field issue (logged edition 63) and
  duplicate/conflicting-row issue (logged edition 65, recurred 67) were not
  specifically retested at either edition 74 or 75** — out of scope again,
  bypassed in practice by always computing % change by hand regardless;
  worth a direct retest at a future edition.
- Cross-check every inline `[n]` reference against Annex C (and vice versa)
  programmatically (compare sorted sets) rather than eyeballing it once
  source counts climb past ~30. **Run `check_refs.py` before, not just
  after, calling it done.** Edition 75 landed 35/35 clean after one quick
  fix (an initially-unused Annex C entry, cited inline immediately).
- Run `grep -c '~' briefing.html` before rendering (expect 0) — write
  "approx." from the start rather than typing `~` and cleaning up after.
  **Reminder: `grep -c` exits with status 1 (not 0) when the count is zero,
  since no lines matched — don't chain it with `&&` into a longer command
  and assume a silent failure means the check itself failed; read the
  printed count, not just the exit code.**
- **When a chart needs a normalized/relative figure (e.g. "% of open
  interest") and the underlying denominator can't be sourced, use a
  different, honestly-labelled normalization rather than dropping the chart
  or fabricating the missing figure.** Not a live issue at edition 75 (no
  third chart was built — see the dedicated CFTC entry above).
- **The diffuse-overflow lesson from editions 44-45 and the duplicated-
  content lesson from edition 47 are both still worth checking first on any
  overflow** — but several editions since have shown different causes
  (genuine dense-content trimming at 53, an Annex-C column-balance effect at
  60/65/70/73, a third-chart cut at 74, and clean page-4 spillovers
  converging on break-deletion alone at 66/68/71). **Edition 75 showed the
  stranded block can be Annex B rather than Annex C** — a useful reminder
  that the two blocks can each independently be the culprit; identify which
  one is actually overflowing before picking a fix.
- **Movers-chart outlier capping:** cap an extreme outlier bar at a fixed
  axis max with a value-label annotation only when the RATIO between the
  largest and second-largest mover crosses approx. 5x, not when the largest
  mover's raw magnitude looks large in isolation. No capping has been needed
  in any edition since 45; edition 75's ratio (approx. 1.33x) was again
  comfortably under threshold.

## Known-hard-to-source (expect to mark unavailable, or use the workaround below)
- **VVIX, VIX9D, VIX6M, SKEW, MOVE index, CBOE daily put/call ratio:** try
  CBOE's own `cdn.cboe.com` (redirects to `cdn-api.cboe.com`) delayed-quotes
  JSON endpoint first — it often returns VIX, VIX9D, VIX3M, VIX6M, VVIX and
  SKEW directly. Note the correct symbol format requires a leading
  underscore in the path (e.g. `_VIX.json`, under the `quotes/` path
  specifically). The feed's exact failure/access pattern keeps changing
  edition to edition — see the dedicated Standing Facts entry for the
  current (fifth distinct) behavior logged at edition 75 (a clean pass via
  User-Agent + Referer headers against cdn-api.cboe.com directly). Fall back
  to Yahoo Finance (cross-checked against FRED's VIXCLS where FRED has
  posted) whenever the feed fails, and keep checking `last_trade_time` on
  each series regardless of which path was used. **Edition 75's own session
  (CBOE feed, Tuesday 1 Dec close):** VIX 19.26 -12.30%, VIX9D 19.41 -15.20%,
  VIX3M 20.78 -8.18%, VIX6M 22.34 -6.80%, VVIX 89.93 -10.88%, SKEW 152.58
  +2.78%. The complex flipped from recent backwardation/compression into a
  normal, upward-sloping (contango) term structure on a sharp single-day
  vol-crush.
- **Dated GICS 11-sector tables / same-day sector performance:**
  Stockanalysis.com's ETF price-history pages return same-day closing price
  and % change for the SPDR Select Sector ETFs — the standing default for
  the sector table/chart. **Edition 75 fetched all 11 directly again** (6
  of 11 closed higher — Technology +2.28% the new leader, retaking it from
  Monday's Communication Services; Health Care -1.37% the worst, on broad
  declines in HCA, Elevance, Stryker and Cardinal Health). **The secondary
  cross-check (edgeconsultancykw.com) was back online after Monday's outage
  but again carried no usable per-sector breakdown** — treat as an
  intermittent source, keep trying each edition.
- **NYSE/Nasdaq closing breadth:** not obtainable as an official statistics
  table; Reuters' final wrap drops the breadth block. Mark unavailable for
  the formal table; the "X of 11 sectors closed higher" sector-ETF read
  remains the best available breadth proxy (5 of 11 at edition 74, **6 of 11
  at edition 75**, a continued narrow-breadth read even as the index-level
  rally continued for a third straight session). No constituent-level
  breadth figure (e.g. "X% of S&amp;P 500 stocks advanced") was found in any
  wire checked at edition 75 either.
- **Dealer gamma:** zerogex.io and SpotGamma both remain fully unusable,
  extending their respective failure streaks again at edition 75
  (placeholder dashes / stale bylines only, no timestamped figures). **ANT's
  options market remains last confirmed as of Tuesday 24 Nov's read**
  (approx. 500,000 contracts, approx. $250m premium, implied vol approx. 96,
  puts approx. 300,000 ahead of calls approx. 200,000) — now stale for well
  over a week; neither a fresh figure nor even confirmation that ANT options
  are actively listed/trading could be found at edition 75, a new wrinkle
  beyond the prior simple staleness. NVDA/AMD/AVGO/MU single-day options
  figures were again not found at edition 75. Treat any ANT options figure
  with caution unless it carries an explicit date/timestamp, and treat its
  very listing status as unconfirmed until directly verified.
- **Official CME FedWatch probabilities:** the page blocks fetching — failed
  for 35 consecutive editions through edition 74 (41-74); **not independently
  re-attempted at edition 75**, consistent with the standing-failure budget
  of at most one quick attempt per edition. **Use DeFi Rate's own blended
  page as the primary read instead** — Kalshi's direct fetch returned HTTP
  429 for a second straight edition at 75 (a new specific failure mode on
  top of its already-known cached-page unreliability); use it only as a
  directional cross-check.
- **Official CME/ICE/Comex settlement prices:** frequently unobtainable via
  direct fetch (JS-rendered pages). **westmetall.com (LME copper) at edition
  75**: cash $12,292.00/t (+0.94% from Monday's $12,177.00/t); 3-month
  $12,310.00/t (+1.13% from Monday's $12,173.00/t) — a rebound recovering
  roughly all of Monday's giveback, with no same-day driver found again.
  lme.com itself confirmed still 403 at edition 75; copper remains
  single-vendor-sourced.
- **Official Treasury par yields:** home.treasury.gov's official daily
  par-yield-curve TextView page **returned NO parseable data at edition 75**
  (a JavaScript-rendering issue, worse than edition 74's successful fetch
  from the same page) — see the dedicated Standing Facts entry for the full
  account and the retry approach suggested for edition 76. FRED's own
  Monday print (2-yr 4.74%, 10-yr 4.93%, 30-yr 5.31%) independently
  corroborated edition 74's figures exactly; FRED had not yet posted a 1
  December observation by cutoff.
- **CFTC CoT:** publishes with the prior Tuesday's data — always state the
  lag explicitly. **CFTC's standard web page
  (`cftc.gov/dea/futures/financial_lf.htm`) was Cloudflare-challenge-
  blocked as of edition 74**; CFTC's own public Socrata API
  (publicreporting.cftc.gov, dataset `gpe5-46if` for Futures-Only TFF)
  remains the reliable default workaround. **Edition 75's check of the
  Socrata API confirmed no data newer than the already-reported 24 November
  report** — nothing new posted inside edition 75's window, as expected,
  since CFTC's own release-schedule page confirms the next report (1
  December futures data) is due **Friday 4 December 2026**, the standard
  weekly cadence resuming as expected. A separate CFTC announcement
  (Chairman Selig, 27 October 2026) of a planned shift to twice-weekly CoT
  publication by end of 2026 has still not taken effect per the schedule
  page as of edition 75.
- **GBP/USD, EUR/USD, USD/JPY, DXY cross-vendor status — see the dedicated
  Standing Facts entry rather than this entry, which is not being
  duplicated further.** USD/JPY broke a three-edition clean streak at
  edition 75 — see that entry.
- **Gold/silver clean close on a non-event day:** USAGOLD remains a confirmed
  permanent standing gap, not attempted since edition 39. See the dedicated
  Standing Facts vendor-revision entry above — edition 74's gold internal-
  arithmetic bug (Investing.com's own displayed % not matching its own price
  math) did NOT recur at edition 75; Investing's own math checked out
  cleanly this time.
- **China CPI/PPI (monthly), China Q3 GDP, US GDP/PCE/import-export
  prices/industrial production, University of Michigan October/November
  consumer sentiment, China's October PMI and October ISM Services PMI, the
  November 2026 Philadelphia Fed Manufacturing Business Outlook Survey, Q3
  2026 GDP second estimate + corporate profits, October 2026 durable goods
  orders, the 25 Nov 2026 Beige Book, the November 2026 Richmond Fed
  Manufacturing Index, and the November 2026 ISM Manufacturing PMI:** all
  closed threads — see Standing Facts above (ISM Manufacturing PMI newly
  closed at edition 75: 55.4 actual vs. 55.0 consensus). Weekly US initial
  jobless claims: the most recent confirmed FIGURE remains 203k for the week
  ended 14 Nov 2026 (released 19 Nov); **edition 75 tried DOL's own
  newsroom URL pattern directly again and got HTTP 403, no better than
  editions 73 or 74's attempts** — the week-ended-21-Nov figure remains
  unretrieved for a THIRD edition running; the week-ended-28-Nov figure had
  not yet been released by edition 75's cutoff either (expected due
  Thursday 3 December per the normal Thursday cadence). MBA weekly mortgage
  applications (week ended 20 Nov 2026) remained conflicting at edition 75
  too (unchanged from editions 73-74, not independently re-resolved),
  mba.org itself not retried beyond search per the low-priority/quick-retry
  rule.
- **Henry Hub natural gas:** the front-month contract remains **NGF7
  (January)**, confirmed still front-month at edition 75 — no roll yet.
  **Edition 75 found Henry Hub's close again matching closely across
  vendors** (within approx. 0.3%), a large approx. +4% move on both. Continue
  the every-edition two-source reconciliation discipline regardless; the
  next genuine test is whichever edition's window includes NGF7's own
  eventual roll to the next contract.
- **Philadelphia Fed Nonmanufacturing Business Outlook Survey:** resolved at
  edition 27. Closed thread — no action needed unless a future release date
  approaches.
- **VIX options volume from Cboe's US Options Daily Market Statistics page:**
  substantially resolved at edition 29. CoreWeave's Q3 2026 results and
  regular-session reaction are fully resolved (edition 62).
- **Weekend equities catalyst: 13F filings.** The Q3 2026 deadline has now
  passed, closed at edition 65. No further action needed; the next 13F
  deadline is mid-February 2027 (Q4 2026 data).
- **A historical-average FOMC-day move benchmark** has not yet been sourced
  in any edition to date (tried and failed at edition 22, not attempted
  again since). Revisit only if a future edition has spare research
  bandwidth on an FOMC day specifically.
- **CFTC total open interest by instrument/date:** fully resolved at edition
  34 for ES, NQ and RTY in one pull from cftc.gov, repeated successfully
  several times since, most recently **confirmed unchanged at edition 75**
  (the 24 Nov report, still the latest posted): ES open interest 2,177,354;
  NQ open interest 316,859; RTY open interest 466,294. Next report due
  covering 1 December data, confirmed for Friday 4 December 2026 via CFTC's
  own release-schedule page.
- **Named-desk confirmation of individual index-fund passive-flow figures**
  tends to come from independent research Substacks/blogs rather than a
  sell-side desk by name — treat as citable but note it's not a
  bulge-bracket named source when it matters for confidence level.
- **Analyst price targets on NVDA/AMD/AVGO/MU:** now an EIGHTEENTH straight
  edition with zero verifiable actions found (editions 58-75), despite ADI
  breaking its own dry spell at edition 72 specifically (see Standing
  Facts). This looks like a genuine, standing gap for these four
  megacap-chip names rather than search-index lag — de-prioritize slightly
  but keep checking each edition.
- **Single-aggregator-only movers lists need individual verification, not
  bulk acceptance — and a research pass's clean negative result needs the
  same scrutiny.** See the dedicated Standing Facts entry for edition 75's
  continuation of this discipline (including Rubrik's cross-aggregator
  corroboration).
- **The DOL's weekly initial-jobless-claims release document could not be
  parsed at edition 47** (returned unreadable/binary data via direct fetch)
  — **edition 75 tried the DOL's own newsroom URL pattern directly again and
  got HTTP 403, the same outcome as editions 73 and 74** — try a different
  specific URL pattern or a secondary economic-calendar aggregator for the
  figure at edition 76.
- **federalregister.gov's direct search interface remains blocked** (a prior
  search attempt 302-redirected to `unblock.federalregister.gov`, an
  apparent bot/rate-limit gate, first logged at edition 48). govinfo.gov
  continues to be a known working alternative route for at least some
  Federal Register content. **The Federal Register's own developer API
  (`federalregister.gov/api/v1`) remains the clearly-established first
  approach whenever the search UI is blocked** — not specifically re-queried
  for new content at edition 75, but the already-settled tariff threads were
  sanity-checked via their original Federal Register public-inspection PDFs
  with no contradiction found.
- **SEC EDGAR's `cgi-bin/browse-edgar` company-search page (filtered by CIK
  and form type 8-K) is a highly reliable, fast way to confirm both WHETHER
  a company has reported on a given date and to find the accession number
  for the underlying exhibit — though edition 75 hit a genuine miss worth
  noting.** Edition 75 attempted to confirm Rubrik's Q3 FY2027 8-K via a
  company-name search on browse-edgar and could NOT locate the filing,
  despite the underlying financials being well-corroborated across six
  independent secondary aggregators reproducing the company's own press
  release. This looks like a search-query issue (a name search rather than
  an exact CIK lookup) rather than evidence that EDGAR itself failed —
  still the default first tool for confirming any earnings or governance
  filing, but try the exact CIK directly next time a name search comes up
  empty before concluding the filing can't be found at all.
- **ECB's current policy rate: SETTLED since edition 55** (unchanged through
  the 28-29 October 2026 meeting: deposit facility 2.50%, main refi 2.65%,
  marginal lending 2.90%), re-confirmed again at edition 75's December
  monthly audit with no contradiction. It reopens on contradiction, the next
  Governing Council decision, or the next monthly audit. The Council's own
  next-meeting date is SETTLED at 16-17 December 2026.
- **NFIB Small Business Optimism Index:** nfib.com returned HTTP 403 at
  direct fetch at edition 62; Trading Economics worked as a fallback,
  carrying the October reading (97.8, down 0.1pt from September). Not
  re-attempted since (no new monthly release inside any recent window);
  continue using Trading Economics as the default fallback when nfib.com
  blocks direct access.
- **Banxico's next policy-decision date remains unresolved for a
  SEVENTEENTH straight edition as of edition 75; the secondary lead refined
  further.** An aggregator (MNI Markets calendar) now places the next
  decision at approx. 17 December 2026 (with 11 February 2027 the meeting
  after that) — more internally coherent than the previously-isolated Feb
  figure, still not corroborated by banxico.org.mx itself. Worth testing 17
  Dec 2026 directly against Banxico's own site once its calendar updates.

## Production notes (technical)
- Charts: matplotlib → PNG, referenced from HTML. **Figsize should scale to
  the chart's category count, not use one fixed size for everything.** Use
  `(9.8, 1.95)` as the ceiling for an 11-category sector-ETF-proxy panel —
  confirmed clean again at edition 75 (thirty-six editions total: 37-43,
  45-50, 52-75). For charts with fewer categories, scale the height down:
  roughly `(9.8, 1.65-2.05)` for 3-9 categories, though editions 73, 74 and
  75 all used `(9.8, 1.95)` even for a 10-to-11-category movers chart (more
  names than usual, given genuinely busy sessions) with `pad_frac` in the
  0.22-0.30 range. **Always render and visually inspect (via the Read tool)
  the actual PNG at or near full resolution before embedding it**,
  regardless of what a past edition's success might suggest. **Default to
  pad_frac=0.30 from the start for an 11-category sector-ETF panel** — now
  confirmed across twenty-eight straight small-magnitude 11-category panels
  (45-50, 52-75). For any movers chart with a double-digit-percent outlier,
  continue trying pad_frac in the 0.22-0.30 range from the start — edition
  75 used 0.24 for its 10-category movers chart, rendering cleanly on the
  first attempt.
- **Capped-outlier label-overlap fix (from edition 45):** when a capped
  bar's value label uses a "(capped)" text suffix, the label text can be
  long enough to visually bleed into the y-axis tick-label margin even at a
  wide pad_frac, because matplotlib's `ax.text()` is unclipped by default.
  **Fix: shorten the per-bar suffix to a single trailing asterisk (`"*"`
  instead of `" (capped)"`) and add one footnote to the chart's x-axis label
  instead.** This remains the recommended default for any future
  capped-outlier chart. No edition since 45 has actually needed outlier
  capping — every spread has stayed well under the approx. 5x ratio
  threshold, including edition 75's approx. 1.33x.
- **A grouped (two-series) horizontal bar chart — needed for the CFTC
  Asset-Manager-vs-Leveraged-Funds positioning chart — requires custom chart
  code, not the standard single-series `barh()` helper used for the
  movers/sector charts** (first built at edition 44, reused successfully at
  editions 49, 54, 65, and built again (but ultimately cut for page-budget
  reasons) at edition 74. **Not built at edition 75** (no fresh CFTC data
  fell in the window) — the pattern remains ready for reuse whenever next
  needed. The standard helper only plots one value per category; the CFTC
  chart needs two bars (Asset Manager, Leveraged Funds) per category
  (ES/NQ/RTY), offset vertically by a fixed height fraction (`h=0.32`)
  around each category's tick position. **Fix that worked for the legend:**
  use a FIGURE-level legend (`fig.legend(..., loc="lower center",
  bbox_to_anchor=(0.5, 0.0), ...)`) combined with `fig.tight_layout(rect=(0,
  0.1, 1, 1))` to reserve the bottom 10% of the figure for the legend.
  Figsize `(9.8, 2.15)` rendered cleanly at editions 54, 65 and 74. **Reuse
  this exact pattern** for any future grouped/multi-series chart rather than
  re-deriving the legend-placement fix from scratch.
- PDF: HTML → Chromium print-to-PDF via Playwright. Launch Chromium with an
  explicit `executablePath` (check the environment for the installed
  Chromium build path) and `--no-sandbox`. Do not run `playwright install`.
- Set margins in **exactly one place** — either the CSS `@page` block or the
  Playwright `page.pdf()` margin option, never both (they stack and double
  the margin). Passing `{top:'1in', bottom:'1in', left:'13mm', right:'13mm'}`
  via `page.pdf()` with the HTML body at `margin:0; padding:0` and no CSS
  `@page` block is the pattern that has worked reliably — edition 75 used
  this exact pattern again with no issue.
- **At most ONE forced `page-break-before` in the whole document:
  immediately before Annex A — and on a spillover edition, none at all.**
  Let sections 1-6 flow naturally; never add a break between them. The rule:
    - Sections 1-6 end on page 3 (the common case) → keep the break. The
      annex opens a clean page 4, exactly as before. Edition 72 was this
      case, converging on the first render.
    - Sections 1-6 spill onto page 4 → **delete the `pagebreak` div and
      re-render**, so the annex follows the spillover down page 4 instead of
      starting a fifth page. Editions 65, 66, 68, 70, 73, 74 and 75 were all
      this case (65, 70, 73 and 74 needed a further Annex-C-trimming fix;
      **75 needed an Annex-B-trimming fix instead, since Annex C's trim
      alone did not move the break point at all**; 66 and 68 converged
      cleanly as soon as the break was deleted).
    - Still five (or more) pages with the break gone → now trim, in this
      order: sector table rows with no news in the window, the third chart
      if there is one, then prose — **but if the specific symptom is a tiny
      trailing block (e.g. just the Method note, or one lonely Annex C
      entry) alone on an otherwise-blank extra page, check FIRST whether the
      immediately-preceding multi-column block (`.cols2`/`.cols3`) is itself
      already filling almost the entire remaining page, per the edition-60
      lesson below, before assuming more prose-trimming earlier in the
      document will help** — it usually won't, and **as of edition 75, the
      overflowing multi-column block is not always Annex C: check Annex A
      and Annex B too, by measuring how much blank space remains at the
      bottom of the spillover page (e.g. a quick pixel-row content-detection
      script against the rendered page image) before picking which block to
      trim.**
  Note on the `grep -c 'pagebreak'` self-check: the CSS baseline defines a
  `.pagebreak` class rule AND the body uses one `<div class="pagebreak">` —
  a literal `grep -c 'pagebreak'` therefore normally returns **2** on a
  correctly-built edition (one CSS rule line, one div usage line), not 1.
  The actual check that matters is `grep -c 'class="pagebreak"'` (counts
  only div usages), which should be 1, or 0 on a spillover edition, never 2.
  **Edition 75 confirmed 0** — a spillover edition, with the div correctly
  deleted and re-rendered.
- **MAJOR LESSON from edition 60, reinforced at 65/70/73, pushed to a new
  boundary condition at edition 74, and given a new twist at edition 75: a
  CSS multi-column (`.cols2`/`.cols3`) block, laid out with the default
  `column-fill: balance` inside a Chromium-paginated print context, can push
  a small trailing element onto its own near-blank extra page even when the
  multi-column block itself does not visually look like it is stretching to
  the bottom margin — and the block that actually overflows is not always
  the same one from edition to edition.** Edition 75's own render sequence:
  (1) forced break kept → 5 pages, sections 1-6 spilled onto page 4 past the
  break; (2) break deleted → still 5 pages, but a pixel-row check of the
  spillover page showed content filling to within approx. 0.3in of the
  bottom margin, with **Annex B's own two-column list** (not Annex C's) the
  block whose last ~2 items got stranded on page 5 along with the entirety
  of Annex C and the Method note; trimming Annex C's own citation text first
  (the fix that alone converged editions 65, 70 and 73) was tried per
  standing practice but, confirmed via re-render, **did not move the break
  point at all**, since Annex C wasn't the actual culprit this time; (3)
  trimming Annex B from 18 to 15 items (merging several related entries),
  tightening prose across sections 2-5, and cutting two redundant Annex A
  items converged it cleanly to 4 pages with room to spare. **New lesson:
  before assuming Annex C's citations are the lever to pull on a spillover
  day, measure which block is actually stranded** — a quick script
  (`PIL`/`numpy`, find the last image row with any non-white pixel) against
  the rendered page PNG tells you directly how much real blank space
  remains, rather than guessing from a scaled-down visual read. A
  `column-fill: auto` experiment was tried at edition 60 and made things
  WORSE, not better — it remains reverted; `column-fill`'s default
  (`balance`) remains the right choice.
- `<thead>` on the two-column tables pushes the layout to 5 pages — leave
  header rows as plain `<tr>`. Plain-`<tr>` tables reflow across a page
  break safely — this is expected behavior, not a bug to fix.
- **A markup-correctness trap, logged at edition 47: a `<sup class="ref">`
  citation tag placed immediately after a table row's last `</td>` but still
  inside the `<tr>` (i.e. not nested inside any `<td>`) is invalid table
  structure.** `check_refs.py` will NOT catch this. **Always nest every
  `<sup class="ref">` tag inside a `<td>...</td>` pair, never as a sibling of
  one inside a `<tr>`** — grep for `</td><sup` as a quick self-check if a
  table was built with a lot of copy-paste. Editions 55 through 75 all ran
  the same proactive grep and found zero instances, a TWENTY-FIRST
  consecutive clean sweep.
- Always verify the render: `pdftoppm -png -r 100` (or similar) and actually
  read the page images before delivering — don't trust the page count
  alone. **Edition 75 needed THREE renders** — a return to the typical
  range after edition 74's six-render outlier (the most of any edition since
  the original edition-53 (dozen rounds) and edition-44 (five rounds)
  incidents). Final source count 35 (one quick fix needed on the first
  check: an unused Annex C entry, immediately cited), zero stray tildes,
  zero `</td><sup` instances. Recent render-count history: edition 71 two
  renders; 72 one render; 73 three renders; 74 six renders; **75 three
  renders**.

### Working settings (current baseline — retightened at edition 39 under
genuine evidence of overflow; confirmed stable across many editions'
genuinely different content volumes. Treat as the durable default; the lever
to pull on a high-volume or overflowing day is first checking for duplicated
content across sections, then merging/trimming redundant content across
whichever sections (or Annex A/B/C entries) are longest, and — as editions 74
and 75 both showed in different ways — considering cutting a third chart
entirely, or trimming whichever specific annex block a pixel-row check shows
is actually overflowing — not loosening the CSS further.)
- Letter size. Body **8.0pt** / line-height **1.20**, serif; `p`
  margin-bottom **1.6px**.
- h1 14.5pt; h2 **9.1pt, margin 3px 0 1.2px 0, padding-bottom 0.6px**; h3
  **7.9pt, margin 1.8px 0 0.8px 0**.
- Tables **7.4pt**, **1.0px cell padding**, table margin-bottom **2px**.
- Snap-grid tiles: 7.4pt label / 9.4pt value / 7.3pt change; tile padding
  **2px 4px**, snapgrid margin-bottom **3.5px**.
- Bullet lists (`ul.bullets`): **1.0px** margin-bottom per `li`.
- Annex A: two columns at 7.1pt, same treatment as Annex B below.
- Annex B: two columns at 7.1pt, `break-inside:avoid` per `li` (left-aligned).
- Annex C: three columns at 5.5pt, left-aligned, **default `column-fill`
  (`balance`) — do not switch to `auto`, confirmed worse at edition 60 (see
  the Production Notes lesson above).**
- Content budget: 60-second read (5 items); equities as the largest block
  plus the movers table; macro/commodities/derivatives tighter; **a "This
  week's known catalysts" table plus a "Sector setup we take into [session]"
  bullet list at the end of Section 6 by default** for any single-session or
  weekend-window edition. **An optional "Commodities & FX levels" table
  (~9-13 rows)** at the end of Section 4 is available as padding if page 3
  runs short — editions 44 onward have folded commodities, FX and
  Treasuries into ONE combined table (10-17 rows) as the PRIMARY commodities
  table rather than padding, now the standing default. **Edition 75 used 14
  rows**, matching edition 74's count.
  **Always re-render immediately after adding (or removing) any content to
  confirm the page count — and if a change to Annex A/B text doesn't move
  the page split at all, suspect the Annex-column-balance effect above
  before assuming the edit silently failed to save — and remember, per
  edition 75, that the overflowing block might be Annex B rather than Annex
  C, so a measurement (not just an assumption) of which block is stranded
  saves a wasted trim-and-rerender cycle.**
- **Edition 75 used the CSS baseline exactly as specified above with no
  further tightening — its page-budget problem was pure CONTENT VOLUME (35
  sources, an initially-18-item Annex B, a dense 5-section lead with several
  divergent single-stock threads), not a CSS issue, and converged in three
  renders once the actually-overflowing block (Annex B, not Annex C) was
  correctly identified.** Resist the temptation to tighten the CSS baseline
  further in response to a dense edition; the fix is always content trims
  (and, as a last resort, cutting an earned-but-costly third chart), never
  shrinking type or margins further.

**Chart selection guidance.** Placement is not editorial for the first two
charts:

- **Sector-ETF performance chart → Section 1 (Market recap), every
  edition.** Same-day closes by default; a grouped day-over-day bar instead
  on a multi-session or weekend window, or on a genuine multi-sector
  broadening selloff across consecutive sessions. **Edition 75 used a
  single-day bar** (a simple single-session window): 6 of 11 sectors
  higher, Technology (+2.28%) the new leader, Health Care (-1.37%) the
  worst.
- **Single-stock movers bar → Section 2 (Equities), every edition.**
  **Edition 75 used 10 categories** (Bloom Energy, Corning, AMD, Super
  Micro, Dell, Micron, Intel, Broadcom, Nvidia, Rubrik).
- **A third chart only when positioning or volatility is genuinely the
  day's dominant story**, never to fill a page, placed in the section it
  belongs to:
  - Fresh CFTC CoT data → the ES/NQ/RTY asset-manager-vs-leveraged-funds
    positioning chart, normalized as % of open interest, built with the
    grouped-bar technique documented under Production notes, in **Section
    5**. Editions 24, 34, 39, 44, 49, 54 and 65 have all placed it there;
    edition 74 built it but cut it at render time for page-budget reasons.
    **Edition 75's window did not reach a fresh CFTC report at all** (the
    next one, covering 1 December futures data, is confirmed for Friday 4
    December 2026, outside this edition's window) — so the question of
    whether to build the chart did not arise. The next opportunity is
    whichever edition's window includes that Friday 4 December release.
  - A single dominant earnings print with a clean, well-sourced
    implied-vs-realized-move story → a three-bar implied/historical-average/
    realized move chart in **Section 2**. Note the historical-average leg
    has never actually been sourced successfully. Not used at editions 55
    through 75 — no single dominant earnings print fell inside edition 75's
    window either (Rubrik's post-earnings move was large but the
    implied-vs-realized data was not sourced).
  - A holiday/preview edition with no fresher data → VIX futures term
    structure with event annotations, in **Section 5**. Not used at editions
    55 through 75 — the VIX complex moved notably (-12.3%) at edition 75
    too, but, as at prior editions, was judged better served in prose than a
    dedicated third chart, especially given the Trump/Nvidia-stake story was
    clearly the day's dominant narrative rather than volatility itself.

**Edition 76 (expected to cover Wednesday 2 December 2026's session.)**
Edition 75 saw equities extend a rally to a third straight session on
President Trump's floated US government equity stake in Nvidia, which lifted
the whole AI-capex complex even as breadth narrowed further (6 of 11 sectors,
Health Care the worst on broad insurer/provider declines); Rubrik's clean Q3
beat produced a cumulative approx. -27% two-session selloff on soft Q4
guidance; HP and Dell's unexplained post-earnings patterns diverged further
(HP flat, Dell accelerating to a sixth straight unexplained rally session);
the December monthly settled-facts audit completed cleanly across all ten
central banks; WTI and Henry Hub both posted unusually large approx. +4-5%
moves on an unconfirmed driver; USD/JPY broke a three-edition clean
cross-vendor streak; and Treasury par yields could not be verified at all,
a new and more severe failure mode than any prior edition. Verify directly
rather than assuming:
- **Confirmation, denial, or a concrete mechanism for Trump's floated Nvidia
  equity stake** — the dominant open thread; check for any White House,
  Treasury, or Nvidia statement.
- **Whether the AI-capex complex's now-three-session rally extends a
  fourth session or reverses**, especially now that the move rests on a
  political rather than earnings catalyst — fetch each name individually,
  continuing the ticker-swap-trap discipline.
- **Salesforce's own Q3 FY2027 earnings** (after Wednesday 2 December's
  close) — a direct, company-specific read on the AI-enterprise-software-
  displacement theme; do not bundle its reaction with Adobe/Workday/
  Atlassian/Intuit.
- **The outcome/content of Jensen Huang's Monday testimony** (still
  completely unknown) and **whether Tim Teter's Wednesday 2 December
  testimony occurred and what it covered.**
- **An official Senate Banking Committee witness list** for Thursday 3
  December's confirmed hearing, naming (or not) Huang and/or Under
  Secretary Kessler.
- **Whether Health Care's broad single-session weakness (HCA, Elevance,
  Stryker, Cardinal Health) persists into Wednesday or was a one-off.**
- **Dell's now-sixth-straight unexplained rally session** — does it extend
  to a seventh, accelerate further, or finally reverse/get a dated
  explanation? Workday's own second straight unexplained decline is a newer,
  related open thread worth the same scrutiny.
- **HP's own next move** — does Tuesday's near-flat session mark a
  stabilization, or does some version of the reversal continue?
- **Rubrik's post-earnings selloff** — does the cumulative approx. -27%
  two-session decline stabilize, extend, or reverse?
- **A dated driver for the approx. +4.9%/+4.1% WTI/Henry Hub jump** — the
  scraped Iran-related headline fragment remains unconfirmed.
- **Treasury par yields** — retry home.treasury.gov with a different
  parsing approach (e.g. hunting for a CSV/XML data-export endpoint) given
  edition 75's total failure to retrieve any data from the TextView page.
- **USD/JPY's newly-opened approx. 0.76% cross-vendor gap** — does it
  persist, widen, or resolve?
- **Independent corroboration (or refutation) of the single-sourced WSJ
  claim of an SEC civil probe into Nvidia's own disclosures** —
  uncorroborated through edition 75, a fifth straight edition checked with
  no change.
- **A US primary-source document extending the reciprocal-tariff IEEPA
  truce (EO 14358) past its 10 Nov 2026 expiry** — now sixteen straight
  editions of varied search angles with nothing found, despite very strong
  secondary corroboration of Bessent's own remarks.
- **The actual figure for weekly initial jobless claims, week ended 21 Nov
  2026** (still unretrievable after three editions of trying) — also check
  whether the week-ended-28-Nov figure has posted by now (expected due
  Thursday 3 December).
- **Banxico's next policy-decision date** — test the newly-refined approx.
  17 December 2026 lead (MNI) directly against banxico.org.mx.
- **Lutnick's 10 December Senate Banking testimony** — any official
  confirmation beyond CBS News reporting.
- **MBA mortgage applications** — still conflicting as of edition 75; low
  priority but worth a retry if easily reconciled.
- **Government funding status (H.R. 6500)** — the 11 December deadline is
  now very close (10 days as of edition 75); watch for any Senate floor
  action on the FY2027 bills.
- **A confirmed driver for LME copper's rebound** (cash +0.94%, 3-month
  +1.13%) — no confirmed driver found at edition 75 either, now a recurring
  no-driver-found pattern for this instrument.
- **Whether the CBOE feed's new User-Agent/Referer-header access pattern
  from edition 75 persists, or gives way to yet another (sixth) failure
  mode** — check `last_trade_time` on each series regardless.
Dates to hold on to (edition-to-session mapping: 73 published Mon 30 Nov,
covering Fri 27 Nov's half-day; 74 published Tue 1 Dec, covering Mon 30 Nov;
75 published Wed 2 Dec, covering Tue 1 Dec; 76 expected to cover Wed 2 Dec).
RBA next decision 7-8 Dec 2026; the Fed and BoC both meet 8-9/9 Dec 2026; SNB
10 Dec 2026; Riksbank approx. 16 Dec 2026; BoE and Norges Bank both 17 Dec
2026; the ECB and BoJ both meet 16-18 Dec 2026. **The December monthly
settled-facts audit is now COMPLETE (done at edition 75)** — the next one
falls on whichever edition covers the first NYSE session on or after 1
January 2027. The CFTC's next Commitment of Traders report (covering 1
December data) is confirmed for Friday 4 December 2026 via CFTC's own
release-schedule page — likely to fall inside a later edition's window than
76's.

## Edition log
Compact history for continuity — enough for the next edition to know the
last cutoff, avoid repeating items, and see any standing open threads. Older
editions are condensed; keep the most recent edition in full detail, the
prior one condensed to a medium paragraph, and fold editions further back
into the running mega-block once they've had their turn as the condensed
paragraph.

**Condense on a schedule, not on a whim. Once this spec exceeds 100,000
bytes, condense the log as part of that run** — the run is told the current
size in its prompt, and verification reports it afterwards either way.
Condensing means folding the OLDEST full-detail and medium entries further
back into the mega-block; it never means dropping a rule, a standing fact or
an open thread, which live outside the log and are not space to reclaim.

**Edition 74's carried-forward spec was 127,404 bytes, over the
100,000-byte threshold — this run (producing edition 75's spec) condenses
the log again.** This run folds edition 73 into the mega-block (now
genuinely "Editions 1-73"); edition 74's own full-detail entry is condensed
down to a medium paragraph; edition 75 is added in full detail. There is no
maximum size; condensing is housekeeping done by the run itself, not a
check to pass — there is no penalty for the file staying somewhat large if
the alternative is losing information.

**Editions 1–73 (condensed):** established the format (edition 1 baseline;
edition 2 revised weighting/sourcing; edition 3 fixed the ET-cutoff math);
corrected the Fed Chair premise to Kevin Warsh at edition 6 (re-verified
every edition since, now settled); tracked the Jackson Hole keynote (28 Aug,
hawkish) and the resulting rate-odds repricing through editions 10–18;
resolved the SPDR-sector-ETF-proxy and CBOE-feed sourcing techniques at
editions 10–11; corrected the FOMC decision date to Wednesday 16 Sept at
edition 18. Major single-name events across editions 1-21: Moderna's
melanoma-data spike/unwind, Nvidia's Q2 FY27 beat/Hugging Face acquisition,
Walmart/Advance Auto Parts/Deere earnings, the PayPal-Stripe deal collapse,
California SB 492 hitting utilities, an Iran/Hormuz escalation cycle
repeatedly driving oil, Lululemon's guidance-slash collapse, Canada's approx.
$27.6bn retaliatory tariffs, Apple's first Ternus-era product event, Oracle's
Q1 FY27 vol-crush beat, the Fed debate flipping from "hold vs. cut" to "hold
vs. hike" on hot core CPI, and Anthropic CEO Dario Amodei's AI-safety essay
driving a chip-selloff/cybersecurity rotation. **The Sept 15-16 FOMC meeting
and its aftermath (editions 21-23):** the Fed hiked 25bp to 3.75%-4.00%
unanimous 12-0; BoE held at 3.75% (6-3). Edition 24: approx. $7tn September
triple-witching, Xenon Pharmaceuticals -30.7%, Buffett stepped down as
Berkshire chairman, BoJ hiked to approx. 1.25%. Edition 25: chip rally to a
then-record Nasdaq. Edition 26: financials-led rotation, a Kitco-vs-USAGOLD
gold split (later resolved). Edition 27: risk-off on a 19-year 10-year yield
high. Edition 28: MGM -10.99% on a withdrawn take-private bid, Trump-Xi
summit extended the US-China trade truce. Edition 29: the US-China $30bn
tariff-cut agreement first reported. Edition 30: Iran Hormuz offer rejection
drove risk-off, Kodiak Sciences +177.96% (the movers-chart capping rule's
first case). Edition 31: DXY-vs-FX-crosses conflict resolved cleanly.
Edition 32: a volatile round-trip close, gold spot/futures split (later
converged). Edition 33: a hot ISM Prices Paid print, Nike missed FQ1
guidance (resolved edition 34); overflowed to 5 pages, five trim rounds.
Edition 34 (Mon 5 Oct): a badly-missed September jobs report drove a broad
risk-on rally; a fresh CFTC CoT report powered the first positioning chart.
Edition 35 (Tue 6 Oct): two same-day cash buyouts (PTC, RXO) drove the tape;
Nasdaq Composite record; September ISM Services PMI printed hot. Edition 36
(Wed 7 Oct): records extended on falling yields; fabricated AMD price
targets and an unverifiable WHO claim both rejected; Paramount Skydance/
Warner Bros. Discovery merger closed (SKYD); the 2-year Treasury hit a 33bp
gap (resolved ed.37); GBP/USD hit a three-way conflict (resolved ed.37).
Edition 37 (Thu 8 Oct): FOMC minutes showed unanimous 12-0 hike but only
"most" backing a further 2026 move; equities retreated on a bond selloff.
Edition 38 (Fri 9 Oct): a second straight decline but strong breadth;
Applied Digital's blowout drew a muted reaction, first non-GAAP/GAAP EPS
conflict logged; a primary-source breakthrough closed BoJ's last gap.
Edition 39 (Mon 12 Oct): SpaceX's approx. $8bn spectrum purchase rattled
telecom but equities shrugged it off, a record week; Goldman upgraded
Palantir; deliberate CSS retightening fixed a genuine 5-page overflow.
Edition 40 (Tue 13 Oct, Columbus Day): a value/growth split on memory-chip
weakness; oil's cleanest-ever dual-grade reconciliation later found to rest
on a revised base. Edition 41 (Wed 14 Oct): JPMorgan/Goldman/Wells Fargo/
Citigroup/UnitedHealth/J&amp;J all reported; JNJ's GAAP EPS collapsed to $0.09
on a one-time talc charge; Bumble's +56.58% surfaced (resolved ed.42: a
$1.3bn Ithaca Holdings buyout); first vendor-retroactive-revision trap hit
WTI/Brent/Henry Hub. Edition 42 (Thu 15 Oct): September CPI printed hot,
triggering the broadest risk-off session in weeks; CoreWeave/Oracle led
decliners on AI-infra-funding-stress; rate-path odds repriced sharply
hawkish. Edition 43 (Fri 16 Oct): a second straight blowout inflation print
(PPI) barely moved Fed odds; an overnight memory-chip rout reversed sharply
on Nvidia CEO Jensen Huang's CoreWeave defense; Ericsson's beat drove
+11.80%, the session's largest move. Edition 44 (Mon 19 Oct): equities fell
broadly Friday on renewed AI-infra doubts (Nasdaq -2.14%, worst week since
June); VIX complex spiked with both CBOE feed bugs appearing simultaneously;
a FreightWaves "+12%" J.B. Hunt headline was flatly wrong; CFTC CoT powered
the first grouped-bar positioning chart; first draft overflowed to 5 pages,
five trim rounds. Edition 45 (Tue 20 Oct): equities rebounded on narrow
breadth; biotech produced extremes (Silence Therapeutics +125.58%, EyePoint
-85.28%); the chart's first outlier-capping use surfaced a label-overlap
bug (fixed via asterisk+footnote); China's Q3 GDP release-date dispute
resolved. Edition 46 (Wed 21 Oct): a sharp rotation reversal (10 of 11
sectors green); Salesforce's $47.50/share Braze buyout (BRZE +51.70%),
Equifax (+11.33%, an unexplained-magnitude thread) and Hasbro (+11.20%) led
gainers; GM fell 6.84% despite a beat and buyback. Edition 47 (Thu 22 Oct):
equities extended a rally a second session; Netflix/AT&amp;T(-6.45%, disputed)/
United/Capital One/CME/Abbott/Danaher/Thermo Fisher/Elevance around
Tuesday-close/Wednesday-open, then Meta/Tesla/IBM/Texas Instruments after
Wednesday's close; New Mexico's Judge Mathew ruled Meta owes $25bn; USTR's
Greer statement closed the tariff-implementation sub-question; 5-page
overflow fixed from one duplicated paragraph. Edition 48 (Fri 23 Oct): a
tech-led rotation not a broad selloff, Meta -6.98% post-earnings; AP/Reuters
wire gap began; westmetall.com went down on an expired certificate (later
resolved transient). Edition 49 (Mon 26 Oct): a modest narrow risk-off
session, second straight no-wire edition. Edition 50 (Tue 27 Oct): a broad
risk-on reversal (8 of 11 sectors higher); Surgery Partners +47.62% and
Range Resources +17.66% on confirmed M&amp;A; BoJ's numeric rate, Riksbank's
rate and RBA's current rate all closed at once; the largest-yet Brent
vendor-revision trap hit ($116.72 vs. $111.70); the first genuine 5-page
overflow fixed via the new spillover mechanism. Edition 51 (Wed 28 Oct,
covering Tue 27 Oct, reconstructed by hand after the then-current
120,000-byte spec ceiling rejected and discarded the run's own update — the
ceiling has since been removed): a third straight up session on narrow
breadth; AP's recovered wire saying "most S&amp;P 500 stocks fell" even as the
index rose on a handful of megacaps; a dense pre-FOMC earnings morning
broke the beat/reaction logic repeatedly (Boeing -10.69% on a miss, JetBlue
+18.99% despite missing); Brent's Friday 23 Oct close became a three-way
split, still unresolved. Edition 52 (Thu 29 Oct, covering Wed 28 Oct FOMC
day): the Fed held at 3.75%-4.00% on a 10-2 hawkish dissent (Cook, Hammack);
the Bank of Canada delivered the bigger surprise with a genuine 25bp hike to
2.50%. Microsoft beat and rose, Alphabet's GAAP EPS fell on a one-time
mark-to-market loss, Fortinet beat-and-raised yet fell, Carvana's clean beat
was wrongly headlined a "miss" by Barron's (corrected). First draft spilled
onto page 4, fixed via the spillover rule. **Edition 53 (Fri 30 Oct,
covering Thu 29 Oct):** Q3 GDP (+3.4%) and September core PCE (+3.1% y/y)
both printed hot the same session the market largely shrugged off. Alphabet
lost approx. $500bn of market value in a single session (-12.64%); Amazon's
Q3 was a "double miss on the surface" masking real AWS/margin strength.
"Beat-and-raise guarantees nothing" produced its largest cases yet:
ServiceNow -26.95%, Intel -23.04% AH, Caterpillar -9.25%. A claimed Barclays
PayPal downgrade was investigated and found fabricated, dropped entirely.
First draft ran a genuine 6 pages; converged to 4 after a dozen rounds of
trimming/citation-merging, surfacing a new CSS multi-column pagination
lesson. Edition 54 (Mon 2 Nov, weekend-gap): a tech-led selloff (S&amp;P
-1.82%) on Intel's historic -28.58% collapse (worst day since 1974); BoJ
held at approx. 1.25%; China's October PMI slipped below 50; the November
monthly settled-facts audit completed cleanly across all ten central-bank
rows. Edition 55 (Tue 3 Nov): equities diverged on composition as crude
collapsed 7-11% on an Iran/US thaw signal; Apple fell on a soft margin
outlook; Marvell agreed to acquire Lumentum; BoJ's/SNB's next-meeting dates
resolved, ECB's rate complex promoted to SETTLED. Edition 56 (Wed 4 Nov): a
megacap/AI bounce; RBA's fifth 2026 hike (25bp to 4.85%, first-ever split
vote); AMD's Q3 beat drew a genuinely positive AH reaction. Edition 57 (Thu
5 Nov): the 3 November US midterm elections (Democrats won both chambers)
drove Dow +3.03% to 53,356.12; WTI -8.3%; Riksbank's surprise 25bp hike to
2.00%. Edition 58 (Fri 6 Nov): a full reversal on an AI-capex/data-center-
moratorium scare — S&amp;P -4.4%, zero of 11 sectors higher, VIX's sharpest
one-day increase on record; BoE hiked 25bp to 4.00% same session Banxico
reportedly cut to 6.25% (later primary-confirmed). Edition 59 (Mon 9 Nov): a
much-stronger-than-expected October jobs report (+165,000 vs. approx.
+65,000 consensus) snapped December hike odds back up; a fresh
vendor-revision trap hit WTI/gold/silver/COMEX copper. Edition 60 (Tue 10
Nov): an 11-of-11-sector relief rally on an Iran de-escalation oil crash;
Nvidia alone fell on a dramatic board-investigation claim excluded as
uncorroborated — overturned as TRUE the very next edition; first Annex-C
column-balance overflow symptom, fixed by trimming Annex C directly.
Edition 61 (Wed 11 Nov): October's hot CPI (no y/y figures published, a
2025-appropriations-lapse gap) firmed hike odds; Nvidia's board-investigation
story was independently re-verified and found TRUE. Edition 62 (Thu 12 Nov,
Veterans Day — equities open, Treasury/Fed closed): a broad CoreWeave-led
relief rally; CoreWeave's Q3 drove +24.71%; SEC EDGAR resolved the
SKYD/PSKY ticker-identity confusion; US midterm-election certification
clarified as having no single national step at all. **Edition 63** (Fri 13
Nov, covering Thu 12 Nov): NVIDIA's own 8-K confirmed **Jensen Huang's
resignation** as President/CEO/board member — the dominant story by a wide
margin; CFO Colette Kress became interim CEO, director Harvey C. Jones
became first-ever independent Board Chair; NVDA closed -4.34%. This
edition's own date line contained a weekday-name error, caught and
corrected at edition 64. Edition 64 (Mon 16 Nov, covering Fri 13 Nov,
weekend-gap): a sharp reversal of the week's rotation into Nvidia's chip-
sector rivals on profit-taking (AMD -8.75%, Broadcom -4.76%, no
company-specific news); October PPI mixed; first correction box since
edition 53. Edition 65 (Tue 17 Nov, covering Mon 16 Nov): the
post-Huang-resignation chip slide extended a third session ahead of
NVIDIA's own earnings; equities posted their worst session since 6 Nov; VIX
spiked powering a fresh CFTC positioning chart; Thanksgiving/Friday-half-day
promoted to SETTLED. Edition 66 (Wed 18 Nov, covering Tue 17 Nov): NVIDIA's
Q3 FY2027 beat crushed consensus but the AH reaction was disputed across
vendors; new Board Chair Harvey Jones said the board does not intend to
reinstate Huang; the regular session fell broadly; Home Depot's
beat-and-raise nonetheless fell. Edition 67 (Thu 19 Nov, covering Wed 18
Nov): NVIDIA's AH pop fully round-tripped; the chip-sector read-across rally
broadened (AMD and Broadcom's figures were originally published SWAPPED,
corrected at edition 68); FOMC minutes flagged AI-capex as an inflation
risk for the first time. Edition 68 (Fri 20 Nov, covering Thu 19 Nov):
Anthropic's (ANT) record-breaking Nasdaq debut ($81.3bn raised, the largest
IPO on record) was the dominant story against which the broader market sold
off sharply — equities posted a sixth straight loss and the stretch's worst
breadth; AMD fell on short-seller Hunterbrook's China/IEIT Entity-List
allegations; correction box used (second since edition 64) to fix edition
67's own AMD/Broadcom ticker swap. Edition 69 (Mon 23 Nov, covering Fri 20
Nov, weekend-gap): a severe, broad AI-sector capitulation put the S&amp;P and
Dow into correction territory (worst week since March 2020); the PHLX
Semiconductor Index fell 10.7% with no single catalyst; two new Nvidia
government-scrutiny threads surfaced; UMich final November sentiment rose
sharply to 51.5. **Edition 70** (Tue 24 Nov, covering Mon 23 Nov): Nvidia's
board reinstated Jensen Huang as President/CEO effective immediately,
reversing the board's own 17 Nov position — NVDA surged +31.59% to $165.19,
its best day since May 2003, powering this report's largest single-session
index reversal yet (S&amp;P +4.7%, Dow +3.0%, Nasdaq +6.5%, breadth flipping
from 1-of-11 to 9 of 11 sectors higher); the whole AI-capex complex rallied
in sympathy; December FOMC hike odds re-firmed to approx. 94% (Kalshi's
query bug was root-caused and fixed); needed three renders, 31/31 sources
clean. **Edition 71** (Wed 25 Nov, covering Tue 24 Nov): a broad reversal of
Monday's Huang-reinstatement rally in the AI-capex complex even as the Dow
closed above 50,000 for the first time and breadth stayed firm (9 of 11
sectors higher); Analog Devices plunged -17.37% on a beat with soft
guidance, an unresolved "no driver" instance at the time (resolved the
following edition); Anthropic closed below its IPO price for the first
time; CBOE's feed hit a new total-block failure mode (resolved as transient
the next edition); converged in two renders, 40/40 sources clean, the
largest source count logged to that point. **Edition 72** (Thu 26 Nov,
Thanksgiving holiday, covering Wed 25 Nov): a violent but short-lived
intraday AI-capex whipsaw (S&amp;P/Nasdaq down approx. 3-4% at the open, Nvidia
down approx. 7-8% intraday) mostly reversed into a calm close while the Dow
closed above 50,000 for the first time ever; ADI's prior-session mystery
plunge resolved (soft guidance, higher capex plan, three price-target
cuts); a four-name earnings cluster (HP, Dell, Workday, Deere) drew four
correlated positive reactions; Q3 GDP's second estimate revised up sharply
to +4.3%; December hike odds' apparent Kalshi/Polymarket-only scatter later
proved a process gap, not a real reversal; no third chart; converged in one
render, 28/28 sources clean. **Edition 73** (Mon 30 Nov, covering Fri 27
Nov's half-day session, spanning the Thanksgiving closure and weekend): a
broad, unanimous post-holiday rally (all 11 sector ETFs higher; S&amp;P +1.60%
to 7,297.49, Nasdaq +2.31% to 24,129.50, Dow +1.18% to 50,774.94, a second
straight close above 50,000) alongside a record $13.1bn Black Friday
online-spending day; the AI-capex complex reaccelerated across the board
with Nvidia itself the group's laggard (+0.80%); HP and Dell both extended
unexplained post-earnings rallies a third and fourth straight session
respectively; SanDisk (+15.96%) was the session's largest mover,
independently re-verified; December FOMC hike odds resolved cleanly to
approx. 94% (DeFi Rate), confirming edition 72's scattered reading had been
a process gap; the US-side tariff-truce document remained unfound for a
14th straight edition; CBOE's feed hit a third, distinct failure mode (a
CloudFront-layer 403); LME copper rebounded sharply (+5.20% cash) with no
confirmed driver; Treasury yields rose broadly (+8-9bp), reversing
Wednesday's bull-flattening. No third chart used. Needed three renders (a
genuine page-4 spillover, then the edition-60 Annex-C symptom, fixed by
trimming Annex C's own citation text); 25/25 sources clean after two quick
fixes.

**Edition 74 (condensed)** — Tuesday 1 Dec 2026, covering Monday 30 Nov
2026's full session: a narrower-breadth advance (5 of 11 sectors,
Communication Services leading) as the AI-capex complex (NVDA, MU, AMD,
INTC, SMCI, AMAT, BE, GLW, AVGO) rallied a second straight day with Bloom
Energy's +18.03% (an unconfirmed SpaceX/Starbase permit report alongside a
separately confirmed Quanta supply deal) the session's largest move and
Anthropic +15.86% on a safety-driven pretraining delay plus MSCI inclusion
even as the same CEO's remarks on AI-enterprise-software displacement hit
Salesforce/ServiceNow; HP's three-session rally reversed outright while
Dell extended its own unexplained rally to a fifth session; December FOMC
hike odds firmed to approx. 95%; a Thanksgiving-delayed CFTC report
(retrieved via a new Socrata-API workaround after Cloudflare blocked the
standard page) showed asset managers near-record net long S&amp;P 500
futures. Needed an unusually high six renders — Annex-C trimming alone,
sufficient at 65/70/73, was NOT enough this time; only cutting the built
third chart (CFTC positioning) entirely converged it to 4 pages, the first
time Annex-text trimming alone proved insufficient. 29/29 sources clean on
the first check.

**Edition 75 (most recent — full detail)** — Wednesday 2 December 2026,
covering Tuesday 1 December 2026's full session (research window Mon 30 Nov
2026 20:00 ET through Tue 1 Dec 2026 20:21 ET, the window's one NYSE
session). **This edition triggered the December monthly settled-facts
audit — completed cleanly, see the dedicated note under Standing Facts.**

**The dominant story was macro-political rather than earnings-driven:
President Trump said he is "seriously" weighing a US government equity
stake in Nvidia**, echoing the government's own approx. 9.9% stake in Intel
— independently corroborated across Forbes, Benzinga, Townhall and Motley
Fool. NVDA rose as much as 4% premarket per Forbes before closing a more
modest +2.70% to $156.67; Treasury Secretary Bessent was separately
reported pushing back against the idea. The headline lifted the broader
AI-infrastructure complex in sympathy for a third straight session: all
nine tracked names (NVDA, MU, AMD, INTC, SMCI, AMAT, BE, GLW, AVGO) closed
higher, each individually verified — Bloom Energy led again (+18.09%, still
resting solely on an unconfirmed SpaceX/Starbase fuel-cell permit report,
now a second approx. +18% session with no new news either way), followed
by Corning (+8.81%), AMD (+8.40%) and a sharply-reversing Super Micro
(+7.76%, Monday's own laggard).

Per AP's wire (via wtop.com mirror): the S&amp;P 500 rose 59.47 points
(+0.81%) to 7,404.20, the Nasdaq Composite added 320.84 points (+1.31%) to
24,800.05, the Dow gained 111.60 points (+0.22%) to 50,935.33, and the
Russell 2000 added 14.80 points (+0.54%) to 2,766.06 — a secondary outlet
(Business Upturn) read the S&amp;P/Nasdaq approx. 0.03 percentage points
higher, a rounding-level disagreement disclosed rather than reconciled.
Breadth narrowed in composition even as the rally continued: 6 of 11 SPDR
sector ETFs closed higher (up marginally from Monday's 5 of 11), Technology
(+2.28%) retaking leadership from Monday's Communication Services, while
Health Care (-1.37%) was the session's worst performer on broad declines in
HCA, Elevance, Stryker and Cardinal Health, with no sector-wide driver
identified.

**Rubrik's post-earnings selloff deepened to -13.60% in the regular
session** — on top of Monday's -15.21% after-hours drop, a cumulative
approx. -27% — despite a clean Q3 FY2027 beat (revenue $461.5m +32% y/y,
non-GAAP EPS $0.27), on Q4 revenue guidance below Q3's own level; figures
corroborated across six secondary sources, a direct SEC EDGAR lookup did
not locate the filing. **HP and Dell's divergent unexplained post-earnings
patterns continued**: HP was roughly flat (-0.39%) after Monday's reversal,
while Dell extended its own unexplained rally to a SIXTH straight session
(+7.49%), accelerating rather than fading, still with no company-specific
catalyst found. Anthropic decelerated sharply (+4.05% after Monday's
+15.86%); the Monday AI-displacement-driven Salesforce/ServiceNow selloff
did not continue (both roughly flat-to-higher), though Adobe and Workday
both independently confirmed a second straight day of decline. Zero
verifiable analyst actions were found on NVDA/AMD/AVGO/MU, an 18th straight
dry spell.

**The December monthly settled-facts audit re-confirmed all ten
central-bank policy rows directly against primary sources, with no
contradictions** — two sourcing refinements only (BoJ's latest decision was
a HOLD not a hike, 29-30 Oct, 8-1 vote; Norges Bank's own committee-decision
date is 23 Sept, one day ahead of the press release previously cited).
Banxico's next-decision date remains unconfirmed via its own site for a
17th straight edition, but a new secondary lead (MNI) now places it at
approx. 17 December 2026, more internally coherent than the
previously-isolated 11 Feb 2027 figure. December FOMC hike odds held near
94% (DeFi Rate); the ISM Manufacturing PMI (Nov, released Tuesday) printed
55.4 against a sourced consensus of 55.0 — the first edition to obtain one
for this release. On Nvidia governance: whether Huang's Monday testimony
occurred could not be confirmed; a Senate Banking hearing was confirmed
directly for Thursday 3 December, but no witness list has been published;
the WSJ's SEC-probe claim remains uncorroborated for a fifth straight
edition.

**Commodities posted the session's largest moves in oil and gas**: WTI
jumped approx. +4.9% (Yahoo basis; Investing.com's own WTI page 404'd all
session) and Henry Hub rose approx. +4.1% on both vendors, with the driver
(a scraped, unconfirmed Iran-related headline) not independently dated.
Brent remained the stickiest instrument, with Investing.com's own
historical table and live quote disagreeing by approx. 2.7% intraday even
as the historical close converged with Yahoo's — no Brent percentage was
asserted this edition given the unresolved base-level mismatch. LME copper
rebounded (+0.94% cash, +1.13% 3-month) with no confirmed driver. USD/JPY
broke a three-edition clean cross-vendor streak, opening a new approx.
0.76% gap. **Treasury par yields for Tuesday could not be verified by any
method** — a new, more severe failure than edition 74's successful same-page
fetch, with home.treasury.gov's TextView page returning no parseable
content and FRED not yet posting a 1 December observation by cutoff.

The VIX complex compressed sharply (VIX -12.30% to 19.26, flipping the term
structure from backwardation to a normal contango), cleared via a FIFTH
distinct CBOE-feed access pattern (User-Agent + Referer headers). CFTC's
own Socrata API showed no data newer than the already-reported 24 November
report; the next report (1 December data) is confirmed via CFTC's own
release-schedule page for Friday 4 December, outside this edition's window
— no third chart was built.

Needed three renders to converge to 4 pages — a return to the typical range
after edition 74's six-render outlier. The overflow this time was traced to
Annex B's own two-column balance (not Annex C's citations, which were
trimmed first per the established fix but did not move the break point at
all) — trimming Annex B from 18 to 15 items, tightening prose across
sections 2-5, and cutting two redundant Annex A items converged it. 35/35
sources clean after one quick fix (an initially-unused Annex C entry,
immediately cited). Zero stray tildes, zero `</td><sup` instances.
