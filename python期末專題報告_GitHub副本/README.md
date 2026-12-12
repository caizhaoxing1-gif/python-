# AI News Analysis Platform（無 API Key 版）

學校專題用 Flask 新聞分析系統。此版本不呼叫 OpenAI，也不需要任何 AI API Key。

## 功能
- Google News RSS 台灣新聞搜尋與標題蒐集；每次匯入 RSS 提供的全部項目
- SQLite + SQLAlchemy 儲存與 URL 去重
- 單一 100 字內擷取式摘要（不是生成式 AI）
- 中文關鍵字規則式情緒分析與新聞分類
- jieba 關鍵字統計、WordCloud 文字雲
- Dashboard、Chart.js 圖表、所有已收錄新聞的台灣日期趨勢（含零筆日期）、多條件搜尋與明確情緒圖例
- REST API、手動更新、錯誤處理與 rotating log

## 安裝（Windows / VS Code）
建議使用 Python 3.11 或 3.12。

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
Copy-Item .env.example .env
python init_db.py
python app.py
```

瀏覽器開啟 http://127.0.0.1:5000

若 PowerShell 不允許啟用虛擬環境，可在 VS Code 終端機選擇 Command Prompt，或使用：
```cmd
.venv\Scripts\activate.bat
```

## GitHub Pages 靜態展示版
`docs/` 包含可部署至 GitHub Pages 的靜態展示頁。它使用 `docs/news.json` 中的虛構示範資料，支援瀏覽器端搜尋與圖表；它不會執行 Flask API、新聞爬蟲或 SQLite。完整功能請依照上方步驟在 Flask 伺服器執行。

將此專案推送至 GitHub 的 `main` 分支後，`.github/workflows/deploy-pages.yml` 會自動部署 `docs/`。首次部署時，請在 GitHub 儲存庫的 **Settings → Pages → Build and deployment** 選擇 **GitHub Actions**。Bootstrap 與 Chart.js 由 CDN 載入，因此瀏覽器需要網路連線。

## 文字雲中文字型
Windows 預設範例為 `C:\\Windows\\Fonts\\msjh.ttc`。若不存在，請把 `.env` 的 `WORDCLOUD_FONT` 改成電腦實際存在的中文字型檔路徑。文字雲生成失敗不會阻止新聞儲存。

## 使用流程
1. 開啟首頁。
2. 點「更新新聞」取得 RSS 新聞。
3. 系統對每筆新聞執行離線摘要、情緒與分類。
4. 使用搜尋欄位篩選資料。
5. 點新聞標題查看詳情與原始來源。

## API
- `GET /api/news?page=1&per_page=10`
- `GET /api/news/<id>`
- `GET /api/search?keyword=...&category=科技&sentiment=Positive`
- `GET /api/keywords`
- `GET /api/dashboard`
- `POST /api/crawl`

搜尋參數：`keyword`、`category`、`source`、`sentiment`、`start_date`、`end_date`、`page`、`per_page`。

API 的時間欄位以 UTC ISO 8601 格式並帶有 Z 時區標記回傳；日期搜尋範圍含首尾，並以台灣時區解讀。

## 重要限制
- RSS 通常只提供標題、連結及摘要片段，不保證取得完整新聞全文或歷史新聞；趨勢統計涵蓋資料庫已收錄的新聞，需按「更新新聞」匯入新項目。
- 規則式情緒分析與分類僅供課堂展示，準確度不等同訓練過的 NLP 模型。
- 需遵守新聞網站 robots.txt、RSS 條款及著作權規範；本專題只保存 RSS 提供的文字片段及來源連結。
- Bootstrap 與 Chart.js 使用 CDN，第一次載入頁面需要網路。
- 不含會員系統、排程與 Docker；可在核心功能穩定後再擴充。

## 本次修復

本修正版以台灣新聞搜尋 RSS 為預設來源，匯入 RSS 所提供的全部項目；趨勢統計涵蓋資料庫全部已收錄新聞並補齊缺日，情緒圖例固定顯示綠色正面、灰色中立、紅色負面。日期與關鍵字搜尋使用同一套資料查詢流程。詳細更新步驟請見「修復說明.md」。

## 靜態檢查
本專案可先用以下命令檢查 Python 語法：
```powershell
python -m compileall .
```
這不等於實際整合測試；RSS 網址、套件安裝、瀏覽器顯示及資料庫操作仍需在你的電腦測試。

## 產生 Word 規格書
```powershell
python generate_doc.py
```
輸出位置：`docs/AI_News_Analysis_Platform_Specification.docx`。
