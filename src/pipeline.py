"""原始資料 → 清理 → KPI → 預測 → 產能 → 優惠券 → 異常偵測 → web/data.json"""
import json, numpy as np, pandas as pd
from config import *

CH = ["官網", "App", "電商平台", "社群導購"]
NUM = ["orders", "revenue", "profit", "discount", "refunds"]

# ---------- 清理 ----------
def clean(o):
    log, n0 = [], len(o); o = o.copy()
    def add(issue, n, act): log.append(dict(issue=issue, rows=int(n), action=act))
    d = o.duplicated("order_id"); add("重複訂單編號", d.sum(), "保留第一筆，其餘移除"); o = o[~d]
    s = o.order_time.str.contains("/"); add("日期格式不一致", s.sum(), "統一為 YYYY-MM-DD")
    o["date"] = pd.to_datetime(o.order_time.str.replace("/", "-").str[:10], format="%Y-%m-%d")
    key = {c.lower(): c for c in CH}; c = o.channel.str.strip().str.lower().map(key)
    add("通路名稱大小寫或空白不一致", (c != o.channel).sum(), "對應到標準名稱"); o["channel"] = c
    add("地區缺漏", o.region.isna().sum(), "標記為「未知」，不推測補值"); o["region"] = o.region.fillna("未知")
    neg = o.list_amount <= 0; add("金額為負", neg.sum(), "移到隔離區，待人工確認")
    lg = np.log(o.list_amount.where(~neg)); g = lg.groupby(o.category)
    med = g.transform("median"); mad = (lg - med).abs().groupby(o.category).transform("median") * 1.4826
    out = ((lg - med).abs() / mad > 6) & ~neg
    add("金額離群（偏離品類中位數 6 倍穩健標準差）", out.sum(), "移到隔離區，待人工確認")
    q = o[neg | out]; o = o[~(neg | out)].copy()
    o["paid"] = o.list_amount - o.discount; o["ok"] = o.status.eq("completed")
    o["revenue"] = o.paid.where(o.ok, 0); o["profit"] = (o.paid - o.cost).where(o.ok, 0)
    o["coupon"] = o.coupon.fillna("")
    return o, q, dict(raw_rows=n0, clean_rows=len(o), quarantine_rows=len(q), log=log)

def agg(o, keys):
    return o.groupby(keys, observed=False).agg(orders=("order_id", "size"), revenue=("revenue", "sum"), profit=("profit", "sum"),
                               discount=("discount", "sum"), refunds=("ok", lambda s: int((~s).sum()))).reset_index()

# ---------- 預測 ----------
def coupon_on(days):
    return np.array([any(pd.Timestamp(c["start"]) <= d <= pd.Timestamp(c["end"]) for c in COUPONS) for d in days], float)

def features(days, t0):
    X = [np.ones(len(days)), (days - t0).days.values / 100.0, coupon_on(days)]
    X += [(days.dayofweek == k).astype(float) for k in range(1, 7)]
    typ = [EVENT_TYPE.get(str(d.date())) for d in days]
    X += [np.array([t == e for t in typ], float) for e in ("minor", "mid", "major")]
    return np.column_stack(X)

def f_naive(y, fut): return y.iloc[-7:].values.copy()
def f_wd4(y, fut):
    return np.array([y[y.index.dayofweek == d.dayofweek].iloc[-4:].mean() for d in fut])
def f_reg(y, fut, level=False):
    X, t0 = features(y.index, y.index[0]), y.index[0]
    P = np.eye(X.shape[1]) * .5; P[0, 0] = 0
    b = np.linalg.solve(X.T @ X + P, X.T @ np.log(y.values))
    adj = np.median((np.log(y.values) - X @ b)[-14:]) if level else 0
    return np.exp(features(fut, t0) @ b + adj)
MODELS = {"上週同日": f_naive, "近四週同星期平均": f_wd4, "日曆迴歸": f_reg, "日曆迴歸＋近兩週水準校正": lambda y, f: f_reg(y, f, True)}

def backtest(y):
    rec = []
    for k in range(FOLDS, 0, -1):
        cut = len(y) - HORIZON * k; tr, te = y.iloc[:cut], y.iloc[cut:cut + HORIZON]
        for m, f in MODELS.items():
            for h, (d, a, p) in enumerate(zip(te.index, te.values, f(tr, te.index))):
                rec.append((FOLDS - k, m, h, d, a, p))
    return pd.DataFrame(rec, columns="fold model h date actual pred".split())

def wape(g): return float((g.actual - g.pred).abs().sum() / g.actual.sum())

def forecast(y):
    bt = backtest(y); sel, hold = bt[bt.fold < 10], bt[bt.fold >= 10]
    s1 = {m: wape(g) for m, g in sel.groupby("model")}; s2 = {m: wape(g) for m, g in hold.groupby("model")}
    best = min(s1, key=s1.get)                       # 只用前 10 折選模型，後 6 折當驗收
    E = np.log(bt[bt.model == best].pivot(index="fold", columns="h", values="actual").values /
               bt[bt.model == best].pivot(index="fold", columns="h", values="pred").values)
    lv = E.mean(1); sh = E - lv[:, None]
    # 區間覆蓋率：只用選模期的誤差做區間，在驗收期檢查
    q = np.quantile(E[:10], [.1, .9]); cov = float(((E[10:] >= q[0]) & (E[10:] <= q[1])).mean())
    fut = pd.date_range(y.index[-1] + pd.Timedelta(days=1), periods=HORIZON)
    p = MODELS[best](y, fut); lo, hi = p * np.exp(np.quantile(E, .1)), p * np.exp(np.quantile(E, .9))
    return dict(best=best, select=s1, holdout=s2, coverage=cov, dates=[str(d.date()) for d in fut], point=p, lo=lo, hi=hi, lv=lv, sh=sh,
                events=[EVENT_TYPE.get(str(d.date()), "") for d in fut]), bt

# ---------- 產能 ----------
def simulate_backlog(demand, cap, start=0.0):
    b, out = float(start), []
    for d, c in zip(demand, cap): b = max(0.0, b + d - c); out.append(b)
    return np.array(out)

def capacity_risk(fc, start, cap_add=0, uplift=0.0):
    """16 個水準誤差 × 16 組日誤差 = 256 條路徑，完整列舉，不用亂數。"""
    cap = np.array([CAPACITY[pd.Timestamp(d).dayofweek] for d in fc["dates"]]) + cap_add
    base = fc["point"] * (1 + uplift)
    paths = np.array([simulate_backlog(base * np.exp(l + s), cap, start) for l in fc["lv"] for s in fc["sh"]])
    nxt = np.array([CAPACITY[(pd.Timestamp(d).dayofweek + 1) % 7] for d in fc["dates"]]) + cap_add
    late = (paths > nxt).mean(0)     # 積壓超過隔日產能 → 有訂單無法在次日出貨
    return dict(cap=cap, backlog=simulate_backlog(base, cap, start), p90=np.quantile(paths, .9, axis=0), p_late=late)

# ---------- 優惠券 ----------
def coupons(o, A):
    res = []
    for c in COUPONS:
        w = o[(o.date >= c["start"]) & (o.date <= c["end"])]; a = A[A.coupon == c["code"]]
        pc = w.groupby("customer_id").agg(n=("order_id", "size"), gp=("profit", "sum"))
        m = a.merge(pc, left_on="customer_id", right_index=True, how="left").fillna({"n": 0, "gp": 0})
        T, C = m[m.grp == "treatment"], m[m.grp == "control"]
        def diff(x, y): d = x.mean() - y.mean(); se = np.sqrt(x.var()/len(x) + y.var()/len(y)); return d, d-1.96*se, d+1.96*se
        cv = diff((T.n > 0).astype(float), (C.n > 0).astype(float)); gp = diff(T.gp, C.gp); od = diff(T.n, C.n)
        used = w[w.coupon == c["code"]]; N = len(T)
        res.append(dict(code=c["code"], name=c["name"], start=c["start"], end=c["end"], n_t=N, n_c=len(C),
            cr_t=(T.n > 0).mean(), cr_c=(C.n > 0).mean(), cr_diff=cv, used=len(used), used_revenue=used.revenue.sum(), used_profit=used.profit.sum(),
            discount=used.discount.sum(), usage=used.customer_id.nunique()/N, disc_rate=used.discount.sum()/used.list_amount.sum(), aov=used.paid[used.ok].mean(), inc_orders=[x*N for x in od], inc_profit=[x*N for x in gp],
            verdict="賺" if gp[1] > 0 else "賠" if gp[2] < 0 else "未定"))
    return res

# ---------- 異常 ----------
def anomalies(dc, oc):
    out = []; special = {pd.Timestamp(k) for k in EVENT_TYPE}
    for c in COUPONS: special |= set(pd.date_range(c["start"], c["end"]))
    for ch, g in dc.groupby("channel"):
        s = g.set_index("date"); cr = s.orders / s.sessions
        ok = ~cr.index.isin(list(special))
        for d in cr.index[-28:]:
            if d in special: continue
            h = cr[(cr.index < d) & ok].iloc[-42:]
            z = (cr[d] - h.median()) / (1.4826 * (h - h.median()).abs().median())
            if abs(z) >= 4:
                exp = h.median() * s.sessions[d]
                out.append(dict(kind="轉換率", scope=ch, date=str(d.date()), value=cr[d], base=h.median(), z=z, gap=s.orders[d]-exp, gap_rev=(s.orders[d]-exp)*s.revenue[d]/s.orders[d]))
    end = oc.date.max()
    for cat, g in oc.groupby("category"):
        s = g.set_index("date")[["orders", "refunds"]]; w = s.iloc[-14:].sum(); h = s.iloc[-70:-14].sum()
        p1, p0 = w.refunds/w.orders, h.refunds/h.orders; p = (w.refunds+h.refunds)/(w.orders+h.orders)
        z = (p1-p0)/np.sqrt(p*(1-p)*(1/w.orders+1/h.orders))
        if z >= 4: out.append(dict(kind="退款率", scope=cat, date=str(end.date()), value=p1, base=p0, z=z, gap=w.refunds-p0*w.orders, gap_rev=None))
    return out

def js(x):
    if isinstance(x, dict): return {k: js(v) for k, v in x.items()}
    if isinstance(x, (list, tuple, np.ndarray)): return [js(v) for v in x]
    if isinstance(x, (float, np.floating)): return round(float(x), 5)
    if isinstance(x, np.integer): return int(x)
    return x

def run():
    OUT.mkdir(parents=True, exist_ok=True)
    o, q, dq = clean(pd.read_csv(RAW/"orders.csv"))
    sess = pd.read_csv(RAW/"sessions.csv", parse_dates=["date"]); A = pd.read_csv(RAW/"coupon_assignments.csv")
    dc = agg(o, ["date", "channel"]).merge(sess, on=["date", "channel"], how="outer").sort_values(["date", "channel"])
    assert not dc.isna().any().any()
    oc, rg = agg(o, ["date", "category"]), agg(o, ["date", "region"])
    y = o.groupby("date").size().asfreq("D"); fc, bt = forecast(y)
    hcap = np.array([CAPACITY[d.dayofweek] for d in y.index]); hb = simulate_backlog(y.values, hcap)
    risk = capacity_risk(fc, hb[-1]); cp = coupons(o, A); an = anomalies(dc, oc)
    for n, t in dict(daily_channel=dc, daily_category=oc, daily_region=rg, backtest=bt, quarantine=q, cleaning_log=pd.DataFrame(dq["log"]), coupons=pd.DataFrame(cp)).items():
        t.to_csv(OUT/f"{n}.csv", index=False)
    days = [str(d.date()) for d in y.index]
    def cube(t, k, names, cols): return {n: {c: t[t[k] == n].set_index("date")[c].reindex(y.index, fill_value=0).round().astype(int).tolist() for c in cols} for n in names}
    bb = bt[bt.model == fc["best"]]
    data = dict(days=days, channel=cube(dc, "channel", CH, NUM+["sessions"]), category=cube(oc, "category", list(CATS), NUM),
        region=cube(rg, "region", REGIONS+["未知"], NUM), rules=STORE_RULES, backlog=hb, capacity=CAPACITY, event=EVENT_TYPE, fc=fc, risk=risk, coupons=cp, anomalies=an, dq=dq,
        bt=dict(dates=[str(d.date()) for d in bb.date], actual=bb.actual.tolist(), pred=bb.pred.tolist()))
    (ROOT/"web"/"data.json").write_text(json.dumps(js(data), ensure_ascii=False, separators=(",", ":")))
    return data

if __name__ == "__main__":
    d = run(); f = d["fc"]
    print(d["dq"]); print(f["best"], f["select"], f["holdout"], f["coverage"])
    for k in ("dates","point","lo","hi"): print(k, js(f[k]))
    print({k: js(v) for k, v in d["risk"].items()}); print("backlog", js(d["backlog"][-40:]))
    for c in d["coupons"]: print(js(c))
    for a in d["anomalies"]: print(js(a))
