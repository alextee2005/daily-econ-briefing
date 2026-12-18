"""Who receives the briefing on WhatsApp.

WhatsApp is keyed on phone numbers, not on the opaque chat ids Telegram
issues, and a phone number is personal data of a far more sensitive kind: it
is the same identifier the person's bank, their contacts and every data broker
uses. This repository is public, and so is every Actions log and run summary
it produces. So nothing here ever prints a whole number — `mask()` keeps the
last three digits, enough to tell two recipients apart in a failure table and
not enough to dial, exactly as scripts/subscribers.py does for chat ids.

The list is small and fixed by design. It is read from the
WHATSAPP_RECIPIENTS secret rather than committed or held in the Worker's KV,
because at this size the secret *is* the store: there is no enrolment flow to
serve, no /stop to honour and no entitlement to compute. The Telegram side
keeps all of that; see docs/WHATSAPP_DELIVERY.md for why the two channels are
deliberately not sharing a list.

WHATSAPP_OWNER_PHONE, when set, is placed first and marked as the owner. That
ordering is load-bearing in deliver-whatsapp.yml: the owner's send is the one
that uploads the PDF and issues the media id every later send reuses, so when
it fails the run is broken rather than one recipient being stale, and the
workflow stops instead of limping on.

Numbers are given in E.164 — country code first, no spaces, no dashes, a
leading + optional. They are normalised to bare digits, which is what the
Cloud API's `to` field takes. A number that is not plausibly E.164 is a
configuration error and is reported as one, by position and by mask, never by
value: a typo'd number is somebody's real phone, and whoever that is did not
ask to be in this list.

Usage:
    WHATSAPP_RECIPIENTS="+447700900123, +84 90 123 4567" \\
        python3 scripts/whatsapp_recipients.py list
    ... | python3 scripts/whatsapp_recipients.py list --with-role
"""

import argparse
import os
import re
import sys

# E.164 allows a maximum of 15 digits including the country code. The lower
# bound is deliberately loose: national number lengths vary from seven digits
# upwards and rejecting a valid short one is worse than passing a wrong one
# through to Meta, which will refuse it with a clear error anyway.
_E164 = re.compile(r"^\+?[1-9]\d{6,14}$")

# Six digits or more, so a year, an HTTP code or a count survives untouched and
# only something number-shaped is masked. Mirrors subscribers.py's _ID_RE.
_DIGITS = re.compile(r"\d{6,}")


def mask(number) -> str:
    """A phone number safe for a public log."""
    s = re.sub(r"\D", "", str(number))
    return f"…{s[-3:]}" if len(s) > 3 else "…"


def scrub(text: str) -> str:
    """Mask every number-shaped run in free text, for error bodies and logs."""
    return _DIGITS.sub(lambda m: mask(m.group()), text)


def normalise(raw: str) -> str:
    """A bare-digit E.164 number, or raise ValueError.

    The error message carries the mask and never the value, so it is safe to
    print from an unattended workflow whose log is public.
    """
    candidate = re.sub(r"[\s\-()./]", "", raw.strip())
    if not candidate:
        raise ValueError("empty")
    if not _E164.match(candidate):
        raise ValueError(
            f"{mask(candidate)!r} is not a plausible E.164 number "
            "(country code first, 7-15 digits, no leading zero)"
        )
    return candidate.lstrip("+")


def parse(raw: str, owner: str = "") -> list[tuple[str, str]]:
    """(number, role) pairs: the owner first when one is configured.

    Separators are commas, semicolons and newlines, so the secret can be
    pasted as one line or as a list without a format to remember. Spaces are
    deliberately NOT separators: people write their numbers as "+84 90 123
    4567", and splitting on whitespace turned one such entry into three
    unusable fragments. normalise() strips the spaces inside an entry instead.

    Duplicates are dropped and order is otherwise preserved — a repeated
    number would otherwise send the same PDF twice to the same phone, which
    reads as a bug in the briefing rather than in the list.
    """
    out: list[tuple[str, str]] = []
    seen: set[str] = set()

    def add(value: str, role: str, position: str) -> None:
        try:
            number = normalise(value)
        except ValueError as exc:
            raise ValueError(f"{position}: {exc}") from None
        if number in seen:
            return
        seen.add(number)
        out.append((number, role))

    if owner.strip():
        add(owner, "owner", "WHATSAPP_OWNER_PHONE")

    for index, field in enumerate(re.split(r"[,;\n]+", raw.strip()), start=1):
        if field.strip():
            add(field, "recipient", f"WHATSAPP_RECIPIENTS entry {index}")

    return out


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("command", choices=["list"])
    ap.add_argument(
        "--with-role",
        action="store_true",
        help="print 'number role' rather than the number alone",
    )
    args = ap.parse_args()

    try:
        pairs = parse(
            os.environ.get("WHATSAPP_RECIPIENTS", ""),
            os.environ.get("WHATSAPP_OWNER_PHONE", ""),
        )
    except ValueError as exc:
        # Never fatal-by-silence: an unreadable list means nobody gets the
        # briefing, so say which entry and stop.
        print(f"::error::WhatsApp recipient list is unusable - {exc}", file=sys.stderr)
        return 1

    if not pairs:
        print(
            "::error::No WhatsApp recipients. Set WHATSAPP_RECIPIENTS "
            "(and optionally WHATSAPP_OWNER_PHONE).",
            file=sys.stderr,
        )
        return 1

    for number, role in pairs:
        print(f"{number} {role}" if args.with_role else number)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
