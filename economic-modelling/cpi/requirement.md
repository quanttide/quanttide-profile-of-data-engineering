# CPI 月度指数取数数据需求

## 需求来源

CPI 是一类被广泛复用的公共价格数据。学术与开源两侧对它的用法高度收敛，汇总起来是五类。

### 预测与即时预报通胀

[AllonHammer/CPI_HRNN](https://github.com/AllonHammer/CPI_HRNN) 配套论文《Forecasting CPI Inflation with Hierarchical Recurrent Neural Networks》（[arXiv:2011.07920](https://arxiv.org/abs/2011.07920)），[richardschn/InflationNowcastingML](https://github.com/richardschn/InflationNowcastingML) 是论文《Harnessing Machine Learning for Real-Time Inflation Nowcasting》的官方代码，[HoagieT/Inflation-Nowcast-Model](https://github.com/HoagieT/Inflation-Nowcast-Model) 用动态因子模型做 CPI 与 PPI 即时预报并强调取数据 vintage。《Nowcasting the Italian consumer price index using online prices and machine learning》（Banca d'Italia, 2026）用网络价格补高频信息。

### 折算历史金额

[palewire/cpi](https://github.com/palewire/cpi)（pypi 包 `cpi`）的用途一句话说清：快速把美元金额按 CPI 调整到指定时点。同类小工具很多，如 [LucasBelpaire/inflationcalculator](https://github.com/LucasBelpaire/inflationcalculator)、[lekgolo167/lego-set-weight-calculator](https://github.com/lekgolo167/lego-set-weight-calculator) 把历史标价折算到今天、[muend/turkiye-housing-prices-pandemic](https://github.com/muend/turkiye-housing-prices-pandemic) 用通胀把房价涨幅还原成真实涨幅。学术同源做法见 NBER w4006《Inflation and Poverty》。

### 生活成本与跨地区比较

[zivreich/McIndex](https://github.com/zivreich/McIndex) 爬取全球门店价格做生活成本与通胀可视化，[ricardo-hdz/flamingo_project](https://github.com/ricardo-hdz/flamingo_project) 用房价与 CPI 做跨城市生活成本对比。论文侧有《Measuring Cost of Living for Ordinary Residents in Cities: A New Index》《Global Ease of Living Index: a machine learning framework》（[arXiv:2502.06866](https://arxiv.org/abs/2502.06866)）、《Computing Sub-national PPPs with CPI Data》。

### 福利、贫困与实际收入

World Bank 的《Prices for Poverty Analysis in Africa》与《How Useful is CPI Price Data for Spatial Price Adjustment in Poverty Measurement?》用 CPI 把贫困线换算到当期；《Household-Basket Deflators and Real-Income Measurement Under High Inflation》给出高通胀下用家庭篮子平减收入的做法。另有一类做法反过来把官方 CPI 当参照：用扫描数据自建食品 CPI（[arXiv:2211.16641](https://arxiv.org/abs/2211.16641)、[arXiv:2310.04242](https://arxiv.org/abs/2310.04242)）、《The Billion Prices Project》）。

### 指数化与政策挂钩

NBER w2768《Unexpected Inflation, Real Wages, and Employment Determination in Union Contracts》、w0670《Indexing and Inflation》、《Backward-looking indexation, credibility and inflation persistence》讨论工资与合同按物价挂钩的机制与代价。CPI 由此成为制度性挂钩物。测量本身的讨论见 JEP《Index Number Issues in the Consumer Price Index》《Sources of Bias and Solutions to Bias in the Consumer Price Index》《Working to Improve the Consumer Price Index》，中国向的比较见 [arXiv:1910.13301](https://arxiv.org/abs/1910.13301)。

这五类用途的实践者身份清晰：央行与研究机构的通胀预测模型、企业与个人的金额折算工具、跨地区生活成本研究机构与平台、贫困与不平等研究者，以及把物价挂钩写进制度的经济学文献。

## 普遍需求

把上述五类用途翻译成对价格指数数据本身的要求，得到一组反复出现的共同诉求：

1. 足够的历史深度。金额折算要求能把任意历史时点换算到今天，跨度动辄十几年；短序列会让折算结果无法回答「这笔钱当年相当于多少」。
2. 完整的口径维度。区域比较要城市与农村分档，增速研究要同比、环比、累计与当月值并存，单一列无法支撑。
3. 足够的分项粒度。食品、居住、核心分项是生活成本与食品通胀研究的基本分析单元，只有总体指数无法拆解。
4. 时点可用性。即时预报与实时宏观研究需要的是发布当时的值，而不是事后修订过的终值，因此发布时间与取数时点必须分开记录。
5. 可引用与可复现。合同条款、研究表格、政策文件引用价格指数时，引用的是「某期某口径的一个定稿值」；这个值必须能被第三方按同一参数重跑取到，且逐点一致。
6. 口径保真。数值以原始字面量入库，不重算、不补缺，避免在数据处理环节引入误差。

这六项是市场对价格指数数据的普遍要求，与供给方是谁、用哪条链路取数无关。

## 目标与非目标

目标：

- 交付满足上述六项要求的月度价格指数数据；
- 每个定稿值可被合同与研究直接引用，取数过程可被第三方复现；
- 取数链路与口径写死，链路变更时留痕。

非目标：

- 不用本数据构造替代官方的价格指数，微观价格自建指数属于另一条数据供给线；
- 不做通胀预测模型本身，模型是需求方，本数据供给方只提供输入；
- 不承担需要家庭篮子、收入分布等外部数据的分析需求。

## 需求项

| 普遍需求 | 数据要求 |
|:--|:--|
| 历史深度 | 覆盖可得全部期次，2026-12-11 实测为 227 期 |
| 口径维度 | 全国、城市、农村 × 同比、当月、环比、累计，13 字段全部落盘 |
| 分项粒度 | 至少食品、居住、核心三类分项 CPI |
| 时点可用性 | 分开记录发布时间与取数时点 |
| 可引用与可复现 | 定稿值标注基准期、口径、来源标注、取数时点，并可被第三方重跑取到同值 |
| 口径保真 | 保留接口返回的字面量，缺测留空不补 |

## 范围

- 频率：月度；
- 地域：全国、城市、农村；
- 口径：同比增长、当月值（上年同月=100）、环比增长、累计；
- 分项目标：食品、居住、核心；
- 来源：国家统计局发布，东方财富数据中心转载。
