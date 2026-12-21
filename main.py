import time
from datetime import datetime, timezone, timedelta
from typing import Optional
import requests
from fastapi import FastAPI, Query, Response
from fastapi.middleware.cors import CORSMiddleware
import yfinance as yf

app = FastAPI(title="Market Dashboard API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

IST = timezone(timedelta(hours=5, minutes=30))
CACHE_TTL_SEC = 900  # 15 min cache to avoid Yahoo 429 rate limits
_CACHE: dict[str, tuple[float, dict]] = {}

DEFAULT_STOCKS = [
    ("cipla", "Cipla", "CIPLA.NS"),
    ("sbi", "SBI", "SBIN.NS"),
    ("hindalco", "Hindalco", "HINDALCO.NS"),
    ("trent", "Trent", "TRENT.NS"),
    ("icici", "ICICI Bank", "ICICIBANK.NS"),
]

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
    "Accept": "application/json",
}


def _now_ist() -> str:
    return datetime.now(IST).strftime("%d %b %Y %H:%M IST")


def _calc_rsi(closes: list[float], period: int = 14) -> Optional[float]:
    if len(closes) <= period:
        return None
    gains, losses = [], []
    for i in range(1, len(closes)):
        diff = closes[i] - closes[i - 1]
        gains.append(max(diff, 0.0))
        losses.append(max(-diff, 0.0))
    avg_gain = sum(gains[-period:]) / period
    avg_loss = sum(losses[-period:]) / period
    if avg_loss == 0:
        return 100.0
    rs = avg_gain / avg_loss
    return round(100.0 - (100.0 / (1.0 + rs)), 1)


def _ema(values: list[float], span: int) -> float:
    k = 2.0 / (span + 1.0)
    ema_val = values[0]
    for v in values[1:]:
        ema_val = (v * k) + (ema_val * (1.0 - k))
    return ema_val


def _fetch_closes_yfinance(symbol: str) -> list[float]:
    try:
        hist = yf.Ticker(symbol).history(period="4mo", interval="1d")
        if hist is not None and not hist.empty and "Close" in hist:
            vals = [float(x) for x in hist["Close"].dropna().tolist() if x is not None]
            if len(vals) >= 2:
                return vals
    except Exception:
        pass
    return []


def _fetch_closes_chart_api(symbol: str) -> list[float]:
    url = f"https://query1.finance.yahoo.com/v8/finance/chart/{symbol}?range=4mo&interval=1d"
    try:
        r = requests.get(url, headers=HEADERS, timeout=12)
        if r.status_code != 200:
            return []
        data = r.json()
        result = (data.get("chart") or {}).get("result") or []
        if not result:
            return []
        quote = ((result[0].get("indicators") or {}).get("quote") or [{}])[0]
        closes = [float(x) for x in (quote.get("close") or []) if isinstance(x, (int, float))]
        return closes if len(closes) >= 2 else []
    except Exception:
        return []


def analyze_symbol(stock_id: str, name: str, symbol: str) -> dict:
    now_ts = time.time()
    cached = _CACHE.get(symbol)
    if cached and (now_ts - cached[0]) < CACHE_TTL_SEC:
        return cached[1]

    closes = _fetch_closes_yfinance(symbol)
    source = "yfinance"
    if not closes:
        closes = _fetch_closes_chart_api(symbol)
        source = "yahoo-chart"

    if len(closes) < 2:
        fallback = cached[1] if cached else {
            "id": stock_id,
            "name": name,
            "symbol": symbol,
            "price": None,
            "absChg": 0.0,
            "chg": 0.0,
            "signal": "WAIT",
            "asOf": _now_ist(),
            "source": "rate-limited",
            "note": "Yahoo rate-limited (429/401); retry shortly.",
            "pros": [],
            "cons": ["Temporary upstream rate limit on free tier."],
        }
        return fallback

    curr = round(closes[-1], 2)
    prev = closes[-2]
    chg_abs = round(curr - prev, 2)
    chg_pct = round(((curr - prev) / prev) * 100.0, 2) if prev else 0.0

    ema20 = _ema(closes[-40:] if len(closes) >= 40 else closes, 20)
    ema50 = _ema(closes[-80:] if len(closes) >= 80 else closes, 50)
    rsi14 = _calc_rsi(closes, 14)

    score, pros, cons = 0, [], []
    if curr > ema20 and ema20 >= ema50:
        score += 2
        pros.append(f"Bullish trend: ₹{curr} EMA20 (₹{ema20:.1f}) & EMA50 (₹{ema50:.1f}) ke upar.")
    else:
        cons.append(f"Price EMA20 (₹{ema20:.1f}) / EMA50 (₹{ema50:.1f}) ke neeche ya weak.")

    if rsi14 is not None:
        if 40 <= rsi14 <= 65:
            score += 1
            pros.append(f"Healthy RSI(14): {rsi14}")
        elif rsi14 > 70:
            cons.append(f"Overbought RSI(14): {rsi14} (pullback risk)")
        elif rsi14 < 35:
            score += 1
            pros.append(f"Oversold zone RSI(14): {rsi14}")

    signal = "BUY" if score >= 3 else ("DON'T BUY" if score <= 1 else "WAIT")
    payload = {
        "id": stock_id,
        "name": name,
        "symbol": symbol,
        "price": curr,
        "absChg": chg_abs,
        "chg": chg_pct,
        "signal": signal,
        "asOf": _now_ist(),
        "source": source,
        "note": f"Score {score}/3 · RSI: {rsi14 if rsi14 is not None else '—'} · EMA20: ₹{ema20:.1f}",
        "pros": pros or [f"Session move: {chg_pct:+.2f}%"],
        "cons": cons or ["Market volatility aur stop-loss zaroor check karein."],
    }
    _CACHE[symbol] = (now_ts, payload)
    return payload


@app.get("/")
@app.head("/")
def home():
    return {"status": "ok", "endpoints": ["/feed", "/stock?symbol=TCS"]}


@app.get("/favicon.ico")
def favicon():
    return Response(status_code=204)


@app.get("/stock")
def get_stock(symbol: str = Query(...)):
    clean = symbol.strip().upper().replace(".NS", "")
    return analyze_symbol(clean.lower(), clean, f"{clean}.NS")


@app.get("/feed")
def get_feed():
    stocks = [analyze_symbol(sid, name, sym) for sid, name, sym in DEFAULT_STOCKS]
    nifty = analyze_symbol("nifty", "Nifty 50", "^NSEI")
    sensex = analyze_symbol("sensex", "Sensex", "^BSESN")
    trent = next((s for s in stocks if s["id"] == "trent"), {})
    return {
        "asOf": _now_ist(),
        "indices": {
            "nifty": nifty.get("price"), "niftyChg": nifty.get("absChg"), "niftyPct": nifty.get("chg"),
            "sensex": sensex.get("price"), "sensexChg": sensex.get("absChg"), "sensexPct": sensex.get("chg"),
            "trent": trent.get("price"), "trentChg": trent.get("absChg"), "trentPct": trent.get("chg"),
        },
        "stocks": stocks,
    }
