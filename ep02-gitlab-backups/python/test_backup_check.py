import os
import time
from pathlib import Path

from backup_check import check


def make(tmp: Path, name: str, size: int, age_h: float) -> Path:
    p = tmp / name
    p.write_bytes(b"x" * size)
    t = time.time() - age_h * 3600
    os.utime(p, (t, t))
    return p


def test_ok(tmp_path):
    make(tmp_path, "db.sql", 5 * 1024 * 1024, 2)
    assert check(tmp_path, 24, 1) == []


def test_empty_directory(tmp_path):
    assert check(tmp_path, 24, 1) == [f"no backup files in {tmp_path}"]


def test_old_backup(tmp_path):
    make(tmp_path, "db.sql", 5 * 1024 * 1024, 40)
    assert any("old" in p for p in check(tmp_path, 24, 1))


def test_tiny_backup(tmp_path):
    make(tmp_path, "db.sql", 100, 1)
    assert any("only" in p for p in check(tmp_path, 24, 1))
