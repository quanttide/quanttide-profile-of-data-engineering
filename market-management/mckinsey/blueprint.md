# 麦肯锡营销案例采集获取方式

## 目录结构

```
mckinsey/
├── requirement.md        市场需求与数据要求
├── intent.md             意图：取舍与理由、未决与待验证、变更传导
├── intent.json           机器可读的意图决定
├── blueprint.md          获取方式与口径说明
├── blueprint.json        机器可读的取数步骤
├── contract.md           数据契约与交付要求
├── contract.json         机器可校验的契约
├── pipeline.json         取数流程声明（实现后补）
├── catalog.json          样例登记（实现后补）
├── manifest.json         配方清单与验收判定（实现后补）
├── processors/           取数脚本（实现后补）
└── samples/              样例产出（实现后补）
```

## 取材路径

| 项 | 取值 |
|:--|:--|
| 主站点 | `www.mckinsey.com.cn` 的 `/insights` 列表页（WordPress 结构） |
| 兜底站点 | `www.mckinsey.com/insights`（国际站，早前记录超时，属环境差异） |
| 请求头 | 必须带浏览器 User-Agent，且给足 Accept / Accept-Language |
| 输出载体 | 结构化 JSON 元数据，不复制正文 |

两个站点都探、哪条能走用哪条。仍可能回 567 安全验证页（JS 挑战，curl/脚本过不去）——2026-12-09 同一环境两次探测一次 200 一次 567，属 WAF 抽样，判定时把 567 单独记成「被挡」而不是「没通过」。

## 数据流

```
www.mckinsey.com.cn/insights/（列表页，兜底国际站）
        ↓  可达性探测（567 记被挡）
  列表页 HTML
        ↓  解析列表（标题 ≥ 10 字滤掉导航，percent-encoded 原样保留）
  正文链接与标题
        ↓  主题筛选（品牌/营销/消费/增长/客户/体验 关键词）
  营销案例条目
        ↓  详情补元数据（class="post-date"，格式 2026/12/03）
  标题、链接、发布日期、主题 的 JSON 元数据
```

## 步骤

1. **可达性探测**：先探国际站 `www.mckinsey.com/insights`，再探中国站 `www.mckinsey.com.cn/insights/`，两个都探、哪条能走用哪条。国际站早前记录超时，属环境差异。
2. **反爬头**：必须带浏览器 User-Agent，且要给足 Accept / Accept-Language；仍可能回 567 安全验证页，按「被挡」记。
3. **定位栏目**：`/insights` 列表页（WordPress 结构）。
4. **解析列表**：正文链接形如 `<a href="https://www.mckinsey.com.cn/<percent-encoded-slug>/">标题</a>`；导航链接标题都很短（主页/最新动态/联系我们），用标题长度 ≥ 10 字把导航筛掉。URL 为 percent-encoded，原样保留不要解码。
5. **主题筛选**：按品牌、营销、消费、增长、客户、体验等关键词过滤标题（2026-12-09 复跑：24 条中命中 7 条营销案例）。
6. **详情补元数据**：进详情页取发布日期——站点用 `class="post-date"`，格式 2026/12/03；主题取标题命中的关键词。结构化为 JSON 元数据，不复制正文。

## 字段映射

| 页面字段 | 交付列 | 取法 |
|:--|:--|:--|
| 列表页 `<a>` 标题 | `title` | 非空，去重后唯一 |
| 列表页 `<a href>` | `url` | percent-encoded 原样保留，不改写、不解码、不二次编码 |
| 详情页 `class="post-date"` | `published_at` | 格式 2026/12/03；取不到留空不猜 |
| 标题命中的关键词 | `theme` | 六类枚举：品牌/营销/消费/增长/客户/体验，六类之外不收 |
| 产出字段集合 | `body_copied` | 恒为 false：只存元数据 |

## 保真规则

链接字节级原样保留；发布日期取不到留空不猜；只存元数据，产出里不出现正文字段；命中条数与列表页当次命中数对齐，不多不少。
