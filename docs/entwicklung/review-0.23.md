# ThermoTwin 0.23 · Modellgrenzen und Review

## Raumphysik

Die passive Auswertung liest höchstens 366 Tage abgeschlossener UTC-Stunden in Wochenblöcken ab der ersten verfügbaren Pumpenmeldung und hält den letzten Vergleich im Arbeitsspeicher. Eine neue Sitzung berechnet ihn aus dem Recorder. Bei einem Fehler bleibt das bisherige Profil in Kraft. Leere Historie wird nach einem Tag, ein Lesefehler nach sechs Stunden erneut geprüft. Bei Profil- oder Quellenwechsel dürfen alte Ergebnisse nicht als neue Schätzung erscheinen.

Aus der Differenz zur Außenluft, dem zeitverzögerten Wärmeeintrag pro Fläche und einem konstanten Hintergrundanteil entsteht eine effektive Raumbilanz. Die normierte exponentielle Gewichtung umfasst die laufende und zwölf zurückliegende Stunden. Öffnungsübergänge sind vom Training ausgeschlossen. Sind mehrere Verzögerungen ähnlich gut, kennzeichnet die Oberfläche die Annahme. Der Wärmegewinn und der Verlust müssen auch ohne Regularisierung positiv belegt sein. Eine effektive Kapazität beschreibt die gesamte beobachtete Reaktion. Sie identifiziert weder Estrichdicke noch Dämmung einzelner Wände. Ohne gemessenen Durchfluss und belastbare Spreizung hängt der Maßstab von den hydraulischen Vorgaben ab. Eine aktive gemeinsame Ventilgruppe mit unbekanntem Teilstrom bleibt unbestimmt.

Die chronologische Trennung nach verfügbaren Tagen reserviert zunächst 60 % für Anpassung, 20 % für Auswahl und 20 % für Prüfung. Für die Identifikation der Verzögerung sind die tatsächlich beobachteten Anregungen innerhalb der Kalibrierung bekannt. Der anschließende Prognosetest hält die Außentemperatur und die mittlere Wärmeleistung der vergangenen zwölf Stunden konstant und bewertet die späteren Stundenmittel. Die ursprüngliche Trainingsperiode importierter Profile kann unbekannt sein. Auch ein rechnerisch besserer Kandidat bleibt in dieser Fassung ein Vergleich. Bereits vorhandene Verfahren zur Prüfung und Rücknahme von Prognosekoeffizienten bleiben eigenständig.

## Unabhängige Prüfung

347 Dateien im Ausgangsinventar. Syntaxanalyse von 261 Python-Dateien. Fachliche Stichproben zu Betrieb, Freigaben, Datenspeicherung, WebSocket, Oberfläche, Modell, Rechendienst, Tests und CI. Kein P0 nachgewiesen. Die statische Prüfung kann keinen realen Anlagentest ersetzen.

| Nr. | Priorität | Befund und Maßnahme |
|---|---|---|
| 1 | P1 | observe_live · Wiederholte Statusmeldungen verwarfen die Planung. Zustandswechsel und reine Meldungen getrennt. |
| 2 | P1 | diagnostics, observe_live, room-forecast-card · Falsche passive Anzeige im Pilotbetrieb. Modus vom Server übernommen. |
| 3 | P1 | project_maintenance · Aufbewahrungsprüfung fehlte im Live-Betrieb. Eigene Wartung nach realer Zeit mit Wiederholung bei Fehlern. |
| 4 | P1 | room-forecast-card, panel · Stille Programmverluste beim Profilwechsel. Bestätigung und Vergleich mit dem ursprünglichen Profil ergänzt. |
| 5 | P2 | observe_live · Bei Schreibfehlern Rückstau begrenzen und Fehlversuche zeitlich staffeln. Datenlücken sichtbar halten. |
| 6 | P2 | panel · Administratorrolle nach asynchronen Pilot- und Beobachtungsabfragen erneut prüfen. |
| 7 | P2 | sensor · Abgelaufene MPC-Daten unmittelbar beim Kontaktwechsel und unabhängig vom nächsten erfolgreichen Lauf sperren. |
| 8 | P2 | pilot_live · Abgelaufene Testfreigaben schon in der Bedienung sperren. Der Server lehnt die Aktivierung bereits ab. |
| 9 | P2 | compute/protocol · Doppelte JSON-Schlüssel und Zahlenüberlauf beim Lesen zurückweisen. |
| 10 | P2 | compute/client, pilot_live, observe_live · Große Antworten außerhalb der Ereignisschleife dekodieren. Sperrzeiten bei Vorschauen messen und verkürzen. |
| 11 | P2 | observe_meter · Zähleralternativen gebündelt abfragen und lange Listen seitenweise laden. |
| 12 | P2 | CI · Im isolierten Rechendienst neben der Erreichbarkeit auch einen synthetischen Modellauftrag prüfen. |
| 13 | P3 | README · Core-Prüfstand und Versionshinweise aktualisiert. Der Rechendienst hat eine separate Version. |

Der synthetische MPC-Einzellauf mit konstant 19 °C, Zielband 19/20/21 °C und je einer unabhängigen Gruppe benötigte bei 1, 4 und 16 Zonen 0,637, 3,619 und 5,002 CPU-Sekunden. Bei 16 Zonen griff das Suchbudget. Für Aussagen über Dauerlast sind Wiederholungen mit realistischen Ereignisraten nötig.


Die Nachprüfung entdeckte, dass der erste Prognosevergleich künftige Heizbefehle kannte (P1). Die Korrektur trennt Kalibrierung und Prognose. Veränderte spätere Befehle dürfen nur die Gruppierung beeinflussen. Der zuvor unbeschränkte Speicherbedarf bei langem Statistikvorlauf (P2) ist über den Pumpenbeginn und das Jahresfenster begrenzt. Messwert- und Quelltabellen werden nach jedem Block verworfen.
Die Anzeige kennzeichnet die effektiven Größen als hydraulische Schätzungen (P3).
