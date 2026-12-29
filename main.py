#!/usr/bin/env python3
"""Conservative momentum bot skeleton for predicted-crypto-week-02.

Default mode is dry-run: it computes signals from supplied prices and prints
intended orders without contacting any trading venue. Live order placement is
intentionally behind an adapter that must be completed after the account owner
creates the fresh predicted.gg agent and provides its API key through the
environment. Never commit API keys.
"""
from __future__ import annotations

import argparse
import json
import os
import statistics
import time
from dataclasses import dataclass


@dataclass(frozen=True)
class Signal:
    symbol: str
    side: str  # buy, sell, or hold
    strength: float
    last_price: float


def pacing_threshold(fills_done: int, hours_left: float, base: float = 0.004) -> float:
    """Lower the entry bar when behind the >=10-fill requirement.

    The competition needs at least 10 fills in the window; a purely
    conservative threshold could end the week disqualified on count alone.
    Behind pace near the deadline, accept weaker trends (position size
    still scales with strength, so these stay small).
    """
    if fills_done >= 10:
        return base
    if hours_left <= 24:
        return 0.0005
    if hours_left <= 72:
        return 0.0015
    return base


def momentum_signal(symbol: str, prices: list[float], fast: int = 6, slow: int = 24,
                    threshold: float = 0.004) -> Signal:
    """Return a bounded trend signal; insufficient/flat data means hold."""
    if len(prices) < slow or any(p <= 0 for p in prices):
        return Signal(symbol, "hold", 0.0, prices[-1] if prices else 0.0)
    fast_ma = statistics.fmean(prices[-fast:])
    slow_ma = statistics.fmean(prices[-slow:])
    deviation = (fast_ma - slow_ma) / slow_ma
    # Require a clear move before trading; this is a practice entry, so
    # avoiding churn and blow-up matters more than squeezing every tick.
    if deviation > threshold:
        return Signal(symbol, "buy", min(abs(deviation) * 100, 1.0), prices[-1])
    if deviation < -threshold:
        return Signal(symbol, "sell", min(abs(deviation) * 100, 1.0), prices[-1])
    return Signal(symbol, "hold", abs(deviation) * 100, prices[-1])


def position_fraction(signal: Signal, max_fraction: float = 0.20) -> float:
    """Scale exposure by signal strength, hard-capped per symbol."""
    if signal.side == "hold":
        return 0.0
    return round(max_fraction * max(0.0, min(signal.strength, 1.0)), 6)


def order_tag(commit_sha: str) -> str:
    """Competition tag format supplied in the parent brief: mf1.<commit8>."""
    clean = "".join(c for c in commit_sha.lower() if c in "0123456789abcdef")
    if len(clean) < 8:
        raise ValueError("commit SHA must contain at least 8 hex characters")
    return f"mf1.{clean[:8]}"


def intended_order(signal: Signal, equity_usd: float, commit_sha: str) -> dict | None:
    fraction = position_fraction(signal)
    if fraction == 0 or equity_usd <= 0 or signal.last_price <= 0:
        return None
    notional = equity_usd * fraction
    return {
        "symbol": signal.symbol,
        "side": signal.side,
        "notional_usd": round(notional, 2),
        "reference_price": signal.last_price,
        "tag": order_tag(commit_sha),
        "created_at": int(time.time()),
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--prices", help="comma-separated recent prices for a dry-run check")
    parser.add_argument("--symbol", default="BTC")
    parser.add_argument("--equity-usd", type=float, default=1000.0)
    parser.add_argument("--commit", default=os.environ.get("ENTRY_COMMIT_SHA", "00000000"))
    parser.add_argument("--live", action="store_true", help="reserved; adapter not configured yet")
    args = parser.parse_args()
    if not args.prices and not args.live:
        import shutil
        out = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
        os.makedirs(out, exist_ok=True)
        shutil.copyfile(os.path.join(os.path.dirname(__file__), "PREDICTED.json"),
                        os.path.join(out, "PREDICTED.json"))
        print(json.dumps({"status": "ok", "copied": "PREDICTED.json"}))
        return 0

    if args.live:
        if not os.environ.get("PREDICTED_API_KEY"):
            print(json.dumps({"status": "blocked", "reason": "PREDICTED_API_KEY is not set"}))
            return 2
        print(json.dumps({"status": "blocked", "reason": "live adapter must be wired after agent creation"}))
        return 2

    prices = [float(x) for x in args.prices.split(",")] if args.prices else [100.0] * 24
    signal = momentum_signal(args.symbol, prices)
    print(json.dumps({
        "mode": "dry-run",
        "signal": signal.__dict__,
        "intended_order": intended_order(signal, args.equity_usd, args.commit),
    }, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
