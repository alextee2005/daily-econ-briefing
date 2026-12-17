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
  applied correctly for **sixty-four straight editions (33 through 86)** —
  settled; stop re-confirming this specific rule every edition unless a future
  edition is caught getting it wrong again. Edition 86 read "Thursday 17
  December 2026," covering Wednesday 16 December's session — confirmed correct
  (`date -d "2026-12-17" +%A` = Thursday). **The body's new `d MMM yyyy` rule
  does NOT apply to this line** — see "Confirmed format (locked)". The date
  line stays long-form; only the dates inside sections 1-6 and the annexes are
  abbreviated.
- **The window line must start at the given research-window start, not
  earlier.** The reusable phrasing pattern (state the given window bounds
  first, the actual session covered in parenthetical) has now run clean for
  **fifty-eight consecutive editions (29 through 86)** — treat as settled,
  same as the date-line rule above; stop re-confirming it by default. Edition
  86 phrased it "Window: Tue 15 Dec 2026 20:00 ET – Wed 16 Dec 2026 20:21 ET
  (Wed 16 Dec close/AH, the window's one NYSE session)" — a clean single-session
  window, continuing the pattern.
- **The date-line weekday-NAME trap (caught at edition 64) remains an active
  checklist item — it is a different failure mode from the two rules above and
  has not been promoted to settled.** Before typing the date line, run `date -d
  "<edition-date>" +%A` and compare against the weekday word you are about to
  write, and do the same for every other date mentioned in the body. Editions
  66 through 86 have all run this check and found it clean every time. Edition
  86 confirmed: `date -d "2026-12-17" +%A` = Thursday (date line), `date -d
  "2026-12-16" +%A` = Wednesday (session covered / Riksbank decision / Jabil
  earnings), `date -d "2026-12-15" +%A` = Tuesday (window start / G20 dinner
  evening), `date -d "2026-12-17" +%A` = Thursday (BoE/Norges Bank/Banxico/ECB
  day 2/Lutnick hearing), `date -d "2026-12-18" +%A` = Friday (BoJ day
  2/quad witching/CFTC), `date -d "2026-12-22" +%A` = Tuesday (Riksbank
  minutes), `date -d "2026-12-23" +%A` = Wednesday (Riksbank decision
  effective), `date -d "2026-12-24" +%A` = Thursday (NYSE early close), `date
  -d "2026-12-25" +%A` = Friday (Christmas) — all matched the words used in
  the document. Continue running this check every edition; it has never been
  promoted to settled because the failure mode (a correct date with a wrong
  weekday word attached) is a drafting slip that can recur at any time,
  independent of whether the two higher-level rules above are being followed.
  Now clean for **21 straight editions (66 through 86)**.
- **The ticker-identical/near-miss-price trap** (first caught at edition 67,
  reinforced at 77, tested narrowly at 79, clean at 80, a new closer near-miss
  caught at 81, clean at 82-85) found no new near-miss at edition 86 either —
  Wednesday's dense multi-name AI-complex rebound (JBL, CIEN, AMD, SMCI, DELL,
  RBRK, BIRK, RH, HPE, ORCL, NVDA, AVGO, COST) had well-separated price levels
  throughout (closest pair was JBL $287.42 vs. CIEN $279.42, approx. 2.8%
  apart, not a genuine collision). Continue the per-ticker individual-fetch
  discipline on every dense multi-name cluster regardless of whether the
  names share a sector, since the risk is drafting-stage transposition, not a
  sector-driven coincidence — this trap has now surfaced at unpredictable
  intervals (67, 77, 79, 81) and five clean editions in a row (82-86) does not
  mean it is behind us.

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
the weekend. **No new US holiday fell inside editions 79 through 86's
windows.** The next US market holiday is Christmas (Friday 25 December 2026,
NYSE closed) — now **eight days out** as of this edition's date (17 Dec).
**NYSE's Christmas Eve half-day remains confirmed (Thursday 24 December
2026, 1:00pm ET, 1:15pm ET for eligible options; bond market 2:00pm ET) —
primary-sourced at edition 84 via nyse.com, re-confirmed in passing at edition
86's own day-ahead research — closed thread, do not re-derive.**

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
reconfirmed, no contradictions). **Editions 76 through 86 did not re-run the
full audit** (not due again until January 2027) but found no contradiction on
any settled row during any of these eleven editions' own research. **The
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
  December — which has now materialized (see below).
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
  live date, re-verify as it approaches. **Rate-path-odds tracking (DeFi Rate
  / CME FedWatch) remains DORMANT** until the Jan 26-27 2027 meeting
  approaches — resume active tracking once within approx. 2-3 weeks of that
  meeting (now approx. 5-6 weeks out as of edition 86).
- **US-China tariff threads: four of five threads remain closed/settled as of
  edition 85; the fifth (the Trump-Xi G20 dinner) advanced partially at
  edition 86 but is still not fully resolved.** Do not conflate: (1) the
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
  development found at editions 82 through 86. **The Trump-Xi G20 dinner,
  held Tuesday evening 15 Dec 2026 at Trump National Doral, Miami at the
  close of the G20 Miami summit, produced a PARTIAL, ONE-SIDED readout as of
  edition 86's cutoff.** China's own Xinhua/Foreign Ministry account quotes
  Trump telling Xi the US "is willing to export more chips to China," with
  both sides agreeing to "work together on chips to the benefit of both
  sides"; Beijing's readout notably did NOT mention the reciprocal-tariff
  truce (still set to expire 10 Jan 2027), rare earths, or AI safeguards. No
  US (White House) readout had been issued by cutoff; USTR Jamieson Greer told
  Reuters ahead of the dinner only that a short truce extension "remains
  possible" if the relationship stays on its current trajectory — nothing was
  confirmed after the dinner itself. One secondary source asserted "stocks
  rose Wednesday morning" in apparent reaction to the chip-cooperation
  language but gave no index levels or tickers, so this report cannot
  separate any dinner-specific reaction from the session's own broad tech-led
  rally (see the edition-86 log entry) — disclosed as unquantified. **Open for
  edition 87: any US government readout, any confirmed truce-extension action,
  and whether a dinner-specific market reaction can be separated from the
  day's broader rally.**
- **Fed Chair: Kevin Warsh — SETTLED, stop re-verifying it every run.** No
  contradiction surfaced through edition 86; directly re-confirmed at edition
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
  editions 79-86, status unchanged from edition 78.** As of edition 78: Semafor
  reporting had senior White House officials saying the idea "should be taken
  seriously," that Trump had not yet raised it directly with Nvidia, and that
  no size, structure or timeline had been set; separately, Trump told the New
  York Post he had "thought about it" but was wary of insider-trading
  exposure. **Genuinely live and unresolved: continue watching for formal
  confirmation, denial or a specific mechanism**, though it has now gone EIGHT
  straight editions with no new development — lower priority than the items
  below unless something surfaces unprompted.
- **The NVIDIA/Huang governance thread — unchanged at editions 84, 85 and 86;
  the dominant open item is now Commerce Secretary Lutnick's public Senate
  Banking Committee hearing, confirmed scheduled for Thursday 17 Dec 2026, 9am
  ET, Hart 216 (public/open format, re-confirmed via banking.senate.gov at
  edition 86).** Background (settled history, do not re-derive): Huang
  resigned effective 11 Nov 2026, was reinstated as President/CEO/Board
  director 23 November 2026; Q3 FY2027 results (17 Nov) crushed consensus;
  Teter's (Nvidia's GC) own closed-door testimony (2 Dec) reportedly
  contradicted Huang's account of who oversaw export-control compliance;
  Huang testified PUBLICLY before the Senate Banking Committee on 3 December;
  Huang spent over two hours in a closed-door, classified House Intelligence
  Committee briefing Thursday 10 December (his third congressional appearance
  in roughly two weeks), primarily questioned on his relationship with a
  former MegaSpeed executive. **RESOLVED at edition 81 (do not re-derive): the
  10-Q question.** Nvidia's 10-Q was filed Wednesday 9 December 2026 (EDGAR
  accession 0001045810-26-000101); an accompanying 8-K disclosed compensation
  consequences of Huang's since-reversed November resignation (base salary
  cut to $1, barred from cash incentives/new equity through FY28, forfeited
  approx. $189m of unvested equity); CFO Colette Kress and three other EVPs
  received retention RSUs. **A SECONDARY-SOURCED-ONLY report (Axios, edition
  83) describes a planned shift to Nvidia retaining ownership of integrated
  AI systems shipped to regional cloud providers (starting with Vera Rubin)
  rather than selling through server OEMs, explicitly framed as curbing chip
  diversion to China — no primary Nvidia confirmation has been found across
  FOUR straight editions (83-86).** This produced a clean, immediate
  single-stock read-across Friday 11 Dec (Dell, HPE, Supermicro all fell);
  all three then stabilized with modest, market-tracking moves through
  Tuesday 15 Dec before rallying sharply WITH the broad AI complex on
  Wednesday 16 Dec (Dell +8.18%, HPE +4.03%, Supermicro +9.25% — see the
  edition-86 log entry), with no company-specific driver found for any of the
  three on the rally day either. **No new development found at edition 86 on
  the Huang/House-Intelligence-briefing follow-up, the ownership-shift
  reporting, or the Trump/Nvidia equity-stake thread (now eight straight
  editions quiet on the latter).** **Open for edition 87: the substance of
  Lutnick's 17 Dec testimony** (now the day immediately after this edition's
  cutoff).
- **Closed thread (edition 72) — ADI's Tue 24 Nov -17.37% plunge now has a
  driver: a beat overshadowed by flat Q1 FY27 guidance, a margin shortfall
  and a much higher FY27 capex plan.** Not re-checked since edition 72 (an
  older closed thread).
- **The HP/Dell/Workday/Rubrik cluster — Rubrik's unexplained-move streak
  extended to a TENTH straight session at edition 86, still with literally
  zero attributed driver (re-confirmed via EDGAR CIK 0001943896, no 8-K since
  30 Nov).** Rubrik rose +6.27% to $113.48 Wednesday 16 Dec, direction-agnostic
  (the streak has included both up and down sessions) — unambiguously the
  longest-running unresolved single-stock-move thread in this report's
  history, now double the length of the next-longest comparable thread on
  record. Dell's and HPE's/Supermicro's own legs (see the Nvidia/Huang entry
  above) rallied hard Wednesday with the broader AI complex, with no
  company-specific driver found for any of the three beyond the general
  rally. **Do not re-derive either company's core earnings figures
  (settled).** **Standing EDGAR lesson (from editions 82-83): a name search
  for "Dell" can return a legacy/inactive entity's CIK** (0000826083, "Dell
  Inc.," inactive since 2013) **instead of the correct current filer** (Dell
  Technologies Inc., CIK 0001571996) — always confirm the entity name and
  recency of filings on the CIK's own EDGAR page before concluding "no 8-K
  found."
- **Rubrik (RBRK) Q3 FY2027 thread — see the HP/Dell/Workday/Rubrik cluster
  entry above for the latest unexplained moves; core figures (settled, do not
  re-derive): revenue $461.5m (+32% y/y) beating consensus, non-GAAP EPS
  $0.27, raised full-year guidance.** No analyst action on Rubrik has been
  found through edition 86.
- **The edition-82 "beat/raise but the stock fell anyway" cluster (Costco,
  Ciena, RH, Birkenstock) continued to diverge through edition 86.** RH
  developed its own distinct, much larger story (see the dedicated RH entry
  below). **Costco (COST)** remained roughly flat Wednesday (+0.17% to
  $1,013.51), extending its own multi-session unexplained drift with
  STILL no company-specific driver found across now six-plus sessions since
  its 10 Dec earnings. **Ciena (CIEN)** surged +13.68% to $279.42 Wednesday —
  the session's second-largest mover — with no driver found beyond the broad
  AI-hardware rebound; this is its largest single-session move since its own
  post-earnings Thursday-10-Dec swings and breaks its recent pattern of
  smaller drift. **Birkenstock (BIRK)** rebounded +5.91% to $25.26 Wednesday,
  with no new analyst action found that resolves the standing UBS-vs.-Williams
  Trading attribution dispute over its 11 Dec downgrade (UBS, PT $27 from $73,
  remains the better-corroborated attribution per edition 85's research —
  still a tilt, not a firm close). **Do not re-derive any of these three
  companies' core reported figures (settled).**
- **RH's guidance-collapse thread (opened edition 83) — the slide reversed
  at edition 86: RH rose +4.66% to $59.01 Wednesday, its FIRST up session
  after three straight declines (-22.61% Fri 11 Dec, -9.91% Mon 14 Dec, -2.91%
  Tue 15 Dec) tied to its FY26 guidance cut (8-K/A, 11 Dec: FY26 revenue
  growth guidance cut to 2.7%-3.2% from 5.5%-7.0%, adjusted EBITDA margin
  guidance cut to 12.7%-13.2% from 15.0%-16.2%, FY27 capex guided down to
  $100-120m from approx. $260m; net debt approx. 4.6x trailing adjusted
  EBITDA).** No new sell-side price target below Bank of America's $55 was
  found at edition 86 either, and no explicit "stabilization confirmed"
  commentary was found — Wednesday's bounce rode the broad AI-complex rally
  rather than any RH-specific news. **Do not re-derive the guidance-cut
  figures or the Thu-Fri-Mon-Tue price sequence above (all settled).** Open
  for edition 87: whether Wednesday's bounce extends or was a one-day
  relief move within the broader rally.
- **RESOLVED at edition 86 (closing a THREE-edition-old open thread) — Oracle's
  Q2 FY2027 RPO sequential (q/q) figure is now primary-confirmed.** Oracle's
  own investor-relations press releases (investor.oracle.com, accessed via
  the underlying q4cdn.com-hosted PDF after three straight editions of the
  JS-rendered landing page blocking direct fetch) give Q1 FY2027 RPO as
  $664bn and Q2 FY2027 RPO as $638bn — a sequential decline of approx. $26bn,
  or approx. -3.9% q/q, closely matching the secondary estimate
  (stocktitan.net) this report had carried for three editions, which raises
  confidence in both figures. **Core Q2 FY2027 figures (settled, do not
  re-derive): revenue $22.089bn (+38% USD/cc), cloud revenue $14.328bn
  (+80%), cloud infrastructure/OCI $10.037bn (+146%), cloud
  applications/SaaS $4.3bn (+10%), non-GAAP EPS $2.04, GAAP diluted EPS
  $1.58, FY27 capex guidance reaffirmed $90-95bn, six-month free cash flow
  -$29.814bn.** Reported Monday 14 Dec after close; regular-session close
  $98.60 (+1.46%) with a muted AH reaction (+1.37%); **the muted AH reaction
  did NOT hold** — ORCL extended sharply into Tuesday's regular session,
  closing +9.86% at $108.32 (the session's largest move and the one bright
  spot on an otherwise 0-of-11-sectors risk-off day), and extended FURTHER on
  Wednesday (+3.79% to $112.42) as the broad risk-off reversed into a
  broad risk-on tech rally. Oracle's own post-earnings implied vol crushed
  sharply through this run (30-day IV 80.5% Monday, 63.2% Tuesday, approx. 63
  Wednesday per Market Rebellion) — closed as a dominant multi-session
  single-stock story; no further dedicated tracking needed unless a fresh
  Oracle-specific thread surfaces.
- **RESOLVED at edition 77, unchanged and not re-touched at editions 78-86 —
  MongoDB's and NetApp's own Q3/Q2 FY2027 reported figures**, recovered via a
  direct SEC EDGAR CIK-based 8-K lookup. **This remains the proven, reusable
  fix for this exact failure mode; use it FIRST, not as a fallback.** Edition
  86 used it again for Jabil (CIK 0000898293, found cleanly, 8-K filed same
  day as earnings) and Rubrik (CIK 0001943896, confirmed no new 8-K) — the
  technique continues to scale cleanly across editions.
- **Salesforce (CRM) Q3 FY2027 thread — CLOSED at edition 79; not re-touched
  since.** Core figures (settled, do not re-derive): revenue $11.6bn (+13%
  y/y), non-GAAP EPS $4.14, reported Wednesday 2 December after close; Q4
  guidance $12.14-12.29bn revenue, below Street.
- **The quantum-computing/cybersecurity-rotation thread — last actively
  tracked at edition 83 (its sixth distinct shape); not specifically
  re-checked at editions 84, 85 or 86** (none of Fortinet, Cloudflare, Palo
  Alto, SailPoint, IonQ or Rigetti appeared among the dominant movers in any
  of those three editions' research). Standing lesson from its six logged
  shapes remains valid if the cohort resurfaces: neither a genuine catalyst
  for one leg, nor an established multi-session direction, reliably predicts
  the next session for either cohort — verify each leg fresh if/when it
  becomes a dominant story again, with no default assumption of a hold,
  continuation, or reversal.
- **Closed thread (edition 72) — Q3 2026 GDP second estimate (+4.3%
  annualized), corporate profits, October durable goods orders (+0.2% m/m)
  and the Fed's Beige Book, all released together Wed 25 Nov 2026.** Next GDP
  release (third estimate): 23 Dec 2026.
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
- **RESOLVED at edition 85, not re-touched at 86 — November 2026 US PPI**
  (bls.gov, released 8:30am ET 15 Dec 2026): headline final demand **-0.1%
  m/m, +5.7% y/y**; core (ex-food, energy, trade services) **+0.4% m/m, +4.9%
  y/y**. No reliably sourced pre-release consensus figure was ever found
  despite extensive searching across editions 84-85. Next PPI release
  (December 2026 data): mid-January 2027, exact date not yet sourced.
- **September and October 2026 jobs reports — both closed threads:**
  September: nonfarm payrolls +29,000; unemployment 4.2%. October: nonfarm
  payrolls +165,000 (later revised to +144,000), unemployment 4.1%.
- **RESOLVED at edition 78, not re-touched since — November 2026
  employment situation report (released Friday 4 December 2026).** Headline
  nonfarm payrolls **-6,000** (first decline since July 2026) against a
  pre-release consensus of approx. +90,000; unemployment rate fell to **4.0%**
  from 4.1%. September payrolls revised down to +3,000; October revised to
  +144,000. **Standing lesson: the weak headline did NOT lower Fed hike odds**
  — read the whole report, not just the headline. **Next report (December
  2026 data) is due Friday, the first Friday of January 2027 — falls inside
  the window for the edition covering the first NYSE session of January,
  which will also be the next monthly settled-facts audit edition.**
- **RESOLVED at edition 82 — November 2026 CPI, released Thursday 10 December
  2026, 8:30am ET.** Headline CPI-U **-0.1% m/m** seasonally adjusted but
  **+3.7% y/y** — year-over-year reporting RESUMED after October's
  shutdown-related gap. Core CPI **+0.2% m/m, +2.9% y/y**. **Next release
  (December 2026 data): Wednesday 13 January 2027.**
- **NEW at edition 86, caught via a general macro-calendar sweep rather than
  the carried-forward checklist — November 2026 advance retail sales**
  (Census Bureau, release CB26-203, released 16 Dec 2026): headline sales
  **$748.7bn, "virtually unchanged" m/m** (within the Bureau's own &plusmn;0.4%
  margin of error) but **+6.2% y/y**. Ex-auto, ex-auto-ex-gas and
  control-group sub-components could not be extracted from the source table
  this edition (Annex B gap, open for edition 87); no reliably sourced
  pre-release consensus figure was found for the headline either. **Standing
  lesson reinforced again (first logged at edition 82): always sweep the full
  BLS/DOL/Census/Fed calendar for ANY release landing inside the window, not
  only the carried-forward checklist — this is now the second time an
  unflagged release was caught this way rather than by luck of multiple
  passes noticing it.**
- **Weekly initial jobless claims: week ended 5 Dec printed 193,000** (confirmed
  via a direct dol.gov fetch at edition 82, breaking a long HTTP-403 streak).
  **Not re-tested at editions 83 through 86** (no new weekly claims release
  fell inside any of their windows). **Next release (week ended 12 Dec) is due
  Thursday 17 December 2026** — one day after edition 86's own cutoff, very
  likely inside edition 87's window. Try the direct dol.gov path first, with
  Trading Economics/investinglive.com as the fallback if it 403s again.
- **University of Michigan FINAL November 2026 consumer sentiment — closed
  thread as of edition 69.** Headline Index **51.5**.
- **November 2026 Conference Board Consumer Confidence — closed thread as of
  edition 71.** Headline **103.3**.
- **RESOLVED at edition 77, not re-touched since — November 2026 ADP
  National Employment Report:** +76,000 private-sector jobs. Superseded by
  December's report cycle; dropped granular tracking.
- **MBA weekly mortgage applications — RESOLVED at edition 82 via
  corroborated-secondary sourcing.** Week ended 4 December 2026: total
  applications -0.8% seasonally adjusted; 30-year fixed rate 7.35%. Not
  re-attempted at editions 83-86 (no new weekly release flagged as material
  to this report's scope); mba.org itself still returns HTTP 403 on direct
  fetch as of its last attempt.
- **General principle for everything still live: do not assume a routine
  macro-calendar fact from memory or from the prompt's own framing — verify
  it fresh from a primary source every edition, exactly like any other data
  point, until an entry below is marked SETTLED.** Per-bank status as of
  edition 86 (Riksbank's decision landed inside this edition's window and is
  now closed; ECB's decision-timing ambiguity is now resolved; no other bank
  had a scheduled decision inside edition 86's single-session window):
  - **Federal Reserve:** target range **4.00%-4.25%**, hiked 25bp 9 Dec 2026
    (see the dedicated SETTLED entry above). Next meeting **26-27 January
    2027**.
  - **Bank of Canada:** **25bp hike to 2.75%** on 9 Dec 2026, confirmed
    directly via bankofcanada.ca. Next decision: **27 January 2027**.
  - **Bank of Japan:** current rate approx. **1.25%**. Most recent decision a
    HOLD (29-30 Oct 2026, 8-1 vote). Next meeting **17-18 December 2026**
    (decision expected day 2, 18 Dec) — still outside edition 86's window,
    live until it happens.
  - **Bank of England:** rate **4.00%**, hiked 25bp 5 November 2026 (8-1
    vote). Next decision **17 December 2026** ("Super Thursday") — still
    outside edition 86's window, live until it happens.
  - **European Central Bank:** rate complex (deposit facility 2.50%, main
    refi 2.65%, marginal lending 2.90%) **SETTLED**; last changed 16 Sept
    2026 (+25bp), primary-confirmed at edition 84 via ecb.europa.eu. **The
    standing ambiguity over whether the Dec decision lands 16 or 17 Dec is
    now RESOLVED at edition 86: ecb.europa.eu's own Governing Council
    calendar confirms the meeting runs 16-17 Dec with the decision/press
    conference on day 2, i.e. 17 December 2026** — still outside edition 86's
    window, live until it happens. The exact time (secondary sources: 13:45
    CET decision / 14:30 CET press conference) remains unconfirmed on
    ecb.europa.eu's own calendar page — open for edition 87 to primary-verify
    if the decision itself doesn't make it moot.
  - **Reserve Bank of Australia:** held at **4.85%** (7-8 Dec 2026, unanimous).
    Next meeting: **8-9 February 2027**.
  - **Swiss National Bank:** Held at **0.00%** at its final 2026 assessment
    (10 Dec 2026, 6th straight hold). **Next assessment: 18 March 2027.**
  - **Norges Bank:** current rate **4.50%**, last changed 23 Sept 2026 (+25bp).
    Next full decision **17 December 2026** — still outside edition 86's
    window, live until it happens.
  - **Riksbank — RESOLVED at edition 86: HELD at 2.00% on Wednesday 16 Dec
    2026**, primary-confirmed directly against riksbank.se's own press
    release ("Policy rate unchanged at 2 per cent," effective 23 Dec 2026),
    corroborated by Bloomberg. The accompanying statement eased the
    Riksbank's own tightening bias: underlying inflation and supply
    disruptions have run lower than expected, and while the Bank still
    projects the policy rate "to be raised again some way into 2027," it now
    assesses "the probability of an increase at the beginning of the year...
    somewhat lower than previously." New rate-path forecast: 2.01% (2027 Q1),
    2.38% (2027 Q4), 2.35% (2028 Q4), 2.30% (2029 Q4). **The board vote split
    is NOT YET KNOWN — minutes are due 22 Dec 2026, outside edition 86's
    window; this is a live open item for edition 87 or later.** **The date of
    the Riksbank's NEXT scheduled policy review was not sourced this edition
    — open for edition 87: find a primary date** (the Bank's meetings run
    roughly every 6 weeks, which would suggest early-to-mid February 2027,
    but this is an inference, not yet a sourced fact — do not print it as
    confirmed).
  - **Banxico:** cut 25bp from 6.50% to 6.25% on 5 Nov 2026 (3-2 vote,
    settled). **Next decision: Thursday 17 December 2026, 13:00 Mexico City
    time** — now the day immediately after edition 86's own cutoff; still
    LIVE until it happens, get the actual decision at edition 87, not the
    carried-forward 6.25% rate.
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
  editions 79 through 86's windows.** The DST transition remains
  resolved/settled. Christmas (25 Dec 2026, NYSE closed) is now 8 days out as
  of this edition's date (17 Dec).
- **The vendor-retroactive-revision trap: NOW 4 of the last 5 tracked editions
  affected (82, 83, 85, 86; clean only at 84).** Edition 86 found the trap
  recurring again on oil, gas, gold and silver, continuing to spare LME
  copper (westmetall.com, exchange-direct) and official Treasury par yields
  (home.treasury.gov) — both clean again, reinforcing the working hypothesis
  that this trap is specific to retail-aggregator historical tables
  (Investing.com/Yahoo) rather than exchange-direct or official sources.
  Specifically: Investing.com's fresh fetch of "Tuesday's" row for WTI
  ($75.69 vs. this report's own published $75.55, a small approx. 0.2% gap),
  Henry Hub ($3.852 vs. $3.872), gold ($3,705.83 vs. $3,715.70) and silver
  ($42.8295 vs. $42.665) each no longer matched this report's own previously
  published figures; Brent, LME copper and Treasury par yields all matched
  their Tuesday anchors exactly. **The standing fix was applied throughout:
  rebase each instrument's % change to this report's own previously published
  figure for that calendar day, with the mismatch disclosed.** Continue
  checking the prior day's anchor every edition regardless of how clean the
  previous edition was — this trap is unpredictable, not tied to any specific
  instrument every time.
- **FX cross-vendor status: Yahoo is now the FX-crosses outlier in 10 of the
  last 12 tracked editions (76-78, 80 partially, 81-86).** Edition 86 reused
  the internal-DXY-consistency diagnostic cleanly again: Investing.com's full
  Wednesday set (DXY +0.87%, EUR/USD -0.89%, GBP/USD -0.67%, USD/JPY +0.26%)
  was internally coherent (a stronger dollar across the board), while
  Yahoo's set contradicted its own DXY reading (DXY +0.75% but EUR/USD also
  +0.16%, i.e. the euro also gaining against the dollar) — Investing.com used
  as primary again on this basis. Continue checking all vendors fresh every
  edition and applying the internal-consistency check whenever a sign-flip or
  magnitude disagreement appears.
- **The CBOE delayed-quotes feed's failure pattern logged an ELEVENTH straight
  clean read at edition 86, using the identical access pattern that worked at
  editions 76-85** (browser User-Agent + Referer header, plus capturing and
  resending the feed's Cloudflare bot-management cookie across its redirect,
  via a raw `curl` call) — worked on the FIRST attempt this time, no
  iteration needed. Edition 86's session (Wednesday 16 Dec close, all
  `last_trade_time` confirmed same-day): VIX 23.77 (-6.42%), VIX9D 23.25
  (-10.71%), VIX3M 24.51 (-5.11%), VIX6M 25.09 (-3.87%), VVIX 99.89 (-5.60%),
  SKEW 139.52 (+2.87%) — term structure returned to a clean, monotonic
  contango (VIX9D &lt; VIX &lt; VIX3M &lt; VIX6M), resolving Tuesday's
  front-end kink. **The feed's own displayed `price_change_percent` field
  matched the hand-computed Δ/prior-close figure exactly on all six series —
  a THIRD straight clean match** (editions 84, 85, 86), though still not
  treated as confirmation the current-price-denominator bug is permanently
  fixed; keep hand-computing and keep checking whether the feed's own field
  matches, every edition.
- **The Yahoo Finance duplicate-volume data-quality issue (first logged
  edition 65, recurred edition 67) was not specifically retested at editions
  74-86** — out of scope again, bypassed in practice by always computing %
  change from price levels by hand regardless.
- **Treasury par yields: home.treasury.gov's official daily par-yield-curve
  table continued to work cleanly at edition 86, now a SIXTH straight edition
  as the preferred first-class source** (Wednesday 16 Dec: 2yr 4.71%, 10yr
  4.90%, 30yr 5.30%, up 4bp/6bp/6bp across the curve — Tuesday's row
  (4.67%/4.84%/5.24%) matched edition 85's own published baseline exactly, a
  clean anchor confirmation). Yields rose alongside equities and the dollar
  this session — a "good economic news" repricing rather than the more
  familiar risk-on/yields-down pattern. Continue using home.treasury.gov as
  the first-class source going forward.
- **A markup-correctness self-check (`grep -n '</td><sup'`) caught three
  instances of an invalid-table-structure trap at edition 54, before
  rendering.** Editions 55 through 86 all ran the same proactive check and
  found **ZERO instances for a THIRTY-SECOND consecutive edition.**
- **The combined-sup-tag trap (severe recurrence at edition 83, clean at 84
  and 85) stayed clean at edition 86 — a THIRD straight clean edition.** Keep
  running the dedicated grep
  (`grep -noE '<sup class="ref">(\[[0-9]+\])+</sup>' briefing.html | grep -E
  '\]\['`) on every draft regardless of recent streak length; this trap is
  unpredictable edition to edition.
- **The CFTC Asset-Manager-vs-Leveraged-Funds grouped-bar chart — NOT rebuilt
  at edition 86 despite fresh data existing, because positioning was not the
  day's dominant story.** The CFTC's own Socrata API surfaced a STRUCTURAL
  CHANGE: starting the week of 16 Dec 2026, the agency moved Commitment of
  Traders publication from weekly to **twice-weekly** (Monday data publishes
  the following Wednesday at 3:30pm ET; Wednesday data publishes the
  following Friday at 3:30pm ET), confirmed via CFTC press release 9336-26.
  The inaugural semiweekly report (covering Monday 14 Dec futures data) was
  released 3:30pm ET on 16 Dec, inside edition 86's window, but reflects
  positioning two full sessions stale to Oracle's post-earnings extension and
  Wednesday's own rally. Versus the prior (8 Dec) report: leveraged funds
  covered a large share of their S&amp;P net-short exposure while asset
  managers trimmed net-long exposure modestly across ES, NQ and RTY; open
  interest jumped 4-17% across all three contracts, read with caution as
  partly a December quarterly-roll effect ahead of Friday 18 Dec's triple
  witching, not purely fresh directional conviction. **Standing production
  note updated: going forward, expect CFTC reports roughly twice weekly
  (Wed and Fri afternoons) rather than once weekly (Fri only) — re-check
  expectations for "next report due" against this new cadence.** The next
  report (covering Wednesday 16 Dec futures data) is due Friday 18 Dec 2026.
- **The "named secondary outlet's own claim can be flatly wrong" trap family
  — the discipline (checking internal vote/date/attribution details, not
  just headline dates) remains standing practice.** Edition 86 applied the
  same discipline proactively to a Fed-official speaking event (Vice Chair
  Bowman's 16 Dec Yale CEO Summit appearance) and found the event itself
  WAS confirmed via the Fed's own calendar, but no transcript or news
  coverage of its substance had posted by cutoff — the event is reported as
  confirmed, no quote is attributed, consistent with the edition-84 Musalem
  lesson (verify a Fed-speaker claim against the Fed's own calendar/page
  before publishing any attributed content, not just the fact that an event
  occurred). **The arithmetic cross-check technique** (verifying each
  session's reported index closes against the prior edition's own published
  closes by point-change arithmetic) **was reused successfully again at
  edition 86**: all four indices' Wednesday closes were cross-checked against
  edition 85's own published Tuesday closes, an exact match on all four,
  reinforced by SPY/DIA/QQQ/IWM ETF-proxy triangulation — continue using this
  as a standard, cheap corroboration step every edition.
- **A megacap multi-name earnings cluster producing genuinely uncorrelated
  reactions is a standing, repeated pattern — track the actual outcome each
  time rather than assuming either pattern by default.** Edition 86 added a
  further data point: the entire AI/cloud/hardware complex (Jabil, Ciena,
  AMD, Supermicro, Dell, HPE, Nvidia, Broadcom) rallied together with almost
  no individually-attributed drivers beyond Jabil's own beat-and-raise and
  Oracle's continuing extension — a broad, largely uncatalyzed REBOUND rather
  than a split, the mirror image of the "beat/raise but falls anyway"
  pattern logged at prior editions. Do not assume a broad rally protects or
  lifts every name for an identifiable reason; re-check each name fresh
  every edition regardless of how correlated the day's moves look.
- **Production lesson reinforced at edition 86 — the Method-note-alone
  phantom-stranding sub-variant (first logged at edition 80, hardest version
  at edition 83, a lighter version at edition 85) recurred again, and was
  again fixed by trimming content (Annex A/B wording), not a CSS or chart
  change.** Edition 86 was a spillover edition (sections 1-6 ran onto page
  4); deleting the forced `pagebreak` div was the correct first fix but was
  not sufecient — the Method note alone still stranded on page 5 despite
  visible white space on page 4. Shortening (not just counting) several
  Annex A and Annex B bullets — cutting from longer discursive sentences to
  terser phrasing while keeping every substantive point — reclaimed enough
  space to converge at 4 pages on the next render. **This is the SAME fix
  shape as edition 85 (content trim, not a chart/CSS change), reinforcing
  that this particular sub-variant of phantom stranding responds to ordinary
  wording trims more readily than edition 83's harder variant did** (which
  needed a chart figsize shrink). Keep trying a wording trim on Annex A/B
  first for this specific failure shape; reserve a chart-figsize shrink for
  when that alone doesn't work.
- **NEW at edition 86 — the exact same stray-tilde failure mode as edition 85
  recurred: a drafting-stage Annex A bullet quoted a literal backtick-styled
  character (`` `~` ``) describing a shell/grep check, rather than describing
  it in prose ("stray tilde characters").** This is now TWO editions running
  with the identical failure shape (quoting a literal special character
  inside Annex A prose about the drafting checks themselves) — strengthen
  the standing lesson: when describing the tilde-check or any other
  literal-character check inside Annex A/Method-note prose, always spell the
  character out in words ("stray tilde characters," "a stray tilde") rather
  than embedding the literal glyph or a backtick-quoted code span containing
  it. Caught and fixed before the first render both times; continue running
  `grep -c '~' briefing.html` before every render regardless.
- **Streak-count arithmetic (the edition-81 lesson) was re-applied carefully
  at edition 86**: the CBOE feed's clean-read streak incremented from tenth
  to eleventh, the Treasury-par-yields clean-source streak from fifth to
  sixth straight edition, the markup-correctness clean sweep from 31st to
  32nd, the combined-sup-tag clean streak from second to third straight
  edition, Rubrik's unexplained-move streak from ninth to tenth, and the
  weekday-name-trap clean streak from 20th to 21st straight edition — all
  derived by adding one to the prior edition's own stated figure. **Continue
  this discipline every edition.**
- **Movers-chart outlier capping:** cap only when the ratio between the
  largest and second-largest mover crosses approx. 5x. Edition 86's ratio
  (JBL +20.99% vs. CIEN +13.68%, approx. 1.53x) was comfortably under
  threshold — no capping needed in any edition since 45.
- **Sector-panel figsize:** edition 86 used the default `(9.8, 1.75)` figsize
  for its 11-category sector panel (9 of 11 ETFs higher) and rendered cleanly
  on the first attempt, continuing the "11 categories, full stop" default
  established at edition 83. The movers chart (10 categories, largest-to-
  second-largest ratio approx. 1.53x) also rendered cleanly at pad_frac 0.22
  on the first attempt.
- **NEW at edition 82 — all three research passes (equities, macro,
  commodities) independently located the same unflagged data release even
  though the written research brief for one of those passes did not
  explicitly list it as a checklist item.** **Recurred again at edition 86**
  (November retail sales, caught via a general macro-calendar sweep rather
  than the carried-forward checklist) — reinforcing the standing guidance:
  always include an explicit instruction to check the full macro-data
  calendar (BLS, DOL, Census, Fed) for ANY release landing inside the stated
  window, not only the items carried forward from the previous edition's
  open-threads list.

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
  page rather than being pushed to a fifth. **Edition 86 was a spillover
  edition that also hit the Method-note-alone phantom-stranding sub-variant —
  see the dedicated Standing Facts entry; needed three renders to converge,
  resolved via Annex A/B wording trims rather than a chart or CSS change,
  plus a confirmatory fourth re-render after fixing an incorrect citation
  number baked into chart1's axis label.**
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
  weekday earns its place, exactly as the window line already does.

  **The masthead is excluded and keeps its long form.** The `<h1>` and the
  `.meta` line beneath it — edition date, window, research cutoff, edition
  number — continue to read `Thursday 10 December 2026` exactly as the header
  rule above requires. That rule and this one do not conflict: the masthead is
  the long form, everything in sections 1-6 and the annexes is `d MMM yyyy`.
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
  still get the number right if you do include one: edition 86's first draft
  of chart1 baked in a citation number ([6], the Riksbank source) that did
  not match the shared single-stock source actually used ([2]) — caught on
  visual inspection before delivery, fixed by regenerating the chart. Since
  check_refs.py cannot see inside a PNG, visually re-reading any chart's
  axis label against the final Annex C numbering is a necessary manual step,
  not optional.** **Never use a letter suffix to disambiguate a citation —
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
  reused successfully at editions 77-86: the Section 6 day-ahead table
  should not re-state information that's already in Section 3's policy-rate
  table either** — when many central-bank decisions fall in the same forward
  window, list them as one consolidated row pointing back to Section 3's
  table (current rates, exact dates) rather than repeating each bank's
  current rate across both sections. Edition 86 reused the same merged-row
  pattern (one row for the BoE/Norges Bank/Banxico/ECB-day-2 cluster).
- **The disclosure box is a correction box.** What stays on page 1 is
  **corrections only**: a figure published in an earlier EDITION'S PDF that
  turned out to be wrong, or a premise-level correction. **Omit the box
  entirely on an edition that corrects nothing**, which will be most of them.
  Editions 54 through 67, 69 through 78, and 80 through 86 all omitted the
  box. Edition 79 used the box (the first since edition 68) to correct
  edition 78's published claim that Huang's House testimony transcript
  "remains unreleased," which was wrong.
- **All sector and ETF material belongs to Section 1 — by request since
  edition 49.** Section 1 keeps its snap-grid tiles and recap paragraph and
  gains the sector-ETF chart plus the narration of how each sector did in
  the session. **Section 2 is purely single-stock**.
- **Section 3 carries a central-bank policy-rate table.** Columns: **Central
  bank | Policy rate | Last change | Next decision**. The Fed goes first,
  then whichever of the BoE, BoJ, ECB, SNB, Norges Bank, Riksbank, RBA, BoC
  and Banxico the window actually touches — eight to ten rows is the working
  range. Editions 54 through 86 have all run the same full 10-row table —
  every cell is now primary-sourced (Riksbank's "next decision" cell became
  temporarily unavailable again at edition 86 immediately after its 16 Dec
  hold, since the next review date was not re-sourced this edition — see
  Annex B convention: a row with an unavailable cell still gets printed, not
  dropped).
- **Charts: two fixed, a third only when earned — changed at edition 49.**
  The **sector-ETF performance chart always goes in Section 1**, and the
  **single-stock movers bar always goes in Section 2**. Neither may
  duplicate a table. A **third chart is allowed only when positioning or
  volatility is genuinely the day's dominant story** and goes in the section
  it belongs to. Editions 79 through 82 and 84 through 86 did not use one;
  edition 83 did (the CFTC positioning chart). **Fresh CFTC data existed at
  edition 86 (report date 14 Dec, released inside the window under the new
  twice-weekly schedule) but was judged two sessions stale and not the day's
  dominant story — no third chart.** The next CFTC-data opportunity (Wed 16
  Dec futures data) is due around 18 December 2026, likely edition 87's or
  88's window.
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
  through 86.
- Where sources disagree, use the more authoritative one **and** disclose
  the disagreement. AP's "How major US stock indexes fared" and the Reuters
  market wrap are normally the most reliable for index closes — but check
  they're actually indexed for the target date before relying on them. The
  AP-wire-via-aggregator-mirror pattern (krmg.com, lanacion.com.ar, wtop.com,
  etc.) worked directly again at edition 86, cross-checked against
  SPY/DIA/QQQ/IWM ETF tracking AND against arithmetic consistency with the
  prior edition's own published close — no disagreement found by any of the
  three checks.
- Watch for date confusion: aggregators routinely republish the prior
  session's data under the current date, and search-engine results can
  surface a different YEAR's coverage of what looks like the same calendar
  date. Always check a dated article's own claimed magnitude AND direction,
  and its stated YEAR, against the underlying price-history table or primary
  filing, not just its date.
- Run a dedicated verification pass on any figure two research passes
  disagree on, or any single surprising/highly-consequential finding, before
  publishing. Edition 86 applied this to the vendor-anchor-mismatch trap's
  recurrence on oil, gas, gold and silver (confirmed genuine via a
  cross-check against this report's own previously published figures, not
  assumed to be a fresh error) and to Oracle's RPO figure (cross-checked
  against the secondary estimate this report had already carried for three
  editions, which closely matched the newly-obtained primary figures,
  raising confidence in both).
- **Premarket is not the close, and the close is not the after-hours
  earnings reaction — and an after-hours reaction does not necessarily hold
  into the next regular session.** Oracle is itself the clearest multi-edition
  example on record: Monday's regular close ($98.60), Monday's muted AH
  reaction (+1.37%), Tuesday's much larger regular-session extension
  (+9.86%), and Wednesday's further extension (+3.79%) are four distinct,
  non-contradictory price points across three sessions — easy to conflate if
  not read carefully.
- **FX cross-vendor status and the CBOE feed's failure-pattern history are
  both tracked in ONE place each under Standing Facts above.**
- Cross-check every inline `[n]` reference against Annex C (and vice versa)
  programmatically once source counts climb past approx. 30 — **and
  regardless of count whenever any table cell cites more than one source, or
  whenever ANY bullet/prose sentence cites more than one source**. Edition 86
  landed 21/21 clean on its only `check_refs.py` invocation, with zero
  combined-sup-tag and zero `</td><sup` instances found by the dedicated
  greps either. Re-run `check_refs.py` after every fix, not just once at the
  end.
- Run `grep -c '~' briefing.html` before rendering (expect 0). **Edition 86
  caught one stray tilde** (inside a drafting-stage Annex A bullet quoting a
  literal backtick-styled character describing a shell check — the SAME
  failure shape as edition 85, see the dedicated Standing Facts entry) —
  caught and fixed before the first render. This now stands at 6 of the last
  31 editions needing a fix pass.
- **When a company's actual reported earnings figures are unobtainable via a
  name search or the company's own IR site, go STRAIGHT to a direct SEC
  EDGAR CIK-based 8-K lookup rather than treating it as a fallback of last
  resort.** Edition 86 used this again for Jabil (CIK 0000898293, found
  cleanly) and Rubrik (CIK 0001943896, confirmed no new 8-K).
- **When a Federal Register document keeps truncating on a single long
  fetch, retry as a paginated/ranged fetch of the API endpoint rather than
  the same long fetch again.** Not needed at editions 82 through 86.
- **A primary document (a court opinion, a central bank's own press release,
  an official calendar page) is directly fetchable far more often than this
  report used to assume — don't settle for "consistent secondary coverage"
  if a primary document is plausibly reachable.** Edition 86 reused this
  discipline twice more: Riksbank's own press release resolved the 16 Dec
  decision outcome directly (rather than relying on secondary previews), and
  ecb.europa.eu's own Governing Council calendar resolved the long-standing
  16-vs-17-Dec ECB timing ambiguity directly.
- **NEW at edition 78 — when trimming a CSS multi-column Annex block
  (`.cols2`/`.cols3`) for page budget, cut actual words/characters from the
  remaining entries, not just the count of entries.** **Reused again at
  edition 86**: several Annex A/B bullets were shortened in wording (not just
  reduced in count) to resolve a Method-note-alone phantom-stranding chain —
  see the dedicated Standing Facts entry.
- **NEW at edition 79 — before trimming a stranded Annex block any further,
  check first for bullets that merely restate a table Note cell or an inline
  prose sentence found elsewhere in the document; cut these outright rather
  than just shortening their wording.** Not needed in this specific form at
  edition 86 (the fix was wording trims across existing, non-duplicate
  bullets rather than cutting duplicates) — worth re-checking for duplication
  first anyway before assuming a wording trim is the only lever.
- **NEW at edition 80 — a "phantom stranding" (only a small trailing element
  falls to the next page despite ample visible white space remaining) is a
  DIFFERENT failure shape from a genuinely overflowing column block, and
  needs a correspondingly smaller fix.** Edition 86 reconfirms the edition-85
  finding that THIS specific sub-variant (Method note alone stranding)
  responds to ordinary Annex A/B wording trims, in contrast to edition 83's
  harder variant which needed a chart figsize shrink instead. Try the cheaper
  fix (wording trim) first; escalate to a chart/CSS change only if it fails.

## Known-hard-to-source (expect to mark unavailable, or use the workaround below)
- **VVIX, VIX9D, VIX6M, SKEW, MOVE index, CBOE daily put/call ratio:** try
  CBOE's own `cdn.cboe.com` (redirects to `cdn-api.cboe.com`) delayed-quotes
  JSON endpoint first, under the `quotes/` path with a leading underscore
  (e.g. `_VIX.json`). The feed's exact failure/access pattern keeps changing
  edition to edition — see the dedicated Standing Facts entry for the
  current (cookie-capture via raw `curl`, not WebFetch) behavior, clean for
  an ELEVENTH straight edition at 86, worked on the first attempt. **Edition
  86's own session (CBOE feed, Wednesday 16 Dec close):** VIX 23.77 -6.42%,
  VIX9D 23.25 -10.71%, VIX3M 24.51 -5.11%, VIX6M 25.09 -3.87%, VVIX 99.89
  -5.60%, SKEW 139.52 +2.87%. The term structure returned to clean, monotonic
  contango, resolving Tuesday's front-end kink; the feed's own
  `price_change_percent` field matched the hand-computed figure exactly on
  all six series, a THIRD straight clean match.
- **Dated GICS 11-sector tables / same-day sector performance:**
  Stockanalysis.com's ETF price-history pages return same-day closing price
  and % change for the SPDR Select Sector ETFs — the standing default.
  **Edition 86 fetched all 11 directly again** (9 of 11 closed higher, a
  sharp breadth improvement from Tuesday's 0 of 11): Technology (XLK) +2.99%
  led by a wide margin, followed by Comm. Services (XLC +0.73%), Financials
  (XLF +0.68%), Industrials (XLI +0.58%), Real Estate (XLRE +0.57%), Energy
  (XLE +0.40%), Health Care (XLV +0.26%) and Utilities (XLU +0.17%); Materials
  (XLB -0.13%), Cons. Staples (XLP -0.20%) and Cons. Discretionary (XLY
  -0.29%) were the three laggards, no driver found for any of the three.
- **NYSE/Nasdaq closing breadth:** not obtainable as an official statistics
  table. The "X of 11 sectors closed higher" sector-ETF read remains the
  best available breadth proxy (**9 of 11 at edition 86**, up sharply from 0
  of 11 at edition 85 — tying the best single-session improvement logged in
  this report's recent history).
- **Dealer gamma:** zerogex.io remains fully unusable at edition 86 (not
  re-queried in depth, consistent with prior editions' notes), extending its
  failure streak further. **Marketrebellion.com continued to publish dated
  reports at edition 86** (pre-market and mid-session, both explicitly
  timestamped) carrying 30-day IV for Oracle (approx. 63, continuing its
  post-earnings vol crush) and Anthropic (approx. 77-79, elevated call buying
  linked to lockup-expiry/index-inclusion speculation), among others
  (NVDA, CoreWeave, ServiceNow, Salesforce). Oracle's own call/put ratio
  differed between the pre-market (1.2:1) and mid-session (1.9:1) reports —
  disclosed as a discrepancy, not reconciled.
- **Official CME FedWatch probabilities:** NOT attempted at editions 82
  through 86 — still moot/dormant until the Jan 26-27 2027 FOMC meeting
  approaches (now approx. 5-6 weeks out). Resume active tracking (DeFi Rate
  as the standing primary read) once within approx. 2-3 weeks of that
  meeting.
- **Official CME/ICE/Comex settlement prices:** frequently unobtainable via
  direct fetch; not attempted at edition 86. **westmetall.com (LME copper) at
  edition 86**: cash $11,637.00/t (+1.10%), 3-month $11,700.00/t (+1.04%) —
  Tuesday's cash anchor matched edition 85's own published figure exactly, a
  clean anchor confirmation (no vendor-mismatch trap on this exchange-direct
  source, unlike the retail commodity aggregators this edition). LME
  warehouse stock levels for 16 Dec were not obtainable this edition (Annex B
  gap). No confirmed driver for the fresh move.
- **Official Treasury par yields:** RESOLVED at edition 81, confirmed clean
  for a SIXTH straight edition at 86 via home.treasury.gov's own daily
  par-yield-curve table (2yr 4.71%, 10yr 4.90%, 30yr 5.30% for 16 Dec, up
  4bp/6bp/6bp across the curve from Tuesday's 4.67%/4.84%/5.24% anchor, which
  matched exactly) — the standing first-class source ahead of FRED.
- **CFTC CoT:** publishes with the prior Tuesday's data under the OLD weekly
  cadence — **this changed at edition 86: the CFTC now publishes
  TWICE weekly** (Monday data the following Wednesday, Wednesday data the
  following Friday), confirmed via CFTC press release 9336-26. CFTC's
  standard web page remains Cloudflare-challenge-blocked; CFTC's own public
  Socrata API (publicreporting.cftc.gov, dataset `gpe5-46if`) remains the
  reliable default workaround. **Edition 86 found the inaugural semiweekly
  report (report date 14 Dec 2026, a Monday)**: ES open interest 2,520,000
  (approx., +16.9% vs. 8 Dec), asset-mgr net long approx. 899,875 (down from
  929,881), leveraged funds net short approx. 158,377 (covered from 228,878);
  NQ OI approx. 306,000 (+4.3%), asset-mgr net long approx. 78,860 (down from
  81,644), lev-funds net short approx. 3,173 (up slightly from 830); RTY OI
  approx. 522,000 (+17.0%), asset-mgr net long approx. 8,514 (down sharply
  from 14,542), lev-funds net short approx. 26,564 (down slightly from
  30,029) — OI jumps read with caution as partly a December quarterly-roll
  effect ahead of Friday 18 Dec's triple witching. Next report (covering
  Wednesday 16 Dec futures data) due Friday 18 December 2026.
- **GBP/USD, EUR/USD, USD/JPY, DXY cross-vendor status — see the dedicated
  Standing Facts entry.** Edition 86: DXY 106.303 (+0.87%), EUR/USD 1.0667
  (-0.89%), GBP/USD 1.2757 (-0.67%), USD/JPY 162.23 (+0.26%), all
  Investing.com, used as primary via the internal-DXY-consistency diagnostic
  (Yahoo's own set again contradicted its own DXY read) — Yahoo now the
  outlier in 10 of the last 12 tracked editions.
- **Gold/silver clean close on a non-event day:** USAGOLD remains a confirmed
  permanent standing gap, not attempted since edition 39. **Edition 86 found
  the vendor-retroactive-revision trap recurring on gold and silver again
  (4th of the last 5 tracked editions affected)** — see the dedicated
  Standing Facts entry for the full account, including the new confirmation
  that this time the trap also lightly touched oil (a small approx. 0.2%
  WTI mismatch) while sparing Brent, LME copper and Treasury par yields.
- **China CPI/PPI (monthly), China Q3 GDP, US GDP/PCE/import-export
  prices/industrial production, University of Michigan consumer sentiment,
  China's October PMI, the November 2026 Philadelphia Fed survey, Q3 2026
  GDP second estimate + corporate profits, October 2026 durable goods
  orders, the 25 Nov 2026 Beige Book, the November 2026 Richmond Fed
  Manufacturing Index, the November 2026 ISM Manufacturing PMI, the November
  2026 ISM Services PMI, October 2026 factory orders, November 2026 CPI, and
  now November 2026 retail sales (resolved at edition 86):** all closed
  threads — see Standing Facts above. **November 2026 industrial production
  was scheduled on the Fed's own calendar for 16 Dec but its actual print
  could not be located this edition — a genuine Annex B gap, open for
  edition 87.** November PPI resolved at edition 85. Jobless claims (week
  ended 12 Dec) are due 17 Dec 2026, likely inside edition 87's window.
- **Henry Hub natural gas:** the front-month contract remains **NGF7
  (January)**, confirmed still front-month at edition 86 — no roll yet (next
  roll not due until approx. 29 December 2026). **Edition 86: $3.923
  (+1.32%, rebased to this report's own published Tuesday figure after a
  vendor mismatch) — still no driver found, now a 5th+ straight driverless
  session.**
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
  34, updated with fresh data at editions 78, 83 and now 86 (report date 14
  Dec 2026, the inaugural twice-weekly report) — see the dedicated Standing
  Facts and Section-above entries for the full breakdown.
- **Named-desk confirmation of individual index-fund passive-flow figures**
  tends to come from independent research Substacks/blogs rather than a
  sell-side desk by name — treat as citable but note it's not a
  bulge-bracket named source.
- **Analyst price targets on NVDA/AMD/AVGO:** the dry spell fully closed out
  as of edition 84 (fresh actions found on all three names). Revert to
  ordinary per-edition analyst-action tracking; no new dated action was
  found on any of the three at edition 86.
- **Single-aggregator-only movers lists need individual verification.**
  Edition 86 continued this discipline, individually re-verifying each
  tracked ticker via stockanalysis.com history tables and SEC EDGAR
  CIK-based lookups; no ticker-price near-miss collision found this edition
  (closest pair: JBL $287.42 vs. CIEN $279.42, approx. 2.8% apart).
- **The DOL's weekly initial-jobless-claims release document — a direct
  fetch SUCCEEDED at edition 82**, breaking a long HTTP-403 failure streak.
  **Not re-tested at editions 83 through 86** (no new weekly claims release
  fell inside any of their windows — the week-ended-12-Dec figure is due
  Thursday 17 Dec 2026, very likely edition 87's window). Try the direct DOL
  path first at edition 87, keeping Trading Economics and investinglive.com
  ready as the fallback in case the 403 recurs.
- **federalregister.gov's direct search interface remains blocked**
  (first logged at edition 48). **The Federal Register's own developer API
  (`federalregister.gov/api/v1`) remains the clearly-established first
  approach whenever the search UI is blocked.** Not needed again at editions
  82 through 86.
- **SEC EDGAR's `cgi-bin/browse-edgar` company-search page (filtered by CIK
  and form type 8-K) is a highly reliable, fast way to confirm both WHETHER
  a company has reported on a given date and to find the accession number
  for the underlying exhibit — though a NAME search can still miss a filing
  a CIK search would find, or worse, return a different (legacy/inactive)
  entity's CIK entirely.** **Edition 86 used it again for Jabil (CIK
  0000898293, found cleanly via an atom-feed company search, 8-K/Ex-99.1
  filed same morning as the earnings release) and for Rubrik (CIK
  0001943896, confirmed still no new 8-K since 30 Nov — now a 10th straight
  unexplained session).**
- **ECB's current policy rate: SETTLED since edition 55**, re-confirmed again
  at edition 75's December monthly audit. The Council's own next-meeting date
  is SETTLED at 16-17 December 2026; **the decision/press-conference day
  within that range is now RESOLVED at edition 86 as day 2 (17 Dec)**,
  confirmed directly via ecb.europa.eu's own Governing Council calendar. The
  exact time (13:45/14:30 CET per secondary sources) remains unconfirmed on
  the ECB's own calendar page.
- **NFIB Small Business Optimism Index:** nfib.com returned HTTP 403 at
  edition 62; Trading Economics worked as a fallback, carrying the October
  reading (97.8). Not re-attempted since (no new monthly release inside any
  recent window).
- **Banxico's next policy-decision date — RESOLVED at edition 82.** Next
  decision: **Thursday 17 December 2026, 13:00 Mexico City time** — now the
  day immediately after edition 86's own cutoff; still LIVE until that
  meeting happens.
- **Riksbank's exact December decision date — RESOLVED at edition 80; the
  OUTCOME itself is now also RESOLVED at edition 86: HELD at 2.00%** (see the
  dedicated Standing Facts entry for the full account). **The Riksbank's
  NEXT scheduled policy review date was NOT sourced at edition 86 — open for
  edition 87: find a primary date** (the Bank's meetings run roughly every 6
  weeks, which would suggest early-to-mid February 2027 as an unconfirmed
  inference only).
- **A primary Supreme Court slip opinion is directly fetchable when a case
  name and docket number are known: `supremecourt.gov/opinions/<term>pdf/
  <docket>_<hash>.pdf`, readable via `pdftotext`.** Technique proven at
  edition 81; not needed again through edition 86, but kept in mind for any
  future legal/regulatory thread where a specific case is identifiable.
- **An official body's own calendar/schedule page, fetched directly, can
  resolve a long-unconfirmed date thread.** Proven repeatedly (SCOTUS at 81,
  Banxico and the Lutnick format at 82). **Edition 86 reused this twice
  more**: Riksbank's own press release resolved the 16 Dec decision outcome
  directly; ecb.europa.eu's own Governing Council calendar resolved the
  16-vs-17-Dec ECB timing ambiguity directly. **Standing guidance reinforced
  again: when a long-unresolved date or format question involves an
  official body with its own published calendar or schedule page, try
  fetching that page directly before continuing to rely on secondary
  aggregators indefinitely.**
- **Oracle's own investor-relations press releases, hosted on q4cdn.com and
  linked from the JS-rendered investor.oracle.com landing page, ARE directly
  fetchable once the underlying PDF/exhibit URL is located — the landing
  page itself being unreachable via direct fetch does not mean the
  underlying document is.** New technique proven at edition 86, closing a
  three-straight-edition open thread (Oracle's RPO sequential figure). When a
  company's own IR landing page is JS-rendered and blocks a direct fetch,
  look for the underlying document's direct URL (often on a `*cdn.com` or
  similar asset host) via search or by following links from a secondary
  article that cites the same release, rather than concluding the primary
  source is simply unreachable.

## Production notes (technical)
- Charts: matplotlib → PNG, referenced from HTML. **Figsize should scale to
  the chart's category count, not use one fixed size for everything.** Use
  `(9.8, 1.55)` as the baseline for an 11-category sector-ETF-proxy panel,
  but **default to `(9.8, 1.75)` for any 11-category sector panel going
  forward**, per the theory (confirmed across many editions since 83) that
  the trigger is category count, not value clustering. **Default to
  pad_frac=0.30** for the sector-ETF panel regardless of height. For a
  movers chart with a double-digit-percent outlier, continue trying
  pad_frac in the 0.22-0.30 range from the start — **edition 86 used 0.22**
  for its 10-category movers chart (JBL +20.99% the largest mover, approx.
  1.53x ratio to the second-largest, CIEN +13.68%), rendering cleanly on the
  first attempt. **Always render and visually inspect (via the Read tool)
  the actual PNG at or near full resolution before embedding it** — edition
  86's two charts both rendered clean on the first attempt with no label
  overlap, BUT the movers chart's first draft baked an incorrect citation
  number into its x-axis label ([6] instead of the correct shared
  single-stock-source number [2]) — caught on visual inspection against the
  final Annex C numbering, not by `check_refs.py` (which cannot see inside a
  PNG), and fixed by editing the chart-generation script and regenerating
  before the final render. **New standing lesson: visually check a chart's
  baked-in citation number against the FINAL Annex C list specifically, not
  just check the chart for label-overlap/rendering issues** — the two are
  different checks and a chart can pass one while failing the other.
- **Capped-outlier label-overlap fix (from edition 45):** shorten the
  per-bar suffix to a single trailing asterisk and add one footnote to the
  chart's x-axis label instead. No edition since 45 has actually needed
  outlier capping, including edition 86's approx. 1.53x ratio.
- **A grouped (two-series) horizontal bar chart — needed for the CFTC
  Asset-Manager-vs-Leveraged-Funds positioning chart — requires custom chart
  code.** Built at editions 44, 49, 54, 65, 78, 83; **not needed at editions
  84, 85 or 86** (fresh CoT data existed at edition 86 but was not the day's
  dominant story — see the dedicated Standing Facts entry on the CFTC's new
  twice-weekly cadence). A figure-level legend (`fig.legend(...,
  loc="lower center", bbox_to_anchor=(0.5, 0.0))` combined with
  `fig.tight_layout(rect=(0, 0.12, 1, 1))`) remains the pattern to reuse next
  time a fresh CoT report becomes the dominant story — next opportunity
  (Wed 16 Dec futures data) is due around 18 December 2026.
- PDF: HTML → Chromium print-to-PDF via Playwright. Launch Chromium with an
  explicit `executablePath` and `--no-sandbox`. Do not run `playwright
  install`.
- Set margins in **exactly one place** — either the CSS `@page` block or the
  Playwright `page.pdf()` margin option, never both. Edition 86 used the
  established `page.pdf()`-only pattern again with no issue.
- **At most ONE forced `page-break-before` in the whole document:
  immediately before Annex A — and on a spillover edition, none at all.**
  **Edition 86 was a spillover edition** (sections 1-6 ran past page 3 and
  into page 4) — the forced `pagebreak` div was deleted and the document
  re-rendered, but that alone produced a Method-note-alone phantom-stranding
  case on page 5; trimming Annex A/B wording (not a further CSS or structural
  change) resolved it on the third render. **Checklist reminder: run `grep
  -c 'class="pagebreak"'` right after drafting, before the first render** —
  the count should be 1 (non-spillover) or 0 (spillover).
- **MAJOR LESSON from edition 60, reinforced repeatedly since: a CSS
  multi-column block can strand ANY of Annex A, B or C, the specific culprit
  varies edition to edition, and the highest-leverage fix also varies.**
  Edition 86's culprit was the Method note alone (a tiny trailing element),
  the SAME shape as edition 85 — and the SAME fix worked again (trimming
  Annex A/B wording), reinforcing that this particular sub-variant responds
  to ordinary content trims more readily than edition 83's harder variant
  (which needed a chart figsize shrink). `column-fill`'s default (`balance`)
  remains the right choice; the `auto` experiment from edition 60 remains
  reverted.
- **Every table's header row goes in `<thead>`, so a table that runs onto a
  second page repeats its header there.** The stylesheet carries
  `table thead { display:table-header-group; }` and `table tr
  { break-inside:avoid; }`.
- **A markup-correctness trap, logged at edition 47: nest every
  `<sup class="ref">` tag inside a `<td>...</td>` pair, never as a sibling of
  one inside a `<tr>`.** Editions 55 through 86 all ran the proactive grep
  and found zero instances, a THIRTY-SECOND consecutive clean sweep.
- **A DIFFERENT, newly-caught markup trap at edition 81: never combine two
  citation numbers inside one `<sup class="ref">` tag.** `check_refs.py`'s
  regex only matches one bracketed number per tag, so a combined tag
  silently fails to register either citation as "used." Clean again at
  edition 86 (a THIRD straight clean edition after edition 83's severe
  recurrence) — keep running the dedicated grep unconditionally every
  edition regardless of recent streak length.
- Always verify the render: `pdftoppm -png -r 100` (or similar) and actually
  read the page images before delivering. **Edition 86 needed THREE renders
  to converge**: the first (forced pagebreak still present) came back at 5
  pages with sections 1-6 spilling onto page 4 and the annex pushed to page
  5; deleting the pagebreak div produced a second 5-page render with only
  the Method note stranded alone on page 5 despite ample white space on page
  4; trimming Annex A/B wording (not cutting duplicate content — none was
  found this time — just shortening existing, non-duplicate bullets)
  converged to 4 pages on the third render. A confirmatory fourth re-render
  followed after fixing chart1's incorrect baked-in citation number ([6] →
  [2]), which did not change the page count. Final source count 21/21 clean,
  zero stray tildes after one fix (an Annex A bullet quoting a literal
  tilde-containing code span), zero combined-sup-tag and zero `</td><sup`
  instances. Recent render-count history: 83 approx. 11-14 renders (record,
  phantom-stranding + combined-sup-tag fix); 84 one render; 85 two renders
  (spillover + a lighter phantom-stranding fix via Annex A bullet cuts); 86
  three renders (spillover + the same lighter phantom-stranding shape as 85,
  fixed via wording trims rather than bullet cuts) plus one confirmatory
  re-render for a chart-citation fix.

### Working settings (current baseline — retightened at edition 39 under
genuine evidence of overflow; confirmed stable across many editions'
genuinely different content volumes. Treat as the durable default; the lever
to pull on a high-volume or overflowing day is first checking for duplicated
content across sections, then merging/trimming redundant content, then
considering a citation-count-AND-wording reduction or cutting a third chart
entirely — not loosening the CSS further.)
- Letter size. Body **8.0pt** / line-height **1.20**, serif; `p`
  margin-bottom **2.4px** (matching the template baseline; editions 82
  through 86 all used this unchanged — content/annex/chart fixes, not CSS
  tightening, resolved the page count every time).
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
  reused at editions 77-86: when many central-bank decisions cluster in
  the forward calendar, consolidate them into one Section 6 row rather than
  repeating Section 3's per-bank detail.** An optional "Commodities &amp; FX
  levels" table (combined commodities/FX/Treasuries, 10-17 rows) is the
  standing default primary table for Section 4. **Edition 86 used 12 rows**
  (WTI, Brent, Henry Hub, gold, silver, LME copper cash and 3-month, DXY,
  EUR/USD, GBP/USD, USD/JPY, combined Treasury row).
- **Edition 86 needed three renders to converge** — a spillover case
  compounded by the Method-note-alone phantom-stranding sub-variant, resolved
  via Annex A/B wording trims (a drafting-discipline fix) rather than a
  chart-size or CSS-baseline change, reinforcing yet again that page pressure
  tracks how the draft was written more than how much news there was to
  cover (this was, by research volume, one of the busier recent editions:
  a central-bank decision, a G20 dinner readout, a resolved 3-edition-old
  open thread, a new earnings-driven mover, and a 9-of-11-sector breadth
  swing, all on top of the standing Rubrik/RH/Birkenstock threads). Resist
  the temptation to tighten the CSS baseline further in response to any
  single edition's render count or page shape.

**Chart selection guidance.** Placement is not editorial for the first two
charts:

- **Sector-ETF performance chart → Section 1 (Market recap), every
  edition.** Same-day closes by default. **Edition 86 used a single-day
  bar**: 9 of 11 sectors higher (up sharply from Tuesday's 0 of 11, tying the
  best single-session breadth improvement on record), Technology (+2.99%)
  led by a wide margin, Materials (-0.13%), Cons. Staples (-0.20%) and Cons.
  Discretionary (-0.29%) the three laggards. Used the default taller 1.75in
  figsize from the start and rendered cleanly.
- **Single-stock movers bar → Section 2 (Equities), every edition.**
  **Edition 86 used 10 categories** (JBL, CIEN, AMD, SMCI, DELL, RBRK, BIRK,
  RH, HPE, ORCL) — spanning Jabil's primary-confirmed beat-and-raise, the
  broad AI/cloud/hardware complex's uncatalyzed rebound (CIEN, AMD, SMCI,
  DELL, HPE), Rubrik's 10th unexplained session, Birkenstock's continuing
  dispute, RH's first up session after its guidance-cut slide, and Oracle's
  continued post-earnings extension; NVDA, AVGO and COST were covered in
  prose/table but not the chart itself, consistent with the 10-category
  convention.
- **A third chart only when positioning or volatility is genuinely the
  day's dominant story**, never to fill a page:
  - Fresh CFTC CoT data → the ES/NQ/RTY asset-manager-vs-leveraged-funds
    positioning chart, in **Section 5**. Built at editions 24, 34, 39, 44,
    49, 54, 65, 78, 83. **Not needed at editions 84, 85 or 86** — edition 86
    specifically had fresh data (the inaugural twice-weekly report, 14 Dec
    data) but judged it two sessions stale and not the day's dominant story.
    The next opportunity (16 Dec futures data, due around 18 Dec 2026) is
    likely edition 87's or 88's window.
  - A single dominant earnings print with a clean, well-sourced
    implied-vs-realized-move story → a three-bar implied/historical-average/
    realized move chart in **Section 2**. Not used at editions 55 through
    86 — no edition in this stretch has sourced clean implied-vs-realized
    data for a single dominant earnings print.
  - A holiday/preview edition with no fresher data → VIX futures term
    structure with event annotations, in **Section 5**. Not used at
    editions 55 through 86 — edition 86's own sharp VIX-complex decline
    (resolving Tuesday's front-end kink into clean contango) was judged
    better served in prose alongside the session's clearly dominant
    broad-rally/Jabil/Riksbank/G20-dinner storylines.

**Edition 87 (expected to cover whichever NYSE session(s) the next trigger's
window reaches — most likely Thursday 17 December 2026's session, in which
the BoE, Norges Bank, Banxico and ECB (day 2) all decide, Commerce Secretary
Lutnick testifies publicly before the Senate Banking Committee, and weekly
jobless claims plus several other data releases land, all in a single
session).** Edition 86 saw a sharp risk-on reversal (9 of 11 sectors higher,
up from 0 of 11) led by a broad, largely uncatalyzed AI/cloud/hardware
rebound, with Jabil's primary-confirmed beat-and-raise the one clean
company-specific driver; Oracle's RPO thread closed after three editions;
Riksbank held and dialed back its tightening bias; the ECB's decision-timing
ambiguity resolved to 17 Dec; the Trump-Xi G20 dinner produced a partial,
one-sided readout with no truce-extension confirmation; Rubrik's unexplained
streak reached a 10th session; RH snapped a three-session slide; the
vendor-anchor-mismatch trap recurred a 4th time, newly (if lightly) touching
oil; and the CFTC announced a structural move to twice-weekly CoT
publication. Verify directly rather than assuming:
- **The BoE, Norges Bank, Banxico and ECB's actual Thursday 17 Dec
  decisions** — get the real outcomes, not the carried-forward rates (4.00%,
  4.50%, 6.25%, and 2.50%/2.65%/2.90% respectively).
- **The BoJ's Friday 18 Dec decision** (day 2 of its 17-18 Dec meeting) —
  likely just outside or just inside edition 87's window depending on
  trigger timing; a Reuters poll of 70 economists unanimously expected a
  25bp hike to 1.50% as of edition 86's research, but this is secondary and
  unconfirmed.
- **The substance of Lutnick's 17 Dec Senate Banking Committee testimony** —
  confirmed scheduled, public/open format; get the actual content and any
  market reaction in Nvidia-linked names.
- **Whether the Trump-Xi G20 dinner produces any further US government
  readout or a confirmed truce-extension action** — still pending as of
  edition 86's cutoff.
- **The Riksbank's board vote split** (minutes due 22 Dec, likely still
  outside edition 87's window) and **its next scheduled policy-review date**
  (not sourced at edition 86 — find a primary date rather than inferring one
  from the usual approx. 6-week cadence).
- **Weekly initial jobless claims (week ended 12 Dec)**, due 17 Dec 2026 —
  try the direct dol.gov path first.
- **November 2026 industrial production's actual print** — scheduled 16 Dec
  on the Fed's calendar but not located at edition 86.
- **Whether Wednesday's RH bounce (+4.66%) extends, reverses, or was a
  one-day relief move within the broader rally** — no new price target or
  company-specific news was found at edition 86.
- **Rubrik's now-10-straight-session unexplained streak** — keep checking
  EDGAR directly (CIK 0001943896) each edition.
- **Whether Costco's and Ciena's continuing drift (Ciena's own Wednesday
  surge included) finally acquires a driver.**
- **Birkenstock's analyst-action attribution** — UBS remains the
  better-corroborated tilt but is not a firm close.
- **The vendor-anchor-mismatch trap's extent** — retest whether exchange-direct/
  official sources (LME copper, Treasury par yields) continue to stay immune
  while retail aggregators (Investing.com, Yahoo) keep getting hit.
- **The next CFTC CoT report** (Wed 16 Dec futures data, due Friday 18 Dec
  2026 under the new twice-weekly cadence) — likely just outside edition 87's
  window, watch for edition 88.

Dates to hold on to (edition-to-session mapping: 84 published Tue 15 Dec,
covering Mon 14 Dec; 85 published Wed 16 Dec, covering Tue 15 Dec; 86
published Thu 17 Dec, covering Wed 16 Dec — all single-session windows).
US government funding: RESOLVED (CR to 19 Mar 2027, signed 12 Dec 2026 — no
tracking needed until that date approaches). G20 Trump-Xi dinner occurred 15
Dec 2026 evening, partial readout only, truce-extension status pending; BoE,
Norges Bank, Banxico and ECB (day 2) all decide 17 Dec 2026; Lutnick's
hearing 17 Dec 2026; BoJ decides (day 2) 18 Dec 2026; NYSE early close
(1:00pm ET) 24 Dec 2026; SNB's next assessment 18 Mar 2027; next CFTC CoT
report due 18 Dec 2026 (covering 16 Dec data, the first under the new
twice-weekly cadence); Christmas (NYSE closed) 25 Dec 2026, now 8 days out;
USTR hearing-request deadline 5 Jan 2027; next FOMC meeting 26-27 Jan 2027;
next BoC meeting 27 Jan 2027; USTR excess-capacity ITC hearing 25 Jan 2027;
next RBA meeting 8-9 Feb 2027; Riksbank's next review date not yet sourced
(unconfirmed inference: early-to-mid Feb 2027).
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

**The spec carried into edition 86 was well over the 100,000-byte threshold
(199,161 bytes) — this run (producing edition 86's own carried-forward spec)
condenses the log again.** This run folds edition 84 into the mega-block
(now "Editions 1-84"); edition 85's own full-detail entry is condensed down
to a medium paragraph; edition 86 is added in full detail. There is no
maximum size; condensing is housekeeping done by the run itself, not a check
to pass.

**Editions 1–84 (condensed):** established the format (edition 1 baseline;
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
reused again at 77-86). 25/25 sources clean after reducing from 31; zero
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
Intel +4.23%, Applied Materials +3.88%). MongoDB's and NetApp's Q3/Q2 FY2027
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
harder failure mode. The VIX complex ticked up modestly (+0.44% to 18.46).
No third chart. Only ONE render to converge. 25/25 sources clean; zero
stray tildes; zero `</td><sup` instances. Edition 78 (Mon 7 Dec, covering Fri 4 Dec plus the
trade-free weekend): a genuinely confusing November jobs report (payrolls
-6,000, the first decline since July, against a +90,000 consensus, paired
with an improving 4.0% unemployment rate) left Fed hike odds FIRMING to
approx. 97% despite the weak headline; cap-weighted indices fell (S&amp;P
-1.5%, Nasdaq -2.4%, Dow -0.8%, Russell -0.2%) while the broader
equal-weighted market rose, the decline concentrated in a chip-sector
selloff tied to an unconfirmed Semafor report that Nvidia might miss its
10-Q deadline (NVDA -7.81%, AMD -8.01%, AVGO -7.82%) &mdash; later confirmed
genuinely true at edition 79 via a Form 12b-25 notice. Dell's eight-session
unexplained rally finally broke (-5.59%); Rubrik added +3.29%; Salesforce
extended its post-earnings slide a fourth session (-1.45%). Breadth
narrowed to 5 of 11 sector ETFs higher. Commodities: rare 3-way WTI/Brent
vendor agreement; gold hit a clean snapshot-vs-close trap; silver and all
three major FX pairs showed fresh vendor gaps. VIX complex spiked +17.39% to
21.67, flipping into a front-end kink; the CFTC positioning chart was built
for the first time since 24 Nov. Needed FOUR renders to converge. 29/29
sources clean; zero stray tildes; zero `</td><sup` instances. Edition
79 (Tue 8 Dec, covering Mon 7 Dec, single-session window): Tesla's 8-K
confirmed Tesla and SpaceX terminated merger talks over a valuation
disagreement (TSLA -10.36% to $368.12), the session's dominant story. The
Nvidia-linked chip selloff, tied to Friday's unconfirmed Semafor report,
EXTENDED rather than reversed and the underlying premise was itself
confirmed via a Form 12b-25 notice (Micron -6.73%, NVDA -5.72%, AMD -4.98%);
breadth collapsed to 1 of 11 sectors higher. A page-1 correction fixed
edition 78's wrong claim that Huang's House testimony transcript was still
unreleased. US government funding hit a genuine escalation: the Senate
pulled a planned procedural vote roughly 30 minutes before it was
scheduled. S&amp;P -1.0% to 7,222.54, Nasdaq -1.5% to 23,826.04, Dow -0.7%
to 50,420.61, Russell -1.7% to 2,725.26. Needed FOUR renders to converge.
24/24 sources clean after one citation merge; one stray tilde caught and
fixed; zero `</td><sup` instances. Edition 80 (Wed 9
Dec, covering Tue 8 Dec, single-session window): equities bounced back from
Monday's selloff on narrow breadth (4 of 11 sectors), led by a genuine,
sourced cybersecurity catalyst (SailPoint's Q3 FY27 beat plus a Mizuho
sector price-target round lifted Fortinet +9.60%, Cloudflare +3.78%, Palo
Alto +3.51%, SailPoint itself +11.12%); Synopsys posted a record Q4/FY2026
beat-and-raise. S&amp;P +0.5% to 7,257.08, Nasdaq +0.8% to 24,026.10, Dow
+0.6% to 50,738.80, Russell 2000 -0.3% to 2,716.49. The RBA's 7-8 Dec
decision confirmed the expected hold at 4.85%; Riksbank's date conflict
resolved (meets 15 Dec, announces 16 Dec). A significant, not-yet-primary-
confirmed tariff development surfaced: secondary coverage suggested the
Supreme Court struck down the IEEPA tariffs entirely in February 2026 (later
primary-resolved at edition 81). Needed TWO renders to converge. 26/26
sources clean; zero stray tildes; zero `</td><sup` instances. Edition 81
(Thu 10 Dec, covering Wed 9 Dec, single-session window): the Fed hiked 25bp
to 4.00%-4.25% (12-0), its second 2026 hike, with a hawkish-leaning updated
dot plot; the Bank of Canada also surprised with its own 25bp hike to
2.75%. The S&amp;P 500 fell as much as 1.4% intraday before round-tripping
to close essentially flat: S&amp;P 7,258.07 (+0.99pt), Nasdaq 24,063.38
(+37.28), Dow 50,735.17 (-3.63), Russell 2,734.85 (+18.36); breadth improved
to 5 of 11. Broadcom's record FQ4 beat-and-raise and Synopsys's extension
were clean positive reactions; Nvidia's 10-Q was finally filed, alongside
an 8-K disclosing Jensen Huang's compensation fallout. Dell (+3.51%) and
Rubrik (-8.53%) extended unexplained streaks to a sixth and fifth session.
This report's longest-running open thread closed: the Supreme Court's own
slip opinion confirmed a 6-3 ruling (20 Feb 2026) that IEEPA does not
authorize tariffs; the USTR China notice's full text was recovered via a
paginated Federal Register fetch. VIX closed 20.73 (-5.04%) in normal
contango for the first time this stretch; no third chart. Needed only ONE
substantive render to converge, plus two confirmatory re-renders. 25/25
sources clean after fixing a combined-sup-tag markup trap (nine instances);
zero stray tildes on the first draft; zero `</td><sup` instances. Edition 82
(Fri 11 Dec, covering Thu 10 Dec): a uniform risk-off session (0 of 11
sectors higher, the worst breadth reading on record) as markets digested
the Dec 9 Fed hike alongside firm November CPI and a fresh Nvidia
governance shock (Huang's House Intelligence briefing, NVDA -5.46%); Dell
and Rubrik extended unexplained streaks to a seventh and sixth session; a
new Costco/Ciena/RH/Birkenstock "beat-but-fell" cluster emerged; Banxico's
next-decision date and Lutnick's hearing format both resolved via primary
calendar/schedule pages; gold and Henry Hub hit a new vendor-retroactive-
revision complication; EUR/USD and GBP/USD both flipped sign between
vendors simultaneously, resolved via a new internal-DXY-consistency
diagnostic; VIX spiked to 26.23 in backwardation; two renders to converge,
21/21 sources clean. Edition 83 (Mon 14 Dec, covering Fri 11 Dec, a
weekend-spanning window with one NYSE session): a narrow, tech-led bounce
(6 of 11 sectors higher) as US government funding resolved (CR passed
82-14, signed 12 Dec) and oil crashed on a bearish IEA surplus revision; RH
collapsed 22.61% to $64.46 on a guidance cut, Dell fell 8.85% on a
secondary-sourced Nvidia ownership-shift report (read-across to HPE,
Supermicro), Rubrik's unexplained streak reached a seventh session,
Birkenstock's Friday analyst action was first disputed (UBS vs. Williams
Trading), the NVDA/AMD/AVGO dry spell broke for two of three names, and a
fresh CFTC CoT report landed. Needed approx. 11-14 renders to converge — a
record, driven by a severe combined-sup-tag recurrence and a stubborn
Method-note phantom-stranding resolved only by shrinking chart3's figsize;
16/16 sources clean. Edition 84 (Tue 15 Dec, covering Mon 14 Dec): a
risk-off Monday ahead of Oracle's report (only 2 of 11 sectors higher;
S&amp;P 6,984.58 -1.15%, Dow 48,499.55 -1.01%, Nasdaq Composite 23,308.75
-1.18%, Russell 2000 2,620.58 -0.97%); Oracle's Q2 FY2027 report (revenue
$22.089bn +38%, cloud $14.328bn +80%, OCI $10.037bn +146%) was the
session's dominant event but drew only a muted AH reaction (+1.37%); RH's
guidance-cut collapse extended a second session (-9.91%) on a wider
downgrade cascade; the NVDA/AMD/AVGO analyst dry spell closed out
completely; Rubrik's unexplained streak reached an EIGHTH straight session;
Birkenstock's disputed analyst action got MORE complicated (a UBS
$27-from-$73 report surfaced alongside the earlier Williams Trading
$27-from-$39 attribution); a Yahoo live-blog's attributed Fed-speaker quote
(Musalem) could not be corroborated and was dropped; NYSE's Christmas Eve
half-day was primary-confirmed as Thursday 24 Dec (not Wednesday); the
ECB's and Norges Bank's last-change dates were primary-sourced for the
first time; VIX rose to 24.61 (+5.85%), a ninth straight clean CBOE read.
Converged in ONE render; 27/27 sources clean, zero stray tildes, zero
combined-sup-tag or `</td><sup` instances.

**Edition 85 (condensed)** — Wednesday 16 December 2026, covering Tuesday 15
December 2026's full session (single-session window). No monthly audit due.
A uniformly risk-off session despite Oracle's blowout earnings: 0 of 11
sector ETFs closed higher, tying this report's worst-ever breadth reading
(S&amp;P 6,893.46 -1.30%, Dow 47,713.51 -1.62%, Nasdaq Composite 23,106.43
-0.87%, Russell 2000 2,586.94 -1.28%, all cross-checked arithmetically and
via ETF proxies even though the usual AP wire could not be located indexed
for the date). Oracle's Q2 FY2027 report extended sharply into Tuesday's
regular session rather than fading, closing +9.86% at $108.32 — the
session's one unambiguous bright spot; its RPO sequential figure remained
secondary-sourced only for a third straight edition (later resolved at
edition 86). November 2026 PPI cooled on the month but held elevated y/y
(headline -0.1% m/m/+5.7% y/y, core +0.4% m/m/+4.9% y/y), with no sourced
consensus found. The Trump-Xi G20 dinner occurred Tuesday evening with no
readout by cutoff (later partially resolved at edition 86). Nvidia fell a
second straight session (-3.56%) with no driver while AMD and Broadcom
rebounded; Rubrik rose +7.26% with no driver, extending its unexplained
streak to a ninth session; RH's slide decelerated sharply (-2.91% vs.
Monday's -9.91%); Birkenstock's disputed analyst action tilted toward UBS
without fully closing. A proactive Fed-speaker-quote check found nothing to
publish. Commodities/FX saw a broader vendor-anchor-mismatch instance
(gold, silver and, for the first time, oil's own vendor rows all modestly
off from this report's own published figures), while LME copper and
Treasury par yields stayed clean — a hypothesis for edition 86 to retest
(reinforced there). VIX rose a second session (+3.21% to 25.40, a tenth
straight clean CBOE read) with a mild front-end kink; no third chart.
Converged in TWO renders — a spillover case plus a Method-note phantom-
stranding fix resolved by cutting twelve duplicate Annex A bullets down to
two. 28/28 sources clean; one stray tilde caught and fixed (a drafting-stage
bullet quoting a shell command literally); zero combined-sup-tag or
`</td><sup` instances.

**Edition 86 (most recent — full detail)** — Thursday 17 December 2026,
covering Wednesday 16 December 2026's full session (research window Tue 15
Dec 2026 20:00 ET through Wed 16 Dec 2026 20:21 ET — a single-session
window). No monthly audit due (next falls on the first edition covering a
session on or after 1 January 2027).

**A sharp, broad risk-on reversal: 9 of 11 sector ETFs closed higher**, up
from Tuesday's 0 of 11 (tying this report's best single-session breadth
improvement on record). S&amp;P 500 6,974.08 (+80.62, +1.2%), Dow 47,916.42
(+202.91, +0.4%), Nasdaq Composite 23,448.50 (+342.07, +1.5%), Russell 2000
2,606.77 (+21.22, +0.8%) — all four cross-checked against edition 85's own
published Tuesday closes by point-change arithmetic (exact match) and via
SPY/DIA/QQQ/IWM ETF-proxy triangulation; sourced to AP's wire via a
syndicated mirror (lanacion.com.ar), confirmed dated to 16 Dec 2026. AP's
own wire called it the Nasdaq's best day since the day after Thanksgiving,
specifically named Nvidia and Micron among the day's leading AI-related
gainers, and noted airlines fell as oil rose and Treasury yields climbed.
Technology (XLK +2.99%) led sector gains by a wide margin, followed by
Communication Services, Financials, Industrials, Real Estate, Energy, Health
Care and Utilities; Materials, Consumer Staples and Consumer Discretionary
were the three (modest) laggards with no driver found for any.

**Jabil's (JBL) Q1 FY2027 beat-and-raise was the session's largest
single-stock mover (+20.99% to $287.42), the one name with a genuine,
primary-confirmed company-specific driver.** Via a direct SEC EDGAR 8-K/
Ex-99.1 lookup (CIK 0000898293): net revenue $12.5bn, GAAP diluted EPS
$3.88, core (non-GAAP) diluted EPS $4.96, core operating income $735m;
raised FY27 outlook to $50.4bn revenue, 6.5% core operating margin, $22.25
core EPS, and now guides AI-related revenue to approx. $27.6bn (+92% y/y).
The rest of the day's dominant shape was a broad, largely uncatalyzed
rebound across the AI/cloud/hardware complex that had sold off in unison
Tuesday: Ciena (+13.68%), AMD (+9.30%), Supermicro (+9.25%), Dell (+8.18%),
HPE (+4.03%), Nvidia (+3.41%) and Broadcom (+3.07%) all rose together with
no single aggregator or wire identifying one unifying catalyst beyond a
general framing of the prior session's "AI-financing-risk" worries partially
reversing. **Oracle (ORCL) extended Tuesday's +9.86% post-earnings pop a
second session (+3.79% to $112.42)**, and this edition finally obtained
Oracle's own primary RPO figures after three straight editions of
secondary-only sourcing: Q2 FY2027 RPO $638bn against Q1 FY2027's $664bn — a
sequential decline of approx. $26bn (approx. -3.9% q/q), closely matching
the secondary estimate this report had carried, closing the thread. **Rubrik
(RBRK) rose +6.27% to $113.48 — re-confirmed via SEC EDGAR (CIK 0001943896,
no new 8-K since 30 Nov) — now a TENTH consecutive unexplained session**,
direction-agnostic and unambiguously this report's longest-running
unresolved single-stock-move thread. **RH rose +4.66% to $59.01, its first
up session after three straight declines** tied to its FY26 guidance-cut
collapse; no new price target below Bank of America's $55 was found.
Birkenstock rebounded +5.91% to $25.26 with no new analyst action resolving
the UBS-vs.-Williams Trading dispute (UBS remains the better-corroborated
tilt). Costco was roughly flat (+0.17%), extending its own multi-session
unexplained drift.

**Riksbank held its policy rate at 2.00% on 16 Dec**, primary-confirmed
directly against riksbank.se's own press release, corroborated by
Bloomberg — the Bank eased its own tightening bias ("the probability of an
increase at the beginning of the year is now assessed to be somewhat lower
than previously"); the board vote split is not yet known (minutes due 22
Dec) and the Bank's own next policy-review date was not sourced this
edition (open for edition 87). **The ECB's standing 16-vs-17-Dec decision-
timing ambiguity is now RESOLVED**: ecb.europa.eu's own Governing Council
calendar confirms the decision/press conference falls on day 2 (17 Dec), not
16 Dec. **The Trump-Xi G20 dinner (Tuesday evening, Trump National Doral,
Miami) produced a partial, one-sided readout**: China's own Xinhua/Foreign
Ministry account quotes Trump offering to export "more chips to China,"
with both sides agreeing to "work together on chips," but Beijing's own
readout did not mention the tariff truce (still expiring 10 Jan 2027), no US
readout had been issued, and USTR Jamieson Greer said only that a short
truce extension "remains possible" — nothing was confirmed after the dinner
itself, and one secondary source's claim of "stocks rising" in reaction
could not be quantified or separated from the session's own broad rally.
**November 2026 retail sales** (Census Bureau, release CB26-203, 16 Dec):
headline $748.7bn, "virtually unchanged" m/m but +6.2% y/y — a release
caught via a general macro-calendar sweep rather than the carried-forward
checklist, the second time this exact process gap has produced a catch
(first logged at edition 82). Fed Vice Chair Bowman's 16 Dec Yale CEO
Summit appearance was confirmed via the Fed's own calendar, but no
transcript or coverage of its substance had posted by cutoff — no quote
attributed.

**Commodities and FX saw the vendor-anchor-mismatch trap recur for a 4th
time in 5 tracked editions, newly (if lightly) touching oil.** WTI $78.36
(+3.72%, rebased after a small approx. 0.2% Tuesday-anchor mismatch), Brent
$86.18 (+3.62%, no mismatch), Henry Hub $3.923 (+1.32%, rebased, still no
driver after a 5th+ straight driverless session), gold $3,659.05 (-1.52%,
rebased) and silver $42.4312 (-0.55%, rebased) — LME copper (cash
$11,637.00/t +1.10%, 3-month $11,700.00/t +1.04%) and Treasury par yields
(2yr 4.71% +4bp, 10yr 4.90% +6bp, 30yr 5.30% +6bp) both matched their
Tuesday anchors exactly, continuing to support the hypothesis that this
trap is specific to retail-aggregator historical tables rather than
exchange-direct or official sources. Oil, the dollar (DXY +0.87%) and
Treasury yields all rose together with equities — a "good economic news"
repricing rather than the more typical risk-on/yields-down pattern.
Investing.com was used as FX primary again via the internal-DXY-consistency
diagnostic; Yahoo is now the outlier in 10 of the last 12 tracked editions.

**The VIX complex fell sharply** (VIX -6.42% to 23.77, VIX9D -10.71%,
VIX3M -5.11%, VIX6M -3.87%, VVIX -5.60%, SKEW +2.87%), an ELEVENTH straight
clean CBOE-feed read (worked on the first attempt), with the term structure
returning to clean, monotonic contango and the feed's own percent-change
field matching the hand-computed figure for a third straight edition. The
CFTC announced a STRUCTURAL CHANGE: Commitment of Traders publication moves
from weekly to twice-weekly starting this week (confirmed via CFTC press
release 9336-26); the inaugural semiweekly report (14 Dec data) landed
inside the window but was judged two sessions stale and not the day's
dominant story, so no third chart was built. Options activity stayed
concentrated in Oracle (IV30 cooling to approx. 63) and Anthropic (IV30
approx. 77-79, elevated call buying); Oracle's own call/put ratio disagreed
between two same-day reports (1.2:1 vs. 1.9:1), disclosed rather than
reconciled. The NY Fed's SOFR print rose to 4.20%, extending a multi-day
drift higher.

**Converged in THREE renders.** The first draft's forced `pagebreak` div
produced the standard spillover case (sections 1-6 ran onto page 4);
deleting it produced a second 5-page render with only the Method note
stranded alone on page 5 despite ample white space on page 4 — the SAME
phantom-stranding shape as edition 85, fixed the same way (trimming Annex
A/B wording, not a chart or CSS change) rather than edition 83's harder
chart-figsize-shrink variant. A confirmatory fourth re-render followed after
catching, on visual inspection, that chart1's x-axis label had baked in an
incorrect citation number ([6] instead of the correct [2]) — a new standing
lesson that a chart's citation label needs checking against the FINAL Annex
C numbering specifically, since `check_refs.py` cannot see inside a PNG.
21/21 sources clean; one stray tilde caught and fixed pre-render (the SAME
failure shape as edition 85 — an Annex A bullet quoting a literal
backtick-styled character rather than describing it in prose, now flagged
as a two-edition-running pattern); zero combined-sup-tag or `</td><sup`
instances. The sector-ETF panel used the default taller 1.75in figsize from
the start and rendered cleanly; the movers chart (10 categories,
largest-to-second-largest ratio approx. 1.53x) also rendered cleanly at
pad_frac 0.22 on the first attempt.
