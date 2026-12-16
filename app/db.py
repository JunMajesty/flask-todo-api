"""SQLAlchemy setup and Todo model.

Adapted from upstream models.py/db.py. The Todo table keeps the upstream
columns (id, task); `nullable=False` is now explicit on `task`.
"""
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


class Todo(db.Model):
    __tablename__ = "todos"

    id = db.Column(db.Integer, primary_key=True)
    task = db.Column(db.String(255), nullable=False)

    def to_dict(self):
        return {"id": self.id, "task": self.task}
