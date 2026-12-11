# PSID 数据集检索站

预留的配方单元，将来放「PSID 变量可用性采集」的档案：从 PSID 官网取变量清单与逐波次可用性，配上每个变量逐年的分布统计，整理成「变量 × 年份」的可用性与缺失率表。

源配方见量潮数据 `qtdata/economic-modelling/psid.md` 与 `psid.json`。

需求、意图、规格已按[仓库 README](../../README.md) 的结构分解为 `requirement.md`、`intent.md` / `intent.json`、`blueprint.md` / `blueprint.json`、`contract.md` / `contract.json`；探测与声明已落：`processors/fetch_psid.py`（三路可达性探测）、`pipeline.json`、`samples/reachability-probe.json`（探测实况）、`catalog.json`、`manifest.json`。

待外部贡献者（需 PSID 活访问与数据本体）：变量清单样例与统计列——`reachable` 证据、检索结果导出、Family file 数据。
