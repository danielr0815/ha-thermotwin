# Architekturentscheidungen

## ADR-0001 · Betriebsarten getrennt starten

```yaml
requirements: [REQ-SAFE-0001, ARC-02, SET-03]
```

**Status** Gültig für OBSERVE

**Kontext** Die frühe Demo koppelte Beobachtung und virtuelle Endpunkte.

**Alternativen** Gemeinsamer Demo-Eintrag oder eigenständiger Beobachtungsmodus.

**Beschluss** Bei Neueinrichtung OBSERVE separat wählen. Eine bestehende Simulation explizit umstellen.

**Folgen** Im Beobachtungsmodus bleiben Simulations- und Stelloperationen gesperrt. Kein Nachweis einer realen Übernahme.

**Fundstelle** SRC-0003, README § Bestehende Simulation auf OBSERVE umstellen, d1f609e

## ADR-0002 · Recorder-Nachweis je Messbindung

```yaml
requirements: [REQ-DAT-0001, REQ-DAT-0002, REQ-DAT-0003, REQ-DAT-0004, REQ-DAT-0005]
```

**Status** Gültig seit 0.14.0

**Kontext** Der Speicherweg hing in 0.13.0 von der Modellauswahl ab.

**Alternativen** Dauerjournal, Modellfilter oder eigener Recorder-Nachweis.

**Beschluss** Speicherprüfung und Prognoseauswahl getrennt halten.

**Folgen** Profilwechsel ändern die Aufzeichnung nicht. Bei fehlendem Nachweis greift das Journal. Flüchtige Berichte können beim Neustart entfallen.

**Fundstelle** SRC-0004, § Auswertung, 0b0e27e und ecd73f8

## ADR-0003 · Prognose und Bestätigung trennen

```yaml
requirements: [REQ-PLN-0001, REQ-PLN-0003, REQ-PLN-0041, REQ-DAT-0003, REQ-DAT-0006, EST-04, UI-05]
```

**Status** Gültig für Schema 2

**Kontext** Eine Vorschau ändert sich bei neuen Daten. Eine Bewertung braucht die ursprüngliche Ausgabe.

**Alternativen** Neuberechnung, letzte Anzeige oder unveränderliche Ausgabe mit späterer Ergänzung.

**Beschluss** Ausgabe mit Zeit, Modell und Messidentität archivieren. Schätzungen von echten Nachmessungen trennen.

**Folgen** Nach einer Umbindung kann ein Istwert offen bleiben. Späteres Wissen korrigiert die Prognose nicht rückwirkend.

**Fundstelle** SRC-0004, § Auswertung, 13d5761 und f40ab13

## ADR-0004 · Bedingte Lüftungsverluste

```yaml
requirements: [REQ-PLN-0002, REQ-PLN-0004, ANT-04]
```

**Status** Gültig für den passiven Ausblick

**Kontext** Eine erreichte Schwelle belegt keine tatsächliche Fensteröffnung.

**Alternativen** Fest gebuchte Heizenergie oder getrennte Szenarien je Horizont.

**Beschluss** Ereignisverlust und wahrscheinlichkeitsgewichtete Schätzung getrennt ausweisen.

**Folgen** Horizonte überlappen sich. Die Anzeige ersetzt weder Wärmezähler noch Regelentscheidung.

**Fundstelle** SRC-0004, § Lüftungsenergie, 1408329

## ADR-0005 · Versionsgebundene Ressourcen

```yaml
requirements: [REQ-OPS-0001, UI-01]
```

**Status** Gültig ab 0.11.1

**Kontext** Zwischengespeicherte Browsermodule können nach Updates veraltet sein.

**Alternativen** Manueller Ressourcenwechsel oder automatisch versionierte Modulpfade.

**Beschluss** Panel, Karte und Planungsmodul über die installierte Version laden.

**Folgen** Nach einem Update muss die Seite erneut geladen werden. Doppelte manuelle Registrierung ist zu vermeiden.

**Fundstelle** SRC-0003, § Nach einem Update, 0bdd47b

## ADR-0006 · Lokale Ablaufverantwortung

```yaml
requirements: [ARC-01, ARC-02, ARC-06, OPT-07, API-04]
```

**Status** Gültig für den virtuellen Prüfstand

**Kontext** Aufwendige Planung darf den Ablauf der Simulation nicht blockieren.

**Alternativen** Berechnung im HA-Ereignisablauf oder getrennter lokaler Dienst.

**Beschluss** Rechenaufträge über die lokale Schnittstelle trennen und Ergebnisse vor Annahme prüfen.

**Folgen** Dienstfehler können einen Plan verhindern. Der Rechendienst erhält keinen direkten Aktorzugriff.

**Fundstelle** SRC-0005, M3 § Lokale Schnittstelle und M7 § Rechendienst verbinden

## ADR-0007 · Komfortband relativ speichern

```yaml
requirements: [COM-01, SCH-02, SCH-03]
```

**Status** Gültig für die Konfiguration

**Kontext** Ein nomineller Wechsel soll die Bandbreite erhalten.

**Alternativen** Drei unabhängig gespeicherte Absolutwerte oder Nominalwert mit Abständen.

**Beschluss** Nominalwert mit nichtnegativen Abständen speichern.

**Folgen** Eine spätere Eingabe dreier Temperaturen benötigt eine Umrechnung. Die spätere Bedienoberfläche ist offen.

**Fundstelle** SRC-0001, Kapitel 38 und SRC-0005, M1 § Was ein gespeicherter Wert bedeutet

## ADR-0008 · Virtuelle Freigabe und Anlagenverantwortung

```yaml
requirements: [SAFE-01, SAFE-08, SET-07, ARC-04]
```

**Status** Offen für physische Übernahme

**Kontext** Ein erfolgreicher Simulationslauf kann Hardware und Ausfallzustand vor Ort nicht bestätigen.

**Alternativen** Virtuelle Nachweise allein oder zusätzliche externe Qualifikation.

**Beschluss** Für den Pilotbericht getrennte Nachweise führen. Aus dem Bericht folgt keine reale Schreibfreigabe. Für betreute Einzelimpulse gilt ADR-0010.

**Folgen** Verantwortung für die Anlage, Schreiberwechsel und physische Grenzwerte bleiben extern zu klären.

**Fundstelle** SRC-0005, Standortpilot § Nachweise am Standort

## ADR-0009 · Vorläufiges Modell im Schnellstart

```yaml
requirements: [REQ-PLN-0031, REQ-PLN-0032, REQ-PLN-0033, REQ-PLN-0034, REQ-PLN-0040]
```

**Status** Gültig für den Schnellstart

**Kontext** In einer neuen Wohnung fehlen häufig Geometrie, Rohrlängen und längere Zeiten mit auswertbarer Historie.

**Alternativen** Vollständigen Erstscan abwarten oder eine begrenzte Schätzung mit offengelegten Annahmen verwenden.

**Beschluss** Ein eigenes vorläufiges Profil nutzt zeitgleiche Anforderungen und die Raumtemperatur. Es schätzt die Heizwirkung in einem rollenden Fenster von höchstens 90 Tagen.

**Folgen** Unbekannte Maße bleiben offen. Der rechnerische Trend, vollständige Impulse und die Prüfung eines regulären Modells behalten getrennte Nachweise.

**Fundstelle** SRC-0004, Schnellstart und vorläufige Heizwirkung

## ADR-0010 · Betreuten Einzelauftrag von OBSERVE trennen

```yaml
requirements: [REQ-SAFE-0001, REQ-PLN-0035, REQ-PLN-0036, REQ-PLN-0037, REQ-PLN-0038, REQ-PLN-0039]
```

**Status** Gültig für PILOT nach örtlicher Abnahme

**Kontext** Ein Plan oder eine virtuelle Probe kann keine Freigabe der realen Hydraulik nachweisen.

**Alternativen** Ausschließlich passiver Betrieb oder gesonderter Modus mit betreuten Einzelimpulsen.

**Beschluss** Die lokale Standortdatei, die HA-Rekonfiguration, die Einzelbestätigung und die nachfolgende örtliche Freigabe sind getrennte Voraussetzungen. Eine dauerhafte Vormerkung bindet eine offene Abschaltung an die ursprünglichen Geräte.

**Folgen** OBSERVE bleibt passiv. Die Standortabnahme bleibt extern. Ein Neustart darf keinen alten Impuls fortsetzen. Für die Wiederherstellung ist nur der Abschaltweg zulässig.

**Fundstelle** SRC-0003, Betriebsart PILOT und örtliche Verantwortung
