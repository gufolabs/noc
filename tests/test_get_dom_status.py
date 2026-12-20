# ----------------------------------------------------------------------
# noc.core.adapters.get_dom_status unittests
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.core.adapters.get_dom_status import IGetDOMStatus


def test_clean_result() -> None:
    res = IGetDOMStatus().clean_result(
        [{"interface": "Gi 0/1", "optical_tx_dbm": "-2.5", "optical_rx_dbm": None}]
    )
    assert res == [{"interface": "Gi 0/1", "optical_tx_dbm": -2.5}]
