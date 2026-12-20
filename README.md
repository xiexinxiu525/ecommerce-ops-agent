# 電商營運分析與決策輔助 Agent

**會自己查資料、算給你看，每一步都能檢查的營運助理**

[**▶ 打開線上展示**](https://xiexinxiu525.github.io/ecommerce-ops-agent/web/)　｜　[下載簡報手冊（PPT）](docs/user-guide.pptx)　｜　[PDF 版](docs/user-guide.pdf)　｜　v3.2.0　｜　[版本紀錄](CHANGELOG.md)

![網站首頁](docs/images/hero.png)

> 畫面皆為模擬資料。線上展示為規則式判斷；在 Claude 中開啟，可使用 AI 自主判斷。

## 誰適合使用

| 行業 | 職務 | 用途 |
|---|---|---|
| 電商品牌與網路商店 | 電商營運、店長與老闆 | 每天檢查營運狀況 |
| 零售與連鎖通路 | 數據分析師 | 檔期前規劃出貨產能 |
| 自有倉儲或委外物流的賣家 | 倉儲物流與行銷人員 | 檢討優惠券真實成效、追查異常原因 |

## 補上現有工具的缺口

| 常見工具的不足 | 這個系統 |
|---|---|
| 偏重行銷，很少管倉儲出貨 | **從訂單預測一路算到出貨延誤風險** |
| 只看用券訂單，高估優惠券 | **用對照組算出真正多賺的毛利** |
| 判斷標準一體適用 | **依每家店的規則判斷，並記住結果** |
| AI 給答案，卻看不到怎麼算 | **公開判斷過程與原始資料** |

<sub>依 Triple Whale、Amazon Seller Assistant、Shopify Sidekick 等公開資訊整理，部分為依產品定位推論；詳見下方〈參考的工具與痛點〉。</sub>

## 由上往下，就是做決策的順序

| 順序 | 區塊 | 回答的問題 |
|---|---|---|
| 1 | Agent 分析 | 我想問… |
| 2 | 每日營運 | 今天好不好？ |
| 3 | 待處理問題 | 先做哪件事？ |
| 4 | 產能風險 | 出得完貨嗎？ |
| 5 | 優惠券成效 | 券有賺嗎？ |
| 6 | 店家規則與紀錄 | 照我的標準判斷 |
| 7 | 當日拆解 | 錢從哪裡來？ |

先問、先看全局 → 找出要處理的事 → 設定標準、看細節。

---

### 1. 有任何問題，直接問 Agent

輸入問題，或點一個範例。Agent 會自己選工具、一步步查，最後用圖表給出結論與建議。

![Agent 分析結果](docs/images/agent-charts.png)

### 每一步都看得到，不是黑盒子

| 判斷過程 | 分析結果 |
|---|---|
| ![判斷過程](docs/images/agent-steps.png) | ![加開方案比較](docs/images/agent-plan.png) |
| 用了哪個工具、為什麼用 | 方案是否達標，一眼看懂 |

點開「查看工具回傳的原始資料」，每個數字都列在表格裡，程式也會自動核對回答中的數字。

![原始資料表格](docs/images/agent-raw.png)

### 2. 每日營運：今天表現好不好

6 個關鍵指標和前四週同星期比較，下方是歷史訂單與未來 7 天預測。

![每日營運](docs/images/today.png)

### 3. 待處理問題：先做哪件事

Agent 自動挑出觸發店家規則的問題，依高、中、低排序，每件事附數字、依據與建議。

![待處理問題](docs/images/issues.png)

### 4. 產能風險：訂單出得完嗎

算出每天無法隔日出貨的機率；拉滑桿試算加開產能，或一鍵算出最低加開量。

![產能風險](docs/images/capacity.png)

### 5. 優惠券成效：券到底有沒有賺

和沒拿到券的對照組比較。會員 8 折券看起來賺 **NT$27.8 萬**，其實虧 **NT$20.9 萬**。

![優惠券成效](docs/images/coupon.png)

### 6. 店家規則與紀錄：照你的標準判斷

7 項判斷標準自己設定；記錄決策與實際結果，過去低估風險時，下次自動更保守。

![店家規則與紀錄](docs/images/rules.png)

### 7. 當日拆解：營收從哪裡來

各通路的營收與轉換率、各品類的營收與退款率。

![當日拆解](docs/images/daily.png)

---

## 三步開始使用

1. **打開網址：** https://xiexinxiu525.github.io/ecommerce-ops-agent/web/
2. **點一個範例問題：** 看 Agent 怎麼一步步判斷
3. **調整店家規則：** 換成你的標準，結果立即更新

## 簡報手冊

15 頁簡報，介紹系統的用途、區塊與使用方式，每頁附講稿備註。點圖片可放大。

[下載 PPT](docs/user-guide.pptx)　｜　[下載 PDF](docs/user-guide.pdf)

<table>
<tr><td align="center" width="33%"><a href="docs/slides/slide-01.jpg"><img src="docs/slides/slide-01.jpg" alt="第 1 頁：封面"></a><br>1. 封面</td><td align="center" width="33%"><a href="docs/slides/slide-02.jpg"><img src="docs/slides/slide-02.jpg" alt="第 2 頁：誰適合使用"></a><br>2. 誰適合使用</td><td align="center" width="33%"><a href="docs/slides/slide-03.jpg"><img src="docs/slides/slide-03.jpg" alt="第 3 頁：補上現有工具的缺口"></a><br>3. 補上現有工具的缺口</td></tr>
<tr><td align="center" width="33%"><a href="docs/slides/slide-04.jpg"><img src="docs/slides/slide-04.jpg" alt="第 4 頁：由上往下的決策順序"></a><br>4. 由上往下的決策順序</td><td align="center" width="33%"><a href="docs/slides/slide-05.jpg"><img src="docs/slides/slide-05.jpg" alt="第 5 頁：直接問 Agent"></a><br>5. 直接問 Agent</td><td align="center" width="33%"><a href="docs/slides/slide-06.jpg"><img src="docs/slides/slide-06.jpg" alt="第 6 頁：判斷過程"></a><br>6. 判斷過程</td></tr>
<tr><td align="center" width="33%"><a href="docs/slides/slide-07.jpg"><img src="docs/slides/slide-07.jpg" alt="第 7 頁：原始資料"></a><br>7. 原始資料</td><td align="center" width="33%"><a href="docs/slides/slide-08.jpg"><img src="docs/slides/slide-08.jpg" alt="第 8 頁：每日營運"></a><br>8. 每日營運</td><td align="center" width="33%"><a href="docs/slides/slide-09.jpg"><img src="docs/slides/slide-09.jpg" alt="第 9 頁：待處理問題"></a><br>9. 待處理問題</td></tr>
<tr><td align="center" width="33%"><a href="docs/slides/slide-10.jpg"><img src="docs/slides/slide-10.jpg" alt="第 10 頁：產能風險"></a><br>10. 產能風險</td><td align="center" width="33%"><a href="docs/slides/slide-11.jpg"><img src="docs/slides/slide-11.jpg" alt="第 11 頁：優惠券成效"></a><br>11. 優惠券成效</td><td align="center" width="33%"><a href="docs/slides/slide-12.jpg"><img src="docs/slides/slide-12.jpg" alt="第 12 頁：店家規則與紀錄"></a><br>12. 店家規則與紀錄</td></tr>
<tr><td align="center" width="33%"><a href="docs/slides/slide-13.jpg"><img src="docs/slides/slide-13.jpg" alt="第 13 頁：當日拆解"></a><br>13. 當日拆解</td><td align="center" width="33%"><a href="docs/slides/slide-14.jpg"><img src="docs/slides/slide-14.jpg" alt="第 14 頁：三步開始使用"></a><br>14. 三步開始使用</td><td align="center" width="33%"><a href="docs/slides/slide-15.jpg"><img src="docs/slides/slide-15.jpg" alt="第 15 頁：結尾"></a><br>15. 結尾</td></tr>
</table>

---

# 開發者說明

## 參考的工具與痛點

| 參考對象 | 痛點 | 這個專案的做法 | 怎麼做到 | 解決程度 |
|---|---|---|---|---|
| [Triple Whale Moby](https://www.triplewhale.com/) | 定位偏行銷（廣告、素材、到達頁），較少處理倉儲與出貨 | 從需求預測一路接到產能與延誤風險 | 用歷史預測誤差組成 256 條需求情境，模擬每日積壓，算出無法隔日出貨的機率與需要加開的件數 | ✅ 主要解決 |
| [Amazon Seller Assistant](https://www.nbcbayarea.com/news/business/money-report/amazon-introduces-amelia-an-ai-assistant-for-third-party-sellers/3656892/)（原 Project Amelia） | 報導指出模型以公開資料和 Amazon 賣家資源訓練，判斷偏通用建議 | 依每家店自己的規則判斷，並記住過去決策的結果 | 7 項可調整的店家規則；記錄實際延誤率，若過去低估風險，下次自動收緊目標 | 🟡 部分解決（AI 本身仍未用店家資料訓練） |
| [Shopify Sidekick](https://www.fudge.ai/guides/shopify-sidekick-limitations/) | 主要看 Shopify 後台數據，跨通路分析需要另外的工具 | 官網、App、電商平台、社群導購放在一起分析 | 四個通路共用同一套指標，可拆解比較 | 🟡 部分解決（目前是模擬資料，未串接真實平台） |
| 常見做法：只看用券訂單 | 把本來就會買的人也算成優惠券的功勞，高估成效 | 用對照組計算真正多賺的毛利 | 保留不發券的隨機對照組，比較兩組人均毛利差與 95% 信賴區間 | ✅ 解決 |
| [91APP AgentOne](https://www.businessweekly.com.tw/business/indep/1006932) 等能直接執行的 Agent（推論） | 讓 AI 直接改營運設定，需要嚴格的權限控管 | 只提出建議，由人決定是否執行 | 方案要通過模擬驗證才提出；是否採納、實際結果如何，由使用者記錄 | ✅ 以設計避開 |
| Triple Whale 等完整平台（推論） | 適合工具齊全的大品牌，導入門檻高 | 一個網頁就能打開，免費、不用安裝 | 分析結果嵌在單一 HTML 檔，透過 GitHub Pages 公開 | 🟡 部分解決（換成自己的資料仍需執行 Python） |

痛點中標示「推論」的，是我依產品定位做的判斷，不是該公司公布的資訊。

## 還沒做到的

- 使用模擬資料，沒有真實店家驗證，也沒有串接蝦皮、momo 等平台。
- 店家規則與決策紀錄存在使用者自己的瀏覽器，不會跨裝置同步。
- 線上展示只有規則式判斷；AI 自主判斷需要在 Claude 中開啟。

> 全部為模擬資料，固定亂數種子，可完整重現。退款升高與 App 轉換率下滑是刻意埋入的事件，用來驗證偵測邏輯。

## 執行

```bash
pip install -r requirements.txt
python src/generate.py   # 產生原始資料（約 16.5 萬列，含髒資料）
python src/pipeline.py   # 清理、KPI、預測、產能、優惠券、異常偵測
python src/build.py      # 產生 web/index.html
pytest
```

直接用瀏覽器開啟 `web/index.html` 即可操作（離線模式）。決策路徑測試需要另外安裝 `playwright` 並執行 `playwright install chromium`，未安裝時會自動略過。

## Agent 如何運作

```
任務 → 理解目標、擬定計畫 → 選擇工具 → 執行 → 看結果決定下一步 ─┐
                              ↑________________________________│
     → 檢查數字、計畫、方案 → 未通過則修正 → 結論、依據、建議
```

| 核心能力 | Claude 模式（在 claude.ai 的 artifact 開啟） | 離線模式 |
|---|---|---|
| 目標理解 | Claude 解讀問題並寫下任務與計畫 | 關鍵字比對 |
| 資料取得 | 只能透過 10 個分析工具 | 相同 |
| 規則與記憶 | 依店家規則判斷，參考過去決策的實際結果 | 相同 |
| 自主判斷 | Claude 依每次結果決定下一步 | 依門檻分支 |
| 工具使用 | 自選工具、參數與順序 | 任務對應工具，再依結果追加 |
| 結果評估 | 程式檢查；未通過時要求修正一次 | 相同檢查；方案未達標會換方案重試 |

離線模式是規則式自動化，不是 AI 判斷；作為 Agent 展示時請使用 Claude 模式。Agent 只提出建議，不會更改營運設定。`tests/test_agent.py` 以假模型測試 Claude 模式的流程，不代表模型的判斷品質。

## 店家規則與決策紀錄

AI 模型不需要重新訓練，就能依照每家店的情況判斷：

1. **店家規則**：在網頁的「店家規則與紀錄」修改門檻，按「儲存並套用」。預設值在 `src/config.py` 的 `STORE_RULES`。
2. **決策紀錄**：Agent 提出加開方案後按「記錄這個決策」，實際結果出來後填入實際延誤率。
3. **自動校正**：下次評估產能時，若過去實際延誤高於預測，Agent 會收緊目標延誤風險，建議更保守的加開量。

規則與紀錄存在瀏覽器的 localStorage，只屬於目前這個瀏覽器。

## 系統架構

![系統架構圖](docs/architecture.png)

## 分析方法

| 能力 | 做法 |
|---|---|
| 資料清理 | 去重、日期與通路標準化；可疑金額放隔離區，不直接刪除；每一步留下列數 |
| 需求預測 | 4 種方法、16 週滾動回測；前 10 週選模型，後 6 週驗收 |
| 產能風險 | 以歷史預測誤差組成 256 條需求路徑，推算積壓與無法隔日出貨的機率 |
| 優惠券 | 隨機對照組，比較人均毛利差與 95% 信賴區間，而不是只看用券訂單 |
| 異常偵測 | 轉換率用中位數與 MAD；退款率用兩比例檢定；門檻皆為 4 個標準差 |
| 訂單變化 | 與先前 8 週同星期、無檔期且無優惠券的日子比較 |
| Agent | 多步驟工具呼叫；自動核對數字，加開方案須重新模擬達標才列入建議 |

## 換成自己的資料

1. 以相同欄位覆蓋 `data/raw/` 的三個 CSV：`orders.csv`、`sessions.csv`、`coupon_assignments.csv`。
2. 在 `src/config.py` 修改日期、促銷日曆、優惠券與每日產能。
3. `web/template.html` 內的快捷時段（上週、本月）、「今天」的日期，以及部分建議文字是依示範情境撰寫，需要一併調整。

沒有保留對照組的優惠券無法使用這裡的增量算法。

## 已知限制

- 驗收期內 80% 預測區間的實際涵蓋率低於 80%，檔期密集時不確定性被低估。
- 只有一年資料，耶誕檔期用其他檔期的效果推估。
- 毛利未扣除廣告與運費。
- 異常是需要查證的訊號，不代表已找到原因。
