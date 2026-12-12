"""Rule-based category classifier."""
CATEGORY_WORDS = {
    "科技": ["科技", "AI", "人工智慧", "半導體", "晶片", "電腦", "手機", "網路"],
    "財經": ["股市", "台股", "金融", "經濟", "投資", "企業", "市場", "營收"],
    "政治": ["總統", "立法院", "選舉", "政黨", "政府", "外交", "政策"],
    "娛樂": ["電影", "音樂", "藝人", "演唱會", "戲劇", "娛樂"],
    "運動": ["棒球", "籃球", "足球", "賽事", "球隊", "選手", "運動"],
    "國際": ["美國", "中國", "日本", "國際", "歐洲", "全球"],
}

def classify_news(text):
    text = text or ""
    scores = {
        category: sum(text.count(word) for word in words)
        for category, words in CATEGORY_WORDS.items()
    }
    best = max(scores, key=scores.get)
    return best if scores[best] else "國際"
