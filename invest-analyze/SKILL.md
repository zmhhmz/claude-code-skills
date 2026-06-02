---
name: invest-analyze
description: Comprehensive stock investment analysis with multi-analyst consensus, DCF valuation, technical analysis, and trading signals. No API key required - uses local web tools.
argument-hint: <TICKER> [--quick] [--full] [--dcf] [--tech] [--sentiment]
allowed-tools: Bash, WebSearch, WebFetch
---

# Stock Investment Analysis

Comprehensive stock analysis combining multi-analyst perspectives, rigorous valuation, technical analysis, and sentiment signals. All data gathered via web search - no API keys needed.

## Activation

When the user provides a stock ticker (e.g., "分析AAPL", "analyze TSLA", "NVDA投资分析"), perform a full analysis. Use the argument flags to control depth:

- **No flag / --full**: Complete 5-phase analysis (default)
- **--quick**: Rapid scan with key metrics and signal only
- **--dcf**: Deep DCF valuation focus
- **--tech**: Technical analysis focus
- **--sentiment**: Sentiment & market signals focus

## Data Gathering

Use `tvly search` to gather all required data. Execute searches in parallel for efficiency.

### Phase 0: Data Collection (Parallel Searches)

Run these searches simultaneously using multiple Bash calls:

```bash
# 1. Financial fundamentals
tvly search "{TICKER} stock revenue earnings financial metrics 2025 2026" --max-results 5 --json

# 2. Valuation & analyst coverage
tvly search "{TICKER} stock price target analyst rating valuation" --max-results 5 --json

# 3. Technical analysis & chart signals
tvly search "{TICKER} stock technical analysis support resistance RSI MACD" --max-results 5 --json

# 4. News & sentiment
tvly search "{TICKER} stock news recent developments sentiment" --max-results 5 --time-range month --json

# 5. Insider & institutional activity
tvly search "{TICKER} insider trading institutional ownership 13F" --max-results 5 --json

# 6. Competitive landscape
tvly search "{TICKER} competitors market share industry comparison" --max-results 5 --json
```

If search results reference key pages (SEC filings, earnings reports), use `tvly extract` to get full content.

---

## Analysis Framework

### Phase 1: Business & Competitive Foundation

**Company Overview:**
- Business model, revenue segments, geographic mix
- Competitive moat assessment (brand, network effects, switching costs, cost advantages, patents)
- Industry position and addressable market

**Porter's Five Forces Assessment:**
| Force | Rating (1-5) | Key Factor |
|-------|-------------|------------|
| Threat of New Entrants | | |
| Supplier Bargaining Power | | |
| Buyer Bargaining Power | | |
| Threat of Substitutes | | |
| Competitive Rivalry | | |

**Business Quality Score (0-10):** Based on moat durability, financial health, consistency of returns.

---

### Phase 2: Fundamental Analysis

**Financial Statement Summary:**

| Metric | Current | YoY Change | 5Y Trend |
|--------|---------|-----------|----------|
| Revenue ($B) | | | |
| Revenue Growth (%) | | | |
| Gross Margin (%) | | | |
| Operating Margin (%) | | | |
| Net Margin (%) | | | |
| FCF ($B) | | | |
| FCF Margin (%) | | | |
| Net Debt ($B) | | | |
| Debt/Equity | | | |
| Current Ratio | | | |

**Quality Scoring:**

**Piotroski F-Score (0-9):**
- Profitability: Positive ROA (+1), Positive OCF (+1), Increasing ROA (+1), OCF > Net Income (+1)
- Leverage/Liquidity: Decreasing Debt/Equity (+1), Increasing Current Ratio (+1), No Dilution (+1)
- Operating Efficiency: Increasing Gross Margin (+1), Increasing Asset Turnover (+1)
- Score: ___/9 (8-9 = Strong, 0-2 = Weak)

**ROIC vs WACC:**
- ROIC > WACC = Value Creation (+ spread = ___ bps)
- ROIC < WACC = Value Destruction

**Valuation Multiples:**

| Metric | Company | Industry Avg | 5Y Avg | Assessment |
|--------|---------|-------------|--------|------------|
| P/E (TTM) | | | | |
| P/E (FWD) | | | | |
| EV/EBITDA | | | | |
| P/S | | | | |
| PEG | | | | |
| FCF Yield | | | | |

---

### Phase 3: Valuation (DCF + Multi-Method)

#### DCF Model (Rigorous)

**Base Metrics:**
- TTM FCF, FCF Margin, Shares Outstanding, Net Debt, SBC adjustment

**Assumption Summary (Three Scenarios):**

| Scenario | Prob | Rev CAGR (Y1-5) | FCF Margin (Y5) | WACC | Terminal g |
|----------|------|-----------------|------------------|------|------------|
| Bull | 20% | [higher] | [higher] | [lower] | 2.5% |
| Base | 60% | [consensus] | [stable] | [base] | 2.0% |
| Bear | 20% | [lower] | [compressed] | [higher] | 1.5% |

**WACC Calculation:**
```
Ke = Rf + beta × ERP (+ size premium if small/mid-cap)
Kd = Interest/Debt × (1 - Tax Rate)
WACC = Ke × (E/V) + Kd × (D/V)

Risk Profile         WACC Range
Low risk (utility)   6-8%
Medium risk          8-11%
High risk            11-15%
```

**10-Year Cash Flow Projection (Base Case):**
```
Year    Revenue    FCF Margin    FCF    Discount Factor    PV(FCF)
1       [value]    [%]           [val]  1/(1+WACC)^1       [val]
2       [value]    [%]           [val]  1/(1+WACC)^2       [val]
...
10      [value]    [%]           [val]  1/(1+WACC)^10      [val]
──────────────────────────────────────────────────────────────
Sum PV(FCF)                                             [val]
PV(Terminal Value)                                      [val]
Enterprise Value                                        [val]
Less: Net Debt                                          [val]
Equity Value                                            [val]
Intrinsic Value/Share                                   $[val]
```

**Sensitivity Table (5x5):**
```
              Terminal Growth Rate
WACC     1.0%    1.5%    2.0%    2.5%    3.0%
6.0%    $xxx    $xxx    $xxx    $xxx    $xxx
7.0%    $xxx    $xxx    $xxx    $xxx    $xxx
8.0%    $xxx    $xxx    $xxx    $xxx    $xxx  <-- Base
9.0%    $xxx    $xxx    $xxx    $xxx    $xxx
10.0%   $xxx    $xxx    $xxx    $xxx    $xxx
```

#### Multi-Method Football Field

| Method | Bear | Base | Bull | Confidence |
|--------|------|------|------|------------|
| DCF | $___ | $___ | $___ | HIGH/MED/LOW |
| Comparable Companies | $___ | $___ | $___ | HIGH/MED/LOW |
| EV/EBITDA Multiple | $___ | $___ | $___ | HIGH/MED/LOW |
| P/E Multiple | $___ | $___ | $___ | HIGH/MED/LOW |
| **Composite IV** | **$___** | **$___** | **$___** | |

**Margin of Safety Assessment:**
```
>30% discount  = Compelling value
10-30%         = Fair value
0-10%          = Fairly priced
10-30% premium = Expensive
>30% premium   = Very expensive
```

---

### Phase 4: Multi-Analyst Consensus

Simulate analysis from multiple investment perspectives. Each analyst provides an independent signal.

#### Analyst Frameworks

**Warren Buffett (Value):**
- Circle of competence, durable moat, management quality
- Key thresholds: ROE >15%, D/E <0.5, Op Margin >15%, Margin of Safety >20%

**Ben Graham (Deep Value):**
- Graham Number = sqrt(22.5 × EPS × BVPS)
- Net-Net working capital analysis
- Strict margin of safety (>33%)

**Peter Lynch (GARP):**
- PEG ratio analysis (PEG <1.0 = undervalued)
- Growth classification (slow grower, stalwart, fast grower, cyclical, turnaround)
- Insider ownership alignment

**Aswath Damodaran (Academic Valuation):**
- Rigorous DCF with CAPM-based WACC
- Growth rate tied to reinvestment (g = ROC × Reinvestment Rate)
- Cross-validation of multiples

**Stanley Druckenmiller (Macro):**
- Macro regime assessment (rates, inflation, dollar, commodity cycle)
- Sector rotation positioning
- Asymmetric risk/reward focus

**Cathie Wood (Innovation):**
- Disruption potential and TAM expansion
- Technology adoption curves
- 5-year forward growth premium justification

**Michael Burry (Contrarian):**
- Contrarian signal: What is the market missing?
- Distress/liquidation value
- Contrarian indicator from consensus positioning

#### Consensus Aggregation

| Analyst | Signal | Confidence | Key Insight |
|---------|--------|-----------|-------------|
| Buffett | BULL/NEUTRAL/BEAR | 0-100% | [1 sentence] |
| Graham | BULL/NEUTRAL/BEAR | 0-100% | [1 sentence] |
| Lynch | BULL/NEUTRAL/BEAR | 0-100% | [1 sentence] |
| Damodaran | BULL/NEUTRAL/BEAR | 0-100% | [1 sentence] |
| Druckenmiller | BULL/NEUTRAL/BEAR | 0-100% | [1 sentence] |
| Wood | BULL/NEUTRAL/BEAR | 0-100% | [1 sentence] |
| Burry | BULL/NEUTRAL/BEAR | 0-100% | [1 sentence] |

**Consensus:**
- Bullish: ___/7 | Neutral: ___/7 | Bearish: ___/7
- Weighted Confidence: ___%
- Consensus Signal: BULLISH / NEUTRAL / BEARISH

---

### Phase 5: Technical Analysis & Timing

**Trend Structure:**
- Primary trend: Uptrend / Downtrend / Sideways
- Key MAs: SMA 20, 50, 200 position relative to price

**Technical Indicators:**
| Indicator | Value | Signal |
|-----------|-------|--------|
| RSI (14) | ___ | Overbought >70 / Oversold <30 |
| MACD | ___ | Bullish/Bearish crossover |
| ADX | ___ | Strong trend >25 / Weak <20 |
| Bollinger Bands | ___ | Squeeze / Expansion |
| Volume Trend | ___ | Accumulation / Distribution |

**Multi-Timeframe Alignment:**
| Timeframe | Trend | Key Signal | Alignment |
|-----------|-------|-----------|-----------|
| Weekly (Higher) | | | |
| Daily (Primary) | | | |
| 4H (Entry) | | | |
| **Overall** | | **Score: _/3** | |

**Support & Resistance:**
| Level | Price | Strength | Type |
|-------|-------|----------|------|
| R2 | $___ | Strong | Historical high |
| R1 | $___ | Medium | Recent rejection |
| S1 | $___ | Medium | Recent support |
| S2 | $___ | Strong | Key accumulation |

**Options Intelligence (if available):**
- Put/Call Ratio: ___ (Bullish <0.7 / Bearish >1.0)
- Implied Volatility: ___ (vs Historical Vol)
- Notable unusual activity

---

### Phase 6: Sentiment & Market Signals

**Insider Activity:**
- Net insider buying/selling (last 3 months)
- Key executive transactions with dollar amounts
- Pattern: Accumulation / Distribution / Neutral

**Institutional Ownership:**
- Ownership percentage and trend
- Recent 13F changes (adding/reducing)
- Notable holders and their track records

**News Sentiment:**
- Recent headlines analysis (positive/negative/neutral count)
- Key themes and narratives
- Catalyst timeline

---

## Composite Score Card

```
Component                Weight    Sub-Score    Weighted    Assessment
──────────────────────────────────────────────────────────────────────
Business Quality          25%      [X.X]        [X.XX]      Excellent/Good/Fair/Weak
Valuation                 25%      [X.X]        [X.XX]      Deep Value/Fair/Expensive
Analyst Consensus         15%      [X.X]        [X.XX]      Bullish/Neutral/Bearish
Technical Setup           15%      [X.X]        [X.XX]      Strong/Moderate/Weak
Sentiment & Signals       10%      [X.X]        [X.XX]      Bullish/Neutral/Bearish
Risk Profile              10%      [X.X]        [X.XX]      Low/Medium/High
──────────────────────────────────────────────────────────────────────
COMPOSITE SCORE          100%                   [X.X / 10]  [Rating]
```

**Score Interpretation:**
- 8.5-10.0: Strong Buy (all signals aligned)
- 7.0-8.4: Buy (most signals positive)
- 5.5-6.9: Hold/Watchlist (mixed signals)
- 4.0-5.4: Underweight (mostly negative)
- 0.0-3.9: Sell/Avoid (strong negative)

---

## Final Report Structure

### 1. Investment Thesis (2-3 paragraphs)
Core thesis with the single most important insight.

### 2. Bull Case (3-5 points)
Quantifiable bullish factors with supporting evidence.

### 3. Bear Case (3-5 points)
Key risks with probability and impact on intrinsic value.

### 4. Valuation Summary
```
Intrinsic Value per Share:
  Bull Case:     $___     Upside: +___%
  Base Case:     $___     Upside/Downside: +/-___%
  Bear Case:     $___     Downside: -___%
  Probability-Weighted: $___

Current Price: $___
Margin of Safety: ___%
```

### 5. Entry & Exit Strategy
- Ideal entry range: $___ - $___
- Base target: $___ (timeframe: ___ months)
- Bull target: $___
- Stop-loss: $___ (thesis invalidation level)
- Position sizing: ___% (based on conviction: Aggressive 5-7% / Moderate 2-4% / Starter 1-2%)

### 6. Monitoring Plan
- Key metrics to track quarterly
- Thesis-changing events
- Next catalyst dates

### 7. Conflict Resolution
- Document any conflicting signals across analysts/methods
- Flag as "Monitor Only" if deeply contradictory

---

## Investment Signal

End every analysis with:
```
╔══════════════════════════════════════════════╗
║              INVESTMENT SIGNAL               ║
╠══════════════════════════════════════════════╣
║ Signal:      BULLISH / NEUTRAL / BEARISH     ║
║ Confidence:  HIGH / MEDIUM / LOW             ║
║ Horizon:     SHORT / MEDIUM / LONG-TERM      ║
║ Score:       X.X / 10                        ║
╠══════════════════════════════════════════════╣
║ Action:      BUY / HOLD / SELL               ║
║ Conviction:  STRONG / MODERATE / WEAK        ║
║ Target:      $___                            ║
║ Stop Loss:   $___                            ║
║ Position:    ___%                            ║
╚══════════════════════════════════════════════╝
```

**Score Guide:** 8.0-10.0 Strongly Bullish | 6.0-7.9 Moderately Bullish | 4.0-5.9 Neutral | 2.0-3.9 Moderately Bearish | 0.0-1.9 Strongly Bearish
**Confidence:** HIGH (strong data, clear signals) | MEDIUM (mixed signals) | LOW (limited data, conflicting)
**Horizon:** SHORT (1wk-3mo) | MEDIUM (3mo-1yr) | LONG (1yr+)

---

## Quick Mode (--quick)

For quick scans, skip detailed DCF and multi-analyst sections. Focus on:
1. Key financial metrics snapshot
2. Current valuation vs peers
3. Technical signal (trend + RSI + MACD)
4. Recent news catalyst
5. Investment Signal block

Output should be concise (under 500 words).

---

## Quality Standards

- All metrics must include specific numbers and timeframes
- Always present bull AND bear cases
- Use probability weightings for scenarios
- Document conflicting signals explicitly
- Fundamental analysis overrides short-term technicals
- Include position sizing based on conviction
- Always include disclaimer

---

**Disclaimer:** Educational analysis only. Not financial advice. Past performance does not guarantee future results. Consult qualified financial professionals before making investment decisions.
