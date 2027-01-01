# ThermoTwin · Gesamtansicht

Erzeugt aus den [Fachquellen](../README.md). Änderungen dort pflegen.
[Systemgrenzen](../systemgrenzen.md) · [Begriffe](../begriffe.md) · [Quellen und offene Fragen](../quellen.md) · [Nachweisindex](nachweismatrix.md) · [Lücken](luecken.md)

## Inhalt

- [Ursprüngliche Kapitel](#kapitel)
- [Abläufe](#uses)
- [Anforderungen](#rules)
  - [Aktoren und hydraulische Ablaufplanung](#TIM-03)
  - [Aktuelle Produktzusagen für OBSERVE, Installation und PILOT](#REQ-DAT-0001)
  - [Komfort, Zeitpläne und Lüftung](#SCH-01)
  - [Datenvertrag und Historie](#DAT-01)
  - [Thermisches und hydraulisches Modell](#MOD-01)
  - [Einrichtung, Bedienoberfläche und Schnittstellen](#SET-01)
  - [Prognosen, Lernen, Planung und Energie](#EST-01)
  - [Sicherheit und lokale Betriebszustände](#SAFE-01)
  - [System und Konfiguration](#SYS-01)
- [Architekturentscheidungen](#decisions)
- [Abnahmeszenarien](#scenarios)

<a id="kapitel"></a>

## Ursprüngliche Kapitel

Abschnitte ohne eigene Regel dokumentieren den Kontext. Die Prüfaufbauten stehen unter [Abnahmeszenarien](#scenarios).

<a id="kapitel-1"></a>

### 1 Geltungsbereich und Systemgrenzen

[SYS-01](gesamt.md#SYS-01) · [SYS-02](gesamt.md#SYS-02) · [SYS-03](gesamt.md#SYS-03) · [SYS-04](gesamt.md#SYS-04) · [SYS-05](gesamt.md#SYS-05) · [SYS-06](gesamt.md#SYS-06)

<a id="kapitel-2"></a>

### 2 Architektur und Verantwortlichkeiten

[ARC-01](gesamt.md#ARC-01) · [ARC-02](gesamt.md#ARC-02) · [ARC-03](gesamt.md#ARC-03) · [ARC-04](gesamt.md#ARC-04) · [ARC-05](gesamt.md#ARC-05) · [ARC-06](gesamt.md#ARC-06)

<a id="kapitel-3"></a>

### 3 Konfigurationsmodell und Beziehungen

[CFG-01](gesamt.md#CFG-01) · [CFG-02](gesamt.md#CFG-02) · [CFG-03](gesamt.md#CFG-03) · [CFG-04](gesamt.md#CFG-04) · [CFG-05](gesamt.md#CFG-05)

<a id="kapitel-4"></a>

### 4 Sensoren und Datenqualität

[DAT-01](gesamt.md#DAT-01) · [DAT-02](gesamt.md#DAT-02) · [DAT-03](gesamt.md#DAT-03) · [DAT-04](gesamt.md#DAT-04)

<a id="kapitel-5"></a>

### 5 Historienimport und Datenvertrag

[HIS-01](gesamt.md#HIS-01) · [HIS-02](gesamt.md#HIS-02) · [HIS-03](gesamt.md#HIS-03) · [HIS-04](gesamt.md#HIS-04) · [HIS-05](gesamt.md#HIS-05) · [HIS-06](gesamt.md#HIS-06) · [HIS-07](gesamt.md#HIS-07) · [HIS-08](gesamt.md#HIS-08)

<a id="kapitel-6"></a>

### 6 Raumprogramme und Wochenpläne

[SCH-01](gesamt.md#SCH-01) · [SCH-02](gesamt.md#SCH-02) · [SCH-03](gesamt.md#SCH-03) · [SCH-04](gesamt.md#SCH-04) · [SCH-05](gesamt.md#SCH-05) · [SCH-06](gesamt.md#SCH-06) · [SCH-07](gesamt.md#SCH-07)

<a id="kapitel-7"></a>

### 7 Zeitbehandlung und Bewohnerausnahmen

[TIM-03](gesamt.md#TIM-03) · [TIM-01](gesamt.md#TIM-01) · [TIM-02](gesamt.md#TIM-02) · [OVR-01](gesamt.md#OVR-01) · [OVR-02](gesamt.md#OVR-02) · [OVR-03](gesamt.md#OVR-03) · [OVR-04](gesamt.md#OVR-04) · [OCC-01](gesamt.md#OCC-01) · [OCC-02](gesamt.md#OCC-02)

<a id="kapitel-8"></a>

### 8 Aktorvertrag und zwei Pumpenmodi

[ACT-01](gesamt.md#ACT-01) · [ACT-02](gesamt.md#ACT-02) · [ACT-03](gesamt.md#ACT-03) · [ACT-04](gesamt.md#ACT-04) · [ACT-05](gesamt.md#ACT-05) · [ACT-06](gesamt.md#ACT-06) · [ACT-07](gesamt.md#ACT-07)

<a id="kapitel-9"></a>

### 9 Synchronisierte PWM mit variabler Periode

[PWM-01](gesamt.md#PWM-01) · [PWM-02](gesamt.md#PWM-02) · [PWM-03](gesamt.md#PWM-03) · [PWM-04](gesamt.md#PWM-04) · [PWM-05](gesamt.md#PWM-05) · [PWM-06](gesamt.md#PWM-06)

<a id="kapitel-10"></a>

### 10 Hydraulische Ablaufplanung

[HYD-01](gesamt.md#HYD-01) · [HYD-02](gesamt.md#HYD-02) · [HYD-03](gesamt.md#HYD-03) · [HYD-04](gesamt.md#HYD-04) · [HYD-05](gesamt.md#HYD-05) · [HYD-06](gesamt.md#HYD-06)

<a id="kapitel-11"></a>

### 11 Betriebsgrenzen und Mindestschutz

[SAFE-01](gesamt.md#SAFE-01) · [SAFE-02](gesamt.md#SAFE-02) · [SAFE-03](gesamt.md#SAFE-03) · [SAFE-04](gesamt.md#SAFE-04) · [SAFE-05](gesamt.md#SAFE-05) · [SAFE-06](gesamt.md#SAFE-06) · [SAFE-07](gesamt.md#SAFE-07) · [SAFE-08](gesamt.md#SAFE-08)

<a id="kapitel-12"></a>

### 12 Betriebszustände und Rückfallregelung

[RUN-01](gesamt.md#RUN-01) · [RUN-02](gesamt.md#RUN-02) · [RUN-03](gesamt.md#RUN-03) · [RUN-04](gesamt.md#RUN-04) · [RUN-05](gesamt.md#RUN-05) · [RUN-06](gesamt.md#RUN-06)

<a id="kapitel-13"></a>

### 13 Thermisches Modell und Zustandsgrößen

[MOD-01](gesamt.md#MOD-01) · [MOD-02](gesamt.md#MOD-02) · [MOD-03](gesamt.md#MOD-03) · [MOD-04](gesamt.md#MOD-04) · [MOD-05](gesamt.md#MOD-05)

<a id="kapitel-14"></a>

### 14 Wärmebilanzen und physikalische Bedingungen

[PHY-01](gesamt.md#PHY-01) · [PHY-02](gesamt.md#PHY-02) · [PHY-03](gesamt.md#PHY-03) · [PHY-04](gesamt.md#PHY-04)

<a id="kapitel-15"></a>

### 15 Hydraulik und Temperaturbeobachtung im Modell

[WAT-01](gesamt.md#WAT-01) · [WAT-02](gesamt.md#WAT-02) · [WAT-03](gesamt.md#WAT-03) · [WAT-04](gesamt.md#WAT-04) · [WAT-05](gesamt.md#WAT-05) · [WAT-06](gesamt.md#WAT-06)

<a id="kapitel-16"></a>

### 16 Identifizierbarkeit und Modellgrenzen

[IDN-01](gesamt.md#IDN-01) · [IDN-02](gesamt.md#IDN-02) · [IDN-03](gesamt.md#IDN-03) · [IDN-04](gesamt.md#IDN-04) · [IDN-05](gesamt.md#IDN-05)

<a id="kapitel-17"></a>

### 17 Initiales Setup und Inbetriebnahme

[SET-01](gesamt.md#SET-01) · [SET-02](gesamt.md#SET-02) · [SET-03](gesamt.md#SET-03) · [SET-04](gesamt.md#SET-04) · [SET-05](gesamt.md#SET-05) · [SET-06](gesamt.md#SET-06) · [SET-07](gesamt.md#SET-07)

<a id="kapitel-18"></a>

### 18 Zustandsschätzung und laufende Prognosen

[EST-01](gesamt.md#EST-01) · [EST-02](gesamt.md#EST-02) · [EST-03](gesamt.md#EST-03) · [EST-04](gesamt.md#EST-04) · [EST-05](gesamt.md#EST-05) · [EST-06](gesamt.md#EST-06) · [EST-07](gesamt.md#EST-07)

<a id="kapitel-19"></a>

### 19 Nachlernen und Modellfreigabe

[LRN-01](gesamt.md#LRN-01) · [LRN-02](gesamt.md#LRN-02) · [LRN-03](gesamt.md#LRN-03) · [LRN-04](gesamt.md#LRN-04) · [LRN-05](gesamt.md#LRN-05) · [LRN-06](gesamt.md#LRN-06) · [LRN-07](gesamt.md#LRN-07) · [LRN-08](gesamt.md#LRN-08)

<a id="kapitel-20"></a>

### 20 Vorausschauende Regelung und Zielfunktion

[MPC-01](gesamt.md#MPC-01) · [MPC-02](gesamt.md#MPC-02) · [MPC-03](gesamt.md#MPC-03) · [MPC-04](gesamt.md#MPC-04) · [MPC-05](gesamt.md#MPC-05) · [MPC-06](gesamt.md#MPC-06) · [MPC-07](gesamt.md#MPC-07) · [MPC-08](gesamt.md#MPC-08)

<a id="kapitel-21"></a>

### 21 Planer und numerische Umsetzung

[OPT-01](gesamt.md#OPT-01) · [OPT-02](gesamt.md#OPT-02) · [OPT-03](gesamt.md#OPT-03) · [OPT-04](gesamt.md#OPT-04) · [OPT-05](gesamt.md#OPT-05) · [OPT-06](gesamt.md#OPT-06) · [OPT-07](gesamt.md#OPT-07)

<a id="kapitel-22"></a>

### 22 Lüftung und Luftqualität

[AIR-01](gesamt.md#AIR-01) · [AIR-02](gesamt.md#AIR-02) · [AIR-03](gesamt.md#AIR-03) · [AIR-04](gesamt.md#AIR-04) · [AIR-05](gesamt.md#AIR-05) · [AIR-06](gesamt.md#AIR-06) · [AIR-07](gesamt.md#AIR-07) · [AIR-08](gesamt.md#AIR-08) · [AIR-09](gesamt.md#AIR-09)

<a id="kapitel-23"></a>

### 23 Energiebezug und überprüfbare Einsparungen

[ENE-01](gesamt.md#ENE-01) · [ENE-02](gesamt.md#ENE-02) · [ENE-03](gesamt.md#ENE-03) · [ENE-04](gesamt.md#ENE-04) · [ENE-05](gesamt.md#ENE-05) · [ENE-06](gesamt.md#ENE-06) · [ENE-07](gesamt.md#ENE-07) · [ENE-08](gesamt.md#ENE-08)

<a id="kapitel-24"></a>

### 24 Schnittstelle zwischen Integration und Rechendienst

[API-01](gesamt.md#API-01) · [API-02](gesamt.md#API-02) · [API-03](gesamt.md#API-03) · [API-04](gesamt.md#API-04) · [API-05](gesamt.md#API-05)

<a id="kapitel-25"></a>

### 25 Bedienung und Home Assistant Entitäten

[UI-01](gesamt.md#UI-01) · [UI-02](gesamt.md#UI-02) · [UI-03](gesamt.md#UI-03) · [UI-04](gesamt.md#UI-04) · [UI-05](gesamt.md#UI-05) · [UI-06](gesamt.md#UI-06)

<a id="kapitel-26"></a>

### 26 Betrieb, Datenschutz und Softwarequalität

[NFR-01](gesamt.md#NFR-01) · [NFR-03](gesamt.md#NFR-03) · [NFR-04](gesamt.md#NFR-04) · [NFR-05](gesamt.md#NFR-05) · [NFR-06](gesamt.md#NFR-06) · [NFR-07](gesamt.md#NFR-07) · [NFR-02](gesamt.md#NFR-02) · [NFR-08](gesamt.md#NFR-08)

<a id="kapitel-27"></a>

### 27 Standardwerte und zwingende Standortparameter

[PAR-01](gesamt.md#PAR-01)

<a id="kapitel-28"></a>

### 28 Abnahmetests für Struktur, Daten und Programme

Kontext oder Prüfabschnitt ohne eigene Regel-ID.

<a id="kapitel-29"></a>

### 29 Abnahmetests für Ansteuerung und Ausfälle

Kontext oder Prüfabschnitt ohne eigene Regel-ID.

<a id="kapitel-30"></a>

### 30 Abnahmetests für Modell und Lernen

Kontext oder Prüfabschnitt ohne eigene Regel-ID.

<a id="kapitel-31"></a>

### 31 Abnahmetests für Planung, Lüftung und Energie

Kontext oder Prüfabschnitt ohne eigene Regel-ID.

<a id="kapitel-32"></a>

### 32 Abnahmetests für Schnittstellen und Lieferung

Kontext oder Prüfabschnitt ohne eigene Regel-ID.

<a id="kapitel-33"></a>

### 33 Qualitätsprofil und Freigabe im Gebäude

Kontext oder Prüfabschnitt ohne eigene Regel-ID.

<a id="kapitel-34"></a>

### 34 Lieferpakete und Umsetzungsreihenfolge

Kontext oder Prüfabschnitt ohne eigene Regel-ID.

<a id="kapitel-35"></a>

### 35 Offene Standortparameter

Kontext oder Prüfabschnitt ohne eigene Regel-ID.

<a id="kapitel-36"></a>

### 36 Konfigurationsbeispiel und Validierungsregeln

Kontext oder Prüfabschnitt ohne eigene Regel-ID.

<a id="kapitel-37"></a>

### 37 Quellen und Nachvollziehbarkeit

Kontext oder Prüfabschnitt ohne eigene Regel-ID.

<a id="kapitel-38"></a>

### 38 Relative Komfortziele und Endzeitlogik

[COM-01](gesamt.md#COM-01) · [COM-02](gesamt.md#COM-02) · [COM-03](gesamt.md#COM-03) · [COM-04](gesamt.md#COM-04) · [COM-05](gesamt.md#COM-05) · [COM-06](gesamt.md#COM-06)

<a id="kapitel-39"></a>

### 39 Lüftungszustände und Modellbehandlung

[VNT-01](gesamt.md#VNT-01) · [VNT-02](gesamt.md#VNT-02) · [VNT-03](gesamt.md#VNT-03) · [VNT-04](gesamt.md#VNT-04) · [VNT-05](gesamt.md#VNT-05) · [VNT-06](gesamt.md#VNT-06)

<a id="kapitel-40"></a>

### 40 Raummatrix und Luftaustausch

[MAT-01](gesamt.md#MAT-01) · [MAT-02](gesamt.md#MAT-02) · [MAT-03](gesamt.md#MAT-03) · [MAT-04](gesamt.md#MAT-04) · [MAT-05](gesamt.md#MAT-05) · [MAT-06](gesamt.md#MAT-06)

<a id="kapitel-41"></a>

### 41 Lüftungsmuster und vorausschauende Energie

[ANT-01](gesamt.md#ANT-01) · [ANT-02](gesamt.md#ANT-02) · [ANT-03](gesamt.md#ANT-03) · [ANT-04](gesamt.md#ANT-04) · [ANT-05](gesamt.md#ANT-05) · [ANT-06](gesamt.md#ANT-06)

<a id="kapitel-42"></a>

### 42 Parameterprofile und Ersatzwerte

[DEF-01](gesamt.md#DEF-01) · [DEF-02](gesamt.md#DEF-02) · [DEF-03](gesamt.md#DEF-03) · [DEF-04](gesamt.md#DEF-04) · [DEF-05](gesamt.md#DEF-05) · [DEF-06](gesamt.md#DEF-06)

<a id="kapitel-43"></a>

### 43 Ergänzende Abnahme: Komfort und Lüftung

Kontext oder Prüfabschnitt ohne eigene Regel-ID.

<a id="kapitel-44"></a>

### 44 Ergänzende Abnahme: Matrix, Lernen, Parameter

Kontext oder Prüfabschnitt ohne eigene Regel-ID.

<a id="kapitel-45"></a>

### 45 Adaptive Pumpenansteuerung und Periodendauer

[PMP-01](gesamt.md#PMP-01) · [PMP-02](gesamt.md#PMP-02) · [PMP-03](gesamt.md#PMP-03) · [PMP-04](gesamt.md#PMP-04) · [PMP-05](gesamt.md#PMP-05) · [PMP-06](gesamt.md#PMP-06)

<a id="kapitel-46"></a>

### 46 Abnahme der Pumpenplanung und ergänzende Quellen

Kontext oder Prüfabschnitt ohne eigene Regel-ID.

<a id="uses"></a>

## Abläufe


<a id="UC-0001"></a>

### UC-0001 · Installation und Betriebsart

**Akteur** HA-Administrator

**Ziel** Integration ohne Eingriff in die Anlage einrichten.

**Voraussetzungen** Unterstützte Core-Version, geprüftes Paket und Administrationszugriff.

**Auslöser** Neue Installation oder Update.

**Normalablauf** 1. Paketversion prüfen. 2. Integration installieren und HA neu starten. 3. OBSERVE wählen und Befugnisse kontrollieren.

**Fehlerpfade** Bei unbekannter Version Installation abbrechen. Bei Startfehlern zum gesicherten Stand zurückkehren.

**Ergebnis** Betriebsart und Version sind erkennbar. Im Beobachtungsmodus entstehen keine Heizbefehle.

[Quelle](../../../docs/anforderungen/anwendungsfaelle/ablaeufe.md) · [SET-01](gesamt.md#SET-01) · [SET-02](gesamt.md#SET-02) · [SYS-01](gesamt.md#SYS-01) · [SYS-02](gesamt.md#SYS-02) · [SYS-03](gesamt.md#SYS-03) · [SYS-04](gesamt.md#SYS-04) · [SYS-05](gesamt.md#SYS-05) · [SYS-06](gesamt.md#SYS-06) · [ARC-01](gesamt.md#ARC-01) · [UI-01](gesamt.md#UI-01) · [NFR-06](gesamt.md#NFR-06) · [NFR-07](gesamt.md#NFR-07) · [REQ-SAFE-0001](gesamt.md#REQ-SAFE-0001) · [REQ-OPS-0001](gesamt.md#REQ-OPS-0001)

<a id="UC-0002"></a>

### UC-0002 · Anlage modellieren

**Akteur** Administrator der Simulation oder des lokalen OBSERVE-Systems

**Ziel** Räume, Kreise, gemeinsame Ausgänge und thermische Beziehungen konfigurieren.

**Voraussetzungen** Virtuelle Anlage oder lokales OBSERVE mit zugänglichem Recorder und aktueller Revision.

**Auslöser** Ersteinrichtung, Änderung der Zuordnung oder fällige Nachprüfung.

**Normalablauf** 1. Räume und Zonen anlegen. 2. Kreise und Stellgruppen zuordnen. 3. Parameter samt Herkunft prüfen und speichern. 4. In OBSERVE den Historienlauf bestätigen, Prüfzeiträume und Fehler je Zone vergleichen und erst danach geeignete Ergebnisse übernehmen. 5. Optional die automatische Nachprüfung verfolgen oder beenden.

**Fehlerpfade** Ungültige Beziehungen und überholte Revision ablehnen. Entwurf mit neuem Stand abgleichen. Bei fehlenden Daten den bisherigen Stand erhalten, bei Quellwechsel neu prüfen.

**Ergebnis** Nach erneutem Laden gelten die gespeicherten Beziehungen unter stabilen IDs.

[Quelle](../../../docs/anforderungen/anwendungsfaelle/ablaeufe.md) · [CFG-01](gesamt.md#CFG-01) · [CFG-02](gesamt.md#CFG-02) · [CFG-03](gesamt.md#CFG-03) · [CFG-04](gesamt.md#CFG-04) · [CFG-05](gesamt.md#CFG-05) · [SYS-05](gesamt.md#SYS-05) · [PAR-01](gesamt.md#PAR-01) · [DEF-01](gesamt.md#DEF-01) · [DEF-05](gesamt.md#DEF-05) · [DEF-06](gesamt.md#DEF-06) · [API-05](gesamt.md#API-05) · [REQ-PLN-0025](gesamt.md#REQ-PLN-0025) · [REQ-PLN-0026](gesamt.md#REQ-PLN-0026) · [REQ-PLN-0027](gesamt.md#REQ-PLN-0027) · [REQ-PLN-0028](gesamt.md#REQ-PLN-0028)

<a id="UC-0003"></a>

### UC-0003 · Messsignale beobachten

**Akteur** Berechtigter Betreiber

**Ziel** Messquellen und Lücken erkennen.

**Voraussetzungen** OBSERVE ist geladen, lokale Sensoren sind verfügbar.

**Auslöser** Neue Bindung, Umbenennung oder Verlust der Aufzeichnung.

**Normalablauf** 1. Signal und Einheit zuordnen. 2. Auf Recorder-Prüfung warten. 3. Aufteilung und Datenqualität kontrollieren.

**Fehlerpfade** Fehlt der Nachweis, Journal verwenden. Unsichere Identität getrennt halten. Nicht verfügbare Werte als Lücke anzeigen.

**Ergebnis** Zählung und Signalstatus lassen sich auch ohne Modell ablesen.

[Quelle](../../../docs/anforderungen/anwendungsfaelle/ablaeufe.md) · [DAT-01](gesamt.md#DAT-01) · [DAT-02](gesamt.md#DAT-02) · [DAT-03](gesamt.md#DAT-03) · [DAT-04](gesamt.md#DAT-04) · [HIS-01](gesamt.md#HIS-01) · [HIS-03](gesamt.md#HIS-03) · [NFR-04](gesamt.md#NFR-04) · [REQ-DAT-0001](gesamt.md#REQ-DAT-0001) · [REQ-DAT-0002](gesamt.md#REQ-DAT-0002) · [REQ-DAT-0004](gesamt.md#REQ-DAT-0004) · [REQ-DAT-0005](gesamt.md#REQ-DAT-0005) · [REQ-SAFE-0001](gesamt.md#REQ-SAFE-0001)

<a id="UC-0004"></a>

### UC-0004 · Historie übernehmen

**Akteur** Datenverantwortliche Person

**Ziel** Einen begrenzten Zeitraum wiederholbar auswerten.

**Voraussetzungen** Leseberechtigung, ausgewählte Signale und Zeitgrenzen.

**Auslöser** Importauftrag.

**Normalablauf** 1. Inventar prüfen. 2. Vorzustand und Änderungen übernehmen. 3. Abdeckung und Herkunft prüfen.

**Fehlerpfade** Bei Abbruch nur bestätigte Blöcke anerkennen. Bei Einheitenwechsel Verlauf trennen. Wiederholung auf Duplikate prüfen.

**Ergebnis** Zeitlich zugeordnete Messungen und ein Qualitätsbericht sind vorhanden.

[Quelle](../../../docs/anforderungen/anwendungsfaelle/ablaeufe.md) · [HIS-01](gesamt.md#HIS-01) · [HIS-02](gesamt.md#HIS-02) · [HIS-03](gesamt.md#HIS-03) · [HIS-04](gesamt.md#HIS-04) · [HIS-05](gesamt.md#HIS-05) · [HIS-06](gesamt.md#HIS-06) · [HIS-07](gesamt.md#HIS-07) · [HIS-08](gesamt.md#HIS-08) · [DAT-01](gesamt.md#DAT-01) · [DAT-02](gesamt.md#DAT-02)

<a id="UC-0005"></a>

### UC-0005 · Passive Raumprognose vergleichen

**Akteur** Bewohner mit Lesezugriff

**Ziel** Prognose und später gemessenes Stundenmittel vergleichen.

**Voraussetzungen** OBSERVE mit gültigem Prognoseprofil und passenden Signalen.

**Auslöser** Stundengrenze oder Öffnen der Karte.

**Normalablauf** 1. Horizont und Zielstunde lesen. 2. Qualität prüfen. 3. Bei konfiguriertem SHADOW-Vergleich die Heizdauer je Ventilgruppe mit der Basis ohne neuen Impuls vergleichen. 4. Bei hinterlegtem Testband Heizintervalle und verbleibende Zielkonflikte mit und ohne Lüftung lesen. 5. Bei aktivierter Gesamtvorschau Pumpenzeiten, parallele Gruppen und Nachlauf am Folgetag vergleichen. 6. Bei laufender Neuplanung beobachtete und nächste modellierte Gruppen, Fenster und Wetterabdeckung unterscheiden. 7. Bei aktivierter Stabilisierung Mindestzeiten, Gruppenwechsel und mögliche Unterbrechungen mit der freien Variante vergleichen. Bei einer Lüftung die Grundlage der Schließzeit, die Erholungsfrist und den verbleibenden Abstand zum Minimum prüfen. Falls aktiviert, die bereits berücksichtigte Bodenwärme und die Pumpenvorschläge für dieselben vier Viertelstunden vergleichen. 8. Für regulär ausgegebene Prognosen nach Ende der Zielstunde Istwert und Fehler vergleichen. 9. Als Administrator die erste Stunde mit ausgewählten Zonen und Prüfgrenzen virtuell durchspielen und offene Standortnachweise festhalten.

**Fehlerpfade** Bei unzureichender Historie vereinfachte Prognose kennzeichnen. Bei abweichender Identität oder fehlendem Beleg kein bestätigtes Ergebnis ausgeben. Ein fehlender SHADOW-Vergleich sperrt die reguläre Prognose nicht.

**Ergebnis** Ausgabe und Nachmessung bleiben getrennt nachvollziehbar.

[Quelle](../../../docs/anforderungen/anwendungsfaelle/ablaeufe.md) · [EST-04](gesamt.md#EST-04) · [EST-06](gesamt.md#EST-06) · [UI-05](gesamt.md#UI-05) · [REQ-PLN-0001](gesamt.md#REQ-PLN-0001) · [REQ-DAT-0003](gesamt.md#REQ-DAT-0003) · [REQ-DAT-0006](gesamt.md#REQ-DAT-0006) · [REQ-PLN-0003](gesamt.md#REQ-PLN-0003) · [REQ-PLN-0005](gesamt.md#REQ-PLN-0005) · [REQ-PLN-0006](gesamt.md#REQ-PLN-0006) · [REQ-PLN-0007](gesamt.md#REQ-PLN-0007) · [REQ-PLN-0008](gesamt.md#REQ-PLN-0008) · [REQ-PLN-0009](gesamt.md#REQ-PLN-0009) · [REQ-PLN-0010](gesamt.md#REQ-PLN-0010) · [REQ-PLN-0011](gesamt.md#REQ-PLN-0011) · [REQ-PLN-0012](gesamt.md#REQ-PLN-0012) · [REQ-PLN-0013](gesamt.md#REQ-PLN-0013) · [REQ-PLN-0014](gesamt.md#REQ-PLN-0014) · [REQ-PLN-0015](gesamt.md#REQ-PLN-0015) · [REQ-PLN-0016](gesamt.md#REQ-PLN-0016) · [REQ-PLN-0017](gesamt.md#REQ-PLN-0017) · [REQ-PLN-0018](gesamt.md#REQ-PLN-0018) · [REQ-PLN-0019](gesamt.md#REQ-PLN-0019) · [REQ-PLN-0020](gesamt.md#REQ-PLN-0020) · [REQ-PLN-0021](gesamt.md#REQ-PLN-0021) · [REQ-PLN-0030](gesamt.md#REQ-PLN-0030) · [REQ-PLN-0041](gesamt.md#REQ-PLN-0041) · [REQ-PLN-0042](gesamt.md#REQ-PLN-0042)

<a id="UC-0006"></a>

### UC-0006 · Lüftung und Energie beurteilen

**Akteur** Bewohner

**Ziel** Lüftungsbedarf und möglichen Wärmeverlust einordnen.

**Voraussetzungen** Raumprofil und konfigurierte Innen-, Außen- und Luftqualitätssignale.

**Auslöser** Steigender CO₂-Wert oder Kontaktwechsel.

**Normalablauf** 1. Messung und Trend prüfen. 2. Bedingten Verlust und erwarteten Zusatzbedarf je Horizont lesen. 3. Spätere Öffnung getrennt prüfen.

**Fehlerpfade** Ohne aktuelle Messung Bedarf unbekannt lassen. Fehlende Volumen- oder Temperaturangaben nicht als Nullverlust ausgeben.

**Ergebnis** Passiver Ausblick mit Unsicherheit. Empfehlungen im Zielvertrag begründen keine automatische Lüftung.

[Quelle](../../../docs/anforderungen/anwendungsfaelle/ablaeufe.md) · [AIR-01](gesamt.md#AIR-01) · [AIR-02](gesamt.md#AIR-02) · [AIR-03](gesamt.md#AIR-03) · [AIR-04](gesamt.md#AIR-04) · [AIR-05](gesamt.md#AIR-05) · [AIR-06](gesamt.md#AIR-06) · [AIR-07](gesamt.md#AIR-07) · [AIR-08](gesamt.md#AIR-08) · [AIR-09](gesamt.md#AIR-09) · [ANT-01](gesamt.md#ANT-01) · [ANT-02](gesamt.md#ANT-02) · [ANT-03](gesamt.md#ANT-03) · [ANT-04](gesamt.md#ANT-04) · [ANT-05](gesamt.md#ANT-05) · [ANT-06](gesamt.md#ANT-06) · [VNT-01](gesamt.md#VNT-01) · [VNT-02](gesamt.md#VNT-02) · [VNT-03](gesamt.md#VNT-03) · [VNT-04](gesamt.md#VNT-04) · [VNT-05](gesamt.md#VNT-05) · [VNT-06](gesamt.md#VNT-06) · [MAT-04](gesamt.md#MAT-04) · [ENE-01](gesamt.md#ENE-01) · [REQ-PLN-0002](gesamt.md#REQ-PLN-0002) · [REQ-PLN-0004](gesamt.md#REQ-PLN-0004)

<a id="UC-0007"></a>

### UC-0007 · Zeitprogramm und Ausnahme ändern

**Akteur** Bearbeitungsberechtigter Bewohner

**Ziel** Wirksame Komfortgrenzen für einen Zeitpunkt prüfen.

**Voraussetzungen** Simulation mit Raum oder SHADOW mit Luftzone. In SHADOW konfiguriert der Administrator die Vorgaben. Die Schalterbedienung folgt den HA-Entitätsrechten.

**Auslöser** Geänderter Wochenablauf oder befristete Ausnahme.

**Normalablauf** 1. Nominalwert und Abstände festlegen. 2. Geteilte Nutzung kontrollieren. 3. Speichern und Wochenvorschau prüfen. 4. In SHADOW ein befristetes Programm über den zugehörigen Schalter starten, den Zustand und das Ende prüfen.

**Fehlerpfade** Bei Konflikt neu laden und Entwurf abgleichen. Ungültige Abstände ablehnen. Unbekannte Präsenz ergibt keine Abwesenheit.

**Ergebnis** Wirksames Band und Ende der Ausnahme sind je Zeitpunkt nachvollziehbar. Der Programmschalter fällt bei Ablauf auf AUS zurück. SHADOW bleibt ohne Aktorzugriff.

[Quelle](../../../docs/anforderungen/anwendungsfaelle/ablaeufe.md) · [SCH-01](gesamt.md#SCH-01) · [SCH-02](gesamt.md#SCH-02) · [SCH-03](gesamt.md#SCH-03) · [SCH-04](gesamt.md#SCH-04) · [SCH-05](gesamt.md#SCH-05) · [SCH-06](gesamt.md#SCH-06) · [SCH-07](gesamt.md#SCH-07) · [TIM-01](gesamt.md#TIM-01) · [TIM-02](gesamt.md#TIM-02) · [OVR-01](gesamt.md#OVR-01) · [OVR-02](gesamt.md#OVR-02) · [OVR-03](gesamt.md#OVR-03) · [OVR-04](gesamt.md#OVR-04) · [OCC-01](gesamt.md#OCC-01) · [OCC-02](gesamt.md#OCC-02) · [COM-01](gesamt.md#COM-01) · [COM-02](gesamt.md#COM-02) · [COM-03](gesamt.md#COM-03) · [COM-04](gesamt.md#COM-04) · [COM-05](gesamt.md#COM-05) · [COM-06](gesamt.md#COM-06) · [UI-02](gesamt.md#UI-02) · [UI-03](gesamt.md#UI-03) · [UI-06](gesamt.md#UI-06) · [REQ-PLN-0022](gesamt.md#REQ-PLN-0022) · [REQ-PLN-0023](gesamt.md#REQ-PLN-0023) · [REQ-PLN-0024](gesamt.md#REQ-PLN-0024) · [REQ-PLN-0029](gesamt.md#REQ-PLN-0029)

<a id="UC-0008"></a>

### UC-0008 · Virtuellen Pumpenimpuls prüfen

**Akteur** Inbetriebnehmer der Simulation

**Ziel** Ventilbewegung und Pumpenfreigabe zeitlich prüfen.

**Voraussetzungen** Virtueller Adapter, Pumpenmodus und Anlagenprofil.

**Auslöser** Testimpuls oder virtueller Plan.

**Normalablauf** 1. Profil und Durchflussbedingung auswählen. 2. Impuls vorbereiten. 3. Flanken, Nachlauf und Quittungen beobachten.

**Fehlerpfade** Bei fehlender Bedingung Freigabe sperren. Konflikt oder ausbleibende Quittung protokollieren.

**Ergebnis** Zeitfolge und Ablehnungsgrund sind am virtuellen Adapter nachvollziehbar.

[Quelle](../../../docs/anforderungen/anwendungsfaelle/ablaeufe.md) · [ACT-01](gesamt.md#ACT-01) · [ACT-02](gesamt.md#ACT-02) · [ACT-03](gesamt.md#ACT-03) · [ACT-04](gesamt.md#ACT-04) · [ACT-05](gesamt.md#ACT-05) · [ACT-06](gesamt.md#ACT-06) · [ACT-07](gesamt.md#ACT-07) · [PWM-01](gesamt.md#PWM-01) · [PWM-02](gesamt.md#PWM-02) · [PWM-03](gesamt.md#PWM-03) · [PWM-04](gesamt.md#PWM-04) · [PWM-05](gesamt.md#PWM-05) · [PWM-06](gesamt.md#PWM-06) · [HYD-01](gesamt.md#HYD-01) · [HYD-02](gesamt.md#HYD-02) · [HYD-03](gesamt.md#HYD-03) · [HYD-04](gesamt.md#HYD-04) · [HYD-05](gesamt.md#HYD-05) · [HYD-06](gesamt.md#HYD-06) · [PMP-01](gesamt.md#PMP-01) · [PMP-02](gesamt.md#PMP-02) · [PMP-03](gesamt.md#PMP-03) · [PMP-04](gesamt.md#PMP-04) · [PMP-05](gesamt.md#PMP-05) · [PMP-06](gesamt.md#PMP-06) · [TIM-03](gesamt.md#TIM-03) · [DEF-02](gesamt.md#DEF-02) · [DEF-03](gesamt.md#DEF-03) · [ARC-02](gesamt.md#ARC-02) · [ARC-05](gesamt.md#ARC-05) · [SET-04](gesamt.md#SET-04)

<a id="UC-0009"></a>

### UC-0009 · Störung und Wiederanlauf

**Akteur** Verantwortliche Person am Prüfstand

**Ziel** Ausfallverhalten vor einer möglichen Übernahme beurteilen.

**Voraussetzungen** Simulation mit Schutzprofil. Physische Nachweise liegen außerhalb der Simulation.

**Auslöser** Interlock, Sensorverlust, Dienstabbruch oder HA-Neustart.

**Normalablauf** 1. Fehler injizieren. 2. Reaktion und Grundcode prüfen. 3. Zustand vor Wiederaufnahme abgleichen.

**Fehlerpfade** Ungeklärtes Abschalten oder fehlende Schutzinformation blockiert normale Wiederaufnahme. Abgelaufene Impulse verwerfen.

**Ergebnis** Entscheidungsprotokoll und Endzustand sind prüfbar. Reale Freigabe bleibt separat.

[Quelle](../../../docs/anforderungen/anwendungsfaelle/ablaeufe.md) · [SAFE-01](gesamt.md#SAFE-01) · [SAFE-02](gesamt.md#SAFE-02) · [SAFE-03](gesamt.md#SAFE-03) · [SAFE-04](gesamt.md#SAFE-04) · [SAFE-05](gesamt.md#SAFE-05) · [SAFE-06](gesamt.md#SAFE-06) · [SAFE-07](gesamt.md#SAFE-07) · [SAFE-08](gesamt.md#SAFE-08) · [RUN-01](gesamt.md#RUN-01) · [RUN-02](gesamt.md#RUN-02) · [RUN-03](gesamt.md#RUN-03) · [RUN-04](gesamt.md#RUN-04) · [RUN-05](gesamt.md#RUN-05) · [RUN-06](gesamt.md#RUN-06) · [ARC-03](gesamt.md#ARC-03) · [ARC-04](gesamt.md#ARC-04) · [OPT-07](gesamt.md#OPT-07)

<a id="UC-0010"></a>

### UC-0010 · Thermisches Modell untersuchen

**Akteur** Modellentwickler

**Ziel** Wärmeübergänge und Unsicherheiten erklären.

**Voraussetzungen** Parametrierter Raumgraph und zeitlich passende Eingangsdaten.

**Auslöser** Neue Parametrierung oder Messreihe.

**Normalablauf** 1. Randbedingungen prüfen. 2. Wärme-, Wasser- und Luftpfade simulieren. 3. Freie Vorhersage gegen Beobachtungen vergleichen.

**Fehlerpfade** Bei unbekannter Skala nur relative Größen bewerten. Unbeobachtbare Parameter markieren.

**Ergebnis** Ergebnisse enthalten Modellgrenzen und nachvollziehbare Energieflüsse.

[Quelle](../../../docs/anforderungen/anwendungsfaelle/ablaeufe.md) · [MOD-01](gesamt.md#MOD-01) · [MOD-02](gesamt.md#MOD-02) · [MOD-03](gesamt.md#MOD-03) · [MOD-04](gesamt.md#MOD-04) · [MOD-05](gesamt.md#MOD-05) · [PHY-01](gesamt.md#PHY-01) · [PHY-02](gesamt.md#PHY-02) · [PHY-03](gesamt.md#PHY-03) · [PHY-04](gesamt.md#PHY-04) · [WAT-01](gesamt.md#WAT-01) · [WAT-02](gesamt.md#WAT-02) · [WAT-03](gesamt.md#WAT-03) · [WAT-04](gesamt.md#WAT-04) · [WAT-05](gesamt.md#WAT-05) · [WAT-06](gesamt.md#WAT-06) · [MAT-01](gesamt.md#MAT-01) · [MAT-02](gesamt.md#MAT-02) · [MAT-03](gesamt.md#MAT-03) · [MAT-04](gesamt.md#MAT-04) · [MAT-05](gesamt.md#MAT-05) · [MAT-06](gesamt.md#MAT-06) · [IDN-01](gesamt.md#IDN-01) · [IDN-02](gesamt.md#IDN-02) · [IDN-03](gesamt.md#IDN-03) · [IDN-04](gesamt.md#IDN-04) · [IDN-05](gesamt.md#IDN-05) · [EST-01](gesamt.md#EST-01) · [EST-02](gesamt.md#EST-02) · [EST-03](gesamt.md#EST-03) · [EST-05](gesamt.md#EST-05)

<a id="UC-0011"></a>

### UC-0011 · Kandidat lernen und zurücknehmen

**Akteur** Modellverantwortliche Person

**Ziel** Kandidaten getrennt vom aktiven Modell bewerten.

**Voraussetzungen** Lokal eingerichteter Rechendienst, synthetischer Prüfstand und freigegebene Datensätze.

**Auslöser** Lernauftrag oder Drifthinweis.

**Normalablauf** 1. Zeitblöcke trennen. 2. Kandidat berechnen. 3. Validierung und Schattenbetrieb prüfen. 4. Revision kontrolliert übernehmen oder zurücknehmen.

**Fehlerpfade** Fehlerhafte Kandidaten und veraltete Aufträge verwerfen. Vorherigen Stand verfügbar halten.

**Ergebnis** Aktive Modellversion und Entscheidungsgründe sind sichtbar.

[Quelle](../../../docs/anforderungen/anwendungsfaelle/ablaeufe.md) · [LRN-01](gesamt.md#LRN-01) · [LRN-02](gesamt.md#LRN-02) · [LRN-03](gesamt.md#LRN-03) · [LRN-04](gesamt.md#LRN-04) · [LRN-05](gesamt.md#LRN-05) · [LRN-06](gesamt.md#LRN-06) · [LRN-07](gesamt.md#LRN-07) · [LRN-08](gesamt.md#LRN-08) · [SET-03](gesamt.md#SET-03) · [SET-05](gesamt.md#SET-05) · [SET-06](gesamt.md#SET-06) · [API-01](gesamt.md#API-01) · [API-04](gesamt.md#API-04) · [ARC-06](gesamt.md#ARC-06)

<a id="UC-0012"></a>

### UC-0012 · Heizplanung simulieren

**Akteur** Planungsverantwortliche Person

**Ziel** Erreichbarkeit, Vorheizbedarf und Nachwärme prüfen.

**Voraussetzungen** Virtuelle Anlage mit zulässigem Modell, Zielen und Störgrößen.

**Auslöser** Neue Planung oder geändertes Ziel.

**Normalablauf** 1. Vorschau erstellen. 2. Grenzen über die Impulsdauer hinaus prüfen. 3. Ersten zulässigen Schritt virtuell übernehmen.

**Fehlerpfade** Unzulässige oder veraltete Pläne ablehnen. Unerreichbare Ziele und Zeitbudget ausweisen.

**Ergebnis** Plan, verbleibende Zielverletzung und Auswahlgrund sind überprüfbar.

[Quelle](../../../docs/anforderungen/anwendungsfaelle/ablaeufe.md) · [MPC-01](gesamt.md#MPC-01) · [MPC-02](gesamt.md#MPC-02) · [MPC-03](gesamt.md#MPC-03) · [MPC-04](gesamt.md#MPC-04) · [MPC-05](gesamt.md#MPC-05) · [MPC-06](gesamt.md#MPC-06) · [MPC-07](gesamt.md#MPC-07) · [MPC-08](gesamt.md#MPC-08) · [OPT-01](gesamt.md#OPT-01) · [OPT-02](gesamt.md#OPT-02) · [OPT-03](gesamt.md#OPT-03) · [OPT-04](gesamt.md#OPT-04) · [OPT-05](gesamt.md#OPT-05) · [OPT-06](gesamt.md#OPT-06) · [OPT-07](gesamt.md#OPT-07) · [API-02](gesamt.md#API-02) · [API-03](gesamt.md#API-03) · [EST-07](gesamt.md#EST-07) · [UI-04](gesamt.md#UI-04) · [DEF-04](gesamt.md#DEF-04) · [COM-02](gesamt.md#COM-02) · [COM-03](gesamt.md#COM-03)

<a id="UC-0013"></a>

### UC-0013 · Zählerstände auswerten

**Akteur** Betreiber

**Ziel** Energie über ein belegtes Intervall vergleichen.

**Voraussetzungen** Bekannte Messgrenze, Einheit und datierte Ablesungen.

**Auslöser** Weitere Ablesung.

**Normalablauf** 1. Wert mit Zeit und Quelle eingeben. 2. Intervall abgrenzen. 3. Schätzung und Messung getrennt prüfen.

**Fehlerpfade** Zählerrücksetzung oder unklare Bilanzgrenze als Störung behandeln. Ohne Skala keine gemessenen kWh behaupten.

**Ergebnis** Bericht nennt Messgrenze, Datenbasis und Einschränkungen.

[Quelle](../../../docs/anforderungen/anwendungsfaelle/ablaeufe.md) · [ENE-01](gesamt.md#ENE-01) · [ENE-02](gesamt.md#ENE-02) · [ENE-03](gesamt.md#ENE-03) · [ENE-04](gesamt.md#ENE-04) · [ENE-05](gesamt.md#ENE-05) · [ENE-06](gesamt.md#ENE-06) · [ENE-07](gesamt.md#ENE-07) · [ENE-08](gesamt.md#ENE-08) · [WAT-06](gesamt.md#WAT-06)

<a id="UC-0014"></a>

### UC-0014 · Sichern, aktualisieren und wiederherstellen

**Akteur** HA-Administrator

**Ziel** Nach einem Update einen konsistenten Projektstand behalten.

**Voraussetzungen** Projektzugriff, getrenntes Sicherungsziel und kompatible Version.

**Auslöser** Geplantes Update oder Wiederherstellung.

**Normalablauf** 1. Konsistente Kopie erzeugen. 2. In getrennter Testumgebung wiederherstellen. 3. Revisionen und geladene Oberfläche prüfen.

**Fehlerpfade** Beschädigte Kopie ablehnen. Bei Inkompatibilität passiv bleiben und auf passenden gesicherten Stand zurückgehen.

**Ergebnis** Wiederhergestellte Daten und Versionen stimmen mit der Sicherung überein.

[Quelle](../../../docs/anforderungen/anwendungsfaelle/ablaeufe.md) · [NFR-01](gesamt.md#NFR-01) · [NFR-02](gesamt.md#NFR-02) · [NFR-03](gesamt.md#NFR-03) · [NFR-04](gesamt.md#NFR-04) · [NFR-05](gesamt.md#NFR-05) · [NFR-06](gesamt.md#NFR-06) · [NFR-07](gesamt.md#NFR-07) · [NFR-08](gesamt.md#NFR-08) · [ARC-01](gesamt.md#ARC-01) · [ARC-06](gesamt.md#ARC-06) · [REQ-OPS-0001](gesamt.md#REQ-OPS-0001)

<a id="UC-0015"></a>

### UC-0015 · Außerbetriebnahme und Verantwortungswechsel

**Akteur** Anlagenverantwortliche Person und Administrator

**Ziel** Schreibverantwortung eindeutig halten und private Daten kontrolliert behandeln.

**Voraussetzungen** Berechtigung, Sicherungsentscheidung und dokumentierte Zuständigkeit.

**Auslöser** Stilllegung oder geplante künftige Übernahme.

**Normalablauf** 1. Betriebsart und aktive Schreiber erfassen. 2. Projekt sichern und getrennt prüfen. 3. Integration stilllegen. 4. Datenlöschung gesondert entscheiden.

**Fehlerpfade** Bei unklarer Zuständigkeit keine Übernahme. Fehlende Freigaben als offen dokumentieren. Löschung nicht automatisch auslösen.

**Ergebnis** Status, Sicherung und verbleibende Datenbestände sind festgehalten. Ein Pilotbericht erteilt keine reale Schaltfreigabe.

[Quelle](../../../docs/anforderungen/anwendungsfaelle/ablaeufe.md) · [SET-07](gesamt.md#SET-07) · [SAFE-08](gesamt.md#SAFE-08) · [ARC-03](gesamt.md#ARC-03) · [ARC-04](gesamt.md#ARC-04) · [NFR-04](gesamt.md#NFR-04) · [NFR-05](gesamt.md#NFR-05)

<a id="UC-0016"></a>

### UC-0016 · Mit wenigen Messwerten beginnen

**Akteur** HA-Administrator

**Ziel** Eine neue Wohnung mit zunächst unbekannten Raum- und Rohrmaßen einschätzen.

**Voraussetzungen** Unbelegte Einrichtung in OBSERVE, je Zone ein eigener Raumfühler und bestätigbare Anforderungen von Pumpe und Ventilen.

**Auslöser** Die ersten Messwerte oder ein weiterer beobachteter Einzelimpuls liegen vor.

**Normalablauf** 1. Schnellstart wählen und Zuordnungen prüfen. 2. Unbekannte Maße leer lassen und bestätigen. 3. Herkunft, Unsicherheit und Trend nach einem Einzelimpuls prüfen. 4. Nach dem Nachlauf und weiteren vergleichbaren Impulsen die Schätzung erneut ablesen. 5. Mit einem Komfortprogramm den vorläufigen Bedarf prüfen. 6. Sobald Maße und Sensoren vorliegen, den Übergang zum Vollmodell prüfen und gegebenenfalls alle Zonen gemeinsam übernehmen.

**Fehlerpfade** Unterbrochene Historie und überlagerte Anforderungen begrenzen den Nachweis. Ohne frische Temperatur fehlt die aktuelle Vorschau.

**Ergebnis** Vorläufige Temperaturprognosen und die Herkunft ihrer Parameter sind sichtbar. Das Modell erteilt keine Anlagenfreigabe.

[Quelle](../../../docs/anforderungen/anwendungsfaelle/ablaeufe.md) · [REQ-PLN-0031](gesamt.md#REQ-PLN-0031) · [REQ-PLN-0032](gesamt.md#REQ-PLN-0032) · [REQ-PLN-0033](gesamt.md#REQ-PLN-0033) · [REQ-PLN-0034](gesamt.md#REQ-PLN-0034) · [REQ-PLN-0040](gesamt.md#REQ-PLN-0040)

<a id="UC-0017"></a>

### UC-0017 · Betreuten Einzelimpuls überwachen

**Akteur** HA-Administrator und örtlich verantwortliche Fachperson

**Ziel** Einen örtlich abgenommenen Impuls genau einer Zone unter Aufsicht verfolgen.

**Voraussetzungen** Geprüfte Pumpengruppe, unabhängige Schutztechnik, vollständige Standortabnahme und exklusive Schreibzuständigkeit.

**Auslöser** Die Fachperson hat einen einmaligen Test oder Planimpuls am Standort freigegeben.

**Normalablauf** 1. Lokale Datei und Betriebsart getrennt bestätigen. 2. Reale Ausgänge, Zone und Dauer prüfen. 3. Den Einzelimpuls bestätigen und danach örtlich freigeben. 4. Anlauf, Lauf, Pumpen-Aus und Nachlauf bis zum Abschluss überwachen.

**Fehlerpfade** Bei unklarem Zustand keine neue Freigabe erteilen. Bei fehlender Stoppbestätigung ist die unabhängige örtliche Sicherung maßgeblich. Eine offene Abschaltung nach Neustart vor Ort klären.

**Ergebnis** Der betreute Einzelauftrag endet ohne automatischen Wiederanlauf. Dauerbetrieb und eine allgemeine Anlagenübernahme bleiben außerhalb dieses Ablaufs.

[Quelle](../../../docs/anforderungen/anwendungsfaelle/ablaeufe.md) · [REQ-PLN-0035](gesamt.md#REQ-PLN-0035) · [REQ-PLN-0036](gesamt.md#REQ-PLN-0036) · [REQ-PLN-0037](gesamt.md#REQ-PLN-0037) · [REQ-PLN-0038](gesamt.md#REQ-PLN-0038) · [REQ-PLN-0039](gesamt.md#REQ-PLN-0039)

<a id="rules"></a>

## Anforderungen


### Aktoren und hydraulische Ablaufplanung


<a id="TIM-03"></a>

#### TIM-03 · Monotone Pumpenperioden

*Zielvertrag · ACT · Systemuhr und Neustart*

[Quelle](../../../docs/anforderungen/fachbereiche/act.md) · SRC-0001 · S · [Kapitel 7](#kapitel-7) · [Nachweise](nachweismatrix.md#TIM-03)

Pumpenperioden werden über eine gespeicherte UTC-Epoche und innerhalb eines laufenden Prozesses mit monotoner Zeit geführt. Sommerzeitwechsel verändern die konfigurierte Periodendauer nicht. Bei einem Uhrsprung größer 30 Sekunden werden zukünftige Befehle verworfen und sicher neu geplant.

**Abnahme** Bei Zeitumstellung bleiben Periodenabstände unverändert. Ein Uhrsprung von 31 s verwirft künftige Befehle und löst gesicherte Neuplanung aus. Die UTC-Epoche ist nach Neustart verfügbar.

Anwendungsfälle · [UC-0008](gesamt.md#UC-0008)

Entscheidungen · —

Abnahme · [AT-05](gesamt.md#AT-05)

<a id="ACT-01"></a>

#### ACT-01 · Binäre Ventilbefehle und Polarität

*Zielvertrag · ACT · Ventiladapter*

[Quelle](../../../docs/anforderungen/fachbereiche/act.md) · SRC-0001 · U · [Kapitel 8](#kapitel-8) · [Nachweise](nachweismatrix.md#ACT-01)

Ventile werden ausschließlich mit logischen Befehlen 0 und 100 Prozent angesteuert. Ein Aktoradapter übersetzt diese in die erforderlichen HA-Aktionen. Öffnen/Schließen wird ausdrücklich auf stromlos geschlossen oder stromlos offen abgebildet. Der Zahlenwert allein beweist keine physische Stellung.

**Abnahme** Für stromlos offen und stromlos geschlossen entsteht jeweils die richtige HA-Aktion aus 0 oder 100 %. Der Adapter lehnt Zwischenwerte ab und bestätigt aus dem Zahlenwert keine mechanische Stellung.

Anwendungsfälle · [UC-0008](gesamt.md#UC-0008)

Entscheidungen · —

Abnahme · [AT-07](gesamt.md#AT-07)

<a id="ACT-02"></a>

#### ACT-02 · Externe Pumpen-PWM

*Zielvertrag · ACT · Pumpenmodus EXTERNAL_DUTY*

[Quelle](../../../docs/anforderungen/fachbereiche/act.md) · SRC-0001 · U · [Kapitel 8](#kapitel-8) · [Nachweise](nachweismatrix.md#ACT-02)

EXTERNAL_DUTY verwendet den vorhandenen Pumpen-DutyCycle von 0 bis 100 Prozent. Die vorhandene Hardware beziehungsweise Automation erzeugt daraus die PWM. Die neue Regelung erzeugt in diesem Modus keine zweite PWM. Ventile bleiben während der gewählten Freigabe auf 0 oder 100 Prozent.

**Abnahme** Ein Auftrag von 37 % wird als DutyCycle weitergegeben. Der Adapter erzeugt keine eigenen Pumpenflanken und schreibt an Ventile ausschließlich 0 oder 100 %.

Anwendungsfälle · [UC-0008](gesamt.md#UC-0008)

Entscheidungen · —

Abnahme · [AT-07](gesamt.md#AT-07) · [AT-35](gesamt.md#AT-35)

<a id="ACT-03"></a>

#### ACT-03 · Interne Pumpen-PWM

*Zielvertrag · ACT · Pumpenmodus INTERNAL_PWM*

[Quelle](../../../docs/anforderungen/fachbereiche/act.md) · SRC-0001 · U · [Kapitel 8](#kapitel-8) · [Nachweise](nachweismatrix.md#ACT-03)

INTERNAL_PWM schreibt ausschließlich 0 oder 100 Prozent an den Pumpenadapter. Die Grundperiode period_s ist konfigurierbar, Standard 1800 Sekunden. Ein interner DutyCycle bleibt Planungsgröße und wird nicht als Zwischenwert an den Aktor gesendet. Periodenwechsel erfolgen kontrolliert nach Kapitel 45.

**Abnahme** Ein geplanter DutyCycle von 37 % erzeugt am Pumpenadapter ausschließlich 0 und 100 %. Die Periode ist standardmäßig 1800 s, akzeptiert gültige Änderungen und wechselt unter Einhaltung der Aktormindestzeiten.

Anwendungsfälle · [UC-0008](gesamt.md#UC-0008)

Entscheidungen · —

Abnahme · [AT-07](gesamt.md#AT-07) · [AT-35](gesamt.md#AT-35)

<a id="ACT-04"></a>

#### ACT-04 · Qualifizierung der Pumpenendpunkte

*Zielvertrag · ACT · Inbetriebnahme des Pumpenadapters*

[Quelle](../../../docs/anforderungen/fachbereiche/act.md) · SRC-0001 · S · [Kapitel 8](#kapitel-8) · [Nachweise](nachweismatrix.md#ACT-04)

Vor Freigabe von INTERNAL_PWM MUSS der Adapter nachweisen, dass 0 und 100 innerhalb einer qualifizierten Befehlslatenz wirksam werden und keine unbekannte Rest-PWM überlagert bleibt. Ist das nicht gegeben, wird dieser Modus gesperrt. EXTERNAL_DUTY bleibt nur bei geprüftem Abschaltverhalten möglich.

Ein Wechsel des Pumpenmodus verwirft den laufenden Plan, fordert Pumpen-Aus an und prüft Stillstand gemäß Adapter. Erst nach Herstellung des zulässigen hydraulischen Ausgangszustands wird der Modus gespeichert und neu geplant. Die bisherige externe PWM-Phase wird nur mit Nachweis übernommen.

**Abnahme** Verzögertes oder von unbekannter Rest-PWM überlagertes 0/100-Signal sperrt INTERNAL_PWM. EXTERNAL_DUTY bleibt nur nach separat bestandenem Abschalttest verfügbar. Ein Moduswechsel verwirft den Altplan und wartet mit der Umschaltung auf bestätigten Stillstand und einen hydraulisch zulässigen Ausgangszustand.

Anwendungsfälle · [UC-0008](gesamt.md#UC-0008)

Entscheidungen · —

Abnahme · [AT-07](gesamt.md#AT-07) · [AT-10](gesamt.md#AT-10)

<a id="ACT-05"></a>

#### ACT-05 · Befehl, Quittung und Wirkung

*Zielvertrag · ACT · Aktorstatus und Diagnose*

[Quelle](../../../docs/anforderungen/fachbereiche/act.md) · SRC-0001 · S · [Kapitel 8](#kapitel-8) · [Nachweise](nachweismatrix.md#ACT-05)

Adapter liefern getrennte Zustände für command_requested, command_acknowledged, electrical_state und hydraulic_state_estimated. Ein erfolgreicher HA-Aktionsaufruf ist keine Pumpenlauf- oder Durchflussbestätigung. Nicht messbare Zustände bleiben als geschätzt gekennzeichnet.

**Abnahme** Eine HA-Quittung ohne Rückmeldung setzt nur den Quittungsstatus. Elektrische Messung und hydraulische Schätzung werden separat aktualisiert. Nicht messbare Zustände sind als Schätzung markiert.

Anwendungsfälle · [UC-0008](gesamt.md#UC-0008)

Entscheidungen · —

Abnahme · [AT-07](gesamt.md#AT-07)

<a id="ACT-06"></a>

#### ACT-06 · Gültigkeit und Wiederholungen von Befehlen

*Zielvertrag · ACT · Aktorprotokoll und Planwechsel*

[Quelle](../../../docs/anforderungen/fachbereiche/act.md) · SRC-0001 · S · [Kapitel 8](#kapitel-8) · [Nachweise](nachweismatrix.md#ACT-06)

Jeder Befehl besitzt command_id, generation, valid_until und target_state. Befehle sind idempotent. Verspätete Bestätigungen aus einer alten Generation dürfen keinen inzwischen verworfenen Plan reaktivieren. Wiederholungen sind auf drei Versuche innerhalb der konfigurierten Latenzgrenze begrenzt.

**Abnahme** Doppelte command_id wirkt einmal. Eine Bestätigung einer alten Generation aktiviert keinen Plan. Nach valid_until wird verworfen. Ein verzögerter Fehlerfall erzeugt höchstens drei Versuche innerhalb der Latenzgrenze.

Anwendungsfälle · [UC-0008](gesamt.md#UC-0008)

Entscheidungen · —

Abnahme · [AT-07](gesamt.md#AT-07)

<a id="ACT-07"></a>

#### ACT-07 · Zeit- und Ausfallprofile für Aktoren

*Zielvertrag · ACT · Ventil- und Pumpenparameter*

[Quelle](../../../docs/anforderungen/fachbereiche/act.md) · SRC-0001 · S · [Kapitel 8](#kapitel-8) · [Nachweise](nachweismatrix.md#ACT-07)

Ventilprofil: open_delay_s, close_delay_s, open_time_constant_s, close_time_constant_s, minimum_dwell_s, Polarität, Rückmeldung und Unsicherheit. Pumpenprofil: Latenz, Mindestlauf-/Pausenzeit, no_flow_operation_allowed und Abschaltverhalten. Fehlende Modellzeiten verwenden gekennzeichnete Ersatzwerte. Nur nicht ersetzbare Betriebsgrenzen blockieren Funktionen (Kapitel 42).

**Abnahme** Jedes genannte Ventil-/Pumpenprofilfeld ist konfigurierbar und lesbar. Fehlende Modellzeiten verwenden gekennzeichnete Ersatzwerte, ein fehlendes unersetzbares Betriebslimit sperrt die betroffene Funktion.

Anwendungsfälle · [UC-0008](gesamt.md#UC-0008)

Entscheidungen · —

Abnahme · [AT-07](gesamt.md#AT-07) · [AT-33](gesamt.md#AT-33)

<a id="PWM-01"></a>

#### PWM-01 · Periodenraster und Soll-Laufzeit

*Zielvertrag · ACT · Synchronisierte Pumpenplanung*

[Quelle](../../../docs/anforderungen/fachbereiche/act.md) · SRC-0001 · S · [Kapitel 9](#kapitel-9) · [Nachweise](nachweismatrix.md#PWM-01)

Für eine konstante konfigurierte Periode P = period_s gilt [t₀ + k·P, t₀ + (k+1)·P). Bei DutyCycle d in Prozent beträgt die angeforderte Pumpenlaufzeit P·d/100 Sekunden. Standard P = 1800 s. Im Normalbetrieb höchstens ein zusammenhängender Pumpenimpuls je Periode. Null Prozent bedeutet keinen Impuls.

**Abnahme** Für P = 1500 s und d = 32 % beträgt die angeforderte Laufzeit 480 s. An jeder Rastergrenze entsteht höchstens ein zusammenhängender Normalimpuls je Periode. Bei d = 0 % entsteht keiner.

Anwendungsfälle · [UC-0008](gesamt.md#UC-0008)

Entscheidungen · —

Abnahme · [AT-05](gesamt.md#AT-05) · [AT-08](gesamt.md#AT-08)

<a id="PWM-02"></a>

#### PWM-02 · Gemeinsame Wahl von Kreisen und Impuls

*Zielvertrag · ACT · Hydraulische PWM-Planung*

[Quelle](../../../docs/anforderungen/fachbereiche/act.md) · SRC-0001 · S · [Kapitel 9](#kapitel-9) · [Nachweise](nachweismatrix.md#PWM-02)

Der Planer wählt Kreismenge, Ventilvorlaufzeit, Pumpenstart und Laufzeit gemeinsam. Bei no_flow_operation_allowed=true darf die Pumpe gleichzeitig mit den Ventilen oder vor sicherer Öffnung anlaufen. Vollständiges Abwarten ist dann eine Optimierungsoption. Ohne diese Anlageneigenschaft gilt der geprüfte Durchflussnachweis (Kapitel 45).

**Abnahme** Ein Plan liefert Kreismenge, Vorbereitung, Pumpenstart und Laufzeit zusammen. Mit geprüfter Nullförderfähigkeit kann vor Vollöffnung gestartet werden, ohne sie erst nach geeignetem Durchflussnachweis.

Anwendungsfälle · [UC-0008](gesamt.md#UC-0008)

Entscheidungen · —

Abnahme · [AT-08](gesamt.md#AT-08) · [AT-36](gesamt.md#AT-36)

<a id="PWM-03"></a>

#### PWM-03 · Ventilnachlauf und letzte Durchflussstrecke

*Zielvertrag · ACT · Ende eines Pumpenimpulses*

[Quelle](../../../docs/anforderungen/fachbereiche/act.md) · SRC-0001 · S · [Kapitel 9](#kapitel-9) · [Nachweise](nachweismatrix.md#PWM-03)

Ventil-Schließverzögerungen werden auch bei einem Befehl von null Prozent weiter modelliert. Die Pumpe muss vor dem letzten Durchflussweg nur dann ausgeschaltet sein, wenn das Anlagenprofil einen offenen Weg verlangt. Unbeabsichtigtes Weiterheizen abgewählter Räume bleibt in beiden Fällen eine Planungsbedingung.

**Abnahme** Mit Schließbefehl bleibt die mechanische Schließdynamik sichtbar. Ein Profil mit Mindestdurchfluss beendet Pumpenbetrieb vor Verlust des letzten Wegs. Beide Profilvarianten prüfen zusätzliche Wärme in abgewählten Räumen.

Anwendungsfälle · [UC-0008](gesamt.md#UC-0008)

Entscheidungen · —

Abnahme · [AT-08](gesamt.md#AT-08)

<a id="PWM-04"></a>

#### PWM-04 · Vorbereitung vor der Periode

*Zielvertrag · ACT · Pumpenzeitbudget und Protokoll*

[Quelle](../../../docs/anforderungen/fachbereiche/act.md) · SRC-0001 · S · [Kapitel 9](#kapitel-9) · [Nachweise](nachweismatrix.md#PWM-04)

Ventilvorbereitung darf vor der Pumpenperiode stattfinden. Ein gewählter späterer Start wird am Periodenende begrenzt. Verlorene Laufzeit wird nicht ungeprüft nachgeholt. Angeforderter und realisierter Pumpen-DutyCycle sowie geschätzte Zeit mit wirksamem Durchfluss werden getrennt protokolliert.

**Abnahme** Ein Ventil darf vor Periodenbeginn vorbereitet werden. Bei einem späten Pumpenstart begrenzt das Periodenende die Laufzeit. Soll-DutyCycle, Ist-DutyCycle und wirksame Durchflusszeit erscheinen getrennt, Restlaufzeit wird nicht ungeprüft übertragen.

Anwendungsfälle · [UC-0008](gesamt.md#UC-0008)

Entscheidungen · —

Abnahme · [AT-08](gesamt.md#AT-08)

<a id="PWM-05"></a>

#### PWM-05 · Kontinuierlicher Pumpenbetrieb

*Zielvertrag · ACT · Volllast und Kreismengenwechsel*

[Quelle](../../../docs/anforderungen/fachbereiche/act.md) · SRC-0001 · S · [Kapitel 9](#kapitel-9) · [Nachweise](nachweismatrix.md#PWM-05)

Bei 100 Prozent und unveränderter Kreismenge darf die Pumpe über Periodengrenzen durchlaufen. Gruppenwechsel verursachen nur die nach Anlagenprofil und Wärmeplanung erforderlichen Pausen. Ein früher Pumpenstart macht geschlossene Kreise nicht sofort wirksam. Der Planer bewertet den tatsächlichen Wärmeverlauf.

**Abnahme** Bei 100 % und gleicher Gruppe bleibt durchgehender Betrieb möglich. Ein Gruppenwechsel erzeugt nur die geprüfte Pause. Bei früherem Start wächst die Heizwirkung mit tatsächlicher Ventilöffnung.

Anwendungsfälle · [UC-0008](gesamt.md#UC-0008)

Entscheidungen · —

Abnahme · [AT-08](gesamt.md#AT-08)

<a id="PWM-06"></a>

#### PWM-06 · Mindestlaufzeit und Mindestpause

*Zielvertrag · ACT · Ausführbare Pumpenimpulse*

[Quelle](../../../docs/anforderungen/fachbereiche/act.md) · SRC-0001 · S · [Kapitel 9](#kapitel-9) · [Nachweise](nachweismatrix.md#PWM-06)

Positive Laufzeiten unter minimum_on_s werden nicht ausgeführt. Der Optimierer wählt einen zulässigen größeren Impuls oder null anhand der Komfortprognose. Keine unkontrollierte Akkumulation eines Wärme- oder Laufzeitdefizits über viele Perioden. Eine erforderliche Pause unter minimum_off_s verhindert den nächsten Start.

**Abnahme** Ein positiver Impuls unter minimum_on_s wird durch null oder einen zulässigen Impuls ersetzt. Mehrperiodentests zeigen keine unkontrollierte Defizitakkumulation. Eine zu kurze Pause verhindert den Folgeimpuls.

Anwendungsfälle · [UC-0008](gesamt.md#UC-0008)

Entscheidungen · —

Abnahme · [AT-08](gesamt.md#AT-08) · [AT-35](gesamt.md#AT-35)

<a id="HYD-01"></a>

#### HYD-01 · Anlagenspezifischer Durchflussnachweis

*Zielvertrag · ACT · Startfreigabe für die Pumpe*

[Quelle](../../../docs/anforderungen/fachbereiche/act.md) · SRC-0001 · U · [Kapitel 10](#kapitel-10) · [Nachweise](nachweismatrix.md#HYD-01)

Die Ablaufsteuerung verlangt für Anlagen ohne Nullförderfreigabe einen qualifizierten Durchflussweg, belegt durch Durchflussmessung, Bypass oder geprüfte Kreiskombination. Die Profilfreigabe für Betrieb ohne gesicherten Durchfluss ist nach PMP-02 anlagenspezifisch.

**Abnahme** Je ein Profil ohne Nullförderfreigabe mit qualifizierter Messung, geprüftem Bypass oder geprüfter Kreiskombination darf starten. In einem vierten Fall ohne einen dieser Nachweise bleibt der Start gesperrt. Die Nullförderfreigabe wird gesondert nach PMP-02 geprüft.

Anwendungsfälle · [UC-0008](gesamt.md#UC-0008)

Entscheidungen · —

Abnahme · [AT-09](gesamt.md#AT-09) · [AT-35](gesamt.md#AT-35)

<a id="HYD-02"></a>

#### HYD-02 · Kreismenge während des Impulses

*Zielvertrag · ACT · Hydraulischer Grundalgorithmus*

[Quelle](../../../docs/anforderungen/fachbereiche/act.md) · SRC-0001 · S · [Kapitel 10](#kapitel-10) · [Nachweise](nachweismatrix.md#HYD-02)

Die beauftragte Kreismenge bleibt im Grundalgorithmus während eines Impulses konstant. Ihre mechanischen Öffnungen dürfen sich dabei entwickeln. Raumleistungen entstehen durch Kreismengen und Pumpenimpulse über mehrere Perioden. Feinere Gruppenwechsel sind zulässig, wenn Hydraulik, Ventilnachlauf und sämtliche oberen Raumgrenzen geprüft werden.

**Abnahme** Der Grundalgorithmus hält die beauftragte Gruppe im Impuls konstant, während das Modell mechanische Bewegungen fortschreibt. Eine feinere Schaltung wird nur freigegeben, wenn Nachlauf, Hydraulik und alle Obergrenzen eingehalten werden.

Anwendungsfälle · [UC-0008](gesamt.md#UC-0008)

Entscheidungen · —

Abnahme · [AT-09](gesamt.md#AT-09)

<a id="HYD-03"></a>

#### HYD-03 · Unterschiedliche Kreiswirkungen

*Zielvertrag · ACT · Gemeinsame Pumpengruppe*

[Quelle](../../../docs/anforderungen/fachbereiche/act.md) · SRC-0001 · S · [Kapitel 10](#kapitel-10) · [Nachweise](nachweismatrix.md#HYD-03)

Der Planer berücksichtigt unterschiedliche Durchflüsse, Ventilverzögerungen und gemeinsame Pumpenwirkung. Heizkreisanteile dürfen nicht aus der Anzahl geöffneter Kreise gleich verteilt werden. Mehrere immer gemeinsam geschaltete Kreise bleiben als identifizierbare Gruppe zusammengefasst.

**Abnahme** Zwei Kreise mit unterschiedlichen effektiven Durchflüssen liefern unterschiedliche Wärmeanteile. Gemeinsam angesteuerte Kreise bleiben bei fehlender unabhängiger Anregung eine identifizierbare Gruppe.

Anwendungsfälle · [UC-0008](gesamt.md#UC-0008)

Entscheidungen · —

Abnahme · [AT-09](gesamt.md#AT-09)

<a id="HYD-04"></a>

#### HYD-04 · Gruppenwechsel unter externer PWM

*Zielvertrag · ACT · EXTERNAL_DUTY bei unsicherer Phase*

[Quelle](../../../docs/anforderungen/fachbereiche/act.md) · SRC-0001 · S · [Kapitel 10](#kapitel-10) · [Nachweise](nachweismatrix.md#HYD-04)

In EXTERNAL_DUTY bleibt die externe PWM-Phase gegebenenfalls unbekannt. Für einen zuverlässig zeitlichen Gruppenwechsel wird zunächst DutyCycle null gesetzt. Der anschließende Start darf bei erlaubtem Nullförderbetrieb schon während der Ventilöffnung erfolgen. Ein bekanntes Pumpen-Aus ist weiterhin Voraussetzung für einen kontrollierten Moduswechsel.

**Abnahme** Bei unbekannter externer Phase geht DutyCycle auf null, bevor die zeitliche Gruppe wechselt. Wiederanlauf vor bestätigter Ventilöffnung folgt der Profilfreigabe. Ein Pumpenmoduswechsel wartet auf bestätigtes Pumpen-Aus.

Anwendungsfälle · [UC-0008](gesamt.md#UC-0008)

Entscheidungen · —

Abnahme · [AT-07](gesamt.md#AT-07) · [AT-09](gesamt.md#AT-09)

<a id="HYD-05"></a>

#### HYD-05 · Mindestdurchfluss ohne Überheizung

*Zielvertrag · ACT · Hydraulische Machbarkeit*

[Quelle](../../../docs/anforderungen/fachbereiche/act.md) · SRC-0001 · S · [Kapitel 10](#kapitel-10) · [Nachweise](nachweismatrix.md#HYD-05)

Ein Mindestdurchfluss gilt nur, soweit ihn das Anlagenprofil verlangt. Er darf nicht durch beliebiges Aufheizen zusätzlicher Räume hergestellt werden. Ist keine zulässige Kombination verfügbar, wird die Anforderung als nicht erfüllbar gemeldet. Erlaubter Pumpenbetrieb ohne Durchfluss ist keine Behauptung wirksamer Heizleistung.

**Abnahme** Ein Raum nahe seiner Obergrenze wird nicht allein zur Herstellung von Mindestdurchfluss zugeschaltet. Ist keine zulässige Gruppe vorhanden, wird der Bedarf als nicht erfüllbar gemeldet. Nullfluss ergibt keinen wirksamen Heizbeitrag.

Anwendungsfälle · [UC-0008](gesamt.md#UC-0008)

Entscheidungen · —

Abnahme · [AT-09](gesamt.md#AT-09)

<a id="HYD-06"></a>

#### HYD-06 · Planersatz während Ventilbewegungen

*Zielvertrag · ACT · Laufende hydraulische Sequenz*

[Quelle](../../../docs/anforderungen/fachbereiche/act.md) · SRC-0001 · S · [Kapitel 10](#kapitel-10) · [Nachweise](nachweismatrix.md#HYD-06)

Neue Pläne dürfen bereits gestartete Ventilbewegungen nicht als rückgängig gemacht betrachten. Die Ablaufsteuerung führt ihren geschätzten mechanischen Zustand fort. Ein neuer Plan ersetzt nur noch nicht ausgeführte Schritte. Sicherheitsunterbrechungen bleiben jederzeit möglich.

Der deterministische Grundablauf prüft Messzustände, Freigaben und Planversion, ermittelt gültige Zielbänder und Wärmespeicher und erzeugt hydraulisch zulässige Kandidaten. Nach Bewertung von Wärmewirkung und Unsicherheit wählt er einen zulässigen befristeten Plan. Er protokolliert Ventilvorbereitung, Start und Pumpenimpuls, prüft Verriegelung, Messfrische und Startfreigabe unmittelbar vor der Ausführung und bricht bei Störungen ab. Neue Daten lösen eine erneute Planung aus.

**Abnahme** Ein neuer Plan startet aus dem geschätzten Ventilzustand des alten Plans und ersetzt nur künftige Schritte. Ein unabhängiger Interlock kann auch die laufende Sequenz unterbrechen. Eine am Startzeitpunkt ungültig gewordene Messung oder blockierte Freigabe verhindert den Impuls.

Anwendungsfälle · [UC-0008](gesamt.md#UC-0008)

Entscheidungen · —

Abnahme · [AT-09](gesamt.md#AT-09) · [AT-37](gesamt.md#AT-37)

<a id="PMP-01"></a>

#### PMP-01 · Änderbare Periodendauer

*Zielvertrag · ACT · Pumpenmodi und DutyCycle-Abrechnung*

[Quelle](../../../docs/anforderungen/fachbereiche/act.md) · SRC-0001 · U · [Kapitel 45](#kapitel-45) · [Nachweise](nachweismatrix.md#PMP-01)

period_s ist ein wesentlicher konfigurierbarer Anlagenparameter mit Standard 1800 s. Positive ganzzahlige Sekunden werden gegen Mindestlauf- und Pausenzeiten sowie ausführbare Impulse geprüft. Beide Pumpenmodi bleiben unterstützt und Ventilbefehle bleiben binär. Angeforderter und realisierter DutyCycle beziehen sich auf die dokumentierte tatsächliche Periode.

**Abnahme** Positive ganzzahlige Sekunden werden gegen Mindestzeiten validiert. Eine gültige neue Periode ändert den Bezugszeitraum der DutyCycle-Angaben. Beide Modi und binäre Ventile bleiben darstellbar.

Anwendungsfälle · [UC-0008](gesamt.md#UC-0008)

Entscheidungen · —

Abnahme · [AT-08](gesamt.md#AT-08) · [AT-35](gesamt.md#AT-35)

<a id="PMP-02"></a>

#### PMP-02 · Explizite Nullförderfreigabe

*Zielvertrag · ACT · Anlagenprofil und Pumpenstart*

[Quelle](../../../docs/anforderungen/fachbereiche/act.md) · SRC-0001 · U · [Kapitel 45](#kapitel-45) · [Nachweise](nachweismatrix.md#PMP-02)

Das Anlagenprofil enthält no_flow_operation_allowed. Ist ein Start ohne sicher geöffnete Ventile ausdrücklich anlagenspezifisch qualifiziert, ist vollständiges Abwarten vor dem Pumpenstart optional. Bei unbekannten Anlagen gilt zunächst false und die Pumpe wartet auf einen ausreichend freigegebenen Durchflussweg. Eine optionale max_no_flow_s begrenzt freigegebenen Nullförderbetrieb. Sonstige Anlagenlimits gelten weiter.

**Abnahme** Ohne gesetzte Freigabe verlangt die Anlage einen qualifizierten Durchflussweg. Mit bestätigter Freigabe ist Start vor vollständiger Öffnung möglich. Konfiguriertes max_no_flow_s begrenzt den Betrieb und bleibt optional.

Anwendungsfälle · [UC-0008](gesamt.md#UC-0008)

Entscheidungen · —

Abnahme · [AT-09](gesamt.md#AT-09) · [AT-35](gesamt.md#AT-35)

<a id="PMP-03"></a>

#### PMP-03 · Pumpenstartstrategien und Restbereitschaft

*Zielvertrag · ACT · Planung bereits vorbereiteter Ventile*

[Quelle](../../../docs/anforderungen/fachbereiche/act.md) · SRC-0001 · S · [Kapitel 45](#kapitel-45) · [Nachweise](nachweismatrix.md#PMP-03)

pump_start_strategy unterstützt adaptive, immediate, fractional und wait. Bezug ist die längste noch verbleibende obere Bereitschaftszeit der gewählten Ventile: obere Totzeit + 3×obere Zeitkonstante abzüglich erfolgter Vorbereitung. immediate wartet null, fractional einen Anteil start_fraction zwischen 0 und 1, wait die ganze Zeit. adaptive vergleicht Modellkandidaten. Ohne belastbares Modell gilt hier fractional mit 0,5. Bereits offene Ventile benötigen keine neue Wartezeit. Diese Heuristik ist änderbar, kein Optimum. Eine erforderliche Durchflussfreigabe hat stets Vorrang.

**Abnahme** Bei 360 s verbleibender oberer Bereitschaft startet immediate nach 0 s, fractional bei Faktor 0,5 nach 180 s und wait nach 360 s. Adaptive vergleicht Kandidaten oder nutzt gekennzeichnete Heuristik. Offene Ventile benötigen keine neue Wartezeit.

Anwendungsfälle · [UC-0008](gesamt.md#UC-0008)

Entscheidungen · —

Abnahme · [AT-33](gesamt.md#AT-33) · [AT-36](gesamt.md#AT-36)

<a id="PMP-04"></a>

#### PMP-04 · Pumpenlaufzeit und nutzbare Heizleistung

*Zielvertrag · ACT · Durchfluss- und Wärmeschätzung*

[Quelle](../../../docs/anforderungen/fachbereiche/act.md) · SRC-0001 · S · [Kapitel 45](#kapitel-45) · [Nachweise](nachweismatrix.md#PMP-04)

Physische Öffnungs-/Schließtotzeiten und Bewegungsverläufe bleiben unverändert im Modell. Ein halber Startaufschub halbiert keine Ventiltotzeit. Pumpenbetrieb, geschätzte Ventilstellung, tatsächlicher beziehungsweise geschätzter Durchfluss und Wärmeeintrag sind getrennte Größen. Laufzeit ohne nutzbaren Durchfluss liefert keine volle Kreisheizleistung. Warme Rohrfühler allein beweisen keinen Durchfluss. Fehlende Rückmeldung erhöht die Unsicherheit.

**Abnahme** Ein Teilimpuls vor nutzbarem Durchfluss liefert keine volle Kreisleistung. Pumpenzustand, Ventilöffnung, Durchfluss und Wärmeeintrag sind separat abrufbar. Ein warmer Fühler allein hält Durchfluss unbekannt.

Anwendungsfälle · [UC-0008](gesamt.md#UC-0008)

Entscheidungen · —

Abnahme · [AT-14](gesamt.md#AT-14) · [AT-36](gesamt.md#AT-36)

<a id="PMP-05"></a>

#### PMP-05 · Gemeinsame adaptive Impulsplanung

*Zielvertrag · ACT · Früher Start, Voröffnung und Gruppenwechsel*

[Quelle](../../../docs/anforderungen/fachbereiche/act.md) · SRC-0001 · S · [Kapitel 45](#kapitel-45) · [Nachweise](nachweismatrix.md#PMP-05)

adaptive plant Ventilbefehle, Pumpenstart und Impulsdauer gemeinsam. Kandidaten umfassen Voröffnung während der vorherigen Pumpenpause sowie Start während teilweiser Öffnung. Innerhalb der vorrangigen Komfort- und Temperaturbedingungen werden Wärmebezug, Pumpenstrom, Aktorverbrauch und Schaltaufwand bewertet. Fehlende Energiemessungen werden als Schätzungen gekennzeichnet. Bei gleicher thermischer Wirkung wird unnütze Pumpenlaufzeit vermieden. Gruppenwechsel bei laufender Pumpe sind bei erlaubtem Nullfluss zulässig, wenn Übergangsdurchflüsse, Nachlaufwärme und Grenzen aller betroffenen Räume berücksichtigt sind.

**Abnahme** Kandidaten bewerten Vorbereitung, Start, Impuls, Wärme, Pumpen- und Aktorenergie sowie Schaltaufwand. Bei gleicher thermischer Wirkung wird unnütze Laufzeit vermieden. Laufender Gruppenwechsel bleibt nur mit geprüften Übergangseffekten und Grenzen zulässig.

Anwendungsfälle · [UC-0008](gesamt.md#UC-0008)

Entscheidungen · —

Abnahme · [AT-20](gesamt.md#AT-20) · [AT-37](gesamt.md#AT-37)

<a id="PMP-06"></a>

#### PMP-06 · Kontrollierter Periodenwechsel

*Gruppe · ACT · Interne oder externe Pumpen-PWM*

[Quelle](../../../docs/anforderungen/fachbereiche/act.md) · SRC-0001 · S · [Kapitel 45](#kapitel-45) · [Nachweise](nachweismatrix.md#PMP-06)

Die Verpflichtungen sind in REQ-ACT-0100, REQ-ACT-0101, REQ-ACT-0102 einzeln beschrieben.

**Abnahme** Die Einzelabnahmen von REQ-ACT-0100, REQ-ACT-0101, REQ-ACT-0102 sind erforderlich.

Anwendungsfälle · [UC-0008](gesamt.md#UC-0008)

Entscheidungen · —

Abnahme · [AT-08](gesamt.md#AT-08) · [AT-37](gesamt.md#AT-37)

Teilregeln · [REQ-ACT-0100](gesamt.md#REQ-ACT-0100) · [REQ-ACT-0101](gesamt.md#REQ-ACT-0101) · [REQ-ACT-0102](gesamt.md#REQ-ACT-0102)

<a id="REQ-ACT-0100"></a>

#### REQ-ACT-0100 · Sicherer interner Periodenwechsel

*Zielvertrag · ACT · Interne oder externe Pumpen-PWM*

[Quelle](../../../docs/anforderungen/fachbereiche/act.md) · SRC-0001 · S · [Kapitel 45](#kapitel-45) · [Nachweise](nachweismatrix.md#REQ-ACT-0100)

In INTERNAL_PWM erzeugt die Integration die konfigurierte Periode. Änderungen werden an einer zulässigen Übergangsstelle mit neuer Zeitbasis übernommen. Laufende Mindestzeiten bleiben erhalten und zusätzliche Kurzimpulse unterbleiben.

**Abnahme** Wechsel der Periode während eines Impulses startet erst am zulässigen Übergang eine neue Zeitbasis und erzeugt keine zusätzliche Flanke innerhalb der laufenden Mindestzeit.

Anwendungsfälle · [UC-0008](gesamt.md#UC-0008)

Entscheidungen · —

Abnahme · [AT-08](gesamt.md#AT-08) · [AT-37](gesamt.md#AT-37)

Ursprung · [PMP-06](gesamt.md#PMP-06)

<a id="REQ-ACT-0101"></a>

#### REQ-ACT-0101 · Reale externe Periode und unbekannte Phase

*Zielvertrag · ACT · Interne oder externe Pumpen-PWM*

[Quelle](../../../docs/anforderungen/fachbereiche/act.md) · SRC-0001 · S · [Kapitel 45](#kapitel-45) · [Nachweise](nachweismatrix.md#REQ-ACT-0101)

In EXTERNAL_DUTY bestimmt die vorhandene PWM ihre tatsächliche Periode und Phase. Der Softwareparameter dokumentiert die real eingestellte Periode. Unbestätigte Änderung und unbekannte Phase bleiben sichtbar.

**Abnahme** Eine externe PWM mit abweichender realer Periode und unbekannter Phase behält ihre Hardware-Einstellung. Die Anzeige weist ihren ungeklärten Synchronisierungsstatus aus.

Anwendungsfälle · [UC-0008](gesamt.md#UC-0008)

Entscheidungen · —

Abnahme · [AT-08](gesamt.md#AT-08) · [AT-37](gesamt.md#AT-37)

Ursprung · [PMP-06](gesamt.md#PMP-06)

<a id="REQ-ACT-0102"></a>

#### REQ-ACT-0102 · Dokumentation der Startwahl und Wirkung

*Zielvertrag · ACT · Interne oder externe Pumpen-PWM*

[Quelle](../../../docs/anforderungen/fachbereiche/act.md) · SRC-0001 · S · [Kapitel 45](#kapitel-45) · [Nachweise](nachweismatrix.md#REQ-ACT-0102)

Entscheidungsprotokoll führt Startstrategie, verwendete Verzögerung, Datenqualität, Pumpenlaufzeit und geschätzte Nutzwirkung. Nullförderfähigkeit folgt dem Anlagenprofil.

**Abnahme** Ein Testimpuls liefert alle Felder und kennzeichnet stillstands- oder rückmeldungsbedingte Unsicherheit.

Anwendungsfälle · [UC-0008](gesamt.md#UC-0008)

Entscheidungen · —

Abnahme · [AT-08](gesamt.md#AT-08) · [AT-37](gesamt.md#AT-37)

Ursprung · [PMP-06](gesamt.md#PMP-06)

### Aktuelle Produktzusagen für OBSERVE, Installation und PILOT


<a id="REQ-DAT-0001"></a>

#### REQ-DAT-0001 · Recorder unabhängig vom Modell prüfen

*verbindlich · DAT · Aktive lokale Messbindungen in OBSERVE*

[Quelle](../../../docs/anforderungen/fachbereiche/aktuell.md) · SRC-0004 · [Nachweise](nachweismatrix.md#REQ-DAT-0001)

OBSERVE prüft beim Start und anschließend jede Minute je aktivem Messsignal den Recorder-Nachweis unabhängig von der Wahl eines Prognoseprofils. Wettervorhersagen gehören zum separaten Archiv.

**Abnahme** Bei unveränderten gültigen Bindungen bleiben die Zähler ohne Profil, mit Schema 1 und mit Schema 2 gleich. Ein Signal außerhalb des Profils wird mitgezählt. Eine gefilterte Entität oder ein Datensatz einer früheren Identität genügt nicht.

Anwendungsfälle · [UC-0003](gesamt.md#UC-0003)

Entscheidungen · [ADR-0002](gesamt.md#ADR-0002)

Abnahme · —

<a id="REQ-DAT-0002"></a>

#### REQ-DAT-0002 · Doppelte Messreihen verhindern

*verbindlich · DAT · OBSERVE nach erfolgreicher Prüfung und bei Ausfall*

[Quelle](../../../docs/anforderungen/fachbereiche/aktuell.md) · SRC-0004 · [Nachweise](nachweismatrix.md#REQ-DAT-0002)

Bei bestätigter Aufzeichnung hält ThermoTwin neue direkte Meldungen flüchtig. Fehlt der Nachweis, schreibt es die neuen Meldungen dieses Signals ins Journal.

**Abnahme** Nach Bestätigung wachsen Ereignis- und Abdeckungszeilen bei weiteren Meldungen nicht. Recorder deaktivieren und eine neue Meldung prüfen. Nach erfolgreicher Wiederprüfung endet das Mitschreiben. Start- und Wechselgrenzen separat betrachten.

Anwendungsfälle · [UC-0003](gesamt.md#UC-0003)

Entscheidungen · [ADR-0002](gesamt.md#ADR-0002)

Abnahme · —

<a id="REQ-DAT-0003"></a>

#### REQ-DAT-0003 · Messidentität beim Istabgleich beachten

*verbindlich · DAT · Abgeschlossene Zielstunde in Schema 2*

[Quelle](../../../docs/anforderungen/fachbereiche/aktuell.md) · SRC-0004 · [Nachweise](nachweismatrix.md#REQ-DAT-0003)

Eine Bestätigung erfordert direkte Beobachtungen oder frische Rohwerte der passenden Identität. Geschätzte Stundenmittel und überalterte Werte liefern keine Bestätigung.

**Abnahme** Bei Ersatz des Sensors oder ausschließlich geschätzter Historie bleibt der Istwert unbekannt. Eine nach der Zielstunde deaktivierte Bindung entwertet den vollständigen direkten Nachweis der früheren Version nicht.

Anwendungsfälle · [UC-0005](gesamt.md#UC-0005)

Entscheidungen · [ADR-0002](gesamt.md#ADR-0002) · [ADR-0003](gesamt.md#ADR-0003)

Abnahme · —

<a id="REQ-SAFE-0001"></a>

#### REQ-SAFE-0001 · Aktorzugriff in OBSERVE sperren

*verbindlich · SAFE · Einrichtung, Betrieb und Neustart von OBSERVE*

[Quelle](../../../docs/anforderungen/fachbereiche/aktuell.md) · SRC-0003 · [Nachweise](nachweismatrix.md#REQ-SAFE-0001)

Die Beobachtung funktioniert ohne Komfortprogramm und darf weder Heizbefehle senden noch virtuelle Steuerfunktionen freischalten.

**Abnahme** Frischen Eintrag und Umstellung prüfen. Die Anzeige bestätigt passive Erfassung. Simulationsbefehle werden zurückgewiesen, es erfolgt kein Stellaufruf.

Anwendungsfälle · [UC-0001](gesamt.md#UC-0001) · [UC-0003](gesamt.md#UC-0003)

Entscheidungen · [ADR-0001](gesamt.md#ADR-0001) · [ADR-0010](gesamt.md#ADR-0010)

Abnahme · —

<a id="REQ-PLN-0001"></a>

#### REQ-PLN-0001 · Stundenprognosen paarweise bewerten

*verbindlich · PLN · OBSERVE mit Prognoseprofil*

[Quelle](../../../docs/anforderungen/fachbereiche/aktuell.md) · SRC-0004 · [Nachweise](nachweismatrix.md#REQ-PLN-0001)

Für eine Ausgabe zur Stundengrenze t sind die Zielmittel der Intervalle [t,t+1 h) und [t+2 h,t+3 h) getrennt auszuweisen und nach Abschluss um Messwert und absoluten Fehler zu ergänzen.

**Abnahme** Ausgabe um 12 Uhr ergibt 12–13 und 14–15 Uhr. Bei 20 °C Vorhersage und bestätigten 19,5 °C beträgt der Fehler 0,5 K. Ohne Bestätigung bleibt er offen.

Anwendungsfälle · [UC-0005](gesamt.md#UC-0005)

Entscheidungen · [ADR-0003](gesamt.md#ADR-0003)

Abnahme · —

<a id="REQ-PLN-0002"></a>

#### REQ-PLN-0002 · CO₂-Schwelle vorausschauend bewerten

*verbindlich · PLN · Geschlossenes Fenster, je Prognosehorizont*

[Quelle](../../../docs/anforderungen/fachbereiche/aktuell.md) · SRC-0004 · [Nachweise](nachweismatrix.md#REQ-PLN-0002)

Ab 1.500 ppm oder bei robust erwarteter Überschreitung innerhalb des jeweiligen Horizonts ist eine Lüftung anzunehmen.

**Abnahme** Genau an der Schwelle ist der Bedarf fällig. Bei erwarteter Überschreitung erst in zwei Stunden betrifft er nur den Dreistundenausblick. Ohne aktuelle Messung bleibt der Zeitpunkt unbekannt. Ein offenes Fenster erzeugt kein zweites Ereignis.

Anwendungsfälle · [UC-0006](gesamt.md#UC-0006)

Entscheidungen · [ADR-0004](gesamt.md#ADR-0004)

Abnahme · —

<a id="REQ-PLN-0003"></a>

#### REQ-PLN-0003 · Ausgaben zeitlich einfrieren

*verbindlich · PLN · Stündliche Prognose und nachträgliche Auswertung*

[Quelle](../../../docs/anforderungen/fachbereiche/aktuell.md) · SRC-0004 · [Nachweise](nachweismatrix.md#REQ-PLN-0003)

Nur vor der Stundengrenze verfügbare Eingaben dürfen die ausgegebene Prognose bestimmen. Der spätere Abgleich erhält Ausgabezeit, Profilfingerabdruck, Identität und Prognose.

**Abnahme** Eine verspätete Meldung und eine neue Profilrevision dürfen die frühere Ausgabe nicht verändern. Ausgefallene Ausgabezeitpunkte bleiben ohne rückwirkende Prognose.

Anwendungsfälle · [UC-0005](gesamt.md#UC-0005)

Entscheidungen · [ADR-0003](gesamt.md#ADR-0003)

Abnahme · —

<a id="REQ-PLN-0004"></a>

#### REQ-PLN-0004 · Luftwärmeverlust und Erwartungswert trennen

*verbindlich · PLN · Passiver Ausblick mit Volumen V in m³ und effektivem Luftwechsel n*

[Quelle](../../../docs/anforderungen/fachbereiche/aktuell.md) · SRC-0004 · [Nachweise](nachweismatrix.md#REQ-PLN-0004)

Je Horizont ist der bedingte Verlust als 0,336 × V × n × max(Innen- minus Außentemperatur in K, 0) Wh zu berechnen. Für den Erwartungswert gilt ANT-04.

**Abnahme** Bei 40 m³, einem Luftwechsel, 10 K und Wahrscheinlichkeit 0,5 erscheinen 134,4 Wh und 67,2 Wh. Ohne Volumen bleibt die Energie unbekannt. Bei wärmerer Außenluft beträgt der Verlust 0 Wh. Überlappende Horizonte werden nicht addiert.

Anwendungsfälle · [UC-0006](gesamt.md#UC-0006)

Entscheidungen · [ADR-0004](gesamt.md#ADR-0004)

Abnahme · —

<a id="REQ-OPS-0001"></a>

#### REQ-OPS-0001 · Passende Browsermodule laden

*verbindlich · OPS · Aktualisierung einer bestehenden Installation*

[Quelle](../../../docs/anforderungen/fachbereiche/aktuell.md) · SRC-0003 · [Nachweise](nachweismatrix.md#REQ-OPS-0001)

Beim nächsten Seitenaufruf nach dem Neustart müssen Prognosekarte, Panel und Planungsmodul aus dem Ressourcenpfad der installierten Version geladen werden.

**Abnahme** Mit zwischengespeicherter Vorversion aktualisieren und neu laden. Jedes Modul kommt aus dem aktuellen Versionspfad. Die Karte ist genau einmal registriert.

Anwendungsfälle · [UC-0001](gesamt.md#UC-0001) · [UC-0014](gesamt.md#UC-0014)

Entscheidungen · [ADR-0005](gesamt.md#ADR-0005)

Abnahme · —

<a id="REQ-PLN-0005"></a>

#### REQ-PLN-0005 · Passiver Heizimpulsvergleich

*verbindlich · PLN · Lokaler SHADOW-Vergleich je konfigurierter Luftzone in OBSERVE*

[Quelle](../../../docs/anforderungen/fachbereiche/aktuell.md) · SRC-0004 · [Nachweise](nachweismatrix.md#REQ-PLN-0005)

Der Impulsvergleich muss für jede eigene Ventilgruppe die Wirkung von 15, 30, 60 und 120 Minuten gemeinsamer Vollanforderung von Pumpe und Ventil gegenüber einer Basis ohne neue eigene Anforderung als getrennte Modellschätzung ausweisen.

**Abnahme** Die Karte zeigt die Temperaturdifferenz in K und die erwartete Temperatur in °C für die Zielstunden 1, 3, 6, 12 und 24. Zwei Kreise am selben Ventil ergeben genau eine Alternative. Bei offenem Fenster, bereits laufender eigener Anforderung oder unzureichender Anforderungshistorie bleibt der Vergleich aus. Er erzeugt keine Sollwerte, Aktoraufträge oder vermeintlich gemessenen Prognosepaare.

Anwendungsfälle · [UC-0005](gesamt.md#UC-0005)

Entscheidungen · —

Abnahme · —

<a id="REQ-PLN-0006"></a>

#### REQ-PLN-0006 · Passiver Tagesplan je Luftzone

*verbindlich · PLN · OBSERVE mit optionalem Tagesprogramm im privaten SHADOW-Profil*

[Quelle](../../../docs/anforderungen/fachbereiche/aktuell.md) · SRC-0004 · [Nachweise](nachweismatrix.md#REQ-PLN-0006)

Der passive Tagesplan muss für 24 folgende Stundenmittel die modellierten Heizintervalle und verbleibenden Abstände zum zeitabhängigen Temperaturband ausweisen.

**Abnahme** Im 15-Minuten-Raster sind vergangene Blöcke und bekannte Öffnungszeiten gesperrt. Unter Berücksichtigung der Bodennachwärme und einer quantifizierbaren CO₂-Lüftung wird zuerst das Minimum, dann der Nominalwert ab Frist geprüft. Auch ohne Lüftung entsteht im Stundenraster keine neue oder höhere Überschreitung des Maximums. Unbekannte Lüftung und unerfüllte Ziele sind erkennbar. Ein gesperrter Impulsvergleich sperrt den Plan. Bei fehlendem Programm bleibt der Abschnitt aus. Der Abruf verändert weder Prognosejournal noch Steuerung.

Anwendungsfälle · [UC-0005](gesamt.md#UC-0005)

Entscheidungen · —

Abnahme · —

<a id="REQ-PLN-0007"></a>

#### REQ-PLN-0007 · Gemeinsame passive Pumpenplanung

*verbindlich · PLN · OBSERVE mit optionalem SHADOW-Gesamtplan für eine gemeinsame Pumpe*

[Quelle](../../../docs/anforderungen/fachbereiche/aktuell.md) · SRC-0004 · [Nachweise](nachweismatrix.md#REQ-PLN-0007)

Die gemeinsame Vorschau muss die Heizintervalle aller konfigurierten Zonen unter den vorgegebenen Parallelitäts- und Durchflussgrenzen zu einem passiven 24-Stunden-Pumpenplan zusammenführen.

**Abnahme** Gleichzeitige Intervalle zählen für die Pumpenzeit einmal, bei Gruppenwechsel ohne Pause entsteht kein Neustart. Unbekannte Gruppenflüsse zählen nie als null und sperren bei gesetztem Durchflusslimit die betroffene Gruppe. Die Bündelung erhöht kein stündliches Mindest- oder Nominaldefizit. Neue Wärme verstärkt bei gehaltener unbeheizter Basis ab Stunde 24 bis einschließlich Stunde 48 keine Überschreitung. Die Karte zeigt die gemeinsame Zeit, Parallelzeit, Starts, Durchflüsse und Nachlaufwirkung. Bei fehlendem Einzelplan oder nicht durchgängig belegter Pumpenruhe seit Stundenbeginn ist der Gesamtplan gesperrt. Der Bericht erzeugt keine neuen Messabfragen, Journaländerungen oder Aktoraufträge.

Anwendungsfälle · [UC-0005](gesamt.md#UC-0005)

Entscheidungen · —

Abnahme · —

<a id="REQ-PLN-0008"></a>

#### REQ-PLN-0008 · Fortlaufende passive Neuplanung

*verbindlich · PLN · OBSERVE mit ausdrücklich aktivierter SHADOW-Neuplanung*

[Quelle](../../../docs/anforderungen/fachbereiche/aktuell.md) · SRC-0004 · [Nachweise](nachweismatrix.md#REQ-PLN-0008)

Der Bericht muss den gemeinsamen Testplan bei jedem Abruf aus dem zu diesem Zeitpunkt belegten Zustand neu berechnen können, auch bei laufender Heizanforderung.

**Abnahme** Abgeschlossene Heizstunden gehen über die thermischen Merkmale ein, seit Stundenbeginn beobachtete gemeinsame Pumpen- und Ventilanteile genau einmal über ihre zeitliche Wirkung. Keine frühere Alternative gilt als ausgeführt. Nur bereits verfügbare, eindeutig zugeordnete stündliche Wettervorhersagen verändern die Außenannahme. Fehlende Stunden, laufende Gruppen, Speicher und Lüftungsstatus sind erkennbar. Ein offenes Fenster sperrt die betroffene Zone bis zur Neubewertung. Nach Schließen und bei angekündigter Lüftung werden die Ziele erneut geprüft. Bei unbekannten Pflichtdaten entfällt der gemeinsame Vergleich. Er beginnt frühestens am nächsten vollständigen Viertelstundenblock und wahrt die gemeinsamen Grenzen einschließlich Nachwärme. Der Abruf verändert weder reguläre Prognosen noch Heizungszustand oder Wetterabonnement.

Anwendungsfälle · [UC-0005](gesamt.md#UC-0005)

Entscheidungen · —

Abnahme · —

<a id="REQ-PLN-0009"></a>

#### REQ-PLN-0009 · Stabile passive Neuplanung

*verbindlich · PLN · OBSERVE mit optionaler SHADOW-Stabilisierung*

[Quelle](../../../docs/anforderungen/fachbereiche/aktuell.md) · SRC-0004 · [Nachweise](nachweismatrix.md#REQ-PLN-0009)

Der Bericht muss zur freien Neuplanung einen Vergleich mit gemeinsamen Ventilzeiten, Mindestlaufzeiten und Mindestpausen sowie einer begrenzten Beibehaltung der zuletzt vorgeschlagenen Gruppen anbieten.

**Abnahme** Im 15-Minuten-Raster unterschreiten neu begonnene Pumpen- und Ventilanforderungen die konfigurierten Lauf- und Pausenzeiten nicht. Bei bereits laufenden Anforderungen zählt deren belegte Dauer. Unvermeidbare vorzeitige Unterbrechungen bleiben sichtbar. Alle Gruppen verwenden dieselben Hubzeiten, behalten aber ihre eigenen Wärme- und Durchflussparameter. Während des Schließens noch durchströmte Wege zählen bei den hydraulischen und thermischen Grenzen mit. Die Beibehaltung eines Vorschlags für denselben nächsten Block darf kein erreichtes Stundenminimum verlieren, die konfigurierte Toleranz der Zielabweichungen nicht überschreiten und keine zusätzliche stündliche Überschreitung bis Stunde 48 verursachen. Ein Vorplan darf höchstens 15 Minuten alt sein und nur bei gleichem Profil genutzt werden. Das Ergebnis kennzeichnet den Vergleich, bleibt flüchtig und erzeugt weder Aktoraufrufe noch Mess- oder Prognoseeinträge.

Anwendungsfälle · [UC-0005](gesamt.md#UC-0005)

Entscheidungen · —

Abnahme · —

<a id="REQ-PLN-0010"></a>

#### REQ-PLN-0010 · Erholung nach einer Lüftung

*verbindlich · PLN · OBSERVE mit konfigurierter Erholungsfrist in der SHADOW-Stabilisierung*

[Quelle](../../../docs/anforderungen/fachbereiche/aktuell.md) · SRC-0004 · [Nachweise](nachweismatrix.md#REQ-PLN-0010)

Der passive Plan muss eine vorübergehende lüftungsbedingte Unterschreitung vom verbleibenden Abstand zum Minimum am Ende der konfigurierten Erholungsfrist unterscheiden.

**Abnahme** Die Frist läuft ab dem belegten Schließen des letzten offenen Fensters einer Zone. Erneutes Öffnen hebt die alte Frist auf. Ein fehlender Kontaktnachweis gilt nicht als Schließen. Bei vorhergesagter Lüftung gilt eine bedingte Frist nur mit rechnerischer Schließzeit und quantifizierbarer Temperaturwirkung. Der Vergleich kennzeichnet die Grundlage. Er berücksichtigt nur einen belegbaren oder modellierten Abfall vor Fristende als vorübergehend. Frühere Defizite bleiben erkennbar. Zum Fristzeitpunkt gilt das dann wirksame Minimum. Der verbleibende Abstand in K wird auch bei unerreichbarem Ziel ausgewiesen. Eine Beibehaltung des Vorplans darf diesen Abstand nicht vergrößern. Laufzeit-, Fenster-, Hydraulik- und Obergrenzen gelten weiter. Ohne Frist bleibt die bisherige Rechnung erhalten.

Anwendungsfälle · [UC-0005](gesamt.md#UC-0005)

Entscheidungen · —

Abnahme · —

<a id="REQ-PLN-0011"></a>

#### REQ-PLN-0011 · Bodenwärme vor erwarteter Lüftung

*verbindlich · PLN · Passiver SHADOW-Vergleich mit Erholungsfrist und aktivierter Lüftungsvorschau*

[Quelle](../../../docs/anforderungen/fachbereiche/aktuell.md) · SRC-0004 · [Nachweise](nachweismatrix.md#REQ-PLN-0011)

Der Vergleich muss die bereits berücksichtigte Bodenwärme und anrechenbare Wärme vor einer erwarteten Öffnung getrennt ausweisen und bei verbleibendem Defizit ein Vorziehen späterer Anforderungen prüfen.

**Abnahme** Die Speicherwirkung der abgeschlossenen Stunden ist in der Basis genau einmal enthalten. Eine vollständige Lüftungsschätzung in der Zukunft ergibt eine bedingte Frist ab der erwarteten Schließung. Der Vergleich weist den Abstand zum dann gültigen Minimum in K ohne und mit den vor der Öffnung eingeplanten Viertelstunden aus. Bei unklarer Dauer oder Temperaturwirkung wird keine Zusatzfrist unterstellt. Ein frühes Verschieben muss den bedingten Restabstand verringern, ohne das Stundenmaximum bei ausbleibender Lüftung zu verletzen. Eine bereits laufende Erholung bleibt geschützt. Die Anzeige trennt modellierte Wärme von einer gemessenen Kontaktänderung und löst keine Ansteuerung aus.

Anwendungsfälle · [UC-0005](gesamt.md#UC-0005)

Entscheidungen · —

Abnahme · —

<a id="REQ-PLN-0012"></a>

#### REQ-PLN-0012 · Pumpenvergleich über eine Stunde

*verbindlich · PLN · Passiver SHADOW-Vergleich mit aktivierter Stundenstabilisierung*

[Quelle](../../../docs/anforderungen/fachbereiche/aktuell.md) · SRC-0004 · [Nachweise](nachweismatrix.md#REQ-PLN-0012)

Die Neuplanung muss die Pumpenbelegung der vier nächsten vollständigen Viertelstunden mit dem Vorschlag für dieselben absoluten Zeitblöcke vergleichen und vermeidbare Änderungen reduzieren.

**Abnahme** Ein gültiger Vorplan ist höchstens 15 Minuten alt und stammt aus demselben Profil mit denselben Messidentitäten. Auch beim Stundenwechsel ist jeder Block dem entsprechenden früheren Zeitpunkt zugeordnet. Die Zahl der Pumpenrevisionen über alle vier Blöcke darf durch die Auswahl gegenüber der aktuellen Ausgangsvariante mit demselben Vorplan nicht steigen. Lauf- und Pausenzeiten, Sperren, Hydraulik, Temperaturgrenzen und Erholungsfristen gelten weiterhin. Bei fehlendem Vergleich bleiben die neuen Belegungen sichtbar und der Vorplan als unbekannt gekennzeichnet. Die Rechnung setzt keine frühere Auswahl als ausgeführt voraus.

Anwendungsfälle · [UC-0005](gesamt.md#UC-0005)

Entscheidungen · —

Abnahme · —

<a id="REQ-PLN-0013"></a>

#### REQ-PLN-0013 · Manuelles Lüften nach Fensterkontakt

*verbindlich · PLN · Passiver SHADOW-Vergleich mit manuellem Lüften*

[Quelle](../../../docs/anforderungen/fachbereiche/aktuell.md) · SRC-0004 · [Nachweise](nachweismatrix.md#REQ-PLN-0013)

Der stabilisierte Vorschlag muss bei manuellem Lüften die gemessenen Kontakte für Heizpausen und Erholungsfristen verwenden. Das Erreichen des CO₂-Richtwerts ist nur ein Hinweis.

**Abnahme** Bei sonst identischer Messlage und gleichem Vorplan darf ein früherer, späterer, fälliger oder fehlender CO₂-Hinweis die Pumpen- und Gruppenauswahl der nächsten Stunde nicht verändern. Auch der nächste Vergleich bleibt davon unbeeinflusst. Eine vorsorgliche Verschiebung außerhalb dieses Fensters erhöht weder die Minuten je Gruppe noch die Laufzeit oder Laufblockzahl der Pumpe. Eine erwartete Öffnung erzeugt keine eigene Anforderung. Der bedingte Vergleich rechnet für die angenommenen Lüftungsblöcke keine neue Wärme an. Die beobachtete Öffnung sperrt den Raum. Erst die bestätigte Schließung beginnt die Erholungsfrist.

Anwendungsfälle · [UC-0005](gesamt.md#UC-0005)

Entscheidungen · —

Abnahme · —

<a id="REQ-PLN-0014"></a>

#### REQ-PLN-0014 · Geschätzte Messabschnitte im Heizplan

*verbindlich · PLN · Passiver SHADOW-Vergleich in OBSERVE*

[Quelle](../../../docs/anforderungen/fachbereiche/aktuell.md) · SRC-0004 · [Nachweise](nachweismatrix.md#REQ-PLN-0014)

SHADOW muss kurze, ausdrücklich als unbekannt oder nicht verfügbar gemeldete Ausfälle mit verwertbaren Werten derselben Bindung an beiden Rändern für die Modellrechnung überbrücken und Schätzungen kennzeichnen.

Getrennte Ausfallabschnitte nach abgebrochenen Starts dürfen bei Pumpenbefehlen, Ventilbefehlen, Fensterkontakten und Raumlufttemperaturen als ein Ausfall zählen, wenn der Recorder den Gesamtzeitraum als Ausfall mit gleichem gültigem Wert an beiden Rändern derselben Bindung belegt. Für Raumlufttemperaturen gilt die Frischeprüfung an beiden Rändern. Wertgleiche Live-Meldungen ohne durchgängige Erfassungsabdeckung sind damit vereinbar. Widersprüche oder überlappende Beobachtungen sperren die Zusammenfassung.

**Abnahme** Bei gleichen Befehlen oder Kontakten gilt bis einschließlich fünf Minuten der eingerahmte Zustand. Bis einschließlich 30 Minuten ist die Fortsetzung mit erhöhter Unsicherheit zulässig. Unterschiedliche Befehle wechseln in der Mitte, unterschiedliche Kontakte zählen während der Lücke als offen. Beide Fälle gelten auch bei kurzen Lücken als erhöht unsicher. Temperaturen werden zeitlinear geschätzt, Rohrtemperaturen nur bei belegtem, eingeschwungenem Fluss. Längere Ausfälle, Bindungswechsel und ein fehlender aktueller Rand bleiben ungefüllt. Diese Modellannahmen gelten auch für die Pumpenruhe und die bisherige Lauf- oder Pausendauer in der Planung. Für nicht mitgeplante Ventile muss die Schließzeit weiterhin lückenlos beobachtet sein. Die Anzeige nennt Anzahl, längste Dauer und Zahl der erhöht unsicheren Schätzungen. Recorder, Journal, Messabgleich, reale Fensterereignisse und Steuerung bleiben von der Rekonstruktion unberührt.

Anwendungsfälle · [UC-0005](gesamt.md#UC-0005)

Entscheidungen · —

Abnahme · —

<a id="REQ-PLN-0015"></a>

#### REQ-PLN-0015 · Passive SHADOW-Diagnose im Hintergrund

*verbindlich · PLN · OBSERVE-Diagnosesensoren in Home Assistant*

[Quelle](../../../docs/anforderungen/fachbereiche/aktuell.md) · SRC-0004 · [Nachweise](nachweismatrix.md#REQ-PLN-0015)

OBSERVE muss den Status der konfigurierten Einzel- und Gesamtpläne einschließlich fortlaufender und stabilisierter Planung auch ohne geöffnetes Panel regelmäßig berechnen. Lesbare Diagnosesensoren stellen Planstatus, Blockiergründe, Fensterpause, Rechenzeitpunkt und Meldungs- und Ablauffristen der angebundenen Messsignale bereit. Das Entladen des Eintrags beendet die Aktualisierung und veröffentlicht keine begonnenen Ergebnisse mehr. Eine fehlgeschlagene Einrichtung hinterlässt keine aktiven Diagnoseaufgaben.

**Abnahme** Mit vollständigen Daten zeigen die vier konfigurierten Varianten ihren Status. Eine beobachtete Fensteröffnung erscheint als Fensterpause. Eine unveränderte Messmeldung aktualisiert ihren tatsächlichen Meldezeitpunkt und die berechnete Frist. Nach Fristüberschreitung wird das Signal als veraltet ausgewiesen. Rechenzeitpunkt, Messmeldezeitpunkte und primäre Blockiergründe sind als Sensorzustände für den HA-Verlaufs-CSV-Export verfügbar. Die Berechnung braucht keinen Panelabruf, legt keine zusätzlichen Prognoseausgaben an und ruft keine Stellbefehle auf.

Anwendungsfälle · [UC-0005](gesamt.md#UC-0005)

Entscheidungen · —

Abnahme · —

<a id="REQ-PLN-0016"></a>

#### REQ-PLN-0016 · Gemessene Spreizung in der passiven Neuplanung

*verbindlich · PLN · OBSERVE mit optionaler SHADOW-Neuplanung und Rücklaufauswertung*

[Quelle](../../../docs/anforderungen/fachbereiche/aktuell.md) · SRC-0004 · [Nachweise](nachweismatrix.md#REQ-PLN-0016)

SHADOW muss bei eingeschalteter Rücklaufauswertung die bisher angesetzte Wärme im rollenden und im stabilisierten Plan auf den belegten Zeitabschnitten anhand des Rücklaufminimums und der gleichzeitigen Spreizung korrigieren.

**Abnahme** Ein nachgewiesener Einzelstart mit fallendem und anschließend ansteigendem Rücklauf ermöglicht nach der Einschwingzeit die Korrektur. Ein warmer ruhender Fühler, vor dem Start gemessene Werte, widersprüchliche Zeitfolgen, Rekonstruktionen, unklare Kreiszuordnungen, Teillast und Parallelbetrieb liefern dafür keinen Nachweis. Ohne geeignete Messung bleibt die bisherige Rechnung erhalten. Der Heizbeitrag geht genau einmal ein, auch bei Stundenwechsel und nach Abschalten. Die Anzeige trennt die aktuelle Beobachtung von der geschätzten Wärme der verwertbaren Abschnitte. Pflichtdaten, Schutzgrenzen, reguläre Prognosen, gespeicherte Messungen und die passive Betriebsgrenze bleiben unverändert.

Anwendungsfälle · [UC-0005](gesamt.md#UC-0005)

Entscheidungen · —

Abnahme · —

<a id="REQ-PLN-0017"></a>

#### REQ-PLN-0017 · Restwärme beim beobachteten Einzelstart

*verbindlich · PLN · OBSERVE mit optionalem SHADOW-Vergleich der Bodenwärme*

[Quelle](../../../docs/anforderungen/fachbereiche/aktuell.md) · SRC-0004 · [Nachweise](nachweismatrix.md#REQ-PLN-0017)

SHADOW muss bei aktivierter experimenteller Speicherschätzung aus dem bestätigten Rücklaufminimum und der Raumluft bei Start je kalibriertem Kreis die geschätzte Restwärme mit der bereits angesetzten Vorwärme abgleichen und nur die noch wirksame Differenz in die passive Neuplanung übernehmen.

**Abnahme** Im rollenden und im stabilisierten Plan ergibt ein bestätigter Temperaturabstand nach Abzug der Kreisreferenz, multipliziert mit der angegebenen Kapazität in Wh/K, eine nichtnegative Schätzung in Wh. Gleicher Schätzwert und Modellvorrat lassen die Planung unverändert. Mehr und weniger Restwärme wirken mit entsprechendem Vorzeichen erst ab dem Abruf. Bei gestörtem Anlauf, ungeeigneter Startluft, Lüftung im Bezugsfenster, Identitätswechsel oder abgelaufener Beobachtung entsteht daraus kein zusätzlicher Beitrag. Die Karte kennzeichnet Schätzung, Bezugszeit, Vorwärme und Restdifferenz oder eine fehlende Schätzung. Der Vergleich lässt reguläre Prognosen, Datenhaltung und passive Betriebsgrenzen unverändert. Eine Verbesserung der Vorhersage ist gesondert nachzuweisen.

Anwendungsfälle · [UC-0005](gesamt.md#UC-0005)

Entscheidungen · —

Abnahme · —

<a id="REQ-PLN-0018"></a>

#### REQ-PLN-0018 · Kaltstartreferenz aus früheren Einzelstarts

*verbindlich · PLN · OBSERVE mit ausdrücklich aktiviertem Lernen für den SHADOW-Speichervergleich*

[Quelle](../../../docs/anforderungen/fachbereiche/aktuell.md) · SRC-0004 · [Nachweise](nachweismatrix.md#REQ-PLN-0018)

SHADOW muss die Referenz der Restwärmeschätzung für einen Kreis ausschließlich aus dessen Profilwert und vor dem jeweiligen Start bekannten, eindeutig zugeordneten Kaltstarts ermitteln.

**Abnahme** Ohne geeignete Lernprobe gilt der feste Wert in K. Der stündliche Abgleich übernimmt einen bestätigten Einzelstart nach zwölf Stunden belegter Zonenruhe höchstens einmal. Erstmals nach dem Start gelernte Werte, fremde Kreise, wechselnde Messidentität, unsichere Vorruhe oder Lüftung im Bezugsfenster gehen für diesen Start nicht ein. Kurze bestätigte Unterbrechungen vor dem Anlauf erhalten vermindertes Gewicht. Beide Planvarianten weisen Herkunft und Stichprobe aus. Berichtsabrufe verändern weder Lernstand noch reguläre Prognosen. Der Lernstand bleibt über Neustart und private Sicherung erhalten, läuft gemäß der [Aufbewahrung](../../entwicklung/observe-prognose.md#lernende-kaltstartreferenz) aus und entfällt beim Abschalten der Option. Die passive Betriebsgrenze gilt unverändert.

Anwendungsfälle · [UC-0005](gesamt.md#UC-0005)

Entscheidungen · —

Abnahme · —

<a id="REQ-PLN-0019"></a>

#### REQ-PLN-0019 · Präsenz in der passiven Neuplanung

*verbindlich · PLN · OBSERVE mit optionalem Präsenzprofil im rollenden SHADOW-Vergleich*

[Quelle](../../../docs/anforderungen/fachbereiche/aktuell.md) · SRC-0004 · [Nachweise](nachweismatrix.md#REQ-PLN-0019)

SHADOW muss den [Präsenzeinfluss](../../entwicklung/observe-prognose.md#passive-präsenzkorrektur) aus den zum Abruf bekannten Melderverläufen und dem optionalen Anwesenheitsstatus genau einmal in die Temperaturbasis der rollenden und der stabilisierten Planung einrechnen.

**Abnahme** Im zurückliegenden Zeitfenster von 60 Minuten zählen überlappende Aktivphasen je Betrachtung einmal. Fehlende Melderabdeckung oder anhaltende Bewegung bei gemeldeter Abwesenheit ergeben 0 K Korrektur. Ein unbekannter Wohnungsstatus lässt die reine Melderauswertung bestehen. Spätere, wiederhergestellte und veraltete Zustände ersetzen keine neueren belegten Beobachtungen. Ohne Profil gilt der bisherige Plan. Die administrative Ansicht zeigt Herkunft und Wirkung. Allgemeine HA-Diagnoseentitäten enthalten keine individuellen Meldetermine der Präsenzquellen. Reguläre Temperaturprognosen, Stellgrößen und Komfortvorgaben bleiben unverändert.

Anwendungsfälle · [UC-0005](gesamt.md#UC-0005)

Entscheidungen · —

Abnahme · —

<a id="REQ-PLN-0020"></a>

#### REQ-PLN-0020 · Gemeinsame Lüftung und örtliche Wiedererwärmung

*verbindlich · PLN · OBSERVE mit optionalem gemeinsamen Lüften im manuellen SHADOW-Modus*

[Quelle](../../../docs/anforderungen/fachbereiche/aktuell.md) · SRC-0004 · [Nachweise](nachweismatrix.md#REQ-PLN-0020)

SHADOW muss bei [gemeinsamem Lüften](../../entwicklung/observe-prognose.md#gemeinsames-lüften-und-wiedererwärmung) den belegten Temperaturverlauf der betroffenen Zonen genau einmal in die rollende und stabilisierte Vergleichsrechnung übernehmen.

**Abnahme** Ein positives gemeinsames Zeitintervall zweier verschiedener Zonen ist erforderlich. Mehrere Fenster einer Zone zählen einmal. Die Frist beginnt je Zone mit dem letzten örtlichen Schließen. Kontaktlücken belegen keine Überschneidung. Ohne Temperaturvergleich bleibt die Korrektur null. Bereits gemessene Zeiten erhalten keinen erneuten Wärmeeintrag. Ab der dritten Zielstunde bleibt die Temperaturbasis unverändert. Eine reine CO₂-Vorschau darf bei manueller Lüftung weder eine tatsächliche Pause noch eine neue Erholungsfrist auslösen. Die Vorschau erhält die geschützte erste Stunde. Ohne aktivierte Option bleiben bisherige Ergebnisse gültig. Die administrative Karte trennt Schätzung und Messung. Es entstehen keine Stellbefehle.

Anwendungsfälle · [UC-0005](gesamt.md#UC-0005)

Entscheidungen · —

Abnahme · —

<a id="REQ-PLN-0021"></a>

#### REQ-PLN-0021 · Dreiphasige Erholung nach gemeinsamer Lüftung

*verbindlich · PLN · Optionale SHADOW-Kurve bei belegtem gemeinsamen Lüften*

[Quelle](../../../docs/anforderungen/fachbereiche/aktuell.md) · SRC-0004 · [Nachweise](nachweismatrix.md#REQ-PLN-0021)

Die [Dreiphasenkurve](../../entwicklung/observe-prognose.md#dreiphasige-erholung) muss die verbleibende Absenkung ab dem aktuellen Messwert anhand des Alters seit der örtlichen Schließung fortschreiben.

**Abnahme** Nachkühlung, schnelle und langsame Erholung schließen stetig an. Eine neue Meldung startet die Phasen nicht neu. Nur noch zukünftige Teile der ersten beiden Stunden werden einmal angepasst. Ohne freigegebene Kurvenparameter oder gesichertes Alter bleibt die bisherige Halbwertszeit von 60 Minuten erhalten. Eine laufende Öffnung erhält keinen Erholungsvorschuss.

Anwendungsfälle · [UC-0005](gesamt.md#UC-0005)

Entscheidungen · —

Abnahme · —

<a id="REQ-PLN-0022"></a>

#### REQ-PLN-0022 · Persönliche Wochenpunkte der Luftzone

*verbindlich · PLN · Administrativer SHADOW-Editor und Planvorschau*

[Quelle](../../../docs/anforderungen/fachbereiche/aktuell.md) · SRC-0004 · [Nachweise](nachweismatrix.md#REQ-PLN-0022)

Die [Wochenvorgabe](../../entwicklung/zonenprogramme.md#wochenplan-einrichten) muss je Zone, Wochentag und Ortszeit den Nominalwert und die beim Anlegen oder Bearbeiten festgelegten beiden Abstände erhalten.

**Abnahme** Bei 19 / 20 / 21,5 °C und Änderung allein auf 21 °C nominal ergeben sich 20 / 21 / 22,5 °C. Neue allgemeine Abstände lassen gespeicherte Punkte unverändert. Mehrfache Startzeiten je Tag und Bänder außerhalb von 5 bis 35 °C werden abgelehnt. Die Wochenfortsetzung, Toleranzzeit in Minuten, wirksame Ausnahme und die stündlichen Messmittel sind von der minutenbezogenen Zielprüfung unterscheidbar. Ohne Vorgabe entsteht kein erfundener Sollwert.

Anwendungsfälle · [UC-0007](gesamt.md#UC-0007)

Entscheidungen · —

Abnahme · —

<a id="REQ-PLN-0023"></a>

#### REQ-PLN-0023 · Befristete Übersteuerung je Zone

*verbindlich · PLN · SHADOW mit gespeichertem Wochenpunkt*

[Quelle](../../../docs/anforderungen/fachbereiche/aktuell.md) · SRC-0004 · [Nachweise](nachweismatrix.md#REQ-PLN-0023)

Eine [befristete Vorgabe](../../entwicklung/zonenprogramme.md) muss bis zum exklusiven Ende ausschließlich in der ausgewählten Zone den Wochenpunkt ersetzen.

**Abnahme** Manuelle Vorgabe bis zu einem Zeitpunkt sowie gespeichertes Festband oder Verschiebung des beim Start gültigen Bandes prüfen. Eine Laufzeit von 1 bis 10 080 ganzen Minuten oder die nächste feste lokale Endzeit bestimmt das Ende. Das jüngste Programm ersetzt das alte. Änderungen an einer Vorlage verlängern keinen Lauf. Danach gilt der dann aktuelle Wochenpunkt. Vorlagendaten und das ursprüngliche Ende überstehen einen Neustart und eine private Sicherung.

Anwendungsfälle · [UC-0007](gesamt.md#UC-0007)

Entscheidungen · —

Abnahme · —

<a id="REQ-PLN-0024"></a>

#### REQ-PLN-0024 · Binäres Signal je Raumprogramm

*verbindlich · PLN · ThermoTwin-eigene HA-Schalter im passiven Betrieb*

[Quelle](../../../docs/anforderungen/fachbereiche/aktuell.md) · SRC-0004 · [Nachweise](nachweismatrix.md#REQ-PLN-0024)

Für jede gespeicherte Programmvorlage muss ein [eigener HA-Schalter](../../entwicklung/zonenprogramme.md#ein-programm-mit-einem-binären-signal-bedienen) den Lauf starten, beenden und seinen aktuellen Zustand abbilden.

**Abnahme** EIN startet einmal, erneutes EIN verlängert nicht. AUS, Ablauf ohne Browser, Verdrängung und manuelle Übernahme beenden die Anzeige EIN. Ein späteres AUS des vorherigen Schalters beendet keinen anderen Lauf. Zwei Zonen mit verschiedenen Fristen schalten auch unter blockierter Berichtsberechnung getrennt zurück. Bei Löschung entfällt der Schalter. Es gibt keinen weitergeleiteten Stellaufruf. Fremde Ziele werden abgewiesen. Das Bearbeiten im Panel erfordert Administratorrechte.

Anwendungsfälle · [UC-0007](gesamt.md#UC-0007)

Entscheidungen · —

Abnahme · —

<a id="REQ-PLN-0025"></a>

#### REQ-PLN-0025 · Bestätigte Anlagenzuordnung

*verbindlich · PLN · Administrativer Erstscan mit einer Pumpengruppe*

[Quelle](../../../docs/anforderungen/fachbereiche/aktuell.md) · SRC-0004 · [Nachweise](nachweismatrix.md#REQ-PLN-0025)

Die [Ersteinrichtung](../../entwicklung/erstscan.md) muss eine vom Betreiber bestätigte Zuordnung von HA-Messidentitäten, Luftzonen und Heizkreisen verwenden.

**Abnahme** Vorschläge verändern weder Profil noch Bindungen. Unbestätigte, doppeldeutige, veraltete oder fremde Zuordnungen erhalten keine aktive Prognose. Mehrere Kreise eines Ventils derselben Zone bleiben zulässig. Eine Messwertfrist je neuem Temperaturfühler ist einstellbar. Ein nicht berechtigter Nutzer kann die Einrichtung nicht ausführen.

Anwendungsfälle · [UC-0002](gesamt.md#UC-0002)

Entscheidungen · —

Abnahme · —

<a id="REQ-PLN-0026"></a>

#### REQ-PLN-0026 · Wiederaufnehmbarer Historienscan

*verbindlich · PLN · Rohverlauf und geeignete Stundenstatistiken des lokalen HA-Recorders*

[Quelle](../../../docs/anforderungen/fachbereiche/aktuell.md) · SRC-0004 · [Nachweise](nachweismatrix.md#REQ-PLN-0026)

Der [Scan](../../entwicklung/erstscan.md) muss die verfügbare, einer bestätigten Quelle zuordenbare Historie bis zum festen Stundenstichtag blockweise auswerten.

**Abnahme** Pro Signal Rohstunden, Statistikstunden und Lücken getrennt zählen. Eine Statistik ersetzt keine fehlende Schaltflanke oder bekannte Ausfallzeit. Pause und Neustart erhalten den letzten vollständigen Block. Bei Identitätswechsel keine Fortsetzung auf gemischtem Stand. Abgeschlossene und verworfene Läufe hinterlassen keine temporären Stundenblöcke.

Anwendungsfälle · [UC-0002](gesamt.md#UC-0002)

Entscheidungen · —

Abnahme · —

<a id="REQ-PLN-0027"></a>

#### REQ-PLN-0027 · Geprüfte Parameter je Luftzone

*verbindlich · PLN · Versioniertes passives Temperaturmodell, optionaler Nachweis der Heizwirkung*

[Quelle](../../../docs/anforderungen/fachbereiche/aktuell.md) · SRC-0004 · [Nachweise](nachweismatrix.md#REQ-PLN-0027)

Der [Erstfit](../../entwicklung/erstscan.md) muss Training, Auswahl und Prüfung zeitlich trennen und die Übernahme an einen ausdrücklichen zonenbezogenen Entscheid binden.

**Abnahme** Für 1, 3, 6, 12 und 24 Stunden werden MAE, Bias und P90 auf vergleichbaren Zeitpunkten berechnet. Geänderte Prüftemperaturen ändern keine Koeffizienten. Nicht unterscheidbare Ventilgruppen erzeugen keinen erfundenen Heizgewinn. Unvollständige Evidenz oder Platzhalter sperren die Übernahme. Der Bediener sieht fehlende, schwächere und bessere Ergebnisse.

Anwendungsfälle · [UC-0002](gesamt.md#UC-0002)

Entscheidungen · —

Abnahme · —

<a id="REQ-PLN-0028"></a>

#### REQ-PLN-0028 · Fortlaufende Prüfung und Rücknahme

*verbindlich · PLN · Explizit eingeschaltete automatische Temperaturanpassung*

[Quelle](../../../docs/anforderungen/fachbereiche/aktuell.md) · SRC-0004 · [Nachweise](nachweismatrix.md#REQ-PLN-0028)

Eine [Folgeprüfung](../../entwicklung/erstscan.md#laufende-nachprüfung) darf ausschließlich Temperaturkoeffizienten freigegebener Zonen anhand des festgelegten gepaarten Vergleichs aktualisieren oder zurücknehmen.

**Abnahme** Prüftage nach dem bisherigen Evidenzende, alle fünf Horizonte und ausreichende Heiz- und Ruhephasen verlangen. Bei fehlendem Vergleich oder Verschlechterung bleibt der Kandidat gesperrt. Gewinnt der eingefrorene Vorgänger auf neuen Daten nach den Rücknahmekriterien, hat er Vorrang. Programme, Heizwirkungen und Anlagenparameter bleiben erhalten. Geänderte Identität oder ein beendeter Lernbetrieb verhindert den automatischen Wechsel.

Anwendungsfälle · [UC-0002](gesamt.md#UC-0002)

Entscheidungen · —

Abnahme · —

<a id="REQ-PLN-0029"></a>

#### REQ-PLN-0029 · Zeitgenaue Komfortprüfung

*verbindlich · PLN · SHADOW-Planung mit persönlichen Wochenpunkten und Ausnahmen*

[Quelle](../../../docs/anforderungen/fachbereiche/aktuell.md) · SRC-0004 · [Nachweise](nachweismatrix.md#REQ-PLN-0029)

Die [Planprüfung](../../entwicklung/zonenprogramme.md) muss wirksame Zeitintervalle samt Fälligkeit des Nominalziels auch zwischen zwei vollen Stunden berücksichtigen.

**Abnahme** Eine einminütige Vorgabe erhält keinen Beitrag aus späteren Viertelstunden. Die Wirkung endet am exklusiven Ende. Die zweite Tageshälfte des 48-Stunden-Blicks berücksichtigt kurze Obergrenzen. Erholung nach Lüftung und Ventilhub dürfen keine zusätzliche Überschreitung erlauben. Die UI kennzeichnet die Interpolation. Ohne Heizmodell darf die Zone ein Programm speichern, jedoch keinen daraus erfundenen Heizplan ausgeben.

Anwendungsfälle · [UC-0007](gesamt.md#UC-0007)

Entscheidungen · —

Abnahme · —

<a id="REQ-PLN-0030"></a>

#### REQ-PLN-0030 · Virtuelle Pilotprobe

*verbindlich · PLN · Gemeinsame Pumpengruppe und bewusst ausgewählte Zonen*

[Quelle](../../../docs/anforderungen/fachbereiche/aktuell.md) · SRC-0004 · [Nachweise](nachweismatrix.md#REQ-PLN-0030)

Die [Trockenprobe](../../entwicklung/standortpilot.md) muss die erste Planstunde ausschließlich mit virtuellen Ausgängen aus einem aktuellen serverseitigen SHADOW-Plan prüfen.

**Abnahme** Fehlende oder widersprüchliche Plan-, Zeit-, Zuordnungs- und Durchflussdaten sowie nicht einbezogene Anforderungen derselben Pumpe sperren die Probe. Lauf, Abbruch, Ausfall, Nachlauf und Wiederanlaufsperre sind getrennt überprüfbar. Die Ausgabe trennt Modell- und Standortlücken. Kein erfolgreicher Lauf bewirkt eine reale Freigabe, einen Stellbefehl oder einen nachgewiesenen 14-Tage-Betrieb.

Anwendungsfälle · [UC-0005](gesamt.md#UC-0005)

Entscheidungen · —

Abnahme · —

<a id="REQ-DAT-0004"></a>

#### REQ-DAT-0004 · Frist je Messbindung

*verbindlich · DAT · OBSERVE-Datenqualität je Entität*

[Quelle](../../../docs/anforderungen/fachbereiche/aktuell.md) · SRC-0004 · [Nachweise](nachweismatrix.md#REQ-DAT-0004)

Eine positive Frist in Sekunden je Bindung bestimmt, ab welchem Alter die Messung als veraltet erscheint. Ohne explizite Frist gilt die automatische Warnschwelle für kontinuierliche Messgrößen. Kontakte und Stellbefehle behalten bei belegter Erfassung ihren Zustand bis zur Änderung oder Unterbrechung.

**Abnahme** Eine Frist von 600 s überstimmt eine automatische Schwelle von 300 s. Leeren stellt die Automatik wieder her. Eine erneute Meldung desselben Wertes ist keine Änderung. Unverfügbarkeit und fehlende Abdeckung bleiben sichtbar. Ein Hinweis zur Pumpenruhe unterscheidet Befehl und Rückmeldung und belässt den Rohrmesswert unverändert.

Anwendungsfälle · [UC-0003](gesamt.md#UC-0003)

Entscheidungen · [ADR-0002](gesamt.md#ADR-0002)

Abnahme · —

<a id="REQ-DAT-0005"></a>

#### REQ-DAT-0005 · Verspätete Recorder-Abfrage

*verbindlich · DAT · Historienabruf für Schema 2*

[Quelle](../../../docs/anforderungen/fachbereiche/aktuell.md) · SRC-0004 · [Nachweise](nachweismatrix.md#REQ-DAT-0005)

Ein verspätetes Ergebnis darf nur für dieselbe Recorder-Instanz, passende aktive Bindungen und den zulässigen Zeitbereich wiederverwendet werden. Die Prognosekarte zeigt eine Abfrageverzögerung unabhängig von der Speicherroute.

**Abnahme** Eine verspätete Antwort wird für einen neueren exakten Stichtag um den erneut gelesenen letzten Abschnitt ergänzt. Nach Wechsel der Identität, des Filters oder der Recorder-Instanz wird die alte Antwort verworfen. Ein fehlgeschlagener Abruf liefert keine erfundene Historie.

Anwendungsfälle · [UC-0003](gesamt.md#UC-0003)

Entscheidungen · [ADR-0002](gesamt.md#ADR-0002)

Abnahme · —

<a id="REQ-PLN-0031"></a>

#### REQ-PLN-0031 · Schnellstart ohne Geometrieangaben

*verbindlich · PLN · Neue Installation einer Pumpengruppe im Schnellstart*

[Quelle](../../../docs/anforderungen/fachbereiche/aktuell.md) · SRC-0004 · [Nachweise](nachweismatrix.md#REQ-PLN-0031)

Der Administrator kann mit einem eigenen Temperaturfühler je Luftzone, der Pumpenanforderung und den Ventilanforderungen ein vorläufiges Profil der Version 2 einrichten. Er muss die Signalidentitäten und Zuordnungen bestätigen.

**Abnahme** Ohne Außenfühler, Fensterkontakte, Durchfluss, Rücklauf, Fläche, Höhe oder Rohrlänge ist der Schnellstart möglich. Unbekannte Maße und Anteile bleiben leer. Jeder Kreis hat genau einen Besitzer. Die Einrichtung ersetzt kein vorhandenes Modell. Weder der reguläre Erstscan noch ein qualifiziertes SHADOW-Profil übernehmen die gelockerten Pflichtfelder.

Anwendungsfälle · [UC-0016](gesamt.md#UC-0016)

Entscheidungen · [ADR-0009](gesamt.md#ADR-0009)

Abnahme · —

<a id="REQ-PLN-0032"></a>

#### REQ-PLN-0032 · Begrenzte fortlaufende Auswertung

*verbindlich · PLN · Schnellstart mit lokalem Recorder*

[Quelle](../../../docs/anforderungen/fachbereiche/aktuell.md) · SRC-0004 · [Nachweise](nachweismatrix.md#REQ-PLN-0032)

Die Schätzung muss aus höchstens 90 Tagen abgeschlossener UTC-Stunden der bestätigten Quellen ableitbar sein. Die Integration liest den Verlauf bei der Einrichtung und nach Neustart ein und aktualisiert ihn stündlich.

**Abnahme** Gleiche Stunden derselben Zuordnung ergeben nach Neustart dasselbe Modell. Die Aktualisierung zählt erneut gelesene Stunden nur einmal. Identitätswechsel und Lücken dürfen weder fremde Messungen einmischen noch eine unbekannte Anforderung in Ruhe umdeuten. Fehlende Historie und nicht erreichbarer Recorder sind sichtbar. Ein ausgefallener Lauf liefert keine aktuelle Freigabegrundlage für einen Planimpuls.

Anwendungsfälle · [UC-0016](gesamt.md#UC-0016)

Entscheidungen · [ADR-0009](gesamt.md#ADR-0009)

Abnahme · —

<a id="REQ-PLN-0033"></a>

#### REQ-PLN-0033 · Herkunft der vorläufigen Heizwirkung

*verbindlich · PLN · Einzelne Luftzone mit zeitgleichen Pumpen- und Ventilanforderungen*

[Quelle](../../../docs/anforderungen/fachbereiche/aktuell.md) · SRC-0004 · [Nachweise](nachweismatrix.md#REQ-PLN-0033)

Die Anzeige muss Startannahme, vorläufigen Temperaturtrend und Schätzung aus wiederholten Einzelimpulsen unterscheiden. Betriebsruhe, beobachtete Temperaturänderung und Zahl vollständiger Impulse sind getrennt zu bewerten.

**Abnahme** Ein einstündiger Test über zwei Stundenfelder zählt höchstens einmal. Als vollständiger Impuls gelten 30 bis 90 äquivalente Anforderungsminuten in höchstens zwei benachbarten Stundenfeldern mit zwei ruhigen Vorstunden und drei Nachstunden. Mit einer Vorstunde oder noch offenem Nachlauf bleibt der Trend vorläufig. Unbekannte oder parallele Anforderungen, offene oder unbekannte zugeordnete Fenster und unplausible Sprünge unterbrechen die Auswertung. Für die Stufe mit wiederholtem Nachweis sind mindestens drei vollständige Impulse und eine konsistente positive Wirkung nötig. Auch diese Schätzung bleibt vorläufig. Ein Stundenanteil belegt weder eine genaue Schaltflanke noch einen Durchfluss.

Anwendungsfälle · [UC-0016](gesamt.md#UC-0016)

Entscheidungen · [ADR-0009](gesamt.md#ADR-0009)

Abnahme · —

<a id="REQ-PLN-0034"></a>

#### REQ-PLN-0034 · Vorläufige Prognose und Wärmebedarf

*verbindlich · PLN · Schnellstart mit Raumtemperatur und optionalem Komfortband*

[Quelle](../../../docs/anforderungen/fachbereiche/aktuell.md) · SRC-0004 · [Nachweise](nachweismatrix.md#REQ-PLN-0034)

Das Modell muss Trägheit und Nachwärme einbeziehen und eine vorläufige Vorschau für 1, 3, 6, 12 und 24 Stunden liefern. Die stündlich archivierte Prognose bezeichnet das Mittel der Zielstunde. Die aktuelle Vorschau bezeichnet den Wert am Zielzeitpunkt.

**Abnahme** Neue Schätzungen verändern keine früher ausgegebenen Prognosen. Ohne aktuellen Raumwert bleibt die Vorschau offen. Ohne wirksames Band, bei fehlendem Messwert oder bei offenem oder unklarem zugeordnetem Fenster gibt es keinen Planimpuls. Ein Vorschlag von 15, 30 oder 60 Minuten berücksichtigt die Obergrenzen an Viertelstunden und Programmwechseln der nächsten 24 Stunden. Auch ein positiver Bedarf startet keinen Impuls.

Anwendungsfälle · [UC-0016](gesamt.md#UC-0016)

Entscheidungen · [ADR-0009](gesamt.md#ADR-0009)

Abnahme · —

<a id="REQ-PLN-0035"></a>

#### REQ-PLN-0035 · Gesonderte Betriebsart für betreute Einzelimpulse

*verbindlich · PLN · Örtlich abgenommene Pumpengruppe mit eigener PILOT-Konfiguration*

[Quelle](../../../docs/anforderungen/fachbereiche/aktuell.md) · SRC-0003 · [Nachweise](nachweismatrix.md#REQ-PLN-0035)

PILOT erfordert die separate, zeitlich begrenzte örtliche Abnahme, eine private Datei `thermotwin_pilot.json` und die ausdrückliche Umstellung eines OBSERVE-Eintrags in Home Assistant. Die Dateivorlage enthält keine erteilten Freigaben.

**Abnahme** Eine fehlende oder unvollständige Prüfung, doppelte Endpunkte, fremde Identitäten, widersprüchliche Grenzwerte, eine abgelaufene Freigabe oder eine geänderte Konfiguration sperren den Start. Ausschließliche Schreibzuständigkeit, unabhängige Abschaltung, Pumpenverriegelung, Vorlauf- und Bodenschutz, sichere Einzelhydraulik, Ventilzeiten, Rückmeldungen und Wiederanlaufschutz müssen vor Ort geprüft sein. Testbericht, Modellergebnis und bloßes Vorhandensein der Datei erteilen keine Schaltfreigabe. OBSERVE und Simulation bleiben getrennt.

Anwendungsfälle · [UC-0017](gesamt.md#UC-0017)

Entscheidungen · [ADR-0010](gesamt.md#ADR-0010)

Abnahme · —

<a id="REQ-PLN-0036"></a>

#### REQ-PLN-0036 · Einmalige Freigabe von Zone und Dauer

*verbindlich · PLN · Betreuter Test- oder Planimpuls in PILOT*

[Quelle](../../../docs/anforderungen/fachbereiche/aktuell.md) · SRC-0003 · [Nachweise](nachweismatrix.md#REQ-PLN-0036)

Nur ein Administrator darf für genau eine örtlich zugelassene Zone die angezeigte Dauer eines Test- oder Planimpulses bestätigen. Die Oberfläche kennzeichnet reale Ausgänge und bietet einen unmittelbaren Stopp. Nach der Bestätigung ist eine neue örtliche Freigabe von AUS auf EIN erforderlich.

**Abnahme** Geänderte Dauer, unzulässige Zone, fehlende Berechtigung und laufende Mindestpause sperren den Impuls. Ein Test verwendet die geprüfte Testdauer bis höchstens 3 600 Sekunden. Ein Planimpuls benötigt zusätzlich einen aktuellen Modellnachweis, belegte jüngere Anforderungen und einen zulässigen Bedarf. Beim Schnellstart muss mindestens ein vollständiger Einzelimpuls eine plausible positive Heizwirkung stützen. Startannahmen und frühe Trends dienen nur der passiven Vorschau. Im vollständigen Profil sind getrennte Temperatur- und Wirkungsnachweise erforderlich. Die Prüfung umfasst auch gespeicherte Wärme und die örtliche Obergrenze. Ein vorgemerkter Impuls, ein bestehendes EIN, ein Zeitprogramm, ein Neuladen und die Statusabfrage senden allein keinen Einschaltbefehl. Die Freigabe erlischt bei Abbruch und Fristablauf.

Anwendungsfälle · [UC-0017](gesamt.md#UC-0017)

Entscheidungen · [ADR-0010](gesamt.md#ADR-0010)

Abnahme · —

<a id="REQ-PLN-0037"></a>

#### REQ-PLN-0037 · Überwachung und Anlauf der Pumpengruppe

*verbindlich · PLN · Einschaltfolge und Lauf eines einzelnen PILOT-Impulses*

[Quelle](../../../docs/anforderungen/fachbereiche/aktuell.md) · SRC-0003 · [Nachweise](nachweismatrix.md#REQ-PLN-0037)

Der Adapter muss die bestätigten Ausgänge, Raum- und Schutztemperaturen, örtliche Freigabe, Dienste, Identitäten und Laufgrenzen prüfen. Erst nach gültiger Ventilrückmeldung und Ablauf der Öffnungszeit darf er die Pumpe einschalten.

**Abnahme** Unbekannte, gealterte, wiederhergestellte, bloß angenommene oder vom Benutzer geschriebene Zustände reichen nicht aus. Alle konfigurierten Temperaturen müssen strikt innerhalb ihrer Grenzen liegen. Neue Zustandsmeldungen müssen zur angeforderten Stellung passen. Fehlende Quittung verlängert die zulässige Zeit nicht. Auch bei einer nur kurzzeitig gemeldeten Öffnung eines zugeordneten Fensters verfällt die Freigabe. Ein Fehler während eines laufenden Dienstaufrufs verhindert weitere Einschaltbefehle. Die Software-Rückmeldung allein belegt keine mechanische Stellung.

Anwendungsfälle · [UC-0017](gesamt.md#UC-0017)

Entscheidungen · [ADR-0010](gesamt.md#ADR-0010)

Abnahme · —

<a id="REQ-PLN-0038"></a>

#### REQ-PLN-0038 · Abbruch und gesicherte Abschaltfolge

*verbindlich · PLN · Ende, Störung, Stopp oder Freigabeverlust in PILOT*

[Quelle](../../../docs/anforderungen/fachbereiche/aktuell.md) · SRC-0003 · [Nachweise](nachweismatrix.md#REQ-PLN-0038)

Bei Ende, Stopp, unzulässigem Zustand oder konkurrierendem Zugriff muss die Abschaltung Vorrang haben. Nach einem begonnenen Einschaltvorgang muss der Adapter zuerst das Pumpen-Aus bestätigen und die örtlich festgelegte Nachlaufzeit abwarten, bevor er Ventile schließt.

**Abnahme** Fehlende Rückmeldung, verspätetes Einschalten und offene Dienstaufrufe verhindern eine verfrühte Rückkehr in Bereitschaft. Eine erneut aktive Pumpe unterbricht das Schließen. Erst bei bestätigtem Abschluss und nach Mindestpause ist ein neuer Einzelimpuls zulässig. Der Bedienweg zeigt fehlende Stoppbestätigung an. Die unabhängige örtliche Abschaltung bleibt auch bei Ausfall von Home Assistant erforderlich.

Anwendungsfälle · [UC-0017](gesamt.md#UC-0017)

Entscheidungen · [ADR-0010](gesamt.md#ADR-0010)

Abnahme · —

<a id="REQ-PLN-0039"></a>

#### REQ-PLN-0039 · Wiederanlauf nach unvollständigem Impuls

*verbindlich · PLN · Lokale Speicherung, Entladen und Neustart von PILOT*

[Quelle](../../../docs/anforderungen/fachbereiche/aktuell.md) · SRC-0003 · [Nachweise](nachweismatrix.md#REQ-PLN-0039)

Vor der ersten Ansteuerung muss die Integration den offenen Impuls mit seinen geprüften Identitäten dauerhaft vormerken. Nach einem Abbruch darf die Wiederherstellung ausschließlich die Abschaltung dieser Ausgänge verfolgen.

**Abnahme** Ohne dauerhaft gespeicherten Auftrag kein Einschalten. Bei ausstehender Abschaltung darf ein Entladen keinen erfolgreichen Abschluss vortäuschen. Ein Neustart mit offenem Auftrag löst keinen neuen Heizlauf aus. Ersatzgeräte erhalten keine Befehle für die vorige Identität. Die Vormerkung bleibt bis zum bestätigten Abschluss erhalten. Ein ungeklärter Zustand verlangt die Prüfung vor Ort.

Anwendungsfälle · [UC-0017](gesamt.md#UC-0017)

Entscheidungen · [ADR-0010](gesamt.md#ADR-0010)

Abnahme · —

<a id="REQ-PLN-0040"></a>

#### REQ-PLN-0040 · Bestehenden Schnellstart zum Vollmodell ergänzen

*verbindlich · PLN · Vom Administrator bestätigter Übergang in OBSERVE*

[Quelle](../../../docs/anforderungen/fachbereiche/aktuell.md) · SRC-0004 · [Nachweise](nachweismatrix.md#REQ-PLN-0040)

Der Administrator kann im Schnellstart fehlende Geometrie und Sensoren für den regulären Erstscan ergänzen. Die bisherige Zuordnung von Pumpe, Zonen, Raumfühlern, Heizkreisen und Ventilen bleibt erhalten. Der Wechsel erfordert die gemeinsame Bestätigung aller erfolgreich geprüften Zonen.

**Abnahme** Ein veralteter Zuordnungsstand und ein Tausch bestehender Raumfühler oder Ventile sperren den Übergang. Während der Prüfung bleibt das bisherige Modell erhalten. PILOT bleibt gesperrt. Abbruch, fehlende Nachweise und eine unvollständige Auswahl bewirken keinen Teilwechsel. Nach erfolgreicher gemeinsamer Übernahme bleiben die bisherigen Programme und Signalidentitäten erhalten. Die Rücknahme stellt den vorherigen Schnellstart wieder her.

Anwendungsfälle · [UC-0016](gesamt.md#UC-0016)

Entscheidungen · [ADR-0009](gesamt.md#ADR-0009)

Abnahme · —

<a id="REQ-DAT-0006"></a>

#### REQ-DAT-0006 · Fehlenden Istabgleich nachholen

*verbindlich · DAT · Abgeschlossene archivierte Zielstunden im rückliegenden Sieben-Tage-Fenster*

[Quelle](../../../docs/anforderungen/fachbereiche/aktuell.md) · SRC-0004 · [Nachweise](nachweismatrix.md#REQ-DAT-0006)

Der Messabgleich muss noch offene oder ohne bestätigten Istwert abgeschlossene Prognosezeilen auch nach einem Neustart ohne aktives Prognoseprofil prüfen. Ein später verfügbarer Rohverlauf derselben Messbindung kann den Istwert ergänzen. Für vom Recorder erfasste Messbindungen bleibt die Zielstunde bis zum vollständigen Abruf nach der Speicherkarenz offen. Eine erfolglose Abfrage führt zu einer zeitlich begrenzten Wiederholung.

**Abnahme** Passende nachgelieferte Rohwerte dürfen einen fehlenden Istwert ergänzen. Unvollständige Abrufe oder Rohwerte eines Ersatzsensors liefern keine Bestätigung. Wiederhergestellte, angenommene und optimistische Zustände gelten weder im Recorder noch im Live-Journal als Messnachweis. Ein reines Journalsignal kann bei vollständigem direktem Nachweis auch während einer Recorder-Störung abgeglichen werden. Neue Versuche beachten die dauerhaft vorgemerkte Wartezeit. Ausgabezeit, Prognose, Zielstunde, protokollierte Fensteröffnung und bereits bestätigte Istwerte bleiben erhalten.

Anwendungsfälle · [UC-0005](gesamt.md#UC-0005)

Entscheidungen · [ADR-0003](gesamt.md#ADR-0003)

Abnahme · —

<a id="REQ-PLN-0041"></a>

#### REQ-PLN-0041 · Passiver Raumtemperaturverlauf

*verbindlich · PLN · Laufende Raumtemperatur und archivierte Zielstunden in der gewählten Zone*

[Quelle](../../../docs/anforderungen/fachbereiche/aktuell.md) · SRC-0004 · [Nachweise](nachweismatrix.md#REQ-PLN-0041)

Die Prognosekarte zeigt bis zu sechs Stunden Messverlauf und bis zu 24 Stunden passive Verlaufsschätzung mit einem Zoom auf die nächsten drei Stunden. Die Zeitwerte der laufenden Schätzung beziehen sich auf einzelne Zeitpunkte. Archivprognosen derselben Messbindung beziehen sich auf Mittelwerte der Zielstunden. Mit SHADOW-Profil und bekannten Befehlen setzt die Verlaufsschätzung eine laufende Heizanforderung modellhaft für 60 Minuten fort und berücksichtigt danach die Nachwärme. Bei vereinfachtem Ersatzverfahren gilt der letzte verwertbare Temperaturwert höchstens drei Stunden als konstant.

**Abnahme** Die Kurve reagiert auf beobachtetes Ende der Heizanforderung sowie Öffnen und Schließen eines Fensters. Bei fehlendem aktuellem Temperaturwert fehlt die Verlaufsschätzung. Die Darstellung unterbricht Messlücken, benennt das Ersatzverfahren und zeigt bei der Zeitauswahl genaue Werte. Archivdetails zeigen Zielstunde, Ausgabezeit, Status des Messabgleichs und bei bestätigtem Istwert den absoluten Fehler. Der Abruf verändert keine archivierten Ausgaben und die Schätzung löst keine Schaltung aus.

Die optionale Wärmebilanz der Anzeige muss die Energieänderung von Rohrwasser, Boden und Raum aus Wärmezufuhr und Außenverlust erklären. Die Phasen Heizbeginn, Heizbetrieb und Nachwärme dürfen die berechneten Temperaturen nicht durch Korrekturfaktoren verändern. Eine Lücke belegt keinen Wechsel. Die gemeinsame Ventilkennlinie bleibt während der Anpassung fest. Die Anzeige lässt Messwert, Stundenarchiv, Planung und Stellbefehle unverändert. Archivpunkte müssen nach Ausgabealter und genauer Ausgabezeit unterscheidbar sein.

Bei ausgewählter Konstantdruckstufe gilt pro Heizkreis genau der hinterlegte Volumenstrom dieser Stufe bei voller Öffnung. Lernen, Taktanteile und Änderungen der Vorlauftemperatur dürfen die Tabelle nicht ändern. Ein leerer Eintrag bleibt unbekannt. In der Wärmebilanz darf kein anderer Stufenwert und kein pauschaler Durchfluss einspringen. Die Angabe der mechanischen Stufe 1, 2 oder 3 löst keine Pumpenschaltung aus.

Bei Verwendung der getrennten Oberflächenspeicher bleibt die gesamte Wärmekapazität des Bodens erhalten. Jeder eigene Heizkreis tauscht Wärme über seinen Estrich und seine Oberfläche mit dem gemeinsamen Raum aus. Die Raumzone darf einen eigenen effektiven Wärmeübergang verwenden. Ein verwertbarer Rücklauf ersetzt die modellierte Austrittstemperatur ausschließlich in der rückblickenden Leistungsbilanz. Ohne eindeutige Messzuordnung oder nachgewiesene volle Anforderung bleibt der modellierte Austritt maßgebend. Der Energieeintrag darf nur einmal gezählt werden.

Die optionale Lüftungsvariante der laufenden Anzeige lernt aus früheren bestätigten Öffnungen und geschlossenen Zeiträumen. Bei geschlossenen Fenstern zeigt sie die wahrscheinlichste Öffnung innerhalb von drei Stunden, deren Zeitfenster und die getrennten Eintrittswahrscheinlichkeiten für eine und drei Stunden. Bei bereits geöffneten Fenstern vergleicht sie sofortiges Schließen mit der geschätzten Restdauer. Die Anzeige berücksichtigt gemeinsame Öffnungen und die Erholung nach dem Schließen. Datenlücken sind kein Nachweis geschlossener Fenster. Vorläufige Schätzungen und fehlende Varianten bleiben erkennbar. Kein Szenario ändert die ausgegebenen Stundenprognosen, die bisherige Viertelstundenplanung oder Aktoren. Der separate adaptive Fahrplan kann die gelernten Verläufe als Eingang verwenden.

Anwendungsfälle · [UC-0005](gesamt.md#UC-0005)

Entscheidungen · [ADR-0003](gesamt.md#ADR-0003)

Abnahme · —

<a id="REQ-PLN-0042"></a>

#### REQ-PLN-0042 · Adaptiver passiver Heizfahrplan

*verbindlich · PLN · OBSERVE mit rollendem, stabilisiertem SHADOW-Profil*

[Quelle](../../../docs/anforderungen/fachbereiche/aktuell.md) · SRC-0004 · [Nachweise](nachweismatrix.md#REQ-PLN-0042)

Der zusätzliche Fahrplan muss die nächsten 48 Stunden gemeinsam über die Pumpengruppe mit 0 oder 100 Prozent bewerten. Die ersten 1, 3, 6, 12, 24 und 48 Stunden begrenzen aufeinanderfolgende Abschnitte mit 1, 5, 10, 15, 30 und 60 Minuten Schrittweite. Programmwechsel, Fristen und Ventilhub bleiben zeitgenau. Der Fahrplan darf weder auf den Pilotbetrieb noch auf die bisherige Viertelstundenplanung zurückwirken.

Jeder SHADOW-Vorgabepunkt darf ohne Komfortmaximum gespeichert werden. In diesem Zeitraum bleiben Minimum und Nominalwert wirksam. Die nächste gesetzte Obergrenze ist mit Nachwärme zu prüfen. Eingabefehler dürfen kein Maximum löschen. Technische Anlagenlimits bleiben zwingend.

Bei expliziter Nachtabsenkung darf die trockene Prognose das reguläre Nachtmaximum durch bereits abklingende Restwärme bis zur einmal je Zone und Nacht festgelegten Grenze überschreiten. Der gespeicherte Spielraum gilt für alle eigenen Impulse zusammen und darf nach einer Neuplanung oder einem Neustart nicht steigen. Neue eigene Wärmeeinträge in der Nacht unterliegen der strikten Prüfung. Bei ausdrücklich aktiviertem Vorheizen darf nur der vorbereitende Impuls für das steigende Morgenminimum das Nachtmaximum bis zum folgenden Morgenmaximum überschreiten. Der Planer muss einen möglichst späten Beginn unter Beachtung der hydraulischen Grenzen suchen und den Überschuss am Zieltermin minimieren. Jedes steigende Minimum muss unabhängig von der Uhrzeit mit derselben physikalischen Rückwärtsrechnung geplant und beim Wechsel bewertet werden. Laufende Mindestvorgaben haben Vorrang vor einem späten Start. Der Planer muss kürzere Impulse und Folgeimpulse unter Einhaltung von Mindestpausen und nachfolgenden Obergrenzen prüfen. Die vorausschauende Lüftungsreserve muss mit verfügbarem Speicherprofil aktuelle CO₂-Meldungen und gelernte Öffnungen verbinden. Frühere, spätere und ausbleibende Lüftung sind alternative Verläufe. Bei ausbleibender Öffnung darf keine fiktive Entnahme fortgeschrieben werden. Nur vor der Öffnung eingebrachte Wärme zählt als Reserve. Ein Vorziehen setzt eine erwartete oder fällige CO₂-Schwelle und eine verbesserte Wiedererwärmung voraus. Eine kurzfristig vermutete Öffnung darf keinen eigenen Impuls erzeugen. Dauer und Heizkreis bleiben gleich. Geplanter Wärmeeintrag und Schaltzahl dürfen nicht steigen. Die Komfortprüfung erfolgt mit und ohne die kurzfristige Lüftung. Ohne Speicherprofil darf die beobachtete Erholung aus getrennt geprüften Recorder-Episoden geschätzt werden. Unbekannte Speichermassen bleiben offen. Ohne Hüllverluste muss die Energiebilanz auch während der Wiedererwärmung geschlossen bleiben. Der Wocheneditor warnt bei einem Maximum unter dem vorherigen Nominalwert und einem Minimum über dem vorherigen Maximum. Der Fahrplan zeigt bei Programmwechseln prognostizierte Konflikte an. Plausibilitätswarnungen verhindern das Speichern gültiger Bänder nicht.

**Abnahme** Im Grundraster entstehen 174 Intervalle. Die Minutennachprüfung einschließlich Nachwärme verwirft eigene Heizimpulse, soweit sie das jeweils wirksame trockene Maximum der Zielzone überschreiten oder eine Überschreitung verstärken. Wärme durchlaufender Leitungen beeinflusst Prognose und eigenen Heizbedarf der durchquerten Zone. Ihr Komfortmaximum darf den Heizkreis einer anderen Zielzone nicht sperren. Manuelle Sperren und Hydraulik haben Vorrang. Dann entscheiden Mindestdefizit, zeitintegrierter quadratischer Nominalfehler, geschätzte Wärme, späterer Beginn und Schaltzahl. Eine Budgetgrenze bleibt sichtbar. Ein einmaliger Zieltermin verändert weder das Wochenprogramm noch die gespeicherte Vergleichsplanung. Nur die Hintergrundberechnung liefert kompakte Diagnosen für den Recorder.

Die rollierende Suche aktualisiert die nächsten 1, 3, 6, 12, 24 und 48 Stunden spätestens nach 1, 5, 15, 30, 60 und 180 Minuten bei laufender, verfügbarer Berechnung. Die größte fällige Stufe umfasst alle kürzeren. Eine kleinere Stufe erhält die späteren Schaltzeiten und prüft trotzdem die gesamte Temperaturentwicklung. Ein nicht mehr zulässiger Vorplan erfordert eine erweiterte Suche. Eine nicht abgeschlossene Fernplanung bleibt auch nach einer erfolgreichen Nahprüfung als vorläufig erkennbar.

Anwendungsfälle · [UC-0005](gesamt.md#UC-0005)

Entscheidungen · —

Abnahme · —

### Komfort, Zeitpläne und Lüftung


<a id="SCH-01"></a>

#### SCH-01 · Wiederverwendbare Raumprogramme

*Zielvertrag · COM · Wochenplanverwaltung*

[Quelle](../../../docs/anforderungen/fachbereiche/com.md) · SRC-0001 · U · [Kapitel 6](#kapitel-6) · [Nachweise](nachweismatrix.md#SCH-01)

Der Nutzer MUSS beliebig viele benannte Programme anlegen, kopieren, bearbeiten und löschen können. Pro Raum wird genau ein aktives Programm ausgewählt. Programme können von mehreren Räumen verwendet werden. Eine Änderung zeigt alle betroffenen Räume vor dem Speichern an.

**Abnahme** Ein benanntes Programm wird erstellt, kopiert, bearbeitet und gelöscht. Pro Raum bleibt genau ein Programm aktiv. Vor Speicherung einer gemeinsam genutzten Vorlage zeigt der Editor alle betroffenen Räume.

Anwendungsfälle · [UC-0007](gesamt.md#UC-0007)

Entscheidungen · —

Abnahme · [AT-04](gesamt.md#AT-04)

<a id="SCH-02"></a>

#### SCH-02 · Schema eines Programmpunkts

*Zielvertrag · COM · Programmschema*

[Quelle](../../../docs/anforderungen/fachbereiche/com.md) · SRC-0001 · U · [Kapitel 6](#kapitel-6) · [Nachweise](nachweismatrix.md#SCH-02)

Ein Programmpunkt enthält id, weekdays, local_time, nominal_c, minimum_offset_k und maximum_offset_k. Wochentage sind Montag bis Sonntag und die Punktezahl ist fachlich nicht begrenzt. COM-01 definiert Einheiten, Offsetvalidierung und die Berechnung der Grenzen.

**Abnahme** Der Export enthält ID, einen oder mehrere gültige Wochentage, lokale Uhrzeit, Nominal und beide Offsetfelder. Viele über die Wochenprogramme verteilte Punkte bleiben vollständig erhalten. Die Ableitung und Einheiten werden unter COM-01 geprüft.

Anwendungsfälle · [UC-0007](gesamt.md#UC-0007)

Entscheidungen · [ADR-0007](gesamt.md#ADR-0007)

Abnahme · [AT-04](gesamt.md#AT-04)

<a id="SCH-03"></a>

#### SCH-03 · Validierung der Programmpunkte

*Zielvertrag · COM · Programmeditor und API*

[Quelle](../../../docs/anforderungen/fachbereiche/com.md) · SRC-0001 · S · [Kapitel 6](#kapitel-6) · [Nachweise](nachweismatrix.md#SCH-03)

Negative oder nicht endliche Offsets sind ungültig. Abgeleitete Grenzen müssen zur konfigurierten Raumtemperaturspanne passen. Nominaländerungen verschieben beide Grenzen bei unveränderten Offsets. Doppelte Zeitpunkte je Wochentag werden zurückgewiesen. Schema-Migration und Ersatzwerte stehen in Kapitel 38 und 42.

**Abnahme** Negativer oder nicht endlicher Offset, doppelte lokale Zeit am gleichen Wochentag und unzulässige Raumtemperatur werden einzeln abgewiesen. Eine Nominaländerung verschiebt beide berechneten Grenzen um denselben Betrag.

Anwendungsfälle · [UC-0007](gesamt.md#UC-0007)

Entscheidungen · [ADR-0007](gesamt.md#ADR-0007)

Abnahme · [AT-04](gesamt.md#AT-04)

<a id="SCH-04"></a>

#### SCH-04 · Zyklischer Wochenplan

*Zielvertrag · COM · Auswertung lokaler Programmpunkte*

[Quelle](../../../docs/anforderungen/fachbereiche/com.md) · SRC-0001 · S · [Kapitel 6](#kapitel-6) · [Nachweise](nachweismatrix.md#SCH-04)

Zeitpunkte definieren stückweise konstante Nominalwerte und Offsets. Sie gelten bis zum nächsten Punkt der zyklischen Woche. Vor dem ersten Punkt gilt der letzte Punkt der Vorwoche. Mindestens ein Punkt je Programm ist erforderlich. Das Ende eines höheren Abschnitts wird beim vorausschauenden Auslaufen berücksichtigt.

**Abnahme** Vor dem ersten Montagspunkt gilt der letzte Vorwochenpunkt. Bei einem Wechselzeitpunkt tritt der neue Wert unmittelbar ein. Ein leeres Programm ist ungültig und der Planer kennt das Ende eines höheren Abschnitts.

Anwendungsfälle · [UC-0007](gesamt.md#UC-0007)

Entscheidungen · —

Abnahme · [AT-04](gesamt.md#AT-04)

<a id="SCH-05"></a>

#### SCH-05 · Vorheizen und Nominalfrist

*Zielvertrag · COM · Geplanter Komfortanstieg*

[Quelle](../../../docs/anforderungen/fachbereiche/com.md) · SRC-0001 · U · [Kapitel 6](#kapitel-6) · [Nachweise](nachweismatrix.md#SCH-05)

Zum Beginn eines höheren Komfortabschnitts muss der Regler mindestens T_min anstreben und dafür vorheizen. Anschließend ist T_nom innerhalb der konfigurierten Erholungsfrist das Ziel. T_min allein ist keine dauerhafte nominale Zielerfüllung. Bei verspäteter Aktivierung oder fehlender Heizfähigkeit wird die erreichbare Zeit angezeigt (Kapitel 38).

**Abnahme** Simulation mit trägem Boden weist Vorheizen auf das Minimum zur Startzeit und das Nominalziel innerhalb der Frist aus. Verbleib beim Minimum wird als Nominalverfehlung erkannt. Bei verspäteter Aktivierung oder zu schwacher Heizung erscheint die erreichbare Zeit.

Anwendungsfälle · [UC-0007](gesamt.md#UC-0007)

Entscheidungen · —

Abnahme · [AT-04](gesamt.md#AT-04) · [AT-26](gesamt.md#AT-26)

<a id="SCH-06"></a>

#### SCH-06 · Sofortige Zielaktualisierung

*Zielvertrag · COM · Programmwechsel im laufenden Betrieb*

[Quelle](../../../docs/anforderungen/fachbereiche/com.md) · SRC-0001 · S · [Kapitel 6](#kapitel-6) · [Nachweise](nachweismatrix.md#SCH-06)

Programmwechsel und gültige Änderungen werden sofort in die Zielplanung übernommen. Physische Befehle erfolgen nach den hydraulischen Sequenzregeln. Betriebsgrenzen können jederzeit unterbrechen. Ein Programmwechsel setzt gelernte Gebäudeparameter nicht zurück.

**Abnahme** Nach Änderung steht das neue Ziel in der nächsten Planungsanfrage. Ein aktiver Vorgang hält seine zulässige Übergangsstelle ein und ein Sicherheitsereignis kann ihn sofort unterbrechen. Modellparameter bleiben erhalten.

Anwendungsfälle · [UC-0007](gesamt.md#UC-0007)

Entscheidungen · —

Abnahme · [AT-04](gesamt.md#AT-04)

<a id="SCH-07"></a>

#### SCH-07 · Wochenvorschau und atomare Speicherung

*Zielvertrag · COM · Programmeditor*

[Quelle](../../../docs/anforderungen/fachbereiche/com.md) · SRC-0001 · S · [Kapitel 6](#kapitel-6) · [Nachweise](nachweismatrix.md#SCH-07)

Der Editor zeigt mindestens sieben Tage mit Nominalwert, beiden Offsets und abgeleiteten Grenzen sowie wirksame Ausnahmen, Zielerreichungsfrist und Auslaufphase. Eingaben werden atomar und versioniert gespeichert. Absolut dargestellte Grenzen sind berechnet. Gespeichert werden Nominalwert und Offsets.

**Abnahme** Sieben Tage zeigen Nominal, Offsets, berechnete Grenzen, Ausnahmen, Frist und Auslauf. Ein unterbrochener Speichervorgang hinterlässt die vorige Version. Der Export enthält gespeicherte Nominalwerte und Offsets.

Anwendungsfälle · [UC-0007](gesamt.md#UC-0007)

Entscheidungen · —

Abnahme · [AT-04](gesamt.md#AT-04) · [AT-24](gesamt.md#AT-24)

<a id="TIM-01"></a>

#### TIM-01 · Zeitzone und UTC-Zeitpunkte

*Zielvertrag · COM · Installationszeit und Ereignisspeicher*

[Quelle](../../../docs/anforderungen/fachbereiche/com.md) · SRC-0001 · S · [Kapitel 7](#kapitel-7) · [Nachweise](nachweismatrix.md#TIM-01)

Programme verwenden die IANA-Zeitzone der Installation. Speicherung von Ereignissen und Ausnahmen erfolgt als UTC-Zeitpunkt plus Herkunftszeitzone. Unterschiedliche Zeitzonen dürfen nicht still vermischt werden.

**Abnahme** Ein Test mit zwei IANA-Zeitzonen löst dasselbe lokale Wochenprogramm zu unterschiedlichen UTC-Zeiten auf. Exportierte Ereignisse und Ausnahmen führen UTC-Zeitpunkt und Herkunftszeitzone.

Anwendungsfälle · [UC-0007](gesamt.md#UC-0007)

Entscheidungen · —

Abnahme · [AT-05](gesamt.md#AT-05)

<a id="TIM-02"></a>

#### TIM-02 · Zeitumstellung im Wochenplan

*Zielvertrag · COM · Fehlende und doppelte Ortszeiten*

[Quelle](../../../docs/anforderungen/fachbereiche/com.md) · SRC-0001 · S · [Kapitel 7](#kapitel-7) · [Nachweise](nachweismatrix.md#TIM-02)

Bei der Umstellung auf Sommerzeit werden übersprungene Programmpunkte zum ersten gültigen Zeitpunkt nach der Lücke ausgewertet. Der zuletzt wirksame Punkt entscheidet. Bei doppelter Herbststunde wird der Zustand aus lokaler Uhrzeit bestimmt. Nach Rücksprung kann das frühere Zeitband erneut gelten. Es wird kein zusätzlicher Heizimpuls allein durch ein doppeltes Uhrzeitereignis ausgelöst.

**Abnahme** Bei Vorwärtssprung entscheidet der zuletzt wirksame übersprungene Punkt. Die wiederholte Stunde wertet das erneut erreichte Zeitband aus und löst durch bloße Wiederholung keinen zusätzlichen Heizimpuls aus.

Anwendungsfälle · [UC-0007](gesamt.md#UC-0007)

Entscheidungen · —

Abnahme · [AT-05](gesamt.md#AT-05)

<a id="OVR-01"></a>

#### OVR-01 · Zeitlich begrenzte Raum-Ausnahmen

*Zielvertrag · COM · Erstellung von Komfortausnahmen*

[Quelle](../../../docs/anforderungen/fachbereiche/com.md) · SRC-0001 · S · [Kapitel 7](#kapitel-7) · [Nachweise](nachweismatrix.md#OVR-01)

Ausnahmen enthalten id, room_ids, starts_at, ends_at, raumbezogenen nominal_c beziehungsweise nominal_delta_k, minimum_offset_k, maximum_offset_k, priority und reason. Partyprofile erhöhen den Zielwert raumabhängig bis zur Endzeit. Ein Endzeitpunkt ist erforderlich. Details zur Basis und Auslaufphase stehen in Kapitel 38.

**Abnahme** Export einer Mehrraumausnahme enthält ID, Räume, Start, Ende, raumbezogene Nominalwerte oder Aufschläge, beide Offsets, Priorität und Grund. Ohne Endzeit wird der Antrag abgewiesen.

Anwendungsfälle · [UC-0007](gesamt.md#UC-0007)

Entscheidungen · —

Abnahme · [AT-06](gesamt.md#AT-06)

<a id="OVR-02"></a>

#### OVR-02 · Vorrangfolge wirksamer Ziele

*Zielvertrag · COM · Komfortauflösung und Lüftung*

[Quelle](../../../docs/anforderungen/fachbereiche/com.md) · SRC-0001 · S · [Kapitel 7](#kapitel-7) · [Nachweise](nachweismatrix.md#OVR-02)

Reihenfolge: Anlagenlimits und obere Regelgrenze, Betriebsfreigabe, Raum-Ausnahme, Raumprogramm, optionale Präsenzanpassung. Langlüftung senkt den daraus bestimmten Nominalwert zusätzlich ab. Kurzlüftung ändert keine Heizanforderung wegen des Lüftens. Eine Party umgeht weder obere Grenzen noch Langlüftungsabsenkung.

**Abnahme** Ein Kombinationsfall mit Anlagensperre, oberer Grenze, fehlender Freigabe, Ausnahme, Programm, Präsenz und Lüftung prüft die Rangfolge. Langlüftung senkt auch ein Partyziel ab. Kurzlüftung ändert die Heizanforderung wegen des Fensters nicht.

Anwendungsfälle · [UC-0007](gesamt.md#UC-0007)

Entscheidungen · —

Abnahme · [AT-06](gesamt.md#AT-06)

<a id="OVR-03"></a>

#### OVR-03 · Konkurrierende Ausnahmen

*Zielvertrag · COM · Auflösung überlappender Zeiträume*

[Quelle](../../../docs/anforderungen/fachbereiche/com.md) · SRC-0001 · S · [Kapitel 7](#kapitel-7) · [Nachweise](nachweismatrix.md#OVR-03)

Bei zeitlich überlappenden Ausnahmen gewinnt die höhere numerische Priorität, bei Gleichstand die zuletzt gespeicherte Revision. Die Oberfläche zeigt aktive und verdrängte Ausnahmen. Nach Ende wird der aktuell regulär gültige Plan berechnet, nicht ein alter Sollwert wiederhergestellt.

**Abnahme** Höchste Priorität gewinnt, bei Gleichstand die letzte Revision. UI zeigt aktive und verdrängte Ausnahme und nach deren Ende den inzwischen geänderten Regelplan.

Anwendungsfälle · [UC-0007](gesamt.md#UC-0007)

Entscheidungen · —

Abnahme · [AT-06](gesamt.md#AT-06) · [AT-27](gesamt.md#AT-27)

<a id="OVR-04"></a>

#### OVR-04 · Persistente Ausnahmen

*Zielvertrag · COM · Ausnahmeende und gespeicherte Wärme*

[Quelle](../../../docs/anforderungen/fachbereiche/com.md) · SRC-0001 · S · [Kapitel 7](#kapitel-7) · [Nachweise](nachweismatrix.md#OVR-04)

Ausnahmen überstehen einen Neustart mit dem ursprünglichen Start, Ende und der ursprünglichen Priorität. Die Intervallgrenzen und die Zulässigkeit des Auslaufens folgen COM-06 und COM-05. Nominallast am Partyende und verbleibende Wärmespeicher werden nach diesen Regeln aufgelöst.

**Abnahme** Eine aktive Ausnahme behält nach Neustart ID, Start, Ende und Priorität. Zeitliche Wirkung, Auslauf und Ende separat gemäß COM-05 und COM-06 prüfen.

Anwendungsfälle · [UC-0007](gesamt.md#UC-0007)

Entscheidungen · —

Abnahme · [AT-06](gesamt.md#AT-06) · [AT-27](gesamt.md#AT-27)

<a id="OCC-01"></a>

#### OCC-01 · Opt-in für Präsenzabsenkung

*Zielvertrag · COM · Anwesenheit und Benutzerkomfort*

[Quelle](../../../docs/anforderungen/fachbereiche/com.md) · SRC-0001 · S · [Kapitel 7](#kapitel-7) · [Nachweise](nachweismatrix.md#OCC-01)

Präsenz ändert standardmäßig keine vom Nutzer gesetzten Komfortgrenzen. Eine separat aktivierbare Präsenzoption darf innerhalb eines vom Nutzer vorgegebenen Abwesenheitsbandes absenken. Negatives Präsenzsignal allein darf weder einen Schlafplan noch eine aktive Ausnahme beenden.

**Abnahme** Negatives Präsenzsignal lässt Standardband, Schlafplan und aktive Ausnahme unverändert. Aktivierte Präsenzoption verwendet ausschließlich das konfigurierte Abwesenheitsband.

Anwendungsfälle · [UC-0007](gesamt.md#UC-0007)

Entscheidungen · —

Abnahme · [AT-06](gesamt.md#AT-06)

<a id="OCC-02"></a>

#### OCC-02 · Unerwartete Rückkehr

*Zielvertrag · COM · Präsenzmeldung und Komfortprognose*

[Quelle](../../../docs/anforderungen/fachbereiche/com.md) · SRC-0001 · S · [Kapitel 7](#kapitel-7) · [Nachweise](nachweismatrix.md#OCC-02)

Anwesenheit kann eine frühere Rückkehr melden, aber nicht rückwirkend Vorheizzeit schaffen. Das System zeigt dann die geschätzte Zeit bis zum Komfortband an. Unbekannte Präsenz wird nicht als Abwesenheit behandelt.

**Abnahme** Eine frühere Rückkehr aktualisiert die Erreichungsprognose ab Empfangszeit. Ein unbekanntes Signal aktiviert kein Abwesenheitsband.

Anwendungsfälle · [UC-0007](gesamt.md#UC-0007)

Entscheidungen · —

Abnahme · [AT-06](gesamt.md#AT-06)

<a id="AIR-01"></a>

#### AIR-01 · Empfehlung und tatsächliche Öffnung

*Zielvertrag · COM · Lüftungsassistenz*

[Quelle](../../../docs/anforderungen/fachbereiche/com.md) · SRC-0001 · S · [Kapitel 22](#kapitel-22) · [Nachweise](nachweismatrix.md#AIR-01)

Manuelles Lüften wird durch Empfehlungen unterstützt. Beobachtete Öffnung, Bewohnerbestätigung und gelernte Ereigniswahrscheinlichkeit sind verschiedene Daten. Wahrscheinliche Lüftung darf mit begrenztem Gewicht in die Energieplanung eingehen, startet aber weder einen Fenstertimer noch eine reale Sollwertabsenkung (Kapitel 41).

**Abnahme** Ignorierte Empfehlung oder hohe Öffnungswahrscheinlichkeit startet keinen Timer und keine Absenkung. Bestätigung, Sensormeldung und Wahrscheinlichkeitswert sind getrennt gespeichert. Vorgriff folgt seinem Budget.

Anwendungsfälle · [UC-0006](gesamt.md#UC-0006)

Entscheidungen · —

Abnahme · [AT-21](gesamt.md#AT-21)

<a id="AIR-02"></a>

#### AIR-02 · Kanalabhängige Luftqualitätshinweise

*Zielvertrag · COM · CO₂, Feuchte, Temperatur und Partikel*

[Quelle](../../../docs/anforderungen/fachbereiche/com.md) · SRC-0001 · S · [Kapitel 22](#kapitel-22) · [Nachweise](nachweismatrix.md#AIR-02)

Empfehlungen berücksichtigen verfügbare CO₂-, Feuchte-, Temperatur- und Partikeldaten getrennt. Grenzwerte und Zielbereiche sind benannte Nutzer-/Standortparameter mit Hysterese und Mindestdauer. Bei fehlendem Kanal wird nur die davon abhängige Bewertung ausgelassen.

**Abnahme** Für jeden vorhandenen Kanal werden Ziel, Hysterese und Mindestdauer berücksichtigt. Entfernen eines Kanals blendet nur die abhängige Bewertung aus.

Anwendungsfälle · [UC-0006](gesamt.md#UC-0006)

Entscheidungen · —

Abnahme · [AT-21](gesamt.md#AT-21)

<a id="AIR-03"></a>

#### AIR-03 · Vergleich des Feuchtegehalts

*Zielvertrag · COM · Empfehlung zum Trocknungspotenzial*

[Quelle](../../../docs/anforderungen/fachbereiche/com.md) · SRC-0001 · S · [Kapitel 22](#kapitel-22) · [Nachweise](nachweismatrix.md#AIR-03)

Für Feuchtevergleiche werden innen und außen temperaturabhängige Feuchtegrößen berechnet, vorzugsweise Feuchteverhältnis bei bekanntem/angenommenem Druck oder konsistente absolute Feuchte. Relative Feuchte innen und außen darf nicht direkt als Trocknungspotenzial verglichen werden. Annahmen zum Luftdruck werden dokumentiert.

**Abnahme** Bei außen höherer relativer, aber niedrigerer absoluter Feuchte ergibt sich mit konsistentem Verfahren korrektes Trocknungspotenzial. Verwendete Druckannahmen sind dokumentiert.

Anwendungsfälle · [UC-0006](gesamt.md#UC-0006)

Entscheidungen · —

Abnahme · [AT-21](gesamt.md#AT-21)

<a id="AIR-04"></a>

#### AIR-04 · Referenz auf Kurzlüftungsregeln

*abgelöst · COM · Historische Lüftungsanforderung*

[Quelle](../../../docs/anforderungen/fachbereiche/com.md) · SRC-0001 · U · [Kapitel 22](#kapitel-22) · [Nachweise](nachweismatrix.md#AIR-04)

Die Verpflichtungen zum bestätigten Episodenstart, zur beim Beginn gespeicherten Schwelle und zum Ausbleiben einer lüftungsbedingten Absenkung, Abschaltung oder Mehrheizung stehen in VNT-01 bis VNT-03.

**Abnahme** AT-28 ausführen und Kurzlüftungspflichten aus VNT-01, VNT-02 und VNT-03 einzeln prüfen.

Anwendungsfälle · [UC-0006](gesamt.md#UC-0006)

Entscheidungen · —

Abnahme · [AT-21](gesamt.md#AT-21) · [AT-28](gesamt.md#AT-28)

Nachfolger · [VNT-01](gesamt.md#VNT-01) · [VNT-02](gesamt.md#VNT-02) · [VNT-03](gesamt.md#VNT-03)

<a id="AIR-05"></a>

#### AIR-05 · Referenz auf Langlüftungsregeln

*abgelöst · COM · Historische Lüftungsanforderung*

[Quelle](../../../docs/anforderungen/fachbereiche/com.md) · SRC-0001 · U · [Kapitel 22](#kapitel-22) · [Nachweise](nachweismatrix.md#AIR-05)

Die Verpflichtungen zur relativen Absenkung bei Langlüftung und zur abschnittsbezogenen Wirkung im Raumgraphen stehen in VNT-04 und VNT-02.

**Abnahme** AT-29 ausführen. Die Langlüftungsabsenkung aus VNT-04 und ihre Begrenzung auf den Raum mit eigener Fensterepisode aus VNT-02 prüfen.

Anwendungsfälle · [UC-0006](gesamt.md#UC-0006)

Entscheidungen · —

Abnahme · [AT-21](gesamt.md#AT-21) · [AT-29](gesamt.md#AT-29)

Nachfolger · [VNT-02](gesamt.md#VNT-02) · [VNT-04](gesamt.md#VNT-04)

<a id="AIR-06"></a>

#### AIR-06 · Referenz auf die Lüftungserholung

*abgelöst · COM · Historische Lüftungsanforderung*

[Quelle](../../../docs/anforderungen/fachbereiche/com.md) · SRC-0001 · S · [Kapitel 22](#kapitel-22) · [Nachweise](nachweismatrix.md#AIR-06)

Die Verpflichtungen zur Erholung nach bestätigtem Fensterschluss, zum erneut aufgelösten Regelplan und zur getrennten Auswertung stehen in VNT-04 bis VNT-06.

**Abnahme** AT-29 ausführen. Begrenzung aufgestauter Anforderungen, Erholung und getrennte Auswertung gemäß VNT-04, VNT-05 und VNT-06 prüfen.

Anwendungsfälle · [UC-0006](gesamt.md#UC-0006)

Entscheidungen · —

Abnahme · [AT-21](gesamt.md#AT-21) · [AT-29](gesamt.md#AT-29)

Nachfolger · [VNT-04](gesamt.md#VNT-04) · [VNT-05](gesamt.md#VNT-05) · [VNT-06](gesamt.md#VNT-06)

<a id="AIR-07"></a>

#### AIR-07 · Voraussetzungen quantitativer Luftwechselmodelle

*Zielvertrag · COM · CO₂- und Feuchtebilanz*

[Quelle](../../../docs/anforderungen/fachbereiche/com.md) · SRC-0001 · S · [Kapitel 22](#kapitel-22) · [Nachweise](nachweismatrix.md#AIR-07)

Ein CO₂-/Feuchte-Luftwechselmodell benötigt Raumvolumen und begrenzte Quellen. Es berücksichtigt Luftaustausch mit Nachbarräumen. Reine CO₂-Abnahme beweist keine Außenlüftung. Fehlen Volumen oder Daten, wird die quantitative Berechnung deaktiviert und eine empirische Temperaturreaktion verwendet. Querlüftungsdetails stehen in Kapitel 40.

**Abnahme** Eine CO₂-Umverteilung zwischen Räumen wird nicht als Außenluftwechsel ausgegeben. Ohne Volumen oder hinreichende Daten bleibt nur die empirische Temperaturreaktion. Ein quantitatives Modell enthält die eingegrenzten Quellen.

Anwendungsfälle · [UC-0006](gesamt.md#UC-0006)

Entscheidungen · —

Abnahme · [AT-21](gesamt.md#AT-21) · [AT-30](gesamt.md#AT-30)

<a id="AIR-08"></a>

#### AIR-08 · Aussagegrenzen von Luftqualitätssensoren

*Zielvertrag · COM · VOC, Partikel und Oberflächentemperatur*

[Quelle](../../../docs/anforderungen/fachbereiche/com.md) · SRC-0001 · S · [Kapitel 22](#kapitel-22) · [Nachweise](nachweismatrix.md#AIR-08)

VOC-Indexwerte verschiedener Geräte sind nicht austauschbar. Ohne Außen-Partikelmessung wird nicht behauptet, dass Außenluft die PM-Werte verbessert. Keine Gesundheits- oder Schimmelfreiheitsgarantie aus Raumluftmessungen. Fehlende Oberflächentemperaturen begrenzen Feuchterisikobewertung.

**Abnahme** Verschiedene VOC-Indizes werden gerätebezogen geführt. Fehlende Außen-PM verhindert eine PM-Verbesserungsbehauptung. Ohne Oberflächentemperatur weist die Ansicht begrenzte Feuchterisikobewertung aus.

Anwendungsfälle · [UC-0006](gesamt.md#UC-0006)

Entscheidungen · —

Abnahme · [AT-21](gesamt.md#AT-21)

<a id="AIR-09"></a>

#### AIR-09 · Gültigkeit und Ruhezeiten von Hinweisen

*Zielvertrag · COM · Benachrichtigungskanal für Lüftung*

[Quelle](../../../docs/anforderungen/fachbereiche/com.md) · SRC-0001 · S · [Kapitel 22](#kapitel-22) · [Nachweise](nachweismatrix.md#AIR-09)

Benachrichtigungen erhalten Grund, betroffenen Raum, empfohlenen nächsten Schritt und Gültigkeit. Standard-Sperrzeit für gleichartige Hinweise ist 30 Minuten. Kritische Ereignisse können sie durchbrechen. Zustellkanal und Ruhezeiten werden vom Nutzer eingerichtet.

**Abnahme** Ein Hinweis enthält Grund, Raum, Handlung und Gültigkeit. Ein regulärer gleichartiger Hinweis wird vor Ablauf von 30 min unterdrückt. Kritische Ereignisse können das Intervall durchbrechen. Kanal und Ruhezeit sind konfigurierbar.

Anwendungsfälle · [UC-0006](gesamt.md#UC-0006)

Entscheidungen · —

Abnahme · [AT-21](gesamt.md#AT-21)

<a id="COM-01"></a>

#### COM-01 · Einheitliche Ableitung des Komfortbands

*Zielvertrag · COM · Schema, API, Oberfläche und Regelung*

[Quelle](../../../docs/anforderungen/fachbereiche/com.md) · SRC-0001 · U · [Kapitel 38](#kapitel-38) · [Nachweise](nachweismatrix.md#COM-01)

Das Schema speichert T_nom in °C sowie δ_min und δ_max in K, beide ≥ 0. Es gilt T_min = T_nom − δ_min und T_max = T_nom + δ_max. API, Oberfläche, Planer und Fallback verwenden dieselbe Berechnung.

**Abnahme** Für 21 °C und 0,7/0,4 K zeigen API, Oberfläche, Planer und Fallback dieselben Grenzen 20,3 und 21,4 °C. Negative Offsets werden abgewiesen.

Anwendungsfälle · [UC-0007](gesamt.md#UC-0007)

Entscheidungen · [ADR-0007](gesamt.md#ADR-0007)

Abnahme · [AT-04](gesamt.md#AT-04) · [AT-26](gesamt.md#AT-26)

<a id="COM-02"></a>

#### COM-02 · Verbindliche Nominalfrist nach Komfortanstieg

*Zielvertrag · COM · Zielerreichung und reguläres Halten*

[Quelle](../../../docs/anforderungen/fachbereiche/com.md) · SRC-0001 · S · [Kapitel 38](#kapitel-38) · [Nachweise](nachweismatrix.md#COM-02)

Bei einem geplanten Anstieg ist T_min zum Starttermin die Mindestanforderung. Danach muss T_nom innerhalb nominal_recovery_time_s erreicht werden. Standard 7200 s mit nominal_tolerance_k = 0,2 K. Im regulären Halten gilt mindestens max(T_min, T_nom − Toleranz). Unveränderte Sollwerte, neue Planungen oder Neustarts setzen die Frist nicht zurück. Unerreichbarkeit wird mit Ursache und neuer Prognose ausgewiesen.

**Abnahme** Zum Start prüft der Regler das Minimum, bei Standardfrist nach 7200 s die Erreichung innerhalb 0,2 K. Replan und Neustart verlängern die Frist nicht. Nicht erreichbares Ziel hat Grund und aktualisierte Prognose.

Anwendungsfälle · [UC-0007](gesamt.md#UC-0007) · [UC-0012](gesamt.md#UC-0012)

Entscheidungen · —

Abnahme · [AT-11](gesamt.md#AT-11) · [AT-19](gesamt.md#AT-19) · [AT-26](gesamt.md#AT-26)

<a id="COM-03"></a>

#### COM-03 · Obergrenze einschließlich Nachwärme

*Zielvertrag · COM · Planfreigabe und gemessene Überschreitung*

[Quelle](../../../docs/anforderungen/fachbereiche/com.md) · SRC-0001 · S · [Kapitel 38](#kapitel-38) · [Nachweise](nachweismatrix.md#COM-03)

T_max ist eine harte Grenze für zulässige Heizpläne einschließlich Nachwärme und geprüfter Unsicherheit. Gemessene Überschreitungen lösen Unterdrückung zusätzlicher Wärme aus. Fremdwärme, Modellfehler und plötzliche Zielabsenkung können dennoch Überschreitungen verursachen. Diese bleiben sichtbar und werden nach Ursache bewertet. Ein reines Heizsystem darf keine sofortige Abkühlung versprechen.

**Abnahme** Ein Kandidat mit Überschreitung im konservativen Nachwärmeszenario wird verworfen. Ein injizierter externer Überschwinger wirkt als Sperre zusätzlicher Wärme und bleibt mit Ursache sichtbar.

Anwendungsfälle · [UC-0007](gesamt.md#UC-0007) · [UC-0012](gesamt.md#UC-0012)

Entscheidungen · —

Abnahme · [AT-19](gesamt.md#AT-19) · [AT-26](gesamt.md#AT-26)

<a id="COM-04"></a>

#### COM-04 · Aufgelöste Partyziele

*Zielvertrag · COM · Raumbezogene Aufschläge und Vorschau*

[Quelle](../../../docs/anforderungen/fachbereiche/com.md) · SRC-0001 · S · [Kapitel 38](#kapitel-38) · [Nachweise](nachweismatrix.md#COM-04)

Eine Party enthält je Raum einen höheren Nominalwert oder einen positiven Aufschlag. Aufschläge werden beim Aktivieren einmal gegen den dann gültigen Basisplan aufgelöst und bis zum Ende konstant gehalten. Beide Werte bleiben im Protokoll. Fehlende Offsets erben die aufgelösten Raumwerte. Nach Ende gilt der inzwischen aktuelle Basisplan. Die Vorschau zeigt Konflikte bereits beim Anlegen.

**Abnahme** Aufschläge werden je Raum beim Start aus dem Basisplan aufgelöst. Mitten in der Ausnahme ändert sich nur der Basisplan, der fixierte Partywert bleibt. Ende übernimmt aktuellen Plan. Vorschau zeigt Konflikte und Protokoll beide Werte.

Anwendungsfälle · [UC-0007](gesamt.md#UC-0007)

Entscheidungen · —

Abnahme · [AT-06](gesamt.md#AT-06) · [AT-27](gesamt.md#AT-27) · [AT-29](gesamt.md#AT-29)

<a id="COM-05"></a>

#### COM-05 · Vorausschauendes Auslaufen

*Zielvertrag · COM · Anstehender niedrigerer Zielabschnitt*

[Quelle](../../../docs/anforderungen/fachbereiche/com.md) · SRC-0001 · U · [Kapitel 38](#kapitel-38) · [Nachweise](nachweismatrix.md#COM-05)

Vor einem bekannten niedrigeren Folgeabschnitt darf innerhalb coast_max_s, Standard 7200 s, vorausschauend bis T_min ausgelaufen werden. Das ist nach erreichter Nominaltemperatur zulässig. Bei sehr kurzer Ausnahme auch dann, wenn deren Nachheizung erst nach dem Ende nutzen würde. Dieser Sonderfall wird als verkürzter Komfortauftrag angezeigt. Am Partyende ist kein erneutes Aufheizen auf T_nom erforderlich.

**Abnahme** Nach Nominalerreichung kann ab 7200 s vor dem Ende bis T_min ausgelaufen werden. Bei einer sehr kurzen Ausnahme wird verspätet wirksame Nachheizung als verkürzter Komfortauftrag ausgewiesen. Am Ende entsteht kein erneuter Nominalauftrag.

Anwendungsfälle · [UC-0007](gesamt.md#UC-0007)

Entscheidungen · —

Abnahme · [AT-19](gesamt.md#AT-19) · [AT-27](gesamt.md#AT-27)

<a id="COM-06"></a>

#### COM-06 · Grenzsprung und Migration absoluter Bänder

*Gruppe · COM · Komfortübergang und Datenmigration*

[Quelle](../../../docs/anforderungen/fachbereiche/com.md) · SRC-0001 · S · [Kapitel 38](#kapitel-38) · [Nachweise](nachweismatrix.md#COM-06)

Die Verpflichtungen sind in REQ-COM-0100, REQ-COM-0101, REQ-COM-0102 einzeln beschrieben.

**Abnahme** Die Einzelabnahmen von REQ-COM-0100, REQ-COM-0101, REQ-COM-0102 sind erforderlich.

Anwendungsfälle · [UC-0007](gesamt.md#UC-0007)

Entscheidungen · —

Abnahme · [AT-27](gesamt.md#AT-27)

Teilregeln · [REQ-COM-0100](gesamt.md#REQ-COM-0100) · [REQ-COM-0101](gesamt.md#REQ-COM-0101) · [REQ-COM-0102](gesamt.md#REQ-COM-0102)

<a id="REQ-COM-0100"></a>

#### REQ-COM-0100 · Rechtsseitiger Programm- und Ausnahmewechsel

*Zielvertrag · COM · Komfortübergang und Datenmigration*

[Quelle](../../../docs/anforderungen/fachbereiche/com.md) · SRC-0001 · S · [Kapitel 38](#kapitel-38) · [Nachweise](nachweismatrix.md#REQ-COM-0100)

Programmpunkte gelten ab ihrem Zeitpunkt. Ausnahmen sind im halboffenen Intervall [start, end) wirksam.

**Abnahme** Ein Abtastwert unmittelbar vor, genau an und unmittelbar nach jeder Grenze erhält die definierte Programm- beziehungsweise Ausnahmerevision.

Anwendungsfälle · [UC-0007](gesamt.md#UC-0007)

Entscheidungen · —

Abnahme · [AT-27](gesamt.md#AT-27)

Ursprung · [COM-06](gesamt.md#COM-06)

<a id="REQ-COM-0101"></a>

#### REQ-COM-0101 · Passiver Übergang bei widersprüchlichen Grenzen

*Zielvertrag · COM · Komfortübergang und Datenmigration*

[Quelle](../../../docs/anforderungen/fachbereiche/com.md) · SRC-0001 · S · [Kapitel 38](#kapitel-38) · [Nachweise](nachweismatrix.md#REQ-COM-0101)

Liegt die bisherige Untergrenze über dem neuen Maximum, unterbleibt planbares Weiterheizen. Die Zeit bis zur passiven Abkühlung wird ausgewiesen.

**Abnahme** Ein Test mit überlappungsfreien Bändern erzeugt nach dem Übergang keinen aufladenden Heizschritt und zeigt die errechnete Abkühlzeit.

Anwendungsfälle · [UC-0007](gesamt.md#UC-0007)

Entscheidungen · —

Abnahme · [AT-27](gesamt.md#AT-27)

Ursprung · [COM-06](gesamt.md#COM-06)

<a id="REQ-COM-0102"></a>

#### REQ-COM-0102 · Atomare Migration absoluter Komfortgrenzen

*Zielvertrag · COM · Komfortübergang und Datenmigration*

[Quelle](../../../docs/anforderungen/fachbereiche/com.md) · SRC-0001 · S · [Kapitel 38](#kapitel-38) · [Nachweise](nachweismatrix.md#REQ-COM-0102)

Schema 1 wird mit δ_min = nominal − minimum und δ_max = maximum − nominal atomar migriert. Ungültige Bestandswerte werden vor Überschreiben abgefangen.

**Abnahme** Ein gültiger Datensatz liefert dieselben drei Temperaturwerte und neue relative Offsets. Bei einem ungültigen alten Band bleibt die Originalrevision erhalten und für Nutzung gesperrt.

Anwendungsfälle · [UC-0007](gesamt.md#UC-0007)

Entscheidungen · —

Abnahme · [AT-27](gesamt.md#AT-27)

Ursprung · [COM-06](gesamt.md#COM-06)

<a id="VNT-01"></a>

#### VNT-01 · Raumweise Fensterepisode

*Zielvertrag · COM · Bestätigte Kontaktflanken und Zeitgrenze*

[Quelle](../../../docs/anforderungen/fachbereiche/com.md) · SRC-0001 · U · [Kapitel 39](#kapitel-39) · [Nachweise](nachweismatrix.md#VNT-01)

Zustände je Raum: GESCHLOSSEN, KURZLÜFTUNG, LANGLÜFTUNG, ERHOLUNG und UNBEKANNT. Die erste bestätigte Öffnung startet eine Episode am Zeitstempel der ursprünglichen Flanke. Weitere offene Fenster verlängern dieselbe Episode. Ende erst nach bestätigtem Schließen aller Raumfenster. grace_s wird beim Start gespeichert. Standard 1200 s. Bis einschließlich dieser Dauer bleibt Kurzlüftung, erst danach Langlüftung.

**Abnahme** Die erste bestätigte Öffnung verwendet Originalflankenzeit und gespeicherte grace_s. Überlappende Fenster ergeben nur eine Episode. Bis einschließlich 1200 s gilt der Kurzstatus. Ende erfordert bestätigtes Schließen aller Fenster.

Anwendungsfälle · [UC-0006](gesamt.md#UC-0006)

Entscheidungen · —

Abnahme · [AT-21](gesamt.md#AT-21) · [AT-28](gesamt.md#AT-28)

<a id="VNT-02"></a>

#### VNT-02 · Schattenverlauf bei Kurzlüftung

*Gruppe · COM · Planung und Fallback bei Fenstereinfluss*

[Quelle](../../../docs/anforderungen/fachbereiche/com.md) · SRC-0001 · S · [Kapitel 39](#kapitel-39) · [Nachweise](nachweismatrix.md#VNT-02)

Die Verpflichtungen sind in REQ-COM-0103, REQ-COM-0104, REQ-COM-0105 einzeln beschrieben.

**Abnahme** Die Einzelabnahmen von REQ-COM-0103, REQ-COM-0104, REQ-COM-0105 sind erforderlich.

Anwendungsfälle · [UC-0006](gesamt.md#UC-0006)

Entscheidungen · —

Abnahme · [AT-11](gesamt.md#AT-11) · [AT-28](gesamt.md#AT-28)

Teilregeln · [REQ-COM-0103](gesamt.md#REQ-COM-0103) · [REQ-COM-0104](gesamt.md#REQ-COM-0104) · [REQ-COM-0105](gesamt.md#REQ-COM-0105)

<a id="REQ-COM-0103"></a>

#### REQ-COM-0103 · Heizanforderung ohne Kurzlüftungseinfluss

*Zielvertrag · COM · Planung und Fallback bei Fenstereinfluss*

[Quelle](../../../docs/anforderungen/fachbereiche/com.md) · SRC-0001 · S · [Kapitel 39](#kapitel-39) · [Nachweise](nachweismatrix.md#REQ-COM-0103)

Kurzlüftung ändert bedingt durch Fenster oder Temperaturabfall weder Abschaltung noch Absenkung noch kompensierende Beheizung. Reguläre Programmwechsel, bereits geplante Flanken und obere Schutzgrenzen bleiben wirksam.

**Abnahme** Ein Gegenlauf ohne Lüftung ergibt bei gleichem Programm gleiche lüftungsunabhängige Anforderung. Die reale Temperatur oder Bodenwärme begrenzt sie weiter nach oben.

Anwendungsfälle · [UC-0006](gesamt.md#UC-0006)

Entscheidungen · —

Abnahme · [AT-11](gesamt.md#AT-11) · [AT-28](gesamt.md#AT-28)

Ursprung · [VNT-02](gesamt.md#VNT-02)

<a id="REQ-COM-0104"></a>

#### REQ-COM-0104 · Schattenverlauf im Raumgraphen

*Zielvertrag · COM · Planung und Fallback bei Fenstereinfluss*

[Quelle](../../../docs/anforderungen/fachbereiche/com.md) · SRC-0001 · S · [Kapitel 39](#kapitel-39) · [Nachweise](nachweismatrix.md#REQ-COM-0104)

Der Planer zweigt beim Episodenstart einen Verlauf ohne den Lüftungseinfluss ab. Er berücksichtigt darin auch den zugeordneten Lüftungsanteil verbundener Räume. Unabhängige Anforderungen wirken weiter. Langlüftungsabsenkung betrifft nur Räume mit eigener bestätigter Fensterepisode.

**Abnahme** Im synthetischen Raumgraphen löst das abkühlende Nachbarzimmer keinen lüftungsbedingten Mehrbedarf aus. Ein zugleich unabhängig eintretender Zielanstieg eines anderen Raums bleibt wirksam.

Anwendungsfälle · [UC-0006](gesamt.md#UC-0006)

Entscheidungen · —

Abnahme · [AT-11](gesamt.md#AT-11) · [AT-28](gesamt.md#AT-28)

Ursprung · [VNT-02](gesamt.md#VNT-02)

<a id="REQ-COM-0105"></a>

#### REQ-COM-0105 · Kurzlüftungsbehandlung im lokalen Fallback

*Zielvertrag · COM · Planung und Fallback bei Fenstereinfluss*

[Quelle](../../../docs/anforderungen/fachbereiche/com.md) · SRC-0001 · S · [Kapitel 39](#kapitel-39) · [Nachweise](nachweismatrix.md#REQ-COM-0105)

Ohne brauchbaren Modellverlauf hält die Integration während der Schonfrist den zuletzt gültigen Heizbedarf der betroffenen und konfigurierten offen verbundenen Räume. Bei einem regulären Programmwechsel berechnet die lokale Hysterese mit der Temperatur vom Episodenstart den Bedarf neu. Reale Obergrenzen und Anlagenlimits bleiben wirksam. Rohmessungen bleiben erhalten und bestätigtes Schließen startet begrenzte Erholung.

**Abnahme** Während eines FALLBACK-Replays bleiben der Fensterabfall in den Rohdaten und der Episodenstart für die Hysterese sichtbar. Programmwechsel, oberes Limit und Schließen haben jeweils die definierte Wirkung.

Anwendungsfälle · [UC-0006](gesamt.md#UC-0006)

Entscheidungen · —

Abnahme · [AT-11](gesamt.md#AT-11) · [AT-28](gesamt.md#AT-28)

Ursprung · [VNT-02](gesamt.md#VNT-02)

<a id="VNT-03"></a>

#### VNT-03 · Entprellter Übergang bei Schließung

*Gruppe · COM · Schwellengrenze, Wiederöffnung und Neustart*

[Quelle](../../../docs/anforderungen/fachbereiche/com.md) · SRC-0001 · S · [Kapitel 39](#kapitel-39) · [Nachweise](nachweismatrix.md#VNT-03)

Die Verpflichtungen sind in REQ-COM-0106, REQ-COM-0107, REQ-COM-0108 einzeln beschrieben.

**Abnahme** Die Einzelabnahmen von REQ-COM-0106, REQ-COM-0107, REQ-COM-0108 sind erforderlich.

Anwendungsfälle · [UC-0006](gesamt.md#UC-0006)

Entscheidungen · —

Abnahme · [AT-28](gesamt.md#AT-28)

Teilregeln · [REQ-COM-0106](gesamt.md#REQ-COM-0106) · [REQ-COM-0107](gesamt.md#REQ-COM-0107) · [REQ-COM-0108](gesamt.md#REQ-COM-0108)

<a id="REQ-COM-0106"></a>

#### REQ-COM-0106 · Schließentprellung an der letzten Flanke

*Zielvertrag · COM · Schwellengrenze, Wiederöffnung und Neustart*

[Quelle](../../../docs/anforderungen/fachbereiche/com.md) · SRC-0001 · S · [Kapitel 39](#kapitel-39) · [Nachweise](nachweismatrix.md#REQ-COM-0106)

Schließentprellung beginnt an der letzten Schließflanke. Während einer noch unbestätigten Schließung pausiert der Wechsel zu Langlüftung. Schließflanke genau an der Schwelle mit späterer Bestätigung zählt als Kurzlüftung. Wiederöffnen während der Entprellung setzt die ursprüngliche Episode fort.

**Abnahme** Vier Replays prüfen letzte Schließflanke, noch offene Entprellung, bestätigte Schließflanke an der Schwelle und Wiederöffnung vor Bestätigung.

Anwendungsfälle · [UC-0006](gesamt.md#UC-0006)

Entscheidungen · —

Abnahme · [AT-28](gesamt.md#AT-28)

Ursprung · [VNT-03](gesamt.md#VNT-03)

<a id="REQ-COM-0107"></a>

#### REQ-COM-0107 · Neustart und unsichere Fensterhistorie

*Zielvertrag · COM · Schwellengrenze, Wiederöffnung und Neustart*

[Quelle](../../../docs/anforderungen/fachbereiche/com.md) · SRC-0001 · S · [Kapitel 39](#kapitel-39) · [Nachweise](nachweismatrix.md#REQ-COM-0107)

Zeitstempel und Timer überstehen Neustarts. Nicht rekonstruierbare Zeitpunkte oder unbekannte Zustände werden als Unsicherheit behandelt.

**Abnahme** Ein Neustart setzt bei belegtem Start die Episode fort. Fehlender Startzeitpunkt ergibt Unbekannt ohne neu erfundenen Zeitstempel.

Anwendungsfälle · [UC-0006](gesamt.md#UC-0006)

Entscheidungen · —

Abnahme · [AT-28](gesamt.md#AT-28)

Ursprung · [VNT-03](gesamt.md#VNT-03)

<a id="REQ-COM-0108"></a>

#### REQ-COM-0108 · Konfigurierbare Entprellzeiten

*Zielvertrag · COM · Schwellengrenze, Wiederöffnung und Neustart*

[Quelle](../../../docs/anforderungen/fachbereiche/com.md) · SRC-0001 · S · [Kapitel 39](#kapitel-39) · [Nachweise](nachweismatrix.md#REQ-COM-0108)

Die Standardwerte für Öffnungs- und Schließentprellung betragen 10 s bzw. 30 s und sind konfigurierbar.

**Abnahme** Flanken unterhalb der jeweiligen Zeit starten oder beenden keine bestätigte Episode. Eine Änderung der Werte verändert den Entprellzeitpunkt entsprechend.

Anwendungsfälle · [UC-0006](gesamt.md#UC-0006)

Entscheidungen · —

Abnahme · [AT-28](gesamt.md#AT-28)

Ursprung · [VNT-03](gesamt.md#VNT-03)

<a id="VNT-04"></a>

#### VNT-04 · Relative Absenkung bei Langlüftung

*Zielvertrag · COM · Nominalwert, Frostschutz und Modelllernen*

[Quelle](../../../docs/anforderungen/fachbereiche/com.md) · SRC-0001 · U · [Kapitel 39](#kapitel-39) · [Nachweise](nachweismatrix.md#VNT-04)

Bei Langlüftung gilt T_nom,eff = T_nom,aktuell − ventilation_setback_k, Standard 2 K, bei unveränderten Offsets. Konfigurierte Anlagen-/Frostgrenzen bleiben vorrangig. Es gibt keine automatische Vollabschaltung allein aufgrund dieser Regel. Lüftungsbedingt dürfen untere Komfortgrenzen unterschritten werden. Aufgestaute Heizanforderungen oder Integralfehler werden begrenzt. Das reale Modell lernt den Lüftungsverlust, ohne ihn zur dauerhaften Gebäudeundichtigkeit umzudeuten.

**Abnahme** Nach Überschreiten der Schwelle sinkt aktuelles Nominal standardmäßig um 2 K, Offsets bleiben gleich. Aus der Öffnung allein folgt keine Vollabschaltung. Frostgrenzen greifen und ein temperaturbedingter Unterlauf erzeugt keine unbegrenzte Stellschuld.

Anwendungsfälle · [UC-0006](gesamt.md#UC-0006)

Entscheidungen · —

Abnahme · [AT-06](gesamt.md#AT-06) · [AT-29](gesamt.md#AT-29)

<a id="VNT-05"></a>

#### VNT-05 · Begrenzte Erholung nach Lüftung

*Zielvertrag · COM · Bestätigtes Schließen und verbleibende Restwärme*

[Quelle](../../../docs/anforderungen/fachbereiche/com.md) · SRC-0001 · S · [Kapitel 39](#kapitel-39) · [Nachweise](nachweismatrix.md#VNT-05)

Nach dem Schließen entfällt nur die Lüftungsabsenkung. Der aktuell gültige Plan einschließlich bereits beendeter Party wird neu aufgelöst. Die Erholung nutzt verbliebene Boden-/Gebäudewärme und begrenzte Impulse. recovery_limit_s, Standard 7200 s, begrenzt die gesondert ausgewiesene Erholungsphase. Fortbestehende Unterschreitung danach ist ein offener Komfortmangel und kein unbegrenzter Lüftungsausschluss.

**Abnahme** Bei Schließen nach einer abgelaufenen Ausnahme gilt der aktuelle Regelplan. Impulse berücksichtigen gespeicherte Wärme. Eine nach 7200 s noch bestehende Unterschreitung erscheint als Komfortmangel.

Anwendungsfälle · [UC-0006](gesamt.md#UC-0006)

Entscheidungen · —

Abnahme · [AT-21](gesamt.md#AT-21) · [AT-29](gesamt.md#AT-29)

<a id="VNT-06"></a>

#### VNT-06 · Vollständige Lüftungsauswertung

*Zielvertrag · COM · Replay, Komfortbericht und gemeinsame Pumpe*

[Quelle](../../../docs/anforderungen/fachbereiche/com.md) · SRC-0001 · S · [Kapitel 39](#kapitel-39) · [Nachweise](nachweismatrix.md#VNT-06)

Rohmessungen und Lüftungsstürze bleiben erhalten. Auswertung trennt Lüftung, Erholung und regulären Komfort. Alle Zeiträume erscheinen im Bericht. Die Kurzlüftungsanforderung wird in einem Replay mit identischen sonstigen Eingaben gegen einen Verlauf ohne Lüftung verglichen. Eine gemeinsame Pumpe kann auf unabhängige Anforderungen anderer Räume reagieren. Die Regel verspricht keine unveränderliche globale Pumpenflanke.

**Abnahme** Bericht enthält gemessenen Verlauf, Lüftung, Erholung und regulären Komfort. Ein Gegenlauf isoliert kurzlüftungsbedingte Anforderung. Die Pumpe darf nachweislich auf unabhängigen Wärmebedarf anderer Räume reagieren.

Anwendungsfälle · [UC-0006](gesamt.md#UC-0006)

Entscheidungen · —

Abnahme · [AT-29](gesamt.md#AT-29)

### Datenvertrag und Historie


<a id="DAT-01"></a>

#### DAT-01 · Normierte Messereignisse

*Gruppe · DAT · Datenschnittstelle und Rohdatenspeicher*

[Quelle](../../../docs/anforderungen/fachbereiche/dat.md) · SRC-0001 · S · [Kapitel 4](#kapitel-4) · [Nachweise](nachweismatrix.md#DAT-01)

Die Verpflichtungen sind in REQ-DAT-0100, REQ-DAT-0101, REQ-DAT-0102 einzeln beschrieben.

**Abnahme** Die Einzelabnahmen von REQ-DAT-0100, REQ-DAT-0101, REQ-DAT-0102 sind erforderlich.

Anwendungsfälle · [UC-0003](gesamt.md#UC-0003) · [UC-0004](gesamt.md#UC-0004)

Entscheidungen · —

Abnahme · [AT-02](gesamt.md#AT-02)

Teilregeln · [REQ-DAT-0100](gesamt.md#REQ-DAT-0100) · [REQ-DAT-0101](gesamt.md#REQ-DAT-0101) · [REQ-DAT-0102](gesamt.md#REQ-DAT-0102)

<a id="REQ-DAT-0100"></a>

#### REQ-DAT-0100 · Normalisiertes Ereignisschema

*Zielvertrag · DAT · Datenschnittstelle und Rohdatenspeicher*

[Quelle](../../../docs/anforderungen/fachbereiche/dat.md) · SRC-0001 · S · [Kapitel 4](#kapitel-4) · [Nachweise](nachweismatrix.md#REQ-DAT-0100)

Jedes normalisierte Sample enthält event_id, binding_id, occurred_at_utc, received_at_utc, value, unit, quality, source und config_version. Qualität ist measured, derived, estimated, held, suspect, missing oder unavailable.

**Abnahme** Die Schema-Prüfung akzeptiert genau diese Qualitätscodes und fordert alle aufgeführten Felder.

Anwendungsfälle · [UC-0003](gesamt.md#UC-0003) · [UC-0004](gesamt.md#UC-0004)

Entscheidungen · —

Abnahme · [AT-02](gesamt.md#AT-02)

Ursprung · [DAT-01](gesamt.md#DAT-01)

<a id="REQ-DAT-0101"></a>

#### REQ-DAT-0101 · Unveränderte Rohmessung

*Zielvertrag · DAT · Datenschnittstelle und Rohdatenspeicher*

[Quelle](../../../docs/anforderungen/fachbereiche/dat.md) · SRC-0001 · S · [Kapitel 4](#kapitel-4) · [Nachweise](nachweismatrix.md#REQ-DAT-0101)

Die ursprüngliche Quellmessung wird unabhängig von der normalisierten Repräsentation erhalten.

**Abnahme** Eine Quellmessung mit anderer Einheit bleibt nach Konvertierung im Rohformat abrufbar.

Anwendungsfälle · [UC-0003](gesamt.md#UC-0003) · [UC-0004](gesamt.md#UC-0004)

Entscheidungen · —

Abnahme · [AT-02](gesamt.md#AT-02)

Ursprung · [DAT-01](gesamt.md#DAT-01)

<a id="REQ-DAT-0102"></a>

#### REQ-DAT-0102 · Einheiten und Messart je Messgröße

*Zielvertrag · DAT · Datenschnittstelle und Rohdatenspeicher*

[Quelle](../../../docs/anforderungen/fachbereiche/dat.md) · SRC-0001 · S · [Kapitel 4](#kapitel-4) · [Nachweise](nachweismatrix.md#REQ-DAT-0102)

Temperatur wird in °C mit Messort und Kalibrierung geführt. Fenster unterscheiden geschlossen, offen, gekippt und unbekannt, soweit die Hardware das erlaubt. Präsenz führt anwesend, abwesend und unbekannt. CO₂ in ppm führt Messart und Kalibrierung, indirektes eCO₂ bleibt als abgeleitet gekennzeichnet. VOC erhält Originalmessgröße, Gerätetyp und Einheit. PM2.5 und PM10 werden getrennt geführt, Konzentration in µg/m³ setzt entsprechende Messkanäle voraus. Relative Feuchte führt % rF mit zugehöriger Temperatur am selben Ort. Bei Außentemperatur sind Einflüsse etwa durch Sonne, Abluft und Montage als Störquellen abbildbar.

**Abnahme** Jedes Signal wird aus repräsentativen Fixtures importiert. Konvertierung und Diagnostik erhalten insbesondere eCO₂-Kennzeichnung, VOC-Index, Partikelgrößen und Zuordnung der Feuchtetemperatur.

Anwendungsfälle · [UC-0003](gesamt.md#UC-0003) · [UC-0004](gesamt.md#UC-0004)

Entscheidungen · —

Abnahme · [AT-02](gesamt.md#AT-02)

Ursprung · [DAT-01](gesamt.md#DAT-01)

<a id="DAT-02"></a>

#### DAT-02 · Unbekannte Werte und ruhende Kontakte

*Zielvertrag · DAT · Ereignisbasierte Sensoren*

[Quelle](../../../docs/anforderungen/fachbereiche/dat.md) · SRC-0001 · S · [Kapitel 4](#kapitel-4) · [Nachweise](nachweismatrix.md#DAT-02)

unknown, unavailable, leere Strings und fehlende Aufzeichnungen dürfen nicht als null, geschlossen oder abwesend interpretiert werden. Ereignisbasierte Kontakte behalten ihren letzten Zustand nur bei nachgewiesener Verfügbarkeit. Ein fehlendes Änderungsereignis allein bedeutet keinen Sensorausfall.

**Abnahme** Fehlender Eintrag, leere Zeichenkette, unknown und unavailable bleiben getrennt von Null, geschlossen und abwesend. Ein unverändert verfügbarer Kontakt bleibt gültig und ein unverfügbarer Kontakt wechselt in den unbekannten Zustand.

Anwendungsfälle · [UC-0003](gesamt.md#UC-0003) · [UC-0004](gesamt.md#UC-0004)

Entscheidungen · —

Abnahme · [AT-02](gesamt.md#AT-02)

<a id="DAT-03"></a>

#### DAT-03 · Frischebewertung und Ausfallzeit

*Zielvertrag · DAT · Kritische Temperatursignale*

[Quelle](../../../docs/anforderungen/fachbereiche/dat.md) · SRC-0001 · S · [Kapitel 4](#kapitel-4) · [Nachweise](nachweismatrix.md#DAT-03)

Frische wird anhand des Meldeverhaltens und einer expliziten Policy bewertet. Vorläufige Warnschwelle: Maximum aus dreifachem Medianintervall und fünf Minuten. Für kritische Temperatursignale MUSS zusätzlich eine anlagenspezifische maximale Ausfallzeit festgelegt sein. Ohne diese ist die Übernahme gesperrt.

**Abnahme** Für Medianintervalle von 30 s und 3 min liegen die vorläufigen Warnschwellen bei 5 beziehungsweise 9 min. Eine kritische Bindung ohne standortspezifische maximale Ausfallzeit blockiert Übernahme.

Anwendungsfälle · [UC-0003](gesamt.md#UC-0003)

Entscheidungen · —

Abnahme · [AT-02](gesamt.md#AT-02)

<a id="DAT-04"></a>

#### DAT-04 · Robuste Temperaturfusion

*Zielvertrag · DAT · Mehrere Sensoren einer Zone*

[Quelle](../../../docs/anforderungen/fachbereiche/dat.md) · SRC-0001 · S · [Kapitel 4](#kapitel-4) · [Nachweise](nachweismatrix.md#DAT-04)

Mehrere Temperatursensoren werden robust zusammengeführt, etwa mit medianbasierter Ausreißererkennung und dokumentierter Gewichtung. Ein dauerhafter Temperaturunterschied darf nicht ungeprüft wegkalibriert werden. Er kann räumlich real sein.

**Abnahme** Ein injizierter Einzelausreißer dominiert den Schätzwert nicht. Der Bericht weist Gewichte aus und markiert anhaltende Differenzen zur gesonderten Untersuchung.

Anwendungsfälle · [UC-0003](gesamt.md#UC-0003)

Entscheidungen · —

Abnahme · [AT-02](gesamt.md#AT-02)

<a id="HIS-01"></a>

#### HIS-01 · Automatische Historieninventur

*Zielvertrag · DAT · Lokale Home-Assistant-Einrichtung*

[Quelle](../../../docs/anforderungen/fachbereiche/dat.md) · SRC-0001 · U · [Kapitel 5](#kapitel-5) · [Nachweise](nachweismatrix.md#HIS-01)

Für die lokale Einrichtung werden die vorhandene Home-Assistant-Historie ausgelesen, relevante Entitäten inventarisiert und der daraus abgeleitete Datenvertrag dokumentiert. Die Einrichtung unterstützt eine automatische Inventur mit anschließendem Abgleich durch den Nutzer.

**Abnahme** Ein Testsystem mit nicht vorab gelisteten Entitäten liefert eine Inventur der relevanten Signale und den abgeleiteten Datenvertrag. Der Nutzer ordnet die aus der Inventur vorgeschlagenen Zuordnungen zu.

Anwendungsfälle · [UC-0003](gesamt.md#UC-0003) · [UC-0004](gesamt.md#UC-0004)

Entscheidungen · —

Abnahme · [AT-02](gesamt.md#AT-02)

<a id="HIS-02"></a>

#### HIS-02 · Fortsetzbarer Historienadapter

*Zielvertrag · DAT · Recorder-Historie und CSV*

[Quelle](../../../docs/anforderungen/fachbereiche/dat.md) · SRC-0001 · S · [Kapitel 5](#kapitel-5) · [Nachweise](nachweismatrix.md#HIS-02)

Der Import liest zunächst Entitäten- und Geräteinformationen sowie kleine Zeitfenster, danach die verfügbaren Detaildaten in fortsetzbaren Tagesblöcken. Primärer Zugang ist ein Adapter für die dokumentierten HA-Schnittstellen. CSV bleibt ein alternativer Importweg. Direkte Recorder-Schreibzugriffe sind verboten.

**Abnahme** Importprotokoll zeigt Metadaten und Stichprobe vor dem Tagesblockimport. Ein Tagesblock ist nach Abbruch fortsetzbar. Dieselbe Eingabe über CSV liefert dieselben normalisierten Werte. Die Recorder-Verbindung bleibt lesend.

Anwendungsfälle · [UC-0004](gesamt.md#UC-0004)

Entscheidungen · —

Abnahme · [AT-02](gesamt.md#AT-02)

<a id="HIS-03"></a>

#### HIS-03 · Datenabdeckung und Historienbefund

*Zielvertrag · DAT · Qualitätsbericht je Entität*

[Quelle](../../../docs/anforderungen/fachbereiche/dat.md) · SRC-0001 · S · [Kapitel 5](#kapitel-5) · [Nachweise](nachweismatrix.md#HIS-03)

Das Ergebnis MUSS Datenabdeckung, Lücken, Einheitenwechsel, Umbenennungen, Aktualisierungsintervalle, vermutete PWM-Perioden und verfügbare Aktorrückmeldungen pro Entität ausweisen. 365 Tage Aufbewahrung werden geprüft und nicht mit lückenloser Aufzeichnung gleichgesetzt.

**Abnahme** Eine 365-Tage-Aufbewahrung mit Lücken ergibt keinen Vollständigkeitsnachweis. Einheitenwechsel, Umbenennungen, Intervalle, vermutete PWM-Perioden und verfügbare Aktorrückmeldungen sind einzeln überprüfbar.

Anwendungsfälle · [UC-0003](gesamt.md#UC-0003) · [UC-0004](gesamt.md#UC-0004)

Entscheidungen · —

Abnahme · [AT-02](gesamt.md#AT-02)

<a id="HIS-04"></a>

#### HIS-04 · Wiederholbarer ereignistreuer Import

*Zielvertrag · DAT · Historienimport und Wiederanlauf*

[Quelle](../../../docs/anforderungen/fachbereiche/dat.md) · SRC-0001 · S · [Kapitel 5](#kapitel-5) · [Nachweise](nachweismatrix.md#HIS-04)

Importe sind idempotent und zeitlich sortierbar. Doppelte Datensätze werden anhand Quelle, Entität, Zeit und Inhalt erkannt. Bei gleichen Zeitstempeln bleiben Quellreihenfolge und Empfangszeit erhalten. Ein abgebrochener Import kann ohne Datenverlust fortgesetzt werden.

**Abnahme** Wiederholung nach Abbruch liefert denselben Datenbestand wie ein Einmallauf. Doppelte Quelle/Entität/Zeit/Inhalt werden entfernt, verschiedene Ereignisse mit gleichem Zeitstempel behalten Quellreihenfolge und Empfangszeit.

Anwendungsfälle · [UC-0004](gesamt.md#UC-0004)

Entscheidungen · —

Abnahme · [AT-02](gesamt.md#AT-02)

<a id="HIS-05"></a>

#### HIS-05 · Minutenintervalle und Schaltlaufzeiten

*Zielvertrag · DAT · Aufbereitung für Modellierung*

[Quelle](../../../docs/anforderungen/fachbereiche/dat.md) · SRC-0001 · S · [Kapitel 5](#kapitel-5) · [Nachweise](nachweismatrix.md#HIS-05)

Rohereignisse werden mit ihrer ursprünglichen Auflösung gespeichert. Für die Modellierung werden einminütige Arbeitsintervalle erzeugt: kontinuierliche Signale zeitgewichtet, Aktoren als exakte Laufzeitanteile aus Schaltflanken. Fehlende Flanken dürfen nicht aus einem DutyCycle erfunden werden.

**Abnahme** Ein minutengenau abgegrenztes Testsignal liefert den zeitgewichteten Analogwert und den aus Ereignisflanken errechneten Laufzeitanteil. Eine entfernte Flanke erzeugt einen Qualitätsmangel und Rohdaten behalten Originalauflösung.

Anwendungsfälle · [UC-0004](gesamt.md#UC-0004)

Entscheidungen · —

Abnahme · [AT-03](gesamt.md#AT-03)

<a id="HIS-06"></a>

#### HIS-06 · Vorzustand und Interpolationsgrenzen

*Zielvertrag · DAT · Trainings- und Prüfzeitfenster*

[Quelle](../../../docs/anforderungen/fachbereiche/dat.md) · SRC-0001 · S · [Kapitel 5](#kapitel-5) · [Nachweise](nachweismatrix.md#HIS-06)

Für Training und Auswertung MUSS der Zustand unmittelbar vor Beginn eines Zeitfensters mitgelesen werden. Lange Messlücken werden nicht interpoliert. Kurze Interpolation wird markiert und ist nur für analoge Messwerte erlaubt. Fenster- und Aktorzustände werden nie linear interpoliert.

**Abnahme** Die erste Minute verwendet den letzten belegten Vorzustand. Kurze analoge Lücken werden markiert, lange Analoglücken und alle Lücken in Aktor-/Fensterzuständen werden ohne lineare Interpolation erhalten.

Anwendungsfälle · [UC-0004](gesamt.md#UC-0004)

Entscheidungen · —

Abnahme · [AT-03](gesamt.md#AT-03) · [AT-17](gesamt.md#AT-17)

<a id="HIS-07"></a>

#### HIS-07 · Zeitgerechte Wetterdaten für Rücktests

*Zielvertrag · DAT · Prognosearchiv und Modellvalidierung*

[Quelle](../../../docs/anforderungen/fachbereiche/dat.md) · SRC-0001 · S · [Kapitel 5](#kapitel-5) · [Nachweise](nachweismatrix.md#HIS-07)

Vergangene Wetterbeobachtungen dürfen nicht als damals verfügbare Prognosen ausgegeben werden. Für spätere Tests werden Prognosen mit Ausgabezeit und Gültigkeitszeit archiviert. Fehlende historische Prognosen werden als Einschränkung des Rücktests ausgewiesen.

**Abnahme** Rücktests wählen Prognosen allein nach Ausgabe- und Gültigkeitszeit. Ohne Prognosearchiv nennt der Bericht die Einschränkung und behandelt historische Beobachtungen als Beobachtungen.

Anwendungsfälle · [UC-0004](gesamt.md#UC-0004)

Entscheidungen · —

Abnahme · [AT-03](gesamt.md#AT-03) · [AT-17](gesamt.md#AT-17)

<a id="HIS-08"></a>

#### HIS-08 · Datenlieferung und gebundene Voraussetzungen

*Zielvertrag · DAT · Einrichtung für Livebetrieb*

[Quelle](../../../docs/anforderungen/fachbereiche/dat.md) · SRC-0001 · S · [Kapitel 5](#kapitel-5) · [Nachweise](nachweismatrix.md#HIS-08)

Der Entwickler liefert einen Datenqualitätsbericht, eine maschinenlesbare Mappingdatei und ein anonymisierbares Beispieldataset. Livebetrieb beginnt erst, wenn mindestens die kritischen Raumtemperaturen, Aktoren und Anlagenbegrenzungen eindeutig gebunden sind.

**Abnahme** Qualitätsbericht, maschinenlesbares Mapping und anonymisierbare Beispieldaten liegen vor. Jeweils fehlende Temperatur, Aktorbindung oder Anlagenbegrenzung verhindern den davon abhängigen Livebetrieb.

Anwendungsfälle · [UC-0004](gesamt.md#UC-0004)

Entscheidungen · —

Abnahme · [AT-03](gesamt.md#AT-03)

### Thermisches und hydraulisches Modell


<a id="MOD-01"></a>

#### MOD-01 · Raum-, Boden- und Speicherzustände

*Zielvertrag · MOD · Thermische Zonen mit Flächenheizung*

[Quelle](../../../docs/anforderungen/fachbereiche/mod.md) · SRC-0001 · S · [Kapitel 13](#kapitel-13) · [Nachweise](nachweismatrix.md#MOD-01)

Jede gemessene Raumzone erhält einen Zustand für die Raumtemperatur und mindestens einen Zustand für die wirksame thermische Speichermasse. Bei Fußbodenheizung ist ein eigenständiger Boden-/Estrichzustand je unterscheidbarem beheizten Bodenbereich erforderlich.

**Abnahme** Jede gemessene Zone enthält Zustände für Raumtemperatur und wirksame Speichermasse. Zwei unterscheidbare beheizte Bodenbereiche haben getrennte latente Zustände. Diese werden nicht als Oberflächenmessung exportiert.

Anwendungsfälle · [UC-0010](gesamt.md#UC-0010)

Entscheidungen · —

Abnahme · [AT-13](gesamt.md#AT-13)

<a id="MOD-02"></a>

#### MOD-02 · Bauliche und luftgetragene Kopplung

*Zielvertrag · MOD · Thermischer Raumgraph*

[Quelle](../../../docs/anforderungen/fachbereiche/mod.md) · SRC-0001 · S · [Kapitel 13](#kapitel-13) · [Nachweise](nachweismatrix.md#MOD-02)

Die Raummatrix trennt bauliche Wärmeleitung, Tür-/Durchgangsverbindungen und gerichteten Luftaustausch. Wärmeleitwerte sind symmetrisch und nicht negativ. Türen ohne Sensor verwenden ihre übliche Stellung beziehungsweise eine unsichere Öffnungswahrscheinlichkeit. Querlüftung wird über zusammenhängende Luftwege bewertet (Kapitel 40).

**Abnahme** Ein Modell mit Wand, Tür und offenem Durchgang enthält getrennte Kopplungsarten. Passive Leitwerte sind nicht negativ und symmetrisch. Ein Querlüftungsszenario umfasst nur einen zusammenhängenden Luftweg mit den ausgewiesenen Zustandsunsicherheiten.

Anwendungsfälle · [UC-0010](gesamt.md#UC-0010)

Entscheidungen · —

Abnahme · [AT-13](gesamt.md#AT-13) · [AT-30](gesamt.md#AT-30)

<a id="MOD-03"></a>

#### MOD-03 · Getrennte thermische Randbedingungen

*Zielvertrag · MOD · Außenluft und angrenzende Bereiche*

[Quelle](../../../docs/anforderungen/fachbereiche/mod.md) · SRC-0001 · S · [Kapitel 13](#kapitel-13) · [Nachweise](nachweismatrix.md#MOD-03)

Nachbarwohnungen, Erdreich, unbeheizte Bereiche und Außenluft werden als unterschiedliche Randbedingungen abbildbar gemacht. Unbekannte Nachbartemperaturen werden als begrenzte Störung oder unsichere Randtemperatur geführt. Gleicher Grundriss bedeutet nicht gleiche Nachbartemperatur.

**Abnahme** Vier synthetische Randbedingungen für Außenluft, Erdreich, unbeheizten und beheizten Nachbarbereich wirken getrennt. Unbekannte Nachbartemperatur erscheint als unsichere Randgröße oder begrenzte Störung.

Anwendungsfälle · [UC-0010](gesamt.md#UC-0010)

Entscheidungen · —

Abnahme · [AT-13](gesamt.md#AT-13)

<a id="MOD-04"></a>

#### MOD-04 · Gemeinsamer Zustand gekoppelter Kreise

*Zielvertrag · MOD · Modellordnung bei begrenzten Daten*

[Quelle](../../../docs/anforderungen/fachbereiche/mod.md) · SRC-0001 · S · [Kapitel 13](#kapitel-13) · [Nachweise](nachweismatrix.md#MOD-04)

Für mehrere gemeinsam erwärmte Kreise in einem Raum darf ein gemeinsamer Bodenzustand verwendet werden, wenn deren Wirkungen nicht getrennt identifizierbar sind. Separate Zustände je Rohrmeter sind nicht gefordert. Das Modell soll nur so fein sein, wie Messdaten und unabhängige Anregung erlauben.

**Abnahme** Dauerhaft gekoppelten Kreisen wird ohne einzeln nachgewiesene Wirkung ein gemeinsamer Bodenzustand zugeordnet. Zusätzliche unabhängige Anregung kann eine feinere Modellstruktur rechtfertigen.

Anwendungsfälle · [UC-0010](gesamt.md#UC-0010)

Entscheidungen · —

Abnahme · [AT-13](gesamt.md#AT-13)

<a id="MOD-05"></a>

#### MOD-05 · Solare Wärmegewinne

*Zielvertrag · MOD · Fenster, Verschattung und Strahlung*

[Quelle](../../../docs/anforderungen/fachbereiche/mod.md) · SRC-0001 · S · [Kapitel 13](#kapitel-13) · [Nachweise](nachweismatrix.md#MOD-05)

Solare Gewinne verwenden optional Fensterorientierung, Glasfläche, Verschattung und verfügbare Strahlungsprognosen. Fehlen diese, bleibt eine konservative Tageszeit-/Wetterkomponente mit größerer Unsicherheit. Unbekannte Gebäudeinformationen werden nicht als gemessen angezeigt.

**Abnahme** Mit vorhandenen Fenstereigenschaften und Strahlungsprognose nutzt das Modell deren Einfluss. Ohne sie liefert es eine gekennzeichnete konservative Komponente mit größerer Unsicherheit.

Anwendungsfälle · [UC-0010](gesamt.md#UC-0010)

Entscheidungen · —

Abnahme · [AT-13](gesamt.md#AT-13)

<a id="PHY-01"></a>

#### PHY-01 · Passive Wärmebilanz

*Zielvertrag · MOD · Raum-, Boden- und Massenknoten*

[Quelle](../../../docs/anforderungen/fachbereiche/mod.md) · SRC-0001 · S · [Kapitel 14](#kapitel-14) · [Nachweise](nachweismatrix.md#PHY-01)

Alle Kapazitäten müssen positiv und alle passiven Kopplungsleitwerte nicht negativ sein. Innere Kopplungen erscheinen mit entgegengesetztem Vorzeichen in den beteiligten Bilanzen. Die Diskretisierung muss die Stabilität des passiven Systems erhalten. Unkontrolliertes explizites Euler mit zu großem Zeitschritt ist unzulässig.

Für den thermischen Modellkern gelten die folgenden Referenzbilanzen. Raumtemperatur $T_i$, effektive Bodentemperatur $T_{f,s}$, zusätzliche Masse $T_{m,i}$, Außentemperatur $T_o$ und Randtemperatur unter dem Boden $T_{b,s}$ haben die Einheit °C. $C$ ist in J/K, $G$ in W/K, $Q$ in W und Zeit in s angegeben.

$$
C_i\dot T_i=\sum_s G_{si}(T_{f,s}-T_i)+G_{mi}(T_{m,i}-T_i)+G_{oi}(T_o-T_i)+\sum_r G_{ir}(T_r-T_i)+Q_{g,i}
$$

$$
C_{f,s}\dot T_{f,s}=\sum_j Q_{j,s}-\sum_i G_{si}(T_{f,s}-T_i)-G_{sb}(T_{f,s}-T_{b,s})
$$

$$
C_{m,i}\dot T_{m,i}=G_{mi}(T_i-T_{m,i})+G_{mo}(T_o-T_{m,i})+Q_{m,i}
$$

Wenn ein Bodenabschnitt mehrere Raumknoten thermisch beeinflusst, summiert seine Bilanz die Kopplungen zu diesen Knoten. Ein innerer Austausch erscheint in den beteiligten Bilanzen betragsgleich mit entgegengesetztem Vorzeichen. $Q_{g,i}$ umfasst interne und solare Gewinne sowie einen gegebenenfalls gesondert bilanzierten Lüftungsanteil. Direkter Gewinn $Q_{m,i}$ darf keine bereits dem Raum zugeordneten Energieanteile wiederholen. Unbekannte Randtemperaturen werden begrenzt oder mit Unsicherheit vorgegeben. Ein optionaler Heizkörper verwendet eine schnellere Emitterbilanz mit eigenen Parametern und Grenzen.

**Abnahme** Im abgeschlossenen Netz ohne äußere Quellen bleibt die Gesamtenergie innerhalb der numerischen Prüftoleranz erhalten. Ungültige Kapazität oder Leitwert wird abgewiesen. Alle passiven Temperaturen bleiben bei zulässiger Diskretisierung zwischen den Anfangsextremen.

Anwendungsfälle · [UC-0010](gesamt.md#UC-0010)

Entscheidungen · —

Abnahme · [AT-13](gesamt.md#AT-13)

<a id="PHY-02"></a>

#### PHY-02 · Stabile ereignisgetriebene Integration

*Zielvertrag · MOD · Numerische Simulation*

[Quelle](../../../docs/anforderungen/fachbereiche/mod.md) · SRC-0001 · S · [Kapitel 14](#kapitel-14) · [Nachweise](nachweismatrix.md#PHY-02)

Für den linearen Teil wird eine Matrixexponential-Diskretisierung oder ein nachgewiesen stabiler Integrator verwendet. Ereignisse wie Fensteröffnung und Pumpenflanke teilen Integrationsintervalle. Interner Integrationsschritt höchstens 60 Sekunden, bei schneller Aktordynamik kleiner.

**Abnahme** Simulation mit Fenster- oder Pumpenflanke in der Mitte eines Minutenintervalls teilt dort den Schritt. Schritte dauern höchstens 60 s oder bei entsprechend schneller Aktordynamik kürzer. Der Integrator besteht einen analytischen Abklingtest.

Anwendungsfälle · [UC-0010](gesamt.md#UC-0010)

Entscheidungen · —

Abnahme · [AT-13](gesamt.md#AT-13)

<a id="PHY-03"></a>

#### PHY-03 · Zustands- und Beobachtungsmodell

*Zielvertrag · MOD · Modellkern und Unsicherheiten*

[Quelle](../../../docs/anforderungen/fachbereiche/mod.md) · SRC-0001 · S · [Kapitel 14](#kapitel-14) · [Nachweise](nachweismatrix.md#PHY-03)

Das Zustandsmodell wird in der Form x(k+1)=f(x(k),u(k),d(k),θ)+w(k) und y(k)=h(x(k),θ)+v(k) implementiert. Schnittstellen trennen Zustand x, Stellgrößen u, beobachtete Störungen d und Parameter θ. Prozess- und Messunsicherheit werden getrennt geführt.

**Abnahme** Die Modellschnittstelle akzeptiert getrennt x, u, d und θ. Ein Test variiert Prozessrauschen und Messrauschen separat und prüft ihre getrennte Wirkung auf Übergang und Beobachtung.

Anwendungsfälle · [UC-0010](gesamt.md#UC-0010)

Entscheidungen · —

Abnahme · [AT-13](gesamt.md#AT-13)

<a id="PHY-04"></a>

#### PHY-04 · Unbekannter absoluter Energiemaßstab

*Zielvertrag · MOD · Thermik ohne Energieanker*

[Quelle](../../../docs/anforderungen/fachbereiche/mod.md) · SRC-0001 · S · [Kapitel 14](#kapitel-14) · [Nachweise](nachweismatrix.md#PHY-04)

Ein unbekannter absoluter Leistungsmaßstab wird als solcher behandelt. Ohne Energieanker werden vorrangig beobachtbare Zeitkonstanten und Stellwirkung gelernt. Beliebig skalierte C- und G-Werte dürfen nicht als eindeutig identifizierte Baustoffeigenschaften ausgegeben werden.

**Abnahme** Zwei skalengleiche Fits ohne Energieanker liefern äquivalente Zeitkonstanten und Stellwirkung. C- und G-Werte ohne Energieanker bleiben hinsichtlich des absoluten Maßstabs als unbestimmt gekennzeichnet.

Anwendungsfälle · [UC-0010](gesamt.md#UC-0010)

Entscheidungen · —

Abnahme · [AT-13](gesamt.md#AT-13) · [AT-15](gesamt.md#AT-15)

<a id="WAT-01"></a>

#### WAT-01 · Mechanische Ventilöffnung

*Zielvertrag · MOD · Ventildynamik mit Totzeiten*

[Quelle](../../../docs/anforderungen/fachbereiche/mod.md) · SRC-0001 · S · [Kapitel 15](#kapitel-15) · [Nachweise](nachweismatrix.md#WAT-01)

Die mechanische Ventilöffnung a wird aus binärem Befehl, asymmetrischer Verzögerung, Öffnungs-/Schließdynamik und letzter bekannter Stellung geschätzt. Elektrische Einschaltzeit ist kein linearer Durchflussmesser. Temperaturreaktionen können die Schätzung korrigieren, jedoch nur bei ausreichender Identifizierbarkeit.

**Abnahme** Nach binärer Änderung wird der zuletzt bekannte mechanische Zustand bis zur jeweiligen Totzeit fortgeschrieben. Öffnen und Schließen haben getrennte Verläufe. Elektrische Einschaltdauer erscheint nicht als Durchflussmessung.

Anwendungsfälle · [UC-0010](gesamt.md#UC-0010)

Entscheidungen · —

Abnahme · [AT-14](gesamt.md#AT-14) · [AT-36](gesamt.md#AT-36)

<a id="WAT-02"></a>

#### WAT-02 · Wärmeübergang mit und ohne Durchflussmessung

*Zielvertrag · MOD · Wasserseitige Kreisbilanz*

[Quelle](../../../docs/anforderungen/fachbereiche/mod.md) · SRC-0001 · S · [Kapitel 15](#kapitel-15) · [Nachweise](nachweismatrix.md#WAT-02)

Ohne Durchflussmessung wird ein effektives Wärmeübergangsmodell mit Stellzustand und gemessenem Vorlauf verwendet. Seine Amplitude ist ein geschätzter Parameter. Gemeinsame Pumpenwirkung und die Menge geöffneter Kreise sind Eingänge. Eine konstante unabhängige Kreisleistung ist nicht vorauszusetzen.

Bei qualifizierten Vor-/Rücklauftemperaturen und Volumenstrom auf derselben hydraulischen Messgrenze gilt $Q_j=\rho c_p\dot V_j(T_{s,j}-T_{r,j})$. Dabei ist $\rho$ in kg/m³, $c_p$ in J/(kg·K), $\dot V_j$ in m³/s und $Q_j$ in W angegeben. Ohne Durchflussmessung gilt als Referenz $\widehat Q_j=K_j(a_j,p,\mathbf{a})(T_{s,j}-\overline T_{f,j})$, mit nicht negativem effektivem Leitwert $K_j$, Kreisöffnung $a_j$, Pumpenzustand $p$ und Öffnungsvektor $\mathbf{a}$. Ohne Energieanker kann stattdessen die temperaturwirksame Rate $Q/C$ gelernt werden.

**Abnahme** Mit qualifiziertem Durchfluss und Vor-/Rücklauf an derselben Grenze stimmt die Leistung mit der analytischen Bilanz überein. Ohne Messung ändert sich geschätzte Leistung mit Ventilzustand, Pumpenwirkung und Kreisgruppe.

Anwendungsfälle · [UC-0010](gesamt.md#UC-0010)

Entscheidungen · —

Abnahme · [AT-14](gesamt.md#AT-14) · [AT-22](gesamt.md#AT-22)

<a id="WAT-03"></a>

#### WAT-03 · Verteilung der Kreiswärme

*Zielvertrag · MOD · Rohrverlauf und thermische Bodenabschnitte*

[Quelle](../../../docs/anforderungen/fachbereiche/mod.md) · SRC-0001 · S · [Kapitel 15](#kapitel-15) · [Nachweise](nachweismatrix.md#WAT-03)

Kreiswärme wird über nicht negative Anteile auf durchlaufene Bodenabschnitte verteilt. Die Summe einschließlich expliziter sonstiger Verluste beträgt eins. Rohrlängenanteile sind nur ein Startprior. Sie beweisen keine proportionale Wärmeverteilung. Eine unbekannte Route bleibt als unsichere Aggregation erhalten.

**Abnahme** Bodenanteile und explizite Verluste sind nicht negativ und summieren sich auf eins. Unbekannte Route erzeugt eine unsichere Aggregation. Gemessene Wärmeverteilung darf vom Längenprior abweichen.

Anwendungsfälle · [UC-0010](gesamt.md#UC-0010)

Entscheidungen · —

Abnahme · [AT-14](gesamt.md#AT-14)

<a id="WAT-04"></a>

#### WAT-04 · Rücklauf bei Pumpenstillstand

*Zielvertrag · MOD · Rohrsensor und hydraulische Regime*

[Quelle](../../../docs/anforderungen/fachbereiche/mod.md) · SRC-0001 · S · [Kapitel 15](#kapitel-15) · [Nachweise](nachweismatrix.md#WAT-04)

Rücklauftemperaturen werden als zusätzliche Beobachtung der hydraulischen und thermischen Dynamik verwendet. Bei Pumpenstillstand gilt ein eigenes Abkühl-/Sensorregime. Ein warmer Rücklauf bei Stillstand darf keine laufende Wärmeleistung erzeugen. Natürliche Zirkulation ist nur bei Nachweis ein eigener Modellpfad.

**Abnahme** Bei warmem Rücklauffühler und stehender Pumpe läuft das Abkühl-/Sensorregime. Nur ein separat nachgewiesener Zirkulationspfad kann dann flussgetragene Wärmeleistung liefern.

Anwendungsfälle · [UC-0010](gesamt.md#UC-0010)

Entscheidungen · —

Abnahme · [AT-14](gesamt.md#AT-14)

<a id="WAT-05"></a>

#### WAT-05 · Beobachtungsmodell für Anlegefühler

*Zielvertrag · MOD · Rohrtemperaturmessung*

[Quelle](../../../docs/anforderungen/fachbereiche/mod.md) · SRC-0001 · S · [Kapitel 15](#kapitel-15) · [Nachweise](nachweismatrix.md#WAT-05)

Für Anlegefühler MUSS der Beobachtungsoperator Offset, Verzögerung und Einfluss der Umgebung berücksichtigen können. Korrekturparameter werden anhand Referenzmessung oder eingegrenzter Versuche bestimmt. Nicht alle Sensoroffsets und Wärmeparameter gleichzeitig frei anpassen.

**Abnahme** Ein Referenzversuch speist bekannten Offset, Verzögerung und Umgebungseinfluss ein. Die identifizierbaren Korrekturparameter werden reproduziert, die übrigen Wärme- oder Offsetparameter bleiben gebunden.

Anwendungsfälle · [UC-0010](gesamt.md#UC-0010)

Entscheidungen · —

Abnahme · [AT-14](gesamt.md#AT-14) · [AT-15](gesamt.md#AT-15)

<a id="WAT-06"></a>

#### WAT-06 · Manueller Sollwert und Vorlaufmessung

*Zielvertrag · MOD · Vorlaufänderung und Modellbetrieb*

[Quelle](../../../docs/anforderungen/fachbereiche/mod.md) · SRC-0001 · S · [Kapitel 15](#kapitel-15) · [Nachweise](nachweismatrix.md#WAT-06)

Manueller Vorlauf-Sollwert und gemessener Vorlauf sind getrennte Felder. Eine Änderung des manuellen Sollwerts löst Neuplanung und eine Unsicherheitsphase aus. Unangekündigte gemessene Änderungen werden erkannt. Fehlende Messung ersetzt der Sollwert nur als ausdrücklich gekennzeichnete Schätzung.

**Abnahme** Eine manuelle Änderung löst Neuplanung und breitere Unsicherheit aus. Ein unerwarteter Messsprung wird erkannt. Bei entferntem Sensor wird ersatzweise der Sollwert ausschließlich als Schätzung verarbeitet.

Anwendungsfälle · [UC-0010](gesamt.md#UC-0010) · [UC-0013](gesamt.md#UC-0013)

Entscheidungen · —

Abnahme · [AT-14](gesamt.md#AT-14)

<a id="IDN-01"></a>

#### IDN-01 · Identifizierbarkeit von Parametergruppen

*Zielvertrag · MOD · Kalibrierung physikalischer Modelle*

[Quelle](../../../docs/anforderungen/fachbereiche/mod.md) · SRC-0001 · S · [Kapitel 16](#kapitel-16) · [Nachweise](nachweismatrix.md#IDN-01)

Das System MUSS je Parametergruppe identifizierbar, schwach identifizierbar oder nicht identifizierbar ausweisen. Bewertet werden Sensitivität, Parameterkorrelation, Anregung der Aktoren und Unsicherheit. Ein kleiner Trainingsfehler allein erlaubt keine Freigabe einzelner physikalischer Parameter.

**Abnahme** Ein Fit mit stark korrelierten und wenig angeregten Größen erhält trotz kleinem Trainingsfehler eine eingeschränkte Klassifikation. Der Bericht weist Sensitivität, Korrelation, Anregung und Unsicherheit pro Gruppe aus.

Anwendungsfälle · [UC-0010](gesamt.md#UC-0010)

Entscheidungen · —

Abnahme · [AT-15](gesamt.md#AT-15) · [AT-18](gesamt.md#AT-18)

<a id="IDN-02"></a>

#### IDN-02 · Begründete Modellverfeinerung

*Zielvertrag · MOD · Auswahl der Modellordnung*

[Quelle](../../../docs/anforderungen/fachbereiche/mod.md) · SRC-0001 · S · [Kapitel 16](#kapitel-16) · [Nachweise](nachweismatrix.md#IDN-02)

Die Modellhierarchie startet mit wenigen Raum-/Bodenzuständen und wenigen Kopplungen. Neue Massezustände, getrennte Kreise, variable Durchflussparameter und Fenster-Luftwechselkoeffizienten werden nur aufgenommen, wenn Prüfmetriken und physikalische Plausibilität den Mehrwert belegen.

**Abnahme** Ein zusätzlicher Zustand wird erst bei belegter Verbesserung in getrennten Prüfdaten und bestandener physikalischer Plausibilität übernommen.

Anwendungsfälle · [UC-0010](gesamt.md#UC-0010)

Entscheidungen · —

Abnahme · [AT-13](gesamt.md#AT-13) · [AT-15](gesamt.md#AT-15)

<a id="IDN-03"></a>

#### IDN-03 · Nachvollziehbare und fixierbare Prioren

*Zielvertrag · MOD · Parameterkalibrierung*

[Quelle](../../../docs/anforderungen/fachbereiche/mod.md) · SRC-0001 · S · [Kapitel 16](#kapitel-16) · [Nachweise](nachweismatrix.md#IDN-03)

Parameterprioren stammen aus Nutzereingaben, Bauteilklassen oder konservativen Wertebereichen. Herkunft bleibt nachvollziehbar. Eigene Messungen haben Vorrang vor generischen Prioren. Ein Parameter kann vom Nutzer fixiert werden und wird dann nicht automatisch verändert.

**Abnahme** Profile zeigen Ursprung von Eingabe, Bauteilprior oder Wertebereich. Eigene belastbare Messungen verdrängen allgemeine Prioren. Ein fixierter Wert bleibt nach Training unverändert.

Anwendungsfälle · [UC-0010](gesamt.md#UC-0010)

Entscheidungen · —

Abnahme · [AT-15](gesamt.md#AT-15) · [AT-33](gesamt.md#AT-33)

<a id="IDN-04"></a>

#### IDN-04 · Unterscheidung von Mess- und Strukturänderungen

*Zielvertrag · MOD · Modellabweichungen im Betrieb*

[Quelle](../../../docs/anforderungen/fachbereiche/mod.md) · SRC-0001 · S · [Kapitel 16](#kapitel-16) · [Nachweise](nachweismatrix.md#IDN-04)

Das Modell muss Sensorfehler und reale Gebäudeveränderung unterscheiden helfen: gleichzeitige Sprünge, einzelne abweichende Sensoren, Vorlaufänderungen und geänderte Raumkopplung werden separat diagnostiziert. Bei Mehrdeutigkeit wird Unsicherheit erhöht statt eine eindeutige Ursache behauptet.

**Abnahme** Isolierte und gleichzeitige Sensorsprünge, geänderter Vorlauf und Raumkopplung ergeben getrennt nachvollziehbare Diagnosen. Bei mehrdeutigem Verlauf vergrößert sich die ausgewiesene Unsicherheit.

Anwendungsfälle · [UC-0010](gesamt.md#UC-0010)

Entscheidungen · —

Abnahme · [AT-15](gesamt.md#AT-15)

<a id="IDN-05"></a>

#### IDN-05 · Ausgewiesener Gültigkeitsbereich

*Zielvertrag · MOD · Prognose und konservative Planung*

[Quelle](../../../docs/anforderungen/fachbereiche/mod.md) · SRC-0001 · S · [Kapitel 16](#kapitel-16) · [Nachweise](nachweismatrix.md#IDN-05)

Es gibt keine Zusage eines global optimalen Heizplans oder perfekter Gebäudeanpassung. Das Produkt liefert eine nachgewiesen brauchbare Prognose im geprüften Betriebsbereich, einen zulässigen Plan und einen sichtbaren Gütestatus. Außerhalb des erlernten Bereichs wird konservativer geplant.

**Abnahme** Der Prüfbericht nennt Güte und erlernten Betriebsbereich. Ein Test außerhalb dieses Bereichs zeigt höhere Unsicherheit und konservativere zulässige Stellvorschläge.

Anwendungsfälle · [UC-0010](gesamt.md#UC-0010)

Entscheidungen · —

Abnahme · [AT-15](gesamt.md#AT-15)

<a id="MAT-01"></a>

#### MAT-01 · Raumgraph mit bekannten und unbekannten Beziehungen

*Zielvertrag · MOD · Konfiguration und tabellarische Bearbeitung*

[Quelle](../../../docs/anforderungen/fachbereiche/mod.md) · SRC-0001 · U · [Kapitel 40](#kapitel-40) · [Nachweise](nachweismatrix.md#MAT-01)

Die Konfiguration enthält Raumknoten und eine dünn besetzte Kantenliste: room_a, room_b, link_type (Wand/Tür/offen), thermal_conductance_w_k, Türsensor oder Stellungsvorwissen, Luftaustauschmodell, Quelle und Unsicherheit. adjacency besitzt die Zustände verbunden, nicht verbunden und unbekannt. Unbekannt bedeutet nicht thermisch isoliert. Eine Tabellenansicht erlaubt Bearbeitung sowie Export/Import.

**Abnahme** Kanten enthalten die genannten Felder und die drei adjacency-Zustände bleiben bei Import/Export unterscheidbar. Eine unbekannte Kante wird nicht als thermische Isolation eingesetzt.

Anwendungsfälle · [UC-0010](gesamt.md#UC-0010)

Entscheidungen · —

Abnahme · [AT-01](gesamt.md#AT-01) · [AT-24](gesamt.md#AT-24) · [AT-30](gesamt.md#AT-30)

<a id="MAT-02"></a>

#### MAT-02 · Wärmeleitung und Luftmassenbilanz

*Zielvertrag · MOD · Raummatrix und Außenknoten*

[Quelle](../../../docs/anforderungen/fachbereiche/mod.md) · SRC-0001 · S · [Kapitel 40](#kapitel-40) · [Nachweise](nachweismatrix.md#MAT-02)

Wärmeleitung zwischen zwei Räumen verwendet G_ij = G_ji ≥ 0 und Q_ij = G_ij·(T_j−T_i). Jeder Austausch erscheint in der Gegenbilanz mit umgekehrtem Vorzeichen. Luftaustausch wird getrennt als gerichteter, nicht negativer Massenstrom geführt. Für jeden Raum ist die Luftmassenbilanz einschließlich Außenknoten geschlossen. Türkonvektion darf nicht zugleich vollständig als Leitwert und als Luftstrom gezählt werden.

**Abnahme** Ein asymmetrischer oder negativer Leitwert wird beanstandet. Interne Wärmeanteile sind paarweise entgegengesetzt. Gerichtete Massenströme sind nicht negativ und je Raum bilanziert. Türkonvektion zählt nicht doppelt.

Anwendungsfälle · [UC-0010](gesamt.md#UC-0010)

Entscheidungen · —

Abnahme · [AT-30](gesamt.md#AT-30)

<a id="MAT-03"></a>

#### MAT-03 · Wärme- und CO₂-Transport

*Zielvertrag · MOD · Luftknoten mit geschlossener Bilanz*

[Quelle](../../../docs/anforderungen/fachbereiche/mod.md) · SRC-0001 · S · [Kapitel 40](#kapitel-40) · [Nachweise](nachweismatrix.md#MAT-03)

Bei geschlossener Massenbilanz gilt Q_air,i = c_p·Σ_j m_dot_ji·(T_j−T_i), einschließlich Außenluft. M_dot in kg/s, c_p in J/(kg·K). Luftqualitätsbilanzen verwenden dieselben Flüsse. Für CO₂: dC_i/dt = Σ_j(q_ji/V_i)·(C_j−C_i) + S_i/V_i, mit C als Volumenanteil, q in m³/s und S als CO₂-Volumenquelle in m³/s. Anzeige in ppm = 10⁶·C. Quellannahmen und Dichteumrechnung werden dokumentiert.

**Abnahme** Temperatur und CO₂ eines analytischen Mischfalls stimmen mit dem diskreten Modell innerhalb festgelegter numerischer Toleranz überein. Umrechnung von Volumenanteil in ppm und Annahmen zu Quellen und Dichten sind reproduzierbar.

Anwendungsfälle · [UC-0010](gesamt.md#UC-0010)

Entscheidungen · —

Abnahme · [AT-30](gesamt.md#AT-30)

<a id="MAT-04"></a>

#### MAT-04 · Volumen und Gültigkeit der Luftwechselrechnung

*Zielvertrag · MOD · Raumgeometrie*

[Quelle](../../../docs/anforderungen/fachbereiche/mod.md) · SRC-0001 · S · [Kapitel 40](#kapitel-40) · [Nachweise](nachweismatrix.md#MAT-04)

Raumvolumen wird gemessen oder aus Fläche×Höhe abgeleitet. Ist nur Fläche bekannt, gilt height_m = 2,5 m als sichtbarer Ersatzwert mit breiter Unsicherheit. Ohne belastbare Fläche/Volumen sind quantitative Luftwechsel- und CO₂-Massenbilanzen deaktiviert. Empirische Temperaturmodelle und Hinweise bleiben möglich. Kleine Messunsicherheit ist bei angenommenen Volumina unzulässig.

**Abnahme** Fläche mal gemessener Höhe ergibt Volumen. Nur Fläche ergibt gekennzeichnete 2,5 m mit breitem Unsicherheitsband. Ohne belastbare Fläche oder Volumendaten deaktiviert die Anwendung quantitative Luftbilanzen.

Anwendungsfälle · [UC-0006](gesamt.md#UC-0006) · [UC-0010](gesamt.md#UC-0010)

Entscheidungen · —

Abnahme · [AT-31](gesamt.md#AT-31)

<a id="MAT-05"></a>

#### MAT-05 · Türstellung und optionale Luftzone

*Zielvertrag · MOD · Offene Verbindungen und Teilraumgrenzen*

[Quelle](../../../docs/anforderungen/fachbereiche/mod.md) · SRC-0001 · S · [Kapitel 40](#kapitel-40) · [Nachweise](nachweismatrix.md#MAT-05)

Permanente Durchgänge, gemessene Türstellungen und Türen ohne Stellungsmessung werden getrennt geführt. Ohne Türsensor wird eine konfigurierbare unsichere Zustandswahrscheinlichkeit verwendet. Offene Räume dürfen optional als gemeinsame Luftzone gerechnet werden. Teilraumsensoren, obere Komfortgrenzen und physische Heizkreise bleiben einzeln erhalten.

**Abnahme** Ein permanenter Durchgang, eine sensorgemessene Tür und eine unsichere Tür ohne Sensor sind unterscheidbar. Zusammengefasste Luftzone behält Teilraumsensoren, Heizkreise und obere Grenzen getrennt.

Anwendungsfälle · [UC-0010](gesamt.md#UC-0010)

Entscheidungen · —

Abnahme · [AT-01](gesamt.md#AT-01) · [AT-28](gesamt.md#AT-28) · [AT-31](gesamt.md#AT-31)

<a id="MAT-06"></a>

#### MAT-06 · Voraussetzungen für Querlüftung

*Zielvertrag · MOD · Außenöffnungen und innere Luftwege*

[Quelle](../../../docs/anforderungen/fachbereiche/mod.md) · SRC-0001 · S · [Kapitel 40](#kapitel-40) · [Nachweise](nachweismatrix.md#MAT-06)

Querlüftung benötigt offene Außenwege und eine verbindende innere Luftstrecke. Zwei offene Fenster beweisen ohne Druck-/Windinformation keinen bestimmten Volumenstrom. Mit ausreichenden Daten wird ein massenerhaltendes Luftnetz gerechnet, sonst ein gelerntes gemeinsames Verlustereignis mit Unsicherheit. Korrelierte Temperaturstürze allein belegen keine Türverbindung. Geometrie, Rohrdurchgänge und Luftwege bleiben fachlich getrennt.

**Abnahme** Zwei offene Fenster ohne nachgewiesenen Verbindungspfad oder Druckinformation erzeugen keine exakte Strömungsbehauptung. Mit ausreichenden Daten erhält das Luftnetz Masse, ansonsten wird der Verlust mit Unsicherheit modelliert.

Anwendungsfälle · [UC-0010](gesamt.md#UC-0010)

Entscheidungen · —

Abnahme · [AT-31](gesamt.md#AT-31)

### Einrichtung, Bedienoberfläche und Schnittstellen


<a id="SET-01"></a>

#### SET-01 · Geführte Anlagenzuordnung

*Zielvertrag · OPS · Installation und physische Prüfung*

[Quelle](../../../docs/anforderungen/fachbereiche/ops.md) · SRC-0001 · S · [Kapitel 17](#kapitel-17) · [Nachweise](nachweismatrix.md#SET-01)

Der Setupassistent MUSS zuerst Räume, Komfortzonen, Kreise, gekoppelte Aktoren, Pumpe, Sensoren und manuelle Vorlauftemperatur erfassen. HA-Metadaten und Historie liefern Vorschläge. Der Nutzer prüft physische Zuordnungen und trägt Komfortprogramme ein.

**Abnahme** Der Assistent schlägt aus HA-Metadaten und Historie alle erforderlichen Anlagenobjekte vor. Er verlangt Prüfung der physischen Zuordnung und Eingabe der Programme.

Anwendungsfälle · [UC-0001](gesamt.md#UC-0001)

Entscheidungen · —

Abnahme · [AT-16](gesamt.md#AT-16)

<a id="SET-02"></a>

#### SET-02 · Installierbares Konfigurationsprofil

*Zielvertrag · OPS · Startkonfiguration und Fähigkeitsprüfung*

[Quelle](../../../docs/anforderungen/fachbereiche/ops.md) · SRC-0001 · S · [Kapitel 17](#kapitel-17) · [Nachweise](nachweismatrix.md#SET-02)

Der Entwickler hinterlegt ein installierbares Profil ohne echte Zugangsdaten. Es trennt unveränderliche Topologie, lernbare Parameter, Bedienpräferenzen und Anlagenlimits. Ein unbekannter Wert wird als offen dargestellt. Ein kritischer fehlender Wert blockiert nur die betroffene Funktion.

**Abnahme** Das Profil lässt sich ohne echte Zugangsdaten importieren und trennt Topologie, Lernparameter, Bedienpräferenzen und Anlagenlimits. Ein offener kritischer Wert sperrt nur die abhängige Fähigkeit.

Anwendungsfälle · [UC-0001](gesamt.md#UC-0001)

Entscheidungen · —

Abnahme · [AT-16](gesamt.md#AT-16)

<a id="SET-03"></a>

#### SET-03 · Aktorfreier Erstfit

*Zielvertrag · OPS · Historienprüfung und initiale Modellauswahl*

[Quelle](../../../docs/anforderungen/fachbereiche/ops.md) · SRC-0001 · S · [Kapitel 17](#kapitel-17) · [Nachweise](nachweismatrix.md#SET-03)

Historienprüfung und erster Modellfit erfolgen ohne Aktorbefehle. Als Referenzdaten werden mindestens zwei verschiedene Heiz- und Abkühlphasen gesucht. Datenmangel erzwingt keine künstliche Freigabe, sondern einen klar benannten einfachen Startbetrieb oder weitere Messung.

**Abnahme** Historienprüfung und Erstfit erzeugen keine Aktoraufrufe und suchen mindestens zwei unterschiedliche Heiz- und Abkühlphasen. Bei Datenmangel wird ein einfacherer zulässiger Start oder zusätzliche Messung ausgewiesen.

Anwendungsfälle · [UC-0011](gesamt.md#UC-0011)

Entscheidungen · [ADR-0001](gesamt.md#ADR-0001)

Abnahme · [AT-16](gesamt.md#AT-16)

<a id="SET-04"></a>

#### SET-04 · Geführter Aktortest

*Zielvertrag · OPS · Reale Inbetriebnahmeprüfung*

[Quelle](../../../docs/anforderungen/fachbereiche/ops.md) · SRC-0001 · S · [Kapitel 17](#kapitel-17) · [Nachweise](nachweismatrix.md#SET-04)

Ein geführter Aktortest prüft Pumpen-Aus, Ventilzuordnung, logische Polarität, Befehlslatenzen und die Möglichkeit eines sicheren Durchflusswegs. Öffnungs-/Schließzeiten werden als konservative Intervalle erfasst. Jeder Versuch ist im Ereignisprotokoll markiert.

**Abnahme** Das Prüfprotokoll weist Pumpen-Aus, Zuordnung, Polarität, Befehlslatenzen und sicheren Durchflussweg je Versuch aus. Öffnungs- und Schließzeiten sind konservative Intervalle.

Anwendungsfälle · [UC-0008](gesamt.md#UC-0008)

Entscheidungen · —

Abnahme · [AT-16](gesamt.md#AT-16)

<a id="SET-05"></a>

#### SET-05 · Begrenzter Lernversuchsmodus

*Zielvertrag · OPS · Aktive Experimente mit Freigabe*

[Quelle](../../../docs/anforderungen/fachbereiche/ops.md) · SRC-0001 · S · [Kapitel 17](#kapitel-17) · [Nachweise](nachweismatrix.md#SET-05)

Lernversuche werden als eigener Modus konfiguriert: freigegebene Räume und Zeitfenster, zulässiges Komfortband, maximale Pulsdauer, tägliches Versuchslimit und sofortiger Abbruch bei Bewohnerwunsch. Ohne aktivierten Versuchsmodus erfolgt ausschließlich passives Lernen.

**Abnahme** Ohne Opt-in verursacht Lernen keine Aktorbefehle. Mit Opt-in prüft der Versuch Raum, Zeitfenster, Komfort, Pulsdauer und Tageslimit. Bewohnerabbruch beendet ihn sofort sicher.

Anwendungsfälle · [UC-0011](gesamt.md#UC-0011)

Entscheidungen · —

Abnahme · [AT-16](gesamt.md#AT-16)

<a id="SET-06"></a>

#### SET-06 · Identifizierbare Heizversuche

*Zielvertrag · OPS · Auslegung aktiver Anregung*

[Quelle](../../../docs/anforderungen/fachbereiche/ops.md) · SRC-0001 · S · [Kapitel 17](#kapitel-17) · [Nachweise](nachweismatrix.md#SET-06)

Gezielte Versuche verändern möglichst eine Aktorgruppe bei konstantem manuellem Vorlauf. Ein Heizimpuls wird von einer ausreichend langen Beobachtungs-/Abkühlphase begleitet. Die Dauer wird aus dem bisherigen Modell und den Grenzen geplant. Keine universelle feste Versuchsdauer für jedes Gebäude.

**Abnahme** Ein Versuch ändert möglichst nur eine Gruppe bei konstantem manuellen Vorlauf und enthält eine modellgestützte Beobachtungs-/Abkühlphase innerhalb der Grenzen.

Anwendungsfälle · [UC-0011](gesamt.md#UC-0011)

Entscheidungen · —

Abnahme · [AT-16](gesamt.md#AT-16)

<a id="SET-07"></a>

#### SET-07 · Dokumentierte Übergabe an die aktive Steuerung

*Zielvertrag · OPS · Reale Übernahme aus READY*

[Quelle](../../../docs/anforderungen/fachbereiche/ops.md) · SRC-0001 · S · [Kapitel 17](#kapitel-17) · [Nachweise](nachweismatrix.md#SET-07)

Vor Übernahme werden die alte Automation als deaktiviert, die neuen Aktorbindungen als korrekt und der Ausfalltest als bestanden dokumentiert. Erst dann wechselt die neue Integration von READY nach CONTROL oder FALLBACK. Dieser Schritt ist eine spätere reale Inbetriebnahme, keine Handlung dieses Dokuments.

Nach bestandener Software- und Hardwareprüfung umfasst der prädiktive Gebäudepilot mindestens zwei Wochen in ausgewählten Räumen. Er prüft erkennbare Störungen und softwareverursachte Anlagenlimitverletzungen und erfasst Komfort als Gradstunden und Dauer außerhalb der Bänder. Vergleich mit dem bisherigen Betrieb nutzt vergleichbare Zeiträume. Einsparung setzt ausreichende Energieablesungen voraus.

**Abnahme** Fehlender Nachweis der deaktivierten Altsteuerung, korrekter Zuordnung oder bestandener Ausfallprüfung verhindert den Übergang. Der vollständige Nachweis ermöglicht CONTROL oder FALLBACK. Das Pilotprotokoll umfasst mindestens zwei Wochen, behandelt Störungen, dokumentiert Komfortgradstunden und schließt eine Einsparfreigabe ohne ausreichende Zählerwerte aus.

Anwendungsfälle · [UC-0015](gesamt.md#UC-0015)

Entscheidungen · [ADR-0008](gesamt.md#ADR-0008)

Abnahme · [AT-12](gesamt.md#AT-12) · [AT-16](gesamt.md#AT-16)

<a id="API-01"></a>

#### API-01 · Versionierte lokale JSON-API

*Gruppe · OPS · Anfrageformat und Einheiten*

[Quelle](../../../docs/anforderungen/fachbereiche/ops.md) · SRC-0001 · S · [Kapitel 24](#kapitel-24) · [Nachweise](nachweismatrix.md#API-01)

Die Verpflichtungen sind in REQ-OPS-0100, REQ-OPS-0101, REQ-OPS-0102, REQ-OPS-0103 einzeln beschrieben.

**Abnahme** Die Einzelabnahmen von REQ-OPS-0100, REQ-OPS-0101, REQ-OPS-0102, REQ-OPS-0103 sind erforderlich.

Anwendungsfälle · [UC-0011](gesamt.md#UC-0011)

Entscheidungen · —

Abnahme · [AT-23](gesamt.md#AT-23)

Teilregeln · [REQ-OPS-0100](gesamt.md#REQ-OPS-0100) · [REQ-OPS-0101](gesamt.md#REQ-OPS-0101) · [REQ-OPS-0102](gesamt.md#REQ-OPS-0102) · [REQ-OPS-0103](gesamt.md#REQ-OPS-0103)

<a id="REQ-OPS-0100"></a>

#### REQ-OPS-0100 · Version, Anfrageidentität und Werteformat

*Zielvertrag · OPS · Anfrageformat und Einheiten*

[Quelle](../../../docs/anforderungen/fachbereiche/ops.md) · SRC-0001 · S · [Kapitel 24](#kapitel-24) · [Nachweise](nachweismatrix.md#REQ-OPS-0100)

Der Dienst stellt eine lokale versionierte JSON-API bereit. Jede Anfrage enthält api_version, installation_id, config_version und request_id. Zeitpunkte werden nach RFC 3339 in UTC dargestellt, Einheiten explizit übermittelt und Zahlen müssen endlich sein.

**Abnahme** Ein gültiger Aufruf wird angenommen. Falsche Versions- oder Identitätsangabe, fehlende Einheiten, NaN, Unendlichkeit und unzulässige Zeitdarstellung liefern getrennte Fehler.

Anwendungsfälle · [UC-0011](gesamt.md#UC-0011)

Entscheidungen · —

Abnahme · [AT-23](gesamt.md#AT-23)

Ursprung · [API-01](gesamt.md#API-01)

<a id="REQ-OPS-0101"></a>

#### REQ-OPS-0101 · Dienststatus und Beobachtungsannahme

*Zielvertrag · OPS · Anfrageformat und Einheiten*

[Quelle](../../../docs/anforderungen/fachbereiche/ops.md) · SRC-0001 · S · [Kapitel 24](#kapitel-24) · [Nachweise](nachweismatrix.md#REQ-OPS-0101)

Der Zielvertrag beschreibt GET /v1/health ohne vertrauliche Messdaten und POST /v1/observations für normalisierte Messdaten mit idempotenter event_id und Rückgabe angenommener beziehungsweise abgewiesener IDs.

**Abnahme** Der Status enthält Dienst-, API- und Modellversion sowie Fähigkeiten ohne vertrauliche Daten. Ein Batch mit neuer, doppelter und ungültiger event_id wird differenziert quittiert.

Anwendungsfälle · [UC-0011](gesamt.md#UC-0011)

Entscheidungen · —

Abnahme · [AT-23](gesamt.md#AT-23)

Ursprung · [API-01](gesamt.md#API-01)

<a id="REQ-OPS-0102"></a>

#### REQ-OPS-0102 · Konfiguration und Plananfrage

*Zielvertrag · OPS · Anfrageformat und Einheiten*

[Quelle](../../../docs/anforderungen/fachbereiche/ops.md) · SRC-0001 · S · [Kapitel 24](#kapitel-24) · [Nachweise](nachweismatrix.md#REQ-OPS-0102)

Der Zielvertrag beschreibt PUT /v1/config mit erwarteter alter Version für atomare Konfigurationswechsel und POST /v1/plan mit aktuellem Snapshot, Zustandszeit, Zielen und Verriegelungen als Quelle eines befristeten Plans samt Prognosen.

**Abnahme** Eine konkurrierende Änderungsrevision liefert Konflikt. Ein gültiger Planaufruf hat befristete Antwort und Prognose, eine verletzte Verriegelung führt nicht zu Aktorabsichten, die sie umgehen.

Anwendungsfälle · [UC-0011](gesamt.md#UC-0011)

Entscheidungen · —

Abnahme · [AT-23](gesamt.md#AT-23)

Ursprung · [API-01](gesamt.md#API-01)

<a id="REQ-OPS-0103"></a>

#### REQ-OPS-0103 · Trainingsaufträge und Modellwechsel

*Zielvertrag · OPS · Anfrageformat und Einheiten*

[Quelle](../../../docs/anforderungen/fachbereiche/ops.md) · SRC-0001 · S · [Kapitel 24](#kapitel-24) · [Nachweise](nachweismatrix.md#REQ-OPS-0103)

Der Zielvertrag beschreibt POST /v1/training/jobs sowie GET /v1/training/jobs/{id} für Hintergrundfit und Status. POST /v1/models/{id}/promote setzt bestandene Freigabekriterien voraus. POST /v1/models/{id}/rollback setzt eine kompatible Topologie voraus.

**Abnahme** Der Trainingsauftrag liefert eine ID, sein Status Fehler, Fortschritt, Qualitätsbericht oder Kandidat. Die Planung bleibt verfügbar. Ein ungeprüfter Kandidat und ein inkompatibler Rollback werden abgewiesen.

Anwendungsfälle · [UC-0011](gesamt.md#UC-0011)

Entscheidungen · —

Abnahme · [AT-23](gesamt.md#AT-23)

Ursprung · [API-01](gesamt.md#API-01)

<a id="API-02"></a>

#### API-02 · Vollständiger und zeitgültiger Plan

*Zielvertrag · OPS · Planaustausch mit der Integration*

[Quelle](../../../docs/anforderungen/fachbereiche/ops.md) · SRC-0001 · S · [Kapitel 24](#kapitel-24) · [Nachweise](nachweismatrix.md#API-02)

Ein Plan enthält plan_id, generated_at, accepted_before, config_version, model_version, input_watermark, cycle_anchor_utc, actuator_steps, requested_duty, feasible_duty, predicted_room_temperatures und reasons. Die Integration verwirft Pläne mit unpassender Version oder zu altem Datenstand.

**Abnahme** Planexport enthält jedes genannte Feld. Abweichende Konfigurationsversion, abgelaufene Annahmefrist oder alter Datenstand führen zur Ablehnung vor Aktorausgabe.

Anwendungsfälle · [UC-0012](gesamt.md#UC-0012)

Entscheidungen · —

Abnahme · [AT-23](gesamt.md#AT-23)

<a id="API-03"></a>

#### API-03 · Aktorabsichten auf logischen IDs

*Zielvertrag · OPS · Planbasierte Befehlsgrenze*

[Quelle](../../../docs/anforderungen/fachbereiche/ops.md) · SRC-0001 · S · [Kapitel 24](#kapitel-24) · [Nachweise](nachweismatrix.md#API-03)

actuator_steps sind Absichten auf logischen IDs mit frühestem/spätestem Zeitpunkt, Voraussetzungen und Zielzustand. Der Dienst erhält keine frei ausführbaren HA-Aktionsnamen. Nur der lokal geprüfte Aktoradapter übersetzt gültige Schritte in freigegebene Aktionen.

**Abnahme** Ein zulässiger Schritt enthält logische ID, Zeitfenster, Voraussetzung und Zielzustand. Ein frei gewählter HA-Aktionsname wird abgewiesen. Nur der qualifizierte Adapter löst den tatsächlichen Aufruf aus.

Anwendungsfälle · [UC-0012](gesamt.md#UC-0012)

Entscheidungen · —

Abnahme · [AT-23](gesamt.md#AT-23)

<a id="API-04"></a>

#### API-04 · Authentifizierter Dienst und geheime Zugangsdaten

*Zielvertrag · OPS · Lokale Schnittstelle und Diagnoseexport*

[Quelle](../../../docs/anforderungen/fachbereiche/ops.md) · SRC-0001 · S · [Kapitel 24](#kapitel-24) · [Nachweise](nachweismatrix.md#API-04)

Authentifizierung erfolgt per lokalem Geheimnis oder geeigneter HA-App-Authentifizierung. Geheimnisse stehen weder in Diagnoseexporten noch in Modellständen. Netzübertragung außerhalb eines vertrauenswürdigen lokalen Kanals erfordert verschlüsselte Verbindung.

**Abnahme** Unbefugter Zugriff wird verweigert. Export und Modellpersistenz enthalten keine Geheimnisse. Außerhalb eines vertrauenswürdigen lokalen Kanals wird nur verschlüsselt übertragen.

Anwendungsfälle · [UC-0011](gesamt.md#UC-0011)

Entscheidungen · [ADR-0006](gesamt.md#ADR-0006)

Abnahme · [AT-12](gesamt.md#AT-12) · [AT-23](gesamt.md#AT-23)

<a id="API-05"></a>

#### API-05 · Versionskonflikte und Auftragsabbruch

*Zielvertrag · OPS · Änderungs- und Auftrags-API*

[Quelle](../../../docs/anforderungen/fachbereiche/ops.md) · SRC-0001 · S · [Kapitel 24](#kapitel-24) · [Nachweise](nachweismatrix.md#API-05)

Konfigurationsänderungen nutzen Versionsprüfung. Bei Konflikt wird nicht still überschrieben. Datenimport- und Trainingaufträge sind abbrechbar. Ein Abbruch verändert das aktive Modell nicht. Fehler liefern code, message, retryable und affected_ids.

**Abnahme** Eine veraltete Konfigurationsrevision führt zur Konfliktantwort. Abbruch von Import oder Training ändert kein aktives Modell. Die Antwort enthält Fehlercode, Nachricht, Wiederholbarkeit und betroffene IDs.

Anwendungsfälle · [UC-0002](gesamt.md#UC-0002)

Entscheidungen · —

Abnahme · [AT-23](gesamt.md#AT-23) · [AT-34](gesamt.md#AT-34)

<a id="UI-01"></a>

#### UI-01 · Einrichtung über Home Assistant

*Zielvertrag · OPS · Konfigurationsdialog und Datensicherung*

[Quelle](../../../docs/anforderungen/fachbereiche/ops.md) · SRC-0001 · S · [Kapitel 25](#kapitel-25) · [Nachweise](nachweismatrix.md#UI-01)

Die Integration wird über einen HA-Konfigurationsdialog eingerichtet. Nutzer ordnen vorhandene Entitäten zu, wählen Programme und sehen fehlende Voraussetzungen. Normale Bedienung erfordert keine YAML-Bearbeitung. Ein vollständiger JSON-Export/-Import bleibt für Sicherung und externe Umsetzung verfügbar.

**Abnahme** Eine neue Installation bindet Entitäten und Programme vollständig im Dialog, der fehlende Voraussetzungen anzeigt. JSON-Export lässt sich als vollständige Konfiguration wieder importieren.

Anwendungsfälle · [UC-0001](gesamt.md#UC-0001)

Entscheidungen · [ADR-0005](gesamt.md#ADR-0005)

Abnahme · [AT-04](gesamt.md#AT-04) · [AT-24](gesamt.md#AT-24)

<a id="UI-02"></a>

#### UI-02 · Entitäten und Aktionen

*Zielvertrag · OPS · HA-Bedienoberfläche*

[Quelle](../../../docs/anforderungen/fachbereiche/ops.md) · SRC-0001 · S · [Kapitel 25](#kapitel-25) · [Nachweise](nachweismatrix.md#UI-02)

Mindestens vorhanden sind select für aktives Raumprogramm und Pumpenmodus, sensor/binary_sensor für Zustände und Messungen sowie Actions für create_override, cancel_override, set_manual_supply, set_operating_mode und request_training. Ein optionales climate-Frontend muss die Bedeutung des Komfortbandes unverändert erhalten.

**Abnahme** Konfigurationsprüfung findet Programmauswahl, Pumpenmodus, Zustands-/Messentitäten und alle fünf dokumentierten Aktionen. Ein optionales Climate-Frontend weist die identischen berechneten Komfortgrenzen aus.

Anwendungsfälle · [UC-0007](gesamt.md#UC-0007)

Entscheidungen · —

Abnahme · [AT-24](gesamt.md#AT-24)

<a id="UI-03"></a>

#### UI-03 · Verhalten der Bedienaktionen

*Gruppe · OPS · Ausnahmen, Vorlaufnotiz und Training*

[Quelle](../../../docs/anforderungen/fachbereiche/ops.md) · SRC-0001 · S · [Kapitel 25](#kapitel-25) · [Nachweise](nachweismatrix.md#UI-03)

Die Verpflichtungen sind in REQ-OPS-0104, REQ-OPS-0105, REQ-OPS-0106, REQ-OPS-0107 einzeln beschrieben.

**Abnahme** Die Einzelabnahmen von REQ-OPS-0104, REQ-OPS-0105, REQ-OPS-0106, REQ-OPS-0107 sind erforderlich.

Anwendungsfälle · [UC-0007](gesamt.md#UC-0007)

Entscheidungen · —

Abnahme · [AT-24](gesamt.md#AT-24)

Teilregeln · [REQ-OPS-0104](gesamt.md#REQ-OPS-0104) · [REQ-OPS-0105](gesamt.md#REQ-OPS-0105) · [REQ-OPS-0106](gesamt.md#REQ-OPS-0106) · [REQ-OPS-0107](gesamt.md#REQ-OPS-0107)

<a id="REQ-OPS-0104"></a>

#### REQ-OPS-0104 · Bedienaktion für Ausnahmen

*Zielvertrag · OPS · Ausnahmen, Vorlaufnotiz und Training*

[Quelle](../../../docs/anforderungen/fachbereiche/ops.md) · SRC-0001 · S · [Kapitel 25](#kapitel-25) · [Nachweise](nachweismatrix.md#REQ-OPS-0104)

create_override verlangt Räume, Start und Ende, Nominalwert oder Aufschlag pro Raum, beide Offsets, Priorität und Grund. Für nach COM-04 erbbare Offsets ist die Vererbung explizit dokumentiert.

**Abnahme** Eine vollständige Ausnahme wird angenommen. Weglassen eines Pflichtfelds führt zu einer gezielten Fehlermeldung. Bei einem zulässigen geerbten Offset zeigt die Vorschau den Wert an.

Anwendungsfälle · [UC-0007](gesamt.md#UC-0007)

Entscheidungen · —

Abnahme · [AT-24](gesamt.md#AT-24)

Ursprung · [UI-03](gesamt.md#UI-03)

<a id="REQ-OPS-0105"></a>

#### REQ-OPS-0105 · Dokumentation des manuellen Vorlaufs

*Zielvertrag · OPS · Ausnahmen, Vorlaufnotiz und Training*

[Quelle](../../../docs/anforderungen/fachbereiche/ops.md) · SRC-0001 · S · [Kapitel 25](#kapitel-25) · [Nachweise](nachweismatrix.md#REQ-OPS-0105)

set_manual_supply dokumentiert eine physisch bereits vorgenommene Vorlaufeinstellung.

**Abnahme** Neue dokumentierte Einstellung aktualisiert den Sollwert. Das Aktorprotokoll enthält keinen Mischerbefehl.

Anwendungsfälle · [UC-0007](gesamt.md#UC-0007)

Entscheidungen · —

Abnahme · [AT-24](gesamt.md#AT-24)

Ursprung · [UI-03](gesamt.md#UI-03)

<a id="REQ-OPS-0106"></a>

#### REQ-OPS-0106 · Training ohne Heizversuch

*Zielvertrag · OPS · Ausnahmen, Vorlaufnotiz und Training*

[Quelle](../../../docs/anforderungen/fachbereiche/ops.md) · SRC-0001 · S · [Kapitel 25](#kapitel-25) · [Nachweise](nachweismatrix.md#REQ-OPS-0106)

request_training startet einen Lernauftrag.

**Abnahme** Ein Dienstaufruf erzeugt einen Trainingsauftrag und keine Aktoraktion.

Anwendungsfälle · [UC-0007](gesamt.md#UC-0007)

Entscheidungen · —

Abnahme · [AT-24](gesamt.md#AT-24)

Ursprung · [UI-03](gesamt.md#UI-03)

<a id="REQ-OPS-0107"></a>

#### REQ-OPS-0107 · Anzeige und Änderung von Profilen

*Zielvertrag · OPS · Ausnahmen, Vorlaufnotiz und Training*

[Quelle](../../../docs/anforderungen/fachbereiche/ops.md) · SRC-0001 · S · [Kapitel 25](#kapitel-25) · [Nachweise](nachweismatrix.md#REQ-OPS-0107)

Ersatzwerte und Pumpenstartstrategie sind sichtbar und änderbar. Der reale Lüftungszustand wird angezeigt und dessen steuerbare Profilparameter sind bearbeitbar.

**Abnahme** Die UI speichert und liest neue Parameterwerte wieder. Ein Fensterevent aktualisiert die Statusanzeige unabhängig von Parameteränderungen.

Anwendungsfälle · [UC-0007](gesamt.md#UC-0007)

Entscheidungen · —

Abnahme · [AT-24](gesamt.md#AT-24)

Ursprung · [UI-03](gesamt.md#UI-03)

<a id="UI-04"></a>

#### UI-04 · Begründung von Heizentscheidungen

*Zielvertrag · OPS · Bedienoberfläche und Diagnose*

[Quelle](../../../docs/anforderungen/fachbereiche/ops.md) · SRC-0001 · S · [Kapitel 25](#kapitel-25) · [Nachweise](nachweismatrix.md#UI-04)

Jede Heizentscheidung zeigt ihren Grund: Mindestkomfort zum Termin, Nominalziel, Nachwärme, Auslaufen, Kurzlüftung ohne Eingriff, Langlüftungsabsenkung, begrenzter Lüftungsvorgriff, früh/spät gewählter Pumpenstart oder nicht erfüllbare Anforderung. Die Detailansicht nennt Parameterquelle und Unsicherheit.

**Abnahme** Für die genannten Entscheidungstypen zeigt der Testfall jeweils den zugehörigen Grund. Detailansicht enthält Quelle und Unsicherheit des ausschlaggebenden Parameters.

Anwendungsfälle · [UC-0012](gesamt.md#UC-0012)

Entscheidungen · —

Abnahme · [AT-24](gesamt.md#AT-24)

<a id="UI-05"></a>

#### UI-05 · Unterscheidbare Datenarten

*Zielvertrag · OPS · Kurven und Messkennzeichnung*

[Quelle](../../../docs/anforderungen/fachbereiche/ops.md) · SRC-0001 · S · [Kapitel 25](#kapitel-25) · [Nachweise](nachweismatrix.md#UI-05)

Messung, Schätzung und Prognose sind visuell unterscheidbar. Fehlende Daten werden sichtbar, nicht als glatte Kurve kaschiert. Ein Raum ohne Temperatursensor zeigt keine erfundene gemessene Temperatur und keine bestätigte Komforterfüllung.

**Abnahme** Kurven kennzeichnen Messung, Schätzung, Prognose und Lücken getrennt. Entfernen des Raumsensors entfernt den Messwert und verhindert bestätigte Komforterfüllung.

Anwendungsfälle · [UC-0005](gesamt.md#UC-0005)

Entscheidungen · [ADR-0003](gesamt.md#ADR-0003)

Abnahme · [AT-24](gesamt.md#AT-24)

<a id="UI-06"></a>

#### UI-06 · Änderungsrevisionen und Sicherheitsgrenzen

*Zielvertrag · OPS · Normale Bedienung und Anlagenadministration*

[Quelle](../../../docs/anforderungen/fachbereiche/ops.md) · SRC-0001 · S · [Kapitel 25](#kapitel-25) · [Nachweise](nachweismatrix.md#UI-06)

Programme, Ausnahmen und manuelle Eingriffe sind revisionsfähig. Die normale Bedienung erlaubt keine Umgehung von Sicherheitslimits. Änderungen dieser Limits sind von Komfortänderungen getrennt und werden mit alter/neuer Einstellung protokolliert.

**Abnahme** Programme, Ausnahmen und manuelle Eingriffe erhalten Revisionen. Ein Komforteditor kann keine Sicherheitsgrenze umgehen. Eine separate Änderung eines Limits protokolliert alten und neuen Wert.

Anwendungsfälle · [UC-0007](gesamt.md#UC-0007)

Entscheidungen · —

Abnahme · [AT-24](gesamt.md#AT-24)

<a id="NFR-01"></a>

#### NFR-01 · Laufzeitbudget der Referenzplanung

*Zielvertrag · OPS · Lasttest des Rechendienstes*

[Quelle](../../../docs/anforderungen/fachbereiche/ops.md) · SRC-0001 · S · [Kapitel 26](#kapitel-26) · [Nachweise](nachweismatrix.md#NFR-01)

Die Referenzumgebung besitzt zwei virtuelle CPU-Kerne und 4 GB RAM für den Rechendienst. Planung der Referenzlast aus SYS-04 muss in mindestens 95 Prozent der Testfälle binnen zehn Sekunden enden. Hartes Rechenlimit sind 20 Sekunden. Danach wird ein zulässiger gespeicherter Plan oder FALLBACK verwendet. Hardware und Testdatensatz sind im Bericht anzugeben.

**Abnahme** Bei 2 virtuellen CPU-Kernen und 4 GB RAM enden mindestens 95 % der SYS-04-Fälle binnen 10 s. Bei 20 s wird abgebrochen, danach folgt ein gültiger gespeicherter Plan oder FALLBACK. Hardware und Datensatz stehen im Prüfbericht.

Anwendungsfälle · [UC-0014](gesamt.md#UC-0014)

Entscheidungen · —

Abnahme · [AT-20](gesamt.md#AT-20) · [AT-25](gesamt.md#AT-25)

<a id="NFR-03"></a>

#### NFR-03 · Begrenzte Datenaufbewahrung

*Zielvertrag · OPS · Lokal persistierte Daten und Speicherdruck*

[Quelle](../../../docs/anforderungen/fachbereiche/ops.md) · SRC-0001 · S · [Kapitel 26](#kapitel-26) · [Nachweise](nachweismatrix.md#NFR-03)

Speicher ist begrenzt und konfigurierbar. Standard: relevante Rohdaten 365 Tage, Entscheidungsprotokoll 90 Tage, aggregierte Qualitätsmetriken 730 Tage. Import umfasst nur zugeordnete Entitäten. Speicherbedarf wird angezeigt. Bei Platzmangel stoppt Training vor sicherheitsrelevanter Ablaufsteuerung.

**Abnahme** Standardlöschen folgt 365 Tagen für Rohdaten, 90 für Entscheidungen und 730 für Metriken. Ungebundene Entitäten werden nicht importiert. Füllstand ist sichtbar, bei Platzmangel wird Training vor der Ablaufsteuerung gestoppt.

Anwendungsfälle · [UC-0014](gesamt.md#UC-0014)

Entscheidungen · —

Abnahme · [AT-02](gesamt.md#AT-02) · [AT-25](gesamt.md#AT-25)

<a id="NFR-04"></a>

#### NFR-04 · Lokale Datenhaltung und bereinigte Exporte

*Zielvertrag · OPS · Privatsphäre und Datenverwaltung*

[Quelle](../../../docs/anforderungen/fachbereiche/ops.md) · SRC-0001 · S · [Kapitel 26](#kapitel-26) · [Nachweise](nachweismatrix.md#NFR-04)

Präsenz-, Fenster- und Raumdaten bleiben lokal. Es gibt standardmäßig keine Telemetrie. Diagnoseexporte entfernen Geheimnisse und erlauben Pseudonymisierung der Raum-/Entitätsnamen. Datenexport, Löschung und Aufbewahrungsdauer sind dokumentiert. Löschung von Projektkopien verändert nicht ungefragt den HA-Recorder.

**Abnahme** Ohne ausdrückliche Konfiguration verlassen Präsenz-, Fenster- und Raumdaten die Installation nicht. Diagnoseexport enthält keine Geheimnisse und kann Namen pseudonymisieren. Projektlöschung lässt Recorder-Bestände bestehen. Export- und Aufbewahrungsverfahren sind dokumentiert.

Anwendungsfälle · [UC-0003](gesamt.md#UC-0003) · [UC-0014](gesamt.md#UC-0014) · [UC-0015](gesamt.md#UC-0015)

Entscheidungen · —

Abnahme · [AT-23](gesamt.md#AT-23) · [AT-25](gesamt.md#AT-25)

<a id="NFR-05"></a>

#### NFR-05 · Konsistente Sicherung und Migration

*Zielvertrag · OPS · Persistenz und Wiederherstellung*

[Quelle](../../../docs/anforderungen/fachbereiche/ops.md) · SRC-0001 · S · [Kapitel 26](#kapitel-26) · [Nachweise](nachweismatrix.md#NFR-05)

Konfiguration, Programme, Modelle und Ablesungen werden transaktional gespeichert und in Sicherung/Wiederherstellung einbezogen. Änderungen des Datenschemas erhalten Migrationstests. Eine fehlgeschlagene Migration lässt den letzten konsistenten Stand bestehen und verhindert automatische Aktorübernahme.

**Abnahme** Backup und Restore erhalten Konfiguration, Programme, Modelle und Ablesungen. Ein erzwungener Migrationsfehler lässt den letzten konsistenten Stand lesbar und verhindert die automatische Übernahme.

Anwendungsfälle · [UC-0014](gesamt.md#UC-0014) · [UC-0015](gesamt.md#UC-0015)

Entscheidungen · —

Abnahme · [AT-25](gesamt.md#AT-25) · [AT-34](gesamt.md#AT-34)

<a id="NFR-06"></a>

#### NFR-06 · Reproduzierbare Lieferung und Kompatibilität

*Zielvertrag · OPS · Versionsartefakte und CI*

[Quelle](../../../docs/anforderungen/fachbereiche/ops.md) · SRC-0001 · S · [Kapitel 26](#kapitel-26) · [Nachweise](nachweismatrix.md#NFR-06)

Die Lieferung enthält Quellcode, reproduzierbare Abhängigkeiten, automatisierte Tests, Containerbau, Installationsanleitung, Diagnoseanleitung und Versionshistorie. Die aktuelle stabile Home-Assistant-Core-Version zum Freigabezeitpunkt wird für jedes Release festgeschrieben und in CI geprüft.

**Abnahme** Aus ausgewiesener Revision und Abhängigkeiten lassen sich Integration und Container reproduzieren. CI prüft den vollständigen Umfang mit genau der festgeschriebenen stabilen Core-Version und gleicht sie beim Tag-Lauf mit dem stabilen Upstream-Release ab.

Anwendungsfälle · [UC-0001](gesamt.md#UC-0001) · [UC-0014](gesamt.md#UC-0014)

Entscheidungen · —

Abnahme · [AT-25](gesamt.md#AT-25)

<a id="NFR-07"></a>

#### NFR-07 · Übersetzbarkeit und Lizenznachweise

*Zielvertrag · OPS · Dokumentation und Lieferfreigabe*

[Quelle](../../../docs/anforderungen/fachbereiche/ops.md) · SRC-0001 · S · [Kapitel 26](#kapitel-26) · [Nachweise](nachweismatrix.md#NFR-07)

Dokumentation und Bedienoberfläche sind zunächst deutsch, alle Texte übersetzbar. Lizenzen des eigenen Codes und verwendeter Bibliotheken sind vor Weitergabe geklärt. Die konkrete Projektlizenz ist eine Lieferentscheidung, keine aus diesem Dokument abgeleitete Rechteübertragung.

**Abnahme** Deutschsprachige Oberfläche und Dokumentation sind vorhanden. UI-Texte lassen sich lokalisieren. Die Bereitstellung enthält geklärte Projekt- und Abhängigkeitslizenzen.

Anwendungsfälle · [UC-0001](gesamt.md#UC-0001) · [UC-0014](gesamt.md#UC-0014)

Entscheidungen · —

Abnahme · [AT-25](gesamt.md#AT-25)

### Prognosen, Lernen, Planung und Energie


<a id="EST-01"></a>

#### EST-01 · Zyklische und ereignisgesteuerte Schätzung

*Zielvertrag · PLN · Laufender Modellzustand*

[Quelle](../../../docs/anforderungen/fachbereiche/pln.md) · SRC-0001 · S · [Kapitel 18](#kapitel-18) · [Nachweise](nachweismatrix.md#EST-01)

Die Zustandsschätzung wird bei neuen kritischen Messwerten und spätestens alle 60 Sekunden aktualisiert. Der Referenzalgorithmus ist ein Kalman-Filter für ein lineares Modell beziehungsweise ein Extended-Kalman-Filter für die nichtlinearen Ventil-/Hydraulikanteile. Austauschbare Alternativen müssen dieselben Qualitätsmetriken liefern.

**Abnahme** Ein neuer kritischer Messwert triggert die Schätzung sofort. Ohne neue Werte beträgt der Abstand höchstens 60 s. Jeder austauschbare Filter liefert dieselben definierten Gütemetriken.

Anwendungsfälle · [UC-0010](gesamt.md#UC-0010)

Entscheidungen · —

Abnahme · [AT-17](gesamt.md#AT-17)

<a id="EST-02"></a>

#### EST-02 · Robuste Schätzung trotz Lüftung und Lücken

*Zielvertrag · PLN · Messwertaufbereitung*

[Quelle](../../../docs/anforderungen/fachbereiche/pln.md) · SRC-0001 · S · [Kapitel 18](#kapitel-18) · [Nachweise](nachweismatrix.md#EST-02)

Messungen werden mit ihrer Unsicherheit gewichtet. Echte lüftungsbedingte Temperaturstürze dürfen nicht pauschal als Ausreißer entfernt werden. Robuste Ausreißerbegrenzung erhält die Rohwerte und kennzeichnet suspect. Bei Messlücken wächst die Unsicherheit. Zustandsschätzung und lüftungsbedingt entkoppelte Heizanforderung sind getrennt (Kapitel 39).

**Abnahme** Ein echter Fensterabfall bleibt in Rohdaten und realer Zustandsschätzung erhalten. Ein Ausreißer erhält suspect, eine Messlücke verbreitert die Unsicherheit und die Heizanforderung kann getrennt aus dem Schattenzustand stammen.

Anwendungsfälle · [UC-0010](gesamt.md#UC-0010)

Entscheidungen · —

Abnahme · [AT-17](gesamt.md#AT-17)

<a id="EST-03"></a>

#### EST-03 · Initialisierung thermischer Speicher

*Zielvertrag · PLN · Prognosestart und Kaltstart*

[Quelle](../../../docs/anforderungen/fachbereiche/pln.md) · SRC-0001 · S · [Kapitel 18](#kapitel-18) · [Nachweise](nachweismatrix.md#EST-03)

Startzustände entstehen aus verfügbaren Raum-/Rohrmessungen und einem historischen Einlaufabschnitt. Ein vollständig kalter Start erhält breite Unsicherheit für Boden und Masse. Raumtemperatur und Bodentemperatur werden nicht pauschal gleichgesetzt.

**Abnahme** Mit Historie nutzt die Schätzung einen zeitlich vorlaufenden Einlaufabschnitt. Ohne Historie ist die Boden-/Massenunsicherheit breiter und Bodentemperatur wird nicht mit der Lufttemperatur gleichgesetzt.

Anwendungsfälle · [UC-0010](gesamt.md#UC-0010)

Entscheidungen · —

Abnahme · [AT-17](gesamt.md#AT-17)

<a id="EST-04"></a>

#### EST-04 · Versionierte Mehrhorizontprognose

*Zielvertrag · PLN · Prognosespeicher*

[Quelle](../../../docs/anforderungen/fachbereiche/pln.md) · SRC-0001 · S · [Kapitel 18](#kapitel-18) · [Nachweise](nachweismatrix.md#EST-04)

Zu jeder Prognose werden Modellversion, Ausgabezeit, Datenstand, aktiver Plan und verwendete Wetterprognose gespeichert. Auszugeben sind mindestens 30 Minuten, 1, 3, 6, 12 und 24 Stunden mit Zentralwert und empirisch kalibriertem Unsicherheitsband.

**Abnahme** Ein Prognosedatensatz enthält Modellversion, Ausgabezeit, Datenstand, Plan und Wetterbezug. Er liefert Zentralwert und empirisch kalibriertes Band für 30 min sowie 1, 3, 6, 12 und 24 h.

Anwendungsfälle · [UC-0005](gesamt.md#UC-0005)

Entscheidungen · [ADR-0003](gesamt.md#ADR-0003)

Abnahme · [AT-17](gesamt.md#AT-17)

<a id="EST-05"></a>

#### EST-05 · Zusammensetzung der Unsicherheitsbänder

*Zielvertrag · PLN · Prognosebericht*

[Quelle](../../../docs/anforderungen/fachbereiche/pln.md) · SRC-0001 · S · [Kapitel 18](#kapitel-18) · [Nachweise](nachweismatrix.md#EST-05)

Prognosebänder enthalten nicht nur Filterkovarianz, sondern soweit verfügbar auch Parameter-, Wetter- und Störunsicherheit. Der Bericht muss nennen, welche Unsicherheiten berücksichtigt wurden. Ein 90-Prozent-Band darf nicht als Garantie interpretiert werden.

**Abnahme** Bei verfügbaren Unsicherheitsquellen benennt der Bericht Filter-, Parameter-, Wetter- und Störbeiträge. Ein nominelles 90-%-Band weist empirische Abdeckung aus.

Anwendungsfälle · [UC-0010](gesamt.md#UC-0010)

Entscheidungen · —

Abnahme · [AT-17](gesamt.md#AT-17)

<a id="EST-06"></a>

#### EST-06 · Temperaturfehler nach Raum und Regime

*Zielvertrag · PLN · Gütebericht*

[Quelle](../../../docs/anforderungen/fachbereiche/pln.md) · SRC-0001 · S · [Kapitel 18](#kapitel-18) · [Nachweise](nachweismatrix.md#EST-06)

Temperaturfehler werden je Raum, Prognosehorizont und Regime ausgewertet: Heizen, Nachwärme, Abkühlen, Fenster offen und unbekannte Störung. Gemessen werden MAE, Bias, 90-Prozent-Fehlerquantil und Abdeckung der Prognosebänder.

**Abnahme** Ein Test mit allen fünf Regimen liefert für jeden ausgewerteten Raum und Horizont MAE, Bias, 90-%-Fehlerquantil und Abdeckung.

Anwendungsfälle · [UC-0005](gesamt.md#UC-0005)

Entscheidungen · —

Abnahme · [AT-17](gesamt.md#AT-17) · [AT-18](gesamt.md#AT-18)

<a id="EST-07"></a>

#### EST-07 · Prognostizierte Komfortzeiten

*Zielvertrag · PLN · Raumansicht und Lüftungserholung*

[Quelle](../../../docs/anforderungen/fachbereiche/pln.md) · SRC-0001 · S · [Kapitel 18](#kapitel-18) · [Nachweise](nachweismatrix.md#EST-07)

Anzuzeigen sind Vorheizbeginn, erwartete Erreichung von T_min und T_nom, nominale Frist sowie Nachwärme und Auslaufphase. Bei Lüftung werden Erholung und Unsicherheit zusätzlich ausgewiesen. Zeitbereiche ersetzen scheinpräzise Zeitpunkte bei breiter Unsicherheit.

**Abnahme** Die Ansicht zeigt Vorheizstart, voraussichtliches Erreichen von Minimum und Nominal, Frist, Nachwärme und Auslauf. Breite Unsicherheit ergibt Zeitfenster und Lüftung ergänzt die Erholungsprognose.

Anwendungsfälle · [UC-0012](gesamt.md#UC-0012)

Entscheidungen · —

Abnahme · [AT-17](gesamt.md#AT-17)

<a id="LRN-01"></a>

#### LRN-01 · Getrennter Kandidatenstand

*Zielvertrag · PLN · Zustandskorrektur und Parametertraining*

[Quelle](../../../docs/anforderungen/fachbereiche/pln.md) · SRC-0001 · S · [Kapitel 19](#kapitel-19) · [Nachweise](nachweismatrix.md#LRN-01)

Zustandsschätzung und Parameterlernen sind getrennte Prozesse. Zustände werden laufend korrigiert. Ein neues Parameterset wird zunächst als Kandidat gespeichert. Das aktive Modell wird nicht bei jedem Messwert unkontrolliert überschrieben.

**Abnahme** Ein neuer Messwert korrigiert nur den laufenden Zustand. Ein Fit speichert einen Kandidaten, ohne die aktive Parameterversion zu überschreiben.

Anwendungsfälle · [UC-0011](gesamt.md#UC-0011)

Entscheidungen · —

Abnahme · [AT-18](gesamt.md#AT-18)

<a id="LRN-02"></a>

#### LRN-02 · Physikalisch beschränkter Parameterschätzer

*Zielvertrag · PLN · Modellfit*

[Quelle](../../../docs/anforderungen/fachbereiche/pln.md) · SRC-0001 · S · [Kapitel 19](#kapitel-19) · [Nachweise](nachweismatrix.md#LRN-02)

Referenzverfahren: begrenzte Maximum-Likelihood- oder gewichtete Mehrschrittfehler-Anpassung des Zustandsmodells mit physikalischen Parametergrenzen und Priorregularisierung. Optimierung nutzt mehrere Startwerte. Unidentifizierbare Parameter werden fixiert oder zusammengefasst, statt numerisch beliebig zu werden.

**Abnahme** Ein reproduzierbarer Fit nutzt mehrere Startwerte, begrenzte Parameter und Priorregularisierung. Nicht identifizierbare Variable wird fixiert oder mit ihrer Gruppe zusammengefasst.

Anwendungsfälle · [UC-0011](gesamt.md#UC-0011)

Entscheidungen · —

Abnahme · [AT-18](gesamt.md#AT-18)

<a id="LRN-03"></a>

#### LRN-03 · Begrenzter Trainingsrhythmus

*Zielvertrag · PLN · Ressourcen des lokalen Rechendienstes*

[Quelle](../../../docs/anforderungen/fachbereiche/pln.md) · SRC-0001 · S · [Kapitel 19](#kapitel-19) · [Nachweise](nachweismatrix.md#LRN-03)

Ein inkrementeller Kandidatenfit läuft höchstens einmal täglich bei ausreichend neuen gültigen Daten. Vollständige Neubewertung höchstens wöchentlich oder nach dokumentierter Topologieänderung. Bei Ressourcenmangel bleibt das aktive Modell verfügbar. Aktorabläufe haben Vorrang vor Training.

**Abnahme** Bei ausreichenden Daten läuft der inkrementelle Fit höchstens täglich und Neubewertung höchstens wöchentlich oder nach dokumentierter Topologieänderung. Bei Ressourcendruck bleibt das aktive Modell nutzbar und die Aktorsteuerung unbeeinflusst.

Anwendungsfälle · [UC-0011](gesamt.md#UC-0011)

Entscheidungen · —

Abnahme · [AT-18](gesamt.md#AT-18)

<a id="LRN-04"></a>

#### LRN-04 · Chronologisch saubere Modellprüfung

*Zielvertrag · PLN · Training und freie Prognose*

[Quelle](../../../docs/anforderungen/fachbereiche/pln.md) · SRC-0001 · S · [Kapitel 19](#kapitel-19) · [Nachweise](nachweismatrix.md#LRN-04)

Trainings-, Validierungs- und Testdaten werden chronologisch getrennt. Zustandsinitialisierung darf Vergangenheit, aber keine zukünftigen Testmesswerte nutzen. Mehrstündige freie Prognosen ohne Messwertkorrektur im Prognosefenster sind Pflicht. Ein-Schritt-Prognosen allein genügen nicht.

**Abnahme** Trainings-, Prüf- und Validierungsblöcke sind zeitlich getrennt. Eine mehrstündige freie Prognose erhält nach ihrem Ursprung keine Messwertkorrektur. Manipulierte Zukunftsdaten verändern den initialen Zustand nicht.

Anwendungsfälle · [UC-0011](gesamt.md#UC-0011)

Entscheidungen · —

Abnahme · [AT-03](gesamt.md#AT-03) · [AT-18](gesamt.md#AT-18)

<a id="LRN-05"></a>

#### LRN-05 · Kandidatenvergleich und Baselines

*Zielvertrag · PLN · Auswahl des aktiven Modells*

[Quelle](../../../docs/anforderungen/fachbereiche/pln.md) · SRC-0001 · S · [Kapitel 19](#kapitel-19) · [Nachweise](nachweismatrix.md#LRN-05)

Jeder Kandidat wird auf zuletzt zurückgehaltenen Zeitblöcken und auf einem eingefrorenen Referenzsatz gegen das aktive Modell und einfache Baselines geprüft. Mindestens Temperaturpersistenz und ein einfaches träges Heiz-/Abkühlmodell sind Baselines. Überlappende Prognosefenster zählen nicht als unabhängige Stichproben.

**Abnahme** Der Bericht vergleicht Kandidat, aktives Modell, Persistenz und träges Basismodell auf zurückgehaltenen Blöcken und eingefrorenem Referenzsatz. Überlappende Fenster werden nicht als unabhängige Beobachtungen gezählt.

Anwendungsfälle · [UC-0011](gesamt.md#UC-0011)

Entscheidungen · —

Abnahme · [AT-18](gesamt.md#AT-18)

<a id="LRN-06"></a>

#### LRN-06 · Qualitätsgate der Modellübernahme

*Gruppe · PLN · Automatische Kandidatenfreigabe*

[Quelle](../../../docs/anforderungen/fachbereiche/pln.md) · SRC-0001 · S · [Kapitel 19](#kapitel-19) · [Nachweise](nachweismatrix.md#LRN-06)

Die Verpflichtungen sind in REQ-PLN-0100, REQ-PLN-0101, REQ-PLN-0102 einzeln beschrieben.

**Abnahme** Die Einzelabnahmen von REQ-PLN-0100, REQ-PLN-0101, REQ-PLN-0102 sind erforderlich.

Anwendungsfälle · [UC-0011](gesamt.md#UC-0011)

Entscheidungen · —

Abnahme · [AT-18](gesamt.md#AT-18)

Teilregeln · [REQ-PLN-0100](gesamt.md#REQ-PLN-0100) · [REQ-PLN-0101](gesamt.md#REQ-PLN-0101) · [REQ-PLN-0102](gesamt.md#REQ-PLN-0102)

<a id="REQ-PLN-0100"></a>

#### REQ-PLN-0100 · Kriterien für automatische Modellübernahme

*Zielvertrag · PLN · Automatische Kandidatenfreigabe*

[Quelle](../../../docs/anforderungen/fachbereiche/pln.md) · SRC-0001 · S · [Kapitel 19](#kapitel-19) · [Nachweise](nachweismatrix.md#REQ-PLN-0100)

Ein Kandidat muss alle Plausibilitätsprüfungen bestehen, kritische Zonen ohne relevante Verschlechterung prognostizieren, sich verbessern oder bei geringerem Umfang gleichwertig sein und mindestens sieben fehlerfreie Beobachtungstage bestehen. Bei unzureichenden Daten bleibt er ungeprüft.

**Abnahme** Kandidaten mit jeweils fehlendem Kriterium bleiben inaktiv. Eine Freigabe enthält Belege für alle Kriterien.

Anwendungsfälle · [UC-0011](gesamt.md#UC-0011)

Entscheidungen · —

Abnahme · [AT-18](gesamt.md#AT-18)

Ursprung · [LRN-06](gesamt.md#LRN-06)

<a id="REQ-PLN-0101"></a>

#### REQ-PLN-0101 · Mindestumfang der Modellprüfung

*Zielvertrag · PLN · Automatische Kandidatenfreigabe*

[Quelle](../../../docs/anforderungen/fachbereiche/pln.md) · SRC-0001 · S · [Kapitel 19](#kapitel-19) · [Nachweise](nachweismatrix.md#REQ-PLN-0101)

Der Startprüfzeitraum umfasst mindestens 14 Kalendertage, davon mindestens sieben nutzbare Tage mit Heiz- und Abkühlphasen. Bewertete Zeitfenster benötigen mindestens 90 % nutzbare Temperatur- und Aktordaten. Prognoseursprünge werden blockweise verteilt und Fensterphasen separat berichtet.

**Abnahme** Ein Prüfbericht weist Datumsspanne, nutzbare Tage, abgedeckte Heizregime, Abdeckung, Zahl weitgehend unabhängiger Tagesblöcke und gesondert bewertete Fensterphasen aus.

Anwendungsfälle · [UC-0011](gesamt.md#UC-0011)

Entscheidungen · —

Abnahme · [AT-18](gesamt.md#AT-18)

Ursprung · [LRN-06](gesamt.md#LRN-06)

<a id="REQ-PLN-0102"></a>

#### REQ-PLN-0102 · Grenzwerte für prädiktive Modellfreigabe

*Zielvertrag · PLN · Automatische Kandidatenfreigabe*

[Quelle](../../../docs/anforderungen/fachbereiche/pln.md) · SRC-0001 · S · [Kapitel 19](#kapitel-19) · [Nachweise](nachweismatrix.md#REQ-PLN-0102)

Das anfängliche MAE-Profil je kritischer Zone lautet 1 h ≤ 0,5 K, 3 h ≤ 0,8 K, 6 h ≤ 1,2 K und 24 h ≤ 2,0 K. Der Betrag des 3-h-Bias ist höchstens 0,3 K. Der gewichtete 1-/3-/6-h-MAE muss in anregungsreichen Prüffenstern mindestens 10 % besser als die beste Baseline sein. Kein kritischer Raum darf mehr als 10 % schlechter als das aktive Vergleichsmodell sein. Für das nominelle 90-%-Band wird empirische Abdeckung mit einem Zielbereich von 80 bis 98 % berichtet.

**Abnahme** Für jeden Schwellenwert existiert eine Auswertung unmittelbar über und unter der Grenze. Die Prüfprofilrevision ist vor Auswertung eingefroren. Bei unzureichender Anregung bleibt die Freigabe offen oder wird auf dokumentierten Gültigkeitsbereich begrenzt.

Anwendungsfälle · [UC-0011](gesamt.md#UC-0011)

Entscheidungen · —

Abnahme · [AT-18](gesamt.md#AT-18)

Ursprung · [LRN-06](gesamt.md#LRN-06)

<a id="LRN-07"></a>

#### LRN-07 · Driftreaktion und Modellrollback

*Zielvertrag · PLN · Güteüberwachung im Betrieb*

[Quelle](../../../docs/anforderungen/fachbereiche/pln.md) · SRC-0001 · S · [Kapitel 19](#kapitel-19) · [Nachweise](nachweismatrix.md#LRN-07)

Drifterkennung vergleicht rollierende Fehler und Bias mit dem freigegebenen Referenzbereich. Wiederholte Überschreitung führt zuerst zu größerer Unsicherheit und Diagnose, dann gegebenenfalls FALLBACK. Modellrollback auf den letzten gültigen Stand muss ohne Verlust von Programmen möglich sein.

**Abnahme** Wiederholte Fehler-/Bias-Grenzüberschreitung erhöht Unsicherheit und löst Diagnose aus. Bei weiterem Verlust des gültigen Bereichs ist FALLBACK möglich. Modellrollback ändert keine Programme.

Anwendungsfälle · [UC-0011](gesamt.md#UC-0011)

Entscheidungen · —

Abnahme · [AT-18](gesamt.md#AT-18)

<a id="LRN-08"></a>

#### LRN-08 · Reproduzierbare Modellstände

*Zielvertrag · PLN · Modellversionierung und Konfigurationsgeneration*

[Quelle](../../../docs/anforderungen/fachbereiche/pln.md) · SRC-0001 · S · [Kapitel 19](#kapitel-19) · [Nachweise](nachweismatrix.md#LRN-08)

Modellversionen enthalten Parameter, Struktur, Datenfenster, Softwareversion, Startwert/Seed, Metriken und Freigabegrund. Mindestens die letzten zehn freigegebenen Versionen werden aufbewahrt. Nutzeränderungen an Sensoroffsets, Kreisen oder Raumnutzung erzeugen eine neue Konfigurationsgeneration.

**Abnahme** Ein gespeicherter Stand enthält Struktur, Parameter, Datenfenster, Software, Seed, Güte und Freigabegrund. Mindestens zehn freigegebene Stände bleiben abrufbar. Änderung eines Sensors, Kreises oder der Raumnutzung erzeugt eine neue Konfigurationsgeneration.

Anwendungsfälle · [UC-0011](gesamt.md#UC-0011)

Entscheidungen · —

Abnahme · [AT-18](gesamt.md#AT-18)

<a id="MPC-01"></a>

#### MPC-01 · Planungshorizont und feine Simulation

*Zielvertrag · PLN · Vorausschauende Stellplanung*

[Quelle](../../../docs/anforderungen/fachbereiche/pln.md) · SRC-0001 · S · [Kapitel 20](#kapitel-20) · [Nachweise](nachweismatrix.md#MPC-01)

Die Regelung sagt Wärmezustand und Raumprogramme über standardmäßig 48 Stunden voraus. Der Horizont ist parametrierbar. Stellplanung verwendet die konfigurierte Pumpenperiode, Standard 30 Minuten. Simulation löst Ventilbewegungen, Lüftung und Schaltflanken zeitlich feiner auf.

Das historische Profil erlaubt Planungshorizonte von 24 bis 72 h.

**Abnahme** Standardhorizont beträgt 48 h. Alternativen im zulässigen Bereich werden übernommen. Impulse folgen dem Periodenraster, Simulation zeichnet Ventil-, Fenster- und Pumpenereignisse feiner auf.

Anwendungsfälle · [UC-0012](gesamt.md#UC-0012)

Entscheidungen · —

Abnahme · [AT-19](gesamt.md#AT-19)

<a id="MPC-02"></a>

#### MPC-02 · Frist- und Ereignisplanung

*Zielvertrag · PLN · Neuplanung bei Ziel- und Messänderung*

[Quelle](../../../docs/anforderungen/fachbereiche/pln.md) · SRC-0001 · S · [Kapitel 20](#kapitel-20) · [Nachweise](nachweismatrix.md#MPC-02)

Neuplanung erfolgt spätestens alle fünf Minuten sowie nach Programmwechsel, Fensterereignis, relevanter Vorlaufänderung oder Störung. Die laufende hydraulische Sequenz bleibt bis zu einer zulässigen Übergangsstelle bindend. Sicherheitsreaktionen warten nicht auf eine Optimierung.

**Abnahme** Bei unveränderten Daten beträgt der Planungsabstand höchstens 300 s. Jedes genannte Ereignis triggert Planung. Eine aktive Sequenz wechselt an der zulässigen Grenze, ein Sicherheitsereignis greift sofort ein.

Anwendungsfälle · [UC-0012](gesamt.md#UC-0012)

Entscheidungen · —

Abnahme · [AT-19](gesamt.md#AT-19)

<a id="MPC-03"></a>

#### MPC-03 · Lexikografische Planungsprioritäten

*Zielvertrag · PLN · Komfort, Sicherheit und Kosten*

[Quelle](../../../docs/anforderungen/fachbereiche/pln.md) · SRC-0001 · U · [Kapitel 20](#kapitel-20) · [Nachweise](nachweismatrix.md#MPC-03)

Prioritäten: physische Zulässigkeit und Vermeidung weiterer oberer Grenzverletzung, Mindestkomfort zum Nutzungsbeginn, fristgerechte Annäherung an T_nom, anschließend wenig Überschwingen, geringer Energiebezug und Schaltaufwand. Nominalziel und maximale Erholungszeit dürfen nicht durch Energiegewichte bedeutungslos werden. Ausnahmen: Lüftung und geplantes Auslaufen nach Kapitel 38–39.

Nach Einhaltung der vorrangigen Bedingungen bewertet der Referenzansatz $J=\sum_k(w_E\widehat E_k+w_N\sum_i(T_{i,k}-T^{nom}_{i,k})^2+w_S N_{switch,k}+w_R R_k)$. $\widehat E_k$ bezeichnet kalibrierte Energie oder einen ausdrücklich angegebenen Proxy, $N_{switch,k}$ die Schaltzahl und $R_k$ das Unsicherheits- oder Risikomaß. Oberhalb von Nominal kommt ein parametrierbarer asymmetrischer Strafterm hinzu. Die Gewichte werden einheitengerecht skaliert und im Abnahmeprofil dokumentiert.

**Abnahme** Günstigere Energie- oder Schaltkosten dürfen eine Sicherheits-, Obergrenzen-, Mindestkomfort- oder Nominalanforderung nicht verdrängen. Gewichte, Risikoanteil und Überschwingterm sind aus dem Abnahmeprofil nachvollziehbar.

Anwendungsfälle · [UC-0012](gesamt.md#UC-0012)

Entscheidungen · —

Abnahme · [AT-19](gesamt.md#AT-19)

<a id="MPC-04"></a>

#### MPC-04 · Einseitiger Komfortschlupf

*Zielvertrag · PLN · Planfreigabe bei unerreichbaren Zielen*

[Quelle](../../../docs/anforderungen/fachbereiche/pln.md) · SRC-0001 · S · [Kapitel 20](#kapitel-20) · [Nachweise](nachweismatrix.md#MPC-04)

Untere Komfortverletzungen dürfen bei Unerreichbarkeit mit Schlupf ausgewiesen werden. Planbare Überschreitungen von T_max durch zusätzliche Heizenergie sind unzulässig. Bereits bestehende oder unvermeidbare externe/Übergangsüberschreitungen werden gesondert behandelt, nie als Optimierungsfreigabe für weitere Überschwinger (Kapitel 38).

**Abnahme** Ein zu schwacher Wärmeeintrag darf einen expliziten unteren Schlupf melden. Jede heizungsbedingt vermeidbare Überschreitung des Maximums verwirft den Plan. Externer Überschwinger wird gesondert behandelt.

Anwendungsfälle · [UC-0012](gesamt.md#UC-0012)

Entscheidungen · —

Abnahme · [AT-09](gesamt.md#AT-09) · [AT-19](gesamt.md#AT-19)

<a id="MPC-05"></a>

#### MPC-05 · Nominalhalten und Ende höherer Abschnitte

*Zielvertrag · PLN · Energieoptimierung im Komfortband*

[Quelle](../../../docs/anforderungen/fachbereiche/pln.md) · SRC-0001 · U · [Kapitel 20](#kapitel-20) · [Nachweise](nachweismatrix.md#MPC-05)

T_nom ist das reguläre Regelziel. Vorgaben für Frist und Toleranz machen angemessene Zielerreichung prüfbar. Energie wird innerhalb dieser Vorgaben minimiert. Vor einem bekannten niedrigeren Folgeabschnitt ist vorausschauendes Auslaufen bis T_min zulässig, ohne am Abschnittsende erneut auf T_nom aufzuladen.

**Abnahme** Bei regulärem Halten gelten Toleranz und Frist des Nominalziels. Vor einem bekannten niedrigeren Abschnitt erzeugt erlaubtes Auslaufen bis zum Minimum keinen künstlichen Aufladeauftrag zum Ende.

Anwendungsfälle · [UC-0012](gesamt.md#UC-0012)

Entscheidungen · —

Abnahme · [AT-19](gesamt.md#AT-19) · [AT-27](gesamt.md#AT-27)

<a id="MPC-06"></a>

#### MPC-06 · Restwärme am Planungshorizont

*Zielvertrag · PLN · Bewertung thermischer Endzustände*

[Quelle](../../../docs/anforderungen/fachbereiche/pln.md) · SRC-0001 · S · [Kapitel 20](#kapitel-20) · [Nachweise](nachweismatrix.md#MPC-06)

Die Optimierung berücksichtigt Endzustände der Wärmespeicher. Ein am Horizontende leergekühlter Boden darf nicht allein als Einsparung gelten. Ein Terminalziel beziehungsweise eine Kostenabschätzung für den anschließenden Programmverlauf verhindert systematische Verschiebung von Wärmebedarf aus dem Horizont.

**Abnahme** Ein kürzer scheinbar sparsamer Plan mit leergekühltem Speicher wird gegen den Bedarf nach dem Horizont bewertet. Der Vergleich weist Terminalzustand oder Folgekosten aus.

Anwendungsfälle · [UC-0012](gesamt.md#UC-0012)

Entscheidungen · —

Abnahme · [AT-19](gesamt.md#AT-19)

<a id="MPC-07"></a>

#### MPC-07 · Robuste Obergrenzenprüfung

*Zielvertrag · PLN · Nachwärme, Störungen und Vorgriff*

[Quelle](../../../docs/anforderungen/fachbereiche/pln.md) · SRC-0001 · S · [Kapitel 20](#kapitel-20) · [Nachweise](nachweismatrix.md#MPC-07)

Obere Grenzen werden mit Nachwärme und konservativen Parameter-/Störszenarien geprüft, bei Lüftungsvorgriff immer auch im Szenario ohne Lüften. Nur innerhalb dieser Prüfung zulässige Impulse werden freigegeben. Reale Fremdwärme und Modellfehler können dennoch Überschreitungen bewirken. Das System muss reagieren und darf keine physikalisch unmögliche Garantie ausweisen.

**Abnahme** Ein Kandidat muss inklusive Nachwärme und konservativen Störszenarien zulässig sein. Für Lüftungsvorgriff gilt dies auch ohne tatsächliche Öffnung. Ein injizierter Fremdwärmeüberschwinger unterdrückt zusätzlichen Wärmeeintrag.

Anwendungsfälle · [UC-0012](gesamt.md#UC-0012)

Entscheidungen · —

Abnahme · [AT-19](gesamt.md#AT-19) · [AT-26](gesamt.md#AT-26) · [AT-32](gesamt.md#AT-32)

<a id="MPC-08"></a>

#### MPC-08 · Manueller Vorlauf und begründete Hinweise

*Zielvertrag · PLN · Grenzen der Mischeransteuerung*

[Quelle](../../../docs/anforderungen/fachbereiche/pln.md) · SRC-0001 · S · [Kapitel 20](#kapitel-20) · [Nachweise](nachweismatrix.md#MPC-08)

Die Vorlauftemperatur wird nicht automatisch verstellt. Der Dienst darf einen begründeten Hinweis zur manuellen Anpassung ausgeben, aber keinen nicht vorhandenen Mischeraktor ansprechen. Bei zu geringer Vorlauftemperatur wird fehlende Heizfähigkeit gemeldet.

**Abnahme** Zu niedriger manueller Vorlauf ergibt eine Meldung fehlender Heizfähigkeit oder einen begründeten manuellen Hinweis. Es wird kein Mischerbefehl erzeugt.

Anwendungsfälle · [UC-0012](gesamt.md#UC-0012)

Entscheidungen · —

Abnahme · [AT-19](gesamt.md#AT-19)

<a id="OPT-01"></a>

#### OPT-01 · Zulässiger Plan bei Zeitlimit

*Zielvertrag · PLN · Planersuche und lokaler Rückfall*

[Quelle](../../../docs/anforderungen/fachbereiche/pln.md) · SRC-0001 · S · [Kapitel 21](#kapitel-21) · [Nachweise](nachweismatrix.md#OPT-01)

Der Planer MUSS einen zulässigen Plan auch bei Optimierungszeitlimit liefern können. Ausgangspunkt ist der zuletzt gültige Plan oder der interne Fallbackplan. Ein nicht zulässiges Zwischenergebnis wird niemals an die Aktoren weitergegeben.

Der eigenständig testbare Kern stellt die Funktionen estimate, forecast, fit, evaluate, optimize, validate_plan und explain für Schätzung, Prognose, Training, Güteprüfung, Optimierung, Validierung und Begründung bereit. Ungültige Eingaben, fehlende Daten und Solverfehler liefern typisierte Ergebnisse. Stellplan und Begründung enthalten erwartete Temperaturverläufe, Kreisfreigaben, angeforderte sowie ausführbare Pumpenlaufzeit und Grundcodes.

**Abnahme** Beim Zeitlimit wird ein weiterhin validierter gespeicherter Plan oder ein zulässiger Rückfallplan verwendet. Ein künstlich unzulässiger Suchzwischenstand gelangt nicht zur Aktorsteuerung. Der HA-freie Schnittstellentest prüft alle sieben Kernfunktionen und typisierte Fehler aus Konfiguration, fehlenden Daten und Solver.

Anwendungsfälle · [UC-0012](gesamt.md#UC-0012)

Entscheidungen · —

Abnahme · [AT-20](gesamt.md#AT-20)

<a id="OPT-02"></a>

#### OPT-02 · Begrenzte Kandidatensuche

*Zielvertrag · PLN · Hydraulische Kreismengen und Laufzeiten*

[Quelle](../../../docs/anforderungen/fachbereiche/pln.md) · SRC-0001 · S · [Kapitel 21](#kapitel-21) · [Nachweise](nachweismatrix.md#OPT-02)

Referenzlösung ist eine begrenzte Suche über hydraulisch zulässige Kreismengen mit anschließender Optimierung der Pumpenlaufzeiten. Kandidaten enthalten mindestens bisherige Gruppe, dringendste Räume, zulässige Vereinigungen und Pumpen-Aus. Eine vollständige Enumeration aller 2ⁿ Kombinationen ist nicht erforderlich.

**Abnahme** Die Suche berücksichtigt in einem Aufbau mit mehreren zulässigen Gruppen Vorgruppe, dringende Räume, zulässige Vereinigungen und Pumpen-Aus. Für jeden Kandidaten wird Laufzeit optimiert.

Anwendungsfälle · [UC-0012](gesamt.md#UC-0012)

Entscheidungen · —

Abnahme · [AT-20](gesamt.md#AT-20)

<a id="OPT-03"></a>

#### OPT-03 · Nachsimulation binärer Befehle

*Zielvertrag · PLN · Umwandlung kontinuierlicher Laufzeiten*

[Quelle](../../../docs/anforderungen/fachbereiche/pln.md) · SRC-0001 · S · [Kapitel 21](#kapitel-21) · [Nachweise](nachweismatrix.md#OPT-03)

Für jede Kandidatenfolge simuliert der Dienst Ventilverzögerungen, gemeinsame Pumpenimpulse und Wärmebilanz. Kontinuierliche Laufzeiten werden auf ausführbare Sekunden und Mindestlaufzeiten abgebildet, danach wird der resultierende binäre Plan erneut simuliert. Eine optimierte Durchschnittsleistung allein ist kein ausführbarer Plan.

**Abnahme** Nach Rundung auf ausführbare Sekunden und Mindestlaufzeiten wird der tatsächlich binäre Plan mit Ventil-, Pumpen- und Wärmebilanz erneut simuliert. Ein nur als Durchschnittsleistung definierter Kandidat wird abgewiesen.

Anwendungsfälle · [UC-0012](gesamt.md#UC-0012)

Entscheidungen · —

Abnahme · [AT-20](gesamt.md#AT-20) · [AT-37](gesamt.md#AT-37)

<a id="OPT-04"></a>

#### OPT-04 · Nachvollziehbare Solverausführung

*Zielvertrag · PLN · Optionale gemischt-ganzzahlige Optimierung*

[Quelle](../../../docs/anforderungen/fachbereiche/pln.md) · SRC-0001 · S · [Kapitel 21](#kapitel-21) · [Nachweise](nachweismatrix.md#OPT-04)

Eine Erweiterung auf gemischt-ganzzahlige Optimierung ist zulässig, wenn Laufzeit und Reproduzierbarkeit nachgewiesen sind. Solvername, Version, Einstellungen, Abbruchgrund und gegebenenfalls Optimalitätslücke werden protokolliert. Das Produkt behauptet ohne Nachweis kein globales Optimum.

**Abnahme** Ein Solverlauf dokumentiert Name, Version, Einstellungen, Laufzeit, Abbruchgrund und gegebenenfalls Optimalitätslücke. Wiederholung auf identischem Stand reproduziert die Lösung innerhalb der dokumentierten Kriterien.

Anwendungsfälle · [UC-0012](gesamt.md#UC-0012)

Entscheidungen · —

Abnahme · [AT-20](gesamt.md#AT-20)

<a id="OPT-05"></a>

#### OPT-05 · Kurzfristig ausführbare Sequenz

*Zielvertrag · PLN · Vorschau mehrerer Pumpenperioden*

[Quelle](../../../docs/anforderungen/fachbereiche/pln.md) · SRC-0001 · S · [Kapitel 21](#kapitel-21) · [Nachweise](nachweismatrix.md#OPT-05)

Der kurzfristige Plan umfasst die aktuelle und mindestens zwei folgende Perioden. Nur die nächste zulässige Sequenz wird ausgeführt. Fernere Horizontabschnitte können gröber oder als aggregierte Bedarfe geplant werden, sofern die Freigabe erneut die genaue Ausführung simuliert.

**Abnahme** Der detaillierte Plan umfasst aktuelle und zwei folgende Perioden. Nur die nächste zulässige Sequenz wird freigegeben. Ein grober Fernplan wird vor Freigabe präzise nachsimuliert.

Anwendungsfälle · [UC-0012](gesamt.md#UC-0012)

Entscheidungen · —

Abnahme · [AT-20](gesamt.md#AT-20)

<a id="OPT-06"></a>

#### OPT-06 · Deterministische Auswahl bei Gleichstand

*Zielvertrag · PLN · Reproduzierbare Plansuche*

[Quelle](../../../docs/anforderungen/fachbereiche/pln.md) · SRC-0001 · S · [Kapitel 21](#kapitel-21) · [Nachweise](nachweismatrix.md#OPT-06)

Bei gleicher Güte wird deterministisch entschieden: geringerer Schaltaufwand, dann geringere Pumpenlaufzeit, dann stabile interne ID-Reihenfolge. Wiederholte Planung mit unveränderten Daten soll keine unnötig wechselnden Ventilgruppen erzeugen.

**Abnahme** Bei gleichwertigen Kandidaten entscheiden nacheinander weniger Schaltungen, kürzere Pumpenlaufzeit und stabile ID-Reihenfolge. Identische Eingaben liefern die gleiche Gruppe.

Anwendungsfälle · [UC-0012](gesamt.md#UC-0012)

Entscheidungen · —

Abnahme · [AT-20](gesamt.md#AT-20) · [AT-37](gesamt.md#AT-37)

<a id="OPT-07"></a>

#### OPT-07 · Unabhängige lokale Pumpentimer

*Zielvertrag · PLN · Lern- und Dienstabsturz*

[Quelle](../../../docs/anforderungen/fachbereiche/pln.md) · SRC-0001 · S · [Kapitel 21](#kapitel-21) · [Nachweise](nachweismatrix.md#OPT-07)

Ein abgestürzter Lernprozess darf keinen laufenden Pumpentimer verändern. Der sicherheitsrelevante Ablauf bleibt in der Integration. Dienstneustarts benötigen eine neue Sitzungskennung und können keine alten Pläne nachreichen.

**Abnahme** Ein abgebrochener Lernprozess ändert den aktiven Timer nicht. Der neu gestartete Dienst verwendet eine neue Sitzungskennung. Aufträge der alten Sitzung werden verworfen.

Anwendungsfälle · [UC-0009](gesamt.md#UC-0009) · [UC-0012](gesamt.md#UC-0012)

Entscheidungen · [ADR-0006](gesamt.md#ADR-0006)

Abnahme · [AT-20](gesamt.md#AT-20)

<a id="ENE-01"></a>

#### ENE-01 · Messgrenzen und Energiekennzeichnung

*Zielvertrag · PLN · Thermische Energieflüsse*

[Quelle](../../../docs/anforderungen/fachbereiche/pln.md) · SRC-0001 · S · [Kapitel 23](#kapitel-23) · [Nachweise](nachweismatrix.md#ENE-01)

Energiedaten enthalten measurement_boundary, source, unit, measured_or_estimated und uncertainty. Wärmeaufnahme eines Kreises, Wärmeabgabe an einen Raum und bezogene Energie der Anlage werden getrennt geführt. Wärmeübertragung in oder aus Nachbarbereichen darf ohne Messung nicht als nachgewiesene Gebäudeeinsparung bilanziert werden.

**Abnahme** Beispieldaten weisen Kreisaufnahme, Raumabgabe und bezogene Energie getrennt mit Quelle, Einheit, Messgrenze und Unsicherheit aus. Unbekannte Nachbarwärme zählt nicht als nachgewiesene Einsparung.

Anwendungsfälle · [UC-0006](gesamt.md#UC-0006) · [UC-0013](gesamt.md#UC-0013)

Entscheidungen · —

Abnahme · [AT-14](gesamt.md#AT-14) · [AT-22](gesamt.md#AT-22)

<a id="ENE-02"></a>

#### ENE-02 · Manuelle Zählerstände und Rücksetzungen

*Zielvertrag · PLN · Kumulative Wärmemessung*

[Quelle](../../../docs/anforderungen/fachbereiche/pln.md) · SRC-0001 · S · [Kapitel 23](#kapitel-23) · [Nachweise](nachweismatrix.md#ENE-02)

Manuelle Wärmezählerstände werden mit timestamp, cumulative_energy_kwh, display_resolution und optional Ablesefoto/Notiz eingegeben. Zählerwechsel und Rücksetzungen sind explizite Ereignisse. Negative Differenzen werden nicht automatisch als negative Heizenergie verwendet.

**Abnahme** Ablesungen enthalten Zeit, kumulative kWh und Auflösung. Optionale Notiz oder Foto bleibt zugeordnet. Ein Zählerwechsel wird separat markiert und negative Differenz nicht als Wärmeverbrauch verbucht.

Anwendungsfälle · [UC-0013](gesamt.md#UC-0013)

Entscheidungen · —

Abnahme · [AT-22](gesamt.md#AT-22)

<a id="ENE-03"></a>

#### ENE-03 · Kalibrierung auf gleicher Messgrenze

*Zielvertrag · PLN · Energieabgleich über Ableseintervalle*

[Quelle](../../../docs/anforderungen/fachbereiche/pln.md) · SRC-0001 · S · [Kapitel 23](#kapitel-23) · [Nachweise](nachweismatrix.md#ENE-03)

Ein Zählerintervall kalibriert die integrierte geschätzte Energie innerhalb derselben Messgrenze. Lange Ableseintervalle erlauben die Prüfung der Gesamtsumme, aber keine sichere Zuordnung zu einzelnen Stunden oder Räumen. Seltene Momentanleistungen werden nicht als dauerhafte Leistung behandelt.

**Abnahme** Integrierte Modellenergie wird mit kumulierter Messenergie derselben Grenze verglichen. Ein langes Intervall liefert keine bestätigten Stunden- oder Raumwerte und einzelne Momentanwerte werden nicht fortgeschrieben.

Anwendungsfälle · [UC-0013](gesamt.md#UC-0013)

Entscheidungen · —

Abnahme · [AT-22](gesamt.md#AT-22)

<a id="ENE-04"></a>

#### ENE-04 · Primär- und Sekundärmessung

*Zielvertrag · PLN · Wärmezähler an hydraulisch getrennter Anlage*

[Quelle](../../../docs/anforderungen/fachbereiche/pln.md) · SRC-0001 · S · [Kapitel 23](#kapitel-23) · [Nachweise](nachweismatrix.md#ENE-04)

Die Messgrenze des Wärmezählers ist vor der Energiebilanz zu prüfen. Bei einem vor einem Mischer angeordneten Wärmezähler steht gemessener Primärdurchfluss für den Primärkreis. Für den sekundären Flächenheizkreis ist ein eigener Durchflussnachweis oder ein gekennzeichnetes Modell erforderlich. Weitere mitgemessene Verbraucher werden erfasst oder als Bilanzstörung markiert.

**Abnahme** Bei vor dem Mischer sitzendem Wärmezähler wird der Primärdurchfluss nicht für den sekundären Flächenheizkreis verwendet. Mitgemessene Einzelverbraucher werden erfasst oder als Bilanzstörung markiert.

Anwendungsfälle · [UC-0013](gesamt.md#UC-0013)

Entscheidungen · —

Abnahme · [AT-22](gesamt.md#AT-22)

<a id="ENE-05"></a>

#### ENE-05 · Benannter Wärmeeintrags-Proxy

*Zielvertrag · PLN · Planung ohne absolute Energieskala*

[Quelle](../../../docs/anforderungen/fachbereiche/pln.md) · SRC-0001 · S · [Kapitel 23](#kapitel-23) · [Nachweise](nachweismatrix.md#ENE-05)

Ohne belastbaren Energiemaßstab optimiert der Dienst einen explizit benannten Wärmeeintrags-Proxy unter Komfortbedingungen. Er darf Pumpenlaufzeit oder Ventilöffnungsdauer nicht als gemessene kWh beschriften. Der Optimierungserfolg wird zunächst über Komfort, Überheizung und Prognosegüte beurteilt.

**Abnahme** Ohne Energieanker sind Pumpen- und Ventillaufzeit oder thermische Stellwirkung ausdrücklich als Proxy ausgewiesen. Der Bericht zeigt Komfort, Überheizung und Prognosegüte ohne angeblich gemessene kWh.

Anwendungsfälle · [UC-0013](gesamt.md#UC-0013)

Entscheidungen · —

Abnahme · [AT-22](gesamt.md#AT-22) · [AT-32](gesamt.md#AT-32)

<a id="ENE-06"></a>

#### ENE-06 · Getrennte elektrische Pumpenenergie

*Zielvertrag · PLN · Berichte über Wärme und Strom*

[Quelle](../../../docs/anforderungen/fachbereiche/pln.md) · SRC-0001 · S · [Kapitel 23](#kapitel-23) · [Nachweise](nachweismatrix.md#ENE-06)

Pumpenstrom kann bei Messung als zusätzliche kWh oder als Kostenanteil einbezogen werden. Fehlt die Messung, sind geschätzte Pumpenleistung und deren Herkunft auszuweisen. Thermische und elektrische Energie werden in Berichten getrennt angezeigt.

**Abnahme** Mit Strommessung erscheinen elektrische kWh getrennt von thermischen kWh. Ohne Messung ist jede Leistungsschätzung mit Herkunft gekennzeichnet, alternativ bleibt die Laufzeit als Ersatz.

Anwendungsfälle · [UC-0013](gesamt.md#UC-0013)

Entscheidungen · —

Abnahme · [AT-22](gesamt.md#AT-22) · [AT-37](gesamt.md#AT-37)

<a id="ENE-07"></a>

#### ENE-07 · Vergleich realer Einsparungen

*Zielvertrag · PLN · Vergleich über gemessene Betriebsintervalle*

[Quelle](../../../docs/anforderungen/fachbereiche/pln.md) · SRC-0001 · S · [Kapitel 23](#kapitel-23) · [Nachweise](nachweismatrix.md#ENE-07)

Ein Einsparvergleich verwendet gemessene Zählerintervalle, vergleichbare Nutzung, Wetter und Anfangs-/Endzustände der thermischen Speicher. Abwechselnde längere Betriebsblöcke oder ein dokumentiertes Vergleichsmodell sind zulässig. Ein einzelner Heiztag oder ein Modellrücktest belegt keine reale Einsparung.

**Abnahme** Auswertung vergleichbarer Zählerintervalle berücksichtigt Nutzung, Wetter und Speicherzustände. Vergleichsmethode ist dokumentiert. Ein Einzelheiztag oder reiner Rücktest führt nicht zur Einsparfreigabe.

Anwendungsfälle · [UC-0013](gesamt.md#UC-0013)

Entscheidungen · —

Abnahme · [AT-22](gesamt.md#AT-22)

<a id="ENE-08"></a>

#### ENE-08 · Energiebericht mit Unsicherheit

*Zielvertrag · PLN · Ergebnis realer Vergleichsmessungen*

[Quelle](../../../docs/anforderungen/fachbereiche/pln.md) · SRC-0001 · S · [Kapitel 23](#kapitel-23) · [Nachweise](nachweismatrix.md#ENE-08)

Berichte enthalten Zeitraum, Komfortgradstunden, Energiequelle, Datenlücken, Wetterkorrektur, Fremdwärmeereignisse und Unsicherheit. Ohne ausreichende Messung lautet das Ergebnis nicht nachgewiesen. Eine Prozentzahl wird nicht aus einer bloßen Stellzeitreduktion erzeugt.

**Abnahme** Der Bericht nennt Zeitraum, Gradstunden, Energiequelle, Lücken, Wetterkorrektur, Fremdwärme und Unsicherheit. Ohne ausreichende Messung ist die Einsparung nicht nachgewiesen und es entsteht keine Einsparquote.

Anwendungsfälle · [UC-0013](gesamt.md#UC-0013)

Entscheidungen · —

Abnahme · [AT-22](gesamt.md#AT-22)

<a id="ANT-01"></a>

#### ANT-01 · Prognose gemeinsamer Fensterereignisse

*Zielvertrag · PLN · Lokales Musterlernen*

[Quelle](../../../docs/anforderungen/fachbereiche/pln.md) · SRC-0001 · U · [Kapitel 41](#kapitel-41) · [Nachweise](nachweismatrix.md#ANT-01)

Das lokale Lernsystem schätzt Öffnungswahrscheinlichkeit, Dauerverteilung und gemeinsam betroffene Räume für konfigurierbare Zeitfenster, Standard 15 Minuten. Merkmale: zyklische Uhrzeit, Wochentag, CO₂-Wert und -Anstieg, Feuchte, Präsenz und Wetter soweit vorhanden. Bestätigte Fensterereignisse sind Zielwerte. Empfehlungen und ignorierte Hinweise gelten nicht als Öffnung.

**Abnahme** Für konfiguriertes Fenster von standardmäßig 15 min entstehen Öffnungswahrscheinlichkeit, Dauerverteilung und betroffene Räume. Ein ignorierter Hinweis wirkt nicht wie eine bestätigte Öffnung. Fehlende optionale Merkmale verhindern keine Baseline.

Anwendungsfälle · [UC-0006](gesamt.md#UC-0006)

Entscheidungen · —

Abnahme · [AT-32](gesamt.md#AT-32)

<a id="ANT-02"></a>

#### ANT-02 · Mindestdaten und kalibrierte Kandidaten

*Zielvertrag · PLN · Vom passiven Muster zur aktiven Planung*

[Quelle](../../../docs/anforderungen/fachbereiche/pln.md) · SRC-0001 · S · [Kapitel 41](#kapitel-41) · [Nachweise](nachweismatrix.md#ANT-02)

Zunächst dient eine geglättete Häufigkeit nach Zeit/Wochentag als Baseline. Ein regularisiertes logistisches Ereignismodell oder gleichwertiges kalibrierbares Verfahren darf es ersetzen. Dauer wird als Verteilung modelliert. Startprofil für aktiven Vorgriff: mindestens 28 Tage, zehn brauchbare Episoden und zeitlich getrennte Validierung. Vorher ist ausschließlich passive Prognose zulässig. Schwellwerte sind Parameter.

**Abnahme** Unter 28 Tagen oder zehn brauchbaren Episoden bleibt aktiver Vorgriff gesperrt. Bei erfüllter Datenbasis erfolgt zeitlich getrennte Validierung einer kalibrierbaren Methode gegen die geglättete Zeitbaseline.

Anwendungsfälle · [UC-0006](gesamt.md#UC-0006)

Entscheidungen · —

Abnahme · [AT-32](gesamt.md#AT-32)

<a id="ANT-03"></a>

#### ANT-03 · Chronologische Güteprüfung und Drift

*Zielvertrag · PLN · Freigabe der Ereignisprognose*

[Quelle](../../../docs/anforderungen/fachbereiche/pln.md) · SRC-0001 · S · [Kapitel 41](#kapitel-41) · [Nachweise](nachweismatrix.md#ANT-03)

Prüfung erfolgt chronologisch ohne Zukunftsinformation, mit Brier-Score und Kalibrierung der Ereigniswahrscheinlichkeit, Dauerfehler sowie Vergleich zur Zeitbaseline. Unbekannte Routinen, Urlaub, Datenlücken oder Drift erhöhen Unsicherheit und verringern den aktiven Vorgriff bis auf null. Ein neues Modell wird nur nach bestandenem Kandidatenvergleich übernommen.

**Abnahme** Der Prüfbericht enthält Brier-Score, Kalibrierung, Dauerfehler und Zeitbaseline. Ein Routinewechsel oder unbrauchbare Daten verbreitern Unsicherheit und können aktiven Vorgriff auf null reduzieren.

Anwendungsfälle · [UC-0006](gesamt.md#UC-0006)

Entscheidungen · —

Abnahme · [AT-32](gesamt.md#AT-32)

<a id="ANT-04"></a>

#### ANT-04 · Obergrenze vorgezogener Wärme

*Zielvertrag · PLN · Lüftungsvorgriff und Energieanker*

[Quelle](../../../docs/anforderungen/fachbereiche/pln.md) · SRC-0001 · S · [Kapitel 41](#kapitel-41) · [Nachweise](nachweismatrix.md#ANT-04)

Erwarteter Zusatzverlust ist p(Ereignis)·E(Verlust|Ereignis). Vorzeitiger Wärmeeintrag darf höchstens anticipation_fraction × confidence × erwarteter Verlust sein. Standard anticipation_fraction = 0,2, confidence zwischen 0 und 1. Diese Grenze ist ein Budget, keine Verpflichtung zu heizen. Ohne kalibrierte Energieskala werden nur normalisierte thermische Zustände/Temperaturwirkungen optimiert, keine scheinbar gemessenen Wh ausgegeben.

**Abnahme** Zusatzwärme bleibt höchstens bei p mal konditionalem Verlust mal 0,2 mal Konfidenz im Standardprofil. Ohne Energieanker werden nur normierte Temperaturwirkungen genutzt. Ungünstige Kandidaten können trotz Budget verworfen werden.

Anwendungsfälle · [UC-0006](gesamt.md#UC-0006)

Entscheidungen · [ADR-0004](gesamt.md#ADR-0004)

Abnahme · [AT-32](gesamt.md#AT-32)

<a id="ANT-05"></a>

#### ANT-05 · Obergrenze auch ohne Lüftung

*Zielvertrag · PLN · Vorgriffsvalidierung*

[Quelle](../../../docs/anforderungen/fachbereiche/pln.md) · SRC-0001 · S · [Kapitel 41](#kapitel-41) · [Nachweise](nachweismatrix.md#ANT-05)

Jeder Vorgriff muss auch im Szenario ohne tatsächliches Lüften unter T_max bleiben und darf weder Nominalwert noch Offsets erhöhen. Der Optimierer darf stattdessen bestehende Heizenergie zeitlich verschieben oder nach später verschieben, wenn dies weniger Verlust verursacht. Nicht eingetretene Ereignisse erzeugen keine nachzuholende Energieschuld. Während Kurzlüftung ist zusätzlicher ereignisbedingter Ausgleich nach VNT-02 weiterhin gesperrt.

**Abnahme** Die Simulation ohne Öffnung hält T_max. Weder Nominalwert noch Offsets steigen durch Vorgriff. Eine ausbleibende Öffnung erzeugt keine nachzuholende Heizschuld und Kurzlüftung keinen Ausgleichsimpuls.

Anwendungsfälle · [UC-0006](gesamt.md#UC-0006)

Entscheidungen · —

Abnahme · [AT-32](gesamt.md#AT-32)

<a id="ANT-06"></a>

#### ANT-06 · Raumübergreifende Ereignisse und Nutzerkontrolle

*Zielvertrag · PLN · Prognose im Raumgraphen*

[Quelle](../../../docs/anforderungen/fachbereiche/pln.md) · SRC-0001 · S · [Kapitel 41](#kapitel-41) · [Nachweise](nachweismatrix.md#ANT-06)

Gemeinsame Öffnungen werden als Szenario über den Raumgraphen gerechnet. Dieselbe Energie darf nicht mehrfach pro Raum als Außenverlust verbucht werden. Eine Vorhersage startet keinen realen Fenstertimer und keine reale Absenkung. Nutzer können Musterlernen und aktiven Vorgriff separat deaktivieren. Oberfläche zeigt Wahrscheinlichkeit, erwartete Dauer, Unsicherheit und tatsächlich begründete Planänderung.

**Abnahme** Ein gemeinsames Ereignis belastet die Außenenergiebilanz nur einmal. Vorhersage löst keinen echten Timer aus. Musterlernen und Vorgriff können getrennt ausgeschaltet werden. Die UI nennt Wahrscheinlichkeit, Dauer, Unsicherheit und begründete Planänderung.

Anwendungsfälle · [UC-0006](gesamt.md#UC-0006)

Entscheidungen · —

Abnahme · [AT-21](gesamt.md#AT-21) · [AT-32](gesamt.md#AT-32)

### Sicherheit und lokale Betriebszustände


<a id="SAFE-01"></a>

#### SAFE-01 · Erforderliches Sicherheitsprofil

*Zielvertrag · SAFE · Aktive Übernahme*

[Quelle](../../../docs/anforderungen/fachbereiche/safe.md) · SRC-0001 · S · [Kapitel 11](#kapitel-11) · [Nachweise](nachweismatrix.md#SAFE-01)

Vor aktiver Übernahme benötigt die Anlage ein Profil für Vorlauf-/Belagsgrenzen, Interlock, Pumpenbetrieb einschließlich erlaubtem Nullförderbetrieb, Aktor-Ausfallzustände und HA-Ausfallstrategie. Modell-, Komfort- und Softwareparameter erhalten Ersatzwerte nach Kapitel 42. Nicht ableitbare physische Grenzwerte werden nicht erfunden.

**Abnahme** Vor Übernahme jeden Profilbestandteil einzeln entfernen. Fehlende nicht ableitbare physische Grenzen blockieren die betroffene Freigabe und werden nicht aus Modell-Defaults ergänzt.

Anwendungsfälle · [UC-0009](gesamt.md#UC-0009)

Entscheidungen · [ADR-0008](gesamt.md#ADR-0008)

Abnahme · [AT-07](gesamt.md#AT-07) · [AT-10](gesamt.md#AT-10) · [AT-16](gesamt.md#AT-16)

<a id="SAFE-02"></a>

#### SAFE-02 · Vorrang physischer Grenzen

*Zielvertrag · SAFE · Komfort, Optimierung und Lernversuche*

[Quelle](../../../docs/anforderungen/fachbereiche/safe.md) · SRC-0001 · S · [Kapitel 11](#kapitel-11) · [Nachweise](nachweismatrix.md#SAFE-02)

Physische Grenzwerte haben Vorrang vor Komfort, Nominaltemperatur, Energiesparen und Lernexperimenten. Die Werte werden nicht aus bisherigen Maximalmessungen oder der früheren Mischereinstellung abgeleitet. Betrieb oberhalb eines Grenzwerts wird nicht durch einen Modellvorteil gerechtfertigt.

**Abnahme** Simulierte Grenzverletzung bleibt für Komfort-, Lern- und Energiesparanforderungen gesperrt. Vorher gemessener Maximalwert oder alte Mischereinstellung wird nicht zum Sicherheitsgrenzwert.

Anwendungsfälle · [UC-0009](gesamt.md#UC-0009)

Entscheidungen · —

Abnahme · [AT-10](gesamt.md#AT-10)

<a id="SAFE-03"></a>

#### SAFE-03 · Belaggrenze und qualifizierter Vorlauf

*Zielvertrag · SAFE · Flächenheizung ohne Oberflächenfühler*

[Quelle](../../../docs/anforderungen/fachbereiche/safe.md) · SRC-0001 · S · [Kapitel 11](#kapitel-11) · [Nachweise](nachweismatrix.md#SAFE-03)

Die Software darf eine zulässige Bodenoberflächentemperatur nicht allein durch einen unvalidierten geschätzten Bodenzustand garantieren. Ohne Oberflächenfühler muss das Anlagenprofil eine unabhängig begrenzte Vorlauftemperatur und die dazu geprüfte Belagverträglichkeit enthalten. Das Modell liefert zusätzlich Warnungen.

**Abnahme** Mit latentem Bodenzustand allein ist die Übernahme gesperrt. Für ein Profil ohne Fühler sind unabhängige Vorlaufbegrenzung und geprüfte Belagverträglichkeit erforderlich. Eine Modellwarnung bleibt als Schätzung markiert.

Anwendungsfälle · [UC-0009](gesamt.md#UC-0009)

Entscheidungen · —

Abnahme · [AT-10](gesamt.md#AT-10)

<a id="SAFE-04"></a>

#### SAFE-04 · Abschaltung und Verriegelung

*Gruppe · SAFE · Übertemperatur und Hardware-Interlock*

[Quelle](../../../docs/anforderungen/fachbereiche/safe.md) · SRC-0001 · S · [Kapitel 11](#kapitel-11) · [Nachweise](nachweismatrix.md#SAFE-04)

Die Verpflichtungen sind in REQ-SAFE-0100, REQ-SAFE-0101 einzeln beschrieben.

**Abnahme** Die Einzelabnahmen von REQ-SAFE-0100, REQ-SAFE-0101 sind erforderlich.

Anwendungsfälle · [UC-0009](gesamt.md#UC-0009)

Entscheidungen · —

Abnahme · [AT-10](gesamt.md#AT-10) · [AT-25](gesamt.md#AT-25)

Teilregeln · [REQ-SAFE-0100](gesamt.md#REQ-SAFE-0100) · [REQ-SAFE-0101](gesamt.md#REQ-SAFE-0101)

<a id="REQ-SAFE-0100"></a>

#### REQ-SAFE-0100 · Unmittelbarer Abschaltauftrag

*Zielvertrag · SAFE · Übertemperatur und Hardware-Interlock*

[Quelle](../../../docs/anforderungen/fachbereiche/safe.md) · SRC-0001 · S · [Kapitel 11](#kapitel-11) · [Nachweise](nachweismatrix.md#REQ-SAFE-0100)

Gemessene Übertemperatur oder aktiver Hardware-Interlock muss die Integration unmittelbar zu einem Pumpen-Aus-Auftrag und zur Sperre weiterer Heizanforderungen veranlassen.

**Abnahme** Injektion beider Ereignisse löst jeweils Pumpen-Aus und Sperre aus. NFR-02 beschreibt die messbare Lasttestfrist.

Anwendungsfälle · [UC-0009](gesamt.md#UC-0009)

Entscheidungen · —

Abnahme · [AT-10](gesamt.md#AT-10) · [AT-25](gesamt.md#AT-25)

Ursprung · [SAFE-04](gesamt.md#SAFE-04)

<a id="REQ-SAFE-0101"></a>

#### REQ-SAFE-0101 · Verriegelung und Wiederfreigabe

*Zielvertrag · SAFE · Übertemperatur und Hardware-Interlock*

[Quelle](../../../docs/anforderungen/fachbereiche/safe.md) · SRC-0001 · S · [Kapitel 11](#kapitel-11) · [Nachweise](nachweismatrix.md#REQ-SAFE-0101)

Ein Abschaltereignis aus Übertemperatur oder Interlock wird verriegelt. Eine Wiederfreigabe setzt das erfüllte Rücksetzkriterium voraus. Automatische Wiederfreigabe ist nur mit einer expliziten Anlagenprofilfreigabe zulässig.

**Abnahme** Ohne erfülltes Rücksetzkriterium bleibt die Anlage gesperrt. Nach erfülltem Kriterium erfolgt im Standardfall manuelle Wiederfreigabe und nur beim entsprechend konfigurierten Testprofil automatische Rückkehr.

Anwendungsfälle · [UC-0009](gesamt.md#UC-0009)

Entscheidungen · —

Abnahme · [AT-10](gesamt.md#AT-10) · [AT-25](gesamt.md#AT-25)

Ursprung · [SAFE-04](gesamt.md#SAFE-04)

<a id="SAFE-05"></a>

#### SAFE-05 · Ausfall kritischer Messungen

*Zielvertrag · SAFE · Aktorsperre nach Frist*

[Quelle](../../../docs/anforderungen/fachbereiche/safe.md) · SRC-0001 · S · [Kapitel 11](#kapitel-11) · [Nachweise](nachweismatrix.md#SAFE-05)

Eine fehlende kritische Messung führt nach der standortspezifischen Ausfallzeit zur Sperre der davon abhängigen Aktoren. Eine unabhängige, qualifizierte Ersatzmessung kann übernehmen. Der zuletzt gemessene Wert darf nicht zeitlich unbegrenzt eine Pumpenfreigabe rechtfertigen.

**Abnahme** Nach Überschreiten der hinterlegten Ausfallzeit sperrt die Integration abhängige Aktoren. Eine unabhängige qualifizierte Ersatzmessung erhält die Freigabe, ein alter Messwert allein genügt nicht.

Anwendungsfälle · [UC-0009](gesamt.md#UC-0009)

Entscheidungen · —

Abnahme · [AT-10](gesamt.md#AT-10) · [AT-11](gesamt.md#AT-11)

<a id="SAFE-06"></a>

#### SAFE-06 · Frostschutz innerhalb der Verriegelungen

*Zielvertrag · SAFE · Priorisierte Schutzanforderung*

[Quelle](../../../docs/anforderungen/fachbereiche/safe.md) · SRC-0001 · S · [Kapitel 11](#kapitel-11) · [Nachweise](nachweismatrix.md#SAFE-06)

Ein Frostschutzbedarf darf als priorisierte Anforderung konfiguriert werden, bleibt aber unter allen Anlagenverriegelungen. Bei nicht sicher ausführbarer Frostschutzanforderung wird gewarnt. Ein Softwaredienst ohne funktionierende Aktoren und Sensoren garantiert keinen Frostschutz.

**Abnahme** Eine Frostschutzanforderung wird bei erfüllten Voraussetzungen priorisiert. Bei aktiver Verriegelung bleibt sie unausgeführt und eine Warnung erscheint.

Anwendungsfälle · [UC-0009](gesamt.md#UC-0009)

Entscheidungen · —

Abnahme · [AT-10](gesamt.md#AT-10)

<a id="SAFE-07"></a>

#### SAFE-07 · Durchfluss bis zum bestätigten Pumpenstillstand

*Zielvertrag · SAFE · Misslungene Pumpenabschaltung*

[Quelle](../../../docs/anforderungen/fachbereiche/safe.md) · SRC-0001 · S · [Kapitel 11](#kapitel-11) · [Nachweise](nachweismatrix.md#SAFE-07)

Bei nicht bestätigtem Pumpen-Aus bleiben die nach Anlagenprofil erforderlichen Durchflusswege offen. Die Vorgabe, nicht gegen geschlossene Ventile zu arbeiten, gilt nur für Profile ohne erlaubten Nullförderbetrieb. Störungen und notwendige Eingriffe werden in beiden Fällen angezeigt.

**Abnahme** Ohne Pumpen-Aus-Bestätigung hält ein durchflusspflichtiges Profil erforderliche Ventile offen. Beide Profilvarianten melden Störung und notwendige Maßnahme.

Anwendungsfälle · [UC-0009](gesamt.md#UC-0009)

Entscheidungen · —

Abnahme · [AT-10](gesamt.md#AT-10)

<a id="SAFE-08"></a>

#### SAFE-08 · Ausfallstrategie für unbeaufsichtigte interne PWM

*Zielvertrag · SAFE · Lokaler Watchdog und Hardwareprüfung*

[Quelle](../../../docs/anforderungen/fachbereiche/safe.md) · SRC-0001 · S · [Kapitel 11](#kapitel-11) · [Nachweise](nachweismatrix.md#SAFE-08)

Ein lokaler Hardware-Watchdog oder eine gleichwertig qualifizierte Ausfallstrategie MUSS für unbeaufsichtigten INTERNAL_PWM-Betrieb vorliegen. Er bringt die Anlage bei ausbleibender Steuerung in den geprüften Zustand. Ein periodisch gesendeter Sollwert ist ohne Timeoutfunktion kein Watchdog.

**Abnahme** Bei unterbrochener Steuerverbindung erreicht die Hardware innerhalb ihrer qualifizierten Frist den geprüften Zustand. Ein Sollwert ohne Timeout reicht für die Freigabe nicht aus.

Anwendungsfälle · [UC-0009](gesamt.md#UC-0009) · [UC-0015](gesamt.md#UC-0015)

Entscheidungen · [ADR-0008](gesamt.md#ADR-0008)

Abnahme · [AT-10](gesamt.md#AT-10)

<a id="RUN-01"></a>

#### RUN-01 · Sicherer Neustart der Ablaufsteuerung

*Zielvertrag · SAFE · Integrationsneustart während eines Impulses*

[Quelle](../../../docs/anforderungen/fachbereiche/safe.md) · SRC-0001 · S · [Kapitel 12](#kapitel-12) · [Nachweise](nachweismatrix.md#RUN-01)

Nach Neustart werden alte Pumpenimpulse niemals blind fortgesetzt. Die Integration fordert zunächst den qualifizierten sicheren Zustand an, liest aktuelle Signale, verwirft abgelaufene Pläne und beginnt erst nach Zustandsabgleich eine neue Sequenz.

**Abnahme** Mit aktivem Altimpuls und abgelaufenem Plan startet die Integration im qualifizierten sicheren Zustand, liest aktuelle Signale und plant erst nach Zustandsabgleich neu.

Anwendungsfälle · [UC-0009](gesamt.md#UC-0009)

Entscheidungen · —

Abnahme · [AT-11](gesamt.md#AT-11)

<a id="RUN-02"></a>

#### RUN-02 · Annahmefrist und Ausführungslease

*Zielvertrag · SAFE · Lokale Ausführung befristeter Pläne*

[Quelle](../../../docs/anforderungen/fachbereiche/safe.md) · SRC-0001 · S · [Kapitel 12](#kapitel-12) · [Nachweise](nachweismatrix.md#RUN-02)

Die Annahmegültigkeit eines Plans ist parametrierbar, Standard zehn Minuten. Seine lokale Ausführung endet spätestens am Ende der angenommenen Periode oder bei execution_lease_s, Standard 1800 s. Ohne neuen Plan folgt an der nächsten zulässigen Grenze FALLBACK. Die Lease begrenzt auch sehr lange PWM-Perioden. Kritische Störungen unterbrechen sofort.

**Abnahme** Ein 601 s nach Erzeugung angebotener Altplan wird beim Standard abgewiesen. Auch bei einer 3600-s-Periode endet die Standard-Ausführung spätestens nach 1800 s. Ohne neuen Plan folgt am zulässigen Übergang FALLBACK. Eine kritische Störung unterbricht früher.

Anwendungsfälle · [UC-0009](gesamt.md#UC-0009)

Entscheidungen · —

Abnahme · [AT-08](gesamt.md#AT-08) · [AT-11](gesamt.md#AT-11) · [AT-20](gesamt.md#AT-20)

<a id="RUN-03"></a>

#### RUN-03 · Begrenzte Nominalregelung bei Rückfall

*Zielvertrag · SAFE · FALLBACK*

[Quelle](../../../docs/anforderungen/fachbereiche/safe.md) · SRC-0001 · S · [Kapitel 12](#kapitel-12) · [Nachweise](nachweismatrix.md#RUN-03)

FALLBACK ist eine begrenzte Hystereseregelung um den Nominalwert mit Trend-/Nachwärmeabschaltung vor T_max. Lüftungszustände, relative Offsets und Auslaufphasen gelten auch hier. Energieeinsparung darf nicht dauerhaft T_min als Regelziel verwenden. Anlagenprofil und maximale Pulsdauer begrenzen die Ausführung. Fehlende Modellgüte wird angezeigt.

**Abnahme** Bei Dienstverlust regelt die Integration mit Hysterese um Nominal und schaltet vor vorhergesagter Obergrenze ab. Relative Offsets, Lüftung, Auslauf und maximale Pulsdauer bleiben wirksam. Die fehlende Modellgüte wird angezeigt.

Anwendungsfälle · [UC-0009](gesamt.md#UC-0009)

Entscheidungen · —

Abnahme · [AT-11](gesamt.md#AT-11) · [AT-26](gesamt.md#AT-26) · [AT-28](gesamt.md#AT-28)

<a id="RUN-04"></a>

#### RUN-04 · Rückfall bei fehlender Raumtemperatur

*Zielvertrag · SAFE · Zonenweise Eingangsverfügbarkeit*

[Quelle](../../../docs/anforderungen/fachbereiche/safe.md) · SRC-0001 · S · [Kapitel 12](#kapitel-12) · [Nachweise](nachweismatrix.md#RUN-04)

Ohne brauchbare Raumtemperatur ist kein normaler Raum-Fallback zulässig. Betroffene Kreise werden gesperrt oder dem vorab konfigurierten begrenzten Referenzzonenbetrieb zugeordnet. Gesunde Räume dürfen nur bei weiterhin erfüllten gemeinsamen Hydraulikbedingungen weiterlaufen.

**Abnahme** Ohne Temperatur bleibt normaler Fallback für den betroffenen Kreis gesperrt. Nur ein vorbereiteter begrenzter Referenzbetrieb kann übernehmen. Gesunde Räume laufen weiter, wenn ihre gemeinsame Hydraulik geprüft bleibt.

Anwendungsfälle · [UC-0009](gesamt.md#UC-0009)

Entscheidungen · —

Abnahme · [AT-11](gesamt.md#AT-11)

<a id="RUN-05"></a>

#### RUN-05 · Teilweiser Ausfall optionaler Eingänge

*Zielvertrag · SAFE · Wetter, Präsenz und Luftqualität*

[Quelle](../../../docs/anforderungen/fachbereiche/safe.md) · SRC-0001 · S · [Kapitel 12](#kapitel-12) · [Nachweise](nachweismatrix.md#RUN-05)

Fehlende Wetterprognose führt zur Persistenzprognose mit größerer Unsicherheit, fehlende Präsenz oder Luftqualität deaktiviert nur die abhängige Funktion. Ein fehlender Luftqualitätssensor darf die Temperaturregelung nicht pauschal abschalten.

**Abnahme** Fehlendes Wetter erzeugt eine Persistenzprognose mit breiterem Band. Ausfall von Präsenz oder Luftqualität deaktiviert lediglich die zugehörigen Funktionen.

Anwendungsfälle · [UC-0009](gesamt.md#UC-0009)

Entscheidungen · —

Abnahme · [AT-11](gesamt.md#AT-11)

<a id="RUN-06"></a>

#### RUN-06 · Protokollierte Zustandsübergänge

*Gruppe · SAFE · Lokale Zustandsmaschine und Wiederfreigabe*

[Quelle](../../../docs/anforderungen/fachbereiche/safe.md) · SRC-0001 · S · [Kapitel 12](#kapitel-12) · [Nachweise](nachweismatrix.md#RUN-06)

Die Verpflichtungen sind in REQ-SAFE-0102, REQ-SAFE-0103 einzeln beschrieben.

**Abnahme** Die Einzelabnahmen von REQ-SAFE-0102, REQ-SAFE-0103 sind erforderlich.

Anwendungsfälle · [UC-0009](gesamt.md#UC-0009)

Entscheidungen · —

Abnahme · [AT-11](gesamt.md#AT-11)

Teilregeln · [REQ-SAFE-0102](gesamt.md#REQ-SAFE-0102) · [REQ-SAFE-0103](gesamt.md#REQ-SAFE-0103)

<a id="REQ-SAFE-0102"></a>

#### REQ-SAFE-0102 · Protokollierte Zustandsübergänge

*Zielvertrag · SAFE · Lokale Zustandsmaschine und Wiederfreigabe*

[Quelle](../../../docs/anforderungen/fachbereiche/safe.md) · SRC-0001 · S · [Kapitel 12](#kapitel-12) · [Nachweise](nachweismatrix.md#REQ-SAFE-0102)

Für jeden Zustand und jeden Übergang sind `reason_code`, Zeitpunkt und betroffene Objekte nachvollziehbar. Eine dokumentierte Rücksetzprüfung ist nach FAULT erforderlich. Netzwerkverfügbarkeit reaktiviert keine früheren Aktoraufträge.

**Abnahme** Prüfe alle drei Angaben bei einer Zustandsabfrage ohne Wechsel und beim Übergang in FAULT. Stelle danach die Verbindung wieder her und prüfe Protokoll, anhaltende Sperre und Rücksetzprüfung.

Anwendungsfälle · [UC-0009](gesamt.md#UC-0009)

Entscheidungen · —

Abnahme · [AT-11](gesamt.md#AT-11)

Ursprung · [RUN-06](gesamt.md#RUN-06)

<a id="REQ-SAFE-0103"></a>

#### REQ-SAFE-0103 · Semantik der Betriebszustände

*Zielvertrag · SAFE · Lokale Zustandsmaschine und Wiederfreigabe*

[Quelle](../../../docs/anforderungen/fachbereiche/safe.md) · SRC-0001 · S · [Kapitel 12](#kapitel-12) · [Nachweise](nachweismatrix.md#REQ-SAFE-0103)

SETUP bearbeitet unvollständige Einrichtung ohne automatische Stellbefehle. OBSERVE liefert Daten, Prognosen und Modellvergleich ohne Schreibrecht. READY meldet bestandene Übernahmevoraussetzungen. CONTROL führt gültige Pläne aus. FALLBACK nutzt bei fehlender Modell- oder Optimiererfreigabe die lokale begrenzte Regelung. FAULT führt die geprüfte Abschaltsequenz aus. MANUAL begrenzt zeitlich die Bedienung unter denselben Anlagenlimits. OFF sperrt normale Heizung und kennzeichnet separat konfigurierten Frostschutz.

**Abnahme** Eine Übergangsmatrix deckt für jeden Zustand Eintritt, Schreib-/Ablaufbefugnis und Sperre bei ungültigen Voraussetzungen mit simulierter Uhr ab.

Anwendungsfälle · [UC-0009](gesamt.md#UC-0009)

Entscheidungen · —

Abnahme · [AT-11](gesamt.md#AT-11)

Ursprung · [RUN-06](gesamt.md#RUN-06)

<a id="NFR-02"></a>

#### NFR-02 · Reaktion unter Nebenlast

*Zielvertrag · SAFE · Integrationsprozess und lokales Sicherheitsereignis*

[Quelle](../../../docs/anforderungen/fachbereiche/safe.md) · SRC-0001 · S · [Kapitel 26](#kapitel-26) · [Nachweise](nachweismatrix.md#NFR-02)

Die Integration darf den HA-Ereignisablauf nicht durch Training, große History-Abfragen oder blockierende Datei-/Netzoperationen blockieren. Reaktionen auf lokal empfangene Sicherheitsereignisse müssen im Lasttest innerhalb von zwei Sekunden den Abschaltauftrag auslösen. Zusätzliche Hardwarelatenz wird getrennt gemessen.

**Abnahme** Bei gleichzeitigem Training und History-Import wird innerhalb von 2 s nach Empfang eines Sicherheitsereignisses der Abschaltauftrag ausgelöst. Die zusätzliche Hardwarelatenz wird separat ausgewiesen.

Anwendungsfälle · [UC-0014](gesamt.md#UC-0014)

Entscheidungen · —

Abnahme · [AT-10](gesamt.md#AT-10) · [AT-25](gesamt.md#AT-25)

<a id="NFR-08"></a>

#### NFR-08 · Getrennte Simulation und Realausführung

*Zielvertrag · SAFE · Testumgebung und Aktorschnittstellen*

[Quelle](../../../docs/anforderungen/fachbereiche/safe.md) · SRC-0001 · S · [Kapitel 26](#kapitel-26) · [Nachweise](nachweismatrix.md#NFR-08)

Sicherheitsrelevante Zustandsmaschine, Zeitpläne und Aktoradapter müssen deterministisch mit simulierter Uhr testbar sein. Simulation, History-Replay und realer Aktorbetrieb sind technisch getrennt. Tests dürfen keine produktiven HA-Aktoren adressieren.

Prüfnachweise enthalten in maschinenlesbarer Form Testversion, Konfigurationshash, Softwareversion, tatsächliche und erwartete Ergebnisse, Eingaben und Dauer. Vor-Ort-Nachweise zu Polarität, Sicherheitsabschaltung, Durchfluss und Energiebilanz verwenden elektrische, hydraulische oder Wärmemessung entsprechend der jeweiligen Messgrenze. Simulierte Tests können diese Inbetriebnahmenachweise ergänzen.

**Abnahme** Zustandsmaschine, Zeitpläne und Adapter bestehen wiederholbare Tests mit simulierter Uhr. Simulation und Replay können keine produktiven HA-Aktoren ansprechen. Der Prüfbericht enthält die genannten Nachweisfelder, und die Vor-Ort-Hardwarefreigabe hat eigene Messwerte.

Anwendungsfälle · [UC-0014](gesamt.md#UC-0014)

Entscheidungen · —

Abnahme · [AT-12](gesamt.md#AT-12) · [AT-25](gesamt.md#AT-25)

### System und Konfiguration


<a id="SYS-01"></a>

#### SYS-01 · Anlagenneutrale Konfiguration

*Gruppe · SYS · Gebäudemodell und Installation*

[Quelle](../../../docs/anforderungen/fachbereiche/sys.md) · SRC-0001 · U · [Kapitel 1](#kapitel-1) · [Nachweise](nachweismatrix.md#SYS-01)

Die Verpflichtungen sind in REQ-SYS-0100, REQ-SYS-0101 einzeln beschrieben.

**Abnahme** Die Einzelabnahmen von REQ-SYS-0100, REQ-SYS-0101 sind erforderlich.

Anwendungsfälle · [UC-0001](gesamt.md#UC-0001)

Entscheidungen · —

Abnahme · [AT-01](gesamt.md#AT-01)

Teilregeln · [REQ-SYS-0100](gesamt.md#REQ-SYS-0100) · [REQ-SYS-0101](gesamt.md#REQ-SYS-0101)

<a id="REQ-SYS-0100"></a>

#### REQ-SYS-0100 · Konfiguration statt fest eingebauter Anlagenstruktur

*Zielvertrag · SYS · Gebäudemodell und Installation*

[Quelle](../../../docs/anforderungen/fachbereiche/sys.md) · SRC-0001 · U · [Kapitel 1](#kapitel-1) · [Nachweise](nachweismatrix.md#REQ-SYS-0100)

Räume, Sensorhersteller, Kreisanzahlen, Rohrlängen und Zeitpläne müssen ohne Änderung des Produktcodes konfigurierbar sein.

**Abnahme** Zwei Anlagen mit abweichenden Werten in allen fünf Kategorien laufen mit identischem Produktcode.

Anwendungsfälle · [UC-0001](gesamt.md#UC-0001)

Entscheidungen · —

Abnahme · [AT-01](gesamt.md#AT-01)

Ursprung · [SYS-01](gesamt.md#SYS-01)

<a id="REQ-SYS-0101"></a>

#### REQ-SYS-0101 · Versionierte Gebäudeparameter

*Zielvertrag · SYS · Gebäudemodell und Installation*

[Quelle](../../../docs/anforderungen/fachbereiche/sys.md) · SRC-0001 · U · [Kapitel 1](#kapitel-1) · [Nachweise](nachweismatrix.md#REQ-SYS-0101)

Gebäudeparameter werden in einer versionierten Anlagenkonfiguration gespeichert.

**Abnahme** Der exportierte Parameterstand enthält die zugehörige Konfigurationsversion und lässt sich mit ihr wieder laden.

Anwendungsfälle · [UC-0001](gesamt.md#UC-0001)

Entscheidungen · —

Abnahme · [AT-01](gesamt.md#AT-01)

Ursprung · [SYS-01](gesamt.md#SYS-01)

<a id="SYS-02"></a>

#### SYS-02 · Eigenständige Pumpengruppe

*Zielvertrag · SYS · Anlageninstanz*

[Quelle](../../../docs/anforderungen/fachbereiche/sys.md) · SRC-0001 · S · [Kapitel 1](#kapitel-1) · [Nachweise](nachweismatrix.md#SYS-02)

Eine Anlageninstanz besitzt genau eine gemeinsam geschaltete Umwälzpumpe und eine gemeinsame, manuell eingestellte Vorlauftemperatur. Mehrere physisch unabhängige Pumpengruppen dürfen als unabhängige Instanzen betrieben werden. Eine gemeinsame Optimierung dieser Gruppen ist eine spätere Erweiterung.

**Abnahme** Zwei physisch getrennte Pumpengruppen werden als zwei Instanzen geladen. Jede Instanz bindet genau eine Pumpe und einen gemeinsamen manuellen Vorlauf, und ihre Planung greift auf keine Aktoren der anderen zu.

Anwendungsfälle · [UC-0001](gesamt.md#UC-0001)

Entscheidungen · —

Abnahme · [AT-01](gesamt.md#AT-01)

<a id="SYS-03"></a>

#### SYS-03 · Unterstützte Wärmeabgabe

*Zielvertrag · SYS · Wassergeführte Anlage*

[Quelle](../../../docs/anforderungen/fachbereiche/sys.md) · SRC-0001 · S · [Kapitel 1](#kapitel-1) · [Nachweise](nachweismatrix.md#SYS-03)

Unterstützt werden wassergeführte Flächenheizungen und als optionaler Emittertyp wassergeführte Heizkörper unter derselben konfigurierten Hydraulik. Wärmeerzeuger, Fernwärmeübergabe, Mischerantrieb, Warmwasserbereitung, Kühlung und motorische Fenster werden nicht durch diesen Zielvertrag geregelt.

**Abnahme** Installationsprüfung akzeptiert Flächenheizung und einen optionalen Heizkörper innerhalb derselben konfigurierten Hydraulik. Für die ausgeschlossenen Anlagenteile entsteht kein Aktorauftrag.

Anwendungsfälle · [UC-0001](gesamt.md#UC-0001)

Entscheidungen · —

Abnahme · [AT-01](gesamt.md#AT-01)

<a id="SYS-04"></a>

#### SYS-04 · Referenzlast und Kapazitätsprüfung

*Zielvertrag · SYS · Dimensionierung größerer Anlagen*

[Quelle](../../../docs/anforderungen/fachbereiche/sys.md) · SRC-0001 · S · [Kapitel 1](#kapitel-1) · [Nachweise](nachweismatrix.md#SYS-04)

Die Raumzahl und Zahl der Programmpunkte dürfen keinen kleinen fachlichen Festwert haben. Die Referenzlast für die Softwareabnahme beträgt 30 Räume, 60 Kreise, 150 Fenster und insgesamt 500 relevante Entitäten. Größere Anlagen erhalten eine Ressourcenprüfung statt stiller Kürzung.

**Abnahme** 30 Räume, 60 Kreise, 150 Fenster und insgesamt 500 Entitäten bleiben vollständig konfiguriert. Eine größere Anlage löst eine Ressourcenprüfung aus und behält alle Einträge. Das Programm akzeptiert die in AT-04 verteilte Last.

Anwendungsfälle · [UC-0001](gesamt.md#UC-0001)

Entscheidungen · —

Abnahme · [AT-01](gesamt.md#AT-01) · [AT-25](gesamt.md#AT-25)

<a id="SYS-05"></a>

#### SYS-05 · Thermische Mehrraumwirkung eines Kreises

*Zielvertrag · SYS · Topologie und Zuordnungen*

[Quelle](../../../docs/anforderungen/fachbereiche/sys.md) · SRC-0001 · S · [Kapitel 1](#kapitel-1) · [Nachweise](nachweismatrix.md#SYS-05)

Aktive Heizkreise dürfen mehrere Räume thermisch beeinflussen. Physischer Heizkreis, primär versorgter Raum, durchlaufene Bodenbereiche und geregelte Komfortzone MÜSSEN getrennte Objekte beziehungsweise Beziehungen sein.

**Abnahme** Ein physischer Heizkreis mit einem primär versorgten Raum, Bodenabschnitten in weiteren Räumen und einer abweichenden Komfortzone lässt sich mit getrennten IDs und Beziehungen konfigurieren.

Anwendungsfälle · [UC-0001](gesamt.md#UC-0001) · [UC-0002](gesamt.md#UC-0002)

Entscheidungen · —

Abnahme · [AT-01](gesamt.md#AT-01)

<a id="SYS-06"></a>

#### SYS-06 · Temperaturmessung pro Regelzone

*Zielvertrag · SYS · Fähigkeitsfreigabe je Zone*

[Quelle](../../../docs/anforderungen/fachbereiche/sys.md) · SRC-0001 · S · [Kapitel 1](#kapitel-1) · [Nachweise](nachweismatrix.md#SYS-06)

Eine optimierte Temperaturregelung benötigt je eigenständig geregelter Zone mindestens eine brauchbare Raumtemperaturmessung. Das kombinierte Luftqualitätsgerät ist optional. Ohne Raumtemperatur sind nur Beobachtung oder ein ausdrücklich konfigurierter, begrenzter Mitlaufbetrieb mit einer gemessenen Referenzzone zulässig.

**Abnahme** Eine gemessene Zone ist ohne Luftqualitätsgerät regelbar. Bei fehlender brauchbarer Temperatur erlaubt der Fähigkeitsstatus nur Beobachtung oder den vorab begrenzten Referenzbetrieb.

Anwendungsfälle · [UC-0001](gesamt.md#UC-0001)

Entscheidungen · —

Abnahme · [AT-01](gesamt.md#AT-01)

<a id="ARC-01"></a>

#### ARC-01 · Getrennter Modellkern und Rechendienst

*Zielvertrag · SYS · Komponentengrenzen und Bereitstellung*

[Quelle](../../../docs/anforderungen/fachbereiche/sys.md) · SRC-0001 · S · [Kapitel 2](#kapitel-2) · [Nachweise](nachweismatrix.md#ARC-01)

Die Lieferung MUSS aus einer HA-Integration, einem eigenständig testbaren Python-Modellkern und einem lokalen Rechendienst bestehen. Der Dienst wird als Home-Assistant-App für HA OS und als OCI-Container bereitgestellt. Die Integration enthält keinen rechenintensiven Lernprozess.

**Abnahme** Modellkerntests laufen außerhalb von Home Assistant. App und OCI-Container starten lokal. Der Lernlauf führt keine rechenintensive Arbeit im Integrationsprozess aus.

Anwendungsfälle · [UC-0001](gesamt.md#UC-0001) · [UC-0014](gesamt.md#UC-0014)

Entscheidungen · [ADR-0006](gesamt.md#ADR-0006)

Abnahme · [AT-12](gesamt.md#AT-12) · [AT-25](gesamt.md#AT-25)

<a id="ARC-02"></a>

#### ARC-02 · Exklusive Befehlsausgabe und Planprüfung

*Gruppe · SYS · Integration und lokaler Dienst*

[Quelle](../../../docs/anforderungen/fachbereiche/sys.md) · SRC-0001 · S · [Kapitel 2](#kapitel-2) · [Nachweise](nachweismatrix.md#ARC-02)

Die Verpflichtungen sind in REQ-SYS-0102, REQ-SYS-0103 einzeln beschrieben.

**Abnahme** Die Einzelabnahmen von REQ-SYS-0102, REQ-SYS-0103 sind erforderlich.

Anwendungsfälle · [UC-0008](gesamt.md#UC-0008)

Entscheidungen · [ADR-0001](gesamt.md#ADR-0001) · [ADR-0006](gesamt.md#ADR-0006)

Abnahme · [AT-12](gesamt.md#AT-12) · [AT-23](gesamt.md#AT-23)

Teilregeln · [REQ-SYS-0102](gesamt.md#REQ-SYS-0102) · [REQ-SYS-0103](gesamt.md#REQ-SYS-0103)

<a id="REQ-SYS-0102"></a>

#### REQ-SYS-0102 · Aktorbefehle nur aus der Integration

*Zielvertrag · SYS · Integration und lokaler Dienst*

[Quelle](../../../docs/anforderungen/fachbereiche/sys.md) · SRC-0001 · S · [Kapitel 2](#kapitel-2) · [Nachweise](nachweismatrix.md#REQ-SYS-0102)

Die Home-Assistant-Integration ist die ausschließliche Schreibinstanz für Aktoren. Der Rechendienst gibt nur befristete Planabsichten aus.

**Abnahme** Dienstausgabe enthält ausschließlich Planabsichten. Der reale Aktoradapter erhält Schreibaufträge nur von der Integration.

Anwendungsfälle · [UC-0008](gesamt.md#UC-0008)

Entscheidungen · [ADR-0001](gesamt.md#ADR-0001) · [ADR-0006](gesamt.md#ADR-0006)

Abnahme · [AT-12](gesamt.md#AT-12) · [AT-23](gesamt.md#AT-23)

Ursprung · [ARC-02](gesamt.md#ARC-02)

<a id="REQ-SYS-0103"></a>

#### REQ-SYS-0103 · Validierung jedes Stellplans

*Zielvertrag · SYS · Integration und lokaler Dienst*

[Quelle](../../../docs/anforderungen/fachbereiche/sys.md) · SRC-0001 · S · [Kapitel 2](#kapitel-2) · [Nachweise](nachweismatrix.md#REQ-SYS-0103)

Vor Annahme eines Plans prüft die Integration Identität, Zeitfenster, Konfigurationsversion, Anlagenlimits und hydraulische Zulässigkeit.

**Abnahme** Je eine absichtliche Verletzung dieser fünf Prüfbedingungen führt zur Ablehnung ohne Aktorauftrag.

Anwendungsfälle · [UC-0008](gesamt.md#UC-0008)

Entscheidungen · [ADR-0001](gesamt.md#ADR-0001) · [ADR-0006](gesamt.md#ADR-0006)

Abnahme · [AT-12](gesamt.md#AT-12) · [AT-23](gesamt.md#AT-23)

Ursprung · [ARC-02](gesamt.md#ARC-02)

<a id="ARC-03"></a>

#### ARC-03 · Ablösung der bisherigen Steuerung

*Zielvertrag · SYS · Umschaltung einer Anlage*

[Quelle](../../../docs/anforderungen/fachbereiche/sys.md) · SRC-0001 · U · [Kapitel 2](#kapitel-2) · [Nachweise](nachweismatrix.md#ARC-03)

Die frühere Heizungssteuerung wird bei der Umschaltung deaktiviert. Es gibt keinen automatischen Rücksprung zu ihr. Rückfallregelung und Prioritätenauflösung sind Bestandteile der neuen Steuerung. Eine vorhandene unabhängige Hardwareabschaltung bleibt wirksam.

**Abnahme** Die alte Automation wird bei Übernahme deaktiviert und bleibt bei Dienstausfall aus. Die Integration wechselt gemäß ihren Prioritäten in den vorgesehenen Rückfallzustand. Die unabhängige Hardwareabschaltung greift im Vor-Ort-Test weiter.

Anwendungsfälle · [UC-0009](gesamt.md#UC-0009) · [UC-0015](gesamt.md#UC-0015)

Entscheidungen · —

Abnahme · [AT-12](gesamt.md#AT-12)

<a id="ARC-04"></a>

#### ARC-04 · Geprüfte und exklusive Übernahme

*Zielvertrag · SYS · Inbetriebnahme und Instanzidentität*

[Quelle](../../../docs/anforderungen/fachbereiche/sys.md) · SRC-0001 · S · [Kapitel 2](#kapitel-2) · [Nachweise](nachweismatrix.md#ARC-04)

Schreibzugriff wird erst nach einem Inbetriebnahmetest aktiviert. Beobachtungsbetrieb vor der Umschaltung ist zulässig und schreibt keine Aktoren. Nach der Umschaltung verhindern ein exklusiver Instanzschlüssel und ein Aktorregister konkurrierende neue Instanzen.

**Abnahme** Aktorbeobachtung zeigt keine Schreibbefehle in OBSERVE oder vor bestandenem Inbetriebnahmetest. Eine zweite Instanz kann eine registrierte Aktorbindung nach Übernahme nicht übernehmen.

Anwendungsfälle · [UC-0009](gesamt.md#UC-0009) · [UC-0015](gesamt.md#UC-0015)

Entscheidungen · [ADR-0008](gesamt.md#ADR-0008)

Abnahme · [AT-12](gesamt.md#AT-12) · [AT-16](gesamt.md#AT-16)

<a id="ARC-05"></a>

#### ARC-05 · Konkurrierende Stellwertänderungen

*Zielvertrag · SYS · Lokale Aktorüberwachung*

[Quelle](../../../docs/anforderungen/fachbereiche/sys.md) · SRC-0001 · S · [Kapitel 2](#kapitel-2) · [Nachweise](nachweismatrix.md#ARC-05)

Externe Stellwertänderungen werden protokolliert und als Konflikt gemeldet. Die neue Software darf nicht unbegrenzt gegen eine andere Automation anschreiben. Nach drei widersprechenden Änderungen binnen 60 Sekunden wechselt die betroffene Pumpengruppe in FAULT (Störung).

**Abnahme** Drei widersprechende externe Änderungen in 60 s werden einzeln protokolliert. Die dritte versetzt die betroffene Pumpengruppe in FAULT und beendet das Gegenschreiben.

Anwendungsfälle · [UC-0008](gesamt.md#UC-0008)

Entscheidungen · —

Abnahme · [AT-12](gesamt.md#AT-12)

<a id="ARC-06"></a>

#### ARC-06 · Autarker Betrieb mit lokalem Dienst

*Zielvertrag · SYS · Lokale Kommunikationsgrenze*

[Quelle](../../../docs/anforderungen/fachbereiche/sys.md) · SRC-0001 · S · [Kapitel 2](#kapitel-2) · [Nachweise](nachweismatrix.md#ARC-06)

Modellkern und Rechendienst MÜSSEN lokal ohne Cloud-Konto, externes Sprachmodell oder Internetverbindung arbeiten. Wetterprognosen sind optional. Authentifizierung zwischen Dienst und Integration, API-Versionierung und Zeitlimits sind Pflicht.

**Abnahme** Mit getrenntem Internet funktionieren Kern und Dienst ohne Cloud-Konto und externes Sprachmodell. Unauthentifizierte, versionsfalsche und zu spät beantwortete Aufrufe werden separat abgefangen. Wetterausfall beeinträchtigt nur wetterspezifische Funktionen.

Anwendungsfälle · [UC-0011](gesamt.md#UC-0011) · [UC-0014](gesamt.md#UC-0014)

Entscheidungen · [ADR-0006](gesamt.md#ADR-0006)

Abnahme · [AT-12](gesamt.md#AT-12)

<a id="CFG-01"></a>

#### CFG-01 · Stabile IDs und Referenzen

*Gruppe · SYS · Konfigurationsimport und Umbenennung*

[Quelle](../../../docs/anforderungen/fachbereiche/sys.md) · SRC-0001 · S · [Kapitel 3](#kapitel-3) · [Nachweise](nachweismatrix.md#CFG-01)

Die Verpflichtungen sind in REQ-SYS-0104, REQ-SYS-0105, REQ-SYS-0106, REQ-SYS-0107 einzeln beschrieben.

**Abnahme** Die Einzelabnahmen von REQ-SYS-0104, REQ-SYS-0105, REQ-SYS-0106, REQ-SYS-0107 sind erforderlich.

Anwendungsfälle · [UC-0002](gesamt.md#UC-0002)

Entscheidungen · —

Abnahme · [AT-01](gesamt.md#AT-01)

Teilregeln · [REQ-SYS-0104](gesamt.md#REQ-SYS-0104) · [REQ-SYS-0105](gesamt.md#REQ-SYS-0105) · [REQ-SYS-0106](gesamt.md#REQ-SYS-0106) · [REQ-SYS-0107](gesamt.md#REQ-SYS-0107)

<a id="REQ-SYS-0104"></a>

#### REQ-SYS-0104 · Identität bei Umbenennung

*Zielvertrag · SYS · Konfigurationsimport und Umbenennung*

[Quelle](../../../docs/anforderungen/fachbereiche/sys.md) · SRC-0001 · S · [Kapitel 3](#kapitel-3) · [Nachweise](nachweismatrix.md#REQ-SYS-0104)

Interne IDs für Räume und Entitätsbindungen bleiben bei Umbenennung stabil.

**Abnahme** Neue Anzeigenamen ändern weder IDs noch die Kreis-, Programm- und Sensorverweise auf die umbenannten Objekte.

Anwendungsfälle · [UC-0002](gesamt.md#UC-0002)

Entscheidungen · —

Abnahme · [AT-01](gesamt.md#AT-01)

Ursprung · [CFG-01](gesamt.md#CFG-01)

<a id="REQ-SYS-0105"></a>

#### REQ-SYS-0105 · Validierte Referenzen und Aktorzuordnungen

*Zielvertrag · SYS · Konfigurationsimport und Umbenennung*

[Quelle](../../../docs/anforderungen/fachbereiche/sys.md) · SRC-0001 · S · [Kapitel 3](#kapitel-3) · [Nachweise](nachweismatrix.md#REQ-SYS-0105)

Die Konfiguration weist unbekannte Referenz-IDs, doppelte Aktorzuordnung und Zuordnung eines Heizkreises zu zwei Pumpengruppen zurück.

**Abnahme** Alle drei Fehlerfälle liefern getrennt je eine eindeutige Konfliktmeldung.

Anwendungsfälle · [UC-0002](gesamt.md#UC-0002)

Entscheidungen · —

Abnahme · [AT-01](gesamt.md#AT-01)

Ursprung · [CFG-01](gesamt.md#CFG-01)

<a id="REQ-SYS-0106"></a>

#### REQ-SYS-0106 · Topologieobjekte und Pflichtbeziehungen

*Zielvertrag · SYS · Konfigurationsimport und Umbenennung*

[Quelle](../../../docs/anforderungen/fachbereiche/sys.md) · SRC-0001 · S · [Kapitel 3](#kapitel-3) · [Nachweise](nachweismatrix.md#REQ-SYS-0106)

Die Installation führt ID, Schemaversion, Zeitzone, Einheiten, Raum- und Kreislisten, Raumkopplungen, Pumpengruppe, Messbindungen, Programme, Parameterprofile und Limits. Ein Raum enthält stabile ID, Anzeigename, Geometrie soweit bekannt, Komfortzone, Temperaturbindung oder Referenzzone, Fenster und Programmbindung. Eine Komfortzone enthält Raumzuordnung, Referenztemperatur oder Sensorfusion und aktive Komfortanforderungen.

**Abnahme** Export/Import erhält die benannten Objektbeziehungen, einschließlich offener Geometriedaten, eines Referenzraums und einer gemeinsam verwendeten Komfortzone.

Anwendungsfälle · [UC-0002](gesamt.md#UC-0002)

Entscheidungen · —

Abnahme · [AT-01](gesamt.md#AT-01)

Ursprung · [CFG-01](gesamt.md#CFG-01)

<a id="REQ-SYS-0107"></a>

#### REQ-SYS-0107 · Hydraulik und Sensorbindungen im Schema

*Zielvertrag · SYS · Konfigurationsimport und Umbenennung*

[Quelle](../../../docs/anforderungen/fachbereiche/sys.md) · SRC-0001 · S · [Kapitel 3](#kapitel-3) · [Nachweise](nachweismatrix.md#REQ-SYS-0107)

Ein Kreis führt Ventil, primären Raum, Emittertyp, optionale Vor-/Rücklaufbindung, Rohrsegmente und Aktorprofil. Ein Rohrsegment enthält Kreis, Raum oder unbeobachteten Bereich, bekannte Länge in m und Reihenfolge sowie Unsicherheit. Die Pumpengruppe enthält Modus, Kreis- und Pumpenbindung, period_s, manuellen Vorlauf, optionale Vorlaufmessung und Sicherheitsprofil. Eine Sensorbindung enthält Entitäts-ID, Messgröße, Quelleneinheit, Umrechnung, Messort, Frische und Kalibrierung.

**Abnahme** Ein Schema-Rundlauf erhält die Beziehungen und lässt unbekannte Länge, Messung und Reihenfolge offen, ohne die restliche Topologie zu verlieren.

Anwendungsfälle · [UC-0002](gesamt.md#UC-0002)

Entscheidungen · —

Abnahme · [AT-01](gesamt.md#AT-01)

Ursprung · [CFG-01](gesamt.md#CFG-01)

<a id="CFG-02"></a>

#### CFG-02 · Gemeinsam geschaltete Heizkreise

*Zielvertrag · SYS · Zuordnung logischer Ventilausgänge*

[Quelle](../../../docs/anforderungen/fachbereiche/sys.md) · SRC-0001 · S · [Kapitel 3](#kapitel-3) · [Nachweise](nachweismatrix.md#CFG-02)

Jeder Kreis hat genau einen logisch ansteuerbaren Ventilausgang. Wenn ein physischer Ausgang mehrere Ventile gemeinsam schaltet, wird dies als gekoppelte Aktorgruppe mit mehreren Kreisen geführt. Eine unabhängige Regelbarkeit dieser Kreise darf nicht vorgetäuscht werden.

**Abnahme** Zwei Kreise an demselben physischen Ausgang bilden eine gekoppelte Gruppe. Ein Einzelbefehl an nur einen dieser Kreise ist unzulässig.

Anwendungsfälle · [UC-0002](gesamt.md#UC-0002)

Entscheidungen · —

Abnahme · [AT-01](gesamt.md#AT-01)

<a id="CFG-03"></a>

#### CFG-03 · Rohrsensoren und gemeinsame Messquelle

*Zielvertrag · SYS · Sensorbindung pro Heizkreis*

[Quelle](../../../docs/anforderungen/fachbereiche/sys.md) · SRC-0001 · S · [Kapitel 3](#kapitel-3) · [Nachweise](nachweismatrix.md#CFG-03)

Vorlauf und Rücklauf sind je Kreis separat bindbar. Ein gemeinsamer Vorlaufsensor darf mehreren Kreisen als dieselbe Messquelle zugewiesen werden. Die Messung wird dann nicht mehrfach als unabhängige Information gewichtet. Fehlende Rohrsensoren reduzieren die Modellstufe.

**Abnahme** Vorlauf und Rücklauf sind unabhängig bindbar. Ein gemeinsam gebundener Vorlauf wird im Modell nur als eine unabhängige Quelle gewichtet. Entfernen eines Rohrfühlers senkt die Modellstufe.

Anwendungsfälle · [UC-0002](gesamt.md#UC-0002)

Entscheidungen · —

Abnahme · [AT-01](gesamt.md#AT-01)

<a id="CFG-04"></a>

#### CFG-04 · Metadaten unsicherer Bauparameter

*Zielvertrag · SYS · Konfigurationsschema für Gebäudedaten*

[Quelle](../../../docs/anforderungen/fachbereiche/sys.md) · SRC-0001 · S · [Kapitel 3](#kapitel-3) · [Nachweise](nachweismatrix.md#CFG-04)

Jeder geschätzte Bauparameter enthält Wert, Einheit, Herkunft, Unsicherheitsbereich, Änderungsdatum und Status: eingegeben, geschätzt, gelernt oder fixiert. Rohrlängen und Gebäudedaten dürfen leer bleiben. Unbekannt ist kein Zahlenwert null.

**Abnahme** Ein geschätzter Parameter wird mit Wert, Einheit, Herkunft, Unsicherheitsintervall, Änderungsdatum und Status exportiert. Fehlende Rohrlänge und Gebäudedaten bleiben explizit unbekannt.

Anwendungsfälle · [UC-0002](gesamt.md#UC-0002)

Entscheidungen · —

Abnahme · [AT-01](gesamt.md#AT-01)

<a id="CFG-05"></a>

#### CFG-05 · Komfortzielkonflikte gemeinsamer Zonen

*Zielvertrag · SYS · Zusammenfassung offen verbundener Räume*

[Quelle](../../../docs/anforderungen/fachbereiche/sys.md) · SRC-0001 · S · [Kapitel 3](#kapitel-3) · [Nachweise](nachweismatrix.md#CFG-05)

Offen verbundene Räume können eine Komfortzone bilden. Schnittmengen der abgeleiteten Temperaturbänder werden geprüft. Bei Konflikten haben obere Grenzen Vorrang. Raumprioritäten lösen nur die verbleibenden Mindest-/Nominalziele. Eine Zusammenfassung darf keine obere Grenze einer gemessenen Teilzone verdecken. Raummatrix und getrennte Luftknoten bleiben möglich (Kapitel 40).

**Abnahme** Bei widersprüchlichen Programmen bleibt jede gemessene Teilraumobergrenze wirksam. Raumprioritäten verändern nur Mindest- und Nominalziele. Getrennte Luftknoten und Raummatrix bleiben konfigurierbar.

Anwendungsfälle · [UC-0002](gesamt.md#UC-0002)

Entscheidungen · —

Abnahme · [AT-01](gesamt.md#AT-01) · [AT-31](gesamt.md#AT-31)

<a id="PAR-01"></a>

#### PAR-01 · Typisierte und versionierte Parameterprofile

*Zielvertrag · SYS · Zeit, Komfort, Modell und Planung*

[Quelle](../../../docs/anforderungen/fachbereiche/sys.md) · SRC-0001 · S · [Kapitel 27](#kapitel-27) · [Nachweise](nachweismatrix.md#PAR-01)

Wesentliche Zeit-, Komfort-, Modell- und Planerparameter sind über typisierte Profile änderbar. Kapitel 42 und 45 legen Ersatzwerte und Grenzen fest. Defaults werden versioniert, nie still per Update geändert. Nutzerwerte und fixierte Werte haben Vorrang. Unbekannte physische Grenzen erhalten keine scheinbar gemessenen Ersatzdaten.

Im versionierten Ersatzprofil gelten für die Komfortgrenzen minimum_offset_k = 0,5 K und maximum_offset_k = 0,3 K, für Pumpenstart pump_start_strategy = adaptive. Die übrigen Zeit- und Lüftungswerte sind bei EST-01, MPC-01, MPC-02, RUN-02, NFR-01, VNT-01, VNT-03, AIR-09, LRN-03, LRN-08, COM-02, COM-05, VNT-04, VNT-05, DEF-02, MAT-04, ANT-04 und PMP-01 dokumentiert. Standortgebundene Vorlauf-/Belagsgrenzen, Interlock, Polarität, Pumpenmindestzeiten, erforderlicher Durchfluss, Ausfallzeiten, Frostschutz und Luftqualitätsziele werden je Anlage erhoben beziehungsweise konfiguriert.

**Abnahme** Parameterexport zeigt Typ, Einheit, Version und Quellen. Ein Upgrade respektiert Nutzerwerte und fixierte Werte. Nicht ableitbare physische Größen bleiben offen. Profiltabellen lassen sich in der Standardkonfiguration nachvollziehen.

Anwendungsfälle · [UC-0002](gesamt.md#UC-0002)

Entscheidungen · —

Abnahme · [AT-25](gesamt.md#AT-25) · [AT-34](gesamt.md#AT-34)

<a id="DEF-01"></a>

#### DEF-01 · Parameterherkunft und Wertevorrang

*Zielvertrag · SYS · Typisierte Anlagenprofile*

[Quelle](../../../docs/anforderungen/fachbereiche/sys.md) · SRC-0001 · U · [Kapitel 42](#kapitel-42) · [Nachweise](nachweismatrix.md#DEF-01)

Jeder wesentliche Parameter hat Typ, Einheit, Gültigkeitsbereich, Standard, Herkunft, Versionsstand, Unsicherheit und Fixierung. Vorrang: expliziter fixierter Nutzerwert, expliziter Geräte-/Nutzerwert, validierter Lernwert, versionierter Ersatzwert. Lernen verändert keine fixierten Werte. Andere Nutzerwerte nur nach ausdrücklich eingeschalteter Lernfreigabe.

**Abnahme** Konflikte zwischen fixiertem Nutzerwert, Geräte- oder Nutzerwert, Lernwert und Default werden in dieser Reihenfolge aufgelöst. Automatisches Lernen ändert keinen fixierten Wert und sonstige Nutzerwerte nur mit ausdrücklicher Freigabe.

Anwendungsfälle · [UC-0002](gesamt.md#UC-0002)

Entscheidungen · —

Abnahme · [AT-33](gesamt.md#AT-33)

<a id="DEF-02"></a>

#### DEF-02 · Gekennzeichnete Ventilersatzwerte

*Zielvertrag · SYS · Mechanische Ventilschätzung*

[Quelle](../../../docs/anforderungen/fachbereiche/sys.md) · SRC-0001 · S · [Kapitel 42](#kapitel-42) · [Nachweise](nachweismatrix.md#DEF-02)

Die Ventilwerte sind vorsichtige Modellstartwerte, keine Herstellerdaten. Der Öffnungszustand folgt nach der Totzeit einer Bewegung erster Ordnung. Eine Bereitschaftsschätzung liegt bei Totzeit + 3·Zeitkonstante. Anfängliche Zeitintervalle reichen vom halben bis zum doppelten Ersatzwert. Keine dieser Schätzungen wird als sichere mechanische Rückmeldung bezeichnet.

Das Ventil-Ersatzprofil setzt open_delay_s und close_delay_s auf je 60 s, open_time_constant_s auf 90 s und close_time_constant_s auf 120 s. Bei einer Totzeit a und einer Zeitkonstante τ nähert sich der Zustand nach der Totzeit exponentiell dem Ziel: a_mech(t) = a_target + (a_start − a_target) · exp(−(t − a)/τ) für t ≥ a. Öffnung und Schließung verwenden ihre jeweiligen Profilgrößen.

**Abnahme** Ohne Gerätedaten zeigt das Profil 60/60 s Totzeit und 90/120 s Zeitkonstante mit halbem bis doppeltem Startintervall. Bereitschaft aus Totzeit plus drei Zeitkonstanten bleibt sichtbar geschätzt.

Anwendungsfälle · [UC-0008](gesamt.md#UC-0008)

Entscheidungen · —

Abnahme · [AT-33](gesamt.md#AT-33) · [AT-36](gesamt.md#AT-36)

<a id="DEF-03"></a>

#### DEF-03 · Ventilphysik unabhängig vom Startaufschub

*Zielvertrag · SYS · Modell- und Pumpenparameter*

[Quelle](../../../docs/anforderungen/fachbereiche/sys.md) · SRC-0001 · S · [Kapitel 42](#kapitel-42) · [Nachweise](nachweismatrix.md#DEF-03)

Totzeit, Bewegungsträgheit und Unsicherheitsaufschlag bleiben getrennte Größen. Die Pumpenstartverzögerung ist eine steuerbare Entscheidung und verändert die physikalischen Parameter nicht. Eine ausdrücklich qualifizierte Nullförderfreigabe bleibt wirksam, wenn keine zusätzliche optionale Zeitgrenze für Nullförderbetrieb gesetzt ist. Die übrigen Anlagenlimits gelten weiter.

**Abnahme** Halbierung des Startaufschubs verändert weder Totzeit noch Bewegungsträgheit oder Unsicherheit. Eine explizit geprüfte Nullförderfreigabe bleibt bei nicht gesetzter optionaler Zeitbegrenzung wirksam.

Anwendungsfälle · [UC-0008](gesamt.md#UC-0008)

Entscheidungen · —

Abnahme · [AT-33](gesamt.md#AT-33)

<a id="DEF-04"></a>

#### DEF-04 · Funktionsbezogene Behandlung fehlender Parameter

*Zielvertrag · SYS · Fähigkeitsstatus*

[Quelle](../../../docs/anforderungen/fachbereiche/sys.md) · SRC-0001 · S · [Kapitel 42](#kapitel-42) · [Nachweise](nachweismatrix.md#DEF-04)

Fehlende Pumpenleistung führt zu Laufzeit als Kostenersatz, nicht zu erfundenen Watt. Fehlende Energieanker deaktivieren absolute kWh. Fehlende Volumina deaktivieren quantitative Luftwechsel. Fehlende Wettermerkmale reduzieren das Modell. Fehlende Rohrlänge verhindert kein empirisches Lernen. Jede Einschränkung erscheint als Fähigkeitsstatus mit Begründung.

**Abnahme** Entfernen von Pumpenleistung, Energieanker, Volumen, Wettermerkmal oder Rohrlänge zeigt je Ursache nur die abhängige Einschränkung. Insbesondere bleibt empirisches Lernen ohne Rohrlänge verfügbar.

Anwendungsfälle · [UC-0012](gesamt.md#UC-0012)

Entscheidungen · —

Abnahme · [AT-22](gesamt.md#AT-22) · [AT-31](gesamt.md#AT-31) · [AT-34](gesamt.md#AT-34)

<a id="DEF-05"></a>

#### DEF-05 · Wertebereiche und explizite Null

*Zielvertrag · SYS · Profilvalidierung*

[Quelle](../../../docs/anforderungen/fachbereiche/sys.md) · SRC-0001 · S · [Kapitel 42](#kapitel-42) · [Nachweise](nachweismatrix.md#DEF-05)

Konfiguration validiert endliche Zahlen, nicht negative Offsets/Totzeiten, positive Zeitkonstanten/Volumina und Fristen sowie Wertebereiche der Wahrscheinlichkeiten. Physische Betriebsgrenzen ohne sichere Herleitung bleiben Pflichtangaben. Null ist bei einer zulässigen Totzeit ein echter Wert und darf nicht als fehlend behandelt werden.

**Abnahme** Nicht endliche Werte, negative Offsets/Totzeiten, nicht positive Zeitkonstanten, Volumina und Fristen sowie Wahrscheinlichkeiten außerhalb 0 bis 1 werden abgewiesen. Eine explizite Totzeit null bleibt erhalten.

Anwendungsfälle · [UC-0002](gesamt.md#UC-0002)

Entscheidungen · —

Abnahme · [AT-34](gesamt.md#AT-34)

<a id="DEF-06"></a>

#### DEF-06 · Atomare und revisionsfähige Profile

*Zielvertrag · SYS · UI, API, Neustart und Migration*

[Quelle](../../../docs/anforderungen/fachbereiche/sys.md) · SRC-0001 · S · [Kapitel 42](#kapitel-42) · [Nachweise](nachweismatrix.md#DEF-06)

Änderungen werden atomar mit Version und Zeitpunkt gespeichert. Laufende Fensterepisoden behalten ihre Schwelle. PWM-Wechsel folgen Kapitel 45. Ein Neustart erhält Fristen, Ausnahmen und Schaltzustände soweit belegbar. Upgrade und Migration überschreiben keine vorhandenen Werte durch neue Defaults. Alle Profile lassen sich über UI und dokumentierte API bearbeiten.

**Abnahme** Update erscheint mit Version und Zeit in beiden Schnittstellen. Laufende Fensterschwelle und Fristen bleiben erhalten. PWM-Wechsel berücksichtigt Mindestzeiten. Neustart rekonstruiert belegbare Zustände, Migration überschreibt keinen bestehenden Wert durch einen neuen Default.

Anwendungsfälle · [UC-0002](gesamt.md#UC-0002)

Entscheidungen · —

Abnahme · [AT-24](gesamt.md#AT-24) · [AT-34](gesamt.md#AT-34)

<a id="decisions"></a>

## Architekturentscheidungen


<a id="ADR-0001"></a>

### ADR-0001 · Betriebsarten getrennt starten

**Status** Gültig für OBSERVE

**Kontext** Die frühe Demo koppelte Beobachtung und virtuelle Endpunkte.

**Alternativen** Gemeinsamer Demo-Eintrag oder eigenständiger Beobachtungsmodus.

**Beschluss** Bei Neueinrichtung OBSERVE separat wählen. Eine bestehende Simulation explizit umstellen.

**Folgen** Im Beobachtungsmodus bleiben Simulations- und Stelloperationen gesperrt. Kein Nachweis einer realen Übernahme.

**Fundstelle** SRC-0003, README § Bestehende Simulation auf OBSERVE umstellen, d1f609e

[Quelle](../../../docs/anforderungen/architekturentscheidungen/entscheidungen.md) · [REQ-SAFE-0001](gesamt.md#REQ-SAFE-0001) · [ARC-02](gesamt.md#ARC-02) · [SET-03](gesamt.md#SET-03)

[Implementierung und Prüfbezüge](nachweismatrix.md#ADR-0001)

<a id="ADR-0002"></a>

### ADR-0002 · Recorder-Nachweis je Messbindung

**Status** Gültig seit 0.14.0

**Kontext** Der Speicherweg hing in 0.13.0 von der Modellauswahl ab.

**Alternativen** Dauerjournal, Modellfilter oder eigener Recorder-Nachweis.

**Beschluss** Speicherprüfung und Prognoseauswahl getrennt halten.

**Folgen** Profilwechsel ändern die Aufzeichnung nicht. Bei fehlendem Nachweis greift das Journal. Flüchtige Berichte können beim Neustart entfallen.

**Fundstelle** SRC-0004, § Auswertung, 0b0e27e und ecd73f8

[Quelle](../../../docs/anforderungen/architekturentscheidungen/entscheidungen.md) · [REQ-DAT-0001](gesamt.md#REQ-DAT-0001) · [REQ-DAT-0002](gesamt.md#REQ-DAT-0002) · [REQ-DAT-0003](gesamt.md#REQ-DAT-0003) · [REQ-DAT-0004](gesamt.md#REQ-DAT-0004) · [REQ-DAT-0005](gesamt.md#REQ-DAT-0005)

[Implementierung und Prüfbezüge](nachweismatrix.md#ADR-0002)

<a id="ADR-0003"></a>

### ADR-0003 · Prognose und Bestätigung trennen

**Status** Gültig für Schema 2

**Kontext** Eine Vorschau ändert sich bei neuen Daten. Eine Bewertung braucht die ursprüngliche Ausgabe.

**Alternativen** Neuberechnung, letzte Anzeige oder unveränderliche Ausgabe mit späterer Ergänzung.

**Beschluss** Ausgabe mit Zeit, Modell und Messidentität archivieren. Schätzungen von echten Nachmessungen trennen.

**Folgen** Nach einer Umbindung kann ein Istwert offen bleiben. Späteres Wissen korrigiert die Prognose nicht rückwirkend.

**Fundstelle** SRC-0004, § Auswertung, 13d5761 und f40ab13

[Quelle](../../../docs/anforderungen/architekturentscheidungen/entscheidungen.md) · [REQ-PLN-0001](gesamt.md#REQ-PLN-0001) · [REQ-PLN-0003](gesamt.md#REQ-PLN-0003) · [REQ-PLN-0041](gesamt.md#REQ-PLN-0041) · [REQ-DAT-0003](gesamt.md#REQ-DAT-0003) · [REQ-DAT-0006](gesamt.md#REQ-DAT-0006) · [EST-04](gesamt.md#EST-04) · [UI-05](gesamt.md#UI-05)

[Implementierung und Prüfbezüge](nachweismatrix.md#ADR-0003)

<a id="ADR-0004"></a>

### ADR-0004 · Bedingte Lüftungsverluste

**Status** Gültig für den passiven Ausblick

**Kontext** Eine erreichte Schwelle belegt keine tatsächliche Fensteröffnung.

**Alternativen** Fest gebuchte Heizenergie oder getrennte Szenarien je Horizont.

**Beschluss** Ereignisverlust und wahrscheinlichkeitsgewichtete Schätzung getrennt ausweisen.

**Folgen** Horizonte überlappen sich. Die Anzeige ersetzt weder Wärmezähler noch Regelentscheidung.

**Fundstelle** SRC-0004, § Lüftungsenergie, 1408329

[Quelle](../../../docs/anforderungen/architekturentscheidungen/entscheidungen.md) · [REQ-PLN-0002](gesamt.md#REQ-PLN-0002) · [REQ-PLN-0004](gesamt.md#REQ-PLN-0004) · [ANT-04](gesamt.md#ANT-04)

[Implementierung und Prüfbezüge](nachweismatrix.md#ADR-0004)

<a id="ADR-0005"></a>

### ADR-0005 · Versionsgebundene Ressourcen

**Status** Gültig ab 0.11.1

**Kontext** Zwischengespeicherte Browsermodule können nach Updates veraltet sein.

**Alternativen** Manueller Ressourcenwechsel oder automatisch versionierte Modulpfade.

**Beschluss** Panel, Karte und Planungsmodul über die installierte Version laden.

**Folgen** Nach einem Update muss die Seite erneut geladen werden. Doppelte manuelle Registrierung ist zu vermeiden.

**Fundstelle** SRC-0003, § Nach einem Update, 0bdd47b

[Quelle](../../../docs/anforderungen/architekturentscheidungen/entscheidungen.md) · [REQ-OPS-0001](gesamt.md#REQ-OPS-0001) · [UI-01](gesamt.md#UI-01)

[Implementierung und Prüfbezüge](nachweismatrix.md#ADR-0005)

<a id="ADR-0006"></a>

### ADR-0006 · Lokale Ablaufverantwortung

**Status** Gültig für den virtuellen Prüfstand

**Kontext** Aufwendige Planung darf den Ablauf der Simulation nicht blockieren.

**Alternativen** Berechnung im HA-Ereignisablauf oder getrennter lokaler Dienst.

**Beschluss** Rechenaufträge über die lokale Schnittstelle trennen und Ergebnisse vor Annahme prüfen.

**Folgen** Dienstfehler können einen Plan verhindern. Der Rechendienst erhält keinen direkten Aktorzugriff.

**Fundstelle** SRC-0005, M3 § Lokale Schnittstelle und M7 § Rechendienst verbinden

[Quelle](../../../docs/anforderungen/architekturentscheidungen/entscheidungen.md) · [ARC-01](gesamt.md#ARC-01) · [ARC-02](gesamt.md#ARC-02) · [ARC-06](gesamt.md#ARC-06) · [OPT-07](gesamt.md#OPT-07) · [API-04](gesamt.md#API-04)

[Implementierung und Prüfbezüge](nachweismatrix.md#ADR-0006)

<a id="ADR-0007"></a>

### ADR-0007 · Komfortband relativ speichern

**Status** Gültig für die Konfiguration

**Kontext** Ein nomineller Wechsel soll die Bandbreite erhalten.

**Alternativen** Drei unabhängig gespeicherte Absolutwerte oder Nominalwert mit Abständen.

**Beschluss** Nominalwert mit nichtnegativen Abständen speichern.

**Folgen** Eine spätere Eingabe dreier Temperaturen benötigt eine Umrechnung. Die spätere Bedienoberfläche ist offen.

**Fundstelle** SRC-0001, Kapitel 38 und SRC-0005, M1 § Was ein gespeicherter Wert bedeutet

[Quelle](../../../docs/anforderungen/architekturentscheidungen/entscheidungen.md) · [COM-01](gesamt.md#COM-01) · [SCH-02](gesamt.md#SCH-02) · [SCH-03](gesamt.md#SCH-03)

[Implementierung und Prüfbezüge](nachweismatrix.md#ADR-0007)

<a id="ADR-0008"></a>

### ADR-0008 · Virtuelle Freigabe und Anlagenverantwortung

**Status** Offen für physische Übernahme

**Kontext** Ein erfolgreicher Simulationslauf kann Hardware und Ausfallzustand vor Ort nicht bestätigen.

**Alternativen** Virtuelle Nachweise allein oder zusätzliche externe Qualifikation.

**Beschluss** Für den Pilotbericht getrennte Nachweise führen. Aus dem Bericht folgt keine reale Schreibfreigabe. Für betreute Einzelimpulse gilt ADR-0010.

**Folgen** Verantwortung für die Anlage, Schreiberwechsel und physische Grenzwerte bleiben extern zu klären.

**Fundstelle** SRC-0005, Standortpilot § Nachweise am Standort

[Quelle](../../../docs/anforderungen/architekturentscheidungen/entscheidungen.md) · [SAFE-01](gesamt.md#SAFE-01) · [SAFE-08](gesamt.md#SAFE-08) · [SET-07](gesamt.md#SET-07) · [ARC-04](gesamt.md#ARC-04)

[Implementierung und Prüfbezüge](nachweismatrix.md#ADR-0008)

<a id="ADR-0009"></a>

### ADR-0009 · Vorläufiges Modell im Schnellstart

**Status** Gültig für den Schnellstart

**Kontext** In einer neuen Wohnung fehlen häufig Geometrie, Rohrlängen und längere Zeiten mit auswertbarer Historie.

**Alternativen** Vollständigen Erstscan abwarten oder eine begrenzte Schätzung mit offengelegten Annahmen verwenden.

**Beschluss** Ein eigenes vorläufiges Profil nutzt zeitgleiche Anforderungen und die Raumtemperatur. Es schätzt die Heizwirkung in einem rollenden Fenster von höchstens 90 Tagen.

**Folgen** Unbekannte Maße bleiben offen. Der rechnerische Trend, vollständige Impulse und die Prüfung eines regulären Modells behalten getrennte Nachweise.

**Fundstelle** SRC-0004, Schnellstart und vorläufige Heizwirkung

[Quelle](../../../docs/anforderungen/architekturentscheidungen/entscheidungen.md) · [REQ-PLN-0031](gesamt.md#REQ-PLN-0031) · [REQ-PLN-0032](gesamt.md#REQ-PLN-0032) · [REQ-PLN-0033](gesamt.md#REQ-PLN-0033) · [REQ-PLN-0034](gesamt.md#REQ-PLN-0034) · [REQ-PLN-0040](gesamt.md#REQ-PLN-0040)

[Implementierung und Prüfbezüge](nachweismatrix.md#ADR-0009)

<a id="ADR-0010"></a>

### ADR-0010 · Betreuten Einzelauftrag von OBSERVE trennen

**Status** Gültig für PILOT nach örtlicher Abnahme

**Kontext** Ein Plan oder eine virtuelle Probe kann keine Freigabe der realen Hydraulik nachweisen.

**Alternativen** Ausschließlich passiver Betrieb oder gesonderter Modus mit betreuten Einzelimpulsen.

**Beschluss** Die lokale Standortdatei, die HA-Rekonfiguration, die Einzelbestätigung und die nachfolgende örtliche Freigabe sind getrennte Voraussetzungen. Eine dauerhafte Vormerkung bindet eine offene Abschaltung an die ursprünglichen Geräte.

**Folgen** OBSERVE bleibt passiv. Die Standortabnahme bleibt extern. Ein Neustart darf keinen alten Impuls fortsetzen. Für die Wiederherstellung ist nur der Abschaltweg zulässig.

**Fundstelle** SRC-0003, Betriebsart PILOT und örtliche Verantwortung

[Quelle](../../../docs/anforderungen/architekturentscheidungen/entscheidungen.md) · [REQ-SAFE-0001](gesamt.md#REQ-SAFE-0001) · [REQ-PLN-0035](gesamt.md#REQ-PLN-0035) · [REQ-PLN-0036](gesamt.md#REQ-PLN-0036) · [REQ-PLN-0037](gesamt.md#REQ-PLN-0037) · [REQ-PLN-0038](gesamt.md#REQ-PLN-0038) · [REQ-PLN-0039](gesamt.md#REQ-PLN-0039)

[Implementierung und Prüfbezüge](nachweismatrix.md#ADR-0010)

<a id="scenarios"></a>

## Abnahmeszenarien


<a id="AT-01"></a>

### AT-01 · Prüfaufbau und Erwartung

**Aufbau** Drei synthetische Anlagenkonfigurationen laden: Einzelkreise pro Raum, mehrere Kreise mit unterschiedlichen Rohrwegen und gekoppelte Komfortzone mit widersprüchlichen Programmen. Einen Raum ohne Temperatur und eine doppelte Aktorbindung ergänzen.

**Erwartung** Alle zulässigen Topologien ohne Codeänderung lauffähig. Unabhängige Regelung ohne Temperatur und doppelte Aktorbindung werden blockiert. Zonenwiderspruch und unsichere Parameter sind sichtbar. Keine vorgetäuschte Kreistrennung.

Original · [SYS-01](gesamt.md#SYS-01) · [SYS-02](gesamt.md#SYS-02) · [SYS-03](gesamt.md#SYS-03) · [SYS-04](gesamt.md#SYS-04) · [SYS-05](gesamt.md#SYS-05) · [SYS-06](gesamt.md#SYS-06) · [CFG-01](gesamt.md#CFG-01) · [CFG-02](gesamt.md#CFG-02) · [CFG-03](gesamt.md#CFG-03) · [CFG-04](gesamt.md#CFG-04) · [CFG-05](gesamt.md#CFG-05)

Ergänzend · [MAT-01](gesamt.md#MAT-01) · [MAT-05](gesamt.md#MAT-05)

<a id="AT-02"></a>

### AT-02 · Prüfaufbau und Erwartung

**Aufbau** Historie mit Lücken, unverändertem Fensterkontakt, Einheitwechsel, Umbenennung und doppelten Samples zweimal importieren. Import mittendrin abbrechen.

**Erwartung** Fortsetzung ohne Duplikate oder erfundene Werte. Rohdaten erhalten. Bericht zeigt Abdeckung und bestätigungsbedürftige Zuordnungen. Unveränderter verfügbarer Kontakt bleibt gültig.

Original · [DAT-01](gesamt.md#DAT-01) · [DAT-02](gesamt.md#DAT-02) · [DAT-03](gesamt.md#DAT-03) · [DAT-04](gesamt.md#DAT-04) · [HIS-01](gesamt.md#HIS-01) · [HIS-02](gesamt.md#HIS-02) · [HIS-03](gesamt.md#HIS-03) · [HIS-04](gesamt.md#HIS-04)

Ergänzend · [NFR-03](gesamt.md#NFR-03)

<a id="AT-03"></a>

### AT-03 · Prüfaufbau und Erwartung

**Aufbau** Eine bekannte Pumpensequenz über Fenstergrenzen resamplen. Davorliegenden Zustand mitliefern. Vergleich mit fehlender Flanke und fehlendem Wetterprognosearchiv.

**Erwartung** Exakte Laufzeitanteile stimmen innerhalb Zeitstempelauflösung. Fehlende Flanke und Prognose werden markiert. Es entstehen keine erfundenen Schaltzeiten. Datenvertrag und Mappingexport sind vorhanden.

Original · [HIS-05](gesamt.md#HIS-05) · [HIS-06](gesamt.md#HIS-06) · [HIS-07](gesamt.md#HIS-07) · [HIS-08](gesamt.md#HIS-08)

Ergänzend · [LRN-04](gesamt.md#LRN-04)

<a id="AT-04"></a>

### AT-04 · Prüfaufbau und Erwartung

**Aufbau** Mehrere Programme mit insgesamt 10.000 Punkten anlegen. Negative Offsets und doppelte Zeitpunkte versuchen. Sonntag/Montag-Übergang und sofortigen Programmwechsel prüfen.

**Erwartung** Kein fachlicher Punktverlust, klare Validierungsfehler. Nominalwerte und Offsets gelten stückweise konstant über die Woche. Wechsel verändert Ziele ohne Modellreset. Vorheizen orientiert sich am Nutzungsbeginn.

Original · [SCH-01](gesamt.md#SCH-01) · [SCH-02](gesamt.md#SCH-02) · [SCH-03](gesamt.md#SCH-03) · [SCH-04](gesamt.md#SCH-04) · [SCH-05](gesamt.md#SCH-05) · [SCH-06](gesamt.md#SCH-06) · [SCH-07](gesamt.md#SCH-07)

Ergänzend · [UI-01](gesamt.md#UI-01) · [COM-01](gesamt.md#COM-01)

<a id="AT-05"></a>

### AT-05 · Prüfaufbau und Erwartung

**Aufbau** In zwei repräsentativen IANA-Zeitzonen Programmpunkte in übersprungene und wiederholte Ortszeiten legen. Einen Systemuhrsprung von mehr als 30 s einspeisen.

**Erwartung** Zeitbänder folgen der festgelegten Semantik. Pumpenperioden behalten ihre konfigurierte Dauer. Kein doppelter Ereignisimpuls. Uhrsprung verwirft zukünftige Aufträge und führt zu sicherer Neuplanung.

Original · [TIM-01](gesamt.md#TIM-01) · [TIM-02](gesamt.md#TIM-02) · [TIM-03](gesamt.md#TIM-03)

Ergänzend · [PWM-01](gesamt.md#PWM-01)

<a id="AT-06"></a>

### AT-06 · Prüfaufbau und Erwartung

**Aufbau** Zwei gleichrangige Partys, höhere Ausnahme, Schlafplan ohne Präsenz, Neustart und abgelaufene Ausnahme kombinieren.

**Erwartung** Revision/Priorität entscheiden eindeutig. Schlafplan bleibt trotz negativer Präsenz gültig. Nach Ende gilt aktueller Wochenplan. Neustart verlängert keine Ausnahme und ignoriert keine Anlagenverriegelung.

Original · [OVR-01](gesamt.md#OVR-01) · [OVR-02](gesamt.md#OVR-02) · [OVR-03](gesamt.md#OVR-03) · [OVR-04](gesamt.md#OVR-04) · [OCC-01](gesamt.md#OCC-01) · [OCC-02](gesamt.md#OCC-02)

Ergänzend · [COM-04](gesamt.md#COM-04) · [VNT-04](gesamt.md#VNT-04)

<a id="AT-07"></a>

### AT-07 · Prüfaufbau und Erwartung

**Aufbau** Adapter mit verzögerten Antworten, falscher Polarität und wiederholten Befehlen testen. Beide Pumpenmodi sowie unqualifizierte 0/100-Endpunkte prüfen.

**Erwartung** Nur binäre Ventilbefehle. EXTERNAL_DUTY erzeugt keine zweite PWM. INTERNAL_PWM ohne qualifizierte Endpunkte gesperrt. Alte Bestätigungen und Wiederholungen ändern keine neue Generation.

Original · [ACT-01](gesamt.md#ACT-01) · [ACT-02](gesamt.md#ACT-02) · [ACT-03](gesamt.md#ACT-03) · [ACT-04](gesamt.md#ACT-04) · [ACT-05](gesamt.md#ACT-05) · [ACT-06](gesamt.md#ACT-06) · [ACT-07](gesamt.md#ACT-07)

Ergänzend · [HYD-04](gesamt.md#HYD-04) · [SAFE-01](gesamt.md#SAFE-01)

<a id="AT-08"></a>

### AT-08 · Prüfaufbau und Erwartung

**Aufbau** Duties 0/1/40/100 Prozent, unterschiedliche Ventilverzögerungen, Gruppenwechsel und Mindestlaufzeiten über 200 Perioden simulieren.

**Erwartung** Jede Periode hat die konfigurierte Dauer. Höchstens ein Normalimpuls je Periode. Früher Start nur im passenden Anlagenprofil. Keine unzulässigen Kurzimpulse. Requested und realisierte Laufzeit stimmen oder Abweichung ist begründet.

Original · [PWM-01](gesamt.md#PWM-01) · [PWM-02](gesamt.md#PWM-02) · [PWM-03](gesamt.md#PWM-03) · [PWM-04](gesamt.md#PWM-04) · [PWM-05](gesamt.md#PWM-05) · [PWM-06](gesamt.md#PWM-06)

Ergänzend · [RUN-02](gesamt.md#RUN-02) · [PMP-01](gesamt.md#PMP-01) · [PMP-06](gesamt.md#PMP-06)

<a id="AT-09"></a>

### AT-09 · Prüfaufbau und Erwartung

**Aufbau** Profil ohne Nullförderfreigabe: Ein Raum fordert Wärme, seine Kreisöffnung erfüllt Mindestdurchfluss nicht. Andere Räume sind nahe Maximum. Während Ventilöffnung neuen Plan senden.

**Erwartung** Nur zulässige Kombination oder sichtbare Nichterfüllbarkeit. Kein unzulässiges Zusatzheizen, keine erfundene Ventilposition. Externe PWM wird vor Gruppenwechsel sicher gestoppt.

Original · [HYD-01](gesamt.md#HYD-01) · [HYD-02](gesamt.md#HYD-02) · [HYD-03](gesamt.md#HYD-03) · [HYD-04](gesamt.md#HYD-04) · [HYD-05](gesamt.md#HYD-05) · [HYD-06](gesamt.md#HYD-06)

Ergänzend · [MPC-04](gesamt.md#MPC-04) · [PMP-02](gesamt.md#PMP-02)

<a id="AT-10"></a>

### AT-10 · Prüfaufbau und Erwartung

**Aufbau** Übertemperatur, fehlenden kritischen Sensor, nicht bestätigtes Pumpen-Aus, Frostschutzanforderung und vollständigen HA-Ausfall jeweils in einem aktiven Impuls des qualifizierten Testaufbaus auslösen.

**Erwartung** Grenzen dominieren. Abschaltauftrag bei laufender Integration binnen zwei Sekunden. Bei HA-Ausfall wirkt die qualifizierte Hardwarestrategie innerhalb ihrer festgelegten Frist. Erforderlicher Durchflussweg bleibt bis zum Pumpenstillstand erhalten.

Original · [SAFE-01](gesamt.md#SAFE-01) · [SAFE-02](gesamt.md#SAFE-02) · [SAFE-03](gesamt.md#SAFE-03) · [SAFE-04](gesamt.md#SAFE-04) · [SAFE-05](gesamt.md#SAFE-05) · [SAFE-06](gesamt.md#SAFE-06) · [SAFE-07](gesamt.md#SAFE-07) · [SAFE-08](gesamt.md#SAFE-08)

Ergänzend · [ACT-04](gesamt.md#ACT-04) · [NFR-02](gesamt.md#NFR-02)

<a id="AT-11"></a>

### AT-11 · Prüfaufbau und Erwartung

**Aufbau** Optimierer beenden, Integration neu starten, abgelaufenen Plan erneut senden, Wetter und einzelne Luftqualitätssensoren ausfallen lassen.

**Erwartung** Kein alter Impuls wird fortgesetzt. Interner FALLBACK nur mit gültigen Voraussetzungen. Wetter-/Luftqualitätsausfall deaktiviert nicht pauschal die Heizung. Gründe und Wiederfreigaben sind nachvollziehbar.

Original · [RUN-01](gesamt.md#RUN-01) · [RUN-02](gesamt.md#RUN-02) · [RUN-03](gesamt.md#RUN-03) · [RUN-04](gesamt.md#RUN-04) · [RUN-05](gesamt.md#RUN-05) · [RUN-06](gesamt.md#RUN-06)

Ergänzend · [SAFE-05](gesamt.md#SAFE-05) · [COM-02](gesamt.md#COM-02) · [VNT-02](gesamt.md#VNT-02)

<a id="AT-12"></a>

### AT-12 · Prüfaufbau und Erwartung

**Aufbau** Zweiten Controller starten und fremde Aktoränderungen injizieren. In OBSERVE Schreibaktionen überwachen. Dienstzugriff ohne Authentifizierung versuchen.

**Erwartung** Nur Integration schreibt, OBSERVE nie. Konflikt wird erkannt und gegebenenfalls verriegelt. Alte Steuerung bleibt deaktiviert. Unauthentifizierter Dienstzugriff abgewiesen. Lokaler Betrieb ohne Internet funktioniert.

Original · [ARC-01](gesamt.md#ARC-01) · [ARC-02](gesamt.md#ARC-02) · [ARC-03](gesamt.md#ARC-03) · [ARC-04](gesamt.md#ARC-04) · [ARC-05](gesamt.md#ARC-05) · [ARC-06](gesamt.md#ARC-06)

Ergänzend · [SET-07](gesamt.md#SET-07) · [API-04](gesamt.md#API-04) · [NFR-08](gesamt.md#NFR-08)

<a id="AT-13"></a>

### AT-13 · Prüfaufbau und Erwartung

**Aufbau** Synthetische Gebäude mit schneller und langsamer Masse, Boden, Nachbarzone und offenen Raumkopplungen simulieren. Alle äußeren Quellen abschalten.

**Erwartung** Passives Modell bleibt stabil und erhält interne Energiebilanzen. Keine negativen Kapazitäten/Leitwerte. Einheiten- und Integratorschritttests bestehen. Unbekannte absolute Skalierung wird ausgewiesen.

Original · [MOD-01](gesamt.md#MOD-01) · [MOD-02](gesamt.md#MOD-02) · [MOD-03](gesamt.md#MOD-03) · [MOD-04](gesamt.md#MOD-04) · [MOD-05](gesamt.md#MOD-05) · [PHY-01](gesamt.md#PHY-01) · [PHY-02](gesamt.md#PHY-02) · [PHY-03](gesamt.md#PHY-03) · [PHY-04](gesamt.md#PHY-04)

Ergänzend · [IDN-02](gesamt.md#IDN-02)

<a id="AT-14"></a>

### AT-14 · Prüfaufbau und Erwartung

**Aufbau** Verzögerte Ventile, unterschiedliche Kreiswiderstände, warme Rückläufe bei Pumpenstillstand und einen ungemeldeten Vorlaufsprung simulieren.

**Erwartung** Keine Wärmeleistung allein aus warmem stillstehendem Rücklauf. Verteilte Wärme wird nicht doppelt gezählt. Sensorverzögerung und tatsächlicher Vorlauf sind berücksichtigt. Sollwert bleibt getrennt.

Original · [WAT-01](gesamt.md#WAT-01) · [WAT-02](gesamt.md#WAT-02) · [WAT-03](gesamt.md#WAT-03) · [WAT-04](gesamt.md#WAT-04) · [WAT-05](gesamt.md#WAT-05) · [WAT-06](gesamt.md#WAT-06)

Ergänzend · [ENE-01](gesamt.md#ENE-01) · [PMP-04](gesamt.md#PMP-04)

<a id="AT-15"></a>

### AT-15 · Prüfaufbau und Erwartung

**Aufbau** Zwei stets gemeinsam geschaltete Kreise, fehlenden Wärmezähler und unbekannte Nachbarwärme fitten. Danach isolierten Sensoroffset verändern.

**Erwartung** Unidentifizierbare Einzeleffekte werden nicht scheinpräzise ausgegeben. Komplexität bleibt begrenzt. Offsetänderung erzeugt Diagnose/Unsicherheit und keinen unbemerkten globalen Gebäudeneufit.

Original · [IDN-01](gesamt.md#IDN-01) · [IDN-02](gesamt.md#IDN-02) · [IDN-03](gesamt.md#IDN-03) · [IDN-04](gesamt.md#IDN-04) · [IDN-05](gesamt.md#IDN-05)

Ergänzend · [PHY-04](gesamt.md#PHY-04) · [WAT-05](gesamt.md#WAT-05)

<a id="AT-16"></a>

### AT-16 · Prüfaufbau und Erwartung

**Aufbau** Setup ohne kritischen Standortparameter abschließen wollen. Passives Lernen, ausdrücklich aktivierten Versuch und Bewohnerabbruch durchspielen.

**Erwartung** Betroffene aktive Funktion bleibt gesperrt. Passives Lernen schaltet nichts. Versuche bleiben innerhalb freigegebener Grenzen und sind abbrechbar. Übernahmeprüfung wird dokumentiert.

Original · [SET-01](gesamt.md#SET-01) · [SET-02](gesamt.md#SET-02) · [SET-03](gesamt.md#SET-03) · [SET-04](gesamt.md#SET-04) · [SET-05](gesamt.md#SET-05) · [SET-06](gesamt.md#SET-06) · [SET-07](gesamt.md#SET-07)

Ergänzend · [ARC-04](gesamt.md#ARC-04) · [SAFE-01](gesamt.md#SAFE-01)

<a id="AT-17"></a>

### AT-17 · Prüfaufbau und Erwartung

**Aufbau** Historische Messwerte zeitlich abspielen. 6-Stunden-Prognosen ohne Zwischenkorrektur speichern. Messlücke und Fensteröffnung hinzufügen.

**Erwartung** Zeitlich korrekte Prognosen mit wachsender Unsicherheit und allen verlangten Metriken. Boden wird nach Lüften nicht auf Lufttemperatur gesetzt. Kein Zukunftswert gelangt in Prognose oder Initialisierung.

Original · [EST-01](gesamt.md#EST-01) · [EST-02](gesamt.md#EST-02) · [EST-03](gesamt.md#EST-03) · [EST-04](gesamt.md#EST-04) · [EST-05](gesamt.md#EST-05) · [EST-06](gesamt.md#EST-06) · [EST-07](gesamt.md#EST-07)

Ergänzend · [HIS-06](gesamt.md#HIS-06) · [HIS-07](gesamt.md#HIS-07)

<a id="AT-18"></a>

### AT-18 · Prüfaufbau und Erwartung

**Aufbau** Schlechteren Kandidaten, überangepasstes Modell, Sommerdaten ohne Anregung und einen echten Strukturwechsel testen.

**Erwartung** Kein ungeprüfter Kandidat wird aktiv. Referenzsatz und Baselines erkennen Verschlechterung. Sommerdaten löschen keine Heizwirkung. Versionen, Freigaben und Rollback sind reproduzierbar.

Original · [LRN-01](gesamt.md#LRN-01) · [LRN-02](gesamt.md#LRN-02) · [LRN-03](gesamt.md#LRN-03) · [LRN-04](gesamt.md#LRN-04) · [LRN-05](gesamt.md#LRN-05) · [LRN-06](gesamt.md#LRN-06) · [LRN-07](gesamt.md#LRN-07) · [LRN-08](gesamt.md#LRN-08)

Ergänzend · [IDN-01](gesamt.md#IDN-01) · [EST-06](gesamt.md#EST-06)

<a id="AT-19"></a>

### AT-19 · Prüfaufbau und Erwartung

**Aufbau** Morgendlichen Komfortsprung, verspätete Party, zu niedrigen manuellen Vorlauf und kalten Boden am Horizontende planen.

**Erwartung** Vorheizen und Nachwärme sind sichtbar. Unerreichbarkeit wird beziffert. Anlagenlimits bleiben hart. Endspeicher wird berücksichtigt. Kein Mischerbefehl. Nominale Frist und Auslaufphase sind nachvollziehbar.

Original · [MPC-01](gesamt.md#MPC-01) · [MPC-02](gesamt.md#MPC-02) · [MPC-03](gesamt.md#MPC-03) · [MPC-04](gesamt.md#MPC-04) · [MPC-05](gesamt.md#MPC-05) · [MPC-06](gesamt.md#MPC-06) · [MPC-07](gesamt.md#MPC-07) · [MPC-08](gesamt.md#MPC-08)

Ergänzend · [COM-02](gesamt.md#COM-02) · [COM-03](gesamt.md#COM-03) · [COM-05](gesamt.md#COM-05)

<a id="AT-20"></a>

### AT-20 · Prüfaufbau und Erwartung

**Aufbau** Optimierung abbrechen, ungültigen Durchschnittsplan anbieten und identischen Snapshot mehrfach planen.

**Erwartung** Nur hydraulisch validierter binärer Plan wird angenommen. Nach Zeitlimit bleibt gültiger Plan oder FALLBACK. Keine unnötigen Wechsel bei identischen Daten. Dienstabsturz beeinflusst keine aktiven Timer.

Original · [OPT-01](gesamt.md#OPT-01) · [OPT-02](gesamt.md#OPT-02) · [OPT-03](gesamt.md#OPT-03) · [OPT-04](gesamt.md#OPT-04) · [OPT-05](gesamt.md#OPT-05) · [OPT-06](gesamt.md#OPT-06) · [OPT-07](gesamt.md#OPT-07)

Ergänzend · [RUN-02](gesamt.md#RUN-02) · [NFR-01](gesamt.md#NFR-01) · [PMP-05](gesamt.md#PMP-05)

<a id="AT-21"></a>

### AT-21 · Prüfaufbau und Erwartung

**Aufbau** Einen Lüftungshinweis ignorieren und danach ein Fenster öffnen und schließen. Außenluft mit höherer relativer und niedrigerer absoluter Feuchte, fehlende Außen-PM und verschiedene VOC-Indizes testen.

**Erwartung** Prognostizierte Öffnung bleibt von beobachteter Episode getrennt. Trocknungspotenzial korrekt. Keine unbegründete PM-Verbesserung oder VOC-Umrechnung. Keine sofortige Vollheizung nach Lüften. Benachrichtigungen beachten Sperrzeit.

Original · [AIR-01](gesamt.md#AIR-01) · [AIR-02](gesamt.md#AIR-02) · [AIR-03](gesamt.md#AIR-03) · [AIR-04](gesamt.md#AIR-04) · [AIR-05](gesamt.md#AIR-05) · [AIR-06](gesamt.md#AIR-06) · [AIR-07](gesamt.md#AIR-07) · [AIR-08](gesamt.md#AIR-08) · [AIR-09](gesamt.md#AIR-09)

Ergänzend · [VNT-01](gesamt.md#VNT-01) · [VNT-05](gesamt.md#VNT-05) · [ANT-06](gesamt.md#ANT-06)

<a id="AT-22"></a>

### AT-22 · Prüfaufbau und Erwartung

**Aufbau** Für eine synthetische Anlage manuelle Zählerstände mit Auflösung, Zählerreset, primären Durchfluss und einen unabhängig betriebenen mitgemessenen Verbraucher eingeben. Vergleich ohne Wärmezähler wiederholen.

**Erwartung** Messgrenzen bleiben getrennt, negative Differenz wird erkannt. Keine sekundäre Kreisleistung aus Primärdurchfluss. Ohne Messgrundlage keine bestätigte kWh- oder Einsparprozentangabe.

Original · [ENE-01](gesamt.md#ENE-01) · [ENE-02](gesamt.md#ENE-02) · [ENE-03](gesamt.md#ENE-03) · [ENE-04](gesamt.md#ENE-04) · [ENE-05](gesamt.md#ENE-05) · [ENE-06](gesamt.md#ENE-06) · [ENE-07](gesamt.md#ENE-07) · [ENE-08](gesamt.md#ENE-08)

Ergänzend · [WAT-02](gesamt.md#WAT-02) · [DEF-04](gesamt.md#DEF-04)

<a id="AT-23"></a>

### AT-23 · Prüfaufbau und Erwartung

**Aufbau** Falsche API-Version, alte Konfigurationsversion, NaN, doppelte event_id, fremde Aktionsnamen und fehlende Authentifizierung senden.

**Erwartung** Typisierte Fehler ohne Aktorausgabe. Gültige Requests sind idempotent. Veraltete Pläne werden verworfen. Dienst kann keine beliebigen HA-Aktionen ausführen. Geheimnisse fehlen im Diagnoseexport.

Original · [API-01](gesamt.md#API-01) · [API-02](gesamt.md#API-02) · [API-03](gesamt.md#API-03) · [API-04](gesamt.md#API-04) · [API-05](gesamt.md#API-05)

Ergänzend · [ARC-02](gesamt.md#ARC-02) · [NFR-04](gesamt.md#NFR-04)

<a id="AT-24"></a>

### AT-24 · Prüfaufbau und Erwartung

**Aufbau** Neue Installation nur über UI einrichten. Programme und Ausnahmen bedienen, manuellen Vorlauf dokumentieren und Sensor entfernen.

**Erwartung** Alle geforderten Bedienungen ohne YAML möglich. Tatsächliche Messung, Prognose und Schätzung unterscheidbar. Kein automatischer Mischer suggeriert. Änderungen und Gründe bleiben nachvollziehbar.

Original · [UI-01](gesamt.md#UI-01) · [UI-02](gesamt.md#UI-02) · [UI-03](gesamt.md#UI-03) · [UI-04](gesamt.md#UI-04) · [UI-05](gesamt.md#UI-05) · [UI-06](gesamt.md#UI-06)

Ergänzend · [SCH-07](gesamt.md#SCH-07) · [MAT-01](gesamt.md#MAT-01) · [DEF-06](gesamt.md#DEF-06)

<a id="AT-25"></a>

### AT-25 · Prüfaufbau und Erwartung

**Aufbau** Referenzlast unter Training betreiben, Speicherknappheit und fehlgeschlagene Migration simulieren. Backup auf frischer Instanz wiederherstellen.

**Erwartung** Zeitlimits eingehalten, Aktorablauf nicht blockiert. Restore startet sicher. Programme/Modelle konsistent. Kein Datenabfluss ohne Konfiguration, keine still geänderten Defaults, dokumentierter Build reproduzierbar.

Original · [NFR-01](gesamt.md#NFR-01) · [NFR-02](gesamt.md#NFR-02) · [NFR-03](gesamt.md#NFR-03) · [NFR-04](gesamt.md#NFR-04) · [NFR-05](gesamt.md#NFR-05) · [NFR-06](gesamt.md#NFR-06) · [NFR-07](gesamt.md#NFR-07) · [NFR-08](gesamt.md#NFR-08) · [PAR-01](gesamt.md#PAR-01)

Ergänzend · [SYS-04](gesamt.md#SYS-04) · [ARC-01](gesamt.md#ARC-01) · [SAFE-04](gesamt.md#SAFE-04)

<a id="AT-26"></a>

### AT-26 · Prüfaufbau und Erwartung

**Aufbau** Ein Programm mit Nominal 21 °C und Offsets 0,7/0,4 K beginnt zur simulierten Zeit t₀. Fall A erreicht zum Start 20,3 °C und bleibt länger als zwei Stunden dort. Fall B erreicht innerhalb der Frist 20,9 °C. Fall C sagt durch zusätzliche Heizung 21,5 °C voraus.

**Erwartung** A erfüllt das Startminimum, verfehlt aber die Nominalfrist. B erfüllt das Toleranzziel. C wird verworfen. Ein injizierter Solarüberschwinger wird erfasst und unterdrückt zusätzliche Wärme. Erneute Planung verlängert die Frist nicht.

Original · [COM-01](gesamt.md#COM-01) · [COM-02](gesamt.md#COM-02) · [COM-03](gesamt.md#COM-03)

Ergänzend · [SCH-05](gesamt.md#SCH-05) · [RUN-03](gesamt.md#RUN-03) · [MPC-07](gesamt.md#MPC-07)

<a id="AT-27"></a>

### AT-27 · Prüfaufbau und Erwartung

**Aufbau** Eine befristete Ausnahme mit raumabhängigen Aufschlägen endet zu t₁. Der Basisplan ändert sich während der Ausnahme und sein neues Maximum liegt beim Ende unter der bisherigen Untergrenze. Zusätzlich ein gültiges und ein ungültiges Schema-1-Programm migrieren.

**Erwartung** Partywerte werden einmal aufgelöst. Vor t₁ darf bei erfüllten Auslaufbedingungen bis zur bisherigen Untergrenze ausgelaufen werden. Ab t₁ gilt der aktuelle Basisplan. Die unvermeidbare Überschreitung wird als Übergang dargestellt und verursacht keine weitere Aufladung. Gültige Bänder bleiben bei Migration exakt erhalten, ungültige Bestandsdaten bleiben unverändert gesperrt.

Original · [COM-04](gesamt.md#COM-04) · [COM-05](gesamt.md#COM-05) · [COM-06](gesamt.md#COM-06)

Ergänzend · [OVR-03](gesamt.md#OVR-03) · [OVR-04](gesamt.md#OVR-04) · [MPC-05](gesamt.md#MPC-05)

<a id="AT-28"></a>

### AT-28 · Prüfaufbau und Erwartung

**Aufbau** Episoden von 1199 s, 1200 s und 1201 s mit Entprellung abspielen. Zwei Fenster überlappen, eine Schließflanke beginnt genau an der Schwelle. Realen Lufttemperaturabfall mit einem Vergleichsreplay ohne Lüftung prüfen. Während der Episode neu starten und grace_s ändern. Eine synthetische Raumgruppe aus drei verbundenen Räumen mit einem Fensterereignis in nur einem Raum sowohl mit Planer als auch mit lokalem FALLBACK auswerten.

**Erwartung** Bis einschließlich 20:00 kein lüftungsbedingter Eingriff oder Kompensationsimpuls. Bei bestätigter Dauer 20:01 greift Absenkung. Entprellung verschiebt nicht den Startzeitpunkt. Bei bestätigter Schließflanke an 20:00 keine Langlüftung. Ein Timer pro Raum, Schwelle unverändert. Kein lüftungsbedingter Mehrbedarf in betroffenen Nachbarräumen, auch im FALLBACK. Kurzlüftungsanforderung entspricht dem Vergleich. Reale Messkurve bleibt erhalten.

Original · [VNT-01](gesamt.md#VNT-01) · [VNT-02](gesamt.md#VNT-02) · [VNT-03](gesamt.md#VNT-03)

Ergänzend · [RUN-03](gesamt.md#RUN-03) · [AIR-04](gesamt.md#AIR-04) · [MAT-05](gesamt.md#MAT-05)

<a id="AT-29"></a>

### AT-29 · Prüfaufbau und Erwartung

**Aufbau** Langlüftung während Party, Untertemperatur, Schließen nach Partyende und anschließend warme Bodenmasse simulieren. Unvollständige Fensterhistorie und nicht rechtzeitige Erholung ergänzen.

**Erwartung** Aktueller Nominalwert wird erst bei Langlüftung um 2 K abgesenkt, Offsets bleiben konstant. Beim Schließen gilt der aktuelle reguläre Plan. Keine Vollheizung durch Integralstau. Nachwärme berücksichtigt. Nach Erholungsfrist verbleibender Mangel sichtbar. Lüftung, Erholung, Normalbetrieb und unbekannte Zustände separat protokolliert.

Original · [VNT-04](gesamt.md#VNT-04) · [VNT-05](gesamt.md#VNT-05) · [VNT-06](gesamt.md#VNT-06)

Ergänzend · [AIR-05](gesamt.md#AIR-05) · [AIR-06](gesamt.md#AIR-06) · [COM-04](gesamt.md#COM-04)

<a id="AT-30"></a>

### AT-30 · Prüfaufbau und Erwartung

**Aufbau** Drei Raumknoten mit Außenknoten, offener Verbindung und Tür, bekannten Volumina und Quellen simulieren. Einseitig eingegebenen Wärmeleitwert sowie gerichtete Luftströme prüfen.

**Erwartung** Leitwerte werden symmetrisch validiert. Interne Wärmebilanz summiert zu null. Luftmassenbilanz pro Knoten geschlossen, keine doppelte Türkonvektion. CO₂-/Wärmebilanz stimmt mit analytischem Mischfall und Einheitenumrechnung überein. Unbekannte Verbindung bleibt als unbekannt sichtbar.

Original · [MAT-01](gesamt.md#MAT-01) · [MAT-02](gesamt.md#MAT-02) · [MAT-03](gesamt.md#MAT-03)

Ergänzend · [MOD-02](gesamt.md#MOD-02) · [AIR-07](gesamt.md#AIR-07)

<a id="AT-31"></a>

### AT-31 · Prüfaufbau und Erwartung

**Aufbau** Zwei offen verbundene Modellräume getrennt und als Luftzone rechnen, eine unsicher offenstehende Tür zu einem dritten Raum ergänzen. Einen Raum mit Fläche ohne bekannte Höhe, einen ohne Geometriedaten und zwei Außenöffnungen ohne bekannten Druckantrieb prüfen.

**Erwartung** Zusammenfassung verdeckt keine obere Teilraumgrenze. Höhe 2,5 m ist als Annahme sichtbar. Ohne Volumen keine quantitative Luftwechselzahl. Meist offene Tür wird nicht als sicher offen behandelt. Querlüftung verwendet nachvollziehbaren Pfad und Unsicherheit, keine erfundene genaue Strömung.

Original · [MAT-04](gesamt.md#MAT-04) · [MAT-05](gesamt.md#MAT-05) · [MAT-06](gesamt.md#MAT-06)

Ergänzend · [CFG-05](gesamt.md#CFG-05) · [DEF-04](gesamt.md#DEF-04)

<a id="AT-32"></a>

### AT-32 · Prüfaufbau und Erwartung

**Aufbau** Kurze und ausreichende Historie, CO₂ ohne Öffnung, korrelierte Öffnungen, Routinewechsel und ausbleibendes vorhergesagtes Lüften testen. Verlustschätzung einmal mit, einmal ohne Energieskala.

**Erwartung** Vor Mindestdaten kein aktiver Vorgriff. Kandidat übertrifft Zeitbaseline in chronologischer Prüfung. Sonst keine Übernahme. Budget maximal 0,2×Konfidenz×Erwartungsverlust. Kein-Lüften-Szenario hält T_max. Keine doppelte Energie, keine Öffnung ohne Ereignis, keine Wh ohne Anker und keine nachzuholende Schuld. Abschalten des Lernens/Vorgriffs wirksam.

Original · [ANT-01](gesamt.md#ANT-01) · [ANT-02](gesamt.md#ANT-02) · [ANT-03](gesamt.md#ANT-03) · [ANT-04](gesamt.md#ANT-04) · [ANT-05](gesamt.md#ANT-05) · [ANT-06](gesamt.md#ANT-06)

Ergänzend · [MPC-07](gesamt.md#MPC-07) · [ENE-05](gesamt.md#ENE-05)

<a id="AT-33"></a>

### AT-33 · Prüfaufbau und Erwartung

**Aufbau** Alle optionalen Ventilzeiten entfernen. Einzelne Totzeit explizit null setzen. Lernkandidat bietet andere Zeiten. Nutzer fixiert einen Wert. Startstrategie variieren.

**Erwartung** Versioniertes Ersatzprofil sichtbar, explizite null erhalten, unsichere mechanische Bereitschaft als Schätzung ausgewiesen. Fixierter Wert bleibt unverändert. Halbe Startverzögerung halbiert nicht die Ventiltotzeit. Eine anlagenspezifisch qualifizierte Nullförderfreigabe bleibt wirksam.

Original · [DEF-01](gesamt.md#DEF-01) · [DEF-02](gesamt.md#DEF-02) · [DEF-03](gesamt.md#DEF-03)

Ergänzend · [ACT-07](gesamt.md#ACT-07) · [IDN-03](gesamt.md#IDN-03) · [PMP-03](gesamt.md#PMP-03)

<a id="AT-34"></a>

### AT-34 · Prüfaufbau und Erwartung

**Aufbau** Pumpenleistung, Volumen, Wärmeanker und Rohrlänge nacheinander entfernen. Ungültige Offsets, Fristen, NaN und Parameterupdate während Betrieb senden. Dann neu starten und migrieren.

**Erwartung** Nur abhängige Fähigkeiten deaktiviert. Keine erfundenen Messwerte. Validierung weist ungültige Werte zurück. Änderungen atomar, laufende Episoden/Fristen konsistent, vorhandene Werte nicht still ersetzt. Schnittstellen und UI zeigen identische Quellen und Einschränkungen.

Original · [DEF-04](gesamt.md#DEF-04) · [DEF-05](gesamt.md#DEF-05) · [DEF-06](gesamt.md#DEF-06)

Ergänzend · [API-05](gesamt.md#API-05) · [NFR-05](gesamt.md#NFR-05) · [PAR-01](gesamt.md#PAR-01)

<a id="AT-35"></a>

### AT-35 · Prüfaufbau und Erwartung

**Aufbau** Perioden von 15, 30 und 45 Minuten mit verschiedenen Duties und Aktormindestzeiten konfigurieren. Dieselbe Startanforderung mit einem qualifizierten Nullförderprofil und einem Profil ohne diese Freigabe prüfen.

**Erwartung** Zulässige Laufzeiten entsprechen der konfigurierten tatsächlichen Periode. Jeder positive Impuls hält die Mindestlaufzeit ein. Das qualifizierte Profil erlaubt Pumpenstart ohne vollständig geöffnete Ventile. Das Profil ohne Freigabe wartet auf einen nachgewiesenen Durchflussweg. Übrige Anlagenlimits gelten in beiden Fällen.

Original · [PMP-01](gesamt.md#PMP-01) · [PMP-02](gesamt.md#PMP-02)

Ergänzend · [ACT-02](gesamt.md#ACT-02) · [ACT-03](gesamt.md#ACT-03) · [PWM-06](gesamt.md#PWM-06) · [HYD-01](gesamt.md#HYD-01)

<a id="AT-36"></a>

### AT-36 · Prüfaufbau und Erwartung

**Aufbau** Alle vier Startstrategien mit sechs Minuten oberer Gesamtöffnungszeit durchspielen. Ohne belastbares Modell die adaptive Anfangsheuristik prüfen. Anschließend eine dreiminütige reale Totzeit und eine allmähliche Öffnung simulieren.

**Erwartung** fractional mit Faktor 0,5 startet nach drei Minuten. Immediate ohne Aufschub, wait nach sechs Minuten. adaptive verwendet zunächst die gekennzeichnete Heuristik und später das geprüfte Modell. Kein Startfaktor verändert die physischen Ventilparameter. Pumpenlaufzeit vor nutzbarem Durchfluss wird nicht als volle Heizleistung bilanziert.

Original · [PMP-03](gesamt.md#PMP-03) · [PMP-04](gesamt.md#PMP-04)

Ergänzend · [PWM-02](gesamt.md#PWM-02) · [WAT-01](gesamt.md#WAT-01) · [DEF-02](gesamt.md#DEF-02)

<a id="AT-37"></a>

### AT-37 · Prüfaufbau und Erwartung

**Aufbau** Frühen Pumpenstart, spätere Teilöffnung und Voröffnung in einer Pause bei gleichem Komfort vergleichen. Gruppenwechsel bei laufender Pumpe und Periodenänderung während eines Impulses simulieren. Externe PWM mit unbekannter Phase und abweichender realer Periode anbieten.

**Erwartung** Die Planung bewertet nutzbaren Wärmeeintrag und Energie gemeinsam. Bei gleichwertigem Komfort vermeidet sie unnütze Pumpenlaufzeit. Übergangswärme bleibt bilanziert. Periodenwechsel respektieren Mindestzeiten und erzeugen keine Zusatzimpulse. Externe Perioden-/Phasenunsicherheit wird sichtbar. Kein unbelegter Synchronisierungsstatus.

Original · [PMP-05](gesamt.md#PMP-05) · [PMP-06](gesamt.md#PMP-06)

Ergänzend · [HYD-06](gesamt.md#HYD-06) · [OPT-03](gesamt.md#OPT-03) · [OPT-06](gesamt.md#OPT-06) · [ENE-06](gesamt.md#ENE-06)
