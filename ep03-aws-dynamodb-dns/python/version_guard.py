"""Optimistic locking and a guarded clean-up, with sqlite3 so it runs anywhere."""
import sqlite3


class StaleWrite(Exception):
    pass


class TooManyDeletes(Exception):
    pass


def update_if_unchanged(conn, row_id, new_data, expected_version):
    """Write only if the row still has the version we read. Returns the new version."""
    cur = conn.execute(
        "UPDATE plans SET data = ?, version = version + 1 WHERE id = ? AND version = ?",
        (new_data, row_id, expected_version),
    )
    if cur.rowcount == 0:
        raise StaleWrite(f"row {row_id} changed since version {expected_version}")
    return expected_version + 1


def guarded_delete(conn, old_ids, max_fraction=0.10):
    """Delete old rows, but never the active one, and never more than max_fraction of all rows."""
    total = conn.execute("SELECT COUNT(*) FROM plans").fetchone()[0]
    active = conn.execute("SELECT id FROM plans WHERE active = 1").fetchone()
    ids = [i for i in old_ids if not active or i != active[0]]
    if total and len(ids) / total > max_fraction:
        raise TooManyDeletes(f"refusing to delete {len(ids)} of {total} rows; alert a human")
    conn.executemany("DELETE FROM plans WHERE id = ?", [(i,) for i in ids])
    return len(ids)
