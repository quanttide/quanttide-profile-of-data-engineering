# CPI 月度指数采集

## 目录结构

```
cpi/
├── requirement.md        市场需求与数据要求
├── intent.md             意图：取舍与理由、未决与待验证、变更传导
├── intent.json           机器可读的意图决定
├── blueprint.md          获取方式与口径说明
├── blueprint.json        机器可读的取数步骤
├── contract.md           数据契约与交付要求
├── contract.json         机器可校验的契约
├── pipeline.json         取数流程声明
├── catalog.json          样例登记：样例文件及其期次、口径、来源与校验和
├── manifest.json         配方清单：意图、契约、蓝图、流程声明、代码及验收判定
├── processors/           取数与绘图脚本
│   ├── fetch_cpi.py
│   └── draw_chart.py
└── samples/             样例产出（完整交付在平台交付包，档案只留样例）
    ├── cpi-monthly-index.json   本次采集的样例序列
    └── chart.svg                当期样例折线图
```

## 背景

取居民消费价格指数的月度序列，做可入库、可引用出处的时间序列。原始发布方是国家统计局，本配方走东方财富数据中心的转载库取数。

换源的原因：国家统计局「国家数据」平台的取数接口（`easyquery.htm`）对非白名单来源一律返回 403，响应头带网宿 WAF 的 `WZWS-RAY` 标记与 `reason:UrlACL`，说明拦在 URL 级访问控制上，不是 UA 或会话问题——用无头浏览器访问同一地址同样 403。同站静态页走另一条路径，正常返回 200。这条路在当前网络不可用，换源才算解决。

## 获取方式

### 取材路径

第一条路径是东方财富数据中心的转载库，也是本配方当前使用的一条：

| 项 | 取值 |
|:--|:--|
| 端点 | `https://datacenter-web.eastmoney.com/api/data/v1/get` |
| 报表名 | `RPT_ECONOMY_CPI` |
| 排序 | `sortColumns=REPORT_DATE`，`sortTypes=-1` |
| 鉴权 | 无，不需要会话 |
| 数据源 | 国家统计局发布，东方财富数据中心转载 |

第二条路径是国家统计局自身。直连接口 `easyquery.htm` 对非白名单来源一律 403（原因见上）。akshare 的 `macro_china_nbs_nation` 与 `macro_china_nbs_region` 走的是目录树加会话的路线，绕开封锁；该路线能否取到分项 CPI 尚需实测，是分项供给的前提。

### 取数流程声明 pipeline.json

`pipeline.json` 是这条配方自己的声明：怎么跑、按什么判。它不是数据，也不进交付包。

```json
{
  "collect": ["python3", "processors/fetch_cpi.py", "--stdout"],
  "window": 12,
  "source": "国家统计局（东方财富数据中心转载）"
}
```

- `collect`：取数入口命令，相对配方目录执行，脚本要把结果 JSON 打到 stdout；
- `window`：判定「近几个月齐全」用几个月，0 表示不判窗口；
- `source`：判定来源标注必须等于哪串，空表示不校验来源。

平台只按声明执行，不持有配方实现：没有这份声明就不跑这条配方；声明里缺 window 或 source，判定如实写「配方没有声明窗口/来源串」，工具不替配方猜。改取数入口或改窗口、来源，改这份声明。

### 字段映射

接口每期一行 13 个字段，三档地域 × 四种口径：

| 字段 | 含义 |
|:--|:--|
| `REPORT_DATE` | 报告期，期别取前七位 |
| `TIME` | 期次中文说明 |
| `NATIONAL_SAME` / `CITY_SAME` / `RURAL_SAME` | 全国、城市、农村同比增长 |
| `NATIONAL_BASE` / `CITY_BASE` / `RURAL_BASE` | 全国、城市、农村当月值（上年同月=100） |
| `NATIONAL_SEQUENTIAL` / `CITY_SEQUENTIAL` / `RURAL_SEQUENTIAL` | 全国、城市、农村环比增长 |
| `NATIONAL_ACCUMULATE` / `CITY_ACCUMULATE` / `RURAL_ACCUMULATE` | 全国、城市、农村累计 |

本配方当前取用其中的 `NATIONAL_BASE` 一列。

### 可得范围

2026-12-11 实测：单次请求返回 227 期（`count=227`），每期 13 个字段齐全。放开 `pageSize` 与 `columns` 即可取全，取数本身没有额外阻力。

akshare 的 `macro_china_cpi` 走的是同一个端点与同一个报表名，pageSize 取 2000，13 个字段全取并按三档展开。这条公开实现说明本配方的取材路径可核对、可移植。

### 保真规则

接口数字字面量原样入库，不重算为浮点再格式化回写；缺测留空，不按上期补；来源标注恒为「国家统计局（东方财富数据中心转载）」，转载链路不省略；取数时点随定稿一并记录。

## 数据流

```
datacenter-web.eastmoney.com/api/data/v1/get
  ?reportName=RPT_ECONOMY_CPI&sortColumns=REPORT_DATE&sortTypes=-1&pageSize=12
        ↓
  result.data[]（每行一个月）
        ↓
  期别 ← REPORT_DATE 前七位（2026-11）
  数值 ← NATIONAL_BASE（上年同月=100）
  原始值 ← 接口数字字面量，不重算
        ↓
  cpi-monthly-index.json（12 条序列点）
        ↓
  manifest.json（五条验收标准的判定与证据）
```

## 步骤

1. **查转载库**：请求取数接口，带 `reportName=RPT_ECONOMY_CPI`，按报告期倒序取最近 12 期。接口无鉴权、不需要会话。
2. **取分月数据**：读 `result.data` 数组；`success` 为 false 时 `message` 会写明报表配置问题，按原话记失败原因。
3. **解析序列**：期别取 `REPORT_DATE` 前七位，数值取 `NATIONAL_BASE`，原始值保留接口字面量（`"100.6"` 就存 `"100.6"`，不重算成浮点）。解析不出的行丢掉。
4. **记录成型**：补指标名、口径与来源标注，来源写全「国家统计局（东方财富数据中心转载）」，按时间升序排列。

## 取数

取数有两处实现，一套口径：

| 实现 | 位置 | 用途 |
|---|---|---|
| 采集器 | 量潮数据云 provider 的 `recipeverify` 包 | 生产：跟契约、判定、打包、写回串成一轮验证 |
| `processors/fetch_cpi.py` | 本单元 | 复现：脱离服务单独取一遍，用来核对定稿数据 |

```bash
python3 processors/fetch_cpi.py              # 写 samples/cpi-monthly-index.json
python3 processors/fetch_cpi.py --out /tmp/x.json
```

只用标准库。四条口径两边必须一致，改一边就得改另一边：

1. **参数**：`reportName=RPT_ECONOMY_CPI`，按 `REPORT_DATE` 倒序取最近 12 期。
2. **期别**：`REPORT_DATE` 前七位（`2026-11`）。
3. **原始值**：保留接口返回的字面量。脚本用 `parse_float=str`，采集器用 `json.Number`，都不让 `"100.6"` 被重算成浮点再格式化回去。
4. **来源**：恒为「国家统计局（东方财富数据中心转载）」，转载链路不省略。

2026-12-09 核对：脚本取到的 12 期与 provider 产出的定稿逐点一致——期别、数值、原始值、来源四项全同。

## 字段

产出序列的字段含义：

| 字段 | 含义 |
|---|---|
| `period` | 统计期别，形如 `2026-11` |
| `indicator` | 指标名称 |
| `value` | 指数值（上年同月=100） |
| `unit` | 计量口径 |
| `source` | 数据来源 |
| `raw` | 接口返回的原始字面量 |

字段的取值承诺以契约为准，此处只说明各字段是什么。

## 图表

`samples/chart.svg` 是按本期 `samples/cpi-monthly-index.json` 绘的 12 期折线：横轴为统计期别，纵轴为指数值，虚线 100 表示与上年同月持平。

画图脚本 `processors/draw_chart.py`，只用标准库：

```bash
python3 processors/draw_chart.py
```

数据变了重跑即可，图不单独维护。纵轴不从 0 起、基准线单画、低点标签下移，这三条画法写在脚本头部注释里，改图前先读那几条理由。

## 验收

五条标准由契约给（`contract.md` 与 `contract.json`），每条的判定与证据落在 `samples/manifest.json`。2026-12-09 本轮实测：

| 标准 | 结论 | 证据 |
|---|---|---|
| `reachable` | 通过 | 接口 200，解析出 12 个月度点 |
| `series-window` | 通过 | 2025-12 至 2026-11 无缺口，共 12 个点 |
| `values-numeric` | 通过 | 缺测 0 个，数值解析失败 0 个 |
| `fields` | 通过 | 期别/指标/数值/口径/来源缺任一项的 0 个 |
| `provenance` | 通过 | 来源恒为转载链路，12/12；漏写转载链路的 0 个 |

`provenance` 判得不松：来源只写「国家统计局」而不写转载，判不通过。二手源不能当一手源用。

## 已知限制

- **二手转载**。法定口径仍以国家统计局发布为准，交付物只标转载链路，不标「官方直取」。
- **只取全国同比指数**（`NATIONAL_BASE`）。城市/农村分项、环比、累计值接口里有，本配方没取。
- **窗口按末点往前推**。若某月数据尚未发布，`series-window` 会判不通过并在证据里列出缺哪几期，这是如实的，不按上期补。
