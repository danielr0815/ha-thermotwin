# Thermisches und hydraulisches Modell

Diese Datei dokumentiert die Anforderungen des Zielvertrags 1.1. Die Abnahmekriterien beschreiben die vorgesehenen Nachweise für diesen Zielstand.

## MOD-01 · Raum-, Boden- und Speicherzustände

```yaml
area: MOD
chapter: 13
origin: S
scope: Thermische Zonen mit Flächenheizung
status: Zielvertrag
```

Jede gemessene Raumzone erhält einen Zustand für die Raumtemperatur und mindestens einen Zustand für die wirksame thermische Speichermasse. Bei Fußbodenheizung ist ein eigenständiger Boden-/Estrichzustand je unterscheidbarem beheizten Bodenbereich erforderlich.

**Abnahme** Jede gemessene Zone enthält Zustände für Raumtemperatur und wirksame Speichermasse. Zwei unterscheidbare beheizte Bodenbereiche haben getrennte latente Zustände. Diese werden nicht als Oberflächenmessung exportiert.

## MOD-02 · Bauliche und luftgetragene Kopplung

```yaml
area: MOD
chapter: 13
origin: S
scope: Thermischer Raumgraph
status: Zielvertrag
```

Die Raummatrix trennt bauliche Wärmeleitung, Tür-/Durchgangsverbindungen und gerichteten Luftaustausch. Wärmeleitwerte sind symmetrisch und nicht negativ. Türen ohne Sensor verwenden ihre übliche Stellung beziehungsweise eine unsichere Öffnungswahrscheinlichkeit. Querlüftung wird über zusammenhängende Luftwege bewertet (Kapitel 40).

**Abnahme** Ein Modell mit Wand, Tür und offenem Durchgang enthält getrennte Kopplungsarten. Passive Leitwerte sind nicht negativ und symmetrisch. Ein Querlüftungsszenario umfasst nur einen zusammenhängenden Luftweg mit den ausgewiesenen Zustandsunsicherheiten.

## MOD-03 · Getrennte thermische Randbedingungen

```yaml
area: MOD
chapter: 13
origin: S
scope: Außenluft und angrenzende Bereiche
status: Zielvertrag
```

Nachbarwohnungen, Erdreich, unbeheizte Bereiche und Außenluft werden als unterschiedliche Randbedingungen abbildbar gemacht. Unbekannte Nachbartemperaturen werden als begrenzte Störung oder unsichere Randtemperatur geführt. Gleicher Grundriss bedeutet nicht gleiche Nachbartemperatur.

**Abnahme** Vier synthetische Randbedingungen für Außenluft, Erdreich, unbeheizten und beheizten Nachbarbereich wirken getrennt. Unbekannte Nachbartemperatur erscheint als unsichere Randgröße oder begrenzte Störung.

## MOD-04 · Gemeinsamer Zustand gekoppelter Kreise

```yaml
area: MOD
chapter: 13
origin: S
scope: Modellordnung bei begrenzten Daten
status: Zielvertrag
```

Für mehrere gemeinsam erwärmte Kreise in einem Raum darf ein gemeinsamer Bodenzustand verwendet werden, wenn deren Wirkungen nicht getrennt identifizierbar sind. Separate Zustände je Rohrmeter sind nicht gefordert. Das Modell soll nur so fein sein, wie Messdaten und unabhängige Anregung erlauben.

**Abnahme** Dauerhaft gekoppelten Kreisen wird ohne einzeln nachgewiesene Wirkung ein gemeinsamer Bodenzustand zugeordnet. Zusätzliche unabhängige Anregung kann eine feinere Modellstruktur rechtfertigen.

## MOD-05 · Solare Wärmegewinne

```yaml
area: MOD
chapter: 13
origin: S
scope: Fenster, Verschattung und Strahlung
status: Zielvertrag
```

Solare Gewinne verwenden optional Fensterorientierung, Glasfläche, Verschattung und verfügbare Strahlungsprognosen. Fehlen diese, bleibt eine konservative Tageszeit-/Wetterkomponente mit größerer Unsicherheit. Unbekannte Gebäudeinformationen werden nicht als gemessen angezeigt.

**Abnahme** Mit vorhandenen Fenstereigenschaften und Strahlungsprognose nutzt das Modell deren Einfluss. Ohne sie liefert es eine gekennzeichnete konservative Komponente mit größerer Unsicherheit.

## PHY-01 · Passive Wärmebilanz

```yaml
area: MOD
chapter: 14
origin: S
scope: Raum-, Boden- und Massenknoten
status: Zielvertrag
```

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

## PHY-02 · Stabile ereignisgetriebene Integration

```yaml
area: MOD
chapter: 14
origin: S
scope: Numerische Simulation
status: Zielvertrag
```

Für den linearen Teil wird eine Matrixexponential-Diskretisierung oder ein nachgewiesen stabiler Integrator verwendet. Ereignisse wie Fensteröffnung und Pumpenflanke teilen Integrationsintervalle. Interner Integrationsschritt höchstens 60 Sekunden, bei schneller Aktordynamik kleiner.

**Abnahme** Simulation mit Fenster- oder Pumpenflanke in der Mitte eines Minutenintervalls teilt dort den Schritt. Schritte dauern höchstens 60 s oder bei entsprechend schneller Aktordynamik kürzer. Der Integrator besteht einen analytischen Abklingtest.

## PHY-03 · Zustands- und Beobachtungsmodell

```yaml
area: MOD
chapter: 14
origin: S
scope: Modellkern und Unsicherheiten
status: Zielvertrag
```

Das Zustandsmodell wird in der Form x(k+1)=f(x(k),u(k),d(k),θ)+w(k) und y(k)=h(x(k),θ)+v(k) implementiert. Schnittstellen trennen Zustand x, Stellgrößen u, beobachtete Störungen d und Parameter θ. Prozess- und Messunsicherheit werden getrennt geführt.

**Abnahme** Die Modellschnittstelle akzeptiert getrennt x, u, d und θ. Ein Test variiert Prozessrauschen und Messrauschen separat und prüft ihre getrennte Wirkung auf Übergang und Beobachtung.

## PHY-04 · Unbekannter absoluter Energiemaßstab

```yaml
area: MOD
chapter: 14
origin: S
scope: Thermik ohne Energieanker
status: Zielvertrag
```

Ein unbekannter absoluter Leistungsmaßstab wird als solcher behandelt. Ohne Energieanker werden vorrangig beobachtbare Zeitkonstanten und Stellwirkung gelernt. Beliebig skalierte C- und G-Werte dürfen nicht als eindeutig identifizierte Baustoffeigenschaften ausgegeben werden.

**Abnahme** Zwei skalengleiche Fits ohne Energieanker liefern äquivalente Zeitkonstanten und Stellwirkung. C- und G-Werte ohne Energieanker bleiben hinsichtlich des absoluten Maßstabs als unbestimmt gekennzeichnet.

## WAT-01 · Mechanische Ventilöffnung

```yaml
area: MOD
chapter: 15
origin: S
scope: Ventildynamik mit Totzeiten
status: Zielvertrag
```

Die mechanische Ventilöffnung a wird aus binärem Befehl, asymmetrischer Verzögerung, Öffnungs-/Schließdynamik und letzter bekannter Stellung geschätzt. Elektrische Einschaltzeit ist kein linearer Durchflussmesser. Temperaturreaktionen können die Schätzung korrigieren, jedoch nur bei ausreichender Identifizierbarkeit.

**Abnahme** Nach binärer Änderung wird der zuletzt bekannte mechanische Zustand bis zur jeweiligen Totzeit fortgeschrieben. Öffnen und Schließen haben getrennte Verläufe. Elektrische Einschaltdauer erscheint nicht als Durchflussmessung.

## WAT-02 · Wärmeübergang mit und ohne Durchflussmessung

```yaml
area: MOD
chapter: 15
origin: S
scope: Wasserseitige Kreisbilanz
status: Zielvertrag
```

Ohne Durchflussmessung wird ein effektives Wärmeübergangsmodell mit Stellzustand und gemessenem Vorlauf verwendet. Seine Amplitude ist ein geschätzter Parameter. Gemeinsame Pumpenwirkung und die Menge geöffneter Kreise sind Eingänge. Eine konstante unabhängige Kreisleistung ist nicht vorauszusetzen.

Bei qualifizierten Vor-/Rücklauftemperaturen und Volumenstrom auf derselben hydraulischen Messgrenze gilt $Q_j=\rho c_p\dot V_j(T_{s,j}-T_{r,j})$. Dabei ist $\rho$ in kg/m³, $c_p$ in J/(kg·K), $\dot V_j$ in m³/s und $Q_j$ in W angegeben. Ohne Durchflussmessung gilt als Referenz $\widehat Q_j=K_j(a_j,p,\mathbf{a})(T_{s,j}-\overline T_{f,j})$, mit nicht negativem effektivem Leitwert $K_j$, Kreisöffnung $a_j$, Pumpenzustand $p$ und Öffnungsvektor $\mathbf{a}$. Ohne Energieanker kann stattdessen die temperaturwirksame Rate $Q/C$ gelernt werden.

**Abnahme** Mit qualifiziertem Durchfluss und Vor-/Rücklauf an derselben Grenze stimmt die Leistung mit der analytischen Bilanz überein. Ohne Messung ändert sich geschätzte Leistung mit Ventilzustand, Pumpenwirkung und Kreisgruppe.

## WAT-03 · Verteilung der Kreiswärme

```yaml
area: MOD
chapter: 15
origin: S
scope: Rohrverlauf und thermische Bodenabschnitte
status: Zielvertrag
```

Kreiswärme wird über nicht negative Anteile auf durchlaufene Bodenabschnitte verteilt. Die Summe einschließlich expliziter sonstiger Verluste beträgt eins. Rohrlängenanteile sind nur ein Startprior. Sie beweisen keine proportionale Wärmeverteilung. Eine unbekannte Route bleibt als unsichere Aggregation erhalten.

**Abnahme** Bodenanteile und explizite Verluste sind nicht negativ und summieren sich auf eins. Unbekannte Route erzeugt eine unsichere Aggregation. Gemessene Wärmeverteilung darf vom Längenprior abweichen.

## WAT-04 · Rücklauf bei Pumpenstillstand

```yaml
area: MOD
chapter: 15
origin: S
scope: Rohrsensor und hydraulische Regime
status: Zielvertrag
```

Rücklauftemperaturen werden als zusätzliche Beobachtung der hydraulischen und thermischen Dynamik verwendet. Bei Pumpenstillstand gilt ein eigenes Abkühl-/Sensorregime. Ein warmer Rücklauf bei Stillstand darf keine laufende Wärmeleistung erzeugen. Natürliche Zirkulation ist nur bei Nachweis ein eigener Modellpfad.

**Abnahme** Bei warmem Rücklauffühler und stehender Pumpe läuft das Abkühl-/Sensorregime. Nur ein separat nachgewiesener Zirkulationspfad kann dann flussgetragene Wärmeleistung liefern.

## WAT-05 · Beobachtungsmodell für Anlegefühler

```yaml
area: MOD
chapter: 15
origin: S
scope: Rohrtemperaturmessung
status: Zielvertrag
```

Für Anlegefühler MUSS der Beobachtungsoperator Offset, Verzögerung und Einfluss der Umgebung berücksichtigen können. Korrekturparameter werden anhand Referenzmessung oder eingegrenzter Versuche bestimmt. Nicht alle Sensoroffsets und Wärmeparameter gleichzeitig frei anpassen.

**Abnahme** Ein Referenzversuch speist bekannten Offset, Verzögerung und Umgebungseinfluss ein. Die identifizierbaren Korrekturparameter werden reproduziert, die übrigen Wärme- oder Offsetparameter bleiben gebunden.

## WAT-06 · Manueller Sollwert und Vorlaufmessung

```yaml
area: MOD
chapter: 15
origin: S
scope: Vorlaufänderung und Modellbetrieb
status: Zielvertrag
```

Manueller Vorlauf-Sollwert und gemessener Vorlauf sind getrennte Felder. Eine Änderung des manuellen Sollwerts löst Neuplanung und eine Unsicherheitsphase aus. Unangekündigte gemessene Änderungen werden erkannt. Fehlende Messung ersetzt der Sollwert nur als ausdrücklich gekennzeichnete Schätzung.

**Abnahme** Eine manuelle Änderung löst Neuplanung und breitere Unsicherheit aus. Ein unerwarteter Messsprung wird erkannt. Bei entferntem Sensor wird ersatzweise der Sollwert ausschließlich als Schätzung verarbeitet.

## IDN-01 · Identifizierbarkeit von Parametergruppen

```yaml
area: MOD
chapter: 16
origin: S
scope: Kalibrierung physikalischer Modelle
status: Zielvertrag
```

Das System MUSS je Parametergruppe identifizierbar, schwach identifizierbar oder nicht identifizierbar ausweisen. Bewertet werden Sensitivität, Parameterkorrelation, Anregung der Aktoren und Unsicherheit. Ein kleiner Trainingsfehler allein erlaubt keine Freigabe einzelner physikalischer Parameter.

**Abnahme** Ein Fit mit stark korrelierten und wenig angeregten Größen erhält trotz kleinem Trainingsfehler eine eingeschränkte Klassifikation. Der Bericht weist Sensitivität, Korrelation, Anregung und Unsicherheit pro Gruppe aus.

## IDN-02 · Begründete Modellverfeinerung

```yaml
area: MOD
chapter: 16
origin: S
scope: Auswahl der Modellordnung
status: Zielvertrag
```

Die Modellhierarchie startet mit wenigen Raum-/Bodenzuständen und wenigen Kopplungen. Neue Massezustände, getrennte Kreise, variable Durchflussparameter und Fenster-Luftwechselkoeffizienten werden nur aufgenommen, wenn Prüfmetriken und physikalische Plausibilität den Mehrwert belegen.

**Abnahme** Ein zusätzlicher Zustand wird erst bei belegter Verbesserung in getrennten Prüfdaten und bestandener physikalischer Plausibilität übernommen.

## IDN-03 · Nachvollziehbare und fixierbare Prioren

```yaml
area: MOD
chapter: 16
origin: S
scope: Parameterkalibrierung
status: Zielvertrag
```

Parameterprioren stammen aus Nutzereingaben, Bauteilklassen oder konservativen Wertebereichen. Herkunft bleibt nachvollziehbar. Eigene Messungen haben Vorrang vor generischen Prioren. Ein Parameter kann vom Nutzer fixiert werden und wird dann nicht automatisch verändert.

**Abnahme** Profile zeigen Ursprung von Eingabe, Bauteilprior oder Wertebereich. Eigene belastbare Messungen verdrängen allgemeine Prioren. Ein fixierter Wert bleibt nach Training unverändert.

## IDN-04 · Unterscheidung von Mess- und Strukturänderungen

```yaml
area: MOD
chapter: 16
origin: S
scope: Modellabweichungen im Betrieb
status: Zielvertrag
```

Das Modell muss Sensorfehler und reale Gebäudeveränderung unterscheiden helfen: gleichzeitige Sprünge, einzelne abweichende Sensoren, Vorlaufänderungen und geänderte Raumkopplung werden separat diagnostiziert. Bei Mehrdeutigkeit wird Unsicherheit erhöht statt eine eindeutige Ursache behauptet.

**Abnahme** Isolierte und gleichzeitige Sensorsprünge, geänderter Vorlauf und Raumkopplung ergeben getrennt nachvollziehbare Diagnosen. Bei mehrdeutigem Verlauf vergrößert sich die ausgewiesene Unsicherheit.

## IDN-05 · Ausgewiesener Gültigkeitsbereich

```yaml
area: MOD
chapter: 16
origin: S
scope: Prognose und konservative Planung
status: Zielvertrag
```

Es gibt keine Zusage eines global optimalen Heizplans oder perfekter Gebäudeanpassung. Das Produkt liefert eine nachgewiesen brauchbare Prognose im geprüften Betriebsbereich, einen zulässigen Plan und einen sichtbaren Gütestatus. Außerhalb des erlernten Bereichs wird konservativer geplant.

**Abnahme** Der Prüfbericht nennt Güte und erlernten Betriebsbereich. Ein Test außerhalb dieses Bereichs zeigt höhere Unsicherheit und konservativere zulässige Stellvorschläge.

## MAT-01 · Raumgraph mit bekannten und unbekannten Beziehungen

```yaml
area: MOD
chapter: 40
origin: U
scope: Konfiguration und tabellarische Bearbeitung
status: Zielvertrag
```

Die Konfiguration enthält Raumknoten und eine dünn besetzte Kantenliste: room_a, room_b, link_type (Wand/Tür/offen), thermal_conductance_w_k, Türsensor oder Stellungsvorwissen, Luftaustauschmodell, Quelle und Unsicherheit. adjacency besitzt die Zustände verbunden, nicht verbunden und unbekannt. Unbekannt bedeutet nicht thermisch isoliert. Eine Tabellenansicht erlaubt Bearbeitung sowie Export/Import.

**Abnahme** Kanten enthalten die genannten Felder und die drei adjacency-Zustände bleiben bei Import/Export unterscheidbar. Eine unbekannte Kante wird nicht als thermische Isolation eingesetzt.

## MAT-02 · Wärmeleitung und Luftmassenbilanz

```yaml
area: MOD
chapter: 40
origin: S
scope: Raummatrix und Außenknoten
status: Zielvertrag
```

Wärmeleitung zwischen zwei Räumen verwendet G_ij = G_ji ≥ 0 und Q_ij = G_ij·(T_j−T_i). Jeder Austausch erscheint in der Gegenbilanz mit umgekehrtem Vorzeichen. Luftaustausch wird getrennt als gerichteter, nicht negativer Massenstrom geführt. Für jeden Raum ist die Luftmassenbilanz einschließlich Außenknoten geschlossen. Türkonvektion darf nicht zugleich vollständig als Leitwert und als Luftstrom gezählt werden.

**Abnahme** Ein asymmetrischer oder negativer Leitwert wird beanstandet. Interne Wärmeanteile sind paarweise entgegengesetzt. Gerichtete Massenströme sind nicht negativ und je Raum bilanziert. Türkonvektion zählt nicht doppelt.

## MAT-03 · Wärme- und CO₂-Transport

```yaml
area: MOD
chapter: 40
origin: S
scope: Luftknoten mit geschlossener Bilanz
status: Zielvertrag
```

Bei geschlossener Massenbilanz gilt Q_air,i = c_p·Σ_j m_dot_ji·(T_j−T_i), einschließlich Außenluft. M_dot in kg/s, c_p in J/(kg·K). Luftqualitätsbilanzen verwenden dieselben Flüsse. Für CO₂: dC_i/dt = Σ_j(q_ji/V_i)·(C_j−C_i) + S_i/V_i, mit C als Volumenanteil, q in m³/s und S als CO₂-Volumenquelle in m³/s. Anzeige in ppm = 10⁶·C. Quellannahmen und Dichteumrechnung werden dokumentiert.

**Abnahme** Temperatur und CO₂ eines analytischen Mischfalls stimmen mit dem diskreten Modell innerhalb festgelegter numerischer Toleranz überein. Umrechnung von Volumenanteil in ppm und Annahmen zu Quellen und Dichten sind reproduzierbar.

## MAT-04 · Volumen und Gültigkeit der Luftwechselrechnung

```yaml
area: MOD
chapter: 40
origin: S
scope: Raumgeometrie
status: Zielvertrag
```

Raumvolumen wird gemessen oder aus Fläche×Höhe abgeleitet. Ist nur Fläche bekannt, gilt height_m = 2,5 m als sichtbarer Ersatzwert mit breiter Unsicherheit. Ohne belastbare Fläche/Volumen sind quantitative Luftwechsel- und CO₂-Massenbilanzen deaktiviert. Empirische Temperaturmodelle und Hinweise bleiben möglich. Kleine Messunsicherheit ist bei angenommenen Volumina unzulässig.

**Abnahme** Fläche mal gemessener Höhe ergibt Volumen. Nur Fläche ergibt gekennzeichnete 2,5 m mit breitem Unsicherheitsband. Ohne belastbare Fläche oder Volumendaten deaktiviert die Anwendung quantitative Luftbilanzen.

## MAT-05 · Türstellung und optionale Luftzone

```yaml
area: MOD
chapter: 40
origin: S
scope: Offene Verbindungen und Teilraumgrenzen
status: Zielvertrag
```

Permanente Durchgänge, gemessene Türstellungen und Türen ohne Stellungsmessung werden getrennt geführt. Ohne Türsensor wird eine konfigurierbare unsichere Zustandswahrscheinlichkeit verwendet. Offene Räume dürfen optional als gemeinsame Luftzone gerechnet werden. Teilraumsensoren, obere Komfortgrenzen und physische Heizkreise bleiben einzeln erhalten.

**Abnahme** Ein permanenter Durchgang, eine sensorgemessene Tür und eine unsichere Tür ohne Sensor sind unterscheidbar. Zusammengefasste Luftzone behält Teilraumsensoren, Heizkreise und obere Grenzen getrennt.

## MAT-06 · Voraussetzungen für Querlüftung

```yaml
area: MOD
chapter: 40
origin: S
scope: Außenöffnungen und innere Luftwege
status: Zielvertrag
```

Querlüftung benötigt offene Außenwege und eine verbindende innere Luftstrecke. Zwei offene Fenster beweisen ohne Druck-/Windinformation keinen bestimmten Volumenstrom. Mit ausreichenden Daten wird ein massenerhaltendes Luftnetz gerechnet, sonst ein gelerntes gemeinsames Verlustereignis mit Unsicherheit. Korrelierte Temperaturstürze allein belegen keine Türverbindung. Geometrie, Rohrdurchgänge und Luftwege bleiben fachlich getrennt.

**Abnahme** Zwei offene Fenster ohne nachgewiesenen Verbindungspfad oder Druckinformation erzeugen keine exakte Strömungsbehauptung. Mit ausreichenden Daten erhält das Luftnetz Masse, ansonsten wird der Verlust mit Unsicherheit modelliert.
