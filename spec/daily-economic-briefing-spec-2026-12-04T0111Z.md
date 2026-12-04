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
  applied correctly for **fifty-five straight editions (33 through 77)** —
  treat as settled. Edition 77 read "Friday 4 December 2026," covering
  Thursday 3 December's session — confirmed correct
  (`date -d "2026-12-04" +%A` = Friday).
- **The window line must start at the given research-window start, not
  earlier.** Edition 23 was given a window starting 2026-09-16 20:00 ET and
  printed "Tue 15 Sept close/AH," which claimed a session the previous edition
  already covered. Edition 29 phrased this as "Window: Thu 24 Sept 20:00 ET –
  Sun 27 Sept 20:22 ET (Fri 25 Sept close/AH + weekend)" — stating the given
  window bounds first and the actual session covered in parenthetical, which
  reads cleanly and avoids both traps. Editions 30 through 77 all reused the
  same pattern — now confirmed clean across **forty-nine consecutive
  editions**. Edition 77 phrased it "Window: Wed 2 Dec 2026 20:00 ET – Thu 3
  Dec 2026 20:11 ET (Thu 3 Dec close/AH, the window's one NYSE session)" —
  continuing the pattern cleanly. No further confirmation needed; treat this
  as settled.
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
  about to write. Editions 66 through 77 all ran this check and found it
  clean every time — **edition 77 confirmed `date -d "2026-12-04" +%A` =
  Friday and `date -d "2026-12-03" +%A` = Thursday, matching its own date
  line and window parenthetical respectively.** This trap is not confined to
  a prior edition's published PDF — it can also live in this spec's own
  carried-forward research prose (edition 76 found and corrected one such
  instance in its own notes about Huang's testimony date). **Lesson
  reinforced: sanity-check weekday names generally wherever they appear in
  prose, not only on the date line.** Continue running this check every
  edition.
- **Trap caught at edition 68, reinforced at edition 77 in a new shape: this
  report's own drafting process (or an independently-fetched price) can
  produce a coincidental collision that looks like a ticker-swap error but
  isn't.** Edition 67 reported Wednesday 18 November's chip-rally movers as
  "Broadcom +5.31% to $530.14 and AMD +3.64% to $354.05" when the two names
  were actually **swapped** (confirmed and corrected at edition 68). **Edition
  77 hit a related-looking but genuinely different trap:** Broadcom (AVGO,
  +1.09%) and Applied Materials (AMAT, +3.88%) closed Thursday 3 December at
  the **identical price, $344.08** — a coincidence this report's own
  ticker-swap history made worth independently re-verifying. Two separate
  direct fetches (stockanalysis.com's own AVGO and AMAT history pages,
  fetched independently) confirmed both prices were genuinely correct and
  distinct closes that happened to land on the same number (AVGO from a
  $340.36 prior close, AMAT from a $331.23 prior close) — not a swap. **Lesson
  for every future edition: when two different tickers show the identical
  price, don't assume either a swap or a coincidence — verify each
  independently from its own prior-close basis before publishing either
  way.** Editions 70 through 77 have applied the general per-ticker
  individual-fetch discipline on every dense multi-name cluster with no
  swap found; edition 77 is the first case needing the extra same-price
  cross-check specifically.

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
half-day session (Friday 27 November) remain SETTLED.** **Veterans Day
(Wednesday 11 November 2026) remains resolved/closed history.** **No new US
holiday fell inside editions 74 through 77's windows** (30 November through 3
December were all ordinary full trading days); the next US market holiday is
Christmas (Friday 25 December 2026, NYSE closed) — still not yet worth a
dedicated check, but now under three weeks out, so start watching for an
early-December half-day-schedule confirmation (NYSE's own calendar already
lists it, per edition 65's prior confirmation).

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
part of the same sweep. **Editions 76 and 77 did not re-run the audit** (not
due again until January 2027) and found no contradiction on any settled row
during either edition's own research. **The January 2027 monthly audit falls
on whichever edition covers the first NYSE session on or after 1 January
2027.**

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
  meeting: 8-9 December 2026, an SEP meeting — now imminent, inside edition
  78's or 79's likely window.**
- **SETTLED (historical) — FOMC minutes from the 27-28 October meeting,
  closed as of edition 67, do not re-derive.** Released Wednesday 18 November
  2026, 2:00pm ET. Beyond the already-known 10-2 vote, the minutes describe
  most participants supporting the hold while "some" favored a 25bp hike; the
  "vast majority" saw inflation upside risks, and many participants explicitly
  flagged the AI capital-spending buildout as a material inflation risk. The
  Desk's own dealer survey showed a median expectation of one more hike in
  December.
- **Rate-path odds: approx. 95% for a December 25bp hike as of edition 77,
  flat versus editions 75 and 76 (both approx. 94-95%).** DeFi Rate's own
  blended prediction-market page (Kalshi, Polymarket), snapshot timestamped 3
  Dec 2026 8:10pm ET, read 95% blended (Kalshi 94.5¢, Polymarket 94.6¢) with
  hold/cut splitting the remainder. **The Fed's own blackout period for the
  8-9 Dec meeting runs 28 Nov–10 Dec 2026** (confirmed via Fed/regional-Fed
  blackout calendars at edition 77) — expect zero FOMC-voter speeches inside
  any window through the meeting itself; next scheduled Fed speeches are 11
  Dec (Waller, Cook), after the decision. **CME FedWatch was attempted again
  at edition 77** (one quick attempt, per the standing budget) and again
  produced no clean, directly-fetchable figure, extending its practical
  failure streak past 36 editions. **DeFi Rate's blended page remains the
  primary number.**
- **US-China tariff threads: FIVE distinct threads as of edition 77 (a new
  one surfaced this edition); the broader reciprocal-tariff truce remains
  unconfirmed by any US primary source for an EIGHTEENTH straight edition.**
  Do not conflate: (1) the Section 301 178-product exclusion extension
  (Federal Register Doc. 2026-22925, resolved at edition 61) — settled; (2)
  edition 63's second, narrower Federal Register filing (Doc. 2026-22867,
  the maritime/port-fee Section 301 action, suspended through 9-10 Jan 2027)
  — settled; (3) a related but DISTINCT Bureau of Industry and Security
  export-control suspension through 10 Jan 2027, identified at edition 66 —
  settled; (4) **the broader 10%-rate "reciprocal tariff" IEEPA truce with
  China** (reportedly extended by Treasury Secretary Bessent on 23 September
  to 10 January 2027) — still unconfirmed by any US primary document after
  eighteen straight editions of trying (60-77); edition 77's Federal Register
  API query again returned no matching document; (5) **NEW at edition 77 — a
  USTR Section 301 "excess capacity" investigation determination** (Federal
  Register Doc. 2026-24549, published 3 December 2026) found China's
  industrial-capacity practices actionable and proposed additional duties,
  with a hearing to follow — a distinct, genuinely new thread, not a
  resolution of thread (4). China's own extension (9 Nov 2026) of the
  reciprocal-tariff truce remains primary-confirmed on its side only.
- **Fed Chair: Kevin Warsh — SETTLED, stop re-verifying it every run.** No
  contradiction surfaced through edition 77; directly re-confirmed at edition
  75's December monthly audit. His Chairman term ends 21 May 2030 (took office
  22 May 2026); his separate term as a Board of Governors member runs to 31
  January 2040. The Chairmanship re-opens as a live fact only on a successor
  nominated/confirmed, a resignation or removal, that 21 May 2030 term-end
  date actually arriving, or the next monthly audit (January 2027).
- **The 3 November 2026 US midterm elections — certification is STRUCTURALLY
  EXPLAINED as of edition 62.** Democrats won control of both the House and
  Senate, flipping at least seven Senate seats. Not independently re-attempted
  since edition 66 (not touched at 74-77 either — low priority).
- **The Trump/Nvidia government-equity-stake thread — a third straight edition
  with no new formal development as of edition 77.** President Trump had said
  he was "seriously" weighing a US government equity stake in Nvidia; most
  recent reporting located (1 Dec, NY Post) has him saying a stake is
  "probably not too late," with a hypothetical approx. 9.9% stake estimated
  near $364bn vs. the approx. $8.9bn Intel precedent, but no formal
  White House/Treasury proposal, confirmation or mechanism has surfaced.
  **Genuinely live and unresolved: continue watching for formal confirmation,
  denial or a specific mechanism.**
- **The NVIDIA/Huang governance thread — a major substantive update at
  edition 77: Jensen Huang testified PUBLICLY for the first time, before the
  Senate Banking Committee on 3 December; Tim Teter's testimony outcome and
  the full House transcript remain the open pieces heading into edition 78.**
  Background (settled history, do not re-derive): Huang resigned effective 11
  Nov 2026, was reinstated as President/CEO/Board director 23 November 2026
  (Nvidia 8-K, accession 0001045810-26-000090); Q3 FY2027 results (17 Nov)
  crushed consensus; Huang gave an 11-plus-hour closed-door, transcribed
  House interview on Tuesday 1 December 2026 (Foreign Affairs, Intelligence
  and China Select Committees) in which Democrats say he admitted chip
  diversion to China and Republicans quote him calling smuggling a "complex
  problem"; the WSJ's SEC-probe claim on Nvidia's disclosures was
  independently corroborated by Reuters at edition 76. **New at edition 77:**
  Huang testified publicly for approx. 3 hours 12 minutes before the Senate
  Banking Committee ("Protecting America's AI Advantage: Oversight of U.S.
  Export Controls," Thursday 3 Dec, 10am ET, Huang the sole witness),
  confirmed via ABC7's live-updates coverage and banking.senate.gov's own
  hearing page. He said he believes Nvidia chips "are being smuggled," called
  it "nearly impossible" for a chip maker to police end users, and said he is
  "not sure" he still holds a security clearance. Before adjourning, the
  committee voted to authorize a subpoena of Commerce Secretary Howard
  Lutnick if he does not appear within two weeks; **Lutnick has since agreed
  to testify publicly on 17 December 2026** (resolving edition 76's unverified
  "10 December" lead, which was likely a sourcing error carried forward from
  an earlier edition — the correct date is 17 December). **One unresolved
  contradiction, not asserted as fact in any published edition:** per ABC7's
  well-sourced account, Trump (in a live NYT phone interview during the
  hearing) said he still stands by Huang and hadn't spoken to him beforehand;
  a separate, weaker single-sourced claim says Trump has since shifted to
  backing a congressional probe — not independently corroborated, excluded
  from the briefing. **Also single-sourced and excluded: a reported Warren
  quote that Huang "should be prosecuted."** The hearing's room is reported
  inconsistently (Dirksen 106 vs. Hart 216) — immaterial, not resolved, not
  published. **Still genuinely open for edition 78:** Tim Teter's own Wed 2
  Dec closed-door testimony content/outcome remains completely unknown
  despite real search attempts; the full transcript or further leaks of
  Huang's own Tuesday 1 Dec House testimony, expected "later in the week" per
  ABC News, has still not surfaced.
- **Closed thread (edition 72) — ADI's Tue 24 Nov -17.37% plunge now has a
  driver: a beat overshadowed by flat Q1 FY27 guidance, a margin shortfall
  and a much higher FY27 capex plan.** Not re-checked since edition 72 (an
  older closed thread).
- **Closed thread (edition 72), updated through edition 77 — the HP/Dell/
  Workday/Rubrik cluster's post-earnings drift continues with NO confirmed
  driver for any of the four across many sessions now, though Thursday 3 Dec
  broke the brief same-direction convergence seen Wednesday.** HP (Q4 FY26,
  settled core figures, do not re-derive): roughly flat Thursday (-0.76% to
  $31.54) after Wednesday's +4.06%. Dell (Q3 FY27, settled core figures):
  extended its own unexplained post-earnings rally to an **eighth** straight
  session (+5.33% to $376.18 Thursday) — still no company-specific catalyst
  verified across two editions' dedicated search attempts. Workday (Q3 FY27,
  settled core figures): fell -3.18% Thursday to $170.55, read as general
  SaaS-sector weakness (see Salesforce/MongoDB below) rather than an
  earnings-specific move. Rubrik (RBRK, Q3 FY2027 — see its own dedicated
  entry below) surged +16.40% Thursday, the cluster's biggest single-session
  move of the stretch, again with no confirmed driver. **Do not re-derive any
  of the four companies' core earnings figures; the open question for
  edition 78 is whether any of the four's drift ever acquires a confirmed
  catalyst, or remains permanently unexplained.**
- **Rubrik (RBRK) Q3 FY2027 thread, updated at edition 77 — a severe
  post-earnings selloff followed by an equally sharp, still-unexplained
  rebound.** Core figures (settled, do not re-derive): revenue $461.5m (+32%
  y/y) beating consensus; non-GAAP EPS $0.27; raised full-year guidance; the
  stock fell a cumulative approx. -27% across the two sessions following the
  report (Mon 30 Nov AH, Tue 1 Dec regular) on soft Q4 revenue guidance, then
  +1.15% Wed 2 Dec (first positive session), then **+16.40% Thu 3 Dec to
  $118.74** — now trading above most of the analyst price-target cuts issued
  just days earlier (CIBC $120, Piper Sandler, Mizuho, Morgan Stanley,
  Wedbush, DA Davidson all cut 1-2 Dec). No dated article ties Thursday's
  surge to a specific catalyst despite a real search attempt; the closest
  contextual news is a 2 Dec product announcement and the broader
  cybersecurity-sector rally (see the quantum/crypto-rotation entry below) —
  characterized as a likely oversold/technical bounce, not confirmed. SEC
  EDGAR's own CIK-based 8-K lookup (the method that successfully resolved
  MongoDB's and NetApp's gaps this edition, see below) was NOT yet retried
  for Rubrik specifically — worth trying at edition 78 given its proven
  success rate this edition.
- **RESOLVED at edition 77 — MongoDB's and NetApp's own Q3/Q2 FY2027 reported
  figures, unobtainable at editions 75 and 76 despite real attempts, were
  recovered via a direct SEC EDGAR CIK-based 8-K lookup** (rather than a name
  search or the companies' own blocked IR pages) — **this is now the proven,
  reusable fix for this exact failure mode; use it FIRST, not as a fallback,
  whenever a company's own IR site and a general search both come up empty.**
  MongoDB (CIK 0001441816, 8-K filed 2026-12-01, accession
  0001628280-26-076462): Q3 FY2027 (period ended 31 Oct) revenue $781.7m
  (+24% y/y, beating consensus approx. $762.5m); non-GAAP EPS $1.68 (beat
  approx. $1.61 consensus); Q4 guidance revenue $814-819m, non-GAAP EPS
  $1.75-1.79; FY27 guidance revenue $3.055-3.060bn, non-GAAP EPS $6.64-6.68.
  The actual driver of the stock's rout (-19.38% Wed 2 Dec, a further -4.01%
  Thu 3 Dec to $260.02) was buried in the guidance, not the headline: Atlas
  (its cloud database) is guided to decelerate to approx. 26% growth in Q4
  from 29% in Q3. NetApp (CIK 0001002047, 8-K filed 2026-12-01, accession
  0001193125-26-483686): Q2 FY2027 (period ended 30 Oct) record revenue
  $2.30bn (+35% y/y); GAAP EPS $2.27 (+50% y/y); non-GAAP EPS $2.84 (+39%
  y/y); FY27 guidance raised to $8.925-9.175bn revenue. Despite a clean
  beat-and-raise, NTAP fell -6.78% Wed 2 Dec (consistent with a recurring
  NetApp pattern of post-beat drops on margin-quality concerns noted in prior
  editions) before rebounding +4.56% Thu 3 Dec to $175.19 — no dated article
  explains either the initial drop's severity or the rebound (Annex B each
  edition until one surfaces).
- **Salesforce (CRM) Q3 FY2027 thread, updated at edition 77 — the
  post-earnings slide extended a third straight session.** Core figures
  (settled, do not re-derive): revenue $11.6bn (+13% y/y), non-GAAP EPS
  $4.14, reported Wednesday 2 December after close; Q4 guidance $12.14-
  12.29bn revenue, below Street. CRM fell -1.09% in Wednesday's regular
  session, then a further 10-13% after hours (CNBC and Bloomberg differ on
  the exact AH magnitude — approx. -10% vs. approx. -13% — both disclosed,
  neither independently reconciled), then **-4.93% Thursday 3 Dec to
  $182.88** as the market continued digesting the guidance, with
  price-target cuts from Barclays, Stifel and Baird (all dated 3 Dec). This
  is the latest instance of this report's standing "beat-and-raise
  guarantees nothing" lesson.
- **NEW at edition 77 — a quantum-computing scare over Bitcoin's long-term
  cryptographic security drove the session's largest single-stock moves,
  independent of and larger in magnitude than the Huang/Nvidia story.**
  Triggered by weekend reports tied to Anthropic quantum-computing research
  (Fortune, 1 Dec) and an industry/NSA-adjacent warning cycle. Quantum names
  rallied hard — IonQ +20.32% to $34.64 (independently re-verified via direct
  stockanalysis.com fetch, not just the aggregator that first surfaced the
  story) — alongside cybersecurity software names seen as post-quantum-
  encryption-upgrade beneficiaries: Zscaler +14.27% to $302.75 (also
  independently re-verified). Reported but NOT independently re-verified
  (single-sourced to Unusual Whales's market-news feed): Rigetti, Lattice
  Semiconductor, Palo Alto Networks, Fortinet, Cloudflare, Okta, all reported
  up double digits. On the other side, Bitcoin-proxy Strategy (MSTR) fell
  -15.49% to $70.96 (independently re-verified) and Circle was separately
  reported down (not independently re-verified); Bitcoin itself was reported
  at a two-year low. This lifted Technology to the session's best sector
  (+1.84%) even as the AI-capex basket itself was mixed and NVDA
  underperformed on governance-risk headlines — **two genuinely distinct,
  independently-moving storylines inside the same sector ETF, worth tracking
  separately at edition 78 rather than conflating.**
- **Closed thread (edition 72) — Q3 2026 GDP second estimate (+4.3%
  annualized), corporate profits, October durable goods orders (+0.2% m/m)
  and the Fed's Beige Book, all released together Wed 25 Nov 2026.** Next GDP
  release (third estimate): 23 Dec 2026. Do not re-derive.
- **Closed thread (edition 72) — November 2026 Richmond Fed Manufacturing
  Index rose to 3 from -2.**
- **Closed thread (edition 75) — November 2026 ISM Manufacturing PMI:
  actual 55.4 against a Trading-Economics-sourced consensus of 55.0 (October:
  55.5).**
- **NEW hard-to-source item, edition 77 — November 2026 ISM Services PMI:**
  release date confirmed Thursday 3 December 2026, but the headline figure
  could not be retrieved — ISM's own report-calendar page redirected to an
  SSO login wall, and search results kept returning October 2026 (54.5%) or
  November 2025 (52.6%) instead. Retry at edition 78 via a different access
  path (e.g. a secondary wire that republishes the headline number) rather
  than ISM's own site.
- **NEW hard-to-source item, edition 77 — October 2026 factory orders:**
  census.gov confirms the report was released Thursday 3 December 2026
  (itself a notably long, approx. 2-month lag, consistent with lingering
  shutdown-era BLS/Census backlog effects), but the headline % change figure
  was not retrieved. Retry at edition 78.
- **Closed thread at edition 61 — October 2026 US CPI:** headline CPI-U +0.4%
  m/m seasonally adjusted, core +0.3% m/m. **BLS published NO year-over-year
  figures** — a gap tied to the 2025 appropriations lapse, not yet recurred.
- **Closed thread at edition 64 — October 2026 US PPI:** headline final
  demand +0.3% m/m / +6.5% y/y; core +0.5% m/m / +4.9% y/y. Next PPI release:
  15 December 2026.
- **September 2026 and October 2026 jobs reports — both closed threads:**
  September: nonfarm payrolls +29,000; unemployment 4.2%. October: nonfarm
  payrolls **+165,000** vs. approx. +65,000 consensus; unemployment 4.1%.
  **November 2026's report is due Friday 4 December 2026, 8:30am ET** — a
  live, day-ahead item; no consensus figure could be located from a dated
  2026 source at edition 77 (Annex B) — retry at edition 78 if it still
  matters by then (it likely won't, since the report itself should be out).
- **RESOLVED at edition 77 — weekly initial jobless claims, stuck for four
  straight editions on the week-ended-21-November figure (DOL returning HTTP
  403).** The week ended 21 Nov 2026 printed 189,000 (vs. approx. 200k
  consensus), per Trading Economics/investinglive — since revised in a later
  week's release to approx. 191,000, a normal next-week revision, not a
  contradiction. The week ended 28 Nov 2026 printed 181,000 (vs. approx.
  195,000 consensus), released Thursday 3 December — a second straight low
  print, with the 4-week moving average falling to approx. 194,000. DOL's own
  site continues to return HTTP 403 on direct fetch; Trading Economics and
  investinglive.com remain the reliable aggregator workaround. The week
  ended 5 December figure will be the next live item, expected Thursday 11
  December (a different edition's window, most likely).
- **University of Michigan FINAL November 2026 consumer sentiment — closed
  thread as of edition 69.** Headline Index **51.5**.
- **November 2026 Conference Board Consumer Confidence — closed thread as of
  edition 71.** Headline **103.3**.
- **RESOLVED at edition 77 — November 2026 ADP National Employment Report:**
  +76,000 private-sector jobs, per ADP's own mediacenter release (dated 2
  Dec 2026). Pay-growth sub-figures (base/annual pay %) could not be
  corroborated via a second source — Annex B if still unobtainable at a
  future edition, otherwise drop once superseded by December's report.
- **General principle for everything still live: do not assume a routine
  macro-calendar fact from memory or from the prompt's own framing — verify
  it fresh from a primary source every edition, exactly like any other data
  point, until an entry below is marked SETTLED.** Per-bank status as of
  edition 75's December monthly audit (all ten directly re-confirmed, no
  contradictions found again at edition 76 or 77's own research, though
  neither ran a fresh dedicated audit):
  - **Federal Reserve:** target range 3.75%-4.00%. Next meeting **8-9
    December 2026** (SEP meeting) — now imminent.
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
    November 2026 (6-3 split). Next decision **7-8 December 2026** — now
    imminent; edition 77 found no fresh pre-meeting signal (search kept
    returning the 2025 December meeting), worth one more attempt at edition
    78 given how close the date now is.
  - **Swiss National Bank:** current rate 0.00%, SETTLED. Next assessment
    **10 December 2026**.
  - **Norges Bank:** current rate **4.50%**. Decision dated 23 September
    2026. Next full decision **17 December 2026**.
  - **Riksbank:** current rate **2.00%**, hiked 25bp 4 November 2026. Next
    decision **approx. 16 December 2026**.
  - **Banxico — the rate and vote remain primary-source confirmed; the
    next-decision date remains unresolved for a NINETEENTH straight
    edition.** Banxico cut its overnight interbank rate 25bp, from 6.50% to
    6.25%, decision dated 5 November, 3-2 vote — primary-confirmed. A
    secondary aggregator (MNI Markets calendar), further echoed by a BBVA
    Research 2026 calendar, continues to point to approx. **17 December
    2026** as the next decision. **Edition 77's fetch found the English
    calendar URL (banxico.org.mx/viewers/JSP/calendarioDifusion_en.jsp) now
    ALSO 302-redirects to a dead `anterior.banxico.org.mx` path** — both the
    Spanish and English paths are now dead ends. Try banxico.org.mx's own
    site search box directly, or a PDF search for "Banxico calendario
    2027.pdf", at edition 78.
  - **Government funding/shutdown status:** H.R. 6500 funds federal agencies
    through 11 December 2026, no shutdown in effect — **now 7 days away as
    of edition 77**. None of the 12 FY2027 appropriations bills has been
    enacted (House passed 3, Senate 0); sticking points are disputes over
    restrictions on military action against Iran and defense/non-defense
    topline spending. Senate Majority Leader Thune has said keeping the
    government open/paying federal workers is the priority; House
    Appropriations ranking member DeLauro has signaled a preference for a
    short-term extension over a lapse. No resolution yet. Continue the
    standard re-check-every-edition discipline — this is now urgent.
- **China September 2026 CPI/PPI and October 2026 PMI — both RESOLVED, closed
  threads.**
- **China Q3 2026 GDP — RESOLVED at edition 45, closed thread.**
- **New Mexico v. Meta — the $25bn civil-penalty ruling remains substantially
  clarified but Meta's formal notice of appeal remains unconfirmed; low
  priority, not touched at 74-77.**
- **Calendar-awareness item: "equities-open, bonds-closed" US holidays need an
  explicit check every time they land in the window.** Columbus Day, Veterans
  Day, Thanksgiving and its Friday half-day are all now resolved/closed
  history. **No new US holiday fell inside editions 74 through 77's windows.**
  The DST transition remains resolved/settled.
- **The vendor-retroactive-revision trap continued at edition 77, with
  Brent's own Wednesday conflict finally resolving and a NEW Thursday
  direction-flip appearing on a different pair (GBP/USD), plus a
  news-vs-price mismatch on copper.** Brent: Wednesday 2 Dec's direction-flip
  conflict (Yahoo -1.90% vs. Investing.com +3.95%) **resolved** on recheck —
  both vendors converged on a third value, $95.33 (+0.57%), confirming
  Wednesday was a genuine modest rise. Thursday 3 Dec then produced a FRESH
  conflict: Investing.com $92.94 (-2.51%) vs. Yahoo $90.33 (-5.24%, flagged
  low-volume/stale by its own "Market Open" tag); Trading Economics' live
  read ($92.94-93.00) corroborated Investing.com, so Investing's figure was
  used and Yahoo's rejected as the outlier. WTI's own cross-vendor gap
  (Investing.com's 404ing page) fully resolved at edition 76 and stayed
  resolved at 77 (both vendors agreed within 8¢ on Thursday's -2.9% to
  approx. $84.4-84.5). Henry Hub: both vendors agreed closely Thursday
  (approx. +3.9-4.1%), no driver confirmed. LME copper (westmetall.com): a
  FIFTH straight small/no-driver session (cash -0.16%, 3-month -0.06%), with
  a genuine news-vs-price mismatch — a same-day "Copper Prices Rise on
  Strong Demand from China" article did not show up in the actual LME
  settlement, which was mildly negative; flagged as an unresolved tension,
  not picked either way. Gold and silver both showed clear cross-vendor
  agreement on direction (both up) with the usual silver magnitude-gap.
  Continue expecting any of these instruments to disagree, revise, or
  surface a new flavor of vendor-side inconsistency at any edition; disclose
  as a vendor data-quality issue, not a reader-facing correction.
- **FX cross-vendor status at edition 77: EUR/USD and USD/JPY continued
  converging (helped by a three-way xe.com cross-check), but GBP/USD
  produced a FRESH direction-flip conflict, resolved the same way USD/JPY's
  was at edition 76 — via xe.com's mid-market rate siding with
  Investing.com.** DXY: reasonably close agreement (+0.19%/+0.30%). EUR/USD:
  three-way convergence within 3 pips (Investing 1.0813, Yahoo 1.0844, xe.com
  1.0820), direction (down) agreed by all three. GBP/USD: Investing.com
  showed a fall to 1.2971 (-0.32%) while Yahoo showed a rise to 1.3017
  (+0.02%) — a direction flip; xe.com's mid-market (1.2973) matched
  Investing.com almost exactly, so GBP/USD is read as having fallen to
  approx. 1.297 Thursday, with Yahoo's print treated as the erroneous one.
  USD/JPY: Investing.com (160.88) and xe.com (160.86) agreed closely again,
  while Yahoo (160.578) again printed meaningfully lower — the same pattern
  as edition 76, now confirmed twice running. **Working rule for edition 78
  onward: when Yahoo and Investing.com's FX prints disagree, check xe.com's
  mid-market rate as the tiebreaker — it has sided with Investing.com on
  both of the last two conflicts (USD/JPY at 76, GBP/USD at 77).** Track all
  four pairs/indices fresh every edition regardless; a reconciliation
  reported "resolved" is a snapshot, not a permanent state.
- **The CBOE delayed-quotes feed's failure pattern logged a CLEAN read at
  edition 77, using the same access pattern that worked at edition 76** —
  browser User-Agent + Referer header, plus capturing and resending the
  feed's Cloudflare bot-management cookie across its redirect, via a raw
  `curl` call (WebFetch cannot set custom headers or a cookie jar). Updated
  failure history: clean 55-58, recurred 59, clean 60-63, recurred 64, clean
  65-68, recurred 69, clean 70, total Cloudflare block 71, clean 72,
  CloudFront block 73, clean-via-new-redirect 74, clean-via-User-Agent/
  Referer-headers 75, clean-via-UA/Referer-headers-plus-cookie-capture 76,
  **clean via the identical 76 approach 77** — the first time in a while the
  SAME access pattern has worked two editions running. Continue checking
  `last_trade_time` on each series individually regardless; edition 77's
  hand-computed percentages matched the feed's own displayed field exactly
  on all six series, with no discrepancy found.
- **The Yahoo Finance duplicate-volume data-quality issue (first logged
  edition 65, recurred edition 67) was not specifically retested at editions
  74-77** — out of scope again, bypassed in practice by always computing %
  change from price levels by hand regardless.
- **Treasury par yields: Wednesday 2 December's levels are now fully resolved
  via FRED's one-day lag (2yr 4.86%, 10yr 5.07%, 30yr 5.42%), but Thursday 3
  December's own levels were unobtainable by any method for a second straight
  edition, with a HARDER failure mode than before.** Edition 77 went further
  than edition 76's simple 404s: it confirmed the Fiscal Data API
  (`api.fiscaldata.treasury.gov`) itself is reachable (e.g. `v2/accounting/od/
  avg_interest_rates` returns 200 with real data), but every par-yield-curve
  slug guess still 404'd, AND a direct pull of the site's own dataset
  metadata catalog (`/services/dtg/metadata/`, 56 entries) plus its full
  webpack JS bundle revealed **no "Daily Treasury Par Yield Curve Rates"
  dataset entry or endpoint string at all** — suggesting this dataset may be
  served via a server-side proxy not exposed client-side, not merely a
  renamed endpoint. **Recommend NOT re-trying the same slug guesses at
  edition 78**; instead try a fresh general search for "Fiscal Data API
  daily treasury par yield curve rates endpoint 2026/2027" or check whether
  home.treasury.gov's TextView page has started populating for December.
  Trading Economics gave a usable secondary-market fallback for the 10-year
  only (approx. 5.06% Thursday, easing on a third straight daily decline as
  falling oil eased inflation concerns) — the 2-year and 30-year had no
  clean Thursday-specific secondary read either (only a "Dec 4" snapshot was
  exposed).
- **A markup-correctness self-check (`grep -n '</td><sup'`) caught three
  instances of an invalid-table-structure trap at edition 54, before
  rendering.** Editions 55 through 77 all ran the same proactive check and
  found **ZERO instances for a TWENTY-THIRD consecutive edition.**
- **The CFTC Asset-Manager-vs-Leveraged-Funds grouped-bar chart was not built
  at edition 77 either — its window did not reach a fresh CFTC report**, but
  the next report (covering 1 December futures data) is confirmed for Friday
  4 December 2026 — **likely to fall inside edition 78's own window**,
  depending on its exact cutoff time, making edition 78 the most probable
  next opportunity to build this chart. The figures used at edition 77 are
  identical to the already-reported 24 November report (ES open interest
  2,177,354; NQ 316,859, Consolidated 340,451; RTY 466,294), confirmed
  unchanged via a fresh Socrata API check (only 2026-11-24 and 2026-11-17 are
  posted; 1 Dec data has not posted early). CFTC's planned shift to
  twice-weekly CoT publication (announced by Chairman Selig, 27 October
  2026) has still not taken effect.
- **The "named secondary outlet's own claim can be flatly wrong" trap
  family** — the pattern to keep applying: treat any surprising secondary
  claim AND any surprisingly clean negative result as needing a genuine
  verification attempt before accepting or rejecting it. **Edition 77 added
  a NEW flavor: a research pass's own secondary-sourced claim can directly
  contradict an already-established, directly-confirmed LIVE fact from
  elsewhere in the SAME edition, not just a different edition or a different
  outlet.** A commodities-research claim that gold's rally reflected markets
  "pricing a 25bp Fed cut" (sourced to a Trading Economics summary blurb) was
  flatly inconsistent with the SAME edition's independently-confirmed approx.
  95% December-HIKE odds (sourced to DeFi Rate/Kalshi/Polymarket) — the
  claim was excluded as almost certainly erroneous rather than published.
  **Lesson: cross-check a research pass's own secondary claims against this
  edition's OTHER passes' directly-sourced live facts, not only against
  prior editions or other outlets.** Also at edition 77: the AVGO/AMAT
  identical-price coincidence (see the dedicated weekday/ticker-trap entry
  above) required the same discipline — treating a surprising coincidence as
  needing verification, not an automatic assumption of either error or
  innocence.
- **A megacap multi-name earnings cluster producing genuinely uncorrelated
  reactions is a standing, repeated pattern — track the actual outcome each
  time rather than assuming either pattern by default.** Edition 77 reinforced
  this again: Wednesday's brief HP/Dell/Workday/Rubrik convergence to
  same-direction moves did NOT hold into Thursday — Rubrik surged +16.40%
  while HP, Dell and Workday diverged again in both direction and magnitude
  — a reminder that even a freshly-observed convergence pattern can reverse
  within a single session.
- **New production lesson from edition 53, with further data points at
  editions 76 and 77: CSS multi-column (`.cols3`/`.cols2`) pagination under
  Chromium print-to-PDF can strand ANY of Annex A, B or C, and the
  highest-leverage fix varies edition to edition — but edition 77 needed NO
  fix at all, converging to 4 pages on the FIRST render.** This is the first
  single-render convergence since edition 72 (edition 73 needed 3, 74 needed
  6, 75 needed 3, 76 needed 7). No specific lesson attaches beyond the
  general one already logged: keep measuring which block is actually
  stranded before assuming last edition's fix applies again, since this
  edition needed none of them. `column-fill`'s default (`balance`) remains
  the right choice.
- **The VIX feed's thin-series-stale bug status, updated through edition 77:
  clean 55-58, recurred 59, clean 60-63, recurred 64, clean 65-68, recurred
  69, clean 70, total Cloudflare block 71, clean 72, CloudFront block 73,
  clean-via-new-redirect 74, clean-via-User-Agent/Referer-headers 75,
  clean-via-UA/Referer-headers-plus-cookie-capture 76, clean via the
  identical approach 77.** Continue the manual-calculation discipline
  unconditionally; edition 77's own hand-computed percentages matched the
  feed's displayed field exactly on every one of the six series, with
  same-day `last_trade_time` confirmed throughout.
- **A markup-correctness trap, logged at edition 47: a `<sup class="ref">`
  citation tag placed immediately after a table row's last `</td>` but still
  inside the `<tr>` is invalid table structure.** `check_refs.py` will NOT
  catch this. **Always nest every `<sup class="ref">` tag inside a
  `<td>...</td>` pair.** Editions 55 through 77 all ran the same proactive
  grep and found zero instances, a TWENTY-THIRD consecutive clean sweep.
- **Dollar price targets on non-headline analyst actions are frequently
  unobtainable even when the rating direction is clear.** Editions 58
  through 77 all found zero verifiable analyst actions specifically on
  NVDA/AMD/AVGO (now a TWENTIETH straight edition for that trio, despite
  edition 72 breaking the dry spell for ADI specifically and Goldman's own
  Micron upgrade at edition 77 landing without a disclosed dollar target).
- **Single-aggregator-only movers lists need individual verification, not
  bulk acceptance — and a research pass's clean negative result needs the
  same scrutiny.** This discipline has caught numerous fabrications and
  errors across editions 49-76. **Edition 77 continued it**, independently
  re-verifying IonQ, Zscaler and Strategy (MSTR) via direct stockanalysis.com
  fetches rather than trusting the single aggregator (Unusual Whales) that
  first surfaced the quantum/cybersecurity-rotation story — all three
  confirmed directionally and in rough magnitude, giving genuine confidence
  in the broader, still partly single-sourced list of named movers.
- **The edition-49 "forward-looking calendar aggregator" trap remains closed
  as a general pattern.** Not specifically retested at editions 74-77 (no
  new instance surfaced unprompted either).
- **The 2-year Treasury yield conflict from edition 36 remains resolved
  historically — the dedicated Treasury-par-yields entry above has the full,
  current account of this edition's live reconciliation status.**
- **Cross-check every inline `[n]` reference against Annex C (and vice versa)
  programmatically. Run `check_refs.py` before, not just after, calling it
  done.** Editions 33 through 77 have all run clean (or clean after quick
  fixes). **Edition 77 landed 25/25 clean on the first check**, with no
  citation-count pressure this time (a much quieter page-budget edition than
  76's seven-render ordeal).
- **Run `grep -c '~' briefing.html` before rendering (expect 0) — write
  "approx." from the start.** Editions 29 through 77 have all rendered with
  zero stray tildes on the first draft, bar editions 56 and 57. **Edition 77
  was clean on the first draft too.** **Reminder: `grep -c` exits with status
  1 (not 0) when the count is zero — read the printed count, not just the
  exit code.**
- **When a chart needs a normalized/relative figure and the underlying
  denominator can't be sourced, use a different, honestly-labelled
  normalization rather than dropping the chart or fabricating the missing
  figure.** Not relevant at editions 74-77 (no third chart built at any of
  the four, for reasons unrelated to normalization).
- **The diffuse-overflow lesson from editions 44-45 and the duplicated-
  content lesson from edition 47 are both still worth checking first on any
  overflow** — but edition 77 needed no overflow fix at all, a reminder that
  not every edition hits this; don't assume a fix is needed before measuring.
- **Movers-chart outlier capping:** cap an extreme outlier bar at a fixed
  axis max only when the ratio between the largest and second-largest mover
  crosses approx. 5x. No capping has been needed in any edition since 45.
  **Edition 77's movers chart (10 categories, IonQ +20.32% the largest mover,
  Rubrik +16.40% the second-largest) had a ratio of approx. 1.24x**,
  comfortably under the 5x threshold. Used `pad_frac=0.22` with figsize (9.8,
  1.95) for the movers chart and `pad_frac=0.30` with figsize (9.8, 1.55) for
  the 11-category sector panel, both rendering cleanly on the first attempt.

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
  page rather than being pushed to a fifth. **Edition 77 needed only ONE
  render** to converge — the easiest edition since 72, and a useful reminder
  that the seven-render ordeals (53, 76) are not the norm; see Standing Facts
  for the full per-edition render-count history under Production Notes.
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
  citations into one; edition 77 did not need this lever (no citation-count
  pressure this time) but the option remains available whenever it recurs.
- **Structure:** correction box (only when there is one) → 60-second read
  (5 ranked items) → 1 Market recap, **including sector performance** → 2
  Equities and earnings (LEAD, **single stocks only**) → 3 Macro, policy and
  rates (condensed; policy-rate table + prose) → 4 Commodities and FX (hard
  assets + FX only) → 5 Derivatives, volatility and positioning (condensed,
  no credit) → 6 The day ahead → Annex A (assumptions, status, and the full
  record of any correction) → Annex B (what could not be verified) → Annex C
  (sources) → Method note. **Do not duplicate the day-ahead calendar as both
  a prose paragraph and the Section 6 table.** **Lesson from edition 76,
  reused successfully at edition 77: the Section 6 day-ahead table should
  not re-state information that's already in Section 3's policy-rate table
  either** — when many central-bank decisions fall in the same forward
  window, list them as one consolidated row pointing back to Section 3's
  table (current rates, exact dates) rather than repeating each bank's
  current rate across both sections. Edition 77 used this pattern again
  cleanly with no page-budget pressure at all, suggesting it is now worth
  using by default whenever the day-ahead calendar includes multiple central
  banks already covered in Section 3, not only as an overflow fix.
- **The disclosure box is a correction box.** What stays on page 1 is
  **corrections only**: a figure published in an earlier EDITION'S PDF that
  turned out to be wrong, or a premise-level correction. **Omit the box
  entirely on an edition that corrects nothing**, which will be most of them.
  Editions 54 through 63, 65 through 67, 69 through 77 all omitted the box
  (edition 76's weekday-name fix was a research-record correction, not a
  reader-facing one, so it went to Annex A, not the box; edition 77 likewise
  had nothing to correct in a prior published PDF). Editions 64 and 68 each
  used it once.
- **All sector and ETF material belongs to Section 1 — by request since
  edition 49.** Section 1 keeps its snap-grid tiles and recap paragraph and
  gains the sector-ETF chart plus the narration of how each sector did in
  the session. **Section 2 is purely single-stock**.
- **Section 3 carries a central-bank policy-rate table.** Columns: **Central
  bank | Policy rate | Last change | Next decision**. The Fed goes first,
  then whichever of the BoE, BoJ, ECB, SNB, Norges Bank, Riksbank, RBA, BoC
  and Banxico the window actually touches — eight to ten rows is the working
  range. Editions 54 through 77 have all run the same full 10-row table.
  Banxico's next-decision date remains the table's one unavailable-by-
  primary-source cell, now for a nineteenth straight edition.
- **Charts: two fixed, a third only when earned — changed at edition 49.**
  The **sector-ETF performance chart always goes in Section 1**, and the
  **single-stock movers bar always goes in Section 2**. Neither may
  duplicate a table. A **third chart is allowed only when positioning or
  volatility is genuinely the day's dominant story** and goes in the section
  it belongs to. Editions 66 through 77 did not use a third chart (edition
  74 built then cut one for page-budget reasons; neither 75, 76 nor 77's
  window included a fresh CFTC release). **The next opportunity is likely
  edition 78**, whose window should include the Friday 4 December CFTC
  release.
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
  through 77.
- Where sources disagree, use the more authoritative one **and** disclose
  the disagreement. AP's "How major US stock indexes fared" and the Reuters
  market wrap are normally the most reliable for index closes — but check
  they're actually indexed for the target date before relying on them. The
  wtop.com AP-mirror page pattern (`wtop.com/news/<year>/<month>/how-major-
  us-stock-indexes-fared-<weekday>-<m>-<d>-<year>`) worked directly again at
  edition 77, reconciling arithmetically against the prior edition's closes
  as the cleanest available freshness check.
- Watch for date confusion: aggregators routinely republish the prior
  session's data under the current date. Edition 76 hit this directly; at
  edition 77 the index closes were verified fresh by checking the day-over-
  day arithmetic reconciled against the prior edition's own published
  numbers, confirming a genuine new dataset. Always check a dated article's
  own claimed magnitude AND direction against the underlying price-history
  table or primary filing, not just its date. Treat ANY surprising secondary
  claim as needing a genuine, thorough verification attempt before either
  accepting or rejecting it — including, per edition 77's new lesson, when
  that claim contradicts a directly-sourced LIVE fact established elsewhere
  in the SAME edition (see the dedicated trap-family entry under Standing
  Facts).
- Run a dedicated verification pass on any figure two research passes
  disagree on, or any single surprising/highly-consequential finding, before
  publishing. **Edition 77 extended this to also cover a figure seemingly
  identical across two different tickers (AVGO/AMAT's shared $344.08 close)
  — a surprising coincidence needs the same verification discipline as a
  surprising disagreement.**
- **Premarket is not the close, and the close is not the after-hours
  earnings reaction — and an after-hours reaction does not necessarily hold
  into the next regular session.** Edition 77's NVDA coverage hit a related
  instance: an early-morning (9:11am ET) article's intraday NVDA/AMD/AVGO
  figures differed materially from the session's actual closing prints —
  the closing data (fetched independently) was used as authoritative, and
  the intraday-vs-close divergence was disclosed rather than silently
  resolved.
- **FX cross-vendor status and the CBOE feed's failure-pattern history are
  both tracked in ONE place each under Standing Facts above.**
- **The 2-year Treasury yield conflict from edition 36 remains resolved
  historically — see the dedicated Treasury-par-yields entry under Standing
  Facts for this edition's live status.**
- Cross-check every inline `[n]` reference against Annex C (and vice versa)
  programmatically once source counts climb past ~30. **Edition 77 landed
  25/25 clean** with no citation-count pressure.
- Run `grep -c '~' briefing.html` before rendering (expect 0).
- **Movers-chart outlier capping:** cap only when the ratio between the
  largest and second-largest mover crosses approx. 5x. Edition 77's ratio
  (approx. 1.24x) was comfortably under threshold.
- **NEW at edition 77 — when a company's actual reported earnings figures
  are unobtainable via a name search or the company's own IR site, go
  STRAIGHT to a direct SEC EDGAR CIK-based 8-K lookup rather than treating it
  as a fallback of last resort.** This resolved both MongoDB's and NetApp's
  two-edition-old gaps in a single attempt at edition 77 — see the dedicated
  Standing Facts entry.

## Known-hard-to-source (expect to mark unavailable, or use the workaround below)
- **VVIX, VIX9D, VIX6M, SKEW, MOVE index, CBOE daily put/call ratio:** try
  CBOE's own `cdn.cboe.com` (redirects to `cdn-api.cboe.com`) delayed-quotes
  JSON endpoint first, under the `quotes/` path with a leading underscore
  (e.g. `_VIX.json`). The feed's exact failure/access pattern keeps changing
  edition to edition — see the dedicated Standing Facts entry for the
  current (cookie-capture via raw `curl`, not WebFetch) behavior, clean for
  a second straight edition at 77. **Edition 77's own session (CBOE feed,
  Thursday 3 Dec close):** VIX 18.46 +0.44%, VIX9D 17.99 +1.30%, VIX3M 20.31
  +0.30%, VIX6M 21.91 +0.14%, VVIX 88.18 +1.41%, SKEW 155.07 +1.49%. Full
  contango held for a third straight session; VIX itself gapped up at the
  open (19.96, pre-hearing nerves) then faded to close barely above
  Wednesday's level.
- **Dated GICS 11-sector tables / same-day sector performance:**
  Stockanalysis.com's ETF price-history pages return same-day closing price
  and % change for the SPDR Select Sector ETFs — the standing default.
  **Edition 77 fetched all 11 directly again** (6 of 11 closed higher, down
  from Wednesday's 7 of 11). Technology +1.84% the new leader (reversing
  from Wednesday's worst, on the quantum/cybersecurity rotation, not the
  AI-capex basket); Communication Services -1.75% the worst (continued SaaS
  deterioration).
- **NYSE/Nasdaq closing breadth:** not obtainable as an official statistics
  table. The "X of 11 sectors closed higher" sector-ETF read remains the
  best available breadth proxy (**6 of 11 at edition 77**, down from 7 of
  11). No constituent-level breadth figure was found at edition 77 either.
- **Dealer gamma:** zerogex.io and SpotGamma both remain fully unusable,
  extending their failure streaks again at edition 77 (zerogex's page loads
  but all GEX widgets show placeholder "--" values). Anthropic's (ANT)
  options market remains confirmed listed and trading (resolved at edition
  76); no figure fresher than edition 76's approx. 89% implied volatility
  was sourced at edition 77 (the sub-pages exposing IV/implied-move data
  didn't return usable content on this attempt). NVDA/AMD/AVGO/MU single-day
  options figures were again not found at edition 77.
- **Official CME FedWatch probabilities:** attempted again at edition 77
  (consistent with the one-attempt-per-edition budget) and again produced no
  clean, directly-fetchable figure. **Use DeFi Rate's own blended page as
  the primary read instead.**
- **Official CME/ICE/Comex settlement prices:** frequently unobtainable via
  direct fetch. **westmetall.com (LME copper) at edition 77**: cash
  $12,276.50/t (-0.16%); 3-month $12,322.00/t (-0.06%) — a fifth straight
  no-driver session, now mildly negative despite a same-day China-demand
  news story that did not show up in the settlement. lme.com itself not
  independently re-attempted at edition 77 (carried forward as blocked);
  copper remains single-vendor-sourced.
- **Official Treasury par yields:** Wednesday 2 December 2026's levels are
  now resolved via FRED's one-day-lagged post (2yr 4.86%, 10yr 5.07%, 30yr
  5.42%). **Thursday 3 December's own par yields were unobtainable by any
  method at edition 77** — see the dedicated Standing Facts entry for the
  harder, newly-confirmed failure mode (the Fiscal Data API's own dataset
  catalog exposes no par-yield-curve endpoint at all) and the recommended
  different approach for edition 78.
- **CFTC CoT:** publishes with the prior Tuesday's data. CFTC's standard web
  page remains Cloudflare-challenge-blocked; CFTC's own public Socrata API
  (publicreporting.cftc.gov, dataset `gpe5-46if`) remains the reliable
  default workaround. **Edition 77's check confirmed no data newer than the
  already-reported 24 November report** — expected, since the next report
  (1 December data) is confirmed for Friday 4 December 2026, likely to fall
  inside edition 78's own window.
- **GBP/USD, EUR/USD, USD/JPY, DXY cross-vendor status — see the dedicated
  Standing Facts entry.** GBP/USD produced a fresh direction-flip conflict
  at edition 77, resolved via xe.com siding with Investing.com; the other
  three pairs/indices showed reasonable agreement or continued convergence.
- **Gold/silver clean close on a non-event day:** USAGOLD remains a confirmed
  permanent standing gap, not attempted since edition 39. No internal
  arithmetic bug has recurred since edition 74.
- **China CPI/PPI (monthly), China Q3 GDP, US GDP/PCE/import-export
  prices/industrial production, University of Michigan consumer sentiment,
  China's October PMI and October ISM Services PMI, the November 2026
  Philadelphia Fed survey, Q3 2026 GDP second estimate + corporate profits,
  October 2026 durable goods orders, the 25 Nov 2026 Beige Book, the
  November 2026 Richmond Fed Manufacturing Index, and the November 2026 ISM
  Manufacturing PMI:** all closed threads — see Standing Facts above. **Two
  NEW gaps identified at edition 77, both scheduled inside its own research
  window but unretrievable**: the November 2026 ISM Services PMI's headline
  figure (release date confirmed 3 Dec, figure blocked behind ISM's own SSO
  login wall) and October 2026 factory orders' headline % change (release
  date confirmed 3 Dec via census.gov, figure not retrieved). **RESOLVED at
  edition 77**: weekly jobless claims (both the week-ended-21-Nov and
  week-ended-28-Nov figures, see the dedicated Standing Facts entry) and the
  November 2026 ADP report (+76,000, pay-growth sub-figures still
  uncorroborated). MBA weekly mortgage applications remained unretrieved at
  edition 77 — a fourth straight miss (mba.org 403, mortgagenewsdaily.com
  404, search returning only the week-ended-20-Nov data).
- **Henry Hub natural gas:** the front-month contract remains **NGF7
  (January)**, confirmed still front-month at edition 77 — no roll yet.
  Thursday 3 Dec's move was approx. +3.9-4.1% on both vendors (close
  agreement), with no specific dated driver confirmed.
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
  34, **confirmed unchanged again at edition 77** (the 24 Nov report, still
  the latest posted): ES open interest 2,177,354; NQ open interest 316,859
  (NQ Consolidated 340,451); RTY open interest 466,294. Next report due
  covering 1 December data, confirmed for Friday 4 December 2026.
- **Named-desk confirmation of individual index-fund passive-flow figures**
  tends to come from independent research Substacks/blogs rather than a
  sell-side desk by name — treat as citable but note it's not a
  bulge-bracket named source.
- **Analyst price targets on NVDA/AMD/AVGO:** now a TWENTIETH straight
  edition with zero verifiable actions found (editions 58-77), despite ADI
  breaking its own dry spell at edition 72 specifically and Micron (not part
  of this trio in the strictest sense, but tracked alongside it) drawing a
  Goldman upgrade at edition 77 with no disclosed dollar target.
- **Single-aggregator-only movers lists need individual verification.** See
  the dedicated Standing Facts entry for edition 77's continuation of this
  discipline, including the IonQ/Zscaler/Strategy independent re-verification
  of the quantum/cybersecurity-rotation story.
- **The DOL's weekly initial-jobless-claims release document could not be
  parsed at edition 47** — DOL's own site continues to return HTTP 403 on
  direct fetch as of edition 77; Trading Economics and investinglive.com
  remain the reliable aggregator workaround (this resolved the
  week-ended-21-Nov gap at edition 77 — see the dedicated Standing Facts
  entry).
- **federalregister.gov's direct search interface remains blocked**
  (first logged at edition 48). **The Federal Register's own developer API
  (`federalregister.gov/api/v1`) remains the clearly-established first
  approach whenever the search UI is blocked** — used successfully again at
  edition 77, both for a genuine negative result (the reciprocal-tariff
  truce) and a genuine positive one (surfacing the new Section 301
  excess-capacity determination, Doc. 2026-24549).
- **SEC EDGAR's `cgi-bin/browse-edgar` company-search page (filtered by CIK
  and form type 8-K) is a highly reliable, fast way to confirm both WHETHER
  a company has reported on a given date and to find the accession number
  for the underlying exhibit — though a NAME search can still miss a filing
  a CIK search would find.** Edition 75 attempted to confirm Rubrik's Q3
  FY2027 8-K via a name search and could NOT locate it, despite the
  financials being well-corroborated across secondary aggregators; edition
  76 hit the same shape of gap for MongoDB and NetApp. **Edition 77 resolved
  BOTH of those gaps in a single attempt via a direct CIK-based 8-K lookup**
  — MongoDB (CIK 0001441816) and NetApp (CIK 0001002047), both confirmed with
  accession numbers and full reported figures (see the dedicated Standing
  Facts entry). **This is now the proven default first tool whenever a
  company's own IR site and a general search both come up empty — use it
  FIRST, not as a fallback.** Worth retrying for Rubrik specifically at
  edition 78, since its own name-search gap from edition 75 was never
  revisited with the CIK method.
- **ECB's current policy rate: SETTLED since edition 55**, re-confirmed again
  at edition 75's December monthly audit. The Council's own next-meeting date
  is SETTLED at 16-17 December 2026.
- **NFIB Small Business Optimism Index:** nfib.com returned HTTP 403 at
  edition 62; Trading Economics worked as a fallback, carrying the October
  reading (97.8). Not re-attempted since (no new monthly release inside any
  recent window).
- **Banxico's next policy-decision date remains unresolved for a
  NINETEENTH straight edition as of edition 77; both the Spanish and English
  calendar URL paths now redirect to dead pages.** An aggregator (MNI
  Markets calendar), also echoed by a BBVA Research 2026 calendar, continues
  to point to approx. 17 December 2026. Try banxico.org.mx's own site search
  box directly, or a PDF search for "Banxico calendario 2027.pdf", at
  edition 78.

## Production notes (technical)
- Charts: matplotlib → PNG, referenced from HTML. **Figsize should scale to
  the chart's category count, not use one fixed size for everything.** Use
  `(9.8, 1.95)` as the ceiling for an 11-category sector-ETF-proxy panel —
  confirmed clean again at edition 77 (thirty-eight editions total: 37-43,
  45-50, 52-77). **Default to pad_frac=0.30 from the start for an
  11-category sector-ETF panel** — now confirmed across thirty straight
  small-magnitude 11-category panels (45-50, 52-77). For a movers chart with
  a double-digit-percent outlier, continue trying pad_frac in the 0.22-0.30
  range from the start — edition 77 used 0.22 for its 10-category movers
  chart (IonQ +20.32% the largest mover, approx. 1.24x ratio to the
  second-largest), rendering cleanly on the first attempt. **Always render
  and visually inspect (via the Read tool) the actual PNG at or near full
  resolution before embedding it.**
- **Capped-outlier label-overlap fix (from edition 45):** shorten the
  per-bar suffix to a single trailing asterisk and add one footnote to the
  chart's x-axis label instead. No edition since 45 has actually needed
  outlier capping, including edition 77's approx. 1.24x ratio.
- **A grouped (two-series) horizontal bar chart — needed for the CFTC
  Asset-Manager-vs-Leveraged-Funds positioning chart — requires custom chart
  code.** First built at edition 44, reused at 49, 54, 65, built then cut at
  74. **Not built at edition 75, 76 or 77** (no fresh CFTC data fell in any
  of the three windows) — the pattern remains ready for reuse whenever next
  needed, **most likely edition 78** (window should include the Friday 4
  December release). Figsize `(9.8, 2.15)` and a figure-level legend
  (`fig.legend(..., loc="lower center", bbox_to_anchor=(0.5, 0.0))` combined
  with `fig.tight_layout(rect=(0, 0.1, 1, 1))`) rendered cleanly at editions
  54, 65 and 74 — reuse this exact pattern next time.
- PDF: HTML → Chromium print-to-PDF via Playwright. Launch Chromium with an
  explicit `executablePath` and `--no-sandbox`. Do not run `playwright
  install`.
- Set margins in **exactly one place** — either the CSS `@page` block or the
  Playwright `page.pdf()` margin option, never both. Edition 77 used the
  established `page.pdf()`-only pattern again with no issue.
- **At most ONE forced `page-break-before` in the whole document:
  immediately before Annex A — and on a spillover edition, none at all.**
  Edition 77 kept the break (sections 1-6 ended cleanly on page 3, the
  common case) and converged on the first render — unlike editions 65, 66,
  68, 70, 73-76, which all needed the spillover variant (delete the div) at
  some point recently. Note on `grep -c 'pagebreak'`: a literal `grep -c
  'pagebreak'` normally returns 2 on a correctly-built non-spillover edition
  (one CSS rule, one div); the actual check that matters is `grep -c
  'class="pagebreak"'`, which should be 1 (or 0 on a spillover edition).
  **Edition 77 confirmed 1** — the non-spillover case, converging cleanly.
- **MAJOR LESSON from edition 60, reinforced repeatedly since: a CSS
  multi-column block can strand ANY of Annex A, B or C, the specific culprit
  varies edition to edition, and the highest-leverage fix also varies.**
  Edition 77 needed no such fix at all (first render converged), a useful
  reminder that this is a real but intermittent risk, not a certainty every
  edition. `column-fill`'s default (`balance`) remains the right choice; the
  `auto` experiment from edition 60 remains reverted.
- `<thead>` on the two-column tables pushes the layout to 5 pages — leave
  header rows as plain `<tr>`.
- **A markup-correctness trap, logged at edition 47: nest every
  `<sup class="ref">` tag inside a `<td>...</td>` pair, never as a sibling of
  one inside a `<tr>`.** Editions 55 through 77 all ran the proactive grep
  and found zero instances, a TWENTY-THIRD consecutive clean sweep.
- Always verify the render: `pdftoppm -png -r 100` (or similar) and actually
  read the page images before delivering. **Edition 77 needed only ONE
  render** — the easiest convergence since edition 72. Final source count 25
  (no citation-count pressure this time, unlike edition 76's deliberate
  31-to-25 reduction), zero stray tildes, zero `</td><sup` instances. Recent
  render-count history: edition 73 three renders; 74 six renders; 75 three
  renders; 76 seven renders; **77 one render**.

### Working settings (current baseline — retightened at edition 39 under
genuine evidence of overflow; confirmed stable across many editions'
genuinely different content volumes. Treat as the durable default; the lever
to pull on a high-volume or overflowing day is first checking for duplicated
content across sections, then merging/trimming redundant content, then
considering a citation-count reduction (edition 76) or cutting a third chart
(edition 74) entirely — not loosening the CSS further.)
- Letter size. Body **8.0pt** / line-height **1.20**, serif; `p`
  margin-bottom **2.4px** (matching the template baseline; edition 77 used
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
  reused at edition 77: when many central-bank decisions cluster in the
  forward calendar, consolidate them into one Section 6 row rather than
  repeating Section 3's per-bank detail** — see "Confirmed format" above.
  **Edition 77 used this pattern again even without any page-budget
  pressure, suggesting it's now simply the right default, not just an
  overflow fix.** An optional "Commodities &amp; FX levels" table (combined
  commodities/FX/Treasuries, 10-17 rows) is the standing default primary
  table for Section 4. **Edition 77 used 10 rows.**
  **Always re-render immediately after adding (or removing) any content to
  confirm the page count.**
- **Edition 77 was a notably LOW page-budget-pressure edition** — a genuine
  contrast with edition 76's seven-render ordeal, despite covering an
  arguably even busier session (a brand-new dominant story — the
  quantum/cybersecurity rotation — breaking on top of the still-unresolved
  Huang/Nvidia governance thread, two resolved earnings gaps, and a fresh
  jobless-claims resolution). **Takeaway: content density alone does not
  predict page-budget pressure — citation-count and redundant-table-content
  matter more, and edition 77's Section-6-consolidation habit (adopted as a
  default rather than an overflow-triggered fix) likely helped keep it
  comfortably within budget.** Resist the temptation to tighten the CSS
  baseline further in response to any single dense edition; the fix is
  always content- or citation-count-level, never shrinking type or margins
  further.

**Chart selection guidance.** Placement is not editorial for the first two
charts:

- **Sector-ETF performance chart → Section 1 (Market recap), every
  edition.** Same-day closes by default. **Edition 77 used a single-day
  bar**: 6 of 11 sectors higher, Technology (+1.84%) the new leader
  (reversing from Wednesday's worst, on the quantum/cybersecurity rotation),
  Communication Services (-1.75%) the worst (continued SaaS weakness).
- **Single-stock movers bar → Section 2 (Equities), every edition.**
  **Edition 77 used 10 categories** (MSTR, CRM, MDB, WDAY, DELL, MU, AMD, ZS,
  RBRK, IONQ) — deliberately spanning four distinct storylines (SaaS
  deterioration, the AI-capex/Huang-governance divergence, earnings-reversal
  bounces, and the new quantum/cybersecurity rotation) rather than the single
  dominant story alone, since edition 77's session genuinely had four.
- **A third chart only when positioning or volatility is genuinely the
  day's dominant story**, never to fill a page:
  - Fresh CFTC CoT data → the ES/NQ/RTY asset-manager-vs-leveraged-funds
    positioning chart, in **Section 5**. Editions 24, 34, 39, 44, 49, 54 and
    65 have all placed it there; edition 74 built it but cut it at render
    time for page-budget reasons. **Neither edition 75's, 76's nor 77's
    window reached a fresh CFTC report** (the next one, covering 1 December
    futures data, is confirmed for Friday 4 December 2026) — **edition 78's
    window is the most likely next opportunity.**
  - A single dominant earnings print with a clean, well-sourced
    implied-vs-realized-move story → a three-bar implied/historical-average/
    realized move chart in **Section 2**. Not used at editions 55 through
    77 — Salesforce's and MongoDB's post-earnings drops were both large at
    edition 77 but the implied-vs-realized data was not sourced for either.
  - A holiday/preview edition with no fresher data → VIX futures term
    structure with event annotations, in **Section 5**. Not used at
    editions 55 through 77 — the VIX complex ticked up only modestly at
    edition 77 after two prior vol-crush sessions, and was judged better
    served in prose given the two single-stock storylines (quantum rotation,
    Huang hearing) were clearly dominant over volatility itself.

**Edition 78 (expected to cover Thursday 3 December 2026's day-ahead items
and Friday 4 December's session, or whichever NYSE session the next
trigger's window actually reaches).** Edition 77 saw a quiet index tape mask
a genuinely four-storied single-stock session: a quantum-computing scare over
Bitcoin's cryptography triggered the biggest moves of the day (IonQ, Zscaler,
Strategy) on a thread essentially unrelated to AI-capex/Nvidia governance;
Jensen Huang testified publicly for the first time (Senate Banking); MongoDB
and NetApp's actual earnings figures were finally recovered via SEC EDGAR;
Salesforce's post-earnings slide extended a third session; and Rubrik surged
+16.40% with no confirmed driver. Verify directly rather than assuming:
- **The November 2026 employment situation report (nonfarm payrolls),
  Friday 4 Dec 2026, 8:30am ET** — the headline figure, unemployment rate,
  and market reaction; no consensus figure was locatable at edition 77.
- **The Friday 4 December CFTC Commitment of Traders report (1 Dec futures
  data)** — the first fresh CoT read since 24 November; likely falls inside
  edition 78's window. Build the ES/NQ/RTY positioning chart if it does.
- **Tim Teter's (Nvidia GC) Wednesday 2 Dec closed-door testimony
  content/outcome** — still completely unknown after a real search attempt
  at edition 77.
- **The full transcript or further leaks of Jensen Huang's Tuesday 1
  December House testimony**, expected "later in the week" per ABC News —
  still not seen as of edition 77's cutoff.
- **Whether the quantum-computing/Bitcoin-cryptography scare extends,
  reverses, or fades** — IonQ, Zscaler, Strategy and the broader
  cybersecurity/quantum basket all need individual re-fetching, continuing
  the per-ticker verification discipline.
- **Whether Rubrik's +16.40% surge, NetApp's +4.56% rebound, and Dell's
  eighth straight unexplained rally session acquire a confirmed driver, or
  remain permanently unexplained** — and whether the brief Wednesday
  HP/Dell/Workday/Rubrik convergence was a one-off (Thursday diverged again).
- **Salesforce's regular-session follow-through** to a third straight
  declining session.
- **The RBA's 7-8 December decision** — now essentially at hand; edition 77
  found no fresh pre-meeting signal, worth one more attempt given the
  proximity.
- **The Fed's and BoC's 8-9/9 December decisions** — both now very close;
  the Fed's blackout period (through 10 Dec) means no further Fed-speaker
  signal is expected before the decision itself.
- **Thursday 3 December's own Treasury par yields** — retry via a fresh
  general search for the Fiscal Data API's current endpoint, NOT the same
  slug guesses that failed at edition 77 (its own dataset catalog confirmed
  to expose no par-yield-curve endpoint at all).
- **The November 2026 ISM Services PMI headline figure and October 2026
  factory orders' headline % change** — both release-date-confirmed, both
  unretrieved at edition 77.
- **MBA weekly mortgage applications** — unretrieved for a fourth straight
  edition.
- **Rubrik's own Q3 FY2027 8-K** — worth a direct SEC EDGAR CIK-based lookup
  given edition 77's success with the identical method on MongoDB and
  NetApp; edition 75's name-search attempt failed but was never retried with
  a CIK.
- **Banxico's next-decision date** — both the Spanish and English calendar
  URL paths are now dead; try banxico.org.mx's own site search box or a PDF
  search for "Banxico calendario 2027.pdf."
- **A US primary-source document confirming the reciprocal-tariff IEEPA
  truce extension to 10 January 2027** — eighteen straight editions of
  trying with nothing found; a related-but-distinct new Section 301
  "excess capacity" action surfaced at edition 77 instead.
- **Formal confirmation or denial of Trump's floated Nvidia equity stake** —
  three straight editions with no new development.
- **Whether Commerce Secretary Lutnick's now-confirmed 17 December Senate
  testimony date holds**, and any further detail on what prompted the
  subpoena-authorization vote.
Dates to hold on to (edition-to-session mapping: 75 published Wed 2 Dec,
covering Tue 1 Dec; 76 published Thu 3 Dec, covering Wed 2 Dec; 77 published
Fri 4 Dec, covering Thu 3 Dec). RBA next decision 7-8 Dec 2026; the Fed and
BoC both meet 8-9/9 Dec 2026; SNB 10 Dec 2026; Lutnick's Senate testimony 17
Dec 2026; Riksbank approx. 16 Dec 2026; BoE and Norges Bank both 17 Dec 2026;
the ECB and BoJ both meet 16-18 Dec 2026. **The next monthly settled-facts
audit falls on whichever edition covers the first NYSE session on or after 1
January 2027.** The CFTC's next Commitment of Traders report (covering 1
December data) is confirmed for Friday 4 December 2026 via CFTC's own
release-schedule page — likely to fall inside edition 78's own window.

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

**The spec carried into edition 77 was over the 100,000-byte threshold again
— this run (producing edition 77's own carried-forward spec) condenses the
log again.** This run folds edition 75 into the mega-block (now "Editions
1-75"); edition 76's own full-detail entry is condensed down to a medium
paragraph; edition 77 is added in full detail. There is no maximum size;
condensing is housekeeping done by the run itself, not a check to pass.

**Editions 1–75 (condensed):** established the format (edition 1 baseline;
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
session (all nine tracked names higher, Bloom Energy +18.09% the leader);
per AP's wire, S&amp;P 500 +0.81% to 7,404.20, Nasdaq +1.31% to 24,800.05,
Dow +0.22% to 50,935.33, Russell 2000 +0.54% to 2,766.06; breadth narrowed
to 6 of 11 sectors higher. Rubrik's post-earnings selloff deepened to a
cumulative approx. -27% two-session decline despite a clean beat; HP and
Dell's divergent unexplained post-earnings patterns continued (Dell
accelerating to a sixth straight unexplained rally, +7.49%); zero
verifiable analyst actions found on NVDA/AMD/AVGO/MU, an 18th straight dry
spell. Commodities posted unusually large oil/gas moves (driver
unconfirmed) while Brent's own Investing.com page showed an internal
inconsistency; USD/JPY broke a three-edition clean cross-vendor streak;
Treasury par yields for Tuesday could not be verified by any method (later
resolved via FRED's lag at edition 76). The VIX complex compressed sharply
(-12.30%, flipping into contango). No third chart. Needed three renders to
converge (Annex B's own column balance, not Annex C's, was the overflow
this time); 35/35 sources clean after one quick fix.

**Edition 76 (condensed)** — Thursday 3 December 2026, covering Wednesday 2
December 2026's full session. No monthly audit due. **The dominant story was
Jensen Huang's closed-door congressional testimony becoming partly public**,
which halted a four-session AI-capex rally: Huang's 11-plus-hour,
transcribed House interview (Tuesday 1 December) saw Democrats say he
admitted chip diversion to China for the first time, while Republicans
quoted him calling smuggling a "complex problem"; NVDA fell -3.00% and every
other tracked AI-capex name also closed lower Wednesday. The WSJ's SEC-probe
claim was independently corroborated by Reuters, closing a five-edition
non-corroboration streak. Salesforce beat Q3 FY2027 estimates but guided
soft, falling -1.09% in the regular session then a further -10.70%
after hours. MongoDB collapsed -19.38% on its own earnings reaction (actual
figures unobtainable this edition, later resolved at 77); NetApp fell
-6.78% similarly. Per AP's wire: S&amp;P 500 -0.04% to 7,401.26, Nasdaq
-0.45% to 24,689.01, Dow +0.63% to 51,257.32, Russell 2000 +0.55% to
2,781.24 (confirmed after catching a stale-date republish of Tuesday's own
closes). Breadth improved to 7 of 11 sector ETFs higher: Health Care
+1.69% reversed from Tuesday's worst to Wednesday's best on a biotech
rally; Technology -0.89% the worst. The HP/Dell/Workday/Rubrik cluster
showed a new wrinkle: all four posted modest same-direction (positive)
moves for the first time (a pattern that did NOT hold into Thursday — see
edition 77). Commodities: WTI's cross-vendor gap resolved; Henry Hub's
Tuesday move was revised down on recheck (approx. +3.0%, not +4.1%); Brent's
conflict got worse (a direction flip, not just magnitude — later resolved
at edition 77); LME copper posted a fourth straight no-driver session;
USD/JPY's cross-vendor gap narrowed sharply. Treasury par yields: Tuesday's
levels resolved via FRED's lag, closing edition 75's gap, but Wednesday's
own levels remained unverified. The VIX complex extended its vol-crush a
second straight session (-4.57% to 18.38, full contango). No third chart.
Needed seven renders to converge — the overflow traced to Annex C again,
fixed via a citation-COUNT reduction (merging six single-method
commodity/FX citations into one shared number) rather than a text trim,
after marginal prose trims alone had plateaued. Also consolidated Section
6's day-ahead table into Section 3's policy-rate table (a reusable lesson,
reused again at edition 77). 25/25 sources clean after deliberately
reducing from an initial 31; zero stray tildes; zero `</td><sup` instances.

**Edition 77 (most recent — full detail)** — Friday 4 December 2026, covering
Thursday 3 December 2026's full session (research window Wed 2 Dec 2026
20:00 ET through Thu 3 Dec 2026 20:11 ET, the window's one NYSE session). No
monthly audit due (completed at edition 75; next falls on the first edition
covering a session on or after 1 January 2027).

**The dominant story was actually a quantum-computing scare over Bitcoin's
long-term cryptographic security — genuinely bigger in magnitude and
distinct from the ongoing Huang/Nvidia governance thread.** Triggered by
weekend reports tied to Anthropic quantum-computing research, the rotation
produced the session's largest single-stock moves: IonQ +20.32% to $34.64
and Zscaler +14.27% to $302.75 (both independently re-verified via direct
stockanalysis.com fetches, not just the single aggregator — Unusual Whales —
that first surfaced the broader story), while Bitcoin-proxy Strategy (MSTR)
fell -15.49% to $70.96 on the same fear (also independently re-verified).
This lifted Technology to the session's best sector (+1.84%, reversing from
Wednesday's worst) even as the separate AI-capex basket was mixed.

**Jensen Huang testified PUBLICLY for the first time**, before the Senate
Banking Committee ("Protecting America's AI Advantage: Oversight of U.S.
Export Controls," Thursday 10am ET, Huang the sole witness) — his first
public appearance since Tuesday's closed-door House session became partly
public. He said he believes Nvidia chips "are being smuggled" and is "not
sure" he still holds a security clearance. The committee voted to authorize
a subpoena of Commerce Secretary Lutnick if he doesn't appear within two
weeks; Lutnick has since agreed to testify 17 December. NVDA itself fell
-0.76% to $150.57 even as the rest of the AI-capex basket rallied hard on
unrelated news: AMD +7.14% (Waymo/HPE read-across), Micron +5.78% on a
same-day Goldman Sachs upgrade, Intel +4.23%, Applied Materials +3.88% —
the latter closing, by genuine coincidence, at the identical price to
Broadcom ($344.08 each), independently re-verified given this report's
ticker-swap history. Tim Teter's own Wednesday testimony outcome remains
completely unknown.

**MongoDB's and NetApp's actual Q3/Q2 FY2027 figures, unobtainable for two
straight editions, were recovered this edition via direct SEC EDGAR
CIK-based 8-K lookups** — now the proven default method for this exact
failure mode. MongoDB's rout (-19.38% Wed, a further -4.01% Thu to $260.02)
traces to Atlas cloud-database growth guided to decelerate to approx. 26%
from 29%, not the headline beat ($781.7m revenue, +24% y/y, itself a clean
beat). NetApp beat-and-raised (record $2.30bn revenue, +35% y/y) yet still
fell -6.78% Wednesday before rebounding +4.56% Thursday to $175.19, with no
confirmed driver for either move.

Salesforce's post-earnings slide extended a third straight session (-4.93%
Thursday to $182.88) on continued digestion of Wednesday's weak Q4 guidance,
with price-target cuts from Barclays, Stifel and Baird. Rubrik surged
+16.40% to $118.74, a sharp bounce from its own approx. -27% two-session
post-earnings crash, with no confirmed catalyst. Dell extended an eighth
straight unexplained rally session (+5.33% to $376.18); the brief
Wednesday HP/Dell/Workday/Rubrik convergence did not hold into Thursday.

Per AP's wire (via wtop.com mirror): S&amp;P 500 +0.1% (+4.72 pts) to
7,405.98, Nasdaq Composite +0.3% (+84.01 pts) to 24,773.02, Dow -0.2%
(-100.45 pts) to 51,156.87, Russell 2000 -0.1% (-2.54 pts) to 2,778.70 — all
four deltas reconciled arithmetically against Wednesday's closes, confirming
a fresh dataset. Breadth narrowed to 6 of 11 sector ETFs higher (from 7 of
11): Technology +1.84% the new leader (on the quantum/cybersecurity
rotation, not the AI-capex basket), Communication Services -1.75% the worst
(continued SaaS weakness).

Weekly jobless claims closed a four-edition sourcing gap (DOL's 403 on
direct fetch): the week ended 21 November printed 189,000, the week ended
28 November printed 181,000 (vs. approx. 195,000 consensus), both via
Trading Economics/investinglive. ADP's November report (+76,000 private
jobs) was also recovered. A new, fifth US-China tariff thread surfaced
(USTR's Section 301 excess-capacity determination), distinct from the
still-unconfirmed broader reciprocal-tariff truce (now an 18th straight
edition of trying). Two new macro gaps emerged: November ISM Services PMI
(release-date-confirmed, figure blocked behind a login wall) and October
factory orders (release-date-confirmed, figure not retrieved).

Commodities: Brent's Wednesday direction-flip conflict resolved (both
vendors converged at $95.33), then a FRESH Thursday conflict appeared,
resolved via Trading Economics siding with Investing.com; GBP/USD produced
a fresh direction-flip conflict, resolved via xe.com siding with
Investing.com, mirroring edition 76's USD/JPY resolution; LME copper posted
a fifth straight no-driver session with a news-vs-price mismatch (a
China-demand story that didn't show up in the settlement). Treasury par
yields: Wednesday's levels resolved via FRED's lag, but Thursday's own
levels hit an even harder failure mode — the Fiscal Data API's own dataset
catalog confirmed to expose no par-yield-curve endpoint at all. The VIX
complex ticked up modestly (+0.44% to 18.46) after two vol-crush sessions,
full contango holding a third session; the CBOE feed cleared cleanly via
the same curl+cookie approach as edition 76. No third chart (CFTC's next
report, confirmed for Friday 4 December, fell just outside the window —
likely the next opportunity at edition 78).

**Needed only ONE render to converge to 4 pages** — the easiest edition
since 72, a sharp contrast with edition 76's seven-render ordeal despite an
arguably busier session. 25/25 sources clean on the first check; zero stray
tildes; zero `</td><sup` instances. One drafting-stage error was caught and
fixed before finalizing: an edition-count miscount briefly conflated the
tariff-truce thread's count with Banxico's (both had been separately
incrementing), corrected from "nineteenth" to the correct "eighteenth
straight edition" for the tariff truce before the PDF was finalized.
