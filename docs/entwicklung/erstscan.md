# Anlage aus dem Recorder einrichten

Der Assistent funktioniert lokal im administrativen OBSERVE-Panel. Er verändert die ThermoTwin-Konfiguration und legt Prognosen an. Die Pumpe und die Ventile bleiben bei der bisherigen Heizungssteuerung. Für ein bereits eingerichtetes Profil der Version 2 kann derselbe Vergleich mit den bestehenden Zuordnungen laufen. Ein Profil der Version 1 bleibt lesbar und wird nicht automatisch umgerechnet.

Wer zunächst nur Raumtemperaturen und Stellanforderungen aufzeichnet, kann mit dem [Schnellstart](lernstart.md) beginnen. Der spätere Wechsel erhält die vorhandene Zuordnung und setzt die vollständige Prüfung aller bisherigen Zonen voraus. Bei einer neuen Vollmodell-Zuordnung bleibt jede Zone vorläufig, bis bei der ersten Übernahme eine geprüfte Heizwirkung vorliegt und die Temperaturprognose auf keinem der fünf Horizonte einen höheren mittleren absoluten Fehler als die konstante Vergleichsprognose hat.

## Zuordnungen bestätigen

1. **Anlage einrichten** öffnen. Bei einer neuen Anlage **Zuordnung vorschlagen** wählen. Fühler und Befehle nach Messort, Einheit und Bedeutung prüfen. Ein Pumpenbefehl beschreibt eine Anforderung. Die elektrische oder hydraulische Wirkung ist damit nicht bewiesen.
2. Pumpengruppe und Außentemperatur auswählen. Einen Vorlauf nur zuordnen, wenn er tatsächlich das gemischte Wasser der Fußbodenheizung misst. ThermoTwin schlägt passende Registry-Einträge aus Geräteklassen, Einheiten, Bereichen und Namen vor. Es schreibt keine Befehle an diese Entitäten.
3. Pro unabhängiger Luftzone einen Raumfühler, Fläche, Höhe, Fensterkontakte und alle eigenen Kreise eintragen. Zusammenhängende Räume können dieselbe Zone bilden. Ein gemeinsam angesteuertes Ventil innerhalb der Zone erhält nur eine geschätzte Wirkung. Ein Eingang darf keine voneinander unabhängigen Zonen steuern. Die einfache Einrichtung ordnet die Rohrlänge vollständig der eigenen Zone zu. Für durchlaufende Leitungen, Nachbarräume und weitere Eingänge ein differenziertes [lokales Profil](observe-prognose.md) verwenden.
4. Je Temperaturfühler das zulässige Messalter anhand seiner Meldungen prüfen. Die Feldangabe ist in Sekunden. Ein langsamer Fühler kann mit einer zu kurzen Frist komplette Stunden verlieren. Die tatsächliche Frist prüft man unter Datenqualität. Bereits gebundene Quellen dort ändern. Die neuen Fristen gelten ab dem Beginn der neuen Zuordnung.
5. Zusammenfassung prüfen, Häkchen setzen und **Scan starten**. Das Schließen des Dialogs beendet die Hintergrundarbeit nicht. **Pausieren** unterbricht am nächsten kontrollierten Punkt. **Fortsetzen** setzt bei unveränderten Quellen am letzten gespeicherten Block an. **Verwerfen** entfernt den Arbeitsstand.

Die Analyse nutzt die lokal zugänglichen Daten des HA-Recorders. Registry-Identität, Erstellungsdatum, Umbenennungen, Bindungsrevision und Recorder-Filter begrenzen den Zeitraum. Bei neuen Zuordnungen darf die bestehende HA-Historie derselben Identität genutzt werden. Eine geänderte Bindung darf die alte Historie nicht rückwirkend umdeuten. Fehlende Messungen, Wiederherstellungswerte und Neustartlücken bleiben Lücken. Vor dem erhaltenen Rohverlauf können kompatible vollständige Stundenmittel langsame Merkmale liefern. Aus Mittelwerten werden keine Befehlsflanken abgeleitet.

## Was lokal gespeichert wird

Die Prüfung endet an einer festen, abgeschlossenen UTC-Stunde. ThermoTwin liest jeweils höchstens drei Tage in einem Schritt, gibt dazwischen die Ausführung frei und passt jeweils eine Zone im Hintergrund an. Messereignisse bleiben im Recorder. Abgeleitete Stundenmerkmale und gemeinsame Anforderungsanteile liegen während des Scans in der privaten Projektdatenbank. Das gilt auch bei Pause, Ausfall oder Neustart bis zum Abschluss oder Verwerfen. Nach regulärem Abschluss, erkanntem Quellenwechsel im Lauf oder Verwerfen entfallen die Stundenblöcke. Der Scanbericht, Zuordnungen, Parameterstände, Rückfallstand und die letzten 32 Entscheidungen der laufenden Nachprüfung enthalten lokale Daten. Sicherungen vertraulich behandeln.

Für die erste produktinterne Anpassung wird kein weiterer Rechendienst benötigt. Der bestehende optionale Rechendienst übernimmt diesen Scan derzeit nicht. Die Gleichungen und zulässigen Merkmale sind durch die Softwareversion festgelegt. Eine Installation liefert Messungen, Anlagenparameter und die bestätigte Topologie.

## Ergebnis bewerten

- Die zeitlich ersten rund 60 Prozent der nutzbaren UTC-Tage dienen der robusten Anpassung. Die folgenden rund 20 Prozent wählen das Modell. Die letzten rund 20 Prozent prüfen das eingefrorene Ergebnis. Zielintervalle dürfen die Grenzen nicht überspannen. Ein unterbrochener Verlauf braucht wieder zusammenhängende Vorgeschichte.
- Die Tabelle zeigt je Horizont den mittleren absoluten Fehler in Kelvin. **Konstant** schreibt den letzten Messwert fort. **Bisher** nutzt die vor dem Scan aktive Prognose, sofern verfügbar. Die Vergleichszeilen beziehen sich auf dieselben Stunden. Überlappende Horizonte ergeben keine unabhängigen Versuche.
- **Nur Temperaturprognose** bedeutet, dass die gemessenen Heizanforderungen keinen belastbaren neuen Schluss auf die Wirkung jeder Ventilgruppe zulassen. Fehlende Anregung, gemeinsam laufende Gruppen und zu wenige unabhängige Prüftage lassen sich durch länger laufende Optimierung allein nicht beheben. Eine vorhandene SHADOW-Wirkung bleibt in diesem Fall erhalten. Ein Erstprofil erfindet keine Ersatzwirkung.
- SHADOW vergleicht Wärmeeinträge unter den tatsächlich aufgezeichneten Befehlen. Das prüft eine bedingte Rekonstruktion. Die Temperatur bei einem abweichenden Heizplan kann der Recorder nicht belegen. Die Energieverteilung und einzelne Bauteilwerte sind ohne zusätzliche Messungen oft nicht eindeutig bestimmbar.
- Nur bewusst ausgewählte Zonen übernehmen. Bei einer Erstübernahme werden nur diese Zonen aktiviert. Die übrigen Kreise bleiben Teil der hydraulischen Topologie. Nicht aktivierte Luftzonen müssen später im lokalen Profil ergänzt werden. Vor der ersten Übernahme gibt es keinen früheren Modellstand. Spätere Änderungen lassen sich bei weiterhin passenden Bindungen und persönlichen Programmen mit **Vorheriges Modell** zurücknehmen.

## Laufende Nachprüfung

Beim Übernehmen kann die automatische Nachprüfung der gewählten Zonen eingeschaltet werden. Manuelle Übernahmen nimmt der Betreiber selbst zurück. Die automatische Rücknahme gilt erst für die darauffolgenden automatischen Wechsel. Die Auswahl betrifft ausschließlich Temperaturprognosen. Das sind die aktuellen Entwicklungsannahmen in `installation_learning.py` und `installation_policy.Limits`. Sie stellen keine Anlagengrenzwerte dar.

| Vergleich | Prüfannahme |
| --- | --- |
| Termin | Nächste fällige volle Stunde frühestens neun Tage nach Freigabe oder letzter Prüfung. Nicht bei laufender, pausierter oder ausstehender manueller Prüfung. |
| Daten | Frische Prüftage ab einem folgenden UTC-Tagesanfang, 96 gepaarte Stunden an mindestens sieben Tagen je Horizont. Im 1-h-Vergleich je zwölf aktive und inaktive Stunden an mindestens zwei Tagen. Unbekannte Aktivität sperrt den Wechsel. |
| Qualität | In keinem Horizont schlechterer MAE, absoluter Bias oder P90 als bisher. MAE auch in aktiven und inaktiven Teilmengen nicht schlechter. Die konstante Prognose darf im Gesamtvergleich je Horizont nicht besser sein. |
| Übernahme | Der über fünf Horizonte gemittelte MAE muss um mindestens 5 Prozent und mindestens 0,01 K sinken. |
| Rücknahme | Beide eingefrorenen Modelle werden auf neuen Daten nach dem Wechsel erneut berechnet. Gewinnt der Vorgänger nach denselben Einzelprüfungen um mindestens 10 Prozent und 0,02 K, hat die Rücknahme Vorrang vor einem neuen Kandidaten. |

Bei zu wenigen Daten wächst der Vergleichszeitraum weiter. Eine Änderung der Modellversion, der Bindungen oder der zugelassenen Recorder-Quellen stoppt die automatische Übernahme. **Lernen beenden** behält die aktive Prognose. Für weitere automatische Vergleiche ist eine neue Bestätigung erforderlich. Komfort, Heizgewinne, Aktorzuordnungen und Schutzgrenzen sind von der automatischen Anpassung ausgeschlossen.

## Vom Wochenprogramm zur Probe

[Zonenprogramme einrichten](zonenprogramme.md) und die zeitgenauen Ziele in der Prognosekarte prüfen. Für eine gemeinsame [Trockenprobe](standortpilot.md) muss zu jedem beteiligten Kreis ein verwendbarer Plan vorliegen. Neue Installationen ohne gemeinsame Vorgaben können mit vollständigen Wochenplänen und den eingegebenen Grenzen eine temporäre gemeinsame Vorschau prüfen. ThermoTwin speichert diese Grenzen nicht als Anlagenfreigabe. Die Prüfungen am realen Standort bleiben separat.

## Passiver Vergleich der Raumphysik

**Anlage einrichten → Raumphysik · Vergleich** berechnet für gebundene Vollprofile einen eigenen Kandidaten (room-rc-2). Die Messwerte stammen aus abgeschlossenen Recorder-Stunden. Bei einem neuen Scan werden weder das aktive Modell noch geplante Impulse geändert.

1. **Auskühlung**. Für eine getrennte Schätzung müssen die Zielstunde und zwölf vorherige Stunden ohne Wärmeeintrag sowie die letzten vier Stunden ohne Fensteröffnung vorliegen. Je Variante sind mindestens 96 verwendbare Stunden an fünf UTC-Tagen nötig. Die Bilanz berücksichtigt Außenluft und wahlweise Flur oder Nachbarzone. Der Flur ist eine gemessene innere Referenz. Eine schwach belegte oder von der Außenluft nicht unterscheidbare Referenz entfällt.
2. **Bodenwärme**. Aus Vorlauf, plausiblem Rücklauf und konfiguriertem Durchfluss entsteht eine geschätzte Wärmedosis pro Fläche. Fehlt bei bekanntem Durchfluss eine belastbare Spreizung, gilt die vorhandene Referenzspreizung. Ein aktiver unbekannter Teilstrom sperrt die betreffende Stunde. Für jeden Stundenschritt gilt mit Dosis Q und Speicher S in Wh/m² und Verzögerung τ in Stunden die Bilanz S_neu = (S_alt + Q) · exp(−1/τ). Die Differenz S_alt + Q − S_neu gelangt in die Raumbilanz. Der Startwert erfasst nur den bekannten Anteil der zwölf Stunden vor der Prognose. Auch danach klingt die gespeicherte Wärme weiter ab.
3. **Heizwirkung**. Aus der beobachteten Temperaturänderung abzüglich der Ruhebilanz folgt der wirksame Gewinn je freigesetzter Wärmedosis. Fehlende Anregung bleibt sichtbar. Ein reiner Ruhebefund begründet keine Heizwirkung. Die geschätzte Kapazität und der Gesamtleitwert hängen von den hydraulischen Annahmen ab. Der Gesamtleitwert umfasst auch den Austausch mit der verwendeten Innenreferenz. Er ist kein U-Wert der Außenwand.
4. **Prognose**. Zur Identifikation der Verzögerung sind bereits abgeschlossene Anregungen aus der Kalibrierphase zulässig. Die Wahl der Prognose vergleicht auf dieser Phase zusätzlich kausale Szenarien anhand der mittleren MAE über die verfügbaren Horizonte. Möglich sind reine Nachwärme, ein mit beobachteter Laufwahrscheinlichkeit abklingender laufender Impuls oder eine aus wiederholten Starts abgeleitete mittlere Last. Die bisherige gemeinsame Schätzung mit Zwölfstundenmittel bleibt als Alternative verfügbar. Es gilt immer genau ein Eingangsszenario. Die spätere Prüfung speist keine zukünftigen Befehle, Fensterzustände oder Temperaturen ein. Die beobachteten Befehle dienen nach der Prognose zur Einteilung der Testfälle.

### Separater Netzvergleich und Kalibrierung

**Anlage einrichten → Raumphysik · Vergleich → Durchfluss und Messunsicherheit** zeigt die Konfiguration. Der Vergleich verändert weder Aktoren noch das aktive Prognoseprofil. Unter jeder Zone stehen die Ergebnisse des zusätzlichen Netzes aus Boden, Raum und Gebäudemasse. Der Rücktest verwendet zurückgehaltene Zielstunden. Die frühere Trainingshistorie des aktiven Vergleichsprofils kann diese Stunden enthalten. Die Rekonstruktion kennt spätere Eingänge und ist nur eine Diagnose.

Der Heizfall umfasst mindestens eine eigene oder querende Heizanforderung bis zur Zielstunde. Für den Nachlauf muss das gesamte Zukunftsfenster ohne Anforderung bleiben und in den zwölf abgeschlossenen Stunden zuvor Wärme eingetragen worden sein. Pro Gruppe und Horizont sind mindestens zwölf Paare an zwei UTC-Tagen nötig. Die Toleranz gegenüber dem vorhandenen mittleren absoluten Fehler beträgt 0,05 K bis sechs Stunden und 0,10 K danach. Diese Vergleichsziele verleihen keine Schaltberechtigung.

Der Vergleich nutzt drei Startwerte, begrenzte physikalische Parameter und getrennte Zeitblöcke. Bleibt die Sommerauswahl ohne Heizlast, werden die letzten ein bis zwei Winterheiztage für die Auswahl reserviert, solange fünf geschlossene Heiztage zum Lernen bleiben. Ein Testblock wandert dadurch nicht. Der Suchlauf bewertet je Horizont und Phase eine zeitlich geschichtete Stichprobe und alle Auswahlpunkte. Nach der Auswahl aus acht Kombinationen für Tagesmuster folgt eine gemeinsame Nachoptimierung. Fünf aufeinanderfolgende vollständige Runden mit jeweils weniger als 0,005 K zusätzlicher Verbesserung beenden die Suche. Das ist ein lokales Plateau.

**Fassade** ist die Bruttofläche zur Außenluft in m² einschließlich Öffnungen. Ein leerer Eintrag lässt die Fläche unbekannt. Die Szenarien mit 0,25 bis 2 W/(m² K) ersetzen den bisherigen Außenleitwert im Vergleich. Ein gemeinsamer effektiver Wert trennt Fenster, Wand und Infiltration nicht. Die Fläche bleibt auch dann gespeichert, wenn der freie Ansatz genauer ist.

**Durchfluss** bleibt pro Druckstufe konfiguriert. Auf Stufe 1 kann ein Administrator eine Liste bereits zeitlich zugeordneter Einzelkreisablesungen speichern. Jede Zeile benötigt eine Versuchskennung, Unix-Zeit in Sekunden, bestätigten Alleinbetrieb mit vollständig angeforderten Ausgängen, Dauer des stabilen Betriebs in Sekunden, Leistung in W, gemischten Vorlauf und Kreisrücklauf in °C sowie Messwertalter in Sekunden. Ein synthetisches Beispiel für eine einzelne Zeile ist unten angegeben.

```json
[{"trial":"A","ts":1704103200,"solo":true,"stable_s":900,"power_w":1163,"knx_vl_fbh_c":35,"knx_rl_c":25,"knx_vl_age_s":30,"knx_rl_age_s":15}]
```

Optional liefern `primary_lph`, `supply_c` und `return_c` eine Gegenrechnung. Für einen abweichenden Versuchswert müssen zwei Reihen mit mindestens je drei geeigneten Ablesungen vor dem frühesten Auswahlbeginn der betroffenen Zonen vorliegen. Eine Zeile allein reicht nicht. Sperren schließt den Kreis von der automatischen Nachkalibrierung aus. Nach Entsperren löscht **Messreihe zurücksetzen** die Eingabe des Kreises. Änderungen verwerfen die zugehörigen Versuchsergebnisse. **Neu bestimmen** berechnet sie erneut. Die lokale private HA-Ablage hält die letzten drei Parametersätze je aktuellem Eingabestand sowie getrennte Eingaben früherer Zuordnungen. Bei Entfernen des Eintrags wird diese Ablage gelöscht.

Für den Fühlervergleich sind eindeutige Rücklaufsensoren und vollständige isolierte Ventilstarts erforderlich. Die ersten 25 Minuten bestimmen ein Szenario, die folgenden 20 Minuten prüfen es. Das frühe Minimum initialisiert die Rohrtemperatur rückblickend. Kontakt, Umgebung, Ventilhub und Rohrquerschnitt bleiben Annahmen. Die Auswertung schreibt keine Sensoroffsets. Ohne verwertbare Rohdaten bleibt die Transportdiagnose leer. Die Stufen 2 und 3 erhalten keine aus Stufe 1 abgeleiteten Werte.

### Physikalischer Impulsvergleich in SHADOW

Nach der passiven Identifikation zeigt der Fahrplan je geeigneter Zone eine getrennte Versuchsrechnung. Der gemeinsame Plan, die Wochenprogramme und alle Ausgänge bleiben unverändert. Bei Pilotbetrieb, anderer Profilbindung, manueller Sperre, fehlendem Fit oder unbekannter Leistung des ersten Ventils entfällt dieser Vergleich. Ein Versuch kann auch bei noch verfehlten Prognosezielen erscheinen.

Der Vergleich variiert nur das Ende des ersten Impulses um 1, 5, 15 und 30 Minuten in beide Richtungen. Die anderen Befehle bleiben fest. Die Varianten verschiedener Zonen sind einzeln zu lesen. Jede Änderung muss die gemeinsame Pumpen- und Ventilprüfung mit den ursprünglichen und den versuchsweise bestimmten Durchflüssen sowie die bisherige Maximalprüfung bestehen. Die letzten sechs Stunden des Horizonts bleiben für die Nachwärme frei von neuen Stoppvarianten. Nach 1,5 Sekunden werden keine neuen Varianten begonnen.

Die Heizleistung ergibt sich aus Durchfluss, Spreizung und Pfadanteil pro Quadratmeter. Ein unbekannter Zweig verhindert eine getrennte Durchflussannahme für das ganze Ventil. Für weitere betroffene Ventile bleibt dann die bisherige Heizwirkung als gekennzeichnete Ergänzung erhalten. Das dreiteilige Wärmenetz berechnet in Minutenschritten die zusätzliche Wirkung gegenüber denselben Randbedingungen ohne neuen Impuls. Bereits gespeicherte Wärme, Wetter und Lüftungsverluste verbleiben in der SHADOW-Grundkurve. Die Rangfolge vergleicht über 48 Stunden zuerst den höchsten trockenen Maximalüberschuss, dann die Dauer und Höhe der Mindestunterschreitung, den quadratischen Nominalfehler und zuletzt die Dauer. Die Vergleichsrechnung wertet Maxima konservativ auch in der Vorheizung. Das angezeigte Maximum nach dem Abschalten reicht höchstens sechs Stunden bis zum nächsten eigenen Impuls oder Horizontende. Es ist keine Garantie für einen vollständigen Scheitel.

### Gemeinsamer Vorlauffühler

Zusätzlich zu den Pflichtfeldern einer Bilanzzeile sind für denselben Zeitpunkt `supply_c` (Zähler in °C), `knx_vl_total_c` (primärer Kontaktfühler in °C) und `knx_vl_total_age_s` (Alter in Sekunden) möglich. Die Kennung `trial` bezeichnet einen zusammenhängenden Einzelversuch. Nur vor dem Mischer vergleichen. Je Versuch zählen mindestens drei unterschiedliche, höchstens 120 Sekunden alte Zustände nach mindestens zehn Minuten stabilem Einzelbetrieb mit positiver Leistung. Ab vier getrennten Versuchen wird der Median der laufweisen Differenzen aus den ersten zwei Dritteln an den restlichen Läufen geprüft. Die Anzeige dient ausschließlich der Diagnose. Ein Zuschlag wird weder in die Bilanz des gemischten Kreises noch in die Raumprognose übertragen.

### Laufender Speichervergleich und Lüftungstipps

Ein vollständiges passives Zonenprofil kann relative Feuchte innen und außen in Prozent ergänzen. Fehlende Messungen liefern keinen negativen Lernbeleg. Der Recorder liefert die Historie für das lokale Verhaltensmodell. Nach dem Aufbau aktualisiert ThermoTwin die Beispiele stündlich, nach Änderungen der Messidentitäten baut es den Bestand neu auf. Die Zeit einer wahrscheinlichen Öffnung ist eine unsichere Vorhersage. Der Median dient dem Hinweis, der wahrscheinlichste Zeitabschnitt dem thermischen Vergleich.

Im Installationsdialog lässt sich die späteste Lüftungsempfehlung in ppm ändern. Ausgangswert sind 1.500 ppm. Die Grenze betrifft die Hinweise. Das ältere CO₂-Vergleichsszenario bleibt unverändert. Die Empfehlung verwendet die lokale Dauer ähnlicher Öffnungen, typische Endwerte und beobachtete Abstände. Bei fehlender Evidenz gibt es keinen erfundenen Endzeitpunkt. Ein gemeinsam empfohlener Termin verlangt individuellen Bedarf und passende frühere Gruppen. Die Wärmeangabe ist eine grobe Schätzung aus beobachtetem Luftaustausch. Eine Reduktion der real benötigten Energie ist damit nicht nachgewiesen.

In der Prognosekarte erscheinen die Einzelheiten. Die Diagnosesensoren „ThermoTwin Lüftung“ liefern je Zone und für die Wohnung die Zustände `open`, `check`, `close`, `continue`, `plan`, `observe`, `unknown` oder `wait` in dieser Priorität. Die Wohnung führt gleichzeitig geltende Zonenlisten als Attribute. Keine Mitteilungen oder Schaltaufträge. Die Prüfung erfolgt bei Grenzwechseln, Kontaktänderungen und im Minutentakt, vorbehaltlich der Verfügbarkeit des Recorders.

Der physikalische SHADOW-Vergleich rekonstruiert aus bis zu zwölf Stunden Messverlauf die Boden- und Gebäudewärme relativ zur Raumluft. Eine Lücke beendet die belegte Vorgeschichte. Messbare Spreizungen ersetzen nur qualifizierte Intervalle. Die neue Temperaturbasis ersetzt im Einzelvergleich die bereits enthaltene Nachwärme. Der gemeinsame Heizplan und der Pilot erhalten keine Versuchswerte. Ein separates Rechenmodul ermöglicht den Vergleich gleicher Heizbefehle mit beobachteten oder prognostizierten Öffnungsfolgen. Es ist keine automatische Modellfreigabe. Bei Kontakttausch eine neue Messidentität verwenden. Kippstellung und vollständige Öffnung sind ohne Zusatzinformation nicht unterscheidbar.

### Thermische Lüftungsreaktion und getrennte Statistikprüfung

Der passive Lernlauf trennt die Wahrscheinlichkeit einer Öffnung von ihrer
Temperaturwirkung. Ein Binärkontakt belegt keine Flügelstellung. Als
Modellannahme sinkt das Gewicht einer vollständigen Öffnung mit der schon
verstrichenen Zeit. Der laufende Temperaturabfall und der Rückgang des
CO₂-Überschusses können diese Annahme korrigieren. Die Stärke lernt jede Zone
aus abgeschlossenen Ereignissen mit frischer Endmessung und mindestens 3 K
Temperaturunterschied zur Außenluft. Auch Nulländerungen bleiben erhalten.
Gleichzeitige Kontakte, wiederkehrende Zonenpaare und mehrere offene Flügel
sind Hinweise auf Luftaustausch. Eine Strömungsrichtung ist damit nicht belegt.

Genau eine aktive Wetterbindung kann die beobachtete Windgeschwindigkeit
beisteuern. Das Alter wird durch die Entität begrenzt, ersatzweise auf eine
Stunde. Fehlende Werte sind unbekannt. Die Auswahl zwischen Dauer, gemeinsamer
Öffnung und zusätzlichem Wind erfolgt auf späteren Tagen. Nochmals getrennte
Tage müssen den Vorteil gegenüber der Medianrate bestätigen. Die Streuungsprüfung
ist eine Auswahlheuristik. Nicht belegte Einflüsse bleiben neutral.

Für jedes Fenster und jede Öffnungsdauer gilt dieselbe Bilanz für das
Temperaturdefizit D gegenüber dem ungestörten Raum. In jedem der zwei
thermischen Anteile gilt `dD/dt = (Gv/C) · (ΔT − D) − (Gr/C) · D`.
Die Verhältnisse von Leitwert zu Kapazität sind in 1/min angegeben.
Gv beschreibt den Luftaustausch, Gr die Rückwärmung. Nach dem Schließen ist
Gv null. Die Anteile erhalten dieselbe Halbwertszeit, solange zwei getrennte
Zeitskalen nicht belegt sind. Für die beobachtete Abkühlung wird die Bilanz
nach Gv/C aufgelöst. Die Stärke des Luftaustauschs ist kein gemessener
Öffnungswinkel. Der zeitabhängige Startwert, die relative Restöffnung und
die Gewichtung der Messhinweise sind Modellannahmen. Die Rechnung hält die
geschätzten Randbedingungen bis zur nächsten Aktualisierung konstant.
Historische Temperaturverläufe liefern Parameter, keine Zieltemperaturen.
Die Bilanz beschreibt die zusätzliche Störung der bestehenden Basisprognose. Bei offenen Fenstern wirkt die Wärme aus dem Raum
bereits während des Luftaustauschs. Dieser Temperaturvergleich ersetzt keine
Messung des Luftvolumenstroms.

Der Raumphysikvergleich im Erstscan berechnet bei fehlenden Netzparametern
einen separaten Kandidaten aus zeitgleichen HA-Stundenmitteln kontinuierlicher
Signale. Fenster, Pumpe und Ventile benötigen weiterhin echte Zustandsverläufe.
Stundenmittel können Lücken innerhalb der Stunde verdecken. Die Ergebnisse
stehen deshalb unter `statistics_trial` und bleiben vom primären Parametersatz,
der Kalibrierhistorie und der Impulsplanung getrennt. Nur bestätigte Bindungen
werden gelesen. Ist ein früherer Außenfühler verfügbar, lohnt sich seine
Zuordnung als Ersatzquelle. Ohne genügend unabhängige Heiztage bleibt die
Identifikation unvollständig.

Für eine Angabe in Wh wird zusätzlich aus mindestens drei zeitlich gepaarten
Temperatur- und CO₂-Abfällen eine effektive Wärmekapazität geschätzt. Unter
der Annahme durchmischter Luft lässt sich aus dem Abfall des CO₂-Überschusses
der Luftwechsel abschätzen. Geteilt durch die integrierte relative
Lüftungsleitfähigkeit ergibt sich das Verhältnis zur Wärmekapazität der Luft.
Die offene Phase integriert den Wärmeverlust mit demselben Leitwert und
dem veränderlichen Lufttemperaturunterschied. Bei fehlender Skalierung
entfällt die Wh-Angabe dieser Kurve. Sie ist keine Zählerablesung.

## Zwei Temperaturfühler je Luftzone

Im Installationsdialog wird bei eindeutiger Zuordnung die Temperatur desselben Geräts wie der CO₂-Wert als Hauptfühler vorgeschlagen. Ein separater KNX-Temperaturfühler im selben Bereich kann als Ersatz dienen. Die Auswahl vor dem Speichern prüfen. Der ppm-Wert bleibt ein eigenes Signal. In bestehenden V2-Profilen lässt sich die Zuordnung im Prognoseprofil ergänzen.

```json
{
  "indoor": "sensor.room_air_temperature",
  "indoor_backup": "sensor.room_wall_temperature",
  "co2": "sensor.room_air_carbon_dioxide"
}
```

Der Ausschnitt gehört in eine Zone. Beide Temperaturen als getrennte Raumtemperatursignale in OBSERVE einbinden und ihre Fristen jeweils passend zum Sendeverhalten setzen. Ein Hauptfühler mit Ersatz gehört eindeutig zu einer Zone. Bestehende Einzelzuordnungen bleiben gültig. Bei Wechsel des Hauptfühlers auch Nachbarverweise und die Messidentität älterer Vergleichsprofile prüfen. Danach den Fit mit der neuen Zielgröße wiederholen. Bereits ausgegebene Prognosen behalten ihre ursprüngliche Messidentität.

Die passive Prognose bevorzugt die frische Hauptmessung. Aus den letzten 13 Stunden lernt sie einen gleitenden Versatz Haupt minus Ersatz. Mindestens drei unabhängige Paare mit höchstens zehn Minuten Zeitabstand und jeweils zehn Minuten ruhigem Verlauf bei nachweislich geschlossenen Fenstern sind nötig. Die Drift beider Kanäle und die mediane absolute Abweichung der Differenzen dürfen jeweils 0,25 K nicht überschreiten. Mehr als 2 K absoluter Median werden nicht übernommen. Diese Schwellen sind Modellannahmen. Ohne ausreichend belastbare Paare wird der frische Ersatzwert unkorrigiert angezeigt. Bei fehlenden Kontakten bleibt der automatische Abgleich aus.

Die Karte zeigt Quelle, Unsicherheit, Zahl der Paare, Versatz und verbleibende Differenz. Oberhalb von 0,75 K Restdifferenz wird auch der bevorzugte Wert als unsicher markiert. Ein Nullwert bei gleichzeitig mehr als 5 und höchstens 35 °C am anderen Fühler gilt während dieser Überlappung als widersprüchlich. Sobald der Hauptfühler wieder gültig ist, hat er Vorrang. Ersatz bleibt eine Schätzung, auch mit Abgleich. Bei Ausfall beider Quellen fehlt der aktuelle Raumwert.

Der Versatz wird aus dem Recorder neu gebildet. Bei langem Ausfall läuft seine Datengrundlage aus. Das folgende Messmodell prüft zusätzlich die relative Trägheit beider Fühler. Geschätzte Ersatzwerte ergänzen nur passive Modelleingaben. Sie schließen keine Lücken der gemessenen Kurve, bestätigen keine Zielstunden und dienen keiner Pilotfreigabe. Der Erstscan für Modellparameter bleibt auf echte Hauptmessungen bezogen.

### Reaktionszeiten der Raumfühler

Beide Kanäle beobachten dieselbe Lufttemperatur A. Die Montagefläche W folgt der Luft mit einer eigenen Zeitkonstante. Der Messwert S jedes Fühlers folgt einer Mischung aus Luft und Fläche. Der konstante Versatz wird getrennt ermittelt.

    τ_W · dW/dt = A − W
    τ_S · dS/dt = (1 − w) · A + w · W − S

Die Rechnung rekonstruiert aus dem Ersatzfühler mit impliziten Zeitschritten den Verlauf, den ein schneller Hauptfühler erwarten ließe. Die gemeinsame Lufttemperatur und alle Geräteparameter sind mit zwei Fühlern nicht eindeutig messbar. 2 Minuten und 5 % Wandanteil beim Hauptfühler sind Referenzannahmen. Für den Ersatz prüft ThermoTwin 5, 10 und 20 Minuten sowie 15, 35 und 55 % Wandanteil, für die Montagefläche 45 und 150 Minuten. Diese effektiven Größen sind keine Messung der Wandsubstanz.

Pro Berechnung werden aus bis zu 13 Stunden frischer Temperaturabschnitte im Fünfminutenraster unterschiedliche Messpaare ausgewählt. Mindestens zwölf Paare und 0,3 K Variation im früheren Teil sind nötig. Die letzten vier Stunden dienen nur zur Prüfung mit mindestens sechs Paaren. Der mittlere absolute Fehler muss gegenüber dem auf Trainingsdaten bestimmten statischen Versatz um mindestens 10 % und 0,02 K sinken. Auch der Median muss sinken. Der aktuelle Ruheversatz kann eine Korrektur zusätzlich sperren. Die interne Prüfung ist keine unabhängige Langzeitvalidierung.

Der dynamische Anteil von höchstens ±0,5 K ist ausschließlich als Vergleich in der Karte sichtbar. Ein getrennter Ausfalltest bestätigte keinen allgemeinen Prognosegewinn. Die reguläre Prognose und die SHADOW-Planung verwenden weiter den statisch abgeglichenen Ersatzwert, bei fehlendem Abgleich den rohen Ersatzwert. Historische Stundenmittel und echte Messungen ändern sich nicht. Bei fehlender Bewegung oder längerer Unterbrechung kann die Prüfung mangels Paaren aussetzen. Die Parameter werden bei der nächsten Auswertung aus der Recorder-Historie neu bestimmt.

## Historische Quellen getrennt behandeln

Ein vollständiges V2-Profil kann nach Prüfung der Messorte und Zeitgrenzen optionale `history_rules` enthalten. Dieses synthetische Beispiel verwendet zwei Kontakte derselben Luftzone. Alle Zeitangaben benötigen eine Zeitzone.

```json
{
  "history_rules": {
    "windows": {
      "binary_sensor.second": {
        "source": "binary_sensor.first",
        "until": "2025-11-01T18:00:00+01:00"
      }
    },
    "outdoor": {
      "entity_id": "sensor.retired_weather",
      "start": "2024-01-01T00:00:00Z",
      "until": "2025-06-01T00:00:00Z",
      "max_age_seconds": 5400
    },
    "hold_seconds": {"sensor.outdoor": 5400}
  }
}
```

- **Fenster**. Maßgeblich ist die Montage. Frühere Testmeldungen des Zielkontakts werden verworfen. Der Stundenscan übernimmt nur vollständig belegte Stunden vor der exklusiven Grenze. Die Ereignisanalyse der Lüftungen verwendet auch kürzere lückenlos belegte Abschnitte des anderen Kontakts bis zum Beginn der Montagestunde. Die Annahme zählt bei der gemeinsamen Öffnung einmal und belegt keinen zusätzlichen Fensterflügel. Ab der Grenze ist eine eigene neue Meldung nötig. Die Regel schließt spätere Lücken nicht. Verkettete Annahmen sind ausgeschlossen.
- **Ehemaliger Außenfühler**. Vor dem Eintragen die frühere Identität und den Zeitraum im Recorder überprüfen. Der Scan akzeptiert die Quelle nur im bestätigten Zeitraum und ohne aktuelle Registry-Zuordnung, HA-Zustand oder Verwendung als laufender Profileingang. Eine einzelne verwaiste lokale Außenfühler-Zuordnung darf erhalten bleiben. Abweichende Signalarten und mehrdeutige Zuordnungen sperren die Archivquelle. Die Recorder-Filter gelten weiter. Die regulären Außenquellen haben Vorrang. Der historische Sensor benötigt keine laufende Signalbindung. Sein maximales Messalter beträgt höchstens 86400 Sekunden.
- **Messalter im Rückblick**. Für Raum- und Außentemperaturen kann eine längere historische Frist bis 7200 Sekunden angegeben werden. Ungültige Meldungen und Recorder-Unterbrechungen beenden den Wert. Verlängerte Raumwerte dürfen die Vorgeschichte beschreiben und werden als Messziele ausgeschlossen. Die Live-Fristen bleiben unverändert.

Ein neuer Scan mit solchen Regeln weist die Nutzung der Ersatzquellen aus. Im Hauptscan bleiben vollständige Statistikstunden vor dem verfügbaren Rohverlauf als Ein- und Zielwerte zulässig. Ein getrennter Vergleich verwendet Recorder-Stundenmittel und dieselben beobachteten Schaltverläufe. Bei fehlender Außenstatistik der Archivquelle ist auch deren zeitgewichtetes Rohmittel als Eingang zulässig. Die Vergleichsmodelle bleiben rein diagnostisch. Nur Fehler auf denselben Zielstunden innerhalb einer Auswertung sind unmittelbar vergleichbar. Die geschätzte Auskühlzeit aus zusammenhängenden unbeheizten Stunden bei geschlossenen Fenstern ist ein Teilbefund. Sie belegt keine Heizwirkung. Profile mit historischen Annahmen liefern keine Pilotfreigabe.
