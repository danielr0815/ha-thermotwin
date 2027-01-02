// Commission a passive model. Drafts never leave the browser until confirmed.
export class InstallationDialog {
  constructor(panel, node) {
    this.panel = panel;
    this.node = node;
    this.t = (de, en) => panel.languageIndex === 0 ? de : en;
    this.body = node("div", {class: "comfort-body"});
    this.actions = node("div", {class: "actions"});
    this.notice = node("span", {role: "status"});
    this.dialog = node("dialog", {class: "comfort installation", "aria-labelledby": "setup-heading"},
      node("div", {class: "comfort-row comfort-head"}, node("h2", {id: "setup-heading"}, panel.t("installation")),
        panel.pilotStop(), this.button(this.t("Schließen", "Close"), () => this.close())),
      this.body, node("div", {class: "comfort-row comfort-foot"}, this.notice, this.actions));
    this.dialog.oncancel = () => this.close();
    panel.shadowRoot.append(this.dialog);
    this.dialog.showModal();
    this.visible = () => {
      clearTimeout(this.timer);
      if (!document.hidden && this.reading) this.request("get");
    };
    document.addEventListener("visibilitychange", this.visible);
    this.request("get");
  }

  close() {
    clearTimeout(this.timer);
    if (this.templateURL) URL.revokeObjectURL(this.templateURL);
    document.removeEventListener("visibilitychange", this.visible);
    this.dialog.remove();
    this.panel.installationDialog = null;
  }

  button(title, click, style = "") {
    const button = this.node("button", {type: "button", class: style}, title);
    button.onclick = click;
    return button;
  }

  calibration(body, physics) {
    const {node, t} = this;
    const {calibration: c, result, busy} = physics;
    if (!c) return;
    const box = node("details", {}, node("summary", {}, t("Durchfluss und Messunsicherheit", "Flow and uncertainty")));
    box.append(node("p", {}, t("Nur für den Modellvergleich. Originalwerte bleiben erhalten.", "Comparison only. Configured values are preserved.")));
    box.append(node("p", {}, t("Druckstufe ", "Pressure stage "), String(c.stage ?? "–"), " · ",
      t("Letzte Berechnungen ", "Recent runs "), c.versions.map(v => this.date(v)).join(", ") || "–"));
    const fmt = n => Number.isFinite(n) ? n.toFixed(1) : "–";
    const primary = result?.hydraulics?.primary_supply;
    if (primary) box.append(node("p", {}, t("Primärvorlauf vor Mischer · Versuch, nicht angewendet",
      "Primary supply before mixer · trial only, not applied"), " · n=", String(primary.n),
      t(" · KNX-Zuschlag ", " · KNX adjustment "), fmt(primary.offset_k),
      t(" K · Prüffehler vorher / nachher ", " K · test MAE before / after "),
      fmt(primary.raw_mae_k), " / ", fmt(primary.corrected_mae_k), " K"));
    for (const [key, config] of Object.entries(c.circuits)) {
      const row = node("details", {}, node("summary", {}, key, " · ", fmt(config.configured), " l/h",
        config.locked ? t(" · gesperrt", " · locked") : ""));
      const send = (operation, value) => this.request("calibration", {
        scope: c.scope, version: c.version, circuit: key, operation, value
      });
      const path = result?.hydraulics?.circuits[key];
      const b = path?.balance;
      row.append(node("p", {}, t("Konfiguriert · ", "Configured · "), fmt(config.configured), " l/h · ",
        String(config.count), t(" Ablesungen", " readings")));
      if (b) row.append(node("p", {}, t("Indirekte Bilanz ", "Indirect balance "), fmt(b.flow_lph),
        " l/h · ", t("Sensitivität ", "Sensitivity "), fmt(b.low_lph), " – ", fmt(b.high_lph),
        " l/h · n=", String(b.n), " · ", t("Spätere Werte ausgeschlossen ", "Later readings excluded "), String(path.excluded)));
      row.append(node("p", {}, t("Separater Versuch ", "Separate trial "), fmt(path?.trial_lph),
        " l/h · ", t("Fühlerabweichung nicht eindeutig bestimmt", "Probe error not uniquely identified")));
      for (const test of path?.transport_trials ?? []) {
        if (test.best) row.append(node("p", {}, t("Rohrfühler · Szenarien ", "Probe · scenarios "),
          String(test.variants), t(" · Fehler 25–45 min ", " · error 25–45 min "), fmt(test.best.mae_25_45), " K"));
      }
      if (!busy && !this.state.busy) {
        row.append(this.button(config.locked ? t("Freigeben", "Unlock") : t("Sperren", "Lock"),
          () => send("lock", !config.locked)));
        if (config.count && !config.locked) row.append(this.button(t("Messreihe zurücksetzen", "Reset readings"), () => {
          if (window.confirm(t("Lokale Messreihe für diesen Kreis entfernen?", "Remove local readings for this circuit?"))) send("reset", true);
        }));
        if (c.stage === 1 && !config.locked) {
          const field = node("textarea", {"aria-label": t("Messreihe als JSON", "JSON observations"), rows: 3});
          field.placeholder = '[{"trial":"A","ts":…,"solo":true,"stable_s":…,"power_w":…,"knx_vl_fbh_c":…,"knx_rl_c":…,"knx_vl_age_s":…,"knx_rl_age_s":…}]';
          row.append(node("p", {}, t("Einzelkreisversuche als JSON · Zeit in Unix-Sekunden. Ersetzt die bisherige Reihe.",
            "Solo trials as JSON · Unix seconds. Replaces previous readings.")), field,
            this.button(t("Messreihe speichern", "Save readings"), () => {
              try { send("balance", JSON.parse(field.value)); }
              catch { this.notice.textContent = t("Ungültiges JSON", "Invalid JSON"); }
            }));
        }
      }
      box.append(row);
    }
    if (!busy && !this.state.busy) {
      box.append(node("p", {}, t("Brutto-Außenfläche einschließlich Fenster · leer löscht die Annahme",
        "Gross facade including windows · clear to remove")));
      for (const [key, area] of Object.entries(c.facades ?? {})) {
        const name = this.state.assignments?.zones?.[key]?.name ?? key;
        const field = node("input", {type: "number", min: 0, max: 10000, step: "any", "aria-label": name + " m²"});
        field.value = area ?? "";
        box.append(node("div", {class: "comfort-row"}, name, field, " m²",
          this.button(t("Fläche speichern", "Save area"), () => {
            if (field.reportValidity()) this.request("calibration", {
              scope: c.scope, version: c.version, circuit: key, operation: "facade",
              value: field.value === "" ? null : field.valueAsNumber
            });
          })));
      }
    }
    body.append(box);
  }

  network(detail, trial, fmt) {
    const {node, t} = this;
    if (!trial) return;
    const section = node("details", {}, node("summary", {}, t("Boden, Raum und Gebäude", "Floor, room and building")));
    if (!trial.metrics) {
      section.append(node("p", {}, t("Zu wenige unabhängige Heizverläufe", "Insufficient independent heating periods")));
    } else {
      section.append(node("p", {}, String(trial.met), t(" von 10 Zielen erreicht · ", " of 10 targets met · "),
        String(trial.missing), t(" ohne Nachweis", " without evidence")));
      section.append(node("p", {}, t("Mittlerer Fehler in K · aktiv / Versuch / Rekonstruktion mit bekannten Eingängen",
        "Mean absolute error in K · current / trial / replay with known inputs")));
      for (const [h, cells] of Object.entries(trial.metrics)) {
        for (const [name, label] of [["heating", t("Heizen", "Heating")], ["tail", t("Nachlauf", "Residual heat")]]) {
          const m = cells[name];
          section.append(node("div", {}, h + " h · " + label + " · " +
            [m.previous_mae_k, m.mae_k, m.forced_mae_k].map(fmt).join(" / ") + " · n=" + m.test,
            m.within == null ? t(" · offen", " · pending") : m.within ? t(" · erreicht", " · met") : t(" · verfehlt", " · missed")));
        }
      }
    }
    detail.append(section);
  }

  get reading() {
    return !this.trial && !this.draft && (this.state?.busy || this.state?.air_learning?.busy || this.state?.physics?.busy || (this.state?.status === "idle" && this.state.starter?.status === "reading"));
  }

  async request(action, payload = {}, quick = false) {
    if (this.wait || !this.panel.live?.can_admin || !this.dialog.isConnected) return;
    clearTimeout(this.timer);
    this.wait = true;
    const msg = {type: "thermotwin/installation", action, payload};
    if (this.state) msg.revision = this.state.revision;
    this.dialog.setAttribute("aria-busy", "true");
    this.actions.inert = true;
    this.body.inert = true;
    const {t} = this;
    if (action !== "get" || !this.state) this.notice.textContent = t("Wird geladen …", "Loading…");
    try {
      const state = await this.panel._hass.callWS(msg);
      if (!this.dialog.isConnected || !this.panel.live?.can_admin) return;
      if (action === "rehearse") {
        this.trial.result = state;
        this.render();
        return;
      }
      this.trial = null;
      const keep = this.state?.status === state.status && action === "get";
      this.state = state;
      this.draft = null;
      if (action === "suggest") this.createDraft(quick);
      if (["apply", "revert", "enroll"].includes(action)) {
        this.panel.roomForecastCard?.refresh();
        this.panel.requestObservation();
      }
      this.render(keep);
      if (this.reading && !document.hidden) this.timer = setTimeout(() => this.request("get"), 2500);
    } catch (error) {
      this.notice.textContent = action === "revert"
        ? t("Rücknahme gesperrt. Bitte Signalzuordnung und geänderte Programme prüfen.",
            "Rollback blocked. Check sensor assignments and changed schedules.")
        : t("Vorgang fehlgeschlagen. Angaben und Verbindung prüfen.", "Request failed. Check entries and connection.");
      if (!this.actions.querySelector(".reload")) {
        this.actions.append(this.button(t("Neu laden", "Reload"), () => this.request("get"), "reload"));
      }
    } finally {
      this.wait = false;
      this.actions.inert = this.body.inert = false;
      this.dialog.removeAttribute("aria-busy");
    }
  }

  createDraft(quick) {
    this.choices = this.state.candidates;
    if (this.state.starter) {
      const {assignment, assignments: current} = this.state;
      if (this.state.status !== "idle" || !assignment || !current || this.panel.live.mode !== "observe") {
        throw new Error("Installation changed");
      }
      const zones = Object.entries(current.zones).map(([key, zone]) => ({
        ...structuredClone(zone), key,
        circuits: Object.entries(zone.paths).filter(([, part]) => part.own)
          .map(([path]) => ({...structuredClone(current.circuits[path]), path})),
      }));
      for (const zone of zones) for (const [path, part] of Object.entries(zone.paths)) {
        part.allocate = zones.filter(z => Object.hasOwn(z.paths, path)).length > 1
          || part.meters !== current.circuits[path].length_m;
      }
      this.draft = {step: 0, assignment, pressure_stage: current.pressure_stage, pump: current.pump, outdoor: current.outdoor, outdoor_humidity: current.outdoor_humidity,
        supply: current.supply, ages: {}, zones};
      return;
    }
    const find = (role, area) => this.choices.filter(c => c.role === role && (!area || c.area === area));
    const single = (role, area) => {
      const list = find(role, area);
      return list.length === 1 ? list[0].entity_id : "";
    };
    const areas = new Set(find("valve_command").map(c => c.area).filter(Boolean));
    const zones = [];
    for (const area of areas) {
      const sensors = find("room_temperature", area);
      if (!sensors.length) continue;
      const co2 = single("co2", area);
      const device = co2 && find("co2", area)[0].device_id;
      const primary = sensors.filter(c => device && c.device_id === device);
      const backup = sensors.find(c => c.platform === "knx" && c !== primary[0]);
      const paired = sensors.length === 2 && primary.length === 1 && backup;
      const valves = find("valve_command", area);
      zones.push({name: area, indoor: paired ? primary[0].entity_id : single("room_temperature", area),
        indoor_backup: paired ? backup.entity_id : "", co2, humidity: single("humidity", area),
        windows: find("window_contact", area).map(c => c.entity_id),
        circuits: valves.map(c => ({valve: c.entity_id,
          return_sensor: valves.length === 1 ? single("return_temperature", area) : ""}))});
    }
    this.draft = {step: 0, quick, pump: single("pump_command"), outdoor: single("outdoor_temperature"),
      supply: single("supply_temperature"), ages: {}, zones: zones.length ? zones : [this.blankZone()]};
  }

  blankZone() { return {windows: [""], circuits: [{}]}; }

  select(title, role, owner, key, optional = false) {
    const {t} = this;
    const entries = this.choices.filter(c => c.roles.includes(role)).map(c => [
      c.entity_id, (c.area ? c.area + " · " : "") + (c.name === c.entity_id ? c.name : c.name + " (" + c.entity_id + ")"),
    ]);
    const fixed = this.draft.assignment && ["pump", "indoor", "valve"].includes(key);
    if ((fixed || (key === "indoor_backup" && owner[key])) && !entries.some(([id]) => id === owner[key])) {
      entries.push([owner[key], owner[key]]);
    }
    const field = this.panel.select(title, owner[key] ?? "",
      [["", optional ? t("Keine Angabe", "Not set") : t("Bitte auswählen", "Choose…")], ...entries],
      fixed ? null : value => { owner[key] = value; });
    field.querySelector("select").required = !optional;
    return field;
  }

  quantity(title, owner, key, min, max, optional = false) {
    const label = this.panel.input(title, owner[key], value => { owner[key] = value ? Number(value) : null; },
      {type: "number", min, max, step: "any"});
    label.querySelector("input").required = !optional;
    return label;
  }

  zoneFields(zone, i) {
    const {node, t, draft} = this;
    const optional = draft.quick ? " (optional)" : "";
    const block = node("div", {class: "scan-zone grid"});
    const heading = (label, array, index) => node("div", {class: "comfort-row"},
      node("h3", {}, label + " " + (index + 1)), draft.assignment || array.length < 2 ? "" :
        this.button(t("Entfernen", "Remove"), () => { array.splice(index, 1); this.render(true); }));
    const name = this.panel.input(t("Zonenname", "Zone name"), zone.name,
      value => { zone.name = value.trim(); }, {required: "", maxlength: 80, pattern: ".*\\S.*"});
    name.querySelector("input").readOnly = Boolean(draft.assignment);
    const indoor = this.select(t("Raumtemperatur", "Air temperature"), "room_temperature", zone, "indoor");
    const backup = this.select(t("Ersatzfühler (optional)", "Backup temperature sensor (optional)"),
      "room_temperature", zone, "indoor_backup", true);
    const validate = () => backup.querySelector("select").setCustomValidity(
      zone.indoor_backup && zone.indoor_backup === zone.indoor
        ? t("Wähle einen anderen Ersatzfühler.", "Choose a different backup sensor.") : "");
    for (const field of [indoor, backup]) field.addEventListener("change", validate);
    validate();
    block.append(heading(t("Zone", "Zone"), draft.zones, i), name, indoor, backup,
      this.quantity(t("Fläche (m²)", "Area (m²)") + optional, zone, "area_m2", .1, 10000, draft.quick),
      this.quantity(t("Höhe (m)", "Height (m)") + optional, zone, "height_m", .1, 100, draft.quick),
      this.select(t("CO₂ (optional)", "CO₂ (optional)"), "co2", zone, "co2", true),
      this.select(t("Luftfeuchte (optional)", "Humidity (optional)"), "humidity", zone, "humidity", true));
    if (!zone.windows.length) zone.windows.push("");
    zone.windows.forEach((value, j) => {
      block.append(node("div", {class: "comfort-row"},
        this.select(t("Fenster ", "Window ") + (j + 1) + optional, "window_contact", zone.windows, j, draft.quick),
        zone.windows.length === 1 ? "" : this.button(t("Entfernen", "Remove"), () => {
          zone.windows.splice(j, 1);
          this.render(true);
        })));
    });
    block.append(this.button(t("+ Fenster", "+ Window"), () => { zone.windows.push(""); this.render(true); }));
    zone.circuits.forEach((loop, j) => {
      block.append(heading(t("Heizkreis", "Circuit"), zone.circuits, j),
        this.select(t("Ventilanforderung", "Valve demand"), "valve_command", loop, "valve"),
        this.quantity(t("Rohrlänge (m)", "Pipe length (m)") + optional, loop, "length_m", .01, 2000, draft.quick),
        ...(draft.pressure_stage ? [1, 2, 3].map(stage =>
          this.quantity(t("Durchfluss Stufe ", "Flow stage ") + stage + " (l/h, optional)",
            loop.flow_by_stage_lph ??= {}, String(stage), .01, 2000, true))
          : [this.quantity(t("Durchfluss (l/h, optional)", "Flow (l/h, optional)"), loop, "flow_lph", .01, 2000, true)]),
        this.select(t("Rücklauf (optional)", "Return (optional)"), "return_temperature", loop, "return_sensor", true));
    });
    if (draft.assignment) {
      for (const [path, part] of Object.entries(zone.paths)) {
        if (part.allocate) {
          block.append(this.quantity(t("Rohranteil in dieser Zone (m) · ", "Pipe in this zone (m) · ") + path,
            part, "meters", .001, 2000));
        }
      }
    } else block.append(this.button(t("+ Heizkreis", "+ Circuit"), () => { zone.circuits.push({}); this.render(true); }));
    return block;
  }

  selection() {
    const {pump, outdoor, supply, zones, ages, assignment} = this.draft;
    const proposal = {pump, outdoor: outdoor || null, supply: supply || null, zones: Object.create(null), circuits: Object.create(null)};
    if (this.draft.pressure_stage) proposal.pressure_stage = this.draft.pressure_stage;
    const ids = new Set([pump, outdoor, supply]);
    if (this.draft.outdoor_humidity) {
      proposal.outdoor_humidity = this.draft.outdoor_humidity;
      ids.add(proposal.outdoor_humidity);
    }
    if (assignment) for (const key of ["fallback_outdoor", "hall"]) {
      const sensor = this.state.assignments[key];
      if (sensor) {
        proposal[key] = sensor;
        ids.add(sensor);
      }
    }
    let counter = 0;
    zones.forEach((zone, i) => {
      const {indoor, area_m2, height_m, windows, co2, name} = zone;
      const paths = Object.create(null);
      for (const loop of zone.circuits) {
        const path = loop.path ?? "loop_" + (++counter);
        const {valve, length_m, flow_lph, return_sensor} = loop;
        paths[path] = {meters: length_m ?? null, own: true};
        proposal.circuits[path] = {valve, length_m: length_m ?? null, flow_lph: flow_lph || null, return_sensor: return_sensor || null};
        if (proposal.pressure_stage) {
          delete proposal.circuits[path].flow_lph;
          proposal.circuits[path].flow_by_stage_lph = {...loop.flow_by_stage_lph};
        }
        ids.add(valve).add(return_sensor);
      }
      if (assignment) for (const [path, part] of Object.entries(zone.paths)) {
        if (part.allocate) paths[path] = {own: part.own, meters: part.meters};
      }
      const key = zone.key ?? "zone_" + (i + 1);
      proposal.zones[key] = {name, indoor, area_m2: area_m2 ?? null, height_m: height_m ?? null,
        windows: windows.filter(Boolean), co2: co2 || null, paths};
      if (zone.indoor_backup) {
        proposal.zones[key].indoor_backup = zone.indoor_backup;
        ids.add(zone.indoor_backup);
      }
      if (zone.neighbor) {
        proposal.zones[key].neighbor = zone.neighbor;
        ids.add(zone.neighbor);
      }
      if (zone.humidity) {
        proposal.zones[key].humidity = zone.humidity;
        ids.add(zone.humidity);
      }
      ids.add(indoor).add(co2);
      windows.forEach(id => ids.add(id));
    });
    const identities = Object.fromEntries(this.choices.filter(c => ids.has(c.entity_id)).map(c => [c.entity_id, c.identity]));
    return {proposal, identities, ...(assignment ? {assignment} : {}),
      ages: Object.fromEntries(Object.entries(ages).filter(([id, value]) => ids.has(id) && value))};
  }

  draftFields() {
    const {node, t, draft, body, actions} = this;
    const step = draft.step;
    body.append(node("p", {class: "scan-steps"}, draft.quick ? t("Schnellstart · ", "Quick start · ") : "", (step + 1) + " / 3  ·  " +
      [t("Pumpengruppe", "Pump group"), t("Luftzonen und Heizkreise", "Zones and circuits"),
        t("Messwertalter und Bestätigung", "Reading age and confirmation")][step]));
    if (!step) {
      body.append(node("p", {}, draft.assignment ? t("Ergänze die fehlenden Angaben für das Vollmodell. Pumpe, Zonen und Ventile bleiben zugeordnet. Der Schnellstart bleibt bis zur gemeinsamen Übernahme aktiv.",
        "Complete the missing details for the full model. Pump, zones and valves stay assigned. Quick start remains active until you apply all zones together.")
        : t("Die Vorschläge stammen aus Home Assistant. Prüfe jede Zuordnung. ThermoTwin liest nur den Verlauf.",
        "Suggestions come from Home Assistant. Check each assignment. ThermoTwin only reads the history.")),
        this.select(t("Pumpenanforderung", "Pump demand"), "pump_command", draft, "pump"),
        this.panel.select(t("Konstantdruckstufe der Pumpe", "Pump constant pressure stage"),
          String(draft.pressure_stage ?? ""),
          [...(this.state.assignments?.pressure_stage ? [] : [["", t("Ohne Stufentabelle", "No stage table")]]),
            ...["1", "2", "3"].map(stage => [stage, stage])],
          value => { draft.pressure_stage = value ? Number(value) : null; }),
        node("p", {class: "hint"}, t("Die Stufe an der Pumpe ablesen. Nur gemessene Durchflüsse eintragen. Die Pumpe wird nicht umgestellt.",
          "Read the stage on the pump. Enter measured flows only. This does not change the pump setting.")),
        this.select(t("Außentemperatur", "Outdoor temperature") + (draft.quick ? " (optional)" : ""),
          "outdoor_temperature", draft, "outdoor", draft.quick),
        this.select(t("Außenluftfeuchte (optional)", "Outdoor humidity (optional)"), "humidity", draft, "outdoor_humidity", true),
        this.select(t("Gemischter Vorlauf (optional)", "Mixed supply (optional)"), "supply_temperature", draft, "supply", true));
    } else if (step === 1) {
      body.append(node("p", {class: "hint"}, draft.assignment
        ? t("Ergänze Maße und Fensterkontakte je Zone. Die bisherigen Programme bleiben erhalten.",
          "Complete the dimensions and window contacts for each zone. Existing schedules are retained.")
        : draft.quick
        ? t("Ordne jeder Zone einen eigenen Raumfühler und die zugehörigen Ventile zu. Unbekannte Maße bleiben leer.",
          "Assign a separate air sensor and the associated valves to each zone. Leave unknown dimensions blank.")
        : t("Fasse offene Räume als eine Zone zusammen. Die ganze Rohrlänge zählt hier zur eigenen Zone.",
        "Combine connected rooms into one zone. The entire pipe length is assigned to its own zone.")),
        ...draft.zones.map((zone, i) => this.zoneFields(zone, i)),
        draft.assignment ? "" : this.button(t("+ Zone hinzufügen", "+ Add zone"), () => {
          draft.zones.push(this.blankZone());
          this.render(true);
          this.body.querySelector(".scan-zone:last-of-type input")?.focus();
        }));
    } else {
      this.summary(this.selection().proposal);
      body.append(node("p", {class: "hint"}, t("Maximales Messalter in Sekunden je neuem Temperaturfühler. Leer verwendet den bekannten Meldeabstand oder 300 s. Bestehende Fristen bleiben erhalten.",
        "Maximum age in seconds for each new temperature sensor. Leave blank for known intervals or 300 s. Existing limits are retained.")));
      const selected = this.selection().identities;
      const grid = node("div", {class: "grid"});
      for (const c of this.choices) {
        if (selected[c.entity_id] && !c.bound && c.roles.some(role => role.endsWith("_temperature"))) {
          grid.append(this.quantity(c.name === c.entity_id ? c.name : c.name + " · " + c.entity_id, draft.ages, c.entity_id, 1, Number.MAX_SAFE_INTEGER, true));
        }
      }
      body.append(grid);
    }
    if (step) actions.append(this.button(t("Zurück", "Back"), () => { draft.step--; this.render(); }));
    const advance = callback => {
      for (const field of body.querySelectorAll("input,select")) if (!field.reportValidity()) return;
      callback();
    };
    if (step < 2) actions.append(this.button(t("Weiter", "Next"), () => advance(() => { draft.step++; this.render(); }), "primary"));
    else this.confirmStart(() => advance(() => this.request(draft.quick ? "enroll" : "start", {...this.selection(), confirmed: true})));
  }

  confirmStart(start) {
    const {t} = this;
    const button = this.button(this.draft?.quick ? t("Schnellstart bestätigen", "Confirm quick start")
      : t("Scan starten", "Start scan"), start, "primary");
    button.disabled = true;
    this.body.append(this.panel.checkbox(t("Zuordnung der Messsignale und Heizkreise geprüft", "Signal and circuit assignments verified"),
      false, value => { button.disabled = !value; }));
    this.actions.append(button);
  }

  summary(profile) {
    const {node, t} = this;
    if (!profile) return;
    const lines = node("div", {class: "scan-signals"});
    const entry = (title, items) => lines.append(node("div", {}, node("span", {}, title),
      node("span", {}, items.filter(Boolean).join(" · "))));
    entry(t("Anlage", "Installation"), [profile.pump, profile.outdoor, profile.outdoor_humidity, profile.supply, profile.fallback_outdoor, profile.hall]);
    for (const zone of Object.values(profile.zones)) {
      entry(zone.name, [zone.indoor, zone.indoor_backup, ...zone.windows, zone.co2, zone.humidity, zone.neighbor]);
      for (const [path, part] of Object.entries(zone.paths)) {
        const c = profile.circuits[path];
        entry(path, [c.valve, c.return_sensor, Number.isFinite(part.meters) ? part.meters + " m" : null]);
      }
    }
    this.body.append(lines);
  }

  date(iso) {
    return iso ? new Date(iso).toLocaleString(this.t("de", "en"),
      {dateStyle: "medium", timeStyle: "short", timeZone: this.panel._hass.config?.time_zone}) : "—";
  }

  starter() {
    const {node, t, body, actions} = this;
    const {status, zones, cutoff} = this.state.starter;
    const progress = {
      reading: t("Messverlauf wird eingelesen …", "Reading history…"),
      unavailable: t("Verlauf nicht verfügbar. Prüfe Recorder und Messquellen.", "History unavailable. Check Recorder and sources."),
      waiting: t("Warten auf die erste vollständige Messstunde.", "Waiting for the first complete hour of readings."),
      ready: t("Stand der Auswertung", "Results as of"),
    };
    body.append(node("h3", {}, t("Schnellstart", "Quick start")),
      node("p", {role: "status"}, progress[status], cutoff ? " · " + this.date(cutoff) : ""),
      node("p", {class: "hint"}, t("Die vorläufige Planung schaltet keine Ausgänge. Die Schätzung beruht auf Anforderungen von Pumpe und Ventil. Der tatsächliche Durchfluss ist unbekannt.",
        "This provisional plan does not operate outputs. Estimates use pump and valve requests. Actual flow is unknown.")));
    const reasons = {
      sensor: t("Raumtemperatur fehlt", "Room reading missing"),
      window: t("Fenster offen oder Zustand unbekannt", "Window open or state unknown"),
      no_schedule: t("Komfortprogramm fehlt", "Comfort schedule missing"),
      limit: t("Temperaturgrenze", "Temperature limit"),
      satisfied: t("Kein Heizbedarf", "No heating needed"),
      demand: t("Geschätzter Heizbedarf", "Estimated heat demand"),
    };
    const states = {
      prior: t("Startannahme", "Initial assumption"),
      learning: t("Lernphase", "Learning"),
      measured: t("Aus Einzelimpulsen geschätzt", "Estimated from individual pulses"),
    };
    const number = (value, unit) => this.panel.formatNumber(value, unit);
    for (const zone of Object.values(zones)) {
      const {model, reason, minutes} = zone;
      const section = node("div", {class: "scan-zone"},
        node("div", {class: "comfort-row"}, node("h3", {}, zone.name), node("strong", {}, number(zone.indoor, " °C"))),
        node("p", {}, reasons[reason] ?? "—", minutes > 0 ? " · " + number(minutes, " min") : ""),
        node("p", {class: "hint"}, states[model.status], " · ", t("Einzelimpulse ", "Individual pulses "), model.samples,
          " · ", model.uncertainty === "moderate" ? t("mittlere Unsicherheit", "moderate uncertainty")
            : t("hohe Unsicherheit", "high uncertainty")));
      if (model.pending) section.append(node("p", {}, t("Erster Temperaturtrend ", "Early temperature trend "),
        number(model.pending.trend_k, " K"), " · ", t("Nachlauf ", "Follow-up "), model.pending.tail_hours, " / 3 h"));
      section.append(node("p", {class: "hint"}, t("Heizwirkung ", "Heating response "), number(model.gain_k_per_h, " K/h"),
        model.source === "assumption" ? t(" (angenommen)", " (assumed)") : "",
        " · ", t("Trend ohne Heizen ", "Unheated trend "), number(model.drift_k_per_h, " K/h"),
        model.drift_samples ? "" : t(" (angenommen)", " (assumed)")));
      const outlook = Object.entries(zone.forecasts).filter(([, value]) => Number.isFinite(value));
      if (outlook.length) section.append(node("dl", {}, ...outlook.map(([horizon, value]) => node("div", {},
        node("dt", {}, "+" + horizon + " h"), node("dd", {}, number(value, " °C"))))));
      body.append(section);
    }
    actions.append(this.button(t("Aktualisieren", "Refresh"), () => this.request("get")));
    if (this.panel.live.mode === "observe" && this.state.assignment && this.state.assignments) {
      actions.append(this.button(t("Zum Vollmodell erweitern", "Upgrade to full model"), () => this.request("suggest"), "primary"));
    }
  }

  template() {
    const {node, t, panel} = this;
    const output = node("div");
    const load = this.button(t("PILOT-Vorlage anzeigen", "Show PILOT template"), async () => {
      if (!panel.live?.can_admin || !this.dialog.isConnected) return;
      load.disabled = true;
      try {
        const {template} = await panel._hass.callWS({type: "thermotwin/pilot", action: "template"});
        if (!output.isConnected || !panel.live?.can_admin) return;
        const json = JSON.stringify(template, null, 2);
        if (this.templateURL) URL.revokeObjectURL(this.templateURL);
        this.templateURL = URL.createObjectURL(new Blob([json], {type: "application/json"}));
        output.replaceChildren(node("p", {}, t("Prüfe die Schutzfunktionen vor Ort. Passe die Vorlage an und konfiguriere ThermoTwin in Home Assistant neu.",
          "Check the safeguards on site. Adapt the template and reconfigure ThermoTwin in Home Assistant.")),
          node("a", {download: "thermotwin_pilot.json", href: this.templateURL}, t("Vorlage herunterladen", "Download template")),
          node("pre", {}, json));
        load.remove();
      } catch {
        output.textContent = t("Vorlage nicht verfügbar. Prüfe das Anlagenprofil.", "Template unavailable. Check the installation profile.");
        load.disabled = false;
      }
    });
    this.body.append(load, output);
  }

  coverage() {
    const {node, t, state, body} = this;
    const start = state.inventory?.start;
    if (start) {
      body.append(node("p", {class: "hint"}, this.date(start) + " – " + this.date(state.cutoff)));
      if (state.cursor && state.busy) {
        const progress = node("progress", {"aria-label": t("Gelesener Zeitraum", "History read"),
          max: Date.parse(state.cutoff) - Date.parse(start), value: Date.parse(state.cursor) - Date.parse(start)});
        body.append(progress, node("p", {}, t("Gelesen bis ", "Read through ") + this.date(state.cursor)));
      }
    }
    const items = Object.entries(state.inventory?.signals || {});
    if (!items.length) return;
    const rows = node("div", {class: "scan-signals"});
    for (const [key, signal] of items) {
      const row = state.coverage?.[key];
      const line = node("div", {}, node("span", {}, key), node("span", {}, row
        ? [row.raw_hours, row.statistics_hours, row.missing_hours].join(" / ") + " h" : signal.status));
      if (row?.proxy_hours) line.append(node("span", {},
        t("Ersatzkontakt (Annahme) ", "Substitute contact (assumed) "), row.proxy_hours, " h"));
      if (row?.held_hours) line.append(node("span", {},
        t("Fortgeschrieben · nur Eingabe ", "Carried forward · input only "), row.held_hours, " h"));
      // The archive count is a subset of the source's raw/statistical hours.
      if (row?.archive_hours != null) line.append(node("span", {},
        t("Davon als historische Außenquelle genutzt ", "Of these, used as historical outdoor data "), row.archive_hours, " h"));
      rows.append(line);
    }
    body.append(node("details", {}, node("summary", {}, t("Messabdeckung", "Signal coverage") + " (" + items.length + ")"),
      node("p", {class: "hint"}, t("Rohdaten / Stundenmittel / fehlende Stunden", "Raw data / hourly means / missing hours")), rows));
  }

  comparison(parent, metrics, fmt) {
    const {node, t, state} = this;
    const labels = ["h", t("Neu", "New"), t("Bisher", "Prior"), t("Konstant", "Constant"), "n"];
    const table = node("table", {}, node("thead", {}, node("tr", {}, ...labels.map(title => node("th", {scope: "col"}, title)))));
    const rows = node("tbody");
    let worse = false;
    for (const h of [1, 3, 6, 12, 24]) {
      const m = metrics?.[h];
      if (!m) continue;
      const prior = state.fresh ? null : m.previous_mae_k;
      worse ||= Number.isFinite(m.mae_k) && [prior, m.persistence_mae_k].some(x => Number.isFinite(x) && m.mae_k > x);
      rows.append(node("tr", {}, node("th", {scope: "row"}, h), node("td", {class: "score"}, fmt(m.mae_k)),
        node("td", {}, fmt(prior)), node("td", {}, fmt(m.persistence_mae_k)), node("td", {}, m.test ?? "—")));
    }
    table.append(rows);
    if (rows.children.length) parent.append(node("div", {class: "table"}, table));
    return worse;
  }

  diagnostics(parent, zone, fmt) {
    const {node, t} = this;
    const idle = zone.cooling;
    if (idle) {
      const box = node("details", {}, node("summary", {}, t("Auskühlung", "Cooling"), " · ",
        idle.params ? t("Zeitkonstante ", "Time constant ") + fmt(idle.params.cooling_tau_h) + " h"
          : t("nicht bestimmbar", "unidentified")));
      box.append(node("p", {}, idle.train, t(" Ruhestunden an ", " idle hours over "), idle.train_days,
        t(" Trainingstagen. Fenster geschlossen, alle Heizpfade inaktiv. Nur Diagnose.",
          " training days. Windows closed and all heat paths inactive. Diagnostic only.")));
      if (idle.params) this.comparison(box, idle.metrics, fmt);
      parent.append(box);
    }
    const groups = Object.entries(zone.groups ?? {});
    if (!groups.length) return;
    const box = node("details", {}, node("summary", {}, t("Heizwirkung je Ventilgruppe", "Heating response by valve group")));
    const reasons = {
      few_heating_days: t("Zu wenige Heiztage", "Too few heating days"),
      confounded_demand: t("Anforderung nicht getrennt messbar", "Demand cannot be isolated"),
      uncertain_gain: t("Heizwirkung unsicher", "Uncertain response"),
      few_test_heating_days: t("Zu wenige Heiztage in der Prüfung", "Too few heating days in the test"),
    };
    for (const [key, group] of groups) {
      const gain = !group.reason && Number.isFinite(group.gain_k_per_h)
        ? fmt(group.gain_k_per_h) + " K/h" : reasons[group.reason] ?? t("nicht bestimmbar", "unidentified");
      box.append(node("p", {}, key, " · ", gain, t(" · Heiztage im Training / in der Prüfung ",
        " · training / test heating days "), group.training_days, " / ", group.test_days));
    }
    box.append(node("p", {class: "hint"}, t("Rekonstruktion mit aufgezeichneten Befehlen. Nur Diagnose.",
      "Reconstruction with recorded commands. Diagnostic only.")));
    this.comparison(box, zone.shadow_metrics, fmt);
    parent.append(box);
  }

  forecastEvidence(parent, zone, fmt) {
    const {node, t} = this;
    parent.append(node("p", {class: "hint"}, (zone.hours ?? "—") + t(" Stunden · ", " hours · ") +
      (zone.heating_days ?? "—") + t(" Heiztage", " heating days")));
    if (zone.split?.test_start) parent.append(node("p", {class: "hint"},
      t("Prüfung ab ", "Test from ") + this.date(zone.split.test_start)));
    const worse = this.comparison(parent, zone.metrics, fmt);
    this.diagnostics(parent, zone, fmt);
    return worse;
  }

  review() {
    const {node, t, state, body} = this;
    const selected = new Set();
    const upgrade = Boolean(state.starter);
    const allZones = Object.keys(state.assignments?.zones ?? {});
    let learn = false;
    const apply = this.button(upgrade ? t("Vollmodell übernehmen", "Apply full model") : t("Auswahl übernehmen", "Apply selection"),
      () => this.request("apply", {confirmed: true, zones: upgrade ? allZones : [...selected], learn}), "primary");
    apply.disabled = true;
    const fmt = value => Number.isFinite(value)
      ? new Intl.NumberFormat(t("de", "en"), {minimumFractionDigits: 2, maximumFractionDigits: 2}).format(value) : "—";
    body.append(node("p", {class: "hint"}, t("Mittlerer absoluter Fehler in K auf getrennten Prüftagen. Kleiner ist besser. n zählt die verglichenen Stunden.",
      "Mean absolute error in K on held-out days. Lower is better. n counts paired hours.")));
    let tested = 0;
    for (const [key, zone] of Object.entries(state.fit.zones)) {
      const result = node("div", {class: "scan-zone"}, node("h3", {}, state.zones[key]));
      body.append(result);
      const ready = zone.status === "tested";
      const worse = this.forecastEvidence(result, zone, fmt);
      if (zone.statistics_fit) {
        const stats = node("details", {}, node("summary", {}, t("Stundenmittel · nur Vergleich", "Hourly means · comparison only")));
        stats.append(node("p", {class: "hint"}, zone.statistics_fit.status === "tested"
          ? t("Vergleich vollständig. Keine Übernahme möglich.", "Comparison complete. Cannot be applied.")
          : t("Vergleich unvollständig. Keine Übernahme möglich.", "Comparison incomplete. Cannot be applied.")));
        this.forecastEvidence(stats, zone.statistics_fit, fmt);
        result.append(stats);
      }
      if (!ready) {
        result.append(node("p", {class: "scan-alert"}, t("Keine vollständige Prognoseprüfung. Mehr verwertbare Messungen erforderlich.",
          "Forecast evidence incomplete. More usable measurements required.")));
      } else {
        tested++;
        if (worse) result.append(node("p", {class: "scan-alert"}, t("Mindestens eine Vergleichsprognose ist genauer.",
          "At least one comparison forecast performs better.")));
        result.append(node("p", {}, zone.shadow && state.status !== "checked" ? t("Heizwirkung für SHADOW mitgeprüft.", "SHADOW heating response also tested.")
          : t("Nur Temperaturprognose. Keine neue Heizwirkung belegt.", "Temperature only. No new heating response established.")));
        if (state.status === "review" && !upgrade) result.append(this.panel.checkbox(state.zones[key] + t(" übernehmen", " · apply"),
          false, value => {
            if (value) selected.add(key);
            else selected.delete(key);
            apply.disabled = !selected.size;
          }));
      }
      const issues = [...(zone.reasons || []), ...(zone.shadow_reasons || [])];
      if (issues.length) result.append(node("details", {}, node("summary", {}, t("Prüfhinweise", "Diagnostics")),
        node("p", {}, issues.join(" · "))));
    }
    if (state.status === "review" && upgrade) {
      if (!allZones.length || allZones.length !== tested || !allZones.every(key => state.fit.zones[key]?.status === "tested")) {
        body.append(node("p", {class: "scan-alert"}, t("Der Schnellstart bleibt aktiv, bis alle Zonen erfolgreich geprüft sind.",
          "Quick start stays active until every zone passes review.")));
        return;
      }
      body.append(this.panel.checkbox(t("Alle geprüften Zonen gemeinsam übernehmen", "Apply all verified zones together"),
        false, confirmed => { apply.disabled = !confirmed; }));
    }
    if (state.status === "review" && tested) {
      body.append(this.panel.checkbox(t("Prognosen der ausgewählten Zonen laufend prüfen und bei belegter Verbesserung automatisch aktualisieren",
        "Keep checking forecasts for selected zones and automatically apply proven improvements"),
        false, value => { learn = value; }), node("p", {class: "hint"},
          t("Nach einem automatischen Wechsel kann ThermoTwin bei nachgewiesener Verschlechterung zum Vorgänger zurückkehren. Heizwirkung und Programme bleiben unverändert.",
            "After an automatic change ThermoTwin restores the previous coefficients on proven degradation. Heating response and schedules stay unchanged.")));
      this.actions.append(apply);
    }
  }

  render(keep = false) {
    const {t, node, state: s, body, actions} = this;
    const scroll = keep ? body.scrollTop : 0;
    const opened = keep && body.querySelector("details")?.open;
    body.replaceChildren();
    actions.replaceChildren();
    this.notice.textContent = this.panel.live.mode === "pilot" ? this.panel.t("pilotLive")
      : t("Passiv · keine Stellbefehle", "Passive · no actuation");
    const headings = {
      idle: t("Modell aus dem Recorder lernen", "Learn from Recorder history"),
      inventory: t("Verfügbare Daten ermitteln", "Finding available history"),
      reading: t("Messdaten einlesen", "Reading observations"),
      fitting: t("Modelle anpassen und prüfen", "Fitting and testing models"),
      review: t("Prognosen vergleichen", "Compare forecasts"),
      applied: t("Modell übernommen", "Model applied"),
      checked: t("Folgeprüfung abgeschlossen", "Follow-up completed"),
      paused: t("Scan pausiert", "Scan paused"),
      failed: t("Scan unterbrochen", "Scan interrupted"),
      stale: t("Messquellen erneut prüfen", "Check sources again"),
      empty: t("Keine geeigneten Messstunden", "No usable observation hours"),
    };
    if (this.trial) this.rehearsal();
    else if (this.draft) this.draftFields();
    else if (s.starter && s.status === "idle") this.starter();
    else if (this.panel.live.mode === "pilot") {
      body.append(node("p", {class: "hint"}, this.panel.t("pilotReadOnly")));
      this.summary(s.assignments);
    }
    else {
      body.append(node("h3", {role: "status"}, headings[s.status] ?? s.status));
      if (s.starter) body.append(node("p", {class: "hint"}, t("Das Vollmodell wird geprüft. Der Schnellstart bleibt aktiv. PILOT ist während der Erweiterung gesperrt.",
        "The full model is under review. Quick start remains active. PILOT is locked during the upgrade.")));
      if (s.busy) {
        body.append(node("p", {class: "hint"}, t("Der Scan läuft nach dem Schließen im Hintergrund weiter.",
          "The scan continues in the background when closed.")));
        if (s.status === "fitting") body.append(node("p", {}, Object.keys(s.fit.zones).length + " / " + Object.keys(s.zones).length));
        actions.append(this.button(t("Pausieren", "Pause"), () => this.request("pause")));
      }
      if (s.can_scan && !s.busy && ["idle", "checked", "applied"].includes(s.status)) {
        const trial = this.button(t("Trockenprobe", "Dry run"), () => {
          clearTimeout(this.timer);
          this.trial = {zones: new Set(), limits: {}};
          this.render();
        });
        body.append(node("div", {class: "comfort-row"}, t("Gemeinsamen Heizplan prüfen", "Check the joint heating plan"), trial));
      }
      if (s.physics) {
        const {busy, failed, processed, total, result} = s.physics;
        const row = node("div", {class: "comfort-row"}, t("Raumphysik · Vergleich", "Room physics · comparison"));
        if (s.physics.storage_error) row.append(t(" · Speicher prüfen", " · check storage"));
        else if (busy) row.append(" · ", String(processed), " / ", String(total), " h");
        else if (!s.busy) row.append(this.button(t("Neu bestimmen", "Recalculate"), () => this.request("relearn_physics")));
        body.append(row);
        this.calibration(body, s.physics);
        if (failed) body.append(node("p", {role: "alert"}, t("Letzter Versuch fehlgeschlagen", "Latest attempt failed")));
        if (result) {
          body.append(node("p", {}, this.date(result.through), " · ", t("Rücktest · aktives Profil unverändert", "Retrospective · active profile unchanged")));
          const fmt = n => Number.isFinite(n) ? n.toFixed(3) : "–";
          for (const [key, zone] of Object.entries(result.zones)) {
            const p = zone.params;
            const label = zone.comparison === "selected" ? t("Vorteil", "Improvement")
              : zone.comparison === "insufficient" ? t("Zu wenig Nachweise", "Insufficient evidence")
              : t("Kein gesicherter Vorteil", "No confirmed improvement");
            const detail = node("details", {}, node("summary", {}, s.assignments.zones[key].name, " · ", label));
            detail.append(node("p", {}, String(zone.heating_days), t(" Heiztage im Training", " heating days in training")));
            this.network(detail, zone.trial, fmt);
            if (zone.statistics_trial) {
              detail.append(node("p", {}, t(
                "Separater Vergleich mit Stundenmitteln · keine Übernahme in die Planung",
                "Separate comparison with hourly means · excluded from planning")));
              this.network(detail, zone.statistics_trial, fmt);
            }
            const idle = zone.evidence.idle_candidates ?? [];
            if (!p && idle.length) detail.append(node("p", {},
              t("Auskühlung schätzbar. Keine geprüfte Heizwirkung.", "Cooling can be estimated. Heating response unverified.")));
            if (p) {
              if (p.loss_hours) {
                const reference = p.interior_source === "hall" ? t("Flur", "Hall")
                  : p.interior_source === "neighbor" ? t("Nachbarzone", "Adjacent zone") : null;
                detail.append(node("p", {}, String(p.loss_hours), t(" Ruhestunden · Außenluft", " idle hours · outdoors"),
                  reference ? " + " + reference : "", t(" · Zeitkonstante ", " · time constant "), fmt(p.cooling_tau_h), " h"));
              }
              detail.append(node("p", {}, t("Hydraulisch geschätzte Effektivwerte · Kapazität ", "Hydraulic estimates · effective capacity "), fmt(p.effective_capacity_wh_m2_k),
                " Wh/(m² K) · ", t("Gesamtleitwert ", "Total conductance "), fmt(p.effective_conductance_w_m2_k),
                " W/(m² K) · ", t("Verzögerung ", "Delay "), fmt(p.delay_tau_h), " h",
                zone.evidence.delay_identified ? "" : t(" (Annahme)", " (assumed)")));
              detail.append(node("p", {}, t("Heizwirkung ", "Heating response "), fmt(p.heating_gain_k_per_wh_m2),
                " K/(Wh/m²) · ", p.recurrent_w_m2 != null
                  ? t("Wiederkehrende Wärmezufuhr", "Recurrent heat input")
                  : p.trailing_mean ? t("Bisheriges 12-h-Mittel", "Previous 12 h mean")
                  : p.continuation > 0 ? t("Abklingende Anforderung", "Decaying demand")
                  : t("Nur Nachwärme", "Residual heat only")));
              detail.append(node("p", {}, t("Mittlerer absoluter Fehler · Bestand / Vergleich", "Mean absolute error · current / candidate")));
              for (const [h, m] of Object.entries(zone.metrics)) {
                detail.append(node("div", {}, h + " h · " + fmt(m.previous_mae_k) + " / " + fmt(m.mae_k) + " K · n=" + m.test));
              }
            }
            body.append(detail);
          }
        }
      }
      if (s.air_learning) {
        const air = s.air_learning;
        const row = node("div", {class: "comfort-row"}, t("Lüftungsmodell", "Airing model"));
        if (air.through) row.append(" · ", this.date(air.through), " · ", String(air.zones), t(" Zonen", " zones"));
        if (air.failed) row.append(t(" · Auswertung fehlgeschlagen", " · Survey failed"));
        if (air.busy) row.append(t(" · Auswertung läuft …", " · Analysing…"));
        else if (!s.busy) row.append(this.button(t("Aus Recorder neu lernen", "Relearn from Recorder"),
          () => this.request("relearn_air")));
        body.append(row);
        if (Number.isInteger(air.limit_ppm) && this.panel.live.mode === "observe") {
          if (this.airInput?.previous !== air.limit_ppm) {
            this.airInput = {ppm: air.limit_ppm, previous: air.limit_ppm};
          }
          body.append(this.quantity(t("Spätestens lüften bei (ppm)", "Air by (ppm)"), this.airInput, "ppm", 421, 100000),
            this.button(t("Lüftungsgrenze speichern", "Save airing limit"),
              () => this.request("air_limit", {...this.airInput})));
        }
      }
      if (s.learning) {
        const last = s.learning.history.at(-1);
        const reasons = {
          selected: t("Aktualisiert", "Updated"), reverted: t("Zurückgenommen", "Rolled back"),
          insufficient: t("Zu wenige Vergleichsdaten", "Insufficient paired data"),
          regression: t("Mindestens ein Fehlermaß schlechter", "One or more error metrics worsened"),
          persistence: t("Konstante Prognose besser", "Constant forecast better"),
          small_improvement: t("Kein ausreichender Vorteil", "No sufficient improvement"),
        };
        if (last) for (const [key, code] of Object.entries(last.decisions)) {
          body.append(node("p", {}, s.zones[key] + " · " + (reasons[code] ?? code)));
        }
        if (!s.busy && ["applied", "checked"].includes(s.status)) {
          body.append(node("p", {class: "hint"}, t("Nächste Prüfung ab ", "Next check from ") + this.date(s.learning.next)));
          actions.append(this.button(t("Lernen beenden", "Stop learning"), () => {
            if (window.confirm(t("Automatische Prüfung beenden? Das Modell bleibt erhalten.",
              "Stop automatic comparisons? The model will be retained."))) this.request("stop_learning", {confirmed: true});
          }));
        }
      }
      this.coverage();
      if (s.status === "stale" || s.status === "failed" || s.status === "empty") {
        body.append(node("p", {class: "scan-alert"}, t("Recorder, Filter und Sensorzuordnung prüfen. Das bisherige Modell bleibt erhalten.",
          "Check Recorder, filters and signal assignments. The current model is retained.") + " " + (s.reason ?? "")));
      }
      if (!s.busy && ["paused", "failed"].includes(s.status)) {
        actions.append(this.button(t("Fortsetzen", "Resume"), () => this.request("resume"), "primary"));
      }
      if (!s.busy && !["idle", "applied", "checked"].includes(s.status)) {
        actions.append(this.button(t("Verwerfen", "Discard"), () => {
          if (window.confirm(t("Scan und Zwischendaten löschen und automatische Prüfungen beenden?", "Delete scan, temporary data and stop automatic comparisons?"))) this.request("discard");
        }));
      }
      if (!s.busy && ["review", "applied", "checked"].includes(s.status)) this.review();
      if (!s.busy && ["idle", "applied", "checked"].includes(s.status)) {
        if (s.can_scan) {
          this.summary(s.assignments);
          if (!s.learning) this.confirmStart(() => this.request("start", {confirmed: true, assignment: s.assignment}));
        } else if (s.configured) {
          body.append(node("p", {}, t("Für den Scan wird ein Profil der Version 2 benötigt.", "Scanning requires a version 2 profile.")));
        } else {
          body.append(node("p", {}, t("Ordne Räume, Fühler und Heizkreise zu. ThermoTwin prüft die verfügbaren Messungen lokal. Du entscheidest danach je Zone, welche Prognosen du übernimmst.",
            "Assign rooms, sensors and circuits. ThermoTwin checks available measurements locally. You choose which zones to apply afterwards.")));
          body.append(node("p", {}, t("Für den Schnellstart genügen Pumpenanforderung, Ventilanforderung und ein Temperaturfühler je Zone. Die ersten Schätzungen sind vorläufig.",
            "Quick start needs a pump request, valve request and one air sensor per zone. The first estimates are provisional.")));
          actions.append(this.button(t("Zuordnung vorschlagen", "Suggest assignments"), () => this.request("suggest")),
            this.button(t("Schnellstart", "Quick start"), () => this.request("suggest", {}, true), "primary"));
        }
        if (s.can_revert) actions.prepend(this.button(t("Vorheriges Modell", "Previous model"), () => {
          if (window.confirm(t("Vorheriges Modell wiederherstellen?", "Restore the previous model?"))) this.request("revert", {confirmed: true});
        }));
      }
    }
    if (!this.trial && !this.draft && (s.can_scan || (s.starter && s.status === "idle"))) this.template();
    if (opened && body.querySelector("details")) body.querySelector("details").open = true;
    body.scrollTop = scroll;
  }

  pilotReason(code) {
    const messages = {
      "profile_missing": ["Ein vollständiges V2-Profil mit gemeinsamer Planung fehlt.", "A complete V2 profile with shared planning is missing."],
      "invalid_selection": ["Mindestens eine bekannte Zone auswählen, jede höchstens einmal.", "Select at least one known zone, each only once."],
      "invalid_limits": ["Für die Probe fehlen gültige Durchflussgrenzen, Gruppenzahl oder Zeiten.", "The trial needs valid flow limits, group count and timing."],
      "plan_missing": ["Der konfigurierte gemeinsame SHADOW-Plan ist nicht verfügbar.", "The configured shared SHADOW plan is unavailable."],
      "plan_stale": ["Der Plan passt nicht zum aktuellen Berechnungszeitpunkt.", "The plan does not match the current calculation time."],
      "plan_invalid": ["Zeitfenster, Gruppen oder Mengen im Plan sind widersprüchlich.", "Plan intervals, groups or quantities are inconsistent."],
      "history_gap": ["Der Planung liegen Messlücken oder rekonstruierte Zustände zugrunde.", "The plan depends on gaps or reconstructed observations."],
      "room_unavailable": ["Raumtemperatur, Fensterzustand oder Betriebsruhe sind nicht belegt.", "Room temperature, closed windows or idle state are not confirmed."],
      "pump_busy": ["Die gemeinsame Pumpe oder eine Ventilgruppe ist bereits angefordert.", "The common pump or a valve group is already requested."],
      "interrupted_run": ["Im Plan ist eine Mindestlaufzeit unterbrochen.", "The plan interrupts a required minimum run."],
      "unassigned_path": ["Ein Kreis der gemeinsamen Pumpe ist keiner eindeutigen Ventilgruppe und Zone zugeordnet.", "A shared pump circuit has no unambiguous valve group and zone."],
      "linked_zone": ["Diese thermisch verbundene Zone gehört ebenfalls zur Pilotgruppe.", "This thermally linked zone also belongs in the pilot group."],
      "other_zone_demand": ["Der gemeinsame Plan benötigt in der ersten Stunde eine nicht ausgewählte Zone.", "The first hour of the shared plan needs an unselected zone."],
      "flow_missing": ["Für mindestens einen Zweig fehlt der Referenzdurchfluss.", "At least one branch has no reference flow."],
      "model_missing": ["Ein verwendeter SHADOW-Heizgewinn oder die zugehörigen Lerntage fehlen.", "A required SHADOW heat gain or its training days are missing."],
      "flow_low": ["Der vorgesehene Durchfluss liegt unter dem Mindestwert.", "Planned flow is below the minimum."],
      "flow_high": ["Der vorgesehene Durchfluss überschreitet die Obergrenze.", "Planned flow exceeds the upper limit."],
      "too_many_groups": ["Zu viele Ventilgruppen würden gleichzeitig öffnen.", "Too many valve groups would open together."],
      "no_demand": ["In der ersten Stunde ist kein prüfbarer Pumpenlauf geplant.", "No pump run is planned for the first hour."],
      "run_too_short": ["Nach Öffnung und Stoppreserve bleibt zu wenig Pumpenlaufzeit.", "Insufficient pump run time remains after opening and stopping."],
      "pause_too_short": ["Ventilschluss oder Mindestpause passt nicht vor den nächsten Lauf.", "Valve closure or minimum pause would overlap the next run."],
      "watchdog_window": ["Der Ausfallversuch passt nicht in den geplanten Lauf.", "The outage trial does not fit within the planned run."],
      "sequence_invalid": ["Die virtuelle Abschalt- oder Wiederanlaufsperre ist nicht nachgewiesen.", "The virtual stop or restart lockout could not be verified."],
      "site_approval": ["Getrennte Software- und Hardwarefreigaben am Standort fehlen.", "Separate site software and hardware authorizations are outstanding."],
      "legacy_writer": ["Die Altsteuerung und alle weiteren Schreiber müssen nachweislich gesperrt sein.", "The legacy controller and all other writers need proven lockout."],
      "bindings": ["Alle Kanäle, Polaritäten und Rückmeldungen vor Ort prüfen.", "Verify every channel, polarity and feedback signal on site."],
      "outage": ["Elektrisches Aus, hydraulischen Stillstand und offenen Weg im realen Ausfall belegen.", "Verify electrical shutdown, hydraulic standstill and an open path in a real outage."],
      "hardware_interlock": ["Unabhängige Hardwareverriegelung und Wiederanlaufsperre vor Ort prüfen.", "Verify independent hardware interlock and restart inhibition on site."],
      "supply_limits": ["Örtliche Mindest- und Höchstwerte der Vorlauftemperatur prüfen.", "Verify site-specific minimum and maximum supply temperature."],
      "floor_limits": ["Örtliche Mindest- und Höchstwerte der Bodentemperatur prüfen.", "Verify site-specific minimum and maximum floor temperature."],
      "hydraulic_limits": ["Mindestdurchfluss, obere Durchflussgrenze und zulässige Gleichzeitigkeit vor Ort belegen.", "Verify minimum and maximum flow and permitted concurrency on site."],
      "travel_times": ["Reale Ventilwege, Mindestzeiten und Ausgangsstellungen prüfen.", "Verify actual valve travel, minimum times and initial positions."],
      "model_validation": ["Unabhängigen prädiktiven Modellnachweis am Standort führen.", "Obtain independent predictive model evidence at the site."],
      "fit_missing": ["Für dieses Raumprofil fehlt ein passender zeitlich getrennter Modellvergleich.", "No matching time-separated model comparison for this room profile."],
      "gain_missing": ["Für die aktive Ventilgruppe fehlt ein getrennter Heizgewinnvergleich.", "Independent heat gain evidence for this active valve group is missing."],
      "provisional": ["Das Raumprofil ist als vorläufig gekennzeichnet.", "The room profile is marked provisional."],
      "other_zone": ["Bedienung, Zustände und Grenzen dieser weiteren Zone vor Ort festlegen.", "Define operation, permitted states and limits for this other zone on site."],
      "path_coverage": ["Verlauf und thermische Zuordnung des gesamten Heizkreises vor Ort belegen.", "Verify the routing and thermal assignment of the entire circuit on site."],
      "pilot_period": ["Mindestens 14 Tage mit Komfort-, Grenz- und Störungsprotokoll sowie Einweisung fehlen.", "At least 14 days of comfort, limit and incident records plus resident instruction are outstanding."]
    };
    return messages[code] ? this.t(...messages[code]) : code;
  }

  rehearsal() {
    const {node, t, body, actions, trial, state} = this;
    const back = () => { this.trial = null; this.render(); if (this.reading) this.request("get"); };
    actions.append(this.button(t("Zurück", "Back"), back));
    body.append(node("h3", {}, t("Trockenprobe für die erste Stunde", "First-hour dry run")),
      node("p", {class: "hint"}, t("Nur virtuelle Ausgänge. Die eingegebenen Grenzen gelten für diese Probe und erteilen keine Anlagenfreigabe.",
        "Virtual outputs only. These limits apply to this trial and do not authorize a takeover.")));
    if (trial.result) {
      const r = trial.result;
      const events = r.simulation;
      if (r.status === "simulated" && events && r.scope === "synthetic" && r.site_takeover_authorized === false) {
        body.append(node("p", {}, this.date(r.start) + " – " + this.date(r.end)),
          node("h3", {}, t("Simulierter Pumpenlauf", "Simulated pump run")),
          node("p", {}, events.pump_seconds + " s · " + events.starts + t(" Starts", " starts")));
        const list = node("div", {class: "scan-signals"});
        const names = {opening: t("Ventile öffnen", "Open valves"), running: t("Pumpenstart", "Start pump"),
          electrical_off: t("Pumpe aus", "Pump off"), hydraulic_stop: t("Stillstand", "No flow"),
          closed: t("Ventile geschlossen", "Valves closed")};
        for (const e of events.events) {
          list.append(node("div", {}, node("span", {}, "+" + e.at_s + " s"),
            node("span", {}, names[e.kind] ?? e.kind, e.groups?.length ? " · " + e.groups.join(", ") : "")));
        }
        body.append(list, node("p", {}, t("Durchfluss im Lauf ", "Flow during trial ") +
          [events.minimum_flow_lph, events.maximum_flow_lph].map(value => this.panel.formatNumber(value)).join(" – ") + " l/h"));
        for (const [label, fault] of [["Watchdog", events.watchdog], [t("Abbruch", "Abort"), events.abort]]) {
          body.append(node("h3", {}, label), node("p", {}, t("Ausgelöst bei ", "Triggered at ") +
            fault.failure_at_s + t(" s · Pumpe aus bei ", " s · pump off at ") + fault.electrical_off_at_s +
            t(" s · Stillstand bei ", " s · no flow at ") + fault.hydraulic_still_at_s + " s"));
        }
      } else body.append(node("p", {class: "scan-alert"}, t("Probe gesperrt", "Trial blocked")));
      for (const [title, issues] of [[t("Planung", "Planning"), r.blockers],
        [t("Vor Ort noch nachzuweisen", "Still required on site"), r.site_blockers]]) {
        if (!issues?.length) continue;
        body.append(node("h3", {}, title), node("ul", {}, ...issues.map(issue => {
          const label = [state.assignments.zones[issue.zone]?.name ?? issue.zone, issue.group].filter(Boolean).join(" · ");
          return node("li", {}, label ? label + " · " : "", this.pilotReason(issue.code));
        })));
      }
      actions.append(this.button(t("Angaben ändern", "Edit inputs"), () => { trial.result = null; this.render(); }));
      return;
    }
    const fields = [
      ["minimum_flow_lph", t("Mindestdurchfluss (l/h)", "Minimum flow (l/h)")],
      ["maximum_flow_lph", t("Höchstdurchfluss (l/h)", "Maximum flow (l/h)")],
      ["maximum_groups", t("Max. parallele Ventilgruppen", "Maximum parallel valve groups")],
      ["minimum_run_s", t("Mindestlaufzeit (s)", "Minimum run (s)")],
      ["minimum_pause_s", t("Mindestpause (s)", "Minimum pause (s)")],
      ["opening_s", t("Ventilöffnung (s)", "Valve opening (s)")],
      ["closing_s", t("Ventilschluss (s)", "Valve closing (s)")],
      ["watchdog_s", t("Watchdog-Frist (s)", "Watchdog timeout (s)")],
      ["stop_s", t("Hydraulischer Nachlauf (s)", "Hydraulic run-on (s)")],
    ];
    const run = this.button(t("Virtuell prüfen", "Run simulation"), () => {
      for (const field of body.querySelectorAll("input")) if (!field.reportValidity()) return;
      if (trial.limits.minimum_flow_lph > trial.limits.maximum_flow_lph) {
        this.notice.textContent = t("Mindestdurchfluss über Höchstdurchfluss.", "Minimum flow exceeds maximum.");
        return;
      }
      this.request("rehearse", {assignment: state.assignment, zones: [...trial.zones], limits: trial.limits});
    }, "primary");
    run.disabled = !trial.zones.size;
    const choices = node("div", {class: "grid"});
    for (const [key, zone] of Object.entries(state.assignments.zones)) {
      choices.append(this.panel.checkbox(zone.name, trial.zones.has(key), enabled => {
        if (enabled) trial.zones.add(key);
        else trial.zones.delete(key);
        run.disabled = !trial.zones.size;
      }));
    }
    body.append(node("h3", {}, t("Pilotzonen", "Trial zones")), choices,
      node("h3", {}, t("Grenzen der Pumpengruppe", "Pump group limits")),
      node("div", {class: "grid"}, ...fields.map(([key, title]) => {
        const label = this.quantity(title, trial.limits, key, key.endsWith("_lph") ? Number.MIN_VALUE : 1,
          key.endsWith("_lph") ? Number.MAX_VALUE : key.endsWith("_s") ? 3600 : 32);
        if (!key.endsWith("_lph")) label.querySelector("input").step = 1;
        return label;
      })));
    actions.append(run);
  }
}
