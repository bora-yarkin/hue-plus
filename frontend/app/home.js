/* The Home tab and a room's page, as in the Hue app: the home's name over a card for each room and zone (its icon, name, a switch and a brightness bar, gold while the lights are on), and a room's page with
 its coloured header, its scenes, its lights and its controls. The scenes are played, stopped and adjusted with the functions the dashboard's scene rows use (huescenes.js); making one is the app's "Add a scene"
 (huenewscene.js); a light opens as the colour screen (light.js). Everything shown is what the bridge says; nothing is kept in Home Assistant. */

/* The Hue lights that stand for a room or a zone: one entity each. When Hue Plus hides the Hue integration's own, the visible one is used; with both visible, Hue Plus's. */
function hpGroups() {
  var h = H(),
    by = {};
  Object.keys(h.states).forEach(function (id) {
    var a = h.states[id].attributes,
      e = h.entities[id];
    if (id.indexOf("light.") !== 0 || !a.is_hue_group || (a.hue_type !== "room" && a.hue_type !== "zone") || (e && e.hidden)) return;
    var key = a.hue_type + "|" + a.friendly_name;
    if (!by[key] || (e && e.platform === "hue_plus")) by[key] = id;
  });
  return Object.keys(by)
    .map(function (k) {
      return by[k];
    })
    .sort(function (x, y) {
      return A(x).hue_type === A(y).hue_type ? String(A(x).friendly_name).localeCompare(String(A(y).friendly_name)) : A(x).hue_type === "room" ? -1 : 1;
    });
}

/* The lights of a room or zone. The group lists them by entity when it can; else the bridge's own list of the room's lights (their ids) says which Hue Plus lights are the room's, and only without it the names the group lists. */
function hpGroupLights(id) {
  var h = H(),
    a = A(id),
    listed = (a.entity_id || []).filter(function (m) {
      return m.indexOf("light.") === 0 && h.states[m];
    });
  if (listed.length) return listed;
  /* The bridge says which lights a room has by their ids; only when it has not been read are the names the group lists used (two lights of different rooms can have one name, and by name they would be in both rooms). */
  var names = Array.isArray(a.lights) ? a.lights : [],
    bridge = ((a.hue_type === "zone" ? HM.zones : HM.rooms) || []).filter(function (g) {
      return g.name === a.friendly_name;
    }),
    ids = bridge.length === 1 ? bridge[0].lights || [] : null;
  /* A light is the room's whether or not Home Assistant hides it (a Home Assistant group of lights hides its members, and the Hue app still shows them). The only ones left out are the Hue integration's own
     twins of the lights Hue Plus made: of the entities of one Hue light, Hue Plus's is used, else a visible one, else the first. */
  var byLight = {};
  Object.keys(h.states)
    .sort()
    .forEach(function (m) {
      var b = h.states[m].attributes,
        e = h.entities[m];
      if (m.indexOf("light.") !== 0 || !b.hue_light_id || b.is_hue_group) return;
      if (ids ? ids.indexOf(b.hue_light_id) < 0 : names.indexOf(b.friendly_name) < 0) return;
      var rank = e && e.platform === "hue_plus" ? 0 : e && e.hidden ? 2 : 1,
        had = byLight[b.hue_light_id];
      if (!had || rank < had.rank) byLight[b.hue_light_id] = { id: m, rank: rank };
    });
  return Object.keys(byLight)
    .map(function (k) {
      return byLight[k].id;
    })
    .sort();
}

/* A room's lights in the order the app lists them: by name. */
function hpLightsByName(id) {
  var named = hpGroupLights(id)
    .slice()
    .sort(function (a, b) {
      return String(A(a).friendly_name || a).localeCompare(String(A(b).friendly_name || b));
    });
  /* The person's own order (made in the room's edit mode, kept on this device as the app keeps it in the app) comes first; without one the lights are by name. */
  return hpOrdered(named, "lights:" + id, function (x) {
    return x;
  });
}

function hpGroupIcon(id) {
  var kind = HP_ROOM_ARCHETYPES[A(id).hue_type + "|" + A(id).friendly_name];
  if (kind) return hrwIconOf(kind);
  return A(id).hue_type === "zone" ? "target" : "home";
}

/* The icon type of each room and zone, read from the bridge once. */
var HP_ROOM_ARCHETYPES = {};

/* Gives a promise that is done when the icon types are read (or could not be). */
function hpLoadArchetypes() {
  if (!hueplus.has(H(), "get_resources")) return Promise.resolve();
  return hueplus.resources(["rooms", "zones"]).then(
    function (r) {
      (r.rooms || []).forEach(function (g) {
        HP_ROOM_ARCHETYPES["room|" + g.name] = g.archetype;
      });
      (r.zones || []).forEach(function (g) {
        HP_ROOM_ARCHETYPES["zone|" + g.name] = g.archetype;
      });
      refresh();
    },
    function () {}
  );
}

function hpPct(id) {
  return isOn(id) ? Math.max(1, Math.round((A(id).brightness || 0) / 2.55)) : 0;
}

/* ---- the colour a lit card takes: the light's own, lightened at the top and deepened at the bottom, as the app draws it ---- */

function hpMix(a, b, t) {
  return [0, 1, 2].map(function (i) {
    return Math.round(a[i] + (b[i] - a[i]) * t);
  });
}

function hpRgbOf(id) {
  var a = A(id);
  if (a.color_mode === "color_temp" || !a.hs_color) return a.color_temp_kelvin ? HC.ui.kelvinRgb(a.color_temp_kelvin) : [246, 205, 114];
  var hs = a.hs_color,
    c = (hs[1] / 100) * 0.8,
    h = hs[0] / 60,
    x = c * (1 - Math.abs((h % 2) - 1)),
    t = [
      [c, x, 0],
      [x, c, 0],
      [0, c, x],
      [0, x, c],
      [x, 0, c],
      [c, 0, x],
    ][Math.floor(h) % 6],
    m = 0.95 - c;
  return t.map(function (v) {
    return Math.round((v + m) * 255);
  });
}

/* Gives a card or a tile the two colours of its gradient from the lights that are on in it, and tells whether it is lit. A white light is the app's gold; a coloured one takes its colour. */
function hpGold(el, ids) {
  var on = ids.filter(isOn);
  el.classList.toggle("on-gold", on.length > 0);
  if (!on.length) return;
  var a = A(on[0]),
    white = a.color_mode === "color_temp" || !a.hs_color;
  /* the top colour of the gradient: the colour of a white as the Hue app's wheel has it, or the light's own lightened; the rest of the way down is the app's shading (app.css) */
  var rgb = hpRgbOf(on[0]),
    top = white ? rgb : hpMix(rgb, [255, 255, 255], 0.38);
  el.style.setProperty("--gold1", "rgb(" + top.join(",") + ")");
  el.style.setProperty("--gold2", "rgb(" + hpMix(top, [0, 0, 0], 0.455).join(",") + ")");
}

/* ---- the parts ---- */

function hpLightToggle(id, label) {
  return hpToggle(
    label,
    function () {
      return isOn(id);
    },
    function () {
      call("light", "toggle", { entity_id: id });
    }
  );
}

/* A light's or a group's brightness: a drag sets it, a tap on the bar sets that brightness. */
function hpSlider(id) {
  var s = mk("div", "sl", "<span class='kn'></span>"),
    kn = s.querySelector(".kn"),
    drag = false,
    at = 0;
  s.setAttribute("role", "slider");
  s.setAttribute("aria-label", _T("brightness"));
  s.tabIndex = 0;
  function put(p) {
    kn.style.left = p + "%";
    s.setAttribute("aria-valuenow", Math.round(p));
  }
  attachSlide(s, {
    onMove: function (f) {
      drag = true;
      var v = Math.max(1, Math.round(f * 100));
      put(v);
      if (Date.now() - at > 150) {
        at = Date.now();
        callLive("hp-bri-" + id, "light", "turn_on", { entity_id: id, brightness_pct: v });
      }
    },
    onCommit: function (f) {
      var v = Math.max(1, Math.round(f * 100));
      put(v);
      call("light", "turn_on", { entity_id: id, brightness_pct: v });
      setTimeout(function () {
        drag = false;
      }, 600);
    },
    onCancel: function () {
      drag = false;
    },
  });
  s.addEventListener("click", function (e) {
    e.stopPropagation();
  });
  s.refresh = function () {
    if (!drag) put(hpPct(id));
  };
  reg(s.refresh);
  return s;
}

/* ---- Home ---- */

function hpRoomCard(id) {
  var name = A(id).friendly_name,
    card = mk("div", "room", "<div class='rh'><span class='ic'></span><span class='rn'></span></div>"),
    ico = card.querySelector(".ic");
  card.querySelector(".rn").textContent = name;
  card.setAttribute("aria-label", name);
  card.querySelector(".rh").appendChild(hpLightToggle(id, name));
  card.appendChild(hpSlider(id));
  hpActive(card, function () {
    showPopup("app-room:" + id, true);
  });
  card.refresh = function () {
    hpGold(card, [id]);
    ico.innerHTML = svg(hpGroupIcon(id));
  };
  reg(card.refresh);
  return card;
}

/* Rooms and zones the person hides are kept on this device, as the app keeps them in the app: Home lists them under Hidden, folded. */
function hpHiddenList() {
  var v = deviceGet("hp_hidden_groups", []);
  return Array.isArray(v) ? v : [];
}

function hpIsHidden(id) {
  return hpHiddenList().indexOf(A(id).hue_type + "|" + A(id).friendly_name) >= 0;
}

function hpSetHidden(id, hide) {
  var key = A(id).hue_type + "|" + A(id).friendly_name,
    list = hpHiddenList().filter(function (k) {
      return k !== key;
    });
  if (hide) list.push(key);
  deviceSet("hp_hidden_groups", list.slice(0, 200));
}

function hpHomeTab(box) {
  hpLoadArchetypes();
  var groups = hpGroups();
  HPAPP.sigOf = function () {
    return hpGroups().join("|") + "#" + hpHiddenList().join("|");
  };
  var rooms = groups.filter(function (id) {
    return A(id).hue_type === "room";
  });
  var head = mk("div", "hd", "<h1></h1><div class='acts'></div>");
  head.querySelector("h1").textContent = _T("home");
  if (rooms.length)
    head.querySelector(".acts").appendChild(
      hpToggle(
        _T("app_all_lights"),
        function () {
          return rooms.some(isOn);
        },
        function () {
          call("light", rooms.some(isOn) ? "turn_off" : "turn_on", { entity_id: rooms });
        }
      )
    );
  box.appendChild(head);
  if (!groups.length) {
    box.appendChild(mk("div", "empty")).textContent = _T("app_no_rooms");
    return;
  }
  [
    ["room", "rooms"],
    ["zone", "hn_zones"],
  ].forEach(function (t) {
    var list = groups.filter(function (id) {
      return A(id).hue_type === t[0] && !hpIsHidden(id);
    });
    if (!list.length) return;
    box.appendChild(mk("div", "lb")).textContent = _T(t[1]);
    var grid = mk("div", "rooms");
    list.forEach(function (id) {
      grid.appendChild(hpRoomCard(id));
    });
    box.appendChild(grid);
  });
  /* the hidden ones, folded under their own heading with a round button that opens them */
  var hidden = groups.filter(hpIsHidden);
  if (!hidden.length) return;
  var bar = mk("div", "hhead", "<span class='lb'></span>"),
    fold = hpRound("chev", _T("app_fold"), function () {
      HPAPP.hiddenOpen = !HPAPP.hiddenOpen;
      bar.classList.toggle("open", !!HPAPP.hiddenOpen);
      shown.style.display = HPAPP.hiddenOpen ? "" : "none";
    }),
    shown = mk("div", "rooms");
  bar.querySelector(".lb").textContent = _T("app_hidden");
  bar.appendChild(fold);
  hidden.forEach(function (id) {
    shown.appendChild(hpRoomCard(id));
  });
  bar.classList.toggle("open", !!HPAPP.hiddenOpen);
  shown.style.display = HPAPP.hiddenOpen ? "" : "none";
  box.appendChild(bar);
  box.appendChild(shown);
}

/* ---- a room's page ---- */

/* The scenes of the bridge that belong to a room or zone. */
function hpScenesOf(id) {
  var h = H(),
    a = A(id);
  return Object.keys(h.states)
    .filter(function (s) {
      return HUESCENES.isHue(h, s) && A(s).group_name === a.friendly_name && A(s).group_type === a.hue_type && !(h.entities[s] && h.entities[s].hidden);
    })
    .sort(function (x, y) {
      return String(A(x).name || x).localeCompare(String(A(y).name || y));
    });
}

/* The icon of a light from the shape the Hue app draws for its archetype (a name check: the bridge's archetype is not on the entity). */
/* What the bridge says a light's icon type is (the lights list it reads). */
function hpArchetypeOf(lid) {
  var hue = A(lid).hue_light_id,
    l = (HPLIGHTS || []).filter(function (x) {
      return x.id === hue;
    })[0];
  return l ? l.archetype : null;
}

function hpLightIcon(lid) {
  var byType = hpArchetypeIcon(hpArchetypeOf(lid));
  if (byType) return byType;
  var n = String(A(lid).friendly_name || "").toLowerCase();
  if (/tube/.test(n)) return "i_tube";
  if (/play/.test(n)) return "i_bar";
  if (/strip|gradient/.test(n)) return "i_strip";
  if (/ceiling|pendant|top/.test(n)) return "i_pendant";
  if (/floor/.test(n)) return "i_floor";
  if (/desk|table|lamp/.test(n)) return "i_desk";
  return "i_bulb";
}

/* Every light tile on the page shows the icon its light has now. */
function hpPaintLightIcons() {
  Array.prototype.forEach.call(document.querySelectorAll(".ltile[data-lid]"), function (t) {
    var name = hpLightIcon(t.dataset.lid);
    if (t.dataset.icon === name) return;
    t.dataset.icon = name;
    t.querySelector(".ic").innerHTML = svg(name);
  });
}

/* Pressing and holding a tile turns it into a brightness slider until the finger lets go (what the Hue app does): dragging up or down changes the light's brightness from what it was, and on release the tile is as before. The release is not a tap. The switch is left alone, and a finger that moves before the hold is recognised is a scroll of the row. The slider is measured on a recording of the Hue app: it stays put until the finger has moved HP_HOLD_STICK px and then trails it, settling about HP_HOLD_LAG ms behind. */
var HP_HOLD_MS = 450,
  HP_HOLD_SLOP = 10,
  HP_HOLD_STICK = 8,
  HP_HOLD_LAG = 100;
function hpTileHold(lid, el) {
  var bar = mk("div", "hold-bar", "<i></i>"),
    fill = bar.firstChild,
    label = mk("div", "hold-pill");
  el.appendChild(bar);
  el.appendChild(label);
  var timer = 0,
    frame = 0,
    clock = 0,
    holding = false,
    swallow = false,
    x0 = 0,
    y0 = 0,
    start = 0,
    target = 0,
    shown = 0,
    pct = 0;
  function draw() {
    fill.style.height = pct + "%";
    label.textContent = pct > 0 ? pct + "%" : _T("end_off");
  }
  function send(v, final) {
    if (final) {
      if (v <= 0) call("light", "turn_off", { entity_id: lid });
      else call("light", "turn_on", { entity_id: lid, brightness_pct: v });
    } else if (v > 0) callLive("hp-hold-" + lid, "light", "turn_on", { entity_id: lid, brightness_pct: v });
  }
  /* each frame the fill moves a share of the way to where the finger is, so it eases in and out */
  function follow() {
    if (frame) return;
    clock = performance.now();
    frame = requestAnimationFrame(function step(now) {
      frame = 0;
      shown += (target - shown) * (1 - Math.exp(-(now - clock) / HP_HOLD_LAG));
      clock = now;
      if (Math.abs(target - shown) < 0.2) shown = target;
      var next = Math.round(shown);
      if (next !== pct) {
        pct = next;
        draw();
        if (holding) send(pct, false);
      }
      if (shown !== target) frame = requestAnimationFrame(step);
    });
  }
  function stop(e, final) {
    clearTimeout(timer);
    el.classList.remove("pressing");
    if (!holding) return;
    holding = false;
    swallow = true;
    el.classList.remove("holding");
    if (e && e.pointerId !== undefined && el.hasPointerCapture(e.pointerId)) el.releasePointerCapture(e.pointerId);
    cancelAnimationFrame(frame);
    frame = 0;
    pct = Math.round(target);
    draw();
    if (final) send(pct, true);
  }
  el.addEventListener("pointerdown", function (e) {
    if (e.button || e.target.closest(".tg")) return;
    swallow = false;
    x0 = e.clientX;
    y0 = e.clientY;
    clearTimeout(timer);
    el.classList.add("pressing");
    timer = setTimeout(function () {
      holding = true;
      el.classList.remove("pressing");
      start = hpPct(lid);
      target = shown = pct = start;
      draw();
      /* The tile is full size at once: while it still scaled it would be the pill's containing block. The row clips what leaves it, so the pill is placed on the screen above the tile; a panel that is moving or scaled becomes its containing block, so the pill is put at two places to learn where and at what scale it lands. */
      el.classList.add("holding");
      var box = el.getBoundingClientRect(),
        wantX = box.left + box.width / 2,
        wantY = box.top - 27;
      var landed = function (x, y) {
        label.style.left = x + "px";
        label.style.top = y + "px";
        var g = label.getBoundingClientRect();
        return { x: g.left + g.width / 2, y: g.top };
      };
      var a0 = landed(0, 0),
        a1 = landed(100, 100);
      label.style.left = ((wantX - a0.x) * 100) / (a1.x - a0.x) + "px";
      label.style.top = ((wantY - a0.y) * 100) / (a1.y - a0.y) + "px";
      el.setPointerCapture(e.pointerId);
    }, HP_HOLD_MS);
  });
  el.addEventListener("pointermove", function (e) {
    if (!holding) {
      if (timer && Math.hypot(e.clientX - x0, e.clientY - y0) > HP_HOLD_SLOP) {
        clearTimeout(timer);
        el.classList.remove("pressing");
      }
      return;
    }
    var dy = y0 - e.clientY,
      moved = Math.sign(dy) * Math.max(Math.abs(dy) - HP_HOLD_STICK, 0);
    target = Math.max(0, Math.min(100, start + (moved / el.getBoundingClientRect().height) * 100));
    follow();
  });
  el.addEventListener("pointerup", function (e) {
    stop(e, true);
  });
  el.addEventListener("pointercancel", function (e) {
    stop(e, false);
  });
  /* the row scrolls sideways under a finger: once the hold is on, the finger belongs to the slider */
  el.addEventListener(
    "touchmove",
    function (e) {
      if (holding) e.preventDefault();
    },
    { passive: false }
  );
  el.addEventListener("contextmenu", function (e) {
    if (holding || swallow) e.preventDefault();
  });
  el.addEventListener(
    "click",
    function (e) {
      if (!swallow) return;
      swallow = false;
      e.stopPropagation();
    },
    true
  );
}

function hpLightTile(lid, room) {
  var name = A(lid).friendly_name || lid,
    t = mk("div", "ltile", "<div class='up'><span class='ic'></span><b></b></div><div class='dn'></div>");
  t.dataset.icon = hpLightIcon(lid);
  t.querySelector(".ic").innerHTML = svg(t.dataset.icon);
  t.querySelector("b").textContent = name;
  t.setAttribute("aria-label", name);
  t.dataset.lid = lid;
  t.querySelector(".dn").appendChild(hpLightToggle(lid, name));
  hpTileHold(lid, t);
  hpActive(t, function () {
    HPAPP.lightFrom = t.getBoundingClientRect().top;
    HPAPP.lightScroll = t.parentNode ? t.parentNode.scrollLeft : 0;
    showPopup("app-lights:" + room + "~" + lid, true);
  });
  t.refresh = function () {
    hpGold(t, [lid]);
    t.classList.toggle("gone", V_(lid) === "unavailable");
  };
  reg(t.refresh);
  return t;
}

/* When a switch was last pressed: the newest state of the event entities of its device ("Nov 11, 18:33"). */
function hpLastUsed(deviceName) {
  var h = H(),
    newest = 0;
  Object.keys(h.states).forEach(function (id) {
    if (id.indexOf("event.") !== 0) return;
    var e = h.entities[id],
      dev = e && e.device_id && h.devices[e.device_id],
      t = Date.parse(h.states[id].state);
    if (dev && dev.name === deviceName && t > newest) newest = t;
  });
  return newest ? new Date(newest).toLocaleString(undefined, { month: "short", day: "numeric", hour: "2-digit", minute: "2-digit", hour12: false }) : "";
}

/* The switches, dials, sensors and other devices the bridge has in this room: the app lists them under Controls. */
function hpControls(box, id) {
  if (!hueplus.has(H(), "get_resources")) return;
  /* Read before the room opens (hpStart asks for it), so the controls are there when the page is, not after. */
  function draw() {
    var type = A(id).hue_type,
      group = (type === "zone" ? HM.zones : HM.rooms || []).filter(function (x) {
        return x.name === A(id).friendly_name;
      })[0],
      inside = {};
    if (group)
      (group.children || []).forEach(function (c) {
        inside[c.id] = true;
      });
    var list = (HM.accessories || []).filter(function (x) {
        return inside[x.id];
      }),
      switches = {};
    (HM.accessories || []).forEach(function (x) {
      switches[x.id] = true;
    });
    /* every other device of the room that is not a light: sensors and what Hue adds next */
    var others = (HM.controls || []).filter(function (x) {
      return inside[x.id] && !switches[x.id];
    });
    if (!list.length && !others.length) return;
    box.appendChild(mk("div", "lb")).textContent = _T("app_controls");
    var tiles = mk("div", "ctiles");
    list.forEach(function (x) {
      var c = mk("div", "ctile", "<span class='ic'></span><div><b></b><i></i></div>");
      c.querySelector(".ic").innerHTML = svg("switch");
      c.querySelector("b").textContent = x.name;
      c.dataset.acc = x.id;
      c.dataset.name = x.name;
      c.querySelector("i").textContent = hpLastUsed(x.name) || cntS((x.buttons || []).length, _T("hm_button"), _T("hm_buttons"));
      hpActive(c, function () {
        showPopup("hue-switch:" + x.id, true);
      });
      tiles.appendChild(c);
    });
    others.forEach(function (x) {
      tiles.appendChild(hpdvTile(x));
    });
    box.appendChild(tiles);
  }
  if (HM_READY) draw();
  else hmReady().then(draw, function () {});
}

/* A sheet from the bottom of the screen, for every list of choices, question and line to write in: the page behind is dimmed, the sheet slides up and, closed, slides down again. `scrim` and `sheet` are made by the caller (classes "scrim" and "asheet" or "dlg"); gives the function that closes it. */
function hpSheetOpen(scrim, sheet, after) {
  var shut = false;
  document.body.appendChild(scrim);
  document.body.appendChild(sheet);
  void sheet.offsetHeight;
  scrim.classList.add("in");
  sheet.classList.add("in");
  if (after) after();
  scrim.addEventListener("click", close);
  function close() {
    if (shut) return;
    shut = true;
    scrim.classList.remove("in");
    sheet.classList.remove("in");
    setTimeout(function () {
      scrim.remove();
      sheet.remove();
    }, 320);
  }
  return close;
}

/* The host's own questions (unsaved changes, confirmations) are sheets too. */
HueHost.sheetOpen = hpSheetOpen;

/* The list under the three dots of the room's page, as the app's: a sheet from the bottom with its choices and Cancel. */
function hpActions(items) {
  var scrim = mk("div", "scrim"),
    sheet = mk("div", "asheet"),
    close = null;
  items.concat([{ label: _T("cancel") }]).forEach(function (it, i, all) {
    var b = mk("button", "arow" + (it.danger ? " danger" : "") + (i === all.length - 1 ? " cancel" : ""));
    b.type = "button";
    b.textContent = it.label;
    b.addEventListener("click", function () {
      close();
      if (it.fn) it.fn();
    });
    sheet.appendChild(b);
  });
  close = hpSheetOpen(scrim, sheet);
}

function hpRoomPage(body, id) {
  if (!H().states[id]) {
    body.appendChild(mk("div", "empty")).textContent = _T("nothing_found");
    return;
  }
  body.parentNode.classList.add("roompg");
  if (HPAPP.editRoom === id && isAdmin()) {
    hpRoomEditPage(body, id);
    return;
  }
  HPAPP.editRoom = null;
  hpLoadLightStates();
  var name = A(id).friendly_name,
    zone = A(id).hue_type === "zone",
    admin = isAdmin(),
    head = mk("div", "rhead", "<div class='rr'><span class='nm'></span></div>"),
    row = head.querySelector(".rr");
  head.querySelector(".nm").textContent = name;
  row.insertBefore(hpRound("back", _T("back"), popBack), row.firstChild);
  if (admin) {
    row.appendChild(
      hpRound("plus", _T("app_add"), function () {
        showPopup("app-add:" + id, true);
      })
    );
    row.appendChild(
      hpRound("dots", _T("app_more"), function () {
        hpActions([
          {
            label: _T(zone ? "app_edit_zone" : "app_edit_room"),
            fn: function () {
              /* The app's edit mode of the room: its tiles are chosen, then moved, edited or deleted. */
              HPAPP.editRoom = id;
              showPopup("app-room:" + id, false);
            },
          },
          {
            label: _T(hpIsHidden(id) ? (zone ? "app_show_zone" : "app_show_room") : zone ? "app_hide_zone" : "app_hide_room"),
            fn: function () {
              hpSetHidden(id, !hpIsHidden(id));
              HPAPP.lastSig = null;
              closeSheet();
              hpShowTab("home");
            },
          },
          {
            label: _T(zone ? "app_delete_zone" : "app_delete_room"),
            danger: true,
            fn: function () {
              hpDeleteGroup(id);
            },
          },
        ]);
      })
    );
  }
  row.appendChild(hpLightToggle(id, name));
  head.appendChild(hpSlider(id));
  head.refresh = function () {
    hpGold(head, [id]);
  };
  reg(head.refresh);
  body.appendChild(head);

  var page = mk("div", "rbody");
  body.appendChild(page);

  page.appendChild(mk("div", "lb")).textContent = _T("app_my_scenes");
  hpFolderRows(page, id);
  if (!hpScenesOf(id).length) {
    /* as the app shows a room without scenes: a heading and a line about what a scene is */
    var none = mk("div", "noscn", "<b></b><span></span>");
    none.querySelector("b").textContent = _T("app_save_first_scene");
    none.querySelector("span").textContent = _T("app_save_first_scene_sub");
    page.appendChild(none);
  }

  hpRoomSections(page, id);
}

/* The lights and the controls of a room, under their labels. */
function hpRoomSections(page, id) {
  page.appendChild(mk("div", "lb")).textContent = _T("lights");
  var tiles = mk("div", "ltiles");
  hpLightsByName(id).forEach(function (lid) {
    tiles.appendChild(hpLightTile(lid, id));
  });
  page.appendChild(tiles);

  hpControls(page, id);
}

/* What can be added to a room, as the app asks it: a scene, devices, an automation, a MotionAware area. */
function hpAddPage(body, id) {
  var items = [
    [
      "i_palette",
      _T("app_add_scene"),
      function () {
        hueStartMaker("app:" + id);
      },
    ],
    [
      "s_devices",
      _T("app_add_devices"),
      function () {
        showPopup("app-adddev2:" + encodeURIComponent(A(id).friendly_name || ""), true);
      },
    ],
    [
      "i_bolt",
      _T("app_add_automation"),
      function () {
        showPopup("hue-newauto", true);
      },
    ],
    [
      "s_motion",
      _T("app_add_motionaware"),
      function () {
        showPopup("hue-mw-intro", true);
      },
    ],
  ];
  hmBox(body);
  body.appendChild(hmTitle("", _T("app_tap_to_add") + A(id).friendly_name));
  var grid = mk("div", "addgrid");
  items.forEach(function (it) {
    var t = mk("div", "atile", "<span class='ci'></span><span></span>");
    t.querySelector(".ci").innerHTML = svg(it[0]);
    t.lastChild.textContent = it[1];
    hpActive(t, it[2]);
    grid.appendChild(t);
  });
  body.appendChild(grid);
}

/* The room's or zone's own page for changing its name, devices or lights (the Hue Plus menu's, huerooms.js). */
function hpFindGroup(id, then) {
  hueplus.resources(["rooms", "zones"]).then(
    function (r) {
      var type = A(id).hue_type,
        g = (type === "zone" ? r.zones : r.rooms || []).filter(function (x) {
          return x.name === A(id).friendly_name;
        })[0];
      if (g) then(type, g);
      else toast(_T("nothing_found"));
    },
    function () {
      toast(_T("hn_couldn_t_read_the_hue_bridge"));
    }
  );
}

function hpEditGroup(id) {
  hpFindGroup(id, hrwStart);
}

function hpDeleteGroup(id) {
  hpFindGroup(id, function (type, g) {
    confirmDlg(_T(type === "zone" ? "hrw_delete_this_zone" : "hrw_delete_this_room"), function () {
      var data = { confirm: true };
      data[type] = g.id;
      callRaw("hue_plus", "delete_" + type, data).then(
        function () {
          closeSheet();
        },
        function () {
          toast(_T("hrw_couldn_t_save"));
        }
      );
    });
  });
}

HC.registerPage(
  "app-room",
  function (id) {
    return A(id).friendly_name || _T("home");
  },
  "home",
  hpRoomPage
);
HC.registerPage(
  "app-add",
  function (id) {
    return A(id).friendly_name || _T("home");
  },
  "plus",
  hpAddPage
);
