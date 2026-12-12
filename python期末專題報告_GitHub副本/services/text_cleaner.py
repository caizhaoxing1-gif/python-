"""Normalize RSS/HTML text before analysis or display."""
from __future__ import annotations

import html
import re
from bs4 import BeautifulSoup

_URL_RE = re.compile(r"https?://\S+|www\.\S+", re.IGNORECASE)
_SPACE_RE = re.compile(r"\s+")


def clean_html_text(value: str | None) -> str:
    """Convert HTML fragments/entities into readable plain text."""
    if not value:
        return ""
    decoded = html.unescape(str(value))
    soup = BeautifulSoup(decoded, "html.parser")
    for node in soup(["script", "style", "noscript"]):
        node.decompose()
    text = soup.get_text(" ", strip=True)
    text = html.unescape(text)
    text = _URL_RE.sub(" ", text)
    text = text.replace("\xa0", " ")
    return _SPACE_RE.sub(" ", text).strip()
