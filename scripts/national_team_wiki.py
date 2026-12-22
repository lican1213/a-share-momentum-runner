"""Generate a concise MOC view from actual national-team saved source records.

Never updates raw JSON or manually curated experiment / failure logs. A new
source attempt (possibly failed) is separated from the latest genuinely
completed four-ETF research factor and the latest usable watchlist.
"""
from __future__ import annotations
import json,os
from pathlib import Path
from datetime import datetime,date,timezone,timedelta
from decimal import Decimal,InvalidOperation
from national_team.left_entry_v4 import digest

CATEGORIES={
    "national_team_etf":"ETF source attempts",
    "national_team_merged":"Four-fund merged funding",
    "national_team_watch":"CSI300 stock research watches",
    "national_team_pcf":"Official exchange PCF attempts",
    "national_team_events":"Frozen paper-event cohorts",
    "national_team_paper":"Matured paper outcomes",
    "national_team_audits":"Independent research integrity audit",
    "national_team_strategy":"Archived four-ETF V2 stock cohorts",
    "national_team_v3":"V3 dated market and four-ETF replay",
    "national_team_router":"V5 dated event router",
    "national_team_left_entry_v5":"V5 prospective frozen intents",
    "national_team_left_outcomes_v5":"V5 independent horizon path",
    "national_team_paper_accounts_v5":"V5 continuous paper ledger",
    "national_team_policy":"Official policy source observations",
}

def enumerate_records(root:Path)->list[tuple[str,Path,dict]]:
    found=[]
    for folder in CATEGORIES:
        for path in (root/"records"/folder).glob("*/*.json"):
            try:
                r=json.loads(path.read_text(encoding="utf-8"))
            except (ValueError,OSError):
                raise ValueError(f"unreadable source evidence JSON: {path}") from None
            if not isinstance(r,dict):
                raise ValueError(f"record is not a dict: {path}")
            found.append((folder,path,r))
    found.sort(key=lambda x:(x[1].parent.name,
                             int(x[1].stem.split("-")[0]) if x[1].stem.split("-")[0].isdigit() else 0,
                             x[1].name),reverse=True)
    return found

def last_for(records:list[tuple[str,Path,dict]],folder:str,predicate=None):
    for entry in records:
        if entry[0]==folder and (predicate is None or predicate(entry[2])):
            return entry
    return None

def relative_link(path:Path,reference_dir:Path)->str:
    return Path(os.path.relpath(path,reference_dir)).as_posix()

def recorded_status(record:dict)->str:
    # Missing status is not a failed source verification or a completed business gate.
    return str(record.get("status") or
               (record.get("funding_event") or {}).get("status") or "NO_STATUS_FIELD")

VALUATION_REASON_LABELS={
    "MISSING_VALUATION_DATE":"估值日缺失",
    "UNPARSEABLE_VALUATION_DATE":"估值日无法解析",
    "MISSING_OR_INVALID_VALUATION_PRICE":"估值价缺失或无法解析",
    "LATER_THAN_TARGET_SESSION":"估值日晚于目标交易日",
    "UNPARSEABLE_TARGET_SESSION":"目标交易日缺失或无法解析",
}

def parse_iso_date(value):
    """Strictly parse a YYYY-MM-DD calendar date; reject looser or invalid text."""
    if not isinstance(value,str):
        return None
    text=value.strip()
    if len(text)!=10:
        return None
    try:
        parsed=date.fromisoformat(text)
    except ValueError:
        return None
    return parsed if parsed.isoformat()==text else None

def readable_session_label(value):
    if parse_iso_date(value) is not None:
        return str(value).strip()
    if value is None or (isinstance(value,str) and not value.strip()):
        return "缺失（无法核验）"
    return f"无法解析（{value}）"

def classify_valuation_session(mark_session,target_session):
    """Classify a position mark date against the ledger's target session.

    CURRENT (same day) is normal; a valid earlier day is STALE; missing,
    unparseable and later-than-target values are UNVERIFIABLE with a reason.
    """
    if mark_session is None or (isinstance(mark_session,str) and not mark_session.strip()):
        return "UNVERIFIABLE","MISSING_VALUATION_DATE"
    if parse_iso_date(mark_session) is None:
        return "UNVERIFIABLE","UNPARSEABLE_VALUATION_DATE"
    mark_day=parse_iso_date(mark_session)
    target_day=parse_iso_date(target_session)
    if target_day is None:
        return "UNVERIFIABLE","UNPARSEABLE_TARGET_SESSION"
    if mark_day<target_day:
        return "STALE","EARLIER_THAN_TARGET_SESSION"
    if mark_day>target_day:
        return "UNVERIFIABLE","LATER_THAN_TARGET_SESSION"
    return "CURRENT",""

def _valid_mark_close(position):
    raw=position.get("last_mark_close")
    if raw is None or isinstance(raw,bool):
        return False
    text=str(raw).strip()
    if not text:
        return False
    try:
        value=Decimal(text)
    except (InvalidOperation,ValueError):
        return False
    return value.is_finite() and value>0

def classify_position_valuation(position,target_session):
    """Date classification plus a usable positive close proxy for current/stale marks."""
    kind,reason=classify_valuation_session(position.get("last_mark_session"),target_session)
    if kind=="UNVERIFIABLE":
        return kind,reason
    if not _valid_mark_close(position):
        return "UNVERIFIABLE","MISSING_OR_INVALID_VALUATION_PRICE"
    return kind,reason

def arm_valuation_status(positions,target_session):
    """Unified summary-table status derived from the same quality checks."""
    if not positions:
        return "CASH_ONLY"
    kinds=[classify_position_valuation(p,target_session)[0] for p in positions]
    if "UNVERIFIABLE" in kinds:
        return "VALUATION_UNVERIFIABLE"
    if "STALE" in kinds:
        return "STALE_VALUATION"
    return "CURRENT_CLOSE_PROXY"

def display_value(value,empty="未提供"):
    return empty if value is None else str(value)

def _short_capture_label(value):
    if isinstance(value,str):
        try:
            return datetime.fromisoformat(value).strftime("%m/%d %H:%M")
        except ValueError:
            pass
    return "时间无法核验"

def _short_date_label(value):
    parsed=parse_iso_date(value)
    return parsed.strftime("%m/%d") if parsed else "无法核验"

def _text_or_missing(value):
    if value is None or (isinstance(value,str) and not value.strip()):
        return "缺失"
    return str(value).strip()

def _run_attempt_label(record):
    return (f"run {_text_or_missing(record.get('github_run_id'))} / "
            f"attempt {_text_or_missing(record.get('github_run_attempt'))}")

def same_run_attempt(ledger_record,outcome_record):
    fields=(
        ledger_record.get("github_run_id"), ledger_record.get("github_run_attempt"),
        outcome_record.get("github_run_id"), outcome_record.get("github_run_attempt"),
    )
    if any(value is None or isinstance(value,bool) or not isinstance(value,(str,int))
           or not str(value).strip() for value in fields):
        return False
    return (str(fields[0]).strip()==str(fields[2]).strip()
            and str(fields[1]).strip()==str(fields[3]).strip())

def _aware_datetime(value):
    if not isinstance(value,str) or not value.strip():
        return None
    try:
        parsed=datetime.fromisoformat(value.strip())
    except ValueError:
        return None
    return parsed if parsed.tzinfo is not None else None

def _valid_snapshot_hash(record):
    snap=record.get("snapshot_sha256")
    if not isinstance(snap,str) or not snap.strip():
        return False
    try:
        return digest({k:v for k,v in record.items() if k!="snapshot_sha256"}) == snap
    except Exception:
        return False

def _expected_batch_filename(record):
    run=record.get("github_run_id")
    attempt=record.get("github_run_attempt")
    if any(value is None or isinstance(value,bool) or not isinstance(value,(str,int))
           or not str(value).strip() for value in (run,attempt)):
        return None
    return f"{str(run).strip()}-a{str(attempt).strip()}.json"

def assess_ledger_outcome_pair(ledger_entry, outcome_entry, decision_conflict):
    """Return (linked, reason) after recomputing hashes and checking archive provenance."""
    if not ledger_entry or not outcome_entry:
        return False, "缺少账本或反馈记录"
    lp, paper = ledger_entry[1], ledger_entry[2]
    op, outcome = outcome_entry[1], outcome_entry[2]
    arms={"SHALLOW_DIP", "DEEP_DIP", "R_BOUNCE", "EARLY_ENTRY"}
    actual_accounts=paper.get("accounts") if isinstance(paper.get("accounts"),dict) else {}
    summaries=outcome.get("paper_account_summary") if isinstance(outcome.get("paper_account_summary"),dict) else {}
    reasons=[]
    if decision_conflict:
        reasons.append("账户决策ID重复、缺失或所属组不符")
    if set(actual_accounts)!=arms or set(summaries)!=arms:
        reasons.append("四组账户或反馈汇总不完整")
    if paper.get("trade_authorized") is not False or outcome.get("trade_authorized") is not False:
        reasons.append("实盘授权字段不是false")
    if paper.get("broker_orders")!=[] or outcome.get("broker_orders")!=[]:
        reasons.append("券商订单字段非空或缺失")
    pointer=outcome.get("paper_account_snapshot_sha256")
    if not isinstance(pointer,str) or not pointer.strip() or pointer!=paper.get("snapshot_sha256"):
        reasons.append("账本与反馈快照指针不一致或缺失")
    if not same_run_attempt(paper,outcome):
        reasons.append("账本与反馈run/attempt不一致或缺失")
    if not _valid_snapshot_hash(paper):
        reasons.append("账本snapshot_sha256缺失或无法重算")
    if not _valid_snapshot_hash(outcome):
        reasons.append("反馈snapshot_sha256缺失或无法重算")
    if set(actual_accounts)==arms and set(summaries)==arms:
        for arm in arms:
            account=actual_accounts.get(arm)
            expected_summary=account.get("summary") if isinstance(account,dict) else None
            if not isinstance(summaries.get(arm),dict) or summaries.get(arm)!=expected_summary:
                reasons.append("账户与反馈四组汇总不一致")
                break
    ledger_asof=parse_iso_date(paper.get("asof"))
    outcome_asof=parse_iso_date(outcome.get("asof"))
    ledger_market=parse_iso_date(paper.get("last_market_session"))
    if ledger_asof is None or outcome_asof is None or ledger_asof!=outcome_asof:
        reasons.append("账本与反馈asof缺失、非法或不一致")
    else:
        if lp.parent.name!=op.parent.name:
            reasons.append("账本与反馈归档日期目录不同")
        if lp.parent.name!=ledger_asof.isoformat() or op.parent.name!=outcome_asof.isoformat():
            reasons.append("归档日期目录与asof不一致")
        if ledger_market is not None and ledger_market>ledger_asof:
            reasons.append("账本市场日晚于asof")
    expected_ledger=_expected_batch_filename(paper)
    expected_outcome=_expected_batch_filename(outcome)
    if (expected_ledger is None or expected_outcome is None
            or lp.name!=op.name or lp.name!=expected_ledger or op.name!=expected_outcome):
        reasons.append("文件名与内部run/attempt不一致或两份文件名不同")
    ledger_capture=_aware_datetime(paper.get("capture_time"))
    outcome_capture=_aware_datetime(outcome.get("capture_time"))
    if ledger_capture is None or outcome_capture is None:
        reasons.append("账本或反馈捕获时间缺失、无法解析或无时区")
    else:
        capture_day=ledger_capture.astimezone(timezone(timedelta(hours=8))).date()
        if ledger_asof is not None and ledger_asof>capture_day:
            reasons.append("账本asof晚于捕获北京时间日期")
        if ledger_capture>outcome_capture:
            reasons.append("反馈捕获时间早于账本")
    return not reasons, "；".join(reasons)

def _router_provenance_problem(router_entry, router_record):
    if not router_entry or router_entry[1] is None:
        return None
    path=router_entry[1]
    run=router_record.get("github_run_id")
    if run is None or isinstance(run,bool) or not isinstance(run,(str,int)) or not str(run).strip():
        return "路由run缺失或非法"
    run_text=str(run).strip()
    attempt=router_record.get("github_run_attempt")
    if attempt is None or (isinstance(attempt,str) and not attempt.strip()):
        expected=f"{run_text}-a1.json"
    elif isinstance(attempt,bool) or not isinstance(attempt,(str,int)) or not str(attempt).strip():
        return "路由attempt非法"
    else:
        expected=f"{run_text}-a{str(attempt).strip()}.json"
    if path.name!=expected:
        return f"路由文件名{path.name}与内部run/attempt不一致"
    directory_day=parse_iso_date(path.parent.name)
    if directory_day is None:
        return "路由归档目录日期无法解析"
    observed=_aware_datetime(router_record.get("observed_at"))
    if observed is not None:
        observed_day=observed.astimezone(timezone(timedelta(hours=8))).date()
        if directory_day!=observed_day:
            return f"路由归档目录{path.parent.name}与观察日期{observed_day.isoformat()}不一致"
    return None

def assess_router_feedback(router_entry, outcome_entry, ledger_entry, *, linked=True, pair_reason=""):
    """Single trusted router/feedback pairing state shared by both reader views."""
    router=router_entry[2] if router_entry else None
    outcome=outcome_entry[2] if outcome_entry else None
    ledger=ledger_entry[2] if ledger_entry else None
    has_router=router is not None
    router_record=router or {}
    outcome_rec=outcome or {}
    route_run=_text_or_missing(router_record.get("github_run_id"))
    source_run=_text_or_missing(router_record.get("feedback_source_outcomes_run_id"))
    source_sha=router_record.get("feedback_source_outcomes_snapshot_sha256")
    outcome_run=_text_or_missing(outcome_rec.get("github_run_id"))
    outcome_sha=outcome_rec.get("snapshot_sha256")
    source_sha_label=str(source_sha)[:12] if isinstance(source_sha,str) and source_sha.strip() else "缺失"
    outcome_sha_label=str(outcome_sha)[:12] if isinstance(outcome_sha,str) and outcome_sha.strip() else "缺失"
    route_observed=_text_or_missing(router_record.get("observed_at"))
    outcome_capture=_text_or_missing(outcome_rec.get("capture_time"))
    base=(f"路由run {route_run}（观察 {route_observed}）"
          f"与最新反馈run {outcome_run}（捕获 {outcome_capture}）")
    if not linked or outcome is None or ledger is None:
        why=f"（{pair_reason}）" if pair_reason else ""
        detail=(f"后续路由反馈输入：UNVERIFIED_SOURCE_SNAPSHOT；{base}账本或反馈未通过同批完整性核验{why}；"
                "不能证明路由消费了最新OHLC反馈。")
        return {"state":"UNVERIFIED_SOURCE_SNAPSHOT","detail":detail,
                "short":"账户或反馈证据未通过同批完整性核验，路由证据无法配对",
                "delivery":"账户或反馈证据未通过同批完整性核验，路由证据无法配对；"
                           "日期相同不代表同批；投递未核（未见分发回执）。"}
    if not has_router:
        return {"state":"NO_ROUTER_RECORD","detail":"","short":"未取得路由记录",
                "delivery":"未取得路由记录；路由与账本市场日未能并核；投递未核（未见分发回执）。"}
    router=router_record
    route_day=parse_iso_date(router.get("signal_session"))
    ledger_day=parse_iso_date(ledger.get("last_market_session"))
    if route_day is None or ledger_day is None:
        detail=(f"后续路由反馈输入：SIGNAL_DAY_INVALID；路由signal_session "
                f"{_text_or_missing(router.get('signal_session'))}、账本市场日 "
                f"{_text_or_missing(ledger.get('last_market_session'))}缺失或不是合法日期；"
                "停止市场日比较，不能视为同一市场日或同批。")
        return {"state":"SIGNAL_DAY_INVALID","detail":detail,
                "short":"路由或账本市场日缺失/无法解析",
                "delivery":"路由或账本市场日缺失/无法解析，市场日未能并核；投递未核（未见分发回执）。"}
    ledger_day_label=ledger_day.isoformat()
    if route_day!=ledger_day:
        detail=(f"后续路由反馈输入：SIGNAL_DAY_MISMATCH；路由信号日 {route_day.isoformat()}、"
                f"账本市场日 {ledger_day_label}；即使反馈来源快照一致，也不能视为同一市场日或同批。")
        return {"state":"SIGNAL_DAY_MISMATCH","detail":detail,
                "short":f"路由信号日 {route_day.isoformat()}与账本市场日 {ledger_day_label}不同",
                "delivery":f"路由信号日{route_day.isoformat()}、账本市场日{ledger_day_label}，"
                           "不可视为同一市场日或同批；投递未核（未见分发回执）。"}
    route_time=_aware_datetime(router.get("observed_at"))
    outcome_time=_aware_datetime(outcome_rec.get("capture_time"))
    if route_time is None or outcome_time is None:
        detail=(f"后续路由反馈输入：UNVERIFIED_SOURCE_SNAPSHOT；{base}时间字段缺失或无法解析，"
                f"所能取得的反馈来源run {source_run}/快照 {source_sha_label}；"
                "不能证明消费了最新OHLC反馈。")
        return {"state":"UNVERIFIED_SOURCE_SNAPSHOT","detail":detail,
                "short":"路由或反馈时间字段缺失/无法解析",
                "delivery":f"路由与账本同为{ledger_day_label}，但路由或反馈时间字段缺失/无法解析；"
                           "日期相同不代表同批；投递未核（未见分发回执）。"}
    if route_time < outcome_time:
        detail=(f"后续路由反馈读回仍待验收：{base}；路由早于最新反馈，"
                f"其反馈来源run {source_run}/快照 {source_sha_label}；"
                "新反馈尚未证明被路由消费。")
        short=f"路由run {route_run}早于最新反馈run {outcome_run}（来源run {source_run}）"
        return {"state":"STALE_ROUTER_FEEDBACK","detail":detail,"short":short,
                "delivery":f"路由与账本同为{ledger_day_label}，但{short}；"
                           "日期相同不代表同批；投递未核（未见分发回执）。"}
    if not _valid_snapshot_hash(router):
        declared=router.get("snapshot_sha256")
        declared_label=str(declared)[:12] if isinstance(declared,str) and declared.strip() else "缺失"
        detail=(f"后续路由反馈输入：UNVERIFIED_ROUTER_SNAPSHOT；{base}，路由自身snapshot_sha256"
                f"（{declared_label}）缺失或无法按路由原文重算；不能证明路由及反馈来源可靠。")
        return {"state":"UNVERIFIED_ROUTER_SNAPSHOT","detail":detail,
                "short":"路由自身摘要无法重算或与声明不一致",
                "delivery":f"路由与账本同为{ledger_day_label}，但路由自身摘要无法重算或与声明不一致；"
                           "日期相同不代表同批；投递未核（未见分发回执）。"}
    path_problem=_router_provenance_problem(router_entry,router)
    if path_problem:
        detail=(f"后续路由反馈输入：UNVERIFIED_ROUTER_PROVENANCE；{base}，{path_problem}；"
                "不能证明路由归档与run一致。")
        return {"state":"UNVERIFIED_ROUTER_PROVENANCE","detail":detail,
                "short":"路由归档文件或目录无法核验",
                "delivery":f"路由与账本同为{ledger_day_label}，但路由归档文件或目录无法核验；"
                           "日期相同不代表同批；投递未核（未见分发回执）。"}
    if (source_run=="缺失"
            or not isinstance(source_sha,str) or not source_sha.strip()
            or not isinstance(outcome_sha,str) or not outcome_sha.strip()):
        detail=(f"后续路由反馈输入：UNVERIFIED_SOURCE_SNAPSHOT；{base}缺少反馈来源run或最新反馈快照字段，"
                "仅有较晚运行时间不能证明消费了最新OHLC反馈。")
        return {"state":"UNVERIFIED_SOURCE_SNAPSHOT","detail":detail,
                "short":"反馈来源run或快照字段缺失",
                "delivery":f"路由与账本同为{ledger_day_label}，但反馈来源run或快照字段缺失；"
                           "日期相同不代表同批；投递未核（未见分发回执）。"}
    if str(source_run)!=str(outcome_run) or source_sha!=outcome_sha:
        detail=(f"后续路由反馈输入：SOURCE_SNAPSHOT_MISMATCH；{base}，但路由声明的反馈来源"
                f"run {source_run}/快照 {source_sha_label} 与最新反馈run {outcome_run}/"
                f"快照 {outcome_sha_label} 不一致；不能视为同批消费。")
        short=(f"反馈来源run {source_run}/快照 {source_sha_label}与最新反馈"
               f"run {outcome_run}/快照 {outcome_sha_label}不一致")
        return {"state":"SOURCE_SNAPSHOT_MISMATCH","detail":detail,"short":short,
                "delivery":f"路由与账本同为{ledger_day_label}，但{short}；"
                           "日期相同不代表同批；投递未核（未见分发回执）。"}
    feedback=router.get("feedback")
    inner=feedback.get("feedback_source") if isinstance(feedback,dict) else None
    if not isinstance(inner,dict):
        detail=(f"后续路由反馈输入：UNVERIFIED_SOURCE_SNAPSHOT；{base}路由缺少内层"
                "feedback.feedback_source来源字段（旧格式证据不足）；不能证明内外来源与最新反馈一致。")
        return {"state":"UNVERIFIED_SOURCE_SNAPSHOT","detail":detail,
                "short":"路由缺少内层反馈来源字段",
                "delivery":f"路由与账本同为{ledger_day_label}，但路由缺少内层反馈来源字段；"
                           "日期相同不代表同批；投递未核（未见分发回执）。"}
    inner_run=_text_or_missing(inner.get("latest_outcomes_run_id"))
    inner_sha=inner.get("latest_outcomes_snapshot_sha256")
    inner_capture_raw=inner.get("latest_outcomes_capture_time")
    inner_capture_time=_aware_datetime(inner_capture_raw)
    if (inner_run=="缺失" or not isinstance(inner_sha,str) or not inner_sha.strip()
            or inner_capture_time is None):
        detail=(f"后续路由反馈输入：UNVERIFIED_SOURCE_SNAPSHOT；{base}路由内层反馈来源字段缺失或无法解析；"
                "不能证明内外来源与最新反馈一致。")
        return {"state":"UNVERIFIED_SOURCE_SNAPSHOT","detail":detail,
                "short":"路由内层反馈来源字段缺失或无法解析",
                "delivery":f"路由与账本同为{ledger_day_label}，但路由内层反馈来源字段缺失或无法解析；"
                           "日期相同不代表同批；投递未核（未见分发回执）。"}
    if str(inner.get("integrity") or "")!="MATCHED":
        detail=(f"后续路由反馈输入：SOURCE_INTEGRITY_UNVERIFIED；{base}路由内层来源完整性为"
                f"{_text_or_missing(inner.get('integrity'))}，不是MATCHED；不能视为同批消费。")
        return {"state":"SOURCE_INTEGRITY_UNVERIFIED","detail":detail,
                "short":"路由内层反馈来源完整性未核",
                "delivery":f"路由与账本同为{ledger_day_label}，但路由内层反馈来源完整性未核；"
                           "日期相同不代表同批；投递未核（未见分发回执）。"}
    inner_sha_label=str(inner_sha)[:12]
    if (str(inner_run)!=str(source_run) or str(source_run)!=str(outcome_run)
            or inner_sha!=source_sha or source_sha!=outcome_sha
            or inner_capture_time!=outcome_time):
        detail=(f"后续路由反馈输入：SOURCE_FIELDS_CONFLICT；{base}路由内外层反馈来源不一致"
                f"（外层run {source_run}/快照 {source_sha_label}，内层run {inner_run}/快照 {inner_sha_label}，"
                f"最新反馈run {outcome_run}/快照 {outcome_sha_label}；内层捕获 {_text_or_missing(inner_capture_raw)}）；"
                "不能视为同批消费。")
        return {"state":"SOURCE_FIELDS_CONFLICT","detail":detail,
                "short":"路由内外层反馈来源字段不一致",
                "delivery":f"路由与账本同为{ledger_day_label}，但路由内外层反馈来源字段不一致；"
                           "日期相同不代表同批；投递未核（未见分发回执）。"}
    detail=(f"后续路由反馈输入：MATCHED_SOURCE_SNAPSHOT；{base}，路由明示消费的反馈"
            f"run {source_run}/快照 {source_sha_label} 与最新结果一致；"
            "仍需核对策略选优与成熟样本，且不代表通知已投递。")
    short=f"已声明消费最新反馈run {outcome_run}/快照 {outcome_sha_label}"
    return {"state":"MATCHED_SOURCE_SNAPSHOT","detail":detail,"short":short,
            "delivery":f"路由与账本同为{ledger_day_label}，{short}；投递未核（未见分发回执）。"}

def router_feedback_check(router_record, outcome_record, ledger_record=None):
    if ledger_record is None or outcome_record is None:
        linked=False
        pair_reason="缺少账本或反馈记录"
    else:
        reasons=[]
        if not _valid_snapshot_hash(ledger_record):
            reasons.append("账本snapshot_sha256缺失或无法重算")
        if not _valid_snapshot_hash(outcome_record):
            reasons.append("反馈snapshot_sha256缺失或无法重算")
        pointer=outcome_record.get("paper_account_snapshot_sha256")
        if (not isinstance(pointer,str) or not pointer.strip()
                or pointer!=ledger_record.get("snapshot_sha256")):
            reasons.append("账本与反馈快照指针不一致或缺失")
        if not same_run_attempt(ledger_record,outcome_record):
            reasons.append("账本与反馈run/attempt不一致或缺失")
        linked=not reasons
        pair_reason="；".join(reasons)
    route_entry=(None,None,router_record) if router_record else None
    outcome_entry=(None,None,outcome_record) if outcome_record else None
    ledger_entry=(None,None,ledger_record) if ledger_record else None
    assessment=assess_router_feedback(route_entry,outcome_entry,ledger_entry,
                                      linked=linked,pair_reason=pair_reason)
    return assessment["state"],assessment["detail"],assessment["short"]

def reader_first_lines(records,*,now,linked,route_assessment=None):
    """Plain-language first screen derived only from archived raw records."""
    ledger=last_for(records,"national_team_paper_accounts_v5")
    if ledger and linked:
        _,_,r=ledger
        market=r.get("last_market_session")
        market_day=parse_iso_date(market)
        market_label=readable_session_label(market)
        capture_label=_short_capture_label(r.get("capture_time"))
        accounts=list((r.get("accounts") or {}).values())
        positions=[p for account in accounts for p in (account.get("positions") or [])]
        current=stale=unverifiable=0
        stale_dates=set(); bad_reasons=set()
        for p in positions:
            kind,reason=classify_position_valuation(p,market)
            if kind=="CURRENT":
                current+=1
            elif kind=="STALE":
                stale+=1
                stale_dates.add(str(p.get("last_mark_session")).strip())
            else:
                unverifiable+=1
                bad_reasons.add(VALUATION_REASON_LABELS.get(reason,"估值日无法核验"))
        if not positions:
            cutoff=f"数据截止：{capture_label}快照，账户市场日{market_label}，无持仓。"
        elif stale==len(positions):
            dates="、".join(sorted(stale_dates))
            cutoff=(f"数据截止：{capture_label}快照，账户市场日{market_label}，"
                    f"{len(positions)}笔持仓估值只到{dates}（早于市场日）；"
                    f"该账本尚未覆盖{market_label}收盘估值"
                    "（旧收盘价代理，不是成交价）。")
        elif current==len(positions):
            cutoff=(f"数据截止：{capture_label}快照，账户市场日{market_label}，"
                    f"{len(positions)}笔持仓估值到{market_label}（收盘价代理，不是成交价）。")
        else:
            bits=[]
            if current:
                bits.append(f"{current}笔到{market_label}")
            if stale:
                bits.append(f"{stale}笔只到{'、'.join(sorted(stale_dates))}（早于市场日）")
            if unverifiable:
                bits.append(f"{unverifiable}笔无法核验（{'、'.join(sorted(bad_reasons))}）")
            cutoff=(f"数据截止：{capture_label}快照，账户市场日{market_label}，"
                    f"持仓估值：{'；'.join(bits)}"
                    "（均为收盘价代理，不是成交价；无法核验项不得当作行情）。")
        decisions=[d for account in accounts for d in (account.get("decisions") or [])]
        new_open_decisions=sum(1 for d in decisions
                               if d.get("status")=="PAPER_OPEN_PROXY_FILLED"
                               and str(d.get("session"))==str(market))
        new_positions=sum(1 for p in positions if str(p.get("entry_session"))==str(market))
        new_open=max(new_open_decisions,new_positions)
        new_close=sum(1 for account in accounts
                      for t in (account.get("closed_trades") or [])
                      if str(t.get("exit_session"))==str(market))
        if market_day is None:
            action="模拟盘账本市场日缺失或无法解析，不能确认新成交对应日期或没有新成交；行情不能当作成交价。"
        elif new_open or new_close:
            action=(f"模拟盘账本只覆盖市场日{market_label}：该日新增纸面入场{new_open}、平仓{new_close}（非券商成交）。"
                    "价格均为日线代理，不是成交价。")
        else:
            action=(f"模拟盘账本只覆盖市场日{market_label}：该日没有新增纸面成交或平仓（非券商成交）。"
                    "价格均为日线代理，不是成交价。")
    elif ledger:
        cutoff="数据截止：模拟账户证据未通过完整性核验，持仓估值截止日无法核验。"
        action="模拟盘账户证据未通过完整性核验，不能确认新动作；不能用其价格代理当成交价。"
    else:
        cutoff="数据截止：没拿到模拟账户原始证据，持仓估值截止日无法核验。"
        action="没拿到模拟盘原始记录，不能确认新动作。"
    merged=last_for(records,"national_team_merged")
    if merged:
        event=merged[2].get("funding_event") or {}
        partial=event.get("partial_funding") or {}
        fact=event.get("four_etf_factor") or {}
        if partial:
            coverage=partial.get("fund_count_coverage") or "未知"
            period=partial.get("period")
            if isinstance(period,(list,tuple)) and len(period)==2:
                start=_short_date_label(period[0]); end=_short_date_label(period[1])
                if start!="无法核验" and end!="无法核验":
                    period_text=f"比较区间{start}→{end}"
                else:
                    period_text="比较区间无法核验"
            else:
                period_text="比较区间无法核验"
            etf=(f"ETF独立区间覆盖{coverage}（非全部四只，{period_text}），"
                 "份额×净值代理不是国家队买入。")
        elif fact:
            etf=(f"ETF完整四只研究日{fact.get('trade_date')}；"
                 "份额×净值代理不是国家队买入。")
        else:
            etf="ETF原始记录没有可用份额/NAV覆盖，未拿到覆盖结论。"
    else:
        etf="没拿到ETF原始证据，不补覆盖结论。"
    outcome=last_for(records,"national_team_left_outcomes_v5")
    router=last_for(records,"national_team_router")
    if route_assessment is None:
        route_assessment=assess_router_feedback(router,outcome,ledger,linked=linked)
    delivery=route_assessment["delivery"]
    return ["**读者首屏**",f"- {cutoff}",f"- {action}",f"- {etf}",f"- {delivery}"]

def verified_freeze_intent(record: dict, now: str):
    """Compact prospective intent evidence, independent of the execution ledger.

    A valid archived payload is not a fill, a new notification, or a new
    trading rule. Stable IDs use signal date, arm and stock, not run/hash.
    """
    try:
        if (record.get("trade_authorized") is not False
                or record.get("broker_orders") != []
                or (record.get("admission") or {}).get("pilot_admitted") is not True
                or not record.get("freeze_payload_sha256")
                or digest({k: v for k, v in record.items() if k != "freeze_payload_sha256"})
                != record["freeze_payload_sha256"]):
            return None
        signal = record["signal_session"]
        next_day = record["measurement"]["next_session"]
        captured = datetime.fromisoformat(record["freeze_time"])
        if captured.tzinfo is None:
            return None
        local = captured.astimezone(timezone(timedelta(hours=8)))
        if (date.fromisoformat(signal).isoformat() != signal
                or date.fromisoformat(next_day).isoformat() != next_day
                or signal > local.date().isoformat()
                or local.date().isoformat() > now[:10]
                or next_day <= signal
                or local >= datetime.fromisoformat(next_day + "T09:30:00+08:00")):
            return None
        arms = {"SHALLOW_DIP", "DEEP_DIP", "R_BOUNCE", "EARLY_ENTRY"}
        policies = record["paper_policies"]
        if not isinstance(policies, dict) or not policies or set(policies) - arms:
            return None
        orders = {}
        for arm, policy in policies.items():
            for order in policy["orders"]:
                stock = order["stock"]
                shares = order["shares_indicative"]
                close = Decimal(str(order["last_close"]))
                if (not isinstance(stock, str) or len(stock) != 6
                        or not stock.isascii() or not stock.isdigit()
                        or type(shares) is not int or shares <= 0
                        or not close.is_finite() or close <= 0
                        or order.get("intended_session") != next_day
                        or order.get("state") != "WAIT_FUTURE_OPEN_FOR_PAPER_FILL"
                        or order.get("fill") is not None
                        or order.get("paper_position") != 0):
                    return None
                key = f"{signal}:{arm}:{stock}"
                if key in orders:
                    return None
                orders[key] = (shares, str(close))
        return signal, next_day, captured, orders
    except (KeyError, TypeError, ValueError, AttributeError, ArithmeticError):
        return None


def freeze_notification_lines(records, reference_dir, now):
    # All dated freezes, not just the most recently regenerated archive.
    # A repeated stable ID is not a fresh event. Conflicting same-day
    # payloads are surfaced for original-record review, never unioned.
    by_day = {}
    conflicts = set()
    unverified = []
    for folder, path, record in records:
        if folder != "national_team_left_entry_v5":
            continue
        fact = verified_freeze_intent(record, now)
        if fact is None:
            unverified.append(relative_link(path, reference_dir))
            continue
        signal, next_day, captured, orders = fact
        previous = by_day.get(signal)
        if previous is not None:
            if (next_day, orders) != (previous[0][1], previous[0][3]):
                conflicts.add(signal)
            elif captured < previous[0][2]:
                by_day[signal] = (fact, path)
        else:
            by_day[signal] = (fact, path)
    lines = ["**通知取证入口：原始业务ID（不是已通知回执）**",
             "- 独立冻结意向仅证明纸面计划，不是账户执行；比较原始业务ID后才判断是否为新B类事件。"]
    for signal in sorted(by_day, reverse=True):
        (day, next_day, captured, orders), path = by_day[signal]
        source = relative_link(path, reference_dir)
        if signal in conflicts:
            lines.append(f"- FREEZE_EVIDENCE_CONFLICT {signal}：[原件]({source})；不得合并不同意向。")
            continue
        ids = ", ".join(sorted(orders)) or "无纸面意向"
        lines.append(f"- VERIFIED_FREEZE_INTENT {day}；首次归档 {captured.isoformat()}；拟执行 {next_day}；"
                     f"ID {ids}；[原件]({source})。")
        if signal == max(by_day):
            for key, (shares, close) in sorted(orders.items()):
                lines.append(f"  - {key}：拟{shares}股，冻结参考收盘价{close}元（不是成交价）。")
    if unverified:
        lines.append("- FREEZE_EVIDENCE_UNVERIFIED："
                     + "；".join(f"[待核原件]({p})" for p in unverified)
                     + "；不能推断该批无新事件。")
    if not by_day and not unverified:
        lines.append("- 无可读取冻结原件；不能仅据此判断无更新。")
    return lines


def generate(root:Path,*,now:str, records:list[tuple[str,Path,dict]]|None=None)->dict:
    if records is None:records=enumerate_records(root)
    wiki=root/"wiki"
    (wiki/"indices").mkdir(parents=True,exist_ok=True)
    (wiki/"compiled").mkdir(parents=True,exist_ok=True)
    index=wiki/"indices"/"national-team.md"
    briefing=wiki/"compiled"/"briefing.md"
    def marker(ident,kind,header):
        return f"---\nid: {ident}\ntype: {kind}\nstatus: maintained\nupdated: {now[:10]}\n---\n# {header}\n\n"
    lead=("Source-backed **captured observations**, not broker fills. "
          "Latest failed attempt does NOT invalidate prior historic source evidence; "
          "prior positive data is not a newly observed today's inflow. "
          "NO_STATUS_FIELD means the record has no summary status, not that an Actions run failed.\n\n"
          "[根MOC](../../MOC.md) · [E2E红队审计](../audits/AUD-2026-10-28-e2e-release-gate.md)\n\n")
    lines=["| Source class | Trade/record date | Run ID | Recorded status | Evidence |",
           "| --- | --- | --- | --- | --- |"]
    for folder,path,r in records:
        name=CATEGORIES[folder]
        date=str(r.get("funding_date") or r.get("asof_requested") or
                 r.get("asof") or path.parent.name)
        run=str(r.get("run_id") or path.stem)
        status=recorded_status(r)
        label=relative_link(path,index.parent)
        lines.append(f"| {name} | {date} | {run} | {status.replace('|','/')} | [JSON]({label}) |")
    if not records:lines.append("| No national-team source record | — | — | unavailable | — |")
    index.write_text(marker("GENERATED-NATIONAL-TEAM","log","国家队四ETF与股票追踪实际运行索引")
                     +lead+"\n".join(lines)+"\n",encoding="utf-8")
    attempt=last_for(records,"national_team_etf")
    full=last_for(records,"national_team_merged",
        lambda r:(r.get("funding_event") or {}).get("four_etf_factor") is not None)
    # The original successfully observed direct 4-fund factor may predate merge.
    if full is None:
        full=last_for(records,"national_team_etf",
            lambda r:(r.get("funding_event") or {}).get("four_etf_factor") is not None)
    watch=last_for(records,"national_team_watch",
                   lambda r:r.get("status")=="INDEX_PROXY_RESEARCH_WATCHLIST")
    frozen=last_for(records,"national_team_events")
    paper=last_for(records,"national_team_paper")
    pcf=last_for(records,"national_team_pcf")
    red=last_for(records,"national_team_audits")
    v2=last_for(records,"national_team_strategy",lambda r:r.get("model_version")=="NT_FLOW_PIT_V2_20261028" and r.get("status")=="FROZEN_PROSPECTIVE_RESEARCH" and r.get("new_event_count",0)>0)
    info=[
        "[根MOC](../../MOC.md) · [国家队所有实跑记录](../indices/national-team.md) · "
        "[模型演进](../models/registry.md) · [红队审计](../audits/AUD-2026-10-28-e2e-release-gate.md)",
        "",
        "**主线：法定主体低频披露与四沪深300ETF高频资金代理分开 → V3资金观察 → V5四组纸面账户与同额510300对照；旧S1/S2仅历史。**",
        "",
    ]
    def bullet(label,entry):
        if entry is None:return f"- {label}：无可复核持久化记录。"
        folder,path,r=entry
        return (f"- {label}：[run {r.get('run_id',path.stem)}]({relative_link(path,briefing.parent)})；"
                f"状态 `{recorded_status(r)}`；"
                f"日期 {r.get('funding_date') or r.get('asof_requested') or r.get('asof') or path.parent.name}。")
    info.append(bullet("最新ETF源采集尝试",attempt))
    info.append(bullet("最近完整四ETF份额/NAV研究归档",full))
    if full is not None:
        _,path,r=full
        ev=r.get("funding_event") or {}
        fact=ev.get("four_etf_factor") or {}
        if fact:
            info.extend([
                f"- 最近完整基金资金研究日：**{fact.get('trade_date')}**；"
                f"合计当日净份额×NAV代理 **{fact.get('daily_net_creation_proxy_cny')} 元**；"
                "这不是汇金个人账户当日买入。",
                f"- 最近完整5日资金强度：**{(fact.get('five_day') or {}).get('net_creation_pct_initial_aum')}**；"
                "基金NAV尚需发行人原件复核、份额拆并需独立验证；极值应标异常而非直接买点。"
            ])
    merged_latest=last_for(records,"national_team_merged")
    if merged_latest:
        _,mp,m=merged_latest
        partial=(m.get("funding_event") or {}).get("partial_funding") or {}
        if partial:
            info.append(f"- 最新部分资金：[原件]({relative_link(mp,briefing.parent)})；"
                        f"交易日区间 {partial.get('period')}；覆盖 {partial.get('fund_count_coverage')}；"
                        f"净份额×NAV代理 {partial.get('net_creation_proxy_cny')} 元；"
                        "不得补成四只完整资金或归因于汇金。")
    info.append(bullet("最近真实指数权重代理股票观察名单",watch))
    if watch is not None:
        _,path,r=watch
        ranking=r.get("research_ranking") or {}
        info.append(f"- 最新实测股票样本数：**{ranking.get('ranked_from_n_stocks','未知')}**；"
                    f"指数权重覆盖约 **{r.get('pool_weight_coverage','未知')}**；"
                    "指数权重非ETF真实PCF，且未证明个股跟随收益。")
    v3 = last_for(records,"national_team_v3")
    router = last_for(records,"national_team_router")
    ledger = last_for(records,"national_team_paper_accounts_v5")
    outcomes = last_for(records,"national_team_left_outcomes_v5")
    intent = last_for(records,"national_team_left_entry_v5")
    info.extend(["", "**当前研究执行主线：V3资金 → V5路由 → 连续模拟盘；旧V2/A2/B仅历史归档。**",
                 bullet("V3最新回放",v3),bullet("V5最新事件路由",router),bullet("V5最近不可回写冻结",intent),
                 bullet("V5最新独立前瞻路径",outcomes),bullet("V5最新模拟账本",ledger)])
    if v3:
        _,_,r=v3
        quality=r.get("data_quality",{})
        latest=r.get("latest_session") or ((r.get("daily") or [{}])[-1])
        capture=(r.get("source_provenance") or {}).get("denominator_capture") or {}
        ratio = display_value(latest.get('ordinary_float_coverage_ratio'), "未提供（无法核验）")
        info.append(f"- 指数交易日 {quality.get('last_index_day')}；最新完整四份额日 {quality.get('last_full_four_share_day')}；"
                    f"普通覆盖率有效日 {quality.get('ratio_days')}，历史PIT核验日 {quality.get('ratio_pit_verified_days')}；"
                    f"最新分母采集 {capture.get('status','NOT_CAPTURED')}；当前普通覆盖率 {ratio}。")
    if router:
        _,_,r=router
        f=r.get("funding") or {};fb=r.get("feedback") or {}
        info.append(f"- 资金观察交易日 {r.get('signal_session')}；路由 {r.get('status')}；"
                    f"资金模式 {f.get('funding_basis','SHARE_PROXY_LEGACY')}；"
                    f"同额成熟10日独立簇 {fb.get('paired_10d_events')}/8；默认组 {r.get('selected_policy')}。")
        info.append(f"- 路由首次观察 {r.get('observed_at')}；单日/五日研究代理 "
                    f"{f.get('net_creation_1d_cny_proxy')}/{f.get('net_creation_5d_cny_proxy')} 元；"
                    f"指数五日收益 {f.get('index_ret5')}；此口径与交易所完整份额/NAV分别展示。")
        policy=r.get("policy_overlay") or {}
        info.append(f"- 政策—资金共振：{policy.get('status')}；来源健康 {policy.get('source_health')}；"
                    f"匹配事件 {policy.get('matched_funding_event_ids')}。")
        cohort = fb.get("exp0017_cohort") or {}
        early = (cohort.get("EARLY_ENTRY") or {}).get("10") or {}
        chase = (cohort.get("R_BOUNCE") or {}).get("10") or {}
        info.append(f"- EXP-0017 新规则10日成熟簇：早期 {early.get('matured_clusters', 0)}、"
                    f"追涨 {chase.get('matured_clusters', 0)}；"
                    "未成熟不能当作策略学习或真实成交。")
        complete = ((full[2].get("funding_event") or {}).get("four_etf_factor") or {}) if full else {}
        if f.get("exchange_shares_complete") is False or f.get("exchange_nav_complete") is False:
            info.append(f"- 资金证据降级：信号日 {r.get('signal_session')} 的交易所四ETF份额/NAV未齐；"
                        f"最近源端完整日 {complete.get('trade_date', '未知')}；"
                        "当前份额代理不是当日完整官方资金信号。")
    # One trust boundary for both derived views: never render account-derived
    # money, counts, or execution status before the existing evidence gate.
    linked = False
    pair_reason = ""
    decision_conflict = False
    if ledger:
        _,_,r=ledger
        decision_pairs = [(arm, d) for arm, account in r.get("accounts", {}).items()
                          for d in account.get("decisions", [])]
        decisions = [d for _, d in decision_pairs]
        ids = [d.get("id") for d in decisions]
        decision_conflict = (any(not isinstance(key, str) or len(key.split(":")) != 3 or
                                 key.split(":")[1] != arm
                                 for arm, d in decision_pairs for key in [d.get("id")])
                             or len(ids) != len(set(ids)))
        if decision_conflict:
            info.append("- EVIDENCE_CONFLICT：账户决策ID重复、缺失或所属组不符；"
                        "累计入场与跳过数量不得当作已验证数据。")
        if outcomes:
            linked, pair_reason = assess_ledger_outcome_pair(ledger, outcomes, decision_conflict)
        info.append(f"- OHLC反馈与连续账本读回：{'MATCHED_SNAPSHOT' if linked else 'NOT_VERIFIED'}；"
                    f"反馈{_run_attempt_label(outcomes[2]) if outcomes else 'run MISSING / attempt MISSING'}、"
                    f"账户{_run_attempt_label(r)}；"
                    "须四组完整、无决策ID冲突、非实盘授权、同run同attempt、原文哈希重算一致及四组汇总匹配。"
                    "此为文件完整性，不代表独立真实成交或策略盈利。")
        if not linked and pair_reason:
            info.append(f"- 同批核验未通过原因：{pair_reason}；不得输出账户金额或执行结论。")
    route_assessment = assess_router_feedback(
        router, outcomes, ledger, linked=linked, pair_reason=pair_reason)
    # Put the event index before the long historical and engineering view.
    event_lines = freeze_notification_lines(records, briefing.parent, now)
    if linked:
        for arm, account in ledger[2]["accounts"].items():
            opened = sorted(d["id"] for d in account.get("decisions", [])
                            if d.get("status") == "PAPER_OPEN_PROXY_FILLED")
            closed = [t.get("id") for t in account.get("closed_trades", [])]
            if (any(not isinstance(key, str) or len(key.split(":")) != 3
                    or key.split(":")[1] != arm for key in closed)
                    or len(closed) != len(set(closed))):
                event_lines.append(f"- CLOSE_ID_UNVERIFIED {arm}；须核对原始账本。")
            else:
                event_lines.append(f"- {arm} OPEN_ID：{', '.join(opened) or '无'}；"
                                   f"CLOSE_ID：{', '.join(sorted(closed)) or '无'}。")
    else:
        event_lines.append("- 账户入退场ID未过同批完整性门；不输出账户事件或金额。")
    info[5:5] = event_lines + [""]
    if linked:
        _,_,r=ledger
        market=r.get("last_market_session")
        market_label=readable_session_label(market)
        info.append(f"- 账户市场日期 **{market_label}**；捕获 {display_value(r.get('capture_time'))}；纸面非券商成交。")
        stale=[]
        unverifiable=[]
        for arm,account in r.get("accounts",{}).items():
            for p in account.get("positions",[]):
                kind,reason=classify_position_valuation(p,market)
                if kind=="STALE":
                    stale.append((arm,p))
                elif kind=="UNVERIFIABLE":
                    unverifiable.append((arm,reason))
        if stale:
            counts={}
            for arm,_ in stale:
                counts[arm]=counts.get(arm,0)+1
            stale_dates="、".join(sorted({str(p.get("last_mark_session")).strip() for _,p in stale}))
            detail="、".join(f"{arm} {count}" for arm,count in counts.items())
            info.append(f"- 估值过时（STALE_VALUATION）：账户市场日 {market_label}，但 "
                        f"{len(stale)} 个持仓估值仍停留在 {stale_dates}（{detail}）；"
                        f"权益、浮动盈亏与持仓估值为旧收盘价代理，不代表 {market_label} 收盘估值。")
        if unverifiable:
            reasons={}
            for arm,reason in unverifiable:
                arm_counts=reasons.setdefault(reason,{})
                arm_counts[arm]=arm_counts.get(arm,0)+1
            reason_parts=[]
            for reason in ("MISSING_VALUATION_DATE","UNPARSEABLE_VALUATION_DATE",
                           "MISSING_OR_INVALID_VALUATION_PRICE",
                           "LATER_THAN_TARGET_SESSION","UNPARSEABLE_TARGET_SESSION"):
                if reason in reasons:
                    label=VALUATION_REASON_LABELS[reason]
                    detail="、".join(f"{arm} {count}" for arm,count in reasons[reason].items())
                    total=sum(reasons[reason].values())
                    reason_parts.append(f"{label} {total}（{detail}）")
            info.append(f"- 估值无法核验（VALUATION_UNVERIFIABLE）：{len(unverifiable)} 个持仓估值日无法核验；"
                        f"原因：{'、'.join(reason_parts)}；不得当作当天正常估值。")
        info.extend(["",
                 "| 组 | 现金 | 权益 | 持仓数 | 平仓数 | 扣费净盈亏 | 同额S0已实现超额 | valuation_status |",
                 "| --- | --- | --- | --- | --- | --- | --- | --- |"])
        for arm,account in r.get("accounts",{}).items():
            summary=account.get("summary") or {}
            values=[arm,summary.get("cash_cny"),summary.get("equity_after_estimated_exit_cost_cny"),
                    summary.get("open_positions"),summary.get("closed_trades"),summary.get("net_pnl_cny"),
                    summary.get("realized_excess_s0_equal_capital_cny"),
                    arm_valuation_status(account.get("positions",[]),market)]
            info.append("| "+" | ".join(display_value(v) for v in values)+" |")
        fills = sum(d.get("status") == "PAPER_OPEN_PROXY_FILLED" for d in decisions)
        skipped = sum(d.get("status") == "PAPER_ENTRY_SKIPPED" for d in decisions)
        info.append(f"- 累计账户决策：纸面开盘入场 {fills}、合法跳过 {skipped}；"
                    f"累计源事件 {r.get('source_event_count', '未知')}；"
                    "不把再次归档或 OHLC 开盘代理算新增实际交易。")
        if intent:
            _, _, frozen_intent = intent
            signal_day = frozen_intent.get("signal_session")
            next_session = (frozen_intent.get("measurement") or {}).get("next_session")
            planned = [f"{signal_day}:{arm}:{order['stock']}"
                       for arm, policy in (frozen_intent.get("paper_policies") or {}).items()
                       for order in (policy.get("orders") or []) if order.get("stock")]
            if decision_conflict or len(planned) != len(set(planned)):
                info.append("- EVIDENCE_CONFLICT：最新冻结意向重复或账户决策不唯一，"
                            "不得推断本批已成交、跳过或完成。")
            else:
                decisions_by_id = {d["id"]: d for d in decisions}
                filled = sum(decisions_by_id.get(key, {}).get("status") == "PAPER_OPEN_PROXY_FILLED"
                             for key in planned)
                skipped = sum(decisions_by_id.get(key, {}).get("status") == "PAPER_ENTRY_SKIPPED"
                              for key in planned)
                late = sum(decisions_by_id.get(key, {}).get("status") == "LATE_INTENT_NO_BACKFILL"
                           for key in planned)
                undecided = sum(key not in decisions_by_id for key in planned)
                other = len(planned) - filled - skipped - late - undecided
                info.append(f"- 最新冻结 {signal_day}：{len(planned)}条意向，"
                            f"已纸面入场 {filled}、按规则跳过 {skipped}、"
                            f"迟到不补单 {late}、无账户决策 {undecided}、其他状态 {other}；"
                            "按冻结日＋组别＋股票代码核对；独立OHLC情景不是账户成交。")
            last_session = r.get("last_market_session")
            last_day = parse_iso_date(last_session)
            next_day = parse_iso_date(next_session)
            now_day = parse_iso_date(now[:10]) if isinstance(now,str) else None
            if last_day is None or next_day is None or now_day is None:
                now_label = readable_session_label(now[:10] if isinstance(now,str) else now)
                info.append(
                    f"- 冻结意向执行日无法核验（EXECUTION_DATE_UNVERIFIABLE）："
                    f"账户市场日 {readable_session_label(last_session)}、"
                    f"拟定执行日 {readable_session_label(next_session)}、"
                    f"生成日期 {now_label}；停止日期先后比较，"
                    "不推断尚未到达、待读回或已过期，也不推断已执行。")
            elif last_day < next_day:
                last_label = last_day.isoformat()
                next_label = next_day.isoformat()
                if now_day < next_day:
                    info.append(f"- 最新冻结拟于 {next_label} 开盘研究；"
                                f"账户市场日仍为 {last_label}，"
                                "预定市场日尚未到达，不得把意向当成入场。")
                elif now_day == next_day:
                    info.append(f"- 执行日待读回：预定 {next_label}，"
                                f"账户市场日仍为 {last_label}；"
                                "不能在收盘归档前宣称已执行。")
                else:
                    info.append(f"- OVERDUE_MARKET_READBACK：预定执行日 {next_label} 已过去，"
                                f"账本只到 {last_label}；检查真实源与Actions，禁止补写历史成交。")
            elif not decision_conflict and len(planned) == len(set(planned)) and undecided:
                info.append("- 生产缺口：账户市场日已达到预定执行日，但部分意向无账户决策；"
                            "须查实际行情及不可回写账本，不能倒签成交。")
    elif ledger:
        info.append("- NOT_VERIFIED：账户或反馈完整性未通过；不输出账户现金、权益、盈亏、持仓、成交计数及执行结论。")
        if intent:
            frozen_intent = intent[2]
            planned = [f"{frozen_intent.get('signal_session')}:{arm}:{order['stock']}"
                       for arm, policy in (frozen_intent.get("paper_policies") or {}).items()
                       for order in (policy.get("orders") or []) if order.get("stock")]
            if len(planned) != len(set(planned)):
                info.append("- EVIDENCE_CONFLICT：最新冻结意向重复；不得推断本批已成交。")
    elif intent:
        info.append("- NO_PAPER_LEDGER：存在最新冻结但无连续模拟账户快照，"
                    "不得报告任何该批入场。")
    if outcomes:
        _, _, outcome = outcomes
        source_errors = sorted({code for result in (outcome.get("results") or [])
                                for policy in (result.get("policy_results") or {}).values()
                                for code in (policy.get("errors") or {})})
        if source_errors:
            info.append(f"- 本次OHLC跟踪来源异常（全批次）：{', '.join(source_errors)}；"
                        "需查原始错误及替代行情证据，不得当成精确盘口成交。")
    if router:
        info.append(f"- {route_assessment['detail']}")
    info[:0]=reader_first_lines(records,now=now,linked=linked,route_assessment=route_assessment)+[""]
    if ledger or outcomes or router or intent:
        info.extend(["", "**最新V5纸面交易明细（与账本及反馈同run/同attempt核对）**"])
        if not linked:
            info.append("- NOT_VERIFIED：账户或反馈完整性未通过；不输出已核实逐笔成交。")
        else:
            account_record=ledger[2]
            market=account_record.get("last_market_session")
            info.append(f"- 市场日 {readable_session_label(market)}；原始账本SHA256 {account_record.get('snapshot_sha256')}。"
                        "事件按原始ID去重，重新归档不是新增交易。")
            for arm,account in account_record["accounts"].items():
                for p in account.get("positions", []):
                    kind,reason=classify_position_valuation(p,market)
                    close=display_value(p.get("last_mark_close"))
                    if kind=="CURRENT":
                        valuation=f"估值 {str(p.get('last_mark_session')).strip()} @{close}"
                    elif kind=="STALE":
                        valuation=f"估值 {str(p.get('last_mark_session')).strip()} @{close}（估值过时）"
                    else:
                        label=VALUATION_REASON_LABELS.get(reason,"估值日无法核验")
                        if reason=="LATER_THAN_TARGET_SESSION":
                            valuation=f"估值 {str(p.get('last_mark_session')).strip()} @{close}（无法核验：{label}）"
                        elif reason=="MISSING_OR_INVALID_VALUATION_PRICE":
                            valuation=f"估值 {str(p.get('last_mark_session')).strip()}（无法核验：{label}）"
                        else:
                            valuation=f"估值无法核验（{label}） @{close}"
                    info.append(f"- {arm} 持仓 {p.get('stock')} {p.get('shares')}股，"
                                f"入场 {p.get('entry_session')} @{p.get('entry_open_raw')}，"
                                f"{valuation}；ID {p.get('id')}。")
                for t in account.get("closed_trades", []):
                    if market and t.get("exit_session")==market:
                        info.append(f"- {arm} 本市场日平仓 {t.get('stock')} "
                                    f"{t.get('entry_open_raw')}→{t.get('exit_price_raw')}，"
                                    f"净盈亏 {t.get('net_pnl_cny')} 元，"
                                    f"同额S0超额 {t.get('excess_s0_equal_capital_cny')} 元，"
                                    f"{t.get('exit_reason')}；ID {t.get('id')}。")
            info.append("- 以上入场、估值、平仓及触价均为日线 OHLC/收盘纸面代理，不是券商成交价；"
                        "日内触价与基准收盘未必同刻。")
        # The old daily generator requires retired V1/V2 companion records.
        # Derive the active daily view from exactly the same V5 evidence as the briefing.
        daily=wiki/"compiled"/"national_team_daily.md"
        daily.write_text(marker("NT-COMPILED-DAILY","compiled","国家队相关ETF资金与V5模拟盘观察简报")
                         +"\n".join(info)+"\n\n旧V1/V2日报仅见 [历史归档](../../records/national_team_daily/)；"
                         "当前视图不代表通知已发送，须另与上次已发送事件比较。\n",encoding="utf-8")
    info.extend(["","**历史归档（不作为当前新信号）：**"])
    info.append(bullet("最近四ETF独立V2前瞻选股",v2))
    if v2 is not None:
        _,v2_path,v2_record=v2
        s1=[x["symbol"] for x in v2_record.get("s1_ranked",[])]
        s2=[x["symbol"] for x in v2_record.get("s2_ranked",[])]
        info.append(f"- V2真实首次可得时刻：{v2_record.get('strategy_first_public_at')}，底层四ETF资金日：{v2_record.get('flow_date')}；"
                    f"S1资金/成交额研究组 **{', '.join(s1)}**；"
                    f"S2独立价格确认研究组 **{', '.join(s2)}**。")
        info.append("- V2仅以资金为择时触发（CSI300代理权重跨ETF相同，不能辨识逐股票实际买盘）；"
                    "5/10/20日净超额收益待未来真实行情成熟；旧V1组合不可替换初始冻结股单。")
    for label,item in [
        ("最近PCF采集尝试",pcf),("最近纸面事件冻结",frozen),
        ("最近纸面收益观察",paper),("最近独立实跑红队审计",red)]:
        info.append(bullet(label,item))
    info.extend(["", "**投资结果状态：暂无独立样本外净超额收益验证；不推断任何国家队真实账户买卖、已成交订单或必然盈利。**",
                "", "自动页面仅汇总已保存的证据。最新综合workflow是否为绿色，仍需单独查GitHub Actions对应SHA。"])
    briefing.write_text(marker("COMPILED-BRIEFING","overview","国家队资金→成分股研究 Agent 最新证据简报")
                        +"\n".join(info)+"\n",encoding="utf-8")
    return {"national_team_records":len(records),"sources_index":str(index),
            "briefing":str(briefing),"last_complete_four_run":full[2].get("run_id") if full else None}
