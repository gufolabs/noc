# ----------------------------------------------------------------------
# ctl endpoints
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
import asyncio
import logging
import tracemalloc
from io import StringIO

# Third-party modules
from fastapi import APIRouter
from fastapi.responses import PlainTextResponse

# NOC modules
from noc.config import config

router = APIRouter()

logger = logging.getLogger("ctl")


@router.post(
    "/api/ctl/prof/start",
    response_class=PlainTextResponse,
    tags=["internal"],
    include_in_schema=False,
)
async def start_prof() -> str:
    """
    Start code profiling
    Returns:
        A status message indicating whether profiling started.
    """
    # Third-party modules
    import yappi

    if yappi.is_running():
        return "Already running"
    yappi.start()
    return "Profiling started"


@router.post(
    "/api/ctl/prof/stop",
    response_class=PlainTextResponse,
    tags=["internal"],
    include_in_schema=False,
)
async def stop_prof() -> str:
    """
    Stop code profiling
    Returns:
        A status message indicating whether profiling stopped.
    """
    # Third-party modules
    import yappi

    if not yappi.is_running():
        return "Not running"
    yappi.stop()
    return "Profiling stopped"


@router.get(
    "/api/ctl/prof/threads",
    response_class=PlainTextResponse,
    tags=["internal"],
    include_in_schema=False,
)
async def get_prof_threads():
    """
    Get running threads info
    Returns:
        Formatted information about running threads.
    """
    # Third-party modules
    import yappi

    i = yappi.get_thread_stats()
    out = StringIO()
    i.print_all(out=out)
    return out.getvalue()


@router.get(
    "/api/ctl/prof/funcs",
    response_class=PlainTextResponse,
    tags=["internal"],
    include_in_schema=False,
)
async def get_prof_funcs():
    """
    Get profiler functions statistics
    Returns:
        Formatted profiler function statistics.
    """
    # Third-party modules
    import yappi

    i = yappi.get_func_stats()
    out = StringIO()
    i.print_all(
        out=out,
        columns={
            0: ("name", 80),
            1: ("ncall", 10),
            2: ("tsub", 8),
            3: ("ttot", 8),
            4: ("tavg", 8),
        },
    )
    return out.getvalue()


@router.post(
    "/api/ctl/manhole", response_class=PlainTextResponse, tags=["internal"], include_in_schema=False
)
async def open_manhole():
    """
    Open manhole
    Returns:
        The UNIX domain socket path for the manhole connection.
    """
    # Third-party modules
    import manhole

    mh = manhole.install()
    return mh.uds_name


@router.post(
    "/api/log/inc", response_class=PlainTextResponse, tags=["internal"], include_in_schema=False
)
async def inc_loglevel():
    """
    Increase loglevel
    Returns:
        The new logging level as a string.
    """
    current_level = logging.root.getEffectiveLevel()
    new_level = max(logging.DEBUG, current_level - 10)
    logger.critical("Changing loglevel: %s -> %s", current_level, new_level)
    logging.root.setLevel(new_level)
    return str(new_level)


@router.post(
    "/api/log/dec", response_class=PlainTextResponse, tags=["internal"], include_in_schema=False
)
async def dec_loglevel():
    """
    Decrease loglevel
    Returns:
        The new logging level as a string.
    """
    current_level = logging.root.getEffectiveLevel()
    new_level = min(logging.CRITICAL, current_level + 10)
    logger.critical("Changing loglevel: %s -> %s", current_level, new_level)
    logging.root.setLevel(new_level)
    return str(new_level)


@router.post(
    "/api/forensic/start",
    response_class=PlainTextResponse,
    tags=["internal"],
    include_in_schema=False,
)
async def forensic_start() -> str:
    """
    Start forensic logging
    Returns:
        `"true"` if forensic logging was started; otherwise, `"false"`.
    """
    if not config.features.forensic:
        logger.critical("Starting forensic logging")
        config.features.forensic = True
        return "true"
    return "false"


@router.post(
    "/api/forensic/stop",
    response_class=PlainTextResponse,
    tags=["internal"],
    include_in_schema=False,
)
async def forensic_stop() -> str:
    """
    Stop forensic logging
    Returns:
        `"true"` if forensic logging was stopped; otherwise, `"false"`.
    """
    if config.features.forensic:
        logger.critical("Stopping forensic logging")
        config.features.forensic = False
        return "true"
    return "false"


@router.post(
    "/api/ctl/memtrace/start",
    response_class=PlainTextResponse,
    tags=["internal"],
    include_in_schema=False,
)
async def start_memtrace() -> str:
    """
    Start code profiling
    Returns:
        A status message confirming that memory tracing started.
    """
    # NOC modules
    from noc.core.service.loader import get_service

    svc = get_service()
    svc.loop.create_task(trace_leak(svc))
    return "Trace Memory Started"


@router.post(
    "/api/ctl/memtrace/stop",
    response_class=PlainTextResponse,
    tags=["internal"],
    include_in_schema=False,
)
async def stop_memtrace() -> str:
    """
    Start code profiling
    Returns:
        A status message confirming that memory tracing stopped.
    """
    tracemalloc.stop()
    tracemalloc.clear_traces()
    return "Trace Memory Stopped"


async def trace_leak(svc, delay: int = 60, top: int = 20, trace: int = 1) -> None:
    """
    Returns:
        Returned value.
    """
    logger.info("Start trace: delay: %s, top: %s, trace: %s", delay, top, trace)
    tracemalloc.start(25)
    start = tracemalloc.take_snapshot()
    prev = start
    while tracemalloc.is_tracing():  # is_tracing added in python 3.9
        await asyncio.sleep(delay)
        current = tracemalloc.take_snapshot()
        # compare current snapshot to starting snapshot
        stats = current.compare_to(start, "filename")
        # compare current snapshot to current snapshot
        prev_stats = current.compare_to(prev, "lineno")
        svc.logger.info("[memtrace] %s", "-" * 80)
        svc.logger.info("[memtrace] Top Diffs since start")
        # Print top diffs since Start: current_snapshot - start snapshot
        for i, stat in enumerate(stats[:top], 1):
            svc.logger.info("[memtrace|top_diffs|%s] %s", i, str(stat))
        svc.logger.info("[memtrace] Top Incremental")
        # Print top incremental stats: current_snapshot - previous snapshot
        for i, stat in enumerate(prev_stats[:top], 1):
            svc.logger.info("[memtrace|top_incremental|%s] %s", i, str(stat))
        svc.logger.info("[memtrace] Top Current")
        # Print top current stats
        for i, stat in enumerate(current.statistics("filename")[:top], 1):
            svc.logger.info("[memtrace|top_current|%s] %s", i, str(stat))
        traces = current.statistics("traceback")
        for stat in traces[:trace]:
            svc.logger.info(
                "[memtrace|traceback] Memory blocks: %s, size: %s", stat.count, stat.size / 1024
            )
    # Set previous snapshot to current snapshot
    # prev = current
