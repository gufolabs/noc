# ---------------------------------------------------------------------
# CSV Parser
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import csv

from .base import BaseParser


class CSVParser(BaseParser):
    name = "CSV"

    @classmethod
    def to_html(cls, kb_entry):
        reader = csv.reader(list(kb_entry.body.splitlines()))
        r = ["<TABLE BORDER='1' ID='csvtable' class='tablesorter'>", "<thead>"]
        r += ["<TR>"] + [f"<TH>{c}</TH>" for c in next(reader)] + ["</TR>"]
        r += ["</thead>", "<tbody>"]
        for row in reader:
            r += ["<TR>"] + [f"<TD>{c}</TD>" for c in row] + ["</TR>"]
        r.append("</tbody></TABLE>")
        r += [
            "<script type='text/javascript'>",
            "$(document).ready(function() {$('#csvtable').tablesorter();});",
            "</script>",
        ]
        return "".join(r)
