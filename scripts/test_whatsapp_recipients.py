"""Pin the WhatsApp recipient list. Run: python3 scripts/test_whatsapp_recipients.py

Two properties matter more than the parsing itself, and both are here because
this repository is public:

  * no whole phone number may reach stdout, a run summary or an error message;
  * the owner must come first, because deliver-whatsapp.yml treats recipient
    zero as the one whose failure aborts the run and whose send uploads the
    PDF that every later send reuses.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from whatsapp_recipients import mask, normalise, parse, scrub  # noqa: E402

failures = 0


def check(label, passed, detail=""):
    global failures
    failures += not passed
    print(f"{'PASS' if passed else 'FAIL'}  {label}{f' — {detail}' if detail else ''}")


# --- masking: the property the public log depends on ------------------------
check("mask keeps only the last three digits", mask("+447700900123") == "…123")
check("mask strips punctuation before counting", mask("+44 7700-900123") == "…123")
check("mask does not leak a short value", mask("12") == "…")
check("scrub masks a number embedded in an error body",
      "447700900123" not in scrub('{"error":{"message":"447700900123 invalid"}}'))
check("scrub leaves a year or an HTTP code alone", scrub("HTTP 400 in 2026") == "HTTP 400 in 2026")

# --- normalisation -----------------------------------------------------------
check("a leading + is dropped", normalise("+447700900123") == "447700900123")
check("spaces, dashes and brackets are tolerated",
      normalise(" +84 (90) 123-4567 ") == "84901234567")
check("a bare number passes through", normalise("84901234567") == "84901234567")

for bad, why in [
    ("", "empty"),
    ("not-a-number", "letters"),
    ("0447700900123", "leading zero is not a country code"),
    ("12345", "too short to be E.164"),
    ("1234567890123456", "sixteen digits exceeds E.164"),
]:
    try:
        normalise(bad)
        check(f"rejects {why}", False)
    except ValueError as exc:
        # The message is printed by an unattended public workflow, so it must
        # carry the mask and never the value. Checked as "no run of four or
        # more of the input's own digits survives", rather than against the
        # tail of the string: the earlier form compared "mber" from
        # "not-a-number" against a message that contains the word "number".
        digits = "".join(c for c in bad if c.isdigit())
        leaked = [
            digits[i:i + 4]
            for i in range(max(0, len(digits) - 3))
            if digits[i:i + 4] in str(exc)
        ]
        check(f"rejects {why}", not leaked, str(exc))

# --- ordering and de-duplication ---------------------------------------------
pairs = parse("+447700900124, +447700900125", owner="+447700900123")
check("the owner is first and labelled", pairs[0] == ("447700900123", "owner"))
check("everyone else follows in order",
      [n for n, _ in pairs] == ["447700900123", "447700900124", "447700900125"])
check("everyone else is labelled recipient",
      {r for _, r in pairs[1:]} == {"recipient"})

check("a number repeated in the list is sent to once",
      [n for n, _ in parse("+447700900124, 447700900124")] == ["447700900124"])
check("a recipient who is also the owner is sent to once, as owner",
      parse("+447700900123", owner="+447700900123") == [("447700900123", "owner")])

check("newlines work as separators",
      len(parse("+447700900124\n+447700900125\n")) == 2)
check("semicolons work as separators",
      len(parse("+447700900124; +447700900125")) == 2)
# Spaces are not separators. "+84 90 123 4567" is how the number is written
# down, and splitting on whitespace made three unusable fragments of it.
check("a number written with spaces stays one recipient",
      [n for n, _ in parse("+84 90 123 4567")] == ["84901234567"])
check("spaces and commas together still separate entries",
      [n for n, _ in parse("+84 90 123 4567 , +44 7700 900124")]
      == ["84901234567", "447700900124"])
check("an empty list parses to nothing rather than failing",
      parse("", owner="") == [])
check("an owner alone is a valid list",
      parse("", owner="+447700900123") == [("447700900123", "owner")])

# A bad entry names its position so it can be found in a secret that is write
# only from the Actions UI, where you cannot simply read the list back.
try:
    parse("+447700900124, oops")
    check("a bad entry is rejected by position", False)
except ValueError as exc:
    check("a bad entry is rejected by position", "entry 2" in str(exc), str(exc))

print(f"\n{failures} failure(s)")
sys.exit(1 if failures else 0)
