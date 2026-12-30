import {browserSuite} from "../scripts/test_selection/browser.mjs";
import assert from "node:assert/strict";
import {spawn} from "node:child_process";
import {randomBytes} from "node:crypto";
import {once} from "node:events";
import {createServer} from "node:http";
import {createInterface} from "node:readline";
import {after, before, test} from "node:test";

const {chromium} = await import(process.env.HEATING_PLAYWRIGHT_MODULE ?? "playwright");
const root = new URL("../", import.meta.url);
const ownerUsername = "heating_browser_test";
const browser = browserSuite(chromium, before, after);

// Deny non-fixture traffic without using Playwright's HTTP interception, which
// disables Chromium's cache for the HA shell and its dynamically loaded chunks.
const denyProxy = createServer((_request, response) => {
  response.writeHead(403, {"Cache-Control": "no-store"}).end();
});
denyProxy.on("connect", (_request, socket) => {
  socket.end("HTTP/1.1 403 Forbidden\r\nConnection: close\r\n\r\n");
});
before(async () => {
  await once(denyProxy.listen(0, "127.0.0.1"), "listening");
});
after(async () => {
  if (denyProxy.listening) await new Promise(resolve => denyProxy.close(resolve));
});

async function startFixture() {
  const password = randomBytes(18).toString("base64url");
  const child = spawn(process.env.HEATING_HA_PYTHON ?? ".venv/bin/python", ["-m", "scripts.ha_browser_fixture"], {
    cwd: root, env: {...process.env, HEATING_TEST_PASSWORD: password}, stdio: ["ignore", "pipe", "inherit"],
  });
  const lines = createInterface({input: child.stdout});
  const stopped = new Promise(resolve => child.once("close", resolve));
  const stop = async () => {
    if (child.exitCode === null && child.signalCode === null) child.kill("SIGTERM");
    await stopped;
  };
  let timer;
  try {
    const origin = await new Promise((resolve, reject) => {
      timer = setTimeout(() => reject(new Error("Home Assistant fixture startup timed out")), 30000);
      child.once("error", reject);
      child.once("exit", (code, signal) =>
        reject(new Error(`Home Assistant fixture exited with ${signal ?? `status ${code}`}`)));
      lines.on("line", line => {
        const ready = /^HEATING_BROWSER_READY (http:\/\/127\.0\.0\.1:\d+)$/.exec(line);
        if (ready) resolve(ready[1]);
      });
    });
    return {origin, password, stop};
  } catch (error) {
    await stop();
    throw error;
  } finally {
    clearTimeout(timer);
  }
}

async function withFixture(t, scenario) {
  const fixture = await startFixture();
  const contexts = [];
  t.after(async () => {
    try {
      await Promise.all(contexts.map(context => context.close()));
    } finally {
      await fixture.stop();
    }
  });
  const newPage = async options => {
    const context = await browser().newContext({
      locale: "en-US", ...options, serviceWorkers: "block",
      proxy: {
        server: `http://127.0.0.1:${denyProxy.address().port}`,
        // Remove Chromium's implicit bypass for all loopback addresses.
        bypass: `<-loopback>,${new URL(fixture.origin).host}`,
      },
    });
    contexts.push(context);
    context.setDefaultTimeout(15000);
    return context.newPage();
  };
  await scenario({fixture, newPage});
}

const overviewName = /^(Overview|Übersicht)$/;

function browserDiagnostics(page) {
  const entries = [];
  const record = entry => {
    entries.push(entry);
    if (entries.length > 25) entries.shift();
  };
  const localPath = value => {
    try {
      const url = new URL(value);
      return url.hostname === "127.0.0.1" ? url.pathname : null;
    } catch { return null; }
  };
  const safeError = value => String(value)
    .replace(/https?:\/\/[^\s]+/g, url => localPath(url) ?? "[external URL]")
    .replace(/[\w.+/-]{24,}/g, "[redacted]").slice(0, 180);
  const response = event => {
    const path = localPath(event.url());
    if (path && (event.request().isNavigationRequest() || event.status() >= 400
      || /\/custom-panel\.|\/heating-panel\.js$|^\/auth\/token$/.test(path))) {
      record(`${event.status()} ${path}`);
    }
  };
  const failed = request => {
    const path = localPath(request.url());
    if (path) record(`request failed ${path}: ${request.failure().errorText}`);
  };
  const consoleError = message => {
    if (message.type() === "error" && /^Error loading page |Failed to load resource/.test(message.text())) {
      record(`console: ${safeError(message.text())}`);
    }
  };
  const pageError = error => record(`page error: ${safeError(error.message)}`);
  const sockets = new Map();
  const websocket = socket => {
    if (localPath(socket.url()) !== "/api/websocket") return;
    const receive = ({payload}) => {
      let data;
      try { data = JSON.parse(String(payload)); } catch { return; }
      for (const item of Array.isArray(data) ? data : [data]) {
        if (["auth_ok", "auth_invalid", "auth_required"].includes(item?.type)) record(`websocket ${item.type}`);
        if (item?.type === "result" && item.success === false) {
          const code = item.error?.code;
          record(`websocket result error ${typeof code === "string" && /^[a-z_]{1,32}$/.test(code) ? code : "(no code)"}`);
        }
      }
    };
    sockets.set(socket, receive);
    socket.on("framereceived", receive);
  };
  const listeners = [["response", response], ["requestfailed", failed], ["console", consoleError],
    ["pageerror", pageError], ["websocket", websocket]];
  for (const [event, listener] of listeners) page.on(event, listener);
  return {entries, stop() {
    for (const [event, listener] of listeners) page.off(event, listener);
    for (const [socket, listener] of sockets) socket.off("framereceived", listener);
  }};
}

async function loadPanel(page, operation, navigate) {
  const panel = page.locator("thermotwin-panel");
  const diagnostics = browserDiagnostics(page);
  try {
    await navigate();
    // This navigation exists only after the panel has received the authenticated
    // simulation snapshot. The document load and the panel heading precede it.
    await panel.getByRole("navigation").getByRole("button", {name: overviewName}).waitFor({timeout: 30000});
    const ready = await panel.evaluate(el =>
      el._hass?.connected === true && typeof el.live?.snapshot?.publication?.runtime_id === "string");
    assert.ok(ready, "Home Assistant must be connected and have published the simulation");
    return panel;
  } catch (error) {
    const state = await panel.evaluateAll(elements => elements.map(el => ({
      connected: Boolean(el._hass?.connected), live: Boolean(el.live), error: el.error,
    }))).catch(() => []);
    const home = await page.evaluate(() => {
      const app = document.querySelector("home-assistant");
      const main = app?.shadowRoot?.querySelector("home-assistant-main");
      const resolver = main?.shadowRoot?.querySelector("partial-panel-resolver");
      const screen = resolver?.lastElementChild;
      return {present: Boolean(app), connected: Boolean(app?.hass?.connected),
        registered: Boolean(app?.hass?.panels?.thermotwin), userData: Boolean(app?.hass?.userData),
        systemData: Boolean(app?.hass?.systemData), route: app?._route?.path?.split("?")[0],
        resolver: screen?.localName ?? null,
        errorScreen: typeof screen?.error === "string" ? screen.error.slice(0, 120) : null};
    }).catch(() => null);
    const details = {events: diagnostics.entries, home, state};
    throw new Error(`ThermoTwin ${operation} at ${new URL(page.url()).pathname}: ${JSON.stringify(details)}`,
      {cause: error});
  } finally {
    diagnostics.stop();
  }
}

async function signInHome(page, fixture, username = ownerUsername, password = fixture.password) {
  // HA redirects to its login form. Waiting for all resources of the initial
  // document can stall even when the interactive login is already available.
  const response = await page.goto(fixture.origin, {waitUntil: "commit", timeout: 30000});
  assert.ok(response?.ok(), `HA entry page returned HTTP ${response?.status()}`);
  await page.getByLabel(/^(username|benutzername)$/i).fill(username, {timeout: 30000});
  await page.getByLabel(/^(password|passwort)$/i).fill(password);
  await page.getByRole("button", {name: /^(log in|anmelden)$/i}).click();
  await waitForPanelRegistration(page);
}

async function signIn(page, fixture, username, password) {
  return loadPanel(page, "sign-in", async () => {
    // Let HA finish its own login redirect and load the panel registry before
    // entering the custom route. Keep its browser session for the reload checks.
    await signInHome(page, fixture, username, password);
    await page.getByRole("link", {name: "ThermoTwin", exact: true}).click();
  });
}

async function waitForPanelRegistration(page) {
  await page.waitForFunction(() => {
    const hass = document.querySelector("home-assistant")?.hass;
    return hass?.connected && Boolean(hass.panels?.thermotwin);
  }, null, {timeout: 30000});
}

async function reloadPanel(page) {
  await loadPanel(page, "reload", async () => {
    // Reload the HA document within the same authenticated browser session,
    // then reopen the panel through HA's registered navigation.
    await page.goto(new URL("/", page.url()).href);
    await waitForPanelRegistration(page);
    const response = await page.reload();
    assert.ok(response?.ok(), `ThermoTwin reload returned HTTP ${response?.status()}`);
    assert.equal(await page.evaluate(() => performance.getEntriesByType("navigation")[0]?.type), "reload");
    await waitForPanelRegistration(page);
    await page.getByRole("link", {name: "ThermoTwin", exact: true}).click();
  });
}

const thermalModel = /^(Thermal model|Thermisches Modell)$/;
const startObservation = /^(Start passive observation|Passive Beobachtung starten)$/;
const startLearning = /^(Start virtual learning history|Virtuelle Lernhistorie starten)$/;
const learningField = (panel, data) => panel.locator(`[data-learning="${data}"]`);
const learningValue = (panel, data) => learningField(panel, data).innerText();

test("real HA frontend opens the direct ThermoTwin link in an authenticated session", async t => {
  await withFixture(t, async ({fixture, newPage}) => {
    const page = await newPage();
    await signInHome(page, fixture);
    const panel = await loadPanel(page, "direct link", async () => {
      const response = await page.goto(`${fixture.origin}/thermotwin`);
      assert.ok(response?.ok(), `ThermoTwin direct link returned HTTP ${response?.status()}`);
    });
    await panel.getByRole("button", {name: /^(Weekly programs|Wochenprogramme)$/}).waitFor();
  });
});

test("real HA frontend saves weekly comfort, observes virtual data and records heat readings", async t => {
  await withFixture(t, async ({fixture, newPage}) => {
    const page = await newPage({viewport: {width: 1152, height: 900}});
    const panelErrors = [];
    page.on("pageerror", error => {
      if (error.stack?.includes("heating-panel.js")) panelErrors.push(error.stack);
    });
    const panel = await signIn(page, fixture);
    await panel.getByRole("heading", {name: "ThermoTwin", exact: true}).waitFor();
    await panel.getByRole("button", {name: /^(Operations|Betrieb)$/}).click();
    const rawDays = panel.getByLabel(/^(Rohdaten \(Tage\)|Raw data \(days\))$/);
    await rawDays.waitFor();
    assert.equal(await rawDays.inputValue(), "365");
    const download = page.waitForEvent("download");
    await panel.getByRole("button", {name: /^(Pseudonymisierte Diagnose herunterladen|Download pseudonymised diagnostics)$/}).click();
    assert.equal((await download).suggestedFilename(), "thermotwin-diagnostics.json");
    await panel.getByRole("button", {name: /^(Weekly programs|Wochenprogramme)$/}).click();
    const first = panel.getByLabel(/^(Nominal \(°C\)|Nominalwert \(°C\))$/).first();
    assert.equal(await first.inputValue(), "20");
    await first.fill("21");
    await panel.getByRole("button", {name: /^(Review and save changes|Änderungen prüfen und speichern)$/}).click();
    await panel.getByRole("dialog").getByRole("cell", {name: "Hauptraum", exact: true}).waitFor();
    await panel.getByRole("button", {name: /^(Save changes|Änderungen speichern)$/}).click();
    await panel.getByText(/^(Changes saved\.|Änderungen gespeichert\.)$/).waitFor();
    await panel.getByRole("button", {name: /^(Week view|Wochenansicht)$/}).click();
    await panel.getByRole("button", {name: /^(Show week|Woche anzeigen)$/}).click();
    const monday = panel.locator("article").first();
    await monday.getByRole("cell", {name: /^(20[,.]5 \/ 21 \/ 21[,.]3 °C)$/}).waitFor();
    assert.equal(await panel.locator("article").count(), 7);

    await panel.getByRole("button", {name: /^(Heat planning|Wärmeplanung)$/}).click();
    await panel.getByText(/^(Savings not demonstrated|Einsparung nicht nachgewiesen)$/).waitFor();
    await panel.getByRole("combobox", {name: /^(Planning horizon|Planungshorizont)$/}).selectOption("24");
    await panel.getByRole("button", {name: /^(Save planning settings|Planungseinstellungen speichern)$/}).click();
    await panel.locator('[data-planning-revision="1"]').waitFor();
    await panel.getByRole("button", {name: /^(Calculate heat plan|Heizplan berechnen)$/}).click();
    await panel.locator('[data-plan-reason="model_or_actuation_unavailable"]').waitFor();
    assert.equal(await panel.getByRole("button", {name: /^(Apply first sequence|Ersten Impuls übernehmen)$/}).isDisabled(), true);
    await panel.getByRole("heading", {name: /^(Configuration and room matrix|Konfiguration und Raummatrix)$/}).waitFor();
    await panel.getByRole("button", {name: /^(Weekly programs|Wochenprogramme)$/}).click();

    const overview = panel.getByRole("button", {name: overviewName});
    await reloadPanel(page);
    await overview.click();
    await panel.getByLabel(/^(Date and time with offset|Datum und Uhrzeit mit Offset)$/).fill("2026-01-05T07:30:00+01:00");
    await panel.getByRole("button", {name: /^(Show preview|Vorschau anzeigen)$/}).click();
    const preview = panel.locator("section").filter({
      has: page.getByRole("heading", {name: /^(Setpoint preview|Sollwertvorschau)$/}),
    });
    await preview.getByRole("cell", {name: /^(20[,.]5 \/ 21 \/ 21[,.]3 °C)$/}).waitFor();

    await panel.getByRole("button", {name: /^(Weekly programs|Wochenprogramme)$/}).click();
    const draft = panel.getByLabel(/^(Nominal \(°C\)|Nominalwert \(°C\))$/).first();
    await draft.fill("22");
    await panel.getByRole("button", {name: "OBSERVE", exact: true}).click();
    try {
      await panel.getByRole("heading", {name: /^(Data quality|Datenqualität)$/}).waitFor();
    } catch (error) {
      assert.deepEqual(panelErrors, []);
      throw error;
    }
    await panel.getByText(/^(Passive data capture\. Physical control is disabled\.|Passive Datenerfassung\. Physische Steuerung ist deaktiviert\.)$/).waitFor();
    const missingLimit = panel.getByRole("row").filter({hasText: /Maximum reading age missing|Ausfallgrenze fehlt/}).first();
    await missingLimit.getByText(/^(Virtual \(synthetic\)|Virtuell \(synthetisch\))$/).waitFor();
    const entity = await missingLimit.getByRole("cell").first().innerText();
    await missingLimit.getByRole("button", {name: /^(Edit|Bearbeiten) /}).click();
    await panel.getByLabel(/^(Maximum reading age \(s\)|Maximales Messwertalter \(s\))$/).fill("900");
    await panel.getByRole("button", {name: /^(Save binding|Bindung speichern)$/}).click();
    await panel.getByText(/^(Binding saved\.|Bindung gespeichert\.)$/).waitFor();
    const bound = panel.getByRole("row").filter({has: panel.getByRole("cell", {name: entity, exact: true})});
    assert.equal(await bound.getByText(/Maximum reading age missing|Ausfallgrenze fehlt/).count(), 0);

    const meterId = panel.getByLabel(/^(Meter ID|Zählerkennung)$/);
    const measuredAt = panel.getByLabel(/^(Reading time with UTC offset|Messzeit mit UTC-Offset)$/);
    const cumulative = panel.getByLabel(/^(Cumulative reading \(kWh\)|Zählerstand \(kWh\))$/);
    const resolution = panel.getByLabel(/^(Display resolution \(kWh\)|Anzeigeauflösung \(kWh\))$/);
    const saveMeter = panel.getByRole("button", {name: /^(Save reading|Zählerstand speichern)$/});
    await meterId.fill("test-heat-meter");
    await measuredAt.fill("2026-01-05T07:00:00+01:00");
    await cumulative.fill("100.120");
    await resolution.fill("0.001");
    await saveMeter.click();
    await panel.getByRole("cell", {name: /^100[,.]12 kWh$/}).waitFor();
    await measuredAt.fill("2026-01-05T08:00:00+01:00");
    await cumulative.fill("102.470");
    await saveMeter.click();
    await panel.getByRole("cell", {name: /^102[,.]47 kWh$/}).waitFor();
    await panel.getByRole("cell", {name: /^2[,.]35 kWh ± 0[,.]001 kWh$/}).waitFor();
    assert.equal(await panel.getByRole("cell", {name: "test-heat-meter", exact: true}).count(), 3);

    await measuredAt.fill("2026-01-05T09:00:00+01:00");
    await cumulative.fill("4.1");
    await saveMeter.click();
    const resolve = panel.getByRole("button", {name: /^(Resolve discontinuity|Bruch klären)$/});
    await resolve.click();
    assert.equal(await measuredAt.inputValue(), "2026-01-05T08:00:00.000000Z");
    assert.equal(await measuredAt.isDisabled(), true);
    await panel.getByLabel(/^(Reading type|Eintragstyp)$/).selectOption("reset");
    await saveMeter.click();
    await resolve.waitFor({state: "detached"});
    await panel.getByRole("cell", {name: /^2[,.]35 kWh ± 0[,.]001 kWh$/}).waitFor();

    await measuredAt.fill("2026-01-05T08:00:00+01:00");
    await cumulative.fill("102.660");
    await saveMeter.click();
    const review = panel.getByRole("button", {name: /^(Review reading|Ablesung prüfen)$/});
    await review.click();
    assert.equal(await measuredAt.inputValue(), "2026-01-05T07:00:00.000000Z");
    const candidates = panel.getByLabel(/^(Recorded readings|Erfasste Ablesungen)$/);
    const alternate = (await candidates.locator("option").allTextContents()).find(text => /^102[,.]66 kWh/.test(text));
    assert.ok(alternate);
    await candidates.selectOption({label: alternate});
    await panel.getByRole("button", {name: /^(Confirm reading|Ablesung bestätigen)$/}).click();
    await review.waitFor({state: "detached"});
    await panel.getByRole("cell", {name: /^2[,.]54 kWh ± 0[,.]001 kWh$/}).waitFor();

    await panel.getByRole("button", {name: /^(Weekly programs|Wochenprogramme)$/}).click();
    assert.equal(await draft.inputValue(), "22");
    assert.deepEqual(panelErrors, []);
  });
});

test("real HA frontend commissions and exercises the virtual actuator controller", async t => {
  await withFixture(t, async ({fixture, newPage}) => {
    const page = await newPage({viewport: {width: 1152, height: 900}});
    const errors = [];
    page.on("pageerror", error => {
      if (error.stack?.includes("heating-panel.js")) errors.push(error.stack);
    });
    const panel = await signIn(page, fixture);
    const button = name => panel.getByRole("button", {name});
    const text = name => panel.getByText(name, {exact: true});
    await button(/^(Actuator testing|Aktorprüfung)$/).click();
    await button(/^(Commission virtual plant|Virtuelle Anlage in Betrieb nehmen)$/).click();
    await panel.getByRole("heading", {name: /^(Pump and safety profile|Pumpen- und Sicherheitsprofil)$/}).waitFor();
    await panel.getByText(/^(Qualification report|Qualifikationsprotokoll)$/).click();
    await panel.getByText(/"id": "pump_off"/).waitFor();

    const externalPlan = panel.getByLabel(/^(External heating plan|Externer Heizplan)$/);
    await button(/^(Plan template from current state|Planvorlage aus aktuellem Zustand)$/).click();
    const template = JSON.parse(await externalPlan.inputValue());
    assert.equal(typeof template.instance_id, "string");
    assert.equal(typeof template.generation, "number");
    assert.ok(template.groups.length);
    await externalPlan.fill(JSON.stringify({...template, groups: [template.groups[0]]}));
    await button(/^(Submit heating plan|Heizplan einreichen)$/).click();
    await panel.getByText(/^(Actuation journal|Aktorjournal)$/).click();
    await panel.getByText(/"event": "plan_accepted"/).waitFor();

    const contact = panel.getByLabel(/^(Contact ID|Kontaktkennung)$/);
    const windowState = panel.getByLabel(/^(Window contact|Fensterkontakt)$/);
    const setWindow = button(/^(Set window contact|Fensterkontakt setzen)$/);
    await contact.fill("west");
    await windowState.selectOption("true");
    await setWindow.click();
    await panel.getByRole("cell", {name: "opening", exact: true}).waitFor();
    await contact.fill("east");
    await setWindow.click();
    await button(/^(Advance time|Zeit vorspulen)$/).click();
    await panel.getByRole("cell", {name: "short", exact: true}).waitFor();
    await contact.fill("west");
    await windowState.selectOption("false");
    await setWindow.click();
    await button(/^(Advance time|Zeit vorspulen)$/).click();
    await panel.getByRole("cell", {name: "short", exact: true}).waitFor();
    const ventilationSummary = panel.locator("summary")
      .filter({hasText: /^(Ventilation history|Lüftungsverlauf)$/});
    await ventilationSummary.click();
    const ventilationHistory = ventilationSummary.locator("..");
    const short = ventilationHistory.getByRole("row").filter({hasText: /Hauptraum.*(Short ventilation|Kurzlüftung)/});
    await short.getByRole("cell", {name: "110", exact: true}).first().waitFor();
    await ventilationHistory.getByRole("cell", {name: /^west · (Closed|Geschlossen)$/}).waitFor();
    const watchdog = button(/^(Test watchdog cut-out|Ausfallabschaltung prüfen)$/);
    for (let minute = 2; minute < 6; minute++) await button(/^(Advance time|Zeit vorspulen)$/).click();
    await watchdog.click();
    await text(/^(Passed|Bestanden)$/).waitFor();

    const interlock = panel.getByLabel(/^(Plant interlock|Anlagenverriegelung)$/);
    const setSignals = button(/^(Set signals|Signale setzen)$/);
    await interlock.check();
    await setSignals.click();
    await text("FAULT").waitFor();
    await text("hardware_interlock").waitFor();
    await interlock.uncheck();
    await setSignals.click();
    await button(/^(Check and reset fault|Verriegelung prüfen und zurücksetzen)$/).click();
    await text("FAULT").waitFor({state: "detached"});

    const period = panel.getByLabel(/^(Pump period \(s\)|Pumpenperiode \(s\))$/);
    await period.fill("2700");
    await button(/^(Save actuator profile|Aktorprofil speichern)$/).click();
    await page.waitForFunction(el => el.live?.snapshot.local_control?.profile.period_s === 2700,
      await panel.elementHandle());
    const actuator = button(/^(Actuator testing|Aktorprüfung)$/);
    await reloadPanel(page);
    await actuator.click();
    assert.equal(await period.inputValue(), "2700");
    const periodSummary = panel.locator("summary").filter({hasText: /^(Period report|Periodenbilanz)$/});
    await periodSummary.click();
    await periodSummary.locator("..").locator("pre").filter({hasText: /"requested_duty"/}).waitFor();
    const safety = panel.locator("summary").filter({hasText: /^(Virtual plant safety evidence|Schutznachweise der virtuellen Anlage)$/});
    const failureState = panel.getByLabel(/^(Pump failure state verified|Ausfallstellung der Pumpe geprüft)$/);
    const saveProfile = button(/^(Save actuator profile|Aktorprofil speichern)$/);
    await safety.click();
    await failureState.uncheck();
    await saveProfile.click();
    await text("FAULT").waitFor();
    await safety.click();
    assert.equal(await failureState.isChecked(), false);
    await failureState.check();
    await saveProfile.click();
    await button(/^(Check and reset fault|Verriegelung prüfen und zurücksetzen)$/).click();
    await text("FAULT").waitFor({state: "detached"});
    assert.deepEqual(errors, []);
  });
});

test("real HA frontend applies a thermal site profile, archives forecasts and cancels an active M3 trial", {timeout: 60000}, async t => {
  await withFixture(t, async ({fixture, newPage}) => {
    const page = await newPage();
    const errors = [];
    page.on("pageerror", e => { if (e.stack?.includes("heating-panel.js")) errors.push(e.message); });

    let holdIdentification = false;
    let releaseResult;
    const identified = new Promise(resolve => { releaseResult = resolve; });
    await page.routeWebSocket(`${fixture.origin.replace("http:", "ws:")}/api/websocket`, client => {
      const server = client.connectToServer();
      let heldId;
      client.onMessage(message => {
        const request = JSON.parse(String(message));
        if (holdIdentification && request.type === "thermotwin/model" && request.action === "identify") {
          heldId = request.id;
        }
        server.send(message);
      });
      server.onMessage(message => {
        const response = JSON.parse(String(message));
        const batch = Array.isArray(response);
        const items = batch ? response : [response];
        const held = items.find(item => heldId !== undefined && item.id === heldId);
        if (!held) { client.send(message); return; }
        const others = items.filter(item => item !== held);
        if (others.length) client.send(JSON.stringify(batch ? others : others[0]));
        heldId = undefined;
        releaseResult(() => client.send(JSON.stringify(batch ? [held] : held)));
      });
    });

    const panel = await signIn(page, fixture);
    const button = name => panel.getByRole("button", {name});
    const model = button(/^(Thermal model|Thermisches Modell)$/);
    const issue = button(/^(Issue forecast|Prognose ausgeben)$/);
    const cancel = button(/^(Cancel learning trial|Lernversuch abbrechen)$/);
    const identify = button(/^(Test identifiability|Identifizierbarkeit prüfen)$/);
    const site = panel.locator("summary").filter({hasText: /^(Geometry and room links|Geometrie und Raumverbindungen)$/});
    const siteProfile = panel.getByLabel(/^(Site profile \(JSON\)|Standortprofil \(JSON\))$/);
    const recordedSupply = panel.getByLabel(/^(Manual supply setpoint \(°C\)|Manueller Vorlaufsollwert \(°C\))$/);
    const pump = panel.getByText(/^(Virtual plant pump|Pumpe des Prüfstands)$/).locator("..").getByRole("definition");

    await button(/^(Actuator testing|Aktorprüfung)$/).click();
    await button(/^(Commission virtual plant|Virtuelle Anlage in Betrieb nehmen)$/).click();
    await panel.getByLabel(/^(Operating state|Betriebszustand)$/).selectOption("OFF");
    await button(/^(Set operating state|Betriebszustand setzen)$/).click();
    await panel.getByRole("definition").filter({hasText: /^OFF$/}).waitFor();
    await model.click();
    await button(/^(Start passive observation|Passive Beobachtung starten)$/).click();
    await panel.getByRole("heading", {name: /^(State estimate|Zustandsschätzung)$/}).waitFor();

    await site.click();
    await button(/^(Load volume template|Volumenvorlage laden)$/).click();
    const candidate = JSON.parse(await siteProfile.inputValue());
    assert.ok(candidate.rooms.main);
    candidate.rooms.main = {area_m2: 18, height_m: 2.4};
    await siteProfile.fill(JSON.stringify(candidate));
    await button(/^(Apply site profile|Standortprofil übernehmen)$/).click();
    await issue.click();
    await panel.getByRole("cell", {name: "24 h", exact: true}).first().waitFor();
    await panel.getByRole("cell", {name: /^(Provisional, pending empirical site calibration|Vorläufig, ohne empirische Standortkalibrierung)$/}).first().waitFor();
    await panel.getByRole("columnheader", {name: /^(Scheduled preheat|Geplanter Vorheizbeginn)$/}).waitFor();
    await panel.getByRole("columnheader", {name: /^(M1 target interval|M1-Zielabschnitt)$/}).waitFor();
    await panel.getByRole("columnheader", {name: /^(Afterheat peak at the floor|Nachwärmespitze am Boden)$/}).waitFor();
    await panel.getByRole("columnheader", {name: /^(Minimum temperature after ventilation|Mindesttemperatur nach Lüften)$/}).waitFor();
    await panel.getByText(/^(Measured supply temperature|Gemessener Vorlauf)$/).waitFor();
    await panel.getByText(/^(Recorded supply setpoint|Dokumentierter Vorlaufsollwert)$/).waitFor();
    await identify.click();
    await panel.getByRole("row", {name: /^(Single-room plant|Einraum-Anlage)/}).waitFor();
    await panel.getByRole("cell", {name: /^(Not identifiable|Nicht identifizierbar)$/}).first().waitFor();

    await recordedSupply.fill("37");
    // Change the persisted revision independently of the already edited browser form.
    await panel.evaluate(el => el._hass.callWS({type: "thermotwin/model", action: "supply",
      revision: el.live.snapshot.model_lab.revision, payload: {setpoint_c: 36}}));
    await panel.getByText(/^(The model settings changed\.|Die Modelleinstellungen wurden geändert\.)/).waitFor();
    assert.equal(await recordedSupply.inputValue(), "37");
    const saveSupply = button(/^(Record supply setpoint|Vorlaufsollwert dokumentieren)$/);
    assert.equal(await saveSupply.isDisabled(), true);
    await button(/^(Reload current model values|Aktuelle Modellwerte laden)$/).click();
    assert.equal(await recordedSupply.inputValue(), "36");
    await panel.evaluate(async el => {
      for (let quarter = 0; quarter < 2; quarter++) {
        const result = await el._hass.callWS({type: "thermotwin/advance", seconds: 900});
        el.accept(result);
      }
    });

    await panel.getByLabel(/^(Explicitly allow trials|Versuche ausdrücklich erlauben)$/).check();
    const authorized = panel.getByRole("group", {name: /^(Authorized rooms|Freigegebene Räume)$/}).getByRole("checkbox");
    for (const room of await authorized.all()) await room.check();
    await panel.getByLabel(/^(Valve group|Stellgruppe)$/).selectOption("valve_main");
    await button(/^(Authorize trial|Versuch freigeben)$/).click();
    await button(/^(Start trial|Versuch starten)$/).click();
    await panel.getByText(/^(Heating pulse|Heizimpuls)$/).first().waitFor();
    for (let minute = 0; minute < 7; minute++) await button(/^(Advance time|Zeit vorspulen)$/).click();
    await pump.getByText(/^(On|Ein)$/i, {exact: true}).waitFor();

    holdIdentification = true;
    await identify.click();
    const sendOldResult = await identified;
    assert.equal(await identify.isDisabled(), true);
    assert.equal(await cancel.isEnabled(), true);
    await cancel.click();
    await cancel.waitFor({state: "hidden"});
    await pump.getByText(/^(Off|Aus)$/i, {exact: true}).waitFor();
    await panel.getByText(/^(Cancelled by resident|Durch Bewohner beendet)$/).first().waitFor();
    sendOldResult();
    await panel.evaluate(el => new Promise(resolve => {
      const check = () => el.busy ? requestAnimationFrame(check) : resolve();
      check();
    }));
    assert.equal(await cancel.isVisible(), false);
    assert.equal(await panel.evaluate(el => el.live.snapshot.model_lab.trial.current), null);

    await reloadPanel(page);
    await model.click();
    await panel.getByRole("cell", {name: "24 h", exact: true}).first().waitFor();
    await site.click();
    assert.deepEqual(JSON.parse(await siteProfile.inputValue()).rooms.main, {area_m2: 18, height_m: 2.4});
    assert.equal(await panel.evaluate(el => el.live.snapshot.pump_on), false);
    assert.deepEqual(errors, []);
  });
});

test("real HA frontend gates virtual model learning and persists generation settings across clients", {timeout: 180000}, async t => {
  await withFixture(t, async ({fixture, newPage}) => {
    const errors = [];
    async function openPanel(username, password) {
      const page = await newPage();
      page.on("pageerror", e => { if (e.stack?.includes("heating-panel.js")) errors.push(e.message); });
      const panel = await signIn(page, fixture, username, password);
      return {page, panel};
    }

    const names = {
      section: /^(Model adaptation and approval|Modellanpassung und Freigabe)$/,
      settings: /^(Change learning inputs|Datengrundlage ändern)$/,
      offset: /^(Sensor offset \(K\)|Fühlerkorrektur \(K\))$/,
      save: /^(Save learning settings|Lerneinstellungen speichern)$/,
      reload: /^(Reload current learning settings|Aktuelle Lerneinstellungen laden)$/,
    };
    const button = (panel, name) => panel.getByRole("button", {name});
    const settings = panel => panel.locator("summary").filter({hasText: names.settings});
    const offsets = panel => panel.getByLabel(names.offset).first();
    const expectValue = async (item, expected) => {
      await item.evaluate((element, requested) => new Promise(resolve => {
        const check = () => element.value === requested || !element.isConnected ? resolve() : requestAnimationFrame(check);
        check();
      }), expected);
      assert.equal(await item.inputValue(), expected);
    };

    const {page, panel} = await openPanel();
    await button(panel, thermalModel).click();
    await button(panel, startObservation).click();
    await panel.getByRole("heading", {name: names.section}).waitFor();
    // Deliver the first real learning-info response during a physical click. Short
    // automatic work after enable must settle before this browser ordering test.
    await panel.evaluate(el => {
      const transport = el._hass.callWS.bind(el._hass);
      const gate = el.learningInfoTestGate = {transport};
      el._hass.callWS = request => {
        if (request.type === "thermotwin/model" && request.action === "learning_info" && !gate.request) {
          gate.request = request;
          return new Promise(resolve => { gate.deliver = resolve; });
        }
        return transport(request);
      };
    });
    await button(panel, startLearning).click();
    await learningField(panel, "active-id").waitFor();
    const initialActive = await learningValue(panel, "active-id");
    const initialKernel = await learningValue(panel, "kernel");
    const initialGeneration = await learningValue(panel, "generation");
    const promote = button(panel, /^(Promote candidate|Kandidaten befördern)$/);
    assert.equal(await promote.isDisabled(), true);
    assert.equal(await learningValue(panel, "candidate-id"), "—");
    const firstLearningInfo = await panel.evaluate(async el => {
      const gate = el.learningInfoTestGate;
      const deadline = Date.now() + 10000;
      do {
        if (gate.request) {
          const result = await gate.transport(gate.request);
          if (result.report && !result.report.job_running) return result;
        }
        await new Promise(resolve => setTimeout(resolve, 50));
      } while (Date.now() < deadline);
      throw new Error("Initial learning information never became ready");
    });
    const checkFit = button(panel, /^(Check incremental fit|Laufende Anpassung prüfen)$/);
    await checkFit.scrollIntoViewIfNeeded();
    const pressedButton = await checkFit.elementHandle();
    const bounds = await pressedButton.boundingBox();
    await page.mouse.move(bounds.x + bounds.width / 2, bounds.y + bounds.height / 2);
    await page.mouse.down();
    await panel.evaluate(async (el, result) => {
      el.learningInfoTestGate.deliver(result);
      // Let the response handler finish before pointerup, independent of HA timing.
      await new Promise(resolve => requestAnimationFrame(resolve));
      if (!el.learningInfo) throw new Error("The initial learning information was discarded");
    }, firstLearningInfo);
    assert.equal(await pressedButton.evaluate(element => element.isConnected), true,
      "The first learning-info response must preserve the pressed fit button");
    await page.mouse.up();
    await panel.getByText(/^(This generation needs more data to run an assessment|Für die Auswertung fehlen Messdaten dieser Generation)/).waitFor();
    assert.equal(await learningValue(panel, "active-id"), initialActive);
    const rejected = await panel.evaluate(async el => {
      try {
        await el._hass.callWS({type: "thermotwin/model", action: "learning_promote",
          revision: el.modelRevision, payload: {candidate_id: "unknown-candidate"}});
        return null;
      } catch (error) {
        return error.message;
      }
    });
    assert.equal(rejected, "Unknown thermal model candidate");
    assert.equal(await learningValue(panel, "active-id"), initialActive);

    await settings(panel).click();
    await offsets(panel).fill("0.4");
    await button(panel, names.save).click();
    await learningField(panel, "generation").filter({hasNotText: initialGeneration}).waitFor();
    await expectValue(offsets(panel), "0.4");
    const savedGeneration = await learningValue(panel, "generation");
    assert.notEqual(savedGeneration, initialGeneration);
    assert.equal(await learningValue(panel, "kernel"), initialKernel);
    assert.notEqual(await learningValue(panel, "active-id"), initialActive);

    const runtimeId = await panel.evaluate(el => el.live.snapshot.publication.runtime_id);
    const model = button(panel, thermalModel);
    await reloadPanel(page);
    assert.equal(await panel.evaluate(el => el.live.snapshot.publication.runtime_id), runtimeId);
    await model.click();
    await settings(panel).click();
    assert.equal(await learningValue(panel, "generation"), savedGeneration);
    await expectValue(offsets(panel), "0.4");

    const second = await openPanel();
    await button(second.panel, thermalModel).click();
    await settings(second.panel).click();
    await expectValue(offsets(second.panel), "0.4");
    assert.equal(await learningValue(second.panel, "generation"), savedGeneration);
    await offsets(panel).fill("0.7");
    await offsets(second.panel).fill("0.5");
    await button(second.panel, names.save).click();
    await panel.getByText(/^(Learning settings changed in another session|Die Lerneinstellungen wurden in einer anderen Sitzung geändert)/).waitFor();
    assert.equal(await offsets(panel).inputValue(), "0.7");
    assert.equal(await button(panel, names.save).isDisabled(), true);
    await button(panel, names.reload).click();
    await expectValue(offsets(panel), "0.5");
    assert.notEqual(await learningValue(panel, "generation"), savedGeneration);
    assert.equal(await learningValue(panel, "generation"), await learningValue(second.panel, "generation"));
    assert.equal(await learningValue(panel, "active-id"), await learningValue(second.panel, "active-id"));

    const username = "heating_readonly";
    const password = randomBytes(18).toString("base64url");
    await panel.evaluate(async (el, user) => {
      const {user: {id}} = await el._hass.callWS({type: "config/auth/create", name: user.username,
        group_ids: ["system-read-only"]});
      await el._hass.callWS({type: "config/auth_provider/homeassistant/create",
        user_id: id, username: user.username, password: user.password});
    }, {username, password});
    const readOnly = await openPanel(username, password);
    await readOnly.panel.getByRole("heading", {level: 1}).waitFor();
    await readOnly.panel.evaluate(el => new Promise(resolve => {
      const check = () => el.live ? resolve() : requestAnimationFrame(check);
      check();
    }));
    assert.equal(await button(readOnly.panel, thermalModel).count(), 0);
    const outcome = await readOnly.panel.evaluate(async el => {
      try {
        await el._hass.callWS({type: "thermotwin/model", action: "learning_info", revision: 0});
        return null;
      } catch (error) {
        return error.code;
      }
    });
    assert.equal(outcome, "unauthorized");

    assert.deepEqual(errors, []);
  });
});

test("real HA frontend promotes, restores and rolls back an isolated reference model", {timeout: 260000}, async t => {
  await withFixture(t, async ({fixture, newPage}) => {
    const page = await newPage();
    const errors = [];
    page.on("pageerror", e => { if (e.stack?.includes("heating-panel.js")) errors.push(e.message); });
    const panel = await signIn(page, fixture);
    const button = name => panel.getByRole("button", {name});
    await button(thermalModel).click();
    await button(startObservation).click();
    await button(startLearning).click();
    await learningField(panel, "active-id").waitFor();
    const active = await learningValue(panel, "active-id");
    assert.notEqual(active, "—");
    assert.equal(await learningValue(panel, "candidate-id"), "—");

    await panel.locator("summary").filter({hasText: /^(Isolated reference test|Isolierter Referenzlauf)$/}).click();
    await button(/^(Run isolated reference test|Isolierten Referenzlauf starten)$/).click();
    const source = panel.getByText(/^(Isolated reference plant · synthetic|Isolierter Prüfstand · synthetisch)$/);
    // The compute service allows 180 s for the reference run. Allow delivery of
    // the final report before timing out, independently of HA startup and login.
    await source.waitFor({timeout: 190000});
    const result = source.locator("xpath=ancestor::article[1]");
    const decision = result.locator(":scope > dl > div")
      .filter({has: page.getByText(/^(Decision|Entscheidung)$/)}).getByRole("definition");
    assert.match(await decision.innerText(), /^(Passed|Bestanden)$/);
    const promoted = await learningValue(result, "benchmark-promoted");
    const restored = await learningValue(result, "benchmark-restored");
    const rollback = await learningValue(result, "benchmark-rollback");
    assert.notEqual(promoted, "—");
    assert.equal(restored, promoted);
    assert.notEqual(rollback, "—");
    assert.notEqual(rollback, promoted);
    assert.equal(await learningValue(panel, "active-id"), active);
    assert.equal(await learningValue(panel, "candidate-id"), "—");
    assert.deepEqual(errors, []);
  });
});

test("real HA frontend opens OBSERVE after HA reconfigures the existing simulation", async t => {
  await withFixture(t, async ({fixture, newPage}) => {
    const page = await newPage();
    const panel = await signIn(page, fixture);
    await panel.getByRole("button", {name: /^(Weekly programs|Wochenprogramme)$/}).waitFor();
    const result = await panel.evaluate(async el => {
      const hass = el._hass;
      const entries = await hass.callApi("GET", "config/config_entries/entry");
      const entry = entries.find(it => it.domain === "thermotwin");
      const flow = await hass.callApi("POST", "config/config_entries/flow", {
        handler: "thermotwin", entry_id: entry.entry_id,
      });
      const confirmed = await hass.callApi("POST", "config/config_entries/flow/" + flow.flow_id, {});
      return {step: flow.step_id, reason: confirmed.reason};
    });
    assert.deepEqual(result, {step: "reconfigure", reason: "reconfigure_successful"});
    await panel.getByRole("heading", {name: "OBSERVE", exact: true}).waitFor();
    await panel.getByText(/Report window|Auswertungszeitraum/).waitFor();
    assert.equal(await panel.locator(".notice").first().textContent(), "");
    assert.equal(await panel.getByRole("button", {name: /^(Weekly programs|Wochenprogramme)$/}).count(), 0);
    assert.equal(await panel.getByRole("heading", {name: "Simulation", exact: true}).count(), 0);
    assert.equal(await panel.getByLabel(/^(Room|Raum)$/).evaluate(input => input.type), "text");
    const unexpectedControl = await panel.evaluate(async el => {
      try {
        await el._hass.callWS({type: "thermotwin/advance", seconds: 60});
        return "accepted";
      } catch (error) {
        return error.code;
      }
    });
    assert.equal(unexpectedControl, "observe_only");
  });
});
