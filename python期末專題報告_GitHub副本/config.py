"""Application configuration."""
import os
from dotenv import load_dotenv

load_dotenv()
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

class Config:
    SECRET_KEY = os.getenv("SECRET_KEY", "dev-only-change-me")
    SQLALCHEMY_DATABASE_URI = os.getenv(
        "DATABASE_URL",
        f"sqlite:///{(BASE_DIR / 'database' / 'news.db').as_posix()}",
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    JSON_AS_ASCII = False
    DEBUG = os.getenv("FLASK_DEBUG", "0") == "1"
    LOG_DIR = os.getenv("LOG_DIR", str(BASE_DIR / "logs"))
    NEWS_RSS_URL = os.getenv(
        "NEWS_RSS_URL",
        "https://news.google.com/rss/search?q=%E5%8F%B0%E7%81%A3&hl=zh-TW&gl=TW&ceid=TW:zh-Hant",
    )
    REQUEST_TIMEOUT = int(os.getenv("REQUEST_TIMEOUT", "15"))
    WORDCLOUD_FONT = os.getenv(
        "WORDCLOUD_FONT",
        r"C:\Windows\Fonts\msjh.ttc",
    )
