const strings = {
  title: ["Raumtemperatur-Prognose", "Room temperature forecast"],
  hour: ["Zielstunde ab", "Target hour starts"],
  one: ["Prognose 1 h", "1 h forecast"],
  three: ["Prognose 3 h", "3 h forecast"],
  actual: ["Gemessen", "Measured"],
  predicted: ["Prognose", "Forecast"],
  indoor: ["Raumtemperatur", "Room temperature"],
  co2: ["CO₂", "CO₂"],
  mode: ["Raumzustand", "Room state"],
  outdoor: ["Außentemperaturquelle", "Outdoor temperature source"],
  provisional: ["Vorläufig", "Provisional"],
  heating: ["Heizt", "Heating"],
  idle: ["Ruhe", "Idle"],
  ventilating: ["Lüftet", "Airing"],
  recovery: ["Erholung nach Lüften", "Recovering after airing"],
  unknown: ["Unbekannt", "Unknown"],
  primary: ["Hauptquelle", "Primary source"],
  fallback: ["Ersatzquelle", "Fallback source"],
  no_source: ["Fehlt", "Missing"],
  warming_up: ["Zu wenig Messhistorie", "Insufficient measurement history"],
  missing_required: ["Benötigte Messwerte fehlen", "Required readings are missing"],
  no_co2: ["CO₂-Messung fehlt", "CO₂ reading unavailable"],
  fallback_outside: ["Außentemperatur aus Ersatzquelle", "Outdoor temperature from fallback source"],
  index_heat: ["Wärmeeintrag als Index", "Heat input uses an index"],
  no_outside: ["Außentemperatur fehlt", "Outdoor temperature unavailable"],
  recorder_raw: ["Messverlauf aus dem Recorder", "Measurement history from Recorder"],
  storage: ["Messsignale", "Measurement signals"],
  journal: ["ThermoTwin-Journal", "ThermoTwin journal"],
  storageHint: [
    "Bei Signalen mit bestätigtem Recorder-Verlauf hält ThermoTwin neue Live-Meldungen nur vorübergehend im Arbeitsspeicher. Für die übrigen Signale führt es das Journal weiter. Die Zählung umfasst aktive Messsignale ohne Wettervorhersagen.",
    "For signals with verified Recorder history, ThermoTwin buffers new live readings in memory. It keeps logging the remaining signals in its journal. Counts include active measurement signals and exclude weather forecasts.",
  ],
  recorder_held: ["Schätzung mit fortgeschriebener Recorder-Temperatur", "Estimate using a held Recorder temperature"],
  lastReading: ["Letzte Messung", "Last reading"],
  recorder_mean: ["Schätzung mit Recorder-Stundenmitteln", "Estimate using Recorder hourly means"],
  reduced: ["Vereinfachte Prognose · Temperatur konstant angenommen", "Reduced forecast · temperature held constant"],
  gaps: ["Lücken im Messverlauf", "Gaps in measurement history"],
  missing_binding: ["Sensor nicht zugeordnet", "Sensor not linked"],
  explicit_outage: ["Sensor nicht verfügbar", "Sensor unavailable"],
  invalid_state: ["Ungültiger Messwert", "Invalid reading"],
  missing_history: ["Zu wenige Messdaten", "Insufficient readings"],
  short_history: ["Bodenwärme aus weniger als zwölf Stunden", "Less than twelve hours of floor heat history"],
  reaction: ["Temperaturänderung bis zur Zielstunde", "Temperature change to target hour"],
  revision: ["Modellstand", "Model revision"],
  no_pipes: ["Rohrtemperaturen fehlen", "Pipe temperatures unavailable"],
  missing_contact: ["Fensterkontakt fehlt", "Window contact unavailable"],
  latest: ["Zuletzt ausgegebene Prognosen", "Latest issued forecasts"],
  issued: ["Ausgegeben", "Issued"],
  target: ["Zielstunde", "Target hour"],
  error: ["Absoluter Fehler", "Absolute error"],
  latestActual: ["Letzter Messabgleich", "Latest measurement check"],
  forecastsMissing: ["Keine Prognose verfügbar", "No forecast available"],
  history: ["Prognoseverlauf", "Forecast history"],
  previousHistory: ["Frühere Prognosen", "Earlier forecasts"],
  comparison: ["Vergleichswerte", "Reference forecasts"],
  old: ["Früheres Modell", "Earlier model"],
  persistence: ["Letzter Stundenwert", "Last hourly reading"],
  quiet: ["Ruheprognose", "Quiet conditions forecast"],
  ventilation: ["Lüftungsausblick", "Airing outlook"],
  airOne: ["In 1 h", "In 1 h"],
  airThree: ["In 3 h", "In 3 h"],
  air_issued: ["Lüftungsannahme bei Ausgabe", "Airing estimate at issue"],
  air_unknown: ["Lüftungslage unbekannt", "Airing status unknown"],
  air_open: ["Fenster offen", "Window open"],
  air_below: ["Unter CO₂-Schwelle", "Below CO₂ threshold"],
  air_expected: ["CO₂-Schwelle voraussichtlich erreicht", "CO₂ threshold expected"],
  air_due: ["CO₂-Schwelle erreicht", "CO₂ threshold reached"],
  basisCo2: ["Verwendeter CO₂-Messwert", "CO₂ reading used"],
  threshold: ["Geschätzter Schwellenzeitpunkt", "Estimated threshold time"],
  probability: ["Geschätzte Öffnungswahrscheinlichkeit", "Estimated opening probability"],
  duration: ["Geschätzte Lüftungsdauer", "Estimated airing duration"],
  dropPpm: ["Geschätzter CO₂-Rückgang", "Estimated CO₂ drop"],
  dropK: ["Geschätzter Temperaturrückgang", "Estimated temperature drop"],
  recoveryK: ["Geschätzte Erholung nach 60 min", "Estimated recovery after 60 min"],
  loss: ["Geschätzte Zusatzenergie bei Öffnung", "Estimated extra energy if opened"],
  expectedEnergy: ["Erwartete Zusatzenergie im Horizont", "Expected extra energy in this horizon"],
  band: ["Schätzbereich", "Estimated range"],
  energyNote: ["Passive Schätzung pro Horizont. Die Horizonte überlappen.", "Passive estimate per horizon. Horizons overlap."],
  source: ["Grundlage des Luftwechsels", "Air exchange estimate"],
  dropSource: ["Grundlage des Temperaturabfalls", "Temperature drop estimate"],
  recoverySource: ["Grundlage der Erholung", "Recovery estimate"],
  probabilitySource: ["Grundlage der Öffnungswahrscheinlichkeit", "Basis for opening probability"],
  estimate_zone: ["Messungen dieser Zone", "Measurements from this zone"],
  estimate_pooled: ["Messungen aus mehreren Zonen", "Measurements pooled across zones"],
  estimate_unknown: ["Unbekannt", "Unknown"],
  opened: ["Fensteröffnung im Horizont", "Window opening in this horizon"],
  openedYes: ["Bestätigt", "Confirmed"],
  openedNo: ["Keine beobachtet", "None observed"],
  waiting: ["Ausstehend", "Pending"],
  missing: ["Messlücke", "Missing measurement"],
  inactive: ["Keine Prognose konfiguriert.", "No room forecast configured."],
  collecting: ["Warte auf drei ausreichend erfasste Stunden.", "Waiting for three sufficiently observed hours."],
  unavailable: ["Prognosen sind nur für Administratoren im OBSERVE-Modus verfügbar.",
    "Forecasts are available only to administrators in OBSERVE mode."],
  loading: ["Messverlauf und Prognosen werden geladen …", "Loading measurement history and forecasts …"],
  loadError: ["Prognosen konnten nicht geladen werden.", "Forecasts could not be loaded."],
  profile: ["Lokales Modellprofil (JSON)", "Local model profile (JSON)"],
  save: ["Profil speichern", "Save profile"],
  saved: ["Profil gespeichert.", "Profile saved."],
};

const css = `
  :host { display:block; }
  ha-card { display:block; padding:clamp(12px, 3vw, 22px); }
  [hidden] { display:none !important; }
  h2 { margin:0 0 12px; font-size:1.2rem; }
  h3 { margin:16px 0 8px; font-size:1rem; }
  p { color:var(--secondary-text-color); }
  .scroll { overflow:auto; max-height:430px; }
  table { width:100%; border-collapse:collapse; font-variant-numeric:tabular-nums; }
  th, td { padding:7px; text-align:right; border-bottom:1px solid var(--divider-color); white-space:nowrap; }
  th:first-child, td:first-child { text-align:left; }
  th { position:sticky; top:0; background:var(--card-background-color, var(--primary-background-color)); }
  textarea { display:block; width:100%; min-height:10em; box-sizing:border-box; margin:8px 0; font:inherit; }
  details { margin-top:12px; }
  summary { cursor:pointer; padding-block:5px; }
  textarea, .zone, .forecast {
    border:1px solid var(--divider-color, #b9c3cf);
    border-radius:12px;
  }
  textarea { color:inherit; background:var(--card-background-color, var(--primary-background-color)); padding:8px; }
  button {
    background:var(--primary-color, #166485);
    color:var(--text-primary-color, #fff);
    border:0;
    border-radius:6px;
    padding:9px 14px;
    font:inherit;
    cursor:pointer;
  }
  button:disabled { opacity:.6; }
  .zone { min-width:0; margin-top:14px; padding:clamp(10px, 2.5vw, 16px); }
  .zone > header { display:flex; flex-wrap:wrap; align-items:center; gap:5px 12px; }
  .zone h3, .forecast h5 { margin:0; overflow-wrap:anywhere; }
  h4 { margin:16px 0 8px; font-size:.875rem; }
  h5 { font-size:.875rem; }
  .badge {
    border-radius:20px;
    padding:2px 8px;
    background:var(--secondary-background-color, #eef2f6);
    font-size:.75rem;
  }
  .quality { margin:8px 0; padding-inline-start:18px; color:var(--secondary-text-color); font-size:.8rem; }
  .grid, .metrics { display:grid; gap:8px; grid-template-columns:repeat(auto-fit, minmax(min(100%, 220px), 1fr)); }
  .metrics { grid-template-columns:repeat(auto-fit, minmax(min(100%, 95px), 1fr)); margin:10px 0; }
  .metrics dt, .facts dt, .time, .note { color:var(--secondary-text-color); font-size:.78rem; }
  .metrics dt, .facts dt { overflow-wrap:anywhere; }
  .metrics dd { margin:3px 0 0; font-weight:600; overflow-wrap:anywhere; }
  .forecast { padding:10px; min-width:0; background:var(--secondary-background-color, transparent); }
  .forecast .predicted { display:block; font-size:clamp(1.35rem, 3vw, 1.65rem); margin:4px 0; }
  .facts { display:grid; grid-template-columns:minmax(0, 1fr) minmax(0, 1fr); align-items:baseline; gap:5px 8px; margin:8px 0 0; }
  .facts > div { display:contents; }
  .facts dd { margin:0; text-align:end; overflow-wrap:anywhere; font-size:.84rem; }
  .time { margin:3px 0; overflow-wrap:anywhere; }
  .time time { color:var(--primary-text-color); }
  .note { margin:8px 0 0; }
  .prior { margin-top:10px; padding-top:7px; border-top:1px solid var(--divider-color, #b9c3cf); }
  .history { margin-top:6px; padding-inline-start:0; list-style:none; max-height:520px; overflow:auto; }
  .history li { padding:8px 0; border-top:1px solid var(--divider-color, #b9c3cf); }
  .history details { margin-top:4px; }
  .airing { padding:0 6px; border:1px solid var(--divider-color, #b9c3cf); border-radius:8px; margin-top:0; }
  strong, dd, time { font-variant-numeric:tabular-nums; }
`;

function node(tag, label) {
  const element = document.createElement(tag);
  if (label !== undefined) element.textContent = label;
  return element;
}

function styled(tag, className, label) {
  const element = node(tag, label);
  element.className = className;
  return element;
}

function details(label, key, ...children) {
  const element = node("details");
  element.dataset.detail = key;
  element.append(node("summary", label), ...children);
  return element;
}

function facts(entries, className = "facts") {
  const list = styled("dl", className);
  for (const [label, value] of entries) {
    const pair = node("div");
    const item = node("dd");
    item.append(value);
    pair.append(node("dt", label), item);
    list.append(pair);
  }
  return list;
}

function numeric(format, unit, value) {
  return Number.isFinite(value) ? `${format.format(value)} ${unit}`.trimEnd() : "—";
}

function formats(language, timeZone) {
  const dateOpts = {day: "2-digit", month: "2-digit", hour: "2-digit", minute: "2-digit", timeZone};
  const date = new Intl.DateTimeFormat(language, dateOpts);
  const local = new Intl.DateTimeFormat(language, {...dateOpts, year: "numeric", second: "2-digit",
    hourCycle: "h23", timeZoneName: "shortOffset"});
  const temp = new Intl.NumberFormat(language, {minimumFractionDigits: 2, maximumFractionDigits: 2});
  const amount = new Intl.NumberFormat(language, {maximumFractionDigits: 1});
  const percent = new Intl.NumberFormat(language, {style: "percent", maximumFractionDigits: 1});
  return {
    date, local,
    temperature: value => numeric(temp, "°C", value),
    difference: value => numeric(temp, "K", value),
    number: (value, unit) => numeric(amount, unit, value),
    percent: value => numeric(percent, "", value),
  };
}

function timestamp(format, value) {
  const date = new Date(value);
  if (!value || !Number.isFinite(date.getTime())) return document.createTextNode("—");
  const element = node("time", format.format(date));
  element.dateTime = value;
  return element;
}

function groups(rows) {
  const zones = new Map();
  for (const point of rows) {
    const key = JSON.stringify([point.zone, point.name, point.measurement_key]);
    if (!zones.has(key)) zones.set(key, {name: point.name, hours: new Map()});
    const {hours} = zones.get(key);
    if (!hours.has(point.target_start)) hours.set(point.target_start, new Map());
    hours.get(point.target_start).set(point.horizon, point);
  }
  return zones;
}

class ThermoTwinRoomForecastCard extends HTMLElement {
  constructor() {
    super();
    this.attachShadow({mode: "open"});
    this.session = 0;
    const style = node("style", css);
    const card = node("ha-card");
    this.heading = node("h2");
    this.content = node("div");
    this.settings = node("details");
    this.summary = node("summary");
    this.input = node("textarea");
    this.input.spellcheck = false;
    this.button = node("button");
    this.button.type = "button";
    this.message = node("p");
    this.message.setAttribute("role", "status");
    this.button.addEventListener("click", () => this.save());
    this.settings.append(this.summary, this.input, this.button, this.message);
    this.settings.hidden = true;
    card.append(this.heading, this.content, this.settings);
    this.shadowRoot.append(style, card);
  }

  setConfig(config) {
    this.configure = config.configure === true;
    this.settings.hidden = !this.configure;
    this.render();
  }

  set hass(hass) {
    const old = this._hass;
    this._hass = hass;
    if (!old || old.connection !== hass.connection || old.user?.id !== hass.user?.id
        || old.user?.is_admin !== hass.user?.is_admin) {
      this.resetSession();
      if (this.isConnected) this.refresh();
    } else if (this.languageFor(old) !== this.language() || old.config?.time_zone !== hass.config?.time_zone) {
      this.render();
    }
  }

  connectedCallback() {
    this.timer = setInterval(() => this.refresh(), 60_000);
    if (this._hass) this.refresh();
  }

  disconnectedCallback() {
    clearInterval(this.timer);
    this.resetSession();
  }

  resetSession() {
    this.session++;
    this.result = null;
    this.readError = null;
    this.saving = false;
    this.button.disabled = false;
    this.settings.open = false;
    this.input.value = "";
    this.message.textContent = "";
    this.render();
  }
  getCardSize() { return 6; }

  languageFor(hass) { return hass?.locale?.language ?? hass?.language ?? "en"; }

  language() { return this.languageFor(this._hass); }

  t(key) { return strings[key]?.[this.language().startsWith("de") ? 0 : 1]; }

  async refresh() {
    if (!this._hass || !this.isConnected || this.saving || this.readSession === this.session) return;
    const session = this.session;
    this.readSession = session;
    if (!this.result) this.render();
    try {
      const result = await this._hass.callWS({type: "thermotwin/room_forecast"});
      if (!this.isConnected || this.session !== session || this.saving) return;
      this.result = result;
      this.readError = null;
    } catch (error) {
      if (!this.isConnected || this.session !== session || this.saving) return;
      this.resetSession();
      this.readError = ["unauthorized", "observe_only", "not_loaded"].includes(error?.code)
        ? "unavailable" : "loadError";
    } finally {
      if (this.readSession === session) this.readSession = null;
    }
    this.render();
  }

  async save() {
    if (!this._hass || !this.result || this.saving) return;
    const session = ++this.session;
    this.saving = true;
    this.button.disabled = true;
    try {
      const profile = JSON.parse(this.input.value);
      const result = await this._hass.callWS({type: "thermotwin/room_forecast", profile});
      if (!this.isConnected || this.session !== session) return;
      this.result = result;
      this.readError = null;
      this.message.textContent = this.t("saved");
      this.render();
    } catch (error) {
      if (!this.isConnected || this.session !== session) return;
      if (["unauthorized", "observe_only", "not_loaded"].includes(error?.code)) {
        this.resetSession();
        this.readError = "unavailable";
        this.render();
      } else {
        this.message.textContent = error?.message ?? this.t("loadError");
      }
    } finally {
      if (this.session === session) {
        this.saving = false;
        this.button.disabled = false;
      }
    }
  }

  render() {
    this.heading.textContent = this.t("title");
    this.summary.textContent = this.t("profile");
    this.input.setAttribute("aria-label", this.t("profile"));
    this.button.textContent = this.t("save");
    this.settings.hidden = !this.configure || !this.result;
    if (this.result && !this.settings.open) this.input.value = JSON.stringify(this.result.profile, null, 2);
    const open = new Set([...this.content.querySelectorAll("details[open]")].map(element => element.dataset.detail));
    const focus = this.shadowRoot.activeElement?.closest("details[data-detail]")?.dataset.detail;
    this.content.replaceChildren();
    if (!this.result || this.readError) {
      if (this.readError) this.content.append(node("p", this.t(this.readError)));
      else if (this.readSession === this.session) this.content.append(node("p", this.t("loading")));
      return;
    }
    const format = formats(this.language(), this._hass?.config?.time_zone);
    if (this.result.current) {
      const storage = this.result.storage;
      if (storage && [storage.recorder_signals, storage.journal_signals].every(n => Number.isSafeInteger(n) && n >= 0)) {
        const label = [this.t("storage"), `HA Recorder ${storage.recorder_signals}`,
          `${this.t("journal")} ${storage.journal_signals}`].join(" · ");
        this.content.append(details(label, "storage", styled("p", "note", this.t("storageHint"))));
      }
      this.renderCurrent(format);
    } else if (this.result.rows.length) {
      this.renderLegacy(format);
    } else {
      this.content.append(node("p", this.t(this.result.configured ? "collecting" : "inactive")));
    }
    for (const element of this.content.querySelectorAll("details[data-detail]")) {
      element.open = open.has(element.dataset.detail);
    }
    if (focus) {
      [...this.content.querySelectorAll("details[data-detail]")]
        .find(element => element.dataset.detail === focus)?.querySelector("summary").focus({preventScroll: true});
    }
  }

  labeledFacts(entries, className) {
    return facts(entries.map(([key, value]) => [this.t(key), value]), className);
  }

  renderCurrent(format) {
    const {current, rows} = this.result;
    const active = new Map(Object.entries(current).map(([id, state]) => [id, {state, points: []}]));
    const archive = [];
    const earlier = new Map();
    for (const point of rows) {
      const entry = active.get(point.zone);
      const modern = ["comparison", "persistence", "quiet", "ventilation"]
        .some(field => Object.hasOwn(point, field));
      if (!modern) {
        archive.push(point);
      } else if (entry?.state.measurement_key && entry.state.measurement_key === point.measurement_key) {
        entry.points.push(point);
      } else {
        const key = JSON.stringify([point.zone, point.name, point.measurement_key]);
        if (!earlier.has(key)) earlier.set(key, []);
        earlier.get(key).push(point);
      }
    }
    for (const [id, {state, points}] of active) {
      this.content.append(this.renderZone(id, state, points, format));
    }
    if (!active.size) this.content.append(node("p", this.t(this.result.configured ? "forecastsMissing" : "inactive")));
    if (archive.length || earlier.size) {
      const previous = details(this.t("previousHistory"), "archive");
      this.renderLegacy(format, archive, previous);
      for (const [key, points] of earlier) {
        previous.append(node("h3", points[0].name), this.renderHistory(key, points, format));
      }
      this.content.append(previous);
    }
  }

  renderZone(id, state, points, format) {
    const section = styled("section", "zone");
    const header = node("header");
    const name = node("h3", state.name ?? id);
    header.append(name);
    if (state.provisional) header.append(styled("span", "badge", this.t("provisional")));
    section.append(header, this.labeledFacts([
      ["indoor", format.temperature(state.indoor)],
      ["co2", format.number(state.ppm, "ppm")],
      ["mode", this.t(state.mode) ?? this.t("unknown")],
      ["outdoor", this.t(state.outside_source === "missing" ? "no_source" : state.outside_source) ?? this.t("unknown")],
    ], "metrics"));
    const messages = (state.quality ?? []).map(code => this.t(code)).filter(Boolean);
    if (messages.length) {
      const quality = styled("ul", "quality");
      quality.append(...messages.map(label => node("li", label)));
      section.append(quality);
    }

    if (state.gaps?.length) {
      const gaps = node("ul");
      for (const gap of state.gaps) {
        const item = node("li", gap.entity_id);
        item.append(" · ", timestamp(format.local, gap.start), " · ", this.t(gap.reason) ?? this.t("unknown"));
        gaps.append(item);
      }
      section.append(details(this.t("gaps"), JSON.stringify([id, "gaps"]), gaps));
    }

    const grid = styled("div", "grid");
    const sorted = [...points].sort((a, b) => Date.parse(b.issued_at) - Date.parse(a.issued_at));
    const visible = new Set();
    for (const [horizon, label] of [[1, "one"], [3, "three"]]) {
      const series = sorted.filter(point => point.horizon === horizon);
      const latest = series[0];
      const card = styled("div", "forecast");
      card.append(node("h5", this.t(label)));
      if (latest) {
        visible.add(latest);
        card.append(styled("strong", "predicted", format.temperature(latest.predicted)),
          this.forecastTimes(latest, format), this.observation(latest, format),
          ...this.forecastDetails(latest, format, [id, horizon, "latest"]));
        if (!Number.isFinite(latest.actual)) {
          const checked = series.find(point => Number.isFinite(point.actual));
          if (checked) {
            const prior = styled("div", "prior");
            prior.append(node("strong", this.t("latestActual")), this.forecastTimes(checked, format),
              this.observation(checked, format, true));
            if (checked.quality?.includes("reduced")) prior.append(node("small", this.t("reduced")));
            card.append(prior);
          }
        }
      } else {
        card.append(node("p", this.t("forecastsMissing")));
      }
      grid.append(card);
    }
    section.append(node("h4", this.t("latest")), grid);

    const airing = styled("div", "grid");
    for (const [horizon, label] of [[1, "airOne"], [3, "airThree"]]) {
      const estimate = state.ventilation?.[horizon] ?? {};
      const status = this.t(`air_${estimate.status}`) ?? this.t("air_unknown");
      const panel = details(`${this.t(label)} · ${status}`, JSON.stringify([id, horizon, "airing"]),
        this.ventilationFacts(estimate, format));
      panel.className = "airing";
      airing.append(panel);
    }
    section.append(node("h4", this.t("ventilation")), airing);
    const history = sorted.filter(point => !visible.has(point));
    if (history.length) section.append(this.renderHistory(id, history, format));
    return section;
  }

  forecastTimes(point, {local}) {
    const group = node("div");
    const target = styled("p", "time");
    target.append(this.t("target"), " · ", timestamp(local, point.target_start), " – ", timestamp(local, point.target_end));
    const issued = styled("p", "time");
    issued.append(this.t("issued"), " · ", timestamp(local, point.issued_at));
    group.append(target, issued);
    return group;
  }

  observation(point, format, includeForecast = false) {
    const measured = Number.isFinite(point.actual);
    const error = measured && Number.isFinite(point.predicted) ? Math.abs(point.actual - point.predicted) : null;
    const entries = [
      ["actual", measured ? format.temperature(point.actual) : this.t(point.settled ? "missing" : "waiting")],
      ["error", format.difference(error)],
    ];
    if (includeForecast) entries.unshift(["predicted", format.temperature(point.predicted)]);
    return this.labeledFacts(entries);
  }

  forecastDetails(point, format, key) {
    const extras = [];
    for (const code of ["reduced", "recorder_mean", "recorder_held", "recorder_raw"]) {
      if (point.quality?.includes(code)) extras.push(styled("div", "quality", this.t(code)));
    }
    const baseline = point.quality?.includes("reduced") ? "lastReading" : "persistence";
    const reference = [["old", point.comparison], [baseline, point.persistence], ["quiet", point.quiet]]
      .filter(([, value]) => Number.isFinite(value));
    if (reference.length) {
      extras.push(details(this.t("comparison"), JSON.stringify([...key, "comparison"]),
        this.labeledFacts(reference.map(([label, value]) => [label, format.temperature(value)]))));
    }
    if (point.ventilation || Object.hasOwn(point, "actual_opened")) {
      const estimate = point.ventilation ?? {};
      const confirmation = point.actual_opened === true ? "openedYes" : point.actual_opened === false
        ? "openedNo" : point.settled ? "unknown" : "waiting";
      const facts = [["opened", this.t(confirmation)]];
      if (point.actual_opened && Number.isFinite(point.actual) && Number.isFinite(point.persistence)) {
        facts.push(["reaction", format.difference(point.actual - point.persistence)]);
      }
      if (point.revision) facts.push(["revision", point.revision.slice(0, 12)]);
      if (point.outside_source) facts.push(["outdoor", this.t(point.outside_source) ?? this.t("unknown")]);
      extras.push(details(this.t("air_issued"), JSON.stringify([...key, "issued-air"]),
        this.ventilationFacts(estimate, format, facts)));
    }
    return extras;
  }

  ventilationFacts(estimate, format, extra = []) {
    const status = estimate.status;
    const source = this.t(`estimate_${estimate.source}`) ?? this.t("estimate_unknown");
    const energyEligible = status === "expected" || status === "due" || Number.isFinite(estimate.loss_wh);
    const entries = [
      ["mode", this.t(`air_${estimate.status}`) ?? this.t("air_unknown")],
      ["basisCo2", format.number(estimate.ppm, "ppm")],
    ];
    if (estimate.threshold_at || energyEligible) entries.push(["threshold", timestamp(format.local, estimate.threshold_at)]);
    if (Number.isFinite(estimate.probability) || energyEligible) {
      entries.push(["probability", format.percent(estimate.probability)]);
      if (estimate.probability_source && estimate.probability_source !== estimate.source) {
        entries.push(["probabilitySource", this.t(`estimate_${estimate.probability_source}`) ?? this.t("estimate_unknown")]);
      }
    }
    if (energyEligible) entries.push(
      ["duration", format.number(estimate.duration_min, "min")],
      ["dropPpm", format.number(estimate.drop_ppm, "ppm")],
      ["dropK", format.number(estimate.drop_k, "K")],
      ["recoveryK", format.number(estimate.recovery_k, "K")],
      ["loss", format.number(estimate.loss_wh, "Wh")],
      ["expectedEnergy", format.number(estimate.expected_wh, "Wh")],
      ["band", Number.isFinite(estimate.low_wh) && Number.isFinite(estimate.high_wh)
        ? `${format.number(estimate.low_wh, "Wh")} – ${format.number(estimate.high_wh, "Wh")}` : "—"],
    );
    entries.push(["source", source]);
    for (const [label, origin] of [["dropSource", estimate.drop_source], ["recoverySource", estimate.recovery_source]]) {
      if (energyEligible && origin && origin !== estimate.source) {
        entries.push([label, this.t(`estimate_${origin}`) ?? this.t("estimate_unknown")]);
      }
    }
    entries.push(...extra);
    const content = node("div");
    content.append(this.labeledFacts(entries));
    if (energyEligible) content.append(styled("p", "note", this.t("energyNote")));
    return content;
  }

  renderHistory(id, points, format) {
    const list = styled("ol", "history");
    for (const point of points.slice(0, 24)) {
      const item = node("li");
      const label = this.t(point.horizon === 1 ? "one" : "three");
      const key = [id, point.horizon, point.target_start, point.issued_at];
      item.append(node("strong", `${label} · ${format.temperature(point.predicted)}`),
        this.forecastTimes(point, format), this.observation(point, format), ...this.forecastDetails(point, format, key));
      list.append(item);
    }
    return details(this.t("history"), JSON.stringify([id, "history"]), list);
  }

  renderLegacy({date, local, temperature}, rows = this.result.rows, into = this.content) {
    for (const {name, hours} of groups(rows).values()) {
      const table = node("table");
      table.setAttribute("aria-label", name);
      const heading = node("thead");
      const labels = node("tr");
      for (const key of ["hour", "one", "three", "actual"]) {
        const cell = node("th", this.t(key));
        cell.scope = "col";
        labels.append(cell);
      }
      heading.append(labels);
      const body = node("tbody");
      for (const [start, points] of [...hours].reverse().slice(0, 12)) {
        const row = node("tr");
        const hour = node("th", date.format(new Date(start)));
        hour.scope = "row";
        hour.title = local.format(new Date(start));
        row.append(hour);
        for (const horizon of [1, 3]) {
          const point = points.get(horizon);
          const cell = node("td", point ? temperature(point.predicted) : "—");
          if (point) cell.title = local.format(new Date(point.issued_at));
          row.append(cell);
        }
        const available = [...points.values()];
        const actual = available.find(point => Number.isFinite(point.actual));
        const status = available.every(point => point.settled) ? "missing" : "waiting";
        row.append(node("td", actual ? temperature(actual.actual) : this.t(status)));
        body.append(row);
      }
      const scroll = node("div");
      scroll.className = "scroll";
      table.append(heading, body);
      scroll.append(table);
      into.append(node("h3", name), scroll);
    }
  }
}

if (!customElements.get("thermotwin-room-forecast")) {
  customElements.define("thermotwin-room-forecast", ThermoTwinRoomForecastCard);
  window.customCards = window.customCards ?? [];
  window.customCards.push({type: "thermotwin-room-forecast", name: "ThermoTwin Room Forecast"});
}
