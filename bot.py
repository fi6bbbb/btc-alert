import os, time, requests

TOKEN = os.environ["TELEGRAM_TOKEN"]
CHAT_ID = os.environ["TELEGRAM_CHAT_ID"]
API = "https://api.india.delta.exchange/v2/history/candles"
FRAMES = {"1m": 60, "3m": 180, "5m": 300}

def send(text):
    r = requests.post(f"https://api.telegram.org/bot{TOKEN}/sendMessage",
                      data={"chat_id": CHAT_ID, "text": text}, timeout=10)
    r.raise_for_status()

def candles(symbol, tf):
    now = int(time.time())
    p = {"symbol": symbol, "resolution": tf,
         "start": now - 600 * FRAMES[tf], "end": now}
    rows = requests.get(API, params=p, timeout=10).json()["result"]
    rows.sort(key=lambda c: c["time"])
    return [c for c in rows if c["time"] + FRAMES[tf] <= now]

last = {}
stop = time.time() + 5.8 * 3600
send("Bot started")

while time.time() < stop:
    for symbol in ["BTCUSD", "ETHUSD"]:
        for tf in FRAMES:
            try:
                c = candles(symbol, tf)
                close = [float(x["close"]) for x in c]
                key = (symbol, tf)
                seen = last.get(key, c[-1]["time"])
                for i in range(500, len(c)):
                    if c[i]["time"] <= seen:
                        continue
                    for n in (200, 500):
                        ma = sum(close[i-n+1:i+1]) / n
                        prev = sum(close[i-n:i]) / n
                        side = None
                        if close[i-1] <= prev and close[i] > ma:
                            side = "BUY"
                        elif close[i-1] >= prev and close[i] < ma:
                            side = "SELL"
                        if side:
                            send(f"{side} {symbol} {tf}: closed {close[i]} crossing MA{n} ({ma:.2f})")
                last[key] = c[-1]["time"]
            except Exception as e:
                print(symbol, tf, type(e).__name__)
    time.sleep(10)
