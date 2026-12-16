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
  applied correctly for **sixty-one straight editions (33 through 83)** —
  settled; stop re-confirming this specific rule every edition unless a future
  edition is caught getting it wrong again. Edition 83 read "Monday 14
  December 2026," covering Friday 11 December's session — confirmed correct
  (`date -d "2026-12-14" +%A` = Monday). **The body's new `d MMM yyyy` rule
  does NOT apply to this line** — see "Confirmed format (locked)". The date
  line stays long-form; only the dates inside sections 1-6 and the annexes are
  abbreviated.
- **The window line must start at the given research-window start, not
  earlier.** The reusable phrasing pattern (state the given window bounds
  first, the actual session covered in parenthetical) has now run clean for
  **fifty-five consecutive editions (29 through 83)** — treat as settled,
  same as the date-line rule above; stop re-confirming it by default. Edition
  83 phrased it "Window: Thu 10 Dec 2026 20:00 ET – Sun 13 Dec 2026 20:21 ET
  (Fri 11 Dec close, the window's one NYSE session; Sat–Sun carried no
  trading but are covered for news)" — continuing the pattern cleanly on a
  weekend-spanning window that still held only one NYSE session.
- **The date-line weekday-NAME trap (caught at edition 64) remains an active
  checklist item — it is a different failure mode from the two rules above and
  has not been promoted to settled.** Before typing the date line, run `date -d
  "<edition-date>" +%A` and compare against the weekday word you are about to
  write, and do the same for every other date mentioned in the body. Editions
  66 through 83 have all run this check and found it clean every time. Edition
  83 confirmed: `date -d "2026-12-14" +%A` = Monday (date line), `date -d
  "2026-12-11" +%A` = Friday (session covered), `date -d "2026-12-10" +%A` =
  Thursday (window start), `date -d "2026-12-13" +%A` = Sunday (window end),
  `date -d "2026-12-12" +%A` = Saturday (signing date), `date -d
  "2026-12-17" +%A` = Thursday (Banxico/Lutnick/BoE/Norges Bank), `date -d
  "2026-12-15"` = Tuesday (PPI/Riksbank meeting), `date -d "2026-12-16"` =
  Wednesday (Riksbank announcement/ECB/BoJ), `date -d "2026-12-18" +%A` =
  Friday (BoJ/ECB cluster end), `date -d "2026-12-25" +%A` = Friday
  (Christmas) — all matched the words used in the document.
  Continue running this check every edition; it has never been promoted to
  settled because the failure mode (a correct date with a wrong weekday word
  attached) is a drafting slip that can recur at any time, independent of
  whether the two higher-level rules above are being followed. **Edition 85
  ran the same check and found it clean again:** `date -d "2026-12-16" +%A`
  = Wednesday (date line), `date -d "2026-12-15" +%A` = Tuesday (session
  covered), `date -d "2026-12-14" +%A` = Monday (window start), `date -d
  "2026-12-17" +%A` = Thursday (Lutnick/BoE/Norges Bank/Banxico), `date -d
  "2026-12-18" +%A` = Friday (BoJ/ECB cluster end), `date -d "2026-12-24"
  +%A` = Thursday (NYSE early close), `date -d "2026-12-25" +%A` = Friday
  (Christmas) — all matched. Now clean for **20 straight editions (66
  through 85)**.
- **The ticker-identical/near-miss-price trap** (first caught at edition 67,
  reinforced at 77, tested narrowly at 79, clean at 80, a new closer near-miss
  caught at 81, clean again at 82) found no new near-miss at edition 83
  either — Friday's dense multi-name cluster (RH, DELL, NET, HPE, RGTI, SMCI,
  NVDA, CIEN, SAIL, AVGO, RBRK, BIRK, COST) had well-separated price levels
  throughout (closest pair was DELL $300.80 vs. NET $309.43, a approx. 2.9%
  gap, not a genuine collision). Continue the per-ticker individual-fetch
  discipline on every dense multi-name cluster regardless of whether the
  names share a sector, since the risk is drafting-stage transposition, not a
  sector-driven coincidence — this trap has now surfaced at unpredictable
  intervals (67, 77, 79, 81) and two clean editions in a row does not mean it
  is behind us. **Clean again at edition 84 and edition 85** — edition 85's
  tracked cluster (ORCL $108.32, RBRK $106.78, HPE $42.64, AMD $415.79, AVGO
  $349.95, CIEN $245.79, COST $1,011.81, RH $56.38, BIRK $23.85, NVDA
  $119.22) had no near-miss pair; continue checking every edition regardless.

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
the weekend. **Edition 83's window spanned a weekend but still held only one
NYSE session** (window Thu 10 Dec 20:00 ET – Sun 13 Dec 20:21 ET; Thursday 10
December had already been covered by edition 82, and Saturday/Sunday carry no
trading, so only Friday 11 December's session was new — the weekend itself
was covered for news only, which is how the government-funding resolution
and signing, both landing on non-trading days, were caught). **No new US
holiday fell inside editions 79 through 85's windows.** The next US market
holiday is Christmas (Friday 25 December 2026, NYSE closed) — now **nine days
out** as of this edition's date (16 Dec). **RESOLVED at edition 84, closing
the half-day-schedule thread this report had carried as open since
approximately edition 82:** NYSE's own hours-and-calendars page, fetched
directly, confirms **Thursday 24 December 2026 is a 1:00pm ET early close
(1:15pm ET for eligible options)**; Friday 25 December remains a full
closure (nyse.com, fetched directly at edition 84). **Note the
correct weekday is Thursday, not Wednesday** — earlier editions' spec text
(including this file's own prior draft, before edition 84's direct check)
had assumed "likely Wednesday 24 December," which is wrong; `date -d
"2026-12-24" +%A` = Thursday. This was caught and corrected before
publication (the briefing body itself used the correct "Thu 24 Dec 2026"
form) — a fresh instance of the standing weekday-name-trap checklist item,
this time in carried-forward spec prose rather than in the document body
itself. Worth a reminder: the weekday-name check applies to this spec's own
prose, not only to the rendered briefing.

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
part of the same sweep. **Editions 76 through 85 did not re-run the full
audit** (not due again until January 2027) but found no contradiction on any
settled row during any of these ten editions' own research, and edition
82's own SNB and Banxico resolutions were independently primary-confirmed in
the course of ordinary research anyway. Edition 85's macro pass freshly
re-confirmed the Fed, BoC, BoE, SNB, Norges Bank and Riksbank-timing rows
directly against each bank's own site with no contradiction; BoJ's rate
level, the ECB's and Banxico's exact next-meeting date/time, and the RBA's
next-meeting date were carried forward unchanged (no contradiction found,
but not independently re-pulled from each bank's own primary page that
specific run — low priority, not urgent enough to force a fresh fetch ahead
of the January audit). **The January 2027 monthly audit
falls on whichever edition covers the first NYSE session on or after 1
January 2027.**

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
  confirmed directly against federalreserve.gov's own press-release text
  (independently fetched by two separate research passes, both landing on the
  identical primary URL and figures). This is the Fed's **second hike of
  2026** (first: 16 Sept, to 3.75%-4.00%; 28 Oct was a hold). The statement
  dropped October's wait-and-see language for affirmative action ("today's
  policy action will help support a timely return of inflation to the
  Committee's 2 percent goal"), while retaining "elevated" uncertainty
  language tied to geopolitical developments. The Board separately raised the
  discount rate to 4.25% and IORB to 4.15%, effective 10 Dec. **The updated
  Summary of Economic Projections (dot plot)** showed a median end-2027
  fed-funds projection of **4.6%**, up from September's 4.1% — 17 of 18
  participants now see the 2027 rate above the current midpoint — implying
  roughly two further 25bp moves next year; other 2027 medians: PCE inflation
  2.4%, core PCE 2.7%, unemployment approx. 4.2%, GDP growth 2.5%. **This SEP
  detail is secondary-sourced** (stocktitan.net, a Yahoo Finance live blog,
  cross-checked between the two but not independently primary-tabulated) —
  if an easy opportunity arises, primary-verify the exact SEP table at
  federalreserve.gov at a future edition, but this is low priority now that
  the headline decision and vote are primary-confirmed. Chair Kevin Warsh's
  press conference: called the labor market "close to full employment," said
  he'd be "hard-pressed to characterize overall financial conditions as
  tight," flagged "synchronous tightening" among global central banks (a
  theme the Bank of Canada's own same-day surprise hike reinforced), and said
  the hike was independent of Trump's public push for cuts. **Next meeting:
  26-27 January 2027**, per the Fed's own revised 2027 calendar (published 12
  Nov 2026) — a live date, re-verify as it approaches and do not assume it
  holds if the Fed revises its calendar again (it has already done so once
  this year). **Rate-path-odds tracking (DeFi Rate / CME FedWatch) is now
  DORMANT** until the Jan 26-27 2027 meeting approaches — no need to fetch
  odds every edition in the interim; resume active tracking once within
  approx. 2-3 weeks of that meeting. CME FedWatch's own practical
  fetch-failure streak (38 straight editions through edition 79, not
  reattempted at 80 or 81) is now moot for the same reason; retry only once
  odds-tracking resumes.
- **US-China tariff threads: now down to effectively THREE live/open items as
  of edition 81 — two of the five threads closed this edition.** Do not
  conflate: (1) the Section 301 178-product exclusion extension (Federal
  Register Doc. 2026-22925, resolved at edition 61) — settled; (2) edition
  63's second, narrower Federal Register filing (Doc. 2026-22867, the
  maritime/port-fee Section 301 action, suspended through 9-10 Jan 2027) —
  settled; (3) a related but DISTINCT Bureau of Industry and Security
  export-control suspension through 10 Jan 2027, identified at edition 66 —
  settled. **(4) RESOLVED (core question) at edition 81, after 20-plus
  editions of secondary-only sourcing:** the Supreme Court's own slip opinion
  (fetched directly and read via `pdftotext` from supremecourt.gov — *
  Learning Resources, Inc. v. Trump*, consolidated with *Trump v. V.O.S.
  Selections, Inc. v. Trump*, Nos. 24-1287 & 25-250) confirms a **6-3 ruling,
  decided 20 February 2026**, holding that "IEEPA does not authorize the
  President to impose tariffs" (Chief Justice Roberts wrote the lead opinion,
  applying the major-questions doctrine in part, joined in full or in part by
  Gorsuch, Barrett, Sotomayor, Kagan and Jackson; Justice Kavanaugh, joined by
  Thomas and Alito, filed the principal dissent; Thomas also filed a separate
  solo dissent). This closes the primary-sourcing question this report chased
  for over 20 editions. **What replaced the mechanism remains
  SECONDARY-SOURCED ONLY** (consistent across ASIL, Thomson Reuters Practical
  Law, Morgan Lewis and Bloomberg Law — not independently primary-verified):
  a capped **Section 122** global tariff (initially reported approx. 10%)
  took effect shortly after the ruling, lapsed on its 150-day statutory limit
  (**24 July 2026**), and was replaced the same day by a rebuilt program of
  **Section 301 duties on approx. 60 trading partners** (forced-labor framed,
  generally 10%-12.5%, covering approx. 99.4% of US imports by value by one
  estimate) — distinct from, but running alongside, thread (5) below. Lower
  priority for a future edition: primary-verify the Section 122/301-rebuild
  sequence if an easy opportunity arises; this is no longer the report's top
  open thread. **(5) CONFIRMED FURTHER at edition 81:** the USTR Section 301
  "excess capacity" China notice (Doc. 2026-24549, 91 FR 78284) was read in
  full for the first time via a paginated/ranged Federal Register API fetch
  (which succeeded where two straight editions of single long fetches had
  failed) — confirming the previously secondary-sourced **25 January 2027**
  ITC hearing date (hearing-request/comment deadline **5 January 2027**) and
  newly disclosing the proposed tariff structure: up to **20%** on non-Annex
  Chinese goods (net of any already-imposed forced-labor Section 301 duty),
  **10%** on Annex A goods, Annex B **exempt**, with an escalation clause to
  as much as **40%** if US-China engagement is judged inadequate. China's own
  extension (9 Nov 2026) of the reciprocal-tariff truce remains
  primary-confirmed on its side only. **New reusable technique: a Federal
  Register document that keeps truncating on a single long fetch should be
  retried as a paginated/ranged fetch of the API endpoint, not re-attempted
  the same way — this converged on the first try at edition 81.** No new
  development on any of the five threads was found at editions 82, 83 or 84.
  **NEW LIVE THREAD as of edition 85: the Trump-Xi G20 dinner, held Tuesday
  evening 15 Dec 2026 at Trump National Doral, Miami, at the close of the
  G20 Miami summit, with extending the reciprocal-tariff truce (thread 5's
  China truce extension, expires 10 Jan 2027) as its stated main agenda
  item.** White House officials had downplayed expectations of a major
  announcement beforehand; **no readout, joint statement or market reaction
  had been reported as of edition 85's own 20:21 ET cutoff** — genuinely
  pending, not a null result. **Open for edition 86: find the dinner's
  actual outcome/readout and any market reaction in trade-exposed names.**
- **Fed Chair: Kevin Warsh — SETTLED, stop re-verifying it every run.** No
  contradiction surfaced through edition 81; directly re-confirmed at edition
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
  editions 79-83, status unchanged from edition 78.** As of edition 78: Semafor
  reporting had senior White House officials saying the idea "should be taken
  seriously," that Trump had not yet raised it directly with Nvidia, and that
  no size, structure or timeline had been set; separately, Trump told the New
  York Post he had "thought about it" but was wary of insider-trading
  exposure. **Genuinely live and unresolved: continue watching for formal
  confirmation, denial or a specific mechanism**, though it has now gone five
  straight editions with no new development — lower priority than the items
  below unless something surfaces unprompted.
- **The NVIDIA/Huang governance thread — a new, still-unconfirmed policy
  disclosure at edition 83 drove a fresh single-stock read-across, layered on
  top of edition 82's congressional-appearance/market-reaction correlation.**
  Huang spent more than two hours Thursday 10 December in a
  closed-door, classified briefing before the House Intelligence Committee —
  his third congressional appearance in roughly two weeks — primarily
  questioned on his relationship with a former MegaSpeed executive; multiple
  outlets (CNBC, The Hill, ABC News) reported lawmakers left the session
  unsatisfied that the classified format had clarified the underlying
  national-security risk. NVDA fell -5.46% to $125.57 the same day (Wednesday
  close $132.82, +2.28%) amid a broad market selloff (see the edition-82 log
  entry) — **no outlet drew a confirmed causal line from the
  hearing to the stock move; disclosed as correlation only, consistent with
  this report's rule against assuming causation.** **NEW at edition 83, SECONDARY-SOURCED
  ONLY — Axios obtained Huang's prepared remarks for that same Thursday
  briefing, reporting a planned shift to Nvidia retaining ownership of
  integrated AI systems (starting with Vera Rubin) shipped to regional cloud
  providers, rather than selling them to/through server OEMs, explicitly
  framed as curbing chip diversion to China.** This was corroborated across
  several outlets (Hardware Busters, TrendForce, SCMP, and various financial
  aggregators) but **no primary Nvidia statement, SEC filing or official
  confirmation has been found** — treat the policy itself as well-corroborated
  secondary reporting, not yet primary-confirmed. It produced a clean,
  immediate single-stock read-across Friday 11 Dec: Dell -8.85% to $300.80
  (closing its own seven-session unexplained-move streak with this driver),
  HPE -3.70% and Supermicro -3.53% (both newly added to this report's
  single-stock tracking on the strength of this same read-across), while NVDA
  itself rose +1.56% to $127.53 (read by the market as favourable to Nvidia's
  own inventory/export-compliance control, though StoneX's Cody Acree cut his
  NVDA price target to $200 from $270, Buy maintained, citing the same
  lease-not-sell model tying up cash and pushing revenue timing out). **Open
  for edition 84: primary-confirm the ownership-shift policy itself** (try
  Nvidia's own investor-relations site, a future 8-K, or an official
  statement) **and watch whether Dell's, HPE's or Supermicro's share-price
  reaction extends, reverses, or stabilizes now that it has an attributed,
  if unconfirmed, driver.** **RESOLVED at edition 81
  (do not re-derive): the 10-Q question.** Nvidia's 10-Q was filed Wednesday 9
  December 2026 (EDGAR accession 0001045810-26-000101, period of report 25 Oct
  2026); a related NT 10-Q (filed 4 Dec) and an 8-K (filed the same day as the
  10-Q, accession 0001045810-26-000100) were also confirmed via direct EDGAR
  lookup. **The 8-K discloses compensation consequences of Jensen Huang's
  since-reversed 11 Nov resignation** (a Code of Conduct/conflict-of-interest
  violation, per the filing's own language): his base salary is cut to **$1**
  and he is barred from any cash incentive plan or new equity awards through
  the end of fiscal 2028 (including the normal March 2027 compensation
  cycle), on top of forfeiting approx. **$189m** of unvested equity at the
  time of his resignation. CFO Colette Kress and three other EVPs (Nicholas
  Parker, Debora Shoquist, Timothy Teter) each received **$15m** retention
  RSUs (vesting quarterly over two years, effective 8 Dec); Kress separately
  received a **$250k** cash stipend plus a **$20m** RSU grant in recognition
  of her November interim-CEO service. **Background (settled history, do not
  re-derive):** Huang resigned effective 11 Nov 2026, was reinstated as
  President/CEO/Board director 23 November 2026; Q3 FY2027 results (17 Nov)
  crushed consensus; Teter's (Nvidia's GC) own closed-door testimony (2 Dec)
  reportedly contradicted Huang's account of who oversaw export-control
  compliance; Huang testified PUBLICLY before the Senate Banking Committee on
  3 December, saying he believes Nvidia chips "are being smuggled" and is
  "not sure" he still holds a security clearance; the committee voted to
  authorize a subpoena of Commerce Secretary Howard Lutnick. **RESOLVED at
  edition 82: Lutnick's 17 December appearance is confirmed as a public, open
  hearing** — banking.senate.gov's own hearings page lists "Oversight of U.S.
  Export Controls," 17 Dec 2026, 9:00am, Hart 216, open session/hybrid
  format, Lutnick as sole witness, closing the format dispute flagged at
  edition 81. **No new development found at edition 84** on the Nvidia/Huang
  governance thread, the ownership-shift reporting, or the Trump/Nvidia
  equity-stake thread (now six straight editions quiet on the latter). **No
  new development found at edition 85 either** — no Tuesday-dated follow-up
  to Huang's 10 Dec House Intelligence briefing surfaced, no primary Nvidia
  confirmation of the AI-systems ownership-shift policy was found (now three
  straight editions secondary-sourced only), and the Trump/Nvidia
  equity-stake thread is now seven straight editions quiet. **Still
  genuinely open for edition 86:** any further formal Nvidia or White House
  response to the House Intelligence briefing or the ownership-shift
  reporting above; any market/analyst reaction to the 10-Q's actual contents
  beyond the compensation 8-K; the substance of Lutnick's 17 Dec testimony,
  now one day out as of this edition's date (16 Dec).
- **Closed thread (edition 72) — ADI's Tue 24 Nov -17.37% plunge now has a
  driver: a beat overshadowed by flat Q1 FY27 guidance, a margin shortfall
  and a much higher FY27 capex plan.** Not re-checked since edition 72 (an
  older closed thread).
- **Closed thread (edition 72), Dell's leg RESOLVED (secondary-sourced only)
  at edition 83 — the HP/Dell/Workday/Rubrik cluster's post-earnings drift
  finally produced a driver for Dell, but Rubrik remains fully unexplained
  across now SEVEN editions of dedicated search.** Thursday 10 Dec: Dell
  -6.79% to $329.99, a seventh straight unexplained session; Friday 11 Dec:
  Dell **-8.85% to $300.80**, but this move has a reported driver — see the
  Nvidia/Huang governance thread entry above (Axios's report of Nvidia's
  AI-system ownership shift, secondary-sourced only) — read-across confirmed
  the same session on **HPE (-3.70%)** and **Supermicro/SMCI (-3.53%)**, both
  newly added to this report's single-stock tracking. **The prior seven
  sessions of Dell's own unexplained moves remain formally unresolved
  historical data points; only Friday's specific move has an attributed
  cause.** Rubrik **-0.87%** to $104.25 Friday (EDGAR CIK 0001943896 confirmed
  no new 8-K since 30 Nov) — a seventh straight unexplained session. **Do not
  re-derive either company's core earnings figures (settled).** **NEW EDGAR
  lesson from edition 82, reinforced at 83: a name search for "Dell" can
  return a legacy/inactive entity's CIK** (0000826083, "Dell Inc.," inactive
  since 2013) **instead of the correct current filer** (Dell Technologies
  Inc., CIK 0001571996) — always confirm the entity name and recency of
  filings on the CIK's own EDGAR page before concluding "no 8-K found."
  **Edition 84: Dell, HPE and Supermicro all stabilized Monday with modest,
  broadly market-tracking moves** (Dell -0.73% to $298.61, HPE -1.64% to
  $41.45, Supermicro -1.76% to $21.20) — Friday's sharp read-across reaction
  neither extended nor reversed sharply; no primary Nvidia confirmation of
  the AI-system-ownership-shift policy was found this edition either (still
  open). **Rubrik fell -4.51% to $99.55 Monday, extending its unexplained
  streak to an EIGHTH straight session** (EDGAR CIK 0001943896 still shows
  no new 8-K since 30 Nov) — unambiguously the single longest-running
  unresolved single-stock thread in the report's history, with no
  attributed cause of any kind. **Edition 85: Rubrik ROSE +7.26% to $106.78
  Tuesday, still with no 8-K found (EDGAR CIK 0001943896 re-confirmed) and no
  driver of any kind — the streak continues (direction-agnostic) to a NINTH
  straight unexplained session.** Dell, HPE and Supermicro all stabilized
  further Tuesday with modest, market-tracking moves (Dell -0.10% to
  $298.30, HPE +2.87% to $42.64, Supermicro -0.52% to $21.09); still no
  primary Nvidia confirmation of the ownership-shift policy. RH's
  guidance-cut slide extended a THIRD session but decelerated sharply
  (-2.91% to $56.38 vs. Monday's -9.91%); no price target below Bank of
  America's $55 found, no stabilization confirmed either.
- **Rubrik (RBRK) Q3 FY2027 thread — see the HP/Dell/Workday/Rubrik cluster
  entry above for the latest unexplained moves; core figures (settled, do not
  re-derive): revenue $461.5m (+32% y/y) beating consensus, non-GAAP EPS
  $0.27, raised full-year guidance.** No December-2026-dated analyst action
  on Rubrik has been found through edition 84.
- **The edition-82 "beat/raise but the stock fell anyway" cluster split at
  edition 83: RH developed its own distinct, much larger story (see the
  dedicated RH entry below); Costco, Ciena and Birkenstock remain
  unexplained.** All four reported via SEC EDGAR 10 Dec 2026: **Costco
  (COST)** Q1 FY27 net sales $74.355bn (+12.7% y/y), comp sales +11.0% (US
  +12.2%), GAAP diluted EPS $5.66 (vs. $4.50, boosted by one-time
  tax/IEEPA-tariff-refund items), no formal guidance given — fell Thursday
  -1.38% to $1,066.32, then **a further -1.64% Friday to $1,048.88, no driver
  found either day**; **Ciena (CIEN)** Q4/FY26 revenue $1.80bn (+33% y/y),
  non-GAAP EPS $1.89, FY27 revenue guidance raised to $8.60bn&plusmn;$200m —
  fell Thursday -11.61% then **bounced +4.04% Friday to $243.01, a partial
  mean-reversion with no specific new catalyst found**; **Birkenstock (BIRK)**
  FY26 revenue &euro;2,350m (+12%), FY27 guidance revenue &euro;2,530-2,560m
  — fell Thursday -23.05% (the session's largest mover) then **stabilized
  +0.88% Friday to $25.23**, with a disputed Friday analyst action (one
  outlet credits a UBS downgrade, a better-corroborated one credits Williams
  Trading, Sell from Hold, PT $27 from $39 — firm attribution unresolved,
  Williams Trading used as the better-sourced claim). **Do not re-derive any
  of these three companies' core reported figures (settled); Costco (-1.17%
  Mon 14 Dec) and Ciena (+2.86%, a second straight bounce) continued
  drifting at edition 84 with no company-specific driver found either day.
  **Birkenstock's analyst-action attribution got MORE complicated at edition
  84, not resolved:** a dated Proactive Investors report (11 Dec) describes a
  UBS downgrade to Neutral from Buy with the price target cut 63% to $27 from
  $73 — the same $27 destination this report flagged, but from a different
  starting point than the $39 previously attributed to Williams Trading.
  Possible explanations, neither confirmed: two distinct actions that both
  landed on $27, or a transcription conflict somewhere upstream. **Edition
  85 tilted the resolution toward UBS without fully closing it:** a fresh
  dedicated look could not date the Williams Trading $27-from-$39 framing to
  December 2026 at all — the closest dated Williams Trading BIRK action
  found places a Hold-to-Sell move around October 2026 with a prior target
  near $44, not $39 — suggesting the Williams Trading attribution is most
  likely a mis-dated recycling of an older action rather than a genuine
  second December call, while UBS's PT $27 from $73 (dated 11 Dec) remains
  well-corroborated. **Treat UBS as the better-sourced attribution going
  forward, but this is a tilt, not a firm close — still open for edition 86
  if a cleaner primary source surfaces.** Costco (-2.39% to $1,011.81) and
  Ciena (-1.67% to $245.79) both continued drifting at edition 85 too, still
  with no company-specific driver found on either name.
- **NEW at edition 83 — RH's guidance collapse, the session's largest single
  mover.** RH fell a further -22.61% Friday to $64.46 (a five-year low, down
  more than 63% YTD) after an 8-K/A (SEC EDGAR, amending Thursday's earnings
  release) disclosed CEO Gary Friedman cut FY26 revenue-growth guidance to
  **2.7%-3.2%** (from 5.5%-7.0%) and adjusted EBITDA margin guidance to
  **12.7%-13.2%** (from 15.0%-16.2%) on a "sharp and sudden downturn" in
  housing, with FY27 capex guided down to **$100-120m** (from approx. $260m);
  net debt approx. **4.6x** trailing adjusted EBITDA ($2.38bn total debt,
  $103.9m cash). Wells Fargo downgraded to Equal Weight from Overweight, PT
  cut to $85 from $175, Friday 10:49am ET. **Do not re-derive these figures
  (settled); open for edition 84: whether the slide continues, whether
  further sell-side reactions follow the Wells Fargo downgrade, and whether
  AI-capex-adjacent credit concerns are seen spreading to other high-leverage
  consumer-discretionary names.** RH's already-known Q3 FY26 revenue/EPS
  figures (reported Thursday, swung to a GAAP loss) are unchanged and remain
  settled; this is new disclosure, not a correction, since the guidance
  cut/call activity falls just after edition 82's own Thursday 8:20pm ET
  cutoff. **Extended at edition 84: RH fell a further -9.91% to $58.07
  Monday as the sell-side cascade widened** — Citi (PT $115&rarr;$86), Bank
  of America (reiterated Sell, PT &rarr;$55), Goldman Sachs (PT
  $140&rarr;$65) and Guggenheim (downgraded) all acted Monday, on top of
  Thursday/Friday's Barclays, JPMorgan and Telsey Advisory actions. **Do not
  re-derive any of these figures (settled). Edition 85: RH fell a further
  -2.91% to $56.38 Tuesday, a THIRD straight down session but a sharp
  deceleration from Monday's -9.91% — no price target below Bank of
  America's $55 was found, and no stabilization was confirmed either; open
  for edition 86 whether the slide finally stabilizes, reverses, or a new
  below-$55 target appears.**
- **NEW at edition 84 — Oracle's Q2 FY2027 report, the session's dominant
  event, core figures SETTLED, do not re-derive.** Reported Monday 14 Dec
  after close (primary: investor.oracle.com press release): revenue
  $22.089bn (+38% USD/cc) beating consensus by nearly $1bn; cloud revenue
  $14.328bn (+80%), cloud infrastructure/OCI $10.037bn (+146%), cloud
  applications/SaaS $4.3bn (+10%); non-GAAP EPS $2.04 vs. approx. $1.89
  consensus, GAAP diluted EPS $1.58. FY27 capex guidance reaffirmed
  $90-95bn; six-month free cash flow -$29.814bn; RPO $638bn (+$115bn y/y,
  but approx. -4% sequentially per stocktitan.net — **this q/q figure
  remains secondary-sourced only; investor.oracle.com's press release was
  again unreachable via direct fetch at edition 85 (JS-rendered), so the
  primary RPO table has still not been independently re-extracted — open for
  edition 86**). Regular-session
  close $98.60 (+1.46%); after-hours reaction built from +0.64% (6:02pm ET)
  to +1.37%/$99.95 (7:59pm ET), double-sourced (stockanalysis.com and
  stocktitan.net agree) — a muted response to a large beat, plausibly tied
  to the RPO deceleration and cash-burn optics above. Guidance: Q3 FY27
  revenue growth 36-40%, cloud revenue growth 75-81%, non-GAAP EPS
  $2.03-2.11. **RESOLVED (the AH-reaction question) at edition 85: the
  muted AH move did NOT hold — ORCL extended sharply into Tuesday's regular
  session, closing +9.86% at $108.32 (stockanalysis.com, independently
  cross-checked via a second source), the session's largest single move and
  the one unambiguous bright spot on an otherwise 0-of-11-sectors risk-off
  day.** Oracle's own post-earnings implied vol crushed sharply (30-day IV
  80.5% Monday to 63.2% Tuesday, marketchameleon.com) — the realized +9.86%
  move came in below a dated pre-earnings implied-move estimate of approx.
  13-16%. **No Tuesday-dated article was found tying OCI/capex-linked chip
  or data-center names' moves specifically to Oracle's report** — NVDA fell
  a second straight session (-3.56%) with no driver found, while AMD
  (+1.78%) and AVGO (+0.53%) rebounded, a split not clearly read-across from
  Oracle. Closed as a dominant single-stock story; no further dedicated
  tracking needed unless a fresh Oracle-specific thread surfaces.
- **RESOLVED at edition 77, unchanged and not re-touched at editions 78-82 —
  MongoDB's and NetApp's own Q3/Q2 FY2027 reported figures**, recovered via a
  direct SEC EDGAR CIK-based 8-K lookup. **This remains the proven, reusable
  fix for this exact failure mode; use it FIRST, not as a fallback.** Edition
  81 reinforced this further, using the EDGAR-CIK-first approach successfully
  for NINE separate companies in one edition (Nvidia, Broadcom, Synopsys,
  AeroVironment, Chewy, Perma-Pipe, Photronics, Campbell's, plus confirming
  the absence of new 8-Ks for Dell and Rubrik), and edition 82 used it again
  for Adobe, Costco, Ciena, RH and Birkenstock (plus the Dell/Rubrik
  legacy-CIK catch above) — the technique scales cleanly
  to a dense multi-name earnings morning.
- **Salesforce (CRM) Q3 FY2027 thread — CLOSED at edition 79; the four-session
  post-earnings losing streak ended Monday 7 Dec (essentially flat).** Core
  figures (settled, do not re-derive): revenue $11.6bn (+13% y/y), non-GAAP
  EPS $4.14, reported Wednesday 2 December after close; Q4 guidance
  $12.14-12.29bn revenue, below Street. CRM fell a further -4.70% to $174.77
  on Wednesday 9 Dec with no company-specific news found — consistent with a
  broader tech pullback, not a revival of the original post-earnings thread.
  Not re-touched at edition 82 (CRM did not appear among Thursday's tracked
  movers); no further dedicated tracking needed unless a new
  company-specific driver surfaces.
- **The quantum-computing/cybersecurity-rotation thread — Thursday (edition
  82) added a FIFTH distinct shape: the cybersecurity cohort's reversal
  extended a third straight session while quantum itself reversed hard,
  again with no confirmed driver for either leg.** Tuesday (edition 80): a
  genuine, sourced catalyst (SailPoint's Q3 FY27 beat plus a Mizuho sector
  price-target round) lifted Fortinet +9.60%, Cloudflare +3.78%, Palo Alto
  +3.51%, SailPoint itself +11.12%, while quantum names (IonQ, Rigetti) were
  roughly flat. Wednesday (edition 81): the entire cybersecurity cohort
  reversed hard (Fortinet -4.74%, Cloudflare -7.02%, Palo Alto -3.23%,
  SailPoint -8.59%) with no catalyst found, while quantum (IonQ +3.61%,
  Rigetti +3.29%) extended modest, also-uncatalyzed gains. **Thursday:
  cybersecurity extended the reversal a third straight session** (Fortinet
  -2.51%, Cloudflare -5.36%, Palo Alto -3.67%, SailPoint -2.34%) **while
  quantum itself reversed hard the same day** (IonQ -6.68%, Rigetti -5.66%)
  — no catalyst found for either leg on Thursday either. **Friday (edition
  83) added a SIXTH distinct shape: the cybersecurity cohort split rather
  than moving uniformly, while quantum extended Thursday's reversal a second
  straight session.** Fortinet +1.00%, SailPoint +5.26% and Palo Alto +0.16%
  (essentially flat) all held up or rose, but Cloudflare fell -6.48% despite
  a same-day Jefferies upgrade to Buy from Hold (PT raised to $500 from
  $315) — a genuine upgrade-but-falls-anyway instance; no catalyst found for
  Cloudflare's drop specifically. Quantum: IonQ -3.40%, Rigetti -3.66%, both
  extending Thursday's reversal rather than bouncing — no catalyst found for
  either name. **Lesson reinforced yet again, now with a sixth distinct
  shape:** neither a genuine catalyst for one leg (nor even an upgrade on the
  specific name that then falls anyway) nor an established multi-session
  direction reliably predicts the next session for either cohort — continue
  verifying each leg fresh every session with no default assumption of a
  hold, a continuation, or a reversal.
- **Closed thread (edition 72) — Q3 2026 GDP second estimate (+4.3%
  annualized), corporate profits, October durable goods orders (+0.2% m/m)
  and the Fed's Beige Book, all released together Wed 25 Nov 2026.** Next GDP
  release (third estimate): 23 Dec 2026. Do not re-derive.
- **Closed thread (edition 72) — November 2026 Richmond Fed Manufacturing
  Index rose to 3 from -2.**
- **Closed thread (edition 75) — November 2026 ISM Manufacturing PMI:
  actual 55.4 against a Trading-Economics-sourced consensus of 55.0 (October:
  55.5).**
- **RESOLVED at edition 78, not re-touched at 79-81 — November 2026 ISM
  Services PMI:** headline **55.8%**, up 1.3pts from October's 54.5% and above
  the approx. 54.5% consensus. Next report (December data) due 7 January
  2027. Closed thread.
- **RESOLVED at edition 78, not re-touched at 79-81 — October 2026 factory
  orders:** **+1.0% m/m** total (vs. approx. +0.4% consensus), ex-transportation
  +1.3%. Closed thread.
- **Closed thread at edition 61 — October 2026 US CPI:** headline CPI-U +0.4%
  m/m seasonally adjusted, core +0.3% m/m. **BLS published NO year-over-year
  figures** — a gap tied to the 2025 appropriations lapse, not yet recurred.
- **Closed thread at edition 64 — October 2026 US PPI:** headline final
  demand +0.3% m/m / +6.5% y/y; core +0.5% m/m / +4.9% y/y.
- **RESOLVED at edition 85 — November 2026 US PPI** (bls.gov, released
  8:30am ET 15 Dec 2026): headline final demand **-0.1% m/m, +5.7% y/y**;
  core (ex-food, energy, trade services) **+0.4% m/m, +4.9% y/y**. A soft
  headline driven by a 1.4% drop in final-demand goods against a 0.5% rise
  in services. **No reliably sourced pre-release consensus figure could be
  found despite extensive searching across two straight editions (84, 85)
  — report actuals only and disclose the gap rather than fabricating a
  consensus.** Next PPI release (December 2026 data): mid-January 2027,
  exact date not yet sourced.
- **September and October 2026 jobs reports — both closed threads:**
  September: nonfarm payrolls +29,000; unemployment 4.2%. October: nonfarm
  payrolls +165,000 (later revised to +144,000), unemployment 4.1%.
- **RESOLVED at edition 78, not re-touched at 79-82 — November 2026
  employment situation report (released Friday 4 December 2026).** Headline
  nonfarm payrolls **-6,000** (first decline since July 2026) against a
  pre-release consensus of approx. +90,000; unemployment rate fell to **4.0%**
  from 4.1%. September payrolls revised down to +3,000; October revised to
  +144,000 — a combined 78,000 downward revision. **Standing lesson: the weak
  headline did NOT lower Fed hike odds** (DeFi Rate's blended read firmed
  rather than fell, and the Fed went on to hike anyway at the Dec 9 meeting)
  — read the whole report, not just the headline, before inferring a market
  direction. **Next report (December 2026 data) is due Friday, the first
  Friday of January 2027 — falls inside the window for the edition covering
  the first NYSE session of January, which will also be the next monthly
  settled-facts audit edition.**
- **RESOLVED at edition 82 — November 2026 CPI, released Thursday 10 December
  2026, 8:30am ET.** Headline CPI-U **-0.1% m/m** seasonally adjusted (the
  first monthly decline since June 2026) but **+3.7% y/y** — year-over-year
  reporting has now RESUMED after October's shutdown-related gap, closing
  that standing open question. Core CPI **+0.2% m/m, +2.9% y/y** (down from
  +0.3% m/m in each of the prior three months). The soft headline was driven
  by an 8.6% m/m drop in gasoline; food +0.5% m/m/+3.4% y/y, shelter +0.4%
  m/m/+3.7% y/y. Directly confirmed via bls.gov, independently cross-checked
  by three separate research passes landing on identical figures — high
  confidence. **Despite the soft headline, markets sold off sharply the same
  day** (see edition 82's own log entry) — core still running at 2.9% y/y
  gave no basis to lower rate-path expectations. **Next release (December
  2026 data): Wednesday 13 January 2027.**
- **Weekly initial jobless claims: week ended 5 Dec printed 193,000**, up
  12,000 from the prior week's unrevised 181,000, against a roughly 191,000
  consensus; the 4-week moving average fell to 191,750. Confirmed via a
  direct dol.gov news-release PDF fetch at edition 82 — **this breaks DOL's
  own long direct-fetch failure streak (HTTP 403 on prior attempts)**; treat
  as a hopeful but unconfirmed-to-repeat sourcing improvement, not yet a
  settled fix — retry the direct DOL path first at edition 83 but keep
  Trading Economics/investinglive.com ready as the fallback if it 403s again.
  **Next release (week ended 12 Dec) is due Thursday 17 December 2026.**
- **University of Michigan FINAL November 2026 consumer sentiment — closed
  thread as of edition 69.** Headline Index **51.5**.
- **November 2026 Conference Board Consumer Confidence — closed thread as of
  edition 71.** Headline **103.3**.
- **RESOLVED at edition 77, not re-touched since — November 2026 ADP
  National Employment Report:** +76,000 private-sector jobs. Superseded by
  December's report cycle; dropped granular tracking.
- **MBA weekly mortgage applications — RESOLVED at edition 82 via
  corroborated-secondary sourcing, after going completely unverified at
  edition 81.** Week ended 4 December 2026: total applications **-0.8%**
  seasonally adjusted, purchase index -4%, refinance index +8% (but -58%
  y/y), refinance share 41.8%, ARM share 11.8%; 30-year fixed rate rose to
  **7.35%** from 7.28% the prior week. mba.org itself still returned HTTP 403
  on every direct-fetch attempt at edition 82 — this reading rests on Trading
  Economics (direct fetch) plus HousingWire/WorldPropertyJournal secondary
  coverage, all agreeing, rather than a pure primary source. Try mba.org
  directly again at a future edition if an easy opportunity arises, but this
  thread no longer needs dedicated search effort every edition.
- **General principle for everything still live: do not assume a routine
  macro-calendar fact from memory or from the prompt's own framing — verify
  it fresh from a primary source every edition, exactly like any other data
  point, until an entry below is marked SETTLED.** Per-bank status as of
  edition 84 (no bank had a scheduled decision inside edition 84's
  single-session window; no contradictions found against the December
  monthly audit completed at edition 75; the ECB and Norges Bank rows below
  gained their first primary-sourced last-change dates this edition):
  - **Federal Reserve:** target range **4.00%-4.25%**, hiked 25bp 9 Dec 2026
    (see the dedicated SETTLED entry above for the full decision record).
    Next meeting **26-27 January 2027**.
  - **Bank of Canada:** **SURPRISE 25bp hike to 2.75%** on 9 Dec 2026,
    confirmed directly via bankofcanada.ca. Next decision: **27 January
    2027**, per the Bank's own published 2027 schedule. Not re-touched at
    edition 82.
  - **Bank of Japan:** current rate approx. **1.25%**. Most recent decision a
    HOLD (29-30 Oct 2026, 8-1 vote). Next meeting **17-18 December 2026**.
  - **Bank of England:** rate **4.00%**, hiked 25bp 5 November 2026 (8-1
    vote). Next decision **17 December 2026** ("Super Thursday").
  - **European Central Bank:** rate complex (deposit facility 2.50%, main
    refi 2.65%, marginal lending 2.90%) **SETTLED**; next Governing Council
    meeting **16-17 December 2026**. A specific "17 Dec/13:15 UTC" timing
    reference found at edition 79 remains secondary-sourced only (a market
    blog), not primary-confirmed. **The last-change date (16 September 2026,
    +25bp from 2.25%) was primary-confirmed for the first time at edition 84**
    via ecb.europa.eu's own press release — this had been carried in the
    policy-rate table for many editions without an explicitly sourced date;
    now closed.
  - **Reserve Bank of Australia:** held at **4.85%** (7-8 Dec 2026, unanimous,
    resolved at edition 80). Next meeting: **8-9 February 2027**, confirmed
    directly via rba.gov.au at edition 81.
  - **Swiss National Bank — RESOLVED at edition 82.** Held at **0.00%** at its
    final 2026 assessment (10 Dec 2026), a sixth straight hold, confirmed via
    snb.ch's own schedule page plus corroborating secondary German-language
    coverage (Raiffeisen, Wüest Partner, cash.ch, finanzen.ch); modestly
    hawkish language that it would "not hesitate to adjust policy" if
    inflation dynamics broaden. **Next assessment: 18 March 2027**, confirmed
    via snb.ch's own schedule page.
  - **Norges Bank:** current rate **4.50%**. Next full decision **17
    December 2026**, reconfirmed directly via norges-bank.no at edition 79.
    **The last-change date (23 September 2026, +25bp from 4.25%, decided
    unanimously, announced 24 Sept) was primary-confirmed for the first time
    at edition 84** via norges-bank.no cross-confirmed with a BIS speech
    mirror — closing the same kind of long-carried-but-never-sourced gap as
    the ECB entry above.
  - **Riksbank:** current rate **2.00%** (carried forward at edition 85, not
    independently re-pulled from riksbank.se that specific run; no
    contradiction found). Policy meeting **15 Dec 2026** (held inside
    edition 85's own window, but no outcome publishes until the next day),
    rate announcement/Monetary Policy Report **16 Dec 2026, 09:30 CET**
    (approx. 03:30 ET — after edition 85's own Tue 15 Dec 20:21 ET cutoff,
    so still outside it), press conference 11:00 — resolved at edition 80,
    not re-touched at 81 through 84. **The announcement is very likely
    inside edition 86's window** — get the actual decision, not the
    carried-forward rate.
  - **Banxico — RESOLVED at edition 82, closing a thread unresolved for 23
    straight editions.** Rate and vote remain primary-confirmed: cut 25bp
    from 6.50% to 6.25%, decision dated 5 November, 3-2 vote. **Next decision:
    Thursday 17 December 2026, 13:00 Mexico City time** — found via Banxico's
    own 2026 monetary-policy-announcement calendar PDF
    (banxico.org.mx/politica-monetaria), which also notes the December
    meeting's minutes will publish 7 Jan 2027, an exception to the normal
    two-week lag. This is a genuinely new primary document, not the same
    calendar-search path that failed at editions 79-81 — the fix was fetching
    the Anexo/calendar PDF directly rather than using the site's own search
    tool. **This date is still LIVE (the meeting hasn't happened yet); it
    becomes settled history only once the 17 Dec decision is confirmed.**
  - **Government funding/shutdown status — RESOLVED at edition 83, closing
    the report's single most urgent live thread after escalating right up to
    the deadline.** The Senate passed the House's narrower continuing
    resolution **82-14 on Friday 11 December 2026**, hours before H.R. 6500's
    11:59pm ET deadline (the House itself had already passed it 344-74 on
    Wednesday 9 Dec). It funds most of the government through **19 March
    2027**, and separately carries full-year Legislative Branch and Military
    Construction-VA appropriations through **30 September 2027**. Sen. Tammy
    Duckworth's attempt to force a vote on an Iran-operations-funding-cutoff
    amendment was blocked by Sen. John Barrasso under unanimous consent; no
    confirmation was found that Sen. Jerry Moran's reported FAA-funding
    amendment was actually offered (sources: NBC News, Federal News
    Network/AP, The Hill). **President Trump signed the bill Saturday 12
    December 2026**, per his own statement as reported by NBC News; an exact
    signing time was not found. **Closed thread — do not re-derive the vote
    count, dates or appropriations detail above.** The next funding cliff
    (19 Mar 2027) is far enough out to need no tracking yet; re-open this as
    a live thread only as that date approaches (treat similarly to how this
    edition treated 11 Dec once it came within about two weeks).**
- **China September 2026 CPI/PPI and October 2026 PMI — both RESOLVED, closed
  threads.**
- **China Q3 2026 GDP — RESOLVED at edition 45, closed thread.**
- **New Mexico v. Meta — the $25bn civil-penalty ruling remains substantially
  clarified but Meta's formal notice of appeal remains unconfirmed; low
  priority, not touched at 74-81.**
- **Calendar-awareness item: "equities-open, bonds-closed" US holidays need an
  explicit check every time they land in the window.** Columbus Day, Veterans
  Day, Thanksgiving and its Friday half-day are all now resolved/closed
  history. **No new US holiday fell inside editions 79 through 85's
  windows.** The DST transition remains resolved/settled. **NYSE's Christmas
  Eve half-day was primary-confirmed at edition 84 (Thursday 24 December
  2026, 1:00pm ET, via nyse.com's own calendar — not Wednesday, as earlier
  editions had assumed) — closed thread, do not re-derive.** Christmas (25
  Dec 2026, NYSE closed) is now 9 days out as of this edition's date (16
  Dec).
- **The vendor-retroactive-revision trap surfaced in a NEW, more severe shape
  at edition 82: not just a disagreement between vendors, but both tracked
  vendors' own historical tables for the SAME prior day silently changed to
  an identical new figure that differs from what each had independently
  published a day earlier.** For gold specifically, edition 81 recorded
  Investing.com $3,847.50 / Yahoo $3,810.90 for Wednesday 9 Dec; edition 82's
  fresh fetch of "Wednesday's" row on both vendors' own historical tables now
  shows an identical $3,801.80 for both — a same-day, same-value convergence
  that cannot be a coincidence and was not present a day earlier. The same
  pattern appeared on Henry Hub's Wednesday anchor. **This is a different
  failure mode from the ordinary cross-vendor gap or the intraday-snapshot
  artifact** — it looks like the vendors' own backend data for a recent prior
  session gets silently revised/replaced within a day or two, which breaks
  the standard edition-to-edition anchor-check technique for that specific
  instrument. **Working fix adopted at edition 82: when a vendor's own
  "yesterday" figure no longer matches what THIS report itself already
  published for that day, use this report's own previously-published figure
  as the % change base rather than the vendor's revised one, and disclose the
  revision explicitly** (as opposed to silently adopting the vendor's new,
  unreconcilable base). Continue checking the prior day's anchor every
  edition; when it fails to match AND both vendors now agree with each other
  on a new value, suspect a retroactive vendor-side revision rather than a
  fresh error of this report's own. **The trap RECURRED at edition 83, on a
  DIFFERENT anchor day than edition 82's own instance** — this time it was
  Thursday 10 Dec's row (not Wednesday's) that no longer matched what this
  report had itself published, again for gold and Henry Hub. Edition 82
  published Thursday's gold close as approx. $3,685/oz and silver's as
  approx. $42.92/oz (both three-source-corroborated at the time); edition
  83's fresh fetch of "Thursday's" row on both Investing.com's and Yahoo
  Finance's own historical tables now shows a mutually-agreeing but
  materially different figure (gold approx. 1.6% higher, silver approx.
  2.5-3% higher than this report's own published Thursday figures). The same
  working fix was applied: Friday's % changes used this report's own
  previously-published Thursday figures as the base rather than the
  vendors' revised row, with the revision disclosed explicitly. **This is
  now a second consecutive edition the trap has recurred, each time on a
  different anchor day — reinforcing that it is a standing, recurring
  vendor-side pattern rather than a one-off, and that the fix (check this
  report's own last-published figure for that exact calendar day before
  trusting either vendor's "yesterday" row) needs to be applied by default on
  gold and Henry Hub specifically, not just when a mismatch happens to be
  noticed.** **Edition 84: the trap did NOT recur.** Both vendors' fresh
  fetch of Friday 11 Dec's row matched each other closely and matched this
  report's own previously-published Friday figures (gold approx. $3,744,
  silver approx. $43.5) cleanly, so Monday's % change used the normal
  fresh-fetch base without a disclosed base-substitution. **Updated
  standing read: 2 of 3 recent editions affected, not every edition — keep
  checking the prior day's anchor by default every edition regardless (the
  check is cheap and the trap is unpredictable), but stop assuming it will
  necessarily recur; it is a recurring risk, not a permanent condition.**
  **Edition 85: the trap RECURRED again (a 3rd instance in 4 editions) and,
  for the first time, EXTENDED beyond gold/Henry Hub to also touch oil.**
  Both Investing.com and Yahoo now show Monday 14 Dec's gold close as
  $3,689.60, not this report's own published $3,695.70; silver showed an
  even messier three-way Monday mismatch (this report's $42.145,
  Investing.com $42.119, Yahoo $41.730). Henry Hub's Investing.com "Monday"
  row ($3.939) also didn't match this report's own published $3.898, and
  WTI's/Brent's own vendor Monday rows were each modestly off (approx.
  0.3-0.6%) from this report's own published Monday figures too — the
  broadest extent of this trap yet. The same standing fix was applied
  throughout: rebase each instrument's % change to this report's own
  previously published figure for that calendar day, with the mismatch
  disclosed. **New observation worth testing again: LME copper
  (westmetall.com, an exchange-direct source) and Treasury par yields
  (home.treasury.gov, an official government source) showed NO mismatch at
  all this edition, suggesting the trap may be specific to retail-aggregator
  historical tables (Investing.com/Yahoo) rather than exchange-direct or
  official sources — a hypothesis, not yet confirmed over multiple
  editions.** Updated count: 3 of 4 recent editions affected (82, 83, 85;
  clean at 84).
- **FX cross-vendor status: edition 82 found the "Yahoo is the FX outlier"
  pattern deepen into sign-flips on BOTH EUR/USD and GBP/USD simultaneously —
  the broadest extent of this recurring pattern yet — alongside a useful new
  diagnostic.** DXY: Investing.com approx. 105.70 vs. Yahoo approx. 105.62
  (both approx. +1.0%) — close agreement, a sharp dollar rally. EUR/USD:
  Investing.com 1.0763 (-1.16%) vs. Yahoo 1.0892 (+0.24%) — sign-flip.
  GBP/USD: Investing.com 1.2910 (-1.10%) vs. Yahoo 1.3050 (+0.26%) —
  sign-flip, same pattern. USD/JPY: Investing.com 161.62 (+0.37%) vs. Yahoo
  161.09 (+0.22%) — close agreement, no disclosure needed. **NEW DIAGNOSTIC
  TECHNIQUE: check each vendor's own FX set for INTERNAL self-consistency
  against its own DXY read before picking a primary vendor.** At edition 82,
  Investing.com's full set (DXY up, all three crosses down against the
  dollar) told one coherent stronger-dollar story; Yahoo's set did not (DXY
  up while EUR/USD and GBP/USD both implied dollar weakness against two of
  DXY's largest basket weights, which is not a plausible market outcome) —
  this was used as the basis for treating Investing.com as primary this
  edition, a sharper test than simply noting which vendor has been the
  historical outlier. **Edition 83 reused the same diagnostic again, cleanly:
  DXY agreed closely across vendors (both approx. -0.15%, a modest dollar
  pullback); EUR/USD and GBP/USD both showed Investing.com's full set
  internally consistent with its own DXY read (dollar weaker across the
  board) while Yahoo's set was not (implying the dollar simultaneously
  stronger against EUR/GBP/JPY even as its own DXY fell) — Investing.com used
  as primary again on the same basis. Working guidance for edition 84
  onward: continue checking all vendors fresh every edition; Yahoo has now
  been the FX-crosses outlier in seven of the last nine editions tracked
  (76-78, 80 partially, 81, 82, 83) — apply the internal-DXY-consistency
  check whenever a sign-flip appears, as a sharper tiebreaker than vendor
  reputation alone.** **Edition 84 reused the same diagnostic again, cleanly:
  DXY agreed closely across vendors (both approx. +0.41%, a dollar firming);
  EUR/USD and GBP/USD both again showed Investing.com's full set internally
  consistent with its own DXY read (dollar stronger across the board) while
  Yahoo's set implied dollar weakness against EUR/GBP even as its own DXY
  rose — Investing.com used as primary again. Yahoo has now been the
  FX-crosses outlier in 8 of the last 10 editions tracked (76-78, 80
  partially, 81, 82, 83, 84); USD/JPY again showed close agreement between
  vendors, no disclosure needed.** **Edition 85 reused the diagnostic again,
  cleanly: Investing.com's full Tuesday set (DXY -0.46%, EUR/USD and USD/JPY
  both consistent with a weaker dollar, GBP/USD roughly flat) was internally
  coherent; Yahoo's set (DXY -0.09% but EUR/USD -0.39% and GBP/USD -0.53%,
  implying a stronger dollar against two of DXY's largest weights even as
  its own DXY fell) was not — Investing.com used as primary again. Yahoo has
  now been the FX-crosses outlier in 9 of the last 11 tracked editions
  (76-78, 80 partially, 81, 82, 83, 84, 85).** Separately, edition 85 also
  found Investing.com's own retrospective Monday DXY change (+0.69%) did not
  match the previous edition's own published Monday change (+0.41%) — but
  since no absolute DXY level has been published in this report to date,
  there was no clean prior figure to rebase against; Tuesday's -0.46% was
  read as Investing.com's own day-over-day calculation, with the
  discrepancy disclosed rather than silently resolved.
- **The CBOE delayed-quotes feed's failure pattern logged a NINTH straight
  clean read at edition 84, using the identical access pattern that worked at
  editions 76-83** — browser User-Agent + Referer header, plus capturing and
  resending the feed's Cloudflare bot-management cookie across its redirect,
  via a raw `curl` call (WebFetch cannot set custom headers or a cookie jar).
  Updated failure history: clean 55-58, recurred 59, clean 60-63, recurred
  64, clean 65-68, recurred 69, clean 70, total Cloudflare block 71, clean
  72, CloudFront block 73, clean-via-new-redirect 74, clean-via-User-Agent/
  Referer-headers 75, clean-via-UA/Referer-headers-plus-cookie-capture 76,
  **clean via the identical 76 approach for 77, 78, 79, 80, 81, 82, 83 AND
  84** — now nine straight editions with the exact same method working,
  extending the longest unbroken streak for a single access pattern on
  record for this feed. Edition 83's session (Friday 11 Dec close, all
  `last_trade_time` confirmed same-day): VIX 23.25 (-11.36%), VIX9D 23.29
  (-17.82%), VIX3M 24.22 (-6.23%), VIX6M 24.89 (-3.68%), VVIX 106.25
  (-8.02%), SKEW 140.92 (+0.58%) — using the standard Δ/prior-close
  calculation, since **the feed's own displayed `price_change_percent` field
  divides by the CURRENT price rather than the prior close** (a non-standard
  convention worth remembering for future editions; e.g. the feed itself
  reported VIX at -12.82%, not -11.36%). **The term structure reverted most
  of the way back toward normal contango** (VIX approx. VIX9D &lt; VIX3M &lt;
  VIX6M, only a fractional front-end kink remaining) from Thursday's acute
  backwardation, consistent with Thursday's fear partly unwinding once the
  government-funding deadline cleared and oil's crash eased inflation
  concerns. **Edition 84's session (Monday 14 Dec close): VIX 24.61
  (+5.85%), VIX9D 25.27 (+8.50%), VIX3M 25.06 (+3.47%), VIX6M 25.54
  (+2.61%), VVIX 105.09 (-1.09%), SKEW 143.61 (+1.91%), all confirmed
  same-day. NEW, UNEXPLAINED WRINKLE: the feed's own `price_change_percent`
  field matched the hand-computed Δ/prior-close figure exactly this time**
  (e.g. VIX's displayed 5.8495% matched the hand-computed 5.85% to four
  decimal places, for all six series) — **diverging from the
  current-price-denominator bug documented across recent editions.** Keep
  hand-computing Δ/prior-close regardless and keep checking whether the
  feed's own field matches it or not each edition; do not assume the bug is
  permanently fixed from a single clean instance, but do note it as a data
  point. Term structure showed a mild front-end kink (VIX9D above both VIX
  and VIX3M) rather than backwardation, consistent with contained pre-Oracle
  event risk. **Edition 85's session (Tuesday 15 Dec close): a TENTH straight
  clean read, same `curl` + UA/Referer + cookie-capture access pattern. VIX
  25.40 (+3.21%), VIX9D 26.04 (+3.05%), VIX3M 25.83 (+3.07%), VIX6M 26.10
  (+2.19%), VVIX 105.82 (+0.69%), SKEW 135.63 (-5.56%), all `last_trade_time`
  confirmed same-day.** The feed's own `price_change_percent` field matched
  the hand-computed figure exactly again, a SECOND straight clean match (not
  yet confirmation of a permanent fix, but a second consecutive data point).
  Curve stayed in broad contango with a mild front-end kink (VIX9D just above
  VIX3M), consistent with Oracle's earnings driving near-term vol rather than
  a broad fear bid — SKEW's sharp -5.56% drop even as VIX rose reinforced
  that read (tail-risk pricing easing while at-the-money vol rose).
- **The Yahoo Finance duplicate-volume data-quality issue (first logged
  edition 65, recurred edition 67) was not specifically retested at editions
  74-83** — out of scope again, bypassed in practice by always computing %
  change from price levels by hand regardless.
- **Treasury par yields: home.treasury.gov's official daily par-yield-curve
  table continued to work cleanly at edition 84, now a FOURTH straight
  edition as the preferred first-class source** (Monday 14 Dec: 2yr 4.72%,
  10yr 4.86%, 30yr 5.24%, down approx. 2bp across the curve vs. Friday's
  4.74%/4.88%/5.26% — Friday's row matched edition 83's own published
  baseline exactly, a clean anchor confirmation). A modest flight-to-quality
  bid, consistent with the session's broader risk-off tone ahead of
  Oracle's report. Continue using home.treasury.gov as the first-class
  source (not merely a fallback to FRED) going forward. **Edition 85: a
  FIFTH straight clean edition** — Tuesday 15 Dec: 2yr 4.67% (-5bp), 10yr
  4.84% (-2bp), 30yr 5.24% (flat); Monday's anchor (4.72%/4.86%/5.24%)
  matched exactly on fresh fetch, no revision found (notably, unlike the
  same-session commodity vendors — see the vendor-anchor-mismatch entry
  below, which found home.treasury.gov and westmetall.com both immune to
  the trap that hit the retail commodity/FX aggregators this edition).
- **A markup-correctness self-check (`grep -n '</td><sup'`) caught three
  instances of an invalid-table-structure trap at edition 54, before
  rendering.** Editions 55 through 85 all ran the same proactive check and
  found **ZERO instances for a THIRTY-FIRST consecutive edition.**
- **The combined-sup-tag trap RECURRED SEVERELY at edition 83, after being
  clean at edition 82 — the worst instance of this trap on record.** A
  dedicated post-draft grep (`grep -noE '<sup class="ref">(\[[0-9]+\])+</sup>'
  ... grep -E '\]\['`) found roughly 19 instances of two or three citation
  numbers combined inside a single `<sup>` tag, spread across the
  60-second-read `<li>` bullets, the equities movers-table driver cells, and
  the commodities/FX table — NOT confined to table cells, which earlier
  editions' framing of this trap had implicitly assumed. All were fixed with
  an automated regex pass (splitting `<sup class="ref">[a][b]</sup>` into
  separate `<sup class="ref">[a]</sup><sup class="ref">[b]</sup>` tags)
  before `check_refs.py` was run, which then passed 16/16 clean on its only
  invocation. **Updated standing lesson: this mistake is not primarily a
  table-cell risk — it recurs just as readily in prose bullets (especially
  a dense 60-second-read item citing three or four sources) as in paired-
  vendor table cells. Run the dedicated grep for combined sup-tags on EVERY
  draft, regardless of how clean the prior edition was, and regardless of
  whether the content being drafted is a table or a bullet list.** **Edition
  84 ran the same dedicated grep and found ZERO instances on its only draft**
  — a clean edition after edition 83's severe recurrence, consistent with
  this trap being unpredictable edition to edition rather than tied to any
  specific content shape; keep running the grep every edition regardless.
  **Edition 85 ran the same dedicated grep and found ZERO instances again**
  — a second straight clean edition.
- **The CFTC Asset-Manager-vs-Leveraged-Funds grouped-bar chart — FRESH DATA
  landed at edition 83 and the chart was rebuilt, the first time since
  edition 78.** Report date **8 December 2026** (confirmed via a direct
  Socrata API date-group query against `gpe5-46if`, lands inside edition 83's
  own window per expectations), reflecting positioning as of **Tuesday 8
  Dec** — a lag worth disclosing every time, since it predates Wednesday 9
  Dec's Fed hike and Thursday 10 Dec's CPI-driven selloff. **Edition 83
  rendered the chart differently from the historical convention**: rather
  than raw long/short/spread open-interest figures, it normalized each
  category's NET position (long minus short) as a percentage of total open
  interest, per `references/format.md`'s current chart-selection guidance
  ("normalized as % of open interest so the indices are comparable") — this
  makes ES/NQ/RTY directly comparable despite their very different absolute
  open-interest levels, which the older raw-figures convention did not.
  **New baseline (report date 8 Dec 2026):** ES open interest 2,156,509,
  asset-mgr long/short/spread 1,133,748/203,867/138,174 (net +43.1% of OI),
  leveraged funds 223,014/451,892/75,553 (net -10.6% of OI); NQ OI 293,296,
  asset-mgr 114,430/32,786/6,168 (net +27.8%), lev funds 49,340/50,170/6,493
  (net -0.3%, essentially flat); RTY OI 446,281, asset-mgr
  132,934/118,392/30,289 (net +3.3%), lev funds 96,180/126,209/21,887 (net
  -6.7%). Versus the 1 Dec report (prior baseline, now superseded): ES OI
  +63,230; asset managers trimmed both legs modestly (net little changed);
  leveraged funds added to both legs, reducing their net-short tilt
  slightly; NQ OI fell (311,327→293,296); RTY OI roughly flat. Asset
  managers remain net long across all three; leveraged funds net short
  across all three, RTY the most balanced of the three. **Next report
  (covering 15 December futures data) expected around 18 December 2026.**
  **Confirmed via Socrata API at edition 84: still no report newer than 8 Dec
  2026 — as expected; no third chart at edition 84 either.** Likely still a
  couple of editions out. **Confirmed again at edition 85: still no report
  newer than 8 Dec 2026; no third chart at edition 85 either** (next report
  still expected around 18 Dec 2026, covering 15 Dec futures data — very
  plausibly edition 86's or 87's window).
- **The "named secondary outlet's own claim can be flatly wrong" trap family
  found a new instance at edition 84 — see the dedicated Musalem live-blog
  entry above, a quote-attribution variant rather than a wrong date or
  magnitude.** The discipline (checking internal vote/date/attribution
  details, not just headline dates) remains standing practice. **Edition 85
  applied the same discipline proactively (not in reaction to a specific
  suspicious claim) and found no Fed-official remarks that could be
  verified against the Fed's own speech calendar or a regional Fed's own
  page for either 14 or 15 Dec 2026 — none were published as a dated event,
  consistent with the standing rule rather than a fresh catch.** **The
  arithmetic cross-check technique confirmed at
  edition 81 was reused successfully again at edition 83**: all four
  indices' Friday closes were verified against edition 82's own published
  Thursday closes (e.g. S&amp;P: edition 82's published 7,046.57 close +
  the wire's reported +19.60 points = 7,066.17, matching the wire's own
  reported Dec 11 close exactly; the Dow, Nasdaq and Russell 2000 all
  matched too) — continue using this as a standard, cheap corroboration
  step every edition. **Edition 84 reused it again successfully**: all four
  indices' Monday closes were verified against edition 83's own published
  Friday closes by point-change arithmetic, an exact match on all four.
  **Edition 85 reused it again successfully, despite the index closes
  themselves being FRED/Investing.com-sourced rather than AP-wire-sourced
  this edition (the AP wire could not be located indexed for 15 Dec 2026)**:
  all four indices' Tuesday closes were cross-checked against edition 84's
  own published Monday closes by point-change arithmetic, matching exactly,
  and separately triangulated against SPY/DIA/QQQ/IWM ETF tracking — the
  technique holds up even when the usual AP-wire primary source is
  unavailable.
- **NEW at edition 84 — a live-blog can attribute a quote to a named Fed
  official on a date he did not actually speak; verify any Fed-speaker quote
  against the Board's own calendar or the regional Fed's own speech page
  before publishing it as a dated event.** A Yahoo Finance live-blog
  attributed a "rates are still too low, more hikes may be needed" quote to
  St. Louis Fed President Alberto Musalem on Monday 14 Dec 2026. A dedicated
  verification pass found no Fed-calendar listing, no stlouisfed.org
  speech/remarks page, and no dated wire story placing Musalem speaking that
  day — every dated instance of that framing found predates the window
  (back to a Buenos Aires appearance reported approx. 17 Nov 2026 and earlier
  instances in Oct/Sept/Aug 2026). A second, more detailed Dec-14 market wrap
  (stocktitan.net) covering the same session's Fed-related selloff narrative
  made no mention of Musalem at all. **The claim was dropped from edition
  84's briefing rather than published** — this is exactly the kind of
  surprising, consequential claim the hard rules already require a dedicated
  verification pass on; the live-blog likely recycled Musalem's standing
  position as background color rather than reporting a fresh remark. **New
  standing lesson: treat a live-blog's attributed quote from a named
  official as needing the same primary-calendar corroboration as a scheduled
  event, not as self-evidently dated just because the blog post itself is
  dated.**
- **A megacap multi-name earnings cluster producing genuinely uncorrelated
  reactions is a standing, repeated pattern — track the actual outcome each
  time rather than assuming either pattern by default.** Edition 82 added
  a clean example of the "beat/raise but the stock falls anyway" pattern
  across Costco, Ciena, RH and Birkenstock, all four falling despite a beat
  or raised guidance. **Edition 83 showed the pattern is not permanent per
  name: RH's own fall acquired a clear, confirmed driver the very next
  session (its own guidance cut — see the dedicated RH entry), while
  Costco's and Ciena's remain unexplained and Birkenstock's Friday analyst
  action is disputed.** This is now a clearly recurring shape (ADI at
  edition 72, the Dell/Rubrik/HP/Workday cluster — Dell's leg also resolved
  at edition 83 — and Costco/Ciena/Birkenstock) — do not assume a beat
  protects a stock on a broad risk-off day, and do not assume an
  "unexplained" cluster stays unexplained indefinitely; re-check each name
  fresh every edition.
- **New production lesson from edition 53, with further data points at
  editions 76-82 and a NEW, more stubborn sub-variant caught at edition 83:
  CSS multi-column (`.cols3`/`.cols2`) pagination under Chromium print-to-PDF
  can strand ANY of Annex A, B or C, and the highest-leverage fix varies by
  edition — but edition 83 showed that for one specific stranding shape, NO
  CSS-only fix works at all.** Edition 83 was a spillover edition (sections
  1-6 ran onto page 4; the forced `pagebreak` div was deleted, the standard
  fix), but that alone was not enough — it then needed roughly a dozen more
  renders to fully converge, because after trimming the Annex blocks down to
  where all of Annex A, B and C fit on page 4, **only the trailing `.method`
  note (two lines, ~20px) kept stranding alone on page 5**, despite visible
  white space remaining on page 4. **Every CSS-only fix tried had zero
  effect on this specific shape**: shrinking `.method`'s own margin-top/
  padding-top, adding `break-before:avoid`/`page-break-before:avoid`/
  `break-inside:avoid` to `.method`, and switching `.cols3` to
  `column-fill:auto` (reconfirming the edition-60 finding that `auto` is not
  the fix — it changed nothing here either). Adding `break-after:avoid` to
  the preceding `.cols3` block made things WORSE, pulling the entire Annex C
  column block down to page 5 with it. **The only fix that worked was
  reclaiming genuine vertical space earlier on the page**: shrinking
  chart3's (the CFTC positioning chart's) figsize from `(9.8, 2.15)` to
  `(9.8, 1.85)`, combined with real content trims (cutting Annex A/B bullets
  that merely restated prose already in sections 2/4/5, and shortening
  several Annex C entries). **New standing lesson: when phantom stranding
  affects only a tiny trailing element rather than a whole column's worth of
  content, CSS-only fixes are cheap to try but budget for them probably not
  working — go straight to reclaiming real vertical space (a smaller chart,
  a genuine content cut) rather than iterating through CSS variants.**
  Separately, edition 83 also tried adding `break-after:avoid` to `h1,h2,h3`
  to fix a cosmetic orphaned-header issue (Section 5's header alone at the
  bottom of page 3) — this pushed the document to 5 pages and was reverted;
  **the orphaned-header cosmetic issue was accepted rather than fixed**,
  since the 4-page hard limit always wins that tradeoff. `column-fill`'s
  default (`balance`) remains the right choice for the normal case.
- **Streak-count arithmetic (the edition-81 lesson) was re-applied carefully
  at edition 83**: the CBOE feed's clean-read streak incremented from seven
  to eight, the Treasury-par-yields clean-source streak from second to third
  straight edition, the markup-correctness clean sweep from 28th to 29th,
  Rubrik's unexplained-move streak from 6th to 7th, and AMD's own (now solo)
  analyst-action dry spell from the shared 25th to a 26th straight edition —
  all derived by adding one to the prior edition's own stated figure.
  **Continue this discipline every edition**: it is the only way to keep
  these counts reliable long-term.
- **The VIX feed's thin-series-stale bug status, updated through edition 85:
  clean 55-58, recurred 59, clean 60-63, recurred 64, clean 65-68, recurred
  69, clean 70, total Cloudflare block 71, clean 72, CloudFront block 73,
  clean-via-new-redirect 74, clean-via-User-Agent/Referer-headers 75,
  clean-via-UA/Referer-headers-plus-cookie-capture 76, clean via the
  identical approach 77, 78, 79, 80, 81, 82, 83, 84 AND 85.** Continue the
  manual-calculation discipline unconditionally; edition 83's hand-computed
  percentages diverged from the feed's displayed field (which divides by
  the current price, not the prior close), but **editions 84 and 85's
  hand-computed percentages both matched the feed's displayed field exactly,
  now two straight** — see the dedicated CBOE entry's note on this
  still-unexplained wrinkle — with same-day `last_trade_time` confirmed
  throughout all three editions.
- **A markup-correctness trap, logged at edition 47: a `<sup class="ref">`
  citation tag placed immediately after a table row's last `</td>` but still
  inside the `<tr>` is invalid table structure.** `check_refs.py` will NOT
  catch this. **Always nest every `<sup class="ref">` tag inside a
  `<td>...</td>` pair.** Editions 55 through 84 all ran the same proactive
  grep and found zero instances, a THIRTIETH consecutive clean sweep.
- **Dollar price targets on non-headline analyst actions — the NVDA/AMD/AVGO
  dry spell is now FULLY CLOSED as of edition 84: AMD's own 26-straight-edition
  solo dry spell broke too, alongside fresh NVDA and AVGO actions.** **AMD**
  (edition 84, dated 14 Dec): Stifel Nicolaus (Ruben Roy) reiterated Buy, PT
  $725; Bank of America (Vivek Arya) reiterated Buy, PT cut to $550 from $700;
  Rosenblatt Securities (Kevin Cassidy) reiterated Buy, PT $700 — all three
  via stockanalysis.com's ratings page, closing AMD's dry spell at 26 editions
  (58-83). **NVDA** (edition 84, dated 14 Dec): Melius Research reiterated
  Buy, PT cut to $210 from $220; Morgan Stanley reiterated Buy, PT held at
  $260; Bank of America reiterated Buy, PT cut sharply to $180 from $280;
  Evercore ISI (Hold) cut its target to $151 from $184 — a much larger, more
  negative wave than edition 83's single StoneX cut. **AVGO** (edition 84,
  dated 14 Dec): Bank of America reaffirmed its $425 target (no change) —
  quieter than edition 83's dual JPMorgan/BofA action. **Pattern across all
  three: maintained Buy ratings paired with meaningfully lower price
  targets** (except AVGO, flat) — reads as sell-side AI-capex-assumption
  trimming, not a ratings reversal. No further dedicated tracking of this
  specific "dry spell" framing is needed going forward since all three names
  now have recent, dated actions; revert to ordinary per-edition analyst-action
  tracking rather than a special streak count.
- **Single-aggregator-only movers lists need individual verification, not
  bulk acceptance — and a research pass's clean negative result needs the
  same scrutiny.** This discipline has caught numerous fabrications and
  errors across editions 49-82. **Edition 83 continued it**, independently
  re-verifying each tracked ticker via stockanalysis.com history tables and
  SEC EDGAR CIK-based lookups, and specifically catching a genuine
  **cross-outlet conflict on Birkenstock's Friday analyst action** (one
  headline credits UBS, a better-corroborated one credits Williams Trading)
  that a single-source read would have missed — disclosed rather than
  silently resolved. No ticker-price near-miss collision found this edition
  among the day's well-separated tracked names (closest pair: DELL $300.80
  vs. NET $309.43, approx. 2.9% apart, not a genuine collision). **Edition 84
  found a related but distinct new failure mode: a single market-wrap
  aggregator (stocktitan.net) named several fresh Monday movers (Meta,
  Take-Two) with specific causal drivers (Google's Gemini shopping-agent
  competition; a GTA VI online-mode delay report) that a dedicated second-
  source search could NOT independently corroborate, even though the price
  moves themselves were cleanly double-sourced.** Published the price moves
  with the driver attribution explicitly flagged as single-sourced rather
  than omitting the likely-correct color entirely or silently upgrading it to
  confirmed — a middle path between the two extremes this report's hard
  rules already call for. **New standing lesson: a market-wrap aggregator's
  own named driver for a price move needs the same independent-corroboration
  discipline as its price figures, not just inherited credibility from the
  figures being accurate.**
- **The edition-49 "forward-looking calendar aggregator" trap remains closed
  as a general pattern.** Not specifically retested at editions 74-82 (no
  new instance surfaced unprompted either).
- **The 2-year Treasury yield conflict from edition 36 remains resolved
  historically — the dedicated Treasury-par-yields entry above has the full,
  current account of this edition's live reconciliation status.**
- **Cross-check every inline `[n]` reference against Annex C (and vice versa)
  programmatically. Run `check_refs.py` before, not just after, calling it
  done.** Editions 33 through 84 have all run clean (or clean after quick
  fixes). **Edition 83 landed 16/16 clean on its only `check_refs.py`
  invocation — but only because a separate, dedicated grep for combined
  `<sup>[a][b]</sup>` tags caught and fixed roughly 19 instances FIRST; see
  the dedicated combined-sup-tag entry above.** `check_refs.py` itself cannot
  detect a combined-tag instance (both numbers still "look" cited), so the
  two checks are complementary, not redundant — run both, in that order,
  every edition. **Edition 84 landed 27/27 clean on its only invocation**,
  with zero combined-sup-tag instances found by the dedicated grep either.
  **Edition 85 landed 28/28 clean on its only invocation**, with zero
  combined-sup-tag and zero `</td><sup` instances found either — but needed
  a SECOND render: the first draft's forced `pagebreak` div, left in place
  by default, produced a 5-page document with only a handful of Annex C
  entries plus the Method note stranded alone on page 5 despite ample white
  space on page 4 (the spillover case — sections 1-6 had run onto page 4).
  The fix was two-fold: delete the pagebreak div (the standard spillover
  fix), and separately cut Annex A down from fourteen bullets to two, since
  on inspection nearly every Annex A bullet drafted that edition was a
  verbatim duplicate of a sourcing caveat already stated inline in Sections
  1-5 — a fresh instance of the edition-79 "cut bullets that merely restate
  content found elsewhere" lesson, this time catching a systemic drafting
  habit (writing every caveat twice, once inline and once in Annex A) rather
  than a handful of isolated duplicate bullets.
- **Run `grep -c '~' briefing.html` before rendering (expect 0) — write
  "approx." from the start.** Editions 29 through 85 have all rendered with
  zero stray tildes in the delivered PDF, bar editions 56, 57, 79, 82 and 85
  needing a pre-render fix pass — **edition 83 and edition 84 were both
  clean on the literal first draft; edition 85 caught one stray tilde inside
  a drafting-stage Annex A bullet that quoted a shell command literally
  (`grep -c '~'`) rather than describing it in prose**, fixed before the
  first render by rewording the bullet instead of using the literal
  character. This now stands at 5 of the last 30 editions needing a fix
  pass; continue running the grep before the first render regardless of how
  recently it was last needed — and note the new failure mode: a literal
  shell command or code snippet quoted in the document body is just as much
  a source of a stray tilde as a numeric approximation is.
- **Movers-chart outlier capping:** cap only when the ratio between the
  largest and second-largest mover crosses approx. 5x. Edition 83's ratio
  (RH -22.61% vs. DELL -8.85%, approx. 2.55x) was comfortably under
  threshold; **edition 84's ratio (RH -9.91% vs. TTWO -9.40%, approx. 1.05x)
  was the closest pairing in recent memory and still comfortably under
  threshold** — no capping needed in any edition since 45. **Edition 85's
  ratio (ORCL +9.86% vs. RBRK +7.26%, approx. 1.36x) was also comfortably
  under threshold.**
- **The taller sector-panel figsize guidance needed a REFINEMENT at edition
  83 — the trigger may simply be category count, not value clustering.**
  Editions 81 and 82 both needed the taller `(9.8, 1.75)` figsize and both
  had a tight cluster of same-signed bars (the originally-proposed trigger
  condition: four-plus bars within roughly &lt;0.5 percentage points).
  **Edition 83 ALSO needed the taller figsize** (its first render at the
  1.55in baseline produced visibly overlapping y-tick labels across all 11
  sector rows), **but its data was NOT tightly clustered** — positive bars
  spanned 0.22% to 1.32% (a 1.10-point spread) and negative bars spanned
  -0.10% to -4.81% (dominated by Energy's outlier) — neither group met the
  narrow-band condition. **This suggests the real trigger may just be "11
  categories, full stop," independent of value clustering, and the
  narrow-band framing from editions 81-82 may have been coincidental rather
  than causal.** Standing guidance updated: **default to figsize height
  1.75in for an 11-category sector panel as the new baseline** (not 1.55in),
  rather than conditioning the choice on whether the values happen to
  cluster — three of three recent editions needed the taller size regardless
  of the data shape. The movers chart (figsize `(9.8, 1.95)`, pad_frac 0.22)
  needed no adjustment this edition; chart3 (the CFTC positioning chart) did
  need a SMALLER figsize this edition, `(9.8, 1.85)` instead of the historical
  `(9.8, 2.15)`, purely for page-budget reasons (see the phantom-stranding
  production lesson above) — this was a page-budget fix, not a readability
  one, and rendered cleanly at the smaller size.
- **NEW at edition 82 — all three research passes (equities, macro,
  commodities) independently located the same unflagged data release**
  (November 2026 CPI, released inside the window) even though the written
  research brief for one of those passes did not explicitly list it as a
  checklist item — a reassuring convergence, but a process gap worth closing
  rather than relying on luck repeating. **Standing guidance for future
  research briefs: always include an explicit instruction to check the full
  macro-data calendar (BLS, DOL, Census, Fed) for ANY release landing inside
  the stated window, not only the specific items carried forward from the
  previous edition's open-threads list** — a carried-forward checklist can
  miss a release that wasn't anticipated when the prior edition was written,
  and this report should not depend on multiple independent passes
  happening to notice it unprompted.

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
  page rather than being pushed to a fifth. **Edition 81 needed only one
  render** to converge — sections 1-6 ended cleanly on page 3 and the forced
  pagebreak opened a clean page 4 for the annex, the standard non-spillover
  case. **Edition 83 was the opposite extreme: a spillover edition that also
  hit a stubborn phantom-stranding sub-variant (a lone Method note
  stranding on page 5 despite ample white space), needing approx. 11-14
  renders and a chart-figsize shrink (not a CSS change) to converge — see
  Production Notes for the full account.**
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
  brackets in one sup tag. **Edition 81 caught itself violating this rule
  nine times in a first draft (see the dedicated Standing Facts entry) —
  re-read this rule literally before drafting any multi-source table cell.**
  **Edition 83 caught itself violating this rule approx. 18-19 times in a
  first draft, spread across prose bullets AND table cells — re-read this
  rule literally before drafting ANY sentence or cell that cites more than
  one source, not just table cells.**
  Note that bracket text baked into a chart PNG's axis label is NOT scanned
  by `check_refs.py`. If a chart aggregates figures from several different
  Annex C entries, it is legitimate to omit a bracket number from the axis
  label, or cite the single shared source if all values share one. **Never
  use a letter suffix to disambiguate a citation — always mint a new
  integer.** Annex C numbers do not need to be contiguous. **Reusing the same
  Annex C number for multiple figures citing the same outlet/method is fine
  and recommended** — `check_refs.py` only checks presence/absence, not
  uniqueness of use. Edition 81 used a single shared citation per
  outlet/method throughout (e.g. one number for all stockanalysis.com
  single-stock lookups, one for all SEC EDGAR CIK-based filings), landing at
  25 sources despite covering an unusually dense news day (Fed+BoC decisions,
  a government-funding escalation, a Supreme Court opinion, a Federal
  Register notice, and eight separate earnings reports) — proof the
  shared-citation convention scales well even on a heavy day, as long as each
  shared number still gets its own distinct `<sup>` tag at each point of use.
- **Structure:** correction box (only when there is one) → 60-second read
  (5 ranked items) → 1 Market recap, **including sector performance** → 2
  Equities and earnings (LEAD, **single stocks only**) → 3 Macro, policy and
  rates (condensed; policy-rate table + prose) → 4 Commodities and FX (hard
  assets + FX only) → 5 Derivatives, volatility and positioning (condensed,
  no credit) → 6 The day ahead → Annex A (assumptions, status, and the full
  record of any correction) → Annex B (what could not be verified) → Annex C
  (sources) → Method note. **Do not duplicate the day-ahead calendar as both
  a prose paragraph and the Section 6 table.** **Lesson from edition 76,
  reused successfully at editions 77-81: the Section 6 day-ahead table
  should not re-state information that's already in Section 3's policy-rate
  table either** — when many central-bank decisions fall in the same forward
  window, list them as one consolidated row pointing back to Section 3's
  table (current rates, exact dates) rather than repeating each bank's
  current rate across both sections. Edition 81 reused the same merged-row
  pattern (one row for the Riksbank/ECB/BoJ/BoE/Norges Bank cluster) without
  needing to extend it further.
- **The disclosure box is a correction box.** What stays on page 1 is
  **corrections only**: a figure published in an earlier EDITION'S PDF that
  turned out to be wrong, or a premise-level correction. **Omit the box
  entirely on an edition that corrects nothing**, which will be most of them.
  Editions 54 through 67, 69 through 78, 80, 81, 82 and 83 all omitted the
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
  range. Editions 54 through 83 have all run the same full 10-row table
  (edition 83's unchanged from edition 82's). **Banxico's next-decision cell
  is now filled (17 Dec 2026), resolved at edition 82 after 23 straight
  editions unavailable** — every cell in the table is now primary-sourced.
- **Charts: two fixed, a third only when earned — changed at edition 49.**
  The **sector-ETF performance chart always goes in Section 1**, and the
  **single-stock movers bar always goes in Section 2**. Neither may
  duplicate a table. A **third chart is allowed only when positioning or
  volatility is genuinely the day's dominant story** and goes in the section
  it belongs to. Editions 66-77 did not use a third chart; edition 78 did
  (the CFTC positioning chart). **Editions 79, 80, 81 and 82 did not use
  one** — no fresh CoT data fell inside any of their windows, and each
  edition's VIX moves were better served in prose given the other, more
  dominant storylines. **Edition 83 used one** (the CFTC positioning chart,
  fresh 8 Dec report data, now using net-%-of-open-interest normalization).
  **The next CFTC-data opportunity is around 18 December 2026**, likely
  several editions out.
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
  through 83.
- Where sources disagree, use the more authoritative one **and** disclose
  the disagreement. AP's "How major US stock indexes fared" and the Reuters
  market wrap are normally the most reliable for index closes — but check
  they're actually indexed for the target date before relying on them. The
  AP-wire-via-aggregator-mirror pattern (krmg.com, lanacion.com.ar, wtop.com,
  etc.) worked directly again at editions 82 and 83, cross-checked against
  SPY/QQQ/DIA/IWM ETF tracking AND against arithmetic consistency with the
  prior edition's own published close — no disagreement found by any of the
  three checks at either edition.
- Watch for date confusion: aggregators routinely republish the prior
  session's data under the current date, and search-engine results can
  surface a different YEAR's coverage of what looks like the same calendar
  date. Always check a dated article's own claimed magnitude AND direction,
  and its stated YEAR, against the underlying price-history table or primary
  filing, not just its date. Treat ANY surprising secondary claim as needing
  a genuine, thorough verification attempt before either accepting or
  rejecting it. Not specifically retested at editions 82 or 83 (no new
  instance surfaced).
- Run a dedicated verification pass on any figure two research passes
  disagree on, or any single surprising/highly-consequential finding, before
  publishing. **Edition 82 applied this to the November CPI print** (three
  independent research passes converged on identical BLS-sourced figures,
  raising confidence despite none of them having it on their explicit
  checklist), **and to the gold/Henry Hub vendor-anchor revision** (confirmed
  genuine via a three-source cross-check rather than assumed to be a fresh
  sourcing error) — both disclosed with full reasoning. **Edition 83 applied
  it again to the gold/silver vendor-revision trap's recurrence on a NEW
  anchor day** (Thursday rather than Wednesday) — verified by diffing the
  fresh vendor fetch against edition 82's own already-published Thursday
  figures ($3,685/oz gold, $42.92/oz silver) rather than assuming the fresh
  fetch was simply correct.
- **Premarket is not the close, and the close is not the after-hours
  earnings reaction — and an after-hours reaction does not necessarily hold
  into the next regular session.** Edition 82 explicitly reconciled
  Broadcom's Wednesday 7:59pm ET AH quote ($325.02, logged at edition 81)
  against its own regular-session close ($316.37) found independently this
  edition, and tracked its further partial AH fade Thursday evening
  ($319.50) — three distinct price points across two sessions, none
  contradictory, but easy to conflate if not read carefully.
- **FX cross-vendor status and the CBOE feed's failure-pattern history are
  both tracked in ONE place each under Standing Facts above.**
- **The 2-year Treasury yield conflict from edition 36 remains resolved
  historically — see the dedicated Treasury-par-yields entry under Standing
  Facts for this edition's live status.**
- Cross-check every inline `[n]` reference against Annex C (and vice versa)
  programmatically once source counts climb past approx. 30 — **and
  regardless of count whenever any table cell cites more than one source, or
  whenever ANY bullet/prose sentence cites more than one source**, per
  edition 81's own combined-sup-tag near-miss and **edition 83's severe
  recurrence of it in 60-second-read bullets, not just table cells** (see
  Standing Facts). **Edition 82 landed 21/21 clean on the first check;
  edition 83 needed a dedicated pre-check grep
  (`grep -noE '<sup class="ref">(\[[0-9]+\])+</sup>' briefing.html | grep -E
  '\]\['`) and an automated regex fix pass before `check_refs.py` landed
  16/16 clean** — the two checks are complementary, not redundant:
  `check_refs.py`'s regex only matches one bracketed number per `<sup>` tag
  and silently treats a combined `[a][b]` tag as two used references, so it
  cannot by itself catch this trap. Re-run `check_refs.py` after every fix,
  not just once at the end.
- Run `grep -c '~' briefing.html` before rendering (expect 0). **Edition 82's
  first draft had several stray tildes** (snap-grid tiles and commodities
  table cells) — caught and fixed before rendering; see the dedicated
  Standing Facts entry. **Edition 83 rendered clean on the literal first
  draft.** Editions 29-83 have all rendered clean by delivery, but not all on
  the literal first draft (56, 57, 79 and 82 needed a fix pass; 4 of the last
  28 editions).
- **Movers-chart outlier capping:** cap only when the ratio between the
  largest and second-largest mover crosses approx. 5x. Edition 82's ratio
  (approx. 1.99x) was comfortably under threshold; **edition 83's ratio (RH
  -22.61% vs DELL -8.85%, approx. 2.55x) was also comfortably under
  threshold.**
- **When a company's actual reported earnings figures are unobtainable via a
  name search or the company's own IR site, go STRAIGHT to a direct SEC
  EDGAR CIK-based 8-K lookup rather than treating it as a fallback of last
  resort.** Edition 82 used this again for Adobe, Costco, Ciena, RH and
  Birkenstock, and specifically caught a legacy/inactive-entity CIK
  collision on a Dell name search (see the dedicated Standing Facts entry) —
  always confirm the entity name and filing recency on the CIK's own EDGAR
  page before concluding "no 8-K found." **Edition 83 used this again for
  Rubrik (CIK 0001943896, confirmed current, no new 8-K found — now a 7th
  straight unexplained session) and for RH's 8-K/A (confirming the amendment
  filed Friday against Thursday's original release). Edition 84 used it
  again for Rubrik (still no new 8-K — now an 8th straight unexplained
  session).**
- **When a Federal Register document keeps truncating on a single long
  fetch, retry as a paginated/ranged fetch of the API endpoint rather than
  the same long fetch again.** Converged cleanly at edition 81; not needed
  again at edition 82 (no new Federal Register fetch required this edition).
  Not needed at edition 83 either.
- **A primary court opinion is directly fetchable when a secondary-sourced
  legal claim needs final confirmation — don't settle for "consistent
  secondary coverage" if a primary document is plausibly reachable.** Edition
  81 resolved a 20-plus-edition secondary-only thread (the IEEPA/SCOTUS
  tariff ruling) this way; edition 82 applied the same "go to the primary
  document" discipline to Banxico's own calendar PDF (resolving a
  23-edition-long open thread) and to SNB's and the Senate Banking
  Committee's own schedule/hearings pages. **New reusable approach confirmed
  again: when an official body's own calendar or schedule page can plausibly
  be fetched directly, try it before relying on secondary aggregators
  indefinitely — Banxico's fix was specifically to fetch its own "Anexo"
  calendar PDF rather than use the site's own search tool, which had failed
  on the same question for 20-plus editions.** Not needed as a fresh
  instance at edition 83.
- **NEW at edition 78 — when trimming a CSS multi-column Annex block
  (`.cols2`/`.cols3`) for page budget, cut actual words/characters from the
  remaining entries, not just the count of entries.** Not needed as a fix at
  edition 82 (the spillover fix — deleting the forced pagebreak — resolved
  the page count without any content trimming). **Edition 83 needed a
  variant of this: wording of Annex C entries [1], [13]-[19] was shortened
  (characters, not just entries) as one of several steps in resolving its
  phantom-stranding chain — see Production Notes.**
- **NEW at edition 79 — before trimming a stranded Annex block any further,
  check first for bullets that merely restate a table Note cell or an inline
  prose sentence found elsewhere in the document; cut these outright rather
  than just shortening their wording.** Not needed at edition 82. **Needed
  again at edition 83**: 4 duplicate Annex A bullets and 2 duplicate Annex B
  bullets that merely restated content already disclosed inline in Section
  2/4/5 prose were cut outright as the first and most effective step in
  resolving that edition's stranding chain. **Needed again, more severely,
  at edition 85: TWELVE of fourteen drafted Annex A bullets were cut as
  verbatim duplicates of inline sourcing caveats already attached next to
  the figures they qualified in Sections 1-5** — this was not a handful of
  isolated repeats but a systemic first-draft habit of writing every
  sourcing caveat twice (once inline, once in Annex A). **New standing
  guidance: default to attaching a sourcing caveat ONLY where the figure
  appears (inline, in a table Note cell, or in prose) and reserve Annex A
  for things that genuinely have nowhere else to live — a correction record,
  a cross-cutting methodology note, or a drafting-stage check result. Check
  for this systemic duplication pattern before drafting Annex A, not just
  after a stranding forces a trim.**
- **NEW at edition 80 — a "phantom stranding" (only a small trailing element
  falls to the next page despite ample visible white space remaining) is a
  DIFFERENT failure shape from a genuinely overflowing column block, and
  needs a correspondingly smaller fix.** Not the shape seen at edition 82
  (which was the simpler, fully-documented spillover case — see Production
  Notes). **Edition 83 hit the hardest version of this seen yet: after
  fixing the initial spillover (deleting the pagebreak div) and the
  secondary Annex-B stranding (restate-elsewhere cuts), a single lone
  element — the Method note, by itself — kept stranding on page 5 no matter
  how much Annex C content was trimmed around it. A wide range of CSS-only
  fixes (margin/padding reduction, `break-before/after:avoid` on `.method`
  and `.cols3`, `column-fill:auto` instead of `balance`) ALL had zero
  effect on its position — confirming CSS-only fixes do not work for this
  tiny-trailing-element sub-variant. The only fix that worked was reclaiming
  genuine vertical space elsewhere on the page (shrinking chart3's figsize
  from `(9.8, 2.15)` to `(9.8, 1.85)`), which is a content/space fix, not a
  CSS fix. See Production Notes for the full blow-by-blow and the one
  CSS change that was tried and reverted because it cost a page (adding
  `break-after:avoid` to `h1,h2,h3` globally, to fix a separate cosmetic
  orphaned-header issue, regressed the document back to 5 pages and was
  reverted — the 4-page hard limit outranks that cosmetic imperfection).**
- **The taller sector-ETF figsize guidance from edition 81 recurred at
  edition 82 — see the dedicated Standing Facts entry and Production Notes
  below; this trigger condition (four-plus same-signed bars within a narrow
  band) is now confirmed repeatable, not a one-off.** **Edition 83's sector
  panel also needed the taller figsize despite its 11 categories NOT being
  tightly value-clustered — see the refined theory under Standing Facts:
  the real trigger may simply be "11 categories, full stop" rather than
  value-clustering specifically.**

## Known-hard-to-source (expect to mark unavailable, or use the workaround below)
- **VVIX, VIX9D, VIX6M, SKEW, MOVE index, CBOE daily put/call ratio:** try
  CBOE's own `cdn.cboe.com` (redirects to `cdn-api.cboe.com`) delayed-quotes
  JSON endpoint first, under the `quotes/` path with a leading underscore
  (e.g. `_VIX.json`). The feed's exact failure/access pattern keeps changing
  edition to edition — see the dedicated Standing Facts entry for the
  current (cookie-capture via raw `curl`, not WebFetch) behavior, clean for
  an EIGHTH straight edition at 83. **Edition 82's own session (CBOE feed,
  Thursday 10 Dec close):** VIX 26.23 +26.53%, VIX9D 28.34 +30.66%, VIX3M
  25.83 +16.98%, VIX6M 25.84 +11.48%, VVIX 115.52 +16.30%, SKEW 140.11
  +2.26%. The term structure flipped back from Wednesday's normal contango
  into front-end backwardation, consistent with an acute fear spike around
  the day's CPI print and broad selloff. **Edition 83's own session (CBOE
  feed, Friday 11 Dec close):** VIX 23.25, VIX9D 23.29, VIX3M 24.22, VIX6M
  24.89, VVIX 106.25, SKEW 140.92 — term structure reverted most of the way
  back to normal contango. **New finding: the feed's own
  `price_change_percent` field divides by the CURRENT price, not the prior
  close** (confirmed by hand-computing Δ/prior-close and getting materially
  different, correct-convention numbers — e.g. VIX -11.36% the correct way
  vs the feed's own -12.82%). Use the hand-computed Δ/prior-close figure,
  not the feed's own percent field, going forward.
- **Dated GICS 11-sector tables / same-day sector performance:**
  Stockanalysis.com's ETF price-history pages return same-day closing price
  and % change for the SPDR Select Sector ETFs — the standing default.
  **Edition 82 fetched all 11 directly again** (0 of 11 closed higher — the
  worst breadth reading in this report's recent history). Technology (XLK)
  -4.15% and Materials (XLB) -3.92% led declines; Consumer Staples (XLP)
  -1.62%, Communication Services (XLC) -1.63% and Energy (XLE) -1.64% were
  the "least bad" sectors. **Edition 83 fetched all 11 again** (6 of 11
  closed higher, a sharp breadth improvement): Communication Services (XLC)
  +1.32% and Technology (XLK) +1.21% led gains; Energy (XLE) -4.81% and
  Utilities (XLU) -2.50% led declines (full table under Standing Facts).
- **NYSE/Nasdaq closing breadth:** not obtainable as an official statistics
  table. The "X of 11 sectors closed higher" sector-ETF read remains the
  best available breadth proxy (**0 of 11 at edition 82**, down from 5 of 11
  at edition 81 — the worst reading logged in this report's recent history).
  AP's own wire separately put constituent-level breadth at "nearly 95% of
  S&amp;P 500 stocks" lower, corroborating the sector-ETF proxy's shape
  without replacing it as the standing method. **Edition 83: 6 of 11
  sectors closed higher**, a sharp rebound from edition 82's reading.
- **Dealer gamma:** zerogex.io remains fully unusable at editions 82 and 83
  (a client-side-rendered Next.js shell with no server-side numeric data
  reachable via curl), extending its failure streak further.
  **Marketrebellion.com continued to publish dated reports at edition 82**
  (pre-market and mid-session, both explicitly timestamped) but carried **no
  numeric implied-vol figure for NVDA, AVGO or Adobe specifically** despite
  confirming elevated options-volume interest in all three — a genuine gap,
  not an oversight. It did carry mid-session IV for Thursday's own
  after-hours reporters (Costco 30-day IV 25/Dec-11-weekly 64, Planet Labs
  30-day IV 112/weekly 350, RH 30-day IV 95/weekly 320) and elevated 30-day
  IV across AI-infrastructure names (CoreWeave 100, Iren 117, Nebius 110,
  Bloom Energy 90, Oracle 84 ahead of its 14 Dec earnings). **Edition 83: the
  most recent marketrebellion.com dated report predates Friday's session —
  no options-flow/IV data obtainable for any of the day's named tickers
  (DELL, RH, NET, etc.) — a genuine, new Annex B gap, not an oversight.**
- **Official CME FedWatch probabilities:** NOT attempted at editions 82 or
  83 — still moot/dormant until the Jan 26-27 2027 FOMC meeting approaches.
  Resume active tracking (DeFi Rate as the standing primary read; CME
  FedWatch's own practical failure streak stood at 38 straight editions
  through edition 79, not reattempted since) once within approx. 2-3 weeks
  of the next meeting.
- **Official CME/ICE/Comex settlement prices:** frequently unobtainable via
  direct fetch; not attempted at editions 82 or 83. **westmetall.com (LME
  copper) at edition 82**: cash $12,270.00/t (+0.61%); 3-month
  $12,291.00/t — no confirmed driver; Wednesday's cash figure ($12,195.00)
  matched edition 81's own published baseline exactly, a clean anchor
  confirmation. **At edition 83**: cash $12,007.00/t (-2.14%), 3-month
  $12,055.50/t (-1.92%) — Thursday's cash anchor matched edition 82's own
  published figure exactly, a clean anchor confirmation for a second
  straight edition; still no confirmed driver for the fresh move. **At
  edition 84: westmetall.com had NOT yet posted Monday 14 Dec's settlement
  by cutoff** — a genuine Annex B gap, not a vendor failure; Friday's cash
  figure ($12,007.00) still matched edition 83's own published figure
  exactly on the table's existing row, a clean anchor confirmation for a
  THIRD straight edition. lme.com itself not attempted again (consistent
  multi-edition HTTP 403 failure); copper remains single-vendor-sourced for
  the official settlement. **At edition 85: Monday's settlement finally
  posted at $11,696.00/t (-2.59% from Friday's $12,007.00/t anchor,
  confirmed matching), and Tuesday fell a further -1.59% to $11,510.50/t**
  (3-month $11,580.00/t, -1.51%) — LME stocks rose both sessions
  (334,325t&rarr;338,250t), a circumstantial, not confirmed, easing-tightness
  context; still no specific dated driver found. westmetall.com showed no
  vendor-anchor mismatch this edition, unlike the retail commodity/FX
  aggregators (see the dedicated Standing Facts entry) — worth continuing to
  track whether exchange-direct sources stay immune to that trap.
- **Official Treasury par yields:** RESOLVED at edition 81, confirmed clean
  for a FIFTH straight edition at 85 via home.treasury.gov's own daily
  par-yield-curve table (2yr 4.67%, 10yr 4.84%, 30yr 5.24% for 15 Dec, down
  5bp/2bp/flat across the curve from Monday's 4.72%/4.86%/5.24% anchor, which
  matched exactly) — now the standing first-class source ahead of FRED.
- **CFTC CoT:** publishes with the prior Tuesday's data. CFTC's standard web
  page remains Cloudflare-challenge-blocked; CFTC's own public Socrata API
  (publicreporting.cftc.gov, dataset `gpe5-46if`) remains the reliable
  default workaround. **Edition 83 found a FRESH report (report date 8 Dec
  2026, a Friday)**: ES open interest 2,156,509 (asset-mgr long/short/spread
  1,133,748/203,867/138,174; lev-funds 223,014/451,892/75,553); NQ OI
  293,296 (asset-mgr 114,430/32,786/6,168; lev-funds 49,340/50,170/6,493);
  RTY OI 446,281 (asset-mgr 132,934/118,392/30,289; lev-funds
  96,180/126,209/21,887) — full net-%-of-OI figures under Standing Facts.
  Next report expected around 18 December 2026 (covers 15 December futures
  data) — **still unavailable at edition 85 (Socrata API re-confirmed no
  report newer than 8 Dec 2026)** — likely edition 86's or 87's window.
- **GBP/USD, EUR/USD, USD/JPY, DXY cross-vendor status — see the dedicated
  Standing Facts entry.** Edition 82: DXY agreed closely across vendors
  (both showing a sharp dollar rally); EUR/USD and GBP/USD both showed a
  sign-flip Yahoo-outlier disagreement simultaneously (the broadest extent
  of this pattern yet, resolved by checking each vendor's internal
  consistency against its own DXY read); USD/JPY showed close agreement.
  **Edition 83: DXY approx. 105.2-105.5 (-0.15%), both vendors agreeing;
  EUR/USD and GBP/USD both repeated the Yahoo sign-flip/magnitude-outlier
  pattern (now 7 of the last 9 editions for Yahoo), resolved the same way —
  Investing.com used as primary; USD/JPY again showed close agreement.**
  **Edition 85: DXY 105.39 (-0.46%, Investing.com); EUR/USD 1.0763 (+0.19%),
  GBP/USD 1.2843 (-0.03%), USD/JPY 161.81 (-0.02%), all Investing.com, used
  as primary again via the internal-DXY-consistency diagnostic (Yahoo's own
  set again contradicted its own DXY read) — Yahoo now the outlier in 9 of
  the last 11 tracked editions.**
- **Gold/silver clean close on a non-event day:** USAGOLD remains a confirmed
  permanent standing gap, not attempted since edition 39. Edition 82 found a
  NEW complication beyond the ordinary cross-vendor gap — both tracked
  vendors' own historical tables silently revised their prior-day (9 Dec)
  figures to a new, identical value — see the dedicated Standing Facts entry
  on the vendor-retroactive-revision trap. **Edition 83 found the SAME trap
  recurring on a new anchor day (Thursday 10 Dec, not Wednesday 9 Dec)** —
  a second consecutive edition affected; fixed the same way, by using
  the prior edition's own already-published figure as the % change base.
  **Edition 84 found the trap did NOT recur** — Friday's anchor matched
  cleanly across both vendors and this report's own prior figure; now 2 of
  3 recent editions affected, a recurring risk rather than a permanent one.
  **Edition 85 found the trap RECURRED again (now 3 of 4 recent editions)
  and, for the first time, EXTENDED beyond gold/silver/Henry Hub to also
  touch WTI and Brent's own vendor Monday rows** — see the dedicated
  Standing Facts entry for the full account, including the new observation
  that LME copper and Treasury par yields showed no mismatch at all.
- **China CPI/PPI (monthly), China Q3 GDP, US GDP/PCE/import-export
  prices/industrial production, University of Michigan consumer sentiment,
  China's October PMI, the November 2026 Philadelphia Fed survey, Q3 2026
  GDP second estimate + corporate profits, October 2026 durable goods
  orders, the 25 Nov 2026 Beige Book, the November 2026 Richmond Fed
  Manufacturing Index, the November 2026 ISM Manufacturing PMI, the November
  2026 ISM Services PMI, October 2026 factory orders, and now November 2026
  CPI (resolved at edition 82):** all closed threads — see Standing Facts
  above. **MBA weekly mortgage applications (week ended 4 Dec) RESOLVED at
  edition 82** via corroborated-secondary sourcing (Trading Economics plus
  HousingWire/WorldPropertyJournal) after going completely unverified at
  edition 81; mba.org itself still 403'd on every direct attempt. **November
  PPI resolved at edition 85 (see the dedicated Standing Facts entry); no
  other BLS, DOL (beyond jobless claims) or Census release fell inside
  edition 85's window. Jobless claims (week ended 12 Dec) are due 17 Dec
  2026, likely inside edition 86's window.**
- **Henry Hub natural gas:** the front-month contract remains **NGF7
  (January)**, confirmed still front-month at editions 82 through 85 — no
  roll yet (next roll not due until approx. 29 December 2026). Thursday 10
  Dec's move (approx. $4.02, both vendors agreeing closely, approx. +9% from
  Wednesday's base) saw the two vendors agree on the level, but **no
  confirmed news driver was found for the size of the move** — a genuine
  Annex-B-grade gap on the "why," not the "what." Friday 11 Dec: $3.971
  (-0.08%), both vendors agreeing — still no driver found. Monday 14 Dec:
  $3.898 (-1.84%), both vendors agreeing — still no driver found. **Tuesday
  15 Dec: $3.872 (-0.67%, rebased to this report's own published Monday
  figure after Investing.com's own "Monday" row showed $3.939, a vendor
  mismatch — see the vendor-anchor-mismatch entry under Standing Facts) —
  still no driver found for any of the four sessions, now a four-session-old
  gap.**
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
  452,051. **Confirmed unchanged at edition 82** (no newer report exists
  yet); the full asset-manager-vs-leveraged-funds category breakdown for
  this same report remains captured under Standing Facts above. **Edition
  83 found a fresh report (report date 8 Dec 2026): ES OI 2,156,509; NQ OI
  293,296; RTY OI 446,281** — full breakdown under Standing Facts. Next
  report due covering 15 December data, expected around 18 December 2026 —
  several editions out, not likely edition 84's window.
- **Named-desk confirmation of individual index-fund passive-flow figures**
  tends to come from independent research Substacks/blogs rather than a
  sell-side desk by name — treat as citable but note it's not a
  bulge-bracket named source.
- **Analyst price targets on NVDA/AMD/AVGO:** the dry spell BROKE at edition
  83 for two of the three names after twenty-five straight editions with
  zero verifiable actions (editions 58-82) — StoneX cut its NVDA PT to $200
  from $270 (Buy maintained); JPMorgan raised its AVGO PT to $600 from $580,
  BofA to $425 from $460, and Citi was positive on Google-related AI demand.
  **AMD's dry spell continues alone, now a TWENTY-SIXTH straight edition**
  with zero verifiable actions. (ADI broke its own separate dry spell at
  edition 72; Micron, tracked alongside this trio, drew a Goldman upgrade at
  edition 77 with no disclosed dollar target.)
- **Single-aggregator-only movers lists need individual verification.** See
  the dedicated Standing Facts entry for edition 82's continuation of this
  discipline, including the fresh direct-WebFetch verification of Costco,
  Ciena, RH and Birkenstock's reactions. **Edition 83 caught a genuine
  cross-outlet conflict this way**: Birkenstock's Friday analyst action was
  attributed to UBS by one aggregator and to Williams Trading (Sell, PT $27
  from $39) by another, better-corroborated source — disclosed explicitly
  per the where-sources-disagree hard rule rather than silently picking one.
- **The DOL's weekly initial-jobless-claims release document — a direct
  fetch SUCCEEDED at edition 82**, breaking a long HTTP-403 failure streak
  that had persisted since edition 47. The week-ended-5-December figure
  (193,000) was recovered directly from a dol.gov news-release PDF via
  `pdftotext`. **Not re-tested at editions 83, 84 or 85** (no new weekly
  claims release fell inside any of their windows — the week-ended-12-Dec
  figure is due Thursday 17 Dec 2026, very likely edition 86's window). Try
  the direct DOL path first at edition 86, keeping Trading Economics and
  investinglive.com ready as the fallback in case the 403 recurs.
- **federalregister.gov's direct search interface remains blocked**
  (first logged at edition 48). **The Federal Register's own developer API
  (`federalregister.gov/api/v1`) remains the clearly-established first
  approach whenever the search UI is blocked.** Not needed again at editions
  82 through 85 (no new Federal Register fetch required in any of these
  editions); the paginated/ranged-fetch technique for an over-long document
  (proven at edition 81) remains available for any future case.
- **SEC EDGAR's `cgi-bin/browse-edgar` company-search page (filtered by CIK
  and form type 8-K) is a highly reliable, fast way to confirm both WHETHER
  a company has reported on a given date and to find the accession number
  for the underlying exhibit — though a NAME search can still miss a filing
  a CIK search would find, or worse, return a different (legacy/inactive)
  entity's CIK entirely.** **Edition 82 used it again for Adobe, Costco,
  Ciena, RH and Birkenstock, all found cleanly**, and specifically caught a
  legacy-CIK collision on Dell (a name search surfaced "Dell Inc.," CIK
  0000826083, inactive since 2013, before the correct current filer Dell
  Technologies Inc., CIK 0001571996, was found) — **always verify the
  entity name and filing recency on the CIK's own EDGAR page, not just that
  a CIK number was returned.** **Edition 83 used it again for Rubrik (CIK
  0001943896, confirmed current, no new 8-K — now a 7th straight unexplained
  session) and to confirm RH's 8-K/A amending Thursday's original release.**
  **Edition 84 used it again for Rubrik (still no new 8-K — now an 8th
  straight unexplained session). Edition 85 used it again for Rubrik (still
  no new 8-K — now a 9th straight unexplained session, direction-agnostic:
  Tuesday's move was a rally, not a decline, but remains equally
  unexplained).**
- **ECB's current policy rate: SETTLED since edition 55**, re-confirmed again
  at edition 75's December monthly audit. The Council's own next-meeting date
  is SETTLED at 16-17 December 2026; a specific "17 Dec/13:15 UTC" timing
  reference found at edition 79 is secondary-sourced only (a market blog),
  not primary-confirmed.
- **NFIB Small Business Optimism Index:** nfib.com returned HTTP 403 at
  edition 62; Trading Economics worked as a fallback, carrying the October
  reading (97.8). Not re-attempted since (no new monthly release inside any
  recent window).
- **Banxico's next policy-decision date — RESOLVED at edition 82, closing a
  thread unresolved for 23 straight editions.** The fix was fetching
  Banxico's own 2026 monetary-policy-announcement calendar PDF directly
  (banxico.org.mx/politica-monetaria) rather than using the site's own
  calendar-search tool, which had failed on this exact question for over 20
  editions. **Next decision: Thursday 17 December 2026, 13:00 Mexico City
  time** — still LIVE until that meeting happens (now one day out as of
  edition 85); not re-touched at edition 85 beyond the countdown; see the
  dedicated Standing Facts entry.
- **Riksbank's exact December decision date: RESOLVED at edition 80, not
  re-touched at 81 through 85.** Policy meeting fell Tuesday 15 Dec 2026
  (inside edition 85's own window, but no outcome publishes until the next
  day), rate announcement/Monetary Policy Report publishes Wednesday 16 Dec
  2026, 09:30 CET (approx. 03:30 ET) — after edition 85's own cutoff, so
  very likely inside edition 86's window instead. Closed thread (the date
  itself); the outcome remains live until announced.
- **A primary Supreme Court slip opinion is directly fetchable when a case
  name and docket number are known: `supremecourt.gov/opinions/<term>pdf/
  <docket>_<hash>.pdf`, readable via `pdftotext`.** Technique proven at
  edition 81; not needed again at edition 82 or 83, but kept in mind for any
  future legal/regulatory thread where a specific case is identifiable.
- **An official body's own calendar/schedule page, fetched directly, can
  resolve a long-unconfirmed date thread — proven twice more at edition 82.**
  Banxico's own 2026 Anexo calendar PDF resolved its 23-edition-old
  next-decision-date gap; the Senate Banking Committee's own hearings page
  (banking.senate.gov) directly confirmed Lutnick's 17 Dec hearing as public
  rather than relying on secondary reporting of the format dispute; SNB's
  own schedule page confirmed its 18 March 2027 next assessment. **New
  standing guidance: when a long-unresolved date or format question involves
  an official body with its own published calendar or schedule page, try
  fetching that page directly before continuing to rely on secondary
  aggregators — this has now resolved three separate multi-edition threads
  (SCOTUS at 81, Banxico and the Lutnick format at 82).** Not needed as a
  fresh instance at edition 83; banking.senate.gov re-confirmed Lutnick's 17
  Dec hearing unchanged on a simple recheck.

## Production notes (technical)
- Charts: matplotlib → PNG, referenced from HTML. **Figsize should scale to
  the chart's category count, not use one fixed size for everything.** Use
  `(9.8, 1.55)` as the baseline for an 11-category sector-ETF-proxy panel,
  but **bump to `(9.8, 1.75)` whenever four or more same-signed bars cluster
  within a narrow band (roughly &lt;0.5 percentage points of spread), OR
  simply whenever the panel has 11 categories, full stop** — edition 83
  needed the taller figsize despite its data NOT being tightly clustered (6
  of 11 sectors higher, spread from +1.32% to -4.81%, no narrow band),
  which weakens the original clustering theory and suggests the real
  trigger may just be the 11-category count itself. **Default to
  `(9.8, 1.75)` unconditionally for an 11-category sector panel going
  forward**, rather than checking for clustering first. **Default to
  pad_frac=0.30** for the sector-ETF panel regardless of height — now
  confirmed across thirty-eight straight 11-category panels (45-50, 52-85).
  For a movers chart with a double-digit-percent outlier, continue trying
  pad_frac in the 0.22-0.30 range from the start — edition 82 used 0.22 for
  its 10-category movers chart (BIRK -23.05% the largest mover, approx.
  1.99x ratio to the second-largest), rendering cleanly on the first
  attempt; **edition 83 also used 0.22** for its 10-category movers chart
  (RH -22.61% the largest mover, approx. 2.55x ratio to the second-largest,
  DELL -8.85%), also rendering cleanly on the first attempt. **Always
  render and visually inspect (via the Read tool) the actual PNG at or near
  full resolution before embedding it** — edition 82's two charts both
  rendered clean on the first attempt with no label overlap; **edition 83's
  sector panel needed its figsize bumped from an initial `(9.8, 1.55)` to
  `(9.8, 1.75)` after the first render showed overlapping y-tick labels**
  (11 categories, not value-clustering, per the revised theory above).
  **Editions 84 and 85 both used the default `(9.8, 1.75)` sector-panel
  figsize and `(9.8, 1.95)` movers figsize from the start (no mid-course
  bump needed) and both rendered cleanly on the first attempt** — edition
  84's movers ratio (approx. 1.05x) remains the closest pairing on record;
  edition 85's (approx. 1.36x, ORCL vs. RBRK) was also comfortably handled
  at pad_frac 0.22.
- **Capped-outlier label-overlap fix (from edition 45):** shorten the
  per-bar suffix to a single trailing asterisk and add one footnote to the
  chart's x-axis label instead. No edition since 45 has actually needed
  outlier capping, including edition 82's approx. 1.99x ratio, edition 83's
  approx. 2.55x ratio, edition 84's approx. 1.05x ratio and edition 85's
  approx. 1.36x ratio.
- **A grouped (two-series) horizontal bar chart — needed for the CFTC
  Asset-Manager-vs-Leveraged-Funds positioning chart — requires custom chart
  code.** First built at edition 44, reused at 49, 54, 65, built then cut at
  74, built and kept at edition 78. **Not needed at editions 79, 80, 81 or
  82** (no fresh CoT data in-window any of those editions). **Built and kept
  again at edition 83**, now using the `references/format.md`-specified
  net-%-of-open-interest normalization rather than the older raw
  long/short/spread figures convention — a genuinely different data shape
  from the edition-78 build, not just fresh numbers. Figsize `(9.8, 2.15)`
  was the starting point (matching edition 78's pattern) but **had to be
  shrunk to `(9.8, 1.85)` at edition 83 specifically to reclaim vertical
  space and resolve a stubborn phantom-stranding page-budget problem** (see
  the dedicated write-up below) — this was a page-budget fix, not a
  readability one; the chart still rendered cleanly with labels and legend
  intact at the smaller size. A figure-level legend (`fig.legend(...,
  loc="lower center", bbox_to_anchor=(0.5, 0.0))` combined with
  `fig.tight_layout(rect=(0, 0.12, 1, 1))`) remains the pattern to reuse
  next time a fresh CoT report lands — not expected again until around 18
  December 2026 (covering 15 Dec data), likely several editions out. **Not
  needed at editions 84 or 85 either** (no fresh CoT data in-window,
  confirmed via direct Socrata API query each time).
- PDF: HTML → Chromium print-to-PDF via Playwright. Launch Chromium with an
  explicit `executablePath` and `--no-sandbox`. Do not run `playwright
  install`.
- Set margins in **exactly one place** — either the CSS `@page` block or the
  Playwright `page.pdf()` margin option, never both. Edition 82 used the
  established `page.pdf()`-only pattern again with no issue.
- **At most ONE forced `page-break-before` in the whole document:
  immediately before Annex A — and on a spillover edition, none at all.**
  **Edition 82 was a SPILLOVER edition** (sections 1-6 ran past page 3 and
  into page 4) — the forced `pagebreak` div was deleted and the document
  re-rendered, letting the annex follow the spillover down the shared page
  4. This is the first spillover edition in this stretch; most recent
  editions (77, 81) had been the simpler non-spillover case. **Checklist
  reminder: run `grep -c 'class="pagebreak"'` right after drafting, before
  the first render** — the count should be 1 (non-spillover) or 0
  (spillover); edition 82's first draft had 1 and needed the div removed
  after the first render came back at 5 pages. **Edition 83 was ALSO a
  spillover edition** (sections 1-6 ran onto page 4) — same fix applied
  (delete the div), but this time deleting it was only the first of several
  steps needed to reach 4 pages; see the phantom-stranding write-up below.
  **Edition 84 was NOT a spillover edition** (sections 1-6 ended cleanly on
  page 3, one render converged). **Edition 85 WAS a spillover edition**
  (sections 1-6 ran onto page 4) — the forced div was deleted, but a NEW
  small phantom-stranding sub-variant appeared on the second pass: a
  handful of Annex C entries plus the Method note stranded alone on page 5
  despite ample white space on page 4, traced not to a CSS issue but to
  Annex A having been drafted with twelve bullets that duplicated inline
  sourcing caveats verbatim — cutting Annex A to two bullets resolved it on
  the second render. See the duplicate-Annex-A-bullets lesson under Hard
  Rules for the general form of this fix.
- **MAJOR LESSON from edition 60, reinforced repeatedly since: a CSS
  multi-column block can strand ANY of Annex A, B or C, the specific culprit
  varies edition to edition, and the highest-leverage fix also varies.** Not
  triggered at edition 82 in that specific form — the issue this edition was
  the simpler, fully-documented spillover case (see above), not a stranded
  column block. `column-fill`'s default (`balance`) remains the right
  choice; the `auto` experiment from edition 60 remains reverted. **Edition
  83 triggered this in a new, harder sub-variant: after fixing the spillover
  AND a secondary Annex B stranding (2 bullets stranded alongside 3 on page
  5, fixed by cutting duplicate bullets), the Method note alone kept
  stranding on page 5 with ample white space on page 4.** A wide battery of
  CSS-only fixes — shrinking `.method`'s margin/padding, adding
  `break-before/after:avoid` and `page-break-before/after:avoid` to
  `.method` and `.cols3` (this one made it WORSE, pulling the whole Annex C
  block to page 5, and was reverted), switching `.cols3` to
  `column-fill:auto` (confirmed NOT a fix, reinforcing the edition-60
  reversion was correct) — **all had zero measurable effect on where the
  Method note landed.** The only fix that worked was reclaiming real
  vertical space elsewhere on the page: shrinking chart3's figsize from
  `(9.8, 2.15)` to `(9.8, 1.85)`. **New standing lesson: for a "tiny
  trailing element stranding alone despite visible white space" failure,
  CSS break/margin/column-fill tweaks do not work — only cutting real
  content or shrinking a chart reclaims enough space.** This is a
  genuinely different sub-variant from both the ordinary spillover case and
  the edition-80 "phantom stranding" case already logged here; that
  edition's stranded element still responded to normal content trims, while
  edition 83's did not until a chart itself shrank. Also tried, and
  reverted because it cost a page: adding `break-after:avoid;
  page-break-after:avoid;` to `h1,h2,h3` globally to fix a separate cosmetic
  issue (Section 5's `<h2>` orphaned alone at the bottom of page 3) — this
  pulled Section 5's header+content together down onto page 4, consuming
  too much space and regressing the document back to 5 pages. Reverted; the
  orphaned header remains an accepted, unfixed cosmetic imperfection,
  secondary to the 4-page hard limit.
- **Every table's header row goes in `<thead>`, so a table that runs onto a
  second page repeats its header there.** The stylesheet carries
  `table thead { display:table-header-group; }` and `table tr
  { break-inside:avoid; }`.

  **This REVERSES the long-standing rule in this slot**, which said `<thead>`
  pushed the layout to five pages and that header rows must stay plain `<tr>`.
  It was measured on this pipeline's own Chromium, filling the real template
  with identical content so that the movers table straddled a page break:
  plain `<tr>` and `<thead>` both rendered **3 pages**, and only `<thead>`
  printed the header on the continuation page. The old note was true of an
  older build. Do not reinstate it from memory; re-measure first.
- **A markup-correctness trap, logged at edition 47: nest every
  `<sup class="ref">` tag inside a `<td>...</td>` pair, never as a sibling of
  one inside a `<tr>`.** Editions 55 through 84 all ran the proactive grep
  and found zero instances, a THIRTIETH consecutive clean sweep.
- **A DIFFERENT, newly-caught markup trap at edition 81: never combine two
  citation numbers inside one `<sup class="ref">` tag** (e.g. `[14][15]`
  inside a single `<sup>`) — `check_refs.py`'s regex only matches one
  bracketed number per tag, so a combined tag silently fails to register
  either citation as "used." Most likely to recur in a commodities/FX table
  where each row cites a paired primary/secondary vendor. **Edition 82
  specifically checked for this pattern while drafting its own paired-vendor
  commodities/FX table and found zero instances** — the dedicated check
  paid off. **Edition 83 found the OPPOSITE result: approx. 18-19 combined
  `<sup>[a][b][c]</sup>` instances in its first draft**, spread across the
  60-second-read bullets AND the equities and commodities/FX tables — **this
  decisively disproves the "mainly a table-cell risk" framing**; it recurs
  just as readily in prose bullets. Caught via a dedicated grep
  (`grep -noE '<sup class="ref">(\[[0-9]+\])+</sup>' briefing.html |
  grep -E '\]\['`) run proactively BEFORE `check_refs.py`, and fixed with an
  automated Python regex pass splitting each combined tag into separate
  single-number `<sup>` tags. **Run this dedicated grep on every edition
  from now on, regardless of where in the document citations are placed —
  do not assume prose bullets are safe just because a given day's tables
  are clean.** **Edition 84 ran the same dedicated grep and found ZERO
  instances** — a clean result immediately following edition 83's severe
  recurrence, reinforcing that this trap is unpredictable edition to
  edition rather than correlated with any particular drafting pattern; keep
  running the check unconditionally.
- Always verify the render: `pdftoppm -png -r 100` (or similar) and actually
  read the page images before delivering. **Edition 82 needed TWO renders**
  — the first came back at 5 pages (sections 1-6 spilled onto page 4 while
  the forced pagebreak before Annex A pushed the annex to page 5); deleting
  the pagebreak div and re-rendering converged cleanly to 4 pages with the
  annex sharing page 4. Final source count 21, zero stray tildes after a
  fix pass (several in the first draft — see the dedicated Standing Facts
  entry), zero `</td><sup` instances. **Edition 83 needed approximately
  11-14 renders — a new record** — driven by the combined-sup-tag fix, the
  ordinary spillover fix (delete pagebreak div), the Annex B
  restate-elsewhere cuts, progressively shortening Annex C wording, and
  finally the stubborn Method-note-only phantom-stranding chain described
  above, which did not respond to any CSS-only fix and was only resolved by
  shrinking chart3's figsize. Final source count 16, zero stray tildes on
  the literal first draft, zero `</td><sup` instances, zero remaining
  combined-sup-tag instances after the fix. Recent render-count history:
  edition 78 four renders; 79 four renders; 80 two renders; 81 one render
  (plus two confirmatory re-renders after small post-hoc fixes); 82 two
  renders; 83 approx. 11-14 renders (new record, driven by the
  phantom-stranding sub-variant above); **84 one render (tying edition 81's
  record); 85 two renders (a spillover case plus a small phantom-stranding
  fix resolved by cutting duplicate Annex A bullets, not a CSS or chart-size
  change this time).**

### Working settings (current baseline — retightened at edition 39 under
genuine evidence of overflow; confirmed stable across many editions'
genuinely different content volumes. Treat as the durable default; the lever
to pull on a high-volume or overflowing day is first checking for duplicated
content across sections, then merging/trimming redundant content, then
considering a citation-count-AND-wording reduction or cutting a third chart
entirely — not loosening the CSS further.)
- Letter size. Body **8.0pt** / line-height **1.20**, serif; `p`
  margin-bottom **2.4px** (matching the template baseline; editions 82
  through 85 all used this unchanged — content/annex/chart fixes, not CSS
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
  reused at editions 77-83: when many central-bank decisions cluster in
  the forward calendar, consolidate them into one Section 6 row rather than
  repeating Section 3's per-bank detail.** An optional "Commodities &amp; FX
  levels" table (combined commodities/FX/Treasuries, 10-17 rows) is the
  standing default primary table for Section 4. **Edition 82 used 11 rows**
  (including a combined 2yr/10yr/30yr Treasury row); **edition 83 used 12
  rows** (same combined Treasury row convention); **edition 85 used 12 rows**
  as well (WTI, Brent, Henry Hub, gold, silver, LME copper cash and
  3-month, DXY, EUR/USD, GBP/USD, USD/JPY, combined Treasury row).
- **Edition 82 needed a second render to converge**, the spillover case
  (sections 1-6 ran onto page 4, forced pagebreak deleted) rather than a
  content-trimming exercise — the fix was mechanical (delete one div), not a
  sign of excessive content, despite covering an unusually dense news day
  (a broad risk-off selloff, November CPI, a new Nvidia congressional
  appearance, two newly-resolved multi-edition threads, and a four-name
  earnings cluster). This is consistent with the edition-81 lesson that page
  pressure tracks drafting discipline more than the sheer volume of news;
  the spillover/non-spillover question is a separate, mostly content-volume
  driven axis from that discipline question. Resist the temptation to
  tighten the CSS baseline further in response to any single edition's
  render count or page shape; the fix is always content-, citation-, or
  layout-level, never shrinking type or margins further. **Edition 83's
  approx. 11-14-render convergence reinforces this even more strongly: the
  eventual fix was shrinking one chart's figsize (a content/space fix), not
  any CSS baseline change** — every CSS-only attempt (margin/padding,
  break-avoid properties, column-fill:auto) was tried and failed, and the
  one change that regressed the page count (break-after:avoid on headers)
  was a CSS change, reinforcing that the CSS baseline itself should be left
  alone even under this kind of prolonged convergence pressure. **Edition
  85 added a new variant of the same lesson: its phantom-stranding was
  resolved by a drafting-discipline fix (cutting Annex A bullets that
  duplicated inline content) rather than a chart-size or content-volume
  fix** — reinforcing again that page pressure tracks how the draft was
  written (duplication, verbosity) more than how much news there was to
  cover, and that the fix is almost never the CSS baseline itself.

**Chart selection guidance.** Placement is not editorial for the first two
charts:

- **Sector-ETF performance chart → Section 1 (Market recap), every
  edition.** Same-day closes by default. **Edition 82 used a single-day
  bar**: 0 of 11 sectors higher (down from Wednesday's 5 of 11 — the worst
  breadth reading in this report's recent history), Technology (-4.15%) and
  Materials (-3.92%) led declines, Consumer Staples (-1.62%) the "least
  bad." Needed the taller-than-baseline figsize (1.75in vs. 1.55in) again
  for label clarity given a tight cluster of six small-magnitude same-signed
  bars — see Standing Facts and Production Notes. **Edition 83 used a
  single-day bar**: 6 of 11 sectors higher (a sharp breadth rebound),
  Communication Services (+1.32%) and Technology (+1.21%) led gains, Energy
  (-4.81%) led declines. Also needed the taller figsize despite the data
  NOT being tightly clustered this time — see the revised "11 categories,
  full stop" theory under Production Notes. **Edition 84 used a single-day
  bar**: only 2 of 11 sectors higher (Cons. Discretionary, Utilities), a
  narrow risk-off session ahead of Oracle's report. **Edition 85 used a
  single-day bar**: 0 of 11 sectors higher, tying the worst-ever breadth
  reading (first set at edition 82); Energy (-2.26%) and Materials (-2.24%)
  led declines, Real Estate (-0.07%) and Utilities (-0.62%) the "least bad."
  Both editions used the default taller 1.75in figsize from the start.
- **Single-stock movers bar → Section 2 (Equities), every edition.**
  **Edition 82 used 10 categories** (BIRK, CIEN, RH, DELL, IONQ, NVDA, NET,
  RBRK, COST, AVGO) — deliberately spanning the session's distinct
  storylines (the new Costco/Ciena/RH/Birkenstock beat-but-fell cluster, the
  quantum/cybersecurity whipsaw's fifth shape, Nvidia's governance-linked
  drop, Dell's and Rubrik's continuing unexplained moves, and Broadcom as
  the lone positive holdout). **Edition 83 used 10 categories** (RH, DELL,
  NET, HPE, RGTI, SMCI, NVDA, CIEN, SAIL, AVGO) — spanning RH's guidance
  collapse, the Dell/Nvidia-ownership-shift read-across cluster (Dell, HPE,
  Supermicro), the cybersecurity/quantum whipsaw's sixth shape (NET down,
  SAIL up, RGTI down), and the NVDA/AVGO analyst-dry-spell break. **Edition
  84 used 10 categories** (RH, DELL, HPE, SMCI, NVDA, AMD, AVGO, RBRK, COST,
  CIEN, plus BA/TTWO/META noted in prose) spanning RH's slide extending,
  the dry spell's full close-out, and the quantum/cybersecurity whipsaw's
  seventh shape. **Edition 85 used 10 categories** (ORCL, RBRK, HPE, AMD,
  AVGO, CIEN, COST, RH, BIRK, NVDA) — spanning Oracle's dominant post-
  earnings extension, Rubrik's ninth unexplained session, the chip-complex
  split (NVDA down, AMD/AVGO up), and RH's/Birkenstock's continuing threads.
- **A third chart only when positioning or volatility is genuinely the
  day's dominant story**, never to fill a page:
  - Fresh CFTC CoT data → the ES/NQ/RTY asset-manager-vs-leveraged-funds
    positioning chart, in **Section 5**. Editions 24, 34, 39, 44, 49, 54, 65
    and 78 have all placed it there; edition 74 built it but cut it at
    render time for page-budget reasons. **Not needed at editions 79, 80, 81
    or 82** (no fresh CoT data in-window any of those editions; confirmed via
    direct Socrata API query each time). **Built and placed again at edition
    83** (report date 8 Dec 2026), now using net-%-of-open-interest
    normalization per `references/format.md`'s current guidance rather than
    the older raw long/short/spread convention. The next report (covering
    15 December futures data) is expected around 18 December 2026 — likely
    several editions out. **Not needed at editions 84 or 85 either** (no
    fresh CoT data in-window, confirmed via Socrata API each time).
  - A single dominant earnings print with a clean, well-sourced
    implied-vs-realized-move story → a three-bar implied/historical-average/
    realized move chart in **Section 2**. Not used at editions 55 through
    85 — no edition in this stretch has sourced clean implied-vs-realized
    data for a single dominant earnings print (edition 85's Oracle thread
    came closest, with a dated pre-earnings implied-move range and
    marketchameleon's IV30 crush, but a precise realized-vs-implied figure
    still was not cleanly sourced — see the dedicated derivatives entry).
  - A holiday/preview edition with no fresher data → VIX futures term
    structure with event annotations, in **Section 5**. Not used at
    editions 55 through 85 — edition 82's VIX backwardation flip (a sharp
    fear spike) was notable but was judged better served in prose alongside
    the broad equity selloff, CPI print and Nvidia governance storylines,
    which were clearly the session's dominant stories; edition 83's VIX
    reversion toward contango was similarly judged better served in prose,
    with the CFTC chart taking the third-chart slot instead. Edition 84's
    modest VIX rise and edition 85's mild front-end kink were both likewise
    judged better served in prose (Oracle's earnings being the clearer
    dominant story at edition 85) — no third chart at either edition.

**Edition 86 (expected to cover whichever NYSE session(s) the next trigger's
window reaches — most likely Wednesday 16 December 2026's session, in which
the Riksbank announcement (09:30 CET) and the ECB/BoJ meetings concluding
16-18 Dec are both very likely material, alongside any G20 dinner readout
that lands late).** Edition 85 saw a uniformly risk-off session (0 of 11
sectors higher, tying the worst breadth reading on record) even as Oracle's
post-earnings extension (+9.86%) was the one bright spot; November PPI
cooled on the month but held elevated y/y with no sourced consensus found;
the Trump-Xi G20 dinner occurred with no readout by cutoff; Nvidia fell a
second session with no driver while AMD/AVGO rebounded; Rubrik's
unexplained streak reached a 9th session; RH's slide decelerated sharply;
Birkenstock's dispute tilted toward UBS without fully closing; and the
vendor-anchor-mismatch trap recurred a third time, newly extending to oil.
Verify directly rather than assuming:
- **The Trump-Xi G20 dinner's outcome** — had not been reported as of
  edition 85's 20:21 ET cutoff; get the actual readout (or confirmed
  non-outcome) and any market reaction in trade-exposed names, and check
  whether it affects the reciprocal-tariff truce (expires 10 Jan 2027).
- **The Riksbank's rate announcement** (16 Dec, 09:30 CET, likely just
  inside or just before edition 86's window depending on trigger timing) —
  get the actual decision, not just the carried-forward 2.00% rate.
- **Oracle's RPO sequential (q/q) figure from the primary release's own RPO
  table** — edition 85 again could not reach investor.oracle.com directly
  (JS-rendered); now a third straight edition secondary-sourced only via
  stocktitan.net. Try a different access method (a cached version, a filed
  8-K exhibit, or a different user-agent) rather than repeating the same
  failed direct fetch a fourth time.
- **Birkenstock's analyst-action attribution** — edition 85 tilted toward
  UBS (the Williams Trading $27-from-$39 framing looks like a mis-dated
  October 2026 action) but did not fully close it; a cleaner primary source
  would resolve this for good.
- **Whether RH's slide stabilizes, reverses, or extends a fourth session** —
  Tuesday's -2.91% was a sharp deceleration from Monday's -9.91%; watch for
  a price target below Bank of America's $55 either way.
- **Whether Costco's and Ciena's continuing unexplained drift finally
  acquires a driver** — both remain unexplained beyond the broad market
  move, now several sessions running.
- **Rubrik's now-9-straight-session unexplained streak** — the
  longest-running unexplained-move thread in the report's history; keep
  checking EDGAR directly (CIK 0001943896) each edition.
- **A second independent, dated source for Boeing's GE9X/777X, Take-Two's
  GTA VI delay, and Meta's Gemini-competition drivers** — all three remain
  single-sourced to one market-wrap aggregator across two straight editions.
- **The vendor-anchor-mismatch trap's new reach into oil** — edition 85
  found WTI's and Brent's own vendor Monday rows modestly mismatched too,
  while LME copper and Treasury par yields showed none; retest whether this
  "retail-aggregator-only" pattern holds at edition 86.
- **The heavy central-bank week (Riksbank announces 16 Dec, ECB/BoJ meetings
  conclude 16-18 Dec, BoE/Norges Bank/Banxico decisions 17 Dec, Lutnick's
  hearing 17 Dec)** — keep the countdown current; several of these may now
  fall inside edition 86's own window depending on trigger timing.
- **Whether the CBOE feed's `price_change_percent` field continues to match
  the hand-computed figure** (it did at both editions 84 and 85, diverging
  from the documented current-price-denominator bug) — two clean instances
  in a row is still not confirmation of a permanent fix.
Dates to hold on to (edition-to-session mapping: 83 published Mon 14 Dec,
covering Fri 11 Dec — the window's one NYSE session, with Sat-Sun 12-13 Dec
covered for news only; 84 published Tue 15 Dec, covering Mon 14 Dec; 85
published Wed 16 Dec, covering Tue 15 Dec — both single-session windows).
US government funding: RESOLVED (CR to 19 Mar 2027, signed 12 Dec 2026 — no
tracking needed until that date approaches). G20 Trump-Xi dinner occurred
15 Dec 2026 evening, outcome pending; Riksbank announces 16 Dec 2026; the
ECB and BoJ both meet/conclude 16-18 Dec 2026; BoE and Norges Bank both 17
Dec 2026; Lutnick's hearing 17 Dec 2026; Banxico's decision 17 Dec 2026;
NYSE early close (1:00pm ET) 24 Dec 2026 (confirmed Thursday, not
Wednesday); SNB's next assessment 18 Mar 2027; next CFTC CoT report approx.
18 Dec 2026 (covering 15 Dec data); Christmas (NYSE closed) 25 Dec 2026, now
9 days out; USTR hearing-request deadline 5 Jan 2027; next FOMC meeting
26-27 Jan 2027; next BoC meeting 27 Jan 2027; USTR excess-capacity ITC
hearing 25 Jan 2027; next RBA meeting 8-9 Feb 2027.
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

**The spec carried into edition 85 was over the 100,000-byte threshold again
(177,885 bytes) — this run (producing edition 85's own carried-forward spec)
condenses the log again.** This run folds edition 83 into the mega-block
(now "Editions 1-83"); edition 84's own full-detail entry is condensed down
to a medium paragraph; edition 85 is added in full detail. There is no
maximum size; condensing is housekeeping done by the run itself, not a check
to pass.

**Editions 1–83 (condensed):** established the format (edition 1 baseline;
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
reused again at 77-81). 25/25 sources clean after reducing from 31; zero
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
29/29 sources clean; zero stray tildes; zero `</td><sup` instances. Edition
79 (Tue 8 Dec, covering Mon 7 Dec, single-session window): Tesla's 8-K
confirmed Tesla and SpaceX terminated merger talks over a valuation
disagreement (TSLA -10.36% to $368.12), the session's dominant story. The
Nvidia-linked chip selloff, tied to Friday's unconfirmed Semafor report,
EXTENDED rather than reversed and the underlying premise was itself
confirmed via a Form 12b-25 notice (board investigation, internal-control
material weaknesses) extending the 10-Q deadline to approx. 9 Dec (Micron
-6.73%, NVDA -5.72%, AMD -4.98%); breadth collapsed to 1 of 11 sectors
higher. A page-1 correction fixed edition 78's wrong claim that Huang's
House testimony transcript was still unreleased (it had actually been
released Friday 4 Dec). The quantum-vs-cybersecurity rotation flipped a
third consecutive session. US government funding hit a genuine escalation:
the Senate pulled a planned procedural vote roughly 30 minutes before it was
scheduled; House GOP leadership signaled a narrower resolution to 19 March
2027. Dell's reversal extended a second session (-5.92%) and Rubrik fell a
further -9.93%; Salesforce's own four-session post-earnings losing streak
ended (flat). S&amp;P -1.0% to 7,222.54, Nasdaq -1.5% to 23,826.04, Dow -0.7%
to 50,420.61, Russell -1.7% to 2,725.26. Commodities: WTI held its rare
3-way agreement; Brent flipped to a fresh 2-vs-1 split; Henry Hub evolved
into a genuine unresolved two-vendor gap; silver's gap resolved; the "Yahoo
is the FX outlier" pattern broke, DXY developed a new split instead. The VIX
complex extended Friday's spike a second session (+7.34% to 23.26). Needed
FOUR renders to converge, matching edition 78 &mdash; converged only after
cutting four Annex A bullets that each merely restated information already
disclosed inline elsewhere, a new generalizable lesson. 24/24 sources clean
after one citation merge; one stray tilde caught and fixed (the first
instance since edition 57); zero `</td><sup` instances. Edition 80 (Wed 9
Dec, covering Tue 8 Dec, single-session window): equities bounced back from
Monday's selloff on narrow breadth (4 of 11 sectors), led by a genuine,
sourced cybersecurity catalyst (SailPoint's Q3 FY27 beat plus a Mizuho
sector price-target round lifted Fortinet +9.60%, Cloudflare +3.78%, Palo
Alto +3.51%, SailPoint itself +11.12%); Synopsys posted a record Q4/FY2026
beat-and-raise (+4.98% then approx. +6.5% AH). S&amp;P +0.5% to 7,257.08,
Nasdaq +0.8% to 24,026.10, Dow +0.6% to 50,738.80, Russell 2000 -0.3% to
2,716.49. The Nvidia-linked chip-sector selloff stabilized (NVDA -0.77%,
AMD -2.27%); Dell (+2.35%, a third straight unexplained session) and Rubrik
(+8.44%, no confirmed catalyst) remained unresolved. US government funding
hardened three days before Friday's deadline: House Appropriations unveiled
a narrower CR to 19 March 2027; the Senate's broader package remained
stalled. The RBA's 7-8 Dec decision confirmed the expected hold at 4.85%;
Riksbank's date conflict resolved (meets 15 Dec, announces 16 Dec). A
significant, not-yet-primary-confirmed tariff development surfaced:
secondary coverage suggested the Supreme Court struck down the IEEPA
tariffs entirely in February 2026 (later primary-resolved at edition 81).
The USTR "excess capacity" determination was confirmed via the Federal
Register API to comprise 14 country-specific notices (3 Dec 2026); the
China notice's full text remained truncated on fetch (resolved at edition
81). Commodities: WTI's, Brent's and Henry Hub's Monday vendor splits all
resolved on fresh fetch as intraday-snapshot-vs-settlement artifacts; silver
opened a new approx. 0.9% gap. Treasury par yields: FRED's only observation
duplicated the already-published 4 Dec print, flagged as likely stale (fixed
via home.treasury.gov at edition 81). The VIX complex eased a second
straight day (-6.15% to 21.83). CFTC's Socrata API again confirmed no report
newer than 1 Dec 2026; no third chart. Needed TWO renders to converge — a
"phantom stranding" of the Method note, fixed via one citation merge plus
light wording trims. 26/26 sources clean; zero stray tildes; zero
`</td><sup` instances. Edition 81 (Thu 10 Dec, covering Wed 9 Dec,
single-session window): the Fed hiked 25bp to 4.00%-4.25% (12-0), its
second 2026 hike, with a hawkish-leaning updated dot plot (median end-2027
projection 4.6%, up from 4.1%); the Bank of Canada also surprised with its
own 25bp hike to 2.75%. The S&amp;P 500 fell as much as 1.4% intraday
before round-tripping to close essentially flat: S&amp;P 7,258.07
(+0.99pt), Nasdaq 24,063.38 (+37.28), Dow 50,735.17 (-3.63), Russell
2,734.85 (+18.36); breadth improved to 5 of 11. A dense chip/AI-earnings
cluster produced mixed reactions: Broadcom's record FQ4 beat-and-raise
(+2.73% AH to $325.02) and Synopsys's extension (+8.94%) were clean
positive reactions; Nvidia's 10-Q was finally filed, alongside an 8-K
disclosing Jensen Huang's compensation fallout from his since-reversed
November resignation (base salary cut to $1, barred from cash
incentives/new equity through FY28, forfeited approx. $189m of unvested
equity). Dell (+3.51%) and Rubrik (-8.53%) extended unexplained streaks to
a sixth and fifth session; Tuesday's cybersecurity rally fully reversed
with no confirmed catalyst. US government funding escalated into a
near-even-odds lapse risk: the House passed a narrower CR 344-74 (to 19
Mar 2027), but the Senate's broader package failed cloture roughly 50-45.
This report's longest-running open thread closed: the Supreme Court's own
slip opinion confirmed a 6-3 ruling (20 Feb 2026) that IEEPA does not
authorize tariffs; the USTR China notice's full text was recovered via a
paginated Federal Register fetch, confirming a 25 Jan 2027 ITC hearing
date and a proposed tariff structure. Commodities: Brent, gold and silver
vendor gaps were each confirmed genuine (not snapshot artifacts); Treasury
par yields were resolved via home.treasury.gov after FRED staleness (2yr
4.78%, 10yr 4.92%, 30yr 5.31%). VIX whipsawed around the Fed decision,
closing 20.73 (-5.04%) in normal contango for the first time this
stretch; no third chart (CFTC still showing no report newer than 1 Dec).
Needed only ONE substantive render to converge, plus two confirmatory
re-renders after small post-hoc fixes (an XLU wording imprecision and a
Banxico streak-count arithmetic slip). 25/25 sources clean after fixing a
combined-sup-tag markup trap (nine instances); zero stray tildes on the
first draft; zero `</td><sup` instances. Edition 82 (Fri 11 Dec, covering
Thu 10 Dec): a uniform risk-off session (0 of 11 sectors higher, the worst
breadth reading on record) as markets digested the Dec 9 Fed hike alongside
firm November CPI and a fresh Nvidia governance shock (Huang's House
Intelligence briefing, NVDA -5.46%); Dell and Rubrik extended unexplained
streaks to a seventh and sixth session; a new Costco/Ciena/RH/Birkenstock
"beat-but-fell" cluster emerged; Banxico's next-decision date and Lutnick's
hearing format both resolved via primary calendar/schedule pages; gold and
Henry Hub hit a new vendor-retroactive-revision complication; EUR/USD and
GBP/USD both flipped sign between vendors simultaneously, resolved via a
new internal-DXY-consistency diagnostic; VIX spiked to 26.23 in
backwardation; two renders to converge, 21/21 sources clean. Edition 83
(Mon 14 Dec, covering Fri 11 Dec, a weekend-spanning window with one NYSE
session): a narrow, tech-led bounce (6 of 11 sectors higher) as US
government funding resolved (CR passed 82-14, signed 12 Dec) and oil
crashed on a bearish IEA surplus revision; RH collapsed 22.61% to $64.46 on
a guidance cut, Dell fell 8.85% on a secondary-sourced Nvidia
ownership-shift report (read-across to HPE, Supermicro), Rubrik's
unexplained streak reached a seventh session, Birkenstock's Friday analyst
action was first disputed (UBS vs. Williams Trading), the NVDA/AMD/AVGO dry
spell broke for two of three names, and a fresh CFTC CoT report landed
(rendered with net-%-of-open-interest normalization for the first time).
Needed approx. 11-14 renders to converge — a new record, driven by a severe
combined-sup-tag recurrence and a stubborn Method-note phantom-stranding
resolved only by shrinking chart3's figsize; 16/16 sources clean.

**Edition 84 (condensed)** — Tuesday 15 December 2026, covering Monday 14
December 2026's full session (single-session window). A risk-off Monday
ahead of Oracle's report: only 2 of 11 sector ETFs closed higher (S&amp;P
500 6,984.58 -1.15%, Dow 48,499.55 -1.01%, Nasdaq Composite 23,308.75
-1.18%, Russell 2000 2,620.58 -0.97%). Oracle's Q2 FY2027 report (revenue
$22.089bn +38%, cloud $14.328bn +80%, OCI $10.037bn +146%) was the
session's dominant event but drew only a muted AH reaction (+1.37%),
plausibly tied to a secondary-sourced RPO deceleration and deep FCF outflow.
RH's guidance-cut collapse extended a second session (-9.91%) on a wider
downgrade cascade; the NVDA/AMD/AVGO analyst "dry spell" closed out
completely (AMD's own 26-edition solo streak broke); Rubrik's unexplained
streak reached an EIGHTH straight session; Birkenstock's disputed analyst
action got MORE complicated, not resolved (a UBS $27-from-$73 report
surfaced alongside the earlier Williams Trading $27-from-$39 attribution);
three movers outside the report's usual bias (Boeing, Take-Two, Meta) had
solid double-sourced price moves but single-sourced drivers. A Yahoo
live-blog's attributed Fed-speaker quote (Musalem) could not be
corroborated and was dropped. NYSE's Christmas Eve half-day was finally
primary-confirmed as Thursday 24 Dec (not Wednesday, a weekday-name slip
caught pre-publication); the ECB's and Norges Bank's last-change dates were
primary-sourced for the first time. Commodities/FX were quiet; the
gold/Henry Hub vendor-revision trap did NOT recur. VIX rose to 24.61
(+5.85%) with a mild front-end kink, a ninth straight clean CBOE read, and
for the first time the feed's own displayed percent-change field matched
the hand-computed figure exactly. Converged in ONE render, tying edition
81's record; 27/27 sources clean, zero stray tildes, zero combined-sup-tag
or `</td><sup` instances.

**Edition 85 (most recent — full detail)** — Wednesday 16 December 2026,
covering Tuesday 15 December 2026's full session (research window Mon 14
Dec 2026 20:00 ET through Tue 15 Dec 2026 20:21 ET — a single-session
window). No monthly audit due (next falls on the first edition covering a
session on or after 1 January 2027).

**A uniformly risk-off session despite Oracle's blowout earnings: 0 of 11
sector ETFs closed higher**, tying this report's worst-ever breadth
reading. S&amp;P 500 6,893.46 (-91.12, -1.30%), Dow 47,713.51 (-786.04,
-1.62%), Nasdaq Composite 23,106.43 (-202.32, -0.87%), Russell 2000
2,586.94 (-33.64, -1.28%) — all four cross-checked against edition 84's own
published Monday closes by point-change arithmetic (exact match) and via
SPY/DIA/QQQ/IWM ETF-proxy triangulation. **AP's wire could not be located
indexed for 15 Dec 2026 on any mirror checked**; the S&amp;P and Dow closes
were sourced to FRED (which had posted by cutoff) and the Nasdaq Composite
and Russell 2000 to Investing.com (FRED had not yet posted those two
series) — the arithmetic/ETF cross-checks held up cleanly even without the
usual AP-wire anchor. Energy (XLE -2.26%) and Materials (XLB -2.24%) led
declines; Real Estate (XLRE -0.07%) and Utilities (XLU -0.62%) were the
"least bad."

**Oracle's Q2 FY2027 report (reported Monday after close) extended sharply
into Tuesday's regular session rather than fading**, closing +9.86% at
$108.32 — independently cross-checked via a second source, confirming
Monday's muted AH reaction (+1.37%) did NOT hold. The session's one
unambiguous bright spot. Oracle's own post-earnings implied vol crushed
sharply (30-day IV 80.5% Monday to 63.2% Tuesday, marketchameleon.com), the
realized move coming in below a dated pre-earnings implied-move estimate of
approx. 13-16%. Oracle's RPO sequential (q/q) figure remains
secondary-sourced only (stocktitan.net) — investor.oracle.com's press
release was again unreachable via direct fetch (JS-rendered) — open for
edition 86 for a third straight edition.

**November 2026 PPI (bls.gov, released 8:30am ET 15 Dec) cooled on the
month but held elevated year-over-year**: headline final demand -0.1% m/m,
+5.7% y/y (down from October's +6.5% y/y); core +0.4% m/m, +4.9% y/y
(unchanged from October). No reliably sourced consensus figure found despite
extensive searching — a gap now carried across two straight editions. **The
Trump-Xi G20 dinner, held Tuesday evening at Trump National Doral, Miami**
at the close of the G20 Miami summit, had the reciprocal tariff truce
(expires 10 Jan 2027) as its stated main agenda item; no readout, joint
statement or market reaction had been reported as of this edition's 20:21
ET cutoff — genuinely pending, a new live open thread for edition 86, not a
null result.

**Nvidia fell a second straight session (-3.56% to $119.22) with no driver
found, while AMD (+1.78%) and Broadcom (+0.53%) rebounded** — a split
inside the chip complex, not a uniform retreat, and no Tuesday-dated
article was found tying any OCI/capex-linked name's move specifically to
Oracle's report. **Rubrik rose +7.26% to $106.78 (EDGAR CIK 0001943896
re-confirmed, no new 8-K) — still with no driver of any kind, extending its
unexplained streak to a NINTH straight session**, the longest-running
unresolved single-stock thread in the report's history. RH's guidance-cut
slide extended a THIRD session but decelerated sharply (-2.91% to $56.38
vs. Monday's -9.91%); no price target below Bank of America's $55 found, no
stabilization confirmed either. Dell, HPE and Supermicro all stabilized
further with modest, market-tracking moves; still no primary Nvidia
confirmation of the reported AI-systems ownership-shift policy (now three
straight editions secondary-sourced only). Costco (-2.39%) and Ciena
(-1.67%) both continued drifting with no driver. **Birkenstock's disputed
Friday analyst action tilted toward UBS without fully resolving**: a fresh
look could not date the Williams Trading $27-from-$39 framing to December
2026 at all (the closest dated Williams Trading action found is an October
2026 Hold-to-Sell move with a prior target near $44) — UBS's $27-from-$73
call (dated 11 Dec) is the better-corroborated attribution going forward,
but this is a tilt, not a firm close. No Tuesday-dated follow-up was found
to Huang's 10 Dec House Intelligence briefing, and the Trump/Nvidia
equity-stake thread is now seven straight editions quiet.

**A proactive Fed-speaker-quote check found nothing to publish**: no
remarks by any named Fed official could be verified against the Fed's own
speech calendar or a regional Fed's own page for either 14 or 15 Dec 2026 —
applying the discipline established at edition 84 (the Musalem
misattribution) as a standing check rather than only in reaction to a
specific suspicious claim.

**Commodities and FX saw a broader instance of the vendor-anchor-mismatch
trap.** WTI $75.55 (-2.05%), Brent $83.17 (-1.32%) — no driver found; both
oil benchmarks' own vendor "Monday" rows were modestly off (approx.
0.3-0.6%) from this report's own published Monday figures, extending the
trap beyond its usual gold/Henry Hub pattern for the first time. Henry Hub
$3.872 (-0.67%), still no driver after four sessions; Yahoo's "Tuesday" row
repeated this report's own published Monday figure verbatim, a stale-date
republish, rejected. Gold $3,715.70 (+0.54%) and silver $42.665 (+1.23%)
both saw a THIRD instance of the vendor-retroactive-revision trap (both
tracked vendors now show different Monday closes than this report's own
published figures) — all four rebased to this report's own prior published
figures per the standing fix. **New observation: LME copper
(westmetall.com, exchange-direct) and Treasury par yields (home.treasury.gov,
official) showed NO mismatch at all** — suggesting the trap may be specific
to retail-aggregator historical tables, a hypothesis for edition 86 to
retest. LME copper: Monday's cash settlement (which hadn't posted by
edition 84's cutoff) finally posted at $11,696.00/t (-2.59% from Friday's
anchor, confirmed matching); Tuesday fell a further -1.59% to $11,510.50/t.
Treasury par yields eased further (2yr 4.67%, 10yr 4.84%, 30yr 5.24%), a
FIFTH straight clean home.treasury.gov confirmation, Monday's anchor
matching exactly. FX: Investing.com used as primary again via the
internal-DXY-consistency diagnostic — Yahoo has now been the FX-crosses
outlier in 9 of the last 11 tracked editions.

**VIX rose a second session (+3.21% to 25.40) with a mild front-end kink**,
a TENTH straight clean CBOE-feed read; the feed's own displayed
percent-change field matched the hand-computed figure exactly for a SECOND
straight edition (VIX9D 26.04 +3.05%, VIX3M 25.83 +3.07%, VIX6M 26.10
+2.19%, VVIX 105.82 +0.69%, SKEW 135.63 -5.56%). SKEW's sharp drop even as
VIX rose read as a single-name event (Oracle) dominating near-term vol
rather than a broad fear bid. CFTC's Socrata API confirmed no report newer
than 8 Dec 2026; no third chart.

**Converged in TWO renders.** The first draft's forced `pagebreak` div
produced the standard spillover case (sections 1-6 ran onto page 4) with a
new twist: after deleting the div, a handful of Annex C entries plus the
Method note still stranded alone on page 5 despite ample white space on
page 4, traced to Annex A having been drafted with twelve bullets that were
verbatim duplicates of sourcing caveats already stated inline in Sections
1-5 — cutting Annex A down to two bullets (the no-correction note and the
drafting-checks result) resolved it on the second render. 28/28 sources
clean; zero stray tildes in the delivered PDF (one caught and fixed
pre-render, inside a drafting-stage bullet that quoted a shell command
literally); zero combined-sup-tag or `</td><sup` instances. The sector-ETF
panel used the default taller 1.75in figsize from the start and rendered
cleanly; the movers chart (10 categories, largest-to-second-largest ratio
approx. 1.36x) also rendered cleanly at pad_frac 0.22 on the first attempt.
