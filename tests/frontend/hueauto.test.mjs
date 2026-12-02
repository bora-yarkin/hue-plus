// The Automations tab lists the Hue app's own kinds of automation, and its cards draw their switch like every other switch.
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import test from "node:test";

const src = new URL("../../frontend/src/", import.meta.url);
const tab = readFileSync(new URL("hueauto.js", src), "utf8");
const css = readFileSync(new URL("hueappcss.js", src), "utf8");
const panelCss = readFileSync(new URL("../app/app.css", src), "utf8");

test("only the app's kinds of automation are listed: no group for a device's settings or an area's light state", () => {
  assert.match(tab, /\(r\.automations \|\| \[\]\)\.filter\(hwKindOf\)/);
  assert.doesNotMatch(tab, /script:/, "no group is made for another script");
  assert.doesNotMatch(tab, /seen\[script\]/);
});

test("a card's text rule does not reach the knob of its switch, which is an <i> too", () => {
  assert.match(css, /\.sheet \.acard \.tx i\{/);
  assert.doesNotMatch(css, /\.sheet \.acard i\{/);
  assert.match(panelCss, /^\.acard \.tx i\{/m);
  assert.doesNotMatch(panelCss, /^\.acard i\{/m);
});

const host = readFileSync(new URL("../app/host.js", src), "utf8");
const home = readFileSync(new URL("../app/home.js", src), "utf8");
const menu = readFileSync(new URL("huemenu.js", src), "utf8");
const strings = readFileSync(new URL("strings.js", src), "utf8");

test("the host's own questions open their sheet through the pages' hpSheetOpen: the host cannot see the pages' scope", () => {
  assert.match(host, /close = HOST\.sheetOpen\(bg, d\);/);
  assert.doesNotMatch(host, /=\s*hpSheetOpen\(/);
  assert.match(home, /HueHost\.sheetOpen = hpSheetOpen;/);
});

test("DONE on a page opened from another page of the popup goes back to it, as the X does", () => {
  assert.match(host, /else if \(root\.classList\.contains\("subpg"\)\) popBack\(\);\s*else closePopup\(\);/);
});

test("When sync stops offers the app's own tiles under the app's own names (screens 07 and 08 of the Hue app)", () => {
  for (const name of ["Pause on last light", "Off", "Last on state", "Bright", "Dimmed", "Nightlight", "Relax", "Read", "Concentrate", "Energize", "Defaults", "Light recipes"])
    assert.ok(strings.includes(`"${name}"`), `${name} is not a text`);
  assert.match(strings, /"end_row_last_state": "Last on"/);
  assert.match(menu, /section\("hm_end_defaults"\)/);
  assert.match(menu, /section\("hm_end_recipes"\)/);
  assert.doesNotMatch(menu, /hue-escene|hmEndScene\b/);
});

test("a light's tile on the room page becomes a brightness slider on press and hold, with the wheel closed", () => {
  assert.match(home, /t\.querySelector\("\.dn"\)\.appendChild\(hpLightToggle\(lid, name\)\);\s*hpTileHold\(lid, t\);/);
  assert.match(home, /callLive\("hp-hold-" \+ lid, "light", "turn_on"/);
  assert.match(home, /call\("light", "turn_off", \{ entity_id: lid \}\)/);
});
