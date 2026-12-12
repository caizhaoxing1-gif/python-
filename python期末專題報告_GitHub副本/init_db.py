"""Create database tables explicitly."""
from app import app
from extensions import db

with app.app_context():
    db.create_all()
    print("SQLite tables are ready.")
