"""Benchmark: unbounded list vs paginated list on the same real SQLite data.

Upstream TodoListResource.get() ran `SELECT * FROM todos` with no limit.
This fork adds LIMIT/OFFSET. Both query shapes are timed via the real engine.

Run: python scripts/benchmark.py
"""
import os, statistics, sys, tempfile, time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sqlalchemy import text

from app import create_app
from app.db import db as _db, Todo

_tmp = tempfile.mkdtemp(prefix="todo-bench-")
app = create_app(f"sqlite:///{os.path.join(_tmp, 'bench.db')}")
N, ROUNDS = 50000, 50

with app.app_context():
    with _db.engine.begin() as conn:
        for start in range(0, N, 1000):
            conn.execute(
                Todo.__table__.insert(),
                [{"task": f"task {i:06d}"} for i in range(start, start + 1000)],
            )

    def time_query(sql):
        samples = []
        with _db.engine.connect() as conn:
            conn.execute(text(sql)).fetchall()
            for _ in range(ROUNDS):
                t0 = time.perf_counter()
                conn.execute(text(sql)).fetchall()
                samples.append((time.perf_counter() - t0) * 1000)
        return statistics.median(samples)

    unbounded = time_query("SELECT id, task FROM todos")
    paginated = time_query("SELECT id, task FROM todos ORDER BY id DESC LIMIT 20 OFFSET 0")

    print(f"rows in table: {N}")
    print(f"rounds per query: {ROUNDS} (median reported)")
    print(f"upstream unbounded SELECT * : {unbounded:.3f} ms")
    print(f"fork paginated LIMIT 20      : {paginated:.3f} ms")
    print(f"speedup                      : {unbounded / paginated:.2f}x")
    print("note: local SQLite disk file; numbers are from this run only.")
