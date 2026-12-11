# 贡献指南

本仓是数据工程领域的档案仓，存的是配方单元。改动前先读 [README.md](README.md) 的结构规则，再读目标单元里的 `requirement.md`、`intent.md`、`contract.md`。

## 目录与命名

- 类别目录用业务范畴的英文短名，小写加连字符，如 `economic-modelling`。
- 配方单元目录用配方本身的短名，小写加连字符，如 `cpi`。
- 单元内文件名固定：需求 `requirement.md`；意图 `intent.md`、`intent.json`；规格 `contract.md`、`contract.json`、`blueprint.md`、`blueprint.json`；流程声明 `pipeline.json`；清单 `catalog.json`、`manifest.json`；脚本目录 `processors/`；样例目录 `samples/`。
- 不新增没有实体的目录。确实要预留时，放一个说明文件讲清这个位置将来放什么。

## 新建配方单元

1. 先写 `requirement.md`：这个数据在市场上被怎么用（给论文、公开实现、机构做法做实证），由此得出数据要求，再写目标与非目标。需求先于实现。
2. 再写 `intent.md` 与 `intent.json`：逐条把需求项判成保、暂不做、待验证或分工给他人，每条给出理由；未决事项与变更传导规则写清。需求到规格之间那次取舍落在这里。
3. 再写 `blueprint.md` 与 `blueprint.json`：取材路径、端点与参数、字段映射、可得范围、保真规则；`blueprint.json` 写成机器可读的步骤序列。
4. 再写 `contract.md` 与 `contract.json`：输入、输出字段与承诺、口径规则、交付物清单、验收标准。两者同源，改一处要同步另一处。
5. 写 `pipeline.json`：入口命令、判定窗口、来源串。工具只按声明执行，不猜配方意图。
6. 脚本放 `processors/`，样例放 `samples/`，样例文件名用具体数据名（不叫 dataset.json）。样例是配方的必要部分，交付配方必带样例；样例不是完整交付，完整交付在平台交付包。
7. 写 `catalog.json` 登记数据产出，写 `manifest.json` 记配方侧文件与验收判定。

## 改配方单元

- 改需求：先改 `requirement.md`，再改 `intent.md` 与 `intent.json` 的取舍决定，然后按传导顺序改规格与流程声明。
- 改意图：只改取舍与理由，未决事项与传导规则跟着更新；取舍变了规格必须跟着变，否则验收判不通过。
- 改取数逻辑：同步改 `processors/` 里的脚本、`blueprint.md` 的口径说明、`pipeline.json` 的入口声明，改完重跑并更新 `samples/` 里的样例。
- 改口径：同步改 `contract.md`、`contract.json`、`blueprint.md` 三处，重跑验收，更新 `manifest.json` 的判定结论。
- 改数据结构或文件名：数据侧改 `catalog.json`，配方侧改 `manifest.json`，两份都记校验和，改了内容必须重算。
- 加文件：配方侧文件（意图、契约、蓝图、流程声明、代码）加进 `manifest.json`；数据文件加进 `catalog.json` 的产出登记。

## 验收要求

- 重跑取数脚本，产出与归档定稿逐点一致：期别、数值、原始值、来源四项全同。
- 契约里每条验收标准都要有判定结论与证据，没实现的写「未实现」，不静默跳过。
- 数值原样入库，不重算；缺测留空，不按上期补。
- 来源标注写全转载链路，二手源不写成一手源。

## 提交

- 本仓是独立仓库，在本仓内提交推送，不在父仓改子模块内容。
- 提交只包含本次相关的路径，先 `git status` 再 `git diff` 核对。
- 父仓只更新本仓的引用指针。

## 禁止

- 不把其他仓或其他文件的路径写进文档，事实只活在一处。
- 不在文档里承诺没有验证过的能力。
- 不把未验收的产出当成定稿。
- 不让规格替意图做取舍，也不让意图重述市场调研。
