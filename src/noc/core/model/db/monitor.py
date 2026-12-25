# ----------------------------------------------------------------------
# PostgreSQL connection monitoring
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from psycopg import Cursor

# NOC modules
from noc.core.hist.monitor import get_hist
from noc.core.quantile.monitor import get_quantile
from noc.core.span import Span


class SpanCursor(Cursor):
    def execute(self, query, params=None, *, prepare=None, binary=None):
        label = query.split(None, 1)[0].lower()[:10]
        with Span(
            service="postgres",
            hist=get_hist("postgres", ("command", label)),
            quantile=get_quantile("postgres", ("command", label)),
            in_label=label,
        ):
            return super().execute(query, params, prepare=prepare, binary=binary)
