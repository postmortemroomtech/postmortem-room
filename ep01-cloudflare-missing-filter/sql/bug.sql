-- BUG: filters by table name only. Returns 6 rows (every column twice).
SELECT column_name FROM information_schema.columns
WHERE table_name = 'http_requests_features'
ORDER BY column_name;
