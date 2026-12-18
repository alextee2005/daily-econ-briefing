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
  applied correctly for **sixty-five straight editions (33 through 87)** —
  settled; stop re-confirming this specific rule every edition unless a future
  edition is caught getting it wrong again. Edition 87 read "Friday 18 December
  2026," covering Thursday 17 December's session — confirmed correct
  (`date -d "2026-12-18" +%A` = Friday).
- **The window line must start at the given research-window start, not
  earlier.** The reusable phrasing pattern (state the given window bounds
  first, the actual session covered in parenthetical) has now run clean for
  **fifty-nine consecutive editions (29 through 87)** — treat as settled,
  same as the date-line rule above; stop re-confirming it by default. Edition
  87 phrased it "Window: Wed 16 Dec 2026 20:00 ET – Thu 17 Dec 2026 20:21 ET
  (Thu 17 Dec close/AH, the window's one NYSE session)" — a clean single-session
  window, continuing the pattern.
- **The date-line weekday-NAME trap (caught at edition 64) remains an active
  checklist item — it is a different failure mode from the two rules above and
  has not been promoted to settled.** Before typing the date line, run `date -d
  "<edition-date>" +%A` and compare against the weekday word you are about to
  write, and do the same for every other date mentioned in the body. Editions
  66 through 87 have all run this check and found it clean every time. Edition
  87 confirmed: `date -d "2026-12-18" +%A` = Friday (date line), `date -d
  "2026-12-17" +%A` = Thursday (session covered / BoE, Norges Bank, Banxico,
  ECB decisions / Lutnick's Senate testimony), `date -d "2026-12-16" +%A` =
  Wednesday (window start), `date -d "2026-12-22" +%A` = Tuesday (Riksbank
  minutes due), `date -d "2026-12-24" +%A` = Thursday (NYSE early close),
  `date -d "2026-12-25" +%A` = Friday (Christmas), `date -d "2027-01-26" +%A`
  = Tuesday and `date -d "2027-01-27" +%A` = Wednesday (next FOMC meeting),
  `date -d "2027-02-03" +%A` = Wednesday (Riksbank's next decision), `date -d
  "2027-02-04" +%A` = Thursday (ECB's next meeting, secondary-sourced) — all
  matched the words used in the document. Continue running this check every
  edition; it has never been promoted to settled because the failure mode (a
  correct date with a wrong weekday word attached) is a drafting slip that can
  recur at any time, independent of whether the two higher-level rules above
  are being followed. Now clean for **22 straight editions (66 through 87)**.
- **The ticker-identical/near-miss-price trap** (first caught at edition 67,
  reinforced at 77, tested narrowly at 79, clean at 80, a new closer near-miss
  caught at 81, clean at 82-86) found its **closest-ever near-miss at edition
  87 and still rendered it correctly**: Rubrik closed at $119.68 and Oracle
  closed at $120.01 the same session — only $0.33 apart, approx. 0.28%, the
  tightest gap logged to date (surpassing edition 81's narrower-than-usual
  case). Both were individually re-verified via stockanalysis.com's own
  per-ticker history tables before drafting, and both appear correctly
  attributed in the published table. **This sharpens the standing lesson
  rather than retiring it: the per-ticker individual-fetch discipline must
  continue on every dense multi-name cluster regardless of recent clean
  streak length, since a sub-$1, sub-0.3% collision can occur at any time and
  is exactly the shape most likely to get silently transposed during
  drafting.**
- **NEW at edition 87 — a sector-breadth MISCOUNT trap: edition 86 stated
  Wednesday 16 Dec's breadth as "9 of 11 sector ETFs closed higher," but its
  own listed sector figures (8 names given as higher, 3 as laggards) sum to
  8 of 11, not 9.** This was caught and corrected at edition 87 via a plain
  recount of the prior edition's own published sector list, cross-checked
  against a fresh same-day fetch that matched all 11 of Wednesday's published
  percentages exactly (ruling out a data-revision explanation — this was a
  drafting-stage arithmetic slip, not a sourcing error). **New standing
  lesson: when stating an "X of 11 sectors higher" breadth figure, always
  count the sectors actually listed as higher/lower in the same sentence
  rather than trusting a number typed separately from that list** — the two
  can silently drift apart during drafting exactly as happened here. Apply
  this self-check to every edition's own breadth claim before publishing,
  not only when revisiting a prior edition's figure.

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
the weekend. **No new US holiday fell inside editions 79 through 87's
windows.** The next US market holiday is Christmas (Friday 25 December 2026,
NYSE closed) — now **seven days out** as of this edition's date (18 Dec).
**NYSE's Christmas Eve half-day remains confirmed (Thursday 24 December
2026, 1:00pm ET, 1:15pm ET for eligible options; bond market 2:00pm ET) —
primary-sourced at edition 84 via nyse.com, re-confirmed in passing at
edition 86 — closed thread, do not re-derive.**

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
reconfirmed, no contradictions). **Editions 76 through 87 did not re-run the
full audit** (not due again until January 2027) but found no contradiction on
any settled row during any of these twelve editions' own research. **The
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
  live date, re-verify as it approaches (now approx. 5-6 weeks out). **Rate-path-odds tracking (DeFi Rate
  / CME FedWatch) remains DORMANT** until the Jan 26-27 2027 meeting
  approaches — resume active tracking once within approx. 2-3 weeks of that
  meeting.
- **US-China tariff threads: four of five threads remain closed/settled; the
  fifth (the Trump-Xi G20 dinner follow-up) remains unresolved after two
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
  development found at editions 82 through 87. **The Trump-Xi G20 dinner
  (Tuesday evening 15 Dec 2026, Trump National Doral, Miami) remains stuck at
  its edition-86 partial, one-sided (Chinese Xinhua-only) readout: edition 87
  checked whitehouse.gov directly a second time and again found no US
  government readout of the dinner and no confirmed truce-extension action**
  (the reciprocal-tariff truce still expires 10 Jan 2027). This is now the
  single most genuinely open macro-political thread in the report; keep
  checking for a US readout or truce action every edition until one appears.**
- **Fed Chair: Kevin Warsh — SETTLED, stop re-verifying it every run.** No
  contradiction surfaced through edition 87; directly re-confirmed at edition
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
  editions 79-87, status unchanged from edition 78.** As of edition 78: Semafor
  reporting had senior White House officials saying the idea "should be taken
  seriously," that Trump had not yet raised it directly with Nvidia, and that
  no size, structure or timeline had been set; separately, Trump told the New
  York Post he had "thought about it" but was wary of insider-trading
  exposure. Genuinely live and unresolved, but now NINE straight editions
  with no new development — kept at low priority unless something surfaces
  unprompted.
- **The NVIDIA/Huang governance thread — Commerce Secretary Lutnick's public
  Senate Banking Committee testimony (confirmed scheduled across editions 86
  and 87) occurred as expected on Thursday 17 Dec 2026 and is now
  SUBSTANTIVELY RESOLVED for this specific hearing.** Lutnick testified
  publicly (not the closed-door, sworn-transcript format some pre-event
  reporting had floated) and defended Commerce's record on Nvidia chip
  exports: he said Bureau of Industry and Security "did its job"
  investigating Singapore-based Megaspeed (the firm accused of diverting
  Nvidia chips to China), said he did not believe Jensen Huang knew of the
  diversion, said he expects Megaspeed-linked executive Alice Huang to face
  indictment "very soon," and disclosed that approx. 127,000 H200 chips were
  sold to Chinese entities with departmental approval while China did not buy
  any H20 chips even after restrictions were lifted. Commerce is reportedly
  developing a rule requiring kill-switch software in chips reaching China.
  Senators Warren and Kennedy criticized his account from different angles;
  Committee Chair Scott said the panel will seek further public testimony
  from Nvidia's board, general counsel Tim Teter and a Commerce under
  secretary by **29 Jan 2027** — a new, live date to track. Markets read the
  hearing as a relief event: NVDA, AMD, AVGO and the broader chip complex all
  rallied sharply through and after it (see the edition-87 log entry), with
  no fresh de-rating catalyst. **Background (settled history, do not
  re-derive):** Huang resigned effective 11 Nov 2026, was reinstated as
  President/CEO/Board director 23 November 2026; Q3 FY2027 results (17 Nov)
  crushed consensus; Teter's own closed-door testimony (2 Dec) reportedly
  contradicted Huang's account of export-control compliance oversight; Huang
  testified publicly before the Senate Banking Committee on 3 December; Huang
  spent over two hours in a closed-door, classified House Intelligence
  Committee briefing 10 December. Nvidia's 10-Q (filed 9 Dec) and the
  accompanying 8-K on Huang's compensation fallout remain settled, do not
  re-derive. **A SECONDARY-SOURCED-ONLY report (Axios, edition 83; partially
  corroborated at edition 87) describes Nvidia retaining ownership of
  integrated AI systems shipped to regional cloud providers rather than
  selling through server OEMs, explicitly framed as curbing chip diversion to
  China.** Edition 87 found Bloomberg Government/Silicon.co.uk coverage of
  Jensen Huang's own written congressional statement describing this same
  plan — a step more primary than Axios alone, but the underlying document
  itself was not directly read, and the statement's own date ties to Huang's
  earlier-December testimony window, not to Thursday 17 Dec. **Treat as
  partially corroborated, not fully primary-confirmed; open for edition 88 to
  read the document directly if a URL can be located.** This produced a clean
  single-stock read-across on Dell/HPE/Supermicro in mid-December (settled,
  do not re-derive); all three have since rallied hard with the broad AI
  complex on 16-17 Dec with no company-specific driver found either day.
  **Open for edition 88: the substance of any follow-up from Nvidia's board,
  Teter or Commerce ahead of the 29 Jan 2027 deadline, and whether the
  written-statement document itself becomes directly readable.**
- **Closed thread (edition 72) — ADI's Tue 24 Nov -17.37% plunge now has a
  driver: a beat overshadowed by flat Q1 FY27 guidance, a margin shortfall
  and a much higher FY27 capex plan.** Not re-checked since edition 72 (an
  older closed thread).
- **The HP/Dell/Workday/Rubrik cluster — Rubrik's unexplained-move streak
  extended to an ELEVENTH straight session at edition 87, still with
  literally zero attributed driver (re-confirmed via EDGAR CIK 0001943896, no
  new 8-K since 30 Nov).** Rubrik rose +5.46% to $119.68 Thursday 17 Dec,
  direction-agnostic (the streak has included both up and down sessions) —
  unambiguously the longest-running unresolved single-stock-move thread in
  this report's history. Dell's and HPE's/Supermicro's own legs (see the
  Nvidia/Huang entry above) extended the broad AI-complex rally for a second
  straight session Thursday, again with no company-specific driver found for
  any of the three. **Do not re-derive either company's core earnings
  figures (settled).** **Standing EDGAR lesson (from editions 82-83): a name
  search for "Dell" can return a legacy/inactive entity's CIK** (0000826083,
  "Dell Inc.," inactive since 2013) **instead of the correct current filer**
  (Dell Technologies Inc., CIK 0001571996) — always confirm the entity name
  and recency of filings on the CIK's own EDGAR page before concluding "no
  8-K found." **New near-miss caught at edition 87: Rubrik's own Thursday
  close ($119.68) landed only $0.33 (approx. 0.28%) from Oracle's same-day
  close ($120.01) — see the dedicated ticker-near-miss entry above in "Two
  header details."**
- **Rubrik (RBRK) Q3 FY2027 thread — see the HP/Dell/Workday/Rubrik cluster
  entry above for the latest unexplained moves; core figures (settled, do not
  re-derive): revenue $461.5m (+32% y/y) beating consensus, non-GAAP EPS
  $0.27, raised full-year guidance.** No analyst action on Rubrik has been
  found through edition 87.
- **The edition-82 "beat/raise but the stock fell anyway" cluster (Costco,
  Ciena, RH, Birkenstock) continued to diverge further through edition 87,
  with one of the four (Birkenstock) now RESOLVED.** RH developed its own
  distinct, much larger story (see the dedicated RH entry below). **Costco
  (COST)** remained roughly flat Thursday (+0.61% to $1,019.70), extending its
  own multi-session unexplained drift with STILL no company-specific driver
  found across now seven-plus sessions since its 10 Dec earnings; two fresh
  analyst actions landed 14 Dec (Jefferies downgrade to Hold, $1,100 target;
  TD Cowen raised its target to $1,225, kept Buy) but neither explains the
  ongoing drift. **Ciena (CIEN)** rose a second straight session (+6.62% to
  $297.93 Thursday, following Wednesday's +13.68%) with no driver found
  either day — now a genuine two-session unexplained streak of its own,
  distinct from (if smaller than) Rubrik's. **Birkenstock (BIRK) — RESOLVED
  at edition 87, closing the standing UBS-vs.-Williams-Trading attribution
  dispute.** The Williams Trading Sell rating and $39-to-$27 target cut
  previously carried as a candidate driver is in fact dated **16 October
  2026** — an older, unrelated action, confirmed via stocktwits.com and
  goldesel.de. The genuine earnings-linked downgrade is **UBS analyst Jay
  Sole's Buy-to-Neutral, $73-to-$27 target cut dated 11 Dec 2026**, explicitly
  tied to the 10 Dec earnings/guidance miss. Additional post-earnings actions
  since confirmed: Baird ($53 to $29), BTIG (kept Buy, $60 to $47), Goldman
  Sachs (Buy to Neutral, $55 to $32, 14 Dec) and Piper Sandler (Overweight to
  Neutral, $50 to $30). Birkenstock rose +3.21% to $26.07 Thursday with no new
  Thursday-specific catalyst. **Do not re-derive any of these companies' core
  reported figures (settled); the Birkenstock analyst-attribution thread is
  now closed, do not re-open it absent a genuinely new action.**
- **RH's guidance-collapse thread (opened edition 83) — the Wednesday bounce
  continued at a much more modest pace Thursday: RH rose +1.53% to $59.91,
  its second straight up session**, following three straight
  declines (-22.61% Fri 11 Dec, -9.91% Mon 14 Dec, -2.91% Tue 15 Dec) and
  Wednesday's +4.66% bounce — all tied to its FY26 guidance cut (8-K/A, 11
  Dec: FY26 revenue growth guidance cut to 2.7%-3.2% from 5.5%-7.0%, adjusted
  EBITDA margin guidance cut to 12.7%-13.2% from 15.0%-16.2%, FY27 capex
  guided down to $100-120m from approx. $260m; net debt approx. 4.6x trailing
  adjusted EBITDA). No new sell-side price target below Bank of America's $55
  was found at edition 87 either; Thursday's modest gain rode the broad rally
  rather than any RH-specific news, same read as Wednesday. **Do not
  re-derive the guidance-cut figures or the Fri-Mon-Tue-Wed-Thu price
  sequence above (all settled).** Open for edition 88: whether the bounce
  extends a third session or fades.
- **CLOSED at edition 86, not re-touched at 87 — Oracle's Q2 FY2027 RPO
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
  closed +9.86% at $108.32 Tuesday, +3.79% at $112.42 Wednesday, and
  **extended a FOURTH straight session Thursday (+6.75% to $120.01)** — now
  a clean four-session post-earnings extension with no single session's
  reaction predicting the next. Oracle's own post-earnings implied vol
  continued cooling through this run (30-day IV approx. 57% Thursday, down
  from approx. 63 Wednesday and 80.5%/63.2% the prior Monday/Tuesday) — closed
  as a dominant multi-session single-stock story; no further dedicated
  tracking needed unless a fresh Oracle-specific thread surfaces.
- **RESOLVED at edition 77, unchanged and not re-touched at editions 78-87 —
  MongoDB's and NetApp's own Q3/Q2 FY2027 reported figures**, recovered via a
  direct SEC EDGAR CIK-based 8-K lookup. **This remains the proven, reusable
  fix for this exact failure mode; use it FIRST, not as a fallback.** Edition
  87 used it again for Jabil (CIK 0000898293, confirmed follow-through, no
  new filing needed) and Rubrik (CIK 0001943896, confirmed no new 8-K) — the
  technique continues to scale cleanly across editions.
- **Salesforce (CRM) Q3 FY2027 thread — CLOSED at edition 79; not re-touched
  since.** Core figures (settled, do not re-derive): revenue $11.6bn (+13%
  y/y), non-GAAP EPS $4.14, reported Wednesday 2 December after close; Q4
  guidance $12.14-12.29bn revenue, below Street.
- **The quantum-computing/cybersecurity-rotation thread — last actively
  tracked at edition 83 (its sixth distinct shape); not specifically
  re-checked at editions 84 through 87** (none of Fortinet, Cloudflare, Palo
  Alto, SailPoint, IonQ or Rigetti appeared among the dominant movers in any
  of those four editions' research). Standing lesson from its six logged
  shapes remains valid if the cohort resurfaces: neither a genuine catalyst
  for one leg, nor an established multi-session direction, reliably predicts
  the next session for either cohort — verify each leg fresh if/when it
  becomes a dominant story again, with no default assumption of a hold,
  continuation, or reversal.
- **Closed thread (edition 72) — Q3 2026 GDP second estimate (+4.3%
  annualized), corporate profits, October durable goods orders (+0.2% m/m)
  and the Fed's Beige Book, all released together Wed 25 Nov 2026.** Next GDP
  release (third estimate): 23 Dec 2026 — a live date to watch for edition
  88/89's window.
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
  — read the whole report, not just the headline. **Next report (December
  2026 data) is due Friday, the first Friday of January 2027 — falls inside
  the window for the edition covering the first NYSE session of January,
  which will also be the next monthly settled-facts audit edition.**
- **RESOLVED at edition 82 — November 2026 CPI, released Thursday 10 December
  2026, 8:30am ET.** Headline CPI-U **-0.1% m/m** seasonally adjusted but
  **+3.7% y/y** — year-over-year reporting RESUMED after October's
  shutdown-related gap. Core CPI **+0.2% m/m, +2.9% y/y**. **Next release
  (December 2026 data): Wednesday 13 January 2027.**
- **RESOLVED at edition 86 — November 2026 advance retail sales**
  (Census Bureau, release CB26-203, released 16 Dec 2026): headline sales
  **$748.7bn, "virtually unchanged" m/m** but **+6.2% y/y**. Sub-component
  and consensus figures remain unobtainable (Annex B gap, not re-attempted at
  edition 87 since no new release fell inside the window).
- **NEW at edition 87 — November 2026 industrial production and the
  Philadelphia Fed's December Manufacturing Index, both caught via a general
  macro-calendar sweep.** Industrial production fell **0.1% m/m** in
  November (October revised to -0.4%), resolving a gap left open since
  edition 86 (Federal Reserve G.17, direct fetch). The Philadelphia Fed's
  December Manufacturing Index fell to **2.3** from November's 6.3, its
  fourth straight monthly decline though still positive, well below an
  approx. 12.0 consensus (philadelphiafed.org, direct fetch). **Standing
  lesson reinforced a third time (first logged at edition 82, recurred at
  86): always sweep the full BLS/DOL/Census/Fed calendar for ANY release
  landing inside the window, not only the carried-forward checklist.**
- **NEW at edition 87 — November 2026 import/export prices.** Import prices
  rose a hot **+0.8% m/m** (vs. an approx. -0.4% consensus) and **+9.7% y/y**,
  confirmed BLS-direct. The companion export-price figure (-0.7% m/m, +11.9%
  y/y) is secondary-sourced only — open for edition 88 to primary-confirm via
  bls.gov directly.
- **Weekly initial jobless claims: week ended 12 Dec printed 181,000**, down
  from an upwardly revised 195,000, below an approx. 195,000 consensus, with
  the 4-week average at 187,000 and continuing claims at 1.683m. **The
  primary dol.gov document returned unparseable content at edition 87**, a
  regression from edition 82's direct-fetch breakthrough (which had worked
  cleanly through edition 82 only, not re-tested at 83-86 since no release
  fell in their windows) — the figure is corroborated across multiple
  secondary outlets instead. Try the direct dol.gov path again first at
  edition 88, since this source's reliability has now proven inconsistent
  rather than cleanly broken or cleanly fixed.
- **University of Michigan FINAL November 2026 consumer sentiment — closed
  thread as of edition 69.** Headline Index **51.5**. December's final
  reading is due Friday 18 Dec 2026 — likely edition 88's window.
- **November 2026 Conference Board Consumer Confidence — closed thread as of
  edition 71.** Headline **103.3**. The Conference Board's Leading Economic
  Index (November data) is also due Friday 18 Dec 2026 — likely edition 88's
  window.
- **RESOLVED at edition 77, not re-touched since — November 2026 ADP
  National Employment Report:** +76,000 private-sector jobs. Superseded by
  December's report cycle; dropped granular tracking.
- **MBA weekly mortgage applications — RESOLVED at edition 82 via
  corroborated-secondary sourcing.** Week ended 4 December 2026: total
  applications -0.8% seasonally adjusted; 30-year fixed rate 7.35%. Not
  re-attempted at editions 83-87 (no new weekly release flagged as material
  to this report's scope); mba.org itself still returns HTTP 403 on direct
  fetch as of its last attempt.
- **General principle for everything still live: do not assume a routine
  macro-calendar fact from memory or from the prompt's own framing — verify
  it fresh from a primary source every edition, exactly like any other data
  point, until an entry below is marked SETTLED.** Per-bank status as of
  edition 87 ("Super Thursday" landed inside this edition's window: BoE,
  Norges Bank, Banxico and the ECB all decided 17 Dec 2026):
  - **Federal Reserve:** target range **4.00%-4.25%**, hiked 25bp 9 Dec 2026
    (see the dedicated SETTLED entry above). Next meeting **26-27 January
    2027**.
  - **Bank of Canada:** **25bp hike to 2.75%** on 9 Dec 2026, confirmed
    directly via bankofcanada.ca. Next decision: **27 January 2027**.
  - **Bank of Japan:** current rate **1.25%** (hiked 25bp from 1.00% on 18
    Sept 2026, 7-2 vote, confirmed this edition). Most recent decision a
    HOLD (29-30 Oct 2026, 8-1 vote). **Next meeting (day 2) 18 December
    2026 — STILL outside this edition's window** (the decision/Ueda press
    conference falls in Tokyo-daytime hours that land in the small hours of
    Friday ET, after this edition's 20:21 ET Thu cutoff). A Reuters poll of
    70 economists unanimously expects a 25bp hike to 1.50%, but this remains
    an unconfirmed forecast — get the actual outcome at edition 88.
  - **Bank of England:** **HELD at 4.00%** on 17 Dec 2026, a tight 5-4 vote
    (Greene, Lombardelli, Mann and Pill dissenting for a hike to 4.25%),
    confirmed directly via bankofengland.co.uk. Governor Bailey said the
    evidence "does not add up to a strong enough case for a back-to-back
    rate increase," while flagging a February move as possible; UK CPI
    stood at 3.6% in November. Last actual change remains +25bp, 5 Nov 2026.
    **Next decision date not yet sourced — open for edition 88 (Annex B).**
  - **European Central Bank: HIKED 25bp on 17 Dec 2026** — deposit facility
    to **2.75%**, main refinancing to **2.90%**, marginal lending to
    **3.15%**, effective 23 Dec 2026 — its third 2026 hike, cross-corroborated
    across multiple outlets (babypips.com, eunews.it, tafs.uz,
    archynewsy.com), citing a persistent energy shock (November eurozone
    inflation 3.7%, energy prices +17.9% y/y). Lagarde gave no commitment to
    a fourth hike. This is expected to be her last full decision: she is
    reported to be stepping down **7 Feb 2027** (one secondary source said 8
    Feb; treat the exact date as secondary-sourced only), with **Pablo
    Hernández de Cos confirmed as her successor** (chosen 26 Nov 2026,
    approval steps reported as formalities). **Next ECB meeting: approx. 4
    Feb 2027 (secondary-sourced only — open for edition 88 to confirm via
    ecb.europa.eu's own calendar).**
  - **Reserve Bank of Australia:** held at **4.85%** (7-8 Dec 2026, unanimous).
    Next meeting: **8-9 February 2027**.
  - **Swiss National Bank:** Held at **0.00%** at its final 2026 assessment
    (10 Dec 2026, 6th straight hold). **Next assessment: 18 March 2027.**
  - **Norges Bank: HELD at 4.50%** on 17 Dec 2026, confirmed via its own
    calendar/press materials as expected — **deeper statement language (vote
    detail, rate-path guidance) was not retrieved this edition, and its next
    scheduled decision date also remains unsourced — both open for edition 88
    (Annex B).**
  - **Riksbank:** held at 2.00% on 16 Dec 2026 (already reported edition 86,
    last actual change +25bp on 4 Nov 2026, confirmed this edition via
    riksbank.se). **Its board vote split from the 16 Dec decision remains
    unpublished** (minutes due 22 Dec 2026, likely still outside edition 88's
    window) — live, re-check. **RESOLVED at edition 87, closing a standing
    open thread: the Riksbank's own 2027 calendar confirms its next
    monetary policy meeting is 2 Feb 2027, with the decision and Monetary
    Policy Update published 3 Feb 2027** (press conference 11:00 CET; rate
    takes effect 10 Feb 2027; minutes due 9 Feb 2027) — sourced directly via
    riksbank.se.
  - **Banxico: HELD at 6.25%** on 17 Dec 2026, a 4-1 vote (Deputy Governor
    Jonathan Heath's sole dissent, wanting +25bp to 6.50%) — confirmed via
    cross-corroborated secondary coverage (Yahoo Finance, riotimesonline.com,
    el-fondo.com; banxico.org.mx's own site returned redirects/404s this
    edition). This was Heath's final meeting before his term ends 31 Dec
    2026. November annual inflation rose to 3.88%; the Board said the rate
    will likely hold "for an extended period." **Next decision date and
    Heath's successor both remain unsourced — open for edition 88 (Annex
    B).** Last actual change remains -25bp, 5 Nov 2026.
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
  editions 79 through 87's windows.** The DST transition remains
  resolved/settled. Christmas (25 Dec 2026, NYSE closed) is now 7 days out as
  of this edition's date (18 Dec).
- **The vendor-retroactive-revision trap: NOW 5 of the last 6 tracked editions
  affected (82, 83, 85, 86, 87; clean only at 84), with a NEW wrinkle at
  edition 87.** This edition found the trap hitting WTI, Henry Hub, gold and
  silver again (all rebased to this report's own previously published
  Wednesday anchors, with the mismatch disclosed), while Brent, LME copper
  (westmetall.com) and official Treasury par yields (home.treasury.gov) all
  stayed clean, continuing to support the hypothesis that this trap is
  specific to retail-aggregator historical tables rather than exchange-direct
  or official sources. **New this edition: the DXY index itself also
  mismatched its own Wednesday anchor, even though all three of its major FX
  crosses (EUR/USD, GBP/USD, USD/JPY) matched their own anchors exactly** —
  an internally inconsistent revision pattern (the index level drifted while
  its components didn't) not seen in any prior instance of this trap, and
  left unresolved. Continue checking the prior day's anchor every edition
  regardless of how clean the previous edition was, and now also check
  whether an index's own level matches its components' anchors even when the
  components themselves look clean.
- **FX cross-vendor status: Yahoo is now the FX-crosses outlier in 11 of the
  last 13 tracked editions.** Edition 87 reused the internal-DXY-consistency
  diagnostic cleanly again: Investing.com's full Thursday set (DXY -0.55%,
  EUR/USD +0.53%, GBP/USD +0.26%, USD/JPY -0.43%) was internally coherent (a
  weaker dollar across the board), while Yahoo's set again contradicted its
  own DXY reading (DXY -0.64% but EUR/USD also -0.82%, i.e. the euro also
  losing against the dollar under Yahoo's own figures) — Investing.com used
  as primary again on this basis. Continue checking all vendors fresh every
  edition and applying the internal-consistency check whenever a sign-flip or
  magnitude disagreement appears.
- **The CBOE delayed-quotes feed's failure pattern logged a TWELFTH straight
  clean read at edition 87, using the identical access pattern that worked at
  editions 76-86** (browser User-Agent + Referer header, plus capturing and
  resending the feed's Cloudflare bot-management cookie across its redirect,
  via a raw `curl` call). Edition 87's session (Thursday 17 Dec close, all
  `last_trade_time` confirmed same-day): VIX 20.38 (-14.26%), VIX9D 19.48
  (-16.22%), VIX3M 22.01 (-10.20%), VIX6M 23.34 (-6.97%), VVIX 92.99 (-6.91%),
  SKEW 141.01 (+1.07%) — term structure held clean, monotonic contango
  throughout (VIX9D &lt; VIX &lt; VIX3M &lt; VIX6M) despite the session's
  dense event calendar (four central-bank decisions plus the Lutnick
  hearing), with the front end falling fastest — a sharp, broad vol-crush
  day. **The feed's own displayed `price_change_percent` field matched the
  hand-computed Δ/prior-close figure exactly on all six series — a FOURTH
  straight clean match** (editions 84 through 87), reinforcing (not yet
  confirming as permanent) that the current-price-denominator bug may be
  fixed; keep hand-computing and keep checking whether the feed's own field
  matches, every edition.
- **The Yahoo Finance duplicate-volume data-quality issue (first logged
  edition 65, recurred edition 67) was not specifically retested at editions
  74-87** — out of scope again, bypassed in practice by always computing %
  change from price levels by hand regardless.
- **Treasury par yields: home.treasury.gov's official daily par-yield-curve
  table continued to work cleanly at edition 87, now a SEVENTH straight
  edition as the preferred first-class source** (Thursday 17 Dec: 2yr 4.81%,
  10yr 4.99%, 30yr 5.38%, up 10bp/9bp/8bp across the curve — Wednesday's row
  matched edition 86's own published baseline exactly, a clean anchor
  confirmation). Yields rose sharply alongside equities even as the dollar
  softened this session — an unusual cross-asset combination (not the more
  familiar risk-on/yields-down or safe-haven pattern), left unexplained by
  any single dated source. Continue using home.treasury.gov as the
  first-class source going forward.
- **A markup-correctness self-check (`grep -n '</td><sup'`) caught three
  instances of an invalid-table-structure trap at edition 54, before
  rendering.** Editions 55 through 87 all ran the same proactive check and
  found **ZERO instances for a THIRTY-THIRD consecutive edition.**
- **The combined-sup-tag trap (severe recurrence at edition 83, clean at 84,
  85 and 86) stayed clean at edition 87 — a FOURTH straight clean edition.**
  Keep running the dedicated grep
  (`grep -noE '<sup class="ref">(\[[0-9]+\])+</sup>' briefing.html | grep -E
  '\]\['`) on every draft regardless of recent streak length; this trap is
  unpredictable edition to edition.
- **The stray-tilde trap (caught two straight editions, 85 and 86, same
  failure shape each time: a drafting-stage Annex A/B bullet quoting a
  literal backtick-styled tilde character describing a shell/grep check) was
  CLEAN at edition 87 — zero stray tildes found on the first check, breaking
  the two-edition streak.** Encouraging but not yet a basis for complacency;
  continue running `grep -c '~' briefing.html` before every render
  regardless, and continue describing any literal special character in
  prose ("stray tilde characters") rather than embedding the glyph or a
  backtick-quoted code span containing it.
- **The CFTC Asset-Manager-vs-Leveraged-Funds grouped-bar chart — NOT
  rebuilt at edition 87.** The report covering Wednesday 16 Dec futures data
  (the first under the new twice-weekly cadence's second installment) is
  confirmed via the Socrata API as **not yet published as of this edition's
  cutoff** (due Friday 18 Dec 2026, 3:30pm ET) — correctly not forced into a
  false-positive check. The most recent available data remains the 14 Dec
  (Monday) report covered at edition 86. **Standing production note
  unchanged: expect CFTC reports roughly twice weekly (Wed and Fri
  afternoons).** The next opportunity to build this chart (if positioning
  becomes the dominant story) is edition 88's window, once the 16 Dec report
  actually posts.
- **The "named secondary outlet's own claim can be flatly wrong" trap family
  — the discipline (checking internal vote/date/attribution details, not
  just headline dates) remains standing practice.** Edition 87 applied the
  same discipline to the Birkenstock analyst-attribution dispute (resolving
  it outright, see the dedicated entry above) and to Jensen Huang's written
  congressional statement on Nvidia's AI-system-ownership plan (treating
  secondary/semi-primary coverage of a document as corroboration, not
  verification, until the underlying document itself is read). **The
  arithmetic cross-check technique** (verifying each session's reported index
  closes against the prior edition's own published closes by point-change
  arithmetic) **was reused successfully again at edition 87**: all four
  indices' Thursday closes were cross-checked against edition 86's own
  published Wednesday closes, an exact match on all four, reinforced by
  SPY/QQQ/DIA/IWM ETF-proxy triangulation and by an independent direct
  AP-wire-mirror fetch (krmg.com/thetelegraph.com) that matched both the
  research pass's own figures and the cross-check exactly — continue using
  this as a standard, cheap corroboration step every edition.
- **A megacap multi-name earnings cluster producing genuinely uncorrelated
  reactions is a standing, repeated pattern — track the actual outcome each
  time rather than assuming either pattern by default.** Edition 87 extended
  edition 86's data point a further session: the entire AI/cloud/hardware
  complex (Nvidia, AMD, Broadcom, Supermicro, Dell, HPE, Jabil, Oracle, Ciena)
  rallied together for a SECOND straight session, again with almost no
  individually-attributed drivers beyond the Lutnick-hearing relief framing
  and Jabil's/Oracle's own already-settled earnings extensions — reinforcing
  that a broad, largely uncatalyzed multi-session rebound (the mirror image
  of the "beat/raise but falls anyway" pattern) can persist beyond a single
  session. Do not assume a broad rally protects or lifts every name for an
  identifiable reason, or that it necessarily reverses the next day; re-check
  each name fresh every edition regardless of how correlated the day's moves
  look.
- **Production lesson reinforced a THIRD time at edition 87 — the
  Method-note-alone phantom-stranding sub-variant (first logged at edition
  80, hardest version at edition 83, a lighter version at 85, recurred
  identically at 86) recurred again, and was again fixed by trimming Annex
  A/B wording, not a CSS or chart change.** Edition 87 was a spillover
  edition (sections 1-6 ran onto page 4); deleting the forced `pagebreak` div
  was the correct first fix but was not sufficient on its own — the Method
  note alone still stranded on page 5 despite visible white space on page 4.
  Shortening (not just counting) the Annex A and Annex B bullets — cutting
  from longer discursive sentences to terser phrasing while keeping every
  substantive point — reclaimed enough space to converge at 4 pages on the
  very next render (only TWO renders total this edition, faster than
  editions 85/86's three each). **This is now a well-established, reliably
  fixable pattern across three straight occurrences (85, 86, 87): try an
  Annex A/B wording trim FIRST for this specific failure shape (a lone small
  trailing element stranded despite ample white space above it); reserve a
  chart-figsize shrink for edition 83's harder variant (an actual overflowing
  column block, not a phantom one).**
- **Streak-count arithmetic (the edition-81 lesson) was re-applied carefully
  at edition 87**: the CBOE feed's clean-read streak incremented from
  eleventh to twelfth, the Treasury-par-yields clean-source streak from
  sixth to seventh straight edition, the markup-correctness clean sweep from
  32nd to 33rd, the combined-sup-tag clean streak from third to fourth
  straight edition, Rubrik's unexplained-move streak from tenth to eleventh,
  and the weekday-name-trap clean streak from 21st to 22nd straight edition
  — all derived by adding one to the prior edition's own stated figure, with
  the stray-tilde streak RESET to zero (clean) after two editions of being
  caught. **Continue this discipline every edition, including resetting a
  counter to zero/clean when a trap that had been recurring stops recurring,
  rather than only ever incrementing.**
- **Movers-chart outlier capping:** cap only when the ratio between the
  largest and second-largest mover crosses approx. 5x. Edition 87's ratio
  (NVDA +11.75% vs. AMD +11.60%, approx. 1.01x) was comfortably under
  threshold — no capping needed in any edition since 45.
- **Sector-panel figsize:** edition 87 used the default `(9.8, 1.75)` figsize
  for its 11-category sector panel (11 of 11 ETFs higher, a clean sweep) and
  rendered cleanly on the first attempt at pad_frac 0.30, continuing the
  "11 categories, full stop" default established at edition 83. The movers
  chart (10 categories, largest-to-second-largest ratio approx. 1.01x) also
  rendered cleanly at pad_frac 0.18 on the first attempt.
- **NEW at edition 82 — all three research passes (equities, macro,
  commodities) independently located the same unflagged data release even
  though the written research brief for one of those passes did not
  explicitly list it as a checklist item.** **Recurred a third time at
  edition 87** (November industrial production and the Philadelphia Fed
  index, both caught via a general macro-calendar sweep rather than the
  carried-forward checklist) — reinforcing the standing guidance: always
  include an explicit instruction to check the full macro-data calendar
  (BLS, DOL, Census, Fed) for ANY release landing inside the stated window,
  not only the items carried forward from the previous edition's open-threads
  list.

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
  page rather than being pushed to a fifth. **Edition 87 was a spillover
  edition that also hit the Method-note-alone phantom-stranding sub-variant
  (its third occurrence, after 85 and 86) — see the dedicated Standing Facts
  entry; needed only two renders to converge, the fastest of the three
  phantom-stranding editions, resolved via Annex A/B wording trims.**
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
  number — continue to read `Friday 18 December 2026` exactly as the header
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
  still get the number right if you do include one.** Edition 86 caught a
  chart's incorrect baked-in citation number on visual inspection before
  delivery; edition 87's two charts both correctly cited the shared
  stockanalysis.com source number ([2]) with no error found this time, but
  **the standing lesson from edition 86 remains active: visually re-read
  every chart's axis label against the final Annex C numbering as a
  mandatory manual step, since `check_refs.py` cannot see inside a PNG.**
  **Never use a letter suffix to disambiguate a citation — always mint a new
  integer.** Annex C numbers do not need to be contiguous. **Reusing the same
  Annex C number for multiple figures citing the same outlet/method is fine
  and recommended** — `check_refs.py` only checks presence/absence, not
  uniqueness of use.
- **Structure:** correction box (only when there is one) → 60-second read
  (5 ranked items) → 1 Market recap, **including sector performance** → 2
  Equities and earnings (LEAD, **single stocks only**) → 3 Macro, policy and
  rates (condensed; policy-rate table + prose) → 4 Commodities and FX (hard
  assets + FX only) → 5 Derivatives, volatility and positioning (condensed,
  no credit) → 6 The day ahead → Annex A (assumptions, status, and the full
  record of any correction) → Annex B (what could not be verified) → Annex C
  (sources) → Method note. **Do not duplicate the day-ahead calendar as both
  a prose paragraph and the Section 6 table.** **Lesson from edition 76,
  reused successfully at editions 77-87: the Section 6 day-ahead table
  should not re-state information that's already in Section 3's policy-rate
  table either** — when many central-bank decisions fall in the same forward
  window, list them as one consolidated row pointing back to Section 3's
  table (current rates, exact dates) rather than repeating each bank's
  current rate across both sections. Edition 87 reused the same merged-row
  pattern (one row for the central-bank-decisions cluster in late Jan/early
  Feb 2027).
- **The disclosure box is a correction box.** What stays on page 1 is
  **corrections only**: a figure published in an earlier EDITION'S PDF that
  turned out to be wrong, or a premise-level correction. **Omit the box
  entirely on an edition that corrects nothing**, which will be most of them.
  Editions 54 through 67, 69 through 78, and 80 through 86 all omitted the
  box. Edition 79 used the box to correct edition 78's wrong claim about
  Huang's testimony transcript; **edition 87 used the box again, to correct
  edition 86's sector-breadth miscount (see the dedicated Standing Facts
  entry on the breadth-miscount trap).**
- **All sector and ETF material belongs to Section 1 — by request since
  edition 49.** Section 1 keeps its snap-grid tiles and recap paragraph and
  gains the sector-ETF chart plus the narration of how each sector did in
  the session. **Section 2 is purely single-stock**.
- **Section 3 carries a central-bank policy-rate table.** Columns: **Central
  bank | Policy rate | Last change | Next decision**. The Fed goes first,
  then whichever of the BoE, BoJ, ECB, SNB, Norges Bank, Riksbank, RBA, BoC
  and Banxico the window actually touches — eight to ten rows is the working
  range. Editions 54 through 87 have all run the same full 10-row table —
  three cells (BoE, Norges Bank and Banxico's own "next decision" dates) are
  currently unavailable and correctly marked so rather than dropped, per the
  Annex B convention: a row with an unavailable cell still gets printed, not
  dropped.
- **Charts: two fixed, a third only when earned — changed at edition 49.**
  The **sector-ETF performance chart always goes in Section 1**, and the
  **single-stock movers bar always goes in Section 2**. Neither may
  duplicate a table. A **third chart is allowed only when positioning or
  volatility is genuinely the day's dominant story** and goes in the section
  it belongs to. Editions 79 through 82 and 84 through 87 did not use one;
  edition 83 did (the CFTC positioning chart). **The CFTC's Wed 16 Dec
  futures-data report was confirmed not yet published as of edition 87's
  cutoff (due Fri 18 Dec) — no third chart possible this edition regardless
  of story weight.** The next CFTC-data opportunity is likely edition 88's
  window, once that report posts.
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
  through 87.
- Where sources disagree, use the more authoritative one **and** disclose
  the disagreement. AP's "How major US stock indexes fared" and the Reuters
  market wrap are normally the most reliable for index closes — but check
  they're actually indexed for the target date before relying on them. The
  AP-wire-via-aggregator-mirror pattern (krmg.com, lanacion.com.ar, wtop.com,
  thetelegraph.com, etc.) worked directly again at edition 87, cross-checked
  against SPY/QQQ/DIA/IWM ETF tracking AND against arithmetic consistency
  with the prior edition's own published close — no disagreement found by
  any of the three checks.
- Watch for date confusion: aggregators routinely republish the prior
  session's data under the current date, and search-engine results can
  surface a different YEAR's coverage of what looks like the same calendar
  date. Always check a dated article's own claimed magnitude AND direction,
  and its stated YEAR, against the underlying price-history table or primary
  filing, not just its date. **Edition 87 reinforced this with a live
  example: generic web search repeatedly surfaced the PRIOR YEAR's (Dec
  2025) coverage of the same central banks' December meetings when searching
  for the 2026 decisions — always check the stated year explicitly, not just
  assume the most prominent result is current, and prefer a direct fetch of
  a primary source's own dated page/press release over a generic search
  when the search results skew toward stale years.**
- Run a dedicated verification pass on any figure two research passes
  disagree on, or any single surprising/highly-consequential finding, before
  publishing. Edition 87 applied this to all four "Super Thursday" central-
  bank outcomes (independently re-confirmed via direct fetches/searches
  outside the original research passes, given the scale of the day's news)
  and to the session's own index closes (independently re-confirmed via a
  direct AP-wire-mirror fetch).
- **Premarket is not the close, and the close is not the after-hours
  earnings reaction — and an after-hours reaction does not necessarily hold
  into the next regular session.** Oracle remains the clearest multi-edition
  example on record, now extended to FOUR consecutive sessions: Monday's
  regular close ($98.60), Monday's muted AH reaction (+1.37%), Tuesday's much
  larger regular-session extension (+9.86%), Wednesday's further extension
  (+3.79%), and Thursday's further extension again (+6.75%) are five
  distinct, non-contradictory price points across four sessions — easy to
  conflate if not read carefully.
- **FX cross-vendor status and the CBOE feed's failure-pattern history are
  both tracked in ONE place each under Standing Facts above.**
- Cross-check every inline `[n]` reference against Annex C (and vice versa)
  programmatically once source counts climb past approx. 30 — **and
  regardless of count whenever any table cell cites more than one source, or
  whenever ANY bullet/prose sentence cites more than one source**. Edition 87
  landed 27/27 clean on its only `check_refs.py` invocation, with zero
  combined-sup-tag and zero `</td><sup` instances found by the dedicated
  greps either. Re-run `check_refs.py` after every fix, not just once at the
  end.
- Run `grep -c '~' briefing.html` before rendering (expect 0). **Edition 87
  found zero stray tildes on the first check**, breaking a two-edition streak
  of catching one (85, 86) — see the dedicated Standing Facts entry. This now
  stands at 6 of the last 32 editions needing a fix pass.
- **When a company's actual reported earnings figures are unobtainable via a
  name search or the company's own IR site, go STRAIGHT to a direct SEC
  EDGAR CIK-based 8-K lookup rather than treating it as a fallback of last
  resort.** Edition 87 used this again for Jabil (CIK 0000898293) and Rubrik
  (CIK 0001943896, confirmed no new filing).
- **When a Federal Register document keeps truncating on a single long
  fetch, retry as a paginated/ranged fetch of the API endpoint rather than
  the same long fetch again.** Not needed at editions 82 through 87.
- **A primary document (a court opinion, a central bank's own press release,
  an official calendar page) is directly fetchable far more often than this
  report used to assume — don't settle for "consistent secondary coverage"
  if a primary document is plausibly reachable.** Edition 87 reused this
  discipline: the BoE's own Monetary Policy Summary page and Riksbank's own
  2027 calendar page were both fetched directly and resolved live questions
  outright, while the ECB's and Banxico's own sites proved less directly
  reachable this edition (404s/redirects), requiring strong multi-outlet
  secondary corroboration instead — a reminder that this technique's success
  rate varies institution to institution and edition to edition, so always
  attempt the direct fetch first but have a cross-corroboration fallback
  ready.
- **NEW at edition 78 — when trimming a CSS multi-column Annex block
  (`.cols2`/`.cols3`) for page budget, cut actual words/characters from the
  remaining entries, not just the count of entries.** **Reused again at
  edition 87**: Annex A/B bullets were shortened in wording (not just reduced
  in count) to resolve the session's Method-note-alone phantom-stranding
  case, converging in only two renders.
- **NEW at edition 79 — before trimming a stranded Annex block any further,
  check first for bullets that merely restate a table Note cell or an inline
  prose sentence found elsewhere in the document; cut these outright rather
  than just shortening their wording.** Not needed in this specific form at
  edition 87 (the fix was wording trims across existing, non-duplicate
  bullets, same as 85/86) — worth re-checking for duplication first anyway
  before assuming a wording trim is the only lever.
- **NEW at edition 80 — a "phantom stranding" (only a small trailing element
  falls to the next page despite ample visible white space remaining) is a
  DIFFERENT failure shape from a genuinely overflowing column block, and
  needs a correspondingly smaller fix.** Edition 87 reconfirms the
  editions-85/86 finding that THIS specific sub-variant (Method note alone
  stranding) responds reliably to ordinary Annex A/B wording trims, now
  three occurrences running, in contrast to edition 83's harder variant
  which needed a chart figsize shrink instead. Try the cheaper fix (wording
  trim) first; escalate to a chart/CSS change only if it fails.

## Known-hard-to-source (expect to mark unavailable, or use the workaround below)
- **VVIX, VIX9D, VIX6M, SKEW, MOVE index, CBOE daily put/call ratio:** try
  CBOE's own `cdn.cboe.com` (redirects to `cdn-api.cboe.com`) delayed-quotes
  JSON endpoint first, under the `quotes/` path with a leading underscore
  (e.g. `_VIX.json`). The feed's exact failure/access pattern keeps changing
  edition to edition — see the dedicated Standing Facts entry for the
  current (cookie-capture via raw `curl`, not WebFetch) behavior, clean for
  a TWELFTH straight edition at 87. **Edition 87's own session (CBOE feed,
  Thursday 17 Dec close):** VIX 20.38 -14.26%, VIX9D 19.48 -16.22%, VIX3M
  22.01 -10.20%, VIX6M 23.34 -6.97%, VVIX 92.99 -6.91%, SKEW 141.01 +1.07%.
  The term structure held clean, monotonic contango throughout despite the
  session's dense event calendar; the feed's own `price_change_percent`
  field matched the hand-computed figure exactly on all six series, a FOURTH
  straight clean match.
- **Dated GICS 11-sector tables / same-day sector performance:**
  Stockanalysis.com's ETF price-history pages return same-day closing price
  and % change for the SPDR Select Sector ETFs — the standing default.
  **Edition 87 fetched all 11 directly again** (11 of 11 closed higher, a
  clean sweep — only the second logged in this report's history):
  Technology (XLK) +5.71% led by a wide margin, followed by Energy (XLE
  +2.62%), Industrials (XLI +2.20%), Communication Services (XLC +2.13%),
  Financials (XLF +2.03%), Utilities (XLU +1.81%), Consumer Discretionary
  (XLY +1.79%), Materials (XLB +1.11%), Real Estate (XLRE +1.03%), Health
  Care (XLV +0.83%) and Consumer Staples (XLP +0.34%).
- **NYSE/Nasdaq closing breadth:** not obtainable as an official statistics
  table. The "X of 11 sectors closed higher" sector-ETF read remains the
  best available breadth proxy (**11 of 11 at edition 87**, a clean sweep —
  see the correction box re: edition 86's own miscounted Wednesday figure,
  now corrected from a stated 9 of 11 to the actual 8 of 11).
- **Dealer gamma:** zerogex.io remains fully unusable (not re-queried in
  depth at edition 87, consistent with prior editions' notes), extending its
  failure streak further. **optioncharts.io and unusualwhales.com both
  continued to publish usable, dated single-name options data at edition
  87** (call/put ratios and 30-day IV for NVDA, AMD, AVGO, SMCI, DELL, HPE,
  ORCL and ANT) — marketrebellion.com, by contrast, served only stale cached
  content (nothing newer than April 2024) and was unobtainable this
  edition; treat marketrebellion.com's availability as inconsistent edition
  to edition rather than a reliable standing source.
- **Official CME FedWatch probabilities:** NOT attempted at editions 82
  through 87 — still moot/dormant until the Jan 26-27 2027 FOMC meeting
  approaches (now approx. 5-6 weeks out). Resume active tracking (DeFi Rate
  as the standing primary read) once within approx. 2-3 weeks of that
  meeting.
- **Official CME/ICE/Comex settlement prices:** frequently unobtainable via
  direct fetch; not attempted at edition 87. **westmetall.com (LME copper) at
  edition 87**: cash $11,892.50/t (+2.20%), 3-month $11,962.00/t (+2.24%) —
  Wednesday's cash anchor matched edition 86's own published figure exactly,
  a clean anchor confirmation (no vendor-mismatch trap on this exchange-
  direct source, unlike the retail commodity aggregators this edition). No
  confirmed driver for the fresh move.
- **Official Treasury par yields:** RESOLVED at edition 81, confirmed clean
  for a SEVENTH straight edition at 87 via home.treasury.gov's own daily
  par-yield-curve table (2yr 4.81%, 10yr 4.99%, 30yr 5.38% for 17 Dec, up
  10bp/9bp/8bp across the curve from Wednesday's 4.71%/4.90%/5.30% anchor,
  which matched exactly) — the standing first-class source ahead of FRED.
- **CFTC CoT:** publishes under the new (edition-86-announced) TWICE-weekly
  cadence (Monday data the following Wednesday, Wednesday data the following
  Friday), confirmed via CFTC press release 9336-26. CFTC's standard web
  page remains Cloudflare-challenge-blocked; CFTC's own public Socrata API
  (publicreporting.cftc.gov, dataset `gpe5-46if`) remains the reliable
  default workaround. **Edition 87 confirmed the Wednesday 16 Dec
  futures-data report is NOT YET published as of this edition's cutoff**
  (due Friday 18 December 2026, 3:30pm ET) — the most recent available data
  remains the 14 Dec (Monday) report covered at edition 86.
- **GBP/USD, EUR/USD, USD/JPY, DXY cross-vendor status — see the dedicated
  Standing Facts entry.** Edition 87: DXY 106.03 (-0.55% raw, approx. -0.26%
  rebased), EUR/USD 1.0724 (+0.53%), GBP/USD 1.2790 (+0.26%), USD/JPY 161.53
  (-0.43%), all Investing.com, used as primary via the internal-DXY-
  consistency diagnostic (Yahoo's own set again contradicted its own DXY
  read) — Yahoo now the outlier in 11 of the last 13 tracked editions.
- **Gold/silver clean close on a non-event day:** USAGOLD remains a confirmed
  permanent standing gap, not attempted since edition 39. **Edition 87 found
  the vendor-retroactive-revision trap recurring on gold and silver again
  (5th of the last 6 tracked editions affected)** — see the dedicated
  Standing Facts entry for the full account, including the new DXY-level
  wrinkle.
- **China CPI/PPI (monthly), China Q3 GDP, US GDP/PCE/import-export
  prices/industrial production, University of Michigan consumer sentiment,
  China's October PMI, the November 2026 Philadelphia Fed survey, Q3 2026
  GDP second estimate + corporate profits, October 2026 durable goods
  orders, the 25 Nov 2026 Beige Book, the November 2026 Richmond Fed
  Manufacturing Index, the November 2026 ISM Manufacturing PMI, the November
  2026 ISM Services PMI, October 2026 factory orders, November 2026 CPI,
  November 2026 retail sales, and now November 2026 industrial production
  plus the December Philadelphia Fed Manufacturing Index (both resolved at
  edition 87):** all closed threads — see Standing Facts above. **November
  export prices remain secondary-sourced only — open for edition 88 to
  primary-confirm via bls.gov.** Jobless claims (week ended 12 Dec) resolved
  at edition 87 via multi-outlet corroboration (primary dol.gov document
  unparseable this time). UMich final December sentiment and the Conference
  Board's Leading Economic Index (November) are both due Friday 18 Dec 2026
  — likely edition 88's window.
- **Henry Hub natural gas:** the front-month contract remains **NGF7
  (January)**, confirmed still front-month at edition 87 — no roll yet (next
  roll not due until approx. 29 December 2026). **Edition 87: approx. $3.625
  (-7.6%, rebased to this report's own published Wednesday figure after a
  vendor mismatch) — the first genuine driver candidate in 5+ sessions: a
  Thursday EIA weekly storage report showed a 55 Bcf draw leaving stocks
  approx. 219 Bcf (+6.2%) above the five-year average, though no dated
  article was found explicitly confirming this as the session's cause
  (treated as plausible context, not a confirmed driver).**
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
  34, updated with fresh data at editions 78, 83 and 86 — see the dedicated
  Standing Facts entry; the next fresh data point (Wed 16 Dec futures data)
  was confirmed not yet published as of edition 87's cutoff.
- **Named-desk confirmation of individual index-fund passive-flow figures**
  tends to come from independent research Substacks/blogs rather than a
  sell-side desk by name — treat as citable but note it's not a
  bulge-bracket named source.
- **Analyst price targets on NVDA/AMD/AVGO:** the dry spell fully closed out
  as of edition 84. No new dated action was found on any of the three at
  edition 87 beyond the Lutnick-hearing market reaction itself (a price
  move, not a fresh analyst note).
- **Single-aggregator-only movers lists need individual verification.**
  Edition 87 continued this discipline, individually re-verifying each
  tracked ticker via stockanalysis.com history tables and SEC EDGAR
  CIK-based lookups; this edition produced the closest-ever ticker-price
  near-miss on record (Rubrik $119.68 vs. Oracle $120.01, approx. 0.28%
  apart) — both correctly attributed after individual verification. See the
  dedicated "Two header details" entry.
- **The DOL's weekly initial-jobless-claims release document** — a direct
  fetch SUCCEEDED at edition 82 but **returned unparseable content again at
  edition 87** (not re-tested at editions 83-86 since no release fell in
  their windows) — this source's direct-fetch reliability has now proven
  inconsistent rather than durably fixed. Try the direct dol.gov path first
  at edition 88 regardless, keeping Trading Economics and investinglive.com
  ready as the fallback.
- **federalregister.gov's direct search interface remains blocked**
  (first logged at edition 48). **The Federal Register's own developer API
  (`federalregister.gov/api/v1`) remains the clearly-established first
  approach whenever the search UI is blocked.** Not needed again at editions
  82 through 87.
- **SEC EDGAR's `cgi-bin/browse-edgar` company-search page (filtered by CIK
  and form type 8-K) is a highly reliable, fast way to confirm both WHETHER
  a company has reported on a given date and to find the accession number
  for the underlying exhibit — though a NAME search can still miss a filing
  a CIK search would find, or worse, return a different (legacy/inactive)
  entity's CIK entirely.** Edition 87 used it again for Jabil (CIK
  0000898293) and Rubrik (CIK 0001943896, confirmed still no new 8-K since
  30 Nov — now an 11th straight unexplained session).
- **ECB's current policy rate — now LIVE again after this edition's hike**
  (deposit 2.75%, main refi 2.90%, marginal lending 3.15%, effective 23 Dec
  2026), confirmed via cross-corroborated secondary sourcing (babypips.com,
  eunews.it, tafs.uz, archynewsy.com) rather than a direct ecb.europa.eu
  fetch, which returned 404s/redirects this edition. **The Council's next
  meeting date (approx. 4 Feb 2027) remains secondary-sourced only — open
  for edition 88 to confirm via ecb.europa.eu's own calendar if it becomes
  directly reachable.**
- **NFIB Small Business Optimism Index:** nfib.com returned HTTP 403 at
  edition 62; Trading Economics worked as a fallback, carrying the October
  reading (97.8). Not re-attempted since (no new monthly release inside any
  recent window).
- **Banxico's current rate and next policy-decision date:** HELD at 6.25% on
  17 Dec 2026 (4-1 vote, Heath's final dissent) — see the dedicated Standing
  Facts entry. **The next decision date and Heath's successor both remain
  unsourced — open for edition 88 (Annex B).**
- **Riksbank's December vote split and next decision date:** the vote split
  from the 16 Dec hold remains unpublished (minutes due 22 Dec 2026); the
  next decision date is **RESOLVED at edition 87** (meeting 2 Feb 2027,
  decision 3 Feb 2027, via riksbank.se directly) — closing a standing open
  thread.
- **A primary Supreme Court slip opinion is directly fetchable when a case
  name and docket number are known: `supremecourt.gov/opinions/<term>pdf/
  <docket>_<hash>.pdf`, readable via `pdftotext`.** Technique proven at
  edition 81; not needed again through edition 87, but kept in mind for any
  future legal/regulatory thread where a specific case is identifiable.
- **An official body's own calendar/schedule page, fetched directly, can
  resolve a long-unconfirmed date thread.** Proven repeatedly (SCOTUS at 81,
  Banxico and the Lutnick format at 82, Riksbank and the ECB timing at 86).
  **Edition 87 reused this again for the BoE (its own Monetary Policy
  Summary page, fetched directly, confirmed the 5-4 hold outright) and for
  Riksbank's own 2027 calendar (confirmed the next decision date outright)**
  — but the ECB's and Banxico's own sites both proved less directly
  reachable this time (404s/redirects), needing strong secondary
  corroboration instead. **Standing guidance reinforced, with a caveat added
  this edition: try the direct fetch first, but success rate varies
  institution to institution and is not guaranteed even for a body that has
  worked directly in a prior edition.**
- **Oracle's own investor-relations press releases, hosted on q4cdn.com and
  linked from the JS-rendered investor.oracle.com landing page, ARE directly
  fetchable once the underlying PDF/exhibit URL is located.** Not needed
  again at edition 87 (Oracle's core figures are fully settled); the
  technique remains available for any future earnings-release sourcing
  problem of the same shape.

## Production notes (technical)
- Charts: matplotlib → PNG, referenced from HTML. **Figsize should scale to
  the chart's category count, not use one fixed size for everything.** Use
  `(9.8, 1.55)` as the baseline for an 11-category sector-ETF-proxy panel,
  but **default to `(9.8, 1.75)` for any 11-category sector panel going
  forward**, per the theory (confirmed across many editions since 83) that
  the trigger is category count, not value clustering. **Default to
  pad_frac=0.30** for the sector-ETF panel regardless of height. For a
  movers chart with a tight cluster of large positive values (edition 87: 10
  categories, largest-to-second-largest ratio approx. 1.01x), pad_frac 0.18
  rendered cleanly on the first attempt — continue trying pad_frac in the
  0.18-0.30 range from the start depending on how tightly clustered the
  values are. **Always render and visually inspect (via the Read tool) the
  actual PNG at or near full resolution before embedding it** — edition 87's
  two charts both rendered clean on the first attempt with no label overlap
  and correctly cited Annex C source [2] in both axis labels, re-checked
  against the final numbering as the edition-86 lesson requires.
- **Capped-outlier label-overlap fix (from edition 45):** shorten the
  per-bar suffix to a single trailing asterisk and add one footnote to the
  chart's x-axis label instead. No edition since 45 has actually needed
  outlier capping, including edition 87's approx. 1.01x ratio (the tightest
  cluster logged in recent memory, needing no special handling at all).
- **A grouped (two-series) horizontal bar chart — needed for the CFTC
  Asset-Manager-vs-Leveraged-Funds positioning chart — requires custom chart
  code.** Built at editions 44, 49, 54, 65, 78, 83; **not needed at editions
  84 through 87** (fresh CoT data did not exist/was not yet published inside
  any of these four editions' windows, or was not the day's dominant story).
  A figure-level legend (`fig.legend(...,
  loc="lower center", bbox_to_anchor=(0.5, 0.0))` combined with
  `fig.tight_layout(rect=(0, 0.12, 1, 1))`) remains the pattern to reuse next
  time a fresh CoT report becomes the dominant story — next opportunity
  (Wed 16 Dec futures data) is due Friday 18 December 2026, likely edition
  88's window.
- PDF: HTML → Chromium print-to-PDF via Playwright. Launch Chromium with an
  explicit `executablePath` and `--no-sandbox`. Do not run `playwright
  install`.
- Set margins in **exactly one place** — either the CSS `@page` block or the
  Playwright `page.pdf()` margin option, never both. Edition 87 used the
  established `page.pdf()`-only pattern again with no issue.
- **At most ONE forced `page-break-before` in the whole document:
  immediately before Annex A — and on a spillover edition, none at all.**
  **Edition 87 was a spillover edition** (sections 1-6 ran past page 3 and
  into page 4) — the forced `pagebreak` div was deleted and the document
  re-rendered, but that alone produced a Method-note-alone phantom-stranding
  case on page 5; trimming Annex A/B wording (not a further CSS or structural
  change) resolved it on the very next render — only two renders total,
  faster than editions 85/86's three each. **Checklist reminder: run `grep
  -c 'class="pagebreak"'` right after drafting, before the first render** —
  the count should be 1 (non-spillover) or 0 (spillover).
- **MAJOR LESSON from edition 60, reinforced repeatedly since: a CSS
  multi-column block can strand ANY of Annex A, B or C, the specific culprit
  varies edition to edition, and the highest-leverage fix also varies.**
  Edition 87's culprit was the Method note alone (a tiny trailing element),
  the SAME shape as editions 85 and 86 — and the SAME fix worked again
  (trimming Annex A/B wording), now THREE straight occurrences of this exact
  sub-variant resolving the same way. `column-fill`'s default (`balance`)
  remains the right choice; the `auto` experiment from edition 60 remains
  reverted.
- **Every table's header row goes in `<thead>`, so a table that runs onto a
  second page repeats its header there.** The stylesheet carries
  `table thead { display:table-header-group; }` and `table tr
  { break-inside:avoid; }`.
- **A markup-correctness trap, logged at edition 47: nest every
  `<sup class="ref">` tag inside a `<td>...</td>` pair, never as a sibling of
  one inside a `<tr>`.** Editions 55 through 87 all ran the proactive grep
  and found zero instances, a THIRTY-THIRD consecutive clean sweep.
- **A DIFFERENT, newly-caught markup trap at edition 81: never combine two
  citation numbers inside one `<sup class="ref">` tag.** `check_refs.py`'s
  regex only matches one bracketed number per tag, so a combined tag
  silently fails to register either citation as "used." Clean again at
  edition 87 (a FOURTH straight clean edition after edition 83's severe
  recurrence) — keep running the dedicated grep unconditionally every
  edition regardless of recent streak length.
- Always verify the render: `pdftoppm -png -r 100` (or similar) and actually
  read the page images before delivering. **Edition 87 needed only TWO
  renders to converge**: the first (forced pagebreak still present) came
  back at 5 pages with sections 1-6 spilling onto page 4 and the annex
  pushed to page 5; deleting the pagebreak div alone still left the Method
  note stranded alone on page 5 — this was diagnosed from the first render's
  failure shape and fixed in the SAME edit pass as deleting the pagebreak
  (trimming Annex A/B wording at the same time, rather than as a separate
  third render), producing a clean 4-page result on the second render.
  Final source count 27/27 clean, zero stray tildes, zero combined-sup-tag
  and zero `</td><sup` instances. Recent render-count history: 84 one
  render; 85 two renders (spillover + a lighter phantom-stranding fix via
  Annex A bullet cuts); 86 three renders (spillover + the same lighter
  phantom-stranding shape as 85, fixed via wording trims, plus one
  confirmatory re-render for a chart-citation fix); 87 two renders
  (spillover + the same phantom-stranding shape a third time, fixed in the
  same pass as deleting the pagebreak) — the fastest convergence of the
  three phantom-stranding editions, suggesting the fix is now well enough
  understood to apply pre-emptively alongside the pagebreak deletion rather
  than as a separate diagnostic step.

### Working settings (current baseline — retightened at edition 39 under
genuine evidence of overflow; confirmed stable across many editions'
genuinely different content volumes. Treat as the durable default; the lever
to pull on a high-volume or overflowing day is first checking for duplicated
content across sections, then merging/trimming redundant content, then
considering a citation-count-AND-wording reduction or cutting a third chart
entirely — not loosening the CSS further.)
- Letter size. Body **8.0pt** / line-height **1.20**, serif; `p`
  margin-bottom **2.4px** (matching the template baseline; editions 82
  through 87 all used this unchanged — content/annex/chart fixes, not CSS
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
  reused at editions 77-87: when many central-bank decisions cluster in
  the forward calendar, consolidate them into one Section 6 row rather than
  repeating Section 3's per-bank detail.** An optional "Commodities &amp; FX
  levels" table (combined commodities/FX/Treasuries, 10-17 rows) is the
  standing default primary table for Section 4. **Edition 87 used 12 rows**
  (WTI, Brent, Henry Hub, gold, silver, LME copper cash and 3-month, DXY,
  EUR/USD, GBP/USD, USD/JPY, combined Treasury row).
- **Edition 87 needed only two renders to converge** — a spillover case
  compounded by the same Method-note-alone phantom-stranding sub-variant as
  85/86, resolved via Annex A/B wording trims applied in the same pass as
  deleting the pagebreak div, reinforcing yet again that page pressure
  tracks how the draft was written more than how much news there was to
  cover (this was, by research volume, an exceptionally busy edition: four
  central-bank decisions in one day, a high-profile Senate hearing, a
  resolved analyst-attribution dispute, a corrected prior-edition error, and
  an 11-of-11-sector clean sweep, all on top of the standing Rubrik/RH/
  Costco/Ciena threads). Resist the temptation to tighten the CSS baseline
  further in response to any single edition's render count or page shape.

**Chart selection guidance.** Placement is not editorial for the first two
charts:

- **Sector-ETF performance chart → Section 1 (Market recap), every
  edition.** Same-day closes by default. **Edition 87 used a single-day
  bar**: 11 of 11 sectors higher (a clean sweep, up from Wednesday's
  corrected 8 of 11 — see the correction box), Technology (+5.71%) led by a
  wide margin, Consumer Staples (+0.34%) the smallest (but still positive)
  gainer. Used the default taller 1.75in figsize from the start and
  rendered cleanly.
- **Single-stock movers bar → Section 2 (Equities), every edition.**
  **Edition 87 used 10 categories** (NVDA, AMD, SMCI, DELL, AVGO, JBL, ORCL,
  CIEN, HPE, RBRK) — spanning the Nvidia/chip complex's Lutnick-hearing
  relief rally, Jabil's and Oracle's continued post-earnings extensions,
  Ciena's own second unexplained session, and Rubrik's 11th unexplained
  session; Birkenstock, RH and Costco were covered in prose/table but not
  the chart itself, consistent with the 10-category convention.
- **A third chart only when positioning or volatility is genuinely the
  day's dominant story**, never to fill a page:
  - Fresh CFTC CoT data → the ES/NQ/RTY asset-manager-vs-leveraged-funds
    positioning chart, in **Section 5**. Built at editions 24, 34, 39, 44,
    49, 54, 65, 78, 83. **Not needed at editions 84 through 87** — the Wed
    16 Dec futures-data report was confirmed not yet published as of
    edition 87's cutoff. The next opportunity (due Fri 18 Dec 2026) is
    likely edition 88's window.
  - A single dominant earnings print with a clean, well-sourced
    implied-vs-realized-move story → a three-bar implied/historical-average/
    realized move chart in **Section 2**. Not used at editions 55 through
    87 — no edition in this stretch has sourced clean implied-vs-realized
    data for a single dominant earnings print.
  - A holiday/preview edition with no fresher data → VIX futures term
    structure with event annotations, in **Section 5**. Not used at
    editions 55 through 87 — edition 87's own sharp VIX-complex decline
    (a vol-crush despite the dense event calendar) was judged better served
    in prose alongside the session's clearly dominant broad-rally/
    Lutnick-hearing/Super-Thursday storylines.

**Edition 88 (expected to cover whichever NYSE session(s) the next trigger's
window reaches — most likely Friday 18 December 2026's session, in which the
BoJ decides (day 2), quad/triple witching occurs with the December quarterly
index rebalance taking effect the following Monday, the CFTC's twice-weekly
CoT report covering Wednesday 16 Dec futures data is due, and UMich final
December sentiment plus the Conference Board's Leading Economic Index (Nov)
are both due).** Edition 87 saw a historic risk-on reversal (11 of 11 sectors
higher, up from a corrected 8 of 11) powered by a broad AI/chip-complex
rally following Lutnick's public Senate testimony producing no fresh
de-rating; "Super Thursday" delivered three holds (BoE, Norges Bank,
Banxico) and one hike (ECB, its third of 2026, tied to an energy shock);
Rubrik's unexplained streak reached an 11th session with the closest-ever
ticker-price near-miss (vs. Oracle) correctly resolved; Birkenstock's
standing analyst-attribution dispute closed in UBS's favor; a prior
edition's own sector-breadth miscount was caught and corrected; the
vendor-retroactive-revision trap recurred with a new DXY-level wrinkle; and
the Method-note-alone phantom-stranding pattern recurred for a third
straight edition, converging faster than before. Verify directly rather than
assuming:
- **The Bank of Japan's actual Friday 18 Dec decision** — a Reuters poll of
  70 economists unanimously expects a 25bp hike to 1.50%, but get the real
  outcome, not the forecast.
- **Quad/triple witching's actual market impact** and the December
  quarterly index rebalance effective the following Monday.
- **The CFTC CoT report covering Wednesday 16 Dec futures data**, due Friday
  18 Dec 2026, 3:30pm ET — likely just inside or just outside edition 88's
  cutoff depending on trigger timing; check whether it has actually posted
  before citing it.
- **UMich final December consumer sentiment and the Conference Board's
  Leading Economic Index (November)** — both due Friday 18 Dec, no figures
  sourced yet.
- **The BoE's, Norges Bank's and Banxico's own next scheduled decision
  dates** — all three remain unsourced (Annex B); also Banxico's successor
  to Deputy Governor Heath (his term ends 31 Dec 2026).
- **November 2026 housing starts and building permits** — secondary sources
  gave contradictory figures and the Census Bureau's own release could not
  be read cleanly at edition 87; get a clean primary figure.
- **November export prices** — still secondary-sourced only; try bls.gov
  directly.
- **Whether Thursday's oil/gas/gold moves acquire a confirmed, dated
  driver** — none was found at edition 87 despite plausible context (an EIA
  storage report for gas, an ongoing Middle East tension backdrop for oil).
- **Whether the DXY-level/FX-crosses internal inconsistency (new at edition
  87) recurs or was a one-off.**
- **RH's bounce** — does it extend a third session or fade; no new price
  target or company-specific news found at edition 87.
- **Costco's and Ciena's continuing drift** — still no driver for either
  after 7+ and 2 sessions respectively.
- **Rubrik's now-11-straight-session unexplained streak** — keep checking
  EDGAR directly (CIK 0001943896).
- **Any US government readout or confirmed truce-extension action on the
  Trump-Xi G20 dinner** — still pending after two straight editions of
  direct checking against whitehouse.gov.
- **Any follow-up from Nvidia's board, GC Tim Teter or Commerce ahead of
  the 29 Jan 2027 deadline Committee Chair Scott set**, and whether Jensen
  Huang's written statement on Nvidia's AI-system-ownership plan becomes
  directly readable (only semi-primary coverage of it was found at edition
  87).
- **The Riksbank's December board vote split** — minutes due 22 Dec, likely
  still outside edition 88's window.

Dates to hold on to (edition-to-session mapping: 85 published Wed 16 Dec,
covering Tue 15 Dec; 86 published Thu 17 Dec, covering Wed 16 Dec; 87
published Fri 18 Dec, covering Thu 17 Dec — all single-session windows).
US government funding: RESOLVED (CR to 19 Mar 2027, signed 12 Dec 2026 — no
tracking needed until that date approaches). BoJ decides (day 2) 18 Dec 2026;
quad/triple witching and Dec quarterly index rebalance 18 Dec 2026 (effective
the following Monday); CFTC CoT report (16 Dec futures data) due 18 Dec 2026;
UMich final Dec sentiment and Conference Board LEI (Nov) due 18 Dec 2026;
NYSE early close (1:00pm ET) 24 Dec 2026; Christmas (NYSE closed) 25 Dec
2026, now 7 days out; Riksbank December meeting minutes due 22 Dec 2026; Q3
2026 GDP third estimate due 23 Dec 2026; USTR hearing-request deadline 5 Jan
2027; next FOMC meeting 26-27 Jan 2027; next BoC meeting 27 Jan 2027; USTR
excess-capacity ITC hearing 25 Jan 2027; Nvidia-related further Senate
testimony sought by 29 Jan 2027; next RBA meeting 8-9 Feb 2027; Riksbank's
next decision 3 Feb 2027 (meeting 2 Feb); ECB's next meeting approx. 4 Feb
2027 (secondary-sourced); Lagarde expected to step down 7 Feb 2027 (one
source said 8 Feb); SNB's next assessment 18 Mar 2027.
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

**The spec carried into edition 87 was over the 100,000-byte threshold
(132,075 bytes) — this run (producing edition 87's own carried-forward spec)
condenses the log again.** This run folds edition 85 into the mega-block
(now "Editions 1-85"); edition 86's own full-detail entry is condensed down
to a medium paragraph; edition 87 is added in full detail. There is no
maximum size; condensing is housekeeping done by the run itself, not a check
to pass.

**Editions 1–85 (condensed):** established the format (edition 1 baseline;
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
27/27 sources clean. **Edition 85** (Wed 16 Dec, covering Tue 15 Dec): a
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
to two); 28/28 sources clean, one stray tilde caught and fixed.

**Edition 86 (condensed)** — Thursday 17 December 2026, covering Wednesday 16
December 2026's full session (single-session window). No monthly audit due.
A sharp, broad risk-on reversal — the sector-breadth count this edition's
own correction box now corrects from a published "9 of 11" to the actual
**8 of 11** sector ETFs higher, up from Tuesday's 0 of 11 — led by Technology
(XLK +2.99%). S&amp;P 500 6,974.08 (+1.2%), Dow 47,916.42 (+0.4%), Nasdaq
Composite 23,448.50 (+1.5%), Russell 2000 2,606.77 (+0.8%), all cross-checked
cleanly against edition 85's own published Tuesday closes. Jabil's (JBL)
Q1 FY2027 beat-and-raise was the session's largest single-stock mover
(+20.99% to $287.42, SEC-EDGAR-confirmed), with a broad, largely uncatalyzed
rebound across the AI/cloud/hardware complex (Ciena +13.68%, AMD +9.30%,
Supermicro +9.25%, Dell +8.18%, HPE +4.03%, Nvidia +3.41%, Broadcom +3.07%).
Oracle extended its post-earnings pop a second session (+3.79% to $112.42)
and this edition finally obtained its primary RPO figures (Q2 FY2027 RPO
$638bn vs. Q1's $664bn, approx. -3.9% q/q), closing a three-edition-old open
thread. Rubrik rose +6.27% to $113.48, a TENTH consecutive unexplained
session. RH rose +4.66% to $59.01, its first up session after three straight
declines tied to its guidance-cut collapse. Riksbank held its policy rate at
2.00% on 16 Dec, easing its own tightening bias; the ECB's standing 16-vs-17-
Dec decision-timing ambiguity resolved to day 2 (17 Dec); the Trump-Xi G20
dinner produced a partial, one-sided (Chinese-only) readout with no US
readout and no confirmed truce-extension action. November retail sales
printed (headline $748.7bn, "virtually unchanged" m/m, +6.2% y/y), caught via
a general macro-calendar sweep. The vendor-retroactive-revision trap
recurred a 4th time in 5 tracked editions, newly (if lightly) touching oil,
while LME copper and Treasury par yields stayed clean. The VIX complex fell
sharply (-6.42% to 23.77) to an ELEVENTH straight clean CBOE read, with the
term structure returning to clean contango; the CFTC announced a structural
move to twice-weekly CoT publication. Converged in THREE renders (a
spillover case plus the same Method-note phantom-stranding shape as edition
85, fixed via wording trims, plus a confirmatory fourth re-render for a
chart-citation-number fix caught on visual inspection); 21/21 sources clean,
one stray tilde caught and fixed (the same failure shape as edition 85 —
quoting a literal tilde-containing code span rather than describing it in
prose).

**Edition 87 (most recent — full detail)** — Friday 18 December 2026,
covering Thursday 17 December 2026's full session (research window Wed 16
Dec 2026 20:00 ET through Thu 17 Dec 2026 20:21 ET — a single-session
window). No monthly audit due (next falls on the first edition covering a
session on or after 1 January 2027).

**A page-1 correction opened this edition: edition 86's own stated Wednesday
sector breadth ("9 of 11 sector ETFs closed higher") did not match its own
listed sector figures, which sum to 8 of 11 — a drafting-stage miscount, not
a data error, caught via a plain recount cross-checked against a fresh fetch
that matched all 11 of Wednesday's published percentages exactly.** See the
dedicated Standing Facts and "Two header details" entries on this new
sector-breadth-miscount trap.

**A historic risk-on session followed: 11 of 11 sector ETFs closed higher —
only the second clean sweep this report has logged (the first being the
post-Thanksgiving Black Friday rally).** S&amp;P 500 7,196.60 (+222.52,
+3.2%), Dow 48,973.79 (+1,057.37, +2.2%), Nasdaq Composite 24,420.18
(+971.68, +4.1%), Russell 2000 2,667.86 (+61.09, +2.3%) — all four
cross-checked against edition 86's own published Wednesday closes by
point-change arithmetic (exact match), via SPY/QQQ/DIA/IWM ETF-proxy
triangulation, AND via an independent direct AP-wire-mirror fetch
(krmg.com/thetelegraph.com) that matched both the research pass's figures
and the cross-check exactly. AP's own wire called this the S&amp;P's
second-best day of the year and named Nvidia the single biggest index
contributor; the Philadelphia Semiconductor Index rose approx. 8.65%.
Technology (XLK +5.71%) led sector gains by a wide margin, followed by
Energy (XLE +2.62%), Industrials (XLI +2.20%), Communication Services (XLC
+2.13%), Financials (XLF +2.03%), Utilities (XLU +1.81%) and Consumer
Discretionary (XLY +1.79%); Materials (XLB +1.11%), Real Estate (XLRE
+1.03%), Health Care (XLV +0.83%) and Consumer Staples (XLP +0.34%) brought
up the rear but still closed in the green.

**Commerce Secretary Howard Lutnick's public Senate Banking Committee
testimony Thursday morning produced no fresh de-rating catalyst for
Nvidia-linked names, and the broad chip-sector rally that followed was the
session's dominant shape.** NVDA +11.75% to $137.77, AMD +11.60%, SMCI
+10.42% to $25.44, DELL +8.39% to $349.76, AVGO +7.87% to $389.05 all rose
together with Jabil's (+7.16% to $308.00) and Oracle's (+6.75% to $120.01,
its FOURTH straight post-earnings extension session) continuing earnings
extensions and Ciena's own second unexplained surge (+6.62% to $297.93,
following Wednesday's +13.68%). Lutnick defended Commerce's record on Nvidia
chip exports, said BIS "did its job" investigating Megaspeed, said he
expects indictments "very soon," and disclosed approx. 127,000 H200 chips
were sold to China with departmental approval; Committee Chair Scott said
the panel will seek further public testimony from Nvidia's board, GC Tim
Teter and a Commerce under secretary by 29 Jan 2027 — a new live date.
**Rubrik rose +5.46% to $119.68 — re-confirmed via SEC EDGAR (CIK
0001943896, no new 8-K since 30 Nov) — now an ELEVENTH consecutive
unexplained session, and this edition produced the closest-ever ticker-price
near-miss on record (Rubrik $119.68 vs. Oracle $120.01, approx. 0.28%
apart), both correctly attributed after individual per-ticker verification.**
RH rose +1.53% to $59.91, a modest second straight up session within the
broad rally. Costco remained roughly flat (+0.61%), extending its own
multi-session unexplained drift despite two fresh analyst actions (Jefferies
downgrade, TD Cowen target raise) on 14 Dec that provide context but no
driver. **Birkenstock's standing UBS-vs.-Williams-Trading analyst-attribution
dispute is now RESOLVED: the Williams Trading action is confirmed dated 16
Oct 2026 (an older, unrelated action), while UBS's 11 Dec downgrade is the
genuine earnings-linked driver** — closing a dispute that had run since
edition 82.

**"Super Thursday" delivered a split central-bank outcome.** The Bank of
England held Bank Rate at 4.00% on a tight 5-4 vote (four dissents for a
hike to 4.25%), confirmed directly via bankofengland.co.uk. Norges Bank held
at 4.50% as expected (deeper statement detail not retrieved). Banxico held
at 6.25% in a 4-1 vote — Deputy Governor Heath's final dissent before his
term ends 31 Dec 2026. The ECB bucked the hold trend, hiking its deposit
rate 25bp to 2.75% (main refi 2.90%, marginal lending 3.15%, effective 23
Dec) — its third 2026 hike, tied to a persistent energy shock, and expected
to be Christine Lagarde's last full decision before stepping down 7 Feb
2027 (Pablo Hernández de Cos confirmed as successor). **Riksbank's own 2027
calendar RESOLVED a standing open thread: next decision 3 Feb 2027 (meeting
2 Feb).** The Trump-Xi G20 dinner follow-up remains stuck at a partial,
one-sided readout after a second direct whitehouse.gov check found nothing
new. Fresh US data, several caught via a general macro-calendar sweep:
November industrial production -0.1% m/m (Oct revised to -0.4%); the
Philadelphia Fed's December Manufacturing Index fell to 2.3 from 6.3;
November import prices +0.8% m/m/+9.7% y/y (hot, BLS-direct; export prices
secondary-sourced only); weekly jobless claims (week ended 12 Dec) 181,000,
corroborated across multiple outlets after the primary dol.gov document
returned unparseable content (a regression from edition 82's breakthrough).

**Commodities and FX saw the vendor-retroactive-revision trap recur a 5th
time in 6 tracked editions, with a new wrinkle: the DXY index itself
mismatched its own Wednesday anchor even though all three of its major FX
crosses matched exactly.** WTI approx. $80.45 (+2.7% rebased, single-sourced
via Investing.com), Brent $89.66 (+4.04%, no mismatch), Henry Hub approx.
$3.625 (-7.6% rebased, the first driver candidate in 5+ sessions via a
Thursday EIA storage report, not independently confirmed as cause), gold
approx. $3,694.80 (+1.0% rebased) and silver approx. $43.42 (+2.4% rebased)
— LME copper (cash $11,892.50/t +2.20%, 3-month $11,962.00/t +2.24%) and
Treasury par yields (2yr 4.81% +10bp, 10yr 4.99% +9bp, 30yr 5.38% +8bp) both
matched their Wednesday anchors exactly. Oil, gold and Treasury yields all
rose together with equities even as the dollar softened (Investing.com DXY
-0.55%, used as primary via the internal-DXY-consistency diagnostic; Yahoo
again contradicted itself) — an unusual cross-asset combination left
unexplained by any single dated source.

**The VIX complex crushed sharply despite the day's dense event calendar**
(VIX -14.26% to 20.38, VIX9D -16.22%, VIX3M -10.20%, VIX6M -6.97%, VVIX
-6.91%, SKEW +1.07%), a TWELFTH straight clean CBOE-feed read, with the
term structure holding clean, monotonic contango throughout and the feed's
own percent-change field matching the hand-computed figure for a fourth
straight edition. Single-name options activity stayed concentrated in the
AI/chip complex (NVDA/AMD/AVGO/SMCI call/put ratios of 0.56-0.76) and in
Oracle (IV30 cooling to approx. 57%) and Anthropic (IV30 approx. 75%, P/C
ratio 1.22, a shift from the call-skewed positioning noted recently). The
CFTC's Wednesday-16-Dec-futures-data report was confirmed NOT YET published
as of this edition's cutoff (due Fri 18 Dec) — no third chart, consistent
with no fresh positioning data existing yet.

**Converged in TWO renders** — the fastest of the three Method-note-alone
phantom-stranding editions (85, 86, 87): the first draft's forced
`pagebreak` div produced the standard spillover case; deleting it AND
trimming Annex A/B wording in the same pass (rather than as a separate
diagnostic step, having learned the shape from editions 85/86) converged
cleanly to 4 pages on the very next render. 27/27 sources clean on the first
`check_refs.py` run; zero stray tildes (breaking a two-edition streak of
catching one); zero combined-sup-tag and zero `</td><sup` instances. The
sector-ETF panel used the default taller 1.75in figsize and rendered
cleanly at pad_frac 0.30; the movers chart (10 categories, largest-to-
second-largest ratio approx. 1.01x, the tightest cluster on record) rendered
cleanly at pad_frac 0.18 on the first attempt, with both charts' baked-in
citation numbers ([2] in each) visually re-checked against the final Annex
C numbering and found correct.
