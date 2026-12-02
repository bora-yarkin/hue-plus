# Hue Plus against the Hue app, screen by screen

The reference is `hue/app-screens/` (the owner's screenshots of the Hue app; `INDEX.md` there) and its recordings (`10-recordings/`). This file says which screen of Hue Plus has a screenshot, which does not (the owner takes those on request), and what was compared. A screen counts as **compared** only when its rendering was measured against the screenshot (colours, sizes, weights, icons) and the differences fixed; the rest are **drawn from the screenshot, not yet measured**.

| Screen of Hue Plus | Reference | State |
|---|---|---|
| Home: rooms and zones (cards, switch, slider, master switch) | `03/01-home-rooms` | gold shading measured and applied; room icons by archetype; the home name, Hidden section, search button are not drawn |
| Room page (header, scene folders, lights row, Controls) | `03/02..04`, `03/16` | light tiles compared (white text and icons on a lit tile, the gold shading, press and hold slider); folders, suggested scene, scene gallery not compared |
| Lights popup (wheel, tray, white page) | `04/01..05` | compared (colour wheel, 2700 K tile, tile shading) |
| Effects, effect settings | `04/06..08` | drawn from the screenshot, not measured |
| Scenes popup, new scene, scene edit, gallery | `05/01..09` | drawn from the screenshot, not measured |
| Switch settings, button controls, press options, scene cycle | `06/01..12` | drawn from the screenshot, not measured |
| Contact sensor: settings, closed, after set time, duration, opened, behavior | `09/01..06` | drawn from the screenshot, not measured |
| Automations tab, new automation kinds, wizards for wake up, go to sleep, mimic presence, timer, schedule | `07/01..19` | tab compared (list, switch knob); wizards not measured |
| Sync (Spotify) and its pickers | `08/01..06` | drawn from the screenshot, not measured |
| Entertainment area edit page, When sync stops | `08/07`, `08/08`, `01/12..16` | compared (tiles, row, delete) |
| Settings, devices, bridges, smart home, software update | `01/01..11` | not measured |
| MotionAware wizard and area | `02/01..14` | not measured |
| Light settings, power on, name and type, device info, group popup, room edit mode | `03/05..15` | not measured |

## Screens Hue Plus has that no screenshot shows

Ask the owner for these (open the screen in the Hue app and take a screenshot):

- Brightness balancer of an entertainment area; Performance of an area; making a new entertainment area (type, lights, name).
- The New automation wizards for Coming home and Leaving home; an automation's own page (edit, delete, play); its time and days pickers.
- A MotionAware area's settings beyond `02/14` (sensitivity, daylight), a motion sensor's page and schedule, a tap switch or wall switch.
- Power on with Custom (the colour choice); a light's function (decorative or functional); a room's or zone's edit page (name, type, lights); a room's icon choice.
- Scene editor pages (a scene's lights, fade in, brightness), the scene menu items.
- The Hue Sync box, the Applications (authorised apps) page, Matter details, the unsaved changes and delete confirmations, the Explore tab (Hue Plus has none).
- The empty states (no rooms, no scenes in a zone, no automations) and the home-wide master menu.
