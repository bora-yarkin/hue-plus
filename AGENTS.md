# Philips Hue Plus: project instructions

- Domain `hue_plus`, display name "Philips Hue Plus". Unofficial; never use Signify logos, with one exception the owner asked for: the Hue wordmark outline in `frontend/icon.js` (the sidebar icon and the Hue button of a switch), see NOTICE.md.
- Source of truth for order and status: `docs/roadmap.md`. Decisions: `docs/decisions.md`.
- Layering: HA-free core (API client, models, payload builders, engine) in plain Python with stdlib tests; a thin Home
  Assistant layer on top (coordinator, entities, config flow, services); see `docs/architecture.md`. Keep the core free of `homeassistant` imports.
- A bridge is reached through the Hue integration's connection (its `hue` config entry; Hue Plus then stores no bridge key), or through Hue Plus's own registration with the certificate pinned (`direct.py`, D-23).
- Admin-only and destructive actions need `confirm: true`; keys and tokens never appear in logs or error messages.
- A live Home Assistant restart is done only when the owner says so. Test against the real bridge with read-only calls
  unless the owner approved the exact visible action.
- `main` is protected: every change, docs included, reaches it through a pull request from a work branch, squash-merged once the checks pass. Public at https://github.com/bora-yarkin/hue-plus (installed through the Marketplace (HACS inside Home Assistant) as a custom repository; not in its default list). The Hue app's identifiers and the Hue sign-in code are not in this repository (D-17); the owner keeps them in a local branch of the private working copy.
- Tests: see `docs/testing.md`. Generated files (`services.yaml`, `strings.json`, `translations/en.json`) are written by
  `scripts/generate_services.py`; never edit them by hand.
- Hue Plus is released on its own (D-31). `custom_components/hue_plus/frontend/lights/` is this repository's code: edit it here, never copy from Home Control. Inside Home Control, use only the plugin API version 1 and keep `frontend/plugin-api.json` true.
- Licence GPL-3.0-or-later; every Python file starts with the SPDX line.
