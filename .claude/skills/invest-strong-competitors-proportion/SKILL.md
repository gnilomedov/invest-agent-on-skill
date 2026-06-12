# SKILL.md — Portfolio Construction & Relative Valuation Workflow

## Trigger

User explicitly asks to construct a portfolio, run a valuation workflow, or allocate capital across a set of tickers.

## Description

Construct a risk-adjusted portfolio allocation from a set of tickers using competitive analysis, adjusted valuations, and staged capital deployment.

---

# 0. Portfolio Profile Assumption

- Risk level: **moderate → slightly conservative**
- Time horizon: **medium-term (12–36 months)**
- Structure goal:
  - core stability
  - selective growth exposure
  - convex optionality
- Capital:
  - Phase 1: $100k (initial allocation)
  - Phase 2: +$100k (conditional deployment / rebalance layer)

---

# 1. INPUT

The user provides a list of tickers. Example:

```
DOCS CRM MSFT
```

No assumptions about sector — tickers can span any industry.

---

# 2. COMPETITIVE LANDSCAPE MAPPING

For each ticker in the input list:

### Step 2.1 — Identify ecosystem peers

Use web research to find:
- Direct competitors (same market)
- Functional substitutes (same budget pool)
- Vertical alternatives (industry-specific peers)

### Step 2.2 — Map relative positioning

For each ticker, describe:
- Where it sits in its competitive landscape (leader / challenger / niche)
- Key competitive advantages or moats
- Vulnerability to disruption or share loss

---

# 3. BUSINESS STABILITY ANALYSIS

Score each company across four dimensions. **Moat quality carries the highest weight** — it is the primary determinant of long-term stability and directly influences allocation sizing. A company with a wide, durable moat receives a higher stability score and therefore a larger portfolio share.

## 3.1 Moat quality (primary factor — highest weight in stability score)

Assess the **type, width, and durability** of the competitive moat:

| Moat type | Description | Durability |
|-----------|-------------|------------|
| Scarce physical assets | Irreplaceable infrastructure (nuclear plants, spectrum, pipelines) | Very high — cannot be replicated |
| Network effects | Value scales with user base (platforms, exchanges, marketplaces) | High — but vulnerable to disruption |
| Switching costs / lock-in | Deep integration, proprietary formats, certified ecosystems | High — erodes slowly |
| Cost advantage / scale | Lowest-cost producer, economies of scale | Medium-High — can be matched over time |
| Intangible assets | Patents, brands, regulatory licenses, data assets | Medium — time-limited or attackable |
| No moat | Commodity product, low barriers to entry | Low — stability score capped at 5 |

Score moat quality 1–10:
- **9–10**: Wide moat, irreplaceable assets, multi-layer defense (e.g., nuclear fleet + long-term PPAs + regulatory barriers)
- **7–8**: Strong moat, durable but single-layer (e.g., ecosystem lock-in OR scale, not both)
- **5–6**: Narrow moat, defensible but under pressure (e.g., brand + switching costs, but competitors closing gap)
- **3–4**: Weak moat, low barriers (e.g., commodity-like product with some brand recognition)
- **1–2**: No moat, pure commodity or undifferentiated offering

**Moat quality directly influences allocation**: companies with moat scores 8+ qualify as core anchor candidates and receive higher weights. Companies with moat scores below 5 are capped at convexity/optionality sizing (≤10% of portfolio).

## 3.2 Revenue quality

Assess using **sector-appropriate durability proxies**:

| Sector                | Primary durability metrics                                              |
|-----------------------|-------------------------------------------------------------------------|
| Software/SaaS         | Subscription mix, net retention, contract duration                      |
| Financial Services    | Deposit franchise stability, loan book diversification, NIM consistency |
| Energy / Utilities    | Reserve life, hedging coverage, PPA contract duration, capacity markets |
| Healthcare            | Member retention, contract renewals, payer mix                          |
| Industrials           | Backlog depth, order book growth, contract visibility                   |
| Consumer/Retail       | Brand loyalty, recurring revenue %, channel diversification             |
| General               | Revenue model type, cyclicality exposure, customer concentration        |

Also assess **revenue-driver correlation** — flag when revenue is tightly coupled to an external volatile asset (crypto prices, commodity prices, ad market cycles).

## 3.3 Demand predictability
- Contract duration / backlog visibility
- Switching costs
- Ecosystem lock-in

## 3.4 Margin resilience
- Operating leverage trajectory
- R&D intensity stability (or equivalent: provision coverage for banks, exploration spend for energy)
- Ability to sustain pricing power

## Stability score calculation

Compute a weighted stability score (1–10):
- **Moat quality**: 40% weight
- **Revenue quality**: 25% weight
- **Demand predictability**: 20% weight
- **Margin resilience**: 15% weight

Qualitative label:
- **8–10**: High stability → core anchor candidate
- **5–7**: Medium stability → re-rating candidate or defensive compounder
- **1–4**: Low stability → convexity / optionality only

---

# 4. SENTIMENT REGIME ANALYSIS

Determine the current market regime for the sectors represented in the input tickers.

## Inputs (from web research):
- Sector multiples compression/expansion trends
- Narrative exposure (AI, regulation, macro themes)
- Macro liquidity regime
- Earnings revisions trend (upgrades vs downgrades)

## Output classification:

- 🟢 Risk-on (expansion / euphoria / multiple expansion)
- 🟡 Neutral (selective rotation, mixed signals)
- 🔴 Risk-off (multiple compression / earnings downgrades)

Classify at both the overall market level and per-sector level if tickers span multiple sectors.

---

# 5. VALUATION FRAMEWORK (ADJUSTED MULTIPLES)

## 5.1 Data source

Retrieve current and forward valuation metrics from **Yahoo Finance** for each ticker.

## 5.2 Base metrics — sector-aware selection

Select primary valuation multiples based on sector:

| Sector | Primary multiples | Secondary / sanity check |
|--------|------------------|--------------------------|
| Software/SaaS | Forward P/E, Forward P/S, EV/Sales | EV/GP, Rule-of-40 (rev growth + FCF margin) |
| Financial Services | Forward P/E, P/TBV (tangible book) | ROE vs COE, dividend yield |
| Energy | Forward P/E, EV/EBITDA | FCF yield, dividend yield |
| Healthcare | Forward P/E, EV/EBITDA | P/S for high-growth biotech |
| Semiconductors | Forward P/E, EV/Sales | P/S for hypergrowth names |
| General | Forward P/E, EV/EBITDA, P/B | Forward P/S |

**Guard**: If forward P/E is negative or unavailable (pre-profit or deeply cyclical), exclude it and substitute EV/GP or EV/Sales as the primary multiple. Note this in the output.

## 5.3 Adjustment layer (critical)

Adjust forward multiples based on **forecast reliability**:

### Forecast reliability factor

For each ticker, assess how accurate analyst consensus estimates have historically been:
- Companies with stable, predictable earnings → low adjustment (reliability 0.9–1.0)
- Companies with moderate estimate variance → medium adjustment (reliability 0.7–0.8)
- Companies with high cyclicality, ad-dependency, or volatile earnings → high adjustment (reliability 0.5–0.7)

Use recent earnings surprise history and estimate revision patterns (from Yahoo Finance or web research) to determine the reliability score.

## 5.4 Output

Produce a table:

| Ticker | Forward P/E | Forward P/S | Adjusted P/E | Adjusted P/S | Reliability Score |
|--------|-------------|-------------|--------------|--------------|-------------------|

Adjusted multiple = Forward multiple / Reliability Score (higher adjusted multiple = more expensive on a risk-adjusted basis).

---

# 6. STRUCTURAL PRICE ANALYSIS (SECONDARY SIGNAL)

Use Yahoo Finance historical price and volume data as a *supporting layer only*.

## 6.1 Volume Profile
- Identify High Volume Nodes (HVN) → equilibrium / mean reversion zones
- Identify Low Volume Nodes (LVN) → acceleration zones / breakout corridors

## 6.2 Elliott Wave (bias only)
- Impulse pattern → continuation bias
- Corrective pattern → mean reversion bias
- Base / accumulation → optionality / breakout candidate

⚠️ Do NOT use Elliott Wave as a deterministic forecasting tool. Use only to inform directional bias.

---

# 7. CAPITAL ALLOCATION (PHASE 1 — $100k)

Goal:
> Build initial exposure structure with optionality for future rebalancing.

## Process

Based on the analysis from sections 2–6, assign each ticker a **role**:

- **Core anchor** — high stability, high reliability, trend leader → largest weight
- **Defensive compounder** — stable margins, predictable demand → moderate weight
- **Re-rating candidate** — undervalued relative to adjusted multiples, catalyst potential → moderate weight
- **Convexity / optionality** — high upside asymmetry, lower reliability → smallest weight

## Allocation rules

- No single position > 40%
- No single position < 5%
- Weights must reflect the stability scores, adjusted valuations, and sentiment regime

### Adaptive core constraint

If **at least one ticker** scores stability 8+ (High):
- Core anchors collectively ≥ 50% of portfolio
- Convexity positions collectively ≤ 20% of portfolio

If **no ticker** scores stability 8+ (all growth / all speculative):
- Highest-stability positions collectively ≥ 35%
- Maximum combined convexity + re-rating weight ≤ 65%
- Flag portfolio as "elevated risk profile" in the output

Produce a table:

| Ticker | Weight | Role | Rationale |
|--------|--------|------|-----------|

---

# 8. CAPITAL ALLOCATION (PHASE 2 — +$100k)

This phase is **conditional**, based on market evolution after Phase 1 deployment.

Define allocation adjustments for three scenarios:

## Scenario A — Risk-on breakout regime
- Which positions to increase and why
- Which positions remain as anchors

## Scenario B — Mean reversion / risk-off regime
- Which positions to increase on dips (value accumulation)
- Conditions for adding to convexity positions
- Which positions to hold flat or trim

## Scenario C — Mixed / neutral regime
- Balanced scaling logic
- Emphasis criteria

---

# 9. REBALANCING LOGIC

Define rebalancing triggers derived from the analysis:

## Add exposure when:
- Price enters HVN (value zone accumulation)
- Confirmed breakout above LVN with volume
- Earnings beat + upward revision cycle
- Sentiment regime upgrade for the sector

## Reduce exposure when:
- Rejection at LVN breakout (failed breakout)
- Sentiment divergence vs fundamentals
- Forward estimate deterioration
- Reliability score degrades (widening estimate variance)

---

# 10. FINAL OUTPUT STRUCTURE

Every run of this skill must produce all of the following:

## 10.1 Risk-adjusted valuation table
- All tickers with adjusted valuations, sentiment regime, and stability scores

## 10.2 Competitive landscape summary
- Key peers and positioning for each ticker

## 10.3 Allocation Phase 1 ($100k)
- Weighted table with roles and rationale

## 10.4 Conditional Phase 2 (+$100k scenarios)
- Three scenario-based allocation plans

## 10.5 Rebalancing triggers
- Specific conditions for adding or reducing each position

## 10.6 Key insight summary
- What is priced correctly
- What is mispriced due to sentiment or forecast bias
- Where convexity / asymmetric upside exists

---

# CORE PRINCIPLE

> "We are not predicting price. We are allocating capital across regimes of probability-weighted liquidity zones."

---

# DATA SOURCES

- **Primary**: Yahoo Finance (current metrics, historical OHLCV data, analyst estimates, earnings history)
- **Secondary**: Web research (competitive landscape, sentiment, macro regime, news)
- **Automated**: Run the fetch script to get all data at once:
  ```
  python3 src/ad-hoc-scripts/fetch_ticker_data.py TICKER1 TICKER2 ...
  ```
  Options:
  - `--output file.json` — write to file instead of stdout
  - `--history-period 2y` — change price history period (default: 1y)

  The script outputs JSON with: fundamentals (sector-aware), earnings history, computed reliability scores, full daily OHLCV data, and pre-computed Volume Profile (HVN/LVN zones).

- **Kick-start mechanism** (when running from Claude Code with network restrictions):
  ```bash
  echo 'cd /w/invest-agent-on-skill/src/ad-hoc-scripts && python3.12 fetch_ticker_data.py TICKER1 TICKER2 2>&1' > /tmp/kick-start.part && mv /tmp/kick-start{.part,}
  ```
  Read results from `/tmp/kick-start-out` (requires `kick-start-watcher.sh` running in user's terminal).

---

# END OF SKILL FILE
