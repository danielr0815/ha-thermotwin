# Zonenprogramme in SHADOW

Im ThermoTwin-Panel als Administrator **Zonenprogramme** öffnen. Jede Luftzone eines Prognoseprofils der Version 2 kann einen eigenen Wochenplan vorbereiten. Eine Heizplanung braucht zusätzlich die identifizierte SHADOW-Heizwirkung. Mehrere Heizkreise derselben Luftzone teilen die Komfortvorgabe. Die Bedienung funktioniert ohne offene Prognosekarte. OBSERVE bleibt passiv. Die Schalter verändern ausschließlich die Planvorgaben in ThermoTwin.

## Wochenplan einrichten

1. Zone und Wochentag auswählen. Die Zeitleiste zeigt, welcher Wert vom Vortag weitergilt. Mit **+** einen Schaltpunkt hinzufügen. Vorhandene Punkte lassen sich über die Uhrzeit, die Tastatur oder durch Ziehen auf der Zeitleiste ändern.
2. Unter **Wiederholen am** die gewünschten Tage auswählen. Ein Punkt mit mehreren Tagen wird für alle markierten Tage gleichzeitig bearbeitet. Der letzte gültige Punkt gilt bis zum nächsten, auch über Mitternacht und die Wochengrenze.
3. Nominalwert in °C eingeben. Die anfänglichen Abstände sind 1 K nach unten und 2 K nach oben. Änderungen der Vorgaben betreffen nur neue Punkte. Die Eingabe von Minimum oder Maximum ändert den jeweiligen Abstand des Punkts. Aus 19 / 20 / 21,5 °C werden beim Anheben auf 21 °C automatisch 20 / 21 / 22,5 °C.
4. Eine Toleranzzeit in Minuten verschiebt die Fälligkeit des Nominalwerts. Minimum und Maximum gelten ab dem Termin. Werte von 5 bis 35 °C sind Eingabegrenzen des Szenarios und keine technischen Schutzgrenzen. **Speichern** übernimmt den Entwurf aller bearbeiteten Zonen.

Ein bisheriger SHADOW-Tagesplan wird zunächst für alle sieben Tage angeboten. Eine Zone mit hinterlegtem Tagesplan muss mindestens einen Punkt behalten. Ohne bisherige Zeiten beginnt der Editor leer. Ein erster Punkt ist vor einem Programmstart erforderlich. Ohne gespeicherte Änderungen bleibt die ursprüngliche Berechnung erhalten. Alle Zonen im Editor verwenden eine gemeinsame Profilzeitzone, ersatzweise die Zeitzone von Home Assistant. Bei unterschiedlichen Profilzeitzonen bleiben die bisherigen Prognosen verfügbar und der Editor zeigt keine Zonen.

**Zeitauflösung** Wochenpunkte, Ausnahmen und Toleranzfristen bilden minutengenaue Ziele. Das Ende eines Intervalls gehört zum nächsten Intervall. In der Karte unter **Zeitgenaue Ziele** stehen Band, Quelle, Fälligkeit und verbleibende Abweichungen. Die Temperatur wird vom aktuellen Wert zu den folgenden Stundenmitten interpoliert. Die Wirkung eines Heizimpulses zählt nur bis zum betrachteten Zeitpunkt. Ein kurzfristiges niedrigeres Maximum kann auch einen früheren Impuls begrenzen. Die geplanten Heizblöcke bleiben Viertelstunden. Ein kurzfristiger Wunsch kann daher unerreichbar sein. Die 24 Stundenzeilen zeigen weiterhin den stündlichen Vergleich.

## Ein Programm mit einem binären Signal bedienen

Unter **Programme** einen Namen wie *Party* anlegen. Entweder drei feste Temperaturen wählen oder das beim Start gültige Wochenband um eine Differenz in K verschieben. Eine relative Änderung folgt während der Laufzeit keinen späteren Wochenpunkten. Dauer in verstrichenen Minuten oder die nächste feste lokale Enduhrzeit einstellen und speichern. Die angezeigte Schalter-ID ist die tatsächliche, auch nach Umbenennung in Home Assistant.

| Aktion | Anzeige und Wirkung |
|---|---|
| Eigener HA-Schalter auf EIN oder Programm im Panel starten | Beginn und absolutes Ende werden privat gespeichert. Der Schalter zeigt EIN. |
| Erneutes EIN desselben Programms | Das ursprüngliche Ende bleibt bestehen. Für einen Neustart erst ausschalten. |
| AUS oder Beenden | Sofort zurück zum aktuell gültigen Wochenpunkt. |
| Anderes Programm oder befristete Änderung in derselben Zone | Der bisherige Schalter geht auf AUS. Die neue Vorgabe ersetzt die alte. Kein Wiederaufleben beim Ablauf. |
| Ende erreicht | Der Schalter geht auch ohne geöffnetes Panel auf AUS. Ein späteres AUS dieses Schalters berührt ein anderes laufendes Programm nicht. |
| Vorlage ändern oder löschen | Änderungen gelten ab dem nächsten Start. Das Löschen der laufenden Vorlage beendet sie und entfernt ihren Schalter. |
| HA neu starten | Nur ein noch nicht abgelaufener Lauf wird bis zum ursprünglichen Ende fortgesetzt. |

Für Automationen die angezeigte Schalterentität mit den HA-Aktionen `switch.turn_on` und `switch.turn_off` verwenden. Der Schalter selbst ist das rücksetzbare Signal. Bei einem externen Kontakt dessen **Zustandswechsel** über eine HA-Automation an diesen Schalter weitergeben. Ein weiterhin geschlossener Kontakt darf das Programm bei Ablauf nicht zyklisch erneut einschalten. Ein fremder Sensor oder ein physischer Schalter wird von ThermoTwin nie zurückgesetzt. Wer die Schalterentität bedienen darf, kann genau dieses Programm starten und beenden. Das Ändern der Vorlagen im Panel erfordert Administratorrechte.

Unter **Manuell** ein Band und einen Endzeitpunkt wählen. Während dieser Zeit zeigt kein Vorlagenschalter EIN. Bei einer festen Programm-Enduhrzeit zählt das nächste mögliche Vorkommen, einschließlich der zweiten gleichnamigen Uhrzeit im Herbst. Bei der Zeitumstellung im Frühjahr gilt die erste gültige Zeit nach der Lücke. Die manuelle Termineingabe lehnt mehrdeutige oder fehlende Ortszeiten ab.

## Betrieb und Daten

Wochenpunkte, Vorlagen und Laufzustand liegen lokal in der Tabelle `room_comfort` der privaten OBSERVE-Datenbank. Sie sind im privaten Projektbackup enthalten. Der Export des reinen Prognoseprofils enthält diese Daten nicht. Alte Backups ohne Tabelle beginnen mit dem bisherigen Profil. Beim Profilwechsel bleiben persönliche Punkte für dieselbe Zonen-ID erhalten. Das Entfernen der Zone entfernt ihre Programme. Vor Umstrukturierungen daher das Projekt sichern und Zonen-IDs nie für andere Räume wiederverwenden.

Die administrative WebSocket-Schnittstelle `thermotwin/comfort` kennt `get`, `save`, `start`, `stop` und `override`. Änderungen verwenden die zuletzt gelesene Revision. Bei einem Konflikt den Entwurf mit dem neu geladenen Stand abgleichen. Der WebSocket akzeptiert keine freie Entitäts- oder Dienstadresse. Das Stundenjournal und bereits ausgegebene Prognosen bleiben unverändert.

[Prognose und Planung](observe-prognose.md) · [Konzept für eine neue Anlage und den betreuten Pilotbetrieb](anlagenmodell.md)
