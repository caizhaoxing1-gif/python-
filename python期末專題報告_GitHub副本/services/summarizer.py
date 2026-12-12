"""Short extractive summaries; works offline without a generative AI key."""
import re
from services.text_cleaner import clean_html_text

_SENTENCE_SPLIT = re.compile(r"(?<=[。！？.!?])\s*")


def summarize(text, max_chars=100):
    """Return one concise summary, up to max_chars, without repeated sentences."""
    clean = clean_html_text(text)
    if not clean:
        return "目前沒有可用的新聞摘要。"

    sentences = []
    seen = set()
    for part in _SENTENCE_SPLIT.split(clean):
        sentence = part.strip(" \t\r\n，,；;。！？.!?")
        if not sentence or sentence in seen:
            continue
        seen.add(sentence)
        sentences.append(sentence)

    result = ""
    for sentence in sentences:
        candidate = f"{result}。{sentence}" if result else sentence
        if len(candidate) <= max_chars:
            result = candidate
            continue
        if not result:
            result = sentence[:max_chars]
        break

    result = (result or clean[:max_chars]).rstrip("，,；;。！？.!? ")
    if not result:
        return "目前沒有可用的新聞摘要。"
    if not result.endswith(("。", "！", "？", ".", "!", "?")):
        result = result[:max_chars - 1].rstrip() + "。"
    return result[:max_chars]
