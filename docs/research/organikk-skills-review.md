# Organikk Skills 对 DTC SEO Skill 的适配评审

- **评审日期**：2026-12-04
- **评审对象**：`dtc-seo-skill` 当前 `1 个总控路由 + 5 个专项技能` 架构
- **结论性质**：设计与功能评审；本轮不修改核心技能或脚本行为
- **主要第一方来源**：
  - [O1：Organikk Skills 官方目录](https://organikk.co/skills/)
  - [O2：官方目录实际加载的 22 份完整 SKILL.md 数据](https://organikk.co/skills/data.js?v=15)
  - [O3：Stratégie GEO 官方公开页](https://organikk.co/skills/strategie-geo/)

## 1. 结论

**有值得采纳的设计，但不应照搬 Organikk 的 22-skill 拆分方式。**

当前仓库已经覆盖 Organikk 的大部分同名能力，而且在 DTC 商品页、Collection、变体、库存、买家异议和商业内链方面更具体。真正值得采纳的是以下七项增量：

1. **P0：修正 GSC Quick Win 的 CTR 参考与排序逻辑。**
2. **P0：把“同查询多 URL”改为共存候选，增加蚕食确认门禁。**
3. **P1：新增现有页面的内容相关性与证据充分性审计。**
4. **P1：增加基于 SERP overlap 的关键词聚类与 URL 预决策。**
5. **P1：把 GSC 暴露和业务价值叠加到现有内链图上。**
6. **P1：采用单一 Schema 来源、稳定 `@id` 和从内容派生 JSON-LD。**
7. **P1：把一次性 GEO prompt 检查升级为可复测的观测与行动台账。**

架构上继续坚持：**确定性脚本负责观测和计算，LLM 负责语义判断，所有结论保留 `Observed / Inferred / Unknown` 证据边界。** 新能力应并入现有五个专项技能，而不是新增一批互相重叠的 skill。

## 2. 来源覆盖与限制

### 已核查

- 官方目录页面本身只渲染技能数量、FAQ 和页面框架；22 个技能卡片及完整 Markdown 由其第一方 `data.js?v=15` 加载。[O1][O2]
- 已逐项读取这 22 份 `SKILL.md`，不是只根据卡片标题或第三方文章推断。[O2]
- 已读取目录顶部单独推荐的 Stratégie GEO 公开页面。[O3]

### 限制

- Stratégie GEO 的 ZIP 需要邮箱确认。本评审没有取得 ZIP，因此只采用公开页可验证的事实：buyer question panel、跨 Google / ChatGPT / Gemini / Perplexity 记录答案和引用、阶段人工确认、12 节模板及 90 天行动路线。**不声称读过其 gated SKILL.md 或模板全文。**[O3]
- Organikk 文件包含其私有 Obsidian 路径、hook、verifier 和 loop-kit。这些是其内部运行环境，不是可移植的开放技能架构，不能直接复制到本仓库。[O2]
- 下文“建议采纳/不采纳”属于本评审的架构判断，不是 Organikk 官方建议。

## 3. 22 个 Skills 全覆盖映射

| Organikk skill | 当前仓库对应模块 | 评审结论 |
| --- | --- | --- |
| `indexation-check` | `dtc-seo-audit` | 大部分已覆盖。可选补“预期 URL 源 ↔ Sitemap 差异”和 GSC 官方 API；不采用 `site:` 抓取作为索引结论。 |
| `seo-core-web-vitals` | `dtc-seo-audit` | 修复 playbook 已覆盖。后续可补可选 Lighthouse/PSI 执行器，区分实验室与 CrUX 现场数据。 |
| `seo-donnees-structurees` | `dtc-seo-geo-schema` | **采纳**单一 Schema 模块、稳定 `@id`、内容派生；不采用标题关键词自动推断 HowTo。 |
| `seo-cannibalisation` | `dtc-seo-keywords` | **采纳**时间、国家、设备、Canonical 和页面内容确认门禁。 |
| `maillage-interne-gsc` | `dtc-seo-content` + `dtc-seo-keywords` | **采纳**GSC 与真实链接图联表排序；不能只凭 GSC 判定孤儿页。 |
| `maillage-systeme` | `dtc-seo-content` | 主体已覆盖。pSEO 可补“结构化关系优先，embedding 仅作回退”。 |
| `seo-quick-win` | `dtc-seo-keywords` | **采纳其修正后的证据原则**，改造现有脚本，而非新增 skill。 |
| `seo-recherche-mots-cles` | `dtc-seo-keywords` | 已覆盖。保留本仓库 DTC 购买意图与 SERP 页面类型规则。 |
| `seo-clustering-mots-cles` | `dtc-seo-keywords` | **采纳**SERP overlap 聚类、无 SERP 时标记假设、1 cluster 对 1 个主 URL。 |
| `seo-mots-cles-decisionnels` | `dtc-seo-keywords` | 商业价值优先已覆盖；不引入其内部评分表。 |
| `seo-mots-cles-overview` | `Category × Scenario × Attribute` | 已有更适合 DTC 的对应设计，无需替换。 |
| `seo-mots-cles-resistants-ia` | `dtc-seo-keywords` | 概念已覆盖；应把二元正则标签改为有依据的概率假设。 |
| `seo-brief-contenu` | `dtc-seo-content` | 证据槽位已覆盖；可补 `evidence_status`，但不阻止先产出带缺口标记的 brief。 |
| `seo-cluster-aeo` | `dtc-seo-content` | 已覆盖 Know / Compare / Buy 与商业内链，无需新增。 |
| `seo-entites-vectorielles` | `dtc-seo-content` | 实体与术语覆盖已存在；不采用 Grounding/Surprise 数字评分。 |
| `seo-objections` | `dtc-seo-storefront` | 已有更适合 DTC 的 VOC、退货原因、评价和证明资产映射。 |
| `seo-faq-query` | `dtc-seo-storefront` | 5–7 条决策 FAQ 已覆盖；不采纳“所有公开页都必须 FAQ”。 |
| `seo-contenu-pertinence` | 当前只有 Brief 和事实清单，缺少完整存量页审计 | **采纳为 `dtc-seo-content` 新 playbook。** |
| `seo-programmatique-pseo` | `dtc-seo-storefront` | 已覆盖；补每页真实证据门禁，不用文本相似百分比代替价值判断。 |
| `seo-product-led` | `dtc-seo-storefront` | 工具规格已覆盖且更贴合商品推荐；不采用强制 email gate。 |
| `seo-pre-audit` | 当前明确排除 agency sales 场景 | 不采纳。它服务于销售前准备，不是当前 DTC 运营/研发主场景。 |
| `problematique-metier` | `dtc-seo` 的商业优先级可借鉴 | 不新增独立 skill；只保留“从真实商品、订单、利润与证据选择优先问题”的思想。 |

## 4. 建议采纳的具体改造

### P0.1 修正 Quick Win 排序和 CTR 证据语义

**官方依据**：Organikk 的 `seo-quick-win` 当前文件要求优先使用同站、相近排名、相同查询类型和设备的内部 CTR 参考；外部曲线只能是参考假设，不应写成确定损失的点击。商业优先级应先于 CTR 和曝光量。[O2]

**当前差距**：

- `skills/dtc-seo-keywords/scripts/analyze_gsc_csv.py` 使用固定 `CTR_BENCHMARK`。
- 脚本计算 `estimated_click_upside` 并将其作为 Quick Win 的第一排序键。
- 用仓库自带样例复现时，`what is kiln dried hardwood` 得到 `estimated_click_upside = 322`，排在商业购买词之前。这不是假设性风险，而是当前样例实际发生的错误业务排序。
- `ai_resistant_visit_likely` 由正则分类直接给出布尔结论，容易把启发式判断表现成事实。

**适配方案**：

1. 排序改为：业务页/购买意图 → 可验证的内部 CTR 异常 → 曝光量仅用于同级决胜。
2. 输出 `ctr_reference_type = internal_segmented | external_indicative | unavailable` 和参考样本范围。
3. 删除确定语义的“预计新增/损失点击”；如保留外部 CTR 曲线，只能显示为 `indicative_hypothesis`，不得承诺结果。
4. 将 AI 点击保留能力改为 `click_resistance_hypothesis` 或高/中/低，并记录触发依据；零点击词可转向 GEO 引用目标，而不是直接放弃。
5. 在 `scripts/validate_skills.py` 增加业务断言：样例中的商业 PLP/PDP 必须排在纯定义词之前。

### P0.2 增加蚕食治理的确认门禁

**官方依据**：Organikk 将两个 URL 同现视为候选，不直接视为冲突；先检查时间上是共存还是轮换、国家/设备是否不同、Canonical 归因及内容是否互补。融合和 301 需要更高等级的证据，“不处理”可以是正常结论。[O2]

**当前差距**：`dtc-seo-keywords` 在脚本发现同查询多 URL 后，较快进入“选主页面 + 301/Canonical/Intent Split”。

**适配方案**：

1. 脚本输出命名为 `exact_query_coexistence_candidates`；蚕食是后续语义裁决，不是 CSV 查询结果本身。
2. 状态流固定为：`coexistence_observed → conflict_probable → conflict_confirmed`，允许 `no_action` 和 `insufficient_data`。
3. 301、合并、改 URL 前必须满足：两页内容已读、Canonical 已核查、时间/国家/设备切片已核查、目标页和回滚方案明确。
4. 在总控的 Pre-Decision Verdict Card 中补 `Risk` 和 `Dependency`；区分“修复已部署”和“SEO 结果已观察”。

### P1.1 增加内容相关性与证据充分性审计

**官方依据**：`seo-contenu-pertinence` 审计已存在页面，而非生成写作 Brief。核心检查为：真实 SERP 格式、未回答的关键问题、重要主张的证据、相对站内其他页面的独特价值，以及所读版本是原始 HTML 还是渲染 DOM。[O2]

**适配位置**：并入 `dtc-seo-content`，不新建第七个顶层 skill。

**双层实现**：

- Layer 1：复用 `fetch_page.py` 获取 TDK、正文、标题、表格、链接和渲染风险，并记录审计 URL、日期、市场和版本。
- Layer 2：LLM 根据真实 SERP 和页面内容输出每页审计表：

| URL | 查询与市场 | 读取版本 | SERP 主格式 | 未回答的具体问题 | 未支撑的重要主张 | 独特价值 | Title/Meta | 动作 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |

不要用字数或通用 E-E-A-T 清单替代问题覆盖；范围应是有理由选择的核心商业页和代表性模板样本，不必全站逐页审计。

### P1.2 增加 SERP 聚类与证据可用性预决策

**官方依据**：`seo-clustering-mots-cles` 将 SERP overlap 作为首选分组依据；没有 SERP 时，语义/意图聚类只能标记为待验证假设。每个 cluster 映射一个主 URL，并先检查已有页面。[O2]

**适配位置**：扩展 `dtc-seo-keywords` 和现有关键词到页面映射表。

**建议输出**：

| Cluster | Pivot | SERP overlap 证据 | 页面类型 | 现有 URL | 决策 | 证据素材状态 | 未满足条件 |
| --- | --- | --- | --- | --- | --- | --- | --- |

决策限定为 `Upgrade Existing / Create / Merge Candidate / Section Only / Reject / Blocked`。`Create` 前同时检查 SERP、真实 SKU/受众需求和独特证据。pSEO 同样采用“每页必须有真实数据、案例或测量”，删除或弱化当前难以计算的“40% primary value differs”门槛；也不采纳 Organikk 自己的“30% 文本重复”替代指标。

### P1.3 让 GSC 为真实内链图提供优先级

**官方依据**：`maillage-interne-gsc` 将 GSC 页面和查询数据用于内链机会排序，输出 source、target、anchor、context 和优先原因。[O2]

**当前差距**：`analyze_internal_links.py` 能发现真实图上的孤儿页、弱锚文本和缺少商业链接的导购页，但没有 GSC 输入；GSC 分析则位于另一个脚本中，两者没有联表。

**适配方案**：

1. 给现有脚本增加可选 `--gsc-pages-csv` / `--gsc-query-page-csv`，保留零依赖。
2. 真实链接图负责回答“是否存在链接”，GSC 只负责回答“哪些目标值得优先”。
3. 优先顺序：核心业务页且正文入链不足 → 交易/决策查询位置 4–15 的目标 → 90 天对比下降的页面 → 其他。
4. 输出 `Source → Target → Anchor → Insertion Context → Evidence → Priority Reason → Verification`。
5. 不采用 Organikk 文件中“没有次主题查询就疑似孤儿”的推断；孤儿页必须由抓取或本地链接图证明。

### P1.4 采用派生式 Schema 与稳定实体引用

**官方依据**：`seo-donnees-structurees` 的核心架构是单一 Schema 模块、站点级 Organization/WebSite/Person 节点、稳定 `@id` 引用，以及从页面数据派生 Schema，而非每个模板手工填写。[O2]

**适配位置**：扩展 `dtc-seo-geo-schema`，保留当前更强的 DTC `ProductGroup`、库存、配送、退货和可见内容一致性规则。

**建议增加**：

- 站点级实体只定义一次，页面通过 `@id` 引用，避免作者、出版社和组织信息互相矛盾。
- Article、FAQ、Product、Offer 等字段从内容模型或商品数据源生成，禁止双份手工维护。
- `check_schema.py` 增加同 `@id` 冲突、重复实体和引用完整性检查。
- 不根据 H2 中出现“steps/tutorial”等词就自动生成 HowTo；没有真实结构化步骤就不发 HowTo。

### P1.5 建立 GEO 可复测观测与行动台账

**官方公开信息**：Stratégie GEO 公开页强调 buyer question panel、跨引擎答案与引用记录、阶段人工确认，以及连接需求/leads 的 90 天行动路线。[O3]

**当前基础**：`dtc-seo-geo-schema` 已有 5–10 个 buyer prompts、六级 GEO Evidence Ladder，并正确声明单次测试只是日期化样本。

**适配方案**：不新增 GEO 大技能，增加一个 Markdown 或 JSONL 模板，保存：

| 字段 | 内容 |
| --- | --- |
| 面板定义 | 买家问题、市场、语言、设备/账号环境、对应 PLP/PDP/Guide |
| 单次观测 | 引擎、日期、原始答案、引用 URL、品牌是否被提及/推荐、竞品 |
| 证据分级 | eligible / retrieved / cited / mentioned / recommended / converted |
| 行动 | 要补的页面、证据资产、第三方 corroboration、负责人、复核日期 |
| 结果 | 后续引用变化、GSC/分析数据、合格线索或订单；未知就写 unknown |

同一面板分多次采样，不能把一次回答当作稳定排名；动作进入 90 天 roadmap 前保留人工确认。

## 5. 后续可选，而非当前主线

1. **真实性能采集器**：当前 CWV 主要是静态风险识别。后续可提供可选 Lighthouse + PageSpeed Insights/CrUX 执行器，实验室数据用于定位，现场 p75 用于判断是否通过；不破坏零依赖默认路径。[O2]
2. **内容源与 Sitemap 差异**：审计时可接收 `urls.txt` 或本地路由清单，验证“应发布 URL 是否进入 Sitemap”和“Sitemap 是否出现源清单外 URL”。[O2]
3. **轻量实验复盘**：Organikk 部分技能包含 claims、predictions、mistakes ledger 和“数据可自动记录、代码只能人工修改”的原则。可借鉴其实验记录思想，但不复制私有 loop-kit、绝对路径和自动 hook。[O2]

## 6. 明确不采纳

- **不把 22 个技能全部安装或平移进仓库。** 大量能力与现有模块同名重复，会增加路由歧义和维护成本。
- **不采用 Grounding Score、Surprise Score、Confidence Score 或综合 SEO 分数。** 当前仓库禁止虚荣评分，且这些分数没有可复现校准数据。
- **不把固定文本重复率、字数或 `lastmod > 6 个月` 当作内容质量/索引事实。** 它们最多是需要核查的线索。
- **不抓 Google `site:` 结果来断言未索引。** 大规模场景优先使用官方 Search Console/URL Inspection 能力；无数据时输出 unknown。
- **不强制所有公开页添加 FAQ，不把 FAQPage/llms.txt 当作排名保证。** 当前仓库对富结果资格和 `llms.txt` 的限制说明应保留。
- **不采用 Product-Led 的强制邮箱解锁和付费流量验证作为通用 DTC 规则。** 它们属于特定获客策略，不是 SEO/GEO 必要条件。
- **不复制 Organikk 的 Obsidian 私有路径、内部报告模板依赖、hook 和自修改 loop。** 只吸收可独立验证的方法。
- **不引入 `seo-pre-audit`。** 当前总控明确排除 agency sales CRM 和 cold-pitch 场景。

## 7. 推荐落地顺序

### 第一批：证据与决策正确性

- 改造 `analyze_gsc_csv.py` 的 Quick Win 排序、CTR 参考和 AI 风险标签。
- 改造蚕食状态流与高风险动作门禁。
- 在 `scripts/validate_skills.py` 增加业务排序和状态语义测试，而不只是 smoke test。

### 第二批：增长工作流缺口

- 在 `dtc-seo-content` 增加内容相关性审计。
- 在 `dtc-seo-keywords` 增加 SERP 聚类与证据可用性预决策。
- 给 `analyze_internal_links.py` 增加可选 GSC 联表。

### 第三批：GEO 工程化与持续观测

- 在 `dtc-seo-geo-schema` 增加派生式 Schema、`@id` 引用规则和检查器。
- 增加 GEO prompt/citation/action 观测模板，并接入现有 90 天路线图。

**最终建议：采纳方法和证据门禁，不采纳技能数量与私有工作流外壳。**

## 8. 落地状态（2026-12-04）

上述两项 P0 和五项 P1 已在当前工作区实现，保持 `1+5` 架构和 Python 零第三方依赖：

- GSC Quick Win 已改为业务优先级、CTR 证据和曝光量排序；内部 CTR 分段排除品牌查询，外部参考只作假设，不再输出点击增量。
- 同查询多 URL 输出已改为 `exact_query_coexistence_candidates`，技能和模板包含三态确认、高风险人工审批和 `no_action` / `insufficient_data`。
- 内容相关性审计、SERP overlap 聚类、GSC 内链联表、实体 `@id` 图审计和 GEO 复测台账均已接入对应专项技能。
- 总控增加 `Risk`、`Dependency` 和部署后结果验证状态；pSEO 改为逐页真实证据门禁。
- 设计中明确排除的 Lighthouse、URL Inspection API 和 Obsidian 自动化不在本次实现范围内。

设计、计划和验证入口：

- [实现设计](../superpowers/specs/2026-12-04-organikk-enhancements-design.md)
- [实施计划](../superpowers/plans/2026-12-04-organikk-enhancements.md)
- `python3 -m unittest discover -s tests -v`：38 项行为测试
- `python3 scripts/validate_skills.py`：6 个 skills、5 个脚本 smoke tests，并执行行为测试
