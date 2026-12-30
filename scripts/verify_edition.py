"""Validate what Claude produced, before any of it is committed.

Exit codes are meaningful — the workflow branches on them:

    0   PDF and spec both good; commit everything.
    2   PDF good, spec update rejected; commit the PDF only and keep the
        previous spec as current. A bad spec would otherwise become the
        instructions for every future run, so a rejected one must not land —
        but that is no reason to withhold a briefing that is fine.
    1   PDF bad; commit nothing.

The spec checks are deliberately structural, not editorial. Claude has free
rein over the spec's content; what it may not do is ship a truncated or
half-written file, or one whose edition log the next run cannot pick up.
"""

import argparse
import os
import re
import subprocess
import sys
from datetime import date
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent

# Distinguishes "no baseline was supplied" from "the baseline is None", which
# is what a spec with no numbered log entries legitimately reads as.
_UNSET = object()

# Still four, and still exact. Sections 1-6 may now spill onto page 4 with the
# annex following below them, but that moves the boundary inside the document
# rather than adding a page: a 5-page PDF means the forced break before Annex A
# was left in on a spillover edition, or there is genuinely too much copy.
EXPECTED_PAGES = 4
MIN_PDF_BYTES = 40_000
MIN_SPEC_BYTES = 8_000
# A rewrite that loses more than this much of the previous spec is treated as a
# truncation rather than a deliberate edit.
MIN_SPEC_RATIO = 0.60

# There is deliberately no maximum. A 120,000-byte ceiling used to reject an
# oversized spec outright, which went badly on 28 October 2026: the spec came
# in at 127,499 bytes, the update was discarded, and the next run lost the
# edition it had just published from its own log. Worse, the rejection was
# self-sustaining — each failed run restarted from the same oversized base, so
# it would have failed again every morning. Growth costs tokens; it does not
# make the spec wrong, and a hard stop on it threw away correct work.
#
# What replaces it is advisory. Over this threshold the run is told to condense
# its edition log, which the spec already does sporadically on its own. The
# size and its change are reported every run either way, so growth is visible
# long before it matters rather than arriving as a surprise rejection.
CONDENSE_THRESHOLD = 100_000

# The locked structure, checked against the rendered PDF as a regex per
# section, because the documents do not use the spec's labels verbatim: the
# spec calls the last part a "Method note" and every edition renders it as a
# paragraph opening "Method:". Matching the label rather than the section is
# how a first version of this check reported the note missing from all nine
# editions, including the ones produced before this pipeline existed.
#
# Findings are reported and do not block. Withholding a good briefing over a
# formatting nit is the wrong trade — the same reasoning as exit code 2.
REQUIRED_SECTIONS = [
    ("60-second read", r"60-second read"),
    ("Market recap", r"Market recap"),
    ("Equities", r"Equities"),
    ("Macro", r"Macro"),
    ("Commodities", r"Commodities"),
    ("Derivatives", r"Derivatives"),
    ("The day ahead", r"day ahead"),
    # Section 3's policy-rate table, required from edition 48. Matched on the
    # header cell rather than any bank's name: which banks appear depends on
    # the window, but the first column header does not.
    ("Policy-rate table", r"Central\s*bank"),
    # Three annexes from edition 49: A assumptions/corrections/status,
    # B unverified items, C sources. A PDF missing Annex C is the tell that a
    # run followed the old two-annex structure and put sources under B.
    ("Annex A", r"Annex\s*A"),
    ("Annex B", r"Annex\s*B"),
    ("Annex C", r"Annex\s*C"),
    ("Method note", r"Method\s*(note|:)"),
]

ok, problems = [], []


summary_rows = []


def check(label: str, passed: bool, detail: str = "") -> bool:
    (ok if passed else problems).append(f"{label}{f' — {detail}' if detail else ''}")
    print(f"  {'PASS' if passed else 'FAIL'}  {label}{f' — {detail}' if detail else ''}")
    summary_rows.append((label, passed, detail))
    return passed


missing_sections: list = []


def write_summary(verdict: str) -> None:
    """Append the checks to the job summary, beside the stage table."""
    path = os.environ.get("GITHUB_STEP_SUMMARY")
    if not path:
        return
    lines = ["## Edition verification", "", f"**{verdict}**", "",
             "| check | result | detail |", "|---|---|---|"]
    lines += [f"| {lbl} | {'pass' if ok_ else 'FAIL'} | {det or ''} |"
              for lbl, ok_, det in summary_rows]
    if missing_sections:
        lines += ["", "**Locked sections missing from the rendered PDF:** "
                  + ", ".join(f"`{s}`" for s in missing_sections)
                  + " — reported, not blocking."]
    with open(path, "a", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")


def page_count(pdf: Path) -> int | None:
    try:
        out = subprocess.run(
            ["pdfinfo", str(pdf)], capture_output=True, text=True, check=True
        ).stdout
    except (subprocess.CalledProcessError, FileNotFoundError) as exc:
        print(f"  WARN  pdfinfo unavailable or failed: {exc}")
        return None
    m = re.search(r"^Pages:\s+(\d+)", out, re.M)
    return int(m.group(1)) if m else None


def verify_pdf(pdf: Path, html: Path, repo: Path) -> bool:
    print(f"\nPDF — {pdf}")
    if not check("file exists", pdf.is_file()):
        return False

    size = pdf.stat().st_size
    good = check("size is plausible", size >= MIN_PDF_BYTES, f"{size:,} bytes")

    pages = page_count(pdf)
    if pages is not None:
        # A 5-page PDF is almost always a stray forced page break, not genuine
        # overflow — see the production notes in the spec.
        good &= check("page count", pages == EXPECTED_PAGES, f"got {pages}, want {EXPECTED_PAGES}")

    if not html.is_file():
        # The prompt asks for build/briefing.html, but a run that put it
        # somewhere reasonable shouldn't lose an otherwise-good briefing.
        for candidate in (repo / "briefing.html", *sorted(repo.glob("**/briefing.html"))):
            if candidate.is_file():
                print(f"  NOTE  using {candidate.relative_to(repo)} for the citation check")
                html = candidate
                break

    if html.is_file():
        script = repo / ".claude/skills/daily-economic-briefing/scripts/check_refs.py"
        r = subprocess.run([sys.executable, str(script), str(html)], capture_output=True, text=True)
        print("    " + r.stdout.strip().replace("\n", "\n    "))
        good &= check("citations and stray tildes", r.returncode == 0)
    else:
        check("briefing.html present for citation check", False, f"{html} missing")
        good = False

    return good


# Long-form dates belong to the masthead only; the body uses d MMM yyyy.
LONG_DATE_RE = re.compile(
    r"\b\d{1,2}\s+(January|February|March|April|May|June|July|August|September"
    r"|October|November|December)\s+\d{4}\b")

# A header row that is not wrapped in <thead> does not repeat when its table
# runs onto a second page.
BARE_HEADER_RE = re.compile(r"<table[^>]*>\s*<tr>\s*<th", re.I)


def house_style_notes(pdf: Path, html: Path) -> None:
    """Advisory checks on the two house-style rules a render can get wrong.

    Advisory on purpose. A date left long or a header row left outside
    <thead> is a cosmetic fault, and withholding an otherwise-good briefing
    over one is the wrong trade — the same reasoning as the spec-size
    threshold. These print and never change the exit code.
    """
    if html.is_file():
        bare = len(BARE_HEADER_RE.findall(html.read_text(encoding="utf-8", errors="replace")))
        if bare:
            print(f"  NOTE  {bare} table header row(s) are not inside <thead>, so they "
                  f"will not repeat if the table runs onto a second page")

    # Deliberately catches everything short of an interrupt. A broken pypdf
    # install raises pyo3_runtime.PanicException, which is not an Exception at
    # all, so `except ImportError` — and even `except Exception` — sails past
    # it and this advisory check takes the whole verification down with it.
    # Found by running it in a container whose pypdf was half-built. An
    # advisory check that can fail a good briefing is worse than no check.
    try:
        from pypdf import PdfReader
        text = "\n".join(pg.extract_text() or "" for pg in PdfReader(str(pdf)).pages)
    except (KeyboardInterrupt, SystemExit):
        raise
    except BaseException as exc:  # noqa: BLE001 — see above
        print(f"  NOTE  skipped the long-date check: {type(exc).__name__}")
        return
    # One is the masthead and correct. More than that is usually a body date
    # that was not abbreviated — but a source title in Annex C can legitimately
    # carry a long date, which is why this only ever prints.
    found = LONG_DATE_RE.findall(text)
    if len(found) > 1:
        print(f"  NOTE  {len(found)} long-form dates in the PDF; the masthead is the only "
              f"one that should be. Body dates use d MMM yyyy (a dated source title in "
              f"Annex C is a false positive here)")


def figure_notes(html: Path) -> None:
    """Report any figure still published against its own caveat. Advisory.

    The repair step in briefing.yml runs check_figures.py --repair before this,
    so anything left here is a finding that cannot be fixed mechanically —
    in practice a hedged number inside 60-second-read prose. That is worth
    saying loudly in the job summary and the alert, and it is NOT worth
    withholding the edition over: by this point the PDF is otherwise sound, and
    a missing briefing costs more than one over-stated figure that the body
    text already qualifies. Preventing it belongs to the in-turn check in the
    generation step, where there is still someone to fix it properly.
    """
    if not html.is_file():
        return
    try:
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        from check_figures import scan
        findings = scan(html.read_text(encoding="utf-8", errors="replace"))
    except (KeyboardInterrupt, SystemExit):
        raise
    except BaseException as exc:  # noqa: BLE001 — as house_style_notes, never fail a good run
        print(f"  NOTE  skipped the figure check: {type(exc).__name__}")
        return
    for f in findings:
        print(f"  NOTE  {f['kind']} at {f['where']} — hedged as {f['hedge']!r}")
        print(f"::warning::A figure is published against its own caveat "
              f"({f['where']}, hedged as {f['hedge']!r}). The edition ships; fix the "
              f"wording or withhold the figure as \"see note\".")


def format_warnings(pdf: Path) -> list:
    """Sections of the locked structure missing from the rendered PDF."""
    try:
        from pypdf import PdfReader
    except ImportError:
        print("  NOTE  pypdf unavailable; skipping the structure check")
        return []
    try:
        text = "\n".join(pg.extract_text() or "" for pg in PdfReader(str(pdf)).pages)
    except Exception as exc:
        print(f"  NOTE  could not read the PDF for a structure check: {exc}")
        return []
    missing = [name for name, pattern in REQUIRED_SECTIONS
               if not re.search(pattern, text, re.I)]
    print(f"\nStructure — {'all sections present' if not missing else 'missing: ' + ', '.join(missing)}")
    return missing


def verify_spec(new: Path, prev: Path, edition_date: str,
                prev_max: int | None | object = _UNSET,
                prev_bytes: int | None = None) -> bool:
    print(f"\nSpec — {new}")
    if not check("file exists", new.is_file()):
        return False

    text = new.read_text(encoding="utf-8")
    size = len(text.encode("utf-8"))
    prev_text = prev.read_text(encoding="utf-8") if prev.is_file() else ""
    prev_size = len(prev_text.encode("utf-8"))

    # The previous spec is read-only input, so if what is on disk no longer
    # matches what the gate measured, something in this run wrote over it and
    # every "vs previous" number below is measured against the wrong file.
    # On 2026-12-23 that happened and the output read "highest edition 90 ->
    # 90", which looks like Claude forgot to log the edition rather than like
    # the baseline having been replaced by a copy of the new spec. Say which it
    # is. Advisory only: the gate's own figures are used for the verdict, so a
    # clobbered file no longer changes the outcome — it just gets reported.
    if prev_bytes is not None and prev_size != prev_bytes:
        state = "is gone from disk" if not prev.is_file() else f"is {prev_size:,} bytes on disk"
        print(f"  NOTE  {prev.name} {state} but the gate read {prev_bytes:,} — "
              f"this run changed the previous spec. Comparisons below use the "
              f"gate's figures.")
        print(f"::warning::The previous spec {prev.name} was modified or removed "
              f"during this run. It is read-only input; see the restore step.")
        prev_size = prev_bytes

    # Only a floor. A spec that is too small is half-written; one that is large
    # is merely expensive, and rejecting it loses the edition it just logged.
    good = check("not half-written", size >= MIN_SPEC_BYTES, f"{size:,} bytes")

    if prev_size:
        ratio = size / prev_size
        good &= check(
            "not truncated vs previous",
            ratio >= MIN_SPEC_RATIO,
            f"{ratio:.0%} of {prev_size:,} bytes",
        )

    # Reported, never a verdict. Both lines exist so that growth is something
    # you watch creeping up rather than something you learn about from a
    # rejected run.
    delta = f"{size - prev_size:+,} vs previous" if prev_size else "no previous spec"
    print(f"  NOTE  size {size:,} bytes ({delta})")
    if size > CONDENSE_THRESHOLD:
        print(f"  NOTE  over {CONDENSE_THRESHOLD:,} — the next run is told to "
              f"condense its edition log. This does not fail the run.")
        summary_rows.append(("spec size", True,
                             f"{size:,} bytes ({delta}) — over "
                             f"{CONDENSE_THRESHOLD:,}, condensing advised"))
    else:
        summary_rows.append(("spec size", True, f"{size:,} bytes ({delta})"))

    # The edition log is how the next run learns where its window starts and
    # what not to repeat. It is the one piece of structure the pipeline itself
    # depends on, so it is the one piece that is not Claude's to drop.
    good &= check("edition log present", re.search(r"^##\s+Edition log", text, re.M) is not None)

    logged, detail = edition_was_logged(text, prev_text, edition_date, prev_max)
    good &= check("new edition recorded in the log", logged, detail)

    return good


def highest_edition(text: str) -> int | None:
    """The highest edition number recorded in a spec's edition log.

    Only bold headings that *begin* with "Edition", so prose references such as
    "**Open threads for edition 22:**" — which name an edition before it exists
    — are not mistaken for entries.

    gate.py imports this. The baseline captured before the run and the
    comparison made after it are then the same measurement by construction: if
    the two ever used different parsers the baseline would be meaningless, and
    the coupling is what rules that out.
    """
    log = text.split("## Edition log", 1)[-1]
    nums = [int(n) for n in re.findall(r"\*\*Editions?\s+(\d{1,4})", log)]
    return max(nums) if nums else None


def edition_was_logged(new_text: str, prev_text: str, edition_date: str,
                       prev_max: int | None | object = _UNSET) -> tuple[bool, str]:
    """Did this run actually append an edition to the log?

    The log numbers its entries and writes dates in prose ("Wed 16 Sept 2026"),
    never ISO — so matching on the ISO edition date never fires. Prefer the
    edition number, which is unambiguous and survives any date style, and fall
    back to recognising the date in the shapes the log actually uses.

    `prev_max` is the baseline the gate read from the previous spec BEFORE the
    run touched anything. Pass it and the previous file on disk stops mattering
    here; omit it and the baseline is parsed from prev_text as before.
    """
    before = highest_edition(prev_text) if prev_max is _UNSET else prev_max
    after = highest_edition(new_text)
    if before is not None and after is not None:
        return after > before, f"highest edition {before} -> {after}"

    d = date.fromisoformat(edition_date)
    # The log abbreviates September as "Sept", which %b never produces, so
    # include the four-letter truncation alongside the usual renderings.
    months = {d.strftime("%b"), d.strftime("%B"), d.strftime("%B")[:4]}
    forms = {edition_date}
    for m in months:
        forms |= {f"{d.day} {m} {d.year}", f"{d:%d} {m} {d.year}",
                  f"{m} {d.day}", f"{m} {d.day}, {d.year}"}
    hit = next((f for f in forms if f in new_text), None)
    return bool(hit), f"matched {hit!r}" if hit else "no edition number or recognisable date"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--pdf", required=True)
    ap.add_argument("--html", default="build/briefing.html")
    ap.add_argument("--new-spec", required=True)
    ap.add_argument("--prev-spec", required=True)
    ap.add_argument("--edition-date", required=True)
    # Both are the gate's reading of the previous spec, taken before the run
    # could touch it. Supplying them makes the spec checks independent of
    # whether that file is still intact on disk; leaving them off falls back to
    # reading it, which is what a manual invocation wants.
    ap.add_argument("--prev-max-edition", default="",
                    help="highest edition number in the previous spec, per the gate")
    ap.add_argument("--prev-bytes", default="",
                    help="size of the previous spec in bytes, per the gate")
    ap.add_argument("--repo", default=str(REPO))
    args = ap.parse_args()

    # An empty string is "not supplied" — the workflow always passes the flag,
    # and the gate leaves the value blank when the spec has no numbered log.
    prev_max = _UNSET
    if args.prev_max_edition.strip():
        try:
            prev_max = int(args.prev_max_edition)
        except ValueError:
            print(f"::warning::--prev-max-edition {args.prev_max_edition!r} is not "
                  f"a number; reading the baseline off disk instead.")
    prev_bytes = int(args.prev_bytes) if args.prev_bytes.strip().isdigit() else None

    repo = Path(args.repo)
    pdf_ok = verify_pdf(repo / args.pdf, repo / args.html, repo)
    missing_sections[:] = format_warnings(repo / args.pdf) if pdf_ok else []
    # House style: d MMM yyyy in the body, header rows in <thead>. Advisory,
    # so these run whatever the structure check found and change no outcome.
    house_style_notes(repo / args.pdf, repo / args.html)
    figure_notes(repo / args.html)
    for sec in missing_sections:
        print(f"::warning::The rendered PDF is missing a locked section: {sec}")
    spec_ok = verify_spec(repo / args.new_spec, repo / args.prev_spec, args.edition_date,
                          prev_max, prev_bytes)

    print(f"\n{len(ok)} passed, {len(problems)} failed")
    if not pdf_ok:
        write_summary("Briefing rejected — nothing committed.")
        print("::error::Briefing failed verification — committing nothing.")
        return 1
    if not spec_ok:
        write_summary("PDF accepted; spec update rejected — previous spec stays current.")
        print("::warning::Spec update rejected — shipping the PDF and keeping the previous spec.")
        return 2
    write_summary("PDF and spec both accepted.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
