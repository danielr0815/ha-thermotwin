# ThermoTwin für Home Assistant

[Anforderungsvertrag und Prüfnachweise](docs/anforderungen/README.md) · [Teststrategie und lokale Regression](docs/entwicklung/teststrategie.md)

**OBSERVE** erfasst ausgewählte Temperaturwerte, Zustände, Wetterprognosen und Wärmezählerstände in Home Assistant. Die Ansicht zeigt die letzten Werte und Datenlücken. Der Betrieb erfordert keine Komfortvorgaben. Für die virtuelle Demo gibt es die Betriebsart **Simulation** mit Räumen, Heizkreisen und Wochenprogrammen.

[Zonenprogramme und HA-Schalter](docs/entwicklung/zonenprogramme.md) liefern optionale Ziele für die passive SHADOW-Vorschau. Der Schalter zeigt einen laufenden Programmzeitraum an. Er betätigt keine Heizungsaktoren.

**Schnellstart** unter **Anlage einrichten** lernt bereits mit einem Raumfühler je Luftzone und den aufgezeichneten Anforderungen von Pumpe und Ventilen. Die vorläufigen Schätzungen lassen sich später zum [Vollmodell mit getrennten Prüftagen](docs/entwicklung/erstscan.md) erweitern. [Einrichtung und erster Versuch](docs/entwicklung/lernstart.md)

**PILOT kann reale Ausgänge schalten.** Dieser separate Modus erfordert eine geprüfte unabhängige Abschaltung, örtliche Anlagenabnahme, eine private Konfigurationsdatei und eine bewusste Umstellung in Home Assistant. Für jeden einzelnen betreuten Impuls müssen Zone und Dauer bestätigt und ein örtlicher Kontakt neu betätigt werden. Die [virtuelle Trockenprobe](docs/entwicklung/standortpilot.md) bleibt passiv. Es gibt keine automatische Übernahme beim Update und keinen unbeaufsichtigten Dauerbetrieb. [Schutzprüfung und Bedienung](docs/entwicklung/lernstart.md#betreuter-pilot-mit-echten-ausgängen)

## Installieren und betreiben

ThermoTwin ist eine Community-Integration. Die Mindestversion ist Home Assistant Core 2026.11.3. Die CI prüft jede Freigabe mit der zum Freigabezeitpunkt aktuellen stabilen Core-Version. Für v0.25.0 ist das 2026.12.4.

1. Vor dem Hinzufügen auf GitHub prüfen, ob `v0.8.0` oder ein späteres stabiles Release veröffentlicht ist. Den gewünschten Release-Tag für den Installationsdialog bereithalten. [Veröffentlichte Releases](https://github.com/danielr0815/ha-thermotwin/releases)
2. In Home Assistant **Einstellungen → Marketplace → Über Link hinzufügen** öffnen. Bei Bedarf GitHub verbinden. Als **GitHub-Link** `https://github.com/danielr0815/ha-thermotwin` eintragen und hinzufügen. Falls Home Assistant nach dem Typ fragt, **Integration** wählen.
3. **ThermoTwin** öffnen und im Installationsdialog prüfen, ob genau der auf GitHub gewählte Release-Tag angezeigt wird. Bei `main`, einem Commit-Hash oder einer anderen Version die Installation abbrechen. Bei übereinstimmender Version installieren und einen angeforderten Neustart ausführen.
4. Unter **Einstellungen → Geräte & Dienste → Integration hinzufügen** **ThermoTwin** auswählen und **OBSERVE** bestätigen. Im Panel **ThermoTwin** lassen sich die zu beobachtenden Entitäten zuordnen.

In einer HACS-Oberfläche lässt sich dieselbe URL unter **HACS → ⋮ → Benutzerdefinierte Repositorys** mit der Kategorie **Integration** hinzufügen. Dort gelten dieselben Prüfungen für den Release-Tag und derselbe Core-Mindeststand. [Hinweise zum Marketplace](https://www.home-assistant.io/integrations/marketplace/)

Der Rechendienst für Modellanpassung und Planung lässt sich bei Bedarf separat verbinden. Die Betriebsanleitung erklärt die manuelle ZIP-Installation, den Dienst für Home Assistant Container und HA OS sowie Backup, Wiederherstellung und Diagnose. [Betriebsanleitung](docs/entwicklung/m7.md)

### Nach einem Update

Ab Version 0.11.1 registriert ThermoTwin die Prognosekarte und das Panel unter Adressen mit der installierten Versionsnummer. Home Assistant lädt beim nächsten Seitenaufruf nach dem Neustart automatisch die passenden Dateien. War das Dashboard während des Updates geöffnet, genügt ein normales Neuladen der Seite. Der Browsercache kann erhalten bleiben.

Für die Karte genügt der unten gezeigte Kartentyp. Zusätzliche manuelle Einträge für ThermoTwin unter **Einstellungen → Dashboards → Ressourcen** können eine alte Fassung vor der aktuellen Karte laden. Prüfe bei abweichender Anzeige, ob dort noch eine manuell eingebundene Kopie steht.

### Raumtemperaturen passiv prognostizieren

In **ThermoTwin → OBSERVE** kann ein Administrator ein [lokales Modellprofil](examples/room_forecast_profile.json) hinterlegen. Entitäten müssen als aktive OBSERVE-Signale passend gebunden sein. Die Beispielkoeffizienten sind synthetisch. Für die eigene Installation werden mit historischen Daten angepasste Koeffizienten benötigt. Das Profil und die Prognosehistorie speichert Home Assistant in seinem privaten OBSERVE-Journal. Das JSON-Literal `null` deaktiviert weitere Prognosen. Achtung, beim Entfernen von Zonen, beim Wechsel auf Schema 1 und bei `null` gehen die persönlichen Programme, Vorlagen und Laufzustände der entfernten Zonen verloren. Der Editor fordert eine Bestätigung und lehnt veraltete Bearbeitungsstände ab.

Die Karte zeigt für jede Zielstunde die frühere Prognose mit einer und mit drei Stunden Vorlauf. Das gemessene Stundenmittel erscheint nach Ablauf derselben Zielstunde. Für ein bestehendes Heizungsdashboard diese Karte hinzufügen und das Dashboard neu laden.

```yaml
type: custom:thermotwin-room-forecast
```

Das [erweiterte Profil nach Schema 2](examples/room_forecast_v2.json) berücksichtigt bis zu zwölf Stunden Heizvorgeschichte, Raumkopplung, Lüftung und optionale Zusatzsignale. Die Karte zeigt CO₂-Schwellen, den geschätzten Luftwärmeverlust und den mit der Öffnungswahrscheinlichkeit gewichteten Anteil je Horizont. [Einrichtung, Vergleich mit Schema 1 und Modellgrenzen](docs/entwicklung/observe-prognose.md)

Ab Version 0.14.0 prüft OBSERVE für jedes aktive Messsignal, ob der Home-Assistant-Recorder den Verlauf speichert. Das funktioniert auch ohne Prognoseprofil. Nach erfolgreicher Prüfung des Sensorverlaufs hält ThermoTwin neue Live-Meldungen dieses Signals nur vorübergehend im Arbeitsspeicher. Das Journal bleibt für die übrigen Signale, das Profil und ausgegebene Prognosen erhalten. Das Update löscht keine alten Messreihen. Unter „Messsignale“ zeigt die Karte die aktuelle Aufteilung. Die Prognosekarte kennzeichnet Schätzungen und zeigt unter „Lücken im Messverlauf“ die betroffenen Sensoren und Stunden. Eine vereinfachte Prognose hält die zuletzt gemessene Temperatur konstant. [Datenquellen und Grenzen](docs/entwicklung/observe-prognose.md#auswertung)

Schema 1 verwendet drei abgeschlossene Stunden aus dem Live-Puffer und dem OBSERVE-Journal. Temperaturmittel sind zeitgewichtet, Befehle nach ihrer gleichzeitigen Dauer gewichtet. Die Karte kennzeichnet fehlende Messwerte und ausstehende Zielstunden. Eine verpasste Ausgabe wird nicht rückwirkend erzeugt. Die Funktion verarbeitet Beobachtungen und löst keine Heizbefehle aus.

### Heizpläne passiv vergleichen

Ab Version 0.15.0 kann OBSERVE mit einem entsprechend eingerichteten Profil auch sechs, zwölf und 24 Stunden vorausblicken. Der optionale SHADOW-Vergleich zeigt, wie sich Heizimpulse, Bodenwärme und gemeinsame Pumpenlaufzeiten auf die Raumtemperatur auswirken könnten. Er sendet keine Heizbefehle.

Bei [manuellem Lüften](docs/entwicklung/observe-prognose.md#manuelles-lüften) sind 1.500 ppm CO₂ ein Richtwert. Die Fensterkontakte bestimmen, wann die Planung eine Heizpause und die anschließende Erholung berücksichtigt. Die [Stundenplanung](docs/entwicklung/observe-prognose.md#stundenvergleich-und-bodenwärme) vergleicht vier aufeinanderfolgende Viertelstunden. Diese Optionen bleiben bei einem Update ohne Profiländerung inaktiv.

Ab 0.16.0 kann SHADOW [kurze Messlücken](docs/entwicklung/observe-prognose.md#kurze-messlücken-in-shadow) nach einem Neustart für die Heizplanung überbrücken. Die Karte weist geschätzte Abschnitte und ihre Unsicherheit aus. Die Messdaten bleiben unverändert. Bei gesperrten Plänen zeigt die Prognosekarte ab 0.16.1 die betroffenen Signale und Zeiträume an.

Ab 0.18.0 erfasst Home Assistant bei eingerichtetem SHADOW-Profil die [Planverfügbarkeit und Messwertalter](docs/entwicklung/observe-prognose.md#shadow-im-recorder) auch bei geschlossenem Dashboard. Für eine spätere Auswertung muss der Recorder die Diagnosesensoren einschließen.

### Bestehende Simulation auf OBSERVE umstellen

Ab v0.9.0 unter **Einstellungen → Geräte & Dienste → ThermoTwin → ⋮ → Neu konfigurieren** den Wechsel zu **OBSERVE** bestätigen. ThermoTwin behält das Messjournal und die Zuordnungen zu echten Entitäten und entfernt seine virtuellen Entitäten. Die Rückkehr von OBSERVE zur Simulation ist über diesen Dialog nicht vorgesehen.

## Demo öffnen

[ThermoTwin im lokalen Home Assistant öffnen](http://127.0.0.1:18123/thermotwin)

Nach dem lokalen Start beim ersten Besuch das Home-Assistant-Konto einrichten und den Link erneut öffnen. Beim Entwicklungsstart speichert die Demo Räume, Programme, Ausnahmen und den Simulationsstand unter `.codex-artifacts/ha-demo/`. Die [Docker-Compose-Demo](docs/entwicklung/m7.md#docker-compose-demo-auf-loopback) verwendet eine getrennte Kopie dieser Konfiguration.

| Im Panel | Bedienung |
|---|---|
| Räume und Heizkreise | Als Administrator Räume und Komfortzonen anlegen. Jedem Kreis einen Primärraum zuweisen. Kreise mit derselben Ventilgruppe verwenden einen gemeinsamen virtuellen Aktor. |
| Wochenprogramme | Ein Programm anlegen oder kopieren. Pro Schaltpunkt Wochentage, Ortszeit, Nominaltemperatur und die Abstände zur unteren und oberen Grenze eingeben. Programm den gewünschten Räumen zuordnen und die Auswirkung vor dem Speichern prüfen. |
| Wochenansicht | Raum und Datum wählen. Die sieben lokalen Tage zeigen die wirksamen Sollwerte und Zeitgrenzen. |
| Übersicht | Isttemperatur, wirksames Sollband und dessen Quelle sowie Pumpe, Ventilbefehl, Öffnung und Durchfluss ablesen. Über **Zeit vorspulen** den nächsten Zustand berechnen. |
| Aktorprüfung | Als Administrator die virtuelle Anlage qualifizieren, Pumpenmodus und Startstrategie wählen, befristete Pläne testen und Verriegelung und Rückmeldungen prüfen. |
| Thermisches Modell | Luft- und Bodenzustände beobachten, freie Temperaturprognosen bis 24 Stunden ausgeben und einen begrenzten Lernversuch mit virtuellen Aktoren durchführen. [M4-Anleitung](docs/entwicklung/m4.md) |
| Modellanpassung und Freigabe | Mit virtuellen Aktoren Heizwirkung und Wärmeverlust schätzen, Kandidaten im Schattenbetrieb prüfen und die Modellversion wechseln. [M5-Anleitung](docs/entwicklung/m5.md) |
| Wärmeplanung | Heizplan und Komfortgrenzen für 24, 48 oder 72 Stunden prüfen. Lüftungshinweise, Energiebilanz, Raummatrix und Konfigurationsarchiv öffnen. [M6-Anleitung](docs/entwicklung/m6.md) |
| OBSERVE | Als Administrator Signale zuordnen, Datenabdeckung und Prognosestatus lesen oder eine Wärmezählerablesung mit Messgrenze und Anzeigeauflösung erfassen. |
| Betrieb | Als Administrator die Aufbewahrung einstellen, die Größe der Projektkopien prüfen und eine pseudonymisierte Diagnose herunterladen. |
| Ausnahmen | Einen befristeten Sollwert oder eine Party mit höherem Ziel für ausgewählte Räume planen. |

## Lokal starten

Im Projektverzeichnis mit Python 3.14.7 und `uv` die Umgebung einrichten und anschließend das Frontend starten.

```bash
uv venv --python 3.14.7 .venv
uv pip sync --python .venv/bin/python requirements/ha-current.txt
.venv/bin/python scripts/ha_demo.py --serve
```

Der Server lauscht auf dem Loopback-Port 18123. `Strg+C` beendet ihn. Für den automatisierten M0-Referenzlauf in einem frischen temporären Home Assistant genügt `.venv/bin/python scripts/ha_demo.py`.

[Virtuelle Aktorprüfung und lokaler Fallback](docs/entwicklung/m3.md) · [OBSERVE bedienen und Daten auswerten](docs/entwicklung/m2.md) · [Bedienbeispiel und M1-Prüfumfang](docs/entwicklung/m1.md) · [Erster Heizzyklus](docs/entwicklung/m0.md) · [Anforderungsmatrix](docs/entwicklung/traceability.csv)

Der eigene Softwarecode steht unter Apache License 2.0. Projekttexte und Haushaltsunterlagen unterliegen dieser Softwarelizenz nicht. [Lizenztext](LICENSE)

### Änderungen in 0.25.0

- OBSERVE kann im lokalen Profil die Montage eines Fensterkontakts von früheren Testmeldungen abgrenzen. Vor der Montage darf ein bestätigter Kontakt derselben Zone als gekennzeichnete Annahme dienen.
- Der Recorder-Scan unterstützt eine zeitlich begrenzte frühere Außenquelle und eigene historische Messwertfristen. Die aktuellen Fristen bleiben unverändert.
- Die Einrichtung zeigt die Auskühlung und einen gesonderten Vergleich mit Stundenmitteln. Beide dienen der Diagnose. Historische Annahmen liefern keine Freigabe für reale Ausgänge.
- Nach dem Marketplace-Update Home Assistant neu starten. Bestehende Profile bleiben kompatibel. Die neuen Regeln sind optional und in der Anleitung zum Erstscan beschrieben.

### Änderungen in 0.24.0

- OBSERVE unterstützt je Zone einen Hauptfühler und einen optionalen Ersatzfühler. Bei eindeutiger Gerätezuordnung schlägt die Einrichtung die Temperatur des CO₂-Geräts als Hauptquelle und die KNX-Temperatur als Ersatz vor.
- Ein passives Messmodell prüft automatisch die unterschiedliche Reaktion beider Fühler und der Montagefläche. Die Karte zeigt die aktuelle Quelle, Unsicherheit und Prüfergebnisse. Der dynamische Anteil dient nur dem Vergleich. Die Prognose nutzt weiter den statischen Ersatz. Für ältere Profile ist die Zuordnung freiwillig.
- Die Lüftungsanalyse berücksichtigt gemeinsame Öffnungen, Wind bei vorhandenen Daten, CO₂ und die Rückwärmung. Ein Hinweis zur Lüftung bleibt eine Empfehlung.
- Der Modellvergleich ergänzt passive Prüfungen für Bodenwärme, Hydraulik, Wärmeeintrag und historische Statistikstunden. Bestehende Anlagendaten und Programme bleiben beim Update erhalten.
- Nach dem Marketplace-Update Home Assistant neu starten. Wer die Hauptquelle wechselt, sollte die Modelle mit dieser Messgröße erneut prüfen. Ersatzschätzungen zählen nicht als gemessene Zieltemperatur. Es gibt keine automatische Freigabe realer Ausgänge.

### Änderungen in 0.23.0

- OBSERVE berechnet für geeignete Profile einen passiven adaptiven Heizfahrplan mit Einzelvorschau und Lüftungsreserve. Daraus entsteht keine Schaltfreigabe.
- In der Inbetriebnahme zeigt **Raumphysik · Vergleich** die automatische Schätzung und den Prognosefehler je Zone. Ein vollständiges gebundenes Schema-2-Profil wird bei Start, auf Anforderung und nach neun Tagen neu ausgewertet. Das separate Schnellstartmodell bleibt erhalten. Der Vergleich ersetzt keine Bestandskoeffizienten.
- Reale Projektjournale in OBSERVE und PILOT unterliegen jetzt ebenfalls der täglichen Aufbewahrungsprüfung. Ab dem ersten Wartungslauf werden alte Rohdaten einschließlich Wetterlieferungen und Zählerablesungen gemäß Projektfrist entfernt, standardmäßig nach 365 Tagen. Aggregierte Qualitätsdaten bleiben standardmäßig 730 Tage. Vor dem Update benötigte Altdaten sichern. Der HA-Recorder bleibt unberührt.
- Die Dashboard-Karte zeigt den Betriebsmodus des Servers. Identische Statusmeldungen erzwingen keine neue Heizplanung. Eigene WebSocket-Editoren müssen beim Schreiben von Profilen das zuletzt gelesene Profil als `expected_profile` mitsenden und bei Programmverlust zusätzlich `confirm_program_loss` nach ausdrücklicher Bestätigung setzen.

[Modellgrenzen und Prüfbefunde](docs/entwicklung/review-0.23.md)
