"""Pin the spec-validation logic. Run: python3 scripts/test_verify.py

The edition-log check shipped broken: it looked for the ISO edition date in a
log that writes dates only in prose ("Wed 16 Sept 2026"). It could never pass,
so every run would have returned exit code 2 and the spec would have stayed
frozen at the seed forever — silently disabling the continuity the whole
pipeline depends on. These cases exist so that cannot recur.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from verify_edition import (  # noqa: E402
    REQUIRED_SECTIONS,
    edition_was_logged,
    highest_edition,
)

REPO = Path(__file__).resolve().parent.parent
SEED = sorted((REPO / "spec").glob("daily-economic-briefing-spec-*.md"))[0].read_text()

CASES = [
    # label, new spec text, expected
    ("new entry in the log's own prose style",
     SEED + "\n\n**Edition 22 (most recent — full detail)** — Thu 17 Sept 2026, window Wed 16 Sept.\n",
     True),
    ("new entry written with an ISO date instead",
     SEED + "\n\n**Edition 22** — 2026-09-17, covering 2026-09-16.\n",
     True),
    ("spec carried forward with no new entry",
     SEED,
     False),
    # The seed's own "**Open threads for edition 22:**" line names an edition
    # before it exists; counting prose mentions would read it as an entry.
    ("prose mention of a future edition, no entry",
     SEED + "\n\nStill thinking about edition 22 and edition 23.\n",
     False),
    ("condensed-range heading still parses",
     SEED + "\n\n**Editions 22–24 (condensed):** three quiet sessions.\n",
     True),
]

failures = 0
for label, text, want in CASES:
    got, detail = edition_was_logged(text, SEED, "2026-09-17")
    passed = got == want
    failures += not passed
    print(f"{'PASS' if passed else 'FAIL'}  {label}")
    if not passed:
        print(f"      want {want}, got {got} ({detail})")

# With no log in either file, fall back to recognising the date itself.
got, _ = edition_was_logged("## Edition log\nThu 17 Sept 2026 — first edition.\n", "", "2026-09-17")
failures += not got
print(f"{'PASS' if got else 'FAIL'}  cold start falls back to a prose date match")

# --- the baseline must not come from a file this run can overwrite -----------
# On 2026-12-23 the generation step wrote the carried-forward spec over the
# PREVIOUS spec's path as well as the new one. Both files then read as edition
# 90, "90 -> 90" is not an increase, and a correct spec was discarded along
# with that edition's log entry. The gate now reads the baseline before the run
# starts and passes it in, so a clobbered previous file cannot invert the test.
NEW = SEED + "\n\n**Edition 22 (most recent — full detail)** — Thu 17 Sept 2026.\n"
CLOBBERED = NEW  # what the previous spec looked like after being overwritten

BASELINE_CASES = [
    ("clobbered previous spec still passes when the gate supplies the baseline",
     CLOBBERED, highest_edition(SEED), True),
    ("and without the baseline it is exactly the 2026-12-23 false negative",
     CLOBBERED, "omit", False),
    ("an intact previous spec is unaffected by passing the baseline",
     SEED, highest_edition(SEED), True),
]
for label, prev_text, baseline, want in BASELINE_CASES:
    if baseline == "omit":
        got, detail = edition_was_logged(NEW, prev_text, "2026-09-17")
    else:
        got, detail = edition_was_logged(NEW, prev_text, "2026-09-17", baseline)
    passed = got == want
    failures += not passed
    print(f"{'PASS' if passed else 'FAIL'}  {label}")
    if not passed:
        print(f"      want {want}, got {got} ({detail})")

# The baseline must not become a way to wave through a spec that genuinely
# logged nothing: same baseline, but a new spec with no new entry.
got, detail = edition_was_logged(SEED, SEED, "2026-09-17", highest_edition(SEED))
failures += got
print(f"{'PASS' if not got else 'FAIL'}  a baseline does not excuse a spec with no new entry")
if got:
    print(f"      want False, got True ({detail})")

# None is a real answer (a spec with no numbered entries), so it has to be
# distinguishable from "no baseline was supplied" — hence the sentinel.
got, _ = edition_was_logged("## Edition log\nThu 17 Sept 2026 — first edition.\n",
                            "irrelevant, must not be read", "2026-09-17", None)
failures += not got
print(f"{'PASS' if got else 'FAIL'}  an explicit None baseline falls back to the date match")

# The parser the gate imports must agree with what the log actually contains.
failures += not (highest_edition(SEED) is not None)
print(f"{'PASS' if highest_edition(SEED) is not None else 'FAIL'}  "
      f"highest_edition reads the seed's log (got {highest_edition(SEED)})")
no_log = highest_edition("no edition log in this document at all")
failures += no_log is not None
print(f"{'PASS' if no_log is None else 'FAIL'}  highest_edition returns None with no log")

# --- the structure check must match sections, not the spec's labels ----------
# A first version matched the literal string "Method note" and reported it
# missing from all nine committed editions, including ones produced before this
# pipeline existed — every edition renders it as a paragraph opening "Method:".
import re  # noqa: E402

REAL_FOOTERS = [
    "Method: every figure traces to a named source in Annex B",
    "Method note: produced by an automated recurring research process",
    "Method:  produced by an automated recurring research/drafting process",
]
pattern = dict(REQUIRED_SECTIONS)["Method note"]
for footer in REAL_FOOTERS:
    hit = re.search(pattern, footer, re.I) is not None
    failures += not hit
    print(f"{'PASS' if hit else 'FAIL'}  method footer recognised: {footer[:46]}...")

# And it must still notice a document that genuinely has no method section.
absent = re.search(pattern, "Annex B — Sources\n[1] AP wire\n[2] Federal Reserve", re.I) is None
failures += not absent
print(f"{'PASS' if absent else 'FAIL'}  a document with no method section is still flagged")

print(f"\n{failures} failure(s)")
sys.exit(1 if failures else 0)
