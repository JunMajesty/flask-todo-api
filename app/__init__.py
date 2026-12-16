"""Flask Todo API, adapted from upstream mmautner/simple_api.

Upstream used the removed `flask.ext.restful` import style and a global
session, which cannot run on modern Flask/SQLAlchemy. This fork:
- uses the application-factory pattern,
- uses SQLAlchemy 2.x declarative base,
- adds server-side pagination and a count endpoint,
- ships real integration tests.

Upstream author: Max Mautner
Upstream URL: https://github.com/mmautner/simple_api
License: MIT (see LICENSE)
"""
from flask import Flask
from flask_restful import Api

from .db import db
from .resources import TodoCountResource, TodoListResource, TodoResource


def create_app(database_uri="sqlite:///todos.db"):
    app = Flask(__name__)
    app.config["SQLALCHEMY_DATABASE_URI"] = database_uri
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
    db.init_app(app)

    api = Api(app)
    api.add_resource(TodoCountResource, "/todos/meta/count", endpoint="todo_count")
    api.add_resource(TodoListResource, "/todos", endpoint="todos")
    api.add_resource(TodoResource, "/todos/<int:id>", endpoint="todo")

    with app.app_context():
        db.create_all()
    return app
