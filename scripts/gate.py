"""Decide whether today's briefing should run, and compute its window.

The workflow fires five cron entries every weekday, at :17 past 00:00 to 04:00
UTC, because GitHub drops scheduled events outright and one fire is no defence
against that. They are retries, and this script is what lets exactly one of
them through: the first past 20:00 America/New_York — roughly four hours after
the US close — on both sides of the US daylight-saving switch.

Three independent reasons to skip:

  too-early    the ET clock says we are less than four hours past the close.
               In winter the 00:17 UTC fire is 19:17 EST and must not run; the
               01:17 UTC fire is 20:17 EST and must.
  already-run  an edition for this UTC date is already committed. This is what
               cancels the remaining retries once one of them has produced the
               edition, and what makes a manual re-run idempotent.
  no-session   no NYSE session has closed since the previous edition's cutoff
               (the morning after a market holiday). Note this is deliberately
               *not* "was yesterday a trading day" — a Monday run sits at 20:00
               ET Sunday and must still produce the Friday-plus-weekend edition.

Usage:
    python3 scripts/gate.py [--now ISO8601] [--force] [--edition-date DATE]

Writes `key=value` lines to stdout and, when set, to $GITHUB_OUTPUT.
"""

import argparse
import os
import re
import sys
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

sys.path.insert(0, str(Path(__file__).resolve().parent))
# Deliberately the verifier's own parser rather than a second copy: the gate
# captures a baseline that the verifier compares against, so the two must agree
# on what counts as a log entry or the baseline means nothing.
from verify_edition import highest_edition  # noqa: E402

ET = ZoneInfo("America/New_York")
REPO = Path(__file__).resolve().parent.parent

# Hours past midnight ET at which a run is considered late enough to cover the
# session that just closed. 16:00 close + 4h = 20:00.
CUTOFF_HOUR_ET = 20

# --- right of way ----------------------------------------------------------
# The workflow's own cron entries are a FALLBACK. The primary trigger is a
# scheduled task on Anthropic's scheduler, which dispatches the workflow at
# :20 past the cutoff hour — 20:20 ET on both sides of the US clock change,
# which is why there are two of them, one per half of the year.
#
# Those two schedules sit three minutes apart. In winter the `17 1` cron is
# 20:17 ET and the task dispatches at 20:20 ET, so a punctual cron fire and
# the primary are both in flight at once; the concurrency group then queues
# the second, it resumes with a checkout pinned to the commit before the
# first one's push, decides the edition is missing, and spends ~19 minutes
# rebuilding it. That is what failed on 2026-12-03 and 2026-12-04. It had
# been surviving only because GitHub's scheduler is usually late enough that
# the task wins outright and the late fire finds the edition published.
#
# So a fallback fire yields: it skips until it is this many minutes past the
# cutoff. 30 is chosen to sit above the primary's +20 and below the next
# cron's +77 (21:17 ET in winter), so the primary always goes first and the
# fallback still covers a genuine miss — an hour later, which is the right
# trade for a trigger that has not missed a weekday in thirty tries.
FALLBACK_GRACE_MIN = 30

# GitHub event names that are a fallback rather than the primary trigger. A
# workflow_dispatch is the primary (or a human, who should not be made to
# wait); anything else is a cron retry.
FALLBACK_EVENTS = frozenset({"schedule"})

EDITION_RE = re.compile(r"^Daily_Economic_Briefing_(\d{4}-\d{2}-\d{2}|\d{8})(?:_.*)?\.pdf$")
SPEC_RE = re.compile(r"^daily-economic-briefing-spec-(\d{4}-\d{2}-\d{2}T\d{4}Z)\.md$")


def nyse_sessions(start: date, end: date) -> list[date]:
    """NYSE trading sessions in [start, end], inclusive.

    Imported lazily and allowed to raise: a run that cannot determine the real
    market calendar must fail loudly rather than guess at holidays.
    """
    if end < start:
        return []
    import pandas_market_calendars as mcal

    sched = mcal.get_calendar("NYSE").schedule(
        start_date=start.isoformat(), end_date=end.isoformat()
    )
    return [d.date() for d in sched.index]


def latest_edition_date(repo: Path) -> date | None:
    """Date of the most recent committed edition, across both naming eras."""
    found = []
    for pdf in (repo / "editions").glob("*.pdf"):
        m = EDITION_RE.match(pdf.name)
        if not m:
            continue
        raw = m.group(1)
        fmt = "%Y-%m-%d" if "-" in raw else "%Y%m%d"
        found.append(datetime.strptime(raw, fmt).date())
    return max(found) if found else None


def latest_spec(repo: Path) -> Path:
    """Newest spec by its embedded timestamp.

    Matching strictly on the timestamp pattern means a stray or hand-renamed
    file in spec/ cannot silently become the instructions for the next run.
    """
    specs = []
    for p in (repo / "spec").glob("*.md"):
        m = SPEC_RE.match(p.name)
        if m:
            specs.append((m.group(1), p))
    if not specs:
        raise SystemExit(
            "no spec matching daily-economic-briefing-spec-<ISO>.md found in spec/"
        )
    return max(specs)[1]


def decide(now_utc: datetime, repo: Path, force: bool, edition_date: date | None,
           event: str = ""):
    now_et = now_utc.astimezone(ET)
    ed_date = edition_date or now_utc.date()
    prev_ed = latest_edition_date(repo)

    def skip(reason):
        return {"should_run": "false", "skip_reason": reason, "edition_date": ed_date.isoformat()}

    if not force:
        if now_et.hour < CUTOFF_HOUR_ET:
            return skip(f"too early — {now_et:%H:%M} ET is before the {CUTOFF_HOUR_ET}:00 ET cutoff")
        if prev_ed == ed_date:
            return skip(f"edition {ed_date} already published")
        # Checked after "already published" so that the common case — a later
        # retry finding the work done — still reports the reason that explains
        # itself, rather than one about waiting for a trigger that has been.
        if event in FALLBACK_EVENTS:
            past = (now_et.hour - CUTOFF_HOUR_ET) * 60 + now_et.minute
            if past < FALLBACK_GRACE_MIN:
                return skip(
                    f"yielding — {now_et:%H:%M} ET is {past}m past the cutoff and this "
                    f"is a fallback fire; the scheduled task dispatches at :20 and gets "
                    f"right of way until {FALLBACK_GRACE_MIN}m"
                )

    # The window ends with the session that has actually closed. On the normal
    # schedule now_et.hour is always >= 20, so this is today and the branch is a
    # no-op — but --force can land at any hour, and a window running to
    # now_et.date() at 00:30 ET would include a session that has not yet opened.
    window_end = (
        now_et.date() if now_et.hour >= CUTOFF_HOUR_ET else now_et.date() - timedelta(days=1)
    )

    # The previous edition covered the session(s) up to 20:00 ET on the day
    # before its own date, so that is where this window starts.
    prev_cutoff = (prev_ed - timedelta(days=1)) if prev_ed else (window_end - timedelta(days=1))
    covered = nyse_sessions(prev_cutoff + timedelta(days=1), window_end)

    if not covered and not force:
        return skip(f"no NYSE session has closed since {prev_cutoff}")

    spec = latest_spec(repo)
    next_spec = repo / "spec" / f"daily-economic-briefing-spec-{now_utc:%Y-%m-%dT%H%M}Z.md"
    if next_spec.name <= spec.name:
        # Only reachable if the clock moved backwards or a spec was stamped in
        # the future; nudge forward so ordering — and therefore resolution of
        # "latest" — stays monotonic.
        next_spec = repo / "spec" / f"daily-economic-briefing-spec-{now_utc + timedelta(minutes=1):%Y-%m-%dT%H%M}Z.md"

    return {
        "should_run": "true",
        "skip_reason": "",
        "edition_date": ed_date.isoformat(),
        # Report the real cutoff on a normal run; on a forced off-hours run,
        # report the close of the last session in the window, so the stated
        # cutoff never sits after data the run is not supposed to have.
        "cutoff_et": (
            now_et.strftime("%Y-%m-%d %H:%M ET")
            if now_et.hour >= CUTOFF_HOUR_ET
            else f"{window_end} {CUTOFF_HOUR_ET}:00 ET"
        ),
        "window_start_et": f"{prev_cutoff} 20:00 ET",
        "sessions_covered": ",".join(d.isoformat() for d in covered) or "none",
        "prev_edition_date": prev_ed.isoformat() if prev_ed else "none",
        "spec_path": str(spec.relative_to(repo)),
        # Surfaced so the run can be told how big the thing it is carrying
        # forward already is. Verification only sees the size afterwards,
        # which is too late to act on it.
        "spec_bytes": str(spec.stat().st_size),
        # The baseline for "did this run log a new edition?", read here because
        # here is the only point at which the previous spec is certainly still
        # the previous spec. Verification used to re-read the file afterwards,
        # which on 2026-12-23 had been overwritten with the new spec's content:
        # the check then compared the new spec against itself, could not see a
        # higher number, and discarded a spec that was correct. Blank when the
        # spec carries no numbered log entries; verification falls back to
        # reading the file in that case.
        "spec_max_edition": (
            "" if (max_ed := highest_edition(spec.read_text(encoding="utf-8"))) is None
            else str(max_ed)
        ),
        "next_spec_path": str(next_spec.relative_to(repo)),
        "pdf_path": f"editions/Daily_Economic_Briefing_{ed_date}.pdf",
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--now", help="ISO-8601 UTC instant; defaults to the real clock")
    ap.add_argument("--force", action="store_true", help="bypass all three skip checks")
    ap.add_argument("--edition-date", help="override the edition date (YYYY-MM-DD)")
    ap.add_argument("--event", default="",
                    help="the GitHub event that triggered this run. 'schedule' marks "
                         "it a fallback fire, which yields to the primary trigger for "
                         "the first %d minutes past the cutoff." % FALLBACK_GRACE_MIN)
    ap.add_argument("--repo", default=str(REPO))
    args = ap.parse_args()

    now = (
        datetime.fromisoformat(args.now.replace("Z", "+00:00")).astimezone(timezone.utc)
        if args.now
        else datetime.now(timezone.utc)
    )
    ed = date.fromisoformat(args.edition_date) if args.edition_date else None

    out = decide(now, Path(args.repo), args.force, ed, args.event)

    lines = [f"{k}={v}" for k, v in out.items()]
    print("\n".join(lines))
    if gh := os.environ.get("GITHUB_OUTPUT"):
        with open(gh, "a", encoding="utf-8") as fh:
            fh.write("\n".join(lines) + "\n")

    if out["should_run"] == "true":
        print(f"\n::notice::Generating edition {out['edition_date']} "
              f"covering {out['sessions_covered']} (cutoff {out['cutoff_et']})", file=sys.stderr)
    else:
        print(f"\n::notice::Skipping: {out['skip_reason']}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
