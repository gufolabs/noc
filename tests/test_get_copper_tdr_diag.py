# ----------------------------------------------------------------------
# noc.core.adapters.get_copper_tdr_diag unittests
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.core.adapters.get_copper_tdr_diag import IGetCopperTDRDiag


def test_clean_result() -> None:
    res = IGetCopperTDRDiag().clean_result(
        [
            {
                "interface": "Gi 0/1",
                "pairs": [
                    {"pair": 1, "status": "T", "distance_cm": 600},
                    {"pair": 2, "status": "T", "distance_cm": 600},
                    {"pair": 3, "status": "T", "distance_cm": 600},
                    {"pair": 4, "status": "T", "distance_cm": 600},
                ],
            },
            {
                "interface": "Gi 0/2",
                "pairs": [
                    {"pair": 1, "status": "T", "distance_cm": 600, "variance_cm": 200},
                    {"pair": 2, "status": "S", "distance_cm": 300, "variance_cm": "200"},
                    {"pair": 3, "status": "O", "distance_cm": 0},
                    {"pair": 4, "status": "O", "distance_cm": 0},
                ],
            },
        ]
    )
    assert res == [
        {
            "interface": "Gi 0/1",
            "pairs": [
                {"pair": 1, "status": "T", "distance_cm": 600},
                {"pair": 2, "status": "T", "distance_cm": 600},
                {"pair": 3, "status": "T", "distance_cm": 600},
                {"pair": 4, "status": "T", "distance_cm": 600},
            ],
        },
        {
            "interface": "Gi 0/2",
            "pairs": [
                {"pair": 1, "status": "T", "distance_cm": 600, "variance_cm": 200},
                {"pair": 2, "status": "S", "distance_cm": 300, "variance_cm": 200},
                {"pair": 3, "status": "O", "distance_cm": 0},
                {"pair": 4, "status": "O", "distance_cm": 0},
            ],
        },
    ]
