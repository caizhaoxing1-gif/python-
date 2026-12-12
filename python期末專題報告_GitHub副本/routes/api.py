"""JSON API endpoints consumed by static/js/app.js."""
import json
from datetime import date, datetime, timedelta, timezone
import xml.etree.ElementTree as ET

import requests
from flask import Blueprint, current_app, jsonify, request
from sqlalchemy import func, or_

from extensions import db
from models import News
from crawler.crawler import fetch_news
from services.summarizer import summarize
from services.sentiment import analyze_sentiment
from services.classifier import classify_news
from services.keyword_analyzer import extract_keywords, create_wordcloud

api_bp = Blueprint("api", __name__, url_prefix="/api")


def _news_timestamp():
    """RSS publish_time and created_at are stored as naive UTC datetimes."""
    return func.coalesce(News.publish_time, News.created_at)


def _taiwan_news_date():
    """Convert each news timestamp to a Taiwan calendar date in SQLite."""
    return func.date(func.datetime(_news_timestamp(), "+8 hours"))


def _taiwan_created_date():
    """Convert the database import timestamp to a Taiwan calendar date."""
    return func.date(func.datetime(News.created_at, "+8 hours"))


def _literal_contains(column, value):
    """Build a case-insensitive contains filter where LIKE metacharacters are literal."""
    escaped = value.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
    return column.ilike(f"%{escaped}%", escape="\\")


def _summary_variants(value):
    """Normalize current plain summaries and legacy JSON summary formats."""
    raw = value or ""
    try:
        parsed = json.loads(raw)
    except (json.JSONDecodeError, TypeError):
        parsed = raw

    if isinstance(parsed, dict) and all(str(key).isdigit() for key in parsed):
        return {
            str(key): "" if item is None else str(item)
            for key, item in parsed.items()
        }
    if isinstance(parsed, str):
        return {"100": parsed}
    return {"100": raw}


def _news_payload(item, include_content=False):
    data = item.to_dict(include_content=include_content)
    summaries = _summary_variants(item.summary)
    data["summary"] = summaries.get("100") or next(iter(summaries.values()), "")
    if include_content:
        data["summaries"] = summaries
    return data


def _parse_date_range(start_text, end_text):
    try:
        start_day = datetime.strptime(start_text, "%Y-%m-%d").date() if start_text else None
        end_day = datetime.strptime(end_text, "%Y-%m-%d").date() if end_text else None
    except ValueError as exc:
        raise ValueError("日期格式錯誤，請使用 YYYY-MM-DD。") from exc

    if start_day and end_day and end_day < start_day:
        raise ValueError("結束日期不能早於開始日期。")
    return start_day, end_day


def _filtered_news():
    query = News.query
    keyword = request.args.get("keyword", "").strip()
    category = request.args.get("category", "").strip()
    source = request.args.get("source", "").strip()
    sentiment = request.args.get("sentiment", "").strip()
    start_text = request.args.get("start_date", "").strip()
    end_text = request.args.get("end_date", "").strip()

    if keyword:
        query = query.filter(or_(
            _literal_contains(News.title, keyword),
            _literal_contains(News.content, keyword),
            _literal_contains(News.summary, keyword),
        ))
    if category:
        query = query.filter(News.category == category)
    if source:
        query = query.filter(_literal_contains(News.source, source))
    if sentiment:
        query = query.filter(News.sentiment == sentiment)
    start_day, end_day = _parse_date_range(start_text, end_text)

    # Search and trend grouping both use the same Taiwan-local date expression.
    local_date = _taiwan_news_date()
    if start_day:
        query = query.filter(local_date >= start_day.isoformat())
    if end_day:
        query = query.filter(local_date <= end_day.isoformat())
    return query


@api_bp.get("/news")
def get_news():
    page = max(request.args.get("page", 1, type=int), 1)
    per_page = min(max(request.args.get("per_page", 10, type=int), 1), 100)
    try:
        pagination = _filtered_news().order_by(
            _news_timestamp().desc(), News.id.desc()
        ).paginate(page=page, per_page=per_page, error_out=False)
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400
    return jsonify({
        "items": [_news_payload(item) for item in pagination.items],
        "page": page,
        "per_page": per_page,
        "total": pagination.total,
        "pages": pagination.pages,
    })


@api_bp.get("/news/<int:news_id>")
def get_news_detail(news_id):
    item = News.query.get_or_404(news_id)
    return jsonify(_news_payload(item, include_content=True))


@api_bp.get("/search")
def search_news():
    return get_news()


@api_bp.get("/keywords")
def get_keywords():
    texts = [f"{item.title} {item.content}" for item in News.query.all()]
    return jsonify({"items": extract_keywords(texts)})


@api_bp.get("/dashboard")
def dashboard_data():
    # Taipei has no daylight-saving time; a fixed UTC+8 offset works on Windows.
    taiwan_now = datetime.now(timezone.utc).astimezone(timezone(timedelta(hours=8)))
    today = taiwan_now.date()

    total_count = News.query.count()
    categories = db.session.query(News.category, func.count(News.id)).group_by(News.category).all()
    sentiments = db.session.query(News.sentiment, func.count(News.id)).group_by(News.sentiment).all()

    date_counts = dict(
        db.session.query(_taiwan_news_date(), func.count(News.id))
        .group_by(_taiwan_news_date())
        .all()
    )
    valid_dates = sorted(value for value in date_counts if value)
    trend = []
    if valid_dates:
        current_day = date.fromisoformat(valid_dates[0])
        last_day = max(date.fromisoformat(valid_dates[-1]), today)
        while current_day <= last_day:
            day_text = current_day.isoformat()
            trend.append({"date": day_text, "count": date_counts.get(day_text, 0)})
            current_day += timedelta(days=1)

    today_count = News.query.filter(
        _taiwan_created_date() == today.isoformat()
    ).count()

    texts = [f"{item.title} {item.content}" for item in News.query.all()]
    return jsonify({
        "today_count": today_count,
        "total_count": total_count,
        "categories": [{"category": name, "count": count} for name, count in categories],
        "sentiments": [{"sentiment": name, "count": count} for name, count in sentiments],
        "trend": trend,
        "keywords": extract_keywords(texts, 20),
        "wordcloud_url": "/static/images/wordcloud.png",
    })


@api_bp.post("/crawl")
def crawl_now():
    """Fetch all entries supplied by the configured Taiwan news RSS feed."""
    try:
        entries = fetch_news()
        added = 0
        for entry in entries:
            if News.query.filter_by(url=entry["url"]).first():
                continue
            text = f'{entry["title"]}. {entry["content"]}'
            item = News(
                title=entry["title"],
                content=entry["content"],
                summary=summarize(text),
                sentiment=analyze_sentiment(text),
                category=classify_news(text),
                source=entry["source"],
                publish_time=entry["publish_time"],
                url=entry["url"],
            )
            db.session.add(item)
            added += 1
        db.session.commit()

        all_texts = [f"{item.title} {item.content}" for item in News.query.all()]
        try:
            create_wordcloud(all_texts)
        except Exception as exc:
            current_app.logger.warning("Word cloud generation skipped: %s", exc)
        return jsonify({"message": "新聞更新完成", "fetched": len(entries), "added": added})
    except requests.RequestException as exc:
        db.session.rollback()
        current_app.logger.exception("RSS fetch failed")
        return jsonify({"error": f"新聞來源連線失敗：{exc}"}), 502
    except ET.ParseError:
        db.session.rollback()
        current_app.logger.exception("RSS response was not valid XML")
        return jsonify({"error": "新聞來源回應格式錯誤"}), 502
    except Exception:
        db.session.rollback()
        current_app.logger.exception("Crawl failed")
        return jsonify({"error": "新聞更新失敗，請查看 logs/app.log"}), 500