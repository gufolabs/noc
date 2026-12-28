# ----------------------------------------------------------------------
# BI Extractor
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
import datetime as dt

# NOC modules
from noc.config import config


class BaseExtractor:
    """
    Extract data between timestamps
    """

    name = None
    # Time in seconds to delay extraction
    extract_delay = 0
    # Time in seconds to delay cleaning
    # counting from last extraction
    clean_delay = 0
    # Does extractor apply time-based restriction
    # or just a snapshot of existing data
    is_snapshot = False

    def __init__(self, prefix, start, stop) -> None:
        self.prefix = prefix
        self.start = start
        self.stop = stop
        self.clean_ts = stop - dt.timedelta(seconds=self.clean_delay)
        self.last_ts = None

    @classmethod
    def is_enabled(cls):
        return getattr(config.bi, f"enable_{cls.name}", False)

    def extract(self, *args, **options) -> None:
        pass

    def clean(self, force=False) -> None:
        """

        Args:
            force: Really remove data
        Returns:
            Returned value.
        """

    @classmethod
    def get_start(cls):
        """
        Returns timestamp of first record
        or None when no data found
        Returns:
            Result of returns timestamp of first record.
        """
        if cls.is_snapshot:
            return dt.datetime.now() - dt.timedelta(seconds=cls.extract_delay + 1)
        # Should be overriden
        return None
