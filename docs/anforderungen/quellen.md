# Quellen, Geltung und Entscheidungen

Dieser Stand konsolidiert den fachlichen Auftrag und den Produktstand 0.14.0. Bei einem Konflikt haben bestätigte neuere Vorgaben für denselben Geltungsbereich Vorrang. Ein älterer Zielvertrag kann über den heutigen Funktionsumfang hinausgehen. Ungeklärte Abweichungen bleiben sichtbar. Die ursprüngliche Übergabe ist keine Installations- oder Betriebsanweisung.

## SRC-0001 · Fachliche Spezifikation 1.1

Übergabe 1.0 vom 04.12.2026, Anhang A, Kapitel 1–46 sowie strukturierte Anforderungen und Szenarien. U bezeichnet eine ursprüngliche Nutzervorgabe, S eine Spezifikationsentscheidung. Die Herkunft je Regel ergibt sich aus Kennung und Kapitel. Das allgemeine Ziel bleibt erhalten. Anlagenbestätigungen, Messbeispiele und konkrete Zuordnungen sind kein allgemeiner Standard. Die Originale sind privat und werden für den Build nicht benötigt.

## SRC-0002 · Entwicklungsplanung und Nachweismatrix

Übergabe §§ 2, 7, 10 und 11 sowie Entwicklungsplan §§ 4–6. M0–M7 sind Arbeitsetappen. Die Lieferpakete der Spezifikation verwenden eine eigene Nummerierung. H-01 bis H-10 sind Entscheidungsfragen. Die [Ausgangsmatrix](register/ausgang.csv) dokumentiert Herkunft und frühere Teilnachweise, keine aktuelle Abnahme. Die Planungsstände der Vorgängerprojekte werden nur zur Einordnung benutzt.

## SRC-0003 · Produktzusagen und Betrieb

[Installationsanleitung](../../README.md#installieren-und-betreiben), [M7](../entwicklung/m7.md), [Manifest](../../custom_components/thermotwin/manifest.json), [Marketplace-Metadaten](../../hacs.json) und [Lizenzumfang](../../LICENSE_SCOPE.md). Die zugesicherten Bedienwege und Paketgrenzen gelten für die jeweils benannte Version. Ältere Paketnamen sind historische Beispiele. Die Lizenzangabe für Code erteilt keine Freigabe privater Quellen.

Der Folgeauftrag für PILOT begrenzt den Zugriff auf reale Ausgänge auf betreute Einzelimpulse mit örtlicher Abnahme, eigener Standortdatei und ausdrücklich umgestellter Betriebsart. Die Verantwortung für Hardware, unabhängige Schutzfunktionen und Betreuung bleibt am Standort. Der [Vertrag](fachbereiche/aktuell.md) grenzt diese Betriebsart von OBSERVE und der virtuellen Probe ab.

## SRC-0004 · Passive Prognose

[Profil und Auswertung](../entwicklung/observe-prognose.md), öffentlich dokumentierte Weiterentwicklung der passiven Betriebsart von 0.9.0 bis 0.14.0. Der lokale Auftrag zum passiven [SHADOW-Impulsvergleich](../entwicklung/observe-prognose.md#shadow-impulsvergleich) sowie zum [Tagesplan](../entwicklung/observe-prognose.md#shadow-heizplan), [Gesamtplan](../entwicklung/observe-prognose.md#shadow-gesamtplan), zur [Neuplanung](../entwicklung/observe-prognose.md#shadow-neuplanung) und ihrer [Stabilisierung](../entwicklung/observe-prognose.md#shadow-stabilisierung) einschließlich der [Erholung nach Lüftung](../entwicklung/observe-prognose.md#erholung-nach-lüftung) und des [Stundenvergleichs mit Bodenwärme](../entwicklung/observe-prognose.md#stundenvergleich-und-bodenwärme) sowie der Präzisierung zum [manuellen Lüften](../entwicklung/observe-prognose.md#manuelles-lüften) ergänzt diesen Stand ohne Releasefreigabe. Der Folgeauftrag ergänzt die [passive Rücklaufauswertung](../entwicklung/observe-prognose.md#rücklauf-und-spreizung). Der experimentelle [Speichervergleich](../entwicklung/observe-prognose.md#restwärme-beim-einzelstart) erweitert nur die passive Neuplanung. Der Folgeauftrag zur [Kaltstartreferenz](../entwicklung/observe-prognose.md#lernende-kaltstartreferenz) lässt die Korrektur aus früheren Einzelstarts ausdrücklich nur im passiven Vergleich zu. Der Folgeauftrag zur [Präsenz](../entwicklung/observe-prognose.md#passive-präsenzkorrektur) umfasst KNX-Melder und den Anwesenheitsstatus des Battery Managers für den passiven SHADOW-Vergleich. Die empirischen Gewichte sind Prüfannahmen. Der Folgeauftrag zum [gemeinsamen Lüften](../entwicklung/observe-prognose.md#gemeinsames-lüften-und-wiedererwärmung) verlangt einen passiven Vergleich mit der bisherigen Neuplanung. Der zeitliche Verlauf der Erholung ist eine Modellannahme. Der Folgeauftrag zum passiven Vergleich der [dreiphasigen Erholung](../entwicklung/observe-prognose.md#dreiphasige-erholung) und zu [Zonenprogrammen](../entwicklung/zonenprogramme.md) umfasst persönliche Abstände, manuelle Ausnahmen, Vorlagen und deren rücksetzbares Binärsignal. Der damalige [Pilotentwurf](../entwicklung/anlagenmodell.md) bereitete die getrennte Betriebsart nach SRC-0003 vor. Der Folgeauftrag für den [lokalen Erstscan](../entwicklung/erstscan.md) umfasst bestätigte Zuordnungen, getrennte Modellprüfung, laufende Nachprüfung, Rücknahme, zeitgenaue Komfortvorgaben und die Vorbereitung eines betreuten Piloten. Die numerischen Bewertungsannahmen bleiben als Entwicklungsstand gekennzeichnet. Die Standortfreigabe bleibt offen.

Der Schnellstart ergänzt diesen Weg um eine vorläufige Schätzung aus einer Messstelle je Zone und dem Verlauf gemeinsamer Pumpen- und Ventilanforderungen. Die Auswertung reicht bis zu 90 Tage zurück. Die Annahmen zu Trägheit, Drift und Heizwirkung sind keine Standortmessungen.

Aktuelle Verpflichtungen stehen im [Vertrag](fachbereiche/aktuell.md). Rechenbeispiele dienen der Interpretation. Historische Genauigkeitswerte sind keine standortübergreifenden Garantien.

## SRC-0005 · Virtuelle Entwicklungsstufen

[M0](../entwicklung/m0.md) beschreibt den ersten Zyklus, [M1](../entwicklung/m1.md) die Konfiguration, [M2](../entwicklung/m2.md) die Datenaufnahme. [M3](../entwicklung/m3.md) beschreibt den virtuellen Ablauf, [M4](../entwicklung/m4.md) die Physik, [M5](../entwicklung/m5.md) das Lernen und [M6](../entwicklung/m6.md) die Planung. [M7](../entwicklung/m7.md) und [Standortpilot](../entwicklung/standortpilot.md) trennen Ablieferung und externe Übernahme. Lokale API, [HA-Aktionen](../../custom_components/thermotwin/services.yaml) und synthetische Beispiele sind auf ihren jeweiligen Betriebsmodus begrenzt.

## SRC-0006 · Beobachtbare Implementierung

[Integration](../../custom_components/thermotwin/__init__.py), Rechendienst, Oberflächen, [Tests](../../tests), [Build- und Testmatrix](../../.github/workflows/test.yml), [lokale Prüfprofile](../../.codex-checks.json) und Versionsgeschichte liefern technische Evidenz. Versionsgebundene Annahmen bleiben beobachtetes Verhalten. Weder ein grüner Lauf noch ein Funktionsname entscheidet einen Zielkonflikt.

## Offene und historisch eingeordnete Entscheidungen

| ID und Fundstelle | Heutige Einordnung | Auswirkung |
|---|---|---|
| H-01 · Übergabe § 10, M3 Pumpenmodi | Perioden und Gültigkeit virtuell prüfbar | Reale Lease und sichere Übergabe offen |
| H-02 · § 10, M3 Schutznachweise | Hysterese im virtuellen Fallback | Ohne geprüften sicheren Ausgang kein realer Rückfall |
| H-03 · § 10, M4 Raumgraph | Zeitgrenzen und Raumkopplung getrennt prüfen | Mehrere Fenster sind kein Beleg für gemessenen Luftstrom |
| H-04 · § 10, M6 Heizplan | Obere Grenze und Nachwärme im Prüfstand | Keine Garantie für reale Oberflächentemperatur |
| H-05 · § 10, M1 Zielwerte | Relatives Format in ADR-0007 | Direkte Eingabe von drei Absolutwerten bleibt ein Bedienvorschlag |
| H-06 · § 10, M4 Prognosen | Mehrere Modellstufen | Fehlende Identifizierbarkeit begrenzt Aussagen zur Leistung |
| H-07 · § 10, M6 Planung | Virtuelle Suche und Budget | Kein Nachweis globaler Optimalität |
| H-08 · § 10, M5 Freigabe | Schattenbetrieb und Rückweg | Übertragbarkeit auf reale Daten offen |
| H-09 · § 10, M2 und ADR-0002 | Speicherweg gegenüber früherer Planung geändert | Aufbewahrung im Recorder separat klären |
| H-10 · § 10, M7 und ADR-0005 | Versionierte UI und Konfigurationshoheit | Unterstützte Version und Updateweg je Paket prüfen |

## Konflikte und fehlende Belege

| ID | Fundstelle und Befund | Auswirkung und Klärung |
|---|---|---|
| ISSUE-0001 | NFR-03 und HIS-05 gegenüber ADR-0002 und M7 Betrieb | Eine Aufbewahrungsfrist für Projektdaten legt keine HA-Recorder-Frist fest. Historienreichweite vor jedem Datenvergleich nachweisen. |
| ISSUE-0002 | ARC-04, SET-07, SAFE-08 gegenüber Standortpilot und OBSERVE | Virtuelle Befehle und Pilotberichte ersetzen keine physische Prüfung. Externe Inbetriebnahme bleibt offen. |
| ISSUE-0003 | M7 Paketstand nennt 0.8.0 und ein ZIP für 0.9.0, Produktbasis ist 0.14.0 | Für eine Installation die Metadaten des gewählten Tags prüfen. Alte Installationsbeispiele belegen keine aktuelle Neuinstallation. |
| ISSUE-0004 | OCC-01, OCC-02, MAT-01 und DEF-01 ohne bisherige Teilnachweiszelle | Neue Symbol- und Testzuordnungen fachlich prüfen. Eine leere Altzelle belegt keine fehlende Funktion. |
| ISSUE-0005 | COM-01 und COM-02 gegenüber einer künftig gewünschten direkten Eingabe von Minimum, Nominalwert und Maximum | Das gespeicherte relative Format bleibt maßgeblich. Eine künftige Eingabe braucht eine verlustfreie Abbildung und eigene Freigabe. |
| ISSUE-0006 | NFR-01 und NFR-08 gegenüber CI und Prüfprofilen | Laufzeiten auf beliebigen Rechnern und erfolgreiche Funktionstests belegen weder ein bestimmtes Lastprofil noch eine geforderte Abdeckung. Gesonderte Messberichte erforderlich. |

## Fachliche Referenzen aus Kapitel 37 und 46

Historische Verweise der Spezifikation. Sie dienen der Einordnung und begründen allein keine Produktpflicht. Die Erreichbarkeit externer Seiten ist kein Offline-Prüfergebnis.

- [Q1] Home Assistant, Apps and integrations. Abgrenzung zwischen Integration und separat laufender App. https://www.home-assistant.io/docs/apps-and-integrations/
- [Q2] Home Assistant Contributors, Blocking operations. Anforderungen an nicht blockierende Integrationsarbeit. https://contributors.home-assistant.io/core/internals/blocking-operations/
- [Q3] Home Assistant, History und Recorder. Datenhaltung, Ereignishistorie und CSV-Ausgabe. https://www.home-assistant.io/integrations/history/ und https://www.home-assistant.io/integrations/recorder/
- [Q4] Home Assistant Contributors, REST API. Dokumentierte HTTP-Schnittstellen einschließlich Historienzugriff. https://contributors.home-assistant.io/core/internals/rest-api/
- [Q5] Bacher, P. und Madsen, H. (2011): Identifying suitable models for the heat dynamics of buildings. Energy and Buildings 43, 1511–1522. DOI 10.1016/j.enbuild.2011.02.005. Forschungsgrundlage für physikalisch strukturierte Modellhierarchien; keine universelle Genauigkeitszusage. https://orbit.dtu.dk/en/publications/identifying-suitable-models-for-the-heat-dynamics-of-buildings/
- [Q6] Home Assistant Contributors, Config flow. Einrichtung einer Integration über den Konfigurationsdialog. https://contributors.home-assistant.io/core/integrations/config-flow/
- [Q7] EnergyPlus, Engineering Reference, Version 24.2, Kapitel 13. Technische Hintergrundquelle für Luftströmungsnetze und gekoppelte Wärme-/Feuchtebilanzen: https://energyplus.net/assets/nrel_custom/pdfs/pdfs_v24.2.0/EngineeringReference.pdf
- [Q8] Danfoss, Datenblatt TWA-Z, AI208386479940en-010201. Beispiel für geräte- und umgebungsabhängige thermische Stellzeiten, keine Identifikation der vorhandenen Antriebe: https://assets.danfoss.com/documents/latest/86003/AI208386479940en-010201.pdf
