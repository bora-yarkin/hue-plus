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
