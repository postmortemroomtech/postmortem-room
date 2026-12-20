# Ep 01: Cloudflare, Nov 18 2025: one missing database filter

Source: [Cloudflare postmortem, 18 Nov 2025](https://blog.cloudflare.com/18-november-2025-outage/)

## What happened (short)
1. 11:05 UTC: a ClickHouse permissions change let a query also see tables in the `r0` database, not just `default`.
2. The query that builds the Bot Management feature file filtered by table name only, so every column came back twice.
3. The file roughly doubled and exceeded the proxy's hard limit of 200 features (normal use about 60).
4. The Rust code called `unwrap()` on the error and panicked. Proxies returned 5xx errors worldwide.
5. 14:30 a known-good file was pushed; 17:06 everything was restored.

## Bug 1: metadata query without a schema filter
Reproduce with MySQL (needs Docker):
```bash
docker compose up -d
docker compose exec db mysql -uroot -proot < sql/setup.sql
docker compose exec db mysql -uroot -proot app < sql/bug.sql   # every column twice
docker compose exec db mysql -uroot -proot app < sql/fix.sql   # correct
```
Framework versions: [`laravel/ColumnReader.php`](laravel/ColumnReader.php), [`django/columns.py`](django/columns.py).

## Bug 2: trusting your own generated config
[`python/load_features.py`](python/load_features.py) validates size and duplicates and keeps the last good version instead of crashing.
```bash
cd python && python -m pytest -q
```

## Your 2-minute check
- `grep -rn information_schema .` and make sure each query also filters `table_schema`.
- Find every generated file loaded at startup. What happens if it is twice as big tomorrow?
