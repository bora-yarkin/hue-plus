# Roadmap

Status values: planned, in_progress, blocked, complete. The first incomplete item is the next one.

- HP-0 complete (read-only part), 2026-10-28: entry added on the real bridge; 36 entities, 37 services, all 17 resource
  lists read correctly, no key in any response, no log errors. Findings: D-9 (devices) and D-10 (services.yaml). Not run
  yet, waiting for the owner's approval: identify (flashes a light), timed effects, device search (opens pairing),
  Matter commissioning, press_link_button, firmware install (none waiting), every write action.
- HP-1 complete: design (see architecture.md and decisions.md D-1 to D-12).
- HP-2 complete: bridge module and shared core ported, clean entity and device names, tests carried over.
- HP-3 complete: zones module ported.
- HP-4 complete: scenes module with integration-owned storage, 14 presets, websocket library, Hue scene import.
- HP-5 complete: Spotify sync module (experimental).
- HP-6 in_progress: public readiness. Done: GPL-3.0-or-later, tests (207), CI workflows, community files. Open: README
  screenshots, repository name and URLs in the manifest, first release tag, live verification of every module.
- HP-7 complete, 2026-10-28: cut over on the owner's Home Assistant. Old entries and code removed, Hue Plus added (51 entities),
  `light.bed_light_zones` and `switch.hue_spotify_sync` kept their ids, dashboard v167 deployed, three scenes and one area
  pushed into the integration. Not yet tried live: starting a scene on the real lights, identify, timed effects, device
  search, Matter commissioning, firmware install and the write actions (they need the owner's approval).
- HP-8 planned: scene engine v2 for non-Hue devices, delegating Hue lights to `hue_plus` (separate repository).
- HP-9 in_progress (D-24): Spotify Sync developer OAuth alongside manual token and UUID entry. The developer app
  uses credentials entered in Spotify Sync options and the UUID from the private helper. Acceptance covers browser linking
  to the existing bridge, renewed token persistence, Sync reconnection, reauthentication, and the manual fallback.
  - HP-9.1 complete: config flow, refresh, expiry reconnect, and manual fallback verified in local tests on Home Assistant 2026.10.4.
  - HP-9.2 blocked on owner deployment: verify browser sign-in, clean restart, renewal, and Start/Stop on the box.

Backlog proposal (not scheduled, needs approval and a new dependency): local Entertainment streaming over DTLS.

## Gap features (2026-10-29)

- GF-1 complete: routines (wake-up, go-to-sleep, timer), button actions, daily smart scenes, Home and Away, motion settings.
- GF-2 implemented, EXPERIMENTAL, not verified on a real box (2026-10-29): second kind of entry (D-18), setup by address and button press,
  re-registration, switch (sync on/off), mode, HDMI input, intensity, brightness, HDMI signal. Services for the box are not built.
- GF-3 partly complete: schedule, coming home, leaving home, smoke alarm and relative steps done. Still unknown: Matter pairing request, bridge backup/restore, how a schedule turns lights off.
- GF-6 partly complete, 2026-10-29 (gap analysis against the bridge's own fields): done, read-only: light set-up details, Matter and
  Zigbee details, entertainment area limits, what each area does when a sync ends (`end_state`, seen on the real bridge), scene last
  recall. Done, documented by Signify: `set_motion_area` (on/off, rename), `delete_motion_area`. Done, EXPERIMENTAL (guessed, only
  tried against fakes): `configure_light`, `create_motion_area`, `set_streaming_end_state`. Not done, with the reason:
  Matter pairing code (Signify's documentation has only `has_qr_code` and a destructive `matter_reset`; no request is known, and a
  guessed Matter write could reset the bridge); Contact Sensor and PM scripts (no configuration known; `create_automation` takes any
  configuration); the sync box is done as experimental (GF-2).
- GF-4 implemented, EXPERIMENTAL, 2026-10-29 (owner approved the `ctypes` route; no new package): module `streaming` with its own
  registration (link button, options flow), a DTLS 1.2 pre-shared-key client over the OpenSSL library Python uses (`streaming/dtls.py`),
  the HueStream v2 message (`streaming/protocol.py`), services `stream_colors` and `stop_streaming`. Checked against `openssl s_server`
  (handshake, a wrong key failing, frames arriving); NOT tried on a real bridge (the Spotify sync was running; an area cannot do both).
- GF-5 blocked on hardware: Hue Secure (cameras, alarm). Contact sensors: the actions `configure_sensor` and `set_sensor_enabled`.

## HP-11 Own connection (2026-11-05, owner's decision D-23)

- HP-11.1 complete (tested against a fake and real aiohue objects; not tried on a real bridge): direct connection with a pinned certificate, setup, reconfigure, re-registration, removal.
- HP-11.2 complete, 2026-11-10 (owner: "make Hue Plus a complete integration", and it must still work side by side with the Hue integration, riding on its connection and hiding or not hiding its entities, D-28): the platforms are copied into `custom_components/hue_plus/hue/` (Home Assistant 2026.11.0, Apache-2.0, `NOTICE.md`), the manifest drops the `hue` dependency (it keeps `after_dependencies: hue`) and names `aiohue`; tests check that no file imports the Hue integration. An entry on the Hue integration's connection can get its own (*Reconfigure → Use my own connection*), keeping its entities. Not yet tried on the real bridge.
- HP-11.4 complete, 2026-11-05 (tested with fakes; the writes experimental): entertainment areas keep each light's brightness balance and segment positions when positions are written (an earlier version reset them), report and set the balance and the performance mode.
- HP-11.3 planned: bridge facts the code does not use yet (read-only), then the writable ones as experimental (see the 2026-11-05 list in the chat; each write is tried live only with the owner's approval).

## HP-16 No frontend (D-42)

Goal: Hue Plus is a backend integration with no frontend, documented for any consumer; the Hue pages are Home Control's. The roadmap sections of the removed frontend (the Hue panel, the light panel, the
menu pages, live scenes v2) were deleted with it; what they built that is not frontend (actions, entities and `scene_import`) stays and is described in `docs/`.

- AC1 The package ships no script, style sheet, page or font, serves no path and registers no panel. Test: `tests/ha/test_frontend_static.py`.
- AC2 The Dashboard module no longer exists; an entry that had it is migrated to version 5 without it. Test: `tests/ha/test_setup.py`.
- AC3 `home_control.json` names no script. Test: `tests/ha/test_frontend_static.py`.
- AC4 Every action, entity and attribute a consumer can use is documented: `docs/actions.md` (generated; `tests/test_spec.py` fails when stale), `docs/entities.md`, `docs/integrating.md`.
- HP-16.1 complete (0.29.0, tested; not yet installed on the owner's box).
- HP-16.2 complete (0.30.0, tested; not yet installed): `home_control.json` is Home Control's now (D-43). Acceptance: it does not exist here; `docs/integrating.md` says what a dashboard needs to know about Hue's lights. `import_hue_scene` stays.

## HP-17 Quiet gradient reads (2026-12-21, owner's request)

Goal: the 10-second read of a gradient light records nothing when nothing changed. Owner's choice: notify only on a change and remove `last_read_from_bridge` (a documented attribute).

- AC1 A read that finds the light as it was tells no listener and fires no `state_changed`. Test: `tests/ha/test_lights.py::test_a_gradient_light_read_again_unchanged_writes_no_new_state`.
- AC2 A change on the bridge (here the style) still reaches the light's state; a failed read makes the zones unavailable once. Same test.
- AC3 `last_read_from_bridge` is gone from the attributes and from `docs/integrating.md`.
- HP-17.1 complete (0.31.0, tested; installed through the Marketplace with the release).

## HP-18 Device information as a dataclass (2026-12-21, owner's request)

Goal: no deprecation warning on Home Assistant 2026.12, where `DeviceInfo` is a dataclass and reading it as a mapping stops working in 2027.12, while Home Assistant 2026.10 and 2026.11 (a dict) keep working.

- AC1 The bridge's device is created from plain keyword arguments, not by unpacking a `DeviceInfo`. Tests: the existing setup tests.
- AC2 The identifiers are read from either kind without the mapping interface. Test: `tests/ha/test_devices.py::test_the_identifiers_are_read_from_a_device_info_of_either_kind`; also checked against Home Assistant 2026.12.3 itself with its deprecated mapping access made to fail (the test plugin stops at 2026.10.4).
- HP-18.1 complete (0.31.1, tested; installed by the nightly update).

## HP-19 Motion areas on a Hue Bridge v2 (2026-12-27, owner's request)

Goal: `get_resources` works on a bridge without motion areas (BSB002), which answers 503 for them; seen on a friend's bridge, software 6.7.1978827000.

- AC1 On a bridge whose own list of resources has no `motion_area_configuration`, the motion areas are empty and the other kinds are returned. Test: `tests/bridge/test_routines.py::ListTests::test_a_bridge_without_motion_areas_still_lists_everything_else`.
- AC2 A bridge that has motion areas, or does not say what it has, and fails to list them is still an error. Test: `test_a_bridge_with_motion_areas_that_fails_to_list_them_is_an_error`.
- HP-19.1 complete (0.31.2, tested).

## HP-20 A colour ends a light's effect (2026-12-27, owner's request)

Goal: a scene or an automation that gives a light a colour shows that colour, also when the light plays an effect (the owner: a strip playing Opal took an auto scene's brightness and not its colours).

- AC1 A colour or a white given to a light that plays an effect ends the effect first. Test: `tests/ha/test_lights.py::test_a_colour_or_a_white_ends_the_effect_the_light_plays`.
- AC2 A brightness alone leaves the effect, and a colour with no effect playing is still one write. Test: `test_a_brightness_leaves_the_effect_and_a_colour_with_none_playing_is_one_write`.
- AC3 A colour for a zone of a gradient light ends the effect in the same write as the gradient. Test: `tests/ha/test_zones.py::test_a_zone_colour_ends_the_effect_the_light_plays_and_a_brightness_does_not`.
- HP-20.1 complete (0.31.3, tested; not yet watched on a real light). A room's or zone's grouped light is not covered.

## HP-21 One write for zones changed together (2026-12-28, owner's request)

Goal: a scene's colours arrive on a gradient light as one change (the owner: "Hue strip just doesn't get the correct colors sometimes even between auto scenes"). Seen on a friend's BSB002: each scene wrote the strip's gradient three times within half a second, the first two mixing the old and the new colours; the bridge ended on the right colours and the strip sometimes did not show them.

- AC1 Zones changed together are one write with every new colour and the last brightness asked for. Test: `tests/ha/test_zones.py::test_zones_changed_together_are_one_write_with_every_new_colour`.
- AC2 Of an off and a colour asked for together the last wins. Test: `test_the_last_of_an_off_and_a_colour_asked_for_together_wins`.
- AC3 A write the bridge refuses is an error for every call in it, and the next one works. Test: `test_a_write_the_bridge_refuses_is_an_error_for_every_zone_in_it_and_the_next_one_works`.
- HP-21.1 complete (0.31.4, tested; not yet watched on a real light).

## HP-22 The colour between two zones lies between them (2026-12-28, owner's request)

Goal: a gradient light shows only its zones' colours and the blends between them (the owner: "the led strip is purple pink and green. half of which isn't even in the og scene"; the scene was hues 261, 269 and 279, and the bridge had a green point between two purples). The hue kept turning the way the first stretch turned, so a line that went back passed the rest of the wheel.

- AC1 For zones in any order the colour between two of them is no further from either than they are from each other. Test: `tests/zones/test_colors.py::ColourTests::test_the_colour_between_two_zones_lies_between_them_in_whatever_order_the_zones_are`.
- HP-22.1 complete (0.31.5, tested; not yet watched on a real light). Home Control draws the same line on its colour wheel from 0.56.4.

## HP-23 A schedule of the Hue app survives a change (2026-12-29, owner's request)

Goal: a schedule made in the Hue app can be changed from Home Assistant without losing what the app set (the owner's schedule "Lights Off 5" uses the app's *Off* preset with a fade of 5 minutes).

- AC1 A changed schedule keeps the fade of its start and end, and the app's Off preset while it still switches the lights off; switched to On or a scene it no longer has the preset. Test: `tests/bridge/test_routines.py::MoreRoutineTests::test_a_schedule_of_the_hue_app_keeps_its_off_preset_and_fade_when_changed`.
- HP-23.1 complete (0.31.6, tested; not yet tried on the real bridge).
