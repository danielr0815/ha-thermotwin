# Systemgrenzen und Rollen

## Was der heutige Stand leistet

ThermoTwin ist eine lokale Home-Assistant-Integration. Die Grenze zwischen beobachteter Anlage und virtuellem Prüfstand verläuft an der Betriebsart. Für die heute zugesicherten Beobachtungsfunktionen gilt der [aktuelle Vertrag](fachbereiche/aktuell.md). Historische und zukünftige Regeln sind im selben Katalog über ihren Status erkennbar.

| Bereich | Verantwortung | Außerhalb dieser Zusage |
|---|---|---|
| OBSERVE | Freigegebene Signalbindungen, Qualitätsbericht, Zählerstände, Wetterarchiv und optionale Prognosen | Keine Komfortvorgabe nötig. Keine physische Ansteuerung. |
| Simulation | Räume, Programme, Ausnahmen, virtuelle Endpunkte und Ablaufprüfung | Keine Freigabe für eine reale Hydraulik, keinen Hardwaretest ersetzen |
| Lokaler Dienst | Modellanpassung und Planung mit versionierten Aufträgen | Keine direkte Aktorverantwortung |
| Home Assistant | Identitäten, Recorder, Benutzerrechte, Integrationslebenszyklus | Die Integration garantiert weder Recorder-Aufbewahrung noch die Funktion eines Sensors |
| Betreiber und Fachbetrieb | Anlagenparameter, Schutztechnik, Ausfallkonzept und reale Abnahme | Eine Empfehlung oder ein simulierter Test berechtigt nicht zur Übernahme |

## Wer welche Frage beantwortet

- Bewohner lesen Messwerte und Prognosen. Im virtuellen Bedienweg prüfen sie, welches Temperaturband wann gilt.
- Administratoren wählen die Betriebsart, ordnen Entitäten zu, verwalten Konfiguration und Sicherungen und prüfen Updates.
- Modellverantwortliche bewerten Datenqualität, Modellversionen, Rücktests und Unsicherheiten.
- Anlagenverantwortliche prüfen externe Nachweise und die eindeutige Schreibzuständigkeit.
- Entwicklung und unabhängige Prüfung pflegen Vertrag, Gegenbeispiele und Nachweise. Diese Rollen sind keine neuen HA-Berechtigungen.

## Standort als Parameter

Ein Standort liefert Topologie, Geometrie, Rohrwege, Stellgruppen, Messgrenzen, Sensoridentitäten, Einheiten, Frische, Pumpen- und Ventilparameter, Wärmeübergänge und Unsicherheiten. Ein allgemeines Modell darf daraus mehrere Zonen und unterschiedliche Betriebsbedingungen abbilden. Die Felder des jeweiligen Schemas bestimmen, was heute eingelesen werden kann. Eine fehlende Bindung oder ein fehlender Parameter wird als Lücke geführt.

Für die reine Beobachtung gibt es ein [synthetisches Profil](../../examples/room_forecast_v2.json). Ein tatsächliches Standortprofil, Rohmessungen, Bilder, Zugangsdaten und lokale Auswertungen gehören in eine getrennte private Ablage. Das Vertragswerk benötigt sie weder bei der Erzeugung noch in der CI.
