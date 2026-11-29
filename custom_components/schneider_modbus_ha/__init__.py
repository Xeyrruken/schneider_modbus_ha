"""The Schneider Conext / Insight Home integration."""

from __future__ import annotations

import logging
from dataclasses import replace

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ConfigEntryNotReady
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import entity_registry as er
from modbus_connection import ModbusError

from .const import (
    CONF_DEVICE_UID,
    CONF_DEVICES,
    CONF_FAST_KEYS,
    CONF_LIVE_INTERVAL,
    CONF_SCAN_INTERVAL,
    DEFAULT_LIVE_INTERVAL,
    DEFAULT_SCAN_INTERVAL,
    DOMAIN,
)
from .coordinator import SchneiderConnection, SchneiderCoordinator
from .devices import (
    GATEWAY_INSTANCE,
    LEGACY_DEVICES,
    REMOVED_KEYS,
    RegSensor,
    battery_bank,
    build_sensors,
)
from .models import model_for_part

_LOGGER = logging.getLogger(__name__)

PLATFORMS: list[Platform] = [Platform.SENSOR]

async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Set up Schneider Insight from a config entry."""

    # Build the full sensor list from whatever devices are in the entry.
    detected: list[dict] = entry.data.get(CONF_DEVICES, LEGACY_DEVICES)
    all_sensors: list[RegSensor] = build_sensors(detected)

    # Register the gateway device up front so sub-devices can link to it by
    # registry id. HA 2026.9 removed DeviceInfo's `via_device` identifier tuple
    # in favour of `via_device_id`, which needs the parent's registry id — and
    # doing it here (before platforms load) means the id always exists.
    device_uid = entry.data[CONF_DEVICE_UID]
    gateway_device_id: str | None = None
    gw = next(
        (s for s in all_sensors if s.device_instance == GATEWAY_INSTANCE), None
    )
    if gw is not None:
        gw_device = dr.async_get(hass).async_get_or_create(
            config_entry_id=entry.entry_id,
            identifiers={(DOMAIN, f"{device_uid}_{GATEWAY_INSTANCE}")},
            manufacturer="Schneider Electric",
            name=gw.device_label,
            model=gw.device_model,
            serial_number=gw.device_serial,
        )
        gateway_device_id = gw_device.id

    # Holds one shared Modbus unit per slave from HA's modbus integration.
    connection = SchneiderConnection(hass, entry)

    # Only create sensors for the battery banks the gateway actually reports.
    # Detection runs on every start, so a newly added bank appears after a
    # restart, and entities of a bank that is gone are removed.
    banks: set[int] = set()
    if gw is not None:
        try:
            banks = await connection.detect_battery_banks(gw.slave)
        except ModbusError as err:
            raise ConfigEntryNotReady(
                f"Could not read battery banks from the gateway: {err}"
            ) from err
        _LOGGER.debug("Battery banks detected: %s", sorted(banks))
        all_sensors = [
            s for s in all_sensors
            if (bank := battery_bank(s.key)) is None or bank in banks
        ]
    _remove_stale_entities(hass, entry, device_uid, all_sensors)

    # Show each device's real model (e.g. XW Pro vs XW+) from the part number
    # it reports, instead of the generic per-type label. The gateway has none.
    parts: dict[int, str | None] = {}
    try:
        for slave in sorted(
            {s.slave for s in all_sensors if s.device_instance != GATEWAY_INSTANCE}
        ):
            parts[slave] = await connection.read_part_number(slave)
    except ModbusError as err:
        raise ConfigEntryNotReady(
            f"Could not read device part numbers from the gateway: {err}"
        ) from err
    _LOGGER.debug("Device part numbers: %s", parts)
    all_sensors = [
        replace(s, device_model=model_for_part(part), device_model_id=part)
        if (part := parts.get(s.slave))
        else s
        for s in all_sensors
    ]

    # Split into fast (live) and slow (background) groups.
    # If the user has chosen a custom set via the options flow, honour it;
    # otherwise fall back to the per-template fast=True defaults.
    stored_fast: list[str] | None = entry.options.get(CONF_FAST_KEYS)
    if stored_fast is not None:
        fast_set = set(stored_fast)
        fast_sensors = [s for s in all_sensors if s.key in fast_set]
        slow_sensors = [s for s in all_sensors if s.key not in fast_set]
    else:
        fast_sensors = [s for s in all_sensors if s.fast]
        slow_sensors = [s for s in all_sensors if not s.fast]

    # Read polling intervals from options (user can tune in the options flow).
    live_interval: int = entry.options.get(CONF_LIVE_INTERVAL, DEFAULT_LIVE_INTERVAL)
    main_interval: int = entry.options.get(CONF_SCAN_INTERVAL, DEFAULT_SCAN_INTERVAL)

    coordinators: list[SchneiderCoordinator] = []

    if fast_sensors:
        live_coord = SchneiderCoordinator(
            hass,
            connection,
            fast_sensors,
            live_interval,
            name=f"{DOMAIN}_live_{entry.entry_id}",
        )
        await live_coord.async_config_entry_first_refresh()
        coordinators.append(live_coord)

    if slow_sensors:
        main_coord = SchneiderCoordinator(
            hass,
            connection,
            slow_sensors,
            main_interval,
            name=f"{DOMAIN}_main_{entry.entry_id}",
        )
        await main_coord.async_config_entry_first_refresh()
        coordinators.append(main_coord)

    hass.data.setdefault(DOMAIN, {})[entry.entry_id] = {
        "connection": connection,
        "coordinators": coordinators,
        "gateway_device_id": gateway_device_id,
        # For the diagnostics download.
        "battery_banks": sorted(banks),
        "part_numbers": parts,
    }

    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    entry.async_on_unload(entry.add_update_listener(_async_reload_entry))
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Unload a config entry."""
    unloaded = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    if unloaded:
        entry_data: dict = hass.data[DOMAIN].pop(entry.entry_id)
        for coord in entry_data["coordinators"]:
            await coord.async_shutdown()
        await entry_data["connection"].close()
    return unloaded


def _remove_stale_entities(
    hass: HomeAssistant,
    entry: ConfigEntry,
    device_uid: str,
    sensors: list[RegSensor],
) -> None:
    """Drop registry entries for sensors that are no longer made.

    Covers battery banks that are gone and sensors removed in a later version.
    """
    registry = er.async_get(hass)
    current = {f"{device_uid}_{s.key}" for s in sensors}
    prefix = f"{device_uid}_"
    for entity in er.async_entries_for_config_entry(registry, entry.entry_id):
        unique_id = entity.unique_id
        if unique_id in current or not unique_id.startswith(prefix):
            continue
        key = unique_id[len(prefix):]
        if battery_bank(key) is not None or key in REMOVED_KEYS:
            registry.async_remove(entity.entity_id)


async def _async_reload_entry(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Reload the entry when options change."""
    await hass.config_entries.async_reload(entry.entry_id)
