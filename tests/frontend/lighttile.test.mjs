// The light panel's tiles (custom_components/hue_plus/frontend/lights/app): press and hold turns a tile into a brightness slider, and the scene lights editor keeps a light's brightness when an effect is chosen.
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import test from "node:test";

const app = new URL("../../custom_components/hue_plus/frontend/lights/app/", import.meta.url);
const panel = readFileSync(new URL("lightpanel.js", app), "utf8");
const lights = readFileSync(new URL("lights.js", app), "utf8");

test("every tile is given the press-and-hold brightness slider, which sends the level live and turns the lights off at 0 when let go", () => {
  assert.match(panel, /el\.appendChild\(sw\);\s*lpTileHold\(S, n, el\);/);
  assert.match(panel, /callLive\("lph:" \+ n\.key, "light", "turn_on", data\)/);
  assert.match(panel, /if \(v <= 0\) call\("light", "turn_off"/);
});

test("only the scene lights editor keeps a light's brightness when an effect is chosen", () => {
  assert.match(lights, /keepBri: sid === "edit"/);
  assert.match(panel, /S\.keepBri = !!o\.keepBri;/);
  assert.match(panel, /keep = name !== "off" && S\.keepBri && !st\.bri/);
});

test("a tile a sync plays on is drawn as the sync tile, and the colours of a scene or effect move across the others", () => {
  assert.match(panel, /t\.el\.classList\.toggle\("syncglow", sync\)/);
  assert.match(panel, /lpLiveGradient\(t\.fxl, live\)/);
});

test("the white wheel and the colour a white shows in (tiles, markers) come from one palette, the Hue app's", () => {
  const stops = JSON.parse(/var KELVIN_WHEEL = (\[\[.*?\]\]);/s.exec(lights)[1]);
  assert.deepEqual(stops[0], [0, [239, 106, 50]]);
  assert.equal(stops.at(-1)[0], 1);
  assert.ok(stops.every((s, i) => i === 0 || s[0] > stops[i - 1][0]), "positions rise");
  assert.match(panel, /KELVIN_WHEEL\.map\(function \(s\)/);
  assert.doesNotMatch(panel, /kelvinRgb\(2200\)/);
});

test("a lit tile darkens from top to bottom by the Hue app's profile, and 2700 K is the Hue app's colour for it", () => {
  const shade = JSON.parse(/var LP_SHADE = (\[[^\]]*\]);/.exec(panel)[1]);
  assert.equal(shade.length, 11);
  assert.ok(shade.every((v, i) => i === 0 || v < shade[i - 1]), "darker all the way down");
  assert.match(panel, /t\.el\.style\.background = lpTileGradient\(cs\[0\]\)/);
  const kelvinRgb = new Function(lights.match(/function kelvinPos[\s\S]*?\n}\n\nfunction kelvinAt[\s\S]*?\n}\n/)[0] + "var KELVIN_WARM=" + /var KELVIN_WARM = (\d+);/.exec(lights)[1] + ";var KELVIN_WHEEL=" + /var KELVIN_WHEEL = (\[\[.*?\]\]);/s.exec(lights)[1] + ";" + lights.match(/function kelvinRgb[\s\S]*?\n}\n/)[0] + "return kelvinRgb;")();
  const [r, g, b] = kelvinRgb(2700);
  assert.ok(Math.abs(r - 251) <= 4 && Math.abs(g - 225) <= 4 && Math.abs(b - 151) <= 4, `2700 K is ${r},${g},${b}`);
});
