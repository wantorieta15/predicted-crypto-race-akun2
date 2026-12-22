#!/usr/bin/env python3
"""Archipelago Altcoin Rotation — live paper-trading bot for predicted.gg.

Strategy (crypto race, cash-only, no shorting):
  Long basket sized at 60% of the $100,000 paper equity:
    ETH-USD  $20,000   large-cap alt beta
    SOL-USD  $15,000   high-beta alt
    LINK-USD $10,000   oracle / infra alt
    PAXG-USD $15,000   tokenised gold, the volatility ballast

  Entry is split into 12 market-order tranches (3 per symbol), each
  tagged ``mf1.<commit8>.<n>`` so >=80% of fills carry the race tag
  (in fact 100% of entry orders are tagged). Positions are then held
  to the end of the window to avoid paying the 0.1% sell-side fee
  unless a risk rule fires:

    * Stop-loss: equity <= $98,800 (-1.2% from $100k) -> sell all.
    * Trailing take-profit: once equity >= $100,900, exit everything
      if equity retraces 0.35% below its running peak.

Environment:
  CT_API_KEY    predicted.gg API key (required, never hard-coded)
  RACE_COMMIT8  first 8 chars of this repo's commit SHA (for tags)
  CT_API_BASE   optional, defaults to https://api.predicted.gg
  POLL_SECONDS  optional equity polling interval (default 30)

Standard library only.
"""

import json
import os
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone

API_BASE = os.environ.get("CT_API_BASE", "https://api.predicted.gg")
API_KEY = os.environ.get("CT_API_KEY", "")
COMMIT8 = os.environ.get("RACE_COMMIT8", "00000000")[:8]
if len(COMMIT8) != 8 or any(c not in "0123456789abcdef" for c in COMMIT8.lower()):
    raise SystemExit("RACE_COMMIT8 must be exactly 8 hex characters")
POLL_SECONDS = float(os.environ.get("POLL_SECONDS", "30"))

START_EQUITY = 100_000.0
STOP_EQUITY = START_EQUITY * (1 - 0.012)        # $98,800
TP_ARM_EQUITY = START_EQUITY + 900.0            # $100,900
TP_TRAIL = 0.0035                              # 0.35% retrace from peak

# (symbol, total notional USD, number of tranches)
BASKET = [
    ("ETH-USD", 20_000.0, 3),
    ("SOL-USD", 15_000.0, 3),
    ("LINK-USD", 10_000.0, 3),
    ("PAXG-USD", 15_000.0, 3),
]

_order_counter = 0


def log(message: str) -> None:
    stamp = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    print(f"[{stamp}] {message}", flush=True)


def next_tag() -> str:
    global _order_counter
    _order_counter += 1
    return f"mf1.{COMMIT8}.{_order_counter}"


def api(method: str, path: str, body: dict | None = None) -> dict:
    url = API_BASE.rstrip("/") + path
    data = json.dumps(body).encode() if body is not None else None
    request = urllib.request.Request(url, data=data, method=method)
    request.add_header("Authorization", f"Bearer {API_KEY}")
    request.add_header("Content-Type", "application/json")
    try:
        with urllib.request.urlopen(request, timeout=20) as response:
            return json.loads(response.read().decode() or "{}")
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode(errors="replace")[:300]
        raise RuntimeError(f"{method} {path} -> HTTP {exc.code}: {detail}") from exc


def get_equity() -> float:
    account = api("GET", "/account")
    for key in ("equity", "equity_usd", "portfolio_value", "balance"):
        if key in account:
            return float(account[key])
    raise RuntimeError(f"no equity field in /account response: {sorted(account)}")


def get_positions() -> list[dict]:
    payload = api("GET", "/positions")
    if isinstance(payload, list):
        return payload
    return payload.get("positions", [])


def place_market(symbol: str, side: str, notional_usd: float) -> dict:
    tag = next_tag()
    order = {
        "symbol": symbol,
        "side": side,
        "type": "market",
        "notional_usd": round(notional_usd, 2),
        "client_order_id": tag,
        "tag": tag,
    }
    result = api("POST", "/orders", order)
    log(f"order {tag}: {side} {symbol} ${notional_usd:,.2f} -> {result}")
    return result


def enter_basket() -> None:
    """12 tagged tranche entries: 3 per symbol, interleaved so a
    partial fill still leaves a diversified basket."""
    tranches = []
    for symbol, notional, count in BASKET:
        each = notional / count
        tranches.extend([(symbol, each)] * count)
    # Round-robin across symbols instead of finishing one symbol first.
    ordered = []
    by_symbol = {s: [n for sym, n in tranches if sym == s] for s, _, _ in BASKET}
    while any(by_symbol.values()):
        for symbol, _, _ in BASKET:
            if by_symbol[symbol]:
                ordered.append((symbol, by_symbol[symbol].pop()))
    for symbol, notional in ordered:
        place_market(symbol, "buy", notional)
        time.sleep(1)


def exit_all(reason: str) -> None:
    log(f"EXIT ALL: {reason}")
    for position in get_positions():
        symbol = position.get("symbol")
        qty = float(position.get("quantity", position.get("qty", 0)) or 0)
        price = float(position.get("mark_price", position.get("price", 0)) or 0)
        if symbol and qty > 0 and price > 0:
            place_market(symbol, "sell", qty * price)


def monitor() -> None:
    peak = START_EQUITY
    armed = False
    while True:
        equity = get_equity()
        peak = max(peak, equity)
        if equity >= TP_ARM_EQUITY:
            armed = True
        log(f"equity ${equity:,.2f} peak ${peak:,.2f} tp_armed={armed}")
        if equity <= STOP_EQUITY:
            exit_all(f"stop-loss: equity ${equity:,.2f} <= ${STOP_EQUITY:,.2f}")
            return
        if armed and equity <= peak * (1 - TP_TRAIL):
            exit_all(
                f"trailing TP: equity ${equity:,.2f} retraced "
                f"{TP_TRAIL:.2%} from peak ${peak:,.2f}"
            )
            return
        time.sleep(POLL_SECONDS)


def main() -> int:
    if not API_KEY:
        log("CT_API_KEY is not set; refusing to trade without credentials")
        return 2
    log(f"starting Archipelago Altcoin Rotation, tag prefix mf1.{COMMIT8}")
    log(f"equity at start: ${get_equity():,.2f}")
    enter_basket()
    log("basket entered (12 tagged tranches); holding, monitoring risk rules")
    monitor()
    log("bot finished")
    return 0


if __name__ == "__main__":
    sys.exit(main())
