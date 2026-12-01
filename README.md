<p align="center">
  <img src="assets/logo.svg" width="88" height="88" alt="dtc-seo-skill logo" />
</p>

<h1 align="center">dtc-seo-skill</h1>

<p align="center">
  <b>专为 DTC 品牌独立站打造的实战派 SEO + GEO（AI 搜索可见性）Agent Skills 套件</b><br/>
  确定性 Python 脚本取证 · 严格证据闸门 · 「运营 + 研发」双角色即插即用交付
</p>

<p align="center">
  <b>简体中文</b> · <a href="README.en.md">English</a> · <a href="examples/prompt-cheatsheet.md">14 大实战提问速查表</a>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Agent_Skills-Compatible-6366f1?style=flat-square" alt="Agent Skills Spec" />
  <img src="https://img.shields.io/badge/Python_3-Zero_Dependencies-10b981?style=flat-square" alt="Zero Pip Dependencies" />
  <img src="https://img.shields.io/badge/Focus-DTC_Storefronts-f59e0b?style=flat-square" alt="DTC Storefronts" />
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-blue?style=flat-square" alt="MIT License" /></a>
</p>

---

## 为什么做这个仓库？

市面上很多通用 SEO Prompt 或巨型技能包在落地 **DTC 品牌独立站** 时经常遇到三大痛点：
1. **角色割裂**：要么全吐代码（运营看不懂没法填后台），要么全是“建议丰富内容”的废话（研发还得二次翻译成规则）。
2. **幻觉式审计**：没发真实请求就凭空断言“页面缺少 H1”，或者没有 API 却瞎编关键词月搜索量与虚假综合打分。
3. **非电商噪音干扰**：混杂大量线下门店地图包（Local GBP）、B2B 行业话术或代运营销售模板，却漏掉了 **Collection 聚合页、多维筛选器 URL 膨胀、多变体 `ProductGroup`、断货页权重保留、买家异议转化与导购页商业内链** 等独立站真正决定生死的细节。

`dtc-seo-skill` 采用 **「Layer 1 零依赖 Python 标准库脚本取证 + Layer 2 大模型语义裁决」** 双层架构，聚焦一件事：**让独立站运营人员和技术人员用最快速度解决真实的 SEO 与 GEO（Google AI Overviews / ChatGPT Search / Perplexity）增长问题。**

---

## 一行命令安装

支持 **Claude Code、Cursor、Google Antigravity、OpenAI Codex、Windsurf** 等所有兼容开放 `SKILL.md` 规范的客户端（仅需本机已装 Python 3，**无需 `pip install` 任何第三方包**）：

```bash
# 推荐：通过 Skills CLI 一键安装全部技能
npx skills add Lee-NG915/dtc-seo-skill

# 查看包含的子技能列表
npx skills add Lee-NG915/dtc-seo-skill --list

# 或按需只装某一个子技能（每个子技能均完全独立自包含）
npx skills add Lee-NG915/dtc-seo-skill --skill dtc-seo-audit
```

<details>
<summary><b>其他安装方式（Claude Code Plugin / Git Clone）</b></summary>

**Claude Code 插件市场安装：**
```bash
/plugin marketplace add Lee-NG915/dtc-seo-skill
/plugin install dtc-seo-skill
```

**手动克隆到项目的 `.agents/skills/`：**
```bash
git clone https://github.com/Lee-NG915/dtc-seo-skill.git
mkdir -p .agents/skills && cp -r dtc-seo-skill/skills/* .agents/skills/
```
</details>

---

## 核心架构：`1 个总控路由 + 5 大实战技能`

首次在项目中运行时，`dtc-seo` 可自动生成 `.agents/seo-context.md`（记录独立站技术栈、目标市场、核心品类 PLP/PDP、买家异议点与核心竞品），后续所有模块自动共享上下文：

| 技能包 | 核心解决的问题 | 内置确定性脚本 / 模板 | 覆盖独立站核心版块 |
| :--- | :--- | :--- | :--- |
| **[`dtc-seo`](skills/dtc-seo/SKILL.md)** | 全站 90 天增长路线图、自然流量下滑排障、`.agents/seo-context.md` 初始化与任务分发 | 严格证据闸门（`Observed` / `Inferred` / `Unknown`） | 全站策略与路由 |
| **[`dtc-seo-audit`](skills/dtc-seo-audit/SKILL.md)** | **9 点索引审计**、Sitemap 目录资产盘点、多维筛选器/变体/断货 4 态治理、**CWV 慢页面提速**、Hreflang 校验 | `audit_site.py` · `fetch_page.py` · `render_html_report.py`（直出独立 HTML 报告） | 首页 / PLP / PDP / 多市场 |
| **[`dtc-seo-keywords`](skills/dtc-seo-keywords/SKILL.md)** | 高购买意图与抗 AI 零点击选词、**GSC 排名 3–12 名快速见效项**、**关键词蚕食治理**、**品类×场景×属性矩阵** | `analyze_gsc_csv.py`（秒级解析中英文 GSC 导出 CSV） | Collection / PDP / 选购专题 |
| **[`dtc-seo-storefront`](skills/dtc-seo-storefront/SKILL.md)** | Collection(PLP) / 商详页(PDP) 架构、**买家异议转证据**、**5–7 条战略 FAQ**、**程序化 SEO(pSEO)**、**选购计算器小工具规格** | 防薄内容门禁模板 + 交互式工具产品/研发双规格书 | Collection (PLP) / 商详页 (PDP) |
| **[`dtc-seo-content`](skills/dtc-seo-content/SKILL.md)** | **AEO 导购内容簇**、带强制证据槽位的 **Content Brief**、**语义实体与核查表**、**向 Collection/PDP 输血的商业内链** | `analyze_internal_links.py`（无需 GSC，支持直接扫本地代码目录或线上站） | 购买指南 / 对比评测页 / 站内内链 |
| **[`dtc-seo-geo-schema`](skills/dtc-seo-geo-schema/SKILL.md)** | `ProductGroup`/物流退换货/`FAQPage` JSON-LD 校验与生成、**AI 爬虫准入矩阵**（区分 `OAI-SearchBot` 与 `GPTBot`）、**GEO 可引用块改造**、`llms.txt` | `check_schema.py`（同时校验 JSON 语法 + 富结果字段 + 页面可见文本一致性） | 全站结构化数据 & AI 检索 |

---

## 覆盖的 14 大高频实战场景（运营 & 研发拿来即用）

完整提问模板见 👉 **[`examples/prompt-cheatsheet.md`](examples/prompt-cheatsheet.md)**

### 👩‍💼 运营人员直接这样问（无需写代码，直接拿表格与文案）
- **GSC 快速提分（3–12 名）**：`分析 examples/sample-gsc-export.csv（排除品牌词 demohome），找出排名 3–12 名的快速见效项，直接给我改写好的 Title、Meta、首屏要点和内链建议。`
- **关键词蚕食裁决**：`检查这份 GSC 表里有哪些词出现两个页面互相抢排名？告诉我保留哪个主页面，另一个做 301 合并还是拆分意图。`
- **品类 × 场景 × 属性扩页矩阵**：`围绕 modular sofa 构建品类×场景×属性矩阵，区分哪些建二级 Collection 聚合页，哪些写购买指南。`
- **买家异议处理 & 战略性 FAQ**：`针对客户怕沙发进不了窄电梯门、怕猫抓坏面料的顾虑，输出商详页异议证据模块 + 6 条可被 AI 独立引用的战略性 FAQ。`
- **AEO 导购内容簇 & 内容简报**：`围绕核心品类规划 AEO 导购内容簇，并为支柱指南页生成带强制实测数据槽位（Evidence Slot）的写作简报。`

### 👨‍💻 技术人员直接这样问（脚本取证 + 精确到文件的代码修复）
- **全站 9 点索引审计 + 可视化报告**：`对 https://your-site.com 运行全站技术与 9 点索引审计，盘点 Sitemap 目录结构，并输出 HTML 报告到 reports/ 目录。`
- **电商筛选器防膨胀 & 断货页治理**：`审查当前 Shopify / Next.js 仓库的分类页筛选参数 Canonical、分页链接和断货商品状态码，给我最小化代码修改补丁。`
- **Core Web Vitals 手术**：`扫描首页、PLP 和 PDP 模板，定位首屏 LCP 图片懒加载错误和阻塞 INP 的第三方评论/弹窗脚本，输出优化代码。`
- **Schema 一致性校验 & AI 搜索准入**：`对商详页运行 check_schema.py，补齐带物流与退换货政策的 ProductGroup JSON-LD，并配置放行 OAI-SearchBot 与 PerplexityBot 的 robots.txt。`
- **代码级内链扫描 & 选购小工具开发**：`扫描独立站导购内容目录找出未导流到 Collection/PDP 的孤岛页与漏损内链；并帮我设计实现一个“客厅与入户门宽沙发尺寸计算器”组件。`

---

## 专业边界承诺（Built-in Evidence Gates）

1. **绝不伪造指标**：没有接入 GSC 或关键词工具导出时，搜索量、KD 一律标明 `unknown`，绝不编造数字。
2. **绝不搞虚荣打分**：不输出毫无工程意义的“综合得分 82 分”，只输出带证据类型的 `P1 阻塞项 / P2 快速提分项 / P3 长期壁垒项`。
3. **恪守官方规则**：严格区分 `robots.txt`（抓取控制）与 `noindex`（索引控制）；严格区分 Schema 语法通过、Google 富结果资格与实际展示；如实说明 `llms.txt` 不影响 Google 排名但有助于 Agent 读取。

---

## 本地自检与贡献

修改或扩展技能后，运行内置零依赖校验器验证所有 `SKILL.md` 规范、相对链接与脚本端到端测试：

```bash
python3 scripts/validate_skills.py
```

## License

[MIT](LICENSE)
