import json

from load_features import load_features

GOOD = [{"name": f"f{i}"} for i in range(60)]


def write(tmp_path, data):
    p = tmp_path / "features.json"
    p.write_text(json.dumps(data))
    return p


def test_good_file_loads(tmp_path):
    assert load_features(write(tmp_path, GOOD), last_good=[]) == GOOD


def test_duplicated_file_keeps_last_good(tmp_path):
    doubled = GOOD + GOOD  # what Cloudflare's query produced
    assert load_features(write(tmp_path, doubled), last_good=GOOD) == GOOD


def test_over_limit_keeps_last_good(tmp_path):
    big = [{"name": f"f{i}"} for i in range(250)]
    assert load_features(write(tmp_path, big), last_good=GOOD) == GOOD


def test_broken_json_keeps_last_good(tmp_path):
    p = tmp_path / "features.json"
    p.write_text("{not json")
    assert load_features(p, last_good=GOOD) == GOOD
