# SPDX-License-Identifier: GPL-3.0-or-later
"""Gradient lights: the zones are written to the bridge as one list of points."""

import asyncio

import pytest
from homeassistant.exceptions import ServiceValidationError
from homeassistant.helpers import entity_registry as er

from custom_components.hue_plus.const import DOMAIN

from .fake_hue import LAMP, TUBE
from .helpers import call


async def test_turning_a_zone_on_with_a_colour_writes_the_whole_gradient(hass, make_entry, bridge):
    await make_entry(["zones"])
    zone = er.async_get(hass).async_get_entity_id("light", DOMAIN, f"{TUBE}_zone_1")
    await hass.services.async_call("light", "turn_on", {"entity_id": zone, "xy_color": [0.55, 0.35]}, blocking=True)
    method, path, body = bridge.writes[-1]
    assert (method, path) == ("PUT", f"clip/v2/resource/light/{TUBE}")
    points = body["gradient"]["points"]
    assert body["gradient"]["mode"] == "interpolated_palette" and len(points) >= 2
    assert points[0]["color"]["xy"] == pytest.approx({"x": 0.55, "y": 0.35}, abs=0.02)


async def test_a_zone_colour_ends_the_effect_the_light_plays_and_a_brightness_does_not(hass, make_entry, bridge):
    """The bridge keeps an effect playing over a gradient it is given."""
    tube = next(light for light in bridge.resources["light"] if light["id"] == TUBE)
    tube["effects_v2"] = {"status": {"effect": "opal"}, "action": {"effect_values": ["no_effect", "opal"]}}
    await make_entry(["zones"])
    zones = [er.async_get(hass).async_get_entity_id("light", DOMAIN, f"{TUBE}_zone_{i}") for i in (1, 2)]
    await hass.services.async_call("light", "turn_on", {"entity_id": zones[0], "brightness": 100}, blocking=True)
    assert "effects_v2" not in bridge.writes[-1][2]
    await hass.services.async_call("light", "turn_on", {"entity_id": zones[0], "xy_color": [0.55, 0.35]}, blocking=True)
    assert bridge.writes[-1][2]["effects_v2"] == {"action": {"effect": "no_effect"}} and "gradient" in bridge.writes[-1][2]
    await hass.services.async_call("light", "turn_on", {"entity_id": zones[1], "xy_color": [0.2, 0.3]}, blocking=True)
    assert "effects_v2" not in bridge.writes[-1][2], "the effect is already ended"


def _writes(bridge):
    return [body for method, path, body in bridge.writes if method == "PUT" and path.endswith(TUBE)]


async def test_zones_changed_together_are_one_write_with_every_new_colour(hass, make_entry, bridge):
    """A scene sets each zone with a call of its own; a write for each would show the light mixes of the old and the new colours."""
    await make_entry(["zones"])
    zones = [er.async_get(hass).async_get_entity_id("light", DOMAIN, f"{TUBE}_zone_{i}") for i in (1, 2, 3)]
    asked = [[0.55, 0.35], [0.2, 0.3], [0.3, 0.55]]
    before = len(_writes(bridge))
    await asyncio.gather(
        *(
            hass.services.async_call("light", "turn_on", {"entity_id": z, "xy_color": xy, "brightness": 100 + i}, blocking=True)
            for i, (z, xy) in enumerate(zip(zones, asked, strict=True))
        )
    )
    writes = _writes(bridge)[before:]
    assert len(writes) == 1
    points = [p["color"]["xy"] for p in writes[0]["gradient"]["points"]]
    for point, (x, y) in zip((points[0], points[len(points) // 2], points[-1]), asked, strict=True):
        assert point == pytest.approx({"x": x, "y": y}, abs=0.02)
    assert writes[0]["dimming"]["brightness"] == pytest.approx(102 / 2.55, abs=0.1), "one brightness for the light: the last asked for"


async def test_the_last_of_an_off_and_a_colour_asked_for_together_wins(hass, make_entry, bridge):
    await make_entry(["zones"])
    zone = er.async_get(hass).async_get_entity_id("light", DOMAIN, f"{TUBE}_zone_1")

    async def together(*calls):
        before = len(_writes(bridge))
        await asyncio.gather(*(hass.services.async_call("light", s, {"entity_id": zone, **d}, blocking=True) for s, d in calls))
        return _writes(bridge)[before:]

    assert await together(("turn_on", {"xy_color": [0.55, 0.35], "brightness": 100}), ("turn_off", {})) == [{"on": {"on": False}}]
    (body,) = await together(("turn_off", {}), ("turn_on", {"xy_color": [0.55, 0.35]}))
    assert body["on"] == {"on": True} and "gradient" in body


async def test_a_write_the_bridge_refuses_is_an_error_for_every_zone_in_it_and_the_next_one_works(hass, make_entry, bridge):
    await make_entry(["zones"])
    zones = [er.async_get(hass).async_get_entity_id("light", DOMAIN, f"{TUBE}_zone_{i}") for i in (1, 2)]
    request, bridge.request = bridge.request, _refuse(bridge.request)
    calls = [hass.services.async_call("light", "turn_on", {"entity_id": z, "xy_color": [0.55, 0.35]}, blocking=True) for z in zones]
    results = await asyncio.gather(*calls, return_exceptions=True)
    assert [str(r) for r in results] == ["refused"] * 2
    bridge.request = request
    await hass.services.async_call("light", "turn_on", {"entity_id": zones[0], "xy_color": [0.2, 0.3]}, blocking=True)
    assert "gradient" in _writes(bridge)[-1]


def _refuse(request):
    async def refusing(method, path, **kwargs):
        if method.lower() == "put":
            raise RuntimeError("refused")
        return await request(method, path, **kwargs)

    return refusing


async def test_set_style_accepts_the_light_by_entity_and_changes_the_mode(hass, make_entry, bridge):
    await make_entry(["zones"])
    zone = er.async_get(hass).async_get_entity_id("light", DOMAIN, f"{TUBE}_zone_1")
    await call(hass, "set_style", {"light": zone, "style": "segmented"})
    assert bridge.writes[-1][2]["gradient"]["mode"] == "segmented_palette"


async def test_separating_the_zones_by_the_segmented_style_gives_every_zone_a_light_of_its_own(hass, make_entry, bridge):
    """A dashboard that plays a scene on a strip's zones calls `set_style` with `style: segmented` on one of them (docs/integrating.md)."""
    await make_entry(["zones"])
    registry = er.async_get(hass)
    zone = registry.async_get_entity_id("light", DOMAIN, f"{TUBE}_zone_1")
    await call(hass, "set_style", {"light": zone, "style": "segmented"})
    assert bridge.writes[-1][2]["gradient"]["mode"] == "segmented_palette"
    states = [hass.states.get(registry.async_get_entity_id("light", DOMAIN, f"{TUBE}_zone_{i}")) for i in range(1, 6)]
    assert all(state is not None and state.state != "unavailable" for state in states)  # all five zones are lights of their own


async def test_set_style_needs_a_style_or_flip(hass, make_entry):
    await make_entry(["zones"])
    with pytest.raises(ServiceValidationError, match="style"):
        await call(hass, "set_style", {"light": TUBE})


async def test_a_light_that_is_not_a_gradient_light_is_refused(hass, make_entry):
    await make_entry(["zones"])
    with pytest.raises(ServiceValidationError, match="No gradient light"):
        await call(hass, "set_style", {"light": "a0000000-0000-4000-8000-000000000002", "style": "linear"})


async def test_an_effect_can_be_started_on_a_light_given_as_a_hue_entity(hass, make_entry, bridge):
    await make_entry(["zones"])
    er.async_get(hass).async_get_or_create("light", "hue", LAMP, suggested_object_id="floor_light")
    await call(hass, "set_effect", {"lights": ["light.floor_light"], "effect": "candle", "hs_color": [30, 80], "speed": 0.5})
    method, path, body = bridge.writes[-1]
    assert (method, path) == ("PUT", f"clip/v2/resource/light/{LAMP}")
    assert body["effects_v2"]["action"]["effect"] == "candle" and body["effects_v2"]["action"]["parameters"]["speed"] == 0.5


async def test_an_effect_is_refused_for_something_that_is_not_a_hue_light(hass, make_entry):
    await make_entry(["zones"])
    er.async_get(hass).async_get_or_create("light", "other", "x", suggested_object_id="lamp")
    with pytest.raises(ServiceValidationError, match="not a Hue light"):
        await call(hass, "set_effect", {"lights": ["light.lamp"], "effect": "candle"})
