# Prognosen, Lernen, Planung und Energie

Diese Datei dokumentiert die Anforderungen des Zielvertrags 1.1. Die Abnahmekriterien beschreiben die vorgesehenen Nachweise für diesen Zielstand.

## EST-01 · Zyklische und ereignisgesteuerte Schätzung

```yaml
area: PLN
chapter: 18
origin: S
scope: Laufender Modellzustand
status: Zielvertrag
```

Die Zustandsschätzung wird bei neuen kritischen Messwerten und spätestens alle 60 Sekunden aktualisiert. Der Referenzalgorithmus ist ein Kalman-Filter für ein lineares Modell beziehungsweise ein Extended-Kalman-Filter für die nichtlinearen Ventil-/Hydraulikanteile. Austauschbare Alternativen müssen dieselben Qualitätsmetriken liefern.

**Abnahme** Ein neuer kritischer Messwert triggert die Schätzung sofort. Ohne neue Werte beträgt der Abstand höchstens 60 s. Jeder austauschbare Filter liefert dieselben definierten Gütemetriken.

## EST-02 · Robuste Schätzung trotz Lüftung und Lücken

```yaml
area: PLN
chapter: 18
origin: S
scope: Messwertaufbereitung
status: Zielvertrag
```

Messungen werden mit ihrer Unsicherheit gewichtet. Echte lüftungsbedingte Temperaturstürze dürfen nicht pauschal als Ausreißer entfernt werden. Robuste Ausreißerbegrenzung erhält die Rohwerte und kennzeichnet suspect. Bei Messlücken wächst die Unsicherheit. Zustandsschätzung und lüftungsbedingt entkoppelte Heizanforderung sind getrennt (Kapitel 39).

**Abnahme** Ein echter Fensterabfall bleibt in Rohdaten und realer Zustandsschätzung erhalten. Ein Ausreißer erhält suspect, eine Messlücke verbreitert die Unsicherheit und die Heizanforderung kann getrennt aus dem Schattenzustand stammen.

## EST-03 · Initialisierung thermischer Speicher

```yaml
area: PLN
chapter: 18
origin: S
scope: Prognosestart und Kaltstart
status: Zielvertrag
```

Startzustände entstehen aus verfügbaren Raum-/Rohrmessungen und einem historischen Einlaufabschnitt. Ein vollständig kalter Start erhält breite Unsicherheit für Boden und Masse. Raumtemperatur und Bodentemperatur werden nicht pauschal gleichgesetzt.

**Abnahme** Mit Historie nutzt die Schätzung einen zeitlich vorlaufenden Einlaufabschnitt. Ohne Historie ist die Boden-/Massenunsicherheit breiter und Bodentemperatur wird nicht mit der Lufttemperatur gleichgesetzt.

## EST-04 · Versionierte Mehrhorizontprognose

```yaml
area: PLN
chapter: 18
origin: S
scope: Prognosespeicher
status: Zielvertrag
```

Zu jeder Prognose werden Modellversion, Ausgabezeit, Datenstand, aktiver Plan und verwendete Wetterprognose gespeichert. Auszugeben sind mindestens 30 Minuten, 1, 3, 6, 12 und 24 Stunden mit Zentralwert und empirisch kalibriertem Unsicherheitsband.

**Abnahme** Ein Prognosedatensatz enthält Modellversion, Ausgabezeit, Datenstand, Plan und Wetterbezug. Er liefert Zentralwert und empirisch kalibriertes Band für 30 min sowie 1, 3, 6, 12 und 24 h.

## EST-05 · Zusammensetzung der Unsicherheitsbänder

```yaml
area: PLN
chapter: 18
origin: S
scope: Prognosebericht
status: Zielvertrag
```

Prognosebänder enthalten nicht nur Filterkovarianz, sondern soweit verfügbar auch Parameter-, Wetter- und Störunsicherheit. Der Bericht muss nennen, welche Unsicherheiten berücksichtigt wurden. Ein 90-Prozent-Band darf nicht als Garantie interpretiert werden.

**Abnahme** Bei verfügbaren Unsicherheitsquellen benennt der Bericht Filter-, Parameter-, Wetter- und Störbeiträge. Ein nominelles 90-%-Band weist empirische Abdeckung aus.

## EST-06 · Temperaturfehler nach Raum und Regime

```yaml
area: PLN
chapter: 18
origin: S
scope: Gütebericht
status: Zielvertrag
```

Temperaturfehler werden je Raum, Prognosehorizont und Regime ausgewertet: Heizen, Nachwärme, Abkühlen, Fenster offen und unbekannte Störung. Gemessen werden MAE, Bias, 90-Prozent-Fehlerquantil und Abdeckung der Prognosebänder.

**Abnahme** Ein Test mit allen fünf Regimen liefert für jeden ausgewerteten Raum und Horizont MAE, Bias, 90-%-Fehlerquantil und Abdeckung.

## EST-07 · Prognostizierte Komfortzeiten

```yaml
area: PLN
chapter: 18
origin: S
scope: Raumansicht und Lüftungserholung
status: Zielvertrag
```

Anzuzeigen sind Vorheizbeginn, erwartete Erreichung von T_min und T_nom, nominale Frist sowie Nachwärme und Auslaufphase. Bei Lüftung werden Erholung und Unsicherheit zusätzlich ausgewiesen. Zeitbereiche ersetzen scheinpräzise Zeitpunkte bei breiter Unsicherheit.

**Abnahme** Die Ansicht zeigt Vorheizstart, voraussichtliches Erreichen von Minimum und Nominal, Frist, Nachwärme und Auslauf. Breite Unsicherheit ergibt Zeitfenster und Lüftung ergänzt die Erholungsprognose.

## LRN-01 · Getrennter Kandidatenstand

```yaml
area: PLN
chapter: 19
origin: S
scope: Zustandskorrektur und Parametertraining
status: Zielvertrag
```

Zustandsschätzung und Parameterlernen sind getrennte Prozesse. Zustände werden laufend korrigiert. Ein neues Parameterset wird zunächst als Kandidat gespeichert. Das aktive Modell wird nicht bei jedem Messwert unkontrolliert überschrieben.

**Abnahme** Ein neuer Messwert korrigiert nur den laufenden Zustand. Ein Fit speichert einen Kandidaten, ohne die aktive Parameterversion zu überschreiben.

## LRN-02 · Physikalisch beschränkter Parameterschätzer

```yaml
area: PLN
chapter: 19
origin: S
scope: Modellfit
status: Zielvertrag
```

Referenzverfahren: begrenzte Maximum-Likelihood- oder gewichtete Mehrschrittfehler-Anpassung des Zustandsmodells mit physikalischen Parametergrenzen und Priorregularisierung. Optimierung nutzt mehrere Startwerte. Unidentifizierbare Parameter werden fixiert oder zusammengefasst, statt numerisch beliebig zu werden.

**Abnahme** Ein reproduzierbarer Fit nutzt mehrere Startwerte, begrenzte Parameter und Priorregularisierung. Nicht identifizierbare Variable wird fixiert oder mit ihrer Gruppe zusammengefasst.

## LRN-03 · Begrenzter Trainingsrhythmus

```yaml
area: PLN
chapter: 19
origin: S
scope: Ressourcen des lokalen Rechendienstes
status: Zielvertrag
```

Ein inkrementeller Kandidatenfit läuft höchstens einmal täglich bei ausreichend neuen gültigen Daten. Vollständige Neubewertung höchstens wöchentlich oder nach dokumentierter Topologieänderung. Bei Ressourcenmangel bleibt das aktive Modell verfügbar. Aktorabläufe haben Vorrang vor Training.

**Abnahme** Bei ausreichenden Daten läuft der inkrementelle Fit höchstens täglich und Neubewertung höchstens wöchentlich oder nach dokumentierter Topologieänderung. Bei Ressourcendruck bleibt das aktive Modell nutzbar und die Aktorsteuerung unbeeinflusst.

## LRN-04 · Chronologisch saubere Modellprüfung

```yaml
area: PLN
chapter: 19
origin: S
scope: Training und freie Prognose
status: Zielvertrag
```

Trainings-, Validierungs- und Testdaten werden chronologisch getrennt. Zustandsinitialisierung darf Vergangenheit, aber keine zukünftigen Testmesswerte nutzen. Mehrstündige freie Prognosen ohne Messwertkorrektur im Prognosefenster sind Pflicht. Ein-Schritt-Prognosen allein genügen nicht.

**Abnahme** Trainings-, Prüf- und Validierungsblöcke sind zeitlich getrennt. Eine mehrstündige freie Prognose erhält nach ihrem Ursprung keine Messwertkorrektur. Manipulierte Zukunftsdaten verändern den initialen Zustand nicht.

## LRN-05 · Kandidatenvergleich und Baselines

```yaml
area: PLN
chapter: 19
origin: S
scope: Auswahl des aktiven Modells
status: Zielvertrag
```

Jeder Kandidat wird auf zuletzt zurückgehaltenen Zeitblöcken und auf einem eingefrorenen Referenzsatz gegen das aktive Modell und einfache Baselines geprüft. Mindestens Temperaturpersistenz und ein einfaches träges Heiz-/Abkühlmodell sind Baselines. Überlappende Prognosefenster zählen nicht als unabhängige Stichproben.

**Abnahme** Der Bericht vergleicht Kandidat, aktives Modell, Persistenz und träges Basismodell auf zurückgehaltenen Blöcken und eingefrorenem Referenzsatz. Überlappende Fenster werden nicht als unabhängige Beobachtungen gezählt.

## LRN-06 · Qualitätsgate der Modellübernahme

```yaml
area: PLN
chapter: 19
origin: S
scope: Automatische Kandidatenfreigabe
status: Gruppe
```

Die Verpflichtungen sind in REQ-PLN-0100, REQ-PLN-0101, REQ-PLN-0102 einzeln beschrieben.

**Abnahme** Die Einzelabnahmen von REQ-PLN-0100, REQ-PLN-0101, REQ-PLN-0102 sind erforderlich.

## REQ-PLN-0100 · Kriterien für automatische Modellübernahme

```yaml
area: PLN
chapter: 19
origin: S
scope: Automatische Kandidatenfreigabe
status: Zielvertrag
parent: LRN-06
```

Ein Kandidat muss alle Plausibilitätsprüfungen bestehen, kritische Zonen ohne relevante Verschlechterung prognostizieren, sich verbessern oder bei geringerem Umfang gleichwertig sein und mindestens sieben fehlerfreie Beobachtungstage bestehen. Bei unzureichenden Daten bleibt er ungeprüft.

**Abnahme** Kandidaten mit jeweils fehlendem Kriterium bleiben inaktiv. Eine Freigabe enthält Belege für alle Kriterien.

## REQ-PLN-0101 · Mindestumfang der Modellprüfung

```yaml
area: PLN
chapter: 19
origin: S
scope: Automatische Kandidatenfreigabe
status: Zielvertrag
parent: LRN-06
```

Der Startprüfzeitraum umfasst mindestens 14 Kalendertage, davon mindestens sieben nutzbare Tage mit Heiz- und Abkühlphasen. Bewertete Zeitfenster benötigen mindestens 90 % nutzbare Temperatur- und Aktordaten. Prognoseursprünge werden blockweise verteilt und Fensterphasen separat berichtet.

**Abnahme** Ein Prüfbericht weist Datumsspanne, nutzbare Tage, abgedeckte Heizregime, Abdeckung, Zahl weitgehend unabhängiger Tagesblöcke und gesondert bewertete Fensterphasen aus.

## REQ-PLN-0102 · Grenzwerte für prädiktive Modellfreigabe

```yaml
area: PLN
chapter: 19
origin: S
scope: Automatische Kandidatenfreigabe
status: Zielvertrag
parent: LRN-06
```

Das anfängliche MAE-Profil je kritischer Zone lautet 1 h ≤ 0,5 K, 3 h ≤ 0,8 K, 6 h ≤ 1,2 K und 24 h ≤ 2,0 K. Der Betrag des 3-h-Bias ist höchstens 0,3 K. Der gewichtete 1-/3-/6-h-MAE muss in anregungsreichen Prüffenstern mindestens 10 % besser als die beste Baseline sein. Kein kritischer Raum darf mehr als 10 % schlechter als das aktive Vergleichsmodell sein. Für das nominelle 90-%-Band wird empirische Abdeckung mit einem Zielbereich von 80 bis 98 % berichtet.

**Abnahme** Für jeden Schwellenwert existiert eine Auswertung unmittelbar über und unter der Grenze. Die Prüfprofilrevision ist vor Auswertung eingefroren. Bei unzureichender Anregung bleibt die Freigabe offen oder wird auf dokumentierten Gültigkeitsbereich begrenzt.

## LRN-07 · Driftreaktion und Modellrollback

```yaml
area: PLN
chapter: 19
origin: S
scope: Güteüberwachung im Betrieb
status: Zielvertrag
```

Drifterkennung vergleicht rollierende Fehler und Bias mit dem freigegebenen Referenzbereich. Wiederholte Überschreitung führt zuerst zu größerer Unsicherheit und Diagnose, dann gegebenenfalls FALLBACK. Modellrollback auf den letzten gültigen Stand muss ohne Verlust von Programmen möglich sein.

**Abnahme** Wiederholte Fehler-/Bias-Grenzüberschreitung erhöht Unsicherheit und löst Diagnose aus. Bei weiterem Verlust des gültigen Bereichs ist FALLBACK möglich. Modellrollback ändert keine Programme.

## LRN-08 · Reproduzierbare Modellstände

```yaml
area: PLN
chapter: 19
origin: S
scope: Modellversionierung und Konfigurationsgeneration
status: Zielvertrag
```

Modellversionen enthalten Parameter, Struktur, Datenfenster, Softwareversion, Startwert/Seed, Metriken und Freigabegrund. Mindestens die letzten zehn freigegebenen Versionen werden aufbewahrt. Nutzeränderungen an Sensoroffsets, Kreisen oder Raumnutzung erzeugen eine neue Konfigurationsgeneration.

**Abnahme** Ein gespeicherter Stand enthält Struktur, Parameter, Datenfenster, Software, Seed, Güte und Freigabegrund. Mindestens zehn freigegebene Stände bleiben abrufbar. Änderung eines Sensors, Kreises oder der Raumnutzung erzeugt eine neue Konfigurationsgeneration.

## MPC-01 · Planungshorizont und feine Simulation

```yaml
area: PLN
chapter: 20
origin: S
scope: Vorausschauende Stellplanung
status: Zielvertrag
```

Die Regelung sagt Wärmezustand und Raumprogramme über standardmäßig 48 Stunden voraus. Der Horizont ist parametrierbar. Stellplanung verwendet die konfigurierte Pumpenperiode, Standard 30 Minuten. Simulation löst Ventilbewegungen, Lüftung und Schaltflanken zeitlich feiner auf.

Das historische Profil erlaubt Planungshorizonte von 24 bis 72 h.

**Abnahme** Standardhorizont beträgt 48 h. Alternativen im zulässigen Bereich werden übernommen. Impulse folgen dem Periodenraster, Simulation zeichnet Ventil-, Fenster- und Pumpenereignisse feiner auf.

## MPC-02 · Frist- und Ereignisplanung

```yaml
area: PLN
chapter: 20
origin: S
scope: Neuplanung bei Ziel- und Messänderung
status: Zielvertrag
```

Neuplanung erfolgt spätestens alle fünf Minuten sowie nach Programmwechsel, Fensterereignis, relevanter Vorlaufänderung oder Störung. Die laufende hydraulische Sequenz bleibt bis zu einer zulässigen Übergangsstelle bindend. Sicherheitsreaktionen warten nicht auf eine Optimierung.

**Abnahme** Bei unveränderten Daten beträgt der Planungsabstand höchstens 300 s. Jedes genannte Ereignis triggert Planung. Eine aktive Sequenz wechselt an der zulässigen Grenze, ein Sicherheitsereignis greift sofort ein.

## MPC-03 · Lexikografische Planungsprioritäten

```yaml
area: PLN
chapter: 20
origin: U
scope: Komfort, Sicherheit und Kosten
status: Zielvertrag
```

Prioritäten: physische Zulässigkeit und Vermeidung weiterer oberer Grenzverletzung, Mindestkomfort zum Nutzungsbeginn, fristgerechte Annäherung an T_nom, anschließend wenig Überschwingen, geringer Energiebezug und Schaltaufwand. Nominalziel und maximale Erholungszeit dürfen nicht durch Energiegewichte bedeutungslos werden. Ausnahmen: Lüftung und geplantes Auslaufen nach Kapitel 38–39.

Nach Einhaltung der vorrangigen Bedingungen bewertet der Referenzansatz $J=\sum_k(w_E\widehat E_k+w_N\sum_i(T_{i,k}-T^{nom}_{i,k})^2+w_S N_{switch,k}+w_R R_k)$. $\widehat E_k$ bezeichnet kalibrierte Energie oder einen ausdrücklich angegebenen Proxy, $N_{switch,k}$ die Schaltzahl und $R_k$ das Unsicherheits- oder Risikomaß. Oberhalb von Nominal kommt ein parametrierbarer asymmetrischer Strafterm hinzu. Die Gewichte werden einheitengerecht skaliert und im Abnahmeprofil dokumentiert.

**Abnahme** Günstigere Energie- oder Schaltkosten dürfen eine Sicherheits-, Obergrenzen-, Mindestkomfort- oder Nominalanforderung nicht verdrängen. Gewichte, Risikoanteil und Überschwingterm sind aus dem Abnahmeprofil nachvollziehbar.

## MPC-04 · Einseitiger Komfortschlupf

```yaml
area: PLN
chapter: 20
origin: S
scope: Planfreigabe bei unerreichbaren Zielen
status: Zielvertrag
```

Untere Komfortverletzungen dürfen bei Unerreichbarkeit mit Schlupf ausgewiesen werden. Planbare Überschreitungen von T_max durch zusätzliche Heizenergie sind unzulässig. Bereits bestehende oder unvermeidbare externe/Übergangsüberschreitungen werden gesondert behandelt, nie als Optimierungsfreigabe für weitere Überschwinger (Kapitel 38).

**Abnahme** Ein zu schwacher Wärmeeintrag darf einen expliziten unteren Schlupf melden. Jede heizungsbedingt vermeidbare Überschreitung des Maximums verwirft den Plan. Externer Überschwinger wird gesondert behandelt.

## MPC-05 · Nominalhalten und Ende höherer Abschnitte

```yaml
area: PLN
chapter: 20
origin: U
scope: Energieoptimierung im Komfortband
status: Zielvertrag
```

T_nom ist das reguläre Regelziel. Vorgaben für Frist und Toleranz machen angemessene Zielerreichung prüfbar. Energie wird innerhalb dieser Vorgaben minimiert. Vor einem bekannten niedrigeren Folgeabschnitt ist vorausschauendes Auslaufen bis T_min zulässig, ohne am Abschnittsende erneut auf T_nom aufzuladen.

**Abnahme** Bei regulärem Halten gelten Toleranz und Frist des Nominalziels. Vor einem bekannten niedrigeren Abschnitt erzeugt erlaubtes Auslaufen bis zum Minimum keinen künstlichen Aufladeauftrag zum Ende.

## MPC-06 · Restwärme am Planungshorizont

```yaml
area: PLN
chapter: 20
origin: S
scope: Bewertung thermischer Endzustände
status: Zielvertrag
```

Die Optimierung berücksichtigt Endzustände der Wärmespeicher. Ein am Horizontende leergekühlter Boden darf nicht allein als Einsparung gelten. Ein Terminalziel beziehungsweise eine Kostenabschätzung für den anschließenden Programmverlauf verhindert systematische Verschiebung von Wärmebedarf aus dem Horizont.

**Abnahme** Ein kürzer scheinbar sparsamer Plan mit leergekühltem Speicher wird gegen den Bedarf nach dem Horizont bewertet. Der Vergleich weist Terminalzustand oder Folgekosten aus.

## MPC-07 · Robuste Obergrenzenprüfung

```yaml
area: PLN
chapter: 20
origin: S
scope: Nachwärme, Störungen und Vorgriff
status: Zielvertrag
```

Obere Grenzen werden mit Nachwärme und konservativen Parameter-/Störszenarien geprüft, bei Lüftungsvorgriff immer auch im Szenario ohne Lüften. Nur innerhalb dieser Prüfung zulässige Impulse werden freigegeben. Reale Fremdwärme und Modellfehler können dennoch Überschreitungen bewirken. Das System muss reagieren und darf keine physikalisch unmögliche Garantie ausweisen.

**Abnahme** Ein Kandidat muss inklusive Nachwärme und konservativen Störszenarien zulässig sein. Für Lüftungsvorgriff gilt dies auch ohne tatsächliche Öffnung. Ein injizierter Fremdwärmeüberschwinger unterdrückt zusätzlichen Wärmeeintrag.

## MPC-08 · Manueller Vorlauf und begründete Hinweise

```yaml
area: PLN
chapter: 20
origin: S
scope: Grenzen der Mischeransteuerung
status: Zielvertrag
```

Die Vorlauftemperatur wird nicht automatisch verstellt. Der Dienst darf einen begründeten Hinweis zur manuellen Anpassung ausgeben, aber keinen nicht vorhandenen Mischeraktor ansprechen. Bei zu geringer Vorlauftemperatur wird fehlende Heizfähigkeit gemeldet.

**Abnahme** Zu niedriger manueller Vorlauf ergibt eine Meldung fehlender Heizfähigkeit oder einen begründeten manuellen Hinweis. Es wird kein Mischerbefehl erzeugt.

## OPT-01 · Zulässiger Plan bei Zeitlimit

```yaml
area: PLN
chapter: 21
origin: S
scope: Planersuche und lokaler Rückfall
status: Zielvertrag
```

Der Planer MUSS einen zulässigen Plan auch bei Optimierungszeitlimit liefern können. Ausgangspunkt ist der zuletzt gültige Plan oder der interne Fallbackplan. Ein nicht zulässiges Zwischenergebnis wird niemals an die Aktoren weitergegeben.

Der eigenständig testbare Kern stellt die Funktionen estimate, forecast, fit, evaluate, optimize, validate_plan und explain für Schätzung, Prognose, Training, Güteprüfung, Optimierung, Validierung und Begründung bereit. Ungültige Eingaben, fehlende Daten und Solverfehler liefern typisierte Ergebnisse. Stellplan und Begründung enthalten erwartete Temperaturverläufe, Kreisfreigaben, angeforderte sowie ausführbare Pumpenlaufzeit und Grundcodes.

**Abnahme** Beim Zeitlimit wird ein weiterhin validierter gespeicherter Plan oder ein zulässiger Rückfallplan verwendet. Ein künstlich unzulässiger Suchzwischenstand gelangt nicht zur Aktorsteuerung. Der HA-freie Schnittstellentest prüft alle sieben Kernfunktionen und typisierte Fehler aus Konfiguration, fehlenden Daten und Solver.

## OPT-02 · Begrenzte Kandidatensuche

```yaml
area: PLN
chapter: 21
origin: S
scope: Hydraulische Kreismengen und Laufzeiten
status: Zielvertrag
```

Referenzlösung ist eine begrenzte Suche über hydraulisch zulässige Kreismengen mit anschließender Optimierung der Pumpenlaufzeiten. Kandidaten enthalten mindestens bisherige Gruppe, dringendste Räume, zulässige Vereinigungen und Pumpen-Aus. Eine vollständige Enumeration aller 2ⁿ Kombinationen ist nicht erforderlich.

**Abnahme** Die Suche berücksichtigt in einem Aufbau mit mehreren zulässigen Gruppen Vorgruppe, dringende Räume, zulässige Vereinigungen und Pumpen-Aus. Für jeden Kandidaten wird Laufzeit optimiert.

## OPT-03 · Nachsimulation binärer Befehle

```yaml
area: PLN
chapter: 21
origin: S
scope: Umwandlung kontinuierlicher Laufzeiten
status: Zielvertrag
```

Für jede Kandidatenfolge simuliert der Dienst Ventilverzögerungen, gemeinsame Pumpenimpulse und Wärmebilanz. Kontinuierliche Laufzeiten werden auf ausführbare Sekunden und Mindestlaufzeiten abgebildet, danach wird der resultierende binäre Plan erneut simuliert. Eine optimierte Durchschnittsleistung allein ist kein ausführbarer Plan.

**Abnahme** Nach Rundung auf ausführbare Sekunden und Mindestlaufzeiten wird der tatsächlich binäre Plan mit Ventil-, Pumpen- und Wärmebilanz erneut simuliert. Ein nur als Durchschnittsleistung definierter Kandidat wird abgewiesen.

## OPT-04 · Nachvollziehbare Solverausführung

```yaml
area: PLN
chapter: 21
origin: S
scope: Optionale gemischt-ganzzahlige Optimierung
status: Zielvertrag
```

Eine Erweiterung auf gemischt-ganzzahlige Optimierung ist zulässig, wenn Laufzeit und Reproduzierbarkeit nachgewiesen sind. Solvername, Version, Einstellungen, Abbruchgrund und gegebenenfalls Optimalitätslücke werden protokolliert. Das Produkt behauptet ohne Nachweis kein globales Optimum.

**Abnahme** Ein Solverlauf dokumentiert Name, Version, Einstellungen, Laufzeit, Abbruchgrund und gegebenenfalls Optimalitätslücke. Wiederholung auf identischem Stand reproduziert die Lösung innerhalb der dokumentierten Kriterien.

## OPT-05 · Kurzfristig ausführbare Sequenz

```yaml
area: PLN
chapter: 21
origin: S
scope: Vorschau mehrerer Pumpenperioden
status: Zielvertrag
```

Der kurzfristige Plan umfasst die aktuelle und mindestens zwei folgende Perioden. Nur die nächste zulässige Sequenz wird ausgeführt. Fernere Horizontabschnitte können gröber oder als aggregierte Bedarfe geplant werden, sofern die Freigabe erneut die genaue Ausführung simuliert.

**Abnahme** Der detaillierte Plan umfasst aktuelle und zwei folgende Perioden. Nur die nächste zulässige Sequenz wird freigegeben. Ein grober Fernplan wird vor Freigabe präzise nachsimuliert.

## OPT-06 · Deterministische Auswahl bei Gleichstand

```yaml
area: PLN
chapter: 21
origin: S
scope: Reproduzierbare Plansuche
status: Zielvertrag
```

Bei gleicher Güte wird deterministisch entschieden: geringerer Schaltaufwand, dann geringere Pumpenlaufzeit, dann stabile interne ID-Reihenfolge. Wiederholte Planung mit unveränderten Daten soll keine unnötig wechselnden Ventilgruppen erzeugen.

**Abnahme** Bei gleichwertigen Kandidaten entscheiden nacheinander weniger Schaltungen, kürzere Pumpenlaufzeit und stabile ID-Reihenfolge. Identische Eingaben liefern die gleiche Gruppe.

## OPT-07 · Unabhängige lokale Pumpentimer

```yaml
area: PLN
chapter: 21
origin: S
scope: Lern- und Dienstabsturz
status: Zielvertrag
```

Ein abgestürzter Lernprozess darf keinen laufenden Pumpentimer verändern. Der sicherheitsrelevante Ablauf bleibt in der Integration. Dienstneustarts benötigen eine neue Sitzungskennung und können keine alten Pläne nachreichen.

**Abnahme** Ein abgebrochener Lernprozess ändert den aktiven Timer nicht. Der neu gestartete Dienst verwendet eine neue Sitzungskennung. Aufträge der alten Sitzung werden verworfen.

## ENE-01 · Messgrenzen und Energiekennzeichnung

```yaml
area: PLN
chapter: 23
origin: S
scope: Thermische Energieflüsse
status: Zielvertrag
```

Energiedaten enthalten measurement_boundary, source, unit, measured_or_estimated und uncertainty. Wärmeaufnahme eines Kreises, Wärmeabgabe an einen Raum und bezogene Energie der Anlage werden getrennt geführt. Wärmeübertragung in oder aus Nachbarbereichen darf ohne Messung nicht als nachgewiesene Gebäudeeinsparung bilanziert werden.

**Abnahme** Beispieldaten weisen Kreisaufnahme, Raumabgabe und bezogene Energie getrennt mit Quelle, Einheit, Messgrenze und Unsicherheit aus. Unbekannte Nachbarwärme zählt nicht als nachgewiesene Einsparung.

## ENE-02 · Manuelle Zählerstände und Rücksetzungen

```yaml
area: PLN
chapter: 23
origin: S
scope: Kumulative Wärmemessung
status: Zielvertrag
```

Manuelle Wärmezählerstände werden mit timestamp, cumulative_energy_kwh, display_resolution und optional Ablesefoto/Notiz eingegeben. Zählerwechsel und Rücksetzungen sind explizite Ereignisse. Negative Differenzen werden nicht automatisch als negative Heizenergie verwendet.

**Abnahme** Ablesungen enthalten Zeit, kumulative kWh und Auflösung. Optionale Notiz oder Foto bleibt zugeordnet. Ein Zählerwechsel wird separat markiert und negative Differenz nicht als Wärmeverbrauch verbucht.

## ENE-03 · Kalibrierung auf gleicher Messgrenze

```yaml
area: PLN
chapter: 23
origin: S
scope: Energieabgleich über Ableseintervalle
status: Zielvertrag
```

Ein Zählerintervall kalibriert die integrierte geschätzte Energie innerhalb derselben Messgrenze. Lange Ableseintervalle erlauben die Prüfung der Gesamtsumme, aber keine sichere Zuordnung zu einzelnen Stunden oder Räumen. Seltene Momentanleistungen werden nicht als dauerhafte Leistung behandelt.

**Abnahme** Integrierte Modellenergie wird mit kumulierter Messenergie derselben Grenze verglichen. Ein langes Intervall liefert keine bestätigten Stunden- oder Raumwerte und einzelne Momentanwerte werden nicht fortgeschrieben.

## ENE-04 · Primär- und Sekundärmessung

```yaml
area: PLN
chapter: 23
origin: S
scope: Wärmezähler an hydraulisch getrennter Anlage
status: Zielvertrag
```

Die Messgrenze des Wärmezählers ist vor der Energiebilanz zu prüfen. Bei einem vor einem Mischer angeordneten Wärmezähler steht gemessener Primärdurchfluss für den Primärkreis. Für den sekundären Flächenheizkreis ist ein eigener Durchflussnachweis oder ein gekennzeichnetes Modell erforderlich. Weitere mitgemessene Verbraucher werden erfasst oder als Bilanzstörung markiert.

**Abnahme** Bei vor dem Mischer sitzendem Wärmezähler wird der Primärdurchfluss nicht für den sekundären Flächenheizkreis verwendet. Mitgemessene Einzelverbraucher werden erfasst oder als Bilanzstörung markiert.

## ENE-05 · Benannter Wärmeeintrags-Proxy

```yaml
area: PLN
chapter: 23
origin: S
scope: Planung ohne absolute Energieskala
status: Zielvertrag
```

Ohne belastbaren Energiemaßstab optimiert der Dienst einen explizit benannten Wärmeeintrags-Proxy unter Komfortbedingungen. Er darf Pumpenlaufzeit oder Ventilöffnungsdauer nicht als gemessene kWh beschriften. Der Optimierungserfolg wird zunächst über Komfort, Überheizung und Prognosegüte beurteilt.

**Abnahme** Ohne Energieanker sind Pumpen- und Ventillaufzeit oder thermische Stellwirkung ausdrücklich als Proxy ausgewiesen. Der Bericht zeigt Komfort, Überheizung und Prognosegüte ohne angeblich gemessene kWh.

## ENE-06 · Getrennte elektrische Pumpenenergie

```yaml
area: PLN
chapter: 23
origin: S
scope: Berichte über Wärme und Strom
status: Zielvertrag
```

Pumpenstrom kann bei Messung als zusätzliche kWh oder als Kostenanteil einbezogen werden. Fehlt die Messung, sind geschätzte Pumpenleistung und deren Herkunft auszuweisen. Thermische und elektrische Energie werden in Berichten getrennt angezeigt.

**Abnahme** Mit Strommessung erscheinen elektrische kWh getrennt von thermischen kWh. Ohne Messung ist jede Leistungsschätzung mit Herkunft gekennzeichnet, alternativ bleibt die Laufzeit als Ersatz.

## ENE-07 · Vergleich realer Einsparungen

```yaml
area: PLN
chapter: 23
origin: S
scope: Vergleich über gemessene Betriebsintervalle
status: Zielvertrag
```

Ein Einsparvergleich verwendet gemessene Zählerintervalle, vergleichbare Nutzung, Wetter und Anfangs-/Endzustände der thermischen Speicher. Abwechselnde längere Betriebsblöcke oder ein dokumentiertes Vergleichsmodell sind zulässig. Ein einzelner Heiztag oder ein Modellrücktest belegt keine reale Einsparung.

**Abnahme** Auswertung vergleichbarer Zählerintervalle berücksichtigt Nutzung, Wetter und Speicherzustände. Vergleichsmethode ist dokumentiert. Ein Einzelheiztag oder reiner Rücktest führt nicht zur Einsparfreigabe.

## ENE-08 · Energiebericht mit Unsicherheit

```yaml
area: PLN
chapter: 23
origin: S
scope: Ergebnis realer Vergleichsmessungen
status: Zielvertrag
```

Berichte enthalten Zeitraum, Komfortgradstunden, Energiequelle, Datenlücken, Wetterkorrektur, Fremdwärmeereignisse und Unsicherheit. Ohne ausreichende Messung lautet das Ergebnis nicht nachgewiesen. Eine Prozentzahl wird nicht aus einer bloßen Stellzeitreduktion erzeugt.

**Abnahme** Der Bericht nennt Zeitraum, Gradstunden, Energiequelle, Lücken, Wetterkorrektur, Fremdwärme und Unsicherheit. Ohne ausreichende Messung ist die Einsparung nicht nachgewiesen und es entsteht keine Einsparquote.

## ANT-01 · Prognose gemeinsamer Fensterereignisse

```yaml
area: PLN
chapter: 41
origin: U
scope: Lokales Musterlernen
status: Zielvertrag
```

Das lokale Lernsystem schätzt Öffnungswahrscheinlichkeit, Dauerverteilung und gemeinsam betroffene Räume für konfigurierbare Zeitfenster, Standard 15 Minuten. Merkmale: zyklische Uhrzeit, Wochentag, CO₂-Wert und -Anstieg, Feuchte, Präsenz und Wetter soweit vorhanden. Bestätigte Fensterereignisse sind Zielwerte. Empfehlungen und ignorierte Hinweise gelten nicht als Öffnung.

**Abnahme** Für konfiguriertes Fenster von standardmäßig 15 min entstehen Öffnungswahrscheinlichkeit, Dauerverteilung und betroffene Räume. Ein ignorierter Hinweis wirkt nicht wie eine bestätigte Öffnung. Fehlende optionale Merkmale verhindern keine Baseline.

## ANT-02 · Mindestdaten und kalibrierte Kandidaten

```yaml
area: PLN
chapter: 41
origin: S
scope: Vom passiven Muster zur aktiven Planung
status: Zielvertrag
```

Zunächst dient eine geglättete Häufigkeit nach Zeit/Wochentag als Baseline. Ein regularisiertes logistisches Ereignismodell oder gleichwertiges kalibrierbares Verfahren darf es ersetzen. Dauer wird als Verteilung modelliert. Startprofil für aktiven Vorgriff: mindestens 28 Tage, zehn brauchbare Episoden und zeitlich getrennte Validierung. Vorher ist ausschließlich passive Prognose zulässig. Schwellwerte sind Parameter.

**Abnahme** Unter 28 Tagen oder zehn brauchbaren Episoden bleibt aktiver Vorgriff gesperrt. Bei erfüllter Datenbasis erfolgt zeitlich getrennte Validierung einer kalibrierbaren Methode gegen die geglättete Zeitbaseline.

## ANT-03 · Chronologische Güteprüfung und Drift

```yaml
area: PLN
chapter: 41
origin: S
scope: Freigabe der Ereignisprognose
status: Zielvertrag
```

Prüfung erfolgt chronologisch ohne Zukunftsinformation, mit Brier-Score und Kalibrierung der Ereigniswahrscheinlichkeit, Dauerfehler sowie Vergleich zur Zeitbaseline. Unbekannte Routinen, Urlaub, Datenlücken oder Drift erhöhen Unsicherheit und verringern den aktiven Vorgriff bis auf null. Ein neues Modell wird nur nach bestandenem Kandidatenvergleich übernommen.

**Abnahme** Der Prüfbericht enthält Brier-Score, Kalibrierung, Dauerfehler und Zeitbaseline. Ein Routinewechsel oder unbrauchbare Daten verbreitern Unsicherheit und können aktiven Vorgriff auf null reduzieren.

## ANT-04 · Obergrenze vorgezogener Wärme

```yaml
area: PLN
chapter: 41
origin: S
scope: Lüftungsvorgriff und Energieanker
status: Zielvertrag
```

Erwarteter Zusatzverlust ist p(Ereignis)·E(Verlust|Ereignis). Vorzeitiger Wärmeeintrag darf höchstens anticipation_fraction × confidence × erwarteter Verlust sein. Standard anticipation_fraction = 0,2, confidence zwischen 0 und 1. Diese Grenze ist ein Budget, keine Verpflichtung zu heizen. Ohne kalibrierte Energieskala werden nur normalisierte thermische Zustände/Temperaturwirkungen optimiert, keine scheinbar gemessenen Wh ausgegeben.

**Abnahme** Zusatzwärme bleibt höchstens bei p mal konditionalem Verlust mal 0,2 mal Konfidenz im Standardprofil. Ohne Energieanker werden nur normierte Temperaturwirkungen genutzt. Ungünstige Kandidaten können trotz Budget verworfen werden.

## ANT-05 · Obergrenze auch ohne Lüftung

```yaml
area: PLN
chapter: 41
origin: S
scope: Vorgriffsvalidierung
status: Zielvertrag
```

Jeder Vorgriff muss auch im Szenario ohne tatsächliches Lüften unter T_max bleiben und darf weder Nominalwert noch Offsets erhöhen. Der Optimierer darf stattdessen bestehende Heizenergie zeitlich verschieben oder nach später verschieben, wenn dies weniger Verlust verursacht. Nicht eingetretene Ereignisse erzeugen keine nachzuholende Energieschuld. Während Kurzlüftung ist zusätzlicher ereignisbedingter Ausgleich nach VNT-02 weiterhin gesperrt.

**Abnahme** Die Simulation ohne Öffnung hält T_max. Weder Nominalwert noch Offsets steigen durch Vorgriff. Eine ausbleibende Öffnung erzeugt keine nachzuholende Heizschuld und Kurzlüftung keinen Ausgleichsimpuls.

## ANT-06 · Raumübergreifende Ereignisse und Nutzerkontrolle

```yaml
area: PLN
chapter: 41
origin: S
scope: Prognose im Raumgraphen
status: Zielvertrag
```

Gemeinsame Öffnungen werden als Szenario über den Raumgraphen gerechnet. Dieselbe Energie darf nicht mehrfach pro Raum als Außenverlust verbucht werden. Eine Vorhersage startet keinen realen Fenstertimer und keine reale Absenkung. Nutzer können Musterlernen und aktiven Vorgriff separat deaktivieren. Oberfläche zeigt Wahrscheinlichkeit, erwartete Dauer, Unsicherheit und tatsächlich begründete Planänderung.

**Abnahme** Ein gemeinsames Ereignis belastet die Außenenergiebilanz nur einmal. Vorhersage löst keinen echten Timer aus. Musterlernen und Vorgriff können getrennt ausgeschaltet werden. Die UI nennt Wahrscheinlichkeit, Dauer, Unsicherheit und begründete Planänderung.
