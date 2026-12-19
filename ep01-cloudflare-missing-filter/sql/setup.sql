-- Two databases with the same table, like Cloudflare's `default` and `r0`.
CREATE DATABASE IF NOT EXISTS app;
CREATE DATABASE IF NOT EXISTS app_replica;
CREATE TABLE IF NOT EXISTS app.http_requests_features (feature_1 INT, feature_2 INT, feature_3 INT);
CREATE TABLE IF NOT EXISTS app_replica.http_requests_features (feature_1 INT, feature_2 INT, feature_3 INT);
