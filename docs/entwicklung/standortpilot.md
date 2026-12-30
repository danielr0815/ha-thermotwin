# Standortpilot und Übernahmenachweis

Der Standortpilot beginnt nach gesonderter Software- und Hardwarefreigabe. Für die spätere prädiktive Regelung ist ein eigener zeitlich unabhängiger Modellnachweis erforderlich. Der Pilot umfasst mindestens 14 Tage. Zur Pilotzone gehören auch die thermisch verbundenen Räume und die Räume, durch die ihre Heizkreise verlaufen. Die Auswahl wird im privaten Standortprotokoll begründet. Für alle übrigen Räume an derselben Pumpe werden Bedienung, zulässige Zustände und Grenzwerte vorab festgehalten.

Für einzelne reale Inbetriebnahmeversuche gibt es den [betreuten PILOT mit direkten HA-Ausgängen](lernstart.md#betreuter-pilot-mit-echten-ausgängen). Installieren oder Aktualisieren schaltet ihn nicht ein. Der folgende virtuelle Nachweis und der 14-tägige Nachweis an der Anlage sind getrennt zu führen.

## Erste Planstunde im Panel

Unter **Anlage einrichten → Trockenprobe** die gewünschten Zonen auswählen. Für diese Probe Mindest- und Höchstdurchfluss in l/h, zulässige Zahl paralleler Ventilgruppen, Öffnung, Schließen, Mindestlauf, Mindestpause, Watchdog-Frist und hydraulischen Nachlauf in Sekunden eingeben. Die Eingabebereiche von 1 bis 32 Gruppen und 1 bis 3 600 Sekunden sind technische Grenzen der Simulation. Ein Wert braucht eine anlagenspezifische Grundlage. Das Formular setzt keine Werte für das Gebäude voraus.

**Virtuell prüfen** berechnet den aktuellen gemeinsamen Plan auf dem Server. Aus dem Browser werden weder ein Plan noch Freigaben übernommen. Ab der nächsten Viertelstundengrenze werden vier volle Viertelstunden geprüft. Die strengste eingerichtete Planungsstufe muss verfügbar sein. Fehlende Kreise, fremde Anforderungen und unplausible Übergänge bleiben sichtbar. Die Simulation unterscheidet den elektrischen Ausschaltzeitpunkt, hydraulischen Stillstand und das Schließen der Ventile. Manueller Abbruch und Watchdog-Ausfall sind separate Gegenproben. Änderungen an dieser Eingabe sind temporär.

Die Probe ist ein Vorbereitungsschritt für die folgenden Nachweise. Sie spricht keine HA-Aktoren an. Auch ein plausibler Lauf lässt die physische Übernahme gesperrt.

## Synthetischer Probelauf

```bash
.venv/bin/python -m scripts.pilot_report --output pilot-simulation.json
```

Der Probelauf verwendet die deterministische Uhr des Simulators. Die virtuelle Qualifikation prüft die konfigurierte Pumpe und beide Ventilgruppen. Ein eigener Startversuch mit aktiver Altsteuerung wird abgewiesen. Beim Wegfall des Controllers wird der virtuelle Watchdog bei laufender Pumpe und dokumentierter Frist geprüft. Die getrennte Interlock-Probe protokolliert Eingang, Abschaltauftrag, elektrischen Aus-Nachweis und den Zustand nach Neustart.

Im 30-minütigen Lauf fehlt zeitweise die simulierte Messung im Hauptraum. Der Bericht weist deren Abdeckung und die Gradstunden außerhalb des Komfortbands aus. Der Nachweis bezieht sich auf virtuelle Sensoren, den virtuellen Adapter und das Testprofil. Die Felder `scope`, `minimum_14_days` und `site_takeover_authorized` kennzeichnen diesen Geltungsbereich.

## Nachweise am Standort

| Prüfpunkt | Vor Ort zu protokollieren |
| --- | --- |
| Freigaben | Softwarestand und Konfigurationshash, identifizierte Anlage, geprüfte physische Grenzwerte und Hardwarefreigabe. Den Modellnachweis für prädiktiven Betrieb separat referenzieren. |
| Altsteuerung | Deaktivierung und Ausschluss weiterer Schreiber für die gesamte Pumpengruppe mit Zeitpunkt, Verantwortlichen und überprüfbarem Protokoll dokumentieren. |
| Bindungen | Die vollständige Liste der erwarteten Endpunkte gegen die Anlage abgleichen. Je Pumpen- und Ventilausgang tatsächlichen Kanal, zugehörige Kreise/Räume, Polarität, Rückmeldung und Prüfergebnis festhalten. |
| Ausfallprüfung | Im beaufsichtigten Test die laufende Pumpe erfassen. Beginn des Controller-Ausfalls, elektrisches Aus, hydraulischen Stillstand, geprüfte Frist und den bis zum Stillstand erforderlichen Durchflussweg belegen. |
| Einweisung | Bewohner richten Wochenprogramm und befristete Ausnahme ein, erkennen Fehlermeldungen, üben Abbruch und kennen die verantwortliche Person für Störungen. Die Durchführung schriftlich festhalten. |
| Auswertung | Komfortdaten, Nachwärme, Anlagenlimitverletzungen und Störungen mit Zeitpunkt, Ursache, Datenlücke und Reaktion erfassen. Für die Pilotabnahme werden null softwareverursachte Anlagenlimitverletzungen und die korrekte Behandlung aller erkannten Störungen verlangt. |

Vor der Übernahme müssen die drei SET-07-Nachweise vollständig vorliegen. Eine fehlende Bindung, ein ungeprüfter Alt-Schreiber oder ein fehlender Ausfallnachweis lässt diese Prüfung offen. Der Bericht dokumentiert die Nachweise. Die verantwortliche Stelle entscheidet über die Betriebsfreigabe und den Schreiberwechsel außerhalb dieses Werkzeugs. [Anforderungsmatrix](traceability.csv)

## Offline-Auswertung eigener Beobachtungen

```bash
.venv/bin/python -m scripts.pilot_report --site-input docs/references/local/pilot-erhebung.json --output docs/references/local/pilot-auswertung.json
```

Die JSON-Eingabe enthält lokale Beobachtungen und Referenzen auf Originalprotokolle. Alle Zeitstempel tragen einen UTC-Offset. Der Export enthält die abgeleiteten Werte und die gemeldeten Anlagenlimitverletzungen. Die Eingabedatei bleibt beim Standort.

| Feld | Inhalt |
| --- | --- |
| `period` | `start`, `end`, größter gültiger Messabstand `max_gap_s` in Sekunden sowie die vor Beginn festgelegte Abdeckung je Raum `minimum_room_coverage` als Anteil von 0 bis 1. |
| `rooms` | Vollständige Liste der beobachteten Raumkennungen. |
| `samples` | Aufsteigend nach `at` sortierte Beobachtungen mit `rooms` als Zuordnung von Raumkennung zu `air_c`, `lower_c`, `upper_c`. Fehlende Messwerte als `null` oder ohne Raumeintrag erfassen. Die Grenzen entsprechen dem zum Messzeitpunkt geltenden Komfortprofil. |
| `handover.legacy_off` | `at`, `confirmed`, `evidence` für die deaktivierte Altsteuerung. |
| `handover.expected_endpoints` und `handover.bindings` | Vollständige Endpunktliste einschließlich `pump` und aller Ventilausgänge. Je Bindung `endpoint`, eindeutiger tatsächlicher `channel`, `at`, `confirmed` und `evidence`. |
| `handover.outage` | `at`, `confirmed`, `evidence`, `pump_was_running`, `electrical_off_at`, `hydraulic_still_at`, `timeout_s` und `flow_path_preserved`. Frist und Weg stammen aus der qualifizierten Hardwareprüfung. |
| `evidence` | Referenzen für `software`, `hardware`, `resident_instruction` und `disturbances_reviewed`. Optional `model` als separater Beleg für prädiktiven Betrieb. |
| `monitoring` | `limit_log_complete` und `limit_violations` als Liste mit `at`, `limit`, `evidence` und `software_caused`. `null` kennzeichnet ungeklärte Verursachung und hält die Pilotprüfung offen. |

Komfortgradstunden ergeben sich aus der Abweichung zur unteren und oberen Grenze, jeweils mit der Dauer des beobachteten Intervalls gewichtet. Die Auswertung verwendet den linken Stichprobenwert für ein Intervall nur dann, wenn beide Stichproben Messwerte liefern und der Abstand innerhalb von `max_gap_s` liegt. Für einen Raum ohne auswertbares Intervall bleiben die Gradstunden und Zeiten außerhalb der Bänder unbekannt. Die Abdeckung bezieht sich auf die gesamte angegebene Pilotdauer.

Das Werkzeug weist die Energieeinsparung als unbelegt aus. Ein späterer Energienachweis braucht geeignete reale Zählerintervalle, passende Messgrenzen, vergleichbare Nutzung und Wetterbedingungen sowie dokumentierte Fremdwärme und Speicherzustände.
