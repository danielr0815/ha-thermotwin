# Komfort, Zeitpläne und Lüftung

Diese Datei dokumentiert die Anforderungen des Zielvertrags 1.1. Die Abnahmekriterien beschreiben die vorgesehenen Nachweise für diesen Zielstand.

## SCH-01 · Wiederverwendbare Raumprogramme

```yaml
area: COM
chapter: 6
origin: U
scope: Wochenplanverwaltung
status: Zielvertrag
```

Der Nutzer MUSS beliebig viele benannte Programme anlegen, kopieren, bearbeiten und löschen können. Pro Raum wird genau ein aktives Programm ausgewählt. Programme können von mehreren Räumen verwendet werden. Eine Änderung zeigt alle betroffenen Räume vor dem Speichern an.

**Abnahme** Ein benanntes Programm wird erstellt, kopiert, bearbeitet und gelöscht. Pro Raum bleibt genau ein Programm aktiv. Vor Speicherung einer gemeinsam genutzten Vorlage zeigt der Editor alle betroffenen Räume.

## SCH-02 · Schema eines Programmpunkts

```yaml
area: COM
chapter: 6
origin: U
scope: Programmschema
status: Zielvertrag
```

Ein Programmpunkt enthält id, weekdays, local_time, nominal_c, minimum_offset_k und maximum_offset_k. Wochentage sind Montag bis Sonntag und die Punktezahl ist fachlich nicht begrenzt. COM-01 definiert Einheiten, Offsetvalidierung und die Berechnung der Grenzen.

**Abnahme** Der Export enthält ID, einen oder mehrere gültige Wochentage, lokale Uhrzeit, Nominal und beide Offsetfelder. Viele über die Wochenprogramme verteilte Punkte bleiben vollständig erhalten. Die Ableitung und Einheiten werden unter COM-01 geprüft.

## SCH-03 · Validierung der Programmpunkte

```yaml
area: COM
chapter: 6
origin: S
scope: Programmeditor und API
status: Zielvertrag
```

Negative oder nicht endliche Offsets sind ungültig. Abgeleitete Grenzen müssen zur konfigurierten Raumtemperaturspanne passen. Nominaländerungen verschieben beide Grenzen bei unveränderten Offsets. Doppelte Zeitpunkte je Wochentag werden zurückgewiesen. Schema-Migration und Ersatzwerte stehen in Kapitel 38 und 42.

**Abnahme** Negativer oder nicht endlicher Offset, doppelte lokale Zeit am gleichen Wochentag und unzulässige Raumtemperatur werden einzeln abgewiesen. Eine Nominaländerung verschiebt beide berechneten Grenzen um denselben Betrag.

## SCH-04 · Zyklischer Wochenplan

```yaml
area: COM
chapter: 6
origin: S
scope: Auswertung lokaler Programmpunkte
status: Zielvertrag
```

Zeitpunkte definieren stückweise konstante Nominalwerte und Offsets. Sie gelten bis zum nächsten Punkt der zyklischen Woche. Vor dem ersten Punkt gilt der letzte Punkt der Vorwoche. Mindestens ein Punkt je Programm ist erforderlich. Das Ende eines höheren Abschnitts wird beim vorausschauenden Auslaufen berücksichtigt.

**Abnahme** Vor dem ersten Montagspunkt gilt der letzte Vorwochenpunkt. Bei einem Wechselzeitpunkt tritt der neue Wert unmittelbar ein. Ein leeres Programm ist ungültig und der Planer kennt das Ende eines höheren Abschnitts.

## SCH-05 · Vorheizen und Nominalfrist

```yaml
area: COM
chapter: 6
origin: U
scope: Geplanter Komfortanstieg
status: Zielvertrag
```

Zum Beginn eines höheren Komfortabschnitts muss der Regler mindestens T_min anstreben und dafür vorheizen. Anschließend ist T_nom innerhalb der konfigurierten Erholungsfrist das Ziel. T_min allein ist keine dauerhafte nominale Zielerfüllung. Bei verspäteter Aktivierung oder fehlender Heizfähigkeit wird die erreichbare Zeit angezeigt (Kapitel 38).

**Abnahme** Simulation mit trägem Boden weist Vorheizen auf das Minimum zur Startzeit und das Nominalziel innerhalb der Frist aus. Verbleib beim Minimum wird als Nominalverfehlung erkannt. Bei verspäteter Aktivierung oder zu schwacher Heizung erscheint die erreichbare Zeit.

## SCH-06 · Sofortige Zielaktualisierung

```yaml
area: COM
chapter: 6
origin: S
scope: Programmwechsel im laufenden Betrieb
status: Zielvertrag
```

Programmwechsel und gültige Änderungen werden sofort in die Zielplanung übernommen. Physische Befehle erfolgen nach den hydraulischen Sequenzregeln. Betriebsgrenzen können jederzeit unterbrechen. Ein Programmwechsel setzt gelernte Gebäudeparameter nicht zurück.

**Abnahme** Nach Änderung steht das neue Ziel in der nächsten Planungsanfrage. Ein aktiver Vorgang hält seine zulässige Übergangsstelle ein und ein Sicherheitsereignis kann ihn sofort unterbrechen. Modellparameter bleiben erhalten.

## SCH-07 · Wochenvorschau und atomare Speicherung

```yaml
area: COM
chapter: 6
origin: S
scope: Programmeditor
status: Zielvertrag
```

Der Editor zeigt mindestens sieben Tage mit Nominalwert, beiden Offsets und abgeleiteten Grenzen sowie wirksame Ausnahmen, Zielerreichungsfrist und Auslaufphase. Eingaben werden atomar und versioniert gespeichert. Absolut dargestellte Grenzen sind berechnet. Gespeichert werden Nominalwert und Offsets.

**Abnahme** Sieben Tage zeigen Nominal, Offsets, berechnete Grenzen, Ausnahmen, Frist und Auslauf. Ein unterbrochener Speichervorgang hinterlässt die vorige Version. Der Export enthält gespeicherte Nominalwerte und Offsets.

## TIM-01 · Zeitzone und UTC-Zeitpunkte

```yaml
area: COM
chapter: 7
origin: S
scope: Installationszeit und Ereignisspeicher
status: Zielvertrag
```

Programme verwenden die IANA-Zeitzone der Installation. Speicherung von Ereignissen und Ausnahmen erfolgt als UTC-Zeitpunkt plus Herkunftszeitzone. Unterschiedliche Zeitzonen dürfen nicht still vermischt werden.

**Abnahme** Ein Test mit zwei IANA-Zeitzonen löst dasselbe lokale Wochenprogramm zu unterschiedlichen UTC-Zeiten auf. Exportierte Ereignisse und Ausnahmen führen UTC-Zeitpunkt und Herkunftszeitzone.

## TIM-02 · Zeitumstellung im Wochenplan

```yaml
area: COM
chapter: 7
origin: S
scope: Fehlende und doppelte Ortszeiten
status: Zielvertrag
```

Bei der Umstellung auf Sommerzeit werden übersprungene Programmpunkte zum ersten gültigen Zeitpunkt nach der Lücke ausgewertet. Der zuletzt wirksame Punkt entscheidet. Bei doppelter Herbststunde wird der Zustand aus lokaler Uhrzeit bestimmt. Nach Rücksprung kann das frühere Zeitband erneut gelten. Es wird kein zusätzlicher Heizimpuls allein durch ein doppeltes Uhrzeitereignis ausgelöst.

**Abnahme** Bei Vorwärtssprung entscheidet der zuletzt wirksame übersprungene Punkt. Die wiederholte Stunde wertet das erneut erreichte Zeitband aus und löst durch bloße Wiederholung keinen zusätzlichen Heizimpuls aus.

## OVR-01 · Zeitlich begrenzte Raum-Ausnahmen

```yaml
area: COM
chapter: 7
origin: S
scope: Erstellung von Komfortausnahmen
status: Zielvertrag
```

Ausnahmen enthalten id, room_ids, starts_at, ends_at, raumbezogenen nominal_c beziehungsweise nominal_delta_k, minimum_offset_k, maximum_offset_k, priority und reason. Partyprofile erhöhen den Zielwert raumabhängig bis zur Endzeit. Ein Endzeitpunkt ist erforderlich. Details zur Basis und Auslaufphase stehen in Kapitel 38.

**Abnahme** Export einer Mehrraumausnahme enthält ID, Räume, Start, Ende, raumbezogene Nominalwerte oder Aufschläge, beide Offsets, Priorität und Grund. Ohne Endzeit wird der Antrag abgewiesen.

## OVR-02 · Vorrangfolge wirksamer Ziele

```yaml
area: COM
chapter: 7
origin: S
scope: Komfortauflösung und Lüftung
status: Zielvertrag
```

Reihenfolge: Anlagenlimits und obere Regelgrenze, Betriebsfreigabe, Raum-Ausnahme, Raumprogramm, optionale Präsenzanpassung. Langlüftung senkt den daraus bestimmten Nominalwert zusätzlich ab. Kurzlüftung ändert keine Heizanforderung wegen des Lüftens. Eine Party umgeht weder obere Grenzen noch Langlüftungsabsenkung.

**Abnahme** Ein Kombinationsfall mit Anlagensperre, oberer Grenze, fehlender Freigabe, Ausnahme, Programm, Präsenz und Lüftung prüft die Rangfolge. Langlüftung senkt auch ein Partyziel ab. Kurzlüftung ändert die Heizanforderung wegen des Fensters nicht.

## OVR-03 · Konkurrierende Ausnahmen

```yaml
area: COM
chapter: 7
origin: S
scope: Auflösung überlappender Zeiträume
status: Zielvertrag
```

Bei zeitlich überlappenden Ausnahmen gewinnt die höhere numerische Priorität, bei Gleichstand die zuletzt gespeicherte Revision. Die Oberfläche zeigt aktive und verdrängte Ausnahmen. Nach Ende wird der aktuell regulär gültige Plan berechnet, nicht ein alter Sollwert wiederhergestellt.

**Abnahme** Höchste Priorität gewinnt, bei Gleichstand die letzte Revision. UI zeigt aktive und verdrängte Ausnahme und nach deren Ende den inzwischen geänderten Regelplan.

## OVR-04 · Persistente Ausnahmen

```yaml
area: COM
chapter: 7
origin: S
scope: Ausnahmeende und gespeicherte Wärme
status: Zielvertrag
```

Ausnahmen überstehen einen Neustart mit dem ursprünglichen Start, Ende und der ursprünglichen Priorität. Die Intervallgrenzen und die Zulässigkeit des Auslaufens folgen COM-06 und COM-05. Nominallast am Partyende und verbleibende Wärmespeicher werden nach diesen Regeln aufgelöst.

**Abnahme** Eine aktive Ausnahme behält nach Neustart ID, Start, Ende und Priorität. Zeitliche Wirkung, Auslauf und Ende separat gemäß COM-05 und COM-06 prüfen.

## OCC-01 · Opt-in für Präsenzabsenkung

```yaml
area: COM
chapter: 7
origin: S
scope: Anwesenheit und Benutzerkomfort
status: Zielvertrag
```

Präsenz ändert standardmäßig keine vom Nutzer gesetzten Komfortgrenzen. Eine separat aktivierbare Präsenzoption darf innerhalb eines vom Nutzer vorgegebenen Abwesenheitsbandes absenken. Negatives Präsenzsignal allein darf weder einen Schlafplan noch eine aktive Ausnahme beenden.

**Abnahme** Negatives Präsenzsignal lässt Standardband, Schlafplan und aktive Ausnahme unverändert. Aktivierte Präsenzoption verwendet ausschließlich das konfigurierte Abwesenheitsband.

## OCC-02 · Unerwartete Rückkehr

```yaml
area: COM
chapter: 7
origin: S
scope: Präsenzmeldung und Komfortprognose
status: Zielvertrag
```

Anwesenheit kann eine frühere Rückkehr melden, aber nicht rückwirkend Vorheizzeit schaffen. Das System zeigt dann die geschätzte Zeit bis zum Komfortband an. Unbekannte Präsenz wird nicht als Abwesenheit behandelt.

**Abnahme** Eine frühere Rückkehr aktualisiert die Erreichungsprognose ab Empfangszeit. Ein unbekanntes Signal aktiviert kein Abwesenheitsband.

## AIR-01 · Empfehlung und tatsächliche Öffnung

```yaml
area: COM
chapter: 22
origin: S
scope: Lüftungsassistenz
status: Zielvertrag
```

Manuelles Lüften wird durch Empfehlungen unterstützt. Beobachtete Öffnung, Bewohnerbestätigung und gelernte Ereigniswahrscheinlichkeit sind verschiedene Daten. Wahrscheinliche Lüftung darf mit begrenztem Gewicht in die Energieplanung eingehen, startet aber weder einen Fenstertimer noch eine reale Sollwertabsenkung (Kapitel 41).

**Abnahme** Ignorierte Empfehlung oder hohe Öffnungswahrscheinlichkeit startet keinen Timer und keine Absenkung. Bestätigung, Sensormeldung und Wahrscheinlichkeitswert sind getrennt gespeichert. Vorgriff folgt seinem Budget.

## AIR-02 · Kanalabhängige Luftqualitätshinweise

```yaml
area: COM
chapter: 22
origin: S
scope: CO₂, Feuchte, Temperatur und Partikel
status: Zielvertrag
```

Empfehlungen berücksichtigen verfügbare CO₂-, Feuchte-, Temperatur- und Partikeldaten getrennt. Grenzwerte und Zielbereiche sind benannte Nutzer-/Standortparameter mit Hysterese und Mindestdauer. Bei fehlendem Kanal wird nur die davon abhängige Bewertung ausgelassen.

**Abnahme** Für jeden vorhandenen Kanal werden Ziel, Hysterese und Mindestdauer berücksichtigt. Entfernen eines Kanals blendet nur die abhängige Bewertung aus.

## AIR-03 · Vergleich des Feuchtegehalts

```yaml
area: COM
chapter: 22
origin: S
scope: Empfehlung zum Trocknungspotenzial
status: Zielvertrag
```

Für Feuchtevergleiche werden innen und außen temperaturabhängige Feuchtegrößen berechnet, vorzugsweise Feuchteverhältnis bei bekanntem/angenommenem Druck oder konsistente absolute Feuchte. Relative Feuchte innen und außen darf nicht direkt als Trocknungspotenzial verglichen werden. Annahmen zum Luftdruck werden dokumentiert.

**Abnahme** Bei außen höherer relativer, aber niedrigerer absoluter Feuchte ergibt sich mit konsistentem Verfahren korrektes Trocknungspotenzial. Verwendete Druckannahmen sind dokumentiert.

## AIR-04 · Referenz auf Kurzlüftungsregeln

```yaml
area: COM
chapter: 22
origin: U
scope: Historische Lüftungsanforderung
status: abgelöst
successors: [VNT-01, VNT-02, VNT-03]
```

Die Verpflichtungen zum bestätigten Episodenstart, zur beim Beginn gespeicherten Schwelle und zum Ausbleiben einer lüftungsbedingten Absenkung, Abschaltung oder Mehrheizung stehen in VNT-01 bis VNT-03.

**Abnahme** AT-28 ausführen und Kurzlüftungspflichten aus VNT-01, VNT-02 und VNT-03 einzeln prüfen.

## AIR-05 · Referenz auf Langlüftungsregeln

```yaml
area: COM
chapter: 22
origin: U
scope: Historische Lüftungsanforderung
status: abgelöst
successors: [VNT-02, VNT-04]
```

Die Verpflichtungen zur relativen Absenkung bei Langlüftung und zur abschnittsbezogenen Wirkung im Raumgraphen stehen in VNT-04 und VNT-02.

**Abnahme** AT-29 ausführen. Die Langlüftungsabsenkung aus VNT-04 und ihre Begrenzung auf den Raum mit eigener Fensterepisode aus VNT-02 prüfen.

## AIR-06 · Referenz auf die Lüftungserholung

```yaml
area: COM
chapter: 22
origin: S
scope: Historische Lüftungsanforderung
status: abgelöst
successors: [VNT-04, VNT-05, VNT-06]
```

Die Verpflichtungen zur Erholung nach bestätigtem Fensterschluss, zum erneut aufgelösten Regelplan und zur getrennten Auswertung stehen in VNT-04 bis VNT-06.

**Abnahme** AT-29 ausführen. Begrenzung aufgestauter Anforderungen, Erholung und getrennte Auswertung gemäß VNT-04, VNT-05 und VNT-06 prüfen.

## AIR-07 · Voraussetzungen quantitativer Luftwechselmodelle

```yaml
area: COM
chapter: 22
origin: S
scope: CO₂- und Feuchtebilanz
status: Zielvertrag
```

Ein CO₂-/Feuchte-Luftwechselmodell benötigt Raumvolumen und begrenzte Quellen. Es berücksichtigt Luftaustausch mit Nachbarräumen. Reine CO₂-Abnahme beweist keine Außenlüftung. Fehlen Volumen oder Daten, wird die quantitative Berechnung deaktiviert und eine empirische Temperaturreaktion verwendet. Querlüftungsdetails stehen in Kapitel 40.

**Abnahme** Eine CO₂-Umverteilung zwischen Räumen wird nicht als Außenluftwechsel ausgegeben. Ohne Volumen oder hinreichende Daten bleibt nur die empirische Temperaturreaktion. Ein quantitatives Modell enthält die eingegrenzten Quellen.

## AIR-08 · Aussagegrenzen von Luftqualitätssensoren

```yaml
area: COM
chapter: 22
origin: S
scope: VOC, Partikel und Oberflächentemperatur
status: Zielvertrag
```

VOC-Indexwerte verschiedener Geräte sind nicht austauschbar. Ohne Außen-Partikelmessung wird nicht behauptet, dass Außenluft die PM-Werte verbessert. Keine Gesundheits- oder Schimmelfreiheitsgarantie aus Raumluftmessungen. Fehlende Oberflächentemperaturen begrenzen Feuchterisikobewertung.

**Abnahme** Verschiedene VOC-Indizes werden gerätebezogen geführt. Fehlende Außen-PM verhindert eine PM-Verbesserungsbehauptung. Ohne Oberflächentemperatur weist die Ansicht begrenzte Feuchterisikobewertung aus.

## AIR-09 · Gültigkeit und Ruhezeiten von Hinweisen

```yaml
area: COM
chapter: 22
origin: S
scope: Benachrichtigungskanal für Lüftung
status: Zielvertrag
```

Benachrichtigungen erhalten Grund, betroffenen Raum, empfohlenen nächsten Schritt und Gültigkeit. Standard-Sperrzeit für gleichartige Hinweise ist 30 Minuten. Kritische Ereignisse können sie durchbrechen. Zustellkanal und Ruhezeiten werden vom Nutzer eingerichtet.

**Abnahme** Ein Hinweis enthält Grund, Raum, Handlung und Gültigkeit. Ein regulärer gleichartiger Hinweis wird vor Ablauf von 30 min unterdrückt. Kritische Ereignisse können das Intervall durchbrechen. Kanal und Ruhezeit sind konfigurierbar.

## COM-01 · Einheitliche Ableitung des Komfortbands

```yaml
area: COM
chapter: 38
origin: U
scope: Schema, API, Oberfläche und Regelung
status: Zielvertrag
```

Das Schema speichert T_nom in °C sowie δ_min und δ_max in K, beide ≥ 0. Es gilt T_min = T_nom − δ_min und T_max = T_nom + δ_max. API, Oberfläche, Planer und Fallback verwenden dieselbe Berechnung.

**Abnahme** Für 21 °C und 0,7/0,4 K zeigen API, Oberfläche, Planer und Fallback dieselben Grenzen 20,3 und 21,4 °C. Negative Offsets werden abgewiesen.

## COM-02 · Verbindliche Nominalfrist nach Komfortanstieg

```yaml
area: COM
chapter: 38
origin: S
scope: Zielerreichung und reguläres Halten
status: Zielvertrag
```

Bei einem geplanten Anstieg ist T_min zum Starttermin die Mindestanforderung. Danach muss T_nom innerhalb nominal_recovery_time_s erreicht werden. Standard 7200 s mit nominal_tolerance_k = 0,2 K. Im regulären Halten gilt mindestens max(T_min, T_nom − Toleranz). Unveränderte Sollwerte, neue Planungen oder Neustarts setzen die Frist nicht zurück. Unerreichbarkeit wird mit Ursache und neuer Prognose ausgewiesen.

**Abnahme** Zum Start prüft der Regler das Minimum, bei Standardfrist nach 7200 s die Erreichung innerhalb 0,2 K. Replan und Neustart verlängern die Frist nicht. Nicht erreichbares Ziel hat Grund und aktualisierte Prognose.

## COM-03 · Obergrenze einschließlich Nachwärme

```yaml
area: COM
chapter: 38
origin: S
scope: Planfreigabe und gemessene Überschreitung
status: Zielvertrag
```

T_max ist eine harte Grenze für zulässige Heizpläne einschließlich Nachwärme und geprüfter Unsicherheit. Gemessene Überschreitungen lösen Unterdrückung zusätzlicher Wärme aus. Fremdwärme, Modellfehler und plötzliche Zielabsenkung können dennoch Überschreitungen verursachen. Diese bleiben sichtbar und werden nach Ursache bewertet. Ein reines Heizsystem darf keine sofortige Abkühlung versprechen.

**Abnahme** Ein Kandidat mit Überschreitung im konservativen Nachwärmeszenario wird verworfen. Ein injizierter externer Überschwinger wirkt als Sperre zusätzlicher Wärme und bleibt mit Ursache sichtbar.

## COM-04 · Aufgelöste Partyziele

```yaml
area: COM
chapter: 38
origin: S
scope: Raumbezogene Aufschläge und Vorschau
status: Zielvertrag
```

Eine Party enthält je Raum einen höheren Nominalwert oder einen positiven Aufschlag. Aufschläge werden beim Aktivieren einmal gegen den dann gültigen Basisplan aufgelöst und bis zum Ende konstant gehalten. Beide Werte bleiben im Protokoll. Fehlende Offsets erben die aufgelösten Raumwerte. Nach Ende gilt der inzwischen aktuelle Basisplan. Die Vorschau zeigt Konflikte bereits beim Anlegen.

**Abnahme** Aufschläge werden je Raum beim Start aus dem Basisplan aufgelöst. Mitten in der Ausnahme ändert sich nur der Basisplan, der fixierte Partywert bleibt. Ende übernimmt aktuellen Plan. Vorschau zeigt Konflikte und Protokoll beide Werte.

## COM-05 · Vorausschauendes Auslaufen

```yaml
area: COM
chapter: 38
origin: U
scope: Anstehender niedrigerer Zielabschnitt
status: Zielvertrag
```

Vor einem bekannten niedrigeren Folgeabschnitt darf innerhalb coast_max_s, Standard 7200 s, vorausschauend bis T_min ausgelaufen werden. Das ist nach erreichter Nominaltemperatur zulässig. Bei sehr kurzer Ausnahme auch dann, wenn deren Nachheizung erst nach dem Ende nutzen würde. Dieser Sonderfall wird als verkürzter Komfortauftrag angezeigt. Am Partyende ist kein erneutes Aufheizen auf T_nom erforderlich.

**Abnahme** Nach Nominalerreichung kann ab 7200 s vor dem Ende bis T_min ausgelaufen werden. Bei einer sehr kurzen Ausnahme wird verspätet wirksame Nachheizung als verkürzter Komfortauftrag ausgewiesen. Am Ende entsteht kein erneuter Nominalauftrag.

## COM-06 · Grenzsprung und Migration absoluter Bänder

```yaml
area: COM
chapter: 38
origin: S
scope: Komfortübergang und Datenmigration
status: Gruppe
```

Die Verpflichtungen sind in REQ-COM-0100, REQ-COM-0101, REQ-COM-0102 einzeln beschrieben.

**Abnahme** Die Einzelabnahmen von REQ-COM-0100, REQ-COM-0101, REQ-COM-0102 sind erforderlich.

## REQ-COM-0100 · Rechtsseitiger Programm- und Ausnahmewechsel

```yaml
area: COM
chapter: 38
origin: S
scope: Komfortübergang und Datenmigration
status: Zielvertrag
parent: COM-06
```

Programmpunkte gelten ab ihrem Zeitpunkt. Ausnahmen sind im halboffenen Intervall [start, end) wirksam.

**Abnahme** Ein Abtastwert unmittelbar vor, genau an und unmittelbar nach jeder Grenze erhält die definierte Programm- beziehungsweise Ausnahmerevision.

## REQ-COM-0101 · Passiver Übergang bei widersprüchlichen Grenzen

```yaml
area: COM
chapter: 38
origin: S
scope: Komfortübergang und Datenmigration
status: Zielvertrag
parent: COM-06
```

Liegt die bisherige Untergrenze über dem neuen Maximum, unterbleibt planbares Weiterheizen. Die Zeit bis zur passiven Abkühlung wird ausgewiesen.

**Abnahme** Ein Test mit überlappungsfreien Bändern erzeugt nach dem Übergang keinen aufladenden Heizschritt und zeigt die errechnete Abkühlzeit.

## REQ-COM-0102 · Atomare Migration absoluter Komfortgrenzen

```yaml
area: COM
chapter: 38
origin: S
scope: Komfortübergang und Datenmigration
status: Zielvertrag
parent: COM-06
```

Schema 1 wird mit δ_min = nominal − minimum und δ_max = maximum − nominal atomar migriert. Ungültige Bestandswerte werden vor Überschreiben abgefangen.

**Abnahme** Ein gültiger Datensatz liefert dieselben drei Temperaturwerte und neue relative Offsets. Bei einem ungültigen alten Band bleibt die Originalrevision erhalten und für Nutzung gesperrt.

## VNT-01 · Raumweise Fensterepisode

```yaml
area: COM
chapter: 39
origin: U
scope: Bestätigte Kontaktflanken und Zeitgrenze
status: Zielvertrag
```

Zustände je Raum: GESCHLOSSEN, KURZLÜFTUNG, LANGLÜFTUNG, ERHOLUNG und UNBEKANNT. Die erste bestätigte Öffnung startet eine Episode am Zeitstempel der ursprünglichen Flanke. Weitere offene Fenster verlängern dieselbe Episode. Ende erst nach bestätigtem Schließen aller Raumfenster. grace_s wird beim Start gespeichert. Standard 1200 s. Bis einschließlich dieser Dauer bleibt Kurzlüftung, erst danach Langlüftung.

**Abnahme** Die erste bestätigte Öffnung verwendet Originalflankenzeit und gespeicherte grace_s. Überlappende Fenster ergeben nur eine Episode. Bis einschließlich 1200 s gilt der Kurzstatus. Ende erfordert bestätigtes Schließen aller Fenster.

## VNT-02 · Schattenverlauf bei Kurzlüftung

```yaml
area: COM
chapter: 39
origin: S
scope: Planung und Fallback bei Fenstereinfluss
status: Gruppe
```

Die Verpflichtungen sind in REQ-COM-0103, REQ-COM-0104, REQ-COM-0105 einzeln beschrieben.

**Abnahme** Die Einzelabnahmen von REQ-COM-0103, REQ-COM-0104, REQ-COM-0105 sind erforderlich.

## REQ-COM-0103 · Heizanforderung ohne Kurzlüftungseinfluss

```yaml
area: COM
chapter: 39
origin: S
scope: Planung und Fallback bei Fenstereinfluss
status: Zielvertrag
parent: VNT-02
```

Kurzlüftung ändert bedingt durch Fenster oder Temperaturabfall weder Abschaltung noch Absenkung noch kompensierende Beheizung. Reguläre Programmwechsel, bereits geplante Flanken und obere Schutzgrenzen bleiben wirksam.

**Abnahme** Ein Gegenlauf ohne Lüftung ergibt bei gleichem Programm gleiche lüftungsunabhängige Anforderung. Die reale Temperatur oder Bodenwärme begrenzt sie weiter nach oben.

## REQ-COM-0104 · Schattenverlauf im Raumgraphen

```yaml
area: COM
chapter: 39
origin: S
scope: Planung und Fallback bei Fenstereinfluss
status: Zielvertrag
parent: VNT-02
```

Der Planer zweigt beim Episodenstart einen Verlauf ohne den Lüftungseinfluss ab. Er berücksichtigt darin auch den zugeordneten Lüftungsanteil verbundener Räume. Unabhängige Anforderungen wirken weiter. Langlüftungsabsenkung betrifft nur Räume mit eigener bestätigter Fensterepisode.

**Abnahme** Im synthetischen Raumgraphen löst das abkühlende Nachbarzimmer keinen lüftungsbedingten Mehrbedarf aus. Ein zugleich unabhängig eintretender Zielanstieg eines anderen Raums bleibt wirksam.

## REQ-COM-0105 · Kurzlüftungsbehandlung im lokalen Fallback

```yaml
area: COM
chapter: 39
origin: S
scope: Planung und Fallback bei Fenstereinfluss
status: Zielvertrag
parent: VNT-02
```

Ohne brauchbaren Modellverlauf hält die Integration während der Schonfrist den zuletzt gültigen Heizbedarf der betroffenen und konfigurierten offen verbundenen Räume. Bei einem regulären Programmwechsel berechnet die lokale Hysterese mit der Temperatur vom Episodenstart den Bedarf neu. Reale Obergrenzen und Anlagenlimits bleiben wirksam. Rohmessungen bleiben erhalten und bestätigtes Schließen startet begrenzte Erholung.

**Abnahme** Während eines FALLBACK-Replays bleiben der Fensterabfall in den Rohdaten und der Episodenstart für die Hysterese sichtbar. Programmwechsel, oberes Limit und Schließen haben jeweils die definierte Wirkung.

## VNT-03 · Entprellter Übergang bei Schließung

```yaml
area: COM
chapter: 39
origin: S
scope: Schwellengrenze, Wiederöffnung und Neustart
status: Gruppe
```

Die Verpflichtungen sind in REQ-COM-0106, REQ-COM-0107, REQ-COM-0108 einzeln beschrieben.

**Abnahme** Die Einzelabnahmen von REQ-COM-0106, REQ-COM-0107, REQ-COM-0108 sind erforderlich.

## REQ-COM-0106 · Schließentprellung an der letzten Flanke

```yaml
area: COM
chapter: 39
origin: S
scope: Schwellengrenze, Wiederöffnung und Neustart
status: Zielvertrag
parent: VNT-03
```

Schließentprellung beginnt an der letzten Schließflanke. Während einer noch unbestätigten Schließung pausiert der Wechsel zu Langlüftung. Schließflanke genau an der Schwelle mit späterer Bestätigung zählt als Kurzlüftung. Wiederöffnen während der Entprellung setzt die ursprüngliche Episode fort.

**Abnahme** Vier Replays prüfen letzte Schließflanke, noch offene Entprellung, bestätigte Schließflanke an der Schwelle und Wiederöffnung vor Bestätigung.

## REQ-COM-0107 · Neustart und unsichere Fensterhistorie

```yaml
area: COM
chapter: 39
origin: S
scope: Schwellengrenze, Wiederöffnung und Neustart
status: Zielvertrag
parent: VNT-03
```

Zeitstempel und Timer überstehen Neustarts. Nicht rekonstruierbare Zeitpunkte oder unbekannte Zustände werden als Unsicherheit behandelt.

**Abnahme** Ein Neustart setzt bei belegtem Start die Episode fort. Fehlender Startzeitpunkt ergibt Unbekannt ohne neu erfundenen Zeitstempel.

## REQ-COM-0108 · Konfigurierbare Entprellzeiten

```yaml
area: COM
chapter: 39
origin: S
scope: Schwellengrenze, Wiederöffnung und Neustart
status: Zielvertrag
parent: VNT-03
```

Die Standardwerte für Öffnungs- und Schließentprellung betragen 10 s bzw. 30 s und sind konfigurierbar.

**Abnahme** Flanken unterhalb der jeweiligen Zeit starten oder beenden keine bestätigte Episode. Eine Änderung der Werte verändert den Entprellzeitpunkt entsprechend.

## VNT-04 · Relative Absenkung bei Langlüftung

```yaml
area: COM
chapter: 39
origin: U
scope: Nominalwert, Frostschutz und Modelllernen
status: Zielvertrag
```

Bei Langlüftung gilt T_nom,eff = T_nom,aktuell − ventilation_setback_k, Standard 2 K, bei unveränderten Offsets. Konfigurierte Anlagen-/Frostgrenzen bleiben vorrangig. Es gibt keine automatische Vollabschaltung allein aufgrund dieser Regel. Lüftungsbedingt dürfen untere Komfortgrenzen unterschritten werden. Aufgestaute Heizanforderungen oder Integralfehler werden begrenzt. Das reale Modell lernt den Lüftungsverlust, ohne ihn zur dauerhaften Gebäudeundichtigkeit umzudeuten.

**Abnahme** Nach Überschreiten der Schwelle sinkt aktuelles Nominal standardmäßig um 2 K, Offsets bleiben gleich. Aus der Öffnung allein folgt keine Vollabschaltung. Frostgrenzen greifen und ein temperaturbedingter Unterlauf erzeugt keine unbegrenzte Stellschuld.

## VNT-05 · Begrenzte Erholung nach Lüftung

```yaml
area: COM
chapter: 39
origin: S
scope: Bestätigtes Schließen und verbleibende Restwärme
status: Zielvertrag
```

Nach dem Schließen entfällt nur die Lüftungsabsenkung. Der aktuell gültige Plan einschließlich bereits beendeter Party wird neu aufgelöst. Die Erholung nutzt verbliebene Boden-/Gebäudewärme und begrenzte Impulse. recovery_limit_s, Standard 7200 s, begrenzt die gesondert ausgewiesene Erholungsphase. Fortbestehende Unterschreitung danach ist ein offener Komfortmangel und kein unbegrenzter Lüftungsausschluss.

**Abnahme** Bei Schließen nach einer abgelaufenen Ausnahme gilt der aktuelle Regelplan. Impulse berücksichtigen gespeicherte Wärme. Eine nach 7200 s noch bestehende Unterschreitung erscheint als Komfortmangel.

## VNT-06 · Vollständige Lüftungsauswertung

```yaml
area: COM
chapter: 39
origin: S
scope: Replay, Komfortbericht und gemeinsame Pumpe
status: Zielvertrag
```

Rohmessungen und Lüftungsstürze bleiben erhalten. Auswertung trennt Lüftung, Erholung und regulären Komfort. Alle Zeiträume erscheinen im Bericht. Die Kurzlüftungsanforderung wird in einem Replay mit identischen sonstigen Eingaben gegen einen Verlauf ohne Lüftung verglichen. Eine gemeinsame Pumpe kann auf unabhängige Anforderungen anderer Räume reagieren. Die Regel verspricht keine unveränderliche globale Pumpenflanke.

**Abnahme** Bericht enthält gemessenen Verlauf, Lüftung, Erholung und regulären Komfort. Ein Gegenlauf isoliert kurzlüftungsbedingte Anforderung. Die Pumpe darf nachweislich auf unabhängigen Wärmebedarf anderer Räume reagieren.
