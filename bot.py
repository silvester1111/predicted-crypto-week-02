#!/usr/bin/env python3
"""Live bot: Kraken public OHLC -> momentum signal -> predicted.gg orders.
Tags every race order mf1.<commit8>.<n>. Key from PREDICTED_API_KEY env."""
import json, os, time, urllib.request
from main import momentum_signal, pacing_threshold, position_fraction

API = "https://predicted.gg/v1"
SYMBOLS = {"BTC-USD": "XBTUSD", "ETH-USD": "ETHUSD", "SOL-USD": "SOLUSD"}
DEADLINE = 1799027640  # 2027-01-04T21:54:00Z

def get(url, key=None):
    h = {"Authorization": f"Bearer {key}"} if key else {}
    return json.load(urllib.request.urlopen(urllib.request.Request(url, headers=h), timeout=30))

def closes(pair):
    d = get(f"https://api.kraken.com/0/public/OHLC?pair={pair}&interval=60")
    rows = next(v for k, v in d["result"].items() if k != "last")
    return [float(r[4]) for r in rows[-48:]]

def main():
    key = os.environ["PREDICTED_API_KEY"]
    commit8 = os.environ["ENTRY_COMMIT_SHA"][:8]
    state_path = os.environ.get("BOT_STATE", "bot_state.json")
    state = json.load(open(state_path)) if os.path.exists(state_path) else {"n": 0, "fills": 0}
    while time.time() < DEADLINE:
        try:
            acct = get(f"{API}/account", key)
            equity = float(acct.get("equity") or acct.get("cash") or 100000)
            orders = get(f"{API}/orders?after=0", key)
            olist = orders.get("orders", orders if isinstance(orders, list) else [])
            state["fills"] = sum(1 for o in olist if float(o.get("filled_qty") or 0) > 0)
            hours_left = (DEADLINE - time.time()) / 3600
            thr = pacing_threshold(state["fills"], hours_left)
            for sym, pair in SYMBOLS.items():
                px = closes(pair)
                sig = momentum_signal(sym, px, threshold=thr)
                frac = position_fraction(sig, 0.10)
                if sig.side == "hold" or frac == 0:
                    continue
                notional = equity * frac
                qty = round(notional / px[-1], 6)
                if qty <= 0:
                    continue
                state["n"] += 1
                body = {"client_order_id": f"mf1.{commit8}.{state['n']}", "symbol": sym,
                        "asset_class": "crypto", "side": sig.side, "qty": str(qty),
                        "type": "market", "time_in_force": "gtc"}
                req = urllib.request.Request(f"{API}/orders", data=json.dumps(body).encode(),
                    headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"})
                try:
                    r = json.load(urllib.request.urlopen(req, timeout=30))
                    print(time.strftime("%FT%TZ", time.gmtime()), sym, sig.side, qty, r.get("order", {}).get("status"), flush=True)
                except Exception as e:
                    print("order error", sym, e, flush=True)
            json.dump(state, open(state_path, "w"))
        except Exception as e:
            print("loop error", e, flush=True)
        time.sleep(3600)

if __name__ == "__main__":
    main()
