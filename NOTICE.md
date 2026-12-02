# Notice

Hue Plus is GPL-3.0-or-later (see LICENSE).

`custom_components/hue_plus/hue/` holds copies of the platforms of Home Assistant's Hue integration (`homeassistant/components/hue/`,
Home Assistant 2026.11.0): the light, light group, sensor, binary sensor, button and dial event, scene, motion and contact switch and
select entities, with their helpers and constants. They are Apache-2.0, Copyright the Home Assistant authors, and each file says so in
its first lines. Only the lines that name the Hue integration's bridge type (`hue/bridge.py` is Hue Plus's own) and the removal of
the v1 API branches (`light.py`, `sensor.py`, `binary_sensor.py`) differ from the originals. The licence text of Apache-2.0 is at
https://www.apache.org/licenses/LICENSE-2.0.

To compare them with a newer Home Assistant, diff each file against `homeassistant/components/hue/` of that release.

`custom_components/hue_plus/frontend/icon.js` holds the outline of the Hue logo, shown as the icon of the Hue panel in Home Assistant's
sidebar and on the Hue button in a switch's settings. Philips Hue and its logo are trademarks of Signify; Hue Plus is not made or endorsed by Signify, and the logo only names the
product the panel controls.

`custom_components/hue_plus/frontend/lights/` began as a copy of the dashboard code of Home Control 0.35.1 (GPL-3.0-or-later, by the same author).

`custom_components/hue_plus/frontend/fonts/Montserrat-Bold.woff2` is Montserrat Bold (the weight 700 of the variable font, cut to Latin and Turkish letters), Copyright 2024 The Montserrat Project Authors, from https://github.com/google/fonts/tree/main/ofl/montserrat, under the SIL Open Font License 1.1 (`fonts/OFL-Montserrat.txt`). It sets the large headings of the panel.
