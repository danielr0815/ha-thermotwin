const sessions = new WeakMap();

const language = {
  de: {
    load: "Aktive Konfiguration laden", download: "JSON herunterladen", select: "JSON-Datei auswählen",
    apply: "Konfiguration übernehmen", safety: "Abweichende Sicherheitsgrenzen und Aktor-Sicherheitsparameter übernehmen",
    matrix: "Raumverbindungen", add: "Verbindung hinzufügen", remove: "Entfernen", noLinks: "Keine Raumverbindungen eingetragen.",
    roomA: "Raum A", roomB: "Raum B", type: "Typ", adjacency: "Nachbarschaft", conductance: "Leitwert (W/K)",
    empirical: "Empirischer Luftleitwert (W/K)", airflow: "Luftaustausch (kg/s)", probability: "Tür offen (0–1)",
    source: "Quelle", uncertainty: "Unsicherheit (0–1)", actions: "Aktion", wall: "Wand", door: "Tür",
    open: "Offener Durchgang", connected: "Verbunden", not_connected: "Nicht verbunden", unknown: "Unbekannt",
    details: "Vollständiger JSON-Entwurf", useDraft: "JSON-Änderungen in Entwurf laden",
    ready: "Entwurf geladen.", saved: "Konfiguration übernommen.", invalid: "Ungültiges Konfigurationsarchiv.",
    running: "Bereits laufende Ausnahmen aus der Datei wurden übersprungen",
    retained: "Lokal laufende Ausnahmen wurden erhalten", readyRev: "Revisionen", waiting: "Lade …",
  },
  en: {
    load: "Load active configuration", download: "Download JSON", select: "Choose JSON file",
    apply: "Apply configuration", safety: "Apply changes to safety limits and actuator safety settings",
    matrix: "Room connections", add: "Add connection", remove: "Remove", noLinks: "No room connections are configured.",
    roomA: "Room A", roomB: "Room B", type: "Type", adjacency: "Adjacency", conductance: "Conductance (W/K)",
    empirical: "Empirical air conductance (W/K)", airflow: "Air exchange (kg/s)", probability: "Door open (0–1)",
    source: "Source", uncertainty: "Uncertainty (0–1)", actions: "Action", wall: "Wall", door: "Door",
    open: "Open passage", connected: "Connected", not_connected: "Not connected", unknown: "Unknown",
    details: "Full JSON draft", useDraft: "Load JSON changes into draft",
    ready: "Draft loaded.", saved: "Configuration applied.", invalid: "Invalid configuration archive.",
    running: "The file’s already active overrides were skipped",
    retained: "Locally active overrides were retained", readyRev: "Revisions", waiting: "Loading …",
  },
};

function element(tag, attributes = {}, ...children) {
  const item = document.createElement(tag);
  for (const [key, val] of Object.entries(attributes)) {
    if (val != null) item.setAttribute(key, val);
  }
  item.append(...children);
  return item;
}

function control(label, action, disabled = false) {
  const button = element("button", {type: "button", disabled: disabled ? "" : null}, label);
  button.onclick = action;
  return button;
}

function parseArchive(text, copy) {
  const data = JSON.parse(text);
  if (!data || data.schema_version !== 1 || data.scope !== "virtual_heating_configuration"
      || !Array.isArray(data.comfort?.rooms)
      || !data.comfort.rooms.every(room => room && typeof room.id === "string")
      || (data.site_model !== null && (typeof data.site_model !== "object"
        || (data.site_model.links !== undefined && (!Array.isArray(data.site_model.links)
          || !data.site_model.links.every(link => link && typeof link === "object")))))) {
    throw new Error(copy.invalid);
  }
  return data;
}

function addRow(state) {
  const archive = state.archive;
  const rooms = archive.comfort.rooms;
  const profile = archive.site_model ??= {schema_version: 1, rooms: {}, links: []};
  const links = profile.links ??= [];
  for (let a = 0; a < rooms.length; ++a) {
    for (let b = a + 1; b < rooms.length; ++b) {
      const room_a = rooms[a].id;
      const room_b = rooms[b].id;
      if (links.some(link => [link.room_a, link.room_b].includes(room_a)
                            && [link.room_a, link.room_b].includes(room_b))) continue;
      links.push({room_a, room_b, link_type: "wall", adjacency: "unknown", source: "site_profile_prior"});
      return;
    }
  }
}

function selectCell(label, options, current, onChange, disabled) {
  const select = element("select", {"aria-label": label});
  for (const [value, name] of options) select.append(element("option", {value}, name));
  select.value = current;
  select.disabled = disabled;
  select.onchange = () => onChange(select.value);
  return element("td", {}, select);
}

function inputCell(label, current, onChange, {numeric = false, max, disabled} = {}) {
  const input = element("input", {"aria-label": label,
    type: numeric ? "number" : "text",
    min: numeric ? 0 : null, step: numeric ? "any" : null, max,
    maxlength: numeric ? null : 160,
  });
  input.value = current ?? "";
  input.disabled = !!disabled;
  input.oninput = () => {
    if (numeric && (input.validity.badInput || input.validity.rangeUnderflow || input.validity.rangeOverflow)) return;
    onChange(input.value === "" ? undefined : numeric ? input.valueAsNumber : input.value);
  };
  return element("td", {}, input);
}

function matrix(state, copy, update, refresh) {
  const archive = state.archive;
  const rooms = archive.comfort.rooms.map(room => [room.id, room.name ?? room.id]);
  const links = archive.site_model?.links ?? [];
  const columns = ["roomA", "roomB", "type", "adjacency", "conductance", "empirical", "airflow",
    "probability", "source", "uncertainty", "actions"];
  const header = element("thead", {}, element("tr", {},
    ...columns.map(column => element("th", {scope: "col"}, copy[column]))));
  const body = element("tbody");
  for (const [index, link] of links.entries()) {
    const identifier = `${copy.matrix} ${index + 1}`;
    const change = (field, rerender = false) => value => {
      if (value === undefined) delete link[field];
      else link[field] = value;
      if (link.link_type !== "door" || link.adjacency !== "connected") delete link.open_probability;
      update();
      if (rerender) refresh();
    };
    const number = (title, field, max, disabled = state.busy) => inputCell(
      `${copy[title]} · ${identifier}`, link[field], change(field), {numeric: true, max, disabled});
    const choice = (title, field, options, fallback, rerender = false) =>
      selectCell(`${copy[title]} · ${identifier}`, options, link[field] ?? fallback,
        change(field, rerender), state.busy);
    const localized = keys => keys.map(key => [key, copy[key]]);
    const remove = control(copy.remove, () => {
      links.splice(index, 1);
      update();
      refresh();
    }, state.busy);
    remove.setAttribute("aria-label", `${copy.remove} · ${identifier}`);
    body.append(element("tr", {},
      choice("roomA", "room_a", rooms), choice("roomB", "room_b", rooms),
      choice("type", "link_type", localized(["wall", "door", "open"]), "wall", true),
      choice("adjacency", "adjacency", localized(["connected", "not_connected", "unknown"]), "connected", true),
      number("conductance", "thermal_conductance_w_k", 1000000),
      number("empirical", "empirical_air_conductance_w_k", 1000000),
      number("airflow", "open_exchange_kg_s", 1000),
      number("probability", "open_probability", 1, state.busy || link.link_type !== "door" || link.adjacency !== "connected"),
      inputCell(`${copy.source} · ${identifier}`, link.source, change("source"), {disabled: state.busy}),
      number("uncertainty", "uncertainty_fraction", 1),
      element("td", {}, remove)));
  }
  if (!links.length) body.append(element("tr", {}, element("td", {colspan: columns.length}, copy.noLinks)));
  const table = element("table", {"aria-label": copy.matrix, style: "width:100%; min-width:1120px"}, header, body);
  return element("div", {},
    element("h3", {}, copy.matrix),
    element("div", {style: "overflow-x:auto; margin:0 0 12px"}, table),
    control(copy.add, () => {
      addRow(state);
      update();
      refresh();
    }, state.busy || rooms.length < 2 || links.length >= rooms.length * (rooms.length - 1) / 2));
}

function saveFile(archive) {
  const url = URL.createObjectURL(new Blob([JSON.stringify(archive, null, 2) + "\n"], {type: "application/json"}));
  const link = element("a", {href: url, download: "thermotwin-configuration-v1.json"});
  link.click();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
}

export function mountConfiguration(panel, container) {
  if (!panel.live?.can_admin) return;
  const runtime = panel.live.snapshot?.publication?.runtime_id;
  const user = panel._hass?.user?.id;
  let state = sessions.get(panel);
  if (!state || state.runtime !== runtime || state.user !== user) {
    state = {runtime, user, busy: false, confirmed: false, message: "", jsonOpen: false};
    sessions.set(panel, state);
  }
  state.container = container;
  const locale = panel._hass?.locale?.language ?? panel._hass?.language;
  const copy = locale?.startsWith("de") ? language.de : language.en;
  const currentUser = () => sessions.get(panel) === state && panel.live?.can_admin && panel._hass?.user?.id === user
    && panel.live.snapshot?.publication?.runtime_id === runtime;
  const request = async (command, payload) => {
    if (state.busy || !currentUser()) return;
    state.busy = true;
    state.message = copy.waiting;
    render();
    try {
      const result = await panel._hass.callWS({type: `thermotwin/${command}`, payload});
      if (!currentUser()) return;
      state.archive = result.archive;
      state.revisions = result.revisions;
      state.draft = undefined;
      state.confirmed = false;
      state.message = command === "config_import" ? copy.saved : copy.ready;
      if (command === "config_import") panel.refresh?.();
      if (result.skipped_active_overrides?.length) {
        state.message += ` ${copy.running} – ${result.skipped_active_overrides.join(", ")}.`;
      }
      if (result.retained_local_overrides?.length) {
        state.message += ` ${copy.retained} – ${result.retained_local_overrides.join(", ")}.`;
      }
    } catch (error) {
      if (currentUser()) state.message = error.message || copy.invalid;
    } finally {
      state.busy = false;
      if (currentUser()) render();
    }
  };

  function render() {
    const target = state.container;
    const upload = element("input", {type: "file", accept: ".json,application/json", "aria-label": copy.select});
    upload.disabled = state.busy || !state.revisions;
    upload.onchange = async () => {
      const file = upload.files[0];
      if (!file || state.busy || !currentUser()) return;
      try {
        const archive = parseArchive(await file.text(), copy);
        if (!currentUser() || state.busy) return;
        state.archive = archive;
        state.draft = undefined;
        state.confirmed = false;
        state.message = copy.ready;
      } catch (error) {
        state.message = error.message || copy.invalid;
      }
      render();
    };
    const actions = element("div", {class: "actions"},
      control(copy.load, () => request("config_export", {}), state.busy),
      control(copy.download, () => saveFile(state.archive), state.busy || !state.archive),
      upload);
    const message = element("p", {role: "status", class: "hint"}, state.message);
    target.replaceChildren(actions, message);
    if (!state.archive) return;

    const revision = Object.entries(state.revisions ?? {}).map(([key, value]) => `${key} ${value}`).join(" · ");
    target.append(element("p", {class: "hint"}, `${copy.readyRev} ${revision}`));
    const sync = () => {
      state.draft = undefined;
      area.value = JSON.stringify(state.archive, null, 2);
    };
    target.append(matrix(state, copy, sync, render));
    const area = element("textarea", {"aria-label": copy.details, rows: 14, spellcheck: "false",
      style: "width:100%; font-family:monospace; color:inherit; background:var(--panel-card);"});
    area.value = state.draft ?? JSON.stringify(state.archive, null, 2);
    area.disabled = state.busy;
    area.oninput = () => { state.draft = area.value; };
    const details = element("details", {style: "margin:12px 0"},
      element("summary", {}, copy.details), area, control(copy.useDraft, () => {
        try {
          state.archive = parseArchive(area.value, copy);
          state.draft = undefined;
          state.message = copy.ready;
        } catch (error) {
          state.message = error.message || copy.invalid;
        }
        render();
      }, state.busy));
    details.open = state.jsonOpen;
    details.ontoggle = () => { if (details.isConnected) state.jsonOpen = details.open; };
    const confirmation = element("input", {type: "checkbox"});
    confirmation.checked = state.confirmed;
    confirmation.disabled = state.busy;
    confirmation.onchange = () => { state.confirmed = confirmation.checked; };
    const apply = control(copy.apply, () => {
      if (area.value !== JSON.stringify(state.archive, null, 2) && state.draft !== undefined) {
        try {
          state.archive = parseArchive(area.value, copy);
          state.draft = undefined;
        } catch (error) {
          state.message = error.message || copy.invalid;
          render();
          return;
        }
      }
      request("config_import", {archive: state.archive, expected_revisions: state.revisions,
        allow_safety_changes: state.confirmed});
    }, state.busy || !state.revisions || !panel.live.can_control);
    target.append(details, element("div", {class: "actions"},
      element("label", {class: "check"}, confirmation, copy.safety), apply));
  }

  render();
}
