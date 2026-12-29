# SPDX-License-Identifier: GPL-3.0-or-later
"""The request bodies for everything this integration writes to the bridge.

They are built here, from plain values, and checked as far as is certain (required fields, ranges). What the bridge knows better,
such as which room types exist, is left to the bridge, whose answer is shown to the user as it is. No Home Assistant imports.
"""

from __future__ import annotations

import random
from datetime import time
from typing import Any

ENTERTAINMENT_TYPES = ("screen", "monitor", "music", "3dspace", "other")
SIGNALS = ("no_signal", "on_off", "on_off_color", "alternating")
TIMED_EFFECTS = ("no_effect", "sunrise", "sunset")
ZIGBEE_CHANNELS = tuple(range(11, 27))


def _ref(rid: str, rtype: str) -> dict[str, str]:
    return {"rid": rid, "rtype": rtype}


def _fraction(value: float, name: str) -> float:
    if not 0 <= value <= 1:
        raise ValueError(f"{name} must be between 0 and 1")
    return value


def _xy(point: tuple[float, float]) -> dict[str, dict[str, float]]:
    return {"xy": {"x": _fraction(point[0], "x"), "y": _fraction(point[1], "y")}}


# ---- scenes ----


def light_effect(light: dict[str, Any]) -> dict[str, Any] | None:
    """The effect a light is playing, as a scene's action takes it; None when it plays none."""
    status = (light.get("effects_v2") or {}).get("status") or {}
    effect = status.get("effect")
    if not effect or effect == "no_effect":
        return None
    reported = status.get("parameters") or {}
    parameters: dict[str, Any] = {k: reported[k] for k in ("color", "speed") if k in reported}
    # A light playing in a colour also reports a white temperature it is not using (``mirek_valid`` false); kept, it would compete with the colour.
    white = reported.get("color_temperature") or {}
    if "color" not in parameters and white.get("mirek") and white.get("mirek_valid") is not False:
        parameters["color_temperature"] = {"mirek": white["mirek"]}
    return {"action": {"effect": effect, **({"parameters": parameters} if parameters else {})}}


def scene_actions_from_lights(lights: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """The look the given lights have right now as the actions of a scene: on or off, brightness, and what each shows: the effect it plays,
    else its gradient, else its white or colour."""
    actions = []
    for light in lights:
        action: dict[str, Any] = {"on": {"on": bool((light.get("on") or {}).get("on"))}}
        if "brightness" in (light.get("dimming") or {}):
            action["dimming"] = {"brightness": light["dimming"]["brightness"]}
        temperature = light.get("color_temperature") or {}
        effect = light_effect(light)
        points = (light.get("gradient") or {}).get("points")
        if effect:
            action["effects_v2"] = effect
        elif points:
            gradient: dict[str, Any] = {"points": [{"color": {"xy": p["color"]["xy"]}} for p in points]}
            if light["gradient"].get("mode"):
                gradient["mode"] = light["gradient"]["mode"]
            action["gradient"] = gradient
        elif temperature.get("mirek_valid") and temperature.get("mirek"):
            action["color_temperature"] = {"mirek": temperature["mirek"]}
        elif (light.get("color") or {}).get("xy"):
            action["color"] = {"xy": light["color"]["xy"]}
        actions.append({"target": _ref(light["id"], "light"), "action": action})
    return actions


def built_in_effects(scene: dict[str, Any]) -> dict[str, dict[str, Any]]:
    """The effects the scene came with, by light: those of its actions that its palette lists. A scene from the Hue gallery keeps its own effects
    in ``palette.effects_v2``; an effect a person picked for a light is not there (a save never writes that list)."""
    own = [entry.get("action") or {} for entry in (scene.get("palette") or {}).get("effects_v2") or []]

    def listed(action: dict[str, Any]) -> bool:
        colour = ((action.get("parameters") or {}).get("color") or {}).get("xy")
        for entry in own:
            other = ((entry.get("parameters") or {}).get("color") or {}).get("xy")
            if entry.get("effect") != action.get("effect") or bool(colour) != bool(other):
                continue
            if not colour or max(abs(colour["x"] - other["x"]), abs(colour["y"] - other["y"])) < 0.005:
                return True
        return False

    out = {}
    for item in scene.get("actions") or []:
        effect = (item.get("action") or {}).get("effects_v2")
        if effect and listed(effect.get("action") or {}):
            out[(item.get("target") or {}).get("rid")] = item["action"]
    return out


RECOLOR_MODES = ("shuffle", "reset")


def scene_recolor(
    scene: dict[str, Any],
    light_ids: list[str],
    mode: str,
    rng: random.Random | None = None,
    gradient: frozenset[str] = frozenset(),
    coloured: frozenset[str] = frozenset(),
) -> list[dict[str, Any]]:
    """The actions of a moving scene with its palette given out again, as the Hue app's "Colors" (shuffle) and "Reset scene" do.

    Every light of the scene's room or zone gets a colour of the palette, so a light the scene did not list (and which therefore kept one static
    colour) plays it too. ``reset`` hands the palette out in its order at the palette's own brightness; ``shuffle`` mixes the order, each colour
    used as evenly as the lights allow, and keeps the brightness a light already had in the scene. A light the scene came with an effect for
    (``built_in_effects``) keeps its action; an effect picked for a light is replaced by a colour;
    a light of ``gradient`` gets a gradient of the palette's colours. A light of ``coloured`` (one that can show a colour) gets one of the palette's
    colours, never its white: given the white it would stand still while the scene plays."""
    if mode not in RECOLOR_MODES:
        raise ValueError(f"The colours are given out by {' or '.join(RECOLOR_MODES)}")
    palette = scene.get("palette") or {}
    colours: list[tuple[dict[str, Any], float | None]] = [
        ({"color": {"xy": entry["color"]["xy"]}}, (entry.get("dimming") or {}).get("brightness"))
        for entry in palette.get("color") or []
        if (entry.get("color") or {}).get("xy")
    ] + [
        ({"color_temperature": {"mirek": entry["color_temperature"]["mirek"]}}, (entry.get("dimming") or {}).get("brightness"))
        for entry in palette.get("color_temperature") or []
        if (entry.get("color_temperature") or {}).get("mirek")
    ]
    if not colours:
        raise ValueError("This scene has no palette to give out: only a moving scene from the Hue gallery has one")
    if not light_ids:
        raise ValueError("The scene's room or zone has no lights")
    hues = [colour for colour, _ in colours if "color" in colour]
    # which entries of the palette each light is given from: the colours come first in ``colours``
    picks = [len(hues) if hues and light_id in coloured else len(colours) for light_id in light_ids]
    seen: dict[int, int] = {}
    order = []
    for size in picks:
        order.append(seen.get(size, 0) % size)
        seen[size] = seen.get(size, 0) + 1
    if mode == "shuffle":
        generator = rng or random.Random()
        for size in sorted(seen):
            places = [i for i, pick in enumerate(picks) if pick == size]
            mixed = [order[i] for i in places]
            generator.shuffle(mixed)
            for place, value in zip(places, mixed, strict=True):
                order[place] = value
    before = {
        (a.get("target") or {}).get("rid"): ((a.get("action") or {}).get("dimming") or {}).get("brightness")
        for a in scene.get("actions") or []
    }
    effects = built_in_effects(scene)
    actions = []
    for light_id, index in zip(light_ids, order, strict=True):
        if light_id in effects:
            actions.append({"target": _ref(light_id, "light"), "action": effects[light_id]})
            continue
        colour, brightness = colours[index]
        kept = before.get(light_id) if mode == "shuffle" else None
        if light_id in gradient and len(hues) > 1:
            turned = [hues[(index + i) % len(hues)] for i in range(min(len(hues), 5))]
            colour = {"gradient": {"points": turned, "mode": "interpolated_palette"}}
        action: dict[str, Any] = {"on": {"on": True}}
        level = kept if kept is not None else brightness
        if level is not None:
            action["dimming"] = {"brightness": level}
        actions.append({"target": _ref(light_id, "light"), "action": {**action, **colour}})
    return actions


def scene_with_lights(
    scene: dict[str, Any], wanted: list[str], group_lights: list[str], lights: dict[str, dict[str, Any]]
) -> list[dict[str, Any]]:
    """The actions of a scene for the lights it should have: a light it already had keeps its action, a light that is added gets what the scene would
    give it (a colour of a moving scene's palette, else the look the light has now) and a light left out is dropped. Only lights of the scene's own
    room or zone can be in it, and it needs one."""
    if not wanted:
        raise ValueError("A scene needs at least one light")
    foreign = [light_id for light_id in wanted if light_id not in group_lights]
    if foreign:
        raise ValueError("A scene can only have lights of its own room or zone")
    have = {(a.get("target") or {}).get("rid"): a for a in scene.get("actions") or []}
    added = [light_id for light_id in wanted if light_id not in have]
    if added and scene.get("palette"):
        given = {a["target"]["rid"]: a for a in scene_recolor({"palette": scene["palette"], "actions": []}, added, "reset")}
    else:
        given = {a["target"]["rid"]: a for a in scene_actions_from_lights([lights[i] for i in added if i in lights])}
    return [have[light_id] if light_id in have else given[light_id] for light_id in wanted if light_id in have or light_id in given]


def scene_post(
    name: str, group_id: str, group_type: str, actions: list[dict[str, Any]], speed: float | None, auto_dynamic: bool | None
) -> dict[str, Any]:
    if group_type not in ("room", "zone"):
        raise ValueError("A scene belongs to a room or a zone")
    if not actions:
        raise ValueError("A scene needs at least one light")
    body: dict[str, Any] = {"type": "scene", "metadata": {"name": name}, "group": _ref(group_id, group_type), "actions": actions}
    if speed is not None:
        body["speed"] = _fraction(speed, "speed")
    if auto_dynamic is not None:
        body["auto_dynamic"] = auto_dynamic
    return body


def scene_put(name: str | None, speed: float | None, auto_dynamic: bool | None, actions: list[dict[str, Any]] | None) -> dict[str, Any]:
    body: dict[str, Any] = {}
    if name is not None:
        body["metadata"] = {"name": name}
    if speed is not None:
        body["speed"] = _fraction(speed, "speed")
    if auto_dynamic is not None:
        body["auto_dynamic"] = auto_dynamic
    if actions is not None:
        body["actions"] = actions
    if not body:
        raise ValueError("Nothing to change")
    return body


def recall_put(action: str) -> dict[str, Any]:
    """Activates or deactivates a smart scene."""
    if action not in ("activate", "deactivate"):
        raise ValueError("The action is activate or deactivate")
    return {"recall": {"action": action}}


# ---- rooms and zones ----


def group_post(kind: str, name: str, archetype: str | None, children: list[str]) -> dict[str, Any]:
    """A room holds devices, a zone holds lights."""
    child_type = {"room": "device", "zone": "light"}[kind]
    # The bridge refuses a room or zone without an archetype (found on a real bridge); "other" is the plain one.
    metadata = {"name": name, "archetype": archetype or "other"}
    return {"type": kind, "metadata": metadata, "children": [_ref(c, child_type) for c in children]}


def group_put(kind: str, name: str | None, archetype: str | None, children: list[str] | None) -> dict[str, Any]:
    child_type = {"room": "device", "zone": "light"}[kind]
    body: dict[str, Any] = {}
    metadata = {k: v for k, v in (("name", name), ("archetype", archetype)) if v}
    if metadata:
        body["metadata"] = metadata
    if children is not None:
        body["children"] = [_ref(c, child_type) for c in children]
    if not body:
        raise ValueError("Nothing to change")
    return body


# ---- entertainment areas ----

# (entertainment service id, x, y, z, brightness balance or None), each position from -1 to 1. ``None`` keeps the balance the light has in the area.
# (entertainment service, x, y, z, balance) and, when every position of the light is given, the list of them as a sixth item.
Placement = tuple[Any, ...]

PERFORMANCE_MODES = ("auto", "manual")


def _location_of(existing: list[dict[str, Any]], service_id: str) -> dict[str, Any]:
    return next((loc for loc in existing if (loc.get("service") or {}).get("rid") == service_id), {})


def _positions(old: list[dict[str, Any]], x: float, y: float, z: float) -> list[dict[str, float]]:
    """The positions of a light after it moved to (x, y, z): its first position is the new one, and the others (the segments of a
    light that has several) keep their place relative to it. A light that is new, or has one position, gets just the new one."""
    first = old[0] if old else None
    out = [{"x": x, "y": y, "z": z}]
    if first is None:
        return out
    delta = (x - first.get("x", x), y - first.get("y", y), z - first.get("z", z))
    for other in old[1:]:
        out.append({axis: max(-1.0, min(1.0, other.get(axis, 0) + d)) for axis, d in zip("xyz", delta, strict=True)})
    return out


def _locations(placements: list[Placement], existing: list[dict[str, Any]] | None = None) -> dict[str, Any]:
    """The area's lights with their places. What the bridge already holds for a light that stays (its brightness balance, the other
    positions of a light with segments) is kept, so moving a light never resets the rest."""
    if not placements:
        raise ValueError("An entertainment area needs at least one light")
    service_locations = []
    for service_id, x, y, z, balance, *rest in placements:
        every = rest[0] if rest else None
        for point in [{"x": x, "y": y, "z": z}, *(every or [])]:
            for axis in "xyz":
                if not -1 <= point[axis] <= 1:
                    raise ValueError(f"The {axis} position must be between -1 and 1")
        if balance is not None and not balance > 0:
            raise ValueError("The brightness balance must be more than 0")
        old = _location_of(existing or [], service_id)
        service_locations.append(
            {
                "service": _ref(service_id, "entertainment"),
                # Every position as given (a strip that was turned or stretched), or the light moved as a whole.
                "positions": every or _positions(old.get("positions") or [], x, y, z),
                "equalization_factor": balance if balance is not None else old.get("equalization_factor", 1),
            }
        )
    return {"service_locations": service_locations}


def _stream_proxy(mode: str, service_id: str | None) -> dict[str, Any]:
    """Which part of the area streams: the bridge picks (auto), or one light does (manual)."""
    if mode not in PERFORMANCE_MODES:
        raise ValueError(f"The performance is one of {', '.join(PERFORMANCE_MODES)}")
    if mode == "auto":
        return {"mode": "auto"}
    if not service_id:
        raise ValueError("Manual performance needs the light that streams")
    return {"mode": "manual", "node": _ref(service_id, "entertainment")}


def entertainment_post(name: str, area_type: str, placements: list[Placement]) -> dict[str, Any]:
    if area_type not in ENTERTAINMENT_TYPES:
        raise ValueError(f"The type is one of {', '.join(ENTERTAINMENT_TYPES)}")
    return {
        "type": "entertainment_configuration",
        "metadata": {"name": name},
        "configuration_type": area_type,
        "locations": _locations(placements),
    }


def entertainment_put(
    name: str | None,
    area_type: str | None,
    placements: list[Placement] | None,
    existing: list[dict[str, Any]] | None = None,
    performance: tuple[str, str | None] | None = None,
) -> dict[str, Any]:
    body: dict[str, Any] = {}
    if name is not None:
        body["metadata"] = {"name": name}
    if area_type is not None:
        if area_type not in ENTERTAINMENT_TYPES:
            raise ValueError(f"The type is one of {', '.join(ENTERTAINMENT_TYPES)}")
        body["configuration_type"] = area_type
    if placements is not None:
        body["locations"] = _locations(placements, existing)
    if performance is not None:
        body["stream_proxy"] = _stream_proxy(*performance)
    if not body:
        raise ValueError("Nothing to change")
    return body


def entertainment_action(action: str) -> dict[str, Any]:
    if action not in ("start", "stop"):
        raise ValueError("The action is start or stop")
    return {"action": action}


# ---- lights ----


def timed_effect_put(effect: str, duration_s: float | None) -> dict[str, Any]:
    """The sunrise or sunset effect: the light fades over the duration."""
    if effect not in TIMED_EFFECTS:
        raise ValueError(f"The effect is one of {', '.join(TIMED_EFFECTS)}")
    body: dict[str, Any] = {"effect": effect}
    if effect != "no_effect":
        if duration_s is None or duration_s <= 0:
            raise ValueError("The duration must be more than 0 seconds")
        body["duration"] = int(duration_s * 1000)
    return {"timed_effects": body}


def signal_put(signal: str, duration_s: float, colors: list[tuple[float, float]] | None) -> dict[str, Any]:
    if signal not in SIGNALS:
        raise ValueError(f"The signal is one of {', '.join(SIGNALS)}")
    body: dict[str, Any] = {"signal": signal}
    if signal == "no_signal":
        body["duration"] = 0  # the bridge wants a duration even to end a signal (found on a real bridge)
    else:
        if duration_s <= 0:
            raise ValueError("The duration must be more than 0 seconds")
        body["duration"] = int(duration_s * 1000)
    if signal in ("on_off_color", "alternating"):
        if not colors or len(colors) > 2:
            raise ValueError("This signal needs one or two colours")
        body["colors"] = [_xy(c) for c in colors]
    return {"signaling": body}


def powerup_put(preset: str, on: str | None, brightness: float | None, mirek: int | None, xy: tuple[float, float] | None) -> dict[str, Any]:
    """What a light does when it gets power. ``custom`` takes the state to switch on with; the others take nothing."""
    if preset not in ("safety", "powerfail", "last_on_state", "custom"):
        raise ValueError("The preset is safety, powerfail, last_on_state or custom")
    body: dict[str, Any] = {"preset": preset}
    if preset == "custom":
        if on not in ("on", "toggle", "previous"):
            raise ValueError("Custom needs on: on, toggle or previous")
        body["on"] = {"mode": on} if on != "on" else {"mode": "on", "on": {"on": True}}
        if brightness is not None:
            if not 0 < brightness <= 100:
                raise ValueError("The brightness must be between 0 and 100")
            body["dimming"] = {"mode": "dimming", "dimming": {"brightness": brightness}}
        else:
            body["dimming"] = {"mode": "previous"}
        if mirek is not None:
            body["color"] = {"mode": "color_temperature", "color_temperature": {"mirek": mirek}}
        elif xy is not None:
            body["color"] = {"mode": "color", "color": _xy(xy)}
        else:
            body["color"] = {"mode": "previous"}
    return {"powerup": body}


def metadata_put(name: str | None, archetype: str | None) -> dict[str, Any]:
    metadata = {k: v for k, v in (("name", name), ("archetype", archetype)) if v}
    if not metadata:
        raise ValueError("Nothing to change")
    return {"metadata": metadata}


LIGHT_FUNCTIONS = ("decorative", "functional", "mixed")
GRADIENT_ORIENTATIONS = ("horizontal", "vertical")
GRADIENT_ORDERS = ("forward", "reversed")


def light_setup_put(function: str | None, orientation: str | None, order: str | None) -> dict[str, Any]:
    """How a light is set up: what it is for (the Hue app's "light function") and, for a gradient light, which way it is mounted."""
    body: dict[str, Any] = {}
    if function is not None:
        if function not in LIGHT_FUNCTIONS:
            raise ValueError("The function is decorative, functional or mixed")
        body["metadata"] = {"function": function}
    content: dict[str, Any] = {}
    if orientation is not None:
        if orientation not in GRADIENT_ORIENTATIONS:
            raise ValueError("The orientation is horizontal or vertical")
        content["orientation"] = {"orientation": orientation}
    if order is not None:
        if order not in GRADIENT_ORDERS:
            raise ValueError("The order is forward or reversed")
        content["order"] = {"order": order}
    if content:
        body["content_configuration"] = content
    if not body:
        raise ValueError("Nothing to change")
    return body


def identify_put() -> dict[str, Any]:
    return {"identify": {"action": "identify"}}


# ---- automations ----


def automation_post(script_id: str, name: str, configuration: dict[str, Any], enabled: bool) -> dict[str, Any]:
    return {
        "type": "behavior_instance",
        "script_id": script_id,
        "enabled": enabled,
        "metadata": {"name": name},
        "configuration": configuration,
    }


def automation_put(name: str | None, configuration: dict[str, Any] | None, enabled: bool | None) -> dict[str, Any]:
    body: dict[str, Any] = {}
    if name is not None:
        body["metadata"] = {"name": name}
    if configuration is not None:
        body["configuration"] = configuration
    if enabled is not None:
        body["enabled"] = enabled
    if not body:
        raise ValueError("Nothing to change")
    return body


# ---- the bridge itself (v1 configuration) ----


def auto_install_time(value: time) -> str:
    return f"T{value:%H:%M:%S}"


def parse_auto_install_time(value: Any) -> time | None:
    """The bridge writes the daily update time as ``T16:00:00``."""
    if not isinstance(value, str) or not value.startswith("T"):
        return None
    try:
        return time.fromisoformat(value[1:])
    except ValueError:
        return None


def zigbee_channel_put(channel: int) -> dict[str, Any]:
    if channel not in ZIGBEE_CHANNELS:
        raise ValueError("The Zigbee channel is a number from 11 to 26")
    return {"zigbeechannel": channel}


def config_put(name: str | None, time_zone: str | None) -> dict[str, Any]:
    body = {k: v for k, v in (("name", name), ("timezone", time_zone)) if v}
    if not body:
        raise ValueError("Nothing to change")
    return body


def auto_update_put(on: bool | None, at: time | None) -> dict[str, Any]:
    auto: dict[str, Any] = {}
    if on is not None:
        auto["on"] = on
    if at is not None:
        auto["updatetime"] = auto_install_time(at)
    if not auto:
        raise ValueError("Nothing to change")
    return {"swupdate2": {"autoinstall": auto}}


CHECK_FOR_UPDATE = {"swupdate2": {"checkforupdate": True}}
INSTALL_BRIDGE_UPDATE = {"swupdate2": {"install": True}}
PRESS_LINK_BUTTON = {"linkbutton": True}


# ---- routines: the bridge's own automations, made from its templates ----

WEEKDAYS = ("monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday")
# The template of each routine, by the name the bridge gives it.
ROUTINE_TEMPLATES = {
    "wake_up": "Basic wake up routine",
    "go_to_sleep": "Native Go To Sleep",
    "timer": "Timers",
    "schedule": "Schedule",
    "coming_home": "Coming home",
    "leaving_home": "Leaving home",
    "smoke_alarm": "Smoke alarm",
    "mimic_presence": "PM",
}


def _days(days: list[str] | None) -> list[str]:
    chosen = list(days) if days else list(WEEKDAYS)
    unknown = [d for d in chosen if d not in WEEKDAYS]
    if unknown:
        raise ValueError(f"The days are {', '.join(WEEKDAYS)}")
    return chosen


def _when(at: time, days: list[str] | None, repeat: bool = True) -> dict[str, Any]:
    """A time of day, on the chosen days, or, when it does not repeat, once: the bridge accepts a `when` with no `recurrence_days` (tried 2026-11-20), but not an empty list."""
    when: dict[str, Any] = {"time_point": {"type": "time", "time": {"hour": at.hour, "minute": at.minute}}}
    if repeat:
        when["recurrence_days"] = _days(days)
    return when


def _recall(where: list[dict[str, Any]], scene_id: str | None) -> list[dict[str, Any]]:
    """What a routine does when it fires: recall a scene on the routine's group."""
    if not scene_id:
        raise ValueError("Give the scene to recall")
    return [{"group": where[0]["group"], "recall": {"rid": scene_id, "rtype": "scene"}}]


SUN_POINTS = ("sunrise", "sunset")
START_TYPES = ("time", *SUN_POINTS)


def _time_point(at: time | None, kind: str = "time") -> dict[str, Any]:
    """A time of day, or sunrise or sunset (those need the bridge's home location to be set)."""
    if kind not in START_TYPES:
        raise ValueError(f"A time is at a time of day, sunrise or sunset: {', '.join(START_TYPES)}")
    if kind in SUN_POINTS:
        return {"time_point": {"type": kind}}
    if at is None:
        raise ValueError("Give the time of day")
    return {"time_point": {"type": "time", "time": {"hour": at.hour, "minute": at.minute}}}


SCHEDULE_ACTIONS = ("scene", "on", "off")
# What the Hue app writes for "Off" in a lighting schedule: a preset of its own, the same on every bridge, not a scene of the room.
LIGHTS_OFF_PRESET = "caabcf9c-984b-4a2c-a97a-0ed61a299258"


def _schedule_what(where: list[dict[str, Any]], action: str, scene_id: str | None, light_ids: list[str]) -> list[dict[str, Any]]:
    """What a lighting schedule does at its start: recall a scene, or switch every light of the room or zone on or off."""
    if action not in SCHEDULE_ACTIONS:
        raise ValueError(f"A schedule recalls a scene or switches the lights on or off: {', '.join(SCHEDULE_ACTIONS)}")
    if action == "scene":
        return _recall(where, scene_id)
    if not light_ids:
        raise ValueError("The room or zone has no lights to switch")
    targets = [{"target": {"rid": rid, "rtype": "light"}, "action": {"on": {"on": action == "on"}}} for rid in light_ids]
    return [{"group": where[0]["group"], "actions": targets}]


def _schedule_routine(
    where: list[dict[str, Any]],
    scene_id: str | None,
    at: time | None,
    days: list[str] | None,
    until: time | None,
    randomize_minutes: int | None,
    start_type: str = "time",
    until_type: str = "time",
    action: str = "scene",
    light_ids: list[str] | None = None,
) -> dict[str, Any]:
    what = _schedule_what(where, action, scene_id, light_ids or [])
    when: dict[str, Any] = {"start_at": _time_point(at, start_type), "recurrence_days": _days(days)}
    if until is not None or until_type in SUN_POINTS:
        when["end_at"] = _time_point(until, until_type)
    if randomize_minutes:
        if not 1 <= randomize_minutes <= 120:
            raise ValueError("The times are randomised by 1 to 120 minutes")
        when["randomization"] = {"minutes": int(randomize_minutes)}
    return {"when_extended": when, "what": what, "where": where}


def keep_schedule_settings(new: dict[str, Any], old: dict[str, Any], action: str) -> None:
    """Carries over what the Hue app set in a schedule and the service has no field for: how long the lights fade, and its own
    "Off" preset as long as the schedule still switches the lights off."""
    old_when = old.get("when_extended") or {}
    for point in ("start_at", "end_at"):
        fade = (old_when.get(point) or {}).get("transition")
        if fade and point in new["when_extended"]:
            new["when_extended"][point]["transition"] = fade
    recall = ((old.get("what") or [{}])[0]).get("recall") or {}
    if action == "off" and recall.get("rid") == LIGHTS_OFF_PRESET:
        new["what"] = [{"group": new["where"][0]["group"], "recall": dict(recall)}]


COMING_HOME_WHEN = ("always", "nighttime")


def _coming_home_routine(
    where: list[dict[str, Any]], scene_id: str | None, at: time | None, until: time | None, when_type: str | None
) -> dict[str, Any]:
    """Always, only at night (the bridge needs its home location for that), or only between two times."""
    what = _recall(where, scene_id)
    if (at is None) != (until is None):
        raise ValueError("Give both the time it starts and the time it ends, or neither")
    if at is not None:
        when: dict[str, Any] = {
            "type": "between",
            "start": {"hour": at.hour, "minute": at.minute},
            "end": {"hour": until.hour, "minute": until.minute},
        }
    else:
        if when_type not in (None, *COMING_HOME_WHEN):
            raise ValueError(f"Coming home is {' or '.join(COMING_HOME_WHEN)}, or between two times")
        when = {"type": when_type or "always"}
    return {"when_constrained": when, "what": what, "where": where}


def _timer_routine(where: list[dict[str, Any]], scene_id: str | None, minutes: float | None) -> dict[str, Any]:
    if not minutes or minutes < 1 or not scene_id:
        raise ValueError("A timer needs a duration of at least one minute and a scene to recall when it ends")
    return {"duration": {"minutes": int(minutes)}, "what": _recall(where, scene_id), "where": where}


WAKE_UP_STYLES = ("sunrise", "basic")
GO_TO_SLEEP_STYLES = ("sunset", "basic")


def _style(style: str | None, allowed: tuple[str, ...]) -> dict[str, Any]:
    if style is None:
        return {}
    if style not in allowed:
        raise ValueError(f"The style is {' or '.join(allowed)}")
    return {"style": style}


def _wake_up_routine(
    where: list[dict[str, Any]],
    at: time,
    days: list[str] | None,
    minutes: float | None,
    end_brightness: float | None,
    style: str | None,
    turn_off_after_minutes: int | None,
    repeat: bool = True,
) -> dict[str, Any]:
    brightness = 100.0 if end_brightness is None else _percent(end_brightness, "end_brightness")
    configuration: dict[str, Any] = {
        "fade_in_duration": {"seconds": _seconds(minutes, 15)},
        "end_brightness": brightness,
        "when": _when(at, days, repeat),
        "where": where,
        **_style(style, WAKE_UP_STYLES),
    }
    if turn_off_after_minutes:
        if not 1 <= turn_off_after_minutes <= 240:
            raise ValueError("The lights switch off 1 to 240 minutes after the wake-up")
        configuration["turn_lights_off_after"] = {"minutes": int(turn_off_after_minutes)}
    return configuration


GO_TO_SLEEP_END_STATES = ("turn_off", "minimum_brightness", "nightlight")
MIMIC_MODES = ("24h", "nighttime")
MIMIC_END_STATES = ("do_nothing", "turn_off")


def _go_to_sleep_routine(
    where: list[dict[str, Any]], at: time, days: list[str] | None, minutes: float | None, style: str | None, end_state: str | None
) -> dict[str, Any]:
    if end_state not in (None, *GO_TO_SLEEP_END_STATES):
        raise ValueError(f"Go to sleep ends with {', '.join(GO_TO_SLEEP_END_STATES)}")
    return {
        "fade_out_duration": {"seconds": _seconds(minutes, 30)},
        "end_state": end_state or "turn_off",
        "when": _when(at, days),
        "where": where,
        **_style(style, GO_TO_SLEEP_STYLES),
    }


def where_of(targets: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """The ``where`` of an automation or a button from its targets. A target is ``{"id", "type", "lights"}``: a room, a zone or the whole home
    (type ``bridge_home``), and, when only some of a room's or zone's lights are meant, the ids of those lights (they become the item's ``items``).
    Several targets are several items. The bridge accepts all of these (tried against the bridge on 2026-11-20); a light alone as a group it refuses."""
    if not targets:
        raise ValueError("Choose the lights: a room, a zone or the whole home")
    where = []
    for target in targets:
        item: dict[str, Any] = {"group": {"rid": target["id"], "rtype": target["type"]}}
        if target.get("lights"):
            item["items"] = [{"rid": rid, "rtype": "light"} for rid in target["lights"]]
        where.append(item)
    return where


def routine_configuration(
    kind: str,
    *,
    group_id: str | None = None,
    group_type: str = "room",
    where: list[dict[str, Any]] | None = None,
    at: time | None = None,
    days: list[str] | None = None,
    minutes: float | None = None,
    end_brightness: float | None = None,
    scene_id: str | None = None,
    until: time | None = None,
    style: str | None = None,
    turn_off_after_minutes: int | None = None,
    randomize_minutes: int | None = None,
    end_state: str | None = None,
    mode: str | None = None,
    excluded_lights: str | None = None,
    when_type: str | None = None,
    start_type: str = "time",
    until_type: str = "time",
    action: str = "scene",
    light_ids: list[str] | None = None,
    repeat: bool = True,
) -> dict[str, Any]:
    """The configuration of a routine for a room or zone. Every shape here was accepted by a real bridge (as a disabled routine).

    Wake-up and go-to-sleep fade; a timer, a schedule and coming home recall a scene; leaving home and the smoke alarm only
    say which lights they are for (what they do is the template's)."""
    if kind not in ROUTINE_TEMPLATES:
        raise ValueError(f"The routine is one of {', '.join(ROUTINE_TEMPLATES)}")
    if where is None:
        if group_id is None:
            raise ValueError("Choose the lights: a room, a zone or the whole home")
        where = [{"group": {"rid": group_id, "rtype": group_type}}]
    if kind in ("leaving_home", "smoke_alarm"):
        return {"where": where}
    if kind == "mimic_presence":
        return _mimic_presence_routine(where, mode, end_state, excluded_lights)
    if kind == "schedule":
        return _schedule_routine(where, scene_id, at, days, until, randomize_minutes, start_type, until_type, action, light_ids)
    if kind == "coming_home":
        return _coming_home_routine(where, scene_id, at, until, when_type)
    if kind == "timer":
        return _timer_routine(where, scene_id, minutes)
    if at is None:
        raise ValueError("Give the time of day")
    if kind == "wake_up":
        return _wake_up_routine(where, at, days, minutes, end_brightness, style, turn_off_after_minutes, repeat)
    return _go_to_sleep_routine(where, at, days, minutes, style, end_state)


def _mimic_presence_routine(
    where: list[dict[str, Any]], mode: str | None, end_state: str | None, excluded_lights: str | None
) -> dict[str, Any]:
    """Mimic presence: lights go on and off as if someone were home, all day or only when it is dark. The bridge keeps one of these.
    ``excluded_lights`` is what happens to the lights of the rooms that are not chosen: nothing, or they are switched off (the Hue app's text)."""
    if excluded_lights not in (None, *MIMIC_END_STATES):
        raise ValueError(f"The other lights: {' or '.join(MIMIC_END_STATES)}")
    if mode not in (None, *MIMIC_MODES):
        raise ValueError(f"Mimic presence is active {' or '.join(MIMIC_MODES)} (24h is all day, nighttime only when it is dark)")
    if end_state not in (None, *MIMIC_END_STATES):
        raise ValueError(f"Mimic presence ends with {' or '.join(MIMIC_END_STATES)}")
    return {
        "where": where,
        "excluded_lights": excluded_lights or "do_nothing",
        "end_state": end_state or "do_nothing",
        "mode": mode or "24h",
    }


def _seconds(minutes: float | None, default: float) -> int:
    value = default if minutes is None else minutes
    if not 0 < value <= 120:
        raise ValueError("The fade takes more than 0 and at most 120 minutes")
    return int(value * 60)


def _percent(value: float, what: str) -> float:
    if not 1 <= value <= 100:
        raise ValueError(f"{what} is from 1 to 100")
    return float(value)


def routine_post(script_id: str, name: str, configuration: dict[str, Any], enabled: bool) -> dict[str, Any]:
    return {
        "type": "behavior_instance",
        "script_id": script_id,
        "enabled": enabled,
        "metadata": {"name": name},
        "configuration": configuration,
    }


# ---- accessories: what a button does ----

BUTTON_PRESSES = {"short": "on_short_release", "long": "on_long_press", "repeat": "on_repeat"}
BUTTON_ACTIONS = ("dim_up", "dim_down", "all_off", "home_off", "do_nothing", "scene", "scene_cycle", "time_based")
# What the Hue app lets a button cycle through: the bridge held seven scenes on a real dimmer. The smallest cycle is two, since one is a single scene.
CYCLE_SCENES = (2, 10)
CYCLE_TIMEOUT_S = (1, 10)


def _timeout(seconds: float) -> float:
    if not CYCLE_TIMEOUT_S[0] <= seconds <= CYCLE_TIMEOUT_S[1]:
        raise ValueError(f"The time between presses is {CYCLE_TIMEOUT_S[0]} to {CYCLE_TIMEOUT_S[1]} seconds")
    return seconds


def _scene_slot(scene_id: str) -> dict[str, Any]:
    return {"action": {"recall": {"rid": scene_id, "rtype": "scene"}}}


TIME_SLOTS = (2, 10)
# The schedule the Hue app starts a Time-based light with, read from a real bridge: the scenes of the button's room, by name.
DEFAULT_TIME_SLOTS = (
    (time(7, 0), "Energize"),
    (time(10, 0), "Concentrate"),
    (time(17, 0), "Read"),
    (time(20, 0), "Relax"),
    (time(23, 0), "Nightlight"),
)


def button_action(
    action: str,
    scene_id: str | None,
    with_off: bool,
    cycle_ids: list[str] | None = None,
    repeat_timeout: float | None = None,
    time_slots: list[tuple[time, str]] | None = None,
) -> dict[str, Any]:
    """What a press does, in the shapes the Hue app writes (all read from a real bridge): a plain ``action``, a single scene
    (``recall_single_extended``), or a cycle through scenes (``scene_cycle_extended``), with or without the second press that turns the lights off."""
    if action not in BUTTON_ACTIONS:
        raise ValueError(f"The action is one of {', '.join(BUTTON_ACTIONS)}")
    if action == "scene":
        if not scene_id:
            raise ValueError("Give the scene to recall")
        return {"recall_single_extended": {"actions": [_scene_slot(scene_id)], "with_off": {"enabled": with_off}}}
    if action == "time_based":
        low, high = TIME_SLOTS
        if not time_slots or not low <= len(time_slots) <= high:
            raise ValueError(f"A time-based light has {low} to {high} times, each with a scene")
        ordered = sorted(time_slots, key=lambda slot: (slot[0].hour, slot[0].minute))
        if len({(t.hour, t.minute) for t, _ in ordered}) != len(ordered):
            raise ValueError("Two times of a time-based light cannot be the same")
        return {
            "time_based_extended": {
                "repeat_timeout": {"seconds": int(3 if repeat_timeout is None else _timeout(repeat_timeout))},
                "slots": [{"actions": [_scene_slot(scene)], "start_time": {"hour": t.hour, "minute": t.minute}} for t, scene in ordered],
                "with_off": {"enabled": with_off},
            }
        }
    if action == "scene_cycle":
        low, high = CYCLE_SCENES
        if not cycle_ids or not low <= len(cycle_ids) <= high:
            raise ValueError(f"A cycle goes through {low} to {high} scenes")
        seconds = 3 if repeat_timeout is None else _timeout(repeat_timeout)
        return {
            "scene_cycle_extended": {
                "repeat_timeout": {"seconds": int(seconds)},
                "slots": [[_scene_slot(scene)] for scene in cycle_ids],
                "with_off": {"enabled": with_off},
            }
        }
    return {"action": action}


DIM_ACTIONS = ("dim_up", "dim_down")


def _dims(press_spec: dict[str, Any] | None) -> bool:
    return isinstance((press_spec or {}).get("action"), str) and press_spec["action"] in DIM_ACTIONS


def button_configuration(configuration: dict[str, Any], button_id: str, press: str, what: dict[str, Any]) -> dict[str, Any]:
    """The automation's configuration with one press of one button changed and everything else as it was.

    The bridge accepts a button only in the shapes the Hue app writes: a brighten or dim button holds the same action on a short press and on
    the repeat of a held press and has no long press; every other button has a short press and a long press and no repeat. So brightening or
    dimming sets both of its presses, anything else takes the repeat away and gives the button the long press the app writes (do nothing)."""
    if press not in BUTTON_PRESSES:
        raise ValueError(f"The press is one of {', '.join(BUTTON_PRESSES)}")
    buttons = configuration.get("buttons") or {}
    if button_id not in buttons:
        raise ValueError("This button has no action set up yet: set it up in the Hue app first")
    button = dict(buttons[button_id])
    if press == "short":
        if _dims(what):
            button.pop("on_long_press", None)
            button["on_short_release"] = what
            button["on_repeat"] = what
        else:
            button.pop("on_repeat", None)
            button["on_short_release"] = what
            button.setdefault("on_long_press", {"action": "do_nothing"})
    elif _dims(button.get("on_short_release")):
        raise ValueError("A button that brightens or dims has its action on the short press only: its held press repeats it")
    elif press == "repeat":
        raise ValueError("Only a button that brightens or dims repeats a held press")
    else:
        button[BUTTON_PRESSES[press]] = what
    return {**configuration, "buttons": {**buttons, button_id: button}}


def button_where(
    configuration: dict[str, Any],
    button_id: str,
    group_id: str | None = None,
    group_type: str = "room",
    where: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    """The automation's configuration with the lights one button acts on changed (the Hue app's "Selected lights": one room or zone, or `where`,
    which several rooms, zones, the whole home and chosen lights make) and everything else as it was. What the presses do is kept; a scene of
    another room stays that scene."""
    buttons = configuration.get("buttons") or {}
    if button_id not in buttons:
        raise ValueError("This button has no action set up yet: set it up in the Hue app first")
    if where is None:
        where = [{"group": {"rid": group_id, "rtype": group_type}}]
    return {**configuration, "buttons": {**buttons, button_id: {**buttons[button_id], "where": where}}}


# ---- smart scenes that change through the day ----


def daily_timeslots(slots: list[tuple[time, str]], days: list[str] | None) -> list[dict[str, Any]]:
    """``week_timeslots`` of a smart scene: the same scenes at the same times on the chosen days."""
    if not slots:
        raise ValueError("Give at least one time with a scene")
    ordered = sorted(slots, key=lambda slot: slot[0])
    return [
        {
            "timeslots": [
                {
                    "start_time": {"kind": "time", "time": {"hour": at.hour, "minute": at.minute, "second": 0}},
                    "target": {"rid": scene_id, "rtype": "scene"},
                }
                for at, scene_id in ordered
            ],
            "recurrence": _days(days),
        }
    ]


# ---- sensors ----


def motion_put(enabled: bool | None, sensitivity: int | None) -> dict[str, Any]:
    body: dict[str, Any] = {}
    if enabled is not None:
        body["enabled"] = enabled
    if sensitivity is not None:
        if sensitivity < 0:
            raise ValueError("The sensitivity cannot be negative")
        body["sensitivity"] = {"sensitivity": int(sensitivity)}
    if not body:
        raise ValueError("Nothing to change")
    return body


# ---- relative steps ----


def light_step(brightness_step: float | None, mirek_step: int | None) -> dict[str, Any]:
    """A change relative to what the light is now, done by the bridge itself (smoother than reading the light and writing a new value)."""
    body: dict[str, Any] = {}
    if brightness_step:
        if not -100 <= brightness_step <= 100:
            raise ValueError("The brightness step is from -100 to 100 percent")
        body["dimming_delta"] = {"action": "up" if brightness_step > 0 else "down", "brightness_delta": abs(float(brightness_step))}
    if mirek_step:
        if not -347 <= mirek_step <= 347:
            raise ValueError("The colour temperature step is from -347 to 347 mirek (347 is the whole range)")
        body["color_temperature_delta"] = {"action": "up" if mirek_step > 0 else "down", "mirek_delta": abs(int(mirek_step))}
    if not body:
        raise ValueError("Give a brightness step or a colour temperature step that is not zero")
    return body


# ---- motion areas and what the lights do when a sync ends ----


def _participants(candidate_ids: list[str]) -> list[dict[str, Any]]:
    if not 3 <= len(candidate_ids) <= 4:
        raise ValueError("A motion area uses three or four devices")
    return [{"resource": {"rid": cid, "rtype": "motion_area_candidate"}} for cid in candidate_ids]


def motion_area_put(name: str | None, enabled: bool | None, candidate_ids: list[str] | None = None) -> dict[str, Any]:
    body: dict[str, Any] = {}
    if name is not None:
        body["name"] = name
    if enabled is not None:
        body["enabled"] = enabled
    if candidate_ids is not None:
        body["participants"] = _participants(candidate_ids)
    if not body:
        raise ValueError("Nothing to change")
    return body


def motion_area_post(name: str, group_id: str, group_type: str, candidate_ids: list[str]) -> dict[str, Any]:
    """A MotionAware area of a room or zone, made from three or four of its lights' ``motion_area_candidate`` services
    (the shape the bridge accepts; the name is at the top level, not in ``metadata``)."""
    if group_type not in ("room", "zone"):
        raise ValueError("A motion area belongs to a room or a zone")
    return {"name": name, "group": {"rid": group_id, "rtype": group_type}, "participants": _participants(candidate_ids)}


def motion_sensitivity_put(level: int) -> dict[str, Any]:
    if level < 0:
        raise ValueError("The sensitivity cannot be negative")
    return {"sensitivity": {"sensitivity": int(level)}}


# The bridge's light level scale: 10000 * log10(lux) + 1. A daylight threshold is a light level below which the area acts.
DARK_THRESHOLD_MAX = 65534
DAYLIGHT_OFFSET = 7000


def daylight_settings(dark_threshold: int | None) -> dict[str, Any]:
    """``settings`` of the Motion Sensor template: act only when it is darker than the threshold. No threshold, no ``settings``."""
    if dark_threshold is None:
        return {}
    if not 0 <= dark_threshold <= DARK_THRESHOLD_MAX:
        raise ValueError(f"The dark threshold is from 0 to {DARK_THRESHOLD_MAX}")
    return {"settings": {"daylight_sensitivity": {"dark_threshold": int(dark_threshold), "offset": DAYLIGHT_OFFSET}}}


MOTION_SENSOR_SCRIPT = "Motion Sensor"
MOTION_SLOTS = (1, 10)


def _slot_start(slot: dict[str, Any]) -> dict[str, Any]:
    """When a slot begins: a time of day, or sunrise or sunset with a number of minutes before (negative) or after."""
    sun = slot.get("sun")
    if sun is None:
        return {"type": "time", "time": {"hour": slot["at"].hour, "minute": slot["at"].minute}}
    if sun not in SUN_POINTS:
        raise ValueError(f"A time is a time of day, sunrise or sunset: {', '.join(START_TYPES)}")
    offset = int(slot.get("offset_minutes") or 0)
    if not -180 <= offset <= 180:
        raise ValueError("Sunrise and sunset can be shifted by up to three hours")
    return {"type": sun, **({"offset": {"minutes": offset}} if offset else {})}


def _slot_order(slot: dict[str, Any]) -> int:
    """Where a slot falls in the day, for putting them in order (sunrise and sunset count as 06:00 and 18:00 here)."""
    if slot.get("sun") is None:
        return slot["at"].hour * 60 + slot["at"].minute
    return (360 if slot["sun"] == "sunrise" else 1080) + int(slot.get("offset_minutes") or 0)


def motion_area_configuration(
    area_id: str, groups: list[tuple[str, str]], slots: list[dict[str, Any]], dark_threshold: int | None
) -> dict[str, Any]:
    """The Motion Sensor template's configuration that makes a MotionAware area control lights: from each start (a time, sunrise or sunset)
    motion recalls a scene (no scene: no lights, which is how a time is left dark) and, when given, no motion for some minutes switches
    the lights off. ``groups`` are (id, "room"|"zone")."""
    if not groups:
        raise ValueError("Give the rooms or the zone whose lights the area controls")
    if not MOTION_SLOTS[0] <= len(slots) <= MOTION_SLOTS[1]:
        raise ValueError(f"An area needs from {MOTION_SLOTS[0]} to {MOTION_SLOTS[1]} times")
    timeslots = []
    for slot in sorted(slots, key=_slot_order):
        scene = slot.get("scene")
        entry: dict[str, Any] = {
            "start_time": _slot_start(slot),
            "on_motion": {"recall_single": [{"action": {"recall": {"rid": scene, "rtype": "scene"}} if scene else "do_nothing"}]},
        }
        minutes = slot.get("off_after_minutes")
        if minutes is not None and scene:
            if not 1 <= minutes <= 60:
                raise ValueError("The lights switch off after 1 to 60 minutes without motion")
            entry["on_no_motion"] = {"after": {"minutes": int(minutes)}, "recall_single": [{"action": "all_off"}]}
        timeslots.append(entry)
    if len({repr(t["start_time"]) for t in timeslots}) != len(timeslots):
        raise ValueError("Two times cannot be the same")
    return {
        "source": {"rid": area_id, "rtype": "motion_area_configuration"},
        "where": [{"group": {"rid": gid, "rtype": gtype}} for gid, gtype in groups],
        "when": {"timeslots": timeslots},
        **daylight_settings(dark_threshold),
    }


STREAMING_END_STATES = ("last_state", "off", "pause", "scene")


def streaming_end_configuration(area_id: str, end_state: str, scene_id: str | None) -> dict[str, Any]:
    """Experimental: only ``last_state`` has been seen on a real bridge. ``off``, ``pause`` and ``scene`` are the app's choices
    (off, pause on the last light, a scene) under guessed names."""
    if end_state not in STREAMING_END_STATES:
        raise ValueError("The end state is last_state, off, pause or scene")
    if (end_state == "scene") != (scene_id is not None):
        raise ValueError("Give a scene when, and only when, the end state is scene")
    configuration: dict[str, Any] = {
        "end_state": end_state,
        "where": [{"group": {"rid": area_id, "rtype": "entertainment_configuration"}}],
    }
    if scene_id is not None:
        configuration["scene"] = {"rid": scene_id, "rtype": "scene"}
    return configuration
