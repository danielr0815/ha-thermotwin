import {browserSuite} from "../scripts/test_selection/browser.mjs";
import assert from "node:assert/strict";
import {once} from "node:events";
import {readFile} from "node:fs/promises";
import {createServer} from "node:http";
import {after, before, test} from "node:test";

const {chromium} = await import(process.env.HEATING_PLAYWRIGHT_MODULE ?? "playwright");
const browser = browserSuite(chromium, before, after);

const script = await readFile(new URL(
  "../custom_components/thermotwin/frontend/heating-panel.js", import.meta.url,
));
const installationDialog = await readFile(new URL(
  "../custom_components/thermotwin/frontend/installation-dialog.js", import.meta.url,
));
const forecastCard = await readFile(new URL(
  "../custom_components/thermotwin/frontend/room-forecast-card.js", import.meta.url,
));
const html = `<!doctype html><meta name="viewport" content="width=device-width">
  <title>Heating panel test</title><script type="module" src="/heating-panel.js"></script>`;

// Isolate disclosure actions from the panel's independent two-second status poll.
async function startInteractionTrace(page) {
  return page.evaluate(() => {
    clearInterval(document.querySelector("thermotwin-panel").poll);
    return window.calls;
  });
}

async function withPanel(mode, scenario) {
  const context = await browser().newContext({viewport: {width: 425, height: 900}});
  try {
    const page = await context.newPage();
    page.setDefaultTimeout(7500);
    await page.route("https://heating.test/**", route => {
      const path = new URL(route.request().url()).pathname;
      const asset = path === "/installation-dialog.js" ? installationDialog : path === "/heating-panel.js" ? script : path === "/room-forecast-card.js" ? forecastCard : null;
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
              bindings: forecastResult?.bindings ?? [], quality: forecastResult?.quality ?? {}, meters: {readings: [], intervals: []},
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
    await context.close();
  }
}

async function withComfort(scenario, language = "de") {
  await withPanel({language, admin: true, forecastResult: {configured: false, rows: []}}, async page => {
    await startInteractionTrace(page);
    await page.evaluate(() => {
      const panel = document.querySelector("thermotwin-panel");
      const original = panel._hass.callWS;
      const defaults = {minimum_offset_k: 1, maximum_offset_k: 2};
      const points = [["morning", "06:00", 21], ["day", "09:00", 19], ["evening", "16:00", 22],
        ["night", "22:00", 18]].map(([id, local_time, nominal_c]) =>
        ({id, local_time, nominal_c, weekdays: [1, 2, 3, 4, 5], ...defaults, grace_minutes: 20}));
      const presets = [{id: "party", name: "Party", ...defaults, nominal_c: 22, mode: "absolute",
        delta_k: 1, duration_minutes: 120, end_time: null}];
      window.comfort = {
        revision: 3, timezone: "Europe/Berlin", now: "2026-01-05T05:30:00Z",
        zones: {dining: {name: "Esszimmer", active: null, requires_baseline: true,
          effective: {minimum_c: 20, nominal_c: 21, maximum_c: 23},
          switches: {party: "switch.thermotwin_dining_party"}}, hall: {name: "Flur", active: null, switches: {}, effective: null}},
        config: {defaults, zones: {dining: {points, presets}, hall: {points: [], presets: []}}},
      };
      panel._hass.states = {"switch.thermotwin_dining_party": {state: "off"}};
      panel._hass.callWS = async message => {
        if (message.type !== "thermotwin/comfort") return original(message);
        window.calls.push(structuredClone(message));
        const {action, payload, revision} = message;
        const state = window.comfort;
        if (action !== "get") {
          if (revision !== state.revision) throw new Error("Revision conflict");
          state.revision++;
        }
        if (action === "save") {
          state.config = structuredClone(payload);
          for (const [id, zone] of Object.entries(state.config.zones)) {
            state.zones[id].switches = Object.fromEntries(zone.presets.map(preset =>
              [preset.id, `switch.thermotwin_${id}_${preset.id}`]));
          }
        }
        if (action === "start" || action === "override") {
          const preset = state.config.zones[payload.zone].presets.find(p => p.id === payload.preset);
          state.zones[payload.zone].active = {name: preset?.name ?? "Manuell", source: "manual",
            end: payload.end ?? "2026-01-05T07:30:00Z", preset: payload.preset ?? null};
        }
        if (action === "stop") state.zones[payload.zone].active = null;
        const reply = structuredClone(state);
        if (action === "save" && window.deferSwitch) {
          reply.zones.dining.switches[reply.config.zones.dining.presets.at(-1).id] = null;
        }
        return reply;
      };
    });
    const trace = () => page.evaluate(() => window.calls.filter(c => c.type === "thermotwin/comfort"));
    assert.deepEqual(await trace(), []);
    await page.getByRole("button", {name: language === "de" ? "Zonenprogramme" : "Zone schedules"}).click();
    const dialog = page.getByRole("dialog");
    await dialog.getByText(/SHADOW-Vorschau|SHADOW preview/).waitFor();
    await dialog.getByText(/kurze Zeitabschnitte.*geschätzt|short intervals.*interpolated/).waitFor();
    assert.deepEqual(await trace(), [{type: "thermotwin/comfort", action: "get", payload: {}}]);
    await scenario(page, dialog, trace);
  });
}

async function captureComfort(page, dialog, name) {
  assert.ok(await dialog.evaluate(el => [el, ...el.querySelectorAll(".comfort-body, .comfort-foot, .comfort-days")]
    .every(node => node.scrollWidth <= node.clientWidth)), name);
  if (process.env.THERMOTWIN_COMFORT_SHOTS) {
    await page.screenshot({path: `${process.env.THERMOTWIN_COMFORT_SHOTS}/${name}.png`, animations: "disabled"});
  }
}

test("OBSERVE comfort schedule edits absolute limits, moves boundaries, repeats points and copies defaults", async () => {
  await withComfort(async (page, dialog, trace) => {
    await page.setViewportSize({width: 1100, height: 900});
    await captureComfort(page, dialog, "week-desktop");
    const number = name => dialog.getByLabel(name, {exact: true});
    const min = number("Min. (°C)"), nominal = number("Nominal (°C)"), max = number("Max. (°C)");
    const warning = dialog.locator(".comfort-conflict");
    assert.match(await warning.textContent(), /22:00.*Maximum liegt unter/);
    await max.fill("21");
    await min.fill("20.5");
    assert.match(await warning.textContent(), /06:00.*Minimum liegt über/);
    await min.fill("19.5");
    await max.fill("23.5");
    await nominal.fill("22");
    assert.equal(await min.inputValue(), "20.5");
    assert.equal(await max.inputValue(), "24.5");
    const handles = dialog.getByRole("slider");
    const track = await dialog.locator(".comfort-track").boundingBox();
    const handle = await handles.first().boundingBox();
    await page.mouse.move(handle.x + handle.width / 2, handle.y + handle.height / 2);
    await page.mouse.down();
    await page.mouse.move(track.x + track.width * 7 / 24, handle.y + handle.height / 2, {steps: 3});
    await page.mouse.up();
    assert.equal(await number("Startzeit").inputValue(), "07:00");
    await handles.first().press("ArrowRight");
    assert.equal(await number("Startzeit").inputValue(), "07:05");
    await number("Startzeit").fill("07:15");
    await number("Nächste Startzeit").fill("09:10");
    await dialog.getByRole("group", {name: "Wiederholen am"}).getByRole("button", {name: "Sa"}).click();
    await dialog.getByText("Vorgaben für neue Schaltpunkte").click();
    await number("Abstand nach unten (K)").fill("0.5");
    await number("Abstand nach oben (K)").fill("1.2");
    await dialog.getByRole("button", {name: "Schaltpunkt hinzufügen"}).click();
    assert.equal(await min.inputValue(), "21.5");
    assert.equal(await max.inputValue(), "23.2");
    const beforeInvalid = await trace();
    await max.fill("");
    await max.pressSequentially("1e");
    assert.ok(await max.evaluate(input => input.validity.badInput));
    await dialog.getByRole("button", {name: "Speichern", exact: true}).click();
    await dialog.getByText(/Prüfe Min/).waitFor();
    assert.deepEqual(await trace(), beforeInvalid);
    await max.fill("23");
    await max.fill("");
    await nominal.fill("21");
    assert.equal(await max.inputValue(), "");
    await dialog.getByRole("button", {name: "Speichern", exact: true}).click();
    const saved = (await trace()).at(-1);
    assert.equal(saved.revision, 3);
    assert.equal(saved.action, "save");
    assert.deepEqual(saved.payload.defaults, {minimum_offset_k: 0.5, maximum_offset_k: 1.2});
    const points = saved.payload.zones.dining.points;
    assert.equal(points.length, 5);
    assert.equal(points.at(-1).maximum_offset_k, null);
    assert.deepEqual(points[0], {id: "morning", local_time: "07:15", weekdays: [1, 2, 3, 4, 5, 6],
      nominal_c: 22, minimum_offset_k: 1.5, maximum_offset_k: 2.5, grace_minutes: 20});
    assert.equal(points[1].minimum_offset_k, 1);
    assert.equal(points[1].local_time, "09:10");
    assert.equal(points[1].maximum_offset_k, 2);
    await dialog.getByRole("button", {name: "Schaltpunkt entfernen"}).click();
    await dialog.getByRole("button", {name: "Speichern", exact: true}).click();
    assert.equal((await trace()).at(-1).payload.zones.dining.points.length, 4);
    await number("Komfortzone").selectOption("hall");
    await dialog.getByText(/Noch kein Wochenplan/).waitFor();
    await dialog.getByRole("button", {name: "Manuell", exact: true}).click();
    await dialog.getByText(/Lege zuerst im Wochenplan/).waitFor();
    await dialog.getByRole("button", {name: "Wochenplan", exact: true}).click();
    await dialog.getByRole("button", {name: "Schaltpunkt hinzufügen"}).click();
    await number("Startzeit").fill("00:00");
    await dialog.getByRole("button", {name: "Speichern", exact: true}).click();
    assert.equal((await trace()).at(-1).payload.zones.hall.points[0].local_time, "00:00");
  });
});

test("OBSERVE comfort presets use their own switch, validate delta, start, stop and preserve unsaved edits", async () => {
  await withComfort(async (page, dialog, trace) => {
    await page.setViewportSize({width: 320, height: 800});
    await captureComfort(page, dialog, "week-mobile");
    const button = name => dialog.getByRole("button", {name, exact: true});
    await button("Programme").click();
    await dialog.getByText("switch.thermotwin_dining_party", {exact: true}).waitFor();
    await captureComfort(page, dialog, "preset-mobile");
    await button("Programm hinzufügen").click();
    await dialog.getByLabel("Programmname").fill("Abend");
    await dialog.getByLabel("Temperatur", {exact: true}).selectOption("delta");
    await dialog.getByLabel("Verschiebung (K)").fill("20");
    await dialog.getByLabel("Laufzeit").selectOption("clock");
    await dialog.getByLabel("Enduhrzeit", {exact: true}).fill("01:30");
    await button("Speichern").click();
    await dialog.getByText(/gesamte Wochenprogramm/).waitFor();
    assert.equal((await trace()).length, 1);
    await dialog.getByLabel("Verschiebung (K)").fill("-1.5");
    await page.evaluate(() => { window.deferSwitch = true; });
    await button("Speichern").click();
    const preset = (await trace()).at(-1).payload.zones.dining.presets.at(-1);
    assert.match(preset.id, /^preset_[a-f0-9]{24}$/);
    assert.deepEqual(preset, {id: preset.id, name: "Abend", mode: "delta", nominal_c: 20,
      minimum_offset_k: 1, maximum_offset_k: 2, delta_k: -1.5, duration_minutes: null, end_time: "01:30"});
    await dialog.getByText("switch.thermotwin_dining_" + preset.id).waitFor();
    await page.evaluate(() => { window.deferSwitch = false; });
    await button("Programm starten").click();
    assert.deepEqual((await trace()).at(-1), {type: "thermotwin/comfort", action: "start", revision: 4,
      payload: {zone: "dining", preset: preset.id}});
    await button("Wochenplan").click();
    const nominal = dialog.getByLabel("Nominal (°C)");
    await nominal.fill("21.5");
    await button("Beenden").click();
    assert.equal(await nominal.inputValue(), "21.5");
    assert.deepEqual((await trace()).at(-1).payload, {zone: "dining"});
    await page.evaluate(() => {
      const panel = document.querySelector("thermotwin-panel");
      window.comfort.zones.dining.active = {name: "Party", source: "signal", end: "2026-01-05T07:30:00Z", preset: "party"};
      window.comfort.revision++;
      panel.hass = {...panel._hass, states: {"switch.thermotwin_dining_party": {state: "on"}}};
    });
    await dialog.getByText("Party", {exact: true}).waitFor();
    assert.equal(await nominal.inputValue(), "21.5");
    await button("Speichern").click();
    assert.equal((await trace()).at(-1).revision, 7);
    await button("Programme").click();
    await button("Programm entfernen").click();
    await button("Speichern").click();
    assert.equal((await trace()).at(-1).payload.zones.dining.presets.length, 1);
    await button("Schließen").click();
    assert.equal(await dialog.count(), 0);
    assert.deepEqual(await page.evaluate(() => [...new Set(window.calls.map(c => c.type))].sort()),
      ["thermotwin/comfort", "thermotwin/get", "thermotwin/observe", "thermotwin/room_forecast"]);
  });
});

test("OBSERVE comfort manual end uses the HA zone, rejects DST gaps and conflicts keep the draft", async () => {
  await withComfort(async (page, dialog, trace) => {
    await page.setViewportSize({width: 390, height: 844});
    await page.locator("thermotwin-panel").evaluate(panel => {
      panel.style.cssText = "--primary-text-color:#eee;--secondary-text-color:#bbb;--primary-color:#16c6ef;" +
        "--text-primary-color:#121212;--card-background-color:#202020;--divider-color:#505050; color-scheme:dark";
    });
    await captureComfort(page, dialog, "week-dark");
    await dialog.getByRole("button", {name: "Manual", exact: true}).click();
    const until = dialog.getByLabel("End in local time");
    const apply = dialog.getByRole("button", {name: "Apply until then"});
    await captureComfort(page, dialog, "manual-dark");
    for (const time of ["2026-01-05T05:30", "2026-03-29T02:30", "2026-10-25T02:30"]) {
      await until.fill(time);
      await apply.click();
      await dialog.getByText(/unambiguous future/).waitFor();
    }
    assert.equal((await trace()).length, 1);
    await until.fill("2026-06-10T18:30");
    await dialog.getByLabel("Nominal (°C)").fill("20");
    await apply.click();
    assert.deepEqual((await trace()).at(-1), {type: "thermotwin/comfort", action: "override", revision: 3,
      payload: {zone: "dining", end: "2026-06-10T18:30:00+02:00", nominal_c: 20, minimum_offset_k: 1, maximum_offset_k: 2}});
    await dialog.getByRole("button", {name: "Weekly plan"}).click();
    const nominal = dialog.getByLabel("Nominal (°C)");
    await nominal.fill("22.5");
    await page.evaluate(() => { window.comfort.revision++; });
    await dialog.getByRole("button", {name: "Save", exact: true}).click();
    await dialog.getByText("Revision conflict").waitFor();
    assert.equal(await nominal.inputValue(), "22.5");
    page.once("dialog", async alert => alert.dismiss());
    await page.keyboard.press("Escape");
    assert.equal(await nominal.inputValue(), "22.5");
    page.once("dialog", async alert => alert.accept());
    await page.keyboard.press("Escape");
    assert.equal(await dialog.count(), 0);
  }, "en");
});

test("OBSERVE comfort access is hidden from non-admins", async () => {
  await withPanel({language: "de", admin: false, forecastResult: {configured: false, rows: []}}, async page => {
    assert.equal(await page.getByRole("button", {name: "Zonenprogramme"}).count(), 0);
    assert.equal(await page.getByRole("button", {name: "Anlage einrichten"}).count(), 0);
    assert.equal(await page.evaluate(() => window.calls.some(c => c.type === "thermotwin/comfort")), false);
  });
});

test("OBSERVE comfort refreshes at expiry without replacing the open draft", async () => {
  await withComfort(async (page, dialog, trace) => {
    await page.clock.install();
    const nominal = dialog.getByLabel("Nominal (°C)");
    await nominal.fill("23.5");
    await page.evaluate(() => {
      const panel = document.querySelector("thermotwin-panel");
      window.comfort.zones.dining.active = {name: "Party", source: "signal", end: "2026-01-05T05:30:05Z", preset: "party"};
      window.comfort.revision++;
      panel.hass = {...panel._hass, states: {"switch.thermotwin_dining_party": {state: "on"}}};
    });
    const running = dialog.getByText("Party", {exact: true});
    await running.waitFor();
    await page.evaluate(() => {
      window.comfort.zones.dining.active = null;
      window.comfort.revision++;
      window.comfort.now = "2026-01-05T05:30:06Z";
    });
    await page.clock.fastForward(6000);
    await running.waitFor({state: "hidden"});
    assert.equal(await nominal.inputValue(), "23.5");
    const beforeMinute = (await trace()).length;
    await page.evaluate(() => {
      window.comfort.now = "2026-01-05T05:31:00Z";
      window.comfort.zones.dining.effective = {minimum_c: 17, nominal_c: 18, maximum_c: 20};
    });
    await page.clock.fastForward(52000);
    assert.equal((await trace()).length, beforeMinute);
    await page.clock.fastForward(2500);
    await dialog.getByText("Jetzt · 17 / 18 / 20 °C").waitFor();
    assert.equal((await trace()).length, beforeMinute + 1);
    assert.equal(await nominal.inputValue(), "23.5");
    const hidden = value => page.evaluate(hidden => {
      Object.defineProperty(document, "hidden", {configurable: true, value: hidden});
      document.dispatchEvent(new Event("visibilitychange"));
    }, value);
    await hidden(true);
    await page.evaluate(() => {
      window.comfort.now = "2026-01-05T05:33:00Z";
      window.comfort.zones.dining.effective = {minimum_c: 18, nominal_c: 19, maximum_c: 21};
      const panel = document.querySelector("thermotwin-panel");
      panel.hass = {...panel._hass, states: {"switch.thermotwin_dining_party": {state: "off"}}};
    });
    await page.clock.fastForward(120000);
    assert.equal((await trace()).length, beforeMinute + 1);
    await hidden(false);
    await dialog.getByText("Jetzt · 18 / 19 / 21 °C").waitFor();
    assert.equal(await nominal.inputValue(), "23.5");
    await dialog.getByRole("button", {name: "Speichern", exact: true}).click();
    assert.equal((await trace()).at(-1).revision, 5);
    await dialog.getByRole("button", {name: "Schließen"}).click();
    const afterClose = (await trace()).length;
    await hidden(true);
    await hidden(false);
    await page.clock.fastForward(120000);
    assert.equal((await trace()).length, afterClose);
  });
});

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
  const context = await browser().newContext();
  try {
    const page = await context.newPage();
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
    await context.close();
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
    "installation-dialog.js": installationDialog,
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
  const context = await browser().newContext();
  try {
    await once(server.listen(0, "127.0.0.1"), "listening");
    const origin = `http://127.0.0.1:${server.address().port}`;
    const page = await context.newPage();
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
    const picker = card.getByRole("combobox", {name: "Select zone", exact: true});
    await picker.waitFor();
    assert.equal(await card.count(), 1);
    assert.equal(await picker.locator("option").count(), 5);
    await picker.focus();
    await picker.press("End");
    await card.getByRole("heading", {name: "Synthetic zone 5", exact: true}).waitFor();
    let provisional = 0;
    for (let index = 1; index <= 5; index++) {
      const name = `Synthetic zone ${index}`;
      await picker.selectOption({label: name});
      assert.deepEqual(await card.locator(".zone h3").allTextContents(), [name]);
      provisional += await card.getByText("Provisional", {exact: true}).count();
    }
    assert.equal(provisional, 3);
    await card.evaluate(element => element.render());
    assert.deepEqual(await card.locator(".zone h3").allTextContents(), ["Synthetic zone 5"]);
    assert.equal(await picker.evaluate(element => element.getRootNode().activeElement === element), true);
    await card.evaluate(async element => {
      const read = element._hass.callWS;
      try {
        element._hass.callWS = async () => { throw new Error("Temporary disconnect"); };
        await element.refresh();
      } finally {
        element._hass.callWS = read;
      }
    });
    await card.getByText("Forecasts could not be loaded.", {exact: true}).waitFor();
    await card.evaluate(element => element.refresh());
    assert.deepEqual(await card.locator(".zone h3").allTextContents(), ["Synthetic zone 5"]);
    await page.setViewportSize({width: 320, height: 900});
    assert.ok(await card.locator(".zone").evaluate(element => element.scrollWidth <= element.clientWidth));
    if (process.env.THERMOTWIN_UI_REPORT) {
      await card.screenshot({path: process.env.THERMOTWIN_UI_REPORT + "/zone-picker.png"});
    }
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
    try {
      await context.close();
    } finally {
      if (server.listening) await new Promise(resolve => server.close(resolve));
    }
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
        indoor_source: {source: "backup", entity_id: "sensor.reserve", offset_k: -0.25, pairs: 36,
          disagreement_k: 0.41, uncertain: true, calibrated: true,
          response: {status: "comparison", candidate_c: 20.73, correction_k: -0.07, static_mae_k: 0.18, validation_mae_k: 0.11,
            params: {primary_tau_min: 2, backup_tau_min: 10, wall_tau_min: 45}}},
        outside_source: "primary", quality: ["recorder_raw", "indoor_backup", "indoor_uncertain", "indoor_backup_history"],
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
    await card.getByRole("combobox", {name: "Select zone"}).selectOption({label: "Hall"});
    await hallZone.getByText("CO₂ reading unavailable", {exact: true}).waitFor();
    await hallZone.getByText("Provisional", {exact: true}).waitFor();
    assert.equal(await hallZone.getByText(/sensor\.study/).count(), 0);
    assert.equal(await card.getByText("Earlier forecasts", {exact: true}).count(), 0);
    await card.getByRole("combobox", {name: "Select zone"}).selectOption({label: "Study"});
    await studyZone.getByText("20.54 °C", {exact: true}).waitFor();
    await studyZone.getByText("Backup sensor active · sensor.reserve · Room temperature uncertain").click();
    await studyZone.getByText("Offset (primary minus backup)").waitFor();
    await studyZone.getByText("Internal check passed · comparison only").waitFor();
    await studyZone.getByText("20.73 °C", {exact: true}).waitFor();
    await studyZone.getByText("2 / 10 / 45 min").waitFor();
    await studyZone.getByText("-0.07 K", {exact: true}).waitFor();
    await studyZone.getByText("-0.25 K", {exact: true}).waitFor();
    await studyZone.getByText("0.41 K", {exact: true}).waitFor();
    await studyZone.getByText("History includes backup sensor readings").waitFor();
    assert.equal(await studyZone.getByText("22.42 °C", {exact: true}).count(), 0);
    const one = studyZone.locator(".forecast").filter({has: page.getByRole("heading", {name: "1 h forecast", exact: true})});
    const three = studyZone.locator(".forecast").filter({has: page.getByRole("heading", {name: "3 h forecast", exact: true})});
    await studyZone.getByText("Measurement history from Recorder", {exact: true}).waitFor();
    await studyZone.getByText("Gaps in measurement history", {exact: true}).click();
    assert.match(await studyZone.getByText(/sensor\.study · /).textContent(), /Sensor unavailable/);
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
    assert.equal(await studyZone.evaluate(zone => zone.scrollWidth <= zone.clientWidth), true);
    await card.getByRole("combobox", {name: "Select zone"}).selectOption({label: "Legacy room"});
    await card.getByText("Earlier forecasts", {exact: true}).click();
    await card.getByRole("heading", {name: "Legacy room", exact: true}).waitFor();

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

test("OBSERVE temperature timeline supports zoom, exact readings and archived measurement checks", async () => {
  const asOf = "2026-01-05T06:00:00Z";
  const target = {zone: "study", name: "Study", measurement_key: "study-new",
    target_start: "2026-01-05T04:00:00Z", target_end: "2026-01-05T05:00:00Z",
    issued_at: "2026-01-05T03:02:11Z", actual: 20.25, settled: true, persistence: 20};
  const rows = [
    {...target, horizon: 1, predicted: 20.123, quality: ["reduced"]},
    {...target, horizon: 3, predicted: 20.4, actual: null},
    {...target, horizon: 6, predicted: 60, measurement_key: "study-old"},
    {...target, horizon: 24, predicted: 40, actual: null, settled: false,
      target_start: "2026-01-05T07:00:00Z", target_end: "2026-01-05T08:00:00Z"},
    {...target, horizon: 3, predicted: 20.3, actual: null, settled: false,
      target_start: "2026-01-05T05:00:00Z", target_end: asOf},
  ];
  const report = {configured: true, rows, current: {
    study: {name: "Study", measurement_key: "study-new", indoor: 20.28, timeline: {
      as_of: asOf, phase: "startup", method: "thermal",
      measured: [["2026-01-05T01:00:00Z", 19.875], ["2026-01-05T02:00:00Z", 19.875],
        ["2026-01-05T02:00:00Z", 19.95], ["2026-01-05T02:15:00Z", 19.95],
        ["2026-01-05T02:15:00Z", null], ["2026-01-05T03:00:00Z", 20.12], [asOf, 20.28]],
      forecast: [[asOf, 20.28], ["2026-01-05T07:00:00Z", 20.54], ["2026-01-05T09:00:00Z", 20.61],
        ["2026-01-06T06:00:00Z", 19.43]],
      events: [{start: "2026-01-05T05:30:00Z", end: "2026-01-05T07:00:00Z", kind: "heating"}],
    }},
    hall: {name: "Hall", timeline: {as_of: asOf, phase: "unknown", method: "reduced", measured: [],
      forecast: [[asOf, 18.42], ["2026-01-05T09:00:00Z", 18.42]]}},
  }};
  await withPanel({language: "en", admin: true, forecastResult: report}, async page => {
    await page.setViewportSize({width: 320, height: 900});
    const card = page.locator("thermotwin-room-forecast");
    const curve = card.getByRole("region", {name: "Temperature over time"});
    const selection = curve.locator(".curve-selected");
    const slider = curve.getByRole("slider", {name: "Select time"});
    const plot = curve.locator(".curve-plot");
    assert.equal(await curve.getByRole("button", {name: "Next 24 h"}).getAttribute("aria-pressed"), "true");
    assert.equal(await plot.locator(".curve-measure-line").count(), 2);
    const firstSegment = (await plot.locator(".curve-measure-line").first().getAttribute("d"))
      .split(" ").map(knot => knot.slice(1).split(",").map(Number));
    assert.equal(firstSegment.length, 4);
    assert.equal(firstSegment[1][0], firstSegment[2][0]);
    assert.notEqual(firstSegment[1][1], firstSegment[2][1]);
    assert.equal(firstSegment[3][0], 75);
    assert.equal(await plot.locator(".curve-archive-dot").count(), 3);
    assert.equal(await plot.locator(".curve-event-heating").count(), 1);
    await selection.getByText("Estimated temperature at this time", {exact: true}).waitFor();
    await selection.getByText("No measurement check is available for this timeline estimate.").waitFor();
    await curve.getByText(/Issued.*Heating start/).waitFor();
    await curve.getByText(/demand continues for 60 minutes, followed by residual heat/).waitFor();

    await slider.press("End");
    await selection.getByText("19.43 °C", {exact: true}).waitFor();
    await curve.getByRole("button", {name: "Next 3 h"}).click();
    assert.equal(await curve.getByRole("button", {name: "Next 3 h"}).getAttribute("aria-pressed"), "true");
    assert.equal(await plot.locator(".curve-measure-line").count(), 2);
    await slider.press("End");
    await selection.getByText("20.61 °C", {exact: true}).waitFor();
    await slider.press("Home");
    await selection.getByText("19.88 °C", {exact: true}).waitFor();
    await slider.press("ArrowRight");
    await selection.getByText("19.95 °C", {exact: true}).waitFor();
    await slider.press("ArrowRight");
    await selection.getByText("Missing measurement", {exact: true}).waitFor();

    const marker = await plot.locator(".curve-archive-dot").first().boundingBox();
    await page.mouse.click(marker.x + marker.width / 2, marker.y + marker.height / 2);
    await selection.getByText("Forecast hourly average", {exact: true}).first().waitFor();
    await selection.getByText("20.12 °C", {exact: true}).waitFor();
    await selection.getByText("20.25 °C", {exact: true}).waitFor();
    await selection.getByText("Checked", {exact: true}).waitFor();
    await selection.getByText("0.13 K", {exact: true}).waitFor();
    await selection.getByText("Measurement for comparison missing", {exact: true}).waitFor();
    await selection.getByText("Reduced forecast · temperature held constant", {exact: true}).waitFor();
    assert.match(await selection.locator('time[datetime="2026-01-05T03:02:11Z"]').first().textContent(), /04:02:11 GMT\+1/);
    await slider.press("ArrowRight");
    await selection.getByText("Measurement check pending", {exact: true}).waitFor();
    assert.equal(await curve.evaluate(element => element.scrollWidth <= element.clientWidth), true);

    await card.getByRole("combobox", {name: "Select zone"}).selectOption("hall");
    assert.equal(await plot.locator(".curve-archive-dot").count(), 0);
    await curve.getByText("No measurements in the displayed period.").waitFor();
    await curve.getByText(/held constant for up to 3 hours/).waitFor();
    await curve.getByText(/Issued.*Unknown/).waitFor();
    await slider.press("End");
    await selection.getByText("18.42 °C", {exact: true}).waitFor();

    const airing = {status: "expected", probability_1h: 0, probability_3h: 0.72,
      start: "2026-01-05T07:15:00Z", earliest: "2026-01-05T07:05:00Z", latest: "2026-01-05T07:40:00Z",
      duration_min: 12, zones: ["study", "hall"], lags_min: {hall: -2}, drop_k: 2.45, recovery_min: 58,
      assumed_recovery: true, recovering: true, supplementary: true, paired_events: 3,
      loss_wh: 250, expected_wh: 180, events: 47, source: "pooled",
      forecast: [[asOf, 20.28], ["2026-01-05T07:00:00Z", 20.54], ["2026-01-05T07:30:00Z", 18.09],
        ["2026-01-05T08:00:00Z", null], ["2026-01-05T09:00:00Z", 20.41], ["2026-01-06T06:00:00Z", 19.31]],
      windows: [{start: "2026-01-05T12:00:00Z", probability: 0.35}, {start: "2026-01-05T21:00:00Z", probability: null},
        {start: "2026-01-06T07:00:00Z", probability: 0.92}]};
    await card.evaluate((element, model) => {
      element.result.current.study.timeline.airing = model;
      element.result.current.hall.timeline.airing = {status: "unknown", forecast: null, windows: null};
      element.render();
    }, airing);
    await curve.getByText("Airing status unknown", {exact: true}).waitFor();
    assert.equal(await curve.locator(".curve-toggle, .curve-air").count(), 0);
    await card.getByRole("combobox", {name: "Select zone"}).selectOption("study");
    const closed = curve.getByRole("button", {name: "Window stays closed"});
    const alternate = curve.getByRole("button", {name: "With airing"});
    assert.equal(await closed.getAttribute("aria-pressed"), "true");
    assert.equal(await alternate.getAttribute("aria-pressed"), "true");
    assert.equal(await plot.locator(".curve-scenario-line").count(), 1);
    assert.equal(await plot.locator(".curve-scenario-dot").count(), 1);
    assert.equal(await plot.locator(".curve-archive-dot").count(), 3);
    await slider.press("End");
    assert.deepEqual(await selection.locator("dd").allTextContents(), ["20.61 °C", "20.41 °C"]);
    assert.match(await slider.getAttribute("aria-valuetext"), /Window stays closed 20.61 °C.*With airing 20.41 °C/);
    await slider.press("ArrowLeft");
    assert.deepEqual(await selection.locator("dd").allTextContents(), ["18.09 °C"]);
    const scenario = curve.locator(".curve-air");
    await scenario.locator("summary").press("Enter");
    const facts = await scenario.locator("dd").allTextContents();
    assert.deepEqual(facts.slice(0, 2), ["0%", "72%"]);
    assert.match(await scenario.locator("time").first().textContent(), /08:15:00 GMT\+1/);
    assert.deepEqual(facts.slice(5),
      ["Study, Hall", "Hall -2 min", "12 min", "2.45 K", "58 min", "250 Wh", "180 Wh", "47", "3", "Measurements pooled across zones"]);
    await scenario.getByText("Missing parameters use later completed airing events.").waitFor();
    await scenario.getByText("Recovery time is based on a model assumption.").waitFor();
    await curve.getByText("Recovering after airing", {exact: true}).waitFor();
    assert.deepEqual(await scenario.locator("li strong").allTextContents(), ["35%"]);
    await closed.press("Space");
    assert.equal(await closed.getAttribute("aria-pressed"), "false");
    assert.equal(await closed.evaluate(node => node.matches(":focus")), true);
    assert.equal(await plot.locator(".curve-future-line").count(), 0);
    await slider.press("End");
    assert.deepEqual(await selection.locator("dd").allTextContents(), ["20.41 °C"]);
    await alternate.press("Enter");
    assert.equal(await plot.locator(".curve-scenario-line, .curve-future-line").count(), 0);
    assert.equal(await plot.locator(".curve-measure-line").count(), 2);
    await closed.press("Enter");
    await curve.getByRole("button", {name: "Next 24 h"}).click();
    await slider.press("End");
    assert.deepEqual(await selection.locator("dd").allTextContents(), ["19.43 °C"]);
    assert.equal(await scenario.evaluate(node => node.open), true);
    await alternate.press("Enter");
    assert.deepEqual(await selection.locator("dd").allTextContents(), ["19.43 °C", "19.31 °C"]);
    assert.equal(await curve.evaluate(node => node.scrollWidth <= node.clientWidth), true);

    await card.evaluate(element => {
      const {timeline} = element.result.current.study;
      timeline.airing = {status: "open", duration_min: 4, loss_wh: 39, expected_wh: 39, events: 0,
        start: timeline.as_of, probability_1h: 1, probability_3h: 1,
        forecast: timeline.airing.forecast, recovery_min: null, windows: null, zones: null, source: null};
      element.hass = {...element._hass, locale: {language: "de"}, themes: {darkMode: true}};
    });
    const german = card.getByRole("region", {name: "Temperaturverlauf"});
    await german.getByRole("button", {name: "Bei sofortigem Schließen"}).waitFor();
    await german.getByRole("button", {name: "Bei weiterem Lüften"}).waitFor();
    const remaining = german.locator(".curve-air");
    await remaining.getByText("Geschätzte Restdauer", {exact: true}).waitFor();
    await remaining.getByText("Zusatzenergie ab jetzt", {exact: true}).waitFor();
    assert.deepEqual(await remaining.locator("dd").allTextContents(), ["4 min", "39 Wh", "0", "Unbekannt"]);
    assert.equal(await german.evaluate(node => node.scrollWidth <= node.clientWidth), true);
    await card.evaluate(element => {
      element.result.current.study.timeline.airing.forecast = null;
      element.render();
    });
    await german.getByText("Keine Temperaturkurve für das Lüftungsszenario verfügbar.").waitFor();
    assert.equal(await german.locator(".curve-scenario-line, .curve-scenario-dot").count(), 0);
    assert.equal(await german.locator(".curve-future-line").count(), 1);
  });
});

test("OBSERVE distinguishes overlapping archive issues by age and explains the physical estimate", async () => {
  const asOf = "2026-01-05T06:00:00Z";
  const point = {zone: "study", name: "Study", measurement_key: "study", persistence: 20,
    target_start: "2026-01-05T04:00:00Z", target_end: "2026-01-05T05:00:00Z",
    predicted: 20.123456, actual: 20.25123, settled: true};
  const rows = [
    {...point, horizon: 1, issued_at: "2026-01-05T03:02:11Z"},
    {...point, horizon: 3, issued_at: "2026-01-05T01:02:11Z"},
    {...point, horizon: 3, issued_at: "2026-01-05T00:02:11Z"},
  ];
  const report = {configured: true, rows, current: {study: {name: "Study", measurement_key: "study",
    timeline: {as_of: asOf, phase: "cooling", method: "physical", measured: [],
      forecast: [[asOf, 20.123456], ["2026-01-05T09:00:00Z", 20.61]]}}}};
  await withPanel({language: "de", admin: true, forecastResult: report}, async page => {
    await page.setViewportSize({width: 320, height: 900});
    const card = page.locator("thermotwin-room-forecast");
    const curve = card.locator(".curve");
    await curve.getByText(/Wärmebilanz bei konstanter Außen- und Vorlauftemperatur.*60 Minuten.*Nachwärme.*keine Schaltung/).waitFor();
    await curve.getByText(/Je älter die Ausgabe, desto blauer/).waitFor();
    await curve.locator(".curve-selected").getByText("20,12 °C", {exact: true}).waitFor();
    const dots = curve.locator(".curve-archive-dot");
    const colors = () => dots.evaluateAll(nodes => nodes.map(node => getComputedStyle(node).backgroundColor));
    const light = await colors();
    assert.equal(new Set(light).size, 3);
    const blue = await dots.evaluateAll(nodes => nodes.map(node => parseFloat(node.style.getPropertyValue("--blue"))));
    assert.ok(blue[0] < blue[1] && blue[1] < blue[2]);
    await curve.locator('.curve-archive-dot[style*="left:"]').first().waitFor();
    assert.equal(new Set(await dots.evaluateAll(nodes => nodes.map(node => node.getBoundingClientRect().x))).size, 3);
    await dots.last().click();
    const chosen = curve.locator('.curve-archive-detail:has([aria-pressed="true"])');
    await chosen.getByText("Prognose 3 h", {exact: true}).waitFor();
    await chosen.locator('time[datetime="2026-01-05T00:02:11Z"]').waitFor();
    await chosen.getByText("20,25 °C", {exact: true}).waitFor();
    const active = curve.locator(".curve-archive-dot.active");
    assert.equal(await active.evaluate(node => getComputedStyle(node).backgroundColor), light[2]);
    await curve.locator(".curve-pick").nth(1).press("Enter");
    await chosen.locator('time[datetime="2026-01-05T01:02:11Z"]').waitFor();
    assert.equal(await active.evaluate(node => getComputedStyle(node).backgroundColor), light[1]);
    assert.equal(await chosen.locator(".curve-swatch").evaluate(node => getComputedStyle(node).backgroundColor), light[1]);
    await card.evaluate(element => {
      element.hass = {...element._hass, themes: {darkMode: true}, locale: {language: "en"}};
    });
    await curve.getByText(/Heat balance with constant outdoor and supply temperatures.*60 minutes.*residual heat.*does not switch/).waitFor();
    await curve.getByText(/Older issues are bluer/).waitFor();
    await curve.getByText(/Issued.*Residual heat/).waitFor();
    const dark = await colors();
    assert.equal(new Set(dark).size, 3);
    assert.notDeepEqual(dark, light);
    await chosen.locator('time[datetime="2026-01-05T01:02:11Z"]').waitFor();
    assert.equal(await curve.evaluate(element => element.scrollWidth <= element.clientWidth), true);
    await card.evaluate(element => {
      const {rows} = element.result;
      rows.push({...rows[0], issued_at: "2026-01-05T04:02:11Z",
        target_start: "2026-01-05T05:00:00Z", target_end: "2026-01-05T06:00:00Z"});
      element.render();
      element.shadowRoot.querySelector(".curve-plot").style.width = "180px";
    });
    await dots.last().waitFor();
    await dots.evaluateAll(async nodes => {
      await new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve)));
      if (nodes.length !== 4) throw new Error("Missing archive marker");
      const boxes = nodes.map(node => node.getBoundingClientRect());
      for (const [index, box] of boxes.entries()) {
        if (boxes.slice(index + 1).some(other => Math.hypot(box.x - other.x, box.y - other.y) < 9.9)) {
          throw new Error("Archive markers from adjacent target hours overlap");
        }
      }
    });
    for (const dot of await dots.all()) {
      await dot.click();
      assert.equal(await chosen.locator("button").getAttribute("aria-label"), await dot.getAttribute("title"));
    }
  });
});

test("OBSERVE shows configured long temperature horizons by zone and archived measurement identity", async () => {
  const point = {zone: "study", name: "Study", measurement_key: "study-now", persistence: 20,
    target_start: "2026-10-25T05:00:00Z", target_end: "2026-10-25T06:00:00Z",
    issued_at: "2026-10-25T00:00:00Z", horizon: 6, predicted: 20.25, actual: 20.5, settled: true};
  const report = {
    configured: true,
    profile: {schema_version: 2, zones: {
      study: {models: {1: {}, 3: {}, 6: {}, 24: {}}},
      hall: {models: {1: {}, 3: {}}},
    }},
    current: {study: {name: "Study", measurement_key: "study-now"}, hall: {name: "Hall"}},
    rows: [
      point,
      {...point, measurement_key: "study-before", horizon: 12, actual: 25.25,
        issued_at: "2026-10-24T18:00:00Z"},
    ],
  };
  await withPanel({language: "en", admin: true, forecastResult: report}, async page => {
    const card = page.locator("thermotwin-room-forecast");
    const study = card.locator(".zone").filter({has: page.getByRole("heading", {name: "Study", exact: true})});
    const hall = card.locator(".zone").filter({has: page.getByRole("heading", {name: "Hall", exact: true})});
    const picker = card.getByRole("combobox", {name: "Select zone"});
    await picker.selectOption({label: "Hall"});
    assert.deepEqual(await hall.locator(".forecast h5").allTextContents(), ["1 h forecast", "3 h forecast"]);
    await picker.selectOption({label: "Study"});
    assert.deepEqual(await study.locator(".forecast h5").allTextContents(),
      ["1 h forecast", "3 h forecast", "6 h forecast", "24 h forecast"]);
    const six = study.locator(".forecast").filter({has: page.getByRole("heading", {name: "6 h forecast"})});
    await six.getByText("20.50 °C", {exact: true}).waitFor();
    await six.getByText("0.25 K", {exact: true}).waitFor();
    assert.equal(await six.getByText("Airing estimate at issue").count(), 0);
    assert.equal(await study.locator(".airing").count(), 2);
    const day = study.locator(".forecast").filter({has: page.getByRole("heading", {name: "24 h forecast"})});
    await day.getByText("No forecast available", {exact: true}).waitFor();
    await card.getByText("Earlier forecasts", {exact: true}).click();
    await card.getByText("Forecast history", {exact: true}).click();
    await card.getByText("12 h forecast · 20.25 °C", {exact: true}).waitFor();
    await card.getByText("25.25 °C", {exact: true}).waitFor();
    assert.equal(await study.getByText("25.25 °C", {exact: true}).count(), 0);

    await card.evaluate(element => {
      const {rows} = element.result;
      element.hass = {language: "en", connection: {}, async callWS() {
        return {configured: false, profile: null, rows};
      }};
    });
    const tables = card.getByRole("table", {name: "Study"});
    await tables.first().waitFor();
    assert.equal(await tables.count(), 2);
    assert.equal(await tables.getByRole("columnheader", {name: "12 h forecast", exact: true}).count(), 1);
    assert.equal(await tables.getByRole("columnheader", {name: "6 h forecast", exact: true}).count(), 1);
  });
});

test("OBSERVE compares independent passive valve-group pulses on a narrow screen", async () => {
  const horizons = [1, 3, 6, 12, 24];
  const baseline = Object.fromEntries(horizons.map((hours, index) => [hours, 20 + index / 10]));
  const groups = [
    {circuits: ["loop_study_window", "loop_study_door"], training_days: 14, change: 0.1},
    {circuits: ["loop_study_radiator_with_a_long_circuit_identifier"], training_days: 21, change: 0.2},
  ].map(({circuits, training_days, change}) => ({
    circuits, training_days,
    pulses: [15, 30, 60, 120].map((minutes, index) => ({
      minutes,
      delta_k: Object.fromEntries(horizons.map(hours => [hours, change * (index + 1)])),
      predicted_c: Object.fromEntries(horizons.map(hours => [
        hours, hours === 24 ? null : baseline[hours] + change * (index + 1),
      ])),
    })),
  }));
  const anchor = "2026-10-25T01:00:00Z";
  const report = {configured: true, profile: {schema_version: 2}, rows: [], current: {
    study: {name: "Study", shadow: {anchor, baseline_c: baseline, groups}},
    hall: {name: "Hall", shadow: {anchor, baseline_c: baseline, groups: [
      {...groups[0], circuits: ["loop_hall"]},
    ]}},
  }};
  await withPanel({language: "de", admin: true, forecastResult: report}, async page => {
    await page.setViewportSize({width: 320, height: 900});
    const card = page.locator("thermotwin-room-forecast");
    const study = card.locator(".zone").filter({has: page.getByRole("heading", {name: "Study", exact: true})});
    const hall = card.locator(".zone").filter({has: page.getByRole("heading", {name: "Hall", exact: true})});
    const comparison = study.locator(".shadow-comparison");
    const hallComparison = hall.locator(".shadow-comparison");
    const summary = comparison.getByText("Passiver Impulsvergleich", {exact: true});
    await summary.waitFor();
    assert.equal(await comparison.getAttribute("open"), null);
    const before = await startInteractionTrace(page);
    await summary.focus();
    await summary.press("Enter");
    await comparison.getByText("Vorläufige Modellschätzung ohne Ansteuerung.").waitFor();
    await comparison.getByRole("heading", {name: "Basis ohne neuen eigenen Heizimpuls"}).waitFor();
    assert.equal(await comparison.locator(`time[datetime="${anchor}"]`).count(), 1);
    assert.match(await comparison.locator("time").textContent(), /02:00:00 GMT\+1/);
    assert.deepEqual(await comparison.locator(".shadow-baseline dd").allTextContents(),
      ["20,00 °C", "20,10 °C", "20,20 °C", "20,30 °C", "20,40 °C"]);
    assert.equal(await hallComparison.count(), 0);
    const sections = comparison.locator(":scope > section");
    assert.equal(await sections.count(), 2);
    for (const [index, group] of groups.entries()) {
      const section = sections.nth(index);
      await section.getByRole("heading", {name: `Ventilgruppe · ${group.circuits.join(", ")}`, exact: true}).waitFor();
      await section.getByText(`Heiztage im Training · ${group.training_days}`, {exact: true}).waitFor();
      await section.getByText(/nur diese Gruppe/).waitFor();
      assert.deepEqual((await section.locator("h5").allTextContents()).map(text => text.replace(/\s/g, "")),
        ["15min·100%", "30min·100%", "60min·100%", "120min·100%"]);
      for (const pulse of await section.locator(".forecast").all()) {
        assert.deepEqual(await pulse.locator("dt").allTextContents(), ["1 h", "3 h", "6 h", "12 h", "24 h"]);
      }
    }
    assert.deepEqual(await sections.nth(1).locator(".forecast").first().locator("dd").allTextContents(),
      ["+0,20 K · 20,20 °C", "+0,20 K · 20,30 °C", "+0,20 K · 20,40 °C", "+0,20 K · 20,50 °C", "+0,20 K"]);
    assert.equal(await comparison.locator("button, input, select, textarea, a").count(), 0);
    assert.equal(await study.evaluate(zone => zone.scrollWidth <= zone.clientWidth), true);

    await card.getByRole("combobox", {name: "Zone auswählen"}).selectOption({label: "Hall"});
    assert.equal(await hallComparison.getAttribute("open"), null);
    await hallComparison.locator("summary").click();
    await hallComparison.getByRole("heading", {name: "Ventilgruppe · loop_hall", exact: true}).waitFor();
    assert.equal(await study.getByText(/loop_hall/).count(), 0);
    assert.deepEqual(await page.evaluate(() => window.calls), before);
  });
});

test("OBSERVE distinguishes unavailable passive pulse comparisons from old profiles", async () => {
  const report = {configured: true, profile: {schema_version: 2}, rows: [], current: {
    study: {name: "Study", shadow: null, mode: "ventilating"},
    hall: {name: "Hall", shadow: null, quality: ["missing_required"]},
    legacy: {name: "Legacy"},
  }};
  await withPanel({language: "en", admin: true, forecastResult: report}, async page => {
    const card = page.locator("thermotwin-room-forecast");
    for (const name of ["Study", "Hall"]) {
      await card.getByRole("combobox", {name: "Select zone"}).selectOption({label: name});
      const zone = card.locator(".zone").filter({has: page.getByRole("heading", {name, exact: true})});
      const comparison = zone.locator(".shadow-comparison");
      await comparison.getByText("Passive heat-pulse comparison", {exact: true}).click();
      await comparison.getByText("Comparison currently unavailable.", {exact: true}).waitFor();
      await comparison.getByText("Provisional model estimate. No equipment is controlled.", {exact: true}).waitFor();
      assert.equal(await comparison.locator("dl").count(), 0);
    }
    const legacy = card.locator(".zone").filter({has: page.getByRole("heading", {name: "Legacy", exact: true})});
    await card.getByRole("combobox", {name: "Select zone"}).selectOption({label: "Legacy"});
    await legacy.waitFor();
    assert.equal(await legacy.locator(".shadow-comparison").count(), 0);
  });
});

function shadowPlanFixture() {
  const anchor = "2026-10-25T00:00:00.000Z";
  return {
    anchor, timezone: "Europe/London", ventilation: "expected",
    opening_at: "2026-10-25T01:00:00.000Z", loss_wh: 42.5,
    intervals: [{group: "valve_study_with_a_long_group_identifier",
      start: "2026-10-25T00:15:00.000Z", end: "2026-10-25T00:45:00.000Z"}],
    rows: Array.from({length: 24}, (_, index) => ({
      end: new Date(Date.parse(anchor) + (index + 1) * 3_600_000).toISOString(),
      minimum_c: 19.5, nominal_c: 20, maximum_c: 20.25, nominal_due: index > 0,
      baseline_c: 19.1, dry_c: 20.3, vented_c: 19.35,
      min_gap_k: 0.15, nominal_gap_k: index > 0 ? 0.65 : 0, max_excess_k: 0.05,
    })),
  };
}

test("OBSERVE shows the 24-hour passive SHADOW heating plan on a narrow screen", async () => {
  const plan = shadowPlanFixture();
  const report = {configured: true, profile: {schema_version: 2}, rows: [], current: {
    study: {name: "Study", shadow_plan: plan},
    hall: {name: "Hall", shadow_plan: {...plan, intervals: []}},
  }};
  await withPanel({language: "de", admin: true, forecastResult: report}, async page => {
    await page.setViewportSize({width: 320, height: 900});
    const zones = page.locator("thermotwin-room-forecast .zone");
    const study = zones.filter({has: page.getByRole("heading", {name: "Study", exact: true})});
    const hall = zones.filter({has: page.getByRole("heading", {name: "Hall", exact: true})});
    const panel = study.locator(".shadow-plan");
    const summary = panel.getByText("Passiver SHADOW-Heizplan", {exact: true});
    await summary.waitFor();
    assert.equal(await panel.getAttribute("open"), null);
    const before = await startInteractionTrace(page);
    await summary.focus();
    await summary.press("Enter");
    await panel.getByText("Vorläufige Modellschätzung ohne aktiven Heizbefehl.").waitFor();
    await panel.getByText(/höchstens eine Lüftung in den ersten 3 Stunden.*24 Stunden ist ungeprüft/).waitFor();
    await panel.getByText(/Stundenmittel bis zur angegebenen Endzeit.*am Stundenende/).waitFor();
    await panel.getByText(/kühlere Planszenario.*wärmere Planszenario ohne Lüftung/).waitFor();
    await panel.getByText("Europe/London", {exact: true}).waitFor();
    await panel.getByText("CO₂-Schwelle voraussichtlich erreicht", {exact: true}).waitFor();
    await panel.getByText("42,5 Wh", {exact: true}).waitFor();
    assert.match(await panel.locator(`time[datetime="${plan.anchor}"]`).textContent(), /25\.10\.2026.*01:00:00 GMT\+1/);
    const opening = panel.locator(`> dl time[datetime="${plan.opening_at}"]`);
    assert.match(await opening.textContent(), /25\.10\.2026.*01:00:00 GMT(?:\+0)?$/);
    const interval = panel.locator(".plan-intervals li");
    assert.match(await interval.textContent(), /Ventilgruppe · valve_study_with_a_long_group_identifier/);
    assert.deepEqual(await interval.locator("time").evaluateAll(times => times.map(time => time.dateTime)),
      [plan.intervals[0].start, plan.intervals[0].end]);

    const hours = panel.getByRole("region", {name: "24 Stunden im Modell"});
    const cards = hours.locator(".plan-hour");
    assert.equal(await cards.count(), 24);
    assert.deepEqual(await cards.locator("time").evaluateAll(times => times.map(time => time.dateTime)),
      plan.rows.map(row => row.end));
    assert.match(await cards.last().locator("time").textContent(), /26\.10\.2026.*00:00:00 GMT(?:\+0)?$/);
    const first = cards.first();
    for (const [label, value] of [
      ["Basis ohne neue Heizintervalle", "19,10 °C"], ["Mit Plan ohne Lüftung", "20,30 °C"],
      ["Mit Plan und bedingter CO₂-Öffnung", "19,35 °C"], ["Minimum", "19,50 °C"],
      ["Nominalziel", "20,00 °C"], ["Maximum", "20,25 °C"], ["Nominalziel fällig", "Nein"],
      ["Minimum unterschritten", "0,15 K"], ["Fälliges Nominalziel verfehlt", "0,00 K"],
      ["Maximum überschritten", "0,05 K"],
    ]) {
      assert.equal(await first.locator("dt").getByText(label, {exact: true}).locator("+ dd").textContent(), value);
    }
    await cards.nth(1).getByText("0,65 K", {exact: true}).waitFor();
    await cards.nth(1).getByText("Ja", {exact: true}).waitFor();
    assert.equal(await study.evaluate(zone => zone.scrollWidth <= zone.clientWidth), true);
    assert.equal(await hours.evaluate(region => region.scrollWidth <= region.clientWidth), true);
    assert.equal(await panel.locator("button, input, select, textarea, a").count(), 0);
    await page.getByRole("combobox", {name: "Zone auswählen"}).selectOption({label: "Hall"});
    assert.equal(await hall.locator(".shadow-plan").getAttribute("open"), null);
    assert.deepEqual(await page.evaluate(() => window.calls), before);
  });
});

test("OBSERVE distinguishes blocked and absent SHADOW heating plans and unquantified openings", async () => {
  const plan = shadowPlanFixture();
  const dryPlan = {...plan, opening_at: null, loss_wh: null, intervals: [],
    rows: plan.rows.map(row => ({...row, vented_c: null, min_gap_k: 0, nominal_gap_k: 0}))};
  const report = {configured: true, profile: {schema_version: 2}, rows: [], current: {
    blocked: {name: "Blocked", shadow_plan: null},
    legacy: {name: "Legacy"},
    unknown: {name: "Unknown", shadow_plan: {...dryPlan, ventilation: "unknown"}},
    unquantified: {name: "Unquantified", shadow_plan: {...dryPlan, ventilation: "unquantified"}},
    below: {name: "Below", shadow_plan: {...dryPlan, ventilation: "below"}},
    due: {name: "Due", shadow_plan: {...plan, ventilation: "due"}},
    fallback: {name: "Fallback", shadow_plan: {...plan, timezone: "Unsupported/Test",
      rows: plan.rows.map(row => ({...row, min_gap_k: 0.001, max_excess_k: 0.005}))}},
  }};
  await withPanel({language: "en", admin: true, forecastResult: report}, async page => {
    const zones = page.locator("thermotwin-room-forecast .zone");
    const zone = name => zones.filter({has: page.getByRole("heading", {name, exact: true})});
    const blocked = zone("Blocked").locator(".shadow-plan");
    await blocked.getByText("Passive SHADOW heating plan", {exact: true}).click();
    await blocked.getByText("Heating plan currently blocked.", {exact: true}).waitFor();
    await blocked.getByText("Provisional model estimate. No active heating command.", {exact: true}).waitFor();
    assert.equal(await blocked.locator("dl").count(), 0);
    const picker = page.getByRole("combobox", {name: "Select zone"});
    await picker.selectOption({label: "Legacy"});
    await zone("Legacy").waitFor();
    assert.equal(await zone("Legacy").locator(".shadow-plan").count(), 0);
    for (const [name, status] of [
      ["Unknown", "Airing status unknown, opening not quantified"],
      ["Unquantified", "CO₂-related opening cannot be quantified"],
      ["Below", "Below CO₂ threshold"],
      ["Due", "CO₂ threshold reached"],
    ]) {
      await picker.selectOption({label: name});
      const panel = zone(name).locator(".shadow-plan");
      await panel.getByText("Passive SHADOW heating plan", {exact: true}).click();
      await panel.getByText(status, {exact: true}).waitFor();
      const first = panel.getByRole("region", {name: "24 modelled hours"}).locator(".plan-hour").first();
      const vented = first.locator("dt").getByText("With plan and conditional CO₂-related opening",
        {exact: true}).locator("+ dd");
      if (name === "Due") {
        assert.equal(await vented.textContent(), "19.35 °C");
        await panel.getByText("42.5 Wh", {exact: true}).waitFor();
      } else {
        await panel.getByText("No heating intervals in the modelled plan.", {exact: true}).waitFor();
        assert.equal(await vented.textContent(), "—");
        assert.equal(await panel.getByText("Estimated extra energy if opened", {exact: true}).count(), 0);
      }
    }
    await picker.selectOption({label: "Fallback"});
    const fallback = zone("Fallback").locator(".shadow-plan");
    await fallback.getByText("Passive SHADOW heating plan", {exact: true}).click();
    await fallback.getByText("Unsupported/Test", {exact: true}).waitFor();
    await fallback.getByText("The browser does not support the profile time zone. All plan times are shown in UTC.",
      {exact: true}).waitFor();
    assert.match(await fallback.locator(`time[datetime="${plan.anchor}"]`).textContent(),
      /10\/25\/2026.*00:00:00 GMT(?:\+0)?$/);
    const hours = fallback.getByRole("region", {name: "24 modelled hours"}).locator(".plan-hour");
    assert.equal(await hours.count(), 24);
    for (const [label, value] of [
      ["Below minimum", "< 0.01 K"], ["Below nominal target when due", "0.00 K"], ["Above maximum", "0.01 K"],
    ]) {
      assert.equal(await hours.first().locator("dt").getByText(label, {exact: true}).locator("+ dd").textContent(), value);
    }
  });
});

function shadowJointFixture() {
  return {
    anchor: "2026-10-25T00:00:00.000Z",
    pump_minutes: 45, starts: 1, parallel_minutes: 20, independent_minutes: 60,
    peak_lph: 179.98, volume_l: 0.0025, max_flow_lph: 179.99, max_groups: 2,
    blocked_groups: ["valve_hall_with_a_long_group_identifier_excluded_for_unknown_flow"],
    intervals: [{
      start: "2026-10-25T00:30:00.000Z", end: "2026-10-25T01:15:00.000Z",
      groups: ["valve_study_with_a_long_group_identifier_for_narrow_screens", "valve_kitchen"], flow_lph: 179.98,
    }],
    zones: {
      study: {minutes: 45, min_gap_kh: 0.001, nominal_gap_kh: 0.75, peak_tail_k: 0.21,
        peak_tail_at: "2026-10-26T01:00:00.000Z", tail_excess_k: 0.35},
      hall: {minutes: 0, min_gap_kh: 0, nominal_gap_kh: 0, peak_tail_k: 0,
        peak_tail_at: "2026-10-26T01:00:00.000Z", tail_excess_k: 0.1},
    },
  };
}

test("OBSERVE shows the passive joint SHADOW plan above individual plans at 320 pixels", async () => {
  const fixture = shadowJointFixture();
  const plan = {...fixture, intervals: [...fixture.intervals, {
    start: "2026-10-25T01:15:00.000Z", end: "2026-10-25T01:30:00.000Z",
    groups: ["valve_study_with_a_long_group_identifier_for_narrow_screens"], flow_lph: 0.01,
  }], group_flow_lph: {
    valve_study_with_a_long_group_identifier_for_narrow_screens: 0.01,
    valve_kitchen: 179.97,
    valve_hall_with_a_long_group_identifier_excluded_for_unknown_flow: null,
  }};
  const report = {configured: true, profile: {schema_version: 2}, rows: [], shadow_joint: plan, current: {
    study: {name: "Arbeitszimmer", shadow_plan: shadowPlanFixture()},
    hall: {name: "Flur", shadow_plan: shadowPlanFixture()},
  }};
  await withPanel({language: "de", admin: true, forecastResult: report}, async page => {
    await page.setViewportSize({width: 320, height: 900});
    const card = page.locator("thermotwin-room-forecast");
    const joint = card.locator(".shadow-joint");
    const summary = joint.getByText("Passiver SHADOW-Gesamtplan", {exact: true});
    await summary.waitFor();
    assert.equal(await joint.getAttribute("open"), null);
    assert.ok(await joint.evaluate(element => element.nextElementSibling.matches(".zone")));
    const before = await startInteractionTrace(page);
    await summary.press("Enter");
    await joint.getByText("Vorläufige Modellschätzung ohne aktiven Heizbefehl.").waitFor();
    await joint.getByText(/Konstantdruck.*Durchflüsse.*addiert/).waitFor();
    await joint.getByRole("heading", {name: "Referenzdurchfluss je Ventilgruppe"}).waitFor();
    await joint.getByText("Der Gruppenname steht für alle gemeinsam geschalteten Abgänge.").waitFor();
    for (const [group, value] of [
      ["valve_study_with_a_long_group_identifier_for_narrow_screens", "0,01 L/h"],
      ["valve_kitchen", "179,97 L/h"],
      ["valve_hall_with_a_long_group_identifier_excluded_for_unknown_flow", "Unbekannt"],
    ]) {
      assert.equal(await joint.locator("dt").getByText(group, {exact: true}).locator("+ dd").textContent(), value);
    }
    await joint.getByText(/Stunde 25 bis 48.*Stunde 24.*keine weitere Heizung/).waitFor();
    await joint.getByText(/wegen unbekannten Durchflusses.*valve_hall_with_a_long_group_identifier/i).waitFor();
    for (const [label, value] of [
      ["Gemeinsame Pumpenlaufzeit in 24 h", "45 min"],
      ["Pumpenlaufzeit aus Vereinigung der unkoordinierten Einzelpläne", "60 min"],
      ["Pumpenstarts", "1"],
      ["Laufzeit mit parallelen Ventilgruppen", "20 min"],
      ["Geschätzter Spitzendurchfluss", "179,98 L/h"],
      ["Geschätztes Wasservolumen", "< 0,1 L"],
      ["Durchflussgrenze", "179,99 L/h"],
      ["Höchstzahl paralleler Ventilgruppen", "2"],
    ]) {
      assert.equal(await joint.getByText(label, {exact: true}).locator("+ dd").textContent(), value);
    }
    assert.match(await joint.locator(`time[datetime="${plan.anchor}"]`).textContent(), /25\.10\.2026.*02:00:00 GMT\+2/);
    const intervals = joint.locator(".plan-intervals li");
    const interval = intervals.first();
    assert.match(await interval.textContent(), /02:30:00 GMT\+2.*02:15:00 GMT\+1/);
    assert.match(await interval.textContent(), /valve_kitchen.*179,98 L\/h/);
    assert.match(await intervals.last().textContent(), /Geschätzter Durchfluss · 0,01 L\/h/);
    assert.deepEqual(await interval.locator("time").evaluateAll(times => times.map(time => time.dateTime)),
      [plan.intervals[0].start, plan.intervals[0].end]);
    const study = joint.locator(".joint-zone").filter({
      has: page.getByRole("heading", {name: "Arbeitszimmer", exact: true}),
    });
    assert.match(await study.locator("time").textContent(), /26\.10\.2026.*02:00:00 GMT\+1/);
    for (const [label, value] of [
      ["Heizdauer", "45 min"],
      ["Aufsummiertes Defizit zum Minimum", "< 0,01 K·h"],
      ["Aufsummiertes Defizit zum fälligen Nominalziel", "0,75 K·h"],
      ["Größte Mehrtemperatur durch Nachlauf", "0,21 K"],
      ["Größte Überschreitung des Maximums inkl. Basis", "0,35 K"],
    ]) {
      assert.equal(await study.getByText(label, {exact: true}).locator("+ dd").textContent(), value);
    }
    assert.deepEqual(await joint.locator(".joint-zone > h5").allTextContents(), ["Arbeitszimmer"]);
    await card.getByRole("combobox", {name: "Zone auswählen"}).selectOption({label: "Flur"});
    assert.deepEqual(await joint.locator(".joint-zone > h5").allTextContents(), ["Flur"]);
    await card.getByRole("combobox", {name: "Zone auswählen"}).selectOption({label: "Arbeitszimmer"});
    assert.ok(await joint.evaluate(element => element.scrollWidth <= element.clientWidth));
    assert.equal(await joint.locator("button, input, select, textarea, a").count(), 0);
    const individual = card.locator(".shadow-plan").first();
    assert.equal(await individual.getAttribute("open"), null);
    await individual.locator("summary").press("Enter");
    await individual.getByText("Dieser Einzelplan ist eine unabhängig berechnete Alternative zum Gesamtplan.").waitFor();
    assert.deepEqual(await page.evaluate(() => window.calls), before);
  });
});

test("OBSERVE distinguishes absent, blocked and unknown-flow joint SHADOW plans", async () => {
  const plan = shadowJointFixture();
  const base = {configured: true, profile: {schema_version: 2}, rows: [], current: {
    study: {name: "Study", shadow_plan: shadowPlanFixture()},
  }};
  await withPanel({language: "en", admin: true, forecastResult: base}, async page => {
    const card = page.locator("thermotwin-room-forecast");
    await card.getByRole("heading", {name: "Study", exact: true}).waitFor();
    assert.equal(await card.locator(".shadow-joint").count(), 0);
  });
  await withPanel({language: "en", admin: true, forecastResult: {...base, shadow_joint: null}}, async page => {
    await page.setViewportSize({width: 320, height: 900});
    const joint = page.locator("thermotwin-room-forecast .shadow-joint");
    await joint.getByText("Passive joint SHADOW heating plan", {exact: true}).press("Enter");
    await joint.getByText(/joint plan is blocked.*individual plans for every zone.*idle since the start of the hour/).waitFor();
    assert.equal(await joint.locator("dl").count(), 0);
  });
  const unbounded = {...plan, peak_lph: null, volume_l: null, max_flow_lph: null, max_groups: null,
    blocked_groups: [], intervals: [{...plan.intervals[0], flow_lph: null}, {
      start: "2026-10-25T01:15:00.000Z", end: "2026-10-25T01:30:00.000Z",
      groups: ["valve_kitchen"], flow_lph: 0.01,
    }]};
  await withPanel({language: "en", admin: true, forecastResult: {...base, shadow_joint: unbounded}}, async page => {
    await page.setViewportSize({width: 320, height: 900});
    const joint = page.locator("thermotwin-room-forecast .shadow-joint");
    await joint.getByText("Passive joint SHADOW heating plan", {exact: true}).press("Enter");
    for (const [label, value] of [
      ["Estimated peak flow", "Unknown"], ["Estimated water volume", "Unknown"],
      ["Flow limit", "No limit set"], ["Maximum simultaneous valve groups", "No limit set"],
    ]) {
      assert.equal(await joint.getByText(label, {exact: true}).locator("+ dd").textContent(), value);
    }
    await joint.getByText(/Estimated flow · Unknown/).waitFor();
    await joint.getByText(/Estimated flow · < 0\.1 L\/h/).waitFor();
    assert.equal(await joint.getByRole("heading", {name: "Reference flow by valve group"}).count(), 0);
    assert.equal(await joint.getByText(/Excluded because flow is unknown/).count(), 0);
    assert.ok(await joint.evaluate(element => element.scrollWidth <= element.clientWidth));
    await page.locator("thermotwin-room-forecast .shadow-plan summary").press("Enter");
    await page.getByText("This individual plan is an independently calculated alternative to the joint plan.").waitFor();
  });
});

function shadowRollingFixture() {
  const plan = shadowJointFixture();
  const active = plan.intervals[0].groups[0];
  return {
    ...plan, calculated_at: "2026-10-25T00:07:00.000Z", next_start: "2026-10-25T00:15:00.000Z",
    weather_hours: 19, missing_weather_hours: [1, 7, 9, 23, 24], pump_running: true,
    zones: {
      study: {...plan.zones.study, active_groups: [active], next_groups: ["valve_study", "valve_kitchen"],
        window: "recovery", ventilation: "expected", slab_wh_m2: 18.4, weather_delta_24_k: -0.31},
      hall: {...plan.zones.hall, active_groups: [], next_groups: [], window: "open", ventilation: "open",
        slab_wh_m2: 6, weather_delta_24_k: 0.21},
    },
  };
}

test("OBSERVE shows passive rolling updates with requested state and modelled alternatives at 320 pixels", async () => {
  const plan = shadowRollingFixture();
  const report = {configured: true, profile: {schema_version: 2}, rows: [], shadow_rolling: plan, shadow_joint: null,
    current: {study: {name: "Arbeitszimmer"}, hall: {name: "Flur"}}};
  await withPanel({language: "de", admin: true, forecastResult: report}, async page => {
    await page.setViewportSize({width: 320, height: 900});
    const card = page.locator("thermotwin-room-forecast");
    const rolling = card.locator("details[data-detail=shadow_rolling]");
    const joint = card.locator("details[data-detail=shadow_joint]");
    const summary = rolling.getByText("Passive fortlaufende Neuplanung", {exact: true});
    await summary.waitFor();
    assert.ok(await rolling.evaluate(element => element.nextElementSibling.dataset.detail === "shadow_joint"));
    assert.equal(await rolling.getAttribute("open"), null);
    const before = await startInteractionTrace(page);
    await summary.press("Enter");
    assert.equal(await joint.getAttribute("open"), null);
    await rolling.getByText("Vorläufige Modellschätzung ohne aktiven Heizbefehl.").waitFor();
    await rolling.getByText(/Stunden ohne archivierte Außentemperaturprognose.*Außenwert der letzten vollen Stunde/).waitFor();
    await rolling.getByText(/erste Laufblock.*bestehende Pumpenanforderung fortsetzen/).waitFor();
    await rolling.getByText(/Nach Stunde 24.*Außenannahme, Wetterbeitrag und unbeheizte Referenz.*bereits angeforderten und geplanten Heizintervallen.*Stunde 48 weiter/).waitFor();
    assert.match(await rolling.locator(`time[datetime="${plan.calculated_at}"]`).textContent(), /25\.10\.2026.*02:07:00 GMT\+2/);
    const nextBlock = rolling.getByText("Beginn des nächsten vollständigen Viertelstundenblocks", {exact: true})
      .locator("+ dd time");
    assert.equal(await nextBlock.getAttribute("datetime"), plan.next_start);
    assert.match(await nextBlock.textContent(), /02:15:00 GMT\+2/);
    for (const [label, value] of [
      ["Pumpenanforderung bei Berechnung", "Angefordert"],
      ["Modellierte Pumpenlaufblöcke", "1"],
      ["Stunden mit archivierter Außentemperaturprognose", "19 / 24"],
      ["Fehlende Wetter-Zielstunden ab Modellstart", "+1 h, +7 h, +9 h, +23 h, +24 h"],
      ["Pumpenlaufzeit aus Vereinigung der unkoordinierten aktualisierten Alternativen", "60 min"],
      ["Geschätzter Spitzendurchfluss", "179,98 L/h"],
    ]) {
      assert.equal(await rolling.getByText(label, {exact: true}).locator("+ dd").textContent(), value);
    }
    const weatherLabel = "Einfluss der Außentemperaturprognose auf die Raumtemperatur in Stunde 24";
    for (const [name, facts] of [
      ["Arbeitszimmer", [
        ["Angeforderte Ventilgruppen bei Berechnung", plan.zones.study.active_groups[0]],
        ["Modellierte Ventilgruppen im nächsten vollständigen Viertelstundenblock", "valve_study, valve_kitchen"],
        ["Fensterzustand", "Erholung nach Lüften"],
        ["Lüftungsausblick", "CO₂-Schwelle voraussichtlich erreicht"],
        ["Modellierte gespeicherte Bodenwärme", "18,4 Wh/m²"],
        [weatherLabel, "-0,31 K"],
      ]],
      ["Flur", [
        ["Angeforderte Ventilgruppen bei Berechnung", "Keine"],
        ["Modellierte Ventilgruppen im nächsten vollständigen Viertelstundenblock", "Keine"],
        ["Fensterzustand", "Fenster offen"],
        ["Lüftungsausblick", "Fenster offen"],
        [weatherLabel, "+0,21 K"],
      ]],
    ]) {
      await card.getByRole("combobox", {name: "Zone auswählen"}).selectOption({label: name});
      const zone = rolling.locator(".joint-zone").filter({
        has: page.getByRole("heading", {name, exact: true}),
      });
      for (const [label, value] of facts) {
        assert.equal(await zone.getByText(label, {exact: true}).locator("+ dd").textContent(), value);
      }
    }
    await rolling.getByText("Neuplanung für diese Zone pausiert bei offenem Fenster.").waitFor();
    assert.ok(await rolling.evaluate(element => element.scrollWidth <= element.clientWidth));
    assert.equal(await rolling.locator("button, input, select, textarea, a").count(), 0);
    await joint.locator("summary").press("Enter");
    await joint.getByText("Separat berechnete Alternative für eine ruhende Pumpe.").waitFor();
    await card.evaluate(element => element.render());
    assert.notEqual(await rolling.getAttribute("open"), null);
    assert.notEqual(await joint.getAttribute("open"), null);
    await joint.locator("summary").press("Enter");
    assert.notEqual(await rolling.getAttribute("open"), null);
    assert.equal(await joint.getAttribute("open"), null);
    assert.deepEqual(await page.evaluate(() => window.calls), before);
  });
});

test("OBSERVE distinguishes absent and blocked rolling plans and shows full archived weather coverage in English", async () => {
  const fixture = shadowRollingFixture();
  const base = {configured: true, profile: {schema_version: 2}, rows: [], shadow_joint: shadowJointFixture(),
    current: {study: {name: "Study"}}};
  const plan = {...fixture, weather_hours: 24, missing_weather_hours: [], pump_running: false, zones: {
    study: {...fixture.zones.study, active_groups: [], window: "closed", ventilation: "unquantified",
      shared_ventilation: {status: "open", zones: 2, overlap_minutes: 4.5, residual_k: null},
      presence: {status: "available", occupancy: "visit", active_minutes: 17, shared_minutes: 31,
        delta_k: {1: 0.02, 3: -0.01, 6: 0.02, 12: 0.03, 24: 0.04}},
      return_feedback: {
        "<b>study</b>": {status: "inactive", minimum_c: null, rise_k: null, start_offset_k: null,
          spread_k: null, observed_minutes: 42, estimated_wh: 640.5, adjustment_wh: -25.8},
        unused: {status: "inactive", observed_minutes: 0},
      },
      slab_feedback: {
        "<b>study</b>": {status: "estimated", started_at: "2026-10-24T23:25:00.000Z",
          age_minutes: 42, offset_k: 1.25, estimated_wh: 210.5, prior_wh: 88.4, residual_wh: 104.6},
        standby: {status: "unavailable"},
        unused: {status: "unavailable"},
      },
      cold_reference: {
        "<b>study</b>": {status: "learned", reference_k: 0.35, count: 8, bridged_count: 2,
          last_at: "2026-10-23T15:40:00.000Z"},
        standby: {status: "fixed", reference_k: 0, count: 0, bridged_count: 0, last_at: null},
      }},
  }};
  for (const report of [base, {...base, shadow_rolling: null}, {...base, shadow_rolling: plan}]) {
    await withPanel({language: "en", admin: true, forecastResult: report}, async page => {
      await page.setViewportSize({width: 320, height: 900});
      const card = page.locator("thermotwin-room-forecast");
      const rolling = card.locator(".shadow-rolling");
      await card.getByRole("heading", {name: "Study", exact: true}).waitFor();
      if (!Object.hasOwn(report, "shadow_rolling")) {
        assert.equal(await rolling.count(), 0);
        return;
      }
      await rolling.getByText("Passive rolling heating plan", {exact: true}).press("Enter");
      if (report.shadow_rolling === null) {
        await rolling.getByText(/currently blocked because data is missing/).waitFor();
        assert.equal(await rolling.locator("dl").count(), 0);
        return;
      }
      for (const [label, value] of [
        ["Pump request at calculation", "No request"],
        ["Modelled pump run blocks", "1"],
        ["Hours with archived outdoor temperature forecasts", "24 / 24"],
        ["Valve groups requested at calculation", "None"],
        ["Window state", "Closed"],
        ["Airing outlook", "CO₂-related opening cannot be quantified"],
        ["Effect of the outdoor temperature forecast on room temperature in hour 24", "-0.31 K"],
      ]) {
        assert.equal(await rolling.getByText(label, {exact: true}).locator("+ dd").textContent(), value);
      }
      await rolling.getByText(/After hour 24.*outdoor temperature assumption, weather contribution and unheated reference.*requested and planned heating intervals.*hour 48/).waitFor();
      assert.equal(await rolling.getByText(/carries forward|paused while|Missing weather target hours/).count(), 0);
      const airing = rolling.locator(".shared-airing");
      assert.match(await airing.textContent(), /Shared airing · window open.*Temperature comparison missing/);
      assert.deepEqual(await airing.locator("dd").allTextContents(), ["2", "4.5 min"]);
      const activity = rolling.locator(".presence-effect");
      assert.deepEqual(await activity.locator("dd").allTextContents(),
        ["Visit", "17 min", "31 min", "+0.02 K / -0.01 K / +0.02 K / +0.03 K / +0.04 K"]);
      const feedback = rolling.locator(".return-feedback");
      assert.equal(await feedback.count(), 1);
      assert.equal(await feedback.locator("h6").textContent(), "Return temperature · <b>study</b>");
      assert.equal(await feedback.locator("b").count(), 0);
      await feedback.getByText("No joint pump and valve request", {exact: true}).waitFor();
      assert.deepEqual(await feedback.locator("dd").allTextContents(), ["42 min", "640.5 Wh", "-25.8 Wh"]);
      await rolling.getByText(/only usable periods in the last twelve complete hours and the current hour/).waitFor();
      const slab = rolling.locator(".slab-feedback").filter({hasText: "Floor heat · <b>study</b>"});
      assert.equal(await slab.locator("b").count(), 0);
      await slab.getByText("Preliminary estimate from the minimum return temperature.", {exact: true}).waitFor();
      const start = slab.getByText("Start of heating request", {exact: true}).locator("+ dd time");
      assert.match(await start.textContent(), /01:25:00 GMT\+2/);
      const sample = slab.getByText("Start time of last learning sample", {exact: true}).locator("+ dd time");
      assert.equal(await sample.getAttribute("datetime"), plan.zones.study.cold_reference["<b>study</b>"].last_at);
      assert.match(await sample.textContent(), /17:40:00 GMT\+2/);
      for (const [label, value] of [
        ["Time since start", "42 min"], ["Minimum minus room temperature at start", "+1.25 K"],
        ["Estimated heat remaining at start", "210.5 Wh"], ["Heat already modelled at start", "88.4 Wh"],
        ["Remaining difference from modelled heat", "+104.6 Wh"],
        ["Cold-start reference (learned, provisional)", "+0.35 K"], ["Usable previous starts", "8"],
        ["Starts with a short prior signal gap (off or closed on both sides)", "2"],
      ]) {
        assert.equal(await slab.getByText(label, {exact: true}).locator("+ dd").textContent(), value);
      }
      const fixed = rolling.locator(".slab-feedback").filter({hasText: "Floor heat · standby"});
      await fixed.getByText("Estimate unavailable", {exact: true}).waitFor();
      assert.deepEqual(await fixed.locator("dt").allTextContents(),
        ["Cold-start reference (fixed profile value)", "Usable previous starts"]);
      assert.deepEqual(await fixed.locator("dd").allTextContents(), ["0.00 K", "0"]);
      const missing = rolling.locator(".slab-feedback").filter({hasText: "Floor heat · unused"});
      await missing.getByText("Estimate unavailable", {exact: true}).waitFor();
      assert.equal(await missing.locator("dl, time").count(), 0);
      assert.ok(await rolling.evaluate(element => element.scrollWidth <= element.clientWidth));
    });
  }
});

function shadowStableFixture() {
  const plan = shadowRollingFixture();
  return {
    ...plan, pump_minutes: 45, starts: 1,
    zones: {
      study: {...plan.zones.study, effective_minutes: 38.25},
      hall: {...plan.zones.hall, effective_minutes: 0},
    },
    stability: {
      minimum_run_minutes: 30, minimum_pause_minutes: 15, opening_minutes: 4, closing_minutes: 6,
      switch_tolerance_k: 0.15, previous_used: true, previous_groups: ["valve_kitchen"], revised: true,
      reference_pump_minutes: 55, reference_starts: 3, unmet_run_groups: ["valve_hall"],
      pump_run_interrupted: true, valve_starts: 2, reference_valve_starts: 4, bridge_minutes: 8,
    },
  };
}

function scheduleFixture() {
  const as_of = "2026-10-24T22:00:00Z";
  const at = hours => new Date(Date.parse(as_of) + hours * 3600000).toISOString();
  const study = {blocked: false, earliest: at(0.25), latest: at(1), peak_c: 20.25, peak_at: at(3),
    min_gap_kh: 0.02, nominal_error_k2h: 1.3, max_excess_k: 0.04,
    storage_trial: {floor_c: 23, floor_wh_m2: 140, measured_minutes: 42, applied: true},
    network_trial: {experimental: true, validation: "outside", excess_k: .52, end: at(1.5), off_c: 19.9, rise_k: .4, peak_c: 20.4, through: at(7.5), limited: true},
    preheat_intervals: [[at(.75), at(3)]],
    ventilation_reserve: {ppm: 1430, threshold_at: at(1), expected_wh: 210, loss_wh: 350, no_opening: .4,
      alternatives: [{start: at(1), close: at(1.25), probability: .6}]},
    pulses: [
      {group: "valve_study", start: at(0.5), end: at(1.25), wh: 333, off_c: 19.8},
      {group: "valve_other", start: at(1), end: at(2), wh: null, off_c: 20},
      {group: "valve_study", start: at(9), end: at(9.5), wh: 150, off_c: 19.7, estimated_spread: true},
    ],
    points: [[as_of, 21.2, 21.2, 19.5, 19, 20, 21], [at(3), 19, 20.25, 18.9, 19, 20, 21],
      [at(6), 18.5, 19.5, 19, null, null, 21], [at(9), 18, 19.25, 19.1, 19, 20, 21],
      [at(24), 18, 19.5, 19.1, 19, 20, null], [at(48), 17, 19.55, 19.45, 19, 20, 21]]};
  return {status: "limited", revision: "program-1", preview: false, as_of, zones: {study, hall: {blocked: true}}};
}

async function checkSchedulePreview(page, card) {
  await page.clock.setFixedTime(new Date(scheduleFixture().as_of));
  const schedule = card.locator(".mpc");
  await schedule.getByText("SHADOW-Fahrplan · Arbeitszimmer").waitFor();
  await schedule.getByText(/Rechenbudget erreicht/).waitFor();
  assert.match(await schedule.locator(".mpc-conflict").first().textContent(), /Maximum voraussichtlich zu niedrig.*21,20 °C/);
  assert.match(await schedule.locator(".mpc-conflict").last().textContent(), /Minimum.*18,90 °C/);
  assert.match(await schedule.locator(".mpc-preheat").textContent(), /Vorheizen.*01:00/);
  assert.match(await schedule.textContent(), /Bodenwärme · Modellschätzung.*140 Wh.*42 min/);
  const network = schedule.locator(".mpc-network");
  await network.locator("summary").click();
  assert.match(await network.textContent(), /vorläufig, kein Schaltauftrag.*19,90 °C.*20,40 °C.*Prüfziele verfehlt.*Überschreitung im Modell.*0,52 K.*Suche zeitlich begrenzt/);
  const reserve = schedule.locator(".mpc-air");
  await reserve.locator("summary").click();
  assert.match(await reserve.textContent(), /Lüftungsreserve.*210 Wh.*350 Wh.*40/);
  assert.equal(await schedule.locator(".mpc-pulses li").count(), 3);
  assert.deepEqual(await schedule.locator(".mpc-pulses li").first().locator("dd").allTextContents(),
    ["25.10., 00:30", "25.10., 01:15", "45 min", "333 Wh", "19,80 °C"]);
  assert.equal(await schedule.locator(".mpc-pulses li").nth(1).locator("dd").nth(3).textContent(), "—");
  await schedule.locator(".mpc-pulses li").last().getByText("Referenzspreizung", {exact: true}).waitFor();
  assert.match(await schedule.getByText("Erneuter Heizbedarf").locator("+ dd").textContent(), /^ca\..*08:00/);
  assert.equal(await schedule.getByText("Maximum überschritten").locator("+ dd").textContent(), "0,04 K");
  for (const kind of ["measure", "future", "dry", "scenario"]) {
    assert.equal(await schedule.locator("path.curve-" + kind + "-line").count(), 1);
  }
  assert.equal(await schedule.locator("rect.mpc-band").count(), 3);
  assert.equal(await schedule.locator(".mpc-maximum").count(), 1);
  assert.equal(await schedule.locator(".mpc-minimum").count(), 1);
  assert.equal(await schedule.locator("rect.curve-event-heating").count(), 3);
  await schedule.getByRole("slider").press("Home");
  await schedule.locator(".curve-selected").getByText("19,80 °C", {exact: true}).waitFor();
  await schedule.getByRole("slider").press("ArrowRight");
  assert.equal(await schedule.getByRole("slider").inputValue(), String(3600000));
  await schedule.getByRole("slider").press("End");
  await schedule.locator(".curve-selected").getByText("19,45 °C", {exact: true}).waitFor();
  await schedule.getByText("Einzelnen Termin prüfen").click();
  const before = await startInteractionTrace(page);
  const run = schedule.getByRole("button", {name: "Vorschau berechnen"});
  const start = schedule.locator('[name="start"]');
  await start.fill("2026-10-25T02:30");
  await schedule.locator('[name="end"]').fill("2026-10-25T07:15");
  await run.click();
  await schedule.getByText(/doppeldeutig/).waitFor();
  await start.fill("2026-10-25T03:30");
  await schedule.locator('[name="minimum_c"]').fill("21");
  await run.click();
  await schedule.getByText(/zwischen Minimum und Maximum/).waitFor();
  await schedule.locator('[name="minimum_c"]').fill("19");
  await schedule.locator('[name="grace_minutes"]').fill("225");
  await run.click();
  await schedule.getByText(/vor dem Terminende/).waitFor();
  await schedule.locator('[name="grace_minutes"]').fill("45");
  await card.evaluate(element => element.render());
  assert.equal(await start.inputValue(), "2026-10-25T03:30");
  assert.ok(await schedule.evaluate(element => element.scrollWidth <= element.clientWidth));
  assert.deepEqual(await page.evaluate(() => window.calls), before);
  await card.evaluate(element => {
    const original = element._hass.callWS;
    element._hass.callWS = async request => {
      const report = await original(request);
      if (request.preview) {
        report.mpc.preview = true;
        report.mpc.status = "ok";
        report.mpc.zones.study.pulses = [];
      }
      return report;
    };
  });
  await run.click();
  await schedule.getByText("Terminvorschau", {exact: true}).waitFor();
  await schedule.getByText("Keine Heizintervalle im Modellplan.").waitFor();
  await schedule.getByText("Maximum überschritten").locator("+ dd").getByText("0,04 K").waitFor();
  const request = {type: "thermotwin/room_forecast", preview: {zone: "study", start: "2026-10-25T02:30:00.000Z",
    end: "2026-10-25T06:15:00.000Z", minimum_c: 19, nominal_c: 20, maximum_c: 20.5, grace_minutes: 45}};
  await schedule.getByText("Zurück zum Wochenplan").click();
  assert.equal(await schedule.locator(".mpc-pulses li").count(), 3);
  assert.deepEqual(await page.evaluate(() => window.calls), [...before, request]);
  if (process.env.THERMOTWIN_UI_REPORT) {
    await schedule.screenshot({path: process.env.THERMOTWIN_UI_REPORT + "/mpc-mobile.png"});
    await page.setViewportSize({width: 1152, height: 980});
    await schedule.screenshot({path: process.env.THERMOTWIN_UI_REPORT + "/mpc-wide.png"});
  }
  const active = schedule.getByText("Terminvorschau", {exact: true});
  const weekly = schedule.getByText("Wochenplan", {exact: true});
  await run.click();
  await active.waitFor();
  await card.evaluate(element => {
    element.result.mpc.revision = "program-2";
    element.render();
  });
  await weekly.waitFor();
  assert.equal(await schedule.locator(".mpc-reset").count(), 0);
  // The stub still returns program-1. A response for another revision must
  // never replace the weekly schedule, even if it arrives after the refresh.
  await run.click();
  await schedule.getByText(/Keine Vorschau verfügbar/).waitFor();
  assert.equal(await active.count(), 0);
  await card.evaluate(element => {
    element.result.mpc.revision = "program-1";
    element.render();
  });
  await run.click();
  await active.waitFor();
  await page.clock.setFixedTime(new Date("2026-10-25T02:00:00Z"));
  await card.evaluate(element => element.render());
  await weekly.waitFor();
  assert.equal(await active.count(), 0);
}

test("OBSERVE compares the passive stabilised and rolling plans in German at 320 pixels", async () => {
  const stablePlan = shadowStableFixture();
  const active = stablePlan.zones.study.active_groups[0];
  stablePlan.zones.study.return_feedback = {
    [active]: {status: "active", minimum_c: 20.25, rise_k: 2.5, start_offset_k: -0.5,
      spread_k: 13.75, observed_minutes: 23.5, estimated_wh: 534.2, adjustment_wh: 55.8},
  };
  stablePlan.zones.hall.return_feedback = {valve_hall: {status: "inactive", observed_minutes: 0}};
  stablePlan.zones.study.shared_ventilation = {
    status: "recovery", zones: 3, overlap_minutes: 8.5, residual_k: 0.35,
    closed_at: "2026-10-25T00:07:00.000Z", delta_k: [0.15, -0.02],
  };
  stablePlan.zones.study.presence = {status: "conflict", occupancy: "vacation", active_minutes: 10, shared_minutes: 26};
  stablePlan.zones.hall.presence = {status: "missing", occupancy: "unknown", active_minutes: null, shared_minutes: null};
  stablePlan.zones.study.slab_feedback = {
    [active]: {status: "estimated", started_at: "2026-10-24T23:43:30.000Z",
      age_minutes: 23.5, offset_k: -0.5, estimated_wh: 0, prior_wh: 74.4, residual_wh: -68.2},
  };
  stablePlan.zones.hall.slab_feedback = {valve_hall: {status: "unavailable"}};
  stablePlan.zones.study.cold_reference = {
    [active]: {status: "learned", reference_k: -0.15, count: 6, bridged_count: 1, last_at: "2026-10-23T21:15:00.000Z"},
  };
  const deadline = "2026-10-25T01:07:00.000Z";
  stablePlan.stability.ventilation_recovery_minutes = 60;
  stablePlan.zones.study.recovery = {status: "observed", deadline, gap_k: 0.12, allowed_kh: 0.38};
  stablePlan.zones.hall.recovery = {status: "open", deadline: null, gap_k: null, allowed_kh: 0};
  const report = {configured: true, profile: {schema_version: 2}, rows: [], shadow_stable: stablePlan,
    shadow_rolling: shadowRollingFixture(), shadow_joint: null, mpc: scheduleFixture(),
    current: {study: {name: "Arbeitszimmer", timeline: {measured: [
      ["2026-10-24T21:00:00Z", 19.8], ["2026-10-24T22:00:00Z", 19.5]]}}, hall: {name: "Flur"}}};
  report.air_advice = {home: {open: ["study"], close: ["hall"]},
    zones: {study: {action: "open", limit_ppm: 1480, duration_min: 12, samples: 8}}};
  await withPanel({language: "de", admin: true, forecastResult: report}, async page => {
    await page.setViewportSize({width: 320, height: 900});
    const card = page.locator("thermotwin-room-forecast");
    const stable = card.locator("details[data-detail=shadow_stable]");
    const rolling = card.locator("details[data-detail=shadow_rolling]");
    const summary = stable.getByText("Passive stabilisierte Neuplanung", {exact: true});
    await summary.waitFor();
    await card.getByText("Lüftungstipp · Jetzt lüften").waitFor();
    await card.getByText("Jetzt schließen · Flur").waitFor();
    assert.ok(await stable.evaluate(element => element.nextElementSibling.dataset.detail === "shadow_rolling"));
    assert.equal(await stable.getAttribute("open"), null);
    const before = await startInteractionTrace(page);
    await summary.press("Enter");
    assert.equal(await rolling.getAttribute("open"), null);
    await stable.getByText(/dasselbe Öffnungs- und Schließverhalten.*Pumpe und jede Ventilgruppe/).waitFor();
    await stable.getByText(/Vergleich zur freien Neuplanung ist flüchtig.*keine Schaltung/).waitFor();
    await stable.getByText(/Durchfluss und Volumen sind reine Richtwerte aus den Befehlen.*ohne Ventilhub.*Wärme- und Grenzprüfung berücksichtigt auch schließende Ventile/).waitFor();
    await stable.getByText(/beobachteten Befehle unverändert.*Temperaturwirkung, Ventilhübe und Laufzeiten.*Planintervalle und Pumpenminuten zählen ab dem ersten Block/).waitFor();
    await stable.getByText(/unterbrechen laufende Ventilanforderungen.*valve_hall/).waitFor();
    await stable.getByText(/unterbrechen die laufende Pumpenanforderung vor Ablauf der Mindestlaufzeit/).waitFor();
    await stable.getByText(/Laufblock einer Ventilgruppe kann eine bestehende Anforderung fortsetzen/).waitFor();
    await stable.getByText("Die Frist gilt im Modell für lüftungsbedingtes Unterschreiten der Mindesttemperatur.").waitFor();
    assert.equal(await stable.locator(".stable-hour, .stable-floor").count(), 0);
    for (const [label, value] of [
      ["Mindestlaufzeit", "30 min"],
      ["Mindestpause", "15 min"],
      ["Angenommene Öffnungszeit", "4 min"],
      ["Angenommene Schließzeit", "6 min"],
      ["Temperaturtoleranz für das Beibehalten des Vorschlags", "0,15 K"],
      ["Modellfrist nach letzter Fensterschließung", "60 min"],
      ["Zwischenzeit bis zum nächsten vollständigen Viertelstundenblock", "8 min"],
      ["Zuvor für denselben Viertelstundenblock vorgeschlagene Ventilgruppen", "valve_kitchen"],
      ["Vorschlag für denselben Block geändert", "Ja"],
      ["Gemeinsame Pumpenlaufzeit in 24 h", "45 min"],
      ["Modellierte Pumpenlaufblöcke", "1"],
      ["Modellierte Laufblöcke der Ventilgruppen", "2"],
      ["Pumpenlaufzeit bei freier Neuplanung", "55 min"],
      ["Pumpenlaufblöcke bei freier Neuplanung", "3"],
      ["Laufblöcke der Ventilgruppen bei freier Neuplanung", "4"],
    ]) {
      assert.equal(await stable.getByText(label, {exact: true}).locator("+ dd").textContent(), value);
    }
    const effective = "Modellierte effektive Öffnungszeit aller eigenen Ventile bei laufender Pumpe";
    assert.deepEqual(await stable.getByText(effective, {exact: true}).locator("+ dd").allTextContents(), ["38,3 min"]);
    const study = stable.locator(".joint-zone").filter({has: page.getByRole("heading", {name: "Arbeitszimmer"})});
    const hall = stable.locator(".joint-zone").filter({has: page.getByRole("heading", {name: "Flur"})});
    for (const [label, value] of [
      ["Grundlage der Lüftungsfrist", "Bestätigte Fensterschließung"],
      ["Geschätztes Defizit zum Minimum am Fristende", "0,12 K"],
      ["Geschätztes im Modell toleriertes Lüftungsdefizit", "0,38 K·h"],
    ]) {
      assert.equal(await study.getByText(label, {exact: true}).locator("+ dd").textContent(), value);
    }
    const deadlineTime = study.getByText("Ende der modellierten Lüftungsfrist", {exact: true}).locator("+ dd time");
    assert.equal(await deadlineTime.getAttribute("datetime"), deadline);
    assert.match(await deadlineTime.textContent(), /02:07:00 GMT\+1/);
    const feedback = study.locator(".return-feedback");
    assert.equal(await feedback.locator("h6").textContent(), `Rücklauf · ${active}`);
    await feedback.getByText("Spreizung auswertbar", {exact: true}).waitFor();
    for (const [label, value] of [
      ["Rücklaufminimum", "20,25 °C"], ["Anstieg seit dem Minimum", "2,50 K"],
      ["Minimum minus Raumtemperatur bei Start", "-0,50 K"], ["Letzte Spreizung", "13,75 K"],
      ["Auswertbare Dauer", "23,5 min"], ["Geschätzter Wärmeeintrag", "534,2 Wh"],
      ["Abweichung zur 12-K-Referenz", "+55,8 Wh"],
    ]) {
      assert.equal(await feedback.getByText(label, {exact: true}).locator("+ dd").textContent(), value);
    }
    assert.equal(await rolling.locator(".return-feedback").count(), 0);
    const airing = study.locator(".shared-airing");
    assert.equal(await airing.locator("h6").textContent(), "Wiedererwärmung nach gemeinsamem Lüften");
    assert.equal(await airing.locator("time").getAttribute("datetime"), stablePlan.zones.study.shared_ventilation.closed_at);
    const values = await airing.locator("dd").allTextContents();
    assert.deepEqual([values[0], values[1], values[3], values[4]], ["3", "8,5 min", "0,35 K", "+0,15 K / -0,02 K"]);
    const activity = study.locator(".presence-effect");
    assert.deepEqual(await activity.locator("dd").allTextContents(), ["Abwesend", "10 min", "26 min"]);
    assert.match(await activity.textContent(), /Meldungen widersprechen sich/);
    const slab = study.locator(".slab-feedback");
    assert.equal(await slab.locator("h6").textContent(), `Bodenwärme · ${active}`);
    await slab.getByText("Vorläufige Schätzung aus dem Rücklaufminimum.", {exact: true}).waitFor();
    const start = slab.getByText("Beginn der Heizanforderung", {exact: true}).locator("+ dd time");
    assert.equal(await start.getAttribute("datetime"), stablePlan.zones.study.slab_feedback[active].started_at);
    assert.match(await start.textContent(), /25\.10\.2026.*01:43:30 GMT\+2/);
    const sample = slab.getByText("Startzeit der letzten Lernprobe", {exact: true}).locator("+ dd time");
    assert.equal(await sample.getAttribute("datetime"), stablePlan.zones.study.cold_reference[active].last_at);
    assert.match(await sample.textContent(), /23\.10\.2026.*23:15:00 GMT\+2/);
    for (const [label, value] of [
      ["Zeit seit Start", "23,5 min"], ["Minimum minus Raumtemperatur bei Start", "-0,50 K"],
      ["Geschätzte Restwärme bei Start", "0 Wh"], ["Bereits modellierte Vorwärme bei Start", "74,4 Wh"],
      ["Noch wirksame Differenz zur Vorwärme", "-68,2 Wh"],
      ["Kaltstartreferenz (vorläufig gelernt)", "-0,15 K"], ["Frühere nutzbare Starts", "6"],
      ["Davon mit kurzer Signallücke vor dem Start (beidseitig aus oder geschlossen)", "1"],
    ]) {
      assert.equal(await slab.getByText(label, {exact: true}).locator("+ dd").textContent(), value);
    }
    const picker = card.getByRole("combobox", {name: "Zone auswählen"});
    await picker.selectOption({label: "Flur"});
    await card.locator(".mpc").getByText(/Planung gesperrt/).waitFor();
    assert.equal(await card.locator(".mpc form, .mpc svg").count(), 0);
    assert.deepEqual(await stable.getByText(effective, {exact: true}).locator("+ dd").allTextContents(), ["0 min"]);
    await hall.getByText("Neue Bewertung nach Fensterschließung", {exact: true}).waitFor();
    assert.equal(await hall.getByText("Ende der modellierten Lüftungsfrist", {exact: true}).count(), 0);
    assert.equal(await hall.locator(".return-feedback, .shared-airing").count(), 0);
    assert.match(await hall.locator(".presence-effect").textContent(), /Präsenzverlauf lückenhaft/);
    const missing = hall.locator(".slab-feedback");
    await missing.getByText("Schätzung nicht verfügbar", {exact: true}).waitFor();
    assert.equal(await missing.locator("dl, time").count(), 0);
    await picker.selectOption({label: "Arbeitszimmer"});
    assert.equal(await rolling.locator(".slab-feedback").count(), 0);
    assert.equal(await stable.locator("button, input, select, textarea, a").count(), 0);
    assert.ok(await stable.evaluate(element => element.scrollWidth <= element.clientWidth));
    await rolling.locator("summary").press("Enter");
    await card.evaluate((element, group) => {
      delete element.result.shadow_stable.zones.study.cold_reference[group].bridged_count;
      element.render();
    }, active);
    assert.equal(await slab.getByText(/Signallücke/).count(), 0);
    assert.equal(await slab.getByText("Frühere nutzbare Starts", {exact: true}).locator("+ dd").textContent(), "6");
    assert.notEqual(await stable.getAttribute("open"), null);
    assert.notEqual(await rolling.getAttribute("open"), null);
    await rolling.locator("summary").press("Enter");
    assert.notEqual(await stable.getAttribute("open"), null);
    assert.equal(await rolling.getAttribute("open"), null);
    assert.equal(await rolling.getByText(effective, {exact: true}).count(), 0);
    assert.equal(await rolling.getByText(/Zwischenzeit|Wärme- und Grenzprüfung|Lüftungsfrist|Modellfrist/).count(), 0);
    assert.deepEqual(await page.evaluate(() => window.calls), before);
    await checkSchedulePreview(page, card);
  });
});

test("OBSERVE distinguishes absent, blocked and available stabilised plans in English at 320 pixels", async () => {
  const stablePlan = shadowStableFixture();
  const report = {configured: true, profile: {schema_version: 2}, rows: [], shadow_rolling: shadowRollingFixture(),
    current: {study: {name: "Study"}}};
  const noPrevious = {...stablePlan, calculated_at: stablePlan.next_start, stability: {
    ...stablePlan.stability, previous_used: false, previous_groups: [], revised: false,
    unmet_run_groups: [], pump_run_interrupted: false, bridge_minutes: 0,
  }};
  const bridged = {
    ...noPrevious, calculated_at: stablePlan.calculated_at,
    stability: {...stablePlan.stability, ventilation_recovery_minutes: 60},
    zones: {
      study: {...stablePlan.zones.study, recovery: {status: "expected",
        deadline: "2026-10-25T01:30:00.000Z", gap_k: null, allowed_kh: 0.21}},
      hall: {...stablePlan.zones.hall, recovery: {status: "unknown", deadline: null, gap_k: null, allowed_kh: 0}},
    },
  };
  for (const forecastResult of [report, {...report, shadow_stable: null}, {...report, shadow_stable: noPrevious},
    {...report, shadow_stable: bridged}]) {
    await withPanel({language: "en", admin: true, forecastResult}, async page => {
      await page.setViewportSize({width: 320, height: 900});
      const card = page.locator("thermotwin-room-forecast");
      const stable = card.locator(".shadow-stable");
      await card.getByText("Passive rolling heating plan", {exact: true}).waitFor();
      if (!Object.hasOwn(forecastResult, "shadow_stable")) {
        await page.clock.setFixedTime(new Date(scheduleFixture().as_of));
        assert.equal(await stable.count(), 0);
        assert.equal(await card.locator(".mpc").count(), 0);
        await card.evaluate(element => {
          element.result.mpc = {status: "blocked"};
          element.render();
        });
        const schedule = card.locator(".mpc");
        await schedule.getByText("Planning is blocked for this zone.").waitFor();
        assert.equal(await schedule.locator("form, svg").count(), 0);
        await card.evaluate((element, plan) => {
          element.result.mpc = {...plan, status: "stale"};
          element.render();
        }, scheduleFixture());
        await schedule.getByText(/calculation is out of date/).waitFor();
        assert.equal(await schedule.locator("form, svg").count(), 0);
        await card.evaluate(element => {
          element.result.mpc.status = "infeasible";
          element.render();
        });
        await schedule.getByText(/No feasible schedule found/).waitFor();
        await schedule.getByText("Try a one-off event").click();
        const run = schedule.getByRole("button", {name: "Calculate preview"});
        await run.waitFor();
        assert.ok(await schedule.evaluate(element => element.scrollWidth <= element.clientWidth));
        await startInteractionTrace(page);
        await card.evaluate(element => {
          const original = element._hass.callWS;
          element._hass.callWS = request => {
            if (!request.preview) return original(request);
            const response = structuredClone(element.result);
            response.mpc.preview = true;
            return new Promise(resolve => {
              window.completePreview = () => resolve(response);
            });
          };
        });
        await run.click();
        await schedule.getByText(/Calculating preview/).waitFor();
        await card.evaluate(element => {
          element.result.mpc.as_of = "2026-10-24T22:05:00Z";
          element.render();
          window.completePreview();
        });
        await schedule.getByText(/Preview unavailable/).waitFor();
        assert.equal(await schedule.locator(".mpc-reset").count(), 0);
        await run.click();
        await schedule.getByText(/Calculating preview/).waitFor();
        await card.evaluate(element => {
          element.result.mpc.revision = "program-2";
          element.render();
          window.completePreview();
        });
        await schedule.getByText("Weekly plan", {exact: true}).waitFor();
        assert.equal(await schedule.locator(".mpc-reset").count(), 0);
        await run.click();
        await schedule.getByText(/Calculating preview/).waitFor();
        const picker = card.getByRole("combobox", {name: "Select zone"});
        await picker.selectOption("hall");
        await card.evaluate(() => window.completePreview());
        await schedule.getByText("Planning is blocked for this zone.").waitFor();
        await picker.selectOption("study");
        await schedule.getByText("Weekly plan", {exact: true}).waitFor();
        assert.equal(await schedule.locator(".mpc-reset").count(), 0);
        return;
      }
      await stable.getByText("Passive stabilised heating plan", {exact: true}).press("Enter");
      if (forecastResult.shadow_stable === null) {
        await stable.getByText("The stabilised heating plan is currently blocked.").waitFor();
        assert.equal(await stable.locator("dl").count(), 0);
        return;
      }
      await stable.getByText(/identical opening and closing behaviour for all valves.*pump and each valve group/).waitFor();
      await stable.getByText(/Flow and volume are indicative values based on commands.*without valve travel.*Heat and limit checks also account for closing valves/).waitFor();
      await stable.getByText(/comparison with the rolling plan without stabilisation is temporary.*no switching/).waitFor();
      const bridge = stable.getByText("Time until the next full 15-minute block", {exact: true});
      const bridgeNote = stable.getByText(/observed commands steady.*estimates heat, valve travel and runtimes.*Listed intervals and pump minutes start at the first block/);
      const recoveryMinutes = stable.getByText("Modelled period after the last window closure", {exact: true});
      if (forecastResult.shadow_stable.stability.bridge_minutes === 0) {
        await stable.getByText(/No earlier proposal is available.*same 15-minute block/).waitFor();
        assert.equal(await stable.getByText(/Higher-priority limits interrupt|Proposal changed for the same block/).count(), 0);
        assert.equal(await bridge.count(), 0);
        assert.equal(await bridgeNote.count(), 0);
        assert.equal(await recoveryMinutes.count(), 0);
        assert.equal(await stable.getByText(/airing recovery (period|deadline)/).count(), 0);
      } else {
        assert.equal(await bridge.locator("+ dd").textContent(), "8 min");
        await bridgeNote.waitFor();
        assert.equal(await recoveryMinutes.locator("+ dd").textContent(), "60 min");
        await stable.getByText("Assumed window closure", {exact: true}).waitFor();
        assert.equal(await stable.getByText("Estimated shortfall below the minimum at the deadline", {exact: true})
          .locator("+ dd").textContent(), "Unknown");
        assert.deepEqual(await stable.getByText("Estimated airing-related shortfall allowed by the model", {exact: true})
          .locator("+ dd").allTextContents(), ["0.21 K·h"]);
        const picker = card.getByRole("combobox", {name: "Select zone"});
        await picker.selectOption("hall");
        await stable.getByText("Recovery period cannot be determined", {exact: true}).waitFor();
        assert.deepEqual(await stable.getByText("Estimated airing-related shortfall allowed by the model", {exact: true})
          .locator("+ dd").allTextContents(), ["0.00 K·h"]);
        await picker.selectOption("study");
      }
      assert.equal(await stable.getByText("Temperature tolerance for keeping the proposal", {exact: true})
        .locator("+ dd").textContent(), "0.15 K");
      assert.equal(await stable.getByText("Modelled effective opening time across all valves in this zone while the pump is on",
        {exact: true}).locator("+ dd").first().textContent(), "38.3 min");
      assert.ok(await stable.evaluate(element => element.scrollWidth <= element.clientWidth));
    });
  }
});

test("OBSERVE compares the passive SHADOW hour and floor heat in German at 320 pixels", async () => {
  const stablePlan = shadowStableFixture();
  const opening = "2026-10-25T01:15:00.000Z";
  stablePlan.stability.manual_ventilation = true;
  stablePlan.stability.hour_comparison = {
    compared: 3, before_changes: 2, pump_changes: 1, group_changes: 2,
    pump_slots: [true, false, false, true], previous_slots: [true, null, false, false],
  };
  stablePlan.zones.study.floor_reserve = {
    manual_scenario: {status: "expected", zones: 2},
    status: "expected", opening, deadline: "2026-10-25T02:30:00.000Z", gap_final_k: 0.02, stored_wh_m2: 18.4, stored_effect_k: -0.12,
    gap_before_k: 0.21, gap_after_k: 0.06, preheat_minutes: 15, probability: 0.825,
  };
  const report = {configured: true, profile: {schema_version: 2}, rows: [], shadow_stable: stablePlan,
    shadow_diagnostics: [{entity_id: "number.test_pump", reason: "history_gap", detail: "unavailable",
      start: "2026-10-25T01:00:00Z", end: "2026-10-25T01:00:28Z"}],
    shadow_gaps: {count: 4, uncertain: 1, max_seconds: 331.25},
    shadow_rolling: shadowRollingFixture(), current: {study: {name: "Arbeitszimmer"}, hall: {name: "Flur"}}};
  await withPanel({language: "de", admin: true, forecastResult: report}, async page => {
    await page.setViewportSize({width: 320, height: 900});
    const card = page.locator("thermotwin-room-forecast");
    const stable = card.locator(".shadow-stable");
    const summary = stable.getByText("Passive stabilisierte Neuplanung", {exact: true});
    await summary.waitFor();
    assert.match(await card.locator(".shadow-gaps").innerText(),
      /Geschätzte Signallücken 4 .*erhöhter Unsicherheit 1 .*längste Lücke 331,3 s .*Messdaten bleiben unverändert/);
    const before = await startInteractionTrace(page);
    await card.getByText("SHADOW · Gründe für die Planungssperre", {exact: true}).click();
    const reasons = card.locator(".shadow-diagnostics");
    assert.match(await reasons.innerText(), /number.test_pump · Verlauf unterbrochen/);
    assert.match(await reasons.innerText(), /unavailable/);
    assert.equal(await reasons.locator("time").last().getAttribute("datetime"), "2026-10-25T01:00:28Z");
    await summary.press("Enter");
    await stable.getByText(/1\.500 ppm nur als Orientierung.*geschlossenem Fenster.*keine Heizpause.*vom Fensterkontakt bestätigten Schließung/).waitFor();
    await stable.getByText(/Mögliches gemeinsames Lüften laut CO₂-Verlauf/).waitFor();
    const hour = stable.locator(".stable-hour");
    await hour.getByRole("heading", {name: "Vergleich der nächsten vier Viertelstunden"}).waitFor();
    await hour.getByText(/Änderungen beziehen sich jeweils auf denselben Vorplan/).waitFor();
    for (const [label, value] of [
      ["Vergleichbare Viertelstunden", "3 / 4"],
      ["Geänderte Pumpenblöcke vor der Stundenstabilisierung", "2"],
      ["Geänderte Pumpenblöcke nach der Stundenstabilisierung", "1"],
      ["Blöcke mit geänderten Ventilgruppen nach der Stundenstabilisierung", "2"],
    ]) {
      assert.equal(await hour.getByText(label, {exact: true}).locator("+ dd").textContent(), value);
    }
    const times = hour.locator("li time");
    assert.deepEqual(await times.evaluateAll(elements => elements.map(element => element.dateTime)), [
      "2026-10-25T00:15:00.000Z", "2026-10-25T00:30:00.000Z", "2026-10-25T00:45:00.000Z",
      "2026-10-25T01:00:00.000Z",
    ]);
    assert.match(await times.first().textContent(), /02:15:00 GMT\+2/);
    assert.match(await times.last().textContent(), /02:00:00 GMT\+1/);
    assert.deepEqual(await hour.locator("li").evaluateAll(items => items.map(item => item.lastChild.textContent)), [
      "Angefordert", "Keine Anforderung", "Keine Anforderung", "Angefordert",
    ]);
    await hour.getByText(/Kein Vorplan → Keine Anforderung/).waitFor();

    const floor = stable.locator(".stable-floor");
    assert.equal(await floor.count(), 1);
    await floor.getByText("Öffnung für die Wärmeschätzung angenommen", {exact: true}).waitFor();
    for (const [label, value] of [
      ["Modellierte gespeicherte Bodenwärme zum Stundenbeginn", "18,4 Wh/m²"],
      ["Bereits eingerechneter Bodenbeitrag am Fristende", "-0,12 K"],
      ["Heizminuten vor Öffnung im endgültigen Plan", "15 min"],
      ["Defizit zum Minimum am Fristende ohne diese Impulse", "0,21 K"],
      ["Defizit zum Minimum am Fristende mit diesen Impulsen", "0,06 K"],
      ["Defizit am Fristende mit allen geplanten Impulsen", "0,02 K"],
      ["Kalibrierte Öffnungswahrscheinlichkeit dieser Zone", "82,5\u00a0%"],
    ]) {
      assert.equal(await floor.getByText(label, {exact: true}).locator("+ dd").textContent(), value);
    }
    assert.equal(await floor.getByText("Angenommene Öffnung für die Wärmeschätzung", {exact: true})
      .locator("+ dd time").getAttribute("datetime"), opening);
    assert.equal(await floor.getByText("Frist nach erwarteter Schließung").locator("+ dd time").getAttribute("datetime"),
      "2026-10-25T02:30:00.000Z");
    await floor.getByText(/wie angenommen geöffnet und geschlossen.*keine Garantie/).waitFor();
    assert.equal(await card.locator(".shadow-rolling .stable-hour, .shadow-rolling .stable-floor").count(), 0);
    assert.equal(await stable.locator("button, input, select, textarea, a").count(), 0);
    assert.ok(await stable.evaluate(element => element.scrollWidth <= element.clientWidth));
    assert.deepEqual(await page.evaluate(() => window.calls), before);
  });
});

test("OBSERVE shows missing SHADOW hour history and floor estimates in English at 320 pixels", async () => {
  const stablePlan = shadowStableFixture();
  Object.assign(stablePlan.stability, {
    previous_used: false, previous_groups: [], revised: false,
    hour_comparison: {compared: 0, before_changes: 0, pump_changes: 0, group_changes: 0,
      pump_slots: [false, true, false, false], previous_slots: [null, null, null, null]},
  });
  stablePlan.zones.study.floor_reserve = {
    status: "expected", opening: null, stored_wh_m2: 0, stored_effect_k: null, gap_before_k: null,
    gap_after_k: 0, preheat_minutes: 0, probability: null,
  };
  for (const status of ["insufficient_data", "open", "due", "none"]) {
    stablePlan.zones[status] = {...stablePlan.zones.hall, floor_reserve: {status}};
  }
  const report = {configured: true, profile: {schema_version: 2}, rows: [], shadow_stable: stablePlan,
    current: {study: {name: "Study"}}};
  for (const showHour of [true, false]) {
    const forecastResult = structuredClone(report);
    if (showHour) forecastResult.shadow_gaps = {count: 2, uncertain: 0, max_seconds: 21};
    if (showHour) {
      forecastResult.shadow_stable.stability.manual_ventilation = true;
      forecastResult.shadow_stable.zones.none.floor_reserve.manual_scenario = {status: "away"};
    }
    else delete forecastResult.shadow_stable.stability.hour_comparison;
    await withPanel({language: "en", admin: true, forecastResult}, async page => {
      await page.setViewportSize({width: 320, height: 900});
      const stable = page.locator("thermotwin-room-forecast .shadow-stable");
      await stable.getByText("Passive stabilised heating plan", {exact: true}).press("Enter");
      const notice = page.locator("thermotwin-room-forecast .shadow-gaps");
      if (showHour) assert.match(await notice.innerText(), /Estimated signal gaps 2 .*higher uncertainty 0 .*longest gap 21 s/);
      else assert.equal(await notice.count(), 0);
      const manualNote = stable.getByText(/1,500 ppm CO₂ is only a guide.*does not impose a heating pause while the window is closed.*window contact confirms closure/);
      const hour = stable.locator(".stable-hour");
      if (showHour) {
        await manualNote.waitFor();
        await hour.getByText("No matching earlier plan is available for this hour.").waitFor();
        assert.equal(await hour.getByText(/blocks changed|Blocks with changed/).count(), 0);
        assert.equal(await hour.getByText(/No earlier plan →/).count(), 4);
        await hour.getByText(/No earlier plan → Requested/).waitFor();
      } else {
        assert.equal(await manualNote.count(), 0);
        assert.equal(await hour.count(), 0);
      }
      const study = stable.locator(".joint-zone").filter({has: page.getByRole("heading", {name: "Study"})});
      const floor = study.locator(".stable-floor");
      await floor.getByText(showHour ? "Opening assumed for the heat estimate" : "Window opening expected",
        {exact: true}).waitFor();
      for (const [label, value] of [
        [showHour ? "Assumed opening for the heat estimate" : "Expected window opening", "—"],
        ["Modelled heat stored in the floor at the hour boundary", "0 Wh/m²"],
        ["Floor heat contribution already included at the deadline", "Unknown"],
        ["Heating minutes before opening in the final plan", "0 min"],
        ["Shortfall below the minimum at the deadline without these pulses", "Unknown"],
        ["Shortfall below the minimum at the deadline with these pulses", "0.00 K"],
      ]) {
        assert.equal(await floor.getByText(label, {exact: true}).locator("+ dd").textContent(), value);
      }
      assert.equal(await floor.getByText("Calibrated probability of opening", {exact: true}).count(), 0);
      await floor.getByText(/assumes the window opens and closes.*no guarantee/).waitFor();
      const picker = page.getByRole("combobox", {name: "Select zone"});
      for (const [id, text] of [
        ["insufficient_data", "Insufficient data for an estimate"], ["open", "Window already open"],
        ["due", showHour ? "CO₂ guide level reached" : "Airing is due"],
        ["none", showHour ? "With absence reported and little activity" : "No window opening expected"],
      ]) {
        await picker.selectOption(id);
        const status = stable.locator(".stable-floor").filter({hasText: text});
        assert.equal(await status.count(), 1);
        assert.equal(await status.locator("dl").count(), 0);
        assert.equal(await stable.locator(".stable-floor").count(), 1);
      }
      assert.equal(await stable.locator("button, input, select, textarea, a").count(), 0);
      assert.ok(await stable.evaluate(element => element.scrollWidth <= element.clientWidth));
    });
  }
});

test("OBSERVE shows report age and edits a single entity expiry", async () => {
  const bindings = [
    {entity_id: "sensor.air", signal_id: "air", enabled: true, kind: "room_temperature", max_age_seconds: 900},
    {entity_id: "number.pump", signal_id: "pump", enabled: true, kind: "pump_command"},
    {entity_id: "sensor.pipe", signal_id: "pipe", enabled: true, kind: "return_temperature"},
    {entity_id: "sensor.household_state", signal_id: "presence", enabled: true, kind: "presence_state"},
  ];
  const quality = {
    air: {freshness: {status: "stale", age_seconds: 950, warning_seconds: 300,
      last_report_at: "2026-01-05T05:10:00Z", last_change_at: "2026-01-05T05:00:00Z"}},
    pump: {freshness: {status: "available", state_status: "unchanged"}},
    pipe: {heating_relevance: "pump_command_off", freshness: {status: "unavailable"}},
    presence: {latest: {value_type: "continuous", value: 3}},
  };
  await withPanel({language: "de", admin: true, forecastResult: {
    configured: false, profile: null, rows: [], bindings, quality, recorder_status: "timeout",
  }}, async page => {
    const air = page.getByRole("row").filter({hasText: "sensor.air"});
    await page.getByRole("row").filter({hasText: "sensor.household_state"}).getByText("Abwesend", {exact: true}).waitFor();
    await air.getByText("Veraltet ab 900 s", {exact: true}).waitFor();
    await air.getByText(/Letzte Meldung/).waitFor();
    await air.getByText(/Letzte beobachtete Änderung/).waitFor();
    await page.getByText(/Recorder-Abfrage dauert länger/).waitFor();
    await page.getByRole("row").filter({hasText: "number.pump"}).filter({hasText: "Unverändert"}).waitFor();
    await page.getByText(/Keine Pumpenanforderung · Durchfluss unbelegt/).waitFor();
    await air.getByRole("button").click();
    const age = page.getByLabel("Maximales Messwertalter (s)");
    assert.equal(await age.inputValue(), "900");
    for (const value of ["0", "1800", ""]) {
      await age.fill(value);
      await page.getByRole("button", {name: "Bindung speichern"}).click();
    }
    const writes = await page.evaluate(() => window.calls.filter(c => c.type === "thermotwin/observe_bind"));
    assert.deepEqual(writes.map(c => [c.binding.entity_id, c.binding.max_age_seconds]),
      [["sensor.air", 1800], ["sensor.air", undefined]]);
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
      ["Leistung (W)", "sensor.synthetic_power"], ["Präsenzmelder", "binary_sensor.local_activity"],
      ["Anwesenheitsstatus der Wohnung", "sensor.household_state"]]) {
      await signal.selectOption({label});
      await entity.fill(entityId);
      await page.getByRole("button", {name: "Bindung speichern"}).click();
    }
    const writes = await page.evaluate(() => window.calls.filter(call => call.type === "thermotwin/observe_bind"));
    assert.deepEqual(writes.map(call => [call.binding.kind, call.binding.entity_id]),
      [["co2", "sensor.synthetic_co2"], ["power", "sensor.synthetic_power"],
        ["presence_contact", "binary_sensor.local_activity"], ["presence_state", "sensor.household_state"]]);
  });
});

test("virtual pump fault advice follows the flow profile and confirmed stop", async () => {
  await withPanel({language: "de", admin: true, control: true}, async page => {
    await page.getByRole("button", {name: "Aktorprüfung", exact: true}).click();
    await page.getByRole("button", {name: "Virtuelle Anlage in Betrieb nehmen"}).click();
    await page.getByLabel("Pumpenperiode (s)").waitFor();
    const update = (allow, confirmed, fault, interlock = false) => page.evaluate(([allow, confirmed, fault, interlock]) => {
      const status = window.data.snapshot.local_control;
      status.state = fault ? "FAULT" : "READY";
      status.reason_code = interlock ? "interlock" : fault ? "pump_off_unconfirmed" : "ready";
      status.profile.no_flow_operation_allowed = allow;
      status.pump = {off_confirmed: confirmed, failure: interlock && !confirmed, command_requested: {target_state: 0}};
      status.state_objects = ["pump", "valve:valve_main"];
      document.querySelector("thermotwin-panel").accept(structuredClone(window.data));
    }, [allow, confirmed, fault, interlock]);
    await update(false, false, true);
    const warning = page.getByRole("alert").filter({hasText: "Pumpenstillstand"});
    assert.match(await warning.innerText(), /Durchflussweg.*offen halten/);
    await page.getByText("pump, valve:valve_main", {exact: true}).waitFor();
    await update(true, false, true);
    assert.match(await warning.innerText(), /Quittung/);
    assert.doesNotMatch(await warning.innerText(), /Durchflussweg/);
    for (const allow of [false, true]) {
      await update(allow, false, true, true);
      await page.getByText("interlock", {exact: true}).first().waitFor();
      const advice = await warning.innerText();
      assert.match(advice, /Quittung/);
      assert.equal(advice.includes("Durchflussweg"), !allow);
      await update(allow, true, true, true);
      assert.match(await warning.innerText(), /Pumpenstillstand bestätigt.*zurücksetzen/);
      await update(allow, true, false);
      assert.equal(await warning.count(), 0);
    }
    await update(true, true, true);
    assert.match(await warning.innerText(), /Pumpenstillstand bestätigt/);
    await update(true, true, false);
    assert.equal(await warning.count(), 0);
    assert.deepEqual(await page.evaluate(() => window.calls.filter(c => c.type === "thermotwin/controller")
      .map(c => c.action)), ["commission"]);
  });
});

test("virtual flow sample uses the configured source and the visible simulation clock", async () => {
  await withPanel({language: "de", admin: true, control: true}, async page => {
    await page.getByRole("button", {name: "Aktorprüfung", exact: true}).click();
    await page.getByRole("button", {name: "Virtuelle Anlage in Betrieb nehmen"}).click();
    await page.getByLabel("Pumpenperiode (s)").waitFor();
    await page.evaluate(() => {
      const status = window.data.snapshot.local_control;
      status.now = 25;
      Object.assign(status.profile, {shutdown_behavior: "confirmed_stop", flow_measurement_source: "test-meter",
        flow_measurement_minimum: 0, flow_measurement_maximum: 1, flow_measurement_uncertainty: 0.1,
        flow_measurement_max_age_s: 30, no_flow_operation_allowed: false});
      status.valve_profiles.valve_main.mechanical_feedback = "position";
      const panel = document.querySelector("thermotwin-panel");
      panel.controllerDraft = null;
      panel.accept(structuredClone(window.data), true);
    });
    const settings = JSON.parse(await page.getByLabel("Weitere Pumpen- und Ventilparameter").inputValue());
    assert.equal(settings.valves.valve_main.mechanical_feedback, "position");
    assert.equal(settings.pump.shutdown_behavior, "confirmed_stop");
    assert.equal(settings.pump.no_flow_operation_allowed, false);
    assert.equal(settings.pump.flow_measurement_minimum, 0);
    await page.getByLabel("Virtueller Durchfluss (normiert)").fill("0.6");
    await page.getByRole("button", {name: "Messwert übernehmen"}).click();
    await page.getByRole("button", {name: "Messausfall simulieren"}).click();
    assert.deepEqual(await page.evaluate(() => window.calls.filter(c => c.action === "instruments")
      .map(c => c.payload.signals.flow_measurement)), [{source: "test-meter", observed_at: 25, value: 0.6}, null]);
  });
});

async function withInstallation(language, scenario) {
  await withPanel({language, admin: true, forecastResult: {configured: false, rows: []}}, async page => {
    await startInteractionTrace(page);
    await page.evaluate(() => {
      const panel = document.querySelector("thermotwin-panel");
      const original = panel._hass.callWS.bind(panel._hass);
      window.installationCalls = [];
      const candidates = Object.entries({
        "switch.pump": "pump_command", "switch.valve": "valve_command", "sensor.air": "room_temperature",
        "binary_sensor.window": "window_contact", "sensor.weather": "outdoor_temperature",
      }).map(([entity_id, role]) => ({entity_id, role, roles: [role], name: entity_id, area: "Studio", identity: "id_" + entity_id}));
      window.installationCandidates = candidates;
      window.setup = {status: "idle", revision: 1, configured: false, busy: false};
      panel._hass.callWS = async msg => {
        if (msg.type !== "thermotwin/installation") return original(msg);
        window.installationCalls.push(msg);
        if (msg.action === "suggest") return {...window.setup, candidates};
        if (msg.action === "enroll") window.setup = window.enrolled;
        if (msg.action === "rehearse") return {status: "blocked", scope: "synthetic", site_takeover_authorized: false,
          blockers: [{code: "plan_missing"}], site_blockers: [{code: "model_validation", zone: "a"}]};
        if (msg.action === "start") window.setup = {status: "reading", busy: true, revision: 2, inventory: {
          start: "2026-01-01T00:00Z", signals: {"sensor.air": {status: "ok"}, "sensor.weather": {status: "ok"},
            "binary_sensor.window": {status: "ok"}}}, cutoff: "2026-02-01T00:00Z",
          cursor: "2026-01-05T00:00Z", coverage: {
            "sensor.air": {raw_hours: 93, statistics_hours: 0, missing_hours: 0, held_hours: 3},
            "binary_sensor.window": {raw_hours: 91, statistics_hours: 0, missing_hours: 0, proxy_hours: 5},
            "sensor.weather": {raw_hours: 96, statistics_hours: 0, missing_hours: 0, archive_hours: 12}}};
        if (msg.action === "pause") window.setup = {...window.setup, busy: false, status: "paused", revision: 3};
        if (msg.action === "apply") window.setup = {...window.setup, status: "applied", revision: 5, can_scan: true};
        return structuredClone(window.setup);
      };
    });
    const open = page.getByRole("button", {name: language === "de" ? "Anlage einrichten" : "Set up installation"});
    const dialog = page.locator("dialog.installation");
    await scenario(page, open, dialog);
    assert.deepEqual(await page.evaluate(() => window.calls.filter(c => c.type.includes("automatic"))), []);
  });
}

test("OBSERVE installation confirms identities and ages before scanning and can pause", async () => {
  await withInstallation("de", async (page, open, dialog) => {
    await page.setViewportSize({width: 320, height: 640});
    await page.evaluate(() => {
      const candidates = window.installationCandidates;
      candidates.find(c => c.entity_id === "sensor.air").device_id = "air";
      for (const [entity_id, role, device_id, platform] of [
        ["sensor.reserve", "room_temperature", "wall", "knx"], ["sensor.ppm", "co2", "air", "mqtt"],
      ]) candidates.push({entity_id, role, roles: [role], device_id, platform, name: entity_id,
        area: "Studio", identity: "id_" + entity_id});
    });
    await open.click();
    await dialog.getByText("Zuordnung vorschlagen").click();
    await dialog.getByText("Weiter", {exact: true}).click();
    assert.equal(await dialog.getByLabel("Raumtemperatur").inputValue(), "sensor.air");
    const backup = dialog.getByLabel("Ersatzfühler (optional)");
    assert.equal(await backup.inputValue(), "sensor.reserve");
    await backup.selectOption("sensor.air");
    assert.equal(await backup.evaluate(field => field.validity.customError), true);
    await backup.selectOption("sensor.reserve");
    await dialog.getByLabel("Fläche (m²)").fill("12");
    await dialog.getByLabel("Höhe (m)").fill("2.7");
    await dialog.getByLabel("Rohrlänge (m)").fill("90");
    await dialog.getByText("+ Heizkreis", {exact: true}).click();
    await dialog.getByText("Entfernen", {exact: true}).last().click();
    if (process.env.THERMOTWIN_UI_REPORT) await page.screenshot({path: process.env.THERMOTWIN_UI_REPORT + "/setup.png"});
    assert.equal(await dialog.locator(".comfort-body").evaluate(b => b.scrollWidth <= b.clientWidth), true);
    await dialog.getByText("Weiter", {exact: true}).click();
    await dialog.getByLabel(/sensor\.air/).fill("3600");
    await dialog.getByLabel("sensor.reserve").fill("600");
    assert.equal(await dialog.getByText("Scan starten").isDisabled(), true);
    await dialog.getByRole("checkbox").check();
    await dialog.getByText("Scan starten").click();
    await dialog.getByText("Messabdeckung", {exact: false}).click();
    await dialog.getByText("96 / 0 / 0 h").waitFor();
    await dialog.getByText("93 / 0 / 0 h").waitFor();
    await dialog.getByText("Fortgeschrieben · nur Eingabe 3 h").waitFor();
    await dialog.getByText("Ersatzkontakt (Annahme) 5 h").waitFor();
    await dialog.getByText("Davon als historische Außenquelle genutzt 12 h").waitFor();
    assert.equal(await dialog.locator(".comfort-body").evaluate(b => b.scrollWidth <= b.clientWidth), true);
    await dialog.getByText("Pausieren", {exact: true}).click();
    await dialog.getByText("Scan pausiert").waitFor();
    const calls = await page.evaluate(() => window.installationCalls);
    assert.deepEqual(calls.map(c => c.action), ["get", "suggest", "start", "pause"]);
    assert.equal(calls[2].revision, 1);
    assert.equal(calls[2].payload.confirmed, true);
    assert.equal(calls[2].payload.proposal.zones.zone_1.paths.loop_1.meters, 90);
    assert.equal(calls[2].payload.proposal.zones.zone_1.indoor, "sensor.air");
    assert.equal(calls[2].payload.proposal.zones.zone_1.indoor_backup, "sensor.reserve");
    assert.equal(calls[2].payload.identities["sensor.reserve"], "id_sensor.reserve");
    assert.equal(Object.keys(calls[2].payload.identities).length, 7);
    assert.equal(calls[2].payload.identities["switch.valve"], "id_switch.valve");
    assert.deepEqual(calls[2].payload.ages, {"sensor.air": 3600, "sensor.reserve": 600});
  });
});

test("OBSERVE installation distinguishes held-out evidence and applies only explicit zones", async () => {
  await withInstallation("en", async (page, open, dialog) => {
    await page.setViewportSize({width: 1080, height: 900});
    await page.evaluate(() => {
      const metrics = Object.fromEntries([1, 3, 6, 12, 24].map(h => [h, {test: 240, mae_k: h / 20,
        previous_mae_k: null, persistence_mae_k: h / 24}]));
      const cooling = {train: 108, train_days: 5, params: {cooling_tau_h: 72}, metrics: {1: metrics[1]}};
      window.setup = {status: "review", revision: 4, fresh: true, zones: {a: "Studio", b: "Upper floor"},
        fit: {zones: {a: {status: "tested", metrics, hours: 1050, heating_days: 25},
          b: {status: "insufficient", cooling, metrics: {1: metrics[1]},
            groups: {loop: {reason: "few_heating_days", training_days: 1, test_days: 0}},
            statistics_fit: {status: "tested", hours: 720, heating_days: 11,
              split: {test_start: "2026-01-25T00:00Z"}, metrics, cooling: {...cooling, train: 84, params: null}}}}}};
    });
    await open.click();
    await dialog.getByText("At least one comparison forecast performs better.").waitFor();
    assert.equal(await dialog.locator(".scan-zone").first().locator("tbody tr").count(), 5);
    assert.equal(await dialog.locator("tbody tr").first().locator("td").nth(1).textContent(), "—");
    const upper = dialog.locator(".scan-zone").filter({hasText: "Upper floor"});
    await upper.getByText("Cooling · Time constant 72.00 h").click();
    await upper.getByText(/108 idle hours over 5 training days/).waitFor();
    await upper.getByText("Heating response by valve group").click();
    await upper.getByText(/loop · Too few heating days/).waitFor();
    await upper.getByText("Hourly means · comparison only").click();
    const trial = upper.locator("details").filter({hasText: "Hourly means · comparison only"});
    await trial.getByText("Comparison complete. Cannot be applied.").waitFor();
    await trial.getByText("720 hours · 11 heating days").waitFor();
    await trial.getByText(/Test from/).waitFor();
    await trial.getByText("Cooling · unidentified").click();
    await trial.getByText(/84 idle hours over 5 training days/).waitFor();
    assert.equal(await trial.locator("tbody tr").count(), 5);
    assert.equal(await upper.getByRole("checkbox").count(), 0);
    assert.equal(await dialog.getByRole("checkbox").count(), 2);
    assert.equal(await dialog.getByText("Apply selection").isDisabled(), true);
    if (process.env.THERMOTWIN_UI_REPORT) await page.screenshot({path: process.env.THERMOTWIN_UI_REPORT + "/review.png"});
    const learn = dialog.getByRole("checkbox", {name: /Keep checking forecasts/});
    assert.equal(await learn.isChecked(), false);
    await learn.check();
    await dialog.getByRole("checkbox", {name: "Studio · apply"}).check();
    await dialog.getByText("Apply selection").click();
    await dialog.getByText("Model applied").waitFor();
    assert.deepEqual(await page.evaluate(() => window.installationCalls.at(-1).payload), {confirmed: true, zones: ["a"], learn: true});
    await page.keyboard.press("Escape");
    assert.equal(await dialog.count(), 0);
  });
});

test("OBSERVE installation dry run requires site limits and reports blocked plans without commands", async () => {
  await withInstallation("de", async (page, open, dialog) => {
    await page.evaluate(() => {
      window.setup = {status: "idle", revision: 3, configured: true, can_scan: true, assignment: "version-3",
        assignments: {zones: {a: {name: "Studio", paths: {}, windows: []}}}};
    });
    await open.click();
    await dialog.getByText("Trockenprobe", {exact: true}).click();
    const simulate = dialog.getByText("Virtuell prüfen", {exact: true});
    assert.equal(await simulate.isDisabled(), true);
    await dialog.getByRole("checkbox", {name: "Studio"}).check();
    await simulate.click();
    assert.equal(await page.evaluate(() => window.installationCalls.length), 1);
    const fields = dialog.getByRole("spinbutton");
    for (const [i, value] of [15, 120, 2, 60, 120, 180, 180, 15, 5].entries()) await fields.nth(i).fill(String(value));
    await simulate.click();
    await dialog.getByText("Probe gesperrt").waitFor();
    await dialog.getByText(/Studio.*Modellnachweis/).waitFor();
    const msg = await page.evaluate(() => window.installationCalls.at(-1));
    assert.deepEqual(msg.payload.zones, ["a"]);
    assert.equal(msg.payload.limits.opening_s, 180);
    assert.deepEqual(Object.keys(msg.payload).sort(), ["assignment", "limits", "zones"]);
  });
});

test("OBSERVE installation shows short comfort intervals and their interpolated deviations", async () => {
  const plan = shadowPlanFixture();
  plan.timeline = [{source: "signal", start: "2026-10-25T01:08:00Z", end: "2026-10-25T01:22:00Z",
    minimum_c: 19, nominal_c: 20, maximum_c: 22, nominal_due: false, min_gap_k: .16, nominal_gap_k: 0, max_excess_k: .37}];
  const forecastResult = {configured: true, profile: {schema_version: 2}, rows: [], current: {lab: {name: "Lab", shadow_plan: plan}}};
  await withPanel({language: "de", admin: true, forecastResult}, async page => {
    await startInteractionTrace(page);
    const block = page.locator(".shadow-plan");
    await block.getByText("Passiver SHADOW-Heizplan", {exact: true}).click();
    const view = block.locator(".target-timeline");
    await view.getByText("Zeitgenaue Ziele").click();
    await view.getByText(/interpoliert/).waitFor();
    assert.deepEqual(await view.locator("time").evaluateAll(items => items.map(el => Date.parse(el.dateTime))),
      [Date.parse(plan.timeline[0].start), Date.parse(plan.timeline[0].end)]);
    assert.match(await view.textContent(), /Programm.*0,16 K.*0,37 K/);
  });
});

test("OBSERVE first read retries not_loaded only on a poll without replaying commands", async () => {
  await withPanel({language: "de", admin: true}, async page => {
    const attempts = await page.evaluate(async () => {
      const current = document.querySelector("thermotwin-panel");
      current.remove();
      const testRead = async code => {
        const panel = document.createElement("thermotwin-panel");
        const interval = window.setInterval;
        let poll;
        try {
          window.setInterval = fn => { poll = fn; return 0; };
          document.body.append(panel);
        } finally {
          window.setInterval = interval;
        }
        const calls = [];
        const hass = {locale: {language: "de"}, async callWS(message) {
          calls.push(message.type);
          if (calls.length === 1) throw {code, message: "Initial error"};
          return {mode: "observe", can_admin: false};
        }};
        panel.hass = hass;
        await panel.refreshing;
        panel.hass = hass;
        const before = calls.length;
        poll();
        await panel.refreshing;
        const result = {before, calls, mode: panel.live?.mode ?? null, error: panel.error};
        panel.remove();
        return result;
      };
      return [await testRead("not_loaded"), await testRead("unauthorized")];
    });
    assert.deepEqual(attempts, [
      {before: 1, calls: ["thermotwin/get", "thermotwin/get"], mode: "observe", error: ""},
      {before: 1, calls: ["thermotwin/get"], mode: null, error: "Initial error"},
    ]);
  });
});

test("OBSERVE retained view drops obsolete simulation revision and draft warnings", async () => {
  await withPanel({language: "de", admin: true}, async page => {
    await page.getByRole("navigation").waitFor();
    const status = await page.locator("thermotwin-panel").evaluate(async panel => {
      clearInterval(panel.poll);
      await panel.refreshing;
      const previous = panel.baseRevision;
      panel.draft.rooms[0].name = "Unsaved simulation";
      panel.error = "Obsolete error";
      const call = panel._hass.callWS;
      panel._hass.callWS = async message => {
        if (message.type === "thermotwin/get") return {mode: "observe", can_admin: true};
        if (message.type === "thermotwin/room_forecast") return {configured: false, rows: []};
        return call(message);
      };
      panel.refresh();
      await panel.refreshing;
      return [previous, Boolean(panel.dirty), Boolean(panel.stale), panel.notice.textContent];
    });
    assert.deepEqual(status, [1, false, false, ""]);
    await page.getByRole("heading", {name: "OBSERVE", exact: true}).waitFor();
    assert.equal(await page.getByRole("navigation").count(), 0);
  });
});

test("OBSERVE installation quick start preserves unknown dimensions and reports provisional demand", async () => {
  await withInstallation("de", async (page, open, dialog) => {
    await page.setViewportSize({width: 320, height: 640});
    await page.evaluate(() => {
      window.installationCandidates.push({entity_id: "sensor.knx", name: "KNX", area: "Studio",
        role: "room_temperature", roles: ["room_temperature"], identity: "id_sensor.knx"});
      window.enrolled = {status: "idle", revision: 2, configured: true, can_scan: false, starter: {
        status: "ready", cutoff: "2026-01-05T05:00:00Z", zones: {
          zone_1: {name: "Studio", indoor: 18.7, minutes: 30, reason: "demand", forecasts: {1: 18.6, 3: 18.5},
            model: {status: "learning", source: "provisional_trend", samples: 0, drift_samples: 1,
              gain_k_per_h: 0.65, drift_k_per_h: -0.07, uncertainty: "high", pending: {trend_k: 0.07, tail_hours: 1}}},
        },
      }};
      const panel = document.querySelector("thermotwin-panel");
      const original = panel._hass.callWS;
      panel._hass.callWS = async msg => {
        if (msg.type !== "thermotwin/pilot") return original(msg);
        window.calls.push(msg);
        return {template: {site_id: "<test>"}};
      };
    });
    await open.click();
    assert.equal(await dialog.getByText("PILOT-Vorlage anzeigen").count(), 0);
    await dialog.getByRole("button", {name: "Schnellstart"}).click();
    await dialog.getByLabel("Außentemperatur (optional)").selectOption("");
    await dialog.getByText("Weiter", {exact: true}).click();
    assert.equal(await dialog.getByLabel("Raumtemperatur").inputValue(), "");
    assert.equal(await dialog.getByLabel("Ersatzfühler").inputValue(), "");
    await dialog.getByLabel("Raumtemperatur").selectOption("sensor.air");
    await dialog.getByLabel("Fenster 1 (optional)").selectOption("");
    await dialog.getByText("Weiter", {exact: true}).click();
    assert.doesNotMatch(await dialog.innerText(), /undefined|null m/);
    await dialog.getByLabel(/sensor\.air/).fill("3600");
    const save = dialog.getByRole("button", {name: "Schnellstart bestätigen"});
    assert.equal(await save.isDisabled(), true);
    await dialog.getByRole("checkbox").check();
    await save.click();
    await dialog.getByText("Geschätzter Heizbedarf · 30 min").waitFor();
    assert.match(await dialog.innerText(), /Erster Temperaturtrend 0,07 K/);
    assert.match(await dialog.innerText(), /hohe Unsicherheit/);
    assert.equal(await dialog.getByText("Scan starten").count(), 0);
    assert.equal(await dialog.locator(".comfort-body").evaluate(b => b.scrollWidth <= b.clientWidth), true);
    if (process.env.THERMOTWIN_UI_REPORT) await page.screenshot({path: process.env.THERMOTWIN_UI_REPORT + "/starter.png"});
    const calls = await page.evaluate(() => window.installationCalls);
    assert.deepEqual(calls.map(c => c.action), ["get", "suggest", "enroll"]);
    const {proposal, ages, identities, confirmed} = calls.at(-1).payload;
    assert.equal(confirmed, true);
    assert.equal(proposal.outdoor, null);
    assert.deepEqual(proposal.zones.zone_1, {name: "Studio", indoor: "sensor.air", windows: [],
      area_m2: null, height_m: null, co2: null, paths: {loop_1: {meters: null, own: true}}});
    assert.equal(proposal.circuits.loop_1.length_m, null);
    assert.deepEqual(ages, {"sensor.air": 3600});
    assert.deepEqual(Object.keys(identities).sort(), ["sensor.air", "switch.pump", "switch.valve"]);
    await dialog.getByRole("button", {name: "PILOT-Vorlage anzeigen"}).click();
    await dialog.getByText(/Schutzfunktionen vor Ort/).waitFor();
    assert.equal(await dialog.getByRole("link").getAttribute("download"), "thermotwin_pilot.json");
    assert.deepEqual(JSON.parse(await dialog.locator("pre").textContent()), {site_id: "<test>"});
    assert.deepEqual(await page.evaluate(() => window.calls.filter(c => c.type === "thermotwin/pilot")),
      [{type: "thermotwin/pilot", action: "template"}]);
  });
});

test("OBSERVE starter forecast shows only supplied endpoint estimates and the provisional label", async () => {
  const state = {name: "Studio", quality: ["starter"], provisional: true, mode: "unknown", ventilation: {},
    indoor: 20.5, gaps: [], forecasts: {1: 20.3, 3: 20.1, 24: 19.8}};
  const forecastResult = {configured: true, rows: [], current: {studio: state}};
  await withPanel({language: "en", admin: true, forecastResult}, async page => {
    const card = page.locator("thermotwin-room-forecast .zone");
    await card.getByText(/Quick start/).waitFor();
    const text = await card.innerText();
    assert.match(text, /Provisional/);
    assert.match(text, /24 h forecast/);
    assert.match(text, /19\.8/);
    assert.doesNotMatch(text, /12 h forecast|CO₂|Airing outlook|Room state/);
  });
});

async function withPilot(admin, scenario, language = "en") {
  await withPanel({language, admin, forecastResult: {configured: false, rows: []}}, async page => {
    await startInteractionTrace(page);
    await page.evaluate(async admin => {
      const panel = document.querySelector("thermotwin-panel");
      const original = panel._hass.callWS;
      window.pilotCalls = [];
      window.pilotState = {phase: "idle", safe: true, armed: false, zone: null, remaining_s: 0,
        pause_remaining_s: 0, test_s: 3600, zones: {a: {name: "Studio", minutes: 30}, b: {name: "Hall", minutes: 0}}};
      panel._hass.callWS = async msg => {
        if (msg.type === "thermotwin/get") return {mode: "pilot", can_admin: admin};
        if (msg.type === "thermotwin/installation") return {status: "idle", configured: false, revision: 1};
        if (msg.type !== "thermotwin/pilot") return original(msg);
        window.pilotCalls.push(msg);
        if (msg.action === "resume_automatic") delete window.pilotState.manual_zones[msg.zone];
        if (msg.action === "stop") {
          if (window.failStop) throw Error("offline");
          window.pilotState = {...window.pilotState, phase: "idle", zone: null, armed: false, safe: true, pause_remaining_s: 60};
        }
        if (msg.action.startsWith("arm_")) {
          window.pilotState = {...window.pilotState, phase: "armed", zone: msg.zone, armed: true, safe: false, remaining_s: 60};
          if (window.holdArm) {
            const stale = structuredClone(window.pilotState);
            await new Promise(resolve => { window.completeArm = resolve; });
            return stale;
          }
        }
        return structuredClone(window.pilotState);
      };
      await panel.refreshing;
      panel.refresh();
      await panel.refreshing;
    }, admin);
    await page.getByText(language === "de" ? "PILOT · Reale Ausgänge" : "PILOT · Physical outputs", {exact: true}).waitFor();
    await scenario(page);
  });
}

test("PILOT confirms each physical pulse, waits for local enable and never replays requests", async () => {
  await withPilot(true, async page => {
    await page.setViewportSize({width: 320, height: 680});
    const zone = page.getByLabel("Approved zone");
    const test = page.getByRole("button", {name: /Test pulse/});
    const heat = page.getByRole("button", {name: /Planned pulse/});
    const stop = page.getByRole("button", {name: "Cancel pulse", exact: true});
    const style = button => button.evaluate(el => {
      const {backgroundColor, color, fontWeight} = getComputedStyle(el);
      return {backgroundColor, color, fontWeight};
    });
    assert.deepEqual(await style(stop), await style(test));
    assert.ok((await stop.boundingBox()).height >= 46);
    assert.equal(await page.getByText(/Physical control is disabled/).count(), 0);
    assert.equal(await test.isDisabled(), true);
    await zone.selectOption("b");
    assert.equal(await heat.isDisabled(), true);
    await zone.selectOption("a");
    await page.getByText(/from OFF to ON/).waitFor();
    assert.equal(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth), true);
    if (process.env.THERMOTWIN_UI_REPORT) await page.screenshot({path: process.env.THERMOTWIN_UI_REPORT + "/pilot.png"});
    const confirm = async (button, accept, duration) => {
      const prompt = page.waitForEvent("dialog");
      const click = button.click();
      const dialog = await prompt;
      const message = dialog.message();
      await (accept ? dialog.accept() : dialog.dismiss());
      await click;
      assert.match(message, /physical pump and valves/);
      assert.match(message, /Studio/);
      assert.match(message, duration);
    };
    await confirm(test, false, /3,600 s/);
    await confirm(test, true, /3,600 s/);
    await page.getByText(/Waiting for local enable/).waitFor();
    assert.equal(await heat.isDisabled(), true);
    await stop.click();
    await page.getByText(/Pause 60 s/).waitFor();
    assert.equal(await test.isDisabled(), true);
    await page.evaluate(async () => {
      window.pilotState.pause_remaining_s = 0;
      window.holdArm = true;
      await document.querySelector("thermotwin-panel").pilotRequest("status");
    });
    await confirm(heat, true, /30 min/);
    await stop.click();
    await page.evaluate(() => window.completeArm());
    await page.getByText(/No active pulse.*Pause 60 s/).waitFor();
    assert.deepEqual(await page.evaluate(() => window.pilotCalls.map(({type, ...c}) => c)), [
      {action: "status"}, {action: "arm_test", zone: "a", confirmed: true, duration_s: 3600}, {action: "stop"},
      {action: "status"}, {action: "arm_heat", zone: "a", confirmed: true, duration_s: 1800}, {action: "stop"},
    ]);
  });
});

test("PILOT keeps stop accessible on setup and surfaces unconfirmed stops", async () => {
  await withPilot(true, async page => {
    await page.getByRole("button", {name: "Set up installation"}).click();
    const dialog = page.locator("dialog.installation");
    await dialog.getByText(/End PILOT and switch to OBSERVE/).waitFor();
    assert.equal(await dialog.getByRole("button", {name: "Quick start"}).count(), 0);
    assert.equal(await page.getByRole("button", {name: "Save binding"}).count(), 0);
    await page.evaluate(() => { window.failStop = true; });
    await dialog.getByRole("button", {name: "Cancel pulse", exact: true}).click();
    await dialog.getByText(/Stop unconfirmed/).waitFor();
    await dialog.getByRole("button", {name: "Close"}).click();
    assert.equal(await page.getByRole("button", {name: /Test pulse/}).isDisabled(), true);
    assert.deepEqual(await page.evaluate(() => window.pilotCalls.map(msg => msg.action)), ["status", "stop"]);
  });
  await withPilot(true, async page => {
    await page.setViewportSize({width: 320, height: 680});
    const cancel = page.getByRole("button", {name: "Impuls abbrechen", exact: true});
    await cancel.waitFor();
    if (process.env.THERMOTWIN_UI_REPORT) await page.screenshot({path: process.env.THERMOTWIN_UI_REPORT + "/pilot-de.png"});
    await cancel.focus();
    await page.keyboard.press("Enter");
    assert.deepEqual(await page.evaluate(() => window.pilotCalls.map(msg => msg.action)), ["status", "stop"]);
  }, "de");
  await withPilot(true, async page => {
    await page.evaluate(async () => {
      window.pilotState.manual_zones = {a: "Studio"};
      await document.querySelector("thermotwin-panel").pilotRequest("status");
    });
    await page.getByText("Manuellbetrieb · Studio", {exact: true}).waitFor();
    await page.getByLabel("Freigegebene Zone").selectOption("a");
    assert.equal(await page.getByRole("button", {name: /Testimpuls/}).isDisabled(), true);
    await page.getByRole("button", {name: "Auf Automatik stellen · Studio", exact: true}).click();
    await page.getByText("Manuellbetrieb · Studio", {exact: true}).waitFor({state: "detached"});
    assert.equal(await page.getByRole("button", {name: /Testimpuls/}).isDisabled(), false);
    assert.deepEqual(await page.evaluate(() => window.pilotCalls.at(-1)), {
      type: "thermotwin/pilot", action: "resume_automatic", zone: "a",
    });
  }, "de");
});

test("PILOT non-admin sees the physical mode without commands, status requests or template access", async () => {
  await withPilot(false, async page => {
    assert.equal(await page.getByRole("button").count(), 0);
    assert.deepEqual(await page.evaluate(() => window.pilotCalls), []);
  });
});

test("OBSERVE installation upgrades quick start with fixed identities and applies all verified zones together", async () => {
  await withInstallation("de", async (page, open, dialog) => {
    await page.setViewportSize({width: 320, height: 720});
    await page.evaluate(() => {
      const panel = document.querySelector("thermotwin-panel");
      const original = panel._hass.callWS;
      const profile = {
        status: "idle", revision: 2, configured: true, can_scan: false, assignment: "original",
        starter: {status: "ready", cutoff: null, zones: {}},
        assignments: {
          pump: "switch.pump", outdoor: null, supply: null,
          circuits: {north: {valve: "switch.valve", length_m: null}, south: {valve: "switch.second", length_m: 50}},
          zones: {
            custom: {name: "Studio", indoor: "sensor.air", indoor_backup: "sensor.reserve", windows: [], area_m2: null, height_m: 2.5,
              paths: {north: {own: true, meters: null}}},
            hall: {name: "Flur", indoor: "sensor.hall", windows: ["binary_sensor.window"], area_m2: 12, height_m: 2.4,
              paths: {south: {own: true, meters: 50}}},
          },
        },
      };
      window.setup = profile;
      panel._hass.callWS = async msg => {
        if (msg.type !== "thermotwin/installation") return original(msg);
        if (msg.action === "suggest") {
          const menu = await original(msg);
          for (const [entity_id, role] of [["switch.second", "valve_command"], ["sensor.hall", "room_temperature"],
            ["sensor.reserve", "room_temperature"]]) {
            menu.candidates.push({role, roles: [role], name: entity_id, entity_id, identity: "id_" + entity_id});
          }
          for (const c of menu.candidates) c.bound = c.entity_id !== "sensor.weather";
          return menu;
        }
        if (msg.action === "start") {
          window.setup = {...profile, status: "review", revision: 3, zones: {custom: "Studio", hall: "Flur"},
            fresh: true, fit: {zones: {custom: {status: "tested"}, hall: {status: "insufficient"}}}};
        } else if (msg.action === "discard") window.setup = profile;
        else if (msg.action === "apply") {
          window.setup = {...window.setup, starter: null, status: "applied", revision: 4, can_scan: true};
        } else return original(msg);
        window.installationCalls.push(msg);
        return structuredClone(window.setup);
      };
    });
    await open.click();
    await dialog.getByRole("button", {name: "Zum Vollmodell erweitern"}).click();
    assert.equal(await dialog.getByLabel("Pumpenanforderung").isDisabled(), true);
    await dialog.getByLabel("Konstantdruckstufe der Pumpe").selectOption("1");
    await dialog.getByText("Weiter", {exact: true}).click();
    await dialog.getByLabel("Außentemperatur").selectOption("sensor.weather");
    await dialog.getByText("Weiter", {exact: true}).click();
    assert.equal(await dialog.getByLabel("Zonenname").count(), 2);
    assert.equal(await dialog.getByLabel("Raumtemperatur").first().isDisabled(), true);
    assert.equal(await dialog.getByLabel("Ersatzfühler").first().inputValue(), "sensor.reserve");
    assert.equal(await dialog.getByLabel("Ventilanforderung").last().isDisabled(), true);
    assert.equal(await dialog.getByText(/Zone hinzufügen|Heizkreis hinzufügen|Entfernen|\+ Heizkreis/).count(), 0);
    assert.equal(await dialog.getByLabel("Fläche (m²)").last().inputValue(), "12");
    await dialog.getByLabel("Fläche (m²)").first().fill("17");
    await dialog.getByLabel("Durchfluss Stufe 1").first().fill("81");
    assert.equal(await dialog.getByLabel("Durchfluss Stufe 2").first().inputValue(), "");
    assert.equal(await dialog.getByLabel("Durchfluss Stufe 3").first().inputValue(), "");
    await dialog.getByLabel("Rohrlänge (m)").first().fill("85");
    await dialog.getByLabel("Fenster 1").first().selectOption("binary_sensor.window");
    await dialog.getByText("Weiter", {exact: true}).click();
    await dialog.getByLabel("sensor.weather").fill("3600");
    await dialog.getByRole("checkbox").check();
    await dialog.getByText("Scan starten").click();
    await dialog.getByText(/bis alle Zonen erfolgreich geprüft/).waitFor();
    assert.equal(await dialog.getByRole("button", {name: /übernehmen|PILOT/}).count(), 0);
    const start = await page.evaluate(() => window.installationCalls.at(-1));
    assert.equal(start.action, "start");
    assert.equal(start.payload.assignment, "original");
    assert.equal(start.payload.confirmed, true);
    assert.deepEqual(start.payload.ages, {"sensor.weather": 3600});
    assert.deepEqual(Object.keys(start.payload.proposal.zones), ["custom", "hall"]);
    assert.equal(start.payload.proposal.zones.custom.paths.north.meters, 85);
    assert.equal(start.payload.proposal.zones.custom.indoor_backup, "sensor.reserve");
    assert.equal(start.payload.proposal.pressure_stage, 1);
    assert.deepEqual(start.payload.proposal.circuits.north.flow_by_stage_lph, {"1": 81});
    assert.equal(Object.hasOwn(start.payload.proposal.circuits.north, "flow_lph"), false);
    assert.equal(start.payload.proposal.circuits.south.valve, "switch.second");
    assert.equal(start.payload.identities["sensor.hall"], "id_sensor.hall");
    await page.evaluate(() => { window.review = structuredClone(window.setup); });
    page.once("dialog", d => d.accept());
    await dialog.getByText("Verwerfen", {exact: true}).click();
    await dialog.getByText("Zum Vollmodell erweitern").waitFor();
    await dialog.getByText("Schließen", {exact: true}).click();
    await page.evaluate(() => {
      window.setup = window.review;
      window.setup.fit.zones.hall.status = "tested";
    });
    await open.click();
    const apply = dialog.getByRole("button", {name: "Vollmodell übernehmen"});
    assert.equal(await apply.isDisabled(), true);
    await dialog.getByRole("checkbox", {name: "Alle geprüften Zonen gemeinsam übernehmen"}).check();
    if (process.env.THERMOTWIN_UI_REPORT) await page.screenshot({path: process.env.THERMOTWIN_UI_REPORT + "/upgrade.png"});
    await apply.click();
    await dialog.getByText("Modell übernommen").waitFor();
    assert.deepEqual(await page.evaluate(() => window.installationCalls.at(-1).payload),
      {confirmed: true, zones: ["custom", "hall"], learn: false});
  });
});

test("Forecast editor confirms program loss and keeps the original profile during refresh", async () => {
  const profile = {schema_version: 2, zones: {office: {}, hall: {}}};
  const report = {mode: "OBSERVE", configured: true, profile, rows: []};
  await withPanel({language: "de", admin: true, forecastResult: report}, async page => {
    await startInteractionTrace(page);
    const card = page.locator("thermotwin-room-forecast");
    await card.locator(".observe-mode").waitFor();
    await card.getByText("Lokales Modellprofil (JSON)", {exact: true}).click();
    const input = card.getByRole("textbox", {name: "Lokales Modellprofil (JSON)"});
    const save = card.getByRole("button", {name: "Profil speichern"});
    const writes = () => page.evaluate(() => window.calls.filter(c => Object.hasOwn(c, "profile")));
    const removed = {schema_version: 2, zones: {hall: {}}};
    for (const draft of [null, {...profile, schema_version: 1}, removed]) {
      await input.fill(JSON.stringify(draft));
      const pending = page.waitForEvent("dialog");
      const click = save.click();
      const dialog = await pending;
      const message = dialog.message();
      await dialog.dismiss();
      await click;
      assert.match(message, /Wochenpläne.*Sonderprogramme.*verloren/);
      assert.deepEqual(await writes(), []);
    }
    await card.evaluate(async element => {
      const original = element._hass.callWS;
      element._hass.callWS = async message => {
        const response = await original(message);
        if (!Object.hasOwn(message, "profile")) response.profile.zones.another = {};
        return response;
      };
      await element.refresh();
    });
    assert.deepEqual(JSON.parse(await input.inputValue()), removed);
    page.once("dialog", dialog => dialog.accept());
    await save.click();
    await card.getByText("Profil gespeichert.", {exact: true}).waitFor();
    assert.deepEqual(await writes(), [{type: "thermotwin/room_forecast", profile: removed,
      expected_profile: profile, confirm_program_loss: true}]);
    await card.evaluate(async element => {
      const original = element._hass.callWS;
      element._hass.callWS = async message => ({...await original(message), mode: "PILOT"});
      await element.refresh();
      await element.save();
    });
    await card.getByText(/Freigegebene PILOT-Impulse schalten reale Ausgänge/).waitFor();
    assert.equal(await card.getByText("Lokales Modellprofil (JSON)").isVisible(), false);
    assert.equal((await writes()).length, 1);
  });
});

test("Room identification separates idle exchange from unverified heat input", async () => {
  await withInstallation("de", async (page, open, dialog) => {
    await page.evaluate(() => {
      const room = name => ({name, windows: [], paths: {}});
      const evidence = {idle_candidates: [{}], delay_identified: false};
      const params = {interior_source: "hall", loss_hours: 300, cooling_tau_h: 75,
        heating_gain_k_per_wh_m2: .012, effective_capacity_wh_m2_k: 83, effective_conductance_w_m2_k: 1.1,
        continuation: 0, delay_tau_h: 4};
      window.setup.assignments = {zones: {a: room("Studio"), b: room("Galerie")}};
      window.setup.physics = {result: {through: "2026-03-01T00:00:00Z", zones: {
        a: {comparison: "regression", heating_days: 9, evidence, params, metrics: {}},
        b: {comparison: "insufficient", heating_days: 0, evidence, params: null},
      }}};
    });
    await open.click();
    await dialog.getByText("Studio · Kein gesicherter Vorteil").click();
    await dialog.getByText("Galerie · Zu wenig Nachweise").click();
    await dialog.getByText(/300 Ruhestunden · Außenluft \+ Flur/).waitFor();
    await dialog.getByText(/Nur Nachwärme/).waitFor();
    await dialog.getByText(/Keine geprüfte Heizwirkung/).waitFor();
    assert.equal(await dialog.getByText(/Gesamtleitwert/).count(), 1);
    assert.deepEqual(await page.evaluate(() => window.installationCalls.map(m => m.action)), ["get"]);
  });
});

test("Passive calibration separates configured readings and facade from actuator requests", async () => {
  await withInstallation("de", async (page, open, dialog) => {
    await page.evaluate(() => {
      window.setup.assignments = {zones: {z: {name: "Studio"}}};
      window.setup.physics = {calibration: {scope: "trial", version: 3, stage: 1, versions: [],
        circuits: {loop: {locked: false, configured: 95, count: 0}}, facades: {z: 7.5}}};
    });
    await open.click();
    await dialog.getByText("Durchfluss und Messunsicherheit").click();
    await dialog.getByText(/loop · 95/).click();
    await dialog.getByRole("button", {name: "Sperren", exact: true}).click();
    await page.waitForFunction(() => window.installationCalls.length === 2);
    const calls = await page.evaluate(() => window.installationCalls);
    assert.deepEqual(calls.map(m => m.action), ["get", "calibration"]);
    assert.deepEqual(calls[1].payload, {scope: "trial", version: 3, circuit: "loop", operation: "lock", value: true});
  });
});
