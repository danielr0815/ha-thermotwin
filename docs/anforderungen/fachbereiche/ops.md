# Einrichtung, Bedienoberfläche und Schnittstellen

Diese Datei dokumentiert die Anforderungen des Zielvertrags 1.1. Die Abnahmekriterien beschreiben die vorgesehenen Nachweise für diesen Zielstand.

## SET-01 · Geführte Anlagenzuordnung

```yaml
area: OPS
chapter: 17
origin: S
scope: Installation und physische Prüfung
status: Zielvertrag
```

Der Setupassistent MUSS zuerst Räume, Komfortzonen, Kreise, gekoppelte Aktoren, Pumpe, Sensoren und manuelle Vorlauftemperatur erfassen. HA-Metadaten und Historie liefern Vorschläge. Der Nutzer prüft physische Zuordnungen und trägt Komfortprogramme ein.

**Abnahme** Der Assistent schlägt aus HA-Metadaten und Historie alle erforderlichen Anlagenobjekte vor. Er verlangt Prüfung der physischen Zuordnung und Eingabe der Programme.

## SET-02 · Installierbares Konfigurationsprofil

```yaml
area: OPS
chapter: 17
origin: S
scope: Startkonfiguration und Fähigkeitsprüfung
status: Zielvertrag
```

Der Entwickler hinterlegt ein installierbares Profil ohne echte Zugangsdaten. Es trennt unveränderliche Topologie, lernbare Parameter, Bedienpräferenzen und Anlagenlimits. Ein unbekannter Wert wird als offen dargestellt. Ein kritischer fehlender Wert blockiert nur die betroffene Funktion.

**Abnahme** Das Profil lässt sich ohne echte Zugangsdaten importieren und trennt Topologie, Lernparameter, Bedienpräferenzen und Anlagenlimits. Ein offener kritischer Wert sperrt nur die abhängige Fähigkeit.

## SET-03 · Aktorfreier Erstfit

```yaml
area: OPS
chapter: 17
origin: S
scope: Historienprüfung und initiale Modellauswahl
status: Zielvertrag
```

Historienprüfung und erster Modellfit erfolgen ohne Aktorbefehle. Als Referenzdaten werden mindestens zwei verschiedene Heiz- und Abkühlphasen gesucht. Datenmangel erzwingt keine künstliche Freigabe, sondern einen klar benannten einfachen Startbetrieb oder weitere Messung.

**Abnahme** Historienprüfung und Erstfit erzeugen keine Aktoraufrufe und suchen mindestens zwei unterschiedliche Heiz- und Abkühlphasen. Bei Datenmangel wird ein einfacherer zulässiger Start oder zusätzliche Messung ausgewiesen.

## SET-04 · Geführter Aktortest

```yaml
area: OPS
chapter: 17
origin: S
scope: Reale Inbetriebnahmeprüfung
status: Zielvertrag
```

Ein geführter Aktortest prüft Pumpen-Aus, Ventilzuordnung, logische Polarität, Befehlslatenzen und die Möglichkeit eines sicheren Durchflusswegs. Öffnungs-/Schließzeiten werden als konservative Intervalle erfasst. Jeder Versuch ist im Ereignisprotokoll markiert.

**Abnahme** Das Prüfprotokoll weist Pumpen-Aus, Zuordnung, Polarität, Befehlslatenzen und sicheren Durchflussweg je Versuch aus. Öffnungs- und Schließzeiten sind konservative Intervalle.

## SET-05 · Begrenzter Lernversuchsmodus

```yaml
area: OPS
chapter: 17
origin: S
scope: Aktive Experimente mit Freigabe
status: Zielvertrag
```

Lernversuche werden als eigener Modus konfiguriert: freigegebene Räume und Zeitfenster, zulässiges Komfortband, maximale Pulsdauer, tägliches Versuchslimit und sofortiger Abbruch bei Bewohnerwunsch. Ohne aktivierten Versuchsmodus erfolgt ausschließlich passives Lernen.

**Abnahme** Ohne Opt-in verursacht Lernen keine Aktorbefehle. Mit Opt-in prüft der Versuch Raum, Zeitfenster, Komfort, Pulsdauer und Tageslimit. Bewohnerabbruch beendet ihn sofort sicher.

## SET-06 · Identifizierbare Heizversuche

```yaml
area: OPS
chapter: 17
origin: S
scope: Auslegung aktiver Anregung
status: Zielvertrag
```

Gezielte Versuche verändern möglichst eine Aktorgruppe bei konstantem manuellem Vorlauf. Ein Heizimpuls wird von einer ausreichend langen Beobachtungs-/Abkühlphase begleitet. Die Dauer wird aus dem bisherigen Modell und den Grenzen geplant. Keine universelle feste Versuchsdauer für jedes Gebäude.

**Abnahme** Ein Versuch ändert möglichst nur eine Gruppe bei konstantem manuellen Vorlauf und enthält eine modellgestützte Beobachtungs-/Abkühlphase innerhalb der Grenzen.

## SET-07 · Dokumentierte Übergabe an die aktive Steuerung

```yaml
area: OPS
chapter: 17
origin: S
scope: Reale Übernahme aus READY
status: Zielvertrag
```

Vor Übernahme werden die alte Automation als deaktiviert, die neuen Aktorbindungen als korrekt und der Ausfalltest als bestanden dokumentiert. Erst dann wechselt die neue Integration von READY nach CONTROL oder FALLBACK. Dieser Schritt ist eine spätere reale Inbetriebnahme, keine Handlung dieses Dokuments.

Nach bestandener Software- und Hardwareprüfung umfasst der prädiktive Gebäudepilot mindestens zwei Wochen in ausgewählten Räumen. Er prüft erkennbare Störungen und softwareverursachte Anlagenlimitverletzungen und erfasst Komfort als Gradstunden und Dauer außerhalb der Bänder. Vergleich mit dem bisherigen Betrieb nutzt vergleichbare Zeiträume. Einsparung setzt ausreichende Energieablesungen voraus.

**Abnahme** Fehlender Nachweis der deaktivierten Altsteuerung, korrekter Zuordnung oder bestandener Ausfallprüfung verhindert den Übergang. Der vollständige Nachweis ermöglicht CONTROL oder FALLBACK. Das Pilotprotokoll umfasst mindestens zwei Wochen, behandelt Störungen, dokumentiert Komfortgradstunden und schließt eine Einsparfreigabe ohne ausreichende Zählerwerte aus.

## API-01 · Versionierte lokale JSON-API

```yaml
area: OPS
chapter: 24
origin: S
scope: Anfrageformat und Einheiten
status: Gruppe
```

Die Verpflichtungen sind in REQ-OPS-0100, REQ-OPS-0101, REQ-OPS-0102, REQ-OPS-0103 einzeln beschrieben.

**Abnahme** Die Einzelabnahmen von REQ-OPS-0100, REQ-OPS-0101, REQ-OPS-0102, REQ-OPS-0103 sind erforderlich.

## REQ-OPS-0100 · Version, Anfrageidentität und Werteformat

```yaml
area: OPS
chapter: 24
origin: S
scope: Anfrageformat und Einheiten
status: Zielvertrag
parent: API-01
```

Der Dienst stellt eine lokale versionierte JSON-API bereit. Jede Anfrage enthält api_version, installation_id, config_version und request_id. Zeitpunkte werden nach RFC 3339 in UTC dargestellt, Einheiten explizit übermittelt und Zahlen müssen endlich sein.

**Abnahme** Ein gültiger Aufruf wird angenommen. Falsche Versions- oder Identitätsangabe, fehlende Einheiten, NaN, Unendlichkeit und unzulässige Zeitdarstellung liefern getrennte Fehler.

## REQ-OPS-0101 · Dienststatus und Beobachtungsannahme

```yaml
area: OPS
chapter: 24
origin: S
scope: Anfrageformat und Einheiten
status: Zielvertrag
parent: API-01
```

Der Zielvertrag beschreibt GET /v1/health ohne vertrauliche Messdaten und POST /v1/observations für normalisierte Messdaten mit idempotenter event_id und Rückgabe angenommener beziehungsweise abgewiesener IDs.

**Abnahme** Der Status enthält Dienst-, API- und Modellversion sowie Fähigkeiten ohne vertrauliche Daten. Ein Batch mit neuer, doppelter und ungültiger event_id wird differenziert quittiert.

## REQ-OPS-0102 · Konfiguration und Plananfrage

```yaml
area: OPS
chapter: 24
origin: S
scope: Anfrageformat und Einheiten
status: Zielvertrag
parent: API-01
```

Der Zielvertrag beschreibt PUT /v1/config mit erwarteter alter Version für atomare Konfigurationswechsel und POST /v1/plan mit aktuellem Snapshot, Zustandszeit, Zielen und Verriegelungen als Quelle eines befristeten Plans samt Prognosen.

**Abnahme** Eine konkurrierende Änderungsrevision liefert Konflikt. Ein gültiger Planaufruf hat befristete Antwort und Prognose, eine verletzte Verriegelung führt nicht zu Aktorabsichten, die sie umgehen.

## REQ-OPS-0103 · Trainingsaufträge und Modellwechsel

```yaml
area: OPS
chapter: 24
origin: S
scope: Anfrageformat und Einheiten
status: Zielvertrag
parent: API-01
```

Der Zielvertrag beschreibt POST /v1/training/jobs sowie GET /v1/training/jobs/{id} für Hintergrundfit und Status. POST /v1/models/{id}/promote setzt bestandene Freigabekriterien voraus. POST /v1/models/{id}/rollback setzt eine kompatible Topologie voraus.

**Abnahme** Der Trainingsauftrag liefert eine ID, sein Status Fehler, Fortschritt, Qualitätsbericht oder Kandidat. Die Planung bleibt verfügbar. Ein ungeprüfter Kandidat und ein inkompatibler Rollback werden abgewiesen.

## API-02 · Vollständiger und zeitgültiger Plan

```yaml
area: OPS
chapter: 24
origin: S
scope: Planaustausch mit der Integration
status: Zielvertrag
```

Ein Plan enthält plan_id, generated_at, accepted_before, config_version, model_version, input_watermark, cycle_anchor_utc, actuator_steps, requested_duty, feasible_duty, predicted_room_temperatures und reasons. Die Integration verwirft Pläne mit unpassender Version oder zu altem Datenstand.

**Abnahme** Planexport enthält jedes genannte Feld. Abweichende Konfigurationsversion, abgelaufene Annahmefrist oder alter Datenstand führen zur Ablehnung vor Aktorausgabe.

## API-03 · Aktorabsichten auf logischen IDs

```yaml
area: OPS
chapter: 24
origin: S
scope: Planbasierte Befehlsgrenze
status: Zielvertrag
```

actuator_steps sind Absichten auf logischen IDs mit frühestem/spätestem Zeitpunkt, Voraussetzungen und Zielzustand. Der Dienst erhält keine frei ausführbaren HA-Aktionsnamen. Nur der lokal geprüfte Aktoradapter übersetzt gültige Schritte in freigegebene Aktionen.

**Abnahme** Ein zulässiger Schritt enthält logische ID, Zeitfenster, Voraussetzung und Zielzustand. Ein frei gewählter HA-Aktionsname wird abgewiesen. Nur der qualifizierte Adapter löst den tatsächlichen Aufruf aus.

## API-04 · Authentifizierter Dienst und geheime Zugangsdaten

```yaml
area: OPS
chapter: 24
origin: S
scope: Lokale Schnittstelle und Diagnoseexport
status: Zielvertrag
```

Authentifizierung erfolgt per lokalem Geheimnis oder geeigneter HA-App-Authentifizierung. Geheimnisse stehen weder in Diagnoseexporten noch in Modellständen. Netzübertragung außerhalb eines vertrauenswürdigen lokalen Kanals erfordert verschlüsselte Verbindung.

**Abnahme** Unbefugter Zugriff wird verweigert. Export und Modellpersistenz enthalten keine Geheimnisse. Außerhalb eines vertrauenswürdigen lokalen Kanals wird nur verschlüsselt übertragen.

## API-05 · Versionskonflikte und Auftragsabbruch

```yaml
area: OPS
chapter: 24
origin: S
scope: Änderungs- und Auftrags-API
status: Zielvertrag
```

Konfigurationsänderungen nutzen Versionsprüfung. Bei Konflikt wird nicht still überschrieben. Datenimport- und Trainingaufträge sind abbrechbar. Ein Abbruch verändert das aktive Modell nicht. Fehler liefern code, message, retryable und affected_ids.

**Abnahme** Eine veraltete Konfigurationsrevision führt zur Konfliktantwort. Abbruch von Import oder Training ändert kein aktives Modell. Die Antwort enthält Fehlercode, Nachricht, Wiederholbarkeit und betroffene IDs.

## UI-01 · Einrichtung über Home Assistant

```yaml
area: OPS
chapter: 25
origin: S
scope: Konfigurationsdialog und Datensicherung
status: Zielvertrag
```

Die Integration wird über einen HA-Konfigurationsdialog eingerichtet. Nutzer ordnen vorhandene Entitäten zu, wählen Programme und sehen fehlende Voraussetzungen. Normale Bedienung erfordert keine YAML-Bearbeitung. Ein vollständiger JSON-Export/-Import bleibt für Sicherung und externe Umsetzung verfügbar.

**Abnahme** Eine neue Installation bindet Entitäten und Programme vollständig im Dialog, der fehlende Voraussetzungen anzeigt. JSON-Export lässt sich als vollständige Konfiguration wieder importieren.

## UI-02 · Entitäten und Aktionen

```yaml
area: OPS
chapter: 25
origin: S
scope: HA-Bedienoberfläche
status: Zielvertrag
```

Mindestens vorhanden sind select für aktives Raumprogramm und Pumpenmodus, sensor/binary_sensor für Zustände und Messungen sowie Actions für create_override, cancel_override, set_manual_supply, set_operating_mode und request_training. Ein optionales climate-Frontend muss die Bedeutung des Komfortbandes unverändert erhalten.

**Abnahme** Konfigurationsprüfung findet Programmauswahl, Pumpenmodus, Zustands-/Messentitäten und alle fünf dokumentierten Aktionen. Ein optionales Climate-Frontend weist die identischen berechneten Komfortgrenzen aus.

## UI-03 · Verhalten der Bedienaktionen

```yaml
area: OPS
chapter: 25
origin: S
scope: Ausnahmen, Vorlaufnotiz und Training
status: Gruppe
```

Die Verpflichtungen sind in REQ-OPS-0104, REQ-OPS-0105, REQ-OPS-0106, REQ-OPS-0107 einzeln beschrieben.

**Abnahme** Die Einzelabnahmen von REQ-OPS-0104, REQ-OPS-0105, REQ-OPS-0106, REQ-OPS-0107 sind erforderlich.

## REQ-OPS-0104 · Bedienaktion für Ausnahmen

```yaml
area: OPS
chapter: 25
origin: S
scope: Ausnahmen, Vorlaufnotiz und Training
status: Zielvertrag
parent: UI-03
```

create_override verlangt Räume, Start und Ende, Nominalwert oder Aufschlag pro Raum, beide Offsets, Priorität und Grund. Für nach COM-04 erbbare Offsets ist die Vererbung explizit dokumentiert.

**Abnahme** Eine vollständige Ausnahme wird angenommen. Weglassen eines Pflichtfelds führt zu einer gezielten Fehlermeldung. Bei einem zulässigen geerbten Offset zeigt die Vorschau den Wert an.

## REQ-OPS-0105 · Dokumentation des manuellen Vorlaufs

```yaml
area: OPS
chapter: 25
origin: S
scope: Ausnahmen, Vorlaufnotiz und Training
status: Zielvertrag
parent: UI-03
```

set_manual_supply dokumentiert eine physisch bereits vorgenommene Vorlaufeinstellung.

**Abnahme** Neue dokumentierte Einstellung aktualisiert den Sollwert. Das Aktorprotokoll enthält keinen Mischerbefehl.

## REQ-OPS-0106 · Training ohne Heizversuch

```yaml
area: OPS
chapter: 25
origin: S
scope: Ausnahmen, Vorlaufnotiz und Training
status: Zielvertrag
parent: UI-03
```

request_training startet einen Lernauftrag.

**Abnahme** Ein Dienstaufruf erzeugt einen Trainingsauftrag und keine Aktoraktion.

## REQ-OPS-0107 · Anzeige und Änderung von Profilen

```yaml
area: OPS
chapter: 25
origin: S
scope: Ausnahmen, Vorlaufnotiz und Training
status: Zielvertrag
parent: UI-03
```

Ersatzwerte und Pumpenstartstrategie sind sichtbar und änderbar. Der reale Lüftungszustand wird angezeigt und dessen steuerbare Profilparameter sind bearbeitbar.

**Abnahme** Die UI speichert und liest neue Parameterwerte wieder. Ein Fensterevent aktualisiert die Statusanzeige unabhängig von Parameteränderungen.

## UI-04 · Begründung von Heizentscheidungen

```yaml
area: OPS
chapter: 25
origin: S
scope: Bedienoberfläche und Diagnose
status: Zielvertrag
```

Jede Heizentscheidung zeigt ihren Grund: Mindestkomfort zum Termin, Nominalziel, Nachwärme, Auslaufen, Kurzlüftung ohne Eingriff, Langlüftungsabsenkung, begrenzter Lüftungsvorgriff, früh/spät gewählter Pumpenstart oder nicht erfüllbare Anforderung. Die Detailansicht nennt Parameterquelle und Unsicherheit.

**Abnahme** Für die genannten Entscheidungstypen zeigt der Testfall jeweils den zugehörigen Grund. Detailansicht enthält Quelle und Unsicherheit des ausschlaggebenden Parameters.

## UI-05 · Unterscheidbare Datenarten

```yaml
area: OPS
chapter: 25
origin: S
scope: Kurven und Messkennzeichnung
status: Zielvertrag
```

Messung, Schätzung und Prognose sind visuell unterscheidbar. Fehlende Daten werden sichtbar, nicht als glatte Kurve kaschiert. Ein Raum ohne Temperatursensor zeigt keine erfundene gemessene Temperatur und keine bestätigte Komforterfüllung.

**Abnahme** Kurven kennzeichnen Messung, Schätzung, Prognose und Lücken getrennt. Entfernen des Raumsensors entfernt den Messwert und verhindert bestätigte Komforterfüllung.

## UI-06 · Änderungsrevisionen und Sicherheitsgrenzen

```yaml
area: OPS
chapter: 25
origin: S
scope: Normale Bedienung und Anlagenadministration
status: Zielvertrag
```

Programme, Ausnahmen und manuelle Eingriffe sind revisionsfähig. Die normale Bedienung erlaubt keine Umgehung von Sicherheitslimits. Änderungen dieser Limits sind von Komfortänderungen getrennt und werden mit alter/neuer Einstellung protokolliert.

**Abnahme** Programme, Ausnahmen und manuelle Eingriffe erhalten Revisionen. Ein Komforteditor kann keine Sicherheitsgrenze umgehen. Eine separate Änderung eines Limits protokolliert alten und neuen Wert.

## NFR-01 · Laufzeitbudget der Referenzplanung

```yaml
area: OPS
chapter: 26
origin: S
scope: Lasttest des Rechendienstes
status: Zielvertrag
```

Die Referenzumgebung besitzt zwei virtuelle CPU-Kerne und 4 GB RAM für den Rechendienst. Planung der Referenzlast aus SYS-04 muss in mindestens 95 Prozent der Testfälle binnen zehn Sekunden enden. Hartes Rechenlimit sind 20 Sekunden. Danach wird ein zulässiger gespeicherter Plan oder FALLBACK verwendet. Hardware und Testdatensatz sind im Bericht anzugeben.

**Abnahme** Bei 2 virtuellen CPU-Kernen und 4 GB RAM enden mindestens 95 % der SYS-04-Fälle binnen 10 s. Bei 20 s wird abgebrochen, danach folgt ein gültiger gespeicherter Plan oder FALLBACK. Hardware und Datensatz stehen im Prüfbericht.

## NFR-03 · Begrenzte Datenaufbewahrung

```yaml
area: OPS
chapter: 26
origin: S
scope: Lokal persistierte Daten und Speicherdruck
status: Zielvertrag
```

Speicher ist begrenzt und konfigurierbar. Standard: relevante Rohdaten 365 Tage, Entscheidungsprotokoll 90 Tage, aggregierte Qualitätsmetriken 730 Tage. Import umfasst nur zugeordnete Entitäten. Speicherbedarf wird angezeigt. Bei Platzmangel stoppt Training vor sicherheitsrelevanter Ablaufsteuerung.

**Abnahme** Standardlöschen folgt 365 Tagen für Rohdaten, 90 für Entscheidungen und 730 für Metriken. Ungebundene Entitäten werden nicht importiert. Füllstand ist sichtbar, bei Platzmangel wird Training vor der Ablaufsteuerung gestoppt.

## NFR-04 · Lokale Datenhaltung und bereinigte Exporte

```yaml
area: OPS
chapter: 26
origin: S
scope: Privatsphäre und Datenverwaltung
status: Zielvertrag
```

Präsenz-, Fenster- und Raumdaten bleiben lokal. Es gibt standardmäßig keine Telemetrie. Diagnoseexporte entfernen Geheimnisse und erlauben Pseudonymisierung der Raum-/Entitätsnamen. Datenexport, Löschung und Aufbewahrungsdauer sind dokumentiert. Löschung von Projektkopien verändert nicht ungefragt den HA-Recorder.

**Abnahme** Ohne ausdrückliche Konfiguration verlassen Präsenz-, Fenster- und Raumdaten die Installation nicht. Diagnoseexport enthält keine Geheimnisse und kann Namen pseudonymisieren. Projektlöschung lässt Recorder-Bestände bestehen. Export- und Aufbewahrungsverfahren sind dokumentiert.

## NFR-05 · Konsistente Sicherung und Migration

```yaml
area: OPS
chapter: 26
origin: S
scope: Persistenz und Wiederherstellung
status: Zielvertrag
```

Konfiguration, Programme, Modelle und Ablesungen werden transaktional gespeichert und in Sicherung/Wiederherstellung einbezogen. Änderungen des Datenschemas erhalten Migrationstests. Eine fehlgeschlagene Migration lässt den letzten konsistenten Stand bestehen und verhindert automatische Aktorübernahme.

**Abnahme** Backup und Restore erhalten Konfiguration, Programme, Modelle und Ablesungen. Ein erzwungener Migrationsfehler lässt den letzten konsistenten Stand lesbar und verhindert die automatische Übernahme.

## NFR-06 · Reproduzierbare Lieferung und Kompatibilität

```yaml
area: OPS
chapter: 26
origin: S
scope: Versionsartefakte und CI
status: Zielvertrag
```

Die Lieferung enthält Quellcode, reproduzierbare Abhängigkeiten, automatisierte Tests, Containerbau, Installationsanleitung, Diagnoseanleitung und Versionshistorie. Unterstützte HA-Versionen werden pro Release konkret benannt und in CI geprüft. Mindestens aktuelle stabile und vorherige unterstützte Monatsversion zum Freigabezeitpunkt.

**Abnahme** Aus ausgewiesener Revision und Abhängigkeiten lassen sich Integration und Container reproduzieren. CI prüft die pro Release benannten HA-Versionen einschließlich der stabilen und vorigen unterstützten Monatsversion zum Freigabedatum.

## NFR-07 · Übersetzbarkeit und Lizenznachweise

```yaml
area: OPS
chapter: 26
origin: S
scope: Dokumentation und Lieferfreigabe
status: Zielvertrag
```

Dokumentation und Bedienoberfläche sind zunächst deutsch, alle Texte übersetzbar. Lizenzen des eigenen Codes und verwendeter Bibliotheken sind vor Weitergabe geklärt. Die konkrete Projektlizenz ist eine Lieferentscheidung, keine aus diesem Dokument abgeleitete Rechteübertragung.

**Abnahme** Deutschsprachige Oberfläche und Dokumentation sind vorhanden. UI-Texte lassen sich lokalisieren. Die Bereitstellung enthält geklärte Projekt- und Abhängigkeitslizenzen.
