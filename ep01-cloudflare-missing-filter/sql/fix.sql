-- FIX: also filter by the current database. Returns 3 rows.
SELECT column_name FROM information_schema.columns
WHERE table_name = 'http_requests_features'
  AND table_schema = DATABASE()
ORDER BY column_name;
