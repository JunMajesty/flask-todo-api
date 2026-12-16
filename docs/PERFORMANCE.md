# 性能对比与说明

原始数据见 `docs/benchmark_raw.txt`，脚本见 `scripts/benchmark.py`。

## 设计

- 数据：真实 SQLite 磁盘库，`todos` 表 50000 行。
- 对比：上游形态 `SELECT id, task FROM todos`（无 LIMIT） vs fork 形态 `... ORDER BY id DESC LIMIT 20`。
- 方法：每种查询预热一次，各执行 50 次取中位数，用真实 engine 执行并 fetchall。

## 结果（本机本次运行）

| 查询 | 中位耗时 |
| --- | --- |
| 上游无分页全表查询 | 93.709 ms |
| fork 分页 LIMIT 20 | 0.357 ms |
| 加速比 | 262.67x |

## 边界

- 差距随数据量增大而扩大；小数据量下差距会缩小。
- 这是查询层微基准，不含 HTTP 与序列化开销。
- 数字来自单次本机运行，不同硬件会有差异，复现命令见 README。
