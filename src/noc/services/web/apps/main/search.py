# ---------------------------------------------------------------------
# main.search application
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Third-party modules
from django.http import HttpRequest
from pymongo.errors import OperationFailure

# NOC modules
from noc.core.adapters.base import IntParameter, UnicodeParameter
from noc.core.i18n import t
from noc.models import NOCModel, get_model
from noc.models.textindex import TextIndex
from noc.services.web.base.extapplication import ExtApplication, api


class SearchApplication(ExtApplication):
    """
    main.search application
    """

    title = t("app-title-search")
    menu = t("nav-search")
    glyph = "search noc-preview"

    @api.post(
        "^$",
        access="launch",
        validate={
            "query": UnicodeParameter(),
            "limit": IntParameter(required=False, default=1000, min_value=1, max_value=1000),
        },
    )
    def api_search(self, request: HttpRequest, query, limit):
        """
        Full-text search over the indexed models.

        The query is passed to the MongoDB ``$text`` search, so the
        text search operators (AND, OR, NOT, phrase queries) are
        supported. A query the search engine rejects (for example a
        field prefix for a non-indexed field) returns a 400 response.
        """
        try:
            results = TextIndex.search(query, limit=limit)
        except OperationFailure as e:
            msg = f"Invalid search query: {e}"
            return self.response_bad_request(msg)
        r = []
        for qr in results:
            model = get_model(qr["model"])
            if not model or not isinstance(model, type) or not issubclass(model, NOCModel):
                continue  # Invalid or non-Django model
            url = model.get_search_result_url(qr["object"])
            r.append(
                {
                    "title": str(qr["title"]),
                    "card": str(qr["card"]),
                    "tags": [str(x) for x in (qr.get("tags", []) or [])],
                    "url": url,
                    "score": qr["score"],
                }
            )
        return r
