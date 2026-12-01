/* Home Control's Hue Plus menu, in the dashboard's Settings: Automations and Settings. Scenes and syncs are not here: they are rows, popups and the lights master of the dashboard itself. */

var HP_ROOT_TAB = "settings";

function hpRootTabs() {
  return [
    { id: "automations", title: _T("automations"), build: hpAutomationsTab },
    { id: "settings", title: _T("app_settings"), build: hpSettingsTab },
  ];
}

function hpRootPage(b) {
  var bar = mk("div"),
    body = mk("div");
  function show(id) {
    HP_ROOT_TAB = id;
    bar.innerHTML = "";
    bar.appendChild(
      seg(
        hpRootTabs().map(function (t) {
          return [t.id, t.title];
        }),
        id,
        show
      )
    );
    body.innerHTML = "";
    hpRootTabs()
      .filter(function (t) {
        return t.id === id;
      })[0]
      .build(body);
    refresh();
  }
  b.appendChild(bar);
  b.appendChild(body);
  show(hpRootTabs().some(function (t) { return t.id === HP_ROOT_TAB; }) ? HP_ROOT_TAB : "settings");
}

HP_PAGES["stg-hue"] = ["hue_plus", HP_ICON, hpRootPage];
