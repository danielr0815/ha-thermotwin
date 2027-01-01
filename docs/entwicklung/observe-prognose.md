# Passive Raumprognose in OBSERVE

Die Karte zeigt die Mittelwerte der ersten und dritten Zielstunde. Die lokale Erweiterung von Schema 2 unterstützt je Zone zusätzlich die sechste, zwölfte und vierundzwanzigste Zielstunde. Eine um 12 Uhr berechnete Dreistundenprognose gehört zum Zeitraum 14 bis 15 Uhr. Nach Abschluss ergänzt das Journal das beobachtete Mittel und bei verfügbarer Kontakthistorie eine neu begonnene Öffnung. Die Karte vergleicht dieselbe Messidentität und Zielstunde. Früher ausgegebene Prognosen bleiben beim Profilwechsel erhalten. Im Journal gelten weiterhin sieben Tage Aufbewahrung und in der Abfrage 48 Stunden Sichtfenster.

## Laufende Temperaturkurve

Die geöffnete Karte fragt die Daten etwa jede Minute neu ab. Die letzten sechs Stunden zeigen den beobachteten Raumwert mit Unterbrechungen bei fehlenden Werten. Die Balken markieren zeitgleich angeforderte Pumpe und Raumventile sowie offene Fenster. Der Zoom wechselt zwischen drei und 24 Stunden Vorschau. Die Zeitauswahl zeigt Details, einschließlich der Ausgabezeit vergleichbarer Archivprognosen. Deren Punkte markieren die Mitte der jeweiligen Zielstunde.

Für Schema 2 mit thermischem Profil berechnet [room_outlook.py](../../custom_components/thermotwin/room_outlook.py) die Vorschau ab dem frischen Raumwert. Die zwölf zurückliegenden Stunden verschieben sich mit jedem Abruf. Die SHADOW-Rekonstruktion kann dabei die Modelleingaben ergänzen. Das Modell schätzt Temperaturänderungen zwischen Stundenmitteln. Deren zeitlicher Abstand beträgt beim ersten Horizont eine Stunde. Die Vorschau überträgt diese Änderungen auf den aktuellen Messpunkt und interpoliert dazwischen. Die erste Stunde hat fünf Minuten Abstand, danach folgen 15 Minuten bis Stunde drei, 30 Minuten bis Stunde sechs und volle Stunden bis zum längsten Modellhorizont. Die Zwischenschritte sind Schätzungen ohne separat trainierte Kurzzeitmodelle.

Mit SHADOW-Profil nutzt die Kurve die Basis ohne weitere Heizung und addiert für aktuelle Pumpen- und Ventilanforderungen einmalig einen angenommenen Impuls von 60 Minuten mit dem vorhandenen Zweispeichermodell. Teilanforderungen gehen anteilig ein. Die bisherige Wärme, Lüftung und Erholung stecken bereits in den Merkmalen der zurückliegenden Stunden. Ohne SHADOW gelten die regulären Modellkoeffizienten. Eine fehlende Anforderung wird nicht als sicherer Heizimpuls gewertet. Die Anzeige priorisiert offene Fenster, unklare Signale, die erste Stunde nach belegtem Fensterschluss, Heizanforderung und bis zu vier Stunden Nachwärme nach beobachteter Anforderung. Die Phasen ordnen den Verlauf ein. Sie beweisen keinen Wasserdurchfluss.

Fehlen thermische Pflichtdaten, zeigt die Karte bei gültigem Raumwert höchstens drei Stunden konstanten Ersatz. Fehlt auch der Raumwert, bleibt die Vorschau leer. Das Abrufen erzeugt keine archivierten Zwischenprognosen und verändert keine Heizvorgaben. Der Abgleich bewertet ausschließlich tatsächlich ausgegebene Stundenprognosen.

## Optionale Wärmebilanz der laufenden Kurve

Nur für vollständige Profile nach Schema 2. Ohne den privaten Schlüssel `physics` bleibt die bisherige Kurve aktiv. Das folgende synthetische Beispiel zeigt die erwarteten Felder. Die Werte sind keine Anlagenempfehlung.

```json
{"physics":{"open_min":4,"close_min":3,"supply_c":35,"inner_mm":12,"fallback_lph":80,
"pipe_w_mk":2,"surface_w_m2k":8,"floor_wh_m2k":30,"room_wh_m2k":40,"loss_w_m2k":0.6}}
```

[room_balance.py](../../custom_components/thermotwin/room_balance.py) bilanziert je eigenem Rohranteil einen Wasserspeicher und je Zone einen Estrich- und einen effektiven Raumspeicher. Rohrvolumen aus Innendurchmesser und Länge mal 1,163 Wh/(l K) ergibt die Wasserkapazität. Durchfluss mal 1,163 W/(l/h K) mal Temperaturdifferenz zwischen gemischtem Zulauf und Wasser liefert die Leistung. Der Streckenanteil gewichtet den Durchfluss. Bei unbekanntem Durchfluss teilen sich Zweige am selben Ventil den Ersatzwert. Fremde Durchgangsleitungen, Sonne, Bewohner und Nachbarräume sind im Versuch nicht separat aufgelöst.

Die Wärmeflüsse durchs Rohr, über die Bodenoberfläche und nach außen folgen jeweils Leitwert mal Temperaturdifferenz. Interne Flüsse gehen mit entgegengesetztem Vorzeichen in die Nachbarknoten ein. Ein impliziter Schritt dauert höchstens fünf Minuten. Der Ventilhub folgt einer gemeinsamen linearen Rampe in Minuten mit begrenzter Geschwindigkeit. Er wird über den Schritt gemittelt. Die Anforderung der Pumpe skaliert den zeitlich gemittelten Durchfluss. Die Rampe ist eine Annahme aus der Inbetriebnahme. Der erste positive Zählerwert belegt weder Totzeit noch vollständige Öffnung. Raumwerte passen diese Zeiten nicht an.

Der Vorlauf ist der angenommene gemischte Vorlauf. Für die Initialisierung gelten die letzten maximal zwölf Stunden ununterbrochener Befehle, mindestens vier als vorläufige Prüfannahme. Alle Speicher starten auf dem ersten verfügbaren Raumwert, ersatzweise dem aktuellen. Während der Initialisierung setzt ein gültiger Raumwert die Randbedingung, bei Messlücken läuft der Raumknoten frei. Ab dem aktuellen Messwert gelten konstante Außen- und Vorlauftemperatur, eine Stunde unveränderte Anforderung und anschließend Pumpenstillstand. Bei fehlenden Voraussetzungen, Lüftung oder Erholung greift das bisherige Verfahren. Das Szenario ist keine Vorhersage künftiger Schaltentscheidungen. Die Phasen dienen nur der Beschreibung.

Je älter die Ausgabe relativ zum Kurvenstand, desto blauer erscheint der Archivpunkt. Bei Überlagerung zeigen Verbindungslinien die Zielstundenmitte. Die Detailauswahl nennt Ausgabezeit und Horizont. Das Stundenmittel ist kein Momentanwert.

## Nachträglicher Messabgleich

Beim Start und im Minutenlauf sucht OBSERVE innerhalb der siebentägigen Aufbewahrung auch nach bereits als fehlend markierten Istwerten. Ein Durchlauf umfasst maximal 24 Zielstunden. Der Recorder erhält mindestens zwei Minuten Zeit für ausstehende Schreibvorgänge. Bei verzögerten Ergebnissen bleibt die Abfrage vorgemerkt. Nach einem Ausfall erfolgt ein neuer Versuch nach fünf Minuten, bei weiter unzureichender Abdeckung nach einer Stunde. Bestätigte Temperaturmittel bleiben erhalten. Die Messidentität und die für den Zeitraum gültigen Altersgrenzen müssen passen. Eine nachträgliche Modellschätzung darf keine fehlende Messung ersetzen.

## Lokal einrichten

1. Im OBSERVE-Panel als Administrator die externen Signale mit der passenden Rolle binden. Bei Temperatursensoren, Leistung und CO₂ ein zur Meldehäufigkeit passendes Höchstalter angeben. CO₂ verwendet ppm, Leistung W oder kW. Leistung je Kategorie nur aus disjunkten Teilmessungen summieren.
2. Das [synthetische Profil](../../examples/room_forecast_v2.json) anpassen. Jede Zone benötigt je einen eigenen Temperaturmesspunkt, mindestens einen Fensterkontakt, eine positive Fläche und Höhe sowie mindestens einen eigenen Heizkreis. Jeder Teilweg enthält die im Raum liegenden Meter. Die Summe je Kreis darf dessen Rohrlänge nicht überschreiten. Durchlaufende Leitungen anderer Räume als `own: false` kennzeichnen. Kreise mit gleichem Ventilbefehl bleiben hydraulisch uneindeutig.
3. Das JSON im Panel speichern. Ein eingelernter Parametersatz besteht aus einem Koeffizientensatz je Horizont und Zone. Die Beispielwerte testen die Integration und sind ungeeignet für Aussagen über eine reale Wohnung. Eine komplette Konfiguration nach Schema 1 bleibt gültig. Als optionaler Eintrag `legacy` in Schema 2 ermöglicht sie eine Vergleichsprognose für Zonen mit identischem Schlüssel und Temperaturfühler. Optionale Bindungen nach dem ersten Anlegen durch erneutes Speichern des Profils übernehmen.
4. Ein bestehendes Dashboard kann die Karte `custom:thermotwin-room-forecast` einbinden. Unter „Vergleichswerte“ erscheinen das vorherige Stundenmittel und je nach Verfügbarkeit alte Prognose und Ruheprognose. Die Lüftungsannahme zum Ausgabezeitpunkt bleibt von der laufend aktualisierten Vorschau getrennt. Das JSON-Literal `null` deaktiviert künftige Prognosen.

## Weitere Zielstunden konfigurieren

Im Objekt `models` der jeweiligen Zone bleiben die Schlüssel `"1"` und `"3"` erforderlich. Für jeden weiteren Horizont einen separat trainierten Koeffizientensatz unter `"6"`, `"12"` oder `"24"` hinzufügen. Ausgelassene Horizonte erhalten keine Prognose. Schema 1 bleibt unverändert. Vor der Verwendung das Profil in einer isolierten Installation prüfen. Frühere Softwarestände akzeptieren die neuen Schlüssel und Speichermerkmale nicht. Vor einem Rückweg das bisherige Profil sichern und wieder einsetzen.

Eine Ausgabe um 12 Uhr für +24 h bezieht sich bei unveränderter Ortszeit auf 11 bis 12 Uhr am Folgetag. Der Abstand wird in verstrichenen Stunden bestimmt. Das Journal ergänzt die bestätigte Messung erst nach Ablauf der Zielstunde. Reduzierte Fortschreibung bei unvollständiger Historie, CO₂-Ausblick und Fenstervergleich bleiben auf die kurzen Horizonte beschränkt. Es gibt keine Übertragung einer kurzfristigen Lüftungsannahme auf den ganzen Tag.

## Auswertung

Seit Version 0.14.0 prüft OBSERVE beim Start und danach jede Minute für alle aktiven Messbindungen, ob im Recorder ein passender Zustand vorliegt. Die Auswahl ist unabhängig vom Prognoseprofil. Für die Prognose nach Schema 2 liest ThermoTwin ausschließlich für die gebundenen Modelleingänge die letzten 24 Stunden und den vorangehenden Zustand. Die Registry-Identität und die zeitliche Zuordnung müssen passen. Die Abfragen verändern den Recorder nicht.

Für bestätigte Recorder-Signale hält ThermoTwin neue direkte Beobachtungen und ihre zeitliche Abdeckung in einem flüchtigen Puffer. Er umfasst bis zu 14 Stunden und bei durchgängiger Beobachtung den vorangehenden Zustand. Die Obergrenzen von 8.192 Meldungen je Signal und 32.768 insgesamt können diesen Zeitraum verkürzen. So lassen sich etwa unveränderte Sensorberichte, neuere Zustandswechsel und noch nicht vom Recorder übernommene Werte berücksichtigen. Nach einem Neustart steht dieser Puffer nicht mehr zur Verfügung. Was der Recorder nicht aufgezeichnet hat, lässt sich dann gegebenenfalls nicht mehr rekonstruieren.

Die Prognosekarte zeigt unter „Messsignale“, wie viele aktive Messbindungen der Recorder abdeckt und wie viele ins Journal schreiben. Auch Signale außerhalb des Profils zählen mit. Wettervorhersagen haben ein eigenes Archiv. Fehlt der Nachweis für ein Messsignal, schreibt ThermoTwin dessen neue Meldungen ins Journal. Beim Start und beim Wechsel der Datenquelle können einzelne Werte auch ins Journal gelangen. Die Prüfung umfasst die Verfügbarkeit des Recorders, seine Filter und den lesbaren Verlauf. Sie bestätigt nicht jede einzelne Schreiboperation des Recorders. Die ältere Prognose nach Schema 1 und der einstündige Qualitätsbericht verwenden direkte Beobachtungen aus Puffer und Journal. Nach einem Neustart können dort Lücken bleiben, bis sich der Puffer wieder gefüllt hat. Bereits gespeicherte Messungen bleiben der bisherigen Aufbewahrungsregel unterworfen. Die Änderung verringert neue Schreibvorgänge. Die bestehende Datenbank wird beim Update nicht verkleinert. Profil, Bindungen, Prognosen mit späterem Messabgleich, manuelle Ablesungen und das Wettervorhersagearchiv bleiben dauerhaft auf dem bisherigen Speicherweg.

Für das thermische Modell müssen die letzten drei abgeschlossenen Stunden ausreichend belegt sein. Zeitgewichtete Stundenmittel benötigen 95 % Abdeckung. Direkte Beobachtungen ergänzen den Recorder, ohne dieselben Zeitabschnitte zweimal zu zählen. Die Karte kennzeichnet über die Altersgrenze fortgeschriebene Temperaturen und ersatzweise herangezogene Stundenmittel als Schätzungen. Ein expliziter Ausfall unterbricht die Fortschreibung. Die aufklappbare Diagnose nennt Sensor, Stundenbeginn und Grund. Reicht die Historie nicht aus, kann eine vereinfachte Prognose den aktuellen gültigen Raumwert konstant halten. Sie sollte bei der Modellbewertung getrennt ausgewertet werden.

Der Stundenlauf beginnt 30 Sekunden nach der vollen Stunde. Eingaben bleiben auf die Zeit vor der Stundengrenze beschränkt. Ein verpasster Stichtag wird übersprungen. Der Messabgleich kann neben direkten Beobachtungen auch frische, identitätsgeprüfte Recorder-Rohwerte verwenden. Überalterte Fortschreibungen und geschätzte Stundenwerte bestätigen keine Prognose. Für eine bestätigte Fensteröffnung bleibt eine direkt beobachtete Flanke erforderlich. ThermoTwin verwahrt die Prognosen beim Stundenlauf sieben Tage ab Zielende und zeigt die letzten 48 Stunden an. Die Ausgabezeit, Zielstunde, Messidentität und der SHA-256-Fingerabdruck des gebundenen Profils bleiben bei der späteren Ergänzung des Istwerts unverändert.

Der Algorithmus in [room_thermal.py](../../custom_components/thermotwin/room_thermal.py) berechnet die Änderung gegenüber dem letzten Raumstundenmittel. Jeder Koeffizient multipliziert genau einen dort benannten Einfluss. Optionale Größen wirken bei Ausfall neutral. Die Tagesphase ist auf UTC bezogen. Der zusätzliche thermische Verlauf setzt sich aus Lufttrend, sechs Stunden Trägheit, Außen- und Nachbarabstand, Flurtrend, Lüftung, Heizvorgeschichte und optionalen Last- und CO₂-Werten zusammen. Die Anpassung erfolgt offline. Für eine belastbare Bewertung gemeinsame Parameter und Raumkorrekturen nur anhand früherer Zielstunden schätzen, vor der Prüfung einfrieren und immer an identischen Zeitpunkten vergleichen.

- Der schnelle Wärmeeintrag gewichtet die drei letzten Stunden mit 60, 30 und 10 Prozent. Bodenwärme verwendet bis zu zwölf Stunden mit vier Stunden Halbwertszeit. Bei verkürzter Vorgeschichte erscheint ein Hinweis.
- Pumpen- und Ventilanforderung werden zeitgleich ausgewertet. Teillast entspricht einem geschätzten Tastgrad. Eine gemessene Spreizung zählt nur bei einer vollen Stunde durchgehender 100-%-Anforderung nach mindestens zehn Minuten Vorlauf, einem eindeutig ansteuerbaren Strang und einer plausiblen Differenz von 2 bis 40 K. Andernfalls gilt eine Referenzspreizung von 12 K. Ohne geschätzten Durchfluss dient 100 l/h als reine Skalierung des Index. Bei geänderten Durchflussbegrenzern oder Pumpeneinstellungen das Modell neu prüfen. Druck, tatsächlicher Volumenstrom und Ventilstellung werden nicht gemessen.
- Für den parallelen Ruhevergleich müssen alle konfigurierten Ventile, die Pumpe und sämtliche konfigurierten Kontakte sechs Stunden durchgehend inaktiv sein. Dafür unter `contacts` auch Kontakte außerhalb der modellierten Zonen hinterlegen. Der Vergleich hält die Raumtemperatur konstant und löst keine Umschaltung aus.
- Ein fehlender optionaler Nachbar-, Leistungs-, CO₂- oder Rohrwert verhindert keine Temperaturprognose. Eine ungültige Außentemperatur wird nach Möglichkeit durch `fallback_outdoor` ersetzt. Fehlen beide Quellen, bleibt bei frischem Raumwert die vereinfachte Prognose möglich.

## Wärmespeicher und Modellprüfung

Die thermische Raumprognose kann vier weitere Merkmale verwenden. Ohne entsprechende Koeffizienten bleibt die Berechnung bestehender Profile unverändert.

- `slab_own` und `slab_cross` beschreiben den verzögerten Wärmefluss eigener und durchlaufender Leitungen. Der flächenbezogene Wärmeeintrag durchläuft zwei hintereinander geschaltete Speicher. Der erste gibt Wärme an den zweiten ab, der zweite an den Raum. Die angenommenen Halbwertszeiten von einer und vier Stunden sind Modellannahmen. Je volle Stunde wird der lineare Übergang bei konstantem Eingang analytisch integriert. Beide Speicher beginnen am Anfang des höchstens zwölfstündigen Fensters leer. Eine fehlende ältere Stunde bringt keine neue Energie ein. Vorhandene Speicher kühlen weiter ab.
- Die Leistungsmerkmale sind auf 50 W/m² normiert. `heating_tail` gewichtet den eigenen verzögerten Wärmefluss mit dem inaktiven Anteil der letzten Stunde. `mass_gap` ist die Differenz zwischen der mittleren Raumtemperatur der vorangehenden sechs Stunden mit geschlossenen Fenstern und der aktuellen Stundentemperatur. Ohne geeignete Stunde ist die Differenz neutral.
- Diese Größen sind Schätzungen. Der physikalische Modellkern führt Raumluft, Bodenbereiche und Gebäudemasse separat. Prozess- und Messabweichungen wirken getrennt. Bei stehender Pumpe setzt flussgetragene Leistung einen ausdrücklich belegten sekundären Zirkulationspfad und gemessenen Vorlauf voraus. Dieser Beleg gilt nur für einen einzelnen beobachteten Integrationsschritt ohne Ereigniswechsel. Er wird weder im Stundenmodell noch im Zustandsbeobachter, Lernverfahren oder Planer fortgeschrieben. Ein als gemessen gekennzeichneter sekundärer Pumpenfluss oberhalb der Pumpenkapazität oder bei Stillstand wird zurückgewiesen.

Zur Prüfung jede Prognoselänge separat mit abgeschlossenen Zielstunden vor dem Stichtag anpassen. Historische Durchflussversuche erst ab Versuchsende verwenden. Bei festem Parametersatz nur das bis zur Ausgabe bekannte Messfenster aktualisieren. Die letzte vollständige Stunde, das Modell ohne zusätzliche Zustände und das erweiterte Modell an denselben Zielzeiten vergleichen. Tageswechsel einschließlich Sommerzeit zulassen. Je Zone und Betriebsfall Abdeckung, Anzahl unterschiedlicher Heiztage, mittleren absoluten Fehler, systematische Abweichung und große Fehler ausweisen. Überlappende Stunden sind keine unabhängigen Versuche.

Der passive [Szenarienvergleich](../../custom_components/thermotwin/model_identification.py) des Zustandsmodells verwirft für den Vergleich unbekannte Kreiskombinationen, ungewohnte Einzelanteile oder Summen je Kombination und Werte außerhalb der Lernbereiche für Durchfluss, Außen- und Vorlauftemperatur. Die Unsicherheit steigt. Diese Vorprüfung erteilt keine Steuerfreigabe. Die Stundenprognose und der Mehrstart-Fit des Zustandsmodells sind getrennte Verfahren. Eine lokale Auswertung von Stundenmitteln belegt weder das Live-Eintreffen der Rohdaten noch die Wirkung einer geänderten Fahrweise.

[Ausführbare Prüffälle für Speicher und Lerngrenzen](../../tests/test_p1_storage.py) · [Physik](../../tests/test_p1_physics.py) · [Zielstunden](../../tests/test_p1_horizons.py)

## Lüftungsenergie

Bei mindestens 1.500 ppm oder einem robusten Anstieg bis zur Schwelle innerhalb des Horizonts wird genau eine Lüftung betrachtet. Ein Anstieg benötigt mindestens drei Werte über zehn Minuten aus den letzten 30 Minuten. Messlücken über zehn Minuten und Öffnungen trennen die Segmente. Fehlende aktuelle Werte erlauben keine Schwellenprognose. Die Messung muss höchstens zehn Minuten alt sein. Offene Fenster erhalten kein zweites künftiges Ereignis.

Für das Einzonenmodell mit angenommenen 420 ppm Außenluft ergibt sich der effektive Luftwechsel als `-ln((CO₂_nachher − 420) / (CO₂_vorher − 420))`. Eine typische Öffnung kostet näherungsweise `0,336 × Fläche × Höhe × Luftwechsel × max(Innentemperatur − Außentemperatur, 0)` Wh. Die Wahrscheinlichkeit einer tatsächlichen Öffnung gewichtet diesen Szenariowert. Die bei `opening` hinterlegten Tripel bestehen aus Mittelwert, unterer und oberer Wahrscheinlichkeit. Die Bandbreite kombiniert Grenzen der Luftwechsel und der Wahrscheinlichkeit. Eine Schätzung aus mehreren Zonen wird gekennzeichnet.

Die Horizonte überlappen sich. Die Karte bildet weder Summen über Vorschauen oder Räume noch einen fortgeschriebenen Energiebedarf. So kann eine gemeinsame Lüftung keine mehrfach verbuchte Wohnungssumme erzeugen. Beobachtete Erholung nach 60 Minuten schließt mögliche Wärme aus Wänden, Boden, Nachbarräumen und laufender Heizung ein. Ihr jeweiliger Anteil bleibt offen. Der Luftwärmeverlust allein legt die nötige Heizenergie nicht fest.

## Grenzen zur späteren Planung

Eine künftige Regelung kann den unteren und oberen Abstand zum Nominalwert als Minimum und Maximum darstellen. Getrennte Szenarien mit und ohne zunächst erwartete Lüftung sollen Mindesttemperatur zum Nutzungsbeginn, die Frist zum Nominalwert, Nachwärme und eine mögliche Überschreitung der Obergrenze prüfen. Bei unvereinbaren Vorgaben braucht es eine sichtbare Konfliktmeldung. OBSERVE liest keine Komfortprogramme und gibt keine Stellwerte aus.

## SHADOW-Impulsvergleich

SHADOW ist eine optionale passive Vergleichsrechnung innerhalb von OBSERVE. Der Abschnitt in der Prognosekarte vergleicht für dieselbe Ausgangslage alternative Dauern je Ventilgruppe. Er hat keinen Zugriff auf die Steuerung. Ohne Temperaturziel berechnet er die erwartete Mehrtemperatur. Eine erforderliche Laufzeit oder Heizenergie in kWh lässt sich daraus allein nicht bestimmen.

### Einrichtung und Lesebeispiel

1. Im privaten Schema-2-Profil der gewünschten Zone ein Objekt `shadow` mit `baseline` und `groups` ergänzen. Einträge ohne dieses Objekt behalten die bisherige Darstellung. Vor dem Import ein kompatibles früheres Profil aufbewahren.
2. Unter `baseline` für die fünf Zeithorizonte separat angepasste Koeffizienten hinterlegen. Die Referenz setzt ab der Stundengrenze keine weitere eigene Heizanforderung an. Nachwärme und der aktuelle Gebäudezustand wirken weiter. Das reguläre Modell unter `models` kann implizit die bisher übliche Weiterheizung beinhalten und darf deshalb nicht ungeprüft als Basis dienen.
3. Je unabhängig angefordertem eigenen Ventil unter `groups` genau einen eigenen Kreisschlüssel angeben. Gemeinsam geschaltete Schleifen haben eine gemeinsame Verstärkung. `gain_k_per_h` ist der nichtnegative Modellfaktor in K pro Stunde Vollanforderung. `training_days` zählt unterschiedliche Lerntage mit mindestens zwei Stunden gemeinsamer Anforderung der Pumpe und dieses Ventils.
4. In der Karte den Vergleich der Zone öffnen. Die Stundengrenze ist der gemeinsame Modellstart. Ein 15-Minuten-Impuls ab 12 Uhr endet modellseitig um 12:15 Uhr. Der angezeigte Wert für drei Stunden gilt für das Mittel von 14 bis 15 Uhr. Die Alternativen nicht summieren. Der Vergleich wird beim Abruf neu gerechnet und bleibt außerhalb des Prognosejournals.

Synthetisches Beispiel für eine Zone mit nur einem Ventil und dem eigenen Kreisschlüssel `loop`. Die absichtlich konstant gehaltene Basis und der frei gewählte Beispielgewinn dienen nur dem Funktionstest.

```json
{
  "shadow": {
    "baseline": {
      "1": {"intercept": 0}, "3": {"intercept": 0}, "6": {"intercept": 0},
      "12": {"intercept": 0}, "24": {"intercept": 0}
    },
    "groups": {"loop": {"gain_k_per_h": 0.5, "training_days": 0}}
  }
}
```

### Rechenweg und Nachweisgrenze

[Das Impulsmodell](../../custom_components/thermotwin/room_shadow.py) berechnet die Abweichung zur Basis mit zwei linear gekoppelten Speichern. Für den zusätzlichen Wärmeeintrag S und die normierte Raumreaktion T gelten `dS/dt = u − a S` und `dT/dt = a S − b T`. Beide Abweichungen starten bei null. Die Raten sind ln(2)/4 und ln(2)/12 je Stunde. Diese Halbwertszeiten von vier und zwölf Stunden sind Modellannahmen. Die gemeinsame Vollanforderung u beträgt während des Impulses eins und danach null. Der Faktor der Gruppe multipliziert das analytisch integrierte Stundenmittel von T. Bei einem 120-Minuten-Impuls kann die zweite Stunde noch keine Auswirkung auf das Mittel der ersten Stunde haben.

Zur Anpassung vollständige Pumpen- und Ventilverläufe zeitgleich auswerten. Anteilig angeforderte Leistung kann zeitanteilig angenähert werden. Sie belegt keine einzelne Schaltflanke. Die tatsächliche Reaktion hängt unter anderem von Vorlauf, Begrenzerstellung, weiteren Kreisen und der Ausgangstemperatur des Bodens ab. Änderungen dieser Bedingungen erfordern eine erneute Prüfung.

Für die historische Prüfung vorab Stichtage festlegen und nur vollständig abgeschlossene Lernziele verwenden. Auf späteren Tagen das gemessene Temperaturmittel mit der Rechnung für den bekannten Befehlsverlauf und mit der Basis vergleichen. Ein solcher bedingter Rücktest kennt den späteren Heizverlauf als Versuchsvorgabe. Er belegt weder die Vorhersagbarkeit der Bedienung noch die tatsächlich unbeobachtete Temperatur ohne Heizung. Exakt abgegrenzte Einzelimpulse, parallele Kreise, Teilanforderungen, Fensteröffnungen und Messlücken getrennt ausweisen. Ein langer Heizlauf ist kein Nachweis für das Verhalten nach einem kurzen Abschalten.

Fehlt die zwölfstündige Anforderungshistorie oder eine benötigte Zuordnung, ist der Fensterzustand offen oder unbekannt oder läuft bereits eine eigene Anforderung, bleibt der Vergleich aus. Auch eine bereits beendete Öffnung oder eigene Anforderung seit Stundenbeginn unterbricht den Vergleich bis zur nächsten Stundengrenze. Für den Einfluss parallel betriebener Kreise muss bei eigener Anforderung in der letzten abgeschlossenen Stunde auch die Anforderung aller fremden Kreise für diese Stunde bekannt sein. Ein regulärer Ausblick kann weiterhin verfügbar sein. Keine Standortdaten oder trainierten Parameter in öffentliche Beispieldateien übernehmen.

## SHADOW-Heizplan

Mit einem optionalen Tagesprogramm im privaten Schema-2-Profil beantwortet die Karte je Zone die Frage, welche Zeitfenster im Modell zur Einhaltung eines Temperaturbands beitragen könnten. Der Abruf setzt einen verfügbaren Impulsvergleich voraus. Ein laufender eigener Heizvorgang, offene oder unbekannte Fenster und fehlende Anforderungshistorie sperren beide Rechnungen. Das Ergebnis ist eine Momentaufnahme. Es gibt keine Übertragung an die Wochenprogramme, keine Speicherung als reguläre Prognose und keine Schaltaufträge.

### Testprogramm hinzufügen

Im vorhandenen Objekt `zones.<zone>.shadow` neben `baseline` und `groups` das Feld `schedule` ergänzen. Der folgende Ausschnitt zeigt fiktive Testwerte. Es gibt keine Vorgaben ab Werk.

```json
{
  "schedule": {
    "timezone": "Europe/Berlin",
    "periods": [
      {"hour": 7, "minimum_c": 19, "nominal_c": 20, "maximum_c": 21, "grace_hours": 1},
      {"hour": 21, "minimum_c": 17, "nominal_c": 18, "maximum_c": 20, "grace_hours": 2}
    ]
  }
}
```

Die Zeiten gelten täglich in der angegebenen IANA-Zeitzone. Eine bis 24 eindeutige ganze Stunden von 0 bis 23 stehen aufsteigend im Profil. Die letzte Periode reicht bis zum ersten Wechsel am Folgetag. Bei einer einzigen Periode gilt ein ganzer Tag. Die drei Werte liegen aufsteigend oder gleich zwischen 5 und 35 °C. Die Frist in ganzen Stunden ab null ist kürzer als die Periode. Zum Entfernen des Plans das Feld `schedule` wieder entfernen. Der Impulsvergleich bleibt verfügbar.

### Einen Plan lesen

In der Prognosekarte den Heizplan der Zone öffnen. Der Modellstart ist die letzte volle UTC-Stunde. Die nächsten 24 Stundenenden und alle Intervalle erscheinen in Profilzeit. Ein Ziel um 07 Uhr wird am Mittel von 06 bis 07 Uhr geprüft. Im Beispiel gilt ab 07 Uhr mindestens 19 °C, ab 08 Uhr zusätzlich das Nominalziel 20 °C. Beide Prüfungen laufen bis zum Wechsel weiter. Die Frist folgt der lokalen Uhr. Beim Zeitwechsel zählt eine doppelte Stunde zweimal mit demselben Band, eine fehlende Stunde entfällt. Bei Zeitzonen mit angebrochenen Stunden greift eine Änderung am nächsten Rasterpunkt.

Die Basis ohne neue eigene Anforderung enthält den bisherigen Ladezustand des Bodens. Zwischen den Modellstunden 1, 3, 6, 12 und 24 wird linear interpoliert. Die Suche beginnt beim nächsten noch vollständig verfügbaren Viertelstundenblock. Sie addiert die verzögerten Beiträge der beiden Speicher aus dem Impulsvergleich einschließlich des Nachlaufs nach dem Abschalten. Pro Zone kann je Block eine Ventilgruppe volle gemeinsame Anforderung erhalten. Benachbarte Blöcke derselben Gruppe bilden ein Intervall.

1. Kein zusätzlicher Beitrag darf eine stündliche Obergrenze verletzen oder eine ohnehin vorhandene Überschreitung verstärken, auch wenn eine erwartete Lüftung ausbleibt.
2. Zuerst werden die Mindestwerte chronologisch bearbeitet, danach die fälligen Nominalziele. Für jedes noch offene Ziel zählt der größte nutzbare Temperaturbeitrag. Bei Gleichstand hat der kleinere Überschuss Vorrang, dann der spätere Block.
3. Die Karte nennt offene Abstände in K. Eine Lücke bedeutet, dass die schrittweise Suche das Ziel verfehlt hat. Sie beweist keine physikalische Unmöglichkeit. Ein leeres Intervallverzeichnis kann auch durch eine spätere Obergrenze entstehen.

### Lüftung und Grenzen

Die vorhandene CO₂-Schätzung für drei Stunden liefert höchstens eine bedingte Öffnung ab der gemessenen oder erwarteten Schwelle. Viertelstunden, die sich mit der bekannten Öffnungsdauer überschneiden, bleiben frei. Die Temperatur sinkt im Szenario linear bis zum Schließen und erholt sich in einer Stunde um den historisch geschätzten Betrag, höchstens bis zur trockenen Kurve. Der Rest klingt mit angenommener Halbwertszeit von zwölf Stunden ab. Die Stundenmittel entstehen durch Integration. Der Luftwärmeverlust in Wh bleibt eine separate Angabe. Er wird kein zweites Mal als Temperaturabzug verrechnet.

Bei unbekanntem CO₂-Verlauf oder ungeeigneter Temperaturreaktion gibt es nur die Rechnung ohne Temperaturabzug und einen Hinweis. Ein Luftwärmeverlust kann auch ohne quantifizierbaren Temperaturabfall verfügbar sein. Weitere Öffnungen, Spitzen innerhalb einer Stunde und Nachwärme jenseits der 24 Stunden sind ungeprüft. Insbesondere spät im Horizont kann eine günstige Rechnung spätere Überschreitungen übersehen. Die Zonenergebnisse sind unabhängig, ohne hydraulische Gesamtoptimierung, Mindestschaltzeiten oder Umrechnung in bezogene Energie. Die Karte liefert weder einen Nachweis der realen Zielerreichung noch eine Freigabe zur Steuerung.

Versteht der Browser die Profilzeitzone nicht, sind die Anzeigezeiten ausdrücklich als UTC gekennzeichnet. Die Berechnung verwendet weiterhin die Profilzeitzone. Kleine positive Konflikte unterhalb der Rundungsgrenze werden als kleiner als 0,01 K angezeigt.

## SHADOW-Gesamtplan

Der Gesamtplan vergleicht alle im privaten Profil eingerichteten Luftzonen an einer gemeinsamen Pumpe. Er erscheint vor den bisherigen Einzelplänen. Diese bleiben unabhängige Alternativen. Sie dürfen nicht zum Gesamtplan addiert werden.

### Einrichtung

Jede Zone benötigt einen [SHADOW-Heizplan](#shadow-heizplan). Ein Ventil darf nur einer Zone gehören. Es darf mehrere Abgänge schalten und als Transitweg durch andere Zonen führen. Im Schema-2-Profil auf oberster Ebene neben `zones` den Schlüssel `shadow_joint` ergänzen. Ein leeres Objekt aktiviert die Vergleichsrechnung ohne zusätzliche Obergrenzen. Entfernen des Schlüssels schaltet nur diese Ansicht ab.

Das folgende Fragment zeigt zwei optionale Rechengrenzen mit fiktiven Testwerten.

```json
{
  "shadow_joint": {
    "max_groups": 2,
    "max_flow_lph": 250
  }
}
```

- `max_groups` ist eine ganze Zahl von 1 bis 32 und zählt gleichzeitige Ventilgruppen. Ein gemeinsam geschaltetes Ventil zählt einmal.
- `max_flow_lph` ist ein positiver endlicher Wert in Litern pro Stunde für die Summe aller modellierten offenen Abgänge auf der Heizkreisseite. Der Primärdurchfluss vor einem Mischer ist hierfür ungeeignet. Beide Grenzen können unabhängig fehlen oder `null` sein.
- Unter `circuits` wird je Abgang die bereits vorhandene Referenz `flow_lph` verwendet. Bei mehreren Abgängen an einem Ventil ist der Gruppenwert nur bekannt, wenn alle Einzelwerte vorhanden sind. Der angezeigte Schlüssel steht für die gesamte Gruppe. Bei einem Durchflusslimit sind unbekannte Gruppen ausgeschlossen. Ohne Limit bleiben sie möglich. In betroffenen Intervallen bleibt der Durchfluss unbekannt, ebenso Tagesspitze und Gesamtvolumen.

### Planung und Ablesung

Alle Zonen müssen zum selben Modellstart auswertbar sein. Die Pumpe muss im Modell vom Stundenanker bis zum Abruf durchgehend aus sein. Zulässige Schätzungen zählen dabei auch für die bisherige Lauf- und Pausendauer. Eine nach der [Lückenprüfung](#kurze-messlücken-in-shadow) verbleibende Unterbrechung des Pumpenverlaufs sperrt die gemeinsame Rechnung. Die Zone mit der größten offenen Abweichung zur jeweiligen Zielstunde erhält zuerst einen geeigneten freien Viertelstundenblock. Die Suche prüft die Mindestziele chronologisch vor den fälligen Nominalzielen. Eine Zone belegt höchstens eine Gruppe pro Block. Sie verwendet die Fensterprognose ihres Einzelplans. Die Grenzen für Anzahl und Durchfluss gelten bereits bei der Auswahl.

Die Wärmebeiträge laufen nach dem Ende des 24-Stunden-Plans bis Stunde 48 weiter. Für Stunden 25 bis 48 bleibt die unbeheizte Basis der 24. Stunde konstant. Es kommen weder neue Heizintervalle noch weitere Lüftungen hinzu. Die Obergrenzen folgen weiterhin dem lokalen Tagesprogramm. Auch bei ausbleibender Lüftung darf im Stundenmittel keine neue oder höhere Überschreitung entstehen. Eine Überschreitung allein durch die Basis bleibt sichtbar. Die Nachlaufspitze in K beschreibt nur den zusätzlichen Beitrag der geplanten Intervalle. Der Folgezeitraum ist eine Modellprüfung der Restwärme und keine validierte Vorhersage des Wetters oder der Raumtemperatur am nächsten Tag.

Zum Bündeln verschiebt die Suche einzeln belegte Viertelstunden auf schon laufende Pumpenfenster, sofern kein stündliches Komfortdefizit wächst und keine Grenze verletzt wird. Sie darf dabei keinen Lauf teilen. Zusammenhängende Blöcke zählen als ein Start, auch wenn die Gruppen wechseln. Die Gesamtzeit ist die Vereinigung der belegten Zeitabschnitte. Die Parallelzeit umfasst Abschnitte mit mindestens zwei Gruppen. Das Volumen in Litern ergibt sich aus der Summe der Durchflüsse mal jeweiliger Laufzeit in Stunden. Der Vergleichswert aus den Einzelplänen ist deren zeitliche Vereinigung ohne gemeinsame Grenzen oder Nachlaufprüfung am Folgetag.

Die Rechnung unterstellt eine gemeinsame Konstantdruckpumpe, unveränderte Vorlaufbegrenzer und additive Referenzströme. Sie bildet keine gemessene Pumpenkennlinie ab. Nicht modellierte Ventile gelten für dieses Szenario als geschlossen. Der gelernte Temperaturbeitrag pro Ventilgruppe bleibt unverändert. Ohne Messung des parallelen Arbeitspunkts ist die Übertragbarkeit der Einzelwerte offen. Die schrittweise Suche garantiert kein globales Optimum. Pumpenminuten sind keine elektrische oder thermische Energieeinsparung. Es gibt keine Schaltberechtigung, keine neuen Messabfragen und keine zusätzlichen Prognoseeinträge.

## SHADOW-Neuplanung

Im Schema 2 aktiviert `"shadow_joint": {"rolling": true}` die zusätzliche Sicht
`shadow_rolling`. Bestehende Grenzen `max_groups` und `max_flow_lph` im selben
Objekt beibehalten. Jede Zone benötigt weiterhin ein vollständiges Testband
und je Ventilgruppe eine kalibrierte Wirkung. Ohne die Option bleibt die Karte
unverändert. Der bisherige Gesamtplan bleibt auf Pumpenruhe beschränkt.

Die geöffnete Karte fordert den Bericht regelmäßig neu an. Auch bei laufender
Heizanforderung wird aus den dann belegten Messungen ein neuer Vergleich
gerechnet. Es gibt keinen eigenständigen Hintergrundplaner, keinen
Schaltauftrag und keine Fortschreibung früherer Planentscheidungen.
`calculated_at` bezeichnet den Abruf, `anchor` die letzte volle UTC-Stunde und
`next_start` den ersten noch vollständig verfügbaren Viertelstundenblock.
`active_groups` sind beobachtete Anforderungen unmittelbar vor dem Abruf,
`next_groups` die hypothetische Belegung genau dieses Blocks. Die Pumpenzeit
und die Zahl der Laufblöcke beziehen sich nur auf den neuen Plan. Ein erster
Block kann einen laufenden Vorgang fortsetzen. Die Restzeit einer angebrochenen
Viertelstunde bleibt ohne zusätzliche Wärmegutschrift. Die Ziele enden 24 Stunden
nach dem Anker, die Nachlaufkontrolle nach 48 Stunden.

* Die letzten zwölf abgeschlossenen Stunden liefern die Heizvorgeschichte.
  `slab_wh_m2` ist der modellierte Bodeninhalt aus eigenen und durchlaufenden
  Leitungen am Anker. Sein Temperatureinfluss steckt bereits in den angepassten
  Merkmalen. Seitdem zählt pro Ventil die beobachtete oder nach der Lückenprüfung rekonstruierte zeitliche Überschneidung
  mit der Pumpe, gewichtet mit beiden Anforderungsanteilen. `elapsed_delta_k`
  zeigt deren zusätzliche Wirkung bis Stunde 48. Ein Teillastanteil ist kein
  Beleg für die Schaltphase oder den tatsächlichen Durchfluss.
* Aus dem lokalen Wetterarchiv wird bei genau einer aktiven beobachteten
  lokalen Wetterbindung die zum Abruf bekannte Fassung je exakter Zielstunde
  verwendet. Ausgabe und Empfang dürfen nicht in der Zukunft liegen.
  Fehlt die Ausgabezeit, zählt der Empfang. `weather_hours` zählt verfügbare
  Stunden. `missing_weather_hours` enthält fehlende Zielstunden ab Anker. Bei Lücken gilt weiterhin der Außenwert der letzten vollen Stunde.
  Die mittlere Abweichung bis zur Zielstunde wird mit dem nichtnegativen
  interpolierten Modellkoeffizienten für 10 K Außendifferenz gewichtet.
  Das ist eine prüfbare Näherung. Ein Koeffizient von null hat keine Wirkung.
  Nach Stunde 24 bleibt die wetterbereinigte Basis konstant, die zusätzliche
  Wirkung der beobachteten und durchgespielten Impulse klingt weiter ab.
* Ein aktuell offenes Fenster hält die Zone für die gesamte Vorschau frei.
  Nach dem Schließen ist sie beim nächsten Abruf wieder verfügbar. Bei einer
  neuen Öffnung nach geschlossenem Stundenanker wird ein bereits gemessener Temperaturabfall
  gegenüber dem letzten Stundenmittel vorläufig mit einstündiger Halbwertszeit
  abgebaut. Abgeschlossene Stunden nutzen die gelernten Erholungsmerkmale.
  Bei durchgängig geschlossenem Fenster bleibt das letzte vollständige
  Stundenmittel die Lufttemperaturbasis bis zur nächsten vollen Stunde.
  Der aktuelle Raumwert muss auch zwischen diesen Zeitpunkten gültig sein.
  Eine bevorstehende CO₂-Lüftung wird wie im Tagesplan berücksichtigt. Die
  Obergrenze gilt auch bei ausbleibender zukünftiger Lüftung.
* Bei fehlender Pflichtmessung oder einer verbleibenden Lücke in der notwendigen Befehlsfolge
  ist `shadow_rolling` null. CO₂ und Wetter sind optional. `baseline_c`
  je Zone enthält 48 Stundenmittel ohne weitere Heizanforderung vor einer
  möglichen künftigen Lüftung. `delta_k` enthält nur den neu berechneten
  Heizanteil. Beide bleiben getrennt von den regulär gespeicherten Prognosen.

### Rücklauf und Spreizung

Bei vorhandener Neuplanung schaltet `"return_feedback": true` im Objekt `shadow_joint` die zusätzliche Auswertung ein. `rolling` muss dafür aktiv sein. Die Option ist standardmäßig aus. Der folgende Ausschnitt zeigt die beiden Felder. Bereits vorhandene Grenzen und die optionale Stabilisierung bleiben im selben Objekt.

```json
{"shadow_joint": {"rolling": true, "return_feedback": true}}
```

Die Funktion nutzt die vorhandenen Zuordnungen für Pumpe, Ventil, gemischten Vorlauf, Rücklauf, Lufttemperatur und Referenzdurchfluss. Pro Ventil muss ein einzelner Heizkreis mit eigenem Rücklauffühler und bekanntem `flow_lph` vorliegen. Alle konfigurierten Ventile gehen in die Prüfung auf gleichzeitige Anforderung ein. Ein getrennt gemessener Primärdurchfluss vor einem Mischer ist kein Kreisstrom.

**Anlauf erkennen.** Nach einer belegten inaktiven gemeinsamen Anforderung müssen Pumpe und Zielventil allein durchgehend voll angefordert sein. Der Rücklauf muss nach Start um mindestens 0,5 K fallen, das Minimum innerhalb der ersten 15 Minuten erreichen und vor Minute 45 wieder mindestens 1 K darüber liegen. Ein tieferer Wert im Anlauffenster erfordert einen neuen Anstieg. Unveränderte Meldungen verschieben das Minimum nicht. Der Abstand des Minimums zur beim Start bekannten Zonentemperatur ist ein Hinweis auf den Speicherzustand. Er liefert weder eine direkte Bodentemperatur noch eine zweite Energiemenge. Die Zeitmarken sind Modellannahmen und keine allgemeine Ventilkennlinie.

**Berechnen.** Der früheste Beginn liegt beim bestätigten Wiederanstieg, frühestens zehn Minuten nach Start und nach Ablauf der modellierten Öffnungs- und Schließzeiten. Die Temperaturen müssen zugleich frisch, beobachtet und seit diesem Start gemessen sein. Es gelten 10 °C ≤ Rücklauf < Vorlauf ≤ 60 °C und 2 K ≤ Spreizung ≤ 40 K. Über die tatsächlich überlappenden Abschnitte gilt je Teilstück

```text
Wärme in Wh = 1,163 × Referenzdurchfluss in l/h × Spreizung in K × Stunden
```

Bei einer Spreizung von 15 K und einem Referenzdurchfluss von 80 l/h ergeben 20 auswertbare Minuten 465,2 Wh. Das entspricht 93,04 Wh mehr als mit der bisherigen 12-K-Annahme. Der tatsächliche Durchfluss bleibt eine Unsicherheit.

**Neu planen.** In der laufenden Stunde skaliert nur die belegte Zeitspanne die entsprechende Impulswirkung mit Spreizung / 12 K. Die Stabilisierung behält diese Korrektur bei der Ventilhubberechnung genau einmal. In den zwölf abgeschlossenen Stunden ersetzt die Differenz zur Referenz den entsprechenden Anteil der thermischen Eingangsgröße einschließlich der durchlaufenden Leitungen. Stunden, die bereits mit eingeschwungener Spreizung berechnet wurden, bleiben unverändert. Historische und künftige Impulse werden getrennt behandelt. Der momentane Messwert wird nicht auf einen hypothetischen nächsten Heizvorgang übertragen. Durchflussgrenzen, Mindestzeiten, Temperaturgrenzen und die gemeinsame Sperre bei fehlenden Pflichtdaten gelten weiter.

**Ablesen.** In beiden Varianten zeigt die Prognosekarte zu aktiven Gruppen den Status und die verfügbaren Temperaturen. `return_feedback` enthält je Gruppe den letzten verwendbaren Temperaturunterschied `spread_k`, Minimum, Wiederanstieg und Abstand zur Startluft. Die aufsummierte Dauer, Wärme und Differenz gegen 12 K beziehen sich auf alle verwertbaren Abschnitte der zwölf vollständigen Stunden plus der laufenden Stunde. Sie können mehrere Starts umfassen. Beim Abschalten endet der neue Eintrag. Der frühere Beitrag bleibt sichtbar, solange er in der Vorgeschichte liegt. Die Differenz zur festen Referenz ist kein Einsparnachweis.

**Rückfall.** Bei Unterbrechung der Befehle, zusätzlichem Kreis oder Verlust der Zuordnung wird kein neuer Einzelstart unterstellt. Bei einem ungültigen Temperaturpaar entfällt sein Abschnitt. Weder rekonstruierte Lücken noch Stundenmittel belegen einen Anlauf. Erneut gemeldete alte Temperaturen zählen nach ihrem tatsächlichen Messzeitpunkt. Für nicht belegte Zeiten bleibt die bisherige Modellannahme bestehen. Die Auswertung schreibt keine Sollwerte und erzeugt weder Heizbefehle noch eine zusätzliche Messdatenbank.

### Restwärme beim Einzelstart

Die optionale Schätzung ist ein Experiment. Das Profil enthält pro eindeutig zuordenbarer Ventilgruppe die angenommene Umrechnung in Wh/K und den Abstand in K, der bei einem ausgekühlten Start typisch ist. Das folgende Beispiel zeigt erfundene Werte für eine vorhandene Gruppe `loop`. Ohne `slab_feedback` bleibt die bisherige Planung erhalten.

```json
{
  "shadow_joint": {
    "rolling": true,
    "return_feedback": true,
    "slab_feedback": {
      "loop": {"capacity_wh_k": 200, "offset_k": 0.5}
    }
  }
}
```

Die Referenz sollte aus mehreren früheren Starts ohne vorherige Heizanforderung und Lüftung stammen. Ein positiver Rohabstand kann bereits durch Sensorlage, Verteiler und Temperaturgefälle entstehen. Der Faktor hängt von den Eigenschaften des Kreises ab. Ein einzelner Bodenmesspunkt kalibriert weder die gesamte Fläche noch den Zusammenhang zwischen Rücklauf und Boden. Ein unbekannter Nullpunkt ist kein Nachweis für 0 K. Die Größen müssen vor einer unabhängigen Prüfung festgelegt werden.

**Beobachtung.** Es gelten die Voraussetzungen der Rücklaufauswertung. Erst nach den ersten 15 Minuten und einem gültigen Temperaturpaar kann der letzte geeignete Einzelstart als Beobachtung dienen. Das Modell nutzt den frischen Raumwert unmittelbar vor der Anforderung im unterstützten Bereich 5 bis 35 °C. Von einer Stunde vor Start bis zur Bestätigung müssen die örtlichen Fenster geschlossen sein. Bereits beidseitig geschlossen bestätigte kurze Ausfälle bis fünf Minuten sind nur vollständig vor dem Start zulässig. Die Messzeit zählt auch bei nachgelieferten Werten. Die Beobachtung gilt weniger als zwölf Stunden und verfällt bei einem Wechsel der benötigten Zuordnungen.

**Bilanz.** Für den Raum gilt zum Anlauf

```text
Abstand in K = Rücklaufminimum − Raumtemperatur bei Start
Schätzung in Wh = Kapazität in Wh/K × max(0, Abstand − Referenzabstand)
Restdifferenz in Wh = (Schätzung − Vorwärme) × 2^(−Stunden seit Start / 4)
```

Ein Abstand von 2 K ergibt im Beispiel 300 Wh. Bei 200 Wh Vorwärme verbleiben nach vier Stunden noch +50 Wh Korrektur. Der bisherige Speicher wird kreisweise aus den in der aktuellen Zwölfstundenhistorie enthaltenen Eingaben vor dem Start bestimmt. Die ersten Minuten der neuen Anforderung gehen nicht in die Vorwärme ein. Die Schätzung darf den theoretischen Gleichgewichtsinhalt bei maximal anerkannter Spreizung und Referenzdurchfluss nicht überschreiten.

**Planwirkung.** Die Restdifferenz geteilt durch die Referenzleistung bei 12 K liefert äquivalente Heizstunden. Die Wirkung folgt dem vorhandenen Kreisfaktor und der Antwort des Boden- und Raummodells mit vier und zwölf Stunden Halbwertszeit. Die erste Zielstunde enthält nur die Wirkung nach dem Abruf. Die stabilisierte Variante verwendet dieselbe geschätzte Abweichung und berücksichtigt den Ventilhub weiterhin für die laufende Wärmezufuhr. Die Karte gibt die vorläufige Schätzung, die Vorwärme beim Start und die aktuell verbleibende Differenz getrennt aus. Fehlende Schätzungen liefern keinen zusätzlichen Beitrag.

**Grenze am Stundenwechsel.** Abgeschlossene Stunden durchlaufen im Referenzmodell die Rohr- und Bodenstufe. Frühere Impulse der laufenden Stunde wirken direkt auf die Bodenstufe. Bei zwei Starts innerhalb derselben Stunde oder beim Verlassen des historischen Fensters kann sich deshalb die im Modell enthaltene Vorwärme ändern, obwohl das bestätigte Minimum unverändert bleibt. Korrekturen aufeinanderfolgender Abrufe dürfen nicht addiert werden. Eine direkte Messung der Estrichenergie, ein Nachweis eingesparter Wärme und eine Freigabe zur Ansteuerung lassen sich daraus nicht ableiten.

### Lernende Kaltstartreferenz

`shadow_joint.learn_cold_reference` ist ein optionaler Wahrheitswert. Für einen Versuch im vorigen Beispiel die Zeile `"learn_cold_reference": true,` vor `"slab_feedback"` ergänzen. Das setzt den rollenden Plan, die Rücklaufauswertung und eine Kalibrierung pro teilnehmender Gruppe voraus. Die Vorgabe ist aus. Der Lernwert ersetzt nur den Referenzabstand in der Gleichung für die Restwärme. Durchfluss, Kapazität und Wärmeantwort bleiben unverändert. Ohne geeignete frühere Beobachtungen gilt der Profilwert.

**Welche Starts zählen?** Der Stundenlauf nutzt den ohnehin gelesenen Zeitraum von 24 Stunden. Er prüft Einzelstarts, die 45 Minuten bis zwölf Stunden zurückliegen. In den zwölf Stunden vorher dürfen Pumpe und Ventile aller erfassten Rohrwege der Zone einschließlich durchlaufender Leitungen zusammen höchstens eine äquivalente Vollanforderungssekunde erreichen. Dafür wird zeitgleich der Pumpenanteil mit der Summe der Ventilanteile multipliziert und über die Zeit integriert. Die kleine Toleranz ist eine Annahme für Umschaltvorgänge. Diese Ruhebedingung beweist keinen vollständig ausgekühlten Boden.

Es gelten die beschriebenen Bedingungen für Minimum, Wiederanstieg, tatsächliche Messzeiten, zulässige Spreizung, frische Startluft und geschlossene Fenster. Vor dem Start darf die vorhandene Lückenbehandlung Ausfälle bis fünf Minuten mit übereinstimmenden Zuständen aus bzw. geschlossen überbrücken. Jede solche Lernprobe erhält halbes Gewicht. Startflanke und Wasserwerte müssen direkt belegt sein. Ein gültiger Temperaturabstand erfordert keine Durchflusskalibrierung. Die Wärmeberechnung erfordert sie weiterhin. Gemeinsame Ventile oder mehrdeutige Rücklauffühler sind ausgeschlossen.

**Zeitlicher Vergleich.** Für einen beobachteten Start zählen nur schon davor gespeicherte Proben derselben Gruppe, Zuordnung und Rohrwege. Ohne verwertbaren Start zeigt die Karte den aktuellen Vergleichswert. Ein Start verändert seine eigene Auswertung auch bei wiederholtem Abruf nicht. Beide Planvarianten zeigen den Profilwert oder den vorläufigen Lernwert in K, die Anzahl verwendeter Starts, gegebenenfalls die Teilmenge mit kurzen Ausfällen sowie den Zeitpunkt des letzten verwendeten Starts.

**Schätzverfahren.** Bis zu 32 frühere Abstände werden mit 90 Tagen Halbwertszeit gewichtet. Bei derselben Außenquelle und Messidentität wird das Gewicht durch `1 + |Außentemperaturdifferenz| / 5 K` geteilt. Bei einer aktuellen Außenmessung ohne vergleichbaren früheren Wert wird das Gewicht halbiert. Fehlt der aktuelle Vergleichswert, entfällt die Wettergewichtung. Der Außenwert muss unmittelbar vor dem Start verfügbar und höchstens eine Stunde alt sein. Primärquelle und Ersatzquelle bleiben getrennt. Für den gewichteten Median M und die Gewichtssumme W gilt

```text
Referenz in K = (Profilwert in K + W × M in K) / (1 + W)
```

Ein gut passender neuer Einzelwert bekommt somit höchstens den Einfluss des Profilwerts. Die Zeit- und Wettergewichte sind Prüfannahmen. Ein besserer Heizplan, reale Einsparungen oder eine Freigabe zur Ansteuerung lassen sich daraus allein nicht ableiten.

**Aufbewahrung.** Ausschließlich der Stundenlauf ergänzt die private OBSERVE-Datenbank um je eine abgeleitete Probe mit Start- und Lernzeit, Zuordnungsprüfsummen, Temperaturabstand, Lückenkennzeichen sowie optionalem Außenwert und dessen Quelle. Es entsteht keine zweite Messreihe. Pro Kreis bleiben höchstens 33 Einträge für höchstens 365 Tage oder die kürzere projektweite Rohdatenfrist gespeichert. Eine Probe und zwölf Stunden sind für laufende Auswertungen reserviert. Bei einem Tag Speicherdauer ist das zulässige Alter beim Start also zwölf Stunden. Der Stundenlauf bereinigt den Bestand. Die Berichtsabfrage beachtet auch eine gerade verkürzte Frist. Private Sicherungen enthalten die Proben, ältere Sicherungen beginnen mit leerer Tabelle. Entfernen des Profils oder Deaktivieren des Lernens löscht die Proben aus dem laufenden Projekt. Frühere Sicherungen bleiben erhalten.

### Passive Präsenzkorrektur

Die Option `shadow_joint.presence` setzt `rolling: true` voraus und ist standardmäßig aus. Ein synthetisches Beispiel für eine bereits eingerichtete Zone `study` folgt. Die Zahlen dienen ausschließlich zur Illustration.

```json
{
  "sensors": {"study": ["binary_sensor.example_activity"]},
  "shared": ["binary_sensor.example_entrance"],
  "state": "sensor.example_household_state",
  "gains_k": {"study": {"1": 0.1, "3": 0.05, "6": 0.0, "12": 0.0, "24": 0.0}}
}
```

Im OBSERVE-Panel die binären KNX-Melder als **Präsenzmelder** (`presence_contact`) und den optionalen Statussensor des Battery Managers als **Anwesenheitsstatus der Wohnung** (`presence_state`) binden. Danach die Option ins private Profil einsetzen. Jeder Melder gehört zu genau einer Zone oder zur Liste `shared`. Für jede teilnehmende Zone sind alle fünf nichtnegativen Temperaturkoeffizienten in K anzugeben. Die Eingabe ist für diesen Versuch auf 1 K pro Koeffizient begrenzt. Das Entfernen des Blocks schaltet den Vergleich ab. Die gesonderten Bindungen bei Bedarf ebenfalls deaktivieren.

**Auswertung.** Die Rohzustände stammen aus Recorder und ergänzenden Live-Beobachtungen. Beide Rollen gelten bis zur Änderung oder bis zu einer konfigurierten Altersgrenze. Ein wiederhergestellter Zustand liefert keinen Messnachweis. Das Prüfintervall beginnt 60 Minuten vor dem Abruf und endet unmittelbar davor. Jede konfigurierte Melderreihe muss das Intervall abdecken. Lücken, auch an anderen Meldern der Wohnung, führen zum unveränderten Basisplan. Die Fallunterscheidung ist konservativ, da die Vergleichsgröße alle Melder umfasst. Fehlender Status, ein unbekannter Wert oder `unclear` lassen die reine Melderauswertung zu. Es findet keine rückwirkende Übertragung des heutigen Status statt.

Für die Zone und für die gesamte Wohnung wird jeweils die Vereinigungsdauer aller zugehörigen aktiven Zeitintervalle in Minuten berechnet. Die folgenden Parameter sind vorläufige Annahmen für den Modellvergleich. `clip` begrenzt auf 0 bis 1.

```text
L = clip((Minuten in der Zone − 4) / 26)
A = clip((Minuten in der gesamten Wohnung − 4) / 41)
Gewicht = 0,7 × L + 0,3 × A − 0,2
```

* Bei `home` oder `visit` wird ein negatives Gewicht auf null gesetzt. Eine stille Zone kann belegt sein.
* Bei `vacation` gilt bei höchstens vier aktiven Minuten in der gesamten Wohnung ein Gewicht von −0,4. Über vier Minuten liegt ein Widerspruch vor, dann gilt null.
* Das Gewicht ist eine Abweichung vom üblichen thermischen Verlauf. Es liefert weder Personenzahl noch gemessene Leistung. Ein ruhiger Melder setzt keinen Abwesenheitsstatus.

Für jede Zielstunde wird der Koeffizient mit dem Gewicht multipliziert. Zwischen den Zielstunden interpoliert der Plan linear. Der Wert nach 24 Stunden klingt bis Stunde 48 linear auf null ab. Der gemeinsame Stundenplan und die regulären Prognosen bleiben die Referenz. Die Stabilisierung übernimmt die korrigierte Basis und ersetzt weiterhin ausschließlich den modellierten Impulsanteil. Wärme im Boden und elektrische Lasten werden durch die Präsenzfunktion nicht verändert.

Die administrative Prognosekarte zeigt Dauer, Status und Korrekturen in K oder den Grund für den neutralen Vergleich. Es entstehen keine neuen Präsenzzeitreihen in den HA-Diagnosesensoren. Für gebundene Eingangsdaten gelten die üblichen privaten OBSERVE-Speicherwege einschließlich Journalersatz bei fehlendem Recorder-Nachweis und privater Sicherung. Ein Profilvergleich erfordert identische Abrufzeiten und Nachmessungen. Die berechneten Pläne belegen weder realen Verbrauch noch erreichten Komfort.

### Gemeinsames Lüften und Wiedererwärmung

Mit `"shared_ventilation": true` in `shadow_joint` lässt sich diese Auswertung für mindestens zwei Zonen einschalten. Voraussetzung sind die rollende Planung und `stability.manual_ventilation` mit der vorgesehenen Erholungsdauer und Vorschau. Die Option ist standardmäßig aus. Sie verwendet vorhandene Kontakte und Messwerte. Ein Fensterkontakt darf dabei nur einer Zone zugeordnet sein.

**Beobachtung.** Für jede Zone zählt das letzte belegte Öffnen aus einem vollständig geschlossenen Zustand in höchstens zwölf Stunden Vorgeschichte. Beim Wechsel zwischen mehreren Fenstern derselben Zone bleibt das Ereignis bestehen, solange kein vollständig geschlossener Zwischenzustand vorliegt. Eine örtliche Kontaktlücke unterbricht den Nachweis. Die Berechnung verwendet hier die ursprünglichen Beobachtungen vor der Lückenbehandlung.

Ein sicher offener Kontakt in einer anderen Zone muss sich mit dem örtlichen Ereignis zeitlich überschneiden. Zwei Intervalle mit nur gemeinsamem Randpunkt reichen nicht. Die Überschneidungsdauer zählt die Vereinigung aller direkt überlappenden Zeiten. Die Zahl der beteiligten Zonen enthält die eigene und alle direkt beteiligten weiteren Zonen. Sie können zu unterschiedlichen Zeiten beteiligt gewesen sein. Ein offen gemeldeter Kontakt der anderen Zone genügt auch bei unbekanntem Zustand eines weiteren Fensters dort. Ein durchgehend geschlossener Raum übernimmt weder Heizpause noch Frist anderer Räume.

**Temperatur.** Vom örtlichen Öffnen bis einschließlich der konfigurierten Zeit nach dem letzten örtlichen Schließen zeigt die administrative Karte die Beteiligung, Dauer, aktuelle Restabsenkung und Korrekturen in K. Der Vergleich benötigt eine gültige Raumtemperatur direkt vor dem Öffnen und eine gültige Messung seit dem Öffnen. Ohne diesen Nachweis gibt es keine zusätzliche Temperaturkorrektur. Die Restabsenkung ist die positive Differenz zwischen früherer und aktueller Temperatur, mindestens null.

In der laufenden Kalenderstunde ersetzt bei lückenloser Messung das zeitliche Integral der Lufttemperatur den bereits vergangenen Modellanteil. Wetter- und Präsenzterm gelten dann nur für den Rest der Stunde. Bei laufenden Heizimpulsen entfällt der bereits beobachtete Anteil der thermischen Antwort, auch nach Korrektur für Ventilbewegungen. Bei fehlendem Integral bleibt für den vergangenen Teil die bisherige Rechnung bestehen. Der zusätzliche Bodenbeitrag ab Abruf bleibt enthalten. Die Anzeige des gespeicherten Wärmeanteils vergleicht dieselbe Lüftung mit und ohne die historischen Speichermerkmale.

Für die noch offene Zeit der ersten Zielstunde bildet der aktuelle Wert den Bezug. Bei offenem Fenster wird keine Wiedererwärmung vorweggenommen. Nach Schließen halbiert sich die **noch vorhandene** Absenkung modellhaft in einer Stunde ab Abruf. Die Rechnung integriert diesen Verlauf über die zukünftige Zeit. In der zweiten Zielstunde nach geschlossenem Fenster gehen diese Schätzung und der bisherige Temperaturverlauf jeweils zur Hälfte ein. Ab der dritten Zielstunde entfällt der Zusatz. Die Halbwertszeit und die Gewichtung sind Prüfannahmen. Die Frist für das erneute Erreichen der Mindesttemperatur bleibt davon unabhängig. Die Rechnung ersetzt anteilig den bisherigen Temperatureinbruch. Sie zieht keinen zweiten Fensterverlust ab und erzeugt keine zusätzliche Energieschuld.

**Vorschau.** Für die bedingte Prüfung der Bodenwärmereserve lassen sich getrennt erwartete manuelle Öffnungen zusammen betrachten. Erforderlich sind gültige, zukünftig beginnende CO₂-Szenarien verschiedener Sensoren mit einem gemeinsamen Zeitintervall. Die Gruppierung beginnt beim frühesten Termin. Nur die Reserveprüfung verwendet diesen Beginn für die Gruppe. Typische Dauer, Abkühlung, Erholung und ausgewiesene Wahrscheinlichkeit bleiben zonenspezifisch. Reine Überlappungsketten ohne gemeinsamen Schnitt erzeugen keine gemeinsame Gruppe. Bei belegtem Urlaubsstatus und ruhigen Meldern entfällt das Vorziehen für eine erwartete Lüftung. Ein widersprüchlicher oder fehlender Präsenzverlauf genügt dafür nicht. Messungen und die Anzeige des CO₂-Richtwerts bleiben erhalten.

Die regulären Prognosen und das ursprüngliche Stundenmodell ändern sich nicht. Für die stabilisierte Planung gelten weiter die Grenzen der manuellen Vorschau einschließlich der geschützten ersten Stunde. Eine tatsächliche Fensteröffnung hat Vorrang. Die Zeit bis zur örtlichen Rückkehr ins Band verlängert sich durch Lüften weiterer Räume nicht.

### Dreiphasige Erholung

Die zusätzliche Option `shadow_joint.shared_rewarming` erfordert `shared_ventilation`. Sie beschreibt eine gemeinsame Kurve für die betroffenen Zonen. Sie enthält genau fünf Zahlen. `cooling_minutes` (1 bis 30) ist die Dauer der Nachkühlung seit der letzten örtlichen Schließung. `extra_fraction` (0 bis 0,5) ist der relative Zusatzabfall, absolut auf 0,5 K begrenzt. Danach folgt die schnelle Erholung über `fast_minutes` (1 bis 120). Die beiden Halbwertszeiten in Minuten erfüllen 5 ≤ `fast_half_minutes` < `slow_half_minutes` ≤ 480. Das sind technische Grenzen des Versuchs. Die tatsächlichen Parameter gehören zum privaten Profil.

Die zwei exponentiellen Abschnitte beginnen jeweils mit dem Rest des vorherigen. Jeder neue Abruf verwendet die aktuelle Restabsenkung und das schon erreichte Alter. Das [Integral](../../custom_components/thermotwin/room_rewarming.py) in K·min für die künftigen Minuten wird auf die Stundenmittel umgerechnet. In der zweiten Stunde bleibt die halbe Gewichtung erhalten. Ohne Option gilt die bisherige Rechnung. Temperaturfehler und Änderung von Heizblöcken sind getrennt zu prüfen. Eine bessere mittlere Temperaturprognose allein rechtfertigt keine Umschaltung. Die Rückkehrfrist zum Mindestwert und die [Zonenprogramme](zonenprogramme.md) sind unabhängig vom Kurvenverlauf.

## SHADOW-Stabilisierung

Die zusätzliche Vergleichsansicht wird im Schema 2 gezielt unter `shadow_joint`
aktiviert. Das folgende Beispiel enthält frei gewählte Testparameter. Alle
fünf unten gezeigten Werte in `stability` sind erforderlich. Bestehende hydraulische Grenzen
im selben Objekt beibehalten.

```json
{
  "shadow_joint": {
    "rolling": true,
    "stability": {
      "minimum_run_minutes": 30,
      "minimum_pause_minutes": 15,
      "opening_minutes": 4,
      "closing_minutes": 4,
      "switch_tolerance_k": 0.05
    }
  }
}
```

* Lauf- und Pausenzeit gelten für die Pumpe und jede Ventilgruppe, jeweils
  15 bis 120 Minuten in ganzen Viertelstunden. Beide Hubzeiten betragen
  jeweils 1 bis 15 ganze Minuten und gelten gemeinsam für alle Ventile.
  Die Toleranz für einen Planvergleich liegt zwischen 0 und 1 K.
  Das sind Eingabebereiche dieser Modellvariante. Gerätevorgaben und
  mechanische Zeiten müssen separat ermittelt werden.
* Ohne diese Option bleibt die freie Neuplanung unverändert. Bei unvollständiger
  Messbasis ist auch `shadow_stable` gesperrt. Die Anzeige trennt die stabile
  Alternative von `shadow_rolling`. Sie schreibt keine Komfortvorgabe und hat
  keine Verbindung zur Aktorausgabe.
* Der Bericht rekonstruiert aus zwölf Stunden Befehlsverlauf einen normierten
  Öffnungsgrad. Die Ventile öffnen und schließen linear, bei einer Umkehr ab
  der zuletzt erreichten Stellung. Der Rechenstart ist geschlossen. Bei
  Teillast wird der relative Pumpenanteil während eines beobachteten Abschnitts
  mit dessen mittlerem Öffnungsgrad multipliziert. Ein positiver Befehl zählt
  für die Mindestdauer als Anforderung. Physische Takte sind damit nicht belegt.
* Die so berechnete Wärmewirkung seit Stundenbeginn ersetzt den entsprechenden
  Beitrag der freien Variante genau einmal. Frühere volle Stunden verbleiben
  im bestehenden Speichermodell. Bis zum ersten vollständigen Block gelten
  die gerade beobachteten Befehle in dieser Variante als unverändert. Die
  Zeitspanne `bridge_minutes` zählt für Hub, Laufzeit und Pause. Die hierfür
  angenommene Wärme `bridge_delta_k` bleibt von der beobachteten Wirkung
  getrennt. Sie gehört zur Basis beider stabilisierten Alternativen. Auch
  eine bereits bestehende Anforderung bei geöffnetem Fenster kann in diesem
  Zeitstück noch Wärme eintragen. Die neuen Intervalle und Pumpenminuten
  beginnen erst am nächsten vollständigen Block.
* Aus der freien Vorschlagsfolge werden chronologisch zusammenhängende
  Mindestblöcke reserviert. Angefangene Anforderungen haben Vorrang. Ein
  zusätzlicher Block kann entfallen, etwa bei offener Lüftung, fehlendem
  hydraulischem Spielraum, zu kurzem Resthorizont oder einer unzulässigen
  Nachwärmespitze. Eine angenommene Lüftung darf keine neue Überschreitung
  beim Ausbleiben der künftigen Öffnung rechtfertigen.
* Bei Pumpenanforderung wird auch die auslaufende Wärme schließender Ventile
  berücksichtigt. Für ein konfiguriertes Limit wird jeder noch beteiligte Weg
  vorsichtshalber mit vollem Referenzstrom angesetzt. Die Gruppen der
  angezeigten Intervalle sowie deren Strom- und Volumenrichtwerte beschreiben
  die angeforderten Wege. Die effektiven Minuten einer Zone summieren dagegen
  die mittleren Öffnungsgrade aller eigenen Wege bei modellierter Pumpenlaufzeit.
  Laufblöcke können Fortsetzungen sein. Sie sind keine gemessenen Schaltzahlen.
  Ist ein eigenständig angefordertes Ventil keiner geplanten Zone zugeordnet,
  muss dessen Befehl für mindestens die ganze Schließzeit ohne Schätzung auf null stehen.
  Sonst bleibt der stabilisierte Vergleich gesperrt. Nebenabgänge an einem
  gemeinsamen Ventil bleiben Teil der zugehörigen Gruppe. Eine zu kurze
  Anforderung wird auch bei gesperrter Pumpe als Unterbrechung ausgewiesen,
  ohne nur dafür eine Pumpe anzufordern.
* Für denselben nächsten Block wird eine Alternative mit den früheren Gruppen
  durchgerechnet, wenn der letzte erfolgreiche Bericht höchstens eine
  Viertelstunde zurückliegt. Bei jeder Zielstunde werden die Mindest- und die
  fälligen Nominaldefizite mit der mechanisch zulässigen Alternative ohne
  Vorplan verglichen. Kein erreichtes Minimum darf verloren gehen. Die
  Toleranz ist eine absolute Grenze pro Stunde und Zone. Sie lockert weder
  das Maximum noch die hydraulischen Grenzen. Die Suche ist heuristisch.
* `previous_used` zeigt eine gültige Vergleichsbasis, `revised` eine abweichende
  Gruppenauswahl. Der letzte Vorschlag liegt ausschließlich im Arbeitsspeicher
  der OBSERVE-Instanz. Bei Profilwechsel, fehlender Grundlage, Fehler oder
  Neustart beginnt die Folge neu. Der Vorschlag darf nie als tatsächlich
  ausgeführte Heizung in die thermische Bilanz eingehen.

### Erholung nach Lüftung

Mit dem zusätzlichen Eintrag `"ventilation_recovery_minutes": 60` in
`shadow_joint.stability` prüft die stabilisierte Variante das Minimum eine
Stunde nach dem Schließen des letzten offenen Fensters der Zone. Zulässig
sind 1 bis 180 ganze Minuten. Ohne den Eintrag bleibt die Berechnung
unverändert. Die Frist ist eine Prüfannahme und keine Gerätevorgabe.

* Bei offenem Fenster bleibt die Zone gesperrt. Die Anzeige wartet auf das
  gemeinsame Schließen. Die Berechnung verwirft eine Schließung bei einer
  Lücke im Kontaktverlauf oder einer neuen Öffnung. Sie verwendet einen
  frischen Wert unmittelbar vor der belegten Öffnung und den aktuellen
  Raumwert, um den vorübergehenden Abfall zu begrenzen. Ohne belegten
  Ausgangswert wird keine Unterschreitung herausgerechnet.
* Bei angekündigter Lüftung stammen Schließzeit und Temperatureinbruch
  aus der bedingten CO₂-Schätzung. Ohne ausreichende Daten gibt es keine
  Frist aus der Vorschau. Die Erholung nach einer bestätigten Schließung hat
  Vorrang vor einer weiteren hypothetischen Erholung. Der punktuelle
  Vergleich bis zu dieser Frist unterstellt keine weitere Lüftung. In den
  Stundenwerten bleiben angekündigte Lüftungen enthalten. Reale Öffnungen
  werden bei der nächsten Berechnung neu bewertet.
* Die stündliche Bewertung lässt nur vor Fristende den zurechenbaren
  Abfall beim Minimum und beim fälligen Nominalwert zu. Der herausgerechnete
  Teil des Mindestdefizits erscheint separat als `allowed_kh`. Der
  reguläre Temperaturverlauf bleibt erhalten. Ohne Lüftung erzielbare
  Temperaturmaxima begrenzen weiterhin jeden neuen Wärmeeintrag.
* Der Plan bevorzugt im Rahmen der verfügbaren Viertelstunden zulässige
  Wärmeeinträge vor Fristablauf. Für `gap_k` am ausgewiesenen Zeitpunkt
  interpoliert er zwischen aktuellem Raumwert und den als Stützstellen
  verwendeten Mitten der prognostizierten Stunden. Die Zusatzwirkung der
  Intervalle folgt der zeitpunktbezogenen Antwort der beiden Wärmespeicher.
  Für den Mindestwert gilt das Testband zur lokalen Uhrzeit der Frist.
  Das ist eine Schätzung, besonders bei einem Bandwechsel oder unmittelbar
  nach dem Schließen. Eine positive Differenz bleibt als Zielkonflikt sichtbar.
  Die Prognose ist keine Zusicherung der tatsächlichen Rückkehr.

### Stundenvergleich und Bodenwärme

Die beiden folgenden Schalter ergänzen das bestehende Objekt
`shadow_joint.stability`. Sie sind einzeln optional und ohne Angabe inaktiv.
Die übrigen Profilfelder bleiben erhalten. Die Lüftungsvorschau benötigt
zusätzlich die oben beschriebene Erholungsfrist.

```json
{
  "ventilation_recovery_minutes": 60,
  "anticipate_ventilation": true,
  "stabilize_hour": true
}
```

**Lüftungsvorschau.** Die Karte zeigt die modellierte, gespeicherte Wärme
am Stundenanfang in Wh/m². Für den bedingten Rückkehrzeitpunkt vergleicht
sie die Temperaturbasis mit und ohne die Merkmale der eigenen und
durchlaufenden Bodenheizung und des Heiznachlaufs aus abgeschlossenen
Stunden. Die Differenz in K ist bereits in der Vorhersage enthalten. Sie
kann bei gelernten Koeffizienten auch negativ sein. Ein hoher Speicherwert
allein ergibt keine fest zugesicherte Raumtemperatur.

Die erwartete CO₂-Schwelle steht für eine mögliche Öffnung. Die
Wahrscheinlichkeit erscheint nur bei ausreichender Kalibrierung. Bei
fehlender Dauer oder Temperaturwirkung bleibt die Schätzung offen.
Bei einer bereits fälligen Lüftung gibt es keine Zeit mehr zum Vorziehen.
Die stabilisierte Planung kann während einer noch laufenden realen
Erholung eine weitere erwartete Lüftung berücksichtigen. Die bestätigte
Frist hat Vorrang.

`floor_reserve.gap_before_k` ist der geschätzte Abstand zum Minimum bei
Ablauf der bedingten Frist ohne neue Impulse. `gap_after_k` berücksichtigt
davon ausgehend nur die Wärmewirkung vor der angenommenen Öffnung.
`gap_final_k` berücksichtigt zusätzlich die Intervalle nach der Lüftung. Das Feld
`deadline` kennzeichnet die Frist der erwarteten Lüftung auch dann, wenn noch
eine bestätigte Erholung läuft.
`preheat_minutes` zählt alle dafür vorgesehenen Anforderungsminuten,
einschließlich ohnehin geplanter Wärme. Bei einem Restbedarf versucht die
Rechnung, spätere Anforderungen vorzuziehen. Die Verschiebung selbst darf
weder die Summe der Ventilminuten noch die Minuten der vorgezogenen Zone
erhöhen. Die Obergrenzen gelten weiterhin ohne unterstellte Abkühlung
durch Lüften. Auch die zeitlich nachfolgenden Schritte prüfen die Fristen.

**Stundenvergleich.** Die vier Blöcke ab dem nächsten vollständigen
Viertelstundenbeginn werden nach absoluten Zeiten verglichen. Zuerst gilt
die bisherige Auswahl für den ersten Block. Anschließend prüft das Modell
eine begrenzte Menge von Alternativen, etwa einen Tausch mit späterem
Bedarf, die frühere Gruppenfolge oder die Beibehaltung der Pumpenzeiten
bei anderer Gruppenauswahl. Jede Alternative wird mit den aktuellen
Beobachtungen neu berechnet. Vorrang haben weniger geänderte
Pumpenbelegungen, dann weniger geänderte Gruppenbelegungen und einzelne
Gruppenwechsel. Die Stundenauswahl darf je Ventilgruppe keine zusätzliche
Anforderungszeit erzeugen. Die thermische Toleranz gilt gegenüber dem neu
berechneten mechanischen Plan. Sie wird nicht pro Suchschritt addiert.

`hour_comparison` gibt die früheren und aktuellen vier Belegungen sowie die
Zahl geänderter Pumpenblöcke vor und nach dieser Auswahl an. Gezählt
werden Unterschiede zwischen Vorschlägen für denselben Zeitpunkt.
Die Anzahl der Laufblöcke innerhalb eines Plans ist eine eigene Größe.
Fehlt ein passender früherer Bericht, sind die vier Vergleichswerte
unbekannt. Eine laufende Anforderung kann in der nächsten Berechnung
weiterhin eine Pause oder eine Verschiebung erzwingen. Es gibt keine
Garantie, dass sämtliche Änderungen entfallen. Die freigegebene
Beobachtung, die Messhistorie und die Aktorgrenzen bleiben unverändert.

### Manuelles Lüften

Für manuell geöffnete Fenster lässt sich in `shadow_joint.stability`
zusätzlich `"manual_ventilation": true` setzen. Das setzt
`anticipate_ventilation` mit Erholungsfrist voraus. Ohne Angabe bleibt
die bisherige Szenariorechnung erhalten.

Die 1.500 ppm markieren einen ungefähren Lüftungsbedarf. Im stabilisierten
Vorschlag löst ein hoher oder schwankender CO₂-Wert keine Pause aus.
Die Rechnung plant zunächst mit dem tatsächlichen Fensterzustand und
ohne einen angenommenen zukünftigen Temperaturabfall. Das gilt auch
bei wiederholtem Überschreiten. Ein gemeldetes offenes Fenster hat
sofort Vorrang bei der nächsten Berechnung. Die Erholung beginnt mit
der beobachteten Schließung des letzten offenen Fensters der Zone.
Erneutes Öffnen hebt die laufende Frist auf.

Eine zusätzliche bedingte Vorschau zeigt weiterhin, was bei einer
Öffnung um den geschätzten Zeitpunkt passieren könnte. Sie schreibt
während betroffener Viertelstunden keine neuen Heizimpulse gut.
Der angezeigte Endzeitpunkt dieses Szenarios begründet keine tatsächliche
Frist. Die freie Vergleichsrechnung führt weiterhin das ursprüngliche
Lüftungsszenario. Die Defizite im stabilisierten Hauptplan beziehen
sich auf die Kontaktlage, die bedingten Defizite auf die Vorschau.

Die Vorschau darf bereits erforderliche Wärme nach vorn verschieben.
Die nächsten vier Viertelstunden bleiben dabei unverändert. Das gilt
auch für den fünften Block, der bei einer Neuplanung 15 Minuten später
in das Vergleichsfenster rückt. Der Hinweis allein erzeugt keine
zusätzlichen Pumpenminuten, Pumpenläufe oder Ventilminuten je Gruppe.
Messwerte, Schaltanforderungen, Wetter und Kontakte dürfen eine
Neuplanung weiterhin verändern. Bei ausbleibender Öffnung entsteht
kein nachzuholender Lüftungsverlust.

## Kurze Messlücken in SHADOW

Bei Pumpen- und Ventilbefehlen können nach einem ausdrücklich gemeldeten Ausfall leere Recorder-Zeilen folgen, wenn Home Assistant die Entität während eines Neustarts vorübergehend entfernt. Sie gehören für SHADOW zum selben Ausfall, wenn der Recorder auf beiden Seiten denselben gültigen Stellwert derselben Zuordnung belegt und keine Live-Beobachtung widerspricht. Eine leere Zeile allein reicht zur Rekonstruktion nicht aus.

Ab 0.20.3 kann SHADOW bei mehreren abgebrochenen HA-Starts auch zeitlich getrennte leere Startmeldungen als einen Befehlsausfall behandeln. Der Recorder muss den gesamten Zeitraum vom ausdrücklichen Ausfall bis zur Rückkehr desselben gültigen Befehls derselben Bindung belegen. Wertgleiche Live-Meldungen ohne nachgewiesene Erfassungsabdeckung sind damit vereinbar. Widersprüche oder überlappende beobachtete Abschnitte sperren die Zusammenfassung. Für die Zeitgrenze und Unsicherheit zählt die vollständige Dauer vom Recorder-Ausfall bis zur Recorder-Rückkehr. Die Beobachtungsdaten behalten ihre Lücken.

Ab 0.20.4 gilt diese Zusammenfassung auch für Fensterkontakte und Raumlufttemperaturen mit gleichen gültigen Randwerten. Ein geschlossenes Fenster bleibt in der Schätzung geschlossen, ein offenes bleibt offen. Bei Raumluft gilt der gemeinsame Temperaturwert, sofern beide Randwerte die Frischeprüfung bestehen. Die Zusammenfassung gilt für Raumluft und Kontakte. Die Regeln für Rohrtemperaturen und beobachtete Fensterereignisse gelten weiterhin.

Ab 0.16.0 kann die geöffnete Prognosekarte nach Rückkehr der Signale beim nächsten Abruf wieder planen. Dazu prüft SHADOW die zwölf abgeschlossenen Stunden und die laufende Stunde. Ein kurzer Ausfall mit den HA-Zuständen `unknown` oder `unavailable` kann auch über eine Stundengrenze hinweg ausgewertet werden. Der letzte nutzbare Wert vor der Lücke und der erste danach müssen eindeutig zur gleichen Bindung gehören und zum Abruf bereits vorliegen.

Ab 0.16.2 berücksichtigt SHADOW beim Start eine Besonderheit von Home Assistant. Während der Recorder bereits einen Ausfall meldet, kann die Integration beim Einlesen zunächst keinen Zustand vorfinden. Diese leere Startmeldung teilt einen im Recorder durchgehend belegten Ausfall nicht mehr in zwei Teile. Für die Zeitgrenze zählt die gesamte Dauer. Die Startmeldung allein belegt keinen Ausfall. Ohne gültigen Wert nach der Unterbrechung bleibt die Schätzung gesperrt.

| Verlauf | Annahme für die Planung |
|---|---|
| Gleiche Pumpen-, Ventil- oder Fensterwerte | Zustand während des Ausfalls fortsetzen |
| Verschiedene Pumpen- oder Ventilwerte | Einen Wechsel in der Mitte annehmen |
| Unterschiedliche Fensterwerte | Den ganzen unsicheren Abschnitt als offen behandeln. Keine bestätigte Schließung daraus ableiten |
| Raum-, Flur- oder Außentemperatur | Zwischen geeigneten Temperaturwerten zeitlinear interpolieren |
| Gemischter Vorlauf oder Rücklauf | Nur bei durchgehend belegter voller Pumpen- und passender Ventilanforderung seit mindestens zehn Minuten vor der Lücke interpolieren |

Über fünf bis einschließlich 30 Minuten oder bei wechselnden Befehlen und Kontakten meldet die Karte erhöhte Unsicherheit. Die Zählung bezieht sich auf einzelne Signale. Ein einziger Neustart kann deshalb mehrere Lücken erzeugen. Die Angabe in Sekunden bezeichnet die längste rekonstruierte Lücke. Ohne Schätzungen entfällt der Hinweis. Der optionale Berichtsabschnitt `shadow_gaps` enthält `count`, `uncertain` und `max_seconds`.

Über 30 Minuten bleiben die jeweiligen Werte unbekannt. Die normale Prüfung entscheidet je Eingangsgröße, ob ein Plan möglich bleibt. Ein fehlender optionaler Rohrwert kann zum Beispiel die Referenzspreizung erfordern. Eine ungeklärte Unterbrechung der erforderlichen Befehlshistorie sperrt die gemeinsame Neuplanung. Auch bei einer aktuellen Störung muss zuerst ein gültiger Wert zurückkehren. Die Karte kann daher zugleich rekonstruierte Abschnitte und einen gesperrten Plan anzeigen.

Ein während des Ausfalls vollständig abgeschlossener Schaltvorgang kann trotz gleicher Randwerte unentdeckt bleiben. Die [Regel für Messabschnitte](../anforderungen/generiert/gesamt.md#REQ-PLN-0014) gilt ausschließlich für die passive Planung. Tatsächliche Messlücken bleiben in der Diagnose erkennbar. CO₂-Werte, bestätigte Fensterereignisse und die Istwerte zur Prognoseprüfung werden aus beobachteten Daten bestimmt.

### Sperrgründe in SHADOW

In der Prognosekarte öffnet **SHADOW · Gründe für die Planungssperre** eine Liste mit Signal, betroffenem Zeitraum und Ursache. Die Anzeige verwendet die Zeitzone von Home Assistant. Für die Fehlersuche zuerst die gemeinsame Pumpe, danach Ventile, Fenster und die Stundenwerte der Lufttemperatur prüfen. Die Anzahl der Recorder-Signale beschreibt den Speicherweg. Sie belegt keine durchgängige Messhistorie.

Der administrative Bericht kann dazu `shadow_diagnostics` liefern. Jeder Eintrag enthält die Entitätsreferenz des Profils (`entity_id`), eine Kategorie (`reason`), Zeitgrenzen in UTC (`start`, `end`) und technische Hinweise (`detail`). Bei mehreren Lücken eines Signals werden für die Abdeckungsprüfung die erste und letzte genannt. Ein laufender Ausfall hat noch keinen bestätigten Folgewert. Ein Wechsel der Signalbindung kann die Überbrückung auch bei gleichen Messwerten verhindern. Aktive Heizanforderungen und offene Fenster können den Vergleich bei ruhender Anlage ausschließen, während eine fortlaufende Neuplanung möglich bleibt.

Die Diagnose verändert weder Messwerte noch Planungsvoraussetzungen. Die Liste enthält lokale Entitätsnamen und Zeitangaben. Diese vor dem Teilen eines Fehlerberichts anonymisieren.

### Frische je Entität ab 0.17.0

Öffne **ThermoTwin → OBSERVE → Signalbindungen → Bearbeiten** in der Zeile der Entität. Trage unter **Maximales Messwertalter (s)** eine positive Zahl ein und wähle **Bindung speichern**. Ein leeres Feld stellt die automatische Bewertung wieder her. Prüfe anschließend in derselben Zeile die Frist. Die Änderung gilt ab dem Speichern. Frühere Messungen und ausgegebene Prognosen bleiben erhalten.

* Bei einer Temperatur mit 900 s gilt die Anzeige ab 15 Minuten als veraltet, auch wenn sie vorher automatisch schon nach fünf Minuten gewarnt hätte. Ohne Vorgabe greift bei kontinuierlichen Messgrößen die automatische Schwelle nach DAT-03.
* Der Meldezeitpunkt kann neuer sein als die letzte beobachtete Wertänderung. Die Änderungszeit erscheint nur bei belegtem Wechsel innerhalb des Auswertungsfensters. Der Recorder allein enthält nicht zwingend jede identische Wiederholungsmeldung. Ein erneutes Öffnen des Panels aktualisiert keinen Messzeitpunkt.
* Ohne Frist bleiben Kontakte und Stellbefehle bei durchgehend belegter Erfassung unverändert gültig. Eine explizite Frist bewertet deren Datenqualität. Im Modell bleiben sie ereignisbasierte Eingaben. Der Ausfall eines Kontakts oder Befehls ist eine eigene Unterbrechung. Eine ausgeschaltete Pumpenanforderung belegt keinen Durchfluss. Die Anzeige lässt den Rohrwert und seine Frische sichtbar.
* Eine fortgeschriebene Recorder-Temperatur kann historische Eingaben für eine gekennzeichnete Schätzung liefern. Sie ersetzt weder den aktuellen Raumfühler für die Neuplanung noch die Bestätigung eines späteren Istwerts.

Die Zählung unter **Messsignale** zeigt, wo ThermoTwin Daten speichert. Die Prognosekarte meldet einen verzögerten oder fehlgeschlagenen Abruf des Verlaufs zusätzlich. Bei einem verspäteten Abruf prüft ThermoTwin vor der Wiederverwendung Recorder, Entitäten und Bindungsversionen. Es liest den jüngsten Abschnitt mit Überlappung nach und lädt den Verlauf regelmäßig vollständig neu. Während einer Störung kann die Planung bis zur nächsten erfolgreichen Abfrage gesperrt bleiben. Bei einer anhaltenden Sperre zuerst die betroffenen Entitäten und Zeiträume unter **SHADOW · Gründe für die Planungssperre** prüfen.

## SHADOW im Recorder

Ab 0.18.0 prüft OBSERVE ein eingerichtetes SHADOW-Profil auch bei geschlossenem Dashboard. Die Diagnose läuft in Home Assistant. Sie benötigt weder einen geöffneten Browser noch einen externen Rechner. Es werden keine Schaltbefehle gesendet.

1. Nach dem Neustart unter **Einstellungen → Geräte & Dienste → Entitäten** nach ThermoTwin und SHADOW filtern. Den Zeitstempel des letzten Durchlaufs prüfen.
2. Unter **Verlauf** diesen Zeitstempel, die Planstatus der gewünschten Zonen und ihre Sperrgründe auswählen. Gesamtplan, fortlaufende und stabilisierte Neuplanung getrennt betrachten. Die unabhängigen Einzelpläne können während eines laufenden Heizvorgangs gesperrt sein, obwohl die Neuplanung weiterläuft.
3. Für auffällige Zeiträume den Messstatus und die letzte Meldung des betreffenden Signals hinzufügen. Das Messwertalter in Sekunden ergibt sich aus dem Auswertungszeitpunkt abzüglich der letzten Meldung. Die Frist gilt pro Bindung. Einen fehlenden Zeitstempel als unbekannt behandeln. Unveränderte Befehle ohne Frist laufen nicht allein durch Zeitablauf ab.
4. Bei einer Recorder-Auswahlliste sicherstellen, dass die Diagnoseentitäten aufgezeichnet werden. Über **Verlauf** prüfen, ob aufeinanderfolgende Durchläufe sichtbar sind. Bereits ausgeschlossene oder abgelaufene Daten lassen sich nicht rückwirkend herstellen.

Der Verlauf enthält lokale Entitätsnamen und Zeitpunkte. Exporte können Rückschlüsse auf Anwesenheit und Lüftungen erlauben. Bewahre sie privat auf. Die Aufbewahrungsdauer und Ausschlüsse des HA-Recorders gelten auch für diese Diagnose.

### Den Verlauf lesen

Der Hintergrundlauf prüft alle fünf Minuten, mit adaptivem SHADOW-Fahrplan jede Minute. **ThermoTwin SHADOW last run** markiert die Berechnung. Ein unveränderter Planstatus kann über mehrere erfolgreiche Prüfungen bestehen bleiben. Fehlen erwartete Durchläufe, die Lücke gesondert markieren. Kurze Sperren zwischen zwei Prüfungen können unentdeckt bleiben.

| Zustand des Plans | Bedeutung |
| --- | --- |
| `ready` | Der Plan konnte berechnet werden. |
| `blocked` | Die Voraussetzungen für diesen Plan waren nicht erfüllt. |
| `window_paused` | Eine Fensteröffnung betrifft die Planung. Die übrigen Zonen können weiterlaufen. |
| `blocked_window_paused` | Zusätzlich zum offenen Fenster liegt eine weitere Sperre vor. |
| `error` | Bei der Berechnung trat ein Fehler auf. |

Die zugehörige Entität **blocker** zeigt den vorrangigen Grund und, soweit bekannt, die Entität. Weitere Gründe stehen in den Attributen des Planstatus. Der CSV-Export des HA-Verlaufs enthält Zustände und Zeitpunkte. Die Attribute können zusätzlich in Home Assistant eingesehen werden.

Bei einem Messsignal bezeichnet **last report** den letzten erfassten Meldezeitpunkt. **quality** beschreibt die Verwertbarkeit zum Prüfzeitpunkt. Die Diagnose speichert keine Kopie des Temperaturwerts. Für einen Vergleich mit der gemessenen Temperatur die ursprüngliche Entität im Verlauf einblenden.

Eine explizite Altersgrenze hat Vorrang. Für Temperaturen ohne feste Frist verwendet die Hintergrunddiagnose das Dreifache des erwarteten Meldeabstands, mindestens 300 Sekunden. Ohne konfigurierten Meldeabstand verwendet sie den Median der letzten bis zu 32 gültigen Live-Intervalle seit dem Start der Erfassung. Solange diese fehlen, gelten 300 Sekunden. Das Panel kann durch sein anderes Auswertungsfenster eine abweichende automatische Frist anzeigen. Bei CO₂ gilt ohne feste Frist die Berichtsgrenze des Lüftungsmodells. Ein fehlender oder ungültiger Messwert bleibt auch vor Fristablauf erkennbar.

Die stabilisierte Hintergrundplanung vergleicht mit dem letzten Hintergrundlauf. Die Karte hat eine eigene Folge von Abrufen. Darum können die Vergleichspläne voneinander abweichen. Nach einem Neustart beginnt die Stabilisierung erneut. Bei einer Umbenennung der Quelle bleibt die Diagnose über die Signalidentität zugeordnet. Das Attribut `entity_id` zeigt die aktuelle Quelle.

## Konstanter Pumpendruck und veränderlicher Vorlauf

Im Einrichtungsdialog die mechanisch eingestellte **Konstantdruckstufe** der Pumpengruppe ablesen und auswählen. Je Kreis die bei voller Öffnung ermittelten Liter pro Stunde eintragen. Unbekannte Felder leer lassen. Ohne Stufentabelle gelten die bisherigen Angaben weiter. Die Auswahl verändert keine Hardware. 40 % Pumpenanforderung bezeichnet einen Zeitanteil und keine Druckstufe.

Ein synthetischer Ausschnitt eines privaten Schema-2-Profils sieht beispielsweise so aus.

```json
{
  "pressure_stage": 1,
  "circuits": {
    "loop": {
      "valve": "number.example_valve",
      "length_m": 60,
      "flow_by_stage_lph": {"1": 90, "2": null, "3": null}
    }
  }
}
```

Die Tabelle ersetzt im Eingabeprofil das einzelne Feld `flow_lph` für alle Kreise. Bei der Validierung erhält das interne Feld den Wert der ausgewählten Stufe. Die Werte werden beim Lernen nicht angepasst. Unbekannte Durchflüsse eines aktiven eigenen Kreises verhindern die quantitative Wärmebilanz. Eine gemeinsam betätigte Gruppe mit unbekanntem Zweig hat keine bekannte Summe. Auch ein leerer Wert der Stufe 2 oder 3 bleibt unbekannt. Ohne Stufentabelle bleibt der bisherige Ersatzwert für thermische Schätzungen verfügbar.

Die optionale Bilanz nutzt den gemischten Vorlauffühler nach mindestens zehn Minuten durchgehend beobachteter voller Pumpen- und Ventilanforderung, frühestens nach der Öffnungsdauer. Die Meldung muss aus der eingeschwungenen Phase stammen. Bei fehlendem Beleg gilt der konfigurierte gemischte Vorlauf. Für die Zukunft wird der am Prognosestart gültige Wert konstant gehalten. Bei gleicher Rate verändert die Temperaturdifferenz die Wärmeleistung.

Jedes Profil beschreibt eine feste hydraulische Einstellung. Bei geänderten Durchflussbegrenzern erneut messen. Für eine andere Druckstufe die zugehörigen Werte im privaten Profil eintragen und die Stufe gemeinsam wechseln. Bei historischen Auswertungen die Zeiträume verschiedener Stufen getrennt halten. Es gibt keine automatische Erkennung des mechanischen Umschaltzeitpunkts.

## Getrennte Oberflächen und Rücklauf im Rückblick

Das optionale Objekt `transfer` innerhalb von `physics` aktiviert [das erweiterte Modell](../../custom_components/thermotwin/room_transfer.py) für die passive Kurve. Ohne diesen Eintrag bleibt die bisherige Bilanz aktiv. Beispiel mit synthetischen Zonen- und Kreisschlüsseln passend zum Beispielprofil.

```json
{
  "transfer": {
    "skin_wh_m2k": 10,
    "conduction_w_m2k": 20,
    "surface_by_zone": {"example_zone": 6},
    "weights": {"example_zone": {"loop": 1}}
  }
}
```

Jeder eigene Kreis erhält einen Wasserknoten, einen Estrichkern und eine Oberfläche. Alle Oberflächen einer Zone sind an denselben Raum gekoppelt. Die relativen Flächengewichte werden auf die Zonenfläche normiert. Ohne vollständige benutzerdefinierte Aufteilung für eine Zone gelten die dort liegenden eigenen Rohrlängen als Gewichte. Eine unvollständige Liste von Kreisgewichten wird abgewiesen. Die Querverteilung innerhalb einer Platte und Fremdleitungen sind in dieser Variante nicht separat aufgelöst.

Die effektive Oberflächenkapazität `skin_wh_m2k` in Wh/(m² K) wird von der gesamten Bodenkapazität abgezogen. `conduction_w_m2k` verbindet Kern und Oberfläche. Der effektive Übergang von der Oberfläche zum Raum in W/(m² K) stammt aus `surface_by_zone` oder dem gemeinsamen `surface_w_m2k`. Er fasst Wärmeübertragung und freie Fläche zusammen. Aus ihm lassen sich Möbel, Teppich und Bodenbelag nicht einzeln identifizieren.

In der Vorgeschichte gilt bei verwertbaren Messungen für den Wasseranteil des Kreises die Leistung 1,163 × zugeordnete l/h × (Mischvorlauf − Kreisrücklauf) in Watt. Sie ersetzt die modellierte Wasserzufuhr abzüglich Abfluss und wird nicht erneut dem Boden zugerechnet. Es gelten die Einschwingzeit des Vorlaufs und die bisherige plausible Spreizung von 2 bis 40 K. Beide Temperaturen müssen mit neuen Meldungen nach dem Einschwingen belegt sein. Bei gemeinsamem Ventil, geteilter Rücklaufmessung, unbekannter Rate oder fehlendem Beleg wird keine gemessene Leistung eingesetzt. Im Vorhersagezeitraum wird der Austritt immer berechnet. Der Wasserknoten ist eine Näherung für ein durchmischtes Volumen und bildet keine wandernde Temperaturfront im Rohr ab.

Zur Anpassung zuerst den gemessenen Verlauf von Rücklauf und Oberfläche eines einzelnen Kreises verwenden. Währenddessen dient die beobachtete Raumtemperatur als Randbedingung. Die Anpassung des Wasserknotens muss ohne Einspeisung des gemessenen Rücklaufs geprüft werden. Einen abweichenden Raumübergang erst auf früheren Heiztagen ohne Lüftung vergleichen und an einem weiteren Tag prüfen. Parameter vor dem abschließenden Vergleich einfrieren. Ein einzelner Bodenmesspunkt ist kein räumlicher Mittelwert. Das Profil enthält nur feste Annahmen und löst kein automatisches Nachlernen oder Schalten aus.

Widersprüchliche rückdatierte Befehle gelten nicht als Durchflussbeleg. Ergäbe der gemessene Leistungseintrag eine Wassertemperatur oberhalb des Vorlaufs, aller zuvor gespeicherten Temperaturen dieses Zweigs und der neuen Raumtemperatur, wird der Zeitschritt für die Zone mit berechneten Austritten wiederholt. Bereits gespeicherte Wärme darf bei sinkendem Vorlauf höhere Temperaturen verursachen.

Eine Zone kann innerhalb von `transfer` zusätzlich eine eigene effektive Raumkapazität und einen Außenverlust pro Quadratmeter erhalten. Beispiel für das optionale Feld ist `"room_by_zone": {"example_zone": {"room_wh_m2k": 60, "loss_w_m2k": 0.6}}`. Beide Werte gehören zusammen. Ohne Eintrag gelten die allgemeinen Werte. Der Außenverlust bezieht sich auf die Bodenfläche und beschreibt den zusammengefassten Wärmestrom zur Außenluft. Er ist kein gemessener U-Wert einer einzelnen Wand. Bei geringer Zahl unabhängiger Heiztage die gemeinsame Annahme als Vergleich beibehalten. Die Einstellung ändert ausschließlich die passive Kurve.

## Gelernte Lüftungsvarianten in der laufenden Anzeige

Bei einem gebundenen V2-Raumprofil wertet ThermoTwin die verfügbare rohe
Recorder-Historie in Abschnitten von höchstens sieben Tagen mit drei Stunden
Randdaten je Seite aus. Die Auswertung läuft im Hintergrund. Nach dem Start
wird sie neu aufgebaut. Bei einer neuen abgeschlossenen UTC-Stunde liest sie
die letzten sechs Stunden erneut ein, damit nachgelieferte Zustände und das
Ende einer Erholung berücksichtigt werden. Ein Wechsel der Identität, der
Zeitzone oder des Profils verwirft den bisherigen Stand. Abgeleitete Beispiele
bleiben im Arbeitsspeicher. Es entsteht keine zweite Messdatenbank.

Beobachtete, geschlossene Viertelstunden liefern auch dann Evidenz, wenn
niemand lüftet. Die lokale Uhrzeit, die Unterscheidung zwischen Wochentagen
und Wochenende, CO₂-Niveau und Änderung, letzte Lüftung, verfügbare Präsenz
und offene Fenster weiterer Zonen bestimmen die bedingte Öffnungswahrscheinlichkeit.
Aktivität während der letzten 30 Minuten dient als Hinweis auf den Tagesbeginn.
Die Sensordaten belegen kein tatsächliches Aufstehen. Die Zeitverteilung
entsteht auch ohne CO₂. Ein fehlender Kontakt ergibt keine negative Beobachtung.
Die Schätzung verwendet geglättete Häufigkeiten und kombiniert die Verhältnisse
der bedingten Chancen zur Grundhäufigkeit. Der Einfluss momentaner Signale
nimmt mit dem Vorlauf ab. Die angegebenen Wahrscheinlichkeiten sind Schätzungen.

Die zweite Linie setzt eine Öffnung in den nächsten drei Stunden voraus.
Ihr Beginn ist die Mitte des wahrscheinlichsten Viertelstundenintervalls.
Das Band umfasst die 10- bis 90-Prozent-Quantile der bedingten Verteilung
und das Maximum. Die drei späteren Zeitfenster bis 24 Stunden geben jeweils
das Risiko einer Öffnung in dieser Stunde bei geschlossenem Start an.
Sie lösen keine weiteren modellierten Lüftungen aus. Ein bereits offenes
Fenster führt zum Vergleich zwischen sofortigem Schließen und geschätzter
Restdauer. Bei unzureichender Evidenz entfällt die zweite Kurve.

Die Gruppierung erfordert gleichzeitige Öffnungen unterschiedlicher Zonen.
Eine Zone mit mehreren Fenstern zählt einmal. Typische zeitliche Abstände
und Verläufe ähnlicher Gruppen und Außentemperaturen dienen als Vergleich.
Eine gleichzeitige Öffnung allein beweist keinen Durchzug.
Aus der Abnahme der Innen-Außen-Differenz wird eine effektive Abkühlrate
pro Minute geschätzt. Die Erholung nutzt die gemessene Restabweichung und
eine aus den zurückliegenden Erholungen abgeleitete Halbwertszeit. Bei
fehlender Evidenz gilt eine als Annahme markierte Stunde. Lange Öffnungen
über 30 Minuten benötigen mindestens drei vergleichbare Abkühlverläufe.
Der CO₂-Abfall liefert bei plausiblen Werten separat einen effektiven
Luftwechsel unter der Annahme von 420 ppm Außenluft. Die Anzeige berechnet
den Luftwärmeverlust mit 0,336 Wh/(m³ K) und gewichtet ihn zusätzlich mit
der Drei-Stunden-Wahrscheinlichkeit. Das ist keine zusätzliche Heizanforderung.

Ab acht UTC-Kalendertagen ab Beginn der Beispiele werden in aufeinanderfolgenden
dreitägigen Blöcken der bisherige Stand, sein Vorgänger und Kandidaten mit
gleichmäßiger oder zeitlich abnehmender Gewichtung (28 Tage Halbwertszeit)
verglichen. Der mittlere quadratische Fehler der Öffnungswahrscheinlichkeit
im nächsten Viertelstundenintervall entscheidet. Für die physikalischen
Kenngrößen werden die absoluten Fehler der Mediane getrennt verglichen.
Eine Verschlechterung einer belegten Kenngröße verhindert den Austausch des
physikalischen Beispielsatzes. Der Vorgänger kann erneut ausgewählt werden.
Die Vergleichsprüfung bewertet keine absolute Prognosegenauigkeit. Bis
genügend Ereignisse vorliegen, bleiben Ergebnisse vorläufig.

Die optionale Antwort unter `current[zone].timeline.airing` enthält den
Status, bedingte Kurve, Zeitfenster, Wahrscheinlichkeiten, beteiligte Zonen,
Dauer, Erholungszeit bis 90 Prozent und verfügbare Wärmemengen. Die Hauptkurve
bleibt unter `timeline.forecast`. Beide sind flüchtige Schätzungen der Anzeige.
Archivierte Stundenmittel, Komfortvorgaben, die Viertelstundenplanung und reale Ausgänge bleiben
unverändert. Für reproduzierbare Vergleiche müssen die historischen Rohdaten
weiterhin im Recorder verfügbar sein.

### Änderungen der Abkühlung und lange Fensteröffnungen

Für eine noch bevorstehende Öffnung bis 30 Minuten kann sich die effektive
Abkühlrate schneller an eine schwächere Temperaturreaktion anpassen. Eine
Abnahme muss unabhängig von Lüftungsdauer, Luftwechsel und Erholungszeit
nachweisbar sein. Dazu vergleicht die Anzeige den Median der letzten drei
Trainingstage mit der längerfristigen Rate. Mindestens vier abgeschlossene
Fälle im jüngeren und vier weitere im älteren Bestand sind erforderlich.
Der jüngere Median muss unter der Hälfte des historischen Medians liegen.

Zwei darauf folgende abgeschlossene UTC-Tage prüfen getrennt die absolute
Abweichung des Anteils der abgebauten Innen-Außen-Differenz bei beobachteter
Öffnungsdauer. An beiden Tagen muss die neue Rate sowohl den allgemeinen
als auch den für diese Vorhersage verwendeten Vergleichswert schlagen.
Fehlt Evidenz, bleibt das reguläre Verfahren aktiv. Stärkere Abkühlung
durchläuft weiterhin die gewöhnliche Modellprüfung. Diese Schwellen sind
konservative technische Annahmen für die passive Anzeige.

Für bereits offene Fenster mit mehr als 30 Minuten erwarteter Gesamtdauer
modelliert die Anzeige einen gleichzeitigen Temperaturausgleich mit der
Umgebung im Raum. Der Temperaturabstand zum Ausgangsniveau nähert sich
einem Gleichgewicht. Die Relaxationsrate ist das Maximum aus effektiver
Abkühlrate und Erholungsrate. Die Gleichgewichtsdifferenz ergibt sich so,
dass bei einem Start ohne Defizit der beobachtete Verlustanteil über die
gesamte angenommene Öffnungsdauer reproduziert wird. Bei bereits starker
Abkühlung kann die Lufttemperatur deshalb auch vor dem Schließen wieder
steigen. Nach dem Schließen klingt der verbleibende Abstand mit der
bisherigen Halbwertszeit ab. Der Vergleich zieht die in der Ausgangskurve
enthaltene Erholung nur einmal ab. Dieses vereinfachte Modell trennt die
einzelnen Wärmeströme von Bauteilen und Luft nicht messtechnisch.

### Unterschiedlich lange Messreihen ab 0.22.1

Fensterkontakte können länger aufgezeichnet sein als Raum- und Außentemperatur.
Der geprüfte Beispielsatz für den Öffnungszeitpunkt bleibt erhalten. Fehlt
ein Kennwert im passenden und im gesamten ausgewählten Zonenbestand, kommen
abgeschlossene Messungen derselben Zone bis zum Trainingsstichtag infrage.
Ihre Dauer muss zwischen der halben und doppelten erwarteten Gesamtdauer
liegen und zur selben Gruppe gehören (bis 30 Minuten oder darüber).
Ein solcher Ersatz bleibt vorläufig. Die Karte nennt die Zahl vergleichbarer
Öffnungen mit messbarer Abkühlung. Die bisherige Freigabe stärkerer oder
schwächerer bereits belegter Raten bleibt unverändert.

Fehlt auch zonenübergreifend eine Rate, kann für kurze Öffnungen ein
positiver Temperaturabfall aus dem Zonenprofil einspringen. Die gekennzeichnete
Schätzung verteilt ihn linear auf die zugehörige Referenzdauer und endet
spätestens beim Profilwert oder der verfügbaren Innen-Außen-Differenz.
Bei bereits geöffnetem Fenster zählt nur der verbleibende Anteil. Daraus
wird kein Luftwechsel abgeleitet. Ohne aktuelle Außentemperatur oder ohne
thermische Grundlage bleibt die Linie aus. Für lange Öffnungen bleiben
drei vergleichbare gemessene Abkühlungen erforderlich.

## Adaptiver SHADOW-Fahrplan

Bei einem rollenden Profil mit Stabilisierung prüft OBSERVE jede Minute und
bei Kontakt- oder Befehlsänderungen einen gemeinsamen Fahrplan. In der Prognosekarte die Zone auswählen und den **SHADOW-Fahrplan**
öffnen. In der Einzelvorschau Beginn und Ende in der Home-Assistant-Zeitzone,
Minimum, Nominalwert, Maximum und Frist in Minuten eingeben. Ein Zieltermin
ersetzt das Wochenband nur für diese Vorschau. Danach gilt wieder das dann
aktuelle Programm. Der Termin muss innerhalb der nächsten 48 Stunden liegen.
Die Vorschau speichert kein Programm und erzeugt keine Aktoraufträge.

Das Komfortmaximum gilt für die eigenen Heizkreise einer Zone. Eine durch
diese Zone führende Leitung eines anderen Raums darf weiter Wärme abgeben.
Diese Wärme verkleinert die Reserve für eigene Impulse. Ein über dem Band
liegender Verlauf bleibt sichtbar, auch wenn die eigene Zone überhaupt nicht
heizt. Die Restlaufzeit eines bereits eingeschalteten Ventils und sein
Schließhub sind dabei keine frei abwählbare Wärme. Kontakt- und manuelle
Sperren sowie hydraulische Grenzen werden separat geprüft.

Der Rechenkern wertet ab der nächsten vollen Minute 48 Stunden aus. Bis
Stunde 1, 3, 6, 12, 24 und 48 gelten nacheinander 1, 5, 10, 15, 30 und
60 Minuten. Die Basiskurve interpoliert die korrigierten Stundenmittel ab dem
Messwert. Der zweite Tag verwendet die letzte verfügbare thermische
Grundprognose mit fortgeführter Nachwärme. Ein lineares Ventilmodell und
die analytische Antwort der beiden Wärmespeicher erhalten den zeitlichen
Verlauf an Rastergrenzen. Der Schätzwert für durchlaufende Zweige skaliert
den Zonenbeitrag mit Rohrlängenanteil und umgekehrtem Flächenverhältnis.
Das ist eine Näherung für vergleichbare Böden. Für die Wärmemenge gilt
die feste Druckstufe mit gemessener aktiver Spreizung oder der thermischen
Referenz von 12 K. Bei fehlendem Durchfluss eines Zweigs bleibt die Summe
unbekannt. Das ist keine Messung der verbrauchten Energie.

Die Lüftungskurve verwendet in den ersten drei Stunden den erwarteten
Zusatzverlust aus dem bedingten Szenario einschließlich gemeinsamer Öffnungen.
Bis Stunde sechs werden weitere Öffnungen in Viertelstunden gewichtet,
danach stündlich mit gelernten Tageszeiten und Unterscheidung zwischen
Werktag und Wochenende. Das trockene Maximum gilt auch bei ausbleibender
Lüftung. Nach einer beobachteten Schließung zählt die verbleibende Zeit
der konfigurierten Erholungsfrist, als Standard 60 Minuten.

Die begrenzte Suche prüft zuerst den fortgeschriebenen Vorgänger und
zusätzliche Impulse, danach Änderungen einzelner Flanken. Jeder übernommene
Kandidat wird auf Minutenbasis und an Zwischenextrema nachgerechnet.
Die Prüfung der Restwärme hält die letzte Basistemperatur fest und beachtet
die folgenden acht Tage der Wochenvorgaben. Frühester und spätester Beginn
sind die getesteten ersten direkten Starts mit demselben Mindestdefizit
und Nominalfehler wie die gewählte Lösung. Sie können zusammenfallen.
Eine abgeschlossene Suche besagt weder globale Optimalität noch erreichbaren
Komfort. Defizit in K·h, Nominalfehler in K²·h und Überschreitung in K
getrennt prüfen.

Nach fünf Sekunden Suchbudget bleibt der beste nachgeprüfte Zwischenstand
vorläufig. Ein gültiger Vorplan kann nach erneuter Prüfung erhalten bleiben.
Ein über zehn Minuten alter Stand gilt als veraltet. Die Hintergrunddiagnose
liefert je Zone einen MPC-Sensor mit Ausgabezeit, Profilrevision, erstem
Impuls, Fehlermaßen sowie acht Stützstellen zwischen 15 Minuten und 48 Stunden.
Die Speicherung setzt voraus, dass der HA-Recorder diese Sensoren aufnimmt.
Die Einzelvorschau schreibt keine solchen Daten. Die Berechnung läuft lokal
im Executor. Eine Auslagerung an den optionalen Rechendienst ist für diesen
Fahrplan noch nicht angebunden.

### Gestaffelte Neuplanung

| Suchbereich ab der nächsten vollen Minute | Normaler Abstand |
|---|---|
| 1 Stunde | 1 Minute |
| 3 Stunden | 5 Minuten |
| 6 Stunden | 15 Minuten |
| 12 Stunden | 30 Minuten |
| 24 Stunden | 60 Minuten |
| 48 Stunden | 180 Minuten |

Der größte fällige Suchbereich umfasst alle kürzeren Bereiche. Die Zeiten
späterer Impulse bleiben absolut erhalten. Bei einem Impuls über die Grenze
hinaus darf sich der Beginn ändern, solange die Anforderung ab der Grenze
unverändert bleibt. Die physikalische Prüfung läuft immer bis Stunde 48 und
prüft die Nachwärme darüber hinaus. Gemessene Befehle und Laufzeiten haben
Vorrang vor früheren Vorschlägen. Bei einem verpassten Start kann der
Rechenkern die Mindestdauer neu ansetzen oder den Vorschlag streichen.
Beide Varianten müssen dieselbe vollständige Prüfung bestehen.

Eine Profiländerung, ein Kontaktwechsel, eine geänderte Pumpen- oder
Ventilanforderung und eine Einzelvorschau lösen eine Gesamtsuche aus.
Bei der Minutenprüfung gilt dies auch für einen unbrauchbaren Vorplan
und Änderungen der wetterbedingten Korrektur für Stunde 24 über der
eingestellten Umschalttoleranz. Weicht die gemessene Raumtemperatur über
diese Toleranz hinaus ab, wird mindestens der nächste Drei-Stunden-Abschnitt
neu geplant. Eine bereits fällige größere Suche bleibt fällig. Im Ruhezustand
ohne nahen Impuls genügt die Prüfung, wenn zusätzliche Wärme den Komfort
über den gesamten Horizont nicht verbessern kann.

Am MPC-Sensor zeigt `optimized_minutes` den tatsächlich bearbeiteten
Suchbereich. Null bedeutet reine Prüfung. `refresh_reason` nennt den
Anlass, `unfinished_minutes` den noch offenen Suchbereich. Ein begrenzter
Fernlauf wird spätestens bei der nächsten fälligen Sechsstundensuche nach 15 Minuten wieder aufgenommen.
Die fünf Sekunden begrenzen die Kandidatensuche. Die Zeit für
Messdatenabruf, Modellvorbereitung und Pflichtprüfung kommt hinzu.

### Heizimpulse zusammenlegen

Im verbleibenden Suchbudget prüft SHADOW, ob zwei aufeinanderfolgende
Impulse desselben Ventils zu einem kürzeren Lauf zusammengefasst werden
können. Bei identischen Ein- und Ausschaltzeiten mehrerer Gruppen prüft
es zusätzlich deren gemeinsame Änderung. Eine Einzeländerung könnte die
Mindestpause der Pumpe unterschreiten. Auch einzelne Impulse lassen sich
gleichzeitig verschieben und kürzen.

Der Vergleich bezieht sich auf den bereits geprüften Plan desselben
Rechenlaufs. In jeder Zone dürfen Mindestdefizit (K·h), quadratischer
Nominalfehler (K²·h) und größte Überschreitung (K) jeweils höchstens
gleich bleiben. Anlagenweit müssen Wärme in Wh und Anzahl aller Pumpen-
und Ventilwechsel mindestens gleich gut sein, mindestens eine der beiden
Größen muss sich verbessern. Bei unbekannter Wärme entfällt dieser Schritt.
Es gelten die bisherige Rangfolge, die hydraulische Prüfung, das feste
Ende der Nahsuche und die minutengenaue Nachprüfung mit Nachwärme.
Die Prüfung gilt für die Modellprognose des jeweiligen Schritts. Spätere
Messungen und Neuplanungen können zu anderen Ergebnissen führen.

### Nachtabsenkung mit begrenzter Restwärme

Die Absenkung ist im adaptiven SHADOW-Fahrplan je Zone optional. Ohne
`night_setback` gilt das Maximum wie bisher. Beispiel für ein privates
Profil unter `zones.<zone>.shadow.night_setback` mit fiktiven Prüfwerten

```json
{
  "start_hour": 23,
  "end_hour": 7,
  "maximum_c": 18,
  "ceiling_c": 18.4,
  "residual_k": 0.1
}
```

Der lokale Zeitplan muss zum Start auf genau dieses Maximum sinken, es
durchgehend halten und am Ende wieder anheben. Sommerzeitwechsel ändern
die tatsächliche Dauer. Abweichende Bänder und Einzelvorschauen bleiben
streng. Jede Regel gilt nur für die passive Planung. Pilotbetrieb,
technische Grenzen und manuelle Sperren bleiben unverändert.

Der Planer prüft die trockene Temperatur ohne unterstellte Lüftung. Nur
wenn der gemeinsame Beitrag aller optionalen eigenen Impulse beim
Nachtbeginn bereits abklingt und während der Nacht kein weiterer eigener
Wärmeeintrag geplant ist, darf dieser Beitrag die reguläre Grenze
überschreiten. Ein neuer direkter Impuls innerhalb der Nacht erfordert
die strenge Prüfung. Das reguläre Band und dessen Überschreitung bleiben
in der Auswertung sichtbar. Bereits vorhandene Wärme und durchlaufende
Leitungen bleiben Teil der Prognose.

Die gemeinsame Grenze der Nacht ergibt sich aus dem größeren Wert von
regulärem Maximum und niedrigster trockener Basis der Nacht, zuzüglich
`residual_k`. Sie liegt höchstens bei `ceiling_c` und dem vorherigen
Tagesmaximum. Spätere Planungen können sie nur absenken. Der lokal
gespeicherte Eintrag `room_night_caps` enthält je Zone und UTC-Nachtbeginn
nur diese Obergrenze. Ein Sensorereignis, ein verworfener Plan oder ein
Neustart geben den Spielraum nicht erneut frei. Beim nächsten gültigen
Plan werden entfallene Nächte entfernt. Ein altes Backup ohne diese
Tabelle wird beim Wiederherstellen ergänzt.

### Vorheizen bei jeder Erhöhung des Minimums

Mit `morning_preheat: true` im Objekt `night_setback` gilt eine gezielte
Ausnahme für die Vorbereitung eines steigenden Morgenminimums. Ohne diese
Option bleibt die oben beschriebene Prüfung bestehen. Nachtbeginn und Ende
müssen zum Wochenprogramm passen. Bei einer Neuplanung mitten in der Nacht
wird der Beginn anhand der lokalen Programmzeit rekonstruiert.

Für jede Erhöhung des Minimums, auch am Abend oder über Mitternacht,
bestimmt der Planer rückwärts den rechnerisch spätesten Start. Dazu prüft
er die Temperatur ohne neue Heizung, Lüftungsverluste, Öffnungshub und die
unter den Durchfluss- und Gruppengrenzen verfügbare Wärmeantwort. Ein
späteres, höheres Minimum kann einen früheren Start erfordern. Der Planer
prüft zuerst die Termine und den laufenden Mindestbedarf samt Lüftungsreserve, vermeidet dann verfrühte Zufuhr
und minimiert den Überschuss zum Termin vor dem übrigen Komfortfehler.
Das Suchbudget und die gemeinsame Pumpe begrenzen die erreichbare Lösung.

Nur für eigene Vorheizimpulse gilt in diesem Fenster das folgende
Morgenmaximum. Bei knapper gemeinsamer Hydraulik können Zonen zeitlich
versetzt früher beginnen. Die Prüfung ohne diese Impulse bleibt bestehen,
damit frühere Wärmeeinträge keine zusätzliche Freigabe erhalten.
Die Grenzüberschreitung gegenüber dem Nachtprogramm bleibt messbar.

Der Wocheneditor weist auf Sprünge gegenüber dem vorigen Programmpunkt hin,
auch über den Wochenwechsel. Ein Maximum unter dem vorigen Nominalwert kann
wegen der Trägheit schwer einzuhalten sein. Ein Minimum über dem vorigen
Maximum kann Vorheizen erfordern. Diese Hinweise erlauben das Speichern.
Innerhalb eines Punkts gilt weiterhin Minimum ≤ Nominalwert ≤ Maximum.
Der SHADOW-Fahrplan vergleicht die Grenzen an allen Stützstellen
zusätzlich mit der berechneten Temperatur. Eine Prognose ist keine Garantie.

### Folgeimpulse bei steigenden Mindestwerten

Jeder Anstieg des Minimums ist ein eigener Zieltermin. Er bleibt auch nach
dem Ende der Nacht relevant. Die Prüfung umfasst den Übergang von einer
ausgesetzten Mindestgrenze zu einer wieder geltenden Vorgabe. Bei einem
einzelnen Zieltermin gelten die Grenzen aus der Vorschau. Die Ausnahme
vom Nachtmaximum bleibt an das ausdrücklich aktivierte Vorheizen gebunden.

Für jeden noch verfehlten Termin prüft SHADOW zusätzliche Startzeiten
und variiert die Dauer. Ein bereits geplanter Impuls kann ersetzt oder
nach der Mindestpause durch einen Folgeimpuls ergänzt werden.
Eine kürzere Wärmezufuhr zu einem früheren Zeitpunkt kann genug Zeit für
die Wärmeübertragung lassen und zugleich die Restwärme am Abend senken.
Die Simulation prüft dafür die späteren Obergrenzen einschließlich der
Nachwärme hinter dem Planungshorizont. Eine bevorstehende Überschreitung
ist kein Anlass für einen zusätzlichen Heizimpuls.

Die Suche prüft zuerst nahe Termine. Sie tastet pro Beginn mögliche
Endzeitpunkte durch Intervallhalbierung ab. Die gemeinsame Pumpe und
konkurrierende Ventile können Lücken im zulässigen Bereich erzeugen.
Die zusätzliche Suche liefert damit Kandidaten für die gemeinsame
Optimierung, keinen Beweis für Unerreichbarkeit oder ein globales Optimum.

Die Startschätzung prüft außerdem, ob voller Durchfluss bis zum Termin
zu viel Wärme für die folgende Nacht hinterlassen würde. Für einen
vorgegebenen Beginn bestimmt sie die kürzeste voraussichtlich ausreichende
Zufuhr und prüft deren Beitrag am nächsten passenden Nachtbeginn, auch
im Nachlauf mit fortgeschriebener trockener Basis. Dadurch kann ein kürzerer Impuls früher beginnen und noch
vor dem Zieltermin enden. Diese Einzelabschätzung ersetzt weder die
gemeinsame Minutenprüfung noch den Nachlauf über den Horizont hinaus.

### Vorausschauende Lüftungsreserve im adaptiven SHADOW-Fahrplan

Der adaptive Fahrplan verwendet bei `anticipate_ventilation` und vorhandenem
`physics`-Profil die Wärmekapazitäten von Boden und Raum, den Leitwert
zur Außenluft und die zonenspezifischen Parameter unter
`transfer.room_by_zone`. Die bisherige Viertelstundenplanung und der Pilot
erhalten keine neue Freigabe. Ohne geeignete Parameter bleibt die bisherige
Temperaturabschätzung verfügbar.

Bei jeder regulären Neuberechnung wird der aktuelle gültige CO₂-Wert
zusammen mit dem robusten Trend der letzten 30 Minuten ausgewertet.
Datenlücken und Fensteröffnungen unterbrechen den Trend. 1.500 ppm sind
ein Richtwert. Ein fehlender CO₂-Wert bleibt unbekannt. Das gelernte
Zeitfenster kann weiter verwendet werden. Bei einer geänderten Schwellenzeit
oder Bedarfsklasse werden mindestens die nächsten sechs Stunden neu gesucht.
Fällige längere Berechnungen, Wetteränderungen und Sperren behalten Vorrang.

Für die nächsten drei Stunden sind frühere, zentrale und spätere Öffnung
Alternativen eines Ereignisses. Die heuristische Verteilung 25/50/25
innerhalb des Öffnungsfalls ist eine Modellannahme. Gleiche Zeitpunkte
werden zusammengefasst. Wenn beide Schätzungen verfügbar sind, werden
historische und CO₂-bedingte Öffnungswahrscheinlichkeit gleich gewichtet.
Auch der mittlere Zeitpunkt kombiniert den zeitlichen Schwerpunkt mit der
erwarteten Schwellenzeit. Zeitlich überlappende gemeinsame CO₂-Prognosen
können den gemeinsamen Anfang vorgeben. Jedes Luftvolumen zählt nur einmal.
Eine Schließung ist erst mit allen geschlossenen Kontakten bestätigt.
Bei ausbleibender Öffnung wird keine angenommene Entnahme im nächsten
Plan als gemessene Schuld fortgeschrieben. Ein bestätigtes offenes Fenster
sperrt die Zone. Für die beobachtete Erholung zählen die Messwerte und
die konfigurierte Frist. Die erste Prognose wird nicht erneut abgezogen.

Die Wärmeentnahme einer Öffnung in Wh ist 0,336 × Volumen in m³ ×
effektive Luftwechsel × positive Temperaturdifferenz in K. Der erwartete
Wert multipliziert das Ergebnis einmal mit der Öffnungswahrscheinlichkeit.
Ab Stunde drei werden je Viertelstunde die gelernten lokalen Häufigkeiten
für Tageszeit und Wochentyp ausgewertet. Für die typische Öffnungsdauer
wird die noch belegte Wahrscheinlichkeit aus weiteren Starts herausgenommen.
Die Temperaturdifferenz ist eine Linearisierung am verfügbaren Ausgangswert.

[Speicherbilanz](../../custom_components/thermotwin/room_mpc_air.py)
rechnet in Minutenschritten relativ zum trockenen Verlauf. Der fehlende
Energieinhalt D in Wh wird um die vermiedenen Hüllverluste vermindert und
um die Lüftungsentnahme erhöht. Ein zweiter Zustand F in Wh beschreibt
die noch ungleich verteilte Entnahme. Er klingt zusätzlich mit der
geschätzten Erholungshalbwertszeit ab. Der langsamere Speicher kühlt um
(D − F) / C ab, die Luft mit schnellen Oberflächen zusätzlich um F / C_fast.
C ist die Gesamtkapazität in Wh/K. C_fast wird aus dem beobachteten
Temperaturabfall geschätzt und auf Luft- bis Gesamtkapazität begrenzt.
Ohne Außenverluste bleibt die Summe der beiden Energiemengen erhalten.
Die Erholung der Luft verschiebt Wärme zwischen den Speichern. Diese
inkrementelle Rechnung ersetzt keine Messung der Estrichtemperatur.
Beim nächsten Lauf bildet die aktuelle Mess- und Heizvorgeschichte den
neuen Ausgangspunkt. Es gibt kein zweites persistentes Messjournal.

Für die Reserve prüft der Planer die erwartete Entnahme zu den alternativen
Erholungsfristen. Die Gewichte der Zeitpunkte sind bedingt auf eine Öffnung
und summieren sich zu eins. Nur Wärme vor dem möglichen Fensteröffnen zählt
zur Reserve. Der normale Bedarf enthält die längerfristige Lüftungshäufigkeit
ab Stunde drei. Die kurzfristige Hypothese beeinflusst erst die zweite Prüfung.
Bei erwarteter oder erreichter CO₂-Schwelle vergleicht der Planer frühere Starts
des nächsten geeigneten Impulses je Zone im veränderbaren Horizont. Dafür sind
bis zu einem Fünftel des Suchbudgets, höchstens 0,6 Sekunden vorgesehen.
Bei unbekannter Gesamtwärme erfolgt keine Verschiebung. Die Minutenprüfung
wiederholt Ventilhub, Pumpenlauf und Heizgrenzen im Verbund. Sie vergleicht
Mindestdefizit, Nominalfehler, Überschreitung und Vorheiztermine je Zone für
beide Verläufe. Die Karte nennt alten und neuen Beginn. Ein tatsächlich
früher geöffnetes Fenster kann die ausgeführte Wärmemenge dennoch ändern.

#### Was eine neue Installation selbst lernt

Im vollständigen OBSERVE-Profil startet der erste Abruf die Auswertung der
verfügbaren Fensterhistorie. Stündlich wird mit sechs Stunden Überlappung
nachgelernt. Im Einrichtungsdialog startet **Lüftungsmodell → Aus Recorder
neu lernen** den vollständigen Durchlauf erneut. Der letzte gültige Stand
bleibt bis zum Austausch sichtbar, solange die Sensorzuordnung gleich bleibt.
Die Auswertung erfolgt lokal, ohne Sprachmodell. Sie benötigt bestätigte
Zuordnungen, Fensterkontakte und für die Energiebilanz Raumvolumen, Innen-
und Außentemperatur sowie einen geeigneten CO₂-Sensor.

Die [Auswertung](../../custom_components/thermotwin/room_habits.py) vergleicht
zeitliche Muster und thermische Parameter auf späteren Zeitblöcken. Aus der
ausgewählten Population werden bei verbundenen Messungen an mindestens drei
verschiedenen UTC-Tagen die Mediane von Dauer, Abkühlrate, effektivem
Luftwechsel und Erholungshalbwertszeit berechnet. Das ist eine Mindestbasis
für den vereinfachten Ansatz, kein Nachweis identifizierbarer Bauteilwerte.
Ohne vollständiges Speicherprofil ergibt sich aus dem Temperaturabfall bei
gleichmäßiger Entnahme eine wirksame schnelle Kapazität. Die Abweichung
klingt mit der gemessenen Halbwertszeit ab. Die unbekannte gesamte
Speichermasse und Restenergie werden nicht ausgewiesen.

Für den adaptiven Fahrplan müssen ein rollendes SHADOW-Profil mit
Stabilitätsgrenzen, Wochenprogrammen und aktivierter Lüftungsvorschau
vorliegen. Der normale Installationsscan für Temperaturprognosen und
Heizgewinne bleibt separat. Eine bestätigte Pumpendruckstufe und ihre
Kreisdurchflüsse, Ventilzeiten, Leitungswege und Schutzgrenzen sind
Anlagendaten. Lernläufe ersetzen diese Angaben nicht. Die reduzierte
Reaktion bestimmt weder den Schichtaufbau noch den Wärmeübergang durch
jedes Bauteil.

### Optionales Komfortmaximum

Im OBSERVE-Komfortdialog lässt sich **Max.** bei jedem Wochenpunkt, einer
absoluten Programmvorgabe oder einer befristeten Änderung leeren. Neue Punkte
erhalten weiterhin die voreingestellten Abstände. Ein gelöschtes Maximum
bleibt beim Verschieben des Nominalwerts leer. Relative Programme übernehmen
die Grenzen des Ausgangspunktes. Der Wochenplan speichert dafür ausdrücklich
`maximum_offset_k: null`. Null Kelvin Abstand bedeutet dagegen eine Grenze
genau am Nominalwert. Tagesprofil und Terminvorschau akzeptieren ein fehlendes
oder leeres (`null`) Feld `maximum_c`. Ein ungültiger Zahlenwert ist kein
Verzicht auf eine Grenze.

Ohne Nachtmaximum entfällt die Restwärmegrenze dieser Nacht. Die Planung
prüft weiterhin den nächsten begrenzten Zeitraum einschließlich Nachwärme.
Bei gesetzter Nachtgrenze kann die explizite morgendliche Vorheizausnahme
die Grenze des Folgepunkts übernehmen, auch wenn dieser kein Komfortmaximum
hat. Sie setzt einen Anstieg des Minimums zum konfigurierten Nachtende
voraus. Alle Anstiege des
Minimums sind unabhängig von der Uhrzeit Zieltermine. Ein höherer Nominalwert
allein erzeugt keinen neuen Mindesttermin.

Die lokalen technischen Pilotgrenzen gelten separat. Der eigenständige
Anlagen- und Simulationseditor behält sein bisheriges Pflichtfeld.
