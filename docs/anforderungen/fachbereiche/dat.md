# Datenvertrag und Historie

Diese Datei dokumentiert die Anforderungen des Zielvertrags 1.1. Die Abnahmekriterien beschreiben die vorgesehenen Nachweise für diesen Zielstand.

## DAT-01 · Normierte Messereignisse

```yaml
area: DAT
chapter: 4
origin: S
scope: Datenschnittstelle und Rohdatenspeicher
status: Gruppe
```

Die Verpflichtungen sind in REQ-DAT-0100, REQ-DAT-0101, REQ-DAT-0102 einzeln beschrieben.

**Abnahme** Die Einzelabnahmen von REQ-DAT-0100, REQ-DAT-0101, REQ-DAT-0102 sind erforderlich.

## REQ-DAT-0100 · Normalisiertes Ereignisschema

```yaml
area: DAT
chapter: 4
origin: S
scope: Datenschnittstelle und Rohdatenspeicher
status: Zielvertrag
parent: DAT-01
```

Jedes normalisierte Sample enthält event_id, binding_id, occurred_at_utc, received_at_utc, value, unit, quality, source und config_version. Qualität ist measured, derived, estimated, held, suspect, missing oder unavailable.

**Abnahme** Die Schema-Prüfung akzeptiert genau diese Qualitätscodes und fordert alle aufgeführten Felder.

## REQ-DAT-0101 · Unveränderte Rohmessung

```yaml
area: DAT
chapter: 4
origin: S
scope: Datenschnittstelle und Rohdatenspeicher
status: Zielvertrag
parent: DAT-01
```

Die ursprüngliche Quellmessung wird unabhängig von der normalisierten Repräsentation erhalten.

**Abnahme** Eine Quellmessung mit anderer Einheit bleibt nach Konvertierung im Rohformat abrufbar.

## REQ-DAT-0102 · Einheiten und Messart je Messgröße

```yaml
area: DAT
chapter: 4
origin: S
scope: Datenschnittstelle und Rohdatenspeicher
status: Zielvertrag
parent: DAT-01
```

Temperatur wird in °C mit Messort und Kalibrierung geführt. Fenster unterscheiden geschlossen, offen, gekippt und unbekannt, soweit die Hardware das erlaubt. Präsenz führt anwesend, abwesend und unbekannt. CO₂ in ppm führt Messart und Kalibrierung, indirektes eCO₂ bleibt als abgeleitet gekennzeichnet. VOC erhält Originalmessgröße, Gerätetyp und Einheit. PM2.5 und PM10 werden getrennt geführt, Konzentration in µg/m³ setzt entsprechende Messkanäle voraus. Relative Feuchte führt % rF mit zugehöriger Temperatur am selben Ort. Bei Außentemperatur sind Einflüsse etwa durch Sonne, Abluft und Montage als Störquellen abbildbar.

**Abnahme** Jedes Signal wird aus repräsentativen Fixtures importiert. Konvertierung und Diagnostik erhalten insbesondere eCO₂-Kennzeichnung, VOC-Index, Partikelgrößen und Zuordnung der Feuchtetemperatur.

## DAT-02 · Unbekannte Werte und ruhende Kontakte

```yaml
area: DAT
chapter: 4
origin: S
scope: Ereignisbasierte Sensoren
status: Zielvertrag
```

unknown, unavailable, leere Strings und fehlende Aufzeichnungen dürfen nicht als null, geschlossen oder abwesend interpretiert werden. Ereignisbasierte Kontakte behalten ihren letzten Zustand nur bei nachgewiesener Verfügbarkeit. Ein fehlendes Änderungsereignis allein bedeutet keinen Sensorausfall.

**Abnahme** Fehlender Eintrag, leere Zeichenkette, unknown und unavailable bleiben getrennt von Null, geschlossen und abwesend. Ein unverändert verfügbarer Kontakt bleibt gültig und ein unverfügbarer Kontakt wechselt in den unbekannten Zustand.

## DAT-03 · Frischebewertung und Ausfallzeit

```yaml
area: DAT
chapter: 4
origin: S
scope: Kritische Temperatursignale
status: Zielvertrag
```

Frische wird anhand des Meldeverhaltens und einer expliziten Policy bewertet. Vorläufige Warnschwelle: Maximum aus dreifachem Medianintervall und fünf Minuten. Für kritische Temperatursignale MUSS zusätzlich eine anlagenspezifische maximale Ausfallzeit festgelegt sein. Ohne diese ist die Übernahme gesperrt.

**Abnahme** Für Medianintervalle von 30 s und 3 min liegen die vorläufigen Warnschwellen bei 5 beziehungsweise 9 min. Eine kritische Bindung ohne standortspezifische maximale Ausfallzeit blockiert Übernahme.

## DAT-04 · Robuste Temperaturfusion

```yaml
area: DAT
chapter: 4
origin: S
scope: Mehrere Sensoren einer Zone
status: Zielvertrag
```

Mehrere Temperatursensoren werden robust zusammengeführt, etwa mit medianbasierter Ausreißererkennung und dokumentierter Gewichtung. Ein dauerhafter Temperaturunterschied darf nicht ungeprüft wegkalibriert werden. Er kann räumlich real sein.

**Abnahme** Ein injizierter Einzelausreißer dominiert den Schätzwert nicht. Der Bericht weist Gewichte aus und markiert anhaltende Differenzen zur gesonderten Untersuchung.

## HIS-01 · Automatische Historieninventur

```yaml
area: DAT
chapter: 5
origin: U
scope: Lokale Home-Assistant-Einrichtung
status: Zielvertrag
```

Für die lokale Einrichtung werden die vorhandene Home-Assistant-Historie ausgelesen, relevante Entitäten inventarisiert und der daraus abgeleitete Datenvertrag dokumentiert. Die Einrichtung unterstützt eine automatische Inventur mit anschließendem Abgleich durch den Nutzer.

**Abnahme** Ein Testsystem mit nicht vorab gelisteten Entitäten liefert eine Inventur der relevanten Signale und den abgeleiteten Datenvertrag. Der Nutzer ordnet die aus der Inventur vorgeschlagenen Zuordnungen zu.

## HIS-02 · Fortsetzbarer Historienadapter

```yaml
area: DAT
chapter: 5
origin: S
scope: Recorder-Historie und CSV
status: Zielvertrag
```

Der Import liest zunächst Entitäten- und Geräteinformationen sowie kleine Zeitfenster, danach die verfügbaren Detaildaten in fortsetzbaren Tagesblöcken. Primärer Zugang ist ein Adapter für die dokumentierten HA-Schnittstellen. CSV bleibt ein alternativer Importweg. Direkte Recorder-Schreibzugriffe sind verboten.

**Abnahme** Importprotokoll zeigt Metadaten und Stichprobe vor dem Tagesblockimport. Ein Tagesblock ist nach Abbruch fortsetzbar. Dieselbe Eingabe über CSV liefert dieselben normalisierten Werte. Die Recorder-Verbindung bleibt lesend.

## HIS-03 · Datenabdeckung und Historienbefund

```yaml
area: DAT
chapter: 5
origin: S
scope: Qualitätsbericht je Entität
status: Zielvertrag
```

Das Ergebnis MUSS Datenabdeckung, Lücken, Einheitenwechsel, Umbenennungen, Aktualisierungsintervalle, vermutete PWM-Perioden und verfügbare Aktorrückmeldungen pro Entität ausweisen. 365 Tage Aufbewahrung werden geprüft und nicht mit lückenloser Aufzeichnung gleichgesetzt.

**Abnahme** Eine 365-Tage-Aufbewahrung mit Lücken ergibt keinen Vollständigkeitsnachweis. Einheitenwechsel, Umbenennungen, Intervalle, vermutete PWM-Perioden und verfügbare Aktorrückmeldungen sind einzeln überprüfbar.

## HIS-04 · Wiederholbarer ereignistreuer Import

```yaml
area: DAT
chapter: 5
origin: S
scope: Historienimport und Wiederanlauf
status: Zielvertrag
```

Importe sind idempotent und zeitlich sortierbar. Doppelte Datensätze werden anhand Quelle, Entität, Zeit und Inhalt erkannt. Bei gleichen Zeitstempeln bleiben Quellreihenfolge und Empfangszeit erhalten. Ein abgebrochener Import kann ohne Datenverlust fortgesetzt werden.

**Abnahme** Wiederholung nach Abbruch liefert denselben Datenbestand wie ein Einmallauf. Doppelte Quelle/Entität/Zeit/Inhalt werden entfernt, verschiedene Ereignisse mit gleichem Zeitstempel behalten Quellreihenfolge und Empfangszeit.

## HIS-05 · Minutenintervalle und Schaltlaufzeiten

```yaml
area: DAT
chapter: 5
origin: S
scope: Aufbereitung für Modellierung
status: Zielvertrag
```

Rohereignisse werden mit ihrer ursprünglichen Auflösung gespeichert. Für die Modellierung werden einminütige Arbeitsintervalle erzeugt: kontinuierliche Signale zeitgewichtet, Aktoren als exakte Laufzeitanteile aus Schaltflanken. Fehlende Flanken dürfen nicht aus einem DutyCycle erfunden werden.

**Abnahme** Ein minutengenau abgegrenztes Testsignal liefert den zeitgewichteten Analogwert und den aus Ereignisflanken errechneten Laufzeitanteil. Eine entfernte Flanke erzeugt einen Qualitätsmangel und Rohdaten behalten Originalauflösung.

## HIS-06 · Vorzustand und Interpolationsgrenzen

```yaml
area: DAT
chapter: 5
origin: S
scope: Trainings- und Prüfzeitfenster
status: Zielvertrag
```

Für Training und Auswertung MUSS der Zustand unmittelbar vor Beginn eines Zeitfensters mitgelesen werden. Lange Messlücken werden nicht interpoliert. Kurze Interpolation wird markiert und ist nur für analoge Messwerte erlaubt. Fenster- und Aktorzustände werden nie linear interpoliert.

**Abnahme** Die erste Minute verwendet den letzten belegten Vorzustand. Kurze analoge Lücken werden markiert, lange Analoglücken und alle Lücken in Aktor-/Fensterzuständen werden ohne lineare Interpolation erhalten.

## HIS-07 · Zeitgerechte Wetterdaten für Rücktests

```yaml
area: DAT
chapter: 5
origin: S
scope: Prognosearchiv und Modellvalidierung
status: Zielvertrag
```

Vergangene Wetterbeobachtungen dürfen nicht als damals verfügbare Prognosen ausgegeben werden. Für spätere Tests werden Prognosen mit Ausgabezeit und Gültigkeitszeit archiviert. Fehlende historische Prognosen werden als Einschränkung des Rücktests ausgewiesen.

**Abnahme** Rücktests wählen Prognosen allein nach Ausgabe- und Gültigkeitszeit. Ohne Prognosearchiv nennt der Bericht die Einschränkung und behandelt historische Beobachtungen als Beobachtungen.

## HIS-08 · Datenlieferung und gebundene Voraussetzungen

```yaml
area: DAT
chapter: 5
origin: S
scope: Einrichtung für Livebetrieb
status: Zielvertrag
```

Der Entwickler liefert einen Datenqualitätsbericht, eine maschinenlesbare Mappingdatei und ein anonymisierbares Beispieldataset. Livebetrieb beginnt erst, wenn mindestens die kritischen Raumtemperaturen, Aktoren und Anlagenbegrenzungen eindeutig gebunden sind.

**Abnahme** Qualitätsbericht, maschinenlesbares Mapping und anonymisierbare Beispieldaten liegen vor. Jeweils fehlende Temperatur, Aktorbindung oder Anlagenbegrenzung verhindern den davon abhängigen Livebetrieb.
