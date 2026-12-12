"""Generate a concise project specification DOCX."""
from pathlib import Path
from docx import Document
from docx.shared import Pt

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "docs" / "AI_News_Analysis_Platform_Specification.docx"

def main():
    OUT.parent.mkdir(parents=True, exist_ok=True)
    doc = Document()
    doc.add_heading("AI News Analysis Platform", 0)
    doc.add_paragraph("學校專題版系統規格書（無 AI API Key 版本）")
    sections = {
        "一、專案目標": [
            "以 Flask、SQLite、SQLAlchemy 建立新聞蒐集與分析平台。",
            "不使用付費生成式 AI API；摘要、情緒與分類採可解釋的離線規則方法。"
        ],
        "二、核心功能": [
            "RSS 新聞蒐集與 URL 去重", "SQLite 新聞資料管理",
            "單一 100 字內擷取式摘要", "jieba 中文關鍵字統計與 Top 20",
            "WordCloud 文字雲", "正面／中立／負面規則式情緒分析",
            "科技、財經、政治、娛樂、運動、國際分類",
            "關鍵字、日期、分類、來源、情緒複合搜尋",
            "Dashboard 統計、所有已收錄新聞的每日趨勢及 Chart.js 圖表",
            "新聞詳情頁與原始來源連結", "REST API",
            "手動觸發更新", "保留會員系統擴充位置",
            "簡易管理功能列為後續擴充", "Docker 列為選做"
        ],
        "三、資料庫": [
            "News：id、title、content、summary、sentiment、category、source、publish_time、url、created_at。",
            "url 設為唯一值，避免重複匯入。"
        ],
        "四、REST API": [
            "GET /api/news", "GET /api/news/<id>", "GET /api/keywords",
            "GET /api/dashboard", "GET /api/search", "POST /api/crawl"
        ],
        "五、前後端結合": [
            "templates/base.html、index.html、news_detail.html 使用 Flask render_template。",
            "static/css/style.css 提供樣式；static/js/app.js 使用 fetch 呼叫 /api/*。",
            "Chart.js 讀取 /api/dashboard 回傳的趨勢、分類與情緒資料。"
        ],
        "六、部署與執行": [
            "建立 Python 虛擬環境，pip install -r requirements.txt。",
            "複製 .env.example 為 .env，執行 python init_db.py，再執行 python app.py。",
            "本機網址：http://127.0.0.1:5000。"
        ],
        "七、限制": [
            "RSS 不保證提供完整新聞全文；摘要以可取得片段為基礎。",
            "規則式分析為課堂展示用途，不代表專業情緒判讀。",
            "本版本不需要 AI API Key；後續可替換成真正的 NLP 模型。"
        ]
    }
    for heading, bullets in sections.items():
        doc.add_heading(heading, level=1)
        for item in bullets:
            doc.add_paragraph(item, style="List Bullet")
    for style in doc.styles:
        if style.type == 1:
            style.font.name = "Microsoft JhengHei"
            style.font.size = Pt(10)
    doc.save(OUT)
    print(f"Created: {OUT}")

if __name__ == "__main__":
    main()
