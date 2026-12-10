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
  applied correctly for **fifty-nine straight editions (33 through 81)** —
  settled; stop re-confirming this specific rule every edition unless a future
  edition is caught getting it wrong again. Edition 81 read "Thursday 10
  December 2026," covering Wednesday 9 December's session — confirmed correct
  (`date -d "2026-12-10" +%A` = Thursday). **The body's new `dd MMM yyyy` rule
  does NOT apply to this line** — see "Confirmed format (locked)". The date
  line stays long-form; only the dates inside sections 1-6 and the annexes are
  abbreviated.
- **The window line must start at the given research-window start, not
  earlier.** The reusable phrasing pattern (state the given window bounds
  first, the actual session covered in parenthetical) has now run clean for
  **fifty-three consecutive editions (29 through 81)** — treat as settled,
  same as the date-line rule above; stop re-confirming it by default. Edition
  81 phrased it "Window: Tue 8 Dec 2026 20:00 ET – Wed 9 Dec 2026 20:21 ET
  (Wed 9 Dec close/AH, the window's one NYSE session)" — continuing the
  pattern cleanly on another single-session edition.
- **The date-line weekday-NAME trap (caught at edition 64) remains an active
  checklist item — it is a different failure mode from the two rules above and
  has not been promoted to settled.** Before typing the date line, run `date -d
  "<edition-date>" +%A` and compare against the weekday word you are about to
  write, and do the same for every other date mentioned in the body. Editions
  66 through 81 have all run this check and found it clean every time. Edition
  81 confirmed: `date -d "2026-12-10" +%A` = Thursday (date line), `date -d
  "2026-12-09" +%A` = Wednesday (session covered), `date -d "2026-12-08" +%A` =
  Tuesday (window start), `date -d "2026-12-11" +%A` = Friday (funding
  deadline), `date -d "2026-12-15" +%A`/`"2026-12-16"`/`"2026-12-17"`/
  `"2026-12-18"` = Tue/Wed/Thu/Fri (the central-bank cluster), `date -d
  "2026-12-25" +%A` = Friday (Christmas), `date -d "2027-01-05"`/`"2027-01-25"`
  = Tue/Mon (USTR dates), `date -d "2027-02-08"`/`"2027-02-09"` = Mon/Tue (RBA)
  — all matched the words used in the document. Continue running this check
  every edition; it has never been promoted to settled because the failure
  mode (a correct date with a wrong weekday word attached) is a drafting slip
  that can recur at any time, independent of whether the two higher-level
  rules above are being followed.
- **The ticker-identical/near-miss-price trap** (first caught at edition 67,
  reinforced at 77, tested narrowly at 79, clean at 80) found a NEW, even
  closer near-miss at edition 81: NET ($349.60) and TSLA ($349.02) closed
  within $0.58 of each other Wednesday — closer than edition 79's $1.84
  near-miss. Both were independently re-verified (different research passes,
  separate stockanalysis.com fetches) and confirmed as genuinely distinct,
  correct closes, not a swap or a copy-paste error. Continue the per-ticker
  individual-fetch discipline on every dense multi-name cluster regardless of
  whether the names are in the same sector (this pair was not: cybersecurity
  vs. auto), since the risk is drafting-stage transposition, not a
  sector-driven coincidence.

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
the weekend. **Edition 81 was a single-session edition** (window Tue 8 Dec
20:00 ET – Wed 9 Dec 20:21 ET, covering only Wednesday 9 December's session;
edition 80 had already covered Tuesday, so no catch-up gap). **No new US
holiday fell inside edition 81's window** (Wednesday 9 December was an
ordinary trading day, dominated instead by the Fed's own decision). The next
US market holiday is Christmas (Friday 25 December 2026, NYSE closed) — now
**fifteen days out** as of this edition's date (10 Dec). **Still worth a
dedicated half-day-schedule confirmation attempt in the next edition or two**
(NYSE's own calendar already lists the holiday itself, per edition 65's prior
confirmation, but the preceding half-day, if any — likely Wednesday 24
December — hasn't been independently reconfirmed recently; lower priority
than the live threads below until inside approx. one week).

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
part of the same sweep. **Editions 76 through 81 did not re-run the full
audit** (not due again until January 2027) but found no contradiction on any
settled row during any of these six editions' own research, and edition 81's
own Fed/BoC decisions and RBA/USTR resolutions were all independently
primary-confirmed in the course of ordinary research anyway. **The January
2027 monthly audit falls on whichever edition covers the first NYSE session
on or after 1 January 2027.**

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
  the same way — this converged on the first try at edition 81.**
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
  editions 79-81, status unchanged from edition 78.** As of edition 78: Semafor
  reporting had senior White House officials saying the idea "should be taken
  seriously," that Trump had not yet raised it directly with Nvidia, and that
  no size, structure or timeline had been set; separately, Trump told the New
  York Post he had "thought about it" but was wary of insider-trading
  exposure. **Genuinely live and unresolved: continue watching for formal
  confirmation, denial or a specific mechanism**, though it has now gone three
  straight editions with no new development — lower priority than the items
  below unless something surfaces unprompted.
- **The NVIDIA/Huang governance thread — RESOLVED (the 10-Q question) at
  edition 81, with a significant new compensation disclosure.** Nvidia's 10-Q
  was finally **filed Wednesday 9 December 2026** (EDGAR accession
  0001045810-26-000101, period of report 25 Oct 2026), closing a multi-edition
  open thread; a related NT 10-Q (filed 4 Dec) and an 8-K (filed the same day
  as the 10-Q, accession 0001045810-26-000100) were also confirmed via direct
  EDGAR lookup. **The 8-K discloses compensation consequences of Jensen
  Huang's since-reversed 11 Nov resignation** (a Code of
  Conduct/conflict-of-interest violation, per the filing's own language):
  his base salary is cut to **$1** and he is barred from any cash incentive
  plan or new equity awards through the end of fiscal 2028 (including the
  normal March 2027 compensation cycle), on top of forfeiting approx. **$189m**
  of unvested equity at the time of his resignation. CFO Colette Kress and
  three other EVPs (Nicholas Parker, Debora Shoquist, Timothy Teter) each
  received **$15m** retention RSUs (vesting quarterly over two years,
  effective 8 Dec); Kress separately received a **$250k** cash stipend plus a
  **$20m** RSU grant in recognition of her November interim-CEO service.
  **Background (settled history, do not re-derive):** Huang resigned
  effective 11 Nov 2026, was reinstated as President/CEO/Board director 23
  November 2026; Q3 FY2027 results (17 Nov) crushed consensus; Teter's
  (Nvidia's GC) own closed-door testimony (2 Dec) reportedly contradicted
  Huang's account of who oversaw export-control compliance; Huang testified
  PUBLICLY before the Senate Banking Committee on 3 December, saying he
  believes Nvidia chips "are being smuggled" and is "not sure" he still holds
  a security clearance; the committee voted to authorize a subpoena of
  Commerce Secretary Howard Lutnick. **NEW at edition 81: Lutnick's planned 17
  December appearance is now a disputed format** — originally billed as a
  closed-door sworn transcribed interview, Lutnick has since pushed publicly
  for an open hearing instead; Commerce says he intends to testify publicly,
  but the Committee has not confirmed the change as of edition 81's cutoff.
  **Still genuinely open for edition 82:** the Lutnick hearing-format dispute;
  any market/analyst reaction to the 10-Q's actual contents beyond the
  compensation 8-K; any further formal Nvidia or White House response to
  continued congressional scrutiny.
- **Closed thread (edition 72) — ADI's Tue 24 Nov -17.37% plunge now has a
  driver: a beat overshadowed by flat Q1 FY27 guidance, a margin shortfall
  and a much higher FY27 capex plan.** Not re-checked since edition 72 (an
  older closed thread).
- **Closed thread (edition 72), updated through edition 81 — the HP/Dell/
  Workday/Rubrik cluster's post-earnings drift continues with NO confirmed
  driver for Dell or Rubrik across now SIX (Dell) and FIVE (Rubrik) editions
  of dedicated search.** Wednesday 9 Dec: Dell **+3.51%** to $354.01 (a sixth
  straight session with no confirmed driver despite a dedicated EDGAR 8-K
  check — only a routine 10-Q filed 8 Dec was found, no 8-K); Rubrik
  **-8.53%** to $109.57 (a fifth straight unexplained session, reversing
  Tuesday's +8.44%) — EDGAR showed no new 8-K, only a cluster of routine Form
  144 insider-sale notices (including one from co-founder/CTO Arvind
  Nithrakashyap, approx. $7.68m, filed 8 Dec) that do not constitute a
  material-news explanation. **Do not re-derive either company's core
  earnings figures (settled); the open question for edition 82 is whether
  Dell's or Rubrik's moves ever acquire a confirmed catalyst, or remain
  permanently unexplained** — this is now the single longest-running
  unresolved single-stock thread in the report's history.
- **Rubrik (RBRK) Q3 FY2027 thread — see the HP/Dell/Workday/Rubrik cluster
  entry above for the latest unexplained moves; core figures (settled, do not
  re-derive): revenue $461.5m (+32% y/y) beating consensus, non-GAAP EPS
  $0.27, raised full-year guidance.** No December-2026-dated analyst action
  on Rubrik has been found through edition 81.
- **RESOLVED at edition 77, unchanged and not re-touched at editions 78-81 —
  MongoDB's and NetApp's own Q3/Q2 FY2027 reported figures**, recovered via a
  direct SEC EDGAR CIK-based 8-K lookup. **This remains the proven, reusable
  fix for this exact failure mode; use it FIRST, not as a fallback.** Edition
  81 reinforced this further, using the EDGAR-CIK-first approach successfully
  for NINE separate companies in one edition (Nvidia, Broadcom, Synopsys,
  AeroVironment, Chewy, Perma-Pipe, Photronics, Campbell's, plus confirming
  the absence of new 8-Ks for Dell and Rubrik) — the technique scales cleanly
  to a dense multi-name earnings morning.
- **Salesforce (CRM) Q3 FY2027 thread — CLOSED at edition 79; the four-session
  post-earnings losing streak ended Monday 7 Dec (essentially flat).** Core
  figures (settled, do not re-derive): revenue $11.6bn (+13% y/y), non-GAAP
  EPS $4.14, reported Wednesday 2 December after close; Q4 guidance
  $12.14-12.29bn revenue, below Street. CRM fell a further -4.70% to $174.77
  on Wednesday 9 Dec with no company-specific news found — consistent with a
  broader tech pullback, not a revival of the original post-earnings thread.
  No further dedicated tracking needed unless a new company-specific driver
  surfaces.
- **The quantum-computing/cybersecurity-rotation thread — Wednesday (edition
  81) broke its own newly-established "real catalyst" pattern from edition 80
  with a sharp, uncorrelated-with-Tuesday reversal and no confirmed driver
  for either leg.** Tuesday (edition 80): a genuine, sourced catalyst
  (SailPoint's Q3 FY27 beat plus a Mizuho sector price-target round) lifted
  Fortinet +9.60%, Cloudflare +3.78%, Palo Alto +3.51%, SailPoint itself
  +11.12%, while quantum names (IonQ, Rigetti) were roughly flat. **Wednesday:
  the entire cybersecurity cohort reversed hard** (Fortinet -4.74%, Cloudflare
  -7.02%, Palo Alto -3.23%, SailPoint -8.59%) with **no company-specific or
  sector catalyst found for the reversal itself** despite a dedicated search,
  while quantum names (IonQ +3.61%, Rigetti +3.29%) extended modest,
  also-uncatalyzed gains. **Lesson reinforced yet again, now with a fourth
  distinct shape:** even a session with a genuine, sourced catalyst for one
  leg's move does not reliably predict whether that move holds the next
  session — continue verifying each leg fresh every session with no default
  assumption of either a hold, a continuation, or a reversal.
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
  demand +0.3% m/m / +6.5% y/y; core +0.5% m/m / +4.9% y/y. **Next PPI
  release: 15 December 2026 — now a live, approaching item (5 days out as of
  edition 81's date).**
- **September and October 2026 jobs reports — both closed threads:**
  September: nonfarm payrolls +29,000; unemployment 4.2%. October: nonfarm
  payrolls +165,000 (later revised to +144,000), unemployment 4.1%.
- **RESOLVED at edition 78, not re-touched at 79-81 — November 2026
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
- **Weekly initial jobless claims: week ended 28 Nov printed 181,000** (vs.
  approx. 195,000 consensus; a 57.5-year low per Reuters), released Thursday
  3 December, 4-week moving average approx. 194,000 — unchanged since
  edition 78, no new data fell inside editions 79, 80 or 81's windows.
  **Next release (week ended 5 Dec) is due Thursday 10 December 2026**
  (confirmed arithmetic: `date -d "2026-12-10" +%A` = Thursday) — falls just
  past edition 81's own cutoff; genuinely live and pending for edition 82.
  DOL's own site continues to return HTTP 403 on direct fetch (not retried
  fresh at edition 81 since no new data was due in-window); Trading Economics
  and investinglive.com remain the reliable aggregator workaround.
- **University of Michigan FINAL November 2026 consumer sentiment — closed
  thread as of edition 69.** Headline Index **51.5**.
- **November 2026 Conference Board Consumer Confidence — closed thread as of
  edition 71.** Headline **103.3**.
- **RESOLVED at edition 77, not re-touched since — November 2026 ADP
  National Employment Report:** +76,000 private-sector jobs. Superseded by
  December's report cycle; dropped granular tracking.
- **MBA weekly mortgage applications — STILL unresolved for the week ended 4
  December, despite a dedicated search attempt at edition 81.** The week
  ended 27 November data (total -3.6%, purchases +2%, refinance -13%) remains
  the last confirmed reading. The week-ended-4-Dec release was due Wednesday
  9 December 2026 (inside edition 81's own window) but **no coverage of it
  was found by any outlet searched** — genuinely unverifiable this edition,
  not merely not-yet-due as at edition 80. Try again at edition 82; if it
  remains unfindable for a second straight edition, consider trying mba.org
  directly again despite its prior HTTP 403 history, since the standard
  aggregator path has now failed once too. Separately, the most recent 30-year
  fixed mortgage rate reading found (Mortgage News Daily, approx. 3 Dec) was
  7.28%, a 3-week low — not re-checked at edition 81.
- **General principle for everything still live: do not assume a routine
  macro-calendar fact from memory or from the prompt's own framing — verify
  it fresh from a primary source every edition, exactly like any other data
  point, until an entry below is marked SETTLED.** Per-bank status as of
  edition 81 (all re-verified fresh where a decision fell inside the window;
  no contradictions found against the December monthly audit completed at
  edition 75):
  - **Federal Reserve:** target range **4.00%-4.25%**, hiked 25bp 9 Dec 2026
    (see the dedicated SETTLED entry above for the full decision record).
    Next meeting **26-27 January 2027**.
  - **Bank of Canada:** **SURPRISE 25bp hike to 2.75%** on 9 Dec 2026,
    confirmed directly via bankofcanada.ca (independently fetched by two
    research passes) — a genuine surprise versus Desjardins' 4 Dec preview,
    which had expected a hold through 2027. Full statement body/opening
    remarks text was not retrieved this edition (only the headline decision
    confirmed); try for the rationale at edition 82 if useful. Next decision:
    **27 January 2027**, per the Bank's own published 2027 schedule.
  - **Bank of Japan:** current rate approx. **1.25%**. Most recent decision a
    HOLD (29-30 Oct 2026, 8-1 vote). Next meeting **17-18 December 2026**.
  - **Bank of England:** rate **4.00%**, hiked 25bp 5 November 2026 (8-1
    vote). Next decision **17 December 2026** ("Super Thursday").
  - **European Central Bank:** rate complex (deposit facility 2.50%, main
    refi 2.65%, marginal lending 2.90%) **SETTLED**; next Governing Council
    meeting **16-17 December 2026**. A specific "17 Dec/13:15 UTC" timing
    reference found at edition 79 remains secondary-sourced only (a market
    blog), not primary-confirmed.
  - **Bank of Canada:** see above — resolved at edition 81.
  - **Reserve Bank of Australia:** held at **4.85%** (7-8 Dec 2026, unanimous,
    resolved at edition 80). **Next meeting: 8-9 February 2027**, newly
    confirmed directly via rba.gov.au's own calendar at edition 81 (decision
    2:30pm AEDT 9 Feb, media conference 3:30pm, minutes 23 Feb) — closes the
    open gap from edition 80.
  - **Swiss National Bank:** current rate 0.00%, SETTLED. Next assessment
    **10 December 2026** — falls just past edition 81's own cutoff; genuinely
    pending for edition 82.
  - **Norges Bank:** current rate **4.50%**. Next full decision **17
    December 2026**, reconfirmed directly via norges-bank.no at edition 79.
  - **Riksbank:** current rate **2.00%**, hiked 25bp 4 November 2026. Policy
    meeting **15 Dec 2026**, rate announcement/Monetary Policy Report
    **16 Dec 2026, 09:30**, press conference 11:00 — resolved at edition 80,
    not re-touched at 81.
  - **Banxico — the rate and vote remain primary-source confirmed; the
    next-decision date remains unresolved for a TWENTY-THIRD straight
    edition.** Banxico cut its overnight interbank rate 25bp, from 6.50% to
    6.25%, decision dated 5 November, 3-2 vote — primary-confirmed. A
    secondary aggregator (MNI Markets calendar), echoed by a BBVA Research
    2026 calendar, continues to point to approx. **17 December 2026** as the
    next decision, unconfirmed. **Edition 81's fresh attempts (banxico.org.mx's
    own calendar search tool again, plus a Spanish-language search for
    "Banxico calendario 2027.pdf") both returned empty again.** Try yet
    another retrieval path at edition 82 — e.g. a direct search of Banxico's
    annual "Anexo" publication-schedule PDF via a different query phrasing,
    or a secondary Mexican financial-press (El Economista, El Financiero)
    calendar rather than an English-language aggregator.
  - **Government funding/shutdown status — STILL THE SINGLE MOST URGENT LIVE
    ITEM; escalated further at edition 81, now genuinely in the balance.**
    H.R. 6500 expires **Friday 11 December 2026 — now just ONE day away** as
    of edition 81's date (10 Dec). Wednesday: the **House passed, 344-74**,
    a narrower continuing resolution extending funding to **19 March 2027**,
    bundled with full-year FY27 funding for the Legislative Branch and
    MilCon-VA (confirmed via appropriations.house.gov). **Hours later the
    Senate's own broader package** (the stopgap plus the farm bill, FY27 NDAA
    and Iran-war-powers guardrails) **failed a procedural vote by a rough
    50-45 margin**, after Democrats objected they lacked bill text on the
    Iran-war-powers language (consistent secondary reporting: The Hill,
    NBC News). As of Wednesday's close, none of the 12 regular FY2027
    appropriations bills is law; the House has passed 3, the Senate none; no
    reconciliation path between the two chambers' approaches was visible by
    cutoff. **Check first, every edition, until resolved — this is now a
    live lapse risk with essentially no time left.**
- **China September 2026 CPI/PPI and October 2026 PMI — both RESOLVED, closed
  threads.**
- **China Q3 2026 GDP — RESOLVED at edition 45, closed thread.**
- **New Mexico v. Meta — the $25bn civil-penalty ruling remains substantially
  clarified but Meta's formal notice of appeal remains unconfirmed; low
  priority, not touched at 74-81.**
- **Calendar-awareness item: "equities-open, bonds-closed" US holidays need an
  explicit check every time they land in the window.** Columbus Day, Veterans
  Day, Thanksgiving and its Friday half-day are all now resolved/closed
  history. **No new US holiday fell inside editions 79, 80 or 81's windows.**
  The DST transition remains resolved/settled. Christmas (25 Dec 2026) is now
  fifteen days out — worth a dedicated half-day-schedule check (likely
  Wednesday 24 Dec) once inside approx. one week.
- **The vendor-retroactive-revision trap (Brent/Henry Hub/DXY snapshot
  artifacts, resolved at edition 80) did NOT recur at edition 81 — Wednesday's
  vendor gaps on Brent, gold and silver were each independently re-examined
  and found to be GENUINE disagreements, not intraday-snapshot artifacts.**
  Wednesday 9 Dec: WTI $82.30/$81.71 (Investing.com/Yahoo, a small approx.
  0.7% gap, ordinary close-timing noise); Brent $89.70/$87.64 (a genuine
  approx. 2.3% gap — Tuesday's own anchors matched exactly across both
  vendors, ruling out a contract-month mismatch, so this is a real, unresolved
  disagreement, not a snapshot artifact); Henry Hub $3.694/$3.681 (vendors
  agreed closely, approx. 0.35% apart, still front-month NGF7 January, no
  roll due until approx. 29 Dec); gold $3,847.50/$3,810.90 (a genuine approx.
  1% gap on the SAME Feb-2027 contract for both vendors — ruling out the
  roll-artifact explanation that resolved earlier gaps); silver $46.925/
  $45.690 (approx. 2.7% gap; even Tuesday's own anchors disagree between
  vendors now, so the prior roll-related gap has evolved into a persistent
  timing disagreement rather than resolving); LME copper (westmetall.com)
  cash $12,195.00/t (+0.82%), 3-month $12,265.00/t, no confirmed driver.
  **Updated lesson: the snapshot-artifact explanation from edition 80 was
  real but not universal — treat each edition's vendor gap on its own merits,
  checking the PRIOR day's anchor match (as edition 80 taught) as one
  diagnostic step, not an automatic resolution.** Continue expecting any of
  these instruments to disagree, revise, or surface a new flavor of
  vendor-side inconsistency at any edition; disclose as a vendor data-quality
  issue, not a reader-facing correction.
- **FX cross-vendor status: edition 81 found DXY agreeing closely across
  vendors (resolving/not recurring Monday's split), while the "Yahoo is the
  FX outlier" pattern recurred clearly on all three major crosses.** DXY:
  Investing.com 104.60 vs. Yahoo 104.59 (both -0.14%) — close agreement, with
  Trading Economics' own narrative (an intraday spike to approx. 105.2,
  highest since March 2025, fading into the close) corroborating the
  qualitative shape. EUR/USD: Investing.com +0.23% to 1.0889 vs. Yahoo -0.05%
  to 1.0866 — a sign-flip disagreement, the sharpest form of the Yahoo-outlier
  pattern seen yet. GBP/USD: Investing.com +0.28% vs. Yahoo +0.14% — same
  direction, Yahoo smaller magnitude. USD/JPY: Investing.com +0.17% to 161.03
  vs. Yahoo +0.25% to 160.73 — Yahoo again the outlier, though this time on
  the high side. **Working guidance for edition 82 onward unchanged: continue
  checking all vendors fresh every edition; Yahoo has now been the FX-crosses
  outlier in five of the last seven editions tracked (76-78, 80 partially,
  81) — a strong enough pattern to flag by default when drafting, though
  never strong enough to skip the fresh check.**
- **The CBOE delayed-quotes feed's failure pattern logged a SIXTH straight
  clean read at edition 81, using the identical access pattern that worked at
  editions 76-80** — browser User-Agent + Referer header, plus capturing and
  resending the feed's Cloudflare bot-management cookie across its redirect,
  via a raw `curl` call (WebFetch cannot set custom headers or a cookie jar).
  Updated failure history: clean 55-58, recurred 59, clean 60-63, recurred
  64, clean 65-68, recurred 69, clean 70, total Cloudflare block 71, clean
  72, CloudFront block 73, clean-via-new-redirect 74, clean-via-User-Agent/
  Referer-headers 75, clean-via-UA/Referer-headers-plus-cookie-capture 76,
  **clean via the identical 76 approach for 77, 78, 79, 80 AND 81** — now six
  straight editions with the exact same method working, extending the
  longest unbroken streak for a single access pattern on record for this
  feed. Edition 81's session (Wednesday 9 Dec close, all `last_trade_time`
  confirmed same-day): VIX 20.73 (-5.04%), VIX9D 21.69 (-7.19%), VIX3M 22.08
  (-3.24%), VIX6M 23.18 (-2.15%), VVIX 99.33 (-1.44%), SKEW 137.02 (-5.68%).
  **The term structure flipped from Tuesday's backwardation into normal
  contango** (VIX &lt; VIX9D &lt; VIX3M &lt; VIX6M) for the first time this
  stretch — the intraday path (open 21.75, high 23.33 ahead of the 2pm ET
  Fed decision, low 20.47, close 20.73) shows a classic pre-event hedging
  build followed by a post-decision vol crush.
- **The Yahoo Finance duplicate-volume data-quality issue (first logged
  edition 65, recurred edition 67) was not specifically retested at editions
  74-81** — out of scope again, bypassed in practice by always computing %
  change from price levels by hand regardless.
- **Treasury par yields: a genuine fix found at edition 81 after two straight
  editions of FRED staleness.** FRED's DGS2/DGS10/DGS30 series remained stuck
  at the 8 December print for a second straight edition (confirmed stale),
  but **home.treasury.gov's own official daily par-yield-curve table supplied
  a genuinely fresh 9 December observation** (2yr 4.78%, 10yr 4.92%, 30yr
  5.31%, all down from 8 Dec's 4.83%/5.01%/5.38% — internally consistent with
  a "yields fell across the curve despite the hike" narrative, and
  cross-checked qualitatively against Trading Economics' own description of
  the 10-year swinging to an intraday low near 4.96% before rebounding).
  **NEW STANDING GUIDANCE: when FRED's own series looks stale (an observation
  bit-for-bit identical to an already-published prior print), try
  home.treasury.gov's own daily par-yield-curve table directly as a
  first-class alternate primary source, not just a fallback — it worked
  cleanly at edition 81 where FRED did not, with no need for the
  realtime_start/realtime_end metadata workaround edition 80 had recommended
  trying.**
- **A markup-correctness self-check (`grep -n '</td><sup'`) caught three
  instances of an invalid-table-structure trap at edition 54, before
  rendering.** Editions 55 through 81 all ran the same proactive check and
  found **ZERO instances for a TWENTY-SEVENTH consecutive edition.**
- **A DIFFERENT markup-correctness trap was actually caught (and fixed) at
  edition 81 itself: combining two citation numbers inside ONE `<sup
  class="ref">` tag.** The hard rule ("each citation number gets its own
  `<sup class="ref">[n]</sup>` tag — never combine brackets in one sup tag")
  was already documented, but edition 81's first draft violated it in nine
  places (one `[4][6]` instance in Section 3 prose, and eight `[14][15]`
  instances in the Section 4 commodities/FX table) while drafting multi-source
  table cells quickly. `check_refs.py`'s regex only matches a single
  `[n]</sup>` pattern per tag, so these citations silently failed to register
  as "used," surfacing as a false "listed in the annex but never cited"
  warning for sources [6], [14] and [15] even though all three were genuinely
  used in the prose/table. **Caught and fixed before rendering** by
  splitting each combined tag into separate consecutive `<sup
  class="ref">[n]</sup>` tags. **Reinforced lesson: this trap is most likely
  to recur specifically in a commodities/FX table where each row cites both
  a primary and a secondary vendor — budget a dedicated visual/grep check for
  `][` immediately following a `[` inside a sup tag whenever drafting a table
  with paired-vendor citations.**
- **The CFTC Asset-Manager-vs-Leveraged-Funds grouped-bar chart — still no
  new data at edition 81; confirmed via a direct Socrata API query that no
  report newer than the 1 December report date exists yet.** The next report
  (covering 8 December futures data) remains expected around 11 December
  2026 — now very likely edition 82's window given how close that date now
  is. No third chart was used at edition 81 either (nothing new to chart;
  the day's dominant stories were earnings- and policy-driven rather than
  positioning-driven). For reuse once fresh data lands, the 1 Dec report's
  full asset-manager-vs-leveraged-funds breakdown by category (captured at
  edition 80) remains the most recent baseline: ES (open interest 2,093,279)
  asset-mgr long/short/spread 1,151,873/220,517/137,871, leveraged funds
  181,845/430,205/54,705; NQ (OI 311,327) asset-mgr 119,316/36,902/4,449, lev
  funds 52,709/70,770/8,441; RTY (OI 452,051) asset-mgr 138,285/122,749/
  30,769, lev funds 100,472/131,640/20,501.
- **The "named secondary outlet's own claim can be flatly wrong" trap family —
  reinforced again at edition 81 in a new shape: a search-engine result can
  surface genuinely mismatched-year or mismatched-day content that reads as
  current.** The derivatives research pass found multiple search results for
  "Fed decision reaction" that were, on close inspection, describing the
  **10 December 2025** meeting (a full year earlier, a cut to 3.50%-3.75%) —
  caught via internal vote/date details in the article text, not the headline
  date alone. Similarly the equities pass found and explicitly excluded a
  "VIX closed 16.93 Tuesday Dec 9" result that was 2025 data, and discarded a
  conflicting prior-day (Dec 7/8) index-level claim from a secondary outlet
  (Anadolu Agency reported a S&amp;P close of 7,209.54 for Dec 8, inconsistent
  with edition 80's own already-published Dec 8 close of 7,257.08). **NEW
  REUSABLE TECHNIQUE, confirmed at edition 81: cross-check a fresh wire's own
  reported point-change against the PRIOR EDITION's own already-published
  close by simple arithmetic.** Edition 81 verified all four indices this way
  (e.g. S&amp;P: edition 80's published 7,257.08 close + AP's reported +0.99
  points = 7,258.07, matching AP's own reported Dec 9 close exactly; same
  exact-match result held for the Dow, Nasdaq and Russell 2000) — this both
  confirmed the AP wire figures with high confidence AND correctly flagged
  the Anadolu figure as the contaminated one, without needing an extra fetch.
  **Add this to the standard verification toolkit: whenever a fresh wire
  reports both a level and a point-change, checking that arithmetic against
  the previous edition's own published prior-day close is a cheap,
  high-confidence corroboration step, and doubles as a tiebreaker when two
  secondary sources disagree on the prior day's level.**
- **A megacap multi-name earnings cluster producing genuinely uncorrelated
  reactions is a standing, repeated pattern — track the actual outcome each
  time rather than assuming either pattern by default.** Edition 81 added a
  clean example of the OTHER pattern: Broadcom's beat-and-raise (+2.73% AH)
  and Synopsys's post-earnings extension (+8.94%) were both unambiguously
  positive reactions to clean beats, while Photronics' in-line results but
  cut guidance drove a sharp -22.92% decline — a mix of correlated-to-the-news
  outcomes this time, in contrast to Dell's and Rubrik's parallel but
  completely unexplained moves the same session.
- **New production lesson from edition 53, with further data points at
  editions 76-80 and a NEW failure shape caught at edition 80 (the "phantom
  stranding" pattern): CSS multi-column (`.cols3`/`.cols2`) pagination under
  Chromium print-to-PDF can strand ANY of Annex A, B or C, and the
  highest-leverage fix varies by edition.** **Edition 81 needed only ONE
  substantive render to converge to 4 pages** — the easiest edition since 77
  — with sections 1-6 ending cleanly on page 3 and the annex opening a clean
  page 4 (the standard non-spillover case, forced pagebreak kept). Two small
  non-layout fixes were made and verified with quick re-renders before
  finalizing (page count held at 4 both times): a wording imprecision in the
  XLU flat-close description, and an arithmetic slip on Banxico's
  consecutive-edition count (see the dedicated Standing Facts entry on
  streak-count arithmetic below). `column-fill`'s default (`balance`) remains
  the right choice; the `auto` experiment from edition 60 remains reverted.
- **NEW at edition 81 — a carried-forward "Nth straight edition" streak count
  is itself a figure that needs careful arithmetic, not just incrementing
  from memory, and is as error-prone as any other number in the document.**
  Edition 81's first draft mis-stated Banxico's unresolved-decision-date
  streak as a "24th straight edition" when cross-checking against edition
  80's own spec text (which explicitly said "a TWENTY-SECOND straight
  edition as of edition 80") shows it should have been the 23rd. Caught and
  fixed before finalizing, verified via a quick re-render (page count
  unaffected). **Lesson: whenever carrying forward a streak count, re-derive
  it by adding exactly one to the PRIOR edition's own stated count — do not
  trust a remembered or re-estimated figure, and do not assume the new
  edition's own research-pass language (which may itself miscount) is
  correct without this cross-check.**
- **The VIX feed's thin-series-stale bug status, updated through edition 81:
  clean 55-58, recurred 59, clean 60-63, recurred 64, clean 65-68, recurred
  69, clean 70, total Cloudflare block 71, clean 72, CloudFront block 73,
  clean-via-new-redirect 74, clean-via-User-Agent/Referer-headers 75,
  clean-via-UA/Referer-headers-plus-cookie-capture 76, clean via the
  identical approach 77, 78, 79, 80 AND 81.** Continue the manual-calculation
  discipline unconditionally; edition 81's own hand-computed percentages
  matched the feed's displayed fields exactly, with same-day `last_trade_time`
  confirmed throughout.
- **A markup-correctness trap, logged at edition 47: a `<sup class="ref">`
  citation tag placed immediately after a table row's last `</td>` but still
  inside the `<tr>` is invalid table structure.** `check_refs.py` will NOT
  catch this. **Always nest every `<sup class="ref">` tag inside a
  `<td>...</td>` pair.** Editions 55 through 81 all ran the same proactive
  grep and found zero instances, a TWENTY-SEVENTH consecutive clean sweep.
- **Dollar price targets on non-headline analyst actions are frequently
  unobtainable even when the rating direction is clear.** Editions 58
  through 81 all found zero verifiable analyst actions specifically on
  NVDA/AMD/AVGO (now a TWENTY-FOURTH straight edition for that trio, despite
  edition 72 breaking the dry spell for ADI specifically and Goldman's own
  Micron upgrade at edition 77 landing without a disclosed dollar target).
- **Single-aggregator-only movers lists need individual verification, not
  bulk acceptance — and a research pass's clean negative result needs the
  same scrutiny.** This discipline has caught numerous fabrications and
  errors across editions 49-80. **Edition 81 continued it**, independently
  re-verifying each earnings-cluster and chip-sector ticker via stockanalysis.
  com history tables (and SEC EDGAR for the underlying filings) rather than
  bulk-accepting one aggregator's list, and it also caught the NET/TSLA
  near-miss-price pair (see the dedicated header-trap entry above) through
  this same per-ticker discipline.
- **The edition-49 "forward-looking calendar aggregator" trap remains closed
  as a general pattern.** Not specifically retested at editions 74-81 (no
  new instance surfaced unprompted either).
- **The 2-year Treasury yield conflict from edition 36 remains resolved
  historically — the dedicated Treasury-par-yields entry above has the full,
  current account of this edition's live reconciliation status.**
- **Cross-check every inline `[n]` reference against Annex C (and vice versa)
  programmatically. Run `check_refs.py` before, not just after, calling it
  done.** Editions 33 through 81 have all run clean (or clean after quick
  fixes). **Edition 81 landed 25/25 clean** after fixing the combined-sup-tag
  trap described above (which had produced a false 22/25 inline/source split
  with three "unused" false positives) — re-run `check_refs.py` after every
  fix, not just once at the end, exactly as done this edition.
- **Run `grep -c '~' briefing.html` before rendering (expect 0) — write
  "approx." from the start.** Editions 29 through 81 have all rendered with
  zero stray tildes on the first draft, bar editions 56, 57 and 79. Edition
  81's first draft had zero stray tildes, extending the current clean streak
  to two (80-81) since edition 79's single instance.
- **Movers-chart outlier capping:** cap only when the ratio between the
  largest and second-largest mover crosses approx. 5x. Edition 81's ratio
  (AVAV +33.84% vs. CHWY +28.25%, approx. 1.20x) was comfortably under
  threshold — no capping needed in any edition since 45.
- **NEW at edition 81 — a tightly-clustered small-magnitude sector panel can
  need a taller figsize than the working 1.55in baseline, even though that
  baseline has held for 33-plus straight editions.** Edition 81's 11-sector
  panel had five same-signed bars (Health Care, Cons. Staples, Cons.
  Discretionary, Comm. Svcs, Financials, all between -0.30% and -0.70%)
  clustered in a narrow band, which produced visibly cramped/overlapping
  value-label text at the standard figsize `(9.8, 1.55)`. Bumping the height
  to `(9.8, 1.75)` (pad_frac unchanged at 0.30) resolved it cleanly on the
  first re-render, with no knock-on page-budget cost. **New guidance: when
  four or more bars of the same sign cluster within a narrow band (roughly
  &lt;0.5 percentage points of spread), default to figsize height 1.75in for
  the sector panel instead of 1.55in; otherwise keep 1.55in as the baseline.**
  The movers chart (figsize `(9.8, 1.95)`, pad_frac 0.22) needed no
  adjustment this edition.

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
  case.
- **Dates in the body: `dd MMM yyyy`.** Zero-padded day, three-letter month,
  four-digit year — `04 Dec 2026`, never `4 December 2026` and never `Dec 4`.
  A range inside one month states the month once: `03–04 Dec 2026`. A table's
  Date column may drop the year where every row is in the current year; the
  `dd MMM` order never changes.

  **The masthead is excluded and keeps its long form.** The `<h1>` and the
  `.meta` line beneath it — edition date, window, research cutoff, edition
  number — continue to read `Thursday 10 December 2026` exactly as the header
  rule above requires. That rule and this one do not conflict: the masthead is
  the long form, everything in sections 1-6 and the annexes is `dd MMM yyyy`.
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
  Editions 54 through 67, 69 through 78, 80 and 81 all omitted the box.
  Edition 79 used the box (the first since edition 68) to correct edition
  78's published claim that Huang's House testimony transcript "remains
  unreleased," which was wrong.
- **All sector and ETF material belongs to Section 1 — by request since
  edition 49.** Section 1 keeps its snap-grid tiles and recap paragraph and
  gains the sector-ETF chart plus the narration of how each sector did in
  the session. **Section 2 is purely single-stock**.
- **Section 3 carries a central-bank policy-rate table.** Columns: **Central
  bank | Policy rate | Last change | Next decision**. The Fed goes first,
  then whichever of the BoE, BoJ, ECB, SNB, Norges Bank, Riksbank, RBA, BoC
  and Banxico the window actually touches — eight to ten rows is the working
  range. Editions 54 through 81 have all run the same full 10-row table.
  Banxico's next-decision date remains the table's one unavailable-by-
  primary-source cell, now for a twenty-third straight edition.
- **Charts: two fixed, a third only when earned — changed at edition 49.**
  The **sector-ETF performance chart always goes in Section 1**, and the
  **single-stock movers bar always goes in Section 2**. Neither may
  duplicate a table. A **third chart is allowed only when positioning or
  volatility is genuinely the day's dominant story** and goes in the section
  it belongs to. Editions 66-77 did not use a third chart; edition 78 did
  (the CFTC positioning chart). **Editions 79, 80 and 81 did not use one** —
  no fresh CoT data fell inside any of their windows, and each edition's VIX
  moves were better served in prose given the other, more dominant
  storylines. **The next CFTC-data opportunity is very likely edition 82**,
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
  through 81.
- Where sources disagree, use the more authoritative one **and** disclose
  the disagreement. AP's "How major US stock indexes fared" and the Reuters
  market wrap are normally the most reliable for index closes — but check
  they're actually indexed for the target date before relying on them. The
  AP-wire-via-aggregator-mirror pattern (krmg.com, lanacion.com.ar, wtop.com,
  etc.) worked directly again at edition 81, cross-checked against
  SPY/QQQ/DIA/IWM ETF tracking AND against arithmetic consistency with the
  prior edition's own published close (see the dedicated Standing Facts
  entry on this new technique) — no disagreement found by any of the three
  checks.
- Watch for date confusion: aggregators routinely republish the prior
  session's data under the current date, and search-engine results can
  surface a different YEAR's coverage of what looks like the same calendar
  date (edition 81 caught both a 2025-dated VIX figure and a 2025 Fed-meeting
  reaction being surfaced for "December" searches — see the dedicated
  Standing Facts entry). Always check a dated article's own claimed
  magnitude AND direction, and its stated YEAR, against the underlying
  price-history table or primary filing, not just its date. Treat ANY
  surprising secondary claim as needing a genuine, thorough verification
  attempt before either accepting or rejecting it.
- Run a dedicated verification pass on any figure two research passes
  disagree on, or any single surprising/highly-consequential finding, before
  publishing. **Edition 81 applied this to the Fed/BoC decisions themselves**
  (independently re-fetched by two separate research passes landing on
  identical primary-source text), **to the IEEPA/SCOTUS claim** (chased all
  the way to the Court's own slip-opinion PDF rather than resting on
  consistent-but-secondary coverage), **and to the Brent/gold/silver vendor
  gaps** (explicitly checking the prior day's anchor match to rule out the
  snapshot-artifact explanation before concluding each was genuine) — all
  disclosed with full reasoning rather than silently resolved.
- **Premarket is not the close, and the close is not the after-hours
  earnings reaction — and an after-hours reaction does not necessarily hold
  into the next regular session.** Edition 81 explicitly flagged
  marketrebellion.com's single-stock IV figures as mid-session/intraday, not
  end-of-day, and separately sourced Broadcom's and Adobe's own after-hours
  moves directly from a live, explicitly-timestamped AH quote (stockanalysis.
  com, 7:59pm ET) rather than assuming the regular-session close was the
  whole story on an earnings day.
- **FX cross-vendor status and the CBOE feed's failure-pattern history are
  both tracked in ONE place each under Standing Facts above.**
- **The 2-year Treasury yield conflict from edition 36 remains resolved
  historically — see the dedicated Treasury-par-yields entry under Standing
  Facts for this edition's live status.**
- Cross-check every inline `[n]` reference against Annex C (and vice versa)
  programmatically once source counts climb past approx. 30 — **and
  regardless of count whenever any table cell cites more than one source**,
  per edition 81's own combined-sup-tag near-miss. **Edition 81 landed 25/25
  clean** after fixing that trap. Re-run `check_refs.py` after every fix, not
  just once at the end.
- Run `grep -c '~' briefing.html` before rendering (expect 0). **Edition 81's
  first draft had zero stray tildes**, extending the clean streak (editions
  29-81 have all rendered clean on the first draft, bar editions 56, 57 and
  79).
- **Movers-chart outlier capping:** cap only when the ratio between the
  largest and second-largest mover crosses approx. 5x. Edition 81's ratio
  (approx. 1.20x) was comfortably under threshold.
- **When a company's actual reported earnings figures are unobtainable via a
  name search or the company's own IR site, go STRAIGHT to a direct SEC
  EDGAR CIK-based 8-K lookup rather than treating it as a fallback of last
  resort.** Edition 81 used this as the default-first method for NINE
  companies in one edition (Nvidia, Broadcom, Synopsys, AeroVironment,
  Chewy, Perma-Pipe, Photronics, Campbell's, plus confirming the absence of
  new Dell/Rubrik 8-Ks) — further reinforcing EDGAR as a reliable
  default-first approach at scale, not only a rescue technique for a failed
  search.
- **When a Federal Register document keeps truncating on a single long
  fetch (two straight editions, per edition 80's finding), retry as a
  paginated/ranged fetch of the API endpoint rather than the same long fetch
  again.** This converged cleanly on the first try at edition 81, recovering
  the USTR China notice's full text (the 25 Jan 2027 hearing date and the
  tariff-tier structure) where two prior straight-fetch attempts had failed.
- **A primary court opinion is directly fetchable when a secondary-sourced
  legal claim needs final confirmation — don't settle for "consistent
  secondary coverage" if a primary document is plausibly reachable.** Edition
  81 resolved a 20-plus-edition secondary-only thread (the IEEPA/SCOTUS
  tariff ruling) by fetching the Supreme Court's own slip-opinion PDF
  directly from supremecourt.gov and reading it via `pdftotext` — a
  previously untried technique for this report. **New reusable approach:**
  when a case name and docket number are known (or findable), try
  `supremecourt.gov/opinions/<term>pdf/<docket>_<hash>.pdf` directly rather
  than relying on secondary summaries indefinitely.
- **NEW at edition 78 — when trimming a CSS multi-column Annex block
  (`.cols2`/`.cols3`) for page budget, cut actual words/characters from the
  remaining entries, not just the count of entries.** Not needed as a fix at
  edition 81 (no page-budget pressure this edition).
- **NEW at edition 79 — before trimming a stranded Annex block any further,
  check first for bullets that merely restate a table Note cell or an inline
  prose sentence found elsewhere in the document; cut these outright rather
  than just shortening their wording.** Not needed at edition 81.
- **NEW at edition 80 — a "phantom stranding" (only a small trailing element
  falls to the next page despite ample visible white space remaining) is a
  DIFFERENT failure shape from a genuinely overflowing column block, and
  needs a correspondingly smaller fix.** Not needed at edition 81 (no
  overflow at all this edition — the standard non-spillover case).
- **NEW at edition 81 — a tightly-clustered small-magnitude sector-ETF panel
  may need a taller figsize (1.75in vs. the 1.55in baseline) for label
  clarity; see the dedicated Standing Facts entry and Production Notes
  below.**

## Known-hard-to-source (expect to mark unavailable, or use the workaround below)
- **VVIX, VIX9D, VIX6M, SKEW, MOVE index, CBOE daily put/call ratio:** try
  CBOE's own `cdn.cboe.com` (redirects to `cdn-api.cboe.com`) delayed-quotes
  JSON endpoint first, under the `quotes/` path with a leading underscore
  (e.g. `_VIX.json`). The feed's exact failure/access pattern keeps changing
  edition to edition — see the dedicated Standing Facts entry for the
  current (cookie-capture via raw `curl`, not WebFetch) behavior, clean for
  a sixth straight edition at 81. **Edition 81's own session (CBOE feed,
  Wednesday 9 Dec close):** VIX 20.73 -5.04%, VIX9D 21.69 -7.19%, VIX3M 22.08
  -3.24%, VIX6M 23.18 -2.15%, VVIX 99.33 -1.44%, SKEW 137.02 -5.68%. The term
  structure flipped from Tuesday's backwardation into normal contango for the
  first time this stretch, following a pre-Fed-decision hedging spike and a
  post-decision vol crush.
- **Dated GICS 11-sector tables / same-day sector performance:**
  Stockanalysis.com's ETF price-history pages return same-day closing price
  and % change for the SPDR Select Sector ETFs — the standing default.
  **Edition 81 fetched all 11 directly again** (5 of 11 closed higher).
  Materials (XLB) +1.27% and Industrials (XLI) +1.09% led (a post-Fed
  cyclical bid); Health Care (XLV) -0.70% and Consumer Staples (XLP) -0.64%
  lagged worst; Utilities (XLU) closed at an identical $43.72 to Tuesday
  despite a genuinely distinct session (open/high/low/volume all differed),
  a 0.00% day-over-day change — a minor data-quality curiosity, not a
  stale-republish red flag, since the rest of the day's OHLC data was
  distinct.
- **NYSE/Nasdaq closing breadth:** not obtainable as an official statistics
  table. The "X of 11 sectors closed higher" sector-ETF read remains the
  best available breadth proxy (**5 of 11 at edition 81**, up from 4 of 11 at
  edition 80). No constituent-level breadth figure was found at edition 81
  either.
- **Dealer gamma:** zerogex.io remains fully unusable at edition 81 (GEX
  widgets still show placeholder "--" values), extending its failure streak
  further. **Marketrebellion.com continued to give usable single-stock
  implied-volatility context** at edition 81, flagged explicitly as
  mid-session/intraday, not end-of-day: NVDA 30-day IV 66; AVGO's Dec-11-
  weekly call IV rose to 151 from 124 three sessions earlier, consistent
  with event-vol building into its after-hours earnings report. A separate
  unusualwhales.com reading and a moomoo.com "options chatter" post for AMD
  were both found to be either undated or date-contaminated (the moomoo
  post's own image-path metadata pointed to Dec 2025) — excluded rather than
  used.
- **Official CME FedWatch probabilities:** NOT attempted at edition 81 — now
  moot/dormant until the Jan 26-27 2027 FOMC meeting approaches, since the
  Dec 9 decision is now a resolved historical fact rather than a live odds
  question. Resume active tracking (DeFi Rate as the standing primary read;
  CME FedWatch's own practical failure streak stood at 38 straight editions
  through edition 79, not reattempted since) once within approx. 2-3 weeks
  of the next meeting.
- **Official CME/ICE/Comex settlement prices:** frequently unobtainable via
  direct fetch; cmegroup.com timed out again at edition 81. **westmetall.com
  (LME copper) at edition 81**: cash $12,195.00/t (+0.82%); 3-month
  $12,265.00/t — a mild bounce, no confirmed driver. lme.com itself not
  attempted again at edition 81 (consistent multi-edition HTTP 403 failure);
  copper remains single-vendor-sourced for the official settlement.
- **Official Treasury par yields:** RESOLVED at edition 81 via a new
  workaround — see the dedicated Standing Facts entry (home.treasury.gov's
  own daily par-yield-curve table) for the current status and the exact
  9 December figures.
- **CFTC CoT:** publishes with the prior Tuesday's data. CFTC's standard web
  page remains Cloudflare-challenge-blocked; CFTC's own public Socrata API
  (publicreporting.cftc.gov, dataset `gpe5-46if`) remains the reliable
  default workaround — **confirmed again at edition 81 that no report newer
  than the 1 December report date exists yet.** Next report expected around
  11 December 2026 (covers 8 December futures data) — very likely edition
  82's window.
- **GBP/USD, EUR/USD, USD/JPY, DXY cross-vendor status — see the dedicated
  Standing Facts entry.** Edition 81: DXY agreed closely across vendors;
  EUR/USD showed a sign-flip Yahoo-outlier disagreement (the sharpest form
  of this pattern yet); GBP/USD and USD/JPY both showed a smaller,
  same-direction Yahoo gap.
- **Gold/silver clean close on a non-event day:** USAGOLD remains a confirmed
  permanent standing gap, not attempted since edition 39. Edition 81 found
  BOTH gold and silver showing genuine (not snapshot- or roll-related)
  cross-vendor gaps on Wednesday — see the dedicated Standing Facts entry.
- **China CPI/PPI (monthly), China Q3 GDP, US GDP/PCE/import-export
  prices/industrial production, University of Michigan consumer sentiment,
  China's October PMI, the November 2026 Philadelphia Fed survey, Q3 2026
  GDP second estimate + corporate profits, October 2026 durable goods
  orders, the 25 Nov 2026 Beige Book, the November 2026 Richmond Fed
  Manufacturing Index, the November 2026 ISM Manufacturing PMI, the November
  2026 ISM Services PMI, and October 2026 factory orders:** all closed
  threads — see Standing Facts above. **MBA weekly mortgage applications
  (week ended 4 Dec, due Wed 9 Dec) went UNVERIFIED at edition 81 despite a
  dedicated search** — no coverage found by any outlet searched (a step
  beyond edition 80's "not yet due" status); try again at edition 82, and
  consider mba.org directly despite its prior HTTP 403 history if the
  aggregator path fails a second straight time.
- **Henry Hub natural gas:** the front-month contract remains **NGF7
  (January)**, confirmed still front-month at edition 81 — no roll yet
  (next roll not due until approx. 29 December 2026). Wednesday 9 Dec's
  move ($3.694 Investing.com / $3.681 Yahoo, both approx. +2.2%) saw the two
  vendors agree closely, an ordinary close-timing gap rather than a genuine
  disagreement.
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
  452,051. **Confirmed unchanged at edition 81** (no newer report exists
  yet); the full asset-manager-vs-leveraged-funds category breakdown for
  this same report remains captured under Standing Facts above. Next report
  due covering 8 December data, expected around 11 December 2026 — very
  likely edition 82's window.
- **Named-desk confirmation of individual index-fund passive-flow figures**
  tends to come from independent research Substacks/blogs rather than a
  sell-side desk by name — treat as citable but note it's not a
  bulge-bracket named source.
- **Analyst price targets on NVDA/AMD/AVGO:** now a TWENTY-FOURTH straight
  edition with zero verifiable actions found (editions 58-81), despite ADI
  breaking its own dry spell at edition 72 specifically and Micron (not part
  of this trio in the strictest sense, but tracked alongside it) drawing a
  Goldman upgrade at edition 77 with no disclosed dollar target.
- **Single-aggregator-only movers lists need individual verification.** See
  the dedicated Standing Facts entry for edition 81's continuation of this
  discipline, including the NET/TSLA near-miss-price catch.
- **The DOL's weekly initial-jobless-claims release document could not be
  parsed at edition 47** — DOL's own site continues to return HTTP 403 on
  direct fetch as of edition 81 (not retried fresh this edition since no new
  data fell in-window); Trading Economics and investinglive.com remain the
  reliable aggregator workaround. The week-ended-5-December figure is due
  Thursday 10 December, falling just past edition 81's own cutoff — live and
  pending for edition 82.
- **federalregister.gov's direct search interface remains blocked**
  (first logged at edition 48). **The Federal Register's own developer API
  (`federalregister.gov/api/v1`) remains the clearly-established first
  approach whenever the search UI is blocked.** **RESOLVED at edition 81: a
  document that kept truncating on a single long fetch (the USTR China
  notice, truncated at editions 79 and 80) was successfully retrieved in
  full via a paginated/ranged fetch** — confirming the 25 January 2027
  hearing date and the proposed tariff-tier structure (up to 20%/10%/exempt/
  escalation to 40%). New reusable technique for any future over-long
  Federal Register document.
- **SEC EDGAR's `cgi-bin/browse-edgar` company-search page (filtered by CIK
  and form type 8-K) is a highly reliable, fast way to confirm both WHETHER
  a company has reported on a given date and to find the accession number
  for the underlying exhibit — though a NAME search can still miss a filing
  a CIK search would find.** **Edition 81 used it as the default-first
  method for NINE separate companies in one edition** (Nvidia, Broadcom,
  Synopsys, AeroVironment, Chewy, Perma-Pipe, Photronics, Campbell's, plus
  confirming the absence of new Dell/Rubrik 8-Ks) — all found cleanly,
  further confirming the technique scales to a dense multi-name earnings
  morning, not just a single rescue case.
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
  TWENTY-THIRD straight edition as of edition 81; both banxico.org.mx's own
  calendar search tool and a Spanish-language search for "Banxico calendario
  2027.pdf" again returned nothing usable.** An aggregator (MNI Markets
  calendar), also echoed by a BBVA Research 2026 calendar, continues to
  point to approx. 17 December 2026, unconfirmed. Try yet another retrieval
  path at edition 82 — e.g. Banxico's annual "Anexo" publication-schedule
  PDF via a different query, or a Mexican financial-press (El Economista, El
  Financiero) calendar rather than an English-language aggregator.
- **Riksbank's exact December decision date: RESOLVED at edition 80, not
  re-touched at 81.** Policy meeting falls Tuesday 15 Dec 2026, rate
  announcement/Monetary Policy Report published Wednesday 16 Dec 2026,
  09:30. Closed thread; no further tracking needed.
- **A primary Supreme Court slip opinion is directly fetchable when a case
  name and docket number are known: `supremecourt.gov/opinions/<term>pdf/
  <docket>_<hash>.pdf`, readable via `pdftotext`.** New technique, proven at
  edition 81 to resolve the IEEPA/SCOTUS thread after 20-plus editions of
  secondary-only sourcing. Keep in mind for any future legal/regulatory
  thread where a specific case is identifiable.

## Production notes (technical)
- Charts: matplotlib → PNG, referenced from HTML. **Figsize should scale to
  the chart's category count, not use one fixed size for everything.** Use
  `(9.8, 1.55)` as the baseline for an 11-category sector-ETF-proxy panel —
  confirmed clean across forty-one editions total (37-43, 45-50, 52-80), but
  **NEW at edition 81: bump to `(9.8, 1.75)` specifically when four or more
  same-signed bars cluster within a narrow band (roughly &lt;0.5 percentage
  points of spread)** — edition 81's panel had five bars between -0.30% and
  -0.70% and needed the taller figsize to avoid cramped/overlapping value
  labels; the standard 1.55in baseline otherwise remains correct. **Default
  to pad_frac=0.30** for the sector-ETF panel regardless of height — now
  confirmed across thirty-four straight 11-category panels (45-50, 52-81).
  For a movers chart with a double-digit-percent outlier, continue trying
  pad_frac in the 0.22-0.30 range from the start — edition 81 used 0.22 for
  its 10-category movers chart (AVAV +33.84% the largest mover, approx.
  1.20x ratio to the second-largest), rendering cleanly on the first
  attempt. **Always render and visually inspect (via the Read tool) the
  actual PNG at or near full resolution before embedding it** — this is
  exactly how edition 81's sector-panel label-overlap issue was caught and
  fixed before the first HTML render.
- **Capped-outlier label-overlap fix (from edition 45):** shorten the
  per-bar suffix to a single trailing asterisk and add one footnote to the
  chart's x-axis label instead. No edition since 45 has actually needed
  outlier capping, including edition 81's approx. 1.20x ratio.
- **A grouped (two-series) horizontal bar chart — needed for the CFTC
  Asset-Manager-vs-Leveraged-Funds positioning chart — requires custom chart
  code.** First built at edition 44, reused at 49, 54, 65, built then cut at
  74, built and kept at edition 78. **Not needed at editions 79, 80 or 81**
  (no fresh CoT data in-window any of those editions). Figsize `(9.8, 2.15)`
  and a figure-level legend (`fig.legend(..., loc="lower center",
  bbox_to_anchor=(0.5, 0.0))` combined with `fig.tight_layout(rect=(0, 0.1,
  1, 1))`, or the very close `rect=(0, 0.12, 1, 1)` variant edition 78 used)
  remains the pattern to reuse next time. The next opportunity is very
  likely edition 82.
- PDF: HTML → Chromium print-to-PDF via Playwright. Launch Chromium with an
  explicit `executablePath` and `--no-sandbox`. Do not run `playwright
  install`.
- Set margins in **exactly one place** — either the CSS `@page` block or the
  Playwright `page.pdf()` margin option, never both. Edition 81 used the
  established `page.pdf()`-only pattern again with no issue.
- **At most ONE forced `page-break-before` in the whole document:
  immediately before Annex A — and on a spillover edition, none at all.**
  **Edition 81 was a standard non-spillover edition** (sections 1-6 ended
  cleanly on page 3, annex opened a clean page 4, forced break kept) — the
  simplest of the three possible shapes and the first since edition 77.
  **Checklist reminder, reused cleanly at edition 81: run `grep -c
  'class="pagebreak"'` right after drafting, before the first render** — the
  count should be 1 (non-spillover, edition 81's case) or 0 (spillover)
  before you even attempt a render.
- **MAJOR LESSON from edition 60, reinforced repeatedly since: a CSS
  multi-column block can strand ANY of Annex A, B or C, the specific culprit
  varies edition to edition, and the highest-leverage fix also varies.** Not
  triggered at edition 81 — no overflow at all this edition.
  `column-fill`'s default (`balance`) remains the right choice; the `auto`
  experiment from edition 60 remains reverted.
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
  one inside a `<tr>`.** Editions 55 through 81 all ran the proactive grep
  and found zero instances, a TWENTY-SEVENTH consecutive clean sweep.
- **A DIFFERENT, newly-caught markup trap at edition 81: never combine two
  citation numbers inside one `<sup class="ref">` tag** (e.g. `[14][15]`
  inside a single `<sup>`) — `check_refs.py`'s regex only matches one
  bracketed number per tag, so a combined tag silently fails to register
  either citation as "used." Caught via a false "unused" warning on three
  source numbers, fixed by splitting into separate consecutive `<sup>` tags.
  Most likely to recur in a commodities/FX table where each row cites a
  paired primary/secondary vendor — budget a dedicated check for this
  pattern whenever drafting such a table.
- Always verify the render: `pdftoppm -png -r 100` (or similar) and actually
  read the page images before delivering. **Edition 81 needed only ONE
  substantive render** to converge — tied with edition 77 for the fewest in
  this stretch. Two small post-hoc text fixes (the XLU wording and the
  Banxico streak-count arithmetic) were each verified with a quick re-render
  that confirmed the page count held at 4. Final source count 25, zero stray
  tildes, zero `</td><sup` instances. Recent render-count history: edition
  77 one render; 78 four renders; 79 four renders; 80 two renders; **81 one
  render (plus two confirmatory re-renders after small post-hoc fixes).**

### Working settings (current baseline — retightened at edition 39 under
genuine evidence of overflow; confirmed stable across many editions'
genuinely different content volumes. Treat as the durable default; the lever
to pull on a high-volume or overflowing day is first checking for duplicated
content across sections, then merging/trimming redundant content, then
considering a citation-count-AND-wording reduction or cutting a third chart
entirely — not loosening the CSS further.)
- Letter size. Body **8.0pt** / line-height **1.20**, serif; `p`
  margin-bottom **2.4px** (matching the template baseline; edition 81 used
  this unchanged, no further tightening applied — and needed none, this
  being a light page-budget edition).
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
  reused at editions 77-81: when many central-bank decisions cluster in
  the forward calendar, consolidate them into one Section 6 row rather than
  repeating Section 3's per-bank detail.** An optional "Commodities &amp; FX
  levels" table (combined commodities/FX/Treasuries, 10-17 rows) is the
  standing default primary table for Section 4. **Edition 81 used 11 rows**
  (including a combined 2yr/10yr/30yr Treasury row).
- **Edition 81 was a VERY LIGHT page-budget-pressure edition** — only one
  substantive render, tied for the fewest in this stretch, despite covering
  an unusually dense news day (two central-bank decisions, a government-
  funding escalation, a Supreme Court opinion resolution, a Federal Register
  notice, and eight separate earnings reports). This confirms that page
  pressure tracks drafting discipline (shared citations, tight table
  prose, consolidated day-ahead rows) more than it tracks the sheer volume
  of news in the window. Resist the temptation to tighten the CSS baseline
  further in response to any single edition's render count, light or heavy;
  the fix is always content- or citation-level, never shrinking type or
  margins further.

**Chart selection guidance.** Placement is not editorial for the first two
charts:

- **Sector-ETF performance chart → Section 1 (Market recap), every
  edition.** Same-day closes by default. **Edition 81 used a single-day
  bar**: 5 of 11 sectors higher (up from Tuesday's 4 of 11), Materials
  (+1.27%) and Industrials (+1.09%) led (a post-Fed cyclical bid), Health
  Care (-0.70%) the worst. Needed a taller-than-baseline figsize (1.75in vs.
  1.55in) for label clarity given a tight cluster of small-magnitude
  same-signed bars — see Standing Facts and Production Notes.
- **Single-stock movers bar → Section 2 (Equities), every edition.**
  **Edition 81 used 10 categories** (AVAV, CHWY, PPIH, MU, SNPS, DELL, ADBE,
  RBRK, SAIL, PLAB) — deliberately spanning the session's distinct
  storylines (the AeroVironment/Chewy/Perma-Pipe earnings-beat cluster, the
  chip complex's Broadcom/Synopsys-driven stabilization, Adobe's pre-earnings
  slide, the cybersecurity rally's full reversal, Dell's and Rubrik's
  continuing unexplained moves, and Photronics' guidance-cut plunge).
- **A third chart only when positioning or volatility is genuinely the
  day's dominant story**, never to fill a page:
  - Fresh CFTC CoT data → the ES/NQ/RTY asset-manager-vs-leveraged-funds
    positioning chart, in **Section 5**. Editions 24, 34, 39, 44, 49, 54, 65
    and 78 have all placed it there; edition 74 built it but cut it at
    render time for page-budget reasons. **Not needed at editions 79, 80 or
    81** (no fresh CoT data in-window any of those editions; confirmed via
    direct Socrata API query each time). **The next one (covering 8
    December futures data) is expected around 11 December 2026 — very
    likely edition 82's window, the most likely next opportunity.**
  - A single dominant earnings print with a clean, well-sourced
    implied-vs-realized-move story → a three-bar implied/historical-average/
    realized move chart in **Section 2**. Not used at editions 55 through
    81 — no edition in this stretch has sourced clean implied-vs-realized
    data for a single dominant earnings print.
  - A holiday/preview edition with no fresher data → VIX futures term
    structure with event annotations, in **Section 5**. Not used at
    editions 55 through 81 — edition 81's VIX contango flip (post-Fed vol
    crush) was notable but was judged better served in prose alongside the
    Fed-decision, chip-earnings and government-funding storylines, which
    were clearly the session's dominant stories.

**Edition 82 (expected to cover whichever NYSE session(s) the next trigger's
window reaches — most likely Thursday 10 December 2026's session).** Edition
81 saw the Fed hike 25bp to 4.00%-4.25% with a hawkish-leaning dot plot, the
Bank of Canada surprise-hike to 2.75%, a government-funding standoff
escalate to a near-even-odds lapse risk two days from the deadline, this
report's single longest-running open thread (the IEEPA/SCOTUS tariff
question) finally resolve via a primary Supreme Court document, Nvidia's
10-Q finally get filed alongside a major executive-compensation disclosure,
a dense chip/earnings cluster produce a mix of correlated and
completely-unexplained reactions, and the cybersecurity rally from edition
80 fully reverse with no confirmed catalyst either way. Verify directly
rather than assuming:
- **US government funding — now the single most urgent live item, with
  essentially no time left.** H.R. 6500 expires Friday 11 December 2026,
  one day after edition 81's own date. The House passed its own narrower CR
  (to 19 Mar 2027); the Senate's broader package already failed a
  procedural vote. Check urgently for any reconciliation, a new deal, a
  short-term patch, or an actual lapse — and if a lapse occurs, what it
  actually means operationally (which agencies/functions are affected).
- **Weekly initial jobless claims (week ended 5 Dec)** — due Thursday 10
  December, falls just past edition 81's own cutoff.
- **The SNB's rate assessment** — due 10 December 2026, also falls just
  past edition 81's own cutoff; prior rate 0.00%.
- **MBA weekly mortgage applications (week ended 4 Dec)** — went completely
  unverified at edition 81 despite a dedicated search (a step beyond edition
  80's "not yet due"); try again, and consider mba.org directly if the
  aggregator path fails a second straight time.
- **Whether Broadcom's (+2.73% AH) and Adobe's (-3.87% further AH) moves
  hold, extend or reverse into Thursday's regular session** — neither was
  confirmed to have a regular-session Thursday reaction as of edition 81's
  own cutoff.
- **Whether Dell's or Rubrik's unexplained moves finally acquire a
  confirmed driver** — both remain completely unexplained after six and
  five editions of dedicated search respectively, now the single
  longest-running unresolved single-stock thread in the report's history.
- **Whether cybersecurity's Wednesday reversal (FTNT, NET, PANW, SAIL all
  down 3-9%) extends, reverses again, or stabilizes** — no catalyst was
  found for the reversal itself, so don't assume any particular direction
  by default.
- **Banxico's next-decision date** — unresolved for a 23rd straight edition;
  try yet another retrieval path (Banxico's own "Anexo" publication-schedule
  PDF, or a Mexican financial-press calendar rather than an English-language
  aggregator).
- **The next CFTC CoT report (covering 8 December futures data)** — expected
  around 11 December 2026, very likely inside edition 82's own window; build
  the ES/NQ/RTY positioning chart again if it lands.
- **Lutnick's 17 December appearance format** — disputed as of edition 81
  (originally a closed sworn interview, now contested toward a public
  hearing); check for a Committee confirmation either way.
- **The Section 122/Section 301-rebuild sequence following the IEEPA
  ruling** — still secondary-sourced only; primary-verify if an easy
  opportunity arises, though this is now a lower priority than the items
  above since the core SCOTUS-ruling question is resolved.
Dates to hold on to (edition-to-session mapping: 79 published Tue 8 Dec,
covering Mon 7 Dec; 80 published Wed 9 Dec, covering Tue 8 Dec; 81 published
Thu 10 Dec, covering Wed 9 Dec). SNB decides 10 Dec 2026; weekly jobless
claims (week ended 5 Dec) due Thu 10 Dec; US funding deadline 11 Dec 2026;
next CFTC CoT report approx. 11 Dec 2026; November PPI 15 Dec 2026; Riksbank
meets 15 Dec, announces 16 Dec 2026 (resolved); the ECB and BoJ both meet
16-18 Dec 2026; BoE and Norges Bank both 17 Dec 2026; Lutnick's disputed-
format appearance 17 Dec 2026; Banxico approx. 17 Dec 2026 (unconfirmed);
Christmas (NYSE closed) 25 Dec 2026, now 15 days out; USTR hearing-request
deadline 5 Jan 2027; next FOMC meeting 26-27 Jan 2027; next BoC meeting 27
Jan 2027; USTR excess-capacity ITC hearing 25 Jan 2027; next RBA meeting 8-9
Feb 2027. **The next monthly settled-facts audit falls on whichever edition
covers the first NYSE session on or after 1 January 2027.**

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

**The spec carried into edition 81 was over the 100,000-byte threshold again
— this run (producing edition 81's own carried-forward spec) condenses the
log again.** This run folds edition 79 into the mega-block (now "Editions
1-79"); edition 80's own full-detail entry is condensed down to a medium
paragraph; edition 81 is added in full detail. There is no maximum size;
condensing is housekeeping done by the run itself, not a check to pass.

**Editions 1–79 (condensed):** established the format (edition 1 baseline;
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
instance since edition 57); zero `</td><sup` instances.

**Edition 80 (condensed)** — Wednesday 9 December 2026, covering Tuesday 8
December 2026's full session (single-session window). No monthly audit due.
Equities bounced back from Monday's selloff on narrow breadth (4 of 11
sectors), led by a genuine, sourced cybersecurity catalyst rather than the
prior uncorrelated quantum/cyber "flip": SailPoint's Q3 FY27 beat plus a
Mizuho sector price-target round lifted Fortinet +9.60%, Cloudflare +3.78%,
Palo Alto +3.51%, SailPoint itself +11.12%, while quantum names (IonQ,
Rigetti) were roughly flat. Synopsys posted a record Q4/FY2026 beat-and-raise
(+4.98% then a further approx. +6.5% AH). S&amp;P +0.5% to 7,257.08, Nasdaq
+0.8% to 24,026.10, Dow +0.6% to 50,738.80, Russell 2000 -0.3% to 2,716.49.
The Nvidia-linked chip-sector selloff stabilized rather than extending a
third session (NVDA -0.77%, AMD -2.27%); Nvidia's 10-Q remained unfiled per
SEC EDGAR as of cutoff (the Form 12b-25 deadline fell just past this
edition's own window); CoreWeave's Monday shelf-filing report was
independently confirmed via EDGAR. Dell (+2.35%, a third straight
unexplained session) and Rubrik (+8.44%, no confirmed catalyst) remained
unresolved. US government funding hardened further, three days before
Friday's deadline: House Appropriations unveiled a narrower CR to 19 March
2027, floor vote planned Wednesday; the Senate's broader package remained
stalled. DeFi Rate's blended odds firmed to approx. 98% for a December hike.
The RBA's 7-8 Dec decision confirmed the expected hold at 4.85%; Riksbank's
date conflict resolved (meets 15 Dec, announces 16 Dec). A significant,
not-yet-primary-confirmed tariff development surfaced: secondary coverage
suggested the US Supreme Court struck down the IEEPA tariffs entirely in
February 2026 — unconfirmed via a primary document at the time, later
resolved at edition 81. The USTR "excess capacity" determination was
confirmed via the Federal Register API to comprise 14 country-specific
notices, all published 3 Dec 2026; the China notice's full text remained
truncated on fetch (later resolved at edition 81 via a paginated fetch).
Commodities: WTI's, Brent's and Henry Hub's Monday vendor splits all
resolved on fresh fetch as intraday-snapshot-vs-settlement artifacts; silver
opened a new approx. 0.9% gap; DXY's Monday split likewise resolved; FX
stayed mixed. Treasury par yields: FRED's only observation duplicated the
already-published 4 Dec print, flagged as likely stale (the staleness was
only actually fixed, via home.treasury.gov, at edition 81). The VIX complex
eased a second straight day (-6.15% to 21.83), the term structure partially
normalizing but staying inverted/backwardated ahead of Wednesday's Fed
decision. CFTC's Socrata API again confirmed no report newer than 1 Dec
2026; no third chart. Needed TWO renders to converge — a "phantom
stranding" of the Method note alone, fixed via one citation merge plus light
wording trims. 26/26 sources clean; zero stray tildes; zero `</td><sup`
instances. One self-caught factual-accuracy fix before finalizing (the CME
FedWatch fetch-failure streak description).

**Edition 81 (most recent — full detail)** — Thursday 10 December 2026,
covering Wednesday 9 December 2026's full session (research window Tue 8
Dec 2026 20:00 ET through Wed 9 Dec 2026 20:21 ET — a single-session window,
no weekend or missed-session catch-up needed). No monthly audit due (next
falls on the first edition covering a session on or after 1 January 2027).

**The Fed hiked 25bp to 4.00%-4.25% (12-0), its second 2026 hike, with a
hawkish-leaning updated dot plot** (median end-2027 projection 4.6%, up from
4.1% in September, implying roughly two further 25bp moves next year) —
confirmed directly against federalreserve.gov by two independent research
passes landing on identical primary text. The S&amp;P 500 fell as much as
1.4% intraday on the 2pm ET announcement before round-tripping to close
essentially flat (7,258.07, +0.99 points); Nasdaq (+37.28 to 24,063.38), Dow
(-3.63 to 50,735.17) and Russell 2000 (+18.36 to 2,734.85) all similarly
closed little changed, all four figures independently cross-checked against
edition 80's own already-published Tuesday closes via simple point-change
arithmetic (a new, cheap corroboration technique logged in Standing Facts).
**The Bank of Canada also surprised with its own 25bp hike, to 2.75%**,
against a widely-expected hold — a synchronous-tightening day across two G7
central banks, a theme Chair Warsh's own press conference explicitly flagged.

**Sector breadth improved to 5 of 11 higher**, led by Materials (+1.27%) and
Industrials (+1.09%) on a post-Fed cyclical bid; Health Care (-0.70%) and
Consumer Staples (-0.64%) lagged worst. **A dense chip/AI-earnings cluster
produced a mix of correlated and completely unexplained reactions.**
Broadcom reported a record FQ4 FY26 beat-and-raise after Wednesday's close
(revenue $35.442bn, +97% y/y; non-GAAP EPS $3.91; Q1 FY27 guidance approx.
$38.7bn) and rose +2.73% to $325.02 in after-hours trading by 7:59pm ET;
Synopsys extended Tuesday's own AH beat-and-raise reaction a full session
(+8.94%); Micron rallied +11.11% on pure read-across with no company-specific
news. **Nvidia's 10-Q was finally filed** (closing a multi-edition open
thread), alongside an 8-K disclosing the compensation fallout from Jensen
Huang's since-reversed November resignation: his base salary cut to $1 and
barred from cash incentives/new equity through fiscal 2028, on top of an
approx. $189m forfeiture of unvested equity at resignation; CFO Kress and
three other EVPs received $15m retention RSUs. A pre-market earnings-cluster
(AeroVironment +33.84%, Chewy +28.25%, Perma-Pipe +25.85%, all clean beats)
sat alongside Photronics' -22.92% guidance-cut plunge and Adobe's -5.66%
regular-session slide (extending to -3.87% further in after-hours) ahead of
its own report. **Tuesday's cybersecurity rally fully reversed** (Fortinet
-4.74%, Cloudflare -7.02%, Palo Alto -3.23%, SailPoint -8.59%) with no
confirmed catalyst found for the reversal itself, while quantum names
(IonQ +3.61%, Rigetti +3.29%) extended modest, also-uncatalyzed gains. **Dell
(+3.51%) and Rubrik (-8.53%) extended their unexplained-move streaks to a
sixth and fifth consecutive session respectively**, now the single
longest-running unresolved single-stock thread in the report's history,
despite a dedicated EDGAR CIK-based 8-K check for both finding nothing (only
a cluster of routine Form 144 insider-sale notices for Rubrik). No
verifiable dated analyst action was found on NVDA/AMD/AVGO — a 24th straight
edition.

**US government funding escalated into a genuine, near-even-odds lapse
risk.** The House passed, 344-74, a narrower CR to 19 March 2027; hours
later the Senate's own broader package failed a procedural vote by a rough
50-45 margin. None of the 12 FY2027 appropriations bills is law as of
cutoff; H.R. 6500 expires Friday 11 December with no reconciliation path
visible — now the single most urgent live item, one day from the deadline.

**This report's single longest-running open thread closed: the IEEPA/SCOTUS
tariff question, chased secondary-only for over 20 editions, is now
primary-confirmed.** The Supreme Court's own slip opinion (fetched directly
from supremecourt.gov and read via `pdftotext`) confirms a 6-3 ruling,
decided 20 February 2026, that IEEPA does not authorize tariffs (Roberts
lead opinion; Kavanaugh dissent joined by Thomas/Alito). What replaced the
mechanism (a capped Section 122 tariff, lapsed 24 July 2026, rebuilt as
Section 301 duties on approx. 60 trading partners) remains secondary-sourced
only. Separately, the USTR "excess capacity" China notice's full text was
read for the first time via a successful paginated Federal Register fetch
(where two prior straight-fetch attempts had failed), confirming a 25
January 2027 ITC hearing date and disclosing a proposed tariff structure (up
to 20%/10%/exempt/escalation to 40%). The RBA's next meeting date (8-9
February 2027) was also newly confirmed, closing the gap left open at
edition 80. Separately, Commerce Secretary Lutnick's 17 December appearance
became a disputed format (originally a closed sworn interview, now contested
toward a public hearing).

**Commodities and FX: the vendor-retroactive-revision explanation that
resolved edition 80's gaps did NOT recur — Wednesday's Brent, gold and
silver vendor gaps were each confirmed genuine, not snapshot artifacts.**
Brent (Investing.com $89.70 vs. Yahoo $87.64, approx. 2.3% gap, Tuesday's own
anchors matched so this rules out a snapshot explanation); gold (approx. 1%
gap on the identical Feb-2027 contract both vendors, ruling out a roll
explanation); silver (approx. 2.7% gap, even Tuesday's anchors now disagree
between vendors). DXY agreed closely across vendors (spiking intraday to
approx. 105.2, a post-March-2025 high, before fading); EUR/USD showed a
sign-flip Yahoo-outlier disagreement, the sharpest form of the recurring
Yahoo-FX-outlier pattern yet. **Treasury par yields: FRED remained stuck at
the 8 Dec print for a second straight edition, but home.treasury.gov's own
official par-yield table supplied a genuinely fresh 9 Dec observation**
(2yr 4.78%, 10yr 4.92%, 30yr 5.31%, all down from 8 Dec) — a new, reusable
fix for the FRED-staleness problem that had dogged editions 79 and 80.

**The VIX complex whipsawed around the Fed decision and crushed into
contango** — spiking to an intraday high of 23.33 ahead of the 2pm ET
announcement, then falling to close at 20.73 (-5.04%), with the term
structure flipping from Tuesday's backwardation into normal contango for the
first time this stretch. CFTC's Socrata API again confirmed no report newer
than 1 Dec 2026; no third chart.

**Needed only ONE substantive render to converge to 4 pages** — tied with
edition 77 for the fewest in this stretch, despite an unusually dense news
day. Two small post-hoc fixes were each verified with a quick re-render that
confirmed the page count held: a wording imprecision in the Utilities (XLU)
flat-close description, and an arithmetic slip on Banxico's
consecutive-edition-unresolved count (initially mis-stated as a 24th
straight edition; corrected to the 23rd after cross-checking edition 80's
own stated count). 25/25 sources clean, after fixing a NEW markup trap this
edition first-draft-introduced: combining two citation numbers inside one
`<sup class="ref">` tag (nine instances, across one macro-prose sentence and
eight commodities/FX table cells), which `check_refs.py`'s single-bracket
regex silently failed to register as "used" — caught via a false
"unused"-source warning, fixed by splitting into separate consecutive `<sup>`
tags, now logged as a dedicated Standing Facts entry and a Production Notes
reminder. Zero stray tildes on the first draft; zero `</td><sup` instances.
The sector-ETF panel needed a taller-than-baseline figsize (1.75in vs. the
1.55in default) to resolve a label-overlap caused by a tight cluster of
small-magnitude same-signed bars — caught and fixed via visual inspection
before the first HTML render, logged as a new chart-sizing refinement.
