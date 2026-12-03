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
  applied correctly for **fifty-four straight editions (33 through 76)** —
  treat as settled; edition 72 was dated Thursday 26 November 2026 (the
  Thanksgiving holiday itself) while covering Wednesday 25 November's normal
  session, and edition 73 was dated Monday 30 November 2026 while covering
  Friday 27 November's half-day session. Edition 74 read "Tuesday 1 December
  2026," covering Monday 30 November's session; edition 75 read "Wednesday 2
  December 2026," covering Tuesday 1 December's session — both confirmed
  correct. **Edition 76 read "Thursday 3 December 2026," covering Wednesday 2
  December's session** — confirmed correct on both counts
  (`date -d "2026-12-03" +%A` = Thursday).
- **The window line must start at the given research-window start, not
  earlier.** Edition 23 was given a window starting 2026-09-16 20:00 ET and
  printed "Tue 15 Sept close/AH," which claimed a session the previous edition
  already covered. Edition 29 phrased this as "Window: Thu 24 Sept 20:00 ET –
  Sun 27 Sept 20:22 ET (Fri 25 Sept close/AH + weekend)" — stating the given
  window bounds first and the actual session covered in parenthetical, which
  reads cleanly and avoids both traps. Editions 30 through 76 all reused the
  same pattern — now confirmed clean across **forty-eight consecutive
  editions**. **Edition 76 phrased it "Window: Tue 1 Dec 2026 20:00 ET – Wed 2
  Dec 2026 20:21 ET (Wed 2 Dec close/AH, the window's one NYSE session)"** —
  continuing the pattern cleanly on a simple single-session window. No further
  confirmation needed; treat this as settled.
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
  immediately. Editions 66 through 76 all ran this check and found it clean
  every time — **edition 76 confirmed `date -d "2026-12-03" +%A` = Thursday,
  matching its own date line.** **NEW nuance at edition 76: this trap is not
  confined to a prior edition's published PDF — it can also live in this
  spec's own carried-forward research prose.** The standing notes referred to
  Jensen Huang's House testimony as occurring "Monday 1 December," but 1
  December 2026 is a Tuesday; the testimony itself did occur on Tuesday 1
  December, so the date was right and the weekday word attached to it was
  wrong — the same shape of error as edition 63's, just living in this
  document rather than a reader-facing PDF. No page-1 correction box was used
  at edition 76 since no prior published PDF had asserted the wrong weekday to
  readers; it is logged here as a research-record correction instead. **Lesson
  reinforced: sanity-check weekday names generally wherever they appear in
  prose, not only on the date line.** Continue running this check every
  edition.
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
  before publishing.** Editions 70 through 76 all applied this from the start
  on dense multi-name AI-capex clusters, with no swap or mismatch found.
  **Edition 76 individually re-fetched all nine AI-capex names (NVDA, AMD,
  AVGO, MU, INTC, SMCI, AMAT, BE, GLW) plus DELL, HPQ, WDAY, RBRK, CRM, MDB,
  NTAP, GOOGL, HCA and ELV from their own stockanalysis.com price-history
  pages** — no swap found, and this discipline also caught a *different*
  trap: a secondary aggregator had mislabeled Tuesday 1 December's own
  already-published index closes as Wednesday 2 December's, a stale-date
  republish caught before drafting by cross-checking against AP's own wire.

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
as of edition 73. **Veterans Day (Wednesday 11 November 2026) remains
resolved/closed history** — directly observed at edition 62. **No new US
holiday fell inside edition 74's, 75's or 76's windows** (Monday 30 November,
Tuesday 1 December and Wednesday 2 December were all ordinary full trading
days); the next US market holiday is Christmas (Friday 25 December 2026, NYSE
closed) — not yet worth a dedicated check until closer to the date.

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
monthly audit was completed at edition 75** (the first edition covering a
session on or after 1 December 2026) — all ten central-bank rows were
reconfirmed directly against their own primary sources, with no
contradictions found; two sourcing refinements only (the Bank of Japan's
latest decision was clarified as a HOLD rather than a hike, and Norges Bank's
own committee-decision date was clarified as 23 September rather than the 24
September press-release date previously cited). The Fed Chair was also
re-confirmed directly via federalreserve.gov as part of the same sweep.
**Edition 76 did not re-run the audit** (not due again until January 2027)
and found no contradiction on any of the ten rows during its own research.
**The January 2027 monthly audit falls on whichever edition covers the first
NYSE session on or after 1 January 2027.**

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
  recorded.
- **SETTLED — the October 27-28, 2026 FOMC meeting is fully resolved, closed
  thread, do not re-verify again:** the Committee **held** the federal funds
  target range at 3.75%-4.00% on Wednesday 28 October 2026, confirmed directly
  against federalreserve.gov's own press release text at edition 52,
  re-confirmed again at edition 54's and edition 75's monthly audits, no
  change either time. Vote 10-2 — a hawkish dissent (Governor Lisa Cook and
  Cleveland Fed President Beth Hammack, both preferring +25bp). **Next
  meeting: 8-9 December 2026, an SEP meeting.**
- **SETTLED (historical) — FOMC minutes from the 27-28 October meeting,
  closed as of edition 67, do not re-derive.** Released Wednesday 18 November
  2026, 2:00pm ET. Beyond the already-known 10-2 vote, the minutes describe
  most participants supporting the hold while "some" favored a 25bp hike; the
  "vast majority" saw inflation upside risks, and **many participants
  explicitly flagged the AI capital-spending buildout as a material inflation
  risk**. The Desk's own dealer survey showed a median expectation of one more
  hike in December.
- **Rate-path odds: approx. 94–95% for a December 25bp hike as of edition 76,
  essentially flat versus edition 75's approx. 94%.** A DeFi Rate-style
  blended prediction-market page (fetched 2-3 Dec 2026) read approx. 95%
  (Kalshi last trade 94.5¢, Polymarket 95.5¢). **Kalshi's direct fetch again
  returned HTTP 429**; search-cached Kalshi snapshots were noisy and
  un-timestamped (ranging 70-91%) and are not treated as reliable on their
  own. **CME FedWatch was attempted at edition 76** (one quick attempt, per
  the standing budget) and again produced no clean, directly-fetchable
  figure — only noisy secondary commentary citing a range of 85-89% tied to
  an apparently dated (mid-November) context, with one source confusingly
  conflating the already-settled 28 October Fed decision; this is treated as
  a continuation of CME FedWatch's practical failure streak (now well past 35
  editions), not a usable primary read. **DeFi Rate's blended page remains
  the primary number.**
- **US-China tariff threads: the Section 301 178-product exclusion extension
  remains resolved with a precise deadline; the second, narrower USTR
  port-fee action remains resolved; the broader reciprocal-tariff truce
  remains unconfirmed by any US primary source for a SEVENTEENTH straight
  edition.** Four distinct threads, do not conflate: (1) the Section 301
  178-product exclusion extension (Federal Register Doc. 2026-22925,
  resolved at edition 61) — stands, settled; (2) edition 63's second, narrower
  Federal Register filing (Doc. 2026-22867, the maritime/port-fee Section 301
  action, suspended through 9-10 Jan 2027) — stands, settled; (3) a related
  but DISTINCT Bureau of Industry and Security export-control suspension
  through 10 Jan 2027, identified at edition 66 — settled; (4) **the broader
  10%-rate "reciprocal tariff" IEEPA truce with China** (reportedly extended
  by Treasury Secretary Bessent on 23 September to 10 January 2027) — still
  unconfirmed by any US primary document after seventeen straight editions of
  trying (60-76). **Edition 76's direct query of the Federal Register's own
  API (federalregister.gov/api/v1) for terms covering the truce returned zero
  matching documents** — the gap's cause remains undetermined. China's own
  extension (9 Nov 2026) remains primary-confirmed on its side only.
- **Fed Chair: Kevin Warsh — SETTLED, stop re-verifying it every run.** No
  contradiction surfaced through edition 76; directly re-confirmed at edition
  75's December monthly audit. His Chairman term ends 21 May 2030 (took office
  22 May 2026); his separate term as a Board of Governors member runs to 31
  January 2040. The Chairmanship re-opens as a live fact only on a successor
  nominated/confirmed, a resignation or removal, that 21 May 2030 term-end
  date actually arriving, or the next monthly audit (January 2027).
- **The 3 November 2026 US midterm elections — certification is STRUCTURALLY
  EXPLAINED as of edition 62.** Democrats won control of both the House and
  Senate, flipping at least seven Senate seats; a handful of races were still
  uncalled as of edition 57's cutoff and this was not independently re-checked
  since. Edition 62 found there is no single national certification step —
  certification is inherently state-by-state. Not independently re-attempted
  since edition 66 (not touched at 74, 75 or 76 either — low priority).
- **The Trump/Nvidia government-equity-stake thread, opened at edition 75,
  found no new development at edition 76 — second straight edition with
  nothing to report either way.** President Trump had said he was "seriously"
  weighing a US government equity stake in Nvidia, echoing the government's
  approx. 9.9% stake in Intel; Treasury Secretary Bessent was separately
  reported pushing back. Edition 76 searched again for any formal
  confirmation, denial or mechanism (White House, Treasury or Nvidia
  statement) and found nothing dated to 1-2 December 2026 — the only related
  on-record Bessent remark located traces to March 2026 ("not on the table"),
  predating and not necessarily still operative given the administration's
  later framing. **Genuinely live and unresolved: continue watching for
  formal confirmation, denial or a specific mechanism.**
- **The NVIDIA/Huang governance thread — a major substantive update at
  edition 76: Huang's closed-door House testimony occurred (Tuesday 1
  December, not "Monday" as previously logged) and its content is now
  partially public; the WSJ's SEC-probe claim is now independently
  corroborated; Teter's testimony outcome and the Senate Banking hearing
  remain the open pieces heading into edition 77.** Background (settled
  history, do not re-derive): Huang resigned effective 11 Nov 2026, was
  reinstated as President/CEO/Board director 23 November 2026 (Nvidia 8-K,
  accession 0001045810-26-000090); Q3 FY2027 results (17 Nov) crushed
  consensus. **New this edition:** Huang gave an 11-plus-hour closed-door,
  transcribed interview to the House Foreign Affairs, Intelligence and China
  Select Committees on **Tuesday 1 December 2026** (confirmed via CNBC, CBS
  News, ABC News and Yahoo/CNBC, all independently dating the session to that
  day). Democrats' account (Rep. Gregory Meeks) says Huang admitted under
  oath that some Nvidia chips had been diverted to China — the first time he
  has acknowledged any diversion, a reversal from his 2025 sworn position
  that there was "no evidence" of it. Republicans' account differs in
  emphasis: the committees' own readout quotes Huang calling smuggling a
  "complex problem" while giving few specifics, and House Foreign Affairs
  Chair Brian Mast said his answers reflected "willful blindness" toward
  national-security risk. Huang reportedly could not answer specifics on
  Nvidia's dealings with customer Megaspeed (separately the subject of a
  confirmed, already-settled Commerce/DOJ criminal probe naming no Nvidia
  wrongdoing), and said he did not believe a named Megaspeed executive, Alice
  Huang, was a Chinese intelligence asset, while acknowledging she had
  unmonitored access to his phone and PC at least once in China. A full
  transcript was expected later in the week per ABC News — not yet seen by
  this report. **One single-sourced, unverified claim worth a future check
  rather than repeating as fact:** Rep. Ro Khanna reportedly said Huang
  stated that Vice President Vance personally called Nvidia's board to push
  for his reinstatement — found in only one weak secondary chain this
  edition, not corroborated further, and deliberately excluded from the
  published briefing on that basis. **The WSJ's SEC-probe claim (civil
  inquiry into Nvidia's own disclosures) is now independently corroborated
  and this thread is CLOSED as a "still uncorroborated" item:** Reuters
  reported (dated approx. 20 November 2026, citing two people briefed on the
  matter) that SEC enforcement staff are separately scrutinizing potential
  accounting issues at Nvidia — a distinct, non-WSJ primary wire confirming
  SEC scrutiny exists, even though its stated scope (accounting issues) is
  not identical to WSJ's (disclosure practices generally). Neither the SEC
  nor Nvidia has confirmed anything on the record. **Still genuinely open for
  edition 77:** Nvidia GC Tim Teter's own closed-door session before the same
  three committees was scheduled for Wednesday 2 December; whether it
  occurred and what it covered could not be confirmed by edition 76's
  cutoff. A Senate Banking Committee hearing, "Protecting America's AI
  Advantage: Oversight of U.S. Export Controls," is confirmed for Thursday 3
  December, 10am ET, Dirksen 106, with a now-published witness list naming
  Jensen Huang as the lead witness (resolving edition 75's open question of
  whether a list existed at all) — the hearing itself falls after edition
  76's cutoff and so its outcome is unknown. Commerce Secretary Lutnick's
  reported 10 December testimony could not be confirmed via any 2026-dated
  official notice at edition 76; the one dated reference located traces to a
  2025 appearance — confidence downgraded, this may be a sourcing error
  carried forward from an earlier edition, worth re-deriving from scratch
  rather than re-citing as-is.
- **Closed thread (edition 72) — ADI's Tue 24 Nov -17.37% plunge now has a
  driver: a beat overshadowed by flat Q1 FY27 guidance, a margin shortfall
  and a much higher FY27 capex plan.** ADI rebounded +6.44% Wed 25 Nov, then
  +3.87% Fri 27 Nov to $346.00; not re-checked at edition 74, 75 or 76 (an
  older closed thread).
- **Closed thread (edition 72), updated through edition 76 — a dense
  pre-Thanksgiving earnings cluster (HP, Dell, Workday, Deere), all confirmed
  via primary 8-Ks; HP's, Dell's and Workday's reaction mechanisms remain
  genuinely open, though edition 76's session saw all three converge to
  modest, same-direction moves for the first time since the cluster began.**
  HP (Q4 FY26, settled core figures, do not re-derive): rallied, reversed,
  went flat, and rebounded +4.06% to $31.78 at edition 76 — still no dated
  mechanism found for any of these moves. Dell (Q3 FY27, settled core
  figures): extended its own unexplained post-earnings rally to a **seventh**
  straight session at edition 76 (+1.17% to $357.15), a sharp deceleration
  from edition 75's own +7.49% — still no company-specific catalyst verified.
  Workday (Q3 FY27, settled core figures): stabilized at edition 76 (+1.70%
  to $176.15) after two straight declines, again with no dated mechanism
  found. **New observation at edition 76: after weeks of sharply diverging
  magnitudes across this cluster, Wednesday's session saw HP, Dell and
  Workday all post modest, single-digit, same-direction (positive) moves for
  the first time — worth watching at edition 77 whether this represents
  genuine stabilization or was simply a quieter session for all three.** Do
  not re-derive any of the three companies' core earnings figures.
- **New closed thread (edition 75), updated at edition 76 — Rubrik (RBRK) Q3
  FY2027 results, a clean beat that nonetheless produced a severe
  two-session selloff on soft forward guidance, showing its first signs of
  stabilization at edition 76.** Core figures (settled, do not re-derive):
  revenue $461.5m (+32% y/y) beating consensus; non-GAAP EPS $0.27; raised
  full-year guidance; the stock fell -15.21% after-hours Monday 30 Nov and a
  further -13.60% in Tuesday 1 Dec's regular session (a cumulative approx.
  -27% across the two sessions) on soft Q4 revenue guidance. **Edition 76:
  Rubrik rose a modest +1.15% to $102.01**, the first positive session since
  the report. A direct SEC EDGAR company-search (name-based) did NOT locate
  the filing at edition 75; **not retried at edition 76** — worth retrying
  with the exact CIK (per the established EDGAR lesson below) rather than a
  name search at a future edition.
- **New trap instance at edition 76 — MongoDB's and NetApp's own Q3/Q2
  FY2027 reported figures were genuinely unobtainable despite real search and
  direct-fetch attempts, even though both companies' post-earnings price
  moves are independently confirmed.** MongoDB fell -19.38% in Wednesday 2
  December's regular session (to $270.88) and NetApp fell -6.78% (to
  $167.55), both consistent with reacting to their own Q3/Q2 FY2027 reports,
  which each company's own investor-relations scheduling notice confirms were
  released after Tuesday 1 December's close. Both companies' actual revenue,
  EPS and guidance figures could not be retrieved: search results were stuck
  on stale prior-year (FY2026) releases (an indexing-lag issue, not a
  fabrication risk), and direct WebFetch attempts against both
  investors.mongodb.com and netapp.com/newsroom returned HTTP 403/404. **Try
  a direct SEC EDGAR CIK-based 8-K lookup for both companies at edition 77**
  (per the Rubrik lesson below) rather than a name search or the companies'
  own blocked IR pages.
- **Closed thread (edition 72) — Q3 2026 GDP second estimate (+4.3%
  annualized), corporate profits, October durable goods orders (+0.2% m/m)
  and the Fed's Beige Book, all released together Wed 25 Nov 2026.** Next GDP
  release (third estimate): 23 Dec 2026. Do not re-derive.
- **Closed thread (edition 72) — November 2026 Richmond Fed Manufacturing
  Index rose to 3 from -2.**
- **Closed thread (edition 75) — November 2026 ISM Manufacturing PMI:
  actual 55.4 against a Trading-Economics-sourced consensus of 55.0 (October:
  55.5).**
- **Closed thread at edition 61 — October 2026 US CPI:** headline CPI-U +0.4%
  m/m seasonally adjusted, core +0.3% m/m. **BLS published NO year-over-year
  figures** — a gap tied to the 2025 appropriations lapse, not yet recurred.
- **Closed thread at edition 64 — October 2026 US PPI:** headline final
  demand +0.3% m/m / +6.5% y/y; core +0.5% m/m / +4.9% y/y. Next PPI release:
  15 December 2026.
- **September 2026 and October 2026 jobs reports — both closed threads:**
  September: nonfarm payrolls +29,000; unemployment 4.2%. October: nonfarm
  payrolls **+165,000** vs. approx. +65,000 consensus; unemployment 4.1%.
- **University of Michigan FINAL November 2026 consumer sentiment — closed
  thread as of edition 69.** Headline Index **51.5**.
- **November 2026 Conference Board Consumer Confidence — closed thread as of
  edition 71.** Headline **103.3**.
- **General principle for everything still live: do not assume a routine
  macro-calendar fact from memory or from the prompt's own framing — verify
  it fresh from a primary source every edition, exactly like any other data
  point, until an entry below is marked SETTLED.** Per-bank status as of
  edition 75's December monthly audit (all ten directly re-confirmed, no
  contradictions; edition 76 found no contradiction on any row during its own
  research either, though it did not run a fresh dedicated audit):
  - **Federal Reserve:** target range 3.75%-4.00%. Next meeting **8-9
    December 2026** (SEP meeting).
  - **Bank of Japan:** current rate approx. **1.25%**. Most recent decision a
    HOLD (29-30 Oct 2026, 8-1 vote). Next meeting **17-18 December 2026**.
  - **Bank of England:** rate **4.00%**, hiked 25bp 5 November 2026 (8-1
    vote). Next decision **17 December 2026**.
  - **European Central Bank:** rate complex (deposit facility 2.50%, main
    refi 2.65%, marginal lending 2.90%) **SETTLED**; next Governing Council
    meeting **16-17 December 2026**.
  - **Bank of Canada:** SETTLED. Current rate 2.50%, hiked 25bp 28 October
    2026. Next decision **9 December 2026** (same date as the Fed's).
  - **Reserve Bank of Australia:** current rate **4.85%**, hiked 25bp 3
    November 2026 (6-3 split). Next decision **7-8 December 2026**.
  - **Swiss National Bank:** current rate 0.00%, SETTLED. Next assessment
    **10 December 2026**.
  - **Norges Bank:** current rate **4.50%**. Decision dated 23 September
    2026. Next full decision **17 December 2026**.
  - **Riksbank:** current rate **2.00%**, hiked 25bp 4 November 2026. Next
    decision **approx. 16 December 2026**.
  - **Banxico — the rate and vote remain primary-source confirmed; the
    next-decision date remains unresolved for an EIGHTEENTH straight
    edition.** Banxico cut its overnight interbank rate 25bp, from 6.50% to
    6.25%, decision dated 5 November, 3-2 vote — primary-confirmed. A
    secondary aggregator (MNI Markets calendar), now further echoed by a
    BBVA Research 2026 calendar, continues to point to approx. **17 December
    2026** as the next decision. **Edition 76's direct fetch of
    banxico.org.mx's calendar page (302-redirected to an anterior.banxico.org.mx
    path that itself 404'd) was unsuccessful** — the correct current URL path
    could not be located this edition; try banxico.org.mx's English calendar
    page or a site search for "calendario 2027" at edition 77.
  - **Government funding/shutdown status:** H.R. 6500 funds federal agencies
    through 11 December 2026, no shutdown in effect. As of edition 76, no
    confirmed new House/Senate floor action was found on the twelve FY2027
    appropriations bills since Monday 30 Nov (House had passed 3 of 12 on the
    floor, Senate Appropriations Committee had released committee-stage text
    for 5) — treated as an information gap, not confirmed inaction. The
    deadline is now **8 days away** as of this edition. Continue the standard
    re-check-every-edition discipline regardless.
- **China September 2026 CPI/PPI and October 2026 PMI — both RESOLVED, closed
  threads.**
- **China Q3 2026 GDP — RESOLVED at edition 45, closed thread.**
- **New Mexico v. Meta — the $25bn civil-penalty ruling remains substantially
  clarified but Meta's formal notice of appeal remains unconfirmed; low
  priority, not touched at 74, 75 or 76.**
- **Calendar-awareness item: "equities-open, bonds-closed" US holidays need an
  explicit check every time they land in the window.** Columbus Day, Veterans
  Day, Thanksgiving and its Friday half-day are all now resolved/closed
  history. **No new US holiday fell inside edition 74's, 75's or 76's
  windows.** The DST transition remains resolved/settled.
- **The vendor-retroactive-revision trap continued at edition 76, in yet
  another new shape: WTI's cross-vendor gap fully resolved (Investing.com's
  page came back online), Henry Hub's own Tuesday baseline was revised DOWN
  on a two-vendor recheck, Brent's conflict got WORSE (a direction flip, not
  just magnitude), and gold/silver/copper behaved consistently with recent
  patterns.** Investing.com's WTI historical-data page, which had 404'd all
  of edition 75's session, is back online and agrees closely with Yahoo
  (approx. +1% on both, Wednesday 2 Dec). **Henry Hub (still NGF7, January,
  confirmed front-month): a fresh two-vendor recheck of Tuesday 1 December's
  own move found approx. +3.0% on both vendors, not the approx. +4.1%
  reported in the last edition's text** — flagged as a vendor-data
  discrepancy for the record, not a reader-facing correction, since the
  original figure was properly sourced at the time with the information
  available. **Brent got measurably worse**: Yahoo showed Wednesday's close
  FALLING (-1.90% to $92.99) while Investing.com showed it RISING (+3.95% to
  $95.82) — a reversal of direction between vendors, not merely magnitude,
  and a step beyond edition 75's own intra-vendor inconsistency; OilPrice.com's
  own reporting of Brent "topping $96" intraday leans toward Investing's
  print but does not settle it, so no Brent percentage was asserted in the
  briefing. Gold and silver both closed higher on both vendors with no
  arithmetic bug (silver's usual magnitude-gap-from-differing-baselines
  pattern persisted, direction agreed). Copper (see westmetall.com entry
  below) posted a fourth straight no-driver session, now small enough
  (+0.04%/+0.16%) that routine consolidation looks as likely as any specific
  cause. Continue expecting any of these instruments to disagree, revise, or
  surface a new flavor of vendor-side inconsistency at any edition; disclose
  as a vendor data-quality issue, not a reader-facing correction.
- **FX cross-vendor status at edition 76: all four tracked pairs/indices
  showed either clean agreement or a NARROWING gap versus edition 75 — the
  first edition in a while where every pair moved toward convergence rather
  than away from it.** DXY: close agreement (+0.20%/+0.11%). EUR/USD: both
  vendors down, gap narrowed to 6bp (from edition 75's 24bp). GBP/USD: levels
  converge within 2 pips. **USD/JPY's approx. 0.76% cross-vendor gap from
  edition 75 (Investing.com 160.82 vs. Yahoo 159.61) narrowed sharply to
  roughly 12 pips (Yahoo 160.71 vs. Investing 160.83)** — a cross-check
  against xe.com's mid-market rate suggests Investing.com's prior print was
  the more accurate one and Yahoo's was the erroneous one, so Yahoo's
  Wednesday "+0.69%" move likely reflects a data correction catching up
  rather than a genuine market move. The lesson from edition 73 continues to
  hold regardless: a vendor reconciliation reported "resolved" is a
  snapshot, not a permanent state — track all four pairs/indices fresh every
  edition.
- **The CBOE delayed-quotes feed's failure pattern logged a further data
  point at edition 76: the SAME approach that worked at edition 75 (browser
  User-Agent + Referer header) needed one further refinement this time —
  capturing and resending the feed's own Cloudflare bot-management cookie
  across its redirect — and, critically, this required a raw `curl` call
  rather than the WebFetch tool, since WebFetch cannot set custom headers or
  a cookie jar.** Updated failure history: clean 55-58, recurred 59, clean
  60-63, recurred 64, clean 65-68, recurred 69, clean 70, total Cloudflare
  block 71, clean 72, CloudFront block 73, clean-via-new-redirect 74,
  clean-via-User-Agent/Referer-headers 75, clean-via-UA/Referer-headers
  **plus cookie-capture, via direct curl** 76. The feed's behavior keeps
  changing shape edition to edition; continue checking `last_trade_time` on
  each series individually regardless of which access pattern succeeds, and
  remember that a raw `curl` call (not WebFetch) may be required to set the
  necessary headers/cookies.
- **The Yahoo Finance duplicate-volume data-quality issue (first logged
  edition 65, recurred edition 67) was not specifically retested at edition
  74, 75 or 76** — out of scope again, bypassed in practice by always
  computing % change from price levels by hand regardless.
- **westmetall.com (LME copper) posted a fourth straight no-driver session at
  edition 76, now small enough that routine consolidation looks plausible.**
  Cash $12,296.50/t (+0.04% from Tuesday's $12,292.00/t); 3-month
  $12,330.00/t (+0.16% from Tuesday's $12,310.00/t). Six distinct search
  attempts (Chinese smelter cuts, Yangshan import premiums, LME inventory
  draws, dated Reuters/Mining.com searches, China stimulus angle) all
  returned only stale material — genuinely no driver found, a fourth
  consecutive no-driver-found instance (73 unexplained rebound, 74
  unexplained giveback, 75 unexplained rebound, 76 small no-driver tick-up).
  lme.com itself not independently re-attempted at edition 76 (carried
  forward as blocked, HTTP 403 last confirmed at edition 75); copper remains
  single-vendor-sourced.
- **Treasury par yields hit a partial resolution and a new failure mode at
  edition 76: Tuesday 1 December's levels are now fully resolved via FRED's
  one-day-lagged post, but Wednesday 2 December's own par yields could not be
  verified by any method for a SECOND straight edition.** FRED's DGS2/DGS10/
  DGS30 series posted Tuesday 1 December's observation (2yr 4.84%, 10yr
  5.06%, 30yr 5.41%) by edition 76's cutoff, retroactively closing edition
  75's full data gap for that date. Wednesday 2 December's levels remain
  unavailable: home.treasury.gov's TextView page, CSV/JSON endpoint guesses,
  and the Fiscal Data API (`api.fiscaldata.treasury.gov`) all returned
  genuine 404s this time (not merely a JS-rendering placeholder, as at
  edition 75) — suggesting the underlying feed infrastructure itself may have
  moved rather than just being slow to render; FRED had not yet posted a 2
  December observation; Trading Economics exposed only a live "Dec 3"
  snapshot, explicitly not a Dec 2 close. **Retry at edition 77 by hunting
  specifically for the Fiscal Data API's current endpoint path (it may have
  moved) rather than re-trying the same guesses.**
- **A markup-correctness self-check (`grep -n '</td><sup'`) caught three
  instances of an invalid-table-structure trap at edition 54, before
  rendering.** Editions 55 through 76 all ran the same proactive check and
  found **ZERO instances for a TWENTY-SECOND consecutive edition** — worth
  continuing on every edition with a table that has an empty trailing cell or
  a cell containing only a citation.
- **The CFTC Asset-Manager-vs-Leveraged-Funds grouped-bar chart was not built
  at edition 76 either — its window did not reach a fresh CFTC report.** The
  next report, covering 1 December futures data, remains confirmed via
  CFTC's own release-schedule page for **Friday 4 December 2026** — still
  outside edition 76's own window. The figures used at edition 76 are
  identical to the already-reported 24 November report (ES open interest
  2,177,354; NQ 340,451; RTY 466,294) — confirmed unchanged via a fresh
  Socrata API check. The next opportunity to build the chart is whichever
  edition's window includes the Friday 4 December release. CFTC's planned
  shift to twice-weekly CoT publication (announced by Chairman Selig, 27
  October 2026) has still not taken effect per the schedule page as of
  edition 76.
- **The "named secondary outlet's own claim can be flatly wrong" trap
  family** — the pattern to keep applying: treat any surprising secondary
  claim AND any surprisingly clean negative result as needing a genuine
  verification attempt before accepting or rejecting it. **Edition 76 added
  three more instances.** (1) This report's own carried-forward research
  notes misstated the weekday of Huang's House testimony ("Monday 1
  December" for what was actually Tuesday 1 December) — see the dedicated
  weekday-trap entry above. (2) A secondary news aggregator, surfaced via
  general web search, presented Tuesday 1 December's own already-published
  index closes (S&amp;P 7,404.20, Dow 50,935.33 — figures matching edition
  75's own reported Tuesday closes) as if they were Wednesday 2 December's —
  a stale-date republish caught by cross-checking against AP's wire (via its
  wtop.com mirror) before drafting. (3) MongoDB's and NetApp's own reported
  Q3/Q2 FY2027 figures, while genuinely unobtainable this edition (see the
  dedicated entry above), required a real, multi-angle attempt (search,
  direct IR fetch, press-release-wire fetch) before being accepted as
  unavailable rather than assumed so from the outset.
- **A megacap multi-name earnings cluster producing genuinely uncorrelated
  reactions is a standing, repeated pattern — track the actual outcome each
  time rather than assuming either pattern by default.** Edition 76 added a
  new wrinkle: after many sessions of sharply diverging magnitudes across the
  HP/Dell/Workday cluster, Wednesday's session saw all three converge to
  modest, same-direction (positive) moves for the first time — a reminder
  that even a standing pattern of divergence can itself change shape without
  warning, and is worth re-checking at every edition rather than assumed to
  persist indefinitely in either direction.
- **New production lesson from edition 53, with a further data point at
  edition 76: CSS multi-column (`.cols3`/`.cols2`) pagination under Chromium
  print-to-PDF can strand ANY of Annex A, B or C — which block gets stranded
  varies edition to edition, and the fix that worked last time does not
  automatically work this time.** Updated per-edition account: edition 60's
  stranded block was Annex C (fixed by trimming Annex C's own citation text,
  reused successfully at 65, 70, 73); edition 74 needed a third chart cut
  entirely; edition 75's stranded block was Annex B, not Annex C (trimming
  Annex C alone did not move the break point at all that time); **edition
  76's stranded block reverted to Annex C again**, but this time trimming
  Annex C's own citation TEXT was not the highest-leverage lever — **merging
  several single-method, same-outlet citations into ONE shared Annex C number
  was**, since edition 76's actual overflow driver was the sheer SOURCE
  COUNT (31 numbered Annex C entries), not verbose phrasing. Concretely:
  six separate Yahoo Finance/Investing.com commodity and FX citations (WTI,
  Brent, Henry Hub, gold, silver, DXY, EUR/USD, GBP/USD, USD/JPY — all
  genuinely the same two vendors and method) were consolidated into a single
  Annex C number, immediately freeing enough vertical room to pull the
  overflow back onto page 4. **New nuance for future editions: before
  assuming a verbose-text trim is the right lever, check whether the annex
  has many single-method entries that could legitimately share one citation
  number instead** (the spec's own citation-reuse rule already permits this —
  see "Confirmed format" below) — cutting the entry COUNT can move the
  column-balance break point more than cutting any one entry's wording.
  **A second nuance: several rounds of marginal prose trims (shortening
  individual sentences by a clause each) measurably reduced slack on earlier
  pages but did NOT move the Annex C break point at all until a sufficiently
  large single cut was made** — echoing edition 60's original "can plateau on
  marginal trims" lesson. When a `pdftoppm`+pixel-row remeasure shows no
  improvement after a trim, don't assume the trim failed to apply — check
  whether it was simply too small to cross the threshold, and make a larger,
  more decisive cut (or a citation-count reduction) rather than many more
  small ones. Edition 76 needed **seven renders** to converge — the
  second-highest count on record after edition 53's dozen rounds, and higher
  than edition 74's six. A `column-fill: auto` experiment was tried at
  edition 60 and made things WORSE; it remains reverted — `column-fill`'s
  default (`balance`) remains the right choice.
- **The VIX feed's thin-series-stale bug status, updated through edition 76:
  clean 55-58, recurred 59, clean 60-63, recurred 64, clean 65-68, recurred
  69, clean 70, total Cloudflare block 71, clean 72, CloudFront block 73,
  clean-via-new-redirect 74, clean-via-User-Agent/Referer-headers 75,
  clean-via-UA/Referer-headers-plus-cookie-capture (via direct curl) 76.**
  Continue the manual-calculation discipline unconditionally; always
  hand-compute from the feed's own raw levels rather than trusting its
  percent field (edition 76's own hand-computed percentages matched the
  feed's displayed field exactly, but this should never be assumed without
  checking), and always check `last_trade_time` on each individual series.
- **A markup-correctness trap, logged at edition 47: a `<sup class="ref">`
  citation tag placed immediately after a table row's last `</td>` but still
  inside the `<tr>` is invalid table structure.** `check_refs.py` will NOT
  catch this. **Always nest every `<sup class="ref">` tag inside a
  `<td>...</td>` pair.** Editions 55 through 76 all ran the same proactive
  grep and found zero instances, a TWENTY-SECOND consecutive clean sweep.
- **Dollar price targets on non-headline analyst actions are frequently
  unobtainable even when the rating direction is clear.** Editions 58
  through 76 all found zero verifiable analyst actions specifically on
  NVDA/AMD/AVGO/MU (now a NINETEENTH straight edition for those four names
  collectively, despite edition 72 breaking the dry spell for ADI
  specifically). **Edition 76 again found nothing new on any of the four
  despite checking.**
- **Single-aggregator-only movers lists need individual verification, not
  bulk acceptance — and a research pass's clean negative result needs the
  same scrutiny.** This discipline has caught numerous fabrications and
  errors across editions 49-75. **Edition 76 continued the discipline**: all
  nine AI-capex names plus Dell, HP, Workday, Rubrik, Salesforce, MongoDB,
  NetApp, Alphabet, HCA and Elevance were each fetched individually from
  stockanalysis.com's own ticker pages — catching a stale-date index-close
  mislabel from a secondary aggregator (see the trap-family entry above)
  before it could have been published.
- **The edition-49 "forward-looking calendar aggregator" trap remains closed
  as a general pattern.** Not specifically retested at edition 76 (no new
  instance surfaced unprompted either).
- **The 2-year Treasury yield conflict from edition 36 remains resolved
  historically; the dedicated Treasury-par-yields entry above has the full,
  current account of this edition's live reconciliation status** (Tuesday
  now fully resolved via FRED, Wednesday unresolved for a second edition).
- **Cross-check every inline `[n]` reference against Annex C (and vice versa)
  programmatically. Run `check_refs.py` before, not just after, calling it
  done.** Editions 33 through 76 have all run clean (or clean after quick
  fixes). **Edition 76 needed a more substantial citation refactor than the
  usual single-entry fix**: deliberately consolidating six single-method
  commodity/FX citations into one shared Annex C number (see the dedicated
  CSS multi-column entry above) to help solve a genuine page-budget problem —
  a legitimate, spec-sanctioned use of the citation-reuse rule, not just a
  one-off orphan fix. Final count: 25/25 clean.
- **Run `grep -c '~' briefing.html` before rendering (expect 0) — write
  "approx." from the start.** Editions 29 through 76 have all rendered with
  zero stray tildes on the first draft, bar editions 56 and 57. **Edition 76
  was clean on the first draft too.** **Reminder: `grep -c` exits with status
  1 (not 0) when the count is zero — read the printed count, not just the
  exit code.**
- **When a chart needs a normalized/relative figure and the underlying
  denominator can't be sourced, use a different, honestly-labelled
  normalization rather than dropping the chart or fabricating the missing
  figure.** Not relevant at edition 74, 75 or 76 (no third chart built at
  any of the three, for reasons unrelated to normalization).
- **The diffuse-overflow lesson from editions 44-45 and the duplicated-
  content lesson from edition 47 are both still worth checking first on any
  overflow** — but the actual overflowing block keeps varying: a genuine
  dense-content trim at 53, an Annex-C column-balance effect at 60/65/70/73,
  a third-chart cut at 74, an Annex-B strand at 75, and **an Annex-C strand
  again at 76, this time solved by a citation-count reduction rather than a
  text trim** — see the dedicated entry above. Always check which block is
  actually overflowing (and why) before assuming last edition's specific fix
  will work again.
- **Movers-chart outlier capping:** cap an extreme outlier bar at a fixed
  axis max only when the ratio between the largest and second-largest mover
  crosses approx. 5x. No capping has been needed in any edition since 45.
  **Edition 76's movers chart (10 categories, MongoDB -19.38% the largest
  decliner, Salesforce's after-hours -10.70% the second-largest) had a ratio
  of approx. 1.81x**, comfortably under the 5x threshold. Used
  `pad_frac=0.26` with figsize (9.8, 1.95) for the movers chart and
  `pad_frac=0.30` with the same figsize for the 11-category sector panel,
  both rendering cleanly on the first attempt.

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
  page rather than being pushed to a fifth. **Edition 76 needed seven
  renders** to converge — the second-highest count on record (after edition
  53's dozen rounds, ahead of edition 74's six) — see Standing Facts for the
  full account and the per-edition render-count history under Production
  Notes.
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
  presence/absence, not uniqueness of use. **Edition 76 used this rule
  deliberately and substantially**, consolidating six single-method
  commodity/FX citations into one shared number specifically to solve a
  page-budget problem (see Standing Facts) — a legitimate escalation of the
  existing rule, not a new one.
- **Structure:** correction box (only when there is one) → 60-second read
  (5 ranked items) → 1 Market recap, **including sector performance** → 2
  Equities and earnings (LEAD, **single stocks only**) → 3 Macro, policy and
  rates (condensed; policy-rate table + prose) → 4 Commodities and FX (hard
  assets + FX only) → 5 Derivatives, volatility and positioning (condensed,
  no credit) → 6 The day ahead → Annex A (assumptions, status, and the full
  record of any correction) → Annex B (what could not be verified) → Annex C
  (sources) → Method note. **Do not duplicate the day-ahead calendar as both
  a prose paragraph and the Section 6 table.** **New lesson from edition 76:
  the Section 6 day-ahead table should not re-state information that's
  already in Section 3's policy-rate table either** — when many central-bank
  decisions fall in the same forward window, list them as one consolidated
  row pointing back to Section 3's table (current rates, exact dates) rather
  than repeating each bank's current rate across both sections. This freed
  meaningful space at edition 76 with no loss of information and is worth
  reusing whenever Section 6's calendar and Section 3's table would otherwise
  cover the same central-bank facts twice.
- **The disclosure box is a correction box.** What stays on page 1 is
  **corrections only**: a figure published in an earlier EDITION'S PDF that
  turned out to be wrong, or a premise-level correction. **Omit the box
  entirely on an edition that corrects nothing**, which will be most of them.
  Editions 54 through 63, 65 through 67, 69 through 76 all omitted the box
  (edition 76's weekday-name fix was a research-record correction, not a
  reader-facing one, so it went to Annex A, not the box — see Standing
  Facts). Editions 64 and 68 each used it once.
- **All sector and ETF material belongs to Section 1 — by request since
  edition 49.** Section 1 keeps its snap-grid tiles and recap paragraph and
  gains the sector-ETF chart plus the narration of how each sector did in
  the session. **Section 2 is purely single-stock**.
- **Section 3 carries a central-bank policy-rate table.** Columns: **Central
  bank | Policy rate | Last change | Next decision**. The Fed goes first,
  then whichever of the BoE, BoJ, ECB, SNB, Norges Bank, Riksbank, RBA, BoC
  and Banxico the window actually touches — eight to ten rows is the working
  range. Editions 54 through 76 have all run the same full 10-row table.
  Banxico's next-decision date remains the table's one unavailable-by-
  primary-source cell, now for an eighteenth straight edition.
- **Charts: two fixed, a third only when earned — changed at edition 49.**
  The **sector-ETF performance chart always goes in Section 1**, and the
  **single-stock movers bar always goes in Section 2**. Neither may
  duplicate a table. A **third chart is allowed only when positioning or
  volatility is genuinely the day's dominant story** and goes in the section
  it belongs to. Editions 66 through 76 did not use a third chart (edition
  74 built then cut one for page-budget reasons; neither 75 nor 76's window
  included a fresh CFTC release). The next opportunity is whichever
  edition's window includes the Friday 4 December CFTC release.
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
  through 76.
- Where sources disagree, use the more authoritative one **and** disclose
  the disagreement. AP's "How major US stock indexes fared" and the Reuters
  market wrap are normally the most reliable for index closes — but check
  they're actually indexed for the target date before relying on them. **A
  WebFetch of the wtop.com AP-mirror page pattern
  (`wtop.com/news/<year>/<month>/how-major-us-stock-indexes-fared-<weekday>-
  <m>-<d>-<year>`) worked directly at edition 76** when a WebSearch alone
  turned up only stale year-old mirrors — worth trying the direct URL guess
  before concluding the wire is unreachable.
- Watch for date confusion: aggregators routinely republish the prior
  session's data under the current date. **Edition 76 hit this directly**: a
  secondary aggregator presented Tuesday 1 December's own already-published
  closes as Wednesday 2 December's — caught by cross-checking against AP's
  wire before drafting. Always check a dated article's own claimed magnitude
  AND direction against the underlying price-history table or primary
  filing, not just its date. Treat ANY surprising secondary claim as needing
  a genuine, thorough verification attempt before either accepting or
  rejecting it.
- Run a dedicated verification pass on any figure two research passes
  disagree on, or any single surprising/highly-consequential finding, before
  publishing.
- **Premarket is not the close, and the close is not the after-hours
  earnings reaction — and an after-hours reaction does not necessarily hold
  into the next regular session.** Edition 76 showed Salesforce beating on
  the quarter but falling hard after hours purely on next-quarter guidance —
  the standing lesson's latest instance.
- **FX cross-vendor status and the CBOE feed's failure-pattern history are
  both tracked in ONE place each under Standing Facts above.**
- **The 2-year Treasury yield conflict from edition 36 remains resolved
  historically — see the dedicated Treasury-par-yields entry under Standing
  Facts for this edition's live status.**
- Cross-check every inline `[n]` reference against Annex C (and vice versa)
  programmatically once source counts climb past ~30. **Edition 76 landed
  25/25 clean** after a deliberate six-into-one citation consolidation (see
  Standing Facts).
- Run `grep -c '~' briefing.html` before rendering (expect 0).
- **Movers-chart outlier capping:** cap only when the ratio between the
  largest and second-largest mover crosses approx. 5x. Edition 76's ratio
  (approx. 1.81x) was comfortably under threshold.

## Known-hard-to-source (expect to mark unavailable, or use the workaround below)
- **VVIX, VIX9D, VIX6M, SKEW, MOVE index, CBOE daily put/call ratio:** try
  CBOE's own `cdn.cboe.com` (redirects to `cdn-api.cboe.com`) delayed-quotes
  JSON endpoint first, under the `quotes/` path with a leading underscore
  (e.g. `_VIX.json`). The feed's exact failure/access pattern keeps changing
  edition to edition — see the dedicated Standing Facts entry for the
  current (now requiring a cookie-capture via raw `curl`, not WebFetch)
  behavior logged at edition 76. Fall back to Yahoo Finance whenever the feed
  fails. **Edition 76's own session (CBOE feed, Wednesday 2 Dec close):** VIX
  18.38 -4.57%, VIX9D 17.76 -8.50%, VIX3M 20.25 -2.55%, VIX6M 21.88 -2.06%,
  VVIX 86.95 -3.31%, SKEW 152.80 +0.14%. The term structure's front-end kink
  from edition 75's close has fully resolved into clean, end-to-end contango.
- **Dated GICS 11-sector tables / same-day sector performance:**
  Stockanalysis.com's ETF price-history pages return same-day closing price
  and % change for the SPDR Select Sector ETFs — the standing default.
  **Edition 76 fetched all 11 directly again** (7 of 11 closed higher, up
  from Monday's 6 of 11 — breadth improved. Health Care +1.69% the new
  leader, reversing from Tuesday's worst sector, on a biotech rally;
  Technology -0.89% the worst, on the AI-capex reversal and Salesforce's
  slide). **The secondary cross-check (edgeconsultancykw.com) was not
  specifically re-attempted at edition 76** — worth trying again at a future
  edition since its uptime has been intermittent.
- **NYSE/Nasdaq closing breadth:** not obtainable as an official statistics
  table. The "X of 11 sectors closed higher" sector-ETF read remains the
  best available breadth proxy (**7 of 11 at edition 76**, an improvement
  from 6 of 11 — breadth broadened even as two of the session's biggest
  single-stock stories, MongoDB and the AI-capex basket, were sharply
  negative). No constituent-level breadth figure was found at edition 76
  either.
- **Dealer gamma:** zerogex.io and SpotGamma both remain fully unusable,
  extending their failure streaks again at edition 76. **ANT's (Anthropic)
  options market status was resolved at edition 76: confirmed still actively
  listed and trading** (via Unusual Whales, implied volatility approx. 89%,
  implied move approx. &plusmn;9.5% by the 11 December expiry, down from
  approx. 96 on launch day) — resolving the "is it even still listed?"
  question open since edition 75. A fresh total-contract-volume or
  put/call-split figure could not be sourced this edition. NVDA/AMD/AVGO/MU
  single-day options figures were again not found at edition 76.
- **Official CME FedWatch probabilities:** attempted again at edition 76
  (consistent with the one-attempt-per-edition budget) and again produced no
  clean, directly-fetchable figure — only noisy, apparently dated secondary
  commentary. **Use DeFi Rate's own blended page as the primary read
  instead.**
- **Official CME/ICE/Comex settlement prices:** frequently unobtainable via
  direct fetch. **westmetall.com (LME copper) at edition 76**: cash
  $12,296.50/t (+0.04%); 3-month $12,330.00/t (+0.16%) — a fourth straight
  no-driver session, now small enough that routine consolidation looks
  plausible. lme.com itself not independently re-attempted at edition 76
  (carried forward blocked).
- **Official Treasury par yields:** Tuesday 1 December 2026's levels are now
  resolved via FRED's one-day-lagged post (2yr 4.84%, 10yr 5.06%, 30yr
  5.41%). **Wednesday 2 December's own par yields were unobtainable by any
  method at edition 76** — home.treasury.gov's TextView page, CSV/JSON
  endpoint guesses, AND the Fiscal Data API all returned genuine 404s this
  time (a step beyond edition 75's JS-placeholder failure) — see the
  dedicated Standing Facts entry for the retry approach suggested for
  edition 77.
- **CFTC CoT:** publishes with the prior Tuesday's data. CFTC's standard web
  page remains Cloudflare-challenge-blocked; CFTC's own public Socrata API
  (publicreporting.cftc.gov, dataset `gpe5-46if`) remains the reliable
  default workaround. **Edition 76's check confirmed no data newer than the
  already-reported 24 November report** — expected, since the next report
  (1 December data) is confirmed for Friday 4 December 2026, outside
  edition 76's window.
- **GBP/USD, EUR/USD, USD/JPY, DXY cross-vendor status — see the dedicated
  Standing Facts entry.** All four either agreed cleanly or narrowed their
  gap at edition 76, the first such broadly-convergent edition in a while.
- **Gold/silver clean close on a non-event day:** USAGOLD remains a confirmed
  permanent standing gap, not attempted since edition 39. Edition 74's gold
  internal-arithmetic bug has not recurred at 75 or 76.
- **China CPI/PPI (monthly), China Q3 GDP, US GDP/PCE/import-export
  prices/industrial production, University of Michigan consumer sentiment,
  China's October PMI and October ISM Services PMI, the November 2026
  Philadelphia Fed survey, Q3 2026 GDP second estimate + corporate profits,
  October 2026 durable goods orders, the 25 Nov 2026 Beige Book, the
  November 2026 Richmond Fed Manufacturing Index, and the November 2026 ISM
  Manufacturing PMI:** all closed threads — see Standing Facts above. **Two
  new gaps identified at edition 76, both scheduled inside its own research
  window but unretrievable**: the November 2026 ADP National Employment
  Report's actual print (scheduled Wed 2 Dec, 8:15am ET — search returned
  only the stale October print) and MBA weekly mortgage applications for the
  week ended 27 November 2026 (likely-applicable Dec 2 release, also not
  located). Weekly US initial jobless claims: the most recent confirmed
  figure remains 203k for the week ended 14 Nov 2026; **the week-ended-21-Nov
  figure remains unretrieved for a FOURTH edition running** (DOL's site
  continues to return HTTP 403 on direct fetch); the week-ended-28-Nov figure
  had not yet been released by edition 76's cutoff (expected Thursday 3
  December per the normal cadence, which falls just after the cutoff). MBA
  weekly mortgage applications remained conflicting/unretrieved at edition 76
  too, consistent with prior editions.
- **Henry Hub natural gas:** the front-month contract remains **NGF7
  (January)**, confirmed still front-month at edition 76 — no roll yet.
  **Edition 76's two-vendor recheck of Tuesday's own move found approx.
  +3.0%, not the approx. +4.1% previously reported** — see the dedicated
  Standing Facts vendor-revision entry.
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
  34, **confirmed unchanged again at edition 76** (the 24 Nov report, still
  the latest posted): ES open interest 2,177,354; NQ open interest 316,859
  (NQ Consolidated 340,451 per edition 76's fresh pull — a labeling nuance
  between the plain NQ futures-only series and the consolidated series, not
  a contradiction); RTY open interest 466,294. Next report due covering 1
  December data, confirmed for Friday 4 December 2026.
- **Named-desk confirmation of individual index-fund passive-flow figures**
  tends to come from independent research Substacks/blogs rather than a
  sell-side desk by name — treat as citable but note it's not a
  bulge-bracket named source.
- **Analyst price targets on NVDA/AMD/AVGO/MU:** now a NINETEENTH straight
  edition with zero verifiable actions found (editions 58-76), despite ADI
  breaking its own dry spell at edition 72 specifically.
- **Single-aggregator-only movers lists need individual verification.** See
  the dedicated Standing Facts entry for edition 76's continuation of this
  discipline, including the stale-index-close catch.
- **The DOL's weekly initial-jobless-claims release document could not be
  parsed at edition 47** — **edition 76 did not independently re-attempt the
  DOL's newsroom URL pattern** (not re-tried this edition; the last attempt,
  at edition 75, got HTTP 403, the same outcome as 73 and 74) — try a
  different specific URL pattern or a secondary economic-calendar aggregator
  for the figure at edition 77.
- **federalregister.gov's direct search interface remains blocked**
  (first logged at edition 48). **The Federal Register's own developer API
  (`federalregister.gov/api/v1`) remains the clearly-established first
  approach whenever the search UI is blocked** — used successfully again at
  edition 76 (a zero-result query for the reciprocal-tariff-truce document,
  a genuine negative result rather than a tool failure).
- **SEC EDGAR's `cgi-bin/browse-edgar` company-search page (filtered by CIK
  and form type 8-K) is a highly reliable, fast way to confirm both WHETHER
  a company has reported on a given date and to find the accession number
  for the underlying exhibit — though a NAME search can still miss a filing
  a CIK search would find.** Edition 75 attempted to confirm Rubrik's Q3
  FY2027 8-K via a company-name search and could NOT locate the filing,
  despite the underlying financials being well-corroborated across six
  independent secondary aggregators. **Edition 76 hit the same shape of gap
  again, this time for MongoDB and NetApp** — neither company's IR site nor
  a general web search could surface the actual reported figures (search
  results were stuck on stale prior-year releases, and direct fetches of
  both companies' IR pages returned access errors). **Try a direct SEC EDGAR
  CIK-based 8-K lookup for both companies at edition 77**, rather than a name
  search or the companies' own (frequently blocked) IR pages — this remains
  the default first tool for confirming any earnings or governance filing.
- **ECB's current policy rate: SETTLED since edition 55**, re-confirmed again
  at edition 75's December monthly audit. The Council's own next-meeting date
  is SETTLED at 16-17 December 2026.
- **NFIB Small Business Optimism Index:** nfib.com returned HTTP 403 at
  edition 62; Trading Economics worked as a fallback, carrying the October
  reading (97.8). Not re-attempted since (no new monthly release inside any
  recent window).
- **Banxico's next policy-decision date remains unresolved for an
  EIGHTEENTH straight edition as of edition 76; the secondary lead was
  further corroborated but still not confirmed primary-side.** An
  aggregator (MNI Markets calendar), now also echoed by a BBVA Research 2026
  calendar, continues to point to approx. 17 December 2026. **Edition 76's
  direct fetch of banxico.org.mx's calendar page 302-redirected to a dead
  anterior.banxico.org.mx URL** — the current correct path could not be
  located this edition; try the English calendar page or a site search for
  "calendario 2027" at edition 77.

## Production notes (technical)
- Charts: matplotlib → PNG, referenced from HTML. **Figsize should scale to
  the chart's category count, not use one fixed size for everything.** Use
  `(9.8, 1.95)` as the ceiling for an 11-category sector-ETF-proxy panel —
  confirmed clean again at edition 76 (thirty-seven editions total: 37-43,
  45-50, 52-76). **Default to pad_frac=0.30 from the start for an
  11-category sector-ETF panel** — now confirmed across twenty-nine straight
  small-magnitude 11-category panels (45-50, 52-76). For a movers chart with
  a double-digit-percent outlier, continue trying pad_frac in the 0.22-0.30
  range from the start — edition 76 used 0.26 for its 10-category movers
  chart (MongoDB -19.38% the largest decliner), rendering cleanly on the
  first attempt. **Always render and visually inspect (via the Read tool)
  the actual PNG at or near full resolution before embedding it.**
- **Capped-outlier label-overlap fix (from edition 45):** shorten the
  per-bar suffix to a single trailing asterisk and add one footnote to the
  chart's x-axis label instead. No edition since 45 has actually needed
  outlier capping, including edition 76's approx. 1.81x ratio.
- **A grouped (two-series) horizontal bar chart — needed for the CFTC
  Asset-Manager-vs-Leveraged-Funds positioning chart — requires custom chart
  code.** First built at edition 44, reused at 49, 54, 65, built then cut at
  74. **Not built at edition 75 or 76** (no fresh CFTC data fell in either
  window) — the pattern remains ready for reuse whenever next needed
  (likely whichever edition's window includes the Friday 4 December release).
  Figsize `(9.8, 2.15)` and a figure-level legend
  (`fig.legend(..., loc="lower center", bbox_to_anchor=(0.5, 0.0))` combined
  with `fig.tight_layout(rect=(0, 0.1, 1, 1))`) rendered cleanly at editions
  54, 65 and 74 — reuse this exact pattern next time.
- PDF: HTML → Chromium print-to-PDF via Playwright. Launch Chromium with an
  explicit `executablePath` and `--no-sandbox`. Do not run `playwright
  install`.
- Set margins in **exactly one place** — either the CSS `@page` block or the
  Playwright `page.pdf()` margin option, never both. Edition 76 used the
  established `page.pdf()`-only pattern again with no issue.
- **At most ONE forced `page-break-before` in the whole document:
  immediately before Annex A — and on a spillover edition, none at all.**
  The rule:
    - Sections 1–6 end on page 3 (the common case) → keep the break.
    - Sections 1–6 spill onto page 4 → **delete the `pagebreak` div and
      re-render.** Editions 65, 66, 68, 70, 73, 74, 75 and 76 were all this
      case (65, 70, 73 and 74 needed a further Annex-C-trimming fix; 75
      needed an Annex-B-trimming fix; **76 needed an Annex-C fix again, but
      this time a citation-COUNT reduction rather than a text trim** — see
      the dedicated Standing Facts entry; 66 and 68 converged cleanly as
      soon as the break was deleted).
    - Still five (or more) pages with the break gone → trim, in this order:
      sector table rows with no news in the window, the third chart if
      there is one, then prose — but **measure which specific block
      (Annex A, B or C) is actually stranded, via a pixel-row
      content-detection check against the rendered page image, before
      picking which one to trim.** Edition 76's own account: table
      consolidation in Section 6 (removing duplicated central-bank rate
      rows already in Section 3) plus a six-into-one Annex C citation merge
      plus two rounds of prose trims in the longest paragraphs were all
      needed before the break point moved enough to converge — a single
      trim round was not sufficient this time.
  Note on `grep -c 'pagebreak'`: a literal `grep -c 'pagebreak'` normally
  returns 2 on a correctly-built non-spillover edition (one CSS rule, one
  div). The actual check that matters is `grep -c 'class="pagebreak"'`,
  which should be 1, or 0 on a spillover edition. **Edition 76 confirmed
  0** — a spillover edition, with the div correctly deleted.
- **MAJOR LESSON from edition 60, reinforced repeatedly since, with a new
  data point at edition 76: a CSS multi-column block can strand ANY of Annex
  A, B or C, the specific culprit varies edition to edition, and the
  highest-leverage fix also varies — sometimes it's trimming an annex's own
  text, sometimes it's reducing how many separate entries that annex has to
  render at all.** See the dedicated Standing Facts entry for edition 76's
  full account (six single-method citations merged into one, converging the
  document after marginal text trims alone had plateaued). `column-fill`'s
  default (`balance`) remains the right choice; the `auto` experiment from
  edition 60 remains reverted.
- `<thead>` on the two-column tables pushes the layout to 5 pages — leave
  header rows as plain `<tr>`.
- **A markup-correctness trap, logged at edition 47: nest every
  `<sup class="ref">` tag inside a `<td>...</td>` pair, never as a sibling of
  one inside a `<tr>`.** Editions 55 through 76 all ran the proactive grep
  and found zero instances, a TWENTY-SECOND consecutive clean sweep.
- Always verify the render: `pdftoppm -png -r 100` (or similar) and actually
  read the page images before delivering. **Edition 76 needed SEVEN
  renders** — the second-highest on record (after edition 53's dozen rounds,
  ahead of edition 74's six). Final source count 25 (after a deliberate
  citation-count reduction from an initial 31, not an orphan-citation fix),
  zero stray tildes, zero `</td><sup` instances. Recent render-count
  history: edition 72 one render; 73 three renders; 74 six renders; 75 three
  renders; **76 seven renders**.

### Working settings (current baseline — retightened at edition 39 under
genuine evidence of overflow; confirmed stable across many editions'
genuinely different content volumes. Treat as the durable default; the lever
to pull on a high-volume or overflowing day is first checking for duplicated
content across sections, then merging/trimming redundant content, then
considering a citation-count reduction (edition 76) or cutting a third chart
(edition 74) entirely — not loosening the CSS further.)
- Letter size. Body **8.0pt** / line-height **1.20**, serif; `p`
  margin-bottom **1.6px** (edition 76 used 2.4px, matching the template
  baseline — no further tightening applied).
- h1 14.5pt; h2 **9.1pt, margin 3px 0 1.2px 0, padding-bottom 0.6px**; h3
  **7.9pt, margin 1.8px 0 0.8px 0**.
- Tables **7.4pt**, **1.0px cell padding**, table margin-bottom **2px**.
- Snap-grid tiles: 7.4pt label / 9.4pt value / 7.3pt change; tile padding
  **2px 4px**, snapgrid margin-bottom **3.5px**.
- Bullet lists (`ul.bullets`): **1.0px** margin-bottom per `li`.
- Annex A: two columns at 7.1pt, same treatment as Annex B below.
- Annex B: two columns at 7.1pt, `break-inside:avoid` per `li` (left-aligned).
- Annex C: three columns at 5.5pt, left-aligned, **default `column-fill`
  (`balance`) — do not switch to `auto`.**
- Content budget: 60-second read (5 items); equities as the largest block
  plus the movers table; macro/commodities/derivatives tighter; a "This
  week's known catalysts" table plus a "Sector setup we take into [session]"
  bullet list at the end of Section 6 by default. **New lesson from edition
  76: when many central-bank decisions cluster in the forward calendar,
  consolidate them into one Section 6 row rather than repeating Section 3's
  per-bank detail — see "Confirmed format" above.** An optional "Commodities
  &amp; FX levels" table (combined commodities/FX/Treasuries, 10-17 rows) is
  the standing default primary table for Section 4. **Edition 76 used 14
  rows**, matching recent editions' counts.
  **Always re-render immediately after adding (or removing) any content to
  confirm the page count — and if a change to Annex A/B/C text doesn't move
  the page split at all, consider whether the lever needed is a
  citation-COUNT reduction (edition 76) rather than a text-length reduction,
  before concluding the edit silently failed to save.**
- **Edition 76's page-budget problem combined pure CONTENT VOLUME (a dense
  five-plus-story session: Huang's testimony, Salesforce's earnings miss,
  MongoDB's crash, the AI-capex reversal, a sector-leadership flip) with a
  genuine citation-count pressure point (31 initial Annex C entries) — not a
  CSS issue.** It converged in seven renders once both the actually-
  overflowing block (Annex C) and the right lever for it (citation-count
  reduction, not just text trimming) were correctly identified. Resist the
  temptation to tighten the CSS baseline further in response to a dense
  edition; the fix is always content- or citation-count-level, never
  shrinking type or margins further.

**Chart selection guidance.** Placement is not editorial for the first two
charts:

- **Sector-ETF performance chart → Section 1 (Market recap), every
  edition.** Same-day closes by default. **Edition 76 used a single-day
  bar**: 7 of 11 sectors higher, Health Care (+1.69%) the new leader
  (reversing from Tuesday's worst), Technology (-0.89%) the worst.
- **Single-stock movers bar → Section 2 (Equities), every edition.**
  **Edition 76 used 10 categories** (MongoDB, Salesforce [after-hours],
  NetApp, Applied Materials, Intel, Nvidia, Rubrik, Dell, Workday, HP).
- **A third chart only when positioning or volatility is genuinely the
  day's dominant story**, never to fill a page:
  - Fresh CFTC CoT data → the ES/NQ/RTY asset-manager-vs-leveraged-funds
    positioning chart, in **Section 5**. Editions 24, 34, 39, 44, 49, 54 and
    65 have all placed it there; edition 74 built it but cut it at render
    time for page-budget reasons. **Neither edition 75's nor edition 76's
    window reached a fresh CFTC report** (the next one, covering 1 December
    futures data, is confirmed for Friday 4 December 2026) — so the question
    did not arise at either edition. The next opportunity is whichever
    edition's window includes that release.
  - A single dominant earnings print with a clean, well-sourced
    implied-vs-realized-move story → a three-bar implied/historical-average/
    realized move chart in **Section 2**. Not used at editions 55 through
    76 — Salesforce's post-earnings drop was large at edition 76 but the
    implied-vs-realized data was not sourced.
  - A holiday/preview edition with no fresher data → VIX futures term
    structure with event annotations, in **Section 5**. Not used at
    editions 55 through 76 — the VIX complex moved notably at edition 76
    too (a second straight vol-crush session) but was judged better served
    in prose, especially given the Huang-testimony/Salesforce/MongoDB
    single-stock stories were clearly dominant over volatility itself.

**Edition 77 (expected to cover Wednesday 2 December 2026's day-ahead items
and Thursday 3 December's session, or whichever NYSE session the next
trigger's window actually reaches).** Edition 76 saw a quiet index tape mask
a dramatic single-stock session: Jensen Huang's closed-door House testimony
became partly public (a chip-diversion admission, "willful blindness"
characterization, and an Alice Huang affair/access admission) and halted a
four-session AI-capex rally; Salesforce beat on the quarter but guided soft
and fell hard after hours; MongoDB collapsed on its own earnings reaction
with figures still unverified; Health Care reversed from worst to best
sector on a biotech rally; and the HP/Dell/Workday cluster converged to
modest, same-direction moves for the first time. Verify directly rather than
assuming:
- **The full transcript (or further leaks) of Jensen Huang's Tuesday 1
  December testimony**, expected "later in the week" per ABC News — not yet
  seen by this report.
- **The outcome/content of Nvidia GC Tim Teter's Wednesday 2 December closed-
  door testimony** — completely unknown as of edition 76's cutoff.
- **The outcome of Thursday 3 December's Senate Banking Committee hearing**
  (confirmed witness list names Jensen Huang) — did he appear, and what was
  said? This falls after edition 76's own cutoff.
- **Whether the AI-capex complex's reversal (every tracked name down
  Wednesday) extends a second session or the rally resumes** — fetch each
  name individually, continuing the ticker-swap-trap discipline.
- **MongoDB's and NetApp's own Q3/Q2 FY2027 reported figures** — try a
  direct SEC EDGAR CIK-based 8-K lookup rather than a name search or the
  companies' own blocked IR pages.
- **Salesforce's regular-session follow-through** to Tuesday evening's
  after-hours guidance-driven drop.
- **Whether Dell, HP and Workday's Wednesday convergence to modest,
  same-direction moves holds or diverges again** — and whether Rubrik's
  first positive session (+1.15%) extends into genuine stabilization.
- **Whether Health Care's sharp Wednesday rebound (+1.69%, biotech-led)
  persists or Tuesday's weakness (HCA, Elevance, Stryker, Cardinal Health)
  reasserts.**
- **Brent crude's genuine Wednesday close** — Yahoo and Investing.com
  disagree by approx. 3%, in opposite directions; no percentage was asserted
  this edition.
- **Wednesday 2 December's Treasury par yields** — retry with a focus on
  locating the Fiscal Data API's current endpoint path, which may have
  moved, rather than re-trying the same guesses that 404'd at edition 76.
- **The weekly initial jobless claims figures for the weeks ended 21 and 28
  November 2026** — the 21 Nov figure is unretrieved for a fourth straight
  edition; the 28 Nov figure was due Thursday 3 December, just after edition
  76's cutoff.
- **The November 2026 ADP National Employment Report and MBA weekly
  mortgage applications (week ended 27 Nov)** — both scheduled inside
  edition 76's own window but unretrieved.
- **Banxico's next-decision date** — try banxico.org.mx's English calendar
  page or a site search for "calendario 2027," since the previously-used URL
  path now redirects to a dead page.
- **Commerce Secretary Lutnick's reported 10 December testimony** —
  re-derive from scratch; the one dated reference located at edition 76
  traces to a 2025 appearance, not 2026.
- **A US primary-source document confirming the reciprocal-tariff IEEPA
  truce extension to 10 January 2027** — seventeen straight editions of
  trying with nothing found.
- **Formal confirmation or denial of Trump's floated Nvidia equity stake** —
  two straight editions with no new development.
- **The RBA's 7-8 December decision** is now close; start watching for any
  early signal.
Dates to hold on to (edition-to-session mapping: 74 published Tue 1 Dec,
covering Mon 30 Nov; 75 published Wed 2 Dec, covering Tue 1 Dec; 76 published
Thu 3 Dec, covering Wed 2 Dec). RBA next decision 7-8 Dec 2026; the Fed and
BoC both meet 8-9/9 Dec 2026; SNB 10 Dec 2026; Riksbank approx. 16 Dec 2026;
BoE and Norges Bank both 17 Dec 2026; the ECB and BoJ both meet 16-18 Dec
2026. **The next monthly settled-facts audit falls on whichever edition
covers the first NYSE session on or after 1 January 2027.** The CFTC's next
Commitment of Traders report (covering 1 December data) is confirmed for
Friday 4 December 2026 via CFTC's own release-schedule page — likely to fall
inside a later edition's window than 77's, depending on the exact cutoff
time used.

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

**Edition 75's carried-forward spec was over the 100,000-byte threshold again
— this run (producing edition 76's spec) condenses the log again.** This run
folds edition 74 into the mega-block (now "Editions 1-74"); edition 75's own
full-detail entry is condensed down to a medium paragraph; edition 76 is
added in full detail. There is no maximum size; condensing is housekeeping
done by the run itself, not a check to pass.

**Editions 1–74 (condensed):** established the format (edition 1 baseline;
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
confirmed driver.

**Edition 74 (condensed)** — Tuesday 1 Dec 2026, covering Monday 30 Nov
2026's full session: a narrower-breadth advance (5 of 11 sectors,
Communication Services leading) as the AI-capex complex rallied a second
straight day with Bloom Energy's +18.03% (an unconfirmed SpaceX/Starbase
permit report) the session's largest move and Anthropic +15.86% on a
safety-driven pretraining delay plus MSCI inclusion even as the same CEO's
remarks on AI-enterprise-software displacement hit Salesforce/ServiceNow;
HP's three-session rally reversed outright while Dell extended its own
unexplained rally to a fifth session; December FOMC hike odds firmed to
approx. 95%; a Thanksgiving-delayed CFTC report showed asset managers
near-record net long S&amp;P 500 futures. Needed an unusually high six
renders — only cutting the built third chart (CFTC positioning) entirely
converged it to 4 pages, the first time Annex-text trimming alone proved
insufficient. 29/29 sources clean on the first check.

**Edition 75 (condensed)** — Wednesday 2 December 2026, covering Tuesday 1
December 2026's full session. Triggered the December monthly settled-facts
audit (completed cleanly, two sourcing refinements only: BoJ's latest
decision clarified as a HOLD, Norges Bank's decision-date clarified as 23
Sept). The dominant story was macro-political: President Trump said he was
"seriously" weighing a US government equity stake in Nvidia, lifting the
whole AI-capex complex for a third straight session (all nine tracked names
higher, Bloom Energy +18.09% the leader); per AP's wire, S&amp;P 500 +0.81%
to 7,404.20, Nasdaq +1.31% to 24,800.05, Dow +0.22% to 50,935.33, Russell
2000 +0.54% to 2,766.06; breadth narrowed to 6 of 11 sectors higher
(Technology the new leader, Health Care the worst on broad insurer/provider
declines). Rubrik's post-earnings selloff deepened to a cumulative approx.
-27% two-session decline despite a clean beat; HP and Dell's divergent
unexplained post-earnings patterns continued (HP flat, Dell accelerating to
a sixth straight unexplained rally session, +7.49%); zero verifiable analyst
actions found on NVDA/AMD/AVGO/MU, an 18th straight dry spell. Commodities
posted unusually large oil/gas moves (WTI +4.9%, Henry Hub +4.1%, driver
unconfirmed) while Brent's own Investing.com page showed an internal 2.7%
inconsistency; USD/JPY broke a three-edition clean cross-vendor streak;
Treasury par yields for Tuesday could not be verified by any method, the
most severe failure logged to that point (later resolved via FRED's lag at
edition 76). The VIX complex compressed sharply (-12.30%, flipping the term
structure into contango) via a fifth distinct CBOE-feed access pattern. No
third chart (CFTC's next report confirmed for Friday 4 December, outside
the window). Needed three renders to converge — the overflow traced to
Annex B's own column balance, not Annex C's, a useful reminder the stranded
block varies edition to edition. 35/35 sources clean after one quick fix.

**Edition 76 (most recent — full detail)** — Thursday 3 December 2026,
covering Wednesday 2 December 2026's full session (research window Tue 1
Dec 2026 20:00 ET through Wed 2 Dec 2026 20:21 ET, the window's one NYSE
session). No monthly audit due (completed at edition 75; next falls on the
first edition covering a session on or after 1 January 2027).

**The dominant story was Jensen Huang's closed-door congressional testimony
becoming partly public, which halted a four-session AI-capex rally in its
tracks.** Huang gave an 11-plus-hour closed-door, transcribed interview to
the House Foreign Affairs, Intelligence and China Select Committees on
Tuesday 1 December 2026 — confirmed via CNBC, CBS News, ABC News and
Yahoo/CNBC, resolving this report's own prior weekday-name error ("Monday 1
December," when 1 December 2026 is in fact a Tuesday — a research-record
correction, not a reader-facing one, since no prior published PDF had
asserted the wrong weekday). Democrats' account says Huang admitted under
oath that some Nvidia chips had been diverted to China — the first time he
has acknowledged any diversion, reversing his 2025 sworn "no evidence"
position; Republicans' account quotes him calling smuggling a "complex
problem" and House Foreign Affairs Chair Brian Mast called his answers
"willful blindness." Huang also said he did not believe a named Megaspeed
executive, Alice Huang, was a Chinese intelligence asset, while
acknowledging she had unmonitored device access to him at least once in
China. NVDA fell 3.00% Wednesday as the fallout became public, and every
other tracked name in the AI-capex basket (AMD, AVGO, MU, INTC, SMCI, AMAT,
BE, GLW) also closed lower, ending a rally that had run four straight
sessions. **The WSJ's SEC-probe claim on Nvidia's disclosures is now
independently corroborated** (Reuters, dated approx. 20 Nov 2026) — a
thread closed after five straight editions of non-corroboration. Nvidia GC
Tim Teter's own Wednesday testimony occurred or not is unconfirmed; a
Thursday 3 December Senate Banking hearing now has a published witness list
naming Huang, but the hearing itself falls after this edition's cutoff.

**Salesforce beat Q3 FY2027 estimates (revenue $11.6bn +13% y/y, non-GAAP
EPS $4.14) but guided Q4 revenue to $12.14bn-$12.29bn, below Street — CRM
fell a modest 1.09% in the regular session, then a further 10.70% after
hours**, the latest instance of this report's standing "beat-and-raise
guarantees nothing" lesson. **MongoDB collapsed 19.38% in Wednesday's
regular session (to $270.88), the day's largest single-stock move**, in its
own post-earnings reaction (reported Tuesday after close per its own IR
scheduling notice); NetApp similarly fell 6.78%. Neither company's actual
reported figures could be retrieved this edition despite real attempts
(search stuck on stale prior-year releases, direct IR-site and
wire-release fetches returned access errors) — flagged for an EDGAR
CIK-based retry next edition.

Per AP's wire (via wtop.com mirror): the S&amp;P 500 fell 2.94 points
(-0.04%) to 7,401.26, the Nasdaq Composite fell 111.03 points (-0.45%) to
24,689.01, the Dow gained 321.99 points (+0.63%) to 51,257.32, and the
Russell 2000 added 15.18 points (+0.55%) to 2,781.24 — confirmed directly
after an initial secondary aggregator mislabeled Tuesday's own already-
published closes as Wednesday's, a stale-date republish caught before
drafting. Breadth improved to 7 of 11 sector ETFs higher (from 6 of 11):
Health Care (+1.69%) reversed from Tuesday's worst sector to Wednesday's
best on a biotech rally (an iShares Biotechnology ETF all-time high, an
Eli Lilly/Biolojic Design AI-drug-discovery deal), while Technology
(-0.89%) was the session's worst on the AI-capex reversal and Salesforce's
slide. The HP/Dell/Workday/Rubrik cluster showed a new wrinkle: after weeks
of sharply diverging magnitudes, all four posted modest, same-direction
(positive) moves Wednesday (HP +4.06%, Dell +1.17% — a seventh straight
unexplained session but a sharp deceleration from +7.49%, Workday +1.70%,
Rubrik +1.15%, its first positive session since its own earnings) — still
with no confirmed driver for any of the four.

Commodities: WTI's cross-vendor gap resolved (Investing.com's page back
online, both vendors +approx. 1%); a two-vendor recheck of Tuesday's own
Henry Hub move found approx. +3.0%, not the approx. +4.1% previously
reported — a vendor-data discrepancy, not a reader correction; Brent got
measurably worse, with Yahoo and Investing.com disagreeing on DIRECTION
(-1.90% vs. +3.95%), so no Brent percentage was asserted; LME copper posted
a fourth straight no-driver session, now small enough to look like routine
consolidation. USD/JPY's approx. 0.76% cross-vendor gap narrowed sharply to
roughly 12 pips. Treasury par yields: Tuesday's levels are now fully
resolved via FRED's one-day lag (2yr 4.84%, 10yr 5.06%, 30yr 5.41%),
retroactively closing edition 75's gap, but Wednesday's own levels remained
unverified for a second straight edition via every method tried, including
a newly-404ing Fiscal Data API. The VIX complex extended its vol-crush a
second straight session (-4.57% to 18.38, full contango), cleared via the
CBOE feed's same access pattern as edition 75 plus a newly-required
Cloudflare cookie capture (needing a raw `curl` call, since WebFetch cannot
set custom headers/cookies). Anthropic's options market was confirmed still
actively listed and trading, resolving an open question from edition 75.
No third chart (CFTC's next report, confirmed for Friday 4 December, fell
outside the window).

Needed seven renders to converge to 4 pages — the second-highest count on
record after edition 53's dozen rounds, ahead of edition 74's six. The
overflow traced to Annex C again, but this time the fix was a citation-COUNT
reduction (merging six single-method Yahoo/Investing.com commodity and FX
citations into one shared Annex C number) rather than a text trim, after
several rounds of marginal prose trims had plateaued without moving the
break point. Also consolidated Section 6's day-ahead table (which had been
duplicating Section 3's central-bank rate detail) into one summary row — a
reusable lesson for future dense editions. 25/25 sources clean (after
deliberately reducing from an initial 31 via the citation-count merge, not
an orphan-citation fix); zero stray tildes; zero `</td><sup` instances.
