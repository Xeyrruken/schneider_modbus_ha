# Schneider Conext / Insight Home — Home Assistant integration

A custom integration that reads a Schneider Electric Conext gateway (Insight Home)
over Modbus TCP and turns your inverter, charge controllers and other Conext
devices into native, UI-configured Home Assistant entities.

Replaces a hand-maintained `modbus:` + `template:` YAML setup.

> **Alpha software.** It works on the author's own system (gateway, XW+, two
> MPPT 60s, SCP), but other setups are less tested. Please open an issue if
> something reads wrong.

## Features

- **Finds the gateway for you**: scans the local network and confirms each
  candidate with a Modbus signature read. You can also enter the IP manually.
- **Auto-detects connected devices** at setup by scanning each Conext device
  type's slave-ID range. Reads each device's **name** and **serial**, so a
  second MPPT, an SCP, etc. are found on their own.
- **You choose what to create**: setup lists every detected device (name, slave
  ID and type) to select from, lets you give a custom name, and lets you **add a
  device** that wasn't found. Entities are created only for your selection.
  Re-scan or re-select any time via the integration's **Reconfigure** option.
- **Two polling speeds**: a small group of "live" sensors (e.g. power) refreshes
  every couple of seconds, everything else on a slower interval. Only enabled
  entities are polled.
- **Efficient reads**: neighbouring registers are batched into block reads, with
  an automatic fallback when the gateway rejects a block.
- Native enum sensors for inverter status, charger mode, device state, fault /
  warning flags.
- One HA device per unit (Conext Gateway, XW Inverter, MPPT 60 #1/#2, …), linked
  under the gateway.
- Supported device types: **Gateway, XW, MPPT, SCP, Conext SW, Battery
  Monitor**, each with a curated set of the useful sensors from its Modbus map.

## Requirements

- **Home Assistant 2026.9.0 or newer.** The integration uses Home Assistant's
  built-in shared Modbus connection, added in 2026.9. Older versions can use
  release v0.0.3-alpha.
- A Conext gateway (Insight Home / Conext Gateway) with **Modbus TCP enabled**,
  reachable from Home Assistant (default port **503**).
- A fixed IP for the gateway (a DHCP reservation in your router) is
  recommended. If its address changes, use **Reconfigure** to point the
  integration at the new one.

## Install

Pick the method that matches your Home Assistant version (**Settings →
About**):

| Home Assistant version | How to install |
| --- | --- |
| **2026.11 or newer** | [Marketplace](#marketplace-home-assistant-202611-and-newer) (built in) |
| **2026.9 – 2026.10** | [HACS](#hacs-home-assistant-20269--202610) |
| Any supported version | [Manual](#manual) |

This integration isn't in the default catalog, so with either the Marketplace
or HACS you first add it as a **custom repository**. You only need to do that
once; after that it updates like any other integration.

### Marketplace (Home Assistant 2026.11 and newer)

Starting with Home Assistant 2026.11, HACS is built into Home Assistant as the
**Marketplace**. There's nothing extra to install. If you used HACS before,
your installed integrations and custom repositories were moved over
automatically when you updated.

1. Go to **Settings → Marketplace** (administrators only).
2. In the upper-right corner, select **Add from link**.
3. Under **GitHub link**, enter `Xeyrruken/schneider_modbus_ha` (or the full
   URL `https://github.com/Xeyrruken/schneider_modbus_ha`), then select
   **Add**. If you're asked for a **Type**, choose the integration type and
   select **Add** again.
   - Adding a custom repository needs a **GitHub connection**. If you haven't
     connected one yet, the Marketplace asks you to sign in with a short code
     the first time.
4. Open **Schneider Conext / Insight Home** in the Marketplace, select
   **Install**, check the version, and select **Install** again.
5. If Home Assistant can load it straight away, the setup page opens. If not,
   a repair under **Settings → System → Repairs** offers to restart Home
   Assistant for you.
6. Continue with [Set up](#set-up) below.

**Alpha / pre-release versions.** The Marketplace only offers stable releases
by default. To get pre-releases of this integration (versions ending in
`-alpha`), go to **Settings → Devices & services → Marketplace**, open the
**Schneider Conext / Insight Home** device page, enable the **Pre-release**
entity (it's disabled by default), and then turn its switch on.

**Updates** appear under **Settings → Updates**, next to Home Assistant's own
updates. Custom repositories are checked about every 48 hours. Installing an
update needs a restart, and a repair reminds you.

### HACS (Home Assistant 2026.9 – 2026.10)

Still on 2026.9 or 2026.10? Keep using [HACS](https://hacs.xyz/docs/use/).
(HACS can't be installed on 2026.11 or newer; use the Marketplace there.)

1. Make sure [HACS](https://hacs.xyz/docs/use/) is installed.
2. In Home Assistant, open **HACS** from the sidebar.
3. Click the **⋮** menu (top right) → **Custom repositories**.
4. Fill in:
   - **Repository:** `https://github.com/Xeyrruken/schneider_modbus_ha`
   - **Type:** *Integration*

   Then click **Add** and close the dialog.
5. Search HACS for **Schneider Conext / Insight Home** and open it.
6. Click **Download**. If only alpha (pre-release) versions are available, turn
   on **Show beta versions** in the download dialog and pick the newest one.
   Then click **Download**.
7. **Restart Home Assistant** (**Settings → System → ⋮ → Restart Home
   Assistant**).
8. Continue with [Set up](#set-up) below.

HACS will notify you about new versions like any other integration. Updating
is **Update** in HACS followed by a restart.

### Manual

Download `schneider_modbus_ha.zip` from the
[latest release](https://github.com/Xeyrruken/schneider_modbus_ha/releases),
unzip it into `config/custom_components/`, and restart Home Assistant.

## Set up

**Settings → Devices & Services → Add Integration → Schneider Conext / Insight Home.**

- **Scan my network**: probes local subnets for a gateway. Optionally narrow
  it with a CIDR like `192.168.1.0/24`.
- **Enter the IP manually**: if you already know the address.

Then pick the devices you want from the list that's found.

## Options (gear icon)

| Option | Notes |
| --- | --- |
| Main polling interval | Seconds between reads of most sensors (default 30). |
| Live polling interval | Seconds between reads of the live sensors (default 2). Polling faster than about once a second doesn't give fresher readings. If other systems also read your gateway, keep the live list short. |
| Live sensors | Which sensors belong to the live group, picked per device. The screen shows how many live sensors you have and roughly how many gateway reads per second that takes. |

## Notes

- Register definitions live as per-device-type templates in `registers.py`;
  `devices.py` maps Conext slave-ID ranges to those templates.
- Found a sensor with a wrong value or scale? Please open an
  [issue](https://github.com/Xeyrruken/schneider_modbus_ha/issues) with the
  device type, the sensor and what you expected.

## License and disclaimer

[MIT](LICENSE). Provided as is, with no warranty.

This is an independent community project. It is not affiliated with, endorsed
by or supported by Schneider Electric. "Schneider Electric", "Conext" and
"Insight" are trademarks of their respective owners.
