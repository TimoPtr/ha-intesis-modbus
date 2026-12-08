# Copyright (c) 2026 Timothy (TimoPtr)
"""Tests for Intesis Modbus gateways of brands other than MHI."""

import json
from pathlib import Path
from typing import Any

from _pytest.mark import ParameterSet
from intesis_gw_modbus import FanSpeed, VanePosition
import pytest

from custom_components.intesis_modbus.const import (
    CONF_MODEL,
    CONF_TEMPERATURE_FORMAT,
)
from homeassistant.components.climate import (
    ATTR_FAN_MODE,
    ATTR_FAN_MODES,
    ATTR_MAX_TEMP,
    ATTR_MIN_TEMP,
    ATTR_SWING_MODE,
    ATTR_SWING_MODES,
    FAN_AUTO,
    FAN_HIGH,
    FAN_LOW,
    FAN_MEDIUM,
    HVACMode,
)
from homeassistant.core import HomeAssistant

from . import DAIKIN_REGISTERS, HITACHI_REGISTERS, MOCK_ENTRY_DATA, brand_registers

DAIKIN_ENTRY_DATA = {
    **MOCK_ENTRY_DATA,
    CONF_MODEL: "INMBSDAI001R000",
    CONF_TEMPERATURE_FORMAT: "celsius",
}
HITACHI_ENTRY_DATA = {**MOCK_ENTRY_DATA, CONF_MODEL: "INMBSHIT001R000"}

STRINGS = Path(__file__).parent.parent / "custom_components/intesis_modbus/strings.json"


def _positions(count: int) -> list[str]:
    return [f"position_{position}" for position in range(1, count + 1)]


def _climate_param(
    model: str,
    registers: dict[int, int],
    fan_modes: list[str],
    swing_modes: list[str],
    limits: tuple[float, float],
    **entry_data: Any,
) -> ParameterSet:
    """A gateway of a model and what its climate entity must offer."""
    return pytest.param(
        {**MOCK_ENTRY_DATA, CONF_MODEL: model, **entry_data},
        brand_registers(model) | registers,
        fan_modes,
        swing_modes,
        limits,
        id=model,
    )


@pytest.mark.parametrize(
    ("entry_data", "gateway_registers", "fan_modes", "swing_modes", "limits"),
    [
        pytest.param(
            DAIKIN_ENTRY_DATA,
            DAIKIN_REGISTERS,
            ["auto", "low", "medium", "high"],
            [*_positions(5), "swing"],
            (16, 31),
            id="INMBSDAI001R000",
        ),
        pytest.param(
            HITACHI_ENTRY_DATA,
            HITACHI_REGISTERS,
            ["auto", "low", "medium", "high", "powerful"],
            [*_positions(7), "swing"],
            (17, 32),
            id="INMBSHIT001R000",
        ),
        _climate_param(
            "INMBSPAN001R000",
            {2: 3, 3: 0},
            ["auto", "low", "medium", "high"],
            ["auto", *_positions(5), "swing"],
            (16, 30),
        ),
        _climate_param(
            "INMBSTOS001R000",
            {2: 3, 3: 7},
            ["auto", "low", "medium", "high"],
            [*_positions(7), "swing"],
            (16, 32),
        ),
        _climate_param(
            "INMBSSAM001R000",
            {2: 3, 3: 0},
            ["auto", "low", "medium", "high"],
            ["auto", "swing"],
            (18, 30),
        ),
        _climate_param(
            "INMBSHIS001R000",
            {2: 4, 3: 7},
            ["auto", "low", "medium", "high", "powerful"],
            [*_positions(7), "swing"],
            (16, 30),
        ),
        _climate_param(
            "INMBSMIT001I000",
            {2: 3, 3: 0},
            ["auto", "low", "medium_1", "medium_2", "high"],
            ["auto", *_positions(5), "swing"],
            (16, 32),
        ),
        _climate_param(
            "INMBSLGE001R000",
            {2: 7, 3: 11},
            ["auto", *(f"speed_{speed}" for speed in range(1, 8))],
            ["no_swing", *_positions(4), "swing", "swirl"],
            (16, 30),
        ),
    ],
)
@pytest.mark.usefixtures("init_integration")
async def test_climate_offers_what_the_brand_has(
    hass: HomeAssistant,
    entry_data: dict[str, Any],
    gateway_registers: dict[int, int],
    fan_modes: list[str],
    swing_modes: list[str],
    limits: tuple[float, float],
) -> None:
    """The fan speeds, vane positions and setpoint range are the brand's own."""
    model = entry_data[CONF_MODEL].lower()
    state = hass.states.get(f"climate.{model}_air_conditioner")
    assert state is not None
    assert state.state in (HVACMode.HEAT, HVACMode.COOL)
    assert state.attributes[ATTR_FAN_MODES] == fan_modes
    assert state.attributes[ATTR_FAN_MODE] == fan_modes[gateway_registers[2]]
    assert state.attributes[ATTR_SWING_MODES] == swing_modes
    assert state.attributes[ATTR_SWING_MODE] in swing_modes
    assert (state.attributes[ATTR_MIN_TEMP], state.attributes[ATTR_MAX_TEMP]) == limits


def test_every_mode_a_gateway_can_report_has_a_name() -> None:
    """A fan speed or vane position without a translation would show its key."""
    attributes = json.loads(STRINGS.read_text())["entity"]["climate"][
        "air_conditioner"
    ]["state_attributes"]
    built_in = {FAN_AUTO, FAN_LOW, FAN_MEDIUM, FAN_HIGH}
    assert set(attributes["fan_mode"]["state"]) == set(FanSpeed) - built_in
    assert set(attributes["swing_mode"]["state"]) == set(VanePosition)
