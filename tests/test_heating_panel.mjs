import assert from "node:assert/strict";
import {once} from "node:events";
import {readFile} from "node:fs/promises";
import {createServer} from "node:http";
import {test} from "node:test";

const {chromium} = await import(process.env.HEATING_PLAYWRIGHT_MODULE ?? "playwright");
const script = await readFile(new URL(
  "../custom_components/thermotwin/frontend/heating-panel.js", import.meta.url,
));
const forecastCard = await readFile(new URL(
  "../custom_components/thermotwin/frontend/room-forecast-card.js", import.meta.url,
));
const html = `<!doctype html><meta name="viewport" content="width=device-width">
  <title>Heating panel test</title><script type="module" src="/heating-panel.js"></script>`;

async function withPanel(mode, scenario) {
  let browser;
  try {
    browser = await chromium.launch({executablePath: process.env.HEATING_CHROMIUM_BINARY});
    const page = await browser.newPage({viewport: {width: 425, height: 900}});
    page.setDefaultTimeout(7500);
    await page.route("https://heating.test/**", route => {
      const path = new URL(route.request().url()).pathname;
      const asset = path === "/heating-panel.js" ? script : path === "/room-forecast-card.js" ? forecastCard : null;
      return route.fulfill({contentType: asset ? "text/javascript" : "text/html", body: asset ?? html});
    });
    const errors = [];
    page.on("pageerror", error => errors.push(error));
    await page.goto("https://heating.test/");
    await page.evaluate(async ({language, admin, control, forecastResult}) => {
      await customElements.whenDefined("thermotwin-panel");
      const config = {
        schema_version: 2, timezone: "Europe/Berlin", extra: {preserve: true}, zones: [], overrides: [],
        rooms: [{id: "main", name: "Esszimmer", program_id: "comfort"}],
        programs: [{id: "comfort", name: "<Komfort>", points: [
          {id: "start", weekdays: [1, 2, 3, 4, 5, 6, 7], local_time: "07:00",
            nominal_c: 20, minimum_offset_k: 0.5, maximum_offset_k: 0.3},
        ]}],
        circuits: [{id: "loop_main", name: "HK01", room_id: "main", valve_group: "valve_main"}],
      };
      window.calls = [];
      window.data = {
        config, revision: 1, can_admin: admin, can_control: control, automatic: false,
        snapshot: {
          time: "2026-01-05T05:30:00+00:00", pump_on: true, rooms: [
            {id: "main", room_temperature: 19.7, target_min: 19.5, target_nominal: 20, target_max: 20.3,
              target_source_id: "comfort", target_deadline: "2026-01-05T08:00:00+00:00"},
          ],
          circuits: [{id: "loop_main", valve_command: true, valve_opening: 0.5, effective_flow: 0.5}],
        },
      };
      const panel = document.createElement("thermotwin-panel");
      document.body.append(panel);
      panel.hass = {
        locale: {language}, config: {time_zone: "Europe/Berlin"},
        async callWS(message) {
          window.calls.push(structuredClone(message));
          if (forecastResult && message.type === "thermotwin/get") return {mode: "observe", can_admin: admin};
          if (forecastResult && message.type === "thermotwin/room_forecast") {
            if (message.profile) forecastResult.profile = message.profile;
            return structuredClone(forecastResult);
          }
          if (["thermotwin/observe", "thermotwin/observe_bind"].includes(message.type)) {
            return {mode: "OBSERVE", start: "2026-01-05T05:30:00Z", end: "2026-01-05T06:30:00Z",
              bindings: [], quality: {}, meters: {readings: [], intervals: []},
              forecasts: {status: "missing"}, physical_control_enabled: false};
          }
          if (message.type === "thermotwin/save") {
            if (message.revision !== window.data.revision) throw new Error("Conflict");
            window.data.config = message.config;
            window.data.revision++;
            const main = window.data.config.rooms.find(room => room.id === "main");
            if (main.temperature_sensor === null) window.data.snapshot.rooms[0].room_temperature = null;
            window.data.snapshot.rooms[0].zone_id = main.zone_id;
          }
          if (message.type === "thermotwin/advance") {
            window.data.snapshot.time = "2026-01-05T05:45:00+00:00";
          }
          if (message.type === "thermotwin/controller") {
            const snapshot = window.data.snapshot;
            const revision = snapshot.local_control?.revision ?? 0;
            if (message.api_version !== 1 || message.revision !== revision) throw new Error("Controller conflict");
            const {action, payload} = message;
            if (action === "commission") {
              snapshot.local_control = {
                started: true, revision: 1, instance_id: "virtual", generation: 1, state: "READY",
                profile: {period_s: 1800, duty: 40, start_fraction: 0.5, mode: "INTERNAL_PWM",
                  pump_start_strategy: "adaptive"},
                environment: {grace_s: 1200, recovery_s: 7200, setback_k: 2, critical_age_s: 120,
                  supply_limit_c: 42, surface_limit_c: 29},
                instruments: {supply_c: 33, surface_c: 23, interlock: false, supply_online: true, surface_online: true},
                valve_profiles: {valve_main: {polarity: "NC", flow_qualified: true}},
                qualification: {mode: "virtual"}, now: 0, journal: [],
              };
            } else {
              const status = snapshot.local_control;
              if (action === "configure") {
                status.profile = {...status.profile, ...payload.settings.pump};
                status.environment = {...status.environment, ...payload.settings.environment};
                status.revision++;
              }
              if (action === "window") {
                status.room_status = {[payload.room]: {regime: payload.open === null ? "unknown" : "short"}};
              }
              if (action === "instruments") {
                status.state = payload.signals.interlock ? "FAULT" : "READY";
              }
              if (action === "mode") {
                status.state = status.operating_state = payload.mode;
                status.manual_until = status.now + payload.duration_s;
              }
              if (action === "watchdog_test") {
                status.watchdog_test = {passed: true, at: status.now, deadline: status.now + 12};
              }
              status.journal.push({event: action});
            }
          }
          if (message.type === "thermotwin/automatic") window.data.automatic = message.enabled;
          if (message.type === "thermotwin/preview") {
            return {time: message.at, rooms: window.data.snapshot.rooms};
          }
          if (message.type === "thermotwin/week") {
            const regular = {target_min: 19.5, target_nominal: 20, target_max: 20.3,
              target_source: "program", target_source_id: "comfort", target_point_id: "start"};
            const days = Array.from({length: 7}, (_, index) => {
              const date = `2026-10-${19 + index}`;
              return {date, segments: [{at: `${date}T00:00:00+02:00`, ...regular}]};
            });
            days[6].segments.push(
              {at: "2026-10-25T02:30:00+02:00", ...regular, target_source: "override", target_source_id: "party",
                target_deadline: "2026-10-25T03:30:00+01:00"},
              {at: "2026-10-25T02:30:00+01:00", ...regular},
            );
            return {timezone: window.data.config.timezone, days};
          }
          const result = structuredClone(window.data);
          if (message.type === "thermotwin/get" && message.revision === result.revision) delete result.config;
          return result;
        },
      };
    }, mode);
    await page.getByRole("heading", {name: "ThermoTwin", exact: true}).waitFor();
    await scenario(page);
    assert.deepEqual(errors, []);
  } finally {
    await browser?.close();
  }
}

test("admin opens OBSERVE without losing an edited weekly program", async () => {
  await withPanel({language: "de", admin: true, control: true}, async page => {
    await page.getByRole("button", {name: "Wochenprogramme"}).click();
    const nominal = page.getByLabel("Nominalwert (°C)").first();
    await nominal.fill("21");
    await page.getByRole("button", {name: "OBSERVE", exact: true}).click();
    await page.getByRole("heading", {name: "Datenqualität"}).waitFor();
    await page.getByText("Keine beobachtete Prognose im Archiv für den angezeigten Horizont.").waitFor();
    await page.getByRole("button", {name: "Wochenprogramme"}).click();
    assert.equal(await nominal.inputValue(), "21");
  });
});

test("admin edits topology, shares a virtual valve, advances and previews", async () => {
  await withPanel({language: "de", admin: true, control: true}, async page => {
    await page.getByText("50 %", {exact: true}).waitFor();
    await page.getByLabel("Zeitschritt").selectOption("900");
    await page.getByRole("button", {name: "Zeit vorspulen"}).click();
    await page.getByText("2026-01-05 05:45:00+00:00", {exact: true}).waitFor();
    await page.getByRole("button", {name: "Automatik starten"}).click();
    await page.getByRole("button", {name: "Automatik pausieren"}).waitFor();
    await page.getByLabel("Datum und Uhrzeit mit Offset").fill("2026-01-05T07:00");
    await page.getByRole("button", {name: "Vorschau anzeigen"}).click();
    await page.getByText("Gib Datum und Uhrzeit", {exact: false}).waitFor();
    await page.getByLabel("Datum und Uhrzeit mit Offset").fill("2026-01-05T07:00+01:00");
    await page.getByRole("button", {name: "Vorschau anzeigen"}).click();
    await page.getByRole("heading", {name: "2026-01-05 07:00+01:00"}).waitFor();
    await page.getByRole("button", {name: "Räume und Heizkreise"}).click();
    await page.getByRole("button", {name: "Zone hinzufügen"}).click();
    const zones = page.locator("section").filter({has: page.getByRole("heading", {name: "Komfortzonen", exact: true})});
    await zones.getByLabel("Name", {exact: true}).fill("Essbereich");
    await page.getByRole("button", {name: "Raum hinzufügen"}).click();
    const rooms = page.locator("section").filter({has: page.getByRole("heading", {name: "Räume", exact: true})});
    await rooms.getByLabel("Name", {exact: true}).last().fill("Küche");
    await rooms.getByLabel("Komfortzone", {exact: true}).first().selectOption({label: "Essbereich"});
    await rooms.getByLabel("Komfortzone", {exact: true}).last().selectOption({label: "Essbereich"});
    await rooms.getByLabel("Temperaturmessung", {exact: true}).first().selectOption("unavailable");
    await page.getByRole("button", {name: "Heizkreis hinzufügen"}).click();
    const circuits = page.locator("section").filter({has: page.getByRole("heading", {name: "Heizkreise", exact: true})});
    await circuits.getByLabel("Name", {exact: true}).last().fill("HK02");
    await circuits.getByLabel("Raum", {exact: true}).last().selectOption({label: "Küche"});
    await circuits.getByLabel("Ventilgruppe").last().fill("valve_main");
    await circuits.getByLabel("Komfortzone", {exact: true}).last().selectOption({label: "Essbereich"});
    await circuits.getByLabel("Esszimmer", {exact: true}).last().check();
    await page.getByRole("button", {name: "Änderungen prüfen und speichern"}).click();
    await page.getByRole("dialog").getByRole("cell", {name: "Küche"}).waitFor();
    await page.getByRole("button", {name: "Änderungen speichern", exact: true}).click();
    await page.getByText("Änderungen gespeichert.").waitFor();
    const {config, revision} = await page.evaluate(() => window.data);
    assert.equal(revision, 2);
    assert.equal(config.rooms[1].name, "Küche");
    assert.equal(config.circuits[1].room_id, config.rooms[1].id);
    assert.equal(config.circuits[0].valve_group, config.circuits[1].valve_group);
    assert.equal(config.rooms[0].temperature_sensor, null);
    assert.equal(config.circuits[1].zone_id, config.zones[0].id);
    assert.equal(config.rooms[0].zone_id, config.zones[0].id);
    assert.deepEqual(config.circuits[1].path_room_ids, ["main"]);
    assert.deepEqual(config.extra, {preserve: true});
    await page.getByRole("button", {name: "Übersicht", exact: true}).click();
    await page.getByText("Ohne Messwert", {exact: true}).waitFor();
  });
});

test("resident reviews shared program changes, retains edits through ticks and sees conflicts", async () => {
  await withPanel({language: "en", admin: false, control: true}, async page => {
    await page.getByRole("button", {name: "Weekly programs"}).click();
    await page.getByRole("button", {name: "Copy program"}).click();
    const name = page.getByLabel("Program name");
    await name.fill("Morning");
    await page.getByLabel("Esszimmer", {exact: true}).selectOption({label: "Morning"});
    await page.getByLabel("Offset below (K)").fill("-1");
    await page.getByRole("button", {name: "Review and save changes"}).click();
    await page.getByText("Each switch point needs", {exact: false}).waitFor();
    await page.getByLabel("Offset below (K)").fill("0.5");
    await page.getByLabel("Nominal (°C)").fill("21");
    const ticks = await page.evaluate(() => window.calls.length);
    await page.waitForFunction(count => window.calls.length > count, ticks);
    assert.equal(await page.getByLabel("Nominal (°C)").inputValue(), "21");
    assert.equal(await page.getByLabel("Nominal (°C)").evaluate(el => el === el.getRootNode().activeElement), true);
    await page.getByRole("button", {name: "Review and save changes"}).click();
    await page.getByRole("cell", {name: "Morning", exact: true}).waitFor();
    await page.getByRole("button", {name: "Save changes", exact: true}).click();
    await page.getByText("Changes saved.").waitFor();
    await page.getByRole("button", {name: "Rooms and circuits"}).click();
    assert.equal(await page.getByRole("button", {name: "Add room"}).count(), 0);
    await page.getByRole("button", {name: "Overrides"}).click();
    await page.getByRole("button", {name: "Party", exact: true}).click();
    await page.getByLabel("Esszimmer", {exact: true}).check();
    await page.getByLabel("Increase from current nominal (K)").fill("1.5");
    await page.getByRole("button", {name: "Review and save changes"}).click();
    await page.getByRole("button", {name: "Save changes", exact: true}).click();
    await page.getByRole("heading", {name: "Party · Scheduled"}).waitFor();
    const party = await page.evaluate(() => window.data.config.overrides[0]);
    assert.deepEqual(party.targets, {main: {nominal_delta_k: 1.5}});
    assert.equal(party.starts_at, "2026-01-05T06:30:00+01:00");
    await page.getByRole("button", {name: "Weekly programs"}).click();
    await name.fill("Conflicting draft");
    await page.evaluate(() => { window.data.revision++; });
    await page.getByText("The saved configuration changed elsewhere.", {exact: false}).waitFor();
    assert.equal(await name.inputValue(), "Conflicting draft");
    assert.equal(await page.getByRole("button", {name: "Review and save changes"}).isDisabled(), true);
    await page.getByRole("button", {name: "Discard draft"}).click();
    assert.equal(await name.inputValue(), "Morning");
  });
});

test("reader sees setpoints and can preview without editing or advancing", async () => {
  await withPanel({language: "en", admin: false, control: false}, async page => {
    await page.getByRole("heading", {name: "Effective room setpoints"}).waitFor();
    assert.equal(await page.getByRole("button", {name: "Advance time"}).count(), 0);
    assert.equal(await page.getByRole("button", {name: "OBSERVE", exact: true}).count(), 0);
    await page.evaluate(() => {
      const {config, snapshot} = window.data;
      config.overrides.push({id: "comfort", kind: "exception", reason: "Birthday", room_ids: ["main"],
        priority: 1, timezone: "Europe/Berlin", starts_at: "2026-01-05T05:30:00+00:00",
        ends_at: "2026-01-05T08:30:00+00:00", targets: {main: {nominal_c: 20}}});
      snapshot.rooms[0].target_source = "override";
      window.data.revision++;
    });
    await page.getByText("Birthday", {exact: true}).waitFor();
    await page.getByRole("button", {name: "Show preview"}).click();
    await page.getByRole("heading", {name: "2026-01-05 06:30:00+01:00"}).waitFor();
    await page.getByRole("button", {name: "Week view", exact: true}).click();
    await page.getByLabel("Date in the week").fill("2026-10-25");
    await page.getByRole("button", {name: "Show week"}).click();
    const sunday = page.locator("article").last();
    await sunday.getByRole("heading", {name: "Sunday, October 25, 2026"}).waitFor();
    assert.equal(await page.locator("article").count(), 7);
    await sunday.getByRole("cell", {name: "02:30:00+02:00", exact: true}).waitFor();
    await sunday.getByRole("cell", {name: "02:30:00+01:00", exact: true}).waitFor();
    await sunday.getByRole("cell", {name: "2026-10-25 03:30:00+01:00", exact: true}).waitFor();
    assert.deepEqual(await page.evaluate(() => window.calls.find(call => call.type === "thermotwin/week")),
      {type: "thermotwin/week", at: "2026-10-25T12:00:00+01:00", room_id: "main"});
    await page.getByRole("button", {name: "Weekly programs"}).click();
    assert.equal(await page.getByLabel("Program name").isDisabled(), true);
    assert.equal(await page.getByLabel("Weekly program", {exact: true}).isDisabled(), false);
  });
});

test("admin commissions virtual actuation and sends revisioned settings and contact signals", async () => {
  await withPanel({language: "de", admin: true, control: true}, async page => {
    await page.getByRole("button", {name: "Aktorprüfung", exact: true}).click();
    await page.getByLabel("Anlagenprofil", {exact: true}).selectOption("flow_required");
    await page.getByRole("button", {name: "Virtuelle Anlage in Betrieb nehmen"}).click();
    await page.getByRole("heading", {name: "Pumpen- und Sicherheitsprofil"}).waitFor();
    await page.getByLabel("Pumpenperiode (s)").fill("2700");
    await page.getByLabel("Vorlaufgrenze (°C)").fill("41");
    await page.locator("summary").filter({hasText: "Weitere Pumpen- und Ventilparameter"}).click();
    const advanced = page.getByLabel("Weitere Pumpen- und Ventilparameter");
    const advancedSettings = JSON.parse(await advanced.inputValue());
    assert.deepEqual(advancedSettings.valves, {valve_main: {polarity: "NC"}});
    advancedSettings.valves.valve_main.open_delay_s = 0;
    await advanced.fill(JSON.stringify(advancedSettings));
    await page.getByRole("button", {name: "Aktorprofil speichern"}).click();
    await page.getByLabel("Pumpenperiode (s)").waitFor();
    await page.getByLabel("Kontaktkennung").fill("west");
    await page.getByLabel("Fensterkontakt", {exact: true}).selectOption("null");
    await page.getByRole("button", {name: "Fensterkontakt setzen"}).click();
    await page.getByRole("cell", {name: "unknown", exact: true}).waitFor();
    const requestManual = page.getByRole("button", {name: "Handversuch anfordern"});
    assert.equal(await requestManual.isDisabled(), true);
    await page.getByLabel("Dauer des Handversuchs (s)").fill("120");
    await page.getByLabel("Tastgrad des Handversuchs (%)").fill("25");
    await page.getByLabel("valve_main", {exact: true}).check();
    await page.getByRole("button", {name: "Handbetrieb freigeben"}).click();
    await requestManual.click();
    await page.getByRole("button", {name: "Ausfallabschaltung prüfen"}).click();
    await page.getByText("Bestanden", {exact: true}).waitFor();
    await page.getByLabel("Anlagenverriegelung").check();
    await page.getByRole("button", {name: "Signale setzen"}).click();
    await page.getByText("FAULT", {exact: true}).waitFor();
    await page.getByText("Aktorjournal", {exact: true}).click();
    await page.getByText(/"event": "instruments"/).waitFor();
    const commands = await page.evaluate(() => window.calls.filter(call => call.type === "thermotwin/controller"));
    assert.deepEqual(commands.map(({api_version, revision, action}) => [api_version, revision, action]),
      [[1, 0, "commission"], [1, 1, "configure"], [1, 2, "window"], [1, 2, "mode"],
        [1, 2, "manual"], [1, 2, "watchdog_test"], [1, 2, "instruments"]]);
    assert.deepEqual(commands[0].payload, {preset: "flow_required"});
    assert.equal(commands[1].payload.settings.pump.period_s, 2700);
    assert.equal(commands[1].payload.settings.environment.supply_limit_c, 41);
    assert.equal(commands[1].payload.settings.valves.valve_main.open_delay_s, 0);
    assert.deepEqual(commands[2].payload, {room: "main", contact: "west", open: null});
    assert.deepEqual(commands[3].payload, {mode: "MANUAL", duration_s: 120});
    assert.deepEqual(commands[4].payload, {groups: ["valve_main"], duty: 25, duration_s: 120});
    assert.deepEqual(commands[5].payload, {});
  });
});

test("non-admin has no actuator testing tab", async () => {
  await withPanel({language: "en", admin: false, control: true}, async page => {
    await page.getByRole("button", {name: "Overview", exact: true}).waitFor();
    assert.equal(await page.getByRole("button", {name: "Actuator testing"}).count(), 0);
  });
});

test("Room forecast card aligns issued forecasts with observed target hours", async () => {
  const browser = await chromium.launch({executablePath: process.env.HEATING_CHROMIUM_BINARY});
  try {
    const page = await browser.newPage();
    await page.route("https://heating.test/**", route => {
      const isScript = route.request().url().endsWith("/room-forecast-card.js");
      return route.fulfill({
        contentType: isScript ? "text/javascript" : "text/html",
        body: isScript ? forecastCard : '<script type="module" src="/room-forecast-card.js"></script>',
      });
    });
    await page.goto("https://heating.test/");
    await page.evaluate(async () => {
      await customElements.whenDefined("thermotwin-room-forecast");
      const card = document.createElement("thermotwin-room-forecast");
      card.setConfig({type: "custom:thermotwin-room-forecast"});
      document.body.append(card);
      card.hass = {
        language: "de", config: {time_zone: "Europe/Berlin"}, connection: {},
        async callWS(message) {
          window.forecastCall = message;
          const point = {zone: "study", name: "<Arbeitszimmer>", target_start: "2026-01-05T05:30:00Z"};
          return {configured: true, profile: {}, rows: [
            {...point, horizon: 1, predicted: 20.48, actual: 20.3, settled: true,
              issued_at: "2026-01-05T05:30:00Z"},
            {...point, horizon: 3, predicted: 19.52, actual: 20.3, settled: true,
              issued_at: "2026-01-05T03:30:00Z"},
            {...point, horizon: 3, predicted: 20.04, actual: null, settled: false,
              target_start: "2026-01-05T06:30:00Z", issued_at: "2026-01-05T04:30:00Z"},
          ]};
        },
      };
    });
    const measured = page.getByText("20,30 °C", {exact: true});
    await measured.waitFor();
    assert.match(await measured.locator("..").innerText(), /20,48 °C\s+19,52 °C\s+20,30 °C/);
    await page.getByText("Ausstehend", {exact: true}).waitFor();
    await page.getByRole("heading", {name: "<Arbeitszimmer>"}).waitFor();
    assert.deepEqual(await page.evaluate(() => window.forecastCall), {type: "thermotwin/room_forecast"});
    assert.equal(await page.getByRole("button", {name: "Profil speichern"}).count(), 0);
    const parallel = await page.evaluate(async () => {
      const card = document.querySelector("thermotwin-room-forecast");
      let calls = 0;
      const pending = Promise.withResolvers();
      card.hass = {language: "de", connection: {}, callWS() { calls++; return pending.promise; }};
      const loading = card.shadowRoot.textContent.includes("Messverlauf und Prognosen werden geladen");
      void card.refresh();
      const during = calls;
      card.hass = {language: "de", connection: {}, async callWS() {
        calls++;
        return {configured: false, rows: []};
      }};
      pending.resolve({configured: true, rows: []});
      await pending.promise;
      await card.refresh();
      return {loading, during, calls, configured: card.result.configured};
    });
    assert.deepEqual(parallel, {loading: true, during: 1, calls: 3, configured: false});
  } finally {
    await browser.close();
  }
});

test("versioned frontend loads the current card and planning module with a warm legacy HTTP cache", async () => {
  const {version} = JSON.parse(await readFile(new URL(
    "../custom_components/thermotwin/manifest.json", import.meta.url,
  )));
  const currentBase = `/thermotwin_ui/${version}`;
  const legacyBase = "/thermotwin_ui";
  const cardName = "room-forecast-card.js";
  const panelName = "heating-panel.js";
  const planningName = "planning-configuration.js";
  const tag = "thermotwin-room-forecast";
  const assets = {
    [cardName]: forecastCard,
    [panelName]: script,
    [planningName]: await readFile(new URL(
      "../custom_components/thermotwin/frontend/planning-configuration.js", import.meta.url,
    )),
  };
  const legacy = {
    [cardName]: `customElements.define(${JSON.stringify(tag)}, class extends HTMLElement {
      static cachedLegacy = true;
    });`,
    [planningName]: "export function mountConfiguration() { throw new Error('Legacy planning module'); }",
  };
  const requests = [];
  let upgraded = false;
  const server = createServer((request, response) => {
    const path = request.url;
    requests.push(path);
    if (path === "/before" || path === "/cache-check" || path === "/after") {
      const base = path === "/after" ? currentBase : legacyBase;
      const names = path === "/after" ? [cardName, panelName] : [cardName, planningName];
      response.writeHead(200, {
        "Content-Type": "text/html",
        "Cache-Control": "no-store",
        "Content-Security-Policy": "default-src 'self'; style-src 'unsafe-inline'",
      });
      response.end(`<!doctype html><title>Asset upgrade</title>${names.map(name =>
        `<script type="module" src="${base}/${name}"></script>`).join("")}`);
      return;
    }
    const slash = path.lastIndexOf("/");
    const base = path.slice(0, slash);
    const name = path.slice(slash + 1);
    let asset;
    if (base === legacyBase) asset = upgraded ? assets[name] : legacy[name];
    if (upgraded && base === currentBase) asset = assets[name];
    if (asset) {
      response.writeHead(200, {"Content-Type": "text/javascript", "Cache-Control": "public, max-age=3600"});
      response.end(asset);
      return;
    }
    response.writeHead(404).end();
  });
  let browser;
  try {
    await once(server.listen(0, "127.0.0.1"), "listening");
    const origin = `http://127.0.0.1:${server.address().port}`;
    browser = await chromium.launch({executablePath: process.env.HEATING_CHROMIUM_BINARY});
    const page = await browser.newPage();
    page.setDefaultTimeout(7500);
    const errors = [];
    page.on("pageerror", error => errors.push(error.message));

    await page.goto(`${origin}/before`);
    assert.equal(await page.evaluate(tag => customElements.get(tag).cachedLegacy, tag), true);
    assert.equal(requests.filter(path => path === `${legacyBase}/${cardName}`).length, 1);
    assert.equal(requests.filter(path => path === `${legacyBase}/${planningName}`).length, 1);

    // The origin now serves current aliases. Ordinary navigation must still see the fresh cached modules.
    upgraded = true;
    await page.goto(`${origin}/cache-check`);
    assert.equal(await page.evaluate(tag => customElements.get(tag).cachedLegacy, tag), true);
    assert.equal(requests.filter(path => path === `${legacyBase}/${cardName}`).length, 1);
    assert.equal(requests.filter(path => path === `${legacyBase}/${planningName}`).length, 1);

    await page.addInitScript(() => {
      window.definitions = [];
      const define = customElements.define.bind(customElements);
      customElements.define = (name, constructor, options) => {
        window.definitions.push({name, source: new Error().stack});
        return define(name, constructor, options);
      };
    });
    await page.goto(`${origin}/after`);
    await page.evaluate(tag => {
      const card = document.createElement(tag);
      card.setConfig({type: `custom:${tag}`});
      card.hass = {
        locale: {language: "en"},
        config: {time_zone: "UTC"},
        async callWS({type}) {
          if (type !== "thermotwin/room_forecast") throw new Error(type);
          const current = Object.fromEntries(Array.from({length: 5}, (_, index) => {
            const name = `Synthetic zone ${index + 1}`;
            return [`zone_${index + 1}`, {name, measurement_key: `key-${index + 1}`, provisional: index >= 2}];
          }));
          return {configured: true, profile: {schema_version: 2}, current, rows: []};
        },
      };
      const panel = document.createElement("thermotwin-panel");
      document.body.append(card, panel);
      panel.hass = {
        locale: {language: "en"}, config: {time_zone: "UTC"},
        async callWS({type}) {
          if (type === "thermotwin/get") return {
            config: {schema_version: 2, timezone: "UTC", rooms: [], programs: [], circuits: [], zones: [], overrides: []},
            revision: 1, can_admin: true, can_control: false, automatic: false,
            snapshot: {time: "2026-01-05T05:30:00Z", rooms: [], circuits: []},
          };
          if (type === "thermotwin/planning") return {
            settings_revision: 1,
            settings: {enabled: false, horizon_h: 24, budget_s: 5},
            assistance: {air: {}, energy: {savings: {}, pump: {}}, ventilation_forecast: {episode_count: 0},
              recommendations: [], settings: {anticipation: {}, air: {}, energy: {}}},
          };
          throw new Error(type);
        },
      };
    }, tag);

    const card = page.locator(tag);
    await card.getByRole("heading", {name: "Synthetic zone 5", exact: true}).waitFor();
    assert.equal(await card.count(), 1);
    assert.equal(await card.locator(".zone").count(), 5);
    assert.equal(await card.getByText("Provisional", {exact: true}).count(), 3);
    await page.getByRole("button", {name: "Heat planning", exact: true}).click();
    await page.getByRole("button", {name: "Load active configuration", exact: true}).waitFor();

    const {definitions, registeredCards, scripts} = await page.evaluate(tag => ({
      definitions: window.definitions,
      registeredCards: window.customCards.filter(card => card.type === tag).length,
      scripts: performance.getEntriesByType("resource")
        .map(entry => new URL(entry.name).pathname).filter(path => path.endsWith(".js")).sort(),
    }), tag);
    assert.equal(registeredCards, 1);
    for (const [name, asset] of [[tag, cardName], ["thermotwin-panel", panelName]]) {
      const registrations = definitions.filter(entry => entry.name === name);
      assert.equal(registrations.length, 1);
      assert.ok(registrations[0].source.includes(`${origin}${currentBase}/${asset}:`), registrations[0].source);
    }
    assert.deepEqual(scripts, Object.keys(assets).map(name => `${currentBase}/${name}`).sort());
    assert.deepEqual(errors, []);
  } finally {
    await browser?.close();
    if (server.listening) await new Promise(resolve => server.close(resolve));
  }
});

test("OBSERVE v2 separates sensor identities and shows issued forecasts, measured errors and airing estimates", async () => {
  const ventilation = {status: "expected", ppm: 1150, threshold_at: "2026-10-25T01:15:00Z",
    probability: 0.4, duration_min: 7, drop_ppm: 380, drop_k: 0.6, recovery_k: 0.3,
    loss_wh: 130, expected_wh: 52, low_wh: 12, high_wh: 82, source: "pooled"};
  const study = {zone: "study", name: "Study", measurement_key: "study-new", revision: "synthetic",
    target_start: "2026-10-25T01:00:00Z", target_end: "2026-10-25T02:00:00Z"};
  const report = {
    configured: true,
    profile: {schema_version: 2},
    storage: {recorder_signals: 8, journal_signals: 2},
    current: {
      study: {name: "Study", measurement_key: "study-new", mode: "heating", indoor: 20.8, ppm: 950,
        outside_source: "primary", quality: ["recorder_raw"],
        gaps: [{entity_id: "sensor.study", start: "2026-10-24T20:00:00Z", reason: "explicit_outage"}],
        ventilation: {1: ventilation, 3: {status: "below"}}},
      hall: {name: "Hall", measurement_key: null, provisional: true, mode: "unknown", indoor: null,
        ppm: null, outside_source: "fallback", quality: ["no_co2", "missing_required"]},
    },
    rows: [
      {...study, horizon: 1, predicted: 20.54, quality: ["reduced"], issued_at: "2026-10-25T01:00:05Z",
        comparison: null, persistence: 20.35, quiet: 20.21, ventilation, actual: null, actual_opened: null,
        settled: false},
      {...study, horizon: 1, predicted: 20.1, issued_at: "2026-10-25T00:00:04Z",
        target_start: "2026-10-25T00:00:00Z", target_end: "2026-10-25T01:00:00Z",
        persistence: 20.05, ventilation, actual: 20.4, settled: true},
      {...study, horizon: 3, predicted: 20.6, quality: ["recorder_mean", "recorder_held"], issued_at: "2026-10-24T23:00:03Z", comparison: 20.7,
        ventilation, actual: 20.45, actual_opened: true, settled: true},
      {...study, horizon: 1, measurement_key: "study-old", predicted: 22.42,
        issued_at: "2026-10-25T01:00:06Z", comparison: 22.2, actual: 22.45, settled: true},
      {zone: "legacy", name: "Legacy room", measurement_key: "legacy", target_start: study.target_start,
        target_end: study.target_end, horizon: 1, predicted: 21, issued_at: study.target_start,
        actual: 21.3, actual_opened: null, settled: true},
    ],
  };
  await withPanel({language: "en", admin: true, forecastResult: report}, async page => {
    const card = page.locator("thermotwin-room-forecast");
    await card.getByText("Measurement signals · HA Recorder 8 · ThermoTwin journal 2", {exact: true}).click();
    await card.getByText(/buffers new live readings in memory/).waitFor();
    const studyZone = card.locator(".zone").filter({has: page.getByRole("heading", {name: "Study", exact: true})});
    const hallZone = card.locator(".zone").filter({has: page.getByRole("heading", {name: "Hall", exact: true})});
    await studyZone.getByText("20.54 °C", {exact: true}).waitFor();
    await hallZone.getByText("CO₂ reading unavailable", {exact: true}).waitFor();
    await hallZone.getByText("Provisional", {exact: true}).waitFor();
    assert.equal(await studyZone.getByText("22.42 °C", {exact: true}).count(), 0);
    const one = studyZone.locator(".forecast").filter({has: page.getByRole("heading", {name: "1 h forecast", exact: true})});
    const three = studyZone.locator(".forecast").filter({has: page.getByRole("heading", {name: "3 h forecast", exact: true})});
    await studyZone.getByText("Measurement history from Recorder", {exact: true}).waitFor();
    await studyZone.getByText("Gaps in measurement history", {exact: true}).click();
    assert.match(await studyZone.getByText(/sensor\.study · /).textContent(), /Sensor unavailable/);
    assert.equal(await hallZone.getByText(/sensor\.study/).count(), 0);
    await one.getByText("Reduced forecast · temperature held constant", {exact: true}).waitFor();
    await three.getByText("Estimate using Recorder hourly means", {exact: true}).waitFor();
    await one.locator(":scope > dl").getByText("Pending", {exact: true}).waitFor();
    await one.getByText("20.40 °C", {exact: true}).waitFor();
    await one.getByText("0.30 K", {exact: true}).waitFor();
    await three.getByText("20.45 °C", {exact: true}).waitFor();
    await three.getByText("0.15 K", {exact: true}).waitFor();
    const issued = one.locator('time[datetime="2026-10-25T01:00:05Z"]');
    assert.match(await issued.textContent(), /02:00:05 GMT\+1/);
    const previousHour = one.locator('time[datetime="2026-10-25T00:00:04Z"]');
    assert.match(await previousHour.textContent(), /02:00:04 GMT\+2/);
    await one.getByText("Reference forecasts", {exact: true}).click();
    await three.getByText("Estimate using a held Recorder temperature", {exact: true}).waitFor();
    await one.getByText("Last reading", {exact: true}).waitFor();
    await one.getByText("Quiet conditions forecast", {exact: true}).waitFor();
    assert.equal(await one.getByText("Earlier model", {exact: true}).count(), 0);
    await three.getByText("Reference forecasts", {exact: true}).click();
    await three.getByText("20.70 °C", {exact: true}).waitFor();
    await three.getByText("Airing estimate at issue", {exact: true}).click();
    await three.getByText("Confirmed", {exact: true}).waitFor();
    const airing = studyZone.locator(".airing").filter({hasText: "In 1 h · CO₂ threshold expected"});
    await airing.locator("summary").click();
    await airing.getByText("52 Wh", {exact: true}).waitFor();
    await airing.getByText("12 Wh – 82 Wh", {exact: true}).waitFor();
    await airing.getByText("40%", {exact: true}).waitFor();
    await studyZone.getByText("Forecast history", {exact: true}).click();
    await studyZone.getByText("1 h forecast · 20.10 °C", {exact: true}).waitFor();
    await card.getByText("Earlier forecasts", {exact: true}).click();
    await card.getByRole("heading", {name: "Legacy room", exact: true}).waitFor();
    assert.equal(await studyZone.evaluate(zone => zone.scrollWidth <= zone.clientWidth), true);

    await card.getByText("Local model profile (JSON)", {exact: true}).click();
    const profile = card.getByRole("textbox", {name: "Local model profile (JSON)"});
    assert.deepEqual(JSON.parse(await profile.inputValue()), {schema_version: 2});
    await profile.fill(JSON.stringify({schema_version: 2, test_only: true}));
    await card.getByRole("button", {name: "Save profile"}).click();
    await card.getByText("Profile saved.", {exact: true}).waitFor();
    assert.deepEqual(await page.evaluate(() => window.calls.find(call => call.profile)?.profile),
      {schema_version: 2, test_only: true});
  });
});

test("OBSERVE signal bindings offer CO₂ and power with their units", async () => {
  await withPanel({language: "de", admin: true, forecastResult: {
    configured: false, profile: null, rows: [], storage: {recorder_signals: 3, journal_signals: 0},
  }}, async page => {
    await page.getByText("Messsignale · HA Recorder 3 · ThermoTwin-Journal 0", {exact: true}).waitFor();
    await page.getByRole("heading", {name: "Signalbindungen"}).waitFor();
    const signal = page.getByLabel("Signalart");
    const entity = page.getByLabel("HA-Entität");
    for (const [label, entityId] of [["CO₂-Konzentration (ppm)", "sensor.synthetic_co2"],
      ["Leistung (W)", "sensor.synthetic_power"]]) {
      await signal.selectOption({label});
      await entity.fill(entityId);
      await page.getByRole("button", {name: "Bindung speichern"}).click();
    }
    const writes = await page.evaluate(() => window.calls.filter(call => call.type === "thermotwin/observe_bind"));
    assert.deepEqual(writes.map(call => [call.binding.kind, call.binding.entity_id]),
      [["co2", "sensor.synthetic_co2"], ["power", "sensor.synthetic_power"]]);
  });
});
