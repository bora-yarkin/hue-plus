# SPDX-License-Identifier: GPL-3.0-or-later
"""Hue Plus's own lights: they take over the Hue integration's, do what those do, and give them back.

The bridge here is a real aiohue bridge object filled with a sanitized copy of what a real Hue Bridge Pro reported (five
lights, one of them a gradient light, a room and its grouped light)."""

from __future__ import annotations

import json
import logging
from pathlib import Path
from unittest.mock import patch

import pytest
import voluptuous as vol
from aiohue.v2 import HueBridgeV2
from aiohue.v2.models.feature import EffectStatus
from aiohue.v2.scene_activity import SceneActivityTracker
from homeassistant.config_entries import ConfigEntryState
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ServiceValidationError
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import entity_registry as er
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.hue_plus.const import CONF_HUE_ENTRY, CONF_MODULES, DOMAIN
from custom_components.hue_plus.lights import adopt

DATA = json.loads((Path(__file__).parent / "fixtures" / "home.json").read_text())
BRIDGE_ID = "0000000000000000"


class CoreBridge:
    """What the Hue integration keeps as ``runtime_data``: the aiohue bridge, and the call wrapper lights use."""

    def __init__(self, api: HueBridgeV2, entry: MockConfigEntry) -> None:
        self.api = api
        self.config_entry = entry
        self.logger = logging.getLogger("test.hue")
        self.writes: list[tuple[str, str, dict]] = []
        self.api_version = 2
        self.scene_activity_tracker = SceneActivityTracker(api.scenes)

    async def async_request_call(self, task, *args, **kwargs):
        return await task(*args, **kwargs)

    async def async_reset(self) -> bool:
        return True


@pytest.fixture(autouse=True)
def _custom_integrations(enable_custom_integrations):
    yield


async def build_bridge(hue_entry: MockConfigEntry) -> CoreBridge:
    api = HueBridgeV2("192.0.2.1", "key")
    writes: list = []

    async def request(method: str, path: str, **kwargs):
        """Reads answer from the real data; writes are recorded."""
        if method == "get":
            kind, _, rid = path.removeprefix("clip/v2/resource/").partition("/")
            return [r for r in DATA if r["type"] == kind and rid in ("", r["id"])]
        writes.append((method, path, kwargs.get("json")))
        return []

    api.request = request  # nothing goes to a network
    for controller in (api.config, api.devices, api.lights, api.groups, api.sensors, api.scenes):
        await controller.initialize(DATA)
    core = CoreBridge(api, hue_entry)
    core.writes = writes
    return core


@pytest.fixture
async def home(hass: HomeAssistant):
    """A Hue integration entry that is loaded, with its light entities in the registry as the Hue integration makes them."""
    hue_entry = MockConfigEntry(
        domain="hue", unique_id=BRIDGE_ID, title="Hue Bridge Pro", data={"host": "192.0.2.1", "api_key": "k", "api_version": 2}
    )
    hue_entry.add_to_hass(hass)
    hue_entry.runtime_data = await build_bridge(hue_entry)
    hue_entry.mock_state(hass, ConfigEntryState.LOADED)
    registry = er.async_get(hass)
    for light in hue_entry.runtime_data.api.lights:
        registry.async_get_or_create(
            "light", "hue", light.id, config_entry=hue_entry, suggested_object_id=light.metadata.name.lower().replace(" ", "_")
        )
    for group in hue_entry.runtime_data.api.groups.grouped_light.items:
        if group.owner.rtype.value == "room":
            registry.async_get_or_create("light", "hue", group.id, config_entry=hue_entry, suggested_object_id="room_1")
    return hue_entry


async def plus(hass: HomeAssistant, hue_entry: MockConfigEntry, modules: list[str]) -> MockConfigEntry:
    entry = MockConfigEntry(
        domain=DOMAIN, version=3, unique_id=BRIDGE_ID, data={CONF_HUE_ENTRY: hue_entry.entry_id}, options={CONF_MODULES: modules}
    )
    entry.add_to_hass(hass)
    with patch("homeassistant.components.hue.async_setup_entry", return_value=True):
        assert await hass.config_entries.async_setup(entry.entry_id)
        await hass.async_block_till_done()
    return entry


def light_ids(home) -> dict[str, bool]:
    return {
        light.id: "gradient" in {k for k in vars(light) if getattr(light, k)} or light.gradient is not None
        for light in home.runtime_data.api.lights
    }


async def test_the_hue_lights_are_hidden_and_renamed_and_hue_plus_takes_their_names(hass, home):
    registry = er.async_get(hass)
    before = {e.unique_id: e.entity_id for e in registry.entities.values() if e.platform == "hue" and e.domain == "light"}
    assert len(before) == 6 and all(not eid.endswith("_hue") for eid in before.values())
    await plus(hass, home, ["lights"])
    for unique_id, entity_id in before.items():
        hidden = registry.async_get(f"{entity_id}_hue")
        assert hidden is not None and hidden.unique_id == unique_id and hidden.hidden_by is er.RegistryEntryHider.INTEGRATION
        ours = registry.async_get(entity_id)
        assert ours is not None and ours.platform == DOMAIN and ours.unique_id == unique_id, entity_id


async def test_our_light_has_what_the_hue_light_has_and_the_hue_light_id(hass, home):
    await plus(hass, home, ["lights"])
    registry = er.async_get(hass)
    api = home.runtime_data.api
    for light in api.lights:
        state = hass.states.get(registry.async_get_entity_id("light", DOMAIN, light.id))
        assert state is not None and state.state in ("on", "off") and state.attributes["hue_light_id"] == light.id
        expected = len(light.effects.status_values) - 1 if light.effects else 0
        if expected > 0:
            assert "off" in state.attributes["effect_list"] and len(state.attributes["effect_list"]) >= expected
        assert ("brightness" in state.attributes or state.state == "off") or light.dimming is None


async def test_turning_a_light_on_with_an_effect_and_a_transition_reaches_the_bridge(hass, home):
    await plus(hass, home, ["lights"])
    registry = er.async_get(hass)
    light = next(x for x in home.runtime_data.api.lights if x.effects and x.supports_dimming)
    entity = registry.async_get_entity_id("light", DOMAIN, light.id)
    effect = next(e for e in hass.states.get(entity).attributes["effect_list"] if e != "off")
    await hass.services.async_call(
        "light", "turn_on", {"entity_id": entity, "brightness": 128, "effect": effect, "transition": 2}, blocking=True
    )
    method, path, body = home.runtime_data.writes[-1]
    assert (method, path) == ("put", f"clip/v2/resource/light/{light.id}")
    assert body["on"] == {"on": True} and effect in json.dumps(body), body


async def test_a_brightness_and_a_transition_reach_the_bridge_in_its_units(hass, home):
    await plus(hass, home, ["lights"])
    light = next(x for x in home.runtime_data.api.lights if x.supports_dimming)
    entity = er.async_get(hass).async_get_entity_id("light", DOMAIN, light.id)
    await hass.services.async_call("light", "turn_on", {"entity_id": entity, "brightness": 128, "transition": 2}, blocking=True)
    _method, path, body = home.runtime_data.writes[-1]
    assert (
        path.endswith(light.id) and body["dimming"]["brightness"] == pytest.approx(50.2, abs=0.1) and body["dynamics"]["duration"] == 2000
    )
    await hass.services.async_call("light", "turn_off", {"entity_id": entity}, blocking=True)
    assert home.runtime_data.writes[-1][2]["on"] == {"on": False}


async def test_a_room_gets_its_group_light_on_a_device_named_like_the_room(hass, home):
    entry = await plus(hass, home, ["lights"])
    registry = er.async_get(hass)
    group = next(g for g in home.runtime_data.api.groups.grouped_light.items if g.owner.rtype.value == "room")
    entity = registry.async_get_entity_id("light", DOMAIN, group.id)
    assert entity == "light.room_1" and hass.states.get(entity).state in ("on", "off")
    device = dr.async_get(hass).async_get_device_by_identifier((DOMAIN, group.owner.rid), entry.entry_id)
    assert device is not None and device.name == "Room 1"


async def test_a_gradient_light_names_its_zones_and_is_one_light_named_after_the_device(hass, home):
    entry = await plus(hass, home, ["lights", "zones"])
    registry = er.async_get(hass)
    gradient = next(x for x in home.runtime_data.api.lights if x.gradient is not None)
    state = hass.states.get(registry.async_get_entity_id("light", DOMAIN, gradient.id))
    device = dr.async_get(hass).async_get_device_by_identifier((DOMAIN, gradient.owner.rid), entry.entry_id)
    assert state.name == device.name  # the light itself carries the device's name, not "Zones"
    zones = state.attributes["entity_id"]
    assert len(zones) >= 2 and all(registry.async_get(z).platform == DOMAIN for z in zones)
    assert state.attributes["gradient_modes"] and state.attributes["gradient_mode"] in state.attributes["gradient_modes"]
    # on the device the light itself comes first, then its zones
    names = sorted(er.async_entries_for_device(registry, device.id), key=lambda e: (e.original_name or "", e.entity_id))
    assert names[0].entity_id == state.entity_id


async def test_removing_hue_plus_gives_the_hue_lights_back_under_their_own_names(hass, home):
    registry = er.async_get(hass)
    before = {e.unique_id: e.entity_id for e in registry.entities.values() if e.platform == "hue" and e.domain == "light"}
    entry = await plus(hass, home, ["lights"])
    with patch("homeassistant.components.hue.async_setup_entry", return_value=True):
        await hass.config_entries.async_remove(entry.entry_id)
        await hass.async_block_till_done()
    for unique_id, entity_id in before.items():
        back = registry.async_get(entity_id)
        assert back is not None and back.platform == "hue" and back.unique_id == unique_id and back.hidden_by is None, entity_id
    assert not any(e.platform == DOMAIN for e in registry.entities.values())


async def test_switching_the_lights_module_off_gives_them_back_too(hass, home):
    registry = er.async_get(hass)
    entry = await plus(hass, home, ["lights"])
    assert any(e.entity_id.endswith("_hue") for e in registry.entities.values())
    hass.config_entries.async_update_entry(entry, options={CONF_MODULES: ["zones"]})
    with patch("homeassistant.components.hue.async_setup_entry", return_value=True):
        await hass.async_block_till_done()
    assert not any(e.entity_id.endswith("_hue") for e in registry.entities.values() if e.platform == "hue")
    assert all(e.hidden_by is None for e in registry.entities.values() if e.platform == "hue" and e.domain == "light")


async def test_something_else_using_a_name_is_left_alone_when_giving_back(hass, home):
    registry = er.async_get(hass)
    await plus(hass, home, ["lights"])
    taken = next(e for e in registry.entities.values() if e.platform == DOMAIN and e.domain == "light")
    registry.async_remove(taken.entity_id)
    registry.async_get_or_create("light", "template", "mine", suggested_object_id=taken.entity_id.split(".")[1])
    assert adopt.async_release(hass, home.entry_id) == 5  # all but the one whose name something else uses now
    assert registry.async_get(taken.entity_id).platform == "template"
    assert registry.async_get(f"{taken.entity_id}_hue").hidden_by is er.RegistryEntryHider.INTEGRATION


async def test_an_entry_from_before_the_lights_module_gets_it(hass, home):
    entry = MockConfigEntry(
        domain=DOMAIN, version=1, unique_id=BRIDGE_ID, data={CONF_HUE_ENTRY: home.entry_id}, options={CONF_MODULES: ["zones"]}
    )
    entry.add_to_hass(hass)
    with patch("homeassistant.components.hue.async_setup_entry", return_value=True):
        await hass.config_entries.async_setup(entry.entry_id)
        await hass.async_block_till_done()
    assert entry.version == 5 and {"lights", "devices"} <= set(entry.options[CONF_MODULES])


# --- playing a light's own effect with a colour: what Home Control's live scenes use (decision D-25) -------------------------------


async def effect_light(hass, home):
    await plus(hass, home, ["lights"])
    light = next(x for x in home.runtime_data.api.lights if x.effects and x.supports_dimming)
    return light, er.async_get(hass).async_get_entity_id("light", DOMAIN, light.id)


async def test_an_effect_and_a_colour_reach_the_bridge_together(hass, home):
    light, entity = await effect_light(hass, home)
    await hass.services.async_call(
        DOMAIN,
        "play_effect",
        {"entity_id": entity, "effect": "underwater", "xy": [0.2, 0.3], "brightness": 128, "speed": 0.4},
        blocking=True,
    )
    method, path, body = home.runtime_data.writes[-1]
    assert (method, path) == ("put", f"clip/v2/resource/light/{light.id}")
    assert body["on"] == {"on": True} and body["dimming"] == {"brightness": 50.2}
    assert "underwater" in json.dumps(body) and "0.2" in json.dumps(body) and "0.3" in json.dumps(body) and "0.4" in json.dumps(body), body


STOP = {"effects_v2": {"action": {"effect": "no_effect"}}}


@pytest.mark.parametrize("colour", [{"hs_color": [250, 80]}, {"color_temp_kelvin": 3000}])
async def test_a_colour_or_a_white_ends_the_effect_the_light_plays(hass, home, colour):
    """The bridge keeps an effect playing when it is given only a colour: a scene would change nothing but the brightness."""
    light, entity = await effect_light(hass, home)
    light.effects_v2.status.effect = EffectStatus.OPAL
    writes = home.runtime_data.writes
    writes.clear()
    await hass.services.async_call("light", "turn_on", {"entity_id": entity, "brightness": 128, **colour}, blocking=True)
    assert [path for _method, path, _body in writes] == [f"clip/v2/resource/light/{light.id}"] * 2
    assert writes[0][2] == STOP
    assert ("color" in writes[1][2]) or ("color_temperature" in writes[1][2])


async def test_a_brightness_leaves_the_effect_and_a_colour_with_none_playing_is_one_write(hass, home):
    light, entity = await effect_light(hass, home)
    writes = home.runtime_data.writes
    writes.clear()
    await hass.services.async_call("light", "turn_on", {"entity_id": entity, "hs_color": [250, 80]}, blocking=True)
    assert len(writes) == 1 and "effects_v2" not in writes[0][2]
    light.effects_v2.status.effect = EffectStatus.OPAL
    await hass.services.async_call("light", "turn_on", {"entity_id": entity, "brightness": 128}, blocking=True)
    assert len(writes) == 2 and "effects_v2" not in writes[1][2]


@pytest.mark.parametrize(
    "bad",
    [{"effect": "disco"}, {"xy": [2, 0.3]}, {"xy": [0.3]}, {"brightness": 0}, {"brightness": 300}, {"speed": 1.5}, {"speed": -0.1}],
)
async def test_an_effect_that_does_not_exist_or_a_value_out_of_range_reaches_nothing(hass, home, bad):
    _light, entity = await effect_light(hass, home)
    before = len(home.runtime_data.writes)
    data = {"entity_id": entity, "effect": "candle", "xy": [0.4, 0.4], "brightness": 100, "speed": 0.5, **bad}
    with pytest.raises((vol.Invalid, ServiceValidationError)):
        await hass.services.async_call(DOMAIN, "play_effect", data, blocking=True)
    assert len(home.runtime_data.writes) == before


@pytest.mark.parametrize("missing", ["effect", "xy", "brightness", "speed"])
async def test_a_field_left_out_is_refused_before_anything_is_written(hass, home, missing):
    _light, entity = await effect_light(hass, home)
    before = len(home.runtime_data.writes)
    data = {"entity_id": entity, "effect": "candle", "xy": [0.4, 0.4], "brightness": 100, "speed": 0.5}
    del data[missing]
    with pytest.raises(vol.Invalid):
        await hass.services.async_call(DOMAIN, "play_effect", data, blocking=True)
    assert len(home.runtime_data.writes) == before


async def test_a_zone_light_has_the_unique_id_a_consumer_cuts_to_get_its_light(hass, home):
    """A light's zone is `<light id>_zone_<n>`: Home Control cuts `_zone_[0-9]+$` to get the light it belongs to (docs/integrating.md)."""
    import re

    await plus(hass, home, ["lights", "zones"])
    registry = er.async_get(hass)
    declared = "_zone_[0-9]+$"
    zones = [e for e in registry.entities.values() if e.platform == DOMAIN and e.domain == "light" and "_zone_" in e.unique_id]
    assert zones, "the gradient light of the fixture has zones"
    ids = {light.id for light in home.runtime_data.api.lights}
    assert all(re.sub(declared, "", z.unique_id) in ids for z in zones)


async def test_a_gradient_light_read_again_unchanged_writes_no_new_state(hass, home):
    """The zones are read from the bridge every few seconds; a read that finds nothing new must not
    record a state (it filled the recorder with a row every 10 s per gradient light)."""
    entry = await plus(hass, home, ["lights", "zones"])
    registry = er.async_get(hass)
    gradient = next(x for x in home.runtime_data.api.lights if x.gradient is not None)
    entity = registry.async_get_entity_id("light", DOMAIN, gradient.id)
    manager = entry.runtime_data.zones[gradient.id]
    changes: list = []
    hass.bus.async_listen("state_changed", lambda event: changes.append(event) if event.data["entity_id"] == entity else None)
    told: list = []
    manager.add_listener(lambda: told.append(1))

    await manager.async_refresh(check_reachable=True)
    await hass.async_block_till_done()
    assert told == [] and changes == []
    assert "last_read_from_bridge" not in hass.states.get(entity).attributes

    # A change on the bridge is still shown.
    changed = next(r for r in DATA if r["id"] == gradient.id)
    other_mode = next(m for m in changed["gradient"]["mode_values"] if m != changed["gradient"]["mode"])
    changed = {**changed, "gradient": {**changed["gradient"], "mode": other_mode}}
    real = home.runtime_data.api.request

    async def request(method: str, path: str, **kwargs):
        if method == "get" and path == f"clip/v2/resource/light/{gradient.id}":
            return [changed]
        return await real(method, path, **kwargs)

    home.runtime_data.api.request = request
    await manager.async_refresh()
    await hass.async_block_till_done()
    assert len(told) == 1 and len(changes) == 1
    assert changes[0].data["new_state"].attributes["gradient_mode"] == other_mode

    # A failed read makes the light unavailable once; failing again tells no one again.
    async def failing(*_args, **_kwargs):
        raise RuntimeError("bridge unreachable")

    home.runtime_data.api.request = failing
    await manager.async_refresh()
    await manager.async_refresh()
    await hass.async_block_till_done()
    zone = registry.async_get_entity_id("light", DOMAIN, f"{gradient.id}_zone_1")
    assert len(told) == 2 and hass.states.get(zone).state == "unavailable"
