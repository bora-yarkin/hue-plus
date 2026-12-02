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
