const strings = {
  title: ["Raumtemperatur-Prognose", "Room temperature forecast"],
  hour: ["Zielstunde ab", "Target hour starts"],
  one: ["Prognose 1 h", "1 h forecast"],
  three: ["Prognose 3 h", "3 h forecast"],
  actual: ["Gemessen", "Measured"],
  waiting: ["Ausstehend", "Pending"],
  missing: ["Messlücke", "Missing measurement"],
  inactive: ["Keine Prognose konfiguriert.", "No room forecast configured."],
  collecting: ["Warte auf drei ausreichend erfasste Stunden.", "Waiting for three sufficiently observed hours."],
  unavailable: ["Prognosen sind nur für Administratoren im OBSERVE-Modus verfügbar.",
    "Forecasts are available only to administrators in OBSERVE mode."],
  loadError: ["Prognosen konnten nicht geladen werden.", "Forecasts could not be loaded."],
  profile: ["Lokales Modellprofil (JSON)", "Local model profile (JSON)"],
  save: ["Profil speichern", "Save profile"],
  saved: ["Profil gespeichert.", "Profile saved."],
};

const css = `
  :host { display:block; }
  ha-card { padding:16px; }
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
`;

function node(tag, label) {
  const element = document.createElement(tag);
  if (label !== undefined) element.textContent = label;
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

  t(key) { return strings[key][this._hass?.language?.startsWith("de") ? 0 : 1]; }

  async refresh() {
    if (!this._hass || !this.isConnected || this.saving) return;
    const session = this.session;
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
    this.content.replaceChildren();
    if (this.readError || !this.result?.rows.length) {
      const status = this.readError ?? (this.result ? (this.result.configured ? "collecting" : "inactive") : null);
      if (status) this.content.append(node("p", this.t(status)));
      return;
    }
    const language = this._hass.language;
    const timeZone = this._hass.config.time_zone;
    const dateOpts = {day: "2-digit", month: "2-digit", hour: "2-digit", minute: "2-digit", timeZone};
    const date = new Intl.DateTimeFormat(language, dateOpts);
    const offsetDate = new Intl.DateTimeFormat(language, {...dateOpts, timeZoneName: "shortOffset"});
    const number = new Intl.NumberFormat(language, {minimumFractionDigits: 2, maximumFractionDigits: 2});
    const temperature = value => `${number.format(value)} °C`;
    for (const {name, hours} of groups(this.result.rows).values()) {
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
        hour.title = offsetDate.format(new Date(start));
        row.append(hour);
        for (const horizon of [1, 3]) {
          const point = points.get(horizon);
          const cell = node("td", point ? temperature(point.predicted) : "—");
          if (point) cell.title = offsetDate.format(new Date(point.issued_at));
          row.append(cell);
        }
        const available = [...points.values()];
        const actual = available.find(point => point.actual !== null);
        const status = available.every(point => point.settled) ? "missing" : "waiting";
        row.append(node("td", actual ? temperature(actual.actual) : this.t(status)));
        body.append(row);
      }
      const scroll = node("div");
      scroll.className = "scroll";
      table.append(heading, body);
      scroll.append(table);
      this.content.append(node("h3", name), scroll);
    }
  }
}

if (!customElements.get("thermotwin-room-forecast")) {
  customElements.define("thermotwin-room-forecast", ThermoTwinRoomForecastCard);
  window.customCards = window.customCards ?? [];
  window.customCards.push({type: "thermotwin-room-forecast", name: "ThermoTwin Room Forecast"});
}
