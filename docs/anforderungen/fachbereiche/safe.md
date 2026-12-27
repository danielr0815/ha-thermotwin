# Sicherheit und lokale Betriebszustände

Diese Datei dokumentiert die Anforderungen des Zielvertrags 1.1. Die Abnahmekriterien beschreiben die vorgesehenen Nachweise für diesen Zielstand.

## SAFE-01 · Erforderliches Sicherheitsprofil

```yaml
area: SAFE
chapter: 11
origin: S
scope: Aktive Übernahme
status: Zielvertrag
```

Vor aktiver Übernahme benötigt die Anlage ein Profil für Vorlauf-/Belagsgrenzen, Interlock, Pumpenbetrieb einschließlich erlaubtem Nullförderbetrieb, Aktor-Ausfallzustände und HA-Ausfallstrategie. Modell-, Komfort- und Softwareparameter erhalten Ersatzwerte nach Kapitel 42. Nicht ableitbare physische Grenzwerte werden nicht erfunden.

**Abnahme** Vor Übernahme jeden Profilbestandteil einzeln entfernen. Fehlende nicht ableitbare physische Grenzen blockieren die betroffene Freigabe und werden nicht aus Modell-Defaults ergänzt.

## SAFE-02 · Vorrang physischer Grenzen

```yaml
area: SAFE
chapter: 11
origin: S
scope: Komfort, Optimierung und Lernversuche
status: Zielvertrag
```

Physische Grenzwerte haben Vorrang vor Komfort, Nominaltemperatur, Energiesparen und Lernexperimenten. Die Werte werden nicht aus bisherigen Maximalmessungen oder der früheren Mischereinstellung abgeleitet. Betrieb oberhalb eines Grenzwerts wird nicht durch einen Modellvorteil gerechtfertigt.

**Abnahme** Simulierte Grenzverletzung bleibt für Komfort-, Lern- und Energiesparanforderungen gesperrt. Vorher gemessener Maximalwert oder alte Mischereinstellung wird nicht zum Sicherheitsgrenzwert.

## SAFE-03 · Belaggrenze und qualifizierter Vorlauf

```yaml
area: SAFE
chapter: 11
origin: S
scope: Flächenheizung ohne Oberflächenfühler
status: Zielvertrag
```

Die Software darf eine zulässige Bodenoberflächentemperatur nicht allein durch einen unvalidierten geschätzten Bodenzustand garantieren. Ohne Oberflächenfühler muss das Anlagenprofil eine unabhängig begrenzte Vorlauftemperatur und die dazu geprüfte Belagverträglichkeit enthalten. Das Modell liefert zusätzlich Warnungen.

**Abnahme** Mit latentem Bodenzustand allein ist die Übernahme gesperrt. Für ein Profil ohne Fühler sind unabhängige Vorlaufbegrenzung und geprüfte Belagverträglichkeit erforderlich. Eine Modellwarnung bleibt als Schätzung markiert.

## SAFE-04 · Abschaltung und Verriegelung

```yaml
area: SAFE
chapter: 11
origin: S
scope: Übertemperatur und Hardware-Interlock
status: Gruppe
```

Die Verpflichtungen sind in REQ-SAFE-0100, REQ-SAFE-0101 einzeln beschrieben.

**Abnahme** Die Einzelabnahmen von REQ-SAFE-0100, REQ-SAFE-0101 sind erforderlich.

## REQ-SAFE-0100 · Unmittelbarer Abschaltauftrag

```yaml
area: SAFE
chapter: 11
origin: S
scope: Übertemperatur und Hardware-Interlock
status: Zielvertrag
parent: SAFE-04
```

Gemessene Übertemperatur oder aktiver Hardware-Interlock muss die Integration unmittelbar zu einem Pumpen-Aus-Auftrag und zur Sperre weiterer Heizanforderungen veranlassen.

**Abnahme** Injektion beider Ereignisse löst jeweils Pumpen-Aus und Sperre aus. NFR-02 beschreibt die messbare Lasttestfrist.

## REQ-SAFE-0101 · Verriegelung und Wiederfreigabe

```yaml
area: SAFE
chapter: 11
origin: S
scope: Übertemperatur und Hardware-Interlock
status: Zielvertrag
parent: SAFE-04
```

Ein Abschaltereignis aus Übertemperatur oder Interlock wird verriegelt. Eine Wiederfreigabe setzt das erfüllte Rücksetzkriterium voraus. Automatische Wiederfreigabe ist nur mit einer expliziten Anlagenprofilfreigabe zulässig.

**Abnahme** Ohne erfülltes Rücksetzkriterium bleibt die Anlage gesperrt. Nach erfülltem Kriterium erfolgt im Standardfall manuelle Wiederfreigabe und nur beim entsprechend konfigurierten Testprofil automatische Rückkehr.

## SAFE-05 · Ausfall kritischer Messungen

```yaml
area: SAFE
chapter: 11
origin: S
scope: Aktorsperre nach Frist
status: Zielvertrag
```

Eine fehlende kritische Messung führt nach der standortspezifischen Ausfallzeit zur Sperre der davon abhängigen Aktoren. Eine unabhängige, qualifizierte Ersatzmessung kann übernehmen. Der zuletzt gemessene Wert darf nicht zeitlich unbegrenzt eine Pumpenfreigabe rechtfertigen.

**Abnahme** Nach Überschreiten der hinterlegten Ausfallzeit sperrt die Integration abhängige Aktoren. Eine unabhängige qualifizierte Ersatzmessung erhält die Freigabe, ein alter Messwert allein genügt nicht.

## SAFE-06 · Frostschutz innerhalb der Verriegelungen

```yaml
area: SAFE
chapter: 11
origin: S
scope: Priorisierte Schutzanforderung
status: Zielvertrag
```

Ein Frostschutzbedarf darf als priorisierte Anforderung konfiguriert werden, bleibt aber unter allen Anlagenverriegelungen. Bei nicht sicher ausführbarer Frostschutzanforderung wird gewarnt. Ein Softwaredienst ohne funktionierende Aktoren und Sensoren garantiert keinen Frostschutz.

**Abnahme** Eine Frostschutzanforderung wird bei erfüllten Voraussetzungen priorisiert. Bei aktiver Verriegelung bleibt sie unausgeführt und eine Warnung erscheint.

## SAFE-07 · Durchfluss bis zum bestätigten Pumpenstillstand

```yaml
area: SAFE
chapter: 11
origin: S
scope: Misslungene Pumpenabschaltung
status: Zielvertrag
```

Bei nicht bestätigtem Pumpen-Aus bleiben die nach Anlagenprofil erforderlichen Durchflusswege offen. Die Vorgabe, nicht gegen geschlossene Ventile zu arbeiten, gilt nur für Profile ohne erlaubten Nullförderbetrieb. Störungen und notwendige Eingriffe werden in beiden Fällen angezeigt.

**Abnahme** Ohne Pumpen-Aus-Bestätigung hält ein durchflusspflichtiges Profil erforderliche Ventile offen. Beide Profilvarianten melden Störung und notwendige Maßnahme.

## SAFE-08 · Ausfallstrategie für unbeaufsichtigte interne PWM

```yaml
area: SAFE
chapter: 11
origin: S
scope: Lokaler Watchdog und Hardwareprüfung
status: Zielvertrag
```

Ein lokaler Hardware-Watchdog oder eine gleichwertig qualifizierte Ausfallstrategie MUSS für unbeaufsichtigten INTERNAL_PWM-Betrieb vorliegen. Er bringt die Anlage bei ausbleibender Steuerung in den geprüften Zustand. Ein periodisch gesendeter Sollwert ist ohne Timeoutfunktion kein Watchdog.

**Abnahme** Bei unterbrochener Steuerverbindung erreicht die Hardware innerhalb ihrer qualifizierten Frist den geprüften Zustand. Ein Sollwert ohne Timeout reicht für die Freigabe nicht aus.

## RUN-01 · Sicherer Neustart der Ablaufsteuerung

```yaml
area: SAFE
chapter: 12
origin: S
scope: Integrationsneustart während eines Impulses
status: Zielvertrag
```

Nach Neustart werden alte Pumpenimpulse niemals blind fortgesetzt. Die Integration fordert zunächst den qualifizierten sicheren Zustand an, liest aktuelle Signale, verwirft abgelaufene Pläne und beginnt erst nach Zustandsabgleich eine neue Sequenz.

**Abnahme** Mit aktivem Altimpuls und abgelaufenem Plan startet die Integration im qualifizierten sicheren Zustand, liest aktuelle Signale und plant erst nach Zustandsabgleich neu.

## RUN-02 · Annahmefrist und Ausführungslease

```yaml
area: SAFE
chapter: 12
origin: S
scope: Lokale Ausführung befristeter Pläne
status: Zielvertrag
```

Die Annahmegültigkeit eines Plans ist parametrierbar, Standard zehn Minuten. Seine lokale Ausführung endet spätestens am Ende der angenommenen Periode oder bei execution_lease_s, Standard 1800 s. Ohne neuen Plan folgt an der nächsten zulässigen Grenze FALLBACK. Die Lease begrenzt auch sehr lange PWM-Perioden. Kritische Störungen unterbrechen sofort.

**Abnahme** Ein 601 s nach Erzeugung angebotener Altplan wird beim Standard abgewiesen. Auch bei einer 3600-s-Periode endet die Standard-Ausführung spätestens nach 1800 s. Ohne neuen Plan folgt am zulässigen Übergang FALLBACK. Eine kritische Störung unterbricht früher.

## RUN-03 · Begrenzte Nominalregelung bei Rückfall

```yaml
area: SAFE
chapter: 12
origin: S
scope: FALLBACK
status: Zielvertrag
```

FALLBACK ist eine begrenzte Hystereseregelung um den Nominalwert mit Trend-/Nachwärmeabschaltung vor T_max. Lüftungszustände, relative Offsets und Auslaufphasen gelten auch hier. Energieeinsparung darf nicht dauerhaft T_min als Regelziel verwenden. Anlagenprofil und maximale Pulsdauer begrenzen die Ausführung. Fehlende Modellgüte wird angezeigt.

**Abnahme** Bei Dienstverlust regelt die Integration mit Hysterese um Nominal und schaltet vor vorhergesagter Obergrenze ab. Relative Offsets, Lüftung, Auslauf und maximale Pulsdauer bleiben wirksam. Die fehlende Modellgüte wird angezeigt.

## RUN-04 · Rückfall bei fehlender Raumtemperatur

```yaml
area: SAFE
chapter: 12
origin: S
scope: Zonenweise Eingangsverfügbarkeit
status: Zielvertrag
```

Ohne brauchbare Raumtemperatur ist kein normaler Raum-Fallback zulässig. Betroffene Kreise werden gesperrt oder dem vorab konfigurierten begrenzten Referenzzonenbetrieb zugeordnet. Gesunde Räume dürfen nur bei weiterhin erfüllten gemeinsamen Hydraulikbedingungen weiterlaufen.

**Abnahme** Ohne Temperatur bleibt normaler Fallback für den betroffenen Kreis gesperrt. Nur ein vorbereiteter begrenzter Referenzbetrieb kann übernehmen. Gesunde Räume laufen weiter, wenn ihre gemeinsame Hydraulik geprüft bleibt.

## RUN-05 · Teilweiser Ausfall optionaler Eingänge

```yaml
area: SAFE
chapter: 12
origin: S
scope: Wetter, Präsenz und Luftqualität
status: Zielvertrag
```

Fehlende Wetterprognose führt zur Persistenzprognose mit größerer Unsicherheit, fehlende Präsenz oder Luftqualität deaktiviert nur die abhängige Funktion. Ein fehlender Luftqualitätssensor darf die Temperaturregelung nicht pauschal abschalten.

**Abnahme** Fehlendes Wetter erzeugt eine Persistenzprognose mit breiterem Band. Ausfall von Präsenz oder Luftqualität deaktiviert lediglich die zugehörigen Funktionen.

## RUN-06 · Protokollierte Zustandsübergänge

```yaml
area: SAFE
chapter: 12
origin: S
scope: Lokale Zustandsmaschine und Wiederfreigabe
status: Gruppe
```

Die Verpflichtungen sind in REQ-SAFE-0102, REQ-SAFE-0103 einzeln beschrieben.

**Abnahme** Die Einzelabnahmen von REQ-SAFE-0102, REQ-SAFE-0103 sind erforderlich.

## REQ-SAFE-0102 · Protokollierte Zustandsübergänge

```yaml
area: SAFE
chapter: 12
origin: S
scope: Lokale Zustandsmaschine und Wiederfreigabe
status: Zielvertrag
parent: RUN-06
```

Für jeden Zustand und jeden Übergang sind `reason_code`, Zeitpunkt und betroffene Objekte nachvollziehbar. Eine dokumentierte Rücksetzprüfung ist nach FAULT erforderlich. Netzwerkverfügbarkeit reaktiviert keine früheren Aktoraufträge.

**Abnahme** Prüfe alle drei Angaben bei einer Zustandsabfrage ohne Wechsel und beim Übergang in FAULT. Stelle danach die Verbindung wieder her und prüfe Protokoll, anhaltende Sperre und Rücksetzprüfung.

## REQ-SAFE-0103 · Semantik der Betriebszustände

```yaml
area: SAFE
chapter: 12
origin: S
scope: Lokale Zustandsmaschine und Wiederfreigabe
status: Zielvertrag
parent: RUN-06
```

SETUP bearbeitet unvollständige Einrichtung ohne automatische Stellbefehle. OBSERVE liefert Daten, Prognosen und Modellvergleich ohne Schreibrecht. READY meldet bestandene Übernahmevoraussetzungen. CONTROL führt gültige Pläne aus. FALLBACK nutzt bei fehlender Modell- oder Optimiererfreigabe die lokale begrenzte Regelung. FAULT führt die geprüfte Abschaltsequenz aus. MANUAL begrenzt zeitlich die Bedienung unter denselben Anlagenlimits. OFF sperrt normale Heizung und kennzeichnet separat konfigurierten Frostschutz.

**Abnahme** Eine Übergangsmatrix deckt für jeden Zustand Eintritt, Schreib-/Ablaufbefugnis und Sperre bei ungültigen Voraussetzungen mit simulierter Uhr ab.

## NFR-02 · Reaktion unter Nebenlast

```yaml
area: SAFE
chapter: 26
origin: S
scope: Integrationsprozess und lokales Sicherheitsereignis
status: Zielvertrag
```

Die Integration darf den HA-Ereignisablauf nicht durch Training, große History-Abfragen oder blockierende Datei-/Netzoperationen blockieren. Reaktionen auf lokal empfangene Sicherheitsereignisse müssen im Lasttest innerhalb von zwei Sekunden den Abschaltauftrag auslösen. Zusätzliche Hardwarelatenz wird getrennt gemessen.

**Abnahme** Bei gleichzeitigem Training und History-Import wird innerhalb von 2 s nach Empfang eines Sicherheitsereignisses der Abschaltauftrag ausgelöst. Die zusätzliche Hardwarelatenz wird separat ausgewiesen.

## NFR-08 · Getrennte Simulation und Realausführung

```yaml
area: SAFE
chapter: 26
origin: S
scope: Testumgebung und Aktorschnittstellen
status: Zielvertrag
```

Sicherheitsrelevante Zustandsmaschine, Zeitpläne und Aktoradapter müssen deterministisch mit simulierter Uhr testbar sein. Simulation, History-Replay und realer Aktorbetrieb sind technisch getrennt. Tests dürfen keine produktiven HA-Aktoren adressieren.

Prüfnachweise enthalten in maschinenlesbarer Form Testversion, Konfigurationshash, Softwareversion, tatsächliche und erwartete Ergebnisse, Eingaben und Dauer. Vor-Ort-Nachweise zu Polarität, Sicherheitsabschaltung, Durchfluss und Energiebilanz verwenden elektrische, hydraulische oder Wärmemessung entsprechend der jeweiligen Messgrenze. Simulierte Tests können diese Inbetriebnahmenachweise ergänzen.

**Abnahme** Zustandsmaschine, Zeitpläne und Adapter bestehen wiederholbare Tests mit simulierter Uhr. Simulation und Replay können keine produktiven HA-Aktoren ansprechen. Der Prüfbericht enthält die genannten Nachweisfelder, und die Vor-Ort-Hardwarefreigabe hat eigene Messwerte.
