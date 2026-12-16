# Intesis Modbus for Home Assistant (test builds)

> [!WARNING]
> Use the official **Intesis Modbus** integration that ships with Home Assistant unless you want to test changes before they are released. It is the supported version, it updates with Home Assistant, and it is documented at
> <https://www.home-assistant.io/integrations/intesis_modbus>.

[![Open your Home Assistant instance and open a repository inside the Home Assistant Community Store.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?category=integration&repository=ha-intesis-modbus&owner=timoptr)

This repository is a mirror of the `intesis_modbus` integration in Home Assistant core, packaged as a custom integration. It exists to try out changes on real gateways before they are proposed for core: support for a new gateway, a new entity, a fix. Once a change is part of a Home Assistant release, there is no reason left to run it from here.

Because it has the same domain as the official integration, installing it replaces the official one on your system. Your gateways and entities carry over in both directions.

## What is being tested

| Change | Status |
| --- | --- |
| Gateways for Daikin (INMBSDAI001R000), Hisense (INMBSHIS001R000), Hitachi (INMBSHIT001R000), LG (INMBSLGE001R000), Mitsubishi Electric (INMBSMIT001I000), Panasonic (INMBSPAN001R000), Samsung (INMBSSAM001R000) and Toshiba (INMBSTOS001R000) | In this repository. Merged into Home Assistant core, not released yet. Not tested on real hardware so far |

Everything else is identical to the integration in Home Assistant core. Setup, the list of entities, troubleshooting and known limitations are described in the [official documentation](https://www.home-assistant.io/integrations/intesis_modbus).

Version 0.1.0 of this repository was a preview from before the integration was in Home Assistant, and supported multi-unit gateways (INMBSMHI048O000, INMBSMHI128O000). The official integration does not support them yet, so later versions of this repository do not either.

## Installation

### HACS

Click the badge above to open your Home Assistant instance with this repository pre-filled, or add it manually:

1. Open HACS in Home Assistant
2. Click the three dots menu (top right) > **Custom repositories**
3. Add this repository URL with category **Integration**
4. Search for "Intesis Modbus" and install
5. Restart Home Assistant

### Manual

Copy the `custom_components/intesis_modbus` folder into your Home Assistant `config/custom_components/` directory and restart.

## Going back to the official integration

1. Uninstall this integration from HACS. Do not delete its entries under **Settings > Devices & Services**.
2. Restart Home Assistant.

The official integration takes over the existing gateways and entities.

## Reporting a problem

If the problem also happens with the official integration, report it to [Home Assistant](https://github.com/home-assistant/core/issues). Report it [here](https://github.com/TimoPtr/ha-intesis-modbus/issues) only when it concerns a change that is being tested in this repository.

## Disclaimer

This is an independent, community project. It is not affiliated with, endorsed by or supported by HMS Networks, Intesis or any air-conditioner manufacturer; Intesis and the gateway part numbers are their trademarks and are used only to identify the hardware. The register maps come from the public user manuals.

This integration was built with the help of [Claude](https://claude.ai) (Anthropic).

## Development

```bash
python3.15 -m venv .venv && .venv/bin/pip install ".[test]"
.venv/bin/pytest          # 100 % coverage is enforced
.venv/bin/mypy custom_components/intesis_modbus/
.venv/bin/ruff check . && .venv/bin/ruff format --check .
```

Tests run on `pytest-homeassistant`, Home Assistant's own test harness, against the mock Modbus backend of `modbus-connection`; no hardware is needed.
