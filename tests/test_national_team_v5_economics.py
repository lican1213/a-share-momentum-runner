"""Economic audit regression on a real frozen ledger, without a live feed."""
import copy
import json
from pathlib import Path

import pytest

from national_team.left_entry_v4 import digest
from scripts.audit_national_team_v5_economics import audit


RECORD = Path(__file__).resolve().parents[1] / (
    "records/national_team_paper_accounts_v5/2026-11-25/45485167060-a1.json"
)


def snapshot():
    return json.loads(RECORD.read_text(encoding="utf-8"))


def resign(obj):
    obj.pop("snapshot_sha256")
    obj["snapshot_sha256"] = digest(obj)
    return obj


def test_real_ledger_economic_attribution():
    result = audit(snapshot())
    assert (result["filled"], result["closed"], result["open_positions"]) == (26, 24, 2)
    assert result["skips"]["ENTRY_OHLC_MISSING_NO_RETROSPECTIVE_FILL"] == 20
    assert sum(result["skips"].values()) == 42
    assert result["groups"]["all"]["wins"] == 12
    assert result["groups"]["all"]["net"] == "-541.52"
    assert result["groups"]["version:EXP-0017"]["net"] == "-575.09"
    assert result["groups"]["exit:GAP_STOP_AT_OPEN"]["net"] == "-298.35"
    assert result["same_day_reentries"] == [
        {"arm": "R_BOUNCE", "stock": "601728", "session": "2026-11-23", "net_cny": "-298.35"}
    ]


def test_refuse_tamper_and_duplicate_even_with_new_hash():
    obj = snapshot()
    obj["accounts"]["SHALLOW_DIP"]["closed_trades"][0]["net_pnl_cny"] = "999"
    with pytest.raises(ValueError, match="hash mismatch"):
        audit(obj)
    obj = snapshot()
    trades = obj["accounts"]["SHALLOW_DIP"]["closed_trades"]
    trades.append(copy.deepcopy(trades[0]))
    with pytest.raises(ValueError, match="duplicate or unmatched"):
        audit(resign(obj))


def test_missing_benchmark_never_becomes_zero():
    obj = snapshot()
    for account in obj["accounts"].values():
        for trade in account["closed_trades"]:
            trade["s0_equal_capital_pnl_cny"] = None
            trade["excess_s0_equal_capital_cny"] = None
    result = audit(resign(obj))["groups"]["all"]
    assert result["paired"] == 0
    assert result["benchmark"] is None and result["excess"] is None
    assert result["net"] == "-541.52"


def test_no_broker_orders_or_missing_arm_allowed():
    obj = snapshot()
    obj["broker_orders"] = ["not allowed"]
    with pytest.raises(ValueError, match="research-only"):
        audit(resign(obj))
    obj = snapshot()
    del obj["accounts"]["EARLY_ENTRY"]
    with pytest.raises(ValueError, match="incomplete"):
        audit(resign(obj))


def test_fixed_dec12_replay_preserves_hard_skips_and_separates_new_momentum():
    from scripts.replay_v5_opening_order import replay

    report = replay()
    assert report["trade_authorized"] is False
    assert report["original"]["n"] == 49
    arms = report["arms"]
    assert sum(x["trades"] for x in arms.values()) == 41
    assert sum(len(x["removed"]) for x in arms.values()) == 12
    assert sum(len(x["added"]) for x in arms.values()) == 4
    assert {k: (v["net_cny"], v["excess_cny"]) for k, v in arms.items()} == {
        "SHALLOW_DIP": ("-572.93", "-717.10"),
        "DEEP_DIP": ("-651.94", "-784.77"),
        "R_BOUNCE": ("-331.53", "-619.72"),
        "EARLY_ENTRY": ("-278.82", "-572.66"),
    }
    right = arms["R_BOUNCE"]
    assert "2026-11-26:R_BOUNCE:601138" in right["removed"]
    paired = right["exp0017_same_trades_through_10d"]
    assert [paired[h]["paired"] for h in (2, 3, 5, 10)] == [5] * 4
    assert paired[2]["excess_cny"] == "4.23"
    assert paired[5]["excess_cny"] == "-704.07"


def test_close_windows_do_not_fill_missing_days_or_use_unpaired_zero():
    from scripts.replay_v5_opening_order import closing_windows

    bars = {"510300": {day: {} for day in range(11)},
            "600001": {day: {} for day in range(11) if day != 7}}
    trade = {"stock": "600001", "entry_session": 0}
    result = closing_windows([trade], bars, common=True)
    for window in result.values():
        assert window == {"paired": 0, "unpaired": 1, "net_cny": None, "excess_cny": None}


def test_exp0019_walk_forward_by_actual_capture_time():
    """Feed each archived observation in order, never the final bars upfront."""
    from datetime import datetime
    from national_team.left_entry_v4 import BJ
    from national_team.paper_account_v5 import advance
    from scripts.replay_v5_opening_order import ROOT, RUN, LEDGER, read, verify

    original = read(ROOT / "records/national_team_paper_accounts_v5" / RUN)
    verify(original, "snapshot_sha256", LEDGER)
    budget_skips = {d["id"] for a in original["accounts"].values() for d in a["decisions"]
                    if d.get("reason") == "LOT_CASH_OR_RISK_BUDGET"}
    assert len(budget_skips) == 5
    root = ROOT / "records/national_team_left_outcomes_v5"
    paths = [p for p in root.glob("*/*-a1.json")
             if "2026-11-02" <= p.parent.name <= "2026-12-12"
             and p.stem.split("-")[0].isdigit() and int(p.stem.split("-")[0]) <= 48926637697]
    assert len(paths) == 182
    batches = sorted(map(read, paths), key=lambda x: x["capture_time"])
    freezes, sessions = {}, set()
    ledgers = {False: None, True: None}
    for batch in batches:
        verify(batch, "snapshot_sha256", batch["snapshot_sha256"])
        events = {False: [], True: []}
        for item in batch["results"]:
            path = item["freeze_path"]
            if path not in freezes:
                f = read(ROOT / path)
                verify(f, "freeze_payload_sha256", item["source_freeze_sha256"])
                # Second run isolates the opening-order change from earlier
                # versions of lot sizing. Never seed missing-price skips.
                limited = copy.deepcopy(f)
                for arm, policy in limited["paper_policies"].items():
                    policy["orders"] = [
                        o for o in policy["orders"]
                        if f'{f["signal_session"]}:{arm}:{o["stock"]}' not in budget_skips]
                limited.pop("freeze_payload_sha256")
                limited["freeze_payload_sha256"] = digest(limited)
                freezes[path] = (f, limited)
            assert freezes[path][0]["freeze_payload_sha256"] == item["source_freeze_sha256"]
            source = item["source_new_ohlc"]
            assert digest(source) == item["source_new_ohlc_sha256"]
            observed = datetime.fromisoformat(source["first_observed_at"]).astimezone(BJ)
            for rows in source["bars_by_symbol"].values():
                for bar in rows:
                    assert bar["date"] <= observed.date().isoformat()
                    if bar["date"] == observed.date().isoformat():
                        assert (observed.hour, observed.minute) >= (15, 5)
            sessions.update(r["date"] for r in source["bars_by_symbol"].get("510300", []))
            for limited, freeze in zip((False, True), freezes[path]):
                events[limited].append((freeze, source))
        for limited, previous in ledgers.items():
            ledger = advance(previous, events[limited], asof=batch["asof"],
                             captured_at=batch["capture_time"])
            assert not ledger["source_errors"]
            assert ledger["trade_authorized"] is False and ledger["broker_orders"] == []
            for arm, a in ledger["accounts"].items():
                if previous:
                    prior = previous["accounts"][arm]
                    for field in ("decisions", "closed_trades"):
                        assert a[field][:len(prior[field])] == prior[field]
                assert len({d["id"] for d in a["decisions"]}) == len(a["decisions"])
                assert len({t["stock"] for t in a["positions"]}) == len(a["positions"]) <= 2
                assert all(t["entry_session"] < t["exit_session"] for t in a["closed_trades"])
            ledgers[limited] = ledger

    assert len(sessions) == 29 and len(freezes) == 16
    for limited, ledger in ledgers.items():
        assert ledger["last_market_session"] == "2026-12-11"
        accounts = list(ledger["accounts"].values())
        assert all(not a["positions"] for a in accounts)
        assert sum(len(a["closed_trades"]) for a in accounts) == (41 if limited else 44)
        assert sum(d.get("reason") == "ENTRY_OHLC_MISSING_NO_RETROSPECTIVE_FILL"
                   for a in accounts for d in a["decisions"]) == 20
        for a in accounts:
            for day in sessions:
                active = [t["stock"] for t in a["closed_trades"]
                          if t["entry_session"] <= day <= t["exit_session"]]
                assert len(active) == len(set(active)) <= 2
