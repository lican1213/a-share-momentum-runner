"""EXP-0019. Offline opening-order sensitivity on the fixed Dec 12 snapshot.

Never publishes a ledger. Keep historical non-capacity skips. Alternative
closing horizons hold the corrected fills fixed, not a reinvested portfolio.
"""
from __future__ import annotations

import json
import sys
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from national_team.left_entry_v4 import digest
from national_team.paper_account_v5 import _buy, _money, _sell, advance
from scripts.audit_national_team_v5_economics import audit

RUN = "2026-12-12/48926637697-a1.json"
LEDGER = "f27e909db86ebdf84fecb232a591a201f19b122cae436bcd10a0adae93ed46c7"
BATCH = "17dc35762dc1cbe845fd7a99a5ec24a46d012096762d4ab632b0821adcead656"


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def verify(obj, field, expected):
    if (obj.get("trade_authorized") is not False or obj.get("broker_orders") != []
            or obj.get(field) != expected
            or digest({k: v for k, v in obj.items() if k != field}) != expected):
        raise ValueError("unexpected or corrupt archive")


def inputs():
    ledger = read(ROOT / "records/national_team_paper_accounts_v5" / RUN)
    batch = read(ROOT / "records/national_team_left_outcomes_v5" / RUN)
    verify(ledger, "snapshot_sha256", LEDGER)
    verify(batch, "snapshot_sha256", BATCH)
    if (batch["paper_account_snapshot_sha256"] != LEDGER
            or any(batch[k] != ledger[k] for k in ("github_run_id", "github_run_attempt"))):
        raise ValueError("unpaired ledger and feedback")
    decisions = {d["id"]: d for a in ledger["accounts"].values() for d in a["decisions"]}
    events, seen, bars = [], set(), {}
    for item in batch["results"]:
        freeze = read(ROOT / item["freeze_path"])
        verify(freeze, "freeze_payload_sha256", item["source_freeze_sha256"])
        source = item["source_new_ohlc"]
        if digest(source) != item["source_new_ohlc_sha256"]:
            raise ValueError("OHLC mismatch")
        for symbol, rows in source["bars_by_symbol"].items():
            bars.setdefault(symbol, {}).update({r["date"]: r for r in rows})
        # A local projection only. Do not attach the old digest to edited orders.
        for arm, policy in freeze["paper_policies"].items():
            keep = []
            for order in policy["orders"]:
                if order["intended_session"] > ledger["last_market_session"]:
                    continue
                key = f'{freeze["signal_session"]}:{arm}:{order["stock"]}'
                if key in seen or decisions[key]["session"] != order["intended_session"]:
                    raise ValueError("duplicate or misdated intent")
                seen.add(key)
                d = decisions[key]
                if (d["status"] == "PAPER_OPEN_PROXY_FILLED"
                        or d.get("reason") in {"ALREADY_HELD", "MAX_TWO_OPEN_POSITIONS"}):
                    keep.append(order)
            policy["orders"] = keep
        freeze.pop("freeze_payload_sha256")
        freeze["freeze_payload_sha256"] = digest(freeze)
        events.append((freeze, source))
    if seen != decisions.keys():
        raise ValueError("incomplete decision history")
    return ledger, events, bars


def closing_windows(trades, bars, *, common=False):
    """Same entry and quantities, including actual ETF lots and rounded costs."""
    days = sorted(bars["510300"])
    result = {}
    for horizon in (2, 3, 5, 10):
        net, excess = [], []
        for t in trades:
            i = days.index(t["entry_session"])
            required = 10 if common else horizon
            window = days[i:i + required + 1]
            series = bars[t["stock"]]
            if len(window) != required + 1 or any(d not in series for d in window):
                continue
            # Recover the ledger's integral ETF position from its archived cost.
            entry = Decimal(bars["510300"][window[0]]["open"])
            if not t["s0_notional_entry_cny"]:
                continue
            etf_cost = Decimal(t["s0_notional_entry_cny"])
            lots = int(etf_cost / (100 * entry))
            if lots < 1 or _money(_buy(entry, 100 * lots, etf=True)) != str(etf_cost):
                raise ValueError("unmatched ETF lots")
            cost = Decimal(t["stock_notional_entry_cny"])
            pnl = _sell(Decimal(series[window[horizon]]["close"]), t["shares"]) - cost
            etf_close = Decimal(bars["510300"][window[horizon]]["close"])
            s0 = _sell(etf_close, 100 * lots, etf=True) - etf_cost
            net.append(Decimal(_money(pnl)))
            excess.append(Decimal(_money(pnl - s0 * cost / etf_cost)))
        result[horizon] = {"paired": len(net), "unpaired": len(trades) - len(net),
                           "net_cny": _money(sum(net)) if net else None,
                           "excess_cny": _money(sum(excess)) if net else None}
    return result


def replay():
    original, events, bars = inputs()
    before = audit(original)
    sim = advance(None, events, asof=original["asof"], captured_at=original["capture_time"])
    if sim["source_errors"] or sim["last_market_session"] != original["last_market_session"]:
        raise ValueError("conflicting quotes or calendar mismatch")
    result = {"experiment": "EXP-0019", "source_run": RUN, "trade_authorized": False,
              "scope": "OFFLINE_SENSITIVITY_NOT_NEW_TRADES", "original": before["groups"]["all"],
              "arms": {}}
    for arm, account in sim["accounts"].items():
        if account["positions"] or account["summary"]["paired_s0_trades"] != len(account["closed_trades"]):
            raise ValueError("open or unpaired trades in fixed snapshot")
        trades = account["closed_trades"]
        prior = {t["id"] for t in original["accounts"][arm]["closed_trades"]}
        now = {t["id"] for t in trades}
        result["arms"][arm] = {
            "removed": sorted(prior - now), "added": sorted(now - prior),
            "trades": len(now), "net_cny": account["realized_pnl_cny"],
            "excess_cny": account["summary"]["realized_excess_s0_equal_capital_cny"],
            "fixed_fills_close_only": closing_windows(trades, bars),
            "same_trades_through_10d": closing_windows(trades, bars, common=True),
            "exp0017_same_trades_through_10d": closing_windows(
                [t for t in trades if t["strategy_experiment_id"] == "EXP-0017"],
                bars, common=True),
        }
    return result


if __name__ == "__main__":
    print(json.dumps(replay(), indent=2))
