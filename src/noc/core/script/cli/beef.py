# ----------------------------------------------------------------------
# BeefCLI
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
import asyncio

from .cli import CLI
from .telnet import TelnetStream


class BeefStream(TelnetStream):
    def __init__(self, cli: CLI) -> None:
        super().__init__(cli)
        self.cli = cli
        self.beef = None
        self.read_buffer = []
        self.read_event = asyncio.Event()

    def close(self) -> None:
        self.cli = None

    async def connect(
        self,
        address: str,
        port: int | None = None,
        timeout: float | None = None,  # noqa: ASYNC109  # feeds socket I/O timeout for the whole session
    ) -> None:
        assert self.cli is not None
        self.beef = self.cli.script.request_beef()
        if not self.beef:
            # Connection refused
            raise ConnectionRefusedError
        self.cli.set_state("start")

    async def read(self, n: int):
        while True:
            await self.read_event.wait()
            if self.read_buffer:
                data = self.read_buffer.pop(0)
                if not self.read_buffer:
                    self.read_event.clear()
                return data

    async def write(self, data: bytes, raw: bool = False) -> None:
        assert self.cli is not None
        assert self.beef is not None
        try:
            self.read_buffer += list(self.beef.iter_cli_reply(data))
        except KeyError:
            self.read_buffer.append(self.cli.SYNTAX_ERROR_CODE)
        self.read_event.set()

    async def wait_for_read(self) -> None:
        pass

    async def wait_for_write(self) -> None:
        pass

    async def enter_state(self, state) -> None:
        assert self.beef is not None
        self.read_buffer += list(self.beef.iter_fsm_state_reply(state))
        self.read_event.set()


class BeefCLI(CLI):
    name = "beef_cli"

    def __init__(self, *args, **kwargs) -> None:
        super().__init__(*args, **kwargs)
        self.state = "notconnected"
        self.state_tasks: set[asyncio.Task[None]] = set()

    def get_stream(self) -> BeefStream:
        return BeefStream(self)

    def _require_stream(self) -> BeefStream:
        stream = self.stream
        if not isinstance(stream, BeefStream):
            msg = "CLI stream is not a BeefStream"
            raise RuntimeError(msg)
        return stream

    def set_state(self, state) -> None:
        changed = self.state != state
        super().set_state(state)
        # Force state enter reply
        if changed:
            task = asyncio.get_running_loop().create_task(self._require_stream().enter_state(state))
            self.state_tasks.add(task)
            task.add_done_callback(self.state_tasks.discard)

    async def reply_state(self, state) -> None:
        self.logger.debug("Replying '%s' state", state)
        beef = self.script.request_beef()
        for reply in beef.iter_fsm_state_reply(state):
            await self._require_stream().write(reply)

    async def send(self, cmd: bytes, shadow: bool = False) -> None:
        self.logger.debug("Send: %r", cmd if not shadow else "*******")
        if self.state != "prompt":
            return  # Will be replied via reply_state
        await self._require_stream().write(cmd[: -len(self.profile.command_submit)])

    def is_beef(self) -> bool:
        return True

    async def send_pager_reply(self, data, match) -> None:
        """Beef need no pagers"""
        self.collected_data.append(data)
