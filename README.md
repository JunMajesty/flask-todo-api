# flask-todo-api

基于真实开源项目 [`mmautner/simple_api`](https://github.com/mmautner/simple_api) 的 fork 改造，用于展示后端工程能力：读懂源码、定位问题、做可验证的改进、编写集成测试、生成文档与压测数据。

- 上游作者：Max Mautner
- 上游许可证：MIT（见 `LICENSE`，Copyright (c) 2014 Max Mautner）
- 本仓库保留上游 MIT 许可证原文与版权声明
- 上游的接口形态与数据模型归功于原作者；改动清单见下文

## 上游的真实问题（可在上游源码核对）

| 项目 | 上游 | 本 fork |
| --- | --- | --- |
| 导入方式 | `flask.ext.restful`（已从 Flask 移除） | `flask_restful` |
| 应用结构 | 全局变量 + `app.run` | 应用工厂 `create_app()` |
| ORM | `sqlalchemy.ext.declarative` + 全局 scoped session | Flask-SQLAlchemy 3 + `db.session` |
| 更新不存在的 id | `todo.task = ...` 在 `todo` 为 None 时抛 AttributeError | 返回 404 |
| 列表查询 | 全表 `SELECT *`，无分页 | `limit`/`offset` 服务端分页 |
| 输入校验 | `reqparse` 仅取 task，无长度/类型校验 | 显式校验，非法输入 422 |
| 测试 | 无 | 8 个集成测试，97% 覆盖率 |

## 本地运行

```bash
pip install flask flask-restful flask-sqlalchemy sqlalchemy pytest pytest-cov
python -c "from app import create_app; create_app().run()"
```

## 复现验证

```bash
python -m pytest tests/ --cov=app --cov-report=term-missing -q
python scripts/benchmark.py
```

## 已验证结果

- 8 个集成测试全部通过，覆盖率 97%（78 语句，2 未覆盖），见 `docs/coverage_report.txt`
- 5 万行数据下，无分页全表查询 93.709 ms，分页 LIMIT 20 为 0.357 ms，约 263 倍，见 `docs/benchmark_raw.txt`
- 数字来自本机实际运行，仅代表该次环境

## 文档

- `docs/API.md`、`docs/ERD.md`、`docs/ARCHITECTURE.md`、`docs/PERFORMANCE.md`
