// What Hue Plus's pages take from the dashboard they run in (window.HomeControl, plugin API version 1) is listed in frontend/plugin-api.json. Home Control keeps every version 1 name (its own
// test), and the Hue panel's stand-in (frontend/app/host.js) provides them too. A new name goes into the list, after checking that Home Control has it. Run: node --test tests/frontend
import assert from "node:assert/strict";
import { readFileSync, readdirSync } from "node:fs";
import test from "node:test";

const root = new URL("../../frontend/", import.meta.url);
const read = (name) => readFileSync(new URL(name, root), "utf8");
const api = JSON.parse(read("plugin-api.json"));
const pages = readdirSync(new URL("src/", root))
  .filter((f) => f.endsWith(".js"))
  .map((f) => read("src/" + f))
  .join("\n");

test("the pages take from the dashboard exactly what the list says", () => {
  const used = new Set([...pages.matchAll(/\bHC\.([A-Za-z_]+)(?:\.([A-Za-z_]+))?/g)].map((m) => (["ui", "areas", "scenes"].includes(m[1]) && m[2] ? `${m[1]}.${m[2]}` : m[1])));
  assert.deepEqual([...used].sort(), [...api.uses, ...api.only_in_the_hue_panel].sort());
  assert.match(read("src/prologue.js"), new RegExp(`HC\\.version !== ${api.version}\\) return`), "another version of the API is left alone");
});

test("the Hue panel's stand-in provides every name the pages take", () => {
  const host = read("app/host.js");
  const missing = api.uses.filter((name) => !api.only_in_the_dashboard.includes(name) && !new RegExp(`\\b${name.split(".").pop()}\\b\\s*[:,(]`).test(host));
  assert.deepEqual(missing, []);
});
