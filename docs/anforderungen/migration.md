# Übernahme und Bestandsvergleich

## Ausgangspunkt

Der Produktstand ist `ecd73f893b0f843f5f499d07dab5d40f5421c190`. Der Ausgangsbaum hatte 195 versionierte Dateien, davon 13 Markdown-Dateien einschließlich beider Lizenzhinweise und zehn Entwicklungsdokumente. Die Nachweismatrix war eine CSV mit 13 Spalten. Es gab darin keine formalen UC-, ADR- oder TEST-Register. Zehn H-Fragen, acht Meilensteine, Entwicklervorschläge und beobachtete Codepfade waren keine zehn bestätigten Architekturentscheidungen.

Bei der privaten Bestandsprüfung stimmten 23 von 23 Manifestpositionen der Übergabe nach Größe und SHA-256. Die Entwicklungsstände 0.8.0 und 0.9.0 wurden mit dem aktuellen Stand verglichen. Alle ihre öffentlichen Pfade haben nach der Umbenennung eine Entsprechung. Der frühere reine Simulationsstart sowie alte Installations- und Freigabeangaben gelten nur für den bezeichneten Stand. Der separate OBSERVE-Einstieg und die spätere Recorder-Auswahl sind im heutigen Vertrag berücksichtigt. Historische Standortdaten, Quellarchive, Ausführungsprotokolle und Arbeitskopien sind kein Teil des Exports.

## Übernahmeregeln

1. Original-IDs, Herkunft, Kapitel und AT-Zuordnungen aus den strukturierten Angaben mit Anhang A und der bisherigen Matrix abgleichen. Nur fachlich verallgemeinerte Inhalte in die Quelldokumente aufnehmen.
2. Zusammengesetzte Datensätze mit eigener Prüfverantwortung aufteilen. Bei einer Gruppe bleibt der Schlüssel als stabiler Bezug bestehen. Bei Ablösung nennt das Feld `successors` die weiterführenden Regeln. Eine Sammelprüfung überträgt keinen direkten Nachweis auf jedes Kind.
3. Prüfaufbau und Ergebnis der 37 Szenarien getrennt führen. Die 208 ursprünglichen und 89 zusätzlichen AT-Kanten bleiben unterscheidbar. Die 229 historischen Einträge zu Teilprüfungen sind Fundstellen. Alle 208 früheren Gesamtstatus lauteten „offen“.
4. Der Befehl `migrate` verbindet die redigierten Quellen mit der eingefrorenen [Ausgangsmatrix](register/ausgang.csv). Er rekonstruiert die [alte CSV](../entwicklung/traceability.csv) bytegetreu und erzeugt das [Migrationsregister](generiert/migration.json) sowie alle aktuellen Sichten. Die redaktionelle Auslegung bleibt in den Fachdateien erhalten. Private Texte werden weder nachgeladen noch automatisch übernommen.
5. Als Vergleich dienen die ID-Mengen und Prüfkanten, die vorherigen Pfade und Überschriften, die Sammlung der Testfälle sowie die unveränderten Produktdateien. Ein häufiger Fall ist eine frühere Teilprüfung für virtuelle Aktoren. Sie kann eine Aussage über den simulierten Ablauf belegen, jedoch keine Abnahme am Gebäude.

## Maßstab für den Abschluss

Der Ausgangsstand enthielt 420 Python-Testdefinitionen in 43 Dateien mit 504 gesammelten Fällen sowie zehn Panel- und fünf HA-Browsertests. Die werkzeugeigenen Tests werden im neuen Bestand gesondert geführt. Der [Nachweisindex](generiert/nachweismatrix.md) führt auch die Verfahren außerhalb dieser beiden Test-Runner auf. Die [Lückenliste](generiert/luecken.md) zählt Kriterien nach Nachweisart. Die Sicht ist eine statische Zuordnung und kein Testprotokoll.

Die im Ursprung als Freigabeziele formulierten Regeln bleiben prüfbar, auch wenn sie in der aktuellen Betriebsart nicht ausführbar sind. Für rein externe Vorgaben bleibt das Symbolfeld gegebenenfalls leer. Unbekannte Grenzwerte lassen sich nur fachlich klären.

## Bestand nach der Übernahme

Im ersten konsolidierten Stand führen die [46 Abschnittsnummern](generiert/gesamt.md#kapitel) zu den ursprünglichen Identitäten. Die 208 Schlüssel bestehen aus 192 weitergeführten Regeln, 13 Gruppen und drei abgelösten Einträgen. Dazu kommen 38 Teilregeln und neun aktuelle Produktzusagen. Damit sind 239 von 255 Einträgen einzeln zu bewerten. Der Vertrag verbindet 15 Anwendungsfälle, acht Entscheidungen und 37 ursprüngliche Prüfszenarien. Die 435 vorhandenen Testdefinitionen bleiben erhalten. Werkzeugtests kommen separat hinzu.

Die Migrationsprüfung vergleicht die hinterlegte Herkunft mit den Fachquellen und die bisherige Matrix mit ihrer Prüfsumme. Die inhaltliche Übertragung und die Geltung einer Regel erfordern weiterhin eine fachliche Prüfung. Eine unveränderte Prüfsumme belegt nur die Identität des verglichenen Inhalts.
