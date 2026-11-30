---
id: COMPILED-BRIEFING
type: overview
status: maintained
updated: 2026-11-30
---
# 国家队资金→成分股研究 Agent 最新证据简报

[根MOC](../../MOC.md) · [国家队所有实跑记录](../indices/national-team.md) · [模型演进](../models/registry.md) · [红队审计](../audits/AUD-2026-10-28-e2e-release-gate.md)

**主线：法定主体低频披露与四沪深300ETF高频资金代理分开 → V3资金观察 → V5四组纸面账户与同额510300对照；旧S1/S2仅历史。**

- 最新ETF源采集尝试：[run 46394017519](../../records/national_team_etf/2026-11-30/46394017519-a1.json)；状态 `FOUR_ETF_FACTOR_OBSERVED_AFTER_CAPTURE_NOT_HISTORICAL_PIT`；日期 2026-11-30。
- 最近完整四ETF份额/NAV研究归档：[run 46394017519](../../records/national_team_merged/2026-11-30/46394017519-a1.json)；状态 `FULL_FOUR_ETF_SHARES_NAV_OBSERVED_RESEARCH`；日期 2026-11-30。
- 最近完整基金资金研究日：**2026-11-27**；合计当日净份额×NAV代理 **9319549500.000000 元**；这不是汇金个人账户当日买入。
- 最近完整5日资金强度：**0.07405225015255676434445890538**；基金NAV尚需发行人原件复核、份额拆并需独立验证；极值应标异常而非直接买点。
- 最新部分资金：[原件](../../records/national_team_merged/2026-11-30/46394017519-a1.json)；交易日区间 ['2026-11-26', '2026-11-27']；覆盖 3/4；净份额×NAV代理 8292642300.000000 元；不得补成四只完整资金或归因于汇金。
- 最近真实指数权重代理股票观察名单：[run 46394017519](../../records/national_team_watch/2026-11-30/46394017519-a1.json)；状态 `INDEX_PROXY_RESEARCH_WATCHLIST`；日期 2026-11-27。
- 最新实测股票样本数：**139**；指数权重覆盖约 **0.82681**；指数权重非ETF真实PCF，且未证明个股跟随收益。

**当前研究执行主线：V3资金 → V5路由 → 连续模拟盘；旧V2/A2/B仅历史归档。**
- V3最新回放：[run 46395104301-a1](../../records/national_team_v3/2026-11-30/46395104301-a1.json)；状态 `NO_STATUS_FIELD`；日期 2026-11-30。
- V5最新事件路由：[run 46395216891-a1](../../records/national_team_router/2026-11-30/46395216891-a1.json)；状态 `WAIT_LATEST_SESSION_EVIDENCE`；日期 2026-11-30。
- V5最近不可回写冻结：[run 45877116883-a1](../../records/national_team_left_entry_v5/2026-11-27/45877116883-a1.json)；状态 `NO_STATUS_FIELD`；日期 2026-11-27。
- V5最新独立前瞻路径：[run 46395553637-a1](../../records/national_team_left_outcomes_v5/2026-11-30/46395553637-a1.json)；状态 `NO_STATUS_FIELD`；日期 2026-11-30。
- V5最新模拟账本：[run 46395553637-a1](../../records/national_team_paper_accounts_v5/2026-11-30/46395553637-a1.json)；状态 `NO_STATUS_FIELD`；日期 2026-11-30。
- 指数交易日 2026-11-30；最新完整四份额日 2026-11-27；普通覆盖率有效日 25，历史PIT核验日 0；最新分母采集 SOURCE_UNAVAILABLE；当前ratio=None。
- 资金观察交易日 2026-11-30；路由 WAIT_LATEST_SESSION_EVIDENCE；资金模式 SHARE_PROXY；同额成熟10日独立簇 1/8；默认组 SHALLOW_DIP。
- 路由首次观察 2026-11-30T17:58:12.828886+08:00；单日/五日研究代理 None/None 元；指数五日收益 0.0394185367924027；此口径与交易所完整份额/NAV分别展示。
- 政策—资金共振：NO_RECENT_SUPPORT_POLICY；来源健康 PARTIAL；匹配事件 []。
- EXP-0017 新规则10日成熟簇：早期 0、追涨 0；未成熟不能当作策略学习或真实成交。
- 资金证据降级：信号日 2026-11-30 的交易所四ETF份额/NAV未齐；最近源端完整日 2026-11-27；当前份额代理不是当日完整官方资金信号。
- OHLC反馈与连续账本读回：MATCHED_SNAPSHOT；反馈run 46395553637、账户run 46395553637；须四组完整、无决策ID冲突、非实盘授权、同run同attempt、原文哈希重算一致及四组汇总匹配。此为文件完整性，不代表独立真实成交或策略盈利。
- 账户市场日期 **2026-11-30**；捕获 2026-11-30T17:59:48.702186+08:00；纸面非券商成交。

| 组 | 现金 | 权益 | 持仓数 | 平仓数 | 扣费净盈亏 | 同额S0已实现超额 | mark_status |
| --- | --- | --- | --- | --- | --- | --- | --- |
| SHALLOW_DIP | 29721.51 | 29721.51 | 0 | 10 | -278.49 | -637.14 | CASH_ONLY |
| DEEP_DIP | 29345.63 | 29345.63 | 0 | 10 | -654.37 | -1039.79 | CASH_ONLY |
| R_BOUNCE | 30249.84 | 30249.84 | 0 | 11 | 249.84 | -159.40 | CASH_ONLY |
| EARLY_ENTRY | 29937.09 | 29937.09 | 0 | 6 | -62.91 | -318.13 | CASH_ONLY |
- 累计账户决策：纸面开盘入场 37、合法跳过 45；累计源事件 12；不把再次归档或 OHLC 开盘代理算新增实际交易。
- 最新冻结 2026-11-26：6条意向，已纸面入场 3、按规则跳过 3、迟到不补单 0、无账户决策 0、其他状态 0；按冻结日＋组别＋股票代码核对；独立OHLC情景不是账户成交。
- 后续路由反馈读回仍待验收：路由run 46395216891早于最新反馈run 46395553637；新反馈尚未证明被路由消费。

**最新V5纸面交易明细（与账本及反馈同run核对）**
- 市场日 2026-11-30；原始账本SHA256 9a25a81dd0f02aef39d8cc730cc55f4c5bc3501453ea2d1880d67435791253f4。事件按原始ID去重，重新归档不是新增交易。
- SHALLOW_DIP 本市场日平仓 600406 24.72→24.47，净盈亏 -38.69 元，同额S0超额 -147.33 元，T_PLUS_2_PLANNED_CLOSE_PROXY；ID 2026-11-25:SHALLOW_DIP:600406。
- SHALLOW_DIP 本市场日平仓 600150 34.6→35.638，净盈亏 88.51 元，同额S0超额 -79.92 元，TARGET_TOUCH_OHLC；ID 2026-11-26:SHALLOW_DIP:600150。
- DEEP_DIP 本市场日平仓 601825 9.54→9.47，净盈亏 -43.70 元，同额S0超额 -216.74 元，T_PLUS_2_PLANNED_CLOSE_PROXY；ID 2026-11-25:DEEP_DIP:601825。
- DEEP_DIP 本市场日平仓 600019 6.17→5.9849，净盈亏 -145.92 元，同额S0超额 -358.88 元，STOP_TOUCH_OHLC_STOP_FIRST；ID 2026-11-26:DEEP_DIP:600019。
- R_BOUNCE 本市场日平仓 601328 9.14→8.8658，净盈亏 -125.06 元，同额S0超额 -290.85 元，STOP_TOUCH_OHLC_STOP_FIRST；ID 2026-11-25:R_BOUNCE:601328。
- R_BOUNCE 本市场日平仓 601138 41.2→44.75，净盈亏 338.47 元，同额S0超额 174.69 元，GAP_TARGET_AT_OPEN；ID 2026-11-26:R_BOUNCE:601138。
- EARLY_ENTRY 本市场日平仓 601328 9.14→8.8658，净盈亏 -125.06 元，同额S0超额 -290.85 元，STOP_TOUCH_OHLC_STOP_FIRST；ID 2026-11-25:EARLY_ENTRY:601328。
- 以上均为日线纸面价格情景，不是券商成交；日内触价与基准收盘未必同刻。

**历史归档（不作为当前新信号）：**
- 最近四ETF独立V2前瞻选股：[run 41027617348-a1-v2](../../records/national_team_strategy/2026-10-30/41027617348-a1-v2.json)；状态 `FROZEN_PROSPECTIVE_RESEARCH`；日期 2026-10-30。
- V2真实首次可得时刻：2026-10-30T16:36:55.609229+08:00，底层四ETF资金日：2026-10-29；S1资金/成交额研究组 **601825, 600000, 601229, 600519, 601166**；S2独立价格确认研究组 **002714, 600660, 002422, 688111, 601318**。
- V2仅以资金为择时触发（CSI300代理权重跨ETF相同，不能辨识逐股票实际买盘）；5/10/20日净超额收益待未来真实行情成熟；旧V1组合不可替换初始冻结股单。
- 最近PCF采集尝试：[run 46394017519](../../records/national_team_pcf/2026-11-30/46394017519-a1.json)；状态 `SSE_PCF_FETCHED_BUT_NOT_VERIFIED`；日期 2026-11-30。
- 最近纸面事件冻结：[run 41369083901-a1](../../records/national_team_events/2026-11-02/41369083901-a1.json)；状态 `ALL_EVENTS_DUPLICATE_PREVIOUSLY_FROZEN`；日期 2026-11-02。
- 最近纸面收益观察：[run 41369083901-a1](../../records/national_team_paper/2026-11-02/41369083901-a1.json)；状态 `PAPER_EVALUATION_ATTEMPTED`；日期 2026-11-02。
- 最近独立实跑红队审计：[run 41369083901-a1](../../records/national_team_audits/2026-11-02/41369083901-a1.json)；状态 `RESEARCH_DATA_AUDIT_PASS`；日期 2026-11-02。

**投资结果状态：暂无独立样本外净超额收益验证；不推断任何国家队真实账户买卖、已成交订单或必然盈利。**

自动页面仅汇总已保存的证据。最新综合workflow是否为绿色，仍需单独查GitHub Actions对应SHA。
