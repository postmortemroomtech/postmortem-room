import sqlite3
import pytest
from version_guard import update_if_unchanged, guarded_delete, StaleWrite, TooManyDeletes


def make(n=20):
    c = sqlite3.connect(":memory:")
    c.execute("CREATE TABLE plans (id INTEGER PRIMARY KEY, data TEXT, version INTEGER, active INTEGER)")
    c.executemany("INSERT INTO plans VALUES (?, 'x', 1, ?)", [(i, 1 if i == n else 0) for i in range(1, n + 1)])
    return c


def test_stale_write_is_rejected():
    c = make()
    update_if_unchanged(c, 1, "new", 1)          # job B writes version 1 -> 2
    with pytest.raises(StaleWrite):
        update_if_unchanged(c, 1, "old", 1)      # job A still holds version 1


def test_never_deletes_active_row():
    c = make()
    assert guarded_delete(c, [1, 20]) == 1
    assert c.execute("SELECT COUNT(*) FROM plans WHERE id = 20").fetchone()[0] == 1


def test_limit_stops_big_delete():
    c = make()
    with pytest.raises(TooManyDeletes):
        guarded_delete(c, list(range(1, 10)))
