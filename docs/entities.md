# Entities

Each module adds its own entities. Every light or accessory gets a device of its own, named like the Hue one and linked to the bridge's device. Names
below are the entity names; Home Assistant adds the device name in front. Entities of a module that is switched off are not created. See
[modules](manual/modules.md) and [setup](manual/setup.md) for what the module choice and the takeover choice do.

## Bridge module

Entities on the bridge's device:

| Platform | Entity | What it is |
|---|---|---|
| `sensor` | Zigbee channel, Firmware, Update state, Backup status, Authorized apps, Matter fabrics, Home and Away, Device search | Diagnostics of the bridge and what it is doing. |
| `binary_sensor` | One for each internet service the bridge reports | Whether that service is connected. |
| `sensor` | `<name> area` for each entertainment area | Whether the area is streaming, who streams, and the lights in it. It is removed when the area is deleted on the bridge. |
| `switch` | `Automation <name>` for each automation that lives on the bridge; Automatic updates | Turns the automation or the bridge's automatic updating on and off. The automation's attributes are `script`, `status`, `last_error`, `configuration` and `id`. |
| `time` | Automatic update time | When the bridge may update itself. |
| `button` | Check for update, Search for new devices | Start the check or the search. |
| `update` | Bridge firmware | The bridge's firmware, with install. |

Entities on each accessory's device:

| Platform | Entity | What it is |
|---|---|---|
| `update` | Firmware | The device's firmware. |
| `button` | Identify | Makes the device blink. |
| `select` | Power-on behavior | What a light does when power returns. |

## Lights module

| Platform | Entity | What it is |
|---|---|---|
| `light` | One for every Hue light | The Hue integration's light, with all its features, on a Hue Plus device. Adds the attribute `hue_light_id` and the light's setup. |
| `light` | One for every room and zone | The Hue integration's grouped light, with `is_hue_group`, `hue_type`, `hue_scenes`, the lights and `dynamics`. |

The action `hue_plus.play_effect` is registered for these lights.

## Devices module

The Hue integration's own entities, moved onto Hue Plus devices: motion, temperature, light level and contact sensors, batteries, buttons, rotary dials
(`event`), scenes (and their `activate_scene` option, `hue_plus.activate_scene`), motion and light-sensor switches, and the selects of a device. The
sensors include Zigbee connectivity, and the selects include a room or zone's active scene.

## Zones module

| Platform | Entity | What it is |
|---|---|---|
| `light` | `<name> zones` | The whole gradient tube, with the style (`gradient_mode`, `gradient_modes`), the zone colours (`zone_colors`) and the zone entities (`entity_id`). |
| `light` | `<name> zone 1` … `zone n` | One light for every colour zone of a gradient light. |

Actions: `set_style`, `set_effect`, `set_gradient`.

## Spotify sync module

| Platform | Entity | What it is |
|---|---|---|
| `switch` | Spotify sync | Starts and stops the sync. |
| `select` | Intensity, Palette, Style, Area | How the sync plays and on which entertainment area. |
| `number` | Sync brightness, Light delay | The sync's brightness and delay. |
| `sensor` | Now playing | What is playing. |

## Streaming module

Actions only: `stream_colors`, `stop_streaming`, `control_entertainment_area`.

## Hue Play HDMI Sync Box

A sync box is its own entry and has these entities: a Sync switch, Mode, HDMI input and Intensity selects, a Brightness number and an HDMI signal binary
sensor.
