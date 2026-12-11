# CPI 月度指数取数数据需求

## 背景与痛点

CPI 的下游用途在学术与工程两侧高度收敛：预测与即时预报通胀、把历史金额折算到指定时点、跨期跨地区比生活成本、衡量福利与贫困、以及作为工资与服务合同的自动调整基准。

本配方当前只产出「全国·当月」一个口径、最近 12 期（2025-12 至 2026-11）。这个数据面对上述用途都很窄：折算类用途要把任意历史金额换算到今天，12 期不够；区域比较缺城市与农村口径；增速研究缺同比、环比、累计。

更关键的是，取数接口本身给得更多。2026-12-11 实测：同一次请求返回 227 期（每期 13 个字段，全国/城市/农村 × 同比/当月/环比/累计）。配方只取了其中 1 个字段 × 12 期。这不是取不到，是没取。

## 目标与非目标

目标：

- 成为可被合同与研究引用的价格指数基准——口径写死、值定稿、取数可复现；
- 覆盖常见用途所需的数据面：足够的历史深度、全国与城市农村、多种口径列、必要时的分项；
- 把取数时点与发布时点分开记录，支持即时预报类使用。

非目标：

- 不用本数据构造替代官方的价格指数，微观价格自建指数属于另一条配方线；
- 不做通胀预测模型本身，本配方只提供其输入；
- 不承担需要家庭篮子、收入分布等外部数据的分析需求。

## 下游用途调研

学界与开源界对 CPI 的实际用法有五类，每类都对数据提出明确要求。

### 预测与即时预报

[AllonHammer/CPI_HRNN](https://github.com/AllonHammer/CPI_HRNN) 配套论文《Forecasting CPI Inflation with Hierarchical Recurrent Neural Networks》（[arXiv:2011.07920](https://arxiv.org/abs/2011.07920)），[richardschn/InflationNowcastingML](https://github.com/richardschn/InflationNowcastingML) 是论文《Harnessing Machine Learning for Real-Time Inflation Nowcasting》的官方代码，[HoagieT/Inflation-Nowcast-Model](https://github.com/HoagieT/Inflation-Nowcast-Model) 用动态因子模型做 CPI 与 PPI 即时预报并强调取数据 vintage。《Nowcasting the Italian consumer price index using online prices and machine learning》（Banca d'Italia, 2026）用网络价格补高频信息。这类用途要求长历史、分项层级，以及发布当时的值而非修订后的值。

### 折算历史金额

[palewire/cpi](https://github.com/palewire/cpi)（pypi 包 `cpi`）的用途一句话说清：快速把美元金额按 CPI 调整到指定时点。同类小工具很多，如 [LucasBelpaire/inflationcalculator](https://github.com/LucasBelpaire/inflationcalculator)、[lekgolo167/lego-set-weight-calculator](https://github.com/lekgolo167/lego-set-weight-calculator) 把历史标价折算到今天、[muend/turkiye-housing-prices-pandemic](https://github.com/muend/turkiye-housing-prices-pandemic) 用通胀把房价涨幅还原成真实涨幅。学术同源做法见 NBER w4006《Inflation and Poverty》。这类用途要求历史深度与环比口径，折算链条的每一次取值都要可追溯。

### 生活成本与跨地区比较

[zivreich/McIndex](https://github.com/zivreich/McIndex) 爬取全球门店价格做生活成本与通胀可视化，[ricardo-hdz/flamingo_project](https://github.com/ricardo-hdz/flamingo_project) 用房价与 CPI 做跨城市生活成本对比。论文侧有《Measuring Cost of Living for Ordinary Residents in Cities: A New Index》《Global Ease of Living Index: a machine learning framework》（[arXiv:2502.06866](https://arxiv.org/abs/2502.06866)）、《Computing Sub-national PPPs with CPI Data》。这类用途要求城市与农村分档，以及能落到具体基期的指数值。

### 福利、贫困与实际收入

World Bank 的《Prices for Poverty Analysis in Africa》与《How Useful is CPI Price Data for Spatial Price Adjustment in Poverty Measurement?》用 CPI 把贫困线换算到当期；《Household-Basket Deflators and Real-Income Measurement Under High Inflation》给出高通胀下用家庭篮子平减收入的做法。另有一类做法反过来把官方 CPI 当参照：用扫描数据自建食品 CPI（[arXiv:2211.16641](https://arxiv.org/abs/2211.16641)、[arXiv:2310.04242](https://arxiv.org/abs/2310.04242)、《The Billion Prices Project》）。这类用途要求分项 CPI。

### 指数化与政策挂钩

NBER w2768《Unexpected Inflation, Real Wages, and Employment Determination in Union Contracts》、w0670《Indexing and Inflation》、《Backward-looking indexation, credibility and inflation persistence》讨论工资与合同按物价挂钩的机制与代价。CPI 由此成为制度性挂钩物，契约里的引用要能落到「某期某口径的一个定稿值」。测量本身的讨论见 JEP《Index Number Issues in the Consumer Price Index》《Sources of Bias and Solutions to Bias in the Consumer Price Index》《Working to Improve the Consumer Price Index》，中国向的比较见 [arXiv:1910.13301](https://arxiv.org/abs/1910.13301)。

## 取数来源现状

现行来源是东方财富数据中心的转载库，取数端点 `https://datacenter-web.eastmoney.com/api/data/v1/get`，报表名 `RPT_ECONOMY_CPI`，数据源为国家统计局发布。2026-12-11 实测返回 227 期，每期 13 个字段：全国、城市、农村三档，每档各有同比增长、当月值（上年同月=100）、环比增长、累计四列。

[akshare](https://github.com/akfamily/akshare) 的 `macro_china_cpi`（[源码](https://github.com/akfamily/akshare/blob/main/akshare/macro/macro_china.py)）用的是同一个端点与同一个报表名，pageSize 取 2000，13 个字段全取并按全国/城市/农村展开。这条路线是公开可核对的，说明我们换源换对了地方，只是取少了。

国家统计局的直连接口 `easyquery.htm` 对非白名单来源一律 403，响应头带 WAF 的 `WZWS-RAY` 标记与 `reason:UrlACL`，无头浏览器访问同一地址同样 403，换源是既定方案。akshare 另有 `macro_china_nbs_nation` 与 `macro_china_nbs_region`（[源码](https://github.com/akfamily/akshare/blob/main/akshare/macro/macro_china_nbs.py)），走国家统计局目录树加会话的路线取数，绕开上述封锁。这条路线是否可取到分项 CPI 尚需实测验证，是分项需求的实现前提。

## 需求项

| 需求项 | 口径 | 依据 |
|:--|:--|:--|
| 历史深度 | 覆盖接口可返回的全部期次，2026-12-11 实测为 227 期 | 折算类用途要把任意历史金额换算到指定时点 |
| 口径列 | 全国、城市、农村 × 同比、当月、环比、累计，13 字段全部落盘 | 区域比较、实际增速、累计口径三类用途共用 |
| 分项 | 至少食品、居住、核心三类分项 CPI | 生活成本与食品通胀研究以分项为分析单元，来源需另走国家统计局口径 |
| 定稿与基准 | 每个定稿值标注基准期、口径、来源标注、取数时点 | 合同与研究引用要落到确定的一个数 |
| 发布时点 | 分开记录发布时间与取数时点 | 即时预报类用途需要发布当时的值 |
| 原始值保真 | 保留接口返回的字面量，缺测留空不补 | 现有口径延续，避免重算引入误差 |

## 成功指标

- 可用期次数不少于 200 期，覆盖 15 年以上；
- 13 个口径字段全部落盘，缺字段记录数为 0；
- 分项 CPI 不少于 3 项；
- 定稿基准条目不少于 1 条，第三方按同一参数重跑可取到同值；
- 每期重跑与定稿逐点一致，期别、数值、原始值、来源四项全同。

## 范围

- 频率：月度；
- 地域：全国、城市、农村；
- 口径：同比增长、当月值（上年同月=100）、环比增长、累计；
- 分项目标：食品、居住、核心；
- 来源：国家统计局发布，东方财富数据中心转载。

## 约束

- 国家统计局直连接口受 WAF 封锁，换源方案不变；
- 来源标注恒为「国家统计局（东方财富数据中心转载）」，转载链路不得省略；
- 原始值保留接口字面量，不得重算为浮点再格式化回写；
- 缺测留空，不按上期补；
- 转载库与统计局正式发布之间可能存在修订差异，定稿须标注取数时点。
