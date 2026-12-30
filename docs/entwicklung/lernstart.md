# Mit wenigen Signalen anfangen

**Bei der Installation bleibt OBSERVE passiv.** Für eine erste Schätzung genügen ein Temperaturfühler je Luftzone und die aufgezeichneten Anforderungen von Pumpe und Ventilen. Ein offener Wohnraum mit mehreren Kreisen kann eine Luftzone bilden. ThermoTwin lernt einen Temperaturverlauf. Aus den Befehlen allein kann es weder den Durchfluss noch die Ventilstellung oder eine Energiemenge messen.

## Schnellstart in Home Assistant

1. Im ThermoTwin-Panel als Administrator **Anlage einrichten → Schnellstart** öffnen. Das ist bei einer neuen Einrichtung ohne aktives Prognoseprofil möglich. Ein vorhandenes Vollmodell bleibt beim Update erhalten.
2. Die gemeinsame Pumpe, den Raumfühler und alle zugehörigen Ventile jeder Zone zuordnen. Denselben Fühler nur einmal verwenden. Die HA-Vorschläge prüfen. Unbekannte Maße leer lassen. Wenn vorhanden, Fenster und Außensensor zuordnen. Gemischter Vorlauf, Rücklauf, CO₂, Geometrie und Durchfluss können schon für das spätere Vollmodell hinterlegt werden.
3. Das maximale Messalter je Temperaturfühler in Sekunden festlegen. Ohne eigene Frist verwendet die Auswertung den bekannten Meldetakt oder die automatische Grenze. Sicherstellen, dass der HA-Recorder die ausgewählten Entitäten aufzeichnet. Danach die Zuordnung bestätigen.
4. Unter **Anlage einrichten** die geschätzte Heizwirkung, den Trend während Heizpausen, die Zahl auswertbarer Versuche und die Unsicherheit prüfen. Solange kein aktueller Raumwert verfügbar ist, fehlt auch die aktuelle Prognose. Für einen Bedarf ein eigenes [Zonenprogramm](zonenprogramme.md) anlegen. Es gibt keine vorausgewählte Wunschtemperatur.
5. Sind Außenwert, Fenster, Geometrie und mehr Historie verfügbar, **Zum Vollmodell erweitern** öffnen. Die Zuordnung von Raumfühlern, Ventilen und Pumpe bleibt erhalten. Der [vollständige Erstscan](erstscan.md) prüft die verfügbaren Daten getrennt nach Training und Prüftagen. Bis zur bewussten Übernahme aller bisherigen Zonen bleibt das Startmodell aktiv. Fehlende Nachweise lassen sich später erneut prüfen. **Verwerfen** verwirft den Scan. **Vorheriges Modell** führt nach der Übernahme zurück. Die Wochenpunkte bleiben erhalten.

## Aus einer Stunde lernen

Für eine auswertbare Reihe braucht ThermoTwin mindestens zwei vollständige ruhige Stunden vor dem ersten Versuch, einen isolierten Impuls und drei vollständige Stunden Nachbeobachtung. Nach einer vorangegangenen Erwärmung braucht der Schätzer zunächst fünf ruhige Stunden. Ein schon aufgezeichneter geeigneter Verlauf genügt. Die aktive Erzeugung eines Impulses ist eine eigene Entscheidung nach der örtlichen Prüfung.

- Nur die Ventile **einer** Luftzone sollen zusammen mit der Pumpe angefordert sein. Zeitgleiche Anforderungen zählen über die gemeinsame Dauer. Zwei angrenzende Teilstunden können einen Versuch bilden. 30 bis 90 wirksame Minuten sind der Auswertebereich, kein Betriebsgrenzwert. Für einen Stundenversuch müssen 3 600 Sekunden am Standort zulässig sein.
- Bei zu kurzem Vorlauf oder noch unvollständiger Nachbeobachtung zeigt die Oberfläche gegebenenfalls einen ersten Trend. Er erhält wenig Gewicht. Gleichzeitige fremde Anforderungen, fehlende Befehle, bekannte Lüftung oder auffällige Sprünge entwerten den Vergleich. Ohne Kontaktsensor kann unbemerkte Lüftung den Schätzwert verfälschen.
- Die Startannahmen sind 0,6 K/h Heizwirkung, −0,05 K/h Temperaturtrend und Halbwertszeiten von vier Stunden im Boden und zwölf Stunden im Raum. Der Faktor für die Heizwirkung beschreibt die Stärke der verzögerten Modellantwort. Bei einer Stunde Heizen steigt die Lufttemperatur daher nicht sofort um diesen Wert. Kalte und warme Phasen liefern schrittweise eigene Schätzungen. Ein oder zwei vollständige Versuche werden mit der Startannahme gewichtet. Ab drei hinreichend übereinstimmenden Versuchen zählt der Median. Die Einstufung der Unsicherheit ist qualitativ.
- Das Startmodell verwendet die jüngsten bis zu 90 Tage in Blöcken von höchstens 72 Stunden. Bei jeder vollen UTC-Stunde werden der letzte Abschnitt und neue Daten aus dem Recorder gelesen. Nach Neustart wird der flüchtige Ausschnitt neu aufgebaut. Alte Versuche können mit der Recorder-Aufbewahrung aus der Schätzung fallen. Der Vollscan hat diese 90-Tage-Begrenzung nicht.
- Die Vorschau zeigt Temperaturen am jeweiligen Zeitpunkt ohne zusätzliche Heizung. Das Prognosejournal prüft für 1, 3, 6, 12 und 24 Stunden den Mittelwert der jeweiligen Zielstunde gegen den späteren Messmittelwert. Die archivierte Prognose behält ihre ursprüngliche Modellkennung.
- Die passive Bedarfsvorschau vergleicht 15, 30 und 60 Minuten mit dem Bedarf in drei Stunden. Sie berücksichtigt das aktuelle Komfortband, Fälligkeit, spätere Obergrenzen und die geschätzte Bodennachwärme über 24 Stunden. Sie ist eine erste Größenordnung für einen einzelnen Raum. Die gemeinsame SHADOW-Optimierung mit mehreren Kreisen gehört zum Vollmodell.

## Betreuter PILOT mit echten Ausgängen

**Ein Update, eine Prognose, eine Trockenprobe und ein Wochenprogramm erteilen keine Schaltfreigabe.** PILOT ist für beaufsichtigte Einzelimpulse an einer wassergeführten Fußbodenheizung mit einer Pumpengruppe ausgelegt. Eine reale Anlage muss auch bei abgestürztem Home Assistant, unterbrochener Kommunikation und fehlerhaften Ausgangszuständen unabhängig abschalten können. Die Software kann diese Eigenschaft weder herstellen noch aus HA-Entitäten nachweisen. Die vollständige [Standortprüfung](standortpilot.md#nachweise-am-standort) bleibt vor Ort erforderlich.

Vor dem ersten Impuls muss eine fachkundige Person die komplette Pumpengruppe prüfen und die Ergebnisse vor Ort dokumentieren. Dazu gehören die unabhängige Abschaltung, ein örtlich bedienbarer Freigabekontakt, Pumpenverriegelung, Vorlauf- und Bodenschutz, sichere Hydraulik bei jeder zugelassenen Einzelzone, eindeutige Ausgänge, Rückmeldungen, Laufzeiten, die abgeschaltete Altregelung und das Verhalten bei Strom- und Kommunikationsausfall. Keine Freigabe bei ungeklärtem Durchflussweg, konkurrierendem Schreiber oder fehlendem unabhängigen Schutz. Ein Software-Stopp ist kein Ersatz für die örtliche Abschaltung.

### Private Inbetriebnahmedatei

Als Administrator **Anlage einrichten → PILOT-Vorlage anzeigen → Vorlage herunterladen** auswählen. Die Datei enthält private Zuordnungen. Nur im HA-Konfigurationsordner als `thermotwin_pilot.json` speichern, außerhalb des Integrationspakets. Die Vorlage ist absichtlich unvollständig. Sie enthält keine Freigaben. Die JSON-Werte dürfen keine Kommentare, Platzhalter oder doppelten Schlüssel enthalten.

| Feld | Vor Ort zu prüfen und einzutragen |
| --- | --- |
| `entry_id`, `assignment`, `mode`, `windows` | Unverändert aus der aktuellen Vorlage übernehmen. Bei geänderten Bindungen neue Vorlage erstellen. |
| `site_id`, `valid_until` | Eindeutige Anlagenkennung und Ablauf als ISO-8601-Zeitpunkt mit Zeitzonenversatz. Die vollständige Sitzung muss vorher enden können. |
| `pump`, `zones` | Zuordnung der gesamten Pumpengruppe beibehalten. Nur direkt zugeordnete HA-Ausgänge `switch` oder `number` mit 0 bis 100 % verwenden. Im Pilot werden ausschließlich AUS/EIN beziehungsweise 0/100 % angefordert. Keine Gruppen oder Software-Helfer. |
| `feedback` | Je Ausgang optional ein eigener Binärsensor oder Prozentsensor. Ohne diesen braucht der Ausgang selbst einen aktuellen, bestätigten Zustand. Auch dann bleibt die mechanische Stellung unbelegt. |
| `rooms`, `protection` | Geprüfte offene Grenzintervalle mit `entity_id`, `minimum_c` und `maximum_c` je Raum und für zusätzliche Schutzfühler. Messwerte in °C. Bereits die Gleichheit mit einer Grenze sperrt. |
| `approved_zones` | Liste der einzeln vor Ort freigegebenen Zonenschlüssel aus `zones`. Die übrigen Ausgänge derselben Pumpe müssen ebenfalls eindeutig und ausgeschaltet sein. |
| `enable` | Separater physischer Freigabekontakt als `binary_sensor`. Konfigurierte Fenster müssen ebenfalls direkte Binärkontakte sein. Keine virtuelle Freigabe aus einer Automation. |
| `checked` | Jeden einzelnen Prüfpunkt erst nach dokumentiertem positivem Ergebnis auf `true` setzen. Der lokale Nachweis muss außerhalb von HA verfügbar bleiben. |
| `opening_s`, `stop_s`, `minimum_pause_s` | Geprüfte Öffnungszeit, hydraulische Wartezeit nach bestätigtem Pumpenstopp und Mindestpause, jeweils ganze Sekunden von 1 bis 900. Schließzeit und erforderliche Pumpenpause bei der Wahl der Mindestpause berücksichtigen. |
| `minimum_run_s`, `test_s`, `max_run_s` | Ganze Sekunden mit 0 < Mindestlauf ≤ Testdauer ≤ Höchstlauf ≤ 3 600. Störungen und Stopp haben Vorrang. |
| `session_s`, `max_age_s` | Sitzungsdauer höchstens 7 200 s und größer als Öffnungszeit plus Höchstlauf plus hydraulische Wartezeit. Für die Aktualität der beteiligten Pilotsignale gilt eine eigene Frist von 1 bis 300 s. Ein nur bei Zustandswechsel sendendes Gerät kann diese Anforderung verfehlen. Die Frist der passiven Datenanalyse hebt keine Schutzfrist auf. |

Die Zahlenbereiche begrenzen die Softwareeingaben. Sie sind keine empfohlenen Anlagenwerte. Falls die Anlage andere Grenzen oder andere Aktortypen erfordert, in OBSERVE bleiben.

### Einen Impuls beaufsichtigen und beenden

1. Offene Modellvergleiche abschließen oder verwerfen. Unter **Einstellungen → Geräte & Dienste → ThermoTwin → Neu konfigurieren** die geprüfte Umstellung ausdrücklich bestätigen. Datei, Entitäten und Identitäten werden gebunden. Ohne passende Datei bleibt die Umstellung gesperrt. Die Umstellung allein startet keine Heizung.
2. **PILOT · Reale Ausgänge** kontrollieren. Freigabekontakt zunächst AUS, alle Ausgänge bestätigt AUS, gültige Messungen und abgelaufene Mindestpause abwarten. Die Bedienperson bleibt für die gesamte Prüfung vor Ort.
3. Eine zugelassene Zone auswählen. **Testimpuls** verwendet die örtlich festgelegte Dauer und benötigt kein Komfortziel. **Planimpuls** übernimmt nur die serverseitig ermittelte Dauer. Der Schnellstart benötigt dafür mindestens eine vollständig beobachtete plausible positive Antwort. Das Vollmodell benötigt eine reguläre Zone und getrennte, zur aktuellen Zuordnung passende Temperatur- und Heizwirkungsnachweise. Ein frischer Verlauf einschließlich Nachwärme ist erforderlich. Ein weiterer Planimpuls bleibt gesperrt, solange der Recorder den letzten Pumpenlauf noch nicht in abgeschlossenen Stunden erfasst hat.
4. Zone und Dauer bestätigen. Erst jetzt den Freigabekontakt vor Ort von AUS auf EIN wechseln. Ohne diese neue Flanke verfällt die Vormerkung. Die Ventile werden zuerst angefordert. Erst nach gültiger Rückmeldung und Öffnungszeit darf die Pumpe starten. Das HA-Signal belegt die Anforderung. Die Anlage muss den Durchflussweg unabhängig sicherstellen.
5. Während des Versuchs die Anlage überwachen. Zum Abbruch die Freigabe entziehen oder im Panel **Impuls abbrechen** wählen. Die Schaltfläche fordert den Stopp ohne weitere Rückfrage an. Bei unbestätigtem Zustand sofort den unabhängigen Abschaltweg vor Ort verwenden. ThermoTwin fordert zuerst Pumpen-AUS an und wartet auf die Bestätigung sowie den hydraulischen Stillstand, bevor es die Ventile schließt. Bei unsicherem Pumpenstopp bleibt der Durchflussweg offen. Fristtimer und Sekundentakt in HA bieten keine Echtzeitgarantie.
6. Den Stillstand vor Ort prüfen und dokumentieren. Es gibt keinen automatischen Wiederanlauf. Nach unterbrochener Übergabe kann ein lokaler Wiederanlaufvermerk ausschließlich Ausschaltversuche an identischen Ausgängen veranlassen. Bei einem ungeklärten Vermerk den physischen Zustand prüfen und den Vermerk erhalten. Für Änderungen an Zuordnung oder Schutzparametern über **Neu konfigurieren** zu OBSERVE zurückwechseln. Eine Änderung der JSON-Datei im laufenden Betrieb ist kein Stoppsignal.

Eine Freigabe für unbeaufsichtigten Dauerbetrieb ist mit dieser Version nicht verbunden. Den mindestens 14-tägigen [Standortnachweis](standortpilot.md) und die Übergabe an die verantwortliche Person separat dokumentieren.

### Manuelle Ventilsteuerung

Eine erkannte externe Änderung des Stellwerts eines zugeordneten Ventils setzt seine Zone auf **Manuellbetrieb**. Der Hinweis bleibt im PILOT-Panel sichtbar. Die Zone bleibt auch nach einem Neuladen für neue Impulse gesperrt. Mit **Auf Automatik stellen** hebt ein Administrator die Sperre im Leerlauf auf. Der Knopf startet keinen Heizimpuls. Ein nicht verfügbarer Wert und die Rückkehr aus diesem Zustand gelten für sich allein als Signalunterbrechung.

ThermoTwin schaltet den direkten Pumpenausgang mit EIN/AUS beziehungsweise 100/0 Prozent. Eine externe Änderung im Leerlauf löst keinen sofortigen Schreibbefehl und keinen Wechsel in den Manuellbetrieb aus. Vor einem neuen freigegebenen Impuls müssen die Pumpe und die übrigen Ausgänge wieder die geprüften Vorbedingungen erfüllen. Bei laufenden Impulsen haben die Schutzabschaltung und der gesicherte Durchflussweg Vorrang.
