---
id: MODEL-REGISTRY
type: model-registry
status: maintained
updated: 2026-12-13
---

## 2026-12-13　[EXP-0020 追涨退出对照](../experiments/EXP-0020-momentum-exits.md)

独立离线实验，沿用 EXP-0019 开盘约束，仅比较 EXP-0017 追涨组退出方式。

## 2026-12-12　[EXP-0019 开盘可用仓位复核](../experiments/EXP-0019-opening-capacity.md)

V5 连续账户新开盘决定采用 OVERNIGHT_CAPACITY_BEFORE_EXITS_V1，旧决定保留原状。固定交易的成本对照不参与路由。

## 2026-11-25：EXP-0018 择时/选股分离研究（候选分支，未替换生产）

- [实验协议与逐笔经济归因](../experiments/EXP-0018-timing-alpha-validation.md)：11/24市场日24笔平仓费后净-541.52元，价格毛-163.88元、费用/滑点/舍入差额377.64元；新版EXP-0017的12笔净-575.09元，旧V5的12笔净+33.57元，均为描述性而非版本因果。基线 main `69f2b2d1fd0cf9cbeb7b129d916d7b56804279fb`，只读归因代码 `d2ae0c05c23a91c5a28cc154019281c5b99b4d31`；Python及同SHA CI待执行核验。先验证数据、ETF择时及个股独立Alpha，再决定是否引入新影子账户；现有策略、频率、历史原件及无券商订单约束不变。所有经济效果验收门保持OPEN。


## 2026-11-17：EXP-0017 早期试仓与主动追涨（候选实现，待CI/生产验证）
- 参见 [EXP-0017](../experiments/EXP-0017-early-flow-momentum.md)。早期50亿元单日四ETF代理独立纸面试仓；R_BOUNCE主动追涨不设3%上限；新增EARLY_ENTRY账本保留前三组历史。09:15前合法冻结可研究当日开盘。原四ETF、cron、三时段、T+1/T+2及历史不改。新旧R收益分版本，阶段二/三依据新成熟样本，不把代码合入当作验收。


## 2026-11-03 EXP-0016：时效修复（不变更任何交易策略）

- 基线主SHA `f684891dde19672e2cff27b18a76ce0efb4a696c`；只改V3→V5路由→V5三模拟账户的工作流依赖和实际启动延迟日志。[协议](../experiments/EXP-0016-scheduling-timeliness.md)，核心四ETF因子、EXP-0012选股、EXP-0014真实现金三臂模拟、EXP-0015政策解释层和历史`records/`全不变。目标是减少上游完成到下一步的等待，不将GitHub schedule 10小时错峰包装成准时。生产触发/新实跑后需填Actions run ID和时差。

- **合并后实跑：** **合并后真实验收（2026-11-03，北京时间09:21—09:23）：** [主分支合并SHA b926992](https://github.com/lican1213/a-share-momentum-runner/commit/b926992fe124918670db3757a75470265c6c2b2c)；[PR #8 全库CI #41558977738](https://github.com/lican1213/a-share-momentum-runner/actions/runs/41558977738)及[main全库CI #41559156956](https://github.com/lican1213/a-share-momentum-runner/actions/runs/41559156956)成功，**282 passed + Wiki链接校验PASS**。[V3 #41559156926](https://github.com/lican1213/a-share-momentum-runner/actions/runs/41559156926) 于UTC01:21:49完成后，[V5 #41559251512](https://github.com/lican1213/a-share-momentum-runner/actions/runs/41559251512) 于01:21:52被`workflow_run`实际触发（**3秒**）；该V5在UTC01:22:23完成后，[模拟盘 #41559316107](https://github.com/lican1213/a-share-momentum-runner/actions/runs/41559316107)于01:22:26触发（**3秒**）且两者均SUCCESS。新路由[原件](../../records/national_team_router/2026-11-03/41559251512-a1.json)为`ALREADY_FROZEN_FOR_SESSION`，没有重冻；[新模拟账户原件](../../records/national_team_paper_accounts_v5/2026-11-03/41559316107-a1.json)仍为各30,000元现金、0持仓、0平仓、0券商单。**完成触发链已实际证实；GitHub下个正常工作日晚间定时是否准时尚未证实。**

## 2026-11-02 EXP-0015：官方政策事件证据层（非第4个纸面账户）

- **基线树SHA** d5ef599acb9d9f726b308564e9a1474286c524c9。借AIHOT官方源分级/事件去重思路，用[一份无LLM Python政策Overlay](../../national_team/policy_overlay.py)、[采集器](../../scripts/collect_national_team_policy.py)和[原V5事件路由](../../national_team/event_router_v5.py)记录政策首次可得时点、7日稳市/宽松政策与ETF逆势申购共振。固定四ETF覆盖率优先、份额代理及V5本来准入照旧；无新Runner，现有三组EXP-0014纸面现金/持仓/出场逻辑全部保持，未来以不可覆盖的政策快照对应run和独立成熟净超额测增益。具体[EXP-0015](../experiments/EXP-0015-policy-etf-resonance.md)；**落地源码** f26b231890d428c76bbd1be794070fdd274868d2：[策略真实路由#41462220387](https://github.com/lican1213/a-share-momentum-runner/actions/runs/41462220387)、[政策源记录](../../records/national_team_policy/2026-11-02/41462220387-a1.json)、[事件归档](../../records/national_team_router/2026-11-02/41462220387-a1.json)；央行RSS6条、国务院30条成功，证监会本次限时失败但在[先前同源run#41460990262](https://github.com/lican1213/a-share-momentum-runner/actions/runs/41460990262)实取20条。当前政策命中0，事件资金日10/30已冻结，无新增模拟单；代码软件全库CI [275通过#41460796515](https://github.com/lican1213/a-share-momentum-runner/actions/runs/41460796515)，PBC首次观察回归[276通过#41461424475](https://github.com/lican1213/a-share-momentum-runner/actions/runs/41461424475)。



## 2026-11-02 EXP-0014：V5现金账户执行情景（不改选股）

- **基线** `94dc8b77131c08c1465a30f3ffd5e774197e8b94`，原只有V5观察名单和路径收益，旧A2/B定时关闭留下模拟资金空白。新增[一个可复核纸面账本](../../national_team/paper_account_v5.py)、[EXP-0014规则](../experiments/EXP-0014-v5-paper-account.md)，将V5已冻结三组信号、下一交易日真实OHLC、T+1后止盈止损、T+2收盘代理与510300同日ETF对照写入连续不可覆盖记录。资金事件、左侧优选门槛及右侧影子仍保持原设计，真正券商指令始终为零。未来实际业务运行需记录对应SHA和快照才能称已生成模拟成交。
- **首次真实GHA** `2fe04152383d2d488c66055b7f313a47775a315d`：[工作流#41421490570](https://github.com/lican1213/a-share-momentum-runner/actions/runs/41421490570)与[三账户快照](../../records/national_team_paper_accounts_v5/2026-11-02/41421490570-a1.json)成功，空事件时各现金30,000、0持仓；[全量267测试#41421490651](https://github.com/lican1213/a-share-momentum-runner/actions/runs/41421490651)通过。尚无有效前瞻入场样本。

## 2026-11-02 EXP-0013：来源恢复与路径收益扩展

- **改造基线** `cb1e589a80b3ae704edb53bbc9a836ef120d6f97`，具体冻结规则见[EXP-0013](../experiments/EXP-0013-path-learning-and-retirement.md)。新增R_BOUNCE独立右侧影子、3/5/10/20交易日MFE/MAE和Baostock缺源批量恢复；原SHALLOW/DEEP双组及8个独立成熟簇的自动选优不改，旧source SHA/records不改写。
- 5个退役工作流通过[根MOC](../../MOC.md)旧SHA链接可复现；A2/B与EXP-0011只保留至既有纸面成熟后验，ETF新事件统一由V5路由。新测试结果/真实未来收益须待相同源码SHA的Actions和前瞻不可覆盖记录确认。



## 2026-11-02 EXP-0012：自迭代四ETF事件路由＋左侧双排序

- **实施前主分支：** `89f03ee9341458e244b0895ca6247cf7d2ba17cc`。[独立EXP-0012协议](../experiments/EXP-0012-four-etf-autonomous-event-loop.md)登记SHALLOW_DIP/DEEP_DIP并行纸面、同刻S0、每事件唯一、≥8个10日独立成熟配对且深跌组多0.2个百分点净超额时自动切换。使用动态四ETF实源和日期匹配的150股来源，旧EXP-0011不重复自动冻结。
- [事件路由](../../national_team/event_router_v5.py) · [左侧选股](../../national_team/left_entry_v5.py) · [追踪](../../scripts/track_national_team_left_entry_v5.py) · [自动调度](../../.github/workflows/national-team-event-router-v5.yml)。新模型源码SHA、真实Actions、10日成熟收益均以后续记录为准；研究无券商成交授权。



## 2026-11-01 EXP-0011（V4，50%小仓位左侧纸面准入）

- 新增[EXP-0011前瞻观察引擎](../../national_team/left_entry_outcomes.py)、[自动日线获取](../../scripts/track_national_team_left_entry_v4.py)、[工作日Actions](../../.github/workflows/national-team-left-outcomes-v4.yml)：首次开盘模拟仅在获取对应日期后产生、两个独立账户、同日同成本510300对照、未到期NULL。此代码新增不等于已取得未来真实市场价格；后续审核以不可覆写新run为准。

- 基线16828ce8770084295a0da264c28f8964bcf65d61（V3真实源复盘31/59=52.54%五日上涨），实施前主分支48ab8afc470d068583398770dc74b9718df85412。新 [EXP-0011协议](../experiments/EXP-0011-fifty-percent-low-left-paper-pilot.md)、[独立V4纯选股](../../national_team/left_entry_v4.py)、[OHLC采集](../../scripts/run_national_team_left_entry_v4.py)和[CI](https://github.com/lican1213/a-share-momentum-runner/blob/cb1e589a80b3ae704edb53bbc9a836ef120d6f97/.github/workflows/national-team-left-entry-v4.yml)。研究政策将5日历史份额代理≥50%作为**小额纸面候选准入**，不准将52.54%写成F1个股赚钱概率；主覆盖率分母缺失仍为NULL。
- 首仓最多2只、单只昨收试算≤5000、总≤10000、两个独立F1/F2各30000研究账户；真实后验开盘前所有候选 fill=NULL、持股0、净收益NULL，需前瞻单独验证。旧A2/B冻结文件不可改。运行SHA、record路径及CI需自动化实际完成后在本页追记。

# 模型及执行器版本登记（唯一有效升级台账）

- **同源码SHA实际跑通** `1027c6087316153fb8769521d7213a556e74f50d`：[V4首轮150股真实OHLC #41283487731](https://github.com/lican1213/a-share-momentum-runner/actions/runs/41283487731)成功，[不可覆写冻结](../../records/national_team_left_entry/2026-11-01/41283487731-a1.json)30只合格、F1昨收价锁定600016和600019、共8823元试算；[全库241项 #41283487764](https://github.com/lican1213/a-share-momentum-runner/actions/runs/41283487764)与[Wiki #41283487760](https://github.com/lican1213/a-share-momentum-runner/actions/runs/41283487760)绿。下次开盘前持股0、净收益NULL。

**2026-11-01 V3工程最终已验（最新）：** `EXP-0010 + GitSHA 16828ce8770084295a0da264c28f8964bcf65d61 + [源回放41281158666](https://github.com/lican1213/a-share-momentum-runner/actions/runs/41281158666)`。东财行情断连自动重试并切腾讯K线，10个历史重叠日一致、追加74个交易日源级价格及SHA256；校验14日行情新鲜度；相应[全库228 passed+Wiki41页 41281158714](https://github.com/lican1213/a-share-momentum-runner/actions/runs/41281158714)、[ETF专项41281158654](https://github.com/lican1213/a-share-momentum-runner/actions/runs/41281158654)均成功。研究结论份额代理5/10/20日52.54/47.46/41.38%，原主比值尚无真实指数流通市值分母、收入不被证明；旧A2/B原始冻结不变。


**2026-11-01 最新V3代码/run（EXP-0010，非A2/B变更）：** 东财沪深300历史CSV后续74交易日的原样增量K线，经10个重叠日期收盘核对后，与四ETF历史份额/NAV构成2021—2026-10-30历史范围；[实际成功run 41280867133](https://github.com/lican1213/a-share-momentum-runner/actions/runs/41280867133)，源码SHA`9d23a12a8c3110fce52db8cf8b87b905a4b11fb9`，[完整记录](../../records/national_team_v3/2026-11-01/41280867133-a1.json)。60去重簇中已成熟5日31/59、10日28/59、20日24/58；真实日度指数普通流通市值还缺，原覆盖率可算0日。后续对直播源的专项单测变化须按最新Git SHA查CI；整个实验仍为回溯研究，旧冻结不改。


**2026-11-01 新V3研究层（EXP-0010，不代替执行层）：** [预注册协议](../experiments/EXP-0010-v3-four-etf-coverage-replay.md)及[源码](../../national_team/coverage_v3.py)把固定四ETF市值/CSI300**真实普通流通市值**恢复为主因子；自由流通另列，净份额×NAV辅助；历史下跌事件独立去重、T+2收盘后5/10/20日、Wilson、逐年、市场纯下跌对照。已取得[实际回放run 41280606518](https://github.com/lican1213/a-share-momentum-runner/actions/runs/41280606518)，代码SHA`c6527b07469b74a0b24ff6b8e587341e1f393323`、[原始结果JSON](../../records/national_team_v3/2026-11-01/41280606518-a1.json)留证：份额代理5/10/20日30/54、27/54、24/54，原市值覆盖率0个可算日，纯软件/源回放不等于交易净超额。基线为`d28971a027751ba8c9eb13cbcb07010e0f8e911a`。无历史真实市值分母时原覆盖率为NULL、不能以份额代理冒名；不能以软件G0证明60%收益。旧2026-10-30冻结不变。

**2026-10-30第二轮执行版本：** [AUD-R2](../audits/AUD-2026-10-30-round2-independent-redteam.md)与[PR #5](https://github.com/lican1213/a-share-momentum-runner/pull/5)修改短线`short_ab_engine.py`的真实前瞻判定、事件/臂唯一性、分钟时钟，及独立V2`forward_evaluation.py`的未知收益口径；**不改变候选规则/成交成本/ATR参数**。旧10月30日正式冻结的来源SHA仍为`40640bb97e4b`，修复后引擎必须用新的源码SHA与它配对，不能把历史冻结更新为新版本。新回归的实际run ID和结论以[审计页](../audits/AUD-2026-10-30-round2-independent-redteam.md)后续记录为准。

**现行执行层（2026-10-30）：** [EXP-0005-A2](../experiments/EXP-0005-A2-prospective-freeze-recovery.md)与[EXP-0006-B](../experiments/EXP-0006-national-team-aggressive-paper-ab.md)已在真实Actions`41044087760 / 41044087791`取得首次盘后完整冻结，冻结引擎SHA`40640bb97e4b`且不可回写。后续修复版引擎参见[当前状态页](../current-status.md)与[short_ab_engine.py](../../national_team/short_ab_engine.py)；将“数据异常尝试/合法空仓/有效臂或完整冻结”区分，并增加严格分钟、T+1/2收盘检查、跨事件现金/持仓持久化。冻结SHA与后来复算的执行引擎SHA不得混为一个版本；新CI必须匹配最新代码。G2/G3/G4尚未通过，不能说策略获利。

**版本必须定义为 Git commit SHA + 实验ID + 运行记录ID。** Git提交时间线由 [commits.md](../indices/commits.md) 生成；本页归纳语义版本，不以“v2表现更好”替代实跑证据。

| 逻辑阶段 | 代表提交 | 主要变化 | 可核验运行 / 状态 |
| --- | --- | --- | --- |
| B16 固定四ETF V2独立选股（EXP-0004） | [d13723f](https://github.com/lican1213/a-share-momentum-runner/commit/d13723f4cf9ce34d60c45dbeb7dc2e429b978b3e) · [源码](../../national_team/strategy_v2.py) · [实验协议](../experiments/EXP-0004-four-etf-strategy-v2.md) | 真实四ETF净流量触发；S1全样本资金敞口/ADV20前五；S2从整个150股中相对强度0%—10%独立前五；首次公开时间冻结；后续5/10/20日与ETF S0比较 | [run 40719359363](https://github.com/lican1213/a-share-momentum-runner/actions/runs/40719359363)18项测试与真实源重放成功，[策略JSON](../../records/national_team_strategy/2026-10-28/40719359363-a1-v2.json)，[冻结事件](../../records/national_team_events/2026-10-28/40719359363-a1-v2.json)；尚无已到期净超额收益 |
| B0 初始化 | [8f41d850](https://github.com/lican1213/a-share-momentum-runner/commit/8f41d850e3ce) | 原始三日突破策略与日线回放，T+1、T+3、手续费代理 | 尚未成熟，历史初版失败见 [INC-0001](../incidents/INC-0001-bootstrapping.md) |
| B1 数据连接 | [ab6ce8a3](https://github.com/lican1213/a-share-momentum-runner/commit/ab6ce8a3d1ba) | 新浪备用交易日历/数据源、固定观察池；BaoStock后续追加 | 不能据此声称全市场检验 |
| B2 计算修复 | [7234c871](https://github.com/lican1213/a-share-momentum-runner/commit/7234c871b03c) | QuantStats `DatetimeIndex` 回撤修复 | [成功运行40681563446](https://github.com/lican1213/a-share-momentum-runner/actions/runs/40681563446) |
| B3 禁止实盘信号 | [6a377585](https://github.com/lican1213/a-share-momentum-runner/commit/6a37758538a8) | 将 `research_candidates` 与 `signals=[]` 分离，明确只做研究 | [ADR-0001](../decisions/ADR-0001-no-trade.md) |
| B4 回测边界及账本 | [11ed96a3](https://github.com/lican1213/a-share-momentum-runner/commit/11ed96a3a144), [958d142b](https://github.com/lican1213/a-share-momentum-runner/commit/958d142b4e32), [cfc8c4c6](https://github.com/lican1213/a-share-momentum-runner/commit/cfc8c4c645d9) | 限价涨跌停代理、不可成交审查、Horizon分割、逐笔JSON和哈希、Git留档 | [运行40683070796](../../records/2026-10-28/close/40683070796-a1.json) |
| B5 退出归因 / 市场条件 | [3ab42308](https://github.com/lican1213/a-share-momentum-runner/commit/3ab4230818bc) | 退出诊断、H01双指数MA条件、16项测试 | [运行40685553957](../../records/2026-10-28/close/40685553957-a1.json)；H01通过组仍亏损 |
| B6 LLM Wiki 知识治理 | [MOC commit 6ea4826a](https://github.com/lican1213/a-share-momentum-runner/commit/6ea4826a6ae2)、[自动同步CI commit ea6039b8](https://github.com/lican1213/a-share-momentum-runner/commit/ea6039b8b75a) | Agent多端入口、模型/实验/决策/事故Wiki、运行和提交索引自动更新，**不改变交易策略** | [Wiki验证40688051721](https://github.com/lican1213/a-share-momentum-runner/actions/runs/40688051721)19页/无断链；[全量运行40687425222](https://github.com/lican1213/a-share-momentum-runner/actions/runs/40687425222)20项单测且自动索引13条记录已通过 |
| B7 原四ETF指标恢复与国家队交叉验证 | [原始指标合同](../data/original-four-etf-indicator.md) · [Python指标实现](../../national_team/core_flow_factors.py) | 恢复ETF_AUM、普通/自由流通覆盖率、日/5日申赎；区分原四只与扩展篮子 | 该阶段仅公式/合成测试；真实四ETF已在后续B11获得完整历史份额与NAV，不能将旧状态读成当前状态 |
| B8 资金→股票研究框架 | [stock_selection.py](../../national_team/stock_selection.py) · [EXP-0003](../experiments/EXP-0003-etf-to-stock.md) | 核心ETF净申购→当时权重/PCF→股票潜在资金敞口/ADV20与相对强度；S0 ETF基准 vs S1/S2股票观察 | [CI 40693488577](https://github.com/lican1213/a-share-momentum-runner/actions/runs/40693488577)：16项**合成数据**测试通过；真实收益未验证、无授权买入 |
| B9 机会优先选股扫描 | [opportunity_scan.py](../../national_team/opportunity_scan.py) · [ADR-0004](../decisions/ADR-0004-stock-selection-after-flow.md) | 部分可追溯篮子/股票数据排名、资金净赎回风险、任意低流动性与IPO阈值改风险标签，交易执行另外审计 | [CI 40697156501](https://github.com/lican1213/a-share-momentum-runner/actions/runs/40697156501)：26项**合成数据**单元测试通过，尚无真实资金/PCF选股收益证据 |
| B10 对抗式审计/真实ETF采集 | [完整审计AUD](../audits/AUD-2026-10-28-red-team.md) · [数据采集](../../national_team/live_etf_sources.py) · [前瞻评价](../../national_team/forward_evaluation.py) | 纠正沪深份额单位、ETF净流入与个股资金方向混排、缺PCF覆盖、公开时间与收盘回测、分拆未核验；真实获取三沪ETF份额+NAV、159919未标日快照 | 实际[run 40698907834](../../records/national_team_etf/2026-10-28/40698907834-a1.json)是当时的**部分数据**；四ETF份额完整问题在后续B11解决，但PCF/OOS盈利仍未解决 |
| B11 四ETF资金+成分股真实研究与红队验收 | [E2E审计报告](../audits/AUD-2026-10-28-e2e-release-gate.md) · [跨运行资金合并](../../national_team/record_merge.py) · [对抗式审计门槛](../../national_team/audit_gate.py) · [纸面事件冻结](../../national_team/paper_events.py) | 深交所独立日期JSON、四ETF份额/NAV跨运行合并、真实中证300权重与30只股票ADV20、S1/S2冻结、5/10/20日未来纸面评价，扩展至150只的生产测试 | [实际4ETF+30股run 40702172792](https://github.com/lican1213/a-share-momentum-runner/actions/runs/40702172792)，[多源合并run 40702572594](https://github.com/lican1213/a-share-momentum-runner/actions/runs/40702572594)，[74项单测及真实账本审计run 40704384352](https://github.com/lican1213/a-share-momentum-runner/actions/runs/40704384352)；最新完整流水线仍需对应Actions成功记录，PCF和独立净超额收益未证明 |
| B12 独立实证覆盖与双时点纠错 | [run 40706300084](https://github.com/lican1213/a-share-momentum-runner/actions/runs/40706300084) · [B12 E2E审计](../audits/AUD-2026-10-28-e2e-release-gate.md) · [时点修复](../../national_team/event_pipeline.py) | 真实股票扫描150只权重覆盖约83.02%，S1/S2两条冻结纸面观察，最新3ETF与前一完整4ETF因子分日保留，红队能抓出两者混用 | [实际生产旧版40706300084](https://github.com/lican1213/a-share-momentum-runner/actions/runs/40706300084)独立审计**部分资金来源通过**；[修复回归CI 40707718330](https://github.com/lican1213/a-share-momentum-runner/actions/runs/40707718330) **81项通过**；修复后综合生产需另按最新SHA验收，前瞻收益未成熟 |

## 当前研究标识
- **现行研究程序**：`national_team/` 下的官方ETF数据、资金合并、指数权重代理、股票观察排名、事件冻结、纸面收益评价和独立审计；`strategy.py` 的三日技术突破只是历史支线，不是当前国家队策略。
- **执行器标签**：`runner.py` 当前可能仍报告 `daily-bar research runner v0.1`；该文本不能替代 GitSHA，也不意味着整个仓库停留在最初版本。
- **可执行交易开关**：始终 **OFF / `RESEARCH_ONLY_NOT_TRADE_AUTHORIZED`**。
- **现行研究主线**：[国家队四ETF资金指标](../data/original-four-etf-indicator.md)、[EXP-0003股票映射](../experiments/EXP-0003-etf-to-stock.md)、[E2E审计](../audits/AUD-2026-10-28-e2e-release-gate.md)。EXP-0001/0002为已停止优化的旧技术追涨支线。

## 每次升级必须补全
`version_id`、`parent_sha`、`commit_sha`、`experiment_id`、`decision_id`、规则/数据具体差异、训练范围与不可再用作盲测的历史范围、定量评价指标、CI运行ID、逐笔证据、风险门槛、回滚策略、已观察结果及未完成项。

成功修BUG是**计算正确性提升**；亏损率改善要另有独立交易绩效证据。任何Agent不准把二者混写。
