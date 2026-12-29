# ThermoTwin testen

Die Änderungsauswahl läuft im **Vergleichsbetrieb**. Für eine kleine Änderung ist die erste fachliche Rückmeldung innerhalb von 30 Sekunden das Ziel. Die Integration folgt separat. Eine lokale Teilprüfung erteilt keine Freigabe. Für Merge und Veröffentlichung gelten weiterhin beide Core-Versionen und der vollständige CI-Lauf.

## Einstieg

Alle Befehle im Projektstamm mit Python 3.14.7 aus der HA-Umgebung ausführen. Für lokale Browserfälle werden Node 22, die Pakete aus dem Lockfile und Chromium benötigt. Die Testinstanzen verwenden ausschließlich synthetische Daten und lokale Sockets.

```sh
uv venv --python 3.14.7 .venv
uv pip sync --python .venv/bin/python requirements/ha-2026.12.0.txt requirements/coverage.txt
uv venv --python 3.14.7 .codex-artifacts/m0/venv-2026.11.3
uv pip sync --python .codex-artifacts/m0/venv-2026.11.3/bin/python requirements/ha-2026.11.3.txt
npm ci --ignore-scripts
npx playwright install chromium
. .venv/bin/activate
python -m scripts.test_selection report
python -m scripts.test_selection explain
python -m scripts.test_selection dev
```

| Befehl nach `python -m scripts.test_selection` | Umfang |
|---|---|
| `explain` | IDs, Begründungen, Stufen und notwendige Erweiterung anzeigen |
| `quick` | Sicherheitsreferenzen und priorisierte Fachfälle |
| `integration` | Zugeordnete HA-, SQLite- und Browserprüfungen, ohne erneuten Kurzlauf |
| `dev` | Erst quick, danach bei Erfolg integration auf dem gleichen Stand |
| `feature` | Alle drei Stufen der Auswahl einschließlich zurückgestellter und langer Fälle |
| `full` | Lokale Vollprüfung über den zentralen Prüfrunner, unabhängig vom Diff |
| `report` | Laufzeiten aus den lokalen JUnit- und Prozessberichten neu aggregieren |
| `replay` | Zehn festgelegte frühere Änderungen mit den heutigen Tests prüfen |
| `pilot --base <Commit>` | Eine reale Änderung mit Kurzlauf, Integration und separater Vollprüfung protokollieren |

Die gleichnamigen Runnerprofile für explain, quick, integration, dev, feature, full und report stehen in [der Projektkonfiguration](../../.codex-checks.json). Der zentrale Runner wird unter `$CODEX_HOME/model-policy/run.py` oder `~/.codex/model-policy/run.py` erwartet. Die Kurzbefehle und die CI funktionieren unabhängig davon. Beispiel für das lokale Profil mit expliziter Basis:

```sh
THERMOTWIN_BASE=HEAD~1 python ~/.codex/model-policy/run.py runner --project "$PWD" --profile quick
```

## Welche Prüfung läuft?

Ohne Option umfasst der Vergleich gegen `HEAD` Index, Arbeitsverzeichnis und neue, von Git nicht ignorierte Dateien. Für einen Branch `--base "$(git merge-base HEAD origin/main)"` verwenden. Bei `--head` werden zwei Commits verglichen und die **aktuellen** Tests ausgeführt. Eine Umbenennung wirkt als Entfernen und Hinzufügen. Eine fehlende Basis, leere Auswahl, fehlende Laufzeit oder unregistrierte Testdefinition führt zum Fehler. Neue Tests daher zuerst im [Anforderungsvertrag](../anforderungen/README.md) aufnehmen.

[Auswahl](../../scripts/test_selection/selection.py) und [Fachgruppen](../../scripts/test_selection/policy.py) berücksichtigen geänderte Definitionen beider Seiten, Dekoratoren, gemeinsam verwendete Vorbereitungen, transitive Python-Importe, JS-Komponenten, die Symbole der Anforderungen, direkte Nachweise und verwandte Regressionen. Geänderte Tests werden über die Definition mit **allen** Parametern aufgerufen. Jede Definition gehört genau einer Ausführungsstufe innerhalb eines Plans an. Langsame geänderte Tests und abhängige Testvorbereitungen folgen in integration. Breite Importketten über den HA-Start bleiben in feature, sofern kein konkreter Fachbezug für die nächste Stufe besteht. Der gespeicherte Plan enthält jede Begründung.

Unbekannte Dateien, nicht belegte Änderungsbereiche sowie gemeinsame Sicherheits-, Speicher- und Lebenszyklusfunktionen erweitern feature auf den vollständigen Testbestand. Für diese Fälle weist explain zusätzlich die Vollprüfung aus. Statische Importe erkennen dynamische Abhängigkeiten nur über die gepflegten Fachgrenzen. Die Vollprüfung bleibt deshalb unabhängig von der Auswahl. Das Kostenbudget der Vorprüfung ist ein Planungswert von 7 Sekunden für höchstens 40 Definitionen. Der Rest des Zeitfensters ist für Analyse, Prozessstart, Sammlung und Browser vorgesehen. Die drei Sicherheitsreferenzen bleiben auch bei teuren Messwerten enthalten. Ein Timeout kürzt keinen erfolgreichen Testnachweis ab.

## Messung und Ausgangsstand

Am 29.12.2026 lagen für v0.18.0 (`517a26c`) folgende Werte vor. Lokale Altzeiten der Runnerprofile sind aus der Zeitkennung des Starts und der letzten Änderung des Abschlussberichts angenähert. Die pytest-Suitezeiten stammen aus JUnit.

| Messung | Ergebnis |
|---|---:|
| Lokal, letzte Kombination m7 und requirements-docs | ca. 24 min 54 s |
| Lokal, Median der letzten sechs vollständigen Kombinationen | ca. 20 min 55 s |
| Python auf HA 2026.11.3 / 2026.12.0 | 556,37 / 418,96 s |
| GitHub, Job HA 2026.11.3 / 2026.12.0 | 725 / 630 s |
| GitHub, separater Compute-Job | 12 s |
| Python mit Zweigmessung auf unveränderter 2026.12.0-Referenz | 920 Fälle in 453,47 s |
| Zeilen / Zweige der Integration | 18.686 von 20.421 / 6.701 von 8.224 |

Die größten Zeitblöcke lagen bei qualifizierter Planung, HA-Editor, Optimierung, Rechendienst und Speichertests. Die erste lokale Stichprobe über zehn begrenzte Änderungen benötigte 5,07 bis 27,00 Sekunden, Median 11,53 Sekunden. Das sind Vorprüfungen mit anderem Umfang als die Vollprüfung. Die Zeit bis zur ersten Rückmeldung und der Gesamtaufwand für eine Freigabe werden getrennt bewertet.

`report` schreibt `.codex-artifacts/test-selection/report.md` und `report.json`. Mit `--github <Datei>` können auch gespeicherte Jobzeiten aus `gh run view --json headSha,jobs` eingelesen werden. Die Berichte trennen lokale und GitHub-Prozesse, Core-Versionen, Fachgruppen und IDs. Parameterzeiten werden pro Definition und Prozess addiert. Das p95 verwendet den nächsthöheren Rang. Δ vergleicht die letzten beiden verfügbaren Stichproben einer Zeitreihe. Die Fehlerquote zählt fehlerhafte Ausführungen der Definition. Prozesszeiten umfassen auch das Beenden des Interpreters. Bei pytest sind Start bis zum Messmodul, Sammlung, Aufbau, Aufruf und Abbau getrennt. Bei Node sind Start, Sammlung, Browseraufbau und -abbau suiteweit gemessen. Der Testkörper enthält Kontext und HA-Fixture. Alte XML-Dateien erlauben keine nachträgliche Aufteilung fehlender Phasen.

Jeder Versuch erhält ein eigenes Verzeichnis. Ein fehlender Abschluss bleibt unvollständig, Abbruch, Timeout, erster Fehler, Wiederholungen und ungültige Stände bleiben nachvollziehbar. Fehler zuerst im ursprünglichen Log untersuchen. Für einen neuen Versuch den unveränderten Befehl erneut ausführen. Bei jeder behobenen Fehlfunktion die ursprüngliche Fehlersituation als reproduzierbaren Test ergänzen, den fehlerhaften und den korrigierten Stand getrennt belegen und die zugehörigen IDs verknüpfen.

## Home Assistant und Browser

Auf einem lokalen Linux-Rechner mit häufigen Netzwerkwechseln kann Chromium auch beim Zugriff auf eine lokale HA-Instanz `ERR_NETWORK_CHANGED` melden. Für diesen Fall gibt es nach der Einrichtung der beiden Umgebungen einen [isolierten Aufruf](../../scripts/test_selection/loopback.sh). Er benötigt Bubblewrap und die Erlaubnis für einen unprivilegierten Netzwerk-Namensraum.

```sh
. .venv/bin/activate
sh scripts/test_selection/loopback.sh dev
sh scripts/test_selection/loopback.sh full
```

Der gesamte Lauf einschließlich HA, Rechendienst, Chromium und Prüfrunner teilt sich nur die private Loopback-Schnittstelle. Nur in den temporären HA-Testinstanzen wird dort `lo` ausdrücklich als Netzwerkadapter konfiguriert. Ohne diese Auswahl kann der Onboarding-Dienst beim Initialisieren des HTTP-Clients fehlschlagen. Der Quellstand ist schreibgeschützt. Für lokale Ergebnisse steht `.codex-artifacts` zur Verfügung, für temporäre Daten ein eigenes `/tmp`. Abhängigkeiten und Chromium müssen schon vorhanden sein. Fehlende Isolation bricht den Aufruf ab. Es gibt keine automatische Wiederholung oder Umschaltung auf das Hostnetz.

Eine Browserinstanz bedient eine Suite. Jeder Test und jeder unabhängig angemeldete Benutzer erhält einen eigenen Kontext. Die Persistenzprüfungen laden das HA-Dokument in der angemeldeten Sitzung neu, bestätigen den Navigationstyp `reload` und öffnen das registrierte Panel über die Seitenleiste. Die Generation, gespeicherte Einstellungen und Konflikte werden im sichtbaren Panel geprüft. Der Direktlink erhält einen separaten Fall. Ein echter HA-Neustart (TEST-00078) und der Neustart der isolierten thermischen Referenz (TEST-00641) bleiben eigenständige Nachweise.

Für das Rechendienst-Protokoll genügt ein kleiner, zeitlich getrennter Ausschnitt des synthetischen Manifests. Die langlaufende Qualifikation behält Training, Endtest, Schattenprüfung, automatischen Solver, echten HA-Timer und virtuellen Aktor. Beim Test der parallelen Worker bestätigt der HTTP-Endpunkt beide belegten Plätze vor dem simulierten Fristablauf im Plan-Client. Die Zeitgrenzen im Produkt bleiben unverändert.

Der lokale Full-Runner wartet pro vollständiger Python-Suite höchstens 1.500 Sekunden zuzüglich 60 Sekunden für den Abschluss des Prozesses und die Protokolle. Das ältere Profil m7 bleibt erhalten. Bei Abbruch vor dem JUnit-Abschluss stehen bereits eingetretene pytest-Fehler neben dem Prozessprotokoll in `*.failures.jsonl`. Browserfehler mit ANSI-Farbcodes bleiben im Original erhalten und können für die Fehlerstatistik eingelesen werden.

## Vergleich und Freigabe

Der [Rücktest](../../scripts/test_selection/validation.py) ermittelt pro Commit zunächst den Umfang des gesamten Diffs. Dann misst er je eine echte, begrenzte Dateiänderung einschließlich Auswahl, Prozessstart und fachlichem Zeugentest auf heutigem Code. Die zehn Stichproben umfassen Messwertalter, Diagnose, Neustartlücken, Recorder, SHADOW-Stabilisierung, Frontend und Lüftung. Das Verfahren prüft die Auswahl. Es spielt keine alten Installationen oder privaten Messreihen ein. Die [Mutationsprüfung](../../scripts/test_selection/mutations.py) führt in temporären Kopien je eine grüne Kontrolle und die fehlerhafte Variante aus. Nur der erwartete Assertion-Fehler am registrierten Test zählt. Abgedeckt sind Aktorwächter, Passivitätsanzeige, Planfreigabe, atomare Rücknahme, Wärme, Einheit und Durchflussgrenze.

Die nächsten drei **verschiedenen realen** Featureaufgaben mit `pilot` erfassen. Je Aufgabe den ersten Fehler und den vollständigen Nachweis zum selben Stand vergleichen. Bei Abweichungen die übersehene Test-ID, erwartete Stufe, Ursache und Korrektur festhalten und den ursprünglichen Fehler erneut abspielen. Für den Wechsel zum lokalen Standard müssen mindestens 95 % der kleinen Änderungen rechtzeitig Rückmeldung liefern, alle beobachteten Regressionen spätestens in ihrer vorgesehenen Stufe auffallen und alle bisherigen Nachweise erhalten bleiben. Bis zur Auswertung bleiben die schnelle Auswahl und ihre automatische Folgeprüfung ausdrücklich wählbar.

Der lokale Vollumfang bündelt Vertrag samt realer Sammlung, beide Python-Suiten, alle simulierten Referenzen, Chromium einmal ohne HA und je einen echten HA-Bedienweg pro Core, Pakete, Lizenzlisten, App-Vorbereitung, Mutationen und die getrennten Abdeckungsgrenzen. Die [CI](../../.github/workflows/test.yml) prüft zusätzlich den ausgecheckten Commit, Paketmetadaten, Tag, Privatgrenze und beide Container-Builds mit isoliertem Gesundheitscheck. Nur die vollständige CI auf dem exakten Merge- oder Release-Stand kann diese Nachweise liefern. Tests und Werkzeuge gehören nicht zum Integrationspaket. Historische private Recorder-Validierung bleibt separat und lokal.

