const strings = {
  title: ["Raumtemperatur-Prognose", "Room temperature forecast"],
  zonePicker: ["Zone auswählen", "Select zone"],
  hour: ["Zielstunde ab", "Target hour starts"],
  one: ["Prognose 1 h", "1 h forecast"],
  three: ["Prognose 3 h", "3 h forecast"],
  six: ["Prognose 6 h", "6 h forecast"],
  twelve: ["Prognose 12 h", "12 h forecast"],
  twentyFour: ["Prognose 24 h", "24 h forecast"],
  actual: ["Gemessen", "Measured"],
  predicted: ["Prognose", "Forecast"],
  indoor: ["Raumtemperatur", "Room temperature"],
  co2: ["CO₂", "CO₂"],
  mode: ["Raumzustand", "Room state"],
  outdoor: ["Außentemperaturquelle", "Outdoor temperature source"],
  provisional: ["Vorläufig", "Provisional"],
  starter: ["Schnellstart · Vorläufige Schätzung aus Temperatur und Heizanforderung.",
    "Quick start · Provisional estimate from temperature and heating requests."],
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
  indoor_primary: ["Hauptfühler", "Primary sensor"],
  indoor_backup: ["Ersatzfühler aktiv", "Backup sensor active"],
  indoor_missing: ["Kein aktueller Raumtemperaturwert", "No current room temperature"],
  indoor_backup_history: ["Verlauf enthält Werte vom Ersatzfühler", "History includes backup sensor readings"],
  indoor_uncertain: ["Raumtemperatur unsicher", "Room temperature uncertain"],
  indoorCandidate: ["Nur Vergleich · geschätzter Hauptwert", "Comparison only · estimated primary"],
  indoorResponse: ["Messmodell", "Sensor model"],
  indoorValidated: ["Interne Prüfung bestanden · nur Vergleich", "Internal check passed · comparison only"],
  indoorStatic: ["Dynamik nicht bestätigt", "Response unconfirmed"],
  indoorFit: ["Prüffehler statisch / dynamisch", "Validation error static / dynamic"],
  indoorTau: ["Zeitkonstanten Haupt / Ersatz / Wand", "Time constants primary / backup / wall"],
  indoorCorrection: ["Dynamischer Anteil", "Dynamic component"],
  indoorOffset: ["Versatz (Hauptfühler minus Ersatzfühler)", "Offset (primary minus backup)"],
  indoorPairs: ["Messpaare", "Reading pairs"],
  indoorDisagreement: ["Abweichung", "Disagreement"],
  indoorUncalibrated: ["Ersatzfühler noch nicht abgeglichen", "Backup sensor not yet calibrated"],
  recorder_raw: ["Messverlauf aus dem Recorder", "Measurement history from Recorder"],
  storage: ["Messsignale", "Measurement signals"],
  journal: ["ThermoTwin-Journal", "ThermoTwin journal"],
  historyLoading: ["Recorder-Verlauf wird geladen.", "Loading Recorder history."],
  historyTimeout: ["Recorder-Abfrage dauert länger. Der Verlauf fehlt in dieser Berechnung.", "Recorder query is taking longer. This calculation lacks its history."],
  historyMissing: ["Recorder-Verlauf derzeit nicht abrufbar.", "Recorder history is currently unavailable."],
  storageHint: [
    "Bei Signalen mit bestätigtem Recorder-Verlauf hält ThermoTwin neue Live-Meldungen nur vorübergehend im Arbeitsspeicher. Für die übrigen Signale führt es das Journal weiter. Die Zählung umfasst aktive Messsignale ohne Wettervorhersagen.",
    "For signals with verified Recorder history, ThermoTwin buffers new live readings in memory. It keeps logging the remaining signals in its journal. Counts include active measurement signals and exclude weather forecasts.",
  ],
  recorder_held: ["Schätzung mit fortgeschriebener Recorder-Temperatur", "Estimate using a held Recorder temperature"],
  lastReading: ["Letzte Messung", "Last reading"],
  recorder_mean: ["Schätzung mit Recorder-Stundenmitteln", "Estimate using Recorder hourly means"],
  reduced: ["Vereinfachte Prognose · Temperatur konstant angenommen", "Reduced forecast · temperature held constant"],
  shadowDiagnostics: ["SHADOW · Gründe für die Planungssperre", "SHADOW · Planning restrictions"],
  reason_missing_binding: ["Signal nicht zugeordnet", "Signal not mapped"],
  reason_missing_recorder_raw: ["Keine Recorder-Rohwerte", "No raw Recorder readings"],
  reason_history_gap: ["Verlauf unterbrochen", "History interrupted"],
  reason_blocked_quality: ["Messwert nicht verwertbar", "Reading unusable"],
  reason_invalid_unit: ["Einheit nicht verwertbar", "Unsupported unit"],
  reason_missing_frame: ["Stundenwerte unvollständig", "Incomplete hourly inputs"],
  reason_window_open: ["Fenster geöffnet", "Window open"],
  reason_heating_active: ["Heizanforderung aktiv", "Heating demand active"],
  reason_foreign_valve: ["Weiteres Ventil nicht sicher geschlossen", "Other valve not confirmed closed"],
  reason_reconstruction_blocked: ["Lücke nicht schätzbar", "Gap cannot be estimated"],
  reason_planner_blocked: ["Planungsvoraussetzung fehlt", "Planning prerequisite missing"],
  estimatedGaps: ["SHADOW · Geschätzte Signallücken", "SHADOW · Estimated signal gaps"],
  uncertainGaps: ["davon mit erhöhter Unsicherheit", "with higher uncertainty"],
  longestGap: ["längste Lücke", "longest gap"],
  estimateOnly: ["Nur für die Planung. Die Messdaten bleiben unverändert.",
    "For planning only. Measurements remain unchanged."],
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
  curveTitle: ["Temperaturverlauf", "Temperature over time"],
  curveMeasured: ["Messverlauf", "Measured history"],
  curveMeasuredPoint: ["Messwert zum Zeitpunkt", "Measurement at this time"],
  curveArchive: ["Archivprognosen", "Archived forecasts"],
  curveArchiveAge: ["Archivprognosen · Je älter die Ausgabe, desto blauer", "Archived forecasts · Older issues are bluer"],
  curveForecast: ["Aktuelle Schätzung", "Current estimate"],
  curveForecastPoint: ["Geschätzte Temperatur zum Zeitpunkt", "Estimated temperature at this time"],
  curveClosed: ["Fenster bleibt zu", "Window stays closed"],
  curveCloseNow: ["Bei sofortigem Schließen", "If closed now"],
  curveWithAiring: ["Mit Lüftung", "With airing"],
  curveKeepOpen: ["Bei weiterem Lüften", "If airing continues"],
  curveNoAiring: ["Keine Temperaturkurve für das Lüftungsszenario verfügbar.", "No temperature curve available for the airing scenario."],
  curveAirDetails: ["Lüftungsszenario", "Airing scenario"],
  curveAirOne: ["Öffnung in der nächsten Stunde", "Opening in the next hour"],
  curveAirThree: ["Öffnung in den nächsten 3 h", "Opening in the next 3 h"],
  curveAirStart: ["Geschätzter Beginn", "Estimated start"],
  curveAirEarly: ["Geschätzter Beginn frühestens", "Estimated start range begins"],
  curveAirLate: ["Geschätzter Beginn spätestens", "Estimated start range ends"],
  curveAirRemaining: ["Geschätzte Restdauer", "Estimated time remaining"],
  curveAirZones: ["Beteiligte Zonen", "Zones involved"],
  curveAirLags: ["Öffnungsversatz zu dieser Zone", "Opening time relative to this zone"],
  curveAirRecovery: ["Erholung um 90 % nach dem Schließen", "Time to recover 90% of the drop after closing"],
  curveDraft: ["Gelernte Abkühlung", "Learned cooling"],
  curveDraft_duration: ["Öffnungsdauer", "Opening duration"],
  curveDraft_draft: ["Dauer und gemeinsame Öffnungen", "Duration and concurrent openings"],
  curveDraft_draft_wind: ["Dauer, gemeinsame Öffnungen und Wind", "Duration, concurrent openings and wind"],
  curveWind: ["Wind bei Ausgabe", "Wind at issue"],
  curvePanes: ["Offene Kontakte in dieser Zone", "Open contacts in this zone"],
  curveModes: ["Erholung · schnelle und langsame Halbwertszeit", "Recovery · fast and slow half-lives"],
  curvePairs: ["Vergleichbare Öffnungen mit gemessener Abkühlung", "Comparable openings with measured cooling"],
  curveSupplement: ["Fehlende Kennwerte wurden aus späteren abgeschlossenen Lüftungen ergänzt.", "Missing parameters use later completed airing events."],
  curveProfileDrop: ["Die Abkühlung ist aus dem Temperaturabfall im Zonenprofil geschätzt.", "Cooling is estimated from the temperature drop in the zone profile."],
  curveNoOutdoor: ["Aktuelle Außentemperatur fehlt.", "Current outdoor temperature unavailable."],
  curveNoRate: ["Keine belastbare Abkühlrate oder Profilangabe.", "No usable cooling rate or profile estimate."],
  curveAirAssumed: ["Die Erholungsdauer beruht auf einer Modellannahme.", "Recovery time is based on a model assumption."],
  curveAirLoss: ["Zusatzenergie ab jetzt", "Extra energy from now"],
  curveAirExpected: ["Erwartete Zusatzenergie für 3 h", "Expected extra energy over 3 h"],
  curveAirEvents: ["Beobachtete Lüftungen dieser Zone", "Observed airing events in this zone"],
  curveAirSource: ["Datengrundlage", "Data source"],
  curveAirWindows: ["Weitere Zeitfenster in den nächsten 24 h. Die Wahrscheinlichkeit gilt je Stunde, wenn das Fenster zu Stundenbeginn geschlossen ist.",
    "Other periods in the next 24 h. Each probability assumes the window is closed at the start of that hour."],
  curveMissingHistory: ["Keine Messwerte im angezeigten Zeitraum.", "No measurements in the displayed period."],
  curveMissingForecast: ["Keine aktuelle Verlaufsschätzung verfügbar.", "No current timeline estimate available."],
  curveBasis: ["Passive Modellschätzung. Mit SHADOW-Profil und bekannten Befehlen gilt die aktuelle Heizanforderung für weitere 60 Minuten, danach wirkt die Nachwärme. Die Kurve löst keine Schaltung aus.",
    "Passive model estimate. With a SHADOW profile and known commands, demand continues for 60 minutes, followed by residual heat. The curve does not switch equipment."],
  curvePhysicalBasis: ["Wärmebilanz bei konstanter Außen- und Vorlauftemperatur. Die aktuelle Heizanforderung gilt für weitere 60 Minuten, danach wirkt die Nachwärme. Die Kurve löst keine Schaltung aus.",
    "Heat balance with constant outdoor and supply temperatures. Current heating demand continues for 60 minutes, followed by residual heat. The curve does not switch equipment."],
  curveReducedBasis: ["Ersatzverfahren · Die Temperatur wird für bis zu 3 Stunden konstant fortgeschrieben. Die Kurve löst keine Schaltung aus.",
    "Fallback · The temperature is held constant for up to 3 hours. The curve does not switch equipment."],
  curveHourBasis: ["Archivpunkte zeigen den Mittelwert der Zielstunde. Bei Überlagerung verbindet eine Linie die versetzten Punkte mit der Stundenmitte. Messkurve und aktuelle Schätzung zeigen Werte zu einzelnen Zeitpunkten.",
    "Archive markers show the target hour’s average. Where markers overlap, a line connects the offset dots to the hour’s midpoint. Measurements and the current estimate show values at individual times."],
  curveHourForecast: ["Prognostiziertes Stundenmittel", "Forecast hourly average"],
  curveHourMeasured: ["Gemessenes Stundenmittel", "Measured hourly average"],
  curveCheck: ["Messabgleich", "Measurement check"],
  curveChecked: ["Abgeglichen", "Checked"],
  curveCheckMissing: ["Messwert für den Abgleich fehlt", "Measurement for comparison missing"],
  curveCheckPending: ["Messabgleich ausstehend", "Measurement check pending"],
  curveCurrentPending: ["Für diese Verlaufsschätzung liegt kein Messabgleich vor.", "No measurement check is available for this timeline estimate."],
  curveTime: ["Zeitpunkt auswählen", "Select time"],
  curveNear: ["Nächste 3 h", "Next 3 h"],
  curveDay: ["Nächste 24 h", "Next 24 h"],
  curveStart: ["Beginn der Schätzung", "Start of estimate"],
  curveRange: ["Prognosezeitraum", "Forecast range"],
  curveHeating: ["Heizanforderung", "Heating demand"],
  curveAiring: ["Lüftung", "Airing"],
  startup: ["Heizbeginn", "Heating start"],
  cooling: ["Nachwärme", "Residual heat"],
  previousHistory: ["Frühere Prognosen", "Earlier forecasts"],
  comparison: ["Vergleichswerte", "Reference forecasts"],
  shadow: ["Passiver Impulsvergleich", "Passive heat-pulse comparison"],
  shadowNote: ["Vorläufige Modellschätzung ohne Ansteuerung.", "Provisional model estimate. No equipment is controlled."],
  pilotNote: ["SHADOW ist eine Vorschau. Freigegebene PILOT-Impulse schalten reale Ausgänge.",
    "SHADOW is a preview. Authorized PILOT pulses operate physical outputs."],
  shadowMissing: ["Vergleich derzeit nicht verfügbar.", "Comparison currently unavailable."],
  shadowAnchor: ["Stundenmittel ab Modellstart", "Hourly averages from model start"],
  shadowBaseline: ["Basis ohne neuen eigenen Heizimpuls", "Baseline without a new heating pulse in this zone"],
  shadowGroup: ["Ventilgruppe", "Valve group"],
  shadowDays: ["Heiztage im Training", "Heating days in training"],
  shadowValues: ["Jedes Szenario öffnet im Modell nur diese Gruppe. Je Horizont steht die Mehrtemperatur zur Basis neben der geschätzten Raumtemperatur.",
    "Each scenario opens only this group in the model. Each horizon shows the temperature change from baseline alongside the estimated room temperature."],
  shadowPlan: ["Passiver SHADOW-Heizplan", "Passive SHADOW heating plan"],
  mpcTitle: ["SHADOW-Fahrplan", "SHADOW schedule"],
  mpcInfo: ["Nur eine Schätzung. Die Vorschau speichert nichts und schaltet keine Geräte. Das Maximum begrenzt die eigenen Heizkreise. Durchlaufende Leitungen anderer Zonen können zusätzlich wärmen.",
    "Estimates only. This preview saves nothing and does not control any equipment. The maximum limits this zone’s own circuits. Pipes serving other zones may add heat."],
  mpc_ok: ["Suche im Rechenbudget abgeschlossen", "Search completed within budget"],
  mpc_limited: ["Rechenbudget erreicht. Der Fahrplan ist vorläufig.", "Compute budget reached. The schedule is provisional."],
  mpc_infeasible: ["Kein zulässiger Fahrplan gefunden. Die Kurven zeigen den Vergleich ohne neue Heizimpulse.",
    "No feasible schedule found. The curves show a comparison without new heating pulses."],
  mpc_stale: ["Die Berechnung ist veraltet. Bitte auf aktuelle Daten warten.",
    "This calculation is out of date. Wait for fresh data."],
  mpcBlocked: ["Für diese Zone ist die Planung gesperrt.", "Planning is blocked for this zone."],
  mpcStart: ["Frühester Heizbeginn", "Earliest heating start"],
  mpcLatest: ["Spätester Heizbeginn", "Latest heating start"],
  storageTitle: ["Bodenwärme · Modellschätzung relativ zur Raumluft", "Floor heat · estimate relative to room air"],
  storageFloor: ["Bodentemperatur", "Floor temperature"],
  storageHeat: ["Wärme im Boden", "Stored floor heat"],
  storageMinutes: ["Hydraulisch belegt", "Hydraulic evidence"],
  storageUsed: ["Im Vergleich berücksichtigt", "Included in comparison"],
  storagePartial: ["Nur zur Beobachtung", "Observation only"],
  adviceTitle: ["Lüftungstipp", "Airing advice"],
  adviceHome: ["Wohnung", "Home"],
  advice_open: ["Jetzt lüften", "Open now"],
  advice_plan: ["Lüftung vormerken", "Plan to air"],
  advice_check: ["CO₂-Grenze erreicht – Fenster prüfen", "CO₂ limit reached – check windows"],
  advice_close: ["Jetzt schließen", "Close now"],
  advice_continue: ["Weiter lüften", "Keep airing"],
  advice_unknown: ["Daten fehlen", "Insufficient data"],
  advice_observe: ["Öffnung beobachten", "Monitor opening"],
  advice_wait: ["Noch abwarten", "Wait"],
  adviceLimit: ["Spätestens bei", "Air by"],
  adviceDuration: ["Übliche Dauer", "Typical duration"],
  adviceUntil: ["Übliche Restzeit", "Typical time left"],
  advicePeers: ["Gemeinsam mit", "Together with"],
  adviceEnd: ["Üblicher CO₂-Wert beim Schließen", "Typical CO₂ at closing"],
  adviceCost: ["Wärmeverlust je Öffnung · geschätzt", "Estimated heat loss per opening"],
  adviceHumidity: ["Relative Luftfeuchte", "Relative humidity"],
  adviceCount: ["Vergleichbare Öffnungen", "Comparable openings"],
  mpcTrial: ["Physikalischer Einzelvergleich · vorläufig, kein Schaltauftrag", "Physical comparison · provisional, no actuation"],
  mpcTrialStop: ["Vergleichsende des Impulses", "Alternative pulse end"],
  mpcTrialPeak: ["Höchster Wert im Nachlauf-Fenster", "Peak during follow-up"],
  mpcTrialWindow: ["Beobachtung bis", "Follow-up until"],
  mpcTrialRise: ["Temperaturänderung", "Temperature change"],
  mpcTrialLimit: ["Suche zeitlich begrenzt", "Search time limited"],
  mpcHybrid: ["Für Kreise mit unbekanntem Durchfluss gilt die bisherige Heizwirkung.", "Circuits with unknown flow retain the previous heat response."],
  mpcTrialOutside: ["Prüfziele verfehlt", "Validation targets missed"],
  mpcTrialSparse: ["Zu wenige unabhängige Prüfdaten", "Insufficient independent validation data"],
  mpcTrialExcess: ["Überschreitung im Modell", "Modelled excess"],
  mpcTrialSpread: ["Spreizung geschätzt", "Estimated temperature spread"],
  mpcOff: ["Beim Abschalten", "At switch-off"],
  mpcPeak: ["Temperaturspitze", "Peak temperature"],
  mpcNext: ["Erneuter Heizbedarf", "Next heating demand"],
  mpcDuration: ["Dauer", "Duration"],
  mpcHeat: ["Wärme", "Heat"],
  mpcAbout: ["ca.", "approx."],
  mpcUncertainty: ["Ab der vierten Stunde sind Beginn und Dauer besonders unsicher. Bei fehlender Messung beruht die Wärmeschätzung auf der Referenzspreizung.",
    "Start times and durations are less certain after three hours. Where readings are missing, heat estimates use the reference flow–return temperature difference."],
  mpcReference: ["Referenzspreizung", "Reference temperature difference"],
  mpcBand: ["Zielband", "Target range"],
  mpcBase: ["Ohne Heizung", "Without heating"],
  mpcAir: ["Mit Plan und Lüftung", "With plan and airing"],
  mpcPreview: ["Terminvorschau", "Event preview"],
  mpcEdit: ["Einzelnen Termin prüfen", "Try a one-off event"],
  mpcFrom: ["Beginn", "Start"],
  mpcUntil: ["Ende", "End"],
  mpcGrace: ["Nominalfrist ab Beginn (min)", "Time to reach nominal target (min)"],
  mpcRun: ["Vorschau berechnen", "Calculate preview"],
  mpcPending: ["Vorschau wird berechnet …", "Calculating preview …"],
  mpcReset: ["Zurück zum Wochenplan", "Back to weekly plan"],
  mpcClockError: ["Diese Ortszeit fehlt oder ist doppeldeutig. Bitte eine andere Uhrzeit wählen.",
    "This local time is skipped or occurs twice. Choose another time."],
  mpcRangeError: ["Beginn und Ende müssen in dieser Reihenfolge in den nächsten 48 Stunden liegen.",
    "Choose a start and a later end within the next 48 hours."],
  mpcTooWarm: ["Maximum voraussichtlich zu niedrig. Ohne weiteres Heizen", "Maximum likely too low. Without more heating"],
  mpcTooCold: ["Minimum im berechneten Plan verfehlt", "Minimum missed in this plan"],
  mpcPreheat: ["Vorheizen für das Morgenminimum", "Preheating for the morning minimum"],
  mpcBandError: ["Das Nominalziel muss zwischen Minimum und Maximum liegen.",
    "The nominal target must be between minimum and maximum."],
  mpcGraceError: ["Die Nominalfrist muss vor dem Terminende ablaufen.", "The nominal deadline must be before the event ends."],
  mpcReserve: ["Lüftungsreserve · nächste 3 Stunden", "Ventilation reserve · next 3 hours"],
  mpcExchange: ["Verlust bei Öffnung", "Loss if opened"],
  mpcExpected: ["Erwarteter Wärmeverlust", "Expected heat loss"],
  mpcNoOpening: ["Fenster bleibt zu", "Windows stay closed"],
  mpcCO2Time: ["CO₂-Richtwert 1.500 ppm", "CO₂ guide level 1,500 ppm"],
  mpcLearned: ["Lüftungsreaktion aus Recorder-Daten", "Airing response learned from Recorder"],
  mpcObserved: ["Vereinfachte Erholung ohne bekannte Speichermasse", "Simplified recovery with unknown thermal mass"],
  mpcShift: ["Heizimpuls vorgezogen", "Heating pulse advanced"],
  mpcStorageNote: ["Alternativen für dieselbe Lüftung. Der Wärmeverlust ist eine Schätzung, kein zusätzlicher Heizbefehl.",
    "Alternatives for the same airing. Heat loss is an estimate, not an extra heating command."],
  mpcOrdinary: ["Ohne kurzfristige Lüftung", "Without near-term airing"],
  mpcWithAir: ["Mit erwarteter Lüftung", "With expected airing"],
  mpcLimits: ["Abweichungen vom Zielband", "Deviations from targets"],
  mpcNominalError: ["Quadratische Nominalabweichung", "Squared nominal deviation"],
  mpcFailed: ["Keine Vorschau verfügbar. Bitte Eingaben prüfen und erneut versuchen.",
    "Preview unavailable. Check your entries and try again."],
  planNote: ["Vorläufige Modellschätzung ohne aktiven Heizbefehl.", "Provisional model estimate. No active heating command."],
  planBlocked: ["Heizplan derzeit gesperrt.", "Heating plan currently blocked."],
  planAnchor: ["Modellstart", "Model start"],
  planTimezone: ["Profilzeitzone", "Profile time zone"],
  planTimezoneFallback: [
    "Der Browser unterstützt die Profilzeitzone nicht. Alle Planzeiten werden in UTC angezeigt.",
    "The browser does not support the profile time zone. All plan times are shown in UTC.",
  ],
  planIntervals: ["Heizintervalle im Modell", "Modelled heating intervals"],
  planEmpty: ["Keine Heizintervalle im Modellplan.", "No heating intervals in the modelled plan."],
  planHours: ["24 Stunden im Modell", "24 modelled hours"],
  planBasis: [
    "Die Prognosen sind Stundenmittel bis zur angegebenen Endzeit. Das Zielband und die Fälligkeit des Nominalziels werden am Stundenende bewertet.",
    "Forecasts are hourly averages up to the displayed end time. The target band and whether the nominal target is due are evaluated at the end of the hour.",
  ],
  planLimits: [
    "Das Modell berücksichtigt höchstens eine Lüftung in den ersten 3 Stunden. Der Wärmenachlauf nach 24 Stunden ist ungeprüft.",
    "The model covers at most one opening in the first 3 hours. Residual heating after 24 hours is unverified.",
  ],
  planOpening: ["Bedingte CO₂-Öffnung", "Conditional CO₂-related opening"],
  planAirUnquantified: ["CO₂-bedingte Öffnung nicht quantifizierbar", "CO₂-related opening cannot be quantified"],
  planAirUnknown: ["Lüftungslage unbekannt, Öffnung nicht quantifiziert", "Airing status unknown, opening not quantified"],
  planBand: ["Zielband am Stundenende", "Target band at hour end"],
  planTimeline: ["Zeitgenaue Ziele", "Timed targets"],
  timelineMethod: ["Die Zeitgrenzen sind exakt. Die geschätzten Temperaturabstände zwischen Stundenwerten sind interpoliert.",
    "Boundaries use exact times. Temperature gaps between hourly values are interpolated."],
  weeklySource: ["Wochenplan", "Weekly plan"], manualSource: ["Manuell", "Manual"], signalSource: ["Programm", "Program"],
  planMinimum: ["Minimum", "Minimum"],
  planNominal: ["Nominalziel", "Nominal target"],
  planMaximum: ["Maximum", "Maximum"],
  planNominalDue: ["Nominalziel fällig", "Nominal target due"],
  planYes: ["Ja", "Yes"],
  planNo: ["Nein", "No"],
  planBaseline: ["Basis ohne neue Heizintervalle", "Baseline without new heating intervals"],
  planDry: ["Mit Plan ohne Lüftung", "With plan, no airing"],
  planVented: ["Mit Plan und bedingter CO₂-Öffnung", "With plan and conditional CO₂-related opening"],
  planConflicts: ["Konflikte mit dem Zielband", "Target band conflicts"],
  planConflictsBasis: [
    "Für Minimum und Nominalziel zählt das kühlere Planszenario. Für das Maximum zählt das wärmere Planszenario ohne Lüftung.",
    "The cooler plan scenario is checked against the minimum and nominal targets. The warmer plan scenario without airing is checked against the maximum.",
  ],
  planMinGap: ["Minimum unterschritten", "Below minimum"],
  planNominalGap: ["Fälliges Nominalziel verfehlt", "Below nominal target when due"],
  planMaxExcess: ["Maximum überschritten", "Above maximum"],
  jointPlan: ["Passiver SHADOW-Gesamtplan", "Passive joint SHADOW heating plan"],
  jointBlocked: [
    "Der Gesamtplan ist gesperrt. Er setzt verfügbare Einzelpläne für alle Zonen und eine seit Stundenbeginn durchgehend ruhende Pumpe voraus.",
    "The joint plan is blocked. It requires individual plans for every zone and a pump that has remained idle since the start of the hour.",
  ],
  jointPump: ["Gemeinsame Pumpenlaufzeit in 24 h", "Joint pump runtime over 24 h"],
  jointIndependent: ["Pumpenlaufzeit aus Vereinigung der unkoordinierten Einzelpläne", "Pump runtime from the union of uncoordinated individual plans"],
  jointStarts: ["Pumpenstarts", "Pump starts"],
  jointParallel: ["Laufzeit mit parallelen Ventilgruppen", "Runtime with parallel valve groups"],
  jointFlowBasis: [
    "Bei angenommenem Konstantdruck werden die geschätzten Durchflüsse der gleichzeitig geöffneten Gruppen addiert.",
    "Estimated flows of simultaneously open groups are added, assuming constant pressure.",
  ],
  jointGroupFlows: ["Referenzdurchfluss je Ventilgruppe", "Reference flow by valve group"],
  jointGroupFlowsBasis: [
    "Der Gruppenname steht für alle gemeinsam geschalteten Abgänge.",
    "The group name represents all outlets switched together.",
  ],
  jointPeakFlow: ["Geschätzter Spitzendurchfluss", "Estimated peak flow"],
  jointVolume: ["Geschätztes Wasservolumen", "Estimated water volume"],
  jointFlowLimit: ["Durchflussgrenze", "Flow limit"],
  jointGroupLimit: ["Höchstzahl paralleler Ventilgruppen", "Maximum simultaneous valve groups"],
  jointNoLimit: ["Keine Grenze gesetzt", "No limit set"],
  jointBlockedGroups: [
    "Wegen unbekannten Durchflusses bei gesetzter Durchflussgrenze ausgeschlossen",
    "Excluded because flow is unknown and a flow limit is set",
  ],
  jointFlow: ["Geschätzter Durchfluss", "Estimated flow"],
  jointZones: ["Ergebnis je Zone", "Results by zone"],
  jointMinutes: ["Heizdauer", "Heating duration"],
  jointMinGap: ["Aufsummiertes Defizit zum Minimum", "Cumulative shortfall below minimum"],
  jointNominalGap: ["Aufsummiertes Defizit zum fälligen Nominalziel", "Cumulative shortfall below nominal target when due"],
  jointTailPeak: ["Größte Mehrtemperatur durch Nachlauf", "Peak additional temperature from residual heat"],
  jointTailAt: ["Zeitpunkt der größten Mehrtemperatur", "Time of peak additional temperature"],
  jointTailExcess: ["Größte Überschreitung des Maximums inkl. Basis", "Largest excess above maximum including baseline"],
  jointTailBasis: [
    "Für Stunde 25 bis 48 bleibt die Basistemperatur auf dem Wert aus Stunde 24. Das Modell berücksichtigt in dieser Zeit keine weitere Heizung.",
    "For hours 25 to 48, the baseline temperature is held at its hour 24 value. The model assumes no further heating during that period.",
  ],
  jointIndividualNote: [
    "Dieser Einzelplan ist eine unabhängig berechnete Alternative zum Gesamtplan.",
    "This individual plan is an independently calculated alternative to the joint plan.",
  ],
  rollingPlan: ["Passive fortlaufende Neuplanung", "Passive rolling heating plan"],
  rollingBlocked: [
    "Die fortlaufende Neuplanung ist wegen Datenlücken derzeit gesperrt.",
    "The rolling heating plan is currently blocked because data is missing.",
  ],
  rollingCalculated: ["Zuletzt berechnet", "Last calculated"],
  rollingPump: ["Pumpenanforderung bei Berechnung", "Pump request at calculation"],
  rollingPumpRequested: ["Angefordert", "Requested"],
  rollingPumpNotRequested: ["Keine Anforderung", "No request"],
  rollingBlocks: ["Modellierte Pumpenlaufblöcke", "Modelled pump run blocks"],
  rollingBlocksNote: [
    "Der erste Laufblock kann eine bestehende Pumpenanforderung fortsetzen.",
    "The first run block may continue an existing pump request.",
  ],
  rollingNextStart: ["Beginn des nächsten vollständigen Viertelstundenblocks", "Start of the next full 15-minute block"],
  rollingWeather: ["Stunden mit archivierter Außentemperaturprognose", "Hours with archived outdoor temperature forecasts"],
  rollingWeatherGaps: ["Fehlende Wetter-Zielstunden ab Modellstart", "Missing weather target hours from model start"],
  rollingWeatherFallback: [
    "Für Stunden ohne archivierte Außentemperaturprognose schreibt das Modell den Außenwert der letzten vollen Stunde fort.",
    "For hours without an archived outdoor temperature forecast, the model carries forward the outdoor temperature from the last full hour.",
  ],
  rollingWeatherDelta: ["Einfluss der Außentemperaturprognose auf die Raumtemperatur in Stunde 24",
    "Effect of the outdoor temperature forecast on room temperature in hour 24"],
  rollingTailBasis: [
    "Nach Stunde 24 bleiben Außenannahme, Wetterbeitrag und unbeheizte Referenz auf dem Stand aus Stunde 24. Wärme aus bereits angeforderten und geplanten Heizintervallen wirkt bis Stunde 48 weiter.",
    "After hour 24, the outdoor temperature assumption, weather contribution and unheated reference are held at their hour 24 values. Heat from already requested and planned heating intervals continues to have an effect through hour 48.",
  ],
  rollingIndependent: ["Pumpenlaufzeit aus Vereinigung der unkoordinierten aktualisierten Alternativen",
    "Pump runtime from the union of uncoordinated updated alternatives"],
  rollingActiveGroups: ["Angeforderte Ventilgruppen bei Berechnung", "Valve groups requested at calculation"],
  rollingNextGroups: ["Modellierte Ventilgruppen im nächsten vollständigen Viertelstundenblock",
    "Modelled valve groups in the next full 15-minute block"],
  rollingNoGroups: ["Keine", "None"],
  rollingWindow: ["Fensterzustand", "Window state"],
  rollingWindowClosed: ["Geschlossen", "Closed"],
  rollingPaused: ["Neuplanung für diese Zone pausiert bei offenem Fenster.",
    "Replanning for this zone is paused while its window is open."],
  rollingSlab: ["Modellierte gespeicherte Bodenwärme", "Modelled heat stored in the floor"],
  returnFeedback: ["Rücklauf", "Return temperature"],
  return_active: ["Spreizung auswertbar", "Temperature difference available"],
  return_settling: ["Anlaufphase", "Warming up"],
  return_inactive: ["Keine gemeinsame Anforderung", "No joint pump and valve request"],
  return_unsupported: ["Für diese Gruppe nicht verfügbar", "Unavailable for this group"],
  return_uncertain: ["Unsichere Messlage", "Uncertain readings"],
  return_parallel: ["Mehrere Gruppen angefordert", "Multiple groups requested"],
  return_partial: ["Teillast", "Partial load"],
  return_missing_temperature: ["Rohrtemperatur fehlt", "Pipe temperature unavailable"],
  returnMinimum: ["Rücklaufminimum", "Minimum return temperature"],
  returnRise: ["Anstieg seit dem Minimum", "Rise since the minimum"],
  returnOffset: ["Minimum minus Raumtemperatur bei Start", "Minimum minus room temperature at start"],
  returnSpread: ["Letzte Spreizung", "Latest supply–return difference"],
  returnMinutes: ["Auswertbare Dauer", "Usable duration"],
  returnHeat: ["Geschätzter Wärmeeintrag", "Estimated heat input"],
  returnAdjustment: ["Abweichung zur 12-K-Referenz", "Difference from the 12 K reference"],
  returnPeriod: [
    "Dauer und Wärme umfassen nur auswertbare Abschnitte der letzten zwölf vollen Stunden und der laufenden Stunde.",
    "Duration and heat cover only usable periods in the last twelve complete hours and the current hour.",
  ],
  slabFeedback: ["Bodenwärme", "Floor heat"],
  slabEstimate: ["Vorläufige Schätzung aus dem Rücklaufminimum.", "Preliminary estimate from the minimum return temperature."],
  slabUnavailable: ["Schätzung nicht verfügbar", "Estimate unavailable"],
  slabStart: ["Beginn der Heizanforderung", "Start of heating request"],
  slabAge: ["Zeit seit Start", "Time since start"],
  slabEstimated: ["Geschätzte Restwärme bei Start", "Estimated heat remaining at start"],
  slabPrior: ["Bereits modellierte Vorwärme bei Start", "Heat already modelled at start"],
  slabResidual: ["Noch wirksame Differenz zur Vorwärme", "Remaining difference from modelled heat"],
  activity: ["Präsenzeinfluss (vorläufig)", "Occupancy effect (provisional)"],
  activityZone: ["Präsenz in der Zone (letzte 60 min)", "Zone activity (last 60 min)"],
  activityTotal: ["Präsenz in der Wohnung (letzte 60 min)", "Household activity (last 60 min)"],
  activityState: ["Anwesenheitsstatus der Wohnung", "Household occupancy state"],
  activityHome: ["Anwesend", "Home"],
  activityVisit: ["Besuch", "Visit"],
  activityAway: ["Abwesend", "Vacation"],
  activityUnclear: ["Unklar", "Unclear"],
  activityConflict: ["Meldungen widersprechen sich. Die Temperaturkurve bleibt unverändert.",
    "Conflicting readings. The temperature curve is unchanged."],
  activityMissing: ["Präsenzverlauf lückenhaft. Die Temperaturkurve bleibt unverändert.",
    "Incomplete detector history. The temperature curve is unchanged."],
  sharedOpen: ["Gemeinsames Lüften · Fenster offen", "Shared airing · window open"],
  sharedRecovery: ["Wiedererwärmung nach gemeinsamem Lüften", "Recovery after shared airing"],
  sharedZones: ["Beteiligte Zonen", "Participating zones"],
  sharedMinutes: ["Überschneidung mit anderen Zonen", "Overlap with other zones"],
  sharedClosed: ["Letztes Fenster der Zone geschlossen", "Last window in this zone closed"],
  sharedResidual: ["Unter der Temperatur vor dem Lüften", "Below the pre-airing temperature"],
  sharedDelta: ["Korrektur für Stunde 1 / 2", "Correction for hours 1 / 2"],
  sharedNoSample: ["Temperaturvergleich fehlt. Keine Korrektur.", "Temperature comparison missing. No correction."],
  sharedProbability: ["Kalibrierte Öffnungswahrscheinlichkeit dieser Zone", "Calibrated opening probability for this zone"],
  sharedPreview: ["Mögliches gemeinsames Lüften laut CO₂-Verlauf. Die Fensterkontakte entscheiden über die Heizpause.", "CO₂ trends suggest possible shared airing. Window contacts determine the heating pause."],
  sharedAway: ["Bei gemeldeter Abwesenheit und ruhigen Meldern wird keine Lüftungsreserve vorgezogen.", "With absence reported and little activity, no airing reserve is moved forward."],
  activityDelta: ["Korrektur für Stunde 1 / 3 / 6 / 12 / 24", "Correction for hour 1 / 3 / 6 / 12 / 24"],
  coldLearned: ["Kaltstartreferenz (vorläufig gelernt)", "Cold-start reference (learned, provisional)"],
  coldFixed: ["Kaltstartreferenz (fester Profilwert)", "Cold-start reference (fixed profile value)"],
  coldCount: ["Frühere nutzbare Starts", "Usable previous starts"],
  coldBridged: [
    "Davon mit kurzer Signallücke vor dem Start (beidseitig aus oder geschlossen)",
    "Starts with a short prior signal gap (off or closed on both sides)",
  ],
  coldLast: ["Startzeit der letzten Lernprobe", "Start time of last learning sample"],
  stablePlan: ["Passive stabilisierte Neuplanung", "Passive stabilised heating plan"],
  stableBlocked: [
    "Die stabilisierte Neuplanung ist derzeit gesperrt.",
    "The stabilised heating plan is currently blocked.",
  ],
  stableBasis: [
    "Das Modell nimmt für alle Ventile dasselbe Öffnungs- und Schließverhalten an. Mindestlaufzeit und Mindestpause gelten für die Pumpe und jede Ventilgruppe.",
    "The model assumes identical opening and closing behaviour for all valves. The minimum run and pause apply to the pump and each valve group.",
  ],
  stableComparison: [
    "Der Vergleich zur freien Neuplanung ist flüchtig. Er löst keine Schaltung aus.",
    "The comparison with the rolling plan without stabilisation is temporary. It triggers no switching.",
  ],
  stableFlowBasis: [
    "Durchfluss und Volumen sind reine Richtwerte aus den Befehlen bei angenommenem Konstantdruck, ohne Ventilhub. Die Wärme- und Grenzprüfung berücksichtigt auch schließende Ventile.",
    "Flow and volume are indicative values based on commands at assumed constant pressure, without valve travel. Heat and limit checks also account for closing valves.",
  ],
  stableBridge: [
    "Zwischenzeit bis zum nächsten vollständigen Viertelstundenblock",
    "Time until the next full 15-minute block",
  ],
  stableBridgeNote: [
    "Bis zum ersten Block gelten im Modell die beobachteten Befehle unverändert. Temperaturwirkung, Ventilhübe und Laufzeiten werden für diese Zwischenzeit modelliert. Planintervalle und Pumpenminuten zählen ab dem ersten Block.",
    "The model holds the observed commands steady until the first block and estimates heat, valve travel and runtimes in the meantime. Listed intervals and pump minutes start at the first block.",
  ],
  stableMinimumRun: ["Mindestlaufzeit", "Minimum run time"],
  stableMinimumPause: ["Mindestpause", "Minimum pause"],
  stableOpening: ["Angenommene Öffnungszeit", "Assumed opening time"],
  stableClosing: ["Angenommene Schließzeit", "Assumed closing time"],
  stableTolerance: [
    "Temperaturtoleranz für das Beibehalten des Vorschlags",
    "Temperature tolerance for keeping the proposal",
  ],
  stableRecoveryMinutes: ["Modellfrist nach letzter Fensterschließung", "Modelled period after the last window closure"],
  stableRecoveryBasis: [
    "Die Frist gilt im Modell für lüftungsbedingtes Unterschreiten der Mindesttemperatur.",
    "In the model, this period applies to shortfalls below the minimum temperature caused by airing.",
  ],
  stableManualVentilation: [
    "Beim manuellen Lüften dient der prognostizierte CO₂-Zeitpunkt für 1.500 ppm nur als Orientierung. Bei geschlossenem Fenster gibt er keine Heizpause vor. Die Erholungsfrist beginnt erst nach einer vom Fensterkontakt bestätigten Schließung.",
    "For manual airing, the predicted time at 1,500 ppm CO₂ is only a guide. It does not impose a heating pause while the window is closed. The recovery period starts only when a window contact confirms closure.",
  ],
  stableRecoveryStatus: ["Grundlage der Lüftungsfrist", "Basis for the airing recovery period"],
  stableRecoveryOpen: ["Neue Bewertung nach Fensterschließung", "Reassess after the window closes"],
  stableRecoveryUnknown: ["Keine Frist bestimmbar", "Recovery period cannot be determined"],
  stableRecoveryObserved: ["Bestätigte Fensterschließung", "Confirmed window closure"],
  stableRecoveryExpected: ["Angenommene Fensterschließung", "Assumed window closure"],
  stableRecoveryDeadline: ["Ende der modellierten Lüftungsfrist", "Modelled airing recovery deadline"],
  stableRecoveryGap: [
    "Geschätztes Defizit zum Minimum am Fristende",
    "Estimated shortfall below the minimum at the deadline",
  ],
  stableRecoveryAllowed: [
    "Geschätztes im Modell toleriertes Lüftungsdefizit",
    "Estimated airing-related shortfall allowed by the model",
  ],
  stablePreviousGroups: [
    "Zuvor für denselben Viertelstundenblock vorgeschlagene Ventilgruppen",
    "Valve groups previously proposed for the same 15-minute block",
  ],
  stableRevised: ["Vorschlag für denselben Block geändert", "Proposal changed for the same block"],
  stableNoPrevious: [
    "Für denselben Viertelstundenblock liegt kein früherer Vorschlag zum Vergleich vor.",
    "No earlier proposal is available for comparison for the same 15-minute block.",
  ],
  stableHour: ["Vergleich der nächsten vier Viertelstunden", "Comparison for the next four 15-minute blocks"],
  stableHourNoPrevious: [
    "Für diese Stunde liegt kein passender Vorplan vor.",
    "No matching earlier plan is available for this hour.",
  ],
  stableHourCompared: ["Vergleichbare Viertelstunden", "Comparable 15-minute blocks"],
  stableHourPumpBefore: [
    "Geänderte Pumpenblöcke vor der Stundenstabilisierung",
    "Pump blocks changed before hourly stabilisation",
  ],
  stableHourPumpAfter: [
    "Geänderte Pumpenblöcke nach der Stundenstabilisierung",
    "Pump blocks changed after hourly stabilisation",
  ],
  stableHourGroupsAfter: [
    "Blöcke mit geänderten Ventilgruppen nach der Stundenstabilisierung",
    "Blocks with changed valve groups after hourly stabilisation",
  ],
  stableHourBasis: [
    "Die Änderungen beziehen sich jeweils auf denselben Vorplan. Die Pfeile zeigen je Block die Pumpenanforderung im Vorplan und im endgültigen Plan.",
    "All change counts use the same earlier plan. The arrows show the pump request in the earlier and final plans for each block.",
  ],
  stableHourSlotMissing: ["Kein Vorplan", "No earlier plan"],
  stableFloor: ["Bodenwärme vor der Lüftung", "Stored floor heat before airing"],
  stableFloorExpected: ["Fensteröffnung erwartet", "Window opening expected"],
  stableFloorManualExpected: ["Öffnung für die Wärmeschätzung angenommen", "Opening assumed for the heat estimate"],
  stableFloorInsufficient: ["Zu wenige Daten für die Abschätzung", "Insufficient data for an estimate"],
  stableFloorDue: ["Lüftung fällig", "Airing is due"],
  stableFloorManualDue: ["CO₂-Richtwert erreicht", "CO₂ guide level reached"],
  stableFloorOpen: ["Fenster bereits offen", "Window already open"],
  stableFloorNone: ["Keine Fensteröffnung erwartet", "No window opening expected"],
  stableFloorOpening: ["Erwartete Fensteröffnung", "Expected window opening"],
  stableFloorManualOpening: ["Angenommene Öffnung für die Wärmeschätzung", "Assumed opening for the heat estimate"],
  stableFloorDeadline: ["Frist nach erwarteter Schließung", "Deadline after expected closure"],
  stableFloorFinal: [
    "Defizit am Fristende mit allen geplanten Impulsen",
    "Shortfall at the deadline with all planned pulses",
  ],
  stableFloorStored: [
    "Modellierte gespeicherte Bodenwärme zum Stundenbeginn",
    "Modelled heat stored in the floor at the hour boundary",
  ],
  stableFloorEffect: [
    "Bereits eingerechneter Bodenbeitrag am Fristende",
    "Floor heat contribution already included at the deadline",
  ],
  stableFloorMinutes: [
    "Heizminuten vor Öffnung im endgültigen Plan",
    "Heating minutes before opening in the final plan",
  ],
  stableFloorBefore: [
    "Defizit zum Minimum am Fristende ohne diese Impulse",
    "Shortfall below the minimum at the deadline without these pulses",
  ],
  stableFloorAfter: [
    "Defizit zum Minimum am Fristende mit diesen Impulsen",
    "Shortfall below the minimum at the deadline with these pulses",
  ],
  stableFloorProbability: ["Kalibrierte Öffnungswahrscheinlichkeit", "Calibrated probability of opening"],
  stableFloorBasis: [
    "Die Schätzung am Fristende setzt voraus, dass das Fenster wie angenommen geöffnet und geschlossen wird. Sie bietet keine Garantie für die Mindesttemperatur.",
    "The estimate at the deadline assumes the window opens and closes as expected. It offers no guarantee that the minimum temperature will be met.",
  ],
  stableUnmetRun: [
    "Vorrangige Grenzen unterbrechen laufende Ventilanforderungen vor Ablauf der Mindestlaufzeit",
    "Higher-priority limits interrupt active valve requests before the minimum run time is met",
  ],
  stablePumpInterrupted: [
    "Vorrangige Grenzen unterbrechen die laufende Pumpenanforderung vor Ablauf der Mindestlaufzeit.",
    "Higher-priority limits interrupt the active pump request before the minimum run time is met.",
  ],
  stableValveStarts: ["Modellierte Laufblöcke der Ventilgruppen", "Modelled valve group run blocks"],
  stableValveBlocksNote: [
    "Ein Laufblock einer Ventilgruppe kann eine bestehende Anforderung fortsetzen.",
    "A valve group run block may continue an existing request.",
  ],
  stableReferencePump: ["Pumpenlaufzeit bei freier Neuplanung", "Pump runtime in rolling plan without stabilisation"],
  stableReferenceStarts: ["Pumpenlaufblöcke bei freier Neuplanung", "Pump run blocks in rolling plan without stabilisation"],
  stableReferenceValveStarts: [
    "Laufblöcke der Ventilgruppen bei freier Neuplanung",
    "Valve group run blocks in rolling plan without stabilisation",
  ],
  stableEffectiveMinutes: [
    "Modellierte effektive Öffnungszeit aller eigenen Ventile bei laufender Pumpe",
    "Modelled effective opening time across all valves in this zone while the pump is on",
  ],
  jointIdleAlternative: ["Separat berechnete Alternative für eine ruhende Pumpe.",
    "Separately calculated alternative for an idle pump."],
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
  unavailable: ["Prognosen sind nur für Administratoren im OBSERVE- oder PILOT-Modus verfügbar.",
    "Forecasts are available only to administrators in OBSERVE or PILOT mode."],
  loading: ["Messverlauf und Prognosen werden geladen …", "Loading measurement history and forecasts …"],
  loadError: ["Prognosen konnten nicht geladen werden.", "Forecasts could not be loaded."],
  profile: ["Lokales Modellprofil (JSON)", "Local model profile (JSON)"],
  save: ["Profil speichern", "Save profile"],
  programLoss: [
    "Beim Speichern können Wochenpläne, Sonderprogramme und laufende Änderungen für betroffene Zonen verloren gehen. Profil wirklich speichern?",
    "Saving may delete weekly schedules, special programs and active overrides for affected zones. Save this profile?",
  ],
  saved: ["Profil gespeichert.", "Profile saved."],
};

const temperatureHorizons = [[1, "one"], [3, "three"], [6, "six"], [12, "twelve"], [24, "twentyFour"]];
const horizonLabels = new Map(temperatureHorizons);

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
  .zone-picker:not([hidden]) { display:grid; gap:4px; max-width:24rem; margin-block:8px 14px; }
  .zone-picker select {
    font:inherit; color:inherit; min-width:0; width:100%; min-height:44px;
    background:var(--card-background-color, var(--primary-background-color, #fff));
    border:1px solid var(--divider-color, #b9c3cf); border-radius:8px; padding:6px 10px;
  }
  .zone-picker select:focus-visible { outline:2px solid var(--primary-color, #166485); outline-offset:2px; }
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
  .indoor-source { overflow-wrap:anywhere; }
  .time { margin:3px 0; overflow-wrap:anywhere; }
  .time time { color:var(--primary-text-color); }
  .note { margin:8px 0 0; }
  .prior { margin-top:10px; padding-top:7px; border-top:1px solid var(--divider-color, #b9c3cf); }
  .curve, .mpc {
    --curve-measured:var(--primary-color, #077982);
    --curve-future:var(--primary-text-color, #1d2732);
    --curve-scenario:#8040aa;
    --curve-new:#63776e;
    --curve-old:#003ee0;
    --curve-halo:var(--card-background-color, #fff);
    --curve-heating:var(--warning-color, #cc8125);
    --curve-airing:var(--info-color, #4188c6);
    --curve-grid:var(--divider-color, #bdc9d4);
    padding:clamp(10px, 2.5vw, 18px); margin-block:12px;
    border:1px solid var(--curve-grid); border-radius:12px;
  }
  :host([dark]) :is(.curve, .mpc) { --curve-new:#bac6bd; --curve-old:#509aff; --curve-scenario:#d8a6ff; --curve-halo:var(--card-background-color, #202020); }
  .mpc { overflow-wrap:anywhere; font-variant-numeric:tabular-nums; container-type:inline-size; }
  .mpc h3, .mpc p { margin:0; }
  .mpc header, .mpc-actions { display:flex; flex-wrap:wrap; align-items:center; gap:8px 12px; }
  .mpc header { justify-content:space-between; margin-block-end:6px; }
  .mpc .mpc-status { margin-top:6px; font-size:.875rem; color:inherit; }
  .mpc .mpc-warning { color:var(--error-color, #aa3d19); }
  .mpc .metrics { grid-template-columns:repeat(auto-fit, minmax(min(100%, 9rem), 1fr)); gap:12px; margin-block:16px; }
  .mpc summary { font-weight:600; padding-block:12px; }
  .mpc form { display:grid; gap:10px; }
  .mpc-fields { display:grid; gap:10px; grid-template-columns:repeat(auto-fit, minmax(min(100%, 10rem), 1fr)); }
  .mpc-dates { grid-template-columns:repeat(auto-fit, minmax(min(100%, 14rem), 1fr)); }
  .mpc label { display:flex; flex-direction:column; justify-content:space-between; gap:4px; font-size:.85rem; }
  .mpc input:not([type=range]) {
    width:100%; min-width:0; box-sizing:border-box; border:1px solid var(--curve-grid); border-radius:6px;
    background:var(--curve-halo); color:inherit; padding:6px; font:inherit; font-size:1rem;
  }
  :host([dark]) .mpc input { color-scheme:dark; }
  .mpc :is(button,input) { min-height:44px; }
  .mpc :is(button,input,summary):focus-visible { outline:2px solid var(--curve-measured); outline-offset:2px; }
  .mpc :is(button:enabled,summary):hover { text-decoration:underline; }
  .mpc-reset { background:transparent; color:inherit; border:1px solid var(--curve-grid); }
  .mpc-pulses { list-style:none; margin:0; padding:0; }
  .mpc-pulses li { padding-block:10px; border-top:1px solid var(--curve-grid); font-size:.875rem; }
  .mpc-pulses .metrics { margin:6px 0 0; grid-template-columns:repeat(2, minmax(0, 1fr)); }
  @container (min-width:36rem) {
    .mpc-pulses .metrics { grid-template-columns:1.5fr 1.5fr 1fr 1fr 1.2fr; }
  }
  .mpc-band { fill:var(--curve-measured); fill-opacity:.12; }
  .curve-key.mpc-band { height:10px; border:0; background:var(--curve-measured); opacity:.25; }
  .mpc .curve-dry-line, .mpc .curve-dry-dot { stroke:var(--curve-future); }
  .curve-key.mpc-dry { border-color:var(--curve-future); }
  .mpc .curve-future-line { stroke-width:1.5; }
  .mpc .curve-scenario-line { stroke-dasharray:3 4; }
  .mpc .scenario-line { border-top-style:dotted; }
  .mpc .curve-event-heating { opacity:.65; }
  .mpc .curve-selected { margin:0; }
  .mpc .curve-x-axis { height:2rem; }
  .mpc .curve-x-axis span { white-space:pre; text-align:center; }
  .mpc .curve-slider { grid-column:2; }
  .mpc .mpc-maximum { stroke-dasharray:6 3; }
  .mpc .curve-key.maximum { border-top:2px dashed var(--curve-measured); }
  .mpc .mpc-pulses { margin-top:10px; }
  .curve-heading, .curve-ranges, .curve-legend {
    display:flex; flex-wrap:wrap; align-items:center; gap:6px 12px;
  }
  .curve-heading { justify-content:space-between; }
  .curve-heading h4 { margin:0; }
  .curve-ranges { gap:3px; border:1px solid var(--curve-grid); border-radius:8px; padding:2px; }
  .curve-range-button {
    background:transparent; color:inherit; font-size:.8rem; min-height:36px; padding:4px 8px;
  }
  .curve-range-button[aria-pressed="true"] { background:var(--primary-color, #166485); color:var(--text-primary-color, #fff); }
  .curve-legend { padding:0; margin:9px 0 12px; list-style:none; font-size:.75rem; }
  .curve-legend li, .curve-toggle { display:flex; align-items:center; gap:6px; min-width:0; overflow-wrap:anywhere; }
  .curve-toggle {
    background:transparent; color:inherit; border:1px solid var(--curve-grid); min-height:40px;
    padding:5px 9px; text-align:start; font-weight:600;
  }
  .curve-toggle[aria-pressed=true] { border-color:currentColor; background:var(--secondary-background-color, transparent); }
  .curve-toggle[aria-pressed=false] .curve-key { visibility:hidden; }
  .curve-toggle[aria-pressed=false] { text-decoration:line-through; }
  .curve-toggle:focus-visible { outline:2px solid currentColor; outline-offset:2px; }
  .curve-key { flex:none; display:inline-block; width:17px; height:0; border-top:3px solid var(--curve-measured); }
  .curve-key.forecast-line { border-top:3px dashed var(--curve-future); }
  .curve-key.scenario-line { border-color:var(--curve-scenario); }
  .curve-air { margin-top:10px; padding:0 10px; border-inline-start:3px solid var(--curve-scenario); overflow-wrap:anywhere; }
  .curve-air summary { font-size:.85rem; font-weight:600; }
  .curve-air ul { list-style:none; margin:6px 0; padding:0; font-size:.8rem; }
  .curve-air li { display:flex; flex-wrap:wrap; justify-content:space-between; gap:4px 8px; padding-block:4px; }
  .curve-key.archived {
    flex:none; width:36px; height:8px; border:0; border-radius:4px;
    background:linear-gradient(to right, var(--curve-new), var(--curve-old));
  }
  .curve-key.heating, .curve-key.ventilating { width:12px; height:9px; border:0; background:var(--curve-heating); opacity:.55; }
  .curve-key.ventilating { background:var(--curve-airing); }
  .curve-stage { display:grid; grid-template-columns:max-content minmax(0, 1fr); gap:5px 7px; padding-block-start:5px; }
  .curve-y-axis, .curve-x-axis { position:relative; font-size:.69rem; color:var(--secondary-text-color, #536477); }
  .curve-y-axis span { position:absolute; inset-inline-end:0; transform:translateY(-50%); white-space:nowrap; }
  .curve-y-axis::before { content:"00.0 °C"; visibility:hidden; }
  .curve-x-axis { grid-column:2; height:1.35rem; direction:ltr; }
  .curve-x-axis span { position:absolute; transform:translateX(-50%); white-space:nowrap; }
  .curve-x-axis span:first-child { transform:none; }
  .curve-x-axis span:last-child { transform:translateX(-100%); }
  .curve-plot {
    position:relative; min-width:0; height:clamp(135px, 24vw, 220px);
    background:var(--secondary-background-color, transparent); cursor:crosshair;
  }
  .curve-plot svg { width:100%; height:100%; overflow:visible; display:block; }
  .curve-plot :is(line, path) { vector-effect:non-scaling-stroke; }
  .curve-plot path { fill:none; stroke-linecap:round; stroke-linejoin:round; stroke-width:2.5; }
  .curve-measure-line, .curve-measure-dot { stroke:var(--curve-measured); }
  .curve-future-line, .curve-future-dot { stroke:var(--curve-future); }
  .curve-future-line { stroke-dasharray:6 5; }
  .curve-scenario-line, .curve-scenario-dot { stroke:var(--curve-scenario); }
  .curve-archive-dot, .curve-swatch {
    background:color-mix(in srgb, var(--curve-old) var(--blue), var(--curve-new));
    border-radius:50%; width:8px; height:8px; box-shadow:0 0 0 1px var(--curve-halo);
  }
  .curve-archive-dot { position:absolute; transform:translate(-50%, -50%); }
  .curve-connector { position:absolute; height:1px; background:var(--curve-future); pointer-events:none; transform-origin:left center; }
  .curve-archive-dot.active { z-index:1; outline:2px solid var(--curve-future); outline-offset:1px; }
  .curve-swatch { display:inline-block; margin-inline-end:7px; }
  .curve-pick { background:transparent; color:inherit; font-weight:600; padding:7px; }
  .curve-pick[aria-pressed=true] { outline:2px solid var(--curve-future); }
  .curve-plot :is(.curve-measure-dot, .curve-future-dot, .curve-scenario-dot) { stroke-width:5; stroke-linecap:round; }
  .curve-grid-line { stroke:var(--curve-grid); }
  .curve-now-line { stroke:var(--secondary-text-color, #536477); stroke-dasharray:3 3; }
  .curve-guide { stroke:var(--curve-future); }
  .curve-event-heating { fill:var(--curve-heating); opacity:.18; }
  .curve-event-ventilating { fill:var(--curve-airing); opacity:.18; }
  .curve-slider { display:block; width:100%; margin:0; accent-color:var(--curve-measured); min-height:28px; }
  .curve-selected { padding:8px; border:1px solid var(--curve-grid); border-radius:8px; margin-block:6px; }
  .curve-selected > .facts { margin-top:6px; }
  .curve-selected .curve-archive-detail { border-top:1px solid var(--curve-grid); padding-block-start:6px; margin-block-start:8px; }
  .curve-note { margin:6px 0 0; overflow-wrap:anywhere; }
  .history { margin-top:6px; padding-inline-start:0; list-style:none; max-height:520px; overflow:auto; }
  .history li { padding:8px 0; border-top:1px solid var(--divider-color, #b9c3cf); }
  .history details { margin-top:4px; }
  .airing { padding:0 6px; border:1px solid var(--divider-color, #b9c3cf); border-radius:8px; margin-top:0; }
  .shadow-comparison h4 { overflow-wrap:anywhere; }
  .shadow-baseline { max-width:32rem; }
  :is(.shadow-plan, .shadow-joint, .shadow-rolling, .shadow-stable) .facts { grid-template-columns:minmax(0, 3fr) minmax(0, 2fr); }
  .shadow-diagnostics, .plan-intervals, :is(.shadow-joint, .shadow-rolling, .shadow-stable) .note { overflow-wrap:anywhere; }
  .plan-intervals { padding-inline-start:18px; }
  .shadow-plan .plan-hours { max-height:30rem; overflow:auto; padding:2px; }
  .shadow-plan .plan-hour h5 { margin-top:10px; }
  .shadow-plan .plan-hour time { color:inherit; }
  :is(.stable-floor, .return-feedback, .slab-feedback) h6 { margin:12px 0 0; font-size:.84rem; overflow-wrap:anywhere; }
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
  const signedTemp = new Intl.NumberFormat(language, {
    minimumFractionDigits: 2, maximumFractionDigits: 2, signDisplay: "exceptZero",
  });
  const amount = new Intl.NumberFormat(language, {maximumFractionDigits: 1});
  const signedAmount = new Intl.NumberFormat(language, {maximumFractionDigits: 1, signDisplay: "exceptZero"});
  const exact = new Intl.NumberFormat(language, {maximumSignificantDigits: 17});
  const percent = new Intl.NumberFormat(language, {style: "percent", maximumFractionDigits: 1});
  return {
    date, local,
    temperature: value => numeric(temp, "°C", value),
    difference: value => numeric(temp, "K", value),
    magnitude: (value, unit) => value > 0 && value < 0.005
      ? `< ${numeric(temp, unit, 0.01)}` : numeric(temp, unit, value),
    signedDifference: value => numeric(signedTemp, "K", value),
    number: (value, unit) => numeric(amount, unit, value),
    signedAmount: (value, unit) => numeric(signedAmount, unit, value),
    positiveAmount: (value, unit) => value > 0 && value < 0.05
      ? `< ${numeric(amount, unit, 0.1)}` : numeric(amount, unit, value),
    exactNumber: (value, unit) => numeric(exact, unit, value),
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

const hourMs = 3_600_000;

function usableSchedule(plan, id) {
  return ["ok", "limited", "infeasible"].includes(plan?.status) && !!plan.revision &&
    Number.isFinite(Date.parse(plan.as_of)) && !!plan.zones?.[id] && !plan.zones[id].blocked;
}

// datetime-local has no offset. Resolve the wall time in HA's zone, rejecting
// both skipped times and ambiguous times at daylight-saving transitions.
function scheduleClock(timeZone) {
  const clock = new Intl.DateTimeFormat("en-GB", {timeZone, year: "numeric", month: "2-digit",
    day: "2-digit", hour: "2-digit", minute: "2-digit", hourCycle: "h23"});
  const local = time => {
    const p = Object.fromEntries(clock.formatToParts(time).map(({type, value}) => [type, value]));
    return `${p.year}-${p.month}-${p.day}T${p.hour}:${p.minute}`;
  };
  const resolve = value => {
    const wall = Date.parse(value + "Z");
    if (!Number.isFinite(wall)) return null;
    const matches = new Set();
    for (const sample of [wall - 24 * hourMs, wall, wall + 24 * hourMs]) {
      const utc = wall - (Date.parse(local(sample) + "Z") - sample);
      if (local(utc) === value) matches.add(utc);
    }
    return matches.size === 1 ? [...matches][0] : null;
  };
  return {local, resolve, name: clock.resolvedOptions().timeZone};
}

function svgNode(tag, attributes = {}) {
  const element = document.createElementNS("http://www.w3.org/2000/svg", tag);
  for (const [key, value] of Object.entries(attributes)) element.setAttribute(key, value);
  return element;
}

function curveSeries(series, start, end) {
  const points = [];
  for (const [at, value] of series ?? []) {
    const time = Date.parse(at);
    if (time >= start && time <= end) points.push([time, Number.isFinite(value) ? value : null]);
  }
  return points.sort(([a], [b]) => a - b);
}

function curveLine(plot, points, kind, x, y) {
  const segments = [];
  let segment = [];
  for (const [time, value] of points) {
    if (value === null) {
      if (segment.length) segments.push(segment);
      segment = [];
    } else {
      segment.push([x(time), y(value)]);
    }
  }
  if (segment.length) segments.push(segment);
  for (const coords of segments) {
    if (coords.length === 1) {
      const [[cx, cy]] = coords;
      plot.append(svgNode("line", {x1: cx, x2: cx, y1: cy, y2: cy + 0.1, class: `curve-${kind}-dot`}));
    } else {
      const d = coords.map(([cx, cy], index) => `${index ? "L" : "M"}${cx},${cy}`).join(" ");
      plot.append(svgNode("path", {d, class: `curve-${kind}-line`}));
    }
  }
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
    this.zonePicker = styled("label", "zone-picker");
    this.zonePicker.hidden = true;
    this.zoneLabel = node("span");
    this.zoneSelect = node("select");
    this.zonePicker.append(this.zoneLabel, this.zoneSelect);
    this.zoneSelect.addEventListener("change", () => {
      this.zoneId = this.zoneSelect.value;
      this.eventPreview = null;
      this.hiddenCurves.clear();
      this.render();
    });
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
    card.append(this.heading, this.zonePicker, this.content, this.settings);
    this.shadowRoot.append(style, card);
  }

  setConfig(config) {
    this.configPilot = config.pilot === true;
    this.configure = config.configure === true;
    this.settings.hidden = !this.configure;
    this.render();
  }

  set hass(hass) {
    this.toggleAttribute("dark", Boolean(hass.themes?.darkMode));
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

  resetSession({keepZone = false} = {}) {
    this.session++;
    this.eventPreview = null;
    if (!keepZone) this.zoneId = null;
    this.curveSelection = null;
    if (!keepZone) this.curveHours = null;
    if (!keepZone) this.hiddenCurves = new Set();
    this.result = null;
    this.readError = null;
    this.saving = false;
    this.button.disabled = false;
    this.settings.open = false;
    this.input.value = "";
    this.editorProfile = null;
    this.message.textContent = "";
    this.render();
  }
  getCardSize() { return 6; }

  languageFor(hass) { return hass?.locale?.language ?? hass?.language ?? "en"; }

  language() { return this.languageFor(this._hass); }

  get pilot() {
    return this.result?.mode ? this.result.mode === "PILOT" : this.configPilot;
  }

  t(key) {
    if (this.pilot && (key === "shadowNote" || key === "planNote")) key = "pilotNote";
    return strings[key]?.[this.language().startsWith("de") ? 0 : 1];
  }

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
      this.resetSession({keepZone: true});
      this.readError = ["unauthorized", "observe_only", "not_loaded"].includes(error?.code)
        ? "unavailable" : "loadError";
    } finally {
      if (this.readSession === session) this.readSession = null;
    }
    this.render();
  }

  async save() {
    if (!this._hass || !this.result || this.saving || this.pilot || !this.configure) return;
    const session = ++this.session;
    this.eventPreview = null;
    this.saving = true;
    this.button.disabled = true;
    try {
      const profile = JSON.parse(this.input.value);
      const expected = this.editorProfile;
      const destructive = expected && (profile === null || profile.schema_version !== expected.schema_version ||
        Object.keys(expected.zones ?? {}).some(key => !Object.hasOwn(profile.zones ?? {}, key)));
      if (destructive && !window.confirm(this.t("programLoss"))) return;
      const result = await this._hass.callWS({
        type: "thermotwin/room_forecast", profile, expected_profile: expected,
        ...(destructive ? {confirm_program_loss: true} : {}),
      });
      if (!this.isConnected || this.session !== session) return;
      this.result = result;
      this.loadEditor();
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

  loadEditor() {
    this.editorProfile = structuredClone(this.result.profile ?? null);
    this.input.value = JSON.stringify(this.editorProfile, null, 2);
  }

  updateZonePicker() {
    const zones = new Map(Object.entries(this.result?.current ?? {}).map(([id, state]) => [id, state.name ?? id]));
    for (const id of Object.keys(this.result?.mpc?.zones ?? {})) {
      if (!zones.has(id)) zones.set(id, this.result?.profile?.zones?.[id]?.name ?? id);
    }
    for (const point of this.result?.rows ?? []) {
      if (!zones.has(point.zone)) zones.set(point.zone, point.name ?? point.zone);
    }
    for (const variant of ["stable", "rolling", "joint"]) {
      for (const id of Object.keys(this.result?.[`shadow_${variant}`]?.zones ?? {})) {
        if (!zones.has(id)) zones.set(id, this.result?.profile?.zones?.[id]?.name ?? id);
      }
    }
    this.zonePicker.hidden = this.readError || zones.size < 2;
    this.zoneLabel.textContent = this.t("zonePicker");
    const choices = JSON.stringify([...zones]);
    if (choices !== this.zoneChoices) {
      this.zoneSelect.replaceChildren(...[...zones].map(([id, name]) => {
        const option = node("option", name);
        option.value = id;
        return option;
      }));
      if (zones.has(this.zoneId)) this.zoneSelect.value = this.zoneId;
      if (zones.size) this.zoneId = this.zoneSelect.value;
      this.zoneChoices = choices;
    }
  }

  render() {
    clearTimeout(this.previewExpiry);
    this.heading.textContent = this.t("title");
    this.updateZonePicker();
    this.summary.textContent = this.t("profile");
    this.input.setAttribute("aria-label", this.t("profile"));
    this.button.textContent = this.t("save");
    this.settings.hidden = !this.configure || !this.result || this.pilot;
    if (this.pilot) this.settings.open = false;
    if (this.result && !this.settings.open && !this.settings.hidden) this.loadEditor();
    const open = new Set([...this.content.querySelectorAll("details[open]")].map(element => element.dataset.detail));
    const focus = this.shadowRoot.activeElement?.closest("details[data-detail]")?.dataset.detail;
    const curveFocus = this.shadowRoot.activeElement?.dataset.curveFocus;
    const eventFocus = this.shadowRoot.activeElement?.dataset.eventFocus;
    this.curveObserver?.disconnect();
    this.content.replaceChildren();
    if (!this.result || this.readError) {
      if (this.readError) this.content.append(node("p", this.t(this.readError)));
      else if (this.readSession === this.session) this.content.append(node("p", this.t("loading")));
      return;
    }
    if (this.pilot) {
      this.content.append(styled("strong", "pilot-mode", this.t("pilotNote")));
    } else if (this.result.mode === "OBSERVE") {
      this.content.append(styled("strong", "observe-mode", "OBSERVE"));
    }
    const format = formats(this.language(), this._hass?.config?.time_zone);
    const storage = this.result.storage;
    if (storage && [storage.recorder_signals, storage.journal_signals].every(n => Number.isSafeInteger(n) && n >= 0)) {
      const label = [this.t("storage"), `HA Recorder ${storage.recorder_signals}`,
        `${this.t("journal")} ${storage.journal_signals}`].join(" · ");
      this.content.append(details(label, "storage", styled("p", "note", this.t("storageHint"))));
    }
    const status = this.result.recorder_status;
    if (status && status !== "ready") {
      const key = status === "timeout" ? "historyTimeout" : status === "loading" ? "historyLoading" : "historyMissing";
      this.content.append(styled("p", "note", this.t(key)));
    }
    const gaps = this.result.shadow_gaps;
    if (gaps?.count > 0) {
      this.content.append(styled("p", "note shadow-gaps", [
        this.t("estimatedGaps") + " " + format.number(gaps.count, ""),
        this.t("uncertainGaps") + " " + format.number(gaps.uncertain, ""),
        this.t("longestGap") + " " + format.positiveAmount(gaps.max_seconds, "s"),
        this.t("estimateOnly"),
      ].join(" · ")));
    }
    if (this.result.shadow_diagnostics?.length) {
      const entries = styled("ul", "shadow-diagnostics");
      for (const item of this.result.shadow_diagnostics) {
        const row = node("li");
        row.append(node("strong", item.entity_id), " · ", this.t("reason_" + item.reason) ?? item.reason);
        if (item.start) row.append(" · ", timestamp(format.local, item.start));
        if (item.end && item.end !== item.start) row.append(" – ", timestamp(format.local, item.end));
        if (item.detail) row.append(node("div", item.detail));
        entries.append(row);
      }
      this.content.append(details(this.t("shadowDiagnostics"), "shadow-diagnostics", entries));
    }
    const weekly = this.result.mpc;
    const state = this.eventPreview;
    if (state) {
      const end = Date.parse((state.pending || state.applied)?.end);
      if (state.id !== this.zoneSelect.value || state.timeZone !== this._hass.config?.time_zone ||
          !usableSchedule(weekly, state.id) || state.revision !== weekly.revision ||
          end <= Math.max(Date.now(), Date.parse(weekly.as_of)) ||
          Date.parse(state.result?.mpc.as_of) < Date.parse(weekly.as_of)) {
        this.eventPreview = null;
      } else if (Number.isFinite(end)) {
        // Expire even if the next automatic refresh or preview request stalls.
        this.previewExpiry = setTimeout(() => this.render(), Math.max(0, end - Date.now()));
      }
    }
    if (Object.hasOwn(this.result, "mpc")) this.content.append(this.renderSchedule(this.zoneSelect.value, format));
    for (const variant of ["stable", "rolling", "joint"]) {
      const key = `shadow_${variant}`;
      if (Object.hasOwn(this.result, key)) {
        this.content.append(this.renderShadowJoint(this.result[key], format, variant, this.zoneSelect.value));
      }
    }
    if (this.result.current) {
      this.renderCurrent(format);
    } else if (this.result.rows.length) {
      this.renderLegacy(format, this.result.rows.filter(point => point.zone === this.zoneSelect.value));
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
    if (curveFocus) {
      this.content.querySelector(`[data-curve-focus="${curveFocus}"]`)?.focus({preventScroll: true});
    }
    if (eventFocus) this.content.querySelector(`[data-event-focus="${eventFocus}"]`)?.focus({preventScroll: true});
  }

  labeledFacts(entries, className) {
    return facts(entries.map(([key, value]) => [this.t(key), value]), className);
  }

  renderCurrent(format) {
    const {current, rows = []} = this.result;
    const id = this.zoneSelect.value;
    const state = Object.hasOwn(current, id) ? current[id] : null;
    const currentPoints = [];
    const archive = [];
    const earlier = new Map();
    for (const point of rows) {
      if (point.zone !== id) continue;
      const modern = ["comparison", "persistence", "quiet", "ventilation"]
        .some(field => Object.hasOwn(point, field));
      if (!modern) {
        archive.push(point);
      } else if (state?.measurement_key && state.measurement_key === point.measurement_key) {
        currentPoints.push(point);
      } else {
        const key = JSON.stringify([point.zone, point.name, point.measurement_key]);
        if (!earlier.has(key)) earlier.set(key, []);
        earlier.get(key).push(point);
      }
    }
    if (state) this.content.append(this.renderZone(id, state, currentPoints, format, [...currentPoints, ...archive]));
    if (!state && !archive.length && !earlier.size) {
      this.content.append(node("p", this.t(this.result.configured ? "forecastsMissing" : "inactive")));
    }
    if (archive.length || earlier.size) {
      const previous = details(this.t("previousHistory"), JSON.stringify([id, "archive"]));
      this.renderLegacy(format, archive, previous);
      for (const [key, points] of earlier) {
        previous.append(node("h3", points[0].name), this.renderHistory(key, points, format));
      }
      this.content.append(previous);
    }
  }

  renderZone(id, state, points, format, archive) {
    const section = styled("section", "zone");
    const header = node("header");
    const name = node("h3", state.name ?? id);
    header.append(name);
    if (state.provisional) header.append(styled("span", "badge", this.t("provisional")));
    const starter = state.quality?.includes("starter");
    section.append(header, this.labeledFacts(starter ? [["indoor", format.temperature(state.indoor)]] : [
      ["indoor", format.temperature(state.indoor)],
      ["co2", format.number(state.ppm, "ppm")],
      ["mode", this.t(state.mode) ?? this.t("unknown")],
      ["outdoor", this.t(state.outside_source === "missing" ? "no_source" : state.outside_source) ?? this.t("unknown")],
    ], "metrics"));
    const source = state.indoor_source;
    if (source) {
      const status = [this.t("indoor_" + source.source), source.entity_id,
        source.uncertain && this.t("indoor_uncertain")].filter(Boolean);
      const details = styled("details", "indoor-source");
      const rows = [["indoorPairs", format.number(source.pairs, "")]];
      if (Number.isFinite(source.offset_k)) rows.unshift(["indoorOffset", format.signedDifference(source.offset_k)]);
      if (Number.isFinite(source.disagreement_k)) rows.push(["indoorDisagreement", format.difference(source.disagreement_k)]);
      const fit = source.response;
      if (fit) {
        const accepted = ["comparison", "validated"].includes(fit.status);
        rows.push(["indoorResponse", this.t(accepted ? "indoorValidated" : "indoorStatic")]);
        if (fit.status === "comparison") {
          rows.push(["indoorCandidate", format.temperature(fit.candidate_c)]);
          rows.push(["indoorCorrection", format.signedDifference(fit.correction_k)]);
        }
        if (Number.isFinite(fit.validation_mae_k) && Number.isFinite(fit.static_mae_k)) {
          rows.push(["indoorFit", [fit.static_mae_k, fit.validation_mae_k].map(x => format.difference(x)).join(" / ")]);
        }
        if (accepted && fit.params) {
          const p = fit.params;
          rows.push(["indoorTau", [p.primary_tau_min, p.backup_tau_min, p.wall_tau_min].join(" / ") + " min"]);
        }
      }
      details.append(node("summary", status.join(" · ")));
      if (!source.calibrated) details.append(node("p", this.t("indoorUncalibrated")));
      details.append(this.labeledFacts(rows, "metrics"));
      section.append(details);
    }
    const advice = this.result.air_advice;
    const hint = advice?.zones?.[id];
    if (hint) {
      const names = keys => keys.map(k => this.result.current[k]?.name ?? k).join(", ");
      const box = styled("section", "card");
      const heading = node("h4", this.t("adviceTitle") + " · " + this.t("advice_" + hint.action));
      if (hint.start) heading.append(" · ", timestamp(format.local, hint.start));
      const rows = [["adviceLimit", format.number(hint.limit_ppm, "ppm")]];
      if (hint.group?.length) rows.push(["advicePeers", names(hint.group)]);
      for (const [label, value, unit] of [
        ["adviceUntil", hint.remaining_min, "min"], ["adviceDuration", hint.duration_min, "min"],
        ["adviceEnd", hint.end_co2_ppm, "ppm"], ["adviceHumidity", hint.humidity, "%"],
        ["adviceCost", hint.heat_wh, "Wh"], ["adviceCount", hint.samples, ""],
      ]) if (Number.isFinite(value)) rows.push([label, format.number(Math.round(value), unit)]);
      box.append(heading, this.labeledFacts(rows, "metrics"), node("h5", this.t("adviceHome")));
      for (const [action, keys] of Object.entries(advice.home)) {
        if (Array.isArray(keys)) box.append(node("p", this.t("advice_" + action) + " · " + names(keys)));
      }
      section.append(box);
    }
    if (Number.isFinite(Date.parse(state.timeline?.as_of))) {
      section.append(this.renderTemperatureCurve(id, state, archive, format));
    }
    const messages = (state.quality ?? [])
      .filter(code => !(code === "indoor_backup" && source?.source === "backup")
        && !(code === "indoor_uncertain" && source?.uncertain))
      .map(code => this.t(code)).filter(Boolean);
    if (messages.length) {
      const quality = styled("ul", "quality");
      quality.append(...messages.map(label => node("li", label)));
      section.append(quality);
    }

    if (starter) {
      const forecast = temperatureHorizons.filter(([h]) => Number.isFinite(state.forecasts?.[h]))
        .map(([h, label]) => [label, format.temperature(state.forecasts[h])]);
      section.append(forecast.length ? this.labeledFacts(forecast, "metrics") : node("p", this.t("forecastsMissing")));
      if (points.length) section.append(this.renderHistory(id, points, format));
      return section;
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
    const models = this.result.profile?.zones?.[id]?.models ?? {};
    for (const [horizon, label] of temperatureHorizons) {
      const series = sorted.filter(point => point.horizon === horizon);
      const latest = series[0];
      if (horizon > 3 && !latest && !Object.hasOwn(models, horizon)) continue;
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
    if (Object.hasOwn(state, "shadow")) section.append(this.renderShadow(id, state.shadow, format));
    if (Object.hasOwn(state, "shadow_plan")) section.append(this.renderShadowPlan(id, state.shadow_plan));
    const history = sorted.filter(point => !visible.has(point));
    if (history.length) section.append(this.renderHistory(id, history, format));
    return section;
  }

  renderAiringScenario(id, airing, issue, format) {
    const open = airing.status === "open";
    const probability = value => Number.isFinite(value) && value >= 0 && value <= 1;
    const validTime = value => typeof value === "string" && Number.isFinite(Date.parse(value));
    const summary = [this.t("curveAirDetails")];
    if (open) {
      summary.push(this.t("air_open"));
      if (Number.isFinite(airing.duration_min)) summary.push(`${this.t("curveAirRemaining")} ${format.number(airing.duration_min, "min")}`);
    } else {
      if (probability(airing.probability_3h)) summary.push(`${this.t("curveAirThree")} · ${format.percent(airing.probability_3h)}`);
      if (validTime(airing.start)) summary.push(format.date.format(Date.parse(airing.start)));
    }
    const panel = details(summary.join(" · "), JSON.stringify([id, "curve-air"]));
    panel.className = "curve-air";
    const entries = [];
    if (!open) {
      for (const [label, value] of [["curveAirOne", airing.probability_1h], ["curveAirThree", airing.probability_3h]]) {
        if (probability(value)) entries.push([label, format.percent(value)]);
      }
      for (const [label, value] of [["curveAirStart", airing.start], ["curveAirEarly", airing.earliest], ["curveAirLate", airing.latest]]) {
        if (validTime(value)) entries.push([label, timestamp(format.local, value)]);
      }
    }
    if (airing.zones?.length) {
      const name = zone => this.result.current?.[zone]?.name ?? this.result.profile?.zones?.[zone]?.name ?? zone;
      entries.push(["curveAirZones", airing.zones.map(name).join(", ")]);
      const offsets = airing.zones.filter(zone => Number.isFinite(airing.lags_min?.[zone]))
        .map(zone => `${name(zone)} ${format.signedAmount(airing.lags_min[zone], "min")}`);
      if (offsets.length) entries.push(["curveAirLags", offsets.join(", ")]);
    }
    for (const [label, value, unit] of [
      [open ? "curveAirRemaining" : "duration", airing.duration_min, "min"],
      ["dropK", airing.drop_k, "K"],
      ["curveAirRecovery", airing.recovery_min, "min"],
      [open ? "curveAirLoss" : "loss", open ? airing.loss_wh ?? airing.expected_wh : airing.loss_wh, "Wh"],
      ["curveAirExpected", open ? null : airing.expected_wh, "Wh"],
      ["curveAirEvents", airing.events, ""],
      ["curvePairs", airing.paired_events, ""],
    ]) {
      if (Number.isFinite(value)) entries.push([label, unit === "K" ? format.magnitude(value, unit) : format.positiveAmount(value, unit)]);
    }
    const exchange = airing.air_exchange;
    if (exchange && ["duration", "draft", "draft_wind"].includes(exchange.variant)) {
      entries.push(["curveDraft", this.t("curveDraft_" + exchange.variant)]);
      if (Number.isFinite(exchange.panes)) entries.push(["curvePanes", String(exchange.panes)]);
      if (exchange.variant === "draft_wind" && Number.isFinite(exchange.wind_m_s)) {
        entries.push(["curveWind", format.positiveAmount(exchange.wind_m_s, "m/s")]);
      }
    }
    const modes = airing.recovery_modes;
    if (Number.isFinite(modes?.fast_min) && Number.isFinite(modes?.slow_min)) {
      entries.push(["curveModes", [modes.fast_min, modes.slow_min].map(n => format.positiveAmount(n, "min")).join(" / ")]);
    }
    entries.push(["curveAirSource", this.t(`estimate_${airing.source}`) ?? this.t("unknown")]);
    panel.append(this.labeledFacts(entries));
    if (airing.provisional) panel.append(styled("p", "note", this.t("provisional")));
    if (airing.supplementary) panel.append(styled("p", "note", this.t("curveSupplement")));
    if (airing.profile_drop) panel.append(styled("p", "note", this.t("curveProfileDrop")));
    if (airing.missing) panel.append(styled("p", "note", this.t(airing.missing === "outdoor" ? "curveNoOutdoor" : "curveNoRate")));
    if (airing.assumed_recovery) panel.append(styled("p", "note", this.t("curveAirAssumed")));
    const windows = node("ul");
    for (const window of airing.windows ?? []) {
      if (!validTime(window?.start) || !probability(window.probability)) continue;
      const at = Date.parse(window.start);
      if (at <= issue || at > issue + 24 * hourMs) continue;
      const item = node("li");
      item.append(timestamp(format.local, window.start), node("strong", format.percent(window.probability)));
      windows.append(item);
    }
    if (windows.childElementCount) panel.append(styled("p", "note", this.t("curveAirWindows")), windows);
    return panel;
  }

  curveStage(values, start, issue, end, format, events = [], ticks = null) {
    const low = Math.min(...values);
    const high = Math.max(...values);
    const step = Math.max(0.5, Math.ceil((high - low) / 2) / 2);
    const floor = Math.max(Math.floor((low - step * 0.4) / step), Math.ceil(high / step) - 5) * step;
    const ceiling = floor + 5 * step;
    const x = time => (time - start) / (end - start) * 1000;
    const y = value => (ceiling - value) / (ceiling - floor) * 240;
    const stage = styled("div", "curve-stage");
    stage.setAttribute("aria-hidden", "true");
    const valueAxis = styled("div", "curve-y-axis");
    const timeAxis = styled("div", "curve-x-axis");
    const surface = styled("div", "curve-plot");
    const plot = svgNode("svg", {viewBox: "0 0 1000 240", preserveAspectRatio: "none", focusable: "false"});
    for (const {from, to, kind} of events) {
      plot.append(svgNode("rect", {x: x(from), y: 0, width: x(to) - x(from), height: 240, class: `curve-event-${kind}`}));
    }
    for (let index = 0; index <= 5; index++) {
      const value = floor + step * index;
      const position = y(value);
      const label = node("span", format.number(value, "°C"));
      label.style.top = `${position / 2.4}%`;
      valueAxis.append(label);
      plot.append(svgNode("line", {x1: 0, x2: 1000, y1: position, y2: position, class: "curve-grid-line"}));
    }
    const timeZone = this._hass?.config?.time_zone;
    const clock = new Intl.DateTimeFormat(this.language(), {hour: "2-digit", minute: "2-digit", timeZone});
    const date = new Intl.DateTimeFormat(this.language(), {day: "2-digit", month: "2-digit", timeZone});
    for (const time of ticks ?? [start, issue, end]) {
      const label = node("span", (ticks ? date.format(time) + "\n" : "") + clock.format(time));
      label.style.left = `${x(time) / 10}%`;
      timeAxis.append(label);
    }
    const vertical = (at, className) => svgNode("line", {x1: at, x2: at, y1: 0, y2: 240, class: className});
    plot.append(vertical(x(issue), "curve-now-line"));
    stage.append(valueAxis, surface, timeAxis);
    return {x, y, stage, surface, plot, vertical};
  }

  renderTemperatureCurve(id, {timeline, measurement_key: measurementKey}, archive, format) {
    const {as_of: asOf, phase, method, airing} = timeline;
    const issue = Date.parse(asOf);
    const hours = this.curveHours ?? 24;
    const start = issue - 6 * hourMs;
    const end = issue + hours * hourMs;
    const measured = curveSeries(timeline.measured, start, issue);
    const forecast = curveSeries(timeline.forecast, issue, end);
    const hasScenario = airing?.status === "expected" || airing?.status === "open";
    const scenario = curveSeries(hasScenario ? airing.forecast : null, issue, end);
    const closedLabel = !scenario.some(([, v]) => v !== null) ? "curveForecast" : airing?.status === "open" ? "curveCloseNow" : "curveClosed";
    const airingLabel = airing?.status === "open" ? "curveKeepOpen" : "curveWithAiring";
    const archived = [];
    for (const point of archive) {
      if (!measurementKey || point.measurement_key !== measurementKey || !Number.isFinite(point.predicted)) continue;
      const targetStart = Date.parse(point.target_start);
      const targetEnd = Date.parse(point.target_end);
      const issued = Date.parse(point.issued_at);
      const midpoint = (targetStart + targetEnd) / 2;
      if (targetEnd > targetStart && targetStart <= issue && issued <= issue && midpoint >= start && midpoint <= issue) {
        archived.push([midpoint, point]);
      }
    }
    archived.sort(([, a], [, b]) => a.horizon - b.horizon || Date.parse(b.issued_at) - Date.parse(a.issued_at));
    const events = (timeline.events ?? []).flatMap(event => {
      const from = Math.max(start, Date.parse(event.start));
      const to = Math.min(end, Date.parse(event.end));
      return ["heating", "ventilating"].includes(event.kind) && from < to ? [{...event, from, to}] : [];
    });

    const section = styled("section", "curve");
    section.setAttribute("aria-label", this.t("curveTitle"));
    const heading = styled("header", "curve-heading");
    const ranges = styled("div", "curve-ranges");
    ranges.setAttribute("role", "group");
    ranges.setAttribute("aria-label", this.t("curveRange"));
    for (const [range, key] of [[3, "curveNear"], [24, "curveDay"]]) {
      const tab = styled("button", "curve-range-button", this.t(key));
      tab.type = "button";
      tab.dataset.curveFocus = String(range);
      tab.setAttribute("aria-pressed", String(range === hours));
      tab.addEventListener("click", () => {
        this.curveHours = range;
        this.render();
      });
      ranges.append(tab);
    }
    heading.append(node("h4", this.t("curveTitle")), ranges);
    const issued = styled("p", "note curve-note");
    issued.append(this.t("issued"), " · ", timestamp(format.local, asOf));
    if (phase) issued.append(" · ", this.t(phase) ?? this.t("unknown"));
    section.append(heading, issued);
    const basis = {thermal: "curveBasis", physical: "curvePhysicalBasis", reduced: "curveReducedBasis"};
    if (forecast.some(([, value]) => value !== null) && Object.hasOwn(basis, method)) {
      section.append(styled("p", "note curve-note", this.t(basis[method])));
    }

    const readings = measured.filter(([, value]) => value !== null);
    const estimates = forecast.filter(([, value]) => value !== null);
    const alternatives = scenario.filter(([, value]) => value !== null);
    const showForecast = !alternatives.length || !this.hiddenCurves.has("future");
    const showScenario = hasScenario && !this.hiddenCurves.has("scenario");
    const scenarioPanel = hasScenario ? this.renderAiringScenario(id, airing, issue, format) : null;
    if (!readings.length) section.append(styled("p", "note curve-note", this.t("curveMissingHistory")));
    if (!estimates.length) section.append(styled("p", "note curve-note", this.t("curveMissingForecast")));
    if (hasScenario && !alternatives.length) section.append(styled("p", "note curve-note", this.t("curveNoAiring")));
    if (!hasScenario && Object.hasOwn(timeline, "airing")) section.append(styled("p", "note curve-note", this.t("air_unknown")));
    if (airing?.recovering) section.append(styled("p", "note curve-note", this.t("recovery")));

    const legend = styled("ul", "curve-legend");
    const labels = [
      [readings.length, "curveMeasured", "measured"],
      [estimates.length, hasScenario ? closedLabel : "curveForecast", "forecast-line", alternatives.length ? "future" : null],
      [alternatives.length, airingLabel, "scenario-line", "scenario"],
      [archived.length, "curveArchiveAge", "archived"],
      [events.some(event => event.kind === "heating"), "curveHeating", "heating"],
      [events.some(event => event.kind === "ventilating"), "curveAiring", "ventilating"],
    ];
    for (const [visible, label, style, toggle] of labels) {
      if (visible) {
        const key = node("li");
        const target = toggle ? styled("button", "curve-toggle") : key;
        if (toggle) {
          target.type = "button";
          target.dataset.curveFocus = toggle;
          target.setAttribute("aria-pressed", String(!this.hiddenCurves.has(toggle)));
          target.addEventListener("click", () => {
            if (!this.hiddenCurves.delete(toggle)) this.hiddenCurves.add(toggle);
            this.render();
          });
          key.append(target);
        }
        target.append(styled("span", `curve-key ${style}`), this.t(label));
        legend.append(key);
      }
    }
    if (legend.childElementCount) section.append(legend);
    if (archived.length) section.append(styled("p", "note curve-note", this.t("curveHourBasis")));

    const values = [...readings, ...estimates, ...alternatives].map(([, value]) => value)
      .concat(archived.map(([, point]) => point.predicted));
    if (!values.length) {
      if (scenarioPanel) section.append(scenarioPanel);
      return section;
    }
    const {x, y, stage, surface, plot, vertical} = this.curveStage(values, start, issue, end, format, events);
    curveLine(plot, measured, "measure", x, y);
    if (showScenario) curveLine(plot, scenario, "scenario", x, y);
    if (showForecast) curveLine(plot, forecast, "future", x, y);
    const guide = vertical(x(issue), "curve-guide");
    plot.append(guide);
    surface.append(plot);
    const markers = new Map();
    for (const [time, point] of archived) {
      const marker = styled("span", "curve-archive-dot");
      const age = (issue - Date.parse(point.issued_at)) / hourMs;
      marker.style.setProperty("--blue", `${100 * age / (age + 6)}%`);
      marker.title = [this.t(horizonLabels.get(point.horizon)), format.temperature(point.predicted),
        this.t("issued"), format.local.format(Date.parse(point.issued_at))].join(" · ");
      const connector = styled("span", "curve-connector");
      connector.style.top = `${y(point.predicted) / 2.4}%`;
      connector.style.left = `${x(time) / 10}%`;
      plot.after(connector);
      markers.set(point, {marker, connector, time});
      surface.append(marker);
    }
    // Resolve collisions across all target hours in screen pixels. Each leader
    // starts at the unmodified hourly midpoint and forecast temperature.
    if (markers.size) {
      this.curveObserver = new ResizeObserver(([{contentRect: {width, height}}]) => {
        if (!width || !height) return;
        const placed = [];
        for (const [point, entry] of markers) {
          const {marker, connector, time} = entry;
          const cx = x(time) * width / 1000;
          const cy = y(point.predicted) * height / 240;
          let best = Infinity;
          for (let radius = 0; radius <= Math.max(width, height) && radius <= best; radius += 11) {
            for (let dx = -radius; dx <= radius; dx += 11) {
              for (let dy = -radius; dy <= radius; dy += 11) {
                if (Math.max(Math.abs(dx), Math.abs(dy)) !== radius) continue;
                const left = cx + dx;
                const top = cy + dy;
                const score = Math.hypot(dx, dy) + Math.abs(dy) * 0.1;
                if (score >= best || left < 4 || top < 4 || left > width - 4 || top > height - 4) continue;
                if (placed.some(other => Math.hypot(other.left - left, other.top - top) < 10)) continue;
                best = score;
                Object.assign(entry, {left, top});
              }
            }
          }
          if (!Number.isFinite(best)) Object.assign(entry, {left: cx, top: cy});
          placed.push(entry);
          marker.style.left = `${entry.left}px`;
          marker.style.top = `${entry.top}px`;
          connector.style.width = `${Math.hypot(entry.left - cx, entry.top - cy)}px`;
          connector.style.transform = `rotate(${Math.atan2(entry.top - cy, entry.left - cx)}rad)`;
        }
      });
      this.curveObserver.observe(surface);
    }
    section.append(stage);

    const selections = new Map([[issue, {}]]);
    for (const [key, list] of [["measured", measured], ["forecast", showForecast ? estimates : []],
      ["scenario", showScenario ? alternatives : []], ["archive", archived]]) {
      for (const [time, value] of list) {
        if (!selections.has(time)) selections.set(time, {});
        const selection = selections.get(time);
        if (key === "archive") (selection.archive ??= []).push(value);
        else selection[key] = value;
      }
    }
    const times = [...selections.keys()].sort((a, b) => a - b);
    const input = styled("input", "curve-slider");
    input.type = "range";
    input.min = "0";
    input.max = String(times.length - 1);
    input.dataset.curveFocus = "time";
    input.setAttribute("aria-label", this.t("curveTime"));
    const selected = styled("div", "curve-selected");
    const display = (index, remember = true, picked) => {
      const at = times[index];
      input.value = String(index);
      const group = selections.get(at).archive ?? [];
      const active = picked ?? group[0];
      if (remember) this.curveSelection = {id, at, issued: active?.issued_at, horizon: active?.horizon};
      for (const [point, {marker}] of markers) {
        marker.classList.toggle("active", point === active);
      }
      const date = new Date(at).toISOString();
      const selection = selections.get(at);
      const label = [format.local.format(at)];
      const values = [];
      if (selection.measured !== undefined) values.push(["curveMeasuredPoint",
        selection.measured === null ? this.t("missing") : format.temperature(selection.measured)]);
      if (selection.forecast !== undefined) values.push([hasScenario ? closedLabel : "curveForecastPoint", format.temperature(selection.forecast)]);
      if (selection.scenario !== undefined) values.push([airingLabel, format.temperature(selection.scenario)]);
      for (const [key, value] of values) label.push(`${this.t(key)} ${value}`);
      if (active) label.push(this.t("curveArchive"), markers.get(active).marker.title);
      input.setAttribute("aria-valuetext", label.join(" · "));
      guide.setAttribute("x1", x(at));
      guide.setAttribute("x2", x(at));
      this.renderCurveSelection(selected, at === issue, date, selection, values, format, events, markers, active, point => {
        display(index, true, point);
        selected.querySelector('[aria-pressed="true"]').focus({preventScroll: true});
      });
    };
    const prior = this.curveSelection?.id === id && this.curveSelection.at;
    const index = times.indexOf(prior);
    const previous = selections.get(prior)?.archive?.find(point =>
      point.issued_at === this.curveSelection.issued && point.horizon === this.curveSelection.horizon);
    display(index < 0 ? times.indexOf(issue) : index, false, previous);
    input.addEventListener("input", () => display(Number(input.value)));
    const inspect = event => {
      const {left, top, width} = surface.getBoundingClientRect();
      let closestArchive;
      let closestDistance = 8;
      for (const [time, point] of archived) {
        const marker = markers.get(point);
        const distance = Math.hypot(event.clientX - left - marker.left, event.clientY - top - marker.top);
        if (distance < closestDistance) {
          closestDistance = distance;
          closestArchive = {time, point};
        }
      }
      if (closestArchive !== undefined) {
        display(times.indexOf(closestArchive.time), true, closestArchive.point);
        return;
      }
      const at = start + (event.clientX - left) / width * (end - start);
      const index = times.findIndex(time => time >= at);
      if (index < 0) display(times.length - 1);
      else if (index && at - times[index - 1] < times[index] - at) display(index - 1);
      else display(index);
    };
    surface.addEventListener("pointermove", event => {
      if (event.pointerType === "mouse") inspect(event);
    });
    surface.addEventListener("click", inspect);
    section.append(input, selected);
    if (scenarioPanel) section.append(scenarioPanel);
    return section;
  }

  renderCurveSelection(container, atIssue, date, selection, values, format, events, markers, active, pick) {
    const {forecast, scenario, archive = []} = selection;
    const title = styled("p", "time");
    if (atIssue) title.append(this.t("curveStart"), " · ");
    title.append(timestamp(format.local, date));
    container.replaceChildren(title);
    if (values.length) container.append(this.labeledFacts(values));
    if (forecast !== undefined || scenario !== undefined) container.append(styled("p", "note curve-note", this.t("curveCurrentPending")));
    const at = Date.parse(date);
    for (const event of events) {
      if (at < event.from || at >= event.to) continue;
      const label = styled("p", "time");
      label.append(this.t(event.kind === "heating" ? "curveHeating" : "curveAiring"), " · ",
        timestamp(format.local, event.start), " – ", timestamp(format.local, event.end));
      container.append(label);
    }
    for (const [index, point] of archive.entries()) {
      const box = styled("div", "curve-archive-detail");
      const label = this.t(horizonLabels.get(point.horizon)) ?? this.t("curveArchive");
      const checked = Number.isFinite(point.actual);
      const status = checked ? "curveChecked" : point.settled ? "curveCheckMissing" : "curveCheckPending";
      const button = styled("button", "curve-pick");
      button.type = "button";
      button.setAttribute("aria-pressed", String(active === point));
      button.setAttribute("aria-label", markers.get(point).marker.title);
      button.dataset.curveFocus = `point-${index}`;
      const swatch = styled("span", "curve-swatch");
      swatch.style.setProperty("--blue", markers.get(point).marker.style.getPropertyValue("--blue"));
      button.append(swatch, label);
      button.addEventListener("click", () => pick(point));
      box.append(button, this.forecastTimes(point, format),
        this.labeledFacts([["curveHourForecast", format.temperature(point.predicted)],
          ["curveCheck", this.t(status)],
          ...(checked ? [["curveHourMeasured", format.temperature(point.actual)],
            ["error", format.difference(Math.abs(point.predicted - point.actual))]] : [])]));
      if (point.quality?.includes("reduced")) box.append(styled("p", "note curve-note", this.t("reduced")));
      container.append(box);
    }
  }

  renderSchedule(id, format) {
    const section = styled("section", "mpc");
    const state = this.eventPreview ??= {id, timeZone: this._hass.config?.time_zone, revision: this.result.mpc?.revision};
    const report = state.result ?? this.result;
    const plan = report.mpc;
    const zone = plan?.zones?.[id];
    const issue = Date.parse(plan?.as_of);
    const header = node("header");
    const name = this.result.current?.[id]?.name ?? this.result.profile?.zones?.[id]?.name ?? id;
    const title = [this.t("mpcTitle"), name].filter(Boolean).join(" · ");
    section.setAttribute("aria-label", title);
    header.append(node("h3", title), node("strong", this.t(state.result ? "mpcPreview" : "weeklySource")));
    if (state.result || state.pending) {
      const reset = styled("button", "mpc-reset", this.t("mpcReset"));
      reset.type = "button";
      reset.addEventListener("click", () => {
        this.eventPreview = null;
        this.render();
        this.content.querySelector(".mpc summary")?.focus({preventScroll: true});
      });
      header.append(reset);
    }
    section.append(header, styled("p", "note", this.t("mpcInfo")));
    if (state.result) {
      const event = state.applied;
      const range = styled("p", "mpc-status");
      range.append(timestamp(format.date, event.start), " – ", timestamp(format.date, event.end),
        " · ", [event.minimum_c, event.nominal_c, event.maximum_c].map(format.temperature).join(" / "),
        " · ", this.t("planNominalDue"), " ",
        timestamp(format.date, new Date(Date.parse(event.start) + event.grace_minutes * 60000).toISOString()));
      section.append(range);
    }
    const status = plan?.status;
    const blocked = !zone || zone.blocked || !Number.isFinite(issue) ||
      !["ok", "limited", "infeasible", "stale"].includes(status);
    const message = styled("p", status === "ok" && !blocked ? "mpc-status" : "mpc-status mpc-warning",
      this.t(status === "stale" ? "mpc_stale" : blocked ? "mpcBlocked" : "mpc_" + status));
    message.setAttribute("role", "status");
    if (Number.isFinite(issue)) message.append(" · ", timestamp(format.local, plan.as_of));
    section.append(message);
    const weekly = this.result.mpc;
    if (usableSchedule(weekly, id)) {
      section.append(this.renderEventForm(state, Date.parse(weekly.as_of)));
    }
    const storage = status === "stale" ? null : zone?.storage_trial;
    if (storage) {
      section.append(node("h5", this.t("storageTitle")),
        this.labeledFacts([["storageFloor", format.temperature(storage.floor_c)],
          ["storageHeat", format.number(storage.floor_wh_m2, "Wh/m²")],
          ["storageMinutes", format.number(storage.measured_minutes, "min")]], "metrics"),
        styled("p", "note", this.t(storage.applied ? "storageUsed" : "storagePartial")));
    }
    if (blocked || status === "stale") return section;

    const warning = (key, point, value, limit) => {
      const note = styled("p", "mpc-warning mpc-conflict");
      note.setAttribute("role", "status");
      note.append(timestamp(format.date, point[0]), " · ", this.t(key), " · ",
        format.temperature(value), " / ", format.temperature(limit));
      section.append(note);
    };
    const bands = zone.points ?? [];
    const warm = bands.find(p => Number.isFinite(p[1]) && Number.isFinite(p[6]) && p[1] > p[6]);
    const cold = bands.find(p => Number.isFinite(p[3]) && Number.isFinite(p[4]) && p[3] < p[4]);
    if (warm) warning("mpcTooWarm", warm, warm[1], warm[6]);
    if (cold) warning("mpcTooCold", cold, cold[3], cold[4]);
    const pulses = [...(zone.pulses ?? [])].sort((a, b) => Date.parse(a.start) - Date.parse(b.start));
    for (const [from, until] of zone.preheat_intervals ?? []) {
      const first = pulses.find(p => Date.parse(p.start) >= Date.parse(from) && Date.parse(p.start) < Date.parse(until));
      if (!first) continue;
      const note = styled("p", "mpc-status mpc-preheat");
      note.append(this.t("mpcPreheat"), " · ", timestamp(format.date, first.start), " → ", timestamp(format.date, until));
      section.append(note);
    }
    const time = iso => {
      const label = timestamp(format.date, iso);
      if (Date.parse(iso) > issue + 3 * hourMs) label.prepend(this.t("mpcAbout"), " ");
      return label;
    };
    const peak = node("span", format.temperature(zone.peak_c));
    if (zone.peak_at) peak.append(" · ", time(zone.peak_at));
    let until = Date.parse(pulses[0]?.end);
    let next;
    for (const pulse of pulses.slice(1)) {
      if (Date.parse(pulse.start) > until) {
        next = pulse.start;
        break;
      }
      until = Math.max(until, Date.parse(pulse.end));
    }
    section.append(this.labeledFacts([
      ["mpcStart", time(zone.earliest)], ["mpcLatest", time(zone.latest)],
      ["mpcOff", format.temperature(pulses[0]?.off_c)], ["mpcPeak", peak], ["mpcNext", time(next)],
    ], "metrics"));
    const trial = zone.network_trial;
    if (trial?.experimental) {
      const details = styled("details", "mpc-network");
      const summary = node("summary", this.t("mpcTrial"));
      summary.append(" · ", time(trial.end));
      details.append(summary, this.labeledFacts([
        ["mpcTrialStop", time(trial.end)], ["mpcOff", format.temperature(trial.off_c)],
        ["mpcTrialRise", format.signedDifference(trial.rise_k)],
        ["mpcTrialPeak", format.temperature(trial.peak_c)], ["mpcTrialWindow", time(trial.through)],
      ], "metrics"));
      if (trial.validation !== "within") details.append(styled("p", "mpc-warning",
        this.t(trial.validation === "outside" ? "mpcTrialOutside" : "mpcTrialSparse")));
      if (trial.excess_k > 1e-9) details.append(styled("p", "mpc-warning",
        this.t("mpcTrialExcess") + " · " + format.magnitude(trial.excess_k, "K")));
      if (trial.hybrid) details.append(node("p", this.t("mpcHybrid")));
      if (trial.limited) details.append(node("p", this.t("mpcTrialLimit")));
      if (trial.estimated_spread) details.append(node("p", this.t("mpcTrialSpread")));
      section.append(details);
    }
    const reserve = zone.ventilation_reserve;
    if (reserve?.alternatives?.length) {
      const box = styled("details", "mpc-air");
      const summary = node("summary", this.t("mpcReserve") + " · " + format.number(reserve.expected_wh, "Wh"));
      box.append(summary, this.labeledFacts([
        ["co2", format.number(reserve.ppm, "ppm")],
        ["mpcCO2Time", reserve.threshold_at ? time(reserve.threshold_at) : "—"],
        ["mpcExchange", format.number(reserve.loss_wh, "Wh")],
        ["mpcExpected", format.number(reserve.expected_wh, "Wh")],
        ["mpcNoOpening", format.percent(reserve.no_opening)],
      ]));
      if (reserve.response_source === "history") box.append(node("p", this.t("mpcLearned")));
      if (reserve.observed_only) box.append(node("p", this.t("mpcObserved")));
      const shift = zone.reserve_shift;
      if (shift) box.append(node("p", this.t("mpcShift") + " · " + time(shift.original_start)
        + " → " + time(shift.start) + " · " + format.number(shift.duration, "min")));
      for (const choice of reserve.alternatives) {
        const row = node("p");
        row.append(time(choice.start), " – ", time(choice.close), " · ", format.percent(choice.probability));
        box.append(row);
      }
      box.append(styled("p", "note", this.t("mpcStorageNote")));
      section.append(box);
    }
    this.renderScheduleCurve(section, zone, report.current?.[id]?.timeline, pulses, issue, format);
    section.append(node("h4", this.t("mpcLimits")));
    if (zone.ordinary_comfort) {
      section.append(node("p", this.t("mpcOrdinary")), this.labeledFacts([
        ["planMinGap", format.positiveAmount(zone.ordinary_comfort.min_gap_kh, "K·h")],
        ["mpcNominalError", format.positiveAmount(zone.ordinary_comfort.nominal_error_k2h, "K²·h")],
      ]), node("p", this.t("mpcWithAir")));
    }
    section.append(this.labeledFacts([
      ["planMinGap", format.positiveAmount(zone.min_gap_kh, "K·h")],
      ["mpcNominalError", format.positiveAmount(zone.nominal_error_k2h, "K²·h")],
      ["planMaxExcess", format.magnitude(zone.max_excess_k, "K")],
    ]), node("h4", this.t("planIntervals")));
    if (!pulses.length) {
      section.append(node("p", this.t("planEmpty")));
      return section;
    }
    const list = styled("ol", "mpc-pulses");
    for (const pulse of pulses) {
      const row = node("li");
      const duration = (Date.parse(pulse.end) - Date.parse(pulse.start)) / 60000;
      const prefix = Date.parse(pulse.end) > issue + 3 * hourMs ? this.t("mpcAbout") + " " : "";
      const heat = node("div", format.positiveAmount(pulse.wh, "Wh"));
      if (pulse.estimated_spread && Number.isFinite(pulse.wh)) heat.append(styled("div", "note", this.t("mpcReference")));
      row.append(node("strong", pulse.group), this.labeledFacts([
        ["mpcFrom", time(pulse.start)], ["mpcUntil", time(pulse.end)],
        ["mpcDuration", prefix + format.number(duration, "min")],
        ["mpcHeat", heat], ["mpcOff", format.temperature(pulse.off_c)],
      ], "metrics"));
      list.append(row);
    }
    section.append(styled("p", "note", this.t("mpcUncertainty")), list);
    return section;
  }

  renderScheduleCurve(section, zone, timeline, pulses, issue, format) {
    const points = (zone.points ?? []).map(([iso, ...values]) => [Date.parse(iso), ...values])
      .filter(([time]) => time >= issue).sort(([a], [b]) => a - b);
    const end = points.at(-1)?.[0];
    if (!(end > issue)) return;
    const measured = curveSeries(timeline?.measured, issue - 6 * hourMs, issue);
    const start = measured[0]?.[0] ?? issue;
    const values = points.flatMap(row => row.slice(1)).concat(measured.map(row => row[1])).filter(Number.isFinite);
    if (!values.length) return;
    const ticks = [start, (start + end) / 2, end];
    const {x, y, stage, plot, surface, vertical} = this.curveStage(values, start, issue, end, format, [], ticks);
    const legend = styled("ul", "curve-legend");
    const key = (kind, label) => {
      const item = node("li");
      item.append(styled("span", "curve-key " + kind), this.t(label));
      legend.append(item);
    };
    if (measured.some(([, value]) => Number.isFinite(value))) {
      key("measured", "curveMeasured");
      curveLine(plot, measured, "measure", x, y);
    }
    // Targets change in steps. Never interpolate across missing bounds.
    for (let i = 0; i + 1 < points.length; i++) {
      const [time, , , , low, nominal, high] = points[i];
      const right = x(points[i + 1][0]);
      if (Number.isFinite(low) && Number.isFinite(high) && low <= high) {
        plot.append(svgNode("rect", {class: "mpc-band", x: x(time), y: y(high), width: right - x(time),
          height: y(low) - y(high)}));
      } else if (Number.isFinite(low)) {
        plot.append(svgNode("line", {class: "curve-measure-line mpc-minimum", opacity: .7,
          x1: x(time), x2: right, y1: y(low), y2: y(low)}));
      } else if (Number.isFinite(high)) {
        plot.append(svgNode("line", {class: "curve-measure-line mpc-maximum", opacity: .7,
          x1: x(time), x2: right, y1: y(high), y2: y(high)}));
      }
      if (Number.isFinite(nominal)) plot.append(svgNode("line", {class: "curve-measure-line", opacity: .6,
        x1: x(time), x2: right, y1: y(nominal), y2: y(nominal), "stroke-dasharray": "2 4"}));
    }
    if (plot.querySelector(".mpc-band")) key("mpc-band", "mpcBand");
    if (plot.querySelector(".mpc-minimum")) key("maximum", "planMinimum");
    if (plot.querySelector(".mpc-maximum")) key("maximum", "planMaximum");
    for (const [index, kind, style, label] of [[1, "future", "forecast-line", "mpcBase"],
      [2, "dry", "mpc-dry", "planDry"], [3, "scenario", "scenario-line", "mpcAir"]]) {
      const line = points.map(row => [row[0], Number.isFinite(row[index]) ? row[index] : null]);
      if (!line.some(([, value]) => value !== null)) continue;
      key(style, label);
      curveLine(plot, line, kind, x, y);
    }
    for (const pulse of pulses) {
      const from = Math.max(start, Date.parse(pulse.start));
      const to = Math.min(end, Date.parse(pulse.end));
      if (to > from) plot.append(svgNode("rect", {class: "curve-event-heating", x: x(from), y: 228,
        height: 12, width: x(to) - x(from)}));
    }
    if (pulses.length) key("heating", "planIntervals");
    const guide = vertical(x(issue), "curve-guide");
    plot.append(guide);
    surface.append(plot);
    const input = styled("input", "curve-slider");
    input.type = "range";
    input.min = "0";
    const samples = [...measured.filter(([time]) => time < issue), ...points];
    input.max = String(end - start);
    input.step = "any";
    input.dataset.eventFocus = "time";
    input.setAttribute("aria-label", this.t("curveTime"));
    const detail = styled("div", "curve-selected");
    let active;
    const display = index => {
      active = index;
      const [time, base, dry, air, low, nominal, high] = samples[index];
      this.eventPreview.selected = time;
      input.value = String(time - start);
      guide.setAttribute("x1", x(time));
      guide.setAttribute("x2", x(time));
      const items = time < issue ? [["curveMeasuredPoint", format.temperature(base)]] :
        [["mpcBase", format.temperature(base)], ["planDry", format.temperature(dry)],
        ["mpcAir", format.temperature(air)], ["mpcBand", [low, nominal, high].map(format.temperature).join(" / ")]];
      detail.replaceChildren(timestamp(format.local, new Date(time).toISOString()), this.labeledFacts(items));
      input.setAttribute("aria-valuetext", [format.local.format(time), ...items.map(([name, value]) =>
        this.t(name) + " " + value)].join(" · "));
    };
    const pick = time => display(samples.reduce((best, row, index) =>
      Math.abs(time - row[0]) < Math.abs(time - samples[best][0]) ? index : best, 0));
    pick(this.eventPreview.selected ?? issue);
    input.addEventListener("input", () => pick(start + input.valueAsNumber));
    // Samples are denser near the present. Pointer position follows elapsed
    // time, while arrow keys visit each individual sample exactly once.
    input.addEventListener("keydown", event => {
      const step = {ArrowLeft: -1, ArrowDown: -1, ArrowRight: 1, ArrowUp: 1}[event.key];
      if (!step) return;
      event.preventDefault();
      display(Math.max(0, Math.min(samples.length - 1, active + step)));
    });
    surface.addEventListener("click", event => {
      const rect = surface.getBoundingClientRect();
      pick(start + (event.clientX - rect.left) / rect.width * (end - start));
    });
    stage.removeAttribute("aria-hidden");
    for (const child of stage.children) child.setAttribute("aria-hidden", "true");
    stage.append(input);
    section.append(legend, stage, detail);
  }

  renderEventForm(state, issue) {
    const clock = scheduleClock(state.timeZone);
    const form = node("form");
    const editor = details(this.t("mpcEdit"), JSON.stringify(["event", state.id]), form);
    const uniqueHour = time => clock.resolve(clock.local(time)) === null ? time + hourMs : time;
    const first = uniqueHour(issue + hourMs);
    const draft = state.draft ??= {
      start: clock.local(first), end: clock.local(uniqueHour(first + 2 * hourMs)),
      minimum_c: "19.5", nominal_c: "20", maximum_c: "20.5", grace_minutes: "30",
    };
    const dates = styled("div", "mpc-fields mpc-dates");
    const values = styled("div", "mpc-fields");
    const field = (name, label, type, min, max, step) => {
      const input = node("input");
      Object.assign(input, {name, type, required: name !== "maximum_c", disabled: !!state.pending, value: draft[name]});
      if (type === "number") Object.assign(input, {min, max, step});
      input.dataset.eventFocus = name;
      input.addEventListener("input", () => { draft[name] = input.value; });
      const wrapper = node("label", this.t(label) + (name.endsWith("_c") ? " (°C)" : ""));
      wrapper.append(input);
      (type === "number" ? values : dates).append(wrapper);
    };
    field("start", "mpcFrom", "datetime-local");
    field("end", "mpcUntil", "datetime-local");
    field("minimum_c", "planMinimum", "number", 5, 35, "any");
    field("nominal_c", "planNominal", "number", 5, 35, "any");
    field("maximum_c", "planMaximum", "number", 5, 35, "any");
    field("grace_minutes", "mpcGrace", "number", 0, 1380, 1);
    const run = node("button", this.t(state.pending ? "mpcPending" : "mpcRun"));
    run.type = "submit";
    run.dataset.eventFocus = "run";
    run.disabled = !!state.pending;
    const error = styled("p", "mpc-warning", this.t(state.error));
    error.setAttribute("role", "alert");
    const actions = styled("div", "mpc-actions");
    actions.append(run, error);
    form.append(styled("p", "note", clock.name + " · 48 h"), dates, values, actions);
    form.addEventListener("submit", async event => {
      event.preventDefault();
      if (state.pending || state !== this.eventPreview || this.saving) return;
      const start = clock.resolve(draft.start);
      const end = clock.resolve(draft.end);
      const minimum = Number(draft.minimum_c), nominal = Number(draft.nominal_c), maximum = draft.maximum_c === "" ? null : Number(draft.maximum_c);
      const grace = Number(draft.grace_minutes);
      if (start === null || end === null) state.error = "mpcClockError";
      else if (start <= Math.max(issue, Date.now()) || end <= start || end > issue + 48 * hourMs) state.error = "mpcRangeError";
      else if (minimum > nominal || (maximum !== null && nominal > maximum)) state.error = "mpcBandError";
      else if (grace * 60000 >= end - start) state.error = "mpcGraceError";
      else state.error = null;
      if (state.error) {
        error.textContent = this.t(state.error);
        return;
      }
      const preview = {zone: state.id, start: new Date(start).toISOString(), end: new Date(end).toISOString(),
        minimum_c: minimum, nominal_c: nominal, maximum_c: maximum, grace_minutes: grace};
      state.pending = preview;
      state.result = state.applied = null;
      this.render();
      try {
        const report = await this._hass.callWS({type: "thermotwin/room_forecast", preview});
        if (state !== this.eventPreview) return;
        const plan = report?.mpc;
        const weekly = this.result.mpc;
        if (usableSchedule(plan, state.id) && plan.preview === true && plan.revision === state.revision &&
            plan.revision === weekly?.revision && Date.parse(plan.as_of) >= Date.parse(weekly.as_of) &&
            Math.max(Date.parse(plan.as_of), Date.now()) < end) {
          state.result = report;
          state.applied = preview;
        } else state.error = "mpcFailed";
      } catch (failure) {
        if (state !== this.eventPreview) return;
        if (["unauthorized", "observe_only", "not_loaded"].includes(failure?.code)) {
          this.resetSession();
          this.readError = "unavailable";
        } else state.error = "mpcFailed";
      }
      state.pending = null;
      this.render();
      this.content.querySelector(state.error ? ".mpc button[type=submit]" : ".mpc-reset")?.focus({preventScroll: true});
    });
    return editor;
  }

  renderShadow(id, shadow, format) {
    const panel = details(this.t("shadow"), JSON.stringify([id, "shadow"]),
      styled("p", "note", this.t("shadowNote")));
    panel.className = "shadow-comparison";
    if (!shadow) {
      panel.append(node("p", this.t("shadowMissing")));
      return panel;
    }

    const anchor = styled("p", "time");
    anchor.append(this.t("shadowAnchor"), " · ", timestamp(format.local, shadow.anchor));
    const horizonFacts = valueFor => facts(temperatureHorizons.map(([hours]) => [
      format.number(hours, "h"), valueFor(hours),
    ]));
    const baseline = styled("div", "shadow-baseline");
    baseline.append(node("h4", this.t("shadowBaseline")),
      horizonFacts(hours => format.temperature(shadow.baseline_c[hours])));
    panel.append(anchor, baseline);

    for (const group of shadow.groups) {
      const section = node("section");
      section.append(node("h4", `${this.t("shadowGroup")} · ${group.circuits.join(", ")}`),
        styled("p", "time", `${this.t("shadowDays")} · ${format.number(group.training_days, "")}`),
        styled("p", "note", this.t("shadowValues")));
      const pulses = styled("div", "grid");
      for (const pulse of group.pulses) {
        const card = styled("div", "forecast");
        card.append(node("h5", `${format.number(pulse.minutes, "min")} · ${format.percent(1)}`),
          horizonFacts(hours => {
            const change = format.signedDifference(pulse.delta_k[hours]);
            return Number.isFinite(pulse.predicted_c?.[hours])
              ? `${change} · ${format.temperature(pulse.predicted_c[hours])}` : change;
          }));
        pulses.append(card);
      }
      section.append(pulses);
      panel.append(section);
    }
    return panel;
  }

  renderShadowJoint(plan, format, variant, selectedZone) {
    const {local, number, magnitude, positiveAmount, exactNumber} = format;
    const rolling = variant !== "joint";
    const stable = variant === "stable";
    const panel = details(this.t(`${variant}Plan`), `shadow_${variant}`,
      styled("p", "note", this.t("planNote")));
    panel.className = `shadow-${variant}`;
    if (!rolling && Object.hasOwn(this.result, "shadow_rolling")) {
      panel.append(styled("p", "note", this.t("jointIdleAlternative")));
    }
    if (!plan) {
      panel.append(node("p", this.t(`${variant}Blocked`)));
      return panel;
    }

    if (stable) {
      this.renderStability(panel, plan.stability, format);
      if (plan.stability.hour_comparison) {
        this.renderStabilityHour(panel, plan.stability.hour_comparison, plan.next_start, format);
      }
    }
    if (rolling) {
      const state = [
        ["rollingCalculated", timestamp(local, plan.calculated_at)],
        ["rollingNextStart", timestamp(local, plan.next_start)],
        ["rollingPump", this.t(plan.pump_running ? "rollingPumpRequested" : "rollingPumpNotRequested")],
        ["rollingWeather", `${number(plan.weather_hours, "")} / 24`],
      ];
      if (plan.weather_hours > 0 && plan.weather_hours < 24 && plan.missing_weather_hours?.length) {
        state.push(["rollingWeatherGaps", plan.missing_weather_hours.map(hour => `+${number(hour, "h")}`).join(", ")]);
      }
      panel.append(this.labeledFacts(state));
      if (plan.weather_hours < 24) panel.append(styled("p", "note", this.t("rollingWeatherFallback")));
    }
    const estimated = (value, unit, format) => Number.isFinite(value) ? format(value, unit) : this.t("unknown");
    const flowFormat = Number.isFinite(plan.max_flow_lph) ? exactNumber : positiveAmount;
    const flow = value => estimated(value, "L/h", flowFormat);
    const limit = (value, unit) => value === null ? this.t("jointNoLimit") : exactNumber(value, unit);
    panel.append(this.labeledFacts([
      ["planAnchor", timestamp(local, plan.anchor)],
      ["jointPump", number(plan.pump_minutes, "min")],
      [rolling ? "rollingIndependent" : "jointIndependent", number(plan.independent_minutes, "min")],
      [rolling ? "rollingBlocks" : "jointStarts", number(plan.starts, "")],
      ["jointParallel", number(plan.parallel_minutes, "min")],
      ["jointPeakFlow", flow(plan.peak_lph)],
      ["jointVolume", estimated(plan.volume_l, "L", positiveAmount)],
      ["jointFlowLimit", limit(plan.max_flow_lph, "L/h")],
      ["jointGroupLimit", limit(plan.max_groups, "")],
    ]));
    if (rolling) panel.append(styled("p", "note", this.t("rollingBlocksNote")));
    panel.append(styled("p", "note", this.t(stable ? "stableFlowBasis" : "jointFlowBasis")));
    if (plan.blocked_groups.length) {
      panel.append(styled("p", "note", `${this.t("jointBlockedGroups")} · ${plan.blocked_groups.join(", ")}`));
    }
    const groupFlows = Object.entries(plan.group_flow_lph ?? {});
    if (groupFlows.length) {
      panel.append(node("h4", this.t("jointGroupFlows")), styled("p", "note", this.t("jointGroupFlowsBasis")),
        facts(groupFlows.map(([group, value]) => [group, flow(value)])));
    }
    panel.append(node("h4", this.t("planIntervals")));
    if (plan.intervals.length) {
      const intervals = styled("ul", "plan-intervals");
      for (const {start, end, groups, flow_lph} of plan.intervals) {
        const interval = node("li");
        interval.append(timestamp(local, start), " – ", timestamp(local, end), node("br"),
          groups.join(", "), " · ", `${this.t("jointFlow")} · ${flow(flow_lph)}`);
        intervals.append(interval);
      }
      panel.append(intervals);
    } else {
      panel.append(styled("p", "note", this.t("planEmpty")));
    }

    const zones = styled("div", "grid");
    for (const [id, zone] of Object.entries(plan.zones)) {
      if (selectedZone && id !== selectedZone) continue;
      const card = styled("section", "forecast joint-zone");
      const name = Object.hasOwn(this.result.current ?? {}, id) ? this.result.current[id].name : null;
      card.append(node("h5", name ?? id));
      if (rolling) this.renderRollingZone(card, zone, format);
      const outcome = [
        ["jointMinutes", number(zone.minutes, "min")],
        ["jointMinGap", magnitude(zone.min_gap_kh, "K·h")],
        ["jointNominalGap", magnitude(zone.nominal_gap_kh, "K·h")],
        ["jointTailPeak", magnitude(zone.peak_tail_k, "K")],
        ["jointTailAt", timestamp(local, zone.peak_tail_at)],
        ["jointTailExcess", magnitude(zone.tail_excess_k, "K")],
      ];
      if (stable) outcome.splice(1, 0, ["stableEffectiveMinutes", positiveAmount(zone.effective_minutes, "min")]);
      card.append(this.labeledFacts(outcome));
      this.renderTimeline(card, [id, variant], zone, format);
      if (rolling && zone.return_feedback) this.renderReturnFeedback(card, zone, format);
      if (rolling && zone.shared_ventilation) this.renderSharedAiring(card, zone.shared_ventilation, format);
      if (rolling && zone.presence) this.renderPresence(card, zone.presence, format);
      if (rolling && zone.slab_feedback) this.renderSlabFeedback(card, zone, format);
      if (stable && zone.recovery) this.renderStabilityRecovery(card, zone.recovery, format);
      if (stable && zone.floor_reserve) {
        this.renderStabilityFloor(card, zone.floor_reserve, format, plan.stability.manual_ventilation === true);
      }
      zones.append(card);
    }
    if (zones.childElementCount) {
      panel.append(node("h4", this.t("jointZones")),
        styled("p", "note", this.t(rolling ? "rollingTailBasis" : "jointTailBasis")), zones);
    }
    return panel;
  }

  renderStability(panel, stability, {number, exactNumber, positiveAmount}) {
    const settings = [
      ["stableMinimumRun", number(stability.minimum_run_minutes, "min")],
      ["stableMinimumPause", number(stability.minimum_pause_minutes, "min")],
      ["stableOpening", number(stability.opening_minutes, "min")],
      ["stableClosing", number(stability.closing_minutes, "min")],
      ["stableTolerance", exactNumber(stability.switch_tolerance_k, "K")],
    ];
    if (stability.previous_used) {
      settings.push(
        ["stablePreviousGroups", stability.previous_groups.join(", ") || this.t("rollingNoGroups")],
        ["stableRevised", this.t(stability.revised ? "planYes" : "planNo")],
      );
    }
    const showRecovery = Number.isFinite(stability.ventilation_recovery_minutes);
    if (showRecovery) settings.push(["stableRecoveryMinutes", number(stability.ventilation_recovery_minutes, "min")]);
    panel.append(styled("p", "note", this.t("stableBasis")), this.labeledFacts(settings));
    if (showRecovery) panel.append(styled("p", "note", this.t("stableRecoveryBasis")));
    if (stability.manual_ventilation === true) {
      panel.append(styled("p", "note", this.t("stableManualVentilation")));
    }
    if (stability.bridge_minutes > 0) {
      panel.append(this.labeledFacts([["stableBridge", positiveAmount(stability.bridge_minutes, "min")]]),
        styled("p", "note", this.t("stableBridgeNote")));
    }
    if (!stability.previous_used) panel.append(styled("p", "note", this.t("stableNoPrevious")));
    if (stability.unmet_run_groups.length) {
      panel.append(styled("p", "note", `${this.t("stableUnmetRun")} · ${stability.unmet_run_groups.join(", ")}`));
    }
    if (stability.pump_run_interrupted) panel.append(styled("p", "note", this.t("stablePumpInterrupted")));
    panel.append(styled("p", "note", this.t("stableComparison")), this.labeledFacts([
      ["stableValveStarts", number(stability.valve_starts, "")],
      ["stableReferencePump", number(stability.reference_pump_minutes, "min")],
      ["stableReferenceStarts", number(stability.reference_starts, "")],
      ["stableReferenceValveStarts", number(stability.reference_valve_starts, "")],
    ]), styled("p", "note", this.t("stableValveBlocksNote")));
  }

  renderStabilityRecovery(card, recovery, {local, magnitude}) {
    const status = {
      open: "stableRecoveryOpen", unknown: "stableRecoveryUnknown",
      observed: "stableRecoveryObserved", expected: "stableRecoveryExpected",
    };
    const estimate = (value, unit) => Number.isFinite(value) ? magnitude(value, unit) : this.t("unknown");
    const rows = [["stableRecoveryStatus", this.t(status[recovery.status] ?? "stableRecoveryUnknown")]];
    if (recovery.deadline) rows.push(["stableRecoveryDeadline", timestamp(local, recovery.deadline)]);
    if (recovery.deadline || Number.isFinite(recovery.gap_k)) {
      rows.push(["stableRecoveryGap", estimate(recovery.gap_k, "K")]);
    }
    rows.push(["stableRecoveryAllowed", estimate(recovery.allowed_kh, "K·h")]);
    card.append(this.labeledFacts(rows));
  }

  renderStabilityHour(panel, comparison, nextStart, {local, number}) {
    const section = styled("section", "stable-hour");
    section.append(node("h4", this.t("stableHour")));
    if (comparison.compared > 0) {
      section.append(this.labeledFacts([
        ["stableHourCompared", `${number(comparison.compared, "")} / 4`],
        ["stableHourPumpBefore", number(comparison.before_changes, "")],
        ["stableHourPumpAfter", number(comparison.pump_changes, "")],
        ["stableHourGroupsAfter", number(comparison.group_changes, "")],
      ]));
    } else {
      section.append(styled("p", "note", this.t("stableHourNoPrevious")));
    }
    section.append(styled("p", "note", this.t("stableHourBasis")));
    const pumpRequest = (value, missing) => {
      if (typeof value !== "boolean") return this.t(missing);
      return this.t(value ? "rollingPumpRequested" : "rollingPumpNotRequested");
    };
    const slots = styled("ul", "plan-intervals");
    const start = Date.parse(nextStart);
    for (let index = 0; index < 4; index += 1) {
      const interval = node("li");
      const time = Number.isFinite(start) ? new Date(start + index * 15 * 60 * 1000).toISOString() : null;
      interval.append(timestamp(local, time), node("br"),
        pumpRequest(comparison.previous_slots?.[index], "stableHourSlotMissing"), " → ",
        pumpRequest(comparison.pump_slots?.[index], "unknown"));
      slots.append(interval);
    }
    section.append(slots);
    panel.append(section);
  }

  renderStabilityFloor(card, reserve, {local, magnitude, positiveAmount, signedDifference, percent}, manualVentilation) {
    const status = {
      expected: manualVentilation ? "stableFloorManualExpected" : "stableFloorExpected",
      due: manualVentilation ? "stableFloorManualDue" : "stableFloorDue",
      insufficient_data: "stableFloorInsufficient", open: "stableFloorOpen", none: "stableFloorNone",
    };
    const section = styled("section", "stable-floor");
    const estimate = value => Number.isFinite(value) ? magnitude(value, "K") : this.t("unknown");
    const label = reserve.manual_scenario?.status === "away" ? "sharedAway" : status[reserve.status] ?? "unknown";
    section.append(node("h6", this.t("stableFloor")), styled("p", "note", this.t(label)));
    if (reserve.manual_scenario?.status === "expected") {
      section.append(styled("p", "note", this.t("sharedPreview")));
    }
    if (reserve.status === "expected") {
      const rows = [
        [manualVentilation ? "stableFloorManualOpening" : "stableFloorOpening", timestamp(local, reserve.opening)],
        ["stableFloorDeadline", timestamp(local, reserve.deadline)],
        ["stableFloorStored", positiveAmount(reserve.stored_wh_m2, "Wh/m²")],
        ["stableFloorEffect", Number.isFinite(reserve.stored_effect_k)
          ? signedDifference(reserve.stored_effect_k) : this.t("unknown")],
        ["stableFloorMinutes", positiveAmount(reserve.preheat_minutes, "min")],
        ["stableFloorBefore", estimate(reserve.gap_before_k)],
        ["stableFloorAfter", estimate(reserve.gap_after_k)],
        ["stableFloorFinal", estimate(reserve.gap_final_k)],
      ];
      if (Number.isFinite(reserve.probability) && reserve.probability >= 0 && reserve.probability <= 1) {
        rows.push([reserve.manual_scenario ? "sharedProbability" : "stableFloorProbability", percent(reserve.probability)]);
      }
      section.append(this.labeledFacts(rows), styled("p", "note", this.t("stableFloorBasis")));
    }
    card.append(section);
  }

  renderReturnFeedback(card, zone, format) {
    let showPeriod = false;
    for (const [group, feedback] of Object.entries(zone.return_feedback)) {
      const history = Number.isFinite(feedback.observed_minutes) && feedback.observed_minutes > 0;
      if (!history && !zone.active_groups.includes(group)) continue;
      const section = styled("section", "return-feedback");
      section.append(node("h6", `${this.t("returnFeedback")} · ${group}`),
        styled("p", "note", this.t(`return_${feedback.status}`) ?? this.t("unknown")));
      const rows = [];
      for (const [key, value, display] of [
        ["returnMinimum", feedback.minimum_c, format.temperature],
        ["returnRise", feedback.rise_k, format.difference],
        ["returnOffset", feedback.start_offset_k, format.signedDifference],
        ["returnSpread", feedback.spread_k, format.difference],
      ]) {
        if (Number.isFinite(value)) rows.push([key, display(value)]);
      }
      if (history) {
        showPeriod = true;
        rows.push(["returnMinutes", format.positiveAmount(feedback.observed_minutes, "min")],
          ["returnHeat", format.positiveAmount(feedback.estimated_wh, "Wh")],
          ["returnAdjustment", format.signedAmount(feedback.adjustment_wh, "Wh")]);
      }
      if (rows.length) section.append(this.labeledFacts(rows));
      card.append(section);
    }
    if (showPeriod) card.append(styled("p", "note", this.t("returnPeriod")));
  }

  renderSlabFeedback(card, zone, {local, number, positiveAmount, signedDifference, signedAmount}) {
    for (const [group, feedback] of Object.entries(zone.slab_feedback)) {
      const section = styled("section", "slab-feedback");
      const estimated = feedback.status === "estimated";
      section.append(node("h6", `${this.t("slabFeedback")} · ${group}`),
        styled("p", "note", this.t(estimated ? "slabEstimate" : "slabUnavailable")));
      if (estimated) {
        section.append(this.labeledFacts([
          ["slabStart", timestamp(local, feedback.started_at)],
          ["slabAge", positiveAmount(feedback.age_minutes, "min")],
          ["returnOffset", signedDifference(feedback.offset_k)],
          ["slabEstimated", positiveAmount(feedback.estimated_wh, "Wh")],
          ["slabPrior", positiveAmount(feedback.prior_wh, "Wh")],
          ["slabResidual", signedAmount(feedback.residual_wh, "Wh")],
        ]));
      }
      const reference = zone.cold_reference?.[group];
      if (reference?.status === "learned" || reference?.status === "fixed") {
        const rows = [];
        if (Number.isFinite(reference.reference_k)) {
          rows.push([reference.status === "learned" ? "coldLearned" : "coldFixed", signedDifference(reference.reference_k)]);
        }
        if (Number.isInteger(reference.count)) rows.push(["coldCount", number(reference.count, "")]);
        if (Number.isInteger(reference.bridged_count) && reference.bridged_count > 0) {
          rows.push(["coldBridged", number(reference.bridged_count, "")]);
        }
        if (reference.last_at) rows.push(["coldLast", timestamp(local, reference.last_at)]);
        if (rows.length) section.append(this.labeledFacts(rows));
      }
      card.append(section);
    }
  }

  renderSharedAiring(card, event, {local, number, positiveAmount, magnitude, signedDifference}) {
    const section = styled("section", "shared-airing");
    section.append(node("h6", this.t(event.status === "open" ? "sharedOpen" : "sharedRecovery")));
    const rows = [
      ["sharedZones", number(event.zones, "")],
      ["sharedMinutes", positiveAmount(event.overlap_minutes, "min")],
    ];
    if (event.closed_at) rows.push(["sharedClosed", timestamp(local, event.closed_at)]);
    if (Number.isFinite(event.residual_k)) {
      rows.push(["sharedResidual", magnitude(event.residual_k, "K")],
        ["sharedDelta", [0, 1].map(i => Number.isFinite(event.delta_k?.[i])
          ? signedDifference(event.delta_k[i] || 0) : this.t("unknown")).join(" / ")]);
    } else {
      section.append(styled("p", "note", this.t("sharedNoSample")));
    }
    section.append(this.labeledFacts(rows));
    card.append(section);
  }

  renderPresence(card, activity, {positiveAmount, signedDifference}) {
    const section = styled("section", "presence-effect");
    section.append(node("h6", this.t("activity")));
    const labels = new Map([["home", "activityHome"], ["visit", "activityVisit"],
      ["vacation", "activityAway"], ["unclear", "activityUnclear"]]);
    const rows = [["activityState", this.t(labels.get(activity.occupancy) ?? "unknown")]];
    if (Number.isFinite(activity.active_minutes)) rows.push(["activityZone", positiveAmount(activity.active_minutes, "min")]);
    if (Number.isFinite(activity.shared_minutes)) rows.push(["activityTotal", positiveAmount(activity.shared_minutes, "min")]);
    if (activity.status === "available") {
      const differences = [1, 3, 6, 12, 24].map(h => activity.delta_k?.[h]);
      rows.push(["activityDelta", differences.map(d => Number.isFinite(d) ? signedDifference(d || 0) : this.t("unknown")).join(" / ")]);
    } else {
      section.append(styled("p", "note", this.t(activity.status === "conflict" ? "activityConflict" : "activityMissing")));
    }
    section.append(this.labeledFacts(rows));
    card.append(section);
  }

  renderRollingZone(card, zone, {positiveAmount, signedDifference}) {
    const windowState = {open: "air_open", recovery: "recovery", closed: "rollingWindowClosed"};
    const ventilation = {
      due: "air_due", expected: "air_expected", below: "air_below", unknown: "air_unknown",
      unquantified: "planAirUnquantified", open: "air_open",
    };
    const groupNames = groups => groups.length ? groups.join(", ") : this.t("rollingNoGroups");
    card.append(this.labeledFacts([
      ["rollingActiveGroups", groupNames(zone.active_groups)],
      ["rollingNextGroups", groupNames(zone.next_groups)],
      ["rollingWindow", this.t(windowState[zone.window] ?? "unknown")],
      ["ventilation", this.t(ventilation[zone.ventilation] ?? "air_unknown")],
      ["rollingSlab", positiveAmount(zone.slab_wh_m2, "Wh/m²")],
      ["rollingWeatherDelta", signedDifference(zone.weather_delta_24_k)],
    ]));
    if (zone.window === "open") card.append(styled("p", "note", this.t("rollingPaused")));
  }

  renderTimeline(container, scope, plan, format) {
    if (!plan.timeline?.length) return;
    const block = details(this.t("planTimeline"), JSON.stringify([...scope, "timeline"]),
      styled("p", "note", this.t("timelineMethod")));
    block.className = "target-timeline";
    for (const row of plan.timeline) {
      const source = {weekly: "weeklySource", manual: "manualSource", signal: "signalSource"};
      const label = node("p", this.t(source[row.source] ?? "weeklySource") + " · ");
      label.append(timestamp(format.local, row.start), " – ", timestamp(format.local, row.end));
      block.append(label, this.labeledFacts([
        ["planMinimum", format.temperature(row.minimum_c)], ["planNominal", format.temperature(row.nominal_c)],
        ["planMaximum", format.temperature(row.maximum_c)],
        ["planNominalDue", this.t(row.nominal_due ? "planYes" : "planNo")],
        ["planMinGap", format.magnitude(row.min_gap_k, "K")],
        ["planNominalGap", format.magnitude(row.nominal_gap_k, "K")],
        ["planMaxExcess", format.magnitude(row.max_excess_k, "K")],
      ]));
    }
    container.append(block);
  }

  renderShadowPlan(id, plan) {
    const panel = details(this.t("shadowPlan"), JSON.stringify([id, "shadow_plan"]),
      styled("p", "note", this.t("planNote")));
    panel.className = "shadow-plan";
    if (!plan) {
      panel.append(node("p", this.t("planBlocked")));
      return panel;
    }
    if (Object.hasOwn(this.result, "shadow_joint")) {
      panel.append(styled("p", "note", this.t("jointIndividualNote")));
    }

    let format;
    try {
      format = formats(this.language(), plan.timezone);
    } catch (error) {
      if (!(error instanceof RangeError)) throw error;
      format = formats(this.language(), "UTC");
      panel.append(styled("p", "note", this.t("planTimezoneFallback")));
    }
    const ventilation = {
      unknown: "planAirUnknown", below: "air_below", due: "air_due",
      expected: "air_expected", unquantified: "planAirUnquantified",
    };
    const overview = [
      ["planAnchor", timestamp(format.local, plan.anchor)],
      ["planTimezone", plan.timezone],
      ["ventilation", this.t(ventilation[plan.ventilation] ?? "planAirUnknown")],
    ];
    if (plan.opening_at) overview.push(["planOpening", timestamp(format.local, plan.opening_at)]);
    if (Number.isFinite(plan.loss_wh)) overview.push(["loss", format.number(plan.loss_wh, "Wh")]);
    panel.append(this.labeledFacts(overview), styled("p", "note", this.t("planLimits")),
      node("h4", this.t("planIntervals")));
    if (plan.intervals.length) {
      const intervals = styled("ul", "plan-intervals");
      for (const {group, start, end} of plan.intervals) {
        const interval = node("li", `${this.t("shadowGroup")} · ${group} · `);
        interval.append(timestamp(format.local, start), " – ", timestamp(format.local, end));
        intervals.append(interval);
      }
      panel.append(intervals);
    } else {
      panel.append(styled("p", "note", this.t("planEmpty")));
    }

    this.renderTimeline(panel, [id, "individual"], plan, format);
    const hours = styled("div", "grid plan-hours");
    hours.tabIndex = 0;
    hours.setAttribute("role", "region");
    hours.setAttribute("aria-label", this.t("planHours"));
    hours.append(...plan.rows.map(row => this.renderShadowPlanHour(row, format)));
    panel.append(node("h4", this.t("planHours")), styled("p", "note", this.t("planBasis")),
      styled("p", "note", this.t("planConflictsBasis")), hours);
    return panel;
  }

  renderShadowPlanHour(row, {local, temperature, magnitude}) {
    const hour = styled("div", "forecast plan-hour");
    const end = node("h5");
    end.append(timestamp(local, row.end));
    hour.append(end, this.labeledFacts([
      ["planBaseline", temperature(row.baseline_c)],
      ["planDry", temperature(row.dry_c)],
      ["planVented", temperature(row.vented_c)],
    ]), node("h5", this.t("planBand")), this.labeledFacts([
      ["planMinimum", temperature(row.minimum_c)],
      ["planNominal", temperature(row.nominal_c)],
      ["planMaximum", temperature(row.maximum_c)],
      ["planNominalDue", this.t(row.nominal_due ? "planYes" : "planNo")],
    ]), node("h5", this.t("planConflicts")), this.labeledFacts([
      ["planMinGap", magnitude(row.min_gap_k, "K")],
      ["planNominalGap", magnitude(row.nominal_gap_k, "K")],
      ["planMaxExcess", magnitude(row.max_excess_k, "K")],
    ]));
    return hour;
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
    for (const code of ["reduced", "recorder_mean", "recorder_held", "recorder_raw",
      "indoor_backup", "indoor_backup_history", "indoor_uncertain"]) {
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
      const label = this.t(horizonLabels.get(point.horizon));
      const key = [id, point.horizon, point.target_start, point.issued_at];
      item.append(node("strong", `${label} · ${format.temperature(point.predicted)}`),
        this.forecastTimes(point, format), this.observation(point, format), ...this.forecastDetails(point, format, key));
      list.append(item);
    }
    return details(this.t("history"), JSON.stringify([id, "history"]), list);
  }

  renderLegacy({date, local, temperature}, rows = this.result.rows, into = this.content) {
    for (const {name, hours} of groups(rows).values()) {
      const recorded = new Set([...hours.values()].flatMap(points => [...points.keys()]));
      const horizons = temperatureHorizons.filter(([horizon]) => horizon <= 3 || recorded.has(horizon));
      const table = node("table");
      table.setAttribute("aria-label", name);
      const heading = node("thead");
      const labels = node("tr");
      for (const key of ["hour", ...horizons.map(([, label]) => label), "actual"]) {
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
        for (const [horizon] of horizons) {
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
