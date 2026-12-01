/* Inside Home Control, a switch's and a sensor's settings are drawn with Home Control's own controls (rows, the segmented control, drop-downs), not the Hue panel's app pages. What is read and written is the
 same as the panel's (the data functions of huemenu.js, huedevice.js and huecontact.js). This file is built into menu.js only. */

function hcRow(icon, title, o) {
  var row = pill(icon, title, o || {});
  if (o && o.danger) row.classList.add("danger");
  return row;
}

function hcText(value) {
  return function () {
    return value;
  };
}

function hcMissing(box) {
  box.appendChild(hcRow("info", _T("nothing_found")));
}

function hcRoomRow(r, id) {
  var room = hpRoomOfDevice(r, id);
  return hcRow("home", _T("app_room"), {
    val: hcText(room ? room.name : _T("hm_the_whole_home")),
    tap: room
      ? function () {
          hrwStart(room.type === "zone" ? "zone" : "room", room);
        }
      : null,
  });
}

function hcNameRow(icon, id, name) {
  var can = hueplus.has(H(), "set_name");
  return hcRow(icon, name, {
    sub: hcText(can ? _T("hn_rename") : ""),
    tap: can
      ? function () {
          delete HPRENAME[id];
          showPopup("app-rename:" + id, true);
        }
      : null,
  });
}

/* ---- the list: switches, dials and sensors together ---- */

function hcSwitches(b) {
  hmLoad(b, ["accessories", "controls", "rooms", "zones"], function (box, r) {
    var switches = r.accessories || [],
      isSwitch = {};
    switches.forEach(function (x) {
      isSwitch[x.id] = true;
    });
    var sensors = (r.controls || []).filter(function (x) {
      return !isSwitch[x.id];
    });
    if (!switches.length && !sensors.length) return hcMissing(box);
    function where(id) {
      var room = hpRoomOfDevice(r, id);
      return room ? room.name : "";
    }
    if (switches.length) box.appendChild(sep(_T("hm_switches"), "cog"));
    switches.forEach(function (x) {
      box.appendChild(
        hcRow("cog", x.name, {
          sub: hcText([where(x.id), cntS((x.buttons || []).length, _T("hm_button"), _T("hm_buttons"))].filter(Boolean).join(" · ")),
          tap: function () {
            showPopup("hue-switch:" + x.id, true);
          },
        })
      );
    });
    if (sensors.length) box.appendChild(sep(_T("hc_sensors"), "motion"));
    sensors.forEach(function (x) {
      box.appendChild(
        hcRow(hpdvIcon(x) === "contact" ? "lock" : "motion", x.name, {
          sub: hcText([where(x.id), hpdvLine(x)].filter(Boolean).join(" · ")),
          tap: function () {
            showPopup("hue-device:" + x.id, true);
          },
        })
      );
    });
  });
}

/* ---- a switch ---- */

function hcSwitchPage(b, id) {
  hmGuard(hmdKey("acc", id));
  hmLoad(b, ["accessories", "scenes", "rooms", "zones"], function (box, r) {
    var x = (r.accessories || []).filter(function (y) {
      return y.id === id;
    })[0];
    if (!x) return hcMissing(box);
    var buttons = x.buttons || [],
      part = mk("div");
    box.appendChild(hcNameRow("cog", id, x.name));
    box.appendChild(hcRoomRow(r, id));
    /* the part below follows the button chosen, drawn again where it is: the popup stays */
    function draw() {
      part.innerHTML = "";
      var n = HPSW.sel[id] || (buttons[0] && buttons[0].number),
        btn = buttons.filter(function (y) {
          return y.number === n;
        })[0];
      if (!btn) return;
      if (buttons.length > 1)
        part.appendChild(
          seg(
            buttons.map(function (y) {
              return [y.number, hpButtonLook(x, y).name];
            }),
            n,
            function (value) {
              HPSW.sel[id] = value;
              draw();
              refresh();
            }
          )
        );
      var target = hmBtnTargets(r, x, btn),
        room = hpRoomOfDevice(r, id);
      part.appendChild(
        hcRow("lights", _T("app_button_controls"), {
          val: hcText(_T("lights")),
          tap: function () {
            showPopup("app-btnctl:" + x.id + "|" + btn.number, true);
          },
        })
      );
      part.appendChild(
        hcRow("home", _T("app_selected_lights"), {
          val: hcText(target.name || (room ? room.name : _T("hm_the_whole_home"))),
          tap: hueplus.has(H(), "set_button_lights")
            ? function () {
                showPopup("app-btnlights:" + x.id + "|" + btn.number, true);
              }
            : null,
        })
      );
      part.appendChild(sep(_T("hm_behavior"), "tune"));
      HM_PRESSES.forEach(function (p) {
        var held = p[0] === "long" && hmHoldRepeats(x, btn);
        part.appendChild(
          hcRow("power", _T(p[1]), {
            val: function () {
              var spec = hmPressSpec(x, btn, p[0]),
                kind = hmPressKind(spec),
                names = hmPressScenes(spec).map(function (sid) {
                  return hmSceneName(r, sid);
                });
              return kind === "scene" ? names[0] || _T("hm_single_scene") : kind === "cycle" || kind === "time" ? hmPressSummary(r, spec) : hpKindTitle(kind);
            },
            tap: held
              ? null
              : function () {
                  showPopup("app-press:" + x.id + "|" + btn.number + "|" + p[0], true);
                },
          })
        );
      });
    }
    box.appendChild(part);
    draw();
    box.appendChild(
      hcRow("trash", _T("hm_delete"), {
        danger: true,
        tap: function () {
          hmRemoveDevice(x.id, null);
        },
      })
    );
  });
}

/* ---- a sensor ---- */

function hcContactSettings(box, r, d) {
  var st = hpctState(r, d);
  if (!st) {
    box.appendChild(hcRow("info", _T("ct_set_in_app")));
    return;
  }
  if (!isAdmin() || !hueplus.has(H(), "update_automation")) return;
  var draft = st.draft,
    group = hpctGroup(r, draft.group);
  function row(icon, title, value, key) {
    return hcRow(icon, title, {
      val: hcText(value),
      tap: function () {
        showPopup(key + ":" + d.id, true);
      },
    });
  }
  box.appendChild(sep(_T("hm_behavior"), "tune"));
  box.appendChild(row("home", _T("app_selected_lights"), group ? group.name : "", "hue-ct-lights"));
  box.appendChild(row("lights", _T("ct_opened"), hpctActionName(r, draft.open), "hue-ct-open"));
  box.appendChild(row("power", _T("ct_closed"), hpctActionName(r, draft.close), "hue-ct-close"));
  guardUnsaved({
    dirty: function () {
      return !!HPCT[d.id] && JSON.stringify(HPCT[d.id].draft) !== HPCT[d.id].base;
    },
    save: function (leave) {
      return hpctSave(r, d).then(leave, function () {});
    },
    discard: function () {
      delete HPCT[d.id];
    },
  });
}

function hcDevicePage(b, id) {
  hmLoad(b, ["controls", "rooms", "zones", "automations", "scenes"], function (box, r, again) {
    var d = hpdvFind(r, id);
    if (!d) return hcMissing(box);
    var icon = hpdvIcon(d) === "contact" ? "lock" : "motion",
      contact = (d.services || []).some(function (s) {
        return s.type === "contact";
      });
    box.appendChild(hcNameRow(icon, id, d.name));
    box.appendChild(hcRoomRow(r, id));
    if (isAdmin() && hueplus.has(H(), "set_sensor_enabled"))
      (d.services || [])
        .filter(function (s) {
          return typeof s.enabled === "boolean";
        })
        .forEach(function (s) {
          var row = pill("power", hpdvTypeName(s.type), {
            on: function () {
              return s.enabled;
            },
            val: function () {
              return _T(s.enabled ? "dv_on" : "dv_off");
            },
            tap: function () {
              hpdvSwitch(s, d, again);
            },
          });
          box.appendChild(row);
        });
    if (contact) hcContactSettings(box, r, d);
    box.appendChild(sep(_T("dv_readings"), "info"));
    (d.services || []).forEach(function (s) {
      box.appendChild(hcRow("info", hpdvTypeName(s.type), { sub: hcText(hpdvTime(s.changed)), val: hcText(hpdvValue(s) || "-") }));
    });
    if (d.battery !== null && d.battery !== undefined) box.appendChild(hcRow("battery", _T("dv_battery"), { val: hcText(d.battery + "%") }));
  });
}

/* ---- the choices of a contact sensor ---- */

function hcctPage(b, id, draw) {
  hmLoad(b, ["controls", "rooms", "zones", "automations", "scenes"], function (box, r) {
    var d = hpdvFind(r, id),
      st = d && (HPCT[id] || hpctState(r, d));
    if (!st) return hcMissing(box);
    draw(box, r, st.draft);
  });
}

/* A row that is one of several choices; choosing goes back. */
function hcChoice(box, title, chosen, pick) {
  box.appendChild(
    pill("check", title, {
      check: chosen,
      tap: function () {
        pick();
        popBack();
      },
    })
  );
}

function hcctLights(b, id) {
  hcctPage(b, id, function (box, r, draft) {
    hpctGroups(r).forEach(function (g) {
      hcChoice(
        box,
        g.name,
        function () {
          return draft.group === g.id;
        },
        function () {
          hpctSetGroup(r, draft, g);
        }
      );
    });
  });
}

/* The behaviour on opening, or on closing (with how it closes and the time-out). */
function hcctPart(part) {
  return function (b, id) {
    hcctPage(b, id, function (box, r, draft) {
      var choices = hpctScenes(r, draft.group)
        .map(function (s) {
          return [s.id, s.name];
        })
        .concat(hpctBright(r, draft.group) ? [] : [["bright", _T("ct_bright")]])
        .concat([
          ["all_off", _T("dv_off")],
          ["do_nothing", _T("hm_do_nothing")],
          ["previous_state", _T("ct_last_on_state")],
        ]);
      if (part === "close") {
        var modes = [["closed", _T("dv_closed")]].concat(
          HPCT_AFTER.map(function (n) {
            return ["after:" + n, _T("ct_after_set_time") + " · " + hpctMinutes(n)];
          })
        );
        box.appendChild(
          dropRow(
            _T("ct_what_next"),
            modes.map(function (m) {
              return m[1];
            }),
            function () {
              var now = draft.mode === "after" ? "after:" + draft.after : "closed";
              return (modes.filter(function (m) {
                return m[0] === now;
              })[0] || modes[0])[1];
            },
            function (label) {
              var m = modes.filter(function (x) {
                return x[1] === label;
              })[0][0];
              draft.mode = m === "closed" ? "closed" : "after";
              if (m !== "closed") draft.after = Number(m.split(":")[1]);
              refresh();
            },
            "clock"
          )
        );
        var timeouts = HPCT_TIMEOUT.map(function (n) {
          return [n, n ? hpctMinutes(n) : _T("ct_disabled")];
        });
        var timeout = dropRow(
          _T("ct_open_timeout"),
          timeouts.map(function (t) {
            return t[1];
          }),
          function () {
            return draft.timeout ? hpctMinutes(draft.timeout) : _T("ct_disabled");
          },
          function (label) {
            draft.timeout = timeouts.filter(function (t) {
              return t[1] === label;
            })[0][0];
            refresh();
          },
          "clock"
        );
        box.appendChild(timeout);
        reg(function () {
          timeout.style.display = draft.mode === "closed" ? "" : "none";
        });
      }
      box.appendChild(sep(_T("hm_behavior"), "tune"));
      choices.forEach(function (c) {
        box.appendChild(
          pill("palette", c[1], {
            check: function () {
              return draft[part] === c[0];
            },
            tap: function () {
              draft[part] = c[0];
              refresh();
            },
          })
        );
      });
    });
  };
}

HP_PAGES["hue-switches"] = ["hc_switches_sensors", "cog", hcSwitches];
HP_PAGES["hue-switch"] = ["app_switch_settings", "cog", hcSwitchPage];
HP_PAGES["hue-device"] = ["dv_device", "info", hcDevicePage];
HP_PAGES["hue-ct-lights"] = ["app_selected_lights", "home", hcctLights];
HP_PAGES["hue-ct-open"] = ["ct_opened", "lights", hcctPart("open")];
HP_PAGES["hue-ct-close"] = ["ct_closed", "power", hcctPart("close")];
