# Hue Plus against the Hue app, screen by screen

The reference is `hue/app-screens/` (the owner's screenshots of the Hue app; `INDEX.md` there) and its recordings (`10-recordings/`). This file says which screen of Hue Plus has a screenshot, which does not (the owner takes those on request), and what was compared. A screen counts as **compared** only when its rendering was measured against the screenshot (colours, sizes, weights, icons) and the differences fixed; the rest are **drawn from the screenshot, not yet measured**.

| Screen of Hue Plus | Reference | State |
|---|---|---|
| Home: rooms and zones (cards, switch, slider, master switch) | `03/01-home-rooms` | gold shading measured and applied; room icons by archetype; the home name, Hidden section, search button are not drawn |
| Room page (header, scene folders, lights row, Controls) | `03/02..04`, `03/16` | light tiles compared (white text and icons on a lit tile, the gold shading, press and hold slider); folders, suggested scene, scene gallery not compared |
| Lights popup (wheel, tray, white page) | `04/01..05` | compared (colour wheel, 2700 K tile, tile shading) |
| Effects, effect settings | `04/06..08` | compared (Dec 2): the effects pane matches; effect settings is a page of its own with the variant name, "Behavior settings", flat rows and a red Reset effect. Open: the "..." button of the effects bar and the selected tile's tan tint (ours takes its hue from the effect) |
| Scenes popup, new scene, scene edit, gallery | `05/01..09` | Add a scene compared (solid icons, compact tiles; the Hue scene gallery tile is Signify's); scene maker pages, scene edit and gallery drawn from the screenshot, not measured |
| Switch settings | `06/01` | compared (Dec 2): switch settings, button controls, press page, press options (solid time-based and scene-cycle icons), choose scene, scene cycle. Not reproducible: the "Automations" button control |
| Contact sensor: settings, closed, after set time, duration, opened, behavior | `09/01..06` | compared: right-hand check marks, plain hint texts with the bold phrase, tiles for the behavior choice; the Show preview row and the zone icon on the behavior row are not drawn |
| Automations tab, new automation kinds, wizards for wake up, go to sleep, mimic presence, timer, schedule | `07/01..19` | tab, kind cards (colour cards instead of the app's pictures) and the first wizard page compared; the other wizard pages not reached |
| Sync (Spotify) and its pickers | `08/01..06` | compared (Dec 2): sizes of the art and the bar, the palette tiles (dark tile with a round picture of the colours, the chosen one filled), the area picker. Not reproducible without knowing what they do: the "+" and "..." buttons beside the Spotify mark |
| Entertainment area edit page, When sync stops | `08/07`, `08/08`, `01/12..16` | compared (Dec 2): list, edit, light placement chips (blue to place, slate once placed, lilac when picked); the room furniture of the placement view is Home Control's drawing |
| Settings, devices, bridges, smart home, software update, entertainment area list | `01/01..12` | compared side by side (Dec 2): solid icons, the bar's shadow and gap, plain Settings page; missing on purpose: account, homes, members, security rows, the Explore tab; software update's time wheel and device list need data the harness lacks |
| MotionAware wizard and area | `02/01..14` | compared side by side (Dec 2): every page from the intro to the success page (room art lowered and darkened, the choice as a radio at the end of the row with Next, the name hint, the lights with radio rows). Not reproducible: the "How does it work?" and Tips pills, "My entire home", "Send alerts" (Security Center), Signify illustrations |
| Light settings, power on, name and type, device info, add menu | `03/06,11..15` | compared: add menu, power on discs, device info; light settings lacks the Function and Orientation rows in the harness; the icon picker shows one icon per group, not one per type |

## Screens Hue Plus has that no screenshot shows

Ask the owner for these (open the screen in the Hue app and take a screenshot):

- Brightness balancer of an entertainment area; Performance of an area; making a new entertainment area (type, lights, name).
- The New automation wizards for Coming home and Leaving home; an automation's own page (edit, delete, play); its time and days pickers.
- A MotionAware area's settings beyond `02/14` (sensitivity, daylight), a motion sensor's page and schedule, a tap switch or wall switch.
- Power on with Custom (the colour choice); a light's function (decorative or functional); a room's or zone's edit page (name, type, lights); a room's icon choice.
- Scene editor pages (a scene's lights, fade in, brightness), the scene menu items.
- The Hue Sync box, the Applications (authorised apps) page, Matter details, the unsaved changes and delete confirmations, the Explore tab (Hue Plus has none).
- The empty states (no rooms, no scenes in a zone, no automations) and the home-wide master menu.

## Closed on Dec 2 (second pass)

- Headings: Montserrat Bold, chosen from a comparison of eight free faces.
- Hidden rooms and zones: done in the panel.
- The harness now has the update time, the firmware list, and a light's function and orientation, so those pages are compared with data.
- Still Signify's artwork and not copied: room illustrations, scene photos, brand logos (monogram discs stand in).
