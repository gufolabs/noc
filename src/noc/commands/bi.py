# ----------------------------------------------------------------------
# BI extract/load commands
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
import argparse
import asyncio
import datetime as dt
import gzip
import random
import time
from collections.abc import Iterator
from gc import collect
from pathlib import Path
from typing import cast

# Third-party modules
import orjson
from bson import ObjectId
from pymongo.errors import OperationFailure

# NOC modules
from noc.config import config
from noc.core.bi.dictionaries.loader import loader
from noc.core.clickhouse.model import DictionaryModel
from noc.core.etl.bi.extractor.alarmlogs import AlarmLogsExtractor
from noc.core.etl.bi.extractor.alarms import AlarmsExtractor
from noc.core.etl.bi.extractor.managedobject import ManagedObjectsExtractor
from noc.core.etl.bi.extractor.reboots import RebootsExtractor
from noc.core.management.base import BaseCommand
from noc.core.mongo.connection import connect, get_db
from noc.core.msgstream.client import MessageStreamClient
from noc.models import NOCModel, get_model, is_document

BATCH_SIZE = 10000


class Command(BaseCommand):
    EXTRACTORS = [RebootsExtractor, AlarmsExtractor, ManagedObjectsExtractor, AlarmLogsExtractor]
    # Extract by 1-day chunks
    EXTRACT_WINDOW = config.bi.extract_window
    MIN_WINDOW = dt.timedelta(seconds=2)

    def add_arguments(self, parser: argparse.ArgumentParser) -> None:
        subparsers = parser.add_subparsers(dest="cmd", required=True)
        # Args
        parser.add_argument(
            "--data-prefix", default=config.path.bi_data_prefix, help="Show only summary"
        )
        # extract command
        extract = subparsers.add_parser("extract")
        extract.add_argument(
            "--use-archive",
            action="store_true",
            default=False,
            help="Use archived collection for extract",
        )
        # clean command
        clean = subparsers.add_parser("clean")
        clean.add_argument("--force", action="store_true", default=False, help="Really remove data")
        # load command
        subparsers.add_parser("load")
        # dictionary command
        rebuild_dict = subparsers.add_parser("rebuild-dictionary")
        rebuild_dict.add_argument(
            "dictionaries",
            help="List rebuilding dictionaries",
            nargs=argparse.REMAINDER,
            default=None,
        )

    def handle(self, cmd: str, data_prefix: str, *args, **options) -> None:
        self.data_prefix = data_prefix
        connect()
        getattr(self, f"handle_{cmd.replace('-', '_')}")(*args, **options)

    def get_last_extract(self, name):
        coll = get_db()["bi_timestamps"]
        d = coll.find_one({"_id": name})
        if d:
            return d["last_extract"]
        return None

    def set_last_extract(self, name, ts) -> None:
        coll = get_db()["bi_timestamps"]
        coll.update_one({"_id": name}, {"$set": {"last_extract": ts}}, upsert=True)

    def handle_extract(self, use_archive: bool = False, *args, **options) -> None:
        now = dt.datetime.now()
        window = dt.timedelta(seconds=self.EXTRACT_WINDOW)
        for ecls in self.EXTRACTORS:
            if not ecls.is_enabled():
                self.print(f"[{ecls.name}] Not enabled, skipping")
                continue
            start = self.get_last_extract(ecls.name)
            if not start or ecls.is_snapshot:
                start = ecls.get_start()
                if not start:
                    self.print(f"[{ecls.name}] No data, skipping")
                    continue
            stop = now - dt.timedelta(seconds=ecls.extract_delay)
            extracted_record = 0
            is_exception = False
            while start < stop:
                end = min(start + window, stop)
                if hasattr(ecls, "use_archive"):
                    e = ecls(
                        start=start, stop=end, prefix=self.data_prefix, use_archive=use_archive
                    )
                else:
                    e = ecls(start=start, stop=end, prefix=self.data_prefix)
                t0 = time.time()
                try:
                    nr = e.extract(*args, **options)
                except OperationFailure as ex:
                    window = window // 2
                    if window < self.MIN_WINDOW:
                        self.print(
                            f"[{e.name}] Window less than {self.MIN_WINDOW.total_seconds()} seconds. Too many element in interval. Fix it manually"
                        )
                        self.die("Too many elements per interval")
                    self.print(f"[{e.name}] Mongo Exception: {ex}, switch window to: {window}")
                    is_exception = True
                    continue
                self.print(f"[{e.name}] Extracting {start} - {end} ... ", end="", flush=True)
                delta = time.time() - t0
                if delta > 0.0:
                    self.print(f"{int(nr)} records in {delta:.3f}s ({float(nr) / delta:.2f}rec/s)")
                else:
                    self.print("no records")
                self.set_last_extract(ecls.name, e.last_ts or end)
                start += window

                if is_exception:  # Save extracted record after exception
                    extracted_record = nr
                    is_exception = False
                if (
                    window != dt.timedelta(seconds=self.EXTRACT_WINDOW)
                    and nr < extracted_record * 0.75
                ):
                    self.print(f"[{e.name}] Restore Window to: {window * 2}")
                    window = min(window * 2, dt.timedelta(seconds=self.EXTRACT_WINDOW))

    def handle_dictionaries(self, *args, **options) -> None:
        # Extract dictionaries
        for dcls_name in loader:
            dcls: DictionaryModel | None = loader[dcls_name]
            if not dcls:
                continue
            # Temporary XML
            xpath = Path(self.DICT_XML_PREFIX) / f"{dcls._meta.name}.xml.tml"
            self.stdout.write(f"Extracting dictionary XML to {xpath}\n")
            with xpath.open("w") as f:
                f.write(dcls.get_config())
            # Move temporary XML
            xf = xpath.with_suffix("")
            self.stdout.write(f"Rename dictionary XML to {xf}\n")
            xpath.rename(xf)

    def iter_id(self, model) -> Iterator[int | str | ObjectId]:
        if not isinstance(model, tuple):
            model = (model,)
        for m in model:
            if is_document(m):
                match = {}
                d = {}
                while True:
                    cursor = (
                        m._get_collection()
                        .find(match, {"_id": 1}, no_cursor_timeout=True)
                        .sort("_id")
                        .limit(BATCH_SIZE)
                    )
                    for d in cursor:
                        yield d["_id"]
                    if not d:
                        break
                    if match and match["_id"]["$gt"] == d["_id"]:
                        break
                    match = {"_id": {"$gt": d["_id"]}}
            else:
                yield from m.objects.values_list("id", flat=True).order_by("id")

    def handle_rebuild_dictionary(
        self, dictionaries: list[str] | None = None, *args, **options
    ) -> None:
        async def upload(table: str, data: list[bytes]) -> None:
            CHUNK = 500
            n_parts = len(config.clickhouse.cluster_topology.split(","))
            async with MessageStreamClient() as client:
                while data:
                    chunk, data = data[:CHUNK], data[CHUNK:]
                    for part in range(n_parts):
                        await client.publish(
                            b"\n".join(chunk),
                            stream=f"ch.{table}",
                            partition=part,
                        )

        t0 = time.time()
        lt = time.localtime(t0)

        # Extract dictionaries
        for dcls_name in loader:
            if dictionaries and dcls_name not in dictionaries:
                continue
            self.print(f"Rebuild Dictionary: {dcls_name}")
            bi_dict_model: DictionaryModel | None = loader[dcls_name]
            if not bi_dict_model:
                continue
            model = cast("type[NOCModel]", get_model(bi_dict_model._meta.source_model))
            ids = list(self.iter_id(model))
            while ids:
                c_ids, ids = ids[:BATCH_SIZE], ids[BATCH_SIZE:]
                data = []
                collect()  # Collect previous item
                for item in model.objects.filter(id__in=c_ids):
                    try:
                        r = bi_dict_model.extract(item)
                    except (AttributeError, ValueError) as e:
                        self.print(f"[{model}:{item.id}] Error when extract item", e)
                        continue
                    if "bi_id" not in r:
                        r["bi_id"] = item.bi_id
                    r["ts"] = time.strftime("%Y-%m-%d %H:%M:%S", lt)
                    data.append(orjson.dumps(r))
                table = bi_dict_model._meta.db_table
                asyncio.run(upload(table, data))

    def handle_clean(self, *args, **options) -> None:
        for ecls in self.EXTRACTORS:
            if not ecls.is_enabled():
                self.print(f"[{ecls.name}] Not enabled, skipping")
                continue
            stop = self.get_last_extract(ecls.name)
            if not stop:
                continue
            force = options.get("force")
            e = ecls(start=stop, stop=stop, prefix=self.data_prefix)
            self.print(
                f"[{e.name}] Cleaned before {stop - dt.timedelta(seconds=ecls.clean_delay)} ... \n",
                end="",
                flush=True,
            )
            if force:
                self.print(
                    f"All data before {e.name} from collection {stop - dt.timedelta(seconds=ecls.clean_delay)} will be Remove..\n"
                )
                for i in reversed(range(1, 10)):
                    self.print(f"{i}\n")
                    time.sleep(1)
            e.clean(force=force)

    def handle_load(self) -> None:
        async def upload(table: str, data: list[bytes]) -> None:
            CHUNK = 500
            n_parts = len(config.clickhouse.cluster_topology.split(","))
            async with MessageStreamClient() as client:
                while data:
                    chunk, data = data[:CHUNK], data[CHUNK:]
                    await client.publish(
                        b"\n".join(chunk),
                        stream=f"ch.{table}",
                        partition=random.randint(0, n_parts - 1),
                    )

        for p in sorted(Path(self.data_prefix).iterdir()):
            if not p.name.endswith(".jsonl.gz"):
                continue
            # Read data
            with gzip.open(p, "rb") as f:
                data = f.read().splitlines()
            table = p.name.split("-", 1)[0]
            asyncio.run(upload(table, data))
            p.unlink()
