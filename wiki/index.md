---
id: MOC-WIKI
type: moc
status: maintained
updated: 2026-12-13
---

## 2026-12-13　[EXP-0020 追涨退出对照](experiments/EXP-0020-momentum-exits.md)

查阅四组退出规则、共同基准和离线复现命令。

## 2026-12-12　[EXP-0019 开盘可用仓位复核](experiments/EXP-0019-opening-capacity.md)

查阅开盘顺序、原始归档、固定交易的退出期限对照及复现命令。

## 2026-11-25：EXP-0018 择时/选股分离研究（候选分支，未替换生产）

- [实验协议与逐笔经济归因](experiments/EXP-0018-timing-alpha-validation.md)：11/24市场日24笔平仓费后净-541.52元，价格毛-163.88元、费用/滑点/舍入差额377.64元；新版EXP-0017的12笔净-575.09元，旧V5的12笔净+33.57元，均为描述性而非版本因果。基线 main `69f2b2d1fd0cf9cbeb7b129d916d7b56804279fb`，只读归因代码 `d2ae0c05c23a91c5a28cc154019281c5b99b4d31`；Python及同SHA CI待执行核验。先验证数据、ETF择时及个股独立Alpha，再决定是否引入新影子账户；现有策略、频率、历史原件及无券商订单约束不变。所有经济效果验收门保持OPEN。


## 2026-11-17：EXP-0017 早期试仓与主动追涨（候选实现，待CI/生产验证）
- 参见 [EXP-0017](experiments/EXP-0017-early-flow-momentum.md)。早期50亿元单日四ETF代理独立纸面试仓；R_BOUNCE主动追涨不设3%上限；新增EARLY_ENTRY账本保留前三组历史。09:15前合法冻结可研究当日开盘。原四ETF、cron、三时段、T+1/T+2及历史不改。新旧R收益分版本，阶段二/三依据新成熟样本，不把代码合入当作验收。


## 2026-11-06：EXP-0014 执行与迟到行情修复验收

[新对抗审计](audits/AUD-2026-11-06-exp0014-paper-execution.md) · [连续模拟盘协议](experiments/EXP-0014-v5-paper-account.md) · [主分支289项全库门#42180430286](https://github.com/lican1213/a-share-momentum-runner/actions/runs/42180430286) · [真实三组落盘#42180430149](../records/national_team_paper_accounts_v5/2026-11-06/42180430149-a1.json)。跳空价配ETF开盘、同本金扣费超额、迟到股票OHLC按原日历补核算**退出**；不补买、不改历史冻结。11/06 15:23股票日线仍缺，三组是`STALE_PRICE`和0已平仓，18:45正常定时业务结果尚不能提前宣称。

## 2026-11-03：EXP-0016 盘后流水线时效修复

[时效实验与历史不可倒签原则](experiments/EXP-0016-scheduling-timeliness.md)：V3成功后立刻触发V5事件路由，V5成功后触发三组模拟账本；保留17:25/18:05/18:45三个原cron兜底。对UTC计划触发与真实运行/上游完成的分钟差进行非阻断告警。11月3日旧冻结的11月4日拟开盘不变；不通过补录11月3日的纸面成交粉饰调度延误。

## 2026-11-02：EXP-0015 官方政策 × 四ETF逆势申购共振

[完整实验协议](experiments/EXP-0015-policy-etf-resonance.md) · [一手政策采集与事件分组](../national_team/policy_overlay.py) · [采集命令](../scripts/collect_national_team_policy.py) · [原V5每日18:05路由](../.github/workflows/national-team-event-router-v5.yml)。增加官方政策日期/首次观察时间与四ETF资金事件的同源关联；不新增进场硬条件，不改三组纸面账户和原始沪深300ETF覆盖率指标。[真实三源归档#41462220387](../records/national_team_policy/2026-11-02/41462220387-a1.json)已成功：本轮央行6条、国务院30条，证监会临时超时（上轮正常20条）；政策命中0，ETF资金日10/30已冻，不追认新纸面交易。



## 2026-11-02：V5三组真实连续纸面现金盘上线（EXP-0014）

[完整纸面交易协议](experiments/EXP-0014-v5-paper-account.md) · [现金/持仓/逐笔引擎](../national_team/paper_account_v5.py) · [每日18:45原V5跟踪工作流](../.github/workflows/national-team-left-outcomes-v5.yml)。修复之前只有候选`fill=None`、没有持续模拟现金/交易结果的缺口；SHALLOW_DIP、DEEP_DIP、R_BOUNCE三组独立虚拟30,000元，次日开盘OHLC模拟入场、T+1以后止盈/止损、T+2时间退出及510300比较代理。无新资金事件明确保持现金；历史冻结不重写，真实券商订单仍为零。
## 2026-11-02：推送/工作流定时与V5对齐

ChatGPT[国家队三时段推送](../MOC.md)保持08:30/12:30/17:30，报告以当时可得四ETF源、主市值覆盖率和最新V5同资金簇左/右侧纸面收益证据为准；不会把旧A2/B日常冻结当V5。老A2/B停止push/cron自动运行，保留手动历史研究入口；V3、ETF实源、V5事件与MFE/MAE反馈保持定时，具体见[根MOC](../MOC.md)。
## 2026-11-02：EXP-0013收益路径＋右侧参考＋退役旧入口

[EXP-0013](experiments/EXP-0013-path-learning-and-retirement.md)在原V5事件路由/跟踪器内新增真实3/5/10/20日MFE/MAE、Baostock个股备用源和独立R_BOUNCE观察组。没有新的Runner；5个过时工作流在[根MOC](../MOC.md)用旧SHA归档后移除。左侧SHALLOW_DIP/DEEP_DIP及成熟簇自动优选机制维持不变。



## 2026-11-02：EXP-0012 已编码的主动循环

[自动资金事件路由与自迭代实验](experiments/EXP-0012-four-etf-autonomous-event-loop.md) · [四ETF事件引擎](../national_team/event_router_v5.py) · [低位浅跌/深跌双组](../national_team/left_entry_v5.py) · [每日事件工作流](../.github/workflows/national-team-event-router-v5.yml) · [每日未来收益反馈](../.github/workflows/national-team-left-outcomes-v5.yml)。优先观察尚未涨的股票，同源比较10交易日费用后相对510300收益；独立8组成熟反馈后可自动切换下一次纸面排序。全程保留真实ETF覆盖率分母的NULL与旧冻结，代码合入不等于未来股票已盈利。



## 2026-11-01 用户强调“机会优先、不要过度防御”

- [根MOC最高研究原则](../MOC.md)已写明**50%以上历史信号即可小仓位纸面试错**；禁止把追涨突破和“数据必须100%完整”当左侧机会榜单的通用门槛。[旧策略与V4过度防御专项源码审查](audits/AUD-2026-11-01-opportunity-first-overdefense.md)：A2/B右侧过滤过多、旧篮子选股全有或全无、V4虽有30只低位合格但14只仍跌股第17名才首次出现；应单独试验未涨股优先排名，旧冻结不能后改。
- 合法时间/数量/四ETF口径核验依旧保留在可成交/收益证明层；观察榜单按实际有源数据和风险标签输出，不因一条辅助技术指标未知而全体空仓。

## 2026-11-01 EXP-0011新启动：50%研究准入及左侧F1/F2源码

- 后续[前瞻收益跟踪引擎](../national_team/left_entry_outcomes.py) · [自动化](../.github/workflows/national-team-left-outcomes-v4.yml)：每工作日盘后读取首个V4合法冻结，用新日线生成F1/F2各自开盘价情景、510300同刻净超额；3/5/10/20日未到期NULL，不伪造执行。

- 用户允许**历史五日52.54%（31/59）命中即可小额纸面试错**；10/20日低于50%如实保留，不能冒充个股概率。[完整预注册](experiments/EXP-0011-fifty-percent-low-left-paper-pilot.md) · [F1/F2筛选](../national_team/left_entry_v4.py) · [OHLC采集](../scripts/run_national_team_left_entry_v4.py) · [新专用CI](https://github.com/lican1213/a-share-momentum-runner/blob/cb1e589a80b3ae704edb53bbc9a836ef120d6f97/.github/workflows/national-team-left-entry-v4.yml)。预计2026-11-02或之后实际首交易日才核实纸面成交，冻结中不提前填写盈亏；旧EXP-0007计划得到新独立实施，不重写历史实验。

# Wiki 总索引（Map of Content）

**V3最终软件/来源验收：** [同源码SHA的历史真实回放#41281158666](https://github.com/lican1213/a-share-momentum-runner/actions/runs/41281158666) · [228项全库+Wiki41页#41281158714](https://github.com/lican1213/a-share-momentum-runner/actions/runs/41281158714) · [原ETF专项#41281158654](https://github.com/lican1213/a-share-momentum-runner/actions/runs/41281158654)。源码 `16828ce8770084295a0da264c28f8964bcf65d61`；腾讯二级源补74日并留每日收盘及源哈希，详细[EXP-0010](experiments/EXP-0010-v3-four-etf-coverage-replay.md)。主比值真实分母缺失、盈利未验证。


- [首次150/150源实跑 #41283487731](https://github.com/lican1213/a-share-momentum-runner/actions/runs/41283487731)已归档[不可覆写冻结JSON](../records/national_team_left_entry/2026-11-01/41283487731-a1.json)：30个低位合格，F1预先锁600016与600019（按10/30昨收试算占用8823元），正式未来开盘成交未发生；同SHA[全库241项 #41283487764](https://github.com/lican1213/a-share-momentum-runner/actions/runs/41283487764)及[Wiki #41283487760](https://github.com/lican1213/a-share-momentum-runner/actions/runs/41283487760)通过。

## 2026-11-01 V3衔接当期十月行情（最新）
- [EXP-0010完整实际结论与失败事件](experiments/EXP-0010-v3-four-etf-coverage-replay.md) · [10月30日源回放#41280867133](https://github.com/lican1213/a-share-momentum-runner/actions/runs/41280867133) · [可核验原始结果](../records/national_team_v3/2026-11-01/41280867133-a1.json)。指数补74个交易日至10月30日后，份额代理5/10/20日方向52.5%/47.5%/41.4%；同范围纯下跌对照50.0%/47.9%/38.7%。原覆盖率日度分母仍0个真实交易日，国家队个人账户动向未知。


## 2026-11-01 V3 P0＋P1实际实现（EXP-0010）
- [EXP-0010新模型和可复算运行门槛](experiments/EXP-0010-v3-four-etf-coverage-replay.md) · [历史计算代码](../national_team/coverage_v3.py) · [回放命令](../scripts/replay_national_team_v3.py) · [对抗测试](../tests/test_national_team_coverage_v3.py) · [公开源Actions](../.github/workflows/national-team-v3-replay.yml)。
- [已完成回放run 41280606518](https://github.com/lican1213/a-share-momentum-runner/actions/runs/41280606518)：份额代理54已到期簇5/10/20日55.6%/50.0%/44.4%，同范围下跌对照52.3%/50.6%/40.2%；首次run已按run+attempt追加 `records/national_team_v3/`，不覆盖历史记录；官方同日沪深300普通/自由流通市值若尚未按[CSV契约](../data/national_team/csi300_float_mv.csv)补到位，原比值保持空，份额代理5/10/20日照常独立报告。

## 2026-11-01 原始ETF覆盖率与历史事件判断（新的最高研究优先级）
- [ADR-0006：ETF AUM／沪深300流通市值覆盖率升为主指标](decisions/ADR-0006-coverage-ratio-primary.md) · [EXP-0008：10月11日持续申购与7个下跌日逐日账本](experiments/EXP-0008-original-coverage-ratio-and-october-flow-event-ledger.md) · [EXP-0009：2021—2026实际历史初测（5日56.6%、10日49.1%）](experiments/EXP-0009-four-etf-share-proxy-60pct-historical-pilot.md)。
- **已实算是ETF份额代理的指数方向诊断，不是60%已达标的原覆盖率模型或F1/F2股票收益。** 原四ETF核心不变；沪深300十月真实普通/自由流通市值分母、历史NAV/公司行动待回填；10/30仅3/4ETF观察不能冒充完整。


## 2026-10-31 左侧低位跟随研究（计划，尚未实现）
- [EXP-0007完整计划：四ETF资金逆势承接→抗跌未涨个股→F1/F2对照](experiments/EXP-0007-flow-absorption-low-entry-plan.md) · [ADR-0005：回归用户原始四ETF主信号](decisions/ADR-0005-low-entry-research.md)。
- 保留旧A2/B追突破信号做反事实，不能回写原始G1冻结；不把全ETF净申购写成国家队账户逐股买入。新方案没有新代码、模拟成交或净超额证明。

## 2026-10-30 单一当前执行状态（优先于旧三日项目）
- [当前状态与唯一验收Gate](current-status.md) · [源码](../national_team/short_ab_engine.py) · [最新对抗测试](../tests/test_national_team_short_ab_engine.py) · [四P0真实修复](audits/AUD-2026-10-30-short-ab-execution-closure.md)
- [A2盘后首次合法冻结](../records/national_team_short_ab/freezes/A2/2026-10-30.json) · [B盘后首次合法冻结](../records/national_team_short_ab/freezes/B/2026-10-30.json)；G2/G3/G4待成熟、真实券商0笔。


[返回根MOC](../MOC.md) · [当前简报](compiled/briefing.md) · [维护协议](../KNOWLEDGE.md)

## B16真实四ETF→V2独立股票名单与前瞻收益跟踪
- [EXP-0004研究协议与结构限制](experiments/EXP-0004-four-etf-strategy-v2.md) · [正式V2选股代码](../national_team/strategy_v2.py) · [GitHub实际完整运行40719359363](https://github.com/lican1213/a-share-momentum-runner/actions/runs/40719359363)
- [固定两组V2研究股与完整排名原始证据](../records/national_team_strategy/2026-10-28/40719359363-a1-v2.json) · [第一次前瞻冻结事件](../records/national_team_events/2026-10-28/40719359363-a1-v2.json) · [专用自动化](https://github.com/lican1213/a-share-momentum-runner/blob/cb1e589a80b3ae704edb53bbc9a836ef120d6f97/.github/workflows/national-team-strategy-v2.yml)
- [20日到期覆盖修复](../national_team/live_paper_tracker.py)：保留最近60自然日中至多64个冻结事件，缓存同股票OHLC源；不再让后续两组/天把前八条尚未成熟结果挤掉。
- 研究股单尚非国家队逐股订单；相同中证权重无法用四ETF金额区分股票，只能验证资金事件择时对S1/S2是否有超额收益。

## 最新端到端资金—选股—对抗审计
- [B11/E2E实际运行与红队审计](audits/AUD-2026-10-28-e2e-release-gate.md)
- [实测四ETF资金份额及NAV](../records/national_team_etf/2026-10-28/40702172792-a1.json)
- [多运行无冲突合并7个完整交易日](../records/national_team_merged/2026-10-28/40702572594-a1.json)
- [指数权重代理的30只股票实测研究名单](../records/national_team_watch/2026-10-28/40702172792-a1.json)
- [上交所带超时官方接口](../national_team/sse_direct.py)、[深交所按代码日期JSON](../national_team/szse_json.py)、[数据冲突隔离](../national_team/record_merge.py)
- [纸面事件冻结](../national_team/paper_events.py)、[未来收益评估](../national_team/live_paper_tracker.py)、[原始数据独立重算审计](../national_team/audit_gate.py)
- 官方PCF和国家队法定主体确认、真实前瞻超额收益仍需独立检验。

## 机会优先的研究入口
- [主动选股扫描器](../national_team/opportunity_scan.py)：部分真实篮子/个股数据可形成带覆盖率和风险标签的研究排名，资金流出也追踪；只将已知错误或未来数据拒绝。
- [ADR-0004纠偏说明](decisions/ADR-0004-stock-selection-after-flow.md)：研究机会发现与交易授权分开，历史严格审计器留作复现。

## 本轮对抗审计与真实数据证据
- [AUD-2026-10-28 P0/P1系统审计与修复](audits/AUD-2026-10-28-red-team.md)
- [2026-10-28真实四ETF采集尝试账本](../records/national_team_etf/2026-10-28/40698907834-a1.json)
- [ETF份额/净值真实采集代码](../national_team/live_etf_sources.py)
- [5/10/20日股票与ETF配对收益计算](../national_team/forward_evaluation.py)

## 真正的收益策略（优先跟踪）
- [ADR-0004 ETF资金变化之后选哪些股票](decisions/ADR-0004-stock-selection-after-flow.md)
- [EXP-0003 S0直接ETF vs S1资金冲击选股 vs S2价格确认选股](experiments/EXP-0003-etf-to-stock.md)
- [股票映射源码](../national_team/stock_selection.py)（旧严格研究模块；B11另有真实市场指数权重代理名单，尚无成熟收益）

## 原始资金指标与国家队身份交叉验证
- [2026-10-27四ETF原始资金进出指标与双市值覆盖率](data/original-four-etf-indicator.md)
- [最新合并决策：ADR-0003](decisions/ADR-0003-national-team-pivot.md)
- [公式代码和单元测试](../national_team/core_flow_factors.py)（B11已与真实ETF份额和NAV结合运行）

## 当前最高优先级——国家队资金行为
- [ADR-0003 主线重定向](decisions/ADR-0003-national-team-pivot.md)
- [国家队官方份额与持有人MVP](https://github.com/lican1213/a-share-momentum-runner/issues/3)
- 旧动量实验详见EXP-0001与EXP-0002，作为历史基准存档，不继续主导开发。

## 项目知识
- [研究现状](overview.md)
- [模型版本登记](models/registry.md)
- [数据与回测口径](data/contracts.md)
- [来源目录](sources/catalog.md)
- [未解决的问题](open-questions.md)

## 为什么这么做（决策）
- [ADR-0001 不开放交易指令](decisions/ADR-0001-no-trade.md)
- [ADR-0002 原始证据优先，失败关闭](decisions/ADR-0002-evidence.md)

## 试了什么（实验）
- [EXP-0001 基线结果与出场机制](experiments/EXP-0001-baseline.md)
- [EXP-0002 H01市场趋势门槛](experiments/EXP-0002-regime.md)

## 哪里错过（故障）
- [INC-0001 权限与行情、回撤索引错误](incidents/INC-0001-bootstrapping.md)
- [CTR-0001 错误诊断和矛盾结论的证据](contradictions/CTR-0001.md)

## 何时做的（时间索引）
- [Wiki维护日志](log.md)
- [Actions运行账本索引](indices/runs.md)
- [Git提交时间线](indices/commits.md)

## Agent如何继续
- [操作与交接](operations/handoff.md)
- [实验页模板](templates/experiment.md)
- [决策页模板](templates/decision.md)
