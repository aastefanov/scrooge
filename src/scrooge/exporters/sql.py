import sqlalchemy
from sqlalchemy.ext.asyncio import AsyncConnection, AsyncEngine, async_sessionmaker
from sqlmodel import SQLModel

from scrooge.models import Statement, Statements
from scrooge.proctypes import ExporterConnection, StatementExporter


class SQLConnection(ExporterConnection):

    def __init__(self, conn: AsyncConnection):
        self.maker = async_sessionmaker(
            conn
        )


    async def write(self, statements: Statements) -> bool:
        async with self.maker() as session, session.begin():
            session.add_all(statements)
            await session.commit()
        return True

class SQLExporter(StatementExporter):
    def __init__(self, engine: AsyncEngine):
        self.engine: AsyncEngine = engine

    async def drop_schema(self):
        async with self.engine.begin() as conn:
            await conn.run_sync(SQLModel.metadata.drop_all)

    async def create_schema(self):
        async with self.engine.begin() as conn:
            await conn.run_sync(SQLModel.metadata.create_all)

    async def __aenter__(self) -> SQLConnection:
        self.awaiter = self.engine.connect()

        return SQLConnection(await self.awaiter.__aenter__())

    async def __aexit__(self, *args, **kwargs):
        await self.awaiter.__aexit__(*args, **kwargs)
