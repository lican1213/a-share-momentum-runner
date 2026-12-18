"""EXP-0020: offline, single-process, paired R_BOUNCE exit comparison."""
import json
import sys
from decimal import Decimal as D
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from national_team import paper_account_v5 as ledger
from scripts.replay_v5_opening_order import RUN, closing_windows, inputs


def exit_rule(mode, bars):
    """Use the ledger's original bracket for legacy positions and the control."""
    original = ledger._exit_order
    days = sorted(bars["510300"])
    if mode not in ("A", "B", "C", "D"):
        raise ValueError("unknown policy")

    def decide(pos, bar, age):
        if (mode == "A" or pos["strategy_experiment_id"] != "EXP-0017"
                or ":R_BOUNCE:" not in pos["id"]):
            return original(pos, bar, age)
        if age < 1:
            return None
        entry = D(pos["entry_open_raw"])
        stop = entry * D(".97")
        if mode == "C":
            start = days.index(pos["entry_session"])
            prior = days[start:start + age]
            if len(prior) != age:
                raise ValueError("missing prior calendar")
            peak = max(D(bars[pos["stock"]][day]["high"]) for day in prior)
            if peak >= entry * D("1.03"):
                stop = max(entry, peak * D(".97"))
        if mode != "D":
            if bar["open"] <= stop:
                return bar["open"], "GAP_STOP_AT_OPEN"
            if bar["low"] <= stop:
                return stop, "STOP_TOUCH_OHLC_STOP_FIRST"
        if age >= 2:
            return bar["close"], "T_PLUS_2_PLANNED_CLOSE_PROXY"
        return None
    return decide


def signature(trades):
    return sorted((t["id"], t["entry_session"], t["shares"], t["stock_notional_entry_cny"],
                   t["s0_notional_entry_cny"]) for t in trades)


def replay():
    source, events, bars = inputs()
    result = {"experiment": "EXP-0020", "source": RUN, "trade_authorized": False,
              "market_cutoff": source["last_market_session"], "arms": {}}
    reference = None
    for mode in "ABCD":
        # Process-local hook confined to this stand-alone archived simulation.
        with patch.object(ledger, "_exit_order", exit_rule(mode, bars)):
            sim = ledger.advance(None, events, asof=source["asof"], captured_at=source["capture_time"])
        account = sim["accounts"]["R_BOUNCE"]
        if (sim["source_errors"] or account["positions"] or sim["broker_orders"]
                or sim["trade_authorized"] or sim["last_market_session"] != result["market_cutoff"]):
            raise ValueError("incomplete or conflicting simulation")
        trades = sorted((t for t in account["closed_trades"]
                         if t["strategy_experiment_id"] == "EXP-0017"), key=lambda t: t["id"])
        if not trades:
            raise ValueError("no eligible trades")
        if reference is None:
            reference = signature(trades)
        if signature(trades) != reference:
            raise ValueError("different entries; cannot attribute effects to exits")
        pnl = [D(t["net_pnl_cny"]) for t in trades]
        excess = []
        for trade, net in zip(trades, pnl):
            fixed = closing_windows([trade], bars)[2]
            if fixed["paired"] != 1:
                raise ValueError("missing T+2 comparison")
            # Keep proceeds in cash to T+2. Use the same ETF exit for all arms.
            excess.append(D(fixed["excess_cny"]) + net - D(fixed["net_cny"]))
        top = pnl.index(max(pnl))
        result["arms"][mode] = {
            "count": len(trades), "wins": sum(x > 0 for x in pnl),
            "net_cny": str(sum(pnl)), "excess_to_t2_cny": str(sum(excess)),
            "best_id": trades[top]["id"], "without_best_cny": str(sum(pnl) - pnl[top]),
            "trades": [{k: t[k] for k in ("id", "entry_session", "shares", "exit_session",
                                          "exit_price_raw", "exit_reason", "net_pnl_cny")}
                       for t in trades],
        }
    return result


if __name__ == "__main__":
    print(json.dumps(replay(), indent=2))
