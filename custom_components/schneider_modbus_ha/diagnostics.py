"""Diagnostics download for the Schneider Conext / Insight Home integration.

Settings → Devices & services → this integration → ⋮ → Download diagnostics.
The file is meant to be attached to a public bug report, so the gateway's
address, its unique id (usually the MAC) and device serials are redacted.
"""

from __future__ import annotations

import re
from typing import Any

from homeassistant.components.diagnostics import async_redact_data
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant

from .const import CONF_DEVICE_UID, CONF_DEVICES, CONF_HOST, CONF_SCAN_CIDR, DOMAIN
from .devices import REDACTED, redact_serials

TO_REDACT = {CONF_HOST, CONF_DEVICE_UID, CONF_SCAN_CIDR, "serial"}

# The gateway's default name is "cb-<serial>"; mask it even if the serial
# itself couldn't be read.
_GATEWAY_DEFAULT_NAME = re.compile(r"^cb-.+$")


def _scrub_devices(devices: list[dict]) -> list[dict]:
    """Copy the device list with serials removed from names."""
    serials = [d.get("serial") or "" for d in devices]
    scrubbed = []
    for dev in devices:
        dev = dict(dev)
        for field in ("name", "custom_name"):
            if dev.get(field):
                dev[field] = redact_serials(dev[field], serials)
        if dev.get("type") == "gateway" and dev.get("name"):
            dev["name"] = _GATEWAY_DEFAULT_NAME.sub(f"cb-{REDACTED}", dev["name"])
        scrubbed.append(dev)
    return scrubbed


async def async_get_config_entry_diagnostics(
    hass: HomeAssistant, entry: ConfigEntry
) -> dict[str, Any]:
    """Return diagnostics for a config entry."""
    entry_data: dict = hass.data.get(DOMAIN, {}).get(entry.entry_id, {})

    groups = []
    for coord in entry_data.get("coordinators", []):
        sensors = {s.key: s for s in coord.sensors}
        polled = {s.key for s in coord.async_contexts()}
        groups.append(
            {
                "name": coord.name,
                "interval_seconds": coord.update_interval.total_seconds()
                if coord.update_interval
                else None,
                "last_update_success": coord.last_update_success,
                "sensors": len(sensors),
                "polled": len(polled),
                "values": {
                    key: {
                        "value": (coord.data or {}).get(key),
                        "slave": reg.slave,
                        "address": reg.address,
                        "data_type": reg.data_type,
                    }
                    for key, reg in sorted(sensors.items())
                    if key in polled
                },
            }
        )

    data = dict(entry.data)
    if isinstance(data.get(CONF_DEVICES), list):
        data[CONF_DEVICES] = _scrub_devices(data[CONF_DEVICES])

    return {
        "entry": {
            "data": async_redact_data(data, TO_REDACT),
            "options": async_redact_data(dict(entry.options), TO_REDACT),
        },
        "battery_banks": entry_data.get("battery_banks"),
        "part_numbers": entry_data.get("part_numbers"),
        "groups": groups,
    }
