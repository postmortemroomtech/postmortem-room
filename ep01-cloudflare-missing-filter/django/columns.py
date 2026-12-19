from django.db import connection


def columns_unsafe(table: str) -> list[str]:
    """BUG: duplicates columns when another schema has the same table."""
    with connection.cursor() as cur:
        cur.execute(
            "SELECT column_name FROM information_schema.columns WHERE table_name = %s",
            [table],
        )
        return [r[0] for r in cur.fetchall()]


def columns(table: str) -> list[str]:
    """FIX: use Django's introspection, which is scoped to the current database/schema."""
    with connection.cursor() as cur:
        return [c.name for c in connection.introspection.get_table_description(cur, table)]
