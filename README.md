# Philips Hue Plus

Home Assistant's Hue integration covers the basics. Hue Plus is everything else Hue can do, as a backend for anything that wants it: gradient zones, effects, scene editing, the bridge's own automations and settings, Spotify sync and the Hue Play HDMI Sync Box. It is entities, actions and one websocket command, documented completely, and it has no frontend of its own.

It's unofficial and has nothing to do with Signify.

[Home Control](https://github.com/bora-yarkin/home-control) is the dashboard that uses it: it carries the Hue pages (bridge settings, scenes, areas, sync, gradient styles) and shows them only while Hue Plus is installed. A Lovelace dashboard, an automation, a script or another integration can use the same things.

## What you get

- Lights, rooms and zones with colour, white, transitions and each light's effects
- A light for every colour zone of a gradient light, with styles and colour effects
- Motion, temperature, light level and contact sensors, batteries, buttons and dials
- Bridge settings: firmware updates, authorised apps, power-on behaviour, identify, searching for new devices
- Actions to create and edit scenes, rooms, zones, entertainment areas and automations
- Spotify sync and the Hue Play HDMI Sync Box (experimental)

You choose which of these you want, per bridge.

It can sit next to the Hue integration without touching anything, or take over from it. It also works on its own, without the Hue integration.

## Installing

You need Home Assistant 2026.10 or newer and a v2 bridge (Bridge Pro or the square v2 bridge).

1. Add `https://github.com/bora-yarkin/hue-plus` to the Marketplace as a custom repository (HACS on versions before 2026.11).
2. Download Philips Hue Plus and restart Home Assistant.
3. Go to Settings → Devices & services → Add integration → Philips Hue Plus.

Without the Marketplace, copy `custom_components/hue_plus` into your configuration folder and restart.

[Setting up](docs/manual/setup.md) walks through the choices you're asked to make.

## Documentation

For people setting it up:

- [Setting up](docs/manual/setup.md)
- [Modules](docs/manual/modules.md)
- [Spotify sync and the Sync Box](docs/manual/sync.md)

For anything that uses it:

- [Using Hue Plus from a frontend, an automation or another integration](docs/integrating.md): the websocket command, attributes, examples and what a dashboard needs to know about Hue's lights
- [Entities](docs/entities.md)
- [Actions](docs/actions.md): every action, its fields and what it needs

## Experimental parts

I don't own all the hardware Hue Plus supports. Some of it is written from Signify's documentation and the bridge's own error messages, and tested only against fakes. That covers motion sensor configuration, the HDMI Sync Box and anything Hue Secure. These are marked experimental, and listed in [docs/testing.md](docs/testing.md). If you have the hardware, reports and fixes are welcome.

## Licence

GPL-3.0-or-later, see `LICENSE`. The platforms in `custom_components/hue_plus/hue/` are copied from Home Assistant's Hue integration under Apache 2.0, see `NOTICE.md`. [Contributing](.github/CONTRIBUTING.md).
