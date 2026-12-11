# PSID 变量可用性采集获取方式

## 目录结构

```
psid/
├── requirement.md        市场需求与数据要求
├── intent.md             意图：取舍与理由、未决与待验证、变更传导
├── intent.json           机器可读的意图决定
├── blueprint.md          获取方式与口径说明
├── blueprint.json        机器可读的取数步骤
├── contract.md           数据契约与交付要求
├── contract.json         机器可校验的契约
├── pipeline.json         取数流程声明：三路探测入口
├── catalog.json          样例登记：探测样例
├── manifest.json         配方清单与验收判定
├── processors/
│   └── fetch_psid.py     三路可达性探测（官网 / 存档 / 解析）
└── samples/
    └── reachability-probe.json   探测实况
```

## 取材路径

| 项 | 取值 |
|:--|:--|
| 数据源 | PSID 官网的变量检索与数据文档（`psidonline.isr.umich.edu`）、波次文件（`simba.isr.umich.edu`） |
| 存档旁路 | Wayback Machine 存档的 UserGuide2023.pdf 与 Variable Search 表单页 |
| 可达性 | 本机直连三入口均 403（带浏览器 UA 也一样）；存档两份均 200 |
| 输出载体 | 结构化 JSON：变量 × 年份的可用性与统计表 |

被挡住要如实记「被挡」，与「失败」分开：403 是网络环境问题，不是配方能力缺陷。探测走三路：官网直连、存档可用性、存档内容解析，实况样例见 `samples/reachability-probe.json`。

## 数据格式（已从存档确认）

- 文件与记录数：Family file 9,152 条 × 3,812 个变量（`ER82001`–`ER85813`）；Childbirth/Adoption 148,739 条，一事件一记录；Marriage History 65,224 条，一婚姻一记录。
- 变量命名：前缀 + 5 位数字，与问卷题号并排出现（生意股权 W11A → `ER83903`）。
- 缺失码：结尾 8（98、998）= don't know，结尾 9（99、999）= 拒答或其他缺失，0 = 不适用；值不在 codebook 里又不是 0/8/9 一律当缺失——`missing_rate` 按此算。
- 检索轴：Variable Search 表单 = 搜索词 + all/any + 12 种文件类型 + 1968–2024 共 48 个年份复选框。
- 来源：UserGuide2023.pdf 与 Variable Search 表单页的 Wayback 存档快照。

## 数据流

```
psidonline.isr.umich.edu / simba.isr.umich.edu + Wayback 存档
        ↓  三路可达性探测（403 记被挡，存档通则取存档）
  变量检索页与数据文档
        ↓  取变量清单
  变量名、标签、首次与末次出现的波次
        ↓  逐年覆盖与缺失（按波次文件核对）
  每个变量每年在不在、有效样本数、缺失率
        ↓  统计成型
  「变量 × 年份」的可用性与缺失率表
```

## 步骤

1. **可达性探测（三路）**：先探官网三入口（`psidonline` 首页、`simba` 首页、`DC/s.aspx`），403 记被挡；再查 Wayback 存档可用性，通了就拉 UserGuide 与检索页。被挡与失败分开记，不算能力缺陷。
2. **取变量清单**：从官网变量检索与数据文档取变量名、标签、首次与末次出现的波次；取不到的字段留空。
3. **逐年覆盖与缺失**：按波次文件核对每个变量每年在不在，算出有效样本数与缺失率；不可用的年份照样留行。
4. **统计成型**：按变量逐年算均值、中位数、最小最大与跨年变化；分类变量不出统计值，整列留空。

## 字段映射

| 官网字段 | 交付列 | 取法 |
|:--|:--|:--|
| 变量名 | `variable` | 逐字照抄，不改写 |
| 变量标签 | `label` | 照官网原文，不翻译 |
| 波次年份 | `year` | 按波次文件，升序 |
| availability | `available` | 与官网一致；不可用的年份也留行标 false |
| 有效样本数 | `n` | 取不到留空，不填 0 |
| 缺失率 | `missing_rate` | 0–1，缺测留空 |
| 分布统计 | `mean` / `median` / `min` / `max` | 仅连续变量；分类变量整列留空 |

## 保真规则

官网原文逐字保留，不翻译、不改写；缺测留空，不按上期补；取不到的字段留空，不猜；每行标注来源文档或波次文件。
