"""Register templates per Conext device *type*.

A template is slave-agnostic: the same MPPT template is applied to every MPPT
the gateway reports (slave 30, 31, …). Slaves are assigned at runtime from
auto-detection (see devices.py), not hard-coded here.

Template keys keep their original ``gw_`` / ``xw_`` / ``mppt_`` prefixes so the
primary instance of each type produces the same entity unique_ids as earlier
versions — existing entities and history are preserved.

Fields:
    key            unique slug within the device type
    name           friendly name
    input_type     "input" | "holding"
    address        Modbus register address (protocol address, as in the YAML)
    data_type      "uint16" | "int16" | "uint32" | "int32"
    scale          multiplier applied to the raw value (default 1)
    offset         added after scaling (default 0)
    precision      decimal places to round to (None = no rounding)
    unit           unit_of_measurement
    device_class   HA SensorDeviceClass value
    state_class    HA SensorStateClass value
    value_map      dict[int, str] -> render as an enum/text sensor
    to_fahrenheit  bool -> convert a Celsius result to Fahrenheit
    bitmaps        fault/warning bitmap registers (see faults.py) -> render the
                   active codes as text; address is the first bitmap register
"""

from __future__ import annotations

from dataclasses import dataclass

from .faults import (
    MPPT_FAULTS,
    MPPT_WARNINGS,
    SCP_FAULTS,
    SCP_WARNINGS,
    SW_FAULTS,
    SW_WARNINGS,
    XW_FAULTS,
    XW_WARNINGS,
    Bitmap,
)


@dataclass(frozen=True)
class RegTemplate:
    key: str
    name: str
    address: int
    data_type: str = "uint16"
    input_type: str = "input"
    scale: float = 1.0
    offset: float = 0.0
    precision: int | None = None
    unit: str | None = None
    device_class: str | None = None
    state_class: str | None = None
    value_map: dict[int, str] | None = None
    to_fahrenheit: bool = False
    enabled_default: bool = True
    fast: bool = False   # True → polled in the fast (live) coordinator group
    bitmaps: tuple[Bitmap, ...] | None = None

    @property
    def count(self) -> int:
        return 2 if self.data_type in ("uint32", "int32") else 1


def _codes(key: str, name: str, bitmaps: tuple[Bitmap, ...]) -> RegTemplate:
    """A text sensor listing the active fault or warning codes."""
    return RegTemplate(key, name, bitmaps[0][0], bitmaps=bitmaps)


# --- Enum maps (replace the old template-sensor YAML) -----------------------

_ENABLED_MAP = {2: "Standby", 3: "Operating"}
_FLAG_FAULT_MAP = {0: "No Active Faults", 1: "Has Active Faults"}
_FLAG_WARN_MAP = {0: "No Active Warnings", 1: "Has Active Warnings"}
_DEVICE_STATE_MAP = {
    0: "Hibernate",
    1: "Power Save",
    2: "Safe Mode",
    3: "Operating",
    4: "Diagnostic Mode",
    5: "Remote Power Off",
    255: "Data Not Available",
}
_INVERTER_STATUS_MAP = {
    1024: "Invert",
    1025: "AC Pass Through",
    1026: "APS Only",
    1027: "Load Sense",
    1028: "Inverter Disabled",
    1029: "Load Sense Ready",
    1030: "Engaging Inverter",
    1031: "Engaging Inverter",
    1032: "Inverter Standby",
    1033: "Grid-Tied",
    1034: "Grid Support",
    1035: "Gen Support",
    1036: "Sell-to-Grid",
    1037: "Load Shaving",
    1038: "Grid Frequency Stabilization",
    1039: "AC Coupling",
    1040: "Reverse Ibatt",
}
_DISABLED_ENABLED_MAP = {0: "Disabled", 1: "Enabled"}
_CHARGE_MODE_MAP = {0: "Stand alone", 1: "Primary", 2: "Secondary"}
_PRESENT_MAP = {0: "Inactive", 1: "Active"}
_CHARGER_STATUS_MAP = {
    768: "Not Charging", 769: "Bulk", 770: "Absorption", 771: "Overcharge",
    772: "Equalize", 773: "Float", 774: "No Float", 775: "Constant VI",
    776: "Charger Disabled", 777: "Qualifying AC", 778: "Qualifying APS",
    779: "Engaging Charger", 780: "AC Good", 781: "APS Good", 782: "AC Fault",
    783: "Charge", 784: "AC Fault", 785: "Charge", 786: "Absorption Exit Pending",
    787: "Ground Fault", 788: "AC Good Pending", 789: "Load Shaving",
    790: "AC Support", 791: "AC Coupled", 792: "AC Coupled Bulk",
    793: "AC Coupled Absorption", 794: "AC Coupled Float",
    795: "AC Coupled No Float", 796: "External BMS", 797: "Load Sense",
}


# --------------------------- Conext Gateway ------------------------------------
GATEWAY_REGS: list[RegTemplate] = [
    RegTemplate("gw_active_faults", "System Active Faults", 65, "uint16", state_class="measurement"),
    RegTemplate("gw_active_warnings", "System Active Warnings", 67, "uint16", state_class="measurement"),
    RegTemplate("gw_pv_harvest_power", "PV Harvest Power", 68, "uint32", precision=0, unit="W", device_class="power", state_class="measurement", fast=True),
    RegTemplate("gw_dc_charging_power", "DC Charging Power", 70, "uint32", precision=0, unit="W", device_class="power", state_class="measurement"),
    RegTemplate("gw_dc_inverting_power", "DC Inverting Power", 74, "uint32", precision=0, unit="W", device_class="power", state_class="measurement"),
    RegTemplate("gw_grid_input_power", "Grid Input Power", 82, "uint32", precision=0, unit="W", device_class="power", state_class="measurement", fast=True),
    RegTemplate("gw_grid_output_power", "Grid Output Power", 88, "uint32", precision=0, unit="W", device_class="power", state_class="measurement", fast=True),
    RegTemplate("gw_load_power_inout", "Load Power (In/Out)", 94, "int32", precision=0, unit="W", device_class="power", state_class="measurement"),
    RegTemplate("gw_load_output_power", "Load Output Power", 96, "uint32", precision=0, unit="W", device_class="power", state_class="measurement"),
    RegTemplate("gw_load_in_power", "Load In Power", 98, "int32", precision=0, unit="W", device_class="power", state_class="measurement"),
    RegTemplate("gw_load_power", "Load Power", 102, "int32", precision=0, unit="W", device_class="power", state_class="measurement"),
    RegTemplate("gw_cxw_ac1_power", "CXW AC1 Power", 130, "uint32", precision=0, unit="W", device_class="power", state_class="measurement"),
    RegTemplate("gw_cxw_ac_out_power", "CXW AC Out Power", 136, "int32", precision=0, unit="W", device_class="power", state_class="measurement"),
    RegTemplate("gw_mppt_pv_power", "MPPT PV Power", 144, "uint32", precision=0, unit="W", device_class="power", state_class="measurement"),
    RegTemplate("gw_dc_input_energy_hour", "DC Input Energy This Hour", 160, "uint32", scale=0.001, precision=3, unit="kWh", device_class="energy", state_class="total_increasing", enabled_default=False),
    RegTemplate("gw_dc_input_energy_today", "DC Input Energy Today", 164, "uint32", scale=0.001, precision=3, unit="kWh", device_class="energy", state_class="total_increasing", enabled_default=False),
    RegTemplate("gw_dc_input_energy_week", "DC Input Energy This Week", 168, "uint32", scale=0.001, precision=3, unit="kWh", device_class="energy", state_class="total_increasing", enabled_default=False),
    RegTemplate("gw_dc_input_energy_month", "DC Input Energy This Month", 172, "uint32", scale=0.001, precision=3, unit="kWh", device_class="energy", state_class="total_increasing", enabled_default=False),
    RegTemplate("gw_dc_input_energy_year", "DC Input Energy This Year", 176, "uint32", scale=0.001, precision=3, unit="kWh", device_class="energy", state_class="total_increasing", enabled_default=False),
    RegTemplate("gw_dc_input_energy_lifetime", "DC Input Energy Lifetime", 180, "uint32", scale=0.001, precision=3, unit="kWh", device_class="energy", state_class="total_increasing", enabled_default=False),
    RegTemplate("gw_dc_output_energy_hour", "DC Output Energy This Hour", 184, "uint32", scale=0.001, precision=3, unit="kWh", device_class="energy", state_class="total_increasing", enabled_default=False),
    RegTemplate("gw_dc_output_energy_today", "DC Output Energy Today", 188, "uint32", scale=0.001, precision=3, unit="kWh", device_class="energy", state_class="total_increasing", enabled_default=False),
    RegTemplate("gw_dc_output_energy_week", "DC Output Energy This Week", 192, "uint32", scale=0.001, precision=3, unit="kWh", device_class="energy", state_class="total_increasing", enabled_default=False),
    RegTemplate("gw_dc_output_energy_month", "DC Output Energy This Month", 196, "uint32", scale=0.001, precision=3, unit="kWh", device_class="energy", state_class="total_increasing", enabled_default=False),
    RegTemplate("gw_dc_output_energy_year", "DC Output Energy This Year", 200, "uint32", scale=0.001, precision=3, unit="kWh", device_class="energy", state_class="total_increasing", enabled_default=False),
    RegTemplate("gw_dc_output_energy_lifetime", "DC Output Energy Lifetime", 204, "uint32", scale=0.001, precision=3, unit="kWh", device_class="energy", state_class="total_increasing"),
    RegTemplate("gw_grid_input_energy_hour", "Grid Input Energy This Hour", 208, "uint32", scale=0.001, precision=3, unit="kWh", device_class="energy", state_class="total_increasing", enabled_default=False),
    RegTemplate("gw_grid_input_energy_today", "Grid Input Energy Today", 212, "uint32", scale=0.001, precision=3, unit="kWh", device_class="energy", state_class="total_increasing"),
    RegTemplate("gw_grid_input_energy_week", "Grid Input Energy This Week", 216, "uint32", scale=0.001, precision=3, unit="kWh", device_class="energy", state_class="total_increasing", enabled_default=False),
    RegTemplate("gw_grid_input_energy_month", "Grid Input Energy This Month", 220, "uint32", scale=0.001, precision=3, unit="kWh", device_class="energy", state_class="total_increasing", enabled_default=False),
    RegTemplate("gw_grid_input_energy_year", "Grid Input Energy This Year", 224, "uint32", scale=0.001, precision=3, unit="kWh", device_class="energy", state_class="total_increasing", enabled_default=False),
    RegTemplate("gw_grid_input_energy_lifetime", "Grid Input Energy Lifetime", 228, "uint32", scale=0.001, precision=3, unit="kWh", device_class="energy", state_class="total_increasing"),
    RegTemplate("gw_grid_output_energy_hour", "Grid Output Energy This Hour", 232, "uint32", scale=0.001, precision=3, unit="kWh", device_class="energy", state_class="total_increasing", enabled_default=False),
    RegTemplate("gw_grid_output_energy_today", "Grid Output Energy Today", 236, "uint32", scale=0.001, precision=3, unit="kWh", device_class="energy", state_class="total_increasing", enabled_default=False),
    RegTemplate("gw_grid_output_energy_week", "Grid Output Energy This Week", 240, "uint32", scale=0.001, precision=3, unit="kWh", device_class="energy", state_class="total_increasing", enabled_default=False),
    RegTemplate("gw_grid_output_energy_month", "Grid Output Energy This Month", 244, "uint32", scale=0.001, precision=3, unit="kWh", device_class="energy", state_class="total_increasing", enabled_default=False),
    RegTemplate("gw_grid_output_energy_year", "Grid Output Energy This Year", 248, "uint32", scale=0.001, precision=3, unit="kWh", device_class="energy", state_class="total_increasing", enabled_default=False),
    RegTemplate("gw_grid_output_energy_lifetime", "Grid Output Energy Lifetime", 252, "uint32", scale=0.001, precision=3, unit="kWh", device_class="energy", state_class="total_increasing", enabled_default=False),
    RegTemplate("gw_pv_input_energy_hour", "PV Input Energy This Hour", 304, "uint32", scale=0.001, precision=3, unit="kWh", device_class="energy", state_class="total_increasing", enabled_default=False),
    RegTemplate("gw_pv_input_energy_today", "PV Input Energy Today", 308, "uint32", scale=0.001, precision=3, unit="kWh", device_class="energy", state_class="total_increasing"),
    RegTemplate("gw_pv_input_energy_week", "PV Input Energy This Week", 312, "uint32", scale=0.001, precision=3, unit="kWh", device_class="energy", state_class="total_increasing", enabled_default=False),
    RegTemplate("gw_pv_input_energy_month", "PV Input Energy This Month", 316, "uint32", scale=0.001, precision=3, unit="kWh", device_class="energy", state_class="total_increasing", enabled_default=False),
    RegTemplate("gw_pv_input_energy_year", "PV Input Energy This Year", 320, "uint32", scale=0.001, precision=3, unit="kWh", device_class="energy", state_class="total_increasing", enabled_default=False),
    RegTemplate("gw_pv_input_energy_lifetime", "PV Input Energy Lifetime", 324, "uint32", scale=0.001, precision=3, unit="kWh", device_class="energy", state_class="total_increasing"),
    RegTemplate("gw_batt_bank1_voltage", "Battery Bank 1 Voltage", 512, "uint32", scale=0.001, precision=2, unit="V", device_class="voltage", state_class="measurement"),
    RegTemplate("gw_batt_bank1_charging_power", "Battery Bank 1 Charging Power", 520, "uint32", unit="W", device_class="power", state_class="measurement"),
    RegTemplate("gw_batt_bank1_inverting_power", "Battery Bank 1 Inverting Power", 524, "uint32", unit="W", device_class="power", state_class="measurement"),
    RegTemplate("gw_batt_bank2_voltage", "Battery Bank 2 Voltage", 526, "uint32", scale=0.001, precision=2, unit="V", device_class="voltage", state_class="measurement"),
    RegTemplate("gw_batt_bank2_charging_power", "Battery Bank 2 Charging Power", 534, "uint32", unit="W", device_class="power", state_class="measurement"),
    RegTemplate("gw_batt_bank2_inverting_power", "Battery Bank 2 Inverting Power", 538, "uint32", unit="W", device_class="power", state_class="measurement"),
    RegTemplate("gw_batt_bank3_voltage", "Battery Bank 3 Voltage", 540, "uint32", scale=0.001, precision=2, unit="V", device_class="voltage", state_class="measurement"),
    RegTemplate("gw_batt_bank3_charging_power", "Battery Bank 3 Charging Power", 548, "uint32", unit="W", device_class="power", state_class="measurement"),
    RegTemplate("gw_batt_bank3_inverting_power", "Battery Bank 3 Inverting Power", 552, "uint32", unit="W", device_class="power", state_class="measurement"),
    RegTemplate("gw_batt_bank4_voltage", "Battery Bank 4 Voltage", 554, "uint32", scale=0.001, precision=2, unit="V", device_class="voltage", state_class="measurement"),
    RegTemplate("gw_batt_bank4_charging_power", "Battery Bank 4 Charging Power", 562, "uint32", unit="W", device_class="power", state_class="measurement"),
    RegTemplate("gw_batt_bank4_inverting_power", "Battery Bank 4 Inverting Power", 566, "uint32", unit="W", device_class="power", state_class="measurement"),
    RegTemplate("gw_batt_bank5_voltage", "Battery Bank 5 Voltage", 568, "uint32", scale=0.001, precision=2, unit="V", device_class="voltage", state_class="measurement"),
    RegTemplate("gw_batt_bank5_charging_power", "Battery Bank 5 Charging Power", 576, "uint32", unit="W", device_class="power", state_class="measurement"),
    RegTemplate("gw_batt_bank5_inverting_power", "Battery Bank 5 Inverting Power", 580, "uint32", unit="W", device_class="power", state_class="measurement"),
    RegTemplate("gw_batt_bank1_charging_energy_hour", "Battery Bank 1 Charging Energy This Hour", 640, "uint32", scale=0.001, precision=3, unit="kWh", device_class="energy", state_class="total_increasing", enabled_default=False),
    RegTemplate("gw_batt_bank1_charging_energy_today", "Battery Bank 1 Charging Energy Today", 642, "uint32", scale=0.001, precision=3, unit="kWh", device_class="energy", state_class="total_increasing"),
    RegTemplate("gw_batt_bank1_charging_energy_week", "Battery Bank 1 Charging Energy This Week", 644, "uint32", scale=0.001, precision=3, unit="kWh", device_class="energy", state_class="total_increasing", enabled_default=False),
    RegTemplate("gw_batt_bank1_charging_energy_month", "Battery Bank 1 Charging Energy This Month", 646, "uint32", scale=0.001, precision=3, unit="kWh", device_class="energy", state_class="total_increasing", enabled_default=False),
    RegTemplate("gw_batt_bank1_charging_energy_year", "Battery Bank 1 Charging Energy This Year", 648, "uint32", scale=0.001, precision=3, unit="kWh", device_class="energy", state_class="total_increasing", enabled_default=False),
    RegTemplate("gw_batt_bank1_charging_energy_lifetime", "Battery Bank 1 Charging Energy Lifetime", 650, "uint32", scale=0.001, precision=3, unit="kWh", device_class="energy", state_class="total_increasing"),
    RegTemplate("gw_batt_bank1_inverting_energy_hour", "Battery Bank 1 Inverting Energy This Hour", 664, "uint32", scale=0.001, precision=3, unit="kWh", device_class="energy", state_class="total_increasing", enabled_default=False),
    RegTemplate("gw_batt_bank1_inverting_energy_today", "Battery Bank 1 Inverting Energy Today", 666, "uint32", scale=0.001, precision=3, unit="kWh", device_class="energy", state_class="total_increasing"),
    RegTemplate("gw_batt_bank1_inverting_energy_week", "Battery Bank 1 Inverting Energy This Week", 668, "uint32", scale=0.001, precision=3, unit="kWh", device_class="energy", state_class="total_increasing", enabled_default=False),
    RegTemplate("gw_batt_bank1_inverting_energy_month", "Battery Bank 1 Inverting Energy This Month", 670, "uint32", scale=0.001, precision=3, unit="kWh", device_class="energy", state_class="total_increasing", enabled_default=False),
    RegTemplate("gw_batt_bank1_inverting_energy_year", "Battery Bank 1 Inverting Energy This Year", 672, "uint32", scale=0.001, precision=3, unit="kWh", device_class="energy", state_class="total_increasing", enabled_default=False),
    RegTemplate("gw_batt_bank1_inverting_energy_lifetime", "Battery Bank 1 Inverting Energy Lifetime", 674, "uint32", scale=0.001, precision=3, unit="kWh", device_class="energy", state_class="total_increasing"),
    RegTemplate("gw_batt_bank2_charging_energy_hour", "Battery Bank 2 Charging Energy This Hour", 688, "uint32", scale=0.001, precision=3, unit="kWh", device_class="energy", state_class="total_increasing", enabled_default=False),
    RegTemplate("gw_batt_bank2_charging_energy_today", "Battery Bank 2 Charging Energy Today", 690, "uint32", scale=0.001, precision=3, unit="kWh", device_class="energy", state_class="total_increasing"),
    RegTemplate("gw_batt_bank2_charging_energy_week", "Battery Bank 2 Charging Energy This Week", 692, "uint32", scale=0.001, precision=3, unit="kWh", device_class="energy", state_class="total_increasing", enabled_default=False),
    RegTemplate("gw_batt_bank2_charging_energy_month", "Battery Bank 2 Charging Energy This Month", 694, "uint32", scale=0.001, precision=3, unit="kWh", device_class="energy", state_class="total_increasing", enabled_default=False),
    RegTemplate("gw_batt_bank2_charging_energy_year", "Battery Bank 2 Charging Energy This Year", 696, "uint32", scale=0.001, precision=3, unit="kWh", device_class="energy", state_class="total_increasing", enabled_default=False),
    RegTemplate("gw_batt_bank2_charging_energy_lifetime", "Battery Bank 2 Charging Energy Lifetime", 698, "uint32", scale=0.001, precision=3, unit="kWh", device_class="energy", state_class="total_increasing"),
    RegTemplate("gw_batt_bank2_inverting_energy_hour", "Battery Bank 2 Inverting Energy This Hour", 712, "uint32", scale=0.001, precision=3, unit="kWh", device_class="energy", state_class="total_increasing", enabled_default=False),
    RegTemplate("gw_batt_bank2_inverting_energy_today", "Battery Bank 2 Inverting Energy Today", 714, "uint32", scale=0.001, precision=3, unit="kWh", device_class="energy", state_class="total_increasing"),
    RegTemplate("gw_batt_bank2_inverting_energy_week", "Battery Bank 2 Inverting Energy This Week", 716, "uint32", scale=0.001, precision=3, unit="kWh", device_class="energy", state_class="total_increasing", enabled_default=False),
    RegTemplate("gw_batt_bank2_inverting_energy_month", "Battery Bank 2 Inverting Energy This Month", 718, "uint32", scale=0.001, precision=3, unit="kWh", device_class="energy", state_class="total_increasing", enabled_default=False),
    RegTemplate("gw_batt_bank2_inverting_energy_year", "Battery Bank 2 Inverting Energy This Year", 720, "uint32", scale=0.001, precision=3, unit="kWh", device_class="energy", state_class="total_increasing", enabled_default=False),
    RegTemplate("gw_batt_bank2_inverting_energy_lifetime", "Battery Bank 2 Inverting Energy Lifetime", 722, "uint32", scale=0.001, precision=3, unit="kWh", device_class="energy", state_class="total_increasing"),
    RegTemplate("gw_batt_bank3_charging_energy_hour", "Battery Bank 3 Charging Energy This Hour", 736, "uint32", scale=0.001, precision=3, unit="kWh", device_class="energy", state_class="total_increasing", enabled_default=False),
    RegTemplate("gw_batt_bank3_charging_energy_today", "Battery Bank 3 Charging Energy Today", 738, "uint32", scale=0.001, precision=3, unit="kWh", device_class="energy", state_class="total_increasing"),
    RegTemplate("gw_batt_bank3_charging_energy_week", "Battery Bank 3 Charging Energy This Week", 740, "uint32", scale=0.001, precision=3, unit="kWh", device_class="energy", state_class="total_increasing", enabled_default=False),
    RegTemplate("gw_batt_bank3_charging_energy_month", "Battery Bank 3 Charging Energy This Month", 742, "uint32", scale=0.001, precision=3, unit="kWh", device_class="energy", state_class="total_increasing", enabled_default=False),
    RegTemplate("gw_batt_bank3_charging_energy_year", "Battery Bank 3 Charging Energy This Year", 744, "uint32", scale=0.001, precision=3, unit="kWh", device_class="energy", state_class="total_increasing", enabled_default=False),
    RegTemplate("gw_batt_bank3_charging_energy_lifetime", "Battery Bank 3 Charging Energy Lifetime", 746, "uint32", scale=0.001, precision=3, unit="kWh", device_class="energy", state_class="total_increasing"),
    RegTemplate("gw_batt_bank3_inverting_energy_hour", "Battery Bank 3 Inverting Energy This Hour", 760, "uint32", scale=0.001, precision=3, unit="kWh", device_class="energy", state_class="total_increasing", enabled_default=False),
    RegTemplate("gw_batt_bank3_inverting_energy_today", "Battery Bank 3 Inverting Energy Today", 762, "uint32", scale=0.001, precision=3, unit="kWh", device_class="energy", state_class="total_increasing"),
    RegTemplate("gw_batt_bank3_inverting_energy_week", "Battery Bank 3 Inverting Energy This Week", 764, "uint32", scale=0.001, precision=3, unit="kWh", device_class="energy", state_class="total_increasing", enabled_default=False),
    RegTemplate("gw_batt_bank3_inverting_energy_month", "Battery Bank 3 Inverting Energy This Month", 766, "uint32", scale=0.001, precision=3, unit="kWh", device_class="energy", state_class="total_increasing", enabled_default=False),
    RegTemplate("gw_batt_bank3_inverting_energy_year", "Battery Bank 3 Inverting Energy This Year", 768, "uint32", scale=0.001, precision=3, unit="kWh", device_class="energy", state_class="total_increasing", enabled_default=False),
    RegTemplate("gw_batt_bank3_inverting_energy_lifetime", "Battery Bank 3 Inverting Energy Lifetime", 770, "uint32", scale=0.001, precision=3, unit="kWh", device_class="energy", state_class="total_increasing"),
    RegTemplate("gw_batt_bank4_charging_energy_hour", "Battery Bank 4 Charging Energy This Hour", 784, "uint32", scale=0.001, precision=3, unit="kWh", device_class="energy", state_class="total_increasing", enabled_default=False),
    RegTemplate("gw_batt_bank4_charging_energy_today", "Battery Bank 4 Charging Energy Today", 786, "uint32", scale=0.001, precision=3, unit="kWh", device_class="energy", state_class="total_increasing"),
    RegTemplate("gw_batt_bank4_charging_energy_week", "Battery Bank 4 Charging Energy This Week", 788, "uint32", scale=0.001, precision=3, unit="kWh", device_class="energy", state_class="total_increasing", enabled_default=False),
    RegTemplate("gw_batt_bank4_charging_energy_month", "Battery Bank 4 Charging Energy This Month", 790, "uint32", scale=0.001, precision=3, unit="kWh", device_class="energy", state_class="total_increasing", enabled_default=False),
    RegTemplate("gw_batt_bank4_charging_energy_year", "Battery Bank 4 Charging Energy This Year", 792, "uint32", scale=0.001, precision=3, unit="kWh", device_class="energy", state_class="total_increasing", enabled_default=False),
    RegTemplate("gw_batt_bank4_charging_energy_lifetime", "Battery Bank 4 Charging Energy Lifetime", 794, "uint32", scale=0.001, precision=3, unit="kWh", device_class="energy", state_class="total_increasing"),
    RegTemplate("gw_batt_bank4_inverting_energy_hour", "Battery Bank 4 Inverting Energy This Hour", 808, "uint32", scale=0.001, precision=3, unit="kWh", device_class="energy", state_class="total_increasing", enabled_default=False),
    RegTemplate("gw_batt_bank4_inverting_energy_today", "Battery Bank 4 Inverting Energy Today", 810, "uint32", scale=0.001, precision=3, unit="kWh", device_class="energy", state_class="total_increasing"),
    RegTemplate("gw_batt_bank4_inverting_energy_week", "Battery Bank 4 Inverting Energy This Week", 812, "uint32", scale=0.001, precision=3, unit="kWh", device_class="energy", state_class="total_increasing", enabled_default=False),
    RegTemplate("gw_batt_bank4_inverting_energy_month", "Battery Bank 4 Inverting Energy This Month", 814, "uint32", scale=0.001, precision=3, unit="kWh", device_class="energy", state_class="total_increasing", enabled_default=False),
    RegTemplate("gw_batt_bank4_inverting_energy_year", "Battery Bank 4 Inverting Energy This Year", 816, "uint32", scale=0.001, precision=3, unit="kWh", device_class="energy", state_class="total_increasing", enabled_default=False),
    RegTemplate("gw_batt_bank4_inverting_energy_lifetime", "Battery Bank 4 Inverting Energy Lifetime", 818, "uint32", scale=0.001, precision=3, unit="kWh", device_class="energy", state_class="total_increasing"),
    RegTemplate("gw_batt_bank5_charging_energy_hour", "Battery Bank 5 Charging Energy This Hour", 832, "uint32", scale=0.001, precision=3, unit="kWh", device_class="energy", state_class="total_increasing", enabled_default=False),
    RegTemplate("gw_batt_bank5_charging_energy_today", "Battery Bank 5 Charging Energy Today", 834, "uint32", scale=0.001, precision=3, unit="kWh", device_class="energy", state_class="total_increasing"),
    RegTemplate("gw_batt_bank5_charging_energy_week", "Battery Bank 5 Charging Energy This Week", 836, "uint32", scale=0.001, precision=3, unit="kWh", device_class="energy", state_class="total_increasing", enabled_default=False),
    RegTemplate("gw_batt_bank5_charging_energy_month", "Battery Bank 5 Charging Energy This Month", 838, "uint32", scale=0.001, precision=3, unit="kWh", device_class="energy", state_class="total_increasing", enabled_default=False),
    RegTemplate("gw_batt_bank5_charging_energy_year", "Battery Bank 5 Charging Energy This Year", 840, "uint32", scale=0.001, precision=3, unit="kWh", device_class="energy", state_class="total_increasing", enabled_default=False),
    RegTemplate("gw_batt_bank5_charging_energy_lifetime", "Battery Bank 5 Charging Energy Lifetime", 842, "uint32", scale=0.001, precision=3, unit="kWh", device_class="energy", state_class="total_increasing"),
    RegTemplate("gw_batt_bank5_inverting_energy_hour", "Battery Bank 5 Inverting Energy This Hour", 856, "uint32", scale=0.001, precision=3, unit="kWh", device_class="energy", state_class="total_increasing", enabled_default=False),
    RegTemplate("gw_batt_bank5_inverting_energy_today", "Battery Bank 5 Inverting Energy Today", 858, "uint32", scale=0.001, precision=3, unit="kWh", device_class="energy", state_class="total_increasing"),
    RegTemplate("gw_batt_bank5_inverting_energy_week", "Battery Bank 5 Inverting Energy This Week", 860, "uint32", scale=0.001, precision=3, unit="kWh", device_class="energy", state_class="total_increasing", enabled_default=False),
    RegTemplate("gw_batt_bank5_inverting_energy_month", "Battery Bank 5 Inverting Energy This Month", 862, "uint32", scale=0.001, precision=3, unit="kWh", device_class="energy", state_class="total_increasing", enabled_default=False),
    RegTemplate("gw_batt_bank5_inverting_energy_year", "Battery Bank 5 Inverting Energy This Year", 864, "uint32", scale=0.001, precision=3, unit="kWh", device_class="energy", state_class="total_increasing", enabled_default=False),
    RegTemplate("gw_batt_bank5_inverting_energy_lifetime", "Battery Bank 5 Inverting Energy Lifetime", 866, "uint32", scale=0.001, precision=3, unit="kWh", device_class="energy", state_class="total_increasing"),
    RegTemplate("gw_battery_soc", "Battery SOC", 968, "uint32", unit="%", device_class="battery", state_class="measurement", fast=True),
    RegTemplate("gw_batt_bank2_soc", "Battery Bank 2 SOC", 978, "uint32", unit="%", device_class="battery", state_class="measurement"),
    RegTemplate("gw_batt_bank3_soc", "Battery Bank 3 SOC", 988, "uint32", unit="%", device_class="battery", state_class="measurement"),
    RegTemplate("gw_batt_bank4_soc", "Battery Bank 4 SOC", 998, "uint32", unit="%", device_class="battery", state_class="measurement"),
    RegTemplate("gw_batt_bank5_soc", "Battery Bank 5 SOC", 1008, "uint32", unit="%", device_class="battery", state_class="measurement"),
]

# --------------------------- XW+ / XW Pro inverter -----------------------------
XW_REGS: list[RegTemplate] = [
    _codes("xw_fault_codes", "Active Fault Codes", XW_FAULTS),
    _codes("xw_warning_codes", "Active Warning Codes", XW_WARNINGS),
    RegTemplate("xw_inverter_enabled", "Inverter Enabled", 71, "uint16", value_map=_DISABLED_ENABLED_MAP),
    RegTemplate("xw_active_faults", "Active Faults", 75, "uint16", value_map=_FLAG_FAULT_MAP),
    RegTemplate("xw_active_warnings", "Active Warnings", 76, "uint16", value_map=_FLAG_WARN_MAP),
    RegTemplate("xw_battery_voltage", "Battery Voltage", 80, "uint32", scale=0.001, precision=3, unit="V", device_class="voltage", state_class="measurement"),
    RegTemplate("xw_battery_current", "Battery Current", 82, "int32", scale=0.001, precision=3, unit="A", device_class="current", state_class="measurement"),
    RegTemplate("xw_battery_power", "Battery Power", 84, "int32", precision=0, unit="W", device_class="power", state_class="measurement", fast=True),
    RegTemplate("xw_battery_temperature", "Battery Temperature", 86, "uint16", scale=0.01, offset=-273, precision=2, unit="°C", device_class="temperature", state_class="measurement", enabled_default=False),
    RegTemplate("xw_grid_ac_input_power", "Grid AC Input Power", 108, "int32", unit="W", device_class="power", state_class="measurement"),
    RegTemplate("xw_grid_ac_l1_voltage", "Grid AC L1 Voltage", 110, "uint32", scale=0.001, precision=2, unit="V", device_class="voltage", state_class="measurement"),
    RegTemplate("xw_grid_ac_l2_voltage", "Grid AC L2 Voltage", 114, "uint32", scale=0.001, precision=2, unit="V", device_class="voltage", state_class="measurement"),
    RegTemplate("xw_inverter_status", "Inverter Status", 122, "uint16", value_map=_INVERTER_STATUS_MAP, fast=True),
    RegTemplate("xw_load_ac_voltage", "Load AC Voltage", 140, "uint32", scale=0.001, precision=3, unit="V", device_class="voltage", state_class="measurement"),
    RegTemplate("xw_load_ac_current", "Load AC Current", 150, "int32", scale=0.001, precision=3, unit="A", device_class="current", state_class="measurement"),
    RegTemplate("xw_load_ac_frequency", "Load AC Frequency", 152, "uint16", scale=0.01, precision=2, unit="Hz", device_class="frequency", state_class="measurement"),
    RegTemplate("xw_load_ac_power", "Load AC Power", 154, "int32", unit="W", device_class="power", state_class="measurement", fast=True),
    RegTemplate("xw_energy_from_battery_hour", "Energy From Battery This Hour", 208, "uint32", scale=0.001, precision=3, unit="kWh", device_class="energy", state_class="total_increasing", enabled_default=False),
    RegTemplate("xw_energy_from_battery_lifetime", "Energy From Battery Lifetime", 228, "uint32", scale=0.001, precision=3, unit="kWh", device_class="energy", state_class="total_increasing", enabled_default=False),
    RegTemplate("xw_energy_to_battery_hour", "Energy To Battery This Hour", 232, "uint32", scale=0.001, precision=3, unit="kWh", device_class="energy", state_class="total_increasing", enabled_default=False),
    RegTemplate("xw_energy_to_battery_lifetime", "Energy To Battery Lifetime", 252, "uint32", scale=0.001, precision=3, unit="kWh", device_class="energy", state_class="total_increasing", enabled_default=False),
    RegTemplate("xw_grid_input_energy_hour", "Grid Input Energy This Hour", 256, "uint32", scale=0.001, precision=3, unit="kWh", device_class="energy", state_class="total_increasing", enabled_default=False),
    RegTemplate("xw_grid_input_energy_today", "Grid Input Energy Today", 260, "uint32", scale=0.001, precision=3, unit="kWh", device_class="energy", state_class="total_increasing"),
    RegTemplate("xw_grid_input_energy_lifetime", "Grid Input Energy Lifetime", 276, "uint32", scale=0.001, precision=3, unit="kWh", device_class="energy", state_class="total_increasing"),
]

# --------------------------- MPPT 60 charge controller -------------------------
MPPT_REGS: list[RegTemplate] = [
    RegTemplate("mppt_device_state", "Device State", 64, "uint16", value_map=_DEVICE_STATE_MAP),
    RegTemplate("mppt_charger_enabled_status", "Charger Enabled Status", 65, "uint16", value_map=_DISABLED_ENABLED_MAP),
    RegTemplate("mppt_charge_mode_status", "Charge Mode Status", 67, "uint16", value_map=_CHARGE_MODE_MAP),
    RegTemplate("mppt_active_faults", "Active Faults", 68, "uint16", value_map=_FLAG_FAULT_MAP),
    RegTemplate("mppt_active_warnings", "Active Warnings", 69, "uint16", value_map=_FLAG_WARN_MAP),
    _codes("mppt_fault_codes", "Active Fault Codes", MPPT_FAULTS),
    _codes("mppt_warning_codes", "Active Warning Codes", MPPT_WARNINGS),
    RegTemplate("mppt_pv_voltage", "PV Voltage", 76, "uint32", scale=0.001, precision=3, unit="V", device_class="voltage", state_class="measurement"),
    RegTemplate("mppt_pv_current", "PV Current", 78, "uint32", scale=0.001, precision=3, unit="A", device_class="current", state_class="measurement"),
    RegTemplate("mppt_pv_power", "PV Power", 80, "uint32", precision=0, unit="W", device_class="power", state_class="measurement", fast=True),
    RegTemplate("mppt_dc_output_voltage", "DC Output Voltage", 88, "int32", scale=0.001, precision=3, unit="V", device_class="voltage", state_class="measurement"),
    RegTemplate("mppt_dc_output_current", "DC Output Current", 90, "int32", scale=0.001, precision=3, unit="A", device_class="current", state_class="measurement"),
    RegTemplate("mppt_dc_output_power", "DC Output Power", 92, "uint32", precision=0, unit="W", device_class="power", state_class="measurement"),
    RegTemplate("mppt_energy_pv_hour", "Energy From PV This Hour", 102, "uint32", scale=0.001, precision=3, unit="kWh", device_class="energy", state_class="total_increasing"),
    RegTemplate("mppt_energy_pv_today", "Energy From PV Today", 106, "uint32", scale=0.001, precision=3, unit="kWh", device_class="energy", state_class="total_increasing"),
    RegTemplate("mppt_energy_pv_week", "Energy From PV This Week", 110, "uint32", scale=0.001, precision=3, unit="kWh", device_class="energy", state_class="total_increasing"),
    RegTemplate("mppt_energy_pv_month", "Energy From PV This Month", 114, "uint32", scale=0.001, precision=3, unit="kWh", device_class="energy", state_class="total_increasing"),
    RegTemplate("mppt_energy_pv_year", "Energy From PV This Year", 118, "uint32", scale=0.001, precision=3, unit="kWh", device_class="energy", state_class="total_increasing"),
    RegTemplate("mppt_energy_pv_lifetime", "Energy From PV Lifetime", 122, "uint32", scale=0.001, precision=3, unit="kWh", device_class="energy", state_class="total_increasing"),
    RegTemplate("mppt_operating_mode", "Operating Mode", 172, "uint16", input_type="holding", value_map=_ENABLED_MAP),
]

# --------------------------- System Control Panel (SCP) ------------------------
SCP_REGS: list[RegTemplate] = [
    RegTemplate("scp_device_state", "Device State", 64, "uint16", value_map=_DEVICE_STATE_MAP),
    RegTemplate("scp_device_present", "Device Present", 65, "uint16", value_map=_PRESENT_MAP),
    RegTemplate("scp_active_faults", "Active Faults", 66, "uint16", value_map=_FLAG_FAULT_MAP),
    RegTemplate("scp_active_warnings", "Active Warnings", 67, "uint16", value_map=_FLAG_WARN_MAP),
    _codes("scp_fault_codes", "Active Fault Codes", SCP_FAULTS),
    _codes("scp_warning_codes", "Active Warning Codes", SCP_WARNINGS),
    RegTemplate("scp_operating_mode", "Operating Mode", 73, "uint16", input_type="holding", value_map=_ENABLED_MAP),
]

# --------------------------- Conext SW inverter --------------------------------
SW_REGS: list[RegTemplate] = [
    # Status block per Schneider's SW spec 990-6267A (hex addresses 0x0040-0x0046).
    RegTemplate("sw_device_state", "Device State", 64, "uint16", value_map=_DEVICE_STATE_MAP),
    RegTemplate("sw_inverter_enabled", "Inverter Enabled", 66, "uint16", value_map=_DISABLED_ENABLED_MAP),
    RegTemplate("sw_charger_enabled", "Charger Enabled", 67, "uint16", value_map=_DISABLED_ENABLED_MAP),
    RegTemplate("sw_active_faults", "Active Faults", 68, "uint16", value_map=_FLAG_FAULT_MAP),
    RegTemplate("sw_active_warnings", "Active Warnings", 69, "uint16", value_map=_FLAG_WARN_MAP),
    RegTemplate("sw_charge_mode_status", "Charge Mode Status", 70, "uint16", value_map=_CHARGE_MODE_MAP),
    _codes("sw_fault_codes", "Active Fault Codes", SW_FAULTS),
    _codes("sw_warning_codes", "Active Warning Codes", SW_WARNINGS),
    RegTemplate("sw_inverter_status", "Inverter Status", 75, "uint16", value_map=_INVERTER_STATUS_MAP),
    RegTemplate("sw_battery_voltage", "Battery Voltage", 78, "uint32", scale=0.001, precision=3, unit="V", device_class="voltage", state_class="measurement"),
    RegTemplate("sw_battery_current", "Battery Current", 80, "int32", scale=0.001, precision=3, unit="A", device_class="current", state_class="measurement"),
    RegTemplate("sw_battery_power", "Battery Power", 82, "int32", precision=0, unit="W", device_class="power", state_class="measurement", fast=True),
    RegTemplate("sw_battery_temperature", "Battery Temperature", 84, "uint16", scale=0.01, offset=-273, precision=2, unit="°C", device_class="temperature", state_class="measurement"),
    RegTemplate("sw_charger_status", "Charger Status", 85, "uint16", value_map=_CHARGER_STATUS_MAP),
    RegTemplate("sw_invert_dc_power", "Invert DC Power", 88, "uint32", precision=0, unit="W", device_class="power", state_class="measurement"),
    RegTemplate("sw_charge_dc_power", "Charge DC Power", 92, "uint32", precision=0, unit="W", device_class="power", state_class="measurement"),
    RegTemplate("sw_ac1_frequency", "AC1 Frequency", 95, "uint16", scale=0.01, precision=2, unit="Hz", device_class="frequency", state_class="measurement"),
    RegTemplate("sw_ac1_voltage", "AC1 Voltage", 96, "uint32", scale=0.001, precision=2, unit="V", device_class="voltage", state_class="measurement"),
    RegTemplate("sw_ac1_input_power", "AC1 Input Power", 100, "int32", precision=0, unit="W", device_class="power", state_class="measurement"),
    RegTemplate("sw_load_ac_voltage", "Load AC Voltage", 120, "uint32", scale=0.001, precision=2, unit="V", device_class="voltage", state_class="measurement"),
    RegTemplate("sw_load_ac_current", "Load AC Current", 130, "int32", scale=0.001, precision=3, unit="A", device_class="current", state_class="measurement"),
    RegTemplate("sw_load_ac_power", "Load AC Power", 132, "int32", precision=0, unit="W", device_class="power", state_class="measurement", fast=True),
    RegTemplate("sw_load_ac_frequency", "Load AC Frequency", 138, "uint16", scale=0.01, precision=2, unit="Hz", device_class="frequency", state_class="measurement"),
    RegTemplate("sw_energy_from_battery_today", "Energy From Battery Today", 148, "uint32", scale=0.001, precision=3, unit="kWh", device_class="energy", state_class="total_increasing"),
    RegTemplate("sw_energy_to_battery_today", "Energy To Battery Today", 172, "uint32", scale=0.001, precision=3, unit="kWh", device_class="energy", state_class="total_increasing"),
    RegTemplate("sw_ac1_input_energy_today", "AC1 Input Energy Today", 196, "uint32", scale=0.001, precision=3, unit="kWh", device_class="energy", state_class="total_increasing"),
    RegTemplate("sw_ac1_input_energy_lifetime", "AC1 Input Energy Lifetime", 212, "uint32", scale=0.001, precision=3, unit="kWh", device_class="energy", state_class="total_increasing"),
    RegTemplate("sw_load_output_energy_today", "Load Output Energy Today", 220, "uint32", scale=0.001, precision=3, unit="kWh", device_class="energy", state_class="total_increasing"),
    RegTemplate("sw_load_output_energy_lifetime", "Load Output Energy Lifetime", 236, "uint32", scale=0.001, precision=3, unit="kWh", device_class="energy", state_class="total_increasing"),
]

# --------------------------- Battery Monitor -----------------------------------
BATTMON_REGS: list[RegTemplate] = [
    RegTemplate("bm_device_state", "Device State", 64, "uint16", value_map=_DEVICE_STATE_MAP),
    RegTemplate("bm_battery_voltage", "Battery Voltage", 70, "uint32", scale=0.001, precision=3, unit="V", device_class="voltage", state_class="measurement"),
    RegTemplate("bm_battery_current", "Battery Current", 72, "int32", scale=0.001, precision=3, unit="A", device_class="current", state_class="measurement", fast=True),
    RegTemplate("bm_battery_temperature", "Battery Temperature", 74, "uint32", scale=0.01, offset=-273, precision=2, unit="°C", device_class="temperature", state_class="measurement"),
    RegTemplate("bm_battery_soc", "State of Charge", 76, "uint32", unit="%", device_class="battery", state_class="measurement", fast=True),
    RegTemplate("bm_battery_soh", "State of Health", 78, "uint32", unit="%", state_class="measurement"),
    RegTemplate("bm_capacity_remaining", "Capacity Remaining", 88, "uint32", unit="Ah", state_class="measurement"),
    RegTemplate("bm_capacity_removed", "Capacity Removed", 90, "uint32", unit="Ah", state_class="measurement"),
    RegTemplate("bm_time_to_full", "Time To Full", 94, "uint32", unit="min", device_class="duration", state_class="measurement"),
    RegTemplate("bm_time_to_discharge", "Time To Discharge", 96, "uint32", unit="min", device_class="duration", state_class="measurement"),
    RegTemplate("bm_hours_in_float", "Hours In Float", 98, "uint32", scale=0.1, precision=1, unit="h", device_class="duration", state_class="measurement"),
    RegTemplate("bm_charge_cycles", "Number of Charge Cycles", 110, "uint16", state_class="total_increasing"),
]
