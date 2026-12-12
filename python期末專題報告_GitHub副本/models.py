"""Database models."""
from datetime import datetime, timezone

from extensions import db


def utc_now():
    return datetime.now(timezone.utc).replace(tzinfo=None)


def utc_isoformat(value):
    """Serialize naive UTC database timestamps with an explicit UTC marker."""
    if value is None:
        return None
    if value.tzinfo is None:
        value = value.replace(tzinfo=timezone.utc)
    else:
        value = value.astimezone(timezone.utc)
    return value.isoformat().replace("+00:00", "Z")


class News(db.Model):
    __tablename__ = "news"

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(500), nullable=False, index=True)
    content = db.Column(db.Text, nullable=False, default="")
    summary = db.Column(db.Text, nullable=False, default="")
    sentiment = db.Column(db.String(20), nullable=False, default="Neutral", index=True)
    category = db.Column(db.String(30), nullable=False, default="國際", index=True)
    source = db.Column(db.String(120), nullable=False, default="Google News")
    publish_time = db.Column(db.DateTime, nullable=True, index=True)
    url = db.Column(db.String(1000), nullable=False, unique=True)
    created_at = db.Column(db.DateTime, nullable=False, default=utc_now)

    def to_dict(self, include_content=False):
        data = {
            "id": self.id,
            "title": self.title,
            "summary": self.summary,
            "sentiment": self.sentiment,
            "category": self.category,
            "source": self.source,
            "publish_time": utc_isoformat(self.publish_time),
            "url": self.url,
            "created_at": utc_isoformat(self.created_at),
        }
        if include_content:
            data["content"] = self.content
        return data