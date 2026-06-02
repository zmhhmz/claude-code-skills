# Financial Arbitrage Research - Design Spec

> This document is the unified handoff artifact for design definition and execution constraints. It combines visual specifications, content outline, speaker-notes requirements, and implementation boundaries needed by downstream roles.

## I. Project Information

| Item | Value |
| ---- | ----- |
| **Project Name** | Financial Arbitrage Research |
| **Canvas Format** | PPT 16:9 (1280×720) |
| **Page Count** | 10 pages |
| **Design Style** | Exhibit (Top Consulting) |
| **Target Audience** | Quant traders, fund managers, financial analysts |
| **Use Case** | Professional training, investment decision reports, academic seminars |
| **Created Date** | 2026-04-17 |

---

## II. Canvas Specification

| Property | Value |
| -------- | ----- |
| **Format** | PPT 16:9 |
| **Dimensions** | 1280×720 |
| **viewBox** | `0 0 1280 720` |
| **Margins** | 40px all sides |
| **Content Area** | 1200×640 (centered) |

---

## III. Visual Theme

### Theme Style

- **Style**: Exhibit (Top Consulting)
- **Theme**: Dark theme (deep navy background)
- **Tone**: Professional, authoritative, data-driven, conclusion-first

### Color Scheme

| Role | HEX | Purpose |
| ---- | --- | ------- |
| **Background** | `#0A1929` | Deep navy background (Exhibit dark theme) |
| **Secondary bg** | `#1A2942` | Card background, section background |
| **Primary** | `#003366` | Navy blue - title decorations, key sections |
| **Accent** | `#D4AF37` | Gold - data highlights, key information |
| **Secondary accent** | `#1565C0` | Bright blue - gradient transitions |
| **Body text** | `#FFFFFF` | Main body text |
| **Secondary text** | `#B0BEC5` | Captions, annotations |
| **Tertiary text** | `#78909C` | Supplementary info, footers |
| **Border/divider** | `#37474F` | Card borders, divider lines |
| **Success** | `#2E7D32` | Positive indicators |
| **Warning** | `#C62828` | Risk markers |

### Gradient Scheme (Exhibit Style)

```xml
<!-- Title gradient - gold accent -->
<linearGradient id="titleGradient" x1="0%" y1="0%" x2="100%" y2="0%">
  <stop offset="0%" stop-color="#D4AF37"/>
  <stop offset="100%" stop-color="#B8960C"/>
</linearGradient>

<!-- Top bar gradient - navy to deep navy -->
<linearGradient id="topBarGradient" x1="0%" y1="0%" x2="100%" y2="0%">
  <stop offset="0%" stop-color="#003366"/>
  <stop offset="100%" stop-color="#001A33"/>
</linearGradient>

<!-- Background decorative gradient -->
<radialGradient id="bgDecor" cx="85%" cy="15%" r="45%">
  <stop offset="0%" stop-color="#D4AF37" stop-opacity="0.08"/>
  <stop offset="100%" stop-color="#D4AF37" stop-opacity="0"/>
</radialGradient>
```

---

## IV. Typography System

### Font Plan

**Recommended preset**: P1 (Modern business/tech)

| Role | Chinese | English | Fallback |
| ---- | ------- | ------- | -------- |
| **Title** | Microsoft YaHei | Arial | SimHei |
| **Body** | Microsoft YaHei | Calibri | Arial |
| **Code** | - | Consolas | Monaco |
| **Emphasis** | SimHei | Arial Black | Microsoft YaHei |

**Font stack**: `"Microsoft YaHei", "PingFang SC", "Heiti SC", Arial, sans-serif`

### Font Size Hierarchy

**Baseline**: Body font size = 18px (dense content - 6+ points per page)

| Purpose | Ratio | 18px baseline | Weight |
| ------- | ----- | -------------- | ------ |
| Cover title | 3x | 54px | Bold |
| Chapter title | 2x | 36px | Bold |
| Content title | 1.75x | 32px | Bold |
| Subtitle | 1.4x | 25px | SemiBold |
| **Body content** | **1x** | **18px** | Regular |
| Annotation | 0.8x | 14px | Regular |
| Page number/date | 0.6x | 11px | Regular |

---

## V. Layout Principles

### Page Structure (Exhibit Template)

- **Header area**: 80px height - Gradient top bar + title
- **Content area**: 560px height - Main content zone
- **Footer area**: 80px height - Dark takeaway box + rigorous footer

### Exhibit-Specific Elements

- **Gradient top bar**: 80px height, navy gradient
- **Dark takeaway box**: Bottom 80px, key insight/message
- **Confidential marking**: Top right corner (if needed)
- **Rigorous footer**: Page number, date, copyright

### Common Layout Modes

| Mode | Suitable Scenarios |
| ---- | ----------------- |
| **Single column centered** | Covers, conclusions, key points |
| **Left-right split (5:5)** | Comparisons, dual concepts |
| **Left-right split (4:6)** | Text-dominant with supporting visual |
| **Top-bottom split** | Processes, timelines, risk layers |
| **Three/four column cards** | Feature lists, arbitrage types |
| **Matrix grid** | Comparative analysis, risk categories |

### Spacing Specification

| Element | Recommended Range | Current Project |
| ------- | ---------------- | --------------- |
| Card gap | 24px | 24px |
| Content block gap | 28px | 28px |
| Card padding | 24px | 24px |
| Card border radius | 6px | 6px (Exhibit sharp style) |
| Icon-text gap | 12px | 12px |
| Single-row card height | 520px | 520px |
| Double-row card height | 260px each | 260px |
| Three-column card width | 380px each | 380px |

---

## VI. Icon Usage Specification

### Source

- **Built-in icon library**: `templates/icons/chunk/` (sharp geometric style)
- **Usage method**: Placeholder format `{{icon:category/icon-name}}`
- **Library**: `chunk` (直线几何风格，专业感强)

### Recommended Icon List

| Purpose | Icon Path | Page |
| ------- | --------- | ---- |
| Arbitrage concept | `{{icon:chart-line}}` | Slide 02 |
| Market/Efficiency | `{{icon/trending-up}}` | Slide 02 |
| Statistics | `{{icon/chart-bar}}` | Slide 03 |
| Triangle/Cycle | `{{icon/refresh-cw}}` | Slide 04 |
| Deal/Merger | `{{icon/building}}` | Slide 05 |
| Bond/Fixed Income | `{{icon/file-text}}` | Slide 06 |
| Risk Warning | `{{icon/alert-triangle}}` | Slide 07 |
| Case Study | `{{icon/book-open}}` | Slide 08 |
| Technology | `{{icon/database}}` | Slide 09 |
| Future/Trend | `{{icon/compass}}` | Slide 10 |

---

## VII. Visualization Reference List

> Data visualization templates from `templates/charts/charts_index.json`

| Visualization Type | Reference Template | Used In | Purpose |
| ------------------ | ------------------ | ------- | ------- |
| horizontal_process | `templates/charts/horizontal_process.svg` | Slide 04 | APT model formula display |
| comparison_table | `templates/charts/comparison_table.svg` | Slide 05 | Arbitrage types comparison |
| vertical_list | `templates/charts/vertical_list.svg` | Slide 06 | Stat arb implementation steps |
| two_column_comparison | `templates/charts/two_column_comparison.svg` | Slide 07 | Triangular arb mechanics |
| risk_matrix | `templates/charts/risk_matrix.svg` | Slide 09 | Risk categories display |
| numbered_steps | `templates/charts/numbered_steps.svg` | Slide 08 | Merger arb process |

---

## VIII. Image Resource List

**No images required** - Data-driven content, using visualization templates only.

---

## IX. Content Outline

### Part 1: Introduction

#### Slide 01 - Cover

- **Layout**: Full-screen dark background + centered title with gold accent
- **Title**: 金融套利模型研究
- **Subtitle**: Financial Arbitrage Models: Theory & Practice
- **Info**: 量化交易策略深度解析 | 2026

### Part 2: Core Concepts

#### Slide 02 - 套利基本概念

- **Layout**: Two-column split - left: definition, right: theoretical foundation
- **Title**: 套利核心概念与理论基础
- **Key Takeaway**: 无风险收益源于市场价格偏离内在价值的短暂窗口
- **Content**:
  - **Left: What is Arbitrage?**
    - 同时买卖相关资产以利用价格差异获利
    - 目标：利用市场低效获取无风险收益
    - 基本原理：价格偏离内在价值时进行交易
  - **Right: Theoretical Foundation**
    - 一价定律：相同资产在不同市场应有相同价格
    - 无套利定价理论(APT)：Stephen Ross (1976)
    - 多因子模型：r = rf + β1RP1 + β2RP2 + ... + βnRPn

#### Slide 03 - 主要套利类型概览

- **Layout**: Three-column cards (6 types in 2 rows)
- **Title**: 六大套利策略全景
- **Key Takeaway**: 不同套利策略针对不同的市场低效，各有其适用场景与风险特征
- **Visualization**: comparison_table
- **Content**:
  - **Row 1**: 空间套利 | 统计套利 | 三角套利
  - **Row 2**: 并购套利 | 可转债套利 | 固定收益套利
  - Each with brief: 核心逻辑 | 适用市场 | 风险等级

### Part 3: Strategy Deep Dive

#### Slide 04 - 统计套利详解

- **Layout**: Top-bottom split - top: features, bottom: implementation flow
- **Title**: 统计套利：量化交易的核心策略
- **Key Takeaway**: 均值回归是核心，但模型失效风险需警惕
- **Visualization**: vertical_list
- **Content**:
  - **Core Features**:
    - Beta中性（消除市场风险）
    - 短期持有（秒到天）
    - 高换手率
    - 全自动化执行
  - **Implementation Flow**:
    1. 评分阶段：给每个股票打分
    2. 风险削减：构建中性组合
    3. 动态再平衡：维持Delta中性
  - **Key Risk**: 2007量化危机 - 模型同质化导致连锁反应

#### Slide 05 - 三角套利

- **Layout**: Left-right split - left: mechanics, right: market characteristics
- **Title**: 三角套利：速度的较量
- **Key Takeaway**: 机会稍纵即逝，毫秒决定胜负
- **Visualization**: two_column_comparison
- **Content**:
  - **Left: Strategy Mechanics**
    - 涉及三种货币/资产
    - 利用交叉汇率差异
    - 隐含汇率 vs 市场汇率
    - Example: EUR/USD × USD/GBP vs EUR/GBP
  - **Right: Market Reality**
    - 95%机会持续<5秒
    - 60%机会持续<1秒
    - 94%价差仅1基点
    - 高流动性时期机会更多
    - "电子交易军备竞赛"

#### Slide 06 - 并购套利

- **Layout**: Top-bottom - top: strategy types, bottom: success factors & risks
- **Title**: 并购套利：事件驱动的博弈
- **Key Takeaway**: 成功率预测是关键，风险收益高度不对称
- **Visualization**: numbered_steps
- **Content**:
  - **Strategy Types**:
    - 现金并购：买入目标股票
    - 股票并购：买入目标+做空收购方
  - **Success Predictors**:
    - 敌意收购：38%成功率
    - 友好收购：82%成功率
    - 套利者持股提升成功概率
  - **Risk Profile**:
    - 破产时损失巨大（-50%+）
    - 成功时收益有限（+5-15%）
    - 市场下跌时相关性飙升

#### Slide 07 - 可转债与固定收益套利

- **Layout**: Two-column split - equal width
- **Title**: 固定收益领域的套利智慧
- **Key Takeaway**: "压路机前捡镍币" - 小收益、大风险
- **Content**:
  - **Left: Convertible Arbitrage**
    - 做多可转债 + 做空正股
    - Delta中性对冲
    - 收益来源：利息 + 动态对冲
    - 风险：信用事件（GM 2005）、流动性危机（1987）
  - **Right: Fixed Income Strategies**
    - 掉期价差套利
    - 收益率曲线套利
    - 抵押贷款套利(MBS)
    - 波动率套利
    - 资本结构套利

### Part 4: Risk & Applications

#### Slide 08 - 风险与限制

- **Layout**: Risk matrix layout - three risk categories
- **Title**: 套利策略的系统性风险
- **Key Takeaway**: 理论无风险，实践中风险无处不在
- **Visualization**: risk_matrix
- **Content**:
  - **Execution Risks**:
    - 交易成本抵消收益
    - 执行延迟导致机会消失
    - 流动性不足
  - **Model Risks**:
    - 统计关系可能是虚假的
    - 历史关系可能失效
    - 需要持续更新模型
  - **Market Risks**:
    - 极端市场事件（LTCM 1998）
    - 危机时期相关性飙升
    - 模型同质化踩踏

#### Slide 09 - 实际应用案例

- **Layout**: Top-bottom - top: failure cases, bottom: China market specifics
- **Title**: 从失败中学习：案例与启示
- **Key Takeaway**: 理解失败是成功套利的必要条件
- **Content**:
  - **Failure Cases**:
    - **LTCM 1998**: 过度杠杆(25:1) + 流动性危机
      - Nobel奖得主团队
      - 两个月亏损46亿美元
      - 教训：流动性风险被低估
    - **2007量化危机**: 模型同质化
      - 多只量化基金同时暴跌
      - 强制平盘连锁反应
      - 教训：策略拥挤度风险
  - **China Market Specifics**:
    - 卖空限制
    - T+1交易制度
    - 10%涨跌停板
    - 对套利策略的影响：均值回归受限，需调整策略

### Part 5: Requirements & Future

#### Slide 10 - 技术要求与未来趋势

- **Layout**: Left-right split - left: infrastructure, right: future trends
- **Title**: 套利交易的现在与未来
- **Key Takeaway**: 技术军备竞赛持续升级，AI成为核心竞争力
- **Content**:
  - **Left: Infrastructure Requirements**
    - **Computing**: 高性能计算系统
    - **Network**: 低延迟交易网络（微秒级）
    - **Data**: 大数据处理能力
    - **Talent**: 量化分析师、系统开发、风险管理
    - **Data Sources**: 历史数据、实时行情、替代数据
  - **Right: Future Trends**
    - **Technology**:
      - AI/机器学习优化策略
      - 量子计算潜在影响
      - 区块链技术应用
    - **Market Evolution**:
      - 电子化程度提高
      - 全球市场一体化
      - 监管协调加强
      - 竞争加剧、收益压缩

---

## X. Speaker Notes Requirements

Generate corresponding speaker note files for each page, saved to the `notes/` directory:

- **File naming**: Match SVG names, e.g., `01_cover.md`
- **Total duration**: ~20-25 minutes
- **Notes style**: Professional, data-driven, conclusion-first
- **Presentation purpose**: Inform and persuade - educate on arbitrage models while highlighting risks

### Content Structure for Notes:
1. Opening/hook (first 30 seconds)
2. Key message (core takeaway)
3. Supporting data points
4. Transition to next slide

---

## XI. Technical Constraints Reminder

### SVG Generation Must Follow:

1. viewBox: `0 0 1280 720`
2. Background uses `<rect>` elements
3. Text wrapping uses `<tspan>` (`<foreignObject>` FORBIDDEN)
4. Transparency uses `fill-opacity` / `stroke-opacity`; `rgba()` FORBIDDEN
5. FORBIDDEN: `clipPath`, `mask`, `<style>`, `class`, `foreignObject`
6. FORBIDDEN: `textPath`, `animate*`, `script`
7. `marker-start` / `marker-end` conditionally allowed: `<marker>` must be in `<defs>`, `orient="auto"`, shape must be triangle / diamond / circle

### PPT Compatibility Rules:

- `<g opacity="...">` FORBIDDEN (group opacity); set on each child element individually
- Image transparency uses overlay mask layer (`<rect fill="bg-color" opacity="0.x"/>`)
- Inline styles only; external CSS and `@font-face` FORBIDDEN

### Exhibit Template Specific Rules:

- Dark theme: Background `#0A1929`, text `#FFFFFF`
- Gradient top bar: 80px height, navy gradient
- Dark takeaway box: Bottom 80px, key insight
- Sharp corners: border-radius 6px max
- Gold accent for key data: `#D4AF37`
- Conclusion-first: Page title = core insight
