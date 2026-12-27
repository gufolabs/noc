# ----------------------------------------------------------------------
# Closeable interface
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
from asyncio.exceptions import TimeoutError
from contextlib import suppress

# NOC modules
from noc.core.comp import smart_bytes
from noc.core.ioloop.util import run_sync

# NOC module
from noc.core.log import PrefixLoggerAdapter
from noc.core.perf import metrics

from .error import CLIConnectionReset


class BaseCLI:
    name = "base"

    def __init__(self, script, tos: int | None = None) -> None:
        self.script = script
        self.profile = script.profile
        self.logger = PrefixLoggerAdapter(self.script.logger, self.name)
        self.stream: BaseStream | None = None
        self.tos = tos
        self.is_started = False
        # Current error to raise on TimeoutError
        self.timeout_exception_cls = CLIConnectionReset

    def close(self) -> None:
        self.script.close_current_session()
        self.close_stream()

    def close_stream(self) -> None:
        if self.stream:
            self.logger.debug("Closing stream")
            if self.is_started and self.profile.command_exit:

                async def send_command_exit() -> None:
                    with suppress(Exception):
                        await self.send(smart_bytes(self.profile.command_exit))

                run_sync(send_command_exit())
            self.stream.close()
            self.stream = None

    def is_closed(self):
        return not self.stream

    def _require_stream(self) -> BaseStream:
        if self.stream is None:
            msg = "CLI stream is not started"
            raise RuntimeError(msg)
        return self.stream

    def set_script(self, script) -> None:
        self.script = script
        self.logger = PrefixLoggerAdapter(self.script.logger, self.name)

    def shutdown_session(self) -> None:
        raise NotImplementedError

    def set_timeout(
        self, timeout: float | None = None, error: type[Exception] | None = None
    ) -> None:
        if timeout:
            error = error or CLIConnectionReset
            self.logger.debug("Setting timeout: %ss, error=%s", timeout, error.__name__)
            self.timeout_exception_cls = error
            self._require_stream().set_timeout(timeout)
        else:
            self.logger.debug("Resetting timeouts")
            self.timeout_exception_cls = CLIConnectionReset
            self._require_stream().set_timeout(None)

    def get_stream(self) -> BaseStream:
        """Stream factory. Must be overriden in subclasses."""
        raise NotImplementedError

    async def start_stream(self) -> None:
        self.stream = self.get_stream()
        address = self.script.credentials.get("address")
        self.logger.debug("Connecting %s", address)
        try:
            metrics["cli_connection", ("proto", self.name)] += 1
            await self.stream.connect(address, self.script.credentials.get("cli_port"))
            metrics["cli_connection_success", ("proto", self.name)] += 1
        except ConnectionRefusedError as e:
            self.logger.debug("Connection refused")
            metrics["cli_connection_refused", ("proto", self.name)] += 1
            # Check connection by stream exist, that delete it
            self.stream = None
            raise ConnectionRefusedError from e
        except TimeoutError as e:
            self.logger.debug("Connection timeout")
            metrics["cli_connection_timeout", ("proto", self.name)] += 1
            # Check connection by stream exist, that delete it
            self.stream = None
            msg = "Connection timeout"
            raise ConnectionRefusedError(msg) from e
        self.logger.debug("Connected")
        await self.stream.startup()

    async def send(self, cmd: bytes) -> None:
        raise NotImplementedError


# Avoid circular references
from .stream import BaseStream
