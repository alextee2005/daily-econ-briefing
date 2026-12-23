"""Pin the gate's schedule logic. Run: python3 scripts/test_gate.py

These cases are the reason the retry-cron arrangement is safe. Anyone changing
gate.py should be able to break exactly one of them at a time and see why.
"""

import re
import sys
import tempfile
from datetime import date, datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gate  # noqa: E402
from gate import decide  # noqa: E402


def fake_repo(tmp: Path, editions: list[str], specs: list[str]) -> Path:
    (tmp / "editions").mkdir(parents=True, exist_ok=True)
    (tmp / "spec").mkdir(parents=True, exist_ok=True)
    for d in editions:
        (tmp / "editions" / f"Daily_Economic_Briefing_{d}.pdf").write_bytes(b"%PDF-1.4\n")
    for s in specs:
        (tmp / "spec" / f"daily-economic-briefing-spec-{s}.md").write_text("# spec\n")
    return tmp


SPEC = ["2026-09-17T0000Z"]
CASES = [
    # label, UTC instant, committed editions, expect should_run, expect substring
    ("EDT 00:00Z — first cron runs",
     "2026-09-22T00:00", ["2026-09-18"], True, "2026-09-21"),
    ("EDT 01:00Z — second cron self-skips",
     "2026-09-22T01:00", ["2026-09-18", "2026-09-22"], False, "already published"),
    ("Monday covers Friday plus the weekend",
     "2026-09-21T00:00", ["2026-09-18"], True, "2026-09-18"),
    ("EST 00:00Z — 19:00 ET is too early",
     "2026-12-02T00:00", ["2026-12-01"], False, "too early"),
    ("EST 01:00Z — 20:00 ET runs",
     "2026-12-02T01:00", ["2026-12-01"], True, "2026-12-01"),
    ("morning after Thanksgiving — no session to cover",
     "2026-11-27T01:00", ["2026-11-26"], False, "no NYSE session"),
    ("Monday after Thanksgiving — covers the half-day",
     "2026-11-30T01:00", ["2026-11-26"], True, "2026-11-27"),
    ("a delayed cron still runs",
     "2026-09-22T01:12", ["2026-09-18"], True, "2026-09-21"),
    ("multi-day gap widens the window",
     "2026-09-22T00:00", ["2026-09-16"], True, "2026-09-16,2026-09-17,2026-09-18,2026-09-21"),
    ("cold start with no prior edition",
     "2026-09-18T00:00", [], True, "2026-09-17"),
    ("legacy YYYYMMDD filenames still parse",
     "2026-09-09T00:00", ["20260908"], True, "2026-09-08"),
    # The crons fire at :17, not :00 — the top of the hour is contended and the
    # first scheduled run came 2h43m late from "0 0 * * 1-5". These pin the
    # times actually in the workflow.
    ("EDT 00:17Z — the real first cron runs",
     "2026-09-22T00:17", ["2026-09-18"], True, "2026-09-21"),
    ("EST 00:17Z — 19:17 ET is still too early",
     "2026-12-02T00:17", ["2026-12-01"], False, "too early"),
    ("EST 01:17Z — 20:17 ET runs",
     "2026-12-02T01:17", ["2026-12-01"], True, "2026-12-01"),
    # A badly delayed fire still has to produce the right edition: this is the
    # 2h43m delay that actually happened, reproduced.
    ("a 2h43m delayed fire still runs and covers the right session",
     "2026-09-18T02:43", ["2026-09-17"], True, "2026-09-17"),
]

failures = 0
for label, now, editions, want_run, want_sub in CASES:
    with tempfile.TemporaryDirectory() as td:
        repo = fake_repo(Path(td), editions, SPEC)
        got = decide(
            datetime.fromisoformat(now).replace(tzinfo=timezone.utc), repo, False, None
        )
    ran = got["should_run"] == "true"
    haystack = got.get("sessions_covered", "") + " " + got.get("skip_reason", "")
    passed = ran == want_run and want_sub in haystack
    failures += not passed
    print(f"{'PASS' if passed else 'FAIL'}  {label}")
    if not passed:
        print(f"      want run={want_run} containing {want_sub!r}")
        print(f"      got  run={ran} from {haystack.strip()!r}")

# A forced run at an arbitrary hour must not claim a session that has not closed.
# 04:36Z on Thu 17 Sept is 00:36 ET Thursday: the window ends Wednesday.
with tempfile.TemporaryDirectory() as td:
    repo = fake_repo(Path(td), ["2026-09-16"], SPEC)
    odd = decide(
        datetime.fromisoformat("2026-09-17T04:36").replace(tzinfo=timezone.utc), repo, True, None
    )
passed = odd["sessions_covered"] == "2026-09-16" and odd["cutoff_et"] == "2026-09-16 20:00 ET"
failures += not passed
print(f"{'PASS' if passed else 'FAIL'}  forced off-hours run stops at the last closed session "
      f"(covers {odd['sessions_covered']}, cutoff {odd['cutoff_et']})")

# --force must override every skip reason, so a manual re-run is always possible.
with tempfile.TemporaryDirectory() as td:
    repo = fake_repo(Path(td), ["2026-11-26"], SPEC)
    forced = decide(
        datetime.fromisoformat("2026-11-27T01:00").replace(tzinfo=timezone.utc), repo, True, None
    )
passed = forced["should_run"] == "true"
failures += not passed
print(f"{'PASS' if passed else 'FAIL'}  --force overrides a skip")

# The next spec filename must sort after the current one, or "latest" breaks.
with tempfile.TemporaryDirectory() as td:
    repo = fake_repo(Path(td), ["2026-09-18"], SPEC)
    out = decide(
        datetime.fromisoformat("2026-09-22T00:00").replace(tzinfo=timezone.utc), repo, False, None
    )
passed = Path(out["next_spec_path"]).name > Path(out["spec_path"]).name
failures += not passed
print(f"{'PASS' if passed else 'FAIL'}  next spec sorts after current "
      f"({Path(out['spec_path']).name} -> {Path(out['next_spec_path']).name})")

# --- the retry slots, read from the workflow itself ---------------------------
# The crons are retries: GitHub drops scheduled events, so the morning needs
# more than one chance. What makes that safe is that the gate lets exactly one
# fire through and stops the rest on "already published" — so these cases
# assert both halves, against the cron list actually in briefing.yml rather
# than a copy that can drift out of step with it.
#
# The winter count is the one that matters. Two entries looked like redundancy
# but gave only ONE usable fire in EST, because 00:17 UTC is 19:17 there and
# always too early: half the year had no second chance at all.
#
# This asked for four usable cron fires when the crons were the only trigger
# there was. They are not: a scheduled task dispatches at :20 past the cutoff
# and has not missed a weekday in thirty. The right-of-way rule now stands the
# nearest cron down — it was three minutes behind that task and could only
# race it — which leaves three cron retries behind the primary rather than
# four. Counting the primary, the morning still has four independent chances,
# and that is asserted below rather than left as a claim in a comment.
WORKFLOW = Path(__file__).resolve().parent.parent / ".github/workflows/briefing.yml"
slots = sorted(
    (int(h), int(m))
    for m, h in re.findall(r'^\s*- cron:\s*"(\d+)\s+(\d+) \* \* 1-5"', WORKFLOW.read_text(), re.M)
)

MIN_CHANCES = 3
PRIMARY_TRIGGERS = 1   # the scheduled task that dispatches at :20 past
for label, fire_day, prior in [
    ("EDT", date(2026, 7, 14), "2026-07-13"),
    ("EST", date(2026, 12, 15), "2026-12-14"),
]:
    with tempfile.TemporaryDirectory() as td:
        repo = fake_repo(Path(td), [prior], SPEC)
        ran, early, published, yielded = [], [], [], []
        # event="schedule", because that is what every one of these fires
        # really is. Modelling them as eventless hid the right-of-way rule
        # from the one test that walks the whole day.
        for hour, minute in slots:
            now = datetime(fire_day.year, fire_day.month, fire_day.day, hour, minute,
                           tzinfo=timezone.utc)
            got = decide(now, repo, False, None, "schedule")
            if got["should_run"] == "true":
                ran.append(hour)
                # Stand in for the run committing its edition, so the fires
                # that follow see what they would really see.
                (repo / "editions" /
                 f"Daily_Economic_Briefing_{got['edition_date']}.pdf").write_bytes(b"%PDF-1.4\n")
            elif "too early" in got["skip_reason"]:
                early.append(hour)
            elif "yielding" in got["skip_reason"]:
                yielded.append(hour)
            else:
                published.append(hour)

    chances = len(slots) - len(early) - len(yielded)
    for desc, passed in [
        (f"{label}: exactly one fire produces the edition (at {ran[0]:02d}:{slots[0][1]:02d}Z)"
         if ran else f"{label}: exactly one fire produces the edition",
         len(ran) == 1),
        (f"{label}: every later fire stops on 'already published' "
         f"({len(published)} of them)", len(published) == chances - 1),
        (f"{label}: at least {MIN_CHANCES} cron retries behind the primary "
         f"(got {chances})", chances >= MIN_CHANCES),
        (f"{label}: at least 4 independent chances in all, primary included "
         f"(got {chances + PRIMARY_TRIGGERS})",
         chances + PRIMARY_TRIGGERS >= 4),
        # The fire three minutes before the primary dispatch must stand aside.
        # It is the one that raced and lost on 2026-12-03 and 2026-12-04.
        (f"{label}: the fire inside the primary's window yields "
         f"({len(yielded)} of them)", len(yielded) == 1),
    ]:
        failures += not passed
        print(f"{'PASS' if passed else 'FAIL'}  {desc}")

# --- right of way: the fallback crons yield to the primary trigger ---------
# The workflow's crons are a retry net; the primary is a scheduled task that
# dispatches at :20 past the cutoff. They sat three minutes apart, so both
# were in flight at once, the concurrency group queued the second, and it
# resumed with a stale checkout and rebuilt an edition that already existed —
# 19 wasted minutes and a failure alarm, twice, on 2026-12-03 and -04.
#
# Asserted at real instants from those incidents rather than at synthetic
# offsets, so the test fails if the rule stops covering what it was written
# for.
with tempfile.TemporaryDirectory() as td:
    repo = fake_repo(Path(td), ["2026-12-03"], SPEC)

    def at(iso, event):
        got = decide(datetime.fromisoformat(iso), repo, False, None, event)
        return got["should_run"], got["skip_reason"]

    for desc, iso, event, want_run, want_in in [
        # The fire that actually caused 2026-12-04: the 00:17 cron, nominally
        # 19:17 ET and meant to be refused, delivered 53 minutes late at 20:10.
        ("the late cron that caused 2026-12-04 now yields",
         "2026-12-04T01:10:46+00:00", "schedule", "false", "yielding"),
        # And the punctual one, which races the primary by three minutes.
        ("so does a punctual 20:17 ET cron, 3 minutes before the primary",
         "2026-12-04T01:17:00+00:00", "schedule", "false", "yielding"),
        # The primary itself must not be delayed by its own rule.
        ("the primary dispatch at 20:20 ET runs",
         "2026-12-04T01:20:38+00:00", "workflow_dispatch", "true", ""),
        # Nor a person, who is not a fallback and should not be made to wait.
        ("a human run inside the window is not made to wait",
         "2026-12-04T01:05:00+00:00", "workflow_dispatch", "true", ""),
        # The fallback must still work when the primary genuinely misses.
        ("the 21:17 ET cron still covers a missed primary",
         "2026-12-04T02:17:00+00:00", "schedule", "true", ""),
        # An unset event is not a fallback: gate.py run by hand stays usable.
        ("an unspecified event is treated as primary, not fallback",
         "2026-12-04T01:10:46+00:00", "", "true", ""),
        # Boundaries.
        ("a fallback at exactly +30m runs",
         "2026-12-04T01:30:00+00:00", "schedule", "true", ""),
        ("a fallback at +29m still yields",
         "2026-12-04T01:29:00+00:00", "schedule", "false", "yielding"),
        # Yielding must never outrank the clock: before the cutoff it is still
        # "too early", which is the more accurate reason.
        ("before the cutoff the reason stays 'too early'",
         "2026-12-04T00:17:00+00:00", "schedule", "false", "too early"),
    ]:
        run, reason = at(iso, event)
        passed = run == want_run and want_in in reason
        failures += not passed
        print(f"{'PASS' if passed else 'FAIL'}  {desc}")
        if not passed:
            print(f"      want should_run={want_run} reason containing {want_in!r}")
            print(f"      got  should_run={run} reason={reason!r}")

    # The grace has to sit between the primary and the next cron, or the rule
    # either fails to separate them or disables the fallback entirely.
    passed = 20 < gate.FALLBACK_GRACE_MIN < 77
    failures += not passed
    print(f"{'PASS' if passed else 'FAIL'}  the grace sits between the primary (+20m) "
          f"and the next cron (+77m): {gate.FALLBACK_GRACE_MIN}m")

# --- the edition baseline the verifier compares against ----------------------
# Verification used to re-read the previous spec after the run to learn which
# edition number to beat. On 2026-12-23 that file had been overwritten with the
# new spec's content, so the comparison was new-vs-itself, saw no increase, and
# discarded a correct spec. The gate reads the number here instead, while the
# previous spec is still certainly the previous spec.
with tempfile.TemporaryDirectory() as td:
    repo = fake_repo(Path(td), ["2026-09-18"], SPEC)
    (repo / "spec" / f"daily-economic-briefing-spec-{SPEC[0]}.md").write_text(
        "# spec\n\n## Edition log\n\n"
        "**Editions 1-18 (condensed):** the early run.\n\n"
        "**Edition 19** — Mon 14 Sept 2026.\n\n"
        "**Edition 20 (most recent — full detail)** — Tue 15 Sept 2026.\n\n"
        "**Open threads for edition 21:** nothing that names a real entry.\n"
    )
    out = decide(
        datetime.fromisoformat("2026-09-22T00:00").replace(tzinfo=timezone.utc), repo, False, None
    )
passed = out["spec_max_edition"] == "20"
failures += not passed
print(f"{'PASS' if passed else 'FAIL'}  gate reports the previous spec's highest "
      f"edition (got {out['spec_max_edition']!r}, want '20')")

# A spec with no numbered log reads as blank, not "None" — verification treats
# blank as "no baseline supplied" and falls back to reading the file, which is
# what a cold start needs.
with tempfile.TemporaryDirectory() as td:
    repo = fake_repo(Path(td), ["2026-09-18"], SPEC)
    out = decide(
        datetime.fromisoformat("2026-09-22T00:00").replace(tzinfo=timezone.utc), repo, False, None
    )
passed = out["spec_max_edition"] == ""
failures += not passed
print(f"{'PASS' if passed else 'FAIL'}  a spec with no numbered log reports a blank "
      f"baseline (got {out['spec_max_edition']!r})")

# The workflow passes these two straight to verify_edition.py, so a rename here
# silently stops protecting anything.
for key in ("spec_max_edition", "spec_bytes", "spec_path"):
    passed = key in out
    failures += not passed
    print(f"{'PASS' if passed else 'FAIL'}  gate still emits {key}")

print(f"\n{failures} failure(s)")
sys.exit(1 if failures else 0)
