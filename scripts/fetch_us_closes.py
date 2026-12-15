#!/usr/bin/env python3
"""板块温度计的美股收盘价：每个美股交易日收盘后，从 Yahoo（yfinance）下载 81 只标的的收盘价，
写到 data/closes/YYYY-MM.json（格式：{"YYYY-MM-DD": {"SYM": close}}，与 erichubicka/trading-prices 相同），
供 brief2.py 优先读取。用复权收盘价（auto_adjust=True），每次整段重写，避免拆股／分红造成跳点。"""
import datetime as dt, json, sys, time
from pathlib import Path
from zoneinfo import ZoneInfo
import yfinance as yf

SYMBOLS = ("AAPL ADBE AMAT AMD AMZN ANET APH APP AVGO BAC C CAT CEG COHR COST CRM CVX DELL FCX GD GEV GLD GLW GOOG GS "
           "HYG INTC IWM JPM KLAC LHX LLY LMT LQD LRCX META MRVL MS MSFT MU NBIS NEM NOC NOW NRG NVDA ORCL PLTR QCOM "
           "RKLB RSP RTX SKHY SLB SMCI SMH SNDK SPY STX TER TLT TSLA TSM UNH VRT VST WDC WFC WMT XLB XLC XLE XLF XLI "
           "XLK XLP XLRE XLU XLV XLY XOM").split()
START = dt.date(2025, 10, 1)
OUT = Path("data/closes")

ny = dt.datetime.now(ZoneInfo("America/New_York"))
cutoff = ny.date() if ny.time() >= dt.time(16, 30) else ny.date() - dt.timedelta(days=1)

for attempt in range(4):
    try:
        # 不传 end：显式 end 时 Yahoo 有时不返回最新一根日线；下面再按 cutoff 截断
        df = yf.download(SYMBOLS, start=START.isoformat(), auto_adjust=True, progress=False,
                         threads=True, group_by="column")["Close"]
        if not df.empty and df.dropna(how="all").shape[0] > 100:
            break
    except Exception as e:
        print("attempt", attempt + 1, "failed:", e, file=sys.stderr)
    time.sleep(30 * (attempt + 1))
else:
    sys.exit("yfinance 下载失败")

print("raw tail:", [(d.date().isoformat(), int(n)) for d, n in df.notna().sum(axis=1).tail(3).items()])
df = df.dropna(how="all")
df = df[df.index.date <= cutoff]
last = df.index[-1].date()
missing = [s for s in SYMBOLS if s not in df.columns or df[s].loc[df.index[-1]] != df[s].loc[df.index[-1]]]
if len(missing) > 8:  # 最后一天缺太多，说明 Yahoo 还没出完整收盘，这次不写
    sys.exit(f"{last} 缺 {len(missing)} 只：{missing[:10]}…，等下一次重试")

months = {}
for ts, row in df.iterrows():
    d = ts.date().isoformat()
    months.setdefault(d[:7], {})[d] = {s: round(float(v), 4) for s, v in row.items() if v == v}
OUT.mkdir(parents=True, exist_ok=True)
for m, rows in months.items():
    (OUT / f"{m}.json").write_text(json.dumps(rows, separators=(",", ":"), sort_keys=True))
Path("data/latest.json").write_text(json.dumps({"last_date": last.isoformat(), "missing": missing,
    "updated_at": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")}, ensure_ascii=False, indent=1))
print("ok", last, "missing", missing)
