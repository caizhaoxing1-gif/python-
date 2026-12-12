"""Chinese keyword counts and optional word-cloud image generation."""
from collections import Counter
from pathlib import Path
import re

import jieba
from flask import current_app
from services.text_cleaner import clean_html_text

STOPWORDS = {
    "我們", "你們", "他們", "以及", "因此", "表示", "指出", "目前",
    "今天", "昨天", "新聞", "相關", "進行", "可以", "這個", "一個",
    "已經", "可能", "如果", "就是", "其中", "透過", "對於", "報導",
    "記者", "來源", "點擊", "更多", "相關新聞", "全文", "查看",
    "表示說", "指出說", "進一步", "此外", "目前為止", "一方面",
}


def extract_keywords(texts, limit=20):
    cleaned = [clean_html_text(text) for text in (texts or [])]
    combined = " ".join(cleaned)
    tokens = jieba.lcut(combined)
    words = []
    for token in tokens:
        word = re.sub(r"\s+", "", token).strip("，。！？、；：:,.!?()（）[]【】\"'「」『』")
        if len(word) < 2 or word in STOPWORDS:
            continue
        if re.fullmatch(r"[\W\d_]+", word, flags=re.UNICODE):
            continue
        # This is a Chinese-language news dashboard; discard HTML/RSS and URL fragments.
        if not re.search(r"[\u3400-\u9fff]", word):
            continue
        if re.search(r"(?:href|https?|www|google|rss|html|target|blank|font|nbsp|com)", word, re.I):
            continue
        words.append(word)
    return [{"word": word, "count": count} for word, count in Counter(words).most_common(limit)]


def create_wordcloud(texts):
    """Save a PNG if WordCloud and a usable font are available."""
    from wordcloud import WordCloud
    output = Path(current_app.root_path) / "static" / "images" / "wordcloud.png"
    output.parent.mkdir(parents=True, exist_ok=True)
    frequencies = {item["word"]: item["count"] for item in extract_keywords(texts, limit=100)}
    if not frequencies:
        return None
    font_path = current_app.config.get("WORDCLOUD_FONT")
    kwargs = {"width": 1200, "height": 600, "background_color": "white"}
    if font_path and Path(font_path).exists():
        kwargs["font_path"] = font_path
    else:
        current_app.logger.warning("Chinese font not found; set WORDCLOUD_FONT in .env")
    WordCloud(**kwargs).generate_from_frequencies(frequencies).to_file(str(output))
    return "/static/images/wordcloud.png"
