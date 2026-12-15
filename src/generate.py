"""產生可重現的模擬電商原始資料（固定亂數種子）。刻意混入髒資料與營運事件，供後續管線辨識。"""
import numpy as np, pandas as pd
from pathlib import Path
from config import *

def main(out=RAW):
    out = Path(out); out.mkdir(parents=True, exist_ok=True)
    r = np.random.default_rng(SEED)
    days = pd.date_range(START, END)
    N_CUST = 30000
    rows, sess = [], []
    # 優惠券：隨機分派，保留對照組
    assign, cinfo, member = [], {}, {}
    for c in COUPONS:
        pool = r.choice(N_CUST, 16000, replace=False)
        treat = r.random(16000) < .75
        assign.append(pd.DataFrame(dict(coupon=c["code"], customer_id=pool, grp=np.where(treat, "treatment", "control"))))
        t = np.zeros(N_CUST, bool); t[pool[treat]] = True
        cinfo[c["code"]] = t
    base = {"官網": (6200, .0245), "App": (5400, .0300), "電商平台": (4300, .0230), "社群導購": (2600, .0130)}
    cats = list(CATS)
    oid = 1
    for i, d in enumerate(days):
        wk = [1.02, .97, .95, .97, 1.0, 1.06, 1.10][d.dayofweek]
        ev = EVENT_LIFT.get(str(d.date()), 1.0)
        trend = 0.86 + 0.30 * i / len(days)
        noise = np.exp(r.normal(0, .045))
        active = [c for c in COUPONS if pd.Timestamp(c["start"]) <= d <= pd.Timestamp(c["end"])]
        for ch, (s0, cr) in base.items():
            s = int(s0 * wk * trend * noise * ev**.6 * np.exp(r.normal(0, .03)))
            crr = cr * ev**.4
            if ch == "App" and "2026-12-08" <= str(d.date()) <= "2026-12-10": crr *= .58  # 埋入事件：App 結帳異常
            sess.append((d.date(), ch, s))
            n = r.poisson(s * crr)
            cust = r.integers(0, N_CUST, n); extra = np.zeros(n, bool)
            # 優惠券帶來的增量訂單
            for c in active:
                m = r.poisson(12000 * c["lift"] / 7 * {"官網":.35,"App":.4,"電商平台":.15,"社群導購":.1}[ch])
                cust = np.r_[cust, r.choice(np.flatnonzero(cinfo[c["code"]]), m)]
                extra = np.r_[extra, np.ones(m, bool)]
            for cu, ex in zip(cust, extra):
                cat = cats[r.choice(5, p=[.22, .20, .26, .17, .15])]
                price, gm, rf = CATS[cat]
                amt = max(99, round(price * np.exp(r.normal(-.12, .5))))
                code, disc = "", 0
                for c in active:
                    if cinfo[c["code"]][cu] and (ex or r.random() < c["natural_use"]):
                        if c["type"] == "pct": code, disc = c["code"], round(amt * c["value"])
                        elif amt >= c["min"]: code, disc = c["code"], c["value"]
                if cat == "服飾" and d >= pd.Timestamp("2026-11-30"): rf *= 2.1  # 埋入事件：服飾退款升高
                rows.append((f"O{oid:07d}", f"{d.date()} {r.integers(0,24):02d}:{r.integers(0,60):02d}", cu, ch,
                             REGIONS[r.choice(4, p=[.46,.22,.10,.22])], cat, amt, disc, round(amt * (1 - gm) * np.exp(r.normal(0, .05))),
                             code, "refunded" if r.random() < rf else "completed"))
                oid += 1
    o = pd.DataFrame(rows, columns="order_id order_time customer_id channel region category list_amount discount cost coupon status".split())
    # 混入髒資料
    n = len(o); o["order_time"] = o["order_time"].astype(object)
    k = r.choice(n, int(n*.012), replace=False); o.loc[k, "order_time"] = [x.replace("-", "/") for x in o.loc[k, "order_time"]]
    k = r.choice(n, int(n*.018), replace=False); o.loc[k, "region"] = None
    k = r.choice(n, int(n*.01), replace=False); o.loc[k, "channel"] = [x.lower() + " " for x in o.loc[k, "channel"]]
    k = r.choice(n, 37, replace=False); o.loc[k, "list_amount"] *= 100           # 小數點錯位
    k = r.choice(n, 21, replace=False); o.loc[k, "list_amount"] *= -1
    o = pd.concat([o, o.iloc[r.choice(n, int(n*.006), replace=False)]]).sample(frac=1, random_state=SEED)
    o.to_csv(out/"orders.csv", index=False)
    pd.DataFrame(sess, columns=["date", "channel", "sessions"]).to_csv(out/"sessions.csv", index=False)
    pd.concat(assign).to_csv(out/"coupon_assignments.csv", index=False)
    print(f"orders={len(o):,}")

if __name__ == "__main__": main()
