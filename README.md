# 量潮数据工程档案

数据工程领域的档案、项目文档与技术资料归档。

## 仓库定位

本仓是数据工程领域的档案仓（profile），回答「这条数据配方是怎么做出来的、交付什么、别人怎么复现」。文档按两级组织：类别 / 配方单元。

- 类别：配方所处的业务范畴，一个目录，用业务范畴的英文短名，如 `economic-modelling`。
- 配方单元：一个可独立复现的数据配方档案，一个目录，用配方本身的短名，如 `price-index`。

```
quanttide-profile-of-data-engineering/
└── economic-modelling/          ← 类别
    └── price-index/             ← 配方单元
```

一个配方单元就是一条完整的配方：怎么取数（blueprint）、为什么需要（requirement）、交付什么与怎么验收（contract）、怎么跑（pipeline）、产出了什么（catalog、datasets），以及全部文件的校验记录（manifest）。

## 配方单元内结构

单元内结构固定，文件名不另起：

| 文件或目录 | 内容 |
|:--|:--|
| `blueprint.md` | 获取方式：取材路径、端点与参数、字段映射、可得范围、保真规则 |
| `blueprint.json` | 机器可读的取数步骤 |
| `requirement.md` | 市场需求：这个数据在市场上被怎么用，由此推出来的数据要求 |
| `contract.md` | 数据契约与交付要求：输入、输出、口径规则、交付物清单、验收标准 |
| `contract.json` | 机器可校验的契约，与 `contract.md` 同源 |
| `pipeline.json` | 取数流程声明：入口命令、判定窗口、来源串 |
| `catalog.json` | 数据目录：登记本单元的全部数据产出及其期次、口径、来源与校验和 |
| `manifest.json` | 配方全部文件的清单与校验和，以及验收标准的判定结论 |
| `processors/` | 取数与绘图脚本 |
| `datasets/` | 数据产出 |

三条结构规则：

1. 代码在 `processors/`，数据在 `datasets/`，两者不混放。
2. 人读的文档（`.md`）与机器读的声明（`.json`）成对出现，口径以文档为准，机器声明供工具校验。
3. `manifest.json` 记的是本单元的全部文件（不含自身），文件增删改名都要同步；`catalog.json` 记的是全部数据产出，与 `datasets/` 一一对应。

## 配方单元一览

| 类别 | 配方单元 | 说明 |
|:--|:--|:--|
| `economic-modelling/` | `price-index/` | CPI 月度指数取数配方：国家统计局月度 CPI 序列的采集、契约、验收判定与折线图 |
