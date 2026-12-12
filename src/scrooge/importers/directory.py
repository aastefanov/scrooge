import asyncio
import pathlib
from collections.abc import AsyncGenerator
from typing import TypedDict, Unpack

from anyio import Path

from scrooge.proctypes import ImporterConnection, ImporterResource, StatementImporter


class DirectoryProps[TPath](TypedDict):
    todo: TPath
    processing:  TPath
    done: TPath
    error: TPath

class FileResource(ImporterResource):
    def __init__(self, file: Path, todo: Path, processing: Path, done: Path, error: Path):
        self.file = file
        self.todo = todo
        self.processing = processing
        self.done = done
        self.error = error

        self._processed = False

    async def __aenter__(self):
        self.file = await self.file.move_into(self.processing)
        return self

    async def __aexit__(self, *args, **kwargs):
        if not self._processed:  # Return to queue
            await asyncio.shield(self.file.move_into(self.todo))
    async def data(self):
        return await self.file.read_bytes()

    async def success(self):
        await asyncio.shield(self.file.move_into(self.done))
        self._processed = True

    async def failure(self):
        await asyncio.shield(self.file.move_into(self.error))
        self._processed = True

class DirectoryConnection(ImporterConnection):

    def __init__(self, paths):
        self.paths = paths

    async def __files(self) -> AsyncGenerator[Path]:
        async for f in Path(self.paths['todo']).glob('**/*'):
            if await f.is_file():
                yield f

    async def wait(self):
        # TODO: inotify instead of sleeping
        while True:
            async for f in self.__files():
                # TODO: actually move files around
                yield FileResource(f, **self.paths)
            try:
                await asyncio.sleep(10)
            except asyncio.CancelledError:
                # TODO: cleanup the inotify
                raise

class DirectoryImporter(StatementImporter):
    def __init__(self, **paths: Unpack[DirectoryProps[pathlib.Path]]):
        self.paths: DirectoryProps[Path] = {k:Path(v) for k,v in paths.items()}  # ty: ignore[invalid-assignment]

    async def __aenter__(self) -> DirectoryConnection:
        return DirectoryConnection(self.paths)

    async def __aexit__(self, *args, **kwargs):
        pass


    async def next(self):
        pass