"""Fault and warning codes behind each device's bitmap registers.

Each bitmap register sets one bit per active fault or warning. The codes and
descriptions come from the "Data Point Enumerations" sections of Schneider's
Modbus 503 specifications (one block per device type below).
"""

from __future__ import annotations

# (register address, {bit: "code: description"})
Bitmap = tuple[int, dict[int, str]]

# XW (990-6268B)
XW_FAULTS: tuple[Bitmap, ...] = (
    (66, {  # Fault Bitmap 0
        0: "F1: AC Output Undervoltage Shutdown",
        1: "F2: AC Output Overvoltage Shutdown",
        2: "F17: AC BackFeed Fault (AC1 L1)",
        3: "F18: AC BackFeed Fault (AC1 L2)",
        4: "F19: AC BackFeed Fault (AC2 L1)",
        5: "F20: AC Backfeed Fault (AC2 L2)",
        6: "F21: AC Backfeed Fault (L1L2 Weld)",
        7: "F22: AC Backfeed Fault( Line 1 Weld)",
        8: "F23: Anti-Islanding Fault (Over Freq)",
        9: "F24: Anti-Islanding Fault (Under Freq)",
        10: "F25: Anti-Islanding (Over Freq)",
        11: "F26: Anti-Islanding (Under Freq)",
        12: "F27: Anti-Islanding (Over Voltage Line 1)",
        13: "F28: Anti-Islanding (Over Voltage Line 2)",
        14: "F29: Anti-Islanding (Over Voltage)",
        15: "F30: Anti-Islanding (Over voltage L1L2)",
    }),
    (67, {  # Fault Bitmap 1
        0: "F31: Anti-Islanding (Over Voltage L1 Slow)",
        1: "F32: Anti-Islanding (Over Voltage L2 Slow)",
        2: "F33: Anti-Islanding (Over Voltage L1L2 Slow)",
        3: "F34: Anti-Islanding (Under Voltage L1 Slow)",
        4: "F35: Anti-Islanding (Under Voltage L2 Slow)",
        5: "F36: Anti-Islanding (Under Voltage L1L2 Slow)",
        6: "F37: Anti-Islanding (Under Voltage L1 Fast)",
        7: "F38: Anti-Islanding (Under Voltage L2 Fast)",
        8: "F39: Anti-Islanding (Under Voltage)",
        9: "F40: Anti-Islanding (Under Voltage L1L2 Fast)",
        10: "F41: APS Under Voltage",
        11: "F42: APS Over Voltage",
        12: "F44: Battery Over Temperature",
        13: "F45: Capacitor Over Temperature",
        14: "F46: Controller Error",
        15: "F47: DC Under Voltage Immediate",
    }),
    (68, {  # Fault Bitmap 2
        0: "F48: DC Under-Voltage Shutdown",
        1: "F49: DC Over-Voltage Shutdown",
        2: "F51: EEPROM Error",
        3: "F52: EEPROM Error (Cal Fail)",
        4: "F53: EEPROM Error (Config Fail)",
        5: "F54: EEPROM Error (Default Fail)",
        6: "F55: EEPROM Error (Log Fail)",
        7: "F56: EEPROM Error (Strings Fail)",
        8: "F57: FET1 Over-Temperature Shutdown",
        9: "F58: FET2 Over-Temperature Shutdown",
        10: "F59: Configuration Copy Error",
        11: "F60: Invalid Fault",
        12: "F61: Invalid Warning",
        13: "F62: Invalid Interrupt",
        14: "F63: AC Overload (Primary)",
        15: "F64: AC Overload (Secondary 1s)",
    }),
    (69, {  # Fault Bitmap 3
        0: "F65: AC Overload (2s)",
        1: "F66: System Configuration Error",
        2: "F67: Watchdog Reset",
        3: "F68: Transformer Over-Temperature",
        4: "F69: Synchronization Signal Fault",
        5: "F70: Three Phase Configuration Fault",
        6: "F90: External BMS Disconnected",
        7: "F71: Battery Discharge Over Current",
        8: "F72: External Contactor Malfunction",
        9: "F73: Battery Charge Over Current",
        10: "F74: Battery Under Voltage",
        11: "F75: Battery Over Voltage",
        12: "F91: SOC Level Lost",
        13: "F92: Gateway Comms Lost",
        14: "F93: SunSpec Controller Comms Lost",
    }),
)

# MPPT 60 (990-6269A)
MPPT_FAULTS: tuple[Bitmap, ...] = (
    (70, {  # Fault Bitmap 0
        0: "F2: Capacitor Over-Temperature",
        1: "F4: Battery Over-Temperature",
        2: "F5: Ambient Over-Temperature",
        3: "F9: DC Over-Voltage",
        4: "F10: Output Under-Voltage Immediate",
        5: "F11: Output Under-Voltage",
        6: "F26: Auxiliary Power Supply",
        7: "F30: Battery Under-Temperature",
        8: "F54: Auxiliary Power Supply",
        9: "F55: Heatsink Over-Temperature",
        10: "F56: Ground Fault",
        11: "F69: Configuration Fault",
        12: "F70: DC Over-Voltage",
        13: "F71: DC Over-current",
        14: "F72: SPS Overload",
        15: "F73: Slow Output Over-Current",
    }),
    (71, {  # Fault Bitmap 1
        0: "F74: Input Over-Voltage",
        1: "F75: Fan Over-Voltage",
        2: "F76: Fan Over-Current",
        3: "F77: Input Over-Current",
        4: "F78: Output Over-Current",
        5: "F79: Fan Over-Current",
        6: "F80: Fan Under-Voltage",
        7: "F81: Fan Under-Current",
        8: "F82: Network Power Supply Failure",
        9: "F90: External BMS Disconnected",
    }),
)

# SCP (990-6272A)
SCP_FAULTS: tuple[Bitmap, ...] = (
    (68, {  # Fault Bitmap 0
        0: "F250: System clock not set",
        1: "F251: A device is lost",
        2: "F252: New device detected",
        3: "F500: Internal failure",
        4: "F501: Memory failure",
        5: "F503: Internal reset",
        6: "F504: Lost network connection",
        7: "F505: Internal failure",
    }),
)

# Conext SW (990-6267A)
SW_FAULTS: tuple[Bitmap, ...] = (
    (71, {  # Fault Bitmap 0
        0: "F01: AC Output Under-Voltage",
        1: "F02: AC Output Over-Voltage",
        2: "F17: AC Backfeed (L1)",
        3: "F18: AC Backfeed (L2)",
        4: "F44: Battery Over-Temperature",
        5: "F46: Reserved",
        6: "F47: DC Under-Voltage (Immediate)",
        7: "F48: DC Under Voltage",
        8: "F49: DC Over-Voltage",
        9: "F52: EEPROM Error (Cal Fail)",
        10: "F53: EEPROM Error (Config Fail)",
        11: "F54: Reserved",
        12: "F55: EEPROM Error (Log Fail)",
        13: "F56: EEPROM Error (Strings Fail)",
        14: "F57: FET1 Over-Temperature",
        15: "F58: FET2 Over-Temperature",
    }),
    (72, {  # Fault Bitmap 1
        0: "F59: Reserved",
        1: "F60: Reserved",
        2: "F61: Reserved",
        3: "F62: Reserved",
        4: "F63: Power Board Temperature Unreadable",
        5: "F64: AC Overload",
        6: "F67: Reserved",
        7: "F68: Transformer Over-Temperature",
        8: "F69: Reserved",
        9: "F70: Unique Device Number Needed",
        10: "F71: Too Many Masters",
        11: "F72: Check AC Associations",
        12: "F73: Transformer Temperature Unreadable",
        13: "F74: Other Unit Invert Fault",
        14: "F75: Master Inverter Lost",
        15: "F76: No Masters",
    }),
    (73, {  # Fault Bitmap 2
        0: "F77: Reserved",
        1: "F79: Battery Sensor Short",
        2: "F85: Power Board Over-Temperature",
        3: "F86: Dead Battery Detected",
        4: "F87: Multi-Unit Frequency Error",
        5: "F88: MPPT Ground Fault",
        6: "F90: External BMS Disconnected",
        7: "F93: Wrong Battery Temperature Sensor",
        8: "F65: AC Overload",
        9: "F89: Battery Discharge Over Current",
    }),
)

# XW (990-6268B)
XW_WARNINGS: tuple[Bitmap, ...] = (
    (70, {  # Warning Bitmap 0
        0: "W44: Battery Over Temperature",
        1: "W45: Capacitor Over Temperature",
        2: "W48: DC Under Voltage",
        3: "W49: DC Over Voltage",
        4: "W57: FET1 Over Temperature",
        5: "W58: FET2 Over Temperature",
        6: "W63: AC Overload",
        7: "W64: AC Overload",
        8: "W68: Transformer Over Temperature",
        9: "W70: Check Phase Configuration",
        10: "W94: Remote Power Off",
        11: "W95: Equalize Abort",
        12: "W96: Cannot Equalize",
        13: "W97: Battery Temperature Sensor Failure",
        14: "W500: Lost Network Connection",
        15: "W501: Non Volatile Memory Warning",
    }),
    (194, {  # Warning Bitmap 1
        0: "W91: SOC Level Lost",
        1: "W92: Gateway Comms Lost",
        2: "W93: SunSpec Controller Comms Lost",
    }),
)

# MPPT 60 (990-6269A)
MPPT_WARNINGS: tuple[Bitmap, ...] = (
    (72, {  # Warning Bitmap 0
        0: "W11: DC Input Over Voltage Warning",
    }),
)

# SCP (990-6272A)
SCP_WARNINGS: tuple[Bitmap, ...] = (
    (69, {  # Warning Bitmap 0
        0: "W250: The value failed to change",
        1: "W251: User confirm prompt: Equalization process",
        2: "W252: User confirm prompt: Restore default settings",
        3: "W254: The value failed to change",
        4: "W255: System clock not set",
        5: "W256: A device is lost",
        6: "W257: New device detected",
        7: "W258: Device instance is duplicated",
        8: "W298: Caution: changing frequency can damage loads",
        9: "W501: SCP has fixed a memory problem - restored defaults",
    }),
)

# Conext SW (990-6267A)
SW_WARNINGS: tuple[Bitmap, ...] = (
    (74, {  # Warning Bitmap 0
        0: "W48: DC Under Voltage",
        1: "W69: AGS Not Connected",
        2: "W92: Three Phase AC Connected",
        3: "W93: Wrong Battery Temperature Sensor",
        4: "W99: Auto Clear Enable",
    }),
)

# Key suffix under which the coordinator stores the full list of active codes.
ACTIVE_CODES_SUFFIX = "@codes"

# Home Assistant caps a sensor state at 255 characters.
_MAX_STATE = 255


def active_codes(bitmaps: tuple[Bitmap, ...], words: list[int]) -> list[str]:
    """Return "code: description" for every set bit, in register/bit order."""
    codes = []
    for (address, table), word in zip(bitmaps, words):
        for bit in range(16):
            if word & (1 << bit):
                codes.append(table.get(bit, f"Unknown (register {address} bit {bit})"))
    return codes


def codes_state(codes: list[str]) -> str:
    """Sensor state: "None", the one active code in full, or the codes only."""
    if not codes:
        return "None"
    if len(codes) == 1:
        return codes[0][:_MAX_STATE]
    state = ", ".join(code.split(":", 1)[0] for code in codes)
    return state if len(state) <= _MAX_STATE else state[: _MAX_STATE - 1] + "…"
