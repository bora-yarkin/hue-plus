# Actions

Written by `scripts/generate_services.py` from the description every action's schema is built from; do not edit it by hand.

Every action is `hue_plus.<name>`. An action of a module that is switched off for a bridge is not available for it. Actions on the bridge are for
administrators; scene and zone actions can be called by any user. Actions that cannot be undone need `confirm: true`. Where an action takes a
light, a room, a zone or a scene it accepts its Hue id, its name, or (for lights) a Home Assistant entity id.

| Action | Module |
|---|---|
| [`get_resources`](#get-resources) | bridge |
| [`timed_effect`](#timed-effect) | bridge |
| [`signal`](#signal) | bridge |
| [`set_power_on`](#set-power-on) | bridge |
| [`set_motion_area`](#set-motion-area) | bridge |
| [`create_motion_area`](#create-motion-area) | bridge |
| [`set_motion_area_lights`](#set-motion-area-lights) | bridge |
| [`delete_motion_area`](#delete-motion-area) | bridge |
| [`set_streaming_end_state`](#set-streaming-end-state) | bridge |
| [`configure_light`](#configure-light) | bridge |
| [`identify`](#identify) | bridge |
| [`set_name`](#set-name) | bridge |
| [`create_scene`](#create-scene) | bridge |
| [`show_scene_still`](#show-scene-still) | bridge |
| [`preview_scene_colors`](#preview-scene-colors) | bridge |
| [`update_scene`](#update-scene) | bridge |
| [`delete_scene`](#delete-scene) | bridge |
| [`set_smart_scene`](#set-smart-scene) | bridge |
| [`create_smart_scene`](#create-smart-scene) | bridge |
| [`delete_smart_scene`](#delete-smart-scene) | bridge |
| [`create_room`](#create-room) | bridge |
| [`update_room`](#update-room) | bridge |
| [`delete_room`](#delete-room) | bridge |
| [`create_zone`](#create-zone) | bridge |
| [`update_zone`](#update-zone) | bridge |
| [`delete_zone`](#delete-zone) | bridge |
| [`create_entertainment_area`](#create-entertainment-area) | bridge |
| [`update_entertainment_area`](#update-entertainment-area) | bridge |
| [`delete_entertainment_area`](#delete-entertainment-area) | bridge |
| [`control_entertainment_area`](#control-entertainment-area) | bridge |
| [`create_automation`](#create-automation) | bridge |
| [`update_automation`](#update-automation) | bridge |
| [`trigger_automation`](#trigger-automation) | bridge |
| [`delete_automation`](#delete-automation) | bridge |
| [`revoke_app`](#revoke-app) | bridge |
| [`configure_bridge`](#configure-bridge) | bridge |
| [`set_auto_update`](#set-auto-update) | bridge |
| [`check_for_update`](#check-for-update) | bridge |
| [`install_bridge_update`](#install-bridge-update) | bridge |
| [`set_home_location`](#set-home-location) | bridge |
| [`set_zigbee_channel`](#set-zigbee-channel) | bridge |
| [`press_link_button`](#press-link-button) | bridge |
| [`search_for_devices`](#search-for-devices) | bridge |
| [`remove_device`](#remove-device) | bridge |
| [`create_routine`](#create-routine) | bridge |
| [`update_routine`](#update-routine) | bridge |
| [`set_button_lights`](#set-button-lights) | bridge |
| [`configure_button`](#configure-button) | bridge |
| [`create_daily_smart_scene`](#create-daily-smart-scene) | bridge |
| [`light_step`](#light-step) | bridge |
| [`configure_sensor`](#configure-sensor) | bridge |
| [`set_sensor_enabled`](#set-sensor-enabled) | bridge |
| [`remove_matter_fabric`](#remove-matter-fabric) | bridge |
| [`raw_request`](#raw-request) | bridge |
| [`set_style`](#set-style) | zones |
| [`set_effect`](#set-effect) | zones |
| [`set_gradient`](#set-gradient) | zones |
| [`import_hue_scene`](#import-hue-scene) | scene_import |
| [`stream_colors`](#stream-colors) | streaming |
| [`stop_streaming`](#stop-streaming) | streaming |
| [`activate_scene`](#activate-scene) | entities |
| [`play_effect`](#play-effect) | entities |

## get-resources

`hue_plus.get_resources` (bridge)

Returns what the bridge holds: authorized apps, automations and their templates, rooms, zones, scenes, smart scenes, entertainment areas, Matter fabrics, devices, firmware and bridge status.

| Field | Required | Type | What it is |
|---|---|---|---|
| `kinds` | no | a list of the options | What to return. Everything when empty. (options: `apps`, `automations`, `automation_templates`, `rooms`, `zones`, `scenes`, `lights`, `smart_scenes`, `entertainment_areas`, `matter_fabrics`, `accessories`, `home_and_away`, `motion_sensors`, `motion_areas`, `supported_resources`, `devices`, `firmware`, `bridge`, `controls`) |

## timed-effect

`hue_plus.timed_effect` (bridge)

Starts a sunrise or sunset on a light: it fades over the duration. Use no_effect to stop one.

| Field | Required | Type | What it is |
|---|---|---|---|
| `light` | yes | text | The light: its Hue id, the name of its device, or its Home Assistant entity. (example `Floor Light L`) |
| `effect` | yes | one of the options | The effect. (options: `sunrise`, `sunset`, `no_effect`) |
| `duration` | no | number | How long it takes, in seconds (not needed for no_effect). (example `900`) |

## signal

`hue_plus.signal` (bridge)

Makes a light signal: it blinks for a while and then goes back to what it was doing.

| Field | Required | Type | What it is |
|---|---|---|---|
| `light` | yes | text | The light: its Hue id, the name of its device, or its Home Assistant entity. (example `Floor Light L`) |
| `signal` | yes | one of the options | The kind of signal. (options: `on_off`, `on_off_color`, `alternating`, `no_signal`) |
| `duration` | no | number | How long, in seconds. (default `5`) |
| `colors_xy` | no | list of [x, y] pairs | One or two colours as [x, y] pairs, for the signals that use colours. (example `[[0.7, 0.3], [0.2, 0.2]]`) |

## set-power-on

`hue_plus.set_power_on` (bridge)

Sets what a light does when it gets power: safety (a warm white), powerfail (back to how it was), last_on_state, or custom with the state to switch on with.

| Field | Required | Type | What it is |
|---|---|---|---|
| `light` | yes | text | The light: its Hue id, the name of its device, or its Home Assistant entity. (example `Floor Light L`) |
| `preset` | yes | one of the options | The behaviour. (options: `safety`, `powerfail`, `last_on_state`, `custom`) |
| `on` | no | one of the options | For custom: switch on, toggle, or keep the previous state. (options: `on`, `toggle`, `previous`) |
| `brightness` | no | number | For custom: the brightness in percent. |
| `color_temperature_kelvin` | no | number | For custom: a white temperature in kelvin. |
| `color_xy` | no | one [x, y] pair | For custom: a colour as an [x, y] pair. |

## set-motion-area

`hue_plus.set_motion_area` (bridge)

Switches a MotionAware area on or off, renames it, or sets how sensitive it is. A MotionAware area uses the lights themselves as a motion sensor (Bridge Pro).

| Field | Required | Type | What it is |
|---|---|---|---|
| `area` | yes | text | The motion area (id or name). |
| `enabled` | no | true or false | On or off. |
| `name` | no | text | A new name. |
| `lights` | no | list of texts | The devices that sense motion from now on (three or four; names, ids or device ids). |
| `sensitivity` | no | whole number | How sensitive it is, from 0 (the least) to the area's own maximum (4 on the bridge it was tried on). (0 to 4) |

## create-motion-area

`hue_plus.create_motion_area` (bridge)

Creates a MotionAware area from three or four lights of a room or zone. A new area still has to be calibrated before it senses motion (see the Hue app).

| Field | Required | Type | What it is |
|---|---|---|---|
| `name` | yes | text | The name. |
| `group` | yes | text | The room or zone (id or name). |
| `group_type` | no | one of the options | Room or zone. (options: `room`, `zone`; default `"room"`) |
| `lights` | yes | list of texts | The lights (names, ids or device ids), three or four. |

## set-motion-area-lights

`hue_plus.set_motion_area_lights` (bridge)

Sets what a MotionAware area does when it senses motion: from each time, motion recalls a scene and, after some minutes without motion, the lights go off. Replaces what was set before.

| Field | Required | Type | What it is |
|---|---|---|---|
| `area` | yes | text | The motion area (id or name). |
| `groups` | yes | list of texts | The rooms (up to three) or the one zone whose lights it controls (ids or names). |
| `slots` | yes | data | The times: a list. Each has a time (like 07:00) or a sun (sunrise or sunset, with offset_minutes before or after), and may have a scene (a name or id) and off_after_minutes. Leave off_after_minutes out to leave the lights on, and the scene out to leave them alone. |
| `dark_threshold` | no | whole number | Act only when it is darker than this light level (0 to 65534). Leave out to act in daylight too. (0 to 65534) |
| `enabled` | no | true or false | Whether it runs. |

## delete-motion-area

`hue_plus.delete_motion_area` (bridge)

Deletes a motion area.

| Field | Required | Type | What it is |
|---|---|---|---|
| `area` | yes | text | The motion area (id or name). |
| `confirm` | yes | true or false | Must be true: this cannot be undone. |

## set-streaming-end-state

`hue_plus.set_streaming_end_state` (bridge)

Experimental. Sets what the lights of an entertainment area do when a sync stops: back to the last state, off, stay as they are (pause), or a scene. Only last_state has been seen on a real bridge; the other names are guesses.

| Field | Required | Type | What it is |
|---|---|---|---|
| `area` | yes | text | The entertainment area (id or name). |
| `end_state` | yes | one of the options | What happens. (options: `last_state`, `off`, `pause`, `scene`) |
| `scene` | no | text | For scene: the scene (id or name). |

## configure-light

`hue_plus.configure_light` (bridge)

Experimental. Sets what a light is for (decorative, functional or mixed, as in the Hue app) and, for a gradient light, which way it is mounted. Not yet tried on a real bridge.

| Field | Required | Type | What it is |
|---|---|---|---|
| `light` | yes | text | The light: its Hue id, the name of its device, or its Home Assistant entity. (example `Floor Light L`) |
| `function` | no | one of the options | What the light is for. (options: `decorative`, `functional`, `mixed`) |
| `gradient_orientation` | no | one of the options | A gradient light's mounting direction. (options: `horizontal`, `vertical`) |
| `gradient_order` | no | one of the options | A gradient light's segment order. (options: `forward`, `reversed`) |

## identify

`hue_plus.identify` (bridge)

Makes a light flash briefly so you can see which one it is.

| Field | Required | Type | What it is |
|---|---|---|---|
| `light` | yes | text | The light: its Hue id, the name of its device, or its Home Assistant entity. (example `Floor Light L`) |

## set-name

`hue_plus.set_name` (bridge)

Renames a light, device, room, zone, scene, entertainment area or automation. For a light, room or zone it can also set the icon type.

| Field | Required | Type | What it is |
|---|---|---|---|
| `resource` | yes | one of the options | What to rename. (options: `light`, `device`, `room`, `zone`, `scene`, `entertainment_area`, `automation`) |
| `id` | yes | text | Its id or name. |
| `name` | no | text | The new name. |
| `archetype` | no | text | The icon type, for example bedroom or floor_shade. |

## create-scene

`hue_plus.create_scene` (bridge)

Creates a scene for a room or zone. Without actions it records how the lights in it look right now.

| Field | Required | Type | What it is |
|---|---|---|---|
| `name` | yes | text | The scene's name. |
| `group` | yes | text | The room or zone (id or name). |
| `group_type` | no | one of the options | Room or zone. (options: `room`, `zone`; default `"room"`) |
| `lights` | no | list of texts | Only these lights (names or ids). All lights of the group when empty. |
| `actions` | no | data | The scene's actions as the bridge writes them, instead of recording the current look. |
| `speed` | no | number | How fast a dynamic scene moves, from 0 to 1. |
| `auto_dynamic` | no | true or false | Whether it starts moving when recalled. |

## show-scene-still

`hue_plus.show_scene_still` (bridge)

Shows a scene on its lights without its colours moving, also a scene that starts moving by itself.

| Field | Required | Type | What it is |
|---|---|---|---|
| `scene` | yes | text | The scene (id or name). |

## preview-scene-colors

`hue_plus.preview_scene_colors` (bridge)

Gives a moving scene's colours out to its lights again at once, without changing the scene.

| Field | Required | Type | What it is |
|---|---|---|---|
| `scene` | yes | text | The scene (id or name). |
| `mode` | no | one of the options | Mix them, or the palette's own order. (options: `shuffle`, `reset`; default `"shuffle"`) |
| `lights` | no | list of texts | Only these lights (names or ids), mixed: those that are on get a colour, or the effect the scene came with. |

## update-scene

`hue_plus.update_scene` (bridge)

Changes a scene: its name, speed, whether it starts moving, or its actions.

| Field | Required | Type | What it is |
|---|---|---|---|
| `scene` | yes | text | The scene (id or name). |
| `name` | no | text | A new name. |
| `speed` | no | number | From 0 to 1. |
| `auto_dynamic` | no | true or false | Whether it starts moving when recalled. |
| `actions` | no | data | New actions as the bridge writes them. |
| `lights` | no | data | The lights the scene should have, as a list of light ids (only lights of its own room or zone): one it had keeps what it does, one added gets a colour of the palette of a moving scene (else how it looks now), one left out is dropped. With record_current every light of the list is recorded as it looks now. |
| `recolor` | no | one of the options | Gives the palette of a moving scene out again to the lights it has: shuffle mixes the colours (the Hue app's Colors button), reset hands them out in the palette's order at its own brightness (Reset scene). (options: `shuffle`, `reset`) |
| `record_current` | no | true or false | Records how the scene's lights look right now as its actions (after adjusting them), instead of giving actions. |

## delete-scene

`hue_plus.delete_scene` (bridge)

Deletes a scene from the bridge.

| Field | Required | Type | What it is |
|---|---|---|---|
| `scene` | yes | text | The scene (id or name). |
| `confirm` | yes | true or false | Must be true: this cannot be undone. |

## set-smart-scene

`hue_plus.set_smart_scene` (bridge)

Turns a smart scene (a scene that changes with the time of day) on or off.

| Field | Required | Type | What it is |
|---|---|---|---|
| `smart_scene` | yes | text | The smart scene (id or name). |
| `action` | yes | one of the options | Activate or deactivate. (options: `activate`, `deactivate`) |

## create-smart-scene

`hue_plus.create_smart_scene` (bridge)

Creates a smart scene. The week's time slots are passed to the bridge as they are.

| Field | Required | Type | What it is |
|---|---|---|---|
| `name` | yes | text | The name. |
| `group` | yes | text | The room or zone. |
| `group_type` | no | one of the options | Room or zone. (options: `room`, `zone`; default `"room"`) |
| `week_timeslots` | yes | data | The time slots as the bridge writes them. |

## delete-smart-scene

`hue_plus.delete_smart_scene` (bridge)

Deletes a smart scene.

| Field | Required | Type | What it is |
|---|---|---|---|
| `smart_scene` | yes | text | The smart scene (id or name). |
| `confirm` | yes | true or false | Must be true: this cannot be undone. |

## create-room

`hue_plus.create_room` (bridge)

Creates a room. A room holds devices; a device can be in one room only.

| Field | Required | Type | What it is |
|---|---|---|---|
| `name` | yes | text | The name. |
| `archetype` | no | text | The icon type, for example bedroom. |
| `members` | no | list of texts | The devices (names or ids). |

## update-room

`hue_plus.update_room` (bridge)

Renames a room, changes its icon type, or replaces the devices in it.

| Field | Required | Type | What it is |
|---|---|---|---|
| `room` | yes | text | The room (id or name). |
| `name` | no | text | A new name. |
| `archetype` | no | text | A new icon type. |
| `members` | no | list of texts | The devices in it from now on (names or ids). |

## delete-room

`hue_plus.delete_room` (bridge)

Deletes a room. Its lights stay on the bridge, unassigned.

| Field | Required | Type | What it is |
|---|---|---|---|
| `room` | yes | text | The room (id or name). |
| `confirm` | yes | true or false | Must be true: this cannot be undone. |

## create-zone

`hue_plus.create_zone` (bridge)

Creates a zone. A zone holds lights, and a light can be in several zones.

| Field | Required | Type | What it is |
|---|---|---|---|
| `name` | yes | text | The name. |
| `archetype` | no | text | The icon type. |
| `members` | no | list of texts | The lights (names or ids). |

## update-zone

`hue_plus.update_zone` (bridge)

Renames a zone, changes its icon type, or replaces the lights in it.

| Field | Required | Type | What it is |
|---|---|---|---|
| `zone` | yes | text | The zone (id or name). |
| `name` | no | text | A new name. |
| `archetype` | no | text | A new icon type. |
| `members` | no | list of texts | The lights in it from now on (names or ids). |

## delete-zone

`hue_plus.delete_zone` (bridge)

Deletes a zone.

| Field | Required | Type | What it is |
|---|---|---|---|
| `zone` | yes | text | The zone (id or name). |
| `confirm` | yes | true or false | Must be true: this cannot be undone. |

## create-entertainment-area

`hue_plus.create_entertainment_area` (bridge)

Creates an entertainment area: the lights that take part in music, screen or game sync and where they stand.

| Field | Required | Type | What it is |
|---|---|---|---|
| `name` | yes | text | The name. |
| `area_type` | yes | one of the options | What it is for. (options: `music`, `screen`, `monitor`, `3dspace`, `other`) |
| `lights` | yes | list of objects | The lights with their positions from -1 to 1, as a list of items with light, x, y and z. (example `[{light: Bed Light, x: 0, y: 1, z: 0}]`) |

## update-entertainment-area

`hue_plus.update_entertainment_area` (bridge)

Renames an entertainment area, changes its type, or replaces its lights and positions.

| Field | Required | Type | What it is |
|---|---|---|---|
| `area` | yes | text | The area (id or name). |
| `name` | no | text | A new name. |
| `area_type` | no | one of the options | A new type. (options: `music`, `screen`, `monitor`, `3dspace`, `other`) |
| `lights` | no | list of objects | The lights with their positions, as a list of items with light, x, y and z (and balance, the brightness balance, more than 0; positions, every position of a strip or tube as a list of x, y and z; it stays as it is when left out). A light that stays keeps its balance and the other positions of its segments. |
| `performance` | no | one of the options | Who streams: the bridge picks (auto) or one light does (manual). Experimental. (options: `auto`, `manual`) |
| `performance_light` | no | text | The light that streams, for manual performance. |

## delete-entertainment-area

`hue_plus.delete_entertainment_area` (bridge)

Deletes an entertainment area.

| Field | Required | Type | What it is |
|---|---|---|---|
| `area` | yes | text | The area (id or name). |
| `confirm` | yes | true or false | Must be true: this cannot be undone. |

## control-entertainment-area

`hue_plus.control_entertainment_area` (bridge)

Starts or stops streaming to an entertainment area from Home Assistant's own connection.

| Field | Required | Type | What it is |
|---|---|---|---|
| `area` | yes | text | The area (id or name). |
| `action` | yes | one of the options | Start or stop. (options: `start`, `stop`) |

## create-automation

`hue_plus.create_automation` (bridge)

Creates a Hue automation on the bridge from a template (see automation_templates in get_resources).

| Field | Required | Type | What it is |
|---|---|---|---|
| `template` | yes | text | The template (id or name). |
| `name` | yes | text | The automation's name. |
| `configuration` | yes | data | Its configuration, as the template's schema describes. |
| `enabled` | no | true or false | Whether it is on. (default `true`) |

## update-automation

`hue_plus.update_automation` (bridge)

Changes a Hue automation: name, configuration or whether it is on.

| Field | Required | Type | What it is |
|---|---|---|---|
| `automation` | yes | text | The automation (id or name). |
| `name` | no | text | A new name. |
| `configuration` | no | data | A new configuration. |
| `enabled` | no | true or false | Turn it on or off. |

## trigger-automation

`hue_plus.trigger_automation` (bridge)

The play button of the Hue app: starts or stops a wake up, go to sleep, timer or mimic presence automation. It works whether or not the automation is switched on, which is how a Go to sleep or a timer that only starts by hand is used.

| Field | Required | Type | What it is |
|---|---|---|---|
| `automation` | yes | text | The automation (id or name). |
| `action` | yes | one of the options | Start or stop it. (options: `start`, `stop`) |

## delete-automation

`hue_plus.delete_automation` (bridge)

Deletes a Hue automation from the bridge.

| Field | Required | Type | What it is |
|---|---|---|---|
| `automation` | yes | text | The automation (id or name). |
| `confirm` | yes | true or false | Must be true: this cannot be undone. |

## revoke-app

`hue_plus.revoke_app` (bridge)

Takes an authorized app's key away so it can no longer use the bridge. Find the id in the apps of get_resources. Home Assistant's own key cannot be revoked here.

| Field | Required | Type | What it is |
|---|---|---|---|
| `app` | yes | text | The app's id from get_resources. |
| `confirm` | yes | true or false | Must be true: this cannot be undone. |

## configure-bridge

`hue_plus.configure_bridge` (bridge)

Changes the bridge's name or time zone.

| Field | Required | Type | What it is |
|---|---|---|---|
| `name` | no | text | A new name. |
| `time_zone` | no | text | A time zone such as Europe/Istanbul. |

## set-auto-update

`hue_plus.set_auto_update` (bridge)

Sets whether the bridge installs updates by itself, and at what time of day.

| Field | Required | Type | What it is |
|---|---|---|---|
| `enabled` | no | true or false | Install updates automatically. |
| `time` | no | time | The time of day. |

## check-for-update

`hue_plus.check_for_update` (bridge)

Makes the bridge check for a new firmware version now.

No fields.

## install-bridge-update

`hue_plus.install_bridge_update` (bridge)

Installs a bridge firmware update that is ready. The bridge restarts, and lights stay as they are.

| Field | Required | Type | What it is |
|---|---|---|---|
| `confirm` | yes | true or false | Must be true: this cannot be undone. |

## set-home-location

`hue_plus.set_home_location` (bridge)

Sets the bridge's home location. Sunrise and sunset, Coming home at night and the bridge's other location-based automations need it. The menu's button gives it Home Assistant's own home location.

| Field | Required | Type | What it is |
|---|---|---|---|
| `latitude` | yes | number | Degrees north, from -90 to 90. |
| `longitude` | yes | number | Degrees east, from -180 to 180. |

## set-zigbee-channel

`hue_plus.set_zigbee_channel` (bridge)

Changes the Zigbee channel of the bridge. Every light and accessory has to find the bridge again, and some may not.

| Field | Required | Type | What it is |
|---|---|---|---|
| `channel` | yes | whole number | A channel from 11 to 26 (11, 15, 20 and 25 are the ones that avoid Wi-Fi). |
| `confirm` | yes | true or false | Must be true: this cannot be undone. |

## press-link-button

`hue_plus.press_link_button` (bridge)

Opens the bridge for new apps for about 30 seconds, as pressing its button does.

| Field | Required | Type | What it is |
|---|---|---|---|
| `confirm` | yes | true or false | Must be true: this cannot be undone. |

## search-for-devices

`hue_plus.search_for_devices` (bridge)

Makes the bridge search for new lights and accessories for about 40 seconds.

| Field | Required | Type | What it is |
|---|---|---|---|
| `allow_default_link_key` | no | true or false | Also accept devices that use the default Zigbee key (older lights). |

## remove-device

`hue_plus.remove_device` (bridge)

Removes a light or accessory from the bridge. It has to be reset before it can be added again.

| Field | Required | Type | What it is |
|---|---|---|---|
| `device` | no | text | The device (id; a name only when no other device has it). |
| `light` | no | text | Or the light by its id: its device is removed. Lights of different rooms can have the same name, so give an id. |
| `confirm` | yes | true or false | Must be true: this cannot be undone. |

## create-routine

`hue_plus.create_routine` (bridge)

Makes a routine for a room or zone from the bridge's own template. Wake-up fades the lights up, go-to-sleep fades them out and turns them off, a timer recalls a scene after a while, a schedule recalls a scene at a time (optionally until another time, optionally at randomised times), coming home recalls a scene when you arrive (optionally only between two times; needs Home and Away), leaving home turns the lights off when everyone leaves, the smoke alarm template lights the room when a smoke alarm sounds.

| Field | Required | Type | What it is |
|---|---|---|---|
| `routine` | yes | one of the options | The kind of routine. (options: `wake_up`, `go_to_sleep`, `timer`, `schedule`, `coming_home`, `leaving_home`, `smoke_alarm`, `mimic_presence`) |
| `name` | yes | text | The routine's name. |
| `group` | no | text | The room or zone (id or name). Give this or targets. |
| `group_type` | no | one of the options | Room or zone. (options: `room`, `zone`; default `"room"`) |
| `targets` | no | data | The lights, as a list with one entry for each room, zone or the whole home: group (the room or zone), group_type (room, zone or home) and, to choose only some of its lights, lights (a list). The whole home is an entry with group_type home alone. Use this instead of group. |
| `time` | no | time | The time of day (wake-up, go-to-sleep and schedule), or the time coming home starts. |
| `until` | no | time | Schedule: the time it ends. Coming home: the time it stops (give both or neither). |
| `repeat` | no | true or false | Wake-up: repeat on the days (the default). Off runs it once, the next time it is that time. (default `true`) |
| `days` | no | a list of the options | The days. Every day when empty. (options: `monday`, `tuesday`, `wednesday`, `thursday`, `friday`, `saturday`, `sunday`) |
| `minutes` | no | number | How long the fade or the timer takes, in minutes (a fade: 15 for wake-up and 30 for go-to-sleep when empty). |
| `end_brightness` | no | number | Wake-up: the brightness it ends on, 1 to 100. (default `100`) |
| `style` | no | one of the options | Wake-up: sunrise or basic (a plain fade). Go-to-sleep: sunset or basic. (options: `sunrise`, `sunset`, `basic`) |
| `turn_off_after_minutes` | no | whole number | Wake-up: switch the lights off this many minutes after it ends. (1 to 240) |
| `randomize_minutes` | no | whole number | Schedule: shift the times by up to this many minutes. (1 to 120) |
| `scene` | no | text | Timer, schedule and coming home: the scene to recall (id or name). |
| `end_state` | no | one of the options | Go to sleep: what the lights end on (turn_off, minimum_brightness, nightlight). Mimic presence: do_nothing or turn_off. (options: `turn_off`, `minimum_brightness`, `nightlight`, `do_nothing`) |
| `mode` | no | one of the options | Mimic presence: 24h is all day, nighttime only when it is dark. (options: `24h`, `nighttime`) |
| `excluded_lights` | no | one of the options | Mimic presence: what happens to the lights of the rooms that are not chosen. (options: `do_nothing`, `turn_off`) |
| `when_type` | no | one of the options | Coming home: always, or only at night (needs the bridge's home location). (options: `always`, `nighttime`) |
| `start_type` | no | one of the options | Schedule: start at a time of day, at sunrise or at sunset (those need the bridge's home location). (options: `time`, `sunrise`, `sunset`) |
| `until_type` | no | one of the options | Schedule: end at a time of day, at sunrise or at sunset. (options: `time`, `sunrise`, `sunset`) |
| `action` | no | one of the options | Schedule: recall a scene, or switch the lights on or off. (options: `scene`, `on`, `off`; default `"scene"`) |
| `enabled` | no | true or false | Whether it runs. (default `true`) |

## update-routine

`hue_plus.update_routine` (bridge)

Changes a routine made from the bridge's wake-up, go-to-sleep, timer, schedule, coming home, leaving home or smoke alarm template. The settings are written again, so give all of them.

| Field | Required | Type | What it is |
|---|---|---|---|
| `automation` | yes | text | The routine (id or name). |
| `name` | no | text | A new name. |
| `group` | no | text | The room or zone (id or name). Give this or targets. |
| `group_type` | no | one of the options | Room or zone. (options: `room`, `zone`; default `"room"`) |
| `targets` | no | data | The lights, as a list with one entry for each room, zone or the whole home: group (the room or zone), group_type (room, zone or home) and, to choose only some of its lights, lights (a list). The whole home is an entry with group_type home alone. Use this instead of group. |
| `time` | no | time | The time of day (wake-up, go-to-sleep and schedule), or the time coming home starts. |
| `until` | no | time | Schedule: the time it ends. Coming home: the time it stops (give both or neither). |
| `repeat` | no | true or false | Wake-up: repeat on the days (the default). Off runs it once, the next time it is that time. (default `true`) |
| `days` | no | a list of the options | The days. Every day when empty. (options: `monday`, `tuesday`, `wednesday`, `thursday`, `friday`, `saturday`, `sunday`) |
| `minutes` | no | number | How long the fade or the timer takes, in minutes (a fade: 15 for wake-up and 30 for go-to-sleep when empty). |
| `end_brightness` | no | number | Wake-up: the brightness it ends on, 1 to 100. |
| `style` | no | one of the options | Wake-up: sunrise or basic (a plain fade). Go-to-sleep: sunset or basic. (options: `sunrise`, `sunset`, `basic`) |
| `turn_off_after_minutes` | no | whole number | Wake-up: switch the lights off this many minutes after it ends. (1 to 240) |
| `randomize_minutes` | no | whole number | Schedule: shift the times by up to this many minutes. (1 to 120) |
| `scene` | no | text | Timer, schedule and coming home: the scene to recall (id or name). |
| `end_state` | no | one of the options | Go to sleep: what the lights end on (turn_off, minimum_brightness, nightlight). Mimic presence: do_nothing or turn_off. (options: `turn_off`, `minimum_brightness`, `nightlight`, `do_nothing`) |
| `mode` | no | one of the options | Mimic presence: 24h is all day, nighttime only when it is dark. (options: `24h`, `nighttime`) |
| `excluded_lights` | no | one of the options | Mimic presence: what happens to the lights of the rooms that are not chosen. (options: `do_nothing`, `turn_off`) |
| `when_type` | no | one of the options | Coming home: always, or only at night (needs the bridge's home location). (options: `always`, `nighttime`) |
| `start_type` | no | one of the options | Schedule: start at a time of day, at sunrise or at sunset (those need the bridge's home location). (options: `time`, `sunrise`, `sunset`) |
| `until_type` | no | one of the options | Schedule: end at a time of day, at sunrise or at sunset. (options: `time`, `sunrise`, `sunset`) |
| `action` | no | one of the options | Schedule: recall a scene, or switch the lights on or off. (options: `scene`, `on`, `off`; default `"scene"`) |
| `enabled` | no | true or false | Whether it runs. |

## set-button-lights

`hue_plus.set_button_lights` (bridge)

Sets the room or zone one button of a dimmer, smart button or tap switch acts on (the Hue app's Selected lights). What its presses do stays as it is. Not tried on a real switch.

| Field | Required | Type | What it is |
|---|---|---|---|
| `accessory` | yes | text | The accessory (id or name). (example `Hue dimmer switch 1`) |
| `button` | yes | whole number | The button's number on the accessory. (1 to 8) |
| `group` | no | text | The room or zone (id or name). Give this or targets. |
| `group_type` | no | one of the options | Whether it is a room or a zone. (options: `room`, `zone`; default `"room"`) |
| `targets` | no | data | The lights, as a list with one entry for each room, zone or the whole home: group (the room or zone), group_type (room, zone or home) and, to choose only some of its lights, lights (a list). The whole home is an entry with group_type home alone. Use this instead of group. |

## configure-button

`hue_plus.configure_button` (bridge)

Sets what one press of one button of a dimmer, smart button or tap switch does. The button must already have an action set up in the Hue app.

| Field | Required | Type | What it is |
|---|---|---|---|
| `accessory` | yes | text | The accessory (id or name). (example `Hue dimmer switch 1`) |
| `button` | yes | whole number | The button's number on the accessory. (1 to 8) |
| `press` | yes | one of the options | Which press. (options: `short`, `long`, `repeat`) |
| `action` | yes | one of the options | What it does: dim up or down, turn the lights off (all_off) or the entire home off (home_off), do nothing, recall one scene, cycle through several scenes, or a time-based light. (options: `dim_up`, `dim_down`, `all_off`, `home_off`, `do_nothing`, `scene`, `scene_cycle`, `time_based`) |
| `scene` | no | text | For scene: the scene to recall (id or name). |
| `scenes` | no | data | For scene_cycle: the scenes in the order of the presses, as a list of ids or names (2 to 10). |
| `slots` | no | data | For time_based: the times and scenes, as a list of items with "time" (for example 07:00) and "scene". Left out: the Hue app's own schedule (07:00 Energize, 10:00 Concentrate, 17:00 Read, 20:00 Relax, 23:00 Nightlight) from the scenes of the button's room. |
| `repeat_timeout` | no | whole number | For scene_cycle and time_based: seconds after which the next press starts again (1 to 10). (1 to 10) |
| `with_off` | no | true or false | For scene, scene_cycle and time_based: smart on/off, the next press after the last turns the lights off. (default `false`) |

## create-daily-smart-scene

`hue_plus.create_daily_smart_scene` (bridge)

Makes a smart scene that changes through the day, for example a bright scene in the morning and a warm one in the evening, the same on the days you choose. Not yet tried on a real bridge.

| Field | Required | Type | What it is |
|---|---|---|---|
| `name` | yes | text | The smart scene's name. |
| `group` | yes | text | The room or zone (id or name). |
| `group_type` | no | one of the options | Room or zone. (options: `room`, `zone`; default `"room"`) |
| `slots` | yes | data | The times and scenes: a list of items, each with "time" (for example 07:00) and "scene" (a scene name or id). |
| `days` | no | a list of the options | The days. Every day when empty. (options: `monday`, `tuesday`, `wednesday`, `thursday`, `friday`, `saturday`, `sunday`) |

## light-step

`hue_plus.light_step` (bridge)

Makes lights brighter or dimmer, warmer or cooler, by a step from where they are now. The bridge does the arithmetic, so it is smooth and several presses in a row add up.

| Field | Required | Type | What it is |
|---|---|---|---|
| `lights` | yes | list of texts | The lights (ids, names or entities). |
| `brightness_step` | no | number | Percent brighter (positive) or dimmer (negative), from -100 to 100. |
| `mirek_step` | no | whole number | Warmer (positive) or cooler (negative) in mirek, up to 347 (the whole range). A higher mirek is a warmer white. (-347 to 347) |

## configure-sensor

`hue_plus.configure_sensor` (bridge)

Turns a motion sensor on or off and sets how sensitive it is. Experimental: not tried on a real sensor.

| Field | Required | Type | What it is |
|---|---|---|---|
| `sensor` | yes | text | The motion sensor (id or the name of its device). |
| `enabled` | no | true or false | On or off. |
| `sensitivity` | no | whole number | How sensitive, from 0 up to the sensor's maximum. (0 to 10) |

## set-sensor-enabled

`hue_plus.set_sensor_enabled` (bridge)

Turns what a device senses (contact, motion, temperature and so on) on or off, as the switch on its tile in the Hue app does.

| Field | Required | Type | What it is |
|---|---|---|---|
| `device` | yes | text | The device (id or name). |
| `enabled` | yes | true or false | On or off. |
| `service` | no | one of the options | Which of its senses; its main one when empty. (options: `contact`, `motion`, `camera_motion`, `temperature`, `light_level`, `button`, `relative_rotary`, `bell_button`, `tamper`) |

## remove-matter-fabric

`hue_plus.remove_matter_fabric` (bridge)

Disconnects a Matter ecosystem (see matter_fabrics in get_resources).

| Field | Required | Type | What it is |
|---|---|---|---|
| `fabric` | yes | text | The fabric (id or label). |
| `confirm` | yes | true or false | Must be true: this cannot be undone. |

## raw-request

`hue_plus.raw_request` (bridge)

A request to the bridge's v2 API as it is, for what has no service of its own. Anything but GET needs confirm.

| Field | Required | Type | What it is |
|---|---|---|---|
| `resource` | yes | one of the options | The resource. (options: `behavior_instance`, `behavior_script`, `behavior_script_formula`, `bell_button`, `bridge`, `bridge_home`, `button`, `camera_motion`, `clip`, `contact`, `convenience_area_motion`, `device`, `device_power`, `device_software_update`, `entertainment`, `entertainment_configuration`, `geofence_client`, `geolocation`, `grouped_light`, `grouped_light_level`, `grouped_motion`, `light`, `light_level`, `matter`, `matter_fabric`, `motion`, `motion_area_candidate`, `motion_area_configuration`, `power_output_configuration`, `private_group`, `private_scene`, `relative_rotary`, `room`, `scene`, `security_area_motion`, `service_group`, `smart_scene`, `sonos`, `sonos_connectivity`, `speaker`, `switch_input_configuration`, `tamper`, `temperature`, `zgp_connectivity`, `zigbee_connectivity`, `zigbee_device_discovery`, `zone`) |
| `id` | no | text | The resource's id. |
| `method` | no | one of the options | The method. (options: `GET`, `PUT`, `POST`, `DELETE`; default `"GET"`) |
| `body` | no | data | The request body. |
| `confirm` | no | true or false | Must be true for anything but GET. |

## set-style

`hue_plus.set_style` (zones)

Sets the style of a gradient light (the Hue app's Linear, Mirrored, Scattered and Segmented) and/or turns its zones around. The colours are kept as far as the new style has room for them.

| Field | Required | Type | What it is |
|---|---|---|---|
| `light` | yes | text | The gradient light: its Hue id, or the entity of its zones light. (example `light.bed_light_zones`) |
| `style` | no | one of the options | The style. (options: `linear`, `mirrored`, `scattered`, `segmented`) |
| `flip` | no | true or false | Turn the zones around (the first zone becomes the last). (default `false`) |

## set-effect

`hue_plus.set_effect` (zones)

Starts one of the lights' own effects with a colour and speed of your choice, as the Hue app does when you run the underwater effect in yellow.

| Field | Required | Type | What it is |
|---|---|---|---|
| `lights` | yes | list of texts | The lights (Hue ids or light entities). |
| `effect` | yes | text | The effect, for example candle, fireplace, prism, sparkle or no_effect. |
| `hs_color` | no | data | A colour as [hue, saturation]. Not together with kelvin. (example `[30, 80]`) |
| `kelvin` | no | number | A white temperature in kelvin. Not together with hs_color. |
| `speed` | no | number | How fast the effect moves, from 0 to 1. |

## set-gradient

`hue_plus.set_gradient` (zones)

Writes the colour points of a gradient light. The points it had before are saved to a file in the configuration folder first, so the change can be put back.

| Field | Required | Type | What it is |
|---|---|---|---|
| `light` | yes | text | The gradient light: its Hue id, or the entity of its zones light. (example `light.bed_light_zones`) |
| `points` | yes | list of [x, y] pairs | The points as [x, y] colours, from the start of the light to its end. (example `[[0.7, 0.3], [0.2, 0.2]]`) |
| `mode` | no | text | The gradient mode, one of those the light offers. |

## import-hue-scene

`hue_plus.import_hue_scene` (scene_import)

Reads the palette, speed and lights of a Hue scene so that it can be saved as a live scene, and what it sets each light to so that it can be saved as a classic one. Reads only; nothing is written to the bridge.

| Field | Required | Type | What it is |
|---|---|---|---|
| `entity_id` | yes | text | The Hue scene entity. (example `scene.bedroom_arctic_aurora`) |

## stream-colors

`hue_plus.stream_colors` (streaming)

Experimental. Streams colours straight to the lights of an entertainment area (no scene, no delay), for a number of seconds. Needs the streaming module and a registration with the bridge. The area cannot be used by another sync at the same time.

| Field | Required | Type | What it is |
|---|---|---|---|
| `area` | yes | text | The entertainment area (id or name). (example `TV`) |
| `colors` | yes | data | One [red, green, blue] colour for every light of the area, or one per light in the order of the area's channels. (example `[[255, 0, 0], [0, 0, 255]]`) |
| `duration` | no | number | How long, in seconds (up to 3600). (default `10`) |

## stop-streaming

`hue_plus.stop_streaming` (streaming)

Experimental. Stops the stream to an entertainment area, or to all of them.

| Field | Required | Type | What it is |
|---|---|---|---|
| `area` | no | text | The entertainment area (id or name). All when empty. |

## activate-scene

`hue_plus.activate_scene` (entities)

Starts a Hue scene with the options the scene's turn on action does not have: live (dynamic) at a speed, a brightness and a fade time. These are the options of the Hue integration's action of the same name.

Target: entity {"integration": "hue_plus", "domain": "scene"}

| Field | Required | Type | What it is |
|---|---|---|---|
| `dynamic` | no | true or false | Play the scene live, its colours keep moving, instead of showing it as a still picture. (default `false`) |
| `speed` | no | whole number | How fast a live scene moves, from 0 to 100 percent. (0 to 100) |
| `brightness` | no | whole number | The brightness the scene starts with, from 1 to 255. (1 to 255) |
| `transition` | no | number | The fade time in seconds, from 0 to 3600. |

## play-effect

`hue_plus.play_effect` (entities)

Plays one of a Hue light's own effects with a chosen colour, which the light's turn on action cannot (it clears the colour when it is given an effect). The dashboard plays live scenes through it. Experimental.

Target: entity {"integration": "hue_plus", "domain": "light"}

| Field | Required | Type | What it is |
|---|---|---|---|
| `effect` | yes | one of the options | The effect. (options: `candle`, `fire`, `sparkle`, `glisten`, `opal`, `prism`, `underwater`, `cosmos`, `sunbeam`, `enchant`) |
| `xy` | yes | one [x, y] pair | The colour as [x, y], each from 0 to 1. (example `[0.35, 0.3]`) |
| `brightness` | yes | whole number | The brightness, from 1 to 255. (1 to 255) |
| `speed` | yes | number | How fast the effect runs, from 0 (slow) to 1 (fast). |
