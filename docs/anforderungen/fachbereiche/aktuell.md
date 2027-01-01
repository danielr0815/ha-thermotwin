# Aktuelle Produktzusagen für OBSERVE, Installation und PILOT

## REQ-DAT-0001 · Recorder unabhängig vom Modell prüfen

```yaml
area: DAT
origin: SRC-0004
scope: Aktive lokale Messbindungen in OBSERVE
status: verbindlich
```

OBSERVE prüft beim Start und anschließend jede Minute je aktivem Messsignal den Recorder-Nachweis unabhängig von der Wahl eines Prognoseprofils. Wettervorhersagen gehören zum separaten Archiv.

**Abnahme** Bei unveränderten gültigen Bindungen bleiben die Zähler ohne Profil, mit Schema 1 und mit Schema 2 gleich. Ein Signal außerhalb des Profils wird mitgezählt. Eine gefilterte Entität oder ein Datensatz einer früheren Identität genügt nicht.

## REQ-DAT-0002 · Doppelte Messreihen verhindern

```yaml
area: DAT
origin: SRC-0004
scope: OBSERVE nach erfolgreicher Prüfung und bei Ausfall
status: verbindlich
```

Bei bestätigter Aufzeichnung hält ThermoTwin neue direkte Meldungen flüchtig. Fehlt der Nachweis, schreibt es die neuen Meldungen dieses Signals ins Journal.

**Abnahme** Nach Bestätigung wachsen Ereignis- und Abdeckungszeilen bei weiteren Meldungen nicht. Recorder deaktivieren und eine neue Meldung prüfen. Nach erfolgreicher Wiederprüfung endet das Mitschreiben. Start- und Wechselgrenzen separat betrachten.

## REQ-DAT-0003 · Messidentität beim Istabgleich beachten

```yaml
area: DAT
origin: SRC-0004
scope: Abgeschlossene Zielstunde in Schema 2
status: verbindlich
```

Eine Bestätigung erfordert direkte Beobachtungen oder frische Rohwerte der passenden Identität. Geschätzte Stundenmittel und überalterte Werte liefern keine Bestätigung.

**Abnahme** Bei Ersatz des Sensors oder ausschließlich geschätzter Historie bleibt der Istwert unbekannt. Eine nach der Zielstunde deaktivierte Bindung entwertet den vollständigen direkten Nachweis der früheren Version nicht.

## REQ-SAFE-0001 · Aktorzugriff in OBSERVE sperren

```yaml
area: SAFE
origin: SRC-0003
scope: Einrichtung, Betrieb und Neustart von OBSERVE
status: verbindlich
```

Die Beobachtung funktioniert ohne Komfortprogramm und darf weder Heizbefehle senden noch virtuelle Steuerfunktionen freischalten.

**Abnahme** Frischen Eintrag und Umstellung prüfen. Die Anzeige bestätigt passive Erfassung. Simulationsbefehle werden zurückgewiesen, es erfolgt kein Stellaufruf.

## REQ-PLN-0001 · Stundenprognosen paarweise bewerten

```yaml
area: PLN
origin: SRC-0004
scope: OBSERVE mit Prognoseprofil
status: verbindlich
```

Für eine Ausgabe zur Stundengrenze t sind die Zielmittel der Intervalle [t,t+1 h) und [t+2 h,t+3 h) getrennt auszuweisen und nach Abschluss um Messwert und absoluten Fehler zu ergänzen.

**Abnahme** Ausgabe um 12 Uhr ergibt 12–13 und 14–15 Uhr. Bei 20 °C Vorhersage und bestätigten 19,5 °C beträgt der Fehler 0,5 K. Ohne Bestätigung bleibt er offen.

## REQ-PLN-0002 · CO₂-Schwelle vorausschauend bewerten

```yaml
area: PLN
origin: SRC-0004
scope: Geschlossenes Fenster, je Prognosehorizont
status: verbindlich
```

Ab 1.500 ppm oder bei robust erwarteter Überschreitung innerhalb des jeweiligen Horizonts ist eine Lüftung anzunehmen.

**Abnahme** Genau an der Schwelle ist der Bedarf fällig. Bei erwarteter Überschreitung erst in zwei Stunden betrifft er nur den Dreistundenausblick. Ohne aktuelle Messung bleibt der Zeitpunkt unbekannt. Ein offenes Fenster erzeugt kein zweites Ereignis.

## REQ-PLN-0003 · Ausgaben zeitlich einfrieren

```yaml
area: PLN
origin: SRC-0004
scope: Stündliche Prognose und nachträgliche Auswertung
status: verbindlich
```

Nur vor der Stundengrenze verfügbare Eingaben dürfen die ausgegebene Prognose bestimmen. Der spätere Abgleich erhält Ausgabezeit, Profilfingerabdruck, Identität und Prognose.

**Abnahme** Eine verspätete Meldung und eine neue Profilrevision dürfen die frühere Ausgabe nicht verändern. Ausgefallene Ausgabezeitpunkte bleiben ohne rückwirkende Prognose.

## REQ-PLN-0004 · Luftwärmeverlust und Erwartungswert trennen

```yaml
area: PLN
origin: SRC-0004
scope: Passiver Ausblick mit Volumen V in m³ und effektivem Luftwechsel n
status: verbindlich
```

Je Horizont ist der bedingte Verlust als 0,336 × V × n × max(Innen- minus Außentemperatur in K, 0) Wh zu berechnen. Für den Erwartungswert gilt ANT-04.

**Abnahme** Bei 40 m³, einem Luftwechsel, 10 K und Wahrscheinlichkeit 0,5 erscheinen 134,4 Wh und 67,2 Wh. Ohne Volumen bleibt die Energie unbekannt. Bei wärmerer Außenluft beträgt der Verlust 0 Wh. Überlappende Horizonte werden nicht addiert.

## REQ-OPS-0001 · Passende Browsermodule laden

```yaml
area: OPS
origin: SRC-0003
scope: Aktualisierung einer bestehenden Installation
status: verbindlich
```

Beim nächsten Seitenaufruf nach dem Neustart müssen Prognosekarte, Panel und Planungsmodul aus dem Ressourcenpfad der installierten Version geladen werden.

**Abnahme** Mit zwischengespeicherter Vorversion aktualisieren und neu laden. Jedes Modul kommt aus dem aktuellen Versionspfad. Die Karte ist genau einmal registriert.

## REQ-PLN-0005 · Passiver Heizimpulsvergleich

```yaml
area: PLN
origin: SRC-0004
scope: Lokaler SHADOW-Vergleich je konfigurierter Luftzone in OBSERVE
status: verbindlich
```

Der Impulsvergleich muss für jede eigene Ventilgruppe die Wirkung von 15, 30, 60 und 120 Minuten gemeinsamer Vollanforderung von Pumpe und Ventil gegenüber einer Basis ohne neue eigene Anforderung als getrennte Modellschätzung ausweisen.

**Abnahme** Die Karte zeigt die Temperaturdifferenz in K und die erwartete Temperatur in °C für die Zielstunden 1, 3, 6, 12 und 24. Zwei Kreise am selben Ventil ergeben genau eine Alternative. Bei offenem Fenster, bereits laufender eigener Anforderung oder unzureichender Anforderungshistorie bleibt der Vergleich aus. Er erzeugt keine Sollwerte, Aktoraufträge oder vermeintlich gemessenen Prognosepaare.

## REQ-PLN-0006 · Passiver Tagesplan je Luftzone

```yaml
area: PLN
origin: SRC-0004
scope: OBSERVE mit optionalem Tagesprogramm im privaten SHADOW-Profil
status: verbindlich
```

Der passive Tagesplan muss für 24 folgende Stundenmittel die modellierten Heizintervalle und verbleibenden Abstände zum zeitabhängigen Temperaturband ausweisen.

**Abnahme** Im 15-Minuten-Raster sind vergangene Blöcke und bekannte Öffnungszeiten gesperrt. Unter Berücksichtigung der Bodennachwärme und einer quantifizierbaren CO₂-Lüftung wird zuerst das Minimum, dann der Nominalwert ab Frist geprüft. Auch ohne Lüftung entsteht im Stundenraster keine neue oder höhere Überschreitung des Maximums. Unbekannte Lüftung und unerfüllte Ziele sind erkennbar. Ein gesperrter Impulsvergleich sperrt den Plan. Bei fehlendem Programm bleibt der Abschnitt aus. Der Abruf verändert weder Prognosejournal noch Steuerung.

## REQ-PLN-0007 · Gemeinsame passive Pumpenplanung

```yaml
area: PLN
origin: SRC-0004
scope: OBSERVE mit optionalem SHADOW-Gesamtplan für eine gemeinsame Pumpe
status: verbindlich
```

Die gemeinsame Vorschau muss die Heizintervalle aller konfigurierten Zonen unter den vorgegebenen Parallelitäts- und Durchflussgrenzen zu einem passiven 24-Stunden-Pumpenplan zusammenführen.

**Abnahme** Gleichzeitige Intervalle zählen für die Pumpenzeit einmal, bei Gruppenwechsel ohne Pause entsteht kein Neustart. Unbekannte Gruppenflüsse zählen nie als null und sperren bei gesetztem Durchflusslimit die betroffene Gruppe. Die Bündelung erhöht kein stündliches Mindest- oder Nominaldefizit. Neue Wärme verstärkt bei gehaltener unbeheizter Basis ab Stunde 24 bis einschließlich Stunde 48 keine Überschreitung. Die Karte zeigt die gemeinsame Zeit, Parallelzeit, Starts, Durchflüsse und Nachlaufwirkung. Bei fehlendem Einzelplan oder nicht durchgängig belegter Pumpenruhe seit Stundenbeginn ist der Gesamtplan gesperrt. Der Bericht erzeugt keine neuen Messabfragen, Journaländerungen oder Aktoraufträge.

## REQ-PLN-0008 · Fortlaufende passive Neuplanung

```yaml
area: PLN
origin: SRC-0004
scope: OBSERVE mit ausdrücklich aktivierter SHADOW-Neuplanung
status: verbindlich
```

Der Bericht muss den gemeinsamen Testplan bei jedem Abruf aus dem zu diesem Zeitpunkt belegten Zustand neu berechnen können, auch bei laufender Heizanforderung.

**Abnahme** Abgeschlossene Heizstunden gehen über die thermischen Merkmale ein, seit Stundenbeginn beobachtete gemeinsame Pumpen- und Ventilanteile genau einmal über ihre zeitliche Wirkung. Keine frühere Alternative gilt als ausgeführt. Nur bereits verfügbare, eindeutig zugeordnete stündliche Wettervorhersagen verändern die Außenannahme. Fehlende Stunden, laufende Gruppen, Speicher und Lüftungsstatus sind erkennbar. Ein offenes Fenster sperrt die betroffene Zone bis zur Neubewertung. Nach Schließen und bei angekündigter Lüftung werden die Ziele erneut geprüft. Bei unbekannten Pflichtdaten entfällt der gemeinsame Vergleich. Er beginnt frühestens am nächsten vollständigen Viertelstundenblock und wahrt die gemeinsamen Grenzen einschließlich Nachwärme. Der Abruf verändert weder reguläre Prognosen noch Heizungszustand oder Wetterabonnement.

## REQ-PLN-0009 · Stabile passive Neuplanung

```yaml
area: PLN
origin: SRC-0004
scope: OBSERVE mit optionaler SHADOW-Stabilisierung
status: verbindlich
```

Der Bericht muss zur freien Neuplanung einen Vergleich mit gemeinsamen Ventilzeiten, Mindestlaufzeiten und Mindestpausen sowie einer begrenzten Beibehaltung der zuletzt vorgeschlagenen Gruppen anbieten.

**Abnahme** Im 15-Minuten-Raster unterschreiten neu begonnene Pumpen- und Ventilanforderungen die konfigurierten Lauf- und Pausenzeiten nicht. Bei bereits laufenden Anforderungen zählt deren belegte Dauer. Unvermeidbare vorzeitige Unterbrechungen bleiben sichtbar. Alle Gruppen verwenden dieselben Hubzeiten, behalten aber ihre eigenen Wärme- und Durchflussparameter. Während des Schließens noch durchströmte Wege zählen bei den hydraulischen und thermischen Grenzen mit. Die Beibehaltung eines Vorschlags für denselben nächsten Block darf kein erreichtes Stundenminimum verlieren, die konfigurierte Toleranz der Zielabweichungen nicht überschreiten und keine zusätzliche stündliche Überschreitung bis Stunde 48 verursachen. Ein Vorplan darf höchstens 15 Minuten alt sein und nur bei gleichem Profil genutzt werden. Das Ergebnis kennzeichnet den Vergleich, bleibt flüchtig und erzeugt weder Aktoraufrufe noch Mess- oder Prognoseeinträge.

## REQ-PLN-0010 · Erholung nach einer Lüftung

```yaml
area: PLN
origin: SRC-0004
scope: OBSERVE mit konfigurierter Erholungsfrist in der SHADOW-Stabilisierung
status: verbindlich
```

Der passive Plan muss eine vorübergehende lüftungsbedingte Unterschreitung vom verbleibenden Abstand zum Minimum am Ende der konfigurierten Erholungsfrist unterscheiden.

**Abnahme** Die Frist läuft ab dem belegten Schließen des letzten offenen Fensters einer Zone. Erneutes Öffnen hebt die alte Frist auf. Ein fehlender Kontaktnachweis gilt nicht als Schließen. Bei vorhergesagter Lüftung gilt eine bedingte Frist nur mit rechnerischer Schließzeit und quantifizierbarer Temperaturwirkung. Der Vergleich kennzeichnet die Grundlage. Er berücksichtigt nur einen belegbaren oder modellierten Abfall vor Fristende als vorübergehend. Frühere Defizite bleiben erkennbar. Zum Fristzeitpunkt gilt das dann wirksame Minimum. Der verbleibende Abstand in K wird auch bei unerreichbarem Ziel ausgewiesen. Eine Beibehaltung des Vorplans darf diesen Abstand nicht vergrößern. Laufzeit-, Fenster-, Hydraulik- und Obergrenzen gelten weiter. Ohne Frist bleibt die bisherige Rechnung erhalten.

## REQ-PLN-0011 · Bodenwärme vor erwarteter Lüftung

```yaml
area: PLN
origin: SRC-0004
scope: Passiver SHADOW-Vergleich mit Erholungsfrist und aktivierter Lüftungsvorschau
status: verbindlich
```

Der Vergleich muss die bereits berücksichtigte Bodenwärme und anrechenbare Wärme vor einer erwarteten Öffnung getrennt ausweisen und bei verbleibendem Defizit ein Vorziehen späterer Anforderungen prüfen.

**Abnahme** Die Speicherwirkung der abgeschlossenen Stunden ist in der Basis genau einmal enthalten. Eine vollständige Lüftungsschätzung in der Zukunft ergibt eine bedingte Frist ab der erwarteten Schließung. Der Vergleich weist den Abstand zum dann gültigen Minimum in K ohne und mit den vor der Öffnung eingeplanten Viertelstunden aus. Bei unklarer Dauer oder Temperaturwirkung wird keine Zusatzfrist unterstellt. Ein frühes Verschieben muss den bedingten Restabstand verringern, ohne das Stundenmaximum bei ausbleibender Lüftung zu verletzen. Eine bereits laufende Erholung bleibt geschützt. Die Anzeige trennt modellierte Wärme von einer gemessenen Kontaktänderung und löst keine Ansteuerung aus.

## REQ-PLN-0012 · Pumpenvergleich über eine Stunde

```yaml
area: PLN
origin: SRC-0004
scope: Passiver SHADOW-Vergleich mit aktivierter Stundenstabilisierung
status: verbindlich
```

Die Neuplanung muss die Pumpenbelegung der vier nächsten vollständigen Viertelstunden mit dem Vorschlag für dieselben absoluten Zeitblöcke vergleichen und vermeidbare Änderungen reduzieren.

**Abnahme** Ein gültiger Vorplan ist höchstens 15 Minuten alt und stammt aus demselben Profil mit denselben Messidentitäten. Auch beim Stundenwechsel ist jeder Block dem entsprechenden früheren Zeitpunkt zugeordnet. Die Zahl der Pumpenrevisionen über alle vier Blöcke darf durch die Auswahl gegenüber der aktuellen Ausgangsvariante mit demselben Vorplan nicht steigen. Lauf- und Pausenzeiten, Sperren, Hydraulik, Temperaturgrenzen und Erholungsfristen gelten weiterhin. Bei fehlendem Vergleich bleiben die neuen Belegungen sichtbar und der Vorplan als unbekannt gekennzeichnet. Die Rechnung setzt keine frühere Auswahl als ausgeführt voraus.

## REQ-PLN-0013 · Manuelles Lüften nach Fensterkontakt

```yaml
area: PLN
origin: SRC-0004
scope: Passiver SHADOW-Vergleich mit manuellem Lüften
status: verbindlich
```

Der stabilisierte Vorschlag muss bei manuellem Lüften die gemessenen Kontakte für Heizpausen und Erholungsfristen verwenden. Das Erreichen des CO₂-Richtwerts ist nur ein Hinweis.

**Abnahme** Bei sonst identischer Messlage und gleichem Vorplan darf ein früherer, späterer, fälliger oder fehlender CO₂-Hinweis die Pumpen- und Gruppenauswahl der nächsten Stunde nicht verändern. Auch der nächste Vergleich bleibt davon unbeeinflusst. Eine vorsorgliche Verschiebung außerhalb dieses Fensters erhöht weder die Minuten je Gruppe noch die Laufzeit oder Laufblockzahl der Pumpe. Eine erwartete Öffnung erzeugt keine eigene Anforderung. Der bedingte Vergleich rechnet für die angenommenen Lüftungsblöcke keine neue Wärme an. Die beobachtete Öffnung sperrt den Raum. Erst die bestätigte Schließung beginnt die Erholungsfrist.

## REQ-PLN-0014 · Geschätzte Messabschnitte im Heizplan

```yaml
area: PLN
origin: SRC-0004
scope: Passiver SHADOW-Vergleich in OBSERVE
status: verbindlich
```

SHADOW muss kurze, ausdrücklich als unbekannt oder nicht verfügbar gemeldete Ausfälle mit verwertbaren Werten derselben Bindung an beiden Rändern für die Modellrechnung überbrücken und Schätzungen kennzeichnen.

Getrennte Ausfallabschnitte nach abgebrochenen Starts dürfen bei Pumpenbefehlen, Ventilbefehlen, Fensterkontakten und Raumlufttemperaturen als ein Ausfall zählen, wenn der Recorder den Gesamtzeitraum als Ausfall mit gleichem gültigem Wert an beiden Rändern derselben Bindung belegt. Für Raumlufttemperaturen gilt die Frischeprüfung an beiden Rändern. Wertgleiche Live-Meldungen ohne durchgängige Erfassungsabdeckung sind damit vereinbar. Widersprüche oder überlappende Beobachtungen sperren die Zusammenfassung.

**Abnahme** Bei gleichen Befehlen oder Kontakten gilt bis einschließlich fünf Minuten der eingerahmte Zustand. Bis einschließlich 30 Minuten ist die Fortsetzung mit erhöhter Unsicherheit zulässig. Unterschiedliche Befehle wechseln in der Mitte, unterschiedliche Kontakte zählen während der Lücke als offen. Beide Fälle gelten auch bei kurzen Lücken als erhöht unsicher. Temperaturen werden zeitlinear geschätzt, Rohrtemperaturen nur bei belegtem, eingeschwungenem Fluss. Längere Ausfälle, Bindungswechsel und ein fehlender aktueller Rand bleiben ungefüllt. Diese Modellannahmen gelten auch für die Pumpenruhe und die bisherige Lauf- oder Pausendauer in der Planung. Für nicht mitgeplante Ventile muss die Schließzeit weiterhin lückenlos beobachtet sein. Die Anzeige nennt Anzahl, längste Dauer und Zahl der erhöht unsicheren Schätzungen. Recorder, Journal, Messabgleich, reale Fensterereignisse und Steuerung bleiben von der Rekonstruktion unberührt.

## REQ-PLN-0015 · Passive SHADOW-Diagnose im Hintergrund

```yaml
area: PLN
origin: SRC-0004
scope: OBSERVE-Diagnosesensoren in Home Assistant
status: verbindlich
```

OBSERVE muss den Status der konfigurierten Einzel- und Gesamtpläne einschließlich fortlaufender und stabilisierter Planung auch ohne geöffnetes Panel regelmäßig berechnen. Lesbare Diagnosesensoren stellen Planstatus, Blockiergründe, Fensterpause, Rechenzeitpunkt und Meldungs- und Ablauffristen der angebundenen Messsignale bereit. Das Entladen des Eintrags beendet die Aktualisierung und veröffentlicht keine begonnenen Ergebnisse mehr. Eine fehlgeschlagene Einrichtung hinterlässt keine aktiven Diagnoseaufgaben.

**Abnahme** Mit vollständigen Daten zeigen die vier konfigurierten Varianten ihren Status. Eine beobachtete Fensteröffnung erscheint als Fensterpause. Eine unveränderte Messmeldung aktualisiert ihren tatsächlichen Meldezeitpunkt und die berechnete Frist. Nach Fristüberschreitung wird das Signal als veraltet ausgewiesen. Rechenzeitpunkt, Messmeldezeitpunkte und primäre Blockiergründe sind als Sensorzustände für den HA-Verlaufs-CSV-Export verfügbar. Die Berechnung braucht keinen Panelabruf, legt keine zusätzlichen Prognoseausgaben an und ruft keine Stellbefehle auf.

## REQ-PLN-0016 · Gemessene Spreizung in der passiven Neuplanung

```yaml
area: PLN
origin: SRC-0004
scope: OBSERVE mit optionaler SHADOW-Neuplanung und Rücklaufauswertung
status: verbindlich
```

SHADOW muss bei eingeschalteter Rücklaufauswertung die bisher angesetzte Wärme im rollenden und im stabilisierten Plan auf den belegten Zeitabschnitten anhand des Rücklaufminimums und der gleichzeitigen Spreizung korrigieren.

**Abnahme** Ein nachgewiesener Einzelstart mit fallendem und anschließend ansteigendem Rücklauf ermöglicht nach der Einschwingzeit die Korrektur. Ein warmer ruhender Fühler, vor dem Start gemessene Werte, widersprüchliche Zeitfolgen, Rekonstruktionen, unklare Kreiszuordnungen, Teillast und Parallelbetrieb liefern dafür keinen Nachweis. Ohne geeignete Messung bleibt die bisherige Rechnung erhalten. Der Heizbeitrag geht genau einmal ein, auch bei Stundenwechsel und nach Abschalten. Die Anzeige trennt die aktuelle Beobachtung von der geschätzten Wärme der verwertbaren Abschnitte. Pflichtdaten, Schutzgrenzen, reguläre Prognosen, gespeicherte Messungen und die passive Betriebsgrenze bleiben unverändert.

## REQ-PLN-0017 · Restwärme beim beobachteten Einzelstart

```yaml
area: PLN
origin: SRC-0004
scope: OBSERVE mit optionalem SHADOW-Vergleich der Bodenwärme
status: verbindlich
```

SHADOW muss bei aktivierter experimenteller Speicherschätzung aus dem bestätigten Rücklaufminimum und der Raumluft bei Start je kalibriertem Kreis die geschätzte Restwärme mit der bereits angesetzten Vorwärme abgleichen und nur die noch wirksame Differenz in die passive Neuplanung übernehmen.

**Abnahme** Im rollenden und im stabilisierten Plan ergibt ein bestätigter Temperaturabstand nach Abzug der Kreisreferenz, multipliziert mit der angegebenen Kapazität in Wh/K, eine nichtnegative Schätzung in Wh. Gleicher Schätzwert und Modellvorrat lassen die Planung unverändert. Mehr und weniger Restwärme wirken mit entsprechendem Vorzeichen erst ab dem Abruf. Bei gestörtem Anlauf, ungeeigneter Startluft, Lüftung im Bezugsfenster, Identitätswechsel oder abgelaufener Beobachtung entsteht daraus kein zusätzlicher Beitrag. Die Karte kennzeichnet Schätzung, Bezugszeit, Vorwärme und Restdifferenz oder eine fehlende Schätzung. Der Vergleich lässt reguläre Prognosen, Datenhaltung und passive Betriebsgrenzen unverändert. Eine Verbesserung der Vorhersage ist gesondert nachzuweisen.

## REQ-PLN-0018 · Kaltstartreferenz aus früheren Einzelstarts

```yaml
area: PLN
origin: SRC-0004
scope: OBSERVE mit ausdrücklich aktiviertem Lernen für den SHADOW-Speichervergleich
status: verbindlich
```

SHADOW muss die Referenz der Restwärmeschätzung für einen Kreis ausschließlich aus dessen Profilwert und vor dem jeweiligen Start bekannten, eindeutig zugeordneten Kaltstarts ermitteln.

**Abnahme** Ohne geeignete Lernprobe gilt der feste Wert in K. Der stündliche Abgleich übernimmt einen bestätigten Einzelstart nach zwölf Stunden belegter Zonenruhe höchstens einmal. Erstmals nach dem Start gelernte Werte, fremde Kreise, wechselnde Messidentität, unsichere Vorruhe oder Lüftung im Bezugsfenster gehen für diesen Start nicht ein. Kurze bestätigte Unterbrechungen vor dem Anlauf erhalten vermindertes Gewicht. Beide Planvarianten weisen Herkunft und Stichprobe aus. Berichtsabrufe verändern weder Lernstand noch reguläre Prognosen. Der Lernstand bleibt über Neustart und private Sicherung erhalten, läuft gemäß der [Aufbewahrung](../../entwicklung/observe-prognose.md#lernende-kaltstartreferenz) aus und entfällt beim Abschalten der Option. Die passive Betriebsgrenze gilt unverändert.

## REQ-PLN-0019 · Präsenz in der passiven Neuplanung

```yaml
area: PLN
origin: SRC-0004
scope: OBSERVE mit optionalem Präsenzprofil im rollenden SHADOW-Vergleich
status: verbindlich
```

SHADOW muss den [Präsenzeinfluss](../../entwicklung/observe-prognose.md#passive-präsenzkorrektur) aus den zum Abruf bekannten Melderverläufen und dem optionalen Anwesenheitsstatus genau einmal in die Temperaturbasis der rollenden und der stabilisierten Planung einrechnen.

**Abnahme** Im zurückliegenden Zeitfenster von 60 Minuten zählen überlappende Aktivphasen je Betrachtung einmal. Fehlende Melderabdeckung oder anhaltende Bewegung bei gemeldeter Abwesenheit ergeben 0 K Korrektur. Ein unbekannter Wohnungsstatus lässt die reine Melderauswertung bestehen. Spätere, wiederhergestellte und veraltete Zustände ersetzen keine neueren belegten Beobachtungen. Ohne Profil gilt der bisherige Plan. Die administrative Ansicht zeigt Herkunft und Wirkung. Allgemeine HA-Diagnoseentitäten enthalten keine individuellen Meldetermine der Präsenzquellen. Reguläre Temperaturprognosen, Stellgrößen und Komfortvorgaben bleiben unverändert.

## REQ-PLN-0020 · Gemeinsame Lüftung und örtliche Wiedererwärmung

```yaml
area: PLN
origin: SRC-0004
scope: OBSERVE mit optionalem gemeinsamen Lüften im manuellen SHADOW-Modus
status: verbindlich
```

SHADOW muss bei [gemeinsamem Lüften](../../entwicklung/observe-prognose.md#gemeinsames-lüften-und-wiedererwärmung) den belegten Temperaturverlauf der betroffenen Zonen genau einmal in die rollende und stabilisierte Vergleichsrechnung übernehmen.

**Abnahme** Ein positives gemeinsames Zeitintervall zweier verschiedener Zonen ist erforderlich. Mehrere Fenster einer Zone zählen einmal. Die Frist beginnt je Zone mit dem letzten örtlichen Schließen. Kontaktlücken belegen keine Überschneidung. Ohne Temperaturvergleich bleibt die Korrektur null. Bereits gemessene Zeiten erhalten keinen erneuten Wärmeeintrag. Ab der dritten Zielstunde bleibt die Temperaturbasis unverändert. Eine reine CO₂-Vorschau darf bei manueller Lüftung weder eine tatsächliche Pause noch eine neue Erholungsfrist auslösen. Die Vorschau erhält die geschützte erste Stunde. Ohne aktivierte Option bleiben bisherige Ergebnisse gültig. Die administrative Karte trennt Schätzung und Messung. Es entstehen keine Stellbefehle.

## REQ-PLN-0021 · Dreiphasige Erholung nach gemeinsamer Lüftung

```yaml
area: PLN
origin: SRC-0004
scope: Optionale SHADOW-Kurve bei belegtem gemeinsamen Lüften
status: verbindlich
```

Die [Dreiphasenkurve](../../entwicklung/observe-prognose.md#dreiphasige-erholung) muss die verbleibende Absenkung ab dem aktuellen Messwert anhand des Alters seit der örtlichen Schließung fortschreiben.

**Abnahme** Nachkühlung, schnelle und langsame Erholung schließen stetig an. Eine neue Meldung startet die Phasen nicht neu. Nur noch zukünftige Teile der ersten beiden Stunden werden einmal angepasst. Ohne freigegebene Kurvenparameter oder gesichertes Alter bleibt die bisherige Halbwertszeit von 60 Minuten erhalten. Eine laufende Öffnung erhält keinen Erholungsvorschuss.

## REQ-PLN-0022 · Persönliche Wochenpunkte der Luftzone

```yaml
area: PLN
origin: SRC-0004
scope: Administrativer SHADOW-Editor und Planvorschau
status: verbindlich
```

Die [Wochenvorgabe](../../entwicklung/zonenprogramme.md#wochenplan-einrichten) muss je Zone, Wochentag und Ortszeit den Nominalwert und die beim Anlegen oder Bearbeiten festgelegten beiden Abstände erhalten.

**Abnahme** Bei 19 / 20 / 21,5 °C und Änderung allein auf 21 °C nominal ergeben sich 20 / 21 / 22,5 °C. Neue allgemeine Abstände lassen gespeicherte Punkte unverändert. Mehrfache Startzeiten je Tag und Bänder außerhalb von 5 bis 35 °C werden abgelehnt. Die Wochenfortsetzung, Toleranzzeit in Minuten, wirksame Ausnahme und die stündlichen Messmittel sind von der minutenbezogenen Zielprüfung unterscheidbar. Ohne Vorgabe entsteht kein erfundener Sollwert.

## REQ-PLN-0023 · Befristete Übersteuerung je Zone

```yaml
area: PLN
origin: SRC-0004
scope: SHADOW mit gespeichertem Wochenpunkt
status: verbindlich
```

Eine [befristete Vorgabe](../../entwicklung/zonenprogramme.md) muss bis zum exklusiven Ende ausschließlich in der ausgewählten Zone den Wochenpunkt ersetzen.

**Abnahme** Manuelle Vorgabe bis zu einem Zeitpunkt sowie gespeichertes Festband oder Verschiebung des beim Start gültigen Bandes prüfen. Eine Laufzeit von 1 bis 10 080 ganzen Minuten oder die nächste feste lokale Endzeit bestimmt das Ende. Das jüngste Programm ersetzt das alte. Änderungen an einer Vorlage verlängern keinen Lauf. Danach gilt der dann aktuelle Wochenpunkt. Vorlagendaten und das ursprüngliche Ende überstehen einen Neustart und eine private Sicherung.

## REQ-PLN-0024 · Binäres Signal je Raumprogramm

```yaml
area: PLN
origin: SRC-0004
scope: ThermoTwin-eigene HA-Schalter im passiven Betrieb
status: verbindlich
```

Für jede gespeicherte Programmvorlage muss ein [eigener HA-Schalter](../../entwicklung/zonenprogramme.md#ein-programm-mit-einem-binären-signal-bedienen) den Lauf starten, beenden und seinen aktuellen Zustand abbilden.

**Abnahme** EIN startet einmal, erneutes EIN verlängert nicht. AUS, Ablauf ohne Browser, Verdrängung und manuelle Übernahme beenden die Anzeige EIN. Ein späteres AUS des vorherigen Schalters beendet keinen anderen Lauf. Zwei Zonen mit verschiedenen Fristen schalten auch unter blockierter Berichtsberechnung getrennt zurück. Bei Löschung entfällt der Schalter. Es gibt keinen weitergeleiteten Stellaufruf. Fremde Ziele werden abgewiesen. Das Bearbeiten im Panel erfordert Administratorrechte.

## REQ-PLN-0025 · Bestätigte Anlagenzuordnung

```yaml
area: PLN
origin: SRC-0004
scope: Administrativer Erstscan mit einer Pumpengruppe
status: verbindlich
```

Die [Ersteinrichtung](../../entwicklung/erstscan.md) muss eine vom Betreiber bestätigte Zuordnung von HA-Messidentitäten, Luftzonen und Heizkreisen verwenden.

**Abnahme** Vorschläge verändern weder Profil noch Bindungen. Unbestätigte, doppeldeutige, veraltete oder fremde Zuordnungen erhalten keine aktive Prognose. Mehrere Kreise eines Ventils derselben Zone bleiben zulässig. Eine Messwertfrist je neuem Temperaturfühler ist einstellbar. Ein nicht berechtigter Nutzer kann die Einrichtung nicht ausführen.

## REQ-PLN-0026 · Wiederaufnehmbarer Historienscan

```yaml
area: PLN
origin: SRC-0004
scope: Rohverlauf und geeignete Stundenstatistiken des lokalen HA-Recorders
status: verbindlich
```

Der [Scan](../../entwicklung/erstscan.md) muss die verfügbare, einer bestätigten Quelle zuordenbare Historie bis zum festen Stundenstichtag blockweise auswerten.

**Abnahme** Pro Signal Rohstunden, Statistikstunden und Lücken getrennt zählen. Eine Statistik ersetzt keine fehlende Schaltflanke oder bekannte Ausfallzeit. Pause und Neustart erhalten den letzten vollständigen Block. Bei Identitätswechsel keine Fortsetzung auf gemischtem Stand. Abgeschlossene und verworfene Läufe hinterlassen keine temporären Stundenblöcke.

## REQ-PLN-0027 · Geprüfte Parameter je Luftzone

```yaml
area: PLN
origin: SRC-0004
scope: Versioniertes passives Temperaturmodell, optionaler Nachweis der Heizwirkung
status: verbindlich
```

Der [Erstfit](../../entwicklung/erstscan.md) muss Training, Auswahl und Prüfung zeitlich trennen und die Übernahme an einen ausdrücklichen zonenbezogenen Entscheid binden.

**Abnahme** Für 1, 3, 6, 12 und 24 Stunden werden MAE, Bias und P90 auf vergleichbaren Zeitpunkten berechnet. Geänderte Prüftemperaturen ändern keine Koeffizienten. Nicht unterscheidbare Ventilgruppen erzeugen keinen erfundenen Heizgewinn. Unvollständige Evidenz oder Platzhalter sperren die Übernahme. Der Bediener sieht fehlende, schwächere und bessere Ergebnisse.

## REQ-PLN-0028 · Fortlaufende Prüfung und Rücknahme

```yaml
area: PLN
origin: SRC-0004
scope: Explizit eingeschaltete automatische Temperaturanpassung
status: verbindlich
```

Eine [Folgeprüfung](../../entwicklung/erstscan.md#laufende-nachprüfung) darf ausschließlich Temperaturkoeffizienten freigegebener Zonen anhand des festgelegten gepaarten Vergleichs aktualisieren oder zurücknehmen.

**Abnahme** Prüftage nach dem bisherigen Evidenzende, alle fünf Horizonte und ausreichende Heiz- und Ruhephasen verlangen. Bei fehlendem Vergleich oder Verschlechterung bleibt der Kandidat gesperrt. Gewinnt der eingefrorene Vorgänger auf neuen Daten nach den Rücknahmekriterien, hat er Vorrang. Programme, Heizwirkungen und Anlagenparameter bleiben erhalten. Geänderte Identität oder ein beendeter Lernbetrieb verhindert den automatischen Wechsel.

## REQ-PLN-0029 · Zeitgenaue Komfortprüfung

```yaml
area: PLN
origin: SRC-0004
scope: SHADOW-Planung mit persönlichen Wochenpunkten und Ausnahmen
status: verbindlich
```

Die [Planprüfung](../../entwicklung/zonenprogramme.md) muss wirksame Zeitintervalle samt Fälligkeit des Nominalziels auch zwischen zwei vollen Stunden berücksichtigen.

**Abnahme** Eine einminütige Vorgabe erhält keinen Beitrag aus späteren Viertelstunden. Die Wirkung endet am exklusiven Ende. Die zweite Tageshälfte des 48-Stunden-Blicks berücksichtigt kurze Obergrenzen. Erholung nach Lüftung und Ventilhub dürfen keine zusätzliche Überschreitung erlauben. Die UI kennzeichnet die Interpolation. Ohne Heizmodell darf die Zone ein Programm speichern, jedoch keinen daraus erfundenen Heizplan ausgeben.

## REQ-PLN-0030 · Virtuelle Pilotprobe

```yaml
area: PLN
origin: SRC-0004
scope: Gemeinsame Pumpengruppe und bewusst ausgewählte Zonen
status: verbindlich
```

Die [Trockenprobe](../../entwicklung/standortpilot.md) muss die erste Planstunde ausschließlich mit virtuellen Ausgängen aus einem aktuellen serverseitigen SHADOW-Plan prüfen.

**Abnahme** Fehlende oder widersprüchliche Plan-, Zeit-, Zuordnungs- und Durchflussdaten sowie nicht einbezogene Anforderungen derselben Pumpe sperren die Probe. Lauf, Abbruch, Ausfall, Nachlauf und Wiederanlaufsperre sind getrennt überprüfbar. Die Ausgabe trennt Modell- und Standortlücken. Kein erfolgreicher Lauf bewirkt eine reale Freigabe, einen Stellbefehl oder einen nachgewiesenen 14-Tage-Betrieb.

## REQ-DAT-0004 · Frist je Messbindung

```yaml
area: DAT
origin: SRC-0004
scope: OBSERVE-Datenqualität je Entität
status: verbindlich
```

Eine positive Frist in Sekunden je Bindung bestimmt, ab welchem Alter die Messung als veraltet erscheint. Ohne explizite Frist gilt die automatische Warnschwelle für kontinuierliche Messgrößen. Kontakte und Stellbefehle behalten bei belegter Erfassung ihren Zustand bis zur Änderung oder Unterbrechung.

**Abnahme** Eine Frist von 600 s überstimmt eine automatische Schwelle von 300 s. Leeren stellt die Automatik wieder her. Eine erneute Meldung desselben Wertes ist keine Änderung. Unverfügbarkeit und fehlende Abdeckung bleiben sichtbar. Ein Hinweis zur Pumpenruhe unterscheidet Befehl und Rückmeldung und belässt den Rohrmesswert unverändert.

## REQ-DAT-0005 · Verspätete Recorder-Abfrage

```yaml
area: DAT
origin: SRC-0004
scope: Historienabruf für Schema 2
status: verbindlich
```

Ein verspätetes Ergebnis darf nur für dieselbe Recorder-Instanz, passende aktive Bindungen und den zulässigen Zeitbereich wiederverwendet werden. Die Prognosekarte zeigt eine Abfrageverzögerung unabhängig von der Speicherroute.

**Abnahme** Eine verspätete Antwort wird für einen neueren exakten Stichtag um den erneut gelesenen letzten Abschnitt ergänzt. Nach Wechsel der Identität, des Filters oder der Recorder-Instanz wird die alte Antwort verworfen. Ein fehlgeschlagener Abruf liefert keine erfundene Historie.

## REQ-PLN-0031 · Schnellstart ohne Geometrieangaben

```yaml
area: PLN
origin: SRC-0004
scope: Neue Installation einer Pumpengruppe im Schnellstart
status: verbindlich
```

Der Administrator kann mit einem eigenen Temperaturfühler je Luftzone, der Pumpenanforderung und den Ventilanforderungen ein vorläufiges Profil der Version 2 einrichten. Er muss die Signalidentitäten und Zuordnungen bestätigen.

**Abnahme** Ohne Außenfühler, Fensterkontakte, Durchfluss, Rücklauf, Fläche, Höhe oder Rohrlänge ist der Schnellstart möglich. Unbekannte Maße und Anteile bleiben leer. Jeder Kreis hat genau einen Besitzer. Die Einrichtung ersetzt kein vorhandenes Modell. Weder der reguläre Erstscan noch ein qualifiziertes SHADOW-Profil übernehmen die gelockerten Pflichtfelder.

## REQ-PLN-0032 · Begrenzte fortlaufende Auswertung

```yaml
area: PLN
origin: SRC-0004
scope: Schnellstart mit lokalem Recorder
status: verbindlich
```

Die Schätzung muss aus höchstens 90 Tagen abgeschlossener UTC-Stunden der bestätigten Quellen ableitbar sein. Die Integration liest den Verlauf bei der Einrichtung und nach Neustart ein und aktualisiert ihn stündlich.

**Abnahme** Gleiche Stunden derselben Zuordnung ergeben nach Neustart dasselbe Modell. Die Aktualisierung zählt erneut gelesene Stunden nur einmal. Identitätswechsel und Lücken dürfen weder fremde Messungen einmischen noch eine unbekannte Anforderung in Ruhe umdeuten. Fehlende Historie und nicht erreichbarer Recorder sind sichtbar. Ein ausgefallener Lauf liefert keine aktuelle Freigabegrundlage für einen Planimpuls.

## REQ-PLN-0033 · Herkunft der vorläufigen Heizwirkung

```yaml
area: PLN
origin: SRC-0004
scope: Einzelne Luftzone mit zeitgleichen Pumpen- und Ventilanforderungen
status: verbindlich
```

Die Anzeige muss Startannahme, vorläufigen Temperaturtrend und Schätzung aus wiederholten Einzelimpulsen unterscheiden. Betriebsruhe, beobachtete Temperaturänderung und Zahl vollständiger Impulse sind getrennt zu bewerten.

**Abnahme** Ein einstündiger Test über zwei Stundenfelder zählt höchstens einmal. Als vollständiger Impuls gelten 30 bis 90 äquivalente Anforderungsminuten in höchstens zwei benachbarten Stundenfeldern mit zwei ruhigen Vorstunden und drei Nachstunden. Mit einer Vorstunde oder noch offenem Nachlauf bleibt der Trend vorläufig. Unbekannte oder parallele Anforderungen, offene oder unbekannte zugeordnete Fenster und unplausible Sprünge unterbrechen die Auswertung. Für die Stufe mit wiederholtem Nachweis sind mindestens drei vollständige Impulse und eine konsistente positive Wirkung nötig. Auch diese Schätzung bleibt vorläufig. Ein Stundenanteil belegt weder eine genaue Schaltflanke noch einen Durchfluss.

## REQ-PLN-0034 · Vorläufige Prognose und Wärmebedarf

```yaml
area: PLN
origin: SRC-0004
scope: Schnellstart mit Raumtemperatur und optionalem Komfortband
status: verbindlich
```

Das Modell muss Trägheit und Nachwärme einbeziehen und eine vorläufige Vorschau für 1, 3, 6, 12 und 24 Stunden liefern. Die stündlich archivierte Prognose bezeichnet das Mittel der Zielstunde. Die aktuelle Vorschau bezeichnet den Wert am Zielzeitpunkt.

**Abnahme** Neue Schätzungen verändern keine früher ausgegebenen Prognosen. Ohne aktuellen Raumwert bleibt die Vorschau offen. Ohne wirksames Band, bei fehlendem Messwert oder bei offenem oder unklarem zugeordnetem Fenster gibt es keinen Planimpuls. Ein Vorschlag von 15, 30 oder 60 Minuten berücksichtigt die Obergrenzen an Viertelstunden und Programmwechseln der nächsten 24 Stunden. Auch ein positiver Bedarf startet keinen Impuls.

## REQ-PLN-0035 · Gesonderte Betriebsart für betreute Einzelimpulse

```yaml
area: PLN
origin: SRC-0003
scope: Örtlich abgenommene Pumpengruppe mit eigener PILOT-Konfiguration
status: verbindlich
```

PILOT erfordert die separate, zeitlich begrenzte örtliche Abnahme, eine private Datei `thermotwin_pilot.json` und die ausdrückliche Umstellung eines OBSERVE-Eintrags in Home Assistant. Die Dateivorlage enthält keine erteilten Freigaben.

**Abnahme** Eine fehlende oder unvollständige Prüfung, doppelte Endpunkte, fremde Identitäten, widersprüchliche Grenzwerte, eine abgelaufene Freigabe oder eine geänderte Konfiguration sperren den Start. Ausschließliche Schreibzuständigkeit, unabhängige Abschaltung, Pumpenverriegelung, Vorlauf- und Bodenschutz, sichere Einzelhydraulik, Ventilzeiten, Rückmeldungen und Wiederanlaufschutz müssen vor Ort geprüft sein. Testbericht, Modellergebnis und bloßes Vorhandensein der Datei erteilen keine Schaltfreigabe. OBSERVE und Simulation bleiben getrennt.

## REQ-PLN-0036 · Einmalige Freigabe von Zone und Dauer

```yaml
area: PLN
origin: SRC-0003
scope: Betreuter Test- oder Planimpuls in PILOT
status: verbindlich
```

Nur ein Administrator darf für genau eine örtlich zugelassene Zone die angezeigte Dauer eines Test- oder Planimpulses bestätigen. Die Oberfläche kennzeichnet reale Ausgänge und bietet einen unmittelbaren Stopp. Nach der Bestätigung ist eine neue örtliche Freigabe von AUS auf EIN erforderlich.

**Abnahme** Geänderte Dauer, unzulässige Zone, fehlende Berechtigung und laufende Mindestpause sperren den Impuls. Ein Test verwendet die geprüfte Testdauer bis höchstens 3 600 Sekunden. Ein Planimpuls benötigt zusätzlich einen aktuellen Modellnachweis, belegte jüngere Anforderungen und einen zulässigen Bedarf. Beim Schnellstart muss mindestens ein vollständiger Einzelimpuls eine plausible positive Heizwirkung stützen. Startannahmen und frühe Trends dienen nur der passiven Vorschau. Im vollständigen Profil sind getrennte Temperatur- und Wirkungsnachweise erforderlich. Die Prüfung umfasst auch gespeicherte Wärme und die örtliche Obergrenze. Ein vorgemerkter Impuls, ein bestehendes EIN, ein Zeitprogramm, ein Neuladen und die Statusabfrage senden allein keinen Einschaltbefehl. Die Freigabe erlischt bei Abbruch und Fristablauf.

## REQ-PLN-0037 · Überwachung und Anlauf der Pumpengruppe

```yaml
area: PLN
origin: SRC-0003
scope: Einschaltfolge und Lauf eines einzelnen PILOT-Impulses
status: verbindlich
```

Der Adapter muss die bestätigten Ausgänge, Raum- und Schutztemperaturen, örtliche Freigabe, Dienste, Identitäten und Laufgrenzen prüfen. Erst nach gültiger Ventilrückmeldung und Ablauf der Öffnungszeit darf er die Pumpe einschalten.

**Abnahme** Unbekannte, gealterte, wiederhergestellte, bloß angenommene oder vom Benutzer geschriebene Zustände reichen nicht aus. Alle konfigurierten Temperaturen müssen strikt innerhalb ihrer Grenzen liegen. Neue Zustandsmeldungen müssen zur angeforderten Stellung passen. Fehlende Quittung verlängert die zulässige Zeit nicht. Auch bei einer nur kurzzeitig gemeldeten Öffnung eines zugeordneten Fensters verfällt die Freigabe. Ein Fehler während eines laufenden Dienstaufrufs verhindert weitere Einschaltbefehle. Die Software-Rückmeldung allein belegt keine mechanische Stellung.

## REQ-PLN-0038 · Abbruch und gesicherte Abschaltfolge

```yaml
area: PLN
origin: SRC-0003
scope: Ende, Störung, Stopp oder Freigabeverlust in PILOT
status: verbindlich
```

Bei Ende, Stopp, unzulässigem Zustand oder konkurrierendem Zugriff muss die Abschaltung Vorrang haben. Nach einem begonnenen Einschaltvorgang muss der Adapter zuerst das Pumpen-Aus bestätigen und die örtlich festgelegte Nachlaufzeit abwarten, bevor er Ventile schließt.

**Abnahme** Fehlende Rückmeldung, verspätetes Einschalten und offene Dienstaufrufe verhindern eine verfrühte Rückkehr in Bereitschaft. Eine erneut aktive Pumpe unterbricht das Schließen. Erst bei bestätigtem Abschluss und nach Mindestpause ist ein neuer Einzelimpuls zulässig. Der Bedienweg zeigt fehlende Stoppbestätigung an. Die unabhängige örtliche Abschaltung bleibt auch bei Ausfall von Home Assistant erforderlich.

## REQ-PLN-0039 · Wiederanlauf nach unvollständigem Impuls

```yaml
area: PLN
origin: SRC-0003
scope: Lokale Speicherung, Entladen und Neustart von PILOT
status: verbindlich
```

Vor der ersten Ansteuerung muss die Integration den offenen Impuls mit seinen geprüften Identitäten dauerhaft vormerken. Nach einem Abbruch darf die Wiederherstellung ausschließlich die Abschaltung dieser Ausgänge verfolgen.

**Abnahme** Ohne dauerhaft gespeicherten Auftrag kein Einschalten. Bei ausstehender Abschaltung darf ein Entladen keinen erfolgreichen Abschluss vortäuschen. Ein Neustart mit offenem Auftrag löst keinen neuen Heizlauf aus. Ersatzgeräte erhalten keine Befehle für die vorige Identität. Die Vormerkung bleibt bis zum bestätigten Abschluss erhalten. Ein ungeklärter Zustand verlangt die Prüfung vor Ort.

## REQ-PLN-0040 · Bestehenden Schnellstart zum Vollmodell ergänzen

```yaml
area: PLN
origin: SRC-0004
scope: Vom Administrator bestätigter Übergang in OBSERVE
status: verbindlich
```

Der Administrator kann im Schnellstart fehlende Geometrie und Sensoren für den regulären Erstscan ergänzen. Die bisherige Zuordnung von Pumpe, Zonen, Raumfühlern, Heizkreisen und Ventilen bleibt erhalten. Der Wechsel erfordert die gemeinsame Bestätigung aller erfolgreich geprüften Zonen.

**Abnahme** Ein veralteter Zuordnungsstand und ein Tausch bestehender Raumfühler oder Ventile sperren den Übergang. Während der Prüfung bleibt das bisherige Modell erhalten. PILOT bleibt gesperrt. Abbruch, fehlende Nachweise und eine unvollständige Auswahl bewirken keinen Teilwechsel. Nach erfolgreicher gemeinsamer Übernahme bleiben die bisherigen Programme und Signalidentitäten erhalten. Die Rücknahme stellt den vorherigen Schnellstart wieder her.

## REQ-DAT-0006 · Fehlenden Istabgleich nachholen

```yaml
area: DAT
origin: SRC-0004
scope: Abgeschlossene archivierte Zielstunden im rückliegenden Sieben-Tage-Fenster
status: verbindlich
```

Der Messabgleich muss noch offene oder ohne bestätigten Istwert abgeschlossene Prognosezeilen auch nach einem Neustart ohne aktives Prognoseprofil prüfen. Ein später verfügbarer Rohverlauf derselben Messbindung kann den Istwert ergänzen. Für vom Recorder erfasste Messbindungen bleibt die Zielstunde bis zum vollständigen Abruf nach der Speicherkarenz offen. Eine erfolglose Abfrage führt zu einer zeitlich begrenzten Wiederholung.

**Abnahme** Passende nachgelieferte Rohwerte dürfen einen fehlenden Istwert ergänzen. Unvollständige Abrufe oder Rohwerte eines Ersatzsensors liefern keine Bestätigung. Wiederhergestellte, angenommene und optimistische Zustände gelten weder im Recorder noch im Live-Journal als Messnachweis. Ein reines Journalsignal kann bei vollständigem direktem Nachweis auch während einer Recorder-Störung abgeglichen werden. Neue Versuche beachten die dauerhaft vorgemerkte Wartezeit. Ausgabezeit, Prognose, Zielstunde, protokollierte Fensteröffnung und bereits bestätigte Istwerte bleiben erhalten.

## REQ-PLN-0041 · Passiver Raumtemperaturverlauf

```yaml
area: PLN
origin: SRC-0004
scope: Laufende Raumtemperatur und archivierte Zielstunden in der gewählten Zone
status: verbindlich
```

Die Prognosekarte zeigt bis zu sechs Stunden Messverlauf und bis zu 24 Stunden passive Verlaufsschätzung mit einem Zoom auf die nächsten drei Stunden. Die Zeitwerte der laufenden Schätzung beziehen sich auf einzelne Zeitpunkte. Archivprognosen derselben Messbindung beziehen sich auf Mittelwerte der Zielstunden. Mit SHADOW-Profil und bekannten Befehlen setzt die Verlaufsschätzung eine laufende Heizanforderung modellhaft für 60 Minuten fort und berücksichtigt danach die Nachwärme. Bei vereinfachtem Ersatzverfahren gilt der letzte verwertbare Temperaturwert höchstens drei Stunden als konstant.

**Abnahme** Die Kurve reagiert auf beobachtetes Ende der Heizanforderung sowie Öffnen und Schließen eines Fensters. Bei fehlendem aktuellem Temperaturwert fehlt die Verlaufsschätzung. Die Darstellung unterbricht Messlücken, benennt das Ersatzverfahren und zeigt bei der Zeitauswahl genaue Werte. Archivdetails zeigen Zielstunde, Ausgabezeit, Status des Messabgleichs und bei bestätigtem Istwert den absoluten Fehler. Der Abruf verändert keine archivierten Ausgaben und die Schätzung löst keine Schaltung aus.

Die optionale Wärmebilanz der Anzeige muss die Energieänderung von Rohrwasser, Boden und Raum aus Wärmezufuhr und Außenverlust erklären. Die Phasen Heizbeginn, Heizbetrieb und Nachwärme dürfen die berechneten Temperaturen nicht durch Korrekturfaktoren verändern. Eine Lücke belegt keinen Wechsel. Die gemeinsame Ventilkennlinie bleibt während der Anpassung fest. Die Anzeige lässt Messwert, Stundenarchiv, Planung und Stellbefehle unverändert. Archivpunkte müssen nach Ausgabealter und genauer Ausgabezeit unterscheidbar sein.

Bei ausgewählter Konstantdruckstufe gilt pro Heizkreis genau der hinterlegte Volumenstrom dieser Stufe bei voller Öffnung. Lernen, Taktanteile und Änderungen der Vorlauftemperatur dürfen die Tabelle nicht ändern. Ein leerer Eintrag bleibt unbekannt. In der Wärmebilanz darf kein anderer Stufenwert und kein pauschaler Durchfluss einspringen. Die Angabe der mechanischen Stufe 1, 2 oder 3 löst keine Pumpenschaltung aus.

Bei Verwendung der getrennten Oberflächenspeicher bleibt die gesamte Wärmekapazität des Bodens erhalten. Jeder eigene Heizkreis tauscht Wärme über seinen Estrich und seine Oberfläche mit dem gemeinsamen Raum aus. Die Raumzone darf einen eigenen effektiven Wärmeübergang verwenden. Ein verwertbarer Rücklauf ersetzt die modellierte Austrittstemperatur ausschließlich in der rückblickenden Leistungsbilanz. Ohne eindeutige Messzuordnung oder nachgewiesene volle Anforderung bleibt der modellierte Austritt maßgebend. Der Energieeintrag darf nur einmal gezählt werden.

Die optionale Lüftungsvariante der laufenden Anzeige lernt aus früheren bestätigten Öffnungen und geschlossenen Zeiträumen. Bei geschlossenen Fenstern zeigt sie die wahrscheinlichste Öffnung innerhalb von drei Stunden, deren Zeitfenster und die getrennten Eintrittswahrscheinlichkeiten für eine und drei Stunden. Bei bereits geöffneten Fenstern vergleicht sie sofortiges Schließen mit der geschätzten Restdauer. Die Anzeige berücksichtigt gemeinsame Öffnungen und die Erholung nach dem Schließen. Datenlücken sind kein Nachweis geschlossener Fenster. Vorläufige Schätzungen und fehlende Varianten bleiben erkennbar. Kein Szenario ändert die ausgegebenen Stundenprognosen, die bisherige Viertelstundenplanung oder Aktoren. Der separate adaptive Fahrplan kann die gelernten Verläufe als Eingang verwenden.

## REQ-PLN-0042 · Adaptiver passiver Heizfahrplan

```yaml
area: PLN
origin: SRC-0004
scope: OBSERVE mit rollendem, stabilisiertem SHADOW-Profil
status: verbindlich
```

Der zusätzliche Fahrplan muss die nächsten 48 Stunden gemeinsam über die Pumpengruppe mit 0 oder 100 Prozent bewerten. Die ersten 1, 3, 6, 12, 24 und 48 Stunden begrenzen aufeinanderfolgende Abschnitte mit 1, 5, 10, 15, 30 und 60 Minuten Schrittweite. Programmwechsel, Fristen und Ventilhub bleiben zeitgenau. Der Fahrplan darf weder auf den Pilotbetrieb noch auf die bisherige Viertelstundenplanung zurückwirken.

Jeder SHADOW-Vorgabepunkt darf ohne Komfortmaximum gespeichert werden. In diesem Zeitraum bleiben Minimum und Nominalwert wirksam. Die nächste gesetzte Obergrenze ist mit Nachwärme zu prüfen. Eingabefehler dürfen kein Maximum löschen. Technische Anlagenlimits bleiben zwingend.

Bei expliziter Nachtabsenkung darf die trockene Prognose das reguläre Nachtmaximum durch bereits abklingende Restwärme bis zur einmal je Zone und Nacht festgelegten Grenze überschreiten. Der gespeicherte Spielraum gilt für alle eigenen Impulse zusammen und darf nach einer Neuplanung oder einem Neustart nicht steigen. Neue eigene Wärmeeinträge in der Nacht unterliegen der strikten Prüfung. Bei ausdrücklich aktiviertem Vorheizen darf nur der vorbereitende Impuls für das steigende Morgenminimum das Nachtmaximum bis zum folgenden Morgenmaximum überschreiten. Der Planer muss einen möglichst späten Beginn unter Beachtung der hydraulischen Grenzen suchen und den Überschuss am Zieltermin minimieren. Jedes steigende Minimum muss unabhängig von der Uhrzeit mit derselben physikalischen Rückwärtsrechnung geplant und beim Wechsel bewertet werden. Laufende Mindestvorgaben haben Vorrang vor einem späten Start. Der Planer muss kürzere Impulse und Folgeimpulse unter Einhaltung von Mindestpausen und nachfolgenden Obergrenzen prüfen. Die vorausschauende Lüftungsreserve muss mit verfügbarem Speicherprofil aktuelle CO₂-Meldungen und gelernte Öffnungen verbinden. Frühere, spätere und ausbleibende Lüftung sind alternative Verläufe. Bei ausbleibender Öffnung darf keine fiktive Entnahme fortgeschrieben werden. Nur vor der Öffnung eingebrachte Wärme zählt als Reserve. Ein Vorziehen setzt eine erwartete oder fällige CO₂-Schwelle und eine verbesserte Wiedererwärmung voraus. Eine kurzfristig vermutete Öffnung darf keinen eigenen Impuls erzeugen. Dauer und Heizkreis bleiben gleich. Geplanter Wärmeeintrag und Schaltzahl dürfen nicht steigen. Die Komfortprüfung erfolgt mit und ohne die kurzfristige Lüftung. Ohne Speicherprofil darf die beobachtete Erholung aus getrennt geprüften Recorder-Episoden geschätzt werden. Unbekannte Speichermassen bleiben offen. Ohne Hüllverluste muss die Energiebilanz auch während der Wiedererwärmung geschlossen bleiben. Der Wocheneditor warnt bei einem Maximum unter dem vorherigen Nominalwert und einem Minimum über dem vorherigen Maximum. Der Fahrplan zeigt bei Programmwechseln prognostizierte Konflikte an. Plausibilitätswarnungen verhindern das Speichern gültiger Bänder nicht.

**Abnahme** Im Grundraster entstehen 174 Intervalle. Die Minutennachprüfung einschließlich Nachwärme verwirft eigene Heizimpulse, soweit sie das jeweils wirksame trockene Maximum der Zielzone überschreiten oder eine Überschreitung verstärken. Wärme durchlaufender Leitungen beeinflusst Prognose und eigenen Heizbedarf der durchquerten Zone. Ihr Komfortmaximum darf den Heizkreis einer anderen Zielzone nicht sperren. Manuelle Sperren und Hydraulik haben Vorrang. Dann entscheiden Mindestdefizit, zeitintegrierter quadratischer Nominalfehler, geschätzte Wärme, späterer Beginn und Schaltzahl. Eine Budgetgrenze bleibt sichtbar. Ein einmaliger Zieltermin verändert weder das Wochenprogramm noch die gespeicherte Vergleichsplanung. Nur die Hintergrundberechnung liefert kompakte Diagnosen für den Recorder.

Die rollierende Suche aktualisiert die nächsten 1, 3, 6, 12, 24 und 48 Stunden spätestens nach 1, 5, 15, 30, 60 und 180 Minuten bei laufender, verfügbarer Berechnung. Die größte fällige Stufe umfasst alle kürzeren. Eine kleinere Stufe erhält die späteren Schaltzeiten und prüft trotzdem die gesamte Temperaturentwicklung. Ein nicht mehr zulässiger Vorplan erfordert eine erweiterte Suche. Eine nicht abgeschlossene Fernplanung bleibt auch nach einer erfolgreichen Nahprüfung als vorläufig erkennbar.
