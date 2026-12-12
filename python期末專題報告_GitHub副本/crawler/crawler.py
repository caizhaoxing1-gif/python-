"""Fetch all available headlines from a public Taiwan news RSS feed."""
import logging
import xml.etree.ElementTree as ET
from datetime import timezone
from email.utils import parsedate_to_datetime

import requests
from flask import current_app
from services.text_cleaner import clean_html_text

logger = logging.getLogger(__name__)


def fetch_news(limit=None):
    """Return normalized RSS entries, optionally limiting the feed item count."""
    feed_url = current_app.config["NEWS_RSS_URL"]
    response = requests.get(
        feed_url,
        timeout=current_app.config["REQUEST_TIMEOUT"],
        headers={"User-Agent": "NewsAnalysisStudentProject/1.0"},
    )
    response.raise_for_status()
    root = ET.fromstring(response.content)
    items = root.findall(".//item")
    if limit is not None:
        items = items[:max(int(limit), 0)]

    results = []
    for item in items:
        title = (item.findtext("title") or "").strip()
        link = (item.findtext("link") or "").strip()
        description = clean_html_text(item.findtext("description") or "")
        pub_date = item.findtext("pubDate")
        source_node = item.find("source")
        source = (source_node.text if source_node is not None else "Google News") or "Google News"

        if not title or not link:
            continue
        try:
            published = parsedate_to_datetime(pub_date) if pub_date else None
            if published and published.tzinfo:
                published = published.astimezone(timezone.utc).replace(tzinfo=None)
        except (TypeError, ValueError, OverflowError):
            published = None

        results.append({
            "title": title,
            "content": description,
            "source": source.strip(),
            "publish_time": published,
            "url": link,
        })
    logger.info("Fetched %s RSS entries", len(results))
    return results