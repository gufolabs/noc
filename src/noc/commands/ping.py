# ----------------------------------------------------------------------
# ping command
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
import argparse
import asyncio
from collections.abc import Iterable
from pathlib import Path

# Third-party modules
from gufo.ping import Ping

# NOC modules
from noc.config import config
from noc.core.management.base import BaseCommand
from noc.core.perf import metrics
from noc.core.validators import is_ipv4


class Command(BaseCommand):
    def add_arguments(self, parser: argparse.ArgumentParser) -> None:
        parser.add_argument("--in", action="append", dest="input", help="File with addresses")
        parser.add_argument(
            "--jobs", action="store", type=int, default=100, dest="jobs", help="Concurrent jobs"
        )
        parser.add_argument("addresses", nargs=argparse.REMAINDER, help="Object name")

    def handle(
        self, input: list[str] | None, addresses: list[str], jobs: int, *args, **options
    ) -> None:
        async def runner() -> None:
            nonlocal lock
            lock = asyncio.Lock()
            tasks = [
                asyncio.create_task(ping_worker(), name=f"ping-{i}")
                for i in range(min(jobs, len(addr_list)))
            ]
            await asyncio.gather(*tasks)

        async def ping_worker() -> None:
            while True:
                async with lock:
                    if not addr_list:
                        break  # Done
                    addr = addr_list.pop(0)
                rtt = await ping.ping(addr)
                if rtt is not None:
                    metrics["address_up"] += 1
                    self.stdout.write(f"{addr} {rtt * 1_000:.2f}ms\n")
                else:
                    metrics["address_down"] += 1
                    self.stdout.write(f"{addr} FAIL\n")

        # Run ping
        addr_list = self.get_addresses(addresses, input)
        lock: asyncio.Lock | None = None
        ping = Ping(tos=config.ping.tos, timeout=1.0)
        asyncio.run(runner())
        down = metrics.get("address_down")
        up = metrics.get("address_up")
        self.stdout.write(f"Stat: down - {down.value if down else 0}; up - {up.value if up else 0}")

    def get_addresses(self, addresses: Iterable[str], input: Iterable[str] | None) -> list[str]:
        addresses = {a for a in addresses if is_ipv4(a)}
        # Read addresses from files
        if input:
            for fn in input:
                try:
                    with Path(fn).open() as f:
                        addresses.update(line.strip() for line in f if is_ipv4(line.strip()))
                except OSError as e:
                    self.die(f"Cannot read file {fn}: {e}\n")
        return sorted(addresses)
