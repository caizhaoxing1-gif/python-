"""HTML news pages."""
from datetime import timedelta, timezone

from flask import Blueprint, render_template

from models import News
from services.text_cleaner import clean_html_text
from services.summarizer import summarize

news_bp = Blueprint("news", __name__)
TAIWAN_TIMEZONE = timezone(timedelta(hours=8))


@news_bp.get("/news/<int:news_id>")
def detail(news_id):
    item = News.query.get_or_404(news_id)
    content = clean_html_text(item.content)
    summary = summarize(content or item.title, max_chars=100)

    timestamp = item.publish_time or item.created_at
    if timestamp and timestamp.tzinfo is None:
        timestamp = timestamp.replace(tzinfo=timezone.utc)
    display_time = timestamp.astimezone(TAIWAN_TIMEZONE) if timestamp else None
    timestamp_label = "發布時間" if item.publish_time else "收錄時間"

    return render_template(
        "news_detail.html",
        news=item,
        content=content,
        summary=summary,
        display_time=display_time,
        timestamp_label=timestamp_label,
    )