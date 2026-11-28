"""Conext product part numbers ("FGA Number") and their model names.

Every Conext device except the gateway reports its part number at input
register 10. The names come from the product tables in Schneider's
Modbus 503 specifications (990-6267 … 990-6278).
"""

from __future__ import annotations

PART_MODELS: dict[str, str] = {
    # XW (Conext XW Modbus 503 spec 990-6268B)
    "865-1000": "Conext XW 6048-120/240-60",
    "865-1000-01": "Conext XW 6048-120/240-60",
    "865-1000-1": "Conext XW 6048-120",
    "865-1005": "Conext XW 4548-120/240-60",
    "865-1005-1": "Conext XW 4548-120-60",
    "865-1010": "Conext XW 4024-120/240-60",
    "865-1010-1": "Conext XW 4024-120-60",
    "865-1035": "Conext XW 6048-230-50",
    "865-1035-61": "Conext XW 6048-230-50",
    "865-1040": "Conext XW 4548-230-50",
    "865-1040-61": "Conext XW 4548-230-50",
    "865-1045": "Conext XW 4024-230-50",
    "865-1045-61": "Conext XW 4024-230-50",
    "865-4524-01": "Conext XW 4524-120/240-60",
    "865-4524-2": "Conext XW 4524-120",
    "865-5324-61": "Conext XW 5324-230-50",
    "865-5524-01": "Conext XW 5524-120-60",
    "865-5524-2": "Conext XW 5524-120-60",
    "865-5524-61": "Conext XW 5524-230-50",
    "865-5548-01": "Conext XW 5548-120/240-60",
    "865-5548-2": "Conext XW 5548-120",
    "865-5548-21": "Conext XW Pro 5548-120/240-60",
    "865-5548-22": "Conext XW Pro 5548-120",
    "865-5548-61": "Conext XW Pro 5548-230-50",
    "865-6848-01": "Conext XW 6848-120/240-60",  # spec lists XW6048 here, but 6048 is 865-1000
    "865-6848-2": "Conext XW 6848-120",
    "865-6848-21": "Conext XW Pro 6848-120/240",
    "865-6848-22": "Conext XW Pro 6848-120",
    "865-7048-01": "Conext XW 7048-120/240-60",
    "865-7048-2": "Conext XW 7048-120-60",
    "865-7048-55": "Conext XW Pro 7048-230-50",
    "865-7048-61": "Conext XW 7048-230-50",
    "865-8548-01": "Conext XW 8548-120/240-60",
    "865-8548-2": "Conext XW 8548-120-60",
    "865-8548-55": "Conext XW Pro 8548-230-50",
    "865-8548-61": "Conext XW 8548-230-50",
    # MPPT 60 (Conext MPPT 60 Modbus 503 spec 990-6269A)
    "865-1030": "Conext MPPT 60-150",
    "865-1030-02": "Conext MPPT 60-150",
    "865-1030-1": "Conext MPPT 60-150",
    # MPPT 80 / 100 (Conext MPPT 80 Modbus 503 spec 990-6270A)
    "865-1032": "Conext MPPT 80 600",
    "865-1032-02": "Conext MPPT 80 600",
    "865-1034": "Conext MPPT 100 600",
    # MPPT Disconnect RS (Conext MPPT Disc RS Modbus 503 spec 990-6273A)
    "865-1036": "Conext MPPT Disconnect RS",
    # SW (Conext SW Modbus 503 spec 990-6267A)
    "865-2524": "Conext SW 2524-120/240",
    "865-2524-61": "Conext SW 2524-230",
    "865-4024": "Conext SW 4024-120/240",
    "865-4024-21": "Conext SW 4024-120/240",
    "865-4024-55": "Conext SW 4024-230",
    "865-4024-61": "Conext SW 4024-230",
    "865-4048": "Conext SW 4048-120/240",
    "865-4048-21": "Conext SW 4048-120/240",
    "865-4048-55": "Conext SW 4048-230",
    "865-4048-61": "Conext SW 4048-230",
    # SCP (Conext SCP Modbus 503 spec 990-6272A)
    "865-1050": "Conext SCP",
    "865-1050-01": "Conext SCP",
    # Battery Monitor (Conext Battery Monitor Modbus 503 spec 990-6278A)
    "865-1080-01": "Conext Battery Monitor",
}


def model_for_part(part: str | None) -> str | None:
    """Return the model name for a part number, or the part number itself."""
    if not part:
        return None
    return PART_MODELS.get(part, part)
