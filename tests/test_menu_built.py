# SPDX-License-Identifier: GPL-3.0-or-later
"""The script Home Control loads is what scripts/build_menu.py builds from frontend/src, and Hue Plus serves it and declares it."""

import importlib.util
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def test_menu_js_is_built_from_the_sources():
    spec = importlib.util.spec_from_file_location("build_menu", ROOT / "scripts" / "build_menu.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    built = (ROOT / "custom_components" / "hue_plus" / "frontend" / "menu.js").read_text(encoding="utf-8")
    assert built == module.build(), "menu.js is out of date: run scripts/build_menu.py"
    effects = (ROOT / "custom_components" / "hue_plus" / "frontend" / "effects.json").read_text(encoding="utf-8")
    assert effects == module.build_effects(), "effects.json is out of date: run scripts/build_menu.py"
    app = (ROOT / "custom_components" / "hue_plus" / "frontend" / "app.js").read_text(encoding="utf-8")
    assert app == module.build_app(), "app.js is out of date: run scripts/build_menu.py"
    bundle = (ROOT / "custom_components" / "hue_plus" / "frontend" / "lights" / "bundle.json").read_text(encoding="utf-8")
    assert bundle == module.build_lights(), "lights/bundle.json is out of date: run scripts/build_menu.py"


def test_the_declaration_names_the_script_hue_plus_serves():
    declaration = json.loads((ROOT / "custom_components" / "hue_plus" / "home_control.json").read_text())
    url = declaration["menu"]["url"]
    assert url == "/hue_plus_static/menu.js"
    assert (ROOT / "custom_components" / "hue_plus" / "frontend" / "menu.js").is_file()
    # Only the built scripts, the panel's loader and sidebar icon, the effects catalogue, the headings' font, the frame of the light panel and the light code it runs are served, never the sources.
    assert sorted(p.name for p in (ROOT / "custom_components" / "hue_plus" / "frontend").iterdir()) == [
        "app.js",
        "effects.json",
        "fonts",
        "icon.js",
        "lights",
        "menu.js",
        "panel.js",
        "popup.html",
    ]


def test_the_light_frame_runs_every_script_it_ships():
    """lights/ is Hue Plus's own code (decision D-31): every script in it is in popup.html's FILES, except the adapter the frame loads first."""
    frontend = ROOT / "custom_components" / "hue_plus" / "frontend"
    popup = (frontend / "popup.html").read_text(encoding="utf-8")
    listed = json.loads(re.search(r"var FILES = (\[.*?\]);", popup, flags=re.S).group(1))
    shipped = {p.relative_to(frontend / "lights").as_posix() for p in (frontend / "lights").rglob("*.js")}
    assert shipped == set(listed) | {"ha-adapter.js"}


def test_nothing_takes_code_from_a_checkout_of_home_control():
    sibling = "home" + "-control"
    for path in [*(ROOT / "scripts").glob("*.py"), *(ROOT / "tests").glob("*.py")]:
        assert f'/ "{sibling}"' not in path.read_text(encoding="utf-8"), path.name


def test_the_light_frame_loads_the_texts_before_anything_that_asks_for_one():
    """The light code takes texts from _T() as it loads (camera-stream.js does), so the strings are first."""
    popup = (ROOT / "custom_components" / "hue_plus" / "frontend" / "popup.html").read_text(encoding="utf-8")
    listed = json.loads(re.search(r"var FILES = (\[.*?\]);", popup, flags=re.S).group(1))
    assert listed[0] == "app/strings.js"


def test_the_hue_panels_wheel_treats_groups_as_single_lights_and_has_no_scenes_or_sync_page():
    popup = (ROOT / "custom_components" / "hue_plus" / "frontend" / "popup.html").read_text(encoding="utf-8")
    call = popup[popup.index('lightPanel(b, lpMasterNode("hue", ids), {') :][:700]
    assert "groups: true," in call
    # The Scenes and Sync pages belong to a lights master: a panel named "hue" (not "page~section") has no section, so it has neither.
    assert 'lpMasterNode("hue", ids)' in popup


def test_the_light_frame_names_only_what_the_code_it_runs_defines():
    """popup.html reaches into the light code's global names; one that code no longer defines fails when the wheel opens, so it fails here first."""
    spec = importlib.util.spec_from_file_location("check_light_frame", ROOT / "scripts" / "check_light_frame.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    assert module.undefined_names() == [], "popup.html names what nothing it runs defines (see scripts/check_light_frame.py)"
