# Einen Vertrag ändern

Die Befehle laufen vom Repository-Stamm mit der vorhandenen Python-3.14-Testumgebung, PyYAML und pytest. Die Browsertests verwenden Node 22 und Playwright wie in der CI.

```sh
python -B -m scripts.requirements_docs inventory --collect
python -B -m scripts.requirements_docs migrate
python -B -m scripts.requirements_docs generate
python -B -m scripts.requirements_docs check --collect
python -B -m scripts.requirements_docs report
python -B -m pytest -q tests/test_requirements_docs.py
```

`inventory` liefert JSON mit Pfaden, qualifizierten Namen, Fundstellen und auf Wunsch allen parametrisierten Fällen. `migrate` stellt zusätzlich zum fachlichen Abgleich den früheren CSV-Stand wieder her. Für die laufende Arbeit zunächst Quellen bearbeiten, dann `generate`, anschließend `check`. Die CI führt keine Aktualisierung durch. Mit `--base` und dem vollständigen Git-Hash des vorherigen Standes vergleicht sie die Identitätsgeschichte. Zum ersten Stand ohne Register gilt die festgeschriebene ursprüngliche Matrix.

## Pflegeablauf

1. Geltung, Akteur und konkrete Erwartung festlegen. Jede Regel erhält eine Überschrift, einen YAML-Block, eine Verpflichtung und eine mit **Abnahme** markierte überprüfbare Aussage. UC und ADR nennen ihre Beziehungen im Feld `requirements`. Neue Abschnitte verwenden die nächste freie laufende Nummer ihres Typs. Der Bereich 0100 ff. wurde für die erste Aufteilung der ursprünglichen Regeln genutzt. Nummern enthalten keine Versions- oder Prioritätsangabe.
2. Unter `register` die Einstiegspunkte in `implementierung.json` und die tatsächlichen Erwartungen in `tests.json` oder `werkzeugtests.json` prüfen. Pro Testdefinition gibt es eine ID. Eine parametrisierte Erwartung beschreibt die Unterschiede der Fälle. Node-Titel sind vollständig anzugeben. Verwandte Tests in beiden Richtungen eintragen. Im Feld `kind` steht `direkt`, `thematisch` oder `infrastruktur`. Verfahren außerhalb der Runner gehören in `verfahren.json`.
3. Erst nach fachlicher Prüfung neuer Einträge `python -B -m scripts.requirements_docs reserve` aufrufen. Das reserviert neue IDs mit ihrem ersten Titel oder Testpfad. Bei Umbenennung bleibt `initial` erhalten und `renamed` nennt den aktuellen Namen. Ausgeschiedene Schlüssel behalten ihren Eintrag mit `retired: true`, `reason` und einer Liste `successors`. Historische Originalanforderungen bleiben als Gruppe oder abgelöster Eintrag navigierbar.
4. Nachweise generieren und den Diff lesen. Änderungen an Testkörpern erscheinen zusätzlich über Prüfsummen im JSON-Export. Nur eine fachliche Sichtung der Assertions kann klären, ob eine Zuordnung nach einer Teständerung noch stimmt. Bei einem neuen Testformat zuerst die Erkennung und einen Gegenbeispieltest ergänzen.
5. Prüfergebnis, Scope und offene Fragen getrennt berichten. Keine privaten Quellen oder generierten Standortberichte übernehmen. Die Musterprüfung ersetzt die Sichtprüfung nicht.

## Durchgängiges Beispiel mit bestehender Regel

Die Speicherprüfung wurde auf aktive Messsignale außerhalb des Modells erweitert. Als reproduzierbares Pflegebeispiel dient [REQ-DAT-0001](generiert/gesamt.md#REQ-DAT-0001).

- Im Ablauf UC-0003 ist das Ziel die Erfassung bei wechselnder Modellwahl. ADR-0002 erklärt den getrennten Speichernachweis. Die Regel in `fachbereiche/aktuell.md` nennt die erwartete unveränderte Zählung.
- Die Implementierung ist über `recorder_history.py::RecorderHistory.async_probe` und `observe_live.py::LiveObserver._check_recorder_storage` eingetragen. Relative Pfade beginnen im Register am Repository-Stamm.
- In `test_real_recorder_routes_59_measurements_across_profile_changes` sind Meldungen nach der Aufnahme, gleichbleibende Journalzahlen und die auf Profileingänge begrenzte Modellabfrage getrennt zu prüfen. Die Anzahl synthetischer Signale ist kein Produktlimit.
- Bei einer Erweiterung der Testfälle die Erwartung unter derselben Test-ID nachziehen, den Test gezielt ausführen, anschließend generieren und den Rückverweis kontrollieren.

```sh
python -B -m pytest -q tests/test_primary_storage.py -k routes_59
python -B -m scripts.requirements_docs generate
python -B -m scripts.requirements_docs check --collect
git diff --check
```

Die lokale Prüfumgebung stellt zusätzlich die Profile `requirements-docs` und `room-forecast` bereit. Zur regulären Ausführung gehören auch die aktuelle stabile Core-Version, Beispiele und Containerprüfungen des bestehenden Workflows. Die Versions- und Betriebsanleitungen bleiben unter [M7](../entwicklung/m7.md) erreichbar.
