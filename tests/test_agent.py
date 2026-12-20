"""Agent 決策路徑測試（需要 playwright 與 chromium）。Claude 模式以假模型測試流程，不代表模型品質。"""
import pathlib, pytest
pw = pytest.importorskip("playwright.sync_api")
URL = (pathlib.Path(__file__).parent.parent/"web"/"index.html").as_uri()

@pytest.fixture(scope="module")
def br():
    with pw.sync_playwright() as p:
        b = p.chromium.launch(); yield b; b.close()

def open_page(br, init=None):
    g = br.new_page(viewport=dict(width=1200, height=900)); g.errors = []
    g.on("pageerror", lambda e: g.errors.append(str(e))); g.route("**fonts.g*/**", lambda r: r.abort())
    if init: g.add_init_script(init)
    g.goto(URL); g.wait_for_selector(".qa .steps li"); return g

def ask(g, q):
    n = g.locator(".qa").count(); g.fill("#q", q); g.click("#go"); g.wait_for_function(f"document.querySelectorAll('.qa').length=={n+1} && !document.querySelector('#go').disabled")
    a = g.locator(".qa").first
    return a.locator(".steps .t b").all_inner_texts(), a.text_content(), a.locator(".chk .no").count()

@pytest.mark.parametrize("q,tools", [
    ("今天營運狀況如何？", ["KPI 分析", "異常偵測"]),
    ("下週訂單可能有多少？", ["訂單預測", "產能風險模擬", "產能風險模擬"]),
    ("哪張優惠券成效最好？", ["優惠券分析"]),
    ("未來是否會有產能不足？", ["訂單變化分析", "訂單預測", "產能風險模擬"]),
    ("11/11 的營收是多少？", ["KPI 分析", "通路與品類拆解"]),          # 變動大 → 追加拆解
    ("週末加開 300 件夠嗎？", ["訂單變化分析", "訂單預測", "產能風險模擬"]),
    ("優惠券和產能一起看", ["訂單變化分析", "訂單預測", "優惠券分析", "產能風險模擬"]),
    ("分析近期營運狀況", ["KPI 分析", "異常偵測", "優惠券分析", "產能風險模擬"]),
    ("訂單為什麼下降", ["訂單變化分析", "異常偵測"]), ("上週各通路表現", ["通路與品類拆解"]), ("資料品質如何", ["資料品質"]), ("會員 8 折券有賺嗎", ["優惠券分析"]),
    ("競爭對手的營收", []), ("台北天氣", [])])
def test_tool_choice(br, q, tools):
    g = open_page(br); used, txt, bad = ask(g, q); print("\n##", q, used, "\n", txt)
    assert not g.errors and bad == 0 and "undefined" not in txt and "NaN" not in txt
    assert all(used.count(t) >= tools.count(t) for t in tools) and bool(used) == bool(tools)

def test_plan_changes_when_weekend_is_not_enough(br):
    used, txt, bad = ask(open_page(br), "如果需求多 20%，出貨會延誤嗎？"); print(txt)
    assert used.count("產能風險模擬") >= 3 and "平日每天加開" in txt and "驗證通過" in txt and bad == 0

FAKE = """window.n=0;window.claude={use:async k=>k!='sample'?null:async(m,o)=>{const t=x=>o.tools.find(y=>y.name==x);window.n++;
 if(window.n==1){await t('plan_task').execute({goal:'評估產能',tools:['get_forecast','simulate_capacity']});await t('get_forecast').execute({reason:'看需求'});return{text:'結論\\n預測 99999 筆'}}
 await t('simulate_capacity').execute({reason:'補做計畫',weekday_add:0,weekend_add:120,demand_change_pct:0});return{text:'結論\\n預測 878 筆\\n建議\\n週末每天加開 120 件'}}}"""
def test_claude_mode_self_corrects(br):
    g = open_page(br, FAKE); g.wait_for_selector("#aiw:visible"); used, txt, bad = ask(g, "產能夠嗎"); print(txt)
    assert g.evaluate("window.n") == 2 and "檢查未通過" in txt and "878" in txt and bad == 0

def test_claude_failure_falls_back(br):
    g = open_page(br, "window.claude={use:async()=>async()=>{throw Error('x')}}"); g.wait_for_selector("#aiw:visible")
    used, txt, bad = ask(g, "產能夠嗎"); assert "Claude 目前無法使用" in txt and used

def test_overview_does_not_mistake_operations_for_shipping_coupon(br):
    _, txt, _ = ask(open_page(br), "分析近期營運狀況"); assert "會員 8 折" in txt and "秋季全站" in txt

# ---------- v2.1.0：店家規則與決策紀錄 ----------
def save_rules(g, **kw):
    for k, v in kw.items(): g.fill(f"#r_{k}", str(v))
    g.click("#rsave")

def test_rules_change_the_plan(br):
    g = open_page(br); save_rules(g, risk=5); _, txt, bad = ask(g, "未來是否會有產能不足？"); print(txt)
    assert "目標 5%" in txt and bad == 0 and "延誤風險上限 5%" in g.locator(".qa").first.inner_text()
    g.reload(); g.wait_for_selector(".qa"); assert g.input_value("#r_risk") == "5"          # 重新整理後仍保留
    g.click("#rreset"); assert g.input_value("#r_risk") == "10"

def test_margin_rule_triggers_category_breakdown(br):
    g = open_page(br); save_rules(g, margin=45); used, txt, _ = ask(g, "今天營運狀況如何？")
    assert "通路與品類拆解" in used and "低於店家目標 45%" in txt

def test_decision_is_recorded_and_tightens_next_plan(br):
    g = open_page(br); ask(g, "未來是否會有產能不足？"); g.click(".qa .rec")
    assert g.locator("#hl .h").count() == 1
    g.fill("#hl input[type=number]", "15"); g.click("#hl .hf button >> text=儲存")
    used, txt, bad = ask(g, "未來是否會有產能不足？"); print(txt)
    assert used[0] == "決策紀錄" and "收緊為" in txt and bad == 0
    _, txt2, _ = ask(g, "過去的決策效果如何？"); assert "1 筆有實際結果" in txt2 or "其中 1 筆有實際結果" in txt2

def test_sample_history_and_export_import(br):
    g = open_page(br); g.click("#hsample"); assert g.locator("#hl .h").count() == 2
    g.click("#hcopy"); data = g.evaluate("JSON.stringify({rules:{risk:7},decisions:[{q:'<img src=x onerror=alert(1)>',wd:0,we:50,pred:6,actual:9}]})")
    g.click("#hclear"); g.locator("details:has(#hio) summary").click(); g.fill("#hio", data); g.click("#himp")
    assert g.locator("#hl .h").count() == 1 and g.input_value("#r_risk") == "7" and g.locator("#hl img").count() == 0 and not g.errors

# ---------- v3.1.0：分析結果改成圖表 ----------
@pytest.mark.parametrize("q,cards", [("資料品質如何", 1), ("下週訂單可能有多少？", 2), ("分析近期營運狀況", 6), ("哪張優惠券成效最好？", 1), ("訂單為什麼下降", 2)])
def test_results_are_charts(br, q, cards):
    g = open_page(br); ask(g, q); a = g.locator(".qa").first
    assert a.locator(".vz .vc").count() >= cards and a.locator(".vh p").count() >= 1
    assert a.locator(".vtx").get_attribute("open") is None            # 文字版預設收起
    t = a.locator(".vz").text_content(); assert "NaN" not in t and "undefined" not in t and "Infinity" not in t

def test_raw_data_is_tables(br):
    g = open_page(br); ask(g, "分析近期營運狀況"); d = g.locator(".qa").first.locator(".raw")
    d.locator("summary").click()
    assert d.locator("pre").count() == 0 and d.locator(".rt").count() >= 6 and d.locator("table").count() >= 8
    k = d.locator(".rt").first; assert "本期" in k.text_content() and "前期指標" not in k.text_content()
    assert "[object Object]" not in d.text_content()

# ---------- 今天該處理的事：由 Agent 判斷 ----------
def test_todo_list_is_judged_by_agent(br):
    g = open_page(br); it = g.locator("#iss article")
    titles = it.locator("h3").all_inner_texts(); print(titles)
    assert titles[0] == "耶誕檔期出貨延誤" and any("轉換率" in x for x in titles) and not any("毛利率" in x for x in titles)
    assert "依據" in it.first.inner_text() and "Agent" in g.inner_text("#issm")
    save_rules(g, risk=50, margin=45); titles2 = it.locator("h3").all_inner_texts(); print(titles2)
    assert "耶誕檔期出貨延誤" not in titles2 and "毛利率低於目標" in titles2       # 規則改變，清單跟著改變
    assert "延誤" not in g.inner_text("#head")
