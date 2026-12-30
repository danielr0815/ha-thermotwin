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
