# Passive P0-Abnahme

[Prüfergebnisse je Regel](generiert/p0.md) · [Vertrag](generiert/gesamt.md) · [Nachweismatrix](generiert/nachweismatrix.md)

## Reproduzieren

Die Läufe benötigen die bestehende HA-Testumgebung. Sie verwenden ausschließlich Wegwerfverzeichnisse, synthetische Messungen, virtuelle Zeit oder einen isolierten Home-Assistant-Prozess. Der Test zur Abschaltzeit misst mit einer monotonen Uhr bis zur Annahme durch den virtuellen Adapter. Er schließt die spätere Speicherung, eine Netzwerkstrecke zur Anlage und die physische Reaktion aus. Die ausgegebene Einzelzeit beschreibt den jeweiligen Lauf.

```sh
python -B -m pytest -q -s tests/test_p0_*.py
python -B -m pytest -q tests/test_m7_project_data.py tests/test_m7_pilot.py
python -B -m scripts.requirements_docs check --collect
```

Die reguläre Suite schließt diese Tests und die verknüpften älteren Regressionstests ein. Die 17 Ausgangspunkte sind in [p0.json](register/p0.json) hinterlegt. Bei Änderungen zuerst die Testaussagen prüfen, die betroffenen Nachweise und Restarbeiten aktualisieren und die [Sichten neu erzeugen](pflege.md). Die Prüfung kontrolliert, dass die genannten Tests direkte Bezüge zur jeweiligen Regel haben. Protokolle von Testläufen getrennt aufbewahren. Die lokale Erweiterung umfasst die [OBSERVE-Sicherung](../entwicklung/m7.md#projekt-sichern-wiederherstellen-und-löschen) sowie die [virtuelle Übernahme und Messwerte](../entwicklung/m3.md#virtuelle-übernahme-und-messwerte). Für die Anzeige zusätzlich `node --test tests/test_heating_panel.mjs` ausführen. Die virtuelle Übernahme und die Sperre am gemeinsamen Speicher gelten ausschließlich für die Simulation. Der getrennte Modus PILOT für betreute Einzelimpulse setzt eine eigene örtliche Abnahme voraus. Diese passive P0-Prüfung erteilt keine Freigabe dafür.

## Standortprotokoll

Die Spalte Installation bezeichnet den zusätzlichen Nachweis im jeweiligen Geltungsbereich. Ein virtuell abgeschlossener Algorithmustest ersetzt keine Prüfung des Schutzprofils. Nur vorhandene Unterlagen und passiv erfasste Messwerte auswerten. Funktionsprüfungen, die Eingriffe, Störungserzeugung oder eine reale Übernahme voraussetzen, bleiben dem separat beauftragten Fachbetrieb vorbehalten. Bei fehlender unabhängiger Rückmeldung bleibt der betreffende Nachweis offen.

Für jeden offenen Punkt mit Standortbezug einen eigenen privaten Datensatz anlegen. Die Angaben gehören außerhalb des Repositories in die Betriebsdokumentation der Installation.

| Feld | Inhalt |
|---|---|
| Bezug | Anforderungs-ID, Profilrevision, Softwarestand, zuständige Person |
| Prüfgegenstand | Gerätezuordnung, Messstelle, Betriebsart, Herstellerunterlage und zulässiger Bereich |
| Erwartung | Kriterium aus dem verlinkten Vertrag und bestätigte Standortparameter mit Einheiten |
| Beobachtung | Beginn und Ende mit Zeitzone, Zeitbasis, Messwert, Unsicherheit und unabhängige Quelle |
| Verlauf | Anforderung, Annahme, elektrische Wirkung und mechanisches Ergebnis getrennt, soweit beobachtbar |
| Ergebnis | Belegt, widersprochen oder offen, Fundstelle der Originaldaten, Abweichung und Folgemaßnahme |

Für Speicher- und Datenschutzprüfungen zusätzlich Datenziele, Zugriffsrechte, Sicherungsumfang und Rückleseprüfung festhalten. Ein Gerätebefehl oder geschätzter Durchfluss ist keine unabhängige Messung. Fehlende Angaben nicht durch Beispielwerte ergänzen. OBSERVE bleibt passiv.
