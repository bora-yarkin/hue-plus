# SPDX-License-Identifier: GPL-3.0-or-later
"""Hue Plus has no frontend: it serves no files, registers no panel and ships no script (the Hue pages are Home Control's)."""

from pathlib import Path

from homeassistant.setup import async_setup_component

from custom_components.hue_plus.const import DOMAIN

PACKAGE = Path(__file__).parents[2] / "custom_components" / "hue_plus"


async def test_hue_plus_serves_no_files(hass):
    assert await async_setup_component(hass, DOMAIN, {})
    paths = {
        route.resource.canonical for route in hass.http.app.router.routes() if hasattr(route, "resource") and route.resource is not None
    }
    assert not any(p.startswith("/hue_plus") for p in paths), paths


def test_the_package_ships_no_script_style_sheet_or_page():
    shipped = [p.name for p in PACKAGE.rglob("*") if p.suffix in {".js", ".mjs", ".css", ".html", ".woff2"}]
    assert not shipped, shipped
    assert not (PACKAGE / "frontend").exists()


def test_the_package_ships_no_declaration_for_a_dashboard():
    """What a dashboard needs to know about Hue's lights is the dashboard's own (Home Control carries it); Hue Plus ships no file for it."""
    assert not (PACKAGE / "home_control.json").exists()
