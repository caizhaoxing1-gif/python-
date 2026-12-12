"""Simple lexicon-based sentiment estimation for Chinese news."""
POSITIVE = ["成長", "突破", "成功", "提升", "獲利", "改善", "合作", "創新", "利多", "支持", "增加"]
NEGATIVE = ["下跌", "衰退", "失敗", "危機", "衝突", "災害", "事故", "受傷", "死亡", "弊案", "裁員", "損失"]

def analyze_sentiment(text):
    text = text or ""
    positive = sum(text.count(word) for word in POSITIVE)
    negative = sum(text.count(word) for word in NEGATIVE)
    if positive > negative:
        return "Positive"
    if negative > positive:
        return "Negative"
    return "Neutral"
