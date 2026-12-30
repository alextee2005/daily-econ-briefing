"""Day-over-day change for a futures instrument, within ONE contract month.

Why this exists
---------------
Edition 92 published Henry Hub as -11.80% to $3.125 and flagged it as unusually
large. The figure compared two different contract months: the $3.543 base was
January (NGF7), the $3.125 print was February (NGG27). Within each contract the
moves were -2.79% and -1.76%. Edition 93 had to correct it on page 1.

The cause was not carelessness about the number. Every row of the commodities
table already carried a contract month — WTI "(Feb/G7)", Brent "(Mar/H7)",
Henry Hub "(Jan/NGF7)" — so the discipline was written down and visible. What
was missing is that the label was ASSERTED, never verified against the fetch.
The underlying pull used Yahoo's continuous `NG=F` series, which rolls from one
contract to the next without saying so, and the label kept claiming January
after the series had moved to February.

So this module does not ask anyone to remember the rule. It makes the wrong
comparison impossible to express: a change is returned only when both prices
come from the same contract ticker, and a continuous series is refused outright
rather than silently believed. Henry Hub rolled first because its January
contract expires in late December, but WTI, Brent, gold, silver and copper all
ride the same kind of series and each will roll in its turn.

Usage:
    python3 scripts/futures_change.py --ticker NGG27.NYM --base 2026-12-23 --compare 2026-12-24
    python3 scripts/futures_change.py --front NGF27.NYM NGG27.NYM --on 2026-12-28

Exit codes: 0 a change was computed; 3 the change is indeterminate and must be
published as "see note"; 2 the request itself was refused (continuous series,
mismatched tickers). Never 1 — nothing here is allowed to fail a briefing.
"""

import argparse
import json
import re
import sys
import urllib.request
from datetime import date, datetime, timezone

CHART_URL = "https://query1.finance.yahoo.com/v8/finance/chart/{ticker}"

# A continuous/front-month series stitches successive contracts together and
# rolls between them without flagging the roll. Two prints from one of these can
# belong to two different contracts, which is exactly the edition-92 error, so
# they are refused as a source for a dated comparison. They remain fine for a
# live "where is it now" glance, which is not what this script is for.
CONTINUOUS_RE = re.compile(r"=F$|^\^")

# A dated contract ticker: a root, a month letter, a year, and an exchange
# suffix — NGF27.NYM, CLG7.NYM, BZH27.NYM. The month letter is what the roll
# changes, and it is the whole point of insisting on this shape.
#
# The root and the month letter are captured rather than re-derived. A first
# version matched the same shape but then took the root with a separate greedy
# `[A-Z]{1,3}`, which on NGG27.NYM swallowed the "G" that IS the month letter
# and read the month off "2" instead. The regex already has to backtrack to
# match at all, so the groups it settled on are the only trustworthy split.
CONTRACT_RE = re.compile(r"^([A-Z]{1,3}?)([FGHJKMNQUVXZ])(\d{1,2})\.([A-Z]{3})$")

MONTH_LETTER = {
    "F": "January", "G": "February", "H": "March", "J": "April",
    "K": "May", "M": "June", "N": "July", "Q": "August",
    "U": "September", "V": "October", "X": "November", "Z": "December",
}


def contract_month(ticker: str) -> str | None:
    """"NGG27.NYM" -> "February". None when the ticker is not a dated contract.

    Printed alongside every result so a roll is legible in the output itself
    rather than something to work out from the ticker.
    """
    m = CONTRACT_RE.match(ticker or "")
    return MONTH_LETTER.get(m.group(2)) if m else None


def fetch_chart(ticker: str, timeout: int = 30) -> dict:
    """The one network call in this module, kept at the edge on purpose.

    Everything that decides an outcome is pure and unit-tested with injected
    fixtures; this function is the only part a test cannot exercise offline.
    """
    req = urllib.request.Request(
        CHART_URL.format(ticker=ticker) + "?interval=1d&range=3mo",
        headers={"User-Agent": "daily-econ-briefing/1.0"},
    )
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8"))


def closes_by_date(payload: dict) -> dict:
    """Map ISO date -> (close, volume) from a Yahoo chart payload.

    Only the timestamped close series is read. Yahoo's own
    `chartPreviousClose` metadata disagreed with this series on every
    instrument checked at edition 93 (DXY, WTI, Brent, Henry Hub, gold), so
    that field is deliberately never consulted.
    """
    result = (payload.get("chart") or {}).get("result") or []
    if not result:
        return {}
    r0 = result[0]
    stamps = r0.get("timestamp") or []
    quote = ((r0.get("indicators") or {}).get("quote") or [{}])[0]
    closes = quote.get("close") or []
    volumes = quote.get("volume") or []
    out = {}
    for i, ts in enumerate(stamps):
        c = closes[i] if i < len(closes) else None
        if c is None:
            continue
        v = volumes[i] if i < len(volumes) else None
        d = datetime.fromtimestamp(ts, tz=timezone.utc).date().isoformat()
        out[d] = (float(c), v)
    return out


def change_within_contract(ticker: str, base_day: str, compare_day: str,
                           series: dict) -> dict:
    """The whole point of the module: a change, or a refusal with a reason.

    `series` is the output of closes_by_date, injected so this stays pure.
    """
    if CONTINUOUS_RE.search(ticker or ""):
        return {
            "status": "refused",
            "reason": (f"{ticker} is a continuous front-month series, which rolls "
                       f"between contracts without flagging it. Pull the specific "
                       f"contract-month ticker instead (e.g. NGF27.NYM, NGG27.NYM). "
                       f"This is the edition-92 Henry Hub error."),
        }
    if not CONTRACT_RE.match(ticker or ""):
        return {
            "status": "refused",
            "reason": (f"{ticker!r} is not a dated contract ticker of the form "
                       f"ROOT+MONTH+YEAR.EXCHANGE (e.g. NGG27.NYM). Without a month "
                       f"letter there is nothing to hold constant across the two dates."),
        }

    base = series.get(base_day)
    comp = series.get(compare_day)
    missing = [d for d, v in ((base_day, base), (compare_day, comp)) if v is None]
    if missing:
        return {
            "status": "indeterminate",
            "ticker": ticker,
            "month": contract_month(ticker),
            "reason": (f"{ticker} has no close for {', '.join(missing)} — a holiday, a "
                       f"contract not yet trading, or an expired one. Publish as "
                       f"\"see note\" with an Annex B line; do not substitute "
                       f"another contract."),
        }

    base_px, _ = base
    comp_px, comp_vol = comp
    pct = (comp_px - base_px) / base_px * 100.0
    out = {
        "status": "ok",
        "ticker": ticker,
        "month": contract_month(ticker),
        "base_day": base_day, "base": base_px,
        "compare_day": compare_day, "compare": comp_px,
        "pct": pct,
        "volume": comp_vol,
    }
    # Not a verdict — the figure is sound either way, both prints being the same
    # contract. It is a prompt to say WHY in the note, because an unexplained
    # large move in print is what drew the eye to edition 92 in the first place.
    if abs(pct) >= 7.0:
        out["note_required"] = (
            f"{pct:+.2f}% is large for one session. Both prints are {ticker}, so "
            f"this is not a roll artefact — but say in the row's note what drove "
            f"it, or mark it unexplained."
        )
    # A contract trading on a handful of lots is expiring and its print is not
    # the market's price. NGF7 printed $2.949 on 13 lots on 28 Dec while NGG27
    # traded 1,923 — quoting the former as "front month" would have been the
    # next instance of this same family.
    if isinstance(comp_vol, (int, float)) and comp_vol < 100:
        out["thin"] = (
            f"volume {comp_vol:,.0f} on {compare_day} — this contract is expiring and "
            f"its print is not the market's. Check whether the next month is now the "
            f"operational front month (--front)."
        )
    return out


def pick_front(candidates: list, on_day: str, series_by_ticker: dict) -> dict:
    """Which candidate contract is the operational front month on a date.

    Decided by traded volume, not by the calendar: at edition 93 NGF7 (January)
    was still nominally front month while trading 13 lots against NGG27's 1,923.
    Volume is the question that matters and the calendar is not a proxy for it.
    """
    rows = []
    for t in candidates:
        s = series_by_ticker.get(t) or {}
        px_vol = s.get(on_day)
        rows.append({
            "ticker": t, "month": contract_month(t),
            "close": px_vol[0] if px_vol else None,
            "volume": px_vol[1] if px_vol else None,
        })
    traded = [r for r in rows if isinstance(r["volume"], (int, float))]
    if not traded:
        return {"status": "indeterminate",
                "reason": f"no volume for any candidate on {on_day}", "rows": rows}
    best = max(traded, key=lambda r: r["volume"])
    return {"status": "ok", "front": best["ticker"], "month": best["month"],
            "on": on_day, "rows": rows}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--ticker", help="dated contract ticker, e.g. NGG27.NYM")
    ap.add_argument("--base", help="base date, YYYY-MM-DD")
    ap.add_argument("--compare", help="comparison date, YYYY-MM-DD")
    ap.add_argument("--front", nargs="+", metavar="TICKER",
                    help="candidate contracts to rank by volume")
    ap.add_argument("--on", help="date for --front, YYYY-MM-DD")
    ap.add_argument("--json", action="store_true", help="machine-readable output")
    args = ap.parse_args()

    if args.front:
        on = args.on or date.today().isoformat()
        series = {}
        for t in args.front:
            try:
                series[t] = closes_by_date(fetch_chart(t))
            except Exception as exc:  # noqa: BLE001 — a fetch failure is data here
                print(f"  could not fetch {t}: {type(exc).__name__}", file=sys.stderr)
                series[t] = {}
        res = pick_front(args.front, on, series)
    elif args.ticker and args.base and args.compare:
        series = {}
        # A continuous ticker is refused before any network call: the point is
        # that it cannot answer this question, not that it answers it slowly.
        if not CONTINUOUS_RE.search(args.ticker) and CONTRACT_RE.match(args.ticker):
            try:
                series = closes_by_date(fetch_chart(args.ticker))
            except Exception as exc:  # noqa: BLE001
                print(f"  could not fetch {args.ticker}: {type(exc).__name__}",
                      file=sys.stderr)
        res = change_within_contract(args.ticker, args.base, args.compare, series)
    else:
        ap.error("give --ticker with --base and --compare, or --front with --on")

    if args.json:
        print(json.dumps(res, indent=2))
    else:
        for k, v in res.items():
            if isinstance(v, float):
                v = f"{v:,.4f}"
            print(f"  {k}: {v}")

    return {"ok": 0, "indeterminate": 3, "refused": 2}.get(res.get("status"), 2)


if __name__ == "__main__":
    raise SystemExit(main())
