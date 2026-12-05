import assert from "node:assert/strict";
import {readFile} from "node:fs/promises";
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
    await page.evaluate(async ({language, admin, control}) => {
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
        locale: {language},
        async callWS(message) {
          window.calls.push(structuredClone(message));
          if (message.type === "thermotwin/observe") {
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
  } finally {
    await browser.close();
  }
});
