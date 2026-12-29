import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from main import intended_order, momentum_signal, order_tag


def test_flat_market_holds():
    assert momentum_signal("BTC", [100.0] * 24).side == "hold"


def test_rising_market_buys_with_cap():
    prices = [100.0] * 18 + [101, 102, 103, 104, 105, 106]
    signal = momentum_signal("BTC", prices)
    order = intended_order(signal, 1000, "abcdef123456")
    assert signal.side == "buy"
    assert order["notional_usd"] <= 200
    assert order["tag"] == "mf1.abcdef12"


def test_tag_requires_hex_commit():
    try:
        order_tag("xyz")
    except ValueError:
        pass
    else:
        raise AssertionError("expected ValueError")


def test_pacing_threshold_lowers_when_behind():
    from main import pacing_threshold
    assert pacing_threshold(10, 10) == 0.004   # count met: stay conservative
    assert pacing_threshold(3, 100) == 0.004   # plenty of time
    assert pacing_threshold(3, 48) == 0.0015   # behind, 3 days left
    assert pacing_threshold(3, 12) == 0.0005   # behind, last day
