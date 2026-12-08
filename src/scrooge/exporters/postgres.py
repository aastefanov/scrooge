import psycopg

from scrooge.models import Statement
from scrooge.proctypes import StatementExporter


class PostgresConnection:

    def __init__(self, conn):
        self.conn = conn

    async def write(self, *statements: Statement):
        async with self.conn.cursor() as cursor:
            # TODO: actually write this
            cursor.executemany()

class PostgresExporter(StatementExporter):
    def __init__(self, url: str):
        self.url = url

    async def __aenter__(self):
        async with await psycopg.AsyncConnection.connect(self.url) as conn:
            return PostgresConnection(conn)

    async def __aexit__(self, *args, **kwargs):
        pass