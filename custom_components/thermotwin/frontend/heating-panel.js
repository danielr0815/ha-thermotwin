import "./room-forecast-card.js";
import {InstallationDialog} from "./installation-dialog.js";

const styles = `
  :host {
    display: block;
    color: var(--primary-text-color, #1d272c);
    background: var(--primary-background-color, #eef2f4);
    min-height: 100%;
    font-family: var(--ha-font-family-body, Roboto, sans-serif);
    --panel-accent: var(--primary-color, #006680);
    --panel-line: var(--divider-color, #cbd4d8);
    --panel-muted: var(--secondary-text-color, #475b65);
    --panel-card: var(--card-background-color, #fff);
    --panel-radius: var(--ha-card-border-radius, 14px);
  }
  *, *::before, *::after { box-sizing: border-box; }
  [hidden] { display: none !important; }
  header {
    min-height: 60px; display: flex; align-items: center; gap: 12px;
    padding: 0 clamp(16px, 4vw, 44px); border-bottom: 1px solid var(--panel-line);
    background: var(--panel-card);
  }
  h1 { font-size: 1.25rem; font-weight: 600; margin: 0; }
  h2 { font-size: 1.25rem; font-weight: 600; margin: 0 0 14px; }
  h3 { font-size: 1rem; margin: 0 0 12px; }
  main { max-width: 1160px; margin: auto; padding: 24px clamp(14px, 4vw, 34px) 48px; }
  nav, .actions, .fields, .weekdays { display: flex; flex-wrap: wrap; align-items: end; gap: 8px; }
  nav { border-bottom: 1px solid var(--panel-line); margin-bottom: 18px; }
  nav button {
    border: 0; border-radius: 0; border-bottom: 3px solid transparent;
    background: transparent; padding: 8px 12px;
  }
  nav button[aria-current="page"] { color: var(--panel-accent); border-color: var(--panel-accent); }
  section, .card {
    min-width: 0; background: var(--panel-card); border: 1px solid var(--panel-line);
    border-radius: var(--panel-radius); padding: clamp(14px, 3vw, 24px); margin: 0 0 14px;
  }
  .card { padding: 14px; }
  .grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(min(100%, 300px), 1fr)); gap: 12px; }
  .grid > * { min-width: 0; }
  button, input, select {
    color: inherit; background: var(--panel-card); font: inherit; border: 1px solid var(--panel-line);
    border-radius: 8px; padding: 8px 10px; min-height: 42px; max-width: 100%;
  }
  button { cursor: pointer; font-weight: 500; }
  button:disabled { cursor: default; opacity: .48; }
  button:not(:disabled):hover { border-color: var(--panel-accent); }
  :focus-visible { outline: 2px solid var(--panel-accent); outline-offset: 2px; }
  .primary { color: var(--text-primary-color, #fff); border-color: var(--panel-accent); background: var(--panel-accent); }
  .danger { color: var(--error-color, #aa2727); }
  .model-stop:has(button:not([hidden])) { position: sticky; inset-block-start: 8px; z-index: 3; margin-block-end: 10px; }
  .model-stop button { border-color: currentColor; font-weight: 600; }
  .fields > label { flex: 1 1 145px; }
  label.field { display: grid; gap: 4px; font-size: .88rem; color: var(--panel-muted); }
  label.field > :is(input, select) { width: 100%; color: var(--primary-text-color, #1d272c); }
  label.check { display: inline-flex; gap: 4px; align-items: center; padding: 0 5px; }
  label.check input { min-height: 0; accent-color: var(--panel-accent); }
  fieldset { margin: 10px 0; border: 1px solid var(--panel-line); border-radius: 8px; padding: 7px; min-width: 0; }
  legend, .hint { color: var(--panel-muted); font-size: .88rem; }
  .hint { margin: 8px 0; }
  .stack { margin-top: 12px; }
  .notice { margin: 0 0 12px; }
  .error { color: var(--error-color, #aa2727); }
  .table { overflow-x: auto; }
  .observe-summary { margin-bottom: 12px; }
  .observe-table td:first-child { overflow-wrap: anywhere; min-width: 10ch; }
  .observe-table button { white-space: nowrap; }
  table { width: 100%; border-collapse: collapse; text-align: start; font-size: .9rem; }
  th, td { padding: 9px 10px; border-bottom: 1px solid var(--panel-line); text-align: start; }
  th { white-space: nowrap; color: var(--panel-muted); font-weight: 500; }
  tr:last-child td { border-bottom: 0; }
  dl { display: flex; flex-wrap: wrap; gap: 10px 24px; margin: 0; }
  dt { color: var(--panel-muted); font-size: .88rem; }
  dd { margin: 3px 0 0; font-weight: 500; }
  dd[data-learning] { overflow-wrap: anywhere; }
  .bar { position: sticky; bottom: 0; margin: 0; padding: 12px; z-index: 1; }
  .bar p { margin: 8px 0 0; }
  dialog.card { color: inherit; max-width: min(660px, calc(100vw - 28px)); margin: auto; }
  dialog::backdrop { background: rgb(0 0 0 / 45%); }
  details > summary { cursor: pointer; margin-block: .8rem; }
  pre { margin: .4rem 0 0; overflow-wrap: anywhere; white-space: pre-wrap; }
  textarea.controller-json { min-height: 7rem; width: 100%; resize: vertical; font: inherit; }
  .observe-title, .comfort-row { display: flex; gap: 8px; align-items: center; justify-content: space-between; }
  .observe-title { flex-wrap: wrap; margin-bottom: 14px; }
  .pilot-bar { position: sticky; inset-block-start: 0; z-index: 4; flex-wrap: wrap; padding: 10px 0;
    background: var(--primary-background-color, #eef2f4); margin-bottom: 12px; }
  .pilot-bar h2 { font-size: 1.1rem; margin: 0; }
  .pilot-stop { min-height: 46px; }
  .pilot-status { font-variant-numeric: tabular-nums; overflow-wrap: anywhere; }
  .comfort-head:has(.pilot-stop) { flex-wrap: wrap; }
  .installation a { color: var(--panel-accent); }
  .observe-title h2, .comfort h2, .comfort h3, .comfort nav { margin: 0; }
  .comfort {
    --pad: clamp(14px, 4vw, 26px);
    --tint: color-mix(in srgb, var(--panel-accent) 14%, var(--panel-card));
    width: min(660px, calc(100vw - 16px)); max-width: none; max-height: 95dvh; margin: auto;
    background: var(--panel-card); color: inherit; border: 0; border-radius: var(--panel-radius);
    padding: 0; font-variant-numeric: tabular-nums; overflow: hidden; overflow-wrap: anywhere;
    box-shadow: 0 12px 48px rgb(0 0 0 / 24%); caret-color: var(--panel-accent);
  }
  .installation .comfort-body { display: flex; flex-direction: column; }
  .installation .comfort-body > * { flex-shrink: 0; }
  .installation .grid { grid-template-columns: repeat(auto-fit, minmax(min(100%, 220px), 1fr)); }
  .installation .scan-zone { padding-top: 16px; border-top: 1px solid var(--panel-line); }
  .installation .scan-zone h3 { font-size: 1rem; }
  .installation .scan-zone:not(.grid) { display: grid; gap: 7px; }
  .installation .comfort-foot > .actions { flex-shrink: 0; max-width: 100%; }
  .installation .comfort-foot > span { flex-basis: 145px; flex-grow: 1; }
  .installation .scan-signals span { overflow-wrap: anywhere; }
  @media (max-width: 430px) {
    .installation .comfort-foot { gap: 4px; }
    .installation .comfort-foot > span { flex-basis: 100%; }
  }
  .installation .scan-zone.grid > .comfort-row:has(h3) { grid-column: 1 / -1; }
  .installation .scan-zone.grid { align-items: end; }
  .installation .scan-zone.grid > .comfort-row:has(select) { flex-wrap: nowrap; align-items: end; }
  .installation .scan-zone.grid > .comfort-row .field { flex: 1; }
  .installation .comfort-row { flex-wrap: wrap; }
  .installation .check { padding: 8px 0; gap: 8px; }
  .installation .check input { width: 18px; height: 18px; flex-shrink: 0; }
  .installation .scan-steps { font-weight: 500; color: var(--panel-muted); font-size: .88rem; }
  .installation progress { width: 100%; height: 10px; accent-color: var(--panel-accent); }
  .installation th, .installation td { text-align: end; padding: 9px 5px; }
  .installation tr > :first-child { text-align: start; white-space: normal; }
  .installation summary { color: var(--panel-accent); }
  .installation .score { font-weight: 600; }
  .installation .scan-signals { display: grid; gap: 8px; }
  .installation .scan-signals div { padding-block: 4px; display: flex; flex-wrap: wrap; justify-content: space-between; gap: 4px; }
  .installation .scan-signals span:first-child { overflow-wrap: anywhere; }
  .installation .scan-signals span:last-child { color: var(--panel-muted); }
  .installation .scan-alert { border-inline-start: 3px solid currentColor; padding-inline-start: 10px; }
  .comfort[open] { display: grid; grid-template-rows: auto minmax(0, 1fr) auto; }
  .comfort-head, .comfort-foot { padding: 10px var(--pad); }
  .comfort-head { border-bottom: 1px solid var(--panel-line); }
  .comfort-foot { border-top: 1px solid var(--panel-line); flex-wrap: wrap; font-size: .88rem; }
  .comfort-foot .actions { margin-inline-start: auto; }
  .comfort-body { display: grid; gap: 13px; padding: 14px var(--pad); overflow: auto; overscroll-behavior: contain; }
  .comfort-body *, .comfort-row > * { min-width: 0; }
  .comfort-body > * { max-width: 100%; }
  .comfort-body > .hint, .comfort-body p { margin: 0; line-height: 1.45; }
  .comfort :is(input, select) { font-size: 1rem; }
  .comfort button { transition: background-color .15s ease-out; }
  .comfort button:not(:disabled, .primary):hover { background-color: var(--tint); }
  .comfort nav { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 0; }
  .comfort nav button { font-size: .94rem; padding: 8px 0; height: 100%; }
  .comfort nav [aria-current] { border-color: var(--panel-accent); font-weight: 600; }
  .comfort .icon { display: inline-grid; place-items: center; width: 42px; border: 0; padding: 0; }
  .comfort .icon svg { width: 22px; height: 22px; }
  .comfort .comfort-now { flex-wrap: wrap; gap: 6px 12px; }
  .comfort-now select { font-weight: 600; }
  .comfort-now .field { flex: 1 1 115px; }
  .comfort-now > div { flex: 1 1 140px; }
  .comfort .comfort-days { display: grid; gap: 4px; grid-template-columns: repeat(7, 1fr); }
  .comfort-days button { padding: 0; font-size: .88rem; }
  .comfort-days [aria-pressed=true] { border-color: var(--panel-accent); background: var(--tint); }
  .comfort .comfort-times { display: grid; gap: 8px; grid-template-columns: minmax(0, 1fr) auto auto; align-items: end; }
  .comfort .comfort-times button { padding-inline: 8px; }
  .comfort-track { position: relative; height: 64px; margin-block: 4px 6px; touch-action: pan-y; }
  .comfort-track .segment {
    position: absolute; top: 0; height: 100%; overflow: hidden; white-space: nowrap; padding: 0;
    background: color-mix(in srgb, var(--panel-muted) 13%, var(--panel-card));
    border: 1px solid var(--panel-card); border-radius: 0; font-weight: 600; container-type: inline-size;
  }
  .comfort-track .segment .short { display: none; }
  @container (max-width: 86px) {
    .comfort-track .segment .long { display: none; }
    .comfort-track .segment .short { display: inline; font-size: .82rem; }
  }
  @container (max-width: 51px) { .comfort-track .segment .short { display: none; } }
  .comfort-track .segment:first-child { border-radius: 10px 0 0 10px; }
  .comfort-track .segment:last-child { border-start-end-radius: 10px; border-end-end-radius: 10px; }
  .comfort-track .segment[aria-pressed=true] {
    background: var(--tint); border: 2px solid var(--panel-accent);
  }
  .comfort-track .handle {
    position: absolute; top: 50%; transform: translate(-50%, -50%); touch-action: none;
    color: var(--primary-text-color, #1d272c); background: transparent; padding: 0; border: none;
    width: 32px; height: 44px; cursor: ew-resize; display: grid; place-items: center; z-index: 1;
  }
  .comfort-track .handle svg {
    width: 27px; height: 27px; background: var(--panel-card); border: 1px solid var(--panel-accent);
    border-radius: 50%; padding: 3px;
  }
  .comfort-track .handle:focus-visible, .comfort-track .handle:active { z-index: 2; }
  .comfort-track .handle:active::after {
    content: attr(aria-valuetext); position: absolute; bottom: 100%; padding: 3px 6px;
    color: var(--primary-text-color, #1d272c); background: var(--panel-card); border: 1px solid var(--panel-line);
    border-radius: 5px; font-size: .85rem;
  }
  .comfort .scale { color: var(--panel-muted); font-size: .78rem; }
  .comfort .comfort-band { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 8px; align-items: end; }
  .comfort-band input { padding-inline: 7px; }
  .comfort-band .nominal input { font-weight: 600; background: var(--tint); }
  .comfort .comfort-fields { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); align-items: end; gap: 10px; }
  .comfort .comfort-days-title { margin-bottom: 6px; font-size: .88rem; color: var(--panel-muted); }
  .comfort details { border-top: 1px solid var(--panel-line); }
  .comfort summary { font-size: .92rem; margin-bottom: 0; }
  .comfort details[open] summary { margin-bottom: 10px; }
  .comfort details .hint { margin-top: 6px; }
  .comfort .comfort-grace { display: grid; gap: 8px; grid-template-columns: repeat(3, minmax(0, 1fr)); align-items: end; }
  .comfort .comfort-switch { user-select: all; font-weight: 500; }
  .comfort .comfort-conflict:not(:empty) { border-inline-start: 3px solid var(--warning-color, #e0a540);
    padding: 6px 12px; line-height: 1.5; font-size: .92rem; white-space: pre-line; }
  .comfort .comfort-note { font-size: .86rem; color: var(--panel-muted); }
  @media (max-width: 440px) {
    .comfort { max-height: calc(100dvh - 12px); }
    .comfort .comfort-now > div { font-size: .88rem; }
    .comfort .comfort-now select { padding-inline: 5px; font-size: .94rem; }
    .comfort-body { gap: 12px; padding-block: 12px; }
    .comfort nav button, .comfort-days button { font-size: .82rem; }
    .comfort .comfort-times { gap: 4px; }
    .comfort .comfort-grace { grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 6px; }
    .comfort .comfort-grace .field:last-child { grid-column: 1/-1; }
    .comfort .comfort-fields input { padding-inline: 4px; }
    .comfort .comfort-band, .comfort .comfort-fields { gap: 5px; }
    .comfort label.field { font-size: .79rem; }
    .comfort .comfort-foot { gap: 6px; }
    .comfort-foot .actions { flex: 1; justify-content: end; gap: 4px; }
    .comfort-foot .actions button { padding-inline: 5px; }
  }
  @media (max-width: 550px) {
    main { padding-top: 14px; }
    nav { gap: 0; }
    nav button { padding: 8px; }
  }
`;

const words = {
  installation: ["Anlage einrichten", "Set up installation"],
  comfort: ["Zonenprogramme", "Zone schedules"], comfortClose: ["Schließen", "Close"],
  comfortWeek: ["Wochenplan", "Weekly plan"], comfortPresets: ["Programme", "Presets"],
  comfortBaseline: ["Lege zuerst im Wochenplan einen Schaltpunkt an und speichere ihn.",
    "Add a switch point to the weekly plan and save it first."],
  comfortRequired: ["Diese Zone benötigt mindestens einen Schaltpunkt.", "This zone requires at least one switch point."],
  comfortManual: ["Manuell", "Manual"], comfortNoZones: ["Lege zuerst eine Luftzone an.", "Set up an air zone first."],
  comfortPreview: ["SHADOW-Vorschau · Keine Heizungssteuerung", "SHADOW preview · No heating control"],
  comfortHourly: ["SHADOW prüft auch kurze Zeitabschnitte. Zwischen den Stundenwerten wird die Temperatur geschätzt.",
    "SHADOW also checks short intervals. Temperatures between hourly estimates are interpolated."],
  comfortUntrained: ["Die Vorgaben werden gespeichert. Für einen Heizplan fehlen noch geprüfte Heizwirkungen.",
    "Settings will be saved. Heating plans require tested heating responses."],
  comfortNow: ["Jetzt", "Now"], comfortEnd: ["Bis", "Until"], comfortReset: ["Beenden", "Stop"],
  comfortRepeat: ["Wiederholen am", "Repeat on"], comfortDay: ["Tag anzeigen", "Show day"],
  comfortPoint: ["Schaltpunkt", "Switch point"], comfortTime: ["Startzeit", "Start time"],
  comfortNext: ["Nächste Startzeit", "Next start time"], comfortGrace: ["Toleranzzeit (min)", "Grace period (min)"],
  comfortNoPoints: ["Noch kein Wochenplan. Füge den ersten Schaltpunkt hinzu.", "Add the first switch point to create a weekly plan."],
  comfortCarry: ["Gilt vom Vortag weiter", "Continues from the previous day"],
  comfortMove: ["Startzeit verschieben", "Move start time"], comfortAdd: ["Hinzufügen", "Add"],
  comfortMin: ["Min. (°C)", "Min (°C)"], comfortNominal: ["Nominal (°C)", "Nominal (°C)"], comfortMax: ["Max. (°C)", "Max (°C)"],
  comfortDefaults: ["Vorgaben für neue Schaltpunkte", "Defaults for new switch points"],
  comfortDefaultsHint: ["Gilt für alle Zonen. Bereits angelegte Punkte bleiben unverändert.",
    "Applies to all zones. Existing points stay unchanged."],
  comfortConflict: ["Hinweis zur Temperaturvorgabe", "Temperature schedule warning"],
  comfortDrop: ["Das Maximum liegt unter dem vorherigen Nominalwert. Der Boden kann noch Wärme abgeben.",
    "The maximum is below the previous nominal temperature. The floor may still release heat."],
  comfortRise: ["Das Minimum liegt über dem vorherigen Maximum. Rechtzeitiges Vorheizen kann die vorherige Grenze überschreiten.",
    "The minimum exceeds the previous maximum. Preheating in time may exceed the earlier limit."],
  comfortBandHint: ["Der Nominalwert verschiebt gesetzte Grenzen. Max. leer lassen für keine Komfortobergrenze.",
    "Changing nominal moves set limits. Leave max blank for no comfort ceiling."],
  comfortBandError: ["Prüfe Min. ≤ Nominal ≤ Max. Alle Werte müssen zwischen 5 und 35 °C liegen.",
    "Check min ≤ nominal ≤ max. All temperatures must be between 5 and 35 °C."],
  comfortOffsetsError: ["Die Abstände müssen zwischen 0 und 30 K liegen.", "Offsets must be between 0 and 30 K."],
  comfortGraceError: ["Gib eine Toleranzzeit von 0 bis 1380 ganzen Minuten an.", "Enter a grace period of 0 to 1380 whole minutes."],
  comfortMode: ["Temperatur", "Temperature"], comfortAbsolute: ["Feste Werte", "Fixed values"],
  comfortDelta: ["Relativ zum Start", "Relative to start"], comfortDeltaK: ["Verschiebung (K)", "Shift (K)"],
  comfortDeltaError: ["Die Verschiebung muss das gesamte Wochenprogramm im Bereich 5 bis 35 °C halten.",
    "The shift must keep the entire weekly plan between 5 and 35 °C."],
  comfortLength: ["Laufzeit", "Timing"], comfortMinutes: ["Dauer (min)", "Duration (min)"],
  comfortDuration: ["Feste Dauer", "Duration"], comfortClock: ["Enduhrzeit", "End time"],
  comfortLengthError: ["Gib 1 bis 10 080 ganze Minuten oder eine Enduhrzeit an.", "Enter 1 to 10,080 whole minutes or an end time."],
  comfortStart: ["Programm starten", "Start preset"], comfortOverride: ["Bis dahin übernehmen", "Apply until then"],
  comfortManualEnd: ["Ende in Ortszeit", "End in local time"],
  comfortEndError: ["Wähle eine eindeutige Ortszeit in der Zukunft. Beachte die Zeitumstellung.",
    "Choose an unambiguous future local time. Check for daylight saving changes."],
  comfortSwitch: ["HA-Schalter", "HA switch"],
  comfortSwitchHint: ["Automationen können diesen Schalter ein- und ausschalten. Bei Ablauf schaltet er automatisch aus.",
    "Automations can turn this switch on and off. It turns off automatically when the preset expires."],
  comfortAfterSave: ["Nach dem Speichern verfügbar.", "Available after saving."],
  comfortRunning: ["Ein Start ersetzt die aktuelle Änderung in dieser Zone. Danach gilt wieder der Wochenplan.",
    "Starting replaces the current change in this zone. The weekly plan resumes afterwards."],
  comfortPresetEmpty: ["Lege ein Programm an, z. B. für eine Party.", "Add a preset, for example for a party."],
  comfortDiscard: ["Ungespeicherte Änderungen verwerfen?", "Discard unsaved changes?"],
  comfortReload: ["Neu laden", "Reload"], comfortSave: ["Speichern", "Save"],
  comfortSaveFirst: ["Speichere das Programm vor dem Start.", "Save the preset before starting it."],
  comfortDeleted: ["Nicht verfügbar", "Unavailable"],
  operations: ["Betrieb", "Operations"],
  storagePolicy: ["Speicher und Aufbewahrung", "Storage and retention"],
  projectSpace: ["Projektkopien", "Project copies"], freeSpace: ["Freier Speicher", "Free space"],
  raw_days: ["Rohdaten (Tage)", "Raw data (days)"], decision_days: ["Entscheidungen (Tage)", "Decisions (days)"],
  quality_days: ["Qualitätsmetriken (Tage)", "Quality metrics (days)"],
  savePolicy: ["Aufbewahrung speichern", "Save retention"],
  shorterPolicy: ["Ich bestätige das Löschen älterer Projektkopien bei verkürzter Frist.", "I confirm deletion of older project copies when shortening retention."],
  safeDiagnostics: ["Pseudonymisierte Diagnose herunterladen", "Download pseudonymised diagnostics"],
  storageError: ["Speicherwartung fehlgeschlagen", "Storage maintenance failed"],
  pilotSite: ["Standortpilot", "Site pilot"],
  pilotState: ["Die Aktoren dieser Installation sind simuliert. Für einen Standortpiloten sind die Prüfung der realen Pumpengruppe, eine Modellfreigabe und ein protokollierter Versuch über mindestens 14 Tage erforderlich.",
    "This installation uses simulated actuators. A site pilot requires verification of the physical pump group, model approval and a documented trial over at least 14 days."],
  learning: ["Modellanpassung und Freigabe", "Model adaptation and approval"],
  learningEnable: ["Virtuelle Lernhistorie starten", "Start virtual learning history"],
  learningSource: ["Datenquelle", "Data source"], learningVirtual: ["Virtuelle Anlage · synthetisch", "Virtual plant · synthetic"],
  learningBenchmarkSource: ["Isolierter Prüfstand · synthetisch", "Isolated reference plant · synthetic"],
  learningGeneration: ["Datengeneration", "Data generation"], learningProfile: ["Qualitätsprofil", "Quality profile"],
  learningActive: ["Aktive Registerversion", "Active registry version"], learningKernel: ["Aktiver thermischer Modellstand", "Active thermal model revision"],
  learningCandidate: ["Kandidat", "Candidate"], learningDays: ["Bestandene Schattentage", "Passed shadow days"],
  learningSamples: ["Gespeicherte Messpunkte", "Stored readings"], learningSpan: ["Erster und letzter Messpunkt", "First and last reading"],
  learningParameters: ["Aktive Parameterfaktoren", "Active parameter factors"],
  learningFit: ["Laufende Anpassung prüfen", "Check incremental fit"], learningFull: ["Vollständige Neuanpassung", "Run full fit"],
  learningReference: ["Isolierten Referenzlauf starten", "Run isolated reference test"],
  learningReferenceHelp: ["Der Referenzlauf verwendet eigene synthetische Prüfdaten und ein eigenes Modellregister. Er dauert etwa eine Minute.",
    "The reference test uses its own synthetic data and model registry. It takes about a minute."],
  learningPromote: ["Kandidaten befördern", "Promote candidate"], learningRollback: ["Modell zurücksetzen", "Roll back model"],
  learningPending: ["Modellberechnung läuft", "Model calculation in progress"],
  learningCancel: ["Modellberechnung abbrechen", "Cancel model calculation"],
  learningCancelling: ["Modellberechnung wird abgebrochen", "Cancelling model calculation"],
  learningCancelled: ["Modellberechnung abgebrochen", "Model calculation cancelled"],
  learningNoCandidate: ["Freigabe wartet auf einen Kandidaten mit bestandenen Zeitblocktests.",
    "Approval requires a candidate that passed its held-out tests."],
  learningNeedShadow: ["Freigabe wartet auf weitere bestandene Schattentage.", "Approval requires more passed shadow days."],
  learningNoHistory: ["Für die Auswertung fehlen Messdaten dieser Generation. Erforderlich sind mindestens 25 Kalendertage.",
    "This generation needs more data to run an assessment. At least 25 calendar days are required."],
  learningDeferred: ["Anpassung zurückgestellt", "Fit deferred"],
  learningAwaitingHoldout: ["Der nächste Endtest braucht mindestens 14 neue Kalendertage.",
    "The next final test needs at least 14 new calendar days."],
  learningIncremental: ["Laufende Anpassung ausgewertet. Für einen Freigabekandidaten ist eine vollständige Neuanpassung erforderlich.",
    "Incremental fit assessed. A full fit is required to nominate a candidate for approval."],
  learningEvaluated: ["Vollständige Neuanpassung ausgewertet", "Full fit assessed"],
  learningStorage: ["Lernhistorie nicht verfügbar", "Learning history unavailable"],
  learningResources: ["Zu wenig Ressourcen für die Anpassung", "Insufficient resources to run the fit"],
  learningFitGroups: ["Parameterherkunft und Anregung", "Parameter provenance and excitation"],
  learningFitSource: ["Parameterquelle", "Parameter source"], learningPrior: ["Eingefrorener Prior", "Frozen prior"],
  learningFixed: ["Konfigurierter Festwert", "Configured fixed value"], learningFitted: ["Aus Trainingsdaten angepasst", "Fitted to training data"],
  learningLackExcitation: ["Zu wenige anregungsreiche Prüftage", "Too few informative test days"],
  learningLackCoverage: ["Zu wenige vollständig belegte Prüftage", "Too few fully evidenced test days"],
  learningLackIndependent: ["Zu wenige unabhängige 24-Stunden-Blöcke", "Too few independent 24-hour blocks"],
  learningNoMaterialGain: ["Gütegewinn gegenüber aktivem Modell zu klein", "Insufficient improvement over the active model"],
  learningBaselineGain: ["Gütegewinn gegenüber bester Baseline zu klein", "Insufficient improvement over the best baseline"],
  learningRegression: ["Fehler gegenüber aktivem Modell gestiegen", "Error increased relative to the active model"],
  learningHighMae: ["Mittlerer Absolutfehler über Grenzwert", "Mean absolute error above limit"],
  learningHighBias: ["Mittlere 3-h-Abweichung über Grenzwert", "Mean 3-hour bias above limit"],
  learningPhaseMissing: ["Heiz- oder Abkühlphase fehlt", "Heating or cooling phase missing"],
  learningFitIneligible: ["Trainings- oder Selektionsnachweis unzureichend", "Insufficient training or selection evidence"],
  learningFallback: ["Rückfallbetrieb erforderlich", "Fallback operation required"],
  learningDrift: ["Aufeinanderfolgende Driftwarnungen", "Consecutive drift warnings"],
  learningBand: ["Faktor Prognoseband", "Forecast band multiplier"],
  learningDecision: ["Entscheidung", "Decision"], learningVersions: ["Freigegebene Versionen", "Approved versions"],
  learningVersion: ["Archivierte Freigabe", "Archived release"], learningReadVersion: ["Freigabedetails laden", "Load release details"],
  learningReleasedAt: ["Freigabezeit", "Approval time"], learningRegisteredAt: ["Aufnahme in die Schattenbeobachtung", "Start of shadow observation"],
  learningReleaseReason: ["Freigabegrund", "Reason for approval"],
  learningQualifiedReason: ["Zeitblocktests und mindestens sieben unabhängige Schattentage bestanden",
    "Passed held-out tests and at least seven independent shadow days"],
  learningVersionCurrent: ["Aktiv", "Active"], learningVersionArchived: ["Archiviert", "Archived"], learningVersionRetired: ["Zurückgezogen", "Retired"],
  learningSoftware: ["Softwarestand", "Software version"], learningStructure: ["Modellstruktur", "Model structure"],
  learningThermalStructure: ["Raumluft, Gebäudemasse, Boden und Heizkreise", "Room air, building mass, floor and heating circuits"],
  learningTopology: ["Thermische Topologieversion", "Thermal topology revision"],
  learningLearnedCount: ["Standortspezifisch gelernte Faktoren", "Site-learned factors"],
  learningSimpler: ["Gleichwertig mit weniger gelernten Faktoren", "Equivalent with fewer learned factors"],
  learningBaseFactor: ["Physikalischer Basiswert nach Auswahlprüfung", "Physical base value after selection"],
  learningFloorCount: ["Bodenknoten", "Floor nodes"], learningZoneCount: ["Räume", "Rooms"], learningCircuitCount: ["Heizkreise", "Heating circuits"],
  learningTraining: ["Training", "Training"], learningSelection: ["Auswahl und Bandkalibrierung", "Selection and band calibration"],
  learningShadow: ["Schattenbeobachtung", "Shadow observation"], learningPeriod: ["Datenblock", "Data block"],
  learningPeriodStart: ["Beginn (UTC)", "Start (UTC)"], learningPeriodEnd: ["Ende (UTC)", "End (UTC)"],
  learningConfig: ["Datengrundlage ändern", "Change learning inputs"],
  learningConfigHelp: ["Änderungen beginnen eine neue Datengeneration. Bestehende Kandidaten benötigen eine neue Prüfung.",
    "Changes start a new data generation. Candidates must be assessed again."],
  learningSave: ["Lerneinstellungen speichern", "Save learning settings"],
  learningReload: ["Aktuelle Lerneinstellungen laden", "Reload current learning settings"],
  learningStale: ["Die Lerneinstellungen wurden in einer anderen Sitzung geändert. Lade die aktuellen Werte vor dem Speichern.",
    "Learning settings changed in another session. Load the current values before saving."],
  learningRoomUse: ["Raumnutzung", "Room use"], learningOffset: ["Fühlerkorrektur (K)", "Sensor offset (K)"],
  learningHeat: ["Wärmeeintrag (Faktor)", "Heating (factor)"], learningLoss: ["Wärmeverlust (Faktor)", "Heat loss (factor)"],
  learningEvaluation: ["Vergleich auf zurückgehaltenen Daten", "Comparison on held-out data"],
  learningEnd: ["Endtest", "Final test"], learningReferenceSet: ["Referenzdaten", "Reference data"],
  learningPass: ["Bestanden", "Passed"], learningFail: ["Gesperrt", "Blocked"],
  learningWeightedMae: ["Gewichteter MAE 1/3/6 h (K)", "Weighted MAE at 1/3/6 h (K)"],
  learningCompared: ["Vergleichsmodell", "Comparison model"], learningPersistence: ["Temperaturpersistenz", "Temperature persistence"],
  learningInertia: ["Träges Heiz-/Abkühlmodell", "First-order heating and cooling"],
  learningIndependent: ["Unabhängige 24-h-Blöcke", "Independent 24-hour blocks"],
  learningGain: ["Vorsprung vor bester Baseline", "Improvement over best baseline"],
  learningCoverage: ["Abdeckung des empirischen Residuenbands", "Empirical residual band coverage"], learningReasons: ["Sperrgründe", "Reasons for blocking"],
  learningBenchmark: ["Isolierter Referenzlauf", "Isolated reference test"], learningDriftFound: ["Strukturwechsel erkannt", "Structural change detected"],
  learningApprovedExample: ["Beförderte Prüfstandsversion", "Promoted reference version"],
  learningRestoredExample: ["Nach Neustart geladene Prüfstandsversion", "Reference version restored after restart"],
  learningRolledBack: ["Rücksetzversion", "Rollback version"],
  model: ["Thermisches Modell", "Thermal model"], modelEnable: ["Passive Beobachtung starten", "Start passive observation"],
  modelSite: ["Geometrie und Raumverbindungen", "Geometry and room links"],
  modelSaveSite: ["Standortprofil übernehmen", "Apply site profile"], modelSiteTemplate: ["Volumenvorlage laden", "Load volume template"],
  modelSiteJSON: ["Standortprofil (JSON)", "Site profile (JSON)"], modelMinimumArrival: ["Erreichen der Untergrenze", "Minimum arrival"],
  modelNominalArrival: ["Erreichen des Nominalziels", "Nominal arrival"], modelDeadline: ["Nominale Frist", "Nominal deadline"],
  modelNoLimit: ["offen", "open"], modelScope: ["Virtueller Prüfstand", "Virtual test plant"], modelEstimate: ["Zustandsschätzung", "State estimate"],
  modelForecast: ["Freie Temperaturprognose", "Free temperature forecast"], modelIssue: ["Prognose ausgeben", "Issue forecast"],
  modelHorizon: ["Horizont", "Horizon"], modelBand: ["Prognoseband (°C)", "Forecast band (°C)"],
  modelExpected: ["Prognose (°C)", "Forecast (°C)"], modelCutoff: ["Datenstand", "Data cutoff"],
  modelOrigin: ["Ausgabezeit", "Issue time"], modelFloor: ["Geschätzter Boden (°C)", "Estimated floor (°C)"],
  modelAir: ["Geschätzte Luft (°C)", "Estimated air (°C)"], modelSigma: ["Unsicherheit Luft (K)", "Air uncertainty (K)"],
  modelVersion: ["Modellversion", "Model version"], modelGraph: ["Raumgraph und Parameter", "Room graph and parameters"],
  modelGraphLoad: ["Modellbericht laden", "Load model report"], modelFit: ["Identifizierbarkeit prüfen", "Test identifiability"],
  modelTimeline: ["Komfort und Nachwärme", "Comfort and afterheat"], modelDiagnostics: ["Modellbericht", "Model report"],
  modelTrial: ["Lernversuch", "Learning trial"], modelAllow: ["Versuch freigeben", "Authorize trial"],
  modelEnabled: ["Versuche ausdrücklich erlauben", "Explicitly allow trials"], modelBegin: ["Versuch starten", "Start trial"],
  modelAbort: ["Lernversuch abbrechen", "Cancel learning trial"], modelRooms: ["Freigegebene Räume", "Authorized rooms"],
  modelFrom: ["Täglich von", "Daily start"], modelUntil: ["Täglich bis", "Daily end"],
  modelDaily: ["Versuche pro Tag", "Trials per day"], modelMaxPulse: ["Maximale Pulsdauer (s)", "Maximum pulse duration (s)"],
  modelMinC: ["Untere Versuchsgrenze (°C)", "Lower trial limit (°C)"], modelMaxC: ["Obere Versuchsgrenze (°C)", "Upper trial limit (°C)"],
  modelTrialGroup: ["Stellgruppe", "Valve group"], modelArchive: ["OBSERVE-Daten abspielen", "Replay OBSERVE data"],
  modelSetpoint: ["Manueller Vorlaufsollwert (°C)", "Manual supply setpoint (°C)"], modelSetSupply: ["Vorlaufsollwert dokumentieren", "Record supply setpoint"],
  modelMeasuredSupply: ["Gemessener Vorlauf", "Measured supply temperature"],
  modelRecordedSupply: ["Dokumentierter Vorlaufsollwert", "Recorded supply setpoint"],
  modelQuality: ["Schätzgüte", "Estimate quality"], modelEstimated: ["Laufende Schätzung", "Current estimate"],
  modelDegraded: ["Eingeschränkte Schätzung", "Degraded estimate"], modelUnavailable: ["Schätzung nicht verfügbar", "Estimate unavailable"],
  modelDisturbances: ["Störungen und Datenlücken", "Disturbances and data gaps"],
  modelGap: ["Lücke bei Raumtemperaturen", "Room temperature readings missing"],
  modelVentilationDrop: ["Temperaturabfall durch Lüften", "Temperature drop during ventilation"],
  modelSensorSuspect: ["Mögliche Fühlerabweichung oder örtliche Störung", "Possible sensor offset or local disturbance"],
  modelSupplyChange: ["Vorlaufänderung erkannt", "Supply temperature change detected"],
  modelCouplingChange: ["Raumkopplung möglicherweise verändert", "Room coupling may have changed"],
  modelCommonJump: ["Gleichzeitiger Messsprung oder gemeinsame Störung", "Simultaneous reading jump or common disturbance"],
  modelColdStart: ["Einlauf mit ungemessenem Boden und Gebäudemasse", "Initialization with unmeasured floor and building mass"],
  modelRegime: ["Thermische Phase", "Thermal phase"], modelAfterheat: ["Nachwärme", "Afterheat"],
  modelCoolingDown: ["Abkühlen", "Cooling down"], modelUnknownDisturbance: ["Unbekannte Störung", "Unknown disturbance"],
  modelWindowOpen: ["Fenster offen", "Window open"], modelWindowState: ["Lüften und Erholung", "Ventilation and recovery"],
  modelPreheat: ["Geplanter Vorheizbeginn", "Scheduled preheat"], modelCoasting: ["Auslauf möglich", "Coasting available"],
  modelStoredHeat: ["Wärme im Boden", "Heat stored in floor"],
  modelNotReached: ["Im Prognosezeitraum offen", "Unresolved within forecast"],
  modelTargetInterval: ["M1-Zielabschnitt", "M1 target interval"], modelMinimumRequired: ["Mindestziel gilt ab", "Minimum applies from"],
  modelTargetUncertainty: ["Temperaturband ± K", "Temperature band ± K"],
  modelTargetRise: ["Zielanhebung", "Target increase"], modelTargetLower: ["Zielabsenkung", "Target decrease"],
  modelTargetBandChange: ["Zielband ändert sich", "Target band changes"],
  modelThermalPhases: ["Nachwärme, Auslauf und Lüftungserholung", "Afterheat, coasting and ventilation recovery"],
  modelAfterheatPeak: ["Nachwärmespitze am Boden", "Afterheat peak at the floor"],
  modelAfterheatEnd: ["Ende der Nachwärme", "End of afterheat"], modelCoastStart: ["Beginn des Auslaufs", "Start of coasting"],
  modelVentRecovery: ["Mindesttemperatur nach Lüften", "Minimum temperature after ventilation"],
  modelControllerRecoveryEnd: ["Ende der Regler-Erholungszeit", "End of controller recovery period"],
  modelPhaseUntil: ["Bis", "Until"], modelTimelineGrid: ["Rechenraster (Minuten)", "Calculation interval (minutes)"],
  modelNoHeatTransition: ["Kein freigegebener Heizbeginn vor Ziel oder Frist", "No authorized heat start before the target or deadline"],
  modelTransitionConflict: ["Zielbänder kollidieren", "Target bands conflict"],
  modelExternalHeatUnknown: ["Externe Heizphase unbekannt", "External heating phase unknown"],
  modelTargetBelowLower: ["Unteres Band erreicht das Ziel im Abschnitt nicht", "The lower band does not reach the target in this interval"],
  modelTargetNotSupported: ["Zielerreichung im Abschnitt nicht belegt", "Target attainment is unresolved in this interval"],
  modelCoastNotCertain: ["Temperaturerhalt bis zur Absenkung offen", "Temperature through the setback remains unresolved"],
  modelCoastBeyond: ["Absenkung außerhalb der Prognose", "Setback falls outside the forecast"],
  modelCoastHeatPersists: ["Freigegebene Wärme bis zur Absenkung", "Authorized heating continues until the setback"],
  modelPeakUnbounded: ["Nachwärmespitze zeitlich nicht eingegrenzt", "Time of the afterheat peak remains unresolved"],
  modelHeatEndUnconfirmed: ["Ende der Wärmeabgabe offen", "End of heat release remains unresolved"],
  modelHeatContinues: ["Heizende außerhalb der Prognose", "Heating ends beyond the forecast"],
  modelWindowCloseUnknown: ["Schließzeit des Fensters unbekannt", "Window closing time unknown"],
  modelWindowStateUnknown: ["Fensterzustand unbekannt", "Window state unknown"],
  modelBandBasis: ["Bandherkunft", "Band basis"], modelEmpirical: ["Mit empirischen Fehlern kalibriert", "Calibrated using empirical errors"],
  modelProvisional: ["Vorläufig, ohne empirische Standortkalibrierung", "Provisional, pending empirical site calibration"],
  modelWeatherBasis: ["Wetterbasis", "Weather basis"], modelWeatherMissing: ["Annahmen ohne Wetterdaten", "Model assumptions with weather missing"],
  modelWeatherPersistence: ["Letzte Außentemperatur fortgeschrieben", "Latest outdoor temperature held"],
  modelWeatherArchive: ["Archivierte Wetterprognose", "Archived weather forecast"],
  modelWeatherPartial: ["Archivprognose mit Lücken", "Archived forecast with gaps"],
  modelValidation: ["Validierung mit unabhängigen virtuellen Anlagen", "Validation with independent virtual plants"],
  modelPlant: ["Virtuelle Anlage", "Virtual plant"], modelSingleRoom: ["Einraum-Anlage", "Single-room plant"],
  modelCoupledRooms: ["Gekoppelte Räume", "Coupled rooms"], modelMae: ["MAE im Prüfblock (K)", "Holdout MAE (K)"],
  modelReferenceMae: ["Referenz-MAE (K)", "Reference MAE (K)"], modelSamples: ["Prüfwerte", "Verification readings"],
  modelIdentifiability: ["Gemeinsam geschaltete Kreise", "Circuits operated together"], modelGroup: ["Parametergruppe", "Parameter group"],
  modelParameterClass: ["Identifizierbarkeit", "Identifiability"],
  modelIdentified: ["Identifizierbar", "Identifiable"], modelWeak: ["Schwach identifizierbar", "Weakly identifiable"],
  modelUnidentified: ["Nicht identifizierbar", "Not identifiable"], modelRelative: ["Relative Temperaturwirkung", "Relative temperature effect"],
  modelReplayMetrics: ["Güte der archivierten Prognosen", "Archived forecast verification"],
  modelDraftStale: ["Die Modelleinstellungen wurden geändert. Lade die aktuellen Werte vor dem Speichern.", "The model settings changed. Reload current values before saving."],
  modelReloadDrafts: ["Aktuelle Modellwerte laden", "Reload current model values"],
  modelStopping: ["Versuch wird abgebrochen", "Cancelling trial"], modelResidentCancelled: ["Durch Bewohner beendet", "Cancelled by resident"],
  modelTrialPump: ["Pumpe des Prüfstands", "Virtual plant pump"],
  modelPolicySaved: ["Freigabe gespeichert", "Authorization saved"], modelReplaySource: ["Datenquelle", "Replay source"],
  modelStartUtc: ["Beginn (UTC)", "Start (UTC)"], modelEndUtc: ["Ende (UTC)", "End (UTC)"],
  modelMeasured: ["Beobachtete HA-Daten", "Observed HA data"], modelSynthetic: ["Simulierte HA-Daten", "Simulated HA data"],
  modelReplaying: ["Verlauf auswerten", "Evaluate history"], modelForecastHint: ["Szenario ohne weitere Wärmezufuhr. Alle Zeiten beziehen sich auf die Uhr des Prüfstands.", "Scenario without further heat input. All times use the virtual plant clock."],
  modelCommittedForecast: ["Prognose mit bereits freigegebenem Heizplan. Nach dessen Ende wird keine weitere Wärme angefordert. Zeiten laut Prüfstandsuhr.", "Forecast with the existing authorized heating plan. No further heat is requested after it ends. Times use the virtual plant clock."],
  modelArchivedForecast: ["Archivierte Prognose mit dem Modell- und Planstand ihrer Ausgabezeit.", "Archived forecast using the model and plan at its issue time."],
  modelSupersededForecast: ["Der Prüfstand wurde inzwischen aktualisiert. Gib eine neue Prognose aus oder lade das Archiv.", "The virtual plant changed. Issue a new forecast or load the archive."],
  modelTrialHint: ["Vor dem Start die virtuelle Anlage unter Aktorprüfung in Betrieb nehmen und auf OFF stellen.", "Before starting, commission the virtual plant in Actuator testing and select OFF."],
  modelPhase: ["Versuchsphase", "Trial phase"], modelPassive: ["Passiv", "Passive"],
  modelHeating: ["Heizimpuls", "Heating pulse"], modelCooling: ["Abkühlbeobachtung", "Cooling observation"],

  title: ["ThermoTwin", "ThermoTwin"],
  planning: ["Wärmeplanung", "Heat planning"], planRun: ["Heizplan berechnen", "Calculate heat plan"],
  planLoad: ["Planungsstand laden", "Load planning status"], planApply: ["Ersten Impuls übernehmen", "Apply first sequence"],
  planShadow: ["Schattenbetrieb · Modellfreigabe ausstehend", "Shadow mode · model approval pending"],
  planQualified: ["Freigegebenes Simulationsmodell", "Approved simulation model"],
  planPrerequisites: ["Für die Vorschau unter Aktorprüfung die virtuelle Anlage in Betrieb nehmen und unter Thermisches Modell die Beobachtung starten.", "To preview, commission the virtual plant in Actuator testing and start observation in Thermal model."],
  planEnabled: ["Wiederkehrende Planung", "Recurring planning"], planWindow: ["Planungshorizont", "Planning horizon"],
  planLearn: ["Lüftungsmuster lernen", "Learn ventilation patterns"], planAnticipate: ["Geprüften Lüftungsvorgriff nutzen", "Use validated ventilation anticipation"],
  planSave: ["Planungseinstellungen speichern", "Save planning settings"], planEnergy: ["Energie und Vergleich", "Energy and comparison"],
  planAir: ["Luftqualität und Lüftung", "Air quality and ventilation"], planPower: ["Geschätzte Pumpenleistung (W)", "Estimated pump power (W)"],
  planSeq: ["Geplante Heizperioden", "Planned heating periods"], planMissing: ["Einsparung nicht nachgewiesen", "Savings not demonstrated"],
  planSaving: ["Vergleichbare Wärmeeinsparung", "Comparable heat savings"], planRoom: ["Komfortprognose", "Comfort forecast"],
  planMinGap: ["Größte Mindestunterschreitung", "Largest minimum shortfall"], planNomGap: ["Größte Nominalunterschreitung", "Largest nominal shortfall"],
  planDuty: ["Ausführbarer Anteil", "Feasible duty"], planRequest: ["Angeforderter Anteil", "Requested duty"],
  planObserved: ["Messwert", "Observation"], planUnit: ["Einheit", "Unit"], planTechnical: ["Rechennachweis", "Calculation details"],
  planStale: ["Der Prüfstand hat sich geändert. Für die Übernahme neu berechnen.", "The plant has changed. Recalculate before applying."],
  planNotification: ["Hinweiskanal", "Notification channel"], planPeriod: ["Periode (UTC)", "Period (UTC)"],
  planAirHistory: ["Bestätigte Lüftungsepisoden", "Confirmed ventilation episodes"],
  planBudget: ["Rechenzeit (s)", "Compute budget (s)"], planSettingsJson: ["Weitere Assistenzeinstellungen (JSON)", "Additional assistance settings (JSON)"],
  planConfiguration: ["Konfiguration und Raummatrix", "Configuration and room matrix"],
  planRevision: ["Wirksame Planungsrevision", "Effective planning revision"],
  planDelivery: ["Lüftungshinweise anzeigen", "Show ventilation recommendations"],
  planLocal: ["Im Panel", "In the panel"], planHANotice: ["Auch als Home-Assistant-Mitteilung", "Also as a Home Assistant notification"],
  planAcknowledge: ["Hinweis bestätigen", "Acknowledge recommendation"], planDismiss: ["Hinweis verwerfen", "Dismiss recommendation"],
  planResetDraft: ["Aktuelle Planungseinstellungen übernehmen", "Use current planning settings"],
  planPacing: ["Bei wiederkehrender Planung rückt die automatische Prüfuhr alle 25 Sekunden um eine simulierte Minute vor.", "With recurring planning enabled, the automatic clock advances one simulated minute every 25 seconds."],
  planCooling: ["Abkühlung ohne zusätzliche Heizwärme", "Cooling without additional heating"],
  planCeiling: ["Obere Raumgrenze", "Room upper limit"], planExcess: ["Größte Überschreitung", "Peak excess"],
  planReturn: ["Wieder unter der Grenze", "Return below limit"], planCoverage: ["Geprüft bis", "Checked through"],
  planLimitChanged: ["Grenzwert zuvor geändert", "Limit changed first"], planStillWarm: ["Am Prüfende noch offen", "Still open at forecast end"],
  planWarmScenario: ["Konservativ · Fenster bleibt geschlossen", "Conservative · window stays closed"], planNominalScenario: ["Nominale Prognose", "Nominal forecast"],
  planAudit: ["Änderungsprotokoll", "Change history"],
  overview: ["Übersicht", "Overview"], programs: ["Wochenprogramme", "Weekly programs"],
  week: ["Wochenansicht", "Week view"], showWeek: ["Woche anzeigen", "Show week"],
  weekDate: ["Ein Datum in der Woche", "Date in the week"], weekTime: ["Wirksam ab", "Effective from"],
  weekHint: ["Zeitpunkte und Sollwerte stammen aus der gespeicherten Konfiguration. Die Woche beginnt am Montag.", "Times and target values come from the saved configuration. The week starts on Monday."],
  badWeekDate: ["Wähle ein gültiges Datum in der Anlagenzeitzone.", "Choose a valid date in the heating system’s time zone."],
  topology: ["Räume und Heizkreise", "Rooms and circuits"], overrides: ["Ausnahmen", "Overrides"],
  controller: ["Aktorprüfung", "Actuator testing"], controllerVirtual: ["Virtuelle Anlage", "Virtual plant"],
  controllerPreset: ["Anlagenprofil", "Plant profile"], controllerReference: ["Referenzanlage", "Reference plant"],
  controllerFlow: ["Anlage mit Mindestdurchfluss", "Plant with minimum flow"],
  controllerCommission: ["Virtuelle Anlage in Betrieb nehmen", "Commission virtual plant"],
  controllerProfile: ["Pumpen- und Sicherheitsprofil", "Pump and safety profile"],
  controllerStatus: ["Betriebszustand", "Operating state"], controllerMode: ["Pumpenmodus", "Pump mode"],
  controllerApplyMode: ["Betriebszustand setzen", "Set operating state"],
  stopUnconfirmed: ["Pumpenstillstand nicht bestätigt. Keine neuen Heizversuche starten. Im virtuellen Aktorjournal Abschaltauftrag, Quittung und elektrischen Zustand prüfen. Erst nach bestätigtem Stillstand und behobener Ursache zurücksetzen.",
    "Pump stop unconfirmed. Do not start another heating trial. Check the stop request, acknowledgement and electrical state in the virtual actuator log. Reset only after confirming standstill and resolving the cause."],
  keepPath: ["Den letzten erforderlichen Durchflussweg bis zur Bestätigung offen halten.",
    "Keep the last required flow path open until the stop is confirmed."],
  stopResolved: ["Pumpenstillstand bestätigt. Störungsursache prüfen und erst nach Behebung zurücksetzen.",
    "Pump stop confirmed. Check and resolve the fault before resetting."],
  affectedEndpoints: ["Betroffene Aktoren", "Affected actuators"],
  valveFeedback: ["Positionsrückmeldung", "Position feedback"],
  flowSample: ["Virtueller Durchfluss (normiert)", "Virtual flow (normalized)"],
  applyFlow: ["Messwert übernehmen", "Apply measurement"],
  clearFlow: ["Messausfall simulieren", "Simulate measurement loss"],
  flowBound: ["Gesicherte Untergrenze", "Qualified lower bound"],
  controllerReset: ["Verriegelung prüfen und zurücksetzen", "Check and reset fault"],
  controllerSave: ["Aktorprofil speichern", "Save actuator profile"],
  controllerReload: ["Gespeichertes Aktorprofil laden", "Load saved actuator profile"],
  controllerAdvanced: ["Weitere Pumpen- und Ventilparameter", "Additional pump and valve settings"],
  controllerPlan: ["Externer Heizplan", "External heating plan"],
  controllerPlanSend: ["Heizplan einreichen", "Submit heating plan"],
  controllerPlanLoad: ["Planvorlage aus aktuellem Zustand", "Plan template from current state"],
  controllerRequired: ["Wähle einen Raum und gib eine Kontaktkennung ein.", "Choose a room and enter a contact ID."],
  controllerInvalidSettings: ["Die Profilwerte müssen gültige Zahlen und die erweiterten Einstellungen ein JSON-Objekt sein.", "Enter valid numbers and a JSON object for advanced settings."],
  controllerInvalidPlan: ["Gib den Heizplan als JSON-Objekt ein.", "Enter the heating plan as a JSON object."],
  controllerInstruments: ["Virtuelle Signale", "Virtual signals"],
  controllerSendInstruments: ["Signale setzen", "Set signals"],
  controllerSetSensor: ["Temperaturmessung setzen", "Set temperature reading"],
  controllerSetWindow: ["Fensterkontakt setzen", "Set window contact"],
  controllerContactId: ["Kontaktkennung", "Contact ID"], controllerOpen: ["Offen", "Open"],
  controllerClosed: ["Geschlossen", "Closed"], controllerInterlock: ["Anlagenverriegelung", "Plant interlock"],
  controllerFrost: ["Frostschutzanforderung", "Frost protection request"],
  controllerSupplyOnline: ["Vorlauffühler verfügbar", "Supply sensor available"],
  controllerSurfaceOnline: ["Oberflächenfühler verfügbar", "Surface sensor available"],
  controllerSupply: ["Vorlauf (°C)", "Supply (°C)"], controllerSurface: ["Oberfläche (°C)", "Surface (°C)"],
  controllerPeriod: ["Pumpenperiode (s)", "Pump period (s)"], controllerDuty: ["Pumpentastgrad (%)", "Pump duty (%)"],
  controllerStart: ["Pumpenstart", "Pump start"], controllerFraction: ["Anteil der Wartezeit", "Waiting-time fraction"],
  controllerAdaptive: ["Adaptiv", "Adaptive"], controllerImmediate: ["Sofort", "Immediate"],
  controllerFractional: ["Anteilig", "Fractional"], controllerWait: ["Warten", "Wait"],
  controllerGrace: ["Fensterschonfrist (s)", "Window grace period (s)"],
  controllerRecovery: ["Erholungsdauer (s)", "Recovery duration (s)"],
  controllerSetback: ["Lüftungsabsenkung (K)", "Ventilation setback (K)"],
  controllerCriticalAge: ["Maximales Alter kritischer Signale (s)", "Maximum critical signal age (s)"],
  controllerSupplyLimit: ["Vorlaufgrenze (°C)", "Supply limit (°C)"],
  controllerSurfaceLimit: ["Oberflächengrenze (°C)", "Surface limit (°C)"],
  safetyProfile: ["Schutznachweise der virtuellen Anlage", "Virtual plant safety evidence"],
  safetyChannels: ["Kritische Messkanäle", "Critical measurement channels"],
  supplyProof: ["Vorlaufgrenze geprüft", "Supply limit verified"],
  surfaceProof: ["Oberflächengrenze geprüft", "Surface limit verified"],
  interlockProof: ["Anlagenverriegelung geprüft", "Plant interlock verified"],
  pumpDataProof: ["Pumpendaten geprüft", "Pump data verified"],
  pumpFailureProof: ["Ausfallstellung der Pumpe geprüft", "Pump failure state verified"],
  valveFailureProof: ["Ausfallstellungen der Ventile geprüft", "Valve failure states verified"],
  outageProof: ["Verhalten bei HA-Ausfall geprüft", "HA outage response verified"],
  surfaceInstalled: ["Oberflächenfühler installiert", "Surface sensor installed"],
  backupSupplyIndependent: ["Ersatzmessung Vorlauf unabhängig", "Independent backup supply sensor"],
  backupSupplyQualified: ["Ersatzmessung Vorlauf geprüft", "Backup supply sensor verified"],
  backupSurfaceIndependent: ["Ersatzmessung Oberfläche unabhängig", "Independent backup surface sensor"],
  backupSurfaceQualified: ["Ersatzmessung Oberfläche geprüft", "Backup surface sensor verified"],
  independentLimit: ["Unabhängige Vorlaufbegrenzung (°C)", "Independent supply cut-out (°C)"],
  coveringLimit: ["Für den Belag geprüfter Vorlauf bis (°C)", "Verified supply limit for floor covering (°C)"],
  backupSupplyC: ["Ersatzmesswert Vorlauf (°C)", "Backup supply temperature (°C)"],
  backupSurfaceC: ["Ersatzmesswert Oberfläche (°C)", "Backup surface temperature (°C)"],
  backupSupplyOnline: ["Ersatzfühler Vorlauf online", "Backup supply sensor online"],
  backupSurfaceOnline: ["Ersatzfühler Oberfläche online", "Backup surface sensor online"],
  interlockOnline: ["Verriegelung erreichbar", "Interlock online"],
  controllerDemand: ["Heizanforderung", "Heat request"], controllerAllowed: ["Heizfreigabe", "Heating permitted"],
  controllerRegime: ["Fensterregime", "Window regime"], controllerPeak: ["Geschätzte Spitze", "Estimated peak"],
  controllerComfort: ["Komfortmangel", "Comfort shortfall"], controllerPeriodReport: ["Periodenbilanz", "Period report"],
  controllerGeneration: ["Generation", "Generation"], controllerQualification: ["Qualifikationsprotokoll", "Qualification report"],
  controllerJournal: ["Aktorjournal", "Actuation journal"], controllerCapabilities: ["Fähigkeiten", "Capabilities"],
  controllerQualificationRun: ["Virtuelle Aktoren prüfen", "Test virtual actuators"],
  controllerActuators: ["Aktoren", "Actuators"], controllerRequest: ["Angefordert", "Requested"],
  controllerAcknowledged: ["Quittiert", "Acknowledged"], controllerElectrical: ["Elektrischer Zustand", "Electrical state"],
  controllerEstimated: ["Hydraulische Schätzung", "Hydraulic estimate"], controllerTransition: ["Übergang (s)", "Transition (s)"],
  controllerVentilation: ["Lüftungsverlauf", "Ventilation history"], controllerDuration: ["Dauer (s)", "Duration (s)"],
  controllerShortfallTime: ["Unter Mindesttemperatur (s)", "Below minimum (s)"],
  controllerFlankTime: ["Simulationssekunde", "Simulation second"],
  controllerFlank: ["Kontaktflanke oder Regimewechsel", "Contact edge or regime transition"],
  controllerVentNormal: ["Normalbetrieb", "Normal operation"], controllerVentOpening: ["Öffnung wird geprüft", "Debouncing opening"],
  controllerVentShort: ["Kurzlüftung", "Short ventilation"], controllerVentLong: ["Langlüftung", "Long ventilation"],
  controllerVentRecovery: ["Erholung", "Recovery"],
  controllerWatchdog: ["Virtuelle Ausfallabschaltung", "Virtual watchdog cut-out"],
  controllerWatchdogRun: ["Ausfallabschaltung prüfen", "Test watchdog cut-out"],
  controllerWatchdogWaiting: ["Für die Prüfung muss die virtuelle Pumpe laufen.", "The virtual pump must be running to test the cut-out."],
  controllerWatchdogAt: ["Prüfzeitpunkt (s)", "Test time (s)"],
  controllerWatchdogDeadline: ["Prüffrist (s)", "Test deadline (s)"],
  controllerPassed: ["Bestanden", "Passed"], controllerFailed: ["Nicht bestanden", "Failed"],
  controllerManual: ["Befristeter Handversuch", "Timed manual test"],
  controllerManualEnable: ["Handbetrieb freigeben", "Enable manual mode"],
  controllerManualSubmit: ["Handversuch anfordern", "Request manual test"],
  controllerManualDuration: ["Dauer des Handversuchs (s)", "Manual test duration (s)"],
  controllerManualDuty: ["Tastgrad des Handversuchs (%)", "Manual test duty (%)"],
  controllerManualUntil: ["Handbetrieb endet (s)", "Manual mode ends (s)"],
  controllerManualGroups: ["Ventilgruppen für Handversuch", "Valve groups for manual test"],
  controllerManualInvalid: ["Gib eine zulässige Dauer und einen Tastgrad von 0 bis 100 % an. Bei Heizbedarf wähle mindestens eine Ventilgruppe.", "Enter a permitted duration and a duty of 0 to 100%. Select at least one valve group to request heat."],
  observeAccess: ["Die Messdatenansicht ist für Administratoren verfügbar.", "The observation view is available to administrators."],
  observe: ["OBSERVE", "OBSERVE"], observeQuality: ["Datenqualität", "Data quality"],
  pilotLive: ["PILOT · Reale Ausgänge", "PILOT · Physical outputs"],
  pilotStop: ["Impuls abbrechen", "Cancel pulse"],
  pilotManual: ["Manuellbetrieb", "Manual operation"],
  pilotAutomatic: ["Auf Automatik stellen", "Return to automatic"],
  pilotAutomaticError: ["Wechsel auf Automatik nicht bestätigt.", "Return to automatic unconfirmed."],
  pilotOnce: ["Einzelimpuls freigeben", "Authorize a single pulse"],
  pilotZone: ["Freigegebene Zone", "Approved zone"],
  pilotSelect: ["Zone auswählen", "Select zone"],
  pilotTest: ["Testimpuls", "Test pulse"],
  pilotHeat: ["Planimpuls", "Planned pulse"],
  pilotRelease: ["Nach der Bestätigung ist eine neue Freigabe vor Ort von AUS auf EIN erforderlich.",
    "After confirmation, the local enable signal must change from OFF to ON."],
  pilotConfirm: ["Einmalig reale Pumpe und Ventile für diese Zone freigeben?",
    "Authorize the physical pump and valves for this zone once?"],
  pilotWait: ["Warte auf Status …", "Waiting for status…"],
  pilotStopping: ["Stopp angefordert. Rückmeldung abwarten.", "Stop requested. Awaiting feedback."],
  pilotError: ["Zustand unbekannt. Anlage vor Ort prüfen.", "State unknown. Check the installation on site."],
  pilotStopError: ["Stopp nicht bestätigt. Anlage sofort vor Ort prüfen.", "Stop unconfirmed. Check the installation on site immediately."],
  pilotBlocked: ["Freigabe nicht bestätigt. Zustand und Schutzfunktionen prüfen.", "Authorization unconfirmed. Check status and safeguards."],
  pilotLocked: ["Freigabe gesperrt. Anlage vor Ort prüfen.", "Authorization locked. Check the installation on site."],
  pilotComfort: ["PILOT · Der Zeitplan beeinflusst die Dauer freizugebender Heizimpulse.",
    "PILOT · The schedule affects the duration of planned pulses."],
  pilotReadOnly: ["Zum Ändern der Signalzuordnung oder des Modells zuerst PILOT beenden und zu OBSERVE wechseln.",
    "End PILOT and switch to OBSERVE before changing assignments or the model."],
  observePassive: ["Passive Datenerfassung. Physische Steuerung ist deaktiviert.", "Passive data capture. Physical control is disabled."],
  observeWindow: ["Auswertungszeitraum", "Report window"],
  observeBindings: ["Signalbindungen", "Signal bindings"], observeBind: ["Bindung speichern", "Save binding"],
  observeEditBinding: ["Bearbeiten", "Edit"], observeNewBinding: ["Neue Bindung", "New binding"],
  observeBindingSaved: ["Bindung gespeichert.", "Binding saved."],
  observeEntity: ["HA-Entität", "HA entity"], observeKind: ["Signalart", "Signal type"],
  observeUnchanged: ["Unverändert", "Unchanged"],
  observeLastReport: ["Letzte Meldung", "Last report"],
  observeChanged: ["Letzte beobachtete Änderung", "Last observed change"],
  observeAgeLimit: ["Veraltet ab", "Stale after"],
  observeNoExpiry: ["Zustand bis zur Änderung oder Unterbrechung", "State holds until a change or interruption"],
  observeAgeHint: ["Positive Sekunden je Entität. Leer übernimmt die automatische Frist. Bei Fensterkontakten und Stellbefehlen gilt ohne Frist der letzte verfügbare Zustand. Die Frist bewertet die Datenqualität. Sie erzeugt keine Messung.", "Positive seconds per entity. Leave blank for automatic expiry. Without a limit, contacts and commands retain their last available state. The limit rates data quality and does not create readings."],
  observePumpOff: ["Pumpe aus · keine Durchflussbewertung", "Pump off · flow not evaluated"],
  observePumpIdle: ["Keine Pumpenanforderung · Durchfluss unbelegt", "No pump request · flow unverified"],
  observeMaxAge: ["Maximales Messwertalter (s)", "Maximum reading age (s)"],
  observeNeedsMaxAge: ["Ausfallgrenze fehlt", "Maximum reading age missing"],
  observeCoverage: ["Abdeckung", "Coverage"], observeFreshness: ["Frische", "Freshness"],
  observeSince: ["Seit", "Since"], observeSuspect: ["Unsicher", "Suspect"],
  observeLastValue: ["Letzter Wert", "Last value"], observeLatestAge: ["Messwertalter", "Reading age"],
  observeGaps: ["Lücken", "Gaps"], observeUnknown: ["Unbekannt", "Unknown"],
  observeFresh: ["Frisch", "Fresh"], observeAvailable: ["Verfügbar", "Available"],
  observeStale: ["Veraltet", "Stale"], observeUnavailable: ["Nicht verfügbar", "Unavailable"],
  observeSynthetic: ["Virtuell (synthetisch)", "Virtual (synthetic)"], observeLocal: ["Home Assistant (beobachtet)", "Home Assistant (observed)"],
  observeEnabled: ["Erfassung aktiv", "Capture enabled"], observeDisabled: ["Pausiert", "Paused"],
  observeConfirm: ["Zuordnung prüfen", "Confirm mapping"],
  observeInvalidBinding: ["Gib eine HA-Entität und bei Bedarf ein positives maximales Messwertalter ein.", "Enter a HA entity and, if applicable, a positive maximum reading age."],
  observePumpCommand: ["Pumpenbefehl", "Pump command"], observePumpFeedback: ["Pumpenrückmeldung", "Pump feedback"],
  observePresenceContact: ["Präsenzmelder", "Occupancy detector"],
  observeOccupancyHome: ["Anwesend", "Home"], observeOccupancyVisit: ["Besuch", "Visit"],
  observeOccupancyVacation: ["Abwesend", "Vacation"], observeOccupancyUnclear: ["Unklar", "Unclear"],
  observePresenceState: ["Anwesenheitsstatus der Wohnung", "Household occupancy state"],
  observeValveFeedback: ["Ventilrückmeldung", "Valve feedback"], observeWindowContact: ["Fensterkontakt", "Window contact"],
  observeHumidity: ["Relative Luftfeuchte (%)", "Relative humidity (%)"],
  observeCO2: ["CO₂-Konzentration (ppm)", "CO₂ concentration (ppm)"],
  observePower: ["Leistung (W)", "Power (W)"],
  observeSupply: ["Vorlauftemperatur", "Supply temperature"], observeReturn: ["Rücklauftemperatur", "Return temperature"],
  observeOutdoor: ["Außentemperatur", "Outdoor temperature"],
  observeForecast: ["Wetterprognose", "Weather forecast"],
  observeForecastMissing: ["Keine beobachtete Prognose im Archiv für den angezeigten Horizont.", "The archive has no observed forecast for the displayed horizon."],
  observeForecastPoints: ["Archivierte Prognosewerte", "Archived forecast values"],
  observeMeters: ["Wärmezähler", "Heat meters"], observeMeterId: ["Zählerkennung", "Meter ID"],
  observeMeterBoundary: ["Messgrenze", "Measurement boundary"], observeMeterTime: ["Messzeit mit UTC-Offset", "Reading time with UTC offset"],
  observeMeterValue: ["Zählerstand (kWh)", "Cumulative reading (kWh)"],
  observeResolution: ["Anzeigeauflösung (kWh)", "Display resolution (kWh)"],
  observeMeterAction: ["Eintragstyp", "Reading type"], observeReading: ["Ablesung", "Reading"],
  observeReplacement: ["Zählerwechsel", "Replacement"], observeReset: ["Rücksetzung", "Reset"],
  observeDwelling: ["Wohnungsbezug", "Dwelling import"], observeCircuit: ["Heizkreiswärme", "Circuit heat"],
  observeEmission: ["Raumwärmeabgabe", "Room emission"], observeNote: ["Notiz", "Note"],
  observePhoto: ["Fotoreferenz", "Photo reference"], observeSaveMeter: ["Zählerstand speichern", "Save reading"],
  observeSavedMeter: ["Zählerstand gespeichert.", "Reading saved."],
  observeInvalidMeter: ["Gib Zählerkennung, Messzeit mit Offset, Zählerstand und positive Anzeigeauflösung ein.", "Enter a meter ID, reading time with an offset, cumulative reading and positive display resolution."],
  observeMeterReview: ["Klärung erforderlich", "Needs review"],
  observeCorrectMeter: ["Bruch klären", "Resolve discontinuity"],
  observeCancelCorrection: ["Klärung abbrechen", "Cancel review"],
  observeChooseCorrection: ["Wähle Zählerwechsel oder Rücksetzung.", "Choose replacement or reset."],
  observeReviewReading: ["Ablesung prüfen", "Review reading"],
  observeConfirmReading: ["Ablesung bestätigen", "Confirm reading"],
  observeReadingCandidates: ["Erfasste Ablesungen", "Recorded readings"],
  observeChooseReading: ["Wähle eine erfasste Ablesung samt Anzeigeauflösung.", "Choose a recorded value and its display resolution."],
  observeInterval: ["Energiedifferenzen", "Energy differences"], observeEnergy: ["Energiedifferenz", "Energy difference"],
  loading: ["ThermoTwin wird geladen …", "Loading ThermoTwin …"],
  retry: ["Erneut laden", "Reload"], readOnly: ["Lesezugriff", "Read access"],
  simulation: ["Simulation", "Simulation"], time: ["Simulierte Zeit", "Simulated time"],
  pump: ["Gemeinsame Pumpe", "Shared pump"], on: ["Ein", "On"], off: ["Aus", "Off"],
  automatic: ["Automatik", "Automatic clock"], running: ["Läuft", "Running"], paused: ["Pausiert", "Paused"],
  run: ["Automatik starten", "Start automatic clock"], pause: ["Automatik pausieren", "Pause automatic clock"],
  step: ["Zeitschritt", "Time step"], advance: ["Zeit vorspulen", "Advance time"],
  second: ["1 Sekunde", "1 second"], minute: ["1 Minute", "1 minute"],
  quarter: ["15 Minuten", "15 minutes"], hour: ["1 Stunde", "1 hour"],
  currentTargets: ["Wirksame Raum-Sollwerte", "Effective room setpoints"],
  room: ["Raum", "Room"], roomTemp: ["Raumtemperatur", "Room temperature"],
  band: ["Min. / Soll / Max.", "Min / target / max"], deadline: ["Nominalfrist", "Target deadline"],
  source: ["Herkunft", "Source"], circuit: ["Heizkreis", "Circuit"], circuits: ["Heizkreise", "Circuits"],
  group: ["Ventilgruppe", "Valve group"], command: ["Ventilbefehl", "Valve command"],
  opening: ["Ventilöffnung", "Valve position"], flow: ["Nutzdurchfluss", "Effective flow"],
  empty: ["Keine Einträge vorhanden.", "No entries."], none: ["Keine", "None"],
  preview: ["Sollwertvorschau", "Setpoint preview"], previewAction: ["Vorschau anzeigen", "Show preview"],
  previewHint: ["Zeitpunkt mit UTC-Offset eingeben. Die Vorschau verwendet die gespeicherte Konfiguration.", "Enter a date and time with a UTC offset. The preview uses the saved configuration."],
  at: ["Datum und Uhrzeit mit Offset", "Date and time with offset"],
  invalidDate: ["Gib Datum und Uhrzeit mit Offset ein, z. B. 2026-01-05T07:00+01:00.", "Enter a date and time with an offset, e.g. 2026-01-05T07:00+01:00."],
  program: ["Wochenprogramm", "Weekly program"], programName: ["Programmname", "Program name"],
  addProgram: ["Programm hinzufügen", "Add program"], copyProgram: ["Programm kopieren", "Copy program"],
  copySuffix: [" (Kopie)", " (copy)"], newProgram: ["Neues Programm", "New program"],
  deleteProgram: ["Programm entfernen", "Remove program"],
  usedProgram: ["Vor dem Entfernen den zugeordneten Räumen ein anderes Programm geben.", "Assign another program to these rooms before removing this one."],
  points: ["Schaltpunkte", "Switch points"], addPoint: ["Schaltpunkt hinzufügen", "Add switch point"],
  removePoint: ["Schaltpunkt entfernen", "Remove switch point"], weekdays: ["Wochentage", "Days of the week"],
  localTime: ["Ortszeit", "Local time"], nominal: ["Nominalwert (°C)", "Nominal (°C)"],
  minOffset: ["Abstand nach unten (K)", "Offset below (K)"],
  maxOffset: ["Abstand nach oben (K)", "Offset above (K)"],
  assigns: ["Programmzuordnung", "Assigned programs"], affected: ["Betroffene Räume", "Affected rooms"],
  programImpact: ["Änderungen an einem geteilten Programm wirken in allen zugeordneten Räumen.", "Changes to a shared program apply to every assigned room."],
  rooms: ["Räume", "Rooms"], name: ["Name", "Name"], addRoom: ["Raum hinzufügen", "Add room"],
  zone: ["Komfortzone", "Comfort zone"], zones: ["Komfortzonen", "Comfort zones"],
  addZone: ["Zone hinzufügen", "Add zone"], newZone: ["Neue Zone", "New zone"],
  removeZone: ["Zone entfernen", "Remove zone"],
  zoneUsed: ["Zuerst die zugeordneten Räume und Heizkreise umstellen.", "Reassign its rooms and circuits first."],
  implicitZone: ["Eigene Raumzone", "Room’s own zone"], inheritedZone: ["Zone des Primärraums", "Primary room’s zone"],
  sensor: ["Temperaturmessung", "Temperature reading"], virtualSensor: ["Virtuelle Messung", "Virtual reading"],
  unavailableSensor: ["Ohne Messwert", "Unavailable"],
  pathRooms: ["Durchlaufene Räume", "Rooms along the pipe route"],
  newRoom: ["Neuer Raum", "New room"], removeRoom: ["Raum entfernen", "Remove room"],
  roomUsed: ["Zuerst den Raum aus den Heizkreisen und Ausnahmen lösen.", "Reassign its circuits and remove its overrides first."],
  lowLimit: ["Untere Grenze (°C)", "Lower limit (°C)"], highLimit: ["Obere Grenze (°C)", "Upper limit (°C)"],
  newCircuit: ["Neuer Heizkreis", "New circuit"], addCircuit: ["Heizkreis hinzufügen", "Add circuit"],
  removeCircuit: ["Heizkreis entfernen", "Remove circuit"],
  groupHint: ["Heizkreise mit derselben Ventilgruppe nutzen einen gemeinsamen virtuellen Aktor.", "Circuits with the same valve group share a virtual actuator."],
  addOverride: ["Ausnahme hinzufügen", "Add override"], removeOverride: ["Ausnahme entfernen", "Remove override"],
  party: ["Party", "Party"], exception: ["Befristeter Sollwert", "Temporary setpoint"],
  from: ["Beginn mit Offset", "Start with offset"], until: ["Ende mit Offset", "End with offset"],
  timezone: ["Zeitzone", "Time zone"], reason: ["Grund", "Reason"], priority: ["Priorität", "Priority"],
  delta: ["Zuschlag zum aktuellen Nominalwert (K)", "Increase from current nominal (K)"],
  inherits: ["Leere Abstände übernehmen das wirksame Band zu Beginn.", "Blank offsets inherit the effective band at the start."],
  active: ["Aktiv", "Active"], scheduled: ["Geplant", "Scheduled"], ended: ["Abgelaufen", "Ended"],
  displaced: ["Verdrängt", "Superseded"], conflict: ["Bandkonflikt", "Band conflict"],
  onSave: ["Änderungen prüfen und speichern", "Review and save changes"],
  discard: ["Entwurf verwerfen", "Discard draft"], save: ["Änderungen speichern", "Save changes"],
  pending: ["Ungespeicherte Änderungen", "Unsaved changes"], saved: ["Änderungen gespeichert.", "Changes saved."],
  revision: ["Die Konfiguration wurde außerhalb dieses Panels geändert. „Entwurf verwerfen“ lädt den aktuellen Stand.", "The saved configuration changed elsewhere. “Discard draft” loads the latest version."],
  failures: ["Die Anfrage ist fehlgeschlagen.", "The request failed."],
  invalidName: ["Gib einen Namen an.", "Enter a name."], invalidLimit: ["Die Raumgrenzen müssen aufsteigend sein.", "Room limits must be in increasing order."],
  invalidPoint: ["Jeder Schaltpunkt braucht Wochentage, eine Uhrzeit, einen Nominalwert und zwei nichtnegative Abstände.", "Each switch point needs weekdays, a time, a nominal value and two non-negative offsets."],
  overlap: ["Für einen Wochentag und eine Uhrzeit darf es nur einen Schaltpunkt geben.", "There can only be one switch point per day and time."],
  missingPoint: ["Jedes Wochenprogramm braucht mindestens einen Schaltpunkt.", "Each weekly program needs at least one switch point."],
  outside: ["Das Band liegt außerhalb der Temperaturgrenzen.", "The band exceeds the temperature limits."],
  overrideTime: ["Das Ende der Ausnahme muss nach ihrem Beginn liegen.", "The override must end after it starts."],
  overrideTargets: ["Jede Ausnahme braucht mindestens einen Raum und einen gültigen Zielwert.", "Each override needs a room and valid target values."],
};
const weekdays = [["Mo", "Mon"], ["Di", "Tue"], ["Mi", "Wed"], ["Do", "Thu"], ["Fr", "Fri"], ["Sa", "Sat"], ["So", "Sun"]];
const days = [1, 2, 3, 4, 5, 6, 7];
const trim = value => String(value ?? "").trim();
const numeric = value => value === "" ? NaN : Number(value);
const byId = (list, id) => list.find(item => item.id === id);
const isoOffset = /^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}(?::\d{2}(?:\.\d+)?)?(?:[+-]\d{2}:\d{2}|Z)$/;
const finiteDate = value => isoOffset.test(value) && Number.isFinite(Date.parse(value));
const allFinite = values => values.every(Number.isFinite);
const sameData = (a, b) => JSON.stringify(a) === JSON.stringify(b);
const observationKinds = [
  ["room_temperature", "roomTemp"], ["supply_temperature", "observeSupply"],
  ["return_temperature", "observeReturn"], ["outdoor_temperature", "observeOutdoor"],
  ["presence_contact", "observePresenceContact"], ["presence_state", "observePresenceState"],
  ["co2", "observeCO2"], ["humidity", "observeHumidity"], ["power", "observePower"], ["window_contact", "observeWindowContact"],
  ["pump_command", "observePumpCommand"], ["pump_feedback", "observePumpFeedback"],
  ["valve_command", "command"], ["valve_feedback", "observeValveFeedback"], ["weather_forecast", "observeForecast"],
];
const meterBoundaries = [
  ["dwelling_import", "observeDwelling"], ["circuit_heat", "observeCircuit"], ["room_emission", "observeEmission"],
];
const meterActions = [
  ["reading", "observeReading"], ["replacement", "observeReplacement"], ["reset", "observeReset"],
];
const freshnessLabels = {
  available: "observeAvailable", fresh: "observeFresh", stale: "observeStale", unavailable: "observeUnavailable",
  suspect: "observeSuspect",
};
const controllerPumpNumbers = {
  period_s: "controllerPeriod", duty: "controllerDuty", start_fraction: "controllerFraction",
};
const controllerEnvironmentNumbers = {
  grace_s: "controllerGrace", recovery_s: "controllerRecovery", setback_k: "controllerSetback",
  critical_age_s: "controllerCriticalAge", supply_limit_c: "controllerSupplyLimit", surface_limit_c: "controllerSurfaceLimit",
};
const controllerExtraPump = [
  "no_flow_operation_allowed", "shutdown_behavior", "flow_measurement_source", "flow_measurement_max_age_s",
  "flow_measurement_minimum", "flow_measurement_maximum", "flow_measurement_uncertainty",
  "minimum_on_s", "minimum_off_s", "max_no_flow_s", "minimum_flow", "bypass_flow", "execution_lease_s",
  "acceptance_window_s", "fallback_max_pulse_s", "external_period_s", "latency_s",
];
const controllerExtraValve = [
  "mechanical_feedback", "polarity", "open_delay_s", "close_delay_s", "open_time_constant_s", "close_time_constant_s",
  "minimum_dwell_s", "useful_opening", "weight", "uncertainty_factor",
];
const controllerRegimeLabels = {
  closed: "controllerVentNormal", opening: "controllerVentOpening", short: "controllerVentShort",
  long: "controllerVentLong", recovery: "controllerVentRecovery", unknown: "observeUnknown",
};

function node(tag, attributes = {}, ...children) {
  const element = document.createElement(tag);
  for (const [name, value] of Object.entries(attributes)) element.setAttribute(name, value);
  element.append(...children.map(child => child instanceof Node ? child : document.createTextNode(String(child ?? ""))));
  return element;
}

function nextId(list, name, fallback) {
  const base = name.normalize("NFKD").toLowerCase().replace(/\p{M}/gu, "")
    .replace(/[^a-z0-9]+/g, "_").replace(/^_|_$/g, "").slice(0, 40) || fallback;
  let id = base;
  for (let suffix = 2; byId(list, id); suffix++) id = `${base}_${suffix}`;
  return id;
}

function pick(value, keys) {
  return Object.fromEntries(keys.filter(key => Object.hasOwn(value, key)).map(key => [key, value[key]]));
}

function readObject(text) {
  const value = JSON.parse(text);
  if (!value || Array.isArray(value) || typeof value !== "object") throw new Error();
  return value;
}

function absoluteBand({nominal_c: nominal, minimum_offset_k: lower, maximum_offset_k: upper}) {
  return [nominal - lower, nominal, upper === null ? null : nominal + upper];
}

function firstPoint() {
  return {id: "start", weekdays: [...days], local_time: "07:00", nominal_c: 20,
    minimum_offset_k: 0.5, maximum_offset_k: 0.3};
}

class ThermoTwinPanel extends HTMLElement {
  constructor() {
    super();
    this.attachShadow({mode: "open"});
    this.tab = "overview";
    this.languageIndex = 1;
    this.step = "60";
    this.previewAt = "";
    this.weekDate = "";
    this.error = "";
    this.selectedProgram = null;
    this.observationBinding = this.emptyObservationBinding();
    this.observationReading = {
      meter_id: "", measurement_boundary: "dwelling_import", timestamp: "", action: "reading",
    };
    this.observationRefreshAt = 0;
    this.modelReport = {};
    this.modelForm = {};
    this.controllerForm = {preset: "reference", mode: "READY", contact: "default", open: "true",
      online: "true", seconds: "60", plan: "", manualDuration: "60", manualDuty: "40", manualGroups: []};
  }

  connectedCallback() {
    this.render();
    this.refresh();
    if (!this.poll) this.poll = setInterval(() => {
      this.refresh(true);
      if (this.live?.mode === "pilot") this.pilotRequest("status");
      if (this.tab === "observe" && Date.now() >= this.observationRefreshAt) this.requestObservation();
      if (this.tab === "model") this.refreshLearningInfo();
    }, 2000);
  }

  disconnectedCallback() {
    this.pilotView = null;
    this.comfortDialog?.close();
    this.installationDialog?.close();
    clearInterval(this.poll);
    this.poll = null;
  }

  set hass(hass) {
    this._hass = hass;
    this.comfortDialog?.checkSwitches();
    if (this.roomForecastCard) this.roomForecastCard.hass = hass;
    const lang = (hass.locale?.language ?? hass.language ?? "en").startsWith("de") ? 0 : 1;
    if (this.languageIndex !== lang) {
      this.languageIndex = lang;
      if (this.isConnected) this.render();
    }
    if (!this.live && this.isConnected) this.refresh();
  }

  t(key) {
    return words[key][this.languageIndex];
  }

  get dirty() {
    return this.draft && !sameData(this.draft, this.baseConfig);
  }

  refresh(poll = false) {
    if (!this._hass || this.busy || this.refreshing) return;
    // A tab opened during reconfiguration may reach the retained route
    // before HA has loaded the entry. Only retry this initial read on a tick.
    if (!this.live && this.error && !(poll && this.waitingForEntry)) return;
    const request = this.live ? {revision: this.live.revision, runtime_id: this.live.snapshot?.publication?.runtime_id} : {};
    this.refreshing = this._hass.callWS({type: "thermotwin/get", ...request}).then(result => {
      if (!this.live) this.error = "";
      this.waitingForEntry = false;
      this.connectionError = "";
      if (["observe", "pilot"].includes(result.mode)) {
        const changed = this.live?.mode !== result.mode || this.live?.can_admin !== result.can_admin;
        if (this.live && this.live.mode !== result.mode) {
          // The retained element no longer has a simulation editor or revision.
          this.baseRevision = undefined;
          this.baseConfig = this.draft = this.preview = this.weekPreview = null;
          this.error = this.observationError = "";
          this.saved = false;
        }
        this.live = result;
        this.tab = "observe";
        if (changed) {
          this.observationResult = null;
          this.observationBinding = this.emptyObservationBinding();
          this.render();
          this.requestObservation();
        }
      } else {
        this.accept(result.config ? result : {...result, config: this.live.config});
      }
      this.updateStatus();
    }).catch(error => {
      if (!this.live) {
        this.waitingForEntry = error?.code === "not_loaded";
        this.showError(error);
      } else {
        this.connectionError = String(error?.message ?? this.t("failures"));
        this.updateStatus();
      }
    }).finally(() => {
      this.refreshing = null;
    });
  }

  accept(result, replaceDraft = false) {
    const previousLab = this.live?.snapshot.model_lab;
    const previousPublication = this.live?.snapshot.publication;
    const publication = result.snapshot.publication;
    const sameRuntime = publication && previousPublication?.runtime_id === publication.runtime_id;
    const runtimeChanged = publication && previousPublication && !sameRuntime;
    if (sameRuntime && publication.sequence < previousPublication.sequence) return;
    if (!publication && result.revision === this.live?.revision && result.snapshot.model_lab?.started
      && (result.snapshot.model_lab.revision ?? 0) < (previousLab?.revision ?? 0)) {
      return;
    }
    if (runtimeChanged || !result.can_admin) {
      this.learningInfo = this.learningReport = this.learningBenchmark = this.learningDraft = this.learningInfoError = null;
      this.learningVersionId = this.learningVersionReport = null;
      this.learningRefreshAt = 0;
    }
    const generationChanged = previousLab?.learning?.binding?.generation
      !== result.snapshot.model_lab?.learning?.binding?.generation;
    if (generationChanged) {
      this.learningInfo = this.learningReport = this.learningInfoError = null;
      this.learningRefreshAt = 0;
    }
    if (runtimeChanged || previousLab?.model_version !== result.snapshot.model_lab?.model_version) {
      this.modelReport = {};
      this.modelForecastContext = null;
      if (runtimeChanged) this.modelForm = {};
    } else if (this.modelForecastContext?.status === "current" && publication
      && !sameData(publication, this.modelForecastContext.publication)) {
      this.clearModelForecast("superseded");
    }
    const revisionChanged = !this.live || runtimeChanged || result.revision !== this.live.revision;
    const changed = revisionChanged
      || result.can_admin !== this.live.can_admin || result.can_control !== this.live.can_control;
    if (revisionChanged) this.preview = this.weekPreview = null;
    if (!result.can_admin && this.tab === "observe") {
      this.tab = "overview";
      this.observationResult = null;
    }
    if (!result.can_admin || runtimeChanged) {
      this.planningInfo = this.heatPlan = this.planningForm = null;
      this.operationStatus = null;
    }
    if (!result.can_admin) {
      if (["controller", "model", "planning", "operations"].includes(this.tab)) this.tab = "overview";
      this.modelForm = {};
      this.modelReport = {};
      this.modelForecastContext = null;
    }
    const previousControl = this.live?.snapshot.local_control;
    const nextControl = result.snapshot.local_control;
    const sourceChanged = previousControl?.profile?.flow_measurement_source !== nextControl?.profile?.flow_measurement_source;
    if (sourceChanged && this.controllerForm) delete this.controllerForm.measuredFlow;
    const showController = this.tab === "controller" && (sourceChanged || previousControl?.started !== nextControl?.started);
    this.live = result;
    if (replaceDraft || !this.dirty && (runtimeChanged || this.baseRevision !== result.revision)) {
      this.baseRevision = result.revision;
      this.baseConfig = result.config;
      this.draft = structuredClone(result.config);
    }
    const showModel = this.tab === "model" && previousLab?.revision !== result.snapshot.model_lab?.revision;
    if (changed || replaceDraft || showController || showModel) this.render();
    else this.updateLive();
  }

  async request(command, data, receive) {
    if (this.busy) return;
    this.busy = true;
    this.saving = command === "save";
    this.error = "";
    this.updateStatus();
    try {
      // Finish the read first so a delayed polling result cannot overwrite the mutation.
      await this.refreshing;
      if (this.saving && this.stale) return;
      receive(await this._hass.callWS({type: `thermotwin/${command}`, ...data}));
    } catch (error) {
      this.showError(error);
    } finally {
      this.busy = false;
      this.saving = false;
      this.updateStatus();
    }
  }

  showError(error) {
    this.error = String(error?.message ?? error?.code ?? this.t("failures"));
    if (!this.live) this.render();
    else this.updateStatus();
  }

  get canEdit() {
    return this.live?.can_control ?? this.live?.can_admin ?? false;
  }

  get stale() {
    return this.live && this.live.revision !== this.baseRevision;
  }

  action(key, handler, options = {}) {
    const button = node("button", {type: "button", ...options}, this.t(key));
    button.onclick = handler;
    return button;
  }

  input(label, value, changed, properties = {}) {
    const field = node("input", properties);
    field.value = value ?? "";
    field.disabled = !changed;
    if (changed) field.oninput = () => {
      changed(field.value);
      this.updateStatus();
    };
    return node("label", {class: "field"}, label, field);
  }

  select(label, value, options, changed) {
    const field = node("select", {"aria-label": label});
    for (const [id, title, enabled = true] of options) {
      const option = node("option", {value: id}, title);
      option.disabled = !enabled;
      field.append(option);
    }
    field.value = value;
    field.disabled = !changed;
    if (changed) field.onchange = () => {
      changed(field.value);
      this.updateStatus();
    };
    return node("label", {class: "field"}, label, field);
  }

  checkbox(title, checked, changed) {
    const field = node("input", {type: "checkbox"});
    field.checked = checked;
    field.disabled = !changed;
    if (changed) field.onchange = () => {
      changed(field.checked);
      this.updateStatus();
    };
    return node("label", {class: "check"}, field, title);
  }

  updateOptionLabels(container, id, label, fieldLabel) {
    for (const select of container.querySelectorAll("select")) {
      if (fieldLabel && select.getAttribute("aria-label") !== fieldLabel) continue;
      const option = Array.from(select.options).find(entry => entry.value === id);
      if (option) option.textContent = label;
    }
  }

  number(key, item, property, changed, options = {}) {
    const value = item[property];
    return this.input(this.t(key), Number.isFinite(value) ? value : "", changed && (raw => {
      item[property] = options.optional && raw === "" ? undefined : numeric(raw);
      if (typeof changed === "function") changed();
    }), {type: "number", step: "any", ...(options.minimum === undefined ? {} : {min: options.minimum})});
  }

  section(key, ...children) {
    return node("section", {}, node("h2", {}, this.t(key)), ...children);
  }

  hint(key, ...values) {
    return node("p", {class: "hint"}, this.t(key), ...values);
  }

  planningLabel(code) {
    const labels = {
      candidate_limit: ["Suchgrenze erreicht", "Candidate limit reached"], completed: ["Berechnung abgeschlossen", "Calculation complete"],
      time_limit: ["Rechenzeit ausgeschöpft", "Compute budget exhausted"], satisfied: ["Komfortband eingehalten", "Comfort band satisfied"],
      comfort_slack: ["Komfortziel voraussichtlich unterschritten", "Comfort target likely missed"],
      scheduled_coasting: ["Geplante Absenkung durch Auskühlen", "Scheduled cooldown"],
      insufficient_supply_or_flow: ["Vorlauf oder Durchfluss reicht voraussichtlich nicht aus", "Supply or flow likely insufficient"],
      validated_binary_pulse: ["Heizimpuls mit geprüfter Laufzeit", "Validated timed heating pulse"], pump_off: ["Pumpe bleibt aus", "Pump remains off"],
      model_or_actuation_unavailable: ["Virtuelle Aktorprüfung und Modellbeobachtung erforderlich", "Virtual commissioning and model observation required"],
      sequencer_not_available: ["Betriebsart erlaubt keine Planübernahme", "Operating mode prevents plan acceptance"],
      sequencer_not_authorized: ["Virtuelle Aktorfreigabe fehlt", "Virtual actuator approval missing"],
      sequencer_transition_or_fault: ["Profilwechsel oder Störung aktiv", "Profile change or fault active"],
      external_pwm_phase_unknown: ["Schaltzeitpunkt der externen Pumpe unbekannt", "External pump switching time unknown"],
      supply_settling: ["Vorlauftemperatur stabilisiert sich", "Supply temperature is settling"],
      no_validated_candidate: ["Kein zulässiger Impuls gefunden", "No admissible sequence found"],
      thermal_estimate_stale: ["Zustandsschätzung veraltet", "Thermal estimate is stale"],
      consider_short_ventilation: ["Kurz lüften", "Consider brief ventilation"],
      check_conditions_before_ventilation: ["Außenbedingungen vor dem Lüften prüfen", "Check outdoor conditions before ventilating"],
      consider_closing_windows: ["Fenster wieder schließen", "Consider closing the windows"],
      check_particle_sources_and_outdoor_air: ["Feinstaubquelle und Außenluft prüfen", "Check particle sources and outdoor air"],
      co2_above_target: ["CO₂ über Zielwert", "CO₂ above target"], humidity_above_target: ["Luftfeuchte über Zielwert", "Humidity above target"],
      pm25_above_target: ["Feinstaub über Zielwert", "PM2.5 above target"], voc_above_target: ["VOC-Index über Zielwert", "VOC index above target"],
      temperature_above_target: ["Temperatur über Zielwert", "Temperature above target"],
    };
    return labels[code]?.[this.languageIndex] ?? String(code ?? "—").replaceAll("_", " ");
  }

  async planningAction(action, payload = {}) {
    if (this.planningBusy || !this.live?.can_admin) return;
    this.planningBusy = true;
    const session = this.live.snapshot.publication?.runtime_id;
    const sameSession = () => this.live?.can_admin && session === this.live.snapshot.publication?.runtime_id;
    try {
      const result = await this._hass.callWS({type: "thermotwin/planning", action, payload,
        revision: this.baseRevision, settings_revision: this.planningForm?.revision ?? this.planningInfo?.settings_revision ?? 0});
      if (!sameSession()) return;
      if (action === "preview") this.heatPlan = result;
      else if (action === "status") {
        this.planningInfo = result;
        this.heatPlan = result.last_plan;
      } else {
        const updated = await this._hass.callWS({type: "thermotwin/planning", action: "status"});
        if (!sameSession()) return;
        this.planningInfo = updated;
        this.heatPlan = updated.last_plan;
        if (action === "settings") this.planningForm = null;
      }
    } catch (error) {
      if (sameSession()) this.showError(error);
    } finally {
      this.planningBusy = false;
      if (this.tab === "planning" && sameSession()) this.render();
    }
  }

  planningView() {
    const info = this.planningInfo, plan = this.heatPlan;
    const content = node("div", {}, this.section("planning",
      node("div", {class: "actions"}, this.action("planLoad", () => this.planningAction("status")),
        this.action("planRun", () => this.planningAction("preview"), {class: "primary"})),
      this.hint(info?.qualified ? "planQualified" : "planShadow"),
      ...(!this.live.snapshot.model_lab?.started || !this.live.snapshot.local_control?.started ? [this.hint("planPrerequisites")] : [])));
    const evidence = (key, value) => node("details", {}, node("summary", {}, this.t(key)),
      node("pre", {style: "white-space:pre-wrap;overflow-wrap:anywhere"}, JSON.stringify(value ?? {}, null, 2)));
    if (plan) {
      const rows = Object.entries(plan.comfort ?? {}).map(([room, row]) => [
        byId(this.live.config.rooms, room)?.name ?? room, this.formatNumber(row.minimum_slack_k, " K"),
        this.formatNumber(row.nominal_slack_k, " K"), this.formatTime(row.nominal_deadline), this.planningLabel(row.reason)]);
      content.append(this.section("planRoom", node("p", {"data-plan-reason": plan.reason}, this.planningLabel(plan.reason)),
        this.table(["room", "planMinGap", "planNomGap", "deadline", "reason"], rows)),
        this.section("planSeq", this.table(["planPeriod", "group", "planRequest", "planDuty", "reason"],
          (plan.actuator_steps ?? []).map(row => [this.formatTime(row.period_at ?? row.earliest),
            (row.groups ?? []).join(", ") || "—", this.formatNumber(row.requested_duty, " %"),
            this.formatNumber(row.feasible_duty, " %"), this.planningLabel(row.reason)])),
          evidence("planTechnical", {solver: plan.solver, projections: plan.predicted_room_temperatures, energy: plan.energy,
            terminal: plan.terminal, model: plan.model_version, generated_at: plan.generated_at, accepted_before: plan.accepted_before})));
      const cooling = Object.entries(plan.comfort ?? {}).flatMap(([room, detail]) =>
        (detail.unavoidable_upper?.episodes ?? []).map(episode => [
          byId(this.live.config.rooms, room)?.name ?? room, this.t(episode.scenario === "warmer_no_opening" ? "planWarmScenario" : "planNominalScenario"), this.formatTime(episode.started_at),
          this.formatNumber(episode.limit_c, " °C"), this.formatNumber(episode.slack_k, " K"),
          episode.passive_return_at ? this.formatTime(episode.passive_return_at) :
            this.t(episode.passive_end === "superseded" ? "planLimitChanged" : "planStillWarm"),
          this.formatTime(episode.validated_through)]));
      if (cooling.length) content.append(this.section("planCooling", this.table(
        ["room", "source", "planPeriod", "planCeiling", "planExcess", "planReturn", "planCoverage"], cooling)));
      this.acceptPlanButton = this.action("planApply", () => this.planningAction("apply", {plan_id: plan.plan_id}));
      this.planStaleMessage = this.hint("planStale");
      content.append(this.acceptPlanButton, this.planStaleMessage);
    } else this.acceptPlanButton = this.planStaleMessage = null;
    if (!info) return content;
    content.append(node("p", {"data-planning-revision": info.settings_revision}, this.t("planRevision"), " · ", String(info.settings_revision)));
    const assistance = info.assistance, energy = assistance.energy, settings = assistance.settings;
    const airRows = Object.entries(assistance.air).flatMap(([room, assessment]) =>
      Object.entries(assessment.channels).map(([name, value]) => [byId(this.live.config.rooms, room)?.name ?? room,
        name, this.formatNumber(value.value), value.unit]));
    const recommendation = item => {
      const row = node("p", {}, item.room, " · ", this.planningLabel(item.action), " · ", this.planningLabel(item.reason), " · ", this.formatTime(item.valid_until));
      const stamp = new Date(this.live.snapshot.time);
      if (!item.response && stamp < new Date(item.valid_until)) {
        const respond = response => this.planningAction("observations", {events: [{event_id: "response-" + crypto.randomUUID(),
          at: new Date(this.live.snapshot.time).toISOString(), room: item.room, kind: "resident_response",
          unit: "response", value: {recommendation_id: item.id, response}, origin: "synthetic"}]});
        row.append(this.action("planAcknowledge", () => respond("acknowledged")), this.action("planDismiss", () => respond("dismissed")));
      }
      return row;
    };
    content.append(this.section("planAir", this.table(["room", "source", "planObserved", "planUnit"], airRows),
      node("p", {}, this.t("planAirHistory"), " · ", String(assistance.ventilation_forecast.episode_count)),
      ...assistance.recommendations.slice(-8).reverse().map(recommendation), evidence("planTechnical", {forecast: assistance.ventilation_forecast,
        budget: assistance.ventilation_budget, air: assistance.air})),
      this.section("planEnergy", node("p", {}, this.t(energy.savings.saving_kwh == null ? "planMissing" : "planSaving"),
        energy.savings.saving_kwh == null ? "" : " · " + this.formatNumber(energy.savings.saving_kwh, " kWh")),
        node("p", {}, this.t("pump"), " · ", this.formatNumber(energy.pump.value, " " + energy.pump.unit)),
        evidence("planTechnical", energy)));
    const form = this.planningForm ??= {revision: info.settings_revision, ...info.settings,
      learn: settings.anticipation.learning_enabled, anticipate: settings.anticipation.active_enabled,
      power: settings.energy.pump?.power_w ?? "", notification: settings.air.notification_channel ?? "", extra: ""};
    const save = () => {
      try {
        const extra = form.extra ? readObject(form.extra) : {};
        const assistanceSettings = {...extra, air: {notification_channel: form.notification || null, ...extra.air}, anticipation: {learning_enabled: form.learn, active_enabled: form.anticipate,
          ...extra.anticipation}};
        if (form.power !== "") assistanceSettings.energy = {...extra.energy, pump: {power_w: Number(form.power),
          power_source: "operator_estimate", ...extra.energy?.pump}};
        this.planningAction("settings", {enabled: form.enabled, horizon_h: Number(form.horizon_h), budget_s: Number(form.budget_s),
          assistance: assistanceSettings});
      } catch { this.controllerError("controllerInvalidSettings"); }
    };
    content.append(this.section("planSave", this.select(this.t("planWindow"), String(form.horizon_h),
      [24, 48, 72].map(h => [String(h), h + " h"]), value => { form.horizon_h = value; }),
      this.input(this.t("planBudget"), form.budget_s, v => { form.budget_s = v; }, {type: "number", min: 1, max: 20}),
      this.input(this.t("planPower"), form.power, v => { form.power = v; }, {type: "number", min: 0, step: "any"}),
      this.checkbox(this.t("planEnabled"), form.enabled, v => { form.enabled = v; }), this.hint("planPacing"),
      this.select(this.t("planDelivery"), form.notification, [["", this.t("planLocal")], ["persistent_notification", this.t("planHANotice")]], v => { form.notification = v; }),
      this.checkbox(this.t("planLearn"), form.learn, v => { form.learn = v; }),
      this.checkbox(this.t("planAnticipate"), form.anticipate, v => { form.anticipate = v; }),
      this.controllerJSON("planSettingsJson", form.extra, v => { form.extra = v; }),
      this.action("planSave", save), this.action("planResetDraft", () => { this.planningForm = null; this.planningAction("status"); }), evidence("planAudit", info.audit)));
    const configuration = node("div");
    content.append(this.section("planConfiguration", configuration));
    import("./planning-configuration.js").then(({mountConfiguration}) => {
      if (configuration.isConnected) mountConfiguration(this, configuration);
    }).catch(error => { if (configuration.isConnected) this.showError(error); });
    return content;
  }

  requestOperations(action, payload = {}) {
    const installation = this.live?.snapshot.publication?.runtime_id;
    return this.request("operations", {action, payload}, result => {
      if (!this.live?.can_admin || this.live.snapshot.publication?.runtime_id !== installation || this.tab !== "operations") return;
      if (action === "diagnostics") {
        const url = URL.createObjectURL(new Blob([JSON.stringify(result, null, 2)], {type: "application/json"}));
        const link = node("a", {href: url, download: "thermotwin-diagnostics.json"});
        link.click();
        setTimeout(() => URL.revokeObjectURL(url), 1000);
      } else {
        this.operationStatus = result;
        this.render();
      }
    });
  }

  operationsView() {
    const status = this.operationStatus;
    const section = this.section("storagePolicy");
    if (!status) {
      section.append(this.action("retry", () => this.requestOperations("status")));
      return section;
    }
    for (const [label, bytes] of [["projectSpace", status.bytes], ["freeSpace", status.free_bytes]]) {
      section.append(node("p", {}, this.t(label) + " · " + this.formatNumber(bytes / 1048576, " MiB")));
    }
    if (status.maintenance_error) section.append(node("p", {role: "alert"}, this.t("storageError")));
    const form = node("form", {class: "stack"});
    const fields = node("div", {class: "fields"});
    const retention = {...status.retention};
    for (const key of ["raw_days", "decision_days", "quality_days"]) {
      fields.append(this.input(this.t(key), retention[key], value => {retention[key] = Number(value);},
        {type: "number", min: 1, max: 3650, step: 1, required: ""}));
    }
    const confirm = node("input", {type: "checkbox"});
    form.append(fields, node("label", {}, confirm, this.t("shorterPolicy")),
      node("button", {type: "submit"}, this.t("savePolicy")));
    form.onsubmit = event => {
      event.preventDefault();
      this.requestOperations("retention", {expected: status.retention, retention, confirm_reduction: confirm.checked});
    };
    section.append(form, this.action("safeDiagnostics", () => this.requestOperations("diagnostics")));
    return node("div", {class: "stack"}, section, this.section("pilotSite", this.hint("pilotState")));
  }

  setTab(tab) {
    this.tab = tab;
    this.render();
    this.shadowRoot.querySelector('[aria-current="page"]')?.focus();
    if (tab === "observe") this.requestObservation();
    if (tab === "planning") this.planningAction("status");
    if (tab === "operations") this.requestOperations("status");
    if (tab === "model" && this.live?.snapshot.model_lab?.started) {
      this.learningRefreshAt = 0;
      this.requestModel("report")?.finally(() => this.refreshLearningInfo());
    }
  }

  render() {
    if (!this.isConnected) return;
    this.pilotView = null;
    this.comfortDialog?.close();
    this.installationDialog?.close();
    this.saveButton = this.discardButton = this.stepButton = this.automaticButton = this.previewButton = null;
    this.liveData = this.roomData = this.circuitData = this.previewData = null;
    this.weekButton = this.weekData = null;
    this.observationSummary = this.observationQuality = this.observationMeters = this.observationWeather = null;
    this.controllerSummary = this.controllerRooms = this.controllerValveTable = this.controllerActuators = this.controllerReports = null;
    this.controllerVentilation = null;
    this.controllerWatchdog = null;
    this.modelData = this.learningData = this.learningArchiveData = this.learningStopButton = this.learningDraftStatus = null;
    this.learningSettingsData = null;
    this.modelActions = [];
    this.modelDraftStatus = null;
    this.abortTrialButton = null;
    this.modelCancelStatus = null;
    this.controllerButtons = [];
    this.bar = this.editor = null;
    this.overrideHeadings = [];
    this.menu = node("ha-menu-button");
    const header = node("header", {}, this.menu, node("h1", {}, this.t("title")));
    const main = node("main");
    this.notice = node("div", {class: "notice", role: "status", "aria-live": "polite"});
    this.status = node("p", {role: "status", "aria-live": "polite"});
    if (["observe", "pilot"].includes(this.live?.mode)) {
      const pilot = this.live.mode === "pilot";
      if (pilot) main.append(node("div", {class: "comfort-row pilot-bar"},
        node("h2", {class: "danger"}, this.t("pilotLive")), this.pilotStop()));
      main.append(this.notice, this.live.can_admin
        ? node("div", {}, pilot ? this.pilotControls() : "",
          node("div", {class: "observe-title"}, pilot ? "" : node("h2", {}, this.t("observe")),
          node("div", {class: "actions"},
            this.action("installation", () => { this.installationDialog = new InstallationDialog(this, node); },
              {"aria-haspopup": "dialog"}),
            this.action("comfort", () => { this.comfortDialog = new ComfortDialog(this); }, {"aria-haspopup": "dialog"}))),
          this.observe())
        : this.hint("observeAccess"));
    } else if (this.live) {
      const menu = node("nav", {"aria-label": this.t("title")});
      const tabs = ["overview", "week", "programs", "topology", "overrides"];
      if (this.live.can_admin) tabs.push("observe", "controller", "model", "planning", "operations");
      for (const tab of tabs) {
        const button = this.action(tab, () => this.setTab(tab));
        if (tab === this.tab) button.setAttribute("aria-current", "page");
        menu.append(button);
      }
      main.append(menu, this.notice);
      if (this.canEdit) {
        this.abortTrialButton = this.action("modelAbort", () => this.cancelModelTrial(), {class: "danger"});
        this.modelCancelStatus = node("span", {role: "status", "aria-live": "polite"});
        this.learningStopButton = this.action("learningCancel", () => this.cancelLearning(), {class: "danger"});
        main.append(node("div", {class: "actions stack model-stop"}, this.abortTrialButton, this.modelCancelStatus,
          this.learningStopButton));
      }
      if (!this.canEdit) main.append(this.hint("readOnly"));
      const content = {
        overview: () => this.overview(),
        week: () => this.week(),
        programs: () => this.programs(),
        topology: () => this.topology(),
        overrides: () => this.overrides(),
        observe: () => this.observe(),
        controller: () => this.controller(),
        model: () => this.modelView(),
        planning: () => this.planningView(),
        operations: () => this.operationsView(),
      };
      this.editor = content[this.tab]();
      main.append(this.editor);
      if (this.canEdit) main.append(this.actionBar());
    } else {
      main.append(this.notice, this.error
        ? this.action("retry", () => { this.error = ""; this.render(); this.refresh(); })
        : node("p", {role: "status"}, this.t("loading")));
    }
    this.shadowRoot.replaceChildren(node("style", {}, styles), header, main);
    if (this.pilotView) this.pilotRequest("status");
    this.updateLive();
    this.updateStatus();
  }

  actionBar() {
    this.saveButton = this.action("onSave", () => this.reviewSave(), {class: "primary"});
    this.discardButton = this.action("discard", () => {
      this.error = "";
      this.saved = false;
      this.accept(this.live, true);
    });
    this.bar = node("section", {class: "bar"}, node("div", {class: "actions"}, this.saveButton, this.discardButton), this.status);
    return this.bar;
  }

  updateStatus() {
    if (!this.notice) return;
    const notice = this.stale ? this.t("revision") : this.error || this.connectionError || "";
    if (this.notice.textContent !== notice) this.notice.textContent = notice;
    this.notice.classList.toggle("error", Boolean(notice));
    if (this.editor) this.editor.inert = Boolean(this.saving);
    if (this.bar && this.live && this.canEdit) {
      this.bar.hidden = !(this.dirty || this.saved);
      const state = this.dirty ? this.t("pending") : this.saved ? this.t("saved") : "";
      if (this.status.textContent !== state) this.status.textContent = state;
      this.saveButton.disabled = this.busy || this.stale || !this.dirty;
      this.discardButton.disabled = this.busy || !this.dirty;
    }
    if (this.stepButton) this.stepButton.disabled = this.busy;
    if (this.automaticButton) this.automaticButton.disabled = this.busy;
    if (this.previewButton) this.previewButton.disabled = this.busy;
    if (this.weekButton) this.weekButton.disabled = this.busy || !this.weekRoom;
    for (const [button, available] of this.controllerButtons ?? []) {
      button.disabled = this.busy || !this.canEdit || !available();
    }
    for (const [button, available] of this.modelActions ?? []) {
      button.disabled = this.busy || this.modelCancelling || !available();
    }
    if (this.modelDraftStatus) this.modelDraftStatus.hidden = !this.modelDraftIsStale;
    if (this.learningDraftStatus) this.learningDraftStatus.hidden = !this.learningDraftIsStale;
    if (this.learningStopButton) {
      this.learningStopButton.hidden = !this.live?.can_admin || !this.learningJobRunning;
      this.learningStopButton.disabled = Boolean(this.learningCancelling);
      this.learningStopButton.textContent = this.t(this.learningCancelling ? "learningCancelling" : "learningCancel");
    }
    if (this.abortTrialButton) {
      this.abortTrialButton.disabled = Boolean(this.modelCancelling);
      this.abortTrialButton.textContent = this.t(this.modelCancelling ? "modelStopping" : "modelAbort");
      const acknowledgement = this.modelCancelAcknowledged ? this.t("modelResidentCancelled") : "";
      if (this.modelCancelStatus.textContent !== acknowledgement) this.modelCancelStatus.textContent = acknowledgement;
    }
  }

  formatNumber(value, unit = "") {
    return Number.isFinite(value)
      ? `${new Intl.NumberFormat(this.languageIndex === 0 ? "de" : "en", {maximumFractionDigits: 2}).format(value)}${unit}`
      : "—";
  }

  formatTime(value) {
    return value ? value.replace("T", " ") : "—";
  }

  state(value) {
    return typeof value === "boolean" ? this.t(value ? "on" : "off") : "—";
  }

  table(keys, records) {
    if (!records?.length) return this.hint("empty");
    const headings = keys.map(key => node("th", {scope: "col"}, this.t(key)));
    const rows = records.map(record => node("tr", {}, ...record.map(value => node("td", {}, value))));
    return node("div", {class: "table", tabindex: "0"},
      node("table", {}, node("thead", {}, node("tr", {}, ...headings)), node("tbody", {}, ...rows)));
  }

  roomTable(rooms, includeTemperature = true) {
    const showZones = this.live.config.zones?.length > 0;
    const keys = ["room", ...(showZones ? ["zone"] : []), ...(includeTemperature ? ["roomTemp"] : []),
      "band", "deadline", "source"];
    const values = rooms?.map(room => [
      room.name ?? byId(this.live.config.rooms, room.id)?.name ?? room.id,
      ...(showZones ? [this.zoneName(room.zone_id, room.id)] : []),
      ...(includeTemperature ? [room.room_temperature == null
        ? this.t("unavailableSensor") : this.formatNumber(room.room_temperature, " °C")] : []),
      this.formatBand([room.target_min, room.target_nominal, room.target_max]),
      this.formatTime(room.target_deadline),
      this.formatSource(room),
    ]);
    return this.table(keys, values);
  }

  formatSource(room, includePoint = false) {
    const program = byId(this.live.config.programs, room.target_source_id);
    const isOverride = room.target_source === "override";
    const source = isOverride
      ? byId(this.live.config.overrides, room.target_source_id)?.reason ?? this.t("overrides")
      : program?.name ?? this.t("program");
    const point = !isOverride && includePoint ? byId(program?.points ?? [], room.target_point_id) : null;
    return [source, point?.local_time, room.transition_conflict ? this.t("conflict") : "",
      room.displaced_override_ids?.length ? this.t("displaced") : ""].filter(Boolean).join(" · ");
  }

  zoneName(id, roomId) {
    const config = this.live.config;
    return byId(config.zones ?? [], id)?.name
      ?? (id !== roomId ? byId(config.rooms, id)?.name : undefined)
      ?? this.t("implicitZone");
  }

  formatBand(band) {
    if (band[2] === null && allFinite(band.slice(0, 2))) {
      return band.slice(0, 2).map(value => this.formatNumber(value)).join(" / ") + " / — °C";
    }
    return allFinite(band) ? band.map(value => this.formatNumber(value)).join(" / ") + " °C" : "—";
  }

  emptyObservationBinding() {
    return {entity_id: "", kind: "room_temperature", room_id: "", enabled: true};
  }

  async requestObservation(command = "observe", data = {}, saved = null) {
    if (!this.live?.can_admin || this.observationPending) return;
    this.observationPending = true;
    this.observationError = "";
    if (saved) this.observationSaved = "";
    this.updateObservationStatus();
    try {
      const result = await this._hass.callWS({type: `thermotwin/${command}`, ...data});
      if (!this.live?.can_admin) return;
      this.observationResult = result;
      if (saved) this.observationSaved = saved();
      this.updateObservation();
    } catch (error) {
      this.observationError = String(error?.message ?? error?.code ?? this.t("failures"));
    } finally {
      this.observationPending = false;
      this.observationRefreshAt = Date.now() + 10000;
      this.updateObservationStatus();
    }
  }

  updateObservationStatus() {
    if (this.tab !== "observe" || !this.observationStatus) return;
    const message = this.observationError || (this.observationSaved ? this.t(this.observationSaved) : "");
    this.observationStatus.textContent = message;
    this.observationStatus.classList.toggle("error", Boolean(this.observationError));
    for (const button of [this.observationBindButton, this.observationMeterButton, this.observationRefreshButton]) {
      if (button) button.disabled = Boolean(this.observationPending);
    }
  }

  pilotStop() {
    if (this.live?.mode !== "pilot" || !this.live.can_admin) return "";
    return this.action("pilotStop", () => this.pilotRequest("stop"), {class: "pilot-stop"});
  }

  pilotControls() {
    const zone = this.select(this.t("pilotZone"), "", [], () => this.updatePilot());
    const view = this.pilotView = {
      select: zone.querySelector("select"), status: node("p", {class: "pilot-status", role: "status"}, this.t("pilotWait")),
      error: node("p", {role: "alert", class: "error"}),
      manual: node("div", {role: "status"}),
      test: this.action("pilotTest", () => this.pilotRequest("arm_test")),
      heat: this.action("pilotHeat", () => this.pilotRequest("arm_heat")),
    };
    view.test.disabled = view.heat.disabled = view.select.disabled = true;
    return this.section("pilotOnce", view.status, view.error, view.manual, node("div", {class: "fields"}, zone, view.test, view.heat),
      this.hint("pilotRelease"));
  }

  updatePilot() {
    const view = this.pilotView;
    const {state, select, test, heat} = view;
    const zones = Object.entries(state?.zones ?? {});
    const choices = JSON.stringify(zones.map(([key, z]) => [key, z.name]));
    if (choices !== view.choices) {
      const selected = select.value;
      select.replaceChildren(node("option", {value: ""}, this.t("pilotSelect")),
        ...zones.map(([key, z]) => node("option", {value: key}, z.name)));
      if (zones.some(([key]) => key === selected)) select.value = selected;
      view.choices = choices;
    }
    const available = state?.phase === "idle" && state.pause_remaining_s === 0
      && Number.isSafeInteger(state.test_s) && state.test_s > 0
      && !view.command && !this.connectionError;
    const zone = state?.zones[select.value];
    select.disabled = !available || !zones.length;
    if (state) view.manualZones = state.manual_zones ?? {};
    const manual = view.manualZones ?? {};
    const manualKey = JSON.stringify([manual, state?.phase, state?.test_s, view.command]);
    if (view.manualKey !== manualKey) {
      view.manualKey = manualKey;
      view.manual.replaceChildren(...Object.entries(manual).map(([key, name]) => {
        const resume = this.action("pilotAutomatic", () => this.pilotRequest("resume_automatic", key), {
          "aria-label": this.t("pilotAutomatic") + " · " + name,
        });
        resume.disabled = state?.phase !== "idle" || state.test_s === 0 || Boolean(view.command);
        return node("div", {class: "comfort-row"}, node("span", {}, this.t("pilotManual") + " · " + name), resume);
      }));
    }
    test.disabled = select.disabled || !zone || Object.hasOwn(manual, select.value);
    heat.disabled = test.disabled || ![15, 30, 60].includes(zone?.minutes);
    test.textContent = this.t("pilotTest") + (state?.test_s > 0 ? " · " + this.formatNumber(state.test_s, " s") : "");
    heat.textContent = this.t("pilotHeat") + (zone?.minutes > 0 ? " · " + this.formatNumber(zone.minutes, " min") : "");
    const phases = {
      idle: ["Kein Impuls aktiv", "No active pulse"], armed: ["Warte auf Freigabe vor Ort", "Waiting for local enable"],
      opening: ["Ventile öffnen", "Opening valves"], starting: ["Pumpe startet", "Starting pump"],
      running: ["Pumpe läuft", "Pump running"], stopping: ["Pumpe stoppt", "Stopping pump"],
      coasting: ["Nachlauf", "Coasting"], closing: ["Ventile schließen", "Closing valves"],
    };
    const summary = !state ? this.t("pilotError") : [
      phases[state.phase]?.[this.languageIndex] ?? this.t("pilotError"), state.zones[state.zone]?.name,
      state.test_s === 0 || !zones.length ? this.t("pilotLocked") : "",
      state.remaining_s > 0 ? this.formatNumber(state.remaining_s, " s") : "",
      state.pause_remaining_s > 0 ? "Pause " + this.formatNumber(state.pause_remaining_s, " s") : "",
      state.reason,
    ].filter(Boolean).join(" · ");
    const message = view.command === "stop" ? this.t("pilotStopping") : summary;
    if (view.status.textContent !== message) view.status.textContent = message;
    for (const dialog of this.shadowRoot.querySelectorAll("dialog[open] .pilot-stop")) {
      dialog.title = message;
      let output = dialog.parentNode.querySelector(".pilot-status");
      if (!output) {
        output = node("span", {role: "status", class: "pilot-status"});
        dialog.parentNode.append(output);
      }
      output.textContent = view.error.textContent || message;
    }
  }

  async pilotRequest(action, manualZone) {
    const view = this.pilotView;
    if (!view || this.live?.mode !== "pilot" || !this.live.can_admin) return;
    if (action === "status" && (view.command || view.reading)) return;
    const msg = {type: "thermotwin/pilot", action};
    if (action === "resume_automatic") {
      if (view.command || !Object.hasOwn(view.state?.manual_zones ?? {}, manualZone)) return;
      msg.zone = manualZone;
    }
    if (action === "arm_test" || action === "arm_heat") {
      const button = action === "arm_test" ? view.test : view.heat;
      const zone = view.select.value;
      if (button.disabled || !zone || this.connectionError || view.command) return;
      if (!window.confirm([this.t("pilotConfirm"), view.state.zones[zone].name + " · " + button.textContent,
        this.t("pilotRelease")].join("\n\n"))) return;
      const duration_s = action === "arm_test" ? view.state.test_s : view.state.zones[zone].minutes * 60;
      Object.assign(msg, {zone, confirmed: true, duration_s});
    }
    // Stop can always supersede an in-flight read or arm. Late replies must
    // not re-enable a control, overwrite stop feedback or cross a mode change.
    const token = view.token = {};
    view.reading = action === "status";
    if (!view.reading) {
      view.command = action;
      view.error.textContent = "";
      this.updatePilot();
    }
    try {
      const result = await this._hass.callWS(msg);
      if (view !== this.pilotView || token !== view.token) return;
      view.state = result;
    } catch {
      if (view !== this.pilotView || token !== view.token) return;
      view.state = null;
      if (!view.reading) {
        const key = {stop: "pilotStopError", resume_automatic: "pilotAutomaticError"}[action];
        view.error.textContent = this.t(key ?? "pilotBlocked");
      }
    } finally {
      if (view === this.pilotView && token === view.token) {
        view.command = null;
        view.reading = false;
        this.updatePilot();
      }
    }
  }

  observe() {
    const forecast = document.createElement("thermotwin-room-forecast");
    if (["observe", "pilot"].includes(this.live?.mode) && this.live?.can_admin) {
      forecast.setConfig({configure: this.live.mode !== "pilot", pilot: this.live.mode === "pilot"});
      forecast.hass = this._hass;
      this.roomForecastCard = forecast;
    } else {
      forecast.hidden = true;
    }
    this.observationSummary = node("div", {class: "observe-summary"});
    this.observationQuality = node("div", {class: "observe-table"});
    this.observationMeters = node("div");
    this.observationWeather = node("div");
    this.observationBindingForm = node("div", {class: "stack"});
    this.observationMeterForm = node("div", {class: "stack"});
    this.observationStatus = node("p", {role: "status", "aria-live": "polite"});
    this.observationRefreshButton = this.action("retry", () => this.requestObservation());
    if (this.live.mode === "pilot") this.observationBindingForm.append(this.hint("pilotReadOnly"));
    else this.renderObservationBinding();
    this.renderObservationMeter();
    this.updateObservation();
    this.updateObservationStatus();
    return node("div", {}, forecast,
      this.section("observeQuality", this.live.mode === "pilot" ? "" : this.hint("observePassive"), this.observationSummary,
        node("div", {class: "actions"}, this.observationRefreshButton), this.observationStatus),
      this.section("observeBindings", this.observationQuality, this.observationBindingForm),
      this.section("observeMeters", this.observationMeters, this.observationMeterForm),
      this.section("observeForecast", this.observationWeather));
  }

  updateObservation() {
    const result = this.observationResult;
    if (!this.observationSummary) return;
    if (!result) {
      this.observationSummary.replaceChildren(this.hint("loading"));
      return;
    }
    this.observationSummary.replaceChildren(node("p", {}, this.t("observeWindow"), " · ",
      this.observationTime(result.start), " – ", this.observationTime(result.end)));
    const bindingRows = result.bindings.map(binding => {
      const quality = result.quality[binding.signal_id];
      const freshness = quality?.freshness;
      const latest = quality?.latest;
      const status = freshness?.state_status === "unchanged" ? "observeUnchanged"
        : freshnessLabels[freshness?.status] ?? "observeUnknown";
      const limit = binding.max_age_seconds ?? freshness?.warning_seconds;
      const limitText = Number.isFinite(limit)
        ? this.t("observeAgeLimit") + " " + this.formatNumber(limit, " s")
        : freshness?.state_status === "unchanged" ? this.t("observeNoExpiry") : "";
      const relevance = quality?.heating_relevance === "pump_off" ? "observePumpOff"
        : quality?.heating_relevance === "pump_command_off" ? "observePumpIdle" : "";
      const age = Number.isFinite(freshness?.age_seconds)
        ? `${this.t("observeLatestAge")} ${this.formatNumber(freshness.age_seconds, " s")}` : "";
      const source = binding.source === "simulation" || binding.origin === "synthetic" ? "observeSynthetic" : "observeLocal";
      const room = byId(this.live.config?.rooms ?? [], binding.room_id)?.name ?? binding.room_id;
      const kind = observationKinds.find(([value]) => value === binding.kind)?.[1];
      const statusLabel = {1: "observeOccupancyHome", 2: "observeOccupancyVisit",
        3: "observeOccupancyVacation", 4: "observeOccupancyUnclear"};
      const state = binding.kind === "presence_state" ? this.t(statusLabel[latest?.value] ?? "observeUnknown")
        : latest?.value_type === "binary" ? this.state(Boolean(latest.value))
        : this.formatNumber(latest?.value, latest?.unit ? ` ${latest.unit}` : "");
      const coverage = quality?.usable_coverage_fraction ?? quality?.coverage_fraction;
      const partial = quality?.start && Date.parse(quality.start) > Date.parse(result.start);
      const edit = this.action("observeEditBinding", () => {
        this.observationBinding = {...binding};
        this.renderObservationBinding();
        this.updateObservationStatus();
        this.observationBindingForm.querySelector("input").focus();
      }, {"data-binding": binding.signal_id, "aria-label": `${this.t("observeEditBinding")} ${binding.entity_id}`});
      return [binding.entity_id, [kind ? this.t(kind) : binding.kind, room].filter(Boolean).join(" · "),
        node("div", {}, this.t(source), binding.enabled ? "" : node("div", {class: "hint"}, this.t("observeDisabled"))),
        state,
        node("div", {}, Number.isFinite(coverage) ? this.formatNumber(coverage * 100, " %") : "—",
          partial ? node("div", {class: "hint"}, this.t("observeSince"), " ", this.observationTime(quality.start)) : ""),
        node("div", {}, this.t(status), age ? node("div", {class: "hint"}, age) : "",
          limitText ? node("div", {class: "hint"}, limitText) : "",
          freshness?.last_report_at ? node("div", {class: "hint"}, this.t("observeLastReport"), " · ",
            this.observationTime(freshness.last_report_at)) : "",
          freshness?.last_change_at ? node("div", {class: "hint"}, this.t("observeChanged"), " · ",
            this.observationTime(freshness.last_change_at)) : "",
          relevance ? node("div", {class: "hint"}, this.t(relevance)) : "",
          freshness?.critical_max_age_missing ? node("div", {class: "hint danger"}, this.t("observeNeedsMaxAge")) : "",
          quality?.confirmation_required ? node("div", {class: "hint"}, this.t("observeConfirm")) : ""),
        Number.isFinite(quality?.gaps?.length) ? quality.gaps.length : "—", ...(this.live.mode === "pilot" ? [] : [edit])];
    });
    const focused = this.shadowRoot.activeElement?.dataset.binding;
    this.observationQuality.replaceChildren(this.table([
      "observeEntity", "observeKind", "source", "observeLastValue", "observeCoverage", "observeFreshness",
      "observeGaps", ...(this.live.mode === "pilot" ? [] : ["observeEditBinding"]),
    ], bindingRows));
    if (focused) {
      Array.from(this.observationQuality.querySelectorAll("button"))
        .find(button => button.dataset.binding === focused)?.focus({preventScroll: true});
    }
    this.renderObservationMeters(result.meters);
    const forecast = result.forecasts;
    const counts = [
      [forecast?.eligible_observed_points, "observeLocal"], [forecast?.eligible_synthetic_points, "observeSynthetic"],
    ].filter(([count]) => count > 0);
    this.observationWeather.replaceChildren(forecast?.status === "missing" ? this.hint("observeForecastMissing") : "",
      ...counts.map(([count, label]) => node("p", {}, this.t("observeForecastPoints"), " · ", this.t(label), " ", count)));
  }

  observationTime(value) {
    return this.formatTime(value?.replace(/\.\d+(?=[+-]|Z)/, ""));
  }

  observationEnergy(value) {
    const format = new Intl.NumberFormat(this.languageIndex === 0 ? "de" : "en", {maximumSignificantDigits: 15});
    return Number.isFinite(value) ? `${format.format(value)} kWh` : "—";
  }

  renderObservationBinding() {
    const binding = this.observationBinding;
    const kinds = observationKinds.map(([id, label]) => [id, this.t(label)]);
    const rooms = [["", this.t("none")], ...(this.live.config?.rooms ?? []).map(({id, name}) => [id, name])];
    const roomField = ["observe", "pilot"].includes(this.live.mode)
      ? this.input(this.t("room"), binding.room_id ?? "", value => { binding.room_id = trim(value); }, {maxlength: 100})
      : this.select(this.t("room"), binding.room_id ?? "", rooms, value => { binding.room_id = value; });
    this.observationBindButton = this.action("observeBind", () => this.saveObservationBinding(), {class: "primary"});
    const reset = this.action("observeNewBinding", () => {
      this.observationBinding = this.emptyObservationBinding();
      this.renderObservationBinding();
      this.updateObservationStatus();
      this.observationBindingForm.querySelector("input").focus();
    });
    this.observationBindingForm.replaceChildren(node("div", {class: "fields"},
      this.input(this.t("observeEntity"), binding.entity_id, value => { binding.entity_id = value; }),
      this.select(this.t("observeKind"), binding.kind, kinds, value => { binding.kind = value; }),
      roomField,
      this.number("observeMaxAge", binding, "max_age_seconds", true, {optional: true, minimum: 0})),
    this.hint("observeAgeHint"),
    node("div", {class: "actions stack"},
      this.checkbox(this.t("observeEnabled"), binding.enabled, enabled => { binding.enabled = enabled; }),
      this.observationBindButton, reset));
  }

  saveObservationBinding() {
    const form = this.observationBinding;
    const entity_id = trim(form.entity_id);
    const maximum = form.max_age_seconds;
    if (!/^[a-z0-9_]+\.[a-z0-9_]+$/.test(entity_id)
        || maximum != null && (!Number.isFinite(maximum) || maximum <= 0)) {
      this.observationError = this.t("observeInvalidBinding");
      this.updateObservationStatus();
      return;
    }
    const binding = {entity_id, kind: form.kind, room_id: form.room_id || null, enabled: form.enabled};
    if (maximum != null) binding.max_age_seconds = maximum;
    this.requestObservation("observe_bind", {binding}, () => "observeBindingSaved");
  }

  renderObservationMeters({readings = [], intervals = []} = {}) {
    const label = (values, id) => {
      const key = values.find(([value]) => value === id)?.[1];
      return key ? this.t(key) : "—";
    };
    const recorded = readings.map(reading => {
      const needsReview = reading.status === "needs_review";
      const conflicting = reading.conflict_resolved === false;
      const correction = needsReview ? this.action(conflicting ? "observeReviewReading" : "observeCorrectMeter", () => {
        this.observationReading = {
          meter_id: reading.meter_id, measurement_boundary: reading.measurement_boundary, timestamp: reading.timestamp,
          cumulative_energy_kwh: conflicting ? undefined : reading.cumulative_energy_kwh,
          display_resolution: conflicting ? undefined : reading.display_resolution,
          action: conflicting ? "confirm_reading" : "reading",
          note: reading.note, photo_reference: reading.photo_reference,
        };
        this.observationCorrection = true;
        this.observationConflicts = conflicting ? reading.conflicting_readings : null;
        this.renderObservationMeter();
        this.updateObservationStatus();
        this.observationMeterForm.querySelector('select:not([disabled])').focus();
      }) : "";
      return [reading.meter_id, label(meterBoundaries, reading.measurement_boundary),
        this.observationTime(reading.timestamp), this.observationEnergy(reading.cumulative_energy_kwh),
        this.observationEnergy(reading.display_resolution), label(meterActions, reading.action),
        reading.note ?? "—", reading.photo_reference ?? "—",
        needsReview ? node("div", {}, node("p", {class: "hint danger"}, this.t("observeMeterReview")), correction) : "—"];
    });
    const differences = intervals.map(interval => [
      interval.meter_id, label(meterBoundaries, interval.measurement_boundary),
      `${this.observationTime(interval.start)} – ${this.observationTime(interval.end)}`,
      Number.isFinite(interval.energy_kwh)
        ? `${this.observationEnergy(interval.energy_kwh)} ± ${this.observationEnergy(interval.uncertainty_kwh)}`
        : interval.status === "needs_review" ? this.t("observeMeterReview") : label(meterActions, interval.status),
    ]);
    this.observationMeters.replaceChildren(this.table([
      "observeMeterId", "observeMeterBoundary", "observeMeterTime", "observeMeterValue", "observeResolution",
      "observeMeterAction", "observeNote", "observePhoto", "observeMeterReview",
    ], recorded), node("h3", {class: "stack"}, this.t("observeInterval")),
    this.table(["observeMeterId", "observeMeterBoundary", "observeWindow", "observeEnergy"], differences));
  }

  renderObservationMeter() {
    const reading = this.observationReading;
    const editable = !this.observationCorrection;
    const candidates = this.observationConflicts;
    const choices = values => values.map(([id, label]) => [id, this.t(label)]);
    this.observationMeterButton = this.action(candidates ? "observeConfirmReading" : "observeSaveMeter",
      () => this.saveObservationMeter(), {class: "primary"});
    const measurements = candidates
      ? [this.select(this.t("observeReadingCandidates"), reading.selection ?? "", [
        ["", this.t("none")],
        ...candidates.map((candidate, index) => [String(index),
          `${this.observationEnergy(candidate.cumulative_energy_kwh)} · ${this.t("observeResolution")} ${this.observationEnergy(candidate.display_resolution)}`]),
      ], value => {
        const selected = value === "" ? null : candidates[Number(value)];
        reading.selection = value;
        reading.cumulative_energy_kwh = selected?.cumulative_energy_kwh;
        reading.display_resolution = selected?.display_resolution;
      })]
      : [
        this.number("observeMeterValue", reading, "cumulative_energy_kwh", editable, {minimum: 0}),
        this.number("observeResolution", reading, "display_resolution", editable, {minimum: 0}),
        this.select(this.t("observeMeterAction"), reading.action, choices(meterActions), value => { reading.action = value; }),
      ];
    this.observationMeterForm.replaceChildren(node("div", {class: "fields"},
      this.input(this.t("observeMeterId"), reading.meter_id, editable && (value => { reading.meter_id = value; })),
      this.select(this.t("observeMeterBoundary"), reading.measurement_boundary, choices(meterBoundaries),
        editable && (value => { reading.measurement_boundary = value; })),
      this.input(this.t("observeMeterTime"), reading.timestamp, editable && (value => { reading.timestamp = value; }),
        {placeholder: "2026-01-05T07:00+01:00"}),
      ...measurements,
      this.input(this.t("observeNote"), reading.note, value => { reading.note = value; }),
      this.input(this.t("observePhoto"), reading.photo_reference, value => { reading.photo_reference = value; })),
    node("div", {class: "actions stack"}, this.observationMeterButton,
      this.observationCorrection ? this.action("observeCancelCorrection", () => this.resetObservationMeter()) : ""));
  }

  resetObservationMeter() {
    const reading = this.observationReading;
    this.observationCorrection = false;
    this.observationConflicts = null;
    this.observationReading = {
      meter_id: reading.meter_id, measurement_boundary: reading.measurement_boundary,
      display_resolution: reading.display_resolution, action: "reading", timestamp: "",
    };
    if (this.tab === "observe") {
      this.renderObservationMeter();
      this.updateObservationStatus();
      this.observationMeterForm.querySelector("input[placeholder]").focus({preventScroll: true});
    }
  }

  saveObservationMeter() {
    const reading = {...this.observationReading};
    delete reading.selection;
    reading.meter_id = trim(reading.meter_id);
    reading.timestamp = trim(reading.timestamp);
    if (this.observationConflicts && !allFinite([reading.cumulative_energy_kwh, reading.display_resolution])) {
      this.observationError = this.t("observeChooseReading");
      this.updateObservationStatus();
      return;
    }
    if (!reading.meter_id || !finiteDate(reading.timestamp)
        || !allFinite([reading.cumulative_energy_kwh, reading.display_resolution])
        || reading.cumulative_energy_kwh < 0 || reading.display_resolution <= 0) {
      this.observationError = this.t("observeInvalidMeter");
      this.updateObservationStatus();
      return;
    }
    if (this.observationCorrection && reading.action === "reading") {
      this.observationError = this.t("observeChooseCorrection");
      this.updateObservationStatus();
      return;
    }
    this.requestObservation("observe_meter", {reading}, () => {
      this.resetObservationMeter();
      return "observeSavedMeter";
    });
  }


  get localControl() {
    return this.live.snapshot.local_control ?? {};
  }

  controllerAction(key, handle, available = () => true) {
    const button = this.action(key, handle);
    this.controllerButtons.push([button, available]);
    return button;
  }

  runController(action, payload, revision = this.localControl.revision ?? 0, onSuccess = null) {
    if (!this.live.can_admin || !this.canEdit) return;
    this.request("controller", {api_version: 1, revision, action, payload: structuredClone(payload)}, result => {
      this.accept(result.config ? result : {...result, config: this.live.config});
      if (onSuccess && this.tab === "controller") onSuccess();
    });
  }

  controllerError(key) {
    this.error = this.t(key);
    this.updateStatus();
  }

  controllerJSON(key, value, change) {
    const field = node("textarea", {class: "controller-json", spellcheck: "false"});
    field.value = value;
    field.disabled = !change;
    if (change) field.oninput = () => change(field.value);
    return node("label", {class: "field"}, this.t(key), field);
  }

  controller() {
    const control = this.localControl;
    const form = this.controllerForm;
    const editable = this.canEdit;
    const content = node("div");
    this.controllerSummary = node("div");
    this.stopAdvice = node("div", {role: "alert", class: "error"});
    const virtual = this.section("controllerVirtual", this.controllerSummary, this.stopAdvice);
    content.append(virtual);
    if (!control.started) {
      virtual.append(node("div", {class: "actions stack"},
        this.select(this.t("controllerPreset"), form.preset, [
          ["reference", this.t("controllerReference")], ["flow_required", this.t("controllerFlow")],
        ], editable && (value => { form.preset = value; })),
        this.controllerAction("controllerCommission", () => this.runController("commission", {preset: form.preset}))));
      return content;
    }
    virtual.append(node("div", {class: "actions stack"},
      this.select(this.t("controllerStatus"), form.mode, ["READY", "FALLBACK", "OBSERVE", "OFF"].map(key => [key, key]),
        editable && (value => { form.mode = value; })),
      this.controllerAction("controllerApplyMode", () => this.runController("mode", {mode: form.mode})),
      this.controllerAction("controllerReset", () => this.runController("reset_fault", {})),
      this.select(this.t("step"), form.seconds, [
        ["1", this.t("second")], ["60", this.t("minute")], ["900", this.t("quarter")], ["3600", this.t("hour")],
      ], editable && (value => { form.seconds = value; })),
      this.controllerAction("advance", () => {
        this.request("advance", {seconds: Number(form.seconds)}, result => this.accept(result));
      })));
    this.controllerRooms = node("div");
    this.controllerValveTable = node("div");
    this.controllerActuators = node("div");
    this.controllerVentilation = node("div");
    this.controllerWatchdog = node("div", {role: "status", "aria-live": "polite"});
    const ventilation = node("details", {class: "card"}, node("summary", {}, this.t("controllerVentilation")),
      this.controllerVentilation);
    content.append(this.section("rooms", this.controllerRooms), ventilation, this.section("circuits", this.controllerValveTable),
      this.section("controllerActuators", this.controllerActuators),
      this.section("controllerWatchdog", this.controllerWatchdog, node("div", {class: "actions stack"},
        this.controllerAction("controllerWatchdogRun", () => this.runController("watchdog_test", {}),
          () => this.live.snapshot.pump_on === true))),
      this.controllerManual(),
      this.controllerSignals(), this.controllerProfile(), this.controllerPlan());
    this.controllerReports = Object.fromEntries([
      ["controllerPeriodReport", "period"], ["controllerQualification", "qualification"],
      ["safetyChannels", "critical_channels"], ["controllerJournal", "journal"], ["controllerCapabilities", "capabilities"],
    ].map(([label, key]) => {
      const report = node("pre", {tabindex: "0"});
      const details = node("details", {class: "card"}, node("summary", {}, this.t(label)), report);
      if (key === "qualification") details.append(node("div", {class: "actions stack"},
        this.controllerAction("controllerQualificationRun", () => this.runController("qualify", {}))));
      content.append(details);
      return [key, report];
    }));
    return content;
  }

  controllerManual() {
    const form = this.controllerForm;
    const editable = this.canEdit;
    const groups = Object.keys(this.localControl.valve_profiles ?? {});
    const selected = () => groups.filter(group => form.manualGroups.includes(group));
    const readDuration = () => {
      const duration = Number(form.manualDuration);
      const limit = this.localControl.profile?.execution_lease_s ?? Number.MAX_SAFE_INTEGER;
      return Number.isSafeInteger(duration) && duration > 0 && duration <= limit ? duration : null;
    };
    const online = () => this.localControl.operating_state === "MANUAL";
    return this.section("controllerManual", node("div", {class: "fields"},
      this.input(this.t("controllerManualDuration"), form.manualDuration,
        editable && (value => { form.manualDuration = value; }), {type: "number", min: 1, step: 1}),
      this.input(this.t("controllerManualDuty"), form.manualDuty,
        editable && (value => { form.manualDuty = value; }), {type: "number", min: 0, max: 100, step: "any"})),
    node("fieldset", {}, node("legend", {}, this.t("controllerManualGroups")),
      node("div", {class: "actions"}, ...groups.map(group =>
        this.checkbox(group, form.manualGroups.includes(group), editable && (checked => {
          form.manualGroups = checked ? [...form.manualGroups, group] : form.manualGroups.filter(value => value !== group);
        }))))),
    node("div", {class: "actions stack"},
      this.controllerAction("controllerManualEnable", () => {
        const duration_s = readDuration();
        if (duration_s === null) return this.controllerError("controllerManualInvalid");
        this.runController("mode", {mode: "MANUAL", duration_s});
      }, () => !online()),
      this.controllerAction("controllerManualSubmit", () => {
        const duration_s = readDuration();
        const duty = numeric(form.manualDuty);
        const groups = selected();
        if (duration_s === null || !Number.isFinite(duty) || duty < 0 || duty > 100 || (duty > 0 && !groups.length)) {
          return this.controllerError("controllerManualInvalid");
        }
        this.runController("manual", {groups, duty, duration_s});
      }, online)));
  }

  controllerSignals() {
    const form = this.controllerForm;
    const editable = this.canEdit;
    const rooms = this.live.config.rooms;
    if (!byId(rooms, form.room)) form.room = rooms[0]?.id;
    const changes = form.signalChanges ??= {};
    const signals = {...this.localControl.instruments, ...changes};
    const temperatureFields = {
      supply_c: "controllerSupply", surface_c: "controllerSurface",
      backup_supply_c: "backupSupplyC", backup_surface_c: "backupSurfaceC",
    };
    const setRoomSignal = (action, data) => {
      if (!form.room || (action === "window" && !trim(form.contact))) {
        return this.controllerError("controllerRequired");
      }
      this.runController(action, {room: form.room, ...data});
    };
    const flowSource = this.localControl.profile?.flow_measurement_source;
    return this.section("controllerInstruments",
      ...(flowSource ? [node("div", {class: "actions stack"},
        this.number("flowSample", form, "measuredFlow", editable, {minimum: 0}),
        this.controllerAction("applyFlow", () => {
          const sample = {source: flowSource, observed_at: this.localControl.now, value: form.measuredFlow};
          this.runController("instruments", {signals: {flow_measurement: sample}});
        }, () => Number.isFinite(form.measuredFlow) && form.measuredFlow >= 0),
        this.controllerAction("clearFlow", () => this.runController("instruments", {signals: {flow_measurement: null}})),
      )] : []),
      node("div", {class: "fields"},
        this.select(this.t("room"), form.room, rooms.map(room => [room.id, room.name]),
          editable && (value => { form.room = value; })),
        this.input(this.t("controllerContactId"), form.contact, editable && (value => { form.contact = value; })),
        this.select(this.t("observeWindowContact"), form.open, [
          ["true", this.t("controllerOpen")], ["false", this.t("controllerClosed")], ["null", this.t("observeUnknown")],
        ], editable && (value => { form.open = value; })),
        this.controllerAction("controllerSetWindow", () => setRoomSignal("window", {
          contact: trim(form.contact), open: JSON.parse(form.open),
        }))),
      node("div", {class: "fields stack"},
        this.select(this.t("sensor"), form.online, [
          ["true", this.t("observeAvailable")], ["false", this.t("observeUnavailable")],
        ], editable && (value => { form.online = value; })),
        this.controllerAction("controllerSetSensor", () => setRoomSignal("room_sensor", {online: form.online === "true"}))),
      node("div", {class: "fields stack"},
        ...Object.entries(temperatureFields).filter(([key]) => key in signals)
          .map(([key, label]) => this.number(label, signals, key, editable && (() => { changes[key] = signals[key]; })))),
      node("div", {class: "actions stack"}, ...Object.entries({
        interlock: "controllerInterlock", frost: "controllerFrost",
        supply_online: "controllerSupplyOnline", surface_online: "controllerSurfaceOnline",
        backup_supply_online: "backupSupplyOnline", backup_surface_online: "backupSurfaceOnline",
        interlock_online: "interlockOnline",
      }).filter(([key]) => key in signals)
        .map(([key, label]) => this.checkbox(this.t(label), signals[key], editable && (value => { changes[key] = value; }))),
      this.controllerAction("controllerSendInstruments", () => {
        const values = Object.entries(changes).filter(([key]) => key in temperatureFields).map(([, value]) => value);
        if (!allFinite(values)) return this.controllerError("controllerInvalidSettings");
        const submitted = {...changes};
        this.runController("instruments", {signals: submitted}, this.localControl.revision, () => {
          for (const [key, value] of Object.entries(submitted)) {
            if (changes[key] === value) delete changes[key];
          }
        });
      }, () => Object.keys(changes).length > 0)));
  }

  controllerProfile() {
    const control = this.localControl;
    const editable = this.canEdit;
    const profile = control.pending_profile ?? control.profile ?? {};
    const form = this.controllerDraft ??= {
      revision: control.revision,
      pump: pick(profile, [...Object.keys(controllerPumpNumbers), "mode", "pump_start_strategy"]),
      environment: {...control.environment},
      originalSafety: {...control.safety},
      safety: {...control.safety},
      advanced: JSON.stringify({
        pump: pick(profile, controllerExtraPump),
        valves: Object.fromEntries(Object.entries(control.valve_profiles ?? {})
          .map(([group, fields]) => [group, pick(fields, controllerExtraValve)])),
      }, null, 2),
    };
    const numberFields = (labels, values) => Object.entries(labels).map(([field, label]) =>
      this.number(label, values, field, editable, {minimum: field === "setback_k" ? 0 : undefined}));
    return this.section("controllerProfile",
      node("div", {class: "fields"},
        this.select(this.t("controllerMode"), form.pump.mode, ["INTERNAL_PWM", "EXTERNAL_DUTY"].map(key => [key, key]),
          editable && (value => { form.pump.mode = value; })),
        this.select(this.t("controllerStart"), form.pump.pump_start_strategy, Object.entries({
          adaptive: "controllerAdaptive", immediate: "controllerImmediate", fractional: "controllerFractional",
          wait: "controllerWait",
        }).map(([key, label]) => [key, this.t(label)]), editable && (value => { form.pump.pump_start_strategy = value; })),
        ...numberFields(controllerPumpNumbers, form.pump), ...numberFields(controllerEnvironmentNumbers, form.environment)),
      this.controllerSafetyProfile(form.safety, editable),
      node("details", {}, node("summary", {}, this.t("controllerAdvanced")),
        this.controllerJSON("controllerAdvanced", form.advanced, editable && (value => { form.advanced = value; }))),
      node("div", {class: "actions stack"},
        this.controllerAction("controllerSave", () => {
          let advanced;
          try {
            advanced = readObject(form.advanced);
            if (!allFinite([
              ...Object.keys(controllerPumpNumbers).map(key => form.pump[key]),
              ...Object.keys(controllerEnvironmentNumbers).map(key => form.environment[key]),
            ])) throw new Error();
          } catch {
            return this.controllerError("controllerInvalidSettings");
          }
          const safety = Object.fromEntries(Object.entries(form.safety)
            .filter(([key, value]) => value !== form.originalSafety[key]));
          this.runController("configure", {settings: {
            ...advanced, pump: {...advanced.pump, ...form.pump}, environment: form.environment, safety,
          }}, form.revision, () => {
            this.controllerDraft = null;
            this.render();
            this.shadowRoot.querySelector('[aria-current="page"]')?.focus({preventScroll: true});
          });
        }),
        this.controllerAction("controllerReload", () => {
          this.controllerDraft = null;
          this.render();
        })));
  }

  controllerSafetyProfile(safety, editable) {
    const evidence = {
      supply_limit_proven: "supplyProof", surface_limit_proven: "surfaceProof", interlock_proven: "interlockProof",
      pump_data_proven: "pumpDataProof", pump_failure_state_proven: "pumpFailureProof",
      valve_failure_state_proven: "valveFailureProof", ha_outage_strategy_proven: "outageProof",
      surface_sensor_installed: "surfaceInstalled", backup_supply_independent: "backupSupplyIndependent",
      backup_supply_qualified: "backupSupplyQualified", backup_surface_independent: "backupSurfaceIndependent",
      backup_surface_qualified: "backupSurfaceQualified",
    };
    const limits = {independent_supply_limit_c: "independentLimit", covering_supply_limit_c: "coveringLimit"};
    return node("details", {}, node("summary", {}, this.t("safetyProfile")),
      node("div", {class: "fields"}, ...Object.entries(evidence).filter(([key]) => key in safety)
        .map(([key, label]) => this.checkbox(this.t(label), safety[key], editable && (value => { safety[key] = value; })))),
      node("div", {class: "fields"}, ...Object.entries(limits).filter(([key]) => key in safety)
        .map(([key, label]) => this.input(this.t(label), safety[key], editable && (value => {
          safety[key] = value === "" ? null : numeric(value);
        }), {type: "number", step: "any"}))));
  }

  controllerPlan() {
    const form = this.controllerForm;
    const section = this.section("controllerPlan");
    const field = this.controllerJSON("controllerPlan", form.plan, this.canEdit && (value => { form.plan = value; }));
    section.append(field, node("div", {class: "actions stack"},
      this.controllerAction("controllerPlanLoad", () => {
        const control = this.localControl;
        const now = control.now;
        const profile = control.profile ?? {};
        form.plan = JSON.stringify({
          plan_id: globalThis.crypto.randomUUID(), instance_id: control.instance_id,
          config_version: String(control.config_version ?? control.revision),
          generation: control.generation, issued_at: now, valid_until: now + 60, starts_at: now,
          duty: profile.duty, groups: Object.keys(control.valve_profiles ?? {}), revision: 0,
        }, null, 2);
        field.querySelector("textarea").value = form.plan;
      }),
      this.controllerAction("controllerPlanSend", () => {
        let plan;
        try {
          plan = readObject(form.plan);
        } catch {
          return this.controllerError("controllerInvalidPlan");
        }
        this.runController("plan", {plan});
      })));
    return section;
  }

  updateController() {
    const snapshot = this.live.snapshot;
    const control = this.localControl;
    const state = control.state ?? control.operating_state;
    const stateName = typeof state === "string" ? state : state?.mode;
    const reason = state?.reason_code ?? control.reason_code;
    // A latched primary fault must not mask a subsequent stop failure.
    const pump = control.pump;
    const stopReason = reason === "pump_off_unconfirmed" ||
      (pump?.command_requested?.target_state === 0 && (stateName === "FAULT" ||
        (pump.failure === true && pump.off_confirmed !== true)));
    const advice = !stopReason ? "" : control.pump?.off_confirmed === true
      ? this.t("stopResolved")
      : this.t("stopUnconfirmed") + (control.profile?.no_flow_operation_allowed === true ? "" : " " + this.t("keepPath"));
    if (this.stopAdvice.textContent !== advice) this.stopAdvice.textContent = advice;
    const summary = [
      ["time", this.formatTime(snapshot.time)], ["pump", this.state(snapshot.pump_on)],
      ["affectedEndpoints", control.state_objects?.join(", ") || null],
      ["flowBound", control.flow_measurement?.lower_bound],
      ["controllerStatus", stateName], ["reason", reason], ["controllerGeneration", control.generation],
      ["controllerTransition", control.transition_at], ["controllerManualUntil", control.manual_until],
    ].filter(([, value]) => value != null);
    this.updateTable(this.controllerSummary, node("dl", {},
      ...summary.map(([label, value]) => node("div", {}, node("dt", {}, this.t(label)), node("dd", {}, value)))));
    if (!control.started || !this.controllerRooms) return;
    const watchdog = control.watchdog_test;
    if (watchdog) {
      this.updateTable(this.controllerWatchdog, node("dl", {},
        node("div", {}, node("dt", {}, this.t("controllerWatchdog")),
          node("dd", {}, this.t(watchdog.passed ? "controllerPassed" : "controllerFailed"))),
        node("div", {}, node("dt", {}, this.t("controllerWatchdogAt")), node("dd", {}, this.formatNumber(watchdog.at))),
        node("div", {}, node("dt", {}, this.t("controllerWatchdogDeadline")), node("dd", {}, this.formatNumber(watchdog.deadline)))));
    } else {
      this.updateTable(this.controllerWatchdog, snapshot.pump_on ? node("span") : this.hint("controllerWatchdogWaiting"));
    }
    this.updateTable(this.controllerRooms, this.table([
      "room", "roomTemp", "band", "controllerRegime", "controllerDemand", "controllerAllowed",
      "controllerPeak", "controllerComfort", "reason",
    ], snapshot.rooms.map(room => {
      const status = control.room_status?.[room.id] ?? {};
      return [room.name ?? room.id, this.formatNumber(room.room_temperature, " °C"),
        this.formatBand([room.target_min, room.target_nominal, room.target_max]),
        status.regime ?? room.window_mode, this.state(status.demand), this.state(status.permitted),
        this.formatNumber(status.estimated_peak_c, " °C"), this.formatNumber(status.comfort_gap, " K"),
        status.reason ?? room.reason];
    })));
    this.updateControllerVentilation(snapshot.rooms, control.room_status ?? {});
    this.updateTable(this.controllerValveTable, this.table(["circuit", "group", "command", "opening", "flow"],
      snapshot.circuits.map(circuit => [circuit.name ?? circuit.id, circuit.valve_group,
        this.state(circuit.valve_command), this.formatNumber(
          circuit.valve_opening == null ? null : circuit.valve_opening * 100, " %"),
        this.formatNumber(circuit.effective_flow)])));
    const actuators = Object.entries(control.valves ?? {}).map(([id, status]) => {
      const opening = status.hydraulic_state_estimated?.opening;
      return [id, status, this.formatNumber(opening == null ? null : opening * 100, " %")];
    });
    if (control.pump) actuators.unshift([this.t("pump"), control.pump, this.formatNumber(
      control.pump.hydraulic_state_estimated?.flow)]);
    this.updateTable(this.controllerActuators, this.table([
      "name", "controllerRequest", "controllerAcknowledged", "controllerElectrical", "controllerEstimated", "valveFeedback", "reason",
    ], actuators.map(([name, status, estimate]) => [
      name, this.formatNumber(status.command_requested?.target_state, " %"),
      this.formatNumber(status.command_acknowledged?.target_state, " %"),
      this.formatNumber(status.electrical_state, " %"), estimate,
      status.mechanical_feedback?.opening == null ? "—" : this.formatNumber(status.mechanical_feedback.opening * 100, " %"),
      status.failure ?? "—",
    ])));
    const reports = {
      period: control.period_metrics ?? control.period ?? {
        requested_seconds: snapshot.pulse_requested_seconds, realized_seconds: snapshot.pulse_elapsed_seconds,
      },
      qualification: {...control.qualification, site_evidence: control.safety_evidence},
      critical_channels: control.critical_channels,
      journal: control.journal, capabilities: control.capabilities,
    };
    for (const [key, element] of Object.entries(this.controllerReports)) {
      const value = reports[key];
      const text = value == null ? this.t("empty") : JSON.stringify(value, null, 2);
      if (element.textContent !== text) element.textContent = text;
    }
  }

  updateControllerVentilation(rooms, statuses) {
    const periods = [], timeline = [];
    for (const room of rooms) {
      const report = statuses[room.id]?.ventilation_history;
      if (!report) continue;
      const name = room.name ?? room.id;
      for (const [regime, values] of Object.entries(report.regimes)) {
        periods.push([name, this.t(controllerRegimeLabels[regime] ?? "observeUnknown"), this.formatNumber(values.seconds),
          this.formatNumber(values.below_minimum_seconds)]);
      }
      for (const edge of report.contact_edges) {
        const signal = edge.is_open == null ? "observeUnknown" : edge.is_open ? "controllerOpen" : "controllerClosed";
        timeline.push([edge.at, name, `${edge.contact_id} · ${this.t(signal)}`]);
      }
      for (const transition of report.transitions) {
        timeline.push([transition.at, name, this.t(controllerRegimeLabels[transition.regime] ?? "observeUnknown")]);
      }
    }
    timeline.sort((left, right) => right[0] - left[0]);
    this.updateTable(this.controllerVentilation, node("div", {},
      this.table(["room", "controllerRegime", "controllerDuration", "controllerShortfallTime"], periods),
      this.table(["controllerFlankTime", "room", "controllerFlank"], timeline.slice(0, 16))));
  }

  get modelRevision() {
    return this.live?.snapshot.model_lab?.revision ?? 0;
  }

  acceptModelPublication(result) {
    const current = this.live.snapshot.publication;
    if (result.publication && current && (result.publication.runtime_id !== current.runtime_id
      || result.publication.sequence < current.sequence)) return false;
    if (result.snapshot) this.accept(result);
    return true;
  }

  clearModelForecast(status) {
    delete this.modelReport.forecasts;
    delete this.modelReport.timeline;
    this.modelForecastContext = {status};
  }

  get modelDraftIsStale() {
    const form = this.modelForm;
    return (form.policyDirty && form.policyRevision !== this.modelRevision)
      || (form.supply !== undefined && form.supplyRevision !== this.modelRevision)
      || (form.siteDraft != null && form.siteRevision !== this.modelRevision);
  }

  modelAction(key, handler, available = () => true) {
    const button = this.action(key, handler);
    this.modelActions.push([button, () => this.live?.can_admin && this.canEdit && available()]);
    return button;
  }

  async cancelModelTrial() {
    if (!this.canEdit || this.modelCancelling) return;
    // Go directly to HA so a read, fit or advance already awaiting a result cannot delay the resident stop.
    this.modelCancelling = true;
    this.modelCancelAcknowledged = false;
    this.modelCancelEpoch = (this.modelCancelEpoch ?? 0) + 1;
    this.error = "";
    this.updateStatus();
    try {
      const result = await this._hass.callWS({type: "thermotwin/model", action: "cancel", revision: this.modelRevision});
      this.acceptModelPublication(result);
      this.modelCancelAcknowledged = true;
      this.updateLive();
      if (this.tab === "model") this.render();
      // Refresh again after cancellation even if the usual poll is busy.
      try {
        const fresh = await this._hass.callWS({type: "thermotwin/get", revision: this.live.revision,
          runtime_id: this.live.snapshot.publication?.runtime_id});
        this.accept(fresh.config ? fresh : {...fresh, config: this.live.config});
        this.connectionError = "";
      } catch (error) {
        this.connectionError = String(error?.message ?? this.t("failures"));
      }
    } catch (error) {
      this.showError(error);
    } finally {
      this.modelCancelling = false;
      this.updateLive();
      this.updateStatus();
    }
  }

  requestModel(action, payload = {}, revision = this.modelRevision) {
    if (!this.live?.can_admin || !this.canEdit || this.modelCancelling || this.busy) return;
    const learning = action.startsWith("learning_");
    if (["learning_fit", "learning_full", "learning_reference"].includes(action)) this.learningPending = action;
    const cancellationEpoch = this.modelCancelEpoch;
    return this.request("model", {action, payload, revision}, result => {
      if (!this.live.can_admin || (!learning && this.modelCancelEpoch !== cancellationEpoch)
        || !this.acceptModelPublication(result)) return;
      if (result.report_status === "superseded" && (action === "issue" || action === "report")) {
        this.clearModelForecast("superseded");
      }
      if (result.report) {
        if (action === "issue" || action === "report") {
          Object.assign(this.modelReport, result.report);
          this.modelForecastContext = {status: result.report_status, publication: result.publication};
        }
        else if (action === "learning_reference") this.learningBenchmark = result.report;
        else if (action === "learning_version") {
          if (result.report.id === payload.version_id && this.learningVersionId === payload.version_id) {
            this.learningVersionReport = result.report;
          }
        }
        else if (learning) this.learningReport = result.report;
        else this.modelReport.diagnostic = result.report;
      }
      if (action === "learning_settings") this.learningDraft = null;
      if (action === "authorize") {
        this.modelForm.policyDirty = false;
        this.modelCancelAcknowledged = false;
      }
      if (action === "supply") delete this.modelForm.supply;
      if (action === "site") {
        this.modelReport = {};
        this.modelForecastContext = null;
        this.modelForm.siteRevision = result.model_lab.revision;
      }
      if (result.report?.site && this.modelForm.siteDraft == null) {
        this.modelForm.siteDraft = JSON.stringify(result.report.site, null, 2);
        this.modelForm.siteRevision = result.model_lab.revision;
      }
      if (this.tab === "model") this.render();
    }).finally(() => {
      if (!learning) return;
      this.learningPending = null;
      this.learningRefreshAt = 0;
      this.updateStatus();
      this.updateLearning();
      this.refreshLearningInfo();
    });
  }

  modelView() {
    const lab = this.live.snapshot.model_lab ?? {};
    if (!lab.started) return this.section("modelScope", this.modelAction("modelEnable", () => this.requestModel("enable")));
    this.modelData = node("div");
    const form = this.modelForm;
    const groups = [...new Set(this.live.config.circuits.map(c => c.valve_group))];
    if (!groups.includes(form.group)) form.group = groups[0] ?? "";
    if (!form.policyDirty) {
      form.policy = structuredClone(lab.trial.policy);
      form.policyRevision = lab.revision;
      delete form.start;
      delete form.end;
    }
    const policy = form.policy;
    const changePolicy = () => { form.policyDirty = true; this.updateStatus(); };
    const fields = keys => Object.entries(keys).map(([field, label]) => this.number(label, policy, field, changePolicy));
    this.modelDraftStatus = this.hint("modelDraftStale");
    this.modelDraftStatus.setAttribute("role", "status");
    const clock = minute => [Math.floor(minute / 60), minute % 60].map(n => String(n).padStart(2, "0")).join(":");
    const parseClock = value => {
      const match = /^(\d{2}):(\d{2})$/.exec(value);
      if (!match || Number(match[1]) > 24 || Number(match[2]) > 59 || (Number(match[1]) === 24 && Number(match[2]) !== 0)) return null;
      return Number(match[1]) * 60 + Number(match[2]);
    };
    const supply = this.input(this.t("modelSetpoint"), form.supply ?? lab.supply_setpoint_c,
      value => {
        if (form.supply === undefined) form.supplyRevision = lab.revision;
        form.supply = value;
      }, {type: "number", step: "0.1"});
    const siteField = this.controllerJSON("modelSiteJSON", form.siteDraft ?? "", value => {
      if (form.siteDraft == null) form.siteRevision = lab.revision;
      form.siteDraft = value;
    });
    const site = this.modelDetails("modelSite", siteField,
      node("div", {class: "actions"}, this.modelAction("modelSiteTemplate", () => {
        const first = this.live.config.rooms[0];
        const template = {schema_version: 1, rooms: first ? {[first.id]: {area_m2: 16}} : {}, links: []};
        form.siteRevision = this.live.snapshot.model_lab.revision;
        form.siteDraft = JSON.stringify(template, null, 2);
        siteField.querySelector("textarea").value = form.siteDraft;
        this.updateStatus();
      }), this.modelAction("modelSaveSite", () => {
        try {
          this.requestModel("site", {profile: readObject(form.siteDraft)}, form.siteRevision);
        } catch { this.controllerError("controllerInvalidSettings"); }
      }, () => form.siteDraft != null && form.siteRevision === this.modelRevision)));
    const trial = this.section("modelTrial", this.hint("modelTrialHint"),
      this.checkbox(this.t("modelEnabled"), policy.enabled, checked => { policy.enabled = checked; changePolicy(); }),
      node("fieldset", {}, node("legend", {}, this.t("modelRooms")),
        ...this.live.config.rooms.map(room => this.checkbox(room.name, policy.rooms.includes(room.id), checked => {
          policy.rooms = checked ? [...new Set([...policy.rooms, room.id])] : policy.rooms.filter(id => id !== room.id);
          changePolicy();
        }))),
      node("div", {class: "fields"}, this.input(this.t("modelFrom"), form.start ?? clock(policy.start_minute), v => { form.start = v; changePolicy(); }),
        this.input(this.t("modelUntil"), form.end ?? clock(policy.end_minute), v => { form.end = v; changePolicy(); }),
        ...fields({minimum_c: "modelMinC", maximum_c: "modelMaxC", max_pulse_s: "modelMaxPulse", daily_limit: "modelDaily"})),
      node("div", {class: "actions stack"}, this.modelAction("modelAllow", () => {
        const updated = {...policy, start_minute: parseClock(form.start ?? clock(policy.start_minute)),
          end_minute: parseClock(form.end ?? clock(policy.end_minute))};
        this.requestModel("authorize", {policy: updated}, form.policyRevision);
      }, () => form.policyDirty && form.policyRevision === this.modelRevision),
      this.select(this.t("modelTrialGroup"), form.group, groups.map(g => [g, g]), v => { form.group = v; }),
      this.modelAction("modelBegin", () => this.requestModel("start", {group: form.group}), () => {
        const liveTrial = this.live.snapshot.model_lab.trial;
        return Boolean(!form.policyDirty && liveTrial.policy.enabled && !liveTrial.current && form.group);
      })));
    const date = new Date();
    form.replayEnd ??= date.toISOString().slice(0, 16);
    form.replayStart ??= new Date(date.getTime() - 3600000).toISOString().slice(0, 16);
    form.replaySource ??= "simulation";
    const replay = this.modelDetails("modelArchive",
      node("div", {class: "fields"},
        this.select(this.t("modelReplaySource"), form.replaySource,
          [["simulation", this.t("modelSynthetic")], ["ha-local", this.t("modelMeasured")]], v => { form.replaySource = v; }),
        this.input(this.t("modelStartUtc"), form.replayStart, v => { form.replayStart = v; }, {type: "datetime-local"}),
        this.input(this.t("modelEndUtc"), form.replayEnd, v => { form.replayEnd = v; }, {type: "datetime-local"})),
      this.modelAction("modelReplaying", () => this.requestModel("replay", {source: form.replaySource,
        origin: form.replaySource === "simulation" ? "synthetic" : "observed",
        start: form.replayStart + "Z", end: form.replayEnd + "Z"})));
    return node("div", {}, this.modelData, this.modelDraftStatus,
      node("div", {class: "actions stack"},
        this.modelAction("modelReloadDrafts", () => {
          this.modelForm = {};
          this.render();
          this.requestModel("report");
        }, () => this.modelDraftIsStale),
        this.modelAction("modelIssue", () => this.requestModel("issue")),
        this.modelAction("modelGraphLoad", () => this.requestModel("report")),
        this.modelAction("modelFit", () => this.requestModel("identify")),
        this.select(this.t("advance"), this.step, [["60","1 min"],["900","15 min"],["3600","1 h"]],
          v => { this.step = v; }),
        this.modelAction("advance", () => this.request("advance", {seconds: Number(this.step)}, result => this.accept(result)))),
      node("div", {class: "fields stack"}, supply, this.modelAction("modelSetSupply", () => {
        const value = form.supply;
        this.requestModel("supply", {setpoint_c: value === "" ? null : numeric(value)}, form.supplyRevision);
      }, () => form.supply !== undefined && form.supplyRevision === this.modelRevision)),
      this.learningView(), site, trial, replay);
  }

  get learningState() {
    return this.live?.snapshot.model_lab?.learning;
  }

  get learningJobRunning() {
    return Boolean(this.learningPending || this.learningInfo?.job_running);
  }

  get learningDraftIsStale() {
    return this.learningDraft && (this.learningDraft.generation !== this.learningState?.binding?.generation
      || this.learningDraft.revision !== this.modelRevision);
  }

  async refreshLearningInfo() {
    if (this.tab !== "model" || !this.live?.can_admin || !this.canEdit || !this.learningState
      || this.learningRead || Date.now() < (this.learningRefreshAt ?? 0)) return;
    this.learningRead = true;
    this.learningRefreshAt = Date.now() + 5000;
    const generation = this.learningState.binding?.generation;
    const runtime = this.live.snapshot.publication?.runtime_id;
    try {
      const result = await this._hass.callWS({type: "thermotwin/model", action: "learning_info", revision: this.modelRevision});
      if (!this.isConnected || !this.live?.can_admin || runtime !== this.live.snapshot.publication?.runtime_id
        || generation !== this.learningState?.binding?.generation || !result.report
        || result.report.generation !== generation || !this.acceptModelPublication(result)) return;
      const first = !this.learningInfo;
      this.learningInfo = result.report;
      this.learningInfoError = null;
      // Mount the newly available settings without replacing controls during a click.
      if (first && this.learningSettingsData) this.learningSettingsData.append(this.learningSettingsView());
      this.updateLearning();
      this.updateStatus();
    } catch (error) {
      this.learningInfoError = String(error?.message ?? this.t("learningStorage"));
      this.updateLearning();
    } finally {
      this.learningRead = false;
    }
  }

  async cancelLearning() {
    if (!this.live?.can_admin || !this.canEdit || this.learningCancelling || !this.learningJobRunning) return;
    this.learningCancelling = true;
    this.updateStatus();
    try {
      const result = await this._hass.callWS({type: "thermotwin/model", action: "learning_cancel_fit", revision: this.modelRevision});
      if (!this.live?.can_admin || !this.acceptModelPublication(result)) return;
      this.learningReport = result.report ?? {status: "cancelled"};
      this.updateLearning();
    } catch (error) {
      this.showError(error);
    } finally {
      this.learningCancelling = false;
      this.learningRefreshAt = 0;
      this.updateStatus();
      this.refreshLearningInfo();
    }
  }

  learningSettingsView() {
    const settings = this.learningInfo?.settings;
    if (!settings) return "";
    const draft = this.learningDraft?.values ?? settings;
    const fields = ["room_use", "sensor_offsets_k", "fixed_factors"];
    const change = (field, key, value, type) => {
      this.learningDraft ??= {generation: this.learningInfo.generation, revision: this.modelRevision,
        values: structuredClone(settings)};
      const target = this.learningDraft.values[field];
      if (value.trim() === "") delete target[key];
      else target[key] = type === "number" ? numeric(value) : value.trim();
    };
    const field = (label, group, key, type, limit = {}) => this.input(label, draft[group][key],
      this.canEdit && (value => change(group, key, value, type)), {type, ...limit});
    const numberField = (label, group, key, min, max) => field(label, group, key, "number", {min, max, step: "any"});
    const fits = () => {
      if (!this.learningDraft || this.learningDraftIsStale) return false;
      const values = this.learningDraft.values;
      return fields.every(key => typeof values[key] === "object")
        && Object.values(values.room_use).every(value => value.length <= 100)
        && Object.values(values.sensor_offsets_k).every(value => value >= -10 && value <= 10)
        && Object.values(values.fixed_factors).every(value => value >= .2 && value <= 2.5);
    };
    const rooms = this.live.config.rooms.map(({id, name}) => node("fieldset", {},
      node("legend", {}, name), node("div", {class: "fields"},
        field(this.t("learningRoomUse"), "room_use", id, "text", {maxlength: 100}),
        numberField(this.t("learningOffset"), "sensor_offsets_k", id, -10, 10))));
    this.learningDraftStatus = this.hint("learningStale");
    this.learningDraftStatus.setAttribute("role", "status");
    return this.modelDetails("learningConfig", this.hint("learningConfigHelp"), ...rooms,
      node("div", {class: "fields"},
        numberField(this.t("learningHeat"), "fixed_factors", "heat", .2, 2.5),
        numberField(this.t("learningLoss"), "fixed_factors", "loss", .2, 2.5)),
      this.learningDraftStatus, node("div", {class: "actions stack"},
        this.modelAction("learningSave", () => this.requestModel("learning_settings", {settings: this.learningDraft.values},
          this.learningDraft.revision), fits),
        this.modelAction("learningReload", () => {
          this.learningDraft = null;
          this.render();
          this.learningRefreshAt = 0;
          this.refreshLearningInfo();
        }, () => Boolean(this.learningDraft))));
  }

  learningView() {
    const state = this.learningState;
    const compare = this.modelAction("learningReference", () => this.requestModel("learning_reference"), () => !this.learningJobRunning);
    this.learningData = node("div");
    const controls = state ? node("div", {class: "actions stack"},
        this.modelAction("learningFit", () => this.requestModel("learning_fit"), () => !this.learningJobRunning),
        this.modelAction("learningFull", () => this.requestModel("learning_full"), () => !this.learningJobRunning),
        this.modelAction("learningPromote", () => this.requestModel("learning_promote", {candidate_id: this.learningState.candidate_id}),
          () => Boolean(this.learningState?.candidate_id
            && this.learningState.shadow_days >= (this.learningInfo?.profile?.minimum_shadow_days ?? 7))),
        this.modelAction("learningRollback", () => this.requestModel("learning_rollback"),
          () => this.learningState?.active_id !== this.learningState?.base_id))
      : this.modelAction("learningEnable", () => this.requestModel("learning_enable"));
    const content = this.section("learning", controls, this.learningData);
    if (state) {
      this.learningSettingsData = node("div", {}, this.learningSettingsView());
      content.append(this.learningSettingsData, this.learningArchiveView());
    }
    content.append(this.modelDetails("learningBenchmark", this.hint("learningReferenceHelp"), compare));
    return content;
  }

  learningArchiveView() {
    const versions = this.learningState?.approved_ids ?? [];
    if (!versions.length) return "";
    if (!versions.includes(this.learningVersionId)) {
      this.learningVersionId = versions.includes(this.learningState.active_id) ? this.learningState.active_id : versions.at(-1);
      this.learningVersionReport = null;
    }
    const selected = this.select(this.t("learningVersion"), this.learningVersionId,
      versions.map(id => [id, id === this.learningState.active_id ? `${this.t("learningVersionCurrent")} · ${id}` : id]), value => {
        this.learningVersionId = value;
        this.learningVersionReport = null;
        this.updateLearningArchive();
      });
    this.learningArchiveData = node("div");
    return this.modelDetails("learningVersions", node("div", {class: "fields"}, selected,
      this.modelAction("learningReadVersion", () => this.requestModel("learning_version", {version_id: this.learningVersionId}),
        () => Boolean(this.learningVersionId))), this.learningArchiveData);
  }

  updateLearningArchive() {
    if (!this.learningArchiveData) return;
    const record = this.learningVersionReport;
    if (!record) {
      this.learningArchiveData.replaceChildren();
      return;
    }
    const fit = record.fit;
    const software = fit.software ?? {};
    const structure = fit.model_structure ?? {};
    const phaseLabels = {training: "learningTraining", selection: "learningSelection",
      end: "learningEnd", reference: "learningReferenceSet"};
    const labeled = (key, value, data) => node("div", {}, node("dt", {}, this.t(key)),
      node("dd", data ? {"data-learning": data} : {}, value ?? "—"));
    const blocks = fit.manifest?.blocks ?? {};
    const periods = Object.entries(phaseLabels).filter(([role]) => blocks[role]).map(([role, label]) => {
      const block = blocks[role];
      return [this.t(label), this.formatTime(block.start), this.formatTime(block.end), this.formatNumber(block.samples)];
    });
    if (record.shadow?.length) periods.push([this.t("learningShadow"), this.formatTime(record.shadow[0].origin),
      this.formatTime(record.shadow.at(-1).targets?.["24"]?.at), this.formatNumber(record.shadow.length)]);
    const status = record.retired ? "learningVersionRetired"
      : this.learningState?.active_id === record.id ? "learningVersionCurrent" : "learningVersionArchived";
    const source = blocks.end?.origin === "synthetic" ? this.t("learningVirtual") : blocks.end?.source;
    const view = node("article", {class: "card"},
      node("dl", {}, labeled("learningVersion", record.id, "released-id"),
        labeled("learningDecision", this.t(status)),
        labeled("learningReleaseReason", this.modelLabel({held_out_and_seven_prospective_days: "learningQualifiedReason"}, record.release_reason)),
        labeled("learningSource", source),
        labeled("learningRegisteredAt", this.formatTime(record.registered_at)),
        labeled("learningReleasedAt", this.formatTime(record.promoted_at)),
        labeled("learningSoftware", [software.integration_version, software.thermal_schema, software.assessment_schema].filter(Boolean).join(" · ") || "—"),
        labeled("learningStructure", this.modelLabel({thermal_room_mass_floor_and_water: "learningThermalStructure"}, structure.family)),
        labeled("learningTopology", structure.topology_revision, "released-topology"),
        labeled("learningLearnedCount", this.formatNumber(fit.learned_parameter_count)),
        labeled("learningZoneCount", this.formatNumber(structure.rooms?.length)),
        labeled("learningFloorCount", this.formatNumber(structure.floors?.length)),
        labeled("learningCircuitCount", this.formatNumber(structure.circuits?.length))),
      this.table(["learningPeriod", "learningPeriodStart", "learningPeriodEnd", "modelSamples"], periods),
      this.learningEvaluation({fit, comparisons: record.evaluations}));
    this.updateTable(this.learningArchiveData, view);
  }

  learningEvaluation(evaluation) {
    if (!evaluation?.comparisons?.length) return "";
    const labels = {candidate: "learningCandidate", active: "learningActive", persistence: "learningPersistence",
      inertial: "learningInertia"};
    const summary = evaluation.comparisons.flatMap(report => {
      const role = this.t(report.role === "end" ? "learningEnd" : "learningReferenceSet");
      const gains = report.relative_baseline_improvement;
      const names = Object.keys(labels);
      const mae = report.weighted_excited_mae_k ?? {};
      const decision = report.active_comparison?.decision === "equivalent_with_fewer_learned_parameters" && report.passed
        ? "learningSimpler" : report.passed ? "learningPass" : "learningFail";
      return names.map(name => [role, this.t(labels[name]), this.formatNumber(mae[name]),
        name === "candidate" ? this.formatNumber(report.independent_24h_blocks) : "",
        name === "candidate" && Number.isFinite(gains) ? this.formatNumber(100 * gains, " %") : "",
        name === "candidate" ? this.t(decision) : ""]);
    });
    const details = evaluation.comparisons.flatMap(report =>
      Object.entries(report.metrics?.qualification_rooms ?? report.metrics?.regular_rooms ?? {})
      .flatMap(([room, horizons]) => Object.entries(horizons).map(([horizon, models]) => [
        this.t(report.role === "end" ? "learningEnd" : "learningReferenceSet"),
        byId(this.live.config.rooms, room)?.name ?? room, `${horizon} h`, this.formatNumber(models.candidate?.mae_k),
        Number.isFinite(models.candidate?.band_coverage) ? this.formatNumber(models.candidate.band_coverage * 100, " %") : "—",
      ])));
    const groups = Object.entries(evaluation.fit?.parameter_groups ?? {}).map(([key, group]) => [
      this.modelLabel({heat: "learningHeat", loss: "learningLoss"}, key),
      this.formatNumber(group.candidate),
      this.modelLabel({identifiable: "modelIdentified", weakly_identifiable: "modelWeak", not_identifiable: "modelUnidentified"}, group.class),
      this.modelLabel({training_fitted: "learningFitted", configured_fixed: "learningFixed",
        frozen_prior: "learningPrior", structural_base_after_selection: "learningBaseFactor"}, group.source_status),
    ]);
    const reasons = [...(evaluation.fit?.reasons ?? []), ...evaluation.comparisons.flatMap(report => report.reasons ?? [])];
    const reasonLabels = {insufficient_excitation_for_baseline_gain: "learningLackExcitation",
      insufficient_usable_days: "learningLackCoverage", insufficient_independent_24h_blocks: "learningLackIndependent",
      no_material_active_improvement: "learningNoMaterialGain", baseline_gain: "learningBaselineGain",
      active_regression: "learningRegression", mae: "learningHighMae", bias: "learningHighBias",
      missing_heating_or_cooling_phase: "learningPhaseMissing", fit_ineligible: "learningFitIneligible"};
    const describe = value => {
      const [code, room, horizon] = value.split(":");
      const name = byId(this.live.config.rooms, room)?.name ?? room;
      return [this.modelLabel(reasonLabels, code), name, horizon && `${horizon} h`].filter(Boolean).join(" · ");
    };
    return node("div", {}, node("h3", {}, this.t("learningEvaluation")),
      this.table(["learningEvaluation", "learningCompared", "learningWeightedMae", "learningIndependent", "learningGain", "learningDecision"],
        summary),
      details.length ? this.table(["learningEvaluation", "room", "modelHorizon", "modelMae", "learningCoverage"], details) : "",
      groups.length ? node("div", {}, node("h3", {}, this.t("learningFitGroups")),
        this.table(["modelGroup", "modelRelative", "modelParameterClass", "learningFitSource"], groups)) : "",
      reasons.length ? this.hint("learningReasons", " · ", [...new Set(reasons)].map(describe).join(" · ")) : "");
  }

  updateLearning() {
    if (!this.learningData || !this.live?.can_admin) return;
    const state = this.learningState;
    const info = this.learningInfo;
    const report = this.learningReport;
    const benchmark = this.learningBenchmark;
    const labeled = (key, value, data) => node("div", {}, node("dt", {}, this.t(key)),
      node("dd", data ? {"data-learning": data} : {}, value ?? "—"));
    const statusLabels = {insufficient_history: "learningNoHistory", deferred: "learningDeferred",
      awaiting_fresh_holdout: "learningAwaitingHoldout", incremental_fit: "learningIncremental", evaluated: "learningEvaluated",
      storage_unavailable: "learningStorage", resources_unavailable: "learningResources",
      cancelled: "learningCancelled", cancelling: "learningCancelling"};
    const description = node("div", {});
    if (state) {
      const counts = info?.counts;
      const bits = state.active_factors ?? {};
      description.append(node("dl", {},
        labeled("learningSource", this.t("learningVirtual")),
        labeled("learningGeneration", state.binding?.generation, "generation"),
        labeled("learningProfile", info?.profile?.version ?? state.binding?.profile),
        labeled("learningActive", state.active_id, "active-id"),
        labeled("learningKernel", this.live.snapshot.model_lab?.model_version, "kernel"),
        labeled("learningCandidate", state.candidate_id, "candidate-id"),
        labeled("learningDays", `${state.shadow_days} / ${info?.profile?.minimum_shadow_days ?? 7}`),
        labeled("learningSamples", this.formatNumber(counts?.samples)),
        labeled("learningSpan", counts?.first ? `${this.formatTime(counts.first)} · ${this.formatTime(counts.last)}` : "—"),
        labeled("learningParameters", [bits.heat, bits.loss].map(value => this.formatNumber(value)).join(" / ")),
        labeled("learningDrift", this.formatNumber(state.drift?.consecutive_warnings)),
        labeled("learningBand", this.formatNumber(state.band_multiplier))));
      if (state.fallback_required) description.append(this.hint("learningFallback"));
      if (!state.candidate_id) description.append(this.hint("learningNoCandidate"));
      else if (state.shadow_days < (info?.profile?.minimum_shadow_days ?? 7)) description.append(this.hint("learningNeedShadow"));
      if (state.decision) {
        const reason = state.decision.reason ?? state.decision.topology_change?.reason;
        description.append(this.hint("learningDecision", " · ", this.modelLabel({}, state.decision.event),
          reason ? ` · ${this.modelLabel({}, reason)}` : ""));
      }
      if (info?.storage_error || this.learningInfoError) description.append(this.hint("learningStorage", " · ",
        info?.storage_error ?? this.learningInfoError));
      if (report?.status && Object.hasOwn(statusLabels, report.status)) {
        const status = this.hint(statusLabels[report.status]);
        status.setAttribute("role", "status");
        description.append(status);
      }
      description.append(this.learningEvaluation(report?.evaluation ?? info?.last_evaluation));
    }
    if (this.learningJobRunning) description.append(this.hint("learningPending"));
    if (benchmark) description.append(node("article", {class: "card"},
      node("h3", {}, this.t("learningBenchmark")),
      node("dl", {}, labeled("learningSource", this.t("learningBenchmarkSource")),
        labeled("learningDecision", this.t(benchmark.status === "passed" ? "learningPass" : "learningFail")),
        labeled("learningDays", this.formatNumber(benchmark.shadow_days_at_promotion)),
        labeled("learningApprovedExample", benchmark.candidate, "benchmark-promoted"),
        labeled("learningRestoredExample", benchmark.restored_active, "benchmark-restored"),
        labeled("learningDriftFound", this.state(benchmark.drift?.warning_seen)),
        labeled("learningRolledBack", benchmark.rolled_back_to, "benchmark-rollback")),
      this.learningEvaluation(benchmark.evaluation)));
    this.updateTable(this.learningData, description);
  }

  modelDetails(label, ...children) {
    this.modelOpenDetails ??= new Set();
    const detail = node("details", {class: "card"}, node("summary", {}, this.t(label)), ...children);
    detail.open = this.modelOpenDetails.has(label);
    detail.ontoggle = () => {
      if (!detail.isConnected) return;
      if (detail.open) this.modelOpenDetails.add(label);
      else this.modelOpenDetails.delete(label);
    };
    return detail;
  }

  modelLabel(labels, value) {
    return Object.hasOwn(labels, value) ? this.t(labels[value]) : value?.replaceAll("_", " ") ?? "—";
  }

  modelFitSummary(report) {
    const fitRows = Object.entries(report.plants ?? {}).map(([plant, result]) => {
      const fit = result.independent_dynamics?.fit;
      return [this.modelLabel({single_room: "modelSingleRoom", coupled_rooms: "modelCoupledRooms"}, plant),
        this.formatNumber(fit?.validation?.mae_k), this.formatNumber(fit?.reference_validation?.mae_k),
        this.formatNumber(fit?.validation?.samples)];
    });
    const classLabels = {identifiable: "modelIdentified", weakly_identifiable: "modelWeak", not_identifiable: "modelUnidentified"};
    const groups = Object.entries(report.coupled_groups?.groups ?? {}).map(([name, group]) => [
      name.replace(/^joint:/, "").replaceAll("+", " + "), this.modelLabel(classLabels, group.class),
      this.formatNumber(group.candidate),
    ]);
    return node("div", {},
      this.section("modelValidation", this.table(["modelPlant", "modelMae", "modelReferenceMae", "modelSamples"], fitRows)),
      this.section("modelIdentifiability", this.table(["modelGroup", "modelParameterClass", "modelRelative"], groups)));
  }

  modelTimelineSummary(timeline, roomName) {
    const reasons = {
      lower_band_below_target: "modelTargetBelowLower", target_not_reached_in_section: "modelTargetNotSupported",
      coast_not_confirmed_by_lower_band: "modelCoastNotCertain", coast_target_not_sustained: "modelCoastNotCertain",
      lower_target_outside_forecast: "modelCoastBeyond", committed_heat_until_transition: "modelCoastHeatPersists",
      peak_not_bounded_in_forecast: "modelPeakUnbounded", residual_heat_end_not_confirmed: "modelHeatEndUnconfirmed",
      heating_end_not_in_forecast: "modelHeatContinues", window_close_unknown: "modelWindowCloseUnknown",
      window_state_unknown: "modelWindowStateUnknown", target_transition_conflict: "modelTransitionConflict",
      external_heat_phase_unknown: "modelExternalHeatUnknown", no_committed_preheat: "modelNoHeatTransition",
    };
    const time = stamp => this.formatTime(stamp);
    const band = value => {
      if (!value || value.status === "not_applicable") return "—";
      let text = this.t("modelNotReached");
      if (value.from || value.to) text = value.from === value.to ? time(value.from)
        : [value.from, value.to].map(at => at ? time(at) : this.t("modelNoLimit")).join(" … ");
      const reason = reasons[value.reason];
      return node("div", {}, text, value.status === "open" && reason ? this.hint(reason) : "");
    };
    const temperature = (value, arrival) => node("div", {}, this.formatNumber(value, " °C"), band(arrival));
    const transitions = {increase: "modelTargetRise", decrease: "modelTargetLower", band_change: "modelTargetBandChange"};
    const sections = timeline.flatMap(row => (row.target_sections ?? [row]).map(section => {
      const preheat = section.scheduled_preheat_at ? time(section.scheduled_preheat_at)
        : reasons[section.preheat_reason] ? this.t(reasons[section.preheat_reason]) : "—";
      const coast = section.coasting_projection;
      const transition = transitions[section.transition];
      return [roomName(row.room), node("div", {}, time(section.starts_at), node("br"), time(section.ends_at),
        transition ? this.hint(transition) : ""),
        temperature(section.minimum_c, section.minimum_arrival), temperature(section.nominal_c, section.nominal_arrival),
        time(section.minimum_required_at), time(section.nominal_deadline), preheat,
        node("div", {}, band(coast), coast?.ends_at ? this.hint("modelPhaseUntil", " ", time(coast.ends_at)) : ""),
        Number.isFinite(section.start_air_half_band_k) && Number.isFinite(section.end_air_half_band_k)
          ? `${this.formatNumber(section.start_air_half_band_k)} → ${this.formatNumber(section.end_air_half_band_k)}` : "—"];
    }));
    const phases = timeline.map(row => {
      const recovery = row.ventilation_recovery;
      return [roomName(row.room), band(row.afterheat?.peak), band(row.afterheat?.end),
        this.modelLabel(controllerRegimeLabels, row.window_mode),
        node("div", {}, recovery?.threshold_c != null ? this.formatNumber(recovery.threshold_c, " °C") + " " : "",
          band(recovery), recovery?.controller_recovery_until
            ? this.hint("modelControllerRecoveryEnd", " · ", time(recovery.controller_recovery_until)) : "")];
    });
    return node("div", {}, this.section("modelTimeline",
      timeline[0]?.sample_resolution_seconds ? this.hint("modelTimelineGrid", " · ", this.formatNumber(timeline[0].sample_resolution_seconds / 60)) : "",
      this.table(["room", "modelTargetInterval", "modelMinimumArrival", "modelNominalArrival", "modelMinimumRequired",
        "modelDeadline", "modelPreheat", "modelCoastStart", "modelTargetUncertainty"], sections)),
    this.section("modelThermalPhases", this.table(["room", "modelAfterheatPeak", "modelAfterheatEnd", "modelWindowState", "modelVentRecovery"], phases)));
  }

  updateModel() {
    const lab = this.live.snapshot.model_lab;
    if (!lab?.started || !this.modelData || !this.live.can_admin) return;
    const estimate = lab.estimate;
    const rooms = this.live.config.rooms;
    const rows = this.modelReport.forecasts ?? [];
    const details = (label, data) => this.modelDetails(label, node("pre", {}, JSON.stringify(data, null, 2)));
    const phaseLabels = {heating: "modelHeating", cooling: "modelCooling", passive: "modelPassive"};
    const regimeLabels = {heating: "modelHeating", afterheat: "modelAfterheat", cooling: "modelCoolingDown",
      window_open: "modelWindowOpen", unknown_disturbance: "modelUnknownDisturbance"};
    const qualityLabels = {estimated: "modelEstimated", degraded: "modelDegraded", unavailable: "modelUnavailable"};
    const diagnosticLabels = {air_measurement_gap: "modelGap", ventilation_drop: "modelVentilationDrop",
      sensor_offset_or_local_disturbance: "modelSensorSuspect", unresolved_sensor_or_disturbance: "modelSensorSuspect",
      supply_temperature_change: "modelSupplyChange", possible_room_coupling_change: "modelCouplingChange",
      common_jump_or_system_disturbance: "modelCommonJump", cold_start: "modelColdStart"};
    const roomName = id => byId(rooms, id)?.name ?? id;
    const labeled = (key, value) => node("div", {}, node("dt", {}, this.t(key)), node("dd", {}, value));
    const diagnoses = (estimate.diagnoses ?? []).map(item => {
      const affected = item.room_ids ?? (item.room_id ? [item.room_id] : Object.keys(item.innovations_k ?? {}));
      const suffix = affected.length ? ` · ${affected.map(roomName).join(", ")}` : "";
      return node("li", {}, this.modelLabel(diagnosticLabels, item.code) + suffix);
    });
    const lastTrial = lab.trial.journal.at(-1);
    const info = node("div", {}, this.section("modelEstimate",
      node("dl", {}, labeled("modelQuality", this.modelLabel(qualityLabels, estimate.quality)),
        labeled("modelVersion", estimate.model_version), labeled("modelCutoff", this.formatTime(estimate.data_through)),
        labeled("modelMeasuredSupply", this.formatNumber(lab.measured_supply_c, " °C")),
        labeled("modelRecordedSupply", this.formatNumber(lab.supply_setpoint_c, " °C")),
        labeled("modelPhase", this.modelLabel(phaseLabels, lab.trial.current?.phase ?? "passive")),
        labeled("modelTrialPump", this.state(this.live.snapshot.pump_on))),
      this.table(["room", "modelAir", "modelFloor", "modelSigma", "modelRegime"], rooms.map(room => [room.name,
        this.formatNumber(estimate.air_c[room.id]), this.formatNumber(estimate.floor_c[room.id]),
        this.formatNumber(estimate.air_uncertainty_k[room.id]), this.modelLabel(regimeLabels, estimate.regimes?.[room.id])])),
      diagnoses.length ? node("div", {}, node("h3", {}, this.t("modelDisturbances")), node("ul", {}, ...diagnoses)) : "",
      lastTrial?.reason === "resident_cancelled" ? this.hint("modelResidentCancelled") : ""));
    if (rows.length) {
      const weatherLabels = {archived_forecast: "modelWeatherArchive", archived_with_persistence: "modelWeatherPartial",
        archived_with_missing: "modelWeatherPartial", persistence: "modelWeatherPersistence", missing: "modelWeatherMissing"};
      const forecasts = this.section("modelForecast",
      this.modelForecastContext?.status === "archived" ? this.hint("modelArchivedForecast") : "",
      this.hint(rows[0].plan?.assumption === "committed_virtual_actuation"
        ? "modelCommittedForecast" : "modelForecastHint"),
      node("dl", {}, labeled("modelOrigin", this.formatTime(rows[0].issued_at)),
        labeled("modelCutoff", this.formatTime(rows[0].data_through))),
      this.table(["room", "modelHorizon", "modelExpected", "modelBand", "modelBandBasis", "modelWeatherBasis"], rows.flatMap(row =>
        rooms.filter(room => Object.hasOwn(row.air_c, room.id)).map(room => {
          const calibrated = row.uncertainty_components?.calibrated_rooms?.includes(room.id);
          return [room.name, this.formatNumber(row.horizon_seconds / 3600, " h"), this.formatNumber(row.air_c[room.id]),
            [row.lower_c[room.id], row.upper_c[room.id]].map(value => this.formatNumber(value)).join(" … "),
            this.t(calibrated ? "modelEmpirical" : "modelProvisional"), this.modelLabel(weatherLabels, row.weather?.mode)];
        }))));
      info.append(forecasts, this.modelTimelineSummary(this.modelReport.timeline ?? [], roomName));
    }
    if (!rows.length && this.modelForecastContext?.status === "superseded") {
      info.append(this.hint("modelSupersededForecast"));
    }
    if (this.modelReport.model) info.append(details("modelGraph", this.modelReport.model));
    const diagnostic = this.modelReport.diagnostic;
    if (diagnostic?.plants) info.append(this.modelFitSummary(diagnostic));
    if (diagnostic?.metrics?.length) {
      info.append(this.section("modelReplayMetrics", this.table(["room", "modelHorizon", "modelRegime", "modelMae", "modelSamples"],
        diagnostic.metrics.map(row => [roomName(row.room_id), this.formatNumber(row.horizon_seconds / 3600, " h"),
          this.modelLabel(regimeLabels, row.regime), this.formatNumber(row.mae_k), this.formatNumber(row.samples)]))));
    }
    if (diagnostic) info.append(details("modelDiagnostics", diagnostic));
    if (lab.trial.journal.length) info.append(details("controllerJournal", lab.trial.journal));
    this.updateTable(this.modelData, info);
  }

  overview() {
    const overview = node("div");
    this.liveData = node("dl");
    const sim = this.section("simulation", this.liveData);
    if (this.canEdit) {
      const steps = this.select(this.t("step"), this.step, [
        ["1", this.t("second")], ["60", this.t("minute")], ["900", this.t("quarter")], ["3600", this.t("hour")],
      ], value => { this.step = value; });
      this.stepButton = this.action("advance", () => this.request(
        "advance", {seconds: Number(this.step)}, result => this.accept(result),
      ), {class: "primary"});
      this.automaticButton = this.action("run", () => this.request(
        "automatic", {enabled: !this.running}, result => this.accept(result),
      ));
      sim.append(node("div", {class: "actions stack"}, steps, this.stepButton, this.automaticButton));
    }
    this.roomData = node("div");
    this.circuitData = node("div");
    this.previewData = node("div", {class: "stack", "aria-live": "polite"});
    this.previewButton = this.action("previewAction", () => {
      const at = trim(this.previewAt);
      if (!finiteDate(at)) {
        this.error = this.t("invalidDate");
        this.updateStatus();
        return;
      }
      this.request("preview", {at}, result => {
        this.preview = result;
        this.updatePreview();
      });
    });
    const previewDefault = this.isoInZone(Date.parse(this.live.snapshot.time), this.live.config.timezone);
    const date = this.input(this.t("at"), this.previewAt || previewDefault, value => {
      this.previewAt = value;
    }, {type: "text", spellcheck: "false", placeholder: "2026-01-05T07:00+01:00"});
    if (!this.previewAt) this.previewAt = date.querySelector("input").value;
    overview.append(sim, this.section("currentTargets", this.roomData), this.section("circuits", this.circuitData),
      this.section("preview", this.hint("previewHint"),
        node("div", {class: "fields"}, date, this.previewButton), this.previewData));
    this.updatePreview();
    return overview;
  }

  get running() {
    return this.live?.automatic ?? this.live?.snapshot.automatic ?? false;
  }

  updatePreview() {
    if (this.previewData && this.preview) {
      this.previewData.replaceChildren(node("h3", {}, this.formatTime(this.preview.time)),
        this.roomTable(this.preview.rooms, false));
    }
  }

  week() {
    const {rooms, timezone} = this.live.config;
    this.weekRoom = byId(rooms, this.weekRoom)?.id ?? rooms[0]?.id;
    this.weekDate ||= this.isoInZone(Date.parse(this.live.snapshot.time), timezone).slice(0, 10);
    this.weekData = node("div", {class: "stack", "aria-live": "polite"});
    this.weekButton = this.action("showWeek", () => {
      // Resolve an instant at local noon to identify the selected civil date.
      // The server resolves all week boundaries and scheduling transitions.
      const desired = Date.parse(`${this.weekDate}T12:00:00Z`);
      const guess = this.isoInZone(desired, timezone);
      const displayed = Date.parse(`${guess.slice(0, 19)}Z`);
      const at = this.isoInZone(desired + (desired - displayed), timezone);
      if (!finiteDate(at) || at.slice(0, 10) !== this.weekDate) {
        this.error = this.t("badWeekDate");
        this.updateStatus();
        return;
      }
      const room = this.weekRoom;
      const date = this.weekDate;
      this.request("week", {at, room_id: room}, result => {
        if (this.weekRoom !== room || this.weekDate !== date) return;
        this.weekPreview = result;
        this.updateWeek();
      });
    }, {class: "primary"});
    const updateSelection = () => {
      this.weekPreview = null;
      this.updateWeek();
    };
    const room = this.select(this.t("room"), this.weekRoom, rooms.map(item => [item.id, item.name]), id => {
      this.weekRoom = id;
      updateSelection();
    });
    const date = this.input(this.t("weekDate"), this.weekDate, value => {
      this.weekDate = value;
      updateSelection();
    }, {type: "date"});
    const section = this.section("week", this.hint("weekHint"), this.hint("timezone", " · ", timezone),
      node("div", {class: "fields"}, room, date, this.weekButton), this.weekData);
    this.updateWeek();
    return section;
  }

  updateWeek() {
    if (!this.weekData) return;
    const formatDay = new Intl.DateTimeFormat(this.languageIndex === 0 ? "de" : "en", {timeZone: "UTC", dateStyle: "full"});
    const days = this.weekPreview?.days ?? [];
    this.weekData.replaceChildren(...days.map(day => {
      const title = formatDay.format(new Date(`${day.date}T12:00:00Z`));
      const rows = day.segments.map(segment => [
        segment.at.slice(11),
        this.formatBand([segment.target_min, segment.target_nominal, segment.target_max]),
        this.formatTime(segment.target_deadline),
        this.formatSource(segment, true),
      ]);
      return node("article", {class: "card"}, node("h3", {}, title),
        this.table(["weekTime", "band", "deadline", "source"], rows));
    }));
  }

  updateLive() {
    if (this.tab === "planning" && this.acceptPlanButton && this.heatPlan) {
      const current = sameData(this.live?.snapshot.publication, this.heatPlan.input_watermark);
      this.acceptPlanButton.disabled = !current || !this.heatPlan.dispatchable || this.planningBusy;
      this.planStaleMessage.hidden = current;
    }

    if (this.abortTrialButton) {
      const trial = this.live?.snapshot.model_lab?.trial;
      this.abortTrialButton.hidden = !(trial?.current || trial?.policy?.enabled || this.modelCancelling);
    }
    if (this.modelData) this.updateModel();
    this.updateLearning();
    this.updateLearningArchive();
    for (const [heading, kind, override] of this.overrideHeadings) {
      const text = `${this.t(kind)} · ${this.overrideState(override)}`;
      if (heading.textContent !== text) heading.textContent = text;
    }
    if (this.controllerSummary) this.updateController();
    if (!this.liveData) return;
    const snapshot = this.live.snapshot;
    this.liveData.replaceChildren(...[
      ["time", this.formatTime(snapshot.time)], ["pump", this.state(snapshot.pump_on)],
      ["automatic", this.t(this.running ? "running" : "paused")],
    ].map(([label, value]) => node("div", {}, node("dt", {}, this.t(label)), node("dd", {}, value))));
    this.updateTable(this.roomData, this.roomTable(snapshot.rooms));
    this.updateTable(this.circuitData, this.table(["circuit", "group", "command", "opening", "flow"],
      snapshot.circuits?.map(circuit => {
        const config = byId(this.live.config.circuits, circuit.id);
        return [circuit.name ?? config?.name ?? circuit.id, circuit.valve_group ?? config?.valve_group,
          this.state(circuit.valve_command),
          this.formatNumber(circuit.valve_opening == null ? null : circuit.valve_opening * 100, " %"),
          this.formatNumber(circuit.effective_flow)];
      })));
    if (this.automaticButton) this.automaticButton.textContent = this.t(this.running ? "pause" : "run");
  }

  updateTable(container, replacement) {
    const previous = container.firstElementChild;
    if (previous?.isEqualNode(replacement)) return;
    const focused = previous && this.shadowRoot.activeElement === previous;
    const scrollLeft = previous?.scrollLeft ?? 0;
    container.replaceChildren(replacement);
    replacement.scrollLeft = scrollLeft;
    if (focused) replacement.focus({preventScroll: true});
  }

  programOptions() {
    return this.draft.programs.map(program => [program.id, program.name]);
  }

  roomsUsing(programId) {
    return this.draft.rooms.filter(room => room.program_id === programId);
  }

  programUsage(programId) {
    const rooms = this.roomsUsing(programId);
    return node("p", {class: "hint"}, this.t("affected"), " · ",
      rooms.length ? rooms.map(room => room.name).join(", ") : this.t("none"));
  }

  programs() {
    const content = node("div");
    const list = this.draft.programs;
    const program = byId(list, this.selectedProgram) ?? list[0];
    const box = this.section("programs");
    if (program) {
      this.selectedProgram = program.id;
      box.append(this.select(this.t("program"), program.id, this.programOptions(), id => {
        this.selectedProgram = id;
        this.render();
      }));
    }
    if (this.canEdit) {
      const add = this.action("addProgram", () => {
        const name = this.t("newProgram");
        const id = nextId(list, name, "program");
        list.push({id, name, points: [firstPoint()]});
        this.selectedProgram = id;
        this.render();
      });
      const toolbar = node("div", {class: "actions stack"}, add);
      if (program) {
        toolbar.append(this.action("copyProgram", () => {
          const clone = structuredClone(program);
          clone.name += this.t("copySuffix");
          clone.id = nextId(list, clone.name, "program");
          list.push(clone);
          this.selectedProgram = clone.id;
          this.render();
        }));
        const remove = this.action("deleteProgram", () => {
          this.draft.programs = list.filter(entry => entry !== program);
          this.selectedProgram = null;
          this.render();
        }, {class: "danger"});
        remove.disabled = list.length <= 1 || this.roomsUsing(program.id).length > 0;
        toolbar.append(remove);
        if (this.roomsUsing(program.id).length) box.append(this.hint("usedProgram"));
      }
      box.append(toolbar);
    }
    if (program) {
      box.append(node("div", {class: "stack"},
        this.input(this.t("programName"), program.name, this.canEdit && (value => {
          program.name = value;
          this.updateOptionLabels(content, program.id, value);
        })), this.programUsage(program.id), this.hint("programImpact"),
        this.hint("timezone", " · ", this.draft.timezone)));
      const points = node("div", {class: "stack"}, node("h3", {}, this.t("points")));
      program.points.forEach(point => points.append(this.pointCard(program, point)));
      if (this.canEdit) points.append(this.action("addPoint", () => {
        const point = firstPoint();
        // Keep the new point on a free weekly slot when its defaults overlap.
        const occupied = new Set(program.points.map(other => other.local_time));
        let minute = 420;
        while (minute < 1440 && occupied.has(point.local_time)) {
          minute += 30;
          point.local_time = `${String(Math.floor(minute / 60)).padStart(2, "0")}:${String(minute % 60).padStart(2, "0")}`;
        }
        if (minute === 1440) point.local_time = "";
        point.id = nextId(program.points, `point_${point.local_time}`, "point");
        program.points.push(point);
        this.render();
      }));
      box.append(points);
    }
    content.append(box, this.section("assigns",
      node("div", {class: "grid"}, ...this.draft.rooms.map(room =>
        this.select(room.name, room.program_id, this.programOptions(), this.canEdit && (value => {
          room.program_id = value;
          this.render();
        }))))));
    return content;
  }

  pointCard(program, point) {
    const output = node("output", {class: "hint"});
    const updateBand = () => {
      const band = absoluteBand(point);
      const outside = this.roomsUsing(program.id).filter(room => this.outsideRoom(room, band));
      output.textContent = this.formatBand(band);
      if (allFinite(band) && outside.length) {
        output.textContent += ` · ${this.t("outside")} ${outside.map(room => room.name).join(", ")}`;
      }
      output.classList.toggle("error", allFinite(band) && outside.length > 0);
    };
    const time = this.input(this.t("localTime"), point.local_time, this.canEdit && (value => { point.local_time = value; }), {type: "time"});
    const fields = node("div", {class: "fields"}, time,
      this.number("nominal", point, "nominal_c", this.canEdit && updateBand),
      this.number("minOffset", point, "minimum_offset_k", this.canEdit && updateBand, {minimum: 0}),
      this.number("maxOffset", point, "maximum_offset_k", this.canEdit && updateBand, {minimum: 0}));
    const dayControls = node("fieldset", {},
      node("legend", {}, this.t("weekdays")),
      node("div", {class: "weekdays"}, ...weekdays.map((day, index) => {
        const dayNumber = index + 1;
        return this.checkbox(day[this.languageIndex], point.weekdays.includes(dayNumber), this.canEdit && (enabled => {
          point.weekdays = days.filter(value => value === dayNumber ? enabled : point.weekdays.includes(value));
        }));
      })));
    const card = node("div", {class: "card"}, fields, dayControls, output);
    updateBand();
    if (this.canEdit) {
      const remove = this.action("removePoint", () => {
        program.points = program.points.filter(entry => entry !== point);
        this.render();
      }, {class: "danger"});
      remove.disabled = program.points.length <= 1;
      card.append(node("div", {class: "actions stack"}, remove));
    }
    return card;
  }

  topology() {
    const content = node("div");
    const admin = this.live.can_admin;
    const rooms = this.draft.rooms;
    const circuits = this.draft.circuits;
    const zones = this.draft.zones ?? [];
    const namedZones = new Set(zones.map(zone => zone.id));
    const implicitRooms = rooms.filter(room => room.zone_id == null && !namedZones.has(room.id));
    const zoneOptions = [...zones, ...implicitRooms].map(entry => [entry.id, entry.name]);
    const zoneCards = node("div", {class: "grid"}, ...zones.map(zone => {
      const name = this.input(this.t("name"), zone.name, admin && (value => {
        zone.name = value;
        this.updateOptionLabels(content, zone.id, value, this.t("zone"));
      }));
      const card = node("div", {class: "card"}, name);
      if (admin) {
        const remove = this.action("removeZone", () => {
          this.draft.zones = zones.filter(entry => entry !== zone);
          this.render();
        }, {class: "danger"});
        remove.disabled = [...rooms, ...circuits].some(entry => entry.zone_id === zone.id);
        card.append(node("div", {class: "stack"}, remove));
        if (remove.disabled) card.append(this.hint("zoneUsed"));
      }
      return card;
    }));
    const zoneSection = this.section("zones", zones.length ? zoneCards : this.hint("empty"));
    if (admin) zoneSection.append(this.action("addZone", () => {
      const name = this.t("newZone");
      const id = nextId([...zones, ...rooms], name, "zone");
      this.draft.zones = [...zones, {id, name}];
      this.render();
    }));
    const roomCards = node("div", {class: "grid"}, ...rooms.map(room => {
      const name = this.input(this.t("name"), room.name, admin && (value => {
        room.name = value;
        this.updateOptionLabels(circuitSection, room.id, value, this.t("room"));
        if (implicitRooms.includes(room)) this.updateOptionLabels(content, room.id, value, this.t("zone"));
        for (const label of circuitSection.querySelectorAll("label[data-path]")) {
          if (label.dataset.path === room.id) label.lastChild.textContent = value;
        }
      }));
      const fields = node("div", {class: "fields"},
        this.select(this.t("program"), room.program_id, this.programOptions(), this.canEdit
          && (value => { room.program_id = value; })),
        this.number("lowLimit", room, "temperature_min_c", admin, {optional: true}),
        this.number("highLimit", room, "temperature_max_c", admin, {optional: true}));
      fields.children[1].querySelector("input").placeholder = "5";
      fields.children[2].querySelector("input").placeholder = "35";
      const links = node("div", {class: "fields stack"},
        this.select(this.t("zone"), room.zone_id ?? "", [
          ["", this.t("implicitZone")],
          ...zoneOptions.filter(([id]) => id !== room.id || namedZones.has(id)),
        ],
          admin && (value => { room.zone_id = value || null; })),
        this.temperatureInput(room, admin));
      const card = node("div", {class: "card"}, name, node("div", {class: "stack"}, fields), links);
      if (admin) {
        const remove = this.action("removeRoom", () => {
          this.draft.rooms = rooms.filter(entry => entry !== room);
          this.render();
        }, {class: "danger"});
        remove.disabled = rooms.length <= 1
          || circuits.some(circuit => circuit.room_id === room.id || circuit.path_room_ids?.includes(room.id))
          || implicitRooms.includes(room) && [...rooms, ...circuits].some(entry => entry.zone_id === room.id)
          || this.draft.overrides.some(override => override.room_ids.includes(room.id));
        card.append(node("div", {class: "stack"}, remove));
        if (remove.disabled && rooms.length > 1) card.append(this.hint("roomUsed"));
      }
      return card;
    }));
    const roomSection = this.section("rooms", rooms.length ? roomCards : this.hint("empty"));
    if (admin) {
      const add = this.action("addRoom", () => {
        const name = this.t("newRoom");
        rooms.push({id: nextId(rooms, name, "room"), name, program_id: this.draft.programs[0].id});
        this.render();
      });
      add.disabled = !this.draft.programs.length;
      roomSection.append(add);
    }
    const groupOptions = [...new Set(circuits.map(circuit => circuit.valve_group))].sort();
    const circuitCards = node("div", {class: "grid"}, ...circuits.map(circuit => {
      const name = this.input(this.t("name"), circuit.name, admin && (value => { circuit.name = value; }));
      const group = this.input(this.t("group"), circuit.valve_group, admin && (value => { circuit.valve_group = value; }),
        {list: "valve-groups", spellcheck: "false"});
      const fields = node("div", {class: "fields"}, this.select(this.t("room"), circuit.room_id,
        rooms.map(room => [room.id, room.name]), admin && (value => { circuit.room_id = value; })), group);
      const zone = this.select(this.t("zone"), circuit.zone_id ?? "", [["", this.t("inheritedZone")], ...zoneOptions],
        admin && (value => { circuit.zone_id = value || null; }));
      const path = node("fieldset", {}, node("legend", {}, this.t("pathRooms")),
        node("div", {class: "weekdays"}, ...rooms.map(room => {
          const label = this.checkbox(room.name, circuit.path_room_ids?.includes(room.id), admin && (included => {
            const route = circuit.path_room_ids ?? [];
            circuit.path_room_ids = included ? [...route, room.id] : route.filter(id => id !== room.id);
          }));
          label.dataset.path = room.id;
          return label;
        })));
      const card = node("div", {class: "card"}, name, node("div", {class: "stack"}, fields),
        node("div", {class: "stack"}, zone), path);
      if (admin) card.append(node("div", {class: "stack"}, this.action("removeCircuit", () => {
        this.draft.circuits = circuits.filter(entry => entry !== circuit);
        this.render();
      }, {class: "danger"})));
      return card;
    }));
    const circuitSection = this.section("circuits", this.hint("groupHint"),
      circuits.length ? circuitCards : this.hint("empty"),
      node("datalist", {id: "valve-groups"}, ...groupOptions.map(value => node("option", {value}))));
    if (admin) {
      const add = this.action("addCircuit", () => {
        const name = this.t("newCircuit");
        const id = nextId(circuits, name, "circuit");
        circuits.push({id, name, room_id: rooms[0].id, valve_group: nextId(groupOptions.map(id => ({id})), id, "valve")});
        this.render();
      });
      add.disabled = !rooms.length;
      circuitSection.append(add);
    }
    content.append(zoneSection, roomSection, circuitSection);
    return content;
  }

  temperatureInput(room, admin) {
    const savedSensor = byId(this.baseConfig.rooms, room.id)?.temperature_sensor;
    const virtual = room.temperature_sensor ?? savedSensor;
    const label = virtual ? `${this.t("virtualSensor")} · ${virtual}` : this.t("virtualSensor");
    const options = [["virtual", label], ["unavailable", this.t("unavailableSensor")]];
    return this.select(this.t("sensor"), room.temperature_sensor === null ? "unavailable" : "virtual",
      options, admin && (mode => {
        if (mode === "unavailable") room.temperature_sensor = null;
        else if (virtual !== undefined && virtual !== null) room.temperature_sensor = virtual;
        else delete room.temperature_sensor;
      }));
  }

  isoInZone(time, timezone) {
    try {
      const parts = new Intl.DateTimeFormat("en-GB", {timeZone: timezone, year: "numeric", month: "2-digit",
        day: "2-digit", hour: "2-digit", minute: "2-digit", second: "2-digit", hourCycle: "h23",
        timeZoneName: "longOffset"}).formatToParts(new Date(time));
      const p = Object.fromEntries(parts.map(({type, value}) => [type, value]));
      const offset = p.timeZoneName === "GMT" ? "+00:00" : p.timeZoneName.slice(3);
      return `${p.year}-${p.month}-${p.day}T${p.hour}:${p.minute}:${p.second}${offset}`;
    } catch {
      return "";
    }
  }

  overrideState(override) {
    const rooms = this.live.snapshot.rooms ?? [];
    if (rooms.some(room => room.active_override_id === override.id)) return this.t("active");
    if (rooms.some(room => room.displaced_override_ids?.includes(override.id))) return this.t("displaced");
    if (Date.parse(override.ends_at) <= Date.parse(this.live.snapshot.time)) return this.t("ended");
    return this.t("scheduled");
  }

  overrides() {
    const entries = this.draft.overrides;
    const cards = node("div", {class: "grid"}, ...entries.map(override => this.overrideCard(override)));
    const section = this.section("overrides", entries.length ? cards : this.hint("empty"));
    if (this.canEdit) {
      const create = kind => () => {
        const now = Date.parse(this.live.snapshot.time);
        const timezone = this.draft.timezone;
        const id = nextId(entries, kind, "override");
        entries.push({
          id, kind, timezone, reason: this.t(kind), priority: kind === "party" ? 10 : 20,
          starts_at: this.isoInZone(now, timezone), ends_at: this.isoInZone(now + 2 * 3600000, timezone),
          room_ids: [], targets: {},
        });
        this.render();
      };
      section.append(node("div", {class: "actions"},
        this.action("addOverride", create("exception")), this.action("party", create("party"))));
    }
    return section;
  }

  overrideCard(override) {
    const stored = byId(this.baseConfig.overrides, override.id);
    // Keep scheduled inputs editable and preserve the resolved contract of saved overrides.
    const editable = this.canEdit && !stored;
    const kind = override.kind === "party" ? "party" : "exception";
    const fields = node("div", {class: "fields"},
      this.input(this.t("reason"), override.reason, editable && (value => { override.reason = value; })),
      this.number("priority", override, "priority", editable));
    const dates = node("div", {class: "fields stack"},
      this.input(this.t("from"), override.starts_at, editable && (value => { override.starts_at = value; })),
      this.input(this.t("until"), override.ends_at, editable && (value => { override.ends_at = value; })));
    const rooms = node("fieldset", {}, node("legend", {}, this.t("rooms")),
      node("div", {class: "weekdays"}, ...this.draft.rooms.map(room => this.checkbox(
        room.name, override.room_ids.includes(room.id), editable && (included => {
          if (included) {
            override.room_ids.push(room.id);
            const target = kind === "party" ? {nominal_delta_k: 1} : {nominal_c: 20};
            override.targets = {...override.targets, [room.id]: target};
          } else {
            override.room_ids = override.room_ids.filter(id => id !== room.id);
            delete override.targets[room.id];
          }
          this.render();
        })))));
    const targets = override.room_ids.map(id => {
      const target = override.targets[id];
      if (!target) return node("div");
      const useDelta = Number.isFinite(target.nominal_delta_k) || kind === "party" && target.nominal_c === undefined;
      return node("fieldset", {},
        node("legend", {}, byId(this.draft.rooms, id)?.name ?? id),
        node("div", {class: "fields"},
          this.number(useDelta ? "delta" : "nominal", target, useDelta ? "nominal_delta_k" : "nominal_c", editable),
          this.number("minOffset", target, "minimum_offset_k", editable, {optional: true, minimum: 0}),
          this.number("maxOffset", target, "maximum_offset_k", editable, {optional: true, minimum: 0})));
    });
    const heading = node("h3", {}, this.t(kind));
    if (stored) this.overrideHeadings.push([heading, kind, stored]);
    const card = node("div", {class: "card"}, heading, fields, dates,
      this.hint("timezone", " · ", override.timezone), rooms, ...targets, this.hint("inherits"));
    if (this.canEdit) card.append(this.action("removeOverride", () => {
      this.draft.overrides = this.draft.overrides.filter(entry => entry !== override);
      this.render();
    }, {class: "danger"}));
    return card;
  }

  roomLimits(room) {
    return [room.temperature_min_c ?? 5, room.temperature_max_c ?? 35];
  }

  outsideRoom(room, band) {
    const [lower, upper] = this.roomLimits(room);
    return band[0] < lower || band[2] > upper;
  }

  validateDraft(config) {
    for (const [entries, label] of [[config.zones ?? [], "zones"], [config.rooms, "rooms"],
      [config.circuits, "circuits"], [config.programs, "programs"]]) {
      if (entries.some(item => !item.name)) return `${this.t(label)} · ${this.t("invalidName")}`;
    }
    for (const room of config.rooms) {
      const [lower, upper] = this.roomLimits(room);
      if (!allFinite([lower, upper]) || lower >= upper) return `${room.name} · ${this.t("invalidLimit")}`;
    }
    if (config.circuits.some(circuit => !circuit.valve_group)) return `${this.t("group")} · ${this.t("invalidName")}`;
    for (const program of config.programs) {
      if (!program.points.length) return `${program.name} · ${this.t("missingPoint")}`;
      const occupied = new Set();
      for (const point of program.points) {
        const numbers = [point.nominal_c, point.minimum_offset_k, point.maximum_offset_k];
        if (!point.weekdays.length || !/^(?:[01]\d|2[0-3]):[0-5]\d$/.test(point.local_time)
            || !allFinite(numbers) || point.minimum_offset_k < 0 || point.maximum_offset_k < 0) {
          return `${program.name} · ${this.t("invalidPoint")}`;
        }
        for (const day of point.weekdays) {
          const key = `${day}-${point.local_time}`;
          if (occupied.has(key)) return `${program.name} · ${this.t("overlap")}`;
          occupied.add(key);
        }
        const band = absoluteBand(point);
        const outside = config.rooms.filter(room => room.program_id === program.id && this.outsideRoom(room, band));
        if (outside.length) return `${program.name} · ${outside.map(room => room.name).join(", ")} · ${this.t("outside")}`;
      }
    }
    for (const override of config.overrides) {
      const stored = byId(this.baseConfig.overrides, override.id);
      if (stored && sameData(stored, override)) continue;
      if (!finiteDate(override.starts_at) || !finiteDate(override.ends_at)) return this.t("invalidDate");
      if (Date.parse(override.ends_at) <= Date.parse(override.starts_at)) return this.t("overrideTime");
      if (!override.reason) return this.t("invalidName");
      if (!Number.isInteger(override.priority) || !override.room_ids.length || override.room_ids.some(id => {
        const target = override.targets[id];
        return !target || !Number.isFinite(target.nominal_c ?? target.nominal_delta_k)
          || target.nominal_delta_k <= 0
          || [target.minimum_offset_k, target.maximum_offset_k].some(offset =>
            offset !== undefined && (!Number.isFinite(offset) || offset < 0));
      })) return this.t("overrideTargets");
    }
    return "";
  }

  impactedRooms(config) {
    return config.rooms.flatMap(room => {
      const before = byId(this.baseConfig.rooms, room.id);
      const program = byId(config.programs, room.program_id);
      const previous = byId(this.baseConfig.programs, before?.program_id);
      return before?.program_id === room.program_id && sameData(previous, program) ? []
        : [[room.name, previous?.name ?? "—", program?.name ?? "—"]];
    });
  }

  reviewSave() {
    if (!this.dirty || this.stale || this.busy) return;
    const config = structuredClone(this.draft);
    for (const item of [...config.zones ?? [], ...config.rooms, ...config.circuits, ...config.programs]) item.name = trim(item.name);
    for (const circuit of config.circuits) circuit.valve_group = trim(circuit.valve_group);
    for (const override of config.overrides) override.reason = trim(override.reason);
    this.error = this.validateDraft(config);
    this.updateStatus();
    if (this.error) {
      this.notice.scrollIntoView({block: "nearest"});
      return;
    }
    const previousLabel = this.languageIndex === 0 ? "Bisher" : "Current";
    const nextLabel = this.languageIndex === 0 ? "Nach dem Speichern" : "After saving";
    const dialog = node("dialog", {class: "card"});
    const title = node("h2", {id: "review-heading"}, this.t("onSave"));
    dialog.setAttribute("aria-labelledby", title.id);
    dialog.addEventListener("close", () => dialog.remove());
    const cancel = node("button", {type: "button"}, this.languageIndex === 0 ? "Zurück" : "Back");
    cancel.onclick = () => dialog.close();
    const save = this.action("save", () => {
      dialog.close();
      if (this.stale) return;
      this.request("save", {config, revision: this.baseRevision}, result => {
        this.saved = true;
        this.accept(result, true);
      });
    }, {class: "primary"});
    const impact = this.impactedRooms(config);
    const table = impact.length ? node("div", {class: "table", tabindex: "0"},
      node("table", {}, node("thead", {}, node("tr", {}, ...[this.t("room"), previousLabel, nextLabel]
        .map(label => node("th", {scope: "col"}, label)))),
      node("tbody", {}, ...impact.map(row => node("tr", {}, ...row.map(value => node("td", {}, value)))))))
      : this.hint("none");
    dialog.append(title, node("h3", {}, this.t("affected")), table,
      node("div", {class: "actions stack"}, cancel, save));
    this.shadowRoot.append(dialog);
    dialog.showModal();
  }
}

const minuteOfDay = time => Number(time.slice(0, 2)) * 60 + Number(time.slice(3));
const clockTime = minute => [Math.floor(minute / 60), minute % 60].map(n => String(n).padStart(2, "0")).join(":");
const roundedTemperature = value => Math.round(value * 1e8) / 1e8;
const validComfortBand = (item, delta = 0) => {
  if (![item.nominal_c, item.minimum_offset_k].every(Number.isFinite)
      || !(item.maximum_offset_k === null || Number.isFinite(item.maximum_offset_k))) return false;
  const values = absoluteBand(item).map(value => roundedTemperature((value ?? item.nominal_c) + delta));
  return allFinite(values) && values[0] >= 5 && values[2] <= 35 &&
    item.minimum_offset_k >= 0 && (item.maximum_offset_k === null || item.maximum_offset_k >= 0);
};

// A dialog owns its draft independently of the virtual plant editor and the OBSERVE poll.
class ComfortDialog {
  constructor(panel) {
    this.panel = panel;
    this.t = key => panel.t(key);
    this.tab = "comfortWeek";
    this.manual = new Map();
    this.body = node("div", {class: "comfort-body"});
    this.status = node("span", {role: "status"});
    this.actions = node("div", {class: "actions"});
    this.dialog = node("dialog", {class: "comfort", "aria-labelledby": "comfort-title"},
      node("div", {class: "comfort-row comfort-head"}, node("h2", {id: "comfort-title"}, this.t("comfort")),
        panel.pilotStop(),
        this.icon("comfortClose", "M6 6L18 18M6 18L18 6", () => this.close(true))),
      this.body, node("div", {class: "comfort-row comfort-foot"}, this.status, this.actions));
    this.dialog.oncancel = event => {
      event.preventDefault();
      this.close(true);
    };
    panel.shadowRoot.append(this.dialog);
    this.dialog.showModal();
    this.onVisibility = () => {
      clearTimeout(this.timer);
      clearTimeout(this.switchTimer);
      if (!document.hidden && this.state) this.request("get", {}, true);
    };
    document.addEventListener("visibilitychange", this.onVisibility);
    this.request("get");
  }

  get dirty() {
    return this.state && !sameData(this.state.config, this.draft);
  }

  close(ask = false) {
    if (ask && (this.pending || this.dirty && !window.confirm(this.t("comfortDiscard")))) return;
    document.removeEventListener("visibilitychange", this.onVisibility);
    clearTimeout(this.timer);
    clearTimeout(this.switchTimer);
    this.dialog.close();
    this.dialog.remove();
    this.panel.comfortDialog = null;
  }

  icon(key, path, handler) {
    const button = this.panel.action(key, handler, {class: "icon", "aria-label": this.t(key), title: this.t(key)});
    const svg = document.createElementNS("http://www.w3.org/2000/svg", "svg");
    svg.setAttribute("viewBox", "0 0 24 24");
    svg.setAttribute("aria-hidden", "true");
    const line = document.createElementNS(svg.namespaceURI, "path");
    line.setAttribute("d", path);
    line.setAttribute("fill", "none");
    line.setAttribute("stroke", "currentColor");
    line.setAttribute("stroke-width", "2");
    line.setAttribute("stroke-linejoin", "round");
    svg.append(line);
    button.replaceChildren(svg);
    return button;
  }

  switchStates() {
    const states = this.panel._hass.states;
    return Object.values(this.state.zones).flatMap(zone =>
      Object.values(zone.switches).map(id => states?.[id]?.state));
  }

  checkSwitches() {
    if (this.state && !sameData(this.observed, this.switchStates())) this.request("get", {}, true);
  }

  scheduleRefresh() {
    clearTimeout(this.timer);
    this.observed = this.switchStates();
    if (document.hidden) return;
    // Weekly points can change the current target without changing the revision
    // or a switch. Use the server clock even when the browser clock differs.
    const now = Date.parse(this.state.now);
    if (!Number.isFinite(now)) return;
    const nextMinute = now + 60000 - now % 60000;
    const ends = Object.values(this.state.zones).map(zone => Date.parse(zone.active?.end)).filter(Number.isFinite);
    const remaining = Math.min(nextMinute, ...ends) - now;
    this.timer = setTimeout(() => this.request("get", {}, true), Math.max(100, remaining));
  }

  async request(action, payload = {}, background = false) {
    if (background && document.hidden) return;
    if (!this.panel.live?.can_admin || this.pending && (!this.refreshing || background)) {
      if (background) this.refreshQueued = true;
      return;
    }
    // A user action may overtake a read-only refresh. Never apply the older reply.
    const ticket = this.ticket = Symbol();
    this.refreshing = background;
    const message = {type: "thermotwin/comfort", action, payload};
    if (action !== "get") message.revision = this.state.revision;
    this.pending = true;
    if (!background) {
      this.body.inert = true;
      this.feedback(this.t("loading"));
    }
    try {
      const result = await this.panel._hass.callWS(message);
      if (ticket !== this.ticket || !this.dialog.open || !this.panel.live?.can_admin) return;
      const changed = !sameData(this.state?.config, result.config);
      if (background && changed && this.dirty) {
        this.observed = this.switchStates();
        this.stale = true;
        this.feedback(this.t("revision"), true);
        return;
      }
      this.state = result;
      if (action === "save" || action === "get" && (!background || changed)) {
        this.draft = structuredClone(result.config);
        this.stale = false;
      }
      this.scheduleRefresh();
      // HA registers a newly created switch asynchronously, after saving its preset.
      if (action === "save" && Object.values(result.zones).some(z => Object.values(z.switches).includes(null))) {
        clearTimeout(this.switchTimer);
        this.switchTimer = setTimeout(() => this.request("get", {}, true), 1000);
      }
      if (action === "override") this.manual.delete(this.zone);
      if (!background || changed) this.render();
      else this.refreshActive();
      if (!background) this.feedback(action === "save" ? this.t("saved") : "");
    } catch (error) {
      if (ticket !== this.ticket || !this.dialog.open) return;
      this.feedback(String(error?.message ?? error?.code ?? this.t("failures")), true);
      if (!this.state) this.actions.replaceChildren(this.panel.action("comfortReload", () => this.reload()));
      if (background && !document.hidden) {
        clearTimeout(this.timer);
        this.timer = setTimeout(() => this.request("get", {}, true), 60000);
      }
    } finally {
      if (ticket === this.ticket) {
        this.pending = this.body.inert = false;
        if (this.refreshQueued && this.dialog.open) {
          this.refreshQueued = false;
          this.request("get", {}, true);
        }
      }
    }
  }

  reload() {
    if (!this.dirty || window.confirm(this.t("comfortDiscard"))) this.request("get");
  }

  feedback(message = "", error = false) {
    this.status.textContent = message || (this.dirty ? this.t("pending") : "");
    this.status.classList.toggle("error", error);
    if (this.saveButton) {
      this.saveButton.disabled = !this.dirty || this.stale;
      this.saveButton.hidden = !this.dirty && this.tab === "comfortManual";
    }
    if (this.discardButton) this.discardButton.textContent = this.t(this.dirty ? "discard" : "comfortReload");
    this.updateStartButton();
  }

  updateStartButton() {
    if (!this.startButton) return;
    const saved = byId(this.state.config.zones[this.zone].presets, this.presetId);
    const active = this.state.zones[this.zone].active?.preset === this.presetId;
    const draft = byId(this.draft.zones[this.zone].presets, this.presetId);
    const changed = !draft || !validComfortBand(draft) || !sameData(saved, draft);
    this.startButton.disabled = this.stale || changed || active;
    this.startButton.textContent = this.t(active ? "active" : changed ? "comfortSaveFirst" : "comfortStart");
  }

  changed() {
    this.feedback(this.stale ? this.t("revision") : "", this.stale);
  }

  select(key, value, options, changed) {
    return this.panel.select(this.t(key), value, options, changed);
  }

  field(key, value, change, attrs = {}) {
    return this.panel.input(this.t(key), value, raw => {
      change(raw);
      this.changed();
    }, attrs);
  }

  number(key, item, name, min, max, step = "any") {
    return this.field(key, Number.isFinite(item[name]) ? item[name] : "", raw => {
      item[name] = numeric(raw);
    }, {type: "number", min, max, step});
  }

  render() {
    const zones = Object.entries(this.state.zones);
    this.saveButton = this.startButton = this.switchLabel = null;
    this.discardButton = this.panel.action("comfortReload", () => this.reload());
    this.actions.replaceChildren(this.discardButton);
    this.body.replaceChildren();
    if (!zones.length) {
      this.body.append(this.panel.hint("comfortNoZones"));
      return;
    }
    if (!Object.hasOwn(this.state.zones, this.zone)) this.zone = zones[0][0];
    const current = this.state.zones[this.zone];
    const zone = this.select("zone", this.zone, zones.map(([id, value]) => [id, value.name]), id => {
      this.zone = id;
      this.pointId = this.presetId = null;
      this.render();
    });
    this.active = node("div", {"aria-live": "polite"});
    const tabs = node("nav", {"aria-label": this.t("comfort")});
    for (const key of ["comfortWeek", "comfortPresets", "comfortManual"]) {
      const button = this.panel.action(key, () => {
        this.tab = key;
        this.render();
        this.body.querySelector("[aria-current]")?.focus({preventScroll: true});
      }, key === this.tab ? {"aria-current": "page"} : {});
      tabs.append(button);
    }
    this.body.append(node("div", {class: "comfort-row comfort-now"}, zone, this.active),
      node("p", {class: "comfort-note"}, this.t(this.panel.live.mode === "pilot" ? "pilotComfort" : "comfortPreview"), " · ", this.state.timezone),
      this.panel.hint(current.has_response === false ? "comfortUntrained" : "comfortHourly"), tabs);
    const schedule = this.draft.zones[this.zone];
    if (this.tab === "comfortWeek") this.week(schedule.points);
    else if (!schedule.points.length || !this.state.config.zones[this.zone].points.length) {
      this.body.append(this.panel.hint("comfortBaseline"));
    } else if (this.tab === "comfortPresets") this.presets(schedule.presets);
    else this.override(current);
    this.refreshActive();
    this.saveButton = this.panel.action("comfortSave", () => this.save(), {class: "primary"});
    this.actions.append(this.saveButton);
    this.changed();
  }

  refreshActive() {
    const zone = this.state.zones[this.zone];
    if (!zone || !this.active) return;
    const {effective, active} = zone;
    const heading = node("strong", {}, active ? active.preset ? active.name : this.t("comfortManual") : this.t("program"));
    const band = effective ? this.panel.formatBand([effective.minimum_c, effective.nominal_c, effective.maximum_c]) : "—";
    this.active.replaceChildren(heading, node("p", {class: "comfort-note"}, this.t("comfortNow"), " · ", band));
    if (active) {
      const end = this.panel.isoInZone(active.end, this.state.timezone).slice(0, 16).replace("T", " ");
      this.active.append(node("div", {class: "comfort-row comfort-now"}, node("span", {class: "comfort-note"},
        active.source === "signal" ? this.t("comfortSwitch") + " · " : "", this.t("comfortEnd"), " ", end),
        this.panel.action("comfortReset", () => this.request("stop", {zone: this.zone}))));
    }
    if (this.switchLabel) {
      const saved = byId(this.state.config.zones[this.zone].presets, this.presetId);
      this.switchLabel.textContent = zone.switches[this.presetId] || this.t(saved ? "comfortDeleted" : "comfortAfterSave");
      this.updateStartButton();
    }
  }

  band(item, updated = () => {}) {
    const fields = node("div", {class: "comfort-band"});
    const lower = this.field("comfortMin", "", raw => {
      item.minimum_offset_k = roundedTemperature(item.nominal_c - numeric(raw));
    }, {type: "number", min: 5, max: 35, step: "any"});
    const upper = this.field("comfortMax", "", raw => {
      // Number inputs also expose an empty value for incomplete text such as "1e".
      item.maximum_offset_k = upper.querySelector("input").validity.badInput ? NaN
        : raw === "" ? null : roundedTemperature(numeric(raw) - item.nominal_c);
    }, {type: "number", min: 5, max: 35, step: "any"});
    upper.querySelector("input").placeholder = "Optional";
    const updateLimits = () => {
      const [min, , max] = absoluteBand(item);
      lower.querySelector("input").value = Number.isFinite(min) ? roundedTemperature(min) : "";
      upper.querySelector("input").value = Number.isFinite(max) ? roundedTemperature(max) : "";
    };
    const nominal = this.field("comfortNominal", Number.isFinite(item.nominal_c) ? item.nominal_c : "", raw => {
      item.nominal_c = numeric(raw);
      updateLimits();
      updated();
    }, {type: "number", min: 5, max: 35, step: "any"});
    nominal.classList.add("nominal");
    fields.append(lower, nominal, upper);
    fields.addEventListener("input", () => this.updateWarnings?.());
    updateLimits();
    return fields;
  }

  dayButtons(title, selected, change) {
    return node("div", {class: "comfort-days", role: "group", "aria-label": this.t(title)},
      ...days.map(day => {
        const button = node("button", {type: "button", "aria-pressed": selected.includes(day)},
          weekdays[day - 1][this.panel.languageIndex]);
        button.onclick = () => {
          change(day);
          this.render();
          this.body.querySelectorAll(".comfort-days")[title === "comfortDay" ? 0 : 1]?.children[day - 1]?.focus();
        };
        return button;
      }));
  }

  scheduleWarnings(points) {
    const box = node("div", {class: "comfort-conflict", role: "status"});
    this.updateWarnings = () => {
      const week = points.flatMap(p => p.weekdays.map(day => ({
        at: (day - 1) * 1440 + minuteOfDay(p.local_time), day, p,
      }))).filter(x => Number.isFinite(x.at)).sort((a, b) => a.at - b.at);
      const notes = new Set();
      const temp = x => this.panel.formatNumber(x, " °C");
      week.forEach(({p, day}, i) => {
        const previous = week[(i + week.length - 1) % week.length];
        if (day !== this.day && previous.day !== this.day) return;
        const [low, nominal, high] = absoluteBand(p);
        const [, lastNominal, lastHigh] = absoluteBand(previous.p);
        if (![low, nominal, lastNominal].every(Number.isFinite) || low > nominal || (high !== null && high < nominal)) return;
        const when = weekdays[day-1][this.panel.languageIndex] + " " + p.local_time;
        if (Number.isFinite(high) && high < lastNominal) notes.add(when + " · " + temp(high) + " < " + temp(lastNominal) + ". " + this.t("comfortDrop"));
        if (Number.isFinite(lastHigh) && low > lastHigh) notes.add(when + " · " + temp(low) + " > " + temp(lastHigh) + ". " + this.t("comfortRise"));
      });
      box.textContent = notes.size ? [this.t("comfortConflict"), ...notes].join("\n") : "";
    };
    this.updateWarnings();
    return box;
  }

  week(points) {
    const localDate = this.panel.isoInZone(this.state.now, this.state.timezone).slice(0, 10);
    this.day ??= new Date(localDate).getUTCDay() || 7;
    const dayPoints = points.filter(p => p.weekdays.includes(this.day))
      .sort((a, b) => a.local_time.localeCompare(b.local_time));
    const point = byId(dayPoints, this.pointId) ?? dayPoints[0];
    this.pointId = point?.id;
    const add = this.icon("addPoint", "M4 12H20M12 4V20", () => {
      // Split the selected interval, or use the first free minute if it is full.
      const start = point?.local_time ? minuteOfDay(point.local_time) : 0;
      const next = dayPoints[dayPoints.indexOf(point) + 1];
      const end = next?.local_time ? minuteOfDay(next.local_time) : 1440;
      let minute = point ? Math.floor((start + end) / 2) : 420;
      const taken = new Set(dayPoints.map(p => p.local_time));
      while (taken.has(clockTime(minute))) minute = (minute + 1) % 1440;
      this.pointId = nextId(points, "point", "point");
      points.push({id: this.pointId, weekdays: [this.day], local_time: clockTime(minute),
        nominal_c: point?.nominal_c ?? 20, ...this.draft.defaults, grace_minutes: 0});
      this.render();
      this.body.querySelector("input[type=time]")?.focus();
    });
    add.disabled = dayPoints.length >= 1440;
    this.body.append(this.dayButtons("comfortDay", [this.day], day => {
      this.day = day;
      this.pointId = null;
    }));
    const timeline = node("div");
    const redraw = () => this.timeline(timeline, dayPoints, point, points);
    redraw();
    this.body.append(timeline);
    if (!point) {
      this.body.append(node("div", {class: "comfort-row"}, this.panel.hint(points.length ? "comfortCarry" : "comfortNoPoints"), add));
    } else {
      const optionLabel = p => `${p.local_time || "—"} · ${this.panel.formatNumber(p.nominal_c, " °C")}`;
      const choose = this.select("comfortPoint", point.id, dayPoints.map(p => [p.id, optionLabel(p)]), id => {
        this.pointId = id;
        this.render();
      });
      const remove = this.icon("removePoint", "M3 6H21M9 6V3H15V6M6 6L7 21H17L18 6M10 10V17M14 10V17", () => {
        points.splice(points.indexOf(point), 1);
        this.render();
      });
      remove.classList.add("danger");
      if (points.length === 1 && (this.state.zones[this.zone].requires_baseline ||
          this.draft.zones[this.zone].presets.length || this.state.zones[this.zone].active)) {
        remove.disabled = true;
        remove.title = this.t("comfortRequired");
      }
      const updateLabels = () => {
        dayPoints.forEach((p, index) => { choose.querySelector("select").options[index].textContent = optionLabel(p); });
        redraw();
        this.updateWarnings?.();
      };
      const time = this.field("comfortTime", point.local_time, raw => {
        point.local_time = raw;
        updateLabels();
      }, {type: "time"});
      this.timeInput = time.querySelector("input");
      const next = dayPoints[dayPoints.indexOf(point) + 1];
      const adjacent = next && sameData(next.weekdays, point.weekdays);
      const grace = this.number("comfortGrace", point, "grace_minutes", 0, 1380, 1);
      const times = node("div", {class: adjacent ? "comfort-grace" : "comfort-fields"}, time);
      if (adjacent) times.append(this.field("comfortNext", next.local_time, raw => {
        next.local_time = raw;
        updateLabels();
      }, {type: "time"}));
      times.append(grace);
      this.body.append(node("div", {class: "comfort-times"}, choose, add, remove),
        times,
        node("div", {}, node("div", {class: "comfort-days-title"}, this.t("comfortRepeat")),
          this.dayButtons("comfortRepeat", point.weekdays, day => {
            if (point.weekdays.includes(day) && point.weekdays.length === 1) return;
            point.weekdays = days.filter(n => n === day ? !point.weekdays.includes(n) : point.weekdays.includes(n));
            if (!point.weekdays.includes(this.day)) this.day = point.weekdays[0];
          })), this.band(point, updateLabels), this.scheduleWarnings(points), this.panel.hint("comfortBandHint"));
    }
    const defaults = this.draft.defaults;
    const settings = node("details", {}, node("summary", {}, this.t("comfortDefaults")),
      node("div", {class: "comfort-fields"}, this.number("minOffset", defaults, "minimum_offset_k", 0, 30),
        this.number("maxOffset", defaults, "maximum_offset_k", 0, 30)), this.panel.hint("comfortDefaultsHint"));
    settings.open = Boolean(this.showDefaults);
    settings.ontoggle = () => { if (settings.isConnected) this.showDefaults = settings.open; };
    this.body.append(settings);
  }

  timeline(container, today, selected, points) {
    const track = node("div", {class: "comfort-track"});
    const segments = node("div");
    const ordered = today.filter(p => p.local_time).sort((a, b) => a.local_time.localeCompare(b.local_time));
    const boundaries = ordered.map(p => minuteOfDay(p.local_time));
    let previous;
    for (let back = 1; !previous && back <= 7; back++) {
      const day = (this.day - back + 6) % 7 + 1;
      const point = points.filter(p => p.local_time && p.weekdays.includes(day))
        .sort((a, b) => b.local_time.localeCompare(a.local_time))[0];
      if (point) previous = {day, point};
    }
    const percent = n => `${100 * n / 1440}%`;
    const paint = () => {
      segments.replaceChildren();
      for (let i = -1; i < ordered.length; i++) {
        const point = i < 0 ? previous?.point : ordered[i];
        const from = boundaries[i] ?? 0;
        const to = boundaries[i + 1] ?? 1440;
        if (to <= from) continue;
        const label = point ? this.panel.formatNumber(point.nominal_c, " °C") : "—";
        const title = `${clockTime(from)} – ${clockTime(to)} · ${label}`;
        const segment = node("button", {type: "button", class: "segment", title, "aria-label": title,
          "aria-pressed": Boolean(point && point === selected && i >= 0)}, node("span", {class: "long"}, label),
          node("span", {class: "short"}, label.replace(" °C", "°")));
        segment.style.left = percent(from);
        segment.style.width = percent(to - from);
        segment.disabled = !point;
        segment.onclick = () => {
          if (i < 0) this.day = previous.day;
          this.pointId = point.id;
          this.render();
        };
        segments.append(segment);
      }
    };
    track.append(segments);
    paint();
    ordered.forEach((point, index) => {
      const min = index ? boundaries[index - 1] + 1 : 0;
      const max = (boundaries[index + 1] ?? 1440) - 1;
      const handle = this.icon("comfortMove", "M9 7L4 12L9 17M15 7L20 12L15 17", null);
      handle.className = "handle";
      handle.setAttribute("role", "slider");
      handle.setAttribute("aria-valuemin", min);
      handle.setAttribute("aria-valuemax", max);
      const position = () => {
        handle.style.left = percent(boundaries[index]);
        handle.setAttribute("aria-valuenow", boundaries[index]);
        handle.setAttribute("aria-valuetext", clockTime(boundaries[index]));
      };
      const commit = () => {
        point.local_time = clockTime(boundaries[index]);
        this.pointId = point.id;
        this.render();
        this.body.querySelectorAll(".handle")[index]?.focus({preventScroll: true});
      };
      position();
      handle.onpointerdown = event => {
        if (!event.isPrimary || event.button !== 0) return;
        handle.setPointerCapture(event.pointerId);
      };
      handle.onpointermove = event => {
        if (!handle.hasPointerCapture(event.pointerId)) return;
        const rect = track.getBoundingClientRect();
        const minute = Math.round((event.clientX - rect.left) / rect.width * 288) * 5;
        boundaries[index] = Math.max(min, Math.min(max, minute));
        if (point === selected) this.timeInput.value = clockTime(boundaries[index]);
        position();
        paint();
      };
      handle.onpointerup = event => {
        if (handle.hasPointerCapture(event.pointerId)) commit();
      };
      handle.onpointercancel = () => this.render();
      handle.onkeydown = event => {
        const value = boundaries[index], step = event.shiftKey ? 1 : 5;
        const next = {ArrowRight: value + step, ArrowUp: value + step, ArrowLeft: value - step,
          ArrowDown: value - step, Home: min, End: max}[event.key];
        if (!Number.isFinite(next)) return;
        event.preventDefault();
        boundaries[index] = Math.max(min, Math.min(max, next));
        commit();
      };
      track.append(handle);
    });
    container.replaceChildren(track, node("div", {class: "comfort-row scale", "aria-hidden": "true"},
      ...[0, 6, 12, 18, 24].map(hour => node("span", {}, clockTime(hour * 60)))));
  }

  presets(presets) {
    const preset = byId(presets, this.presetId) ?? presets[0];
    const add = this.panel.action("comfortAdd", () => {
      // Never reuse a deleted preset's switch identity, even after a reload.
      this.presetId = "preset_" + Array.from(crypto.getRandomValues(new Uint8Array(12)),
        n => n.toString(16).padStart(2, "0")).join("");
      presets.push({id: this.presetId, name: "", mode: "absolute", nominal_c: 20,
        minimum_offset_k: 1, maximum_offset_k: 2, delta_k: 1, duration_minutes: 120, end_time: null});
      this.render();
      this.body.querySelector('input[type="text"]').focus();
    }, {"aria-label": this.t("addProgram")});
    if (!preset) {
      this.body.append(node("div", {class: "comfort-row"}, this.panel.hint("comfortPresetEmpty"), add));
      return;
    }
    this.presetId = preset.id;
    const select = this.select("comfortPresets", preset.id, presets.map(p => [p.id, p.name || this.t("newProgram")]), id => {
      this.presetId = id;
      this.render();
    });
    const remove = this.icon("deleteProgram", "M3 6H21M9 6V3H15V6M6 6L7 21H17L18 6M10 10V17M14 10V17", () => {
      presets.splice(presets.indexOf(preset), 1);
      this.render();
    });
    remove.classList.add("danger");
    const mode = this.select("comfortMode", preset.mode,
      [["absolute", this.t("comfortAbsolute")], ["delta", this.t("comfortDelta")]], value => {
        preset.mode = value;
        if (value === "absolute" && !(Math.abs(preset.delta_k) <= 30)) preset.delta_k = 0;
        if (value === "delta" && !validComfortBand(preset)) {
          Object.assign(preset, {nominal_c: 20, minimum_offset_k: 1, maximum_offset_k: 2});
        }
        this.render();
      });
    const duration = preset.duration_minutes !== null;
    const length = this.select("comfortLength", duration ? "duration" : "clock",
      [["duration", this.t("comfortDuration")], ["clock", this.t("comfortClock")]], value => {
        preset.duration_minutes = value === "duration" ? 120 : null;
        preset.end_time = value === "clock" ? "23:00" : null;
        this.render();
      });
    this.body.append(node("div", {class: "comfort-times"}, select, add, remove),
      node("div", {class: "comfort-fields"}, this.field("programName", preset.name, raw => {
        preset.name = raw;
        select.querySelector("select").selectedOptions[0].textContent = raw || this.t("newProgram");
      }, {type: "text", maxlength: 64, placeholder: this.t("party")}), mode),
      preset.mode === "absolute" ? this.band(preset) : this.number("comfortDeltaK", preset, "delta_k", -30, 30),
      node("div", {class: "comfort-fields"}, length, duration
        ? this.number("comfortMinutes", preset, "duration_minutes", 1, 10080, 1)
        : this.field("comfortClock", preset.end_time, raw => { preset.end_time = raw; }, {type: "time"})));
    this.switchLabel = node("p", {class: "comfort-switch"});
    this.startButton = this.panel.action("comfortStart", () => this.request("start", {zone: this.zone, preset: preset.id}));
    this.body.append(node("div", {}, node("p", {class: "comfort-note"}, this.t("comfortSwitch")),
      this.switchLabel,
      this.panel.hint("comfortSwitchHint")), this.panel.hint("comfortRunning"), this.startButton);
  }

  // Resolve the wall clock in the HA zone, independently of the browser. At a DST
  // transition a missing or twice occurring time must not silently pick an instant.
  resolveEnd(local) {
    const wall = Date.parse(local + ":00Z");
    if (!Number.isFinite(wall)) return null;
    const iso = time => this.panel.isoInZone(time, this.state.timezone);
    const offsets = new Set([-86400000, 0, 86400000].map(diff => iso(wall + diff).slice(-6)));
    const matches = [...offsets].map(offset => local + ":00" + offset).filter(time => iso(time) === time);
    return matches.length === 1 && Date.parse(matches[0]) > Date.parse(this.state.now) ? matches[0] : null;
  }

  override(current) {
    if (!this.manual.has(this.zone)) {
      const band = current.effective;
      const end = this.panel.isoInZone(Date.parse(this.state.now) + 3600000, this.state.timezone).slice(0, 16);
      this.manual.set(this.zone, {end, nominal_c: band?.nominal_c ?? 20,
        minimum_offset_k: band ? roundedTemperature(band.nominal_c - band.minimum_c) : 1,
        maximum_offset_k: !band ? 2 : band.maximum_c === null ? null : roundedTemperature(band.maximum_c - band.nominal_c)});
    }
    const change = this.manual.get(this.zone);
    this.body.append(this.band(change), this.panel.hint("comfortBandHint"),
      this.field("comfortManualEnd", change.end, raw => { change.end = raw; }, {type: "datetime-local"}),
      this.panel.hint("comfortRunning"), this.panel.action("comfortOverride", () => {
        const end = this.resolveEnd(change.end);
        if (!end) return this.feedback(this.t("comfortEndError"), true);
        if (!validComfortBand(change)) return this.feedback(this.t("comfortBandError"), true);
        this.request("override", {zone: this.zone, ...change, end});
      }, {class: "primary"}));
  }

  save() {
    const {defaults, zones} = this.draft;
    const error = key => this.feedback(this.t(key), true);
    if (![defaults.minimum_offset_k, defaults.maximum_offset_k].every(n => n >= 0 && n <= 30)) {
      return error("comfortOffsetsError");
    }
    for (const [id, {points, presets}] of Object.entries(zones)) {
      if (!points.length && (presets.length || this.state.zones[id].requires_baseline || this.state.zones[id].active)) {
        return error("comfortRequired");
      }
      const invalid = (key, item) => {
        this.zone = id;
        this.tab = points.includes(item) ? "comfortWeek" : "comfortPresets";
        this.pointId = this.presetId = item.id;
        this.day = item.weekdays?.[0] ?? this.day;
        this.render();
        error(key);
      };
      const slots = new Set();
      for (const point of points) {
        if (!point.local_time || !point.weekdays.length) return invalid("invalidPoint", point);
        if (!validComfortBand(point)) return invalid("comfortBandError", point);
        const grace = point.grace_minutes;
        if (!(Number.isInteger(grace) && grace >= 0 && grace <= 1380)) return invalid("comfortGraceError", point);
        for (const day of point.weekdays) {
          const key = day + point.local_time;
          if (slots.has(key)) return invalid("overlap", point);
          slots.add(key);
        }
      }
      for (const preset of presets) {
        if (!trim(preset.name)) return invalid("invalidName", preset);
        if (!validComfortBand(preset)) return invalid("comfortBandError", preset);
        if (!(Math.abs(preset.delta_k) <= 30) || preset.mode === "delta" &&
            points.some(point => !validComfortBand(point, preset.delta_k))) return invalid("comfortDeltaError", preset);
        const minutes = preset.duration_minutes;
        if (!preset.end_time && !(Number.isInteger(minutes) && minutes > 0 && minutes <= 10080)) {
          return invalid("comfortLengthError", preset);
        }
      }
    }
    this.request("save", this.draft);
  }
}


if (!customElements.get("thermotwin-panel")) customElements.define("thermotwin-panel", ThermoTwinPanel);
