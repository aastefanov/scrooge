import asyncio
import pathlib
from typing import TypedDict, Unpack

from anyio import Path

from scrooge.proctypes import ImporterConnection, StatementImporter


class DirectoryProps(TypedDict):
    todo: pathlib.Path
    processing:  pathlib.Path
    done: pathlib.Path
    error: pathlib.Path

class DirectoryConnection(ImporterConnection):
    def __init__(self, paths):
        self.paths = paths

    async def __files(self) -> list[Path]:
        return [f async for f in Path(self.paths['todo']).glob('**/*') if await f.is_file()]

    async def wait(self):
        # TODO: notify
        while True:
            if len(files := await self.__files()):
                for f in files:
                    # TODO: actually move files around
                    yield await f.read_bytes()
                    # pass
            await asyncio.sleep(10)

class DirectoryImporter(StatementImporter):
    def __init__(self, **paths: Unpack[DirectoryProps]):
        self.paths = paths

    async def __aenter__(self) -> DirectoryConnection:
        return DirectoryConnection(self.paths)

    async def __aexit__(self, *args, **kwargs):
        pass


    async def next(self):
        pass