# ThermoTwin · Anforderungsvertrag

Der Vertrag führt die Konsolidierung von 0.14.0 mit den aktuellen Zusagen für OBSERVE, Schnellstart und betreute Einzelimpulse in PILOT fort. Wer ThermoTwin einrichten möchte, beginnt bei der [Bedienungsanleitung](../../README.md#installieren-und-betreiben). Wer eine Zusage prüfen möchte, sucht deren ID in der [Gesamtansicht](generiert/gesamt.md) oder im [Nachweisindex](generiert/nachweismatrix.md).

## Einstieg

1. [Systemgrenzen und Rollen](systemgrenzen.md) · [Begriffe und Einheiten](begriffe.md)
2. [Anwendungsfälle](anwendungsfaelle/ablaeufe.md) · [aktuelle Produktzusagen](fachbereiche/aktuell.md)
3. [Quellen, Geltung und Konflikte](quellen.md) · [Architekturentscheidungen](architekturentscheidungen/entscheidungen.md)
4. [P0-Abnahme](generiert/p0.md) · [Offene Nachweise](generiert/luecken.md) · [CSV](generiert/nachweismatrix.csv) · [JSON](generiert/register.json)
5. [Migration und Bestandsvergleich](migration.md) · [Änderungsablauf](pflege.md)

## Fachbereiche

| Bereich | Gegenstand | Abgrenzung |
|---|---|---|
| [SYS](fachbereiche/sys.md) | Topologie, Konfiguration, Parameter | Was zur Anlage gehört |
| [DAT](fachbereiche/dat.md) | Sensoren, zeitliche Qualität, Recorder, Historie | Was wann bekannt war |
| [COM](fachbereiche/com.md) | Programme, Ausnahmen, Komfort | Welche Ziele gelten |
| [ACT](fachbereiche/act.md) | Stellgruppen, Pumpen, Hydraulik | Wie ein zulässiger Impuls abläuft |
| [MOD](fachbereiche/mod.md) | Physik, Kopplung, Identifikation | Wie Zustände und Wärmeflüsse beschrieben werden |
| [PLN](fachbereiche/pln.md) | Prognose, Lernen, Planung, Energie | Wie künftige Verläufe bewertet werden |
| [SAFE](fachbereiche/safe.md) | Schutz, Betriebsarten und Wiederanlauf | Wann eine Aktion gesperrt bleibt |
| [OPS](fachbereiche/ops.md) | Bedienung, API, Betrieb und Qualität | Wie die Software geliefert, betrieben und geprüft wird |

## Wie eine Aussage zu lesen ist

**Verbindlich** gilt im genannten Produktkontext. **Zielvertrag** bewahrt die fachliche Verpflichtung für ihre Entwicklungsstufe. **Offen** verlangt eine Entscheidung. **Historisch** und **abgelöst** sind keine gegenwärtige Zusage. Eine **Gruppe** hält die ursprüngliche Identität für einzeln geführte Regeln. Der Nachweisstand ist davon unabhängig.

Der Nachweisindex lässt sich mit der Browsersuche nach ID, Symbol oder Testtitel durchsuchen. Ein direkter Test prüft die dort angegebene konkrete Erwartung. Er bestätigt für sich allein keine vollständige Anforderung. Die Implementierungsverweise sind Einstiegspunkte zur Prüfung. Externe Zuständigkeit bleibt auch bei erfolgreichen Softwaretests bestehen.
