"""LLM Wiki must prioritize actual national-team run facts over legacy momentum."""
import json
import copy
import pytest
from pathlib import Path
from scripts.national_team_wiki import enumerate_records,generate,router_feedback_check
from national_team.left_entry_v4 import digest

def save(root,folder,name,data,day=None):
    if day is None:
        asof=data.get("asof") if isinstance(data,dict) else None
        day=asof if isinstance(asof,str) and len(asof)==10 else "2026-10-28"
    path=root/"records"/folder/day/name
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(data),encoding="utf-8")
    return path

def seal(obj):
    obj['snapshot_sha256'] = digest({k: v for k, v in obj.items() if k != 'snapshot_sha256'})
    return obj

def save_verified_pair(root, name, ledger, day=None):
    arms = ("SHALLOW_DIP", "DEEP_DIP", "R_BOUNCE", "EARLY_ENTRY")
    for arm in arms:
        ledger["accounts"].setdefault(arm, {"decisions": []}).setdefault("summary", {})
    if day is None:
        asof = ledger.get("asof")
        capture = ledger.get("capture_time")
        if isinstance(asof, str) and len(asof) == 10:
            day = asof
        elif isinstance(capture, str) and len(capture) >= 10:
            day = capture[:10]
        elif isinstance(ledger.get("last_market_session"), str) and len(ledger["last_market_session"]) == 10:
            day = ledger["last_market_session"]
        else:
            day = "2026-10-28"
    ledger["asof"] = day
    if not ledger.get("capture_time"):
        ledger["capture_time"] = f"{day}T15:00:00+08:00"
    ledger.update(github_run_id=name.split("-")[0], github_run_attempt="1",
                  trade_authorized=False, broker_orders=[])
    seal(ledger)
    path = save(root, "national_team_paper_accounts_v5", name, ledger, day=day)
    save(root, "national_team_left_outcomes_v5", name, seal({
        "github_run_id": ledger["github_run_id"],
        "github_run_attempt": ledger["github_run_attempt"],
        "asof": day,
        "capture_time": ledger["capture_time"],
        "trade_authorized": False, "broker_orders": [],
        "paper_account_snapshot_sha256": ledger["snapshot_sha256"],
        "paper_account_summary": {arm: ledger["accounts"][arm]["summary"] for arm in arms},
    }), day=day)
    return path

def make_router(run, signal_session, observed_at, outcome, *,
                source_run=None, source_sha=None, capture_time=None):
    source_run = str(outcome.get("github_run_id")) if source_run is None else str(source_run)
    source_sha = outcome.get("snapshot_sha256") if source_sha is None else source_sha
    capture = outcome.get("capture_time") if capture_time is None else capture_time
    return seal({
        "github_run_id": str(run),
        "signal_session": signal_session,
        "observed_at": observed_at,
        "feedback_source_outcomes_run_id": source_run,
        "feedback_source_outcomes_snapshot_sha256": source_sha,
        "feedback": {"feedback_source": {
            "latest_outcomes_run_id": source_run,
            "latest_outcomes_snapshot_sha256": source_sha,
            "latest_outcomes_capture_time": capture,
            "integrity": "MATCHED",
        }},
    })

def save_router(root, name, router, day=None):
    if day is None:
        observed = router.get("observed_at")
        day = observed[:10] if isinstance(observed, str) and len(observed) >= 10 else "2026-10-28"
    return save(root, "national_team_router", name, router, day=day)

def test_latest_failed_run_and_latest_complete_research_are_distinct(tmp_path):
    (tmp_path/"wiki"/"indices").mkdir(parents=True)
    (tmp_path/"wiki"/"compiled").mkdir(parents=True)
    save(tmp_path,"national_team_etf","910-a1.json",
         {"run_id":"910","asof_requested":"2026-10-28",
          "status":"ATTEMPTED_NO_COMPLETE_FACTOR"})
    save(tmp_path,"national_team_merged","909-a1.json",
         {"run_id":"909","asof_requested":"2026-10-28",
          "status":"FULL_FOUR_ETF_SHARES_NAV_OBSERVED_RESEARCH",
          "funding_event":{"four_etf_factor":{
            "trade_date":"2026-10-27","daily_net_creation_proxy_cny":"5612203530",
            "five_day":{"net_creation_pct_initial_aum":"0.291066"}}}})
    save(tmp_path,"national_team_watch","908-a1.json",
         {"run_id":"908","status":"INDEX_PROXY_RESEARCH_WATCHLIST",
          "funding_date":"2026-10-27","pool_weight_coverage":"0.42",
          "research_ranking":{"ranked_from_n_stocks":30}})
    observed=enumerate_records(tmp_path)
    out=generate(tmp_path,now="2026-10-28",records=observed)
    assert out["last_complete_four_run"]=="909"
    text=(tmp_path/"wiki"/"compiled"/"briefing.md").read_text()
    assert "run 910" in text and "run 909" in text
    assert "5612203530" in text
    assert "run 908" in text
    assert "指数权重非ETF真实PCF" in text
    assert text.startswith("---\nid: COMPILED-BRIEFING")
    assert "historical alpha confirmed" not in text
    index=(tmp_path/"wiki"/"indices"/"national-team.md").read_text()
    assert "records/national_team" in index
    assert "909-a1.json" in index
    out2=generate(tmp_path,now="2026-10-28")
    assert out2["national_team_records"]==3
    assert text==(tmp_path/"wiki"/"compiled"/"briefing.md").read_text()

def test_no_source_records_never_create_false_success(tmp_path):
    out=generate(tmp_path,now="2026-10-28")
    assert out["last_complete_four_run"] is None
    brief=(tmp_path/"wiki"/"compiled"/"briefing.md").read_text()
    assert "无可复核持久化记录" in brief
    assert "独立样本外净超额收益" in brief

def test_v5_briefing_reports_pending_intents_without_false_fills(tmp_path):
    save(tmp_path, "national_team_merged", "900-a1.json",
         {"funding_event": {"four_etf_factor": {
             "trade_date": "2026-11-18", "daily_net_creation_proxy_cny": "100",
             "five_day": {}}}})
    save(tmp_path, "national_team_router", "901-a1.json", {
        "signal_session": "2026-11-19", "selected_policy": "SHALLOW_DIP",
        "status": "NEW_FUNDING_EVENT",
        "funding": {"funding_basis": "SHARE_PROXY",
                    "exchange_shares_complete": False, "exchange_nav_complete": False},
        "feedback": {"paired_10d_events": 1, "exp0017_cohort": {
            "EARLY_ENTRY": {"10": {"matured_clusters": 0}},
            "R_BOUNCE": {"10": {"matured_clusters": 0}}}}})
    save(tmp_path, "national_team_left_entry_v5", "902-a1.json", {
        "signal_session": "2026-11-19",
        "measurement": {"next_session": "2026-11-20"},
        "paper_policies": {arm: {"orders": [{"stock": "600000"}, {"stock": "600001"}]}
                           for arm in ("SHALLOW_DIP", "DEEP_DIP", "R_BOUNCE", "EARLY_ENTRY")}})
    save_verified_pair(tmp_path, "903-a1.json", {
        "last_market_session": "2026-11-19", "source_event_count": 8,
        "accounts": {"SHALLOW_DIP": {"decisions": [
            {"id": "2026-11-18:SHALLOW_DIP:600003", "status": "PAPER_OPEN_PROXY_FILLED"},
            {"id": "2026-11-18:SHALLOW_DIP:600004", "status": "PAPER_ENTRY_SKIPPED",
             "reason": "MAX_TWO_OPEN_POSITIONS"}]}}})
    generate(tmp_path, now="2026-11-20")
    brief = (tmp_path / "wiki/compiled/briefing.md").read_text()
    assert "纸面开盘入场 1、合法跳过 1" in brief
    assert "最新冻结 2026-11-19：8条意向，已纸面入场 0、按规则跳过 0、迟到不补单 0、无账户决策 8" in brief
    assert "执行日待读回：预定 2026-11-20" in brief
    assert "不能在收盘归档前宣称已执行" in brief
    assert "最近源端完整日 2026-11-18" in brief
    assert "早期 0、追涨 0" in brief
    assert "默认组 SHALLOW_DIP" in brief

    # Later capture cannot turn the old frozen order into an executed fill.
    path = tmp_path / "records/national_team_paper_accounts_v5/2026-11-19/903-a1.json"
    obj = json.loads(path.read_text())
    obj["last_market_session"] = "2026-11-20"
    obj["asof"] = "2026-11-20"
    obj["capture_time"] = "2026-11-20T15:00:00+08:00"
    save_verified_pair(tmp_path, "903-a1.json", obj, day="2026-11-20")
    generate(tmp_path, now="2026-11-20")
    later = (tmp_path / "wiki/compiled/briefing.md").read_text()
    assert "8条意向，已纸面入场 0、按规则跳过 0、迟到不补单 0、无账户决策 8" in later
    assert "生产缺口：账户市场日已达到预定执行日" in later

def test_v5_provenance_readback_with_all_four_accounts(tmp_path):
    summary = {"cash_cny": "25000", "open_positions": 2}
    arms = ("SHALLOW_DIP", "DEEP_DIP", "R_BOUNCE", "EARLY_ENTRY")
    accounts = {arm: {"summary": summary, "decisions": []} for arm in arms}
    accounts["SHALLOW_DIP"]["decisions"] = [
        {"id": f"2026-11-19:SHALLOW_DIP:{stock}", "status": "PAPER_OPEN_PROXY_FILLED"}
        for stock in ("600958", "600999")]
    accounts["DEEP_DIP"]["decisions"] = [
        {"id": "2026-11-19:DEEP_DIP:000792", "status": "PAPER_ENTRY_SKIPPED",
         "reason": "ENTRY_OHLC_MISSING_NO_RETROSPECTIVE_FILL"}]
    save(tmp_path, "national_team_left_entry_v5", "902-a1.json", {
        "signal_session": "2026-11-19", "measurement": {"next_session": "2026-11-20"},
        "paper_policies": {
            "SHALLOW_DIP": {"orders": [{"stock": "600958"}, {"stock": "600999"}]},
            "DEEP_DIP": {"orders": [{"stock": "000792"}]}}})
    ledger = seal({"github_run_id": "903", "github_run_attempt": "1", "trade_authorized": False,
                   "broker_orders": [], "last_market_session": "2026-11-20",
                   "asof": "2026-11-21", "capture_time": "2026-11-21T02:45:00+08:00",
                   "accounts": accounts})
    save(tmp_path, "national_team_paper_accounts_v5", "903-a1.json", ledger)
    outcome = seal({"github_run_id": "903", "github_run_attempt": "1", "trade_authorized": False,
                    "broker_orders": [], "capture_time": "2026-11-21T02:50:00+08:00",
                    "asof": "2026-11-21",
                    "paper_account_snapshot_sha256": ledger["snapshot_sha256"],
                    "paper_account_summary": {arm: summary for arm in arms},
                    "results": [{"policy_results": {"DEEP_DIP": {
                        "errors": {"510300": "rate limit"}}}}]})
    saved = save(tmp_path, "national_team_left_outcomes_v5", "903-a1.json", outcome)
    save(tmp_path, "national_team_router", "901-a1.json", {
        "github_run_id": "901", "signal_session": "2026-11-20",
        "observed_at": "2026-11-21T02:24:00+08:00",
        "status": "ALREADY_FROZEN_FOR_SESSION"})
    generate(tmp_path, now="2026-11-22")
    brief = (tmp_path/"wiki/compiled/briefing.md").read_text()
    assert "3条意向，已纸面入场 2、按规则跳过 1、迟到不补单 0、无账户决策 0" in brief
    assert "MATCHED_SNAPSHOT" in brief
    assert "本次OHLC跟踪来源异常（全批次）：510300" in brief
    assert "后续路由反馈读回仍待验收" in brief
    assert "NO_STATUS_FIELD" in (tmp_path/"wiki/indices/national-team.md").read_text()
    # Matching run and account summary are NOT sufficient when hash link is wrong.
    outcome["paper_account_snapshot_sha256"] = "wrong"
    saved.write_text(json.dumps(seal(outcome)))
    generate(tmp_path, now="2026-11-22")
    assert "NOT_VERIFIED" in (tmp_path/"wiki/compiled/briefing.md").read_text()


def test_v5_stale_ledger_at_future_due_and_overdue_dates(tmp_path):
    save(tmp_path, "national_team_left_entry_v5", "101-a1.json", {
        "signal_session": "2026-11-20", "measurement": {"next_session": "2026-11-23"},
        "paper_policies": {"SHALLOW_DIP": {"orders": [{"stock": "600958"}]}}})
    paper = save_verified_pair(tmp_path, "102-a1.json", {
        "last_market_session": "2026-11-20",
        "accounts": {"SHALLOW_DIP": {"summary": {}, "decisions": []}}})
    generate(tmp_path, now="2026-11-22")
    assert "预定市场日尚未到达" in (tmp_path/"wiki/compiled/briefing.md").read_text()
    generate(tmp_path, now="2026-11-23")
    assert "执行日待读回" in (tmp_path/"wiki/compiled/briefing.md").read_text()
    generate(tmp_path, now="2026-11-24")
    overdue = (tmp_path/"wiki/compiled/briefing.md").read_text()
    assert "OVERDUE_MARKET_READBACK" in overdue
    assert "预定市场日尚未到达" not in overdue
    # Late intent is an explicit negative decision, never an unfilled open intent.
    ledger = json.loads(paper.read_text())
    ledger["last_market_session"] = "2026-11-23"
    ledger["asof"] = "2026-11-23"
    ledger["capture_time"] = "2026-11-23T15:00:00+08:00"
    ledger["accounts"]["SHALLOW_DIP"]["decisions"] = [{
        "id": "2026-11-20:SHALLOW_DIP:600958",
        "status": "LATE_INTENT_NO_BACKFILL"}]
    save_verified_pair(tmp_path, "102-a1.json", ledger, day="2026-11-23")
    generate(tmp_path, now="2026-11-24")
    assert "迟到不补单 1、无账户决策 0" in (tmp_path/"wiki/compiled/briefing.md").read_text()


def test_v5_duplicate_decision_and_duplicate_freeze_are_not_green(tmp_path):
    account = {"summary": {}, "decisions": [
        {"id": "2026-11-19:SHALLOW_DIP:600958", "status": "PAPER_OPEN_PROXY_FILLED"},
        {"id": "2026-11-19:SHALLOW_DIP:600958", "status": "PAPER_ENTRY_SKIPPED"}]}
    frozen = {"signal_session": "2026-11-19", "measurement": {"next_session": "2026-11-20"},
              "paper_policies": {"SHALLOW_DIP": {"orders": [{"stock": "600958"}]}}}
    path = save(tmp_path, "national_team_left_entry_v5", "101-a1.json", frozen)
    arms = ("SHALLOW_DIP", "DEEP_DIP", "R_BOUNCE", "EARLY_ENTRY")
    ledger = seal({"github_run_id": "102", "github_run_attempt": "1",
                   "trade_authorized": False, "broker_orders": [],
                   "last_market_session": "2026-11-20",
                   "accounts": {arm: account if arm=="SHALLOW_DIP"
                                else {"summary": {}, "decisions": []} for arm in arms}})
    save(tmp_path, "national_team_paper_accounts_v5", "102-a1.json", ledger)
    outcome = seal({"github_run_id": "102", "github_run_attempt": "1",
                    "trade_authorized": False, "broker_orders": [],
                    "paper_account_snapshot_sha256": ledger["snapshot_sha256"],
                    "paper_account_summary": {arm: {} for arm in arms}})
    save(tmp_path, "national_team_left_outcomes_v5", "102-a1.json", outcome)
    generate(tmp_path, now="2026-11-21")
    brief = (tmp_path/"wiki/compiled/briefing.md").read_text()
    assert "EVIDENCE_CONFLICT" in brief
    assert "NOT_VERIFIED" in brief and "MATCHED_SNAPSHOT" not in brief
    assert "已纸面入场 1、按规则跳过 0" not in brief
    frozen["paper_policies"]["SHALLOW_DIP"]["orders"].append({"stock": "600958"})
    path.write_text(json.dumps(frozen))
    generate(tmp_path, now="2026-11-21")
    assert "最新冻结意向重复" in (tmp_path/"wiki/compiled/briefing.md").read_text()


def test_v5_mutated_hash_and_missing_arm_are_not_green(tmp_path):
    arms = ("SHALLOW_DIP", "DEEP_DIP", "R_BOUNCE", "EARLY_ENTRY")
    ledger = seal({"github_run_id": "102", "github_run_attempt": "1",
                   "trade_authorized": False, "broker_orders": [],
                   "last_market_session": "2026-11-21",
                   "asof": "2026-11-21", "capture_time": "2026-11-21T02:45:00+08:00",
                   "accounts": {arm: {"summary": {"open_positions": 0}, "decisions": []}
                                for arm in arms}})
    paper = save(tmp_path, "national_team_paper_accounts_v5", "102-a1.json", ledger)
    outcome = seal({"github_run_id": "102", "github_run_attempt": "1",
                    "asof": "2026-11-21", "capture_time": "2026-11-21T02:50:00+08:00",
                    "trade_authorized": False, "broker_orders": [],
                    "paper_account_snapshot_sha256": ledger["snapshot_sha256"],
                    "paper_account_summary": {arm: ledger["accounts"][arm]["summary"] for arm in arms}})
    saved = save(tmp_path, "national_team_left_outcomes_v5", "102-a1.json", outcome)
    generate(tmp_path, now="2026-11-22")
    assert "MATCHED_SNAPSHOT" in (tmp_path/"wiki/compiled/briefing.md").read_text()
    # Tamper a decision without changing the declared digest or summary.
    ledger["accounts"]["SHALLOW_DIP"]["decisions"].append({
        "id": "2026-11-20:SHALLOW_DIP:600958", "status": "PAPER_OPEN_PROXY_FILLED"})
    paper.write_text(json.dumps(ledger))
    generate(tmp_path, now="2026-11-22")
    assert "NOT_VERIFIED" in (tmp_path/"wiki/compiled/briefing.md").read_text()
    # Even internally consistent checksums cannot compensate for a missing fourth account.
    del ledger["accounts"]["EARLY_ENTRY"]
    seal(ledger)
    paper.write_text(json.dumps(ledger))
    outcome["paper_account_snapshot_sha256"] = ledger["snapshot_sha256"]
    del outcome["paper_account_summary"]["EARLY_ENTRY"]
    saved.write_text(json.dumps(seal(outcome)))
    generate(tmp_path, now="2026-11-22")
    assert "MATCHED_SNAPSHOT" not in (tmp_path/"wiki/compiled/briefing.md").read_text()


def test_v5_all_batch_errors_and_later_router_without_provenance(tmp_path):
    outcome = seal({"github_run_id": "110", "capture_time": "2026-11-21T02:50:00+08:00",
                    "results": [{"policy_results": {"DEEP_DIP": {"errors": {"510300": "rate limit"}}}},
                                {"policy_results": {"DEEP_DIP": {"errors": {}}}}],
                    "trade_authorized": False, "broker_orders": []})
    save(tmp_path, "national_team_left_outcomes_v5", "110-a1.json", outcome)
    route_path = save(tmp_path, "national_team_router", "111-a1.json", {
        "observed_at": "2026-11-21T03:00:00+08:00", "github_run_id": "111"})
    generate(tmp_path, now="2026-11-22")
    brief = (tmp_path/"wiki/compiled/briefing.md").read_text()
    assert "本次OHLC跟踪来源异常（全批次）：510300" in brief
    assert "UNVERIFIED_SOURCE_SNAPSHOT" in brief
    assert "MATCHED_SOURCE_SNAPSHOT" not in brief
    route = json.loads(route_path.read_text())
    route["feedback_source_outcomes_run_id"] = "110"
    route["feedback_source_outcomes_snapshot_sha256"] = outcome["snapshot_sha256"]
    route_path.write_text(json.dumps(route))
    generate(tmp_path, now="2026-11-22")
    brief = (tmp_path/"wiki/compiled/briefing.md").read_text()
    assert "UNVERIFIED_SOURCE_SNAPSHOT" in brief
    assert "MATCHED_SOURCE_SNAPSHOT" not in brief


def test_current_daily_uses_real_v5_not_retired_companions(tmp_path, monkeypatch):
    from national_team import daily_report
    root=Path(__file__).resolve().parents[1]
    run="46321493126-a1.json"
    for folder in ("national_team_paper_accounts_v5", "national_team_left_outcomes_v5"):
        p=root/"records"/folder/"2026-11-30"/run
        save(tmp_path,folder,run,json.loads(p.read_text(encoding="utf-8")),day="2026-11-30")
    generate(tmp_path,now="2026-11-30")
    daily=tmp_path/"wiki/compiled/national_team_daily.md"
    original=daily.read_text(encoding="utf-8")
    assert "2026-11-27" in original and "MATCHED_SNAPSHOT" in original
    assert "R_BOUNCE 持仓 601138 100股" in original
    assert "SHALLOW_DIP 本市场日平仓 002142" in original
    assert "310.46" in original and "-409.89" in original
    assert "V2 S1（ETF资金强度" not in original
    monkeypatch.setattr(daily_report,"ROOT",tmp_path)
    daily_report.main()
    assert daily.read_text(encoding="utf-8")==original
    generate(tmp_path,now="2026-11-30")
    assert daily.read_text(encoding="utf-8")==original
    p=tmp_path/"records/national_team_paper_accounts_v5/2026-11-30"/run
    ledger=json.loads(p.read_text())
    ledger["accounts"]["R_BOUNCE"]["positions"][0]["shares"]=999
    p.write_text(json.dumps(ledger))
    generate(tmp_path,now="2026-11-30")
    revised=daily.read_text(encoding="utf-8")
    assert "NOT_VERIFIED" in revised
    assert "R_BOUNCE 持仓" not in revised


def _copy_real_v5_pair(root: Path, target: Path, day: str, run: str):
    for folder in ("national_team_paper_accounts_v5", "national_team_left_outcomes_v5"):
        source = root / "records" / folder / day / run
        save(target, folder, run, json.loads(source.read_text(encoding="utf-8")), day=day)


def test_daily_report_flags_stale_valuations_on_real_1215_ledger(tmp_path):
    root = Path(__file__).resolve().parents[1]
    _copy_real_v5_pair(root, tmp_path, "2026-12-15", "49492538076-a1.json")
    generate(tmp_path, now="2026-12-15")
    for name in ("briefing.md", "national_team_daily.md"):
        view = (tmp_path / "wiki/compiled" / name).read_text(encoding="utf-8")
        assert "STALE_VALUATION" in view and "估值过时" in view
        assert ("账户市场日 2026-12-15，但 6 个持仓估值仍停留在 2026-12-14"
                "（SHALLOW_DIP 2、DEEP_DIP 2、R_BOUNCE 2）") in view
        assert "| STALE_VALUATION |" in view
        assert "| STALE_PRICE |" not in view
        assert "不代表 2026-12-15 收盘估值" in view


def test_daily_report_does_not_false_flag_current_real_1216_ledger(tmp_path):
    root = Path(__file__).resolve().parents[1]
    _copy_real_v5_pair(root, tmp_path, "2026-12-16", "49721558536-a1.json")
    generate(tmp_path, now="2026-12-16")
    for name in ("briefing.md", "national_team_daily.md"):
        view = (tmp_path / "wiki/compiled" / name).read_text(encoding="utf-8")
        assert "STALE_VALUATION" not in view and "估值过时" not in view
        assert "账户市场日期 **2026-12-15**" in view
        assert "| CURRENT_CLOSE_PROXY |" in view
        assert view.count("估值 2026-12-15 @") == 6


def test_latest_current_ledger_does_not_surface_older_stale_record(tmp_path):
    root = Path(__file__).resolve().parents[1]
    _copy_real_v5_pair(root, tmp_path, "2026-12-15", "49492538076-a1.json")
    _copy_real_v5_pair(root, tmp_path, "2026-12-16", "49721558536-a1.json")
    generate(tmp_path, now="2026-12-16")
    for name in ("briefing.md", "national_team_daily.md"):
        view = (tmp_path / "wiki/compiled" / name).read_text(encoding="utf-8")
        assert "STALE_VALUATION" not in view and "估值过时" not in view
        assert "| CURRENT_CLOSE_PROXY |" in view
        assert "估值 2026-12-14 @" not in view


def _valuation_position(arm, stock, mark_session, **extra):
    position = {
        "id": f"2026-12-14:{arm}:{stock}", "stock": stock, "shares": 100,
        "entry_session": "2026-12-14", "entry_open_raw": "10.00",
        "last_mark_close": "10.10",
    }
    if mark_session is not ...:
        position["last_mark_session"] = mark_session
    position.update(extra)
    return position


def _write_valuation_ledger(tmp_path, target_session, positions_by_arm):
    arms = ("SHALLOW_DIP", "DEEP_DIP", "R_BOUNCE", "EARLY_ENTRY")
    accounts = {}
    for arm in arms:
        positions = positions_by_arm.get(arm, [])
        accounts[arm] = {
            "positions": positions,
            "closed_trades": [],
            "decisions": [],
            "summary": {"open_positions": len(positions), "cash_cny": "30000",
                        "equity_after_estimated_exit_cost_cny": "30000",
                        "closed_trades": 0, "net_pnl_cny": "0",
                        "realized_excess_s0_equal_capital_cny": "0",
                        "mark_status": "CURRENT_CLOSE_PROXY" if positions else "CASH_ONLY"},
        }
    save_verified_pair(tmp_path, "500-a1.json", {
        "last_market_session": target_session,
        "capture_time": "2026-12-15T15:59:07+08:00",
        "accounts": accounts,
    })
    generate(tmp_path, now="2026-12-15")
    return {name: (tmp_path / "wiki/compiled" / name).read_text(encoding="utf-8")
            for name in ("briefing.md", "national_team_daily.md")}


def test_valuation_dates_classify_stale_missing_unparseable_later_and_current(tmp_path):
    views = _write_valuation_ledger(tmp_path, "2026-12-15", {
        "SHALLOW_DIP": [
            _valuation_position("SHALLOW_DIP", "600001", "2026-12-15"),
            _valuation_position("SHALLOW_DIP", "600002", "2026-12-16"),
        ],
        "DEEP_DIP": [_valuation_position("DEEP_DIP", "600003", "2026-12-14")],
        "R_BOUNCE": [
            _valuation_position("R_BOUNCE", "600004", ...),
            _valuation_position("R_BOUNCE", "600005", "not-a-date"),
        ],
    })
    for name, view in views.items():
        assert "STALE_VALUATION" in view
        assert ("账户市场日 2026-12-15，但 1 个持仓估值仍停留在 2026-12-14"
                "（DEEP_DIP 1）") in view
        assert "VALUATION_UNVERIFIABLE" in view
        assert "3 个持仓估值日无法核验" in view
        assert "估值日缺失 1（R_BOUNCE 1）" in view
        assert "估值日无法解析 1（R_BOUNCE 1）" in view
        assert "估值日晚于目标交易日 1（SHALLOW_DIP 1）" in view
        assert "估值 2026-12-15 @10.10" in view
        assert "估值无法核验（估值日缺失）" in view
        assert "估值无法核验（估值日无法解析）" in view
        assert "（无法核验：估值日晚于目标交易日）" in view
        assert "估值 2026-12-16 @10.10" in view  # later date is unverifiable, not normal/stale
        assert "估值 2026-12-14 @10.10（估值过时）" in view
        assert "None" not in view


def test_valuation_same_day_is_normal_without_false_warning(tmp_path):
    views = _write_valuation_ledger(tmp_path, "2026-12-15", {
        "SHALLOW_DIP": [_valuation_position("SHALLOW_DIP", "600001", "2026-12-15")],
    })
    for view in views.values():
        assert "STALE_VALUATION" not in view and "估值过时" not in view
        assert "VALUATION_UNVERIFIABLE" not in view and "估值无法核验" not in view
        assert "估值 2026-12-15 @10.10" in view
        assert "None" not in view


def test_summary_table_uses_derived_valuation_status_for_mixed_groups(tmp_path):
    # Ledger summaries deliberately say CURRENT_CLOSE_PROXY throughout; the
    # daily report must derive each row's status from its own position marks.
    views = _write_valuation_ledger(tmp_path, "2026-12-15", {
        "SHALLOW_DIP": [
            _valuation_position("SHALLOW_DIP", "600001", "2026-12-15"),
            _valuation_position("SHALLOW_DIP", "600002", "2026-12-14"),
        ],
        "DEEP_DIP": [
            _valuation_position("DEEP_DIP", "600003", "2026-12-15"),
            _valuation_position("DEEP_DIP", "600004", ...),
        ],
        "R_BOUNCE": [
            _valuation_position("R_BOUNCE", "600005", "2026-12-14"),
            _valuation_position("R_BOUNCE", "600006", "not-a-date"),
        ],
        "EARLY_ENTRY": [_valuation_position("EARLY_ENTRY", "600007", "2026-12-15")],
    })
    for view in views.values():
        rows = {}
        for line in view.splitlines():
            if line.startswith("| ") and "| ---" not in line and not line.startswith("| 组 |"):
                cells = [cell.strip() for cell in line.strip("|").split("|")]
                if cells and cells[0] in ("SHALLOW_DIP", "DEEP_DIP", "R_BOUNCE", "EARLY_ENTRY"):
                    rows[cells[0]] = cells
        assert rows["SHALLOW_DIP"][-1] == "STALE_VALUATION"
        assert rows["DEEP_DIP"][-1] == "VALUATION_UNVERIFIABLE"
        assert rows["R_BOUNCE"][-1] == "VALUATION_UNVERIFIABLE"
        assert rows["EARLY_ENTRY"][-1] == "CURRENT_CLOSE_PROXY"
        assert "| mark_status |" not in view
        assert "None" not in view


def test_reader_first_screen_never_says_market_updated_when_input_dates_stale(tmp_path):
    arms = ("SHALLOW_DIP", "DEEP_DIP", "R_BOUNCE", "EARLY_ENTRY")
    accounts = {arm: {"summary": {"cash_cny": "0", "open_positions": 0},
                      "decisions": [], "positions": []} for arm in arms}
    accounts["SHALLOW_DIP"]["positions"] = [
        _valuation_position("SHALLOW_DIP", "600001", "2026-12-15")]
    save_verified_pair(tmp_path, "600-a1.json", {
        "last_market_session": "2026-12-15",
        "capture_time": "2026-12-15T15:59:07+08:00",
        "workflow_conclusion": "success", "status": "ACTIONS_SUCCESS",
        "accounts": accounts,
    })
    save(tmp_path, "national_team_merged", "601-a1.json", {
        "funding_event": {"partial_funding": {
            "period": ["2026-12-14", "2026-12-15"],
            "fund_count_coverage": "3/4", "net_creation_proxy_cny": "1"}}})
    generate(tmp_path, now="2026-12-18")
    for name in ("briefing.md", "national_team_daily.md"):
        text = (tmp_path / "wiki/compiled" / name).read_text(encoding="utf-8")
        first = text.split("**读者首屏**", 1)[1].split("\n\n", 1)[0]
        assert "数据截止" in first and "2026-12-15" in first
        assert "该账本尚未覆盖2026-12-18" not in first
        assert "未拿到2026-12-18当日行情数据" not in first
        assert "行情已更新" not in first and "已更新" not in first
        assert "模拟盘账本只覆盖市场日2026-12-15：该日没有新增纸面成交或平仓" in first
        assert "2026-12-18没有新增" not in first
        assert "该账本尚未覆盖2026-12-18" not in first
        assert "3/4" in first and "比较区间12/14→12/15" in first
        assert "不是国家队买入" in first


def test_reader_first_screen_stale_ledger_when_generated_later(tmp_path):
    arms = ("SHALLOW_DIP", "DEEP_DIP", "R_BOUNCE", "EARLY_ENTRY")
    accounts = {arm: {"summary": {"cash_cny": "0", "open_positions": 0},
                      "decisions": [], "positions": []} for arm in arms}
    accounts["SHALLOW_DIP"]["positions"] = [
        _valuation_position("SHALLOW_DIP", "600001", "2026-12-14")]
    save_verified_pair(tmp_path, "610-a1.json", {
        "last_market_session": "2026-12-15",
        "capture_time": "2026-12-15T15:59:07+08:00",
        "workflow_conclusion": "success", "status": "ACTIONS_SUCCESS",
        "accounts": accounts,
    })
    save(tmp_path, "national_team_merged", "611-a1.json", {
        "funding_event": {"partial_funding": {
            "period": ["2026-12-11", "2026-12-14"],
            "fund_count_coverage": "3/4", "net_creation_proxy_cny": "1"}}})
    generate(tmp_path, now="2026-12-16")
    for name in ("briefing.md", "national_team_daily.md"):
        text = (tmp_path / "wiki/compiled" / name).read_text(encoding="utf-8")
        first = text.split("**读者首屏**", 1)[1].split("\n\n", 1)[0]
        assert "数据截止：12/15 15:59快照，账户市场日2026-12-15" in first
        assert "该账本尚未覆盖2026-12-15收盘估值" in first
        assert "未拿到2026-12-15收盘估值" not in first
        assert "模拟盘账本只覆盖市场日2026-12-15：该日没有新增纸面成交或平仓（非券商成交）。" in first
        assert "2026-12-16没有新增" not in first
        assert "未拿到2026-12-16当日行情数据" not in first
        assert "比较区间12/11→12/14" in first
        assert "不是国家队买入" in first


@pytest.mark.parametrize("target_session,next_session", [
    (None, "2026-11-23"),
    ("bad", "2026-11-23"),
    (20261215, "2026-11-23"),
    ("2026-11-20", None),
    ("2026-11-20", "bad"),
    ("2026-11-20", 20261215),
])
def test_freeze_date_comparison_stops_on_invalid_target_session(tmp_path, target_session, next_session):
    save(tmp_path, "national_team_left_entry_v5", "101-a1.json", {
        "signal_session": "2026-11-20",
        "measurement": {"next_session": next_session},
        "paper_policies": {"SHALLOW_DIP": {"orders": [{"stock": "600958"}]}},
    })
    save_verified_pair(tmp_path, "102-a1.json", {
        "last_market_session": target_session,
        "accounts": {"SHALLOW_DIP": {"summary": {}, "decisions": []}},
    })
    generate(tmp_path, now="2026-11-22")
    for name in ("briefing.md", "national_team_daily.md"):
        view = (tmp_path / "wiki/compiled" / name).read_text(encoding="utf-8")
        assert "EXECUTION_DATE_UNVERIFIABLE" in view
        assert "停止日期先后比较" in view
        assert "预定市场日尚未到达" not in view
        assert "执行日待读回" not in view
        assert "OVERDUE_MARKET_READBACK" not in view
        assert "生产缺口" not in view
        assert "None" not in view


@pytest.mark.parametrize("attack", [
    "profit", "cash", "equity", "count", "position", "decision",
    "missing_feedback", "wrong_attempt", "missing_arm_resealed",
    "summary_mismatch_resealed", "duplicate_decision_resealed", "invalid_id_type",
])
def test_untrusted_account_never_leaks_any_amount_or_execution_claim(tmp_path, attack):
    root = Path(__file__).resolve().parents[1]
    run = "46321493126-a1.json"
    day = "2026-11-30"
    ledger = json.loads((root/"records/national_team_paper_accounts_v5"/day/run).read_text())
    outcome = json.loads((root/"records/national_team_left_outcomes_v5"/day/run).read_text())
    freeze = json.loads((root/"records/national_team_left_entry_v5"/"2026-11-27"/"45877116883-a1.json").read_text())
    save(tmp_path, "national_team_left_entry_v5", "45877116883-a1.json", freeze)
    merged = {"funding_event": {"four_etf_factor": {"trade_date": "2026-11-26",
        "daily_net_creation_proxy_cny": "2811410640", "five_day": {}}}}
    save(tmp_path, "national_team_merged", "1-a1.json", merged)
    account = ledger["accounts"]["R_BOUNCE"]
    if attack in ("profit", "cash", "equity", "count"):
        key = {"profit": "net_pnl_cny", "cash": "cash_cny",
               "equity": "equity_after_estimated_exit_cost_cny", "count": "closed_trades"}[attack]
        account["summary"][key] = "999999.99"
    elif attack == "position":
        account["positions"][0]["shares"] = 999
    elif attack == "decision":
        account["decisions"][0]["status"] = "PAPER_OPEN_PROXY_FILLED"
        account["decisions"][0]["id"] = "2026-11-26:R_BOUNCE:999999"
    elif attack == "invalid_id_type":
        account["decisions"][0]["id"] = []
    elif attack == "missing_arm_resealed":
        del ledger["accounts"]["EARLY_ENTRY"]
        del outcome["paper_account_summary"]["EARLY_ENTRY"]
    elif attack == "summary_mismatch_resealed":
        account["summary"]["cash_cny"] = "999999.99"
    elif attack == "duplicate_decision_resealed":
        account["decisions"].append(copy.deepcopy(account["decisions"][0]))
    if attack.endswith("_resealed"):
        seal(ledger)
        outcome["paper_account_snapshot_sha256"] = ledger["snapshot_sha256"]
        seal(outcome)
    path = save(tmp_path, "national_team_paper_accounts_v5", run, ledger)
    if attack != "missing_feedback":
        save(tmp_path, "national_team_left_outcomes_v5",
             run.replace("-a1", "-a2") if attack == "wrong_attempt" else run, outcome)
    original = path.read_bytes()
    generate(tmp_path, now=day)
    for name in ("briefing.md", "national_team_daily.md"):
        view = (tmp_path/"wiki/compiled"/name).read_text()
        assert "NOT_VERIFIED" in view
        assert "MATCHED_SNAPSHOT" not in view
        for forbidden in ("| R_BOUNCE |", "| SHALLOW_DIP |", "999999.99", "310.46",
                          "累计账户决策：", "已纸面入场 ", "本市场日平仓 ", "R_BOUNCE 持仓 ",
                          "STALE_VALUATION", "估值过时"):
            assert forbidden not in view
        assert "2811410640" in view
    assert path.read_bytes() == original


# Real missed event on Dec 7: independently archived eight prospective
# orders must be readable even if an unrelated account cannot be verified.
DEC05_FREEZE = "records/national_team_left_entry_v5/2026-12-05/47384908412-a1.json"


def real_dec05_freeze():
    root = Path(__file__).resolve().parents[1]
    return json.loads((root / DEC05_FREEZE).read_text(encoding="utf-8"))


def test_real_dec05_missed_freeze_without_account(tmp_path):
    f = real_dec05_freeze()
    p = save(tmp_path, "national_team_left_entry_v5", "47384908412-a1.json", f)
    original = p.read_bytes()
    generate(tmp_path, now="2026-12-07")
    for name in ("briefing.md", "national_team_daily.md"):
        view = (tmp_path / "wiki/compiled" / name).read_text()
        assert "VERIFIED_FREEZE_INTENT 2026-12-04" in view
        assert "拟执行 2026-12-07" in view
        assert "2026-12-04:SHALLOW_DIP:601658" in view
        assert "2026-12-04:EARLY_ENTRY:300498" in view
        assert "拟700股，冻结参考收盘价5.89元（不是成交价）" in view
        assert view.count("（不是成交价）") == 8
        assert "账户入退场ID未过同批完整性门" in view
        assert "已纸面入场 " not in view
        assert "OPEN_ID：" not in view and "CLOSE_ID：" not in view
    assert p.read_bytes() == original


@pytest.mark.parametrize("attack", ["tamper", "duplicate", "after_open", "broker", "future"])
def test_freeze_evidence_rejects_bad_payloads(tmp_path, attack):
    f = real_dec05_freeze()
    order = f["paper_policies"]["SHALLOW_DIP"]["orders"][0]
    if attack == "tamper":
        order["last_close"] = "9999"
    elif attack == "duplicate":
        f["paper_policies"]["SHALLOW_DIP"]["orders"].append(copy.deepcopy(order))
    elif attack == "after_open":
        f["freeze_time"] = "2026-12-07T09:30:00+08:00"
    elif attack == "broker":
        f["trade_authorized"] = True
    elif attack == "future":
        f["freeze_time"] = "2026-12-08T01:00:00+08:00"
    if attack != "tamper":
        f["freeze_payload_sha256"] = digest({k: v for k, v in f.items() if k != "freeze_payload_sha256"})
    save(tmp_path, "national_team_left_entry_v5", "47384908412-a1.json", f)
    generate(tmp_path, now="2026-12-07")
    view = (tmp_path / "wiki/compiled/briefing.md").read_text()
    assert "FREEZE_EVIDENCE_UNVERIFIED" in view
    assert "VERIFIED_FREEZE_INTENT " not in view
    assert "（不是成交价）" not in view


def test_freeze_event_dedup_and_conflict(tmp_path):
    f = real_dec05_freeze()
    save(tmp_path, "national_team_left_entry_v5", "47384908412-a1.json", f)
    p = save(tmp_path, "national_team_left_entry_v5", "99999999999-a1.json", f)
    generate(tmp_path, now="2026-12-07")
    view = (tmp_path / "wiki/compiled/briefing.md").read_text()
    assert view.count("VERIFIED_FREEZE_INTENT 2026-12-04") == 1
    assert view.count("（不是成交价）") == 8
    f["paper_policies"]["SHALLOW_DIP"]["orders"][0]["shares_indicative"] += 100
    f["freeze_payload_sha256"] = digest({k: v for k, v in f.items() if k != "freeze_payload_sha256"})
    p.write_text(json.dumps(f), encoding="utf-8")
    generate(tmp_path, now="2026-12-07")
    view = (tmp_path / "wiki/compiled/briefing.md").read_text()
    assert "FREEZE_EVIDENCE_CONFLICT 2026-12-04" in view
    assert "VERIFIED_FREEZE_INTENT 2026-12-04" not in view
    assert "（不是成交价）" not in view


def test_verified_account_event_ids_and_no_leak_on_bad_pair(tmp_path):
    root = Path(__file__).resolve().parents[1]
    run = "47408332879-a1.json"
    for folder in ("national_team_paper_accounts_v5", "national_team_left_outcomes_v5"):
        save(tmp_path, folder, run,
             json.loads((root / "records" / folder / "2026-12-05" / run).read_text()),
             day="2026-12-05")
    save(tmp_path, "national_team_left_entry_v5", "47384908412-a1.json", real_dec05_freeze())
    generate(tmp_path, now="2026-12-07")
    view = (tmp_path / "wiki/compiled/briefing.md").read_text()
    assert "MATCHED_SNAPSHOT" in view
    assert "OPEN_ID：" in view and "CLOSE_ID：" in view
    assert "2026-11-02:SHALLOW_DIP:002648" in view
    p = tmp_path / "records/national_team_left_outcomes_v5/2026-12-05" / run
    p.unlink()
    generate(tmp_path, now="2026-12-07")
    view = (tmp_path / "wiki/compiled/briefing.md").read_text()
    assert "VERIFIED_FREEZE_INTENT 2026-12-04" in view
    assert "OPEN_ID：" not in view and "CLOSE_ID：" not in view
    assert "已纸面入场 " not in view


@pytest.mark.parametrize("route_day,expected", [
    ("2026-12-17", "不可视为同一市场日或同批"),
    ("2026-12-18", "日期相同不代表同批"),
    (None, "市场日未能并核"),
])
def test_reader_first_keeps_report_date_and_delivery_separate(tmp_path, route_day, expected):
    save_verified_pair(tmp_path, "905-a1.json", {
        "accounts": {}, "last_market_session": "2026-12-18",
        "capture_time": "2026-12-19T00:30:00+08:00",
    })
    if route_day:
        save(tmp_path, "national_team_router", "904-a1.json", {"signal_session": route_day})
    generate(tmp_path, now="2026-12-19")
    first=(tmp_path/"wiki"/"compiled"/"briefing.md").read_text().split("**读者首屏**", 1)[1].split("\n\n", 1)[0]
    assert expected in first
    assert "分发回执" in first
    assert "账本尚未覆盖2026-12-19" not in first


@pytest.mark.parametrize("ledger_attempt,outcome_attempt", [
    ("1", "2"), (None, "1"), ("1", None),
])
def test_attempt_mismatch_or_missing_is_not_same_batch(tmp_path, ledger_attempt, outcome_attempt):
    arms = ("SHALLOW_DIP", "DEEP_DIP", "R_BOUNCE", "EARLY_ENTRY")
    accounts = {arm: {"summary": {"cash_cny": "30000", "open_positions": 0},
                      "decisions": [], "positions": []} for arm in arms}
    ledger = {"github_run_id": "700", "trade_authorized": False, "broker_orders": [],
              "last_market_session": "2026-12-15", "asof": "2026-12-15",
              "capture_time": "2026-12-15T15:59:07+08:00", "accounts": accounts}
    if ledger_attempt is not None:
        ledger["github_run_attempt"] = ledger_attempt
    seal(ledger)
    save(tmp_path, "national_team_paper_accounts_v5", "700-a1.json", ledger, day="2026-12-15")
    outcome = {"github_run_id": "700", "trade_authorized": False, "broker_orders": [],
               "asof": "2026-12-15", "capture_time": "2026-12-15T16:00:00+08:00",
               "paper_account_snapshot_sha256": ledger["snapshot_sha256"],
               "paper_account_summary": {arm: accounts[arm]["summary"] for arm in arms}}
    if outcome_attempt is not None:
        outcome["github_run_attempt"] = outcome_attempt
    save(tmp_path, "national_team_left_outcomes_v5", "700-a1.json", seal(outcome), day="2026-12-15")
    generate(tmp_path, now="2026-12-15")
    for name in ("briefing.md", "national_team_daily.md"):
        view = (tmp_path / "wiki/compiled" / name).read_text(encoding="utf-8")
        assert "NOT_VERIFIED" in view and "MATCHED_SNAPSHOT" not in view
        assert "未通过同批完整性核验" in view
        assert "30000" not in view and "None" not in view


def test_missing_or_invalid_mark_close_is_unverifiable(tmp_path):
    views = _write_valuation_ledger(tmp_path, "2026-12-15", {
        "SHALLOW_DIP": [_valuation_position("SHALLOW_DIP", "600001", "2026-12-15",
                                             last_mark_close=None)],
        "DEEP_DIP": [_valuation_position("DEEP_DIP", "600002", "2026-12-15",
                                          last_mark_close="not-a-price")],
        "R_BOUNCE": [_valuation_position("R_BOUNCE", "600003", "2026-12-14")],
        "EARLY_ENTRY": [_valuation_position("EARLY_ENTRY", "600004", "2026-12-15")],
    })
    for name, view in views.items():
        assert "VALUATION_UNVERIFIABLE" in view
        assert "估值价缺失或无法解析 2" in view
        assert "估值 2026-12-15（无法核验：估值价缺失或无法解析）" in view
        assert "None" not in view and "@未提供" not in view
        first = view.split("**读者首屏**", 1)[1].split("\n\n", 1)[0]
        assert "2笔无法核验（估值价缺失或无法解析）" in first
        assert "不是成交价" in first
        rows = {}
        for line in view.splitlines():
            if line.startswith("| ") and "| ---" not in line and not line.startswith("| 组 |"):
                cells = [cell.strip() for cell in line.strip("|").split("|")]
                if cells and cells[0] in ("SHALLOW_DIP", "DEEP_DIP", "R_BOUNCE", "EARLY_ENTRY"):
                    rows[cells[0]] = cells
        assert rows["SHALLOW_DIP"][-1] == "VALUATION_UNVERIFIABLE"
        assert rows["DEEP_DIP"][-1] == "VALUATION_UNVERIFIABLE"
        assert rows["R_BOUNCE"][-1] == "STALE_VALUATION"
        assert rows["EARLY_ENTRY"][-1] == "CURRENT_CLOSE_PROXY"


def test_router_feedback_requires_run_snapshot_and_parseable_fields(tmp_path):
    save_verified_pair(tmp_path, "801-a1.json", {
        "last_market_session": "2026-12-18",
        "capture_time": "2026-12-19T00:30:00+08:00",
        "accounts": {},
    })
    outcome_path = tmp_path / "records/national_team_left_outcomes_v5/2026-12-19/801-a1.json"
    outcome = json.loads(outcome_path.read_text(encoding="utf-8"))
    router = make_router("800", "2026-12-18", "2026-12-19T00:31:00+08:00", outcome)
    router_path = save_router(tmp_path, "800-a1.json", router, day="2026-12-19")
    generate(tmp_path, now="2026-12-19")
    brief = (tmp_path / "wiki/compiled/briefing.md").read_text(encoding="utf-8")
    first = brief.split("**读者首屏**", 1)[1].split("\n\n", 1)[0]
    assert "MATCHED_SNAPSHOT" in brief and "MATCHED_SOURCE_SNAPSHOT" in brief
    assert "已声明消费最新反馈run 801" in first
    assert "投递未核" in first and "分发回执" in first

    # Same snapshot but a different declared source run is still a wrong batch.
    router["feedback_source_outcomes_run_id"] = "799"
    router_path.write_text(json.dumps(seal(router)), encoding="utf-8")
    generate(tmp_path, now="2026-12-19")
    brief = (tmp_path / "wiki/compiled/briefing.md").read_text(encoding="utf-8")
    first = brief.split("**读者首屏**", 1)[1].split("\n\n", 1)[0]
    assert "SOURCE_SNAPSHOT_MISMATCH" in brief
    assert "MATCHED_SOURCE_SNAPSHOT" not in brief
    assert "反馈来源run 799" in first and "日期相同不代表同批" in first
    assert "投递未核" in first and "分发回执" in first

    # Missing source run must not match on snapshot hash alone.
    router.pop("feedback_source_outcomes_run_id")
    router_path.write_text(json.dumps(seal(router)), encoding="utf-8")
    generate(tmp_path, now="2026-12-19")
    brief = (tmp_path / "wiki/compiled/briefing.md").read_text(encoding="utf-8")
    first = brief.split("**读者首屏**", 1)[1].split("\n\n", 1)[0]
    assert "UNVERIFIED_SOURCE_SNAPSHOT" in brief
    assert "MATCHED_SOURCE_SNAPSHOT" not in brief
    assert "反馈来源run或快照字段缺失" in first

    # Missing or malformed timestamp never crashes or becomes matched.
    router["feedback_source_outcomes_run_id"] = "801"
    router["observed_at"] = "not-a-time"
    router_path.write_text(json.dumps(seal(router)), encoding="utf-8")
    generate(tmp_path, now="2026-12-19")
    brief = (tmp_path / "wiki/compiled/briefing.md").read_text(encoding="utf-8")
    first = brief.split("**读者首屏**", 1)[1].split("\n\n", 1)[0]
    assert "UNVERIFIED_SOURCE_SNAPSHOT" in brief
    assert "MATCHED_SOURCE_SNAPSHOT" not in brief
    assert "时间字段缺失/无法解析" in first

    router["observed_at"] = "2026-12-19T00:31:00+08:00"
    outcome.pop("capture_time")
    outcome_path.write_text(json.dumps(seal(outcome)), encoding="utf-8")
    router["feedback_source_outcomes_snapshot_sha256"] = outcome["snapshot_sha256"]
    router_path.write_text(json.dumps(seal(router)), encoding="utf-8")
    generate(tmp_path, now="2026-12-19")
    for name in ("briefing.md", "national_team_daily.md"):
        view = (tmp_path / "wiki/compiled" / name).read_text(encoding="utf-8")
        assert "UNVERIFIED_SOURCE_SNAPSHOT" in view
        assert "MATCHED_SOURCE_SNAPSHOT" not in view


def test_real_latest_1222_records_report_and_router_evidence(tmp_path):
    root = Path(__file__).resolve().parents[1]
    payloads = [
        ("national_team_paper_accounts_v5", "2026-12-23", "51106160805-a1.json"),
        ("national_team_left_outcomes_v5", "2026-12-23", "51106160805-a1.json"),
        ("national_team_router", "2026-12-23", "51104521826-a1.json"),
        ("national_team_merged", "2026-12-22", "51102663867-a1.json"),
        ("national_team_left_entry_v5", "2026-12-23", "51104521826-a1.json"),
    ]
    for folder, day, name in payloads:
        source = root / "records" / folder / day / name
        raw = json.loads(source.read_text(encoding="utf-8"))
        if folder == "national_team_paper_accounts_v5":
            ledger = raw
        save(tmp_path, folder, name, raw, day=day)
    generate(tmp_path, now="2026-12-23")
    for name in ("briefing.md", "national_team_daily.md"):
        view = (tmp_path / "wiki/compiled" / name).read_text(encoding="utf-8")
        first = view.split("**读者首屏**", 1)[1].split("\n\n", 1)[0]
        assert "数据截止：12/23 00:15快照，账户市场日2026-12-22，无持仓。" in first
        assert "该日新增纸面入场0、平仓2（非券商成交）" in first
        assert "价格均为日线代理，不是成交价" in first
        assert "ETF独立区间覆盖3/4（非全部四只，比较区间12/21→12/22）" in first
        assert "不是国家队买入" in first
        assert "路由run 51104521826早于最新反馈run 51106160805" in first
        assert "来源run 51001872854" in first
        assert "日期相同不代表同批" in first
        assert "投递未核" in first and "分发回执" in first
        assert "MATCHED_SNAPSHOT" in view
        assert "反馈run 51106160805 / attempt 1" in view
        assert "账户run 51106160805 / attempt 1" in view
        assert "后续路由反馈读回仍待验收" in view
        summary = ledger["accounts"]["SHALLOW_DIP"]["summary"]
        cells = [summary[k] for k in (
            "cash_cny", "equity_after_estimated_exit_cost_cny", "open_positions",
            "closed_trades", "net_pnl_cny", "realized_excess_s0_equal_capital_cny")]
        assert "| SHALLOW_DIP | " + " | ".join(str(v) for v in cells) + " | CASH_ONLY |" in view
        trade = next(t for account in ledger["accounts"].values()
                     for t in account.get("closed_trades", [])
                     if t.get("exit_session") == ledger["last_market_session"])
        assert (f"R_BOUNCE 本市场日平仓 {trade['stock']} "
                f"{trade['entry_open_raw']}→{trade['exit_price_raw']}") in view
        assert "不是券商成交价" in view
        assert "| mark_status |" not in view
        assert "CURRENT_CLOSE_PROXY" not in view
        assert "当前ratio=None" not in view
        assert "None" not in first


def test_missing_coverage_ratio_is_labeled_not_none(tmp_path):
    save(tmp_path, "national_team_v3", "999-a1.json", {
        "data_quality": {"last_index_day": "2026-12-15",
                         "last_full_four_share_day": "2026-12-15",
                         "ratio_days": 1, "ratio_pit_verified_days": 0},
        "daily": [{"ordinary_float_coverage_ratio": None}],
    })
    generate(tmp_path, now="2026-12-15")
    view = (tmp_path / "wiki/compiled/briefing.md").read_text(encoding="utf-8")
    assert "当前ratio=None" not in view
    assert "当前普通覆盖率 未提供（无法核验）" in view
    assert "None" not in view


P10_DAY = "2026-11-21"
P10_MARKET = "2026-11-20"


def _p10_paths(root):
    return (
        root / f"records/national_team_paper_accounts_v5/{P10_DAY}/900-a1.json",
        root / f"records/national_team_left_outcomes_v5/{P10_DAY}/900-a1.json",
        root / f"records/national_team_router/{P10_DAY}/901-a1.json",
    )


def _p10_sync_router(router, outcome):
    sha = outcome.get("snapshot_sha256")
    router["feedback_source_outcomes_snapshot_sha256"] = sha
    inner = router["feedback"]["feedback_source"]
    inner["latest_outcomes_snapshot_sha256"] = sha
    if outcome.get("capture_time") is not None:
        inner["latest_outcomes_capture_time"] = outcome["capture_time"]
    seal(router)


def _p10_valid_pair(root):
    arms = ("SHALLOW_DIP", "DEEP_DIP", "R_BOUNCE", "EARLY_ENTRY")
    accounts = {arm: {"summary": {"cash_cny": "30000", "open_positions": 0},
                      "decisions": [], "positions": [], "closed_trades": []}
                for arm in arms}
    ledger = {
        "github_run_id": "900", "github_run_attempt": "1",
        "trade_authorized": False, "broker_orders": [],
        "asof": P10_DAY, "last_market_session": P10_MARKET,
        "capture_time": "2026-11-21T00:30:00+08:00", "accounts": accounts,
    }
    lp = save_verified_pair(root, "900-a1.json", ledger, day=P10_DAY)
    op = root / f"records/national_team_left_outcomes_v5/{P10_DAY}/900-a1.json"
    outcome = json.loads(op.read_text(encoding="utf-8"))
    outcome["capture_time"] = "2026-11-21T00:30:05+08:00"
    seal(outcome)
    op.write_text(json.dumps(outcome, ensure_ascii=False, indent=2), encoding="utf-8")
    router = make_router("901", P10_MARKET, "2026-11-21T00:40:00+08:00", outcome)
    rp = save_router(root, "901-a1.json", router, day=P10_DAY)
    return lp, op, rp


def _p10_write(path, record):
    path.write_text(json.dumps(record, ensure_ascii=False, indent=2), encoding="utf-8")


P10_REJECT_CASES = [
    ("router_snapshot_zero", "UNVERIFIED_ROUTER_SNAPSHOT"),
    ("router_snapshot_missing", "UNVERIFIED_ROUTER_SNAPSHOT"),
    ("outcome_tampered_keep_hash", "UNVERIFIED_SOURCE_SNAPSHOT"),
    ("ledger_tampered_keep_hash", "UNVERIFIED_SOURCE_SNAPSHOT"),
    ("outcome_capture_missing", "UNVERIFIED_SOURCE_SNAPSHOT"),
    ("signal_session_missing", "SIGNAL_DAY_INVALID"),
    ("signal_session_invalid", "SIGNAL_DAY_INVALID"),
    ("signal_session_wrong_day", "SIGNAL_DAY_MISMATCH"),
    ("inner_run_mismatch", "SOURCE_FIELDS_CONFLICT"),
    ("inner_snapshot_mismatch", "SOURCE_FIELDS_CONFLICT"),
    ("inner_capture_mismatch", "SOURCE_FIELDS_CONFLICT"),
    ("inner_integrity_unverified", "SOURCE_INTEGRITY_UNVERIFIED"),
    ("inner_source_missing", "UNVERIFIED_SOURCE_SNAPSHOT"),
    ("inner_fields_missing", "UNVERIFIED_SOURCE_SNAPSHOT"),
    ("outcome_asof_mismatch", "UNVERIFIED_SOURCE_SNAPSHOT"),
    ("ledger_asof_mismatch", "UNVERIFIED_SOURCE_SNAPSHOT"),
    ("outcome_capture_before_ledger", "UNVERIFIED_SOURCE_SNAPSHOT"),
    ("ledger_capture_after_outcome", "UNVERIFIED_SOURCE_SNAPSHOT"),
    ("outcome_different_archive_dir", "UNVERIFIED_SOURCE_SNAPSHOT"),
    ("pair_same_wrong_filename", "UNVERIFIED_SOURCE_SNAPSHOT"),
    ("pair_both_wrong_archive_dir", "UNVERIFIED_SOURCE_SNAPSHOT"),
    ("router_wrong_archive_dir", "UNVERIFIED_ROUTER_PROVENANCE"),
    ("router_wrong_filename", "UNVERIFIED_ROUTER_PROVENANCE"),
    ("outer_run_mismatch", "SOURCE_SNAPSHOT_MISMATCH"),
    ("outer_snapshot_mismatch", "SOURCE_SNAPSHOT_MISMATCH"),
    ("router_time_no_tz", "UNVERIFIED_SOURCE_SNAPSHOT"),
    ("router_time_before_outcome", "STALE_ROUTER_FEEDBACK"),
]


@pytest.mark.parametrize("case,expected_state", P10_REJECT_CASES,
                         ids=[case for case, _ in P10_REJECT_CASES])
def test_p10_router_feedback_and_provenance_counterexamples(tmp_path, case, expected_state):
    lp, op, rp = _p10_valid_pair(tmp_path)
    ledger = json.loads(lp.read_text(encoding="utf-8"))
    outcome = json.loads(op.read_text(encoding="utf-8"))
    router = json.loads(rp.read_text(encoding="utf-8"))
    inner = router["feedback"]["feedback_source"]
    if case == "router_snapshot_zero":
        router["snapshot_sha256"] = "0" * 64
        _p10_write(rp, router)
    elif case == "router_snapshot_missing":
        router.pop("snapshot_sha256", None)
        _p10_write(rp, router)
    elif case == "outcome_tampered_keep_hash":
        outcome["tracked_freeze_count"] = int(outcome.get("tracked_freeze_count") or 0) + 1
        _p10_write(op, outcome)
    elif case == "ledger_tampered_keep_hash":
        ledger["accounts"]["SHALLOW_DIP"]["summary"]["cash_cny"] = "999999"
        _p10_write(lp, ledger)
    elif case == "outcome_capture_missing":
        outcome.pop("capture_time", None)
        seal(outcome)
        _p10_sync_router(router, outcome)
        _p10_write(op, outcome)
        _p10_write(rp, router)
    elif case == "signal_session_missing":
        router.pop("signal_session", None)
        seal(router)
        _p10_write(rp, router)
    elif case == "signal_session_invalid":
        router["signal_session"] = "2026-02-30"
        seal(router)
        _p10_write(rp, router)
    elif case == "signal_session_wrong_day":
        router["signal_session"] = "2026-11-19"
        seal(router)
        _p10_write(rp, router)
    elif case == "inner_run_mismatch":
        inner["latest_outcomes_run_id"] = "899"
        seal(router)
        _p10_write(rp, router)
    elif case == "inner_snapshot_mismatch":
        inner["latest_outcomes_snapshot_sha256"] = "1" * 64
        seal(router)
        _p10_write(rp, router)
    elif case == "inner_capture_mismatch":
        inner["latest_outcomes_capture_time"] = "2026-11-21T00:29:00+08:00"
        seal(router)
        _p10_write(rp, router)
    elif case == "inner_integrity_unverified":
        inner["integrity"] = "UNVERIFIED"
        seal(router)
        _p10_write(rp, router)
    elif case == "inner_source_missing":
        router["feedback"].pop("feedback_source", None)
        seal(router)
        _p10_write(rp, router)
    elif case == "inner_fields_missing":
        inner.pop("latest_outcomes_run_id", None)
        seal(router)
        _p10_write(rp, router)
    elif case == "outcome_asof_mismatch":
        outcome["asof"] = "2026-11-20"
        seal(outcome)
        _p10_sync_router(router, outcome)
        _p10_write(op, outcome)
        _p10_write(rp, router)
    elif case == "ledger_asof_mismatch":
        ledger["asof"] = "2026-11-20"
        seal(ledger)
        outcome["paper_account_snapshot_sha256"] = ledger["snapshot_sha256"]
        seal(outcome)
        _p10_sync_router(router, outcome)
        _p10_write(lp, ledger)
        _p10_write(op, outcome)
        _p10_write(rp, router)
    elif case == "outcome_capture_before_ledger":
        outcome["capture_time"] = "2026-11-21T00:29:00+08:00"
        seal(outcome)
        _p10_sync_router(router, outcome)
        _p10_write(op, outcome)
        _p10_write(rp, router)
    elif case == "ledger_capture_after_outcome":
        ledger["capture_time"] = "2026-11-21T00:31:00+08:00"
        seal(ledger)
        outcome["paper_account_snapshot_sha256"] = ledger["snapshot_sha256"]
        seal(outcome)
        _p10_sync_router(router, outcome)
        _p10_write(lp, ledger)
        _p10_write(op, outcome)
        _p10_write(rp, router)
    elif case == "outcome_different_archive_dir":
        wrong_dir = tmp_path / "records/national_team_left_outcomes_v5/2026-11-20"
        wrong_dir.mkdir(parents=True, exist_ok=True)
        op.rename(wrong_dir / op.name)
    elif case == "pair_same_wrong_filename":
        lp.rename(lp.with_name("900-a2.json"))
        op.rename(op.with_name("900-a2.json"))
    elif case == "pair_both_wrong_archive_dir":
        for path, kind in ((lp, "national_team_paper_accounts_v5"),
                           (op, "national_team_left_outcomes_v5")):
            wrong_dir = tmp_path / "records" / kind / "2026-11-20"
            wrong_dir.mkdir(parents=True, exist_ok=True)
            path.rename(wrong_dir / path.name)
    elif case == "router_wrong_archive_dir":
        wrong_dir = tmp_path / "records/national_team_router/2026-11-20"
        wrong_dir.mkdir(parents=True, exist_ok=True)
        rp.rename(wrong_dir / rp.name)
    elif case == "router_wrong_filename":
        rp.rename(rp.with_name("901-a2.json"))
    elif case == "outer_run_mismatch":
        router["feedback_source_outcomes_run_id"] = "899"
        seal(router)
        _p10_write(rp, router)
    elif case == "outer_snapshot_mismatch":
        router["feedback_source_outcomes_snapshot_sha256"] = "0" * 64
        seal(router)
        _p10_write(rp, router)
    elif case == "router_time_no_tz":
        router["observed_at"] = "2026-11-21T00:40:00"
        seal(router)
        _p10_write(rp, router)
    elif case == "router_time_before_outcome":
        router["observed_at"] = "2026-11-21T00:30:00+08:00"
        seal(router)
        _p10_write(rp, router)
    else:
        raise AssertionError(case)

    generate(tmp_path, now=P10_DAY)
    brief = (tmp_path / "wiki/compiled/briefing.md").read_text(encoding="utf-8")
    daily = (tmp_path / "wiki/compiled/national_team_daily.md").read_text(encoding="utf-8")
    for view in (brief, daily):
        assert "MATCHED_SOURCE_SNAPSHOT" not in view
        if case == "router_time_before_outcome":
            assert "后续路由反馈读回仍待验收" in view
        else:
            assert expected_state in view
        first = view.split("**读者首屏**", 1)[1].split("\n\n", 1)[0]
        assert "已声明消费最新反馈" not in first
        assert "投递未核" in first
        assert any(x in first for x in ("日期相同不代表同批", "市场日未能并核",
                                       "不可视为同一市场日或同批"))


def test_p10_valid_overnight_router_and_valuations_remain_verified(tmp_path):
    arms = ("SHALLOW_DIP", "DEEP_DIP", "R_BOUNCE", "EARLY_ENTRY")
    accounts = {}
    for arm in arms:
        accounts[arm] = {"cash_cny": "20000", "positions": [], "closed_trades": [],
                         "decisions": [], "summary": {"cash_cny": "20000",
                                                      "open_positions": 0}}
    accounts["SHALLOW_DIP"]["positions"] = [
        _valuation_position("SHALLOW_DIP", "600001", "2026-11-20")]
    accounts["SHALLOW_DIP"]["summary"] = {
        "cash_cny": "10000", "open_positions": 1,
        "positions": [{"stock": "600001", "shares": 1000, "last_mark_session": "2026-11-20",
                       "last_mark_close": 10.10}]}
    accounts["DEEP_DIP"]["positions"] = [
        _valuation_position("DEEP_DIP", "000001", "2026-11-19")]
    accounts["DEEP_DIP"]["summary"] = {
        "cash_cny": "10000", "open_positions": 1,
        "positions": [{"stock": "000001", "shares": 1000, "last_mark_session": "2026-11-19",
                       "last_mark_close": 9.90}]}
    ledger = {
        "github_run_id": "900", "github_run_attempt": "1",
        "trade_authorized": False, "broker_orders": [],
        "asof": P10_DAY, "last_market_session": P10_MARKET,
        "capture_time": "2026-11-21T00:30:00+08:00", "accounts": accounts,
    }
    lp = save_verified_pair(tmp_path, "900-a1.json", ledger, day=P10_DAY)
    assert lp.exists()
    op = tmp_path / f"records/national_team_left_outcomes_v5/{P10_DAY}/900-a1.json"
    outcome = json.loads(op.read_text(encoding="utf-8"))
    outcome["capture_time"] = "2026-11-21T00:30:05+08:00"
    seal(outcome)
    _p10_write(op, outcome)
    router = make_router("901", P10_MARKET, "2026-11-21T00:40:00+08:00", outcome)
    save_router(tmp_path, "901-a1.json", router, day=P10_DAY)

    generate(tmp_path, now=P10_DAY)
    brief = (tmp_path / "wiki/compiled/briefing.md").read_text(encoding="utf-8")
    daily = (tmp_path / "wiki/compiled/national_team_daily.md").read_text(encoding="utf-8")
    for view in (brief, daily):
        assert "MATCHED_SOURCE_SNAPSHOT" in view
        assert "MATCHED_SNAPSHOT" in view
        assert "UNVERIFIED_ROUTER" not in view
        assert "估值 2026-11-20" in view
        assert "估值 2026-11-19" in view
        assert "CURRENT_CLOSE_PROXY" in view
        assert "STALE_VALUATION" in view
        first = view.split("**读者首屏**", 1)[1].split("\n\n", 1)[0]
        assert "已声明消费最新反馈run 900" in first
        assert "投递未核" in first
        assert "11/21 00:30快照" in first
        assert "2026-11-20" in first
        assert "1笔只到2026-11-19" in first


def test_p10_compat_wrapper_requires_verified_pair_digests(tmp_path):
    lp, op, rp = _p10_valid_pair(tmp_path)
    ledger = json.loads(lp.read_text(encoding="utf-8"))
    outcome = json.loads(op.read_text(encoding="utf-8"))
    router = json.loads(rp.read_text(encoding="utf-8"))
    assert router_feedback_check(router, outcome, ledger)[0] == "MATCHED_SOURCE_SNAPSHOT"
    assert router_feedback_check(router, outcome, None)[0] != "MATCHED_SOURCE_SNAPSHOT"
    tampered = copy.deepcopy(ledger)
    tampered["accounts"]["SHALLOW_DIP"]["summary"]["cash_cny"] = "999999"
    assert router_feedback_check(router, outcome, tampered)[0] != "MATCHED_SOURCE_SNAPSHOT"
    tampered_outcome = copy.deepcopy(outcome)
    tampered_outcome["tracked_freeze_count"] = int(tampered_outcome.get("tracked_freeze_count") or 0) + 1
    assert router_feedback_check(router, tampered_outcome, ledger)[0] != "MATCHED_SOURCE_SNAPSHOT"


def _p11_action_pair(root):
    lp, op, rp = _p10_valid_pair(root)
    ledger = json.loads(lp.read_text(encoding="utf-8"))
    outcome = json.loads(op.read_text(encoding="utf-8"))
    router = json.loads(rp.read_text(encoding="utf-8"))
    ledger["accounts"]["R_BOUNCE"]["closed_trades"] = [{
        "id": "2026-11-20:R_BOUNCE:600001",
        "stock": "600001",
        "entry_session": "2026-11-18",
        "exit_session": "2026-11-20",
        "entry_open_raw": "10.00",
        "exit_price_raw": "10.50",
        "net_pnl_cny": "50",
        "excess_s0_equal_capital_cny": "5",
        "exit_reason": "TEST_PROXY_EXIT",
    }]
    seal(ledger)
    outcome["paper_account_snapshot_sha256"] = ledger["snapshot_sha256"]
    seal(outcome)
    _p10_sync_router(router, outcome)
    _p10_write(lp, ledger)
    _p10_write(op, outcome)
    _p10_write(rp, router)
    return lp, op, rp


def _p11_views(root):
    generate(root, now=P10_DAY)
    return {name: (root / "wiki/compiled" / name).read_text(encoding="utf-8")
            for name in ("briefing.md", "national_team_daily.md")}


def _p11_assert_action_hidden(views, reason_phrase):
    for name, view in views.items():
        first = view.split("**读者首屏**", 1)[1].split("\n\n", 1)[0]
        assert "MATCHED_SOURCE_SNAPSHOT" not in view
        assert "MATCHED_SNAPSHOT" not in view
        assert reason_phrase in view
        assert "平仓1" not in view and "平仓 1" not in view
        assert "600001" not in view
        assert "R_BOUNCE 本市场日平仓" not in view
        assert "没有新增纸面成交" not in view
        assert "账户入退场ID未过同批完整性门" in view
        assert "不能确认新动作" in first


def test_p11_capture_before_asof_fails_closed_and_hides_actions(tmp_path):
    lp, op, rp = _p11_action_pair(tmp_path)
    views = _p11_views(tmp_path)
    for name, view in views.items():
        first = view.split("**读者首屏**", 1)[1].split("\n\n", 1)[0]
        assert "MATCHED_SNAPSHOT" in view and "MATCHED_SOURCE_SNAPSHOT" in view
        assert "平仓1" in first
    ledger = json.loads(lp.read_text(encoding="utf-8"))
    outcome = json.loads(op.read_text(encoding="utf-8"))
    router = json.loads(rp.read_text(encoding="utf-8"))
    ledger["capture_time"] = "2026-11-20T15:00:00+08:00"
    seal(ledger)
    outcome["paper_account_snapshot_sha256"] = ledger["snapshot_sha256"]
    seal(outcome)
    _p10_sync_router(router, outcome)
    _p10_write(lp, ledger)
    _p10_write(op, outcome)
    _p10_write(rp, router)
    views = _p11_views(tmp_path)
    _p11_assert_action_hidden(views, "asof晚于捕获北京时间日期")


def test_p11_future_market_day_after_asof_fails_closed_and_hides_actions(tmp_path):
    lp, op, rp = _p11_action_pair(tmp_path)
    ledger = json.loads(lp.read_text(encoding="utf-8"))
    outcome = json.loads(op.read_text(encoding="utf-8"))
    router = json.loads(rp.read_text(encoding="utf-8"))
    ledger["last_market_session"] = "2026-11-22"
    router["signal_session"] = "2026-11-22"
    seal(ledger)
    outcome["paper_account_snapshot_sha256"] = ledger["snapshot_sha256"]
    seal(outcome)
    _p10_sync_router(router, outcome)
    _p10_write(lp, ledger)
    _p10_write(op, outcome)
    _p10_write(rp, router)
    views = _p11_views(tmp_path)
    _p11_assert_action_hidden(views, "账本市场日晚于asof")


def test_p11_capture_date_uses_beijing_day_across_timezones(tmp_path):
    # Capture 2026-11-20T16:30Z is 2026-11-21 00:30 in Beijing: legal overnight.
    lp, op, rp = _p11_action_pair(tmp_path)
    ledger = json.loads(lp.read_text(encoding="utf-8"))
    outcome = json.loads(op.read_text(encoding="utf-8"))
    router = json.loads(rp.read_text(encoding="utf-8"))
    ledger["capture_time"] = "2026-11-20T16:30:00+00:00"
    outcome["capture_time"] = "2026-11-20T16:30:00+00:00"
    seal(ledger)
    outcome["paper_account_snapshot_sha256"] = ledger["snapshot_sha256"]
    seal(outcome)
    _p10_sync_router(router, outcome)
    _p10_write(lp, ledger)
    _p10_write(op, outcome)
    _p10_write(rp, router)
    for name, view in _p11_views(tmp_path).items():
        first = view.split("**读者首屏**", 1)[1].split("\n\n", 1)[0]
        assert "MATCHED_SNAPSHOT" in view and "MATCHED_SOURCE_SNAPSHOT" in view
        assert "平仓1" in first

    # Capture string date is 2026-11-21 but Beijing day is 2026-11-20: must reject.
    ledger = json.loads(lp.read_text(encoding="utf-8"))
    ledger["capture_time"] = "2026-11-21T01:00:00+14:00"
    seal(ledger)
    outcome = json.loads(op.read_text(encoding="utf-8"))
    outcome["paper_account_snapshot_sha256"] = ledger["snapshot_sha256"]
    seal(outcome)
    router = json.loads(rp.read_text(encoding="utf-8"))
    _p10_sync_router(router, outcome)
    _p10_write(lp, ledger)
    _p10_write(op, outcome)
    _p10_write(rp, router)
    views = _p11_views(tmp_path)
    _p11_assert_action_hidden(views, "asof晚于捕获北京时间日期")
