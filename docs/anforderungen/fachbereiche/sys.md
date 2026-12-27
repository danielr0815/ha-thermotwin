# System und Konfiguration

Diese Datei dokumentiert die Anforderungen des Zielvertrags 1.1. Die Abnahmekriterien beschreiben die vorgesehenen Nachweise für diesen Zielstand.

## SYS-01 · Anlagenneutrale Konfiguration

```yaml
area: SYS
chapter: 1
origin: U
scope: Gebäudemodell und Installation
status: Gruppe
```

Die Verpflichtungen sind in REQ-SYS-0100, REQ-SYS-0101 einzeln beschrieben.

**Abnahme** Die Einzelabnahmen von REQ-SYS-0100, REQ-SYS-0101 sind erforderlich.

## REQ-SYS-0100 · Konfiguration statt fest eingebauter Anlagenstruktur

```yaml
area: SYS
chapter: 1
origin: U
scope: Gebäudemodell und Installation
status: Zielvertrag
parent: SYS-01
```

Räume, Sensorhersteller, Kreisanzahlen, Rohrlängen und Zeitpläne müssen ohne Änderung des Produktcodes konfigurierbar sein.

**Abnahme** Zwei Anlagen mit abweichenden Werten in allen fünf Kategorien laufen mit identischem Produktcode.

## REQ-SYS-0101 · Versionierte Gebäudeparameter

```yaml
area: SYS
chapter: 1
origin: U
scope: Gebäudemodell und Installation
status: Zielvertrag
parent: SYS-01
```

Gebäudeparameter werden in einer versionierten Anlagenkonfiguration gespeichert.

**Abnahme** Der exportierte Parameterstand enthält die zugehörige Konfigurationsversion und lässt sich mit ihr wieder laden.

## SYS-02 · Eigenständige Pumpengruppe

```yaml
area: SYS
chapter: 1
origin: S
scope: Anlageninstanz
status: Zielvertrag
```

Eine Anlageninstanz besitzt genau eine gemeinsam geschaltete Umwälzpumpe und eine gemeinsame, manuell eingestellte Vorlauftemperatur. Mehrere physisch unabhängige Pumpengruppen dürfen als unabhängige Instanzen betrieben werden. Eine gemeinsame Optimierung dieser Gruppen ist eine spätere Erweiterung.

**Abnahme** Zwei physisch getrennte Pumpengruppen werden als zwei Instanzen geladen. Jede Instanz bindet genau eine Pumpe und einen gemeinsamen manuellen Vorlauf, und ihre Planung greift auf keine Aktoren der anderen zu.

## SYS-03 · Unterstützte Wärmeabgabe

```yaml
area: SYS
chapter: 1
origin: S
scope: Wassergeführte Anlage
status: Zielvertrag
```

Unterstützt werden wassergeführte Flächenheizungen und als optionaler Emittertyp wassergeführte Heizkörper unter derselben konfigurierten Hydraulik. Wärmeerzeuger, Fernwärmeübergabe, Mischerantrieb, Warmwasserbereitung, Kühlung und motorische Fenster werden nicht durch diesen Zielvertrag geregelt.

**Abnahme** Installationsprüfung akzeptiert Flächenheizung und einen optionalen Heizkörper innerhalb derselben konfigurierten Hydraulik. Für die ausgeschlossenen Anlagenteile entsteht kein Aktorauftrag.

## SYS-04 · Referenzlast und Kapazitätsprüfung

```yaml
area: SYS
chapter: 1
origin: S
scope: Dimensionierung größerer Anlagen
status: Zielvertrag
```

Die Raumzahl und Zahl der Programmpunkte dürfen keinen kleinen fachlichen Festwert haben. Die Referenzlast für die Softwareabnahme beträgt 30 Räume, 60 Kreise, 150 Fenster und insgesamt 500 relevante Entitäten. Größere Anlagen erhalten eine Ressourcenprüfung statt stiller Kürzung.

**Abnahme** 30 Räume, 60 Kreise, 150 Fenster und insgesamt 500 Entitäten bleiben vollständig konfiguriert. Eine größere Anlage löst eine Ressourcenprüfung aus und behält alle Einträge. Das Programm akzeptiert die in AT-04 verteilte Last.

## SYS-05 · Thermische Mehrraumwirkung eines Kreises

```yaml
area: SYS
chapter: 1
origin: S
scope: Topologie und Zuordnungen
status: Zielvertrag
```

Aktive Heizkreise dürfen mehrere Räume thermisch beeinflussen. Physischer Heizkreis, primär versorgter Raum, durchlaufene Bodenbereiche und geregelte Komfortzone MÜSSEN getrennte Objekte beziehungsweise Beziehungen sein.

**Abnahme** Ein physischer Heizkreis mit einem primär versorgten Raum, Bodenabschnitten in weiteren Räumen und einer abweichenden Komfortzone lässt sich mit getrennten IDs und Beziehungen konfigurieren.

## SYS-06 · Temperaturmessung pro Regelzone

```yaml
area: SYS
chapter: 1
origin: S
scope: Fähigkeitsfreigabe je Zone
status: Zielvertrag
```

Eine optimierte Temperaturregelung benötigt je eigenständig geregelter Zone mindestens eine brauchbare Raumtemperaturmessung. Das kombinierte Luftqualitätsgerät ist optional. Ohne Raumtemperatur sind nur Beobachtung oder ein ausdrücklich konfigurierter, begrenzter Mitlaufbetrieb mit einer gemessenen Referenzzone zulässig.

**Abnahme** Eine gemessene Zone ist ohne Luftqualitätsgerät regelbar. Bei fehlender brauchbarer Temperatur erlaubt der Fähigkeitsstatus nur Beobachtung oder den vorab begrenzten Referenzbetrieb.

## ARC-01 · Getrennter Modellkern und Rechendienst

```yaml
area: SYS
chapter: 2
origin: S
scope: Komponentengrenzen und Bereitstellung
status: Zielvertrag
```

Die Lieferung MUSS aus einer HA-Integration, einem eigenständig testbaren Python-Modellkern und einem lokalen Rechendienst bestehen. Der Dienst wird als Home-Assistant-App für HA OS und als OCI-Container bereitgestellt. Die Integration enthält keinen rechenintensiven Lernprozess.

**Abnahme** Modellkerntests laufen außerhalb von Home Assistant. App und OCI-Container starten lokal. Der Lernlauf führt keine rechenintensive Arbeit im Integrationsprozess aus.

## ARC-02 · Exklusive Befehlsausgabe und Planprüfung

```yaml
area: SYS
chapter: 2
origin: S
scope: Integration und lokaler Dienst
status: Gruppe
```

Die Verpflichtungen sind in REQ-SYS-0102, REQ-SYS-0103 einzeln beschrieben.

**Abnahme** Die Einzelabnahmen von REQ-SYS-0102, REQ-SYS-0103 sind erforderlich.

## REQ-SYS-0102 · Aktorbefehle nur aus der Integration

```yaml
area: SYS
chapter: 2
origin: S
scope: Integration und lokaler Dienst
status: Zielvertrag
parent: ARC-02
```

Die Home-Assistant-Integration ist die ausschließliche Schreibinstanz für Aktoren. Der Rechendienst gibt nur befristete Planabsichten aus.

**Abnahme** Dienstausgabe enthält ausschließlich Planabsichten. Der reale Aktoradapter erhält Schreibaufträge nur von der Integration.

## REQ-SYS-0103 · Validierung jedes Stellplans

```yaml
area: SYS
chapter: 2
origin: S
scope: Integration und lokaler Dienst
status: Zielvertrag
parent: ARC-02
```

Vor Annahme eines Plans prüft die Integration Identität, Zeitfenster, Konfigurationsversion, Anlagenlimits und hydraulische Zulässigkeit.

**Abnahme** Je eine absichtliche Verletzung dieser fünf Prüfbedingungen führt zur Ablehnung ohne Aktorauftrag.

## ARC-03 · Ablösung der bisherigen Steuerung

```yaml
area: SYS
chapter: 2
origin: U
scope: Umschaltung einer Anlage
status: Zielvertrag
```

Die frühere Heizungssteuerung wird bei der Umschaltung deaktiviert. Es gibt keinen automatischen Rücksprung zu ihr. Rückfallregelung und Prioritätenauflösung sind Bestandteile der neuen Steuerung. Eine vorhandene unabhängige Hardwareabschaltung bleibt wirksam.

**Abnahme** Die alte Automation wird bei Übernahme deaktiviert und bleibt bei Dienstausfall aus. Die Integration wechselt gemäß ihren Prioritäten in den vorgesehenen Rückfallzustand. Die unabhängige Hardwareabschaltung greift im Vor-Ort-Test weiter.

## ARC-04 · Geprüfte und exklusive Übernahme

```yaml
area: SYS
chapter: 2
origin: S
scope: Inbetriebnahme und Instanzidentität
status: Zielvertrag
```

Schreibzugriff wird erst nach einem Inbetriebnahmetest aktiviert. Beobachtungsbetrieb vor der Umschaltung ist zulässig und schreibt keine Aktoren. Nach der Umschaltung verhindern ein exklusiver Instanzschlüssel und ein Aktorregister konkurrierende neue Instanzen.

**Abnahme** Aktorbeobachtung zeigt keine Schreibbefehle in OBSERVE oder vor bestandenem Inbetriebnahmetest. Eine zweite Instanz kann eine registrierte Aktorbindung nach Übernahme nicht übernehmen.

## ARC-05 · Konkurrierende Stellwertänderungen

```yaml
area: SYS
chapter: 2
origin: S
scope: Lokale Aktorüberwachung
status: Zielvertrag
```

Externe Stellwertänderungen werden protokolliert und als Konflikt gemeldet. Die neue Software darf nicht unbegrenzt gegen eine andere Automation anschreiben. Nach drei widersprechenden Änderungen binnen 60 Sekunden wechselt die betroffene Pumpengruppe in FAULT (Störung).

**Abnahme** Drei widersprechende externe Änderungen in 60 s werden einzeln protokolliert. Die dritte versetzt die betroffene Pumpengruppe in FAULT und beendet das Gegenschreiben.

## ARC-06 · Autarker Betrieb mit lokalem Dienst

```yaml
area: SYS
chapter: 2
origin: S
scope: Lokale Kommunikationsgrenze
status: Zielvertrag
```

Modellkern und Rechendienst MÜSSEN lokal ohne Cloud-Konto, externes Sprachmodell oder Internetverbindung arbeiten. Wetterprognosen sind optional. Authentifizierung zwischen Dienst und Integration, API-Versionierung und Zeitlimits sind Pflicht.

**Abnahme** Mit getrenntem Internet funktionieren Kern und Dienst ohne Cloud-Konto und externes Sprachmodell. Unauthentifizierte, versionsfalsche und zu spät beantwortete Aufrufe werden separat abgefangen. Wetterausfall beeinträchtigt nur wetterspezifische Funktionen.

## CFG-01 · Stabile IDs und Referenzen

```yaml
area: SYS
chapter: 3
origin: S
scope: Konfigurationsimport und Umbenennung
status: Gruppe
```

Die Verpflichtungen sind in REQ-SYS-0104, REQ-SYS-0105, REQ-SYS-0106, REQ-SYS-0107 einzeln beschrieben.

**Abnahme** Die Einzelabnahmen von REQ-SYS-0104, REQ-SYS-0105, REQ-SYS-0106, REQ-SYS-0107 sind erforderlich.

## REQ-SYS-0104 · Identität bei Umbenennung

```yaml
area: SYS
chapter: 3
origin: S
scope: Konfigurationsimport und Umbenennung
status: Zielvertrag
parent: CFG-01
```

Interne IDs für Räume und Entitätsbindungen bleiben bei Umbenennung stabil.

**Abnahme** Neue Anzeigenamen ändern weder IDs noch die Kreis-, Programm- und Sensorverweise auf die umbenannten Objekte.

## REQ-SYS-0105 · Validierte Referenzen und Aktorzuordnungen

```yaml
area: SYS
chapter: 3
origin: S
scope: Konfigurationsimport und Umbenennung
status: Zielvertrag
parent: CFG-01
```

Die Konfiguration weist unbekannte Referenz-IDs, doppelte Aktorzuordnung und Zuordnung eines Heizkreises zu zwei Pumpengruppen zurück.

**Abnahme** Alle drei Fehlerfälle liefern getrennt je eine eindeutige Konfliktmeldung.

## REQ-SYS-0106 · Topologieobjekte und Pflichtbeziehungen

```yaml
area: SYS
chapter: 3
origin: S
scope: Konfigurationsimport und Umbenennung
status: Zielvertrag
parent: CFG-01
```

Die Installation führt ID, Schemaversion, Zeitzone, Einheiten, Raum- und Kreislisten, Raumkopplungen, Pumpengruppe, Messbindungen, Programme, Parameterprofile und Limits. Ein Raum enthält stabile ID, Anzeigename, Geometrie soweit bekannt, Komfortzone, Temperaturbindung oder Referenzzone, Fenster und Programmbindung. Eine Komfortzone enthält Raumzuordnung, Referenztemperatur oder Sensorfusion und aktive Komfortanforderungen.

**Abnahme** Export/Import erhält die benannten Objektbeziehungen, einschließlich offener Geometriedaten, eines Referenzraums und einer gemeinsam verwendeten Komfortzone.

## REQ-SYS-0107 · Hydraulik und Sensorbindungen im Schema

```yaml
area: SYS
chapter: 3
origin: S
scope: Konfigurationsimport und Umbenennung
status: Zielvertrag
parent: CFG-01
```

Ein Kreis führt Ventil, primären Raum, Emittertyp, optionale Vor-/Rücklaufbindung, Rohrsegmente und Aktorprofil. Ein Rohrsegment enthält Kreis, Raum oder unbeobachteten Bereich, bekannte Länge in m und Reihenfolge sowie Unsicherheit. Die Pumpengruppe enthält Modus, Kreis- und Pumpenbindung, period_s, manuellen Vorlauf, optionale Vorlaufmessung und Sicherheitsprofil. Eine Sensorbindung enthält Entitäts-ID, Messgröße, Quelleneinheit, Umrechnung, Messort, Frische und Kalibrierung.

**Abnahme** Ein Schema-Rundlauf erhält die Beziehungen und lässt unbekannte Länge, Messung und Reihenfolge offen, ohne die restliche Topologie zu verlieren.

## CFG-02 · Gemeinsam geschaltete Heizkreise

```yaml
area: SYS
chapter: 3
origin: S
scope: Zuordnung logischer Ventilausgänge
status: Zielvertrag
```

Jeder Kreis hat genau einen logisch ansteuerbaren Ventilausgang. Wenn ein physischer Ausgang mehrere Ventile gemeinsam schaltet, wird dies als gekoppelte Aktorgruppe mit mehreren Kreisen geführt. Eine unabhängige Regelbarkeit dieser Kreise darf nicht vorgetäuscht werden.

**Abnahme** Zwei Kreise an demselben physischen Ausgang bilden eine gekoppelte Gruppe. Ein Einzelbefehl an nur einen dieser Kreise ist unzulässig.

## CFG-03 · Rohrsensoren und gemeinsame Messquelle

```yaml
area: SYS
chapter: 3
origin: S
scope: Sensorbindung pro Heizkreis
status: Zielvertrag
```

Vorlauf und Rücklauf sind je Kreis separat bindbar. Ein gemeinsamer Vorlaufsensor darf mehreren Kreisen als dieselbe Messquelle zugewiesen werden. Die Messung wird dann nicht mehrfach als unabhängige Information gewichtet. Fehlende Rohrsensoren reduzieren die Modellstufe.

**Abnahme** Vorlauf und Rücklauf sind unabhängig bindbar. Ein gemeinsam gebundener Vorlauf wird im Modell nur als eine unabhängige Quelle gewichtet. Entfernen eines Rohrfühlers senkt die Modellstufe.

## CFG-04 · Metadaten unsicherer Bauparameter

```yaml
area: SYS
chapter: 3
origin: S
scope: Konfigurationsschema für Gebäudedaten
status: Zielvertrag
```

Jeder geschätzte Bauparameter enthält Wert, Einheit, Herkunft, Unsicherheitsbereich, Änderungsdatum und Status: eingegeben, geschätzt, gelernt oder fixiert. Rohrlängen und Gebäudedaten dürfen leer bleiben. Unbekannt ist kein Zahlenwert null.

**Abnahme** Ein geschätzter Parameter wird mit Wert, Einheit, Herkunft, Unsicherheitsintervall, Änderungsdatum und Status exportiert. Fehlende Rohrlänge und Gebäudedaten bleiben explizit unbekannt.

## CFG-05 · Komfortzielkonflikte gemeinsamer Zonen

```yaml
area: SYS
chapter: 3
origin: S
scope: Zusammenfassung offen verbundener Räume
status: Zielvertrag
```

Offen verbundene Räume können eine Komfortzone bilden. Schnittmengen der abgeleiteten Temperaturbänder werden geprüft. Bei Konflikten haben obere Grenzen Vorrang. Raumprioritäten lösen nur die verbleibenden Mindest-/Nominalziele. Eine Zusammenfassung darf keine obere Grenze einer gemessenen Teilzone verdecken. Raummatrix und getrennte Luftknoten bleiben möglich (Kapitel 40).

**Abnahme** Bei widersprüchlichen Programmen bleibt jede gemessene Teilraumobergrenze wirksam. Raumprioritäten verändern nur Mindest- und Nominalziele. Getrennte Luftknoten und Raummatrix bleiben konfigurierbar.

## PAR-01 · Typisierte und versionierte Parameterprofile

```yaml
area: SYS
chapter: 27
origin: S
scope: Zeit, Komfort, Modell und Planung
status: Zielvertrag
```

Wesentliche Zeit-, Komfort-, Modell- und Planerparameter sind über typisierte Profile änderbar. Kapitel 42 und 45 legen Ersatzwerte und Grenzen fest. Defaults werden versioniert, nie still per Update geändert. Nutzerwerte und fixierte Werte haben Vorrang. Unbekannte physische Grenzen erhalten keine scheinbar gemessenen Ersatzdaten.

Im versionierten Ersatzprofil gelten für die Komfortgrenzen minimum_offset_k = 0,5 K und maximum_offset_k = 0,3 K, für Pumpenstart pump_start_strategy = adaptive. Die übrigen Zeit- und Lüftungswerte sind bei EST-01, MPC-01, MPC-02, RUN-02, NFR-01, VNT-01, VNT-03, AIR-09, LRN-03, LRN-08, COM-02, COM-05, VNT-04, VNT-05, DEF-02, MAT-04, ANT-04 und PMP-01 dokumentiert. Standortgebundene Vorlauf-/Belagsgrenzen, Interlock, Polarität, Pumpenmindestzeiten, erforderlicher Durchfluss, Ausfallzeiten, Frostschutz und Luftqualitätsziele werden je Anlage erhoben beziehungsweise konfiguriert.

**Abnahme** Parameterexport zeigt Typ, Einheit, Version und Quellen. Ein Upgrade respektiert Nutzerwerte und fixierte Werte. Nicht ableitbare physische Größen bleiben offen. Profiltabellen lassen sich in der Standardkonfiguration nachvollziehen.

## DEF-01 · Parameterherkunft und Wertevorrang

```yaml
area: SYS
chapter: 42
origin: U
scope: Typisierte Anlagenprofile
status: Zielvertrag
```

Jeder wesentliche Parameter hat Typ, Einheit, Gültigkeitsbereich, Standard, Herkunft, Versionsstand, Unsicherheit und Fixierung. Vorrang: expliziter fixierter Nutzerwert, expliziter Geräte-/Nutzerwert, validierter Lernwert, versionierter Ersatzwert. Lernen verändert keine fixierten Werte. Andere Nutzerwerte nur nach ausdrücklich eingeschalteter Lernfreigabe.

**Abnahme** Konflikte zwischen fixiertem Nutzerwert, Geräte- oder Nutzerwert, Lernwert und Default werden in dieser Reihenfolge aufgelöst. Automatisches Lernen ändert keinen fixierten Wert und sonstige Nutzerwerte nur mit ausdrücklicher Freigabe.

## DEF-02 · Gekennzeichnete Ventilersatzwerte

```yaml
area: SYS
chapter: 42
origin: S
scope: Mechanische Ventilschätzung
status: Zielvertrag
```

Die Ventilwerte sind vorsichtige Modellstartwerte, keine Herstellerdaten. Der Öffnungszustand folgt nach der Totzeit einer Bewegung erster Ordnung. Eine Bereitschaftsschätzung liegt bei Totzeit + 3·Zeitkonstante. Anfängliche Zeitintervalle reichen vom halben bis zum doppelten Ersatzwert. Keine dieser Schätzungen wird als sichere mechanische Rückmeldung bezeichnet.

Das Ventil-Ersatzprofil setzt open_delay_s und close_delay_s auf je 60 s, open_time_constant_s auf 90 s und close_time_constant_s auf 120 s. Bei einer Totzeit a und einer Zeitkonstante τ nähert sich der Zustand nach der Totzeit exponentiell dem Ziel: a_mech(t) = a_target + (a_start − a_target) · exp(−(t − a)/τ) für t ≥ a. Öffnung und Schließung verwenden ihre jeweiligen Profilgrößen.

**Abnahme** Ohne Gerätedaten zeigt das Profil 60/60 s Totzeit und 90/120 s Zeitkonstante mit halbem bis doppeltem Startintervall. Bereitschaft aus Totzeit plus drei Zeitkonstanten bleibt sichtbar geschätzt.

## DEF-03 · Ventilphysik unabhängig vom Startaufschub

```yaml
area: SYS
chapter: 42
origin: S
scope: Modell- und Pumpenparameter
status: Zielvertrag
```

Totzeit, Bewegungsträgheit und Unsicherheitsaufschlag bleiben getrennte Größen. Die Pumpenstartverzögerung ist eine steuerbare Entscheidung und verändert die physikalischen Parameter nicht. Eine ausdrücklich qualifizierte Nullförderfreigabe bleibt wirksam, wenn keine zusätzliche optionale Zeitgrenze für Nullförderbetrieb gesetzt ist. Die übrigen Anlagenlimits gelten weiter.

**Abnahme** Halbierung des Startaufschubs verändert weder Totzeit noch Bewegungsträgheit oder Unsicherheit. Eine explizit geprüfte Nullförderfreigabe bleibt bei nicht gesetzter optionaler Zeitbegrenzung wirksam.

## DEF-04 · Funktionsbezogene Behandlung fehlender Parameter

```yaml
area: SYS
chapter: 42
origin: S
scope: Fähigkeitsstatus
status: Zielvertrag
```

Fehlende Pumpenleistung führt zu Laufzeit als Kostenersatz, nicht zu erfundenen Watt. Fehlende Energieanker deaktivieren absolute kWh. Fehlende Volumina deaktivieren quantitative Luftwechsel. Fehlende Wettermerkmale reduzieren das Modell. Fehlende Rohrlänge verhindert kein empirisches Lernen. Jede Einschränkung erscheint als Fähigkeitsstatus mit Begründung.

**Abnahme** Entfernen von Pumpenleistung, Energieanker, Volumen, Wettermerkmal oder Rohrlänge zeigt je Ursache nur die abhängige Einschränkung. Insbesondere bleibt empirisches Lernen ohne Rohrlänge verfügbar.

## DEF-05 · Wertebereiche und explizite Null

```yaml
area: SYS
chapter: 42
origin: S
scope: Profilvalidierung
status: Zielvertrag
```

Konfiguration validiert endliche Zahlen, nicht negative Offsets/Totzeiten, positive Zeitkonstanten/Volumina und Fristen sowie Wertebereiche der Wahrscheinlichkeiten. Physische Betriebsgrenzen ohne sichere Herleitung bleiben Pflichtangaben. Null ist bei einer zulässigen Totzeit ein echter Wert und darf nicht als fehlend behandelt werden.

**Abnahme** Nicht endliche Werte, negative Offsets/Totzeiten, nicht positive Zeitkonstanten, Volumina und Fristen sowie Wahrscheinlichkeiten außerhalb 0 bis 1 werden abgewiesen. Eine explizite Totzeit null bleibt erhalten.

## DEF-06 · Atomare und revisionsfähige Profile

```yaml
area: SYS
chapter: 42
origin: S
scope: UI, API, Neustart und Migration
status: Zielvertrag
```

Änderungen werden atomar mit Version und Zeitpunkt gespeichert. Laufende Fensterepisoden behalten ihre Schwelle. PWM-Wechsel folgen Kapitel 45. Ein Neustart erhält Fristen, Ausnahmen und Schaltzustände soweit belegbar. Upgrade und Migration überschreiben keine vorhandenen Werte durch neue Defaults. Alle Profile lassen sich über UI und dokumentierte API bearbeiten.

**Abnahme** Update erscheint mit Version und Zeit in beiden Schnittstellen. Laufende Fensterschwelle und Fristen bleiben erhalten. PWM-Wechsel berücksichtigt Mindestzeiten. Neustart rekonstruiert belegbare Zustände, Migration überschreibt keinen bestehenden Wert durch einen neuen Default.
