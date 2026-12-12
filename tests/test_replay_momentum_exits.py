from decimal import Decimal as D

from national_team import paper_account_v5 as ledger
from scripts.replay_momentum_exits import exit_rule, replay


def fixture():
    pos = dict(id="day:R_BOUNCE:X", stock="X", entry_session="T",
               strategy_experiment_id="EXP-0017", entry_open_raw="100")
    bars = {"510300": {"T": {}, "U": {}, "V": {}},
            "X": {"T": {"high": "102"}, "U": {"high": "110"}, "V": {"high": "190"}}}
    return pos, bars


def test_trailing_uses_only_completed_highs_and_respects_gaps():
    pos, bars = fixture()
    rule = exit_rule("C", bars)
    bar = dict(open=D(102), low=D(98), high=D(110), close=D(105))
    assert rule(pos, bar, 0) is None
    assert rule(pos, bar, 1) is None
    assert rule(pos, bar, 2) == (D(102), "GAP_STOP_AT_OPEN")
    assert rule(pos, dict(bar, open=D(108)), 2) == (D("106.70"), "STOP_TOUCH_OHLC_STOP_FIRST")
    bars["X"]["T"]["high"] = "103"
    assert rule(pos, bar, 1)[0] == D(100)


def test_hard_stop_and_expiry_and_legacy_isolation():
    pos, bars = fixture()
    bar = dict(open=D(99), low=D(95), high=D(102), close=D(98))
    for mode in "ABC":
        assert exit_rule(mode, bars)(pos, bar, 1)[0] == D(97)
    rule = exit_rule("D", bars)
    assert rule(pos, bar, 1) is None
    assert rule(pos, bar, 2)[0] == D(98)
    assert rule(dict(pos, strategy_experiment_id="LEGACY_V5"), bar, 1)[0] == D(97)
    assert rule(dict(pos, id="day:EARLY_ENTRY:X"), bar, 1)[0] == D(97)


def test_archive_matched_entries_and_common_horizon():
    original = ledger._exit_order
    report = replay()
    assert ledger._exit_order is original
    assert report["trade_authorized"] is False
    arms = report["arms"]
    assert [arms[m]["net_cny"] for m in "ABCD"] == ["-384.69", "35.94", "-249.24", "197.46"]
    for a in arms.values():
        assert a["count"] == 7 and a["wins"] == 3
        assert D(a["net_cny"]) - D(a["excess_to_t2_cny"]) == D("199.90")
        assert D(a["without_best_cny"]) < 0
        assert all(t["entry_session"] < t["exit_session"] <= "2026-12-11" for t in a["trades"])
