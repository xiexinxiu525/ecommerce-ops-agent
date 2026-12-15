import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).parent.parent/"src"))
import numpy as np, pandas as pd, pytest
import pipeline as P
from config import *

@pytest.fixture(scope="module")
def raw(): return pd.read_csv(RAW/"orders.csv")
@pytest.fixture(scope="module")
def cleaned(raw): return P.clean(raw)

def test_rows_reconcile(raw, cleaned):
    o, q, dq = cleaned
    assert len(raw) == len(o) + len(q) + dq["log"][0]["rows"]      # 沒有任何一列無故消失
    assert o.order_id.is_unique and set(o.channel) == set(P.CH) and (o.list_amount > 0).all()

def test_injected_errors_all_found(cleaned):
    n = {l["issue"][:4]: l["rows"] for l in cleaned[2]["log"]}
    assert n["金額為負"] == 21 and n["金額離群"] == 37

def test_totals_match_across_dimensions(cleaned):
    o = cleaned[0]
    for k in ("channel", "category", "region"): assert P.agg(o, ["date", k]).revenue.sum() == o.revenue.sum()

def test_backlog():
    assert P.simulate_backlog([10, 0, 30], [5, 8, 20], 2).tolist() == [7, 0, 10]

def test_backtest_has_no_leakage(cleaned):
    y = cleaned[0].groupby("date").size().asfreq("D"); fut = pd.date_range("2026-12-01", periods=7)
    tr = y[:"2026-11-30"]; y2 = y.copy(); y2["2026-12-01":] = 9999
    assert np.allclose(P.f_reg(tr, fut), P.f_reg(y2[:"2026-11-30"], fut))
    bt = P.backtest(y); bt2 = P.backtest(y2.astype(float))
    c = lambda b: b[(b.date < "2026-12-01") & (b.date >= "2026-11-24")].pred.values
    assert np.allclose(c(bt), c(bt2))

def test_coupon_groups_are_balanced():
    a = pd.read_csv(RAW/"coupon_assignments.csv"); assert not a.duplicated(["coupon", "customer_id"]).any()
    assert a.groupby("coupon").grp.apply(lambda s: (s == "treatment").mean()).between(.73, .77).all()
