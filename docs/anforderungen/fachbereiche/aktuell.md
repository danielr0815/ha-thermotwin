# Aktuelle Produktzusagen für OBSERVE und Installation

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
