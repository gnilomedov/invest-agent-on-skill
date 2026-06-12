#!/usr/bin/env python3
"""
Fetch and accumulate portfolio analysis data from Yahoo Finance.

Usage:
    python fetch_ticker_data.py AAPL MSFT GOOGL
    python fetch_ticker_data.py --output data.json AAPL MSFT GOOGL
    python fetch_ticker_data.py --history-period 2y AAPL MSFT
"""

import argparse
import json
import sys
from datetime import datetime

import yfinance as yf


SECTOR_METRICS = {
    "Financial Services": [
        "bookValue", "tangibleBookValue", "netInterestIncome",
    ],
    "Energy": [
        "bookValue",
    ],
    "Healthcare": [
        "bookValue",
    ],
}


def fetch_ticker_fundamentals(ticker_symbol: str) -> dict:
    t = yf.Ticker(ticker_symbol)
    info = t.info
    sector = info.get("sector", "")

    data = {
        "ticker": ticker_symbol,
        "name": info.get("longName") or info.get("shortName", ""),
        "sector": sector,
        "industry": info.get("industry", ""),
        "market_cap": info.get("marketCap"),
        "currency": info.get("currency", "USD"),

        # valuation multiples
        "forward_pe": info.get("forwardPE"),
        "trailing_pe": info.get("trailingPE"),
        "forward_ps": info.get("priceToSalesTrailing12Months"),
        "ev_to_sales": info.get("enterpriseToRevenue"),
        "ev_to_ebitda": info.get("enterpriseToEbitda"),
        "price_to_book": info.get("priceToBook"),

        # growth & profitability
        "revenue_growth": info.get("revenueGrowth"),
        "earnings_growth": info.get("earningsGrowth"),
        "profit_margin": info.get("profitMargins"),
        "operating_margin": info.get("operatingMargins"),
        "gross_margin": info.get("grossMargins"),
        "return_on_equity": info.get("returnOnEquity"),

        # balance sheet health
        "debt_to_equity": info.get("debtToEquity"),
        "current_ratio": info.get("currentRatio"),
        "free_cash_flow": info.get("freeCashflow"),

        # analyst estimates
        "target_mean_price": info.get("targetMeanPrice"),
        "target_high_price": info.get("targetHighPrice"),
        "target_low_price": info.get("targetLowPrice"),
        "recommendation_key": info.get("recommendationKey", ""),
        "number_of_analyst_opinions": info.get("numberOfAnalystOpinions"),

        # price context
        "current_price": info.get("currentPrice") or info.get("regularMarketPrice"),
        "fifty_two_week_high": info.get("fiftyTwoWeekHigh"),
        "fifty_two_week_low": info.get("fiftyTwoWeekLow"),
        "fifty_day_average": info.get("fiftyDayAverage"),
        "two_hundred_day_average": info.get("twoHundredDayAverage"),
        "beta": info.get("beta"),

        # dividend
        "dividend_yield": info.get("dividendYield"),
        "payout_ratio": info.get("payoutRatio"),
    }

    extra_keys = SECTOR_METRICS.get(sector, [])
    for key in extra_keys:
        data[f"sector_{key}"] = info.get(key)

    return data


def fetch_analyst_data(ticker_symbol: str) -> dict:
    t = yf.Ticker(ticker_symbol)
    result = {}

    try:
        rec = t.recommendations
        if rec is not None and not rec.empty:
            recent = rec.tail(10)
            result["recent_recommendations"] = [
                {
                    "date": str(idx.date()) if hasattr(idx, "date") else str(idx),
                    "firm": row.get("Firm", ""),
                    "to_grade": row.get("To Grade", ""),
                    "from_grade": row.get("From Grade", ""),
                    "action": row.get("Action", ""),
                }
                for idx, row in recent.iterrows()
            ]
    except Exception:
        pass

    try:
        rec_sum = t.recommendations_summary
        if rec_sum is not None and not rec_sum.empty:
            result["recommendations_summary"] = rec_sum.to_dict(orient="records")
    except Exception:
        pass

    try:
        holders = t.institutional_holders
        if holders is not None and not holders.empty:
            top5 = holders.head(5)
            result["top_institutional_holders"] = [
                {
                    "holder": row.get("Holder", ""),
                    "shares": row.get("Shares"),
                    "value": row.get("Value"),
                    "pct_out": row.get("% Out"),
                }
                for _, row in top5.iterrows()
            ]
    except Exception:
        pass

    try:
        insiders = t.insider_transactions
        if insiders is not None and not insiders.empty:
            recent_ins = insiders.head(5)
            result["recent_insider_transactions"] = [
                {
                    "insider": row.get("Insider", ""),
                    "relation": row.get("Relation", ""),
                    "transaction": row.get("Transaction", ""),
                    "shares": row.get("Shares"),
                    "value": row.get("Value"),
                }
                for _, row in recent_ins.iterrows()
            ]
    except Exception:
        pass

    return result


def fetch_earnings_history(ticker_symbol: str) -> list[dict]:
    t = yf.Ticker(ticker_symbol)
    earnings = t.earnings_history
    if earnings is None or earnings.empty:
        return []

    records = []
    for _, row in earnings.iterrows():
        records.append({
            "date": str(row.name.date()) if hasattr(row.name, "date") else str(row.name),
            "eps_estimate": row.get("epsEstimate"),
            "eps_actual": row.get("epsActual"),
            "surprise_pct": row.get("surprisePercent"),
        })
    return records


def compute_reliability_score(earnings_history: list[dict]) -> float | None:
    surprises = [
        abs(e["surprise_pct"])
        for e in earnings_history
        if e.get("surprise_pct") is not None
    ]
    if not surprises:
        return None

    avg_surprise = sum(surprises) / len(surprises)

    if avg_surprise <= 0.05:
        return 1.0
    elif avg_surprise <= 0.10:
        return 0.9
    elif avg_surprise <= 0.20:
        return 0.8
    elif avg_surprise <= 0.35:
        return 0.7
    else:
        return 0.6


def compute_technical_indicators(ohlcv: list[dict]) -> dict:
    if len(ohlcv) < 26:
        return {}

    closes = [d["close"] for d in ohlcv]
    volumes = [d["volume"] for d in ohlcv]

    indicators = {}

    # Simple Moving Averages
    for window in [20, 50, 200]:
        if len(closes) >= window:
            sma = sum(closes[-window:]) / window
            indicators[f"sma_{window}"] = round(sma, 2)

    # EMA helper
    def ema(data, period):
        if len(data) < period:
            return []
        k = 2 / (period + 1)
        result = [sum(data[:period]) / period]
        for price in data[period:]:
            result.append(price * k + result[-1] * (1 - k))
        return result

    # MACD (12, 26, 9)
    ema12 = ema(closes, 12)
    ema26 = ema(closes, 26)
    if ema12 and ema26:
        offset = len(ema12) - len(ema26)
        macd_line = [ema12[i + offset] - ema26[i] for i in range(len(ema26))]
        signal_line = ema(macd_line, 9)
        if macd_line and signal_line:
            indicators["macd"] = round(macd_line[-1], 4)
            indicators["macd_signal"] = round(signal_line[-1], 4)
            indicators["macd_histogram"] = round(macd_line[-1] - signal_line[-1], 4)

    # RSI (14-period)
    if len(closes) >= 15:
        deltas = [closes[i] - closes[i - 1] for i in range(1, len(closes))]
        gains = [max(d, 0) for d in deltas[:14]]
        losses = [abs(min(d, 0)) for d in deltas[:14]]
        avg_gain = sum(gains) / 14
        avg_loss = sum(losses) / 14

        for d in deltas[14:]:
            avg_gain = (avg_gain * 13 + max(d, 0)) / 14
            avg_loss = (avg_loss * 13 + abs(min(d, 0))) / 14

        if avg_loss == 0:
            indicators["rsi_14"] = 100.0
        else:
            rs = avg_gain / avg_loss
            indicators["rsi_14"] = round(100 - (100 / (1 + rs)), 2)

    # Bollinger Bands (20-period, 2 std dev)
    if len(closes) >= 20:
        window = closes[-20:]
        sma20 = sum(window) / 20
        variance = sum((p - sma20) ** 2 for p in window) / 20
        std = variance ** 0.5
        indicators["bb_upper"] = round(sma20 + 2 * std, 2)
        indicators["bb_middle"] = round(sma20, 2)
        indicators["bb_lower"] = round(sma20 - 2 * std, 2)
        current = closes[-1]
        bb_width = indicators["bb_upper"] - indicators["bb_lower"]
        if bb_width > 0:
            indicators["bb_pct_b"] = round((current - indicators["bb_lower"]) / bb_width, 4)

    # Average True Range (14-period)
    if len(ohlcv) >= 15:
        trs = []
        for i in range(1, len(ohlcv)):
            h = ohlcv[i]["high"]
            l = ohlcv[i]["low"]
            pc = ohlcv[i - 1]["close"]
            tr = max(h - l, abs(h - pc), abs(l - pc))
            trs.append(tr)
        atr = sum(trs[-14:]) / 14
        indicators["atr_14"] = round(atr, 2)

    # On-Balance Volume
    obv = 0
    for i in range(1, len(closes)):
        if closes[i] > closes[i - 1]:
            obv += volumes[i]
        elif closes[i] < closes[i - 1]:
            obv -= volumes[i]
    indicators["obv"] = obv

    # Volume-weighted average price (20-day)
    if len(ohlcv) >= 20:
        recent = ohlcv[-20:]
        total_vol = sum(d["volume"] for d in recent)
        if total_vol > 0:
            vwap = sum(
                d["close"] * d["volume"] for d in recent
            ) / total_vol
            indicators["vwap_20d"] = round(vwap, 2)

    return indicators


def fetch_ohlcv_history(ticker_symbol: str, period: str = "1y") -> dict:
    t = yf.Ticker(ticker_symbol)
    hist = t.history(period=period)
    if hist.empty:
        return {"period": period, "data_points": 0, "ohlcv": [], "volume_profile": {}, "indicators": {}}

    ohlcv = []
    for date, row in hist.iterrows():
        ohlcv.append({
            "date": str(date.date()),
            "open": round(float(row["Open"]), 2),
            "high": round(float(row["High"]), 2),
            "low": round(float(row["Low"]), 2),
            "close": round(float(row["Close"]), 2),
            "volume": int(row["Volume"]),
        })

    closes = [d["close"] for d in ohlcv]
    volumes = [d["volume"] for d in ohlcv]

    volume_profile = compute_volume_profile(ohlcv)
    indicators = compute_technical_indicators(ohlcv)

    return {
        "period": period,
        "data_points": len(ohlcv),
        "price_min": min(closes),
        "price_max": max(closes),
        "price_current": closes[-1],
        "avg_volume": round(sum(volumes) / len(volumes)),
        "indicators": indicators,
        "volume_profile": volume_profile,
        "ohlcv": ohlcv,
    }


def compute_volume_profile(ohlcv: list[dict], num_bins: int = 20) -> dict:
    if not ohlcv:
        return {}

    prices = [d["close"] for d in ohlcv]
    price_min = min(prices)
    price_max = max(prices)

    if price_max == price_min:
        return {"bins": [], "hvn": [], "lvn": []}

    bin_size = (price_max - price_min) / num_bins

    bins = []
    for i in range(num_bins):
        low = price_min + i * bin_size
        high = low + bin_size
        total_vol = sum(
            d["volume"] for d in ohlcv
            if low <= d["close"] < high or (i == num_bins - 1 and d["close"] == high)
        )
        bins.append({
            "price_low": round(low, 2),
            "price_high": round(high, 2),
            "price_mid": round((low + high) / 2, 2),
            "total_volume": total_vol,
        })

    vols = [b["total_volume"] for b in bins]
    if not vols or max(vols) == 0:
        return {"bins": bins, "hvn": [], "lvn": []}

    avg_vol = sum(vols) / len(vols)
    hvn_threshold = avg_vol * 1.3
    lvn_threshold = avg_vol * 0.5

    hvn = [
        {"price_range": f"{b['price_low']}-{b['price_high']}", "volume": b["total_volume"]}
        for b in bins if b["total_volume"] >= hvn_threshold
    ]
    lvn = [
        {"price_range": f"{b['price_low']}-{b['price_high']}", "volume": b["total_volume"]}
        for b in bins if 0 < b["total_volume"] <= lvn_threshold
    ]

    return {
        "num_bins": num_bins,
        "bin_size": round(bin_size, 2),
        "hvn": hvn,
        "lvn": lvn,
        "bins": bins,
    }


def fetch_all(tickers: list[str], history_period: str = "1y") -> dict:
    results = {}
    for symbol in tickers:
        symbol = symbol.upper().strip()
        print(f"Fetching {symbol}...", file=sys.stderr)
        try:
            fundamentals = fetch_ticker_fundamentals(symbol)
            earnings = fetch_earnings_history(symbol)
            reliability = compute_reliability_score(earnings)
            price_hist = fetch_ohlcv_history(symbol, period=history_period)
            analyst = fetch_analyst_data(symbol)

            results[symbol] = {
                "fundamentals": fundamentals,
                "earnings_history": earnings,
                "reliability_score": reliability,
                "analyst_data": analyst,
                "price_history": price_hist,
            }
        except Exception as e:
            print(f"  ERROR fetching {symbol}: {e}", file=sys.stderr)
            results[symbol] = {"error": str(e)}

    return {
        "fetched_at": datetime.now().isoformat(),
        "tickers": results,
    }


def main():
    parser = argparse.ArgumentParser(
        description="Fetch portfolio analysis data from Yahoo Finance"
    )
    parser.add_argument("tickers", nargs="+", help="Ticker symbols to fetch")
    parser.add_argument(
        "--output", "-o",
        help="Output JSON file path (default: stdout)",
    )
    parser.add_argument(
        "--history-period",
        default="1y",
        help="Price history period (default: 1y). Examples: 6mo, 1y, 2y, 5y",
    )
    args = parser.parse_args()

    data = fetch_all(args.tickers, history_period=args.history_period)

    output = json.dumps(data, indent=2, default=str)

    if args.output:
        with open(args.output, "w") as f:
            f.write(output)
        print(f"Data written to {args.output}", file=sys.stderr)
    else:
        print(output)


if __name__ == "__main__":
    main()
