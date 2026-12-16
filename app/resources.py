"""REST resources, adapted from upstream resources.py.

Upstream TodoResource/TodoListResource endpoints are preserved. Added:
- pagination (limit/offset) on the list endpoint,
- a /todos/meta/count endpoint,
- proper 404 handling on update (upstream crashed with AttributeError when
  updating a missing id, because it dereferenced `todo.task` on None).
"""
from flask import request
from flask_restful import Resource

from .db import Todo, db


def _parse_task():
    data = request.get_json(silent=True) or {}
    task = data.get("task")
    if not isinstance(task, str) or len(task) < 1 or len(task) > 255:
        return None
    return task


class TodoResource(Resource):
    def get(self, id):
        todo = db.session.get(Todo, id)
        if not todo:
            return {"message": f"Todo {id} doesn't exist"}, 404
        return todo.to_dict(), 200

    def delete(self, id):
        todo = db.session.get(Todo, id)
        if not todo:
            return {"message": f"Todo {id} doesn't exist"}, 404
        db.session.delete(todo)
        db.session.commit()
        return {}, 204

    def put(self, id):
        todo = db.session.get(Todo, id)
        if not todo:
            return {"message": f"Todo {id} doesn't exist"}, 404
        task = _parse_task()
        if task is None:
            return {"message": "task must be a non-empty string (<=255)"}, 422
        todo.task = task
        db.session.commit()
        return todo.to_dict(), 200


class TodoCountResource(Resource):
    def get(self):
        return {"count": db.session.query(Todo).count()}, 200


class TodoListResource(Resource):
    def get(self):
        try:
            limit = int(request.args.get("limit", 100))
            offset = int(request.args.get("offset", 0))
        except ValueError:
            return {"message": "limit/offset must be integers"}, 422
        if limit < 1 or limit > 1000 or offset < 0:
            return {"message": "invalid limit/offset"}, 422
        rows = (
            db.session.query(Todo)
            .order_by(Todo.id.desc())
            .limit(limit)
            .offset(offset)
            .all()
        )
        return [r.to_dict() for r in rows], 200

    def post(self):
        task = _parse_task()
        if task is None:
            return {"message": "task must be a non-empty string (<=255)"}, 422
        todo = Todo(task=task)
        db.session.add(todo)
        db.session.commit()
        return todo.to_dict(), 201
