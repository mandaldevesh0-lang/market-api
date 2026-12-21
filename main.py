from datetime import datetime, timezone, timedelta
from fastapi import FastAPI, Query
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

DEFAULT_STOCKS = [
    ("cipla", "Cipla", "CIPLA.NS"),
    ("sbi", "SBI", "SBIN.NS"),
    ("hindalco", "Hindalco", "HINDALCO.NS"),
    ("trent", "Trent", "TRENT.NS"),
    ("icici", "ICICI Bank", "ICICIBANK.NS"),
]


def calc_rsi(series, period: int = 14):
    delta = series.diff()
    gain = delta.clip(lower=0).rolling(window=period, min_periods=period).mean()
    loss = (-delta.clip(upper=0)).rolling(window=period, min_periods=period).mean()
    rs = gain / loss.replace(0, float("nan"))
    val = (100 - (100 / (1 + rs))).dropna()
    return round(float(val.iloc[-1]), 1) if len(val) else None


def analyze_symbol(stock_id: str, name: str, symbol: str) -> dict:
    now_ist = datetime.now(IST).strftime("%d %b %Y %H:%M IST")
    ticker = yf.Ticker(symbol)
    hist = ticker.history(period="4mo", interval="1d")
    closes = hist["Close"].dropna()
    if len(closes) < 2:
        return {
            "id": stock_id, "name": name, "symbol": symbol,
            "price": None, "chg": 0, "signal": "WAIT",
            "asOf": now_ist, "note": "No live data"
        }

    curr = round(float(closes.iloc[-1]), 2)
    prev = float(closes.iloc[-2])
    chg_abs = round(curr - prev, 2)
    chg_pct = round(((curr - prev) / prev) * 100, 2) if prev else 0.0

    ema20 = float(closes.ewm(span=20, adjust=False).mean().iloc[-1])
    ema50 = float(closes.ewm(span=50, adjust=False).mean().iloc[-1]) if len(closes) >= 50 else ema20
    rsi14 = calc_rsi(closes, 14)

    info = {}
    try:
        info = ticker.info or {}
    except Exception:
        pass
    pe = info.get("trailingPE")

    score, pros, cons = 0, [], []
    if curr > ema20 and ema20 >= ema50:
        score += 2
        pros.append(f"Bullish trend: Price ₹{curr} EMA20 (₹{ema20:.1f}) & EMA50 (₹{ema50:.1f}) ke upar.")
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

    if isinstance(pe, (int, float)) and pe > 0:
        if pe <= 35:
            score += 1
            pros.append(f"Reasonable P/E: {pe:.1f}x")
        else:
            cons.append(f"High P/E: {pe:.1f}x")

    signal = "BUY" if score >= 3 else ("DON'T BUY" if score <= 1 else "WAIT")
    return {
        "id": stock_id,
        "name": name,
        "symbol": symbol,
        "price": curr,
        "absChg": chg_abs,
        "chg": chg_pct,
        "signal": signal,
        "asOf": now_ist,
        "note": f"Score {score}/4 · RSI: {rsi14 or '—'} · EMA20: ₹{ema20:.1f} · P/E: {f'{pe:.1f}' if isinstance(pe, (int, float)) else '—'}",
        "pros": pros or [f"Session move: {chg_pct:+.2f}%"],
        "cons": cons or ["Market volatility aur stop-loss zaroor check karein."],
    }


@app.get("/")
def home():
    return {"status": "ok", "endpoints": ["/feed", "/stock?symbol=RELIANCE"]}


@app.get("/stock")
def get_stock(symbol: str = Query(...)):
    clean = symbol.strip().upper().replace(".NS", "")
    return analyze_symbol(clean.lower(), clean, f"{clean}.NS")


@app.get("/feed")
def get_feed():
    now_ist = datetime.now(IST).strftime("%d %b %Y %H:%M IST")
    stocks = [analyze_symbol(sid, name, sym) for sid, name, sym in DEFAULT_STOCKS]
    nifty = analyze_symbol("nifty", "Nifty 50", "^NSEI")
    sensex = analyze_symbol("sensex", "Sensex", "^BSESN")
    trent = next((s for s in stocks if s["id"] == "trent"), {})
    return {
        "asOf": now_ist,
        "indices": {
            "nifty": nifty.get("price"), "niftyChg": nifty.get("absChg"), "niftyPct": nifty.get("chg"),
            "sensex": sensex.get("price"), "sensexChg": sensex.get("absChg"), "sensexPct": sensex.get("chg"),
            "trent": trent.get("price"), "trentChg": trent.get("absChg"), "trentPct": trent.get("chg"),
        },
        "stocks": stocks,
    }
