## 2026-12-13　[EXP-0020 追涨退出对照](wiki/experiments/EXP-0020-momentum-exits.md)

7 笔相同入场的历史回放，四组均未胜过等额 510300。保留原账户与规则。

## 2026-12-12　[EXP-0019 开盘可用仓位复核](wiki/experiments/EXP-0019-opening-capacity.md)

旧模拟盘可能提前使用当日卖出名额。先查开盘顺序，再看净额。固定归档 49 笔重排为 41 笔，生产新市场日待验。

## 2026-11-30：V5报告完整性前置门（软件及生产读回PASS，通知验收OPEN）

- **G0/G1 PASS（11/30 12:25）**：[PR34](https://github.com/lican1213/a-share-momentum-runner/pull/34) 最终head `ab31ef5acb10297995caf8062b1eff1930dc2cc6`，[全库CI 46353011779](https://github.com/lican1213/a-share-momentum-runner/actions/runs/46353011779) 实际399 PASS、52页Wiki PASS；squash main `f65c6d97c1958c0e96cbc80be60cfccc8c4f33d2`，[生产Wiki 46353144605](https://github.com/lican1213/a-share-momentum-runner/actions/runs/46353144605) SUCCESS，887条源记录、NATIONAL_TEAM_WIKI_INDEX_PERSISTED。两份main派生视图读回均先显示MATCHED_SNAPSHOT再输出原四组金额，账户/反馈同run46348747947；仍为37入场、30平仓、7持仓；11/27四ETF代理93.195495亿元，无历史交易改写。
- **G2部分PASS / 通知门OPEN（11/30 12:26）**：原三时段condition_watch仍启用、计划08:30/12:30/17:30；任务prompt只追加同批完整性输出门。自然12:30计划run `08ff7948-5db0-8323-98eb-7388da9f642b` 实际12:25:21启动、12:26:02完成并生成A类资金报告，引用真实11:37补源/11:43账户和93.20亿元，明确不将重复归档计作新增成交。平台delivery_status=unknown；上一份实际送达基线未确认，未观察后续相同事件抑制或两次读取失败后的自然恢复，不宣称已送达/跨时段去重通过。保持原频率和权限，无人工测试推送。G3经济性另验。


- PR33生产读回：官方份额备用源 [run46348104141](records/national_team_etf/2026-11-30/46348104141-a1.json) 补齐11/27的159919，四ETF [merged](records/national_team_merged/2026-11-30/46348104141-a1.json) 净份额×NAV代理93.195495亿元；发行人NAV/公司行动及真实主体身份仍待核验。11/30 07:07与11:43 [V5新账本](records/national_team_paper_accounts_v5/2026-11-30/46348747947-a1.json) 四账户内容一致，37入场/30平仓/7持仓，不以新run或哈希重复计数。 [后续路由](records/national_team_router/2026-11-30/46348690319-a1.json) 已消费07:07反馈。PR33同head [387项CI](https://github.com/lican1213/a-share-momentum-runner/actions/runs/46347960509) 与合并后 [日报重建](https://github.com/lican1213/a-share-momentum-runner/actions/runs/46348104064) 已通过。
- 缺陷：原Wiki先渲染汇总、成交计数、冻结执行结论再校验哈希，坏账本即使显示NOT_VERIFIED仍可泄漏伪造利润。遵循Ponytail复用原四账户/同run/原文哈希/摘要/决策ID门，将其置于所有账本派生输出之前；同run还须同attempt，缺反馈/异步/缺组/非法ID一律不显示账户金额或执行结论。资金独立来源仍可显示，保留错误状态和证据链接，旧原件不改。同步两份派生视图，不改变资金门、入退场、仓位、频率、权限及历史。
- [对抗测试](tests/test_wiki_national_team_sync.py) 使用真实归档的临时副本，伪造利润/现金/权益/计数/持仓/决策、无反馈、错attempt、缺账户但重签哈希、摘要冲突但重签、重复决策但重签、非法ID类型；两个视图都禁止泄漏任何账户数字、成交断言，独立资金仍显示，原始测试文件内容不被改写。现有合法冻结测试使用完整配对签名，不降低断言。
- 验收：同head全库CI、合并后真实Wiki生成与账户反馈读回单独核验；自然08:30/12:30/17:30调度、通知去重和送达由任务运行记录及实际用户可见交付判断，不能用手工读回代替。若未观察到送达保持OPEN；不增加测试推送，不更改调度、权限或历史账本。策略经济性单独OPEN。

## 2026-11-30：当前日报读回断链与159919部分历史兜底（待验收修复）

- 实证：11/30 07:07 [V5账户](records/national_team_paper_accounts_v5/2026-11-30/46321493126-a1.json)与[同run反馈](records/national_team_left_outcomes_v5/2026-11-30/46321493126-a1.json)均存在；市场日11/27，37笔累计入场、30平仓、7持仓。11/30早间报告未读回；任务仍启用、08:30/12:30/17:30不变。原 `national_team_daily.md` 停在11/02，legacy compiler要求已退役V1/V2同run伴随记录，这是可复现的日报源陈旧问题；不能断言它是早间连接器未读回的唯一原因。
- 最小修复：复用 [现有Wiki生成器](scripts/national_team_wiki.py) 输出同源V5当前日报，旧 [日报编译器](national_team/daily_report.py) 在V5上线后不再覆盖或阻断新视图；保留全部旧records。带明确资金日期、3/4与完整研究代理、当前持仓/平仓ID、同run哈希校验、路由及政策状态。当前日报不是已发送通知回执；Agent按上次可证实发送事件去重，未读回不等于无更新。参考 [Alertmanager](https://github.com/prometheus/alertmanager) 事件身份/去重及 [Ponytail](https://github.com/DietrichGebert/ponytail/blob/main/skills/ponytail/SKILL.md) 最小完整改动，无新cron、依赖或通知服务。
- [11/28采集](records/national_team_etf/2026-11-28/46048270294-a1.json)：SZSE_DAILY ConnectionReset，原有dated JSON仅到11/26；11/27缺159919，3只沪市ETF实际净份额×NAV代理82.93亿元，不冒充4/4。源码另有非空但陈旧历史不触发dated fallback的缺口；仅复用原官方fallback在最新两个实际沪市有份额日缺159919时触发，保留原primary数据、记录冲突和实际首次捕获时间；不造日期/净值/份额，不能保证上游数据已发布。 [源代码](national_team/live_etf_sources.py)、[反例测试](tests/test_national_team_exchange_sources.py)、[日报回归](tests/test_wiki_national_team_sync.py)。
- [旧研究失败run45736421959](https://github.com/lican1213/a-share-momentum-runner/actions/runs/45736421959) 为test_prefix_and_future_spike将未来收益字段混入决策等式，PR31最终head [run45736547378](https://github.com/lican1213/a-share-momentum-runner/actions/runs/45736547378) 已成功，当前测试分离未来收益与决策字段；不重新修旧问题。资金择时经济性仍未验证，保留原四组、阈值、历史、调度和无交易授权。新PR同SHA CI、合并后当前日报/真实官方数据读回及自然三时段交付仍须分门验收。

## 2026-11-26：EXP-0018 资金识别与可交易时点（优先于选股）

- 用户投资假设为“跟随国家队相关资金承接、撤退前离场”，非选股政策竞赛。已查看历史5日方向31/59=52.54%、最新26笔V5平仓12笔盈利、ETF择时4窗均负；不能认定高胜率。三问：更早信息是否提高费后收益、是否避损、错误提前进退是否增加。主体身份低频官方披露与高频申赎代理分开，不把基金总份额归因于汇金。
- [资金时点对照](scripts/research_funding_clock_edge.py)：复用原核心份额/NAV归档、真实时点和公开版本，固定四ETF同一资金日，以正/负净流且至少3只同方向作为唯一探索性状态（非原生产阈值），其余mixed；分别最早可用开盘、最多2交易日迟到；最新修订缺失/异常不使用旧值。每个来源T+1/T+2费后固定预算路径（非连续账户，重叠不计独立簇），同日两源状态一致仅作事后诊断；同终点买入时点差、每100份退出时点差、1x/2x成本，禁止同日收盘买卖及未来修订。未成熟NULL、不称跨源独立、不开新订单。
- [对抗测试](tests/test_funding_clock_edge.py)：晚于/等于开盘、坏修订、方向不一致、提前买卖可能获益亦可能受损、截断未来不改决策。借鉴此前QuantPilot、Alphalens、Ponytail最小改动；没有新增策略/依赖/账户/cron/通知/历史修改。
- 第二阶段首要：同源逐基金官方份额、NAV/公司行动、首次可见时点，前瞻冻结原三时段的实际信号及延迟，区分确认与代理；再对照低频主体证据、盘中价格/成交/折溢价仅作预警特征，不当作真实申赎，独立检验提前量、误报与费后收益。第三阶段只在独立样本净增量、绝对收益与回撤、成本压力均有支持时考虑影子连续执行；实际盘口可成交性、停牌/涨跌停、资金预算与实盘授权另验。不扩大选股直到资金择时本身过门。

## 2026-11-26：EXP-0018 阶段二配对事件消融（候选研究，未改变生产）

- 三问：S3对S2净收益、最大回撤、错误撤退/错误保留；S4重入相对空仓的扣费收益及误重入。先冻结定义，再读取探索性结果。复用[原PIT回放](scripts/research_national_team_timing.py)、[公开版本](scripts/research_shadow_pit_history.py)、交易日历和ETF实际纸面费用函数；仅为研究脚本增加1倍/2倍成本压力，不改任何交易账户、规则、频率、阈值或历史。
- [消融脚本](scripts/research_cross_index_exits.py)：S0持续持有/S1择时T+2/S2四ETF赎回退出保持原定义；S3在原退出时点仅当同一资金日、当时最新已发布且有效的固定23/34/35口径中非核心ETF净流入>0时研究性否决退出（资金轮动假设），缺失/异常/晚到回退S2。三口径分别报告，不拼接、不挑赢家。S4是条件配对事件研究而非新连续账户：真实S3提前退出后两交易日内，最新可得的新资金日核心净流入且非核心净流入，两项信息至少一项在退出后到达；下一可交易开盘按固定3万元研究预算买入，T+2收盘与同窗现金比较；另设机械次日开盘重入、同T+2持有、剩余时间空仓的对照，所有退出事件固定后续4交易日观察窗且不可重叠，不按是否重入筛样。无成熟价格则pending，不回填。另列全部退出候选的开盘到第1/3日收盘路径，即使无持仓也只作描述性事件研究，绝不计为成交或增量收益。真实开盘成交量/涨跌停及公司行动未独立核验；所有历史样本截至11/26均探索。
- [对抗测试](tests/test_cross_index_exits.py)：基准账户不污染、正确/错误退出和重入、缺失/迟到/坏修订、prefix invariance、future-spike、双倍费用、未成熟结果NULL。参考 [QuantPilot测试](https://github.com/Viandanze/QuantPilot/blob/main/tests/test_engine.py) 次开盘/T+1/现金与冷却、[Alphalens事件研究](https://github.com/quantopian/alphalens/blob/master/alphalens/performance.py)、[VectorBT组合测试](https://github.com/polakowo/vectorbt/blob/master/tests/test_portfolio.py)、[LEAN成交模型](https://github.com/QuantConnect/Lean/blob/master/Common/Orders/Fills/FillModel.cs)、[PurgedCV](https://github.com/eslazarev/purged-cross-validation) 时间窗隔离；Ponytail不引入依赖或新回测引擎。
- PR30生产读回：[run45727685600](records/national_team_shadow_basket/2026-11-26/45727685600-a1.json) 实际08:18:34成功35/35、11/25市场日、API resolve HTTP403后固定SHA备用成功、净流量逐项舍入454.9亿元（源报告454.6）；首次失败保留。该证据仅第三方公开代理，官方逐基金真实披露仍OPEN。
- 阶段二后续：固定23为历史探索主口径，34/35作为覆盖和延迟对照；前瞻开始须晚于研究冻结日且通过官方源核验，训练/验证间隔至少20交易日（沿用EXP-0018最大标签窗）；用独立事件簇而非ETF数或每日观测计样本。预先设计经济最小效应和样本量；未成熟事件/缺源/无行为差异不得计为成功。未来样本独立验证净增量、回撤、误退出损失、错失反弹与重入成本，报告双倍摩擦及去除单簇敏感性。阶段三仅当这些门通过再接现有连续影子账本并比较个股Alpha/复现外部策略；不扩大未证实策略。

## 2026-11-26：SHADOW35 历史公开时点恢复（研究PR）
- 三问：更及时可得性可检验增量收益、避损、误退出；无证据不进入生产交易。外源44个latest.json历史提交中39匹配成功Pages部署；11/11额外匹配成功refresh日志git push 95c8689。已归档全部39个部署匹配版本与1个独立push日志版本共40个（另2个10/14陈旧版本排除研究窗），覆盖10/30—11/25；固定23/34/35篮子分别计算，成员不足则NULL，禁止事后补新基金。GitHub服务端run结束时间保守上界，不是交易所逐基金披露时间；源commit/文件blob/run ID均可追溯，未用作者时间或源未标时区的generated作为证据。外源所有历史为探索，不作为样本外收益证明。
- [历史公开版本回放](scripts/research_shadow_pit_history.py)、[红队测试](tests/test_shadow_pit_history.py)；[较早归档](research/shadow_pit/vintages_early.json)、[近期归档](research/shadow_pit/vintages_recent.json)、[修订1](research/shadow_pit/vintages_revisions_1.json)、[修订2](research/shadow_pit/vintages_revisions_2.json)。数据为提取的公开观察数值，原始文件在固定source commit；未复制外部源码。未独立核验全部原始交易所文件/公司行动，标记异常份额与单位冲突。首轮CI #45727130090 373 PASS/1 FAIL 暴露11/2早期14只份额/NAV为0且dsh为NULL；保留缺失原件，后续修订只按真实公开时间生效；11/17与11/20算术不一致，不能作为有效净资金值。
- [首轮生产](records/national_team_shadow_basket/2026-11-26/45726251567-a1.json)已读回SOURCE_UNAVAILABLE/HTTPError；未能区分原resolve与raw请求失败。最小修复：原collector加User-Agent、固定SHA的git ls-remote和contents API备选、blob核验及分阶段HTTP状态；不增加cron或授权、保留失败原件。后续同SHA CI与实际产物读回另验。
- 阶段二：同一市场机会S1/S2/S3逐步比较四ETF退出与23/34/35共振/轮动（不拼接不同篮子）；历史只作规则筛选，真实未来独立簇、错失反弹/费后重入及回撤作为Gate；第三阶段才比较个股Alpha与独立可复现策略，未过门即不扩张。原V5与三时段不变。

## 2026-11-26：EXP-0018 跨指数资金观察与披露时点回放（PR研究门）

- 三问：增量净收益、避免亏损/回撤、错误退出及重入成本。不能证明经济改善则不替换生产。固定35只/13类影子篮子与原四ETF分离，第三方数据只作观察，不用于历史回放；归档实际采集时间、固定源commit与原文SHA、完整成员与单位。复用原ETF采集workflow同一频率及源归档步骤；失败显式记录，不改变原交易/通知/账户/历史。
- [影子篮子](national_team/shadow_basket.py) 与 [PIT择时回放](scripts/research_national_team_timing.py)；复用原交易费用、整手、T+1、XSHG交易日历、冻结路由及510300已归档OHLC。历史入口固定为已归档NEW_FUNDING_EVENT且四ETF当日/前日实际来源到齐、正流入且无>30%未核实跳变；最早下一开盘，最多延迟两交易日。S0持有、S1原T+2时限、S2相同入场窗口加四ETF至少3只负流且净赎回的研究性提前退出。基线与退出账户相同机会，避免提前退出带来额外重入。未成熟退出保持pending；不得使用第三方后来回填或假定早盘披露。仅探索性开收盘代理，未独立验证发行人NAV/公司行动、可成交量/盘口，不宣称历史真实成交或样本外。
- [对抗测试](tests/test_national_team_timing.py) 检查实际记录、披露跨开盘、成员变化、缺失、错单位、汇总冲突、提前退出避损与误退反例；真实回放日志与同SHA CI必读，主线采集读回另验。
- 阶段二：独立核实35只官方逐日数据与首次可得、交叉源差异/拆并、冻结跨指数共振/轮动与重新入场规则，前瞻影子S0/S1/S2（独立簇、扣费、回撤、误退出、成本敏感性）。阶段三：只在阶段二独立OOS有效后测试个股相对强度增量、退出延迟及执行成本，失败即保留原生产。现有三时段监测、旧cron、四账户、阈值和历史原件不变。所有生产和经济门OPEN。

## 2026-11-25：EXP-0018 择时/选股分离研究（候选分支，未替换生产）

- [实验协议与逐笔经济归因](wiki/experiments/EXP-0018-timing-alpha-validation.md)：11/24市场日24笔平仓费后净-541.52元，价格毛-163.88元、费用/滑点/舍入差额377.64元；新版EXP-0017的12笔净-575.09元，旧V5的12笔净+33.57元，均为描述性而非版本因果。基线 main `69f2b2d1fd0cf9cbeb7b129d916d7b56804279fb`，只读归因代码 `d2ae0c05c23a91c5a28cc154019281c5b99b4d31`；Python及同SHA CI待执行核验。先验证数据、ETF择时及个股独立Alpha，再决定是否引入新影子账户；现有策略、频率、历史原件及无券商订单约束不变。所有经济效果验收门保持OPEN。

## 2026-11-22：量化V5主线最终交付补充——同SHA生产与周日重复运行实证

- **G0软件门 PASS**：[PR #27](https://github.com/lican1213/a-share-momentum-runner/pull/27) 最终head `84132cc64533a89e41947b1bf3e1b2fa4f4eb638`，[PR全库CI #45006601672](https://github.com/lican1213/a-share-momentum-runner/actions/runs/45006601672) 336项PASS、Wiki 51页PASS，squash合并main SHA `cc64a8c84250b154779bfdcec0fc88d759aef6e0`，同SHA [main全库 #45006724070](https://github.com/lican1213/a-share-momentum-runner/actions/runs/45006724070) 336项PASS、Wiki51页PASS；[原四ETF算术检查 #45006724065](https://github.com/lican1213/a-share-momentum-runner/actions/runs/45006724065) PASS、[MOC检查 #45006724043](https://github.com/lican1213/a-share-momentum-runner/actions/runs/45006724043) PASS。未引入新依赖或调度。
- **G1真实路由来源读回 PASS**：[主线实际路由 #45006724079](https://github.com/lican1213/a-share-momentum-runner/actions/runs/45006724079) 用合并SHA `cc64a8...` 于北京时间2026-11-22 17:16执行成功，写出[不可回写路由JSON](records/national_team_router/2026-11-22/45006724079-a1.json)：`feedback_source_outcomes_run_id=44796304848`，`feedback_source_outcomes_snapshot_sha256=8cabf92df5119f10265f7bf93950c3ff74c93c7f13132e78861ae9fddab2fe37`且`feedback.feedback_source.integrity=MATCHED`，与上次实际OHLC结果批次严格一致；`ALREADY_FROZEN_FOR_SESSION`/`NO_NEW_PAPER_FREEZE`、`selected_policy=SHALLOW_DIP`、`paired_10d_events=1`、`broker_orders=[]`，未把周日当新股票交易日。
- **G1跨运行账本幂等 PASS**：[同一事件链周日V5 Outcomes #45006773185](https://github.com/lican1213/a-share-momentum-runner/actions/runs/45006773185) SUCCESS，并持久化[11/22账户JSON](records/national_team_paper_accounts_v5/2026-11-22/45006773185-a1.json)与[11/22反馈JSON](records/national_team_left_outcomes_v5/2026-11-22/45006773185-a1.json)；与[上轮11/21生产快照](records/national_team_paper_accounts_v5/2026-11-21/44796304848-a1.json)逐账户比对，最后市场交易日均11/20，SHALLOW/DEEP/R_BOUNCE/EARLY四套账户的现金、各持仓/平仓/决策列表、权益、净盈亏、费后S0摘要完全一致；22纸面入场、32规则跳过、17平仓、5持仓无变化，**周日重复调度0新买卖、0额外收益**。本次反馈哈希与对应本次账本哈希一致，四账户summary相同；历史旧快照保留不覆盖。[Wiki重建 #45006886451](https://github.com/lican1213/a-share-momentum-runner/actions/runs/45006886451) SUCCESS；此前主线完成PR #24-#26 的原有事实追踪不受影响。
- **G2 11/23 下一实际交易日 OPEN**：2026-11-20冻结8条拟于2026-11-23开盘，仅研究纸面意向；需在该市场日后核对8单每条`PAPER_OPEN_PROXY_FILLED`/`PAPER_ENTRY_SKIPPED`/`LATE_INTENT_NO_BACKFILL`及现金持仓影响。11/22结果与11/20市场日相同属**正确空转**，不准误称11/23已经成交或把OHLC情景追补入场。
- **G3收益与真实源 OPEN**：历史独立10日成熟簇1/8，EXP0017新早期与新版追涨0；四ETF 11/20缺159919官方源、PIT普通流通市值分母、ETF份额×NAV非汇金账户净买、510300 Eastmoney push2限流及分钟同刻基准、独立样本外收益、风险调整收益均未验收；仅可将阶段二作为研究计划，不改变右侧积极动量或用户既定交易参数。
- **本轮未改的既定设计**：老A2/B按计划仅历史/手动；四个独立3万元纸面账户；原冻结不回填；R_BOUNCE独立主动追涨、EARLY_ENTRY单独实验；T+1不卖、T+2及迟到OHLC只重算既定退出；8独立成熟簇和0.2百分点影子组门槛不动；三时段提醒及旧cron不变；没有实盘券商委托。对照[OpenAI Codex工程工作流](https://developers.openai.com/cookbook/examples/codex/iterating-development-workflows-with-codex)、[Skills Evals](https://developers.openai.com/blog/eval-skills)、[LEAN订单事件](https://www.quantconnect.com/docs/v2/writing-algorithms/trading-and-orders/order-events)、[ML4T事件驱动回测](https://github.com/ml4t/backtest)仅借鉴可复核的意向/订单/成交分层和正反例对照，未导入他人的回测框架或并行维护另一套交易账本。

## 2026-11-22：V5量化模拟盘实证审计与后续路由反馈来源追溯（生产门未关闭）
- **原始账户实际结果（2026-11-20收盘）**：[run 44796304848 连续现金账本](records/national_team_paper_accounts_v5/2026-11-21/44796304848-a1.json) 四独立3万元账户权益依次29,888.36、29,961.11、30,244.15、30,053.75元；对应现金22,714.55、25,706.37、25,849.55、25,898.91元；四组共17笔已平仓、5笔开放持仓、22笔纸面开盘代理入场、32笔规则跳过。独立核对54个唯一决策与同一[OHLC反馈批次](records/national_team_left_outcomes_v5/2026-11-21/44796304848-a1.json)共62条冻结意向，只有11/20信号8单拟11/23市场日处理；此前54单无漏单、无多余决策、无T+0退出，平仓利润及等额S0超额逐笔求和与各组账户完全一致。32条跳过原因为14缺合规入场OHLC、12仓位上限、5现金/风险预算、1已持有；broker_orders=[]，成交非券商撮合。
- **已实现等额S0费用后超额**：SHALLOW -24.02、DEEP -8.04、R_BOUNCE +163.12、EARLY_ENTRY +136.29元；上述仅17笔已平仓样本。R_BOUNCE权益回报+0.81%只是截至11/20的短期纸面结果；10日独立成熟簇仍1/8、EXP-0017早期/右侧新版各0，不能认定获利模型完成。暂停任何无证据的策略权重/止盈止损/仓位调整。
- **ETF与市场数据限制**：[2026-11-21合并采集](records/national_team_merged/2026-11-21/44779216775-a1.json)披露11/20仅510300/510310/510330三只基金（缺159919），资金代理约198.66亿元；最后四只完整日11/19约271.42亿元，非特定国家队账户资金。150股观察池占指数权重82.681%；ETF份额/NAV来源、拆分除权、普通流通市值PIT及510300行情限流仍需要真实源验收，不能靠代码绿色补造。
- **唯一已确定工程缺口与最小修复方案**：[此前路由run 44792360723](records/national_team_router/2026-11-21/44792360723-a1.json)比最新OHLC反馈早26分钟，且其JSON没有消费反馈快照哈希，故此前无法独立证明下一次路由真正读了什么。沿用现有`paper_feedback`一次性扫描源记录，在`event_router_v5.py`返回最新已读outcomes批次的来源run、capture_time、对正文重算后可信的snapshot_sha256；不改变`selected_policy`、交易信号、入场时间、账本、任何历史文件或工作流。伪造/修改源哈希的反例必须返回UNVERIFIED，不得沿用旧绿灯。参考Codex AGENTS/Skills Evals的正负案例和Ponytail最小变更，不引入LEAN/Backtrader依赖或新的执行引擎。
- **分门Gate**：G0同SHA完整CI/对抗式测试，G1合并后真实Wiki生成，G2 11/23 8条意向的模拟账户状态与新增路由的已消费反馈哈希，G3 足量独立成熟簇、费后S0与官方四ETF/PIT；没有实际对应读回前保持OPEN。仅将本项证据溯源修复纳入待验PR，拒绝把合并、CI通过冒充实盘或模型收益验收。

## 2026-11-22：V5阶段二/三对抗式补测与完整性契约（软件/生产分门）
- **上一轮PR #25未覆盖的反例**：账本仍停11/20时，11/23预定执行到了11/24却继续写“尚未到”；同ID相反入场/跳过记录在字典中被覆盖；账户/反馈只比声明哈希未从JSON正文重算；四账户少一组仍可能因为真子集比较显示MATCHED；全批次OHLC的错误仅查最后一个事件；比OHLC晚运行的路由未保存输入SHA，不能凭时间证明已消费反馈。以上属于已核实源代码逻辑缺口，不能说实际已发生伪成交。
- **Ponytail最小修复和阶段二契约**：只改派生Wiki生成器和已有测试，累计及最新订单需唯一 `signal_session:arm:stock`；冲突ID/重复冻结报`EVIDENCE_CONFLICT`且不得宣称入场；不完整四账户、正文哈希异常或实盘授权为`NOT_VERIFIED`；预定交易日之前/当天/已过期（仍无新账本）分开标记；全部OHLC冻结事件异常可见。原始`records/`、交易预算、策略、工作流cron、三时段和通知不变。
- **阶段二验收门**：PR同SHA全库CI与Wiki lint；合并后独立真实Wiki写回；11/23的新8条冻结意向，需在后续市场日逐条由账户决策交代FILL/SKIP/LATE/未处理且保留原始记录；路由须记录消费的不可回写反馈`snapshot_sha256`，靠时间靠后不能关闭G2。后两项需要未来实跑，不因本次代码合并关闭。
- **阶段三策略与数据门**：四ETF（510300、510310、510330、159919）完整的同日官方份额、NAV及普通流通市值PIT分母，510300/股票OHLC源降级与缺口暴露；EXP-0017左侧比较至少8个独立成熟10日簇，早期/追涨新版本的独立3日及10日费后S0配对、回撤及样本外表现，不凭一两次正收益换默认策略。失败数据维持NULL，新增规则须另行预注册并有独立Gate。
- **禁止“做了=完成”**：代码CI、派生Wiki生产、真实账户推进、反馈消费与经过充分前瞻验证的收益各自独立。此段初始为待CI/待生产；实际Gate只在有对应Actions run、SHA和持久化新结果后补记。

- **2026-11-22 本轮实跑复验（已验G0/G1，未验G2/G3）**：[PR #26](https://github.com/lican1213/a-share-momentum-runner/pull/26) 最终分支SHA `a6df64983c1c3063e1c66aa3da0849aa5fe44429` 经[全库 CI #44974676048](https://github.com/lican1213/a-share-momentum-runner/actions/runs/44974676048) **335 passed、Wiki 51页PASS**；此前两次旧分支CI失败都是夹具/断言不适配严格证据契约，原样留存为红队失败证据，不能误认全程一次通过。合并main SHA `e2157c5acc2379034ed515373dee28a60e34d6cc`；[合并后Wiki生产重建 #44974819682](https://github.com/lican1213/a-share-momentum-runner/actions/runs/44974819682) **SUCCESS**，日志 `NATIONAL_TEAM_WIKI_SYNC_OK records=643`、`WIKI_LINT_OK pages=51`、`NATIONAL_TEAM_WIKI_INDEX_PERSISTED`；[新简报](wiki/compiled/briefing.md)已从主分支读回原文哈希重算及四账户一致的 `MATCHED_SNAPSHOT`、22纸面入场、32跳过、最新8条11/23意向未决、510300全批次限流、最新路由早于OHLC。**G0同SHA软件PASS、G1主线Wiki实际写回PASS；G2新交易日8单处理与带输入哈希的路由消费证据OPEN；G3完整源/PIT/成熟收益OPEN。** 以上未证明真实券商成交、策略有效或新日期生产已发生。


## 2026-11-22：V5 生产读回后续修复（证据展示/对账，不涉及策略）
- **基线（真实生产，非本PR CI）**：[run #44796304848](https://github.com/lican1213/a-share-momentum-runner/actions/runs/44796304848) 的 [连续四账户](records/national_team_paper_accounts_v5/2026-11-21/44796304848-a1.json) 和 [独立OHLC反馈](records/national_team_left_outcomes_v5/2026-11-21/44796304848-a1.json) 已按 SHA256/同run对齐：市场日11/20累计54条唯一账户决策＝22条纸面开盘入场＋32条规则跳过，17笔已平仓，尚有5只开放模拟仓；11/19资金日8条冻结意向为5入场＋3缺入场OHLC跳过。下一份[11/20资金日冻结](records/national_team_left_entry_v5/2026-11-21/44780191671-a1.json)的8条拟11/23开盘，全部待处理。全部0券商订单，不能把独立前瞻OHLC的可观察情景当作账户真实入场。
- **当前开放门**：[路由 #44792360723](https://github.com/lican1213/a-share-momentum-runner/actions/runs/44792360723) 于北京时间11/21 02:24运行，早于[最新OHLC反馈 #44796304848](https://github.com/lican1213/a-share-momentum-runner/actions/runs/44796304848) 02:50，故下一轮路由对新反馈的消费尚待实跑。独立成熟10日簇仍仅1/8，EXP-0017早期/追涨新版各0；11/20四ETF仅3/4（缺159919）、普通流通市值覆盖率NULL、历史PIT核验0日；OHLC对510300的东财源仍暴露限流，不能宣称分钟盘口精确成交或已验证净超额盈利。
- **本轮最小修复范围**：仅更新现有 `scripts/national_team_wiki.py` 与 `tests/test_wiki_national_team_sync.py`，用冻结日/组别/股票唯一ID对账 pending、skipped、paper fills，核对同run快照哈希及四账户汇总，区分无状态字段与实际审计失败，暴露前瞻行情错误和下一轮路由读回待验；保留本段为待CI/后续生产验收说明。MOC历史基线不覆盖、不重写真实历史。交易、预算、T+1/T+2、四ETF阈值、cron、08:30/12:30/17:30监控、通知权限均保持不变。
- **验收分级**：代码提交/PR CI不是生产数据验证；必须以合并后的新 SHA、Wiki生产重建读回、下一交易日不可改写的账本和新路由输入为分别独立的Gate，未发生的保持OPEN。

- **本轮实际闭环验收（北京时间11/22）**：[PR #25](https://github.com/lican1213/a-share-momentum-runner/pull/25) 经[源码SHA 564766f 的全库CI #44972936440](https://github.com/lican1213/a-share-momentum-runner/actions/runs/44972936440) **331 passed、Wiki 51页PASS**；squash合并main SHA `300a64c940d60e503d7db98452c04c7cf0ee8ebf`。[合并后生产Wiki重建 #44973007407](https://github.com/lican1213/a-share-momentum-runner/actions/runs/44973007407) **SUCCESS**，日志 `NATIONAL_TEAM_WIKI_SYNC_OK records=643`、`WIKI_LINT_OK pages=51`、`NATIONAL_TEAM_WIKI_INDEX_PERSISTED`；[最新自动简报](wiki/compiled/briefing.md)已独立读回 `MATCHED_SNAPSHOT`、22纸面开盘入场/32跳过、最新8条冻结未入场、510300限流和下一轮路由反馈待验。生成索引改用 `NO_STATUS_FIELD` 表示原JSON无状态字段，不能冒充已验证。**G0代码与G1真实Wiki写回PASS；G2 11/23市场日新8意向的账户决策及后续路由对最新OHLC反馈读回OPEN；G3 8个独立成熟10日簇/新策略收益与四ETF/市值分母PIT仍OPEN。** 未改交易、定时、历史或通知。


## 2026-11-20：V5 信号—仓位—结果—反馈的生产读回与 Ponytail 最小修复
- **事实优先于提交信息**：[主线 OHLC/四账本真实运行 #44595330756](https://github.com/lican1213/a-share-momentum-runner/actions/runs/44595330756) 对应执行SHA `70dcb78b2a7ff9fd54dea7673eac912953e839de`，工作流全部步骤完成；[纸面原账本](records/national_team_paper_accounts_v5/2026-11-20/44595330756-a1.json) 市场日 **11/19**，浅跌/深跌/追涨/早期各2持仓，总8仓，分别权益30047.62/29902.45/29988.76/29962.05元；三老组各3笔历史平仓，早期组0平仓，全部0券商订单。11/18首次新增EARLY_ENTRY两笔纸面入场，11/19浅跌新增600031；重复Actions在同一市场日只是幂等归档，不能算新增收益。
- [11/17资金日首次冻结](records/national_team_left_entry_v5/2026-11-18/44140691199-a1.json)、[11/18资金日冻结](records/national_team_left_entry_v5/2026-11-19/44358857196-a1.json)、[11/19资金日冻结](records/national_team_left_entry_v5/2026-11-20/44578262173-a1.json) 分别完成冻结；三次 `cluster_anchor=2026-11-16`，不是三份独立成熟样本。11/19资金日的四组8条意向计划11/20开盘情景，尚无该市场日账户回读；当前累计纸面入场17、规则跳过29（11条缺入场OHLC、12条两仓占满、5条现金/风险额度、1条已持有）。
- [最新事件路由](records/national_team_router/2026-11-20/44592790944-a1.json) 为 `ALREADY_FROZEN_FOR_SESSION`、`NO_NEW_PAPER_FREEZE`；反馈读取成功但仅 **1/8** 个独立成熟10日配对簇，EXP-0017早期/追涨新版本各 **0** 个成熟10日簇，不能宣称策略已学习出有效选优。账户同额510300已实现超额仅历史三老组 -39.06/-43.23/+6.26 元，新仓盈亏尚未成熟。
- **源缺口**：[11/20资金合并源](records/national_team_merged/2026-11-20/44577299242-a1.json) 披露11/19缺159919完整份额，最新可确认四ETF同日全篮子为11/18；[V3](records/national_team_v3/2026-11-19/44587214580-a1.json) 11/19 **271.42亿元**为份额历史代理（`exchange_shares_complete=false`），不是当日全官方四ETF资金或特定国家队账户；普通流通市值现时覆盖率NULL、历史PIT核验0日。数据和样本成熟是实际剩余门，不能改参数造通过。
- 本轮沿用 [Ponytail](https://github.com/DietrichGebert/ponytail/blob/main/skills/ponytail/SKILL.md) 的最小完整变更：只在现有 `scripts/national_team_wiki.py` 自动简报中暴露信号源降级、EXP-0017成熟数量、账户历史决策数和最新冻结的待执行语义；原始记录、策略引擎、冻结、仓位预算、T+1/T+2、原cron及08:30/12:30/17:30监控均不动。新增回归测试区分冻结与已成交，不再另建审计引擎。**本段记录的是截至11/20的读回基线；本轮变更自身的CI与再次生产验收必须另按实际Actions确认。**


- **本轮真实软件门及生产读回（追加验收，不追认旧门）**：[PR #24](https://github.com/lican1213/a-share-momentum-runner/pull/24) 最终修复分支SHA `b32a96c88ee1d78022a7659a4263e3fc6eb023f4`，首轮[CI #44663451393](https://github.com/lican1213/a-share-momentum-runner/actions/runs/44663451393)发现新摘要变量名遮蔽（329通过、1失败），原处修复后[CI #44663663103](https://github.com/lican1213/a-share-momentum-runner/actions/runs/44663663103) **330项全库PASS、Wiki 51页PASS、Python语法与证据边界PASS**；squash合并main SHA `1aa0c1f16c6196394c5bbfa850f26fb5507aa747`。[合并后主线自动重建 #44663820596](https://github.com/lican1213/a-share-momentum-runner/actions/runs/44663820596) **SUCCESS**，日志 `NATIONAL_TEAM_WIKI_SYNC_OK records=604`、`WIKI_LINT_OK pages=51`、`NATIONAL_TEAM_WIKI_INDEX_PERSISTED`；[主线自动简报](wiki/compiled/briefing.md)已**真实读回**“早期/追涨成熟0”“11/19四ETF源降级”“17入场/29跳过”“11/19冻结8意向待11/20行情”。本轮G0（软件与Wiki）及G1（证据简报生产写回）**通过**；策略成熟收益、最新市场日账户回读与官方四ETF/覆盖率PIT仍保持开放，不能升级为策略盈利验收。

## 2026-11-17：EXP-0017 生产修复及四账户连续性验收
- [PR #22](https://github.com/lican1213/a-share-momentum-runner/pull/22) 合并SHA `6ac75a7699d284101db7023d338af4c0414161a5`；[PR全库CI #44061134907](https://github.com/lican1213/a-share-momentum-runner/actions/runs/44061134907) 实际328项测试与51页Wiki校验通过。原11/16资金事件冻结（11/17 13:30，计划11/18开盘6笔）哈希 `a0c84975bfb0f1c64de9cea49029ecdd0d4ec3d7`，没有更写旧订单。
- 合并后[真实纸面生产run #44061324220](https://github.com/lican1213/a-share-momentum-runner/actions/runs/44061324220) **失败**：outcomes测试调用盘前实际交易所日历，但其独立pip步骤漏装 `exchange-calendars==4.13.1`，导致 `ModuleNotFoundError`；本轮未进入账户追踪与归档，不能以绿色PR CI冒充生产通过。复用原V5路由既有版本的calendar依赖，补outcomes工作流及防回归测试，不新增工作流，不改交易规则、历史记录和任何cron。[PR #23](https://github.com/lican1213/a-share-momentum-runner/pull/23) 修复并合并SHA `1825f6a829ae2bb5d7ac70b965044db0f6e3ef84`；[PR门#44061621890](https://github.com/lican1213/a-share-momentum-runner/actions/runs/44061621890)与[main全库门#44061816987](https://github.com/lican1213/a-share-momentum-runner/actions/runs/44061816987)均 **329项全库测试、51页Wiki校验通过**。[新真实账本运行#44061817000](https://github.com/lican1213/a-share-momentum-runner/actions/runs/44061817000)匹配SHA并实际完成追踪、不可覆盖归档及Wiki派发；[原始四账户快照](records/national_team_paper_accounts_v5/2026-11-17/44061817000-a1.json)确认原三组现金29992.31/29935.99/30037.16元、各历史平仓3笔、各决策8条、0持仓，与17:18旧快照逐字段相同；EARLY_ENTRY新账户现金30000、0交易、0持仓，旧事件不补单。**G0生产软件门与G2账本迁移/归档通过；G1早期新事件首单及11/18既有六笔开盘情景、G3 3/10日新策略收益仍待以后首次真实交易日验证**。所有定时/三时段次数不减，仍0券商单。

## 2026-11-17：EXP-0017 早期试仓与主动追涨（主链上线，前瞻效果待样本）
- 参见 [EXP-0017](wiki/experiments/EXP-0017-early-flow-momentum.md)。早期50亿元单日四ETF代理独立纸面试仓；R_BOUNCE主动追涨不设3%上限；新增EARLY_ENTRY账本保留前三组历史。09:15前合法冻结可研究当日开盘。原四ETF、cron、三时段、T+1/T+2及历史不改。新旧R收益分版本，阶段二/三依据新成熟样本，不把代码合入当作验收。

## 2026-11-16：V5当前状态与Ponytail收敛
- [本日全部开发过程、PR12—16及对抗式审计](wiki/audits/AUD-2026-11-16-v5-research-integrity.md)。PR16 [310测试/50页Wiki通过](https://github.com/lican1213/a-share-momentum-runner/actions/runs/43852031615)，[真实运行43852184259](https://github.com/lican1213/a-share-momentum-runner/actions/runs/43852184259)与[43852350573](https://github.com/lican1213/a-share-momentum-runner/actions/runs/43852350573)两次恢复48条配对、48条未成熟、0条S0缺失。三组账本保持空仓，每组历史平仓3笔，现金29992.31/29935.99/30037.16元。源错误仍须看真实记录；已恢复证据不等于策略有效。
- [真实V3归档](https://github.com/lican1213/a-share-momentum-runner/actions/runs/43851757502)：交易所完整份额23日、完整份额/NAV22日；原历史方向基准32/60、28/60、24/59；普通覆盖率有效8日、PIT 0日；实时分母f124=0、自由流通仍缺可靠证据。11/13完整官方份额但NAV未齐；净赎回代理-17.48亿元。根cron准点与迟报合法事件跨日识别仍待实际验证。
- PR17已合并c5ad88b53059；[312项测试及50页Wiki通过](https://github.com/lican1213/a-share-momentum-runner/actions/runs/43856078252)。Ponytail最小改动：复用统一行情采集、保留归档行情原始来源、删除生产push的测试文件触发及重复共享路径。原cron、完成触发、手动触发、PR全库测试与生产门均保留。每日08:30/12:30/17:30条件监测不减频；不改参数、不重写历史。新生产记录仍须核验，详见上方审计。后续Agent先读现有实现、能复用即复用、未证明需要不扩建模块。
- Git历史设计意图复核：EXP-0012允许3自然日合法披露滞后，区别当前指数日未到资金与已知负向；新PR统一资金行选择与路由/冻结/取价，保留三日和去重、不回写，右侧完整配对、实际checkout SHA。待对应新CI和生产证据。既有主指标缺源与根cron不宣称关闭。
- 同类项目复核：PR18已合并9c0f592ae8，[313测试通过](https://github.com/lican1213/a-share-momentum-runner/actions/runs/43857810166)。新生产反例[11/16股票观察](records/national_team_watch/2026-11-16/43827324850-a1.json)150池0有效、[ETF源](records/national_team_etf/2026-11-16/43827324850-a1.json)四NAV接口更名错误。复用AKShare兼容层、修复空watch冻结、复用XSHG实际下一交易日，借鉴同类项目次日盘前补采仅增07:50根触发（原全部cron、每日三次监测保留）。市场市值最佳口径为动态完整成分+精确日度市值/股本；授权及同日成员未验证前保留NA。新PR待匹配CI与实跑；完整证据见上述审计。
- 根因修复：PR19 [317项测试](https://github.com/lican1213/a-share-momentum-runner/actions/runs/43859687531)已合并6d45aabbea；独立算术run43860360031日历依赖遗漏另修。中证数据[每日统计日报](https://www.csdata.cn/cmsmc/cgfb/scsj/scyxtjrb/index.html)核验七个连续交易日普通流通值，同日收盘全部吻合，CSV追加真实数据/观察时刻/精度；舍入区间跨零回退份额。专门补源任务拟独立更新经核实CSV。原只读三时段保持。新增[独立宿主补触发脚本](scripts/dispatch_national_team_if_late.py)，待外部部署和凭据、CI、实际准时验收；自由流通仍NA。完整证据见本日审计。
- 续审：PR20实际V3 43861082339覆盖率15日/PIT0、完整四份额NAV23日；实际账本43861481050 48配对无回归，三组现金持仓不变。权重源超时可复用10/30原始300只权重月度代理（最多35日、原时钟/hash、无当前成员承诺）；二次OHLC全缺不落空冻结、保留失败router，外部时钟区分卡死active。原参数、历史及每日三次监测不动；市值补源07:30/18:30任务已启用尚未首跑，外部宿主授权及自由流通口径待核，新增修复尚待验收。详见本日审计。

## 2026-11-06：EXP-0014 V5三组模拟盘执行口径与迟到行情修复——已过真实Gate

**开发及独立证据：** [完整对抗审计](wiki/audits/AUD-2026-11-06-exp0014-paper-execution.md) · [EXP-0014不改旧冻结的协议续记](wiki/experiments/EXP-0014-v5-paper-account.md) · [开发日志](wiki/log.md)。没有修改固定四ETF资金因子、V5选股门槛、11/03起不可回写的任何模拟账本或券商授权。以下按实际已完成run验收，不借用旧绿色CI。

- **ETF配对与净超额纠正：** 股票跳空开盘出场以510300**同日开盘价**做配对代理、T+2收盘以ETF收盘配对；日K内触发停损/止盈只标日高低价界限，未拿ETF收盘伪装同刻。新`excess_s0_equal_capital_cny`将ETF实际扣费整手收益率按股票投入成本归一，旧`excess_s0_cny`仍保留供历史对账。 [PR#10](https://github.com/lican1213/a-share-momentum-runner/pull/10)首轮对抗门[#42179226710](https://github.com/lican1213/a-share-momentum-runner/actions/runs/42179226710) 287 passed；合并SHA[`fea1a7f`](https://github.com/lican1213/a-share-momentum-runner/commit/fea1a7f9357b7a3271b76dfd5ea9b3ee8a8ff753)、主分支全库[#42179483356](https://github.com/lican1213/a-share-momentum-runner/actions/runs/42179483356)也287 passed。
- **生产数据发现的P0迟到行情缺陷：** [11/06 15:14真实模拟#42179483457](https://github.com/lican1213/a-share-momentum-runner/actions/runs/42179483457)先拿到11/06的510300交易日，却没拿到股票11/06完整日K；旧全球日期游标可能永久漏掉T+2平仓，甚至错误改用下一交易日价格。红队先复现两个失败，再在同一连续模拟引擎中增仓位级`pending_ohlc_sessions`及按日顺序**只补事前退出估算**、`late_ohlc_reconciliation`，缺入场日线仍永久不补买。[PR#11](https://github.com/lican1213/a-share-momentum-runner/pull/11)最终SHA `1acff558`的[#42180295638](https://github.com/lican1213/a-share-momentum-runner/actions/runs/42180295638) **289 passed/Wiki48页PASS**；主分支合并SHA[`ce1fe4f`](https://github.com/lican1213/a-share-momentum-runner/commit/ce1fe4fa8bf206a730c35cc63f7dd3194c1e0c6d)，[全库#42180430286](https://github.com/lican1213/a-share-momentum-runner/actions/runs/42180430286) **289 passed/Wiki48页PASS**、[ETF单位审计#42180430192](https://github.com/lican1213/a-share-momentum-runner/actions/runs/42180430192) SUCCESS。
- **真实业务验收与待观察边界：** [V5模拟工作流#42180430149](https://github.com/lican1213/a-share-momentum-runner/actions/runs/42180430149) 同SHA **35专项测试及不可覆盖新账本落盘**；北京时间11/06 15:23[原始账户](records/national_team_paper_accounts_v5/2026-11-06/42180430149-a1.json)显示三组各2只持仓、0已平仓，各有2个`pending_quote_sessions`，按11/05旧价标`STALE_PRICE`，权益依次约30,015.72/29,961.61/30,006.85元。**不能当11/06实时净值、真实券商成交或已成熟净超额。** 当日18:45后若股票完整日K归档，再验证迟到OHLC真实出场及同额S0费用后比较；此前先保持模拟仓位及待补标签。

## 2026-11-03 09:23：EXP-0016 真实完成触发验收

**合并后真实验收（2026-11-03，北京时间09:21—09:23）：** [主分支合并SHA b926992](https://github.com/lican1213/a-share-momentum-runner/commit/b926992fe124918670db3757a75470265c6c2b2c)；[PR #8 全库CI #41558977738](https://github.com/lican1213/a-share-momentum-runner/actions/runs/41558977738)及[main全库CI #41559156956](https://github.com/lican1213/a-share-momentum-runner/actions/runs/41559156956)成功，**282 passed + Wiki链接校验PASS**。[V3 #41559156926](https://github.com/lican1213/a-share-momentum-runner/actions/runs/41559156926) 于UTC01:21:49完成后，[V5 #41559251512](https://github.com/lican1213/a-share-momentum-runner/actions/runs/41559251512) 于01:21:52被`workflow_run`实际触发（**3秒**）；该V5在UTC01:22:23完成后，[模拟盘 #41559316107](https://github.com/lican1213/a-share-momentum-runner/actions/runs/41559316107)于01:22:26触发（**3秒**）且两者均SUCCESS。新路由[原件](records/national_team_router/2026-11-03/41559251512-a1.json)为`ALREADY_FROZEN_FOR_SESSION`，没有重冻；[新模拟账户原件](records/national_team_paper_accounts_v5/2026-11-03/41559316107-a1.json)仍为各30,000元现金、0持仓、0平仓、0券商单。**完成触发链已实际证实；GitHub下个正常工作日晚间定时是否准时尚未证实。**

## 2026-11-03：EXP-0016 修复V5事件链调度时效（不倒签模拟交易）

- [真实V3 #41511425563](https://github.com/lican1213/a-share-momentum-runner/actions/runs/41511425563)预定北京11/02 17:25，实在11/03 03:35启动；[V5 #41515451702](https://github.com/lican1213/a-share-momentum-runner/actions/runs/41515451702)预定18:05、实际04:02；[模拟盘 #41519712835](https://github.com/lican1213/a-share-momentum-runner/actions/runs/41519712835)预定18:45、实际04:29。三条cron均延迟约10小时，这是实际排程时效问题，不是交易收益。
- [EXP-0016](wiki/experiments/EXP-0016-scheduling-timeliness.md)增加V3成功→V5事件路由→V5三账户盘后跟踪的`workflow_run`完成触发，原定时保留兜底；真实时间差超过60分钟打印警告且不挡研究机会。**GitHub上游cron本身延迟仍可能存在，须以下个实跑验证。**
- **不修改**11/03已冻结的[旧意图](records/national_team_left_entry_v5/2026-11-03/41515451702-a1.json)，原`intended_session=11/04`保留；不把11/03开盘价补记为买入，三独立账户直到真实首次观察为止均应按原记录显示现金。

## 2026-11-03 08:30：V5首次新资金事件冻结、三账户仍空仓；四ETF源一致性与调度延迟审计

- **首次新事件已归档，不是已成交。** 11/02资金交易日的V5路由 [#41515451702](https://github.com/lican1213/a-share-momentum-runner/actions/runs/41515451702) 于北京时间11/03 **04:02** 执行成功，`NEW_FUNDING_EVENT`、事件ID `ETF4_DOWNFLOW_2026-11-02`、簇锚点10/26；[冻结记录](records/national_team_left_entry_v5/2026-11-03/41515451702-a1.json) 于04:05生成，150/150只真实日线、49只低位合格。SHALLOW_DIP冻结002648、002714；DEEP_DIP冻结000100、601211；R_BOUNCE冻结002142、600926。各组订单仅为下一开盘情景意图，冻结JSON写明**2026-11-04**拟观察开盘，不能倒填11/03成交。
- **纸面账户仍是3×30,000元现金。** [真实跟踪#41519712835](https://github.com/lican1213/a-share-momentum-runner/actions/runs/41519712835) 北京时间11/03 04:30成功，[三账户原始账本](records/national_team_paper_accounts_v5/2026-11-03/41519712835-a1.json)：每组现金30,000、持仓0、已平仓0、净盈亏0，`source_event_count=1`、`mark_status=CASH_ONLY`；510300配对净超额及3/5/10/20日MFE/MAE尚为NULL。东财OHLC限流，Baostock当时无后续交易日行情，未补单。
- **P1 数据口径冲突必须显式披露。** [V3回放#41511425563](https://github.com/lican1213/a-share-momentum-runner/actions/runs/41511425563) 用公开历史shares缓存与东财NAV得到11/02四ETF净申购**141.50亿元**、近5日**403.42亿元**，但缓存逐条历史首次公开时点`UNKNOWN`。同时[实际交易所采集#41501518990](https://github.com/lican1213/a-share-momentum-runner/actions/runs/41501518990) 的[合并记录](records/national_team_merged/2026-11-03/41501518990-a1.json)明确11/02只有**3/4**（510300 +103.73亿、510310 +9.06亿、510330 +9.22亿，合计+122.00亿），159919缺日度官方份额。**141.50亿是V3四ETF历史代理，不可升格为已独立核验的当日4/4。** 最近完整官方份额+NAV仍为10/30四ETF+85.91亿、估算AUM3553.47亿；真实普通/自由流通市值分母缺失，覆盖率与分位为NULL。后续需要对账V3 159919来源和首次可得时钟；不修改已冻结记录。
- **P1 定时延迟影响首个可模拟开盘。** 工作流cron原定北京时间11/02 18:05/18:45，实际`schedule`运行分别在11/03 **04:02/04:29**才启动，约延迟10小时；因此新冻结计划开盘变为11/04而不是11/03。先保留真实首次观察时钟与现金状态，审计GitHub Actions延迟及下一实际交易日选择逻辑；不回签11/03买点。
- **政策源本次健康但无命中。** [官方政策快照](records/national_team_policy/2026-11-03/41515451702-a1.json)：PBC_RSS 6/OK、CSRC_NEWS 20/OK、GOV_POLICY 30/OK，相关事件0；路由标签`ETF_FLOW_WITHOUT_POLICY_MATCH`，不能说“全国没有政策”或把ETF份额变化归属中央汇金。主链模拟规则、R_BOUNCE影子地位、旧A2/B/V4归档状态不变。

## 2026-11-02：EXP-0015 正式接入政策 × 国家队ETF资金共振层

按用户要求，将政策影响纳入**原V5单一链路**，不另造新闻/选股Runner。借鉴[AIHOT](https://github.com/KKKKhazix/AIHOT)的分级信源与事件去重、[A股采集项目](https://github.com/YangSal/ashares_data_collect)的证监会/国务院官方接口。原18:05路由先采央行RSS、证监会JSON、国务院政策文件JSON，保存[不可覆盖的政策快照](national_team/policy_overlay.py)于 records/national_team_policy/，再把 POLICY_ETF_RESONANCE / 政策独立 / ETF独立 标签及原文时间写入V5路由与新模拟冻结。**四ETF 510300/510310/510330/159919和原AUM/普通流通市值核心比值优先级不变；政策仅增强解释与历史分组，不多加买入硬门槛；三组连续模拟账户不改。** [EXP-0015预注册、数据接口、时间点及对照评估](wiki/experiments/EXP-0015-policy-etf-resonance.md) · [官方采集器](scripts/collect_national_team_policy.py) · [V5事件工作流](.github/workflows/national-team-event-router-v5.yml)。**真实验收：** [首次完整功能#41460990262](https://github.com/lican1213/a-share-momentum-runner/actions/runs/41460990262)成功落盘，证监会20条＋国务院30条；[央行RSS兼容修复#41462220387](https://github.com/lican1213/a-share-momentum-runner/actions/runs/41462220387)再次成功，实际获取央行6条＋国务院30条、证监会本次临时超时（逐源诊断保持PARTIAL），[官方政策原始JSON](records/national_team_policy/2026-11-02/41462220387-a1.json)与[同一run事件路由](records/national_team_router/2026-11-02/41462220387-a1.json)已归档；最新政策相关事件0条，资金日10/30旧V5事件已冻结，不新增纸面订单，状态ETF_FLOW_WITHOUT_POLICY_MATCH。最新源码f26b231890d428c76bbd1be794070fdd274868d2。 [全库275项＋Wiki47页#41460796515](https://github.com/lican1213/a-share-momentum-runner/actions/runs/41460796515)、央行未标日期修复[276项＋Wiki47页#41461424475](https://github.com/lican1213/a-share-momentum-runner/actions/runs/41461424475)均为真实绿色CI；[最终全库#41462940709](https://github.com/lican1213/a-share-momentum-runner/actions/runs/41462940709)在源码/文档SHA e9dcb885e0f4c5ef0fbb13ef57fdac6bcc04af84上实际 **277 passed、Wiki 47页内部链接全PASS**，政策采集源码/测试变化现在自动触发全库Gate。不可把政策工具额度、旧公告或新闻热度直接算作国家队实际买入、50%以上的个股盈利率。

## 2026-11-02：EXP-0014恢复V5三组连续模拟盘（修复遗漏）

此前精简A2/B定时后，V5实际上只冻结候选和观察未来OHLC，未承接现金、持仓及逐笔收益：首轮真实结果[事件#41375272862](https://github.com/lican1213/a-share-momentum-runner/actions/runs/41375272862)跳过新冻结、[跟踪#41375272899](https://github.com/lican1213/a-share-momentum-runner/actions/runs/41375272899)记录0个事件。**现在在同一18:45收益工作流修复：** [EXP-0014三组纸面账户协议](wiki/experiments/EXP-0014-v5-paper-account.md) · [现金/逐笔账本](national_team/paper_account_v5.py) · [日常追踪器](scripts/track_national_team_left_entry_v5.py)。浅跌SHALLOW_DIP、深跌DEEP_DIP、温和右侧R_BOUNCE三账户各30,000元，先冻结下一可得开盘，再按真实日线的固定OHLC执行情景记佣金、现金、持仓、T+1以后预设±3%以及T+2退出、510300同期交易日比较代理；**无未来OHLC就不补模拟成交**。每日快照独立保存到`records/national_team_paper_accounts_v5/日期/run-a.json`，并与原MFE/MAE路径观察分开；旧A2/B仍为手动历史入口，不重启老追高路线。该日若没有新V5资金事件，模拟账户明确展示**现金30,000元、0持仓、0成交**，不能凭代码上线给出进场指令。

**本次真实验收：** [EXP-0014首个三账户实源运行#41421490570](https://github.com/lican1213/a-share-momentum-runner/actions/runs/41421490570) · [不可覆盖现金账本](records/national_team_paper_accounts_v5/2026-11-02/41421490570-a1.json) · [同源码全库267测试#41421490651](https://github.com/lican1213/a-share-momentum-runner/actions/runs/41421490651)。当天无新V5事件，SHALLOW_DIP/DEEP_DIP/R_BOUNCE各30,000元现金、0持仓、0已模拟成交，正好验证无信号时不会编造成交。未来首次新事件后的真实日线模拟进退场仍待新交易日出现。

## 2026-11-02：三时段推送与EXP-0013调度完成同步

- **ChatGPT国家队三时段任务**（ID `6ae0adff0a2c8191b6b9bda593b1c940`）保持北京时间交易日 **08:30 / 12:30 / 17:30**；推送指令按最新[MOC](MOC.md)动态读取资金主指标、事件路由、三组同源候选及未来MFE/MAE。此前指向固定V4/A2/B运行号的长提示词已退役，不把旧纸面冻结混成新建议。
- **每日主链**：ETF实源09:15、16:20 → V3回放17:25 → [V5事件路由18:05](.github/workflows/national-team-event-router-v5.yml) → [V5收益路径18:45](.github/workflows/national-team-left-outcomes-v5.yml)（均北京时间交易日）。三时段推送只读当时已可验证数据，17:30不提前报告18:05新冻结。
- **旧A2/B执行器转为手动入口**：[A2](.github/workflows/national-team-short-a2.yml)、[B](.github/workflows/national-team-short-b.yml)均移除每日3次cron及push自动触发，只留`workflow_dispatch`供历史实验复核；历史源码、10/30冻结及所有`records/`一字不改。原历史三日收益未成熟的部分不得冒充已实现。EXP-0011的20日历史后验仍按原定时追踪。
- **验证范围**：定时编排属于EXP-0013运维收口，不另起模型/选股版本；GitHub全量pytest、Wiki链接校验及现有自动推送配置以实际运行/查询结果验收。

## 2026-11-02：EXP-0013，小主链迭代与历史路线退役

保留**一条研究新事件主链**：[四ETF V3资金回放](.github/workflows/national-team-v3-replay.yml) → [盘后ETF/成分股观察](.github/workflows/national-team-live.yml) → [EXP-0012事件路由＋EXP-0013扩展候选](.github/workflows/national-team-event-router-v5.yml) → [未来真实OHLC收益反馈](.github/workflows/national-team-left-outcomes-v5.yml)。**不新增独立Runner或硬选股门槛。** [EXP-0013实施定义](wiki/experiments/EXP-0013-path-learning-and-retirement.md)：新浪/东财缺失的个股日线用Baostock批量备用；同源3/5/10/20日MFE/MAE观察；R_BOUNCE右侧小涨组只作为独立影子，对比左侧SHALLOW_DIP/DEEP_DIP。后续默认组的自动选优仍只看左侧两组的独立10日成熟资金簇。原四ETF主市值覆盖率缺分母保留NULL，不拿额外技术指标堵低位机会。

**删繁开发记录：** 从基线代码SHA `cb1e589a80b3ae704edb53bbc9a836ef120d6f97`移除5个已被主链替代的工作流入口，永久源码在旧提交可复现：

| 归档入口 | 旧职责 | 替代 |
| --- | --- | --- |
| [ashare.yml旧版](https://github.com/lican1213/a-share-momentum-runner/blob/cb1e589a80b3ae704edb53bbc9a836ef120d6f97/.github/workflows/ashare.yml) | 旧三日动量主线 | V5 |
| [national-team-short-paper-week.yml旧版](https://github.com/lican1213/a-share-momentum-runner/blob/cb1e589a80b3ae704edb53bbc9a836ef120d6f97/.github/workflows/national-team-short-paper-week.yml) | V1漏冻手动回放 | 历史records |
| [national-team-short-probe.yml旧版](https://github.com/lican1213/a-share-momentum-runner/blob/cb1e589a80b3ae704edb53bbc9a836ef120d6f97/.github/workflows/national-team-short-probe.yml) | 旧A2/B日常源探针 | 盘后ETF/V3 |
| [national-team-strategy-v2.yml旧版](https://github.com/lican1213/a-share-momentum-runner/blob/cb1e589a80b3ae704edb53bbc9a836ef120d6f97/.github/workflows/national-team-strategy-v2.yml) | V2独立每日冻结 | V5动态事件路由 |
| [national-team-left-entry-v4.yml旧版](https://github.com/lican1213/a-share-momentum-runner/blob/cb1e589a80b3ae704edb53bbc9a836ef120d6f97/.github/workflows/national-team-left-entry-v4.yml) | 固定10/30再冻的V4入口 | V5新日冻结 |

旧A2/B三日与EXP-0011的20日**已有纸面后验观察暂保留**，到期后再退役；盘后ETF采集器不再持续启动旧S1/S2冻结和纸面跟踪。所有历史源代码、单测、`records/`、协议与失败样本保留，只删这5个过时入口。新版以实际GitHub Actions的源码SHA及不可覆盖新记录验收。

## 2026-11-02：EXP-0012 自迭代资金事件执行链（DeepSeek Super-agent仅作架构参考）

已把“观察→事件路由→纸面低位实验→未来收益反馈→调整下一次排序”写入项目工作流，**不安装DeepSeek服务、不生成自动券商单**。四ETF源每日盘后刷新；相同资金交易日只冻一次，原EXP-0011旧事件不自动重开。新模型优先五日还在跌的抗跌股，浅跌与深跌两组同源纸面竞争；至少8个独立已成熟10日配对事件后自动按扣费净超额选择下一次默认组。资金主比值缺分母保留NULL，份额净申购辅助发现不因此停机。完整实现见[EXP-0012](wiki/experiments/EXP-0012-four-etf-autonomous-event-loop.md)、[路由](national_team/event_router_v5.py)、[选股](national_team/left_entry_v5.py)、[事件Actions](.github/workflows/national-team-event-router-v5.yml)、[收益Actions](.github/workflows/national-team-left-outcomes-v5.yml)，实际通过与收益以新SHA真实Actions和不可改写记录为准。

## 2026-11-01 用户最新想法：**机会优先、主动试错、不要过度防御**（此后研究最高取向）

**用户要求：要在A股下跌时，通过原始国家队相关沪深300ETF资金指标寻找大资金低位承接，不是在涨完后追突破。只要历史证据有50%以上的机会，允许在独立小仓位纸面账户大胆试；不要再用层层均线/放量/高置信度条件把机会全部挡成空仓。** 此为研究和纸面试错准入取向，非宣称已经测出个股未来赢钱概率，更非自动券商授权。

- **资金第一、股价第二**：固定510300、510310、510330、159919的基金规模/沪深300**真实普通流通市值**占比及其变化仍是第一指标，自由流通口径另列；份额×NAV净申赎、连续逆势申购是确认线索。官方同日日度市值分母尚缺，主比值必须NULL，但**不停止基于真实四ETF份额代理的观察/低位纸面研究**，且不能冒名国家队真实账户。
- **跌中找没涨的**：把“还在跌、但比沪深300抗跌／贴近成本区”的未反应股放在同等甚至优先观察位置；“已缓涨2%—3%”单列一档；突破高位和追涨股单列对照。对于研究排行榜，MA20/MA60、十日新高、1.2倍放量、ADV20、上市日龄、相对强度等非真实性条件优先作**可见标签/加权排序**，**禁止未证实增益就逐层硬否决**。
- **区分三层，别混成一堆关卡**：①机会观察：数据部分缺失仍展示有源的排名及覆盖缺口；②50%历史信号允许F1左侧/F2确认**小额纸面试错**，记录亏损和S0（510300）/N反事实；③实际可成交与收益证明：保留首次公开时钟、四ETF不能混三只、停牌涨跌停、T+1、100股整手、手续费、账户总风险、不可回写记录。必要证据边界只约束**真实成交/盈利宣称**，不应抹掉观察名单。
- **后续改码准则**：任何新硬筛必须解释其可检验的提升、导致漏掉多少机会；优先运行可见的低位分组与前瞻对照，而不是增加一层“确保止跌”。历史≥50%是用户允许**试验**的阈值，不是要求每只候选出现被伪造的概率。
- **已证实的过度防御诊断**：在[2026-11-01源码审查](wiki/audits/AUD-2026-11-01-opportunity-first-overdefense.md)里，A2/旧短线叠MA20/MA60/10日突破/1.2倍量能；B仍需站上MA20且开盘不低开；旧完整PCF选股缺一只股票快照便全局失败。**V4本身也有方向性问题**：150股真实数据中30只通过低位筛选，14只近5日未涨或在跌，首个却排第17；因优先强相对收益而选出5日已经+2.91%的600016及+2.55%的600019。**确实没有充分优先最初目标“刀还在落”的股票。**
- **版本边界**：上述是用户新的长期研究优先级和代码审查结论，**不回写**旧A2/B、EXP-0011的11/01 600016/600019冻结、已有测试/收益。将“未涨优先”的新排名另立版本、事前锁定，再与V4同源比较。首先观察真实5/10/20日费用后是否比S0有肉，而不是再把关卡堆高。

## 2026-11-01 EXP-0011：50%即启动低位跟随纸面试错（最新执行研究）

- 用户拍板：**不再以60%作为研究启动线；历史5日方向胜率≥50%即可开始小仓位纸面试错**。真实四ETF份额代理31/59=52.54%通过研究准入；同样10日28/59=47.46%、20日24/58=41.38%并未达50%，且5日比普通跌市对照只高2.54百分点。**不是个股盈利概率。**
- [独立EXP-0011协议](wiki/experiments/EXP-0011-fifty-percent-low-left-paper-pilot.md) · [F1/F2低位筛选与纸面尺寸](national_team/left_entry_v4.py) · [150股真实OHLC采集](scripts/run_national_team_left_entry_v4.py) · [自动化来源冻结](https://github.com/lican1213/a-share-momentum-runner/blob/cb1e589a80b3ae704edb53bbc9a836ef120d6f97/.github/workflows/national-team-left-entry-v4.yml)。F1最多两股、合计初始敞口≤1万元，F2等待3日弱确认；旧A2/B冻结一字不动。
- **现阶段仅候选冻结，不是纸面已买入：** 2026-10-30最新完整四ETF信号+10月26日去重簇，下一首个实际可交易时点才能尝试；首批看历史源回放真实5日50%准入，后续检验10日扣费后相对510300及无资金对照的净超额。原头部ETF/沪深300真实流通市值比例仍因缺分母为NULL；真实国家队主体每日买入未知。
- 后续自动化也已经编码：[F1/F2前瞻纸面日线跟踪](national_team/left_entry_outcomes.py) · [日线采集](scripts/track_national_team_left_entry_v4.py) · [每工作日盘后自动化](.github/workflows/national-team-left-outcomes-v4.yml)。与510300同一开盘时点比较、3/5/10/20日扣费后收益；未到期收益保持NULL，日线开盘价只是模拟情景并非可成交订单。

- [**首轮真实V4数据冻结 #41283487731成功**](https://github.com/lican1213/a-share-momentum-runner/actions/runs/41283487731)：[不可改写记录](records/national_team_left_entry/2026-11-01/41283487731-a1.json)150/150股票OHLC、30低位合格；锁定600016（3.54元/5日+2.91%/1300股）及600019（6.03元/+2.55%/700股）昨收试算共8823元，**尚未买入**；对应SHA`1027c608`的[全库241 PASS #41283487764](https://github.com/lican1213/a-share-momentum-runner/actions/runs/41283487764)，[Wiki PASS #41283487760](https://github.com/lican1213/a-share-momentum-runner/actions/runs/41283487760)。

## 2026-11-01 V3最终工程验收（最新验证标记）

- **源码SHA `16828ce8770084295a0da264c28f8964bcf65d61`**：[V3源回放#41281158666成功](https://github.com/lican1213/a-share-momentum-runner/actions/runs/41281158666)（[全量源哈希与新增74日价格](records/national_team_v3/2026-11-01/41281158666-a1.json)，东财受限后腾讯备用源成功）；[同SHA全库#41281158714成功](https://github.com/lican1213/a-share-momentum-runner/actions/runs/41281158714) **228 passed，Wiki 41页无断链**；[原四ETF专项#41281158654成功](https://github.com/lican1213/a-share-momentum-runner/actions/runs/41281158654)。
- 真实延伸至2026-10-30，5/10/20日指数方向份额代理 **52.54% / 47.46% / 41.38%**，下跌基准50.00% /47.87% /38.71%。原真实AUM/CSI300流通市值分母尚无日度记录：原主覆盖率0可算日，**不可称60%净收益策略通过**。细节和负例见[EXP-0010](wiki/experiments/EXP-0010-v3-four-etf-coverage-replay.md)。

## 2026-11-01 V3已衔接10月30日行情：主结论和真实运行

- [EXP-0010最新追加：截止10月30日的源实跑与失败事件](wiki/experiments/EXP-0010-v3-four-etf-coverage-replay.md) · [实际Actions 41280867133](https://github.com/lican1213/a-share-momentum-runner/actions/runs/41280867133) · [最新原始JSON记录](records/national_team_v3/2026-11-01/41280867133-a1.json)，回放源码SHA `9d23a12a8c3110fce52db8cf8b87b905a4b11fb9`。
- 东财沪深300 K线与既有历史CSV重叠10交易日成功对齐，补入74个交易日至**2026-10-30**。四ETF份额代理去重60簇，5日**31/59=52.5%**、10日**28/59=47.5%**、20日**24/58=41.4%**；同样数据范围纯下跌对照分别50.0%、47.9%、38.7%。10月9日事件5日−2.89%、10日−5.29%属失败例；10月26日再次触发但未到期。
- 原始**四ETF AUM／沪深300普通流通市值**仍是主指标：NAV和份额交集已有1262个交易日，**官方日度市值分母0日、主覆盖率有效历史事件0**，不冒充国家队法人账户买入或60%净超额；下一P0补[真实分母数据](data/national_team/csi300_float_mv.csv)。旧A2/B原始冻结不变，券商开关OFF。

## 2026-11-01 V3 P0＋P1已进入可复算代码和公开源CI阶段

- [EXP-0010：原四ETF真实覆盖率主指标+5/10/20日历史事件引擎](wiki/experiments/EXP-0010-v3-four-etf-coverage-replay.md) · [纯计算](national_team/coverage_v3.py) · [CSV真实市值契约](data/national_team/csi300_float_mv.csv) · [公开源回放Actions](.github/workflows/national-team-v3-replay.yml) · [8组对抗反例](tests/test_national_team_coverage_v3.py)。
- 份额代理指数方向研究已经有[EXP-0009初测](wiki/experiments/EXP-0009-four-etf-share-proxy-60pct-historical-pilot.md)的5日56.6%、10日49.1%；V3从公开源**重新独立运行**，并输出普通流通和自由流通双比值的逐日空值、完整事件、到期/未到期5/10/20日收益、年度切片及来源哈希。历史ETF份额/净值首次公开时刻和真实逐日流通市值仍是有效性缺口，**不得用任意市值填充来“完成”60%**。
- 历史V3回放已由[run 41280606518](https://github.com/lican1213/a-share-momentum-runner/actions/runs/41280606518)在源码SHA `c6527b0746`真实运行并永久留证，5/10/20日份额代理命中55.6%/50.0%/44.4%；原覆盖率市值分母仍缺失、该指标没有验证。最终全库G0应继续核对最新SHA，详细条件见[EXP-0010](wiki/experiments/EXP-0010-v3-four-etf-coverage-replay.md)和[Actions](https://github.com/lican1213/a-share-momentum-runner/actions/workflows/national-team-v3-replay.yml)后续填写；旧A2/B G1原件不动，券商信号仍OFF。

## 2026-11-01 原始国家队覆盖率指标回归第一位、2021—2026历史初测

- **指标纠偏**：[ADR-0006](wiki/decisions/ADR-0006-coverage-ratio-primary.md)明确固定四ETF（510300/510310/510330/159919）**基金AUM÷沪深300普通流通市值**及自由流通版本为判断疑似国家队资金覆盖的**第一指标**，每日净份额×NAV为辅助解释资金进出；绝不拿净申购取代占比或把基金全份额当国家队账户成交。
- **10月真实源历史事件**：[EXP-0008：11个连续正净申购日/7个下跌日完整事件台账](wiki/experiments/EXP-0008-original-coverage-ratio-and-october-flow-event-ledger.md)。10/15—10/29四ETF净申购代理累计+1371.23亿元，10/14—10/29沪深300-4.17%，四ETF估算AUM 2255.36→3516.03亿元，指数调整足迹代理100→162.68；2026-10月真实流通市值分母尚缺，**足迹不等于真实覆盖率**。
- **已经实算历史初测**：[EXP-0009：2021—2026四ETF份额增长代理60%命中检验](wiki/experiments/EXP-0009-four-etf-share-proxy-60pct-historical-pilot.md)。公开历史缓存×沪深300收盘1156个交集完整日期，53独立事件簇；T+2收盘入场代理后5日方向30/53=56.6%、10日26/53=49.1%。与只看指数下跌日的53.5%/50.0%对照相比，**不足以证明稳定60%，尤其10日无优势**；这不是原覆盖率模型、也不是股票净收益。
- **P0下一步**：补真实2026-10日度沪深300普通/自由流通市值和历史四ETF NAV/份额折算；以覆盖率为主重新跑回测，并比较F1/F2低位股与510300及纯抗跌股。历史结果、失败案例保留，不改变旧A2/B冻结或券商信号。

## 2026-10-31 国家队逆势承接—低位跟随研究方案（计划已归档，未上线）

- **用户目标再次明确**：最初固定四ETF入金/出金指标继续作为疑似国家队/大机构入场的**主触发器**；希望在市场仍下跌、“刀正在落”时观察资金逆势承接并低位跟随，而非把A2 10日突破高价股当抄底。
- [**EXP-0007完整预注册计划**](wiki/experiments/EXP-0007-flow-absorption-low-entry-plan.md) · [**ADR-0005研究取向决策**](wiki/decisions/ADR-0005-low-entry-research.md) · [原始四ETF公式](wiki/data/original-four-etf-indicator.md)；审阅7个GitHub案例（ETF资金、机构披露、RQAlpha、Qlib、真实Forward冻结等），记录具体可借鉴与不可照搬之处。
- 拟独立F1“左侧抗跌滞涨”与F2“3日内低位弱确认”，对照S0直接510300、原A2/B动量及无资金事件的普通抗跌组。首要检验10日费用后净超额，保留5/20日、可成交/回撤及失败样本。
- **当前仅冻结方案**：没有实现F1/F2、没有新预测或买单，旧2026-10-30 A2/B冻结、执行门槛、代码参数和历史run全不变。核心四ETF全体净申购≠汇金本人持仓变化；新实验不赋予交易授权。

## 2026-10-30 第二轮R1—R5最终软件G0通过（之后G2/G3/G4未成熟）

- [原始5反例与修复完成审计](wiki/audits/AUD-2026-10-30-round2-independent-redteam.md)：[合并main 7ef5da1cd725](https://github.com/lican1213/a-share-momentum-runner/commit/7ef5da1cd725a8384a3f730ffdd8d454a49067ca)，[main同SHA全量Run 41058487212](https://github.com/lican1213/a-share-momentum-runner/actions/runs/41058487212) `216 passed` / Wiki 35页PASS。A2[41058487108](https://github.com/lican1213/a-share-momentum-runner/actions/runs/41058487108)与B[41058486901](https://github.com/lican1213/a-share-momentum-runner/actions/runs/41058486901)同SHA真实重跑均`EXISTING_FREEZE_UNCHANGED`、无业务错误。旧10月30日原始冻结未改写。R1未知入场决策账本、R2资金事件跨日去重、R3分支身份恢复、R4 14:50分钟标签时间语义、R5 V2未知不算超额。**软件G0=PASS，G2/G3/G4未到期；不改变选股参数、不授权真实券商交易。**

## 2026-10-30 第二轮独立红队审计（优先级覆盖之前“全库206 PASS”的结论）

- [**第二轮5缺陷与真实修复范围**](wiki/audits/AUD-2026-10-30-round2-independent-redteam.md) · [修复PR #5](https://github.com/lican1213/a-share-momentum-runner/pull/5) · [当前状态](wiki/current-status.md) · [独立反例](tests/test_audit2_independent_redteam.py)。原`88dfa97dac20`五个新反例失败，不能用既有206个旧通过宣布执行层完成。
- R1：历史入场未知须留下不可回写`ENTRY_DATA_UNKNOWN`决策并阻断后续资金，显式`ENTRY_EXPIRED`独立证据方可停止阻断；R2：完整/部分冻结共用funding_day事件唯一性；R3：已冻结的是整个S1/S2分支，恢复不补第二只同分支；R4：14:50固定退出必须区分分钟BAR_START/BAR_END且ETF同步；R5：V2缺股票数据不得作为现金算跑赢510300。
- 不调MA/ATR/仓位参数，不覆盖10月30日两份原始G1冻结，不编造11月2日尚未发生的模拟成交。**第二轮G0仅由本轮新SHA的全库Actions与新测试验证，原206次历史测试是基线，不是第二轮结论。** G2/G3/G4继续待真实数据。

## 2026-10-30 全仓库最终G0：206项PASS、Wiki 34页PASS

- [全库Gate实际run 41045697242](https://github.com/lican1213/a-share-momentum-runner/actions/runs/41045697242) 基于`9b0a78ebf807`（仅新增[全量Gate工作流](.github/workflows/national-team-p0-full-gate.yml)，原引擎代码仍为`543f6dacaac5`）：真实安装项目依赖后执行`python -m pytest -q` **206 passed**，`python scripts/wiki_lint.py` **34页、ID唯一、内部链接全部有效**。G0测试完整覆盖本轮修复；此前182项指标专项和60项短线专项也已独立通过。
- **G1盘后首次合法冻结**依旧以[当前状态](wiki/current-status.md)两份原始JSON为准。**G2/G3/G4仍未验证、无模拟成交、无券商订单**；历史冻结不随新修复代码重新生成。

## 2026-10-30 19:00后优先级：短线执行红队四项P0修复（参数不变）

- [**唯一当前状态**](wiki/current-status.md) · [执行层四P0审计](wiki/audits/AUD-2026-10-30-short-ab-execution-closure.md) · [当前引擎](national_team/short_ab_engine.py) · [对抗集成测试](tests/test_national_team_short_ab_engine.py) · [待办](wiki/open-questions.md)。后续Agent一律先核对新run及本页，AGENTS/EXP-0006已同步。
- P0数据未知→诊断可重试且不消耗ETF事件；合法空仓与真实选股冻结不同；已完整核验的S1/S2可各自独立锁定，其余臂晚间重试不覆盖；分钟验证必须无缺口/午休伪造/重复；T+1/2检查到15:00而T+3按14:50；跨资金事件读取不可回写entry/exit账本，不重新分配整套3万元。
- **真实G1已通过**：A2冻结源[41044087760](records/national_team_short_ab/freezes/A2/2026-10-30.json)对应SHA`40640bb97e4b`，选601166/601919；B冻结源[41044087791](records/national_team_short_ab/freezes/B/2026-10-30.json)同SHA，选601825/600309/600000。两者10/10行情已验证，冻结日2026-10-30，计划首次执行日2026-11-02。**这一事实不能升级为已模拟买入**，且后续修复引擎版本不能改写旧冻。
- 新执行修复的G0必须看**最新SHA匹配Actions**；G2实际入场、G3完整分钟退出和S0同时间ETF配对、G4成熟样本净超额，仍未达到。全程0笔真实券商订单。

## 2026-10-30 16:56 最终源码/数据源对抗审计记录

- **源码验收基线**：[`51aeffcd720b`](https://github.com/lican1213/a-share-momentum-runner/commit/51aeffcd720bffa4571a0727c3d34be677764df2)；综合审计 [Run 41029766486](https://github.com/lican1213/a-share-momentum-runner/actions/runs/41029766486) 163 passed，A2 [Run 41029766667](https://github.com/lican1213/a-share-momentum-runner/actions/runs/41029766667) 41 passed，B [Run 41029766609](https://github.com/lican1213/a-share-momentum-runner/actions/runs/41029766609) 41 passed。软件G0通过，不等于交易完成。
- **最后一次实源预检**：[Run 41029766462](https://github.com/lican1213/a-share-momentum-runner/actions/runs/41029766462) · [归档证据](records/national_team_short_ab/probes/2026-10-30/41029766462-a1.json)，16:56北京时间。510300 10月30日收盘4.065，来源为新浪ETF截至10月29日日线＋同标的10月30日完整到15:00的实际1分钟数据，证据哈希已归档；上交所主板证券名册成功；10个原V2候选中**9个本轮真实日线验证通过**，600000（浦发银行）本轮新浪请求超时而东方财富仍熔断，不能当作技术指标筛选淘汰；510300/601825/600309三组分钟抽查通过。
- **预检信号不作交易**：当轮指标A2=3只、B=6只，尚未执行整手数量、每股/组合预算及次交易日09:30开盘限制。早一轮 [Run 41029341126](https://github.com/lican1213/a-share-momentum-runner/actions/runs/41029341126) 10/10数据通过、A2=3只、B=7只；两轮差异来自600000单股间歇性数据超时，不允许事后补当日入场。
- **下一验证关口**：G1：2026-10-30 17:30后至23:59:59当日正式交易日冻结；预定18:15、20:15、22:15自动尝试；G2：2026-11-02 09:25前Git提交不可回写冻结；G3：11月2日真实开盘后OHLC纸面入场及T+1到T+3逐分钟止盈止损，与510300同期配对，费用后考察超额。2026-10-30 16:56时冻结=0、模拟成交=0、券商订单=0。失败必须以源错误或规则拒绝记录，不回填过往交易。
- **文档链路**：[对抗审计](wiki/audits/AUD-2026-10-30-short-ab-execution-closure.md) · [A2/B引擎](national_team/short_ab_engine.py) · [只读源预检](national_team/short_probe.py) · [测试](tests/test_national_team_short_ab_engine.py) · [预检工作流](https://github.com/lican1213/a-share-momentum-runner/blob/cb1e589a80b3ae704edb53bbc9a836ef120d6f97/.github/workflows/national-team-short-probe.yml)。

## 2026-10-30 16:52实际行情验收：软件G0通过，市场冻结G1待18:15

- [实际Run 41029341126](records/national_team_short_ab/probes/2026-10-30/41029341126-a1.json)：当日510300收盘4.065；原V2十只股票当日日线10/10；上交所主板名册与3只真实1分钟源抽查均通过。ETF完整资金因子为10月29日全四只+87.42亿元（全持有人净份额×NAV），不是汇金当日成交。A2日线指标通过601919、601166、600519，B通过601825、600309、600000、601919、601166、600519、601838；后续整手、预算、风险和次交易日开盘仍可拒绝。
- A2/B代码与CI源已修复并走过远端真实Actions；严格的冻结和配对纸面模拟最早需要10月30日17:30后首次真实冻结，下一交易日11月2日09:25前Git归档证据。实盘券商下单0，不补记10月30日买入；真实14:50出场需独立1分钟行情。

## 2026-10-30 P0真实行情源回退：预检证明东方财富push2限流

- [16:37实际GitHub预检](records/national_team_short_ab/probes/2026-10-30/41027686611-a1.json) 已确认完整四ETF 10月29日+87.42亿元，510300当天日线可得，但10只股票全因东方财富push2限流未能取得真实日线，证券名称列表连接被重置，样本分钟行情同样受限。原因是源可用性，并不能断定选股指标全部不合格。
- 新引擎以新浪无复权真实股票日线、上交所主板证券名册及新浪真实1分钟为优先源，东方财富二级备用且触发限流后单运行熔断；510300日线保留原东方财富优先并用新浪备份。冻结、止损及收益仍按原严格时序与核对条款，不得把数据源修复称为已验证纸面买入。

## 2026-10-30 盘后冻结前16:40行情可达性预检（不产生交易）

- [只读探针](national_team/short_probe.py) · [16:40独立Actions](https://github.com/lican1213/a-share-momentum-runner/blob/cb1e589a80b3ae704edb53bbc9a836ef120d6f97/.github/workflows/national-team-short-probe.yml) · [源故障与测试](tests/test_national_team_short_probe.py)。盘后预读当天真实10只股票/510300日线、归档四ETF及少量真实分钟行情，写入 `records/national_team_short_ab/probes/`，无冻结、无模拟入场、无券商订单；不允许把预检指标冒充正式A2/B首次冻结。

## 2026-10-30 执行闭环P0修复（待实盘行情/远端Actions逐级验收）

- [闭环审计](wiki/audits/AUD-2026-10-30-short-ab-execution-closure.md)：逐只保留10个原V2候选的过滤值、拒绝原因、数据源错误；高排名行情未知不伪装成筛选淘汰。A2/B原买卖参数不变。
- 纸面交易独立不可回写 `records/national_team_short_ab/ledger/{entries,exits}/{A2,B}/` 锁定初始价格/数量/止损和同期510300退出证据；复算漂移直接阻断。CI通过不等于G1真实盘后冻结、G2准时归档或G3实际纸面盈亏。

# MOC — 国家队资金跟踪与跟随收益研究第二大脑

## 2026-10-30 开源对照与真实CI红队闭环（A/B短线）

- **[专项对抗审计与开源对照](wiki/audits/AUD-2026-10-30-short-ab-open-source-e2e.md)**：参考 [VeighNa PaperAccount](https://github.com/vnpy/vnpy_paperaccount)、[Zipline](https://github.com/quantopian/zipline/blob/master/zipline/finance/slippage.py) 与 [Backtesting.py](https://github.com/kernc/backtesting.py)，吸收委托/模拟成交/持仓分离、时间事件驱动防未来、滑点费用与止盈止损保守顺序等原则；GitHub Actions 设置 `queue: max` 避免多次推送取消等待中的归档任务。
- **已用真实GitHub Actions定位并修复P0**：曾有25项PASS、1项FAIL（次日上午00:55冻结被误放行）；修复 `execution_gate` 限定冻结创建日期必须与当日收盘日期相同。测试失败后旧CI仍`git add`不存在记录路径造成无关二次错误，工作流已修复。旧四ETF原报告测试硬编码10月27日，被后续完整10月28日有效记录推翻，改成基于源日期和真实金额的验证，并正确阻止15:15读取16:26未来才冻结的事件。
- **继续增强业务规则**：B2突破必须等1分钟信号bar结束，下一分钟才能模拟入场；同一个四ETF资金事件日不能跨多天重复创造股票交易；净赎回是正常`NO_POSITIVE_CORE_FOUR_FLOW`现金决策而不是数据错误。新增全链路合成复现实验（原股票池→行情指标→两个独立冻结账本→同日重试→午夜失败）及较严格的可比ETF分钟、日期哈希检验。
- **验收分层**：G0代码/CI成功可通过实际Actions核验；G1要求2026-10-30或后续实际交易日盘后首次可得真实行情与四ETF正向资金成功写入不可回写冻结文件；G2要求Git归档早于次交易日09:25；G3用可验证T+1/T+3真实分钟行情情景与同分钟510300配对；G4检验30+真实前瞻纸面交易是否有净超额。**G0绿灯不能替代G1–G4**。

## 2026-10-30 P0 修复：EXP-0005-A2 / EXP-0006-B 双版本前瞻纸面交易

- **旧A原件未改写**：[EXP-0005](wiki/experiments/EXP-0005-national-team-one-week-paper-pilot.md) 2026-10-29盘后未产生可验证冻结文件，2026-10-30 09:30**不得回填**，历史Workflow只保留手动审计，[P0问题 #4](https://github.com/lican1213/a-share-momentum-runner/issues/4)记录原因和缺口。
- **A2修复方案**：[EXP-0005-A2](wiki/experiments/EXP-0005-A2-prospective-freeze-recovery.md)、[共用引擎](national_team/short_ab_engine.py)、[A2独立Actions](.github/workflows/national-team-short-a2.yml)：每交易日17:30以后盘后冻结**当天**数据，18:15/20:15/22:15定时重试，首个有效JSON仅创建一次；午夜后任务运行不倒签，次日开盘只能交易前夜已冻结记录；保持A原规则、3万元模拟现金、最多1万元首批持仓、每笔预算风险≤150元。
- **B组积极模型真正部署**：[EXP-0006](wiki/experiments/EXP-0006-national-team-aggressive-paper-ab.md)、[B独立Actions](.github/workflows/national-team-short-b.yml)：取消MA60/10日突破/放量硬门槛，保留MA20、20日RS>0、ADV20≥5000万元；B1开盘0%—3%涨幅情景与B2 10:31—11:30有可比分钟历史的突破区分，最多2万元/3只、单笔≤150元风险。不允许使用后见之明替换十只原冻结候选。
- **验收测试**：[A2/B对抗回归](tests/test_national_team_short_ab_engine.py)含午夜窗口、冻结哈希篡改、二次运行幂等、A/B账本隔离、入场限制、金额风险、B2分钟信号、T+1止损优先、真实四ETF来源时序及同分钟510300配对；Actions会执行pytest，并从实际捕获行情冻结至`records/national_team_short_ab/freezes/{A2,B}/`、逐次留档至`records/national_team_short_ab/runs/{A2,B}/`。业务失败必须让Actions失败，但即使失败也尝试写回诊断记录。
- **当前真实验收边界**：上述是GitHub源代码与工作流**已部署**，不等于已有新run实际完成、次日成交或盈利。需核对第一条成功Actions的RUN_ID、SHA、完成日志、源原件与冻结JSON；如未成功，报`NO_VERIFIED_PAPER_ENTRY`，不能因为测试通过就报告股票收益。初始实盘订单0笔。原V2的5/10/20日独立评价保持不变。

## 2026-10-29 EXP-0005：短线一周严格纸面试验（尚未有可信成交或收益）

- **[已冻结试验协议](wiki/experiments/EXP-0005-national-team-one-week-paper-pilot.md)**：2026-10-29午间冻结；3万元模拟账户、最多1万元首批投入、S1/S2各最多一只、100股整数手、单笔初始含成本风险≤150元；不许用2026-10-29已过去的09:30回填买入。V2原5/10/20交易日研究保持独立。
- **[专用纸面试验程序](national_team/short_paper_pilot.py)**、[定时执行任务](https://github.com/lican1213/a-share-momentum-runner/blob/cb1e589a80b3ae704edb53bbc9a836ef120d6f97/.github/workflows/national-team-short-paper-week.yml)及[对抗测试](tests/test_national_team_short_pilot.py)：从确认行情计算MA/突破/ATR、价格与整数手约束，情景性次交易日开盘入场，T+1至T+3固定出场规则，14:50必须有分钟行情才能记时间退出，和510300同起点对照；GitHub Actions工作日18:15采集并试图保存不可回写审计记录。**文件已部署≠Actions实际运行/真实行情抓取/买入成功**，查证最新run、提交SHA及freeze记录后才可宣称启动。
- **初始状态**：0笔经核验的纸面成交、0笔真实成交、0元已证明收益；如果2026-10-29 17:30后冻结失败，就不得2026-10-30回填。2026-11-05晚间仅依据已持久化来源和真实已执行程序作阶段结论。

## 2026-10-29 B17 修复与验收进度

- **V2日报与V1历史分栏**：[报告编译代码](national_team/daily_report.py)从首次不可回写V2事件及对应策略JSON恢复S1/S2，避免将旧版V1 S2误当主模型；[最新日报](wiki/compiled/national_team_daily.md)已通过真实Wiki生成任务，显示V2 S2为600309/601919/600660/601012/601838，旧版600000/601816/601166/600519/000333单列历史。
- **成交情景修复**：[OHLC审慎过滤](national_team/ohlc_execution_guard.py)与[实际行情接入](national_team/live_paper_tracker.py)：此前仅依日成交量假设能按开盘价买/卖的缺陷，改为读取高低价、上一交易日收盘价；出现疑似一字涨停/跌停则按不可成交处理，并保留每条记录仅为OHLC情景、非真实券商成交的证据。
- **资金源改进**：[ETF采集](national_team/live_etf_sources.py)对上交所HTTP403启用本轮熔断，缩减无效重试，并增加按具体交易日的AKShare SSE后备采集；逐基金/日期保留来源哈希与冲突记录，不用未知份额填充。没有稳定的官方PCF、全部日期SSE/SZSE网络可达性尚不可被单元测试替代。
- **披露时点纠正**：[ETF定时采集](.github/workflows/national-team-live.yml)调整为北京时间每周二至周六09:15、[V2冻结](https://github.com/lican1213/a-share-momentum-runner/blob/cb1e589a80b3ae704edb53bbc9a836ef120d6f97/.github/workflows/national-team-strategy-v2.yml)调整为10:15，避免在官方每日份额未公布前将缺数误当新交易信号。源更新通常在T+1上午，见[Tushare数据文档](https://tushare.pro/document/2?doc_id=408)；具体日期必须依真实归档确认。
- **工程测试不是收益验证**：[118项通过的CI 40787840541](https://github.com/lican1213/a-share-momentum-runner/actions/runs/40787840541)已覆盖V2日报分流等回归，独立实盘成交和扣成本超额收益仍为OPEN。新增[二级份额规范化器](national_team/tushare_share_fallback.py)仅为待授权数据接口的单元适配基础，**尚未接入生产，绝不报告为已取得Tushare数据**。



**Agent starts here.** [操作规则](KNOWLEDGE.md) · [AGENTS入口](AGENTS.md) · [Wiki总索引](wiki/index.md) · [一页当前状态](wiki/compiled/briefing.md)

## B16：真实四ETF资金驱动的独立选股V2首次运行成功（2026-10-28）

- **[V2真实Github运行40719359363](https://github.com/lican1213/a-share-momentum-runner/actions/runs/40719359363)成功**：18项策略/评价对抗测试，2026-10-27完整四ETF真实净申赎代理+56.12亿元，2026-10-28实际150只股票样本（覆盖83.015%），同一数据源生成新版本两个前瞻冻结股票组合；源码 [strategy_v2.py](national_team/strategy_v2.py)，[EXP-0004完整协议](wiki/experiments/EXP-0004-four-etf-strategy-v2.md)。
- **[首次策略原始JSON](records/national_team_strategy/2026-10-28/40719359363-a1-v2.json)**、[两组首次冻结事件](records/national_team_events/2026-10-28/40719359363-a1-v2.json)：S1为601825/600000/601229/601166/600519；独立S2为600309/601919/600660/601012/601838。冻结首次可用策略时点2026-10-28 23:46（北京时间），资金底层交易日不是股票成交日。V2有[自动每日运行及Git原件归档](https://github.com/lican1213/a-share-momentum-runner/blob/cb1e589a80b3ae704edb53bbc9a836ef120d6f97/.github/workflows/national-team-strategy-v2.yml)。
- **结构限制必须传给后续Agent**：四ETF若仅用同一个CSI300权重代理，资金规模不会影响股票横截面排序，**ETF净申赎仅充当时间触发器**。真实PCF、2026法人主体身份与5/10/20日S1/S2相对直接持有510300的净超额收益还没有证实，真实交易授权依旧OFF。

## B14 最新事实：真实生产链路通过，旧汇金持仓被新总份额证伪

- **[真实生产通过 run 40710985962](https://github.com/lican1213/a-share-momentum-runner/actions/runs/40710985962)**：150股真实OHLC/ADV20，资金来源合并、S1/S2冻结校验、独立红队`RESEARCH_PRIOR_FOUR_CURRENT_PARTIAL_AUDITED`及**`ETF_SOURCE_RECORD_PERSISTED`写回全部成功；先前连续`cancelled`与Wiki同提交rebase冲突/未暂存文件失败已修复并列入测试。
- **[每日可读研究简报](wiki/compiled/national_team_daily.md)** 与[原始B14版本](records/national_team_daily/2026-10-28/40710985962-a1-v4.json)：10月27日完整四ETF+56.12亿元；10月28日仅沪市三ETF+16.71亿元（不混日）；股票150只、83.02%指数权重覆盖；S1/S2保持第一次冻结候选，尚未成熟净超额收益。
- **身份红队关键证伪**：2025年6月30日159919两家汇金法人合计持有354.98494985亿份，但[2026年6月30日整个基金总份额](data/national_team_holders/159919-2026H1-fund-total.json)仅约69.39216676亿份；**2025历史持仓不能延续为2026年有效仓位判断**。请独立核对份额折算与2026报告具体法人持仓，不能凭整个ETF份额变化证明某个国家队账户哪天卖出。身份一致性[测试](tests/test_national_team_stale_holder_total.py)与[日报模块](national_team/daily_report.py)已接入。
- 本轮`CI`和Wiki版本都真实验证。**实际ETF PCF仍未获取有效可核对明细**，股票映射仍是指数权重代理；5/10/20交易日样本外股票超额收益未验证，所以策略不标已盈利。

## B13 当前交付：不可回写证据→国家队身份→每日股票策略简报

**[B13对抗审计](wiki/audits/AUD-2026-10-28-e2e-release-gate.md)** · [持有人证据：159919的2024/2025中报](data/national_team_holders/159919-2024H1-2025H1.json) · [持仓变化校验](national_team/holder_evidence.py) · [资金与个股研究简报生成器](national_team/daily_report.py) · [原始运行证据与派生Wiki分离的任务](.github/workflows/national-team-wiki-sync.yml)。

真实股票研究已覆盖150只沪深300成分股（约83.015%的指数权重），两条S1/S2前瞻观察名单已经冻结，但5/10/20交易日尚未成熟。法定持仓已独立建立159919的2024/2025基线，**不能代替2026持仓和当日账户交易**。研究源/归因通过历史红队重放；最近生产运行曾因Wiki自动摘要同仓rebase冲突失败，现已经把不可变证据与派生索引分开，仍须匹配新完整生产run验收。**策略盈利没有获得可宣称的样本外正结果**。

## B11—B12 当前进展：真实四ETF → 股票候选 → 独立审计

**[E2E审计报告](wiki/audits/AUD-2026-10-28-e2e-release-gate.md)** · [四ETF真实来源](records/national_team_etf/2026-10-28/40702172792-a1.json) · [跨运行完整资金快照](records/national_team_merged/2026-10-28/40702572594-a1.json) · [30只真实股票观察排名](records/national_team_watch/2026-10-28/40702172792-a1.json) · [完整量化CI](https://github.com/lican1213/a-share-momentum-runner/actions/workflows/national-team-factors.yml) · [最新源采集Actions](https://github.com/lican1213/a-share-momentum-runner/actions/workflows/national-team-live.yml)

**已完成**：四只固定沪深300ETF的交易日份额及NAV、日/5日资金指标、SSE/SZSE相互备份与多run合并、CSI300正式指数权重及实际股票ADV20研究排名、S1/S2候选冻结与5/10/20日纸面评价器、基于真实落盘数据的独立红队重算及篡改失败测试。公开持仓身份与ETF实际PCF尚未贯通；当前股票排名是**指数权重研究代理**，不是国家队逐股订单。独立样本外盈利能力仍未得到验证。

**已完成B12**：[真实综合运行40706300084](https://github.com/lican1213/a-share-momentum-runner/actions/runs/40706300084)已成功生成150只股票研究排名（覆盖CSI300权重83.015%）、2026-10-28三沪ETF最新资金代理、两条冻结S1/S2纸面事件及独立审计留档。**最新10月28日缺159919**，最近完整四ETF为10月27日；双日期保留修复在[81项对抗回归CI 40707718330](https://github.com/lican1213/a-share-momentum-runner/actions/runs/40707718330)通过。完成的旧版运行不能替代新修复的综合生产验证。新[带超时SSE原始接口](national_team/sse_direct.py)已部署。

## 研究纪律纠偏：主动发现机会，不让数据缺口清空研究名单
**[研究主扫描器 opportunity_scan.py](national_team/opportunity_scan.py)**：已核实的部分ETF篮子、个股数据可以继续排序，完整列出覆盖比例与风险标签；资金净流出也产生撤退风险名单。停牌/ST等已明确不可交易者单列。历史上过于严格的[stock_selection.py](national_team/stock_selection.py)保留为全量证据审计版而非唯一研究入口。真正实盘订单另行验证，不阻断研究输出。

## 2026-10-28 对抗式审计结论与真实行情落地
**[P0/P1审计完整报告](wiki/audits/AUD-2026-10-28-red-team.md)** · **[真实ETF数据采集器](national_team/live_etf_sources.py)** · **[真实数据运行日志](https://github.com/lican1213/a-share-momentum-runner/actions/workflows/national-team-live.yml)** · **[前瞻配对收益计算](national_team/forward_evaluation.py)**

**阶段结论已由B11更新**：独立深交所按日期JSON接口已取得159919历史份额，四ETF份额/NAV和资金指标已真实计算；但国家队本人持仓核验、ETF真实PCF、成本后独立超额收益仍未完成。以顶部E2E审计和run证据为准。

## P0 策略核心：资金信号后如何选股、是否跑赢买ETF
**[ADR-0004 资金→股票映射与ETF基准](wiki/decisions/ADR-0004-stock-selection-after-flow.md)** · **[EXP-0003 S0 ETF基准 vs S1资金冲击 vs S2相对强度](wiki/experiments/EXP-0003-etf-to-stock.md)** · **[研究代码](national_team/stock_selection.py)**

**国家队资金进出指标是触发器，不是最终交易策略。** 从核心四ETF份额变化和披露持仓出发，按当时PCF/成分权重映射到股票，比较股票20日成交额与相对强度；最关键的盈利证据是公开信号之后5/10/20交易日是否持续跑赢低成本沪深300ETF。股票真实日线与指数权重代理排名已取得，但不能将其称为ETF真实PCF对应买单，也不能据此断言已经跑赢ETF。

## P0 原始四ETF入金/出金指标 + 国家队持仓联合追踪（2026-10-28恢复）
**[原始四ETF资金指标、5日强度及双市值覆盖率](wiki/data/original-four-etf-indicator.md)** · **[指标Python实现](national_team/core_flow_factors.py)** · **[ADR-0003整合决策](wiki/decisions/ADR-0003-national-team-pivot.md)**

原指标固定510300、510310、510330、159919；扩展九ETF作为横向比较，中央汇金等持有人披露用于低频身份确认，大盘状态用于风险过滤。**不能把ETF总净申购算成汇金当日买入。** 原三日追涨仅作旧实验，不是模型中心。

## P0 现行唯一主线（2026-10-28明确纠偏）
**[ADR-0003 国家队跟踪重定向](wiki/decisions/ADR-0003-national-team-pivot.md)** · **[国家队ETF官方数据MVP Issue #3](https://github.com/lican1213/a-share-momentum-runner/issues/3)**

**主要目标：从公开披露确认国家队主体持仓、监测相关ETF的实际份额净申赎，研究在信号首次公开可得之后跟随能否盈利。**

原三日突破策略、45笔历史回放、H01研究全部作为**旧实验/历史证据**保留，不再是主线，停止无目的优化。ETF份额流入只能说明该ETF全市场净申购，不能直接声称中央汇金当天买入。无经核验的真实交易数据则不发可执行指令。

## 1. 当前项目与安全边界
- [当前结论 / 研究架构](wiki/overview.md)
- [模型版本台账及状态](wiki/models/registry.md)
- [当前重大未完成问题](wiki/open-questions.md)
- [发布门槛 Issue #1](https://github.com/lican1213/a-share-momentum-runner/issues/1) · [改善路线 Issue #2](https://github.com/lican1213/a-share-momentum-runner/issues/2)

## 2. 证据与复现
- [运行记录自动索引](wiki/indices/runs.md)（按实际 `records/` 重建）
- [代码提交索引](wiki/indices/commits.md)（按 Git 提交重建）
- [数据口径、时间戳、成交假设](wiki/data/contracts.md)
- [原始逐次运行 JSON](records/) · [GitHub Actions](https://github.com/lican1213/a-share-momentum-runner/actions)
- [数据源 / 项目参考](wiki/sources/catalog.md)

## 3. 研究、升级与失败
- [EXP-0001 原始三日策略与退出归因](wiki/experiments/EXP-0001-baseline.md)
- [EXP-0002 H01 双指数趋势过滤](wiki/experiments/EXP-0002-regime.md)
- [ADR-0001 Research-only 决策](wiki/decisions/ADR-0001-no-trade.md)
- [ADR-0002 数据证据与失败关闭](wiki/decisions/ADR-0002-evidence.md)
- [INC-0001 初次部署、403、接口与QuantStats错误](wiki/incidents/INC-0001-bootstrapping.md)
- [CTR-0001 被证伪的原因诊断与相互矛盾的结论](wiki/contradictions/CTR-0001.md)
- [维护时间日志](wiki/log.md)

## 4. 后续Agent操作
- [交接指南（接手必读）](wiki/operations/handoff.md)
- [MOC/Wiki维护规范](KNOWLEDGE.md)
- [Claude Code入口](CLAUDE.md) · [Gemini CLI入口](GEMINI.md) · [GitHub Copilot入口](.github/copilot-instructions.md)
- [实验模板](wiki/templates/experiment.md) · [决策模板](wiki/templates/decision.md)
- [GitHub连接器部署Skill](skills/github-connector-write-deploy/SKILL.md)
- `python scripts/wiki_lint.py` 与 `python -m pytest -q`

**当次记录可审计 ≠ 模型有效 ≠ 实盘交易已执行。** 最近可核实的研究性运行： [run 40685553957](records/2026-10-28/close/40685553957-a1.json)，16项测试通过；45笔基于真实行情的**假设成交回放**仍为负期望，H01过滤后也仍为负。当前仓库没有任何已授权的可执行买点。
