# Philips Hue Plus: project instructions

- Domain `hue_plus`, display name "Philips Hue Plus". Unofficial; never use Signify logos.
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
- Hue Plus has no frontend and ships nothing for dashboards (D-42, D-43): no script, style sheet, page, font, panel or declaration file, and nothing is served. Hue pages and what a dashboard knows about Hue's lights belong in Home Control, which loads the pages only while Hue Plus is loaded. Hue Plus is an independent, complete replacement for the Hue integration that reads Hue scenes (`import_hue_scene`) for any consumer. What a consumer needs is in entities, actions, `hue_plus/capabilities` and `docs/integrating.md` (`docs/actions.md` is generated).
- Licence GPL-3.0-or-later; every Python file starts with the SPDX line.
