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
  applied correctly for **fifty-eight straight editions (33 through 80)** —
  treat as settled. Edition 79 read "Tuesday 8 December 2026," covering Monday
  7 December's session — confirmed correct (`date -d "2026-12-08" +%A` =
  Tuesday). Edition 80 read "Wednesday 9 December 2026," covering Tuesday 8
  December's session — confirmed correct (`date -d "2026-12-09" +%A` =
  Wednesday).
- **The window line must start at the given research-window start, not
  earlier.** Edition 23 was given a window starting 2026-09-16 20:00 ET and
  printed "Tue 15 Sept close/AH," which claimed a session the previous edition
  already covered. Edition 29 phrased this as "Window: Thu 24 Sept 20:00 ET –
  Sun 27 Sept 20:22 ET (Fri 25 Sept close/AH + weekend)" — stating the given
  window bounds first and the actual session covered in parenthetical, which
  reads cleanly and avoids both traps. Editions 30 through 79 all reused the
  same pattern — now confirmed clean across **fifty-two consecutive editions**.
  Edition 79 phrased it "Window: Sun 6 Dec 2026 20:00 ET – Mon 7 Dec 2026
  20:21 ET (Mon 7 Dec close/AH, the window's one NYSE session)" — continuing
  the pattern cleanly on a single-session edition. Edition 80 phrased it
  "Window: Mon 7 Dec 2026 20:00 ET – Tue 8 Dec 2026 20:21 ET (Tue 8 Dec
  close/AH, the window's one NYSE session)" — continuing the pattern cleanly
  again. No further confirmation needed; treat this as settled.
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
  about to write. Editions 66 through 80 all ran this check and found it
  clean every time — **edition 79 confirmed `date -d "2026-12-08" +%A` =
  Tuesday, `date -d "2026-12-07" +%A` = Monday (session covered), `date -d
  "2026-12-06" +%A` = Sunday (window start), and `date -d "2026-12-11" +%A` =
  Friday (the funding deadline referenced in prose), all matching the date
  line, window parenthetical, and body text.** Edition 80 confirmed `date -d
  "2026-12-09" +%A` = Wednesday, `date -d "2026-12-08" +%A` = Tuesday
  (session covered), `date -d "2026-12-07" +%A` = Monday (window start),
  `date -d "2026-12-11" +%A` = Friday (funding deadline), `date -d
  "2026-12-10" +%A` = Thursday (jobless claims due), and `date -d
  "2026-12-15" +%A` = Tuesday / `date -d "2026-12-16" +%A` = Wednesday
  (Riksbank's meeting and announcement dates, newly resolved this edition) —
  all matching the date line, window parenthetical, and body text. This trap is not confined to a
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
  discipline on every dense multi-name cluster regardless. **No new near-miss
  surfaced at edition 80** (SAIL, FTNT, RBRK, SNPS, NVDA, AMD, MU, INTC, TSLA
  and META all closed at well-separated prices Tuesday) — the discipline is
  cheap enough to run every edition regardless of whether it ever finds
  anything.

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
weekend, so there was no catch-up gap). **Edition 80 was also a
single-session edition** (window Mon 7 Dec 20:00 ET – Tue 8 Dec 20:21 ET,
covering only Tuesday 8 December's session; edition 79 had already covered
Monday, so again no catch-up gap). **Thanksgiving (Thursday 26 November
2026) and the following half-day session (Friday 27 November) remain
SETTLED.** **Veterans Day (Wednesday 11 November 2026) remains resolved/closed
history.** **No new US holiday fell inside edition 79's or edition 80's
window** (Monday 7 and Tuesday 8 December were both ordinary trading days);
the next US market holiday is
Christmas (Friday 25 December 2026, NYSE closed) — now **sixteen days out**
as of this edition's date (9 Dec), comfortably inside the three-week mark.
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
  meeting: 8-9 December 2026, an SEP meeting — decision Wednesday 9 December
  2:00pm ET / 2:30pm ET press conference. This fell just past edition 79's
  window and again just past edition 80's own window (which ended Tuesday 8
  Dec 20:21 ET); it will almost certainly land inside edition 81's window.**
- **SETTLED (historical) — FOMC minutes from the 27-28 October meeting,
  closed as of edition 67, do not re-derive.** Released Wednesday 18 November
  2026, 2:00pm ET. Beyond the already-known 10-2 vote, the minutes describe
  most participants supporting the hold while "some" favored a 25bp hike; the
  "vast majority" saw inflation upside risks, and many participants explicitly
  flagged the AI capital-spending buildout as a material inflation risk. The
  Desk's own dealer survey showed a median expectation of one more hike in
  December.
- **Rate-path odds: approx. 98% for a December 25bp hike as of edition 80,
  up slightly from approx. 97.45% at edition 79 — firming continued
  incrementally into the meeting itself.** DeFi Rate's own blended
  prediction-market page (Kalshi, Polymarket), re-checked fresh Tuesday 8 Dec
  2026 approx. 8:09pm ET, read approx. 98% (Kalshi 98.5%, Polymarket 98.0%
  last-trade). **The Fed's own blackout period for the 8-9 Dec meeting runs
  28 Nov–10 Dec 2026** — no FOMC-voter speeches were found or expected inside
  edition 80's window either. **CME FedWatch was NOT re-attempted at edition
  80**, per the standing workaround (its practical fetch-failure streak
  still stands at **38 straight editions** through edition 79) — **DeFi
  Rate's blended page remains the primary number.** The Fed's decision lands
  Wednesday 9 December, just past edition 80's own cutoff.
- **US-China tariff threads: still FIVE distinct threads as of edition 80,
  but a SIGNIFICANT, not-yet-primary-confirmed development surfaced on
  thread (4) this edition, possibly explaining its 20+-edition dead end.**
  Do not conflate: (1) the Section 301 178-product exclusion
  extension (Federal Register Doc. 2026-22925, resolved at edition 61) —
  settled; (2) edition 63's second, narrower Federal Register filing (Doc.
  2026-22867, the maritime/port-fee Section 301 action, suspended through
  9-10 Jan 2027) — settled; (3) a related but DISTINCT Bureau of Industry and
  Security export-control suspension through 10 Jan 2027, identified at
  edition 66 — settled; (4) **the broader 10%-rate "reciprocal tariff" IEEPA
  truce with China** (reportedly extended by Treasury Secretary Bessent on 23
  September to 10 January 2027) — still unconfirmed by any US primary
  document after twenty-one straight editions of trying (60-80); **edition
  80's research surfaced secondary coverage (NPR, SCOTUSblog, PBS, CFR, all
  dated 20 Feb 2026) reporting that the US Supreme Court struck down the
  IEEPA tariffs entirely in February 2026 on major-questions-doctrine
  grounds — covering both the fentanyl-linked and "reciprocal" IEEPA
  tariffs — with the administration reportedly responding via a separate,
  capped Section 122 global tariff (effective late Feb 2026, lapsing after
  approx. 150 days) and rebuilt China-specific duties under Section 301
  (threads (1)-(3) above). If accurate, the "10 Jan 2027 truce" this report
  has chased for 20+ editions may describe only China's own unilateral
  suspension of its retaliatory tariffs/export controls, not a surviving US
  IEEPA mechanism — which would explain the persistent dead end. NOT YET
  CONFIRMED via a primary court document (a case docket or supremecourt.gov)
  — top open thread for edition 81, which should also determine what, if
  anything, replaced the Section 122 tariff after its own cap lapsed.**
  (5) **the USTR Section 301 "excess capacity" investigation determination**
  — confirmed at edition 80 via the Federal Register API to in fact comprise
  **14 separate country-specific notices** (China Doc. 2026-24549; also
  Korea, Switzerland, Singapore, Japan, Indonesia, Vietnam, India, Thailand,
  Malaysia, Bangladesh, Taiwan, Cambodia, EU), all published 3 December
  2026, each confirming the 5 January 2027 hearing-request deadline;
  **edition 79's secondary-sourced (law-firm client alert) reference to a 25
  January 2027 hearing date remains unconfirmed in the primary Federal
  Register text** — edition 80's attempt again could not read the China
  notice's full body text (truncated short of its end for a second straight
  edition); try a paginated/ranged fetch of the specific document at edition
  81 rather than one long single fetch. China's own extension (9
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
  edition 79 or edition 80, status unchanged from edition 78.** As of edition 78: Semafor
  reporting had senior White House officials saying the idea "should be taken
  seriously," that Trump had not yet raised it directly with Nvidia, and that
  no size, structure or timeline had been set; separately, Trump told the New
  York Post he had "thought about it" but was wary of insider-trading
  exposure. **Genuinely live and unresolved: continue watching for formal
  confirmation, denial or a specific mechanism.**
- **The NVIDIA/Huang governance thread — no correction needed at edition 80;
  Nvidia's 10-Q remains unfiled and a related filing was independently
  confirmed.** Edition 79 corrected edition 78's mistaken claim that Huang's
  House testimony transcript remained unreleased (full background:
  committees said Huang answered "I do not recall" 138 times and "I don't
  know" 122 times; Chairs Brian Mast and John Moolenaar called it evidence of
  "willful blindness" on export-control compliance — settled, do not
  re-derive). **Edition 80 confirmed directly via SEC EDGAR (CIK 0001045810)
  that Nvidia's 10-Q remained unfiled as of its Tuesday 8 Dec cutoff**: the
  most recent 10-Q on file is still dated 26 Aug 2026; the Form 12b-25
  late-filing notice (filed 4 Dec, citing a board investigation and material
  weaknesses in internal controls) extends the deadline to approximately 9
  December — itself just past edition 80's own window, so still genuinely
  open for edition 81. A Form 144 proposed-insider-sale notice tied to
  Nvidia's CIK was also filed 7 Dec; the filer was not identified — a minor
  data point, not a confirmed material development. **CoreWeave's reported
  Monday securities-shelf filing, sourced only to CNBC's live blog at
  edition 79, was independently confirmed at edition 80** via a direct SEC
  EDGAR Form S-3ASR filing lookup (filed 7 Dec 2026) — this specific open
  item is now closed. **Background (settled history, do not re-derive):**
  Huang resigned effective 11 Nov 2026, was reinstated as President/CEO/Board
  director 23 November 2026; Q3 FY2027 results (17 Nov) crushed consensus;
  Teter's (Nvidia's GC) own closed-door testimony (2 Dec) reportedly
  contradicted Huang's account of who oversaw export-control compliance;
  Huang testified PUBLICLY before the Senate Banking Committee on 3 December,
  saying he believes Nvidia chips "are being smuggled" and is "not sure" he
  still holds a security clearance; the committee voted to authorize a
  subpoena of Commerce Secretary Howard Lutnick, who has since agreed to
  testify as a sworn, transcribed interview (not a public hearing) on 17
  December 2026, focused specifically on Nvidia/chip-export matters.
  **Still genuinely open for edition 81:** confirmation of Nvidia's actual
  10-Q filing; any formal Nvidia or White House response to the continued
  congressional scrutiny.
- **Closed thread (edition 72) — ADI's Tue 24 Nov -17.37% plunge now has a
  driver: a beat overshadowed by flat Q1 FY27 guidance, a margin shortfall
  and a much higher FY27 capex plan.** Not re-checked since edition 72 (an
  older closed thread).
- **Closed thread (edition 72), updated through edition 80 — the HP/Dell/
  Workday/Rubrik cluster's post-earnings drift continues with NO confirmed
  driver for Dell or Rubrik across now FIVE (Dell) and FOUR (Rubrik) editions
  of dedicated search.** Dell rose +2.35% to $341.99 Tuesday — a third
  straight session with no confirmed driver; the only Tuesday news item found
  was a routine $0.63/share quarterly dividend declaration, which would not
  typically move the stock this much. Rubrik surged +8.44% to $119.79
  Tuesday, with no company-specific news found beyond a routine
  investor-meeting notice for 15 Dec; the move may be sector-beta
  read-through from Tuesday's cybersecurity rally, but no source directly
  ties it to that theme. **Do not re-derive any of the four companies' core
  earnings figures (settled); the open question for edition 81 is whether
  Dell's or Rubrik's moves ever acquire a confirmed catalyst, or remain
  permanently unexplained.**
- **Rubrik (RBRK) Q3 FY2027 thread — see the HP/Dell/Workday/Rubrik cluster
  entry above for Tuesday's +8.44% move; core figures (settled, do not
  re-derive): revenue $461.5m (+32% y/y) beating consensus, non-GAAP EPS
  $0.27, raised full-year guidance.** No December-2026-dated analyst action
  on Rubrik has been found through edition 80.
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
- **The quantum-computing/cybersecurity-rotation thread — Tuesday (edition
  80) BROKE its own three-session uncorrelated-flip pattern rather than
  extending it.** Thursday (edition 77): a Bitcoin-cryptographic-security
  scare lifted both legs together (IonQ +20.32%, Zscaler +14.27%), bitcoin-
  proxy Strategy (MSTR) fell. Friday (edition 78): the legs diverged (quantum
  gave back its gains, cybersecurity held/extended). Monday (edition 79): the
  pattern flipped again (quantum rebounded modestly, cybersecurity reversed
  hard). **Tuesday (edition 80): rather than flipping a fourth time, quantum
  names were roughly flat (IonQ -0.51% to $31.05, Rigetti +0.55% to $10.94)
  while cybersecurity's gain traced to a real, dated catalyst** — SailPoint's
  Q3 FY27 beat (+11.12%) plus a Mizuho sector price-target round — lifting
  Fortinet +9.60% to $184.56, Cloudflare +3.78% to $376.00, Palo Alto
  Networks +3.51% to $471.11, rather than a pure thematic rotation. Bitcoin-
  proxy Strategy (MSTR) fell -1.03% to $64.40 Tuesday. **Monday's unreconciled
  bitcoin weekend-low discrepancy (sub-$49,000 vs. sub-$41,000) was not
  revisited at edition 80** — low priority unless it recurs. **Lesson
  reinforced and sharpened, now with a new wrinkle: a thematic rotation can
  whipsaw through multiple genuinely distinct phases across consecutive
  sessions, each phase's direction uncorrelated with the prior one — but it
  can also simply stop rotating when a real, dated catalyst arrives for one
  leg. Verify each leg fresh every session; don't assume either a fourth
  flip or a continuation.**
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
  release: 15 December 2026 — now six days away as of this edition's
  date (9 Dec), a live, approaching item.**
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
  approx. 195,000 consensus; a 57.5-year low per Reuters), released Thursday
  3 December, 4-week moving average approx. 194,000 — unchanged since
  edition 78, no new data fell inside edition 79's or edition 80's window.
  **Next release (week ended 5 Dec) is due Thursday 10 December 2026**
  (confirmed arithmetic: `date -d "2026-12-10" +%A` = Thursday). DOL's own
  site continues to return HTTP 403 on direct fetch; Trading Economics and
  investinglive.com remain the reliable aggregator workaround, not retried
  fresh at edition 80 since no new data was due in-window.
- **University of Michigan FINAL November 2026 consumer sentiment — closed
  thread as of edition 69.** Headline Index **51.5**.
- **November 2026 Conference Board Consumer Confidence — closed thread as of
  edition 71.** Headline **103.3**.
- **RESOLVED at edition 77, not re-touched since — November 2026 ADP
  National Employment Report:** +76,000 private-sector jobs. Superseded by
  December's report cycle; dropped granular tracking.
- **MBA weekly mortgage applications — the week-ended-27-November data
  (total -3.6%, purchases +2%, refinance -13%) remains the last confirmed
  reading.** The next release (week ended 4 Dec) is due Wednesday 9 December
  2026; **edition 80 confirmed it had not yet posted as of its Tuesday-evening
  cutoff** (mba.org returned HTTP 403 directly; no secondary coverage found
  either) — expected timing is Wednesday morning, after edition 80's own
  window, so this is not a gap, just not-yet-due. Check fresh at edition 81.
  Separately, the most recent 30-year fixed mortgage rate reading found
  (Mortgage News Daily, approx. 3 Dec) was 7.28%, a 3-week low.
- **General principle for everything still live: do not assume a routine
  macro-calendar fact from memory or from the prompt's own framing — verify
  it fresh from a primary source every edition, exactly like any other data
  point, until an entry below is marked SETTLED.** Per-bank status as of
  edition 79 (all re-verified fresh; no contradictions found against the
  December monthly audit completed at edition 75; no contradictions found at
  edition 80's own fresh per-bank check either):
  - **Federal Reserve:** target range 3.75%-4.00%. Next meeting **8-9
    December 2026** (SEP meeting), decision Wednesday 9 December 2:00pm ET —
    falling just past both edition 79's and edition 80's own windows.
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
    ET press conference — reconfirmed still pending (unchanged, imminent) at
    edition 80; falls just past edition 80's own cutoff too. Desjardins' own
    4 Dec preview expects a hold through 2027.
  - **Reserve Bank of Australia: RESOLVED at edition 80.** The 7-8 December
    decision, pending at edition 79's cutoff, landed inside edition 80's
    window and confirmed the HOLD all five surveyed bank economists (CBA,
    Westpac, NAB, ANZ, AMP) expected: cash rate held at **4.85%**, unanimous,
    per RBA Media Release 2026-33 (rba.gov.au), citing inflation still
    elevated on Middle East-linked fuel/commodity pass-through and
    AI-related tech demand, against a labor market easing faster than
    expected. **The RBA's next meeting date was not found at edition 80 —
    genuinely open for edition 81.**
  - **Swiss National Bank:** current rate 0.00%, SETTLED. Next assessment
    **10 December 2026**.
  - **Norges Bank:** current rate **4.50%**. Next full decision **17
    December 2026**, reconfirmed directly via norges-bank.no at edition 79.
  - **Riksbank: RESOLVED at edition 80.** Current rate **2.00%**, hiked 25bp
    4 November 2026. The internal 15-vs-16 December date conflict on
    Riksbank's own site, open since edition 79, is now resolved directly via
    riksbank.se: the policy **meeting falls Tuesday 15 Dec 2026**, with the
    rate announcement and Monetary Policy Report published **Wednesday 16
    Dec 2026, 09:30**, press conference 11:00; new rate takes effect 23 Dec;
    minutes publish 22 Dec.
  - **Banxico — the rate and vote remain primary-source confirmed; the
    next-decision date remains unresolved for a TWENTY-SECOND straight
    edition.** Banxico cut its overnight interbank rate 25bp, from 6.50% to
    6.25%, decision dated 5 November, 3-2 vote — primary-confirmed. A
    secondary aggregator (MNI Markets calendar), echoed by a BBVA Research
    2026 calendar, continues to point to approx. **17 December 2026** as the
    next decision, unconfirmed. **Edition 80's fresh attempt directly fetched
    banxico.org.mx's own calendar search tool, which returned no results for
    either historical or scheduled monetary-policy-announcement filters.**
    Try a different retrieval path (e.g. a direct PDF search for "Banxico
    calendario 2027.pdf," or a Spanish-language news search) at edition 81.
  - **Government funding/shutdown status — STILL THE SINGLE MOST URGENT LIVE
    ITEM; the standoff hardened further at edition 80.** H.R. 6500 expires
    **Friday 11 December 2026 — now just TWO days away** as of edition 80's
    date (9 Dec). Tuesday saw House Appropriations (Chair Tom Cole) unveil a
    narrower package: a continuing resolution at current levels through
    **19 March 2027**, bundled with two full-year FY27 bills (legislative
    branch; MilCon-VA); Speaker Johnson said the House "will not be
    responsible for a shutdown," with a floor vote planned for Wednesday 9
    Dec. The Senate's broader package (stopgap plus the farm bill, FY27 NDAA
    and Iran-war-powers guardrails, vehicle H.R. 2913) remained stalled after
    Monday's postponed procedural vote; Sen. Duckworth planned an
    Iran-funding amendment and the House Freedom Caucus opposed the Senate
    bill, though Sen. Kaine said Democrats were within "shouting distance"
    of a deal. **House and Senate approaches remain genuinely diverged with
    very little time left.** Check first, every edition, until resolved.
- **China September 2026 CPI/PPI and October 2026 PMI — both RESOLVED, closed
  threads.**
- **China Q3 2026 GDP — RESOLVED at edition 45, closed thread.**
- **New Mexico v. Meta — the $25bn civil-penalty ruling remains substantially
  clarified but Meta's formal notice of appeal remains unconfirmed; low
  priority, not touched at 74-80.**
- **Calendar-awareness item: "equities-open, bonds-closed" US holidays need an
  explicit check every time they land in the window.** Columbus Day, Veterans
  Day, Thanksgiving and its Friday half-day are all now resolved/closed
  history. **No new US holiday fell inside edition 79's or edition 80's
  window.** The DST transition remains resolved/settled. Christmas (25 Dec
  2026) is now sixteen days out — worth a dedicated half-day-schedule check
  (likely Wednesday 24 Dec) in the next edition or two.
- **The vendor-retroactive-revision trap: edition 80 found that Monday's
  Brent and Henry Hub "gaps" were likely intraday-snapshot-vs-settlement
  artifacts, not genuine vendor disagreements — a new, generalizable
  explanation for this whole trap family. Silver opened a fresh gap instead.**
  Tuesday: WTI $82.16 (+0.70%), Brent $90.75 (+0.96%), Henry Hub $3.597
  (+3.45%) — Investing.com and Yahoo Finance agreed closely on all three.
  Crucially, **both vendors' own historical tables now retroactively show
  Monday's Brent ($89.89) and Henry Hub ($3.477) matching the previously
  "agreeing" cluster**, undercutting Monday's own reported outlier prints
  (Investing.com's Brent $89.47, Investing.com's Henry Hub $3.502) —
  strongly suggesting those were intraday snapshots taken mid-research
  rather than final settlements, not real vendor disagreements. **Silver
  opened a new approx. 0.9% gap Tuesday** (Investing.com $44.978 vs. Yahoo
  $44.585), likely because Yahoo's continuous contract rolled to the March
  2027 contract and back-adjusted its table — not a clean, lasting
  resolution of the prior gap. Gold stayed clean (futures 2-vendor agreement
  approx. $3,775-3,776; metalcharts.org spot $3,758.90, normal spot/futures
  basis). LME copper (westmetall.com) posted a mild bounce (cash +0.17%,
  3-month +0.12%) with no confirmed driver. **New lesson: before logging an
  apparent vendor gap as a genuine disagreement, consider whether one side
  might be an intraday snapshot that the same vendor's own next-day
  historical table will retroactively correct — re-check the prior day's
  print on the next edition's fetch, not just the new day's.** Continue
  expecting any of these instruments to disagree, revise, or surface a new
  flavor of vendor-side inconsistency at any edition; disclose as a vendor
  data-quality issue, not a reader-facing correction. Separately, Yahoo's
  Henry Hub history table showed an anomalous duplicate-volume reading
  (Dec 7 and Dec 4 both listing identical volume 167,317) — a data-quality
  flag on volume only, not on the price itself.
- **FX cross-vendor status: edition 80 found DXY's Monday vendor split
  resolved (also likely a snapshot artifact, per the lesson above), while
  the "Yahoo is the FX outlier" pattern partially RETURNED on two of the
  three major pairs.** DXY: Investing.com (104.73), Yahoo (approx. 104.74-
  104.75) and Trading Economics (approx. 104.75) all clustered tightly
  Tuesday, with Investing.com's own historical table now showing 104.64 for
  Monday — matching the prior "agreeing" cluster and undercutting its own
  previously-reported 104.31 outlier print. EUR/USD stayed tight (3-way
  agreement, as at edition 79). **USD/JPY: Yahoo reverted to being a clear
  outlier** (approx. 160.33 vs. Investing.com/xe.com's approx. 160.7-160.8,
  roughly 0.22-0.27% low). **GBP/USD: Yahoo showed a smaller low divergence**
  (approx. 0.14%) against Investing.com/xe.com. **Working guidance for
  edition 81 onward: continue checking all vendors fresh every edition; the
  outlier role keeps rotating — Yahoo (FX crosses, editions 76-78 and now
  partially 80), Investing.com (DXY futures, edition 79, now resolved) —
  and an apparent vendor gap should first be checked against the possibility
  of an intraday-snapshot artifact (see the vendor-retroactive-revision
  entry above) before being logged as a genuine disagreement.**
- **The CBOE delayed-quotes feed's failure pattern logged a FIFTH straight
  clean read at edition 80, using the identical access pattern that worked at
  editions 76-79** — browser User-Agent + Referer header, plus capturing and
  resending the feed's Cloudflare bot-management cookie across its redirect,
  via a raw `curl` call (WebFetch cannot set custom headers or a cookie jar).
  Updated failure history: clean 55-58, recurred 59, clean 60-63, recurred
  64, clean 65-68, recurred 69, clean 70, total Cloudflare block 71, clean
  72, CloudFront block 73, clean-via-new-redirect 74, clean-via-User-Agent/
  Referer-headers 75, clean-via-UA/Referer-headers-plus-cookie-capture 76,
  **clean via the identical 76 approach for 77, 78, 79 AND 80** — now five
  straight editions with the exact same method working, the longest
  unbroken streak for a single access pattern on record for this feed.
  Edition 80's session (Tuesday 8 Dec close): VIX 21.83 (-6.15%), VIX9D 23.37
  (-7.92%), VIX3M 22.82 (-4.12%), VIX6M 23.69 (-2.99%), VVIX 100.78 (-4.54%),
  SKEW 145.27 (-1.13%). The term structure partially normalized from Monday's
  front-loaded hump into VIX6M (23.69) > VIX9D (23.37) > VIX3M (22.82) > spot
  VIX (21.83) — still inverted/backwardated rather than clean contango, with
  VIX9D (spanning Wednesday's Fed decision) staying elevated relative to
  VIX3M, consistent with real but somewhat eased event-risk pricing into
  Wednesday. `last_trade_time` confirmed same-day on each series.
- **The Yahoo Finance duplicate-volume data-quality issue (first logged
  edition 65, recurred edition 67) was not specifically retested at editions
  74-79** — out of scope again, bypassed in practice by always computing %
  change from price levels by hand regardless.
- **Treasury par yields: the one-session lag identified at edition 79 may now
  be compounding into a stale repeat rather than a fresh read — a new,
  more concerning pattern found at edition 80.** Edition 80's fresh FRED
  fetch (series DGS2/DGS10/DGS30) returned an observation dated 2026-12-07,
  but its values (2yr 4.79%, 10yr 5.01%, 30yr 5.37%) are **bit-for-bit
  identical to the already-published 4 December print** — the sourcing
  playbook's own "figure matching the prior close exactly" tell for
  stale-date republishing. No Newsquawk Treasury Wrap was found covering
  either 7 or 8 December. **Both Monday's and Tuesday's genuinely fresh par
  yields remain unobtainable.** **Recommend for edition 81: check FRED's
  `realtime_start`/`realtime_end` metadata fields (not just the headline
  observation date) to distinguish a genuinely new vintage from a cached
  repeat, and try a source that explicitly timestamps its own publish time
  (not just an observation date) as a cross-check.**
- **A markup-correctness self-check (`grep -n '</td><sup'`) caught three
  instances of an invalid-table-structure trap at edition 54, before
  rendering.** Editions 55 through 80 all ran the same proactive check and
  found **ZERO instances for a TWENTY-SIXTH consecutive edition.**
- **The CFTC Asset-Manager-vs-Leveraged-Funds grouped-bar chart — still no
  new data at edition 80; confirmed via a direct Socrata API query that no
  report newer than the 1 December report date exists yet.** The next report
  (covering 8 December futures data) remains expected around 11 December
  2026 — likely to land inside edition 81's or 82's window depending on the
  exact cutoff. No third chart was used at edition 80 either (nothing new to
  chart). **For reuse once fresh data lands, the 1 Dec report's full
  asset-manager-vs-leveraged-funds breakdown by category was captured at
  edition 80**: ES (open interest 2,093,279) asset-mgr long/short/spread
  1,151,873/220,517/137,871, leveraged funds 181,845/430,205/54,705; NQ (OI
  311,327) asset-mgr 119,316/36,902/4,449, lev funds 52,709/70,770/8,441; RTY
  (OI 452,051) asset-mgr 138,285/122,749/30,769, lev funds
  100,472/131,640/20,501 — the classic real-money-long/fast-money-short
  split, useful as a before/after baseline once the approx. 11 Dec report
  posts.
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
  respectively. **Edition 80 added a counter-example**: Synopsys and
  SailPoint, reporting the same day, both beat and both reacted strongly
  positively (+4.98% and +11.12%) — a correlated, not uncorrelated, cluster
  this time, while Dell (+2.35%) and Rubrik (+8.44%) separately extended
  their own unrelated unexplained-move streaks to five and four editions.
- **New production lesson from edition 53, with further data points at
  editions 76-79 and a NEW failure shape caught at edition 80: CSS
  multi-column (`.cols3`/`.cols2`) pagination under Chromium print-to-PDF can
  strand ANY of Annex A, B or C — sometimes genuinely overflowing content,
  but sometimes a tiny "phantom stranding" where only a trailing element
  (here, the one-paragraph Method note) falls to the next page despite
  substantial visible white space remaining.** Edition 79 needed FOUR renders
  to converge (duplicate-disclosure Annex bullets were the fix — see the
  prior edition's own account, preserved in the edition log). **Edition 80
  needed only TWO renders**: render 1 (5 pages) showed sections 1-6 spilling
  onto page 4 with the full annex pushed to page 5 — deleting the forced
  pagebreak per the spillover rule (render 2) pulled everything back except
  the lone Method note, which stranded alone on page 5 despite roughly
  two-thirds of page 4 sitting empty. **The fix was a small, generic trim**
  (merging the paired Investing.com/Yahoo Finance commodity-FX citations
  into one Annex C entry, 27 down to 26, plus shortening wording across
  eight Annex A/B bullets without cutting any disclosed fact) — no
  duplicate-disclosure bullets needed cutting this time, unlike edition 79.
  **New, generalizable lesson: a "phantom stranding" (just one small
  trailing block falls over, with ample visible room left on the page) is a
  DIFFERENT failure shape from a genuinely overflowing column block, but the
  fix is the same family of move — a modest citation merge plus wording
  trims — and converges fast (one extra render) precisely because the
  actual excess height needed is small.** Continue checking first for
  duplicate-disclosure bullets (edition 79's lesson) when the overflow is
  large, but don't over-apply that specific diagnosis when the overflow is
  this small — a quick, modest trim is proportionate. `column-fill`'s
  default (`balance`) remains the right choice.
- **The VIX feed's thin-series-stale bug status, updated through edition 80:
  clean 55-58, recurred 59, clean 60-63, recurred 64, clean 65-68, recurred
  69, clean 70, total Cloudflare block 71, clean 72, CloudFront block 73,
  clean-via-new-redirect 74, clean-via-User-Agent/Referer-headers 75,
  clean-via-UA/Referer-headers-plus-cookie-capture 76, clean via the
  identical approach 77, 78, 79 AND 80.** Continue the manual-calculation
  discipline unconditionally; edition 80's own hand-computed percentages
  matched the feed's displayed field exactly, with same-day `last_trade_time`
  confirmed throughout.
- **A markup-correctness trap, logged at edition 47: a `<sup class="ref">`
  citation tag placed immediately after a table row's last `</td>` but still
  inside the `<tr>` is invalid table structure.** `check_refs.py` will NOT
  catch this. **Always nest every `<sup class="ref">` tag inside a
  `<td>...</td>` pair.** Editions 55 through 80 all ran the same proactive
  grep and found zero instances, a TWENTY-SIXTH consecutive clean sweep.
- **Dollar price targets on non-headline analyst actions are frequently
  unobtainable even when the rating direction is clear.** Editions 58
  through 80 all found zero verifiable analyst actions specifically on
  NVDA/AMD/AVGO (now a TWENTY-THIRD straight edition for that trio, despite
  edition 72 breaking the dry spell for ADI specifically and Goldman's own
  Micron upgrade at edition 77 landing without a disclosed dollar target).
- **Single-aggregator-only movers lists need individual verification, not
  bulk acceptance — and a research pass's clean negative result needs the
  same scrutiny.** This discipline has caught numerous fabrications and
  errors across editions 49-79. **Edition 80 continued it**, independently
  re-verifying each chip-sector, cybersecurity and earnings-cluster ticker
  via stockanalysis.com history tables rather than bulk-accepting one
  aggregator's list, and flagged Dell's and Rubrik's moves as explicitly
  unexplained rather than guessing at a driver, while independently
  confirming (rather than bulk-accepting) both the CoreWeave shelf filing
  and the Nvidia 10-Q non-filing via direct SEC EDGAR lookups.
- **The edition-49 "forward-looking calendar aggregator" trap remains closed
  as a general pattern.** Not specifically retested at editions 74-80 (no
  new instance surfaced unprompted either).
- **The 2-year Treasury yield conflict from edition 36 remains resolved
  historically — the dedicated Treasury-par-yields entry above has the full,
  current account of this edition's live reconciliation status.**
- **Cross-check every inline `[n]` reference against Annex C (and vice versa)
  programmatically. Run `check_refs.py` before, not just after, calling it
  done.** Editions 33 through 80 have all run clean (or clean after quick
  fixes). **Edition 80 landed 26/26 clean** after merging the paired
  Investing.com/Yahoo Finance commodity-FX citations into one entry (27 down
  to 26) and trimming wording across eight Annex A/B bullets — the fix here
  was a "phantom stranding" pattern (see the dedicated CSS-pagination
  Standing Facts entry above), not a genuinely overflowing block, so a
  modest trim sufficed. Re-run `check_refs.py` after every citation merge,
  not just once at the end, exactly as done this edition.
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
  **Edition 80's movers chart (10 categories, SAIL +11.12% the largest mover,
  FTNT +9.60% the second-largest) had a ratio of approx. 1.16x**, comfortably
  under the 5x threshold. Used `pad_frac=0.22` with figsize (9.8, 1.95) for
  the movers chart and `pad_frac=0.30` with figsize (9.8, 1.55) for the
  11-category sector panel, both rendering cleanly on the first attempt —
  the page-budget pressure this edition came entirely from a small "phantom
  stranding" in the annex (see Standing Facts), not the charts.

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
  page rather than being pushed to a fifth. **Edition 80 needed only two
  renders** to converge, the fewest since edition 77 — the overflow was a
  small "phantom stranding" (just the Method note, despite ample visible
  white space on page 4) rather than genuinely dense content. See the
  dedicated Standing Facts entry above for the distinction between this
  failure shape and a genuinely overflowing column block.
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
  trimming, not just the entry count. Edition 79 used it again modestly
  (25 down to 24) but found cutting duplicate-disclosure Annex A bullets
  the bigger lever. **Edition 80 used it again (merging the paired
  Investing.com/Yahoo Finance commodity-FX citations into one, 27 down to
  26) to fix a small "phantom stranding," combined with wording trims
  across eight Annex A/B bullets — see Standing Facts.**
- **Structure:** correction box (only when there is one) → 60-second read
  (5 ranked items) → 1 Market recap, **including sector performance** → 2
  Equities and earnings (LEAD, **single stocks only**) → 3 Macro, policy and
  rates (condensed; policy-rate table + prose) → 4 Commodities and FX (hard
  assets + FX only) → 5 Derivatives, volatility and positioning (condensed,
  no credit) → 6 The day ahead → Annex A (assumptions, status, and the full
  record of any correction) → Annex B (what could not be verified) → Annex C
  (sources) → Method note. **Do not duplicate the day-ahead calendar as both
  a prose paragraph and the Section 6 table.** **Lesson from edition 76,
  reused successfully at editions 77-80: the Section 6 day-ahead table
  should not re-state information that's already in Section 3's policy-rate
  table either** — when many central-bank decisions fall in the same forward
  window, list them as one consolidated row pointing back to Section 3's
  table (current rates, exact dates) rather than repeating each bank's
  current rate across both sections. **Edition 78 extended this further by
  also merging adjacent day-ahead rows that shared a date or a near date**;
  **editions 79 and 80 reused the same merged-row pattern without needing to
  extend it further** (the day-ahead table was already compact enough).
- **The disclosure box is a correction box.** What stays on page 1 is
  **corrections only**: a figure published in an earlier EDITION'S PDF that
  turned out to be wrong, or a premise-level correction. **Omit the box
  entirely on an edition that corrects nothing**, which will be most of them.
  Editions 54 through 63, 65 through 67, 69 through 78, and 80 all omitted
  the box. **Edition 79 used the box** — the first since edition 68 — to
  correct edition 78's published claim that Huang's House testimony
  transcript "remains unreleased," which was wrong (it had been released
  Friday 4 Dec, inside edition 78's own window). This is a genuine
  publish-time miss, not
  a research-record-only correction like edition 76's weekday-name fix.
- **All sector and ETF material belongs to Section 1 — by request since
  edition 49.** Section 1 keeps its snap-grid tiles and recap paragraph and
  gains the sector-ETF chart plus the narration of how each sector did in
  the session. **Section 2 is purely single-stock**.
- **Section 3 carries a central-bank policy-rate table.** Columns: **Central
  bank | Policy rate | Last change | Next decision**. The Fed goes first,
  then whichever of the BoE, BoJ, ECB, SNB, Norges Bank, Riksbank, RBA, BoC
  and Banxico the window actually touches — eight to ten rows is the working
  range. Editions 54 through 80 have all run the same full 10-row table.
  Banxico's next-decision date remains the table's one unavailable-by-
  primary-source cell, now for a twenty-second straight edition.
- **Charts: two fixed, a third only when earned — changed at edition 49.**
  The **sector-ETF performance chart always goes in Section 1**, and the
  **single-stock movers bar always goes in Section 2**. Neither may
  duplicate a table. A **third chart is allowed only when positioning or
  volatility is genuinely the day's dominant story** and goes in the section
  it belongs to. Editions 66-77 did not use a third chart; edition 78 did
  (the CFTC positioning chart, first fresh CoT data since 24 Nov). **Editions
  79 and 80 did not use one** — no fresh CoT data fell inside either window,
  and the VIX moves both edition's were newsworthy but better served in
  prose. **The next CFTC-data opportunity is likely edition 81 or 82**,
  whichever window reaches the approx. 11 December release.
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
  through 80.
- Where sources disagree, use the more authoritative one **and** disclose
  the disagreement. AP's "How major US stock indexes fared" and the Reuters
  market wrap are normally the most reliable for index closes — but check
  they're actually indexed for the target date before relying on them. The
  wtop.com AP-mirror page pattern worked directly again at edition 80,
  cross-checked against SPY/QQQ ETF tracking, with no disagreement found.
- Watch for date confusion: aggregators routinely republish the prior
  session's data under the current date. Always check a dated article's own
  claimed magnitude AND direction against the underlying price-history table
  or primary filing, not just its date. Treat ANY surprising secondary claim
  as needing a genuine, thorough verification attempt before either accepting
  or rejecting it.
- Run a dedicated verification pass on any figure two research passes
  disagree on, or any single surprising/highly-consequential finding, before
  publishing. **Edition 80 applied this to the apparent Brent/Henry Hub/DXY
  vendor-gap resolutions (checking whether each previously-reported outlier
  was a genuine disagreement or a retroactively-corrected snapshot) and to
  the Treasury-yield stale-duplicate finding** — both disclosed with full
  reasoning rather than silently resolved.
- **Premarket is not the close, and the close is not the after-hours
  earnings reaction — and an after-hours reaction does not necessarily hold
  into the next regular session.** Edition 80 explicitly flagged a
  marketrebellion.com options-IV report as a mid-session/pre-market
  snapshot, not an end-of-day read, when using it for NVDA/AVGO implied-vol
  context.
- **FX cross-vendor status and the CBOE feed's failure-pattern history are
  both tracked in ONE place each under Standing Facts above.**
- **The 2-year Treasury yield conflict from edition 36 remains resolved
  historically — see the dedicated Treasury-par-yields entry under Standing
  Facts for this edition's live status.**
- Cross-check every inline `[n]` reference against Annex C (and vice versa)
  programmatically once source counts climb past approx. 30. **Edition 80
  landed 26/26 clean** after one citation merge (reducing a paired
  Investing.com/Yahoo Finance commodity-FX citation to a single number) and
  wording trims across eight Annex A/B bullets. Re-run `check_refs.py` after
  every merge, not just once at the end.
- Run `grep -c '~' briefing.html` before rendering (expect 0). **Edition 80's
  first draft had zero stray tildes**, extending the clean streak (editions
  29-80 have all rendered clean on the first draft, bar editions 56, 57 and
  79).
- **Movers-chart outlier capping:** cap only when the ratio between the
  largest and second-largest mover crosses approx. 5x. Edition 80's ratio
  (approx. 1.16x) was comfortably under threshold.
- **When a company's actual reported earnings figures are unobtainable via a
  name search or the company's own IR site, go STRAIGHT to a direct SEC
  EDGAR CIK-based 8-K lookup rather than treating it as a fallback of last
  resort.** Not needed as a rescue at edition 80 (Synopsys and SailPoint's
  figures were both found directly via EDGAR without first failing
  elsewhere) — reinforcing EDGAR as a reliable default-first approach for
  primary filings generally, not only a rescue technique for a failed
  search.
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
- **NEW at edition 80 — a "phantom stranding" (only a small trailing element,
  like the one-paragraph Method note, falls to the next page despite ample
  visible white space remaining) is a DIFFERENT failure shape from a
  genuinely overflowing column block, and needs a correspondingly smaller
  fix.** Don't reach for the edition-79 diagnosis (duplicate-disclosure
  bullets) by default; check first whether the overflow is small enough that
  a modest citation merge plus light wording trims (not cutting whole
  bullets) will suffice — it converged edition 80 in one extra render.

## Known-hard-to-source (expect to mark unavailable, or use the workaround below)
- **VVIX, VIX9D, VIX6M, SKEW, MOVE index, CBOE daily put/call ratio:** try
  CBOE's own `cdn.cboe.com` (redirects to `cdn-api.cboe.com`) delayed-quotes
  JSON endpoint first, under the `quotes/` path with a leading underscore
  (e.g. `_VIX.json`). The feed's exact failure/access pattern keeps changing
  edition to edition — see the dedicated Standing Facts entry for the
  current (cookie-capture via raw `curl`, not WebFetch) behavior, clean for
  a fifth straight edition at 80. **Edition 80's own session (CBOE feed,
  Tuesday 8 Dec close):** VIX 21.83 -6.15%, VIX9D 23.37 -7.92%, VIX3M 22.82
  -4.12%, VIX6M 23.69 -2.99%, VVIX 100.78 -4.54%, SKEW 145.27 -1.13%. The
  term structure partially normalized from Monday's front-loaded hump,
  staying inverted (VIX6M > VIX9D > VIX3M > spot VIX) rather than clean
  contango, ahead of Wednesday's Fed decision.
- **Dated GICS 11-sector tables / same-day sector performance:**
  Stockanalysis.com's ETF price-history pages return same-day closing price
  and % change for the SPDR Select Sector ETFs — the standing default.
  **Edition 80 fetched all 11 directly again** (4 of 11 closed higher, up
  from Monday's narrow 1 of 11). Communication Services (XLC) +1.69% and
  Technology (XLK) +1.48% led (cybersecurity rally, Meta's gain); Materials
  (XLB) -1.14% and Utilities (XLU) -1.00% lagged worst.
- **NYSE/Nasdaq closing breadth:** not obtainable as an official statistics
  table. The "X of 11 sectors closed higher" sector-ETF read remains the
  best available breadth proxy (**4 of 11 at edition 80**, up from 1 of 11
  at edition 79). No constituent-level breadth figure was found at edition
  80 either.
- **Dealer gamma:** zerogex.io remains fully unusable at edition 80 (GEX
  widgets still show placeholder "--" values), extending its failure streak
  further. **Marketrebellion.com continued to give usable single-stock
  implied-volatility context** at edition 80, flagged explicitly as
  mid-session/pre-market, not end-of-day: NVDA 30-day IV 66, call/put 1.9:1
  (flow concentrated in downside puts despite the call-skewed ratio); AVGO's
  IV rose into its own earnings window (exact date disputed, Dec 9 vs. Dec
  11 across sources — unresolved); AMD had no fresh Tuesday reading at all,
  leaving Monday's figure stale. A separate unusualwhales.com reading showed
  NVDA's Dec-18-expiry implied volatility at 85.6%, a different tenor
  convention, not reconciled with the above.
- **Official CME FedWatch probabilities:** NOT re-attempted at edition 80
  per the standing workaround; its practical failure streak stands at **38
  straight editions** through edition 79. **Use DeFi Rate's own blended page
  as the primary read instead** — edition 80 read approx. 98%.
- **Official CME/ICE/Comex settlement prices:** frequently unobtainable via
  direct fetch. **westmetall.com (LME copper) at edition 80**: cash
  $12,095.50/t (+0.17%); 3-month $12,160.00/t (+0.12%) — a mild bounce, no
  confirmed driver. lme.com itself not attempted again at edition 80
  (consistent multi-edition HTTP 403 failure); copper remains
  single-vendor-sourced for the official settlement.
- **Official Treasury par yields:** Tuesday 8 December's (and the
  still-unresolved Monday 7 December's) par yields remain unobtainable at
  edition 80 — FRED's only available observation (dated 2026-12-07) is
  bit-for-bit identical to the already-published 4 December print, flagged
  as likely stale rather than genuinely fresh. See the dedicated Standing
  Facts entry for the recommended edition-81 approach (check FRED's
  `realtime_start`/`realtime_end` metadata).
- **CFTC CoT:** publishes with the prior Tuesday's data. CFTC's standard web
  page remains Cloudflare-challenge-blocked; CFTC's own public Socrata API
  (publicreporting.cftc.gov, dataset `gpe5-46if`) remains the reliable
  default workaround — **confirmed again at edition 80 that no report newer
  than the 1 December report date exists yet.** Next report expected around
  11 December 2026 (covers 8 December futures data).
- **GBP/USD, EUR/USD, USD/JPY, DXY cross-vendor status — see the dedicated
  Standing Facts entry.** Edition 80: DXY's Monday split resolved; USD/JPY's
  Yahoo-outlier pattern partially returned; GBP/USD showed a smaller
  Yahoo-low gap; EUR/USD stayed tight.
- **Gold/silver clean close on a non-event day:** USAGOLD remains a confirmed
  permanent standing gap, not attempted since edition 39. Silver opened a
  NEW approx. 0.9% vendor gap at edition 80 (Investing.com vs. Yahoo
  Finance), likely a Yahoo contract-roll artifact — see Standing Facts.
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
  (January)**, confirmed still front-month at edition 80 — no roll yet
  (next roll not due until approx. 29 December 2026). Tuesday 8 Dec's move
  ($3.597, +3.45%) saw Investing.com and Yahoo Finance agree exactly —
  Monday's reported gap resolved as a likely snapshot artifact, see Standing
  Facts.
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
  452,051. **Confirmed unchanged at edition 80** (no newer report exists
  yet); the full asset-manager-vs-leveraged-funds category breakdown for
  this same report was captured at edition 80 — see the dedicated Standing
  Facts entry. Next report due covering 8 December data, expected around 11
  December 2026.
- **Named-desk confirmation of individual index-fund passive-flow figures**
  tends to come from independent research Substacks/blogs rather than a
  sell-side desk by name — treat as citable but note it's not a
  bulge-bracket named source.
- **Analyst price targets on NVDA/AMD/AVGO:** now a TWENTY-THIRD straight
  edition with zero verifiable actions found (editions 58-80), despite ADI
  breaking its own dry spell at edition 72 specifically and Micron (not part
  of this trio in the strictest sense, but tracked alongside it) drawing a
  Goldman upgrade at edition 77 with no disclosed dollar target.
- **Single-aggregator-only movers lists need individual verification.** See
  the dedicated Standing Facts entry for edition 80's continuation of this
  discipline on the chip-sector, cybersecurity and earnings-cluster names,
  and its EDGAR-based confirmation of the CoreWeave filing and Nvidia's
  10-Q non-filing rather than bulk-accepting either claim.
- **The DOL's weekly initial-jobless-claims release document could not be
  parsed at edition 47** — DOL's own site continues to return HTTP 403 on
  direct fetch as of edition 80 (not retried fresh this edition since no new
  data fell in-window); Trading Economics and investinglive.com remain the
  reliable aggregator workaround. The week-ended-5-December figure is due
  Thursday 10 December, confirmed via date arithmetic.
- **federalregister.gov's direct search interface remains blocked**
  (first logged at edition 48). **The Federal Register's own developer API
  (`federalregister.gov/api/v1`) remains the clearly-established first
  approach whenever the search UI is blocked** — used again at edition 80,
  confirming the USTR "excess capacity" determination in fact comprises 14
  separate country-specific notices (all published 3 Dec 2026). **The
  China notice's full body text has now been truncated short of its end on
  TWO consecutive edition attempts (79, 80)** — try a paginated/ranged
  fetch of the specific document rather than one long single fetch at
  edition 81.
- **SEC EDGAR's `cgi-bin/browse-edgar` company-search page (filtered by CIK
  and form type 8-K) is a highly reliable, fast way to confirm both WHETHER
  a company has reported on a given date and to find the accession number
  for the underlying exhibit — though a NAME search can still miss a filing
  a CIK search would find.** Resolved MongoDB's and NetApp's gaps at edition
  77; not needed again at edition 78 or 79. A direct name-indexed EDGAR
  search DID work cleanly at edition 79 for Tesla's own 8-K on the
  SpaceX-merger termination. **Edition 80 used it as the default-first
  method (not a rescue) for Synopsys's and SailPoint's 8-Ks, CoreWeave's
  Form S-3ASR, and Nvidia's Form 12b-25/NT 10-Q status — all found cleanly
  on the first attempt**, further confirming the broader EDGAR-first
  approach is reliable for both well-known large-caps and smaller filers.
- **ECB's current policy rate: SETTLED since edition 55**, re-confirmed again
  at edition 75's December monthly audit. The Council's own next-meeting date
  is SETTLED at 16-17 December 2026; a specific "17 Dec/13:15 UTC" timing
  reference found at edition 79 is secondary-sourced only (a market blog),
  not primary-confirmed.
- **NFIB Small Business Optimism Index:** nfib.com returned HTTP 403 at
  edition 62; Trading Economics worked as a fallback, carrying the October
  reading (97.8). Not re-attempted since (no new monthly release inside any
  recent window).
- **Banxico's next policy-decision date remains unresolved for a
  TWENTY-SECOND straight edition as of edition 80; a direct fetch of
  banxico.org.mx's own calendar search tool returned no results for either
  historical or scheduled filters this time.** An aggregator (MNI Markets
  calendar), also echoed by a BBVA Research 2026 calendar, continues to
  point to approx. 17 December 2026, unconfirmed. Try a different retrieval
  path (a direct PDF search for "Banxico calendario 2027.pdf," or a
  Spanish-language news search) at edition 81.
- **Riksbank's exact December decision date: RESOLVED at edition 80.**
  Riksbank's own site (riksbank.se) confirms the policy meeting falls
  Tuesday 15 Dec 2026, with the rate announcement and Monetary Policy Report
  published Wednesday 16 Dec 2026, 09:30. Closed thread; no further
  tracking needed.

## Production notes (technical)
- Charts: matplotlib → PNG, referenced from HTML. **Figsize should scale to
  the chart's category count, not use one fixed size for everything.** Use
  `(9.8, 1.95)` as the ceiling for an 11-category sector-ETF-proxy panel —
  confirmed clean again at edition 80 (forty-one editions total: 37-43,
  45-50, 52-80). **Default to pad_frac=0.30 from the start for an
  11-category sector-ETF panel** — now confirmed across thirty-three
  straight small-magnitude 11-category panels (45-50, 52-80). For a movers
  chart with a double-digit-percent outlier, continue trying pad_frac in the
  0.22-0.30 range from the start — edition 80 used 0.22 for its 10-category
  movers chart (SAIL +11.12% the largest mover, approx. 1.16x ratio to the
  second-largest), rendering cleanly on the first attempt. **Always render
  and visually inspect (via the Read tool) the actual PNG at or near full
  resolution before embedding it.**
- **Capped-outlier label-overlap fix (from edition 45):** shorten the
  per-bar suffix to a single trailing asterisk and add one footnote to the
  chart's x-axis label instead. No edition since 45 has actually needed
  outlier capping, including edition 80's approx. 1.16x ratio.
- **A grouped (two-series) horizontal bar chart — needed for the CFTC
  Asset-Manager-vs-Leveraged-Funds positioning chart — requires custom chart
  code.** First built at edition 44, reused at 49, 54, 65, built then cut at
  74, built and kept at edition 78. **Not needed at edition 79 or edition 80**
  (no fresh CoT data in-window either edition). Figsize `(9.8, 2.15)` and a
  figure-level legend (`fig.legend(..., loc="lower center",
  bbox_to_anchor=(0.5, 0.0))` combined with `fig.tight_layout(rect=(0, 0.1,
  1, 1))`, or the very close `rect=(0, 0.12, 1, 1)` variant edition 78 used)
  remains the pattern to reuse next time. The next opportunity is likely
  edition 81 or 82.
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
  one inside a `<tr>`.** Editions 55 through 80 all ran the proactive grep
  and found zero instances, a TWENTY-SIXTH consecutive clean sweep.
- Always verify the render: `pdftoppm -png -r 100` (or similar) and actually
  read the page images before delivering. **Edition 80 needed only TWO
  renders** to converge — the fewest since edition 77's one-render edition.
  Final source count 26 (reduced from an initial 27 via one citation merge),
  zero stray tildes on the first draft, zero `</td><sup` instances. Recent
  render-count history: edition 76 seven renders; 77 one render; 78 four
  renders; 79 four renders; **80 two renders.**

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
  reused at editions 77-80: when many central-bank decisions cluster in
  the forward calendar, consolidate them into one Section 6 row rather than
  repeating Section 3's per-bank detail.** An optional "Commodities &amp; FX
  levels" table (combined commodities/FX/Treasuries, 10-17 rows) is the
  standing default primary table for Section 4. **Edition 80 used 11 rows.**
  **Always re-render immediately after adding (or removing) any content to
  confirm the page count.**
- **Edition 80 was a LIGHT page-budget-pressure edition** — only two
  renders, the fewest since edition 77. The overflow was a small "phantom
  stranding" (see Standing Facts) rather than a genuinely dense page, so a
  modest citation merge plus wording trims converged it fast. Resist the
  temptation to tighten the CSS baseline further in response to any single
  edition's render count, light or heavy; the fix is always content- or
  citation-level, never shrinking type or margins further.

**Chart selection guidance.** Placement is not editorial for the first two
charts:

- **Sector-ETF performance chart → Section 1 (Market recap), every
  edition.** Same-day closes by default. **Edition 80 used a single-day
  bar**: 4 of 11 sectors higher (up from Monday's 1 of 11), Communication
  Services (+1.69%) and Technology (+1.48%) led (cybersecurity rally, Meta's
  gain), Materials (-1.14%) the worst.
- **Single-stock movers bar → Section 2 (Equities), every edition.**
  **Edition 80 used 10 categories** (SAIL, FTNT, RBRK, SNPS, DELL, META,
  NVDA, TSLA, MU, AMD) — deliberately spanning the session's distinct
  storylines (the SailPoint/Synopsys earnings beats, the cybersecurity
  rally's real catalyst, Rubrik's and Dell's continuing unexplained moves,
  Meta's newly-sourced driver, Tesla's stabilization, and the chip complex's
  stabilization).
- **A third chart only when positioning or volatility is genuinely the
  day's dominant story**, never to fill a page:
  - Fresh CFTC CoT data → the ES/NQ/RTY asset-manager-vs-leveraged-funds
    positioning chart, in **Section 5**. Editions 24, 34, 39, 44, 49, 54, 65
    and 78 have all placed it there; edition 74 built it but cut it at
    render time for page-budget reasons. **Not needed at edition 79 or 80**
    (no fresh CoT data in-window either edition; confirmed via direct
    Socrata API query both times). **Neither edition 75's, 76's, 77's, 79's
    nor 80's window reached a fresh CFTC report**; the next one (covering 8
    December futures data) is expected around 11 December 2026 — **edition
    81's or 82's window is the most likely next opportunity.**
  - A single dominant earnings print with a clean, well-sourced
    implied-vs-realized-move story → a three-bar implied/historical-average/
    realized move chart in **Section 2**. Not used at editions 55 through
    80 — no edition in this stretch has sourced clean implied-vs-realized
    data for a single dominant earnings print.
  - A holiday/preview edition with no fresher data → VIX futures term
    structure with event annotations, in **Section 5**. Not used at
    editions 55 through 80 — edition 80's VIX easing (-6.15%) was notable
    but was judged better served in prose alongside the cybersecurity-rally
    and chip-stabilization storylines, which were clearly the session's
    dominant single-stock stories.

**Edition 81 (expected to cover whichever NYSE session(s) the next trigger's
window reaches — most likely Wednesday 9 December 2026's session, which
should finally capture the Fed's and Bank of Canada's decisions).** Edition
80 saw a tech-led bounce-back on narrow breadth (4 of 11 sectors), a
cybersecurity rally with an actual catalyst for the first time in three
sessions (SailPoint's beat, a Mizuho price-target round), a record Synopsys
beat-and-raise, the chip-sector selloff stabilizing rather than extending,
the RBA's hold confirmed, Riksbank's date conflict resolved, a harder
government-funding impasse four days from the deadline, a not-yet-confirmed
discovery that the IEEPA tariffs may have been struck down by the Supreme
Court months before this report started chasing the "truce" thread, and a
Treasury-par-yields FRED observation that looks like a stale duplicate
rather than a fresh read. Verify directly rather than assuming:
- **The Fed's 8-9 December decision (an SEP meeting, with updated dot plot)
  and the Bank of Canada's 9 December decision** — both land Wednesday,
  just past edition 80's cutoff; DeFi Rate's blended read stood at approx.
  98% for a hike as of edition 80's cutoff — verify the actual outcome,
  don't assume it holds.
- **US government funding** — H.R. 6500 expires Friday 11 December 2026,
  now just two days away at edition 80's own date; the House's narrower CR
  (to 19 Mar 2027) was set for a Wednesday floor vote while the Senate's
  broader package remained stalled — check urgently for any reconciliation,
  a new deal, or an actual lapse.
- **Nvidia's actual 10-Q filing status** — the extended deadline (following
  its Form 12b-25 notice) falls around 9 December; still unconfirmed as of
  edition 80's cutoff whether an actual filing has occurred.
- **The IEEPA tariff/SCOTUS discovery** — chase a primary citation (a case
  docket or supremecourt.gov) to confirm or deny whether the Supreme Court
  struck down the IEEPA tariffs in Feb 2026, and determine what, if
  anything, replaced the Section 122 tariff after its own cap lapsed. This
  is now the top open thread in the whole document.
- **Whether cybersecurity's rally (FTNT, NET, PANW) holds, extends or
  reverses** — it broke the prior three-session uncorrelated-flip pattern
  by resting on a real catalyst this time; don't assume either a hold or a
  reversal by default.
- **Whether Dell's or Rubrik's unexplained moves finally acquire a
  confirmed driver** — both remain completely unexplained after five and
  four editions of dedicated search, respectively.
- **AVGO's exact earnings date** — disclosed inconsistently as Dec 9 vs.
  Dec 11 across sources at edition 80; verify directly.
- **Tuesday's (and if available Wednesday's) Treasury par yields
  (2yr/10yr/30yr)** — retry FRED (checking `realtime_start`/`realtime_end`
  metadata this time to catch a stale repeat) and the Newsquawk Treasury
  Wrap; edition 80's FRED fetch returned what looks like a duplicate of the
  4 December print rather than a genuinely new observation.
- **MBA weekly mortgage applications** — next release (week ended 4 Dec) due
  Wednesday 9 December 2026, not yet posted as of edition 80's cutoff.
- **The RBA's next meeting date** — not found at edition 80 after
  confirming Tuesday's hold.
- **Banxico's next-decision date** — unresolved for a twenty-second straight
  edition; try a different retrieval path (a PDF search for "Banxico
  calendario 2027.pdf," or a Spanish-language news search).
- **The USTR "excess capacity" determination's China notice full text** —
  truncated on two straight edition attempts; try a paginated/ranged fetch
  rather than one long single fetch, to confirm or deny the secondary-sourced
  25 Jan 2027 hearing date.
- **The next CFTC CoT report (covering 8 December futures data)** — expected
  around 11 December 2026; build the ES/NQ/RTY positioning chart again if it
  falls inside the window.
Dates to hold on to (edition-to-session mapping: 78 published Mon 7 Dec,
covering Fri 4 Dec + weekend; 79 published Tue 8 Dec, covering Mon 7 Dec; 80
published Wed 9 Dec, covering Tue 8 Dec). The Fed and BoC both decide 9 Dec
2026; SNB 10 Dec 2026; weekly jobless claims (week ended 5 Dec) due Thu 10
Dec; US funding deadline 11 Dec 2026; next CFTC CoT report approx. 11 Dec
2026; MBA release (week ended 4 Dec) due Wed 9 Dec; November PPI 15 Dec 2026;
Riksbank meets 15 Dec, announces 16 Dec 2026 (resolved); the ECB and BoJ both
meet 16-18 Dec 2026; BoE and Norges Bank both 17 Dec 2026; Lutnick's sworn
transcribed interview 17 Dec 2026; Banxico approx. 17 Dec 2026 (unconfirmed);
Christmas (NYSE closed) 25 Dec 2026, now 16 days out. **The next monthly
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

**The spec carried into edition 80 was over the 100,000-byte threshold again
— this run (producing edition 80's own carried-forward spec) condenses the
log again.** This run folds edition 78 into the mega-block (now "Editions
1-78"); edition 79's own full-detail entry is condensed down to a medium
paragraph; edition 80 is added in full detail. There is no maximum size;
condensing is housekeeping done by the run itself, not a check to pass.

**Editions 1–78 (condensed):** established the format (edition 1 baseline;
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
and fixed before finalizing. Edition 78 (Mon 7 Dec, covering Fri 4 Dec plus the
trade-free weekend): a genuinely confusing November jobs report (payrolls
-6,000, the first decline since July, against a +90,000 consensus, paired
with an improving 4.0% unemployment rate) left Fed hike odds FIRMING to
approx. 97% despite the weak headline; cap-weighted indices fell (S&amp;P
-1.5%, Nasdaq -2.4%, Dow -0.8%, Russell -0.2%) while the broader
equal-weighted market rose per AP's own framing, the decline concentrated in
a chip-sector selloff tied to an unconfirmed Semafor report that Nvidia
might miss its 10-Q deadline (NVDA -7.81%, AMD -8.01%, AVGO -7.82%) &mdash;
later confirmed genuinely true at edition 79 via a Form 12b-25 notice. The
quantum/cybersecurity rotation split rather than reversing uniformly;
Strategy (MSTR) fell further as bitcoin dropped below $49,000. Edition 78
mistakenly reported Huang's own House transcript as still unreleased &mdash;
corrected at edition 79, since it had actually been released Friday 4 Dec,
inside edition 78's own window. Dell's eight-session unexplained rally
finally broke (-5.59%); Rubrik added +3.29%; Salesforce extended its
post-earnings slide a fourth session (-1.45%). Breadth narrowed to 5 of 11
sector ETFs higher. Commodities: rare 3-way WTI/Brent vendor agreement; gold
hit a clean snapshot-vs-close trap; silver and all three major FX pairs
showed fresh vendor gaps (Yahoo the outlier on all three &mdash; later
resolved/reversed at edition 79). VIX complex spiked +17.39% to 21.67,
flipping into a front-end kink; the CFTC positioning chart was built for the
first time since 24 Nov. Needed FOUR renders to converge &mdash; the first
instance of the lesson that citation-COUNT trims alone don't shrink a column
block if the remaining text doesn't also shrink; fixed by rewriting Annex
C's entries tersely alongside a genuine count reduction (39 down to 29).
29/29 sources clean; zero stray tildes; zero `</td><sup` instances.

**Edition 79 (condensed)** — Tuesday 8 December 2026, covering Monday 7
December 2026's full session (single-session window). No monthly audit due.
Tesla's 8-K confirmed Tesla and SpaceX terminated merger talks over a
valuation disagreement (TSLA -10.36% to $368.12), the session's dominant
story. The Nvidia-linked chip selloff, tied to Friday's unconfirmed Semafor
report, EXTENDED rather than reversed and the underlying premise was itself
confirmed: a Form 12b-25 notice disclosed the 10-Q was genuinely delayed
(board investigation, internal-control material weaknesses), extending the
deadline to approx. 9 Dec (Micron -6.73%, NVDA -5.72%, AMD -4.98%, Intel
-4.91%, AMAT -2.97%, AVGO -2.19%); breadth collapsed to 1 of 11 sectors
higher (Communication Services, lifted almost entirely by Meta's
unconfirmed-driver +3.98% move). A page-1 correction fixed edition 78's
wrong claim that Huang's House testimony transcript was still unreleased
&mdash; it had actually been released Friday 4 Dec, inside edition 78's own
window (253 pages; "I do not recall" 138 times, "I don't know" 122 times);
Lutnick's 17 Dec appearance was reconfirmed as a sworn transcribed
interview, not a public hearing. The quantum-vs-cybersecurity rotation
flipped a third consecutive session (quantum modestly up, cybersecurity
reversed hard). US government funding hit a genuine escalation: the Senate
pulled a planned procedural vote roughly 30 minutes before it was scheduled;
House GOP leadership signaled a narrower resolution to 19 March 2027,
diverging from the Senate's broader bundled package &mdash; the single most
urgent live item. Dell's reversal extended a second session (-5.92%, zero
driver across four editions) and Rubrik fell a further -9.93% (also zero
driver); Salesforce's own four-session post-earnings losing streak ended
(flat). S&amp;P -1.0% to 7,222.54, Nasdaq -1.5% to 23,826.04, Dow -0.7% to
50,420.61, Russell -1.7% to 2,725.26 (three-way AP/CNBC/Fool.com agreement;
a FinScans.com outlier excluded). Commodities: WTI held its rare 3-way
agreement; Brent flipped to a fresh 2-vs-1 split with Investing.com now the
outlier; Henry Hub evolved into a genuine unresolved two-vendor gap;
silver's gap resolved; the "Yahoo is the FX outlier" pattern broke, while
DXY itself developed a new split instead. Treasury par yields: Friday's
resolved via FRED, Monday's unobtainable &mdash; now a recurring
one-session-lag pattern. The VIX complex extended Friday's spike a second
session (+7.34% to 23.26), inverting further into a front-loaded hump.
Needed FOUR renders to converge, matching edition 78 &mdash; converged only
after cutting four Annex A bullets that each merely restated information
already disclosed inline in a Section 3/4/5 table Note cell or prose
sentence, a new generalizable lesson logged in Standing Facts. 24/24 sources
clean after one citation merge; one stray tilde caught and fixed before the
first render (the first instance since edition 57); zero `</td><sup`
instances.

**Edition 80 (most recent — full detail)** — Wednesday 9 December 2026,
covering Tuesday 8 December 2026's full session (research window Mon 7 Dec
2026 20:00 ET through Tue 8 Dec 2026 20:21 ET — a single-session window, no
weekend or missed-session catch-up needed). No monthly audit due (next falls
on the first edition covering a session on or after 1 January 2027).

**Equities bounced back from Monday's selloff on narrow breadth, led by a
genuine, sourced cybersecurity catalyst** rather than the uncorrelated
three-session quantum/cyber "flip": SailPoint's Q3 FY27 beat (SEC EDGAR 8-K
confirmed; revenue +17% y/y, SaaS ARR +37% y/y) plus a Mizuho sector
price-target round lifted Fortinet +9.60%, Cloudflare +3.78%, Palo Alto
+3.51%, SAIL itself +11.12% to $26.19 &mdash; while quantum names (IonQ,
Rigetti) were roughly flat, breaking the prior pattern outright rather than
flipping a fourth time. Synopsys (SNPS) posted a record Q4/FY2026
beat-and-raise (8-K confirmed: Q4 revenue $2.612bn record, FY27 guidance
$11.10-11.20bn above Street), closing +4.98% then adding a further approx.
6.5% after-hours. Braze (BRZE) reported as scheduled but suspended
guidance/its call ahead of the pending Salesforce acquisition; its actual
figures could not be independently verified by cutoff (Annex B). S&amp;P
+0.5% to 7,257.08, Nasdaq +0.8% to 24,026.10, Dow +0.6% to 50,738.80, Russell
2000 -0.3% to 2,716.49 (AP wire via wtop.com, cross-checked against
SPY/QQQ); breadth improved to 4 of 11 sectors higher (Communication Services
and Technology led).

**The Nvidia-linked chip-sector selloff stabilized rather than extending a
third session** (NVDA -0.77%, AMD -2.27%, MU -1.91%, Intel -0.52%, while
AVGO and AMAT edged higher). Nvidia's 10-Q remained unfiled as of cutoff per
SEC EDGAR (the Form 12b-25 deadline approx. 9 Dec, itself just past this
edition's cutoff, so still genuinely open); a Form 144 notice tied to
Nvidia's CIK was also filed but the filer unidentified, noted only as a minor
data point. CoreWeave's Monday shelf-filing report, previously sourced only
to CNBC, was independently confirmed via SEC EDGAR (Form S-3ASR filed 7
Dec). Tesla stabilized (-0.93%) after Monday's SpaceX-merger-collapse crash
with no fresh news found; Meta (+1.54%) now has a genuine sourced driver
(Stifel "top pick" initiation, Citi Buy reiteration/$905 PT citing Muse AI)
unlike Monday's unexplained gain. Dell (+2.35%, a third straight unexplained
session &mdash; only a routine dividend declaration found) and Rubrik
(+8.44%, no company-specific news beyond a routine investor-meeting notice)
remain the stretch's longest-running unresolved thread; the NVDA/AMD/AVGO
analyst-action dry spell extended past twenty-three straight editions.

**US government funding hardened further, three days before Friday's
deadline.** House Appropriations unveiled a narrower CR to 19 March 2027
bundled with two full-year FY27 bills, floor vote planned Wednesday 9 Dec;
the Senate's broader bundled package (farm bill, FY27 NDAA, Iran-war-powers
guardrails) remains stalled with no reconciliation path visible &mdash;
still the single most urgent live item, four days from the 11 Dec deadline.
The Fed's blackout period held; DeFi Rate's blended odds firmed to approx.
98% for a December 25bp hike. CME FedWatch was not re-attempted this edition
per the standing workaround (DeFi Rate used instead); its fetch-failure
streak stands at 38 straight editions through edition 79. The RBA's 7-8 Dec
decision landed inside this window and confirmed the expected hold at 4.85%
(unanimous). Riksbank's internal 15-vs-16 December date conflict, open since
the prior edition, resolved (meeting 15 Dec, rate announcement and press
conference 16 Dec). Banxico's next decision date remains unresolved for a
22nd straight edition.

**A significant, not-yet-primary-confirmed tariff development surfaced on
thread (4).** Secondary coverage (NPR, SCOTUSblog, PBS, CFR, all dated 20
Feb 2026) reports the US Supreme Court struck down the IEEPA tariffs
entirely in February 2026 on major-questions-doctrine grounds; if accurate,
the "10 Jan 2027 truce" this report has chased for 20+ editions may describe
only China's own unilateral suspension, not a surviving US IEEPA mechanism
&mdash; which would explain the persistent dead end. Unconfirmed via a
primary court document &mdash; top thread for edition 81. Thread (5) (USTR's
"excess capacity" Section 301 determination) was confirmed via the Federal
Register API to in fact comprise 14 separate country-specific notices, all
published 3 Dec 2026, each confirming the 5 Jan 2027 hearing-request
deadline; the secondary-sourced 25 Jan 2027 hearing date remains unconfirmed
in the primary text. Threads (1)-(3) remain settled, not re-derived.

Commodities: WTI's, Brent's and Henry Hub's Monday vendor splits all
resolved on fresh fetch as intraday-snapshot-vs-settlement artifacts &mdash;
each outlier vendor's own historical table retroactively matched the
agreeing cluster for Monday &mdash; a new, generalizable lesson logged in
Standing Facts. Silver opened a new approx. 0.9% Investing.com-vs-Yahoo gap,
likely a Yahoo contract-roll (to March 2027) artifact, not a clean
resolution. DXY's Monday split likewise resolved; FX stayed mixed (EUR/USD
tight, Yahoo a mild GBP/USD outlier and a clear USD/JPY outlier again).
Treasury par yields: FRED's only observation (dated 2026-12-07) duplicated
the already-published 4 Dec print bit-for-bit, flagged as likely stale
rather than genuinely fresh; Tuesday's own levels remained unobtainable.

The VIX complex eased a second straight day (-6.15% to 21.83), the term
structure partially normalizing from Monday's front-loaded hump into VIX6M
&gt; VIX9D &gt; VIX3M &gt; spot &mdash; still inverted/backwardated rather
than in clean contango into Wednesday's Fed decision. CFTC's Socrata API
again confirmed no report newer than 1 Dec 2026; no third chart used for
that reason. AVGO's exact next earnings date remains disputed (Dec 9 vs. Dec
11, unresolved).

**Needed TWO renders to converge to 4 pages** &mdash; a new best for any
multi-render edition this stretch. Render 1 (5 pages) showed the now-familiar
sections-1-6-spill-to-page-4 pattern with the full annex pushed to page 5;
fixed per the standing spillover rule by deleting the forced pagebreak div.
Render 2 (4 pages) converged after a NEW failure mode surfaced: a "phantom
stranding" where only the one-paragraph Method note fell to page 5 despite
roughly two-thirds of page 4 sitting empty &mdash; a materially different
shape from a genuinely overflowing column block (edition 79's four-bullet-cut
fix would have been overkill here). Fixed with a single citation merge
([17]+[18] into one shared Investing.com/Yahoo Finance entry) plus light
wording trims across Annex A and Annex B (no bullets cut), now logged in
Standing Facts as a distinct, smaller-scale fix for this failure shape.
26/26 sources clean after the merge; zero stray tildes; zero `</td><sup`
instances. One self-caught factual-accuracy fix before finalizing: an early
draft sentence overstated the CME FedWatch fetch-failure streak as "a 39th
straight failed edition" when the derivatives pass had explicitly NOT
re-attempted the fetch this edition &mdash; corrected to accurately describe
the standing streak through edition 79 instead of implying a new failed
attempt.
