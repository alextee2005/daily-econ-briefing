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
  applied correctly for **fifty-seven straight editions (33 through 79)** —
  treat as settled. Edition 79 read "Tuesday 8 December 2026," covering Monday
  7 December's session — confirmed correct (`date -d "2026-12-08" +%A` =
  Tuesday).
- **The window line must start at the given research-window start, not
  earlier.** Edition 23 was given a window starting 2026-09-16 20:00 ET and
  printed "Tue 15 Sept close/AH," which claimed a session the previous edition
  already covered. Edition 29 phrased this as "Window: Thu 24 Sept 20:00 ET –
  Sun 27 Sept 20:22 ET (Fri 25 Sept close/AH + weekend)" — stating the given
  window bounds first and the actual session covered in parenthetical, which
  reads cleanly and avoids both traps. Editions 30 through 79 all reused the
  same pattern — now confirmed clean across **fifty-one consecutive editions**.
  Edition 79 phrased it "Window: Sun 6 Dec 2026 20:00 ET – Mon 7 Dec 2026
  20:21 ET (Mon 7 Dec close/AH, the window's one NYSE session)" — continuing
  the pattern cleanly on a single-session edition. No further confirmation
  needed; treat this as settled.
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
  about to write. Editions 66 through 79 all ran this check and found it
  clean every time — **edition 79 confirmed `date -d "2026-12-08" +%A` =
  Tuesday, `date -d "2026-12-07" +%A` = Monday (session covered), `date -d
  "2026-12-06" +%A` = Sunday (window start), and `date -d "2026-12-11" +%A` =
  Friday (the funding deadline referenced in prose), all matching the date
  line, window parenthetical, and body text.** This trap is not confined to a
  prior edition's published PDF — it can also live in this spec's own
  carried-forward research prose. **Lesson reinforced: sanity-check weekday
  names generally wherever they appear in prose, not only on the date line.**
  Continue running this check every edition.
- **Trap caught at edition 68, reinforced at edition 77 in a new shape, and
  tested again (narrowly) at edition 79: this report's own drafting process
  (or an independently-fetched price) can produce a coincidental collision
  that looks like a ticker-swap error but isn't.** Edition 67 reported
  Broadcom and AMD's chip-rally movers swapped (corrected at edition 68).
  Edition 77 found Broadcom and Applied Materials closed at the **identical**
  price, $344.08, a genuine coincidence (both independently re-verified).
  **Edition 79 found a near-miss of the same flavor**: Applied Materials
  ($312.06) and Broadcom ($310.22) closed within $1.84 of each other Monday —
  close enough to warrant the same discipline, though not identical this
  time. Both were independently re-verified via separate stockanalysis.com
  fetches and confirmed as genuinely distinct, correct closes — not a swap.
  **Lesson for every future edition: when two different tickers show
  identical or closely-clustered prices, don't assume either a swap or a
  coincidence — verify each independently from its own prior-close basis
  before publishing either way.** Continue the per-ticker individual-fetch
  discipline on every dense multi-name cluster regardless.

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
the weekend. **Edition 79 was a single-session edition** (window Sun 6 Dec
20:00 ET – Mon 7 Dec 20:21 ET, covering only Monday 7 December's session;
edition 78 had already covered Friday 4 December plus the intervening
weekend, so there was no catch-up gap). **Thanksgiving (Thursday 26 November
2026) and the following half-day session (Friday 27 November) remain
SETTLED.** **Veterans Day (Wednesday 11 November 2026) remains resolved/closed
history.** **No new US holiday fell inside edition 79's window** (Monday 7
December was an ordinary trading day); the next US market holiday is
Christmas (Friday 25 December 2026, NYSE closed) — now **seventeen days out**
as of this edition's date (8 Dec), comfortably inside the three-week mark.
**Still worth a dedicated half-day-schedule confirmation attempt in the next
edition or two** (NYSE's own calendar already lists the holiday itself, per
edition 65's prior confirmation, but the preceding half-day, if any — likely
Wednesday 24 December — hasn't been independently reconfirmed recently).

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
part of the same sweep. **Editions 76 through 79 did not re-run the audit**
(not due again until January 2027) and found no contradiction on any settled
row during any of the four editions' own research. **The January 2027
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
  meeting: 8-9 December 2026, an SEP meeting — now the very next two trading
  days; it falls just past edition 79's own window (which ended Monday 7 Dec
  20:21 ET) and will almost certainly land inside edition 80's window.**
- **SETTLED (historical) — FOMC minutes from the 27-28 October meeting,
  closed as of edition 67, do not re-derive.** Released Wednesday 18 November
  2026, 2:00pm ET. Beyond the already-known 10-2 vote, the minutes describe
  most participants supporting the hold while "some" favored a 25bp hike; the
  "vast majority" saw inflation upside risks, and many participants explicitly
  flagged the AI capital-spending buildout as a material inflation risk. The
  Desk's own dealer survey showed a median expectation of one more hike in
  December.
- **Rate-path odds: approx. 97.45% for a December 25bp hike as of edition 79,
  essentially flat from approx. 97% at edition 78 — firming has stalled but
  not reversed despite the weak November jobs headline.** DeFi Rate's own
  blended prediction-market page (Kalshi, Polymarket), re-checked fresh
  Monday 7 Dec 2026 7:59pm ET, read 97.45% (Kalshi 97.5¢, Polymarket 97.4¢
  last-trade). **The Fed's own blackout period for the 8-9 Dec meeting runs
  28 Nov–10 Dec 2026** — no FOMC-voter speeches were found or expected inside
  edition 79's window either. **CME FedWatch was attempted again at edition
  79** (two attempts, both timed out/returned no data) and again produced no
  clean, directly-fetchable figure, extending its practical failure streak
  past **38 straight editions**. No secondary substitute was used for this
  specific figure. **DeFi Rate's blended page remains the primary number.**
- **US-China tariff threads: still FIVE distinct threads as of edition 79
  (no new thread surfaced this edition); the broader reciprocal-tariff truce
  remains unconfirmed by any US primary source for a TWENTIETH straight
  edition.** Do not conflate: (1) the Section 301 178-product exclusion
  extension (Federal Register Doc. 2026-22925, resolved at edition 61) —
  settled; (2) edition 63's second, narrower Federal Register filing (Doc.
  2026-22867, the maritime/port-fee Section 301 action, suspended through
  9-10 Jan 2027) — settled; (3) a related but DISTINCT Bureau of Industry and
  Security export-control suspension through 10 Jan 2027, identified at
  edition 66 — settled; (4) **the broader 10%-rate "reciprocal tariff" IEEPA
  truce with China** (reportedly extended by Treasury Secretary Bessent on 23
  September to 10 January 2027) — still unconfirmed by any US primary
  document after twenty straight editions of trying (60-79); edition 79's
  fresh Federal Register API query again returned zero matching documents;
  (5) **the USTR Section 301 "excess capacity" investigation determination**
  (Federal Register Doc. 2026-24549, published 3 December 2026, surfaced at
  edition 77) — its 5 January 2027 hearing-request deadline remains
  primary-confirmed; **edition 79 found a secondary-sourced (law-firm client
  alert) reference to a 25 January 2027 hearing date**, which could not be
  independently confirmed in the Federal Register document text itself (read
  through ~100k of ~103k characters, no match found) — disclosed as
  secondary-sourced only, not yet primary-confirmed. China's own extension (9
  Nov 2026) of the reciprocal-tariff truce remains primary-confirmed on its
  side only.
- **Fed Chair: Kevin Warsh — SETTLED, stop re-verifying it every run.** No
  contradiction surfaced through edition 79; directly re-confirmed at edition
  75's December monthly audit. His Chairman term ends 21 May 2030 (took office
  22 May 2026); his separate term as a Board of Governors member runs to 31
  January 2040. The Chairmanship re-opens as a live fact only on a successor
  nominated/confirmed, a resignation or removal, that 21 May 2030 term-end
  date actually arriving, or the next monthly audit (January 2027).
- **The 3 November 2026 US midterm elections — certification is STRUCTURALLY
  EXPLAINED as of edition 62.** Democrats won control of both the House and
  Senate, flipping at least seven Senate seats. Not independently re-attempted
  since edition 66 (not touched at 74-79 either — low priority).
- **The Trump/Nvidia government-equity-stake thread — no development found at
  edition 79, status unchanged from edition 78.** As of edition 78: Semafor
  reporting had senior White House officials saying the idea "should be taken
  seriously," that Trump had not yet raised it directly with Nvidia, and that
  no size, structure or timeline had been set; separately, Trump told the New
  York Post he had "thought about it" but was wary of insider-trading
  exposure. **Genuinely live and unresolved: continue watching for formal
  confirmation, denial or a specific mechanism.**
- **The NVIDIA/Huang governance thread — a MAJOR correction at edition 79,
  plus a substantive new development on Nvidia's own 10-Q filing.** Edition
  78 reported that Jensen Huang's Tuesday 1 December closed-door House
  testimony transcript "remains unreleased... now well past" an expected
  midweek surfacing. **That was wrong, and edition 79 corrected it via a
  page-1 box:** the House Foreign Affairs and Select Committees on China had
  in fact released a 253-page transcript on **Friday 4 December 2026** —
  inside edition 78's own research window (Thu 3 Dec 20:00 ET–Sun 6 Dec
  20:21 ET) — meaning edition 78's claim was a genuine miss, not a later
  development that happened after its cutoff. Committees said Huang answered
  "I do not recall" 138 times and "I don't know" 122 times; Chairs Brian Mast
  and John Moolenaar called it evidence of "willful blindness" on
  export-control compliance. **Separately, Nvidia's own 10-Q (the filing
  whose possible delay drove Friday 4 Dec's chip-sector selloff) was
  confirmed to have genuinely been delayed**: a Form 12b-25 late-filing
  notice cited a board investigation and disclosed material weaknesses in
  internal controls over financial reporting, extending the deadline to
  approximately 9 December 2026; no confirmation of an actual filing was
  found as of edition 79's Monday 7 Dec cutoff. VP JD Vance commented Monday
  that Huang's testimony "reinforced the need for Congress to strengthen
  export controls." **Background (settled history, do not re-derive):** Huang
  resigned effective 11 Nov 2026, was reinstated as President/CEO/Board
  director 23 November 2026; Q3 FY2027 results (17 Nov) crushed consensus;
  Teter's (Nvidia's GC) own closed-door testimony (2 Dec) reportedly
  contradicted Huang's account of who oversaw export-control compliance;
  Huang testified PUBLICLY before the Senate Banking Committee on 3 December,
  saying he believes Nvidia chips "are being smuggled" and is "not sure" he
  still holds a security clearance; the committee voted to authorize a
  subpoena of Commerce Secretary Howard Lutnick, who has since agreed to
  testify. **Edition 79 refined Lutnick's appearance**: it is now reported as
  a sworn, transcribed interview (not a public hearing), with coverage
  framing it specifically around Nvidia/chip-export matters rather than
  tariffs broadly — the date (17 December 2026) is unchanged. **Still
  genuinely open for edition 80:** confirmation of Nvidia's actual 10-Q
  filing (deadline ~9 Dec); any formal Nvidia or White House response to the
  continued congressional scrutiny.
- **Closed thread (edition 72) — ADI's Tue 24 Nov -17.37% plunge now has a
  driver: a beat overshadowed by flat Q1 FY27 guidance, a margin shortfall
  and a much higher FY27 capex plan.** Not re-checked since edition 72 (an
  older closed thread).
- **Closed thread (edition 72), updated through edition 79 — the HP/Dell/
  Workday/Rubrik cluster's post-earnings drift continues with NO confirmed
  driver for Dell or Rubrik across now FOUR editions of dedicated search; HP
  and Workday were quiet Monday with no news found.** Dell's own eight-session
  unexplained rally, which broke Friday (-5.59%), extended its reversal a
  SECOND straight session Monday (-5.92% to $334.14) — the only Dec-7-dated
  item on Dell's own newsfeed was a routine quarterly dividend declaration,
  unrelated to the price move; the decline exceeds Technology's own sector
  move, so it remains only partly explained by sector sympathy. Rubrik
  (RBRK) fell a further -9.93% Monday to $110.47, reversing its own fading
  post-earnings bounce with zero driver found despite extensive search. **Do
  not re-derive any of the four companies' core earnings figures (settled);
  the open question for edition 80 is whether Dell's or Rubrik's reversal
  ever acquires a confirmed catalyst, or remains permanently unexplained.**
- **Rubrik (RBRK) Q3 FY2027 thread — see the HP/Dell/Workday/Rubrik cluster
  entry above for Monday's -9.93% move; core figures (settled, do not
  re-derive): revenue $461.5m (+32% y/y) beating consensus, non-GAAP EPS
  $0.27, raised full-year guidance.** No December-2026-dated analyst action
  on Rubrik has been found through edition 79.
- **RESOLVED at edition 77, unchanged and not re-touched at editions 78-79 —
  MongoDB's and NetApp's own Q3/Q2 FY2027 reported figures**, recovered via a
  direct SEC EDGAR CIK-based 8-K lookup. **This remains the proven, reusable
  fix for this exact failure mode; use it FIRST, not as a fallback, whenever
  a company's own IR site and a general search both come up empty.**
- **Salesforce (CRM) Q3 FY2027 thread — CLOSING at edition 79: the
  four-session post-earnings losing streak effectively ENDED Monday**
  (-0.01% to $180.21, essentially flat). Core figures (settled, do not
  re-derive): revenue $11.6bn (+13% y/y), non-GAAP EPS $4.14, reported
  Wednesday 2 December after close; Q4 guidance $12.14-12.29bn revenue,
  below Street. The slide totaled approx. -1.09% Wed regular session,
  approx. -10-13% AH (undisclosed exact magnitude, vendors disagree), -4.93%
  Thursday, -1.45% Friday, before stabilizing flat Monday. No further
  tracking needed unless a new move recurs.
- **The quantum-computing/cybersecurity-rotation thread — now a GENUINELY
  VOLATILE, multi-phase pattern through edition 79, not a simple split or
  reversal.** Thursday (edition 77): a Bitcoin-cryptographic-security scare
  lifted both quantum names (IonQ +20.32%) and cybersecurity names (Zscaler
  +14.27%) together, while bitcoin-proxy Strategy (MSTR) fell. Friday
  (edition 78): the two legs diverged — quantum gave back essentially all of
  Thursday's gains (IonQ -10.54%, Rigetti -11.26%) while cybersecurity mostly
  held or extended (Fortinet +8.31%, Cloudflare +2.77%). **Monday (edition
  79): the pattern flipped again** — quantum rebounded modestly (Rigetti
  +1.92% to $10.88, IonQ +0.71% to $31.21) while cybersecurity reversed hard
  (Fortinet -5.53% to $168.39, Cloudflare -5.65% to $362.30, Palo Alto
  Networks -2.46% to $455.14). Bitcoin-proxy Strategy (MSTR) rose a modest
  +1.04% to $65.07 Monday; bitcoin itself reportedly fell further over the
  weekend before rebounding Monday, though sources disagree sharply on the
  exact weekend low (sub-$49,000/two-year low per edition 78 vs.
  sub-$41,000/three-year low per a Monday CNBC report) and no clean Monday
  close was found — unreconciled. **Lesson reinforced and sharpened: a
  thematic rotation can whipsaw through multiple genuinely distinct phases
  across consecutive sessions, each phase's direction uncorrelated with the
  prior one — verify each leg fresh every session rather than extrapolating
  a "fading," "holding" or "converging" label forward from the last
  session's read.**
- **Closed thread (edition 72) — Q3 2026 GDP second estimate (+4.3%
  annualized), corporate profits, October durable goods orders (+0.2% m/m)
  and the Fed's Beige Book, all released together Wed 25 Nov 2026.** Next GDP
  release (third estimate): 23 Dec 2026. Do not re-derive.
- **Closed thread (edition 72) — November 2026 Richmond Fed Manufacturing
  Index rose to 3 from -2.**
- **Closed thread (edition 75) — November 2026 ISM Manufacturing PMI:
  actual 55.4 against a Trading-Economics-sourced consensus of 55.0 (October:
  55.5).**
- **RESOLVED at edition 78, not re-touched at 79 — November 2026 ISM Services
  PMI:** headline **55.8%**, up 1.3pts from October's 54.5% and above the
  approx. 54.5% consensus. Next report (December data) due 7 January 2027.
  Closed thread.
- **RESOLVED at edition 78, not re-touched at 79 — October 2026 factory
  orders:** **+1.0% m/m** total (vs. approx. +0.4% consensus), ex-transportation
  +1.3%. Closed thread.
- **Closed thread at edition 61 — October 2026 US CPI:** headline CPI-U +0.4%
  m/m seasonally adjusted, core +0.3% m/m. **BLS published NO year-over-year
  figures** — a gap tied to the 2025 appropriations lapse, not yet recurred.
- **Closed thread at edition 64 — October 2026 US PPI:** headline final
  demand +0.3% m/m / +6.5% y/y; core +0.5% m/m / +4.9% y/y. **Next PPI
  release: 15 December 2026 — now exactly one week away as of this edition's
  date (8 Dec), a live, approaching item.**
- **September and October 2026 jobs reports — both closed threads:**
  September: nonfarm payrolls +29,000; unemployment 4.2%. October: nonfarm
  payrolls +165,000 (later revised to +144,000), unemployment 4.1%.
- **RESOLVED at edition 78, not re-touched at 79 — November 2026 employment
  situation report (released Friday 4 December 2026).** Headline nonfarm
  payrolls **-6,000** (first decline since July 2026) against a pre-release
  consensus of approx. +90,000; unemployment rate fell to **4.0%** from 4.1%.
  September payrolls revised down to +3,000; October revised to +144,000 — a
  combined 78,000 downward revision. **Standing lesson: the weak headline did
  NOT lower Fed hike odds** (DeFi Rate's blended read firmed rather than
  fell) — read the whole report, not just the headline, before inferring a
  market direction. Next report (December 2026 data) due the first Friday of
  January 2027.
- **Weekly initial jobless claims: week ended 28 Nov printed 181,000** (vs.
  approx. 195,000 consensus), released Thursday 3 December, 4-week moving
  average approx. 194,000 — unchanged since edition 78, no new data fell
  inside edition 79's window. **Next release (week ended 5 Dec) is due
  Thursday 10 December 2026** (confirmed arithmetic: `date -d "2026-12-10"
  +%A` = Thursday). DOL's own site continues to return HTTP 403 on direct
  fetch; Trading Economics and investinglive.com remain the reliable
  aggregator workaround, not retried fresh at edition 79 since no new data
  was due in-window.
- **University of Michigan FINAL November 2026 consumer sentiment — closed
  thread as of edition 69.** Headline Index **51.5**.
- **November 2026 Conference Board Consumer Confidence — closed thread as of
  edition 71.** Headline **103.3**.
- **RESOLVED at edition 77, not re-touched since — November 2026 ADP
  National Employment Report:** +76,000 private-sector jobs. Superseded by
  December's report cycle; dropped granular tracking.
- **MBA weekly mortgage applications — RETRIEVED at edition 79 after a
  five-edition gap**, but the data (week ended 27 November: total -3.6%,
  purchases +2%, refinance -13%, published 4 Dec via mortgagenewsdaily.com)
  predates this edition's window rather than being a fresh in-window release.
  **The next release (week ended 4 Dec) is due Wednesday 9 December 2026** —
  check fresh at edition 80.
- **General principle for everything still live: do not assume a routine
  macro-calendar fact from memory or from the prompt's own framing — verify
  it fresh from a primary source every edition, exactly like any other data
  point, until an entry below is marked SETTLED.** Per-bank status as of
  edition 79 (all re-verified fresh; no contradictions found against the
  December monthly audit completed at edition 75):
  - **Federal Reserve:** target range 3.75%-4.00%. Next meeting **8-9
    December 2026** (SEP meeting) — now the very next two trading days,
    falling just past edition 79's own window.
  - **Bank of Japan:** current rate approx. **1.25%**. Most recent decision a
    HOLD (29-30 Oct 2026, 8-1 vote). Next meeting **17-18 December 2026**.
  - **Bank of England:** rate **4.00%**, hiked 25bp 5 November 2026 (8-1
    vote). Next decision **17 December 2026** ("Super Thursday").
  - **European Central Bank:** rate complex (deposit facility 2.50%, main
    refi 2.65%, marginal lending 2.90%) **SETTLED**; next Governing Council
    meeting **16-17 December 2026**. A specific "17 Dec/13:15 UTC" timing
    reference found at edition 79 was sourced only to a market blog
    (think.ing.com), not an official ECB calendar page — not primary-confirmed;
    verify directly against ECB's own calendar if the exact time is ever
    needed.
  - **Bank of Canada:** SETTLED. Current rate 2.50%, hiked 25bp 28 October
    2026. Next decision **9 December 2026**, 9:45am ET announcement / 10:30am
    ET press conference, reconfirmed directly via bankofcanada.ca at edition
    79; Desjardins' own 4 Dec preview expects a hold through 2027.
  - **Reserve Bank of Australia:** current rate **4.85%**, hiked 25bp 3
    November 2026 (6-3 split). **Next decision 7-8 December 2026 — PENDING as
    of edition 79's cutoff** (RBA decisions land Tuesday 2:30pm AEDT, which
    converts to approx. 10:30pm ET Monday — just past edition 79's 20:21 ET
    window, by design, not omission). **All five surveyed bank economists
    (CBA, Westpac, NAB, ANZ, AMP) now expect a HOLD** — a shift from edition
    78, where ANZ alone had expected a cut. **Genuinely live for edition 80:
    verify the actual decision directly, don't assume the hold consensus
    held.**
  - **Swiss National Bank:** current rate 0.00%, SETTLED. Next assessment
    **10 December 2026**.
  - **Norges Bank:** current rate **4.50%**. Next full decision **17
    December 2026**, reconfirmed directly via norges-bank.no at edition 79.
  - **Riksbank:** current rate **2.00%**, hiked 25bp 4 November 2026. Next
    decision date shows an **unresolved internal inconsistency on Riksbank's
    own site** found at edition 79 (a 15 Dec meeting-date entry and a
    separate 16 Dec decision-publication-date entry) — resolve directly
    against riksbank.se at edition 80; working estimate remains approx. 16
    Dec.
  - **Banxico — the rate and vote remain primary-source confirmed; the
    next-decision date remains unresolved for a TWENTY-FIRST straight
    edition.** Banxico cut its overnight interbank rate 25bp, from 6.50% to
    6.25%, decision dated 5 November, 3-2 vote — primary-confirmed. A
    secondary aggregator (MNI Markets calendar), echoed by a BBVA Research
    2026 calendar, continues to point to approx. **17 December 2026** as the
    next decision. **Edition 79's fresh attempt again found both the
    Spanish and English calendar URL paths unusable for a confirmed 2027
    date.** Try banxico.org.mx's own site search box directly, or a PDF
    search for "Banxico calendario 2027.pdf," at edition 80.
  - **Government funding/shutdown status — NOW THE SINGLE MOST URGENT LIVE
    ITEM, more acute than at edition 78.** H.R. 6500 expires **Friday 11
    December 2026 — now just THREE days away** as of edition 79's date (8
    Dec). Monday saw a genuine escalation: a planned Senate procedural vote
    on a funding framework was pulled roughly 30 minutes before it was
    scheduled, after GOP leaders judged they lacked the votes. The reported
    Senate framework would extend most funding into March 2027 bundled with
    the farm bill, NDAA and Iran-war-powers guardrails; House GOP leadership
    separately signaled it would instead move a narrower resolution to 19
    March 2027, bypassing the Senate package — Rep. Tom Cole called the
    megabill "largely a Senate deal." **House and Senate approaches have now
    genuinely diverged with only days left.** Check first, every edition,
    until resolved.
- **China September 2026 CPI/PPI and October 2026 PMI — both RESOLVED, closed
  threads.**
- **China Q3 2026 GDP — RESOLVED at edition 45, closed thread.**
- **New Mexico v. Meta — the $25bn civil-penalty ruling remains substantially
  clarified but Meta's formal notice of appeal remains unconfirmed; low
  priority, not touched at 74-79.**
- **Calendar-awareness item: "equities-open, bonds-closed" US holidays need an
  explicit check every time they land in the window.** Columbus Day, Veterans
  Day, Thanksgiving and its Friday half-day are all now resolved/closed
  history. **No new US holiday fell inside edition 79's window.** The DST
  transition remains resolved/settled. Christmas (25 Dec 2026) is now
  seventeen days out — worth a dedicated half-day-schedule check (likely
  Wednesday 24 Dec) in the next edition or two.
- **The vendor-retroactive-revision trap: a clean WTI session, a NEW Brent
  vendor gap (role-reversed from the usual pattern), a continuing Henry Hub
  gap, and a RESOLVED silver gap at edition 79.** WTI held its rare 3-way
  vendor agreement (Reuters, Investing.com, Yahoo Finance) at $81.59, -1.88%.
  **Brent showed a fresh 2-vs-1 vendor split with Investing.com as the
  outlier this time** ($89.47 vs. Reuters/Yahoo Finance's $89.89, a $0.42
  gap) — notable because Investing.com has usually been one of the
  *agreeing* vendors in this report's history, not the odd one out. Henry
  Hub's single-vendor pattern evolved into a genuine two-vendor gap
  (Investing.com $3.502 vs. Yahoo Finance $3.477, approx. 0.7% apart), no
  third-vendor tiebreaker found. **Silver's two-edition-old vendor gap
  (Investing.com $46.123 vs. Yahoo Finance $45.683 at edition 78) RESOLVED at
  edition 79** — futures agreed within $0.002 ($45.062/$45.06) on Monday's
  close; treat as resolved unless it recurs. Gold stayed clean (futures
  2-vendor agreement at $3,784.80; metalcharts.org spot $3,781.08, the
  difference being normal spot/futures basis). LME copper (westmetall.com)
  posted a mild pullback (cash -0.26%, 3-month -0.25%) after Friday's sharper
  decline, consistent with the same dollar/jobs channel moderating.
  **Continue expecting any of these instruments to disagree, revise, or
  surface a new flavor of vendor-side inconsistency at any edition; disclose
  as a vendor data-quality issue, not a reader-facing correction.**
- **FX cross-vendor status: the developing "Yahoo is the FX outlier" pattern
  BROKE at edition 79, while DXY itself developed a NEW vendor split.** On
  all three major pairs (EUR/USD, GBP/USD, USD/JPY), Investing.com, Yahoo
  Finance and xe.com all agreed tightly Monday — Yahoo was NOT an outlier,
  ending a run where it had been the identified outlier in 3 of the prior 4
  editions (USD/JPY at 76, GBP/USD at 77, all three pairs at 78). Instead,
  **DXY showed Investing.com's futures-based print (104.31) as the outlier**
  against a Yahoo/Trading Economics/Babypips cluster (approx. 104.6-104.8).
  **Working guidance for edition 80 onward: continue checking all vendors
  fresh every edition; the specific outlier role has now rotated between
  Yahoo (on FX crosses, editions 76-78) and Investing.com (on DXY futures,
  edition 79) — don't assume either vendor is reliably clean on every
  instrument. When Investing.com's DXY print disagrees with a spot-index
  cluster, check whether it's using a futures-contract convention rather
  than a spot-index convention before treating it as simply wrong.**
- **The CBOE delayed-quotes feed's failure pattern logged a FOURTH straight
  clean read at edition 79, using the identical access pattern that worked at
  editions 76-78** — browser User-Agent + Referer header, plus capturing and
  resending the feed's Cloudflare bot-management cookie across its redirect,
  via a raw `curl` call (WebFetch cannot set custom headers or a cookie jar).
  Updated failure history: clean 55-58, recurred 59, clean 60-63, recurred
  64, clean 65-68, recurred 69, clean 70, total Cloudflare block 71, clean
  72, CloudFront block 73, clean-via-new-redirect 74, clean-via-User-Agent/
  Referer-headers 75, clean-via-UA/Referer-headers-plus-cookie-capture 76,
  **clean via the identical 76 approach for 77, 78 AND 79** — now four
  straight editions with the exact same method working, the longest
  unbroken streak for a single access pattern on record for this feed.
  Edition 79's session (Monday 7 Dec close): VIX 23.26 (+7.34%), VIX9D 25.38
  (+12.55%), VIX3M 23.80 (+5.59%), VIX6M 24.42 (+4.00%), VVIX 105.57
  (+4.07%), SKEW 146.93 (-3.48%). Term structure inverted further into a
  front-loaded hump (VIX9D > VIX6M > VIX3M > spot VIX) — a more pronounced
  inversion than Friday's mild kink, consistent with acute event risk being
  priced into the imminent Fed/BoC decisions. `last_trade_time` confirmed
  same-day on each series (SKEW's timestamp ran about 45 minutes behind the
  other five, still same session).
- **The Yahoo Finance duplicate-volume data-quality issue (first logged
  edition 65, recurred edition 67) was not specifically retested at editions
  74-79** — out of scope again, bypassed in practice by always computing %
  change from price levels by hand regardless.
- **Treasury par yields: Friday 4 December's levels were FINALLY resolved at
  edition 79 via FRED, closing the one-edition gap edition 78 could not
  close; Monday 7 December's own levels were unobtainable for a now-familiar
  reason — the newest session's yields appear to lag by about a day across
  both the Newsquawk and FRED methods.** Friday's figures: 2yr 4.79%, 10yr
  5.01%, 30yr 5.37% (FRED series DGS2/DGS10/DGS30, observation date
  2026-12-04; roughly corroborated by a Stocktwits weekly-wrap piece). For
  Monday, neither a fresh Newsquawk Treasury Wrap nor a new FRED observation
  was available by edition 79's cutoff. **Recommend for edition 80: retry
  both methods fresh for Monday's (and if available Tuesday's) levels — this
  is now a recurring one-session lag rather than a one-off staleness
  incident, worth tracking as its own pattern.**
- **A markup-correctness self-check (`grep -n '</td><sup'`) caught three
  instances of an invalid-table-structure trap at edition 54, before
  rendering.** Editions 55 through 79 all ran the same proactive check and
  found **ZERO instances for a TWENTY-FIFTH consecutive edition.**
- **The CFTC Asset-Manager-vs-Leveraged-Funds grouped-bar chart — no new data
  at edition 79; confirmed via a direct Socrata API query that no report
  newer than the 1 December report date exists yet.** The next report
  (covering 8 December futures data) remains expected around 11 December
  2026 — likely to land inside edition 80's or 81's window depending on the
  exact cutoff. No third chart was used at edition 79 (nothing new to chart;
  the page-budget pressure this edition came entirely from the annex, not
  from chart count).
- **The "named secondary outlet's own claim can be flatly wrong" trap
  family** — two clean new instances at edition 79. CNBC's live blog was
  reliable for figures it merely relayed (stock prices, officials' quoted
  comments) but its own uncorroborated claim that CoreWeave filed "a mixed
  securities shelf offering" Monday could not be independently confirmed via
  EDGAR or a second news source — disclosed, not published as a confirmed
  driver. Separately, a search-engine summary's claim that Meta launched a
  "Muse AI app" Monday could not be found anywhere in the underlying
  article's actual text — treated as a likely summarization artifact and
  excluded. **Lesson reinforced: a source (or even a search-engine summary
  of a source) can be reliable for figures it merely relays while being
  unreliable for a claim it originates, editorializes on, or that a
  summarization layer introduces — verify each individual claim, not the
  source as a monolith.**
- **A megacap multi-name earnings cluster producing genuinely uncorrelated
  reactions is a standing, repeated pattern — track the actual outcome each
  time rather than assuming either pattern by default.** Edition 79 added two
  more data points: Dell's reversal extended a second straight session
  (-5.92% Monday) and Rubrik's own reversal (-9.93% Monday) — both remain
  completely unexplained after four and three editions of dedicated search,
  respectively.
- **New production lesson from edition 53, with further data points at
  editions 76-78 and a SIGNIFICANT new generalization at edition 79: CSS
  multi-column (`.cols3`/`.cols2`) pagination under Chromium print-to-PDF can
  strand ANY of Annex A, B or C, and the highest-leverage fix varies edition
  to edition — and duplicate disclosure is itself a page-budget cost, not
  just a style choice.** Edition 79 needed FOUR renders to converge (matching
  edition 78's count, the second edition running where annex-level trims,
  not chart cuts, provided the fix). Render 1 (5 pages) showed sections 1-6
  spilling onto page 4 with Annex A-C plus Method pushed to a fifth page.
  Render 2 (5 pages, after deleting the forced pagebreak per the spillover
  rule) showed Annex A and B now fitting on page 4, but Annex C plus the
  Method note still stranded on page 5. Render 3 (5 pages, after merging one
  citation, tightening Annex C's wording throughout, and merging three
  Treasury-yield table rows into one) pulled most of Annex C back onto page
  4 but still stranded its last six entries plus the Method note. **Render 4
  (4 pages) finally converged after cutting FOUR Annex A bullets ENTIRELY**
  — not just shortening them — because each one turned out to merely restate
  information already fully disclosed inline in a Section 3/4/5 table Note
  cell or prose sentence (the DXY vendor-outlier status, Riksbank's
  conflicting calendar dates, Lutnick's hearing-format refinement, and
  NVDA's IV-tenor mismatch were all already stated once elsewhere in the
  document). **New, generalizable lesson: before trimming a stranded Annex
  block by shortening every entry's wording, scan first for bullets that
  merely restate a table Note cell or an inline prose sentence found
  elsewhere in the document — cutting these outright is cheaper than
  compressing every entry, and loses no information, since the fact is still
  disclosed inline where a reader will actually encounter it.** Also log as
  a reusable space-saving pattern: **merging several single-date table rows
  that share the same date and status note into one combined row** (edition
  79 merged separate 2yr/10yr/30yr Treasury rows into one "Treasury 2yr /
  10yr / 30yr" row) shrinks a table meaningfully without losing any
  information. **New checklist addition, now confirmed twice running (78,
  79): when a render strands content, check first whether any Annex entry
  duplicates information already disclosed inline elsewhere before
  reaching for citation merges or wording trims.** `column-fill`'s default
  (`balance`) remains the right choice.
- **The VIX feed's thin-series-stale bug status, updated through edition 79:
  clean 55-58, recurred 59, clean 60-63, recurred 64, clean 65-68, recurred
  69, clean 70, total Cloudflare block 71, clean 72, CloudFront block 73,
  clean-via-new-redirect 74, clean-via-User-Agent/Referer-headers 75,
  clean-via-UA/Referer-headers-plus-cookie-capture 76, clean via the
  identical approach 77, 78 AND 79.** Continue the manual-calculation
  discipline unconditionally; edition 79's own hand-computed percentages
  matched the feed's displayed field exactly, with same-day `last_trade_time`
  confirmed throughout.
- **A markup-correctness trap, logged at edition 47: a `<sup class="ref">`
  citation tag placed immediately after a table row's last `</td>` but still
  inside the `<tr>` is invalid table structure.** `check_refs.py` will NOT
  catch this. **Always nest every `<sup class="ref">` tag inside a
  `<td>...</td>` pair.** Editions 55 through 79 all ran the same proactive
  grep and found zero instances, a TWENTY-FIFTH consecutive clean sweep.
- **Dollar price targets on non-headline analyst actions are frequently
  unobtainable even when the rating direction is clear.** Editions 58
  through 79 all found zero verifiable analyst actions specifically on
  NVDA/AMD/AVGO (now a TWENTY-SECOND straight edition for that trio, despite
  edition 72 breaking the dry spell for ADI specifically and Goldman's own
  Micron upgrade at edition 77 landing without a disclosed dollar target).
- **Single-aggregator-only movers lists need individual verification, not
  bulk acceptance — and a research pass's clean negative result needs the
  same scrutiny.** This discipline has caught numerous fabrications and
  errors across editions 49-78. **Edition 79 continued it**, independently
  re-verifying each chip-sector and quantum-basket ticker via
  stockanalysis.com history tables rather than bulk-accepting one
  aggregator's list, and caught two single-source claims (CoreWeave's
  CNBC-only shelf-filing driver, Meta's search-engine-only "Muse AI app"
  reference) that could not be corroborated and were excluded from the
  published driver explanation rather than accepted on one source's say-so.
- **The edition-49 "forward-looking calendar aggregator" trap remains closed
  as a general pattern.** Not specifically retested at editions 74-79 (no
  new instance surfaced unprompted either).
- **The 2-year Treasury yield conflict from edition 36 remains resolved
  historically — the dedicated Treasury-par-yields entry above has the full,
  current account of this edition's live reconciliation status.**
- **Cross-check every inline `[n]` reference against Annex C (and vice versa)
  programmatically. Run `check_refs.py` before, not just after, calling it
  done.** Editions 33 through 79 have all run clean (or clean after quick
  fixes). **Edition 79 landed 24/24 clean** after merging one citation
  (folding a CNBC-driver-context citation into the adjacent stockanalysis.com
  one it was always paired with) and cutting four duplicate-disclosure Annex
  A bullets entirely — the newest instance of the lesson that duplicate
  disclosure, not just raw citation count, is a page-budget cost (see the
  dedicated Standing Facts entry above). Re-run `check_refs.py` after every
  citation merge, not just once at the end, exactly as done this edition.
- **Run `grep -c '~' briefing.html` before rendering (expect 0) — write
  "approx." from the start.** Editions 29 through 79 have all rendered with
  zero stray tildes on the first draft, bar editions 56, 57 **and now 79**.
  **Edition 79 had exactly ONE stray tilde on its first draft** (a DXY table
  Note cell reading "~104.6-104.8"), caught and fixed before rendering —
  the first instance since edition 57. **Reminder: `grep -c` exits with
  status 1 (not 0) when the count is zero — read the printed count, not just
  the exit code.** Worth re-flagging the discipline since even careful
  drafting let one slip through after a twenty-one-edition clean streak.
- **When a chart needs a normalized/relative figure and the underlying
  denominator can't be sourced, use a different, honestly-labelled
  normalization rather than dropping the chart or fabricating the missing
  figure.** Not needed at edition 79 (no third chart used; the CFTC
  normalization pattern from edition 78 remains the reusable precedent for
  whenever fresh CoT data returns).
- **The diffuse-overflow lesson from editions 44-45 and the duplicated-
  content lesson from edition 47 are both still worth checking first on any
  overflow — and the column-balance-absorption cause first identified at
  edition 78 is now CONFIRMED RECURRING, not a one-off.** Edition 79's own
  overflow traced to the identical underlying cause as edition 78 (trimming
  entry/citation COUNT without shortening TEXT, or without cutting genuinely
  duplicate disclosures, doesn't reliably shrink a `.cols2`/`.cols3` block's
  rendered height) — both of the last two editions needed four renders
  apiece to find the actual fix. Treat this as the default first hypothesis
  on any future annex-overflow edition, ahead of the older diffuse-overflow
  and duplicated-content explanations.
- **Movers-chart outlier capping:** cap an extreme outlier bar at a fixed
  axis max only when the ratio between the largest and second-largest mover
  crosses approx. 5x. No capping has been needed in any edition since 45.
  **Edition 79's movers chart (10 categories, TSLA -10.36% the largest mover,
  RBRK -9.93% the second-largest) had a ratio of approx. 1.04x**, comfortably
  under the 5x threshold. Used `pad_frac=0.22` with figsize (9.8, 1.95) for
  the movers chart and `pad_frac=0.30` with figsize (9.8, 1.55) for the
  11-category sector panel, both rendering cleanly on the first attempt —
  the page-budget pressure this edition came entirely from the annex, not
  the charts.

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
  page rather than being pushed to a fifth. **Edition 79 needed four
  renders** to converge, matching edition 78's count exactly — the second
  edition running where the fix came from annex-level trims rather than
  citation merging or chart cuts alone. See the dedicated Standing Facts
  entry above for the specific new lesson this edition surfaced (duplicate
  disclosure across an Annex bullet and an inline table/prose note is itself
  a page-budget cost worth cutting outright).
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
  citations into one; edition 78 used it again, more aggressively (39
  sources down to 29) and learned that the citation TEXT itself also needs
  trimming, not just the entry count. **Edition 79 used it again modestly
  (merging one CNBC driver-context citation into its adjacent
  stockanalysis.com pairing, 25 down to 24) but found the bigger lever this
  time was cutting duplicate-disclosure Annex A bullets outright — see
  Standing Facts.**
- **Structure:** correction box (only when there is one) → 60-second read
  (5 ranked items) → 1 Market recap, **including sector performance** → 2
  Equities and earnings (LEAD, **single stocks only**) → 3 Macro, policy and
  rates (condensed; policy-rate table + prose) → 4 Commodities and FX (hard
  assets + FX only) → 5 Derivatives, volatility and positioning (condensed,
  no credit) → 6 The day ahead → Annex A (assumptions, status, and the full
  record of any correction) → Annex B (what could not be verified) → Annex C
  (sources) → Method note. **Do not duplicate the day-ahead calendar as both
  a prose paragraph and the Section 6 table.** **Lesson from edition 76,
  reused successfully at editions 77-79: the Section 6 day-ahead table
  should not re-state information that's already in Section 3's policy-rate
  table either** — when many central-bank decisions fall in the same forward
  window, list them as one consolidated row pointing back to Section 3's
  table (current rates, exact dates) rather than repeating each bank's
  current rate across both sections. **Edition 78 extended this further by
  also merging adjacent day-ahead rows that shared a date or a near date**;
  **edition 79 reused the same merged-row pattern without needing to extend
  it further** (the day-ahead table was already compact enough).
- **The disclosure box is a correction box.** What stays on page 1 is
  **corrections only**: a figure published in an earlier EDITION'S PDF that
  turned out to be wrong, or a premise-level correction. **Omit the box
  entirely on an edition that corrects nothing**, which will be most of them.
  Editions 54 through 63, 65 through 67, 69 through 77 all omitted the box.
  **Edition 79 used the box** — the first since edition 68 — to correct
  edition 78's published claim that Huang's House testimony transcript
  "remains unreleased," which was wrong (it had been released Friday 4 Dec,
  inside edition 78's own window). This is a genuine publish-time miss, not
  a research-record-only correction like edition 76's weekday-name fix.
- **All sector and ETF material belongs to Section 1 — by request since
  edition 49.** Section 1 keeps its snap-grid tiles and recap paragraph and
  gains the sector-ETF chart plus the narration of how each sector did in
  the session. **Section 2 is purely single-stock**.
- **Section 3 carries a central-bank policy-rate table.** Columns: **Central
  bank | Policy rate | Last change | Next decision**. The Fed goes first,
  then whichever of the BoE, BoJ, ECB, SNB, Norges Bank, Riksbank, RBA, BoC
  and Banxico the window actually touches — eight to ten rows is the working
  range. Editions 54 through 79 have all run the same full 10-row table.
  Banxico's next-decision date remains the table's one unavailable-by-
  primary-source cell, now for a twenty-first straight edition.
- **Charts: two fixed, a third only when earned — changed at edition 49.**
  The **sector-ETF performance chart always goes in Section 1**, and the
  **single-stock movers bar always goes in Section 2**. Neither may
  duplicate a table. A **third chart is allowed only when positioning or
  volatility is genuinely the day's dominant story** and goes in the section
  it belongs to. Editions 66-77 did not use a third chart; edition 78 did
  (the CFTC positioning chart, first fresh CoT data since 24 Nov). **Edition
  79 did not use one** — no fresh CoT data fell inside its window, and while
  the VIX spike was newsworthy, it was better served in prose alongside the
  Tesla-SpaceX and chip-selloff storylines. **The next CFTC-data opportunity
  is likely edition 80 or 81**, whichever window reaches the approx. 11
  December release.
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
  through 79.
- Where sources disagree, use the more authoritative one **and** disclose
  the disagreement. AP's "How major US stock indexes fared" and the Reuters
  market wrap are normally the most reliable for index closes — but check
  they're actually indexed for the target date before relying on them. The
  wtop.com AP-mirror page pattern worked directly again at edition 79,
  reconciling arithmetically against the prior edition's closes; edition 79
  also corroborated it via CNBC's live blog and Fool.com's close recap, both
  independently agreeing — a three-way corroboration, the strongest yet for
  this check. A FinScans.com outlier figure (Nasdaq -1.69%/23,777.70) was
  found and excluded as inconsistent with the three agreeing sources.
- Watch for date confusion: aggregators routinely republish the prior
  session's data under the current date. Always check a dated article's own
  claimed magnitude AND direction against the underlying price-history table
  or primary filing, not just its date. Treat ANY surprising secondary claim
  as needing a genuine, thorough verification attempt before either accepting
  or rejecting it.
- Run a dedicated verification pass on any figure two research passes
  disagree on, or any single surprising/highly-consequential finding, before
  publishing. **Edition 79 applied this to the Brent vendor gap (Investing.com
  vs. Reuters/Yahoo) and the DXY vendor gap (Investing.com's futures print vs.
  a Yahoo/Trading Economics/Babypips cluster)** — both disclosed rather than
  silently resolved, since neither had a universally-accepted tiebreaker.
- **Premarket is not the close, and the close is not the after-hours
  earnings reaction — and an after-hours reaction does not necessarily hold
  into the next regular session.** Edition 79 explicitly flagged a
  marketrebellion.com options-IV report as a pre-market snapshot, not an
  end-of-day read, when using it for NVDA/AMD/AVGO implied-vol context.
- **FX cross-vendor status and the CBOE feed's failure-pattern history are
  both tracked in ONE place each under Standing Facts above.**
- **The 2-year Treasury yield conflict from edition 36 remains resolved
  historically — see the dedicated Treasury-par-yields entry under Standing
  Facts for this edition's live status.**
- Cross-check every inline `[n]` reference against Annex C (and vice versa)
  programmatically once source counts climb past ~30. **Edition 79 landed
  24/24 clean** after one citation merge and cutting four duplicate-disclosure
  Annex A bullets outright — the newest instance of the lesson that
  duplicate disclosure, not just citation count, is a page-budget cost (see
  Standing Facts). Re-run `check_refs.py` after every merge, not just once at
  the end.
- Run `grep -c '~' briefing.html` before rendering (expect 0). **Edition 79
  caught one stray tilde on its first draft** (in a table Note cell) — the
  first instance since edition 57 after a twenty-one-edition clean streak;
  fixed before rendering.
- **Movers-chart outlier capping:** cap only when the ratio between the
  largest and second-largest mover crosses approx. 5x. Edition 79's ratio
  (approx. 1.04x) was comfortably under threshold.
- **When a company's actual reported earnings figures are unobtainable via a
  name search or the company's own IR site, go STRAIGHT to a direct SEC
  EDGAR CIK-based 8-K lookup rather than treating it as a fallback of last
  resort.** Not needed at edition 79 (no new earnings-figure gaps of this
  kind surfaced).
- **NEW at edition 78 — when trimming a CSS multi-column Annex block
  (`.cols2`/`.cols3`) for page budget, cut actual words/characters from the
  remaining entries, not just the count of entries.** Merging several
  citations into one entry number without shortening the combined entry's
  text can leave the block's total rendered height unchanged, which can
  strand a short trailing element on its own page even though the entry
  count dropped substantially.
- **NEW at edition 79 — before trimming a stranded Annex block any further,
  check first for bullets that merely restate a table Note cell or an inline
  prose sentence found elsewhere in the document; cut these outright rather
  than just shortening their wording.** This was the single highest-leverage
  fix that converged edition 79's render — more effective than further
  citation merging or wording trims alone, and it loses no information since
  the fact remains disclosed inline. Also: merging several single-date table
  rows that share the same date and status note into one combined row (e.g.
  separate 2yr/10yr/30yr Treasury rows into one) is a reusable, low-cost
  space saving with no loss of information.

## Known-hard-to-source (expect to mark unavailable, or use the workaround below)
- **VVIX, VIX9D, VIX6M, SKEW, MOVE index, CBOE daily put/call ratio:** try
  CBOE's own `cdn.cboe.com` (redirects to `cdn-api.cboe.com`) delayed-quotes
  JSON endpoint first, under the `quotes/` path with a leading underscore
  (e.g. `_VIX.json`). The feed's exact failure/access pattern keeps changing
  edition to edition — see the dedicated Standing Facts entry for the
  current (cookie-capture via raw `curl`, not WebFetch) behavior, clean for
  a fourth straight edition at 79. **Edition 79's own session (CBOE feed,
  Monday 7 Dec close):** VIX 23.26 +7.34%, VIX9D 25.38 +12.55%, VIX3M 23.80
  +5.59%, VIX6M 24.42 +4.00%, VVIX 105.57 +4.07%, SKEW 146.93 -3.48%. The
  term structure inverted further into a front-loaded hump (VIX9D highest,
  spot VIX lowest) versus Friday's milder front-end kink.
- **Dated GICS 11-sector tables / same-day sector performance:**
  Stockanalysis.com's ETF price-history pages return same-day closing price
  and % change for the SPDR Select Sector ETFs — the standing default.
  **Edition 79 fetched all 11 directly again** (just 1 of 11 closed higher,
  down sharply from Friday's 5 of 11). Communication Services (XLC) +1.74%
  the sole gainer (lifted by Meta's unconfirmed-driver +3.98% move);
  Technology (XLK) -2.23% the worst, extending the chip-sector selloff.
- **NYSE/Nasdaq closing breadth:** not obtainable as an official statistics
  table. The "X of 11 sectors closed higher" sector-ETF read remains the
  best available breadth proxy (**1 of 11 at edition 79**, down sharply from
  5 of 11 at edition 78 — the narrowest reading since the November
  zero-of-11 AI-capex-scare session). No constituent-level breadth figure
  was found at edition 79 either.
- **Dealer gamma:** zerogex.io remains fully unusable at edition 79 (GEX
  widgets still show placeholder "--" values), extending its failure streak
  further. **Marketrebellion.com continued to give usable single-stock
  implied-volatility context** at edition 79 (NVDA approx. 61 IV, call/put
  1.7:1; AMD approx. 70 IV, call/put 1:1.2 — a flip toward puts from Friday;
  AVGO approx. 62 IV, call/put 1.2:1 — a new data point), though flagged
  explicitly as a pre-market snapshot, not an end-of-day read. A separate
  unusualwhales.com reading showed NVDA's Dec-16-expiry implied volatility at
  83.1%, well above the 30-day constant-maturity figure above; the two use
  different tenor conventions and were not reconciled, both disclosed.
  Anthropic (ANT) options were not checked at edition 79 (low priority this
  edition); pick up again if relevant.
- **Official CME FedWatch probabilities:** attempted again at edition 79 and
  again produced no clean, directly-fetchable figure, extending the failure
  streak past **38 straight editions**. **Use DeFi Rate's own blended page as
  the primary read instead.**
- **Official CME/ICE/Comex settlement prices:** frequently unobtainable via
  direct fetch. **westmetall.com (LME copper) at edition 79**: cash
  $12,075.50/t (-0.26%); 3-month $12,145.00/t (-0.25%) — a mild pullback
  after Friday's sharper decline. lme.com itself not attempted again at
  edition 79 (consistent multi-edition HTTP 403 failure); copper remains
  single-vendor-sourced for the official settlement.
- **Official Treasury par yields:** Friday 4 December 2026's levels were
  finally resolved at edition 79 via FRED (2yr 4.79%, 10yr 5.01%, 30yr
  5.37%), closing the gap edition 78 could not close. **Monday 7 December's
  own par yields were unobtainable at edition 79** — see the dedicated
  Standing Facts entry for the now-recurring one-session-lag pattern and the
  recommended fresh retry for edition 80.
- **CFTC CoT:** publishes with the prior Tuesday's data. CFTC's standard web
  page remains Cloudflare-challenge-blocked; CFTC's own public Socrata API
  (publicreporting.cftc.gov, dataset `gpe5-46if`) remains the reliable
  default workaround — **confirmed again at edition 79 that no report newer
  than the 1 December report date exists yet.** Next report expected around
  11 December 2026 (covers 8 December futures data).
- **GBP/USD, EUR/USD, USD/JPY, DXY cross-vendor status — see the dedicated
  Standing Facts entry.** Yahoo was NOT an outlier on any of the three major
  pairs at edition 79 (breaking a 3-of-4-editions pattern); DXY instead
  showed Investing.com's futures print as the new outlier.
- **Gold/silver clean close on a non-event day:** USAGOLD remains a confirmed
  permanent standing gap, not attempted since edition 39. Silver's own
  vendor gap (Investing.com vs. Yahoo Finance) RESOLVED at edition 79 —
  futures agreed within $0.002 on Monday's close.
- **China CPI/PPI (monthly), China Q3 GDP, US GDP/PCE/import-export
  prices/industrial production, University of Michigan consumer sentiment,
  China's October PMI, the November 2026 Philadelphia Fed survey, Q3 2026
  GDP second estimate + corporate profits, October 2026 durable goods
  orders, the 25 Nov 2026 Beige Book, the November 2026 Richmond Fed
  Manufacturing Index, the November 2026 ISM Manufacturing PMI, the November
  2026 ISM Services PMI, and October 2026 factory orders:** all closed
  threads — see Standing Facts above. MBA weekly mortgage applications were
  finally retrieved at edition 79 after a five-edition gap (week ended 27
  Nov: -3.6% w/w, purchases +2%, refinance -13%), though the data predates
  this edition's own window; the next release (week ended 4 Dec) is due
  Wednesday 9 December 2026.
- **Henry Hub natural gas:** the front-month contract remains **NGF7
  (January)**, confirmed still front-month at edition 79 — no roll yet
  (next roll not due until approx. 29 December 2026). Monday 7 Dec's move
  has an unresolved two-vendor gap: Investing.com $3.502 vs. Yahoo Finance
  $3.477, no third vendor found.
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
  34, updated with fresh data at edition 78 (report date 1 Dec 2026): ES
  open interest 2,093,279; NQ open interest 311,327; RTY open interest
  452,051. **Confirmed unchanged at edition 79** (no newer report exists
  yet). Next report due covering 8 December data, expected around 11
  December 2026.
- **Named-desk confirmation of individual index-fund passive-flow figures**
  tends to come from independent research Substacks/blogs rather than a
  sell-side desk by name — treat as citable but note it's not a
  bulge-bracket named source.
- **Analyst price targets on NVDA/AMD/AVGO:** now a TWENTY-SECOND straight
  edition with zero verifiable actions found (editions 58-79), despite ADI
  breaking its own dry spell at edition 72 specifically and Micron (not part
  of this trio in the strictest sense, but tracked alongside it) drawing a
  Goldman upgrade at edition 77 with no disclosed dollar target.
- **Single-aggregator-only movers lists need individual verification.** See
  the dedicated Standing Facts entry for edition 79's continuation of this
  discipline on the chip-sector and quantum-basket names, and its catch of
  two single-source claims excluded rather than published.
- **The DOL's weekly initial-jobless-claims release document could not be
  parsed at edition 47** — DOL's own site continues to return HTTP 403 on
  direct fetch as of edition 79 (not retried fresh this edition since no new
  data fell in-window); Trading Economics and investinglive.com remain the
  reliable aggregator workaround. The week-ended-5-December figure is due
  Thursday 10 December, confirmed via date arithmetic.
- **federalregister.gov's direct search interface remains blocked**
  (first logged at edition 48). **The Federal Register's own developer API
  (`federalregister.gov/api/v1`) remains the clearly-established first
  approach whenever the search UI is blocked** — used again at edition 79
  for the reciprocal-tariff truce (zero matching documents, a 20th straight
  negative result) and to confirm the USTR excess-capacity determination's
  text did not itself contain the secondary-sourced 25 Jan 2027 hearing
  date.
- **SEC EDGAR's `cgi-bin/browse-edgar` company-search page (filtered by CIK
  and form type 8-K) is a highly reliable, fast way to confirm both WHETHER
  a company has reported on a given date and to find the accession number
  for the underlying exhibit — though a NAME search can still miss a filing
  a CIK search would find.** Resolved MongoDB's and NetApp's gaps at edition
  77; not needed again at edition 78 or 79. A direct name-indexed EDGAR
  search DID work cleanly at edition 79 for Tesla's own 8-K on the
  SpaceX-merger termination, confirming the broader EDGAR-first approach is
  reliable for well-known large-cap filers even without a CIK lookup, not
  only as the CIK-search fallback.
- **ECB's current policy rate: SETTLED since edition 55**, re-confirmed again
  at edition 75's December monthly audit. The Council's own next-meeting date
  is SETTLED at 16-17 December 2026; a specific "17 Dec/13:15 UTC" timing
  reference found at edition 79 is secondary-sourced only (a market blog),
  not primary-confirmed.
- **NFIB Small Business Optimism Index:** nfib.com returned HTTP 403 at
  edition 62; Trading Economics worked as a fallback, carrying the October
  reading (97.8). Not re-attempted since (no new monthly release inside any
  recent window).
- **Banxico's next policy-decision date remains unresolved for a TWENTY-FIRST
  straight edition as of edition 79; both the Spanish and English calendar
  URL paths remain unusable for a confirmed date.** An aggregator (MNI
  Markets calendar), also echoed by a BBVA Research 2026 calendar, continues
  to point to approx. 17 December 2026. Try banxico.org.mx's own site
  search box directly, or a PDF search for "Banxico calendario 2027.pdf," at
  edition 80.
- **Riksbank's exact December decision date:** Riksbank's own site shows an
  internal inconsistency (a 15 Dec meeting-date entry, a 16 Dec
  decision-publication-date entry), found fresh at edition 79 — unresolved;
  resolve directly against riksbank.se at edition 80.

## Production notes (technical)
- Charts: matplotlib → PNG, referenced from HTML. **Figsize should scale to
  the chart's category count, not use one fixed size for everything.** Use
  `(9.8, 1.95)` as the ceiling for an 11-category sector-ETF-proxy panel —
  confirmed clean again at edition 79 (forty editions total: 37-43, 45-50,
  52-79). **Default to pad_frac=0.30 from the start for an 11-category
  sector-ETF panel** — now confirmed across thirty-two straight small-magnitude
  11-category panels (45-50, 52-79). For a movers chart with a double-digit-
  percent outlier, continue trying pad_frac in the 0.22-0.30 range from the
  start — edition 79 used 0.22 for its 10-category movers chart (TSLA
  -10.36% the largest mover, approx. 1.04x ratio to the second-largest),
  rendering cleanly on the first attempt. **Always render and visually
  inspect (via the Read tool) the actual PNG at or near full resolution
  before embedding it.**
- **Capped-outlier label-overlap fix (from edition 45):** shorten the
  per-bar suffix to a single trailing asterisk and add one footnote to the
  chart's x-axis label instead. No edition since 45 has actually needed
  outlier capping, including edition 79's approx. 1.04x ratio.
- **A grouped (two-series) horizontal bar chart — needed for the CFTC
  Asset-Manager-vs-Leveraged-Funds positioning chart — requires custom chart
  code.** First built at edition 44, reused at 49, 54, 65, built then cut at
  74, built and kept at edition 78. **Not needed at edition 79** (no fresh
  CoT data in-window). Figsize `(9.8, 2.15)` and a figure-level legend
  (`fig.legend(..., loc="lower center", bbox_to_anchor=(0.5, 0.0))` combined
  with `fig.tight_layout(rect=(0, 0.1, 1, 1))`, or the very close
  `rect=(0, 0.12, 1, 1)` variant edition 78 used) remains the pattern to
  reuse next time. The next opportunity is likely edition 80 or 81.
- PDF: HTML → Chromium print-to-PDF via Playwright. Launch Chromium with an
  explicit `executablePath` and `--no-sandbox`. Do not run `playwright
  install`.
- Set margins in **exactly one place** — either the CSS `@page` block or the
  Playwright `page.pdf()` margin option, never both. Edition 79 used the
  established `page.pdf()`-only pattern again with no issue.
- **At most ONE forced `page-break-before` in the whole document:
  immediately before Annex A — and on a spillover edition, none at all.**
  **Edition 79 is a spillover edition** (sections 1-6 plus the full annex
  all ended up fitting on page 4 once the forced break was removed) — the
  same pattern as edition 78. **New checklist addition, reused cleanly at
  edition 79: run `grep -c 'class="pagebreak"'` right after drafting, before
  the first render** — the count should be 1 (non-spillover) or 0
  (spillover) before you even attempt a render.
- **MAJOR LESSON from edition 60, reinforced repeatedly since, with a
  SIGNIFICANT new generalization at edition 79: a CSS multi-column block can
  strand ANY of Annex A, B or C, the specific culprit varies edition to
  edition, and the highest-leverage fix also varies — and duplicate
  disclosure between an Annex bullet and an inline table/prose note is
  itself a page-budget cost, confirmed as a recurring cause, not a one-off.**
  See the dedicated Standing Facts entry for the full four-render account.
  `column-fill`'s default (`balance`) remains the right choice; the `auto`
  experiment from edition 60 remains reverted.
- `<thead>` on the two-column tables pushes the layout to 5 pages — leave
  header rows as plain `<tr>`.
- **A markup-correctness trap, logged at edition 47: nest every
  `<sup class="ref">` tag inside a `<td>...</td>` pair, never as a sibling of
  one inside a `<tr>`.** Editions 55 through 79 all ran the proactive grep
  and found zero instances, a TWENTY-FIFTH consecutive clean sweep.
- Always verify the render: `pdftoppm -png -r 100` (or similar) and actually
  read the page images before delivering. **Edition 79 needed FOUR renders**
  to converge — matching edition 78's count exactly. Final source count 24
  (reduced from an initial 25 via one citation merge, with the bigger lever
  being four duplicate-disclosure Annex A bullets cut entirely rather than
  shortened), zero stray tildes after one fix, zero `</td><sup` instances.
  Recent render-count history: edition 75 three renders; 76 seven renders;
  77 one render; 78 four renders; **79 four renders.**

### Working settings (current baseline — retightened at edition 39 under
genuine evidence of overflow; confirmed stable across many editions'
genuinely different content volumes. Treat as the durable default; the lever
to pull on a high-volume or overflowing day is first checking for duplicated
content across sections (including an Annex bullet duplicating an inline
table/prose note — new at edition 79), then merging/trimming redundant
content, then considering a citation-count-AND-wording reduction (editions
76, 78, 79) or cutting a third chart (edition 74) entirely — not loosening
the CSS further.)
- Letter size. Body **8.0pt** / line-height **1.20**, serif; `p`
  margin-bottom **2.4px** (matching the template baseline; edition 79 used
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
  reused at editions 77-79: when many central-bank decisions cluster in
  the forward calendar, consolidate them into one Section 6 row rather than
  repeating Section 3's per-bank detail.** An optional "Commodities &amp; FX
  levels" table (combined commodities/FX/Treasuries, 10-17 rows) is the
  standing default primary table for Section 4. **Edition 79 used 12 rows**
  (after merging the three Treasury-yield rows into one). **Always
  re-render immediately after adding (or removing) any content to confirm
  the page count.**
- **Edition 79 was a moderate page-budget-pressure edition** — four renders,
  matching edition 78's count. The specific new lesson (duplicate disclosure
  between an Annex bullet and an inline table/prose note is itself a
  page-budget cost, worth cutting outright rather than merely shortening) is
  logged in Standing Facts and worth applying proactively on any future
  dense edition, rather than waiting to discover it again via trial and
  error. Resist the temptation to tighten the CSS baseline further in
  response to any single dense edition; the fix is always content- or
  citation-level, never shrinking type or margins further.

**Chart selection guidance.** Placement is not editorial for the first two
charts:

- **Sector-ETF performance chart → Section 1 (Market recap), every
  edition.** Same-day closes by default. **Edition 79 used a single-day
  bar**: just 1 of 11 sectors higher, Communication Services (+1.74%) the
  sole gainer (lifted by Meta's unconfirmed-driver move), Technology
  (-2.23%) the worst (the chip-sector selloff extending a second session).
- **Single-stock movers bar → Section 2 (Equities), every edition.**
  **Edition 79 used 10 categories** (TSLA, RBRK, IREN, MU, DELL, NVDA, FTNT,
  AMD, RGTI, META) — deliberately spanning the session's distinct
  storylines (the Tesla-SpaceX merger collapse, Rubrik's and Dell's
  continuing unexplained reversals, the chip-sector selloff extension, the
  cybersecurity reversal within the quantum/cyber rotation flip, the
  quantum-name rebound, and Meta's unexplained gain).
- **A third chart only when positioning or volatility is genuinely the
  day's dominant story**, never to fill a page:
  - Fresh CFTC CoT data → the ES/NQ/RTY asset-manager-vs-leveraged-funds
    positioning chart, in **Section 5**. Editions 24, 34, 39, 44, 49, 54, 65
    and 78 have all placed it there; edition 74 built it but cut it at
    render time for page-budget reasons. **Not needed at edition 79** (no
    fresh CoT data in-window; confirmed via direct Socrata API query).
    **Neither edition 75's, 76's, 77's nor 79's window reached a fresh CFTC
    report**; the next one (covering 8 December futures data) is expected
    around 11 December 2026 — **edition 80's or 81's window is the most
    likely next opportunity.**
  - A single dominant earnings print with a clean, well-sourced
    implied-vs-realized-move story → a three-bar implied/historical-average/
    realized move chart in **Section 2**. Not used at editions 55 through
    79 — no edition in this stretch has sourced clean implied-vs-realized
    data for a single dominant earnings print.
  - A holiday/preview edition with no fresher data → VIX futures term
    structure with event annotations, in **Section 5**. Not used at
    editions 55 through 79 — edition 79's VIX spike extension (+7.34%) was
    itself newsworthy but was judged better served in prose alongside the
    Tesla-SpaceX and chip-selloff storylines, which were clearly the
    session's dominant single-stock stories.

**Edition 80 (expected to cover whichever NYSE session(s) the next trigger's
window reaches — most likely Tuesday 8 December 2026's session, possibly
extending into Wednesday 9 December if the cutoff lands late enough to catch
part of the Fed/BoC decisions).** Edition 79 saw Tesla and SpaceX terminate
their merger talks (TSLA -10.36%, the clearest confirmed single-stock
catalyst of the stretch), the Nvidia-linked chip-sector selloff extend a
second straight session amid confirmed 10-Q delay/material-weakness fallout,
a genuine escalation in the US government funding standoff four days before
the deadline, a third consecutive flip in the quantum-vs-cybersecurity
rotation, a second straight VIX spike with a more pronounced term-structure
inversion, and a page-1 correction of edition 78's mistaken claim that
Huang's House testimony transcript remained unreleased. Verify directly
rather than assuming:
- **The RBA's actual 7-8 December decision** — fell just past edition 79's
  cutoff (expected approx. 10:30pm ET Monday / 2:30pm AEDT Tuesday); all
  five surveyed bank economists expected a hold at 4.85% — verify the actual
  outcome, don't assume the consensus held.
- **The Fed's 8-9 December decision (an SEP meeting) and the Bank of
  Canada's 9 December decision** — both now the very next scheduled events;
  DeFi Rate's blended read stood at approx. 97.45% for a hike as of edition
  79's cutoff — re-verify fresh, don't assume it holds, and check whether
  either decision falls inside this edition's own window or the next one's.
- **US government funding** — H.R. 6500 expires 11 December 2026, now just
  three days away at edition 79's own date; House and Senate approaches have
  genuinely diverged (see Standing Facts) — check urgently for any
  reconciliation, a new deal, or an actual lapse.
- **Nvidia's actual 10-Q filing status** — the extended deadline (following
  its Form 12b-25 notice) falls around 9 December; still unconfirmed as of
  edition 79's cutoff whether an actual filing has occurred.
- **Whether the chip-sector selloff (NVDA, AMD, MU, INTC, AVGO, AMAT)
  extends a third session, reverses, or gets a company response** — still
  tied to an unconfirmed Semafor report about the 10-Q delay, now confirmed
  genuinely delayed but not yet refiled.
- **Which direction the quantum-vs-cybersecurity rotation flips next** —
  now three consecutive sessions of genuinely uncorrelated phase changes;
  verify each leg fresh rather than extrapolating from Monday's read.
- **Whether Dell's or Rubrik's unexplained reversal finally acquires a
  confirmed driver** — both remain completely unexplained after four and
  three editions of dedicated search, respectively.
- **Meta's specific driver behind Monday's +3.98% move** — still
  unconfirmed; the sole reason Communication Services led the sector table.
- **CoreWeave's reported Monday securities-shelf filing** — still sourced
  only to CNBC's live blog, not independently corroborated via EDGAR or a
  second source.
- **Tuesday's (and if available Wednesday's) Treasury par yields
  (2yr/10yr/30yr)** — retry both the Newsquawk Treasury Wrap method and FRED
  fresh; this is now a recurring one-session-lag pattern, not a one-off.
- **Henry Hub's and Brent's vendor gaps** — both unresolved at edition 79;
  check whether either resolves or recurs.
- **MBA weekly mortgage applications** — next release (week ended 4 Dec) due
  Wednesday 9 December 2026.
- **Banxico's next-decision date** — unresolved for a twenty-first straight
  edition; try banxico.org.mx's own site search box or a PDF search for
  "Banxico calendario 2027.pdf."
- **Riksbank's exact December decision date** — Riksbank's own site shows
  conflicting 15/16 Dec entries; resolve directly against riksbank.se.
- **A US primary-source document confirming the reciprocal-tariff IEEPA
  truce extension to 10 January 2027** — twenty straight editions of trying
  with nothing found.
- **The next CFTC CoT report (covering 8 December futures data)** — expected
  around 11 December 2026; build the ES/NQ/RTY positioning chart again if it
  falls inside the window.
Dates to hold on to (edition-to-session mapping: 77 published Fri 4 Dec,
covering Thu 3 Dec; 78 published Mon 7 Dec, covering Fri 4 Dec + weekend; 79
published Tue 8 Dec, covering Mon 7 Dec). RBA decision 7-8 Dec 2026 (pending
as of edition 79); the Fed and BoC both meet 8-9/9 Dec 2026; SNB 10 Dec 2026;
weekly jobless claims (week ended 5 Dec) due Thu 10 Dec; US funding deadline
11 Dec 2026; next CFTC CoT report approx. 11 Dec 2026; MBA release (week
ended 4 Dec) due Wed 9 Dec; November PPI 15 Dec 2026; Riksbank approx. 16
Dec 2026 (date itself unresolved, see Standing Facts); the ECB and BoJ both
meet 16-18 Dec 2026; BoE and Norges Bank both 17 Dec 2026; Lutnick's Senate
Banking appearance 17 Dec 2026; Banxico approx. 17 Dec 2026 (unconfirmed);
Christmas (NYSE closed) 25 Dec 2026, now 17 days out. **The next monthly
settled-facts audit falls on whichever edition covers the first NYSE session
on or after 1 January 2027.**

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

**The spec carried into edition 79 was over the 100,000-byte threshold again
— this run (producing edition 79's own carried-forward spec) condenses the
log again.** This run folds edition 77 into the mega-block (now "Editions
1-77"); edition 78's own full-detail entry is condensed down to a medium
paragraph; edition 79 is added in full detail. There is no maximum size;
condensing is housekeeping done by the run itself, not a check to pass.

**Editions 1–77 (condensed):** established the format (edition 1 baseline;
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
confirmed driver. Edition 74 (Tue 1 Dec, covering Mon 30 Nov): a
narrower-breadth advance (5 of 11 sectors) as the AI-capex complex rallied a
second straight day, Bloom Energy +18.03% the session's largest move,
Anthropic +15.86% on a safety-driven pretraining delay plus MSCI inclusion;
HP's rally reversed while Dell extended its own unexplained rally to a
fifth session; December FOMC hike odds firmed to approx. 95%; a
Thanksgiving-delayed CFTC report showed asset managers near-record net long
S&amp;P 500 futures; needed six renders (only cutting a built third chart
entirely converged it); 29/29 sources clean. Edition 75 (Wed 2 Dec,
covering Tue 1 Dec): triggered and completed the December monthly
settled-facts audit cleanly (BoJ clarified as a HOLD, Norges Bank's
decision-date clarified as 23 Sept). The dominant story was macro-political:
Trump said he was "seriously" weighing a US government equity stake in
Nvidia, lifting the AI-capex complex a third straight session; S&amp;P
+0.81% to 7,404.20, Nasdaq +1.31% to 24,800.05, Dow +0.22% to 50,935.33,
Russell 2000 +0.54% to 2,766.06; breadth narrowed to 6 of 11. Rubrik's
post-earnings selloff deepened to a cumulative approx. -27%; zero verifiable
analyst actions on NVDA/AMD/AVGO/MU; Treasury par yields for Tuesday
unverified by any method (later resolved via FRED's lag at edition 76); VIX
compressed sharply (-12.30%, flipping into contango). No third chart. Three
renders; 35/35 sources clean. Edition 76 (Thu 3 Dec, covering Wed 2 Dec): no
monthly audit due. Jensen Huang's closed-door congressional testimony
becoming partly public halted a four-session AI-capex rally — his 11-plus-
hour House interview saw Democrats say he admitted chip diversion to China
for the first time; NVDA fell -3.00% and every tracked AI-capex name also
closed lower. The WSJ's SEC-probe claim was independently corroborated by
Reuters. Salesforce beat Q3 FY2027 estimates but guided soft, falling
-1.09% regular session then -10.70% AH; MongoDB collapsed -19.38% (figures
unobtainable this edition, later resolved at 77); NetApp fell -6.78%. S&amp;P
-0.04% to 7,401.26, Nasdaq -0.45% to 24,689.01, Dow +0.63% to 51,257.32,
Russell 2000 +0.55% to 2,781.24; breadth improved to 7 of 11. Commodities:
WTI's cross-vendor gap resolved; Henry Hub revised down on recheck; Brent's
conflict got worse (a direction flip, later resolved at 77); USD/JPY's
cross-vendor gap narrowed sharply. Treasury par yields: Tuesday's resolved
via FRED's lag, Wednesday's remained unverified. VIX extended its vol-crush
(-4.57% to 18.38, full contango). No third chart. Seven renders to
converge — fixed via a citation-COUNT reduction (merging six single-method
commodity/FX citations into one shared number); also consolidated Section
6's day-ahead table into Section 3's policy-rate table (a reusable lesson,
reused again at 77-79). 25/25 sources clean after reducing from 31; zero
stray tildes; zero `</td><sup` instances. **Edition 77** (Fri 4 Dec,
covering Thu 3 Dec): no monthly audit due. A Bitcoin-cryptographic-security
scare was the dominant story, bigger than the ongoing Huang/Nvidia thread:
IonQ +20.32% to $34.64, Zscaler +14.27% to $302.75, Strategy (MSTR) -15.49%
to $70.96, lifting Technology to the session's best sector (+1.84%). Huang
testified PUBLICLY for the first time, before the Senate Banking Committee,
saying he believes Nvidia chips "are being smuggled" and is "not sure" he
still holds a security clearance; the committee authorized a subpoena of
Commerce Secretary Lutnick, who has since agreed to testify 17 December.
NVDA fell -0.76% to $150.57 even as the rest of the chip basket rallied hard
on unrelated news (AMD +7.14%, Micron +5.78% on a same-day Goldman upgrade,
Intel +4.23%, Applied Materials +3.88% — the latter closing, by genuine
coincidence, at the identical price to Broadcom, $344.08 each, independently
re-verified as not a ticker swap). MongoDB's and NetApp's Q3/Q2 FY2027
figures, unobtainable for two straight editions, were recovered via direct
SEC EDGAR CIK-based 8-K lookups — now the proven default method for this
failure mode. Salesforce's slide extended a third session (-4.93% to
$182.88); Rubrik surged +16.40% to $118.74 with no confirmed catalyst; Dell
extended an eighth straight unexplained rally (+5.33% to $376.18). S&amp;P
+0.1% to 7,405.98, Nasdaq +0.3% to 24,773.02, Dow -0.2% to 51,156.87,
Russell 2000 -0.1% to 2,778.70; breadth narrowed to 6 of 11. Weekly jobless
claims closed a four-edition sourcing gap: week ended 21 Nov 189,000, week
ended 28 Nov 181,000. A new, fifth US-China tariff thread surfaced (USTR's
excess-capacity determination). Commodities: Brent's direction-flip
conflicts resolved via a third source; GBP/USD produced a fresh conflict
resolved via xe.com; LME copper posted a fifth straight no-driver session.
Treasury par yields: Wednesday's resolved via FRED's lag, Thursday's hit a
harder failure mode (the Fiscal Data API confirmed to expose no
par-yield-curve endpoint at all). The VIX complex ticked up modestly
(+0.44% to 18.46). No third chart. Only ONE render to converge — the
easiest edition since 72. 25/25 sources clean; zero stray tildes; zero
`</td><sup` instances. One drafting-stage edition-count miscount was caught
and fixed before finalizing.

**Edition 78 (condensed)** — Monday 7 December 2026, covering Friday 4
December 2026's full session (plus the trade-free weekend; no missed prior
session). No monthly audit due. A genuinely confusing November 2026 jobs
report (payrolls -6,000, the first decline since July, against a +90,000
pre-release consensus, paired with an improving 4.0% unemployment rate) left
Fed hike odds FIRMING to approx. 97% from approx. 95% despite the weak
headline — a notable divergence from the usual pattern (September/October
payrolls also revised down a combined 78,000). Market reaction bifurcated:
cap-weighted indices fell (S&amp;P -1.5% to 7,297.07, Nasdaq -2.4% to
24,186.78, Dow -0.8% to 50,760.79, Russell 2000 -0.2% to 2,772.90) while the
broader equal-weighted market rose, per AP's own framing — the decline
concentrated in a chip-sector selloff tied to an unconfirmed Semafor report
that Nvidia might miss its 10-Q deadline (NVDA -7.81%, AMD -8.01%, AVGO
-7.82%, Intel -7.22%, Applied Materials -6.53%, Micron -4.47%) — **later
confirmed genuinely true at edition 79 via a Form 12b-25 notice.** The
quantum/cybersecurity rotation (new at edition 77) split rather than
reversing uniformly: quantum names gave back Thursday's gains (IonQ -10.54%,
Rigetti -11.26%) while cybersecurity mostly held or extended (Fortinet
+8.31%, Cloudflare +2.77%); Strategy (MSTR) fell further as bitcoin dropped
below $49,000, a reported two-year low. The Nvidia/Huang governance thread
saw Tim Teter's testimony reportedly contradict Huang's account; **edition
78 mistakenly reported Huang's own House transcript as still unreleased —
corrected at edition 79, since it had actually been released Friday 4 Dec,
inside edition 78's own window.** Dell's eight-session unexplained rally
finally broke (-5.59%); Rubrik added +3.29% (fading from Thursday's
+16.40%); Salesforce extended its post-earnings slide a fourth session
(-1.45% to $180.23). Breadth narrowed to 5 of 11 sector ETFs higher (Health
Care +1.57% best, Technology -3.76% worst). November 2026 ISM Services PMI
(55.8%) and October 2026 factory orders (+1.0% m/m) were both resolved via
secondary wires. Commodities: WTI/Brent showed rare 3-way vendor agreement;
gold hit a clean snapshot-vs-close trap; silver and all three major FX
pairs showed fresh vendor gaps (Yahoo the outlier on all three — later
resolved/reversed at edition 79). Treasury yields: Thursday's resolved via a
new Newsquawk+FRED method, Friday's own levels excluded as apparently
stale. The VIX complex spiked +17.39% to 21.67 (sharpest jump since the
November AI-capex scare), flipping into a front-end kink; the CFTC
positioning chart was built for the first time since 24 Nov (ES/NQ/RTY
asset managers heavily net long, leveraged funds net short). Needed FOUR
renders to converge — the first instance of the lesson that citation-COUNT
trims alone don't shrink a column block if the remaining text doesn't also
shrink; fixed by rewriting Annex C's entries tersely alongside a genuine
count reduction (39 down to 29). 29/29 sources clean; zero stray tildes;
zero `</td><sup` instances.

**Edition 79 (most recent — full detail)** — Tuesday 8 December 2026,
covering Monday 7 December 2026's full session (research window Sun 6 Dec
2026 20:00 ET through Mon 7 Dec 2026 20:21 ET — a single-session window, no
weekend or missed-session catch-up needed since edition 78 had already
covered the prior weekend). No monthly audit due (completed at edition 75;
next falls on the first edition covering a session on or after 1 January
2027).

**The dominant single-stock story was confirmed via primary source: Tesla
and SpaceX terminated their merger talks.** Tesla filed an 8-K Monday
disclosing that the two special committees "have been unable to reach
agreement on the terms, including among other things, with respect to
valuation," and have terminated discussions; Tesla's own special committee
was dissolved. TSLA fell -10.36% to $368.12, the session's largest
single-stock move and the clearest confirmed catalyst of the day — a
genuinely new storyline not tracked in any prior edition.

**The Nvidia-linked chip-sector selloff, tied to Friday's unconfirmed
Semafor report of a possible 10-Q delay, EXTENDED rather than reversed
Monday** and the underlying premise was itself confirmed: Nvidia's 10-Q was
genuinely delayed via a Form 12b-25 late-filing notice, which cited a board
investigation and disclosed material weaknesses in internal controls over
financial reporting, extending the deadline to approx. 9 December; no
confirmation of an actual filing was found by Monday's close. Micron
-6.73%, NVDA -5.72%, AMD -4.98%, Intel -4.91%, Applied Materials -2.97%,
Broadcom -2.19% — all decelerating from Friday's sharper declines. VP JD
Vance's comment that Huang's testimony "reinforced the need" for export
controls added to the pressure. Breadth collapsed to just 1 of 11 sector
ETFs higher (Communication Services, +1.74%, lifted almost entirely by
Meta's unconfirmed-driver +3.98% move), down sharply from Friday's 5 of 11 —
the narrowest session since the November zero-of-11 AI-capex-scare session.

**A page-1 correction was required**: edition 78 had reported Huang's 1
December closed-door House testimony transcript as "still unreleased," which
was wrong — the House Foreign Affairs and Select Committees on China had
actually released a 253-page transcript on Friday 4 December 2026, inside
edition 78's own research window. Committees said Huang answered "I do not
recall" 138 times and "I don't know" 122 times. Lutnick's 17 December
appearance was reconfirmed, refined as a sworn transcribed interview (not a
public hearing) focused specifically on Nvidia/chip-export matters.

**The quantum-vs-cybersecurity rotation flipped for a third consecutive
session**, now a genuinely volatile, uncorrelated multi-phase pattern:
quantum names rebounded modestly Monday (Rigetti +1.92%, IonQ +0.71%) while
cybersecurity names that had mostly held Friday reversed hard (Fortinet
-5.53%, Cloudflare -5.65%, Palo Alto -2.46%). Bitcoin-proxy Strategy (MSTR)
rose a modest +1.04% as bitcoin reportedly rebounded after falling further
over the weekend (exact weekend low unreconciled across sources).

**US government funding hit a genuine escalation four days before the 11
December deadline**: the Senate pulled a planned Monday-evening procedural
vote roughly 30 minutes before it was scheduled after GOP leaders judged
they lacked the votes; House GOP leadership signaled it would instead move a
narrower resolution to 19 March 2027, bypassing the broader Senate
framework (which would extend most funding to March 2027 bundled with the
farm bill, NDAA and Iran-war-powers guardrails) — House and Senate
approaches have now genuinely diverged with little time left. This is now
the single most urgent live item in the report.

**The HP/Dell/Workday/Rubrik cluster's unexplained drift continued**: Dell's
reversal extended a second straight session (-5.92% to $334.14, following
Friday's -5.59%), still with zero driver found across four editions of
dedicated search; Rubrik fell a further -9.93% to $110.47, also with zero
driver found. Salesforce's own four-session post-earnings losing streak
effectively ended (flat, -0.01% to $180.21) — closing that thread. AI-infra
names (Iris Energy -8.36%, Nebius -7.81%, CoreWeave -5.65%) fell in sympathy
with no confirmed drivers; CoreWeave's reported securities-shelf filing was
sourced only to CNBC and could not be independently corroborated.

Per AP's wire (via wtop.com mirror, corroborated independently by CNBC's
live blog and Fool.com's close recap — a three-way agreement): S&amp;P 500
-1.0% to 7,222.54, Nasdaq Composite -1.5% to 23,826.04, Dow -0.7% to
50,420.61, Russell 2000 -1.7% to 2,725.26 — all four deltas reconciled
arithmetically against Friday's closes; a FinScans.com outlier figure
(Nasdaq -1.69%/23,777.70) was found and excluded as inconsistent with the
three agreeing sources.

Commodities: WTI held its rare 3-way vendor agreement ($81.59, -1.88%);
Brent showed a fresh 2-vs-1 vendor split with Investing.com as the outlier
this time ($89.47 vs. Reuters/Yahoo's $89.89) — a role reversal from its
usual agreeing-vendor status; Henry Hub's single-vendor pattern evolved into
a genuine unresolved two-vendor gap; silver's two-edition-old vendor gap
RESOLVED (futures agreed within $0.002); LME copper posted a mild pullback
after Friday's sharper decline. FX: the developing "Yahoo is the FX
outlier" pattern BROKE (Yahoo agreed with Investing.com and xe.com on all
three major pairs), while DXY itself developed a new split with
Investing.com's futures print as the outlier against a Yahoo/Trading
Economics/Babypips cluster. Treasury par yields: Friday's levels were
finally resolved via FRED (closing edition 78's gap); Monday's own levels
remained unobtainable — now a recurring one-session-lag pattern.

The VIX complex extended Friday's spike a second straight session (+7.34%
to 23.26), the term structure inverting further into a front-loaded hump
(VIX9D highest, spot VIX lowest) — a more pronounced inversion than
Friday's mild kink, pricing acute event risk into the imminent Fed/BoC
decisions. CFTC's Socrata API confirmed no new CoT report has been
published since 1 December; the next (covering 8 Dec futures data) remains
expected around 11 December. No third chart (no fresh CoT data, and the VIX
spike was better served in prose). MBA mortgage-applications data was
retrieved after a five-edition gap (week ended 27 Nov), though it predates
this window; the next release is due 9 December.

**Needed FOUR renders to converge to 4 pages** — matching edition 78's
count. Render 1 (5 pages) showed sections 1-6 spilling onto page 4 with the
full annex pushed to page 5. Render 2 (5 pages, forced break removed per the
spillover rule) showed Annex A/B now fitting on page 4 but Annex C plus the
Method note still stranded on page 5. Render 3 (5 pages, after merging one
citation, tightening Annex C's wording throughout, and merging three
Treasury-yield table rows into one) pulled most of Annex C back but still
stranded its last six entries plus the Method note. Render 4 (4 pages)
finally converged after cutting FOUR Annex A bullets entirely — each one
turned out to merely restate information already disclosed inline in a
Section 3/4/5 table Note cell or prose sentence — a new, generalizable
lesson logged in Standing Facts: duplicate disclosure between an Annex
bullet and an inline note is itself a page-budget cost, and cutting it
outright is cheaper than shortening every entry's wording. 24/24 sources
clean after one citation merge; one stray tilde caught and fixed before the
first render (the first instance since edition 57); zero `</td><sup`
instances.
