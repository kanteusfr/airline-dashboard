import yfinance as yf
import json, re
from datetime import datetime

TICKERS = ["DAL", "UAL", "LUV", "AAL", "ALK"]
COLORS = {"DAL":"#60a5fa","UAL":"#34d399","LUV":"#fb923c","AAL":"#f87171","ALK":"#a78bfa"}
NAMES = {"DAL":"Delta Air Lines","UAL":"United Airlines","LUV":"Southwest Airlines",
         "AAL":"American Airlines","ALK":"Alaska Air Group"}

def fetch():
    out = []
    for t in TICKERS:
        try:
            tk = yf.Ticker(t)
            info = tk.info
            h1y = tk.history(period="1y")
            ytd_h = tk.history(period="ytd")
            price = info.get("currentPrice") or info.get("regularMarketPrice") or 0
            one_y = (h1y["Close"].iloc[-1]/h1y["Close"].iloc[0]-1) if len(h1y)>1 else 0
            ytd_r = (ytd_h["Close"].iloc[-1]/ytd_h["Close"].iloc[0]-1) if len(ytd_h)>1 else 0
            out.append({
                "ticker": t, "name": NAMES[t],
                "price": round(price, 2),
                "ytd": round(ytd_r, 3),
                "oneY": round(one_y, 3),
                "mcap": round((info.get("marketCap") or 0)/1e9, 1),
                "low": round(info.get("fiftyTwoWeekLow") or price, 2),
                "high": round(info.get("fiftyTwoWeekHigh") or price, 2),
                "target": round(info.get("targetMeanPrice") or price*1.05, 2),
                "pe": info.get("trailingPE"),
                "div": info.get("dividendYield") or 0,
                "beta": round(info.get("beta") or 1.5, 2),
                "color": COLORS[t]
            })
        except Exception as e:
            print(f"FAILED {t}: {e}")
    return out

def build(stocks):
    with open("template.html", "r", encoding="utf-8") as f:
        html = f.read()
    new_stocks = "const STOCKS = " + json.dumps(stocks, indent=2) + ";"
    html = re.sub(r"const STOCKS = \[.*?\];", new_stocks, html, flags=re.DOTALL)
    now = datetime.now().strftime("%d %B %Y")
    html = html.replace("18 December 2026", now)
    with open("airline_dashboard.html", "w", encoding="utf-8") as f:
        f.write(html)
    print(f"Wrote airline_dashboard.html with {len(stocks)} stocks at {datetime.now()}")

if __name__ == "__main__":
    stocks = fetch()
    build(stocks)
