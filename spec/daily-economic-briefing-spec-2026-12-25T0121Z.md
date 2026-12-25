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
  run clean for **sixty straight editions (33 through 92)** — settled;
  stop re-confirming this specific rule every edition unless a future edition
  is caught getting it wrong again. Edition 92 read "Friday 25 December 2026,"
  covering Thursday 24 December 2026's half-day session — confirmed correct
  (`date -d "2026-12-25" +%A` = Friday).
- **The window line must start at the given research-window start, not
  earlier.** The reusable phrasing pattern (state the given window bounds
  first, the actual session covered in parenthetical) has now run clean for
  **sixty-four consecutive editions (29 through 92)** — treat as settled, same
  as the date-line rule above; stop re-confirming it by default. Edition 92
  phrased it "Window: Wed 23 Dec 2026 20:00 ET – Thu 24 Dec 2026 20:21 ET (Thu
  24 Dec, NYSE's Christmas Eve half-day – 1:00pm ET equities/1:15pm ET options
  close – the window's one NYSE session)."
- **The date-line weekday-NAME trap (caught at edition 64) remains an active
  checklist item — it is a different failure mode from the two rules above and
  has not been promoted to settled.** Before typing the date line, run `date -d
  "<edition-date>" +%A` and compare against the weekday word you are about to
  write, and do the same for every other date mentioned in the body. Editions
  66 through 90 ran this check clean every time (**twenty-five straight
  editions**); edition 91 caught and fixed a real instance of exactly this trap
  in its own first draft ("Mon 22 Dec" corrected to "Tue 22 Dec"), breaking that
  streak — decisive evidence this item must never be promoted to settled
  regardless of streak length. **Edition 92 ran every weekday-date pair in its
  own draft through the same dedicated check** (`date -d "2026-12-25"` =
  Friday, `"2026-12-24"` = Thursday, `"2026-12-23"` = Wednesday, `"2026-12-28"`
  = Monday, `"2026-12-21"` = Monday, `"2026-12-27"` = Sunday, `"2026-12-30"` =
  Wednesday, `"2027-01-01"` = Friday, `"2027-01-05"` = Tuesday, `"2027-01-08"` =
  Friday, `"2027-01-13"` = Wednesday, `"2027-01-14"` = Thursday, `"2027-01-15"`
  = Friday) and found every weekday word in the draft already matched —
  **a first clean edition following edition 91's own caught instance.** One
  clean edition says nothing about streak-worthiness yet; keep running the
  explicit `date -d` check every edition regardless.
- **The ticker-identical/near-miss-price trap** (first caught at edition 67,
  reinforced at 77, tested narrowly at 79, clean at 80, a new closer near-miss
  caught at 81, clean at 82-86, its closest-ever instance at edition 87 — Rubrik
  $119.68 vs. Oracle $120.01, approx. 0.28% apart, both correctly attributed;
  no new sub-$1 collision at 88-90; a second-closest-ever instance at edition
  91, Nvidia $140.81 vs. Rubrik $141.25, approx. 0.31% apart) **recurred again
  at edition 92, for a third straight edition and the SAME pair of names: Nvidia
  $141.83 vs. Rubrik $142.82, approx. 0.69% apart** — not as close as editions
  87 or 91's instances, but notable that Nvidia and Rubrik specifically have now
  produced the near-miss three editions running (91, 92) out of this cluster's
  dense multi-name price range. Both were correctly attributed via individual
  stockanalysis.com fetches, no risk of confusion. Continue the per-ticker
  individual-fetch discipline on every dense multi-name cluster regardless of
  recent streak length, and keep an eye on the NVDA/RBRK pair specifically
  given its recurrence.
- **The sector-breadth MISCOUNT trap (first caught at edition 87, when edition
  86's own "9 of 11" claim was shown to sum to 8 of 11 on a plain recount).**
  Editions 88 through 92 all applied the same self-check to their own breadth
  claims — recounting the eleven sector figures actually listed in the same
  paragraph each time — and confirmed edition 88's "11 of 11," edition 89's
  "6 of 11," edition 90's "9 of 11," edition 91's "11 of 11" and edition 92's
  "11 of 11" all sum correctly. **Sixth straight clean recount after the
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
the weekend. **NYSE's Christmas Eve half-day (Thursday 24 Dec 2026, 1:00pm ET
equities/1:15pm ET options close, bond market 2:00pm ET) is now settled
history, correctly characterized as such in edition 92** (primary-sourced at
edition 84 via nyse.com, re-confirmed at 86 and 91, and the session itself
confirmed via Yahoo Finance's own "At close" timestamps at edition 92 — closed
thread, do not re-derive). **Christmas (Friday 25 December 2026, NYSE/Nasdaq/
bond market all closed) is THIS EDITION'S OWN PUBLISH DATE — no session to
cover that day.** The next full regular session is **Monday 28 December
2026**; edition 93 is expected to cover it. CME futures reopen electronically
Sunday 27 Dec 2026, 5:00pm CT, per edition 92's own direct research. **A
drafting trap flagged at edition 91 and worth carrying forward as a standing
reminder, though it did not recur at edition 92: a research brief can
mis-frame which specific calendar date carries an early-close or holiday
designation, especially in the days immediately surrounding a holiday** —
always verify via NYSE's own calendar which date is the half-day/holiday
before assuming "the session just covered" is that date.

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
reconfirmed, no contradictions). **Editions 76 through 91 did not re-run the
full audit** (not due again until January 2027) but found no contradiction on
any settled row during any of these sixteen editions' own research. **The
January 2027 monthly audit falls on whichever edition covers the first NYSE
session on or after 1 January 2027** (i.e. Monday 28 December's session is
NOT it — the next session after that, which falls in January, is).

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
  live date, re-verify as it approaches (now approx. 4-5 weeks out).
  **Rate-path-odds tracking, resumed at edition 91, firmed further at edition
  92 on a materially better source.** Edition 91 had multiple outlets (24/7
  Wall St/Yahoo Finance, others) citing CME FedWatch readings in the approx.
  83-85% range for a 25bp January hike, broadly consistent with Kalshi's own
  approx. 84-85% secondary-cited reading. **Edition 92 queried Kalshi's own
  trade-api directly** (`api.elections.kalshi.com/trade-api/v2/events/
  KXFEDDECISION-27JAN`, cross-checked against its `/markets/trades` endpoint,
  with trade prints as recent as 20:09 ET on the research cutoff date itself)
  and found the market pricing a 25bp hike at **approx. 87-88%** (yes_bid
  $0.87/yes_ask $0.88), versus approx. 12-13% for a hold — a modest firming
  from edition 91's range, and a materially higher-confidence read than a
  secondary citation since it is a direct, timestamped primary-market API
  pull. **This direct-Kalshi-API technique is now the preferred approach for
  this meeting going forward** (reuse it before falling back to secondary CME
  FedWatch citations); CME FedWatch's own site remained blocked on direct
  fetch at edition 92, as at every edition tried so far. **Treat approx.
  87-88% as the current working figure**, and keep trying a direct CME fetch
  each edition as the meeting approaches (now approx. 4-5 weeks out).
- **US-China tariff-truce threads: SIX of seven threads are now
  closed/settled; the seventh (China's own government confirmation of
  edition 91's new truce extension) is a brand-new open thread.** Do not
  conflate: (1) the Section 301 178-product exclusion extension (Federal
  Register Doc. 2026-22925, resolved at edition 61) — settled; (2) edition
  63's second, narrower Federal Register filing (Doc. 2026-22867, the
  maritime/port-fee Section 301 action, suspended through 9-10 Jan 2027) —
  settled; (3) a related but DISTINCT Bureau of Industry and Security
  export-control suspension through 10 Jan 2027, identified at edition 66 —
  settled; (4) the Supreme Court's IEEPA ruling (6-3, decided 20 Feb 2026,
  *Learning Resources, Inc. v. Trump*, consolidated with *Trump v. V.O.S.
  Selections, Inc. v. Trump*) resolved at edition 81, primary-sourced —
  settled; what replaced the mechanism (a capped Section 122 global tariff,
  lapsed 24 July 2026 on its 150-day statutory limit, replaced same-day by a
  rebuilt Section 301 duties-on-approx.-60-trading-partners program) remains
  secondary-sourced only, low priority; (5) the USTR Section 301 "excess
  capacity" China notice (Doc. 2026-24549, 91 FR 78284) — ITC hearing
  **25 January 2027** (hearing-request/comment deadline **5 January 2027**),
  proposed tariff structure up to 20% on non-Annex Chinese goods, 10% on
  Annex A, Annex B exempt, escalation clause to 40% — primary-confirmed at
  edition 81, no new development found at editions 82 through 91; (6) **the
  Trump-Xi G20 dinner follow-up (Tuesday evening 15 Dec 2026, Trump National
  Doral, Miami) — RESOLVED at edition 91 after six straight editions (86
  through 91) of checking whitehouse.gov directly and finding nothing:**
  Treasury Secretary Scott Bessent and USTR Jamieson Greer announced, in a
  joint statement Wednesday 23 Dec 2026 (approx. 4:05pm ET per one outlet's
  own publication timestamp), a **six-month extension of the reciprocal
  tariff truce from its 10 Jan 2027 deadline to 10 July 2027**, tied to the
  underlying Busan Agreement framework, with Trump separately telling press
  at a Mar-a-Lago bill-signing that "both sides will avoid further
  escalation." Corroborated independently across at least five outlets
  (CNBC, Al Jazeera, South China Morning Post, Yahoo Finance, Breitbart) all
  citing the same named officials and consistent terms — no primary
  treasury.gov or ustr.gov page was found stating it directly, but the
  cross-outlet corroboration on named officials/quotes/dates is strong
  enough to treat as resolved, the same evidentiary standard used for the
  Export Controls Modernization Act's House passage at edition 90. **This
  closes the "no US government readout" problem that had run five straight
  editions (86-90), but opens thread (7): China's own government has not yet
  confirmed the extension — still open after edition 92's own research.**
  Edition 92 found the closest available Chinese-government-adjacent remark:
  MOFCOM spokesperson Huang Ling, at a briefing dated **17-18 Dec 2026 (i.e.
  predating the 23 Dec Bessent/Greer announcement)**, said only that China
  would "work to further extend" the Kuala Lumpur truce arrangements, with
  **no specific new date given** — reported by SCMP, China Daily HK, CGTN and
  Bloomberg Tax. This is not a confirmation of the specific 10 Jan→10 Jul 2027
  extension; no MOFCOM, Foreign Ministry or Xinhua statement dated 23 or 24
  Dec addressing the US announcement directly has been found. **Open for
  edition 93: has China's government now confirmed or disputed the specific
  extension?** Separately, do not conflate this truce-extension news with the
  still-unsigned Export Controls Modernization Act (thread below) — multiple
  outlets noted the truce remains vulnerable if the chip-export legislation,
  once signed, provokes a Chinese response.
- **Fed Chair: Kevin Warsh — SETTLED, stop re-verifying it every run.** No
  contradiction surfaced through edition 92; directly re-confirmed at edition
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
  editions 79-91, status unchanged from edition 78.** As of edition 78: Semafor
  reporting had senior White House officials saying the idea "should be taken
  seriously," that Trump had not yet raised it directly with Nvidia, and that
  no size, structure or timeline had been set; separately, Trump told the New
  York Post he had "thought about it" but was wary of insider-trading
  exposure. Genuinely live and unresolved, but now ELEVEN straight editions
  with no new development — kept at low priority unless something surfaces
  unprompted.
- **The NVIDIA/Huang governance thread — substantively resolved for the 17 Dec
  Lutnick hearing, with the next live date 29 Jan 2027; no hearing date yet
  set for any of the other named individuals as of edition 92.** Lutnick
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
  letters are sought by **31 Dec 2026**. **Edition 92 again found no hearing
  date yet scheduled for any of Jones/Johnson/Dabiri/Neal, Teter or Kessler;
  the 31 Dec availability deadline still had not passed as of edition 92's
  own research cutoff (Thu 24 Dec)** — both still open for edition 93, with
  the deadline now imminent. **Edition 91 directly read Jensen Huang's 3 Dec
  2026 written Senate testimony (banking.senate.gov, fetched directly) and
  did NOT find the "AI-system-ownership plan" language that prior editions
  had attributed to him via partial secondary corroboration (Bloomberg
  Government/Silicon.co.uk at edition 87)** — treat that specific
  characterization as unconfirmed going forward rather than repeating it;
  this is a genuine downgrade in confidence on that detail, not merely a
  restatement of the open thread. **Background (settled history, do not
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
  providers (explicitly framed as curbing chip diversion to China) remains
  partially corroborated, not fully primary-confirmed; this produced a clean
  single-stock read-across on Dell/HPE/Supermicro in mid-December (settled, do
  not re-derive). **Open for edition 93: whether a hearing date is set for
  any of the named individuals, whether Nvidia's board responds (the 31 Dec
  deadline falls inside edition 93's likely window), and whether a fuller,
  directly-readable version of Huang's AI-system-ownership statement (if one
  exists) surfaces anywhere.**
- **Closed thread (edition 72) — ADI's Tue 24 Nov -17.37% plunge now has a
  driver: a beat overshadowed by flat Q1 FY27 guidance, a margin shortfall
  and a much higher FY27 capex plan.** Not re-checked since edition 72 (an
  older closed thread).
- **The HP/Dell/Workday/Rubrik cluster — Rubrik's unexplained-move streak
  remains ended; edition 92 logged a third straight ordinary session (+1.11%
  to $142.82).** SEC EDGAR (CIK 0001943896) re-confirmed again at edition 92:
  no new 8-K since 30 Nov. This remains unambiguously the longest-running
  unresolved single-stock-move thread in this report's history by total
  session count, though "resolved" in the sense the unexplained streak itself
  has now stopped for three straight sessions. **The chip-equipment vs.
  chip-hardware/hyperscale divergence/convergence pattern produced its
  FOURTEENTH distinct shape at edition 92: the two legs split apart again,
  reversing edition 91's reconvergence** — equipment/chip-major names fell
  (AMD -1.34%, KLA -1.40%, Micron -1.41%, Applied Materials -1.52%, Broadcom
  -0.32%, Lam Research -1.23%) while AI-hardware/software names rose (Nvidia
  +0.72%, Dell +2.48%, HPE +1.94%, Oracle +1.88%) with no identified catalyst
  for either leg — yet another distinct shape in a now fourteen-edition-long
  pattern where neither direction nor magnitude of either leg predicts the
  next session. **Do not re-derive either company's core earnings figures
  (settled).** **Standing EDGAR lesson (from editions 82-83): a name search
  for "Dell" can return a legacy/inactive entity's CIK** (0000826083, "Dell
  Inc.," inactive since 2013) **instead of the correct current filer** (Dell
  Technologies Inc., CIK 0001571996) — always confirm the entity name and
  recency of filings on the CIK's own EDGAR page before concluding "no 8-K
  found." **A third straight near-miss ticker-price collision was found at
  edition 92, again the SAME pair as edition 91 (Nvidia $141.83 vs. Rubrik
  $142.82, approx. 0.69% apart) — see the dedicated "Two header details"
  entry above.**
- **Rubrik (RBRK) Q3 FY2027 thread — see the HP/Dell/Workday/Rubrik cluster
  entry above for the latest unexplained moves; core figures (settled, do not
  re-derive): revenue $461.5m (+32% y/y) beating consensus, non-GAAP EPS
  $0.27, raised full-year guidance.** No analyst action on Rubrik has been
  found through edition 92.
- **Ciena (CIEN) — now a THIRD straight session with no identified driver:
  the unexplained -7.36% plunge from edition 90, a partial +0.89% rebound at
  edition 91, then a renewed -2.56% decline at edition 92 (to $267.35), still
  well below the pre-plunge $293.56 level.** SEC EDGAR (CIK 0000936395)
  re-confirmed at edition 92: no new 8-K since 10 Dec (the last
  earnings-related filing). No dated news driver has been found for any of
  the three sessions' moves — open for edition 93, and now this report's
  newest multi-session unexplained-move thread after Rubrik's own effectively
  ended.
- **The edition-82 "beat/raise but the stock fell anyway" cluster (Costco,
  Ciena, RH, Birkenstock) continues to diverge; Birkenstock remains resolved
  (edition 87); Ciena is tracked separately above.** **Costco (COST)** added a
  fourth straight session of small, divergent-drift moves at edition 92
  (+0.50% to approx. $1,051.81) — no catalyst found for any of the four
  sessions. **RH** (see the dedicated entry below) extended its bounce a
  second straight session at edition 92 (+0.64%). **Birkenstock** remains
  closed, do not re-open absent a genuinely new action.
- **Micron (MU) and Darden (DRI), added at edition 88 as a "beat/raise but
  fell anyway" / "miss but rose" divergent pair, diverged again at edition 92
  after both having reversed direction at edition 91.** Micron reported Q1
  FY2027 results after Thursday 17 Dec's close: revenue $63.61bn (+366% y/y,
  above its own guidance midpoint of $61.5bn), non-GAAP EPS $39.93 (vs.
  approx. $38.50 consensus), GAAP EPS $41.19, a Q2 FY2027 guide of revenue
  $68.0bn &plusmn;$1.5bn at approx. 87% gross margin (another record), and a
  $36bn buyback increase — the stock fell -6.22% to $806.37 Friday, extended
  the decline Monday (-0.79% to $800.00), edition 90 (-3.26% to $773.92),
  edition 91 (-0.37% to $771.03), and now edition 92 (-1.41%, a FIFTH straight
  down session) — no new driver found at any point since Friday's initial
  reaction (guidance-vs-elevated-expectations). **Darden Restaurants (DRI)**
  reported Q2 FY2027 results Friday 18 Dec: revenue $3.29bn (+6% y/y, Olive
  Garden-driven, beating an approx. $3.27bn consensus) despite an EPS miss
  ($2.21 vs. $2.26 consensus, from continuing operations); FY27 EPS guidance
  was raised at the low end to $11.20-$11.35, and a new Olive Garden/Uber Eats
  delivery partnership was announced starting early 2027 — the stock rose
  +5.99% to $245.37 Friday, gave back part Monday (-1.45% to $241.80), bounced
  at edition 90 (+0.70% to $243.49), settled essentially flat at edition 91
  (-0.06% to $243.34), then rose again at edition 92 (+0.63% to $244.86). **Do
  not re-derive either company's core reported figures (settled).** Open for
  edition 93: whether either name's drift resolves into a clearer trend or
  keeps alternating.
- **RH's guidance-collapse thread (opened edition 83) — the milder-paced
  reversal extended a second straight modest bounce at edition 92 (+0.64% to
  $56.89, after edition 91's +0.62% to $56.53)**, leaving the stock still well
  below both its pre-plunge level and its brief Wed-Thu-Fri bounce peak
  (+4.66%, +1.53%, +1.69%) that had followed three straight declines (-22.61%
  Fri 11 Dec, -9.91% Mon 14 Dec, -2.91% Tue 15 Dec) — all tied to its FY26
  guidance cut (8-K/A, 11 Dec: FY26 revenue growth guidance cut to 2.7%-3.2%
  from 5.5%-7.0%, adjusted EBITDA margin guidance cut to 12.7%-13.2% from
  15.0%-16.2%, FY27 capex guided down to $100-120m from approx. $260m; net
  debt approx. 4.6x trailing adjusted EBITDA). No catalyst for any of the last
  four sessions' moves was found across multiple secondary outlets checked,
  and no new sell-side price target below Bank of America's $55 has been
  found at any edition through 92. **Do not re-derive the guidance-cut figures
  or the historical price sequence above (all settled).** This thread remains
  genuinely unresolved in both directions. Open for edition 93: which way it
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
  rose for five further straight sessions (+9.86%, +3.79%, +6.75%, +0.37% to
  $120.46 Friday), then the win streak broke at edition 90 (-2.41% to
  $118.06, tied to the chip-export-bill selloff), extended a second
  straight down session at edition 91 (-0.20% to $117.82), then turned
  positive again at edition 92 (+1.88% to $120.04, first up session after two
  straight down) — no new Oracle-specific driver found at any of these three
  sessions. Closed as a dominant multi-session single-stock story; no further
  dedicated tracking needed unless a fresh Oracle-specific thread surfaces.
- **RESOLVED at edition 77, unchanged and not re-touched at editions 78-92 —
  MongoDB's and NetApp's own Q3/Q2 FY2027 reported figures**, recovered via a
  direct SEC EDGAR CIK-based 8-K lookup. **This remains the proven, reusable
  fix for this exact failure mode; use it FIRST, not as a fallback.**
- **Salesforce (CRM) Q3 FY2027 thread — CLOSED at edition 79; not re-touched
  since.** Core figures (settled, do not re-derive): revenue $11.6bn (+13%
  y/y), non-GAAP EPS $4.14, reported Wednesday 2 December after close; Q4
  guidance $12.14-12.29bn revenue, below Street.
- **The quantum-computing/cybersecurity-rotation thread produced its
  THIRTEENTH distinct shape at edition 92: quantum stabilized/reversed —
  Rigetti bounced +1.13% after two straight sharp declines, IonQ's own
  decline continued but at a much milder pace (-0.61%, a third straight down
  session but an order of magnitude smaller than Tuesday's -9.74% or
  Wednesday's -4.56%)** — a partial, asymmetric stabilization rather than a
  clean reversal (Rigetti up, IonQ still down, both far quieter). **Cyber
  names (Fortinet, Palo Alto Networks, CrowdStrike, Zscaler, SailPoint) were
  not independently re-checked at edition 92 — a gap in this edition's own
  research, open for edition 93 to close.** Standing lesson from its now
  thirteen logged shapes remains valid: neither a genuine catalyst for one
  leg, nor an established multi-session direction, reliably predicts the next
  session for either cohort, and Rigetti/IonQ themselves do not always move
  together even within the "quantum" cohort — verify each leg (and each name)
  fresh if/when it resurfaces again, with no default assumption of a hold,
  continuation, or reversal.
- **The Export Controls Modernization Act of 2026 (S.6088) remains UNSIGNED
  as of edition 92's cutoff**, four sessions after House passage (331-0, Mon
  21 Dec) and Senate passage by unanimous consent (Sun 20 Dec). Edition 92
  again checked whitehouse.gov/presidential-actions directly and found no
  signature (entries dated 23-24 Dec cover an agriculture memorandum, a
  SNAP-integrity executive order, and a new white-collar-offshoring
  memorandum — none is S.6088); a secondary congress.gov-mirroring tracker
  (fastdemocracy) still shows only "Passed Senate" with the House/enactment
  stages blank, though other outlets confirm the House vote occurred and the
  bill awaits Trump's signature with its "future remains uncertain" per one
  outlet. The bill bars Commerce Department licenses for the most powerful AI
  data-center chips bound for China, requires 15 days' congressional notice
  before other advanced-chip export licenses are approved, mandates
  diversion-detection security features in exported chips, and requires
  (normally-denied) licenses for key chipmaking-tool exports to China. It
  bundles the AI OVERWATCH Act, the Chip Security Act and the MATCH Act.
  **Do not conflate this still-unsigned bill with the separate, now-resolved
  (on the US side) US-China tariff-truce extension (see the dedicated entry
  above) — multiple outlets flagged the truce as vulnerable to a Chinese
  reaction once this bill is actually signed.** **Open for edition 93: has the
  bill now been signed, and does any chip-sector reaction extend or fade on
  signing news (or its continued absence)?**
- **The Nasdaq-100's other December newcomers — Hilton, Kimberly-Clark, GM
  all extended modestly positive moves at edition 92's fifth session**
  (Hilton +1.52%, Kimberly-Clark +1.80%, GM +1.17%) — consistent with broad
  index-mechanical participation in the day's broad rally. **Anthropic (ANT)
  extended its own outsized move a second straight session (+2.71% to
  $157.05, after Wednesday's +10.92%), again with no confirmed
  company-specific driver** — open for edition 93 whether this settles into a
  normal range. **NEW at edition 92 — Medline's own Nasdaq-100 membership
  could not be independently confirmed** (one source places it in the Russell
  1000/3000 instead of the Nasdaq-100); its Thursday move was therefore
  omitted from the published table pending clarification — **open for edition
  93: confirm Medline's actual index membership before resuming its
  inclusion in this cluster.**
- **MP Materials (MP), a rare-earth name sensitive to China trade/export-
  control headlines, first flagged at edition 91** (spiked as much as approx.
  +11% intraday on the truce-extension news before giving back nearly all of
  it to close -1.84% at $40.08) **produced a further large move at edition 92
  (+3.69% to $41.56, the session's single largest mover)** — secondary
  coverage dated 22 Dec continues to cite the same underlying catalyst cluster
  (the House chip-export bill, a Beijing "countermeasures" pledge, and a
  Pentagon rare-earth-magnet ban on China taking effect 1 Jan 2027) rather
  than any new Thu-specific headline. **Now elevated to a tracked name given
  two large moves across two consecutive editions** — continue following it
  alongside the other rare-earth/China-trade-sensitive threads.
- **Closed thread (edition 72) — Q3 2026 GDP second estimate (+4.3%
  annualized), corporate profits, October durable goods orders (+0.2% m/m)
  and the Fed's Beige Book, all released together Wed 25 Nov 2026.**
  **RESOLVED at edition 91 — Q3 2026 GDP third estimate, November 2026
  PCE/core PCE, and November 2026 new home sales, all released together Wed
  23 Dec 2026, 8:30am ET, all primary-sourced via direct bea.gov/census.gov
  PDF fetches:** GDP third estimate confirmed **+4.3% annualized**, unchanged
  from the second estimate and matching the consensus gathered at edition 90
  exactly (BEA release 26-56). November PCE price index **+0.1% m/m, +3.8%
  y/y** (above the approx. 3.7% y/y consensus, unchanged from October); core
  PCE **+0.2% m/m, +3.4% y/y** (above the approx. 3.3% consensus, the highest
  core reading since 2023) (BEA release 26-57); personal income +0.3% m/m,
  real PCE +0.3% m/m, saving rate 4.2%. November new home sales printed a
  large miss at **562,000 SAAR (-11.1% m/m, -25.8% y/y)** against the approx.
  655,000 consensus, with October revised down sharply to 632,000 from
  701,000 (Census/HUD release CB26-205) — the clearest housing-deceleration
  signal logged in this report's history. **A general calendar sweep also
  caught November 2026 durable goods orders (not on the standing checklist):
  -1.6% m/m to $340.6bn, snapping five straight monthly gains (October
  revised to +0.1%/$346.3bn); ex-transportation -0.2%, ex-defense -2.1%,
  nondefense capital goods orders -5.9% to $103.1bn (Census release
  CB26-202).** All four releases are now closed threads; do not re-derive.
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
  Next PPI release (December 2026 data): **Thursday 14 January 2027**,
  confirmed this edition via BLS's own 2027 release calendar.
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
  (December 2026 data): Wednesday 13 January 2027**, confirmed this edition
  via BLS's own 2027 release calendar.
- **RESOLVED at edition 86 — November 2026 advance retail sales**
  (Census Bureau, release CB26-203, released 16 Dec 2026): headline sales
  **$748.7bn, "virtually unchanged" m/m** but **+6.2% y/y**. Sub-component
  and consensus figures remain unobtainable (Annex B gap, not re-attempted
  since no new release fell inside a subsequent window).
- **RESOLVED at edition 87, not re-touched at 88-91 — November 2026
  industrial production and the Philadelphia Fed's December Manufacturing
  Index.** Industrial production fell **0.1% m/m** in November (October
  revised to -0.4%). The Philadelphia Fed's December Manufacturing Index fell
  to **2.3** from November's 6.3, its fourth straight monthly decline though
  still positive, well below an approx. 12.0 consensus. **Standing lesson
  reinforced repeatedly (editions 82, 86, 87, 91): always sweep the full
  BLS/DOL/Census/Fed calendar for ANY release landing inside the window, not
  only the carried-forward checklist** — edition 91's own durable-goods and
  import/export-price-calendar sweep is the latest instance.
- **RESOLVED at edition 88 — November 2026 export prices, now primary-
  confirmed via bls.gov directly:** **-0.7% m/m, +11.9% y/y**, the largest
  12-month rise since July 2022. **Next release (December 2026 data):
  Friday 15 January 2027**, confirmed this edition via BLS's own 2027
  release calendar. Closed thread.
- **RESOLVED at edition 88 — November 2026 housing starts and building
  permits** (Census Bureau/HUD, New Residential Construction release,
  released 17 Dec 2026, census.gov direct): starts fell **7.1% m/m to
  1,191,000 SAAR** (-9.7% y/y, from a revised October 1,282,000); permits fell
  **8.2% m/m, also to 1,191,000 SAAR** (-15.8% y/y, from October's 1,297,000,
  the lowest permits reading since April 2020). **The identical headline
  level for starts and permits is a genuine coincidence between two
  separately calculated series, confirmed via two independent sources — not
  a copy-paste error.** Single-family starts 786,000 (-6.5% m/m), permits
  743,000 (-4.4% m/m); multifamily starts 389,000 (-8.9% m/m), permits
  396,000 (-15.9% m/m). Completions figure not given in the release found
  this edition (Annex B, not re-attempted at edition 91). Next release:
  20 Jan 2027.
- **Weekly initial jobless claims — a fresh release landed inside edition
  91's window and was successfully direct-fetched from dol.gov (reversing
  edition 87's regression to unparseable content; this source's reliability
  remains inconsistent edition to edition, not cleanly broken or cleanly
  fixed).** Week ended 19 Dec 2026: **181,000, unchanged** from the prior
  week (week ended 12 Dec, itself unrevised at 181,000); 4-week moving
  average eased to **184,500** from 187,000; insured unemployment (week ended
  12 Dec) 1,652,000. **Released a day early — Wednesday 23 Dec rather than
  the usual Thursday — because of the Christmas Eve holiday; the next release
  (week ended 26 Dec) should be checked for a similar holiday-shifted
  publication date rather than assumed to land on the usual Thursday.** Try
  the direct dol.gov path first again at edition 92.
- **RESOLVED at edition 88 via strong secondary/mirror corroboration (not
  independently fetched from umich.edu/sca.isr.umich.edu this edition) —
  University of Michigan FINAL December 2026 consumer sentiment: 56.4**
  (prelim 55.7, November final 51.5); current conditions 52.9, expectations
  58.7; year-ahead inflation expectations 3.5% (unrevised), long-run 3.2%.
  Not re-attempted at edition 91 (no new release inside the window).
- **RESOLVED at edition 88, single-sourced via a mirror — November 2026
  Conference Board Leading Economic Index: -0.5% m/m to 98.8** (2016=100;
  October revised to -0.2% from -0.3%). Coincident index +0.1% to 115.2,
  lagging index +0.2% to 121.3. Not re-attempted at edition 91 (no new
  release inside the window); re-try the primary conference-board.org site
  next convenient opportunity, not urgent given no contradiction found.
- **RESOLVED at edition 77, not re-touched since — November 2026 ADP
  National Employment Report:** +76,000 private-sector jobs. Superseded by
  December's report cycle; dropped granular tracking.
- **MBA weekly mortgage applications — RESOLVED at edition 82 via
  corroborated-secondary sourcing.** Week ended 4 December 2026: total
  applications -0.8% seasonally adjusted; 30-year fixed rate 7.35%. Not
  re-attempted at editions 83-91 (no new weekly release flagged as material
  to this report's scope); mba.org itself still returns HTTP 403 on direct
  fetch as of its last attempt.
- **General principle for everything still live: do not assume a routine
  macro-calendar fact from memory or from the prompt's own framing — verify
  it fresh from a primary source every edition, exactly like any other data
  point, until an entry below is marked SETTLED.** Per-bank status as of
  edition 92 (no central-bank decision fell inside this edition's window; all
  rows unchanged from edition 91):
  - **Federal Reserve:** target range **4.00%-4.25%**, hiked 25bp 9 Dec 2026
    (see the dedicated SETTLED entry above). Next meeting **26-27 January
    2027** (approx. 4-5 weeks out). Rate-path odds now approx. 87-88% for a
    further 25bp hike (see above) — a direct Kalshi API pull at edition 92.
  - **Bank of Canada:** **25bp hike to 2.75%** on 9 Dec 2026, confirmed
    directly via bankofcanada.ca. Next decision: **27 January 2027**.
  - **Bank of Japan: HIKED 25bp to 1.50% on 18 Dec 2026** (7-2 vote,
    dissenters Asada Toichiro and Sato Ayano preferring a hold), confirmed
    directly via boj.or.jp's own press release (`k261218a.pdf`) — Japan's
    highest policy rate since 1995, effective 21 Dec 2026. Governor Ueda gave
    no explicit timing guidance on the next move at his press conference.
    BoJ's own Summary of Opinions is due 28 Dec 2026, minutes due 27 Jan
    2027. Next meeting: **21-22 January 2027** (a quarterly Outlook for
    Economic Activity and Prices meeting), resolved at edition 89 via
    boj.or.jp's own schedule page — closed thread.
  - **Bank of England: HELD at 4.00%** on 17 Dec 2026, a tight 5-4 vote
    (Greene, Lombardelli, Mann and Pill dissenting for a hike to 4.25%),
    confirmed directly via bankofengland.co.uk. Next decision date: **4 Feb
    2027**, resolved at edition 88 via bankofengland.co.uk's own schedule —
    closed thread. Last actual change remains +25bp, 5 Nov 2026.
  - **European Central Bank: HIKED 25bp on 17 Dec 2026** — deposit facility
    to **2.75%**, main refinancing to **2.90%**, marginal lending to
    **3.15%**, effective 23 Dec 2026 — its third 2026 hike, unchanged since
    edition 87. Lagarde gave no commitment to a fourth hike and is expected
    to step down **7 Feb 2027** (one secondary source said 8 Feb), with
    **Pablo Hernández de Cos confirmed as her successor**. Next meeting:
    **3-4 February 2027** (Governing Council meets 3 Feb, decision/press
    conference 4 Feb), resolved at edition 89 via ecb.europa.eu's own
    calendar — closed thread. The policy-rate level itself remains live;
    re-verify each edition.
  - **Reserve Bank of Australia:** held at **4.85%** (7-8 Dec 2026, unanimous).
    Next meeting: **8-9 February 2027**.
  - **Swiss National Bank:** Held at **0.00%** at its final 2026 assessment
    (10 Dec 2026, 6th straight hold). **Next assessment: 18 March 2027.**
  - **Norges Bank: HELD at 4.50%** on 17 Dec 2026, unchanged since edition
    87. Next decision date: **21 January 2027**, resolved at edition 88 via
    norges-bank.no's own calendar page — closed thread. Deeper statement
    language (vote detail, rate-path guidance) from the 17 Dec decision
    remains unsourced — low priority, not re-attempted since edition 88.
  - **Riksbank:** held at 2.00% on 16 Dec 2026 (last actual change +25bp on 4
    Nov 2026). **CLOSED at edition 90, not re-touched at 91 — its board's 15
    Dec policy meeting minutes (published 22 Dec 2026 via riksbank.se
    directly) confirm the decision was agreed WITHOUT dissent** (the
    Executive Board's standard "verified immediately" language, no
    reservation recorded); market commentary in the minutes noted differing
    views on the 2027 path (Governor Thedéen flagged a possible hike to 2.25%
    "sometime into next year," First Deputy Governor Bunge favored patience)
    but all five members supported the hold itself. A previously untracked
    board change surfaced in the same document: Göran Hjelm succeeded Anna
    Breman as Deputy Governor, effective 2 Mar 2026 (Breman left to become
    Governor of New Zealand's central bank, per secondary coverage) — a
    settled historical fact, not a live thread. Next decision **3 Feb 2027
    (meeting 2 Feb)**, resolved at edition 87 via riksbank.se directly —
    settled.
  - **Banxico: HELD at 6.25%** on 17 Dec 2026, a 4-1 vote (Deputy Governor
    Jonathan Heath's sole dissent, wanting +25bp to 6.50%) — unchanged since
    edition 87. This was Heath's final meeting before his term ends 31 Dec
    2026 (this week). **Next decision date and Heath's successor both remain
    unsourced for a SEVENTH straight edition (87 through 92) — open for
    edition 93. Edition 92 found banxico.org.mx now REACHABLE directly for
    the first time (an improvement on six straight editions of HTTP
    302/404), but its homepage carries only the mission statement and
    indicator links — no calendar or succession content, so the gap itself
    persists despite the access improvement.** Edition 92 also found a
    further, slightly more detailed secondary source on the succession
    question (Expansión, El CEO, Bloomberg Línea): President Sheinbaum said
    she has unnamed "candidatas y candidatos," that the nominee would "muy
    probablemente" be a woman, and that a name might not reach the Senate
    until into 2027 — a modest firming of "not yet decided" into "actively
    considering but may slip past year-end," still with no name confirmed.
    Unconfirmed speculation now also includes Alejandrina Salcedo alongside
    Édgar Amador Zamora and Maricarmen Bonilla. Last actual change remains
    -25bp, 5 Nov 2026.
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
  editions 79 through 91's research windows** (Christmas Eve itself — 24 Dec
  — falls on edition 91's publish date, not inside its research window, which
  closed at Wed 23 Dec 20:21 ET; it will be the next session the following
  edition needs to characterize correctly as the half-day). The DST transition
  remains resolved/settled. Christmas (25 Dec 2026, NYSE closed) is now one
  day out as of this edition's date (24 Dec); the next full regular session is
  Monday 28 December 2026.
- **The vendor-retroactive-revision trap, still open on Henry Hub as of
  edition 92, was joined by two NEW related-but-distinct sourcing problems
  this edition — on gold/silver and on Brent.** Henry Hub's Tuesday 22 Dec
  figure continues to show the $3.579 revision flagged at edition 91 (vs.
  $3.489 as this report published it), still unresolved pending an
  arbitrating source; Thursday's own level ($3.125, approx. -11.80% on the
  disputed base) is unusually large for a thin holiday session and is
  flagged, not taken at face value, pending a same-contract reconciliation.
  **NEW: MetalCharts.org's own TWO page families (its dated "market-report"
  page and its separate "historical-data" page) gave three different figures
  for the SAME Wednesday 23 Dec gold close** ($3,608.55 as this report's own
  anchor, $3,610.49 on the historical-data page, $3,625.64 on the
  market-report page) **and the same pattern on silver** ($41.98 anchor,
  $41.732, $42.10) — a vendor-internal inconsistency distinct from the
  usual retroactive-revision shape (here two of the vendor's OWN pages
  disagree with each other, not just with a prior edition's published
  figure); Thursday's own levels converged cleanly across both MetalCharts
  pages regardless (gold approx. $3,636.9, silver approx. $42.46), so the
  absolute Thursday level is solid even though the "% change vs Wednesday"
  depends on which Wednesday base is used. **NEW: Yahoo Finance's own
  live quote-page header for Brent disagreed with its own historical-data
  table for the same date** — the header implied a prior close near $88.45
  while the table showed Wednesday's close at $90.65 (matching this report's
  own anchor exactly) — flagged as a possible front-month contract-roll
  artifact rather than resolved; Thursday's -2.68% figure is reported with
  an explicit caution flag. WTI and UST par yields both reconciled cleanly
  against their Wednesday anchors with no revision issue (par yields now a
  TWELFTH straight clean edition); LME copper's Wednesday figure also
  matched exactly, but Thursday's copper settlement was not yet published by
  westmetall.com as of edition 92's cutoff (Annex B, likely a holiday-session
  publication lag rather than a new standing gap). **Standing lesson
  reinforced and broadened: this family of vendor-inconsistency problems now
  has at least three distinct shapes (retroactive revision of a prior date;
  two pages from the SAME vendor disagreeing with each other; a live
  snapshot header disagreeing with the vendor's own historical table) and
  can hit any commodity instrument in any edition — keep checking every
  one's day-over-day base explicitly, and when a vendor offers more than one
  page/view for the same data, check both.**
- **FX cross-vendor status: the DXY-specific internal-inconsistency trap
  (new at edition 87, recurred at 88, untestable at 89, clean at 90,
  untestable for a different reason — a genuine Yahoo data gap — at 91)
  recurred in a smaller form at edition 92: a freshly-pulled Wednesday 23
  Dec figure (106.37) differed slightly (~0.05pt) from the figure this
  report published last edition for the same date (106.32).** Thursday's
  level (106.06, -0.24% vs. the published anchor) came from Yahoo's rendered
  history page; a same-day Investing.com cross-check gave Wednesday 106.37
  (matching Yahoo's fresh pull, not the anchor) and Thursday 106.12, but
  Investing.com's own Thursday figure carried an explicit live/intraday
  caveat rather than a confirmed settle, so Yahoo's 106.06 was used as the
  more reliable Thursday figure. EUR/USD (1.0703→1.0675, -0.26%), GBP/USD
  (1.2798→1.2750, -0.38%) and USD/JPY (161.609→161.809, +0.12%) all
  reconciled their Wednesday figures to their anchors exactly, with no
  equivalent gap. **DXY remains this report's most persistently
  inconsistent single data point across vendors and even across repeat pulls
  from the same vendor — continue flagging any discrepancy explicitly rather
  than silently picking one figure.**
- **The CBOE delayed-quotes feed's percent-change-field bug did NOT recur at
  edition 92 — a FOURTH straight clean edition (89, 90, 91, 92)** after the
  edition-88 recurrence broke the prior four-straight clean streak (84-87).
  All six series' hand-computed % changes matched the feed's own
  percent-change field exactly — **continue hand-computing regardless of
  streak length in either direction.** Edition 92's own half-day session
  (CBOE feed, via `cdn-api.cboe.com`, `quotes/` path with underscore-prefixed
  symbols, `last_trade_time` on five of six series reading 13:15:00 ET —
  exactly the official half-day options close, strong evidence of a genuine
  Thursday-dated read): VIX 14.82 (-5.48%), VIX9D 11.71 (-8.16%), VIX3M 18.71
  (-2.35%), VIX6M 21.14 (-1.81%), VVIX 79.12 (-2.96%), SKEW 152.37 (-1.57%) —
  continued vol crush, term structure deepening further into contango. SKEW's
  own timestamp (14:00:19 ET) ran about 45 minutes later than the other five
  series — a minor, immaterial internal timing wrinkle, not a data-quality
  problem. **Access note: browser-style User-Agent, Referer and Origin
  headers again ccleared a Cloudflare 403 on a plain `curl`**, consistent
  with recent editions' header requirements.
- **The Yahoo Finance duplicate-volume data-quality issue (first logged
  edition 65, recurred edition 67) was not specifically retested at editions
  74-92** — out of scope again, bypassed in practice by always computing %
  change from price levels by hand regardless. The related volume-field-lag
  artifact first noted at edition 91 (identical volume figures across
  adjacent dates for WTI/Brent/Henry Hub) recurred again at edition 92 for
  WTI specifically (Dec 22/23 rows showing identical volume) — still treated
  as a vendor volume-field lag, not a sign the price data itself is stale,
  since prices themselves moved as expected and reconciled against anchors.
- **Treasury par yields: home.treasury.gov's official daily par-yield-curve
  table continued to work cleanly at edition 92, now a TWELFTH straight
  edition as the preferred first-class source** (Thursday 24 Dec: 2yr 4.85%
  -1bp, 10yr 5.04% +1bp, 30yr 5.43% +1bp, vs. Wednesday's clean 4.86%/5.03%/
  5.42% anchor, which re-confirmed exactly). Continue using home.treasury.gov
  as the first-class source going forward.
- **A markup-correctness self-check (`grep -n '</td><sup'`) caught three
  instances of an invalid-table-structure trap at edition 54, before
  rendering.** Editions 55 through 92 all ran the same proactive check and
  found **ZERO instances for a THIRTY-EIGHTH consecutive edition.**
- **The combined-sup-tag trap did NOT recur at edition 92 — a third straight
  clean edition (90, 91, 92)**, after edition 89's single recurrence had reset
  the "needed no fix" streak to zero (90 restarted it at one).
- **The stray-tilde trap stayed CLEAN at edition 92 — a SIXTH straight clean
  edition** (87 through 92, following two straight catches at 85 and 86).
  Continue running `grep -c '~' briefing.html` before every render regardless,
  and continue describing any literal special character in prose rather than
  embedding the glyph or a backtick-quoted code span containing it.
- **The CFTC Asset-Manager-vs-Leveraged-Funds grouped-bar chart — a fresh
  report posted at edition 91 (Monday 21 Dec position data, published on
  schedule Wednesday 23 Dec under the twice-weekly cadence), but positioning
  was not judged the day's dominant story, so no third chart was built.**
  Using the standard consolidated contract codes: Asset Managers held net
  long positions of **901,921 E-mini S&amp;P 500 contracts** (up from
  890,877), **74,413 Nasdaq-100 E-mini contracts** (up from 73,379) and
  **14,553 Russell E-mini contracts** (up sharply from 8,853, approx. +64%
  week over week, off a small base), with Leveraged Funds net short across
  all three legs — incremental continuity, not a positioning shock. **A new
  methodology wrinkle surfaced at edition 91: this edition's own
  percent-of-open-interest figure for the ES leg did not reconcile cleanly
  against the prior report's stated percentage using the same apparent
  method** — treat the raw net-contract counts (directly comparable period to
  period) as the reliable figure until this is resolved; do not report a
  recomputed "% of OI" figure without flagging the inconsistency, still
  unresolved as of edition 92 (no fresh report posted to re-test it against).
  **CORRECTED at edition 92: the "nominally due Friday 25 Dec" framing carried
  from edition 91 was itself wrong.** Edition 92 fetched cftc.gov's own
  Commitment of Traders release-schedule page directly and found December's
  listed dates are **4, 11, 16, 18, 23, 30 — there never was a 25 Dec entry**,
  so there is no "slip" to check for; the schedule simply never scheduled one
  around the Christmas holiday. The next report is due **30 Dec 2026**,
  confirmed directly from the same schedule page (January 2027's own listed
  dates separately show the 4 Jan release flagged with an asterisk for a
  holiday-shift, confirming CFTC does apply that mechanism elsewhere just not
  around 25 Dec). **Standing production note updated: verify the NEXT
  specific due date directly from cftc.gov's own schedule page each time a
  holiday falls near an expected release, rather than assuming the general
  "roughly twice-weekly, Wed/Fri" cadence applies without exception.**
- **The "named secondary outlet's own claim can be flatly wrong" trap family
  — the discipline (checking internal vote/date/attribution details, not
  just headline dates) remains standing practice.** Edition 91 reinforced the
  same underlying lesson from a different angle: when the primary government
  source for a fast-moving story (congress.gov for the chip bill's signature
  status, banxico.org.mx for Banxico's calendar) is unreachable, a cluster of
  independently-sourced, named-official-quoting outlets can still be trusted
  over an absent or blocked primary page — exactly as at edition 90 with the
  chip bill's House passage, now reused for the US-China truce-extension
  announcement (no treasury.gov/ustr.gov page found, but five independent
  outlets citing Bessent and Greer by name with matching terms were treated
  as sufficient). **The arithmetic cross-check technique** (verifying each
  session's reported index closes against the prior edition's own published
  closes by point-change arithmetic) **was reused successfully again at
  edition 91**: all four indices' Wednesday closes reconciled exactly against
  edition 90's own published Tuesday closes, further corroborated by three
  independent outlets (CNBC, Investrade, swingfolio.com) citing identical
  point changes — a higher-confidence basis than the ETF-proxy fallback that
  the initial equities research pass had been forced to rely on before these
  outlets were located. **A reminder surfaced again at edition 91: an
  ETF-proxy-derived index estimate should be treated as a fallback of last
  resort, not the default** — the first research pass defaulted to SPY/DIA/
  QQQ/IWM proxies (reasonably accurate, but explicitly flagged as
  lower-confidence, especially the Nasdaq Composite via the Nasdaq-100-only
  QQQ) before a dedicated follow-up search located three independently
  corroborating outlets with the actual index closes.
- **A megacap multi-name earnings/complex cluster producing genuinely
  uncorrelated reactions is a standing, repeated pattern — track the actual
  outcome each time rather than assuming either pattern by default.** Edition
  90 showed a single dominant macro catalyst reconverging one cluster (chip
  equipment/hardware, both legs down) while a different cluster (quantum vs.
  cyber) kept splitting apart. **Edition 91 showed a third shape: the SAME
  cluster that reconverged in direction a session earlier (chip
  equipment/hardware) reconverged AGAIN in direction but diverged sharply in
  MAGNITUDE (hardware rebounding 60-95% of its loss, equipment only
  10-15%), while quantum and cyber diverged even further apart than at
  edition 90 (quantum extending a second straight sharp decline against
  cyber's full rebound and an otherwise unanimous market rally).** Neither
  convergence nor divergence, and neither symmetric nor asymmetric movement
  within a converged cluster, is the default state for any cohort — verify
  each leg's both direction AND magnitude fresh every time.
- **NEW at edition 91 — a research pass's initial calendar framing can itself
  be wrong even when carefully worded, and the fix is cross-verification
  across independent passes, not trusting the framing by default.** The
  research briefs issued to the Dec 23/2026-session research passes
  mistakenly described Wednesday 23 Dec 2026 (the session being covered) as
  itself the Christmas Eve half-day session; it is not (the half-day is the
  following day, Thursday 24 Dec, this edition's own publish date). All four
  independent research passes caught and flagged the discrepancy via NYSE's
  own calendar before it reached the draft, and the error was corrected
  before publication. Worth generalizing: a prompt's own calendar framing is
  not itself a verified source, even when it originates from the orchestrating
  step rather than from memory — treat it with the same scrutiny as any other
  claim and verify independently.
- **NEW at edition 91 — a weekday-name slip can recur even after a long clean
  streak and even within the same drafting pass that correctly computed other
  nearby dates.** See the dedicated "Two header details" entry above (Mon vs.
  Tue 22 Dec 2026) — twenty-five clean editions (66-90) did not make this
  edition's draft immune, and the fix was a dedicated post-draft grep-and-recheck
  of every weekday-date pair in the document, not reliance on the recent
  streak.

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
  page rather than being pushed to a fifth. **Edition 91 WAS a spillover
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
  still get the number right if you do include one.** Edition 91's two charts
  both correctly cited the shared stockanalysis.com source number ([1]) in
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
  reused successfully at editions 77-91: the Section 6 day-ahead table
  should not re-state information that's already in Section 3's policy-rate
  table either** — when many central-bank decisions cluster in the same
  forward window, list them as one consolidated row pointing back to Section
  3's table (current rates, exact dates) rather than repeating each bank's
  current rate across both sections.
- **The disclosure box is a correction box.** What stays on page 1 is
  **corrections only**: a figure published in an earlier EDITION'S PDF that
  turned out to be wrong, or a premise-level correction. **Omit the box
  entirely on an edition that corrects nothing**, which will be most of them.
  Edition 91 omitted the box (edition 90's published figures all reconciled
  cleanly against edition 91's own cross-checks).
- **All sector and ETF material belongs to Section 1 — by request since
  edition 49.** Section 1 keeps its snap-grid tiles and recap paragraph and
  gains the sector-ETF chart plus the narration of how each sector did in
  the session. **Section 2 is purely single-stock**.
- **Section 3 carries a central-bank policy-rate table.** Columns: **Central
  bank | Policy rate | Last change | Next decision**. The Fed goes first,
  then whichever of the BoE, BoJ, ECB, SNB, Norges Bank, Riksbank, RBA, BoC
  and Banxico the window actually touches — eight to ten rows is the working
  range. **Edition 91 used the full 10-row table again; only Banxico's own
  "next decision" cell remains unavailable and correctly marked so rather
  than dropped, per the Annex B convention** (all other banks' next-decision
  dates are now resolved, closed threads).
- **Charts: two fixed, a third only when earned — changed at edition 49.**
  The **sector-ETF performance chart always goes in Section 1**, and the
  **single-stock movers bar always goes in Section 2**. Neither may
  duplicate a table. A **third chart is allowed only when positioning or
  volatility is genuinely the day's dominant story** and goes in the section
  it belongs to. **Edition 91 did not use one** — fresh CFTC data existed and
  the VIX term structure moved sharply, but neither was judged the day's
  dominant story (the US-China truce extension and the hot-PCE-but-rally-
  anyway shape were).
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
  through 91.
- Where sources disagree, use the more authoritative one **and** disclose
  the disagreement. AP's "How major US stock indexes fared" and the Reuters
  market wrap are normally the most reliable for index closes — but check
  they're actually indexed for the target date before relying on them.
  **Edition 91 found AP/Reuters coverage for the just-closed Dec 23 session
  not yet indexed by search at research time** — CNBC's live markets blog,
  Investrade's market review, and swingfolio.com's daily close recap, all
  three independently citing identical point changes, were used instead and
  are an acceptable substitute when the usual AP/Reuters wraps are not yet
  searchable, provided at least two independent outlets agree exactly.
- Watch for date confusion: aggregators routinely republish the prior
  session's data under the current date, and search-engine results can
  surface a different YEAR's coverage of what looks like the same calendar
  date. Always check a dated article's own claimed magnitude AND direction,
  and its stated YEAR, against the underlying price-history table or primary
  filing, not just its date. **Edition 91 hit this twice: a websearch for
  Anthropic's own Dec 23 move surfaced mostly Dec 15-19 coverage (a different
  session) before stockanalysis.com's own dated history table gave the
  correct Dec 23 figure; and the first market-close search surfaced several
  Dec 23, 2025 (the prior year) AP recaps before year-appropriate 2026
  coverage was located — always check the stated year explicitly.**
- Run a dedicated verification pass on any figure two research passes
  disagree on, or any single surprising/highly-consequential finding, before
  publishing. **Edition 91 applied this to: the actual index closes (the
  first-pass ETF-proxy estimates were deliberately superseded by a dedicated
  follow-up search once three independently-corroborating named outlets were
  located); Henry Hub's Tuesday-anchor discrepancy (flagged rather than
  silently resolved, since no arbitrating source was found); and the
  US-China truce-extension story (corroborated across five independent
  outlets before being treated as resolved, given no primary treasury.gov/
  ustr.gov page was found).**
- **Premarket is not the close, and the close is not the after-hours
  earnings reaction — and an after-hours reaction does not necessarily hold
  into the next regular session.** Oracle remains the clearest multi-edition
  example on record: a muted AH pop that did not hold, five further
  increasingly-smaller regular-session extensions, then a two-session
  reversal (edition 90, 91) on a chip-sector selloff/no-driver-found basis
  respectively — eight distinct, non-contradictory price points across seven
  sessions, easy to conflate if not read carefully.
- **FX cross-vendor status and the CBOE feed's failure-pattern history are
  both tracked in ONE place each under Standing Facts above.**
- Cross-check every inline `[n]` reference against Annex C (and vice versa)
  programmatically once source counts climb past approx. 30 — **and
  regardless of count whenever any table cell cites more than one source, or
  whenever ANY bullet/prose sentence cites more than one source**. Edition 91
  landed 25/25 clean on its final `check_refs.py` invocation (an earlier
  intermediate draft briefly had an unused Annex C entry, caught and fixed
  before the first render), with zero combined-sup-tag and zero `</td><sup`
  instances found by the dedicated greps either. Re-run `check_refs.py` after
  every fix, not just once at the end.
- Run `grep -c '~' briefing.html` before rendering (expect 0). **Edition 91
  found zero stray tildes on the first check**, a fifth straight clean
  edition (87-91).
- **When a company's actual reported earnings figures are unobtainable via a
  name search or the company's own IR site, go STRAIGHT to a direct SEC
  EDGAR CIK-based 8-K lookup rather than treating it as a fallback of last
  resort.** Reused at edition 91 for Rubrik (CIK 0001943896) and Ciena (CIK
  0000936395), both re-confirming no new 8-K.
- **When a Federal Register document keeps truncating on a single long
  fetch, retry as a paginated/ranged fetch of the API endpoint rather than
  the same long fetch again.** Not needed at editions 82 through 91.
- **A primary document (a court opinion, a central bank's own press release,
  an official calendar page) is directly fetchable far more often than this
  report used to assume — don't settle for "consistent secondary coverage"
  if a primary document is plausibly reachable.** **Edition 91 reused this
  discipline successfully for BEA's own GDP/PCE press-release PDFs and the
  Census Bureau's own new-home-sales and durable-goods release PDFs — all
  four fetched and read directly rather than relied on secondhand — and for
  Jensen Huang's own posted written Senate testimony (banking.senate.gov),
  which on direct reading did NOT contain language previously attributed to
  him via partial secondary corroboration (see the dedicated Standing Facts
  entry).** whitehouse.gov's presidential-actions list was also checked
  directly (and found NOT to contain a S.6088 signing, closing that specific
  question for this edition even though it leaves the underlying thread
  open). Banxico's own site remained unreachable across a sixth straight
  edition, continuing the pattern that this technique's success rate varies
  institution to institution and edition to edition.
- **NEW at edition 78 — when trimming a CSS multi-column Annex block
  (`.cols2`/`.cols3`) for page budget, cut actual words/characters from the
  remaining entries, not just the count of entries.** **Reused at edition 91:
  the Method-note phantom-stranding fix (see Production notes below) was
  resolved by shortening wording across several Annex A/B bullets and most
  Annex C source entries, not by deleting any entry.**
- **NEW at edition 79 — before trimming a stranded Annex block any further,
  check first for bullets that merely restate a table Note cell or an inline
  prose sentence found elsewhere in the document; cut these outright rather
  than just shortening their wording.** Not needed at edition 91 (every
  Annex A/B bullet trimmed carried information not otherwise stated).
- **NEW at edition 80 — a "phantom stranding" (only a small trailing element
  falls to the next page despite ample visible white space remaining) is a
  DIFFERENT failure shape from a genuinely overflowing column block, and
  needs a correspondingly smaller fix.** **Triggered again at edition 91,
  twice in the same render sequence: first the whole annex stranded behind a
  stray `pagebreak` div on a spillover edition (the standard first-render
  signal, not itself an error), then — after deleting the pagebreak — only
  the Method note itself stranded alone on page 5 despite ample white space
  on page 4.** Both were resolved by, respectively, deleting the pagebreak
  div and then trimming Annex wording — see Production notes below for the
  exact sequence.

## Known-hard-to-source (expect to mark unavailable, or use the workaround below)
- **VVIX, VIX9D, VIX6M, SKEW, MOVE index, CBOE daily put/call ratio:** try
  CBOE's own `cdn.cboe.com` (redirects to `cdn-api.cboe.com`) delayed-quotes
  JSON endpoint first, under the `quotes/` path with a leading underscore
  (e.g. `_VIX.json`). The feed's exact access requirements keep shifting
  edition to edition — **edition 91 needed browser-style User-Agent +
  Referer + an explicit Origin header to clear a Cloudflare 403** (slightly
  more than edition 90's own note). **Edition 91's own session (CBOE feed,
  Wednesday 23 Dec close):** VIX 15.68 -9.63%, VIX9D 12.75 -15.00%, VIX3M
  19.16 -4.82%, VIX6M 21.53 -2.97%, VVIX 81.53 -6.66%, SKEW 154.80 +1.61%
  (all hand-computed and matching the feed's own percent-change field exactly
  — a third straight clean edition for that bug). The term structure
  steepened further into contango on a sharp, broad vol crush.
- **Dated GICS 11-sector tables / same-day sector performance:**
  Stockanalysis.com's ETF price-history pages return same-day closing price
  and % change for the SPDR Select Sector ETFs — the standing default.
  **Edition 91 fetched all 11 directly again** (11 of 11 closed higher, a
  clean sweep): Industrials (XLI) +1.28%, Technology (XLK) +1.26%, Real
  Estate (XLRE) +0.90%, Materials (XLB) +0.86%, Health Care (XLV) +0.68%,
  Utilities (XLU) +0.60%, Financials (XLF) +0.49%, Consumer Staples (XLP)
  +0.47%, Communication Services (XLC) +0.34%, Consumer Discretionary (XLY)
  +0.26%, Energy (XLE) +0.15%. Independently corroborated by CNBC's own
  sector-leader/laggard figures, which matched exactly.
- **NYSE/Nasdaq closing breadth:** not obtainable as an official statistics
  table. The "X of 11 sectors closed higher" sector-ETF read remains the
  best available breadth proxy (**11 of 11 at edition 91**, confirmed via a
  plain recount of the listed sector figures and independently matched by
  CNBC's own "all eleven S&amp;P sectors finished the day higher" wording).
- **Dealer gamma:** zerogex.io remains fully unusable (re-confirmed at
  edition 92 via a quick spot-check — all widgets render placeholder "--"
  values), extending its failure streak further; no need to spend more than a
  quick check on it going forward. **optioncharts.io continued to publish
  usable, dated single-name options data at edition 92** (30-day IV and
  call/put ratios for NVDA, AMD, AVGO, SMCI, DELL, HPE, ORCL, ANT and RBRK,
  all explicitly dated "Dec 24, 2026" in the page's own FAQ text, confirming
  genuine half-day data rather than a stale snapshot), with only ONE small
  internal inconsistency this time (NVDA's main data block showed 46.05% IV30
  against 46.1% in the FAQ text — a single borderline rounding case, down
  from the multi-ticker pattern seen in some prior editions); half-day
  options volumes were thin for smaller names (e.g. RBRK's 3.71K contracts)
  and should be read as lower-confidence than the mega-cap names.
  marketrebellion.com was not re-attempted this edition; treat its
  availability as inconsistent edition to edition rather than a reliable
  standing source.
- **Official CME FedWatch probabilities:** direct fetch again failed at
  edition 92 (unreachable, as at every edition tried so far, both via WebFetch
  and a direct `curl` with a browser UA — HTTP 403). **A materially better
  workaround was found at edition 92: Kalshi's own trade-api, queried
  directly** (`api.elections.kalshi.com/trade-api/v2/events/
  KXFEDDECISION-27JAN`, cross-checked against the `/markets/trades` endpoint
  for freshness) **rather than relying on secondary citations of either
  Kalshi or CME FedWatch** — this returned a live, timestamped order book
  (approx. 87-88% for a 25bp January hike). Treat this as the preferred
  technique going forward for this meeting (see the dedicated Standing
  Facts/Fed entry above); keep trying a direct CME fetch each edition too, as
  the 26-27 Jan meeting approaches, in case it becomes reachable.
- **Official CME/ICE/Comex settlement prices:** frequently unobtainable via
  direct fetch; Yahoo Finance futures price-history pages remain the
  reliable workaround for WTI/Brent/Henry Hub (see the dedicated
  vendor-revision-trap entry above for this edition's Henry Hub and Brent
  caveats). **westmetall.com (LME copper) at edition 92: Wednesday 23 Dec's
  figure ($11,843.00/t cash, $11,911.00/t 3-month) matched its anchor
  exactly, an ELEVENTH straight edition using this exchange-direct source
  cleanly — but Thursday 24 Dec's own settlement was NOT YET PUBLISHED as of
  research cutoff**, despite corroborating context that LME base metals ran
  their own early-closing Electronic Closing Pricing window (approx.
  1:30-2:40pm London time) on the half-day — likely a publication lag rather
  than a new standing gap; try again first at edition 93 before treating it
  as unavailable.
- **Official Treasury par yields:** RESOLVED at edition 81, confirmed clean
  for an ELEVENTH straight edition at 91 via home.treasury.gov's own daily
  par-yield-curve table (2yr 4.86% +1bp, 10yr 5.03% +1bp, 30yr 5.42% +1bp for
  23 Dec, from Tuesday's 4.85%/5.02%/5.41% anchor, which matched exactly) —
  the standing first-class source ahead of FRED.
- **CFTC CoT:** publishes under the twice-weekly cadence (Monday data the
  following Wednesday, Wednesday data the following Friday), confirmed via
  CFTC press release 9336-26. CFTC's standard web page remains
  Cloudflare-challenge-blocked; CFTC's own public Socrata API
  (publicreporting.cftc.gov, dataset `gpe5-46if`) remains the reliable
  default workaround. Edition 91 found a fresh report posted (Monday 21 Dec
  position data, published on schedule Wednesday 23 Dec) — Asset Manager
  net long positions: ES 901,921 contracts (up from 890,877), NQ 74,413
  contracts (up from 73,379), RTY 14,553 contracts (up sharply from 8,853,
  approx. +64%) on the standard consolidated codes. **A new methodology
  wrinkle: edition 91's "% of open interest" figure for ES did not
  reconcile against the prior report's stated percentage using the same
  apparent method — use raw net-contract counts (directly comparable period
  to period) until this is resolved; no fresh report posted at edition 92 to
  re-test it against.** **Edition 92 confirmed no new report posted inside
  its window (most recent `report_date_as_yyyy_mm_dd` in the Socrata dataset
  is still 2026-12-21), and separately corrected the "nominally due Friday
  25 Dec" framing by fetching cftc.gov's own release-schedule page directly:
  December's listed dates are 4, 11, 16, 18, 23, 30 — no 25 Dec date ever
  existed on the schedule. The next report is due 30 Dec 2026.**
- **GBP/USD, EUR/USD, USD/JPY, DXY cross-vendor status — see the dedicated
  Standing Facts entry.** Edition 92: DXY 106.06 (-0.24% vs. the published
  Wednesday anchor of 106.32; a freshly-pulled Wednesday figure of 106.37
  differed slightly from that anchor, the latest recurrence of DXY's
  persistent small vendor inconsistency; Investing.com's own Thursday
  quote, 106.12, carried an explicit live/intraday caveat so Yahoo's settled
  106.06 was preferred), EUR/USD 1.0675 (-0.26%), GBP/USD 1.2750 (-0.38%),
  USD/JPY 161.809 (+0.12%) — the latter three all reconciled their Wednesday
  base to the published anchor exactly, with no equivalent gap. Investing.com
  WAS cross-checked for DXY specifically this edition (see above); babypips
  was not re-tested.
- **Gold/silver clean close on a non-event day:** USAGOLD remains a confirmed
  permanent standing gap, not attempted since edition 39. **Edition 92 found a
  new vendor-internal inconsistency on both metals — see the dedicated
  vendor-revision-trap entry above for the full detail**: MetalCharts.org's
  own two page families disagreed with each other and with the previously
  published Wednesday anchor for both gold ($3,608.55 anchor vs. $3,610.49 vs.
  $3,625.64) and silver ($41.98 anchor vs. $41.732 vs. $42.10); Thursday's own
  levels (gold approx. $3,636.9/oz, silver approx. $42.46/oz) converged
  cleanly across both MetalCharts pages regardless.
- **China CPI/PPI (monthly), China Q3 GDP, US GDP/PCE/import-export
  prices/industrial production, University of Michigan consumer sentiment,
  China's October PMI, the November 2026 Philadelphia Fed survey, Q3 2026
  GDP second estimate + corporate profits, October 2026 durable goods
  orders, the 25 Nov 2026 Beige Book, the November 2026 Richmond Fed
  Manufacturing Index, the November 2026 ISM Manufacturing PMI, the November
  2026 ISM Services PMI, October 2026 factory orders, November 2026 CPI,
  November 2026 retail sales, November 2026 industrial production, the
  December Philadelphia Fed Manufacturing Index, November 2026 export
  prices, November 2026 housing starts/permits, and the November 2026
  Chicago Fed National Activity Index, and now Q3 2026 GDP's THIRD estimate,
  November 2026 PCE/core PCE, November 2026 new home sales and November 2026
  durable goods orders (all resolved at edition 91):** all closed threads —
  see Standing Facts above. UMich final December sentiment and the
  Conference Board's November LEI are both resolved at edition 88 via strong
  secondary corroboration rather than a direct primary fetch — low priority
  to re-attempt a primary fetch absent a contradiction. November housing
  completions remain unavailable (Annex B). Jobless claims (week ended 19
  Dec) resolved at edition 91 via a successful direct dol.gov fetch; next
  release (week ended 26 Dec) may also be holiday-shifted — check at edition
  92.
- **Henry Hub natural gas:** the front-month contract remains **NGF7
  (January)** — no roll confirmed, though edition 92's -11.80% Thursday move
  is flagged as possibly roll-related (see below). **Yahoo Finance's NG=F
  price-history page remains the standing default**, but the vendor-
  retroactive-revision trap first caught on this instrument at edition 91
  remains UNRESOLVED at edition 92: Yahoo's Tuesday 22 Dec figure still shows
  $3.579 (not the $3.489 this report originally published for that date).
  **Edition 92's own Thursday 24 Dec figure ($3.125, a huge approx. -11.80%
  move on the disputed Wednesday base of $3.543) is flagged explicitly as
  unusual for a session whose volume fell only approx. 35% (markedly less
  than WTI's approx. 60% drop) — no independent confirmation was found; it
  may be a genuine weather-driven move or a front-month-expiry effect.**
  Continue using Yahoo Finance NG=F as the standing default but treat this
  instrument's recent figures with elevated caution; seek a second
  corroborating source at edition 93 if practical, given two straight
  editions of unresolved anomalies.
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
  34, updated with fresh data at editions 78, 83, 86, 88-89 and 91 (ES, NQ
  and RTY legs all reconciled cleanly on a raw-contract basis as of edition
  91 — see the dedicated Standing Facts entry for the new %-of-OI
  methodology caveat).
- **Named-desk confirmation of individual index-fund passive-flow figures**
  tends to come from independent research Substacks/blogs rather than a
  sell-side desk by name — treat as citable but note it's not a
  bulge-bracket named source.
- **Analyst price targets on NVDA/AMD/AVGO:** the dry spell fully closed out
  as of edition 84. No new dated analyst action of any kind (upgrade,
  downgrade, or price-target change) on any tracked name was confirmed at
  edition 91 or 92 despite a dedicated search each time (edition 92's search
  only surfaced items already stale relative to its own window).
- **Single-aggregator-only movers lists need individual verification.**
  Edition 92 continued this discipline, individually re-verifying each
  tracked ticker via stockanalysis.com history tables (and SEC EDGAR
  CIK-based lookups for Rubrik/Ciena specifically) — a new near-miss WAS
  found this time (Nvidia $141.83 vs. Rubrik $142.82, approx. 0.69% apart,
  the third straight edition this specific pair has produced one — see "Two
  header details" above), correctly attributed with no risk of confusion.
- **The DOL's weekly initial-jobless-claims release document** — not
  re-attempted at edition 92 since no new release fell inside its window
  (the week-ended-19-Dec print, released a day early Wed 23 Dec, was already
  covered by edition 91; the week-ended-26-Dec print was confirmed via
  ActionForex's calendar to NOT be due on Thu 24 or Fri 25 Dec). **Open for
  edition 93: try the direct dol.gov path first for the week-ended-26-Dec
  release, keeping Trading Economics and investinglive.com ready as the
  fallback, and check explicitly whether this release is holiday-shifted
  given the New Year's Day holiday falls in the same stretch.**
- **federalregister.gov's direct search interface remains blocked**
  (first logged at edition 48). **The Federal Register's own developer API
  (`federalregister.gov/api/v1`) remains the clearly-established first
  approach whenever the search UI is blocked.** Not needed again at editions
  82 through 91.
- **SEC EDGAR's `cgi-bin/browse-edgar` company-search page (filtered by CIK
  and form type 8-K) is a highly reliable, fast way to confirm both WHETHER
  a company has reported on a given date and to find the accession number
  for the underlying exhibit — though a NAME search can still miss a filing
  a CIK search would find, or worse, return a different (legacy/inactive)
  entity's CIK entirely.** Edition 91 used it again for Rubrik (CIK
  0001943896, confirmed still no new 8-K since 30 Nov) and Ciena (CIK
  0000936395, confirmed still no new 8-K since 10 Dec) — neither filing
  status explains its respective session's move.
- **ECB's current policy rate — remains LIVE** (deposit 2.75%, main refi
  2.90%, marginal lending 3.15%, effective 23 Dec 2026), unchanged since
  edition 87, no contradiction found at edition 91. **The Council's next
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
  SEVENTH straight edition (87 through 92) — open for edition 93; edition 92
  found banxico.org.mx now reachable (an access improvement) but with no
  relevant calendar/succession content on its homepage, and further
  secondary color on the succession question (Expansión/El CEO/Bloomberg
  Línea coverage of Sheinbaum's 17 Dec remarks — see the dedicated Standing
  Facts entry).**
- **Riksbank's December vote split and next decision date — BOTH remain
  CLOSED THREADS, unchanged and not re-touched since edition 90.** The vote
  split from the 16 Dec hold is CONFIRMED UNANIMOUS via the Executive
  Board's own minutes of the 15 Dec meeting (published 22 Dec 2026 via
  riksbank.se directly, resolved at edition 90); the next decision date
  remains 2 Feb 2027 (meeting), decision 3 Feb 2027, resolved at edition
  87 — do not re-derive either.
- **A primary Supreme Court slip opinion is directly fetchable when a case
  name and docket number are known: `supremecourt.gov/opinions/<term>pdf/
  <docket>_<hash>.pdf`, readable via `pdftotext`.** Technique proven at
  edition 81; not needed again through edition 91, but kept in mind for any
  future legal/regulatory thread where a specific case is identifiable.
- **An official body's own calendar/schedule page, fetched directly, can
  resolve a long-unconfirmed date thread.** Proven repeatedly (SCOTUS at 81,
  Banxico and the Lutnick format at 82, Riksbank and the ECB timing at 86,
  the BoE and Riksbank at 87, the BoJ and ECB at 89, the Riksbank minutes at
  90). **Edition 91 reused this for BEA's and the Census Bureau's own
  GDP/PCE/new-home-sales/durable-goods release PDFs and for the Senate
  Banking Committee's own posted written-testimony document (Huang's).
  Edition 92 reused it again for cftc.gov's own release-schedule page**,
  which directly corrected a standing misassumption about the CFTC's next
  report date (see the dedicated Standing Facts entry) — **while Banxico's
  own site, newly reachable at edition 92, still did not carry the specific
  content sought, now across seven straight editions.** Standing guidance
  reinforced: try the direct fetch first, but success rate varies institution
  to institution and is not guaranteed even for a body that has worked
  directly in a prior edition, and a site becoming reachable does not
  guarantee it carries the specific content sought.
- **NEW at edition 92 — a prediction market's own trade-api, queried
  directly, can be a materially better rate-odds source than either a
  blocked exchange page (CME FedWatch) or a secondary citation of one.**
  Kalshi's `api.elections.kalshi.com/trade-api/v2/events/<ticker>` endpoint,
  cross-checked against its `/markets/trades` endpoint for freshness
  (timestamped trade prints prove the quote isn't stale even when a
  market-metadata field looks outdated), gave a live, directly-sourced
  approx. 87-88% reading for the Jan 2027 FOMC hike odds — reuse this
  technique as the first-choice approach for this meeting going forward,
  before falling back to secondary CME FedWatch citations.
- **Oracle's own investor-relations press releases, hosted on q4cdn.com and
  linked from the JS-rendered investor.oracle.com landing page, ARE directly
  fetchable once the underlying PDF/exhibit URL is located.** Not needed
  again at editions 88-92 (Oracle's core figures are fully settled); the
  technique remains available for any future earnings-release sourcing
  problem of the same shape.
- **A primary legislative/regulatory story, or a fast-moving government
  announcement, can be reconstructed from a cluster of independently-sourced
  wire-syndicated news articles even when no single primary government
  source is directly fetchable or shows the action yet.** Proven at edition
  90 for the Export Controls Modernization Act's House passage (congress.gov
  blocked, clerk.house.gov blank); **reused successfully again at edition 91
  for the US-China tariff-truce extension** (no treasury.gov/ustr.gov page
  found, but five independently-sourced outlets citing the same named
  officials, quotes, and terms were treated as sufficient corroboration) —
  when a government tracking page shows blank/no-session results or is
  simply unreachable, and strong independent wire corroboration exists,
  trust the corroborated wire reporting rather than treating the blocked or
  blank government page as authoritative silence.

## Production notes (technical)
- Charts: matplotlib → PNG, referenced from HTML. **Figsize should scale to
  the chart's category count, not use one fixed size for everything.** Use
  `(9.8, 1.55)` as the baseline for an 11-category sector-ETF-proxy panel,
  but **default to `(9.8, 1.75)` for any 11-category sector panel going
  forward**, per the theory (confirmed across many editions since 83) that
  the trigger is category count, not value clustering. **Default to
  pad_frac=0.30** for the sector-ETF panel regardless of height — **edition
  91 used this default again for its own 11-category panel (11 of 11 ETFs
  higher) and rendered cleanly on the first attempt.** For a movers chart,
  pad_frac in the 0.18-0.30 range depending on clustering — **edition 91
  used pad_frac=0.20 for a 10-category panel spanning +10.92% to -6.41%
  (ratio approx. 1.70x, well under the approx.-5x capping threshold),
  rendering cleanly on the first attempt.** **Always render and visually
  inspect (via the Read tool) the actual PNG at or near full resolution
  before embedding it** — edition 91's two charts both rendered clean on the
  first attempt with no label overlap and correctly cited the shared Annex C
  source [1] in both axis labels.
- **Capped-outlier label-overlap fix (from edition 45):** shorten the
  per-bar suffix to a single trailing asterisk and add one footnote to the
  chart's x-axis label instead. No edition since 45 has actually needed
  outlier capping; edition 91's approx. 1.70x ratio remained far under the
  approx.-5x threshold, same as most recent editions.
- **A grouped (two-series) horizontal bar chart — needed for the CFTC
  Asset-Manager-vs-Leveraged-Funds positioning chart — requires custom chart
  code.** Built at editions 44, 49, 54, 65, 78, 83; **not needed at editions
  84 through 91** (fresh CoT data existed at edition 91, but positioning was
  not judged the day's dominant story).
  A figure-level legend (`fig.legend(...,
  loc="lower center", bbox_to_anchor=(0.5, 0.0))` combined with
  `fig.tight_layout(rect=(0, 0.12, 1, 1))`) remains the pattern to reuse next
  time a fresh CoT report becomes the dominant story.
- PDF: HTML → Chromium print-to-PDF via Playwright. Launch Chromium with an
  explicit `executablePath` and `--no-sandbox`. Do not run `playwright
  install`.
- Set margins in **exactly one place** — either the CSS `@page` block or the
  Playwright `page.pdf()` margin option, never both. Edition 91 used the
  established `page.pdf()`-only pattern again with no issue.
- **At most ONE forced `page-break-before` in the whole document:
  immediately before Annex A — and on a spillover edition, none at all.**
  **Edition 91 WAS a spillover edition** — sections 1-6 spilled onto page 4
  (the tail of the day-ahead table plus the sector-setup bullets), the single
  `pagebreak` div was deleted, and the annex converged below the spillover on
  page 4 after a further trim (see below). **Checklist reminder: run `grep
  -c 'class="pagebreak"'` right after drafting, before the first render** —
  the count should be 1 (non-spillover) or 0 (spillover; delete it only after
  a first render actually shows the spillover shape).
- **MAJOR LESSON from edition 60, reinforced repeatedly since: a CSS
  multi-column block can strand ANY of Annex A, B or C, the specific culprit
  varies edition to edition, and the highest-leverage fix also varies.**
  **Edition 91 hit the Method-note phantom-stranding shape specifically** (a
  single small trailing block — here, the `.method` div alone — stranded on
  its own page despite ample white space on the page before it) — this
  matches the pattern first logged at edition 80 and seen repeatedly since
  (85, 86, 89, 90). Resolved by shortening wording across several Annex A/B
  bullets and most Annex C source entries (cutting actual words, not entry
  count, per the edition-78 lesson), not by deleting content. `column-fill`'s
  default (`balance`) remains the right choice; the `auto` experiment from
  edition 60 remains reverted.
- **Every table's header row goes in `<thead>`, so a table that runs onto a
  second page repeats its header there.** The stylesheet carries
  `table thead { display:table-header-group; }` and `table tr
  { break-inside:avoid; }`.
- **A markup-correctness trap, logged at edition 47: nest every
  `<sup class="ref">` tag inside a `<td>...</td>` pair, never as a sibling of
  one inside a `<tr>`.** Editions 55 through 91 all ran the proactive grep
  and found zero instances, a THIRTY-SEVENTH consecutive clean sweep.
- **A DIFFERENT, newly-caught markup trap at edition 81: never combine two
  citation numbers inside one `<sup class="ref">` tag.** `check_refs.py`'s
  regex only matches one bracketed number per tag, so a combined tag
  silently fails to register either citation as "used." Clean again at
  edition 91 (a second straight clean edition after 90 restarted the "needed
  no fix" streak following edition 89's single recurrence) — keep running
  the dedicated grep unconditionally every edition regardless of recent
  streak length.
- Always verify the render: `pdftoppm -png -r 100` (or similar) and actually
  read the page images before delivering. **Edition 92 needed TWO renders**,
  an improvement on edition 91's three: the first draft came back at 5 pages,
  sections 1-6 spilling onto page 4 (the day-ahead table's tail and the
  sector-setup bullets) with the forced `pagebreak` div still pushing the
  annex to a fifth page — the standard first-render spillover signal, not
  itself an error. Deleting that single div and re-rendering converged
  cleanly to 4 pages on the SECOND render, with visible white space to spare
  below the Method note on page 4 — no Method-note phantom-stranding this
  time. A separate, small fix was also made between renders: a `rowspan`
  used to group four tickers under one shared driver sentence rendered with
  the driver text vertically centered within the merged cell (a valid but
  visually awkward default), so it was replaced with a combined-ticker single
  row instead — a markup-quality fix, not a page-count one. Final source
  count 24/24 clean, zero stray tildes, zero combined-sup-tag and zero
  `</td><sup` instances, all on the first check. Recent render-count history:
  88 one render; 89 two renders (spillover); 90 two renders (spillover); 91
  three renders (spillover, then Method-note phantom-stranding); 92 two
  renders (spillover only, no stranding).

### Working settings (current baseline — retightened at edition 39 under
genuine evidence of overflow; confirmed stable across many editions'
genuinely different content volumes. Treat as the durable default; the lever
to pull on a high-volume or overflowing day is first checking for duplicated
content across sections, then merging/trimming redundant content, then
considering a citation-count-AND-wording reduction or cutting a third chart
entirely — not loosening the CSS further.)
- Letter size. Body **8.0pt** / line-height **1.20**, serif; `p`
  margin-bottom **2.4px** (matching the template baseline; editions 82
  through 92 all used this unchanged — content/annex/chart fixes, not CSS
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
  reused at editions 77-92: when many central-bank decisions cluster in
  the forward calendar, consolidate them into one Section 6 row rather than
  repeating Section 3's per-bank detail.** An optional "Commodities &amp; FX
  levels" table (combined commodities/FX/Treasuries, 10-17 rows) is the
  standing default primary table for Section 4; **edition 91 used 11 rows**
  (WTI, Brent, Henry Hub, gold, silver, LME copper cash+3-month, DXY,
  EUR/USD, GBP/USD, USD/JPY, combined Treasury row); **edition 92 used the
  same 11-row structure** (LME copper's Thursday cells marked unavailable
  per Annex B rather than dropped).
- **Edition 88 needed only one render to converge; 89 and 90 each needed two
  (both spillover cases); 91 needed three (spillover, then a Method-note
  phantom-stranding case); 92 needed two (spillover only, converged cleanly).**
  Reinforces yet again that page pressure tracks how the draft was written
  more than how much news there was to cover. Resist the temptation to
  loosen the CSS baseline further in response to any single edition's render
  count or page shape — in either direction.

**Chart selection guidance.** Placement is not editorial for the first two
charts:

- **Sector-ETF performance chart → Section 1 (Market recap), every
  edition.** Same-day closes by default. **Edition 92 used a single-day
  bar**: 11 of 11 sectors higher, a second straight clean sweep — Comm.
  Services (+1.21%) and Real Estate (+1.19%) led, Technology (+0.45%, the
  prior session's leader) the still-positive laggard. Used the default
  taller 1.75in figsize and pad_frac 0.30, rendered cleanly on the first
  attempt.
- **Single-stock movers bar → Section 2 (Equities), every edition.**
  **Edition 92 used 10 categories** (MP, ANT, DELL, HPE, ORCL, AMD, KLAC, MU,
  AMAT, CIEN) — spanning the AI-hardware/software extension, the
  chip-equipment/chip-majors pullback, MP Materials' continued rare-earth
  trade, and Ciena's third straight unexplained decline; GM, RBRK, RH, COST,
  HLT, KMB, RGTI and IONQ were covered in the table/prose but not the chart
  itself, consistent with the 10-category convention. The MP/ANT ratio
  (approx. 1.36x) was comfortably under the approx.-5x outlier-capping
  threshold — no capping needed.
- **A third chart only when positioning or volatility is genuinely the
  day's dominant story**, never to fill a page:
  - Fresh CFTC CoT data → the ES/NQ/RTY asset-manager-vs-leveraged-funds
    positioning chart, in **Section 5**. Built at editions 24, 34, 39, 44,
    49, 54, 65, 78, 83. **Not needed at edition 92** — no fresh report posted
    inside its window (confirmed via cftc.gov's own schedule: the next
    report is due 30 Dec 2026, not inside edition 92's window). Likely
    opportunity: edition 93's window may or may not include the 30 Dec
    report depending on exactly when it runs — check at edition 93.
  - A single dominant earnings print with a clean, well-sourced
    implied-vs-realized-move story → a three-bar implied/historical-average/
    realized move chart in **Section 2**. Not used at editions 55 through
    92 — no edition in this stretch has sourced clean implied-vs-realized
    data for a single dominant earnings print.
  - A holiday/preview edition with no fresher data → VIX futures term
    structure with event annotations, in **Section 5**. Not used at
    editions 55 through 92 (edition 92's own VIX move continued a vol crush
    but fresh data existed elsewhere, so this framing did not apply, even on
    a holiday half-day).

**Edition 93 (expected to cover Monday 28 December 2026's full regular
session — the first session after the Christmas holiday; no half-day or
holiday framing applies to it, unlike editions 91 and 92).** Edition 92
covered Thursday 24 December 2026's Christmas Eve half-day: a quiet,
broad continuation of the rally (all four indices and all 11 sector ETFs
higher for a second straight session), a reversal in sector leadership
(Technology flipped from leader to laggard as chip-equipment/chip-major
names pulled back with no identified catalyst even as AI-hardware/software
names extended gains), a flagged-but-unresolved -11.80% Henry Hub move, a
corrected CFTC release-schedule assumption, and a firmed (approx. 87-88%)
Fed rate-path read via a new direct-Kalshi-API technique. Verify directly
rather than assuming:
- **Has China's government confirmed the US-China tariff-truce extension to
  10 July 2027?** Still no Chinese government statement found either way as
  of edition 92 — the closest available remark (MOFCOM's Huang Ling, 17-18
  Dec) predates the US announcement and gave no specific date.
- **Has President Trump signed the Export Controls Modernization Act of
  2026 (S.6088) yet**, and does any chip-sector reaction extend or fade on
  that news (or its continued absence)? Still unsigned as of edition 92's
  cutoff, four sessions after passing both chambers.
- **Does Ciena's (CIEN) now three-session pattern of unexplained moves
  (-7.36%, +0.89%, -2.56%) continue, and does any EDGAR filing or named news
  driver finally surface** — this is now this report's newest multi-session
  unexplained single-stock thread, following Rubrik's own effective
  resolution.
- **Does the chip-equipment/hardware-hyperscale complex produce a 15th
  distinct shape, and does the NVDA/RBRK ticker-price near-miss pattern
  (now three editions running) continue or break** — track both direction
  AND magnitude for the complex, per the standing lesson.
- **Whether Anthropic's volatility (-7.17%, +10.92%, +2.71% across its last
  three sessions) settles into a normal range, or remains unusually elevated
  for a newly-indexed mega-cap.**
- **Medline's actual Nasdaq-100 (vs. Russell 1000/3000) index membership** —
  newly uncertain as of edition 92; confirm before resuming its inclusion in
  the Nasdaq-100-newcomers cluster.
- **A hearing date for any of the Nvidia-linked Senate Banking Committee
  individuals (board chair Harvey Jones; directors Suzanne Nora Johnson,
  John Dabiri, Stephen Neal; GC Tim Teter; Commerce's Jeffrey Kessler), and
  whether Nvidia's board responded to the committee by the reported 31 Dec
  2026 deadline** (which falls inside this edition's likely window).
- **Banxico's next scheduled decision date and Deputy Governor Jonathan
  Heath's successor** — both still unsourced after SEVEN straight editions
  (87 through 92); banxico.org.mx is now reachable but its homepage carries
  no relevant content, so try a deeper path on the site (not just the
  homepage) in addition to news searches.
- **Whether the CFTC's next Commitment of Traders report (due 30 Dec 2026
  per cftc.gov's own schedule, confirmed at edition 92) actually posts on
  that date.**
- **Whether the Henry Hub vendor-revision discrepancy resolves, recurs on a
  different instrument again, or (per edition 92's new findings) the
  MetalCharts.org dual-page-family inconsistency or the Yahoo
  header-vs-table inconsistency recur on gold/silver/Brent again.**
- **A market-wide options put-call ratio and session-matched implied
  vol/skew for Oracle, Anthropic and the AI/chip complex** — unobtainable
  for a sixth straight edition (88 through 92) as dated, session-matched
  figures.
- **Whether weekly initial jobless claims (week ended 26 Dec) are released
  on a holiday-shifted date** — not yet due inside any window checked so far.
- **LME copper's Thursday 24 Dec settlement**, not yet published by
  westmetall.com as of edition 92's cutoff — likely just a publication lag;
  confirm.

Dates to hold on to (edition-to-session mapping: 90 published Wed 23 Dec,
covering Tue 22 Dec; 91 published Thu 24 Dec, covering Wed 23 Dec; 92
published Fri 25 Dec, covering Thu 24 Dec's half-day). US government funding:
RESOLVED (CR to 19 Mar 2027, signed 12 Dec 2026 — no tracking needed until
that date approaches). Bank of Japan HIKED to 1.50% 18 Dec 2026; next meeting
21-22 Jan 2027. NYSE's Christmas Eve half-day (24 Dec 2026) and Christmas (25
Dec 2026, NYSE closed, this edition's own publish date) are both now settled
history; next full regular session Monday 28 Dec 2026. Riksbank's 16 Dec
decision CONFIRMED UNANIMOUS via its own 22 Dec 2026 minutes (closed thread).
US-China tariff truce extended from 10 Jan to 10 Jul 2027 (Bessent/Greer, 23
Dec 2026; China's own confirmation still pending). December CPI due 13 Jan
2027; December PPI due 14 Jan 2027; November/December import-export prices
due 15 Jan 2027; December 2026 jobs report confirmed for Fri 8 Jan 2027;
November JOLTS due Tue 5 Jan 2027; FOMC minutes (from the 9 Dec hike) due Wed
30 Dec 2026. Next FOMC meeting 26-27 Jan 2027 (rate-path odds approx. 87-88%
for a hike per a direct Kalshi API read at edition 92); next BoC meeting 27
Jan 2027; Norges Bank's next decision 21 Jan 2027; BoJ's next meeting 21-22
Jan 2027; USTR excess-capacity ITC hearing 25 Jan 2027 (hearing-request
deadline 5 Jan 2027); Nvidia-related further Senate testimony sought by 29
Jan 2027 (board/GC/Commerce response to committee letters reportedly sought
by 31 Dec 2026); Bank of England's next decision 4 Feb 2027; next RBA
meeting 8-9 Feb 2027; Riksbank's next decision 3 Feb 2027 (meeting 2 Feb);
ECB's next meeting 3-4 Feb 2027; Lagarde expected to step down 7 Feb 2027
(one source said 8 Feb); SNB's next assessment 18 Mar 2027. Banxico's next
decision date and Heath's successor both remain unsourced (seven straight
editions, 87 through 92).
**The next monthly settled-facts audit falls on whichever edition covers
the first NYSE session on or after 1 January 2027** (i.e. not the edition
covering Monday 28 Dec's session — the one after that, which falls in
January; by simple calendar arithmetic, with 1 Jan 2027 itself a Friday
holiday and the following days a weekend, the first NYSE session of 2027
is plausibly Monday 4 Jan 2027, though this has not yet been independently
confirmed against NYSE's own 2027 holiday calendar).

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

**The spec carried into edition 92 was over the 100,000-byte threshold
(147,994 bytes) — this run (producing edition 92's own carried-forward spec)
condenses the log again.** This run folds edition 90 into the mega-block
(now "Editions 1-90"); edition 91's own full-detail entry is condensed down
to a medium paragraph; edition 92 is added in full detail. There is no
maximum size; condensing is housekeeping done by the run itself, not a check
to pass.

**Editions 1–90 (condensed):** established the format (edition 1 baseline;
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
to two); 28/28 sources clean, one stray tilde caught and fixed. Edition 86
(Thu 17 Dec, covering Wed 16 Dec): a sharp, broad risk-on reversal — this
edition's own stated sector-breadth figure ("9 of 11") was later shown to be
a drafting-stage miscount of its own listed sector figures, which actually
summed to 8 of 11 (corrected the next edition via a page-1 correction box) —
led by Technology (XLK +2.99%). S&amp;P 500 6,974.08 (+1.2%), Dow 47,916.42
(+0.4%), Nasdaq Composite 23,448.50 (+1.5%), Russell 2000 2,606.77 (+0.8%),
all cross-checked cleanly against edition 85's own published Tuesday closes.
Jabil's (JBL) Q1 FY2027 beat-and-raise was the session's largest
single-stock mover (+20.99% to $287.42); a broad, largely uncatalyzed
rebound across the AI/cloud/hardware complex (Ciena +13.68%, AMD +9.30%,
Supermicro +9.25%, Dell +8.18%, HPE +4.03%, Nvidia +3.41%, Broadcom +3.07%).
Oracle extended its post-earnings pop a second session (+3.79% to $112.42)
and this edition finally obtained its primary RPO figures (Q2 FY2027 $638bn
vs. Q1's $664bn, approx. -3.9% q/q). Rubrik rose +6.27% to $113.48, a TENTH
consecutive unexplained session. RH rose +4.66% to $59.01, its first up
session after three straight declines. Riksbank held its policy rate at
2.00% on 16 Dec; the ECB's standing 16-vs-17-Dec decision-timing ambiguity
resolved to day 2 (17 Dec); the Trump-Xi G20 dinner produced only a partial,
one-sided (Chinese-only) readout. November retail sales printed (headline
$748.7bn, "virtually unchanged" m/m, +6.2% y/y). The vendor-retroactive-
revision trap recurred a 4th time in 5 tracked editions, touching oil. The
VIX complex fell sharply (-6.42% to 23.77) to an ELEVENTH straight clean
CBOE read. Converged in THREE renders; 21/21 sources clean, one stray tilde
caught and fixed. Edition 87 (Fri 18 Dec, covering Thu 17 Dec): a page-1
correction fixed edition 86's own sector-breadth miscount (8 of 11, not 9);
an 11-of-11 sector clean sweep (only the second ever) lifted S&amp;P 500
7,196.60 (+3.2%), Dow 48,973.79 (+2.2%), Nasdaq Composite 24,420.18 (+4.1%),
Russell 2000 2,667.86 (+2.3%); Lutnick's public Senate Banking testimony
produced no fresh Nvidia de-rating catalyst and a broad chip rally
dominated (NVDA +11.75%, AMD +11.60%, SMCI +10.42%, ORCL +6.75% its fourth
straight post-earnings extension); Rubrik rose to $119.68, an eleventh
unexplained session, producing the closest-ever ticker-price near-miss
against Oracle's $120.01 (approx. 0.28%); Birkenstock's analyst-attribution
dispute resolved; "Super Thursday" split (BoE held 4.00% 5-4, Norges held
4.50%, Banxico held 6.25% 4-1 Heath's final dissent, ECB hiked 25bp to 2.75%
deposit, its third 2026 hike and Lagarde's expected last); Riksbank's next
decision resolved to 3 Feb 2027; the vendor-revision trap recurred a fifth
time in six editions with a new DXY-specific mismatch; VIX crushed to 20.38,
a twelfth straight clean CBOE read; converged in two renders, 27/27 sources
clean. Edition 88 (Mon 21 Dec, covering Fri 18 Dec, weekend-spanning): the
BoJ hiked 25bp to 1.50% (7-2), its highest since 1995, capping a week with
five central banks moving (Fed, BoC, BoE, ECB, BoJ); a record quad/triple-
witching session (approx. $7.6tn options notional) extended the rally into
a second straight 11-of-11 sector clean sweep: S&amp;P 500 7,301.33
(+1.46%), Dow 49,574.63 (+1.23%), Nasdaq Composite 24,888.18 (+1.92%),
Russell 2000 2,687.17 (+0.72%); two index reconstitutions took effect
(S&amp;P 500's December rebalance; the Nasdaq-100's annual reconstitution
adding Anthropic, GM, Hilton and Kimberly-Clark); Rubrik's unexplained
streak reached a twelfth session (+9.67% to $131.25); Oracle extended to a
fifth straight post-earnings session (+0.37%); Micron's beat-and-raise drew
a -6.22% selloff on guidance-vs-expectations while Darden's EPS miss drew a
+5.99% rally on raised guidance; the BoE's and Norges Bank's next-decision
dates both resolved (4 Feb 2027, 21 Jan 2027); the vendor-retroactive-
revision trap recurred on WTI a second straight edition while an apparent
Brent anomaly proved a contract roll; the DXY-specific internal-
inconsistency trap recurred a second straight edition; the VIX complex
crushed to 17.39 (-14.67%) but the CBOE feed's percent-change bug recurred,
breaking a four-straight clean streak; converged in a single render — the
first clean, non-spillover edition since edition 84; 26/26 sources clean.
Edition 89 (Tue 22 Dec, covering Mon 21 Dec, weekend-spanning, the first
session after Friday's quad/triple-witching expiry): all four indices
extended a FOURTH straight gain but breadth narrowed sharply to just 6 of 11
sectors higher: S&amp;P 500 7,349.16 (+0.66%), Dow 49,799.83 (+0.45%),
Nasdaq Composite 25,017.28 (+0.52%), Russell 2000 2,695.66 (+0.32%). Capital
One agreed to acquire Cars.com for $17.00/share cash (CARS +31.96%); General
Motors rose +7.44% in its first Nasdaq-100 session. Rubrik's unexplained
streak reached a THIRTEENTH session (+6.21% to $139.40); RH sharply reversed
its bounce (-7.21% to $56.53); Costco broke its drift (-1.00% to $1,030.56);
the AI/chip complex split along a new fault line (chip-equipment fell,
chip-hardware/hyperscale rose); Anthropic's first Nasdaq-100 session fell
-4.24%. The Nasdaq-100's full reconstitution list was confirmed (five adds:
Anthropic, GM, Hilton, Kimberly-Clark, Medline; five removals: Alnylam,
CoreWeave, DexCom, Microchip, Old Dominion). BoJ's next meeting confirmed
21-22 Jan 2027, ECB's for 3-4 Feb 2027, the Dec 2026 jobs report confirmed
for Fri 8 Jan 2027. The vendor-retroactive-revision trap did NOT recur
(breaking a 6-of-7 run); Brent produced a new, unresolved contract-labeling
conflict; LME copper and Treasury yields extended clean streaks to a NINTH
straight edition. The CFTC's NQ/RTY reconciliation failure from edition 88
was explained (multiple contract codes under one headline label). The CBOE
feed's percent-change bug did NOT recur. Converged in TWO renders (a
spillover case); the combined-sup-tag trap recurred once, breaking a
five-straight clean streak; 24/24 sources clean, zero stray tildes. Edition
90 (Wed 23 Dec, covering Tue 22 Dec): indices gave back part of Monday's
gain while sector breadth reversed back toward strength (9 of 11 higher);
the newly-passed Export Controls Modernization Act of 2026 (S.6088, House
331-0) drove a chip-equipment-led Technology selloff; Rubrik's record
13-session unexplained streak ended; Ciena opened a new unexplained-move
thread (-7.36%); quantum (Rigetti, IonQ) posted its sharpest declines on
record while cybersecurity stayed little-changed; Riksbank's 16 Dec hold was
confirmed unanimous via its own minutes, which also surfaced a prior
board-composition change (Hjelm succeeding Breman); Henry Hub's structural
sourcing problem was fixed via Yahoo's NG=F page; a fake aggregator-sourced
Oracle close was caught and discarded; converged in two renders, 26/26
sources clean.

**Edition 91 (condensed)** — Thursday 24 December 2026, covering Wednesday
23 December 2026's full session (a single NYSE session; Wednesday 23 Dec was
an ordinary regular session, NOT the Christmas Eve half-day, which fell the
following day — all four research passes caught and corrected an initial
mis-framing of this before publication). No monthly audit due; no correction
box needed. All four major indices extended a broad, unanimous rally through
a hotter-than-expected November core PCE print, sector breadth reverting to
a clean 11-of-11 sweep: S&amp;P 500 7,378.44 (+0.82%), Dow 50,106.46 (+0.65%,
back above 50,000), Nasdaq Composite 25,028.96 (+1.14%), Russell 2000
2,688.78 (+0.44%), all cross-checked by point-change arithmetic against
edition 90's own published closes and independently corroborated across
three outlets. The dominant macro story was a six-month US-China
tariff-truce extension (Bessent/Greer, deadline moved from 10 Jan to 10 Jul
2027, corroborated across five outlets though no primary treasury.gov/
ustr.gov page was found) — closing the "no US government readout" problem
that had run five straight editions but opening a new one: China's own
government confirmation. The Export Controls Modernization Act (S.6088)
remained unsigned. Chip-hardware names (Nvidia +4.36%, Supermicro +5.47%,
Dell +3.46%, HPE +2.93%, Broadcom +2.75%, AMD +2.52%) rebounded hard on the
truce optimism while chip-equipment names recovered only a fraction of
Tuesday's losses — an asymmetric reconvergence, the complex's thirteenth
distinct shape. MP Materials (new name) spiked intraday before fading to
close -1.84%. Quantum (Rigetti -6.41%, IonQ -4.56%) extended its decline for
a second straight session despite the broad rally and cybersecurity's full
rebound — a twelfth distinct shape, now genuinely decoupled from both market
direction and the chip-policy catalyst that originally triggered it.
Anthropic surged +10.92% with no confirmed driver. Rubrik and Ciena both
logged ordinary-sized moves (no new 8-K for either). Oracle, Micron extended
down streaks; Darden, RH, Costco posted small moves; the other Nasdaq-100
newcomers settled modestly positive. A new near-miss ticker-price collision
was found (Nvidia $140.81 vs. Rubrik $141.25, approx. 0.31% apart). On data:
Q3 GDP's third estimate confirmed +4.3%; November core PCE ran hot (+3.4%
y/y); November new home sales printed a large miss; a calendar sweep also
caught November durable goods orders (-1.6% m/m). Weekly jobless claims
(week ended 19 Dec) printed 181,000 unchanged, released a day early for the
holiday. Rate-path odds firmed to approx. 83-85% (secondary CME FedWatch
citations, consistent with Kalshi) — tracking formally resumed. Nvidia
governance: no hearing date set; Huang's own 3 Dec written testimony, read
directly, did NOT contain the "AI-system-ownership plan" language previously
attributed to him secondhand. Banxico's successor question gained new
secondary color (Sheinbaum: "not yet decided") but remained unsourced for a
sixth straight edition. The vendor-retroactive-revision trap recurred on
Henry Hub (Tuesday's figure revised from $3.489 to $3.579); WTI, Brent,
gold, silver, LME copper and Treasury par yields (11th straight clean
edition) all reconciled cleanly; DXY hit a data gap (null Wednesday bar),
worked around via Yahoo's rendered history page. The CBOE feed's
percent-change bug stayed clean for a third straight edition amid a sharp
vol crush (VIX -9.63% to 15.68); a fresh CFTC CoT report posted on schedule,
though its "% of open interest" figure for ES did not reconcile against the
prior report's stated percentage. Converged in THREE renders (a spillover
case, then a Method-note phantom-stranding case); edition 91's own draft
also caught and fixed a genuine weekday-name-trap instance in its meta line
("Mon 22 Dec" corrected to "Tue 22 Dec"), breaking a twenty-five-edition
clean streak; 25/25 sources clean, zero stray tildes.

**Edition 92 (most recent — full detail)** — Friday 25 December 2026,
covering Thursday 24 December 2026's Christmas Eve half-day session
(research window Wed 23 Dec 2026 20:00 ET through Thu 24 Dec 2026 20:21 ET —
a single NYSE session, non-weekend-spanning; equities/options closed 1:00pm/
1:15pm ET, bond market 2:00pm ET; today, Friday 25 Dec, is itself a full
market holiday and this edition's own publish date, with no session to
cover on it). No monthly audit due (next falls on the first edition covering
a session on or after 1 January 2027). No correction box needed — every
Wednesday 23 Dec figure this edition cross-checked (WTI, UST yields,
EUR/USD, GBP/USD, USD/JPY, LME copper) reconciled exactly against its own
published anchor.

**A quiet, broadly positive holiday half-day extended the rally a second
straight session: all four major indices higher and all 11 sector ETFs
higher for a second straight clean sweep**, though sector leadership
reversed sharply. S&amp;P 500 7,430.93 (+52.49, +0.71%), Dow Jones Industrial
Average 50,539.15 (+432.69, +0.86%), Nasdaq Composite 25,187.15 (+158.19,
+0.63%), Russell 2000 2,701.40 (+12.62, +0.47%) — all four reconciled
exactly by point-change arithmetic against edition 91's own published
Wednesday closes, cross-checked against stockanalysis.com's own SPY/DIA/QQQ
ETF-proxy moves; no AP/Reuters wire wrap was indexed for this specific
session at research time (expected, given the holiday news cycle), so index
closes are flagged as sourced to a data aggregator (Yahoo Finance, with
explicit half-day-close timestamps) rather than a narrative wire wrap.
Communication Services (XLC +1.21%) and Real Estate (XLRE +1.19%) led;
**Technology (XLK +0.45%) flipped from Wednesday's outright leader to
Thursday's laggard**, dragged by an uncatalyzed chip-equipment/chip-majors
pullback (AMD -1.34%, KLA -1.40%, Micron -1.41%, Applied Materials -1.52%,
Broadcom -0.32%, Lam Research -1.23%) even as AI-hardware/software names
extended gains (Nvidia +0.72%, Dell +2.48%, HPE +1.94%, Oracle +1.88%, first
up session after two down) — the chip-equipment-vs-hardware complex's
FOURTEENTH distinct shape, the two legs splitting apart again after edition
91's reconvergence. MP Materials was the session's largest mover (+3.69% to
$41.56, a second straight large move after edition 91's own, now elevated to
a tracked name). Anthropic extended its own outsized move a second session
(+2.71% to $157.05, after Wednesday's +10.92%) with no confirmed driver.
Ciena fell again (-2.56% to $267.35), a THIRD straight session of
unexplained moves and now this report's newest multi-session unexplained-
move thread; EDGAR confirmed no new 8-K. Rubrik logged an ordinary +1.11%
(a third straight unremarkable session). Quantum stabilized/reversed
(Rigetti +1.13% bounce, IonQ -0.61% milder decline) — cybersecurity was not
independently re-checked this edition, an open gap. A new near-miss
ticker-price collision recurred for a third straight edition, again the same
pair (Nvidia $141.83 vs. Rubrik $142.82, approx. 0.69% apart). No earnings,
M&amp;A, or new sell-side analyst actions were found inside the window.

**On macro: the US-China tariff-truce extension remained unconfirmed by
China** — the closest available remark, MOFCOM spokesperson Huang Ling
(17-18 Dec, predating the US announcement), said only China would "work to
further extend" the truce arrangements with no specific date given. The
Export Controls Modernization Act (S.6088) remained unsigned (whitehouse.gov
checked directly). On Nvidia governance, no hearing date has been set for
any named individual and the 31 Dec board-response deadline had not yet
passed. **Banxico's succession question deepened rather than resolved**:
Sheinbaum said she has unnamed "candidatas y candidatos," likely a woman,
with a nomination that might slip into 2027; banxico.org.mx became reachable
for the first time in six editions but carried no relevant content. **The
CFTC's "nominally due Friday 25 Dec" framing carried from edition 91 was
itself corrected**: cftc.gov's own release-schedule page, fetched directly,
never listed a 25 Dec date at all; the next report is due 30 Dec 2026. No US
economic data release fell inside the window (confirmed via ActionForex).
**Rate-path odds for the Jan 2027 FOMC meeting firmed to approx. 87-88%, a
higher-confidence read via a new technique: Kalshi's own trade-api queried
directly** (timestamped trade prints as recent as 20:09 ET), superseding the
secondary-citation approach used at edition 91; CME FedWatch remained
blocked on direct fetch.

**Commodities and FX produced three distinct sourcing problems in one
edition.** Henry Hub's Tuesday-figure vendor-revision discrepancy from
edition 91 remained unresolved, and Thursday's own level showed an unusually
large, flagged-but-unconfirmed approx. -11.80% move. **NEW: MetalCharts.org's
own two page families disagreed with each other AND with the published
anchor** on both gold and silver's Wednesday figures, though Thursday's
absolute levels converged cleanly across both pages. **NEW: Yahoo Finance's
own live quote-page header for Brent disagreed with its own historical-data
table**, flagging Thursday's -2.68% figure as a possible contract-roll
artifact rather than a clean move. WTI and UST par yields (12th straight
clean edition) both reconciled cleanly; DXY showed a further small
vendor-inconsistency (a freshly-pulled Wednesday figure differing slightly
from the published anchor); LME copper's Thursday settlement was not yet
published by westmetall.com as of cutoff (likely a holiday publication lag).

**The CBOE feed's percent-change bug did NOT recur for a FOURTH straight
edition** amid a continued vol crush (VIX -5.48% to 14.82, term structure
deepening further into contango); `last_trade_time` on five of six series
matched the official 13:15 ET half-day options close, strong evidence of a
genuine Thursday-dated read. No fresh CFTC CoT report posted inside the
window (consistent with the corrected 30 Dec due date). optioncharts.io
showed only one small internal inconsistency (NVDA's IV30, a borderline
rounding case), down from the multi-ticker pattern seen in some prior
editions.

**Converged in TWO renders** — an improvement on edition 91's three. The
first draft spilled sections 1-6 onto page 4 with the forced `pagebreak` div
still present, pushing the annex to a fifth page (the standard first-render
spillover signal); deleting the div converged cleanly to 4 pages on the
second render, with visible white space to spare — no Method-note
phantom-stranding this time. A `rowspan`-based table grouping was replaced
with a combined-ticker row after rendering with an awkward vertical-centering
default — a markup-quality fix, not a page-count one. 24/24 sources clean,
zero stray tildes, zero combined-sup-tag and zero `</td><sup` instances, all
on the first check. Every weekday-date pair in the draft was run through a
dedicated `date -d` check and found clean — a first clean edition following
edition 91's own caught instance. The sector-ETF panel used figsize (9.8,
1.75) at pad_frac 0.30 (11 of 11 sectors higher); the movers chart (10
categories, largest-to-second-largest ratio approx. 1.36x) rendered cleanly
at pad_frac 0.20.
