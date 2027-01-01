# Anwendungsfälle

## UC-0001 · Installation und Betriebsart

```yaml
requirements: [SET-01, SET-02, SYS-01, SYS-02, SYS-03, SYS-04, SYS-05, SYS-06, ARC-01, UI-01, NFR-06, NFR-07, REQ-SAFE-0001, REQ-OPS-0001]
```

**Akteur** HA-Administrator

**Ziel** Integration ohne Eingriff in die Anlage einrichten.

**Voraussetzungen** Unterstützte Core-Version, geprüftes Paket und Administrationszugriff.

**Auslöser** Neue Installation oder Update.

**Normalablauf** 1. Paketversion prüfen. 2. Integration installieren und HA neu starten. 3. OBSERVE wählen und Befugnisse kontrollieren.

**Fehlerpfade** Bei unbekannter Version Installation abbrechen. Bei Startfehlern zum gesicherten Stand zurückkehren.

**Ergebnis** Betriebsart und Version sind erkennbar. Im Beobachtungsmodus entstehen keine Heizbefehle.

## UC-0002 · Anlage modellieren

```yaml
requirements: [CFG-01, CFG-02, CFG-03, CFG-04, CFG-05, SYS-05, PAR-01, DEF-01, DEF-05, DEF-06, API-05, REQ-PLN-0025, REQ-PLN-0026, REQ-PLN-0027, REQ-PLN-0028]
```

**Akteur** Administrator der Simulation oder des lokalen OBSERVE-Systems

**Ziel** Räume, Kreise, gemeinsame Ausgänge und thermische Beziehungen konfigurieren.

**Voraussetzungen** Virtuelle Anlage oder lokales OBSERVE mit zugänglichem Recorder und aktueller Revision.

**Auslöser** Ersteinrichtung, Änderung der Zuordnung oder fällige Nachprüfung.

**Normalablauf** 1. Räume und Zonen anlegen. 2. Kreise und Stellgruppen zuordnen. 3. Parameter samt Herkunft prüfen und speichern. 4. In OBSERVE den Historienlauf bestätigen, Prüfzeiträume und Fehler je Zone vergleichen und erst danach geeignete Ergebnisse übernehmen. 5. Optional die automatische Nachprüfung verfolgen oder beenden.

**Fehlerpfade** Ungültige Beziehungen und überholte Revision ablehnen. Entwurf mit neuem Stand abgleichen. Bei fehlenden Daten den bisherigen Stand erhalten, bei Quellwechsel neu prüfen.

**Ergebnis** Nach erneutem Laden gelten die gespeicherten Beziehungen unter stabilen IDs.

## UC-0003 · Messsignale beobachten

```yaml
requirements: [DAT-01, DAT-02, DAT-03, DAT-04, HIS-01, HIS-03, NFR-04, REQ-DAT-0001, REQ-DAT-0002, REQ-DAT-0004, REQ-DAT-0005, REQ-SAFE-0001]
```

**Akteur** Berechtigter Betreiber

**Ziel** Messquellen und Lücken erkennen.

**Voraussetzungen** OBSERVE ist geladen, lokale Sensoren sind verfügbar.

**Auslöser** Neue Bindung, Umbenennung oder Verlust der Aufzeichnung.

**Normalablauf** 1. Signal und Einheit zuordnen. 2. Auf Recorder-Prüfung warten. 3. Aufteilung und Datenqualität kontrollieren.

**Fehlerpfade** Fehlt der Nachweis, Journal verwenden. Unsichere Identität getrennt halten. Nicht verfügbare Werte als Lücke anzeigen.

**Ergebnis** Zählung und Signalstatus lassen sich auch ohne Modell ablesen.

## UC-0004 · Historie übernehmen

```yaml
requirements: [HIS-01, HIS-02, HIS-03, HIS-04, HIS-05, HIS-06, HIS-07, HIS-08, DAT-01, DAT-02]
```

**Akteur** Datenverantwortliche Person

**Ziel** Einen begrenzten Zeitraum wiederholbar auswerten.

**Voraussetzungen** Leseberechtigung, ausgewählte Signale und Zeitgrenzen.

**Auslöser** Importauftrag.

**Normalablauf** 1. Inventar prüfen. 2. Vorzustand und Änderungen übernehmen. 3. Abdeckung und Herkunft prüfen.

**Fehlerpfade** Bei Abbruch nur bestätigte Blöcke anerkennen. Bei Einheitenwechsel Verlauf trennen. Wiederholung auf Duplikate prüfen.

**Ergebnis** Zeitlich zugeordnete Messungen und ein Qualitätsbericht sind vorhanden.

## UC-0005 · Passive Raumprognose vergleichen

```yaml
requirements: [EST-04, EST-06, UI-05, REQ-PLN-0001, REQ-DAT-0003, REQ-DAT-0006, REQ-PLN-0003, REQ-PLN-0005, REQ-PLN-0006, REQ-PLN-0007, REQ-PLN-0008, REQ-PLN-0009, REQ-PLN-0010, REQ-PLN-0011, REQ-PLN-0012, REQ-PLN-0013, REQ-PLN-0014, REQ-PLN-0015, REQ-PLN-0016, REQ-PLN-0017, REQ-PLN-0018, REQ-PLN-0019, REQ-PLN-0020, REQ-PLN-0021, REQ-PLN-0030, REQ-PLN-0041, REQ-PLN-0042]
```

**Akteur** Bewohner mit Lesezugriff

**Ziel** Prognose und später gemessenes Stundenmittel vergleichen.

**Voraussetzungen** OBSERVE mit gültigem Prognoseprofil und passenden Signalen.

**Auslöser** Stundengrenze oder Öffnen der Karte.

**Normalablauf** 1. Horizont und Zielstunde lesen. 2. Qualität prüfen. 3. Bei konfiguriertem SHADOW-Vergleich die Heizdauer je Ventilgruppe mit der Basis ohne neuen Impuls vergleichen. 4. Bei hinterlegtem Testband Heizintervalle und verbleibende Zielkonflikte mit und ohne Lüftung lesen. 5. Bei aktivierter Gesamtvorschau Pumpenzeiten, parallele Gruppen und Nachlauf am Folgetag vergleichen. 6. Bei laufender Neuplanung beobachtete und nächste modellierte Gruppen, Fenster und Wetterabdeckung unterscheiden. 7. Bei aktivierter Stabilisierung Mindestzeiten, Gruppenwechsel und mögliche Unterbrechungen mit der freien Variante vergleichen. Bei einer Lüftung die Grundlage der Schließzeit, die Erholungsfrist und den verbleibenden Abstand zum Minimum prüfen. Falls aktiviert, die bereits berücksichtigte Bodenwärme und die Pumpenvorschläge für dieselben vier Viertelstunden vergleichen. 8. Für regulär ausgegebene Prognosen nach Ende der Zielstunde Istwert und Fehler vergleichen. 9. Als Administrator die erste Stunde mit ausgewählten Zonen und Prüfgrenzen virtuell durchspielen und offene Standortnachweise festhalten.

**Fehlerpfade** Bei unzureichender Historie vereinfachte Prognose kennzeichnen. Bei abweichender Identität oder fehlendem Beleg kein bestätigtes Ergebnis ausgeben. Ein fehlender SHADOW-Vergleich sperrt die reguläre Prognose nicht.

**Ergebnis** Ausgabe und Nachmessung bleiben getrennt nachvollziehbar.

## UC-0006 · Lüftung und Energie beurteilen

```yaml
requirements: [AIR-01, AIR-02, AIR-03, AIR-04, AIR-05, AIR-06, AIR-07, AIR-08, AIR-09, ANT-01, ANT-02, ANT-03, ANT-04, ANT-05, ANT-06, VNT-01, VNT-02, VNT-03, VNT-04, VNT-05, VNT-06, MAT-04, ENE-01, REQ-PLN-0002, REQ-PLN-0004]
```

**Akteur** Bewohner

**Ziel** Lüftungsbedarf und möglichen Wärmeverlust einordnen.

**Voraussetzungen** Raumprofil und konfigurierte Innen-, Außen- und Luftqualitätssignale.

**Auslöser** Steigender CO₂-Wert oder Kontaktwechsel.

**Normalablauf** 1. Messung und Trend prüfen. 2. Bedingten Verlust und erwarteten Zusatzbedarf je Horizont lesen. 3. Spätere Öffnung getrennt prüfen.

**Fehlerpfade** Ohne aktuelle Messung Bedarf unbekannt lassen. Fehlende Volumen- oder Temperaturangaben nicht als Nullverlust ausgeben.

**Ergebnis** Passiver Ausblick mit Unsicherheit. Empfehlungen im Zielvertrag begründen keine automatische Lüftung.

## UC-0007 · Zeitprogramm und Ausnahme ändern

```yaml
requirements: [SCH-01, SCH-02, SCH-03, SCH-04, SCH-05, SCH-06, SCH-07, TIM-01, TIM-02, OVR-01, OVR-02, OVR-03, OVR-04, OCC-01, OCC-02, COM-01, COM-02, COM-03, COM-04, COM-05, COM-06, UI-02, UI-03, UI-06, REQ-PLN-0022, REQ-PLN-0023, REQ-PLN-0024, REQ-PLN-0029]
```

**Akteur** Bearbeitungsberechtigter Bewohner

**Ziel** Wirksame Komfortgrenzen für einen Zeitpunkt prüfen.

**Voraussetzungen** Simulation mit Raum oder SHADOW mit Luftzone. In SHADOW konfiguriert der Administrator die Vorgaben. Die Schalterbedienung folgt den HA-Entitätsrechten.

**Auslöser** Geänderter Wochenablauf oder befristete Ausnahme.

**Normalablauf** 1. Nominalwert und Abstände festlegen. 2. Geteilte Nutzung kontrollieren. 3. Speichern und Wochenvorschau prüfen. 4. In SHADOW ein befristetes Programm über den zugehörigen Schalter starten, den Zustand und das Ende prüfen.

**Fehlerpfade** Bei Konflikt neu laden und Entwurf abgleichen. Ungültige Abstände ablehnen. Unbekannte Präsenz ergibt keine Abwesenheit.

**Ergebnis** Wirksames Band und Ende der Ausnahme sind je Zeitpunkt nachvollziehbar. Der Programmschalter fällt bei Ablauf auf AUS zurück. SHADOW bleibt ohne Aktorzugriff.

## UC-0008 · Virtuellen Pumpenimpuls prüfen

```yaml
requirements: [ACT-01, ACT-02, ACT-03, ACT-04, ACT-05, ACT-06, ACT-07, PWM-01, PWM-02, PWM-03, PWM-04, PWM-05, PWM-06, HYD-01, HYD-02, HYD-03, HYD-04, HYD-05, HYD-06, PMP-01, PMP-02, PMP-03, PMP-04, PMP-05, PMP-06, TIM-03, DEF-02, DEF-03, ARC-02, ARC-05, SET-04]
```

**Akteur** Inbetriebnehmer der Simulation

**Ziel** Ventilbewegung und Pumpenfreigabe zeitlich prüfen.

**Voraussetzungen** Virtueller Adapter, Pumpenmodus und Anlagenprofil.

**Auslöser** Testimpuls oder virtueller Plan.

**Normalablauf** 1. Profil und Durchflussbedingung auswählen. 2. Impuls vorbereiten. 3. Flanken, Nachlauf und Quittungen beobachten.

**Fehlerpfade** Bei fehlender Bedingung Freigabe sperren. Konflikt oder ausbleibende Quittung protokollieren.

**Ergebnis** Zeitfolge und Ablehnungsgrund sind am virtuellen Adapter nachvollziehbar.

## UC-0009 · Störung und Wiederanlauf

```yaml
requirements: [SAFE-01, SAFE-02, SAFE-03, SAFE-04, SAFE-05, SAFE-06, SAFE-07, SAFE-08, RUN-01, RUN-02, RUN-03, RUN-04, RUN-05, RUN-06, ARC-03, ARC-04, OPT-07]
```

**Akteur** Verantwortliche Person am Prüfstand

**Ziel** Ausfallverhalten vor einer möglichen Übernahme beurteilen.

**Voraussetzungen** Simulation mit Schutzprofil. Physische Nachweise liegen außerhalb der Simulation.

**Auslöser** Interlock, Sensorverlust, Dienstabbruch oder HA-Neustart.

**Normalablauf** 1. Fehler injizieren. 2. Reaktion und Grundcode prüfen. 3. Zustand vor Wiederaufnahme abgleichen.

**Fehlerpfade** Ungeklärtes Abschalten oder fehlende Schutzinformation blockiert normale Wiederaufnahme. Abgelaufene Impulse verwerfen.

**Ergebnis** Entscheidungsprotokoll und Endzustand sind prüfbar. Reale Freigabe bleibt separat.

## UC-0010 · Thermisches Modell untersuchen

```yaml
requirements: [MOD-01, MOD-02, MOD-03, MOD-04, MOD-05, PHY-01, PHY-02, PHY-03, PHY-04, WAT-01, WAT-02, WAT-03, WAT-04, WAT-05, WAT-06, MAT-01, MAT-02, MAT-03, MAT-04, MAT-05, MAT-06, IDN-01, IDN-02, IDN-03, IDN-04, IDN-05, EST-01, EST-02, EST-03, EST-05]
```

**Akteur** Modellentwickler

**Ziel** Wärmeübergänge und Unsicherheiten erklären.

**Voraussetzungen** Parametrierter Raumgraph und zeitlich passende Eingangsdaten.

**Auslöser** Neue Parametrierung oder Messreihe.

**Normalablauf** 1. Randbedingungen prüfen. 2. Wärme-, Wasser- und Luftpfade simulieren. 3. Freie Vorhersage gegen Beobachtungen vergleichen.

**Fehlerpfade** Bei unbekannter Skala nur relative Größen bewerten. Unbeobachtbare Parameter markieren.

**Ergebnis** Ergebnisse enthalten Modellgrenzen und nachvollziehbare Energieflüsse.

## UC-0011 · Kandidat lernen und zurücknehmen

```yaml
requirements: [LRN-01, LRN-02, LRN-03, LRN-04, LRN-05, LRN-06, LRN-07, LRN-08, SET-03, SET-05, SET-06, API-01, API-04, ARC-06]
```

**Akteur** Modellverantwortliche Person

**Ziel** Kandidaten getrennt vom aktiven Modell bewerten.

**Voraussetzungen** Lokal eingerichteter Rechendienst, synthetischer Prüfstand und freigegebene Datensätze.

**Auslöser** Lernauftrag oder Drifthinweis.

**Normalablauf** 1. Zeitblöcke trennen. 2. Kandidat berechnen. 3. Validierung und Schattenbetrieb prüfen. 4. Revision kontrolliert übernehmen oder zurücknehmen.

**Fehlerpfade** Fehlerhafte Kandidaten und veraltete Aufträge verwerfen. Vorherigen Stand verfügbar halten.

**Ergebnis** Aktive Modellversion und Entscheidungsgründe sind sichtbar.

## UC-0012 · Heizplanung simulieren

```yaml
requirements: [MPC-01, MPC-02, MPC-03, MPC-04, MPC-05, MPC-06, MPC-07, MPC-08, OPT-01, OPT-02, OPT-03, OPT-04, OPT-05, OPT-06, OPT-07, API-02, API-03, EST-07, UI-04, DEF-04, COM-02, COM-03]
```

**Akteur** Planungsverantwortliche Person

**Ziel** Erreichbarkeit, Vorheizbedarf und Nachwärme prüfen.

**Voraussetzungen** Virtuelle Anlage mit zulässigem Modell, Zielen und Störgrößen.

**Auslöser** Neue Planung oder geändertes Ziel.

**Normalablauf** 1. Vorschau erstellen. 2. Grenzen über die Impulsdauer hinaus prüfen. 3. Ersten zulässigen Schritt virtuell übernehmen.

**Fehlerpfade** Unzulässige oder veraltete Pläne ablehnen. Unerreichbare Ziele und Zeitbudget ausweisen.

**Ergebnis** Plan, verbleibende Zielverletzung und Auswahlgrund sind überprüfbar.

## UC-0013 · Zählerstände auswerten

```yaml
requirements: [ENE-01, ENE-02, ENE-03, ENE-04, ENE-05, ENE-06, ENE-07, ENE-08, WAT-06]
```

**Akteur** Betreiber

**Ziel** Energie über ein belegtes Intervall vergleichen.

**Voraussetzungen** Bekannte Messgrenze, Einheit und datierte Ablesungen.

**Auslöser** Weitere Ablesung.

**Normalablauf** 1. Wert mit Zeit und Quelle eingeben. 2. Intervall abgrenzen. 3. Schätzung und Messung getrennt prüfen.

**Fehlerpfade** Zählerrücksetzung oder unklare Bilanzgrenze als Störung behandeln. Ohne Skala keine gemessenen kWh behaupten.

**Ergebnis** Bericht nennt Messgrenze, Datenbasis und Einschränkungen.

## UC-0014 · Sichern, aktualisieren und wiederherstellen

```yaml
requirements: [NFR-01, NFR-02, NFR-03, NFR-04, NFR-05, NFR-06, NFR-07, NFR-08, ARC-01, ARC-06, REQ-OPS-0001]
```

**Akteur** HA-Administrator

**Ziel** Nach einem Update einen konsistenten Projektstand behalten.

**Voraussetzungen** Projektzugriff, getrenntes Sicherungsziel und kompatible Version.

**Auslöser** Geplantes Update oder Wiederherstellung.

**Normalablauf** 1. Konsistente Kopie erzeugen. 2. In getrennter Testumgebung wiederherstellen. 3. Revisionen und geladene Oberfläche prüfen.

**Fehlerpfade** Beschädigte Kopie ablehnen. Bei Inkompatibilität passiv bleiben und auf passenden gesicherten Stand zurückgehen.

**Ergebnis** Wiederhergestellte Daten und Versionen stimmen mit der Sicherung überein.

## UC-0015 · Außerbetriebnahme und Verantwortungswechsel

```yaml
requirements: [SET-07, SAFE-08, ARC-03, ARC-04, NFR-04, NFR-05]
```

**Akteur** Anlagenverantwortliche Person und Administrator

**Ziel** Schreibverantwortung eindeutig halten und private Daten kontrolliert behandeln.

**Voraussetzungen** Berechtigung, Sicherungsentscheidung und dokumentierte Zuständigkeit.

**Auslöser** Stilllegung oder geplante künftige Übernahme.

**Normalablauf** 1. Betriebsart und aktive Schreiber erfassen. 2. Projekt sichern und getrennt prüfen. 3. Integration stilllegen. 4. Datenlöschung gesondert entscheiden.

**Fehlerpfade** Bei unklarer Zuständigkeit keine Übernahme. Fehlende Freigaben als offen dokumentieren. Löschung nicht automatisch auslösen.

**Ergebnis** Status, Sicherung und verbleibende Datenbestände sind festgehalten. Ein Pilotbericht erteilt keine reale Schaltfreigabe.

## UC-0016 · Mit wenigen Messwerten beginnen

```yaml
requirements: [REQ-PLN-0031, REQ-PLN-0032, REQ-PLN-0033, REQ-PLN-0034, REQ-PLN-0040]
```

**Akteur** HA-Administrator

**Ziel** Eine neue Wohnung mit zunächst unbekannten Raum- und Rohrmaßen einschätzen.

**Voraussetzungen** Unbelegte Einrichtung in OBSERVE, je Zone ein eigener Raumfühler und bestätigbare Anforderungen von Pumpe und Ventilen.

**Auslöser** Die ersten Messwerte oder ein weiterer beobachteter Einzelimpuls liegen vor.

**Normalablauf** 1. Schnellstart wählen und Zuordnungen prüfen. 2. Unbekannte Maße leer lassen und bestätigen. 3. Herkunft, Unsicherheit und Trend nach einem Einzelimpuls prüfen. 4. Nach dem Nachlauf und weiteren vergleichbaren Impulsen die Schätzung erneut ablesen. 5. Mit einem Komfortprogramm den vorläufigen Bedarf prüfen. 6. Sobald Maße und Sensoren vorliegen, den Übergang zum Vollmodell prüfen und gegebenenfalls alle Zonen gemeinsam übernehmen.

**Fehlerpfade** Unterbrochene Historie und überlagerte Anforderungen begrenzen den Nachweis. Ohne frische Temperatur fehlt die aktuelle Vorschau.

**Ergebnis** Vorläufige Temperaturprognosen und die Herkunft ihrer Parameter sind sichtbar. Das Modell erteilt keine Anlagenfreigabe.

## UC-0017 · Betreuten Einzelimpuls überwachen

```yaml
requirements: [REQ-PLN-0035, REQ-PLN-0036, REQ-PLN-0037, REQ-PLN-0038, REQ-PLN-0039]
```

**Akteur** HA-Administrator und örtlich verantwortliche Fachperson

**Ziel** Einen örtlich abgenommenen Impuls genau einer Zone unter Aufsicht verfolgen.

**Voraussetzungen** Geprüfte Pumpengruppe, unabhängige Schutztechnik, vollständige Standortabnahme und exklusive Schreibzuständigkeit.

**Auslöser** Die Fachperson hat einen einmaligen Test oder Planimpuls am Standort freigegeben.

**Normalablauf** 1. Lokale Datei und Betriebsart getrennt bestätigen. 2. Reale Ausgänge, Zone und Dauer prüfen. 3. Den Einzelimpuls bestätigen und danach örtlich freigeben. 4. Anlauf, Lauf, Pumpen-Aus und Nachlauf bis zum Abschluss überwachen.

**Fehlerpfade** Bei unklarem Zustand keine neue Freigabe erteilen. Bei fehlender Stoppbestätigung ist die unabhängige örtliche Sicherung maßgeblich. Eine offene Abschaltung nach Neustart vor Ort klären.

**Ergebnis** Der betreute Einzelauftrag endet ohne automatischen Wiederanlauf. Dauerbetrieb und eine allgemeine Anlagenübernahme bleiben außerhalb dieses Ablaufs.
