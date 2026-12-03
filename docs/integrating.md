# Using Hue Plus from a frontend, an automation or another integration

Hue Plus is a backend. It has no panel, no script and serves no files. Everything it can do is available through Home Assistant's own interfaces, so
any dashboard, automation, script or integration can use all of it:

- **entities** with their attributes ([entities](entities.md));
- **actions**, `hue_plus.*` ([actions](actions.md)), including actions that return data;
- **one websocket command**, `hue_plus/capabilities`, that says what exists on each bridge;
- **a declaration file**, `home_control.json`, for dashboards that want to treat Hue Plus's lights specially.

[Home Control](https://github.com/bora-yarkin/home-control) is the dashboard that uses all of this. It carries the Hue pages (bridge settings, scenes,
areas, Spotify sync, gradient styles) itself and loads them only while Hue Plus is loaded. Nothing here depends on it.

## Decide what to show from `hue_plus/capabilities`

```js
const caps = await hass.connection.sendMessagePromise({ type: "hue_plus/capabilities" });
// { version: 1, bridges: [{
//     config_entry_id, bridge, name,
//     modules: ["bridge", "lights", "devices", "zones"],       // what is switched on for this bridge
//     services: ["create_scene", ...],                          // the actions that work for it (actions of modules that are off are left out)
//     lights: { "light.floor_light": {                          // each Hue Plus light and what it can do
//         effects: ["candle", ...], timed_effects: [...], signals: [...],
//         gradient: null | { points_capable, modes, mode }, colour, white, zones_entity_id? } },
//     sync_entity }] }                                          // the Spotify sync switch, or null
```

Show a control only when this says it exists: an effect picker from `effects`, a style picker from `gradient.modes`, scene tools when `create_scene` is in
`services`. The command lists loaded bridges only. `version` is `1`; fields are only added, never renamed, inside a version.

## What an entity tells you

| Where | Attribute | Meaning |
|---|---|---|
| every Hue Plus light | `hue_light_id` | The light's id on the bridge. Actions accept it. |
| every Hue Plus light | `hue_*` | The light's setup on the bridge (for example its power-on behaviour). |
| a gradient light | `entity_id` | The light entities of its zones, in order. |
| a gradient light | `zone_colors` | The colours of the zones, as `[x, y]` pairs. |
| a gradient light | `gradient_mode`, `gradient_modes` | The style now and the styles the light offers. |
| a gradient light | `last_read_from_bridge`, `last_write_seconds` | When Hue Plus last read the zones and how long the last write took. |
| a room or zone light | `is_hue_group` | `true`: the light stands for other lights. |
| a room or zone light | `hue_type` | `room` or `zone`. |
| a room or zone light | `hue_scenes` | The scenes of the group. |
| a room or zone light | `lights`, `entity_id` | The names and entity ids of the lights in it. |
| a room or zone light | `dynamics` | Whether a scene is playing live. |

Scene entities, sensors, switches and events carry the attributes of the Hue integration's entities they are built from.

## Examples

Play a light's own effect with a colour (the light's `turn_on` cannot: it clears the colour when it is given an effect):

```yaml
action: hue_plus.play_effect
target: {entity_id: light.desk_light}
data: {effect: underwater, xy: [0.2, 0.3], brightness: 200, speed: 0.4}
```

Start a Hue scene live, at a speed and brightness:

```yaml
action: hue_plus.activate_scene
target: {entity_id: scene.living_room_dusk}
data: {dynamic: true, speed: 40, brightness: 150, transition: 2}
```

Read a Hue scene (its colours, speed, brightness and lights) to copy it into something else: `hue_plus.import_hue_scene` returns the data as the action's
response (`response_variable` in a script, `return_response` in a websocket call).

Run an action from a websocket client:

```js
await hass.connection.sendMessagePromise({
  type: "call_service", domain: "hue_plus", service: "create_scene",
  service_data: { name: "Relax", group: "Living room" },
});
```

## The declaration for Home Control (`home_control.json`)

A file of that name in Hue Plus's folder tells Home Control (and any dashboard that reads it) things about Hue's lights that the entities do not say. It is
data, not code, and it is read when Home Control starts.

| Field | What it says |
|---|---|
| `lights` | The entity platforms that are Hue's (`hue_plus`, `hue`), how many commands per second the bridge takes (`rate`, shared in the group `hue:plus`), that Hue Plus can play a light's own effect, and how to cut a zone's unique id (`parent`, `_zone_N`) to get the light it belongs to. |
| `effects`, `play_effect` | The ten effects that can be played with a colour and the action that plays one. |
| `set_effect` | The action that starts an effect with a colour and a speed on some lights. |
| `catalogue` | The effects' groups, labels, pictures and defaults, so a dashboard can draw an effects page. |
| `separate_zones` | How to make every zone of a gradient light a light of its own (`set_style` to `segmented`). |
| `replaces` | `["hue"]`: Hue Plus makes its own entity for every entity of the Hue integration. |

The file has no `menu`: Hue Plus serves no script.

## Permissions

Actions on the bridge are for administrators. Scene and zone actions can be called by any user. `hue_plus/capabilities` can be asked by any signed-in
user. Home Assistant's own permission checks apply to all of it; nothing is checked on the client side.
