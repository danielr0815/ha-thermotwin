# Aktoren und hydraulische Ablaufplanung

Diese Datei dokumentiert die Anforderungen des Zielvertrags 1.1. Die Abnahmekriterien beschreiben die vorgesehenen Nachweise für diesen Zielstand.

## TIM-03 · Monotone Pumpenperioden

```yaml
area: ACT
chapter: 7
origin: S
scope: Systemuhr und Neustart
status: Zielvertrag
```

Pumpenperioden werden über eine gespeicherte UTC-Epoche und innerhalb eines laufenden Prozesses mit monotoner Zeit geführt. Sommerzeitwechsel verändern die konfigurierte Periodendauer nicht. Bei einem Uhrsprung größer 30 Sekunden werden zukünftige Befehle verworfen und sicher neu geplant.

**Abnahme** Bei Zeitumstellung bleiben Periodenabstände unverändert. Ein Uhrsprung von 31 s verwirft künftige Befehle und löst gesicherte Neuplanung aus. Die UTC-Epoche ist nach Neustart verfügbar.

## ACT-01 · Binäre Ventilbefehle und Polarität

```yaml
area: ACT
chapter: 8
origin: U
scope: Ventiladapter
status: Zielvertrag
```

Ventile werden ausschließlich mit logischen Befehlen 0 und 100 Prozent angesteuert. Ein Aktoradapter übersetzt diese in die erforderlichen HA-Aktionen. Öffnen/Schließen wird ausdrücklich auf stromlos geschlossen oder stromlos offen abgebildet. Der Zahlenwert allein beweist keine physische Stellung.

**Abnahme** Für stromlos offen und stromlos geschlossen entsteht jeweils die richtige HA-Aktion aus 0 oder 100 %. Der Adapter lehnt Zwischenwerte ab und bestätigt aus dem Zahlenwert keine mechanische Stellung.

## ACT-02 · Externe Pumpen-PWM

```yaml
area: ACT
chapter: 8
origin: U
scope: Pumpenmodus EXTERNAL_DUTY
status: Zielvertrag
```

EXTERNAL_DUTY verwendet den vorhandenen Pumpen-DutyCycle von 0 bis 100 Prozent. Die vorhandene Hardware beziehungsweise Automation erzeugt daraus die PWM. Die neue Regelung erzeugt in diesem Modus keine zweite PWM. Ventile bleiben während der gewählten Freigabe auf 0 oder 100 Prozent.

**Abnahme** Ein Auftrag von 37 % wird als DutyCycle weitergegeben. Der Adapter erzeugt keine eigenen Pumpenflanken und schreibt an Ventile ausschließlich 0 oder 100 %.

## ACT-03 · Interne Pumpen-PWM

```yaml
area: ACT
chapter: 8
origin: U
scope: Pumpenmodus INTERNAL_PWM
status: Zielvertrag
```

INTERNAL_PWM schreibt ausschließlich 0 oder 100 Prozent an den Pumpenadapter. Die Grundperiode period_s ist konfigurierbar, Standard 1800 Sekunden. Ein interner DutyCycle bleibt Planungsgröße und wird nicht als Zwischenwert an den Aktor gesendet. Periodenwechsel erfolgen kontrolliert nach Kapitel 45.

**Abnahme** Ein geplanter DutyCycle von 37 % erzeugt am Pumpenadapter ausschließlich 0 und 100 %. Die Periode ist standardmäßig 1800 s, akzeptiert gültige Änderungen und wechselt unter Einhaltung der Aktormindestzeiten.

## ACT-04 · Qualifizierung der Pumpenendpunkte

```yaml
area: ACT
chapter: 8
origin: S
scope: Inbetriebnahme des Pumpenadapters
status: Zielvertrag
```

Vor Freigabe von INTERNAL_PWM MUSS der Adapter nachweisen, dass 0 und 100 innerhalb einer qualifizierten Befehlslatenz wirksam werden und keine unbekannte Rest-PWM überlagert bleibt. Ist das nicht gegeben, wird dieser Modus gesperrt. EXTERNAL_DUTY bleibt nur bei geprüftem Abschaltverhalten möglich.

Ein Wechsel des Pumpenmodus verwirft den laufenden Plan, fordert Pumpen-Aus an und prüft Stillstand gemäß Adapter. Erst nach Herstellung des zulässigen hydraulischen Ausgangszustands wird der Modus gespeichert und neu geplant. Die bisherige externe PWM-Phase wird nur mit Nachweis übernommen.

**Abnahme** Verzögertes oder von unbekannter Rest-PWM überlagertes 0/100-Signal sperrt INTERNAL_PWM. EXTERNAL_DUTY bleibt nur nach separat bestandenem Abschalttest verfügbar. Ein Moduswechsel verwirft den Altplan und wartet mit der Umschaltung auf bestätigten Stillstand und einen hydraulisch zulässigen Ausgangszustand.

## ACT-05 · Befehl, Quittung und Wirkung

```yaml
area: ACT
chapter: 8
origin: S
scope: Aktorstatus und Diagnose
status: Zielvertrag
```

Adapter liefern getrennte Zustände für command_requested, command_acknowledged, electrical_state und hydraulic_state_estimated. Ein erfolgreicher HA-Aktionsaufruf ist keine Pumpenlauf- oder Durchflussbestätigung. Nicht messbare Zustände bleiben als geschätzt gekennzeichnet.

**Abnahme** Eine HA-Quittung ohne Rückmeldung setzt nur den Quittungsstatus. Elektrische Messung und hydraulische Schätzung werden separat aktualisiert. Nicht messbare Zustände sind als Schätzung markiert.

## ACT-06 · Gültigkeit und Wiederholungen von Befehlen

```yaml
area: ACT
chapter: 8
origin: S
scope: Aktorprotokoll und Planwechsel
status: Zielvertrag
```

Jeder Befehl besitzt command_id, generation, valid_until und target_state. Befehle sind idempotent. Verspätete Bestätigungen aus einer alten Generation dürfen keinen inzwischen verworfenen Plan reaktivieren. Wiederholungen sind auf drei Versuche innerhalb der konfigurierten Latenzgrenze begrenzt.

**Abnahme** Doppelte command_id wirkt einmal. Eine Bestätigung einer alten Generation aktiviert keinen Plan. Nach valid_until wird verworfen. Ein verzögerter Fehlerfall erzeugt höchstens drei Versuche innerhalb der Latenzgrenze.

## ACT-07 · Zeit- und Ausfallprofile für Aktoren

```yaml
area: ACT
chapter: 8
origin: S
scope: Ventil- und Pumpenparameter
status: Zielvertrag
```

Ventilprofil: open_delay_s, close_delay_s, open_time_constant_s, close_time_constant_s, minimum_dwell_s, Polarität, Rückmeldung und Unsicherheit. Pumpenprofil: Latenz, Mindestlauf-/Pausenzeit, no_flow_operation_allowed und Abschaltverhalten. Fehlende Modellzeiten verwenden gekennzeichnete Ersatzwerte. Nur nicht ersetzbare Betriebsgrenzen blockieren Funktionen (Kapitel 42).

**Abnahme** Jedes genannte Ventil-/Pumpenprofilfeld ist konfigurierbar und lesbar. Fehlende Modellzeiten verwenden gekennzeichnete Ersatzwerte, ein fehlendes unersetzbares Betriebslimit sperrt die betroffene Funktion.

## PWM-01 · Periodenraster und Soll-Laufzeit

```yaml
area: ACT
chapter: 9
origin: S
scope: Synchronisierte Pumpenplanung
status: Zielvertrag
```

Für eine konstante konfigurierte Periode P = period_s gilt [t₀ + k·P, t₀ + (k+1)·P). Bei DutyCycle d in Prozent beträgt die angeforderte Pumpenlaufzeit P·d/100 Sekunden. Standard P = 1800 s. Im Normalbetrieb höchstens ein zusammenhängender Pumpenimpuls je Periode. Null Prozent bedeutet keinen Impuls.

**Abnahme** Für P = 1500 s und d = 32 % beträgt die angeforderte Laufzeit 480 s. An jeder Rastergrenze entsteht höchstens ein zusammenhängender Normalimpuls je Periode. Bei d = 0 % entsteht keiner.

## PWM-02 · Gemeinsame Wahl von Kreisen und Impuls

```yaml
area: ACT
chapter: 9
origin: S
scope: Hydraulische PWM-Planung
status: Zielvertrag
```

Der Planer wählt Kreismenge, Ventilvorlaufzeit, Pumpenstart und Laufzeit gemeinsam. Bei no_flow_operation_allowed=true darf die Pumpe gleichzeitig mit den Ventilen oder vor sicherer Öffnung anlaufen. Vollständiges Abwarten ist dann eine Optimierungsoption. Ohne diese Anlageneigenschaft gilt der geprüfte Durchflussnachweis (Kapitel 45).

**Abnahme** Ein Plan liefert Kreismenge, Vorbereitung, Pumpenstart und Laufzeit zusammen. Mit geprüfter Nullförderfähigkeit kann vor Vollöffnung gestartet werden, ohne sie erst nach geeignetem Durchflussnachweis.

## PWM-03 · Ventilnachlauf und letzte Durchflussstrecke

```yaml
area: ACT
chapter: 9
origin: S
scope: Ende eines Pumpenimpulses
status: Zielvertrag
```

Ventil-Schließverzögerungen werden auch bei einem Befehl von null Prozent weiter modelliert. Die Pumpe muss vor dem letzten Durchflussweg nur dann ausgeschaltet sein, wenn das Anlagenprofil einen offenen Weg verlangt. Unbeabsichtigtes Weiterheizen abgewählter Räume bleibt in beiden Fällen eine Planungsbedingung.

**Abnahme** Mit Schließbefehl bleibt die mechanische Schließdynamik sichtbar. Ein Profil mit Mindestdurchfluss beendet Pumpenbetrieb vor Verlust des letzten Wegs. Beide Profilvarianten prüfen zusätzliche Wärme in abgewählten Räumen.

## PWM-04 · Vorbereitung vor der Periode

```yaml
area: ACT
chapter: 9
origin: S
scope: Pumpenzeitbudget und Protokoll
status: Zielvertrag
```

Ventilvorbereitung darf vor der Pumpenperiode stattfinden. Ein gewählter späterer Start wird am Periodenende begrenzt. Verlorene Laufzeit wird nicht ungeprüft nachgeholt. Angeforderter und realisierter Pumpen-DutyCycle sowie geschätzte Zeit mit wirksamem Durchfluss werden getrennt protokolliert.

**Abnahme** Ein Ventil darf vor Periodenbeginn vorbereitet werden. Bei einem späten Pumpenstart begrenzt das Periodenende die Laufzeit. Soll-DutyCycle, Ist-DutyCycle und wirksame Durchflusszeit erscheinen getrennt, Restlaufzeit wird nicht ungeprüft übertragen.

## PWM-05 · Kontinuierlicher Pumpenbetrieb

```yaml
area: ACT
chapter: 9
origin: S
scope: Volllast und Kreismengenwechsel
status: Zielvertrag
```

Bei 100 Prozent und unveränderter Kreismenge darf die Pumpe über Periodengrenzen durchlaufen. Gruppenwechsel verursachen nur die nach Anlagenprofil und Wärmeplanung erforderlichen Pausen. Ein früher Pumpenstart macht geschlossene Kreise nicht sofort wirksam. Der Planer bewertet den tatsächlichen Wärmeverlauf.

**Abnahme** Bei 100 % und gleicher Gruppe bleibt durchgehender Betrieb möglich. Ein Gruppenwechsel erzeugt nur die geprüfte Pause. Bei früherem Start wächst die Heizwirkung mit tatsächlicher Ventilöffnung.

## PWM-06 · Mindestlaufzeit und Mindestpause

```yaml
area: ACT
chapter: 9
origin: S
scope: Ausführbare Pumpenimpulse
status: Zielvertrag
```

Positive Laufzeiten unter minimum_on_s werden nicht ausgeführt. Der Optimierer wählt einen zulässigen größeren Impuls oder null anhand der Komfortprognose. Keine unkontrollierte Akkumulation eines Wärme- oder Laufzeitdefizits über viele Perioden. Eine erforderliche Pause unter minimum_off_s verhindert den nächsten Start.

**Abnahme** Ein positiver Impuls unter minimum_on_s wird durch null oder einen zulässigen Impuls ersetzt. Mehrperiodentests zeigen keine unkontrollierte Defizitakkumulation. Eine zu kurze Pause verhindert den Folgeimpuls.

## HYD-01 · Anlagenspezifischer Durchflussnachweis

```yaml
area: ACT
chapter: 10
origin: U
scope: Startfreigabe für die Pumpe
status: Zielvertrag
```

Die Ablaufsteuerung verlangt für Anlagen ohne Nullförderfreigabe einen qualifizierten Durchflussweg, belegt durch Durchflussmessung, Bypass oder geprüfte Kreiskombination. Die Profilfreigabe für Betrieb ohne gesicherten Durchfluss ist nach PMP-02 anlagenspezifisch.

**Abnahme** Je ein Profil ohne Nullförderfreigabe mit qualifizierter Messung, geprüftem Bypass oder geprüfter Kreiskombination darf starten. In einem vierten Fall ohne einen dieser Nachweise bleibt der Start gesperrt. Die Nullförderfreigabe wird gesondert nach PMP-02 geprüft.

## HYD-02 · Kreismenge während des Impulses

```yaml
area: ACT
chapter: 10
origin: S
scope: Hydraulischer Grundalgorithmus
status: Zielvertrag
```

Die beauftragte Kreismenge bleibt im Grundalgorithmus während eines Impulses konstant. Ihre mechanischen Öffnungen dürfen sich dabei entwickeln. Raumleistungen entstehen durch Kreismengen und Pumpenimpulse über mehrere Perioden. Feinere Gruppenwechsel sind zulässig, wenn Hydraulik, Ventilnachlauf und sämtliche oberen Raumgrenzen geprüft werden.

**Abnahme** Der Grundalgorithmus hält die beauftragte Gruppe im Impuls konstant, während das Modell mechanische Bewegungen fortschreibt. Eine feinere Schaltung wird nur freigegeben, wenn Nachlauf, Hydraulik und alle Obergrenzen eingehalten werden.

## HYD-03 · Unterschiedliche Kreiswirkungen

```yaml
area: ACT
chapter: 10
origin: S
scope: Gemeinsame Pumpengruppe
status: Zielvertrag
```

Der Planer berücksichtigt unterschiedliche Durchflüsse, Ventilverzögerungen und gemeinsame Pumpenwirkung. Heizkreisanteile dürfen nicht aus der Anzahl geöffneter Kreise gleich verteilt werden. Mehrere immer gemeinsam geschaltete Kreise bleiben als identifizierbare Gruppe zusammengefasst.

**Abnahme** Zwei Kreise mit unterschiedlichen effektiven Durchflüssen liefern unterschiedliche Wärmeanteile. Gemeinsam angesteuerte Kreise bleiben bei fehlender unabhängiger Anregung eine identifizierbare Gruppe.

## HYD-04 · Gruppenwechsel unter externer PWM

```yaml
area: ACT
chapter: 10
origin: S
scope: EXTERNAL_DUTY bei unsicherer Phase
status: Zielvertrag
```

In EXTERNAL_DUTY bleibt die externe PWM-Phase gegebenenfalls unbekannt. Für einen zuverlässig zeitlichen Gruppenwechsel wird zunächst DutyCycle null gesetzt. Der anschließende Start darf bei erlaubtem Nullförderbetrieb schon während der Ventilöffnung erfolgen. Ein bekanntes Pumpen-Aus ist weiterhin Voraussetzung für einen kontrollierten Moduswechsel.

**Abnahme** Bei unbekannter externer Phase geht DutyCycle auf null, bevor die zeitliche Gruppe wechselt. Wiederanlauf vor bestätigter Ventilöffnung folgt der Profilfreigabe. Ein Pumpenmoduswechsel wartet auf bestätigtes Pumpen-Aus.

## HYD-05 · Mindestdurchfluss ohne Überheizung

```yaml
area: ACT
chapter: 10
origin: S
scope: Hydraulische Machbarkeit
status: Zielvertrag
```

Ein Mindestdurchfluss gilt nur, soweit ihn das Anlagenprofil verlangt. Er darf nicht durch beliebiges Aufheizen zusätzlicher Räume hergestellt werden. Ist keine zulässige Kombination verfügbar, wird die Anforderung als nicht erfüllbar gemeldet. Erlaubter Pumpenbetrieb ohne Durchfluss ist keine Behauptung wirksamer Heizleistung.

**Abnahme** Ein Raum nahe seiner Obergrenze wird nicht allein zur Herstellung von Mindestdurchfluss zugeschaltet. Ist keine zulässige Gruppe vorhanden, wird der Bedarf als nicht erfüllbar gemeldet. Nullfluss ergibt keinen wirksamen Heizbeitrag.

## HYD-06 · Planersatz während Ventilbewegungen

```yaml
area: ACT
chapter: 10
origin: S
scope: Laufende hydraulische Sequenz
status: Zielvertrag
```

Neue Pläne dürfen bereits gestartete Ventilbewegungen nicht als rückgängig gemacht betrachten. Die Ablaufsteuerung führt ihren geschätzten mechanischen Zustand fort. Ein neuer Plan ersetzt nur noch nicht ausgeführte Schritte. Sicherheitsunterbrechungen bleiben jederzeit möglich.

Der deterministische Grundablauf prüft Messzustände, Freigaben und Planversion, ermittelt gültige Zielbänder und Wärmespeicher und erzeugt hydraulisch zulässige Kandidaten. Nach Bewertung von Wärmewirkung und Unsicherheit wählt er einen zulässigen befristeten Plan. Er protokolliert Ventilvorbereitung, Start und Pumpenimpuls, prüft Verriegelung, Messfrische und Startfreigabe unmittelbar vor der Ausführung und bricht bei Störungen ab. Neue Daten lösen eine erneute Planung aus.

**Abnahme** Ein neuer Plan startet aus dem geschätzten Ventilzustand des alten Plans und ersetzt nur künftige Schritte. Ein unabhängiger Interlock kann auch die laufende Sequenz unterbrechen. Eine am Startzeitpunkt ungültig gewordene Messung oder blockierte Freigabe verhindert den Impuls.

## PMP-01 · Änderbare Periodendauer

```yaml
area: ACT
chapter: 45
origin: U
scope: Pumpenmodi und DutyCycle-Abrechnung
status: Zielvertrag
```

period_s ist ein wesentlicher konfigurierbarer Anlagenparameter mit Standard 1800 s. Positive ganzzahlige Sekunden werden gegen Mindestlauf- und Pausenzeiten sowie ausführbare Impulse geprüft. Beide Pumpenmodi bleiben unterstützt und Ventilbefehle bleiben binär. Angeforderter und realisierter DutyCycle beziehen sich auf die dokumentierte tatsächliche Periode.

**Abnahme** Positive ganzzahlige Sekunden werden gegen Mindestzeiten validiert. Eine gültige neue Periode ändert den Bezugszeitraum der DutyCycle-Angaben. Beide Modi und binäre Ventile bleiben darstellbar.

## PMP-02 · Explizite Nullförderfreigabe

```yaml
area: ACT
chapter: 45
origin: U
scope: Anlagenprofil und Pumpenstart
status: Zielvertrag
```

Das Anlagenprofil enthält no_flow_operation_allowed. Ist ein Start ohne sicher geöffnete Ventile ausdrücklich anlagenspezifisch qualifiziert, ist vollständiges Abwarten vor dem Pumpenstart optional. Bei unbekannten Anlagen gilt zunächst false und die Pumpe wartet auf einen ausreichend freigegebenen Durchflussweg. Eine optionale max_no_flow_s begrenzt freigegebenen Nullförderbetrieb. Sonstige Anlagenlimits gelten weiter.

**Abnahme** Ohne gesetzte Freigabe verlangt die Anlage einen qualifizierten Durchflussweg. Mit bestätigter Freigabe ist Start vor vollständiger Öffnung möglich. Konfiguriertes max_no_flow_s begrenzt den Betrieb und bleibt optional.

## PMP-03 · Pumpenstartstrategien und Restbereitschaft

```yaml
area: ACT
chapter: 45
origin: S
scope: Planung bereits vorbereiteter Ventile
status: Zielvertrag
```

pump_start_strategy unterstützt adaptive, immediate, fractional und wait. Bezug ist die längste noch verbleibende obere Bereitschaftszeit der gewählten Ventile: obere Totzeit + 3×obere Zeitkonstante abzüglich erfolgter Vorbereitung. immediate wartet null, fractional einen Anteil start_fraction zwischen 0 und 1, wait die ganze Zeit. adaptive vergleicht Modellkandidaten. Ohne belastbares Modell gilt hier fractional mit 0,5. Bereits offene Ventile benötigen keine neue Wartezeit. Diese Heuristik ist änderbar, kein Optimum. Eine erforderliche Durchflussfreigabe hat stets Vorrang.

**Abnahme** Bei 360 s verbleibender oberer Bereitschaft startet immediate nach 0 s, fractional bei Faktor 0,5 nach 180 s und wait nach 360 s. Adaptive vergleicht Kandidaten oder nutzt gekennzeichnete Heuristik. Offene Ventile benötigen keine neue Wartezeit.

## PMP-04 · Pumpenlaufzeit und nutzbare Heizleistung

```yaml
area: ACT
chapter: 45
origin: S
scope: Durchfluss- und Wärmeschätzung
status: Zielvertrag
```

Physische Öffnungs-/Schließtotzeiten und Bewegungsverläufe bleiben unverändert im Modell. Ein halber Startaufschub halbiert keine Ventiltotzeit. Pumpenbetrieb, geschätzte Ventilstellung, tatsächlicher beziehungsweise geschätzter Durchfluss und Wärmeeintrag sind getrennte Größen. Laufzeit ohne nutzbaren Durchfluss liefert keine volle Kreisheizleistung. Warme Rohrfühler allein beweisen keinen Durchfluss. Fehlende Rückmeldung erhöht die Unsicherheit.

**Abnahme** Ein Teilimpuls vor nutzbarem Durchfluss liefert keine volle Kreisleistung. Pumpenzustand, Ventilöffnung, Durchfluss und Wärmeeintrag sind separat abrufbar. Ein warmer Fühler allein hält Durchfluss unbekannt.

## PMP-05 · Gemeinsame adaptive Impulsplanung

```yaml
area: ACT
chapter: 45
origin: S
scope: Früher Start, Voröffnung und Gruppenwechsel
status: Zielvertrag
```

adaptive plant Ventilbefehle, Pumpenstart und Impulsdauer gemeinsam. Kandidaten umfassen Voröffnung während der vorherigen Pumpenpause sowie Start während teilweiser Öffnung. Innerhalb der vorrangigen Komfort- und Temperaturbedingungen werden Wärmebezug, Pumpenstrom, Aktorverbrauch und Schaltaufwand bewertet. Fehlende Energiemessungen werden als Schätzungen gekennzeichnet. Bei gleicher thermischer Wirkung wird unnütze Pumpenlaufzeit vermieden. Gruppenwechsel bei laufender Pumpe sind bei erlaubtem Nullfluss zulässig, wenn Übergangsdurchflüsse, Nachlaufwärme und Grenzen aller betroffenen Räume berücksichtigt sind.

**Abnahme** Kandidaten bewerten Vorbereitung, Start, Impuls, Wärme, Pumpen- und Aktorenergie sowie Schaltaufwand. Bei gleicher thermischer Wirkung wird unnütze Laufzeit vermieden. Laufender Gruppenwechsel bleibt nur mit geprüften Übergangseffekten und Grenzen zulässig.

## PMP-06 · Kontrollierter Periodenwechsel

```yaml
area: ACT
chapter: 45
origin: S
scope: Interne oder externe Pumpen-PWM
status: Gruppe
```

Die Verpflichtungen sind in REQ-ACT-0100, REQ-ACT-0101, REQ-ACT-0102 einzeln beschrieben.

**Abnahme** Die Einzelabnahmen von REQ-ACT-0100, REQ-ACT-0101, REQ-ACT-0102 sind erforderlich.

## REQ-ACT-0100 · Sicherer interner Periodenwechsel

```yaml
area: ACT
chapter: 45
origin: S
scope: Interne oder externe Pumpen-PWM
status: Zielvertrag
parent: PMP-06
```

In INTERNAL_PWM erzeugt die Integration die konfigurierte Periode. Änderungen werden an einer zulässigen Übergangsstelle mit neuer Zeitbasis übernommen. Laufende Mindestzeiten bleiben erhalten und zusätzliche Kurzimpulse unterbleiben.

**Abnahme** Wechsel der Periode während eines Impulses startet erst am zulässigen Übergang eine neue Zeitbasis und erzeugt keine zusätzliche Flanke innerhalb der laufenden Mindestzeit.

## REQ-ACT-0101 · Reale externe Periode und unbekannte Phase

```yaml
area: ACT
chapter: 45
origin: S
scope: Interne oder externe Pumpen-PWM
status: Zielvertrag
parent: PMP-06
```

In EXTERNAL_DUTY bestimmt die vorhandene PWM ihre tatsächliche Periode und Phase. Der Softwareparameter dokumentiert die real eingestellte Periode. Unbestätigte Änderung und unbekannte Phase bleiben sichtbar.

**Abnahme** Eine externe PWM mit abweichender realer Periode und unbekannter Phase behält ihre Hardware-Einstellung. Die Anzeige weist ihren ungeklärten Synchronisierungsstatus aus.

## REQ-ACT-0102 · Dokumentation der Startwahl und Wirkung

```yaml
area: ACT
chapter: 45
origin: S
scope: Interne oder externe Pumpen-PWM
status: Zielvertrag
parent: PMP-06
```

Entscheidungsprotokoll führt Startstrategie, verwendete Verzögerung, Datenqualität, Pumpenlaufzeit und geschätzte Nutzwirkung. Nullförderfähigkeit folgt dem Anlagenprofil.

**Abnahme** Ein Testimpuls liefert alle Felder und kennzeichnet stillstands- oder rückmeldungsbedingte Unsicherheit.
