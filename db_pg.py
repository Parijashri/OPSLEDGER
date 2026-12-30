"""Gives Postgres the small sqlite3-style interface tools.py uses."""
import psycopg

def row(cursor):
    names = [c.name for c in cursor.description or []]
    return lambda values: dict(zip(names, values))

class PG:
    def __init__(self, url): self.c = psycopg.connect(url, row_factory=row, prepare_threshold=None)
    def execute(self, sql, args=()): return self.c.execute(sql.replace("?", "%s"), args or None)
    def executescript(self, sql):
        for s in filter(str.strip, sql.split(";")): self.c.execute(s)
        self.c.commit()
    def commit(self): self.c.commit()
    def __enter__(self): return self
    def __exit__(self, kind, *_): self.c.rollback() if kind else self.c.commit()
