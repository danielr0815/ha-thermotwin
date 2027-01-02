# Nachweisstand und Lücken

Priorität für die Nachprüfung, keine Produkteinstufung. P0 betrifft Schutz, Integrität oder Zuständigkeit. P1 betrifft Funktionen und Betrieb. P2 betrifft Bedienung und Programme. Jede Regel kann mehrere Nachweisarten haben. Gruppen und abgelöste Aussagen sind aus den Regelzahlen ausgenommen.

Ein direkter Teilnachweis ist keine Gesamtabnahme. CI bezeichnet ein Verfahren, keinen aktuellen Lauferfolg. Externe Belege bleiben außerhalb des Repositories. Weitere [Konflikte](../quellen.md) separat prüfen.

[P0-Prüfstand einschließlich abgeschlossener Fälle](p0.md)

Testdefinitionen insgesamt · 1045

- Testdefinitionen · direkt · 905
- Testdefinitionen · infrastruktur · 30
- Testdefinitionen · thematisch · 110
- Regeln · CI · 17
- Regeln · direkt · 259
- Regeln · extern · 15
- Regeln · manuell · 8
- Regeln · ohne Zuordnung · 19
- Regeln · ohne direkten Test · 21
- Regeln · thematisch · 33

## P0 · 13

- [ACT-07](gesamt.md#ACT-07) · Zeit- und Ausfallprofile für Aktoren — Installationsnachweis offen, [Prüfumfang](p0.md#ACT-07)
- [HYD-01](gesamt.md#HYD-01) · Anlagenspezifischer Durchflussnachweis — Installationsnachweis offen, [Prüfumfang](p0.md#HYD-01)
- [PMP-02](gesamt.md#PMP-02) · Explizite Nullförderfreigabe — Installationsnachweis offen, [Prüfumfang](p0.md#PMP-02)
- [SET-07](gesamt.md#SET-07) · Dokumentierte Übergabe an die aktive Steuerung — Installationsnachweis offen, [Prüfumfang](p0.md#SET-07)
- [NFR-04](gesamt.md#NFR-04) · Lokale Datenhaltung und bereinigte Exporte — Installationsnachweis offen, [Prüfumfang](p0.md#NFR-04)
- [NFR-05](gesamt.md#NFR-05) · Konsistente Sicherung und Migration — Installationsnachweis offen, [Prüfumfang](p0.md#NFR-05)
- [SAFE-01](gesamt.md#SAFE-01) · Erforderliches Sicherheitsprofil — Installationsnachweis offen, [Prüfumfang](p0.md#SAFE-01)
- [SAFE-07](gesamt.md#SAFE-07) · Durchfluss bis zum bestätigten Pumpenstillstand — Installationsnachweis offen, [Prüfumfang](p0.md#SAFE-07)
- [SAFE-08](gesamt.md#SAFE-08) · Ausfallstrategie für unbeaufsichtigte interne PWM — Installationsnachweis offen, [Prüfumfang](p0.md#SAFE-08)
- [RUN-01](gesamt.md#RUN-01) · Sicherer Neustart der Ablaufsteuerung — Installationsnachweis offen, [Prüfumfang](p0.md#RUN-01)
- [NFR-02](gesamt.md#NFR-02) · Reaktion unter Nebenlast — Installationsnachweis offen, [Prüfumfang](p0.md#NFR-02)
- [ARC-03](gesamt.md#ARC-03) · Ablösung der bisherigen Steuerung — Installationsnachweis offen, [Prüfumfang](p0.md#ARC-03)
- [ARC-04](gesamt.md#ARC-04) · Geprüfte und exklusive Übernahme — Installationsnachweis offen, [Prüfumfang](p0.md#ARC-04)

## P1 · 26

- [PWM-02](gesamt.md#PWM-02) · Gemeinsame Wahl von Kreisen und Impuls — keine Prüfzuordnung
- [REQ-OPS-0001](gesamt.md#REQ-OPS-0001) · Passende Browsermodule laden — gesonderter Ergebnisbeleg erforderlich
- [REQ-PLN-0035](gesamt.md#REQ-PLN-0035) · Gesonderte Betriebsart für betreute Einzelimpulse — gesonderter Ergebnisbeleg erforderlich
- [REQ-PLN-0036](gesamt.md#REQ-PLN-0036) · Einmalige Freigabe von Zone und Dauer — gesonderter Ergebnisbeleg erforderlich
- [REQ-PLN-0037](gesamt.md#REQ-PLN-0037) · Überwachung und Anlauf der Pumpengruppe — gesonderter Ergebnisbeleg erforderlich
- [REQ-PLN-0038](gesamt.md#REQ-PLN-0038) · Abbruch und gesicherte Abschaltfolge — gesonderter Ergebnisbeleg erforderlich
- [REQ-PLN-0039](gesamt.md#REQ-PLN-0039) · Wiederanlauf nach unvollständigem Impuls — gesonderter Ergebnisbeleg erforderlich
- [WAT-06](gesamt.md#WAT-06) · Manueller Sollwert und Vorlaufmessung — gesonderter Ergebnisbeleg erforderlich
- [SET-01](gesamt.md#SET-01) · Geführte Anlagenzuordnung — keine Prüfzuordnung
- [SET-02](gesamt.md#SET-02) · Installierbares Konfigurationsprofil — keine Prüfzuordnung
- [REQ-OPS-0103](gesamt.md#REQ-OPS-0103) · Trainingsaufträge und Modellwechsel — keine Prüfzuordnung
- [API-02](gesamt.md#API-02) · Vollständiger und zeitgültiger Plan — keine Prüfzuordnung
- [NFR-01](gesamt.md#NFR-01) · Laufzeitbudget der Referenzplanung — gesonderter Ergebnisbeleg erforderlich
- [NFR-07](gesamt.md#NFR-07) · Übersetzbarkeit und Lizenznachweise — direkter Test fehlt
- [MPC-03](gesamt.md#MPC-03) · Lexikografische Planungsprioritäten — keine Prüfzuordnung
- [MPC-05](gesamt.md#MPC-05) · Nominalhalten und Ende höherer Abschnitte — keine Prüfzuordnung
- [MPC-06](gesamt.md#MPC-06) · Restwärme am Planungshorizont — keine Prüfzuordnung
- [OPT-04](gesamt.md#OPT-04) · Nachvollziehbare Solverausführung — keine Prüfzuordnung, kein Implementierungssymbol
- [OPT-07](gesamt.md#OPT-07) · Unabhängige lokale Pumpentimer — keine Prüfzuordnung
- [ENE-04](gesamt.md#ENE-04) · Primär- und Sekundärmessung — gesonderter Ergebnisbeleg erforderlich
- [ENE-06](gesamt.md#ENE-06) · Getrennte elektrische Pumpenenergie — keine Prüfzuordnung
- [ANT-05](gesamt.md#ANT-05) · Obergrenze auch ohne Lüftung — keine Prüfzuordnung
- [NFR-08](gesamt.md#NFR-08) · Getrennte Simulation und Realausführung — kein Implementierungssymbol
- [SYS-02](gesamt.md#SYS-02) · Eigenständige Pumpengruppe — direkter Test fehlt
- [SYS-04](gesamt.md#SYS-04) · Referenzlast und Kapazitätsprüfung — gesonderter Ergebnisbeleg erforderlich
- [PAR-01](gesamt.md#PAR-01) · Typisierte und versionierte Parameterprofile — keine Prüfzuordnung

## P2 · 7

- [SCH-03](gesamt.md#SCH-03) · Validierung der Programmpunkte — keine Prüfzuordnung
- [OVR-01](gesamt.md#OVR-01) · Zeitlich begrenzte Raum-Ausnahmen — keine Prüfzuordnung
- [OVR-02](gesamt.md#OVR-02) · Vorrangfolge wirksamer Ziele — keine Prüfzuordnung
- [OCC-01](gesamt.md#OCC-01) · Opt-in für Präsenzabsenkung — keine Prüfzuordnung, kein Implementierungssymbol
- [OCC-02](gesamt.md#OCC-02) · Unerwartete Rückkehr — keine Prüfzuordnung, kein Implementierungssymbol
- [UI-01](gesamt.md#UI-01) · Einrichtung über Home Assistant — gesonderter Ergebnisbeleg erforderlich
- [REQ-OPS-0106](gesamt.md#REQ-OPS-0106) · Training ohne Heizversuch — keine Prüfzuordnung
