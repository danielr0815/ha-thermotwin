# Nachweise in beiden Richtungen

[Vertrag](gesamt.md) · [Lücken](luecken.md) · [Tests](#tests) · [Verfahren](#verfahren) · [Symbolindex](#symbole) · [CSV](nachweismatrix.csv)

Symbole zeigen Einstiegspunkte. Bei Gruppen sind die Symbole der Teilregeln zunächst Suchräume der Gruppe. Ein direkter Test belegt nur die angegebene Erwartung. Verweise einer Entscheidung sind aus ihren Regeln abgeleitet.

<a id="TIM-03"></a>

## TIM-03 · Monotone Pumpenperioden

[TIM-03](gesamt.md#TIM-03) · [`Sequencer.clock_jump`](../../../custom_components/thermotwin/actuation.py#L800) · [`Sequencer._roll_period`](../../../custom_components/thermotwin/actuation.py#L1084)

- direkt · [TEST-00104](nachweismatrix.md#TEST-00104)

<a id="ACT-01"></a>

## ACT-01 · Binäre Ventilbefehle und Polarität

[ACT-01](gesamt.md#ACT-01) · [`VirtualActuatorAdapter.request`](../../../custom_components/thermotwin/actuation_adapter.py#L90) · [`Sequencer.step`](../../../custom_components/thermotwin/actuation.py#L1320)

- CI · [CHECK-0003](nachweismatrix.md#CHECK-0003)
- direkt · [TEST-00095](nachweismatrix.md#TEST-00095)

<a id="ACT-02"></a>

## ACT-02 · Externe Pumpen-PWM

[ACT-02](gesamt.md#ACT-02) · [`VirtualActuatorAdapter.request`](../../../custom_components/thermotwin/actuation_adapter.py#L90) · [`Sequencer.step`](../../../custom_components/thermotwin/actuation.py#L1320)

- direkt · [TEST-00095](nachweismatrix.md#TEST-00095) · [TEST-00115](nachweismatrix.md#TEST-00115)

<a id="ACT-03"></a>

## ACT-03 · Interne Pumpen-PWM

[ACT-03](gesamt.md#ACT-03) · [`VirtualActuatorAdapter.request`](../../../custom_components/thermotwin/actuation_adapter.py#L90) · [`Sequencer.step`](../../../custom_components/thermotwin/actuation.py#L1320) · [`Sequencer._roll_period`](../../../custom_components/thermotwin/actuation.py#L1084) · [`Sequencer.submit_plan`](../../../custom_components/thermotwin/actuation.py#L950)

- direkt · [TEST-00096](nachweismatrix.md#TEST-00096) · [TEST-00105](nachweismatrix.md#TEST-00105) · [TEST-00448](nachweismatrix.md#TEST-00448) · [TEST-00449](nachweismatrix.md#TEST-00449) · [TEST-00450](nachweismatrix.md#TEST-00450)

<a id="ACT-04"></a>

## ACT-04 · Qualifizierung der Pumpenendpunkte

[ACT-04](gesamt.md#ACT-04) · [`Sequencer.qualify`](../../../custom_components/thermotwin/actuation.py#L1402)

- direkt · [TEST-00095](nachweismatrix.md#TEST-00095) · [TEST-00106](nachweismatrix.md#TEST-00106) · [TEST-00125](nachweismatrix.md#TEST-00125)

<a id="ACT-05"></a>

## ACT-05 · Befehl, Quittung und Wirkung

[ACT-05](gesamt.md#ACT-05) · [`VirtualActuatorAdapter.acknowledge`](../../../custom_components/thermotwin/actuation_adapter.py#L129) · [`VirtualActuatorAdapter.observe`](../../../custom_components/thermotwin/actuation_adapter.py#L205)

- direkt · [TEST-00013](nachweismatrix.md#TEST-00013) · [TEST-00094](nachweismatrix.md#TEST-00094) · [TEST-00185](nachweismatrix.md#TEST-00185) · [TEST-00320](nachweismatrix.md#TEST-00320) · [TEST-00334](nachweismatrix.md#TEST-00334)

<a id="ACT-06"></a>

## ACT-06 · Gültigkeit und Wiederholungen von Befehlen

[ACT-06](gesamt.md#ACT-06) · [`Command`](../../../custom_components/thermotwin/actuation_adapter.py#L20) · [`VirtualActuatorAdapter.advance_generation`](../../../custom_components/thermotwin/actuation_adapter.py#L80)

- direkt · [TEST-00094](nachweismatrix.md#TEST-00094)

<a id="ACT-07"></a>

## ACT-07 · Zeit- und Ausfallprofile für Aktoren

[ACT-07](gesamt.md#ACT-07) · [`ValveProfile`](../../../custom_components/thermotwin/actuation_profiles.py#L184) · [`ValveProfile.default_times`](../../../custom_components/thermotwin/actuation_profiles.py#L225) · [`ValveProfile.model_time`](../../../custom_components/thermotwin/actuation_profiles.py#L221) · [`ActuationProfile.blocked_reason`](../../../custom_components/thermotwin/actuation_profiles.py#L109) · [`ThermoTwinPanel.controllerProfile`](../../../custom_components/thermotwin/frontend/heating-panel.js#L2146)

- direkt · [TEST-00106](nachweismatrix.md#TEST-00106) · [TEST-00451](nachweismatrix.md#TEST-00451) · [TEST-00452](nachweismatrix.md#TEST-00452) · [TEST-00453](nachweismatrix.md#TEST-00453) · [TEST-00454](nachweismatrix.md#TEST-00454) · [TEST-00466](nachweismatrix.md#TEST-00466) · [TEST-00489](nachweismatrix.md#TEST-00489)

<a id="PWM-01"></a>

## PWM-01 · Periodenraster und Soll-Laufzeit

[PWM-01](gesamt.md#PWM-01) · [`ActuationProfile`](../../../custom_components/thermotwin/actuation_profiles.py#L34) · [`Sequencer._roll_period`](../../../custom_components/thermotwin/actuation.py#L1084)

- direkt · [TEST-00096](nachweismatrix.md#TEST-00096) · [TEST-00097](nachweismatrix.md#TEST-00097) · [TEST-00283](nachweismatrix.md#TEST-00283) · [TEST-00419](nachweismatrix.md#TEST-00419)

<a id="PWM-02"></a>

## PWM-02 · Gemeinsame Wahl von Kreisen und Impuls

[PWM-02](gesamt.md#PWM-02) · [`plan_heat`](../../../custom_components/thermotwin/planner.py#L261) · [`Sequencer._prepare`](../../../custom_components/thermotwin/actuation.py#L1187)

Keine eigene Prüfkante.

<a id="PWM-03"></a>

## PWM-03 · Ventilnachlauf und letzte Durchflussstrecke

[PWM-03](gesamt.md#PWM-03) · [`Sequencer.step`](../../../custom_components/thermotwin/actuation.py#L1320) · [`HeatingCircuit`](../../../custom_components/thermotwin/thermal_water.py#L30) · [`Sequencer.flows`](../../../custom_components/thermotwin/actuation.py#L1372) · [`simulate`](../../../custom_components/thermotwin/planner_physics.py#L319) · [`Sequencer._stop`](../../../custom_components/thermotwin/actuation.py#L562)

- direkt · [TEST-00108](nachweismatrix.md#TEST-00108) · [TEST-00127](nachweismatrix.md#TEST-00127) · [TEST-00419](nachweismatrix.md#TEST-00419) · [TEST-00455](nachweismatrix.md#TEST-00455) · [TEST-00456](nachweismatrix.md#TEST-00456) · [TEST-00457](nachweismatrix.md#TEST-00457) · [TEST-00482](nachweismatrix.md#TEST-00482)

<a id="PWM-04"></a>

## PWM-04 · Vorbereitung vor der Periode

[PWM-04](gesamt.md#PWM-04) · [`plan_heat`](../../../custom_components/thermotwin/planner.py#L261) · [`Sequencer._prepare`](../../../custom_components/thermotwin/actuation.py#L1187)

- direkt · [TEST-00107](nachweismatrix.md#TEST-00107)

<a id="PWM-05"></a>

## PWM-05 · Kontinuierlicher Pumpenbetrieb

[PWM-05](gesamt.md#PWM-05) · [`Sequencer._continue_at_boundary`](../../../custom_components/thermotwin/actuation.py#L1103)

- direkt · [TEST-00116](nachweismatrix.md#TEST-00116) · [TEST-00117](nachweismatrix.md#TEST-00117) · [TEST-00118](nachweismatrix.md#TEST-00118)

<a id="PWM-06"></a>

## PWM-06 · Mindestlaufzeit und Mindestpause

[PWM-06](gesamt.md#PWM-06) · [`Sequencer._requested`](../../../custom_components/thermotwin/actuation.py#L1032)

- direkt · [TEST-00110](nachweismatrix.md#TEST-00110) · [TEST-00122](nachweismatrix.md#TEST-00122)

<a id="HYD-01"></a>

## HYD-01 · Anlagenspezifischer Durchflussnachweis

[HYD-01](gesamt.md#HYD-01) · [`Sequencer._prepare`](../../../custom_components/thermotwin/actuation.py#L1187) · [`ActuationProfile`](../../../custom_components/thermotwin/actuation_profiles.py#L34) · [`Sequencer._verified_passive_flow`](../../../custom_components/thermotwin/actuation.py#L466) · [`Sequencer._measured_flow`](../../../custom_components/thermotwin/actuation.py#L472) · [`Sequencer._enough_flow`](../../../custom_components/thermotwin/actuation.py#L547) · [`Sequencer.report_flow_measurement`](../../../custom_components/thermotwin/actuation.py#L505) · [`FlowMeasurement.lower_bound`](../../../custom_components/thermotwin/actuation_profiles.py#L173) · [`LocalControl.instrument`](../../../custom_components/thermotwin/local_control.py#L204) · [`ThermoTwinPanel.controllerSignals`](../../../custom_components/thermotwin/frontend/heating-panel.js#L2082)

- direkt · [TEST-00126](nachweismatrix.md#TEST-00126) · [TEST-00458](nachweismatrix.md#TEST-00458) · [TEST-00459](nachweismatrix.md#TEST-00459) · [TEST-00460](nachweismatrix.md#TEST-00460) · [TEST-00467](nachweismatrix.md#TEST-00467) · [TEST-00490](nachweismatrix.md#TEST-00490) · [TEST-00491](nachweismatrix.md#TEST-00491) · [TEST-00492](nachweismatrix.md#TEST-00492) · [TEST-00493](nachweismatrix.md#TEST-00493) · [TEST-00494](nachweismatrix.md#TEST-00494) · [TEST-00495](nachweismatrix.md#TEST-00495) · [TEST-00496](nachweismatrix.md#TEST-00496) · [TEST-00497](nachweismatrix.md#TEST-00497) · [TEST-00504](nachweismatrix.md#TEST-00504)
- extern · [CHECK-0017](nachweismatrix.md#CHECK-0017)

<a id="HYD-02"></a>

## HYD-02 · Kreismenge während des Impulses

[HYD-02](gesamt.md#HYD-02) · [`Sequencer.submit_plan`](../../../custom_components/thermotwin/actuation.py#L950) · [`Sequencer._tick_running`](../../../custom_components/thermotwin/actuation.py#L1115)

- direkt · [TEST-00118](nachweismatrix.md#TEST-00118) · [TEST-00461](nachweismatrix.md#TEST-00461)

<a id="HYD-03"></a>

## HYD-03 · Unterschiedliche Kreiswirkungen

[HYD-03](gesamt.md#HYD-03) · [`simulate`](../../../custom_components/thermotwin/planner_physics.py#L319) · [`allocate_flows`](../../../custom_components/thermotwin/thermal_water.py#L109)

- direkt · [TEST-00099](nachweismatrix.md#TEST-00099)

<a id="HYD-04"></a>

## HYD-04 · Gruppenwechsel unter externer PWM

[HYD-04](gesamt.md#HYD-04) · [`Sequencer._tick_running`](../../../custom_components/thermotwin/actuation.py#L1115) · [`Sequencer._period_measurements`](../../../custom_components/thermotwin/actuation.py#L1525) · [`Sequencer.snapshot`](../../../custom_components/thermotwin/actuation.py#L1537)

- direkt · [TEST-00109](nachweismatrix.md#TEST-00109)

<a id="HYD-05"></a>

## HYD-05 · Mindestdurchfluss ohne Überheizung

[HYD-05](gesamt.md#HYD-05) · [`Sequencer._prepare`](../../../custom_components/thermotwin/actuation.py#L1187) · [`ActuationProfile`](../../../custom_components/thermotwin/actuation_profiles.py#L34)

- direkt · [TEST-00099](nachweismatrix.md#TEST-00099)

<a id="HYD-06"></a>

## HYD-06 · Planersatz während Ventilbewegungen

[HYD-06](gesamt.md#HYD-06) · [`Sequencer.submit_plan`](../../../custom_components/thermotwin/actuation.py#L950) · [`Sequencer._tick_running`](../../../custom_components/thermotwin/actuation.py#L1115)

- direkt · [TEST-00101](nachweismatrix.md#TEST-00101) · [TEST-00108](nachweismatrix.md#TEST-00108) · [TEST-00127](nachweismatrix.md#TEST-00127)

<a id="PMP-01"></a>

## PMP-01 · Änderbare Periodendauer

[PMP-01](gesamt.md#PMP-01) · [`ActuationProfile`](../../../custom_components/thermotwin/actuation_profiles.py#L34) · [`Sequencer._roll_period`](../../../custom_components/thermotwin/actuation.py#L1084)

- direkt · [TEST-00002](nachweismatrix.md#TEST-00002) · [TEST-00022](nachweismatrix.md#TEST-00022) · [TEST-00096](nachweismatrix.md#TEST-00096) · [TEST-00283](nachweismatrix.md#TEST-00283)

<a id="PMP-02"></a>

## PMP-02 · Explizite Nullförderfreigabe

[PMP-02](gesamt.md#PMP-02) · [`Sequencer._prepare`](../../../custom_components/thermotwin/actuation.py#L1187) · [`ActuationProfile`](../../../custom_components/thermotwin/actuation_profiles.py#L34) · [`Sequencer._verified_passive_flow`](../../../custom_components/thermotwin/actuation.py#L466) · [`Sequencer._measured_flow`](../../../custom_components/thermotwin/actuation.py#L472) · [`Sequencer._tick_running`](../../../custom_components/thermotwin/actuation.py#L1115)

- direkt · [TEST-00110](nachweismatrix.md#TEST-00110) · [TEST-00462](nachweismatrix.md#TEST-00462) · [TEST-00463](nachweismatrix.md#TEST-00463) · [TEST-00464](nachweismatrix.md#TEST-00464) · [TEST-00465](nachweismatrix.md#TEST-00465) · [TEST-00468](nachweismatrix.md#TEST-00468) · [TEST-00469](nachweismatrix.md#TEST-00469)
- extern · [CHECK-0017](nachweismatrix.md#CHECK-0017)

<a id="PMP-03"></a>

## PMP-03 · Pumpenstartstrategien und Restbereitschaft

[PMP-03](gesamt.md#PMP-03) · [`plan_heat`](../../../custom_components/thermotwin/planner.py#L261) · [`Sequencer._prepare`](../../../custom_components/thermotwin/actuation.py#L1187)

- direkt · [TEST-00098](nachweismatrix.md#TEST-00098) · [TEST-00130](nachweismatrix.md#TEST-00130)

<a id="PMP-04"></a>

## PMP-04 · Pumpenlaufzeit und nutzbare Heizleistung

[PMP-04](gesamt.md#PMP-04) · [`ValveProfile`](../../../custom_components/thermotwin/actuation_profiles.py#L184)

- direkt · [TEST-00095](nachweismatrix.md#TEST-00095) · [TEST-00098](nachweismatrix.md#TEST-00098) · [TEST-00126](nachweismatrix.md#TEST-00126) · [TEST-00128](nachweismatrix.md#TEST-00128) · [TEST-00174](nachweismatrix.md#TEST-00174) · [TEST-00185](nachweismatrix.md#TEST-00185) · [TEST-00407](nachweismatrix.md#TEST-00407) · [TEST-00419](nachweismatrix.md#TEST-00419)

<a id="PMP-05"></a>

## PMP-05 · Gemeinsame adaptive Impulsplanung

[PMP-05](gesamt.md#PMP-05) · [`plan_heat`](../../../custom_components/thermotwin/planner.py#L261) · [`Sequencer._prepare`](../../../custom_components/thermotwin/actuation.py#L1187)

- direkt · [TEST-00107](nachweismatrix.md#TEST-00107) · [TEST-00266](nachweismatrix.md#TEST-00266) · [TEST-00274](nachweismatrix.md#TEST-00274)

<a id="PMP-06"></a>

## PMP-06 · Kontrollierter Periodenwechsel

[PMP-06](gesamt.md#PMP-06) · [`ActuationProfile`](../../../custom_components/thermotwin/actuation_profiles.py#L34) · [`Sequencer._roll_period`](../../../custom_components/thermotwin/actuation.py#L1084)

Keine eigene Prüfkante.

<a id="REQ-ACT-0100"></a>

## REQ-ACT-0100 · Sicherer interner Periodenwechsel

[REQ-ACT-0100](gesamt.md#REQ-ACT-0100) · [`ActuationProfile`](../../../custom_components/thermotwin/actuation_profiles.py#L34) · [`Sequencer._roll_period`](../../../custom_components/thermotwin/actuation.py#L1084)

- direkt · [TEST-00105](nachweismatrix.md#TEST-00105)

<a id="REQ-ACT-0101"></a>

## REQ-ACT-0101 · Reale externe Periode und unbekannte Phase

[REQ-ACT-0101](gesamt.md#REQ-ACT-0101) · [`ActuationProfile.blocked_reason`](../../../custom_components/thermotwin/actuation_profiles.py#L109) · [`Sequencer._roll_period`](../../../custom_components/thermotwin/actuation.py#L1084)

- direkt · [TEST-00095](nachweismatrix.md#TEST-00095) · [TEST-00105](nachweismatrix.md#TEST-00105) · [TEST-00115](nachweismatrix.md#TEST-00115)

<a id="REQ-ACT-0102"></a>

## REQ-ACT-0102 · Dokumentation der Startwahl und Wirkung

[REQ-ACT-0102](gesamt.md#REQ-ACT-0102) · [`Sequencer._report_period`](../../../custom_components/thermotwin/actuation.py#L1074) · [`Sequencer.snapshot`](../../../custom_components/thermotwin/actuation.py#L1537)

- direkt · [TEST-00095](nachweismatrix.md#TEST-00095) · [TEST-00419](nachweismatrix.md#TEST-00419)

<a id="REQ-DAT-0001"></a>

## REQ-DAT-0001 · Recorder unabhängig vom Modell prüfen

[REQ-DAT-0001](gesamt.md#REQ-DAT-0001) · [`RecorderHistory.async_probe`](../../../custom_components/thermotwin/recorder_history.py#L202) · [`LiveObserver._check_recorder_storage`](../../../custom_components/thermotwin/observe_live.py#L361)

- direkt · [TEST-00358](nachweismatrix.md#TEST-00358) · [TEST-00359](nachweismatrix.md#TEST-00359) · [TEST-00381](nachweismatrix.md#TEST-00381) · [TEST-00633](nachweismatrix.md#TEST-00633) · [TEST-00635](nachweismatrix.md#TEST-00635) · [TEST-00636](nachweismatrix.md#TEST-00636)
- thematisch · [TEST-00379](nachweismatrix.md#TEST-00379) · [TEST-00645](nachweismatrix.md#TEST-00645)

<a id="REQ-DAT-0002"></a>

## REQ-DAT-0002 · Doppelte Messreihen verhindern

[REQ-DAT-0002](gesamt.md#REQ-DAT-0002) · [`LiveObserver._sample`](../../../custom_components/thermotwin/observe_live.py#L874) · [`LiveBuffer.append`](../../../custom_components/thermotwin/observe_live_buffer.py#L30)

- direkt · [TEST-00357](nachweismatrix.md#TEST-00357) · [TEST-00358](nachweismatrix.md#TEST-00358) · [TEST-00359](nachweismatrix.md#TEST-00359) · [TEST-00633](nachweismatrix.md#TEST-00633)

<a id="REQ-DAT-0003"></a>

## REQ-DAT-0003 · Messidentität beim Istabgleich beachten

[REQ-DAT-0003](gesamt.md#REQ-DAT-0003) · [`tick`](../../../custom_components/thermotwin/room_forecast.py#L345) · [`merge`](../../../custom_components/thermotwin/recorder_merge.py#L236)

- direkt · [TEST-00354](nachweismatrix.md#TEST-00354) · [TEST-00356](nachweismatrix.md#TEST-00356) · [TEST-00358](nachweismatrix.md#TEST-00358) · [TEST-00863](nachweismatrix.md#TEST-00863) · [TEST-00871](nachweismatrix.md#TEST-00871) · [TEST-00872](nachweismatrix.md#TEST-00872) · [TEST-00873](nachweismatrix.md#TEST-00873)
- thematisch · [TEST-00386](nachweismatrix.md#TEST-00386) · [TEST-01025](nachweismatrix.md#TEST-01025) · [TEST-01026](nachweismatrix.md#TEST-01026) · [TEST-01027](nachweismatrix.md#TEST-01027) · [TEST-01028](nachweismatrix.md#TEST-01028) · [TEST-01029](nachweismatrix.md#TEST-01029) · [TEST-01030](nachweismatrix.md#TEST-01030) · [TEST-01031](nachweismatrix.md#TEST-01031) · [TEST-01032](nachweismatrix.md#TEST-01032) · [TEST-01033](nachweismatrix.md#TEST-01033) · [TEST-01034](nachweismatrix.md#TEST-01034) · [TEST-01035](nachweismatrix.md#TEST-01035) · [TEST-01036](nachweismatrix.md#TEST-01036) · [TEST-01037](nachweismatrix.md#TEST-01037) · [TEST-01038](nachweismatrix.md#TEST-01038) · [TEST-01039](nachweismatrix.md#TEST-01039) · [TEST-01040](nachweismatrix.md#TEST-01040) · [TEST-01041](nachweismatrix.md#TEST-01041) · [TEST-01042](nachweismatrix.md#TEST-01042)

<a id="REQ-SAFE-0001"></a>

## REQ-SAFE-0001 · Aktorzugriff in OBSERVE sperren

[REQ-SAFE-0001](gesamt.md#REQ-SAFE-0001) · [`handle_message`](../../../custom_components/thermotwin/panel.py#L151) · [`async_setup_entry`](../../../custom_components/thermotwin/__init__.py#L31) · [`HeatingPanel.retain_route`](../../../custom_components/thermotwin/panel.py#L73) · [`HeatingPanel.detach`](../../../custom_components/thermotwin/panel.py#L84) · [`SimulationConfigFlow.async_step_reconfigure`](../../../custom_components/thermotwin/config_flow.py#L31) · [`ThermoTwinPanel.refresh`](../../../custom_components/thermotwin/frontend/heating-panel.js#L913)

- direkt · [TEST-00005](nachweismatrix.md#TEST-00005) · [TEST-00008](nachweismatrix.md#TEST-00008) · [TEST-00009](nachweismatrix.md#TEST-00009) · [TEST-00012](nachweismatrix.md#TEST-00012) · [TEST-00069](nachweismatrix.md#TEST-00069) · [TEST-00113](nachweismatrix.md#TEST-00113) · [TEST-00358](nachweismatrix.md#TEST-00358) · [TEST-00637](nachweismatrix.md#TEST-00637) · [TEST-00638](nachweismatrix.md#TEST-00638) · [TEST-00795](nachweismatrix.md#TEST-00795) · [TEST-00796](nachweismatrix.md#TEST-00796)
- thematisch · [TEST-00010](nachweismatrix.md#TEST-00010) · [TEST-00011](nachweismatrix.md#TEST-00011) · [TEST-00797](nachweismatrix.md#TEST-00797) · [TEST-00798](nachweismatrix.md#TEST-00798)

<a id="REQ-PLN-0001"></a>

## REQ-PLN-0001 · Stundenprognosen paarweise bewerten

[REQ-PLN-0001](gesamt.md#REQ-PLN-0001) · [`tick`](../../../custom_components/thermotwin/room_forecast.py#L345) · [`ObserveStore.save_room_forecast_tick`](../../../custom_components/thermotwin/observe_store.py#L471)

- direkt · [TEST-00024](nachweismatrix.md#TEST-00024) · [TEST-00026](nachweismatrix.md#TEST-00026) · [TEST-00354](nachweismatrix.md#TEST-00354) · [TEST-00358](nachweismatrix.md#TEST-00358) · [TEST-00382](nachweismatrix.md#TEST-00382) · [TEST-00385](nachweismatrix.md#TEST-00385) · [TEST-00394](nachweismatrix.md#TEST-00394) · [TEST-00400](nachweismatrix.md#TEST-00400) · [TEST-00401](nachweismatrix.md#TEST-00401) · [TEST-00869](nachweismatrix.md#TEST-00869)
- thematisch · [TEST-00391](nachweismatrix.md#TEST-00391) · [TEST-00396](nachweismatrix.md#TEST-00396) · [TEST-00405](nachweismatrix.md#TEST-00405) · [TEST-00406](nachweismatrix.md#TEST-00406) · [TEST-00513](nachweismatrix.md#TEST-00513)

<a id="REQ-PLN-0002"></a>

## REQ-PLN-0002 · CO₂-Schwelle vorausschauend bewerten

[REQ-PLN-0002](gesamt.md#REQ-PLN-0002) · [`predict_ventilation`](../../../custom_components/thermotwin/room_ventilation.py#L117)

- direkt · [TEST-00009](nachweismatrix.md#TEST-00009) · [TEST-00353](nachweismatrix.md#TEST-00353) · [TEST-00389](nachweismatrix.md#TEST-00389) · [TEST-00401](nachweismatrix.md#TEST-00401) · [TEST-00403](nachweismatrix.md#TEST-00403) · [TEST-00410](nachweismatrix.md#TEST-00410) · [TEST-00411](nachweismatrix.md#TEST-00411) · [TEST-00412](nachweismatrix.md#TEST-00412) · [TEST-00413](nachweismatrix.md#TEST-00413) · [TEST-00414](nachweismatrix.md#TEST-00414) · [TEST-00415](nachweismatrix.md#TEST-00415) · [TEST-00416](nachweismatrix.md#TEST-00416) · [TEST-00418](nachweismatrix.md#TEST-00418)
- thematisch · [TEST-00513](nachweismatrix.md#TEST-00513)

<a id="REQ-PLN-0003"></a>

## REQ-PLN-0003 · Ausgaben zeitlich einfrieren

[REQ-PLN-0003](gesamt.md#REQ-PLN-0003) · [`tick`](../../../custom_components/thermotwin/room_forecast.py#L345) · [`ObserveStore.save_room_forecast_tick`](../../../custom_components/thermotwin/observe_store.py#L471)

- direkt · [TEST-00382](nachweismatrix.md#TEST-00382) · [TEST-00394](nachweismatrix.md#TEST-00394) · [TEST-00395](nachweismatrix.md#TEST-00395) · [TEST-00398](nachweismatrix.md#TEST-00398) · [TEST-00399](nachweismatrix.md#TEST-00399) · [TEST-00400](nachweismatrix.md#TEST-00400) · [TEST-00401](nachweismatrix.md#TEST-00401) · [TEST-00863](nachweismatrix.md#TEST-00863) · [TEST-00866](nachweismatrix.md#TEST-00866) · [TEST-00870](nachweismatrix.md#TEST-00870)
- thematisch · [TEST-00388](nachweismatrix.md#TEST-00388) · [TEST-00513](nachweismatrix.md#TEST-00513) · [TEST-00514](nachweismatrix.md#TEST-00514)

<a id="REQ-PLN-0004"></a>

## REQ-PLN-0004 · Luftwärmeverlust und Erwartungswert trennen

[REQ-PLN-0004](gesamt.md#REQ-PLN-0004) · [`predict_ventilation`](../../../custom_components/thermotwin/room_ventilation.py#L117)

- direkt · [TEST-00009](nachweismatrix.md#TEST-00009) · [TEST-00026](nachweismatrix.md#TEST-00026) · [TEST-00401](nachweismatrix.md#TEST-00401) · [TEST-00410](nachweismatrix.md#TEST-00410) · [TEST-00416](nachweismatrix.md#TEST-00416) · [TEST-00418](nachweismatrix.md#TEST-00418)

<a id="REQ-OPS-0001"></a>

## REQ-OPS-0001 · Passende Browsermodule laden

[REQ-OPS-0001](gesamt.md#REQ-OPS-0001) · [`HeatingPanel.async_register`](../../../custom_components/thermotwin/panel.py#L40)

- direkt · [TEST-00025](nachweismatrix.md#TEST-00025) · [TEST-00061](nachweismatrix.md#TEST-00061)
- manuell · [CHECK-0014](nachweismatrix.md#CHECK-0014)
- thematisch · [TEST-00662](nachweismatrix.md#TEST-00662)

<a id="REQ-PLN-0005"></a>

## REQ-PLN-0005 · Passiver Heizimpulsvergleich

[REQ-PLN-0005](gesamt.md#REQ-PLN-0005) · [`response_hours`](../../../custom_components/thermotwin/room_shadow.py#L41) · [`validate_profile`](../../../custom_components/thermotwin/room_forecast.py#L49) · [`validate_v2`](../../../custom_components/thermotwin/room_profile.py#L228) · [`_shadow`](../../../custom_components/thermotwin/room_profile.py#L81) · [`scenarios`](../../../custom_components/thermotwin/room_shadow.py#L55) · [`_evaluate`](../../../custom_components/thermotwin/room_forecast.py#L1053) · [`report`](../../../custom_components/thermotwin/room_forecast.py#L1333) · [`_shadow_at`](../../../custom_components/thermotwin/room_forecast.py#L805) · [`_continuous_since`](../../../custom_components/thermotwin/room_forecast.py#L501) · [`ThermoTwinRoomForecastCard.renderZone`](../../../custom_components/thermotwin/frontend/room-forecast-card.js#L1351) · [`ThermoTwinRoomForecastCard.renderShadow`](../../../custom_components/thermotwin/frontend/room-forecast-card.js#L2249) · [`formats`](../../../custom_components/thermotwin/frontend/room-forecast-card.js#L906)

- direkt · [TEST-00520](nachweismatrix.md#TEST-00520) · [TEST-00521](nachweismatrix.md#TEST-00521) · [TEST-00522](nachweismatrix.md#TEST-00522) · [TEST-00523](nachweismatrix.md#TEST-00523) · [TEST-00524](nachweismatrix.md#TEST-00524) · [TEST-00525](nachweismatrix.md#TEST-00525) · [TEST-00526](nachweismatrix.md#TEST-00526) · [TEST-00527](nachweismatrix.md#TEST-00527) · [TEST-00528](nachweismatrix.md#TEST-00528) · [TEST-00529](nachweismatrix.md#TEST-00529)

<a id="REQ-PLN-0006"></a>

## REQ-PLN-0006 · Passiver Tagesplan je Luftzone

[REQ-PLN-0006](gesamt.md#REQ-PLN-0006) · [`_schedule`](../../../custom_components/thermotwin/room_profile.py#L43) · [`validate_profile`](../../../custom_components/thermotwin/room_forecast.py#L49) · [`_shadow`](../../../custom_components/thermotwin/room_profile.py#L81) · [`_evaluate`](../../../custom_components/thermotwin/room_forecast.py#L1053) · [`report`](../../../custom_components/thermotwin/room_forecast.py#L1333) · [`_issue`](../../../custom_components/thermotwin/room_forecast.py#L293) · [`_shadow_at`](../../../custom_components/thermotwin/room_forecast.py#L805) · [`ThermoTwinRoomForecastCard.renderZone`](../../../custom_components/thermotwin/frontend/room-forecast-card.js#L1351) · [`ThermoTwinRoomForecastCard.renderShadowPlan`](../../../custom_components/thermotwin/frontend/room-forecast-card.js#L2654) · [`ThermoTwinRoomForecastCard.renderShadowPlanHour`](../../../custom_components/thermotwin/frontend/room-forecast-card.js#L2710) · [`formats`](../../../custom_components/thermotwin/frontend/room-forecast-card.js#L906) · [`hourly_baseline`](../../../custom_components/thermotwin/room_heat_plan.py#L19) · [`heat_plan`](../../../custom_components/thermotwin/room_heat_plan.py#L133) · [`_band`](../../../custom_components/thermotwin/room_heat_plan.py#L29) · [`_select`](../../../custom_components/thermotwin/room_heat_plan.py#L69) · [`_intervals`](../../../custom_components/thermotwin/room_heat_plan.py#L123) · [`_opening`](../../../custom_components/thermotwin/room_heat_plan.py#L40)

- direkt · [TEST-00530](nachweismatrix.md#TEST-00530) · [TEST-00531](nachweismatrix.md#TEST-00531) · [TEST-00532](nachweismatrix.md#TEST-00532) · [TEST-00533](nachweismatrix.md#TEST-00533) · [TEST-00534](nachweismatrix.md#TEST-00534) · [TEST-00535](nachweismatrix.md#TEST-00535) · [TEST-00536](nachweismatrix.md#TEST-00536) · [TEST-00537](nachweismatrix.md#TEST-00537) · [TEST-00538](nachweismatrix.md#TEST-00538) · [TEST-00539](nachweismatrix.md#TEST-00539) · [TEST-00540](nachweismatrix.md#TEST-00540) · [TEST-00541](nachweismatrix.md#TEST-00541) · [TEST-00542](nachweismatrix.md#TEST-00542) · [TEST-00543](nachweismatrix.md#TEST-00543)

<a id="REQ-PLN-0007"></a>

## REQ-PLN-0007 · Gemeinsame passive Pumpenplanung

[REQ-PLN-0007](gesamt.md#REQ-PLN-0007) · [`_shadow_joint`](../../../custom_components/thermotwin/room_profile.py#L157) · [`validate_profile`](../../../custom_components/thermotwin/room_forecast.py#L49) · [`validate_v2`](../../../custom_components/thermotwin/room_profile.py#L228) · [`_evaluate`](../../../custom_components/thermotwin/room_forecast.py#L1053) · [`report`](../../../custom_components/thermotwin/room_forecast.py#L1333) · [`_issue`](../../../custom_components/thermotwin/room_forecast.py#L293) · [`_joint_ready`](../../../custom_components/thermotwin/room_forecast.py#L896) · [`_continuous_since`](../../../custom_components/thermotwin/room_forecast.py#L501) · [`ThermoTwinRoomForecastCard.render`](../../../custom_components/thermotwin/frontend/room-forecast-card.js#L1212) · [`ThermoTwinRoomForecastCard.renderShadowJoint`](../../../custom_components/thermotwin/frontend/room-forecast-card.js#L2290) · [`ThermoTwinRoomForecastCard.renderShadowPlan`](../../../custom_components/thermotwin/frontend/room-forecast-card.js#L2654) · [`formats`](../../../custom_components/thermotwin/frontend/room-forecast-card.js#L906) · [`group_flows`](../../../custom_components/thermotwin/room_joint_plan.py#L21) · [`_pump`](../../../custom_components/thermotwin/room_joint_plan.py#L191) · [`joint_plan`](../../../custom_components/thermotwin/room_joint_plan.py#L228) · [`_fits`](../../../custom_components/thermotwin/room_joint_plan.py#L38) · [`_allocate`](../../../custom_components/thermotwin/room_joint_plan.py#L136) · [`_flow`](../../../custom_components/thermotwin/room_joint_plan.py#L32) · [`_zone`](../../../custom_components/thermotwin/room_joint_plan.py#L78) · [`_offer`](../../../custom_components/thermotwin/room_joint_plan.py#L111) · [`_summary`](../../../custom_components/thermotwin/room_joint_plan.py#L209) · [`_bundle`](../../../custom_components/thermotwin/room_joint_plan.py#L164)

- direkt · [TEST-00544](nachweismatrix.md#TEST-00544) · [TEST-00545](nachweismatrix.md#TEST-00545) · [TEST-00546](nachweismatrix.md#TEST-00546) · [TEST-00547](nachweismatrix.md#TEST-00547) · [TEST-00548](nachweismatrix.md#TEST-00548) · [TEST-00549](nachweismatrix.md#TEST-00549) · [TEST-00550](nachweismatrix.md#TEST-00550) · [TEST-00551](nachweismatrix.md#TEST-00551) · [TEST-00552](nachweismatrix.md#TEST-00552) · [TEST-00553](nachweismatrix.md#TEST-00553) · [TEST-00554](nachweismatrix.md#TEST-00554) · [TEST-00555](nachweismatrix.md#TEST-00555) · [TEST-00556](nachweismatrix.md#TEST-00556) · [TEST-00557](nachweismatrix.md#TEST-00557) · [TEST-00558](nachweismatrix.md#TEST-00558) · [TEST-00559](nachweismatrix.md#TEST-00559)

<a id="REQ-PLN-0008"></a>

## REQ-PLN-0008 · Fortlaufende passive Neuplanung

[REQ-PLN-0008](gesamt.md#REQ-PLN-0008) · [`hourly_weather`](../../../custom_components/thermotwin/observe_forecast.py#L16) · [`ForecastArchive._as_of`](../../../custom_components/thermotwin/observe_forecast.py#L160) · [`ForecastArchive._as_of_many`](../../../custom_components/thermotwin/observe_forecast.py#L149) · [`LiveObserver.async_room_forecast`](../../../custom_components/thermotwin/observe_live.py#L599) · [`ThermoTwinRoomForecastCard.render`](../../../custom_components/thermotwin/frontend/room-forecast-card.js#L1212) · [`ThermoTwinRoomForecastCard.renderShadowJoint`](../../../custom_components/thermotwin/frontend/room-forecast-card.js#L2290) · [`ThermoTwinRoomForecastCard.renderRollingZone`](../../../custom_components/thermotwin/frontend/room-forecast-card.js#L2615) · [`formats`](../../../custom_components/thermotwin/frontend/room-forecast-card.js#L906) · [`_shadow_joint`](../../../custom_components/thermotwin/room_profile.py#L157) · [`report`](../../../custom_components/thermotwin/room_forecast.py#L1333) · [`_evaluate`](../../../custom_components/thermotwin/room_forecast.py#L1053) · [`_rolling_snapshot`](../../../custom_components/thermotwin/room_forecast.py#L944) · [`projection`](../../../custom_components/thermotwin/room_rolling.py#L17) · [`response_hours`](../../../custom_components/thermotwin/room_shadow.py#L41) · [`rolling_plan`](../../../custom_components/thermotwin/room_rolling.py#L65) · [`_zone`](../../../custom_components/thermotwin/room_joint_plan.py#L78) · [`slab_balance`](../../../custom_components/thermotwin/room_thermal.py#L90) · [`heat_plan`](../../../custom_components/thermotwin/room_heat_plan.py#L133) · [`joint_plan`](../../../custom_components/thermotwin/room_joint_plan.py#L228)

- direkt · [TEST-00560](nachweismatrix.md#TEST-00560) · [TEST-00561](nachweismatrix.md#TEST-00561) · [TEST-00562](nachweismatrix.md#TEST-00562) · [TEST-00563](nachweismatrix.md#TEST-00563) · [TEST-00564](nachweismatrix.md#TEST-00564) · [TEST-00565](nachweismatrix.md#TEST-00565) · [TEST-00566](nachweismatrix.md#TEST-00566) · [TEST-00567](nachweismatrix.md#TEST-00567) · [TEST-00568](nachweismatrix.md#TEST-00568) · [TEST-00569](nachweismatrix.md#TEST-00569) · [TEST-00570](nachweismatrix.md#TEST-00570) · [TEST-00571](nachweismatrix.md#TEST-00571) · [TEST-00572](nachweismatrix.md#TEST-00572) · [TEST-00573](nachweismatrix.md#TEST-00573) · [TEST-00574](nachweismatrix.md#TEST-00574)

<a id="REQ-PLN-0009"></a>

## REQ-PLN-0009 · Stabile passive Neuplanung

[REQ-PLN-0009](gesamt.md#REQ-PLN-0009) · [`_shadow_joint`](../../../custom_components/thermotwin/room_profile.py#L157) · [`_shadow_stability`](../../../custom_components/thermotwin/room_profile.py#L128) · [`report`](../../../custom_components/thermotwin/room_forecast.py#L1333) · [`_rolling_snapshot`](../../../custom_components/thermotwin/room_forecast.py#L944) · [`stable_plan`](../../../custom_components/thermotwin/room_stability.py#L345) · [`LiveObserver.async_room_forecast`](../../../custom_components/thermotwin/observe_live.py#L599) · [`LiveObserver.async_stop`](../../../custom_components/thermotwin/observe_live.py#L1011) · [`ThermoTwinRoomForecastCard.render`](../../../custom_components/thermotwin/frontend/room-forecast-card.js#L1212) · [`ThermoTwinRoomForecastCard.renderShadowJoint`](../../../custom_components/thermotwin/frontend/room-forecast-card.js#L2290) · [`ThermoTwinRoomForecastCard.renderStability`](../../../custom_components/thermotwin/frontend/room-forecast-card.js#L2398) · [`_stroke`](../../../custom_components/thermotwin/room_stability.py#L20) · [`_observed`](../../../custom_components/thermotwin/room_stability.py#L41) · [`_inputs`](../../../custom_components/thermotwin/room_stability.py#L69) · [`_Schedule._required`](../../../custom_components/thermotwin/room_stability.py#L159) · [`_Schedule.reserve`](../../../custom_components/thermotwin/room_stability.py#L199) · [`_Schedule.build`](../../../custom_components/thermotwin/room_stability.py#L275) · [`_Schedule.interruptions`](../../../custom_components/thermotwin/room_stability.py#L310) · [`_Schedule._travel`](../../../custom_components/thermotwin/room_stability.py#L181) · [`_Schedule.summary`](../../../custom_components/thermotwin/room_stability.py#L316) · [`_slots`](../../../custom_components/thermotwin/room_stability.py#L129) · [`_acceptable`](../../../custom_components/thermotwin/room_stability.py#L325) · [`_valve_runs`](../../../custom_components/thermotwin/room_stability.py#L138) · [`_age`](../../../custom_components/thermotwin/room_stability.py#L30)

- direkt · [TEST-00575](nachweismatrix.md#TEST-00575) · [TEST-00576](nachweismatrix.md#TEST-00576) · [TEST-00577](nachweismatrix.md#TEST-00577) · [TEST-00578](nachweismatrix.md#TEST-00578) · [TEST-00579](nachweismatrix.md#TEST-00579) · [TEST-00580](nachweismatrix.md#TEST-00580) · [TEST-00581](nachweismatrix.md#TEST-00581) · [TEST-00582](nachweismatrix.md#TEST-00582) · [TEST-00583](nachweismatrix.md#TEST-00583) · [TEST-00584](nachweismatrix.md#TEST-00584) · [TEST-00585](nachweismatrix.md#TEST-00585) · [TEST-00586](nachweismatrix.md#TEST-00586) · [TEST-00587](nachweismatrix.md#TEST-00587) · [TEST-00588](nachweismatrix.md#TEST-00588) · [TEST-00589](nachweismatrix.md#TEST-00589) · [TEST-00590](nachweismatrix.md#TEST-00590) · [TEST-00591](nachweismatrix.md#TEST-00591) · [TEST-00592](nachweismatrix.md#TEST-00592)

<a id="REQ-PLN-0010"></a>

## REQ-PLN-0010 · Erholung nach einer Lüftung

[REQ-PLN-0010](gesamt.md#REQ-PLN-0010) · [`_shadow_stability`](../../../custom_components/thermotwin/room_profile.py#L128) · [`_ventilation_recovery`](../../../custom_components/thermotwin/room_forecast.py#L920) · [`_rolling_snapshot`](../../../custom_components/thermotwin/room_forecast.py#L944) · [`instantaneous_response`](../../../custom_components/thermotwin/room_shadow.py#L75) · [`point_baseline`](../../../custom_components/thermotwin/room_timeline.py#L22) · [`recovery_target`](../../../custom_components/thermotwin/room_recovery.py#L44) · [`Recovery.gap`](../../../custom_components/thermotwin/room_recovery.py#L25) · [`Recovery.report`](../../../custom_components/thermotwin/room_recovery.py#L35) · [`stable_plan`](../../../custom_components/thermotwin/room_stability.py#L345) · [`_Schedule._recover`](../../../custom_components/thermotwin/room_stability.py#L262) · [`_Schedule.mean_until`](../../../custom_components/thermotwin/room_stability.py#L254) · [`_acceptable`](../../../custom_components/thermotwin/room_stability.py#L325) · [`ThermoTwinRoomForecastCard.renderStabilityRecovery`](../../../custom_components/thermotwin/frontend/room-forecast-card.js#L2436)

- direkt · [TEST-00575](nachweismatrix.md#TEST-00575) · [TEST-00576](nachweismatrix.md#TEST-00576) · [TEST-00580](nachweismatrix.md#TEST-00580) · [TEST-00581](nachweismatrix.md#TEST-00581) · [TEST-00593](nachweismatrix.md#TEST-00593) · [TEST-00594](nachweismatrix.md#TEST-00594) · [TEST-00595](nachweismatrix.md#TEST-00595) · [TEST-00596](nachweismatrix.md#TEST-00596) · [TEST-00597](nachweismatrix.md#TEST-00597) · [TEST-00598](nachweismatrix.md#TEST-00598)

<a id="REQ-PLN-0011"></a>

## REQ-PLN-0011 · Bodenwärme vor erwarteter Lüftung

[REQ-PLN-0011](gesamt.md#REQ-PLN-0011) · [`reserves`](../../../custom_components/thermotwin/room_reserve.py#L43) · [`_storage_effect`](../../../custom_components/thermotwin/room_reserve.py#L23) · [`_advance`](../../../custom_components/thermotwin/room_reserve.py#L98) · [`advance`](../../../custom_components/thermotwin/room_reserve.py#L133) · [`no_lost_reserve`](../../../custom_components/thermotwin/room_reserve.py#L124) · [`_before`](../../../custom_components/thermotwin/room_reserve.py#L117) · [`summarize`](../../../custom_components/thermotwin/room_reserve.py#L174) · [`point_baseline`](../../../custom_components/thermotwin/room_timeline.py#L22) · [`recovery_target`](../../../custom_components/thermotwin/room_recovery.py#L44) · [`_shadow_stability`](../../../custom_components/thermotwin/room_profile.py#L128) · [`stable_plan`](../../../custom_components/thermotwin/room_stability.py#L345) · [`_acceptable`](../../../custom_components/thermotwin/room_stability.py#L325) · [`_Schedule.build`](../../../custom_components/thermotwin/room_stability.py#L275) · [`ThermoTwinRoomForecastCard.renderStabilityFloor`](../../../custom_components/thermotwin/frontend/room-forecast-card.js#L2483)

- direkt · [TEST-00599](nachweismatrix.md#TEST-00599) · [TEST-00602](nachweismatrix.md#TEST-00602) · [TEST-00603](nachweismatrix.md#TEST-00603) · [TEST-00604](nachweismatrix.md#TEST-00604) · [TEST-00605](nachweismatrix.md#TEST-00605) · [TEST-00606](nachweismatrix.md#TEST-00606)

<a id="REQ-PLN-0012"></a>

## REQ-PLN-0012 · Pumpenvergleich über eine Stunde

[REQ-PLN-0012](gesamt.md#REQ-PLN-0012) · [`stabilize`](../../../custom_components/thermotwin/room_hour.py#L62) · [`_score`](../../../custom_components/thermotwin/room_hour.py#L11) · [`_options`](../../../custom_components/thermotwin/room_hour.py#L18) · [`_shadow_stability`](../../../custom_components/thermotwin/room_profile.py#L128) · [`stable_plan`](../../../custom_components/thermotwin/room_stability.py#L345) · [`_acceptable`](../../../custom_components/thermotwin/room_stability.py#L325) · [`_Schedule.build`](../../../custom_components/thermotwin/room_stability.py#L275) · [`ThermoTwinRoomForecastCard.renderStabilityHour`](../../../custom_components/thermotwin/frontend/room-forecast-card.js#L2451)

- direkt · [TEST-00599](nachweismatrix.md#TEST-00599) · [TEST-00600](nachweismatrix.md#TEST-00600) · [TEST-00601](nachweismatrix.md#TEST-00601) · [TEST-00605](nachweismatrix.md#TEST-00605) · [TEST-00606](nachweismatrix.md#TEST-00606)

<a id="REQ-PLN-0013"></a>

## REQ-PLN-0013 · Manuelles Lüften nach Fensterkontakt

[REQ-PLN-0013](gesamt.md#REQ-PLN-0013) · [`manual_shift`](../../../custom_components/thermotwin/room_reserve.py#L157) · [`reserves`](../../../custom_components/thermotwin/room_reserve.py#L43) · [`advance`](../../../custom_components/thermotwin/room_reserve.py#L133) · [`_advance`](../../../custom_components/thermotwin/room_reserve.py#L98) · [`stable_plan`](../../../custom_components/thermotwin/room_stability.py#L345) · [`_inputs`](../../../custom_components/thermotwin/room_stability.py#L69) · [`_shadow_stability`](../../../custom_components/thermotwin/room_profile.py#L128) · [`recovery_target`](../../../custom_components/thermotwin/room_recovery.py#L44) · [`ThermoTwinRoomForecastCard.renderStability`](../../../custom_components/thermotwin/frontend/room-forecast-card.js#L2398) · [`ThermoTwinRoomForecastCard.renderStabilityFloor`](../../../custom_components/thermotwin/frontend/room-forecast-card.js#L2483)

- direkt · [TEST-00605](nachweismatrix.md#TEST-00605) · [TEST-00606](nachweismatrix.md#TEST-00606) · [TEST-00607](nachweismatrix.md#TEST-00607) · [TEST-00608](nachweismatrix.md#TEST-00608) · [TEST-00609](nachweismatrix.md#TEST-00609) · [TEST-00610](nachweismatrix.md#TEST-00610)

<a id="REQ-PLN-0014"></a>

## REQ-PLN-0014 · Geschätzte Messabschnitte im Heizplan

[REQ-PLN-0014](gesamt.md#REQ-PLN-0014) · [`reconstruct`](../../../custom_components/thermotwin/room_gaps.py#L152) · [`_replacements`](../../../custom_components/thermotwin/room_gaps.py#L109) · [`_fully_on`](../../../custom_components/thermotwin/room_gaps.py#L96) · [`_outages`](../../../custom_components/thermotwin/room_gaps.py#L47) · [`_evaluate`](../../../custom_components/thermotwin/room_forecast.py#L1053) · [`_temperature`](../../../custom_components/thermotwin/room_forecast.py#L230) · [`_rolling_snapshot`](../../../custom_components/thermotwin/room_forecast.py#L944) · [`_shadow_at`](../../../custom_components/thermotwin/room_forecast.py#L805) · [`report`](../../../custom_components/thermotwin/room_forecast.py#L1333) · [`merge`](../../../custom_components/thermotwin/recorder_merge.py#L236) · [`ThermoTwinRoomForecastCard.render`](../../../custom_components/thermotwin/frontend/room-forecast-card.js#L1212) · [`coverage_gaps`](../../../custom_components/thermotwin/room_gaps.py#L132) · [`_ShadowDiagnostics.coverage`](../../../custom_components/thermotwin/room_forecast.py#L715) · [`_covered_by_recorder`](../../../custom_components/thermotwin/room_gaps.py#L43) · [`_closed_raw_outages`](../../../custom_components/thermotwin/recorder_merge.py#L106) · [`_shadow_return_value`](../../../custom_components/thermotwin/recorder_merge.py#L92)

- direkt · [TEST-00570](nachweismatrix.md#TEST-00570) · [TEST-00605](nachweismatrix.md#TEST-00605) · [TEST-00606](nachweismatrix.md#TEST-00606) · [TEST-00611](nachweismatrix.md#TEST-00611) · [TEST-00612](nachweismatrix.md#TEST-00612) · [TEST-00613](nachweismatrix.md#TEST-00613) · [TEST-00614](nachweismatrix.md#TEST-00614) · [TEST-00615](nachweismatrix.md#TEST-00615) · [TEST-00616](nachweismatrix.md#TEST-00616) · [TEST-00617](nachweismatrix.md#TEST-00617) · [TEST-00618](nachweismatrix.md#TEST-00618) · [TEST-00619](nachweismatrix.md#TEST-00619) · [TEST-00620](nachweismatrix.md#TEST-00620) · [TEST-00621](nachweismatrix.md#TEST-00621) · [TEST-00622](nachweismatrix.md#TEST-00622) · [TEST-00623](nachweismatrix.md#TEST-00623) · [TEST-00624](nachweismatrix.md#TEST-00624) · [TEST-00625](nachweismatrix.md#TEST-00625) · [TEST-00626](nachweismatrix.md#TEST-00626) · [TEST-00860](nachweismatrix.md#TEST-00860) · [TEST-00861](nachweismatrix.md#TEST-00861) · [TEST-00862](nachweismatrix.md#TEST-00862)

<a id="REQ-PLN-0015"></a>

## REQ-PLN-0015 · Passive SHADOW-Diagnose im Hintergrund

[REQ-PLN-0015](gesamt.md#REQ-PLN-0015) · [`LiveObserver._start_shadow_diagnostics`](../../../custom_components/thermotwin/observe_live.py#L385) · [`LiveObserver._refresh_shadow_diagnostics`](../../../custom_components/thermotwin/observe_live.py#L421) · [`ShadowDiagnostics.signal_rows`](../../../custom_components/thermotwin/observe_shadow_diagnostics.py#L85) · [`plan_rows`](../../../custom_components/thermotwin/observe_shadow_diagnostics.py#L221) · [`async_setup_entry`](../../../custom_components/thermotwin/__init__.py#L31)

- direkt · [TEST-00637](nachweismatrix.md#TEST-00637) · [TEST-00638](nachweismatrix.md#TEST-00638) · [TEST-00639](nachweismatrix.md#TEST-00639) · [TEST-00640](nachweismatrix.md#TEST-00640)

<a id="REQ-PLN-0016"></a>

## REQ-PLN-0016 · Gemessene Spreizung in der passiven Neuplanung

[REQ-PLN-0016](gesamt.md#REQ-PLN-0016) · [`feedback`](../../../custom_components/thermotwin/room_hydronics.py#L202) · [`_commands`](../../../custom_components/thermotwin/room_hydronics.py#L100) · [`_runs`](../../../custom_components/thermotwin/room_hydronics.py#L116) · [`_chronological`](../../../custom_components/thermotwin/room_hydronics.py#L63) · [`_recoveries`](../../../custom_components/thermotwin/room_hydronics.py#L133) · [`_measure`](../../../custom_components/thermotwin/room_hydronics.py#L170) · [`Feedback.integrate`](../../../custom_components/thermotwin/room_hydronics.py#L35) · [`replace_reference`](../../../custom_components/thermotwin/room_hydronics.py#L239) · [`elapsed_pulses`](../../../custom_components/thermotwin/room_hydronics.py#L248) · [`span_overlaps`](../../../custom_components/thermotwin/room_gaps.py#L17) · [`_shadow_joint`](../../../custom_components/thermotwin/room_profile.py#L157) · [`_analog_spans`](../../../custom_components/thermotwin/observe_quality.py#L424) · [`_raw_spans`](../../../custom_components/thermotwin/recorder_merge.py#L50) · [`_evaluate`](../../../custom_components/thermotwin/room_forecast.py#L1053) · [`_frames`](../../../custom_components/thermotwin/room_forecast.py#L563) · [`rolling_plan`](../../../custom_components/thermotwin/room_rolling.py#L65) · [`projection`](../../../custom_components/thermotwin/room_rolling.py#L17) · [`_inputs`](../../../custom_components/thermotwin/room_stability.py#L69) · [`ThermoTwinRoomForecastCard.renderReturnFeedback`](../../../custom_components/thermotwin/frontend/room-forecast-card.js#L2516)

- direkt · [TEST-00566](nachweismatrix.md#TEST-00566) · [TEST-00580](nachweismatrix.md#TEST-00580) · [TEST-00663](nachweismatrix.md#TEST-00663) · [TEST-00664](nachweismatrix.md#TEST-00664) · [TEST-00665](nachweismatrix.md#TEST-00665) · [TEST-00666](nachweismatrix.md#TEST-00666) · [TEST-00667](nachweismatrix.md#TEST-00667) · [TEST-00668](nachweismatrix.md#TEST-00668) · [TEST-00669](nachweismatrix.md#TEST-00669) · [TEST-00670](nachweismatrix.md#TEST-00670) · [TEST-00671](nachweismatrix.md#TEST-00671) · [TEST-00672](nachweismatrix.md#TEST-00672) · [TEST-00673](nachweismatrix.md#TEST-00673)

<a id="REQ-PLN-0017"></a>

## REQ-PLN-0017 · Restwärme beim beobachteten Einzelstart

[REQ-PLN-0017](gesamt.md#REQ-PLN-0017) · [`_closed`](../../../custom_components/thermotwin/room_slab.py#L15) · [`_partial_segments`](../../../custom_components/thermotwin/room_slab.py#L30) · [`_prior`](../../../custom_components/thermotwin/room_slab.py#L55) · [`estimate`](../../../custom_components/thermotwin/room_slab.py#L82) · [`attach`](../../../custom_components/thermotwin/room_slab.py#L127) · [`_measure`](../../../custom_components/thermotwin/room_hydronics.py#L170) · [`_recoveries`](../../../custom_components/thermotwin/room_hydronics.py#L133) · [`_command_spans`](../../../custom_components/thermotwin/room_hydronics.py#L87) · [`start_air`](../../../custom_components/thermotwin/room_hydronics.py#L78) · [`_shadow_joint`](../../../custom_components/thermotwin/room_profile.py#L157) · [`_binary_spans`](../../../custom_components/thermotwin/observe_quality.py#L315) · [`_evaluate`](../../../custom_components/thermotwin/room_forecast.py#L1053) · [`_frames`](../../../custom_components/thermotwin/room_forecast.py#L563) · [`advance_storage`](../../../custom_components/thermotwin/room_thermal.py#L78) · [`slab_balance`](../../../custom_components/thermotwin/room_thermal.py#L90) · [`stored_response`](../../../custom_components/thermotwin/room_shadow.py#L14) · [`rolling_plan`](../../../custom_components/thermotwin/room_rolling.py#L65) · [`projection`](../../../custom_components/thermotwin/room_rolling.py#L17) · [`_inputs`](../../../custom_components/thermotwin/room_stability.py#L69) · [`ThermoTwinRoomForecastCard.renderSlabFeedback`](../../../custom_components/thermotwin/frontend/room-forecast-card.js#L2545)

- direkt · [TEST-00566](nachweismatrix.md#TEST-00566) · [TEST-00580](nachweismatrix.md#TEST-00580) · [TEST-00674](nachweismatrix.md#TEST-00674) · [TEST-00675](nachweismatrix.md#TEST-00675) · [TEST-00676](nachweismatrix.md#TEST-00676) · [TEST-00677](nachweismatrix.md#TEST-00677) · [TEST-00678](nachweismatrix.md#TEST-00678) · [TEST-00679](nachweismatrix.md#TEST-00679) · [TEST-00680](nachweismatrix.md#TEST-00680) · [TEST-00681](nachweismatrix.md#TEST-00681)

<a id="REQ-PLN-0018"></a>

## REQ-PLN-0018 · Kaltstartreferenz aus früheren Einzelstarts

[REQ-PLN-0018](gesamt.md#REQ-PLN-0018) · [`enabled`](../../../custom_components/thermotwin/room_cold.py#L24) · [`measurements`](../../../custom_components/thermotwin/room_cold.py#L28) · [`_signal`](../../../custom_components/thermotwin/room_cold.py#L34) · [`_active`](../../../custom_components/thermotwin/room_cold.py#L40) · [`identity`](../../../custom_components/thermotwin/room_cold.py#L44) · [`_outside`](../../../custom_components/thermotwin/room_cold.py#L60) · [`_quiet_commands`](../../../custom_components/thermotwin/room_cold.py#L74) · [`_quiet`](../../../custom_components/thermotwin/room_cold.py#L85) · [`observations`](../../../custom_components/thermotwin/room_cold.py#L105) · [`valid`](../../../custom_components/thermotwin/room_cold.py#L143) · [`_location`](../../../custom_components/thermotwin/room_cold.py#L166) · [`references`](../../../custom_components/thermotwin/room_cold.py#L187) · [`_shadow_joint`](../../../custom_components/thermotwin/room_profile.py#L157) · [`estimate`](../../../custom_components/thermotwin/room_slab.py#L82) · [`attach`](../../../custom_components/thermotwin/room_slab.py#L127) · [`_closed`](../../../custom_components/thermotwin/room_slab.py#L15) · [`_measure`](../../../custom_components/thermotwin/room_hydronics.py#L170) · [`feedback`](../../../custom_components/thermotwin/room_hydronics.py#L202) · [`tick`](../../../custom_components/thermotwin/room_forecast.py#L345) · [`cold_candidates`](../../../custom_components/thermotwin/room_forecast.py#L326) · [`_evaluate`](../../../custom_components/thermotwin/room_forecast.py#L1053) · [`report`](../../../custom_components/thermotwin/room_forecast.py#L1333) · [`LiveObserver._room_forecast_hour`](../../../custom_components/thermotwin/observe_live.py#L560) · [`LiveObserver._open`](../../../custom_components/thermotwin/observe_live.py#L130) · [`ObserveStore.initialize_room_forecasts`](../../../custom_components/thermotwin/observe_store.py#L312) · [`ObserveStore.put_room_forecast_profile`](../../../custom_components/thermotwin/observe_store.py#L361) · [`ObserveStore.cold_samples`](../../../custom_components/thermotwin/observe_store.py#L385) · [`ObserveStore.cold_retention`](../../../custom_components/thermotwin/observe_store.py#L404) · [`ObserveStore.save_cold_samples`](../../../custom_components/thermotwin/observe_store.py#L412) · [`ObserveStore.prune`](../../../custom_components/thermotwin/observe_store.py#L503) · [`rolling_plan`](../../../custom_components/thermotwin/room_rolling.py#L65) · [`_validate_migration`](../../../custom_components/thermotwin/project_backup.py#L106) · [`_validate_observe_data`](../../../custom_components/thermotwin/project_backup.py#L217) · [`ThermoTwinRoomForecastCard.renderSlabFeedback`](../../../custom_components/thermotwin/frontend/room-forecast-card.js#L2545)

- direkt · [TEST-00566](nachweismatrix.md#TEST-00566) · [TEST-00580](nachweismatrix.md#TEST-00580) · [TEST-00682](nachweismatrix.md#TEST-00682) · [TEST-00683](nachweismatrix.md#TEST-00683) · [TEST-00684](nachweismatrix.md#TEST-00684) · [TEST-00685](nachweismatrix.md#TEST-00685) · [TEST-00686](nachweismatrix.md#TEST-00686) · [TEST-00687](nachweismatrix.md#TEST-00687) · [TEST-00688](nachweismatrix.md#TEST-00688) · [TEST-00689](nachweismatrix.md#TEST-00689) · [TEST-00690](nachweismatrix.md#TEST-00690) · [TEST-00691](nachweismatrix.md#TEST-00691)

<a id="REQ-PLN-0019"></a>

## REQ-PLN-0019 · Präsenz in der passiven Neuplanung

[REQ-PLN-0019](gesamt.md#REQ-PLN-0019) · [`validate`](../../../custom_components/thermotwin/room_presence.py#L10) · [`_minutes`](../../../custom_components/thermotwin/room_presence.py#L42) · [`_active`](../../../custom_components/thermotwin/room_presence.py#L55) · [`activity_weight`](../../../custom_components/thermotwin/room_presence.py#L70) · [`observe`](../../../custom_components/thermotwin/room_presence.py#L81) · [`_shadow_joint`](../../../custom_components/thermotwin/room_profile.py#L157) · [`roles`](../../../custom_components/thermotwin/room_profile.py#L361) · [`_evaluate`](../../../custom_components/thermotwin/room_forecast.py#L1053) · [`bind_profile`](../../../custom_components/thermotwin/room_forecast.py#L126) · [`_selected`](../../../custom_components/thermotwin/room_forecast.py#L282) · [`projection`](../../../custom_components/thermotwin/room_rolling.py#L17) · [`rolling_plan`](../../../custom_components/thermotwin/room_rolling.py#L65) · [`LiveObserver._mapping`](../../../custom_components/thermotwin/observe_live.py#L208) · [`LiveObserver._sample`](../../../custom_components/thermotwin/observe_live.py#L874) · [`_normalize`](../../../custom_components/thermotwin/observe_quality.py#L128) · [`_collect_version`](../../../custom_components/thermotwin/observe_quality.py#L523) · [`ShadowDiagnostics.signal_rows`](../../../custom_components/thermotwin/observe_shadow_diagnostics.py#L85) · [`_raw_spans`](../../../custom_components/thermotwin/recorder_merge.py#L50) · [`_journal_spans`](../../../custom_components/thermotwin/recorder_merge.py#L195) · [`RecorderHistory._target`](../../../custom_components/thermotwin/recorder_history.py#L126) · [`_read_events`](../../../custom_components/thermotwin/recorder_history.py#L489) · [`_read_predecessors`](../../../custom_components/thermotwin/recorder_history.py#L584) · [`_validate_presence_binding`](../../../custom_components/thermotwin/project_backup.py#L131) · [`_validated_observe_bindings`](../../../custom_components/thermotwin/project_backup.py#L142) · [`_validate_observe_profile`](../../../custom_components/thermotwin/project_backup.py#L185) · [`ThermoTwinRoomForecastCard.renderPresence`](../../../custom_components/thermotwin/frontend/room-forecast-card.js#L2597) · [`ThermoTwinPanel.updateObservation`](../../../custom_components/thermotwin/frontend/heating-panel.js#L1713)

- direkt · [TEST-00027](nachweismatrix.md#TEST-00027) · [TEST-00566](nachweismatrix.md#TEST-00566) · [TEST-00580](nachweismatrix.md#TEST-00580) · [TEST-00630](nachweismatrix.md#TEST-00630) · [TEST-00638](nachweismatrix.md#TEST-00638) · [TEST-00692](nachweismatrix.md#TEST-00692) · [TEST-00693](nachweismatrix.md#TEST-00693) · [TEST-00694](nachweismatrix.md#TEST-00694) · [TEST-00695](nachweismatrix.md#TEST-00695) · [TEST-00696](nachweismatrix.md#TEST-00696) · [TEST-00697](nachweismatrix.md#TEST-00697) · [TEST-00698](nachweismatrix.md#TEST-00698) · [TEST-00699](nachweismatrix.md#TEST-00699) · [TEST-00700](nachweismatrix.md#TEST-00700)

<a id="REQ-PLN-0020"></a>

## REQ-PLN-0020 · Gemeinsame Lüftung und örtliche Wiedererwärmung

[REQ-PLN-0020](gesamt.md#REQ-PLN-0020) · [`_observed`](../../../custom_components/thermotwin/room_airing.py#L17) · [`_episode`](../../../custom_components/thermotwin/room_airing.py#L21) · [`_overlap`](../../../custom_components/thermotwin/room_airing.py#L39) · [`_temperature`](../../../custom_components/thermotwin/room_airing.py#L56) · [`_elapsed`](../../../custom_components/thermotwin/room_airing.py#L60) · [`observe`](../../../custom_components/thermotwin/room_airing.py#L74) · [`adjustment`](../../../custom_components/thermotwin/room_airing.py#L113) · [`replaced_heat`](../../../custom_components/thermotwin/room_airing.py#L148) · [`scenarios`](../../../custom_components/thermotwin/room_airing.py#L156) · [`_shadow_joint`](../../../custom_components/thermotwin/room_profile.py#L157) · [`_evaluate`](../../../custom_components/thermotwin/room_forecast.py#L1053) · [`_ventilation_recovery`](../../../custom_components/thermotwin/room_forecast.py#L920) · [`projection`](../../../custom_components/thermotwin/room_rolling.py#L17) · [`rolling_plan`](../../../custom_components/thermotwin/room_rolling.py#L65) · [`_inputs`](../../../custom_components/thermotwin/room_stability.py#L69) · [`stable_plan`](../../../custom_components/thermotwin/room_stability.py#L345) · [`_storage_effect`](../../../custom_components/thermotwin/room_reserve.py#L23) · [`reserves`](../../../custom_components/thermotwin/room_reserve.py#L43) · [`manual_shift`](../../../custom_components/thermotwin/room_reserve.py#L157) · [`recovery_target`](../../../custom_components/thermotwin/room_recovery.py#L44) · [`ThermoTwinRoomForecastCard.renderSharedAiring`](../../../custom_components/thermotwin/frontend/room-forecast-card.js#L2578) · [`ThermoTwinRoomForecastCard.renderStabilityFloor`](../../../custom_components/thermotwin/frontend/room-forecast-card.js#L2483)

- direkt · [TEST-00566](nachweismatrix.md#TEST-00566) · [TEST-00580](nachweismatrix.md#TEST-00580) · [TEST-00605](nachweismatrix.md#TEST-00605) · [TEST-00606](nachweismatrix.md#TEST-00606) · [TEST-00701](nachweismatrix.md#TEST-00701) · [TEST-00702](nachweismatrix.md#TEST-00702) · [TEST-00703](nachweismatrix.md#TEST-00703) · [TEST-00704](nachweismatrix.md#TEST-00704) · [TEST-00705](nachweismatrix.md#TEST-00705) · [TEST-00706](nachweismatrix.md#TEST-00706) · [TEST-00707](nachweismatrix.md#TEST-00707) · [TEST-00708](nachweismatrix.md#TEST-00708) · [TEST-00709](nachweismatrix.md#TEST-00709) · [TEST-00710](nachweismatrix.md#TEST-00710) · [TEST-00720](nachweismatrix.md#TEST-00720)

<a id="REQ-PLN-0021"></a>

## REQ-PLN-0021 · Dreiphasige Erholung nach gemeinsamer Lüftung

[REQ-PLN-0021](gesamt.md#REQ-PLN-0021) · [`Rewarming.__post_init__`](../../../custom_components/thermotwin/room_rewarming.py#L28) · [`_segments`](../../../custom_components/thermotwin/room_rewarming.py#L39) · [`integral`](../../../custom_components/thermotwin/room_rewarming.py#L75) · [`remaining`](../../../custom_components/thermotwin/room_rewarming.py#L65) · [`_shadow_joint`](../../../custom_components/thermotwin/room_profile.py#L157) · [`observe`](../../../custom_components/thermotwin/room_airing.py#L74) · [`adjustment`](../../../custom_components/thermotwin/room_airing.py#L113)

- direkt · [TEST-00711](nachweismatrix.md#TEST-00711) · [TEST-00712](nachweismatrix.md#TEST-00712) · [TEST-00713](nachweismatrix.md#TEST-00713) · [TEST-00714](nachweismatrix.md#TEST-00714) · [TEST-00715](nachweismatrix.md#TEST-00715) · [TEST-00716](nachweismatrix.md#TEST-00716) · [TEST-00717](nachweismatrix.md#TEST-00717) · [TEST-00718](nachweismatrix.md#TEST-00718) · [TEST-00719](nachweismatrix.md#TEST-00719) · [TEST-00720](nachweismatrix.md#TEST-00720)

<a id="REQ-PLN-0022"></a>

## REQ-PLN-0022 · Persönliche Wochenpunkte der Luftzone

[REQ-PLN-0022](gesamt.md#REQ-PLN-0022) · [`initial`](../../../custom_components/thermotwin/comfort.py#L130) · [`validate`](../../../custom_components/thermotwin/comfort.py#L87) · [`WeeklyPeriods.at`](../../../custom_components/thermotwin/comfort.py#L188) · [`apply`](../../../custom_components/thermotwin/comfort.py#L228) · [`_band`](../../../custom_components/thermotwin/room_heat_plan.py#L29) · [`report`](../../../custom_components/thermotwin/room_forecast.py#L1333) · [`ObserveStore.put_room_forecast_profile`](../../../custom_components/thermotwin/observe_store.py#L361) · [`ComfortDialog.week`](../../../custom_components/thermotwin/frontend/heating-panel.js#L3967) · [`ComfortDialog.timeline`](../../../custom_components/thermotwin/frontend/heating-panel.js#L4052) · [`ComfortDialog.band`](../../../custom_components/thermotwin/frontend/heating-panel.js#L3901) · [`ComfortDialog.save`](../../../custom_components/thermotwin/frontend/heating-panel.js#L4229)

- direkt · [TEST-00721](nachweismatrix.md#TEST-00721) · [TEST-00724](nachweismatrix.md#TEST-00724) · [TEST-00725](nachweismatrix.md#TEST-00725) · [TEST-00728](nachweismatrix.md#TEST-00728) · [TEST-00729](nachweismatrix.md#TEST-00729) · [TEST-00732](nachweismatrix.md#TEST-00732) · [TEST-00736](nachweismatrix.md#TEST-00736) · [TEST-00948](nachweismatrix.md#TEST-00948) · [TEST-00949](nachweismatrix.md#TEST-00949)

<a id="REQ-PLN-0023"></a>

## REQ-PLN-0023 · Befristete Übersteuerung je Zone

[REQ-PLN-0023](gesamt.md#REQ-PLN-0023) · [`change`](../../../custom_components/thermotwin/comfort.py#L246) · [`running`](../../../custom_components/thermotwin/comfort.py#L172) · [`_end`](../../../custom_components/thermotwin/comfort.py#L165) · [`ComfortPrograms.async_load`](../../../custom_components/thermotwin/comfort_live.py#L51) · [`ComfortPrograms.async_request`](../../../custom_components/thermotwin/comfort_live.py#L126) · [`ObserveStore.save_comfort`](../../../custom_components/thermotwin/observe_store.py#L350) · [`ObserveStore.comfort_state`](../../../custom_components/thermotwin/observe_store.py#L345) · [`_validate_observe_data`](../../../custom_components/thermotwin/project_backup.py#L217) · [`ComfortDialog.presets`](../../../custom_components/thermotwin/frontend/heating-panel.js#L4142) · [`ComfortDialog.override`](../../../custom_components/thermotwin/frontend/heating-panel.js#L4210)

- direkt · [TEST-00721](nachweismatrix.md#TEST-00721) · [TEST-00722](nachweismatrix.md#TEST-00722) · [TEST-00723](nachweismatrix.md#TEST-00723) · [TEST-00724](nachweismatrix.md#TEST-00724) · [TEST-00725](nachweismatrix.md#TEST-00725) · [TEST-00726](nachweismatrix.md#TEST-00726) · [TEST-00727](nachweismatrix.md#TEST-00727) · [TEST-00731](nachweismatrix.md#TEST-00731) · [TEST-00733](nachweismatrix.md#TEST-00733) · [TEST-00734](nachweismatrix.md#TEST-00734) · [TEST-00776](nachweismatrix.md#TEST-00776) · [TEST-00777](nachweismatrix.md#TEST-00777)

<a id="REQ-PLN-0024"></a>

## REQ-PLN-0024 · Binäres Signal je Raumprogramm

[REQ-PLN-0024](gesamt.md#REQ-PLN-0024) · [`register_programs`](../../../custom_components/thermotwin/comfort_switch.py#L12) · [`ProgramSwitch.is_on`](../../../custom_components/thermotwin/comfort_switch.py#L60) · [`ProgramSwitch.async_turn_on`](../../../custom_components/thermotwin/comfort_switch.py#L65) · [`ProgramSwitch.async_turn_off`](../../../custom_components/thermotwin/comfort_switch.py#L68) · [`switch_uid`](../../../custom_components/thermotwin/comfort_live.py#L21) · [`ComfortPrograms._publish`](../../../custom_components/thermotwin/comfort_live.py#L70) · [`ComfortPrograms._deadline`](../../../custom_components/thermotwin/comfort_live.py#L79) · [`ComfortPrograms.async_expire`](../../../custom_components/thermotwin/comfort_live.py#L87) · [`handle_message`](../../../custom_components/thermotwin/panel.py#L151) · [`ComfortDialog.refreshActive`](../../../custom_components/thermotwin/frontend/heating-panel.js#L3881) · [`ComfortDialog.scheduleRefresh`](../../../custom_components/thermotwin/frontend/heating-panel.js#L3719)

- direkt · [TEST-00722](nachweismatrix.md#TEST-00722) · [TEST-00724](nachweismatrix.md#TEST-00724) · [TEST-00726](nachweismatrix.md#TEST-00726) · [TEST-00727](nachweismatrix.md#TEST-00727) · [TEST-00730](nachweismatrix.md#TEST-00730) · [TEST-00731](nachweismatrix.md#TEST-00731) · [TEST-00733](nachweismatrix.md#TEST-00733) · [TEST-00735](nachweismatrix.md#TEST-00735) · [TEST-00736](nachweismatrix.md#TEST-00736)

<a id="REQ-PLN-0025"></a>

## REQ-PLN-0025 · Bestätigte Anlagenzuordnung

[REQ-PLN-0025](gesamt.md#REQ-PLN-0025) · [`Installation.async_request`](../../../custom_components/thermotwin/installation.py#L460) · [`Installation._begin`](../../../custom_components/thermotwin/installation.py#L321) · [`proposal`](../../../custom_components/thermotwin/installation_profile.py#L37) · [`candidates`](../../../custom_components/thermotwin/installation_profile.py#L81) · [`prepare_sources`](../../../custom_components/thermotwin/installation_profile.py#L161) · [`handle_message`](../../../custom_components/thermotwin/panel.py#L151) · [`InstallationDialog.createDraft`](../../../custom_components/thermotwin/frontend/installation-dialog.js#L183) · [`InstallationDialog.selection`](../../../custom_components/thermotwin/frontend/installation-dialog.js#L308)

- direkt · [TEST-00735](nachweismatrix.md#TEST-00735) · [TEST-00737](nachweismatrix.md#TEST-00737) · [TEST-00740](nachweismatrix.md#TEST-00740) · [TEST-00741](nachweismatrix.md#TEST-00741) · [TEST-00751](nachweismatrix.md#TEST-00751) · [TEST-00773](nachweismatrix.md#TEST-00773) · [TEST-00789](nachweismatrix.md#TEST-00789)

<a id="REQ-PLN-0026"></a>

## REQ-PLN-0026 · Wiederaufnehmbarer Historienscan

[REQ-PLN-0026](gesamt.md#REQ-PLN-0026) · [`Installation._process`](../../../custom_components/thermotwin/installation.py#L185) · [`Installation.async_close`](../../../custom_components/thermotwin/installation.py#L107) · [`InstallationHistory.async_inventory`](../../../custom_components/thermotwin/installation_history.py#L200) · [`InstallationHistory.async_block`](../../../custom_components/thermotwin/installation_history.py#L204) · [`_integrate`](../../../custom_components/thermotwin/installation_history.py#L336) · [`events`](../../../custom_components/thermotwin/installation_history_db.py#L108) · [`inventory`](../../../custom_components/thermotwin/installation_history_db.py#L62) · [`means`](../../../custom_components/thermotwin/installation_history_db.py#L93) · [`checkpoint`](../../../custom_components/thermotwin/installation_store.py#L193) · [`validate_archive`](../../../custom_components/thermotwin/installation_store.py#L141)

- direkt · [TEST-00737](nachweismatrix.md#TEST-00737) · [TEST-00738](nachweismatrix.md#TEST-00738) · [TEST-00739](nachweismatrix.md#TEST-00739) · [TEST-00742](nachweismatrix.md#TEST-00742) · [TEST-00746](nachweismatrix.md#TEST-00746) · [TEST-00747](nachweismatrix.md#TEST-00747) · [TEST-00748](nachweismatrix.md#TEST-00748) · [TEST-00749](nachweismatrix.md#TEST-00749) · [TEST-00750](nachweismatrix.md#TEST-00750) · [TEST-00751](nachweismatrix.md#TEST-00751) · [TEST-00752](nachweismatrix.md#TEST-00752) · [TEST-00753](nachweismatrix.md#TEST-00753) · [TEST-00754](nachweismatrix.md#TEST-00754) · [TEST-00755](nachweismatrix.md#TEST-00755) · [TEST-00773](nachweismatrix.md#TEST-00773) · [TEST-00789](nachweismatrix.md#TEST-00789)
- thematisch · [TEST-01043](nachweismatrix.md#TEST-01043) · [TEST-01044](nachweismatrix.md#TEST-01044) · [TEST-01045](nachweismatrix.md#TEST-01045) · [TEST-01046](nachweismatrix.md#TEST-01046)

<a id="REQ-PLN-0027"></a>

## REQ-PLN-0027 · Geprüfte Parameter je Luftzone

[REQ-PLN-0027](gesamt.md#REQ-PLN-0027) · [`fit`](../../../custom_components/thermotwin/room_physics_fit.py#L347) · [`PhysicsSurvey._run`](../../../custom_components/thermotwin/room_physics_live.py#L138) · [`Installation._publish`](../../../custom_components/thermotwin/installation.py#L373) · [`merge_selected`](../../../custom_components/thermotwin/installation_profile.py#L186) · [`fit`](../../../custom_components/thermotwin/installation_fit.py#L329) · [`_samples`](../../../custom_components/thermotwin/installation_fit.py#L125) · [`_evaluate`](../../../custom_components/thermotwin/installation_fit.py#L241) · [`select`](../../../custom_components/thermotwin/installation_fit_solver.py#L139) · [`independent_variation`](../../../custom_components/thermotwin/installation_fit_solver.py#L72) · [`_evidence`](../../../custom_components/thermotwin/installation_store.py#L41) · [`fit_zone`](../../../custom_components/thermotwin/installation_store.py#L242) · [`InstallationDialog.review`](../../../custom_components/thermotwin/frontend/installation-dialog.js#L629) · [`_identify`](../../../custom_components/thermotwin/room_physics_fit.py#L278) · [`floor_step`](../../../custom_components/thermotwin/room_physics_storage.py#L14) · [`heat_response`](../../../custom_components/thermotwin/room_physics_storage.py#L83) · [`idle_models`](../../../custom_components/thermotwin/room_physics_storage.py#L73) · [`step`](../../../custom_components/thermotwin/room_physics_opt.py#L53) · [`optimize`](../../../custom_components/thermotwin/room_physics_opt_search.py#L144) · [`compare`](../../../custom_components/thermotwin/room_physics_trial.py#L80) · [`refine`](../../../custom_components/thermotwin/room_physics_cycles.py#L151) · [`calibrate`](../../../custom_components/thermotwin/room_hydraulics.py#L118) · [`search_transport`](../../../custom_components/thermotwin/room_hydraulics.py#L232) · [`change`](../../../custom_components/thermotwin/room_calibration.py#L79) · [`extract`](../../../custom_components/thermotwin/room_pipe_history.py#L29) · [`compare`](../../../custom_components/thermotwin/room_mpc_network.py#L98) · [`response`](../../../custom_components/thermotwin/room_mpc_network.py#L11) · [`calibrate_supply`](../../../custom_components/thermotwin/room_hydraulics_supply.py#L22) · [`capture`](../../../custom_components/thermotwin/room_physics_observer.py#L13) · [`reconstruct`](../../../custom_components/thermotwin/room_physics_observer.py#L68) · [`baseline`](../../../custom_components/thermotwin/room_physics_observer.py#L103) · [`project`](../../../custom_components/thermotwin/room_physics_air_response.py#L102) · [`mix_air`](../../../custom_components/thermotwin/room_physics_air_response.py#L137) · [`evaluate`](../../../custom_components/thermotwin/room_physics_live.py#L20)

- direkt · [TEST-00738](nachweismatrix.md#TEST-00738) · [TEST-00739](nachweismatrix.md#TEST-00739) · [TEST-00741](nachweismatrix.md#TEST-00741) · [TEST-00743](nachweismatrix.md#TEST-00743) · [TEST-00756](nachweismatrix.md#TEST-00756) · [TEST-00757](nachweismatrix.md#TEST-00757) · [TEST-00758](nachweismatrix.md#TEST-00758) · [TEST-00759](nachweismatrix.md#TEST-00759) · [TEST-00760](nachweismatrix.md#TEST-00760) · [TEST-00761](nachweismatrix.md#TEST-00761) · [TEST-00762](nachweismatrix.md#TEST-00762) · [TEST-00763](nachweismatrix.md#TEST-00763) · [TEST-00764](nachweismatrix.md#TEST-00764) · [TEST-00765](nachweismatrix.md#TEST-00765) · [TEST-00773](nachweismatrix.md#TEST-00773) · [TEST-00790](nachweismatrix.md#TEST-00790) · [TEST-00937](nachweismatrix.md#TEST-00937) · [TEST-00938](nachweismatrix.md#TEST-00938) · [TEST-00939](nachweismatrix.md#TEST-00939) · [TEST-00940](nachweismatrix.md#TEST-00940) · [TEST-00941](nachweismatrix.md#TEST-00941) · [TEST-00942](nachweismatrix.md#TEST-00942) · [TEST-00943](nachweismatrix.md#TEST-00943) · [TEST-00944](nachweismatrix.md#TEST-00944) · [TEST-00945](nachweismatrix.md#TEST-00945) · [TEST-00946](nachweismatrix.md#TEST-00946) · [TEST-00950](nachweismatrix.md#TEST-00950) · [TEST-00951](nachweismatrix.md#TEST-00951) · [TEST-00952](nachweismatrix.md#TEST-00952) · [TEST-00953](nachweismatrix.md#TEST-00953) · [TEST-00954](nachweismatrix.md#TEST-00954) · [TEST-00955](nachweismatrix.md#TEST-00955) · [TEST-00956](nachweismatrix.md#TEST-00956) · [TEST-00957](nachweismatrix.md#TEST-00957) · [TEST-00958](nachweismatrix.md#TEST-00958) · [TEST-00959](nachweismatrix.md#TEST-00959) · [TEST-00960](nachweismatrix.md#TEST-00960) · [TEST-00961](nachweismatrix.md#TEST-00961) · [TEST-00962](nachweismatrix.md#TEST-00962) · [TEST-00963](nachweismatrix.md#TEST-00963) · [TEST-00964](nachweismatrix.md#TEST-00964) · [TEST-00965](nachweismatrix.md#TEST-00965) · [TEST-00966](nachweismatrix.md#TEST-00966) · [TEST-00967](nachweismatrix.md#TEST-00967) · [TEST-00968](nachweismatrix.md#TEST-00968) · [TEST-00969](nachweismatrix.md#TEST-00969) · [TEST-00970](nachweismatrix.md#TEST-00970) · [TEST-00971](nachweismatrix.md#TEST-00971) · [TEST-00972](nachweismatrix.md#TEST-00972) · [TEST-00973](nachweismatrix.md#TEST-00973) · [TEST-00974](nachweismatrix.md#TEST-00974) · [TEST-00975](nachweismatrix.md#TEST-00975) · [TEST-00976](nachweismatrix.md#TEST-00976)
- thematisch · [TEST-00977](nachweismatrix.md#TEST-00977) · [TEST-00978](nachweismatrix.md#TEST-00978) · [TEST-00979](nachweismatrix.md#TEST-00979) · [TEST-00980](nachweismatrix.md#TEST-00980) · [TEST-00981](nachweismatrix.md#TEST-00981) · [TEST-00982](nachweismatrix.md#TEST-00982) · [TEST-00983](nachweismatrix.md#TEST-00983) · [TEST-00984](nachweismatrix.md#TEST-00984) · [TEST-00985](nachweismatrix.md#TEST-00985) · [TEST-00986](nachweismatrix.md#TEST-00986) · [TEST-00987](nachweismatrix.md#TEST-00987) · [TEST-00988](nachweismatrix.md#TEST-00988) · [TEST-00989](nachweismatrix.md#TEST-00989) · [TEST-00990](nachweismatrix.md#TEST-00990) · [TEST-01004](nachweismatrix.md#TEST-01004) · [TEST-01005](nachweismatrix.md#TEST-01005) · [TEST-01006](nachweismatrix.md#TEST-01006) · [TEST-01007](nachweismatrix.md#TEST-01007) · [TEST-01012](nachweismatrix.md#TEST-01012) · [TEST-01013](nachweismatrix.md#TEST-01013)

<a id="REQ-PLN-0028"></a>

## REQ-PLN-0028 · Fortlaufende Prüfung und Rücknahme

[REQ-PLN-0028](gesamt.md#REQ-PLN-0028) · [`Installation.async_check_due`](../../../custom_components/thermotwin/installation.py#L76) · [`Installation._commit`](../../../custom_components/thermotwin/installation.py#L420) · [`consider`](../../../custom_components/thermotwin/installation_policy.py#L159) · [`rollback`](../../../custom_components/thermotwin/installation_policy.py#L241) · [`replace_models`](../../../custom_components/thermotwin/installation_policy.py#L60) · [`decide`](../../../custom_components/thermotwin/installation_learning.py#L51) · [`initial`](../../../custom_components/thermotwin/installation_learning.py#L14) · [`previous_check`](../../../custom_components/thermotwin/installation_learning.py#L43) · [`LiveObserver._room_forecast_hour`](../../../custom_components/thermotwin/observe_live.py#L560)

- direkt · [TEST-00743](nachweismatrix.md#TEST-00743) · [TEST-00744](nachweismatrix.md#TEST-00744) · [TEST-00745](nachweismatrix.md#TEST-00745) · [TEST-00766](nachweismatrix.md#TEST-00766) · [TEST-00767](nachweismatrix.md#TEST-00767) · [TEST-00768](nachweismatrix.md#TEST-00768) · [TEST-00769](nachweismatrix.md#TEST-00769) · [TEST-00770](nachweismatrix.md#TEST-00770) · [TEST-00771](nachweismatrix.md#TEST-00771) · [TEST-00772](nachweismatrix.md#TEST-00772) · [TEST-00773](nachweismatrix.md#TEST-00773) · [TEST-00790](nachweismatrix.md#TEST-00790) · [TEST-00793](nachweismatrix.md#TEST-00793) · [TEST-00794](nachweismatrix.md#TEST-00794)

<a id="REQ-PLN-0029"></a>

## REQ-PLN-0029 · Zeitgenaue Komfortprüfung

[REQ-PLN-0029](gesamt.md#REQ-PLN-0029) · [`WeeklyPeriods.intervals`](../../../custom_components/thermotwin/comfort.py#L199) · [`apply`](../../../custom_components/thermotwin/comfort.py#L228) · [`initial`](../../../custom_components/thermotwin/comfort.py#L130) · [`Timeline.report`](../../../custom_components/thermotwin/room_timeline.py#L121) · [`Timeline.checks`](../../../custom_components/thermotwin/room_timeline.py#L116) · [`point_baseline`](../../../custom_components/thermotwin/room_timeline.py#L22) · [`_select`](../../../custom_components/thermotwin/room_heat_plan.py#L69) · [`heat_plan`](../../../custom_components/thermotwin/room_heat_plan.py#L133) · [`_allocate`](../../../custom_components/thermotwin/room_joint_plan.py#L136) · [`_summary`](../../../custom_components/thermotwin/room_joint_plan.py#L209) · [`recovery_target`](../../../custom_components/thermotwin/room_recovery.py#L44) · [`_acceptable`](../../../custom_components/thermotwin/room_stability.py#L325) · [`ThermoTwinRoomForecastCard.renderTimeline`](../../../custom_components/thermotwin/frontend/room-forecast-card.js#L2633)

- direkt · [TEST-00728](nachweismatrix.md#TEST-00728) · [TEST-00774](nachweismatrix.md#TEST-00774) · [TEST-00775](nachweismatrix.md#TEST-00775) · [TEST-00776](nachweismatrix.md#TEST-00776) · [TEST-00777](nachweismatrix.md#TEST-00777) · [TEST-00778](nachweismatrix.md#TEST-00778) · [TEST-00779](nachweismatrix.md#TEST-00779) · [TEST-00780](nachweismatrix.md#TEST-00780) · [TEST-00781](nachweismatrix.md#TEST-00781) · [TEST-00782](nachweismatrix.md#TEST-00782) · [TEST-00792](nachweismatrix.md#TEST-00792)

<a id="REQ-PLN-0030"></a>

## REQ-PLN-0030 · Virtuelle Pilotprobe

[REQ-PLN-0030](gesamt.md#REQ-PLN-0030) · [`preview`](../../../custom_components/thermotwin/room_pilot.py#L283) · [`_topology`](../../../custom_components/thermotwin/room_pilot.py#L72) · [`_window`](../../../custom_components/thermotwin/room_pilot.py#L158) · [`_simulate`](../../../custom_components/thermotwin/room_pilot.py#L273) · [`_sequence`](../../../custom_components/thermotwin/room_pilot.py#L218) · [`Installation.pilot_evidence`](../../../custom_components/thermotwin/installation.py#L444) · [`Installation.async_request`](../../../custom_components/thermotwin/installation.py#L460) · [`LiveObserver.async_room_forecast`](../../../custom_components/thermotwin/observe_live.py#L599) · [`InstallationDialog.rehearsal`](../../../custom_components/thermotwin/frontend/installation-dialog.js#L917)

- direkt · [TEST-00773](nachweismatrix.md#TEST-00773) · [TEST-00782](nachweismatrix.md#TEST-00782) · [TEST-00783](nachweismatrix.md#TEST-00783) · [TEST-00784](nachweismatrix.md#TEST-00784) · [TEST-00785](nachweismatrix.md#TEST-00785) · [TEST-00786](nachweismatrix.md#TEST-00786) · [TEST-00787](nachweismatrix.md#TEST-00787) · [TEST-00788](nachweismatrix.md#TEST-00788) · [TEST-00791](nachweismatrix.md#TEST-00791) · [TEST-00793](nachweismatrix.md#TEST-00793) · [TEST-00794](nachweismatrix.md#TEST-00794)

<a id="REQ-DAT-0004"></a>

## REQ-DAT-0004 · Frist je Messbindung

[REQ-DAT-0004](gesamt.md#REQ-DAT-0004) · [`LiveObserver.async_bind`](../../../custom_components/thermotwin/observe_live.py#L263) · [`_freshness`](../../../custom_components/thermotwin/observe_quality.py#L744) · [`_pipe_relevance`](../../../custom_components/thermotwin/observe_quality.py#L914) · [`ThermoTwinPanel.updateObservation`](../../../custom_components/thermotwin/frontend/heating-panel.js#L1713) · [`ThermoTwinPanel.saveObservationBinding`](../../../custom_components/thermotwin/frontend/heating-panel.js#L1820)

- direkt · [TEST-00627](nachweismatrix.md#TEST-00627) · [TEST-00628](nachweismatrix.md#TEST-00628) · [TEST-00629](nachweismatrix.md#TEST-00629) · [TEST-00630](nachweismatrix.md#TEST-00630) · [TEST-00638](nachweismatrix.md#TEST-00638)

<a id="REQ-DAT-0005"></a>

## REQ-DAT-0005 · Verspätete Recorder-Abfrage

[REQ-DAT-0005](gesamt.md#REQ-DAT-0005) · [`RecorderHistory.async_read`](../../../custom_components/thermotwin/recorder_history.py#L252) · [`_prepend_cached_events`](../../../custom_components/thermotwin/recorder_history.py#L533) · [`LiveObserver.async_room_forecast`](../../../custom_components/thermotwin/observe_live.py#L599) · [`ThermoTwinRoomForecastCard.render`](../../../custom_components/thermotwin/frontend/room-forecast-card.js#L1212)

- direkt · [TEST-00630](nachweismatrix.md#TEST-00630) · [TEST-00631](nachweismatrix.md#TEST-00631) · [TEST-00632](nachweismatrix.md#TEST-00632) · [TEST-00634](nachweismatrix.md#TEST-00634) · [TEST-00635](nachweismatrix.md#TEST-00635) · [TEST-00636](nachweismatrix.md#TEST-00636) · [TEST-00870](nachweismatrix.md#TEST-00870)

<a id="REQ-PLN-0031"></a>

## REQ-PLN-0031 · Schnellstart ohne Geometrieangaben

[REQ-PLN-0031](gesamt.md#REQ-PLN-0031) · [`Installation._begin`](../../../custom_components/thermotwin/installation.py#L321) · [`Installation.async_request`](../../../custom_components/thermotwin/installation.py#L460) · [`proposal`](../../../custom_components/thermotwin/installation_profile.py#L37) · [`prepare_sources`](../../../custom_components/thermotwin/installation_profile.py#L161) · [`InstallationDialog.draftFields`](../../../custom_components/thermotwin/frontend/installation-dialog.js#L365) · [`InstallationDialog.selection`](../../../custom_components/thermotwin/frontend/installation-dialog.js#L308)

- direkt · [TEST-00807](nachweismatrix.md#TEST-00807) · [TEST-00809](nachweismatrix.md#TEST-00809) · [TEST-00838](nachweismatrix.md#TEST-00838)

<a id="REQ-PLN-0032"></a>

## REQ-PLN-0032 · Begrenzte fortlaufende Auswertung

[REQ-PLN-0032](gesamt.md#REQ-PLN-0032) · [`StarterLearning.schedule`](../../../custom_components/thermotwin/starter_learning.py#L99) · [`StarterLearning._run`](../../../custom_components/thermotwin/starter_learning.py#L114) · [`StarterLearning.snapshot`](../../../custom_components/thermotwin/starter_learning.py#L156) · [`InstallationHistory.async_block`](../../../custom_components/thermotwin/installation_history.py#L204) · [`_project`](../../../custom_components/thermotwin/installation_history.py#L382) · [`LiveObserver._room_forecast_hour`](../../../custom_components/thermotwin/observe_live.py#L560)

- direkt · [TEST-00804](nachweismatrix.md#TEST-00804) · [TEST-00809](nachweismatrix.md#TEST-00809)

<a id="REQ-PLN-0033"></a>

## REQ-PLN-0033 · Herkunft der vorläufigen Heizwirkung

[REQ-PLN-0033](gesamt.md#REQ-PLN-0033) · [`initial`](../../../custom_components/thermotwin/starter_model.py#L152) · [`fit`](../../../custom_components/thermotwin/starter_model.py#L157) · [`_episode`](../../../custom_components/thermotwin/starter_model.py#L82) · [`_model`](../../../custom_components/thermotwin/starter_model.py#L114) · [`_observation`](../../../custom_components/thermotwin/starter_model.py#L35) · [`InstallationDialog.starter`](../../../custom_components/thermotwin/frontend/installation-dialog.js#L457)

- direkt · [TEST-00799](nachweismatrix.md#TEST-00799) · [TEST-00800](nachweismatrix.md#TEST-00800) · [TEST-00801](nachweismatrix.md#TEST-00801) · [TEST-00802](nachweismatrix.md#TEST-00802) · [TEST-00803](nachweismatrix.md#TEST-00803) · [TEST-00804](nachweismatrix.md#TEST-00804) · [TEST-00805](nachweismatrix.md#TEST-00805) · [TEST-00809](nachweismatrix.md#TEST-00809) · [TEST-00838](nachweismatrix.md#TEST-00838)

<a id="REQ-PLN-0034"></a>

## REQ-PLN-0034 · Vorläufige Prognose und Wärmebedarf

[REQ-PLN-0034](gesamt.md#REQ-PLN-0034) · [`predict`](../../../custom_components/thermotwin/starter_model.py#L201) · [`current`](../../../custom_components/thermotwin/starter_learning.py#L21) · [`demand`](../../../custom_components/thermotwin/starter_learning.py#L42) · [`forecasts`](../../../custom_components/thermotwin/starter_learning.py#L178) · [`StarterLearning.view`](../../../custom_components/thermotwin/starter_learning.py#L161) · [`ThermoTwinRoomForecastCard.renderZone`](../../../custom_components/thermotwin/frontend/room-forecast-card.js#L1351)

- direkt · [TEST-00802](nachweismatrix.md#TEST-00802) · [TEST-00806](nachweismatrix.md#TEST-00806) · [TEST-00808](nachweismatrix.md#TEST-00808) · [TEST-00809](nachweismatrix.md#TEST-00809) · [TEST-00838](nachweismatrix.md#TEST-00838) · [TEST-00839](nachweismatrix.md#TEST-00839) · [TEST-00854](nachweismatrix.md#TEST-00854) · [TEST-00855](nachweismatrix.md#TEST-00855)

<a id="REQ-PLN-0035"></a>

## REQ-PLN-0035 · Gesonderte Betriebsart für betreute Einzelimpulse

[REQ-PLN-0035](gesamt.md#REQ-PLN-0035) · [`SimulationConfigFlow.async_step_reconfigure`](../../../custom_components/thermotwin/config_flow.py#L31) · [`SimulationConfigFlow.async_step_pilot`](../../../custom_components/thermotwin/config_flow.py#L61) · [`template`](../../../custom_components/thermotwin/pilot_site.py#L58) · [`commission`](../../../custom_components/thermotwin/pilot_site.py#L153) · [`_build`](../../../custom_components/thermotwin/pilot_site.py#L105) · [`read_file`](../../../custom_components/thermotwin/pilot_site.py#L48) · [`Commissioning.current`](../../../custom_components/thermotwin/pilot_site.py#L99) · [`setup`](../../../custom_components/thermotwin/pilot_live.py#L306) · [`InstallationDialog.template`](../../../custom_components/thermotwin/frontend/installation-dialog.js#L509)

- direkt · [TEST-00810](nachweismatrix.md#TEST-00810) · [TEST-00811](nachweismatrix.md#TEST-00811) · [TEST-00812](nachweismatrix.md#TEST-00812) · [TEST-00826](nachweismatrix.md#TEST-00826) · [TEST-00838](nachweismatrix.md#TEST-00838) · [TEST-00842](nachweismatrix.md#TEST-00842) · [TEST-00852](nachweismatrix.md#TEST-00852) · [TEST-00853](nachweismatrix.md#TEST-00853) · [TEST-00857](nachweismatrix.md#TEST-00857)
- extern · [CHECK-0024](nachweismatrix.md#CHECK-0024)

<a id="REQ-PLN-0036"></a>

## REQ-PLN-0036 · Einmalige Freigabe von Zone und Dauer

[REQ-PLN-0036](gesamt.md#REQ-PLN-0036) · [`handle_message`](../../../custom_components/thermotwin/panel.py#L151) · [`request`](../../../custom_components/thermotwin/pilot_live.py#L331) · [`Pilot.arm`](../../../custom_components/thermotwin/pilot_live.py#L175) · [`Pilot._minutes`](../../../custom_components/thermotwin/pilot_live.py#L140) · [`_model`](../../../custom_components/thermotwin/pilot_live.py#L64) · [`Pilot.qualified`](../../../custom_components/thermotwin/pilot_live.py#L157) · [`PilotAdapter.async_arm`](../../../custom_components/thermotwin/pilot_adapter.py#L338) · [`PilotAdapter.state_changed`](../../../custom_components/thermotwin/pilot_adapter.py#L353) · [`ThermoTwinPanel.pilotRequest`](../../../custom_components/thermotwin/frontend/heating-panel.js#L1636) · [`ThermoTwinPanel.pilotControls`](../../../custom_components/thermotwin/frontend/heating-panel.js#L1562)

- direkt · [TEST-00810](nachweismatrix.md#TEST-00810) · [TEST-00813](nachweismatrix.md#TEST-00813) · [TEST-00815](nachweismatrix.md#TEST-00815) · [TEST-00816](nachweismatrix.md#TEST-00816) · [TEST-00817](nachweismatrix.md#TEST-00817) · [TEST-00840](nachweismatrix.md#TEST-00840) · [TEST-00841](nachweismatrix.md#TEST-00841) · [TEST-00842](nachweismatrix.md#TEST-00842) · [TEST-00844](nachweismatrix.md#TEST-00844) · [TEST-00845](nachweismatrix.md#TEST-00845) · [TEST-00846](nachweismatrix.md#TEST-00846) · [TEST-00847](nachweismatrix.md#TEST-00847) · [TEST-00851](nachweismatrix.md#TEST-00851) · [TEST-00854](nachweismatrix.md#TEST-00854) · [TEST-00855](nachweismatrix.md#TEST-00855)
- extern · [CHECK-0024](nachweismatrix.md#CHECK-0024)

<a id="REQ-PLN-0037"></a>

## REQ-PLN-0037 · Überwachung und Anlauf der Pumpengruppe

[REQ-PLN-0037](gesamt.md#REQ-PLN-0037) · [`PilotAdapter._checks`](../../../custom_components/thermotwin/pilot_adapter.py#L315) · [`PilotAdapter.contact_closed`](../../../custom_components/thermotwin/pilot_adapter.py#L260) · [`PilotAdapter._pump_pause`](../../../custom_components/thermotwin/pilot_adapter.py#L272) · [`PilotAdapter._temperature`](../../../custom_components/thermotwin/pilot_adapter.py#L304) · [`PilotAdapter._state`](../../../custom_components/thermotwin/pilot_adapter.py#L236) · [`PilotAdapter._advance`](../../../custom_components/thermotwin/pilot_adapter.py#L537) · [`PilotAdapter._dispatch`](../../../custom_components/thermotwin/pilot_adapter.py#L481) · [`Pilot._eligible`](../../../custom_components/thermotwin/pilot_live.py#L127) · [`Pilot.qualified`](../../../custom_components/thermotwin/pilot_live.py#L157) · [`Pilot._state`](../../../custom_components/thermotwin/pilot_live.py#L249)

- direkt · [TEST-00810](nachweismatrix.md#TEST-00810) · [TEST-00813](nachweismatrix.md#TEST-00813) · [TEST-00814](nachweismatrix.md#TEST-00814) · [TEST-00816](nachweismatrix.md#TEST-00816) · [TEST-00819](nachweismatrix.md#TEST-00819) · [TEST-00820](nachweismatrix.md#TEST-00820) · [TEST-00822](nachweismatrix.md#TEST-00822) · [TEST-00826](nachweismatrix.md#TEST-00826) · [TEST-00827](nachweismatrix.md#TEST-00827) · [TEST-00828](nachweismatrix.md#TEST-00828) · [TEST-00833](nachweismatrix.md#TEST-00833) · [TEST-00834](nachweismatrix.md#TEST-00834) · [TEST-00835](nachweismatrix.md#TEST-00835) · [TEST-00836](nachweismatrix.md#TEST-00836) · [TEST-00837](nachweismatrix.md#TEST-00837) · [TEST-00843](nachweismatrix.md#TEST-00843) · [TEST-00844](nachweismatrix.md#TEST-00844) · [TEST-00845](nachweismatrix.md#TEST-00845) · [TEST-00846](nachweismatrix.md#TEST-00846) · [TEST-00847](nachweismatrix.md#TEST-00847) · [TEST-00848](nachweismatrix.md#TEST-00848) · [TEST-00849](nachweismatrix.md#TEST-00849) · [TEST-00850](nachweismatrix.md#TEST-00850) · [TEST-00854](nachweismatrix.md#TEST-00854) · [TEST-00857](nachweismatrix.md#TEST-00857)
- extern · [CHECK-0024](nachweismatrix.md#CHECK-0024)

<a id="REQ-PLN-0038"></a>

## REQ-PLN-0038 · Abbruch und gesicherte Abschaltfolge

[REQ-PLN-0038](gesamt.md#REQ-PLN-0038) · [`PilotAdapter.async_stop`](../../../custom_components/thermotwin/pilot_adapter.py#L648) · [`PilotAdapter._stopping`](../../../custom_components/thermotwin/pilot_adapter.py#L589) · [`PilotAdapter.service_called`](../../../custom_components/thermotwin/pilot_adapter.py#L433) · [`PilotAdapter._stop_output`](../../../custom_components/thermotwin/pilot_adapter.py#L581) · [`Pilot.stop`](../../../custom_components/thermotwin/pilot_live.py#L269) · [`ThermoTwinPanel.pilotStop`](../../../custom_components/thermotwin/frontend/heating-panel.js#L1557) · [`ThermoTwinPanel.updatePilot`](../../../custom_components/thermotwin/frontend/heating-panel.js#L1576)

- direkt · [TEST-00810](nachweismatrix.md#TEST-00810) · [TEST-00813](nachweismatrix.md#TEST-00813) · [TEST-00818](nachweismatrix.md#TEST-00818) · [TEST-00819](nachweismatrix.md#TEST-00819) · [TEST-00820](nachweismatrix.md#TEST-00820) · [TEST-00821](nachweismatrix.md#TEST-00821) · [TEST-00824](nachweismatrix.md#TEST-00824) · [TEST-00825](nachweismatrix.md#TEST-00825) · [TEST-00827](nachweismatrix.md#TEST-00827) · [TEST-00828](nachweismatrix.md#TEST-00828) · [TEST-00829](nachweismatrix.md#TEST-00829) · [TEST-00830](nachweismatrix.md#TEST-00830) · [TEST-00831](nachweismatrix.md#TEST-00831) · [TEST-00837](nachweismatrix.md#TEST-00837) · [TEST-00840](nachweismatrix.md#TEST-00840) · [TEST-00841](nachweismatrix.md#TEST-00841) · [TEST-00843](nachweismatrix.md#TEST-00843) · [TEST-00848](nachweismatrix.md#TEST-00848) · [TEST-00854](nachweismatrix.md#TEST-00854) · [TEST-00856](nachweismatrix.md#TEST-00856) · [TEST-00857](nachweismatrix.md#TEST-00857)
- extern · [CHECK-0024](nachweismatrix.md#CHECK-0024)

<a id="REQ-PLN-0039"></a>

## REQ-PLN-0039 · Wiederanlauf nach unvollständigem Impuls

[REQ-PLN-0039](gesamt.md#REQ-PLN-0039) · [`PilotAdapter.async_recover`](../../../custom_components/thermotwin/pilot_adapter.py#L655) · [`_marker`](../../../custom_components/thermotwin/pilot_live.py#L24) · [`_unfinished`](../../../custom_components/thermotwin/pilot_live.py#L40) · [`setup`](../../../custom_components/thermotwin/pilot_live.py#L306) · [`Pilot.tick`](../../../custom_components/thermotwin/pilot_live.py#L222) · [`Pilot.retire`](../../../custom_components/thermotwin/pilot_live.py#L275) · [`Pilot._clear`](../../../custom_components/thermotwin/pilot_live.py#L214)

- direkt · [TEST-00810](nachweismatrix.md#TEST-00810) · [TEST-00822](nachweismatrix.md#TEST-00822) · [TEST-00823](nachweismatrix.md#TEST-00823) · [TEST-00829](nachweismatrix.md#TEST-00829) · [TEST-00832](nachweismatrix.md#TEST-00832) · [TEST-00853](nachweismatrix.md#TEST-00853) · [TEST-00856](nachweismatrix.md#TEST-00856)
- extern · [CHECK-0024](nachweismatrix.md#CHECK-0024)

<a id="REQ-PLN-0040"></a>

## REQ-PLN-0040 · Bestehenden Schnellstart zum Vollmodell ergänzen

[REQ-PLN-0040](gesamt.md#REQ-PLN-0040) · [`Installation._begin`](../../../custom_components/thermotwin/installation.py#L321) · [`Installation._verify_upgrade`](../../../custom_components/thermotwin/installation.py#L360) · [`Installation._publish`](../../../custom_components/thermotwin/installation.py#L373) · [`InstallationDialog.createDraft`](../../../custom_components/thermotwin/frontend/installation-dialog.js#L183) · [`InstallationDialog.selection`](../../../custom_components/thermotwin/frontend/installation-dialog.js#L308) · [`InstallationDialog.review`](../../../custom_components/thermotwin/frontend/installation-dialog.js#L629)

- direkt · [TEST-00858](nachweismatrix.md#TEST-00858) · [TEST-00859](nachweismatrix.md#TEST-00859)

<a id="REQ-DAT-0006"></a>

## REQ-DAT-0006 · Fehlenden Istabgleich nachholen

[REQ-DAT-0006](gesamt.md#REQ-DAT-0006) · [`LiveObserver._reconcile_room_forecasts`](../../../custom_components/thermotwin/observe_live.py#L331) · [`RecorderHistory.async_read_settlement`](../../../custom_components/thermotwin/recorder_history.py#L347) · [`settle_room_forecasts`](../../../custom_components/thermotwin/room_forecast.py#L374) · [`ObserveStore.room_forecast_rows`](../../../custom_components/thermotwin/observe_store.py#L442) · [`ObserveStore.save_room_forecast_tick`](../../../custom_components/thermotwin/observe_store.py#L471)

- direkt · [TEST-00358](nachweismatrix.md#TEST-00358) · [TEST-00863](nachweismatrix.md#TEST-00863) · [TEST-00864](nachweismatrix.md#TEST-00864) · [TEST-00865](nachweismatrix.md#TEST-00865) · [TEST-00871](nachweismatrix.md#TEST-00871) · [TEST-00872](nachweismatrix.md#TEST-00872) · [TEST-00873](nachweismatrix.md#TEST-00873)

<a id="REQ-PLN-0041"></a>

## REQ-PLN-0041 · Passiver Raumtemperaturverlauf

[REQ-PLN-0041](gesamt.md#REQ-PLN-0041) · [`report`](../../../custom_components/thermotwin/room_forecast.py#L1333) · [`timeline`](../../../custom_components/thermotwin/room_outlook.py#L58) · [`ThermoTwinRoomForecastCard.renderTemperatureCurve`](../../../custom_components/thermotwin/frontend/room-forecast-card.js#L1605) · [`ThermoTwinRoomForecastCard.renderCurveSelection`](../../../custom_components/thermotwin/frontend/room-forecast-card.js#L1850) · [`heat_phase`](../../../custom_components/thermotwin/room_phases.py#L10) · [`step`](../../../custom_components/thermotwin/room_balance.py#L35) · [`project`](../../../custom_components/thermotwin/room_balance.py#L111) · [`validate_v2`](../../../custom_components/thermotwin/room_profile.py#L228) · [`supply_history`](../../../custom_components/thermotwin/room_balance.py#L78) · [`heat_inputs`](../../../custom_components/thermotwin/room_thermal.py#L25) · [`group_flows`](../../../custom_components/thermotwin/room_joint_plan.py#L21) · [`InstallationDialog.selection`](../../../custom_components/thermotwin/frontend/installation-dialog.js#L308) · [`validate`](../../../custom_components/thermotwin/room_transfer.py#L12) · [`step`](../../../custom_components/thermotwin/room_transfer.py#L40) · [`return_history`](../../../custom_components/thermotwin/room_transfer.py#L103) · [`collect`](../../../custom_components/thermotwin/room_habits.py#L257) · [`train`](../../../custom_components/thermotwin/room_habits.py#L488) · [`predict`](../../../custom_components/thermotwin/room_habits.py#L588) · [`Habits.schedule`](../../../custom_components/thermotwin/room_habits_live.py#L114) · [`ThermoTwinRoomForecastCard.renderAiringScenario`](../../../custom_components/thermotwin/frontend/room-forecast-card.js#L1493) · [`describe`](../../../custom_components/thermotwin/room_habits_context.py#L26) · [`fit`](../../../custom_components/thermotwin/room_habits_tree.py#L68) · [`blend`](../../../custom_components/thermotwin/room_habits_tree.py#L92) · [`recommend`](../../../custom_components/thermotwin/room_air_advice.py#L40) · [`sensors`](../../../custom_components/thermotwin/room_air_advice.py#L124) · [`ThermoTwinRoomForecastCard.renderZone`](../../../custom_components/thermotwin/frontend/room-forecast-card.js#L1351) · [`learn`](../../../custom_components/thermotwin/room_air_exchange.py#L177) · [`predict`](../../../custom_components/thermotwin/room_air_exchange.py#L238) · [`learn`](../../../custom_components/thermotwin/room_air_recovery.py#L26) · [`speed`](../../../custom_components/thermotwin/room_air_wind.py#L8) · [`identify`](../../../custom_components/thermotwin/room_air_balance.py#L28) · [`project`](../../../custom_components/thermotwin/room_air_balance.py#L18) · [`opening`](../../../custom_components/thermotwin/room_air_balance.py#L51)

- direkt · [TEST-00866](nachweismatrix.md#TEST-00866) · [TEST-00867](nachweismatrix.md#TEST-00867) · [TEST-00868](nachweismatrix.md#TEST-00868) · [TEST-00869](nachweismatrix.md#TEST-00869) · [TEST-00874](nachweismatrix.md#TEST-00874) · [TEST-00875](nachweismatrix.md#TEST-00875) · [TEST-00876](nachweismatrix.md#TEST-00876) · [TEST-00877](nachweismatrix.md#TEST-00877) · [TEST-00878](nachweismatrix.md#TEST-00878) · [TEST-00879](nachweismatrix.md#TEST-00879) · [TEST-00880](nachweismatrix.md#TEST-00880) · [TEST-00881](nachweismatrix.md#TEST-00881) · [TEST-00882](nachweismatrix.md#TEST-00882) · [TEST-00883](nachweismatrix.md#TEST-00883) · [TEST-00884](nachweismatrix.md#TEST-00884) · [TEST-00885](nachweismatrix.md#TEST-00885) · [TEST-00886](nachweismatrix.md#TEST-00886) · [TEST-00887](nachweismatrix.md#TEST-00887) · [TEST-00888](nachweismatrix.md#TEST-00888) · [TEST-00889](nachweismatrix.md#TEST-00889) · [TEST-00890](nachweismatrix.md#TEST-00890) · [TEST-00891](nachweismatrix.md#TEST-00891)
- thematisch · [TEST-00991](nachweismatrix.md#TEST-00991) · [TEST-00992](nachweismatrix.md#TEST-00992) · [TEST-00993](nachweismatrix.md#TEST-00993) · [TEST-00994](nachweismatrix.md#TEST-00994) · [TEST-00995](nachweismatrix.md#TEST-00995) · [TEST-00996](nachweismatrix.md#TEST-00996) · [TEST-00997](nachweismatrix.md#TEST-00997) · [TEST-00998](nachweismatrix.md#TEST-00998) · [TEST-00999](nachweismatrix.md#TEST-00999) · [TEST-01000](nachweismatrix.md#TEST-01000) · [TEST-01001](nachweismatrix.md#TEST-01001) · [TEST-01002](nachweismatrix.md#TEST-01002) · [TEST-01003](nachweismatrix.md#TEST-01003) · [TEST-01008](nachweismatrix.md#TEST-01008) · [TEST-01009](nachweismatrix.md#TEST-01009) · [TEST-01010](nachweismatrix.md#TEST-01010) · [TEST-01011](nachweismatrix.md#TEST-01011) · [TEST-01014](nachweismatrix.md#TEST-01014) · [TEST-01015](nachweismatrix.md#TEST-01015) · [TEST-01016](nachweismatrix.md#TEST-01016) · [TEST-01017](nachweismatrix.md#TEST-01017) · [TEST-01018](nachweismatrix.md#TEST-01018) · [TEST-01019](nachweismatrix.md#TEST-01019) · [TEST-01020](nachweismatrix.md#TEST-01020) · [TEST-01022](nachweismatrix.md#TEST-01022) · [TEST-01023](nachweismatrix.md#TEST-01023) · [TEST-01024](nachweismatrix.md#TEST-01024)

<a id="REQ-PLN-0042"></a>

## REQ-PLN-0042 · Adaptiver passiver Heizfahrplan

[REQ-PLN-0042](gesamt.md#REQ-PLN-0042) · [`calculate`](../../../custom_components/thermotwin/room_adaptive.py#L514) · [`prepare`](../../../custom_components/thermotwin/room_adaptive.py#L359) · [`solve`](../../../custom_components/thermotwin/room_mpc.py#L585) · [`replay`](../../../custom_components/thermotwin/room_mpc_physics.py#L77) · [`Reference.score`](../../../custom_components/thermotwin/room_mpc_score.py#L198) · [`LiveObserver._calculate_shadow_diagnostics`](../../../custom_components/thermotwin/observe_live.py#L454) · [`ThermoTwinRoomForecastCard.renderScheduleCurve`](../../../custom_components/thermotwin/frontend/room-forecast-card.js#L2062) · [`staged`](../../../custom_components/thermotwin/room_adaptive.py#L477) · [`LiveObserver._shadow_tick`](../../../custom_components/thermotwin/observe_live.py#L394) · [`_Search._compact`](../../../custom_components/thermotwin/room_mpc.py#L293) · [`_night_windows`](../../../custom_components/thermotwin/room_adaptive.py#L81) · [`Reference._residual_caps`](../../../custom_components/thermotwin/room_mpc_score.py#L183) · [`ObserveStore.save_night_caps`](../../../custom_components/thermotwin/observe_store.py#L341) · [`_preheat`](../../../custom_components/thermotwin/room_adaptive.py#L156) · [`_Search._preheat_seed`](../../../custom_components/thermotwin/room_mpc.py#L393) · [`_Search._fit_before_limit`](../../../custom_components/thermotwin/room_mpc.py#L322) · [`reserve`](../../../custom_components/thermotwin/room_mpc_air.py#L99) · [`Stores.step`](../../../custom_components/thermotwin/room_mpc_air.py#L35) · [`stored_at`](../../../custom_components/thermotwin/room_mpc_score.py#L51) · [`_due`](../../../custom_components/thermotwin/room_adaptive.py#L439) · [`comfort_ceiling`](../../../custom_components/thermotwin/comfort.py#L40) · [`_band`](../../../custom_components/thermotwin/comfort.py#L52) · [`validate_preview`](../../../custom_components/thermotwin/room_adaptive.py#L21) · [`demand`](../../../custom_components/thermotwin/starter_learning.py#L42)

- direkt · [TEST-00530](nachweismatrix.md#TEST-00530) · [TEST-00580](nachweismatrix.md#TEST-00580) · [TEST-00581](nachweismatrix.md#TEST-00581) · [TEST-00637](nachweismatrix.md#TEST-00637) · [TEST-00725](nachweismatrix.md#TEST-00725) · [TEST-00732](nachweismatrix.md#TEST-00732) · [TEST-00855](nachweismatrix.md#TEST-00855) · [TEST-00892](nachweismatrix.md#TEST-00892) · [TEST-00893](nachweismatrix.md#TEST-00893) · [TEST-00894](nachweismatrix.md#TEST-00894) · [TEST-00895](nachweismatrix.md#TEST-00895) · [TEST-00896](nachweismatrix.md#TEST-00896) · [TEST-00897](nachweismatrix.md#TEST-00897) · [TEST-00898](nachweismatrix.md#TEST-00898) · [TEST-00899](nachweismatrix.md#TEST-00899) · [TEST-00900](nachweismatrix.md#TEST-00900) · [TEST-00901](nachweismatrix.md#TEST-00901) · [TEST-00902](nachweismatrix.md#TEST-00902) · [TEST-00903](nachweismatrix.md#TEST-00903) · [TEST-00904](nachweismatrix.md#TEST-00904) · [TEST-00905](nachweismatrix.md#TEST-00905) · [TEST-00906](nachweismatrix.md#TEST-00906) · [TEST-00907](nachweismatrix.md#TEST-00907) · [TEST-00908](nachweismatrix.md#TEST-00908) · [TEST-00909](nachweismatrix.md#TEST-00909) · [TEST-00910](nachweismatrix.md#TEST-00910) · [TEST-00911](nachweismatrix.md#TEST-00911) · [TEST-00912](nachweismatrix.md#TEST-00912) · [TEST-00913](nachweismatrix.md#TEST-00913) · [TEST-00914](nachweismatrix.md#TEST-00914) · [TEST-00915](nachweismatrix.md#TEST-00915) · [TEST-00916](nachweismatrix.md#TEST-00916) · [TEST-00917](nachweismatrix.md#TEST-00917) · [TEST-00918](nachweismatrix.md#TEST-00918) · [TEST-00919](nachweismatrix.md#TEST-00919) · [TEST-00920](nachweismatrix.md#TEST-00920) · [TEST-00921](nachweismatrix.md#TEST-00921) · [TEST-00922](nachweismatrix.md#TEST-00922) · [TEST-00923](nachweismatrix.md#TEST-00923) · [TEST-00924](nachweismatrix.md#TEST-00924) · [TEST-00925](nachweismatrix.md#TEST-00925) · [TEST-00926](nachweismatrix.md#TEST-00926) · [TEST-00927](nachweismatrix.md#TEST-00927) · [TEST-00928](nachweismatrix.md#TEST-00928) · [TEST-00929](nachweismatrix.md#TEST-00929) · [TEST-00930](nachweismatrix.md#TEST-00930) · [TEST-00931](nachweismatrix.md#TEST-00931) · [TEST-00932](nachweismatrix.md#TEST-00932) · [TEST-00933](nachweismatrix.md#TEST-00933) · [TEST-00934](nachweismatrix.md#TEST-00934) · [TEST-00935](nachweismatrix.md#TEST-00935) · [TEST-00936](nachweismatrix.md#TEST-00936)

<a id="SCH-01"></a>

## SCH-01 · Wiederverwendbare Raumprogramme

[SCH-01](gesamt.md#SCH-01) · [`ThermoTwinPanel.programs`](../../../custom_components/thermotwin/frontend/heating-panel.js#L3194) · [`Program`](../../../custom_components/thermotwin/configuration.py#L67)

- direkt · [TEST-00013](nachweismatrix.md#TEST-00013) · [TEST-00020](nachweismatrix.md#TEST-00020) · [TEST-00063](nachweismatrix.md#TEST-00063) · [TEST-00065](nachweismatrix.md#TEST-00065) · [TEST-00429](nachweismatrix.md#TEST-00429)

<a id="SCH-02"></a>

## SCH-02 · Schema eines Programmpunkts

[SCH-02](gesamt.md#SCH-02) · [`ProgramPoint`](../../../custom_components/thermotwin/configuration.py#L53) · [`Configuration.validate`](../../../custom_components/thermotwin/configuration.py#L142) · [`Band`](../../../custom_components/thermotwin/targets.py#L25)

- direkt · [TEST-00059](nachweismatrix.md#TEST-00059)

<a id="SCH-03"></a>

## SCH-03 · Validierung der Programmpunkte

[SCH-03](gesamt.md#SCH-03) · [`ProgramPoint`](../../../custom_components/thermotwin/configuration.py#L53) · [`Configuration.validate`](../../../custom_components/thermotwin/configuration.py#L142) · [`Band`](../../../custom_components/thermotwin/targets.py#L25)

Keine eigene Prüfkante.

<a id="SCH-04"></a>

## SCH-04 · Zyklischer Wochenplan

[SCH-04](gesamt.md#SCH-04) · [`TargetResolver.base`](../../../custom_components/thermotwin/targets.py#L233) · [`TargetResolver.changes`](../../../custom_components/thermotwin/targets.py#L245)

- direkt · [TEST-00430](nachweismatrix.md#TEST-00430)

<a id="SCH-05"></a>

## SCH-05 · Vorheizen und Nominalfrist

[SCH-05](gesamt.md#SCH-05) · [`comfort_score`](../../../custom_components/thermotwin/planner_objective.py#L114)

- direkt · [TEST-00281](nachweismatrix.md#TEST-00281)

<a id="SCH-06"></a>

## SCH-06 · Sofortige Zielaktualisierung

[SCH-06](gesamt.md#SCH-06) · [`SimulationRuntime.async_configure`](../../../custom_components/thermotwin/runtime.py#L253)

- direkt · [TEST-00429](nachweismatrix.md#TEST-00429)

<a id="SCH-07"></a>

## SCH-07 · Wochenvorschau und atomare Speicherung

[SCH-07](gesamt.md#SCH-07) · [`ThermoTwinPanel.week`](../../../custom_components/thermotwin/frontend/heating-panel.js#L3073)

- direkt · [TEST-00001](nachweismatrix.md#TEST-00001) · [TEST-00019](nachweismatrix.md#TEST-00019) · [TEST-00020](nachweismatrix.md#TEST-00020) · [TEST-00021](nachweismatrix.md#TEST-00021) · [TEST-00056](nachweismatrix.md#TEST-00056) · [TEST-00067](nachweismatrix.md#TEST-00067)
- thematisch · [TEST-00018](nachweismatrix.md#TEST-00018)

<a id="TIM-01"></a>

## TIM-01 · Zeitzone und UTC-Zeitpunkte

[TIM-01](gesamt.md#TIM-01) · [`TargetResolver.base`](../../../custom_components/thermotwin/targets.py#L233) · [`TargetResolver.changes`](../../../custom_components/thermotwin/targets.py#L245)

- direkt · [TEST-00041](nachweismatrix.md#TEST-00041) · [TEST-00067](nachweismatrix.md#TEST-00067) · [TEST-00430](nachweismatrix.md#TEST-00430)

<a id="TIM-02"></a>

## TIM-02 · Zeitumstellung im Wochenplan

[TIM-02](gesamt.md#TIM-02) · [`TargetResolver.base`](../../../custom_components/thermotwin/targets.py#L233) · [`TargetResolver.changes`](../../../custom_components/thermotwin/targets.py#L245)

- direkt · [TEST-00049](nachweismatrix.md#TEST-00049) · [TEST-00056](nachweismatrix.md#TEST-00056) · [TEST-00208](nachweismatrix.md#TEST-00208) · [TEST-00348](nachweismatrix.md#TEST-00348) · [TEST-00430](nachweismatrix.md#TEST-00430)

<a id="OVR-01"></a>

## OVR-01 · Zeitlich begrenzte Raum-Ausnahmen

[OVR-01](gesamt.md#OVR-01) · [`Override`](../../../custom_components/thermotwin/configuration.py#L91) · [`OverrideTarget`](../../../custom_components/thermotwin/configuration.py#L74)

Keine eigene Prüfkante.

<a id="OVR-02"></a>

## OVR-02 · Vorrangfolge wirksamer Ziele

[OVR-02](gesamt.md#OVR-02) · [`TargetResolver.resolve`](../../../custom_components/thermotwin/targets.py#L290) · [`prepare_overrides`](../../../custom_components/thermotwin/targets.py#L150)

Keine eigene Prüfkante.

<a id="OVR-03"></a>

## OVR-03 · Konkurrierende Ausnahmen

[OVR-03](gesamt.md#OVR-03) · [`TargetResolver.resolve`](../../../custom_components/thermotwin/targets.py#L290) · [`prepare_overrides`](../../../custom_components/thermotwin/targets.py#L150)

- direkt · [TEST-00050](nachweismatrix.md#TEST-00050) · [TEST-00052](nachweismatrix.md#TEST-00052)

<a id="OVR-04"></a>

## OVR-04 · Persistente Ausnahmen

[OVR-04](gesamt.md#OVR-04) · [`TargetResolver.resolve`](../../../custom_components/thermotwin/targets.py#L290) · [`prepare_overrides`](../../../custom_components/thermotwin/targets.py#L150)

- direkt · [TEST-00050](nachweismatrix.md#TEST-00050) · [TEST-00066](nachweismatrix.md#TEST-00066) · [TEST-00144](nachweismatrix.md#TEST-00144) · [TEST-00258](nachweismatrix.md#TEST-00258)

<a id="OCC-01"></a>

## OCC-01 · Opt-in für Präsenzabsenkung

[OCC-01](gesamt.md#OCC-01) · Kein Symbol zugeordnet

Keine eigene Prüfkante.

<a id="OCC-02"></a>

## OCC-02 · Unerwartete Rückkehr

[OCC-02](gesamt.md#OCC-02) · Kein Symbol zugeordnet

Keine eigene Prüfkante.

<a id="AIR-01"></a>

## AIR-01 · Empfehlung und tatsächliche Öffnung

[AIR-01](gesamt.md#AIR-01) · [`AirAssist`](../../../custom_components/thermotwin/anticipation_air.py#L139) · [`PlanningAssistance.observe`](../../../custom_components/thermotwin/anticipation_runtime.py#L334) · [`PlanningAssistance.report`](../../../custom_components/thermotwin/anticipation_runtime.py#L437) · [`AirAssist.acknowledge`](../../../custom_components/thermotwin/anticipation_air.py#L236) · [`ventilation_budget`](../../../custom_components/thermotwin/anticipation_budget.py#L76)

- direkt · [TEST-00254](nachweismatrix.md#TEST-00254) · [TEST-00255](nachweismatrix.md#TEST-00255) · [TEST-00519](nachweismatrix.md#TEST-00519)

<a id="AIR-02"></a>

## AIR-02 · Kanalabhängige Luftqualitätshinweise

[AIR-02](gesamt.md#AIR-02) · [`AirAssist`](../../../custom_components/thermotwin/anticipation_air.py#L139)

- direkt · [TEST-00250](nachweismatrix.md#TEST-00250)

<a id="AIR-03"></a>

## AIR-03 · Vergleich des Feuchtegehalts

[AIR-03](gesamt.md#AIR-03) · [`absolute_humidity`](../../../custom_components/thermotwin/anticipation_air.py#L52)

- direkt · [TEST-00250](nachweismatrix.md#TEST-00250)

<a id="AIR-04"></a>

## AIR-04 · Referenz auf Kurzlüftungsregeln

[AIR-04](gesamt.md#AIR-04) · [`WindowState.set_contact`](../../../custom_components/thermotwin/fallback_windows.py#L64) · [`WindowState.advance`](../../../custom_components/thermotwin/fallback_windows.py#L89)

Keine eigene Prüfkante.

<a id="AIR-05"></a>

## AIR-05 · Referenz auf Langlüftungsregeln

[AIR-05](gesamt.md#AIR-05) · [`RoomFallback.evaluate`](../../../custom_components/thermotwin/fallback.py#L112)

Keine eigene Prüfkante.

<a id="AIR-06"></a>

## AIR-06 · Referenz auf die Lüftungserholung

[AIR-06](gesamt.md#AIR-06) · [`WindowState.set_contact`](../../../custom_components/thermotwin/fallback_windows.py#L64) · [`WindowState.advance`](../../../custom_components/thermotwin/fallback_windows.py#L89)

Keine eigene Prüfkante.

<a id="AIR-07"></a>

## AIR-07 · Voraussetzungen quantitativer Luftwechselmodelle

[AIR-07](gesamt.md#AIR-07) · [`AirNetwork`](../../../custom_components/thermotwin/thermal_air.py#L145) · [`RoomVolume`](../../../custom_components/thermotwin/thermal_air.py#L29) · [`ThermalModel._network`](../../../custom_components/thermotwin/thermal_model.py#L590) · [`ThermalModel._tracer_balance`](../../../custom_components/thermotwin/thermal_model.py#L778)

- direkt · [TEST-00511](nachweismatrix.md#TEST-00511)

<a id="AIR-08"></a>

## AIR-08 · Aussagegrenzen von Luftqualitätssensoren

[AIR-08](gesamt.md#AIR-08) · [`AirAssist`](../../../custom_components/thermotwin/anticipation_air.py#L139)

- direkt · [TEST-00250](nachweismatrix.md#TEST-00250)

<a id="AIR-09"></a>

## AIR-09 · Gültigkeit und Ruhezeiten von Hinweisen

[AIR-09](gesamt.md#AIR-09) · [`AirAssist`](../../../custom_components/thermotwin/anticipation_air.py#L139)

- direkt · [TEST-00251](nachweismatrix.md#TEST-00251)

<a id="COM-01"></a>

## COM-01 · Einheitliche Ableitung des Komfortbands

[COM-01](gesamt.md#COM-01) · [`ProgramPoint`](../../../custom_components/thermotwin/configuration.py#L53) · [`Configuration.validate`](../../../custom_components/thermotwin/configuration.py#L142) · [`Band`](../../../custom_components/thermotwin/targets.py#L25)

- direkt · [TEST-00067](nachweismatrix.md#TEST-00067)

<a id="COM-02"></a>

## COM-02 · Verbindliche Nominalfrist nach Komfortanstieg

[COM-02](gesamt.md#COM-02) · [`comfort_score`](../../../custom_components/thermotwin/planner_objective.py#L114)

- direkt · [TEST-00048](nachweismatrix.md#TEST-00048) · [TEST-00052](nachweismatrix.md#TEST-00052) · [TEST-00157](nachweismatrix.md#TEST-00157) · [TEST-00192](nachweismatrix.md#TEST-00192) · [TEST-00275](nachweismatrix.md#TEST-00275) · [TEST-00281](nachweismatrix.md#TEST-00281) · [TEST-00282](nachweismatrix.md#TEST-00282) · [TEST-00419](nachweismatrix.md#TEST-00419)

<a id="COM-03"></a>

## COM-03 · Obergrenze einschließlich Nachwärme

[COM-03](gesamt.md#COM-03) · [`upper_violations`](../../../custom_components/thermotwin/planner_objective.py#L21) · [`unresolved_afterheat`](../../../custom_components/thermotwin/planner_objective.py#L81)

- direkt · [TEST-00047](nachweismatrix.md#TEST-00047) · [TEST-00055](nachweismatrix.md#TEST-00055) · [TEST-00127](nachweismatrix.md#TEST-00127) · [TEST-00141](nachweismatrix.md#TEST-00141) · [TEST-00142](nachweismatrix.md#TEST-00142) · [TEST-00205](nachweismatrix.md#TEST-00205) · [TEST-00206](nachweismatrix.md#TEST-00206) · [TEST-00267](nachweismatrix.md#TEST-00267) · [TEST-00268](nachweismatrix.md#TEST-00268) · [TEST-00277](nachweismatrix.md#TEST-00277) · [TEST-00425](nachweismatrix.md#TEST-00425)

<a id="COM-04"></a>

## COM-04 · Aufgelöste Partyziele

[COM-04](gesamt.md#COM-04) · [`TargetResolver.resolve`](../../../custom_components/thermotwin/targets.py#L290) · [`prepare_overrides`](../../../custom_components/thermotwin/targets.py#L150)

- direkt · [TEST-00050](nachweismatrix.md#TEST-00050) · [TEST-00051](nachweismatrix.md#TEST-00051)

<a id="COM-05"></a>

## COM-05 · Vorausschauendes Auslaufen

[COM-05](gesamt.md#COM-05) · [`storage`](../../../custom_components/thermotwin/planner_objective.py#L188)

- direkt · [TEST-00192](nachweismatrix.md#TEST-00192)
- thematisch · [TEST-00053](nachweismatrix.md#TEST-00053)

<a id="COM-06"></a>

## COM-06 · Grenzsprung und Migration absoluter Bänder

[COM-06](gesamt.md#COM-06) · [`TargetResolver.resolve`](../../../custom_components/thermotwin/targets.py#L290) · [`prepare_overrides`](../../../custom_components/thermotwin/targets.py#L150)

Keine eigene Prüfkante.

<a id="REQ-COM-0100"></a>

## REQ-COM-0100 · Rechtsseitiger Programm- und Ausnahmewechsel

[REQ-COM-0100](gesamt.md#REQ-COM-0100) · [`TargetResolver.resolve`](../../../custom_components/thermotwin/targets.py#L290) · [`prepare_overrides`](../../../custom_components/thermotwin/targets.py#L150)

- direkt · [TEST-00050](nachweismatrix.md#TEST-00050) · [TEST-00058](nachweismatrix.md#TEST-00058) · [TEST-00195](nachweismatrix.md#TEST-00195) · [TEST-00430](nachweismatrix.md#TEST-00430)

<a id="REQ-COM-0101"></a>

## REQ-COM-0101 · Passiver Übergang bei widersprüchlichen Grenzen

[REQ-COM-0101](gesamt.md#REQ-COM-0101) · [`TargetResolver.resolve`](../../../custom_components/thermotwin/targets.py#L290) · [`prepare_overrides`](../../../custom_components/thermotwin/targets.py#L150)

- direkt · [TEST-00277](nachweismatrix.md#TEST-00277)
- thematisch · [TEST-00053](nachweismatrix.md#TEST-00053)

<a id="REQ-COM-0102"></a>

## REQ-COM-0102 · Atomare Migration absoluter Komfortgrenzen

[REQ-COM-0102](gesamt.md#REQ-COM-0102) · [`Configuration.from_dict`](../../../custom_components/thermotwin/configuration.py#L121) · [`_absolute_band`](../../../custom_components/thermotwin/configuration.py#L303)

- direkt · [TEST-00057](nachweismatrix.md#TEST-00057)

<a id="VNT-01"></a>

## VNT-01 · Raumweise Fensterepisode

[VNT-01](gesamt.md#VNT-01) · [`WindowState.set_contact`](../../../custom_components/thermotwin/fallback_windows.py#L64) · [`WindowState.advance`](../../../custom_components/thermotwin/fallback_windows.py#L89)

- direkt · [TEST-00132](nachweismatrix.md#TEST-00132) · [TEST-00133](nachweismatrix.md#TEST-00133) · [TEST-00420](nachweismatrix.md#TEST-00420) · [TEST-00421](nachweismatrix.md#TEST-00421) · [TEST-00422](nachweismatrix.md#TEST-00422)

<a id="VNT-02"></a>

## VNT-02 · Schattenverlauf bei Kurzlüftung

[VNT-02](gesamt.md#VNT-02) · [`RoomFallback.evaluate`](../../../custom_components/thermotwin/fallback.py#L112)

Keine eigene Prüfkante.

<a id="REQ-COM-0103"></a>

## REQ-COM-0103 · Heizanforderung ohne Kurzlüftungseinfluss

[REQ-COM-0103](gesamt.md#REQ-COM-0103) · [`RoomFallback.evaluate`](../../../custom_components/thermotwin/fallback.py#L112) · [`ventilation_inputs`](../../../custom_components/thermotwin/planner_ventilation.py#L11)

- direkt · [TEST-00138](nachweismatrix.md#TEST-00138) · [TEST-00278](nachweismatrix.md#TEST-00278) · [TEST-00279](nachweismatrix.md#TEST-00279) · [TEST-00280](nachweismatrix.md#TEST-00280) · [TEST-00424](nachweismatrix.md#TEST-00424) · [TEST-00425](nachweismatrix.md#TEST-00425)

<a id="REQ-COM-0104"></a>

## REQ-COM-0104 · Schattenverlauf im Raumgraphen

[REQ-COM-0104](gesamt.md#REQ-COM-0104) · [`ventilation_inputs`](../../../custom_components/thermotwin/planner_ventilation.py#L11) · [`Timeline._without_openings`](../../../custom_components/thermotwin/planner_timeline.py#L135)

- direkt · [TEST-00138](nachweismatrix.md#TEST-00138) · [TEST-00202](nachweismatrix.md#TEST-00202) · [TEST-00278](nachweismatrix.md#TEST-00278) · [TEST-00424](nachweismatrix.md#TEST-00424) · [TEST-00425](nachweismatrix.md#TEST-00425)

<a id="REQ-COM-0105"></a>

## REQ-COM-0105 · Kurzlüftungsbehandlung im lokalen Fallback

[REQ-COM-0105](gesamt.md#REQ-COM-0105) · [`RoomFallback.evaluate`](../../../custom_components/thermotwin/fallback.py#L112)

- direkt · [TEST-00139](nachweismatrix.md#TEST-00139) · [TEST-00140](nachweismatrix.md#TEST-00140) · [TEST-00141](nachweismatrix.md#TEST-00141)

<a id="VNT-03"></a>

## VNT-03 · Entprellter Übergang bei Schließung

[VNT-03](gesamt.md#VNT-03) · [`WindowState.set_contact`](../../../custom_components/thermotwin/fallback_windows.py#L64) · [`WindowState.advance`](../../../custom_components/thermotwin/fallback_windows.py#L89)

Keine eigene Prüfkante.

<a id="REQ-COM-0106"></a>

## REQ-COM-0106 · Schließentprellung an der letzten Flanke

[REQ-COM-0106](gesamt.md#REQ-COM-0106) · [`WindowState.set_contact`](../../../custom_components/thermotwin/fallback_windows.py#L64) · [`WindowState.advance`](../../../custom_components/thermotwin/fallback_windows.py#L89)

- direkt · [TEST-00132](nachweismatrix.md#TEST-00132) · [TEST-00134](nachweismatrix.md#TEST-00134) · [TEST-00135](nachweismatrix.md#TEST-00135) · [TEST-00255](nachweismatrix.md#TEST-00255) · [TEST-00420](nachweismatrix.md#TEST-00420) · [TEST-00421](nachweismatrix.md#TEST-00421) · [TEST-00422](nachweismatrix.md#TEST-00422) · [TEST-00423](nachweismatrix.md#TEST-00423)

<a id="REQ-COM-0107"></a>

## REQ-COM-0107 · Neustart und unsichere Fensterhistorie

[REQ-COM-0107](gesamt.md#REQ-COM-0107) · [`WindowState.restore`](../../../custom_components/thermotwin/fallback_windows.py#L137) · [`WindowState.has_unknown_contact`](../../../custom_components/thermotwin/fallback_windows.py#L49)

- direkt · [TEST-00014](nachweismatrix.md#TEST-00014) · [TEST-00015](nachweismatrix.md#TEST-00015) · [TEST-00132](nachweismatrix.md#TEST-00132) · [TEST-00136](nachweismatrix.md#TEST-00136) · [TEST-00137](nachweismatrix.md#TEST-00137) · [TEST-00146](nachweismatrix.md#TEST-00146) · [TEST-00420](nachweismatrix.md#TEST-00420) · [TEST-00421](nachweismatrix.md#TEST-00421) · [TEST-00422](nachweismatrix.md#TEST-00422) · [TEST-00427](nachweismatrix.md#TEST-00427)

<a id="REQ-COM-0108"></a>

## REQ-COM-0108 · Konfigurierbare Entprellzeiten

[REQ-COM-0108](gesamt.md#REQ-COM-0108) · [`WindowState.advance`](../../../custom_components/thermotwin/fallback_windows.py#L89) · [`_Contact.advance`](../../../custom_components/thermotwin/fallback_windows.py#L21)

- direkt · [TEST-00132](nachweismatrix.md#TEST-00132) · [TEST-00420](nachweismatrix.md#TEST-00420)

<a id="VNT-04"></a>

## VNT-04 · Relative Absenkung bei Langlüftung

[VNT-04](gesamt.md#VNT-04) · [`RoomFallback.evaluate`](../../../custom_components/thermotwin/fallback.py#L112)

- direkt · [TEST-00085](nachweismatrix.md#TEST-00085) · [TEST-00138](nachweismatrix.md#TEST-00138) · [TEST-00144](nachweismatrix.md#TEST-00144) · [TEST-00279](nachweismatrix.md#TEST-00279) · [TEST-00422](nachweismatrix.md#TEST-00422) · [TEST-00424](nachweismatrix.md#TEST-00424)

<a id="VNT-05"></a>

## VNT-05 · Begrenzte Erholung nach Lüftung

[VNT-05](gesamt.md#VNT-05) · [`RoomFallback.evaluate`](../../../custom_components/thermotwin/fallback.py#L112)

- direkt · [TEST-00144](nachweismatrix.md#TEST-00144) · [TEST-00193](nachweismatrix.md#TEST-00193)

<a id="VNT-06"></a>

## VNT-06 · Vollständige Lüftungsauswertung

[VNT-06](gesamt.md#VNT-06) · [`RegimeHistory`](../../../custom_components/thermotwin/fallback_reporting.py#L9)

- direkt · [TEST-00147](nachweismatrix.md#TEST-00147) · [TEST-00148](nachweismatrix.md#TEST-00148) · [TEST-00202](nachweismatrix.md#TEST-00202)

<a id="DAT-01"></a>

## DAT-01 · Normierte Messereignisse

[DAT-01](gesamt.md#DAT-01) · [`ObserveStore.append_events`](../../../custom_components/thermotwin/observe_store.py#L626) · [`ObserveStore.record_block`](../../../custom_components/thermotwin/observe_store.py#L803)

- CI · [CHECK-0004](nachweismatrix.md#CHECK-0004)

<a id="REQ-DAT-0100"></a>

## REQ-DAT-0100 · Normalisiertes Ereignisschema

[REQ-DAT-0100](gesamt.md#REQ-DAT-0100) · [`ObserveStore.append_events`](../../../custom_components/thermotwin/observe_store.py#L626) · [`ObserveStore.record_block`](../../../custom_components/thermotwin/observe_store.py#L803)

- direkt · [TEST-00092](nachweismatrix.md#TEST-00092) · [TEST-00334](nachweismatrix.md#TEST-00334) · [TEST-00336](nachweismatrix.md#TEST-00336) · [TEST-00339](nachweismatrix.md#TEST-00339) · [TEST-00341](nachweismatrix.md#TEST-00341) · [TEST-00344](nachweismatrix.md#TEST-00344)

<a id="REQ-DAT-0101"></a>

## REQ-DAT-0101 · Unveränderte Rohmessung

[REQ-DAT-0101](gesamt.md#REQ-DAT-0101) · [`ObserveStore.append_events`](../../../custom_components/thermotwin/observe_store.py#L626) · [`ObserveStore.record_block`](../../../custom_components/thermotwin/observe_store.py#L803)

- direkt · [TEST-00339](nachweismatrix.md#TEST-00339) · [TEST-00341](nachweismatrix.md#TEST-00341) · [TEST-00346](nachweismatrix.md#TEST-00346)

<a id="REQ-DAT-0102"></a>

## REQ-DAT-0102 · Einheiten und Messart je Messgröße

[REQ-DAT-0102](gesamt.md#REQ-DAT-0102) · [`ObserveStore.append_events`](../../../custom_components/thermotwin/observe_store.py#L626) · [`ObserveStore.record_block`](../../../custom_components/thermotwin/observe_store.py#L803)

- direkt · [TEST-00027](nachweismatrix.md#TEST-00027) · [TEST-00333](nachweismatrix.md#TEST-00333) · [TEST-00377](nachweismatrix.md#TEST-00377) · [TEST-00409](nachweismatrix.md#TEST-00409)

<a id="DAT-02"></a>

## DAT-02 · Unbekannte Werte und ruhende Kontakte

[DAT-02](gesamt.md#DAT-02) · [`build_quality_report`](../../../custom_components/thermotwin/observe_quality.py#L1198)

- direkt · [TEST-00028](nachweismatrix.md#TEST-00028) · [TEST-00031](nachweismatrix.md#TEST-00031) · [TEST-00032](nachweismatrix.md#TEST-00032) · [TEST-00036](nachweismatrix.md#TEST-00036) · [TEST-00044](nachweismatrix.md#TEST-00044) · [TEST-00070](nachweismatrix.md#TEST-00070) · [TEST-00136](nachweismatrix.md#TEST-00136) · [TEST-00209](nachweismatrix.md#TEST-00209) · [TEST-00318](nachweismatrix.md#TEST-00318) · [TEST-00319](nachweismatrix.md#TEST-00319) · [TEST-00335](nachweismatrix.md#TEST-00335) · [TEST-00346](nachweismatrix.md#TEST-00346) · [TEST-00383](nachweismatrix.md#TEST-00383) · [TEST-00384](nachweismatrix.md#TEST-00384) · [TEST-00385](nachweismatrix.md#TEST-00385) · [TEST-00387](nachweismatrix.md#TEST-00387) · [TEST-00390](nachweismatrix.md#TEST-00390) · [TEST-00393](nachweismatrix.md#TEST-00393) · [TEST-00408](nachweismatrix.md#TEST-00408)

<a id="DAT-03"></a>

## DAT-03 · Frischebewertung und Ausfallzeit

[DAT-03](gesamt.md#DAT-03) · [`build_quality_report`](../../../custom_components/thermotwin/observe_quality.py#L1198)

- direkt · [TEST-00001](nachweismatrix.md#TEST-00001) · [TEST-00322](nachweismatrix.md#TEST-00322) · [TEST-00330](nachweismatrix.md#TEST-00330) · [TEST-00336](nachweismatrix.md#TEST-00336) · [TEST-00338](nachweismatrix.md#TEST-00338) · [TEST-00352](nachweismatrix.md#TEST-00352) · [TEST-00355](nachweismatrix.md#TEST-00355) · [TEST-00392](nachweismatrix.md#TEST-00392) · [TEST-00627](nachweismatrix.md#TEST-00627)

<a id="DAT-04"></a>

## DAT-04 · Robuste Temperaturfusion

[DAT-04](gesamt.md#DAT-04) · [`fuse_temperatures`](../../../custom_components/thermotwin/observe_quality.py#L1002)

- direkt · [TEST-00323](nachweismatrix.md#TEST-00323)

<a id="HIS-01"></a>

## HIS-01 · Automatische Historieninventur

[HIS-01](gesamt.md#HIS-01) · [`ObserveStore.record_inventory`](../../../custom_components/thermotwin/observe_store.py#L792) · [`import_history`](../../../scripts/history_import.py#L157)

- direkt · [TEST-00351](nachweismatrix.md#TEST-00351)

<a id="HIS-02"></a>

## HIS-02 · Fortsetzbarer Historienadapter

[HIS-02](gesamt.md#HIS-02) · [`ObserveStore.record_inventory`](../../../custom_components/thermotwin/observe_store.py#L792) · [`import_history`](../../../scripts/history_import.py#L157)

- direkt · [TEST-00028](nachweismatrix.md#TEST-00028) · [TEST-00345](nachweismatrix.md#TEST-00345) · [TEST-00346](nachweismatrix.md#TEST-00346) · [TEST-00349](nachweismatrix.md#TEST-00349) · [TEST-00351](nachweismatrix.md#TEST-00351)
- thematisch · [TEST-00034](nachweismatrix.md#TEST-00034)

<a id="HIS-03"></a>

## HIS-03 · Datenabdeckung und Historienbefund

[HIS-03](gesamt.md#HIS-03) · [`build_quality_report`](../../../custom_components/thermotwin/observe_quality.py#L1198)

- direkt · [TEST-00321](nachweismatrix.md#TEST-00321) · [TEST-00325](nachweismatrix.md#TEST-00325) · [TEST-00338](nachweismatrix.md#TEST-00338)

<a id="HIS-04"></a>

## HIS-04 · Wiederholbarer ereignistreuer Import

[HIS-04](gesamt.md#HIS-04) · [`ObserveStore.append_events`](../../../custom_components/thermotwin/observe_store.py#L626) · [`ObserveStore.record_block`](../../../custom_components/thermotwin/observe_store.py#L803)

- direkt · [TEST-00028](nachweismatrix.md#TEST-00028) · [TEST-00035](nachweismatrix.md#TEST-00035) · [TEST-00037](nachweismatrix.md#TEST-00037) · [TEST-00040](nachweismatrix.md#TEST-00040) · [TEST-00041](nachweismatrix.md#TEST-00041) · [TEST-00043](nachweismatrix.md#TEST-00043) · [TEST-00324](nachweismatrix.md#TEST-00324) · [TEST-00339](nachweismatrix.md#TEST-00339) · [TEST-00340](nachweismatrix.md#TEST-00340) · [TEST-00341](nachweismatrix.md#TEST-00341) · [TEST-00345](nachweismatrix.md#TEST-00345)

<a id="HIS-05"></a>

## HIS-05 · Minutenintervalle und Schaltlaufzeiten

[HIS-05](gesamt.md#HIS-05) · [`ObserveStore.raw_event`](../../../custom_components/thermotwin/observe_store.py#L764)

- direkt · [TEST-00069](nachweismatrix.md#TEST-00069) · [TEST-00256](nachweismatrix.md#TEST-00256) · [TEST-00318](nachweismatrix.md#TEST-00318) · [TEST-00319](nachweismatrix.md#TEST-00319) · [TEST-00320](nachweismatrix.md#TEST-00320) · [TEST-00321](nachweismatrix.md#TEST-00321) · [TEST-00324](nachweismatrix.md#TEST-00324) · [TEST-00332](nachweismatrix.md#TEST-00332) · [TEST-00383](nachweismatrix.md#TEST-00383)

<a id="HIS-06"></a>

## HIS-06 · Vorzustand und Interpolationsgrenzen

[HIS-06](gesamt.md#HIS-06) · [`ObserveStore.report_inputs`](../../../custom_components/thermotwin/observe_store.py#L906)

- CI · [CHECK-0004](nachweismatrix.md#CHECK-0004)
- direkt · [TEST-00029](nachweismatrix.md#TEST-00029) · [TEST-00030](nachweismatrix.md#TEST-00030) · [TEST-00031](nachweismatrix.md#TEST-00031) · [TEST-00035](nachweismatrix.md#TEST-00035) · [TEST-00036](nachweismatrix.md#TEST-00036) · [TEST-00038](nachweismatrix.md#TEST-00038) · [TEST-00039](nachweismatrix.md#TEST-00039) · [TEST-00044](nachweismatrix.md#TEST-00044) · [TEST-00166](nachweismatrix.md#TEST-00166) · [TEST-00167](nachweismatrix.md#TEST-00167) · [TEST-00315](nachweismatrix.md#TEST-00315) · [TEST-00316](nachweismatrix.md#TEST-00316) · [TEST-00322](nachweismatrix.md#TEST-00322) · [TEST-00328](nachweismatrix.md#TEST-00328) · [TEST-00331](nachweismatrix.md#TEST-00331) · [TEST-00335](nachweismatrix.md#TEST-00335) · [TEST-00342](nachweismatrix.md#TEST-00342) · [TEST-00345](nachweismatrix.md#TEST-00345) · [TEST-00351](nachweismatrix.md#TEST-00351) · [TEST-00387](nachweismatrix.md#TEST-00387)
- thematisch · [TEST-00033](nachweismatrix.md#TEST-00033) · [TEST-00645](nachweismatrix.md#TEST-00645)

<a id="HIS-07"></a>

## HIS-07 · Zeitgerechte Wetterdaten für Rücktests

[HIS-07](gesamt.md#HIS-07) · [`ForecastArchive.as_of`](../../../custom_components/thermotwin/observe_forecast.py#L141)

- direkt · [TEST-00074](nachweismatrix.md#TEST-00074) · [TEST-00164](nachweismatrix.md#TEST-00164) · [TEST-00213](nachweismatrix.md#TEST-00213) · [TEST-00327](nachweismatrix.md#TEST-00327)

<a id="HIS-08"></a>

## HIS-08 · Datenlieferung und gebundene Voraussetzungen

[HIS-08](gesamt.md#HIS-08) · [`export_report`](../../../scripts/observe_report.py#L118)

- direkt · [TEST-00329](nachweismatrix.md#TEST-00329)

<a id="MOD-01"></a>

## MOD-01 · Raum-, Boden- und Speicherzustände

[MOD-01](gesamt.md#MOD-01) · [`ThermalState`](../../../custom_components/thermotwin/thermal_model.py#L191) · [`FloorThermal`](../../../custom_components/thermotwin/thermal_model.py#L87) · [`slab_balance`](../../../custom_components/thermotwin/room_thermal.py#L90) · [`storage_features`](../../../custom_components/thermotwin/room_thermal.py#L108) · [`thermal_features`](../../../custom_components/thermotwin/room_thermal.py#L120)

- direkt · [TEST-00172](nachweismatrix.md#TEST-00172)
- thematisch · [TEST-00516](nachweismatrix.md#TEST-00516)

<a id="MOD-02"></a>

## MOD-02 · Bauliche und luftgetragene Kopplung

[MOD-02](gesamt.md#MOD-02) · [`RoomLink`](../../../custom_components/thermotwin/thermal_air.py#L61) · [`resolve_network`](../../../custom_components/thermotwin/thermal_air.py#L155) · [`ThermalModel._network`](../../../custom_components/thermotwin/thermal_model.py#L590)

- direkt · [TEST-00505](nachweismatrix.md#TEST-00505)

<a id="MOD-03"></a>

## MOD-03 · Getrennte thermische Randbedingungen

[MOD-03](gesamt.md#MOD-03) · [`ThermalBoundary`](../../../custom_components/thermotwin/thermal_model.py#L101)

- direkt · [TEST-00173](nachweismatrix.md#TEST-00173)

<a id="MOD-04"></a>

## MOD-04 · Gemeinsamer Zustand gekoppelter Kreise

[MOD-04](gesamt.md#MOD-04) · [`ThermalState`](../../../custom_components/thermotwin/thermal_model.py#L191) · [`FloorThermal`](../../../custom_components/thermotwin/thermal_model.py#L87) · [`default_model`](../../../custom_components/thermotwin/thermal_model.py#L1011) · [`ThermalModel._water_load`](../../../custom_components/thermotwin/thermal_model.py#L811)

- direkt · [TEST-00506](nachweismatrix.md#TEST-00506)

<a id="MOD-05"></a>

## MOD-05 · Solare Wärmegewinne

[MOD-05](gesamt.md#MOD-05) · [`SolarGain`](../../../custom_components/thermotwin/thermal_model.py#L45)

- direkt · [TEST-00173](nachweismatrix.md#TEST-00173)

<a id="PHY-01"></a>

## PHY-01 · Passive Wärmebilanz

[PHY-01](gesamt.md#PHY-01) · [`ThermalModel.advance`](../../../custom_components/thermotwin/thermal_model.py#L841)

- direkt · [TEST-00170](nachweismatrix.md#TEST-00170) · [TEST-00173](nachweismatrix.md#TEST-00173)

<a id="PHY-02"></a>

## PHY-02 · Stabile ereignisgetriebene Integration

[PHY-02](gesamt.md#PHY-02) · [`LinearBalance`](../../../custom_components/thermotwin/thermal_solver.py#L41)

- direkt · [TEST-00170](nachweismatrix.md#TEST-00170) · [TEST-00171](nachweismatrix.md#TEST-00171) · [TEST-00642](nachweismatrix.md#TEST-00642)

<a id="PHY-03"></a>

## PHY-03 · Zustands- und Beobachtungsmodell

[PHY-03](gesamt.md#PHY-03) · [`ThermalModel.advance`](../../../custom_components/thermotwin/thermal_model.py#L841) · [`ThermalModel.observation`](../../../custom_components/thermotwin/thermal_model.py#L580)

- direkt · [TEST-00507](nachweismatrix.md#TEST-00507)

<a id="PHY-04"></a>

## PHY-04 · Unbekannter absoluter Energiemaßstab

[PHY-04](gesamt.md#PHY-04) · [`EnergyCalibration`](../../../custom_components/thermotwin/thermal_model.py#L276) · [`floor_input_proxy`](../../../custom_components/thermotwin/energy.py#L15)

- direkt · [TEST-00172](nachweismatrix.md#TEST-00172)

<a id="WAT-01"></a>

## WAT-01 · Mechanische Ventilöffnung

[WAT-01](gesamt.md#WAT-01) · [`Sequencer.step`](../../../custom_components/thermotwin/actuation.py#L1320) · [`HeatingCircuit`](../../../custom_components/thermotwin/thermal_water.py#L30)

- direkt · [TEST-00174](nachweismatrix.md#TEST-00174)

<a id="WAT-02"></a>

## WAT-02 · Wärmeübergang mit und ohne Durchflussmessung

[WAT-02](gesamt.md#WAT-02) · [`HeatingCircuit`](../../../custom_components/thermotwin/thermal_water.py#L30) · [`allocate_flows`](../../../custom_components/thermotwin/thermal_water.py#L109)

- direkt · [TEST-00171](nachweismatrix.md#TEST-00171) · [TEST-00174](nachweismatrix.md#TEST-00174) · [TEST-00292](nachweismatrix.md#TEST-00292)
- thematisch · [TEST-00176](nachweismatrix.md#TEST-00176)

<a id="WAT-03"></a>

## WAT-03 · Verteilung der Kreiswärme

[WAT-03](gesamt.md#WAT-03) · [`HeatingCircuit`](../../../custom_components/thermotwin/thermal_water.py#L30) · [`allocate_flows`](../../../custom_components/thermotwin/thermal_water.py#L109)

- direkt · [TEST-00171](nachweismatrix.md#TEST-00171) · [TEST-00174](nachweismatrix.md#TEST-00174)

<a id="WAT-04"></a>

## WAT-04 · Rücklauf bei Pumpenstillstand

[WAT-04](gesamt.md#WAT-04) · [`PipeSensor`](../../../custom_components/thermotwin/thermal_water.py#L13) · [`pipe_step`](../../../custom_components/thermotwin/thermal_water.py#L148) · [`NaturalCirculation`](../../../custom_components/thermotwin/thermal_water.py#L91) · [`ThermalModel._network`](../../../custom_components/thermotwin/thermal_model.py#L590)

- direkt · [TEST-00508](nachweismatrix.md#TEST-00508)

<a id="WAT-05"></a>

## WAT-05 · Beobachtungsmodell für Anlegefühler

[WAT-05](gesamt.md#WAT-05) · [`PipeSensor`](../../../custom_components/thermotwin/thermal_water.py#L13) · [`pipe_step`](../../../custom_components/thermotwin/thermal_water.py#L148)

- direkt · [TEST-00175](nachweismatrix.md#TEST-00175)

<a id="WAT-06"></a>

## WAT-06 · Manueller Sollwert und Vorlaufmessung

[WAT-06](gesamt.md#WAT-06) · [`ThermalDisturbances`](../../../custom_components/thermotwin/thermal_model.py#L121) · [`ThermalModel._network`](../../../custom_components/thermotwin/thermal_model.py#L590) · [`ThermalModel.advance`](../../../custom_components/thermotwin/thermal_model.py#L841)

- direkt · [TEST-00003](nachweismatrix.md#TEST-00003) · [TEST-00162](nachweismatrix.md#TEST-00162) · [TEST-00175](nachweismatrix.md#TEST-00175) · [TEST-00199](nachweismatrix.md#TEST-00199) · [TEST-00292](nachweismatrix.md#TEST-00292) · [TEST-00509](nachweismatrix.md#TEST-00509)
- extern · [CHECK-0017](nachweismatrix.md#CHECK-0017)

<a id="IDN-01"></a>

## IDN-01 · Identifizierbarkeit von Parametergruppen

[IDN-01](gesamt.md#IDN-01) · [`fit_group_effects`](../../../custom_components/thermotwin/model_identification.py#L217)

- direkt · [TEST-00158](nachweismatrix.md#TEST-00158) · [TEST-00160](nachweismatrix.md#TEST-00160) · [TEST-00215](nachweismatrix.md#TEST-00215) · [TEST-00224](nachweismatrix.md#TEST-00224)

<a id="IDN-02"></a>

## IDN-02 · Begründete Modellverfeinerung

[IDN-02](gesamt.md#IDN-02) · [`compare_model_structure`](../../../custom_components/thermotwin/model_identification.py#L450)

- direkt · [TEST-00227](nachweismatrix.md#TEST-00227)

<a id="IDN-03"></a>

## IDN-03 · Nachvollziehbare und fixierbare Prioren

[IDN-03](gesamt.md#IDN-03) · [`resolve_priors`](../../../custom_components/thermotwin/model_identification.py#L36)

- direkt · [TEST-00159](nachweismatrix.md#TEST-00159)

<a id="IDN-04"></a>

## IDN-04 · Unterscheidung von Mess- und Strukturänderungen

[IDN-04](gesamt.md#IDN-04) · [`ThermalObserver._diagnose`](../../../custom_components/thermotwin/model_observer.py#L274)

- direkt · [TEST-00162](nachweismatrix.md#TEST-00162)

<a id="IDN-05"></a>

## IDN-05 · Ausgewiesener Gültigkeitsbereich

[IDN-05](gesamt.md#IDN-05) · [`thermal_operating_range`](../../../custom_components/thermotwin/model_identification.py#L390) · [`operating_support`](../../../custom_components/thermotwin/model_identification.py#L411) · [`screen_thermal_scenarios`](../../../custom_components/thermotwin/model_identification.py#L437) · [`synthetic_identification_report`](../../../custom_components/thermotwin/model_identification.py#L513)

- direkt · [TEST-00518](nachweismatrix.md#TEST-00518)

<a id="MAT-01"></a>

## MAT-01 · Raumgraph mit bekannten und unbekannten Beziehungen

[MAT-01](gesamt.md#MAT-01) · [`RoomLink`](../../../custom_components/thermotwin/thermal_air.py#L61) · [`resolve_network`](../../../custom_components/thermotwin/thermal_air.py#L155)

- direkt · [TEST-00370](nachweismatrix.md#TEST-00370)

<a id="MAT-02"></a>

## MAT-02 · Wärmeleitung und Luftmassenbilanz

[MAT-02](gesamt.md#MAT-02) · [`LinearBalance`](../../../custom_components/thermotwin/thermal_solver.py#L41)

- direkt · [TEST-00178](nachweismatrix.md#TEST-00178) · [TEST-00179](nachweismatrix.md#TEST-00179) · [TEST-00180](nachweismatrix.md#TEST-00180) · [TEST-00191](nachweismatrix.md#TEST-00191)

<a id="MAT-03"></a>

## MAT-03 · Wärme- und CO₂-Transport

[MAT-03](gesamt.md#MAT-03) · [`AirNetwork`](../../../custom_components/thermotwin/thermal_air.py#L145)

- direkt · [TEST-00178](nachweismatrix.md#TEST-00178) · [TEST-00179](nachweismatrix.md#TEST-00179)

<a id="MAT-04"></a>

## MAT-04 · Volumen und Gültigkeit der Luftwechselrechnung

[MAT-04](gesamt.md#MAT-04) · [`RoomVolume.from_geometry`](../../../custom_components/thermotwin/thermal_air.py#L35)

- direkt · [TEST-00003](nachweismatrix.md#TEST-00003) · [TEST-00181](nachweismatrix.md#TEST-00181) · [TEST-00183](nachweismatrix.md#TEST-00183) · [TEST-00188](nachweismatrix.md#TEST-00188)

<a id="MAT-05"></a>

## MAT-05 · Türstellung und optionale Luftzone

[MAT-05](gesamt.md#MAT-05) · [`RoomLink`](../../../custom_components/thermotwin/thermal_air.py#L61) · [`resolve_network`](../../../custom_components/thermotwin/thermal_air.py#L155)

- direkt · [TEST-00181](nachweismatrix.md#TEST-00181) · [TEST-00188](nachweismatrix.md#TEST-00188)

<a id="MAT-06"></a>

## MAT-06 · Voraussetzungen für Querlüftung

[MAT-06](gesamt.md#MAT-06) · [`reachable`](../../../custom_components/thermotwin/thermal_air.py#L216)

- direkt · [TEST-00179](nachweismatrix.md#TEST-00179) · [TEST-00182](nachweismatrix.md#TEST-00182) · [TEST-00183](nachweismatrix.md#TEST-00183) · [TEST-00191](nachweismatrix.md#TEST-00191)

<a id="SET-01"></a>

## SET-01 · Geführte Anlagenzuordnung

[SET-01](gesamt.md#SET-01) · [`SimulationConfigFlow.async_step_user`](../../../custom_components/thermotwin/config_flow.py#L84) · [`ThermoTwinPanel.topology`](../../../custom_components/thermotwin/frontend/heating-panel.js#L3306)

Keine eigene Prüfkante.

<a id="SET-02"></a>

## SET-02 · Installierbares Konfigurationsprofil

[SET-02](gesamt.md#SET-02) · [`synthetic_profile`](../../../custom_components/thermotwin/profiles.py#L308)

Keine eigene Prüfkante.

<a id="SET-03"></a>

## SET-03 · Aktorfreier Erstfit

[SET-03](gesamt.md#SET-03) · [`LiveObserver.async_start`](../../../custom_components/thermotwin/observe_live.py#L145) · [`replay_observer`](../../../custom_components/thermotwin/model_observer_replay.py#L270)

- direkt · [TEST-00196](nachweismatrix.md#TEST-00196) · [TEST-00201](nachweismatrix.md#TEST-00201) · [TEST-00326](nachweismatrix.md#TEST-00326)

<a id="SET-04"></a>

## SET-04 · Geführter Aktortest

[SET-04](gesamt.md#SET-04) · [`Sequencer.qualify`](../../../custom_components/thermotwin/actuation.py#L1402)

- direkt · [TEST-00002](nachweismatrix.md#TEST-00002) · [TEST-00106](nachweismatrix.md#TEST-00106)

<a id="SET-05"></a>

## SET-05 · Begrenzter Lernversuchsmodus

[SET-05](gesamt.md#SET-05) · [`LearningTrial.start`](../../../custom_components/thermotwin/model_trial.py#L131) · [`LearningTrial.check`](../../../custom_components/thermotwin/model_trial.py#L166)

- CI · [CHECK-0006](nachweismatrix.md#CHECK-0006)
- direkt · [TEST-00003](nachweismatrix.md#TEST-00003) · [TEST-00076](nachweismatrix.md#TEST-00076) · [TEST-00077](nachweismatrix.md#TEST-00077) · [TEST-00197](nachweismatrix.md#TEST-00197) · [TEST-00198](nachweismatrix.md#TEST-00198) · [TEST-00205](nachweismatrix.md#TEST-00205) · [TEST-00206](nachweismatrix.md#TEST-00206) · [TEST-00228](nachweismatrix.md#TEST-00228) · [TEST-00229](nachweismatrix.md#TEST-00229)

<a id="SET-06"></a>

## SET-06 · Identifizierbare Heizversuche

[SET-06](gesamt.md#SET-06) · [`LearningTrial.start`](../../../custom_components/thermotwin/model_trial.py#L131) · [`LearningTrial.check`](../../../custom_components/thermotwin/model_trial.py#L166)

- direkt · [TEST-00199](nachweismatrix.md#TEST-00199) · [TEST-00200](nachweismatrix.md#TEST-00200) · [TEST-00203](nachweismatrix.md#TEST-00203) · [TEST-00204](nachweismatrix.md#TEST-00204) · [TEST-00207](nachweismatrix.md#TEST-00207)

<a id="SET-07"></a>

## SET-07 · Dokumentierte Übergabe an die aktive Steuerung

[SET-07](gesamt.md#SET-07) · [`handover_checks`](../../../scripts/pilot_report.py#L108) · [`evaluate_site`](../../../scripts/pilot_report.py#L157) · [`prepare_handover`](../../../custom_components/thermotwin/virtual_handover.py#L59) · [`verify_bindings`](../../../custom_components/thermotwin/virtual_handover.py#L7) · [`outage_trial`](../../../custom_components/thermotwin/virtual_handover.py#L41) · [`Simulation.control_action`](../../../custom_components/thermotwin/simulation.py#L485)

- CI · [CHECK-0009](nachweismatrix.md#CHECK-0009)
- direkt · [TEST-00124](nachweismatrix.md#TEST-00124) · [TEST-00298](nachweismatrix.md#TEST-00298) · [TEST-00300](nachweismatrix.md#TEST-00300) · [TEST-00301](nachweismatrix.md#TEST-00301) · [TEST-00478](nachweismatrix.md#TEST-00478) · [TEST-00501](nachweismatrix.md#TEST-00501) · [TEST-00502](nachweismatrix.md#TEST-00502)
- extern · [CHECK-0016](nachweismatrix.md#CHECK-0016)

<a id="API-01"></a>

## API-01 · Versionierte lokale JSON-API

[API-01](gesamt.md#API-01) · [`PlanningView`](../../../custom_components/thermotwin/planning_api.py#L117) · [`request_header`](../../../custom_components/thermotwin/compute/protocol.py#L56)

Keine eigene Prüfkante.

<a id="REQ-OPS-0100"></a>

## REQ-OPS-0100 · Version, Anfrageidentität und Werteformat

[REQ-OPS-0100](gesamt.md#REQ-OPS-0100) · [`PlanningView.handle`](../../../custom_components/thermotwin/planning_api.py#L127) · [`request_header`](../../../custom_components/thermotwin/compute/protocol.py#L56)

- direkt · [TEST-00092](nachweismatrix.md#TEST-00092)

<a id="REQ-OPS-0101"></a>

## REQ-OPS-0101 · Dienststatus und Beobachtungsannahme

[REQ-OPS-0101](gesamt.md#REQ-OPS-0101) · [`ComputeHandler.do_GET`](../../../custom_components/thermotwin/compute/server.py#L134) · [`ComputeHandler.do_POST`](../../../custom_components/thermotwin/compute/server.py#L154) · [`PlanningService.import_events`](../../../custom_components/thermotwin/planner_service.py#L92)

- direkt · [TEST-00092](nachweismatrix.md#TEST-00092)

<a id="REQ-OPS-0102"></a>

## REQ-OPS-0102 · Konfiguration und Plananfrage

[REQ-OPS-0102](gesamt.md#REQ-OPS-0102) · [`PlanningView.handle`](../../../custom_components/thermotwin/planning_api.py#L127) · [`ComputeHandler.do_POST`](../../../custom_components/thermotwin/compute/server.py#L154)

- direkt · [TEST-00092](nachweismatrix.md#TEST-00092)

<a id="REQ-OPS-0103"></a>

## REQ-OPS-0103 · Trainingsaufträge und Modellwechsel

[REQ-OPS-0103](gesamt.md#REQ-OPS-0103) · [`training_job`](../../../custom_components/thermotwin/planning_api.py#L23) · [`ComputeServer.run_job`](../../../custom_components/thermotwin/compute/server.py#L54) · [`LearningRegistry.promote`](../../../custom_components/thermotwin/learning_registry.py#L390)

Keine eigene Prüfkante.

<a id="API-02"></a>

## API-02 · Vollständiger und zeitgültiger Plan

[API-02](gesamt.md#API-02) · [`PlannerResult`](../../../custom_components/thermotwin/planner_types.py#L70) · [`Sequencer.submit_plan`](../../../custom_components/thermotwin/actuation.py#L950)

Keine eigene Prüfkante.

<a id="API-03"></a>

## API-03 · Aktorabsichten auf logischen IDs

[API-03](gesamt.md#API-03) · [`PlannerResult`](../../../custom_components/thermotwin/planner_types.py#L70) · [`Sequencer.submit_plan`](../../../custom_components/thermotwin/actuation.py#L950)

- direkt · [TEST-00266](nachweismatrix.md#TEST-00266)

<a id="API-04"></a>

## API-04 · Authentifizierter Dienst und geheime Zugangsdaten

[API-04](gesamt.md#API-04) · [`ComputeHandler._authorize`](../../../custom_components/thermotwin/compute/server.py#L120)

- CI · [CHECK-0013](nachweismatrix.md#CHECK-0013)
- direkt · [TEST-00092](nachweismatrix.md#TEST-00092)

<a id="API-05"></a>

## API-05 · Versionskonflikte und Auftragsabbruch

[API-05](gesamt.md#API-05) · [`SimulationRuntime.async_configure`](../../../custom_components/thermotwin/runtime.py#L253)

- direkt · [TEST-00092](nachweismatrix.md#TEST-00092) · [TEST-00218](nachweismatrix.md#TEST-00218) · [TEST-00248](nachweismatrix.md#TEST-00248) · [TEST-00249](nachweismatrix.md#TEST-00249)

<a id="UI-01"></a>

## UI-01 · Einrichtung über Home Assistant

[UI-01](gesamt.md#UI-01) · [`SimulationConfigFlow.async_step_user`](../../../custom_components/thermotwin/config_flow.py#L84) · [`ThermoTwinPanel.topology`](../../../custom_components/thermotwin/frontend/heating-panel.js#L3306)

- CI · [CHECK-0002](nachweismatrix.md#CHECK-0002)
- direkt · [TEST-00064](nachweismatrix.md#TEST-00064)
- manuell · [CHECK-0014](nachweismatrix.md#CHECK-0014)
- thematisch · [TEST-00662](nachweismatrix.md#TEST-00662)

<a id="UI-02"></a>

## UI-02 · Entitäten und Aktionen

[UI-02](gesamt.md#UI-02) · [`VirtualProgram`](../../../custom_components/thermotwin/select.py#L44) · [`VirtualPumpMode`](../../../custom_components/thermotwin/select.py#L88)

- direkt · [TEST-00065](nachweismatrix.md#TEST-00065)

<a id="UI-03"></a>

## UI-03 · Verhalten der Bedienaktionen

[UI-03](gesamt.md#UI-03) · [`Override`](../../../custom_components/thermotwin/configuration.py#L91) · [`OverrideTarget`](../../../custom_components/thermotwin/configuration.py#L74)

Keine eigene Prüfkante.

<a id="REQ-OPS-0104"></a>

## REQ-OPS-0104 · Bedienaktion für Ausnahmen

[REQ-OPS-0104](gesamt.md#REQ-OPS-0104) · [`ThermoTwinPanel.overrides`](../../../custom_components/thermotwin/frontend/heating-panel.js#L3464) · [`ThermoTwinPanel.overrideCard`](../../../custom_components/thermotwin/frontend/heating-panel.js#L3486)

- direkt · [TEST-00020](nachweismatrix.md#TEST-00020)

<a id="REQ-OPS-0105"></a>

## REQ-OPS-0105 · Dokumentation des manuellen Vorlaufs

[REQ-OPS-0105](gesamt.md#REQ-OPS-0105) · [`Simulation.model_action`](../../../custom_components/thermotwin/simulation.py#L629) · [`ThermoTwinPanel.modelView`](../../../custom_components/thermotwin/frontend/heating-panel.js#L2472)

- direkt · [TEST-00003](nachweismatrix.md#TEST-00003)

<a id="REQ-OPS-0106"></a>

## REQ-OPS-0106 · Training ohne Heizversuch

[REQ-OPS-0106](gesamt.md#REQ-OPS-0106) · [`ThermoTwinPanel.learningView`](../../../custom_components/thermotwin/frontend/heating-panel.js#L2674) · [`training_job`](../../../custom_components/thermotwin/planning_api.py#L23)

Keine eigene Prüfkante.

<a id="REQ-OPS-0107"></a>

## REQ-OPS-0107 · Anzeige und Änderung von Profilen

[REQ-OPS-0107](gesamt.md#REQ-OPS-0107) · [`ThermoTwinPanel.controllerProfile`](../../../custom_components/thermotwin/frontend/heating-panel.js#L2146) · [`ThermoTwinPanel.controllerSafetyProfile`](../../../custom_components/thermotwin/frontend/heating-panel.js#L2204)

- direkt · [TEST-00022](nachweismatrix.md#TEST-00022)

<a id="UI-04"></a>

## UI-04 · Begründung von Heizentscheidungen

[UI-04](gesamt.md#UI-04) · [`outlook`](../../../custom_components/thermotwin/planner_objective.py#L289) · [`ThermoTwinPanel.planningView`](../../../custom_components/thermotwin/frontend/heating-panel.js#L1178)

- direkt · [TEST-00282](nachweismatrix.md#TEST-00282)

<a id="UI-05"></a>

## UI-05 · Unterscheidbare Datenarten

[UI-05](gesamt.md#UI-05) · [`ThermoTwinRoomForecastCard.renderZone`](../../../custom_components/thermotwin/frontend/room-forecast-card.js#L1351)

- CI · [CHECK-0021](nachweismatrix.md#CHECK-0021) · [CHECK-0023](nachweismatrix.md#CHECK-0023)
- direkt · [TEST-00024](nachweismatrix.md#TEST-00024) · [TEST-00026](nachweismatrix.md#TEST-00026)
- thematisch · [TEST-00515](nachweismatrix.md#TEST-00515)

<a id="UI-06"></a>

## UI-06 · Änderungsrevisionen und Sicherheitsgrenzen

[UI-06](gesamt.md#UI-06) · [`SimulationRuntime.async_configure`](../../../custom_components/thermotwin/runtime.py#L253) · [`Simulation.record_change`](../../../custom_components/thermotwin/simulation.py#L300)

- direkt · [TEST-00003](nachweismatrix.md#TEST-00003) · [TEST-00004](nachweismatrix.md#TEST-00004) · [TEST-00020](nachweismatrix.md#TEST-00020) · [TEST-00021](nachweismatrix.md#TEST-00021) · [TEST-00022](nachweismatrix.md#TEST-00022) · [TEST-00063](nachweismatrix.md#TEST-00063) · [TEST-00078](nachweismatrix.md#TEST-00078) · [TEST-00259](nachweismatrix.md#TEST-00259) · [TEST-00260](nachweismatrix.md#TEST-00260) · [TEST-00310](nachweismatrix.md#TEST-00310) · [TEST-00641](nachweismatrix.md#TEST-00641)
- thematisch · [TEST-00023](nachweismatrix.md#TEST-00023)

<a id="NFR-01"></a>

## NFR-01 · Laufzeitbudget der Referenzplanung

[NFR-01](gesamt.md#NFR-01) · [`benchmark`](../../../scripts/benchmark_compute.py#L239)

- direkt · [TEST-00270](nachweismatrix.md#TEST-00270) · [TEST-00288](nachweismatrix.md#TEST-00288)
- manuell · [CHECK-0018](nachweismatrix.md#CHECK-0018)
- thematisch · [TEST-00291](nachweismatrix.md#TEST-00291)

<a id="NFR-03"></a>

## NFR-03 · Begrenzte Datenaufbewahrung

[NFR-03](gesamt.md#NFR-03) · [`Retention`](../../../custom_components/thermotwin/project_data.py#L51) · [`maintain`](../../../custom_components/thermotwin/project_maintenance.py#L48)

- direkt · [TEST-00097](nachweismatrix.md#TEST-00097) · [TEST-00148](nachweismatrix.md#TEST-00148) · [TEST-00239](nachweismatrix.md#TEST-00239) · [TEST-00242](nachweismatrix.md#TEST-00242) · [TEST-00289](nachweismatrix.md#TEST-00289) · [TEST-00295](nachweismatrix.md#TEST-00295) · [TEST-00308](nachweismatrix.md#TEST-00308) · [TEST-00309](nachweismatrix.md#TEST-00309) · [TEST-00310](nachweismatrix.md#TEST-00310) · [TEST-00311](nachweismatrix.md#TEST-00311) · [TEST-00947](nachweismatrix.md#TEST-00947)

<a id="NFR-04"></a>

## NFR-04 · Lokale Datenhaltung und bereinigte Exporte

[NFR-04](gesamt.md#NFR-04) · [`async_get_config_entry_diagnostics`](../../../custom_components/thermotwin/diagnostics.py#L15) · [`ProjectData.delete`](../../../custom_components/thermotwin/project_data.py#L287) · [`diagnostics`](../../../custom_components/thermotwin/project_maintenance.py#L60) · [`async_remove_entry`](../../../custom_components/thermotwin/__init__.py#L179) · [`PlanningAssistance.event`](../../../custom_components/thermotwin/anticipation_runtime.py#L129) · [`PlanningState.ingest`](../../../custom_components/thermotwin/planning_state.py#L68)

- CI · [CHECK-0001](nachweismatrix.md#CHECK-0001)
- direkt · [TEST-00037](nachweismatrix.md#TEST-00037) · [TEST-00287](nachweismatrix.md#TEST-00287) · [TEST-00295](nachweismatrix.md#TEST-00295) · [TEST-00296](nachweismatrix.md#TEST-00296) · [TEST-00302](nachweismatrix.md#TEST-00302) · [TEST-00309](nachweismatrix.md#TEST-00309) · [TEST-00329](nachweismatrix.md#TEST-00329) · [TEST-00337](nachweismatrix.md#TEST-00337) · [TEST-00350](nachweismatrix.md#TEST-00350) · [TEST-00378](nachweismatrix.md#TEST-00378) · [TEST-00480](nachweismatrix.md#TEST-00480) · [TEST-00484](nachweismatrix.md#TEST-00484)
- manuell · [CHECK-0019](nachweismatrix.md#CHECK-0019)
- thematisch · [TEST-00034](nachweismatrix.md#TEST-00034)

<a id="NFR-05"></a>

## NFR-05 · Konsistente Sicherung und Migration

[NFR-05](gesamt.md#NFR-05) · [`backup`](../../../custom_components/thermotwin/project_backup.py#L277) · [`restore`](../../../custom_components/thermotwin/project_backup.py#L378) · [`SimulationCheckpoint.async_remove`](../../../custom_components/thermotwin/runtime.py#L149) · [`async_remove_entry`](../../../custom_components/thermotwin/__init__.py#L179) · [`_validate_observe_data`](../../../custom_components/thermotwin/project_backup.py#L217) · [`ProjectData.require_observe_candidate`](../../../custom_components/thermotwin/project_data.py#L218) · [`ProjectData.acquire`](../../../custom_components/thermotwin/project_data.py#L140)

- direkt · [TEST-00012](nachweismatrix.md#TEST-00012) · [TEST-00015](nachweismatrix.md#TEST-00015) · [TEST-00016](nachweismatrix.md#TEST-00016) · [TEST-00040](nachweismatrix.md#TEST-00040) · [TEST-00057](nachweismatrix.md#TEST-00057) · [TEST-00058](nachweismatrix.md#TEST-00058) · [TEST-00062](nachweismatrix.md#TEST-00062) · [TEST-00079](nachweismatrix.md#TEST-00079) · [TEST-00086](nachweismatrix.md#TEST-00086) · [TEST-00087](nachweismatrix.md#TEST-00087) · [TEST-00128](nachweismatrix.md#TEST-00128) · [TEST-00131](nachweismatrix.md#TEST-00131) · [TEST-00146](nachweismatrix.md#TEST-00146) · [TEST-00156](nachweismatrix.md#TEST-00156) · [TEST-00190](nachweismatrix.md#TEST-00190) · [TEST-00238](nachweismatrix.md#TEST-00238) · [TEST-00243](nachweismatrix.md#TEST-00243) · [TEST-00244](nachweismatrix.md#TEST-00244) · [TEST-00257](nachweismatrix.md#TEST-00257) · [TEST-00258](nachweismatrix.md#TEST-00258) · [TEST-00260](nachweismatrix.md#TEST-00260) · [TEST-00293](nachweismatrix.md#TEST-00293) · [TEST-00302](nachweismatrix.md#TEST-00302) · [TEST-00303](nachweismatrix.md#TEST-00303) · [TEST-00304](nachweismatrix.md#TEST-00304) · [TEST-00305](nachweismatrix.md#TEST-00305) · [TEST-00306](nachweismatrix.md#TEST-00306) · [TEST-00307](nachweismatrix.md#TEST-00307) · [TEST-00308](nachweismatrix.md#TEST-00308) · [TEST-00313](nachweismatrix.md#TEST-00313) · [TEST-00314](nachweismatrix.md#TEST-00314) · [TEST-00317](nachweismatrix.md#TEST-00317) · [TEST-00340](nachweismatrix.md#TEST-00340) · [TEST-00343](nachweismatrix.md#TEST-00343) · [TEST-00344](nachweismatrix.md#TEST-00344) · [TEST-00402](nachweismatrix.md#TEST-00402) · [TEST-00480](nachweismatrix.md#TEST-00480) · [TEST-00481](nachweismatrix.md#TEST-00481) · [TEST-00485](nachweismatrix.md#TEST-00485) · [TEST-00486](nachweismatrix.md#TEST-00486) · [TEST-00487](nachweismatrix.md#TEST-00487)
- manuell · [CHECK-0015](nachweismatrix.md#CHECK-0015) · [CHECK-0019](nachweismatrix.md#CHECK-0019)
- thematisch · [TEST-00042](nachweismatrix.md#TEST-00042) · [TEST-00068](nachweismatrix.md#TEST-00068) · [TEST-00297](nachweismatrix.md#TEST-00297) · [TEST-00431](nachweismatrix.md#TEST-00431) · [TEST-00432](nachweismatrix.md#TEST-00432) · [TEST-00433](nachweismatrix.md#TEST-00433) · [TEST-00434](nachweismatrix.md#TEST-00434) · [TEST-00435](nachweismatrix.md#TEST-00435) · [TEST-00513](nachweismatrix.md#TEST-00513)

<a id="NFR-06"></a>

## NFR-06 · Reproduzierbare Lieferung und Kompatibilität

[NFR-06](gesamt.md#NFR-06) · [`bundle`](../../../scripts/release_bundle.py#L17)

- CI · [CHECK-0002](nachweismatrix.md#CHECK-0002) · [CHECK-0010](nachweismatrix.md#CHECK-0010)
- direkt · [TEST-00293](nachweismatrix.md#TEST-00293) · [TEST-00294](nachweismatrix.md#TEST-00294)

<a id="NFR-07"></a>

## NFR-07 · Übersetzbarkeit und Lizenznachweise

[NFR-07](gesamt.md#NFR-07) · [`ThermoTwinPanel.t`](../../../custom_components/thermotwin/frontend/heating-panel.js#L905)

- CI · [CHECK-0021](nachweismatrix.md#CHECK-0021) · [CHECK-0023](nachweismatrix.md#CHECK-0023)

<a id="EST-01"></a>

## EST-01 · Zyklische und ereignisgesteuerte Schätzung

[EST-01](gesamt.md#EST-01) · [`ThermalObserver.update`](../../../custom_components/thermotwin/model_observer.py#L127)

- direkt · [TEST-00166](nachweismatrix.md#TEST-00166)

<a id="EST-02"></a>

## EST-02 · Robuste Schätzung trotz Lüftung und Lücken

[EST-02](gesamt.md#EST-02) · [`ThermalObserver.update`](../../../custom_components/thermotwin/model_observer.py#L127)

- direkt · [TEST-00161](nachweismatrix.md#TEST-00161)

<a id="EST-03"></a>

## EST-03 · Initialisierung thermischer Speicher

[EST-03](gesamt.md#EST-03) · [`ThermalObserver.update`](../../../custom_components/thermotwin/model_observer.py#L127)

- direkt · [TEST-00161](nachweismatrix.md#TEST-00161) · [TEST-00167](nachweismatrix.md#TEST-00167)

<a id="EST-04"></a>

## EST-04 · Versionierte Mehrhorizontprognose

[EST-04](gesamt.md#EST-04) · [`ModelForecast`](../../../custom_components/thermotwin/model_archive.py#L20) · [`tick`](../../../custom_components/thermotwin/room_forecast.py#L345) · [`validate_v2`](../../../custom_components/thermotwin/room_profile.py#L228) · [`validate_profile`](../../../custom_components/thermotwin/room_forecast.py#L49) · [`_evaluate`](../../../custom_components/thermotwin/room_forecast.py#L1053) · [`report`](../../../custom_components/thermotwin/room_forecast.py#L1333) · [`ObserveStore.initialize_room_forecasts`](../../../custom_components/thermotwin/observe_store.py#L312) · [`ObserveStore.save_room_forecast_tick`](../../../custom_components/thermotwin/observe_store.py#L471) · [`ThermoTwinRoomForecastCard.renderZone`](../../../custom_components/thermotwin/frontend/room-forecast-card.js#L1351) · [`ThermoTwinRoomForecastCard.renderHistory`](../../../custom_components/thermotwin/frontend/room-forecast-card.js#L2819) · [`ThermoTwinRoomForecastCard.renderLegacy`](../../../custom_components/thermotwin/frontend/room-forecast-card.js#L2832)

- CI · [CHECK-0006](nachweismatrix.md#CHECK-0006)
- direkt · [TEST-00003](nachweismatrix.md#TEST-00003) · [TEST-00076](nachweismatrix.md#TEST-00076) · [TEST-00088](nachweismatrix.md#TEST-00088) · [TEST-00089](nachweismatrix.md#TEST-00089) · [TEST-00090](nachweismatrix.md#TEST-00090) · [TEST-00091](nachweismatrix.md#TEST-00091) · [TEST-00163](nachweismatrix.md#TEST-00163) · [TEST-00164](nachweismatrix.md#TEST-00164) · [TEST-00166](nachweismatrix.md#TEST-00166) · [TEST-00168](nachweismatrix.md#TEST-00168) · [TEST-00184](nachweismatrix.md#TEST-00184) · [TEST-00201](nachweismatrix.md#TEST-00201)
- thematisch · [TEST-00512](nachweismatrix.md#TEST-00512) · [TEST-00513](nachweismatrix.md#TEST-00513) · [TEST-00514](nachweismatrix.md#TEST-00514) · [TEST-00515](nachweismatrix.md#TEST-00515)

<a id="EST-05"></a>

## EST-05 · Zusammensetzung der Unsicherheitsbänder

[EST-05](gesamt.md#EST-05) · [`calibrate_bands`](../../../custom_components/thermotwin/model_archive.py#L208)

- direkt · [TEST-00163](nachweismatrix.md#TEST-00163) · [TEST-00165](nachweismatrix.md#TEST-00165) · [TEST-00168](nachweismatrix.md#TEST-00168) · [TEST-00177](nachweismatrix.md#TEST-00177) · [TEST-00195](nachweismatrix.md#TEST-00195) · [TEST-00211](nachweismatrix.md#TEST-00211) · [TEST-00276](nachweismatrix.md#TEST-00276)

<a id="EST-06"></a>

## EST-06 · Temperaturfehler nach Raum und Regime

[EST-06](gesamt.md#EST-06) · [`forecast_metrics`](../../../custom_components/thermotwin/model_archive.py#L239)

- direkt · [TEST-00165](nachweismatrix.md#TEST-00165) · [TEST-00169](nachweismatrix.md#TEST-00169) · [TEST-00216](nachweismatrix.md#TEST-00216) · [TEST-00222](nachweismatrix.md#TEST-00222)

<a id="EST-07"></a>

## EST-07 · Prognostizierte Komfortzeiten

[EST-07](gesamt.md#EST-07) · [`outlook`](../../../custom_components/thermotwin/planner_objective.py#L289) · [`ThermoTwinPanel.planningView`](../../../custom_components/thermotwin/frontend/heating-panel.js#L1178)

- direkt · [TEST-00192](nachweismatrix.md#TEST-00192) · [TEST-00193](nachweismatrix.md#TEST-00193) · [TEST-00194](nachweismatrix.md#TEST-00194)

<a id="LRN-01"></a>

## LRN-01 · Getrennter Kandidatenstand

[LRN-01](gesamt.md#LRN-01) · [`fit_candidate`](../../../custom_components/thermotwin/learning_evaluation.py#L188) · [`fit_parameters`](../../../custom_components/thermotwin/learning_evaluation_fit.py#L101)

- direkt · [TEST-00080](nachweismatrix.md#TEST-00080)

<a id="LRN-02"></a>

## LRN-02 · Physikalisch beschränkter Parameterschätzer

[LRN-02](gesamt.md#LRN-02) · [`fit_candidate`](../../../custom_components/thermotwin/learning_evaluation.py#L188) · [`fit_parameters`](../../../custom_components/thermotwin/learning_evaluation_fit.py#L101) · [`_starting_points`](../../../custom_components/thermotwin/learning_evaluation_fit.py#L20) · [`_bounded_optimize`](../../../custom_components/thermotwin/learning_evaluation_fit.py#L65)

- direkt · [TEST-00517](nachweismatrix.md#TEST-00517)

<a id="LRN-03"></a>

## LRN-03 · Begrenzter Trainingsrhythmus

[LRN-03](gesamt.md#LRN-03) · [`LearningRegistry.reserve_fit`](../../../custom_components/thermotwin/learning_registry.py#L202)

- direkt · [TEST-00230](nachweismatrix.md#TEST-00230) · [TEST-00232](nachweismatrix.md#TEST-00232) · [TEST-00241](nachweismatrix.md#TEST-00241) · [TEST-00245](nachweismatrix.md#TEST-00245)
- thematisch · [TEST-00246](nachweismatrix.md#TEST-00246) · [TEST-00247](nachweismatrix.md#TEST-00247)

<a id="LRN-04"></a>

## LRN-04 · Chronologisch saubere Modellprüfung

[LRN-04](gesamt.md#LRN-04) · [`assessment_windows`](../../../custom_components/thermotwin/learning_evaluation_replay.py#L172) · [`evaluate_candidate`](../../../custom_components/thermotwin/learning_evaluation.py#L349)

- direkt · [TEST-00158](nachweismatrix.md#TEST-00158) · [TEST-00209](nachweismatrix.md#TEST-00209) · [TEST-00212](nachweismatrix.md#TEST-00212) · [TEST-00213](nachweismatrix.md#TEST-00213) · [TEST-00214](nachweismatrix.md#TEST-00214) · [TEST-00216](nachweismatrix.md#TEST-00216) · [TEST-00219](nachweismatrix.md#TEST-00219) · [TEST-00224](nachweismatrix.md#TEST-00224) · [TEST-00227](nachweismatrix.md#TEST-00227) · [TEST-00233](nachweismatrix.md#TEST-00233) · [TEST-00241](nachweismatrix.md#TEST-00241) · [TEST-00245](nachweismatrix.md#TEST-00245) · [TEST-00286](nachweismatrix.md#TEST-00286) · [TEST-00311](nachweismatrix.md#TEST-00311) · [TEST-00312](nachweismatrix.md#TEST-00312) · [TEST-00313](nachweismatrix.md#TEST-00313) · [TEST-00314](nachweismatrix.md#TEST-00314)

<a id="LRN-05"></a>

## LRN-05 · Kandidatenvergleich und Baselines

[LRN-05](gesamt.md#LRN-05) · [`assessment_windows`](../../../custom_components/thermotwin/learning_evaluation_replay.py#L172) · [`evaluate_candidate`](../../../custom_components/thermotwin/learning_evaluation.py#L349)

- direkt · [TEST-00215](nachweismatrix.md#TEST-00215) · [TEST-00217](nachweismatrix.md#TEST-00217) · [TEST-00221](nachweismatrix.md#TEST-00221) · [TEST-00227](nachweismatrix.md#TEST-00227) · [TEST-00233](nachweismatrix.md#TEST-00233) · [TEST-00242](nachweismatrix.md#TEST-00242) · [TEST-00243](nachweismatrix.md#TEST-00243) · [TEST-00244](nachweismatrix.md#TEST-00244)

<a id="LRN-06"></a>

## LRN-06 · Qualitätsgate der Modellübernahme

[LRN-06](gesamt.md#LRN-06) · [`LearningRegistry.promote`](../../../custom_components/thermotwin/learning_registry.py#L390)

- CI · [CHECK-0007](nachweismatrix.md#CHECK-0007)

<a id="REQ-PLN-0100"></a>

## REQ-PLN-0100 · Kriterien für automatische Modellübernahme

[REQ-PLN-0100](gesamt.md#REQ-PLN-0100) · [`LearningRegistry.promote`](../../../custom_components/thermotwin/learning_registry.py#L390)

- direkt · [TEST-00004](nachweismatrix.md#TEST-00004) · [TEST-00221](nachweismatrix.md#TEST-00221) · [TEST-00223](nachweismatrix.md#TEST-00223) · [TEST-00225](nachweismatrix.md#TEST-00225) · [TEST-00231](nachweismatrix.md#TEST-00231) · [TEST-00232](nachweismatrix.md#TEST-00232) · [TEST-00234](nachweismatrix.md#TEST-00234) · [TEST-00236](nachweismatrix.md#TEST-00236)

<a id="REQ-PLN-0101"></a>

## REQ-PLN-0101 · Mindestumfang der Modellprüfung

[REQ-PLN-0101](gesamt.md#REQ-PLN-0101) · [`LearningRegistry.promote`](../../../custom_components/thermotwin/learning_registry.py#L390)

- direkt · [TEST-00216](nachweismatrix.md#TEST-00216) · [TEST-00217](nachweismatrix.md#TEST-00217) · [TEST-00220](nachweismatrix.md#TEST-00220)

<a id="REQ-PLN-0102"></a>

## REQ-PLN-0102 · Grenzwerte für prädiktive Modellfreigabe

[REQ-PLN-0102](gesamt.md#REQ-PLN-0102) · [`LearningRegistry.promote`](../../../custom_components/thermotwin/learning_registry.py#L390)

- direkt · [TEST-00223](nachweismatrix.md#TEST-00223)

<a id="LRN-07"></a>

## LRN-07 · Driftreaktion und Modellrollback

[LRN-07](gesamt.md#LRN-07) · [`drift_failures`](../../../custom_components/thermotwin/learning_registry_evidence.py#L219) · [`LearningRegistry.rollback`](../../../custom_components/thermotwin/learning_registry.py#L410)

- direkt · [TEST-00211](nachweismatrix.md#TEST-00211) · [TEST-00228](nachweismatrix.md#TEST-00228) · [TEST-00229](nachweismatrix.md#TEST-00229) · [TEST-00235](nachweismatrix.md#TEST-00235) · [TEST-00237](nachweismatrix.md#TEST-00237)

<a id="LRN-08"></a>

## LRN-08 · Reproduzierbare Modellstände

[LRN-08](gesamt.md#LRN-08) · [`LearningManifest`](../../../custom_components/thermotwin/learning_data.py#L263)

- direkt · [TEST-00004](nachweismatrix.md#TEST-00004) · [TEST-00078](nachweismatrix.md#TEST-00078) · [TEST-00079](nachweismatrix.md#TEST-00079) · [TEST-00187](nachweismatrix.md#TEST-00187) · [TEST-00189](nachweismatrix.md#TEST-00189) · [TEST-00210](nachweismatrix.md#TEST-00210) · [TEST-00212](nachweismatrix.md#TEST-00212) · [TEST-00215](nachweismatrix.md#TEST-00215) · [TEST-00226](nachweismatrix.md#TEST-00226) · [TEST-00235](nachweismatrix.md#TEST-00235) · [TEST-00238](nachweismatrix.md#TEST-00238) · [TEST-00240](nachweismatrix.md#TEST-00240) · [TEST-00641](nachweismatrix.md#TEST-00641)

<a id="MPC-01"></a>

## MPC-01 · Planungshorizont und feine Simulation

[MPC-01](gesamt.md#MPC-01) · [`PlannerInput`](../../../custom_components/thermotwin/planner_types.py#L40) · [`plan_heat`](../../../custom_components/thermotwin/planner.py#L261)

- direkt · [TEST-00269](nachweismatrix.md#TEST-00269)

<a id="MPC-02"></a>

## MPC-02 · Frist- und Ereignisplanung

[MPC-02](gesamt.md#MPC-02) · [`PlanningService.schedule`](../../../custom_components/thermotwin/planner_service.py#L180)

- direkt · [TEST-00093](nachweismatrix.md#TEST-00093)

<a id="MPC-03"></a>

## MPC-03 · Lexikografische Planungsprioritäten

[MPC-03](gesamt.md#MPC-03) · [`evaluate`](../../../custom_components/thermotwin/planner_objective.py#L227) · [`comfort_score`](../../../custom_components/thermotwin/planner_objective.py#L114)

Keine eigene Prüfkante.

<a id="MPC-04"></a>

## MPC-04 · Einseitiger Komfortschlupf

[MPC-04](gesamt.md#MPC-04) · [`evaluate`](../../../custom_components/thermotwin/planner_objective.py#L227) · [`comfort_score`](../../../custom_components/thermotwin/planner_objective.py#L114)

- direkt · [TEST-00267](nachweismatrix.md#TEST-00267)

<a id="MPC-05"></a>

## MPC-05 · Nominalhalten und Ende höherer Abschnitte

[MPC-05](gesamt.md#MPC-05) · [`comfort_score`](../../../custom_components/thermotwin/planner_objective.py#L114)

Keine eigene Prüfkante.

<a id="MPC-06"></a>

## MPC-06 · Restwärme am Planungshorizont

[MPC-06](gesamt.md#MPC-06) · [`storage`](../../../custom_components/thermotwin/planner_objective.py#L188)

Keine eigene Prüfkante.

<a id="MPC-07"></a>

## MPC-07 · Robuste Obergrenzenprüfung

[MPC-07](gesamt.md#MPC-07) · [`upper_violations`](../../../custom_components/thermotwin/planner_objective.py#L21) · [`unresolved_afterheat`](../../../custom_components/thermotwin/planner_objective.py#L81)

- direkt · [TEST-00276](nachweismatrix.md#TEST-00276)

<a id="MPC-08"></a>

## MPC-08 · Manueller Vorlauf und begründete Hinweise

[MPC-08](gesamt.md#MPC-08) · [`PlannerInput`](../../../custom_components/thermotwin/planner_types.py#L40) · [`plan_heat`](../../../custom_components/thermotwin/planner.py#L261)

- direkt · [TEST-00282](nachweismatrix.md#TEST-00282)

<a id="OPT-01"></a>

## OPT-01 · Zulässiger Plan bei Zeitlimit

[OPT-01](gesamt.md#OPT-01) · [`plan_heat`](../../../custom_components/thermotwin/planner.py#L261)

- direkt · [TEST-00270](nachweismatrix.md#TEST-00270)

<a id="OPT-02"></a>

## OPT-02 · Begrenzte Kandidatensuche

[OPT-02](gesamt.md#OPT-02) · [`plan_heat`](../../../custom_components/thermotwin/planner.py#L261)

- direkt · [TEST-00271](nachweismatrix.md#TEST-00271) · [TEST-00273](nachweismatrix.md#TEST-00273)

<a id="OPT-03"></a>

## OPT-03 · Nachsimulation binärer Befehle

[OPT-03](gesamt.md#OPT-03) · [`replay`](../../../custom_components/thermotwin/planner_physics.py#L168) · [`simulate`](../../../custom_components/thermotwin/planner_physics.py#L319)

- direkt · [TEST-00266](nachweismatrix.md#TEST-00266) · [TEST-00283](nachweismatrix.md#TEST-00283)

<a id="OPT-04"></a>

## OPT-04 · Nachvollziehbare Solverausführung

[OPT-04](gesamt.md#OPT-04) · Kein Symbol zugeordnet

Keine eigene Prüfkante.

<a id="OPT-05"></a>

## OPT-05 · Kurzfristig ausführbare Sequenz

[OPT-05](gesamt.md#OPT-05) · [`plan_heat`](../../../custom_components/thermotwin/planner.py#L261)

- CI · [CHECK-0008](nachweismatrix.md#CHECK-0008)
- direkt · [TEST-00266](nachweismatrix.md#TEST-00266) · [TEST-00274](nachweismatrix.md#TEST-00274)
- thematisch · [TEST-00272](nachweismatrix.md#TEST-00272)

<a id="OPT-06"></a>

## OPT-06 · Deterministische Auswahl bei Gleichstand

[OPT-06](gesamt.md#OPT-06) · [`plan_heat`](../../../custom_components/thermotwin/planner.py#L261)

- direkt · [TEST-00273](nachweismatrix.md#TEST-00273)

<a id="OPT-07"></a>

## OPT-07 · Unabhängige lokale Pumpentimer

[OPT-07](gesamt.md#OPT-07) · [`run_worker`](../../../custom_components/thermotwin/compute/process.py#L12) · [`Sequencer.step`](../../../custom_components/thermotwin/actuation.py#L1320)

Keine eigene Prüfkante.

<a id="ENE-01"></a>

## ENE-01 · Messgrenzen und Energiekennzeichnung

[ENE-01](gesamt.md#ENE-01) · [`energy_report`](../../../custom_components/thermotwin/energy.py#L310)

- direkt · [TEST-00071](nachweismatrix.md#TEST-00071) · [TEST-00261](nachweismatrix.md#TEST-00261) · [TEST-00265](nachweismatrix.md#TEST-00265)

<a id="ENE-02"></a>

## ENE-02 · Manuelle Zählerstände und Rücksetzungen

[ENE-02](gesamt.md#ENE-02) · [`MeterJournal`](../../../custom_components/thermotwin/observe_meter.py#L18)

- direkt · [TEST-00001](nachweismatrix.md#TEST-00001) · [TEST-00071](nachweismatrix.md#TEST-00071) · [TEST-00073](nachweismatrix.md#TEST-00073)
- thematisch · [TEST-00033](nachweismatrix.md#TEST-00033)

<a id="ENE-03"></a>

## ENE-03 · Kalibrierung auf gleicher Messgrenze

[ENE-03](gesamt.md#ENE-03) · [`energy_report`](../../../custom_components/thermotwin/energy.py#L310)

- direkt · [TEST-00261](nachweismatrix.md#TEST-00261) · [TEST-00264](nachweismatrix.md#TEST-00264) · [TEST-00392](nachweismatrix.md#TEST-00392)

<a id="ENE-04"></a>

## ENE-04 · Primär- und Sekundärmessung

[ENE-04](gesamt.md#ENE-04) · [`evaluate_site`](../../../scripts/pilot_report.py#L157) · [`ThermalControls`](../../../custom_components/thermotwin/thermal_water.py#L60) · [`energy_report`](../../../custom_components/thermotwin/energy.py#L310) · [`_installation`](../../../custom_components/thermotwin/energy.py#L156)

- direkt · [TEST-00262](nachweismatrix.md#TEST-00262) · [TEST-00510](nachweismatrix.md#TEST-00510)
- extern · [CHECK-0017](nachweismatrix.md#CHECK-0017)

<a id="ENE-05"></a>

## ENE-05 · Benannter Wärmeeintrags-Proxy

[ENE-05](gesamt.md#ENE-05) · [`EnergyCalibration`](../../../custom_components/thermotwin/thermal_model.py#L276) · [`floor_input_proxy`](../../../custom_components/thermotwin/energy.py#L15)

- direkt · [TEST-00262](nachweismatrix.md#TEST-00262) · [TEST-00265](nachweismatrix.md#TEST-00265)

<a id="ENE-06"></a>

## ENE-06 · Getrennte elektrische Pumpenenergie

[ENE-06](gesamt.md#ENE-06) · [`energy_report`](../../../custom_components/thermotwin/energy.py#L310)

Keine eigene Prüfkante.

<a id="ENE-07"></a>

## ENE-07 · Vergleich realer Einsparungen

[ENE-07](gesamt.md#ENE-07) · [`evaluate_site`](../../../scripts/pilot_report.py#L157)

- direkt · [TEST-00263](nachweismatrix.md#TEST-00263)

<a id="ENE-08"></a>

## ENE-08 · Energiebericht mit Unsicherheit

[ENE-08](gesamt.md#ENE-08) · [`energy_report`](../../../custom_components/thermotwin/energy.py#L310)

- direkt · [TEST-00262](nachweismatrix.md#TEST-00262) · [TEST-00263](nachweismatrix.md#TEST-00263) · [TEST-00299](nachweismatrix.md#TEST-00299)

<a id="ANT-01"></a>

## ANT-01 · Prognose gemeinsamer Fensterereignisse

[ANT-01](gesamt.md#ANT-01) · [`learn_ventilation`](../../../custom_components/thermotwin/anticipation.py#L269)

- direkt · [TEST-00252](nachweismatrix.md#TEST-00252) · [TEST-00255](nachweismatrix.md#TEST-00255)

<a id="ANT-02"></a>

## ANT-02 · Mindestdaten und kalibrierte Kandidaten

[ANT-02](gesamt.md#ANT-02) · [`learn_ventilation`](../../../custom_components/thermotwin/anticipation.py#L269)

- direkt · [TEST-00252](nachweismatrix.md#TEST-00252)

<a id="ANT-03"></a>

## ANT-03 · Chronologische Güteprüfung und Drift

[ANT-03](gesamt.md#ANT-03) · [`learn_ventilation`](../../../custom_components/thermotwin/anticipation.py#L269)

- direkt · [TEST-00252](nachweismatrix.md#TEST-00252) · [TEST-00253](nachweismatrix.md#TEST-00253)

<a id="ANT-04"></a>

## ANT-04 · Obergrenze vorgezogener Wärme

[ANT-04](gesamt.md#ANT-04) · [`ventilation_budget`](../../../custom_components/thermotwin/anticipation_budget.py#L76) · [`predict_ventilation`](../../../custom_components/thermotwin/room_ventilation.py#L117)

- direkt · [TEST-00254](nachweismatrix.md#TEST-00254) · [TEST-00410](nachweismatrix.md#TEST-00410)

<a id="ANT-05"></a>

## ANT-05 · Obergrenze auch ohne Lüftung

[ANT-05](gesamt.md#ANT-05) · [`choose_anticipation`](../../../custom_components/thermotwin/planner_anticipation.py#L57)

Keine eigene Prüfkante.

<a id="ANT-06"></a>

## ANT-06 · Raumübergreifende Ereignisse und Nutzerkontrolle

[ANT-06](gesamt.md#ANT-06) · [`ventilation_inputs`](../../../custom_components/thermotwin/planner_ventilation.py#L11)

- direkt · [TEST-00182](nachweismatrix.md#TEST-00182) · [TEST-00254](nachweismatrix.md#TEST-00254)

<a id="SAFE-01"></a>

## SAFE-01 · Erforderliches Sicherheitsprofil

[SAFE-01](gesamt.md#SAFE-01) · [`validate_safety_profile`](../../../custom_components/thermotwin/safety_module.py#L34) · [`assess_safety`](../../../custom_components/thermotwin/safety_module.py#L54)

- direkt · [TEST-00149](nachweismatrix.md#TEST-00149) · [TEST-00150](nachweismatrix.md#TEST-00150) · [TEST-00151](nachweismatrix.md#TEST-00151) · [TEST-00301](nachweismatrix.md#TEST-00301) · [TEST-00470](nachweismatrix.md#TEST-00470) · [TEST-00659](nachweismatrix.md#TEST-00659)
- extern · [CHECK-0016](nachweismatrix.md#CHECK-0016)

<a id="SAFE-02"></a>

## SAFE-02 · Vorrang physischer Grenzen

[SAFE-02](gesamt.md#SAFE-02) · [`assess_safety`](../../../custom_components/thermotwin/safety_module.py#L54) · [`LocalControl.evaluate`](../../../custom_components/thermotwin/local_control.py#L248)

- direkt · [TEST-00123](nachweismatrix.md#TEST-00123)
- thematisch · [TEST-00176](nachweismatrix.md#TEST-00176)

<a id="SAFE-03"></a>

## SAFE-03 · Belaggrenze und qualifizierter Vorlauf

[SAFE-03](gesamt.md#SAFE-03) · [`assess_safety`](../../../custom_components/thermotwin/safety_module.py#L54) · [`LocalControl.evaluate`](../../../custom_components/thermotwin/local_control.py#L248)

- direkt · [TEST-00152](nachweismatrix.md#TEST-00152)

<a id="SAFE-04"></a>

## SAFE-04 · Abschaltung und Verriegelung

[SAFE-04](gesamt.md#SAFE-04) · [`assess_safety`](../../../custom_components/thermotwin/safety_module.py#L54) · [`LocalControl.evaluate`](../../../custom_components/thermotwin/local_control.py#L248)

- CI · [CHECK-0005](nachweismatrix.md#CHECK-0005)

<a id="REQ-SAFE-0100"></a>

## REQ-SAFE-0100 · Unmittelbarer Abschaltauftrag

[REQ-SAFE-0100](gesamt.md#REQ-SAFE-0100) · [`Sequencer._stop`](../../../custom_components/thermotwin/actuation.py#L562) · [`assess_safety`](../../../custom_components/thermotwin/safety_module.py#L54)

- direkt · [TEST-00082](nachweismatrix.md#TEST-00082) · [TEST-00102](nachweismatrix.md#TEST-00102) · [TEST-00119](nachweismatrix.md#TEST-00119) · [TEST-00150](nachweismatrix.md#TEST-00150) · [TEST-00155](nachweismatrix.md#TEST-00155) · [TEST-00479](nachweismatrix.md#TEST-00479)

<a id="REQ-SAFE-0101"></a>

## REQ-SAFE-0101 · Verriegelung und Wiederfreigabe

[REQ-SAFE-0101](gesamt.md#REQ-SAFE-0101) · [`Sequencer.set_fault`](../../../custom_components/thermotwin/actuation.py#L590) · [`LocalControl.evaluate`](../../../custom_components/thermotwin/local_control.py#L248)

- direkt · [TEST-00002](nachweismatrix.md#TEST-00002) · [TEST-00086](nachweismatrix.md#TEST-00086) · [TEST-00102](nachweismatrix.md#TEST-00102) · [TEST-00119](nachweismatrix.md#TEST-00119) · [TEST-00129](nachweismatrix.md#TEST-00129) · [TEST-00155](nachweismatrix.md#TEST-00155)

<a id="SAFE-05"></a>

## SAFE-05 · Ausfall kritischer Messungen

[SAFE-05](gesamt.md#SAFE-05) · [`assess_safety`](../../../custom_components/thermotwin/safety_module.py#L54) · [`LocalControl.evaluate`](../../../custom_components/thermotwin/local_control.py#L248)

- direkt · [TEST-00083](nachweismatrix.md#TEST-00083) · [TEST-00153](nachweismatrix.md#TEST-00153) · [TEST-00154](nachweismatrix.md#TEST-00154) · [TEST-00155](nachweismatrix.md#TEST-00155) · [TEST-00156](nachweismatrix.md#TEST-00156)

<a id="SAFE-06"></a>

## SAFE-06 · Frostschutz innerhalb der Verriegelungen

[SAFE-06](gesamt.md#SAFE-06) · [`Sequencer._warn_frost`](../../../custom_components/thermotwin/actuation.py#L1314)

- direkt · [TEST-00123](nachweismatrix.md#TEST-00123)

<a id="SAFE-07"></a>

## SAFE-07 · Durchfluss bis zum bestätigten Pumpenstillstand

[SAFE-07](gesamt.md#SAFE-07) · [`Sequencer._stop`](../../../custom_components/thermotwin/actuation.py#L562) · [`Sequencer.confirmed_off`](../../../custom_components/thermotwin/actuation.py#L273) · [`Sequencer.request_standstill`](../../../custom_components/thermotwin/actuation.py#L696) · [`ThermoTwinPanel.updateController`](../../../custom_components/thermotwin/frontend/heating-panel.js#L2252)

- direkt · [TEST-00084](nachweismatrix.md#TEST-00084) · [TEST-00102](nachweismatrix.md#TEST-00102) · [TEST-00112](nachweismatrix.md#TEST-00112) · [TEST-00471](nachweismatrix.md#TEST-00471) · [TEST-00494](nachweismatrix.md#TEST-00494) · [TEST-00503](nachweismatrix.md#TEST-00503)
- extern · [CHECK-0016](nachweismatrix.md#CHECK-0016)

<a id="SAFE-08"></a>

## SAFE-08 · Ausfallstrategie für unbeaufsichtigte interne PWM

[SAFE-08](gesamt.md#SAFE-08) · [`LocalControl.probe_watchdog`](../../../custom_components/thermotwin/local_control.py#L295) · [`Sequencer.simulate_controller_outage`](../../../custom_components/thermotwin/actuation.py#L812) · [`VirtualActuatorAdapter.watchdog_cut`](../../../custom_components/thermotwin/actuation_adapter.py#L220)

- direkt · [TEST-00002](nachweismatrix.md#TEST-00002) · [TEST-00111](nachweismatrix.md#TEST-00111) · [TEST-00124](nachweismatrix.md#TEST-00124) · [TEST-00298](nachweismatrix.md#TEST-00298) · [TEST-00472](nachweismatrix.md#TEST-00472) · [TEST-00473](nachweismatrix.md#TEST-00473)
- extern · [CHECK-0016](nachweismatrix.md#CHECK-0016)

<a id="RUN-01"></a>

## RUN-01 · Sicherer Neustart der Ablaufsteuerung

[RUN-01](gesamt.md#RUN-01) · [`Sequencer.reconcile`](../../../custom_components/thermotwin/actuation.py#L625) · [`Sequencer.restore`](../../../custom_components/thermotwin/actuation.py#L1640) · [`Sequencer._choose`](../../../custom_components/thermotwin/actuation.py#L1036)

- CI · [CHECK-0005](nachweismatrix.md#CHECK-0005)
- direkt · [TEST-00101](nachweismatrix.md#TEST-00101) · [TEST-00111](nachweismatrix.md#TEST-00111) · [TEST-00198](nachweismatrix.md#TEST-00198) · [TEST-00427](nachweismatrix.md#TEST-00427) · [TEST-00474](nachweismatrix.md#TEST-00474) · [TEST-00494](nachweismatrix.md#TEST-00494)
- manuell · [CHECK-0015](nachweismatrix.md#CHECK-0015)

<a id="RUN-02"></a>

## RUN-02 · Annahmefrist und Ausführungslease

[RUN-02](gesamt.md#RUN-02) · [`Sequencer._plan_deadline`](../../../custom_components/thermotwin/actuation.py#L1015)

- direkt · [TEST-00100](nachweismatrix.md#TEST-00100) · [TEST-00117](nachweismatrix.md#TEST-00117) · [TEST-00119](nachweismatrix.md#TEST-00119) · [TEST-00284](nachweismatrix.md#TEST-00284) · [TEST-00643](nachweismatrix.md#TEST-00643) · [TEST-00644](nachweismatrix.md#TEST-00644) · [TEST-00660](nachweismatrix.md#TEST-00660)

<a id="RUN-03"></a>

## RUN-03 · Begrenzte Nominalregelung bei Rückfall

[RUN-03](gesamt.md#RUN-03) · [`RoomFallback.evaluate`](../../../custom_components/thermotwin/fallback.py#L112)

- direkt · [TEST-00115](nachweismatrix.md#TEST-00115) · [TEST-00139](nachweismatrix.md#TEST-00139) · [TEST-00140](nachweismatrix.md#TEST-00140) · [TEST-00142](nachweismatrix.md#TEST-00142) · [TEST-00143](nachweismatrix.md#TEST-00143) · [TEST-00157](nachweismatrix.md#TEST-00157)

<a id="RUN-04"></a>

## RUN-04 · Rückfall bei fehlender Raumtemperatur

[RUN-04](gesamt.md#RUN-04) · [`RoomFallback.evaluate`](../../../custom_components/thermotwin/fallback.py#L112)

- direkt · [TEST-00142](nachweismatrix.md#TEST-00142) · [TEST-00143](nachweismatrix.md#TEST-00143)

<a id="RUN-05"></a>

## RUN-05 · Teilweiser Ausfall optionaler Eingänge

[RUN-05](gesamt.md#RUN-05) · [`ThermalObserver._eligible_weather`](../../../custom_components/thermotwin/model_observer.py#L436)

- direkt · [TEST-00145](nachweismatrix.md#TEST-00145) · [TEST-00404](nachweismatrix.md#TEST-00404)

<a id="RUN-06"></a>

## RUN-06 · Protokollierte Zustandsübergänge

[RUN-06](gesamt.md#RUN-06) · [`Sequencer.snapshot`](../../../custom_components/thermotwin/actuation.py#L1537)

Keine eigene Prüfkante.

<a id="REQ-SAFE-0102"></a>

## REQ-SAFE-0102 · Protokollierte Zustandsübergänge

[REQ-SAFE-0102](gesamt.md#REQ-SAFE-0102) · [`Sequencer._change_state`](../../../custom_components/thermotwin/actuation.py#L331) · [`Sequencer.snapshot`](../../../custom_components/thermotwin/actuation.py#L1537) · [`Sequencer.set_fault`](../../../custom_components/thermotwin/actuation.py#L590) · [`Sequencer._start`](../../../custom_components/thermotwin/actuation.py#L1216) · [`Sequencer._record_reconcile`](../../../custom_components/thermotwin/actuation.py#L618)

- direkt · [TEST-00081](nachweismatrix.md#TEST-00081) · [TEST-00129](nachweismatrix.md#TEST-00129) · [TEST-00149](nachweismatrix.md#TEST-00149) · [TEST-00475](nachweismatrix.md#TEST-00475) · [TEST-00488](nachweismatrix.md#TEST-00488)

<a id="REQ-SAFE-0103"></a>

## REQ-SAFE-0103 · Semantik der Betriebszustände

[REQ-SAFE-0103](gesamt.md#REQ-SAFE-0103) · [`Sequencer.operating_state`](../../../custom_components/thermotwin/actuation.py#L277) · [`Sequencer.set_operating_state`](../../../custom_components/thermotwin/actuation.py#L667)

- direkt · [TEST-00081](nachweismatrix.md#TEST-00081) · [TEST-00113](nachweismatrix.md#TEST-00113) · [TEST-00122](nachweismatrix.md#TEST-00122) · [TEST-00149](nachweismatrix.md#TEST-00149) · [TEST-00284](nachweismatrix.md#TEST-00284) · [TEST-00643](nachweismatrix.md#TEST-00643)

<a id="NFR-02"></a>

## NFR-02 · Reaktion unter Nebenlast

[NFR-02](gesamt.md#NFR-02) · [`project_job`](../../../custom_components/thermotwin/project_data.py#L33) · [`run_worker`](../../../custom_components/thermotwin/compute/process.py#L12) · [`SimulationRuntime._priority_trip`](../../../custom_components/thermotwin/runtime.py#L456) · [`VirtualActuatorAdapter.request`](../../../custom_components/thermotwin/actuation_adapter.py#L90) · [`fit_candidate`](../../../custom_components/thermotwin/learning_evaluation.py#L188) · [`import_history`](../../../scripts/history_import.py#L157)

- direkt · [TEST-00077](nachweismatrix.md#TEST-00077) · [TEST-00080](nachweismatrix.md#TEST-00080) · [TEST-00082](nachweismatrix.md#TEST-00082) · [TEST-00093](nachweismatrix.md#TEST-00093) · [TEST-00380](nachweismatrix.md#TEST-00380) · [TEST-00479](nachweismatrix.md#TEST-00479)
- manuell · [CHECK-0018](nachweismatrix.md#CHECK-0018)
- thematisch · [TEST-00291](nachweismatrix.md#TEST-00291)

<a id="NFR-08"></a>

## NFR-08 · Getrennte Simulation und Realausführung

[NFR-08](gesamt.md#NFR-08) · Kein Symbol zugeordnet

- CI · [CHECK-0020](nachweismatrix.md#CHECK-0020)
- direkt · [TEST-00013](nachweismatrix.md#TEST-00013) · [TEST-00045](nachweismatrix.md#TEST-00045) · [TEST-00121](nachweismatrix.md#TEST-00121) · [TEST-00298](nachweismatrix.md#TEST-00298) · [TEST-00426](nachweismatrix.md#TEST-00426) · [TEST-00428](nachweismatrix.md#TEST-00428)
- thematisch · [TEST-00017](nachweismatrix.md#TEST-00017)

<a id="SYS-01"></a>

## SYS-01 · Anlagenneutrale Konfiguration

[SYS-01](gesamt.md#SYS-01) · [`Profile`](../../../custom_components/thermotwin/profiles.py#L124) · [`Pump`](../../../custom_components/thermotwin/profiles.py#L115)

Keine eigene Prüfkante.

<a id="REQ-SYS-0100"></a>

## REQ-SYS-0100 · Konfiguration statt fest eingebauter Anlagenstruktur

[REQ-SYS-0100](gesamt.md#REQ-SYS-0100) · [`Profile`](../../../custom_components/thermotwin/profiles.py#L124) · [`Pump`](../../../custom_components/thermotwin/profiles.py#L115)

- direkt · [TEST-00062](nachweismatrix.md#TEST-00062) · [TEST-00373](nachweismatrix.md#TEST-00373)
- thematisch · [TEST-00360](nachweismatrix.md#TEST-00360) · [TEST-00361](nachweismatrix.md#TEST-00361)

<a id="REQ-SYS-0101"></a>

## REQ-SYS-0101 · Versionierte Gebäudeparameter

[REQ-SYS-0101](gesamt.md#REQ-SYS-0101) · [`Profile.to_dict`](../../../custom_components/thermotwin/profiles.py#L136) · [`Profile.from_dict`](../../../custom_components/thermotwin/profiles.py#L140)

- direkt · [TEST-00062](nachweismatrix.md#TEST-00062) · [TEST-00642](nachweismatrix.md#TEST-00642)

<a id="SYS-02"></a>

## SYS-02 · Eigenständige Pumpengruppe

[SYS-02](gesamt.md#SYS-02) · [`Profile`](../../../custom_components/thermotwin/profiles.py#L124) · [`Pump`](../../../custom_components/thermotwin/profiles.py#L115)

- CI · [CHECK-0003](nachweismatrix.md#CHECK-0003)

<a id="SYS-03"></a>

## SYS-03 · Unterstützte Wärmeabgabe

[SYS-03](gesamt.md#SYS-03) · [`Profile`](../../../custom_components/thermotwin/profiles.py#L124) · [`Pump`](../../../custom_components/thermotwin/profiles.py#L115)

- direkt · [TEST-00363](nachweismatrix.md#TEST-00363) · [TEST-00364](nachweismatrix.md#TEST-00364) · [TEST-00365](nachweismatrix.md#TEST-00365) · [TEST-00366](nachweismatrix.md#TEST-00366)

<a id="SYS-04"></a>

## SYS-04 · Referenzlast und Kapazitätsprüfung

[SYS-04](gesamt.md#SYS-04) · [`Configuration.validate`](../../../custom_components/thermotwin/configuration.py#L142)

- direkt · [TEST-00059](nachweismatrix.md#TEST-00059)
- manuell · [CHECK-0018](nachweismatrix.md#CHECK-0018)

<a id="SYS-05"></a>

## SYS-05 · Thermische Mehrraumwirkung eines Kreises

[SYS-05](gesamt.md#SYS-05) · [`PipeSegment`](../../../custom_components/thermotwin/profiles.py#L87) · [`Circuit`](../../../custom_components/thermotwin/profiles.py#L93)

- direkt · [TEST-00019](nachweismatrix.md#TEST-00019) · [TEST-00054](nachweismatrix.md#TEST-00054)

<a id="SYS-06"></a>

## SYS-06 · Temperaturmessung pro Regelzone

[SYS-06](gesamt.md#SYS-06) · [`RoomFallback.evaluate`](../../../custom_components/thermotwin/fallback.py#L112)

- direkt · [TEST-00054](nachweismatrix.md#TEST-00054)

<a id="ARC-01"></a>

## ARC-01 · Getrennter Modellkern und Rechendienst

[ARC-01](gesamt.md#ARC-01) · [`ComputeServer`](../../../custom_components/thermotwin/compute/server.py#L20) · [`run_worker`](../../../custom_components/thermotwin/compute/process.py#L12) · [`stage`](../../../scripts/stage_compute_app.py#L10)

- CI · [CHECK-0011](nachweismatrix.md#CHECK-0011) · [CHECK-0012](nachweismatrix.md#CHECK-0012) · [CHECK-0022](nachweismatrix.md#CHECK-0022)
- direkt · [TEST-00285](nachweismatrix.md#TEST-00285) · [TEST-00286](nachweismatrix.md#TEST-00286) · [TEST-00287](nachweismatrix.md#TEST-00287) · [TEST-00288](nachweismatrix.md#TEST-00288)

<a id="ARC-02"></a>

## ARC-02 · Exklusive Befehlsausgabe und Planprüfung

[ARC-02](gesamt.md#ARC-02) · [`VirtualActuatorAdapter.claim`](../../../custom_components/thermotwin/actuation_adapter.py#L60) · [`Sequencer.submit_plan`](../../../custom_components/thermotwin/actuation.py#L950)

Keine eigene Prüfkante.

<a id="REQ-SYS-0102"></a>

## REQ-SYS-0102 · Aktorbefehle nur aus der Integration

[REQ-SYS-0102](gesamt.md#REQ-SYS-0102) · [`VirtualActuatorAdapter.claim`](../../../custom_components/thermotwin/actuation_adapter.py#L60) · [`Sequencer.submit_plan`](../../../custom_components/thermotwin/actuation.py#L950)

- direkt · [TEST-00266](nachweismatrix.md#TEST-00266) · [TEST-00285](nachweismatrix.md#TEST-00285)

<a id="REQ-SYS-0103"></a>

## REQ-SYS-0103 · Validierung jedes Stellplans

[REQ-SYS-0103](gesamt.md#REQ-SYS-0103) · [`Sequencer.submit_plan`](../../../custom_components/thermotwin/actuation.py#L950) · [`_Plan.parse`](../../../custom_components/thermotwin/actuation.py#L128)

- direkt · [TEST-00087](nachweismatrix.md#TEST-00087) · [TEST-00100](nachweismatrix.md#TEST-00100) · [TEST-00269](nachweismatrix.md#TEST-00269) · [TEST-00284](nachweismatrix.md#TEST-00284) · [TEST-00643](nachweismatrix.md#TEST-00643) · [TEST-00644](nachweismatrix.md#TEST-00644)

<a id="ARC-03"></a>

## ARC-03 · Ablösung der bisherigen Steuerung

[ARC-03](gesamt.md#ARC-03) · [`handover_checks`](../../../scripts/pilot_report.py#L108) · [`Simulation.control_action`](../../../custom_components/thermotwin/simulation.py#L485) · [`Sequencer._choose`](../../../custom_components/thermotwin/actuation.py#L1036)

- direkt · [TEST-00124](nachweismatrix.md#TEST-00124) · [TEST-00476](nachweismatrix.md#TEST-00476)
- extern · [CHECK-0016](nachweismatrix.md#CHECK-0016)

<a id="ARC-04"></a>

## ARC-04 · Geprüfte und exklusive Übernahme

[ARC-04](gesamt.md#ARC-04) · [`handover_checks`](../../../scripts/pilot_report.py#L108) · [`VirtualActuatorAdapter.claim`](../../../custom_components/thermotwin/actuation_adapter.py#L60) · [`Sequencer.qualify`](../../../custom_components/thermotwin/actuation.py#L1402) · [`Sequencer.set_operating_state`](../../../custom_components/thermotwin/actuation.py#L667) · [`ActuatorRegistry.claim`](../../../custom_components/thermotwin/actuator_registry.py#L21) · [`async_setup_entry`](../../../custom_components/thermotwin/__init__.py#L31)

- direkt · [TEST-00081](nachweismatrix.md#TEST-00081) · [TEST-00103](nachweismatrix.md#TEST-00103) · [TEST-00120](nachweismatrix.md#TEST-00120) · [TEST-00125](nachweismatrix.md#TEST-00125) · [TEST-00257](nachweismatrix.md#TEST-00257) · [TEST-00259](nachweismatrix.md#TEST-00259) · [TEST-00302](nachweismatrix.md#TEST-00302) · [TEST-00477](nachweismatrix.md#TEST-00477) · [TEST-00498](nachweismatrix.md#TEST-00498) · [TEST-00499](nachweismatrix.md#TEST-00499) · [TEST-00500](nachweismatrix.md#TEST-00500)
- extern · [CHECK-0016](nachweismatrix.md#CHECK-0016)

<a id="ARC-05"></a>

## ARC-05 · Konkurrierende Stellwertänderungen

[ARC-05](gesamt.md#ARC-05) · [`Sequencer.report_external_change`](../../../custom_components/thermotwin/actuation.py#L774)

- direkt · [TEST-00103](nachweismatrix.md#TEST-00103)

<a id="ARC-06"></a>

## ARC-06 · Autarker Betrieb mit lokalem Dienst

[ARC-06](gesamt.md#ARC-06) · [`execute`](../../../custom_components/thermotwin/compute/client.py#L70) · [`execute`](../../../custom_components/thermotwin/compute/operations.py#L19)

- CI · [CHECK-0013](nachweismatrix.md#CHECK-0013)
- direkt · [TEST-00288](nachweismatrix.md#TEST-00288)
- thematisch · [TEST-00290](nachweismatrix.md#TEST-00290)

<a id="CFG-01"></a>

## CFG-01 · Stabile IDs und Referenzen

[CFG-01](gesamt.md#CFG-01) · [`Configuration.from_dict`](../../../custom_components/thermotwin/configuration.py#L121) · [`LiveObserver._renamed`](../../../custom_components/thermotwin/observe_live.py#L713)

Keine eigene Prüfkante.

<a id="REQ-SYS-0104"></a>

## REQ-SYS-0104 · Identität bei Umbenennung

[REQ-SYS-0104](gesamt.md#REQ-SYS-0104) · [`Configuration.from_dict`](../../../custom_components/thermotwin/configuration.py#L121) · [`LiveObserver._renamed`](../../../custom_components/thermotwin/observe_live.py#L713)

- direkt · [TEST-00046](nachweismatrix.md#TEST-00046) · [TEST-00072](nachweismatrix.md#TEST-00072) · [TEST-00075](nachweismatrix.md#TEST-00075) · [TEST-00189](nachweismatrix.md#TEST-00189) · [TEST-00347](nachweismatrix.md#TEST-00347) · [TEST-00399](nachweismatrix.md#TEST-00399)

<a id="REQ-SYS-0105"></a>

## REQ-SYS-0105 · Validierte Referenzen und Aktorzuordnungen

[REQ-SYS-0105](gesamt.md#REQ-SYS-0105) · [`Configuration.validate`](../../../custom_components/thermotwin/configuration.py#L142) · [`Profile.validate`](../../../custom_components/thermotwin/profiles.py#L156)

- direkt · [TEST-00054](nachweismatrix.md#TEST-00054) · [TEST-00367](nachweismatrix.md#TEST-00367) · [TEST-00368](nachweismatrix.md#TEST-00368) · [TEST-00369](nachweismatrix.md#TEST-00369) · [TEST-00370](nachweismatrix.md#TEST-00370) · [TEST-00371](nachweismatrix.md#TEST-00371)

<a id="REQ-SYS-0106"></a>

## REQ-SYS-0106 · Topologieobjekte und Pflichtbeziehungen

[REQ-SYS-0106](gesamt.md#REQ-SYS-0106) · [`Configuration.from_dict`](../../../custom_components/thermotwin/configuration.py#L121) · [`Profile.validate`](../../../custom_components/thermotwin/profiles.py#L156)

- direkt · [TEST-00019](nachweismatrix.md#TEST-00019) · [TEST-00054](nachweismatrix.md#TEST-00054)

<a id="REQ-SYS-0107"></a>

## REQ-SYS-0107 · Hydraulik und Sensorbindungen im Schema

[REQ-SYS-0107](gesamt.md#REQ-SYS-0107) · [`Profile.from_dict`](../../../custom_components/thermotwin/profiles.py#L140) · [`Profile.validate`](../../../custom_components/thermotwin/profiles.py#L156)

- direkt · [TEST-00363](nachweismatrix.md#TEST-00363)

<a id="CFG-02"></a>

## CFG-02 · Gemeinsam geschaltete Heizkreise

[CFG-02](gesamt.md#CFG-02) · [`ValveGroup`](../../../custom_components/thermotwin/profiles.py#L105) · [`CircuitSettings`](../../../custom_components/thermotwin/configuration.py#L43)

- direkt · [TEST-00019](nachweismatrix.md#TEST-00019) · [TEST-00046](nachweismatrix.md#TEST-00046) · [TEST-00064](nachweismatrix.md#TEST-00064) · [TEST-00362](nachweismatrix.md#TEST-00362) · [TEST-00363](nachweismatrix.md#TEST-00363) · [TEST-00368](nachweismatrix.md#TEST-00368) · [TEST-00371](nachweismatrix.md#TEST-00371)

<a id="CFG-03"></a>

## CFG-03 · Rohrsensoren und gemeinsame Messquelle

[CFG-03](gesamt.md#CFG-03) · [`Sensor`](../../../custom_components/thermotwin/profiles.py#L72) · [`Circuit`](../../../custom_components/thermotwin/profiles.py#L93)

- direkt · [TEST-00363](nachweismatrix.md#TEST-00363)

<a id="CFG-04"></a>

## CFG-04 · Metadaten unsicherer Bauparameter

[CFG-04](gesamt.md#CFG-04) · [`Parameter`](../../../custom_components/thermotwin/profiles.py#L10)

- direkt · [TEST-00188](nachweismatrix.md#TEST-00188) · [TEST-00363](nachweismatrix.md#TEST-00363) · [TEST-00372](nachweismatrix.md#TEST-00372)

<a id="CFG-05"></a>

## CFG-05 · Komfortzielkonflikte gemeinsamer Zonen

[CFG-05](gesamt.md#CFG-05) · [`Zone`](../../../custom_components/thermotwin/profiles.py#L45) · [`ZoneSettings`](../../../custom_components/thermotwin/configuration.py#L22)

- direkt · [TEST-00047](nachweismatrix.md#TEST-00047) · [TEST-00363](nachweismatrix.md#TEST-00363)

<a id="PAR-01"></a>

## PAR-01 · Typisierte und versionierte Parameterprofile

[PAR-01](gesamt.md#PAR-01) · [`import_configuration`](../../../custom_components/thermotwin/planning_configuration.py#L197)

Keine eigene Prüfkante.

<a id="DEF-01"></a>

## DEF-01 · Parameterherkunft und Wertevorrang

[DEF-01](gesamt.md#DEF-01) · [`resolve_priors`](../../../custom_components/thermotwin/model_identification.py#L36)

- direkt · [TEST-00159](nachweismatrix.md#TEST-00159)

<a id="DEF-02"></a>

## DEF-02 · Gekennzeichnete Ventilersatzwerte

[DEF-02](gesamt.md#DEF-02) · [`ValveProfile`](../../../custom_components/thermotwin/actuation_profiles.py#L184)

- direkt · [TEST-00106](nachweismatrix.md#TEST-00106)

<a id="DEF-03"></a>

## DEF-03 · Ventilphysik unabhängig vom Startaufschub

[DEF-03](gesamt.md#DEF-03) · [`ValveProfile`](../../../custom_components/thermotwin/actuation_profiles.py#L184)

- direkt · [TEST-00098](nachweismatrix.md#TEST-00098)

<a id="DEF-04"></a>

## DEF-04 · Funktionsbezogene Behandlung fehlender Parameter

[DEF-04](gesamt.md#DEF-04) · [`modeled_input`](../../../custom_components/thermotwin/energy.py#L60)

- direkt · [TEST-00145](nachweismatrix.md#TEST-00145) · [TEST-00265](nachweismatrix.md#TEST-00265) · [TEST-00404](nachweismatrix.md#TEST-00404)

<a id="DEF-05"></a>

## DEF-05 · Wertebereiche und explizite Null

[DEF-05](gesamt.md#DEF-05) · [`Configuration.validate`](../../../custom_components/thermotwin/configuration.py#L142)

- direkt · [TEST-00022](nachweismatrix.md#TEST-00022) · [TEST-00114](nachweismatrix.md#TEST-00114) · [TEST-00190](nachweismatrix.md#TEST-00190) · [TEST-00210](nachweismatrix.md#TEST-00210) · [TEST-00372](nachweismatrix.md#TEST-00372) · [TEST-00375](nachweismatrix.md#TEST-00375) · [TEST-00376](nachweismatrix.md#TEST-00376) · [TEST-00397](nachweismatrix.md#TEST-00397) · [TEST-00417](nachweismatrix.md#TEST-00417)
- thematisch · [TEST-00374](nachweismatrix.md#TEST-00374)

<a id="DEF-06"></a>

## DEF-06 · Atomare und revisionsfähige Profile

[DEF-06](gesamt.md#DEF-06) · [`PlanningService.change`](../../../custom_components/thermotwin/planner_service.py#L76)

- direkt · [TEST-00014](nachweismatrix.md#TEST-00014) · [TEST-00114](nachweismatrix.md#TEST-00114) · [TEST-00133](nachweismatrix.md#TEST-00133) · [TEST-00186](nachweismatrix.md#TEST-00186)

<a id="ADR-0001"></a>

## ADR-0001 · Betriebsarten getrennt starten

[ADR-0001](gesamt.md#ADR-0001) · [`async_setup_entry`](../../../custom_components/thermotwin/__init__.py#L31) · [`Sequencer.submit_plan`](../../../custom_components/thermotwin/actuation.py#L950) · [`_Plan.parse`](../../../custom_components/thermotwin/actuation.py#L128) · [`VirtualActuatorAdapter.claim`](../../../custom_components/thermotwin/actuation_adapter.py#L60) · [`SimulationConfigFlow.async_step_reconfigure`](../../../custom_components/thermotwin/config_flow.py#L31) · [`ThermoTwinPanel.refresh`](../../../custom_components/thermotwin/frontend/heating-panel.js#L913) · [`replay_observer`](../../../custom_components/thermotwin/model_observer_replay.py#L270) · [`LiveObserver.async_start`](../../../custom_components/thermotwin/observe_live.py#L145) · [`HeatingPanel.detach`](../../../custom_components/thermotwin/panel.py#L84) · [`HeatingPanel.retain_route`](../../../custom_components/thermotwin/panel.py#L73) · [`handle_message`](../../../custom_components/thermotwin/panel.py#L151)

- direkt · [TEST-00005](nachweismatrix.md#TEST-00005) · [TEST-00008](nachweismatrix.md#TEST-00008) · [TEST-00009](nachweismatrix.md#TEST-00009) · [TEST-00012](nachweismatrix.md#TEST-00012) · [TEST-00069](nachweismatrix.md#TEST-00069) · [TEST-00087](nachweismatrix.md#TEST-00087) · [TEST-00100](nachweismatrix.md#TEST-00100) · [TEST-00113](nachweismatrix.md#TEST-00113) · [TEST-00196](nachweismatrix.md#TEST-00196) · [TEST-00201](nachweismatrix.md#TEST-00201) · [TEST-00266](nachweismatrix.md#TEST-00266) · [TEST-00269](nachweismatrix.md#TEST-00269) · [TEST-00284](nachweismatrix.md#TEST-00284) · [TEST-00285](nachweismatrix.md#TEST-00285) · [TEST-00326](nachweismatrix.md#TEST-00326) · [TEST-00358](nachweismatrix.md#TEST-00358) · [TEST-00637](nachweismatrix.md#TEST-00637) · [TEST-00638](nachweismatrix.md#TEST-00638) · [TEST-00643](nachweismatrix.md#TEST-00643) · [TEST-00644](nachweismatrix.md#TEST-00644) · [TEST-00795](nachweismatrix.md#TEST-00795) · [TEST-00796](nachweismatrix.md#TEST-00796)
- thematisch · [TEST-00010](nachweismatrix.md#TEST-00010) · [TEST-00011](nachweismatrix.md#TEST-00011) · [TEST-00797](nachweismatrix.md#TEST-00797) · [TEST-00798](nachweismatrix.md#TEST-00798)

<a id="ADR-0002"></a>

## ADR-0002 · Recorder-Nachweis je Messbindung

[ADR-0002](gesamt.md#ADR-0002) · [`ThermoTwinPanel.saveObservationBinding`](../../../custom_components/thermotwin/frontend/heating-panel.js#L1820) · [`ThermoTwinPanel.updateObservation`](../../../custom_components/thermotwin/frontend/heating-panel.js#L1713) · [`ThermoTwinRoomForecastCard.render`](../../../custom_components/thermotwin/frontend/room-forecast-card.js#L1212) · [`LiveObserver._check_recorder_storage`](../../../custom_components/thermotwin/observe_live.py#L361) · [`LiveObserver._sample`](../../../custom_components/thermotwin/observe_live.py#L874) · [`LiveObserver.async_bind`](../../../custom_components/thermotwin/observe_live.py#L263) · [`LiveObserver.async_room_forecast`](../../../custom_components/thermotwin/observe_live.py#L599) · [`LiveBuffer.append`](../../../custom_components/thermotwin/observe_live_buffer.py#L30) · [`_freshness`](../../../custom_components/thermotwin/observe_quality.py#L744) · [`_pipe_relevance`](../../../custom_components/thermotwin/observe_quality.py#L914) · [`RecorderHistory.async_probe`](../../../custom_components/thermotwin/recorder_history.py#L202) · [`RecorderHistory.async_read`](../../../custom_components/thermotwin/recorder_history.py#L252) · [`_prepend_cached_events`](../../../custom_components/thermotwin/recorder_history.py#L533) · [`merge`](../../../custom_components/thermotwin/recorder_merge.py#L236) · [`tick`](../../../custom_components/thermotwin/room_forecast.py#L345)

- direkt · [TEST-00354](nachweismatrix.md#TEST-00354) · [TEST-00356](nachweismatrix.md#TEST-00356) · [TEST-00357](nachweismatrix.md#TEST-00357) · [TEST-00358](nachweismatrix.md#TEST-00358) · [TEST-00359](nachweismatrix.md#TEST-00359) · [TEST-00381](nachweismatrix.md#TEST-00381) · [TEST-00627](nachweismatrix.md#TEST-00627) · [TEST-00628](nachweismatrix.md#TEST-00628) · [TEST-00629](nachweismatrix.md#TEST-00629) · [TEST-00630](nachweismatrix.md#TEST-00630) · [TEST-00631](nachweismatrix.md#TEST-00631) · [TEST-00632](nachweismatrix.md#TEST-00632) · [TEST-00633](nachweismatrix.md#TEST-00633) · [TEST-00634](nachweismatrix.md#TEST-00634) · [TEST-00635](nachweismatrix.md#TEST-00635) · [TEST-00636](nachweismatrix.md#TEST-00636) · [TEST-00638](nachweismatrix.md#TEST-00638) · [TEST-00863](nachweismatrix.md#TEST-00863) · [TEST-00870](nachweismatrix.md#TEST-00870) · [TEST-00871](nachweismatrix.md#TEST-00871) · [TEST-00872](nachweismatrix.md#TEST-00872) · [TEST-00873](nachweismatrix.md#TEST-00873)
- thematisch · [TEST-00379](nachweismatrix.md#TEST-00379) · [TEST-00386](nachweismatrix.md#TEST-00386) · [TEST-00645](nachweismatrix.md#TEST-00645) · [TEST-01025](nachweismatrix.md#TEST-01025) · [TEST-01026](nachweismatrix.md#TEST-01026) · [TEST-01027](nachweismatrix.md#TEST-01027) · [TEST-01028](nachweismatrix.md#TEST-01028) · [TEST-01029](nachweismatrix.md#TEST-01029) · [TEST-01030](nachweismatrix.md#TEST-01030) · [TEST-01031](nachweismatrix.md#TEST-01031) · [TEST-01032](nachweismatrix.md#TEST-01032) · [TEST-01033](nachweismatrix.md#TEST-01033) · [TEST-01034](nachweismatrix.md#TEST-01034) · [TEST-01035](nachweismatrix.md#TEST-01035) · [TEST-01036](nachweismatrix.md#TEST-01036) · [TEST-01037](nachweismatrix.md#TEST-01037) · [TEST-01038](nachweismatrix.md#TEST-01038) · [TEST-01039](nachweismatrix.md#TEST-01039) · [TEST-01040](nachweismatrix.md#TEST-01040) · [TEST-01041](nachweismatrix.md#TEST-01041) · [TEST-01042](nachweismatrix.md#TEST-01042)

<a id="ADR-0003"></a>

## ADR-0003 · Prognose und Bestätigung trennen

[ADR-0003](gesamt.md#ADR-0003) · [`InstallationDialog.selection`](../../../custom_components/thermotwin/frontend/installation-dialog.js#L308) · [`ThermoTwinRoomForecastCard.renderAiringScenario`](../../../custom_components/thermotwin/frontend/room-forecast-card.js#L1493) · [`ThermoTwinRoomForecastCard.renderCurveSelection`](../../../custom_components/thermotwin/frontend/room-forecast-card.js#L1850) · [`ThermoTwinRoomForecastCard.renderHistory`](../../../custom_components/thermotwin/frontend/room-forecast-card.js#L2819) · [`ThermoTwinRoomForecastCard.renderLegacy`](../../../custom_components/thermotwin/frontend/room-forecast-card.js#L2832) · [`ThermoTwinRoomForecastCard.renderTemperatureCurve`](../../../custom_components/thermotwin/frontend/room-forecast-card.js#L1605) · [`ThermoTwinRoomForecastCard.renderZone`](../../../custom_components/thermotwin/frontend/room-forecast-card.js#L1351) · [`ModelForecast`](../../../custom_components/thermotwin/model_archive.py#L20) · [`LiveObserver._reconcile_room_forecasts`](../../../custom_components/thermotwin/observe_live.py#L331) · [`ObserveStore.initialize_room_forecasts`](../../../custom_components/thermotwin/observe_store.py#L312) · [`ObserveStore.room_forecast_rows`](../../../custom_components/thermotwin/observe_store.py#L442) · [`ObserveStore.save_room_forecast_tick`](../../../custom_components/thermotwin/observe_store.py#L471) · [`RecorderHistory.async_read_settlement`](../../../custom_components/thermotwin/recorder_history.py#L347) · [`merge`](../../../custom_components/thermotwin/recorder_merge.py#L236) · [`recommend`](../../../custom_components/thermotwin/room_air_advice.py#L40) · [`sensors`](../../../custom_components/thermotwin/room_air_advice.py#L124) · [`identify`](../../../custom_components/thermotwin/room_air_balance.py#L28) · [`opening`](../../../custom_components/thermotwin/room_air_balance.py#L51) · [`project`](../../../custom_components/thermotwin/room_air_balance.py#L18) · [`learn`](../../../custom_components/thermotwin/room_air_exchange.py#L177) · [`predict`](../../../custom_components/thermotwin/room_air_exchange.py#L238) · [`learn`](../../../custom_components/thermotwin/room_air_recovery.py#L26) · [`speed`](../../../custom_components/thermotwin/room_air_wind.py#L8) · [`project`](../../../custom_components/thermotwin/room_balance.py#L111) · [`step`](../../../custom_components/thermotwin/room_balance.py#L35) · [`supply_history`](../../../custom_components/thermotwin/room_balance.py#L78) · [`_evaluate`](../../../custom_components/thermotwin/room_forecast.py#L1053) · [`report`](../../../custom_components/thermotwin/room_forecast.py#L1333) · [`settle_room_forecasts`](../../../custom_components/thermotwin/room_forecast.py#L374) · [`tick`](../../../custom_components/thermotwin/room_forecast.py#L345) · [`validate_profile`](../../../custom_components/thermotwin/room_forecast.py#L49) · [`collect`](../../../custom_components/thermotwin/room_habits.py#L257) · [`predict`](../../../custom_components/thermotwin/room_habits.py#L588) · [`train`](../../../custom_components/thermotwin/room_habits.py#L488) · [`describe`](../../../custom_components/thermotwin/room_habits_context.py#L26) · [`Habits.schedule`](../../../custom_components/thermotwin/room_habits_live.py#L114) · [`blend`](../../../custom_components/thermotwin/room_habits_tree.py#L92) · [`fit`](../../../custom_components/thermotwin/room_habits_tree.py#L68) · [`group_flows`](../../../custom_components/thermotwin/room_joint_plan.py#L21) · [`timeline`](../../../custom_components/thermotwin/room_outlook.py#L58) · [`heat_phase`](../../../custom_components/thermotwin/room_phases.py#L10) · [`validate_v2`](../../../custom_components/thermotwin/room_profile.py#L228) · [`heat_inputs`](../../../custom_components/thermotwin/room_thermal.py#L25) · [`return_history`](../../../custom_components/thermotwin/room_transfer.py#L103) · [`step`](../../../custom_components/thermotwin/room_transfer.py#L40) · [`validate`](../../../custom_components/thermotwin/room_transfer.py#L12)

- CI · [CHECK-0006](nachweismatrix.md#CHECK-0006) · [CHECK-0021](nachweismatrix.md#CHECK-0021) · [CHECK-0023](nachweismatrix.md#CHECK-0023)
- direkt · [TEST-00003](nachweismatrix.md#TEST-00003) · [TEST-00024](nachweismatrix.md#TEST-00024) · [TEST-00026](nachweismatrix.md#TEST-00026) · [TEST-00076](nachweismatrix.md#TEST-00076) · [TEST-00088](nachweismatrix.md#TEST-00088) · [TEST-00089](nachweismatrix.md#TEST-00089) · [TEST-00090](nachweismatrix.md#TEST-00090) · [TEST-00091](nachweismatrix.md#TEST-00091) · [TEST-00163](nachweismatrix.md#TEST-00163) · [TEST-00164](nachweismatrix.md#TEST-00164) · [TEST-00166](nachweismatrix.md#TEST-00166) · [TEST-00168](nachweismatrix.md#TEST-00168) · [TEST-00184](nachweismatrix.md#TEST-00184) · [TEST-00201](nachweismatrix.md#TEST-00201) · [TEST-00354](nachweismatrix.md#TEST-00354) · [TEST-00356](nachweismatrix.md#TEST-00356) · [TEST-00358](nachweismatrix.md#TEST-00358) · [TEST-00382](nachweismatrix.md#TEST-00382) · [TEST-00385](nachweismatrix.md#TEST-00385) · [TEST-00394](nachweismatrix.md#TEST-00394) · [TEST-00395](nachweismatrix.md#TEST-00395) · [TEST-00398](nachweismatrix.md#TEST-00398) · [TEST-00399](nachweismatrix.md#TEST-00399) · [TEST-00400](nachweismatrix.md#TEST-00400) · [TEST-00401](nachweismatrix.md#TEST-00401) · [TEST-00863](nachweismatrix.md#TEST-00863) · [TEST-00864](nachweismatrix.md#TEST-00864) · [TEST-00865](nachweismatrix.md#TEST-00865) · [TEST-00866](nachweismatrix.md#TEST-00866) · [TEST-00867](nachweismatrix.md#TEST-00867) · [TEST-00868](nachweismatrix.md#TEST-00868) · [TEST-00869](nachweismatrix.md#TEST-00869) · [TEST-00870](nachweismatrix.md#TEST-00870) · [TEST-00871](nachweismatrix.md#TEST-00871) · [TEST-00872](nachweismatrix.md#TEST-00872) · [TEST-00873](nachweismatrix.md#TEST-00873) · [TEST-00874](nachweismatrix.md#TEST-00874) · [TEST-00875](nachweismatrix.md#TEST-00875) · [TEST-00876](nachweismatrix.md#TEST-00876) · [TEST-00877](nachweismatrix.md#TEST-00877) · [TEST-00878](nachweismatrix.md#TEST-00878) · [TEST-00879](nachweismatrix.md#TEST-00879) · [TEST-00880](nachweismatrix.md#TEST-00880) · [TEST-00881](nachweismatrix.md#TEST-00881) · [TEST-00882](nachweismatrix.md#TEST-00882) · [TEST-00883](nachweismatrix.md#TEST-00883) · [TEST-00884](nachweismatrix.md#TEST-00884) · [TEST-00885](nachweismatrix.md#TEST-00885) · [TEST-00886](nachweismatrix.md#TEST-00886) · [TEST-00887](nachweismatrix.md#TEST-00887) · [TEST-00888](nachweismatrix.md#TEST-00888) · [TEST-00889](nachweismatrix.md#TEST-00889) · [TEST-00890](nachweismatrix.md#TEST-00890) · [TEST-00891](nachweismatrix.md#TEST-00891)
- thematisch · [TEST-00386](nachweismatrix.md#TEST-00386) · [TEST-00388](nachweismatrix.md#TEST-00388) · [TEST-00391](nachweismatrix.md#TEST-00391) · [TEST-00396](nachweismatrix.md#TEST-00396) · [TEST-00405](nachweismatrix.md#TEST-00405) · [TEST-00406](nachweismatrix.md#TEST-00406) · [TEST-00512](nachweismatrix.md#TEST-00512) · [TEST-00513](nachweismatrix.md#TEST-00513) · [TEST-00514](nachweismatrix.md#TEST-00514) · [TEST-00515](nachweismatrix.md#TEST-00515) · [TEST-00991](nachweismatrix.md#TEST-00991) · [TEST-00992](nachweismatrix.md#TEST-00992) · [TEST-00993](nachweismatrix.md#TEST-00993) · [TEST-00994](nachweismatrix.md#TEST-00994) · [TEST-00995](nachweismatrix.md#TEST-00995) · [TEST-00996](nachweismatrix.md#TEST-00996) · [TEST-00997](nachweismatrix.md#TEST-00997) · [TEST-00998](nachweismatrix.md#TEST-00998) · [TEST-00999](nachweismatrix.md#TEST-00999) · [TEST-01000](nachweismatrix.md#TEST-01000) · [TEST-01001](nachweismatrix.md#TEST-01001) · [TEST-01002](nachweismatrix.md#TEST-01002) · [TEST-01003](nachweismatrix.md#TEST-01003) · [TEST-01008](nachweismatrix.md#TEST-01008) · [TEST-01009](nachweismatrix.md#TEST-01009) · [TEST-01010](nachweismatrix.md#TEST-01010) · [TEST-01011](nachweismatrix.md#TEST-01011) · [TEST-01014](nachweismatrix.md#TEST-01014) · [TEST-01015](nachweismatrix.md#TEST-01015) · [TEST-01016](nachweismatrix.md#TEST-01016) · [TEST-01017](nachweismatrix.md#TEST-01017) · [TEST-01018](nachweismatrix.md#TEST-01018) · [TEST-01019](nachweismatrix.md#TEST-01019) · [TEST-01020](nachweismatrix.md#TEST-01020) · [TEST-01022](nachweismatrix.md#TEST-01022) · [TEST-01023](nachweismatrix.md#TEST-01023) · [TEST-01024](nachweismatrix.md#TEST-01024) · [TEST-01025](nachweismatrix.md#TEST-01025) · [TEST-01026](nachweismatrix.md#TEST-01026) · [TEST-01027](nachweismatrix.md#TEST-01027) · [TEST-01028](nachweismatrix.md#TEST-01028) · [TEST-01029](nachweismatrix.md#TEST-01029) · [TEST-01030](nachweismatrix.md#TEST-01030) · [TEST-01031](nachweismatrix.md#TEST-01031) · [TEST-01032](nachweismatrix.md#TEST-01032) · [TEST-01033](nachweismatrix.md#TEST-01033) · [TEST-01034](nachweismatrix.md#TEST-01034) · [TEST-01035](nachweismatrix.md#TEST-01035) · [TEST-01036](nachweismatrix.md#TEST-01036) · [TEST-01037](nachweismatrix.md#TEST-01037) · [TEST-01038](nachweismatrix.md#TEST-01038) · [TEST-01039](nachweismatrix.md#TEST-01039) · [TEST-01040](nachweismatrix.md#TEST-01040) · [TEST-01041](nachweismatrix.md#TEST-01041) · [TEST-01042](nachweismatrix.md#TEST-01042)

<a id="ADR-0004"></a>

## ADR-0004 · Bedingte Lüftungsverluste

[ADR-0004](gesamt.md#ADR-0004) · [`ventilation_budget`](../../../custom_components/thermotwin/anticipation_budget.py#L76) · [`predict_ventilation`](../../../custom_components/thermotwin/room_ventilation.py#L117)

- direkt · [TEST-00009](nachweismatrix.md#TEST-00009) · [TEST-00026](nachweismatrix.md#TEST-00026) · [TEST-00254](nachweismatrix.md#TEST-00254) · [TEST-00353](nachweismatrix.md#TEST-00353) · [TEST-00389](nachweismatrix.md#TEST-00389) · [TEST-00401](nachweismatrix.md#TEST-00401) · [TEST-00403](nachweismatrix.md#TEST-00403) · [TEST-00410](nachweismatrix.md#TEST-00410) · [TEST-00411](nachweismatrix.md#TEST-00411) · [TEST-00412](nachweismatrix.md#TEST-00412) · [TEST-00413](nachweismatrix.md#TEST-00413) · [TEST-00414](nachweismatrix.md#TEST-00414) · [TEST-00415](nachweismatrix.md#TEST-00415) · [TEST-00416](nachweismatrix.md#TEST-00416) · [TEST-00418](nachweismatrix.md#TEST-00418)
- thematisch · [TEST-00513](nachweismatrix.md#TEST-00513)

<a id="ADR-0005"></a>

## ADR-0005 · Versionsgebundene Ressourcen

[ADR-0005](gesamt.md#ADR-0005) · [`SimulationConfigFlow.async_step_user`](../../../custom_components/thermotwin/config_flow.py#L84) · [`ThermoTwinPanel.topology`](../../../custom_components/thermotwin/frontend/heating-panel.js#L3306) · [`HeatingPanel.async_register`](../../../custom_components/thermotwin/panel.py#L40)

- CI · [CHECK-0002](nachweismatrix.md#CHECK-0002)
- direkt · [TEST-00025](nachweismatrix.md#TEST-00025) · [TEST-00061](nachweismatrix.md#TEST-00061) · [TEST-00064](nachweismatrix.md#TEST-00064)
- manuell · [CHECK-0014](nachweismatrix.md#CHECK-0014)
- thematisch · [TEST-00662](nachweismatrix.md#TEST-00662)

<a id="ADR-0006"></a>

## ADR-0006 · Lokale Ablaufverantwortung

[ADR-0006](gesamt.md#ADR-0006) · [`Sequencer.step`](../../../custom_components/thermotwin/actuation.py#L1320) · [`Sequencer.submit_plan`](../../../custom_components/thermotwin/actuation.py#L950) · [`_Plan.parse`](../../../custom_components/thermotwin/actuation.py#L128) · [`VirtualActuatorAdapter.claim`](../../../custom_components/thermotwin/actuation_adapter.py#L60) · [`execute`](../../../custom_components/thermotwin/compute/client.py#L70) · [`execute`](../../../custom_components/thermotwin/compute/operations.py#L19) · [`run_worker`](../../../custom_components/thermotwin/compute/process.py#L12) · [`ComputeHandler._authorize`](../../../custom_components/thermotwin/compute/server.py#L120) · [`ComputeServer`](../../../custom_components/thermotwin/compute/server.py#L20) · [`stage`](../../../scripts/stage_compute_app.py#L10)

- CI · [CHECK-0011](nachweismatrix.md#CHECK-0011) · [CHECK-0012](nachweismatrix.md#CHECK-0012) · [CHECK-0013](nachweismatrix.md#CHECK-0013) · [CHECK-0022](nachweismatrix.md#CHECK-0022)
- direkt · [TEST-00087](nachweismatrix.md#TEST-00087) · [TEST-00092](nachweismatrix.md#TEST-00092) · [TEST-00100](nachweismatrix.md#TEST-00100) · [TEST-00266](nachweismatrix.md#TEST-00266) · [TEST-00269](nachweismatrix.md#TEST-00269) · [TEST-00284](nachweismatrix.md#TEST-00284) · [TEST-00285](nachweismatrix.md#TEST-00285) · [TEST-00286](nachweismatrix.md#TEST-00286) · [TEST-00287](nachweismatrix.md#TEST-00287) · [TEST-00288](nachweismatrix.md#TEST-00288) · [TEST-00643](nachweismatrix.md#TEST-00643) · [TEST-00644](nachweismatrix.md#TEST-00644)
- thematisch · [TEST-00290](nachweismatrix.md#TEST-00290)

<a id="ADR-0007"></a>

## ADR-0007 · Komfortband relativ speichern

[ADR-0007](gesamt.md#ADR-0007) · [`Configuration.validate`](../../../custom_components/thermotwin/configuration.py#L142) · [`ProgramPoint`](../../../custom_components/thermotwin/configuration.py#L53) · [`Band`](../../../custom_components/thermotwin/targets.py#L25)

- direkt · [TEST-00059](nachweismatrix.md#TEST-00059) · [TEST-00067](nachweismatrix.md#TEST-00067)

<a id="ADR-0008"></a>

## ADR-0008 · Virtuelle Freigabe und Anlagenverantwortung

[ADR-0008](gesamt.md#ADR-0008) · [`async_setup_entry`](../../../custom_components/thermotwin/__init__.py#L31) · [`Sequencer.qualify`](../../../custom_components/thermotwin/actuation.py#L1402) · [`Sequencer.set_operating_state`](../../../custom_components/thermotwin/actuation.py#L667) · [`Sequencer.simulate_controller_outage`](../../../custom_components/thermotwin/actuation.py#L812) · [`VirtualActuatorAdapter.claim`](../../../custom_components/thermotwin/actuation_adapter.py#L60) · [`VirtualActuatorAdapter.watchdog_cut`](../../../custom_components/thermotwin/actuation_adapter.py#L220) · [`ActuatorRegistry.claim`](../../../custom_components/thermotwin/actuator_registry.py#L21) · [`LocalControl.probe_watchdog`](../../../custom_components/thermotwin/local_control.py#L295) · [`assess_safety`](../../../custom_components/thermotwin/safety_module.py#L54) · [`validate_safety_profile`](../../../custom_components/thermotwin/safety_module.py#L34) · [`Simulation.control_action`](../../../custom_components/thermotwin/simulation.py#L485) · [`outage_trial`](../../../custom_components/thermotwin/virtual_handover.py#L41) · [`prepare_handover`](../../../custom_components/thermotwin/virtual_handover.py#L59) · [`verify_bindings`](../../../custom_components/thermotwin/virtual_handover.py#L7) · [`evaluate_site`](../../../scripts/pilot_report.py#L157) · [`handover_checks`](../../../scripts/pilot_report.py#L108)

- CI · [CHECK-0009](nachweismatrix.md#CHECK-0009)
- direkt · [TEST-00002](nachweismatrix.md#TEST-00002) · [TEST-00081](nachweismatrix.md#TEST-00081) · [TEST-00103](nachweismatrix.md#TEST-00103) · [TEST-00111](nachweismatrix.md#TEST-00111) · [TEST-00120](nachweismatrix.md#TEST-00120) · [TEST-00124](nachweismatrix.md#TEST-00124) · [TEST-00125](nachweismatrix.md#TEST-00125) · [TEST-00149](nachweismatrix.md#TEST-00149) · [TEST-00150](nachweismatrix.md#TEST-00150) · [TEST-00151](nachweismatrix.md#TEST-00151) · [TEST-00257](nachweismatrix.md#TEST-00257) · [TEST-00259](nachweismatrix.md#TEST-00259) · [TEST-00298](nachweismatrix.md#TEST-00298) · [TEST-00300](nachweismatrix.md#TEST-00300) · [TEST-00301](nachweismatrix.md#TEST-00301) · [TEST-00302](nachweismatrix.md#TEST-00302) · [TEST-00470](nachweismatrix.md#TEST-00470) · [TEST-00472](nachweismatrix.md#TEST-00472) · [TEST-00473](nachweismatrix.md#TEST-00473) · [TEST-00477](nachweismatrix.md#TEST-00477) · [TEST-00478](nachweismatrix.md#TEST-00478) · [TEST-00498](nachweismatrix.md#TEST-00498) · [TEST-00499](nachweismatrix.md#TEST-00499) · [TEST-00500](nachweismatrix.md#TEST-00500) · [TEST-00501](nachweismatrix.md#TEST-00501) · [TEST-00502](nachweismatrix.md#TEST-00502) · [TEST-00659](nachweismatrix.md#TEST-00659)
- extern · [CHECK-0016](nachweismatrix.md#CHECK-0016)

<a id="ADR-0009"></a>

## ADR-0009 · Vorläufiges Modell im Schnellstart

[ADR-0009](gesamt.md#ADR-0009) · [`InstallationDialog.createDraft`](../../../custom_components/thermotwin/frontend/installation-dialog.js#L183) · [`InstallationDialog.draftFields`](../../../custom_components/thermotwin/frontend/installation-dialog.js#L365) · [`InstallationDialog.review`](../../../custom_components/thermotwin/frontend/installation-dialog.js#L629) · [`InstallationDialog.selection`](../../../custom_components/thermotwin/frontend/installation-dialog.js#L308) · [`InstallationDialog.starter`](../../../custom_components/thermotwin/frontend/installation-dialog.js#L457) · [`ThermoTwinRoomForecastCard.renderZone`](../../../custom_components/thermotwin/frontend/room-forecast-card.js#L1351) · [`Installation._begin`](../../../custom_components/thermotwin/installation.py#L321) · [`Installation._publish`](../../../custom_components/thermotwin/installation.py#L373) · [`Installation._verify_upgrade`](../../../custom_components/thermotwin/installation.py#L360) · [`Installation.async_request`](../../../custom_components/thermotwin/installation.py#L460) · [`InstallationHistory.async_block`](../../../custom_components/thermotwin/installation_history.py#L204) · [`_project`](../../../custom_components/thermotwin/installation_history.py#L382) · [`prepare_sources`](../../../custom_components/thermotwin/installation_profile.py#L161) · [`proposal`](../../../custom_components/thermotwin/installation_profile.py#L37) · [`LiveObserver._room_forecast_hour`](../../../custom_components/thermotwin/observe_live.py#L560) · [`StarterLearning._run`](../../../custom_components/thermotwin/starter_learning.py#L114) · [`StarterLearning.schedule`](../../../custom_components/thermotwin/starter_learning.py#L99) · [`StarterLearning.snapshot`](../../../custom_components/thermotwin/starter_learning.py#L156) · [`StarterLearning.view`](../../../custom_components/thermotwin/starter_learning.py#L161) · [`current`](../../../custom_components/thermotwin/starter_learning.py#L21) · [`demand`](../../../custom_components/thermotwin/starter_learning.py#L42) · [`forecasts`](../../../custom_components/thermotwin/starter_learning.py#L178) · [`_episode`](../../../custom_components/thermotwin/starter_model.py#L82) · [`_model`](../../../custom_components/thermotwin/starter_model.py#L114) · [`_observation`](../../../custom_components/thermotwin/starter_model.py#L35) · [`fit`](../../../custom_components/thermotwin/starter_model.py#L157) · [`initial`](../../../custom_components/thermotwin/starter_model.py#L152) · [`predict`](../../../custom_components/thermotwin/starter_model.py#L201)

- direkt · [TEST-00799](nachweismatrix.md#TEST-00799) · [TEST-00800](nachweismatrix.md#TEST-00800) · [TEST-00801](nachweismatrix.md#TEST-00801) · [TEST-00802](nachweismatrix.md#TEST-00802) · [TEST-00803](nachweismatrix.md#TEST-00803) · [TEST-00804](nachweismatrix.md#TEST-00804) · [TEST-00805](nachweismatrix.md#TEST-00805) · [TEST-00806](nachweismatrix.md#TEST-00806) · [TEST-00807](nachweismatrix.md#TEST-00807) · [TEST-00808](nachweismatrix.md#TEST-00808) · [TEST-00809](nachweismatrix.md#TEST-00809) · [TEST-00838](nachweismatrix.md#TEST-00838) · [TEST-00839](nachweismatrix.md#TEST-00839) · [TEST-00854](nachweismatrix.md#TEST-00854) · [TEST-00855](nachweismatrix.md#TEST-00855) · [TEST-00858](nachweismatrix.md#TEST-00858) · [TEST-00859](nachweismatrix.md#TEST-00859)

<a id="ADR-0010"></a>

## ADR-0010 · Betreuten Einzelauftrag von OBSERVE trennen

[ADR-0010](gesamt.md#ADR-0010) · [`async_setup_entry`](../../../custom_components/thermotwin/__init__.py#L31) · [`SimulationConfigFlow.async_step_pilot`](../../../custom_components/thermotwin/config_flow.py#L61) · [`SimulationConfigFlow.async_step_reconfigure`](../../../custom_components/thermotwin/config_flow.py#L31) · [`ThermoTwinPanel.pilotControls`](../../../custom_components/thermotwin/frontend/heating-panel.js#L1562) · [`ThermoTwinPanel.pilotRequest`](../../../custom_components/thermotwin/frontend/heating-panel.js#L1636) · [`ThermoTwinPanel.pilotStop`](../../../custom_components/thermotwin/frontend/heating-panel.js#L1557) · [`ThermoTwinPanel.refresh`](../../../custom_components/thermotwin/frontend/heating-panel.js#L913) · [`ThermoTwinPanel.updatePilot`](../../../custom_components/thermotwin/frontend/heating-panel.js#L1576) · [`InstallationDialog.template`](../../../custom_components/thermotwin/frontend/installation-dialog.js#L509) · [`HeatingPanel.detach`](../../../custom_components/thermotwin/panel.py#L84) · [`HeatingPanel.retain_route`](../../../custom_components/thermotwin/panel.py#L73) · [`handle_message`](../../../custom_components/thermotwin/panel.py#L151) · [`PilotAdapter._advance`](../../../custom_components/thermotwin/pilot_adapter.py#L537) · [`PilotAdapter._checks`](../../../custom_components/thermotwin/pilot_adapter.py#L315) · [`PilotAdapter._dispatch`](../../../custom_components/thermotwin/pilot_adapter.py#L481) · [`PilotAdapter._pump_pause`](../../../custom_components/thermotwin/pilot_adapter.py#L272) · [`PilotAdapter._state`](../../../custom_components/thermotwin/pilot_adapter.py#L236) · [`PilotAdapter._stop_output`](../../../custom_components/thermotwin/pilot_adapter.py#L581) · [`PilotAdapter._stopping`](../../../custom_components/thermotwin/pilot_adapter.py#L589) · [`PilotAdapter._temperature`](../../../custom_components/thermotwin/pilot_adapter.py#L304) · [`PilotAdapter.async_arm`](../../../custom_components/thermotwin/pilot_adapter.py#L338) · [`PilotAdapter.async_recover`](../../../custom_components/thermotwin/pilot_adapter.py#L655) · [`PilotAdapter.async_stop`](../../../custom_components/thermotwin/pilot_adapter.py#L648) · [`PilotAdapter.contact_closed`](../../../custom_components/thermotwin/pilot_adapter.py#L260) · [`PilotAdapter.service_called`](../../../custom_components/thermotwin/pilot_adapter.py#L433) · [`PilotAdapter.state_changed`](../../../custom_components/thermotwin/pilot_adapter.py#L353) · [`Pilot._clear`](../../../custom_components/thermotwin/pilot_live.py#L214) · [`Pilot._eligible`](../../../custom_components/thermotwin/pilot_live.py#L127) · [`Pilot._minutes`](../../../custom_components/thermotwin/pilot_live.py#L140) · [`Pilot._state`](../../../custom_components/thermotwin/pilot_live.py#L249) · [`Pilot.arm`](../../../custom_components/thermotwin/pilot_live.py#L175) · [`Pilot.qualified`](../../../custom_components/thermotwin/pilot_live.py#L157) · [`Pilot.retire`](../../../custom_components/thermotwin/pilot_live.py#L275) · [`Pilot.stop`](../../../custom_components/thermotwin/pilot_live.py#L269) · [`Pilot.tick`](../../../custom_components/thermotwin/pilot_live.py#L222) · [`_marker`](../../../custom_components/thermotwin/pilot_live.py#L24) · [`_model`](../../../custom_components/thermotwin/pilot_live.py#L64) · [`_unfinished`](../../../custom_components/thermotwin/pilot_live.py#L40) · [`request`](../../../custom_components/thermotwin/pilot_live.py#L331) · [`setup`](../../../custom_components/thermotwin/pilot_live.py#L306) · [`Commissioning.current`](../../../custom_components/thermotwin/pilot_site.py#L99) · [`_build`](../../../custom_components/thermotwin/pilot_site.py#L105) · [`commission`](../../../custom_components/thermotwin/pilot_site.py#L153) · [`read_file`](../../../custom_components/thermotwin/pilot_site.py#L48) · [`template`](../../../custom_components/thermotwin/pilot_site.py#L58)

- direkt · [TEST-00005](nachweismatrix.md#TEST-00005) · [TEST-00008](nachweismatrix.md#TEST-00008) · [TEST-00009](nachweismatrix.md#TEST-00009) · [TEST-00012](nachweismatrix.md#TEST-00012) · [TEST-00069](nachweismatrix.md#TEST-00069) · [TEST-00113](nachweismatrix.md#TEST-00113) · [TEST-00358](nachweismatrix.md#TEST-00358) · [TEST-00637](nachweismatrix.md#TEST-00637) · [TEST-00638](nachweismatrix.md#TEST-00638) · [TEST-00795](nachweismatrix.md#TEST-00795) · [TEST-00796](nachweismatrix.md#TEST-00796) · [TEST-00810](nachweismatrix.md#TEST-00810) · [TEST-00811](nachweismatrix.md#TEST-00811) · [TEST-00812](nachweismatrix.md#TEST-00812) · [TEST-00813](nachweismatrix.md#TEST-00813) · [TEST-00814](nachweismatrix.md#TEST-00814) · [TEST-00815](nachweismatrix.md#TEST-00815) · [TEST-00816](nachweismatrix.md#TEST-00816) · [TEST-00817](nachweismatrix.md#TEST-00817) · [TEST-00818](nachweismatrix.md#TEST-00818) · [TEST-00819](nachweismatrix.md#TEST-00819) · [TEST-00820](nachweismatrix.md#TEST-00820) · [TEST-00821](nachweismatrix.md#TEST-00821) · [TEST-00822](nachweismatrix.md#TEST-00822) · [TEST-00823](nachweismatrix.md#TEST-00823) · [TEST-00824](nachweismatrix.md#TEST-00824) · [TEST-00825](nachweismatrix.md#TEST-00825) · [TEST-00826](nachweismatrix.md#TEST-00826) · [TEST-00827](nachweismatrix.md#TEST-00827) · [TEST-00828](nachweismatrix.md#TEST-00828) · [TEST-00829](nachweismatrix.md#TEST-00829) · [TEST-00830](nachweismatrix.md#TEST-00830) · [TEST-00831](nachweismatrix.md#TEST-00831) · [TEST-00832](nachweismatrix.md#TEST-00832) · [TEST-00833](nachweismatrix.md#TEST-00833) · [TEST-00834](nachweismatrix.md#TEST-00834) · [TEST-00835](nachweismatrix.md#TEST-00835) · [TEST-00836](nachweismatrix.md#TEST-00836) · [TEST-00837](nachweismatrix.md#TEST-00837) · [TEST-00838](nachweismatrix.md#TEST-00838) · [TEST-00840](nachweismatrix.md#TEST-00840) · [TEST-00841](nachweismatrix.md#TEST-00841) · [TEST-00842](nachweismatrix.md#TEST-00842) · [TEST-00843](nachweismatrix.md#TEST-00843) · [TEST-00844](nachweismatrix.md#TEST-00844) · [TEST-00845](nachweismatrix.md#TEST-00845) · [TEST-00846](nachweismatrix.md#TEST-00846) · [TEST-00847](nachweismatrix.md#TEST-00847) · [TEST-00848](nachweismatrix.md#TEST-00848) · [TEST-00849](nachweismatrix.md#TEST-00849) · [TEST-00850](nachweismatrix.md#TEST-00850) · [TEST-00851](nachweismatrix.md#TEST-00851) · [TEST-00852](nachweismatrix.md#TEST-00852) · [TEST-00853](nachweismatrix.md#TEST-00853) · [TEST-00854](nachweismatrix.md#TEST-00854) · [TEST-00855](nachweismatrix.md#TEST-00855) · [TEST-00856](nachweismatrix.md#TEST-00856) · [TEST-00857](nachweismatrix.md#TEST-00857)
- extern · [CHECK-0024](nachweismatrix.md#CHECK-0024)
- thematisch · [TEST-00010](nachweismatrix.md#TEST-00010) · [TEST-00011](nachweismatrix.md#TEST-00011) · [TEST-00797](nachweismatrix.md#TEST-00797) · [TEST-00798](nachweismatrix.md#TEST-00798)

<a id="tests"></a>

## Tests

<a id="TEST-00001"></a>

### TEST-00001 · e2e_heating_ha.mjs

direkt · [`real HA frontend saves weekly comfort, observes virtual data and records heat readings`](../../../tests/e2e_heating_ha.mjs#L242)

Das HA-Frontend speichert 21 °C und zeigt an sieben Programmtagen das effektive Band. In passiver Beobachtung kann die Ausfallgrenze ergänzt werden. Aus zwei Zählerständen berechnet der Dialog 2,35 kWh samt Unsicherheit und erhält den Wochenentwurf.

Prüfbezug · [SCH-07](gesamt.md#SCH-07) · [DAT-03](gesamt.md#DAT-03) · [ENE-02](gesamt.md#ENE-02)

Verwandt · [TEST-00020](nachweismatrix.md#TEST-00020) · [TEST-00085](nachweismatrix.md#TEST-00085)

<a id="TEST-00002"></a>

### TEST-00002 · e2e_heating_ha.mjs

direkt · [`real HA frontend commissions and exercises the virtual actuator controller`](../../../tests/e2e_heating_ha.mjs#L364)

Die geführte virtuelle Inbetriebnahme zeigt qualifiziertes Pumpen-Aus, Watchdog-Test und Interlock mit geprüfter Entriegelung. Ein gültiger Vorlagenplan wird angenommen und die Periode 2700 s bleibt nach erneutem Laden erhalten.

Prüfbezug · [SET-04](gesamt.md#SET-04) · [SAFE-08](gesamt.md#SAFE-08) · [PMP-01](gesamt.md#PMP-01) · [REQ-SAFE-0101](gesamt.md#REQ-SAFE-0101)

Verwandt · [TEST-00022](nachweismatrix.md#TEST-00022)

<a id="TEST-00003"></a>

### TEST-00003 · e2e_heating_ha.mjs

direkt · [`real HA frontend applies a thermal site profile, archives forecasts and cancels an active M3 trial`](../../../tests/e2e_heating_ha.mjs#L459)

Das HA-Frontend übernimmt Fläche und Höhe, zeigt vorläufige Prognose und getrennten gemessenen Vorlauf. Ein konkurrierend gespeicherter Vorlaufsollwert blockiert das alte Formular. Der Bewohnerabbruch stoppt die Pumpe trotz verspäteter Identifikationsantwort.

Prüfbezug · [MAT-04](gesamt.md#MAT-04) · [EST-04](gesamt.md#EST-04) · [SET-05](gesamt.md#SET-05) · [WAT-06](gesamt.md#WAT-06) · [UI-06](gesamt.md#UI-06) · [REQ-OPS-0105](gesamt.md#REQ-OPS-0105)

<a id="TEST-00004"></a>

### TEST-00004 · e2e_heating_ha.mjs

direkt · [`real HA frontend gates virtual model learning and persists generation settings across clients`](../../../tests/e2e_heating_ha.mjs#L585)

Ein unbekannter Kandidat wird abgewiesen. Lernparameter und Generation bleiben nach Neuladen des HA-Dokuments und erneutem Öffnen des Panels in derselben Laufzeit sowie über zwei Clients erhalten. Versionskonflikte und fehlende Rechte sperren Änderungen.

Prüfbezug · [LRN-08](gesamt.md#LRN-08) · [UI-06](gesamt.md#UI-06) · [REQ-PLN-0100](gesamt.md#REQ-PLN-0100)

Verwandt · [TEST-00078](nachweismatrix.md#TEST-00078) · [TEST-00641](nachweismatrix.md#TEST-00641)

<a id="TEST-00005"></a>

### TEST-00005 · e2e_heating_ha.mjs

direkt · [`real HA frontend opens OBSERVE after HA reconfigures the existing simulation`](../../../tests/e2e_heating_ha.mjs#L782)

Nach dem Wechsel zeigt das HA-Panel OBSERVE ohne Entwurfswarnung, Simulation und bisherigen Wocheneditor. Ein direkter Steuerbefehl liefert observe_only.

Prüfbezug · [REQ-SAFE-0001](gesamt.md#REQ-SAFE-0001)

Verwandt · [TEST-00008](nachweismatrix.md#TEST-00008) · [TEST-00012](nachweismatrix.md#TEST-00012) · [TEST-00795](nachweismatrix.md#TEST-00795) · [TEST-00796](nachweismatrix.md#TEST-00796) · [TEST-00797](nachweismatrix.md#TEST-00797) · [TEST-00798](nachweismatrix.md#TEST-00798)

<a id="TEST-00006"></a>

### TEST-00006 · test_ha_demo.py

infrastruktur · [`DemoHTTPTest.test_native_frontend_remains_serving_after_trial_window`](../../../tests/test_ha_demo.py#L38)

Nach Ablauf des Startfensters bleiben HTTP-Host und Port gespeichert, und die Anmeldeseite liefert 200 samt Benutzerschritt.

Prüfbezug · —

<a id="TEST-00007"></a>

### TEST-00007 · test_ha_demo.py

infrastruktur · [`DemoHTTPTest.test_occupied_port_aborts_before_http_startup`](../../../tests/test_ha_demo.py#L62)

Ein belegter Port verhindert den Demo-HTTP-Start, ohne Komponente, offenen Konfigurationsentwurf oder Rücksetzfrist zu hinterlassen.

Prüfbezug · —

<a id="TEST-00008"></a>

### TEST-00008 · test_ha_integration.py

direkt · [`HeatingSimulationHATest.test_fresh_observe_entry_has_no_virtual_endpoints`](../../../tests/test_ha_integration.py#L112)

Ein neuer OBSERVE-Eintrag hat weder Geräte noch Entitäten, verweigert unberechtigte Zugriffe, liefert initial leere passive Auswertung und ruft keinen HA-Dienst auf.

Prüfbezug · [REQ-SAFE-0001](gesamt.md#REQ-SAFE-0001)

Verwandt · [TEST-00005](nachweismatrix.md#TEST-00005) · [TEST-00009](nachweismatrix.md#TEST-00009) · [TEST-00012](nachweismatrix.md#TEST-00012)

<a id="TEST-00009"></a>

### TEST-00009 · test_ha_integration.py

direkt · [`HeatingSimulationHATest.test_observe_v2_profile_reload_has_no_service_calls`](../../../tests/test_ha_integration.py#L207)

Ein OBSERVE-v2-Profil und sein Messschlüssel bleiben beim Neuladen erhalten. 1601 ppm ergeben Lüftungsstatus fällig mit 226,8 Wh. Es erfolgen keine Dienstaufrufe.

Prüfbezug · [REQ-SAFE-0001](gesamt.md#REQ-SAFE-0001) · [REQ-PLN-0002](gesamt.md#REQ-PLN-0002) · [REQ-PLN-0004](gesamt.md#REQ-PLN-0004)

Verwandt · [TEST-00008](nachweismatrix.md#TEST-00008) · [TEST-00026](nachweismatrix.md#TEST-00026)

<a id="TEST-00010"></a>

### TEST-00010 · test_ha_integration.py

thematisch · [`HeatingSimulationHATest.test_failed_unload_keeps_legacy_mode`](../../../tests/test_ha_integration.py#L243)

Wenn das Entladen scheitert, bleibt die alte Moduskonfiguration leer. Erst der erfolgreiche erneute Versuch speichert observe.

Prüfbezug · [REQ-SAFE-0001](gesamt.md#REQ-SAFE-0001)

Verwandt · [TEST-00012](nachweismatrix.md#TEST-00012)

<a id="TEST-00011"></a>

### TEST-00011 · test_ha_integration.py

thematisch · [`HeatingSimulationHATest.test_observe_keeps_device_with_another_identifier`](../../../tests/test_ha_integration.py#L267)

Beim Wechsel zu OBSERVE wird ein gemeinsam identifiziertes HA-Gerät unter seinem fremden Identifikator erhalten, während die virtuellen Entitäten entfernt werden.

Prüfbezug · [REQ-SAFE-0001](gesamt.md#REQ-SAFE-0001)

Verwandt · [TEST-00012](nachweismatrix.md#TEST-00012)

<a id="TEST-00012"></a>

### TEST-00012 · test_ha_integration.py

direkt · [`HeatingSimulationHATest.test_switch_legacy_entry_to_passive_observation`](../../../tests/test_ha_integration.py#L282)

Der Wechsel entfernt Demo-Endpunkte, erhält eine fremde Messentität, deren Bindung und Zählerablesungen und weist Simulationsaktionen im neuen Modus ab.

Prüfbezug · [REQ-SAFE-0001](gesamt.md#REQ-SAFE-0001) · [NFR-05](gesamt.md#NFR-05)

Verwandt · [TEST-00005](nachweismatrix.md#TEST-00005) · [TEST-00008](nachweismatrix.md#TEST-00008) · [TEST-00010](nachweismatrix.md#TEST-00010) · [TEST-00011](nachweismatrix.md#TEST-00011) · [TEST-00069](nachweismatrix.md#TEST-00069)

<a id="TEST-00013"></a>

### TEST-00013 · test_ha_integration.py

direkt · [`HeatingSimulationHATest.test_config_flow_and_manual_cycle_use_only_virtual_entities`](../../../tests/test_ha_integration.py#L356)

Die manuelle Demo bedient nur virtuelle Entitäten. Pumpe, Ventilbefehl, wirksamer Durchfluss und Nachwärme wechseln getrennt. Die Programmauswahl wirkt pro Raum und ein zweiter Eintrag wird abgelehnt.

Prüfbezug · [NFR-08](gesamt.md#NFR-08) · [ACT-05](gesamt.md#ACT-05) · [SCH-01](gesamt.md#SCH-01)

<a id="TEST-00014"></a>

### TEST-00014 · test_ha_integration.py

direkt · [`HeatingSimulationHATest.test_reload_and_restart_keep_window_and_end_inflight_pulse`](../../../tests/test_ha_integration.py#L414)

Neuladen erhält den laufenden virtuellen Impuls. Beim Neustart bleiben Impulskennung und Fensterentprellung erhalten, die Pumpe endet aus und der Fensterzustand geht in Erholung über.

Prüfbezug · [DEF-06](gesamt.md#DEF-06) · [REQ-COM-0107](gesamt.md#REQ-COM-0107)

Verwandt · [TEST-00015](nachweismatrix.md#TEST-00015) · [TEST-00427](nachweismatrix.md#TEST-00427)

<a id="TEST-00015"></a>

### TEST-00015 · test_ha_integration.py

direkt · [`HeatingSimulationHATest.test_last_durable_checkpoint_preserves_new_pulse_without_shutdown`](../../../tests/test_ha_integration.py#L458)

Der letzte dauerhafte Zwischenstand enthält auch ohne Shutdown den neuen Impuls und das offene Kurzlüftungsfenster. Neustart beendet den Impuls mit Grund restart bei gleicher Kennung.

Prüfbezug · [NFR-05](gesamt.md#NFR-05) · [REQ-COM-0107](gesamt.md#REQ-COM-0107)

Verwandt · [TEST-00014](nachweismatrix.md#TEST-00014) · [TEST-00016](nachweismatrix.md#TEST-00016) · [TEST-00427](nachweismatrix.md#TEST-00427)

<a id="TEST-00016"></a>

### TEST-00016 · test_ha_integration.py

direkt · [`HeatingSimulationHATest.test_failed_atomic_write_leaves_entities_and_checkpoint_unchanged`](../../../tests/test_ha_integration.py#L497)

Zwei erzwungene Schreibfehler lassen den letzten dauerhaften Stand und alle geprüften sichtbaren Zustände unverändert.

Prüfbezug · [NFR-05](gesamt.md#NFR-05)

Verwandt · [TEST-00015](nachweismatrix.md#TEST-00015) · [TEST-00068](nachweismatrix.md#TEST-00068)

<a id="TEST-00017"></a>

### TEST-00017 · test_ha_integration.py

thematisch · [`HeatingSimulationHATest.test_automatic_timer_stops_on_unload_and_resumes_once`](../../../tests/test_ha_integration.py#L514)

Beim Entladen stoppt die alte Simulationsuhr, und das erneute Setup aktiviert genau einen Fortschritt von einer Minute pro Takt.

Prüfbezug · [NFR-08](gesamt.md#NFR-08)

<a id="TEST-00018"></a>

### TEST-00018 · test_heating_panel.mjs

thematisch · [`admin opens OBSERVE without losing an edited weekly program`](../../../tests/test_heating_panel.mjs#L468)

Beim Wechsel in den OBSERVE-Tab und zurück bleibt der ungespeicherte Nominalwert 21 °C im Wocheneditor erhalten.

Prüfbezug · [SCH-07](gesamt.md#SCH-07)

Verwandt · [TEST-00020](nachweismatrix.md#TEST-00020)

<a id="TEST-00019"></a>

### TEST-00019 · test_heating_panel.mjs

direkt · [`admin edits topology, shares a virtual valve, advances and previews`](../../../tests/test_heating_panel.mjs#L481)

Der Editor speichert in Revision 2 eine zusätzliche Raum-ID, gemeinsame Ventilgruppe, getrennte Kreis- und Raumbindungen an die Zone, den physischen Rohrweg und fremde Konfigurationsfelder.

Prüfbezug · [SYS-05](gesamt.md#SYS-05) · [CFG-02](gesamt.md#CFG-02) · [SCH-07](gesamt.md#SCH-07) · [REQ-SYS-0106](gesamt.md#REQ-SYS-0106)

Verwandt · [TEST-00054](nachweismatrix.md#TEST-00054) · [TEST-00062](nachweismatrix.md#TEST-00062) · [TEST-00064](nachweismatrix.md#TEST-00064)

<a id="TEST-00020"></a>

### TEST-00020 · test_heating_panel.mjs

direkt · [`resident reviews shared program changes, retains edits through ticks and sees conflicts`](../../../tests/test_heating_panel.mjs#L531)

Der Editor bewahrt Entwurf und Fokus bei Aktualisierungen, sendet einen raumbezogenen Aufschlag mit Zeitzone und sperrt das Speichern bis zur Konfliktauflösung.

Prüfbezug · [SCH-01](gesamt.md#SCH-01) · [SCH-07](gesamt.md#SCH-07) · [UI-06](gesamt.md#UI-06) · [REQ-OPS-0104](gesamt.md#REQ-OPS-0104)

Verwandt · [TEST-00001](nachweismatrix.md#TEST-00001) · [TEST-00018](nachweismatrix.md#TEST-00018) · [TEST-00021](nachweismatrix.md#TEST-00021) · [TEST-00063](nachweismatrix.md#TEST-00063)

<a id="TEST-00021"></a>

### TEST-00021 · test_heating_panel.mjs

direkt · [`reader sees setpoints and can preview without editing or advancing`](../../../tests/test_heating_panel.mjs#L574)

Leseberechtigte können sieben Tage ansehen und für ein gewähltes Programm eine Vorschau abfragen. Programmname, Zeitsteuerung und OBSERVE-Verwaltung sind nicht editierbar.

Prüfbezug · [SCH-07](gesamt.md#SCH-07) · [UI-06](gesamt.md#UI-06)

Verwandt · [TEST-00020](nachweismatrix.md#TEST-00020)

<a id="TEST-00022"></a>

### TEST-00022 · test_heating_panel.mjs

direkt · [`admin commissions virtual actuation and sends revisioned settings and contact signals`](../../../tests/test_heating_panel.mjs#L607)

Der Admin sendet Aktionen mit API-Version und Revision samt Periode 2700 s, Vorlaufgrenze 41 °C, offener Nullwert-Totzeit, unbekanntem Kontakt und befristetem manuellem Auftrag.

Prüfbezug · [DEF-05](gesamt.md#DEF-05) · [PMP-01](gesamt.md#PMP-01) · [UI-06](gesamt.md#UI-06) · [REQ-OPS-0107](gesamt.md#REQ-OPS-0107)

Verwandt · [TEST-00002](nachweismatrix.md#TEST-00002) · [TEST-00023](nachweismatrix.md#TEST-00023)

<a id="TEST-00023"></a>

### TEST-00023 · test_heating_panel.mjs

thematisch · [`non-admin has no actuator testing tab`](../../../tests/test_heating_panel.mjs#L656)

Ein Nicht-Admin erhält keinen Reiter für Aktortests.

Prüfbezug · [UI-06](gesamt.md#UI-06)

Verwandt · [TEST-00022](nachweismatrix.md#TEST-00022)

<a id="TEST-00024"></a>

### TEST-00024 · test_heating_panel.mjs

direkt · [`Room forecast card aligns issued forecasts with observed target hours`](../../../tests/test_heating_panel.mjs#L663)

Die Raumkarte stellt drei Werte am passenden Zielzeitpunkt gegenüber, nutzt den Prognoseendpunkt und vermeidet redundante gleichzeitige Abrufe.

Prüfbezug · [REQ-PLN-0001](gesamt.md#REQ-PLN-0001) · [UI-05](gesamt.md#UI-05)

Verwandt · [TEST-00026](nachweismatrix.md#TEST-00026)

<a id="TEST-00025"></a>

### TEST-00025 · test_heating_panel.mjs

direkt · [`versioned frontend loads the current card and planning module with a warm legacy HTTP cache`](../../../tests/test_heating_panel.mjs#L726)

Nach altem HTTP-Cache lädt der Browser Karte, Panel, Einrichtung und Planung aus dem Versionspfad. Fünf Zonen und das Planungsmodul sind verfügbar.

Prüfbezug · [REQ-OPS-0001](gesamt.md#REQ-OPS-0001)

Verwandt · [TEST-00061](nachweismatrix.md#TEST-00061)

<a id="TEST-00026"></a>

### TEST-00026 · test_heating_panel.mjs

direkt · [`OBSERVE v2 separates sensor identities and shows issued forecasts, measured errors and airing estimates`](../../../tests/test_heating_panel.mjs#L908)

OBSERVE trennt Sensorzuordnungen pro Zone, zeigt Ausfall statt Fremdmesswert und unterscheidet die doppelte Herbststunde. Die Karte zeigt die 1- und 3-h-Prognosen samt Istwerten und absoluten Fehlern von 0,30 und 0,15 K sowie den erwarteten Lüftungsverlust mit Band.

Prüfbezug · [REQ-PLN-0001](gesamt.md#REQ-PLN-0001) · [REQ-PLN-0004](gesamt.md#REQ-PLN-0004) · [UI-05](gesamt.md#UI-05)

Verwandt · [TEST-00009](nachweismatrix.md#TEST-00009) · [TEST-00024](nachweismatrix.md#TEST-00024) · [TEST-00027](nachweismatrix.md#TEST-00027) · [TEST-00515](nachweismatrix.md#TEST-00515)

<a id="TEST-00027"></a>

### TEST-00027 · test_heating_panel.mjs

direkt · [`OBSERVE signal bindings offer CO₂ and power with their units`](../../../tests/test_heating_panel.mjs#L2526)

Die Bindungsoberfläche bietet CO₂ in ppm und Leistung in W an, sendet beide mit dem gewählten Signaltyp und zeigt den Recorder-Speicherort auch ohne Prognoseprofil. Beide optionalen Präsenzrollen senden die ausgewählte Entität und die korrekte Signalart.

Prüfbezug · [REQ-DAT-0102](gesamt.md#REQ-DAT-0102) · [REQ-PLN-0019](gesamt.md#REQ-PLN-0019)

Verwandt · [TEST-00026](nachweismatrix.md#TEST-00026)

<a id="TEST-00028"></a>

### TEST-00028 · test_history_csv.py

direkt · [`HistoryCsvTest.test_explicit_interval_deduplication_and_availability`](../../../tests/test_history_csv.py#L57)

Der CSV-Import dedupliziert mehrfach angelieferte Flanken, trennt Status und Verfügbarkeit im Intervall, verwirft nicht zugeordnete Entitäten und bleibt bei umsortierten Eingaben identisch.

Prüfbezug · [HIS-02](gesamt.md#HIS-02) · [HIS-04](gesamt.md#HIS-04) · [DAT-02](gesamt.md#DAT-02)

Verwandt · [TEST-00035](nachweismatrix.md#TEST-00035) · [TEST-00036](nachweismatrix.md#TEST-00036)

<a id="TEST-00029"></a>

### TEST-00029 · test_history_csv.py

direkt · [`HistoryCsvTest.test_start_value_coinciding_with_transition_does_not_replace_it`](../../../tests/test_history_csv.py#L71)

Ein Abfrageanfangswert am Zeitpunkt einer belegten Flanke bestätigt die Flanke und ersetzt sie nicht.

Prüfbezug · [HIS-06](gesamt.md#HIS-06)

Verwandt · [TEST-00030](nachweismatrix.md#TEST-00030) · [TEST-00039](nachweismatrix.md#TEST-00039)

<a id="TEST-00030"></a>

### TEST-00030 · test_history_csv.py

direkt · [`HistoryCsvTest.test_exact_start_without_prior_is_uncertain_context`](../../../tests/test_history_csv.py#L80)

Ein CSV-Wert genau am Start ist ohne belegten Vorzustand nur Randkontext und erzeugt weder Flanke noch erste Beobachtung.

Prüfbezug · [HIS-06](gesamt.md#HIS-06)

Verwandt · [TEST-00029](nachweismatrix.md#TEST-00029) · [TEST-00039](nachweismatrix.md#TEST-00039)

<a id="TEST-00031"></a>

### TEST-00031 · test_history_csv.py

direkt · [`HistoryCsvTest.test_conflicting_coincident_boundary_is_indeterminate`](../../../tests/test_history_csv.py#L95)

Widersprüchliche Zustände am selben Randzeitpunkt werden als unbestimmt mit beiden Belegen gespeichert und liefern weder Flanke noch numerischen Vergleichspunkt.

Prüfbezug · [HIS-06](gesamt.md#HIS-06) · [DAT-02](gesamt.md#DAT-02)

Verwandt · [TEST-00043](nachweismatrix.md#TEST-00043)

<a id="TEST-00032"></a>

### TEST-00032 · test_history_csv.py

direkt · [`HistoryCsvTest.test_empty_state_is_preserved_as_missing`](../../../tests/test_history_csv.py#L123)

Die leere CSV-Zelle bleibt als fehlender Wert erhalten und erzeugt Verfügbarkeitswechsel statt einer Zustandsflanke.

Prüfbezug · [DAT-02](gesamt.md#DAT-02)

Verwandt · [TEST-00044](nachweismatrix.md#TEST-00044) · [TEST-00346](nachweismatrix.md#TEST-00346)

<a id="TEST-00033"></a>

### TEST-00033 · test_history_csv.py

thematisch · [`HistoryCsvTest.test_manual_match_uses_offset_tolerance_and_only_prior_commands`](../../../tests/test_history_csv.py#L137)

Der Vergleich findet die numerische Beobachtung 10 s neben der Ablesung und verwendet beim Aktorzustand ausschließlich den zuletzt zeitlich vorausgegangenen Kontext.

Prüfbezug · [HIS-06](gesamt.md#HIS-06) · [ENE-02](gesamt.md#ENE-02)

<a id="TEST-00034"></a>

### TEST-00034 · test_history_csv.py

thematisch · [`HistoryCsvTest.test_cli_writes_private_output_and_preserves_input`](../../../tests/test_history_csv.py#L150)

Der CSV-Aufruf erzeugt eine Datei mit Modus 0600 und verweigert das Überschreiben des unveränderten Originals.

Prüfbezug · [NFR-04](gesamt.md#NFR-04) · [HIS-02](gesamt.md#HIS-02)

Verwandt · [TEST-00037](nachweismatrix.md#TEST-00037) · [TEST-00042](nachweismatrix.md#TEST-00042)

<a id="TEST-00035"></a>

### TEST-00035 · test_history_import.py

direkt · [`HistoryImportTest.test_midnight_flanks_are_unique_and_the_logical_interval_is_half_open`](../../../tests/test_history_import.py#L80)

Überlappende Tagesblöcke führen Mitternachtsflanken einmal mit beiden Herkunftsnachweisen, erfassen den Vorzustand und zählen Ereignisse am Ende außerhalb des halboffenen Intervalls.

Prüfbezug · [HIS-04](gesamt.md#HIS-04) · [HIS-06](gesamt.md#HIS-06)

Verwandt · [TEST-00028](nachweismatrix.md#TEST-00028) · [TEST-00345](nachweismatrix.md#TEST-00345)

<a id="TEST-00036"></a>

### TEST-00036 · test_history_import.py

direkt · [`HistoryImportTest.test_attributes_availability_missing_and_unchanged_contact_are_distinct`](../../../tests/test_history_import.py#L94)

Attribut- und Verfügbarkeitsänderungen sind unterscheidbar. Der belegte unveränderte Kontakt bleibt als Vorzustand erhalten, ein erst später beobachtetes Signal erhält keinen erfundenen Vorzustand.

Prüfbezug · [DAT-02](gesamt.md#DAT-02) · [HIS-06](gesamt.md#HIS-06)

Verwandt · [TEST-00028](nachweismatrix.md#TEST-00028)

<a id="TEST-00037"></a>

### TEST-00037 · test_history_import.py

direkt · [`HistoryImportTest.test_raw_export_reordering_and_repeated_blocks_produce_identical_private_bytes`](../../../tests/test_history_import.py#L109)

Umsortierte und wiederholte Tagesblöcke ergeben byteidentische private Ausgaben mit Dateimodus 0600.

Prüfbezug · [HIS-04](gesamt.md#HIS-04) · [NFR-04](gesamt.md#NFR-04)

Verwandt · [TEST-00034](nachweismatrix.md#TEST-00034) · [TEST-00040](nachweismatrix.md#TEST-00040)

<a id="TEST-00038"></a>

### TEST-00038 · test_history_import.py

direkt · [`HistoryImportTest.test_inner_query_start_can_anchor_a_later_observed_state_change`](../../../tests/test_history_import.py#L122)

Ein innerer Abfragestart kann die spätere Flanke belegen. Widersprüchlicher Kontaktkontext erzeugt keine Flanke und wird separat protokolliert.

Prüfbezug · [HIS-06](gesamt.md#HIS-06)

Verwandt · [TEST-00039](nachweismatrix.md#TEST-00039)

<a id="TEST-00039"></a>

### TEST-00039 · test_history_import.py

direkt · [`HistoryImportTest.test_exact_start_boundary_can_prove_the_state_before_a_real_flank`](../../../tests/test_history_import.py#L139)

Der bestätigte Vorzustand am linken Rand bleibt für die echte Schaltflanke verwendbar und hält die nachfolgende Attributänderung getrennt.

Prüfbezug · [HIS-06](gesamt.md#HIS-06)

Verwandt · [TEST-00029](nachweismatrix.md#TEST-00029) · [TEST-00030](nachweismatrix.md#TEST-00030) · [TEST-00038](nachweismatrix.md#TEST-00038)

<a id="TEST-00040"></a>

### TEST-00040 · test_history_import.py

direkt · [`HistoryImportTest.test_partial_run_preserves_last_good_output_and_can_be_retried`](../../../tests/test_history_import.py#L160)

Ein abgebrochener Import erhält das letzte vollständige Ergebnis bytegenau. Ein erneuter vollständiger Lauf stellt dieselben Bytes her.

Prüfbezug · [HIS-04](gesamt.md#HIS-04) · [NFR-05](gesamt.md#NFR-05)

Verwandt · [TEST-00037](nachweismatrix.md#TEST-00037) · [TEST-00345](nachweismatrix.md#TEST-00345)

<a id="TEST-00041"></a>

### TEST-00041 · test_history_import.py

direkt · [`HistoryImportTest.test_refuses_touching_blocks_and_non_utc_interval`](../../../tests/test_history_import.py#L174)

Nicht überlappende Abfrageblöcke und nicht in UTC angegebene Intervallgrenzen werden abgewiesen.

Prüfbezug · [HIS-04](gesamt.md#HIS-04) · [TIM-01](gesamt.md#TIM-01)

<a id="TEST-00042"></a>

### TEST-00042 · test_history_import.py

thematisch · [`HistoryImportTest.test_refuses_to_replace_raw_input`](../../../tests/test_history_import.py#L185)

Der Rohimport verweigert den eigenen Eingabepfad als Ausgabe und erhält die Eingabebytes.

Prüfbezug · [NFR-05](gesamt.md#NFR-05)

Verwandt · [TEST-00034](nachweismatrix.md#TEST-00034)

<a id="TEST-00043"></a>

### TEST-00043 · test_history_import.py

direkt · [`HistoryImportTest.test_refuses_conflicting_observations`](../../../tests/test_history_import.py#L191)

Ein Rohimport mit widersprüchlichen Beobachtungen wird als fehlerhaft abgewiesen.

Prüfbezug · [HIS-04](gesamt.md#HIS-04)

Verwandt · [TEST-00031](nachweismatrix.md#TEST-00031)

<a id="TEST-00044"></a>

### TEST-00044 · test_history_import.py

direkt · [`HistoryImportTest.test_removed_entity_state_is_missing_and_never_a_physical_flank`](../../../tests/test_history_import.py#L199)

Eine vom Recorder entfernte Entität wird als fehlend erkannt, ohne dass Entfernung und Rückkehr eine physische Schaltflanke darstellen.

Prüfbezug · [DAT-02](gesamt.md#DAT-02) · [HIS-06](gesamt.md#HIS-06)

Verwandt · [TEST-00032](nachweismatrix.md#TEST-00032)

<a id="TEST-00045"></a>

### TEST-00045 · test_m1_core.py

direkt · [`test_default_snapshots_preview_and_json_replay_agree`](../../../tests/test_m1_core.py#L31)

Virtueller Zwischenstand und Vorschau liefern dieselben Messgrößen. Serialisierter und erneut geladener Zustand ergibt zur gleichen Zeit die identische Momentaufnahme.

Prüfbezug · [NFR-08](gesamt.md#NFR-08)

Verwandt · [TEST-00426](nachweismatrix.md#TEST-00426)

<a id="TEST-00046"></a>

### TEST-00046 · test_m1_core.py

direkt · [`test_configure_keeps_temperatures_and_group_travel_under_stable_ids`](../../../tests/test_m1_core.py#L42)

Die Umbenennung erhält Temperatur und Ventilweg unter stabilen IDs. Gemeinsam geschaltete Kreise behalten denselben Befehl, Öffnungsgrad und wirksamen Durchfluss.

Prüfbezug · [REQ-SYS-0104](gesamt.md#REQ-SYS-0104) · [CFG-02](gesamt.md#CFG-02)

Verwandt · [TEST-00047](nachweismatrix.md#TEST-00047)

<a id="TEST-00047"></a>

### TEST-00047 · test_m1_core.py

direkt · [`test_shared_valve_is_blocked_by_every_served_room_upper_limit`](../../../tests/test_m1_core.py#L63)

Die gemeinsame Ventilgruppe bleibt bei erreichter Obergrenze eines versorgten Raums aus und erhält erst nach zulässigen Zielwerten Befehl und Durchfluss.

Prüfbezug · [CFG-05](gesamt.md#CFG-05) · [COM-03](gesamt.md#COM-03)

Verwandt · [TEST-00046](nachweismatrix.md#TEST-00046) · [TEST-00055](nachweismatrix.md#TEST-00055)

<a id="TEST-00048"></a>

### TEST-00048 · test_m1_core.py

direkt · [`test_late_edit_and_copy_keep_nominal_deadline_through_restart`](../../../tests/test_m1_core.py#L77)

Nach einem späten Programmwechsel bleiben Komfortepisode und alte Erholungsfrist bis einschließlich Neustart bestehen. Der folgende Abschnitt erhält seine eigene Frist.

Prüfbezug · [COM-02](gesamt.md#COM-02)

Verwandt · [TEST-00052](nachweismatrix.md#TEST-00052)

<a id="TEST-00049"></a>

### TEST-00049 · test_m1_core.py

direkt · [`test_civil_gap_and_fold_follow_contiguous_week_points`](../../../tests/test_m1_core.py#L99)

Übersprungene und wiederholte zivile Zeitpunkte lösen das korrekte Wochenband aus. Die berechneten Fristen erhalten den jeweils gültigen UTC-Versatz.

Prüfbezug · [TIM-02](gesamt.md#TIM-02)

Verwandt · [TEST-00056](nachweismatrix.md#TEST-00056) · [TEST-00430](nachweismatrix.md#TEST-00430)

<a id="TEST-00050"></a>

### TEST-00050 · test_m1_core.py

direkt · [`test_party_values_freeze_and_priority_and_revision_only_select_winner`](../../../tests/test_m1_core.py#L124)

Bei gleichrangiger Überlappung gewinnt die jüngste Revision. Der Partyaufschlag bleibt ab Aktivierung fixiert, endet halboffen und ist über Neustart reproduzierbar.

Prüfbezug · [OVR-03](gesamt.md#OVR-03) · [OVR-04](gesamt.md#OVR-04) · [COM-04](gesamt.md#COM-04) · [REQ-COM-0100](gesamt.md#REQ-COM-0100)

Verwandt · [TEST-00051](nachweismatrix.md#TEST-00051) · [TEST-00066](nachweismatrix.md#TEST-00066)

<a id="TEST-00051"></a>

### TEST-00051 · test_m1_core.py

direkt · [`test_future_party_inherits_the_program_at_its_activation`](../../../tests/test_m1_core.py#L151)

Eine geplante Party erbt den bei ihrer Aktivierung gültigen Basiswert und die Offsets, wodurch Vorschau und Ausführung zum selben Zielband gelangen.

Prüfbezug · [COM-04](gesamt.md#COM-04)

Verwandt · [TEST-00050](nachweismatrix.md#TEST-00050) · [TEST-00052](nachweismatrix.md#TEST-00052)

<a id="TEST-00052"></a>

### TEST-00052 · test_m1_core.py

direkt · [`test_hidden_override_changes_diagnostics_without_restarting_long_winner`](../../../tests/test_m1_core.py#L172)

Verdrängte Ausnahmen erscheinen in der Diagnose, ohne Start, Ende oder Erholungsfrist der weiterhin führenden Ausnahme zu ändern.

Prüfbezug · [OVR-03](gesamt.md#OVR-03) · [COM-02](gesamt.md#COM-02)

Verwandt · [TEST-00048](nachweismatrix.md#TEST-00048) · [TEST-00051](nachweismatrix.md#TEST-00051) · [TEST-00053](nachweismatrix.md#TEST-00053)

<a id="TEST-00053"></a>

### TEST-00053 · test_m1_core.py

thematisch · [`test_next_lower_after_long_override_does_not_depend_on_preview_order`](../../../tests/test_m1_core.py#L190)

Die nächste Absenkung einer langen Ausnahme und ihr Grenzkonflikt sind unabhängig von der Reihenfolge der Vorschauanfragen.

Prüfbezug · [COM-05](gesamt.md#COM-05) · [REQ-COM-0101](gesamt.md#REQ-COM-0101)

Verwandt · [TEST-00052](nachweismatrix.md#TEST-00052)

<a id="TEST-00054"></a>

### TEST-00054 · test_m1_core.py

direkt · [`test_zones_separate_primary_room_regulated_members_and_physical_path`](../../../tests/test_m1_core.py#L216)

Kreis, Primärraum, Komfortzone und durchlaufener Bereich bleiben getrennt gespeichert. Fehlende Temperatur sperrt nur den betroffenen Weg. Ungültige Topologie lässt den vorherigen Stand intakt.

Prüfbezug · [SYS-05](gesamt.md#SYS-05) · [SYS-06](gesamt.md#SYS-06) · [REQ-SYS-0105](gesamt.md#REQ-SYS-0105) · [REQ-SYS-0106](gesamt.md#REQ-SYS-0106)

Verwandt · [TEST-00019](nachweismatrix.md#TEST-00019) · [TEST-00055](nachweismatrix.md#TEST-00055)

<a id="TEST-00055"></a>

### TEST-00055 · test_m1_core.py

direkt · [`test_pump_waits_for_a_blocked_physical_path_while_other_valve_remains_open`](../../../tests/test_m1_core.py#L255)

Bei noch offenem gesperrtem Rohrweg hält die Pumpe mit gleichbleibender Impulskennung an, bis das betroffene Ventil vollständig geschlossen und der andere Weg freigegeben ist.

Prüfbezug · [COM-03](gesamt.md#COM-03)

Verwandt · [TEST-00047](nachweismatrix.md#TEST-00047) · [TEST-00054](nachweismatrix.md#TEST-00054)

<a id="TEST-00056"></a>

### TEST-00056 · test_m1_core.py

direkt · [`test_week_preview_returns_actual_dst_and_override_intervals`](../../../tests/test_m1_core.py#L298)

Die siebentägige Vorschau verarbeitet beide Herbststunden mit unterschiedlichen Segmenten und aktiviert in der Frühjahrslücke den letzten übersprungenen Programmpunkt um 03:00 Uhr.

Prüfbezug · [TIM-02](gesamt.md#TIM-02) · [SCH-07](gesamt.md#SCH-07)

Verwandt · [TEST-00049](nachweismatrix.md#TEST-00049) · [TEST-00067](nachweismatrix.md#TEST-00067)

<a id="TEST-00057"></a>

### TEST-00057 · test_m1_core.py

direkt · [`test_migration_and_invalid_schemas_are_atomic`](../../../tests/test_m1_core.py#L328)

Schema 1 migriert die absoluten Grenzen auf 19,5 und 20,3 °C im relativen Schema. Negative Offsets und ungültige Schemata lassen den bisherigen Zustand vollständig erhalten.

Prüfbezug · [NFR-05](gesamt.md#NFR-05) · [REQ-COM-0102](gesamt.md#REQ-COM-0102)

Verwandt · [TEST-00058](nachweismatrix.md#TEST-00058)

<a id="TEST-00058"></a>

### TEST-00058 · test_m1_core.py

direkt · [`test_legacy_m0_checkpoint_migrates`](../../../tests/test_m1_core.py#L361)

Ein alter Demo-Checkpoint ergibt den aktuellen Export und bewahrt den rechtsseitigen Wechsel des Nachbarraums von 20 auf 18,5 °C um 22:00 Uhr.

Prüfbezug · [NFR-05](gesamt.md#NFR-05) · [REQ-COM-0100](gesamt.md#REQ-COM-0100)

Verwandt · [TEST-00057](nachweismatrix.md#TEST-00057)

<a id="TEST-00059"></a>

### TEST-00059 · test_m1_core.py

direkt · [`test_references_and_weekly_points_scale_beyond_fixture_size`](../../../tests/test_m1_core.py#L382)

Die Simulation verarbeitet 30 Räume, 60 Kreise und 10.000 Wochenpunkte ohne Kürzung.

Prüfbezug · [SYS-04](gesamt.md#SYS-04) · [SCH-02](gesamt.md#SCH-02)

<a id="TEST-00060"></a>

### TEST-00060 · test_m1_ha.py

infrastruktur · [`HeatingEditorTest.test_frontend_can_load_onboarding_preferences_and_services`](../../../tests/test_m1_ha.py#L110)

Der angemeldete WebSocket-Client erhält für Analytics den Status onboarded=false und ausschließlich deaktivierte Präferenzen. Die Diensteliste enthält button.press und todo.add_item.

Prüfbezug · —

<a id="TEST-00061"></a>

### TEST-00061 · test_m1_ha.py

direkt · [`HeatingEditorTest.test_frontend_advertises_manifest_versioned_assets_and_serves_legacy_aliases`](../../../tests/test_m1_ha.py#L128)

HA veröffentlicht versionierte Einstiegsadressen, lädt die Karte aus demselben Versionspfad und liefert unter den alten Aliasadressen identische JavaScript-Bytes.

Prüfbezug · [REQ-OPS-0001](gesamt.md#REQ-OPS-0001)

Verwandt · [TEST-00025](nachweismatrix.md#TEST-00025) · [TEST-00662](nachweismatrix.md#TEST-00662)

<a id="TEST-00062"></a>

### TEST-00062 · test_m1_ha.py

direkt · [`HeatingEditorTest.test_saved_third_room_controls_two_circuits_and_survives_restart`](../../../tests/test_m1_ha.py#L190)

Der frei benannte dritte Raum mit zwei Kreisen erhält das Band 21,2/22/22,4 °C. Beide Kreise liefern Durchfluss. Neustart erhält Konfiguration, Revision und Sensor-ID bei gestoppter Pumpe.

Prüfbezug · [NFR-05](gesamt.md#NFR-05) · [REQ-SYS-0100](gesamt.md#REQ-SYS-0100) · [REQ-SYS-0101](gesamt.md#REQ-SYS-0101)

Verwandt · [TEST-00019](nachweismatrix.md#TEST-00019) · [TEST-00064](nachweismatrix.md#TEST-00064)

<a id="TEST-00063"></a>

### TEST-00063 · test_m1_ha.py

direkt · [`HeatingEditorTest.test_resident_permissions_and_invalid_drafts`](../../../tests/test_m1_ha.py#L274)

Die API unterscheidet Bewohnerrechte von Administratorrechten, lässt berechtigte Programmauswahl zu und weist nicht berechtigte oder ungültige Entwürfe ab.

Prüfbezug · [UI-06](gesamt.md#UI-06) · [SCH-01](gesamt.md#SCH-01)

Verwandt · [TEST-00020](nachweismatrix.md#TEST-00020)

<a id="TEST-00064"></a>

### TEST-00064 · test_m1_ha.py

direkt · [`HeatingEditorTest.test_native_options_create_room_and_shared_circuit`](../../../tests/test_m1_ha.py#L299)

Der native Optionsdialog legt einen Raum mit gebundenem Kreis und anschließend einen weiteren Kreis derselben Ventilgruppe an.

Prüfbezug · [UI-01](gesamt.md#UI-01) · [CFG-02](gesamt.md#CFG-02)

Verwandt · [TEST-00019](nachweismatrix.md#TEST-00019) · [TEST-00062](nachweismatrix.md#TEST-00062)

<a id="TEST-00065"></a>

### TEST-00065 · test_m1_ha.py

direkt · [`HeatingEditorTest.test_device_controls_follow_room_and_program_removal`](../../../tests/test_m1_ha.py#L327)

Die Programmentität übernimmt beim Löschen eine gültige Alternative. Ein entfernter Raum hinterlässt seinen Fensterschalter als nicht verfügbar.

Prüfbezug · [UI-02](gesamt.md#UI-02) · [SCH-01](gesamt.md#SCH-01)

<a id="TEST-00066"></a>

### TEST-00066 · test_m1_ha.py

direkt · [`HeatingEditorTest.test_reset_button_preserves_activated_party_and_revision_poll`](../../../tests/test_m1_ha.py#L355)

Eine aktive Party mit 21 °C bleibt nach Simulationsreset wirksam. Abfrage derselben Revision verzichtet auf erneute Konfigurationsübertragung.

Prüfbezug · [OVR-04](gesamt.md#OVR-04)

Verwandt · [TEST-00050](nachweismatrix.md#TEST-00050)

<a id="TEST-00067"></a>

### TEST-00067 · test_m1_ha.py

direkt · [`HeatingEditorTest.test_week_uses_local_days_and_effective_segments`](../../../tests/test_m1_ha.py#L384)

Die Wochen-API gibt sieben lokale Kalendertage mit abgeleitetem Band 19,5/20/20,3 °C und sichtbarer Erholungsfrist aus.

Prüfbezug · [SCH-07](gesamt.md#SCH-07) · [COM-01](gesamt.md#COM-01) · [TIM-01](gesamt.md#TIM-01)

Verwandt · [TEST-00056](nachweismatrix.md#TEST-00056)

<a id="TEST-00068"></a>

### TEST-00068 · test_m1_ha.py

thematisch · [`HeatingEditorTest.test_invalid_reset_reference_leaves_original_checkpoint_on_disk`](../../../tests/test_m1_ha.py#L400)

Ein ungültiger Reset-Verweis führt zum Lesefehler und verändert die auf Datenträger liegenden Checkpoint-Bytes nicht.

Prüfbezug · [NFR-05](gesamt.md#NFR-05)

Verwandt · [TEST-00016](nachweismatrix.md#TEST-00016)

<a id="TEST-00069"></a>

### TEST-00069 · test_m1_ha.py

direkt · [`HeatingEditorTest.test_observe_receives_virtual_pump_and_never_dispatches_a_service`](../../../tests/test_m1_ha.py#L417)

Passive Beobachtung erfasst virtuelle Pumpenflanken, importiert gültige Analogwerte in Minutenintervalle, weist einen ungültigen Import ab und löst keinen Aktordienst aus.

Prüfbezug · [REQ-SAFE-0001](gesamt.md#REQ-SAFE-0001) · [HIS-05](gesamt.md#HIS-05)

Verwandt · [TEST-00012](nachweismatrix.md#TEST-00012)

<a id="TEST-00070"></a>

### TEST-00070 · test_m1_ha.py

direkt · [`HeatingEditorTest.test_observe_bindings_permissions_and_restart`](../../../tests/test_m1_ha.py#L489)

Eine bestätigte lokale Bindung erfasst unavailable und den echten Messwert null getrennt. Deaktivierte Bindungen erzeugen nach Neustart keine neuen Ereignisse.

Prüfbezug · [DAT-02](gesamt.md#DAT-02)

Verwandt · [TEST-00072](nachweismatrix.md#TEST-00072)

<a id="TEST-00071"></a>

### TEST-00071 · test_m1_ha.py

direkt · [`HeatingEditorTest.test_observe_journal_breaks_at_meter_replacement`](../../../tests/test_m1_ha.py#L535)

Zählerwechsel und unklare Ablesung unterbrechen die Verbrauchsdifferenz. Gültige Intervalle bleiben mit ihrer Unsicherheit und nach Neuladen unverändert verfügbar.

Prüfbezug · [ENE-01](gesamt.md#ENE-01) · [ENE-02](gesamt.md#ENE-02)

Verwandt · [TEST-00073](nachweismatrix.md#TEST-00073)

<a id="TEST-00072"></a>

### TEST-00072 · test_m1_ha.py

direkt · [`HeatingEditorTest.test_observe_keeps_registry_identity_over_a_roundtrip_rename`](../../../tests/test_m1_ha.py#L571)

Die Entitätsbindung folgt einer Hin- und Rückumbenennung anhand ihrer Registrierung und bewahrt die früheren IDs als Aliasse.

Prüfbezug · [REQ-SYS-0104](gesamt.md#REQ-SYS-0104)

Verwandt · [TEST-00070](nachweismatrix.md#TEST-00070) · [TEST-00075](nachweismatrix.md#TEST-00075) · [TEST-00347](nachweismatrix.md#TEST-00347)

<a id="TEST-00073"></a>

### TEST-00073 · test_m1_ha.py

direkt · [`HeatingEditorTest.test_observe_conflicting_meter_anchors_require_explicit_selection`](../../../tests/test_m1_ha.py#L587)

Widersprüchliche Zähleranker sperren beide Nachbarintervalle, bis die explizite Auswahl wieder 1 und 19 kWh ergibt.

Prüfbezug · [ENE-02](gesamt.md#ENE-02)

Verwandt · [TEST-00071](nachweismatrix.md#TEST-00071)

<a id="TEST-00074"></a>

### TEST-00074 · test_m1_ha.py

direkt · [`HeatingEditorTest.test_observe_hourly_weather_with_reload_and_invalid_delivery`](../../../tests/test_m1_ha.py#L614)

Stündliche Wetterprognosen ohne Ausgabezeit erhalten den Empfangszeitbezug. Ungültige Punkte zählen als abgelehnt und die gültige aktualisierte Fassung bleibt abrufbar.

Prüfbezug · [HIS-07](gesamt.md#HIS-07)

Verwandt · [TEST-00164](nachweismatrix.md#TEST-00164)

<a id="TEST-00075"></a>

### TEST-00075 · test_m1_ha.py

direkt · [`HeatingEditorTest.test_observe_promotes_renamed_import_candidate_once`](../../../tests/test_m1_ha.py#L678)

Eine bestätigte Übernahme der importierten Bindung führt einmalig zu Version 2 und behält die frühere Entitäts-ID, ohne fremde Herkunft zu ändern.

Prüfbezug · [REQ-SYS-0104](gesamt.md#REQ-SYS-0104)

Verwandt · [TEST-00072](nachweismatrix.md#TEST-00072)

<a id="TEST-00076"></a>

### TEST-00076 · test_m1_ha.py

direkt · [`HeatingEditorTest.test_m4_passive_model_forecast_archive_and_resident_cancel`](../../../tests/test_m1_ha.py#L707)

Sechs Horizonte dokumentieren Datenstand und Vorlaufrevision getrennt. Eine Bewohnerstornierung beendet den laufenden Versuch und bleibt mit Archiv und deaktivierter Freigabe über Reload erhalten.

Prüfbezug · [EST-04](gesamt.md#EST-04) · [SET-05](gesamt.md#SET-05)

Verwandt · [TEST-00164](nachweismatrix.md#TEST-00164) · [TEST-00198](nachweismatrix.md#TEST-00198)

<a id="TEST-00077"></a>

### TEST-00077 · test_m1_ha.py

direkt · [`HeatingEditorTest.test_m4_cancel_preempts_blocked_advance_and_prevents_replay`](../../../tests/test_m1_ha.py#L742)

Die Stornierung stoppt die Pumpe auch bei blockierter Fortschreibung sofort. Die verspätete Operation kann den Versuch nicht fortsetzen.

Prüfbezug · [SET-05](gesamt.md#SET-05) · [NFR-02](gesamt.md#NFR-02)

Verwandt · [TEST-00082](nachweismatrix.md#TEST-00082)

<a id="TEST-00078"></a>

### TEST-00078 · test_m1_ha.py

direkt · [`HeatingEditorTest.test_m5_learning_websocket_roles_generation_and_restart`](../../../tests/test_m1_ha.py#L780)

Die Lern-API meldet fehlende Historie und übernimmt gültige Einstellungen als neue Generation und Basis. Nach HA-Neustart bleiben Parameter, Generation, Profil, Status, Entscheidungen und Zähler erhalten.

Prüfbezug · [LRN-08](gesamt.md#LRN-08) · [UI-06](gesamt.md#UI-06)

Verwandt · [TEST-00004](nachweismatrix.md#TEST-00004) · [TEST-00641](nachweismatrix.md#TEST-00641)

<a id="TEST-00079"></a>

### TEST-00079 · test_m1_ha.py

direkt · [`HeatingEditorTest.test_m5_checkpoint_replays_unacknowledged_outbox_across_generations`](../../../tests/test_m1_ha.py#L859)

Bei nicht erreichbarem Lernjournal bleiben ausstehende Daten generationsübergreifend ohne Verlust vorgemerkt. Ein Sicherheitsstopp bleibt möglich. Nach Wiederherstellung sind die Stichprobenzahlen korrekt und die Datei privat.

Prüfbezug · [NFR-05](gesamt.md#NFR-05) · [LRN-08](gesamt.md#LRN-08)

Verwandt · [TEST-00239](nachweismatrix.md#TEST-00239)

<a id="TEST-00080"></a>

### TEST-00080 · test_m1_ha.py

direkt · [`HeatingEditorTest.test_m5_worker_does_not_block_m3_trip_or_admin_cancellation`](../../../tests/test_m1_ha.py#L929)

Ein laufender Lernjob blockiert weder Pumpenstopp noch Stornierung. Die abgebrochene Anpassung veröffentlicht keinen Kandidaten und ändert das aktive Modell nicht.

Prüfbezug · [NFR-02](gesamt.md#NFR-02) · [LRN-01](gesamt.md#LRN-01)

Verwandt · [TEST-00082](nachweismatrix.md#TEST-00082)

<a id="TEST-00081"></a>

### TEST-00081 · test_m1_ha.py

direkt · [`HeatingEditorTest.test_m3_virtual_commission_control_and_restart`](../../../tests/test_m1_ha.py#L1021)

Erfolgreiche virtuelle Qualifikation ermöglicht Fallback und einen geplanten Impuls. Eine Störung schaltet aus, übersteht Neustart und wird erst nach Rücksetzung verlassen.

Prüfbezug · [ARC-04](gesamt.md#ARC-04) · [REQ-SAFE-0102](gesamt.md#REQ-SAFE-0102) · [REQ-SAFE-0103](gesamt.md#REQ-SAFE-0103)

Verwandt · [TEST-00475](nachweismatrix.md#TEST-00475)

<a id="TEST-00082"></a>

### TEST-00082 · test_m1_ha.py

direkt · [`HeatingEditorTest.test_m3_priority_stop_during_blocked_checkpoint`](../../../tests/test_m1_ha.py#L1074)

Ein Vorlaufalarm setzt sich bei blockiertem Checkpoint binnen zwei Sekunden durch und bleibt als Aus-Marker nachgewiesen. Der überholte Fortschritt wird verworfen.

Prüfbezug · [NFR-02](gesamt.md#NFR-02) · [REQ-SAFE-0100](gesamt.md#REQ-SAFE-0100)

Verwandt · [TEST-00077](nachweismatrix.md#TEST-00077) · [TEST-00080](nachweismatrix.md#TEST-00080) · [TEST-00093](nachweismatrix.md#TEST-00093) · [TEST-00479](nachweismatrix.md#TEST-00479)

<a id="TEST-00083"></a>

### TEST-00083 · test_m1_ha.py

direkt · [`HeatingEditorTest.test_m3_independent_backup_sensor_trip_through_ha`](../../../tests/test_m1_ha.py#L1121)

Der qualifizierte unabhängige Ersatzsensor übernimmt den Vorlaufkanal und löst bei Übertemperatur den verriegelten Pumpenstopp aus, auch nach Neustart sichtbar.

Prüfbezug · [SAFE-05](gesamt.md#SAFE-05)

Verwandt · [TEST-00153](nachweismatrix.md#TEST-00153) · [TEST-00155](nachweismatrix.md#TEST-00155)

<a id="TEST-00084"></a>

### TEST-00084 · test_m1_ha.py

direkt · [`HeatingEditorTest.test_m3_unload_waits_for_confirmed_stop`](../../../tests/test_m1_ha.py#L1150)

Entladen scheitert, solange Pumpen-Aus nicht bestätigt ist, und hält den Ventilweg offen. Nach bestätigter Abschaltung kann das Gerät entladen werden.

Prüfbezug · [SAFE-07](gesamt.md#SAFE-07)

Verwandt · [TEST-00102](nachweismatrix.md#TEST-00102) · [TEST-00112](nachweismatrix.md#TEST-00112) · [TEST-00471](nachweismatrix.md#TEST-00471)

<a id="TEST-00085"></a>

### TEST-00085 · test_m1_ha.py

direkt · [`HeatingEditorTest.test_m3_windows_reach_effective_targets_and_observe`](../../../tests/test_m1_ha.py#L1179)

Langlüftung senkt den Nominalwert um 2 K. Der OBSERVE-Bericht enthält synthetische Herkunft und löst keinen Aktordienst aus.

Prüfbezug · [VNT-04](gesamt.md#VNT-04)

Verwandt · [TEST-00001](nachweismatrix.md#TEST-00001)

<a id="TEST-00086"></a>

### TEST-00086 · test_m1_ha.py

direkt · [`HeatingEditorTest.test_m3_overlapping_safety_events_persist_during_trip_marker_cleanup`](../../../tests/test_m1_ha.py#L1199)

Hardware-Interlock und Oberflächenübertemperatur bleiben beide im dauerhaften Stand, wenn ein weiterer Alarm beim Bereinigen des Abschaltmarkers eintrifft.

Prüfbezug · [NFR-05](gesamt.md#NFR-05) · [REQ-SAFE-0101](gesamt.md#REQ-SAFE-0101)

Verwandt · [TEST-00129](nachweismatrix.md#TEST-00129)

<a id="TEST-00087"></a>

### TEST-00087 · test_m1_ha.py

direkt · [`HeatingEditorTest.test_m3_timed_out_plan_never_replaces_operating_checkpoint`](../../../tests/test_m1_ha.py#L1241)

Ein zeitlich gescheiterter Plan ersetzt weder den aktiven Laufzustand noch den gespeicherten Ablauf.

Prüfbezug · [NFR-05](gesamt.md#NFR-05) · [REQ-SYS-0103](gesamt.md#REQ-SYS-0103)

Verwandt · [TEST-00100](nachweismatrix.md#TEST-00100)

<a id="TEST-00088"></a>

### TEST-00088 · test_m1_ha.py

direkt · [`HeatingEditorTest.test_m4_model_publication_rejects_forecast_after_clock_advance`](../../../tests/test_m1_ha.py#L1287)

Ein während der Prognose fortgeschriebener Uhrstand führt zum aktuellen Snapshot mit superseded und unterdrückt den älteren Prognosebericht.

Prüfbezug · [EST-04](gesamt.md#EST-04)

Verwandt · [TEST-00089](nachweismatrix.md#TEST-00089) · [TEST-00090](nachweismatrix.md#TEST-00090) · [TEST-00091](nachweismatrix.md#TEST-00091)

<a id="TEST-00089"></a>

### TEST-00089 · test_m1_ha.py

direkt · [`HeatingEditorTest.test_m4_model_publication_rejects_forecast_after_supply_change`](../../../tests/test_m1_ha.py#L1290)

Ein neuer manueller Vorlauf während der Berechnung verdrängt den alten Prognosebericht. Die Antwort verweist auf den aktualisierten Veröffentlichungsstand.

Prüfbezug · [EST-04](gesamt.md#EST-04)

Verwandt · [TEST-00088](nachweismatrix.md#TEST-00088)

<a id="TEST-00090"></a>

### TEST-00090 · test_m1_ha.py

direkt · [`HeatingEditorTest.test_m4_model_publication_rejects_forecast_after_site_change`](../../../tests/test_m1_ha.py#L1293)

Nach einer Profiländerung während des Prognoselaufs liefert die alte Anfrage superseded samt aktuellem Snapshot und keinen veralteten Bericht.

Prüfbezug · [EST-04](gesamt.md#EST-04)

Verwandt · [TEST-00088](nachweismatrix.md#TEST-00088)

<a id="TEST-00091"></a>

### TEST-00091 · test_m1_ha.py

direkt · [`HeatingEditorTest.test_m4_model_publication_rejects_forecast_after_plan_change`](../../../tests/test_m1_ha.py#L1296)

Ein während des Prognoselaufs akzeptierter Ersatzplan verdrängt den alten Bericht. Die nächste Anfrage archiviert aktuelle Plan-ID, Vorlaufrevision und Ausgabezeit.

Prüfbezug · [EST-04](gesamt.md#EST-04)

Verwandt · [TEST-00088](nachweismatrix.md#TEST-00088)

<a id="TEST-00092"></a>

### TEST-00092 · test_m1_ha.py

direkt · [`HeatingEditorTest.test_m6_rest_protocol_services_and_persistent_observations`](../../../tests/test_m1_ha.py#L1400)

HTTP authentifiziert und autorisiert den Zugriff, liefert strukturierte Fehler, dedupliziert identische CO₂-Ereignisse und weist die Wiederverwendung einer Ereignis-ID mit anderer Nutzlast ab.

Prüfbezug · [API-04](gesamt.md#API-04) · [API-05](gesamt.md#API-05) · [REQ-DAT-0100](gesamt.md#REQ-DAT-0100) · [REQ-OPS-0100](gesamt.md#REQ-OPS-0100) · [REQ-OPS-0101](gesamt.md#REQ-OPS-0101) · [REQ-OPS-0102](gesamt.md#REQ-OPS-0102)

<a id="TEST-00093"></a>

### TEST-00093 · test_m1_ha.py

direkt · [`HeatingEditorTest.test_m6_regular_replanning_and_safety_during_a_slow_plan`](../../../tests/test_m1_ha.py#L1502)

Die Neuplanung läuft im 300-Sekunden-Takt und bei Eingabeänderung. Während einer langsamen Planung schaltet die Pumpe binnen zwei Sekunden sicher ab und der überholte Plan wird verworfen.

Prüfbezug · [MPC-02](gesamt.md#MPC-02) · [NFR-02](gesamt.md#NFR-02)

Verwandt · [TEST-00082](nachweismatrix.md#TEST-00082)

<a id="TEST-00094"></a>

### TEST-00094 · test_m3_actuation.py

direkt · [`test_adapter_idempotency_retry_deadline_and_receipt_generation`](../../../tests/test_m3_actuation.py#L51)

Doppelte Befehle ändern nichts, Quittung und elektrischer Zustand sind getrennt und alte oder abgelaufene Befehle werden verworfen. Wiederholungen enden spätestens nach drei Versuchen.

Prüfbezug · [ACT-05](gesamt.md#ACT-05) · [ACT-06](gesamt.md#ACT-06)

<a id="TEST-00095"></a>

### TEST-00095 · test_m3_actuation.py

direkt · [`test_modes_polarity_and_unqualified_mode`](../../../tests/test_m3_actuation.py#L77)

EXTERNAL_DUTY schreibt 40 Prozent einmal und bildet NO/NC entgegengesetzt ab. Externe Phase und Laufzeit bleiben unbekannt. Unqualifizierte interne Endpunkte schreiben nicht.

Prüfbezug · [ACT-01](gesamt.md#ACT-01) · [ACT-02](gesamt.md#ACT-02) · [ACT-04](gesamt.md#ACT-04) · [PMP-04](gesamt.md#PMP-04) · [REQ-ACT-0101](gesamt.md#REQ-ACT-0101) · [REQ-ACT-0102](gesamt.md#REQ-ACT-0102)

<a id="TEST-00096"></a>

### TEST-00096 · test_m3_actuation.py

direkt · [`test_internal_period_scales_real_duration`](../../../tests/test_m3_actuation.py#L101)

Bei 40 Prozent liegen die Schaltflanken unabhängig von der konfigurierten Periodenlänge exakt bei Start und 0,4 Perioden.

Prüfbezug · [PWM-01](gesamt.md#PWM-01) · [PMP-01](gesamt.md#PMP-01) · [ACT-03](gesamt.md#ACT-03)

Verwandt · [TEST-00097](nachweismatrix.md#TEST-00097) · [TEST-00448](nachweismatrix.md#TEST-00448)

<a id="TEST-00097"></a>

### TEST-00097 · test_m3_actuation.py

direkt · [`test_two_hundred_periods_with_bounded_journal`](../../../tests/test_m3_actuation.py#L111)

In 200 Perioden erzeugen 0 und 1 % keinen Start, 40 % erzeugen 200 Starts mit 48 s je abgeschlossener Periode. Bei 100 % gibt es einen Start und Dauerbetrieb bis OFF. Das Journal enthält höchstens 1024 Einträge.

Prüfbezug · [PWM-01](gesamt.md#PWM-01) · [NFR-03](gesamt.md#NFR-03)

Verwandt · [TEST-00096](nachweismatrix.md#TEST-00096)

<a id="TEST-00098"></a>

### TEST-00098 · test_m3_actuation.py

direkt · [`test_start_strategy_does_not_change_physical_delay`](../../../tests/test_m3_actuation.py#L133)

Die Strategiewahl verschiebt den Pumpenstart, aber bei noch geschlossenem Ventil bleiben Stellung und Durchfluss auch mit laufender Pumpe null.

Prüfbezug · [PMP-03](gesamt.md#PMP-03) · [PMP-04](gesamt.md#PMP-04) · [DEF-03](gesamt.md#DEF-03)

Verwandt · [TEST-00130](nachweismatrix.md#TEST-00130)

<a id="TEST-00099"></a>

### TEST-00099 · test_m3_actuation.py

direkt · [`test_strict_flow_never_selects_warm_extra_group_and_weights_capacities`](../../../tests/test_m3_actuation.py#L146)

Bei fehlendem Mindestdurchfluss startet die Pumpe nicht und ergänzt keinen zu warmen Kreis. Durchflussanteile folgen überprüften Kapazitätsverhältnissen.

Prüfbezug · [HYD-03](gesamt.md#HYD-03) · [HYD-05](gesamt.md#HYD-05)

Verwandt · [TEST-00126](nachweismatrix.md#TEST-00126)

<a id="TEST-00100"></a>

### TEST-00100 · test_m3_actuation.py

direkt · [`test_lease_identity_expiry_and_fallback_shared_period`](../../../tests/test_m3_actuation.py#L165)

Falsche Instanz, Konfiguration, Frist und unzulässige Gruppe werden abgelehnt. Nach Ablauf des akzeptierten Plans nutzt Fallback erst den nächsten gemeinsamen Periodenstart.

Prüfbezug · [RUN-02](gesamt.md#RUN-02) · [REQ-SYS-0103](gesamt.md#REQ-SYS-0103)

Verwandt · [TEST-00087](nachweismatrix.md#TEST-00087) · [TEST-00101](nachweismatrix.md#TEST-00101) · [TEST-00660](nachweismatrix.md#TEST-00660)

<a id="TEST-00101"></a>

### TEST-00101 · test_m3_actuation.py

direkt · [`test_restart_clears_lease_and_preserves_simulated_motion_and_spent_slot`](../../../tests/test_m3_actuation.py#L183)

Ein Neustart invalidiert die Ausführungsfreigabe und beendet den Pumpenimpuls, bewahrt aber Ventilbewegung und den verbrauchten Periodenslot.

Prüfbezug · [RUN-01](gesamt.md#RUN-01) · [HYD-06](gesamt.md#HYD-06)

Verwandt · [TEST-00100](nachweismatrix.md#TEST-00100) · [TEST-00121](nachweismatrix.md#TEST-00121) · [TEST-00427](nachweismatrix.md#TEST-00427) · [TEST-00474](nachweismatrix.md#TEST-00474) · [TEST-00476](nachweismatrix.md#TEST-00476)

<a id="TEST-00102"></a>

### TEST-00102 · test_m3_actuation.py

direkt · [`test_latched_fault_stops_and_keeps_needed_path_until_off_feedback`](../../../tests/test_m3_actuation.py#L203)

Der sofortige Aus-Befehl verriegelt bei Störung. Erst bestätigtes Pumpen-Aus erlaubt das Schließen des benötigten Ventilwegs.

Prüfbezug · [SAFE-07](gesamt.md#SAFE-07) · [REQ-SAFE-0100](gesamt.md#REQ-SAFE-0100) · [REQ-SAFE-0101](gesamt.md#REQ-SAFE-0101)

Verwandt · [TEST-00084](nachweismatrix.md#TEST-00084) · [TEST-00471](nachweismatrix.md#TEST-00471)

<a id="TEST-00103"></a>

### TEST-00103 · test_m3_actuation.py

direkt · [`test_observe_exclusive_authority_and_three_external_conflicts`](../../../tests/test_m3_actuation.py#L226)

Ein konkurrierender Eigentümer wird abgewiesen, OBSERVE bleibt ohne Befehle, und drei externe Konflikte verriegeln die Pumpe im Fehlerzustand.

Prüfbezug · [ARC-04](gesamt.md#ARC-04) · [ARC-05](gesamt.md#ARC-05)

Verwandt · [TEST-00113](nachweismatrix.md#TEST-00113) · [TEST-00477](nachweismatrix.md#TEST-00477)

<a id="TEST-00104"></a>

### TEST-00104 · test_m3_actuation.py

direkt · [`test_clock_jump_keeps_period_and_invalidates_future_plan`](../../../tests/test_m3_actuation.py#L246)

Ein großer Zeitsprung erhöht die Generation und verwirft den Zukunftsplan bei unveränderter Periodenbasis. Der nächste Start folgt der erhaltenen Periode.

Prüfbezug · [TIM-03](gesamt.md#TIM-03)

<a id="TEST-00105"></a>

### TEST-00105 · test_m3_actuation.py

direkt · [`test_period_change_waits_for_boundary_and_external_phase_stays_unknown`](../../../tests/test_m3_actuation.py#L264)

Die interne Periodendauer wechselt erst an der sicheren Grenzstelle. Im externen Modus bleiben Phase und unbestätigte Periodenänderung als solche sichtbar.

Prüfbezug · [REQ-ACT-0100](gesamt.md#REQ-ACT-0100) · [REQ-ACT-0101](gesamt.md#REQ-ACT-0101) · [ACT-03](gesamt.md#ACT-03)

Verwandt · [TEST-00116](nachweismatrix.md#TEST-00116) · [TEST-00449](nachweismatrix.md#TEST-00449)

<a id="TEST-00106"></a>

### TEST-00106 · test_m3_actuation.py

direkt · [`test_qualification_checks_actual_endpoint_trace_and_default_times`](../../../tests/test_m3_actuation.py#L283)

Das stromlos offene Ventil erhält bei logisch 0 den elektrischen Wert 100 %. Die obere Bereitschaftszeit beträgt 540 s. Fehlende Pumpenquittung verhindert Qualifikation und Moduswechsel.

Prüfbezug · [ACT-04](gesamt.md#ACT-04) · [DEF-02](gesamt.md#DEF-02) · [SET-04](gesamt.md#SET-04) · [ACT-07](gesamt.md#ACT-07)

Verwandt · [TEST-00125](nachweismatrix.md#TEST-00125)

<a id="TEST-00107"></a>

### TEST-00107 · test_m3_actuation.py

direkt · [`test_preopening_in_spent_period_remains_part_of_same_physical_sequence`](../../../tests/test_m3_actuation.py#L298)

Voröffnung im schon verbrauchten Periodenslot bewegt das Ventil bei stehender Pumpe. Zum folgenden zulässigen Start bleibt der zugehörige Plan wirksam.

Prüfbezug · [PWM-04](gesamt.md#PWM-04) · [PMP-05](gesamt.md#PMP-05)

Verwandt · [TEST-00108](nachweismatrix.md#TEST-00108)

<a id="TEST-00108"></a>

### TEST-00108 · test_m3_actuation.py

direkt · [`test_revised_preparation_preserves_unfinished_valve_motion`](../../../tests/test_m3_actuation.py#L313)

Die Vorbereitungsrevision schließt den abgewählten Weg ab seiner tatsächlichen Teilöffnung und beginnt gleichzeitig die Bewegung des neu gewählten Ventils.

Prüfbezug · [HYD-06](gesamt.md#HYD-06) · [PWM-03](gesamt.md#PWM-03)

Verwandt · [TEST-00107](nachweismatrix.md#TEST-00107)

<a id="TEST-00109"></a>

### TEST-00109 · test_m3_actuation.py

direkt · [`test_external_group_switch_confirms_off_before_next_group_start`](../../../tests/test_m3_actuation.py#L334)

Der externe Gruppenwechsel fordert 40, 0 und erneut 40 Prozent an, öffnet den neuen Kreis aber erst nach bestätigtem Pumpen-Aus.

Prüfbezug · [HYD-04](gesamt.md#HYD-04)

<a id="TEST-00110"></a>

### TEST-00110 · test_m3_actuation.py

direkt · [`test_no_flow_limit_and_minimum_pause_prevent_unqualified_starts`](../../../tests/test_m3_actuation.py#L353)

Beim Nullflusslimit stoppt der Impuls nach 12 s mit eindeutiger Ursache. Eine erforderliche Mindestpause verschiebt den Wiederanlauf auf die übernächste Periode.

Prüfbezug · [PMP-02](gesamt.md#PMP-02) · [PWM-06](gesamt.md#PWM-06)

Verwandt · [TEST-00464](nachweismatrix.md#TEST-00464)

<a id="TEST-00111"></a>

### TEST-00111 · test_m3_actuation.py

direkt · [`test_independent_watchdog_and_explicit_reconciliation`](../../../tests/test_m3_actuation.py#L365)

Der unabhängige virtuelle Watchdog beendet den Pumpenlauf bei Steuerungsausfall zur Frist ohne weiteren Softwarebefehl und verlangt expliziten Abgleich.

Prüfbezug · [SAFE-08](gesamt.md#SAFE-08) · [RUN-01](gesamt.md#RUN-01)

Verwandt · [TEST-00472](nachweismatrix.md#TEST-00472) · [TEST-00473](nachweismatrix.md#TEST-00473)

<a id="TEST-00112"></a>

### TEST-00112 · test_m3_actuation.py

direkt · [`test_standstill_retries_after_failed_off_with_own_evidence`](../../../tests/test_m3_actuation.py#L379)

Ein fehlgeschlagener Aus-Befehl gilt nicht als Standstill. Der spätere Wiederholungsversuch bestätigt Pumpen-Aus anhand eigener Rückmeldung.

Prüfbezug · [SAFE-07](gesamt.md#SAFE-07)

Verwandt · [TEST-00084](nachweismatrix.md#TEST-00084) · [TEST-00471](nachweismatrix.md#TEST-00471)

<a id="TEST-00113"></a>

### TEST-00113 · test_m3_actuation.py

direkt · [`test_explicit_transition_to_observe_writes_nothing_and_preserves_latch`](../../../tests/test_m3_actuation.py#L397)

Wechsel zu OBSERVE schreibt keine Aktoren und lässt die vorhandene Störung mit ihrem Frostwarnungsgrund verriegelt.

Prüfbezug · [REQ-SAFE-0001](gesamt.md#REQ-SAFE-0001) · [REQ-SAFE-0103](gesamt.md#REQ-SAFE-0103)

Verwandt · [TEST-00103](nachweismatrix.md#TEST-00103)

<a id="TEST-00114"></a>

### TEST-00114 · test_m3_actuation.py

direkt · [`test_invalid_profile_patch_leaves_accepted_active_profile_intact`](../../../tests/test_m3_actuation.py#L408)

Nicht ausführbare Mindestpause und NaN-Duty werden abgewiesen, ohne akzeptiertes Profil oder ausstehende Profiländerung zu verändern.

Prüfbezug · [DEF-05](gesamt.md#DEF-05) · [DEF-06](gesamt.md#DEF-06)

<a id="TEST-00115"></a>

### TEST-00115 · test_m3_actuation.py

direkt · [`test_external_cap_is_checked_against_real_period_without_a_second_pwm`](../../../tests/test_m3_actuation.py#L418)

Das externe Duty-Fallback nutzt die bestätigte reale Periodendauer ohne zweite PWM. Bei unbekannter Periodendauer wird die Freigabe wegen ungeprüfter Laufzeitgrenze verweigert.

Prüfbezug · [ACT-02](gesamt.md#ACT-02) · [RUN-03](gesamt.md#RUN-03) · [REQ-ACT-0101](gesamt.md#REQ-ACT-0101)

<a id="TEST-00116"></a>

### TEST-00116 · test_m3_actuation.py

direkt · [`test_continuous_internal_duty_preserves_one_flank_with_adapter_delay`](../../../tests/test_m3_actuation.py#L429)

Bei 100 Prozent und unveränderter Gruppe bleibt trotz Adapterlatenz über die Periodengrenzen genau eine Einschaltflanke erhalten.

Prüfbezug · [PWM-05](gesamt.md#PWM-05)

Verwandt · [TEST-00105](nachweismatrix.md#TEST-00105) · [TEST-00117](nachweismatrix.md#TEST-00117)

<a id="TEST-00117"></a>

### TEST-00117 · test_m3_actuation.py

direkt · [`test_adjacent_full_duty_control_plans_keep_one_physical_pulse`](../../../tests/test_m3_actuation.py#L437)

Drei angrenzende Vollastpläne derselben Gruppe übergeben die Plan-ID innerhalb eines einzigen physischen Impulses und planen den lückenlosen Stopp zum Ende der letzten Freigabe.

Prüfbezug · [PWM-05](gesamt.md#PWM-05) · [RUN-02](gesamt.md#RUN-02)

Verwandt · [TEST-00116](nachweismatrix.md#TEST-00116) · [TEST-00118](nachweismatrix.md#TEST-00118) · [TEST-00119](nachweismatrix.md#TEST-00119)

<a id="TEST-00118"></a>

### TEST-00118 · test_m3_actuation.py

direkt · [`test_control_handoff_cannot_skip_electrical_stop_point_or_change_groups`](../../../tests/test_m3_actuation.py#L459)

Verspätete oder gruppenverschiedene Nachfolgepläne überspringen den durch Adapterlatenz vorgezogenen elektrischen Aus-Zeitpunkt nicht.

Prüfbezug · [PWM-05](gesamt.md#PWM-05) · [HYD-02](gesamt.md#HYD-02)

Verwandt · [TEST-00117](nachweismatrix.md#TEST-00117) · [TEST-00461](nachweismatrix.md#TEST-00461)

<a id="TEST-00119"></a>

### TEST-00119 · test_m3_actuation.py

direkt · [`test_control_handoff_rejects_late_revision_but_yields_to_safety_stop`](../../../tests/test_m3_actuation.py#L474)

Nach einer fest zugesagten Übergabe wird der verspätete Änderungsantrag abgewiesen. Der unabhängige Sicherheitsstopp schaltet dennoch sofort ab.

Prüfbezug · [RUN-02](gesamt.md#RUN-02) · [REQ-SAFE-0100](gesamt.md#REQ-SAFE-0100) · [REQ-SAFE-0101](gesamt.md#REQ-SAFE-0101)

Verwandt · [TEST-00117](nachweismatrix.md#TEST-00117)

<a id="TEST-00120"></a>

### TEST-00120 · test_m3_actuation.py

direkt · [`test_uncommissioned_profile_cannot_write_after_stop_fault_or_restore`](../../../tests/test_m3_actuation.py#L491)

Ein nicht in Betrieb genommenes Profil erzeugt nach Stopp, Fehler oder Wiederherstellung keine Aktorbefehle und hält die Störung fest.

Prüfbezug · [ARC-04](gesamt.md#ARC-04)

Verwandt · [TEST-00125](nachweismatrix.md#TEST-00125) · [TEST-00477](nachweismatrix.md#TEST-00477)

<a id="TEST-00121"></a>

### TEST-00121 · test_m3_actuation.py

direkt · [`test_active_service_plan_is_exactly_replayable_after_json_round_trip`](../../../tests/test_m3_actuation.py#L501)

Ein angenommener Dienstplan ergibt vor und nach einem JSON-Rundlauf dieselbe Momentaufnahme und denselben späteren Ablauf.

Prüfbezug · [NFR-08](gesamt.md#NFR-08)

Verwandt · [TEST-00101](nachweismatrix.md#TEST-00101)

<a id="TEST-00122"></a>

### TEST-00122 · test_m3_actuation.py

direkt · [`test_manual_heat_obeys_requested_lease_and_cannot_restart_a_spent_slot`](../../../tests/test_m3_actuation.py#L513)

Manuelles Heizen verlangt freigegebenen Modus, zulässige Gruppe und Mindestlaufzeit, endet an der angeforderten Frist und startet im verbrauchten Slot nicht erneut.

Prüfbezug · [PWM-06](gesamt.md#PWM-06) · [REQ-SAFE-0103](gesamt.md#REQ-SAFE-0103)

Verwandt · [TEST-00123](nachweismatrix.md#TEST-00123)

<a id="TEST-00123"></a>

### TEST-00123 · test_m3_actuation.py

direkt · [`test_manual_heat_cannot_override_a_new_thermal_limit_even_with_frost`](../../../tests/test_m3_actuation.py#L533)

Ein neuer Messgrenzverstoß erzwingt im manuellen Modus trotz Frostbedarf sofort Pumpen-Aus und dokumentiert die Sicherheitsursache.

Prüfbezug · [SAFE-02](gesamt.md#SAFE-02) · [SAFE-06](gesamt.md#SAFE-06)

Verwandt · [TEST-00122](nachweismatrix.md#TEST-00122)

<a id="TEST-00124"></a>

### TEST-00124 · test_m3_actuation.py

direkt · [`test_active_legacy_controller_and_missing_watchdog_time_each_block_takeover`](../../../tests/test_m3_actuation.py#L552)

Eine noch aktive Altsteuerung oder eine fehlende Watchdog-Frist verhindert jeweils die Übernahme und jeglichen Aktorbefehl.

Prüfbezug · [ARC-03](gesamt.md#ARC-03) · [SAFE-08](gesamt.md#SAFE-08) · [SET-07](gesamt.md#SET-07)

Verwandt · [TEST-00125](nachweismatrix.md#TEST-00125) · [TEST-00473](nachweismatrix.md#TEST-00473) · [TEST-00476](nachweismatrix.md#TEST-00476)

<a id="TEST-00125"></a>

### TEST-00125 · test_m3_actuation.py

direkt · [`test_failed_commissioning_blocks_all_modes_until_a_new_successful_test`](../../../tests/test_m3_actuation.py#L564)

Fehlgeschlagene Qualifikation sperrt alle aktiven Betriebsarten. Ein erneuter erfolgreicher Test gibt frei, eine spätere fehlgeschlagene Prüfung stoppt wieder.

Prüfbezug · [ACT-04](gesamt.md#ACT-04) · [ARC-04](gesamt.md#ARC-04)

Verwandt · [TEST-00106](nachweismatrix.md#TEST-00106) · [TEST-00120](nachweismatrix.md#TEST-00120) · [TEST-00124](nachweismatrix.md#TEST-00124) · [TEST-00477](nachweismatrix.md#TEST-00477)

<a id="TEST-00126"></a>

### TEST-00126 · test_m3_actuation.py

direkt · [`test_strict_flow_uses_slowest_qualified_opening_bound_and_replays_it`](../../../tests/test_m3_actuation.py#L585)

Die Pumpe wartet bis die konservative Ventilkapazitätsuntergrenze den Mindestwert erfüllt. Der Neustand enthält dieselben Schranken und der Öffnungsabbau bleibt nach Auslauf modelliert.

Prüfbezug · [HYD-01](gesamt.md#HYD-01) · [PMP-04](gesamt.md#PMP-04)

Verwandt · [TEST-00099](nachweismatrix.md#TEST-00099) · [TEST-00127](nachweismatrix.md#TEST-00127) · [TEST-00467](nachweismatrix.md#TEST-00467)

<a id="TEST-00127"></a>

### TEST-00127 · test_m3_actuation.py

direkt · [`test_slow_closing_bound_blocks_heating_forbidden_old_group`](../../../tests/test_m3_actuation.py#L609)

Ein verbotener alter Kreis blockiert neue Heizleistung bis zum konservativen Schließnachweis, auch bei kleinerer geschätzter Öffnung und nach Zustandsrundlauf.

Prüfbezug · [HYD-06](gesamt.md#HYD-06) · [COM-03](gesamt.md#COM-03) · [PWM-03](gesamt.md#PWM-03)

Verwandt · [TEST-00126](nachweismatrix.md#TEST-00126) · [TEST-00128](nachweismatrix.md#TEST-00128) · [TEST-00482](nachweismatrix.md#TEST-00482)

<a id="TEST-00128"></a>

### TEST-00128 · test_m3_actuation.py

direkt · [`test_older_checkpoint_without_closing_bound_recovers_conservatively`](../../../tests/test_m3_actuation.py#L643)

Ein alter Zwischenstand ohne obere Schließschranke bewahrt die bisherige Stellschätzung und setzt konservativ vollständige Öffnung als Obergrenze.

Prüfbezug · [NFR-05](gesamt.md#NFR-05) · [PMP-04](gesamt.md#PMP-04)

Verwandt · [TEST-00127](nachweismatrix.md#TEST-00127)

<a id="TEST-00129"></a>

### TEST-00129 · test_m3_actuation.py

direkt · [`test_overlapping_fault_sources_survive_restart_independently`](../../../tests/test_m3_actuation.py#L654)

Zwei unabhängige Störursachen überstehen den Neustart. Die Rücksetzung scheitert bis beide Quellen freigegeben sind.

Prüfbezug · [REQ-SAFE-0101](gesamt.md#REQ-SAFE-0101) · [REQ-SAFE-0102](gesamt.md#REQ-SAFE-0102)

Verwandt · [TEST-00086](nachweismatrix.md#TEST-00086) · [TEST-00475](nachweismatrix.md#TEST-00475) · [TEST-00488](nachweismatrix.md#TEST-00488)

<a id="TEST-00130"></a>

### TEST-00130 · test_m3_actuation.py

direkt · [`test_plan_can_choose_adaptive_start_fraction_only_for_internal_adaptive_profile`](../../../tests/test_m3_actuation.py#L667)

Adaptive Anteile erzeugen Starts bei 0, 18 und 35 s. Feste und externe Strategien lehnen den Parameter ab, ebenso einen booleschen Wert.

Prüfbezug · [PMP-03](gesamt.md#PMP-03)

Verwandt · [TEST-00098](nachweismatrix.md#TEST-00098) · [TEST-00131](nachweismatrix.md#TEST-00131)

<a id="TEST-00131"></a>

### TEST-00131 · test_m3_actuation.py

direkt · [`test_adaptive_request_checkpoint_keeps_preparation_and_loads_legacy_fields`](../../../tests/test_m3_actuation.py#L687)

Die laufende Vorbereitung mit adaptivem Startanteil übersteht einen exakten Zustandsrundlauf. Ältere Daten ohne Feld laden mit keinem vorbereiteten Anteil.

Prüfbezug · [NFR-05](gesamt.md#NFR-05)

Verwandt · [TEST-00130](nachweismatrix.md#TEST-00130)

<a id="TEST-00132"></a>

### TEST-00132 · test_m3_fallback.py

direkt · [`test_at28_original_edges_threshold_and_reload_during_close_debounce`](../../../tests/test_m3_fallback.py#L26)

Nach Öffnungsentprellung bleibt die ursprüngliche Flanke 100 erhalten. Ein Neustand mitten in der Schließentprellung behält den vorherigen Regimewechsel und berechnet die Erholungsfrist ab bestätigtem Schließen.

Prüfbezug · [VNT-01](gesamt.md#VNT-01) · [REQ-COM-0106](gesamt.md#REQ-COM-0106) · [REQ-COM-0107](gesamt.md#REQ-COM-0107) · [REQ-COM-0108](gesamt.md#REQ-COM-0108)

Verwandt · [TEST-00133](nachweismatrix.md#TEST-00133) · [TEST-00134](nachweismatrix.md#TEST-00134) · [TEST-00421](nachweismatrix.md#TEST-00421)

<a id="TEST-00133"></a>

### TEST-00133 · test_m3_fallback.py

direkt · [`test_at28_overlapping_contacts_and_config_changes_keep_one_frozen_timer`](../../../tests/test_m3_fallback.py#L46)

Weitere Kontakte behalten dieselbe Episode und deren eingefrorene 1200-s-Schwelle. Erst darüber wird die Lüftung lang. Eine neue Episode erhält den geänderten Schwellenwert.

Prüfbezug · [VNT-01](gesamt.md#VNT-01) · [DEF-06](gesamt.md#DEF-06)

Verwandt · [TEST-00132](nachweismatrix.md#TEST-00132) · [TEST-00134](nachweismatrix.md#TEST-00134)

<a id="TEST-00134"></a>

### TEST-00134 · test_m3_fallback.py

direkt · [`test_at28_pending_last_close_blocks_escalation_and_reopen_retains_episode`](../../../tests/test_m3_fallback.py#L71)

Ausstehendes Schließen unterdrückt die Eskalation. Wiederöffnen während der Entprellung setzt dieselbe Episode mit alter Startflanke fort.

Prüfbezug · [REQ-COM-0106](gesamt.md#REQ-COM-0106)

Verwandt · [TEST-00132](nachweismatrix.md#TEST-00132) · [TEST-00133](nachweismatrix.md#TEST-00133) · [TEST-00135](nachweismatrix.md#TEST-00135) · [TEST-00423](nachweismatrix.md#TEST-00423)

<a id="TEST-00135"></a>

### TEST-00135 · test_m3_fallback.py

direkt · [`test_at28_overlapping_raw_open_does_not_close_episode_during_open_debounce`](../../../tests/test_m3_fallback.py#L84)

Ein schon roh wieder offener überlappender Kontakt hält die Episode während seiner Öffnungsentprellung aufrecht und lässt sie mit der alten Startflanke lang werden.

Prüfbezug · [REQ-COM-0106](gesamt.md#REQ-COM-0106)

Verwandt · [TEST-00134](nachweismatrix.md#TEST-00134)

<a id="TEST-00136"></a>

### TEST-00136 · test_m3_fallback.py

direkt · [`test_at29_unobserved_opening_is_unknown_after_restart_and_recovers_on_closed`](../../../tests/test_m3_fallback.py#L98)

Eine beim Neustart nicht belegte Öffnung bleibt unbekannt und ohne Episode. Erst ein bestätigtes Schließen und eine spätere neue Flanke erlauben wieder Kurzlüftung.

Prüfbezug · [DAT-02](gesamt.md#DAT-02) · [REQ-COM-0107](gesamt.md#REQ-COM-0107)

Verwandt · [TEST-00137](nachweismatrix.md#TEST-00137)

<a id="TEST-00137"></a>

### TEST-00137 · test_m3_fallback.py

direkt · [`test_at29_loss_of_last_known_contact_does_not_backdate_long_ventilation`](../../../tests/test_m3_fallback.py#L118)

Der Verlust des letzten bekannten Kontakts wird unbekannt und startet die ursprüngliche Episode nicht rückwirkend neu. Bestätigtes Schließen geht in Erholung über.

Prüfbezug · [REQ-COM-0107](gesamt.md#REQ-COM-0107)

Verwandt · [TEST-00136](nachweismatrix.md#TEST-00136)

<a id="TEST-00138"></a>

### TEST-00138 · test_m3_fallback.py

direkt · [`test_at28_counterfactual_preserves_independent_program_demand_in_coupled_rooms`](../../../tests/test_m3_fallback.py#L133)

Die Abkühlung im Nachbarraum erzeugt keinen Zusatzbedarf. Ein unabhängiger Programmwechsel wirkt dennoch. Langlüftung senkt nur das Ziel des geöffneten Raums.

Prüfbezug · [VNT-04](gesamt.md#VNT-04) · [REQ-COM-0103](gesamt.md#REQ-COM-0103) · [REQ-COM-0104](gesamt.md#REQ-COM-0104)

Verwandt · [TEST-00139](nachweismatrix.md#TEST-00139) · [TEST-00424](nachweismatrix.md#TEST-00424)

<a id="TEST-00139"></a>

### TEST-00139 · test_m3_fallback.py

direkt · [`test_at28_local_fallback_freezes_coupled_demand_through_reference_temperature_change`](../../../tests/test_m3_fallback.py#L156)

Der Rückfall hält die Lüftungsreferenz über eine abfallende Temperatur fest und wird erst bei tatsächlicher Programmerhöhung wieder bedarfsaktiv.

Prüfbezug · [RUN-03](gesamt.md#RUN-03) · [REQ-COM-0105](gesamt.md#REQ-COM-0105)

Verwandt · [TEST-00138](nachweismatrix.md#TEST-00138) · [TEST-00140](nachweismatrix.md#TEST-00140) · [TEST-00141](nachweismatrix.md#TEST-00141)

<a id="TEST-00140"></a>

### TEST-00140 · test_m3_fallback.py

direkt · [`test_at11_optimizer_loss_during_short_ventilation_restores_the_original_demand`](../../../tests/test_m3_fallback.py#L167)

Nach Verlust des Optimierers rekonstruiert Fallback den ursprünglichen Kurzlüftungsbedarf aus der gehaltenen Referenz, statt den durch Abkühlung gestiegenen Bedarf zu übernehmen.

Prüfbezug · [RUN-03](gesamt.md#RUN-03) · [REQ-COM-0105](gesamt.md#REQ-COM-0105)

Verwandt · [TEST-00139](nachweismatrix.md#TEST-00139)

<a id="TEST-00141"></a>

### TEST-00141 · test_m3_fallback.py

direkt · [`test_at11_missing_shadow_holds_request_and_uses_start_sample_for_program_change`](../../../tests/test_m3_fallback.py#L181)

Ohne Schattenprognose bleibt der Bedarf aus der Startmessung für Programmwechsel verfügbar, während die tatsächlich gemessene Übertemperatur weiterhin sperrt.

Prüfbezug · [COM-03](gesamt.md#COM-03) · [REQ-COM-0105](gesamt.md#REQ-COM-0105)

Verwandt · [TEST-00139](nachweismatrix.md#TEST-00139)

<a id="TEST-00142"></a>

### TEST-00142 · test_m3_fallback.py

direkt · [`test_at11_nominal_hysteresis_trend_coasting_and_missing_room_temperature`](../../../tests/test_m3_fallback.py#L199)

Nominalhysterese hält zulässigen Bedarf, Nachwärmetrends und geplantes Auslaufen sperren ihn, und bei fehlender Raumtemperatur bleibt der Raum nicht freigegeben.

Prüfbezug · [RUN-03](gesamt.md#RUN-03) · [RUN-04](gesamt.md#RUN-04) · [COM-03](gesamt.md#COM-03)

Verwandt · [TEST-00143](nachweismatrix.md#TEST-00143) · [TEST-00157](nachweismatrix.md#TEST-00157)

<a id="TEST-00143"></a>

### TEST-00143 · test_m3_fallback.py

direkt · [`test_at11_fallback_requires_valid_residual_heat_and_reports_bounded_pulse`](../../../tests/test_m3_fallback.py#L220)

Ohne brauchbare Nachwärme oder Raumtemperatur ist kein Heizimpuls zulässig. Bei vollständigen Daten wird der Impuls auf 600 s begrenzt.

Prüfbezug · [RUN-03](gesamt.md#RUN-03) · [RUN-04](gesamt.md#RUN-04)

Verwandt · [TEST-00142](nachweismatrix.md#TEST-00142)

<a id="TEST-00144"></a>

### TEST-00144 · test_m3_fallback.py

direkt · [`test_at29_party_ends_recovery_uses_current_band_and_real_stored_heat`](../../../tests/test_m3_fallback.py#L232)

Langlüftung verwendet Absenkung bei unveränderten Offsets und Anlagengrenze. Erholung verwendet den regulären Plan nach dem Partyende, respektiert Nachwärme und meldet das Restdefizit danach.

Prüfbezug · [VNT-04](gesamt.md#VNT-04) · [VNT-05](gesamt.md#VNT-05) · [OVR-04](gesamt.md#OVR-04)

Verwandt · [TEST-00193](nachweismatrix.md#TEST-00193)

<a id="TEST-00145"></a>

### TEST-00145 · test_m3_fallback.py

direkt · [`test_at34_deficits_are_independent_and_report_actual_substitutes`](../../../tests/test_m3_fallback.py#L257)

Fehlendes Wetter führt zu unsicherer Persistenz und fehlender Pumpenstrom zu Laufzeitkosten. Luft-, Präsenz- und Energieeinschränkungen bleiben getrennt, empirisches Lernen bleibt ohne Rohrlänge verfügbar.

Prüfbezug · [RUN-05](gesamt.md#RUN-05) · [DEF-04](gesamt.md#DEF-04)

<a id="TEST-00146"></a>

### TEST-00146 · test_m3_fallback.py

direkt · [`test_legacy_window_migration_preserves_confirmed_episode_and_recovery_end`](../../../tests/test_m3_fallback.py#L273)

Eine Altspeicherung bewahrt ursprüngliche bestätigte Öffnung und absolute Erholungsfrist.

Prüfbezug · [NFR-05](gesamt.md#NFR-05) · [REQ-COM-0107](gesamt.md#REQ-COM-0107)

<a id="TEST-00147"></a>

### TEST-00147 · test_m3_fallback.py

direkt · [`test_vnt06_elapsed_and_deficit_partition_counts_every_observed_second_once`](../../../tests/test_m3_fallback.py#L284)

Die Lüftungsauswertung ordnet jede beobachtete Sekunde samt Mindestzieldefizit genau einem Regime zu und führt Öffnungs-, unbekannte und Schließflanken getrennt.

Prüfbezug · [VNT-06](gesamt.md#VNT-06)

Verwandt · [TEST-00148](nachweismatrix.md#TEST-00148)

<a id="TEST-00148"></a>

### TEST-00148 · test_m3_fallback.py

direkt · [`test_vnt06_bounded_transition_and_edge_histories_retain_all_cumulative_time`](../../../tests/test_m3_fallback.py#L329)

Beide Ereignislisten halten nur 48 Einträge. Die kumulierten Beobachtungs- und Defizitzeiten zählen weiterhin alle 99 Sekunden.

Prüfbezug · [VNT-06](gesamt.md#VNT-06) · [NFR-03](gesamt.md#NFR-03)

Verwandt · [TEST-00147](nachweismatrix.md#TEST-00147)

<a id="TEST-00149"></a>

### TEST-00149 · test_m3_safety.py

direkt · [`test_safe01_missing_proof_stops_the_running_virtual_pump_and_survives_restart`](../../../tests/test_m3_safety.py#L39)

Verlust jeweils eines Pflichtnachweises führt bei laufender Pumpe sofort zu bestätigtem Aus und verriegelter Störung. Nach Neustart ist zur Rücksetzung erneut ein gültiger Nachweis erforderlich.

Prüfbezug · [SAFE-01](gesamt.md#SAFE-01) · [REQ-SAFE-0102](gesamt.md#REQ-SAFE-0102) · [REQ-SAFE-0103](gesamt.md#REQ-SAFE-0103)

Verwandt · [TEST-00150](nachweismatrix.md#TEST-00150) · [TEST-00151](nachweismatrix.md#TEST-00151) · [TEST-00470](nachweismatrix.md#TEST-00470) · [TEST-00475](nachweismatrix.md#TEST-00475)

<a id="TEST-00150"></a>

### TEST-00150 · test_m3_safety.py

direkt · [`test_safe01_an_unconfirmed_interlock_is_an_independent_urgent_fault`](../../../tests/test_m3_safety.py#L69)

Ein unbestätigter Hardware-Interlock wird als eigener dringender Fehler erkannt und schaltet die Pumpe aus.

Prüfbezug · [SAFE-01](gesamt.md#SAFE-01) · [REQ-SAFE-0100](gesamt.md#REQ-SAFE-0100)

Verwandt · [TEST-00149](nachweismatrix.md#TEST-00149)

<a id="TEST-00151"></a>

### TEST-00151 · test_m3_safety.py

direkt · [`test_safe01_watchdog_mechanism_is_required_for_external_duty_too`](../../../tests/test_m3_safety.py#L77)

Auch im Duty-Betrieb führt eine unbelegte HA-Ausfallstrategie zu einer verriegelten Störung.

Prüfbezug · [SAFE-01](gesamt.md#SAFE-01)

Verwandt · [TEST-00149](nachweismatrix.md#TEST-00149) · [TEST-00470](nachweismatrix.md#TEST-00470)

<a id="TEST-00152"></a>

### TEST-00152 · test_m3_safety.py

direkt · [`test_safe03_surface_without_sensor_requires_two_compatible_independent_proofs`](../../../tests/test_m3_safety.py#L86)

Ohne Bodenfühler müssen abdeckende und unabhängige Vorlaufgrenze vorliegen und übereinstimmen. Mit beiden Nachweisen übernimmt die unabhängige Grenze die Überwachung.

Prüfbezug · [SAFE-03](gesamt.md#SAFE-03)

<a id="TEST-00153"></a>

### TEST-00153 · test_m3_safety.py

direkt · [`test_safe05_qualified_backup_keeps_heat_and_expires_at_its_own_timeout`](../../../tests/test_m3_safety.py#L107)

Der qualifizierte Ersatzkanal hält die Wärmeversorgung bei Primärausfall. Seine eigene Alterungsfrist stoppt die Pumpe. Die Rückkehr des Primärkanals beendet die Verriegelung erst nach Quittierung.

Prüfbezug · [SAFE-05](gesamt.md#SAFE-05)

Verwandt · [TEST-00083](nachweismatrix.md#TEST-00083) · [TEST-00154](nachweismatrix.md#TEST-00154) · [TEST-00155](nachweismatrix.md#TEST-00155)

<a id="TEST-00154"></a>

### TEST-00154 · test_m3_safety.py

direkt · [`test_safe05_each_backup_proof_required_and_primary_loss_grace_is_bounded`](../../../tests/test_m3_safety.py#L135)

Jeder fehlende Ersatznachweis verhindert die Umschaltung. Der letzte Primärwert gilt nur bis zu seiner festen Ausfallfrist.

Prüfbezug · [SAFE-05](gesamt.md#SAFE-05)

Verwandt · [TEST-00153](nachweismatrix.md#TEST-00153)

<a id="TEST-00155"></a>

### TEST-00155 · test_m3_safety.py

direkt · [`test_safe05_hot_primary_or_qualified_backup_is_urgent_and_cannot_be_masked`](../../../tests/test_m3_safety.py#L152)

Heiße Primär- und qualifizierte Ersatzmessungen werden auch bei aktivem jeweils anderem Kanal als dringende Störursachen erkannt und über Neustart erhalten.

Prüfbezug · [SAFE-05](gesamt.md#SAFE-05) · [REQ-SAFE-0100](gesamt.md#REQ-SAFE-0100) · [REQ-SAFE-0101](gesamt.md#REQ-SAFE-0101)

Verwandt · [TEST-00083](nachweismatrix.md#TEST-00083) · [TEST-00153](nachweismatrix.md#TEST-00153)

<a id="TEST-00156"></a>

### TEST-00156 · test_m3_safety.py

direkt · [`test_existing_m3_checkpoint_migrates_with_virtual_preset_and_no_backup_reading`](../../../tests/test_m3_safety.py#L173)

Ein alter virtueller Checkpoint übernimmt den Nachweis der Pumpenausfallstellung und den Primärsensor, während ein früherer Ersatzwert leer bleibt.

Prüfbezug · [NFR-05](gesamt.md#NFR-05) · [SAFE-05](gesamt.md#SAFE-05)

<a id="TEST-00157"></a>

### TEST-00157 · test_m3_safety.py

direkt · [`test_run03_product_fallback_applies_configured_nominal_tolerance`](../../../tests/test_m3_safety.py#L191)

Der Produktrückfall ändert den Heizbedarf entsprechend der konfigurierten nominalen Toleranz.

Prüfbezug · [RUN-03](gesamt.md#RUN-03) · [COM-02](gesamt.md#COM-02)

Verwandt · [TEST-00142](nachweismatrix.md#TEST-00142)

<a id="TEST-00158"></a>

### TEST-00158 · test_m4_identification.py

direkt · [`test_m4_identification_two_separate_virtual_plants_and_structure`](../../../tests/test_m4_identification.py#L15)

Der Fit rekonstruiert relative Multiplikatoren beider synthetischen Anlagen, prüft chronologisch getrennt und verbessert die unabhängige Validierung gegenüber der Referenz.

Prüfbezug · [IDN-01](gesamt.md#IDN-01) · [LRN-04](gesamt.md#LRN-04)

Verwandt · [TEST-00159](nachweismatrix.md#TEST-00159) · [TEST-00160](nachweismatrix.md#TEST-00160)

<a id="TEST-00159"></a>

### TEST-00159 · test_m4_identification.py

direkt · [`test_m4_identification_prior_preserved_at_fit_against_conflicting_data`](../../../tests/test_m4_identification.py#L44)

Fixierter Anwenderwert hat auch bei widersprüchlichen Trainingsdaten Vorrang vor anderen Priors und bleibt trotz sichtbarem Anpassungsfehler unverändert.

Prüfbezug · [IDN-03](gesamt.md#IDN-03) · [DEF-01](gesamt.md#DEF-01)

Verwandt · [TEST-00158](nachweismatrix.md#TEST-00158)

<a id="TEST-00160"></a>

### TEST-00160 · test_m4_identification.py

direkt · [`test_m4_additive_aliases_have_no_individual_candidate_and_spare_axis_is_identified`](../../../tests/test_m4_identification.py#L61)

Additiv abhängige Regressoren erhalten keinen Einzelkandidaten. Eine unabhängige Achse bleibt mit Multiplikator 0,7 schätzbar und ein festgesetzter Parameter löst die Mehrdeutigkeit der übrigen auf.

Prüfbezug · [IDN-01](gesamt.md#IDN-01)

Verwandt · [TEST-00158](nachweismatrix.md#TEST-00158)

<a id="TEST-00161"></a>

### TEST-00161 · test_m4_observer.py

direkt · [`test_robust_measurement_noise_window_drop_and_missing_data`](../../../tests/test_m4_observer.py#L48)

Kaltstart initialisiert Boden und Masse mit breiterem Band. Messrauschen verändert das Gewicht, ein verdächtiger Sprung bleibt als Rohwert gespeichert und eine plausible Fensterabkühlung bleibt verwertbar.

Prüfbezug · [EST-02](gesamt.md#EST-02) · [EST-03](gesamt.md#EST-03)

<a id="TEST-00162"></a>

### TEST-00162 · test_m4_observer.py

direkt · [`test_supply_common_jump_and_opposed_coupling_diagnostics`](../../../tests/test_m4_observer.py#L79)

Ein gleichzeitiger Sprung wird als Vorlaufänderung und gemeinsame Störung erkannt. Entgegengesetzte Räume melden mögliche Kopplungsänderung im unbekannten Störregime.

Prüfbezug · [IDN-04](gesamt.md#IDN-04) · [WAT-06](gesamt.md#WAT-06)

<a id="TEST-00163"></a>

### TEST-00163 · test_m4_observer.py

direkt · [`test_causality_of_measurements_and_open_loop_plan_lease`](../../../tests/test_m4_observer.py#L91)

Erst später bekannte Messungen und Pläne werden abgelehnt. Sechs Horizonte bewerten Wärme nur bis zur Planfrist und zeigen zunehmende Bandbreite.

Prüfbezug · [EST-04](gesamt.md#EST-04) · [EST-05](gesamt.md#EST-05)

Verwandt · [TEST-00164](nachweismatrix.md#TEST-00164) · [TEST-00168](nachweismatrix.md#TEST-00168)

<a id="TEST-00164"></a>

### TEST-00164 · test_m4_observer.py

direkt · [`test_archive_repeated_issue_restart_and_weather_version`](../../../tests/test_m4_observer.py#L115)

Das Wetterarchiv verwendet die bei Ausgabe bekannte Fassung. Identische Prognosen werden einmal geschrieben, spätere Ausgaben getrennt gehalten und bleiben nach Neustart selektierbar.

Prüfbezug · [HIS-07](gesamt.md#HIS-07) · [EST-04](gesamt.md#EST-04)

Verwandt · [TEST-00074](nachweismatrix.md#TEST-00074) · [TEST-00076](nachweismatrix.md#TEST-00076) · [TEST-00163](nachweismatrix.md#TEST-00163) · [TEST-00168](nachweismatrix.md#TEST-00168)

<a id="TEST-00165"></a>

### TEST-00165 · test_m4_observer.py

direkt · [`test_calibration_exact_time_and_independent_verification`](../../../tests/test_m4_observer.py#L142)

Exakt passende, unabhängige Zielmessungen ergeben kalibrierte 4-K-Halbbreite und 0,8 K MAE. Nicht belegte Horizonte bleiben vorläufig beziehungsweise ohne zulässige Istwerte.

Prüfbezug · [EST-05](gesamt.md#EST-05) · [EST-06](gesamt.md#EST-06)

Verwandt · [TEST-00169](nachweismatrix.md#TEST-00169)

<a id="TEST-00166"></a>

### TEST-00166 · test_m4_observer.py

direkt · [`test_m2_replay_boundaries_provenance_receipt_and_weather`](../../../tests/test_m4_observer.py#L181)

Replay startet mit belegter Vormessung, verarbeitet eine Fensterflanke sekundengenau, aktualisiert spätestens alle 60 s und verwendet nur bekannte Wetterdaten. Verspätete Zustellung wird ausgewiesen.

Prüfbezug · [HIS-06](gesamt.md#HIS-06) · [EST-01](gesamt.md#EST-01) · [EST-04](gesamt.md#EST-04)

Verwandt · [TEST-00167](nachweismatrix.md#TEST-00167) · [TEST-00184](nachweismatrix.md#TEST-00184)

<a id="TEST-00167"></a>

### TEST-00167 · test_m4_observer.py

direkt · [`test_m2_replay_versions_and_csv_are_distinct`](../../../tests/test_m4_observer.py#L217)

Ein Replay mit unbestätigter Bindung beginnt ohne brauchbare Messung, übernimmt die bestätigte spätere Messung und hält eine retrospektive Initialisierung separat.

Prüfbezug · [HIS-06](gesamt.md#HIS-06) · [EST-03](gesamt.md#EST-03)

Verwandt · [TEST-00166](nachweismatrix.md#TEST-00166)

<a id="TEST-00168"></a>

### TEST-00168 · test_m4_observer.py

direkt · [`test_forecast_revision_and_known_at_prevent_mixing_models_and_calibration`](../../../tests/test_m4_observer.py#L237)

Das Archiv trennt Modellrevisionen und Kenntniszeit, blendet noch unbekannte Versionen aus und ordnet Kalibrierung dem passenden Modell zu.

Prüfbezug · [EST-04](gesamt.md#EST-04) · [EST-05](gesamt.md#EST-05)

Verwandt · [TEST-00163](nachweismatrix.md#TEST-00163) · [TEST-00164](nachweismatrix.md#TEST-00164) · [TEST-00169](nachweismatrix.md#TEST-00169)

<a id="TEST-00169"></a>

### TEST-00169 · test_m4_observer.py

direkt · [`test_band_regime_is_the_issue_time_class_even_when_the_actual_changes_regime`](../../../tests/test_m4_observer.py#L272)

Bandauswertung und Fehler bleiben beim Kühlregime der Ausgabe, auch wenn zur Zielzeit ein anderes Regime gemessen wird.

Prüfbezug · [EST-06](gesamt.md#EST-06)

Verwandt · [TEST-00165](nachweismatrix.md#TEST-00165) · [TEST-00168](nachweismatrix.md#TEST-00168)

<a id="TEST-00170"></a>

### TEST-00170 · test_m4_physics.py

direkt · [`test_at13_two_mass_analytic_reference_and_convergence`](../../../tests/test_m4_physics.py#L33)

Die analytische Zweimassenreferenz erhält Energie und Temperaturgrenzen und nähert sich bei halbiertem Integrationsschritt mit erwarteter Konvergenz an.

Prüfbezug · [PHY-01](gesamt.md#PHY-01) · [PHY-02](gesamt.md#PHY-02)

Verwandt · [TEST-00171](nachweismatrix.md#TEST-00171) · [TEST-00642](nachweismatrix.md#TEST-00642)

<a id="TEST-00171"></a>

### TEST-00171 · test_m4_physics.py

direkt · [`test_at13_at14_independent_hydronic_plant_with_heat_window_solar_and_pipe`](../../../tests/test_m4_physics.py#L69)

Unabhängige thermisch-hydraulische Referenz und Modell stimmen bei Heiz-, Fenster- und Solarereignissen überein. Exakte Zeitschnitte und Aufteilung der Eintragsenergie bleiben bilanziert.

Prüfbezug · [PHY-02](gesamt.md#PHY-02) · [WAT-02](gesamt.md#WAT-02) · [WAT-03](gesamt.md#WAT-03)

Verwandt · [TEST-00170](nachweismatrix.md#TEST-00170)

<a id="TEST-00172"></a>

### TEST-00172 · test_m4_physics.py

direkt · [`test_at13_separate_floors_joint_circuits_missing_scale_and_uncertainty`](../../../tests/test_m4_physics.py#L129)

Bodenbereiche eines Raums reagieren getrennt und behalten bei Messkorrektur ihre Differenz. Ohne Energieskala werden weder Joule-Eintrag noch absoluter Bilanzrest ausgegeben.

Prüfbezug · [MOD-01](gesamt.md#MOD-01) · [PHY-04](gesamt.md#PHY-04)

<a id="TEST-00173"></a>

### TEST-00173 · test_m4_physics.py

direkt · [`test_at13_boundary_trajectories_solar_fallback_and_invalid_parameters`](../../../tests/test_m4_physics.py#L171)

Gemessene Randtemperaturen und wärmerer Untergrund verändern Luft und Boden plausibel. Ersatzannahmen erhöhen Unsicherheit und ungültige thermische Parameter werden abgewiesen.

Prüfbezug · [PHY-01](gesamt.md#PHY-01) · [MOD-03](gesamt.md#MOD-03) · [MOD-05](gesamt.md#MOD-05)

<a id="TEST-00174"></a>

### TEST-00174 · test_m4_physics.py

direkt · [`test_at14_m3_mechanical_curve_heat_allocation_and_pump_stop`](../../../tests/test_m4_physics.py#L203)

Die mechanische Öffnung folgt der Verzögerungs- und Trägheitsreferenz. Durchfluss teilt sich kapazitätsbegrenzt, der Vorlauf beeinflusst Wärmeeintrag und der Rohrpfad verteilt Wärme.

Prüfbezug · [WAT-01](gesamt.md#WAT-01) · [WAT-02](gesamt.md#WAT-02) · [WAT-03](gesamt.md#WAT-03) · [PMP-04](gesamt.md#PMP-04)

Verwandt · [TEST-00176](nachweismatrix.md#TEST-00176)

<a id="TEST-00175"></a>

### TEST-00175 · test_m4_physics.py

direkt · [`test_at14_sensor_reference_supply_flags_and_ha_topology_restore`](../../../tests/test_m4_physics.py#L257)

Rohrfühleroffset wird aus geeigneter Referenz mit Grenzen geschätzt. Falsche Referenz wird verworfen. Manueller und gemessener Vorlaufwechsel verlangen Neuplanung.

Prüfbezug · [WAT-05](gesamt.md#WAT-05) · [WAT-06](gesamt.md#WAT-06)

Verwandt · [TEST-00199](nachweismatrix.md#TEST-00199)

<a id="TEST-00176"></a>

### TEST-00176 · test_m4_physics.py

thematisch · [`test_at14_combined_circuits_remain_bounded_at_a_fast_floor`](../../../tests/test_m4_physics.py#L294)

Zusammengeschaltete Kreise begrenzen den Boden in der schnellen Referenz auf 35 °C und den dokumentierten Heizeffekt auf 5 K.

Prüfbezug · [WAT-02](gesamt.md#WAT-02) · [SAFE-02](gesamt.md#SAFE-02)

Verwandt · [TEST-00174](nachweismatrix.md#TEST-00174)

<a id="TEST-00177"></a>

### TEST-00177 · test_m4_physics.py

direkt · [`test_at17_observer_open_loop_against_two_independent_plants`](../../../tests/test_m4_physics.py#L307)

Die offene 30-Minuten-Prognose erreicht in zwei unabhängigen Referenzanlagen den Sollfehler und umfasst die jeweilige Wahrheit im Unsicherheitsband.

Prüfbezug · [EST-05](gesamt.md#EST-05)

<a id="TEST-00178"></a>

### TEST-00178 · test_m4_physics_air.py

direkt · [`test_at30_reciprocal_indoor_mixing_reuses_thermal_and_tracer_flows`](../../../tests/test_m4_physics_air.py#L21)

Reziproker Luftaustausch nutzt dieselben Flüsse für Wärme, CO₂ und Feuchte, erhält die Gesamtmengen bis auf den Feuchteeintrag und schließt die Luftmassenbilanz.

Prüfbezug · [MAT-02](gesamt.md#MAT-02) · [MAT-03](gesamt.md#MAT-03)

Verwandt · [TEST-00179](nachweismatrix.md#TEST-00179) · [TEST-00180](nachweismatrix.md#TEST-00180)

<a id="TEST-00179"></a>

### TEST-00179 · test_m4_physics_air.py

direkt · [`test_at30_directional_three_room_exterior_loop_and_invalid_balance`](../../../tests/test_m4_physics_air.py#L53)

Der gerichtete Dreiraum-Außenloop reproduziert CO₂ und Temperaturreihenfolge ohne empirische Ersatzverluste. Unvollständige Luftmassenbilanz wird abgelehnt.

Prüfbezug · [MAT-02](gesamt.md#MAT-02) · [MAT-03](gesamt.md#MAT-03) · [MAT-06](gesamt.md#MAT-06)

Verwandt · [TEST-00178](nachweismatrix.md#TEST-00178) · [TEST-00191](nachweismatrix.md#TEST-00191)

<a id="TEST-00180"></a>

### TEST-00180 · test_m4_physics_air.py

direkt · [`test_at30_wall_conduction_and_door_air_remain_distinct`](../../../tests/test_m4_physics_air.py#L91)

Eine geschlossene Tür lässt reine Wandleitung ohne CO₂-Transport wirken. Die Öffnung erhöht Temperatur- und CO₂-Austausch, während der Wärmeinhalt bilanziert bleibt.

Prüfbezug · [MAT-02](gesamt.md#MAT-02)

Verwandt · [TEST-00178](nachweismatrix.md#TEST-00178)

<a id="TEST-00181"></a>

### TEST-00181 · test_m4_physics_air.py

direkt · [`test_at31_geometry_grouped_subroom_limits_and_unknown_door`](../../../tests/test_m4_physics_air.py#L112)

Zusammengefasste Räume behalten getrennte Sensoren, Obergrenzen und Kreise. Flächenbasierte Ersatzvolumina weisen sichtbare Standardhöhe und breite Unsicherheit aus.

Prüfbezug · [MAT-04](gesamt.md#MAT-04) · [MAT-05](gesamt.md#MAT-05)

Verwandt · [TEST-00188](nachweismatrix.md#TEST-00188)

<a id="TEST-00182"></a>

### TEST-00182 · test_m4_physics_air.py

direkt · [`test_at31_empirical_connected_ventilation_counted_once_and_missing_forcing`](../../../tests/test_m4_physics_air.py#L161)

Nur mögliche und bestätigte Querlüftung unterscheiden sich in der Diagnose. Der gemeinsame Verlust wird über die verbundene Luftstrecke einmal bilanziert.

Prüfbezug · [MAT-06](gesamt.md#MAT-06) · [ANT-06](gesamt.md#ANT-06)

Verwandt · [TEST-00183](nachweismatrix.md#TEST-00183)

<a id="TEST-00183"></a>

### TEST-00183 · test_m4_physics_air.py

direkt · [`test_empirical_open_link_survives_geometry_until_actual_air_exchange_is_available`](../../../tests/test_m4_physics_air.py#L192)

Raumgeometrie allein aktiviert keine quantitative Luftaustauschbilanz. Erst gemessener Austausch ersetzt den empirischen Wärmebeitrag und aktiviert CO₂- und Feuchtebilanz.

Prüfbezug · [MAT-04](gesamt.md#MAT-04) · [MAT-06](gesamt.md#MAT-06)

Verwandt · [TEST-00182](nachweismatrix.md#TEST-00182)

<a id="TEST-00184"></a>

### TEST-00184 · test_m4_point_in_time.py

direkt · [`test_late_coverage_and_late_preroll_events_preserve_earlier_forecasts`](../../../tests/test_m4_point_in_time.py#L30)

Später erfasste Abdeckung und später zugestellte Vorlaufereignisse verändern die bereits zum früheren Kenntnisstand erzeugten Prognosen nicht.

Prüfbezug · [EST-04](gesamt.md#EST-04)

Verwandt · [TEST-00166](nachweismatrix.md#TEST-00166)

<a id="TEST-00185"></a>

### TEST-00185 · test_m4_point_in_time.py

direkt · [`test_unqualified_electrical_channel_does_not_establish_mechanical_flow`](../../../tests/test_m4_point_in_time.py#L50)

Ein elektrisch beobachteter, aber unqualifizierter Kanal erzeugt ohne mechanischen Nachweis weder Wärmeprognose noch durchflusswirksamen Plan.

Prüfbezug · [ACT-05](gesamt.md#ACT-05) · [PMP-04](gesamt.md#PMP-04)

<a id="TEST-00186"></a>

### TEST-00186 · test_m4_site.py

direkt · [`test_empty_profile_preserves_the_default_version_and_state_exactly`](../../../tests/test_m4_site.py#L49)

Ein leeres Standortprofil ergibt genau das versionierte Standardmodell und dessen Beschreibung. Listenprofile und boolesche Schema-Versionen werden abgewiesen.

Prüfbezug · [DEF-06](gesamt.md#DEF-06)

Verwandt · [TEST-00190](nachweismatrix.md#TEST-00190)

<a id="TEST-00187"></a>

### TEST-00187 · test_m4_site.py

direkt · [`test_default_model_revision_tracks_graph_and_parameters`](../../../tests/test_m4_site.py#L62)

Umgeordnetes Modell bleibt versionsgleich. Echte Graph- und Parameteränderungen erzeugen neue Revisionen. Zustandstransfer wird nur für kompatible Topologie zugelassen.

Prüfbezug · [LRN-08](gesamt.md#LRN-08)

Verwandt · [TEST-00189](nachweismatrix.md#TEST-00189)

<a id="TEST-00188"></a>

### TEST-00188 · test_m4_site.py

direkt · [`test_site_geometry_preserves_m1_limits_and_reports_provenance`](../../../tests/test_m4_site.py#L84)

Standortgeometrie wird ohne Eingabemutation übernommen und weist gemessenes Volumen und Höhenersatz mit Herkunft und Unsicherheit aus, während Sensoren, Maxima und Kreiszuordnung erhalten bleiben.

Prüfbezug · [MAT-04](gesamt.md#MAT-04) · [MAT-05](gesamt.md#MAT-05) · [CFG-04](gesamt.md#CFG-04)

Verwandt · [TEST-00181](nachweismatrix.md#TEST-00181)

<a id="TEST-00189"></a>

### TEST-00189 · test_m4_site.py

direkt · [`test_revisions_ignore_names_schedules_and_order_but_capture_bindings_and_fit`](../../../tests/test_m4_site.py#L115)

Umbenennung, Programmwechsel und Reihenfolge ändern keine Modellidentität. Geänderte Sensorbindung ändert Topologie, geänderter Fit nur Modellrevision.

Prüfbezug · [LRN-08](gesamt.md#LRN-08) · [REQ-SYS-0104](gesamt.md#REQ-SYS-0104)

Verwandt · [TEST-00187](nachweismatrix.md#TEST-00187)

<a id="TEST-00190"></a>

### TEST-00190 · test_m4_site.py

direkt · [`test_bad_profiles_are_rejected_without_partially_applying`](../../../tests/test_m4_site.py#L173)

Ungültige Standortwerte werden als Fehler gemeldet und hinterlassen keine teilweise Übernahme des ansonsten gültigen 61-m³-Volumens.

Prüfbezug · [DEF-05](gesamt.md#DEF-05) · [NFR-05](gesamt.md#NFR-05)

Verwandt · [TEST-00186](nachweismatrix.md#TEST-00186)

<a id="TEST-00191"></a>

### TEST-00191 · test_m4_site.py

direkt · [`test_standalone_synthetic_scenario_is_mass_balanced_and_needs_forcing_and_volume`](../../../tests/test_m4_site.py#L202)

Das synthetische Außenluftszenario schließt die Massenbilanz und unterscheidet Raumabkühlung. Fehlende Druckanregung, unbestätigte Türstrecke und unausgeglichene Luftpfade werden abgelehnt.

Prüfbezug · [MAT-02](gesamt.md#MAT-02) · [MAT-06](gesamt.md#MAT-06)

Verwandt · [TEST-00179](nachweismatrix.md#TEST-00179)

<a id="TEST-00192"></a>

### TEST-00192 · test_m4_timeline.py

direkt · [`test_future_target_lift_setback_and_preheat_use_only_known_plan`](../../../tests/test_m4_timeline.py#L29)

Die Vorschau verwendet 300-s-Schritte, zeigt Mindestband, nominale Frist und den aus bekanntem Plan abgeleiteten Vorheizbeginn und legt das Auslaufende an die nächste Absenkung.

Prüfbezug · [EST-07](gesamt.md#EST-07) · [COM-02](gesamt.md#COM-02) · [COM-05](gesamt.md#COM-05)

Verwandt · [TEST-00195](nachweismatrix.md#TEST-00195) · [TEST-00201](nachweismatrix.md#TEST-00201)

<a id="TEST-00193"></a>

### TEST-00193 · test_m4_timeline.py

direkt · [`test_open_window_recovery_needs_confirmed_closure_and_retains_uncertainty`](../../../tests/test_m4_timeline.py#L72)

Ohne bestätigtes Schließen bleibt die Erholung zeitlich offen. Danach verwendet die Projektion das aktuell gültige Mindestband und die gespeicherte Erholungsfrist.

Prüfbezug · [VNT-05](gesamt.md#VNT-05) · [EST-07](gesamt.md#EST-07)

Verwandt · [TEST-00144](nachweismatrix.md#TEST-00144)

<a id="TEST-00194"></a>

### TEST-00194 · test_m4_timeline.py

direkt · [`test_delayed_peak_and_passive_phase_end_are_bracketed_on_grid`](../../../tests/test_m4_timeline.py#L95)

Prognose meldet Nachwärmespitze und Ende der passiven Phase jeweils als aus dem diskreten Zeitraster belegte Intervalle.

Prüfbezug · [EST-07](gesamt.md#EST-07)

Verwandt · [TEST-00195](nachweismatrix.md#TEST-00195)

<a id="TEST-00195"></a>

### TEST-00195 · test_m4_timeline.py

direkt · [`test_temperature_crossings_use_band_and_respect_exclusive_target_end`](../../../tests/test_m4_timeline.py#L109)

Der frühestmögliche Zielübertritt wird anhand des Unsicherheitsbands erkannt. Eine erst am ausgeschlossenen Abschnittsende belegte Untergrenze zählt nicht.

Prüfbezug · [EST-05](gesamt.md#EST-05) · [REQ-COM-0100](gesamt.md#REQ-COM-0100)

Verwandt · [TEST-00192](nachweismatrix.md#TEST-00192) · [TEST-00194](nachweismatrix.md#TEST-00194)

<a id="TEST-00196"></a>

### TEST-00196 · test_m4_trial.py

direkt · [`test_passive_model_and_forecasts_leave_the_m3_adapter_untouched`](../../../tests/test_m4_trial.py#L26)

Passive Modellprognosen liefern sechs Horizonte ohne Adapteränderung. Ein nicht autorisierter Versuch wird vor jeder Aktion abgewiesen.

Prüfbezug · [SET-03](gesamt.md#SET-03)

Verwandt · [TEST-00197](nachweismatrix.md#TEST-00197) · [TEST-00201](nachweismatrix.md#TEST-00201)

<a id="TEST-00197"></a>

### TEST-00197 · test_m4_trial.py

direkt · [`test_trial_checks_permissions_prior_to_dispatch`](../../../tests/test_m4_trial.py#L35)

Ungültige Versuchsfreigaben scheitern vor Aktordispatch und verbrauchen keinen Versuchszähler.

Prüfbezug · [SET-05](gesamt.md#SET-05)

Verwandt · [TEST-00196](nachweismatrix.md#TEST-00196) · [TEST-00198](nachweismatrix.md#TEST-00198)

<a id="TEST-00198"></a>

### TEST-00198 · test_m4_trial.py

direkt · [`test_repeated_start_cancel_day_limit_and_restart`](../../../tests/test_m4_trial.py#L52)

Doppeltstart und ausgeschöpftes Tageslimit werden abgewiesen. Neustart stoppt die Pumpe, erhält den Zähler und Bewohnerabbruch deaktiviert die Freigabe mit Grund.

Prüfbezug · [SET-05](gesamt.md#SET-05) · [RUN-01](gesamt.md#RUN-01)

Verwandt · [TEST-00076](nachweismatrix.md#TEST-00076) · [TEST-00197](nachweismatrix.md#TEST-00197)

<a id="TEST-00199"></a>

### TEST-00199 · test_m4_trial.py

direkt · [`test_trial_supply_changes_terminate_heating_and_schedule_new_forecast`](../../../tests/test_m4_trial.py#L74)

Eine Änderung des Vorlaufs beendet den Heizversuch, stoppt die Pumpe und erhöht die Prognoserevision. Messwert und dokumentierter Sollwert bleiben unterscheidbar.

Prüfbezug · [SET-06](gesamt.md#SET-06) · [WAT-06](gesamt.md#WAT-06)

Verwandt · [TEST-00175](nachweismatrix.md#TEST-00175) · [TEST-00203](nachweismatrix.md#TEST-00203)

<a id="TEST-00200"></a>

### TEST-00200 · test_m4_trial.py

direkt · [`test_trial_complete_heat_and_observe_real_cooling`](../../../tests/test_m4_trial.py#L88)

Ein ausgeführter begrenzter Heizversuch geht bei ausgeschalteter Pumpe in die beobachtete Kühlphase und wird erst anschließend als abgeschlossen verbucht.

Prüfbezug · [SET-06](gesamt.md#SET-06)

Verwandt · [TEST-00204](nachweismatrix.md#TEST-00204)

<a id="TEST-00201"></a>

### TEST-00201 · test_m4_trial.py

direkt · [`test_committed_plan_heats_forecast_then_expires_without_mutating_the_adapter`](../../../tests/test_m4_trial.py#L102)

Der angenommene Plan erhöht die prognostizierte Temperatur bis zur Ablaufgrenze und liefert die Vorheizzeit, ohne den realen virtuellen Adapter zu ändern.

Prüfbezug · [EST-04](gesamt.md#EST-04) · [SET-03](gesamt.md#SET-03)

Verwandt · [TEST-00192](nachweismatrix.md#TEST-00192) · [TEST-00196](nachweismatrix.md#TEST-00196)

<a id="TEST-00202"></a>

### TEST-00202 · test_m4_trial.py

direkt · [`test_new_connected_rooms_share_one_ventilation_reference_without_losing_raw_cooling`](../../../tests/test_m4_trial.py#L127)

Offen verbundene Räume teilen eine einzige Kurzlüftungsreferenz, auch nach Wiederherstellung. Rohabkühlung bleibt erkennbar und einzeln geschlossene Kontakte werden weiter aufgelöst.

Prüfbezug · [VNT-06](gesamt.md#VNT-06) · [REQ-COM-0104](gesamt.md#REQ-COM-0104)

<a id="TEST-00203"></a>

### TEST-00203 · test_m4_trial.py

direkt · [`test_supply_must_settle_before_trial_even_across_a_site_change_and_restart`](../../../tests/test_m4_trial.py#L157)

Vorlaufstabilisierung bis 1800 s blockiert den Versuch auch nach Standortänderung und Neustart ohne Verbrauch des Tagesbudgets.

Prüfbezug · [SET-06](gesamt.md#SET-06)

Verwandt · [TEST-00199](nachweismatrix.md#TEST-00199)

<a id="TEST-00204"></a>

### TEST-00204 · test_m4_trial.py

direkt · [`test_disturbed_afterheat_is_invalidated_and_consumes_one_trial`](../../../tests/test_m4_trial.py#L179)

Eine Störung während der Nachwärme macht den Versuch ungültig, behält den einzelnen verbrauchten Zähler über Neustart und erzeugt keinen erfolgreichen Abschluss.

Prüfbezug · [SET-06](gesamt.md#SET-06)

Verwandt · [TEST-00200](nachweismatrix.md#TEST-00200)

<a id="TEST-00205"></a>

### TEST-00205 · test_m4_trial.py

direkt · [`test_connected_neighbor_requires_authorization_and_an_admissible_target`](../../../tests/test_m4_trial.py#L200)

Ein thermisch gekoppelter Nachbar ohne Freigabe oder mit unzulässigem Komfortband verhindert die Ausführung und verbraucht keinen Versuch.

Prüfbezug · [SET-05](gesamt.md#SET-05) · [COM-03](gesamt.md#COM-03)

<a id="TEST-00206"></a>

### TEST-00206 · test_m4_trial.py

direkt · [`test_future_target_drop_during_afterheat_blocks_trial_before_any_pulse`](../../../tests/test_m4_trial.py#L215)

Eine bekannte Zielabsenkung während der Nachwärme blockiert den Versuch vor Impuls und Budgetverbrauch.

Prüfbezug · [SET-05](gesamt.md#SET-05) · [COM-03](gesamt.md#COM-03)

<a id="TEST-00207"></a>

### TEST-00207 · test_m4_trial.py

direkt · [`test_initial_thermal_state_changes_pulse_and_observation_durations`](../../../tests/test_m4_trial.py#L229)

Unterschiedliche thermische Ausgangszustände ergeben unterschiedliche Heiz- und Beobachtungszeiten.

Prüfbezug · [SET-06](gesamt.md#SET-06)

<a id="TEST-00208"></a>

### TEST-00208 · test_m4_trial.py

direkt · [`test_elapsed_window_includes_the_european_clock_change`](../../../tests/test_m4_trial.py#L241)

Dasselbe zivile Versuchsfenster hat beim Sommer- und Winterzeitwechsel jeweils die korrekte tatsächlich verstrichene Dauer.

Prüfbezug · [TIM-02](gesamt.md#TIM-02)

<a id="TEST-00209"></a>

### TEST-00209 · test_m5_capture.py

direkt · [`test_second_same_time_sensor_change_retains_issue_and_records_actual_next_tick`](../../../tests/test_m5_capture.py#L18)

Eine zweite Sensoränderung mit demselben Zeitpunkt überschreibt die ausgegebene Lernstichprobe nicht. Der fehlende Sensorwert erscheint erst im nächsten Ausgabetakt.

Prüfbezug · [LRN-04](gesamt.md#LRN-04) · [DAT-02](gesamt.md#DAT-02)

Verwandt · [TEST-00214](nachweismatrix.md#TEST-00214)

<a id="TEST-00210"></a>

### TEST-00210 · test_m5_capture.py

direkt · [`test_actuator_profile_change_rebinds_generation_and_explicit_zero_survives_reload`](../../../tests/test_m5_capture.py#L32)

Ein geändertes Aktorprofil beginnt eine neue Lerngeneration. Die ausdrücklich konfigurierte Öffnungstotzeit null bleibt nach Reload als Anwenderwert erhalten.

Prüfbezug · [DEF-05](gesamt.md#DEF-05) · [LRN-08](gesamt.md#LRN-08)

<a id="TEST-00211"></a>

### TEST-00211 · test_m5_capture.py

direkt · [`test_empirical_band_and_drift_preserve_physical_uncertainty`](../../../tests/test_m5_capture.py#L44)

Empirische Bänder verkleinern die physikalische Unsicherheit nicht, und Drift verdoppelt die Bandbreite bei unveränderter Modellversion.

Prüfbezug · [EST-05](gesamt.md#EST-05) · [LRN-07](gesamt.md#LRN-07)

Verwandt · [TEST-00235](nachweismatrix.md#TEST-00235)

<a id="TEST-00212"></a>

### TEST-00212 · test_m5_evaluation.py

direkt · [`test_manifest_and_sample_snapshot_are_immutable`](../../../tests/test_m5_evaluation.py#L47)

Rohstichprobe und manifestierte Kontrollwerte sind unveränderlich. Die Kennung bleibt stabil und überlappende oder ungeordnet geteilte Datensätze werden abgewiesen.

Prüfbezug · [LRN-04](gesamt.md#LRN-04) · [LRN-08](gesamt.md#LRN-08)

<a id="TEST-00213"></a>

### TEST-00213 · test_m5_evaluation.py

direkt · [`test_future_plan_and_weather_cannot_change_an_issued_prediction`](../../../tests/test_m5_evaluation.py#L68)

Ein erst nach Ausgabe bekannter Plan und spätere Wetterdaten ändern die Vorhersage nicht. Rechtzeitig bekannte Heizinformation verändert sie nachweislich.

Prüfbezug · [LRN-04](gesamt.md#LRN-04) · [HIS-07](gesamt.md#HIS-07)

Verwandt · [TEST-00214](nachweismatrix.md#TEST-00214) · [TEST-00219](nachweismatrix.md#TEST-00219)

<a id="TEST-00214"></a>

### TEST-00214 · test_m5_evaluation.py

direkt · [`test_late_target_does_not_update_an_earlier_forecast_state`](../../../tests/test_m5_evaluation.py#L89)

Ein spät eingehender Zielwert dient dem Istvergleich, korrigiert aber den für die frühere Prognose eingefrorenen Ausgangszustand nicht.

Prüfbezug · [LRN-04](gesamt.md#LRN-04)

Verwandt · [TEST-00209](nachweismatrix.md#TEST-00209) · [TEST-00213](nachweismatrix.md#TEST-00213)

<a id="TEST-00215"></a>

### TEST-00215 · test_m5_evaluation.py

direkt · [`test_summer_cannot_reidentify_heating_and_good_evidence_is_sealed`](../../../tests/test_m5_evaluation.py#L109)

Ohne Heizanregung bleibt der festgelegte Heizfaktor 1,3 unverändert und der Kandidat nicht freigabefähig. Kandidaten- und Bewertungskennung binden die jeweiligen Belege.

Prüfbezug · [IDN-01](gesamt.md#IDN-01) · [LRN-05](gesamt.md#LRN-05) · [LRN-08](gesamt.md#LRN-08)

Verwandt · [TEST-00226](nachweismatrix.md#TEST-00226)

<a id="TEST-00216"></a>

### TEST-00216 · test_m5_evaluation.py

direkt · [`test_ventilation_stratum_and_coverage_are_model_independent`](../../../tests/test_m5_evaluation.py#L134)

Lüftungsstratum und zeitliche Abdeckung hängen vom beobachteten Ziel ab. Fehlende Temperatur und unzureichende Abdeckung schließen Stichproben getrennt aus.

Prüfbezug · [EST-06](gesamt.md#EST-06) · [LRN-04](gesamt.md#LRN-04) · [REQ-PLN-0101](gesamt.md#REQ-PLN-0101)

Verwandt · [TEST-00220](nachweismatrix.md#TEST-00220)

<a id="TEST-00217"></a>

### TEST-00217 · test_m5_evaluation.py

direkt · [`test_overlapping_24_hour_forecasts_share_one_independent_block`](../../../tests/test_m5_evaluation.py#L148)

Vier überlappende 24-h-Prognosen repräsentieren nur einen unabhängigen Bewertungsblock. Die freigaberelevante Auswahl zählt daraus nur einen Zielpunkt.

Prüfbezug · [LRN-05](gesamt.md#LRN-05) · [REQ-PLN-0101](gesamt.md#REQ-PLN-0101)

<a id="TEST-00218"></a>

### TEST-00218 · test_m5_evaluation.py

direkt · [`test_cancelled_fit_and_evaluation_do_not_publish_evidence`](../../../tests/test_m5_evaluation.py#L163)

Stornierte Anpassung und Bewertung brechen mit eindeutigem Grund ab und liefern keinen freigabefähigen Beleg.

Prüfbezug · [API-05](gesamt.md#API-05)

Verwandt · [TEST-00248](nachweismatrix.md#TEST-00248)

<a id="TEST-00219"></a>

### TEST-00219 · test_m5_evaluation.py

direkt · [`test_later_revision_cannot_retract_an_already_issued_origin`](../../../tests/test_m5_evaluation.py#L178)

Eine nach Ausgabe bekannte Revision zieht einen bereits bewertbaren Prognoseursprung nicht zurück und verändert dessen eingefrorene Temperatur nicht.

Prüfbezug · [LRN-04](gesamt.md#LRN-04)

Verwandt · [TEST-00213](nachweismatrix.md#TEST-00213)

<a id="TEST-00220"></a>

### TEST-00220 · test_m5_evaluation.py

direkt · [`test_temperature_and_actuator_gaps_must_overlap_to_count_as_covered`](../../../tests/test_m5_evaluation.py#L192)

Temperatur- und Aktorabdeckung zählen nur im gemeinsamen Zeitraum. Getrennte Lücken schließen die 24-h-Bewertung aus.

Prüfbezug · [REQ-PLN-0101](gesamt.md#REQ-PLN-0101)

Verwandt · [TEST-00216](nachweismatrix.md#TEST-00216)

<a id="TEST-00221"></a>

### TEST-00221 · test_m5_evaluation.py

direkt · [`test_candidate_equal_to_the_active_kernel_cannot_qualify_by_tying`](../../../tests/test_m5_evaluation.py#L205)

Ein dem aktiven Modell gleicher Kandidat scheitert an fehlender relevanter Verbesserung. Ergänzende Horizonte werden nur mit vorhandenen Zielmessungen ausgewiesen.

Prüfbezug · [LRN-05](gesamt.md#LRN-05) · [REQ-PLN-0100](gesamt.md#REQ-PLN-0100)

Verwandt · [TEST-00222](nachweismatrix.md#TEST-00222) · [TEST-00225](nachweismatrix.md#TEST-00225)

<a id="TEST-00222"></a>

### TEST-00222 · test_m5_evaluation.py

direkt · [`test_supplementary_half_hour_is_available_when_punctual_target_is_recorded`](../../../tests/test_m5_evaluation.py#L221)

Ein punktgenauer 30-Minuten-Istwert ermöglicht die Zusatzbewertung im Nachwärmeregime bei vollständiger Abdeckung.

Prüfbezug · [EST-06](gesamt.md#EST-06)

Verwandt · [TEST-00221](nachweismatrix.md#TEST-00221)

<a id="TEST-00223"></a>

### TEST-00223 · test_m5_evaluation.py

direkt · [`test_regression_in_one_critical_room_cannot_be_hidden_by_the_other`](../../../tests/test_m5_evaluation.py#L235)

Die Verschlechterung einer kritischen Nachbarzone sperrt alle vier geprüften Horizonte trotz starker Gesamtverbesserung gegenüber Referenz und aktivem Modell.

Prüfbezug · [REQ-PLN-0100](gesamt.md#REQ-PLN-0100) · [REQ-PLN-0102](gesamt.md#REQ-PLN-0102)

Verwandt · [TEST-00225](nachweismatrix.md#TEST-00225)

<a id="TEST-00224"></a>

### TEST-00224 · test_m5_evaluation.py

direkt · [`test_heating_that_begins_at_the_target_does_not_excite_an_earlier_forecast`](../../../tests/test_m5_evaluation.py#L272)

Heizbeginn exakt am 1-h-Ziel gilt nicht als frühere Wärmeanregung. Im längeren 3-h-Fenster erscheinen Heiz- und Kühlregime.

Prüfbezug · [LRN-04](gesamt.md#LRN-04) · [IDN-01](gesamt.md#IDN-01)

<a id="TEST-00225"></a>

### TEST-00225 · test_m5_evaluation.py

direkt · [`test_simpler_fit_requires_equivalence_and_passes_only_with_other_quality_gates`](../../../tests/test_m5_evaluation.py#L285)

Ein einfacheres Modell kann bei Gleichwertigkeit freigegeben werden. Mehr Parameter oder eine relevante Verschlechterung lassen Gleichwertigkeit nicht genügen. Belastbarer Gewinn bleibt zulässig.

Prüfbezug · [REQ-PLN-0100](gesamt.md#REQ-PLN-0100)

Verwandt · [TEST-00221](nachweismatrix.md#TEST-00221) · [TEST-00223](nachweismatrix.md#TEST-00223) · [TEST-00227](nachweismatrix.md#TEST-00227)

<a id="TEST-00226"></a>

### TEST-00226 · test_m5_evaluation.py

direkt · [`test_retained_last_approved_factor_still_counts_as_site_learned`](../../../tests/test_m5_evaluation.py#L325)

Ein eingefrorener früher gelernter Faktor zählt weiterhin zur Standortkomplexität. Unbekannte Herkunft bleibt in Anzahl und Gruppen als unbekannt sichtbar.

Prüfbezug · [LRN-08](gesamt.md#LRN-08)

Verwandt · [TEST-00215](nachweismatrix.md#TEST-00215) · [TEST-00227](nachweismatrix.md#TEST-00227) · [TEST-00240](nachweismatrix.md#TEST-00240)

<a id="TEST-00227"></a>

### TEST-00227 · test_m5_evaluation.py

direkt · [`test_selection_reduces_one_excited_learned_factor_and_freezes_the_result`](../../../tests/test_m5_evaluation.py#L343)

Die Auswahl lässt einen Faktor auf den strukturellen Basiswert zurückfallen, hält den anderen bei 1,2 und friert Ergebnis samt Kalibrierung anhand ausschließlich der Selektionsdaten ein.

Prüfbezug · [LRN-04](gesamt.md#LRN-04) · [LRN-05](gesamt.md#LRN-05) · [IDN-02](gesamt.md#IDN-02)

Verwandt · [TEST-00225](nachweismatrix.md#TEST-00225) · [TEST-00226](nachweismatrix.md#TEST-00226)

<a id="TEST-00228"></a>

### TEST-00228 · test_m5_integration.py

direkt · [`test_model_fallback_rejects_trial_before_dispatch`](../../../tests/test_m5_integration.py#L21)

Ein Modell im Drift-Rückfall blockiert einen neuen Versuch vor Adapteränderung.

Prüfbezug · [LRN-07](gesamt.md#LRN-07) · [SET-05](gesamt.md#SET-05)

Verwandt · [TEST-00229](nachweismatrix.md#TEST-00229)

<a id="TEST-00229"></a>

### TEST-00229 · test_m5_integration.py

direkt · [`test_observed_model_fallback_stops_already_running_trial`](../../../tests/test_m5_integration.py#L31)

Ein eingetretener Modellrückfall beendet auch den laufenden Heizversuch, schaltet die Pumpe aus und dokumentiert den Stoppgrund.

Prüfbezug · [LRN-07](gesamt.md#LRN-07) · [SET-05](gesamt.md#SET-05)

Verwandt · [TEST-00228](nachweismatrix.md#TEST-00228)

<a id="TEST-00230"></a>

### TEST-00230 · test_m5_registry.py

direkt · [`test_scheduler_honors_control_new_data_daily_frequency_and_topology_exception`](../../../tests/test_m5_registry.py#L98)

Der Scheduler reserviert nur bei freier Regelung, Ressourcen und ausreichend neuen Daten, respektiert Tagesfristen und gestattet die definierte Ausnahme nach Topologieänderung.

Prüfbezug · [LRN-03](gesamt.md#LRN-03)

Verwandt · [TEST-00241](nachweismatrix.md#TEST-00241)

<a id="TEST-00231"></a>

### TEST-00231 · test_m5_registry.py

direkt · [`test_bad_fits_do_not_change_active_factors_or_enter_shadow`](../../../tests/test_m5_registry.py#L124)

Ungeeignete Fits ersetzen weder aktive Faktoren noch bilden sie einen Schattenkandidaten. Ihre Ablehnung wird explizit dokumentiert.

Prüfbezug · [REQ-PLN-0100](gesamt.md#REQ-PLN-0100)

Verwandt · [TEST-00232](nachweismatrix.md#TEST-00232) · [TEST-00233](nachweismatrix.md#TEST-00233)

<a id="TEST-00232"></a>

### TEST-00232 · test_m5_registry.py

direkt · [`test_incremental_fit_closes_its_reservation_without_qualifying_a_candidate`](../../../tests/test_m5_registry.py#L134)

Inkrementelles Lernen schließt seine Reservierung mit Fit-Kennung, kann aber keine modellfreigabefähige Prüfung anlegen oder dieselbe Reservierung nochmals abschließen.

Prüfbezug · [LRN-03](gesamt.md#LRN-03) · [REQ-PLN-0100](gesamt.md#REQ-PLN-0100)

Verwandt · [TEST-00231](nachweismatrix.md#TEST-00231)

<a id="TEST-00233"></a>

### TEST-00233 · test_m5_registry.py

direkt · [`test_rehashed_report_from_wrong_model_or_data_cutoff_cannot_enter_shadow`](../../../tests/test_m5_registry.py#L156)

Neue Belegkennung allein macht falschen Datenstichtag oder falsches aktives Modell nicht zulässig. Solche Bewertungen erreichen keine Schattenphase.

Prüfbezug · [LRN-04](gesamt.md#LRN-04) · [LRN-05](gesamt.md#LRN-05)

Verwandt · [TEST-00231](nachweismatrix.md#TEST-00231)

<a id="TEST-00234"></a>

### TEST-00234 · test_m5_registry.py

direkt · [`test_shadow_requires_new_nonoverlapping_preissued_blocks_and_survives_checkpoint`](../../../tests/test_m5_registry.py#L173)

Schattenprüfung verlangt vorab ausgegebene, nicht überlappende Blöcke mit eingefrorenem Unsicherheitsband und neuer Beobachtung. Ihr Fortschritt bleibt nach Checkpoint erhalten.

Prüfbezug · [REQ-PLN-0100](gesamt.md#REQ-PLN-0100)

Verwandt · [TEST-00236](nachweismatrix.md#TEST-00236)

<a id="TEST-00235"></a>

### TEST-00235 · test_m5_registry.py

direkt · [`test_drift_widens_before_fallback_then_rolls_back_to_last_valid_version`](../../../tests/test_m5_registry.py#L204)

Wiederholte Drift weitet zunächst das Band und führt später zu Fallback. Rücknahme auf die letzte geeignete Version räumt beides, die unqualifizierte Basis lässt Fallback aktiv.

Prüfbezug · [LRN-07](gesamt.md#LRN-07) · [LRN-08](gesamt.md#LRN-08)

Verwandt · [TEST-00211](nachweismatrix.md#TEST-00211) · [TEST-00237](nachweismatrix.md#TEST-00237)

<a id="TEST-00236"></a>

### TEST-00236 · test_m5_registry.py

direkt · [`test_current_technical_fault_revokes_the_streak_even_after_seven_passed_days`](../../../tests/test_m5_registry.py#L223)

Eine aktuelle technische Störung löscht auch sieben erfolgreiche Schattentage und verhindert die Freigabe.

Prüfbezug · [REQ-PLN-0100](gesamt.md#REQ-PLN-0100)

Verwandt · [TEST-00234](nachweismatrix.md#TEST-00234)

<a id="TEST-00237"></a>

### TEST-00237 · test_m5_registry.py

direkt · [`test_one_outlier_in_three_overlapping_drift_windows_is_counted_once`](../../../tests/test_m5_registry.py#L239)

Ein einzelner Ausreißer in drei überlappenden Driftfenstern zählt als genau eine Warnung und aktiviert weder breiteres Band noch Fallback.

Prüfbezug · [LRN-07](gesamt.md#LRN-07)

Verwandt · [TEST-00235](nachweismatrix.md#TEST-00235)

<a id="TEST-00238"></a>

### TEST-00238 · test_m5_registry.py

direkt · [`test_history_preserves_eleven_approved_releases_and_incompatible_checkpoint_is_rejected`](../../../tests/test_m5_registry.py#L251)

Elf freigegebene Versionen mit Bewertung und Schattenbelegen bleiben abrufbar. Ein Zwischenstand mit widersprüchlicher Freigabezeit wird abgelehnt.

Prüfbezug · [LRN-08](gesamt.md#LRN-08) · [NFR-05](gesamt.md#NFR-05)

<a id="TEST-00239"></a>

### TEST-00239 · test_m5_service.py

direkt · [`TestLearningService.test_outbox_capacity_keeps_oldest_unacknowledged_generation_and_reports_loss`](../../../tests/test_m5_service.py#L104)

Bei vollem Lernpuffer bleibt die älteste unbestätigte Generation erhalten. Die Beschränkung meldet den Verlust der nicht unterzubringenden Stichprobe.

Prüfbezug · [NFR-03](gesamt.md#NFR-03)

Verwandt · [TEST-00079](nachweismatrix.md#TEST-00079)

<a id="TEST-00240"></a>

### TEST-00240 · test_m5_service.py

direkt · [`TestLearningService.test_server_supplies_base_archived_and_unknown_parameter_provenance`](../../../tests/test_m5_service.py#L124)

Der Server reicht Herkunft zuvor gelernter Parameter und jeweils passende Komplexität weiter, lehnt widersprüchliche Bewertungsangaben ab und verwendet das dokumentierte Kandidatenband.

Prüfbezug · [LRN-08](gesamt.md#LRN-08)

Verwandt · [TEST-00226](nachweismatrix.md#TEST-00226)

<a id="TEST-00241"></a>

### TEST-00241 · test_m5_service.py

direkt · [`TestLearningService.test_daily_fit_and_new_end_test_require_fresh_disjoint_data`](../../../tests/test_m5_service.py#L188)

Vollprüfung verwendet getrennte End- und Referenzdaten. Ohne neue unabhängige Rückhaltedaten wartet sie, während ein späterer Tagesfit inkrementell bleibt.

Prüfbezug · [LRN-03](gesamt.md#LRN-03) · [LRN-04](gesamt.md#LRN-04)

Verwandt · [TEST-00230](nachweismatrix.md#TEST-00230) · [TEST-00245](nachweismatrix.md#TEST-00245)

<a id="TEST-00242"></a>

### TEST-00242 · test_m5_service.py

direkt · [`TestLearningService.test_retention_during_fit_discards_the_candidate_and_blocks_promotion`](../../../tests/test_m5_service.py#L228)

Läuft die Referenz während eines Fits wegen Aufbewahrung aus, wird die Reservierung bereinigt, kein Kandidat veröffentlicht und auch eine spätere Freigabe verweigert.

Prüfbezug · [NFR-03](gesamt.md#NFR-03) · [LRN-05](gesamt.md#LRN-05)

Verwandt · [TEST-00243](nachweismatrix.md#TEST-00243) · [TEST-00311](nachweismatrix.md#TEST-00311)

<a id="TEST-00243"></a>

### TEST-00243 · test_m5_service.py

direkt · [`TestLearningService.test_promotion_requires_original_reference_and_seals_intact_legacy_evidence`](../../../tests/test_m5_service.py#L263)

Freigabe lehnt eine geänderte Referenz ab und schreibt erst bei intaktem Altbeleg einmal die gefrorene Referenzkennung.

Prüfbezug · [LRN-05](gesamt.md#LRN-05) · [NFR-05](gesamt.md#NFR-05)

Verwandt · [TEST-00242](nachweismatrix.md#TEST-00242) · [TEST-00244](nachweismatrix.md#TEST-00244) · [TEST-00312](nachweismatrix.md#TEST-00312)

<a id="TEST-00244"></a>

### TEST-00244 · test_m5_service.py

direkt · [`TestLearningService.test_reference_publication_serializes_a_late_live_receipt`](../../../tests/test_m5_service.py#L295)

Eine verspätete Live-Stichprobe wartet auf die laufende Referenzveröffentlichung. Ändert sie anschließend den Beleg, wird der alte Stand nicht zur Veröffentlichung zugelassen.

Prüfbezug · [LRN-05](gesamt.md#LRN-05) · [NFR-05](gesamt.md#NFR-05)

Verwandt · [TEST-00243](nachweismatrix.md#TEST-00243) · [TEST-00313](nachweismatrix.md#TEST-00313)

<a id="TEST-00245"></a>

### TEST-00245 · test_m5_service.py

direkt · [`TestLearningService.test_daily_fit_waits_for_data_and_rejects_foreign_manifest`](../../../tests/test_m5_service.py#L337)

Der Tagesfit wartet auf ausreichend neue Daten und weist ein Manifest zurück, dessen Historie nicht der reservierten Beleglage entspricht.

Prüfbezug · [LRN-03](gesamt.md#LRN-03) · [LRN-04](gesamt.md#LRN-04)

Verwandt · [TEST-00241](nachweismatrix.md#TEST-00241)

<a id="TEST-00246"></a>

### TEST-00246 · test_m5_service.py

thematisch · [`TestLearningService.test_manual_fit_checks_empty_history_while_automatic_preflight_is_blocked`](../../../tests/test_m5_service.py#L358)

Eine manuelle Prüfung meldet fehlende Historie trotz blockierter automatischer Vorprüfung, ohne den Fit zu starten.

Prüfbezug · [LRN-03](gesamt.md#LRN-03)

Verwandt · [TEST-00247](nachweismatrix.md#TEST-00247)

<a id="TEST-00247"></a>

### TEST-00247 · test_m5_service.py

thematisch · [`TestLearningService.test_overlapping_eligible_probes_reserve_only_one_worker`](../../../tests/test_m5_service.py#L386)

Überlappende geeignete Anfragen belegen nur einen Lernworker. Die zweite Anfrage erhält den belegten Zustand und nur ein Fit wird aufgerufen.

Prüfbezug · [LRN-03](gesamt.md#LRN-03)

Verwandt · [TEST-00246](nachweismatrix.md#TEST-00246) · [TEST-00248](nachweismatrix.md#TEST-00248) · [TEST-00249](nachweismatrix.md#TEST-00249)

<a id="TEST-00248"></a>

### TEST-00248 · test_m5_service.py

direkt · [`TestLearningService.test_cancelled_fit_keeps_worker_slot_until_transport_exits`](../../../tests/test_m5_service.py#L426)

Ein stornierter Fit hält den Workerplatz bis Transportende, verwirft danach Reservierung und Ergebnis und verhindert vorher einen konkurrierenden Start.

Prüfbezug · [API-05](gesamt.md#API-05)

Verwandt · [TEST-00218](nachweismatrix.md#TEST-00218) · [TEST-00247](nachweismatrix.md#TEST-00247)

<a id="TEST-00249"></a>

### TEST-00249 · test_m5_service.py

direkt · [`TestLearningService.test_cancelled_reference_keeps_slot_and_retires_cleanly`](../../../tests/test_m5_service.py#L461)

Ein stornierter Referenzlauf hält die Sperre während des auslaufenden Workers und räumt danach Benchmark und Sperre auf.

Prüfbezug · [API-05](gesamt.md#API-05)

Verwandt · [TEST-00247](nachweismatrix.md#TEST-00247)

<a id="TEST-00250"></a>

### TEST-00250 · test_m6_anticipation.py

direkt · [`test_m6_air_hysteresis_dwell_humidity_and_independent_channels`](../../../tests/test_m6_anticipation.py#L27)

CO₂ wartet eine Mindestdauer ab. Feuchtehinweise vergleichen absolute Feuchte. Unsichere PM-Außenlage und herstellerspezifischer VOC-Wert werden getrennt geführt.

Prüfbezug · [AIR-02](gesamt.md#AIR-02) · [AIR-03](gesamt.md#AIR-03) · [AIR-08](gesamt.md#AIR-08)

Verwandt · [TEST-00251](nachweismatrix.md#TEST-00251)

<a id="TEST-00251"></a>

### TEST-00251 · test_m6_anticipation.py

direkt · [`test_m6_air_notification_cooldown_quiet_critical_feedback_and_end_of_short`](../../../tests/test_m6_anticipation.py#L63)

Die Benachrichtigung berücksichtigt Ruhezeit, dokumentiert Rückmeldung, lässt reguläre Wiederholung nach 1800 s zu und behandelt kritische Schwellen und Kurzlüftungsende separat.

Prüfbezug · [AIR-09](gesamt.md#AIR-09)

Verwandt · [TEST-00250](nachweismatrix.md#TEST-00250)

<a id="TEST-00252"></a>

### TEST-00252 · test_m6_anticipation.py

direkt · [`test_m6_qualifies_chronologically_and_does_not_count_advice_or_disjoint_history`](../../../tests/test_m6_anticipation.py#L100)

Chronologische Validierung verbessert Brier-Score und Dauerfehler gegenüber der Baseline. Gemeinsame bestätigte Öffnungen bilden ein Szenario. Hinweise und deaktivierte Lern- oder Aktivoption zählen nicht als Ereignisse.

Prüfbezug · [ANT-01](gesamt.md#ANT-01) · [ANT-02](gesamt.md#ANT-02) · [ANT-03](gesamt.md#ANT-03)

Verwandt · [TEST-00253](nachweismatrix.md#TEST-00253)

<a id="TEST-00253"></a>

### TEST-00253 · test_m6_anticipation.py

direkt · [`test_m6_missing_channels_and_drift_reduce_active_forecast_to_zero`](../../../tests/test_m6_anticipation.py#L127)

Fehlende aktuelle Merkmale, unbekannte An- und Abwesenheit, veraltete Kontakte und Routinedrift verhindern einen aktiven Lüftungsvorgriff.

Prüfbezug · [ANT-03](gesamt.md#ANT-03)

Verwandt · [TEST-00252](nachweismatrix.md#TEST-00252)

<a id="TEST-00254"></a>

### TEST-00254 · test_m6_anticipation.py

direkt · [`test_m6_joint_graph_budget_single_loss_and_calibrated_units`](../../../tests/test_m6_anticipation.py#L140)

Der graphweite Verlust wird einmal gerechnet. Das Budget ist Wahrscheinlichkeit mal Verlust mal Vertrauen mal 0,2, bleibt bei Kurzlüftung null und erhält erst mit Kalibrierung kWh.

Prüfbezug · [ANT-04](gesamt.md#ANT-04) · [ANT-06](gesamt.md#ANT-06) · [AIR-01](gesamt.md#AIR-01)

Verwandt · [TEST-00519](nachweismatrix.md#TEST-00519)

<a id="TEST-00255"></a>

### TEST-00255 · test_m6_anticipation.py

direkt · [`test_m6_runtime_uses_debounced_observed_openings_and_round_trips`](../../../tests/test_m6_anticipation.py#L180)

Eine Bewohnerbestätigung lässt den Sensorstatus geschlossen. Nur die entprellte Öffnung erzeugt eine Episode. Bewohnerantwort und belegtes Zeitfenster bleiben getrennt über den JSON-Rundlauf erhalten.

Prüfbezug · [ANT-01](gesamt.md#ANT-01) · [REQ-COM-0106](gesamt.md#REQ-COM-0106) · [AIR-01](gesamt.md#AIR-01)

Verwandt · [TEST-00519](nachweismatrix.md#TEST-00519)

<a id="TEST-00256"></a>

### TEST-00256 · test_m6_anticipation.py

direkt · [`test_m6_virtual_pump_runtime_integrates_real_flanks_between_minute_samples`](../../../tests/test_m6_anticipation.py#L226)

Zwischen den Minutenpunkten werden echte virtuelle Pumpenflanken als 17 Sekunden Laufzeit mit synthetischer Herkunft integriert.

Prüfbezug · [HIS-05](gesamt.md#HIS-05)

<a id="TEST-00257"></a>

### TEST-00257 · test_m6_configuration.py

direkt · [`test_m6_full_portable_configuration_round_trip_without_qualified_runtime_state`](../../../tests/test_m6_configuration.py#L40)

Portabler Konfigurationsexport übernimmt 2100-s-Periode und dokumentierte Lernwerte, aber keine Qualifikationsbelege oder laufenden Impulse. Vor Anwendung ist gesonderte Zustimmung erforderlich.

Prüfbezug · [NFR-05](gesamt.md#NFR-05) · [ARC-04](gesamt.md#ARC-04)

Verwandt · [TEST-00258](nachweismatrix.md#TEST-00258) · [TEST-00259](nachweismatrix.md#TEST-00259)

<a id="TEST-00258"></a>

### TEST-00258 · test_m6_configuration.py

direkt · [`test_m6_archive_skips_active_source_overrides_and_retains_existing_destination_authority`](../../../tests/test_m6_configuration.py#L85)

Der Import überspringt bereits aktive Quellausnahmen, bewahrt die laufende Zielausnahme unverändert und übernimmt die zukünftige Ausnahme.

Prüfbezug · [OVR-04](gesamt.md#OVR-04) · [NFR-05](gesamt.md#NFR-05)

Verwandt · [TEST-00257](nachweismatrix.md#TEST-00257)

<a id="TEST-00259"></a>

### TEST-00259 · test_m6_configuration.py

direkt · [`test_m6_config_does_not_import_proofs_or_bypass_local_commissioning_and_logs_limits`](../../../tests/test_m6_configuration.py#L103)

Der Konfigurationsimport verlangt lokale Inbetriebnahme, gesonderte Zustimmung und bestätigten Stillstand. Fremde Nachweise werden nicht übernommen und Anlagenlimits werden revisionsfähig protokolliert.

Prüfbezug · [ARC-04](gesamt.md#ARC-04) · [UI-06](gesamt.md#UI-06)

Verwandt · [TEST-00257](nachweismatrix.md#TEST-00257) · [TEST-00260](nachweismatrix.md#TEST-00260)

<a id="TEST-00260"></a>

### TEST-00260 · test_m6_configuration.py

direkt · [`TestConfigurationApi.test_admin_export_invalid_atomic_import_and_conflicting_revisions`](../../../tests/test_m6_configuration.py#L137)

Ungültige und konkurrierende Importe lassen den Export unverändert. Ein berechtigter gültiger Import ändert Programm und Standortprofil atomar mit den erwarteten Revisionsschritten ohne Aktordienste.

Prüfbezug · [NFR-05](gesamt.md#NFR-05) · [UI-06](gesamt.md#UI-06)

Verwandt · [TEST-00259](nachweismatrix.md#TEST-00259)

<a id="TEST-00261"></a>

### TEST-00261 · test_m6_energy.py

direkt · [`test_m6_interval_calibration_stays_with_same_meter_boundary_and_contiguous_period`](../../../tests/test_m6_energy.py#L31)

Die Kalibrierung verwendet einen durchgängigen Zählerabschnitt und liefert den Skalierungsfaktor 20/15 mit Unsicherheitsband. Wechsel und Prüffälle behalten unbekannte Energie.

Prüfbezug · [ENE-01](gesamt.md#ENE-01) · [ENE-03](gesamt.md#ENE-03)

Verwandt · [TEST-00264](nachweismatrix.md#TEST-00264)

<a id="TEST-00262"></a>

### TEST-00262 · test_m6_energy.py

direkt · [`test_m6_meter_boundary_and_pump_origins`](../../../tests/test_m6_energy.py#L57)

Unklare Wohnungsgrenze und fremde Verbraucher verhindern Einsparnachweis. Pumpenlaufzeit bleibt Sekundenwert ohne erfundene kWh, Komfortgradstunden und Datenlücke bleiben sichtbar.

Prüfbezug · [ENE-04](gesamt.md#ENE-04) · [ENE-05](gesamt.md#ENE-05) · [ENE-08](gesamt.md#ENE-08)

Verwandt · [TEST-00263](nachweismatrix.md#TEST-00263)

<a id="TEST-00263"></a>

### TEST-00263 · test_m6_energy.py

direkt · [`test_m6_savings_requires_comparable_measured_multiday_blocks`](../../../tests/test_m6_energy.py#L91)

Vergleichbare mehrtägige Messblöcke ergeben 16 kWh beziehungsweise 20 Prozent Einsparung samt Unsicherheit. Unpassende oder gemischte Herkunft verhindert den Messnachweis.

Prüfbezug · [ENE-07](gesamt.md#ENE-07) · [ENE-08](gesamt.md#ENE-08)

Verwandt · [TEST-00262](nachweismatrix.md#TEST-00262)

<a id="TEST-00264"></a>

### TEST-00264 · test_m6_energy.py

direkt · [`test_m6_report_in_runtime_checks_identical_meter_boundary_and_origin`](../../../tests/test_m6_energy.py#L130)

Der Laufzeitbericht kalibriert nur bei übereinstimmender Herkunft und Zählergrenze. Synthetische Modellschätzung bleibt gekennzeichnet und bei gemischter Herkunft fehlt die Skala.

Prüfbezug · [ENE-03](gesamt.md#ENE-03)

Verwandt · [TEST-00261](nachweismatrix.md#TEST-00261) · [TEST-00265](nachweismatrix.md#TEST-00265)

<a id="TEST-00265"></a>

### TEST-00265 · test_m6_energy.py

direkt · [`test_m6_only_calibrated_diagnostics_emit_kwh`](../../../tests/test_m6_energy.py#L148)

Unkalibrierte Wärmeausgabe bleibt eine Ersatzgröße. Erst Kalibrierung liefert Kreis-kWh samt Unsicherheit, und unvollständiges Intervall wird abgewiesen.

Prüfbezug · [ENE-01](gesamt.md#ENE-01) · [ENE-05](gesamt.md#ENE-05) · [DEF-04](gesamt.md#DEF-04)

Verwandt · [TEST-00264](nachweismatrix.md#TEST-00264)

<a id="TEST-00266"></a>

### TEST-00266 · test_m6_planner.py

direkt · [`test_planner_executes_its_first_checked_command_and_retains_room_forecasts`](../../../tests/test_m6_planner.py#L46)

Die erste geprüfte Sequenz liefert binäre Ventil- und Pumpenaktionen mit nachgewiesenen virtuellen Flanken und Raumprognosen, ohne den laufenden Adapterzustand zu verändern.

Prüfbezug · [API-03](gesamt.md#API-03) · [OPT-03](gesamt.md#OPT-03) · [OPT-05](gesamt.md#OPT-05) · [PMP-05](gesamt.md#PMP-05) · [REQ-SYS-0102](gesamt.md#REQ-SYS-0102)

Verwandt · [TEST-00271](nachweismatrix.md#TEST-00271) · [TEST-00273](nachweismatrix.md#TEST-00273)

<a id="TEST-00267"></a>

### TEST-00267 · test_m6_planner.py

direkt · [`test_no_added_heat_baseline_explains_unavoidable_upper_limit`](../../../tests/test_m6_planner.py#L77)

Die Planung trennt unvermeidbare passive Obergrenzenüberschreitung vom zusätzlichen Beitrag abgelehnter Heizkandidaten und nennt das validierte Zeitende.

Prüfbezug · [MPC-04](gesamt.md#MPC-04) · [COM-03](gesamt.md#COM-03)

Verwandt · [TEST-00268](nachweismatrix.md#TEST-00268) · [TEST-00277](nachweismatrix.md#TEST-00277)

<a id="TEST-00268"></a>

### TEST-00268 · test_m6_planner.py

direkt · [`test_passive_return_does_not_merge_independent_upper_limit_episodes`](../../../tests/test_m6_planner.py#L91)

Die passive Analyse trennt Rückkehr, Wechsel der Grenzvorgabe und noch offene Überschreitung als eigenständige Episoden mit separaten Zeitbereichen.

Prüfbezug · [COM-03](gesamt.md#COM-03)

Verwandt · [TEST-00267](nachweismatrix.md#TEST-00267)

<a id="TEST-00269"></a>

### TEST-00269 · test_m6_planner.py

direkt · [`test_deadline_and_version_fail_closed`](../../../tests/test_m6_planner.py#L124)

Zeitlimit, Abbruch oder veraltete Modellversion liefern keinen neuen Aktionsplan. Ein Horizont außerhalb 24 bis 72 Stunden wird abgewiesen.

Prüfbezug · [MPC-01](gesamt.md#MPC-01) · [REQ-SYS-0103](gesamt.md#REQ-SYS-0103)

Verwandt · [TEST-00270](nachweismatrix.md#TEST-00270)

<a id="TEST-00270"></a>

### TEST-00270 · test_m6_planner.py

direkt · [`test_timeout_after_a_completed_evaluation_returns_the_checked_action`](../../../tests/test_m6_planner.py#L139)

Tritt das Zeitlimit nach einer vollständigen Prüfung ein, bleibt die bereits validierte Nullwärmeaktion verfügbar und ist vom Sequencer annehmbar.

Prüfbezug · [NFR-01](gesamt.md#NFR-01) · [OPT-01](gesamt.md#OPT-01)

Verwandt · [TEST-00269](nachweismatrix.md#TEST-00269)

<a id="TEST-00271"></a>

### TEST-00271 · test_m6_planner.py

direkt · [`test_demand_keeps_searching_after_only_a_passive_plan_is_checked`](../../../tests/test_m6_planner.py#L159)

Bei vorhandenem Raumwärmebedarf beendet die Suche nach der geprüften Nullaktion nicht vorzeitig und findet einen zulässigen Impuls mit positiver Laufzeit.

Prüfbezug · [OPT-02](gesamt.md#OPT-02)

Verwandt · [TEST-00266](nachweismatrix.md#TEST-00266)

<a id="TEST-00272"></a>

### TEST-00272 · test_m6_planner.py

thematisch · [`test_aggregate_m4_uses_coarser_thermal_projection_only`](../../../tests/test_m6_planner.py#L177)

Eine gröbere thermische Projektion benötigt weniger als ein Drittel der Integrationsschritte bei unter 0,03 K Differenz in der geprüften Raumtemperatur.

Prüfbezug · [OPT-05](gesamt.md#OPT-05)

<a id="TEST-00273"></a>

### TEST-00273 · test_m6_planner.py

direkt · [`test_small_discrete_reference_search_agrees_and_is_repeatable`](../../../tests/test_m6_planner.py#L189)

Die kleine Referenzsuche erzeugt wiederholbar denselben Plan und Kandidatensatz mit Nullgruppe, Einzelgruppe und Mindestimpuls und liefert mindestens die verglichene reale Laufzeit.

Prüfbezug · [OPT-02](gesamt.md#OPT-02) · [OPT-06](gesamt.md#OPT-06)

Verwandt · [TEST-00266](nachweismatrix.md#TEST-00266) · [TEST-00274](nachweismatrix.md#TEST-00274)

<a id="TEST-00274"></a>

### TEST-00274 · test_m6_planner.py

direkt · [`test_reference_lattice_contains_bounded_followups_and_adaptive_strategies`](../../../tests/test_m6_planner.py#L215)

Die vollständige diskrete Referenz umfasst mehr Kombinationen als die begrenzte Suche, einschließlich Voröffnung und Heizoption in der dritten Periode.

Prüfbezug · [OPT-05](gesamt.md#OPT-05) · [PMP-05](gesamt.md#PMP-05)

Verwandt · [TEST-00273](nachweismatrix.md#TEST-00273)

<a id="TEST-00275"></a>

### TEST-00275 · test_m6_planner.py

direkt · [`test_actual_program_change_keeps_its_live_minimum_and_nominal_deadline`](../../../tests/test_m6_planner.py#L232)

Ein live bestätigter Programmwechsel hält sofort den Mindestzielbeginn und die bestehende zweistündige Nominalfrist auch in der Planertimeline fest.

Prüfbezug · [COM-02](gesamt.md#COM-02)

Verwandt · [TEST-00281](nachweismatrix.md#TEST-00281)

<a id="TEST-00276"></a>

### TEST-00276 · test_m6_planner.py

direkt · [`test_m4_diagnostic_allowance_and_storage_uncertainties_survive_snapshot`](../../../tests/test_m6_planner.py#L249)

Boden-, Massen- und Luftunsicherheit gehen separat in die Projektion ein. Der gespeicherte raumspezifische Aufschlag bleibt auf dem Zeitpfad wirksam.

Prüfbezug · [EST-05](gesamt.md#EST-05) · [MPC-07](gesamt.md#MPC-07)

<a id="TEST-00277"></a>

### TEST-00277 · test_m6_planner.py

direkt · [`test_known_later_setback_is_checked_against_passive_continuation`](../../../tests/test_m6_planner.py#L267)

Ein bekannter späterer Absenkzeitpunkt wird während der Nachwärme geprüft. Der Plan hält Nullwärme und erklärt Kandidatüberschreitungen anhand der späteren Grenze von 16,3 °C.

Prüfbezug · [COM-03](gesamt.md#COM-03) · [REQ-COM-0101](gesamt.md#REQ-COM-0101)

Verwandt · [TEST-00267](nachweismatrix.md#TEST-00267)

<a id="TEST-00278"></a>

### TEST-00278 · test_m6_planner.py

direkt · [`test_short_ventilation_keeps_reference_demand_and_independent_group_available`](../../../tests/test_m6_planner.py#L293)

Nach kurzer Lüftung bleibt der Schattenzustand nahe der Temperatur vor der Öffnung. Nur die betroffene Gruppe wird gesperrt. Unabhängige Gruppenwahl und Duty bleiben regulär.

Prüfbezug · [REQ-COM-0103](gesamt.md#REQ-COM-0103) · [REQ-COM-0104](gesamt.md#REQ-COM-0104)

Verwandt · [TEST-00279](nachweismatrix.md#TEST-00279) · [TEST-00280](nachweismatrix.md#TEST-00280)

<a id="TEST-00279"></a>

### TEST-00279 · test_m6_planner.py

direkt · [`test_short_ventilation_preserves_confirmed_demand_then_uses_local_long_setback`](../../../tests/test_m6_planner.py#L321)

Kurzlüftung erhält einen bereits vorhandenen Heizbedarf. Langlüftung senkt den lokalen Nominalwert um 2 K, während der andere Raum bei 21 °C bleibt.

Prüfbezug · [VNT-04](gesamt.md#VNT-04) · [REQ-COM-0103](gesamt.md#REQ-COM-0103)

Verwandt · [TEST-00278](nachweismatrix.md#TEST-00278)

<a id="TEST-00280"></a>

### TEST-00280 · test_m6_planner.py

direkt · [`test_short_window_reevaluation_preserves_already_accepted_pending_pulse`](../../../tests/test_m6_planner.py#L341)

Eine Neubewertung in Kurzlüftung ersetzt den bereits angenommenen wartenden Impuls nicht. Er beginnt zur gespeicherten Sekunde 600.

Prüfbezug · [REQ-COM-0103](gesamt.md#REQ-COM-0103)

Verwandt · [TEST-00278](nachweismatrix.md#TEST-00278)

<a id="TEST-00281"></a>

### TEST-00281 · test_m6_planner.py

direkt · [`test_planner_preheats_before_a_known_program_increase`](../../../tests/test_m6_planner.py#L359)

Der Plan beginnt bei bekanntem künftigem Komfortanstieg mit positivem Wärmeeintrag vor dem Umschaltzeitpunkt.

Prüfbezug · [SCH-05](gesamt.md#SCH-05) · [COM-02](gesamt.md#COM-02)

Verwandt · [TEST-00275](nachweismatrix.md#TEST-00275)

<a id="TEST-00282"></a>

### TEST-00282 · test_m6_planner.py

direkt · [`test_too_cold_manual_supply_reports_comfort_slack_and_no_mixer`](../../../tests/test_m6_planner.py#L386)

Zu kalter manueller Vorlauf ergibt keine Heizgruppe, meldet das Mindestkomfortdefizit und gibt einen prüfbaren Hinweis zu Vorlauf und Durchfluss.

Prüfbezug · [COM-02](gesamt.md#COM-02) · [MPC-08](gesamt.md#MPC-08) · [UI-04](gesamt.md#UI-04)

<a id="TEST-00283"></a>

### TEST-00283 · test_m6_planner.py

direkt · [`test_quantized_runtime_round_trips_into_m3_on_irregular_period`](../../../tests/test_m6_planner.py#L398)

Die Rückrechnung der quantisierten Laufzeit aus dem Duty-Prozentwert ergibt bei ungerader Periodendauer genau die angeforderte Sekundenzahl.

Prüfbezug · [PMP-01](gesamt.md#PMP-01) · [PWM-01](gesamt.md#PWM-01) · [OPT-03](gesamt.md#OPT-03)

<a id="TEST-00284"></a>

### TEST-00284 · test_m6_qualified.py

direkt · [`QualifiedPlanTest.test_real_model_release_acceptance_lease_and_loss_of_planning_service`](../../../tests/test_m6_qualified.py#L51)

Nach echtem Fit, getrenntem Endtest und Schattenprüfung nimmt der Aktor einen Plan mit positiver Laufzeit an. Replay ist ausgeschlossen. Bei Dienstausfall folgt nach Ablauf lokaler FALLBACK, auch nach Neustart gibt es kein Replay. Die Automatik übernimmt einen real berechneten Plan mit positiver Einschaltdauer und erhält den echten HA-Tick.

Prüfbezug · [RUN-02](gesamt.md#RUN-02) · [REQ-SYS-0103](gesamt.md#REQ-SYS-0103) · [REQ-SAFE-0103](gesamt.md#REQ-SAFE-0103)

Verwandt · [TEST-00288](nachweismatrix.md#TEST-00288) · [TEST-00642](nachweismatrix.md#TEST-00642) · [TEST-00643](nachweismatrix.md#TEST-00643) · [TEST-00644](nachweismatrix.md#TEST-00644)

<a id="TEST-00285"></a>

### TEST-00285 · test_m7_compute.py

direkt · [`test_native_worker_restores_model_identity_and_delivers_checked_intent`](../../../tests/test_m7_compute.py#L48)

Der native Worker rekonstruiert Modelltyp, Version und Sequenzzustand, liefert einen geprüften Plan mit positiver Laufzeit und lässt den Eingabeadapter unverändert.

Prüfbezug · [ARC-01](gesamt.md#ARC-01) · [REQ-SYS-0102](gesamt.md#REQ-SYS-0102)

Verwandt · [TEST-00286](nachweismatrix.md#TEST-00286)

<a id="TEST-00286"></a>

### TEST-00286 · test_m7_compute.py

direkt · [`test_isolated_fit_snapshot_preserves_frozen_evidence_identity`](../../../tests/test_m7_compute.py#L65)

Im isolierten Fit bleibt die eingefrorene Manifestkennung über Serialisierung erhalten und wird zusammen mit dem Inhalt im Beleg ausgegeben.

Prüfbezug · [LRN-04](gesamt.md#LRN-04) · [ARC-01](gesamt.md#ARC-01)

Verwandt · [TEST-00285](nachweismatrix.md#TEST-00285)

<a id="TEST-00287"></a>

### TEST-00287 · test_m7_compute.py

direkt · [`test_ha_app_stage_excludes_integration_credentials_and_private_data`](../../../tests/test_m7_compute.py#L87)

Das App-Staging enthält Dockerfile, Lizenz, Manifest und Worker-Server, aber keinen Integrationsclient, Laufzeitcode oder privaten Dokumentationsbaum.

Prüfbezug · [ARC-01](gesamt.md#ARC-01) · [NFR-04](gesamt.md#NFR-04)

Verwandt · [TEST-00294](nachweismatrix.md#TEST-00294)

<a id="TEST-00288"></a>

### TEST-00288 · test_m7_compute.py

direkt · [`test_ha_http_worker_can_cancel_learning_and_keeps_plan_slot_separate`](../../../tests/test_m7_compute.py#L101)

Planung und Lernjob verwenden getrennte Workerplätze. Lernstornierung und Planzeitlimit melden eigene Fehler, und bei Dienstausfall bleibt Fallback ohne übernehmbaren Plan.

Prüfbezug · [ARC-01](gesamt.md#ARC-01) · [NFR-01](gesamt.md#NFR-01) · [ARC-06](gesamt.md#ARC-06)

Verwandt · [TEST-00284](nachweismatrix.md#TEST-00284) · [TEST-00289](nachweismatrix.md#TEST-00289) · [TEST-00291](nachweismatrix.md#TEST-00291)

<a id="TEST-00289"></a>

### TEST-00289 · test_m7_compute.py

direkt · [`test_running_fit_cancels_when_checkpoint_disk_runs_low`](../../../tests/test_m7_compute.py#L197)

Sinkt der freie Speicher während des Fits unter die Grenze, meldet der Worker Ressourcenmangel und setzt das Abbruchsignal.

Prüfbezug · [NFR-03](gesamt.md#NFR-03)

Verwandt · [TEST-00288](nachweismatrix.md#TEST-00288)

<a id="TEST-00290"></a>

### TEST-00290 · test_m7_compute.py

thematisch · [`test_unprovisioned_ha_defers_jobs_before_building_snapshots`](../../../tests/test_m7_compute.py#L219)

Fehlt die lokale Rechendienstkonfiguration, melden die Jobs compute_unavailable, bevor ein Snapshot aufgebaut wird.

Prüfbezug · [ARC-06](gesamt.md#ARC-06)

<a id="TEST-00291"></a>

### TEST-00291 · test_m7_compute.py

thematisch · [`test_timed_out_prepare_keeps_slot_until_the_running_copy_finishes`](../../../tests/test_m7_compute.py#L231)

Eine Snapshot-Vorbereitung nach Zeitablauf lässt ihren Workerplatz bis zur tatsächlichen Beendigung belegt. Ein weiterer Plan meldet compute_busy.

Prüfbezug · [NFR-01](gesamt.md#NFR-01) · [NFR-02](gesamt.md#NFR-02)

Verwandt · [TEST-00288](nachweismatrix.md#TEST-00288) · [TEST-00479](nachweismatrix.md#TEST-00479)

<a id="TEST-00292"></a>

### TEST-00292 · test_m7_compute.py

direkt · [`test_thermal_water_optimization_preserves_states_and_diagnostics`](../../../tests/test_m7_compute.py#L257)

Die Wasserpfad-Optimierung liefert dieselben Zustände und Diagnosen wie die Referenz, einschließlich null Wärmeeintrag im inaktiven Kreis und Neuplanungsgrund beim Vorlaufwechsel.

Prüfbezug · [WAT-02](gesamt.md#WAT-02) · [WAT-06](gesamt.md#WAT-06)

<a id="TEST-00293"></a>

### TEST-00293 · test_m7_delivery.py

direkt · [`test_clone_requires_stopped_complete_demo_and_installs_real_files`](../../../tests/test_m7_delivery.py#L34)

Die Migration setzt eine vollständig gestoppte Demo voraus, installiert echte Komponentendateien und hält Anmeldedaten und Datenbankinhalt bei der internen Kopie byte- beziehungsweise wertgleich.

Prüfbezug · [NFR-05](gesamt.md#NFR-05) · [NFR-06](gesamt.md#NFR-06)

<a id="TEST-00294"></a>

### TEST-00294 · test_m7_delivery.py

direkt · [`test_deterministic_integration_package`](../../../tests/test_m7_delivery.py#L56)

Zwei Builds erzeugen ein byteidentisches Integrationsarchiv mit Manifest, Frontend, Worker-Startpunkt und unveränderter Projektlizenz.

Prüfbezug · [NFR-06](gesamt.md#NFR-06)

Verwandt · [TEST-00287](nachweismatrix.md#TEST-00287)

<a id="TEST-00295"></a>

### TEST-00295 · test_m7_delivery.py

direkt · [`test_mapped_import_does_not_inventory_the_house_or_store_other_csv_rows`](../../../tests/test_m7_delivery.py#L69)

REST- und CSV-Import arbeiten nur mit zugeordneter Entität, erzeugen kein Wohnungsinventar und schreiben keine fremden Zeilen oder Geheimnisse in den Projektspeicher.

Prüfbezug · [NFR-03](gesamt.md#NFR-03) · [NFR-04](gesamt.md#NFR-04)

Verwandt · [TEST-00296](nachweismatrix.md#TEST-00296)

<a id="TEST-00296"></a>

### TEST-00296 · test_m7_delivery.py

direkt · [`test_full_inventory_requires_a_separate_private_database`](../../../tests/test_m7_delivery.py#L94)

Eine vollständige Inventur wird im Projektarchivpfad abgelehnt, bevor ihr Datenverzeichnis entsteht.

Prüfbezug · [NFR-04](gesamt.md#NFR-04)

Verwandt · [TEST-00295](nachweismatrix.md#TEST-00295)

<a id="TEST-00297"></a>

### TEST-00297 · test_m7_delivery.py

thematisch · [`test_import_validates_report_destination_before_opening_journal`](../../../tests/test_m7_delivery.py#L102)

Ein unzulässiger Berichts-Zielpfad wird vor Anlage des Journals erkannt und erhält die bestehende Zieldatei.

Prüfbezug · [NFR-05](gesamt.md#NFR-05)

<a id="TEST-00298"></a>

### TEST-00298 · test_m7_pilot.py

direkt · [`test_synthetic_pilot_uses_virtual_electrical_evidence_and_real_snapshot_gaps`](../../../tests/test_m7_pilot.py#L11)

Der synthetische Pilot ist reproduzierbar, qualifiziert virtuelle Endpunkte und Watchdog anhand bestätigter Abschaltung und weist weder Standortübernahme noch gemessene Einsparung aus.

Prüfbezug · [SET-07](gesamt.md#SET-07) · [SAFE-08](gesamt.md#SAFE-08) · [NFR-08](gesamt.md#NFR-08)

Verwandt · [TEST-00300](nachweismatrix.md#TEST-00300) · [TEST-00472](nachweismatrix.md#TEST-00472) · [TEST-00478](nachweismatrix.md#TEST-00478)

<a id="TEST-00299"></a>

### TEST-00299 · test_m7_pilot.py

direkt · [`test_comfort_integration_excludes_missing_and_overlong_intervals`](../../../tests/test_m7_pilot.py#L36)

Komfortintegrale berücksichtigen nur abgedeckte Abschnitte mit überprüfbaren Messungen. Bei fehlender Abdeckung werden Unter- und Übertemperaturstunden nicht erfunden.

Prüfbezug · [ENE-08](gesamt.md#ENE-08)

<a id="TEST-00300"></a>

### TEST-00300 · test_m7_pilot.py

direkt · [`test_any_missing_set07_evidence_blocks_handover_documentation`](../../../tests/test_m7_pilot.py#L84)

Jeder fehlende Übernahmenachweis verhindert sowohl vollständige Pilotdokumentation als auch die Standortfreigabe.

Prüfbezug · [SET-07](gesamt.md#SET-07)

Verwandt · [TEST-00298](nachweismatrix.md#TEST-00298) · [TEST-00301](nachweismatrix.md#TEST-00301) · [TEST-00478](nachweismatrix.md#TEST-00478)

<a id="TEST-00301"></a>

### TEST-00301 · test_m7_pilot.py

direkt · [`test_partial_bindings_failed_outage_and_limit_attribution_are_blockers`](../../../tests/test_m7_pilot.py#L94)

Raumabdeckung, vollständige nicht überlappende Gruppenbindungen, rechtzeitiger unabhängiger Ausfalltest und korrekt zugeordnete Grenzbelege werden getrennt geprüft.

Prüfbezug · [SET-07](gesamt.md#SET-07) · [SAFE-01](gesamt.md#SAFE-01)

Verwandt · [TEST-00300](nachweismatrix.md#TEST-00300) · [TEST-00478](nachweismatrix.md#TEST-00478)

<a id="TEST-00302"></a>

### TEST-00302 · test_m7_project_data.py

direkt · [`test_project_round_trip_uses_exclusive_lease_and_restores_safe_state`](../../../tests/test_m7_project_data.py#L62)

Die Projektsicherung verlangt eine exklusive Sperre, schreibt ein privates Archiv mit den erwarteten fünf Dateien und stellt Revision, Konfiguration, Modell und Lerngeneration im sicheren Standby wieder her. Die bestätigte Projektlöschung erhält die Recorder-Testdatei.

Prüfbezug · [NFR-05](gesamt.md#NFR-05) · [ARC-04](gesamt.md#ARC-04) · [NFR-04](gesamt.md#NFR-04)

Verwandt · [TEST-00303](nachweismatrix.md#TEST-00303) · [TEST-00304](nachweismatrix.md#TEST-00304) · [TEST-00480](nachweismatrix.md#TEST-00480) · [TEST-00481](nachweismatrix.md#TEST-00481)

<a id="TEST-00303"></a>

### TEST-00303 · test_m7_project_data.py

direkt · [`test_corrupt_migration_preserves_source_and_never_activates_target`](../../../tests/test_m7_project_data.py#L103)

Eine OBSERVE-Datenbank mit nicht unterstütztem Schema blockiert die Wiederherstellung, erhält Quellcheckpoint und Datenbankbytes und hinterlässt ein frisches Ziel ohne temporäre Dateien.

Prüfbezug · [NFR-05](gesamt.md#NFR-05)

Verwandt · [TEST-00302](nachweismatrix.md#TEST-00302) · [TEST-00307](nachweismatrix.md#TEST-00307) · [TEST-00481](nachweismatrix.md#TEST-00481) · [TEST-00487](nachweismatrix.md#TEST-00487)

<a id="TEST-00304"></a>

### TEST-00304 · test_m7_project_data.py

direkt · [`test_interrupted_migration_discards_all_staged_files`](../../../tests/test_m7_project_data.py#L132)

Eine während der Migration ausgelöste Unterbrechung verwirft alle gestaffelten Dateien und erhält den unveränderten Quellspeicher.

Prüfbezug · [NFR-05](gesamt.md#NFR-05)

Verwandt · [TEST-00302](nachweismatrix.md#TEST-00302) · [TEST-00481](nachweismatrix.md#TEST-00481)

<a id="TEST-00305"></a>

### TEST-00305 · test_m7_project_data.py

direkt · [`test_legacy_forecast_rejections_gain_source_on_staged_restore`](../../../tests/test_m7_project_data.py#L157)

Gestaffelte Wiederherstellung ergänzt das Herkunftsfeld alter Prognoseablehnungen ohne erfundenen Quellenwert. Die Originalstruktur bleibt unverändert.

Prüfbezug · [NFR-05](gesamt.md#NFR-05)

<a id="TEST-00306"></a>

### TEST-00306 · test_m7_project_data.py

direkt · [`test_offline_actions_refuse_legacy_ha_lock`](../../../tests/test_m7_project_data.py#L179)

Eine aktive alte HA-Sperre verhindert sowohl Offline-Sicherung als auch Löschung und lässt den Checkpoint erhalten.

Prüfbezug · [NFR-05](gesamt.md#NFR-05)

<a id="TEST-00307"></a>

### TEST-00307 · test_m7_project_data.py

direkt · [`test_failed_normal_storage_setup_preserves_earlier_journal_and_checkpoint`](../../../tests/test_m7_project_data.py#L206)

Ein Datenbankfehler bei normalem Setup lässt das frühere Journal und den Checkpoint bytegenau erhalten.

Prüfbezug · [NFR-05](gesamt.md#NFR-05)

Verwandt · [TEST-00303](nachweismatrix.md#TEST-00303)

<a id="TEST-00308"></a>

### TEST-00308 · test_m7_project_data.py

direkt · [`test_confirmed_decision_retention_prunes_live_and_both_checkpoints_in_standby`](../../../tests/test_m7_project_data.py#L229)

Eine bestätigte Reduktion der Entscheidungshistorie auf zehn Tage übernimmt im Standby genau eine Veröffentlichung und bereinigt beide dauerhaften Zustandsstände bei gleicher Revision.

Prüfbezug · [NFR-03](gesamt.md#NFR-03) · [NFR-05](gesamt.md#NFR-05)

Verwandt · [TEST-00310](nachweismatrix.md#TEST-00310)

<a id="TEST-00309"></a>

### TEST-00309 · test_m7_project_data.py

direkt · [`test_diagnostics_discloses_only_fixed_projection_and_capacity`](../../../tests/test_m7_project_data.py#L269)

Diagnose exportiert pseudonyme Raumkennungen und gezählte Bindungen, blendet Geheimnisse aus und zeigt Speichergröße und Standardaufbewahrung 365/90/730 Tage.

Prüfbezug · [NFR-03](gesamt.md#NFR-03) · [NFR-04](gesamt.md#NFR-04)

Verwandt · [TEST-00480](nachweismatrix.md#TEST-00480) · [TEST-00484](nachweismatrix.md#TEST-00484)

<a id="TEST-00310"></a>

### TEST-00310 · test_m7_project_data.py

direkt · [`test_default_retention_and_policy_cas_at_simulated_cutoffs`](../../../tests/test_m7_project_data.py#L282)

Die Aufbewahrung löscht abgelaufene Rohereignisse, bewahrt noch gültige Messungen und getrennte Qualitätsaggregate. Veraltete oder unbestätigte Richtlinienänderungen werden abgelehnt.

Prüfbezug · [NFR-03](gesamt.md#NFR-03) · [UI-06](gesamt.md#UI-06)

Verwandt · [TEST-00308](nachweismatrix.md#TEST-00308) · [TEST-00311](nachweismatrix.md#TEST-00311)

<a id="TEST-00311"></a>

### TEST-00311 · test_m7_project_data.py

direkt · [`test_learning_reference_cannot_slide_after_retention_or_restore`](../../../tests/test_m7_project_data.py#L330)

Wenn Aufbewahrung den Referenzanfang entfernt, bleibt die eingefrorene Kennung erhalten und das Manifest scheitert auch nach Neustart, statt auf jüngere Daten zu rutschen.

Prüfbezug · [LRN-04](gesamt.md#LRN-04) · [NFR-03](gesamt.md#NFR-03)

Verwandt · [TEST-00242](nachweismatrix.md#TEST-00242) · [TEST-00310](nachweismatrix.md#TEST-00310) · [TEST-00312](nachweismatrix.md#TEST-00312) · [TEST-00313](nachweismatrix.md#TEST-00313) · [TEST-00314](nachweismatrix.md#TEST-00314)

<a id="TEST-00312"></a>

### TEST-00312 · test_m7_project_data.py

direkt · [`test_learning_rejects_late_evidence_changes_within_pinned_window`](../../../tests/test_m7_project_data.py#L375)

Eine verspätete Stichprobe im eingefrorenen Referenzintervall macht den Beleg ungültig. Wiederholte Abfrage ohne neue Stichprobe hält vorher seine Kennung.

Prüfbezug · [LRN-04](gesamt.md#LRN-04)

Verwandt · [TEST-00243](nachweismatrix.md#TEST-00243) · [TEST-00311](nachweismatrix.md#TEST-00311)

<a id="TEST-00313"></a>

### TEST-00313 · test_m7_project_data.py

direkt · [`test_learning_manifest_and_retention_are_serialized`](../../../tests/test_m7_project_data.py#L390)

Parallele Manifestbildung und Aufbewahrung verwenden konsistente Zeitstände. Nach der Kürzung ist der ursprüngliche eingefrorene Anfang nicht mehr freigabefähig.

Prüfbezug · [NFR-05](gesamt.md#NFR-05) · [LRN-04](gesamt.md#LRN-04)

Verwandt · [TEST-00244](nachweismatrix.md#TEST-00244) · [TEST-00311](nachweismatrix.md#TEST-00311) · [TEST-00314](nachweismatrix.md#TEST-00314)

<a id="TEST-00314"></a>

### TEST-00314 · test_m7_project_data.py

direkt · [`test_retention_rollback_keeps_evidence_and_unexpired_anchor_together`](../../../tests/test_m7_project_data.py#L426)

Eine fehlgeschlagene Löschtransaktion erhält Referenzkennung und Rohbelege gemeinsam, sodass der eingefrorene Lauf weiter überprüfbar bleibt.

Prüfbezug · [NFR-05](gesamt.md#NFR-05) · [LRN-04](gesamt.md#LRN-04)

Verwandt · [TEST-00311](nachweismatrix.md#TEST-00311) · [TEST-00313](nachweismatrix.md#TEST-00313)

<a id="TEST-00315"></a>

### TEST-00315 · test_observe_forecast_reads.py

direkt · [`test_short_report_uses_time_index_and_reads_coverage_once`](../../../tests/test_observe_forecast_reads.py#L47)

Ein kurzer Bericht liest Ereignisfenster einmal per Zeitindex und lädt die Abdeckung einmal. Die notwendige Vormessung bleibt enthalten.

Prüfbezug · [HIS-06](gesamt.md#HIS-06)

Verwandt · [TEST-00316](nachweismatrix.md#TEST-00316) · [TEST-00317](nachweismatrix.md#TEST-00317) · [TEST-00342](nachweismatrix.md#TEST-00342)

<a id="TEST-00316"></a>

### TEST-00316 · test_observe_forecast_reads.py

direkt · [`test_forecast_prior_preserves_cutoff_receipts_ties_and_per_signal_coverage`](../../../tests/test_observe_forecast_reads.py#L64)

Die Vormessungsabfrage erhält Gleichstände und verspätete Empfänge und beschränkt die belegte Abdeckung auf die jeweilige Bindung und den abgefragten Kenntnisstand.

Prüfbezug · [HIS-06](gesamt.md#HIS-06)

Verwandt · [TEST-00315](nachweismatrix.md#TEST-00315)

<a id="TEST-00317"></a>

### TEST-00317 · test_observe_forecast_reads.py

direkt · [`test_append_can_commit_while_report_decodes_its_snapshot`](../../../tests/test_observe_forecast_reads.py#L90)

Ein gleichzeitiger Schreibvorgang kann während der Dekodierung abschließen. Der laufende Bericht sieht den alten konsistenten Stand, die nächste Abfrage beide Ereignisse.

Prüfbezug · [NFR-05](gesamt.md#NFR-05)

Verwandt · [TEST-00315](nachweismatrix.md#TEST-00315)

<a id="TEST-00318"></a>

### TEST-00318 · test_observe_quality.py

direkt · [`test_exact_flanks_and_unchanged_contact_cross_window_boundaries`](../../../tests/test_observe_quality.py#L49)

Sekundengenaue Flanken ergeben 21,000001 und 35 Sekunden Pumpenlauf in zwei Rastern. Ein nachweisbar unveränderter Kontakt bleibt mit voller Abdeckung geschlossen.

Prüfbezug · [HIS-05](gesamt.md#HIS-05) · [DAT-02](gesamt.md#DAT-02)

Verwandt · [TEST-00319](nachweismatrix.md#TEST-00319) · [TEST-00335](nachweismatrix.md#TEST-00335)

<a id="TEST-00319"></a>

### TEST-00319 · test_observe_quality.py

direkt · [`test_binary_gap_and_snapshots_never_invent_a_switch_time`](../../../tests/test_observe_quality.py#L74)

Nach belegten fünf Sekunden Pumpenlauf ergeben Lücke und bloßer Snapshot keine weitere bestätigte Laufzeit oder erfundene Flanke.

Prüfbezug · [HIS-05](gesamt.md#HIS-05) · [DAT-02](gesamt.md#DAT-02)

Verwandt · [TEST-00318](nachweismatrix.md#TEST-00318) · [TEST-00324](nachweismatrix.md#TEST-00324) · [TEST-00332](nachweismatrix.md#TEST-00332)

<a id="TEST-00320"></a>

### TEST-00320 · test_observe_quality.py

direkt · [`test_csv_availability_and_duty_commands_do_not_prove_pump_runtime`](../../../tests/test_observe_quality.py#L94)

Historische CSV-Verfügbarkeit und ein Duty-Befehl von 50 Prozent liefern keinen bestätigten Pumpenlauf. Der Sollwert bleibt separat numerisch erhalten.

Prüfbezug · [HIS-05](gesamt.md#HIS-05) · [ACT-05](gesamt.md#ACT-05)

Verwandt · [TEST-00334](nachweismatrix.md#TEST-00334)

<a id="TEST-00321"></a>

### TEST-00321 · test_observe_quality.py

direkt · [`test_analog_values_weighted_and_report_rename_units_and_long_gap`](../../../tests/test_observe_quality.py#L108)

Analoge Werte werden zeitgewichtet. Unvollständige Intervalle bleiben ohne Gesamtwert, während Umbenennung, fehlende Zeitabschnitte und Alterung separat erscheinen.

Prüfbezug · [HIS-03](gesamt.md#HIS-03) · [HIS-05](gesamt.md#HIS-05)

Verwandt · [TEST-00322](nachweismatrix.md#TEST-00322) · [TEST-00338](nachweismatrix.md#TEST-00338)

<a id="TEST-00322"></a>

### TEST-00322 · test_observe_quality.py

direkt · [`test_optional_short_analog_interpolation_and_snapshot_age`](../../../tests/test_observe_quality.py#L142)

Kurze analoge Interpolation liefert 21 °C als geschätzt. Nicht belegtes Snapshot-Alter wird beanstandet und eine fehlende kritische Maximalaltergrenze angezeigt.

Prüfbezug · [HIS-06](gesamt.md#HIS-06) · [DAT-03](gesamt.md#DAT-03)

Verwandt · [TEST-00321](nachweismatrix.md#TEST-00321)

<a id="TEST-00323"></a>

### TEST-00323 · test_observe_quality.py

direkt · [`test_fusion_keeps_reported_spread_and_never_blends_origins`](../../../tests/test_observe_quality.py#L158)

Gewichtete Temperaturfusion verwirft den 26-°C-Ausreißer und berichtet dennoch die Gesamtstreuung. Beobachtete und synthetische Raumwerte bleiben getrennt.

Prüfbezug · [DAT-04](gesamt.md#DAT-04)

<a id="TEST-00324"></a>

### TEST-00324 · test_observe_quality.py

direkt · [`test_ambiguous_order_cannot_assert_an_edge_or_a_state`](../../../tests/test_observe_quality.py#L175)

Bei mehrdeutiger Quellreihenfolge bleibt der Zeitraum ab der widersprüchlichen Flanke ohne bestätigten Zustand.

Prüfbezug · [HIS-04](gesamt.md#HIS-04) · [HIS-05](gesamt.md#HIS-05)

Verwandt · [TEST-00319](nachweismatrix.md#TEST-00319)

<a id="TEST-00325"></a>

### TEST-00325 · test_observe_quality.py

direkt · [`test_pwm_hypothesis_uses_only_contiguous_confirmed_cycles`](../../../tests/test_observe_quality.py#L190)

Die PWM-Vermutung von 60 s verwendet zwei zusammenhängend bestätigte Zyklen. Mit einer Lücke wird keine Periodenhypothese ausgegeben.

Prüfbezug · [HIS-03](gesamt.md#HIS-03)

<a id="TEST-00326"></a>

### TEST-00326 · test_observe_quality.py

direkt · [`test_two_simulated_heating_and_cooling_phases_do_not_qualify_as_observed`](../../../tests/test_observe_quality.py#L208)

Zwei simulierte Heiz- und Kühlphasen bleiben synthetisch und erfüllen den Nachweis beobachteter Phasen nicht.

Prüfbezug · [SET-03](gesamt.md#SET-03)

<a id="TEST-00327"></a>

### TEST-00327 · test_observe_quality.py

direkt · [`test_forecasts_respect_issue_receipt_validity_and_synthetic_origin`](../../../tests/test_observe_quality.py#L231)

Das Wetterarchiv dedupliziert identische Daten und berücksichtigt Ausgabe, Empfang, Zielgültigkeit sowie Herkunft. Eine Beobachtung kann nicht als Prognose eingefügt werden.

Prüfbezug · [HIS-07](gesamt.md#HIS-07)

<a id="TEST-00328"></a>

### TEST-00328 · test_observe_quality.py

direkt · [`test_certified_query_anchor_supports_only_the_logical_window`](../../../tests/test_observe_quality.py#L266)

Ein zertifizierter Anfrageanker belegt die logische Stunde und einen bestätigten Ausschaltzeitpunkt, ohne den davor liegenden Zeitraum als Abdeckung auszugeben.

Prüfbezug · [HIS-06](gesamt.md#HIS-06)

Verwandt · [TEST-00335](nachweismatrix.md#TEST-00335)

<a id="TEST-00329"></a>

### TEST-00329 · test_observe_quality.py

direkt · [`test_export_from_store_pseudonymizes_and_shifts_matching_entities`](../../../tests/test_observe_quality.py#L282)

Export pseudonymisiert Entitäten konsistent in Bericht und Zuordnung, verschiebt den Zeitbezug und verweigert ein bereits vorhandenes Zielverzeichnis.

Prüfbezug · [NFR-04](gesamt.md#NFR-04) · [HIS-08](gesamt.md#HIS-08)

<a id="TEST-00330"></a>

### TEST-00330 · test_observe_quality.py

direkt · [`test_reconnecting_with_an_old_temperature_does_not_refresh_it`](../../../tests/test_observe_quality.py#L313)

Ein alter Temperaturwert beim Wiederverbinden behält sein tatsächliches Alter von 80 s und liefert nach der erlaubten Haltezeit keinen verwendbaren Minutenwert.

Prüfbezug · [DAT-03](gesamt.md#DAT-03)

Verwandt · [TEST-00331](nachweismatrix.md#TEST-00331) · [TEST-00355](nachweismatrix.md#TEST-00355)

<a id="TEST-00331"></a>

### TEST-00331 · test_observe_quality.py

direkt · [`test_live_disconnect_gaps_do_not_extend_analog_holds_or_interpolate_across_sessions`](../../../tests/test_observe_quality.py#L325)

Zwischen getrennten Live-Sitzungen wird der alte Wert weder gehalten noch interpoliert. Nur tatsächlich abgedeckte 30 Sekunden gehen in das Teilmittel ein.

Prüfbezug · [HIS-06](gesamt.md#HIS-06)

Verwandt · [TEST-00330](nachweismatrix.md#TEST-00330)

<a id="TEST-00332"></a>

### TEST-00332 · test_observe_quality.py

direkt · [`test_changed_reconnect_snapshot_retains_the_earlier_proven_run_time`](../../../tests/test_observe_quality.py#L340)

Geänderter Wiederverbindungssnapshot erhält die vorher belegten 20 s Pumpenlauf, lässt 20 s unbelegt und erfindet keine Schaltzeit.

Prüfbezug · [HIS-05](gesamt.md#HIS-05)

Verwandt · [TEST-00319](nachweismatrix.md#TEST-00319)

<a id="TEST-00333"></a>

### TEST-00333 · test_observe_quality.py

direkt · [`test_numeric_samples_require_a_unit_unless_explicitly_dimensionless`](../../../tests/test_observe_quality.py#L356)

Numerische Messwerte ohne Einheit oder mit Einheitenkonflikt bleiben unbrauchbar. Ein ausdrücklich dimensionsloses Verhältnis darf mit Einheit 1 ausgewertet werden.

Prüfbezug · [REQ-DAT-0102](gesamt.md#REQ-DAT-0102)

<a id="TEST-00334"></a>

### TEST-00334 · test_observe_quality.py

direkt · [`test_mapping_revisions_do_not_turn_historical_commands_into_feedback`](../../../tests/test_observe_quality.py#L370)

Nach Wechsel von Pumpenbefehl zu Rückmeldung bleibt Version 1 historisch Befehl. Unbestätigte Daten in Version 2 liefern keine beobachtete Rückmeldung.

Prüfbezug · [ACT-05](gesamt.md#ACT-05) · [REQ-DAT-0100](gesamt.md#REQ-DAT-0100)

Verwandt · [TEST-00320](nachweismatrix.md#TEST-00320) · [TEST-00343](nachweismatrix.md#TEST-00343)

<a id="TEST-00335"></a>

### TEST-00335 · test_observe_quality.py

direkt · [`test_report_inputs_preserve_chunked_proof_since_the_real_prior_state`](../../../tests/test_observe_quality.py#L400)

Nur lückenlose Abdeckung seit dem echten Vorzustand belegt volle Pumpenlaufzeit. Unterbrochene Abdeckung erzeugt keinen verwendbaren Laufzeitwert.

Prüfbezug · [HIS-06](gesamt.md#HIS-06) · [DAT-02](gesamt.md#DAT-02)

Verwandt · [TEST-00318](nachweismatrix.md#TEST-00318) · [TEST-00328](nachweismatrix.md#TEST-00328) · [TEST-00342](nachweismatrix.md#TEST-00342)

<a id="TEST-00336"></a>

### TEST-00336 · test_observe_quality.py

direkt · [`test_unverified_analog_value_has_presence_but_no_usable_coverage`](../../../tests/test_observe_quality.py#L420)

Eine als verdächtig eingestufte Analogmessung zählt zur vorhandenen, aber nicht zur nutzbaren Abdeckung. Der Minutenwert bleibt ohne verwendbare Temperatur.

Prüfbezug · [DAT-03](gesamt.md#DAT-03) · [REQ-DAT-0100](gesamt.md#REQ-DAT-0100)

<a id="TEST-00337"></a>

### TEST-00337 · test_observe_quality.py

direkt · [`test_report_export_forecasts_only_include_selected_source_and_weather_bindings`](../../../tests/test_observe_quality.py#L435)

Der Berichtsexport zählt nur archivierte Prognosepunkte der gewählten Quelle und Wetterbindung.

Prüfbezug · [NFR-04](gesamt.md#NFR-04)

<a id="TEST-00338"></a>

### TEST-00338 · test_observe_quality.py

direkt · [`test_coverage_denominator_spans_all_versions_and_freshness_uses_latest`](../../../tests/test_observe_quality.py#L462)

Abdeckung verwendet den gesamten Zeitraum über Bindungsversionen hinweg. Die jüngste Messung ist frisch, obwohl 3540 Sekunden zuvor unbelegt sind.

Prüfbezug · [HIS-03](gesamt.md#HIS-03) · [DAT-03](gesamt.md#DAT-03)

Verwandt · [TEST-00321](nachweismatrix.md#TEST-00321)

<a id="TEST-00339"></a>

### TEST-00339 · test_observe_store.py

direkt · [`test_store_keeps_order_raw_receipt_and_distinct_provenance`](../../../tests/test_observe_store.py#L43)

Der Speicher erhält Rohwerte und beide Zeitstempel, sortiert gleichzeitige Ereignisse und dedupliziert identische Eingaben getrennt nach Beobachtungsherkunft.

Prüfbezug · [HIS-04](gesamt.md#HIS-04) · [REQ-DAT-0100](gesamt.md#REQ-DAT-0100) · [REQ-DAT-0101](gesamt.md#REQ-DAT-0101)

Verwandt · [TEST-00340](nachweismatrix.md#TEST-00340) · [TEST-00341](nachweismatrix.md#TEST-00341)

<a id="TEST-00340"></a>

### TEST-00340 · test_observe_store.py

direkt · [`test_block_failure_and_concurrent_retry_are_atomic`](../../../tests/test_observe_store.py#L66)

Ein fehlerhafter Importblock schreibt weder Ereignis noch Blockmarkierung. Vier parallele Wiederholungen erzeugen genau einen vollständigen Block samt Rohinhalt.

Prüfbezug · [HIS-04](gesamt.md#HIS-04) · [NFR-05](gesamt.md#NFR-05)

Verwandt · [TEST-00339](nachweismatrix.md#TEST-00339)

<a id="TEST-00341"></a>

### TEST-00341 · test_observe_store.py

direkt · [`test_late_live_corroboration_keeps_original_and_previous_state`](../../../tests/test_observe_store.py#L85)

Verspätete Live-Bestätigung ergänzt frühere Zustandsbelege mit eigener Empfangszeit, bewahrt Rohdaten und ursprüngliche Empfangszeit und markiert Widersprüche.

Prüfbezug · [HIS-04](gesamt.md#HIS-04) · [REQ-DAT-0100](gesamt.md#REQ-DAT-0100) · [REQ-DAT-0101](gesamt.md#REQ-DAT-0101)

Verwandt · [TEST-00339](nachweismatrix.md#TEST-00339)

<a id="TEST-00342"></a>

### TEST-00342 · test_observe_store.py

direkt · [`test_report_inputs_include_coverage_back_to_the_prior_state`](../../../tests/test_observe_store.py#L107)

Eine Berichtsabfrage umfasst die relevanten, auch vor der linken Grenze liegenden Abdeckungsabschnitte seit der letzten Vormessung.

Prüfbezug · [HIS-06](gesamt.md#HIS-06)

Verwandt · [TEST-00315](nachweismatrix.md#TEST-00315) · [TEST-00335](nachweismatrix.md#TEST-00335)

<a id="TEST-00343"></a>

### TEST-00343 · test_observe_store.py

direkt · [`test_mappings_retain_versions_and_reject_stale_imports_atomically`](../../../tests/test_observe_store.py#L127)

Veraltete oder widersprüchliche Importrevisionen werden atomar abgewiesen. Versionierte Zuordnungen bleiben unter Autorität der laufenden OBSERVE-Bindung erhalten.

Prüfbezug · [NFR-05](gesamt.md#NFR-05)

Verwandt · [TEST-00334](nachweismatrix.md#TEST-00334) · [TEST-00344](nachweismatrix.md#TEST-00344) · [TEST-00347](nachweismatrix.md#TEST-00347)

<a id="TEST-00344"></a>

### TEST-00344 · test_observe_store.py

direkt · [`test_legacy_migration_leaves_unavailable_versions_unverified`](../../../tests/test_observe_store.py#L157)

Altdaten ohne vollständige Zuordnungshistorie bleiben als unbestätigt gekennzeichnet. Die Migration erfindet keine Versionszuordnung für nicht belegte Ereignisse.

Prüfbezug · [NFR-05](gesamt.md#NFR-05) · [REQ-DAT-0100](gesamt.md#REQ-DAT-0100)

Verwandt · [TEST-00343](nachweismatrix.md#TEST-00343)

<a id="TEST-00345"></a>

### TEST-00345 · test_observe_store.py

direkt · [`test_rest_resumes_two_overlapping_day_blocks_and_keeps_real_midnight_updates`](../../../tests/test_observe_store.py#L201)

Nach Abbruch des zweiten Tagesblocks setzt der REST-Import genau dort fort. Eine erneute Wiederholung überspringt beide Blöcke und erhält die echte Mitternachtsflanke.

Prüfbezug · [HIS-02](gesamt.md#HIS-02) · [HIS-04](gesamt.md#HIS-04) · [HIS-06](gesamt.md#HIS-06)

Verwandt · [TEST-00035](nachweismatrix.md#TEST-00035) · [TEST-00040](nachweismatrix.md#TEST-00040)

<a id="TEST-00346"></a>

### TEST-00346 · test_observe_store.py

direkt · [`test_csv_original_remains_unverified_with_rename_and_missing_values`](../../../tests/test_observe_store.py#L229)

Alternativer CSV-Import bewahrt unbekannte und leere Originalzustände, reale null und NaN getrennt, einschließlich Alias und unbestätigter Herkunft.

Prüfbezug · [HIS-02](gesamt.md#HIS-02) · [DAT-02](gesamt.md#DAT-02) · [REQ-DAT-0101](gesamt.md#REQ-DAT-0101)

Verwandt · [TEST-00032](nachweismatrix.md#TEST-00032)

<a id="TEST-00347"></a>

### TEST-00347 · test_observe_store.py

direkt · [`test_stable_registry_id_and_returning_alias`](../../../tests/test_observe_store.py#L258)

Die Registrierung bindet die Signal-ID an Quelle und stabilen Schlüssel, nicht an den aktuellen Entitätsnamen. Rückkehrende Aliasse werden korrekt aufgelöst, überlappende abgelehnt.

Prüfbezug · [REQ-SYS-0104](gesamt.md#REQ-SYS-0104)

Verwandt · [TEST-00072](nachweismatrix.md#TEST-00072) · [TEST-00343](nachweismatrix.md#TEST-00343)

<a id="TEST-00348"></a>

### TEST-00348 · test_observe_store.py

direkt · [`test_calendar_page_has_real_duration_around_dst`](../../../tests/test_observe_store.py#L282)

Zwei benachbarte zivile Tagesblöcke am Sommerzeitwechsel umfassen tatsächlich 23 und 24 Stunden.

Prüfbezug · [TIM-02](gesamt.md#TIM-02)

<a id="TEST-00349"></a>

### TEST-00349 · test_observe_store.py

direkt · [`test_rest_history_uses_documented_get_filters_and_omits_presence_flags`](../../../tests/test_observe_store.py#L287)

Der HA-Historienabruf filtert die angegebenen Entitäten und Endzeit im dokumentierten GET-Pfad und fordert alle relevanten Zustandsänderungen an.

Prüfbezug · [HIS-02](gesamt.md#HIS-02)

Verwandt · [TEST-00351](nachweismatrix.md#TEST-00351)

<a id="TEST-00350"></a>

### TEST-00350 · test_observe_store.py

direkt · [`test_home_assistant_clients_reject_credential_redirects`](../../../tests/test_observe_store.py#L298)

Bei REST- und WebSocket-Umleitungen werden keine Anmeldedaten an das Ziel weitergeleitet und beide Zugriffe brechen mit Fehler ab.

Prüfbezug · [NFR-04](gesamt.md#NFR-04)

<a id="TEST-00351"></a>

### TEST-00351 · test_observe_store.py

direkt · [`test_real_home_assistant_history_and_inventory`](../../../tests/test_observe_store.py#L329)

Echtes HA liefert Geräte- und Entitätsinventar mit Herkunftsnachweisen sowie getrennt einen Vormesswert, die echte Startflanke und die folgende reine Attributänderung.

Prüfbezug · [HIS-01](gesamt.md#HIS-01) · [HIS-02](gesamt.md#HIS-02) · [HIS-06](gesamt.md#HIS-06)

Verwandt · [TEST-00349](nachweismatrix.md#TEST-00349)

<a id="TEST-00352"></a>

### TEST-00352 · test_primary_forecast.py

direkt · [`test_recorder_wins_over_a_live_carry_and_an_identical_report_refreshes_it`](../../../tests/test_primary_forecast.py#L12)

Recorder-Rohwerte verdrängen einen älteren Live-Übertrag. Eine unveränderte spätere Meldung verlängert die bestätigte Haltezeit mit ausgewiesener Herkunft.

Prüfbezug · [DAT-03](gesamt.md#DAT-03)

Verwandt · [TEST-00383](nachweismatrix.md#TEST-00383)

<a id="TEST-00353"></a>

### TEST-00353 · test_primary_forecast.py

direkt · [`test_recorder_co2_forms_a_trend_without_a_live_journal`](../../../tests/test_primary_forecast.py#L38)

Frische Recorder-CO₂-Rohwerte können einen positiven Lüftungstrend ohne örtliches Journal belegen. Dieselbe letzte Konzentration ohne ausreichende Verlaufspunkte bleibt unbekannt.

Prüfbezug · [REQ-PLN-0002](gesamt.md#REQ-PLN-0002)

Verwandt · [TEST-00389](nachweismatrix.md#TEST-00389)

<a id="TEST-00354"></a>

### TEST-00354 · test_primary_forecast.py

direkt · [`test_target_accepts_only_fresh_observations_of_the_issued_signal`](../../../tests/test_primary_forecast.py#L62)

Die Zielstunde wird nur mit frischen Beobachtungen des bei Ausgabe verwendeten Signals abgerechnet. Eine fehlende belegte Öffnung bleibt unbekannt.

Prüfbezug · [REQ-DAT-0003](gesamt.md#REQ-DAT-0003) · [REQ-PLN-0001](gesamt.md#REQ-PLN-0001)

Verwandt · [TEST-00355](nachweismatrix.md#TEST-00355) · [TEST-00356](nachweismatrix.md#TEST-00356) · [TEST-00385](nachweismatrix.md#TEST-00385)

<a id="TEST-00355"></a>

### TEST-00355 · test_primary_forecast.py

direkt · [`test_old_recorder_state_does_not_cross_a_signal_policy_boundary`](../../../tests/test_primary_forecast.py#L102)

Der alte Recorder-Zustand bleibt nach Änderung der Signalpolitik nicht als aktueller Messwert verfügbar. Ein neuer gültiger Wert wird als 24 °C ausgewiesen.

Prüfbezug · [DAT-03](gesamt.md#DAT-03)

Verwandt · [TEST-00330](nachweismatrix.md#TEST-00330) · [TEST-00354](nachweismatrix.md#TEST-00354)

<a id="TEST-00356"></a>

### TEST-00356 · test_primary_forecast.py

direkt · [`test_target_reads_historical_live_binding_after_deactivation`](../../../tests/test_primary_forecast.py#L117)

Eine deaktivierte Live-Bindung bleibt für die historische Zielstunde der ausgegebenen Prognose korrekt auswertbar.

Prüfbezug · [REQ-DAT-0003](gesamt.md#REQ-DAT-0003)

Verwandt · [TEST-00354](nachweismatrix.md#TEST-00354)

<a id="TEST-00357"></a>

### TEST-00357 · test_primary_storage.py

direkt · [`test_buffer_limits_keep_quiet_signal_and_do_not_bridge_evicted_states`](../../../tests/test_primary_storage.py#L113)

Der begrenzte Puffer bewahrt den ruhigen Sensor, verdrängt alte belebte Ereignisse ohne Lücken zu überbrücken und verwendet mitgespeicherte Einheiten und belegte Vorzustände ohne Rohattribute.

Prüfbezug · [REQ-DAT-0002](gesamt.md#REQ-DAT-0002)

Verwandt · [TEST-00358](nachweismatrix.md#TEST-00358)

<a id="TEST-00358"></a>

### TEST-00358 · test_primary_storage.py

direkt · [`test_real_recorder_avoids_duplicate_writes_and_preserves_live_settlement`](../../../tests/test_primary_storage.py#L147)

Echter Recorder verhindert redundante Journalzeilen, ausgeschlossene oder ausfallende Quellen fallen auf Journal zurück. Zum Ende der Zielstunde bleibt der Istwert zunächst offen. Nach Recorder-Commit und Speicherkarenz rechnet die Zielstunde 21 °C und die bestätigte Öffnung ab, ohne HA-Dienst aufzurufen.

Prüfbezug · [REQ-DAT-0001](gesamt.md#REQ-DAT-0001) · [REQ-DAT-0002](gesamt.md#REQ-DAT-0002) · [REQ-DAT-0003](gesamt.md#REQ-DAT-0003) · [REQ-DAT-0006](gesamt.md#REQ-DAT-0006) · [REQ-SAFE-0001](gesamt.md#REQ-SAFE-0001) · [REQ-PLN-0001](gesamt.md#REQ-PLN-0001)

Verwandt · [TEST-00357](nachweismatrix.md#TEST-00357) · [TEST-00359](nachweismatrix.md#TEST-00359) · [TEST-00871](nachweismatrix.md#TEST-00871)

<a id="TEST-00359"></a>

### TEST-00359 · test_primary_storage.py

direkt · [`test_real_recorder_routes_59_measurements_across_profile_changes`](../../../tests/test_primary_storage.py#L285)

Alle 59 Messbindungen schreiben anfangs Journal und wechseln nach Recorder-Nachweis unabhängig von fehlendem, altem oder v2-Profil. Der Modellabruf adressiert nur 52 benötigte Bindungen, übrige Messungen bleiben im Recorder belegbar.

Prüfbezug · [REQ-DAT-0001](gesamt.md#REQ-DAT-0001) · [REQ-DAT-0002](gesamt.md#REQ-DAT-0002)

Verwandt · [TEST-00358](nachweismatrix.md#TEST-00358)

<a id="TEST-00360"></a>

### TEST-00360 · test_profiles.py

thematisch · [`ProfileTest.test_single_loop_round_trip`](../../../tests/test_profiles.py#L18)

Das synthetische Einraumprofil enthält je einen Raum, Kreis und Ventilausgang und bleibt beim JSON-Rundlauf vollständig gleich.

Prüfbezug · [REQ-SYS-0100](gesamt.md#REQ-SYS-0100)

Verwandt · [TEST-00361](nachweismatrix.md#TEST-00361) · [TEST-00362](nachweismatrix.md#TEST-00362)

<a id="TEST-00361"></a>

### TEST-00361 · test_profiles.py

thematisch · [`ProfileTest.test_open_rooms_round_trip`](../../../tests/test_profiles.py#L21)

Das offene Zweiraumprofil enthält zwei Räume und Kreise mit getrennten Ventilgruppen und bleibt im JSON-Rundlauf gleich.

Prüfbezug · [REQ-SYS-0100](gesamt.md#REQ-SYS-0100)

Verwandt · [TEST-00360](nachweismatrix.md#TEST-00360)

<a id="TEST-00362"></a>

### TEST-00362 · test_profiles.py

direkt · [`ProfileTest.test_shared_valve_round_trip`](../../../tests/test_profiles.py#L24)

Das gekoppelte Profil erhält zwei Räume und Kreise unter einer einzigen Ventilgruppe beim vollständigen JSON-Rundlauf.

Prüfbezug · [CFG-02](gesamt.md#CFG-02)

Verwandt · [TEST-00360](nachweismatrix.md#TEST-00360) · [TEST-00363](nachweismatrix.md#TEST-00363)

<a id="TEST-00363"></a>

### TEST-00363 · test_profiles.py

direkt · [`ProfileTest.test_shared_fixture_preserves_shared_bindings_unknowns_and_conflict`](../../../tests/test_profiles.py#L27)

Das Profil bewahrt gemeinsamen Vorlauf und gemeinsames Ventil, unterscheidet Flächenheizung und Heizkörper und dokumentiert unbekannte Längen sowie den Komfortkonflikt mit Obergrenze 20,3 °C.

Prüfbezug · [SYS-03](gesamt.md#SYS-03) · [CFG-02](gesamt.md#CFG-02) · [CFG-03](gesamt.md#CFG-03) · [CFG-04](gesamt.md#CFG-04) · [CFG-05](gesamt.md#CFG-05) · [REQ-SYS-0107](gesamt.md#REQ-SYS-0107)

Verwandt · [TEST-00362](nachweismatrix.md#TEST-00362)

<a id="TEST-00364"></a>

### TEST-00364 · test_profiles.py

direkt · [`ProfileTest.test_rejects_heat_source_as_pump`](../../../tests/test_profiles.py#L53)

Der Profilparser weist einen Wärmeerzeuger als Pumpenausgang ab.

Prüfbezug · [SYS-03](gesamt.md#SYS-03)

Verwandt · [TEST-00365](nachweismatrix.md#TEST-00365) · [TEST-00366](nachweismatrix.md#TEST-00366)

<a id="TEST-00365"></a>

### TEST-00365 · test_profiles.py

direkt · [`ProfileTest.test_rejects_motorized_window_as_valve`](../../../tests/test_profiles.py#L56)

Der Profilparser akzeptiert motorische Fenster nicht als Ventilausgang.

Prüfbezug · [SYS-03](gesamt.md#SYS-03)

Verwandt · [TEST-00364](nachweismatrix.md#TEST-00364)

<a id="TEST-00366"></a>

### TEST-00366 · test_profiles.py

direkt · [`ProfileTest.test_rejects_electric_heater_as_emitter`](../../../tests/test_profiles.py#L59)

Der Profilparser weist einen elektrischen Heizkörper als wassergeführten Kreis-Emitter ab.

Prüfbezug · [SYS-03](gesamt.md#SYS-03)

Verwandt · [TEST-00364](nachweismatrix.md#TEST-00364)

<a id="TEST-00367"></a>

### TEST-00367 · test_profiles.py

direkt · [`ProfileTest.test_rejects_duplicate_bindings_ids_and_zone_references`](../../../tests/test_profiles.py#L62)

Doppelte Aktorausgänge, Kreis-IDs und Raumverweise innerhalb derselben Zone werden beim Einlesen mit konkreter Ursache abgewiesen.

Prüfbezug · [REQ-SYS-0105](gesamt.md#REQ-SYS-0105)

Verwandt · [TEST-00368](nachweismatrix.md#TEST-00368) · [TEST-00370](nachweismatrix.md#TEST-00370) · [TEST-00371](nachweismatrix.md#TEST-00371)

<a id="TEST-00368"></a>

### TEST-00368 · test_profiles.py

direkt · [`ProfileTest.test_rejects_unknown_valve_group`](../../../tests/test_profiles.py#L87)

Ein Heizkreis mit Referenz auf eine nicht vorhandene Ventilgruppe wird nicht eingelesen.

Prüfbezug · [CFG-02](gesamt.md#CFG-02) · [REQ-SYS-0105](gesamt.md#REQ-SYS-0105)

Verwandt · [TEST-00367](nachweismatrix.md#TEST-00367)

<a id="TEST-00369"></a>

### TEST-00369 · test_profiles.py

direkt · [`ProfileTest.test_rejects_window_sensor_as_room_temperature_sensor`](../../../tests/test_profiles.py#L90)

Ein binärer Fensterkontakt erfüllt die Raumtemperatur-Referenz nicht und wird als falscher Signaltyp abgelehnt.

Prüfbezug · [REQ-SYS-0105](gesamt.md#REQ-SYS-0105)

<a id="TEST-00370"></a>

### TEST-00370 · test_profiles.py

direkt · [`ProfileTest.test_rejects_room_link_to_unknown_room`](../../../tests/test_profiles.py#L93)

Eine Raumkante zu einer nicht definierten Raum-ID wird beim Einlesen abgewiesen.

Prüfbezug · [MAT-01](gesamt.md#MAT-01) · [REQ-SYS-0105](gesamt.md#REQ-SYS-0105)

Verwandt · [TEST-00367](nachweismatrix.md#TEST-00367)

<a id="TEST-00371"></a>

### TEST-00371 · test_profiles.py

direkt · [`ProfileTest.test_rejects_circuit_bound_to_a_different_pump_from_its_valve_group`](../../../tests/test_profiles.py#L96)

Ein Kreis und seine gekoppelte Ventilgruppe dürfen nicht unterschiedlichen Pumpen zugeordnet sein.

Prüfbezug · [CFG-02](gesamt.md#CFG-02) · [REQ-SYS-0105](gesamt.md#REQ-SYS-0105)

Verwandt · [TEST-00367](nachweismatrix.md#TEST-00367)

<a id="TEST-00372"></a>

### TEST-00372 · test_profiles.py

direkt · [`ProfileTest.test_known_parameter_must_fit_provenance_and_bounds`](../../../tests/test_profiles.py#L105)

Eine Rohrlänge außerhalb der gespeicherten Unsicherheitsgrenzen oder ohne Status und Änderungsdatum wird abgewiesen.

Prüfbezug · [CFG-04](gesamt.md#CFG-04) · [DEF-05](gesamt.md#DEF-05)

<a id="TEST-00373"></a>

### TEST-00373 · test_profiles.py

direkt · [`ProfileTest.test_simulation_uses_the_open_rooms_profile`](../../../tests/test_profiles.py#L115)

Die virtuelle Anlage lädt Profilkennung, beide Anfangstemperaturen, Zonenobergrenze und Impulsdauer aus dem offenen Zweiraumprofil.

Prüfbezug · [REQ-SYS-0100](gesamt.md#REQ-SYS-0100)

<a id="TEST-00374"></a>

### TEST-00374 · test_profiles.py

thematisch · [`ProfileTest.test_useful_opening_uncertainty_accepts_bound_below_full_travel`](../../../tests/test_profiles.py#L125)

Die obere Unsicherheitsgrenze 0,999 für wirksame Ventilöffnung wird als gültig übernommen.

Prüfbezug · [DEF-05](gesamt.md#DEF-05)

Verwandt · [TEST-00375](nachweismatrix.md#TEST-00375) · [TEST-00376](nachweismatrix.md#TEST-00376)

<a id="TEST-00375"></a>

### TEST-00375 · test_profiles.py

direkt · [`ProfileTest.test_useful_opening_uncertainty_rejects_full_travel`](../../../tests/test_profiles.py#L137)

Eine Unsicherheitsobergrenze der wirksamen Öffnung von exakt vollem Ventilhub wird abgewiesen.

Prüfbezug · [DEF-05](gesamt.md#DEF-05)

Verwandt · [TEST-00374](nachweismatrix.md#TEST-00374)

<a id="TEST-00376"></a>

### TEST-00376 · test_profiles.py

direkt · [`ProfileTest.test_useful_opening_uncertainty_rejects_bound_above_full_travel`](../../../tests/test_profiles.py#L140)

Eine Unsicherheitsobergrenze oberhalb des vollständigen Ventilhubs wird abgewiesen.

Prüfbezug · [DEF-05](gesamt.md#DEF-05)

Verwandt · [TEST-00374](nachweismatrix.md#TEST-00374)

<a id="TEST-00377"></a>

### TEST-00377 · test_recorder_history.py

direkt · [`test_reads_scoped_events_and_only_completed_temperature_means`](../../../tests/test_recorder_history.py#L76)

Der Recorder liest nur angeforderte Entitäten, behält Rohwerte samt Einheit und Ausfallzustand und holt zugelassene abgeschlossene Stundenmittel nur für Temperaturbindungen.

Prüfbezug · [REQ-DAT-0102](gesamt.md#REQ-DAT-0102)

Verwandt · [TEST-00379](nachweismatrix.md#TEST-00379) · [TEST-00381](nachweismatrix.md#TEST-00381) · [TEST-00645](nachweismatrix.md#TEST-00645)

<a id="TEST-00378"></a>

### TEST-00378 · test_recorder_history.py

direkt · [`test_unsuitable_statistics_and_private_errors_are_ignored`](../../../tests/test_recorder_history.py#L182)

Ungeeignete Statistikdaten werden nicht als Temperaturquelle abgefragt. Private Inhalte aus Fehlerinformationen erscheinen nicht im Log.

Prüfbezug · [NFR-04](gesamt.md#NFR-04)

<a id="TEST-00379"></a>

### TEST-00379 · test_recorder_history.py

thematisch · [`test_cache_exact_cutoff_and_registry_change_during_query`](../../../tests/test_recorder_history.py#L202)

Ungeeignete Profile und Bindungen lösen keine Abfrage aus. Passende Daten werden kurz zwischengespeichert, Stichtagsabfragen lesen exakt und eine zwischenzeitliche Registrierungsänderung entwertet das Resultat.

Prüfbezug · [REQ-DAT-0001](gesamt.md#REQ-DAT-0001)

Verwandt · [TEST-00377](nachweismatrix.md#TEST-00377) · [TEST-00380](nachweismatrix.md#TEST-00380)

<a id="TEST-00380"></a>

### TEST-00380 · test_recorder_history.py

direkt · [`test_query_timeout_does_not_queue_another_query`](../../../tests/test_recorder_history.py#L251)

Nach Timeout bleibt die laufende Recorder-Abfrage kontrolliert bestehen. Erneute Anfragen warten ohne zweite Warteschlangenaufgabe mit leerem Resultat.

Prüfbezug · [NFR-02](gesamt.md#NFR-02)

Verwandt · [TEST-00379](nachweismatrix.md#TEST-00379)

<a id="TEST-00381"></a>

### TEST-00381 · test_recorder_history.py

direkt · [`test_queries_real_recorder_in_isolated_home_assistant`](../../../tests/test_recorder_history.py#L639)

Der echte Recorder liefert Rohverlauf und geprüfte Statistik für die registrierte Raumidentität. Unaufgezeichnete Sensoren, ausgetauschte Registrierungs-ID und Prognosebindung gelten nicht als Recorder-Livequelle.

Prüfbezug · [REQ-DAT-0001](gesamt.md#REQ-DAT-0001)

Verwandt · [TEST-00377](nachweismatrix.md#TEST-00377) · [TEST-00645](nachweismatrix.md#TEST-00645)

<a id="TEST-00382"></a>

### TEST-00382 · test_recorder_merge.py

direkt · [`test_recorder_recovers_unchanged_values_and_ignores_future_events`](../../../tests/test_recorder_merge.py#L67)

Recorder-Haltewerte stellen belegte unveränderte Signale wieder her. Zukunftsereignisse bleiben bei Ausgabe wirkungslos. Die spätere frische Zielstunde wird minutengenau abgerechnet.

Prüfbezug · [REQ-PLN-0001](gesamt.md#REQ-PLN-0001) · [REQ-PLN-0003](gesamt.md#REQ-PLN-0003)

Verwandt · [TEST-00384](nachweismatrix.md#TEST-00384) · [TEST-00391](nachweismatrix.md#TEST-00391)

<a id="TEST-00383"></a>

### TEST-00383 · test_recorder_merge.py

direkt · [`test_journal_overlay_does_not_duplicate_or_revive_conflicting_recorder_hold`](../../../tests/test_recorder_merge.py#L95)

Live-Journal und Recorder bilden disjunkte Zeitabschnitte mit überprüftem gewichtetem Mittel. Widerspruch lässt weder Mittel noch aktuellen Wert zu.

Prüfbezug · [DAT-02](gesamt.md#DAT-02) · [HIS-05](gesamt.md#HIS-05)

Verwandt · [TEST-00352](nachweismatrix.md#TEST-00352) · [TEST-00387](nachweismatrix.md#TEST-00387)

<a id="TEST-00384"></a>

### TEST-00384 · test_recorder_merge.py

direkt · [`test_an_explicit_contact_outage_requires_reduced_persistence`](../../../tests/test_recorder_merge.py#L115)

Ein expliziter Kontaktausfall wird als Lücke geführt. Je nach gesicherter Ausgangslage entfällt die Ausgabe oder beide Horizonte werden als reduzierte Persistenz mit 20 °C ausgegeben.

Prüfbezug · [DAT-02](gesamt.md#DAT-02)

Verwandt · [TEST-00382](nachweismatrix.md#TEST-00382) · [TEST-00393](nachweismatrix.md#TEST-00393)

<a id="TEST-00385"></a>

### TEST-00385 · test_recorder_merge.py

direkt · [`test_whole_temperature_means_are_estimates_and_never_fill_explicit_outages`](../../../tests/test_recorder_merge.py#L141)

Abgeschlossene Recorder-Stundenmittel können eine Schätzung bereitstellen und bleiben als solche markiert. Ein ausdrücklich aufgezeichneter Ausfall sperrt diese Ersetzung.

Prüfbezug · [DAT-02](gesamt.md#DAT-02) · [REQ-PLN-0001](gesamt.md#REQ-PLN-0001)

Verwandt · [TEST-00354](nachweismatrix.md#TEST-00354) · [TEST-00388](nachweismatrix.md#TEST-00388)

<a id="TEST-00386"></a>

### TEST-00386 · test_recorder_merge.py

thematisch · [`test_recorder_never_substitutes_unbound_signal_or_changes_schema_one`](../../../tests/test_recorder_merge.py#L169)

Die Recorder-Zusammenführung ersetzt keine ungebundene Messquelle und erzeugt bei fehlenden Live-Daten keine neue Prognose im Altschema.

Prüfbezug · [REQ-DAT-0003](gesamt.md#REQ-DAT-0003)

Verwandt · [TEST-00399](nachweismatrix.md#TEST-00399)

<a id="TEST-00387"></a>

### TEST-00387 · test_recorder_merge.py

direkt · [`test_recorder_recovery_never_revives_the_pre_outage_journal_hold`](../../../tests/test_recorder_merge.py#L181)

Ein nach Recorder-Ausfall belegter neuer Temperaturwert belebt den alten Journal-Haltewert nicht wieder. Die Zwischenlücke bleibt offen.

Prüfbezug · [DAT-02](gesamt.md#DAT-02) · [HIS-06](gesamt.md#HIS-06)

Verwandt · [TEST-00383](nachweismatrix.md#TEST-00383)

<a id="TEST-00388"></a>

### TEST-00388 · test_recorder_merge.py

thematisch · [`test_a_mean_for_unused_fallback_does_not_change_forecast_quality`](../../../tests/test_recorder_merge.py#L196)

Ein Recorder-Stundenmittel für eine nie verwendete Ersatzquelle taucht nicht als Qualitätsmerkmal der ausgegebenen Prognose auf.

Prüfbezug · [REQ-PLN-0003](gesamt.md#REQ-PLN-0003)

Verwandt · [TEST-00385](nachweismatrix.md#TEST-00385)

<a id="TEST-00389"></a>

### TEST-00389 · test_recorder_merge.py

direkt · [`test_recorder_cannot_extend_co2_sample_into_a_ventilation_trend`](../../../tests/test_recorder_merge.py#L204)

Eine einzeln gemessene CO₂-Konzentration von 1400 ppm bleibt aktuell sichtbar, erzeugt ohne weitere Rohpunkte keinen Lüftungstrend.

Prüfbezug · [REQ-PLN-0002](gesamt.md#REQ-PLN-0002)

Verwandt · [TEST-00353](nachweismatrix.md#TEST-00353) · [TEST-00415](nachweismatrix.md#TEST-00415)

<a id="TEST-00390"></a>

### TEST-00390 · test_recorder_merge.py

direkt · [`test_recorder_restores_contact_during_a_journal_capture_gap`](../../../tests/test_recorder_merge.py#L215)

Recorder belegt während einer Journalpause den Kontaktzustand und seine Änderung auch über Journalwiederanlauf. Ein echter Ausfall innerhalb der Pause bleibt unbekannt.

Prüfbezug · [DAT-02](gesamt.md#DAT-02)

Verwandt · [TEST-00391](nachweismatrix.md#TEST-00391)

<a id="TEST-00391"></a>

### TEST-00391 · test_recorder_merge.py

thematisch · [`test_recorder_contact_cannot_supply_the_live_opening_baseline`](../../../tests/test_recorder_merge.py#L235)

Recorder-Kontakt allein gilt nicht als Live-Ausgangswert für die Öffnungswertung. Die spätere zulässig belegte 3-h-Öffnung wird dennoch positiv abgerechnet.

Prüfbezug · [REQ-PLN-0001](gesamt.md#REQ-PLN-0001)

Verwandt · [TEST-00382](nachweismatrix.md#TEST-00382) · [TEST-00390](nachweismatrix.md#TEST-00390) · [TEST-00393](nachweismatrix.md#TEST-00393)

<a id="TEST-00392"></a>

### TEST-00392 · test_recorder_merge.py

direkt · [`test_recorder_power_cannot_contribute_after_its_maximum_age`](../../../tests/test_recorder_merge.py#L252)

Die Leistung von 2000 W gilt nur im nachgewiesenen frischen Intervall und liefert nach der zulässigen Höchstzeit kein Stundenmittel.

Prüfbezug · [DAT-03](gesamt.md#DAT-03) · [ENE-03](gesamt.md#ENE-03)

Verwandt · [TEST-00409](nachweismatrix.md#TEST-00409)

<a id="TEST-00393"></a>

### TEST-00393 · test_recorder_merge.py

direkt · [`test_missing_contact_prevents_negative_outcome_but_allows_proven_opening`](../../../tests/test_recorder_merge.py#L263)

Bei Kontaktlücke bleiben beide Prognosen reduziert. Der Istvergleich kann eine positiv belegte Öffnung melden, ohne aus der Lücke ein negatives Ergebnis zu erfinden.

Prüfbezug · [DAT-02](gesamt.md#DAT-02)

Verwandt · [TEST-00384](nachweismatrix.md#TEST-00384) · [TEST-00391](nachweismatrix.md#TEST-00391)

<a id="TEST-00394"></a>

### TEST-00394 · test_room_forecast.py

direkt · [`test_forecast_saves_once_and_pairs_exact_target_hour_after_restart`](../../../tests/test_room_forecast.py#L64)

Die 1- und 3-h-Ziele werden zur einmaligen Ausgabe mit 22,4 und 21,5 °C gespeichert. Nach Neustart wird der genaue Zielstundenschnitt einmal abgerechnet, fehlende spätere Istwerte bleiben leer.

Prüfbezug · [REQ-PLN-0001](gesamt.md#REQ-PLN-0001) · [REQ-PLN-0003](gesamt.md#REQ-PLN-0003)

Verwandt · [TEST-00395](nachweismatrix.md#TEST-00395) · [TEST-00398](nachweismatrix.md#TEST-00398) · [TEST-00400](nachweismatrix.md#TEST-00400) · [TEST-00401](nachweismatrix.md#TEST-00401)

<a id="TEST-00395"></a>

### TEST-00395 · test_room_forecast.py

direkt · [`test_downtime_or_unknown_missing_hour_never_creates_backdated_forecast`](../../../tests/test_room_forecast.py#L92)

Eine verpasste Ausgabe oder eine nicht abgedeckte Stunde erzeugt bei späterem Abruf keine rückwirkend datierte Prognose.

Prüfbezug · [REQ-PLN-0003](gesamt.md#REQ-PLN-0003)

Verwandt · [TEST-00394](nachweismatrix.md#TEST-00394) · [TEST-00398](nachweismatrix.md#TEST-00398)

<a id="TEST-00396"></a>

### TEST-00396 · test_room_forecast.py

thematisch · [`test_joint_heat_does_not_multiply_separate_hour_means`](../../../tests/test_room_forecast.py#L101)

Getrennte Stundenmittel von Pumpenleistung und Ventilfreigabe ergeben keinen gemeinsamen Wärmeeintrag. Der berechnete Prognosewert berücksichtigt nur die kurze tatsächlich überlappende Zeit.

Prüfbezug · [REQ-PLN-0001](gesamt.md#REQ-PLN-0001)

Verwandt · [TEST-00407](nachweismatrix.md#TEST-00407)

<a id="TEST-00397"></a>

### TEST-00397 · test_room_forecast.py

direkt · [`test_profile_rejects_nonfinite_coefficients_and_wrong_roles`](../../../tests/test_room_forecast.py#L113)

Das Prognoseprofil weist nicht endliche Modellkoeffizienten und Bindungen mit inkompatiblen Signalrollen ab.

Prüfbezug · [DEF-05](gesamt.md#DEF-05)

Verwandt · [TEST-00399](nachweismatrix.md#TEST-00399)

<a id="TEST-00398"></a>

### TEST-00398 · test_room_forecast.py

direkt · [`test_expired_during_calculation_cannot_be_published`](../../../tests/test_room_forecast.py#L126)

Ist das Ausgabefenster während der Berechnung abgelaufen, wird keine Prognosezeile gespeichert.

Prüfbezug · [REQ-PLN-0003](gesamt.md#REQ-PLN-0003)

Verwandt · [TEST-00394](nachweismatrix.md#TEST-00394) · [TEST-00395](nachweismatrix.md#TEST-00395)

<a id="TEST-00399"></a>

### TEST-00399 · test_room_forecast.py

direkt · [`test_profile_pins_signal_across_entity_rename_and_rejects_rebinding`](../../../tests/test_room_forecast.py#L133)

Die Prognose behält nach Entitätsumbenennung die eingefrorene Signal-ID und denselben Temperaturwert. Eine mehrdeutige Neubindung wird abgelehnt.

Prüfbezug · [REQ-SYS-0104](gesamt.md#REQ-SYS-0104) · [REQ-PLN-0003](gesamt.md#REQ-PLN-0003)

Verwandt · [TEST-00386](nachweismatrix.md#TEST-00386) · [TEST-00397](nachweismatrix.md#TEST-00397)

<a id="TEST-00400"></a>

### TEST-00400 · test_room_forecast.py

direkt · [`test_late_recovery_preserves_a_known_hour_mean`](../../../tests/test_room_forecast.py#L154)

Ein bereits belegtes Zielstundenmittel von 23 °C bleibt bei verspäteter Wiederkehr erhalten. Die andere Zielstunde wird als abgerechnet ohne Istwert ausgewiesen.

Prüfbezug · [REQ-PLN-0001](gesamt.md#REQ-PLN-0001) · [REQ-PLN-0003](gesamt.md#REQ-PLN-0003)

Verwandt · [TEST-00394](nachweismatrix.md#TEST-00394)

<a id="TEST-00401"></a>

### TEST-00401 · test_room_thermal.py

direkt · [`test_frozen_horizons_and_pinned_outcomes`](../../../tests/test_room_thermal.py#L87)

Beide Horizonte erhalten dieselbe eingefrorene Revision und Messidentität. Nach Zielstunde ergänzen sich nur Istwerte und Status. CO₂-Schwelle und Lüftungsverlust ergeben 302,4 Wh bedingt und 151,2 Wh erwartet.

Prüfbezug · [REQ-PLN-0001](gesamt.md#REQ-PLN-0001) · [REQ-PLN-0002](gesamt.md#REQ-PLN-0002) · [REQ-PLN-0003](gesamt.md#REQ-PLN-0003) · [REQ-PLN-0004](gesamt.md#REQ-PLN-0004)

Verwandt · [TEST-00394](nachweismatrix.md#TEST-00394) · [TEST-00402](nachweismatrix.md#TEST-00402) · [TEST-00410](nachweismatrix.md#TEST-00410) · [TEST-00513](nachweismatrix.md#TEST-00513)

<a id="TEST-00402"></a>

### TEST-00402 · test_room_thermal.py

direkt · [`test_migration_of_legacy_ledger`](../../../tests/test_room_thermal.py#L119)

Die Migration des älteren Prognoseledgers erhält sämtliche Zeilen und erfindet kein Öffnungsergebnis für alte Ausgaben.

Prüfbezug · [NFR-05](gesamt.md#NFR-05)

Verwandt · [TEST-00401](nachweismatrix.md#TEST-00401) · [TEST-00513](nachweismatrix.md#TEST-00513)

<a id="TEST-00403"></a>

### TEST-00403 · test_room_thermal.py

direkt · [`test_co2_samples_after_gap_and_contact`](../../../tests/test_room_thermal.py#L134)

Nach einer Lücke reicht der aktuelle CO₂-Wert von 1400 ppm nicht für die 3-h-Schätzung. Nach bestätigter Lüftung gilt der frühere CO₂-Wert nicht mehr als aktueller Erholungswert.

Prüfbezug · [REQ-PLN-0002](gesamt.md#REQ-PLN-0002)

Verwandt · [TEST-00413](nachweismatrix.md#TEST-00413) · [TEST-00415](nachweismatrix.md#TEST-00415)

<a id="TEST-00404"></a>

### TEST-00404 · test_room_thermal.py

direkt · [`test_optional_source_failure_keeps_forecast_and_pin`](../../../tests/test_room_thermal.py#L147)

Fehlende optionale Quellen bewahren beide Temperaturprognosen mit dokumentierten Ersatz- und Qualitätsgründen. Ohne CO₂ fehlt der erwartete Lüftungsverlust und eine fehlende Pflichtbindung wird abgelehnt.

Prüfbezug · [RUN-05](gesamt.md#RUN-05) · [DEF-04](gesamt.md#DEF-04)

<a id="TEST-00405"></a>

### TEST-00405 · test_room_thermal.py

thematisch · [`test_quiet_is_parallel_only`](../../../tests/test_room_thermal.py#L169)

Der Ruhevergleich bleibt bei laufender Heizung ohne zulässigen eigenen Ruhefall leer.

Prüfbezug · [REQ-PLN-0001](gesamt.md#REQ-PLN-0001)

Verwandt · [TEST-00406](nachweismatrix.md#TEST-00406)

<a id="TEST-00406"></a>

### TEST-00406 · test_room_thermal.py

thematisch · [`test_passive_quiet_companion`](../../../tests/test_room_thermal.py#L178)

Im Leerlauf erscheint der passive Vergleich von 20 °C parallel zur abweichenden aktiven Modellprognose.

Prüfbezug · [REQ-PLN-0001](gesamt.md#REQ-PLN-0001)

Verwandt · [TEST-00405](nachweismatrix.md#TEST-00405)

<a id="TEST-00407"></a>

### TEST-00407 · test_room_thermal.py

direkt · [`test_fractional_pump_shared_valves_and_settling`](../../../tests/test_room_thermal.py#L190)

Teilpumpenlauf und gemeinsame Ventilanteile ergeben den erwarteten thermischen Eintrag aus Durchfluss und Spreizung. Die Nachwärmefolge enthält zwölf Schritte und gewichtet den geprüften Stützpunkt mit 0,5.

Prüfbezug · [PMP-04](gesamt.md#PMP-04)

Verwandt · [TEST-00396](nachweismatrix.md#TEST-00396)

<a id="TEST-00408"></a>

### TEST-00408 · test_room_thermal.py

direkt · [`test_percent_window_contact_and_bounds`](../../../tests/test_room_thermal.py#L201)

Ein geeigneter prozentualer Fensterwert wird als offen erkannt. Ungeeignete Angaben bleiben unbekannt und ein fehlerhaftes Profil wird abgelehnt.

Prüfbezug · [DAT-02](gesamt.md#DAT-02)

<a id="TEST-00409"></a>

### TEST-00409 · test_room_thermal.py

direkt · [`test_optional_power_preserves_unit_conflicts_and_converts_uniform_kw`](../../../tests/test_room_thermal.py#L216)

Durchgehend in kW gemessene Leistung ergibt umgerechnet 300 W. Einheitenwechsel und unvollständiges Messintervall liefern keinen Mittelwert.

Prüfbezug · [REQ-DAT-0102](gesamt.md#REQ-DAT-0102)

Verwandt · [TEST-00392](nachweismatrix.md#TEST-00392)

<a id="TEST-00410"></a>

### TEST-00410 · test_room_ventilation.py

direkt · [`test_current_threshold_uses_heat_capacity_and_probability_independently`](../../../tests/test_room_ventilation.py#L37)

Erreichte CO₂-Schwelle ist sofort fällig. Bedingter Wärmeverlust folgt Luftwärmekapazität, Volumen und Temperaturdifferenz. Erwartungswert und Grenzen berücksichtigen die Öffnungswahrscheinlichkeit separat.

Prüfbezug · [REQ-PLN-0002](gesamt.md#REQ-PLN-0002) · [REQ-PLN-0004](gesamt.md#REQ-PLN-0004) · [ANT-04](gesamt.md#ANT-04)

Verwandt · [TEST-00401](nachweismatrix.md#TEST-00401) · [TEST-00411](nachweismatrix.md#TEST-00411) · [TEST-00416](nachweismatrix.md#TEST-00416)

<a id="TEST-00411"></a>

### TEST-00411 · test_room_ventilation.py

direkt · [`test_supported_horizons_and_distinct_pooled_opening_source`](../../../tests/test_room_ventilation.py#L52)

Der 1-h-Horizont bleibt unter der Schwelle, der 3-h-Horizont erwartet sie nach zwei Stunden. Zonenschätzung und gepoolte Öffnungswahrscheinlichkeit werden getrennt bezeichnet.

Prüfbezug · [REQ-PLN-0002](gesamt.md#REQ-PLN-0002)

Verwandt · [TEST-00410](nachweismatrix.md#TEST-00410) · [TEST-00412](nachweismatrix.md#TEST-00412) · [TEST-00414](nachweismatrix.md#TEST-00414)

<a id="TEST-00412"></a>

### TEST-00412 · test_room_ventilation.py

direkt · [`test_reversal_and_single_spike_do_not_project_crossing`](../../../tests/test_room_ventilation.py#L62)

Eine Trendwende und ein einzelner CO₂-Ausreißer ergeben keinen erwarteten Schwellenübertritt. Zwei zu weit auseinanderliegende Messpunkte lassen den Status unbestimmt.

Prüfbezug · [REQ-PLN-0002](gesamt.md#REQ-PLN-0002)

Verwandt · [TEST-00411](nachweismatrix.md#TEST-00411) · [TEST-00415](nachweismatrix.md#TEST-00415)

<a id="TEST-00413"></a>

### TEST-00413 · test_room_ventilation.py

direkt · [`test_point_in_time_staleness_and_window_state`](../../../tests/test_room_ventilation.py#L68)

Spätere und veraltete CO₂-Messungen werden ausgeschlossen. Eine frische Schwellenüberschreitung gilt nur bei nachweislich geschlossenem Fenster als fällig.

Prüfbezug · [REQ-PLN-0002](gesamt.md#REQ-PLN-0002)

Verwandt · [TEST-00403](nachweismatrix.md#TEST-00403) · [TEST-00414](nachweismatrix.md#TEST-00414)

<a id="TEST-00414"></a>

### TEST-00414 · test_room_ventilation.py

direkt · [`test_latest_measurement_time_drives_threshold_without_backdating`](../../../tests/test_room_ventilation.py#L78)

Die Schwellenprojektion rechnet ab der jüngsten Messzeit. Ein rechnerisch bereits vergangener erwarteter Übertritt wird auf den Ausgabezeitpunkt begrenzt.

Prüfbezug · [REQ-PLN-0002](gesamt.md#REQ-PLN-0002)

Verwandt · [TEST-00411](nachweismatrix.md#TEST-00411) · [TEST-00413](nachweismatrix.md#TEST-00413)

<a id="TEST-00415"></a>

### TEST-00415 · test_room_ventilation.py

direkt · [`test_growth_does_not_span_a_long_gap_in_raw_reports`](../../../tests/test_room_ventilation.py#L88)

Eine lange Unterbrechung der Rohmeldungen sperrt die Trendschätzung. Eine ausreichend dichte steigende Folge kann den Übertritt prognostizieren.

Prüfbezug · [REQ-PLN-0002](gesamt.md#REQ-PLN-0002)

Verwandt · [TEST-00389](nachweismatrix.md#TEST-00389) · [TEST-00403](nachweismatrix.md#TEST-00403) · [TEST-00412](nachweismatrix.md#TEST-00412)

<a id="TEST-00416"></a>

### TEST-00416 · test_room_ventilation.py

direkt · [`test_missing_or_warm_weather_keeps_need_available`](../../../tests/test_room_ventilation.py#L93)

Fehlendes Wetter oder Volumen sperrt nur die Verlustzahl, während der CO₂-Bedarf erkennbar bleibt. Warme Außenluft ergibt null erwarteten Lüftungswärmeverlust.

Prüfbezug · [REQ-PLN-0002](gesamt.md#REQ-PLN-0002) · [REQ-PLN-0004](gesamt.md#REQ-PLN-0004)

Verwandt · [TEST-00410](nachweismatrix.md#TEST-00410)

<a id="TEST-00417"></a>

### TEST-00417 · test_room_ventilation.py

direkt · [`test_bad_fitted_parameters_are_rejected`](../../../tests/test_room_ventilation.py#L102)

Ungültige oder nicht endliche Lüftungsparameter werden bei der Profilvalidierung abgewiesen.

Prüfbezug · [DEF-05](gesamt.md#DEF-05)

Verwandt · [TEST-00418](nachweismatrix.md#TEST-00418)

<a id="TEST-00418"></a>

### TEST-00418 · test_room_ventilation.py

direkt · [`test_empty_fitted_parameters_are_idempotent`](../../../tests/test_room_ventilation.py#L114)

Das leere Lüftungsprofil ist stabil validierbar und kann fälliges Lüften melden, ohne Herkunft, Wahrscheinlichkeit oder Wärmemenge zu erfinden.

Prüfbezug · [REQ-PLN-0002](gesamt.md#REQ-PLN-0002) · [REQ-PLN-0004](gesamt.md#REQ-PLN-0004)

Verwandt · [TEST-00417](nachweismatrix.md#TEST-00417)

<a id="TEST-00419"></a>

### TEST-00419 · test_simulation.py

direkt · [`SimulationTest.test_synthetic_comfort_deadline_and_actuator_order`](../../../tests/test_simulation.py#L29)

Start bei 19,5 °C mit laufender Pumpe und noch geschlossenem Ventil. Nach 900 s endet der Impuls bei offenem Ventil. 180 s später ist es geschlossen und die Temperatur gestiegen. Um 09 Uhr liegt die Temperatur zwischen 19,8 und 20,3 °C.

Prüfbezug · [COM-02](gesamt.md#COM-02) · [PWM-01](gesamt.md#PWM-01) · [PMP-04](gesamt.md#PMP-04) · [REQ-ACT-0102](gesamt.md#REQ-ACT-0102) · [PWM-03](gesamt.md#PWM-03)

Verwandt · [TEST-00426](nachweismatrix.md#TEST-00426)

<a id="TEST-00420"></a>

### TEST-00420 · test_simulation.py

direkt · [`SimulationTest.test_window_close_one_second_before_threshold`](../../../tests/test_simulation.py#L95)

Schließen nach 1199 Sekunden bleibt auch während neu geladener Entprellung Kurzlüftung. Nach Bestätigung beginnt Erholung bei regulär 20 °C.

Prüfbezug · [VNT-01](gesamt.md#VNT-01) · [REQ-COM-0106](gesamt.md#REQ-COM-0106) · [REQ-COM-0107](gesamt.md#REQ-COM-0107) · [REQ-COM-0108](gesamt.md#REQ-COM-0108)

Verwandt · [TEST-00421](nachweismatrix.md#TEST-00421) · [TEST-00422](nachweismatrix.md#TEST-00422)

<a id="TEST-00421"></a>

### TEST-00421 · test_simulation.py

direkt · [`SimulationTest.test_window_close_at_exact_threshold`](../../../tests/test_simulation.py#L98)

Schließen exakt nach 1200 Sekunden löst keine Langlüftung aus und geht erst nach bestätigter entprellter Schließung in Erholung über.

Prüfbezug · [VNT-01](gesamt.md#VNT-01) · [REQ-COM-0106](gesamt.md#REQ-COM-0106) · [REQ-COM-0107](gesamt.md#REQ-COM-0107)

Verwandt · [TEST-00132](nachweismatrix.md#TEST-00132) · [TEST-00420](nachweismatrix.md#TEST-00420) · [TEST-00422](nachweismatrix.md#TEST-00422)

<a id="TEST-00422"></a>

### TEST-00422 · test_simulation.py

direkt · [`SimulationTest.test_window_close_one_second_after_threshold`](../../../tests/test_simulation.py#L101)

Schließen nach 1201 Sekunden bewahrt zunächst Langlüftung mit Band 17,5–18,3 °C. Entprellung hält die Absenkung bis zur Erholung fest, der Nachbar bleibt unverändert.

Prüfbezug · [VNT-01](gesamt.md#VNT-01) · [VNT-04](gesamt.md#VNT-04) · [REQ-COM-0106](gesamt.md#REQ-COM-0106) · [REQ-COM-0107](gesamt.md#REQ-COM-0107)

Verwandt · [TEST-00420](nachweismatrix.md#TEST-00420) · [TEST-00421](nachweismatrix.md#TEST-00421)

<a id="TEST-00423"></a>

### TEST-00423 · test_simulation.py

direkt · [`SimulationTest.test_debounce_reopen_retains_the_original_confirmed_edge`](../../../tests/test_simulation.py#L104)

Eine zu kurze Erstöffnung bleibt unbestätigt. Wiederöffnung während Schließentprellung einer bestätigten Episode behält deren Startflanke und erreicht anschließend Langlüftung.

Prüfbezug · [REQ-COM-0106](gesamt.md#REQ-COM-0106)

Verwandt · [TEST-00134](nachweismatrix.md#TEST-00134)

<a id="TEST-00424"></a>

### TEST-00424 · test_simulation.py

direkt · [`SimulationTest.test_coupled_air_cools_without_heating_boost_and_independent_need_operates`](../../../tests/test_simulation.py#L124)

Ein gekoppelter Nachbar kühlt bei geöffnetem Fenster ohne Zusatzwärme ab, kann aber unabhängig heizen. Nur der Raum mit langer eigener Episode erhält die lokale Absenkung.

Prüfbezug · [VNT-04](gesamt.md#VNT-04) · [REQ-COM-0103](gesamt.md#REQ-COM-0103) · [REQ-COM-0104](gesamt.md#REQ-COM-0104)

Verwandt · [TEST-00138](nachweismatrix.md#TEST-00138) · [TEST-00425](nachweismatrix.md#TEST-00425)

<a id="TEST-00425"></a>

### TEST-00425 · test_simulation.py

direkt · [`SimulationTest.test_short_ventilation_does_not_extend_neighbor_past_its_reference_upper_limit`](../../../tests/test_simulation.py#L146)

Ein Referenzvergleich mit geschlossenem Fenster verhindert verlängertes Nachbarheizen durch Lüftungsabkühlung. Die Pumpe endet am vorgesehenen oberen Zielgrenzschutz.

Prüfbezug · [COM-03](gesamt.md#COM-03) · [REQ-COM-0103](gesamt.md#REQ-COM-0103) · [REQ-COM-0104](gesamt.md#REQ-COM-0104)

Verwandt · [TEST-00424](nachweismatrix.md#TEST-00424)

<a id="TEST-00426"></a>

### TEST-00426 · test_simulation.py

direkt · [`SimulationTest.test_explicit_replay_restores_active_pulse_position_without_duplication`](../../../tests/test_simulation.py#L164)

Explizites Replay stellt die Impulsposition bei 500 s exakt wieder her und ergibt dieselben Zustandsdaten und dieselbe nächste Impulskennung wie der ununterbrochene Lauf.

Prüfbezug · [NFR-08](gesamt.md#NFR-08)

Verwandt · [TEST-00045](nachweismatrix.md#TEST-00045) · [TEST-00419](nachweismatrix.md#TEST-00419) · [TEST-00427](nachweismatrix.md#TEST-00427)

<a id="TEST-00427"></a>

### TEST-00427 · test_simulation.py

direkt · [`SimulationTest.test_restart_stops_an_active_pulse_without_repeating_the_spent_period`](../../../tests/test_simulation.py#L178)

Produktionstypischer Neustart beendet den aktiven Impuls, bewahrt Fensterzeit und Thermik und startet erst im nächsten zulässigen Slot einen neuen Impuls.

Prüfbezug · [RUN-01](gesamt.md#RUN-01) · [REQ-COM-0107](gesamt.md#REQ-COM-0107)

Verwandt · [TEST-00014](nachweismatrix.md#TEST-00014) · [TEST-00015](nachweismatrix.md#TEST-00015) · [TEST-00101](nachweismatrix.md#TEST-00101) · [TEST-00426](nachweismatrix.md#TEST-00426) · [TEST-00474](nachweismatrix.md#TEST-00474)

<a id="TEST-00428"></a>

### TEST-00428 · test_simulation.py

direkt · [`SimulationTest.test_shared_flow_and_results_are_independent_of_tick_size`](../../../tests/test_simulation.py#L201)

Große und kleine virtuelle Zeitschritte ergeben denselben Export. Die zwei gleich kapazitierten Kreise teilen den begrenzten Durchfluss mit je 0,5.

Prüfbezug · [NFR-08](gesamt.md#NFR-08)

<a id="TEST-00429"></a>

### TEST-00429 · test_simulation.py

direkt · [`SimulationTest.test_program_can_be_selected_per_room`](../../../tests/test_simulation.py#L215)

Ein abgesenktes Programm kann nur dem Nachbarraum zugeordnet werden und ändert dessen Ventilbedarf, während der Hauptraum bei 20 °C bleibt.

Prüfbezug · [SCH-01](gesamt.md#SCH-01) · [SCH-06](gesamt.md#SCH-06)

<a id="TEST-00430"></a>

### TEST-00430 · test_simulation.py

direkt · [`SimulationTest.test_target_boundary_and_weekend_in_local_civil_time`](../../../tests/test_simulation.py#L225)

Der Wochenwechsel gilt zur lokalen bürgerlichen Zeit. Das Sonntagsprogramm hebt das Ziel rechtsseitig von 18,5 auf 20 °C und zeigt die Frist mit Sommerzeitversatz.

Prüfbezug · [TIM-01](gesamt.md#TIM-01) · [TIM-02](gesamt.md#TIM-02) · [SCH-04](gesamt.md#SCH-04) · [REQ-COM-0100](gesamt.md#REQ-COM-0100)

Verwandt · [TEST-00049](nachweismatrix.md#TEST-00049)

<a id="TEST-00431"></a>

### TEST-00431 · test_simulation.py

thematisch · [`SimulationTest.test_rejects_malformed_persisted_actuators`](../../../tests/test_simulation.py#L236)

Ein gespeicherter Impuls mit widersprüchlicher Laufzeit wird als fehlerhaft abgewiesen.

Prüfbezug · [NFR-05](gesamt.md#NFR-05)

Verwandt · [TEST-00432](nachweismatrix.md#TEST-00432) · [TEST-00433](nachweismatrix.md#TEST-00433) · [TEST-00434](nachweismatrix.md#TEST-00434) · [TEST-00435](nachweismatrix.md#TEST-00435)

<a id="TEST-00432"></a>

### TEST-00432 · test_simulation.py

thematisch · [`SimulationTest.test_rejects_null_persisted_state`](../../../tests/test_simulation.py#L242)

Ein nullwertiger Simulationsexport wird beim Wiederherstellen abgelehnt.

Prüfbezug · [NFR-05](gesamt.md#NFR-05)

Verwandt · [TEST-00431](nachweismatrix.md#TEST-00431)

<a id="TEST-00433"></a>

### TEST-00433 · test_simulation.py

thematisch · [`SimulationTest.test_rejects_empty_persisted_state`](../../../tests/test_simulation.py#L246)

Ein leeres Speicherobjekt wird nicht als gültiger Simulationszustand geladen.

Prüfbezug · [NFR-05](gesamt.md#NFR-05)

Verwandt · [TEST-00431](nachweismatrix.md#TEST-00431)

<a id="TEST-00434"></a>

### TEST-00434 · test_simulation.py

thematisch · [`SimulationTest.test_rejects_boolean_persisted_state_version`](../../../tests/test_simulation.py#L250)

Ein boolescher Wert wird nicht als gültige numerische Speicherversion akzeptiert.

Prüfbezug · [NFR-05](gesamt.md#NFR-05)

Verwandt · [TEST-00431](nachweismatrix.md#TEST-00431)

<a id="TEST-00435"></a>

### TEST-00435 · test_simulation.py

thematisch · [`SimulationTest.test_rejects_future_persisted_state_version`](../../../tests/test_simulation.py#L254)

Eine höhere unbekannte Speicherversion wird beim Wiederherstellen abgewiesen.

Prüfbezug · [NFR-05](gesamt.md#NFR-05)

Verwandt · [TEST-00431](nachweismatrix.md#TEST-00431)

<a id="TEST-00448"></a>

### TEST-00448 · test_p0_hydraulics.py

direkt · [`test_act03_leased_37_percent_produces_only_binary_adapter_edges`](../../../tests/test_p0_hydraulics.py#L75)

Ein übergebener Soll-DutyCycle von 37 % erzeugt bei der Standardperiode 1800 s und bei 1500 s exakt zwei binäre Pumpenflanken mit 666 s beziehungsweise 555 s Laufzeit.

Prüfbezug · [ACT-03](gesamt.md#ACT-03)

Verwandt · [TEST-00096](nachweismatrix.md#TEST-00096)

<a id="TEST-00449"></a>

### TEST-00449 · test_p0_hydraulics.py

direkt · [`test_act03_period_update_waits_for_confirmed_stop_and_old_minimum_pause`](../../../tests/test_p0_hydraulics.py#L100)

Die interne Periodenänderung von 120 s auf 90 s wartet bis zum elektrisch bestätigten Stopp an der Periodengrenze und hält die alten Mindestzeiten vor Wiederanlauf ein.

Prüfbezug · [ACT-03](gesamt.md#ACT-03)

Verwandt · [TEST-00105](nachweismatrix.md#TEST-00105) · [TEST-00450](nachweismatrix.md#TEST-00450)

<a id="TEST-00450"></a>

### TEST-00450 · test_p0_hydraulics.py

direkt · [`test_act03_rejects_periods_incompatible_with_minimum_times`](../../../tests/test_p0_hydraulics.py#L127)

Ungültige Sekundenwerte und zu kurze Perioden werden abgewiesen. Eine Periode genau in Höhe der Summe der Mindestzeiten ist zulässig.

Prüfbezug · [ACT-03](gesamt.md#ACT-03)

Verwandt · [TEST-00449](nachweismatrix.md#TEST-00449)

<a id="TEST-00451"></a>

### TEST-00451 · test_p0_hydraulics.py

direkt · [`test_act07_virtual_installation_round_trips_supported_editable_profile_fields`](../../../tests/test_p0_hydraulics.py#L134)

Ventiltotzeiten, Zeitkonstanten, Polarität, Mindesthaltezeit und Unsicherheit sowie Pumpenlatenz und Mindestzeiten sind im virtuellen Anlagenprofil konfigurierbar und nach Wiederherstellung lesbar.

Prüfbezug · [ACT-07](gesamt.md#ACT-07)

Verwandt · [TEST-00452](nachweismatrix.md#TEST-00452) · [TEST-00489](nachweismatrix.md#TEST-00489)

<a id="TEST-00452"></a>

### TEST-00452 · test_p0_hydraulics.py

direkt · [`test_act07_missing_model_times_are_marked_and_used_without_blocking_start`](../../../tests/test_p0_hydraulics.py#L159)

Vier fehlende Ventilmodellzeiten bleiben als Ersatzwerte gekennzeichnet. Die virtuelle Pumpe ist startfähig und die Ventilöffnung folgt den modellierten Ersatzzahlen.

Prüfbezug · [ACT-07](gesamt.md#ACT-07)

Verwandt · [TEST-00451](nachweismatrix.md#TEST-00451)

<a id="TEST-00453"></a>

### TEST-00453 · test_p0_hydraulics.py

direkt · [`test_act07_nonreplaceable_pump_limits_block_virtual_commands`](../../../tests/test_p0_hydraulics.py#L175)

Ein fehlendes Watchdog-Limit oder eine die qualifizierte Grenze überschreitende Pumpenlatenz verhindert virtuelle Aktorbefehle mit jeweiliger Diagnose.

Prüfbezug · [ACT-07](gesamt.md#ACT-07)

Verwandt · [TEST-00489](nachweismatrix.md#TEST-00489)

<a id="TEST-00454"></a>

### TEST-00454 · test_p0_hydraulics.py

direkt · [`test_act07_unqualified_valve_blocks_pulse_even_when_zero_flow_is_allowed`](../../../tests/test_p0_hydraulics.py#L189)

Fehlende Qualifikation des Ventilbefehls blockiert den Pumpenstart auch bei erlaubtem Nullförderbetrieb.

Prüfbezug · [ACT-07](gesamt.md#ACT-07)

<a id="TEST-00455"></a>

### TEST-00455 · test_p0_hydraulics.py

direkt · [`test_pwm03_zero_command_preserves_close_delay_and_exponential_decay`](../../../tests/test_p0_hydraulics.py#L201)

Bei beiden Durchflussprofilen bleibt nach logischem Schließbefehl zunächst die Öffnung erhalten und fällt erst nach der Totzeit exponentiell ab.

Prüfbezug · [PWM-03](gesamt.md#PWM-03)

Verwandt · [TEST-00456](nachweismatrix.md#TEST-00456)

<a id="TEST-00456"></a>

### TEST-00456 · test_p0_hydraulics.py

direkt · [`test_pwm03_last_path_waits_for_pump_off_only_when_profile_requires_it`](../../../tests/test_p0_hydraulics.py#L221)

Bei gefordertem Durchfluss bleibt der letzte Weg bis zum bestätigten Pumpenstopp offen. Mit Nullförderfreigabe darf die wirksame Ventilkapazität bereits vorher auf null fallen.

Prüfbezug · [PWM-03](gesamt.md#PWM-03)

Verwandt · [TEST-00455](nachweismatrix.md#TEST-00455)

<a id="TEST-00457"></a>

### TEST-00457 · test_p0_hydraulics.py

direkt · [`test_pwm03_excludes_residual_flow_into_deselected_room`](../../../tests/test_p0_hydraulics.py#L250)

Beide Profile halten den neuen Heizimpuls zurück, solange der abgewählte Kreis noch Restkapazität hat. Beim anschließenden Impuls erhält allein der neue Kreis synthetischen Durchfluss.

Prüfbezug · [PWM-03](gesamt.md#PWM-03)

Verwandt · [TEST-00482](nachweismatrix.md#TEST-00482)

<a id="TEST-00458"></a>

### TEST-00458 · test_p0_hydraulics.py

direkt · [`test_hyd01_bypass_allows_start_without_any_qualified_valve_capacity`](../../../tests/test_p0_hydraulics.py#L272)

Ein ausreichend dimensionierter Bypass ermöglicht den virtuellen Start bei weiterhin geschlossenem, hydraulisch nicht qualifiziertem Ventil und ohne Nullförderfreigabe.

Prüfbezug · [HYD-01](gesamt.md#HYD-01)

Verwandt · [TEST-00490](nachweismatrix.md#TEST-00490) · [TEST-00496](nachweismatrix.md#TEST-00496)

<a id="TEST-00459"></a>

### TEST-00459 · test_p0_hydraulics.py

direkt · [`test_hyd01_two_individually_insufficient_qualified_circuits_must_open_together`](../../../tests/test_p0_hydraulics.py#L282)

Zwei einzeln nicht ausreichende qualifizierte Kreise erlauben den gemeinsamen Start erst bei ausreichender Summe ihrer konservativen Kapazitätsgrenzen.

Prüfbezug · [HYD-01](gesamt.md#HYD-01)

Verwandt · [TEST-00490](nachweismatrix.md#TEST-00490)

<a id="TEST-00460"></a>

### TEST-00460 · test_p0_hydraulics.py

direkt · [`test_hyd01_unqualified_valve_and_subthreshold_bypass_cannot_start`](../../../tests/test_p0_hydraulics.py#L303)

Ein unqualifizierter Kreis mit hoher nomineller Kapazität und ein zu kleiner Bypass erlauben in mehreren Perioden keinen Pumpenstart.

Prüfbezug · [HYD-01](gesamt.md#HYD-01)

Verwandt · [TEST-00490](nachweismatrix.md#TEST-00490) · [TEST-00491](nachweismatrix.md#TEST-00491) · [TEST-00492](nachweismatrix.md#TEST-00492) · [TEST-00495](nachweismatrix.md#TEST-00495) · [TEST-00497](nachweismatrix.md#TEST-00497)

<a id="TEST-00461"></a>

### TEST-00461 · test_p0_hydraulics.py

direkt · [`test_hyd02_new_group_plan_cannot_change_active_impulse_but_opening_evolves`](../../../tests/test_p0_hydraulics.py#L316)

Ein akzeptierter Nachfolgeplan ändert die Gruppe im aktiven Impuls nicht. Das Ventil bewegt sich währenddessen weiter und die neue Gruppe folgt ab der nächsten Periode.

Prüfbezug · [HYD-02](gesamt.md#HYD-02)

Verwandt · [TEST-00118](nachweismatrix.md#TEST-00118)

<a id="TEST-00462"></a>

### TEST-00462 · test_p0_hydraulics.py

direkt · [`test_pmp02_unset_approval_waits_until_qualified_flow_is_available`](../../../tests/test_p0_hydraulics.py#L344)

Bei standardmäßig verweigerter Nullförderfreigabe wartet der Start bis zur ausreichenden konservativen Kapazität des qualifizierten Durchflusswegs.

Prüfbezug · [PMP-02](gesamt.md#PMP-02)

<a id="TEST-00463"></a>

### TEST-00463 · test_p0_hydraulics.py

direkt · [`test_pmp02_explicit_approval_allows_start_without_optional_limit`](../../../tests/test_p0_hydraulics.py#L357)

Mit ausdrücklicher Freigabe und ohne optionales Nullförderlimit startet die virtuelle Pumpe vor jeglicher Ventilöffnung und durchläuft die angeforderte Laufzeit ohne modellierten Heizkreisfluss.

Prüfbezug · [PMP-02](gesamt.md#PMP-02)

<a id="TEST-00464"></a>

### TEST-00464 · test_p0_hydraulics.py

direkt · [`test_pmp02_optional_limit_caps_electrically_realized_zero_flow`](../../../tests/test_p0_hydraulics.py#L374)

Mit und ohne elektrische Aktorverzögerung begrenzt das optionale Limit den realisierten Nullförderbetrieb auf zwölf Sekunden. Die Abschaltung ist elektrisch bestätigt.

Prüfbezug · [PMP-02](gesamt.md#PMP-02)

Verwandt · [TEST-00110](nachweismatrix.md#TEST-00110)

<a id="TEST-00465"></a>

### TEST-00465 · test_p0_hydraulics.py

direkt · [`test_pmp02_shorter_zero_flow_limit_keeps_pump_off_until_flow_is_ready`](../../../tests/test_p0_hydraulics.py#L396)

Ein Nullförderlimit, das kürzer als die Mindestlaufzeit ist, erzwingt vor dem Start einen hinreichenden Durchflussweg.

Prüfbezug · [PMP-02](gesamt.md#PMP-02)

<a id="TEST-00466"></a>

### TEST-00466 · test_p0_hydraulics.py

direkt · [`test_act07_valve_dwell_delays_normal_close_without_prolonging_pump_runtime`](../../../tests/test_p0_hydraulics.py#L411)

Die konfigurierte Mindesthaltezeit verschiebt den normalen Ventilschließbefehl, ohne die Laufzeit des Pumpenimpulses zu verlängern.

Prüfbezug · [ACT-07](gesamt.md#ACT-07)

<a id="TEST-00467"></a>

### TEST-00467 · test_p0_hydraulics.py

direkt · [`test_hyd01_opening_estimate_is_insufficient_without_current_valve_ack`](../../../tests/test_p0_hydraulics.py#L424)

Ausreichende geschätzte Kapazität ohne aktuelle Ventilquittung gibt den Durchflussweg nicht frei. Die Quittung erlaubt den Start.

Prüfbezug · [HYD-01](gesamt.md#HYD-01)

Verwandt · [TEST-00126](nachweismatrix.md#TEST-00126) · [TEST-00491](nachweismatrix.md#TEST-00491)

<a id="TEST-00468"></a>

### TEST-00468 · test_p0_hydraulics.py

direkt · [`test_pmp02_virtual_plant_presets_keep_distinct_approval_after_restore`](../../../tests/test_p0_hydraulics.py#L441)

Virtuelle Anlagenprofile mit und ohne Nullförderfreigabe behalten jeweils ihre explizite Eigenschaft im Konfigurationsstand und im Qualifikationsbeleg nach Wiederherstellung.

Prüfbezug · [PMP-02](gesamt.md#PMP-02)

<a id="TEST-00469"></a>

### TEST-00469 · test_p0_hydraulics.py

direkt · [`test_pmp02_timely_verified_flow_clears_the_zero_flow_deadline`](../../../tests/test_p0_hydraulics.py#L458)

Rechtzeitig bestätigter Durchfluss beendet die Nullförderphase. Der Impuls läuft über die Nullförderfrist hinaus bis zum regulären Ende.

Prüfbezug · [PMP-02](gesamt.md#PMP-02)

<a id="TEST-00470"></a>

### TEST-00470 · test_p0_safety.py

direkt · [`test_safe01_missing_proof_blocks_activation_from_observe`](../../../tests/test_p0_safety.py#L21)

Wird in OBSERVE je einer von sieben virtuellen Pflichtnachweisen entzogen, blockiert die Verriegelung den Wechsel in einen wärmefreigebenden Zustand. Die Nachweislücke bleibt bestehen und es wird kein Aktorbefehl angefordert.

Prüfbezug · [SAFE-01](gesamt.md#SAFE-01)

Verwandt · [TEST-00149](nachweismatrix.md#TEST-00149) · [TEST-00151](nachweismatrix.md#TEST-00151) · [TEST-00659](nachweismatrix.md#TEST-00659)

<a id="TEST-00471"></a>

### TEST-00471 · test_p0_safety.py

direkt · [`test_safe07_unconfirmed_stop_reports_failure_in_both_profiles`](../../../tests/test_p0_safety.py#L46)

Ohne vorherige Störung meldet die fehlende Pumpen-Aus-Rückmeldung in beiden Profilen pump_off_unconfirmed. Bei einer vorausgehenden Sperre bleiben der ursprüngliche Grund und der gescheiterte Aus-Auftrag erkennbar. Der durchflusspflichtige Weg bleibt bis zum bestätigten Stopp offen. Nach Klärung ist ein Abgleich möglich.

Prüfbezug · [SAFE-07](gesamt.md#SAFE-07)

Verwandt · [TEST-00084](nachweismatrix.md#TEST-00084) · [TEST-00102](nachweismatrix.md#TEST-00102) · [TEST-00112](nachweismatrix.md#TEST-00112) · [TEST-00494](nachweismatrix.md#TEST-00494) · [TEST-00503](nachweismatrix.md#TEST-00503)

<a id="TEST-00472"></a>

### TEST-00472 · test_p0_safety.py

direkt · [`test_safe08_virtual_watchdog_trips_at_configured_deadline`](../../../tests/test_p0_safety.py#L86)

Der unabhängige virtuelle Cut-out greift nach dem letzten Takt exakt zur definierten Frist ohne neuen Softwarebefehl. Unmittelbar vor Fristablauf läuft die virtuelle Pumpe noch.

Prüfbezug · [SAFE-08](gesamt.md#SAFE-08)

Verwandt · [TEST-00111](nachweismatrix.md#TEST-00111) · [TEST-00298](nachweismatrix.md#TEST-00298)

<a id="TEST-00473"></a>

### TEST-00473 · test_p0_safety.py

direkt · [`test_safe08_persisted_timeout_without_qualified_cutout_cannot_write`](../../../tests/test_p0_safety.py#L105)

Eine konfigurierte Frist allein reicht ohne qualifizierten virtuellen Cut-out weder für die Qualifikation noch für Aktoraufträge bei regelmäßigen Steuerzyklen.

Prüfbezug · [SAFE-08](gesamt.md#SAFE-08)

Verwandt · [TEST-00124](nachweismatrix.md#TEST-00124) · [TEST-00111](nachweismatrix.md#TEST-00111)

<a id="TEST-00474"></a>

### TEST-00474 · test_p0_safety.py

direkt · [`test_run01_expired_active_plan_cannot_resume_after_restart`](../../../tests/test_p0_safety.py#L117)

Wiederherstellung nach Ablauf der Annahmefrist und der Ausführungsfrist stoppt den Altimpuls und verwirft den Plan. Nach Abgleich und aktueller Freigabe erfordert CONTROL einen neuen Plan. FALLBACK darf mit lokaler Anforderung ohne Plan neu beginnen.

Prüfbezug · [RUN-01](gesamt.md#RUN-01)

Verwandt · [TEST-00101](nachweismatrix.md#TEST-00101) · [TEST-00427](nachweismatrix.md#TEST-00427) · [TEST-00493](nachweismatrix.md#TEST-00493) · [TEST-00494](nachweismatrix.md#TEST-00494)

<a id="TEST-00475"></a>

### TEST-00475 · test_p0_safety.py

direkt · [`test_fault_transition_and_stationary_query_keep_evidence_through_reconnect`](../../../tests/test_p0_safety.py#L164)

Im unveränderten virtuellen CONTROL bleiben Grund, Übergangszeit und Gruppe aus dem Plan lesbar. Bei fehlender Pumpen-Aus-Rückmeldung führt das FAULT-Journal die betroffene Gruppe. Rückkehr der Rückmeldung und Freigabe der Auslöseursache lassen die Verriegelung bis zum protokollierten Abgleich bestehen.

Prüfbezug · [REQ-SAFE-0102](gesamt.md#REQ-SAFE-0102)

Verwandt · [TEST-00081](nachweismatrix.md#TEST-00081) · [TEST-00129](nachweismatrix.md#TEST-00129) · [TEST-00149](nachweismatrix.md#TEST-00149) · [TEST-00488](nachweismatrix.md#TEST-00488)

<a id="TEST-00476"></a>

### TEST-00476 · test_p0_safety.py

direkt · [`test_arc03_virtual_legacy_controller_stays_off_after_plan_lease_ends`](../../../tests/test_p0_safety.py#L212)

Aktive virtuelle Altsteuerung blockiert die Übernahme. Nach dem Wechsel in den neuen virtuellen Controller bleibt der alte Impuls beendet und nach Ablauf der Planlease greift der lokale Fallback.

Prüfbezug · [ARC-03](gesamt.md#ARC-03)

Verwandt · [TEST-00124](nachweismatrix.md#TEST-00124) · [TEST-00101](nachweismatrix.md#TEST-00101)

<a id="TEST-00477"></a>

### TEST-00477 · test_p0_safety.py

direkt · [`test_arc04_inactive_and_conflicting_instances_write_no_virtual_endpoint`](../../../tests/test_p0_safety.py#L242)

Beobachtungsbetrieb und unqualifizierter Start bleiben an sämtlichen virtuellen Endpunkten ohne Befehl. Eine zweite Instanz kann die bereits übernommenen Endpunkte desselben virtuellen Adapters nicht beschreiben.

Prüfbezug · [ARC-04](gesamt.md#ARC-04)

Verwandt · [TEST-00103](nachweismatrix.md#TEST-00103) · [TEST-00120](nachweismatrix.md#TEST-00120) · [TEST-00125](nachweismatrix.md#TEST-00125) · [TEST-00498](nachweismatrix.md#TEST-00498) · [TEST-00499](nachweismatrix.md#TEST-00499) · [TEST-00500](nachweismatrix.md#TEST-00500)

<a id="TEST-00478"></a>

### TEST-00478 · test_p0_safety.py

direkt · [`test_set07_report_enforces_two_week_boundary_without_authorizing_takeover`](../../../tests/test_p0_safety.py#L267)

Ein synthetischer Pilotbericht mit vollständig dokumentierter Übergabe und exakt 14 Tagen erfüllt die Dokumentationsprüfung. Eine Sekunde weniger wird abgelehnt. Der Bericht erteilt keine Übernahme- oder Einsparfreigabe.

Prüfbezug · [SET-07](gesamt.md#SET-07)

Verwandt · [TEST-00298](nachweismatrix.md#TEST-00298) · [TEST-00300](nachweismatrix.md#TEST-00300) · [TEST-00301](nachweismatrix.md#TEST-00301) · [TEST-00501](nachweismatrix.md#TEST-00501) · [TEST-00502](nachweismatrix.md#TEST-00502)

<a id="TEST-00479"></a>

### TEST-00479 · test_p0_operations.py

direkt · [`test_shutdown_during_fit_and_history_import`](../../../tests/test_p0_operations.py#L52)

Während der Modellanpassung und des Imports von 10 000 Messungen nimmt der virtuelle Adapter Pumpen-Aus spätestens zwei Sekunden nach lokalem Interlock an. FAULT und ausgeschaltete Pumpe sind sichtbar.

Prüfbezug · [NFR-02](gesamt.md#NFR-02) · [REQ-SAFE-0100](gesamt.md#REQ-SAFE-0100)

Verwandt · [TEST-00082](nachweismatrix.md#TEST-00082) · [TEST-00291](nachweismatrix.md#TEST-00291)

<a id="TEST-00480"></a>

### TEST-00480 · test_p0_operations.py

direkt · [`test_remove_observe_project_preserves_real_recorder`](../../../tests/test_p0_operations.py#L134)

Die OBSERVE-Diagnose enthält nur Modus und Bindungszahl. Keine ausgehende IP-Verbindung über socket.connect. Die Sicherung verweigert ein geladenes Projekt und erzeugt nach dem Entladen ein Archiv. Sicherung, Entfernung und Projektlöschung erhalten Zeit und Wert der abgefragten Recorder-Messung.

Prüfbezug · [NFR-04](gesamt.md#NFR-04) · [NFR-05](gesamt.md#NFR-05)

Verwandt · [TEST-00302](nachweismatrix.md#TEST-00302) · [TEST-00309](nachweismatrix.md#TEST-00309) · [TEST-00481](nachweismatrix.md#TEST-00481) · [TEST-00484](nachweismatrix.md#TEST-00484) · [TEST-00485](nachweismatrix.md#TEST-00485)

<a id="TEST-00481"></a>

### TEST-00481 · test_p0_operations.py

direkt · [`test_offline_backup_before_simulation_removal`](../../../tests/test_p0_operations.py#L200)

Nach dem Wechsel von Simulation zu OBSERVE bleibt das Projekt mit erhaltenem Checkpoint im Archivformat v1. Die Sicherung verweigert ein Ziel im HA-Verzeichnis. Nach Entfernen des Eintrags und des Checkpoints wird eine neue Sicherung verweigert. Das vorher erstellte Archiv stellt Simulationskonfiguration und Raumprognoseschema ohne Automatik und mit bestätigtem Stillstand wieder her.

Prüfbezug · [NFR-05](gesamt.md#NFR-05)

Verwandt · [TEST-00302](nachweismatrix.md#TEST-00302) · [TEST-00303](nachweismatrix.md#TEST-00303) · [TEST-00304](nachweismatrix.md#TEST-00304) · [TEST-00480](nachweismatrix.md#TEST-00480) · [TEST-00486](nachweismatrix.md#TEST-00486)

<a id="TEST-00482"></a>

### TEST-00482 · test_p0_hydraulics.py

direkt · [`test_pwm03_thermal_replay_separates_afterheat_from_new_input`](../../../tests/test_p0_hydraulics.py#L477)

Beide Profile zeigen nach einer Stunde Nachwärme gegenüber der kalten Referenz. Bei unabhängigen Räumen verändert der Folgeimpuls nur die Temperatur des neu gewählten Raums gegenüber dem Auslauf ohne Folgeimpuls.

Prüfbezug · [PWM-03](gesamt.md#PWM-03)

Verwandt · [TEST-00457](nachweismatrix.md#TEST-00457) · [TEST-00127](nachweismatrix.md#TEST-00127)

<a id="TEST-00484"></a>

### TEST-00484 · test_p0_operations.py

direkt · [`test_presence_does_not_change_diagnostic_payload`](../../../tests/test_p0_operations.py#L246)

Virtuelle Präsenz und Abwesenheit werden lokal übernommen, ohne die Diagnose bei gleicher Revision und ausgeklammertem freien Speicher zu verändern. connect, connect_ex und sendto bleiben ungenutzt.

Prüfbezug · [NFR-04](gesamt.md#NFR-04)

Verwandt · [TEST-00309](nachweismatrix.md#TEST-00309) · [TEST-00480](nachweismatrix.md#TEST-00480)

<a id="TEST-00485"></a>

### TEST-00485 · test_p0_backup.py

direkt · [`test_observe_roundtrip_loads_passive_ha_entry_with_its_private_data`](../../../tests/test_p0_backup.py#L46)

Das private Archiv eines reinen OBSERVE-Projekts stellt Bindungen, Prognoseprofile mit Schema 1 und 2, ausgegebene und abgeglichene Raumprognosen, Wetterprognosen, Zähler und Aufbewahrung in einer isolierten HA-Konfiguration wieder her. Der wiederhergestellte Eintrag lädt passiv. Das Archiv enthält weder einen Simulationscheckpoint noch Recorder-Daten. Erneute Sicherung und explizite Projektlöschung funktionieren. Umbenannte Bindungen und unbelegte optionale Eingänge bleiben gültig.

Prüfbezug · [NFR-05](gesamt.md#NFR-05)

Verwandt · [TEST-00480](nachweismatrix.md#TEST-00480) · [TEST-00486](nachweismatrix.md#TEST-00486) · [TEST-00487](nachweismatrix.md#TEST-00487)

<a id="TEST-00486"></a>

### TEST-00486 · test_p0_backup.py

direkt · [`test_missing_checkpoint_does_not_infer_observe`](../../../tests/test_p0_backup.py#L148)

Eine Datenbank ohne OBSERVE-Raumprognoseschema, ein protokollierter Simulationsstart, historische Simulationsdaten oder ein ungültiger Checkpoint blockieren die OBSERVE-Sicherung. Die Datenbankbytes der Quelle bleiben erhalten und es entsteht kein Archiv.

Prüfbezug · [NFR-05](gesamt.md#NFR-05)

Verwandt · [TEST-00481](nachweismatrix.md#TEST-00481) · [TEST-00485](nachweismatrix.md#TEST-00485) · [TEST-00487](nachweismatrix.md#TEST-00487)

<a id="TEST-00487"></a>

### TEST-00487 · test_p0_backup.py

direkt · [`test_invalid_observe_archive_never_publishes_target`](../../../tests/test_p0_backup.py#L186)

Ungültige Prüfsumme, inkompatibles Schema, ungültiges Profil, fehlendes Journal, ein unzulässiger Checkpoint oder ein v1-Archiv ohne Checkpoint verhindern die Wiederherstellung. Ziel und Quelle behalten ihren vorherigen Stand und temporäre Dateien werden entfernt. Ungültige Bindungen, fehlende Signalzuordnungen und unvollständige Journale werden ebenfalls abgelehnt.

Prüfbezug · [NFR-05](gesamt.md#NFR-05)

Verwandt · [TEST-00303](nachweismatrix.md#TEST-00303) · [TEST-00485](nachweismatrix.md#TEST-00485) · [TEST-00486](nachweismatrix.md#TEST-00486)

<a id="TEST-00488"></a>

### TEST-00488 · test_p0_flow.py

direkt · [`test_control_and_immediate_fault_retain_affected_groups_through_reset`](../../../tests/test_p0_flow.py#L28)

CONTROL und FAULT behalten nach sofort bestätigtem Pumpen-Aus Grund, Zeitpunkt und die betroffenen Endpunkte. Die Freigabe erfordert einen protokollierten sicheren Abgleich. Bei erlaubter Nullförderung bleibt die Gruppe zwischen OFF und verzögertem FAULT auch nach Wiederherstellung erhalten.

Prüfbezug · [REQ-SAFE-0102](gesamt.md#REQ-SAFE-0102)

Verwandt · [TEST-00475](nachweismatrix.md#TEST-00475) · [TEST-00129](nachweismatrix.md#TEST-00129)

<a id="TEST-00489"></a>

### TEST-00489 · test_p0_flow.py

direkt · [`test_virtual_actuator_feedback_and_shutdown_settings_round_trip`](../../../tests/test_p0_flow.py#L84)

Virtuelle Positionsrückmeldung, Nullförderfreigabe und Abschaltverhalten sind konfigurierbar; ein fehlendes Abschaltverhalten sperrt die Betriebsfreigabe auch nach Wiederherstellung.

Prüfbezug · [ACT-07](gesamt.md#ACT-07)

Verwandt · [TEST-00451](nachweismatrix.md#TEST-00451) · [TEST-00453](nachweismatrix.md#TEST-00453)

<a id="TEST-00490"></a>

### TEST-00490 · test_p0_flow.py

direkt · [`test_qualified_current_instrument_is_an_independent_flow_path`](../../../tests/test_p0_flow.py#L120)

Ohne Bypass oder qualifizierten Ventilpfad gibt eine aktuelle Messung oberhalb der konservativen Mindestförderung den virtuellen Start frei.

Prüfbezug · [HYD-01](gesamt.md#HYD-01)

Verwandt · [TEST-00458](nachweismatrix.md#TEST-00458) · [TEST-00459](nachweismatrix.md#TEST-00459) · [TEST-00460](nachweismatrix.md#TEST-00460) · [TEST-00504](nachweismatrix.md#TEST-00504)

<a id="TEST-00491"></a>

### TEST-00491 · test_p0_flow.py

direkt · [`test_unqualified_instrument_cannot_start_even_with_subthreshold_bypass`](../../../tests/test_p0_flow.py#L135)

Eine fehlende, veraltete, zu kleine, außerhalb des gültigen Bereichs liegende oder fremde Messung gibt die virtuelle Pumpe auch zusammen mit einem unzureichenden Bypass nicht frei.

Prüfbezug · [HYD-01](gesamt.md#HYD-01)

Verwandt · [TEST-00460](nachweismatrix.md#TEST-00460) · [TEST-00467](nachweismatrix.md#TEST-00467)

<a id="TEST-00492"></a>

### TEST-00492 · test_p0_flow.py

direkt · [`test_unconfigured_or_future_flow_measurement_cannot_start`](../../../tests/test_p0_flow.py#L154)

Eine fehlende Messunsicherheit und ein Messzeitpunkt in der Zukunft können keinen virtuellen Start freigeben.

Prüfbezug · [HYD-01](gesamt.md#HYD-01)

Verwandt · [TEST-00460](nachweismatrix.md#TEST-00460)

<a id="TEST-00493"></a>

### TEST-00493 · test_p0_flow.py

direkt · [`test_virtual_flow_instrument_uses_existing_settings_and_instrument_actions`](../../../tests/test_p0_flow.py#L164)

Die virtuelle Instrumentenaktion übernimmt Messwert, Quelle und Zeit. Die Profilfelder überstehen die Wiederherstellung, die bisherige Messung erteilt keine neue Freigabe.

Prüfbezug · [HYD-01](gesamt.md#HYD-01)

Verwandt · [TEST-00474](nachweismatrix.md#TEST-00474)

<a id="TEST-00494"></a>

### TEST-00494 · test_p0_flow.py

direkt · [`test_stale_flow_leads_electrical_stop_and_restart_requires_new_evidence`](../../../tests/test_p0_flow.py#L183)

Zu kurze Messgültigkeit verhindert den Start. Für die Abschaltung bleibt das gesamte Latenzfenster reserviert. Auch nach ein oder zwei abgelehnten Versuchen wird die elektrische Abschaltung innerhalb der Frist erreicht. Ein Neustart verlangt eine neue Messung.

Prüfbezug · [HYD-01](gesamt.md#HYD-01) · [SAFE-07](gesamt.md#SAFE-07) · [RUN-01](gesamt.md#RUN-01)

Verwandt · [TEST-00471](nachweismatrix.md#TEST-00471) · [TEST-00474](nachweismatrix.md#TEST-00474)

<a id="TEST-00495"></a>

### TEST-00495 · test_p0_flow.py

direkt · [`test_meter_loss_cancels_pending_start_and_old_readings_cannot_restore_evidence`](../../../tests/test_p0_flow.py#L227)

Ein Messausfall verwirft den verzögerten Start vor der elektrischen Pumpenflanke. Messwerte vor dem Ausfall oder vor einer neuen Profilrevision gelten nicht als neue Freigabe.

Prüfbezug · [HYD-01](gesamt.md#HYD-01)

Verwandt · [TEST-00460](nachweismatrix.md#TEST-00460)

<a id="TEST-00496"></a>

### TEST-00496 · test_p0_flow.py

direkt · [`test_meter_loss_preserves_an_independently_qualified_bypass`](../../../tests/test_p0_flow.py#L252)

Ein weiterhin ausreichender Bypass erhält die virtuelle Start- und Betriebsfreigabe, wenn das Durchflussinstrument ausfällt.

Prüfbezug · [HYD-01](gesamt.md#HYD-01)

Verwandt · [TEST-00458](nachweismatrix.md#TEST-00458)

<a id="TEST-00497"></a>

### TEST-00497 · test_p0_flow.py

direkt · [`test_conflicting_readings_at_same_timestamp_revoke_flow_proof`](../../../tests/test_p0_flow.py#L264)

Zwei unterschiedliche Werte derselben Quelle zum selben Messzeitpunkt entziehen die Freigabe. Das Wiederholen des alten Werts stellt sie nicht wieder her.

Prüfbezug · [HYD-01](gesamt.md#HYD-01)

Verwandt · [TEST-00460](nachweismatrix.md#TEST-00460)

<a id="TEST-00498"></a>

### TEST-00498 · test_p0_handover.py

direkt · [`test_partial_overlap_rolls_back_and_releases_only_the_holder`](../../../tests/test_p0_handover.py#L19)

Bei Überlappung bleibt die Ventilbank gesperrt. Die Teilreservierung der Pumpe wird frei. Erneutes Schließen eines alten Besitzers erhält die Nachfolgesperre.

Prüfbezug · [ARC-04](gesamt.md#ARC-04)

Verwandt · [TEST-00477](nachweismatrix.md#TEST-00477)

<a id="TEST-00499"></a>

### TEST-00499 · test_p0_handover.py

direkt · [`test_separate_process_cannot_reclaim_virtual_endpoint`](../../../tests/test_p0_handover.py#L45)

Ein zweiter Prozess erhält dieselbe virtuelle Pumpe im gemeinsamen Register erst nach der Freigabe.

Prüfbezug · [ARC-04](gesamt.md#ARC-04)

Verwandt · [TEST-00477](nachweismatrix.md#TEST-00477)

<a id="TEST-00500"></a>

### TEST-00500 · test_p0_handover.py

direkt · [`test_ha_claim_survives_reload_and_is_absent_in_observe`](../../../tests/test_p0_handover.py#L70)

Beim erneuten Laden ändert sich der Instanzschlüssel. Die virtuelle Anlage bleibt exklusiv. OBSERVE lädt auch bei bereits belegter Pumpe und Ventilbank.

Prüfbezug · [ARC-04](gesamt.md#ARC-04)

Verwandt · [TEST-00477](nachweismatrix.md#TEST-00477)

<a id="TEST-00501"></a>

### TEST-00501 · test_p0_handover.py

direkt · [`test_handover_records_complete_checks_before_first_virtual_demand`](../../../tests/test_p0_handover.py#L103)

Beide virtuellen Anlagen erfassen Altsteuerung, vollständige Bindungen und Ausfalltest vor der ersten Anforderung. FALLBACK wird erreicht. Der Nachweis übersteht den Neustart ohne reale Freigabe.

Prüfbezug · [SET-07](gesamt.md#SET-07)

Verwandt · [TEST-00478](nachweismatrix.md#TEST-00478)

<a id="TEST-00502"></a>

### TEST-00502 · test_p0_handover.py

direkt · [`test_failed_handover_never_installs_the_new_controller`](../../../tests/test_p0_handover.py#L123)

Aktive Altsteuerung, fehlende Bindung, unvollständiges Prüfprotokoll, gescheiterter Ausfalltest und eingeschleuste Standortfreigabe verhindern die virtuelle Übernahme.

Prüfbezug · [SET-07](gesamt.md#SET-07)

Verwandt · [TEST-00478](nachweismatrix.md#TEST-00478)

<a id="TEST-00503"></a>

### TEST-00503 · test_heating_panel.mjs

direkt · [`virtual pump fault advice follows the flow profile and confirmed stop`](../../../tests/test_heating_panel.mjs#L2548)

Das Panel unterscheidet den erforderlichen Fließweg nach Profil und wechselt erst bei bestätigtem Stillstand zur Rücksetzprüfung. Bei gleichzeitigem Interlock bleiben der ursprüngliche Grund und die profilspezifische Maßnahme sichtbar.

Prüfbezug · [SAFE-07](gesamt.md#SAFE-07)

Verwandt · [TEST-00471](nachweismatrix.md#TEST-00471)

<a id="TEST-00504"></a>

### TEST-00504 · test_heating_panel.mjs

direkt · [`virtual flow sample uses the configured source and the visible simulation clock`](../../../tests/test_heating_panel.mjs#L2589)

Der virtuelle Messwert trägt die konfigurierte Quelle und die aktuelle Simulationszeit. Der Ausfall übermittelt einen leeren Nachweis.

Prüfbezug · [HYD-01](gesamt.md#HYD-01)

Verwandt · [TEST-00490](nachweismatrix.md#TEST-00490)

<a id="TEST-00505"></a>

### TEST-00505 · test_p1_physics.py

direkt · [`test_mod02_wall_door_and_passage_have_distinct_coupling_and_paths`](../../../tests/test_p1_physics.py#L31)

Wand, Tür und offener Durchgang behalten getrennte passive und luftgetragene Pfade. Leitwerte wirken in beide Richtungen. Die unsichere Türöffnung wird ausgewiesen und der nur über eine Wand erreichbare Raum bleibt außerhalb des Lüftungspfades.

Prüfbezug · [MOD-02](gesamt.md#MOD-02)

<a id="TEST-00506"></a>

### TEST-00506 · test_p1_physics.py

direkt · [`test_mod04_default_coupled_loops_share_only_one_room_floor_state`](../../../tests/test_p1_physics.py#L66)

Zwei gemeinsam betätigte Kreise im selben Raum verwenden den gemeinsamen Bodenzustand. Eine explizite Topologie mit unabhängig anregbarem Kreis erlaubt eine gesonderte Bodenreaktion.

Prüfbezug · [MOD-04](gesamt.md#MOD-04)

<a id="TEST-00507"></a>

### TEST-00507 · test_p1_physics.py

direkt · [`test_phy03_process_and_measurement_noise_have_separate_effects`](../../../tests/test_p1_physics.py#L86)

Die getrennten Eingaben für Zustand, Stellgrößen, beobachtete Störungen und Modellparameter bleiben erhalten. Prozessrauschen ändert den Folgezustand, Messrauschen ausschließlich die Beobachtung.

Prüfbezug · [PHY-03](gesamt.md#PHY-03)

<a id="TEST-00508"></a>

### TEST-00508 · test_p1_physics.py

direkt · [`test_wat04_warm_idle_return_only_heats_with_separate_secondary_flow_evidence`](../../../tests/test_p1_physics.py#L109)

Der warme Rücklauffühler kühlt beim Pumpenstillstand ohne Wärmeeintrag ab. Nur ein gesondert belegter Sekundärfluss mit gemessenem Vorlauf erzeugt im Stillstand flussgetragenen Wärmeeintrag. Der Nachweis gilt nur für den beobachteten Schritt.

Prüfbezug · [WAT-04](gesamt.md#WAT-04)

<a id="TEST-00509"></a>

### TEST-00509 · test_p1_physics.py

direkt · [`test_wat06_manual_change_and_unannounced_jump_keep_supply_provenance_separate`](../../../tests/test_p1_physics.py#L141)

Eine manuelle Änderung fordert im Modell eine Neuplanung an und erhöht die Übergangsunsicherheit. Der gemessene Sprung nach Sensorausfall bleibt erkennbar. Ersatz durch Sollwert erscheint ausschließlich als Schätzung.

Prüfbezug · [WAT-06](gesamt.md#WAT-06)

<a id="TEST-00510"></a>

### TEST-00510 · test_p1_physics.py

direkt · [`test_ene04_primary_measurement_cannot_supply_secondary_flow_and_flags_other_consumers`](../../../tests/test_p1_physics.py#L163)

Das Sekundärmodell akzeptiert gemessenen Sekundärfluss oder gekennzeichnete Modellanteile. Die Primärmessung ist keine Eingabe für den Sekundärdurchfluss. Widerspricht ein gemessener Sekundärfluss der Pumpenkapazität oder dem Betriebszustand, wird er abgewiesen. Der Wärmebericht weist einen unbilanzierten mitgemessenen Heizkörper aus.

Prüfbezug · [ENE-04](gesamt.md#ENE-04)

<a id="TEST-00511"></a>

### TEST-00511 · test_p1_physics.py

direkt · [`test_air07_quantitative_tracers_require_volume_and_bounded_sources`](../../../tests/test_p1_physics.py#L190)

Ausgeglichenes Mischen verteilt CO₂ und Feuchte bei begrenzten Quellen ohne ausgewiesenen Außenluftwechsel. Fehlt Raumvolumen, bleibt die empirische Temperaturkopplung. Fehlen Quellenangaben, werden keine Tracerwerte fortgeschrieben.

Prüfbezug · [AIR-07](gesamt.md#AIR-07)

<a id="TEST-00512"></a>

### TEST-00512 · test_p1_horizons.py

thematisch · [`test_optional_horizons_are_per_zone_and_validate_explicit_models`](../../../tests/test_p1_horizons.py#L26)

Schema 2 akzeptiert je Zone eigene explizite Modelle für 6, 12 und 24 h zusätzlich zu den Pflichtmodellen für 1 und 3 h. Ungültige Horizonte und Koeffizienten werden abgewiesen. Schema 1 bleibt bei 1 und 3 h.

Prüfbezug · [EST-04](gesamt.md#EST-04)

Verwandt · [TEST-00513](nachweismatrix.md#TEST-00513) · [TEST-00514](nachweismatrix.md#TEST-00514)

<a id="TEST-00513"></a>

### TEST-00513 · test_p1_horizons.py

thematisch · [`test_target_hour_outcomes_freeze_extended_forecasts_after_legacy_migration`](../../../tests/test_p1_horizons.py#L51)

Die Ledgermigration erhält alte Prognosen mit 1 und 3 h. Die zusätzlichen Prognosen verwenden ihre eigenen Koeffizienten und werden mit dem gemessenen Mittel ihrer Zielstunde abgeglichen. Profilwechsel und Neustart erhalten Prognose, Fingerabdruck und Messidentität. CO₂-Ausblick und Fensterabgleich stehen für 1 und 3 h bereit.

Prüfbezug · [EST-04](gesamt.md#EST-04) · [REQ-PLN-0001](gesamt.md#REQ-PLN-0001) · [REQ-PLN-0002](gesamt.md#REQ-PLN-0002) · [REQ-PLN-0003](gesamt.md#REQ-PLN-0003) · [NFR-05](gesamt.md#NFR-05)

Verwandt · [TEST-00401](nachweismatrix.md#TEST-00401) · [TEST-00402](nachweismatrix.md#TEST-00402) · [TEST-00512](nachweismatrix.md#TEST-00512) · [TEST-00514](nachweismatrix.md#TEST-00514) · [TEST-00515](nachweismatrix.md#TEST-00515)

<a id="TEST-00514"></a>

### TEST-00514 · test_p1_horizons.py

thematisch · [`test_missing_features_only_use_short_horizon_reduced_persistence`](../../../tests/test_p1_horizons.py#L104)

Nur konfigurierte Langhorizonte werden ausgegeben. Bei fehlenden thermischen Eingaben bleibt die reduzierte Persistenz auf 1 und 3 h beschränkt.

Prüfbezug · [EST-04](gesamt.md#EST-04) · [REQ-PLN-0003](gesamt.md#REQ-PLN-0003)

Verwandt · [TEST-00512](nachweismatrix.md#TEST-00512) · [TEST-00513](nachweismatrix.md#TEST-00513)

<a id="TEST-00515"></a>

### TEST-00515 · test_heating_panel.mjs

thematisch · [`OBSERVE shows configured long temperature horizons by zone and archived measurement identity`](../../../tests/test_heating_panel.mjs#L1260)

Die Karte zeigt Langhorizonte zonenbezogen mit richtigem Istwert und Fehler oder ausstehender Ausgabe. Der Lüftungsausblick bleibt bei 1 und 3 h. Archivierte 6- und 12-h-Werte behalten Horizont und Messidentität nach Profilentfernung.

Prüfbezug · [EST-04](gesamt.md#EST-04) · [UI-05](gesamt.md#UI-05)

Verwandt · [TEST-00026](nachweismatrix.md#TEST-00026) · [TEST-00513](nachweismatrix.md#TEST-00513)

<a id="TEST-00516"></a>

### TEST-00516 · test_p1_storage.py

thematisch · [`test_slab_energy_and_mass_proxy_do_not_create_heat`](../../../tests/test_p1_storage.py#L19)

Das Speichermodell trennt aktuelle Einspeisung und verzögerte Abgabe. Eine Lücke fügt keine Heizenergie hinzu. Nach zwölf Stunden geht ein alter Puls nicht mehr ein. Die Masse wird aus geschlossenen Stunden geschätzt.

Prüfbezug · [MOD-01](gesamt.md#MOD-01)

<a id="TEST-00517"></a>

### TEST-00517 · test_p1_storage.py

direkt · [`test_multistart_is_reproducible_bounded_regularized_and_freezes_unexcited_heat`](../../../tests/test_p1_storage.py#L39)

Drei deterministische Startwerte führen im wiederholten Mehrschrittfit zu gleichen Ergebnissen innerhalb der Grenzen. Stärkere Regularisierung hält den Verlustfaktor näher am Prior. Ohne Anregung bleibt die Heizung fixiert.

Prüfbezug · [LRN-02](gesamt.md#LRN-02)

<a id="TEST-00518"></a>

### TEST-00518 · test_p1_storage.py

direkt · [`test_passive_scenarios_exclude_unseen_patterns_and_weather`](../../../tests/test_p1_storage.py#L57)

Die passive Vergleichsliste enthält ausschließlich den belegten Fall. Fremde Kreismuster, veränderte Einzelanteile bei gleicher Summe, unbekannter Vorlauf und Außentemperatur außerhalb der Lerngrenzen erhöhen die Unsicherheit und schließen den Vorschlag aus. Es entsteht kein freigegebener Plan.

Prüfbezug · [IDN-05](gesamt.md#IDN-05)

<a id="TEST-00519"></a>

### TEST-00519 · test_p1_storage.py

direkt · [`test_likely_ventilation_does_not_create_window_or_setback`](../../../tests/test_p1_storage.py#L85)

Eine wahrscheinliche Öffnung und ein unbeantworteter Hinweis belassen den Kontakt geschlossen. Es entsteht keine Episode, keine Sollwertänderung und ohne freigegebenes Modell kein Vorgriff.

Prüfbezug · [AIR-01](gesamt.md#AIR-01)

Verwandt · [TEST-00254](nachweismatrix.md#TEST-00254) · [TEST-00255](nachweismatrix.md#TEST-00255)

<a id="TEST-00520"></a>

### TEST-00520 · test_shadow.py

direkt · [`test_response_is_mean_of_causal_serial_stores`](../../../tests/test_shadow.py#L48)

Numerische Integration derselben zwei seriellen Speicher bestätigt die mittlere Temperaturdifferenz in ausgewählten Zielstunden.

Prüfbezug · [REQ-PLN-0005](gesamt.md#REQ-PLN-0005)

Verwandt · [TEST-00521](nachweismatrix.md#TEST-00521)

<a id="TEST-00521"></a>

### TEST-00521 · test_shadow.py

direkt · [`test_response_edges_delay_linearity_and_tail`](../../../tests/test_shadow.py#L55)

Vor Impulsbeginn und bei einem leeren Impuls ist die Differenz null. Verlängerung, Verschiebung und Nachwärme folgen den erwarteten Zeitgrenzen.

Prüfbezug · [REQ-PLN-0005](gesamt.md#REQ-PLN-0005)

Verwandt · [TEST-00520](nachweismatrix.md#TEST-00520)

<a id="TEST-00522"></a>

### TEST-00522 · test_shadow.py

direkt · [`test_shadow_profile_rejects_missing_models_invalid_gains_and_duplicate_valves`](../../../tests/test_shadow.py#L64)

Das optionale Profil verlangt fünf Basismodelle und je eigenem Ventil genau eine Gruppe. Nicht endliche oder negative Gewinne und ungültige Trainingstage werden abgewiesen.

Prüfbezug · [REQ-PLN-0005](gesamt.md#REQ-PLN-0005)

Verwandt · [TEST-00523](nachweismatrix.md#TEST-00523)

<a id="TEST-00523"></a>

### TEST-00523 · test_shadow.py

direkt · [`test_shared_valve_once_and_shadow_stays_out_of_forecast_journal`](../../../tests/test_shadow.py#L103)

Ein gemeinsames Ventil erzeugt einen einzelnen Eintrag für sämtliche zugeordneten Kreise. Alle vier Szenarien nutzen die separate Basisprognose. Werte, Ausgabe und Revision des Prognosejournals ändern sich durch die Szenarien nicht.

Prüfbezug · [REQ-PLN-0005](gesamt.md#REQ-PLN-0005)

Verwandt · [TEST-00524](nachweismatrix.md#TEST-00524) · [TEST-00525](nachweismatrix.md#TEST-00525) · [TEST-00528](nachweismatrix.md#TEST-00528) · [TEST-00522](nachweismatrix.md#TEST-00522)

<a id="TEST-00524"></a>

### TEST-00524 · test_shadow.py

direkt · [`test_anchor_uses_completed_hours_before_and_after_hour_rollover`](../../../tests/test_shadow.py#L131)

Während der laufenden Stunde bleibt die Basis an der letzten abgeschlossenen Stunde verankert. Erst der Stundenwechsel übernimmt die neu abgeschlossene Stunde.

Prüfbezug · [REQ-PLN-0005](gesamt.md#REQ-PLN-0005)

Verwandt · [TEST-00523](nachweismatrix.md#TEST-00523)

<a id="TEST-00525"></a>

### TEST-00525 · test_shadow.py

direkt · [`test_open_unknown_window_or_active_heat_suppresses_shadow_at_both_snapshots`](../../../tests/test_shadow.py#L145)

Gesperrt bei offenem oder unklarem Fenster und bei eigener Heizanforderung. Nach kurzer Störung mit geschlossenem Kontakt an beiden Rändern wird der Vergleich wieder möglich.

Prüfbezug · [REQ-PLN-0005](gesamt.md#REQ-PLN-0005)

Verwandt · [TEST-00526](nachweismatrix.md#TEST-00526) · [TEST-00529](nachweismatrix.md#TEST-00529) · [TEST-00523](nachweismatrix.md#TEST-00523)

<a id="TEST-00526"></a>

### TEST-00526 · test_shadow.py

direkt · [`test_missing_command_history_suppresses_shadow_even_with_temperature_forecast`](../../../tests/test_shadow.py#L160)

Ein Ausfall von 31 Minuten bei Pumpe oder Ventil sperrt die Szenarien. Die Temperaturprognose bleibt verfügbar.

Prüfbezug · [REQ-PLN-0005](gesamt.md#REQ-PLN-0005)

Verwandt · [TEST-00527](nachweismatrix.md#TEST-00527) · [TEST-00525](nachweismatrix.md#TEST-00525)

<a id="TEST-00527"></a>

### TEST-00527 · test_shadow.py

direkt · [`test_unbound_transit_path_does_not_make_an_optimistic_shadow`](../../../tests/test_shadow.py#L173)

Ein unbeobachteter Durchgangskreis oder ein 33-minütiger Ausfall eines erforderlichen Parallelbefehls sperrt den Vergleich bei verfügbarer Temperaturprognose.

Prüfbezug · [REQ-PLN-0005](gesamt.md#REQ-PLN-0005)

Verwandt · [TEST-00526](nachweismatrix.md#TEST-00526)

<a id="TEST-00528"></a>

### TEST-00528 · test_heating_panel.mjs

direkt · [`OBSERVE compares independent passive valve-group pulses on a narrow screen`](../../../tests/test_heating_panel.mjs#L1314)

Bei 320 px öffnet der deutsche Vergleich per Tastatur. Die Zone zeigt den Modellstart in Ortszeit, fünf Basistemperaturen und pro Ventilgruppe die Kreisschlüssel, Trainingsheiztage und vier separate 100-%-Impulse mit fünf Stundenmitteln. Mehrtemperatur und verfügbare Raumtemperatur werden mit Einheiten gezeigt. Andere Zonen behalten ihren Aufklappzustand. Beim Aufklappen werden keine WebSocket-Nachrichten gesendet.

Prüfbezug · [REQ-PLN-0005](gesamt.md#REQ-PLN-0005)

Verwandt · [TEST-00529](nachweismatrix.md#TEST-00529) · [TEST-00523](nachweismatrix.md#TEST-00523)

<a id="TEST-00529"></a>

### TEST-00529 · test_heating_panel.mjs

direkt · [`OBSERVE distinguishes unavailable passive pulse comparisons from old profiles`](../../../tests/test_heating_panel.mjs#L1384)

Der englische Vergleich zeigt bei offenem Fenster und bei fehlenden Messwerten, dass das Modell derzeit keine Vergleichswerte liefert. Bei einem älteren Profil ohne das Vergleichsfeld erscheint kein zusätzlicher Abschnitt.

Prüfbezug · [REQ-PLN-0005](gesamt.md#REQ-PLN-0005)

Verwandt · [TEST-00528](nachweismatrix.md#TEST-00528) · [TEST-00525](nachweismatrix.md#TEST-00525)

<a id="TEST-00530"></a>

### TEST-00530 · test_shadow_schedule.py

direkt · [`test_shadow_schedule_normalizes_and_preserves_a_daily_comfort_band`](../../../tests/test_shadow_schedule.py#L24)

Ein täglich wiederholtes Komfortband, einschließlich einer einzelnen ganztägigen Periode, ist verlustfrei und ohne zusätzliche Signalbindungen konfigurierbar. Ein leeres Maximum bleibt erhalten.

Prüfbezug · [REQ-PLN-0006](gesamt.md#REQ-PLN-0006) · [REQ-PLN-0042](gesamt.md#REQ-PLN-0042)

Verwandt · [TEST-00531](nachweismatrix.md#TEST-00531)

<a id="TEST-00531"></a>

### TEST-00531 · test_shadow_schedule.py

direkt · [`test_shadow_schedule_rejects_invalid_timezones_and_periods`](../../../tests/test_shadow_schedule.py#L37)

Die Validierung weist ungültige Zeitzonenschlüssel, inkonsistente Perioden und nicht zulässige Komfortwerte ab. Die Karenz muss in die jeweilige Periode passen, auch über Mitternacht.

Prüfbezug · [REQ-PLN-0006](gesamt.md#REQ-PLN-0006)

Verwandt · [TEST-00530](nachweismatrix.md#TEST-00530) · [TEST-00532](nachweismatrix.md#TEST-00532)

<a id="TEST-00532"></a>

### TEST-00532 · test_shadow_schedule.py

direkt · [`test_shadow_schedule_requires_an_explicit_complete_object`](../../../tests/test_shadow_schedule.py#L62)

Ein gesetzter SHADOW-Zeitplan benötigt ein vollständiges Objekt mit Zeitzone und Perioden.

Prüfbezug · [REQ-PLN-0006](gesamt.md#REQ-PLN-0006)

Verwandt · [TEST-00531](nachweismatrix.md#TEST-00531)

<a id="TEST-00533"></a>

### TEST-00533 · test_shadow_schedule.py

direkt · [`test_shadow_schedule_is_opt_in_and_only_computed_during_report`](../../../tests/test_shadow_schedule.py#L75)

Der konfigurierte Zeitplan erscheint erst im Abruf und verwendet dieselbe passive Temperaturbasis wie SHADOW sowie den Drei-Stunden-Lüftungshinweis. Revision, Ausgabe und Datenbankinhalt des Prognosejournals bleiben unverändert.

Prüfbezug · [REQ-PLN-0006](gesamt.md#REQ-PLN-0006)

Verwandt · [TEST-00534](nachweismatrix.md#TEST-00534) · [TEST-00535](nachweismatrix.md#TEST-00535)

<a id="TEST-00534"></a>

### TEST-00534 · test_shadow_schedule.py

direkt · [`test_shadow_schedule_stays_empty_when_impulse_scenarios_are_blocked`](../../../tests/test_shadow_schedule.py#L116)

Offenes oder unbekanntes Fenster, aktive Heizung und lückenhafte Ventilhistorie verhindern die Berechnung des SHADOW-Zeitplans.

Prüfbezug · [REQ-PLN-0006](gesamt.md#REQ-PLN-0006)

Verwandt · [TEST-00533](nachweismatrix.md#TEST-00533) · [TEST-00536](nachweismatrix.md#TEST-00536)

<a id="TEST-00535"></a>

### TEST-00535 · test_heating_panel.mjs

direkt · [`OBSERVE shows the 24-hour passive SHADOW heating plan on a narrow screen`](../../../tests/test_heating_panel.mjs#L1424)

Bei 320 px öffnet der deutsche Heizplan per Tastatur. Modellstart und Heizintervalle stehen in der Profilzeitzone, einschließlich des UTC-Versatzes am Wechsel der Sommerzeit. Alle 24 Stundenenden, drei Prognoseszenarien, Zielband, Nominalfälligkeit und Konfliktbeträge erscheinen mit Einheiten. Die Ansicht zeigt die bedingte CO₂-Öffnung samt Energie und weist auf die Grenzen für Lüftung und Nachlauf hin. Beim Aufklappen werden keine WebSocket-Nachrichten gesendet.

Prüfbezug · [REQ-PLN-0006](gesamt.md#REQ-PLN-0006)

Verwandt · [TEST-00536](nachweismatrix.md#TEST-00536) · [TEST-00533](nachweismatrix.md#TEST-00533)

<a id="TEST-00536"></a>

### TEST-00536 · test_heating_panel.mjs

direkt · [`OBSERVE distinguishes blocked and absent SHADOW heating plans and unquantified openings`](../../../tests/test_heating_panel.mjs#L1484)

Der englische Plan unterscheidet ein fehlendes Feld von der expliziten Sperre. Unbekannte, nicht quantifizierbare und unterschwellige Lüftung zeigt er ohne Energie oder Lüftungstemperatur. Bei erreichter CO₂-Schwelle zeigt er das bedingte Lüftungsszenario mit Temperatur und Energie. Ein leerer Plan zeigt ausdrücklich an, dass keine Heizintervalle modelliert wurden. Bei einer vom Browser nicht unterstützten Profilzeitzone zeigt die Karte alle Stunden sowie die gekennzeichnete UTC-Zeitbasis. Positive Konflikte unter 0,005 K bleiben durch eine lokalisierte Kleiner-als-Angabe von Null unterscheidbar.

Prüfbezug · [REQ-PLN-0006](gesamt.md#REQ-PLN-0006)

Verwandt · [TEST-00535](nachweismatrix.md#TEST-00535) · [TEST-00534](nachweismatrix.md#TEST-00534)

<a id="TEST-00537"></a>

### TEST-00537 · test_room_heat_plan.py

direkt · [`test_plan_preserves_five_means_and_interpolates_only_between_them`](../../../tests/test_room_heat_plan.py#L25)

Fünf Stützwerte und die stückweise linearen Zwischenwerte ergeben 24 Stunden. Nicht endliche Basis und veralteter Start liefern keinen Plan.

Prüfbezug · [REQ-PLN-0006](gesamt.md#REQ-PLN-0006)

Verwandt · [TEST-00538](nachweismatrix.md#TEST-00538)

<a id="TEST-00538"></a>

### TEST-00538 · test_room_heat_plan.py

direkt · [`test_preheat_and_nominal_deadline_including_midnight`](../../../tests/test_room_heat_plan.py#L32)

Vorheizen erreicht das Minimum zum Periodenwechsel und das Nominalziel nach der Frist. Ohne Verstärkung sind beide Lücken getrennt sichtbar.

Prüfbezug · [REQ-PLN-0006](gesamt.md#REQ-PLN-0006)

Verwandt · [TEST-00537](nachweismatrix.md#TEST-00537) · [TEST-00539](nachweismatrix.md#TEST-00539) · [TEST-00543](nachweismatrix.md#TEST-00543)

<a id="TEST-00539"></a>

### TEST-00539 · test_room_heat_plan.py

direkt · [`test_tail_prevents_preheating_and_existing_excess_cannot_grow`](../../../tests/test_room_heat_plan.py#L48)

Spätere Maximalgrenzen verhindern frühe Wärmebeiträge. Bereits zu hohe Basistemperaturen bleiben als Konflikt ausgewiesen.

Prüfbezug · [REQ-PLN-0006](gesamt.md#REQ-PLN-0006)

Verwandt · [TEST-00538](nachweismatrix.md#TEST-00538) · [TEST-00540](nachweismatrix.md#TEST-00540)

<a id="TEST-00540"></a>

### TEST-00540 · test_room_heat_plan.py

direkt · [`test_quarter_slots_and_full_tail_agree_with_integrated_plan`](../../../tests/test_room_heat_plan.py#L59)

Zeitfenster beginnen erst ab dem nächsten freien Viertelstundenblock. Die Faltung der zusammengefassten Intervalle ergibt alle 24 Stundenwerte unabhängig von der Gruppenreihenfolge.

Prüfbezug · [REQ-PLN-0006](gesamt.md#REQ-PLN-0006)

Verwandt · [TEST-00539](nachweismatrix.md#TEST-00539) · [TEST-00541](nachweismatrix.md#TEST-00541)

<a id="TEST-00541"></a>

### TEST-00541 · test_room_heat_plan.py

direkt · [`test_one_opening_recovery_and_dry_maximum`](../../../tests/test_room_heat_plan.py#L79)

Sofortige oder erwartete Öffnung sperrt überlappende Blöcke. Abfall, Erholung und Nachlauf gehen einmal ein. Auch ohne Öffnung gilt das Maximum.

Prüfbezug · [REQ-PLN-0006](gesamt.md#REQ-PLN-0006)

Verwandt · [TEST-00542](nachweismatrix.md#TEST-00542) · [TEST-00540](nachweismatrix.md#TEST-00540)

<a id="TEST-00542"></a>

### TEST-00542 · test_room_heat_plan.py

direkt · [`test_missing_air_observations_and_unusable_dip_are_explicit`](../../../tests/test_room_heat_plan.py#L99)

Fehlende Daten und unbekannter Temperaturabfall bleiben erkennbar. Die bekannte Öffnungsdauer und Luftwärme bleiben nutzbar.

Prüfbezug · [REQ-PLN-0006](gesamt.md#REQ-PLN-0006)

Verwandt · [TEST-00541](nachweismatrix.md#TEST-00541)

<a id="TEST-00543"></a>

### TEST-00543 · test_room_heat_plan.py

direkt · [`test_wall_clock_dst_uses_24_distinct_utc_ends`](../../../tests/test_room_heat_plan.py#L110)

Beim Vor- und Zurückstellen der Uhr folgen die Zielbänder der Ortszeit bei 24 unterschiedlichen UTC-Zeitpunkten.

Prüfbezug · [REQ-PLN-0006](gesamt.md#REQ-PLN-0006)

Verwandt · [TEST-00538](nachweismatrix.md#TEST-00538)

<a id="TEST-00544"></a>

### TEST-00544 · test_joint_profile.py

direkt · [`test_joint_limits_normalize_without_new_signal_bindings`](../../../tests/test_joint_profile.py#L17)

Die beiden optionalen Grenzen werden einschließlich leerer Konfiguration und gültiger Randwerte idempotent normalisiert. Der Signalbedarf ist gleich.

Prüfbezug · [REQ-PLN-0007](gesamt.md#REQ-PLN-0007)

Verwandt · [TEST-00545](nachweismatrix.md#TEST-00545)

<a id="TEST-00545"></a>

### TEST-00545 · test_joint_profile.py

direkt · [`test_joint_rejects_invalid_limit_values`](../../../tests/test_joint_profile.py#L35)

Unzulässige Objekte, unbekannte Felder sowie falsche, nicht positive oder nicht endliche Grenzen werden abgewiesen. Die Gruppenzahl ist höchstens 32.

Prüfbezug · [REQ-PLN-0007](gesamt.md#REQ-PLN-0007)

Verwandt · [TEST-00544](nachweismatrix.md#TEST-00544) · [TEST-00546](nachweismatrix.md#TEST-00546)

<a id="TEST-00546"></a>

### TEST-00546 · test_joint_profile.py

direkt · [`test_joint_requires_schedules_and_exclusive_valve_ownership`](../../../tests/test_joint_profile.py#L48)

Jede Zone benötigt einen SHADOW-Komfortzeitplan. Ein Ventil kann nur einer Zone gehören, Transitstrecken bleiben zulässig.

Prüfbezug · [REQ-PLN-0007](gesamt.md#REQ-PLN-0007)

Verwandt · [TEST-00545](nachweismatrix.md#TEST-00545)

<a id="TEST-00547"></a>

### TEST-00547 · test_joint_profile.py

direkt · [`test_joint_is_opt_in_report_only_without_extra_reads_or_journal_changes`](../../../tests/test_joint_profile.py#L70)

Die gemeinsame Vorschau wird erst im aktivierten Bericht mit UTC-Stundenanker berechnet. Messabfragen, Prognoserevision und Journal bleiben bei geänderten Grenzen gleich.

Prüfbezug · [REQ-PLN-0007](gesamt.md#REQ-PLN-0007)

Verwandt · [TEST-00548](nachweismatrix.md#TEST-00548) · [TEST-00551](nachweismatrix.md#TEST-00551)

<a id="TEST-00548"></a>

### TEST-00548 · test_joint_profile.py

direkt · [`test_joint_stays_empty_when_a_zone_plan_is_missing`](../../../tests/test_joint_profile.py#L120)

Ist ein Zonenplan gesperrt, bleibt auch die gemeinsame Vorschau leer.

Prüfbezug · [REQ-PLN-0007](gesamt.md#REQ-PLN-0007)

Verwandt · [TEST-00547](nachweismatrix.md#TEST-00547) · [TEST-00549](nachweismatrix.md#TEST-00549) · [TEST-00552](nachweismatrix.md#TEST-00552)

<a id="TEST-00549"></a>

### TEST-00549 · test_joint_profile.py

direkt · [`test_joint_blocks_pump_activity_even_with_idle_zone_plans`](../../../tests/test_joint_profile.py#L136)

Pumpenaktivität mit Abschaltung genau an der Stundengrenze, an der Stundengrenze oder zwischen Stundengrenze und Abruf verhindert die gemeinsame Vorschau auch bei ruhenden Ventilen und gültigem Zonenplan.

Prüfbezug · [REQ-PLN-0007](gesamt.md#REQ-PLN-0007)

Verwandt · [TEST-00548](nachweismatrix.md#TEST-00548) · [TEST-00550](nachweismatrix.md#TEST-00550)

<a id="TEST-00550"></a>

### TEST-00550 · test_joint_profile.py

direkt · [`test_joint_requires_continuous_known_pump_idle_from_hour_boundary`](../../../tests/test_joint_profile.py#L162)

Nur lückenlos bekannter Pumpenstillstand ab der Stundengrenze lässt die gemeinsame Vorschau zu. Unbekannte Zustände oder fehlende Abdeckung am Stundenanker oder im anschließenden Intervall sperren sie.

Prüfbezug · [REQ-PLN-0007](gesamt.md#REQ-PLN-0007)

Verwandt · [TEST-00549](nachweismatrix.md#TEST-00549)

<a id="TEST-00551"></a>

### TEST-00551 · test_heating_panel.mjs

direkt · [`OBSERVE shows the passive joint SHADOW plan above individual plans at 320 pixels`](../../../tests/test_heating_panel.mjs#L1569)

Die deutsche Karte zeigt bei 320 px den per Tastatur aufklappbaren Gesamtplan vor den Zonen und kennzeichnet Einzelpläne als unabhängige Alternative. Die Übersicht zeigt Pumpenlaufzeit, Vergleich mit der Vereinigung unkoordinierter Einzelpläne, Starts, parallele Laufzeit, geschätzte Durchflüsse und Volumen sowie gesetzte Grenzen und ausgeschlossene Gruppen. Die Übersicht zeigt bekannte und unbekannte Referenzdurchflüsse je Ventilgruppe. Der Gruppenname steht für alle gemeinsam geschalteten Abgänge. Die eingestellte Durchflussgrenze und alle Durchflüsse erscheinen mit derselben Genauigkeit. Kleine positive Volumina erscheinen mit einer Kleiner-als-Angabe. Modellstart, Intervallgrenzen beim Sommerzeitwechsel und Zeitpunkt des stärksten Nachlaufs erscheinen in der Kartenzeitzone. Die Zonenwerte enthalten Heizdauer, kumulierte Defizite, Nachlauf und maximale Überschreitung einschließlich Basis. Das Öffnen löst keine WebSocket-Nachricht aus.

Prüfbezug · [REQ-PLN-0007](gesamt.md#REQ-PLN-0007)

Verwandt · [TEST-00552](nachweismatrix.md#TEST-00552) · [TEST-00547](nachweismatrix.md#TEST-00547)

<a id="TEST-00552"></a>

### TEST-00552 · test_heating_panel.mjs

direkt · [`OBSERVE distinguishes absent, blocked and unknown-flow joint SHADOW plans`](../../../tests/test_heating_panel.mjs#L1653)

Die englische Karte unterscheidet ein fehlendes Feld von der expliziten Sperre und nennt alle Einzelpläne sowie die seit Stundenbeginn ruhende Pumpe als Voraussetzungen. Bei 320 px kennzeichnet die Karte unbekannte Spitzen- und Intervalldurchflüsse sowie unbekanntes Volumen. Ungesetzte Grenzen sind davon unterscheidbar. Kleine positive Durchflüsse erscheinen ohne Durchflussgrenze mit einer Kleiner-als-Angabe. Bei fehlendem Feld entfällt die Übersicht der Referenzdurchflüsse je Gruppe. Ein Einzelplan wird als unabhängige Alternative ausgewiesen.

Prüfbezug · [REQ-PLN-0007](gesamt.md#REQ-PLN-0007)

Verwandt · [TEST-00551](nachweismatrix.md#TEST-00551) · [TEST-00548](nachweismatrix.md#TEST-00548)

<a id="TEST-00553"></a>

### TEST-00553 · test_room_joint_plan.py

direkt · [`test_one_pump_two_groups_three_branches`](../../../tests/test_room_joint_plan.py#L36)

Drei Abgänge bilden zwei Gruppen. Das exakte Summenlimit ist zulässig. Volumen und Pumpenzeit berücksichtigen die gemeinsame Belegung.

Prüfbezug · [REQ-PLN-0007](gesamt.md#REQ-PLN-0007)

Verwandt · [TEST-00554](nachweismatrix.md#TEST-00554) · [TEST-00555](nachweismatrix.md#TEST-00555)

<a id="TEST-00554"></a>

### TEST-00554 · test_room_joint_plan.py

direkt · [`test_shared_limits_and_starts_across_group_changes`](../../../tests/test_room_joint_plan.py#L49)

Ein Gruppenlimit oder ein unterschrittenes Summenbudget verhindert die parallele Belegung. Gruppenwechsel ohne Pause sind kein neuer Pumpenstart.

Prüfbezug · [REQ-PLN-0007](gesamt.md#REQ-PLN-0007)

Verwandt · [TEST-00553](nachweismatrix.md#TEST-00553) · [TEST-00558](nachweismatrix.md#TEST-00558)

<a id="TEST-00555"></a>

### TEST-00555 · test_room_joint_plan.py

direkt · [`test_unknown_branch_not_treated_as_zero_or_given_a_default`](../../../tests/test_room_joint_plan.py#L63)

Eine fehlende Teilreferenz lässt Gruppenstrom und Tagesvolumen unbekannt. Nur mit Durchflusslimit ist diese Gruppe ausgeschlossen.

Prüfbezug · [REQ-PLN-0007](gesamt.md#REQ-PLN-0007)

Verwandt · [TEST-00553](nachweismatrix.md#TEST-00553)

<a id="TEST-00556"></a>

### TEST-00556 · test_room_joint_plan.py

direkt · [`test_second_day_upper_limit_prevents_late_pulses`](../../../tests/test_room_joint_plan.py#L77)

Eine wiederkehrende Obergrenze am Folgetag sperrt späte Impulse. Ein bereits zu hoher Basiswert wird separat ausgewiesen.

Prüfbezug · [REQ-PLN-0007](gesamt.md#REQ-PLN-0007)

Verwandt · [TEST-00557](nachweismatrix.md#TEST-00557)

<a id="TEST-00557"></a>

### TEST-00557 · test_room_joint_plan.py

direkt · [`test_full_tail_matches_interval_integral_and_respects_opening`](../../../tests/test_room_joint_plan.py#L87)

Die Faltung aller Intervalle bestätigt 48 zusätzliche Stundenwerte und die Nachlaufspitze. Verstrichene und von Lüftung belegte Blöcke bleiben frei.

Prüfbezug · [REQ-PLN-0007](gesamt.md#REQ-PLN-0007)

Verwandt · [TEST-00556](nachweismatrix.md#TEST-00556)

<a id="TEST-00558"></a>

### TEST-00558 · test_room_joint_plan.py

direkt · [`test_bundling_improves_union_without_increasing_gaps_or_starts`](../../../tests/test_room_joint_plan.py#L108)

Das Bündeln verkürzt im Beispiel die gemeinsame Zeit ohne weitere Starts oder höhere Zieldefizite. Die Reihenfolge der Zonen ist unerheblich.

Prüfbezug · [REQ-PLN-0007](gesamt.md#REQ-PLN-0007)

Verwandt · [TEST-00554](nachweismatrix.md#TEST-00554) · [TEST-00559](nachweismatrix.md#TEST-00559)

<a id="TEST-00559"></a>

### TEST-00559 · test_room_joint_plan.py

direkt · [`test_joint_requires_one_common_time_reference`](../../../tests/test_room_joint_plan.py#L123)

Abgelaufener Planungszeitraum, fehlende Zone oder abweichender Stundenanker sperren die gemeinsame Vorschau.

Prüfbezug · [REQ-PLN-0007](gesamt.md#REQ-PLN-0007)

Verwandt · [TEST-00558](nachweismatrix.md#TEST-00558)

<a id="TEST-00560"></a>

### TEST-00560 · test_rolling_weather.py

direkt · [`test_hourly_weather_selects_exact_targets_known_at_report`](../../../tests/test_rolling_weather.py#L34)

Die Auswahl umfasst nur exakte UTC-Stunden 1 bis 24. Sie verwendet die zum Abrufzeitpunkt bekannte Fassung der gebundenen beobachteten Quelle und rechnet Fahrenheit in Celsius um.

Prüfbezug · [REQ-PLN-0008](gesamt.md#REQ-PLN-0008)

Verwandt · [TEST-00562](nachweismatrix.md#TEST-00562) · [TEST-00564](nachweismatrix.md#TEST-00564)

<a id="TEST-00561"></a>

### TEST-00561 · test_rolling_weather.py

direkt · [`test_hourly_weather_requires_one_active_observed_local_binding`](../../../tests/test_rolling_weather.py#L56)

Kein oder mehr als ein aktives beobachtetes Wetter-Signal der lokalen Quelle ergibt keine Wetterwerte. Inaktive, fremde, synthetische und andersartige Bindungen sind für die Auswahl ohne Einfluss.

Prüfbezug · [REQ-PLN-0008](gesamt.md#REQ-PLN-0008)

Verwandt · [TEST-00563](nachweismatrix.md#TEST-00563)

<a id="TEST-00562"></a>

### TEST-00562 · test_rolling_weather.py

direkt · [`test_hourly_weather_omits_ambiguous_and_invalid_points`](../../../tests/test_rolling_weather.py#L74)

Zeitgleiche widersprüchliche Fassungen, ungeeignete Einheiten sowie ungültige, nicht endliche und unplausible Werte ergeben Lücken. Ein gültiger späterer Stundenwert bleibt verwendbar.

Prüfbezug · [REQ-PLN-0008](gesamt.md#REQ-PLN-0008)

Verwandt · [TEST-00560](nachweismatrix.md#TEST-00560)

<a id="TEST-00563"></a>

### TEST-00563 · test_rolling_weather.py

direkt · [`test_hourly_weather_tolerates_unavailable_archive_without_recreating_it`](../../../tests/test_rolling_weather.py#L85)

Ein fehlendes Wetterarchiv liefert keine Wetterwerte. Der Bericht erstellt beim Lesen keine neue Archivdatei.

Prüfbezug · [REQ-PLN-0008](gesamt.md#REQ-PLN-0008)

Verwandt · [TEST-00561](nachweismatrix.md#TEST-00561)

<a id="TEST-00564"></a>

### TEST-00564 · test_rolling_weather.py

direkt · [`test_live_room_forecast_passes_archived_ha_weather_to_existing_executor`](../../../tests/test_rolling_weather.py#L94)

Der OBSERVE-Raumprognosebericht erhält den archivierten Wetterwert aus dem bestehenden Forecast-Abonnement im Ausführungsthread. Der Berichtsabruf löst keinen weiteren Wetterabruf aus.

Prüfbezug · [REQ-PLN-0008](gesamt.md#REQ-PLN-0008)

Verwandt · [TEST-00560](nachweismatrix.md#TEST-00560) · [TEST-00571](nachweismatrix.md#TEST-00571)

<a id="TEST-00565"></a>

### TEST-00565 · test_heating_panel.mjs

direkt · [`OBSERVE shows passive rolling updates with requested state and modelled alternatives at 320 pixels`](../../../tests/test_heating_panel.mjs#L1710)

Die deutsche Karte zeigt bei 320 px die mit der Tastatur getrennt aufklappbare fortlaufende Neuplanung vor dem bisherigen Gesamtplan für eine ruhende Pumpe. Sie zeigt Berechnungszeit und Beginn des nächsten vollständigen Viertelstundenblocks in Kartenzeitzone, Pumpenanforderung, modellierte Laufblöcke einschließlich möglicher Fortsetzung, fehlende Wetter-Zielstunden mit Ersatzannahme, den Vergleich zu unkoordinierten aktualisierten Alternativen und die gemeinsame Durchflussschätzung. Je Zone zeigt sie angeforderte sowie im nächsten vollständigen Viertelstundenblock modellierte Gruppen, Fensterzustand, erwartete Lüftung, gespeicherte Bodenwärme und den vorzeichenbehafteten Wettereinfluss auf Stunde 24. Die Karte nennt die nach Stunde 24 konstanten Größen und die bis Stunde 48 fortwirkende Wärme. Bei offenem Fenster kennzeichnet sie die Zone als pausiert. Das Aufklappen benötigt keine WebSocket-Nachricht und der offene Zustand bleibt bei erneuter Darstellung erhalten.

Prüfbezug · [REQ-PLN-0008](gesamt.md#REQ-PLN-0008)

Verwandt · [TEST-00566](nachweismatrix.md#TEST-00566)

<a id="TEST-00566"></a>

### TEST-00566 · test_heating_panel.mjs

direkt · [`OBSERVE distinguishes absent and blocked rolling plans and shows full archived weather coverage in English`](../../../tests/test_heating_panel.mjs#L1786)

Die englische Karte unterscheidet bei 320 px ein fehlendes Feld von der expliziten Sperre wegen Datenlücken. Sie zeigt bei voller Wetterabdeckung die Stundenanzahl, im Beispiel keine Pumpenanforderung, einen modellierten Laufblock, ein geschlossenes Fenster, keine angeforderte Ventilgruppe, eine nicht quantifizierte CO₂-bedingte Öffnung und den Wettereinfluss auf Stunde 24. Die Karte nennt die nach Stunde 24 konstanten Größen und die bis Stunde 48 fortwirkende Wärme. Bei voller Abdeckung entfallen Wetterlückenliste und Hinweis auf die Wetter-Ersatzannahme. Die englische Karte zeigt nach Abschalten die frühere Wärme und negative Referenzdifferenz, blendet leere Gruppen aus und gibt Namen als Text aus. Bei aktivierter Speicherschätzung erscheinen Startzeit, Rohabstand, geschätzte Wärme, Vorwärme und vorzeichenrichtige Restdifferenz. Fehlende Schätzungen erscheinen ohne Ersatzwerte. Die Karte unterscheidet festen und vorläufig gelernten Kaltwert, Anzahl, Zeitpunkt und gegebenenfalls die Teilmenge mit kurzen belegten Signalausfällen. Die englische Karte zeigt Besuch, Dauer beider Aktivitätsfenster und die fünf vorzeichenrichtigen Korrekturen. Die englische Anzeige trennt ein offenes gemeinsames Ereignis ohne Temperaturbeleg von einer Korrektur.

Prüfbezug · [REQ-PLN-0008](gesamt.md#REQ-PLN-0008) · [REQ-PLN-0016](gesamt.md#REQ-PLN-0016) · [REQ-PLN-0017](gesamt.md#REQ-PLN-0017) · [REQ-PLN-0018](gesamt.md#REQ-PLN-0018) · [REQ-PLN-0019](gesamt.md#REQ-PLN-0019) · [REQ-PLN-0020](gesamt.md#REQ-PLN-0020)

Verwandt · [TEST-00565](nachweismatrix.md#TEST-00565)

<a id="TEST-00567"></a>

### TEST-00567 · test_room_rolling.py

direkt · [`test_rolling_is_boolean_opt_in_and_does_not_change_forecast_revision_or_journal`](../../../tests/test_room_rolling.py#L27)

Nur boolesches Opt-in aktiviert die Neuplanung. Journal, reguläre Revision und bisheriger Ruhezustandsvergleich bleiben bei laufender Anforderung erhalten.

Prüfbezug · [REQ-PLN-0008](gesamt.md#REQ-PLN-0008)

Verwandt · [TEST-00568](nachweismatrix.md#TEST-00568)

<a id="TEST-00568"></a>

### TEST-00568 · test_room_rolling.py

direkt · [`test_elapsed_overlap_stops_at_observation_and_never_credits_an_old_plan`](../../../tests/test_room_rolling.py#L44)

Unterbrochene Heizanforderungen und Teillast wirken genau einmal bis zum Abruf. Die nächsten Blöcke liegen ab dem aufgerundeten Viertelstundenbeginn.

Prüfbezug · [REQ-PLN-0008](gesamt.md#REQ-PLN-0008)

Verwandt · [TEST-00567](nachweismatrix.md#TEST-00567) · [TEST-00570](nachweismatrix.md#TEST-00570) · [TEST-00574](nachweismatrix.md#TEST-00574)

<a id="TEST-00569"></a>

### TEST-00569 · test_room_rolling.py

direkt · [`test_current_window_suspends_only_affected_zone_and_recovers_after_closure`](../../../tests/test_room_rolling.py#L64)

Ein geöffnetes Fenster sperrt die Planung trotz laufender Anforderung. Die nächste Auswertung nach Schließung berücksichtigt den gemessenen Abfall und die Erholung.

Prüfbezug · [REQ-PLN-0008](gesamt.md#REQ-PLN-0008)

Verwandt · [TEST-00572](nachweismatrix.md#TEST-00572) · [TEST-00573](nachweismatrix.md#TEST-00573)

<a id="TEST-00570"></a>

### TEST-00570 · test_room_rolling.py

direkt · [`test_rolling_blocks_missing_evidence_and_unobserved_intermediate_segments`](../../../tests/test_room_rolling.py#L80)

Während eines Ausfalls bleibt die Neuplanung gesperrt. Zwei Minuten bis zur gleichen Rückmeldung erlauben die gekennzeichnete Schätzung. 31 Minuten bleiben ungefüllt und sperren bei Pumpe, Ventil und Kontakt. Ein frischer Raumwert genügt wieder in der laufenden Stunde.

Prüfbezug · [REQ-PLN-0008](gesamt.md#REQ-PLN-0008) · [REQ-PLN-0014](gesamt.md#REQ-PLN-0014)

Verwandt · [TEST-00568](nachweismatrix.md#TEST-00568) · [TEST-00613](nachweismatrix.md#TEST-00613)

<a id="TEST-00571"></a>

### TEST-00571 · test_room_rolling.py

direkt · [`test_sparse_weather_combines_only_known_hours_with_existing_slab_response`](../../../tests/test_room_rolling.py#L104)

Zwei vorhandene Wetterstunden beeinflussen die erwarteten Stundenmittel anteilig. Der bereits modellierte Bodeninhalt wirkt einmal, bei Wetterausfall bleibt die Basis erhalten.

Prüfbezug · [REQ-PLN-0008](gesamt.md#REQ-PLN-0008)

Verwandt · [TEST-00564](nachweismatrix.md#TEST-00564)

<a id="TEST-00572"></a>

### TEST-00572 · test_room_rolling.py

direkt · [`test_parallel_replan_honors_contact_forecast_and_shared_limits_together`](../../../tests/test_room_rolling.py#L130)

Drei Zonen mit offener, angekündigter und unbekannter Lüftung teilen das Gruppenlimit. Eine fehlende Zone sperrt den Vergleich.

Prüfbezug · [REQ-PLN-0008](gesamt.md#REQ-PLN-0008)

Verwandt · [TEST-00569](nachweismatrix.md#TEST-00569)

<a id="TEST-00573"></a>

### TEST-00573 · test_room_rolling.py

direkt · [`test_opening_across_hour_boundary_has_no_second_dip`](../../../tests/test_room_rolling.py#L155)

Ein über die Ankerstunde reichendes Lüften senkt die berechnete Temperatur während und nach der Öffnung nur einmal von 20 auf 18 °C.

Prüfbezug · [REQ-PLN-0008](gesamt.md#REQ-PLN-0008)

Verwandt · [TEST-00569](nachweismatrix.md#TEST-00569)

<a id="TEST-00574"></a>

### TEST-00574 · test_room_rolling.py

direkt · [`test_overflow_in_elapsed_contributions_blocks_only_comparison`](../../../tests/test_room_rolling.py#L172)

Ein arithmetischer Überlauf durch extreme Verstärkungen sperrt den optionalen Vergleich.

Prüfbezug · [REQ-PLN-0008](gesamt.md#REQ-PLN-0008)

Verwandt · [TEST-00568](nachweismatrix.md#TEST-00568)

<a id="TEST-00575"></a>

### TEST-00575 · test_stable_profile.py

direkt · [`test_stability_normalizes_only_by_explicit_rolling_opt_in`](../../../tests/test_stable_profile.py#L30)

Stabilisierung setzt eine ausdrücklich aktivierte fortlaufende Neuplanung voraus. Gültige Randwerte sind idempotent normalisierbar, ohne den Signalbedarf zu ändern. Die optionale Lüftungsfrist wird übernommen.

Prüfbezug · [REQ-PLN-0009](gesamt.md#REQ-PLN-0009) · [REQ-PLN-0010](gesamt.md#REQ-PLN-0010)

Verwandt · [TEST-00576](nachweismatrix.md#TEST-00576)

<a id="TEST-00576"></a>

### TEST-00576 · test_stable_profile.py

direkt · [`test_stability_requires_five_exact_bounded_parameters`](../../../tests/test_stable_profile.py#L57)

Genau fünf Parameter sind Pflicht. Mindestlauf und Mindestpause erlauben nur ganze 15-Minuten-Schritte von 15 bis 120 Minuten, Stellzeiten ganze Minuten von 1 bis 15 und die Schalttoleranz Zahlen von 0 bis 1 K. Ungültige Lüftungsfristen werden verworfen.

Prüfbezug · [REQ-PLN-0009](gesamt.md#REQ-PLN-0009) · [REQ-PLN-0010](gesamt.md#REQ-PLN-0010)

Verwandt · [TEST-00575](nachweismatrix.md#TEST-00575)

<a id="TEST-00577"></a>

### TEST-00577 · test_stable_profile.py

direkt · [`test_stability_adds_exact_utc_command_spans_to_existing_read`](../../../tests/test_stable_profile.py#L80)

Der Solver erhält zwölf Stunden zeitlich exakt beschnittene, normierte Ventil- und Pumpenbefehle in UTC, den vorherigen Vorschlag und die Referenz. Journalabfragen, Journalinhalt, ausgegebene Prognosen und Referenzbericht bleiben unverändert.

Prüfbezug · [REQ-PLN-0009](gesamt.md#REQ-PLN-0009)

Verwandt · [TEST-00578](nachweismatrix.md#TEST-00578)

<a id="TEST-00578"></a>

### TEST-00578 · test_stable_profile.py

direkt · [`test_stability_replans_from_observed_window_with_previous_report`](../../../tests/test_stable_profile.py#L146)

Der Solver berücksichtigt den zeitlich gültigen Vorplan, streicht aber bei einem neu beobachteten offenen Fenster die Vorschläge für die betroffene Heizgruppe. Das Journal bleibt unverändert.

Prüfbezug · [REQ-PLN-0009](gesamt.md#REQ-PLN-0009)

Verwandt · [TEST-00577](nachweismatrix.md#TEST-00577) · [TEST-00579](nachweismatrix.md#TEST-00579)

<a id="TEST-00579"></a>

### TEST-00579 · test_stable_profile.py

direkt · [`test_observer_passes_only_last_stable_report_in_ram`](../../../tests/test_stable_profile.py#L251)

Der Executor erhält nur eine vorhandene letzte Antwort. Datenlücke, Fehler, Profiländerung, Rücksetzung und Neustart verwerfen sie. Der interne Vorschlag ist vor Änderungen am zurückgegebenen Objekt geschützt. Journal und HA-Dienste werden durch den Vorschlag nicht verändert.

Prüfbezug · [REQ-PLN-0009](gesamt.md#REQ-PLN-0009)

Verwandt · [TEST-00578](nachweismatrix.md#TEST-00578) · [TEST-00587](nachweismatrix.md#TEST-00587)

<a id="TEST-00580"></a>

### TEST-00580 · test_heating_panel.mjs

direkt · [`OBSERVE compares the passive stabilised and rolling plans in German at 320 pixels`](../../../tests/test_heating_panel.mjs#L2031)

Die deutsche Karte zeigt bei 320 px die mit der Tastatur getrennt aufklappbare stabilisierte Neuplanung vor der freien fortlaufenden Neuplanung. Sie kennzeichnet das gemeinsame Öffnungs- und Schließverhalten als Annahme, zeigt Modellzeiten für Pumpe und Ventile, die Temperaturtoleranz, den früheren Vorschlag für denselben Viertelstundenblock und seine Änderung. Sie kennzeichnet aufgrund vorrangiger Grenzen vorzeitig unterbrochene Pumpen- und Ventilanforderungen, stellt Pumpenlaufzeit und modellierte Pumpen- und Ventilgruppenlaufblöcke beider Varianten dar und zeigt die modellierte effektive Öffnungszeit aller eigenen Ventile je Zone bei laufender Pumpe. Sie zeigt die Zwischenzeit bis zum nächsten vollen Viertelstundenblock und erklärt, dass deren Wärme, Ventilhübe und Laufzeiten bei unveränderten beobachteten Befehlen modelliert werden. Planintervalle und ausgewiesene Pumpenminuten beginnen mit dem ersten Block. Durchfluss und Volumen sind Befehlsrichtwerte ohne Ventilhub. Die Wärme- und Grenzprüfung berücksichtigt schließende Ventile. Die Ansicht zeigt keine Bedienelemente für Heizbefehle und löst beim Aufklappen keine WebSocket-Nachricht aus. Geöffnete Abschnitte bleiben bei erneuter Darstellung unabhängig geöffnet. Die Erholungsfrist zeigt offene und bestätigt geschlossene Fenster getrennt. Bei eingeschalteter Rücklaufauswertung zeigt sie Minimum, Wiederanstieg, Luftabstand, Spreizung, Dauer, geschätzte Wärme und signierte Referenzdifferenz. Bei aktivierter Speicherschätzung erscheinen Startzeit, Rohabstand, geschätzte Wärme, Vorwärme und vorzeichenrichtige Restdifferenz. Fehlende Schätzungen erscheinen ohne Ersatzwerte. Die Karte unterscheidet festen und vorläufig gelernten Kaltwert, Anzahl, Zeitpunkt und gegebenenfalls die Teilmenge mit kurzen belegten Signalausfällen. Die deutsche Karte unterscheidet Widerspruch und Lücke, zeigt Minuten und Abwesenheit an. Die deutsche Karte zeigt beteiligte Zonen, Überschneidung, Schließzeit, Restabsenkung und beide Korrekturen nur mit Ereignis. Der schmale Fahrplan zeigt Termine und Grenzabweichungen. Der Einzeltermin bleibt eine Vorschau. Der Fahrplan weist auf prognostizierte Konflikte mit Temperaturvorgaben hin. Die Lüftungsreserve zeigt bedingten und gewichteten Verlust sowie die Wahrscheinlichkeit geschlossener Fenster. Der Zeitverlauf zeigt alleinstehende Mindestgrenzen.

Prüfbezug · [REQ-PLN-0009](gesamt.md#REQ-PLN-0009) · [REQ-PLN-0010](gesamt.md#REQ-PLN-0010) · [REQ-PLN-0016](gesamt.md#REQ-PLN-0016) · [REQ-PLN-0017](gesamt.md#REQ-PLN-0017) · [REQ-PLN-0018](gesamt.md#REQ-PLN-0018) · [REQ-PLN-0019](gesamt.md#REQ-PLN-0019) · [REQ-PLN-0020](gesamt.md#REQ-PLN-0020) · [REQ-PLN-0042](gesamt.md#REQ-PLN-0042)

Verwandt · [TEST-00581](nachweismatrix.md#TEST-00581)

<a id="TEST-00581"></a>

### TEST-00581 · test_heating_panel.mjs

direkt · [`OBSERVE distinguishes absent, blocked and available stabilised plans in English at 320 pixels`](../../../tests/test_heating_panel.mjs#L2192)

Die englische Karte unterscheidet bei 320 px das fehlende Ergebnis von der expliziten Sperre und vom verfügbaren Vergleich. Bei verfügbarem Vorschlag ohne frühere Vergleichsbasis kennzeichnet sie das Fehlen des vorherigen Vorschlags für denselben Viertelstundenblock. Sie zeigt die Temperaturtoleranz und effektive Öffnungszeit mit englischer Zahlenformatierung. Der Vergleich bleibt als flüchtig, rein passiv und hydraulisch geschätzt gekennzeichnet. Die Zwischenzeit und ihre Modellannahmen erscheinen bei positiver Dauer, bei null Minuten entfallen beide. Die Durchfluss- und Volumenangaben beruhen auf Befehlen ohne Ventilhub, die Wärme- und Grenzprüfung berücksichtigt schließende Ventile. Bei erfüllter Mindestlaufzeit erscheint kein Unterbrechungshinweis. Bei einer erwarteten Lüftung bleibt der Zeitpunkt eine Schätzung. Fehlende Grundlagen erzeugen keine Frist. Die englische Ansicht unterscheidet Zustände des adaptiven Fahrplans.

Prüfbezug · [REQ-PLN-0009](gesamt.md#REQ-PLN-0009) · [REQ-PLN-0010](gesamt.md#REQ-PLN-0010) · [REQ-PLN-0042](gesamt.md#REQ-PLN-0042)

Verwandt · [TEST-00580](nachweismatrix.md#TEST-00580)

<a id="TEST-00582"></a>

### TEST-00582 · test_room_stability.py

direkt · [`test_common_valve_travel_reverses_and_includes_only_pumped_overlap`](../../../tests/test_room_stability.py#L35)

Gemeinsamer linearer Hub kehrt ab der Teilstellung um. Wärme wird nur bei gleichzeitiger Pumpenanforderung übertragen.

Prüfbezug · [REQ-PLN-0009](gesamt.md#REQ-PLN-0009)

Verwandt · [TEST-00583](nachweismatrix.md#TEST-00583)

<a id="TEST-00583"></a>

### TEST-00583 · test_room_stability.py

direkt · [`test_observed_travel_replaces_command_heat_instead_of_adding_to_it`](../../../tests/test_room_stability.py#L45)

Die stellungsabhängige Wärmewirkung der angebrochenen Stunde ersetzt den Befehlsanteil einmal. Die begonnene Laufzeit zählt mit.

Prüfbezug · [REQ-PLN-0009](gesamt.md#REQ-PLN-0009)

Verwandt · [TEST-00582](nachweismatrix.md#TEST-00582) · [TEST-00590](nachweismatrix.md#TEST-00590)

<a id="TEST-00584"></a>

### TEST-00584 · test_room_stability.py

direkt · [`test_minimum_runs_pause_and_last_block_are_checked_for_each_valve_and_pump`](../../../tests/test_room_stability.py#L56)

Pumpen- und Gruppenpausen gelten auch beim Anker. Neue Laufblöcke sind vollständig und enden spätestens mit dem Planungshorizont.

Prüfbezug · [REQ-PLN-0009](gesamt.md#REQ-PLN-0009)

Verwandt · [TEST-00585](nachweismatrix.md#TEST-00585)

<a id="TEST-00585"></a>

### TEST-00585 · test_room_stability.py

direkt · [`test_continuation_counts_elapsed_runtime_but_contact_and_ceiling_override_it`](../../../tests/test_room_stability.py#L68)

Laufende Anforderungen werden möglichst fortgesetzt. Fenster, angekündigte Öffnung und spätes Maximum sperren einen unverträglichen Restlauf mit Diagnose.

Prüfbezug · [REQ-PLN-0009](gesamt.md#REQ-PLN-0009)

Verwandt · [TEST-00584](nachweismatrix.md#TEST-00584) · [TEST-00586](nachweismatrix.md#TEST-00586) · [TEST-00589](nachweismatrix.md#TEST-00589) · [TEST-00591](nachweismatrix.md#TEST-00591)

<a id="TEST-00586"></a>

### TEST-00586 · test_room_stability.py

direkt · [`test_closing_group_requires_flow_headroom_and_transfers_heat_only_if_pump_continues`](../../../tests/test_room_stability.py#L89)

Schließende Gruppen geben Wärme bei Pumpenanforderung ab. Der gemeinsame Strom und die Gruppenanzahl enthalten den Schließweg. Unbekannte Referenzen sperren bei gesetztem Limit.

Prüfbezug · [REQ-PLN-0009](gesamt.md#REQ-PLN-0009)

Verwandt · [TEST-00585](nachweismatrix.md#TEST-00585) · [TEST-00592](nachweismatrix.md#TEST-00592)

<a id="TEST-00587"></a>

### TEST-00587 · test_room_stability.py

direkt · [`test_prior_comparison_tracks_absolute_quarter_and_invalidates_changed_or_stale_profile`](../../../tests/test_room_stability.py#L108)

Der Vorplan gilt für denselben absoluten Block über die Stundengrenze. Fremde Identität und veraltete oder spätere Berichte bleiben unberücksichtigt.

Prüfbezug · [REQ-PLN-0009](gesamt.md#REQ-PLN-0009)

Verwandt · [TEST-00579](nachweismatrix.md#TEST-00579) · [TEST-00588](nachweismatrix.md#TEST-00588)

<a id="TEST-00588"></a>

### TEST-00588 · test_room_stability.py

direkt · [`test_stability_tolerance_preserves_met_minima_and_never_credits_an_unexecuted_plan`](../../../tests/test_room_stability.py#L124)

Ein früherer Vorschlag beeinflusst die Auswahl nur innerhalb der Toleranz und bei gewahrtem Minimum. Er schreibt keine Wärme gut. Bei fehlender Referenz gibt es keine stabile Alternative.

Prüfbezug · [REQ-PLN-0009](gesamt.md#REQ-PLN-0009)

Verwandt · [TEST-00587](nachweismatrix.md#TEST-00587)

<a id="TEST-00589"></a>

### TEST-00589 · test_room_stability.py

direkt · [`test_unfinished_valve_is_reported_even_when_the_pump_must_stay_off`](../../../tests/test_room_stability.py#L140)

Ein kurzer Ventilbefehl wird auch bei gesperrter Pumpe als unterbrochen angezeigt. Der Ventilbefehl erzwingt keinen Pumpenstart.

Prüfbezug · [REQ-PLN-0009](gesamt.md#REQ-PLN-0009)

Verwandt · [TEST-00585](nachweismatrix.md#TEST-00585)

<a id="TEST-00590"></a>

### TEST-00590 · test_room_stability.py

direkt · [`test_hold_to_next_boundary_advances_dwell_travel_and_heat_without_counting_a_plan_block`](../../../tests/test_room_stability.py#L147)

Die Zeit bis zum nächsten Rasterpunkt führt Hub, Laufzeit und Wärme fort. Diese Annahme wird getrennt von beobachteter Wirkung und neuer Pumpenzeit ausgewiesen.

Prüfbezug · [REQ-PLN-0009](gesamt.md#REQ-PLN-0009)

Verwandt · [TEST-00583](nachweismatrix.md#TEST-00583)

<a id="TEST-00591"></a>

### TEST-00591 · test_room_stability.py

direkt · [`test_longer_pump_commitment_can_cover_a_shorter_thermally_limited_valve`](../../../tests/test_room_stability.py#L163)

Ein gemeinsamer Pumpenlauf ermöglicht gleichzeitig die thermisch begrenzte Fortsetzung eines kürzeren Ventillaufs.

Prüfbezug · [REQ-PLN-0009](gesamt.md#REQ-PLN-0009)

Verwandt · [TEST-00585](nachweismatrix.md#TEST-00585)

<a id="TEST-00592"></a>

### TEST-00592 · test_room_stability.py

direkt · [`test_independent_transit_valve_must_be_proven_closed_before_planning`](../../../tests/test_room_stability.py#L177)

Ein eigenständiges Transitventil benötigt eine vollständige belegte Schließdauer. Ein Nebenabgang am selben Ventil bleibt zulässig.

Prüfbezug · [REQ-PLN-0009](gesamt.md#REQ-PLN-0009)

Verwandt · [TEST-00586](nachweismatrix.md#TEST-00586)

<a id="TEST-00593"></a>

### TEST-00593 · test_stable_profile.py

direkt · [`test_ventilation_recovery_observes_combined_zone_closure_across_hours`](../../../tests/test_stable_profile.py#L173)

Überlappende Kontakte zählen bis zum letzten Schließen. Die nächste Öffnung setzt die Frist zurück. Frische Messwerte vor der Öffnung und am Abruf begrenzen den Abfall.

Prüfbezug · [REQ-PLN-0010](gesamt.md#REQ-PLN-0010)

Verwandt · [TEST-00594](nachweismatrix.md#TEST-00594) · [TEST-00595](nachweismatrix.md#TEST-00595)

<a id="TEST-00594"></a>

### TEST-00594 · test_stable_profile.py

direkt · [`test_ventilation_recovery_clears_unproven_closure_and_dip`](../../../tests/test_stable_profile.py#L222)

Lücken oder unbekannte Kontakte belegen keine Schließung. Ohne frische Vorhermessung wird kein Einbruch gutgeschrieben.

Prüfbezug · [REQ-PLN-0010](gesamt.md#REQ-PLN-0010)

Verwandt · [TEST-00593](nachweismatrix.md#TEST-00593)

<a id="TEST-00595"></a>

### TEST-00595 · test_room_stability.py

direkt · [`test_recovery_retains_old_minimum_gap_and_checks_exact_deadline`](../../../tests/test_room_stability.py#L197)

Ein bekanntes früheres Defizit bleibt erhalten. Zum exakten Fristende gibt es keine Ausnahme und auch keine Gutschrift durch späteres Heizen.

Prüfbezug · [REQ-PLN-0010](gesamt.md#REQ-PLN-0010)

Verwandt · [TEST-00593](nachweismatrix.md#TEST-00593) · [TEST-00596](nachweismatrix.md#TEST-00596) · [TEST-00597](nachweismatrix.md#TEST-00597)

<a id="TEST-00596"></a>

### TEST-00596 · test_room_stability.py

direkt · [`test_recovery_respects_pump_pause_windows_and_unknown_ventilation_duration`](../../../tests/test_room_stability.py#L222)

Eine Pumpenpause und ein offenes Fenster sperren trotz Erholungsziel. Eine unbekannte Lüftungsdauer erzeugt keine Frist.

Prüfbezug · [REQ-PLN-0010](gesamt.md#REQ-PLN-0010)

Verwandt · [TEST-00595](nachweismatrix.md#TEST-00595)

<a id="TEST-00597"></a>

### TEST-00597 · test_room_stability.py

direkt · [`test_predicted_close_relaxes_only_the_dip_and_never_uses_cooling_for_ceiling`](../../../tests/test_room_stability.py#L237)

Nach vorhergesagtem Schließen wird der Luftverlust zeitweise berücksichtigt. Die Obergrenze ohne Lüftung verhindert zusätzliche Wärme.

Prüfbezug · [REQ-PLN-0010](gesamt.md#REQ-PLN-0010)

Verwandt · [TEST-00595](nachweismatrix.md#TEST-00595) · [TEST-00598](nachweismatrix.md#TEST-00598)

<a id="TEST-00598"></a>

### TEST-00598 · test_room_stability.py

direkt · [`test_point_response_matches_hourly_model_and_excludes_late_heating`](../../../tests/test_room_stability.py#L253)

Die integrierte Punktantwort entspricht der Stundenantwort und zählt spätere Wärmeeinträge nicht.

Prüfbezug · [REQ-PLN-0010](gesamt.md#REQ-PLN-0010)

Verwandt · [TEST-00597](nachweismatrix.md#TEST-00597)

<a id="TEST-00599"></a>

### TEST-00599 · test_room_reserve.py

direkt · [`test_hour_and_reserve_are_independent_explicit_options`](../../../tests/test_room_reserve.py#L21)

Die Schalter sind optional, unabhängig und strikt boolesch. Ohne Frist ist die Lüftungsvorschau ungültig. Der Bericht schreibt keine Journaleinträge.

Prüfbezug · [REQ-PLN-0011](gesamt.md#REQ-PLN-0011) · [REQ-PLN-0012](gesamt.md#REQ-PLN-0012)

Verwandt · [TEST-00600](nachweismatrix.md#TEST-00600)

<a id="TEST-00600"></a>

### TEST-00600 · test_room_reserve.py

direkt · [`test_fourth_quarter_is_compared_across_hour_boundary_without_replaying_heat`](../../../tests/test_room_reserve.py#L43)

Auch die vierte Viertelstunde ist über einen Stundenwechsel korrekt ausgerichtet. Alte und fremde Vorschläge werden verworfen. Ein Vorplan schreibt keine Wärme gut.

Prüfbezug · [REQ-PLN-0012](gesamt.md#REQ-PLN-0012)

Verwandt · [TEST-00599](nachweismatrix.md#TEST-00599) · [TEST-00601](nachweismatrix.md#TEST-00601)

<a id="TEST-00601"></a>

### TEST-00601 · test_room_reserve.py

direkt · [`test_prior_pump_request_never_overrides_contact_pause_or_absent_demand`](../../../tests/test_room_reserve.py#L62)

Ein früherer Pumpenlauf überstimmt weder ein offenes Fenster noch die Mindestpause und erzeugt keinen Bedarf. Die Pflichtfortsetzung ohne weiteren Bedarf löst keinen zusätzlichen Start aus.

Prüfbezug · [REQ-PLN-0012](gesamt.md#REQ-PLN-0012)

Verwandt · [TEST-00600](nachweismatrix.md#TEST-00600)

<a id="TEST-00602"></a>

### TEST-00602 · test_room_reserve.py

direkt · [`test_upcoming_airing_can_advance_demand_during_an_observed_recovery`](../../../tests/test_room_reserve.py#L102)

Während einer realen Erholung kann die nächste Lüftung bereits geplante Wärme vorziehen. Die Speicherwirkung wird nicht doppelt gezählt, die ursprüngliche Frist bleibt erhalten.

Prüfbezug · [REQ-PLN-0011](gesamt.md#REQ-PLN-0011)

Verwandt · [TEST-00603](nachweismatrix.md#TEST-00603) · [TEST-00604](nachweismatrix.md#TEST-00604)

<a id="TEST-00603"></a>

### TEST-00603 · test_room_reserve.py

direkt · [`test_existing_warmth_limits_advance_and_forecast_is_not_a_ceiling_credit`](../../../tests/test_room_reserve.py#L125)

Eine warme Basis verlangt keine zusätzliche Vorverlegung. Zu wenig Vorlauf oder ein späteres Maximum verhindert einen unzulässigen Impuls.

Prüfbezug · [REQ-PLN-0011](gesamt.md#REQ-PLN-0011)

Verwandt · [TEST-00602](nachweismatrix.md#TEST-00602)

<a id="TEST-00604"></a>

### TEST-00604 · test_room_reserve.py

direkt · [`test_missing_forecast_inputs_do_not_manufacture_a_reserve`](../../../tests/test_room_reserve.py#L136)

Fehlende, fällige oder offene Lüftungssituationen erzeugen weder fiktive Fristen noch zusätzliche Impulse.

Prüfbezug · [REQ-PLN-0011](gesamt.md#REQ-PLN-0011)

Verwandt · [TEST-00602](nachweismatrix.md#TEST-00602)

<a id="TEST-00605"></a>

### TEST-00605 · test_heating_panel.mjs

direkt · [`OBSERVE compares the passive SHADOW hour and floor heat in German at 320 pixels`](../../../tests/test_heating_panel.mjs#L2327)

Die deutsche Karte zeigt bei der Zeitumstellung die vier absoluten Blöcke, Änderungshäufigkeiten, negative Bodenwirkung, Minuten, die spätere bedingte Frist und die Defizite ohne Schreibaufruf. Die Anzeige erklärt den manuellen Richtwert nur im dafür aktivierten Profil. Die Karte nennt Anzahl, erhöhte Unsicherheit und maximale Dauer der geschätzten Signallücken. Die Karte zeigt die Planungssperre mit Entität, Zeitraum und Grund ohne Steueraufruf. Die gemeinsame CO₂-Annahme ist als Vorschau gekennzeichnet, die Öffnungswahrscheinlichkeit gilt für die einzelne Zone.

Prüfbezug · [REQ-PLN-0011](gesamt.md#REQ-PLN-0011) · [REQ-PLN-0012](gesamt.md#REQ-PLN-0012) · [REQ-PLN-0013](gesamt.md#REQ-PLN-0013) · [REQ-PLN-0014](gesamt.md#REQ-PLN-0014) · [REQ-PLN-0020](gesamt.md#REQ-PLN-0020)

Verwandt · [TEST-00606](nachweismatrix.md#TEST-00606) · [TEST-00607](nachweismatrix.md#TEST-00607)

<a id="TEST-00606"></a>

### TEST-00606 · test_heating_panel.mjs

direkt · [`OBSERVE shows missing SHADOW hour history and floor estimates in English at 320 pixels`](../../../tests/test_heating_panel.mjs#L2411)

Die englische Karte unterscheidet unbekannte Vergleiche, Nullwerte und fehlende Wahrscheinlichkeiten. Beide Optionen sind unabhängig darstellbar. Es gibt keine Heizbefehle. Die Anzeige erklärt den manuellen Richtwert nur im dafür aktivierten Profil. Die Karte nennt Anzahl, erhöhte Unsicherheit und maximale Dauer der geschätzten Signallücken. Ruhige Abwesenheit und die reguläre Anzeige ohne erwartete Öffnung werden im englischen Reservebereich unterschieden.

Prüfbezug · [REQ-PLN-0011](gesamt.md#REQ-PLN-0011) · [REQ-PLN-0012](gesamt.md#REQ-PLN-0012) · [REQ-PLN-0013](gesamt.md#REQ-PLN-0013) · [REQ-PLN-0014](gesamt.md#REQ-PLN-0014) · [REQ-PLN-0020](gesamt.md#REQ-PLN-0020)

Verwandt · [TEST-00605](nachweismatrix.md#TEST-00605) · [TEST-00607](nachweismatrix.md#TEST-00607)

<a id="TEST-00607"></a>

### TEST-00607 · test_room_reserve.py

direkt · [`test_manual_threshold_is_not_a_contact_or_a_heating_pause`](../../../tests/test_room_reserve.py#L157)

Ein veränderter oder fälliger Hinweis erzwingt keine Pause. Eine echte Öffnung sperrt den Raum und erst der Kontaktwechsel zu geschlossen startet die reale Frist.

Prüfbezug · [REQ-PLN-0013](gesamt.md#REQ-PLN-0013)

Verwandt · [TEST-00605](nachweismatrix.md#TEST-00605) · [TEST-00606](nachweismatrix.md#TEST-00606) · [TEST-00608](nachweismatrix.md#TEST-00608)

<a id="TEST-00608"></a>

### TEST-00608 · test_room_reserve.py

direkt · [`test_manual_airing_never_creates_heat_or_credits_slots_during_the_airing`](../../../tests/test_room_reserve.py#L188)

Ein angenommener Abfall begründet keinen zusätzlichen Lauf. Im bedingten Szenario zählt keine Impulswirkung aus dem angenommenen Öffnungsblock.

Prüfbezug · [REQ-PLN-0013](gesamt.md#REQ-PLN-0013)

Verwandt · [TEST-00607](nachweismatrix.md#TEST-00607) · [TEST-00609](nachweismatrix.md#TEST-00609) · [TEST-00610](nachweismatrix.md#TEST-00610)

<a id="TEST-00609"></a>

### TEST-00609 · test_room_reserve.py

direkt · [`test_manual_hint_can_only_move_later_heat_outside_both_comparison_windows`](../../../tests/test_room_reserve.py#L205)

Ein späterer Bedarf lässt sich vorziehen. Die fünf geschützten Blöcke, Minutenbudgets und der nächste Stundenvergleich bleiben erhalten.

Prüfbezug · [REQ-PLN-0013](gesamt.md#REQ-PLN-0013)

Verwandt · [TEST-00608](nachweismatrix.md#TEST-00608)

<a id="TEST-00610"></a>

### TEST-00610 · test_room_reserve.py

direkt · [`test_manual_off_grid_opening_does_not_credit_an_overlapping_bridge`](../../../tests/test_room_reserve.py#L223)

Bei Abrufen zwischen zwei Blöcken wird eine überlappende, noch ungewisse Fortsetzung der Heizung nur im Lüftungsszenario herausgerechnet. Gemessene Wärme bleibt erhalten.

Prüfbezug · [REQ-PLN-0013](gesamt.md#REQ-PLN-0013)

Verwandt · [TEST-00608](nachweismatrix.md#TEST-00608)

<a id="TEST-00611"></a>

### TEST-00611 · test_room_gaps.py

direkt · [`test_shadow_reconstructs_bounded_explicit_state_outages`](../../../tests/test_room_gaps.py#L26)

Für Pumpe, Ventil und Kontakt bleiben 300 s ohne erhöhte Unsicherheit. 301 und 1800 s werden markiert, 1801 s bleiben ungefüllt. Verwertbare Schätzungen erhalten die ursprünglichen Szenarien.

Prüfbezug · [REQ-PLN-0014](gesamt.md#REQ-PLN-0014)

Verwandt · [TEST-00614](nachweismatrix.md#TEST-00614) · [TEST-00615](nachweismatrix.md#TEST-00615) · [TEST-00613](nachweismatrix.md#TEST-00613)

<a id="TEST-00612"></a>

### TEST-00612 · test_room_gaps.py

direkt · [`test_shadow_gap_estimates_stay_out_of_observed_report_and_journal`](../../../tests/test_room_gaps.py#L53)

Der bestätigte Istwert bleibt bei Messausfall aus. Der passive Bericht verändert weder Rohbefund noch Messjournal oder Prognosezeilen.

Prüfbezug · [REQ-PLN-0014](gesamt.md#REQ-PLN-0014)

Verwandt · [TEST-00614](nachweismatrix.md#TEST-00614)

<a id="TEST-00613"></a>

### TEST-00613 · test_room_gaps.py

direkt · [`test_closed_short_outages_restore_rolling_and_stable_shadow_in_real_report`](../../../tests/test_room_gaps.py#L83)

Nach drei geschlossenen Ausfällen zeigen beide Neuplanungen wieder Ergebnisse und der Bericht weist die längere Schätzung gesondert aus.

Prüfbezug · [REQ-PLN-0014](gesamt.md#REQ-PLN-0014)

Verwandt · [TEST-00611](nachweismatrix.md#TEST-00611) · [TEST-00570](nachweismatrix.md#TEST-00570)

<a id="TEST-00614"></a>

### TEST-00614 · test_room_gaps.py

direkt · [`test_recorder_contact_outage_does_not_create_an_observed_opening`](../../../tests/test_room_gaps.py#L128)

Ein unterbrochener Recorder-Kontaktverlauf darf keine beobachtete Fensteröffnung vortäuschen.

Prüfbezug · [REQ-PLN-0014](gesamt.md#REQ-PLN-0014)

Verwandt · [TEST-00611](nachweismatrix.md#TEST-00611) · [TEST-00612](nachweismatrix.md#TEST-00612)

<a id="TEST-00615"></a>

### TEST-00615 · test_room_gaps.py

direkt · [`test_current_unavailable_state_still_blocks_shadow`](../../../tests/test_room_gaps.py#L404)

Bei noch ausstehender Rückkehr von Pumpe, Ventil, Kontakt oder Raumwert bleibt der Plan gesperrt. Spätere Daten zählen nicht.

Prüfbezug · [REQ-PLN-0014](gesamt.md#REQ-PLN-0014)

Verwandt · [TEST-00611](nachweismatrix.md#TEST-00611)

<a id="TEST-00616"></a>

### TEST-00616 · test_room_gaps.py

direkt · [`test_differing_shadow_command_endpoints_transition_at_the_midpoint`](../../../tests/test_room_gaps.py#L525)

Bei geänderten Pumpen- oder Ventilwerten zählt der unsichere Wechsel in der Mitte. Rohwerte bleiben unverändert.

Prüfbezug · [REQ-PLN-0014](gesamt.md#REQ-PLN-0014)

Verwandt · [TEST-00617](nachweismatrix.md#TEST-00617)

<a id="TEST-00617"></a>

### TEST-00617 · test_room_gaps.py

direkt · [`test_differing_shadow_contact_endpoints_keep_the_whole_gap_open`](../../../tests/test_room_gaps.py#L540)

Bei entgegengesetzten Kontaktzuständen in beiden Richtungen gilt das gesamte Intervall in der Schätzung als offen und erhöht unsicher.

Prüfbezug · [REQ-PLN-0014](gesamt.md#REQ-PLN-0014)

Verwandt · [TEST-00616](nachweismatrix.md#TEST-00616)

<a id="TEST-00618"></a>

### TEST-00618 · test_room_gaps.py

direkt · [`test_shadow_temperature_interpolates_in_time_across_the_hour_boundary`](../../../tests/test_room_gaps.py#L549)

Die Lufttemperatur geht mit dem zeitlich richtigen Anteil der linearen Schätzung in beide angrenzenden Stunden ein.

Prüfbezug · [REQ-PLN-0014](gesamt.md#REQ-PLN-0014)

Verwandt · [TEST-00619](nachweismatrix.md#TEST-00619)

<a id="TEST-00619"></a>

### TEST-00619 · test_room_gaps.py

direkt · [`test_shadow_pipe_temperature_requires_proven_stable_flow`](../../../tests/test_room_gaps.py#L560)

Für Vor- und Rücklauf genügt nur eine belegte volle Anforderung über die Einschwingzeit und den Ausfall. Stillstand, Wechsel, fehlende und zu späte Anforderung führen zu keiner Ergänzung.

Prüfbezug · [REQ-PLN-0014](gesamt.md#REQ-PLN-0014)

Verwandt · [TEST-00618](nachweismatrix.md#TEST-00618)

<a id="TEST-00620"></a>

### TEST-00620 · test_room_gaps.py

direkt · [`test_shadow_rejects_gaps_without_an_explicit_unavailable_or_unknown_state`](../../../tests/test_room_gaps.py#L583)

Überalterte, fehlende, nicht verifizierte oder mehrdeutige Daten begründen keine Schätzung.

Prüfbezug · [REQ-PLN-0014](gesamt.md#REQ-PLN-0014)

Verwandt · [TEST-00621](nachweismatrix.md#TEST-00621)

<a id="TEST-00621"></a>

### TEST-00621 · test_room_gaps.py

direkt · [`test_shadow_rejects_gaps_that_cross_a_binding_boundary`](../../../tests/test_room_gaps.py#L591)

Eine Bindungsgrenze zwischen gleichen Randwerten verhindert die Modellergänzung.

Prüfbezug · [REQ-PLN-0014](gesamt.md#REQ-PLN-0014)

Verwandt · [TEST-00620](nachweismatrix.md#TEST-00620)

<a id="TEST-00622"></a>

### TEST-00622 · test_room_gaps.py

direkt · [`test_shadow_uses_recorder_update_times_and_row_units_for_pinned_signal`](../../../tests/test_room_gaps.py#L424)

Bei abweichender Signal-ID werden aktualisierte Zustände und wechselnde Einheiten ausgewertet. 300 s sind schätzbar, 1801 s sperren mit Zeitgrenzen und Entitätsname ohne Rohwerte. Das Journal bleibt unverändert.

Prüfbezug · [REQ-PLN-0014](gesamt.md#REQ-PLN-0014)

<a id="TEST-00623"></a>

### TEST-00623 · test_room_gaps.py

direkt · [`test_missing_rolling_command_frame_names_only_the_signal_with_an_outage`](../../../tests/test_room_gaps.py#L103)

Bei 31 Minuten Ausfall eines einzelnen Befehls nennt die Stundendiagnose genau das betroffene Signal. Die fortlaufende Neuplanung bleibt gesperrt.

Prüfbezug · [REQ-PLN-0014](gesamt.md#REQ-PLN-0014)

<a id="TEST-00624"></a>

### TEST-00624 · test_room_gaps.py

direkt · [`test_recorder_outage_covers_empty_restart_snapshot_only_in_shadow`](../../../tests/test_room_gaps.py#L172)

Bei leerer Startmeldung innerhalb eines expliziten Recorder-Ausfalls bleibt die vollständige Lückendauer erkennbar. Einzelplan und beide Neuplanungen erholen sich ohne Änderung der Beobachtungsdaten oder Fensterbilanz.

Prüfbezug · [REQ-PLN-0014](gesamt.md#REQ-PLN-0014)

Verwandt · [TEST-00860](nachweismatrix.md#TEST-00860)

<a id="TEST-00625"></a>

### TEST-00625 · test_room_gaps.py

direkt · [`test_restart_snapshot_cannot_extend_or_replace_recorder_outage_evidence`](../../../tests/test_room_gaps.py#L217)

Teilweise belegte, unbestätigte, überlange und offene Ausfälle bleiben trotz leerer Startmeldung gesperrt.

Prüfbezug · [REQ-PLN-0014](gesamt.md#REQ-PLN-0014)

<a id="TEST-00626"></a>

### TEST-00626 · test_room_gaps.py

direkt · [`test_restart_snapshot_needs_uncontested_recorder_recovery`](../../../tests/test_room_gaps.py#L260)

Nach mehreren Ausfallmeldungen genügt eine Rückkehr allein im Journal nicht. Zeitgleiche gegensätzliche Recorder- und Livezustände dürfen die Schätzung nicht freigeben.

Prüfbezug · [REQ-PLN-0014](gesamt.md#REQ-PLN-0014)

<a id="TEST-00627"></a>

### TEST-00627 · test_observe_quality.py

direkt · [`test_configured_temperature_age_replaces_implicit_cadence_in_coverage_and_freshness`](../../../tests/test_observe_quality.py#L476)

Eine explizite Temperaturfrist von 600 Sekunden überstimmt die automatische Warnschwelle von 300 Sekunden auch für die Minutenabdeckung.

Prüfbezug · [REQ-DAT-0004](gesamt.md#REQ-DAT-0004) · [DAT-03](gesamt.md#DAT-03)

<a id="TEST-00628"></a>

### TEST-00628 · test_observe_quality.py

direkt · [`test_persistent_commands_preserve_state_reports_expiry_and_unavailability`](../../../tests/test_observe_quality.py#L507)

Unveränderte Befehle bleiben bei belegter Erfassung gültig. Expliziter Ablauf, erneute Meldung, Zustandswechsel und Ausfall bleiben unterscheidbar.

Prüfbezug · [REQ-DAT-0004](gesamt.md#REQ-DAT-0004)

<a id="TEST-00629"></a>

### TEST-00629 · test_observe_quality.py

direkt · [`test_pipe_relevance_uses_only_unambiguous_observed_pump_off_without_masking_temperature`](../../../tests/test_observe_quality.py#L572)

Nur ein eindeutiges beobachtetes Pumpensignal begründet den Hinweis zur Pumpenruhe. Temperaturwert und Lücke bleiben erhalten.

Prüfbezug · [REQ-DAT-0004](gesamt.md#REQ-DAT-0004)

<a id="TEST-00630"></a>

### TEST-00630 · test_heating_panel.mjs

direkt · [`OBSERVE shows report age and edits a single entity expiry`](../../../tests/test_heating_panel.mjs#L2488)

Die Anzeige unterscheidet Alter, Änderung, letzte Meldung, Pumpenruhe und Recorder-Verzögerung. Nur der bearbeitete Sensor erhält die positive Frist oder die Rücksetzung. Null wird abgelehnt. Die Wohnungsanzeige übersetzt den numerischen Status in Klartext.

Prüfbezug · [REQ-DAT-0004](gesamt.md#REQ-DAT-0004) · [REQ-DAT-0005](gesamt.md#REQ-DAT-0005) · [REQ-PLN-0019](gesamt.md#REQ-PLN-0019)

<a id="TEST-00631"></a>

### TEST-00631 · test_recorder_history.py

direkt · [`test_late_history_refreshes_only_the_tail_before_a_new_exact_cutoff`](../../../tests/test_recorder_history.py#L352)

Nach Zeitüberschreitung wird der neuere Abschnitt bis zum exakten Stichtag erneut gelesen und mit passender Historie kombiniert.

Prüfbezug · [REQ-DAT-0005](gesamt.md#REQ-DAT-0005)

<a id="TEST-00632"></a>

### TEST-00632 · test_recorder_history.py

direkt · [`test_late_history_cannot_restore_an_obsolete_snapshot`](../../../tests/test_recorder_history.py#L416)

Späte Resultate einer ungültig gewordenen Abfrage dürfen den früheren Verlauf nicht wiederherstellen.

Prüfbezug · [REQ-DAT-0005](gesamt.md#REQ-DAT-0005)

<a id="TEST-00633"></a>

### TEST-00633 · test_recorder_history.py

direkt · [`test_late_storage_proof_is_independent_and_its_lease_expires`](../../../tests/test_recorder_history.py#L599)

Die Bestätigung der Recorder-Speicherung ist unabhängig von der laufenden Historienabfrage und läuft zeitlich begrenzt ab.

Prüfbezug · [REQ-DAT-0001](gesamt.md#REQ-DAT-0001) · [REQ-DAT-0002](gesamt.md#REQ-DAT-0002)

<a id="TEST-00634"></a>

### TEST-00634 · test_recorder_history.py

direkt · [`test_tail_failure_cannot_return_prior_history_for_a_new_cutoff`](../../../tests/test_recorder_history.py#L572)

Wenn der neuere Abschnitt nicht abgerufen werden kann, ersetzt kein veralteter Stand das Ergebnis zum neuen Stichtag.

Prüfbezug · [REQ-DAT-0005](gesamt.md#REQ-DAT-0005)

<a id="TEST-00635"></a>

### TEST-00635 · test_recorder_history.py

direkt · [`test_observed_scope_change_disqualifies_late_history_and_proof_after_return`](../../../tests/test_recorder_history.py#L458)

Auch ein zwischenzeitlicher Filter- oder Recorderwechsel entwertet beide laufenden Abfragen bei unverändertem zweitem Signal. Nach Rückkehr ist ein neuer Nachweis erforderlich.

Prüfbezug · [REQ-DAT-0005](gesamt.md#REQ-DAT-0005) · [REQ-DAT-0001](gesamt.md#REQ-DAT-0001)

<a id="TEST-00636"></a>

### TEST-00636 · test_recorder_history.py

direkt · [`test_observed_scope_change_drops_cached_evidence_and_preserves_profile_independence`](../../../tests/test_recorder_history.py#L517)

Beobachtete Filteränderungen entwerten gespeicherte Ergebnisse unabhängig vom beobachtenden Pfad. Ein reiner Profilwechsel bewahrt den Speichernachweis.

Prüfbezug · [REQ-DAT-0005](gesamt.md#REQ-DAT-0005) · [REQ-DAT-0001](gesamt.md#REQ-DAT-0001)

<a id="TEST-00637"></a>

### TEST-00637 · test_shadow_diagnostics.py

direkt · [`test_background_diagnostics_run_each_configured_plan_and_show_window_pause`](../../../tests/test_shadow_diagnostics.py#L39)

Der Hintergrundlauf berechnet alle vier konfigurierten Planvarianten und weist die aktuelle Fensterpause mit Entität aus. Der Lauf erzeugt weder Prognoseausgaben noch Stellbefehle. Die MPC-Diagnose enthält acht Prognosestützstellen einer minutengeprüften Folge.

Prüfbezug · [REQ-PLN-0015](gesamt.md#REQ-PLN-0015) · [REQ-SAFE-0001](gesamt.md#REQ-SAFE-0001) · [REQ-PLN-0042](gesamt.md#REQ-PLN-0042)

Verwandt · [TEST-00638](nachweismatrix.md#TEST-00638)

<a id="TEST-00638"></a>

### TEST-00638 · test_shadow_diagnostics.py

direkt · [`test_home_assistant_schedules_diagnostics_and_exports_real_report_and_expiry`](../../../tests/test_shadow_diagnostics.py#L120)

Der echte HA-Eintrag startet und beendet die periodische Diagnose. Primärgrund und letzte Meldung sind Sensorzustände. Die Qualitätsentität zeigt die Frist. Eine unveränderte Meldung verschiebt die Frist. Explizite und automatische Fristen werden bei Ablauf erreicht. Eine Fensteröffnung mit 100 % bleibt neben einem Datenblocker sichtbar. Ein Fensterwert von 1 % ist ungültig. Beim Entladen enden die Berichte der Diagnosesensoren ohne Stellbefehle. Beide Präsenzrollen bleiben beim Neustart gebunden und erzeugen weder Qualitäts- noch Zeitstempelsensoren.

Prüfbezug · [REQ-PLN-0015](gesamt.md#REQ-PLN-0015) · [REQ-SAFE-0001](gesamt.md#REQ-SAFE-0001) · [REQ-DAT-0004](gesamt.md#REQ-DAT-0004) · [REQ-PLN-0019](gesamt.md#REQ-PLN-0019)

Verwandt · [TEST-00637](nachweismatrix.md#TEST-00637)

<a id="TEST-00639"></a>

### TEST-00639 · test_shadow_diagnostics.py

direkt · [`test_observe_forward_failure_leaves_no_diagnostics_or_project_lease`](../../../tests/test_shadow_diagnostics.py#L293)

Ein beim HA-Plattformaufbau fehlgeschlagener Eintrag hinterlässt keine Beobachter, Diagnoseaufgaben, Diagnosesensoren oder Projektsperre.

Prüfbezug · [REQ-PLN-0015](gesamt.md#REQ-PLN-0015)

Verwandt · [TEST-00640](nachweismatrix.md#TEST-00640)

<a id="TEST-00640"></a>

### TEST-00640 · test_shadow_diagnostics.py

direkt · [`test_observe_unloads_without_publishing_an_inflight_calculation`](../../../tests/test_shadow_diagnostics.py#L329)

Beim Entladen wartet HA auf die laufende Diagnoseberechnung. Nach Beginn des Entladens wird ihr Ergebnis nicht mehr als Diagnose veröffentlicht.

Prüfbezug · [REQ-PLN-0015](gesamt.md#REQ-PLN-0015)

Verwandt · [TEST-00639](nachweismatrix.md#TEST-00639)

<a id="TEST-00641"></a>

### TEST-00641 · e2e_heating_ha.mjs

direkt · [`real HA frontend promotes, restores and rolls back an isolated reference model`](../../../tests/e2e_heating_ha.mjs#L744)

Die isolierte Referenz bestätigt Freigabe, Wiederherstellung der Kennung nach Simulationsneustart und Rücknahme. Das Hauptmodell bleibt unverändert.

Prüfbezug · [LRN-08](gesamt.md#LRN-08) · [UI-06](gesamt.md#UI-06)

Verwandt · [TEST-00004](nachweismatrix.md#TEST-00004) · [TEST-00078](nachweismatrix.md#TEST-00078)

<a id="TEST-00642"></a>

### TEST-00642 · test_fast_physics.py

direkt · [`test_synthetic_release_short_thermal_pulse`](../../../tests/test_fast_physics.py#L88)

Nach synthetischer Freigabe stimmen Modellkennungen überein. Ein Heizimpuls über 120 s erwärmt die Platte gegenüber dem passiven Verlauf.

Prüfbezug · [PHY-02](gesamt.md#PHY-02) · [REQ-SYS-0101](gesamt.md#REQ-SYS-0101)

Verwandt · [TEST-00170](nachweismatrix.md#TEST-00170) · [TEST-00284](nachweismatrix.md#TEST-00284)

<a id="TEST-00643"></a>

### TEST-00643 · test_fast_physics.py

direkt · [`test_synthetic_qualified_plan_rejects_stale_publication_and_retired_service`](../../../tests/test_fast_physics.py#L103)

Veraltete Pläne und abgelöste Dienste hinterlassen keinen Plan in RAM oder Checkpoint. Nur die neue Session kann ihren eigenen Plan anwenden.

Prüfbezug · [RUN-02](gesamt.md#RUN-02) · [REQ-SYS-0103](gesamt.md#REQ-SYS-0103) · [REQ-SAFE-0103](gesamt.md#REQ-SAFE-0103)

Verwandt · [TEST-00284](nachweismatrix.md#TEST-00284)

<a id="TEST-00644"></a>

### TEST-00644 · test_fast_physics.py

direkt · [`test_synthetic_qualified_automatic_plan_keeps_timer_while_compute_waits`](../../../tests/test_fast_physics.py#L149)

Ein gezielt ausgelöster HA-Timer läuft während einer blockierten Berechnung weiter. Der veraltete Entwurf wird verworfen.

Prüfbezug · [RUN-02](gesamt.md#RUN-02) · [REQ-SYS-0103](gesamt.md#REQ-SYS-0103)

Verwandt · [TEST-00284](nachweismatrix.md#TEST-00284)

<a id="TEST-00645"></a>

### TEST-00645 · test_recorder_history.py

thematisch · [`test_recorder_proof_and_predecessors_use_bounded_composite_index_reads`](../../../tests/test_recorder_history.py#L117)

Unter 6003 Rohzuständen verwenden Vorzustand und Nachweis jeweils eine begrenzte Indexabfrage. Beide zeitgleichen Werte der richtigen Entität bleiben erhalten.

Prüfbezug · [HIS-06](gesamt.md#HIS-06) · [REQ-DAT-0001](gesamt.md#REQ-DAT-0001)

Verwandt · [TEST-00377](nachweismatrix.md#TEST-00377) · [TEST-00381](nachweismatrix.md#TEST-00381)

<a id="TEST-00659"></a>

### TEST-00659 · test_p0_safety.py

direkt · [`test_virtual_safety_profile_rejects_malformed_evidence`](../../../tests/test_p0_safety.py#L287)

Das virtuelle Profil akzeptiert die beiden Temperaturgrenzen und weist ungültige Belege, Typen und unbekannte Felder zurück.

Prüfbezug · [SAFE-01](gesamt.md#SAFE-01)

Verwandt · [TEST-00470](nachweismatrix.md#TEST-00470)

<a id="TEST-00660"></a>

### TEST-00660 · test_p0_safety.py

direkt · [`test_malformed_plan_never_commands_virtual_actuators`](../../../tests/test_p0_safety.py#L301)

Fehlerhafte Gruppen, Identitäten, Zeiten und Stellgrade werden ohne Aktorauftrag als ungültiger Plan abgewiesen.

Prüfbezug · [RUN-02](gesamt.md#RUN-02)

Verwandt · [TEST-00100](nachweismatrix.md#TEST-00100)

<a id="TEST-00662"></a>

### TEST-00662 · e2e_heating_ha.mjs

thematisch · [`real HA frontend opens the direct ThermoTwin link in an authenticated session`](../../../tests/e2e_heating_ha.mjs#L230)

Der angemeldete HA-Tab öffnet den direkten ThermoTwin-Link ohne Seitenleiste oder erneute Anmeldung und zeigt die Wochenprogramme.

Prüfbezug · [REQ-OPS-0001](gesamt.md#REQ-OPS-0001) · [UI-01](gesamt.md#UI-01)

Verwandt · [TEST-00061](nachweismatrix.md#TEST-00061)

<a id="TEST-00663"></a>

### TEST-00663 · test_room_hydronics.py

direkt · [`test_option_requires_rolling_boolean_and_preserves_signal_contract`](../../../tests/test_room_hydronics.py#L50)

Die Zusatzoption ist boolesch, setzt eine aktive Neuplanung voraus und fordert keine zusätzlichen Signale an.

Prüfbezug · [REQ-PLN-0016](gesamt.md#REQ-PLN-0016)

<a id="TEST-00664"></a>

### TEST-00664 · test_room_hydronics.py

direkt · [`test_energy_uses_exact_overlaps_and_only_the_increment_over_reference`](../../../tests/test_room_hydronics.py#L67)

Für fünf Spreizungen einschließlich 2 und 40 K stimmen Wärme in Wh und vorzeichenrichtige Differenz zur 12-K-Referenz mit der zeitgewichteten Rechnung überein.

Prüfbezug · [REQ-PLN-0016](gesamt.md#REQ-PLN-0016)

Verwandt · [TEST-00669](nachweismatrix.md#TEST-00669) · [TEST-00672](nachweismatrix.md#TEST-00672)

<a id="TEST-00665"></a>

### TEST-00665 · test_room_hydronics.py

direkt · [`test_return_minimum_recovery_must_precede_credit_and_cannot_use_the_future`](../../../tests/test_room_hydronics.py#L87)

Vor der bestätigten Erholung gibt es keinen Beitrag. Zu geringer Abfall, eine Lücke, ein spätes Minimum und eine zu späte Erholung liefern keinen Nachweis.

Prüfbezug · [REQ-PLN-0016](gesamt.md#REQ-PLN-0016)

Verwandt · [TEST-00666](nachweismatrix.md#TEST-00666)

<a id="TEST-00666"></a>

### TEST-00666 · test_room_hydronics.py

direkt · [`test_identical_repeats_preserve_the_low_and_a_deeper_low_needs_new_confirmation`](../../../tests/test_room_hydronics.py#L99)

Gleiche Meldungen ändern die Wirkung nicht. Ein neues Tief verlangt eine neue Bestätigung. Rückdatierte und zeitgleich widersprüchliche Meldungen zählen nicht.

Prüfbezug · [REQ-PLN-0016](gesamt.md#REQ-PLN-0016)

Verwandt · [TEST-00665](nachweismatrix.md#TEST-00665)

<a id="TEST-00667"></a>

### TEST-00667 · test_room_hydronics.py

direkt · [`test_bad_temperature_or_binding_cannot_manufacture_flow`](../../../tests/test_room_hydronics.py#L123)

Ungültige Einheit, Temperatur, Schätzung und veraltete Werte sperren die betroffenen Teilstücke. Eine Bindungsgrenze begrenzt die Verwertung.

Prüfbezug · [REQ-PLN-0016](gesamt.md#REQ-PLN-0016)

Verwandt · [TEST-00670](nachweismatrix.md#TEST-00670)

<a id="TEST-00668"></a>

### TEST-00668 · test_room_hydronics.py

direkt · [`test_modulation_parallelism_and_ambiguous_starts_do_not_extend_an_impulse`](../../../tests/test_room_hydronics.py#L145)

Bei Teillast, fehlendem Start, parallelen oder geteilten Ventilen, unklarem Sensor und fehlendem Durchfluss entsteht kein vermeintlicher neuer Einzelimpuls.

Prüfbezug · [REQ-PLN-0016](gesamt.md#REQ-PLN-0016)

<a id="TEST-00669"></a>

### TEST-00669 · test_room_hydronics.py

direkt · [`test_stroke_and_switch_off_bound_credit_even_at_hour_change`](../../../tests/test_room_hydronics.py#L167)

Öffnungs- und Schließzeiten begrenzen die Verwertung. Abschalten, Stundenwechsel und eine schon mit Spreizung bewertete Stunde führen zu keiner Doppelzählung.

Prüfbezug · [REQ-PLN-0016](gesamt.md#REQ-PLN-0016)

Verwandt · [TEST-00664](nachweismatrix.md#TEST-00664)

<a id="TEST-00670"></a>

### TEST-00670 · test_room_hydronics.py

direkt · [`test_reconnected_snapshot_from_before_the_start_is_not_new_water`](../../../tests/test_room_hydronics.py#L190)

Ein bei Verbindungsaufbau empfangener Vorlauf oder Rücklauf aus der Zeit vor dem Pumpenstart erzeugt im Bericht keine belegte Wärme.

Prüfbezug · [REQ-PLN-0016](gesamt.md#REQ-PLN-0016)

Verwandt · [TEST-00667](nachweismatrix.md#TEST-00667)

<a id="TEST-00671"></a>

### TEST-00671 · test_room_hydronics.py

direkt · [`test_report_replaces_the_proxy_once_in_both_plans_without_touching_observe`](../../../tests/test_room_hydronics.py#L209)

Der Bericht belässt Datenbank und Standardprognosen unverändert. Die Zeitwirkung in beiden Plänen entspricht einmal der signierten Differenz und fehlende frische Luftwerte sperren weiter.

Prüfbezug · [REQ-PLN-0016](gesamt.md#REQ-PLN-0016)

Verwandt · [TEST-00672](nachweismatrix.md#TEST-00672) · [TEST-00673](nachweismatrix.md#TEST-00673)

<a id="TEST-00672"></a>

### TEST-00672 · test_room_hydronics.py

direkt · [`test_hour_change_moves_only_verified_energy_to_the_existing_slab_features`](../../../tests/test_room_hydronics.py#L235)

Beim Stundenwechsel verschwindet der laufende Anteil und die korrigierte Energie geht mit dem zugewiesenen Rohranteil in die Speichermerkmale ein.

Prüfbezug · [REQ-PLN-0016](gesamt.md#REQ-PLN-0016)

Verwandt · [TEST-00664](nachweismatrix.md#TEST-00664) · [TEST-00671](nachweismatrix.md#TEST-00671)

<a id="TEST-00673"></a>

### TEST-00673 · test_room_hydronics.py

direkt · [`test_smaller_measured_spread_can_extend_both_passive_plans`](../../../tests/test_room_hydronics.py#L255)

Im synthetischen Beispiel bewirken 6 K Spreizung in beiden passiven Plänen einen zusätzlichen Viertelstundenblock ab dem nächsten Planungsraster.

Prüfbezug · [REQ-PLN-0016](gesamt.md#REQ-PLN-0016)

Verwandt · [TEST-00671](nachweismatrix.md#TEST-00671)

<a id="TEST-00674"></a>

### TEST-00674 · test_room_slab.py

direkt · [`test_opt_in_requires_return_feedback_and_explicit_group_calibration`](../../../tests/test_room_slab.py#L40)

Nur vollständige, gültige Kreiseinstellungen mit Rücklaufauswertung sind zulässig. Die Option bleibt nach Normalisierung erhalten und fordert keine zusätzlichen Signale an.

Prüfbezug · [REQ-PLN-0017](gesamt.md#REQ-PLN-0017)

<a id="TEST-00675"></a>

### TEST-00675 · test_room_slab.py

direkt · [`test_estimate_subtracts_the_existing_store_and_decays_only_its_difference`](../../../tests/test_room_slab.py#L58)

Der Abgleich berücksichtigt Nullpunkt, Kapazität, die schon enthaltene Vorwärme und vier Stunden Halbwertszeit. Negative Restdifferenz, Obergrenze und Ablauf nach zwölf Stunden werden geprüft.

Prüfbezug · [REQ-PLN-0017](gesamt.md#REQ-PLN-0017)

Verwandt · [TEST-00678](nachweismatrix.md#TEST-00678) · [TEST-00679](nachweismatrix.md#TEST-00679) · [TEST-00680](nachweismatrix.md#TEST-00680)

<a id="TEST-00676"></a>

### TEST-00676 · test_room_slab.py

direkt · [`test_only_confirmed_minima_and_chronological_start_air_qualify`](../../../tests/test_room_slab.py#L73)

Vor Ablauf des Anlauffensters, bei nachgemeldetem tieferem Minimum ohne neuen Anstieg, fehlender, unplausibler oder rückdatierter Startluft entsteht keine Schätzung.

Prüfbezug · [REQ-PLN-0017](gesamt.md#REQ-PLN-0017)

Verwandt · [TEST-00677](nachweismatrix.md#TEST-00677) · [TEST-00681](nachweismatrix.md#TEST-00681)

<a id="TEST-00677"></a>

### TEST-00677 · test_room_slab.py

direkt · [`test_open_uncertain_or_replaced_window_blocks_a_false_warm_floor`](../../../tests/test_room_slab.py#L87)

Nur die kurze, vor Start sicher geschlossen rekonstruierte Fensterlücke bleibt nutzbar. Offene, unbekannte und während des Starts ergänzte Kontakte sowie wechselnde Zuordnungen einschließlich alter Startluft sperren den Beitrag.

Prüfbezug · [REQ-PLN-0017](gesamt.md#REQ-PLN-0017)

Verwandt · [TEST-00676](nachweismatrix.md#TEST-00676)

<a id="TEST-00678"></a>

### TEST-00678 · test_room_slab.py

direkt · [`test_second_start_in_one_hour_replaces_exactly_the_remaining_first_pulse`](../../../tests/test_room_slab.py#L108)

Drei Spreizungen beim ersten Impuls ergeben beim zweiten Start in derselben Stunde exakt die analytische Restenergie. Ein übereinstimmender Schätzwert erzeugt keine weitere Wärme.

Prüfbezug · [REQ-PLN-0017](gesamt.md#REQ-PLN-0017)

Verwandt · [TEST-00675](nachweismatrix.md#TEST-00675) · [TEST-00679](nachweismatrix.md#TEST-00679)

<a id="TEST-00679"></a>

### TEST-00679 · test_room_slab.py

direkt · [`test_two_serial_stores_and_room_response_respect_the_time_of_observation`](../../../tests/test_room_slab.py#L125)

Ein geteilter Eingangszeitraum und eine unabhängige numerische Integration der Wärmeantwort stimmen mit der analytischen Rechnung überein. Vor dem Abruf entsteht keine Wirkung.

Prüfbezug · [REQ-PLN-0017](gesamt.md#REQ-PLN-0017)

Verwandt · [TEST-00675](nachweismatrix.md#TEST-00675) · [TEST-00678](nachweismatrix.md#TEST-00678)

<a id="TEST-00680"></a>

### TEST-00680 · test_room_slab.py

direkt · [`test_both_shadow_plans_use_one_signed_adjustment_without_writes_or_ordinary_forecast_changes`](../../../tests/test_room_slab.py#L136)

Beide SHADOW-Varianten ändern ihre Belegung mit derselben einmaligen negativen Korrektur. Hydraulische Impulse, reguläre Prognosen, gemeinsame Stundenplanung und Datenbank bleiben unverändert. Fehlende aktuelle Raumwerte sperren weiterhin.

Prüfbezug · [REQ-PLN-0017](gesamt.md#REQ-PLN-0017)

Verwandt · [TEST-00675](nachweismatrix.md#TEST-00675)

<a id="TEST-00681"></a>

### TEST-00681 · test_room_slab.py

direkt · [`test_reconnected_command_cannot_date_a_solo_start_at_arrival`](../../../tests/test_room_slab.py#L160)

Ein verspätet eintreffender Ventilzustand vor oder nach der letzten bekannten Messung ist keine neue Startflanke und erzeugt in beiden Plänen weder hydraulischen Beitrag noch Bodenbeobachtung.

Prüfbezug · [REQ-PLN-0017](gesamt.md#REQ-PLN-0017)

Verwandt · [TEST-00676](nachweismatrix.md#TEST-00676)

<a id="TEST-00682"></a>

### TEST-00682 · test_room_cold.py

direkt · [`test_learning_requires_explicit_slab_calibration_and_boolean`](../../../tests/test_room_cold.py#L44)

Das Lernen ist nur mit boolescher Option und expliziter Speicherkalibrierung aktiv. Die Eingangsrollen bleiben unverändert.

Prüfbezug · [REQ-PLN-0018](gesamt.md#REQ-PLN-0018)

<a id="TEST-00683"></a>

### TEST-00683 · test_room_cold.py

direkt · [`test_cold_edge_requires_quiet_transit_paths_fresh_air_closed_windows_and_confirmation`](../../../tests/test_room_cold.py#L60)

Vor 45 Minuten, bei fehlenden Eingängen, Fensteröffnung, Bindungswechsel oder belegter Fremdwärme entsteht keine Probe. Die Temperaturdifferenz ist auch ohne Durchfluss lernbar, die Wärmeschätzung bleibt dann gesperrt.

Prüfbezug · [REQ-PLN-0018](gesamt.md#REQ-PLN-0018)

Verwandt · [TEST-00688](nachweismatrix.md#TEST-00688)

<a id="TEST-00684"></a>

### TEST-00684 · test_room_cold.py

direkt · [`test_reference_is_frozen_before_start_and_follows_identity_retention_and_weather`](../../../tests/test_room_cold.py#L89)

Für denselben Start gelten nur bekannte frühere Proben passender Identität und Frist. Dubletten, Zeitgewicht, Wetterabstand, Obergrenze und Ausreißer werden numerisch geprüft.

Prüfbezug · [REQ-PLN-0018](gesamt.md#REQ-PLN-0018)

Verwandt · [TEST-00686](nachweismatrix.md#TEST-00686) · [TEST-00689](nachweismatrix.md#TEST-00689) · [TEST-00690](nachweismatrix.md#TEST-00690)

<a id="TEST-00685"></a>

### TEST-00685 · test_room_cold.py

direkt · [`test_hourly_observation_survives_restart_without_training_on_display_or_itself`](../../../tests/test_room_cold.py#L114)

Der Stundenlauf speichert die erste Beobachtung mit tatsächlicher Lernzeit genau einmal. Neustart, Anzeige und alte Schreibversuche nach Deaktivierung beeinflussen den Lernstand nicht.

Prüfbezug · [REQ-PLN-0018](gesamt.md#REQ-PLN-0018)

Verwandt · [TEST-00687](nachweismatrix.md#TEST-00687) · [TEST-00691](nachweismatrix.md#TEST-00691)

<a id="TEST-00686"></a>

### TEST-00686 · test_room_cold.py

direkt · [`test_both_plans_apply_only_previous_evidence_and_leave_observe_unchanged`](../../../tests/test_room_cold.py#L154)

Eine ältere Probe verändert Schätzung und Temperaturbasis beider Neuplanungen gleichgerichtet. Reguläre Prognosen, Rücklaufkorrektur, gemeinsame Stundenplanung und Datenbank bleiben beim Abruf unverändert.

Prüfbezug · [REQ-PLN-0018](gesamt.md#REQ-PLN-0018)

Verwandt · [TEST-00684](nachweismatrix.md#TEST-00684)

<a id="TEST-00687"></a>

### TEST-00687 · test_room_cold.py

direkt · [`test_additive_schema_migration_strict_validation_and_retention`](../../../tests/test_room_cold.py#L180)

Die additive Migration erhält das Profil. Die Zahl der gespeicherten Einträge und ihre Lebensdauer sind begrenzt. Ungültige Datensätze werden bei der Anzeige übergangen und bei strenger Prüfung abgewiesen.

Prüfbezug · [REQ-PLN-0018](gesamt.md#REQ-PLN-0018)

Verwandt · [TEST-00685](nachweismatrix.md#TEST-00685) · [TEST-00690](nachweismatrix.md#TEST-00690) · [TEST-00691](nachweismatrix.md#TEST-00691)

<a id="TEST-00688"></a>

### TEST-00688 · test_room_cold.py

direkt · [`test_only_confirmed_short_off_gaps_before_start_get_half_weight`](../../../tests/test_room_cold.py#L204)

Nur eine beidseitig ausgeschaltete kurze Lücke vor dem Start zählt mit halbem Gewicht. Falsche Flanken, unsichere oder lange Ausfälle und rekonstruierte Fenster während des Starts sind ausgeschlossen.

Prüfbezug · [REQ-PLN-0018](gesamt.md#REQ-PLN-0018)

Verwandt · [TEST-00683](nachweismatrix.md#TEST-00683)

<a id="TEST-00689"></a>

### TEST-00689 · test_room_cold.py

direkt · [`test_late_binding_and_changed_or_old_outdoor_sensor_cannot_relabel_history`](../../../tests/test_room_cold.py#L233)

Spätere Bindungen überschreiben keine frühere Identität. Eine andere Außenquelle reduziert das Gewicht. Zu alte Wetterwerte entfallen, ein frischer Ersatz bleibt separat erkennbar.

Prüfbezug · [REQ-PLN-0018](gesamt.md#REQ-PLN-0018)

Verwandt · [TEST-00684](nachweismatrix.md#TEST-00684)

<a id="TEST-00690"></a>

### TEST-00690 · test_room_cold.py

direkt · [`test_shorter_private_retention_blocks_old_samples_before_and_after_expiry`](../../../tests/test_room_cold.py#L254)

Bei einem Tag Privatfrist ist ein 21 Stunden alter Start schon vor seiner Löschung für den neuen Lauf gesperrt. Stundenlauf und Bereinigung löschen abgelaufene Proben.

Prüfbezug · [REQ-PLN-0018](gesamt.md#REQ-PLN-0018)

Verwandt · [TEST-00684](nachweismatrix.md#TEST-00684) · [TEST-00687](nachweismatrix.md#TEST-00687)

<a id="TEST-00691"></a>

### TEST-00691 · test_p0_backup.py

direkt · [`test_private_cold_samples_roundtrip_migration_and_rejection`](../../../tests/test_p0_backup.py#L274)

Private Sicherung und Wiederherstellung erhalten gültige Proben und Dateirechte. Alte Datenbanken erhalten eine leere Tabelle. Ungültige Proben verhindern die Archivierung.

Prüfbezug · [REQ-PLN-0018](gesamt.md#REQ-PLN-0018)

Verwandt · [TEST-00685](nachweismatrix.md#TEST-00685) · [TEST-00687](nachweismatrix.md#TEST-00687)

<a id="TEST-00692"></a>

### TEST-00692 · test_room_presence.py

direkt · [`test_optional_roles_distinct_validated_and_pinned`](../../../tests/test_room_presence.py#L28)

Nur bei aktiver Neuplanung werden getrennte Melder und ein optionaler Wohnungsstatus akzeptiert. Doppelte Zuordnungen, Rollenkollisionen und unzulässige Gewichte scheitern. Die Messidentität bleibt erhalten.

Prüfbezug · [REQ-PLN-0019](gesamt.md#REQ-PLN-0019)

Verwandt · [TEST-00699](nachweismatrix.md#TEST-00699)

<a id="TEST-00693"></a>

### TEST-00693 · test_room_presence.py

direkt · [`test_overlaps_are_counted_once_and_future_changes_are_excluded`](../../../tests/test_room_presence.py#L56)

Überlappende Kontakte zählen in der Zone und wohnungsweit jeweils einmal. Änderungen genau am oder nach dem Abrufzeitpunkt gehen nicht ein.

Prüfbezug · [REQ-PLN-0019](gesamt.md#REQ-PLN-0019)

Verwandt · [TEST-00694](nachweismatrix.md#TEST-00694)

<a id="TEST-00694"></a>

### TEST-00694 · test_room_presence.py

direkt · [`test_household_status_is_not_a_room_count_and_vacation_conflict_is_neutral`](../../../tests/test_room_presence.py#L72)

Kurze Impulse und echte Bewegung bei gemeldeter Abwesenheit werden unterschieden. Ungültige Statuswerte und numerische Rohcodes sind kein Abwesenheitsnachweis.

Prüfbezug · [REQ-PLN-0019](gesamt.md#REQ-PLN-0019)

Verwandt · [TEST-00693](nachweismatrix.md#TEST-00693) · [TEST-00697](nachweismatrix.md#TEST-00697)

<a id="TEST-00695"></a>

### TEST-00695 · test_room_presence.py

direkt · [`test_recorder_status_and_motion_change_only_passive_replanning_once`](../../../tests/test_room_presence.py#L109)

Die zeitlich abgegrenzte Recorder-Evidenz ändert ausschließlich die Temperaturbasis beider Neuplanungen im berechneten Umfang, einschließlich Zwischenstunden und Ausklang. Datenbank, Stundenplan und reguläre Anzeige bleiben unverändert.

Prüfbezug · [REQ-PLN-0019](gesamt.md#REQ-PLN-0019)

Verwandt · [TEST-00696](nachweismatrix.md#TEST-00696)

<a id="TEST-00696"></a>

### TEST-00696 · test_room_presence.py

direkt · [`test_missing_or_interrupted_contact_keeps_the_whole_plan_available`](../../../tests/test_room_presence.py#L129)

Ein fehlender, verspäteter oder kurz ausgefallener Melder führt zu unveränderten Planungsvorschlägen bei verfügbarer Neuplanung.

Prüfbezug · [REQ-PLN-0019](gesamt.md#REQ-PLN-0019)

Verwandt · [TEST-00695](nachweismatrix.md#TEST-00695)

<a id="TEST-00697"></a>

### TEST-00697 · test_room_presence.py

direkt · [`test_recorded_status_expiry_and_outages_use_only_known_motion`](../../../tests/test_room_presence.py#L141)

Die explizite Altersgrenze und aufgezeichnete Ausfälle sperren einen alten Status. Die Melder bleiben nutzbar. Alle vier bekannten Zustände wirken wie spezifiziert.

Prüfbezug · [REQ-PLN-0019](gesamt.md#REQ-PLN-0019)

Verwandt · [TEST-00694](nachweismatrix.md#TEST-00694) · [TEST-00698](nachweismatrix.md#TEST-00698)

<a id="TEST-00698"></a>

### TEST-00698 · test_room_presence.py

direkt · [`test_newer_recorder_beats_old_snapshot_even_after_restart`](../../../tests/test_room_presence.py#L153)

Ein älterer Snapshot oder ein wiederhergestellter Wert verdrängt keine neuere Recorder-Messung. Eine sehr große gültige Altersgrenze lässt die reguläre Prognose bestehen.

Prüfbezug · [REQ-PLN-0019](gesamt.md#REQ-PLN-0019)

Verwandt · [TEST-00697](nachweismatrix.md#TEST-00697) · [TEST-00700](nachweismatrix.md#TEST-00700)

<a id="TEST-00699"></a>

### TEST-00699 · test_room_presence.py

direkt · [`test_private_backup_rejects_mismatched_detector_and_state`](../../../tests/test_room_presence.py#L173)

Ein falscher Domänenname, ein fehlerhafter Alias und ein falscher Werttyp verhindern die Übernahme ungültiger Präsenzbindungen einschließlich älterer Versionen.

Prüfbezug · [REQ-PLN-0019](gesamt.md#REQ-PLN-0019)

Verwandt · [TEST-00692](nachweismatrix.md#TEST-00692)

<a id="TEST-00700"></a>

### TEST-00700 · test_recorder_history.py

direkt · [`test_presence_excludes_restored_states_in_predecessor_and_history`](../../../tests/test_recorder_history.py#L728)

Der Recorder liefert für wiederhergestellte Zustände sowohl vor als auch innerhalb des Abfragezeitraums ausschließlich unbekannte Werte. Die anschließende echte Meldung bleibt erhalten.

Prüfbezug · [REQ-PLN-0019](gesamt.md#REQ-PLN-0019)

Verwandt · [TEST-00698](nachweismatrix.md#TEST-00698)

<a id="TEST-00701"></a>

### TEST-00701 · test_room_airing.py

direkt · [`test_option_requires_manual_recovery_and_separate_zones`](../../../tests/test_room_airing.py#L38)

Nur die boolesche Option mit manueller Erholung und getrennten Fensterkontakten in mehreren Zonen ist gültig. Die Signalrollen ändern sich nicht.

Prüfbezug · [REQ-PLN-0020](gesamt.md#REQ-PLN-0020)

Verwandt · [TEST-00708](nachweismatrix.md#TEST-00708)

<a id="TEST-00702"></a>

### TEST-00702 · test_room_airing.py

direkt · [`test_direct_overlaps_count_minutes_only_once_and_stop_at_local_close`](../../../tests/test_room_airing.py#L75)

Direkte Überlappungen zählen zeitlich vereinigt und je Zone einmal. Berührende und erst künftige Öffnungen bleiben unberücksichtigt.

Prüfbezug · [REQ-PLN-0020](gesamt.md#REQ-PLN-0020)

Verwandt · [TEST-00703](nachweismatrix.md#TEST-00703)

<a id="TEST-00703"></a>

### TEST-00703 · test_room_airing.py

direkt · [`test_gap_reopening_and_expiry_cannot_lend_an_earlier_shared_episode`](../../../tests/test_room_airing.py#L88)

Ende der örtlichen Frist, Wiederöffnung, Kontaktlücke und simulierte Fremdmeldung verhindern unberechtigte Übertragung der alten Lüftung.

Prüfbezug · [REQ-PLN-0020](gesamt.md#REQ-PLN-0020)

Verwandt · [TEST-00702](nachweismatrix.md#TEST-00702)

<a id="TEST-00704"></a>

### TEST-00704 · test_room_airing.py

direkt · [`test_recovery_replaces_the_old_dip_once_with_no_extra_floor_or_presence_credit`](../../../tests/test_room_airing.py#L102)

Der gemessene Restabfall ersetzt den alten Einbruch. Boden und Präsenz bleiben beim Vollstundenabruf einmal enthalten. Ohne Messbeleg ist der Zusatz null.

Prüfbezug · [REQ-PLN-0020](gesamt.md#REQ-PLN-0020)

Verwandt · [TEST-00705](nachweismatrix.md#TEST-00705) · [TEST-00709](nachweismatrix.md#TEST-00709) · [TEST-00710](nachweismatrix.md#TEST-00710)

<a id="TEST-00705"></a>

### TEST-00705 · test_room_airing.py

direkt · [`test_elapsed_hour_integrates_observations_and_open_window_gets_no_rebound`](../../../tests/test_room_airing.py#L125)

In der laufenden Stunde gilt der belegte Verlauf bis zum Abruf. Bei offenem Fenster gibt es keinen Erholungsvorschuss.

Prüfbezug · [REQ-PLN-0020](gesamt.md#REQ-PLN-0020)

Verwandt · [TEST-00704](nachweismatrix.md#TEST-00704) · [TEST-00709](nachweismatrix.md#TEST-00709)

<a id="TEST-00706"></a>

### TEST-00706 · test_room_airing.py

direkt · [`test_forecast_scenario_needs_common_intersection_and_respects_occupancy`](../../../tests/test_room_airing.py#L138)

Nur überlappende, zukünftig erwartete Öffnungen verschiedener CO₂-Quellen bilden eine Gruppe. Unklare Präsenz hebt die bedingte Vorschau nicht auf.

Prüfbezug · [REQ-PLN-0020](gesamt.md#REQ-PLN-0020)

Verwandt · [TEST-00707](nachweismatrix.md#TEST-00707)

<a id="TEST-00707"></a>

### TEST-00707 · test_room_airing.py

direkt · [`test_joint_preview_only_moves_reserve_and_preserves_protected_quarters`](../../../tests/test_room_airing.py#L161)

Die gemeinsame Reserve verwendet den früheren Beginn, wahrt die fünf geschützten Viertelstunden und erzeugt keine echte Erholungsfrist. Ruhiger Urlaub verhindert das Vorziehen.

Prüfbezug · [REQ-PLN-0020](gesamt.md#REQ-PLN-0020)

Verwandt · [TEST-00706](nachweismatrix.md#TEST-00706)

<a id="TEST-00708"></a>

### TEST-00708 · test_room_airing.py

direkt · [`test_report_preserves_the_journal_and_assigns_each_zone_its_own_deadline`](../../../tests/test_room_airing.py#L180)

Bei zwei versetzt schließenden Fenstern gelten eigene Fristen. Die offene Zone pausiert. Die gemeldete Korrektur entspricht in beiden Neuplanungen der Basisdifferenz. Journal und reguläre Ausgabe bleiben erhalten.

Prüfbezug · [REQ-PLN-0020](gesamt.md#REQ-PLN-0020)

Verwandt · [TEST-00701](nachweismatrix.md#TEST-00701) · [TEST-00709](nachweismatrix.md#TEST-00709)

<a id="TEST-00709"></a>

### TEST-00709 · test_room_airing.py

direkt · [`test_almost_complete_hour_excludes_already_measured_heat_weather_and_activity`](../../../tests/test_room_airing.py#L224)

Am Stundenende konvergiert das Ergebnis bei vollständigem Temperaturintegral auch mit Wärmeimpuls, Wetter und Präsenz zum Messwert. Ohne Integral bleibt der vergangene Modellanteil erhalten.

Prüfbezug · [REQ-PLN-0020](gesamt.md#REQ-PLN-0020)

Verwandt · [TEST-00704](nachweismatrix.md#TEST-00704) · [TEST-00705](nachweismatrix.md#TEST-00705) · [TEST-00708](nachweismatrix.md#TEST-00708)

<a id="TEST-00710"></a>

### TEST-00710 · test_room_airing.py

direkt · [`test_storage_diagnostic_matches_the_actual_contrast_after_reanchoring`](../../../tests/test_room_airing.py#L242)

Der ausgewiesene Bodenbeitrag entspricht nach der Erholungsanpassung der Differenz der Projektionen mit und ohne Speichereinfluss.

Prüfbezug · [REQ-PLN-0020](gesamt.md#REQ-PLN-0020)

Verwandt · [TEST-00704](nachweismatrix.md#TEST-00704)

<a id="TEST-00711"></a>

### TEST-00711 · test_room_rewarming.py

direkt · [`test_phases_and_closed_form_area`](../../../tests/test_room_rewarming.py#L13)

Drei stetige Abschnitte treffen die geschlossenen Referenzwerte und das analytische Integral.

Prüfbezug · [REQ-PLN-0021](gesamt.md#REQ-PLN-0021)

Verwandt · [TEST-00712](nachweismatrix.md#TEST-00712) · [TEST-00715](nachweismatrix.md#TEST-00715)

<a id="TEST-00712"></a>

### TEST-00712 · test_room_rewarming.py

direkt · [`test_repeated_forecast_does_not_restart_cooling_or_apply_age_twice`](../../../tests/test_room_rewarming.py#L25)

Eine erneute Ausgabe setzt die Kurve ohne zweite Nachkühlung fort und wahrt die absolute Zusatzgrenze von 0,5 K.

Prüfbezug · [REQ-PLN-0021](gesamt.md#REQ-PLN-0021)

Verwandt · [TEST-00711](nachweismatrix.md#TEST-00711) · [TEST-00713](nachweismatrix.md#TEST-00713)

<a id="TEST-00713"></a>

### TEST-00713 · test_room_rewarming.py

direkt · [`test_reanchor_on_actual_reading_with_no_previous_or_future_sample`](../../../tests/test_room_rewarming.py#L38)

Ein neuer Messwert wird ohne Kenntnis der Zukunft an der bereits erreichten Phase verankert.

Prüfbezug · [REQ-PLN-0021](gesamt.md#REQ-PLN-0021)

Verwandt · [TEST-00712](nachweismatrix.md#TEST-00712) · [TEST-00714](nachweismatrix.md#TEST-00714)

<a id="TEST-00714"></a>

### TEST-00714 · test_room_rewarming.py

direkt · [`test_unusable_age_or_missing_profile_keeps_hourly_half_life`](../../../tests/test_room_rewarming.py#L47)

Fehlendes oder ungültiges Alter sowie eine fehlende Kurve erhalten die 60-Minuten-Halbwertszeit.

Prüfbezug · [REQ-PLN-0021](gesamt.md#REQ-PLN-0021)

Verwandt · [TEST-00713](nachweismatrix.md#TEST-00713) · [TEST-00720](nachweismatrix.md#TEST-00720)

<a id="TEST-00715"></a>

### TEST-00715 · test_room_rewarming.py

direkt · [`test_measured_part_of_a_calendar_hour_is_never_integrated_again`](../../../tests/test_room_rewarming.py#L54)

Getrennte Integrale des noch künftigen Stundenteils und der Folgestunde stimmen mit numerischer Integration überein.

Prüfbezug · [REQ-PLN-0021](gesamt.md#REQ-PLN-0021)

Verwandt · [TEST-00711](nachweismatrix.md#TEST-00711) · [TEST-00720](nachweismatrix.md#TEST-00720)

<a id="TEST-00716"></a>

### TEST-00716 · test_room_rewarming.py

direkt · [`test_invalid_profiles_cannot_be_frozen`](../../../tests/test_room_rewarming.py#L64)

Unzulässige Zeitkonstanten, Bruchteile und nicht endliche Eingaben werden verworfen.

Prüfbezug · [REQ-PLN-0021](gesamt.md#REQ-PLN-0021)

Verwandt · [TEST-00717](nachweismatrix.md#TEST-00717) · [TEST-00718](nachweismatrix.md#TEST-00718) · [TEST-00719](nachweismatrix.md#TEST-00719)

<a id="TEST-00717"></a>

### TEST-00717 · test_room_rewarming.py

direkt · [`test_profiles_are_immutable`](../../../tests/test_room_rewarming.py#L75)

Ein eingefrorener Parametersatz lässt sich nicht nachträglich ändern.

Prüfbezug · [REQ-PLN-0021](gesamt.md#REQ-PLN-0021)

Verwandt · [TEST-00716](nachweismatrix.md#TEST-00716)

<a id="TEST-00718"></a>

### TEST-00718 · test_room_rewarming.py

direkt · [`test_bad_physical_values_are_rejected`](../../../tests/test_room_rewarming.py#L80)

Negative, nichtnumerische oder umgekehrte Intervallgrenzen und Defizite werden abgewiesen.

Prüfbezug · [REQ-PLN-0021](gesamt.md#REQ-PLN-0021)

Verwandt · [TEST-00716](nachweismatrix.md#TEST-00716)

<a id="TEST-00719"></a>

### TEST-00719 · test_room_rewarming.py

direkt · [`test_optional_shared_rewarming_profile_is_strict_and_passive`](../../../tests/test_room_rewarming.py#L96)

Die Option verlangt gemeinsame Lüftung und genau die fünf geprüften Parameter. Messrollen bleiben unverändert.

Prüfbezug · [REQ-PLN-0021](gesamt.md#REQ-PLN-0021)

Verwandt · [TEST-00716](nachweismatrix.md#TEST-00716) · [TEST-00720](nachweismatrix.md#TEST-00720)

<a id="TEST-00720"></a>

### TEST-00720 · test_room_rewarming.py

direkt · [`test_shared_rewarming_changes_only_future_recovery`](../../../tests/test_room_rewarming.py#L127)

Nur zukünftige Anteile der ersten beiden Stunden ändern sich nach örtlichem Schließen. Offene Fenster erhalten keinen Vorschuss.

Prüfbezug · [REQ-PLN-0020](gesamt.md#REQ-PLN-0020) · [REQ-PLN-0021](gesamt.md#REQ-PLN-0021)

Verwandt · [TEST-00714](nachweismatrix.md#TEST-00714) · [TEST-00715](nachweismatrix.md#TEST-00715) · [TEST-00719](nachweismatrix.md#TEST-00719)

<a id="TEST-00721"></a>

### TEST-00721 · test_comfort.py

direkt · [`test_offset_snapshot_week_boundary_and_grace`](../../../tests/test_comfort.py#L37)

Persönliche Abstände bleiben bei geänderten Defaults erhalten. Wochengrenze, Toleranzzeit und relative Verschiebung beziehen sich auf den richtigen Punkt.

Prüfbezug · [REQ-PLN-0022](gesamt.md#REQ-PLN-0022) · [REQ-PLN-0023](gesamt.md#REQ-PLN-0023)

Verwandt · [TEST-00725](nachweismatrix.md#TEST-00725) · [TEST-00732](nachweismatrix.md#TEST-00732)

<a id="TEST-00722"></a>

### TEST-00722 · test_comfort.py

direkt · [`test_repeated_on_stale_off_and_manual_replacement_are_exclusive`](../../../tests/test_comfort.py#L58)

Erneutes EIN verlängert den Lauf nicht. Altes AUS beendet keinen Nachfolger. Nach manuellem Ersatz gilt am exklusiven Ende wieder das Wochenband.

Prüfbezug · [REQ-PLN-0023](gesamt.md#REQ-PLN-0023) · [REQ-PLN-0024](gesamt.md#REQ-PLN-0024)

Verwandt · [TEST-00723](nachweismatrix.md#TEST-00723) · [TEST-00726](nachweismatrix.md#TEST-00726) · [TEST-00727](nachweismatrix.md#TEST-00727)

<a id="TEST-00723"></a>

### TEST-00723 · test_comfort.py

direkt · [`test_local_end_handles_summer_gap_and_both_autumn_occurrences`](../../../tests/test_comfort.py#L73)

Die feste Endzeit springt über fehlende Ortszeiten und berücksichtigt beide Vorkommen der wiederholten Stunde.

Prüfbezug · [REQ-PLN-0023](gesamt.md#REQ-PLN-0023)

Verwandt · [TEST-00722](nachweismatrix.md#TEST-00722) · [TEST-00734](nachweismatrix.md#TEST-00734)

<a id="TEST-00724"></a>

### TEST-00724 · test_comfort.py

direkt · [`test_reject_foreign_targets_unbounded_and_ambiguous_programs`](../../../tests/test_comfort.py#L83)

Fremde Zielentitäten, ungültige Laufzeiten, doppelte Punkte und Temperaturüberschreitungen werden abgelehnt.

Prüfbezug · [REQ-PLN-0022](gesamt.md#REQ-PLN-0022) · [REQ-PLN-0023](gesamt.md#REQ-PLN-0023) · [REQ-PLN-0024](gesamt.md#REQ-PLN-0024)

Verwandt · [TEST-00726](nachweismatrix.md#TEST-00726) · [TEST-00731](nachweismatrix.md#TEST-00731)

<a id="TEST-00725"></a>

### TEST-00725 · test_comfort.py

direkt · [`test_report_uses_only_active_band_without_mutating_forecasts_or_profile`](../../../tests/test_comfort.py#L97)

Der SHADOW-Bericht berücksichtigt die Ausnahme genau bis zum Ende und erhält ursprüngliche Profile und Vorgaben. Wochenpunkte und Programme ohne Maximum bleiben nach JSON-Rundlauf gültig.

Prüfbezug · [REQ-PLN-0022](gesamt.md#REQ-PLN-0022) · [REQ-PLN-0023](gesamt.md#REQ-PLN-0023) · [REQ-PLN-0042](gesamt.md#REQ-PLN-0042)

Verwandt · [TEST-00721](nachweismatrix.md#TEST-00721) · [TEST-00729](nachweismatrix.md#TEST-00729)

<a id="TEST-00726"></a>

### TEST-00726 · test_comfort.py

direkt · [`test_ha_program_switch_restores_expires_and_never_relays`](../../../tests/test_comfort.py#L126)

HA verweigert Fremdzugriff und veraltete Revisionen. Programmschalter spiegeln Start, Ablösung, Ablauf nach Reload und Löschung ohne weitere Stellaufrufe.

Prüfbezug · [REQ-PLN-0023](gesamt.md#REQ-PLN-0023) · [REQ-PLN-0024](gesamt.md#REQ-PLN-0024)

Verwandt · [TEST-00722](nachweismatrix.md#TEST-00722) · [TEST-00724](nachweismatrix.md#TEST-00724) · [TEST-00730](nachweismatrix.md#TEST-00730) · [TEST-00733](nachweismatrix.md#TEST-00733) · [TEST-00735](nachweismatrix.md#TEST-00735)

<a id="TEST-00727"></a>

### TEST-00727 · test_comfort.py

direkt · [`test_simultaneous_zones_keep_distinct_ends_and_restart_off`](../../../tests/test_comfort.py#L213)

Zwei Zonen mit gleicher Programm-ID behalten nach Vorlagenänderung und Neustart getrennte absolute Enden.

Prüfbezug · [REQ-PLN-0023](gesamt.md#REQ-PLN-0023) · [REQ-PLN-0024](gesamt.md#REQ-PLN-0024)

Verwandt · [TEST-00722](nachweismatrix.md#TEST-00722) · [TEST-00730](nachweismatrix.md#TEST-00730)

<a id="TEST-00728"></a>

### TEST-00728 · test_comfort.py

direkt · [`test_empty_zone_requires_explicit_baseline_and_forecast_only_is_unchanged`](../../../tests/test_comfort.py#L231)

Eine reine Prognosezone darf ein Band vorbereiten. Ohne bestätigte Heizwirkung verändert es keinen Plan.

Prüfbezug · [REQ-PLN-0022](gesamt.md#REQ-PLN-0022) · [REQ-PLN-0029](gesamt.md#REQ-PLN-0029)

Verwandt · [TEST-00729](nachweismatrix.md#TEST-00729)

<a id="TEST-00729"></a>

### TEST-00729 · test_comfort.py

direkt · [`test_profile_change_imports_new_baseline_and_preserves_personal_points`](../../../tests/test_comfort.py#L248)

Ein erstmals hinzugefügter Pflichtzeitplan liefert auch nach einer Defaults-Änderung die Grundwerte. Eigene Punkte bleiben bis zur Profilentfernung bestehen.

Prüfbezug · [REQ-PLN-0022](gesamt.md#REQ-PLN-0022)

Verwandt · [TEST-00725](nachweismatrix.md#TEST-00725) · [TEST-00728](nachweismatrix.md#TEST-00728) · [TEST-00731](nachweismatrix.md#TEST-00731)

<a id="TEST-00730"></a>

### TEST-00730 · test_comfort.py

direkt · [`test_deadlines_publish_while_another_report_holds_the_lock`](../../../tests/test_comfort.py#L272)

Unter blockierter Planung veröffentlichen zwei Programmschalter ihre getrennten Fristen. Die Bereinigung folgt nach Freigabe der Sperre.

Prüfbezug · [REQ-PLN-0024](gesamt.md#REQ-PLN-0024)

Verwandt · [TEST-00726](nachweismatrix.md#TEST-00726) · [TEST-00727](nachweismatrix.md#TEST-00727) · [TEST-00736](nachweismatrix.md#TEST-00736)

<a id="TEST-00731"></a>

### TEST-00731 · test_p0_backup.py

direkt · [`test_private_program_restore_without_external_targets`](../../../tests/test_p0_backup.py#L310)

Private Sicherung erhält Programm und Laufende, migriert alte Sicherungen und verwirft verwaiste Zonen und fremde Schaltziele.

Prüfbezug · [REQ-PLN-0023](gesamt.md#REQ-PLN-0023) · [REQ-PLN-0024](gesamt.md#REQ-PLN-0024)

Verwandt · [TEST-00724](nachweismatrix.md#TEST-00724) · [TEST-00729](nachweismatrix.md#TEST-00729)

<a id="TEST-00732"></a>

### TEST-00732 · test_heating_panel.mjs

direkt · [`OBSERVE comfort schedule edits absolute limits, moves boundaries, repeats points and copies defaults`](../../../tests/test_heating_panel.mjs#L232)

Der Browser verschiebt Grenzen, wiederholt Schaltpunkte und wahrt bestehende Abstände bei geänderten Vorgaben. Der Editor warnt bei unplausiblen Temperaturwechseln. Leer entfernt die Obergrenze. Unvollständige Zahlen verhindern das Speichern.

Prüfbezug · [REQ-PLN-0022](gesamt.md#REQ-PLN-0022) · [REQ-PLN-0042](gesamt.md#REQ-PLN-0042)

Verwandt · [TEST-00721](nachweismatrix.md#TEST-00721)

<a id="TEST-00733"></a>

### TEST-00733 · test_heating_panel.mjs

direkt · [`OBSERVE comfort presets use their own switch, validate delta, start, stop and preserve unsaved edits`](../../../tests/test_heating_panel.mjs#L306)

Die Programmoberfläche zeigt den eigenen Schalter nach Registrierung, prüft die Verschiebung und erhält offene Eingaben beim Starten und Stoppen.

Prüfbezug · [REQ-PLN-0023](gesamt.md#REQ-PLN-0023) · [REQ-PLN-0024](gesamt.md#REQ-PLN-0024)

Verwandt · [TEST-00726](nachweismatrix.md#TEST-00726) · [TEST-00736](nachweismatrix.md#TEST-00736)

<a id="TEST-00734"></a>

### TEST-00734 · test_heating_panel.mjs

direkt · [`OBSERVE comfort manual end uses the HA zone, rejects DST gaps and conflicts keep the draft`](../../../tests/test_heating_panel.mjs#L362)

Die befristete Änderung verwendet die HA-Zeitzone, lehnt fehlende Ortszeiten ab und behält bei einem Konflikt den Entwurf.

Prüfbezug · [REQ-PLN-0023](gesamt.md#REQ-PLN-0023)

Verwandt · [TEST-00723](nachweismatrix.md#TEST-00723)

<a id="TEST-00735"></a>

### TEST-00735 · test_heating_panel.mjs

direkt · [`OBSERVE comfort access is hidden from non-admins`](../../../tests/test_heating_panel.mjs#L401)

Nichtadministratoren sehen weder Wochenplan- noch Einrichtungsdialog und senden keinen Aufruf zur Programmverwaltung.

Prüfbezug · [REQ-PLN-0024](gesamt.md#REQ-PLN-0024) · [REQ-PLN-0025](gesamt.md#REQ-PLN-0025)

Verwandt · [TEST-00726](nachweismatrix.md#TEST-00726)

<a id="TEST-00736"></a>

### TEST-00736 · test_heating_panel.mjs

direkt · [`OBSERVE comfort refreshes at expiry without replacing the open draft`](../../../tests/test_heating_panel.mjs#L409)

Die aktuelle Anzeige folgt Ablauf, Minutenwechsel und Tab-Rückkehr, ohne den Entwurf zu überschreiben oder nach Schließen weiter abzufragen.

Prüfbezug · [REQ-PLN-0022](gesamt.md#REQ-PLN-0022) · [REQ-PLN-0024](gesamt.md#REQ-PLN-0024)

Verwandt · [TEST-00730](nachweismatrix.md#TEST-00730) · [TEST-00733](nachweismatrix.md#TEST-00733)

<a id="TEST-00737"></a>

### TEST-00737 · test_installation.py

direkt · [`test_scope_conflicts_abort_and_erase_temporary_hours`](../../../tests/test_installation.py#L89)

Eine geänderte Identität stoppt den Scan und entfernt temporäre Stunden.

Prüfbezug · [REQ-PLN-0025](gesamt.md#REQ-PLN-0025) · [REQ-PLN-0026](gesamt.md#REQ-PLN-0026)

Verwandt · [TEST-00742](nachweismatrix.md#TEST-00742)

<a id="TEST-00738"></a>

### TEST-00738 · test_installation.py

direkt · [`test_cancel_restart_and_atomic_review_keep_existing_ledger`](../../../tests/test_installation.py#L116)

Neustart setzt am unvollständigen Block an. Eine geprüfte Übernahme und Rückkehr erhalten das Prognosejournal.

Prüfbezug · [REQ-PLN-0026](gesamt.md#REQ-PLN-0026) · [REQ-PLN-0027](gesamt.md#REQ-PLN-0027)

Verwandt · [TEST-00743](nachweismatrix.md#TEST-00743) · [TEST-00790](nachweismatrix.md#TEST-00790) · [TEST-01046](nachweismatrix.md#TEST-01046)

<a id="TEST-00739"></a>

### TEST-00739 · test_installation.py

direkt · [`test_pause_resume_empty_and_reject_insufficient_hours`](../../../tests/test_installation.py#L166)

Leere Historie, angeforderte Pause und unzureichende Tage führen zu keiner Übernahme.

Prüfbezug · [REQ-PLN-0026](gesamt.md#REQ-PLN-0026) · [REQ-PLN-0027](gesamt.md#REQ-PLN-0027)

Verwandt · [TEST-00741](nachweismatrix.md#TEST-00741)

<a id="TEST-00740"></a>

### TEST-00740 · test_installation.py

direkt · [`test_proposal_never_admits_actions_or_ambiguous_hydraulics`](../../../tests/test_installation.py#L198)

Vorlagen erlauben weder Aktionen noch überlappende Zuständigkeit unabhängiger Zonen. Die gewählte Druckstufe bestimmt den Durchfluss. Leerwerte bleiben unbekannt und doppelte Vorgaben sind unzulässig.

Prüfbezug · [REQ-PLN-0025](gesamt.md#REQ-PLN-0025)

Verwandt · [TEST-00741](nachweismatrix.md#TEST-00741)

<a id="TEST-00741"></a>

### TEST-00741 · test_installation.py

direkt · [`test_real_ha_commissioning_requires_admin_and_confirms_registry_identity`](../../../tests/test_installation.py#L215)

Nur der HA-Administrator erhält Vorschläge und übernimmt die passenden Registry-Identitäten.

Prüfbezug · [REQ-PLN-0025](gesamt.md#REQ-PLN-0025) · [REQ-PLN-0027](gesamt.md#REQ-PLN-0027)

Verwandt · [TEST-00739](nachweismatrix.md#TEST-00739) · [TEST-00740](nachweismatrix.md#TEST-00740) · [TEST-00773](nachweismatrix.md#TEST-00773) · [TEST-00789](nachweismatrix.md#TEST-00789)

<a id="TEST-00742"></a>

### TEST-00742 · test_installation.py

direkt · [`test_restore_rejects_missing_progress_and_changed_recorder_scope`](../../../tests/test_installation.py#L276)

Ein unvollständiges Archiv kann nicht fortgesetzt werden. Ein geänderter Recorder-Umfang stoppt die Wiederaufnahme.

Prüfbezug · [REQ-PLN-0026](gesamt.md#REQ-PLN-0026)

Verwandt · [TEST-00737](nachweismatrix.md#TEST-00737)

<a id="TEST-00743"></a>

### TEST-00743 · test_installation.py

direkt · [`test_unproven_model_and_missing_rollback_target_are_rejected`](../../../tests/test_installation.py#L304)

Platzhalter oder fehlende Vorgänger sperren die Wiederherstellung. Eine geänderte Quelle blockiert die manuelle Übernahme.

Prüfbezug · [REQ-PLN-0027](gesamt.md#REQ-PLN-0027) · [REQ-PLN-0028](gesamt.md#REQ-PLN-0028)

Verwandt · [TEST-00738](nachweismatrix.md#TEST-00738)

<a id="TEST-00744"></a>

### TEST-00744 · test_installation.py

direkt · [`test_opted_in_comparison_waits_for_new_days_and_stops_on_scope_change`](../../../tests/test_installation.py#L368)

Nach Wiederanlauf beginnt genau eine fällige Prüfung. Neue Prüftage, Quellenwechsel und Beenden erhalten den richtigen Profilstand.

Prüfbezug · [REQ-PLN-0028](gesamt.md#REQ-PLN-0028)

Verwandt · [TEST-00745](nachweismatrix.md#TEST-00745) · [TEST-00794](nachweismatrix.md#TEST-00794)

<a id="TEST-00745"></a>

### TEST-00745 · test_installation.py

direkt · [`test_paired_automatic_update_and_reversion_change_only_temperature_models`](../../../tests/test_installation.py#L415)

Bei ausreichendem Gewinn ändert sich nur das Temperaturmodell. Gewinnt der eingefrorene Vorgänger, hat die Rücknahme Vorrang.

Prüfbezug · [REQ-PLN-0028](gesamt.md#REQ-PLN-0028)

Verwandt · [TEST-00744](nachweismatrix.md#TEST-00744) · [TEST-00794](nachweismatrix.md#TEST-00794)

<a id="TEST-00746"></a>

### TEST-00746 · test_installation_history.py

direkt · [`test_inventory_reads_only_eligible_identity_ranges_and_preserves_old_means`](../../../tests/test_installation_history.py#L127)

Das Inventar begrenzt Rohzeit und Statistik auf zulässige Identitäten.

Prüfbezug · [REQ-PLN-0026](gesamt.md#REQ-PLN-0026)

Verwandt · [TEST-00755](nachweismatrix.md#TEST-00755) · [TEST-01043](nachweismatrix.md#TEST-01043) · [TEST-01044](nachweismatrix.md#TEST-01044) · [TEST-01045](nachweismatrix.md#TEST-01045)

<a id="TEST-00747"></a>

### TEST-00747 · test_installation_history.py

direkt · [`test_integrates_joint_duty_temperature_units_contacts_and_gaps`](../../../tests/test_installation_history.py#L161)

Gemeinsame Anforderung, Temperaturumrechnung, Kontakte und fehlende Zeitanteile werden getrennt ausgewertet.

Prüfbezug · [REQ-PLN-0026](gesamt.md#REQ-PLN-0026)

Verwandt · [TEST-00748](nachweismatrix.md#TEST-00748)

<a id="TEST-00748"></a>

### TEST-00748 · test_installation_history.py

direkt · [`test_chunking_preserves_predecessors_and_flow_settling`](../../../tests/test_installation_history.py#L192)

Blockgrenzen ändern weder Vorgänger noch Einschwingen der Messwerte.

Prüfbezug · [REQ-PLN-0026](gesamt.md#REQ-PLN-0026)

Verwandt · [TEST-00747](nachweismatrix.md#TEST-00747)

<a id="TEST-00749"></a>

### TEST-00749 · test_installation_history.py

direkt · [`test_rejects_stale_conflicting_restored_and_missing_values_even_with_means`](../../../tests/test_installation_history.py#L213)

Ungültige, überalterte, widersprüchliche und wiederhergestellte Werte werden nicht mit Stundenmitteln verdeckt.

Prüfbezug · [REQ-PLN-0026](gesamt.md#REQ-PLN-0026)

Verwandt · [TEST-00750](nachweismatrix.md#TEST-00750)

<a id="TEST-00750"></a>

### TEST-00750 · test_installation_history.py

direkt · [`test_recorder_restart_breaks_event_holds_without_a_new_observation`](../../../tests/test_installation_history.py#L233)

Ein Neustart unterbricht einen gehaltenen Wert bis zum neuen Nachweis.

Prüfbezug · [REQ-PLN-0026](gesamt.md#REQ-PLN-0026)

Verwandt · [TEST-00749](nachweismatrix.md#TEST-00749)

<a id="TEST-00751"></a>

### TEST-00751 · test_installation_history.py

direkt · [`test_scope_filters_replacements_revisions_and_recorder_changes`](../../../tests/test_installation_history.py#L245)

Filter, Austausch und Revisionswechsel ändern den wirksamen Recorder-Umfang.

Prüfbezug · [REQ-PLN-0025](gesamt.md#REQ-PLN-0025) · [REQ-PLN-0026](gesamt.md#REQ-PLN-0026)

Verwandt · [TEST-00752](nachweismatrix.md#TEST-00752)

<a id="TEST-00752"></a>

### TEST-00752 · test_installation_history.py

direkt · [`test_rename_and_effective_time_bound_raw_and_statistics`](../../../tests/test_installation_history.py#L283)

Umbenennung und Wirksamkeitsbeginn begrenzen Rohdaten und Statistiken.

Prüfbezug · [REQ-PLN-0026](gesamt.md#REQ-PLN-0026)

Verwandt · [TEST-00751](nachweismatrix.md#TEST-00751)

<a id="TEST-00753"></a>

### TEST-00753 · test_installation_history.py

direkt · [`test_invalid_ranges_and_unsupported_measurements`](../../../tests/test_installation_history.py#L304)

Ungültige Zeitfenster und unbekannte Einheiten liefern keine verwendbaren Messungen.

Prüfbezug · [REQ-PLN-0026](gesamt.md#REQ-PLN-0026)

Verwandt · [TEST-00754](nachweismatrix.md#TEST-00754)

<a id="TEST-00754"></a>

### TEST-00754 · test_installation_history.py

direkt · [`test_statistics_require_the_correct_semantics_and_full_hour`](../../../tests/test_installation_history.py#L327)

Nur vollständige Stunden mit geeigneter Statistiksemantik liefern Ersatzmittel.

Prüfbezug · [REQ-PLN-0026](gesamt.md#REQ-PLN-0026)

Verwandt · [TEST-00753](nachweismatrix.md#TEST-00753)

<a id="TEST-00755"></a>

### TEST-00755 · test_installation_history.py

direkt · [`test_queries_real_recorder_in_isolated_home_assistant`](../../../tests/test_installation_history.py#L340)

Ein isolierter HA-Recorder liefert echte Messzeilen über die produktive Abfrage.

Prüfbezug · [REQ-PLN-0026](gesamt.md#REQ-PLN-0026)

Verwandt · [TEST-00746](nachweismatrix.md#TEST-00746)

<a id="TEST-00756"></a>

### TEST-00756 · test_installation_fit.py

direkt · [`test_fit_recovers_distinct_valve_responses_and_valid_v2_without_modification`](../../../tests/test_installation_fit.py#L54)

Unabhängige Ventilwirkungen werden mit einem gültigen V2-Ergebnis wiedergefunden. Die Eingabe bleibt unverändert.

Prüfbezug · [REQ-PLN-0027](gesamt.md#REQ-PLN-0027)

Verwandt · [TEST-00759](nachweismatrix.md#TEST-00759)

<a id="TEST-00757"></a>

### TEST-00757 · test_installation_fit.py

direkt · [`test_chronological_selection_never_sees_test_targets_or_bridges_target_boundaries`](../../../tests/test_installation_fit.py#L76)

Neue Testtemperaturen ändern die Modellwahl nicht und die Zielstunden überschreiten keine Prüfschnitte.

Prüfbezug · [REQ-PLN-0027](gesamt.md#REQ-PLN-0027)

Verwandt · [TEST-00758](nachweismatrix.md#TEST-00758)

<a id="TEST-00758"></a>

### TEST-00758 · test_installation_fit.py

direkt · [`test_paired_errors_use_exactly_the_same_hours_and_known_activity`](../../../tests/test_installation_fit.py#L93)

Vergleichsfehler beziehen sich auf dieselben Stunden, unbekannte Anforderung wird nicht als Heizpause ausgewiesen.

Prüfbezug · [REQ-PLN-0027](gesamt.md#REQ-PLN-0027)

Verwandt · [TEST-00757](nachweismatrix.md#TEST-00757)

<a id="TEST-00759"></a>

### TEST-00759 · test_installation_fit.py

direkt · [`test_shared_valve_is_one_group_and_coupled_distinct_valves_are_not_identifiable`](../../../tests/test_installation_fit.py#L117)

Gemeinsame Ventile erhalten nur eine Wirkung. Stets gekoppelte Ausgänge ergeben keinen Einzelbeleg.

Prüfbezug · [REQ-PLN-0027](gesamt.md#REQ-PLN-0027)

Verwandt · [TEST-00756](nachweismatrix.md#TEST-00756)

<a id="TEST-00760"></a>

### TEST-00760 · test_installation_fit.py

direkt · [`test_missing_days_and_unknown_window_fraction_cannot_silently_bridge_history`](../../../tests/test_installation_fit.py#L132)

Tageslücken und unbekannte Fensterzeiten unterbrechen die Vorgeschichte.

Prüfbezug · [REQ-PLN-0027](gesamt.md#REQ-PLN-0027)

Verwandt · [TEST-00761](nachweismatrix.md#TEST-00761)

<a id="TEST-00761"></a>

### TEST-00761 · test_installation_fit.py

direkt · [`test_short_flat_unheated_and_ventilated_histories_keep_evidence_without_a_fabricated_gain`](../../../tests/test_installation_fit.py#L159)

Kurze, unveränderliche, ungeheizte oder belüftete Reihen ergeben keine unbelegte Wirkungsfreigabe.

Prüfbezug · [REQ-PLN-0027](gesamt.md#REQ-PLN-0027)

Verwandt · [TEST-00760](nachweismatrix.md#TEST-00760)

<a id="TEST-00762"></a>

### TEST-00762 · test_installation_fit.py

direkt · [`test_alignment_cancellation_and_offset_changes`](../../../tests/test_installation_fit.py#L218)

Zeitversatz, Unterbrechung und fehlerhafte Ausrichtung werden bei der Schätzung berücksichtigt.

Prüfbezug · [REQ-PLN-0027](gesamt.md#REQ-PLN-0027)

Verwandt · [TEST-00764](nachweismatrix.md#TEST-00764)

<a id="TEST-00763"></a>

### TEST-00763 · test_installation_fit.py

direkt · [`test_unexcited_valve_does_not_hide_an_independent_gain_or_create_a_partial_profile`](../../../tests/test_installation_fit.py#L232)

Ein unbelegtes Ventil lässt die Diagnose eines unabhängigen Ventils zu und blockiert die unvollständige SHADOW-Übernahme.

Prüfbezug · [REQ-PLN-0027](gesamt.md#REQ-PLN-0027)

Verwandt · [TEST-00765](nachweismatrix.md#TEST-00765)

<a id="TEST-00764"></a>

### TEST-00764 · test_installation_fit.py

direkt · [`test_bad_sensor_spikes_and_unbounded_old_gains_cannot_corrupt_evidence`](../../../tests/test_installation_fit.py#L246)

Ausreißer und übergroße Vorgängerkoeffizienten ergeben keine ungültige Vergleichsevidenz.

Prüfbezug · [REQ-PLN-0027](gesamt.md#REQ-PLN-0027)

Verwandt · [TEST-00762](nachweismatrix.md#TEST-00762)

<a id="TEST-00765"></a>

### TEST-00765 · test_installation_fit.py

direkt · [`test_unphysical_gain_or_missing_holdout_heating_does_not_yield_a_shadow_profile`](../../../tests/test_installation_fit.py#L258)

Unphysikalische Gewinne oder fehlende unabhängige Heiztage sperren die SHADOW-Wirkung.

Prüfbezug · [REQ-PLN-0027](gesamt.md#REQ-PLN-0027)

Verwandt · [TEST-00763](nachweismatrix.md#TEST-00763)

<a id="TEST-00766"></a>

### TEST-00766 · test_installation_policy.py

direkt · [`test_new_test_block_starts_strictly_after_last_evidence_even_at_midnight`](../../../tests/test_installation_policy.py#L38)

Der neue Testbeginn liegt streng nach dem Evidenzende. Mitternacht und Zeitzonenversatz werden korrekt getrennt.

Prüfbezug · [REQ-PLN-0028](gesamt.md#REQ-PLN-0028)

Verwandt · [TEST-00767](nachweismatrix.md#TEST-00767)

<a id="TEST-00767"></a>

### TEST-00767 · test_installation_policy.py

direkt · [`test_automatic_selection_requires_a_fresh_bound_comparison_and_never_copies_shadow`](../../../tests/test_installation_policy.py#L57)

Nur ein unveränderter gepaarter Beleg erlaubt neue Koeffizienten. SHADOW bleibt erhalten.

Prüfbezug · [REQ-PLN-0028](gesamt.md#REQ-PLN-0028)

Verwandt · [TEST-00766](nachweismatrix.md#TEST-00766) · [TEST-00772](nachweismatrix.md#TEST-00772) · [TEST-00793](nachweismatrix.md#TEST-00793)

<a id="TEST-00768"></a>

### TEST-00768 · test_installation_policy.py

direkt · [`test_missing_or_unpaired_errors_never_allow_selection`](../../../tests/test_installation_policy.py#L79)

Fehlende oder nicht paarweise belegte Fehler sperren den automatischen Wechsel.

Prüfbezug · [REQ-PLN-0028](gesamt.md#REQ-PLN-0028)

Verwandt · [TEST-00769](nachweismatrix.md#TEST-00769)

<a id="TEST-00769"></a>

### TEST-00769 · test_installation_policy.py

direkt · [`test_activity_drift_and_each_horizon_guard_are_independent`](../../../tests/test_installation_policy.py#L90)

Heiz- und Ruheanteile sowie jeder einzelne Horizont können die Übernahme verhindern.

Prüfbezug · [REQ-PLN-0028](gesamt.md#REQ-PLN-0028)

Verwandt · [TEST-00768](nachweismatrix.md#TEST-00768)

<a id="TEST-00770"></a>

### TEST-00770 · test_installation_policy.py

direkt · [`test_rollback_uses_only_complete_post_release_history_and_paired_real_targets`](../../../tests/test_installation_policy.py#L123)

Die Rücknahme verwendet nur vollständige neue Vergleichsstunden ab Freigabe und unveränderte Profile.

Prüfbezug · [REQ-PLN-0028](gesamt.md#REQ-PLN-0028)

Verwandt · [TEST-00771](nachweismatrix.md#TEST-00771)

<a id="TEST-00771"></a>

### TEST-00771 · test_installation_policy.py

direkt · [`test_replay_rejects_stale_profiles_missing_activity_and_insufficient_or_worse_evidence`](../../../tests/test_installation_policy.py#L145)

Falsche Zuordnung, fehlende Aktivität und schlechtere Alternativen verhindern die Rücknahme.

Prüfbezug · [REQ-PLN-0028](gesamt.md#REQ-PLN-0028)

Verwandt · [TEST-00770](nachweismatrix.md#TEST-00770)

<a id="TEST-00772"></a>

### TEST-00772 · test_installation_policy.py

direkt · [`test_new_round_reserves_later_targets_and_does_not_accept_missing_selection_or_false_day_counts`](../../../tests/test_installation_policy.py#L166)

Eine Folgeprüfung reserviert neue Ziele und verwirft fehlende Auswahldaten oder inkonsistente Tageszahlen.

Prüfbezug · [REQ-PLN-0028](gesamt.md#REQ-PLN-0028)

Verwandt · [TEST-00767](nachweismatrix.md#TEST-00767)

<a id="TEST-00773"></a>

### TEST-00773 · test_installation_end_to_end.py

direkt · [`test_recorder_commissioning_over_authenticated_websocket`](../../../tests/test_installation_end_to_end.py#L96)

Authentifizierte HA-Sitzungen prüfen 480 Stunden, fünf Prognosehorizonte, Rechte, Neuladen und die neue Bindungsgrenze. Die ungeeignete Pilotprobe bleibt passiv gesperrt.

Prüfbezug · [REQ-PLN-0025](gesamt.md#REQ-PLN-0025) · [REQ-PLN-0026](gesamt.md#REQ-PLN-0026) · [REQ-PLN-0027](gesamt.md#REQ-PLN-0027) · [REQ-PLN-0028](gesamt.md#REQ-PLN-0028) · [REQ-PLN-0030](gesamt.md#REQ-PLN-0030)

Verwandt · [TEST-00741](nachweismatrix.md#TEST-00741)

<a id="TEST-00774"></a>

### TEST-00774 · test_room_timeline.py

direkt · [`test_short_band_grace_and_duration_weighted_deficits_without_new_measurements`](../../../tests/test_room_timeline.py#L51)

Ein kurzes Band erzeugt zur Fälligkeit ein Ziel und zeitgewichtet das Defizit ohne zusätzliche Messungen.

Prüfbezug · [REQ-PLN-0029](gesamt.md#REQ-PLN-0029)

Verwandt · [TEST-00775](nachweismatrix.md#TEST-00775) · [TEST-00792](nachweismatrix.md#TEST-00792)

<a id="TEST-00775"></a>

### TEST-00775 · test_room_timeline.py

direkt · [`test_off_grid_start_interpolates_from_the_reading_to_the_next_future_midpoint`](../../../tests/test_room_timeline.py#L75)

Zwischen den Stunden beginnt die Interpolation beim aktuellen Messwert und setzt an der nächsten zukünftigen Stundenmitte an.

Prüfbezug · [REQ-PLN-0029](gesamt.md#REQ-PLN-0029)

Verwandt · [TEST-00774](nachweismatrix.md#TEST-00774)

<a id="TEST-00776"></a>

### TEST-00776 · test_room_timeline.py

direkt · [`test_manual_override_ends_exclusively_and_supersedes_intermediate_weekly_deadlines`](../../../tests/test_room_timeline.py#L84)

Eine Ausnahme verdrängt die zwischenzeitliche Wochenfrist und endet exklusiv.

Prüfbezug · [REQ-PLN-0023](gesamt.md#REQ-PLN-0023) · [REQ-PLN-0029](gesamt.md#REQ-PLN-0029)

Verwandt · [TEST-00777](nachweismatrix.md#TEST-00777)

<a id="TEST-00777"></a>

### TEST-00777 · test_room_timeline.py

direkt · [`test_one_minute_preset_cannot_receive_heat_from_later_quarters`](../../../tests/test_room_timeline.py#L100)

Ein einminütiges Programm erhält keinen Wärmeeintrag von späteren Viertelstunden.

Prüfbezug · [REQ-PLN-0023](gesamt.md#REQ-PLN-0023) · [REQ-PLN-0029](gesamt.md#REQ-PLN-0029)

Verwandt · [TEST-00776](nachweismatrix.md#TEST-00776)

<a id="TEST-00778"></a>

### TEST-00778 · test_room_timeline.py

direkt · [`test_two_minute_maximum_restricts_current_day_and_the_joint_thermal_tail`](../../../tests/test_room_timeline.py#L116)

Ein zweiminütiges Maximum begrenzt den Tagesplan und die gemeinsame Nachwärme am Folgetag.

Prüfbezug · [REQ-PLN-0029](gesamt.md#REQ-PLN-0029)

Verwandt · [TEST-00780](nachweismatrix.md#TEST-00780)

<a id="TEST-00779"></a>

### TEST-00779 · test_room_timeline.py

direkt · [`test_civil_transitions_and_grace_use_distinct_elapsed_instants`](../../../tests/test_room_timeline.py#L130)

Sommerzeitwechsel und Toleranzfristen bleiben auf der absoluten Zeitachse eindeutig.

Prüfbezug · [REQ-PLN-0029](gesamt.md#REQ-PLN-0029)

Verwandt · [TEST-00781](nachweismatrix.md#TEST-00781)

<a id="TEST-00780"></a>

### TEST-00780 · test_room_timeline.py

direkt · [`test_stable_travel_uses_only_elapsed_stroke_at_a_deadline_and_retains_attained_minimum`](../../../tests/test_room_timeline.py#L141)

Bis zur Frist zählt nur der erreichte Ventilhub. Die stabile Alternative erhält erreichte Minima.

Prüfbezug · [REQ-PLN-0029](gesamt.md#REQ-PLN-0029)

Verwandt · [TEST-00778](nachweismatrix.md#TEST-00778)

<a id="TEST-00781"></a>

### TEST-00781 · test_room_timeline.py

direkt · [`test_ventilation_relief_and_interpolation_never_grant_extra_ceiling`](../../../tests/test_room_timeline.py#L157)

Lüftungserholung und Interpolation geben keinen zusätzlichen Spielraum über dem Maximum frei.

Prüfbezug · [REQ-PLN-0029](gesamt.md#REQ-PLN-0029)

Verwandt · [TEST-00779](nachweismatrix.md#TEST-00779)

<a id="TEST-00782"></a>

### TEST-00782 · test_room_timeline.py

direkt · [`test_pilot_limits_are_ephemeral_and_require_a_response_and_weekly_program`](../../../tests/test_room_timeline.py#L174)

Temporäre Pilotgrenzen erfordern geprüfte Wirkung und Programm. Die gespeicherte Konfiguration bleibt unverändert.

Prüfbezug · [REQ-PLN-0029](gesamt.md#REQ-PLN-0029) · [REQ-PLN-0030](gesamt.md#REQ-PLN-0030)

Verwandt · [TEST-00783](nachweismatrix.md#TEST-00783)

<a id="TEST-00783"></a>

### TEST-00783 · test_room_pilot.py

direkt · [`test_full_synthetic_plan_rehearses_exact_first_hour_abort_and_outage_without_writes`](../../../tests/test_room_pilot.py#L55)

Eine aktuelle synthetische Gesamtplanung prüft die erste Stunde samt Abbruch und Überwachungsausfall ohne Anlagenzugriffe.

Prüfbezug · [REQ-PLN-0030](gesamt.md#REQ-PLN-0030)

Verwandt · [TEST-00782](nachweismatrix.md#TEST-00782) · [TEST-00788](nachweismatrix.md#TEST-00788) · [TEST-00791](nachweismatrix.md#TEST-00791) · [TEST-00793](nachweismatrix.md#TEST-00793)

<a id="TEST-00784"></a>

### TEST-00784 · test_room_pilot.py

direkt · [`test_only_current_strongest_plan_is_eligible_even_if_a_weaker_plan_is_present`](../../../tests/test_room_pilot.py#L84)

Nur die aktuelle stärkste konfigurierte Planstufe darf die Probe liefern.

Prüfbezug · [REQ-PLN-0030](gesamt.md#REQ-PLN-0030)

Verwandt · [TEST-00785](nachweismatrix.md#TEST-00785)

<a id="TEST-00785"></a>

### TEST-00785 · test_room_pilot.py

direkt · [`test_real_shared_valve_is_counted_once_but_duplicates_across_zones_are_blocked`](../../../tests/test_room_pilot.py#L97)

Gemeinsames Ventil einer Zone zählt einmal. Doppelte Besitzer verschiedener Zonen sperren die Probe.

Prüfbezug · [REQ-PLN-0030](gesamt.md#REQ-PLN-0030)

Verwandt · [TEST-00784](nachweismatrix.md#TEST-00784)

<a id="TEST-00786"></a>

### TEST-00786 · test_room_pilot.py

direkt · [`test_unselected_room_or_unmapped_branch_never_disappears_from_pump_scope`](../../../tests/test_room_pilot.py#L117)

Unberücksichtigte Anforderungen und besitzerlose Zweige bleiben im Pumpenumfang sichtbar.

Prüfbezug · [REQ-PLN-0030](gesamt.md#REQ-PLN-0030)

Verwandt · [TEST-00787](nachweismatrix.md#TEST-00787)

<a id="TEST-00787"></a>

### TEST-00787 · test_room_pilot.py

direkt · [`test_timing_flow_and_interlocks_are_derived_from_current_intervals`](../../../tests/test_room_pilot.py#L150)

Laufzeiten, Durchfluss und Verriegelung werden aus den aktuellen Intervallen abgeleitet.

Prüfbezug · [REQ-PLN-0030](gesamt.md#REQ-PLN-0030)

Verwandt · [TEST-00786](nachweismatrix.md#TEST-00786)

<a id="TEST-00788"></a>

### TEST-00788 · test_room_pilot.py

direkt · [`test_injected_permissions_invalid_intervals_and_bad_sensor_state_fail_closed`](../../../tests/test_room_pilot.py#L166)

Eingeschleuste Freigaben, ungültige Zeitfolgen und unklare Sensoren ermöglichen keine Probe.

Prüfbezug · [REQ-PLN-0030](gesamt.md#REQ-PLN-0030)

Verwandt · [TEST-00783](nachweismatrix.md#TEST-00783)

<a id="TEST-00789"></a>

### TEST-00789 · test_heating_panel.mjs

direkt · [`OBSERVE installation confirms identities and ages before scanning and can pause`](../../../tests/test_heating_panel.mjs#L2657)

Der Dialog sendet nach Bestätigung exakt die ausgewählten Identitäten und Fühlerfristen, zeigt Abdeckung und pausiert.

Prüfbezug · [REQ-PLN-0025](gesamt.md#REQ-PLN-0025) · [REQ-PLN-0026](gesamt.md#REQ-PLN-0026)

Verwandt · [TEST-00741](nachweismatrix.md#TEST-00741)

<a id="TEST-00790"></a>

### TEST-00790 · test_heating_panel.mjs

direkt · [`OBSERVE installation distinguishes held-out evidence and applies only explicit zones`](../../../tests/test_heating_panel.mjs#L2713)

Der Browser kennzeichnet unvollständige und schwächere Prognosen und übernimmt nur die bewusst ausgewählte Zone.

Prüfbezug · [REQ-PLN-0027](gesamt.md#REQ-PLN-0027) · [REQ-PLN-0028](gesamt.md#REQ-PLN-0028)

Verwandt · [TEST-00738](nachweismatrix.md#TEST-00738)

<a id="TEST-00791"></a>

### TEST-00791 · test_heating_panel.mjs

direkt · [`OBSERVE installation dry run requires site limits and reports blocked plans without commands`](../../../tests/test_heating_panel.mjs#L2760)

Die virtuelle Probe verlangt die Anlagenannahmen und zeigt Plan- und Standortlücken getrennt.

Prüfbezug · [REQ-PLN-0030](gesamt.md#REQ-PLN-0030)

Verwandt · [TEST-00783](nachweismatrix.md#TEST-00783)

<a id="TEST-00792"></a>

### TEST-00792 · test_heating_panel.mjs

direkt · [`OBSERVE installation shows short comfort intervals and their interpolated deviations`](../../../tests/test_heating_panel.mjs#L2785)

Die Karte zeigt kurze Intervalle mit Quelle, exakten Grenzen und interpolierten Defiziten.

Prüfbezug · [REQ-PLN-0029](gesamt.md#REQ-PLN-0029)

Verwandt · [TEST-00774](nachweismatrix.md#TEST-00774)

<a id="TEST-00793"></a>

### TEST-00793 · test_room_pilot.py

direkt · [`test_forecast_update_keeps_the_separately_proven_valve_response`](../../../tests/test_room_pilot.py#L188)

Ein reiner Temperaturwechsel erhält den getrennten Ventilnachweis. Unzureichende unabhängige Anregung bleibt als offene Heizwirkung erkennbar.

Prüfbezug · [REQ-PLN-0028](gesamt.md#REQ-PLN-0028) · [REQ-PLN-0030](gesamt.md#REQ-PLN-0030)

Verwandt · [TEST-00767](nachweismatrix.md#TEST-00767) · [TEST-00783](nachweismatrix.md#TEST-00783) · [TEST-00794](nachweismatrix.md#TEST-00794)

<a id="TEST-00794"></a>

### TEST-00794 · test_installation.py

direkt · [`test_automatic_promotion_survives_reload_and_preserves_original_gain_evidence`](../../../tests/test_installation.py#L449)

Ein neuer Temperaturverlauf führt zur automatischen Übernahme auf späteren Tagen. Neustart und Rücknahme bewahren den Vorgänger und getrennte Heizbelege.

Prüfbezug · [REQ-PLN-0028](gesamt.md#REQ-PLN-0028) · [REQ-PLN-0030](gesamt.md#REQ-PLN-0030)

Verwandt · [TEST-00744](nachweismatrix.md#TEST-00744) · [TEST-00745](nachweismatrix.md#TEST-00745) · [TEST-00793](nachweismatrix.md#TEST-00793)

<a id="TEST-00795"></a>

### TEST-00795 · test_m1_ha.py

direkt · [`HeatingEditorTest.test_observe_switch_retains_only_the_route_across_the_unloaded_gap`](../../../tests/test_m1_ha.py#L149)

Beim Wechsel bleibt derselbe HA-Menüeintrag verfügbar. Im entladenen Zwischenzustand scheitern Abruf und Steuerung, nach dem Laden bleibt die Steuerung gesperrt. Reguläres Entladen entfernt den Eintrag.

Prüfbezug · [REQ-SAFE-0001](gesamt.md#REQ-SAFE-0001)

Verwandt · [TEST-00005](nachweismatrix.md#TEST-00005)

<a id="TEST-00796"></a>

### TEST-00796 · test_m1_ha.py

direkt · [`HeatingEditorTest.test_failed_observe_reload_removes_the_retained_route`](../../../tests/test_m1_ha.py#L176)

Scheitert das Neuladen, bleiben weder eine Panelroute noch ein Zugriff auf die Steuerung zurück.

Prüfbezug · [REQ-SAFE-0001](gesamt.md#REQ-SAFE-0001)

Verwandt · [TEST-00005](nachweismatrix.md#TEST-00005)

<a id="TEST-00797"></a>

### TEST-00797 · test_heating_panel.mjs

thematisch · [`OBSERVE first read retries not_loaded only on a poll without replaying commands`](../../../tests/test_heating_panel.mjs#L2803)

Nach not_loaded wiederholt das Panel bei der nächsten Statusabfrage nur den Lesezugriff. Zustandsmeldungen und fehlende Rechte lösen keine Wiederholung aus.

Prüfbezug · [REQ-SAFE-0001](gesamt.md#REQ-SAFE-0001)

Verwandt · [TEST-00005](nachweismatrix.md#TEST-00005) · [TEST-00798](nachweismatrix.md#TEST-00798)

<a id="TEST-00798"></a>

### TEST-00798 · test_heating_panel.mjs

thematisch · [`OBSERVE retained view drops obsolete simulation revision and draft warnings`](../../../tests/test_heating_panel.mjs#L2843)

Der erhaltene Menüeintrag zeigt OBSERVE ohne Simulationsnavigation und ohne Konfliktmeldung eines veralteten Simulationsentwurfs.

Prüfbezug · [REQ-SAFE-0001](gesamt.md#REQ-SAFE-0001)

Verwandt · [TEST-00005](nachweismatrix.md#TEST-00005) · [TEST-00797](nachweismatrix.md#TEST-00797)

<a id="TEST-00799"></a>

### TEST-00799 · test_starter_model.py

direkt · [`test_empty_and_quiet_history_make_the_assumptions_explicit`](../../../tests/test_starter_model.py#L42)

Ohne Messwerte sind Heizwirkung und Drift Annahmen. Zwei ruhige Stunden liefern einen beobachteten Trend ohne neue Heizwirkung.

Prüfbezug · [REQ-PLN-0033](gesamt.md#REQ-PLN-0033)

Verwandt · [TEST-00800](nachweismatrix.md#TEST-00800)

<a id="TEST-00800"></a>

### TEST-00800 · test_starter_model.py

direkt · [`test_one_hour_updates_weakly_then_is_counted_once_after_the_tail`](../../../tests/test_starter_model.py#L55)

Ein vollständiger oder über zwei Felder verteilter Impuls beeinflusst zuerst nur den Trend. Drei Nachstunden ergeben genau eine Stichprobe.

Prüfbezug · [REQ-PLN-0033](gesamt.md#REQ-PLN-0033)

Verwandt · [TEST-00799](nachweismatrix.md#TEST-00799) · [TEST-00801](nachweismatrix.md#TEST-00801)

<a id="TEST-00801"></a>

### TEST-00801 · test_starter_model.py

direkt · [`test_just_one_quiet_hour_before_heating_only_supports_a_trend`](../../../tests/test_starter_model.py#L75)

Eine Vorstunde reicht nur für einen schwachen Hinweis. Eine spätere vollständige Stichprobe löst die vorläufige Anzeige ab.

Prüfbezug · [REQ-PLN-0033](gesamt.md#REQ-PLN-0033)

Verwandt · [TEST-00800](nachweismatrix.md#TEST-00800) · [TEST-00802](nachweismatrix.md#TEST-00802)

<a id="TEST-00802"></a>

### TEST-00802 · test_starter_model.py

direkt · [`test_repeated_trials_improve_a_separate_synthetic_prediction_despite_one_outlier`](../../../tests/test_starter_model.py#L87)

Wiederholte synthetische Impulse verringern trotz eines Ausreißers den Fehler eines getrennt berechneten kürzeren Impulses.

Prüfbezug · [REQ-PLN-0033](gesamt.md#REQ-PLN-0033) · [REQ-PLN-0034](gesamt.md#REQ-PLN-0034)

Verwandt · [TEST-00801](nachweismatrix.md#TEST-00801) · [TEST-00803](nachweismatrix.md#TEST-00803) · [TEST-00806](nachweismatrix.md#TEST-00806)

<a id="TEST-00803"></a>

### TEST-00803 · test_starter_model.py

direkt · [`test_absent_negative_or_inconsistent_responses_do_not_demonstrate_gain`](../../../tests/test_starter_model.py#L104)

Ausbleibende, negative oder widersprüchliche Temperaturwirkungen erhalten auch nach Wiederholungen keine bestätigte Schätzung.

Prüfbezug · [REQ-PLN-0033](gesamt.md#REQ-PLN-0033)

Verwandt · [TEST-00802](nachweismatrix.md#TEST-00802) · [TEST-00804](nachweismatrix.md#TEST-00804)

<a id="TEST-00804"></a>

### TEST-00804 · test_starter_model.py

direkt · [`test_any_interruption_invalidates_the_entire_comparison`](../../../tests/test_starter_model.py#L112)

Unbekannte oder parallele Anforderungen, Zeitlücken, gestörte Messungen, Lüftung und Wetterwechsel verhindern die vollständige Wertung.

Prüfbezug · [REQ-PLN-0032](gesamt.md#REQ-PLN-0032) · [REQ-PLN-0033](gesamt.md#REQ-PLN-0033)

Verwandt · [TEST-00809](nachweismatrix.md#TEST-00809) · [TEST-00803](nachweismatrix.md#TEST-00803) · [TEST-00805](nachweismatrix.md#TEST-00805)

<a id="TEST-00805"></a>

### TEST-00805 · test_starter_model.py

direkt · [`test_durations_timing_multiple_circuits_and_sensor_jumps`](../../../tests/test_starter_model.py#L147)

Unzulässige Dauer, wechselnde Kreise und Temperatursprünge ergeben keinen Einzelbeleg. Zeitstempel müssen eindeutig geordnet sein.

Prüfbezug · [REQ-PLN-0033](gesamt.md#REQ-PLN-0033)

Verwandt · [TEST-00804](nachweismatrix.md#TEST-00804) · [TEST-00809](nachweismatrix.md#TEST-00809)

<a id="TEST-00806"></a>

### TEST-00806 · test_starter_model.py

direkt · [`test_delayed_response_for_fractional_deadlines_and_known_residual_heat`](../../../tests/test_starter_model.py#L167)

Auch bei kurzen Fristen gilt nur der bisherige Impulsanteil. Bekannte Nachwärme wirkt weiter, eine fehlende Anforderung unterbricht den Nachweis.

Prüfbezug · [REQ-PLN-0034](gesamt.md#REQ-PLN-0034)

Verwandt · [TEST-00802](nachweismatrix.md#TEST-00802) · [TEST-00808](nachweismatrix.md#TEST-00808)

<a id="TEST-00807"></a>

### TEST-00807 · test_pilot_live.py

direkt · [`test_nullable_geometry_is_separate_from_full_validation`](../../../tests/test_pilot_live.py#L37)

Unbekannte Geometrie ist dem Schnellstart vorbehalten. Widersprüchliche Längen oder der Versuch einer regulären SHADOW-Freigabe scheitern.

Prüfbezug · [REQ-PLN-0031](gesamt.md#REQ-PLN-0031)

Verwandt · [TEST-00809](nachweismatrix.md#TEST-00809)

<a id="TEST-00808"></a>

### TEST-00808 · test_pilot_live.py

direkt · [`test_pulse_size_requires_measurement_and_respects_band_changes`](../../../tests/test_pilot_live.py#L56)

Fühler, Fenster, bestehender Bedarf und das spätere Maximum einschließlich einer minutenversetzten Änderung begrenzen den Impuls.

Prüfbezug · [REQ-PLN-0034](gesamt.md#REQ-PLN-0034)

Verwandt · [TEST-00806](nachweismatrix.md#TEST-00806) · [TEST-00809](nachweismatrix.md#TEST-00809)

<a id="TEST-00809"></a>

### TEST-00809 · test_pilot_live.py

direkt · [`test_minimal_recorder_enrollment_and_learning_with_hourly_forecasts`](../../../tests/test_pilot_live.py#L135)

In isoliertem HA erfordern Zuordnungen Administratorrechte und Bestätigung. Neue Recorder-Stunden verbessern die Schätzung, frühere Zielstunden bleiben unverändert. Ausfall und Neuladen prüfen die Beleggrenze.

Prüfbezug · [REQ-PLN-0031](gesamt.md#REQ-PLN-0031) · [REQ-PLN-0032](gesamt.md#REQ-PLN-0032) · [REQ-PLN-0033](gesamt.md#REQ-PLN-0033) · [REQ-PLN-0034](gesamt.md#REQ-PLN-0034)

Verwandt · [TEST-00807](nachweismatrix.md#TEST-00807) · [TEST-00838](nachweismatrix.md#TEST-00838) · [TEST-00804](nachweismatrix.md#TEST-00804) · [TEST-00805](nachweismatrix.md#TEST-00805) · [TEST-00808](nachweismatrix.md#TEST-00808)

<a id="TEST-00810"></a>

### TEST-00810 · test_pilot_live.py

direkt · [`test_physical_pilot_requires_local_file_explicit_mode_and_each_new_edge`](../../../tests/test_pilot_live.py#L196)

Ein isoliertes HA prüft private Datei, Betreiberbestätigung, Rechte, Dauer und neue örtliche Freigabe. Freigabeverlust und Neustart mit offener Vormerkung führen zur Abschaltung an synthetischen Ausgängen.

Prüfbezug · [REQ-PLN-0035](gesamt.md#REQ-PLN-0035) · [REQ-PLN-0036](gesamt.md#REQ-PLN-0036) · [REQ-PLN-0037](gesamt.md#REQ-PLN-0037) · [REQ-PLN-0038](gesamt.md#REQ-PLN-0038) · [REQ-PLN-0039](gesamt.md#REQ-PLN-0039)

Verwandt · [TEST-00811](nachweismatrix.md#TEST-00811) · [TEST-00813](nachweismatrix.md#TEST-00813) · [TEST-00822](nachweismatrix.md#TEST-00822)

<a id="TEST-00811"></a>

### TEST-00811 · test_pilot_adapter.py

direkt · [`test_configuration_is_complete_bounded_and_non_overlapping`](../../../tests/test_pilot_adapter.py#L129)

Ungültige Zeiten, Kreise, Grenzwerte und mehrfach belegte Endpunkte verhindern die Inbetriebnahme.

Prüfbezug · [REQ-PLN-0035](gesamt.md#REQ-PLN-0035)

Verwandt · [TEST-00810](nachweismatrix.md#TEST-00810) · [TEST-00812](nachweismatrix.md#TEST-00812)

<a id="TEST-00812"></a>

### TEST-00812 · test_pilot_adapter.py

direkt · [`test_invalid_bindings`](../../../tests/test_pilot_adapter.py#L142)

Nicht unterstützte Endpunkte, ungültige Einheitenzuordnung und widersprüchliche Temperaturgrenzen sind unzulässig.

Prüfbezug · [REQ-PLN-0035](gesamt.md#REQ-PLN-0035)

Verwandt · [TEST-00811](nachweismatrix.md#TEST-00811) · [TEST-00826](nachweismatrix.md#TEST-00826)

<a id="TEST-00813"></a>

### TEST-00813 · test_pilot_adapter.py

direkt · [`test_exact_pulse_one_zone_two_valves_no_automatic_restart`](../../../tests/test_pilot_adapter.py#L154)

Zwei Ventile einer Zone öffnen vor dem Pumpenlauf und schließen nach dem Nachlauf. Die Pause gilt und eine alte Freigabe startet keinen Folgeimpuls.

Prüfbezug · [REQ-PLN-0036](gesamt.md#REQ-PLN-0036) · [REQ-PLN-0037](gesamt.md#REQ-PLN-0037) · [REQ-PLN-0038](gesamt.md#REQ-PLN-0038)

Verwandt · [TEST-00810](nachweismatrix.md#TEST-00810) · [TEST-00815](nachweismatrix.md#TEST-00815) · [TEST-00814](nachweismatrix.md#TEST-00814) · [TEST-00818](nachweismatrix.md#TEST-00818)

<a id="TEST-00814"></a>

### TEST-00814 · test_pilot_adapter.py

direkt · [`test_missing_stale_uncertain_and_out_of_bound_states_never_arm`](../../../tests/test_pilot_adapter.py#L186)

Fehlende, veraltete, mehrdeutige oder unzulässige Zustände und Grenzverletzungen sperren die Vormerkung.

Prüfbezug · [REQ-PLN-0037](gesamt.md#REQ-PLN-0037)

Verwandt · [TEST-00813](nachweismatrix.md#TEST-00813) · [TEST-00816](nachweismatrix.md#TEST-00816)

<a id="TEST-00815"></a>

### TEST-00815 · test_pilot_adapter.py

direkt · [`test_bad_request`](../../../tests/test_pilot_adapter.py#L209)

Unbekannte Zonen und ungültige Impulsdauern lösen keinen Befehl aus.

Prüfbezug · [REQ-PLN-0036](gesamt.md#REQ-PLN-0036)

Verwandt · [TEST-00813](nachweismatrix.md#TEST-00813) · [TEST-00816](nachweismatrix.md#TEST-00816)

<a id="TEST-00816"></a>

### TEST-00816 · test_pilot_adapter.py

direkt · [`test_initial_pause_and_qualification_are_mandatory`](../../../tests/test_pilot_adapter.py#L218)

Die Anfangspause und die fachliche Freigabe bleiben vor dem ersten Impuls erforderlich.

Prüfbezug · [REQ-PLN-0036](gesamt.md#REQ-PLN-0036) · [REQ-PLN-0037](gesamt.md#REQ-PLN-0037)

Verwandt · [TEST-00815](nachweismatrix.md#TEST-00815) · [TEST-00817](nachweismatrix.md#TEST-00817) · [TEST-00814](nachweismatrix.md#TEST-00814) · [TEST-00819](nachweismatrix.md#TEST-00819)

<a id="TEST-00817"></a>

### TEST-00817 · test_pilot_adapter.py

direkt · [`test_new_physical_edge_required`](../../../tests/test_pilot_adapter.py#L234)

Nur ein frischer Wechsel der örtlichen Freigabe nach der Bestätigung kann den Anlauf auslösen.

Prüfbezug · [REQ-PLN-0036](gesamt.md#REQ-PLN-0036)

Verwandt · [TEST-00816](nachweismatrix.md#TEST-00816) · [TEST-00840](nachweismatrix.md#TEST-00840)

<a id="TEST-00818"></a>

### TEST-00818 · test_pilot_adapter.py

direkt · [`test_shutdown_in_every_phase_preserves_flow_path`](../../../tests/test_pilot_adapter.py#L250)

Bei Abbruch in unterschiedlichen Phasen bleibt der erforderliche Weg bis zum bestätigten Pumpen-Aus und Nachlauf erhalten.

Prüfbezug · [REQ-PLN-0038](gesamt.md#REQ-PLN-0038)

Verwandt · [TEST-00813](nachweismatrix.md#TEST-00813) · [TEST-00819](nachweismatrix.md#TEST-00819)

<a id="TEST-00819"></a>

### TEST-00819 · test_pilot_adapter.py

direkt · [`test_abort_during_ha_call_never_starts_another_output`](../../../tests/test_pilot_adapter.py#L297)

Ein zwischenzeitlicher Abbruch während eines ausstehenden HA-Aufrufs verhindert die Ansteuerung eines weiteren Ausgangs.

Prüfbezug · [REQ-PLN-0037](gesamt.md#REQ-PLN-0037) · [REQ-PLN-0038](gesamt.md#REQ-PLN-0038)

Verwandt · [TEST-00816](nachweismatrix.md#TEST-00816) · [TEST-00820](nachweismatrix.md#TEST-00820) · [TEST-00818](nachweismatrix.md#TEST-00818)

<a id="TEST-00820"></a>

### TEST-00820 · test_pilot_adapter.py

direkt · [`test_missing_ack_never_authorizes_pump_or_extends_pulse`](../../../tests/test_pilot_adapter.py#L338)

Fehlende Rückmeldungen verhindern den Pumpenstart oder beenden den Lauf innerhalb der vorgegebenen Frist.

Prüfbezug · [REQ-PLN-0037](gesamt.md#REQ-PLN-0037) · [REQ-PLN-0038](gesamt.md#REQ-PLN-0038)

Verwandt · [TEST-00819](nachweismatrix.md#TEST-00819) · [TEST-00822](nachweismatrix.md#TEST-00822) · [TEST-00821](nachweismatrix.md#TEST-00821)

<a id="TEST-00821"></a>

### TEST-00821 · test_pilot_adapter.py

direkt · [`test_bad_pump_feedback_preserves_flow_and_retries_until_confirmed`](../../../tests/test_pilot_adapter.py#L363)

Ohne gültige Pumpenrückmeldung bleibt der Fließweg erhalten und die Abschaltung wird weiterverfolgt.

Prüfbezug · [REQ-PLN-0038](gesamt.md#REQ-PLN-0038)

Verwandt · [TEST-00820](nachweismatrix.md#TEST-00820) · [TEST-00824](nachweismatrix.md#TEST-00824)

<a id="TEST-00822"></a>

### TEST-00822 · test_pilot_adapter.py

direkt · [`test_changed_identity_blocks_dispatch_until_original_returns`](../../../tests/test_pilot_adapter.py#L384)

Eine andere Geräteidentität erhält keinen Auftrag für das ursprüngliche Gerät.

Prüfbezug · [REQ-PLN-0037](gesamt.md#REQ-PLN-0037) · [REQ-PLN-0039](gesamt.md#REQ-PLN-0039)

Verwandt · [TEST-00820](nachweismatrix.md#TEST-00820) · [TEST-00826](nachweismatrix.md#TEST-00826) · [TEST-00810](nachweismatrix.md#TEST-00810) · [TEST-00823](nachweismatrix.md#TEST-00823)

<a id="TEST-00823"></a>

### TEST-00823 · test_pilot_adapter.py

direkt · [`test_recovery_is_off_only_and_ignores_lost_authorization`](../../../tests/test_pilot_adapter.py#L402)

Nach Neustart darf ein offener Auftrag auch bei verlorener Freigabe nur Ausschaltbefehle erzeugen.

Prüfbezug · [REQ-PLN-0039](gesamt.md#REQ-PLN-0039)

Verwandt · [TEST-00822](nachweismatrix.md#TEST-00822) · [TEST-00829](nachweismatrix.md#TEST-00829)

<a id="TEST-00824"></a>

### TEST-00824 · test_pilot_adapter.py

direkt · [`test_pending_late_pump_on_does_not_allow_closing_or_rearming`](../../../tests/test_pilot_adapter.py#L416)

Ein ausstehender Pumpenstart sperrt das Schließen und die Freigabe eines weiteren Impulses.

Prüfbezug · [REQ-PLN-0038](gesamt.md#REQ-PLN-0038)

Verwandt · [TEST-00821](nachweismatrix.md#TEST-00821) · [TEST-00825](nachweismatrix.md#TEST-00825)

<a id="TEST-00825"></a>

### TEST-00825 · test_pilot_adapter.py

direkt · [`test_cancelled_tick_cannot_forget_a_service_or_authorize_next_valve`](../../../tests/test_pilot_adapter.py#L441)

Der Abbruch eines Verarbeitungsschritts lässt den laufenden Dienst sichtbar und verhindert weitere Ventilstarts.

Prüfbezug · [REQ-PLN-0038](gesamt.md#REQ-PLN-0038)

Verwandt · [TEST-00824](nachweismatrix.md#TEST-00824) · [TEST-00827](nachweismatrix.md#TEST-00827)

<a id="TEST-00826"></a>

### TEST-00826 · test_pilot_adapter.py

direkt · [`test_optional_feedback_and_technical_sensors_and_binding_snapshot`](../../../tests/test_pilot_adapter.py#L466)

Optionale Rückmeldungen und Schutzzustände werden mit den beim Start übernommenen Bindungen geprüft.

Prüfbezug · [REQ-PLN-0035](gesamt.md#REQ-PLN-0035) · [REQ-PLN-0037](gesamt.md#REQ-PLN-0037)

Verwandt · [TEST-00812](nachweismatrix.md#TEST-00812) · [TEST-00838](nachweismatrix.md#TEST-00838) · [TEST-00822](nachweismatrix.md#TEST-00822) · [TEST-00827](nachweismatrix.md#TEST-00827)

<a id="TEST-00827"></a>

### TEST-00827 · test_pilot_adapter.py

direkt · [`test_real_ha_event_bus_and_services_are_confined_to_synthetic_entities`](../../../tests/test_pilot_adapter.py#L485)

Ereignisbus und HA-Dienste eines isolierten Prüfstands steuern ausschließlich synthetische Entitäten.

Prüfbezug · [REQ-PLN-0037](gesamt.md#REQ-PLN-0037) · [REQ-PLN-0038](gesamt.md#REQ-PLN-0038)

Verwandt · [TEST-00826](nachweismatrix.md#TEST-00826) · [TEST-00828](nachweismatrix.md#TEST-00828) · [TEST-00825](nachweismatrix.md#TEST-00825)

<a id="TEST-00828"></a>

### TEST-00828 · test_pilot_adapter.py

direkt · [`test_missing_off_service_blocks_before_first_command_and_loss_aborts`](../../../tests/test_pilot_adapter.py#L566)

Ein fehlender Abschaltdienst sperrt den ersten Befehl. Sein späterer Verlust löst den Abbruch aus.

Prüfbezug · [REQ-PLN-0037](gesamt.md#REQ-PLN-0037) · [REQ-PLN-0038](gesamt.md#REQ-PLN-0038)

Verwandt · [TEST-00827](nachweismatrix.md#TEST-00827) · [TEST-00833](nachweismatrix.md#TEST-00833) · [TEST-00829](nachweismatrix.md#TEST-00829)

<a id="TEST-00829"></a>

### TEST-00829 · test_pilot_adapter.py

direkt · [`test_no_ack_before_fresh_poll_after_recovery_and_split_reports_survive_retries`](../../../tests/test_pilot_adapter.py#L581)

Die Wiederherstellung benötigt frische Rückmeldungen. Getrennt eingehende Meldungen bleiben über Wiederholungen nachvollziehbar.

Prüfbezug · [REQ-PLN-0038](gesamt.md#REQ-PLN-0038) · [REQ-PLN-0039](gesamt.md#REQ-PLN-0039)

Verwandt · [TEST-00828](nachweismatrix.md#TEST-00828) · [TEST-00830](nachweismatrix.md#TEST-00830) · [TEST-00823](nachweismatrix.md#TEST-00823) · [TEST-00832](nachweismatrix.md#TEST-00832)

<a id="TEST-00830"></a>

### TEST-00830 · test_pilot_adapter.py

direkt · [`test_pump_wakes_while_first_valve_closes_halts_bank_and_restarts_coast`](../../../tests/test_pilot_adapter.py#L600)

Eine erneut aktive Pumpe unterbricht den Ventilschluss und erzwingt die erneute Nachlaufzeit.

Prüfbezug · [REQ-PLN-0038](gesamt.md#REQ-PLN-0038)

Verwandt · [TEST-00829](nachweismatrix.md#TEST-00829) · [TEST-00831](nachweismatrix.md#TEST-00831)

<a id="TEST-00831"></a>

### TEST-00831 · test_pilot_adapter.py

direkt · [`test_timeout_does_not_stack_stalled_off_services_and_requires_eventual_stop`](../../../tests/test_pilot_adapter.py#L620)

Ein blockierter Abschaltdienst wird nicht parallel erneut gestartet. Ein Zeitablauf allein bestätigt kein Aus.

Prüfbezug · [REQ-PLN-0038](gesamt.md#REQ-PLN-0038)

Verwandt · [TEST-00830](nachweismatrix.md#TEST-00830) · [TEST-00837](nachweismatrix.md#TEST-00837)

<a id="TEST-00832"></a>

### TEST-00832 · test_pilot_adapter.py

direkt · [`test_local_edge_alone_cannot_bypass_missing_durable_intent`](../../../tests/test_pilot_adapter.py#L645)

Ohne dauerhafte Vormerkung ermöglicht auch eine örtliche Freigabe kein Einschalten.

Prüfbezug · [REQ-PLN-0039](gesamt.md#REQ-PLN-0039)

Verwandt · [TEST-00829](nachweismatrix.md#TEST-00829) · [TEST-00853](nachweismatrix.md#TEST-00853)

<a id="TEST-00833"></a>

### TEST-00833 · test_pilot_adapter.py

direkt · [`test_elapsed_monotonic_time_expires_a_report_even_if_utc_was_corrected`](../../../tests/test_pilot_adapter.py#L658)

Die monotone Frist begrenzt das Messwertalter auch nach Korrektur der Systemzeit.

Prüfbezug · [REQ-PLN-0037](gesamt.md#REQ-PLN-0037)

Verwandt · [TEST-00828](nachweismatrix.md#TEST-00828) · [TEST-00834](nachweismatrix.md#TEST-00834)

<a id="TEST-00834"></a>

### TEST-00834 · test_pilot_adapter.py

direkt · [`test_bad_qualification_or_identity_callback_is_opaque_and_fail_closed`](../../../tests/test_pilot_adapter.py#L673)

Fehler der Identitäts- und Freigabeprüfung sperren die Ansteuerung ohne interne Fehlerdetails offenzulegen.

Prüfbezug · [REQ-PLN-0037](gesamt.md#REQ-PLN-0037)

Verwandt · [TEST-00833](nachweismatrix.md#TEST-00833) · [TEST-00835](nachweismatrix.md#TEST-00835)

<a id="TEST-00835"></a>

### TEST-00835 · test_pilot_adapter.py

direkt · [`test_timestamp_without_timezone_is_rejected`](../../../tests/test_pilot_adapter.py#L692)

Zeitangaben ohne Zeitzone können keine Frische belegen.

Prüfbezug · [REQ-PLN-0037](gesamt.md#REQ-PLN-0037)

Verwandt · [TEST-00834](nachweismatrix.md#TEST-00834) · [TEST-00836](nachweismatrix.md#TEST-00836)

<a id="TEST-00836"></a>

### TEST-00836 · test_pilot_adapter.py

direkt · [`test_user_written_ha_states_cannot_substitute_for_device_reports`](../../../tests/test_pilot_adapter.py#L700)

Vom Benutzer gesetzte HA-Zustände genügen nicht als Gerätemeldung.

Prüfbezug · [REQ-PLN-0037](gesamt.md#REQ-PLN-0037)

Verwandt · [TEST-00835](nachweismatrix.md#TEST-00835) · [TEST-00837](nachweismatrix.md#TEST-00837)

<a id="TEST-00837"></a>

### TEST-00837 · test_pilot_adapter.py

direkt · [`test_forged_valve_confirmation_stops_before_pump`](../../../tests/test_pilot_adapter.py#L710)

Ein vom Benutzer erzeugtes Ventilsignal führt vor dem Pumpenstart zum Abbruch.

Prüfbezug · [REQ-PLN-0037](gesamt.md#REQ-PLN-0037) · [REQ-PLN-0038](gesamt.md#REQ-PLN-0038)

Verwandt · [TEST-00836](nachweismatrix.md#TEST-00836) · [TEST-00843](nachweismatrix.md#TEST-00843) · [TEST-00831](nachweismatrix.md#TEST-00831) · [TEST-00840](nachweismatrix.md#TEST-00840)

<a id="TEST-00838"></a>

### TEST-00838 · test_heating_panel.mjs

direkt · [`OBSERVE installation quick start preserves unknown dimensions and reports provisional demand`](../../../tests/test_heating_panel.mjs#L2868)

Der Browser lässt Maße und optionale Sensoren offen, überträgt erst nach Bestätigung die gewählten Identitäten und zeigt Trend, Bedarf und lokale PILOT-Vorlage.

Prüfbezug · [REQ-PLN-0031](gesamt.md#REQ-PLN-0031) · [REQ-PLN-0033](gesamt.md#REQ-PLN-0033) · [REQ-PLN-0034](gesamt.md#REQ-PLN-0034) · [REQ-PLN-0035](gesamt.md#REQ-PLN-0035)

Verwandt · [TEST-00809](nachweismatrix.md#TEST-00809) · [TEST-00826](nachweismatrix.md#TEST-00826)

<a id="TEST-00839"></a>

### TEST-00839 · test_heating_panel.mjs

direkt · [`OBSERVE starter forecast shows only supplied endpoint estimates and the provisional label`](../../../tests/test_heating_panel.mjs#L2930)

Die Prognosekarte zeigt die gelieferten Zielwerte als vorläufig an und lässt fehlende Zusatzsignale aus.

Prüfbezug · [REQ-PLN-0034](gesamt.md#REQ-PLN-0034)

Verwandt · [TEST-00854](nachweismatrix.md#TEST-00854)

<a id="TEST-00840"></a>

### TEST-00840 · test_heating_panel.mjs

direkt · [`PILOT confirms each physical pulse, waits for local enable and never replays requests`](../../../tests/test_heating_panel.mjs#L2983)

Der Browser benennt reale Ausgänge und fragt für jeden Einzelauftrag Zone und Dauer ab. Abbruch, Pause und eine verspätete Antwort senden keinen Folgeauftrag.

Prüfbezug · [REQ-PLN-0036](gesamt.md#REQ-PLN-0036) · [REQ-PLN-0038](gesamt.md#REQ-PLN-0038)

Verwandt · [TEST-00817](nachweismatrix.md#TEST-00817) · [TEST-00837](nachweismatrix.md#TEST-00837)

<a id="TEST-00841"></a>

### TEST-00841 · test_heating_panel.mjs

direkt · [`PILOT keeps stop accessible on setup and surfaces unconfirmed stops`](../../../tests/test_heating_panel.mjs#L3038)

Der Stopp bleibt im Einrichtungsdialog erreichbar. Eine fehlende Bestätigung führt zur sichtbaren Warnung und sperrt den Anlauf.

Prüfbezug · [REQ-PLN-0036](gesamt.md#REQ-PLN-0036) · [REQ-PLN-0038](gesamt.md#REQ-PLN-0038)

Verwandt · [TEST-00843](nachweismatrix.md#TEST-00843)

<a id="TEST-00842"></a>

### TEST-00842 · test_heating_panel.mjs

direkt · [`PILOT non-admin sees the physical mode without commands, status requests or template access`](../../../tests/test_heating_panel.mjs#L3078)

Ohne Administratorrechte ist der reale Modus erkennbar. Schaltflächen, Vorlage und Statuszugriff bleiben gesperrt.

Prüfbezug · [REQ-PLN-0035](gesamt.md#REQ-PLN-0035) · [REQ-PLN-0036](gesamt.md#REQ-PLN-0036)

Verwandt · [TEST-00852](nachweismatrix.md#TEST-00852) · [TEST-00844](nachweismatrix.md#TEST-00844)

<a id="TEST-00843"></a>

### TEST-00843 · test_pilot_adapter.py

direkt · [`test_exact_pulse_timer_covers_starting_and_running_without_ceil_or_extension`](../../../tests/test_pilot_adapter.py#L846)

Die ungerundete Laufzeit schließt die Startphase ein. Eine spätere Quittung verlängert sie nicht.

Prüfbezug · [REQ-PLN-0037](gesamt.md#REQ-PLN-0037) · [REQ-PLN-0038](gesamt.md#REQ-PLN-0038)

Verwandt · [TEST-00837](nachweismatrix.md#TEST-00837) · [TEST-00844](nachweismatrix.md#TEST-00844) · [TEST-00841](nachweismatrix.md#TEST-00841) · [TEST-00848](nachweismatrix.md#TEST-00848)

<a id="TEST-00844"></a>

### TEST-00844 · test_pilot_adapter.py

direkt · [`test_external_pump_cycle_observes_full_minimum_pause_even_before_takeover`](../../../tests/test_pilot_adapter.py#L722)

Nach externem Pumpenlauf muss die volle Pause ab belegtem Aus verstreichen, auch vor der ersten Übernahme.

Prüfbezug · [REQ-PLN-0036](gesamt.md#REQ-PLN-0036) · [REQ-PLN-0037](gesamt.md#REQ-PLN-0037)

Verwandt · [TEST-00842](nachweismatrix.md#TEST-00842) · [TEST-00845](nachweismatrix.md#TEST-00845) · [TEST-00843](nachweismatrix.md#TEST-00843)

<a id="TEST-00845"></a>

### TEST-00845 · test_pilot_adapter.py

direkt · [`test_foreign_pump_service_before_arm_requires_new_off_reports_and_pause`](../../../tests/test_pilot_adapter.py#L804)

Ein fremder Pumpendienst verlangt neue Aus-Meldungen beider Kanäle samt voller Mindestpause.

Prüfbezug · [REQ-PLN-0036](gesamt.md#REQ-PLN-0036) · [REQ-PLN-0037](gesamt.md#REQ-PLN-0037)

Verwandt · [TEST-00844](nachweismatrix.md#TEST-00844) · [TEST-00846](nachweismatrix.md#TEST-00846)

<a id="TEST-00846"></a>

### TEST-00846 · test_pilot_adapter.py

direkt · [`test_last_plan_check_runs_immediately_before_the_first_pump_command`](../../../tests/test_pilot_adapter.py#L866)

Die letzte Bedarfsprüfung unmittelbar vor Pumpenstart kann diesen noch verhindern.

Prüfbezug · [REQ-PLN-0036](gesamt.md#REQ-PLN-0036) · [REQ-PLN-0037](gesamt.md#REQ-PLN-0037)

Verwandt · [TEST-00845](nachweismatrix.md#TEST-00845) · [TEST-00847](nachweismatrix.md#TEST-00847)

<a id="TEST-00847"></a>

### TEST-00847 · test_pilot_adapter.py

direkt · [`test_missing_or_unconfirmed_idle_channel_restarts_pause_only_after_known_off`](../../../tests/test_pilot_adapter.py#L748)

Unbekannte oder nicht bestätigte Ruhesignale setzen den Beginn der Mindestpause bis zur nachgewiesenen Ruhe aus.

Prüfbezug · [REQ-PLN-0036](gesamt.md#REQ-PLN-0036) · [REQ-PLN-0037](gesamt.md#REQ-PLN-0037)

Verwandt · [TEST-00846](nachweismatrix.md#TEST-00846) · [TEST-00851](nachweismatrix.md#TEST-00851) · [TEST-00848](nachweismatrix.md#TEST-00848)

<a id="TEST-00848"></a>

### TEST-00848 · test_pilot_adapter.py

direkt · [`test_recent_ha_off_before_listener_and_missed_pulse_while_opening`](../../../tests/test_pilot_adapter.py#L767)

Auch ohne Ereignis begrenzt das letzte gemeldete Aus die Pausendauer. Eine Änderung beim Öffnen verhindert den Pumpenstart.

Prüfbezug · [REQ-PLN-0037](gesamt.md#REQ-PLN-0037) · [REQ-PLN-0038](gesamt.md#REQ-PLN-0038)

Verwandt · [TEST-00847](nachweismatrix.md#TEST-00847) · [TEST-00849](nachweismatrix.md#TEST-00849) · [TEST-00843](nachweismatrix.md#TEST-00843) · [TEST-00854](nachweismatrix.md#TEST-00854)

<a id="TEST-00849"></a>

### TEST-00849 · test_pilot_adapter.py

direkt · [`test_stale_idle_report_and_lost_identity_cannot_resume_previous_off_history`](../../../tests/test_pilot_adapter.py#L784)

Eine überalterte Ruhemeldung oder verlorene Identität entwertet den bisherigen Pausennachweis.

Prüfbezug · [REQ-PLN-0037](gesamt.md#REQ-PLN-0037)

Verwandt · [TEST-00848](nachweismatrix.md#TEST-00848) · [TEST-00850](nachweismatrix.md#TEST-00850)

<a id="TEST-00850"></a>

### TEST-00850 · test_pilot_adapter.py

direkt · [`test_window_contact_is_pinned_current_binary_and_not_an_owned_endpoint`](../../../tests/test_pilot_adapter.py#L822)

Ein zugeordneter Fensterkontakt muss aktuell, eindeutig und geschlossen sein. Der Adapter fordert ihn nicht als Ausgang an.

Prüfbezug · [REQ-PLN-0037](gesamt.md#REQ-PLN-0037)

Verwandt · [TEST-00849](nachweismatrix.md#TEST-00849) · [TEST-00854](nachweismatrix.md#TEST-00854)

<a id="TEST-00851"></a>

### TEST-00851 · test_pilot_live.py

direkt · [`test_complete_model_needs_both_fit_proofs_and_recent_slab_history`](../../../tests/test_pilot_live.py#L447)

Ein vollständiges Modell erfordert getrennte Temperatur- und Wirkungsnachweise sowie eine aktuelle Anforderungshistorie. Noch gespeicherte Wärme wird berücksichtigt.

Prüfbezug · [REQ-PLN-0036](gesamt.md#REQ-PLN-0036)

Verwandt · [TEST-00847](nachweismatrix.md#TEST-00847) · [TEST-00854](nachweismatrix.md#TEST-00854)

<a id="TEST-00852"></a>

### TEST-00852 · test_pilot_live.py

direkt · [`test_no_virtual_outputs_software_enable_or_group_attributes`](../../../tests/test_pilot_live.py#L330)

Gruppen, indirekte Ausgänge und softwarebasierte Freigaben sind als örtliche Endpunkte ausgeschlossen.

Prüfbezug · [REQ-PLN-0035](gesamt.md#REQ-PLN-0035)

Verwandt · [TEST-00842](nachweismatrix.md#TEST-00842) · [TEST-00853](nachweismatrix.md#TEST-00853)

<a id="TEST-00853"></a>

### TEST-00853 · test_pilot_live.py

direkt · [`test_pilot_file_and_crash_marker_are_fail_closed`](../../../tests/test_pilot_live.py#L434)

Fehlende, doppeldeutige und übergroße Dokumente sind keine Freigabe. Eine bereits vorhandene Vormerkung bleibt gegen Überschreiben geschützt.

Prüfbezug · [REQ-PLN-0035](gesamt.md#REQ-PLN-0035) · [REQ-PLN-0039](gesamt.md#REQ-PLN-0039)

Verwandt · [TEST-00852](nachweismatrix.md#TEST-00852) · [TEST-00857](nachweismatrix.md#TEST-00857) · [TEST-00832](nachweismatrix.md#TEST-00832) · [TEST-00856](nachweismatrix.md#TEST-00856)

<a id="TEST-00854"></a>

### TEST-00854 · test_pilot_live.py

direkt · [`test_planned_pulse_is_rechecked_before_start_and_after_schedule_edit`](../../../tests/test_pilot_live.py#L364)

Eine bloße Annahme liefert keinen Planimpuls. Ein zwischenzeitlich gedeckter Bedarf verhindert den Pumpenstart. Eine Programmänderung während des Laufs löst die Abschaltung aus.

Prüfbezug · [REQ-PLN-0034](gesamt.md#REQ-PLN-0034) · [REQ-PLN-0036](gesamt.md#REQ-PLN-0036) · [REQ-PLN-0037](gesamt.md#REQ-PLN-0037) · [REQ-PLN-0038](gesamt.md#REQ-PLN-0038)

Verwandt · [TEST-00839](nachweismatrix.md#TEST-00839) · [TEST-00855](nachweismatrix.md#TEST-00855) · [TEST-00851](nachweismatrix.md#TEST-00851) · [TEST-00850](nachweismatrix.md#TEST-00850) · [TEST-00857](nachweismatrix.md#TEST-00857) · [TEST-00848](nachweismatrix.md#TEST-00848) · [TEST-00856](nachweismatrix.md#TEST-00856)

<a id="TEST-00855"></a>

### TEST-00855 · test_pilot_live.py

direkt · [`test_planned_pulse_respects_site_ceiling_and_residual_heat`](../../../tests/test_pilot_live.py#L343)

Eine strengere örtliche Temperaturgrenze und gespeicherte Wärme können einen sonst zulässigen Impuls vollständig verhindern. Das Anlagenlimit bleibt auch ohne Komfortmaximum wirksam.

Prüfbezug · [REQ-PLN-0034](gesamt.md#REQ-PLN-0034) · [REQ-PLN-0036](gesamt.md#REQ-PLN-0036) · [REQ-PLN-0042](gesamt.md#REQ-PLN-0042)

Verwandt · [TEST-00854](nachweismatrix.md#TEST-00854)

<a id="TEST-00856"></a>

### TEST-00856 · test_pilot_live.py

direkt · [`test_marker_write_failure_disarms_and_latches_before_first_output`](../../../tests/test_pilot_live.py#L472)

Ein Schreibfehler der Vormerkung verhindert den ersten Stellbefehl und sperrt eine erneute Freigabe.

Prüfbezug · [REQ-PLN-0038](gesamt.md#REQ-PLN-0038) · [REQ-PLN-0039](gesamt.md#REQ-PLN-0039)

Verwandt · [TEST-00854](nachweismatrix.md#TEST-00854) · [TEST-00857](nachweismatrix.md#TEST-00857) · [TEST-00853](nachweismatrix.md#TEST-00853)

<a id="TEST-00857"></a>

### TEST-00857 · test_pilot_live.py

direkt · [`test_pilot_pins_window_and_latches_transient_opening`](../../../tests/test_pilot_live.py#L500)

Die bestätigte Fensteridentität gehört zur örtlichen Freigabe. Bereits eine kurzzeitige Öffnung hebt einen vorgemerkten Impuls auf.

Prüfbezug · [REQ-PLN-0035](gesamt.md#REQ-PLN-0035) · [REQ-PLN-0037](gesamt.md#REQ-PLN-0037) · [REQ-PLN-0038](gesamt.md#REQ-PLN-0038)

Verwandt · [TEST-00853](nachweismatrix.md#TEST-00853) · [TEST-00854](nachweismatrix.md#TEST-00854) · [TEST-00856](nachweismatrix.md#TEST-00856)

<a id="TEST-00858"></a>

### TEST-00858 · test_pilot_live.py

direkt · [`test_starter_upgrade_preserves_bindings_programs_and_refuses_placeholder`](../../../tests/test_pilot_live.py#L541)

Ein vollständiger Erstscan lässt den Schnellstart bis zur Übernahme aktiv. Geänderte Fühler, veraltete Zuordnungen und eine leere Auswahl scheitern. Übernahme und Rückkehr erhalten die Programme.

Prüfbezug · [REQ-PLN-0040](gesamt.md#REQ-PLN-0040)

Verwandt · [TEST-00859](nachweismatrix.md#TEST-00859)

<a id="TEST-00859"></a>

### TEST-00859 · test_heating_panel.mjs

direkt · [`OBSERVE installation upgrades quick start with fixed identities and applies all verified zones together`](../../../tests/test_heating_panel.mjs#L3085)

Das Vollformular bewahrt Pumpen- und Ventilidentitäten sowie bestehende Zonenschlüssel. Eine unvollständig geprüfte Auswahl bleibt gesperrt. Nach Abbruch ist der Schnellstart wieder sichtbar, die Übernahme verlangt alle Zonen. Nur Stufe 1 wird befüllt und als Tabelle übergeben. Stufe 2 und 3 sind leer.

Prüfbezug · [REQ-PLN-0040](gesamt.md#REQ-PLN-0040)

Verwandt · [TEST-00858](nachweismatrix.md#TEST-00858)

<a id="TEST-00860"></a>

### TEST-00860 · test_room_gaps.py

direkt · [`test_shadow_recovers_command_history_across_fragmented_restarts`](../../../tests/test_room_gaps.py#L307)

Bei sechs Startfragmenten und 431,86 Sekunden belegtem Recorder-Ausfall erholen sich Pumpen- und Ventilpläne. Abweichende Werte oder beobachtete Überlappungen sperren die Ergänzung. Rohbefunde, Prognosezeilen und das Journal bleiben gleich.

Prüfbezug · [REQ-PLN-0014](gesamt.md#REQ-PLN-0014)

Verwandt · [TEST-00624](nachweismatrix.md#TEST-00624) · [TEST-00861](nachweismatrix.md#TEST-00861)

<a id="TEST-00861"></a>

### TEST-00861 · test_room_gaps.py

direkt · [`test_shadow_reconstructs_only_uncontested_fragmented_command_evidence`](../../../tests/test_room_gaps.py#L495)

Ein geschlossener Recorder-Ausfall mit fragmentierten Startmeldungen wird einmal mit Gesamtdauer gezählt. Fehlender Recorder-Beleg, Bindungsgrenzen, Mehrdeutigkeit oder überlappende Abschnitte verhindern die Ergänzung.

Prüfbezug · [REQ-PLN-0014](gesamt.md#REQ-PLN-0014)

Verwandt · [TEST-00860](nachweismatrix.md#TEST-00860) · [TEST-00862](nachweismatrix.md#TEST-00862)

<a id="TEST-00862"></a>

### TEST-00862 · test_room_gaps.py

direkt · [`test_shadow_recovers_air_and_window_history_across_fragmented_restarts`](../../../tests/test_room_gaps.py#L351)

Nach fragmentierten Starts mit gleichen gültigen Rändern rekonstruiert SHADOW Raumluft sowie geschlossene und offene Kontakte. Abweichende Werte, zu alte Temperaturränder und beobachtete Überlappungen sperren die Zusammenfassung. Rohrtemperaturen und Journal bleiben unberührt.

Prüfbezug · [REQ-PLN-0014](gesamt.md#REQ-PLN-0014)

Verwandt · [TEST-00861](nachweismatrix.md#TEST-00861)

<a id="TEST-00863"></a>

### TEST-00863 · test_room_forecast.py

direkt · [`test_archive_reconciles_old_settled_and_open_rows_without_current_profile`](../../../tests/test_room_forecast.py#L165)

Der Wiederanlauf ohne aktives Profil gleicht offene Zielstunden und abgeschlossene Zeilen ohne Istwert mit passenden Rohdaten ab. Er wartet die dauerhaft vorgemerkte Frist ab. Wechsel der Messbindung, bereits bestätigte Istwerte und unveränderte Ausgabedaten einschließlich beobachteter Fensteröffnung werden geprüft.

Prüfbezug · [REQ-DAT-0006](gesamt.md#REQ-DAT-0006) · [REQ-DAT-0003](gesamt.md#REQ-DAT-0003) · [REQ-PLN-0003](gesamt.md#REQ-PLN-0003)

Verwandt · [TEST-00864](nachweismatrix.md#TEST-00864) · [TEST-00865](nachweismatrix.md#TEST-00865)

<a id="TEST-00864"></a>

### TEST-00864 · test_recorder_history.py

direkt · [`test_archived_query_recovers_one_timed_out_job_and_rejects_replaced_identity`](../../../tests/test_recorder_history.py#L276)

Die Archivabfrage übernimmt ein verspätetes Ergebnis für dieselbe Messbindung und beschränkt sich auf den angefragten Zeitraum. Nach Ersatz der Entität wird das frühere Ergebnis verworfen.

Prüfbezug · [REQ-DAT-0006](gesamt.md#REQ-DAT-0006)

Verwandt · [TEST-00863](nachweismatrix.md#TEST-00863) · [TEST-00865](nachweismatrix.md#TEST-00865)

<a id="TEST-00865"></a>

### TEST-00865 · test_recorder_history.py

direkt · [`test_archived_query_discards_partial_raw_data_when_predecessor_read_fails`](../../../tests/test_recorder_history.py#L317)

Schlägt das Lesen des Vorgängerwerts fehl, liefert auch ein erfolgreicher Teilabruf der Rohdaten keinen Messnachweis.

Prüfbezug · [REQ-DAT-0006](gesamt.md#REQ-DAT-0006)

Verwandt · [TEST-00863](nachweismatrix.md#TEST-00863) · [TEST-00864](nachweismatrix.md#TEST-00864)

<a id="TEST-00866"></a>

### TEST-00866 · test_room_outlook.py

direkt · [`test_rolling_pulse_has_short_knots_residual_heat_and_no_archive_effect`](../../../tests/test_room_outlook.py#L14)

Eine laufende Anforderung erscheint als Heizphase mit engeren Stützstellen in den ersten Stunden. Die geprüften Kurvenwerte enthalten die modellierte Heizwirkung und die Nachwärme. Der Abruf verändert keine archivierten Ausgaben.

Prüfbezug · [REQ-PLN-0041](gesamt.md#REQ-PLN-0041) · [REQ-PLN-0003](gesamt.md#REQ-PLN-0003)

Verwandt · [TEST-00867](nachweismatrix.md#TEST-00867) · [TEST-00868](nachweismatrix.md#TEST-00868) · [TEST-00869](nachweismatrix.md#TEST-00869) · [TEST-00874](nachweismatrix.md#TEST-00874) · [TEST-00875](nachweismatrix.md#TEST-00875) · [TEST-00876](nachweismatrix.md#TEST-00876)

<a id="TEST-00867"></a>

### TEST-00867 · test_room_outlook.py

direkt · [`test_update_after_stop_opening_and_closure_tracks_observed_anchor`](../../../tests/test_room_outlook.py#L30)

Heizstopp, Fensteröffnung und Fensterschließung wechseln die Phase zu Abkühlung, Lüftung und Erholung. Der neue gemessene Startwert und das Lüftungsende werden übernommen. Ohne frische Temperatur fehlt die Schätzung.

Prüfbezug · [REQ-PLN-0041](gesamt.md#REQ-PLN-0041)

Verwandt · [TEST-00866](nachweismatrix.md#TEST-00866) · [TEST-00868](nachweismatrix.md#TEST-00868) · [TEST-00869](nachweismatrix.md#TEST-00869)

<a id="TEST-00868"></a>

### TEST-00868 · test_room_outlook.py

direkt · [`test_steady_state_and_missing_features_do_not_fabricate_heat`](../../../tests/test_room_outlook.py#L51)

Ein ruhiger Zustand mit vollständigen Modellmerkmalen enthält keine erfundene Heizwirkung. Ohne Modellmerkmale ist die konstante Schätzung auf drei Stunden begrenzt. Eine fehlende Messreihe wird als Lücke geführt.

Prüfbezug · [REQ-PLN-0041](gesamt.md#REQ-PLN-0041)

Verwandt · [TEST-00866](nachweismatrix.md#TEST-00866) · [TEST-00867](nachweismatrix.md#TEST-00867) · [TEST-00869](nachweismatrix.md#TEST-00869)

<a id="TEST-00869"></a>

### TEST-00869 · test_heating_panel.mjs

direkt · [`OBSERVE temperature timeline supports zoom, exact readings and archived measurement checks`](../../../tests/test_heating_panel.mjs#L1017)

Bei 320 Pixel Breite sind die 24- und 3-Stunden-Ansicht und genaue Werte per Tastatur und Maus erreichbar. Eine Messlücke unterbricht die Linie. Nur Archivpunkte derselben Messbindung sind auswählbar. Zielstundenmittel, lokale Ausgabezeit, bestätigter Istwert und Fehler sowie fehlender oder ausstehender Messabgleich bleiben ablesbar. Der Zonenwechsel zeigt das vereinfachte Ersatzverfahren und einen unbekannten Zustand. Die beiden Lüftungsverläufe lassen sich getrennt einblenden. Die Anzeige unterscheidet ein offenes Fenster und eine erwartete Lüftung.

Prüfbezug · [REQ-PLN-0041](gesamt.md#REQ-PLN-0041) · [REQ-PLN-0001](gesamt.md#REQ-PLN-0001)

Verwandt · [TEST-00866](nachweismatrix.md#TEST-00866) · [TEST-00867](nachweismatrix.md#TEST-00867) · [TEST-00868](nachweismatrix.md#TEST-00868) · [TEST-00877](nachweismatrix.md#TEST-00877)

<a id="TEST-00870"></a>

### TEST-00870 · test_recorder_history.py

direkt · [`test_exact_issuance_can_wait_for_a_timed_out_query_without_resubmitting`](../../../tests/test_recorder_history.py#L327)

Die Prognoseausgabe kann nach einer Zeitüberschreitung auf die laufende Recorder-Abfrage zum unveränderten exakten Stichtag warten. Der vollständige Verlauf wird ohne erneute Abfrage übernommen.

Prüfbezug · [REQ-DAT-0005](gesamt.md#REQ-DAT-0005) · [REQ-PLN-0003](gesamt.md#REQ-PLN-0003)

<a id="TEST-00871"></a>

### TEST-00871 · test_room_forecast.py

direkt · [`test_recorder_capable_hour_stays_open_until_complete_data_even_with_live_mean`](../../../tests/test_room_forecast.py#L212)

Ein gültiger Live-Mittelwert schließt ein Recorder-Ziel weder bei Abfrage-Zeitüberschreitung noch vor der Speicherkarenz ab. Nach vollständigem Abruf ergibt der belegte Ausfall keinen Istwert. Für reine Journalziele bleibt vollständige direkte Beobachtung während der Recorder-Störung verwertbar.

Prüfbezug · [REQ-DAT-0006](gesamt.md#REQ-DAT-0006) · [REQ-DAT-0003](gesamt.md#REQ-DAT-0003)

Verwandt · [TEST-00358](nachweismatrix.md#TEST-00358) · [TEST-00872](nachweismatrix.md#TEST-00872)

<a id="TEST-00872"></a>

### TEST-00872 · test_recorder_history.py

direkt · [`test_archived_temperature_breaks_unmeasured_states_in_predecessor_and_history`](../../../tests/test_recorder_history.py#L763)

Wiederhergestellte, angenommene und optimistische Recorder-Temperaturen werden im Vorgängerzustand und im abgefragten Verlauf als unbekannt behandelt. Eine nachfolgende direkte Messung bleibt erhalten.

Prüfbezug · [REQ-DAT-0006](gesamt.md#REQ-DAT-0006) · [REQ-DAT-0003](gesamt.md#REQ-DAT-0003)

Verwandt · [TEST-00871](nachweismatrix.md#TEST-00871) · [TEST-00873](nachweismatrix.md#TEST-00873)

<a id="TEST-00873"></a>

### TEST-00873 · test_room_forecast.py

direkt · [`test_unmeasured_journal_report_does_not_confirm_recorder_interruption`](../../../tests/test_room_forecast.py#L245)

Ein scheinbar frischer, aber wiederhergestellter, angenommener oder optimistischer Journalbericht schließt eine Recorder-Messlücke derselben Zielstunde nicht und ergibt keinen Istwert.

Prüfbezug · [REQ-DAT-0006](gesamt.md#REQ-DAT-0006) · [REQ-DAT-0003](gesamt.md#REQ-DAT-0003)

Verwandt · [TEST-00872](nachweismatrix.md#TEST-00872)

<a id="TEST-00874"></a>

### TEST-00874 · test_room_outlook.py

direkt · [`test_phase_edges_require_continuous_joint_evidence_and_merge_parallel_valves`](../../../tests/test_room_outlook.py#L68)

Die erste Stunde nach belegtem Start zählt als Heizbeginn, anschließend gilt Heizbetrieb. Parallele Ventile teilen sich eine Uhr. Eine Lücke belegt weder Start noch Abschaltung.

Prüfbezug · [REQ-PLN-0041](gesamt.md#REQ-PLN-0041)

Verwandt · [TEST-00866](nachweismatrix.md#TEST-00866)

<a id="TEST-00875"></a>

### TEST-00875 · test_room_outlook.py

direkt · [`test_balance_conserves_energy_and_integrates_valve_stroke`](../../../tests/test_room_outlook.py#L96)

Bei Stillstand, Teil- und Volllast entspricht die Speicheränderung der zugeführten Energie abzüglich Außenverlust. Der mittlere Ventilhub enthält auch die Zeit nach Erreichen des Endanschlags.

Prüfbezug · [REQ-PLN-0041](gesamt.md#REQ-PLN-0041)

Verwandt · [TEST-00866](nachweismatrix.md#TEST-00866)

<a id="TEST-00876"></a>

### TEST-00876 · test_room_outlook.py

direkt · [`test_balance_changes_only_the_display_curve`](../../../tests/test_room_outlook.py#L110)

Ungültige Parameter werden abgewiesen. Die Wärmebilanz verändert die angezeigte Kurve bei gleichem Startwert und unverändertem Plan und Archiv.

Prüfbezug · [REQ-PLN-0041](gesamt.md#REQ-PLN-0041)

Verwandt · [TEST-00866](nachweismatrix.md#TEST-00866) · [TEST-00878](nachweismatrix.md#TEST-00878) · [TEST-00879](nachweismatrix.md#TEST-00879) · [TEST-00880](nachweismatrix.md#TEST-00880)

<a id="TEST-00877"></a>

### TEST-00877 · test_heating_panel.mjs

direkt · [`OBSERVE distinguishes overlapping archive issues by age and explains the physical estimate`](../../../tests/test_heating_panel.mjs#L1185)

Die Karte unterscheidet Archivpunkte nach Ausgabealter und macht überlagerte Punkte einzeln zugänglich. Die Wärmebilanz erklärt die Annahme für die nächste Stunde.

Prüfbezug · [REQ-PLN-0041](gesamt.md#REQ-PLN-0041)

Verwandt · [TEST-00869](nachweismatrix.md#TEST-00869)

<a id="TEST-00878"></a>

### TEST-00878 · test_room_outlook.py

direkt · [`test_balance_restarts_only_from_contiguous_history`](../../../tests/test_room_outlook.py#L130)

Eine Befehlslücke begrenzt die Initialisierung auf die zusammenhängende Zeit danach. Unter vier Stunden entfällt die Bilanz.

Prüfbezug · [REQ-PLN-0041](gesamt.md#REQ-PLN-0041)

Verwandt · [TEST-00876](nachweismatrix.md#TEST-00876)

<a id="TEST-00879"></a>

### TEST-00879 · test_room_outlook.py

direkt · [`test_pressure_stage_selects_fixed_flows_without_interpolation`](../../../tests/test_room_outlook.py#L147)

Der Stufenwechsel wählt ausschließlich hinterlegte Durchflüsse. Unbekannte aktive Zweige verhindern die Summenbildung. Ungültige Stufen und Raten werden abgewiesen.

Prüfbezug · [REQ-PLN-0041](gesamt.md#REQ-PLN-0041)

Verwandt · [TEST-00876](nachweismatrix.md#TEST-00876)

<a id="TEST-00880"></a>

### TEST-00880 · test_room_outlook.py

direkt · [`test_balance_tracks_settled_mixed_supply_and_never_guesses_stage_flow`](../../../tests/test_room_outlook.py#L173)

Nur ein neuer Vorlaufwert nach durchgehender voller Anforderung beeinflusst die Bilanz. Die Rate bleibt fest und eine fehlende Stufenmessung verhindert die Berechnung bei Durchfluss.

Prüfbezug · [REQ-PLN-0041](gesamt.md#REQ-PLN-0041)

Verwandt · [TEST-00876](nachweismatrix.md#TEST-00876) · [TEST-00881](nachweismatrix.md#TEST-00881) · [TEST-00882](nachweismatrix.md#TEST-00882)

<a id="TEST-00881"></a>

### TEST-00881 · test_room_outlook.py

direkt · [`test_separate_surfaces_conserve_energy_with_measured_and_modelled_outlets`](../../../tests/test_room_outlook.py#L206)

Zwei Heizkreise erhalten die Gesamtenergie in der Bilanz mit berechnetem und gemessenem Austritt. Geringerer Übergang hält die Oberfläche wärmer und erwärmt den Raum langsamer.

Prüfbezug · [REQ-PLN-0041](gesamt.md#REQ-PLN-0041)

Verwandt · [TEST-00880](nachweismatrix.md#TEST-00880)

<a id="TEST-00882"></a>

### TEST-00882 · test_room_outlook.py

direkt · [`test_surface_parameters_and_return_require_local_evidence`](../../../tests/test_room_outlook.py#L225)

Das Profil weist unbekannte Zonen, ungültige Flächen und Kapazitäten ab. Nur beobachtete, plausible Rückläufe nach der Einschwingzeit wirken bei Vollanforderung. Rückdatierte widersprüchliche Einschaltmeldungen qualifizieren keine Messung. Lokale Raumkapazität und Verlustleitwert wirken wie gleichwertige globale Parameter, ohne die Vorlage zu verändern.

Prüfbezug · [REQ-PLN-0041](gesamt.md#REQ-PLN-0041)

Verwandt · [TEST-00880](nachweismatrix.md#TEST-00880) · [TEST-00883](nachweismatrix.md#TEST-00883)

<a id="TEST-00883"></a>

### TEST-00883 · test_room_outlook.py

direkt · [`test_return_cannot_heat_water_above_all_sources`](../../../tests/test_room_outlook.py#L288)

Die Bilanz verwirft widersprüchliche Rücklaufleistungen, die Wasser über alle Wärmequellen erhitzen würden. Gespeicherte höhere Temperaturen bleiben beim Abkühlen möglich.

Prüfbezug · [REQ-PLN-0041](gesamt.md#REQ-PLN-0041)

Verwandt · [TEST-00882](nachweismatrix.md#TEST-00882)

<a id="TEST-00884"></a>

### TEST-00884 · test_room_habits.py

direkt · [`test_habits_learn_mornings_and_groups_without_future_samples`](../../../tests/test_room_habits.py#L56)

Die morgendliche Öffnung ist wahrscheinlicher als nachts. Gemeinsame Öffnungen, Zeitversatz, Energie und CO₂-Ersatz stammen aus früheren Daten. Zukünftige Werte ändern das Modell nicht. Später verfügbare Temperaturpaare ergänzen fehlende Raten. Profilwerte sind vorläufig und erfordern einen Außenwert.

Prüfbezug · [REQ-PLN-0041](gesamt.md#REQ-PLN-0041)

<a id="TEST-00885"></a>

### TEST-00885 · test_room_habits.py

direkt · [`test_recovery_and_open_alternatives_use_observed_deficit_once`](../../../tests/test_room_habits.py#L112)

Laufende Öffnungen verwenden die verbleibende Zeit. Nach Schließen beginnt die Erholung am Messwert. Lücken und nicht belegte Langöffnungen erhalten keine fiktive Kurve.

Prüfbezug · [REQ-PLN-0041](gesamt.md#REQ-PLN-0041)

Verwandt · [TEST-00890](nachweismatrix.md#TEST-00890) · [TEST-00891](nachweismatrix.md#TEST-00891)

<a id="TEST-00886"></a>

### TEST-00886 · test_room_habits.py

direkt · [`test_recorder_survey_incremental_tail_and_scope_change`](../../../tests/test_room_habits.py#L129)

Der Recorder-Scan lernt inkrementell oder auf Anforderung vollständig. Nur ein Leser läuft, bis zum atomaren Austausch bleibt der bisherige Stand bestehen. Ein Sensorwechsel verwirft den Modellstand.

Prüfbezug · [REQ-PLN-0041](gesamt.md#REQ-PLN-0041)

<a id="TEST-00887"></a>

### TEST-00887 · test_room_habits.py

direkt · [`test_presence_scope_and_unconfirmed_room_measurements`](../../../tests/test_room_habits.py#L186)

Binäre Präsenzkontakte respektieren das vorgegebene Messwertalter. Geschätzte und optimistische Raumtemperaturen sind im Lernbestand ausgeschlossen.

Prüfbezug · [REQ-PLN-0041](gesamt.md#REQ-PLN-0041)

<a id="TEST-00888"></a>

### TEST-00888 · test_room_habits.py

direkt · [`test_comparison_excludes_boundary_and_unknown_pools`](../../../tests/test_room_habits.py#L203)

Die Trainingszeile unmittelbar vor der Prüfgrenze bleibt ausgeschlossen. Bestätigte Zonen übernehmen keine CO₂-Ersatzdaten aus ungeprüften Lernständen.

Prüfbezug · [REQ-PLN-0041](gesamt.md#REQ-PLN-0041)

<a id="TEST-00889"></a>

### TEST-00889 · test_room_outlook.py

direkt · [`test_airing_replaces_window_terms_without_changing_shadow_or_archive`](../../../tests/test_room_outlook.py#L303)

Die Anzeige ersetzt den vorhandenen Fensterterm einmalig. Messarchiv und SHADOW bleiben identisch. Bei anderem Profil entfallen die Szenarien.

Prüfbezug · [REQ-PLN-0041](gesamt.md#REQ-PLN-0041)

<a id="TEST-00890"></a>

### TEST-00890 · test_room_habits.py

direkt · [`test_rate_change_requires_two_independent_days_and_reverts`](../../../tests/test_room_habits.py#L221)

Eine vorübergehend schwächere Abkühlung benötigt zwei getrennte Prüftage und einen Vorteil gegenüber der konkreten Vergleichsrate. Ohne Beleg entfällt die Übernahme. Dauer, Energie, Öffnungsrisiko und bereits laufende Öffnungen bleiben gleich.

Prüfbezug · [REQ-PLN-0041](gesamt.md#REQ-PLN-0041)

Verwandt · [TEST-00885](nachweismatrix.md#TEST-00885)

<a id="TEST-00891"></a>

### TEST-00891 · test_room_habits.py

direkt · [`test_long_opening_relaxes_without_double_counting_or_heat_creation`](../../../tests/test_room_habits.py#L250)

Bei langem Lüften kann sich die gemessene Temperatur trotz fortdauernder Öffnung erholen. Die Kurve startet am Messwert und bleibt unter der Variante bei sofortiger Schließung. Die Lösung erreicht den vorgegebenen Verlust am Ende einer vollständigen Öffnung.

Prüfbezug · [REQ-PLN-0041](gesamt.md#REQ-PLN-0041)

Verwandt · [TEST-00885](nachweismatrix.md#TEST-00885)

<a id="TEST-00892"></a>

### TEST-00892 · test_room_mpc.py

direkt · [`test_grid_events_and_time_weighted_error`](../../../tests/test_room_mpc.py#L23)

Das 48-Stunden-Grundraster enthält 174 Intervalle. Zusätzliche Knoten ändern die zeitgewichtete Fehlerfläche nicht.

Prüfbezug · [REQ-PLN-0042](gesamt.md#REQ-PLN-0042)

<a id="TEST-00893"></a>

### TEST-00893 · test_room_mpc.py

direkt · [`test_stroke_reversal_shared_pump_and_fixed_stage_energy`](../../../tests/test_room_mpc.py#L39)

Gemeinsame Pumpenlaufzeit und Ventilhub einschließlich Umkehr ergeben die integrierte Wärme der festen Druckstufe.

Prüfbezug · [REQ-PLN-0042](gesamt.md#REQ-PLN-0042)

<a id="TEST-00894"></a>

### TEST-00894 · test_room_mpc.py

direkt · [`test_hydraulic_limits_locks_dwell_and_unknown_energy`](../../../tests/test_room_mpc.py#L61)

Hydraulische Sperren, Mindestlaufzeit und Pausen schließen unzulässige Kombinationen aus. Unbekannte Wärmemengen bleiben unbekannt.

Prüfbezug · [REQ-PLN-0042](gesamt.md#REQ-PLN-0042)

<a id="TEST-00895"></a>

### TEST-00895 · test_room_mpc.py

direkt · [`test_continuous_response_peak_and_terminal_afterheat`](../../../tests/test_room_mpc.py#L84)

Analytische Nachwärmespitze und minutengenaue Referenz stimmen überein. Das Horizontende beseitigt die Restwärme nicht.

Prüfbezug · [REQ-PLN-0042](gesamt.md#REQ-PLN-0042)

<a id="TEST-00896"></a>

### TEST-00896 · test_room_mpc.py

direkt · [`test_dry_ceiling_for_coupled_room_and_minute_recheck`](../../../tests/test_room_mpc.py#L101)

Eine durchlaufende Leitung darf das Komfortmaximum im Nachbarraum überschreiten. Die Überschreitung wird ausgewiesen und zusätzliche direkte Wärme dort verworfen. Das Ergebnis wird minütlich nachgerechnet.

Prüfbezug · [REQ-PLN-0042](gesamt.md#REQ-PLN-0042)

<a id="TEST-00897"></a>

### TEST-00897 · test_room_mpc.py

direkt · [`test_search_replays_previous_refines_and_preserves_input`](../../../tests/test_room_mpc.py#L145)

Die Suche bewertet den Vorgänger erneut und verändert seine Daten nicht. Der Komfortfehler steigt gegenüber dem zulässigen Startplan nicht.

Prüfbezug · [REQ-PLN-0042](gesamt.md#REQ-PLN-0042)

<a id="TEST-00898"></a>

### TEST-00898 · test_room_mpc.py

direkt · [`test_budget_initial_dwell_and_infeasible_lock`](../../../tests/test_room_mpc.py#L163)

Ein erschöpftes Budget bleibt sichtbar. Ein Konflikt von Sperre und Restlaufzeit liefert keinen zulässigen Impuls.

Prüfbezug · [REQ-PLN-0042](gesamt.md#REQ-PLN-0042)

Verwandt · [TEST-00904](nachweismatrix.md#TEST-00904) · [TEST-00905](nachweismatrix.md#TEST-00905)

<a id="TEST-00899"></a>

### TEST-00899 · test_room_mpc.py

direkt · [`test_priority_and_reference_modes`](../../../tests/test_room_mpc.py#L178)

Die Rangfolge trennt Obergrenze, Mindestdefizit, Nominalfehler, Energie und Startzeit. Alle drei Raster ergeben denselben stationären Fehler.

Prüfbezug · [REQ-PLN-0042](gesamt.md#REQ-PLN-0042)

<a id="TEST-00900"></a>

### TEST-00900 · test_room_adaptive.py

direkt · [`test_preview_exact_minute_deadline_and_restored_limit`](../../../tests/test_room_adaptive.py#L27)

Ein Einzeltermin beginnt minutengenau, setzt den Nominalwert erst nach Frist und endet ohne Änderung der Quelle. Ungültige Eingaben werden verworfen. Nach einer Vorschau ohne Maximum gilt wieder die Folgegrenze.

Prüfbezug · [REQ-PLN-0042](gesamt.md#REQ-PLN-0042)

<a id="TEST-00901"></a>

### TEST-00901 · test_room_adaptive.py

direkt · [`test_following_maximum_vetoes_terminal_pulse`](../../../tests/test_room_adaptive.py#L51)

Nachwärme eines späten Impulses verletzt die nächste Obergrenze und wird trotz zulässiger Temperaturen innerhalb der 48 Stunden erkannt.

Prüfbezug · [REQ-PLN-0042](gesamt.md#REQ-PLN-0042)

<a id="TEST-00902"></a>

### TEST-00902 · test_room_adaptive.py

direkt · [`test_manual_shared_branch_and_measured_recovery_boundary`](../../../tests/test_room_adaptive.py#L63)

Ein mitversorgter manueller Raum sperrt den gemeinsamen Ventilzweig. Die Erholung endet nach der verbleibenden Frist.

Prüfbezug · [REQ-PLN-0042](gesamt.md#REQ-PLN-0042)

<a id="TEST-00903"></a>

### TEST-00903 · test_room_adaptive.py

direkt · [`test_airing_optional_data_and_recovery_past_last_knot`](../../../tests/test_room_adaptive.py#L79)

Fehlende oder negative Verlustdaten erzeugen keine Erwärmung. Das Defizit klingt auch nach dem letzten Kurvenpunkt ab.

Prüfbezug · [REQ-PLN-0042](gesamt.md#REQ-PLN-0042)

<a id="TEST-00904"></a>

### TEST-00904 · test_room_adaptive.py

direkt · [`test_staggered_due_times_and_input_changes`](../../../tests/test_room_adaptive.py#L95)

Die sechs Fälligkeiten erweitern die Suche. Sperren, Wetteränderungen und abgelaufene Vorpläne erzwingen eine Gesamtprüfung. Eine Raumabweichung erweitert die Suche auf mindestens drei Stunden.

Prüfbezug · [REQ-PLN-0042](gesamt.md#REQ-PLN-0042)

Verwandt · [TEST-00898](nachweismatrix.md#TEST-00898)

<a id="TEST-00905"></a>

### TEST-00905 · test_room_adaptive.py

direkt · [`test_minute_search_keeps_far_heat_and_checks_full_tail`](../../../tests/test_room_adaptive.py#L123)

Die Nahsuche erhält ferne Impulse, prüft 48 Stunden, verwirft gesperrte Folgen und überspringt eine nutzlose Suche im eingeschwungenen Zustand.

Prüfbezug · [REQ-PLN-0042](gesamt.md#REQ-PLN-0042)

Verwandt · [TEST-00898](nachweismatrix.md#TEST-00898) · [TEST-00906](nachweismatrix.md#TEST-00906) · [TEST-00907](nachweismatrix.md#TEST-00907) · [TEST-00909](nachweismatrix.md#TEST-00909) · [TEST-00910](nachweismatrix.md#TEST-00910) · [TEST-00911](nachweismatrix.md#TEST-00911) · [TEST-00912](nachweismatrix.md#TEST-00912)

<a id="TEST-00906"></a>

### TEST-00906 · test_room_mpc.py

direkt · [`test_compaction_replays_joint_strokes_and_preserves_each_zone`](../../../tests/test_room_mpc.py#L198)

Zusammenlegen reduziert Wärme und Schaltungen im Referenzfall. Eine Verschlechterung im durchquerten Raum verhindert die Übernahme.

Prüfbezug · [REQ-PLN-0042](gesamt.md#REQ-PLN-0042)

Verwandt · [TEST-00905](nachweismatrix.md#TEST-00905) · [TEST-00908](nachweismatrix.md#TEST-00908)

<a id="TEST-00907"></a>

### TEST-00907 · test_room_mpc.py

direkt · [`test_compaction_retimes_only_known_energy_inside_open_horizon`](../../../tests/test_room_mpc.py#L226)

Gemeinsames Verschieben und Kürzen spart bei bekannter Energie. Unbekannter Durchfluss und festgeschriebene Fernimpulse bleiben geschützt.

Prüfbezug · [REQ-PLN-0042](gesamt.md#REQ-PLN-0042)

Verwandt · [TEST-00905](nachweismatrix.md#TEST-00905)

<a id="TEST-00908"></a>

### TEST-00908 · test_room_mpc.py

direkt · [`test_synchronous_compaction_avoids_short_shared_pump_pause`](../../../tests/test_room_mpc.py#L248)

Fünf synchron getaktete Ventile lassen sich gemeinsam mit weniger Wärme und Schaltungen zusammenlegen. Die isolierte Änderung verletzt die Pumpenpause.

Prüfbezug · [REQ-PLN-0042](gesamt.md#REQ-PLN-0042)

Verwandt · [TEST-00906](nachweismatrix.md#TEST-00906)

<a id="TEST-00909"></a>

### TEST-00909 · test_room_adaptive.py

direkt · [`test_night_setback_profile_and_spring_clock`](../../../tests/test_room_adaptive.py#L162)

Validiert Opt-in, Grenzen und sieben bzw. neun reale Stunden bei Zeitumstellung. Eine Nacht ohne Komfortmaximum erzeugt keine Restwärmegrenze.

Prüfbezug · [REQ-PLN-0042](gesamt.md#REQ-PLN-0042)

Verwandt · [TEST-00905](nachweismatrix.md#TEST-00905)

<a id="TEST-00910"></a>

### TEST-00910 · test_room_adaptive.py

direkt · [`test_night_setback_only_decaying_heat_with_joint_budget`](../../../tests/test_room_adaptive.py#L190)

Nur abklingende Restwärme passt in das gemeinsame Nachtbudget. Folgeimpulse, Tagesgrenze und Nachlauf bleiben geprüft.

Prüfbezug · [REQ-PLN-0042](gesamt.md#REQ-PLN-0042)

Verwandt · [TEST-00905](nachweismatrix.md#TEST-00905) · [TEST-00914](nachweismatrix.md#TEST-00914) · [TEST-00915](nachweismatrix.md#TEST-00915) · [TEST-00916](nachweismatrix.md#TEST-00916) · [TEST-00917](nachweismatrix.md#TEST-00917)

<a id="TEST-00911"></a>

### TEST-00911 · test_room_adaptive.py

direkt · [`test_night_cap_survives_plan_invalidation_and_restart`](../../../tests/test_room_adaptive.py#L212)

Ein gespeicherter Nachtwert bleibt nach erneutem Öffnen der Datenbank trotz gestiegener Basis erhalten.

Prüfbezug · [REQ-PLN-0042](gesamt.md#REQ-PLN-0042)

Verwandt · [TEST-00905](nachweismatrix.md#TEST-00905) · [TEST-00913](nachweismatrix.md#TEST-00913)

<a id="TEST-00912"></a>

### TEST-00912 · test_shadow_diagnostics.py

direkt · [`test_night_reference_is_independent_of_cached_plan`](../../../tests/test_shadow_diagnostics.py#L387)

HA-Hintergrundberechnung hält die Obergrenzen auch nach Verwerfen des flüchtigen Plans.

Prüfbezug · [REQ-PLN-0042](gesamt.md#REQ-PLN-0042)

Verwandt · [TEST-00905](nachweismatrix.md#TEST-00905)

<a id="TEST-00913"></a>

### TEST-00913 · test_p0_backup.py

direkt · [`test_night_limits_validate_before_export_and_restore_old_schema`](../../../tests/test_p0_backup.py#L351)

Gültige Nachtgrenzen überstehen die Wiederherstellung. Altbestände ohne Nachtgrenzen bleiben nutzbar. Defekte Einträge verhindern den Export.

Prüfbezug · [REQ-PLN-0042](gesamt.md#REQ-PLN-0042)

Verwandt · [TEST-00911](nachweismatrix.md#TEST-00911)

<a id="TEST-00914"></a>

### TEST-00914 · test_room_adaptive.py

direkt · [`test_preheat_latest_minute_accounts_for_hydraulic_limit`](../../../tests/test_room_adaptive.py#L248)

Der späteste Beginn berücksichtigt die gleichzeitig nutzbaren Heizkreise. Identische Bedingungen liefern denselben Beginn vor und nach Mittag sowie über Mitternacht.

Prüfbezug · [REQ-PLN-0042](gesamt.md#REQ-PLN-0042)

Verwandt · [TEST-00910](nachweismatrix.md#TEST-00910) · [TEST-00918](nachweismatrix.md#TEST-00918) · [TEST-00919](nachweismatrix.md#TEST-00919) · [TEST-00920](nachweismatrix.md#TEST-00920) · [TEST-00921](nachweismatrix.md#TEST-00921) · [TEST-00922](nachweismatrix.md#TEST-00922) · [TEST-00932](nachweismatrix.md#TEST-00932)

<a id="TEST-00915"></a>

### TEST-00915 · test_room_adaptive.py

direkt · [`test_preheat_never_excuses_earlier_heat_or_a_different_night`](../../../tests/test_room_adaptive.py#L277)

Vorheizen erlaubt weder frühere Überschreitungen noch eine Ausnahme in einer anderen Nacht.

Prüfbezug · [REQ-PLN-0042](gesamt.md#REQ-PLN-0042)

Verwandt · [TEST-00910](nachweismatrix.md#TEST-00910)

<a id="TEST-00916"></a>

### TEST-00916 · test_room_adaptive.py

direkt · [`test_morning_preheat_preserves_prior_residual_and_own_closing_stroke`](../../../tests/test_room_adaptive.py#L293)

Die Prüfung trennt zulässige Restwärme und den Schließhub des Vorheizimpulses.

Prüfbezug · [REQ-PLN-0042](gesamt.md#REQ-PLN-0042)

Verwandt · [TEST-00910](nachweismatrix.md#TEST-00910)

<a id="TEST-00917"></a>

### TEST-00917 · test_room_adaptive.py

direkt · [`test_morning_flow_limit_prefers_two_smaller_groups`](../../../tests/test_room_adaptive.py#L315)

Bei begrenztem Durchfluss wird die stärkere Kombination zweier kleiner Gruppen verwendet.

Prüfbezug · [REQ-PLN-0042](gesamt.md#REQ-PLN-0042)

Verwandt · [TEST-00910](nachweismatrix.md#TEST-00910)

<a id="TEST-00918"></a>

### TEST-00918 · test_room_mpc.py

direkt · [`test_followup_pulse_preserves_first_minimum_and_next_night`](../../../tests/test_room_mpc.py#L272)

Der Folgeimpuls hält die Pause ein, erreicht das zweite Minimum und lässt das erste Ziel und die nächste Nachtgrenze intakt.

Prüfbezug · [REQ-PLN-0042](gesamt.md#REQ-PLN-0042)

Verwandt · [TEST-00914](nachweismatrix.md#TEST-00914) · [TEST-00924](nachweismatrix.md#TEST-00924) · [TEST-00925](nachweismatrix.md#TEST-00925) · [TEST-00926](nachweismatrix.md#TEST-00926) · [TEST-00927](nachweismatrix.md#TEST-00927) · [TEST-00928](nachweismatrix.md#TEST-00928) · [TEST-00929](nachweismatrix.md#TEST-00929) · [TEST-00930](nachweismatrix.md#TEST-00930) · [TEST-00931](nachweismatrix.md#TEST-00931)

<a id="TEST-00919"></a>

### TEST-00919 · test_room_mpc.py

direkt · [`test_deadline_after_previous_transition_respects_later_cap`](../../../tests/test_room_mpc.py#L290)

Eine spätere Zielminute wird auch ohne Vorheizfenster bewertet. Die spätere Obergrenze verkürzt die Zufuhr und der Fehlbetrag bleibt sichtbar.

Prüfbezug · [REQ-PLN-0042](gesamt.md#REQ-PLN-0042)

Verwandt · [TEST-00914](nachweismatrix.md#TEST-00914)

<a id="TEST-00920"></a>

### TEST-00920 · test_room_mpc.py

direkt · [`test_same_heat_earlier_reduces_late_residual`](../../../tests/test_room_mpc.py#L307)

Eine gleich lange frühere Anforderung liefert im Test morgens mehr und am späten Abend weniger zusätzliche Wärme bei gleicher Energie.

Prüfbezug · [REQ-PLN-0042](gesamt.md#REQ-PLN-0042)

Verwandt · [TEST-00914](nachweismatrix.md#TEST-00914)

<a id="TEST-00921"></a>

### TEST-00921 · test_room_mpc.py

direkt · [`test_already_met_future_minimum_does_not_delay_current_heating`](../../../tests/test_room_mpc.py#L321)

Ein später bereits gedecktes Minimum verdrängt keinen akut erforderlichen Heizimpuls.

Prüfbezug · [REQ-PLN-0042](gesamt.md#REQ-PLN-0042)

Verwandt · [TEST-00914](nachweismatrix.md#TEST-00914)

<a id="TEST-00922"></a>

### TEST-00922 · test_room_adaptive.py

direkt · [`test_next_setback_advances_and_shortens_preheat`](../../../tests/test_room_adaptive.py#L328)

Die folgende Nachtgrenze führt zu einem früheren, kürzeren Impuls. Das Minimum und die nachfolgende Restwärmegrenze werden eingehalten.

Prüfbezug · [REQ-PLN-0042](gesamt.md#REQ-PLN-0042)

Verwandt · [TEST-00914](nachweismatrix.md#TEST-00914) · [TEST-00923](nachweismatrix.md#TEST-00923)

<a id="TEST-00923"></a>

### TEST-00923 · test_room_adaptive.py

direkt · [`test_second_morning_uses_following_setback_beyond_horizon`](../../../tests/test_room_adaptive.py#L345)

Für das zweite Morgenziel wird die anschließende Nachtgrenze im Nachlauf über 48 Stunden hinaus berücksichtigt.

Prüfbezug · [REQ-PLN-0042](gesamt.md#REQ-PLN-0042)

Verwandt · [TEST-00922](nachweismatrix.md#TEST-00922)

<a id="TEST-00924"></a>

### TEST-00924 · test_room_mpc_air.py

direkt · [`test_energy_conservation_and_rebound`](../../../tests/test_room_mpc_air.py#L34)

Ohne Hüllverluste bleibt die entnommene Energie auch bei Erwärmung der Luft erhalten.

Prüfbezug · [REQ-PLN-0042](gesamt.md#REQ-PLN-0042)

Verwandt · [TEST-00918](nachweismatrix.md#TEST-00918)

<a id="TEST-00925"></a>

### TEST-00925 · test_room_mpc_air.py

direkt · [`test_live_co2_timing_probabilities_and_zero_heat`](../../../tests/test_room_mpc_air.py#L49)

CO₂-Anstieg und Richtwert verändern den Zeitkorridor. Nullwerte, Abwesenheit und offene Kontakte werden respektiert.

Prüfbezug · [REQ-PLN-0042](gesamt.md#REQ-PLN-0042)

Verwandt · [TEST-00918](nachweismatrix.md#TEST-00918)

<a id="TEST-00926"></a>

### TEST-00926 · test_room_mpc_air.py

direkt · [`test_disjoint_manual_alternatives_and_future_slots`](../../../tests/test_room_mpc_air.py#L66)

Zeitvarianten teilen sich eine Entnahme. Nur frühere Trainingsdaten liefern weitere Öffnungen.

Prüfbezug · [REQ-PLN-0042](gesamt.md#REQ-PLN-0042)

Verwandt · [TEST-00918](nachweismatrix.md#TEST-00918)

<a id="TEST-00927"></a>

### TEST-00927 · test_room_mpc_air.py

direkt · [`test_reserve_cannot_credit_heat_after_window_lock_or_break_dry_cap`](../../../tests/test_room_mpc_air.py#L87)

Nach Öffnung gelieferte Wärme wird nicht angerechnet. Das trockene Maximum bleibt wirksam.

Prüfbezug · [REQ-PLN-0042](gesamt.md#REQ-PLN-0042)

Verwandt · [TEST-00918](nachweismatrix.md#TEST-00918)

<a id="TEST-00928"></a>

### TEST-00928 · test_room_mpc_air.py

direkt · [`test_co2_replanning_keeps_lock_and_long_refresh_priority`](../../../tests/test_room_mpc_air.py#L102)

Geänderte Lüftungsprognosen erweitern die Suche ohne Sperren oder längere Stufen zu verdrängen.

Prüfbezug · [REQ-PLN-0042](gesamt.md#REQ-PLN-0042)

Verwandt · [TEST-00918](nachweismatrix.md#TEST-00918)

<a id="TEST-00929"></a>

### TEST-00929 · test_room_mpc_air.py

direkt · [`test_real_adapter_recomputes_without_fictitious_debt_or_profile_mutation`](../../../tests/test_room_mpc_air.py#L117)

Frische Sensordaten ersetzen die erwartete Entnahme. Profil und manuelle Sperren bleiben erhalten.

Prüfbezug · [REQ-PLN-0042](gesamt.md#REQ-PLN-0042)

Verwandt · [TEST-00918](nachweismatrix.md#TEST-00918)

<a id="TEST-00930"></a>

### TEST-00930 · test_room_mpc_air.py

direkt · [`test_preheating_compares_stored_heat_before_uncertain_opening`](../../../tests/test_room_mpc_air.py#L142)

Ohne regulären Bedarf bleibt das Lüftungsdefizit sichtbar. Eine mögliche Öffnung allein löst keinen zusätzlichen Impuls aus.

Prüfbezug · [REQ-PLN-0042](gesamt.md#REQ-PLN-0042)

Verwandt · [TEST-00918](nachweismatrix.md#TEST-00918) · [TEST-00933](nachweismatrix.md#TEST-00933) · [TEST-00934](nachweismatrix.md#TEST-00934) · [TEST-00935](nachweismatrix.md#TEST-00935) · [TEST-00936](nachweismatrix.md#TEST-00936)

<a id="TEST-00931"></a>

### TEST-00931 · test_room_mpc_air.py

direkt · [`test_recovery_weights_once_and_replan_discards_cancelled_extraction`](../../../tests/test_room_mpc_air.py#L162)

Die Öffnungswahrscheinlichkeit geht nur einmal in die erwartete Reserve ein. Bei Null entfällt die Entnahme.

Prüfbezug · [REQ-PLN-0042](gesamt.md#REQ-PLN-0042)

Verwandt · [TEST-00918](nachweismatrix.md#TEST-00918)

<a id="TEST-00932"></a>

### TEST-00932 · test_room_adaptive.py

direkt · [`test_evening_preheat_preserves_existing_minimum_during_cooling`](../../../tests/test_room_adaptive.py#L358)

Ein fallender Raum benötigt einen Halteimpuls vor dem späteren Vorheiztermin. Beide Mindestwerte bleiben erreichbar.

Prüfbezug · [REQ-PLN-0042](gesamt.md#REQ-PLN-0042)

Verwandt · [TEST-00914](nachweismatrix.md#TEST-00914)

<a id="TEST-00933"></a>

### TEST-00933 · test_room_mpc_air.py

direkt · [`test_retime_existing_pulse_only_with_stored_heat_benefit`](../../../tests/test_room_mpc_air.py#L176)

Bei steigender CO₂-Kurve sinkt das Wiedererwärmungsdefizit durch einen früheren Start bei gleicher Pulsdauer, Energie und Schaltzahl ohne höheren Nominalfehler. Fehlende oder niedrige Werte lösen keine Verschiebung aus.

Prüfbezug · [REQ-PLN-0042](gesamt.md#REQ-PLN-0042)

Verwandt · [TEST-00930](nachweismatrix.md#TEST-00930)

<a id="TEST-00934"></a>

### TEST-00934 · test_room_mpc_air.py

direkt · [`test_retiming_never_buys_a_reserve_or_moves_fixed_suffix`](../../../tests/test_room_mpc_air.py#L204)

Kein Zusatzimpuls bei leerem Fahrplan. Laufende und im festen Fernplan liegende Impulse bleiben unverändert.

Prüfbezug · [REQ-PLN-0042](gesamt.md#REQ-PLN-0042)

Verwandt · [TEST-00930](nachweismatrix.md#TEST-00930)

<a id="TEST-00935"></a>

### TEST-00935 · test_room_mpc_air.py

direkt · [`test_replay_learns_air_response_without_site_physics`](../../../tests/test_room_mpc_air.py#L220)

Aus abgeschlossenen Recorder-Episoden entsteht ohne Speicherprofil eine reduzierte Reaktion. Fehlende Speichermasse bleibt unbekannt. Spätere Modelle sind gesperrt.

Prüfbezug · [REQ-PLN-0042](gesamt.md#REQ-PLN-0042)

Verwandt · [TEST-00930](nachweismatrix.md#TEST-00930)

<a id="TEST-00936"></a>

### TEST-00936 · test_room_mpc_air.py

direkt · [`test_suppressed_loss_cannot_reappear_through_background_history`](../../../tests/test_room_mpc_air.py#L240)

Bei Urlaub oder ausbleibendem Wärmeverlust bleibt auch die Grundplanung ohne Lüftungsverlust.

Prüfbezug · [REQ-PLN-0042](gesamt.md#REQ-PLN-0042)

Verwandt · [TEST-00930](nachweismatrix.md#TEST-00930)

<a id="TEST-00937"></a>

### TEST-00937 · test_room_physics_fit.py

direkt · [`test_identifies_effective_rc_and_delayed_heat_and_pairs_errors`](../../../tests/test_room_physics_fit.py#L48)

Die bekannte Speicherverzögerung und Raumzeitkonstante werden aus getrennten Stunden bestimmt und am gleichen Bestand geprüft.

Prüfbezug · [REQ-PLN-0027](gesamt.md#REQ-PLN-0027)

<a id="TEST-00938"></a>

### TEST-00938 · test_room_physics_fit.py

direkt · [`test_future_temperatures_never_enter_a_scenario_and_test_does_not_change_fit`](../../../tests/test_room_physics_fit.py#L80)

Spätere Messungen ändern weder Parameter noch vorher ausgegebene Szenarien.

Prüfbezug · [REQ-PLN-0027](gesamt.md#REQ-PLN-0027)

<a id="TEST-00939"></a>

### TEST-00939 · test_room_physics_fit.py

direkt · [`test_unknown_active_shared_valve_is_not_an_off_command_or_nominal_heat`](../../../tests/test_room_physics_fit.py#L102)

Eine aktive gemeinsame Ventilgruppe mit unbekanntem Teilstrom sperrt die Wärmeschätzung.

Prüfbezug · [REQ-PLN-0027](gesamt.md#REQ-PLN-0027)

<a id="TEST-00940"></a>

### TEST-00940 · test_room_physics_fit.py

direkt · [`test_scenario_conserves_delayed_pulse_and_rejects_bad_inputs`](../../../tests/test_room_physics_fit.py#L126)

Ein verzögerter Puls erhält seinen Wärmeinhalt. Ungültige Eingaben werden verworfen.

Prüfbezug · [REQ-PLN-0027](gesamt.md#REQ-PLN-0027)

<a id="TEST-00941"></a>

### TEST-00941 · test_room_physics_fit.py

direkt · [`test_empty_unexcited_flat_or_incomplete_histories_and_cancellation`](../../../tests/test_room_physics_fit.py#L138)

Leere oder konstante Messreihen liefern keine Freigabe und ein Abbruch stoppt die Anpassung.

Prüfbezug · [REQ-PLN-0027](gesamt.md#REQ-PLN-0027)

<a id="TEST-00942"></a>

### TEST-00942 · test_room_physics_fit.py

direkt · [`test_incumbent_is_scored_on_the_same_scenarios_for_every_metric_and_horizon`](../../../tests/test_room_physics_fit.py#L161)

Der Vergleich mit einem vorhandenen Parametersatz nutzt die gleichen Zielstunden und Horizonte.

Prüfbezug · [REQ-PLN-0027](gesamt.md#REQ-PLN-0027)

<a id="TEST-00943"></a>

### TEST-00943 · test_room_physics_fit.py

direkt · [`test_open_windows_exclude_both_transitions_and_gaps_can_exhaust_selection`](../../../tests/test_room_physics_fit.py#L171)

Offene Fenster sperren beide Übergänge. Lücken können die Modellauswahl verhindern.

Prüfbezug · [REQ-PLN-0027](gesamt.md#REQ-PLN-0027)

<a id="TEST-00944"></a>

### TEST-00944 · test_room_physics_fit.py

direkt · [`test_prior_cannot_invent_heat_response_or_hide_reversed_cooling`](../../../tests/test_room_physics_fit.py#L181)

Eine Vorannahme kann eine fehlende Heizwirkung oder eine umgekehrte Verlustwirkung nicht legitimieren.

Prüfbezug · [REQ-PLN-0027](gesamt.md#REQ-PLN-0027)

<a id="TEST-00945"></a>

### TEST-00945 · test_room_physics_live.py

direkt · [`test_passive_fit_rebuild_and_scope`](../../../tests/test_room_physics_live.py#L38)

Der gestaffelte Scan erhält das aktive Profil, verhindert parallele Läufe und verbirgt fremde Ergebnisse nach einem Profilwechsel.

Prüfbezug · [REQ-PLN-0027](gesamt.md#REQ-PLN-0027)

<a id="TEST-00946"></a>

### TEST-00946 · test_room_physics_live.py

direkt · [`test_survey_close_source_change_and_empty_history`](../../../tests/test_room_physics_live.py#L63)

Schließen und Quellenwechsel verhindern den Austausch. Leere Historie liefert keine belastbare Schätzung.

Prüfbezug · [REQ-PLN-0027](gesamt.md#REQ-PLN-0027)

<a id="TEST-00947"></a>

### TEST-00947 · test_room_physics_live.py

direkt · [`test_live_retention_uses_wall_time_and_retries`](../../../tests/test_room_physics_live.py#L82)

Die tägliche Wartung realer Journale wiederholt Fehler nach einer Stunde und stoppt mit dem Beobachter.

Prüfbezug · [NFR-03](gesamt.md#NFR-03)

<a id="TEST-00948"></a>

### TEST-00948 · test_ha_integration.py

direkt · [`HeatingSimulationHATest.test_observe_report_sampling_and_profile_edit_guard`](../../../tests/test_ha_integration.py#L144)

Identische Meldungen erhalten den Fahrplan. Veraltete Profiländerungen und unbestätigter Programmverlust sind gesperrt.

Prüfbezug · [REQ-PLN-0022](gesamt.md#REQ-PLN-0022)

<a id="TEST-00949"></a>

### TEST-00949 · test_heating_panel.mjs

direkt · [`Forecast editor confirms program loss and keeps the original profile during refresh`](../../../tests/test_heating_panel.mjs#L3187)

Der Editor behält die ursprüngliche Profilbasis und bestätigt das Entfernen von Programmen ausdrücklich.

Prüfbezug · [REQ-PLN-0022](gesamt.md#REQ-PLN-0022)

<a id="TEST-00950"></a>

### TEST-00950 · test_room_physics_storage.py

direkt · [`test_separate_exchange_and_gain_from_idle_and_reheating`](../../../tests/test_room_physics_storage.py#L33)

Bei bekannter Referenz trennt die Ruheschätzung beide Austauschpfade. Der Gewinn folgt aus der Restbilanz und fehlt ohne Wärmeeintrag.

Prüfbezug · [REQ-PLN-0027](gesamt.md#REQ-PLN-0027)

<a id="TEST-00951"></a>

### TEST-00951 · test_room_physics_storage.py

direkt · [`test_stored_energy_is_released_once_and_only_running_heat_continues`](../../../tests/test_room_physics_storage.py#L52)

Die Energiebilanz des Speichers bleibt geschlossen. Bei abgeschaltetem Eingang wirkt nur gespeicherte Wärme, laufender Eintrag kann fortwirken.

Prüfbezug · [REQ-PLN-0027](gesamt.md#REQ-PLN-0027)

<a id="TEST-00952"></a>

### TEST-00952 · test_room_physics_storage.py

direkt · [`test_unobservable_internal_boundary_and_recent_airing`](../../../tests/test_room_physics_storage.py#L72)

Kollineare innere Referenzen werden verworfen. Lüftungsstunden und anschließende Erholung scheiden als Ruhebelege aus.

Prüfbezug · [REQ-PLN-0027](gesamt.md#REQ-PLN-0027)

<a id="TEST-00953"></a>

### TEST-00953 · test_room_physics_storage.py

direkt · [`test_reference_must_have_five_observed_idle_days`](../../../tests/test_room_physics_storage.py#L85)

Nach Ausschluss fehlender Referenzwerte sind je Austauschmodell fünf tatsächlich beobachtete Ruhetage nötig.

Prüfbezug · [REQ-PLN-0027](gesamt.md#REQ-PLN-0027)

<a id="TEST-00954"></a>

### TEST-00954 · test_room_physics_storage.py

direkt · [`test_continuous_heat_preserves_trailing_mean_scenario`](../../../tests/test_room_physics_storage.py#L94)

Bei Dauerbetrieb ohne ausreichend Schaltwechsel bleibt die bisherige Mittelwertprognose als Kandidat verfügbar und erreicht im Referenzfall unter 0,5 K mittleren 24-h-Fehler.

Prüfbezug · [REQ-PLN-0027](gesamt.md#REQ-PLN-0027)

<a id="TEST-00955"></a>

### TEST-00955 · test_heating_panel.mjs

direkt · [`Room identification separates idle exchange from unverified heat input`](../../../tests/test_heating_panel.mjs#L3237)

Bei isoliert belegter Auskühlung bleibt die Heizwirkung ungeprüft. Nur vollständige Parameter werden mit Gesamtleitwert und Zukunftsszenario angezeigt.

Prüfbezug · [REQ-PLN-0027](gesamt.md#REQ-PLN-0027)

<a id="TEST-00956"></a>

### TEST-00956 · test_room_hydraulics.py

direkt · [`test_indirect_balance_equal_trial_weight_and_scenarios`](../../../tests/test_room_hydraulics.py#L18)

Getrennte Einzelversuche zählen gleich und liefern einen Sensitivitätsbereich statt einer direkten Durchflussmessung.

Prüfbezug · [REQ-PLN-0027](gesamt.md#REQ-PLN-0027)

<a id="TEST-00957"></a>

### TEST-00957 · test_room_hydraulics.py

direkt · [`test_bad_points_are_not_flow_evidence`](../../../tests/test_room_hydraulics.py#L34)

Unplausible, fehlende, veraltete oder nicht isolierte Ablesungen belegen keinen Durchfluss.

Prüfbezug · [REQ-PLN-0027](gesamt.md#REQ-PLN-0027)

<a id="TEST-00958"></a>

### TEST-00958 · test_room_hydraulics.py

direkt · [`test_repeated_timestamp_stage_mismatch_and_unconfirmed_trial`](../../../tests/test_room_hydraulics.py#L44)

Doppelte Messzeit, falsche Druckstufe und unbestätigter Versuch dürfen keine Kalibrierung begründen.

Prüfbezug · [REQ-PLN-0027](gesamt.md#REQ-PLN-0027)

<a id="TEST-00959"></a>

### TEST-00959 · test_room_hydraulics.py

direkt · [`test_survey_preserves_original_and_never_uses_another_stage`](../../../tests/test_room_hydraulics.py#L62)

Die ursprünglichen Werte und Stufen bleiben getrennt. Leere Stufen erhalten keinen Ersatzdurchfluss.

Prüfbezug · [REQ-PLN-0027](gesamt.md#REQ-PLN-0027)

<a id="TEST-00960"></a>

### TEST-00960 · test_room_hydraulics.py

direkt · [`test_distributed_delay_and_heat_balance_at_variable_flow`](../../../tests/test_room_hydraulics.py#L80)

Bei wechselnder Strömung stimmen eingetragene, gespeicherte und abgegebene Energie der Transportzellen überein.

Prüfbezug · [REQ-PLN-0027](gesamt.md#REQ-PLN-0027)

<a id="TEST-00961"></a>

### TEST-00961 · test_room_hydraulics.py

direkt · [`test_clamp_offset_coupling_and_lag_are_not_water_temperatures`](../../../tests/test_room_hydraulics.py#L92)

Kontaktfehler, Umgebung und Zeitverzug unterscheiden die Fühleranzeige vom Wasser.

Prüfbezug · [REQ-PLN-0027](gesamt.md#REQ-PLN-0027)

<a id="TEST-00962"></a>

### TEST-00962 · test_room_hydraulics.py

direkt · [`test_transport_search_keeps_later_measurements_out_of_selection`](../../../tests/test_room_hydraulics.py#L110)

Spätere Messungen ändern die Wahl des Transportszenarios aus den ersten 25 Minuten nicht.

Prüfbezug · [REQ-PLN-0027](gesamt.md#REQ-PLN-0027)

<a id="TEST-00963"></a>

### TEST-00963 · test_room_hydraulics.py

direkt · [`test_transport_detailed_search_is_bounded_and_rejects_missing_evidence`](../../../tests/test_room_hydraulics.py#L126)

Die ausführliche Suche bleibt begrenzt und kennzeichnet unzureichende Messreihen.

Prüfbezug · [REQ-PLN-0027](gesamt.md#REQ-PLN-0027)

<a id="TEST-00964"></a>

### TEST-00964 · test_room_physics_opt.py

direkt · [`test_energy_matches_external_watt_hours_even_during_simultaneous_exchange`](../../../tests/test_room_physics_opt.py#L29)

Auch bei gleichzeitigem Austausch und entfernten Speichern bleibt die externe Energiebilanz geschlossen.

Prüfbezug · [REQ-PLN-0027](gesamt.md#REQ-PLN-0027)

<a id="TEST-00965"></a>

### TEST-00965 · test_room_physics_opt.py

direkt · [`test_observed_future_is_only_used_by_reconstruction_and_no_gap_is_filled`](../../../tests/test_room_physics_opt.py#L47)

Spätere Eingänge ändern nur die Rekonstruktion. Die Prognose überbrückt keine Messlücken.

Prüfbezug · [REQ-PLN-0027](gesamt.md#REQ-PLN-0027)

<a id="TEST-00966"></a>

### TEST-00966 · test_room_physics_opt.py

direkt · [`test_weighted_search_has_distinct_starts_complete_sweeps_and_held_out_test`](../../../tests/test_room_physics_opt.py#L72)

Die Mehrstartsuche prüft fünf vollständige Runden ohne maßgeblichen Gewinn. Spätere Testdaten verändern die Wahl nicht.

Prüfbezug · [REQ-PLN-0027](gesamt.md#REQ-PLN-0027)

<a id="TEST-00967"></a>

### TEST-00967 · test_room_physics_opt.py

direkt · [`test_missing_cells_are_explicit_and_never_redistribute_across_phases_or_horizons`](../../../tests/test_room_physics_opt.py#L98)

Die Gewichtung erhält beide Phasen und alle Horizonte bei fehlenden Einzelzellen oder verweigert die Auswertung.

Prüfbezug · [REQ-PLN-0027](gesamt.md#REQ-PLN-0027)

<a id="TEST-00968"></a>

### TEST-00968 · test_room_physics_opt.py

direkt · [`test_cancellation_and_insufficient_excitation_or_selection`](../../../tests/test_room_physics_opt.py#L114)

Die Identifikation reagiert auf Abbruch und verweigert unbelegte Heizwirkung oder Auswahl.

Prüfbezug · [REQ-PLN-0027](gesamt.md#REQ-PLN-0027)

<a id="TEST-00969"></a>

### TEST-00969 · test_room_physics_opt.py

direkt · [`test_observer_uses_only_recent_closed_balances_and_limits_initial_power`](../../../tests/test_room_physics_opt.py#L126)

Der Beobachter verwendet geschlossene Verläufe und begrenzt die anfängliche Wärmeleistung.

Prüfbezug · [REQ-PLN-0027](gesamt.md#REQ-PLN-0027)

<a id="TEST-00970"></a>

### TEST-00970 · test_room_calibration.py

direkt · [`test_locks_reset_and_cross_circuit_conflicts`](../../../tests/test_room_calibration.py#L33)

Globale Solo-Konflikte, veraltete Revisionen, Wechsel der Stufe, Sperre und Rücksetzen schützen die gespeicherten Ablesungen.

Prüfbezug · [REQ-PLN-0027](gesamt.md#REQ-PLN-0027)

<a id="TEST-00971"></a>

### TEST-00971 · test_room_calibration.py

direkt · [`test_future_meter_readings_and_locks_cannot_change_training_or_reference`](../../../tests/test_room_calibration.py#L58)

Ablesungen ab der Auswahl und gesperrte Werte bleiben aus der Nachkalibrierung ausgeschlossen. Nur der Versuch wird skaliert.

Prüfbezug · [REQ-PLN-0027](gesamt.md#REQ-PLN-0027)

<a id="TEST-00972"></a>

### TEST-00972 · test_room_calibration.py

direkt · [`test_separate_meter_store_failure_does_not_change_live_profile`](../../../tests/test_room_calibration.py#L78)

Defekter Speicher und stiller Schreibverlust stoppen nur den Versuch. Das aktive Profil bleibt unverändert.

Prüfbezug · [REQ-PLN-0027](gesamt.md#REQ-PLN-0027)

<a id="TEST-00973"></a>

### TEST-00973 · test_room_calibration.py

direkt · [`test_solo_pipe_evidence_requires_fresh_unique_sensors_and_separate_test`](../../../tests/test_room_calibration.py#L100)

Nur eindeutige und frische Fühler im isolierten Betrieb begründen eine separate spätere Transportprüfung.

Prüfbezug · [REQ-PLN-0027](gesamt.md#REQ-PLN-0027)

<a id="TEST-00974"></a>

### TEST-00974 · test_room_calibration.py

direkt · [`test_facade_scenarios_replace_loss_and_daily_modes_remain_causal`](../../../tests/test_room_calibration.py#L124)

Fassadenleitwert wird aus Bruttofläche und Szenario gebildet. Tagesmuster bleiben kausal und fehlende Referenzen offen.

Prüfbezug · [REQ-PLN-0027](gesamt.md#REQ-PLN-0027)

<a id="TEST-00975"></a>

### TEST-00975 · test_room_calibration.py

direkt · [`test_seasonal_fit_reserves_winter_excitation_without_touching_final_days`](../../../tests/test_room_calibration.py#L146)

Bei Sommer ohne Last bleiben mindestens fünf kalte Trainingstage und der spätere Testblock unverändert getrennt.

Prüfbezug · [REQ-PLN-0027](gesamt.md#REQ-PLN-0027)

<a id="TEST-00976"></a>

### TEST-00976 · test_heating_panel.mjs

direkt · [`Passive calibration separates configured readings and facade from actuator requests`](../../../tests/test_heating_panel.mjs#L3262)

Die Durchflusssperre sendet nur einen versionierten Kalibrierungsauftrag und keine Aktoranforderung.

Prüfbezug · [REQ-PLN-0027](gesamt.md#REQ-PLN-0027)

<a id="TEST-00977"></a>

### TEST-00977 · test_room_mpc_network.py

thematisch · [`test_response_conserves_fractional_stroke_and_cancels_history`](../../../tests/test_room_mpc_network.py#L24)

Die Differenz zweier Minutenbilanzen entspricht dem teilweisen Ventilhub ohne doppelten Eintrag bereits gespeicherter Wärme.

Prüfbezug · [REQ-PLN-0027](gesamt.md#REQ-PLN-0027)

<a id="TEST-00978"></a>

### TEST-00978 · test_room_mpc_network.py

thematisch · [`test_stop_search_changes_only_comparison_and_respects_block`](../../../tests/test_room_mpc_network.py#L38)

Der alternative Stopp lässt die Planung unverändert und entfällt bei Sperre oder fehlender Rechenzeit.

Prüfbezug · [REQ-PLN-0027](gesamt.md#REQ-PLN-0027)

<a id="TEST-00979"></a>

### TEST-00979 · test_room_mpc_network.py

thematisch · [`test_calibrated_densities_keep_shared_valve_paths_and_missing_evidence`](../../../tests/test_room_mpc_network.py#L55)

Geteilte Ventile berücksichtigen Pfadanteile und separat bestimmte Durchflüsse. Unbekannte Leistungen bleiben offen.

Prüfbezug · [REQ-PLN-0027](gesamt.md#REQ-PLN-0027)

<a id="TEST-00980"></a>

### TEST-00980 · test_room_mpc_network.py

thematisch · [`test_survey_never_reaches_pilot_or_different_profile`](../../../tests/test_room_mpc_network.py#L67)

Ein Pilot oder ein anderes Profil erhält keinen experimentellen Parametersatz.

Prüfbezug · [REQ-PLN-0027](gesamt.md#REQ-PLN-0027)

<a id="TEST-00981"></a>

### TEST-00981 · test_room_mpc_network.py

thematisch · [`test_unmeasured_parallel_branch_is_never_counted_as_a_single_pipe`](../../../tests/test_room_mpc_network.py#L78)

Ein unvollständig belegtes Parallelventil bleibt in der Vergleichsrechnung separat und erhält keine eigene physikalische Abschaltempfehlung.

Prüfbezug · [REQ-PLN-0027](gesamt.md#REQ-PLN-0027)

<a id="TEST-00982"></a>

### TEST-00982 · test_room_mpc_network.py

thematisch · [`test_primary_input_is_separate_from_hydraulic_fitting`](../../../tests/test_room_mpc_network.py#L89)

Der Vergleich des primären Vorlaufs bleibt getrennt vom zeitlich begrenzten hydraulischen Fit.

Prüfbezug · [REQ-PLN-0027](gesamt.md#REQ-PLN-0027)

<a id="TEST-00983"></a>

### TEST-00983 · test_room_hydraulics_supply.py

thematisch · [`test_primary_supply_has_equal_trial_weights_and_strictly_later_test`](../../../tests/test_room_hydraulics_supply.py#L16)

Frühere Primärversuche zählen gleich. Geänderte spätere Werte verändern nur die Bewertung des festen Zuschlags.

Prüfbezug · [REQ-PLN-0027](gesamt.md#REQ-PLN-0027)

<a id="TEST-00984"></a>

### TEST-00984 · test_room_hydraulics_supply.py

thematisch · [`test_primary_supply_requires_fresh_and_valid_same_side_points`](../../../tests/test_room_hydraulics_supply.py#L34)

Unplausible, fehlende und zu alte Primärmessungen sowie unbelegte Betriebszustände entfallen.

Prüfbezug · [REQ-PLN-0027](gesamt.md#REQ-PLN-0027)

<a id="TEST-00985"></a>

### TEST-00985 · test_room_hydraulics_supply.py

thematisch · [`test_repeated_knx_state_or_interleaved_trials_are_not_independent_evidence`](../../../tests/test_room_hydraulics_supply.py#L45)

Wiederholte Fühlerzustände und überlappende Versuche liefern keine unabhängige Prüfung.

Prüfbezug · [REQ-PLN-0027](gesamt.md#REQ-PLN-0027)

<a id="TEST-00986"></a>

### TEST-00986 · test_room_physics_observer.py

thematisch · [`test_exact_duty_and_exclusive_spread_with_no_future_or_inferred_credit`](../../../tests/test_room_physics_observer.py#L23)

Nur vor dem Stichtag tatsächlich belegte Heizanteile erhalten die exklusive gemessene Spreizung. Lücken beginnen eine neue Historie.

Prüfbezug · [REQ-PLN-0027](gesamt.md#REQ-PLN-0027)

<a id="TEST-00987"></a>

### TEST-00987 · test_room_physics_observer.py

thematisch · [`test_conditioning_conserves_single_deposit_and_responds_to_air_independently`](../../../tests/test_room_physics_observer.py#L45)

Der einmalige Eintrag bleibt bei Aktualisierung der Raumluft erhalten. Unplausible Speicherparameter entfallen.

Prüfbezug · [REQ-PLN-0027](gesamt.md#REQ-PLN-0027)

<a id="TEST-00988"></a>

### TEST-00988 · test_room_physics_observer.py

thematisch · [`test_replacement_does_not_add_old_heat_again_or_alter_original_reference`](../../../tests/test_room_physics_observer.py#L62)

Die alternative Basis enthält die historische Energie genau einmal und lässt die Wetterreferenz unverändert.

Prüfbezug · [REQ-PLN-0027](gesamt.md#REQ-PLN-0027)

<a id="TEST-00989"></a>

### TEST-00989 · test_room_physics_observer.py

thematisch · [`test_observation_survives_no_pulse_and_never_mutates_plan_or_forecast`](../../../tests/test_room_physics_observer.py#L76)

Beobachtung ohne künftigen Heizimpuls ändert weder Messung noch Plan. Bei Lüftung entfällt die Anwendung.

Prüfbezug · [REQ-PLN-0027](gesamt.md#REQ-PLN-0027)

<a id="TEST-00990"></a>

### TEST-00990 · test_room_physics_observer.py

thematisch · [`test_trial_flows_apply_to_history_without_changing_configuration`](../../../tests/test_room_physics_observer.py#L98)

Versuchsfluss und konfigurierter Durchfluss bleiben getrennt. Unveränderte Kreise behalten ihre Werte.

Prüfbezug · [REQ-PLN-0027](gesamt.md#REQ-PLN-0027)

<a id="TEST-00991"></a>

### TEST-00991 · test_room_habits_context.py

thematisch · [`test_recommendation_is_anchored_to_the_observed_opening_and_never_chases_ppm`](../../../tests/test_room_habits_context.py#L13)

Der beobachtete Beginn verankert die gelernte Dauer auch bei späterer Änderung des CO₂-Werts.

Prüfbezug · [REQ-PLN-0041](gesamt.md#REQ-PLN-0041)

<a id="TEST-00992"></a>

### TEST-00992 · test_room_habits_context.py

thematisch · [`test_humidity_context_selects_local_durations_and_genuine_combinations`](../../../tests/test_room_habits_context.py#L42)

Feuchte und gemeinsame Öffnungen unterscheiden vergleichbare lokale Ereignisse.

Prüfbezug · [REQ-PLN-0041](gesamt.md#REQ-PLN-0041)

<a id="TEST-00993"></a>

### TEST-00993 · test_room_habits_context.py

thematisch · [`test_unobserved_peers_and_stale_gas_do_not_become_negative_evidence`](../../../tests/test_room_habits_context.py#L76)

Unbekannte Kontakte und veraltete Messwerte zählen nicht als beobachtete Gegenbeispiele.

Prüfbezug · [REQ-PLN-0041](gesamt.md#REQ-PLN-0041)

<a id="TEST-00994"></a>

### TEST-00994 · test_room_habits_context.py

thematisch · [`test_context_uses_local_season_and_valid_preopening_readings_only`](../../../tests/test_room_habits_context.py#L93)

Jahreszeit und lokaler Kontext verwenden nur beobachtete Werte vor der Öffnung.

Prüfbezug · [REQ-PLN-0041](gesamt.md#REQ-PLN-0041)

<a id="TEST-00995"></a>

### TEST-00995 · test_room_habits_context.py

thematisch · [`test_median_start_is_separate_from_modal_thermal_scenario`](../../../tests/test_room_habits_context.py#L119)

Median der erwarteten Öffnungszeit und wahrscheinlichstes Zeitfenster der thermischen Kurve bleiben getrennt.

Prüfbezug · [REQ-PLN-0041](gesamt.md#REQ-PLN-0041)

<a id="TEST-00996"></a>

### TEST-00996 · test_room_habits_context.py

thematisch · [`test_tree_training_does_not_cross_missing_quarters_or_learn_future_events`](../../../tests/test_room_habits_context.py#L131)

Die Lernbeispiele überbrücken weder unbeobachtete Viertelstunden noch den zeitlichen Auswertungsstichtag.

Prüfbezug · [REQ-PLN-0041](gesamt.md#REQ-PLN-0041)

<a id="TEST-00997"></a>

### TEST-00997 · test_room_habits_context.py

thematisch · [`test_trees_learn_local_morning_activity_without_changing_the_thermal_scenario`](../../../tests/test_room_habits_context.py#L150)

Lokale Morgenmuster verändern Öffnungswahrscheinlichkeiten bei unverändertem thermischem Szenario.

Prüfbezug · [REQ-PLN-0041](gesamt.md#REQ-PLN-0041)

<a id="TEST-00998"></a>

### TEST-00998 · test_room_air_advice.py

thematisch · [`test_ceiling_inclusive_pinned_and_no_thermostat_effect`](../../../tests/test_room_air_advice.py#L13)

Der konfigurierbare Lüftungshinweis gilt bereits bei Gleichheit und ändert die Temperaturprognose nicht.

Prüfbezug · [REQ-PLN-0041](gesamt.md#REQ-PLN-0041)

<a id="TEST-00999"></a>

### TEST-00999 · test_room_air_advice.py

thematisch · [`test_open_and_close_are_separate_and_group_needs_individual_support`](../../../tests/test_room_air_advice.py#L29)

Unterschiedliche lokale Öffnungs- und Schließtipps bleiben im Wohnungshinweis getrennt. Sensoren enthalten keine Rohmessungen.

Prüfbezug · [REQ-PLN-0041](gesamt.md#REQ-PLN-0041)

<a id="TEST-01000"></a>

### TEST-01000 · test_room_air_advice.py

thematisch · [`test_contact_loss_and_unknown_opening_never_invent_an_end`](../../../tests/test_room_air_advice.py#L60)

Ohne gesicherten Kontakt oder bekannte Öffnung entsteht kein erfundener Schließtermin.

Prüfbezug · [REQ-PLN-0041](gesamt.md#REQ-PLN-0041)

<a id="TEST-01001"></a>

### TEST-01001 · test_room_air_advice.py

thematisch · [`test_humidity_is_optional_and_cannot_replace_the_room_sensor`](../../../tests/test_room_air_advice.py#L69)

Optionale Innen- und Außenfeuchte sind getrennte Messrollen und ersetzen keine Raumtemperatur.

Prüfbezug · [REQ-PLN-0041](gesamt.md#REQ-PLN-0041)

<a id="TEST-01002"></a>

### TEST-01002 · test_room_air_advice.py

thematisch · [`test_snapshot_is_not_a_new_measurement_and_partial_group_stays_separate`](../../../tests/test_room_air_advice.py#L81)

Verbindungsschnappschüsse alter Messungen lösen keinen Schließhinweis aus. Unvollständige Gruppen entfallen.

Prüfbezug · [REQ-PLN-0041](gesamt.md#REQ-PLN-0041)

<a id="TEST-01003"></a>

### TEST-01003 · test_room_air_advice.py

thematisch · [`test_crossing_supersedes_inflight_diagnostics_without_resetting_pulses`](../../../tests/test_room_air_advice.py#L98)

Ein Grenzwechsel macht laufende Diagnosen ungültig und erhält die geplanten Impulse.

Prüfbezug · [REQ-PLN-0041](gesamt.md#REQ-PLN-0041)

<a id="TEST-01004"></a>

### TEST-01004 · test_room_physics_air_response.py

thematisch · [`test_fast_air_conserves_energy_and_recovers_after_closing`](../../../tests/test_room_physics_air_response.py#L11)

Der schnelle Luftzustand wahrt die Energiebilanz und erwärmt sich nach dem Schließen wieder.

Prüfbezug · [REQ-PLN-0027](gesamt.md#REQ-PLN-0027)

<a id="TEST-01005"></a>

### TEST-01005 · test_room_physics_air_response.py

thematisch · [`test_reference_matches_room_physics_and_rejects_bad_inputs`](../../../tests/test_room_physics_air_response.py#L26)

Die Referenz entspricht dem physikalischen Basismodell. Ungültige Eingaben werden verworfen.

Prüfbezug · [REQ-PLN-0027](gesamt.md#REQ-PLN-0027)

<a id="TEST-01006"></a>

### TEST-01006 · test_room_physics_air_response.py

thematisch · [`test_forecast_contact_scenarios_mix_once_and_keep_history_immutable`](../../../tests/test_room_physics_air_response.py#L44)

Die beiden Lüftungspfade werden einmal gewichtet. Die bereits beobachtete Historie bleibt unverändert.

Prüfbezug · [REQ-PLN-0027](gesamt.md#REQ-PLN-0027)

<a id="TEST-01007"></a>

### TEST-01007 · test_room_physics_air_response.py

thematisch · [`test_parallel_opening_and_flush_require_an_open_window`](../../../tests/test_room_physics_air_response.py#L62)

Zusätzlicher Luftaustausch setzt ein offenes Fenster voraus.

Prüfbezug · [REQ-PLN-0027](gesamt.md#REQ-PLN-0027)

<a id="TEST-01008"></a>

### TEST-01008 · test_room_air_learning.py

thematisch · [`test_observed_wind_is_optional_and_identity_bound`](../../../tests/test_room_air_learning.py#L16)

Nur ein eindeutig gebundener Wetterdienst liefert frische, umgerechnete Windmessungen. Fehlende Messungen gelten nicht als Windstille.

Prüfbezug · [REQ-PLN-0041](gesamt.md#REQ-PLN-0041)

<a id="TEST-01009"></a>

### TEST-01009 · test_room_air_learning.py

thematisch · [`test_cooling_requires_a_new_measurement_and_keeps_real_zero`](../../../tests/test_room_air_learning.py#L37)

Ein echter unveränderter Messwert bleibt vom alten, vor Öffnung abgelesenen Wert unterscheidbar.

Prüfbezug · [REQ-PLN-0041](gesamt.md#REQ-PLN-0041)

<a id="TEST-01010"></a>

### TEST-01010 · test_room_air_learning.py

thematisch · [`test_two_mode_recovery_is_conditional_and_rejects_marginal_evidence`](../../../tests/test_room_air_learning.py#L49)

Zwei Zeitkonstanten tragen eine begonnene Erholung kontinuierlich weiter und benötigen einen belegten Vorteil.

Prüfbezug · [REQ-PLN-0041](gesamt.md#REQ-PLN-0041)

<a id="TEST-01011"></a>

### TEST-01011 · test_room_air_learning.py

thematisch · [`test_open_window_replenishment_does_not_duplicate_the_observed_drop`](../../../tests/test_room_air_learning.py#L70)

Gleichzeitige Wiedererwärmung vermindert die zusätzliche Abkühlung bei offenem Fenster ohne doppelte Anrechnung.

Prüfbezug · [REQ-PLN-0041](gesamt.md#REQ-PLN-0041)

<a id="TEST-01012"></a>

### TEST-01012 · test_room_air_learning.py

thematisch · [`test_statistics_cannot_repair_raw_gaps_or_replace_commands`](../../../tests/test_room_air_learning.py#L78)

Stundenmittel bleiben getrennt von Rohdaten und ersetzen keine Schaltzustände.

Prüfbezug · [REQ-PLN-0027](gesamt.md#REQ-PLN-0027)

<a id="TEST-01013"></a>

### TEST-01013 · test_room_air_learning.py

thematisch · [`test_statistical_fit_stays_separate_from_primary_trial`](../../../tests/test_room_air_learning.py#L90)

Das Vergleichsmodell mit Statistikstunden bleibt vom primären Modell getrennt und prüft die Zeitachsen.

Prüfbezug · [REQ-PLN-0027](gesamt.md#REQ-PLN-0027)

<a id="TEST-01014"></a>

### TEST-01014 · test_room_air_learning.py

thematisch · [`test_qualified_curve_uses_current_peers_and_never_tomorrows_wind`](../../../tests/test_room_air_learning.py#L100)

Eine qualifizierte Kurve verwendet bekannte offene Kontakte und nur zeitlich zulässigen Wind.

Prüfbezug · [REQ-PLN-0041](gesamt.md#REQ-PLN-0041)

<a id="TEST-01015"></a>

### TEST-01015 · test_room_air_learning.py

thematisch · [`test_long_scenario_does_not_change_models_or_cross_outdoor_boundary`](../../../tests/test_room_air_learning.py#L130)

Die gewählte Klasse bleibt über den ganzen Öffnungsverlauf konstant. Der Verlust endet an der Außentemperatur.

Prüfbezug · [REQ-PLN-0041](gesamt.md#REQ-PLN-0041)

<a id="TEST-01016"></a>

### TEST-01016 · test_room_air_exchange.py

thematisch · [`test_draft_fit_is_frozen_and_distinguishes_pair_and_joint_exposure`](../../../tests/test_room_air_exchange.py#L34)

Die Auswahl unterscheidet getrennte und gemeinsame Öffnungen und friert die ermittelte Antwort ein.

Prüfbezug · [REQ-PLN-0041](gesamt.md#REQ-PLN-0041)

<a id="TEST-01017"></a>

### TEST-01017 · test_room_air_exchange.py

thematisch · [`test_elapsed_age_is_causal_and_does_not_restart_the_opening`](../../../tests/test_room_air_exchange.py#L56)

Verstrichene Öffnungszeit beeinflusst die verbleibende Wirkung ohne Neustart.

Prüfbezug · [REQ-PLN-0041](gesamt.md#REQ-PLN-0041)

<a id="TEST-01018"></a>

### TEST-01018 · test_room_air_exchange.py

thematisch · [`test_stable_wind_and_extra_panes_must_win_on_later_days`](../../../tests/test_room_air_exchange.py#L74)

Wind und mehrere Flügel werden nur bei belegtem Vorteil berücksichtigt.

Prüfbezug · [REQ-PLN-0041](gesamt.md#REQ-PLN-0041)

<a id="TEST-01019"></a>

### TEST-01019 · test_room_air_exchange.py

thematisch · [`test_sparse_or_unknown_observations_and_failed_confirmation_keep_the_reference`](../../../tests/test_room_air_exchange.py#L86)

Fehlende oder unzureichende Belege erhalten den bisherigen Ansatz.

Prüfbezug · [REQ-PLN-0041](gesamt.md#REQ-PLN-0041)

<a id="TEST-01020"></a>

### TEST-01020 · test_room_air_exchange.py

thematisch · [`test_duration_curve_can_win_without_contacts_or_weather_effects`](../../../tests/test_room_air_exchange.py#L108)

Eine Dauerabhängigkeit kann auch ohne Wind- oder Paarwirkung gewinnen.

Prüfbezug · [REQ-PLN-0041](gesamt.md#REQ-PLN-0041)

<a id="TEST-01022"></a>

### TEST-01022 · test_room_air_balance.py

thematisch · [`test_heat_balance_has_one_solution_and_recovers_the_exchange_parameter`](../../../tests/test_room_air_balance.py#L10)

Die Wärmebilanz schließt bei allen Öffnungsdauern und identifiziert den vorgegebenen Wärmeübergang je Kapazität.

Prüfbezug · [REQ-PLN-0041](gesamt.md#REQ-PLN-0041)

<a id="TEST-01023"></a>

### TEST-01023 · test_room_air_balance.py

thematisch · [`test_opening_is_a_latent_state_informed_by_fresh_co2_and_air`](../../../tests/test_room_air_balance.py#L33)

Der interne Öffnungsgrad berücksichtigt den beobachteten Abfall von Temperatur und CO₂ bei unveränderter Bilanz.

Prüfbezug · [REQ-PLN-0041](gesamt.md#REQ-PLN-0041)

<a id="TEST-01024"></a>

### TEST-01024 · test_room_air_balance.py

thematisch · [`test_wind_changes_integrated_heat_and_temperature_through_the_same_conductance`](../../../tests/test_room_air_balance.py#L49)

Der Wind beeinflusst Energie und Temperatur über denselben Leitwert. Keine Windfreigabe außerhalb der Temperaturstütze und keine Wh ohne Kapazität.

Prüfbezug · [REQ-PLN-0041](gesamt.md#REQ-PLN-0041)

<a id="TEST-01025"></a>

### TEST-01025 · test_primary_forecast.py

thematisch · [`test_backup_can_seed_a_passive_forecast_but_never_settle_it`](../../../tests/test_primary_forecast.py#L137)

Ein frischer Ersatzwert darf die passive Prognose stützen, aber weder Messverlauf noch Abgleich ersetzen. Die Frist gilt unabhängig und der Hauptfühler hat Vorrang.

Prüfbezug · [REQ-DAT-0003](gesamt.md#REQ-DAT-0003)

<a id="TEST-01026"></a>

### TEST-01026 · test_room_indoor.py

thematisch · [`test_indoor_exact_gaps_recovery_and_immutable_single_zone`](../../../tests/test_room_indoor.py#L35)

Ersatz füllt nur echte Lücken. Einzelkanäle und Eingaben bleiben unverändert.

Prüfbezug · [REQ-DAT-0003](gesamt.md#REQ-DAT-0003)

<a id="TEST-01027"></a>

### TEST-01027 · test_room_indoor.py

thematisch · [`test_indoor_offset_robust_causal_and_historical_only`](../../../tests/test_room_indoor.py#L61)

Der robuste Abgleich verwendet ausschließlich vor dem Ausfall vorliegende Messpaare.

Prüfbezug · [REQ-DAT-0003](gesamt.md#REQ-DAT-0003)

<a id="TEST-01028"></a>

### TEST-01028 · test_room_indoor.py

thematisch · [`test_indoor_calibrated_disagreement_keeps_returning_primary`](../../../tests/test_room_indoor.py#L78)

Nach Rückkehr hat der Hauptfühler auch bei auffälliger Differenz Vorrang.

Prüfbezug · [REQ-DAT-0003](gesamt.md#REQ-DAT-0003)

<a id="TEST-01029"></a>

### TEST-01029 · test_room_indoor.py

thematisch · [`test_indoor_no_offset_without_quiet_independent_pairs`](../../../tests/test_room_indoor.py#L88)

Unruhige, unvollständige oder voneinander abhängige Paare bestätigen keinen Offset.

Prüfbezug · [REQ-DAT-0003](gesamt.md#REQ-DAT-0003)

<a id="TEST-01030"></a>

### TEST-01030 · test_room_indoor.py

thematisch · [`test_indoor_missing_rejects_stale_synthetic_and_future`](../../../tests/test_room_indoor.py#L116)

Veraltete, synthetische oder zukünftige Werte sind kein Beleg für die aktuelle Temperatur.

Prüfbezug · [REQ-DAT-0003](gesamt.md#REQ-DAT-0003)

<a id="TEST-01031"></a>

### TEST-01031 · test_room_indoor.py

thematisch · [`test_indoor_history_is_bounded_and_never_uses_future_overlap`](../../../tests/test_room_indoor.py#L129)

Die Abgleichhistorie endet am Ausgabetermin und reicht maximal dreizehn Stunden zurück.

Prüfbezug · [REQ-DAT-0003](gesamt.md#REQ-DAT-0003)

<a id="TEST-01032"></a>

### TEST-01032 · test_room_indoor.py

thematisch · [`test_indoor_startup_and_live_held_do_not_fake_measurements`](../../../tests/test_room_indoor.py#L142)

Startwerte und fortgeschriebene Beobachtungen erzeugen keine zusätzlichen Messpaare.

Prüfbezug · [REQ-DAT-0003](gesamt.md#REQ-DAT-0003)

<a id="TEST-01033"></a>

### TEST-01033 · test_room_indoor.py

thematisch · [`test_indoor_zero_needs_simultaneous_contradiction`](../../../tests/test_room_indoor.py#L157)

Ein Nullwert wird nur im tatsächlich überlappenden Zeitraum mit widersprechender plausibler zweiter Temperatur unterdrückt.

Prüfbezug · [REQ-DAT-0003](gesamt.md#REQ-DAT-0003)

<a id="TEST-01034"></a>

### TEST-01034 · test_room_indoor.py

thematisch · [`test_shadow_does_not_interpolate_over_backup`](../../../tests/test_room_indoor.py#L169)

SHADOW interpoliert nicht über bereits vollständig oder teilweise vom Ersatzfühler abgedeckte Ausfälle.

Prüfbezug · [REQ-DAT-0003](gesamt.md#REQ-DAT-0003)

<a id="TEST-01035"></a>

### TEST-01035 · test_room_indoor.py

thematisch · [`test_dynamic_estimate_only_at_passive_origin`](../../../tests/test_room_indoor.py#L185)

Nur der aktuelle passive Ersatzwert darf den dynamischen Anteil erhalten. Der Messverlauf bleibt unverändert.

Prüfbezug · [REQ-DAT-0003](gesamt.md#REQ-DAT-0003)

<a id="TEST-01036"></a>

### TEST-01036 · test_room_sensor_physics.py

thematisch · [`test_virtual_sensor_improves_on_holdout_and_corrects_only_missing_primary`](../../../tests/test_room_sensor_physics.py#L36)

Die getrennte Prüfung bestätigt im synthetischen Fall den dynamischen Ersatz und schützt vorhandene Hauptmessungen.

Prüfbezug · [REQ-DAT-0003](gesamt.md#REQ-DAT-0003)

<a id="TEST-01037"></a>

### TEST-01037 · test_room_sensor_physics.py

thematisch · [`test_holdout_cannot_tune_params_and_bad_gain_keeps_static`](../../../tests/test_room_sensor_physics.py#L55)

Die Prüfwerte ändern keine Modellparameter und bei fehlendem Gewinn bleibt der statische Wert erhalten.

Prüfbezug · [REQ-DAT-0003](gesamt.md#REQ-DAT-0003)

<a id="TEST-01038"></a>

### TEST-01038 · test_room_sensor_physics.py

thematisch · [`test_virtual_sensor_ignores_future_old_and_replayed_values`](../../../tests/test_room_sensor_physics.py#L66)

Spätere, veraltete oder wiederholte Werte dürfen die Parametersuche nicht verfälschen.

Prüfbezug · [REQ-DAT-0003](gesamt.md#REQ-DAT-0003)

<a id="TEST-01039"></a>

### TEST-01039 · test_room_sensor_physics.py

thematisch · [`test_virtual_sensor_requires_consistent_quiet_offset`](../../../tests/test_room_sensor_physics.py#L80)

Ein fehlender oder abweichender Ruheversatz verhindert eine Korrektur.

Prüfbezug · [REQ-DAT-0003](gesamt.md#REQ-DAT-0003)

<a id="TEST-01040"></a>

### TEST-01040 · test_room_sensor_physics.py

thematisch · [`test_virtual_sensor_does_not_extrapolate_or_learn_without_excitation`](../../../tests/test_room_sensor_physics.py#L89)

Die Suche verlangt ausreichend Anregung und begrenzt ihren Bereich.

Prüfbezug · [REQ-DAT-0003](gesamt.md#REQ-DAT-0003)

<a id="TEST-01041"></a>

### TEST-01041 · test_room_sensor_physics.py

thematisch · [`test_actual_static_offset_can_veto_but_not_rescue_independent_validation`](../../../tests/test_room_sensor_physics.py#L101)

Der aktuelle Ruheversatz darf eine bestätigte Schätzung sperren und eine abgelehnte nicht freigeben.

Prüfbezug · [REQ-DAT-0003](gesamt.md#REQ-DAT-0003)

<a id="TEST-01042"></a>

### TEST-01042 · test_room_sensor_physics.py

thematisch · [`test_pairs_straddling_split_are_excluded_and_room_bounds_still_apply`](../../../tests/test_room_sensor_physics.py#L111)

Paare über der Zeitgrenze werden ausgeschlossen und die Temperaturschranken gelten weiterhin.

Prüfbezug · [REQ-DAT-0003](gesamt.md#REQ-DAT-0003)

<a id="TEST-01043"></a>

### TEST-01043 · test_installation_history.py

thematisch · [`test_mounting_replaces_pairing_as_window_boundary`](../../../tests/test_installation_history.py#L397)

Vor Montage zählt nur der bestätigte Ersatzkontakt. Die Zonenöffnung zählt einfach und spätere Ausfälle bleiben unbekannt.

Prüfbezug · [REQ-PLN-0026](gesamt.md#REQ-PLN-0026)

Verwandt · [TEST-00746](nachweismatrix.md#TEST-00746)

<a id="TEST-01044"></a>

### TEST-01044 · test_installation_history.py

thematisch · [`test_retired_outdoor_is_bounded_and_never_a_live_binding`](../../../tests/test_installation_history.py#L451)

Eine archivierte Außentemperatur ergänzt nur das freigegebene Intervall unter Beachtung von Filter, Registry und Vorrang der Hauptquelle.

Prüfbezug · [REQ-PLN-0026](gesamt.md#REQ-PLN-0026)

Verwandt · [TEST-00746](nachweismatrix.md#TEST-00746)

<a id="TEST-01045"></a>

### TEST-01045 · test_installation_history.py

thematisch · [`test_historical_age_is_bounded_and_never_crosses_invalid_events`](../../../tests/test_installation_history.py#L503)

Eine zusätzliche historische Frist markiert fortgeschriebene Temperaturen und endet bei ungültigen Werten. Unzulässige Zuordnungen scheitern.

Prüfbezug · [REQ-PLN-0026](gesamt.md#REQ-PLN-0026)

Verwandt · [TEST-00746](nachweismatrix.md#TEST-00746)

<a id="TEST-01046"></a>

### TEST-01046 · test_installation.py

thematisch · [`test_statistics_diagnostic_survives_checkpoint_without_authority`](../../../tests/test_installation.py#L501)

Eine erfolgreiche parallele Stundenmittelprüfung erlaubt bei fehlender Hauptprüfung keine Modellübernahme.

Prüfbezug · [REQ-PLN-0026](gesamt.md#REQ-PLN-0026)

Verwandt · [TEST-00738](nachweismatrix.md#TEST-00738)

<a id="TEST-00436"></a>

### TEST-00436 · test_requirements_docs.py

infrastruktur · [`test_duplicate_key_cannot_overwrite_a_definition`](../../../tests/test_requirements_docs.py#L13)

Doppelte Schlüssel werden vor dem Überschreiben abgewiesen.

Prüfbezug · —

<a id="TEST-00437"></a>

### TEST-00437 · test_requirements_docs.py

infrastruktur · [`test_identity_history_rejects_recycling_and_implicit_renames`](../../../tests/test_requirements_docs.py#L18)

Verwaiste, wiederbelebte, entfernte, still umbenannte oder nicht reservierte IDs scheitern.

Prüfbezug · —

Verwandt · [TEST-00438](nachweismatrix.md#TEST-00438)

<a id="TEST-00438"></a>

### TEST-00438 · test_requirements_docs.py

infrastruktur · [`test_explicit_rename_keeps_identity`](../../../tests/test_requirements_docs.py#L38)

Eine ausdrücklich vermerkte Umbenennung behält ihre ursprüngliche Identität.

Prüfbezug · —

Verwandt · [TEST-00437](nachweismatrix.md#TEST-00437)

<a id="TEST-00439"></a>

### TEST-00439 · test_requirements_docs.py

infrastruktur · [`test_invalid_rule_and_missing_lineage`](../../../tests/test_requirements_docs.py#L43)

Ungültiges Präfix, fehlende Abnahme, unbekannter Elternbezug und fehlende Nachfolge sind unzulässig.

Prüfbezug · —

<a id="TEST-00440"></a>

### TEST-00440 · test_requirements_docs.py

infrastruktur · [`test_scenario_loses_original_reference`](../../../tests/test_requirements_docs.py#L60)

Wird SYS-01 aus AT-01 entfernt, scheitert die Herkunftsprüfung.

Prüfbezug · —

<a id="TEST-00441"></a>

### TEST-00441 · test_requirements_docs.py

infrastruktur · [`test_new_test_and_incomplete_evidence_are_rejected`](../../../tests/test_requirements_docs.py#L69)

Fehlende, leere, doppelte und nicht auflösbare Testbeziehungen werden abgewiesen.

Prüfbezug · —

<a id="TEST-00442"></a>

### TEST-00442 · test_requirements_docs.py

infrastruktur · [`test_function_body_does_not_create_an_implementation_symbol`](../../../tests/test_requirements_docs.py#L91)

Nur definierte Klassen und Methoden zählen als Symbol, ein Aufruf genügt nicht.

Prüfbezug · —

<a id="TEST-00443"></a>

### TEST-00443 · test_requirements_docs.py

infrastruktur · [`test_unknown_node_declaration_needs_explicit_support`](../../../tests/test_requirements_docs.py#L96)

Eine unbekannte Form der Node-Testdeklaration darf nicht unbemerkt entfallen.

Prüfbezug · —

<a id="TEST-00444"></a>

### TEST-00444 · test_requirements_docs.py

infrastruktur · [`test_link_must_resolve_inside_repository`](../../../tests/test_requirements_docs.py#L101)

Fehlende Sprungziele, lokale Fremdpfade und defekte Verweise lösen Fehler aus.

Prüfbezug · —

<a id="TEST-00445"></a>

### TEST-00445 · test_requirements_docs.py

infrastruktur · [`test_stale_output_is_reported_without_repair`](../../../tests/test_requirements_docs.py#L107)

Die Prüfung meldet veralteten Inhalt und lässt die Datei unangetastet.

Prüfbezug · —

<a id="TEST-00446"></a>

### TEST-00446 · test_requirements_docs.py

infrastruktur · [`test_export_rejects_local_or_sensitive_content`](../../../tests/test_requirements_docs.py#L115)

Lokale Quellen, Entitätskennungen, private Adressen und Zugangswerte blockieren den Export.

Prüfbezug · —

<a id="TEST-00447"></a>

### TEST-00447 · test_requirements_docs.py

infrastruktur · [`test_unknown_implementation_reference_is_rejected`](../../../tests/test_requirements_docs.py#L120)

Kommentierte JS-Klassen sind keine gültigen Implementierungsverweise.

Prüfbezug · —

<a id="TEST-00483"></a>

### TEST-00483 · test_requirements_docs.py

infrastruktur · [`test_p0_assessment_requires_direct_evidence_and_retains_site_checks`](../../../tests/test_requirements_docs.py#L127)

Die P0-Liste verliert weder ursprüngliche IDs noch erforderliche Standortnachweise. Fremde und nur thematische Tests reichen nicht aus.

Prüfbezug · —

<a id="TEST-00646"></a>

### TEST-00646 · test_test_selection.py

infrastruktur · [`test_git_changes_include_staged_unstaged_renames_deletes_and_new_files`](../../../tests/test_test_selection.py#L17)

Git erfasst Index, Änderungen, Umbenennung, Löschung und neue Dateien. Eine ungültige Basis scheitert.

Prüfbezug · —

<a id="TEST-00647"></a>

### TEST-00647 · test_test_selection.py

infrastruktur · [`test_decorators_methods_and_javascript_components_have_stable_symbols`](../../../tests/test_test_selection.py#L38)

Dekoratoren und Methoden bleiben in Python und JavaScript eindeutig zugeordnet.

Prüfbezug · —

<a id="TEST-00648"></a>

### TEST-00648 · test_test_selection.py

infrastruktur · [`test_transitive_helpers_stop_at_cycles_and_keep_downstream_tests`](../../../tests/test_test_selection.py#L45)

Die Rückwärtssuche endet bei Importzyklen und erreicht abhängige Testvorbereitungen.

Prüfbezug · —

<a id="TEST-00649"></a>

### TEST-00649 · test_test_selection.py

infrastruktur · [`test_witness_ids_are_active_and_all_tests_have_an_environment`](../../../tests/test_test_selection.py#L50)

Alle Fachreferenzen, Teststufen und Laufzeiten stimmen mit dem Register überein.

Prüfbezug · —

<a id="TEST-00650"></a>

### TEST-00650 · test_test_selection.py

infrastruktur · [`test_uncertain_or_critical_changes_expand_and_empty_diff_fails`](../../../tests/test_test_selection.py#L65)

Unsichere und kritische Änderungen erweitern den Prüfumfang, leere Diffs scheitern.

Prüfbezug · —

<a id="TEST-00651"></a>

### TEST-00651 · test_test_selection.py

infrastruktur · [`test_changed_parameterized_case_keeps_its_class_and_has_no_parameter_filter`](../../../tests/test_test_selection.py#L77)

Geänderte Testdefinitionen werden ohne einschränkenden Parameterfilter ausgeführt.

Prüfbezug · —

<a id="TEST-00652"></a>

### TEST-00652 · test_test_selection.py

infrastruktur · [`test_junit_groups_parameters_counts_first_error_and_retries`](../../../tests/test_test_selection.py#L87)

JUnit erhält Parameterkosten, erste Fehler, Wiederholungen und die richtige Test-ID im Unterverzeichnis.

Prüfbezug · —

<a id="TEST-00653"></a>

### TEST-00653 · test_test_selection.py

infrastruktur · [`test_no_green_if_one_parameter_deselected_or_a_witness_is_missing`](../../../tests/test_test_selection.py#L102)

Deselektion entwertet den Lauf. Wiederholung überschreibt keinen Nachweis.

Prüfbezug · —

<a id="TEST-00654"></a>

### TEST-00654 · test_test_selection.py

infrastruktur · [`test_partial_or_invalid_runs_are_never_valid_timing_samples`](../../../tests/test_test_selection.py#L117)

Ungültige Quellstände werden getrennt ausgewiesen und liefern keine Laufzeitstichprobe.

Prüfbezug · —

<a id="TEST-00655"></a>

### TEST-00655 · test_test_selection.py

infrastruktur · [`test_line_and_branch_baselines_cannot_compensate_for_each_other`](../../../tests/test_test_selection.py#L128)

Die Referenzwerte für Zeilen und Zweige gelten unabhängig voneinander.

Prüfbezug · —

<a id="TEST-00656"></a>

### TEST-00656 · test_test_selection.py

infrastruktur · [`test_mutation_survival_or_unrelated_failure_cannot_pass`](../../../tests/test_test_selection.py#L139)

Überlebende Mutanten, Abbrüche und fremde Fehler erfüllen den erwarteten Nachweis nicht.

Prüfbezug · —

<a id="TEST-00657"></a>

### TEST-00657 · test_test_selection.py

infrastruktur · [`test_registered_symbol_does_not_hide_unmapped_module_change`](../../../tests/test_test_selection.py#L153)

Auch neben einem registrierten Symbol erzwingt eine Änderung auf Modulebene die Vollprüfung.

Prüfbezug · —

<a id="TEST-00658"></a>

### TEST-00658 · test_test_selection.py

infrastruktur · [`test_every_mutation_oracle_is_in_its_feature_plan`](../../../tests/test_test_selection.py#L164)

Die Auswahl enthält zu jeder Mutationsstelle den zugehörigen Kontrolltest.

Prüfbezug · —

<a id="TEST-00661"></a>

### TEST-00661 · test_test_selection.py

infrastruktur · [`test_shadow_followup_avoids_unrelated_model_release_and_keeps_real_diagnostics`](../../../tests/test_test_selection.py#L174)

Eine SHADOW-Änderung prüft die zugehörige Diagnose direkt nach der Regression. Die Modellfreigabe bleibt in der erweiterten Prüfung enthalten.

Prüfbezug · —

<a id="verfahren"></a>

## Weitere Prüfverfahren

<a id="CHECK-0001"></a>

### CHECK-0001 · Privatgrenze

CI · Private Ablageorte aus der Versionsverwaltung ausschließen

Im Index liegt kein privater Ablageort aus der Sperrliste.

Prüfbezug · [NFR-04](gesamt.md#NFR-04)

<a id="CHECK-0002"></a>

### CHECK-0002 · Paketidentität

CI · Installations- und Release-Metadaten prüfen

Core-Version und Paketmetadaten stimmen überein. Bei Tags stimmt die Version mit dem Manifest überein.

Prüfbezug · [NFR-06](gesamt.md#NFR-06) · [UI-01](gesamt.md#UI-01)

<a id="CHECK-0003"></a>

### CHECK-0003 · Erster Pumpenimpuls

CI · python scripts/ha_demo.py

Die Simulationsuhr erreicht die Prüfpunkte, die virtuelle Anlage öffnet und liefert Wärme.

Prüfbezug · [ACT-01](gesamt.md#ACT-01) · [SYS-02](gesamt.md#SYS-02)

<a id="CHECK-0004"></a>

### CHECK-0004 · Minutenaggregation

CI · python -m examples.observe

In den beiden Minuten sind 30 und 10 s Pumpenlauf und in der ersten Minute 23 °C Mittelwert belegt.

Prüfbezug · [HIS-06](gesamt.md#HIS-06) · [DAT-01](gesamt.md#DAT-01)

<a id="CHECK-0005"></a>

### CHECK-0005 · Verriegelung

CI · python -m examples.actuation

Nach Nutzwärme sperrt der Interlock die virtuelle Pumpe über einen Neustart hinweg.

Prüfbezug · [SAFE-04](gesamt.md#SAFE-04) · [RUN-01](gesamt.md#RUN-01)

<a id="CHECK-0006"></a>

### CHECK-0006 · Versuchsende

CI · python -m examples.thermal

Sechs Vorhersagen erzeugen keinen Impuls. Der Versuch mit Durchfluss endet ausgeschaltet und startet nicht wieder.

Prüfbezug · [SET-05](gesamt.md#SET-05) · [EST-04](gesamt.md#EST-04)

<a id="CHECK-0007"></a>

### CHECK-0007 · Lernprüfung

CI · python -m examples.learning

Der Referenzlauf verlangt den Abschlussstatus passed.

Prüfbezug · [LRN-06](gesamt.md#LRN-06)

<a id="CHECK-0008"></a>

### CHECK-0008 · Planübernahme

CI · python -m examples.planning

Der erste Plan liefert eine positive Impulsdauer. Planidentität und nutzbare Durchflusszeit werden am virtuellen Aktor geprüft.

Prüfbezug · [OPT-05](gesamt.md#OPT-05)

<a id="CHECK-0009"></a>

### CHECK-0009 · Pilotbericht

CI · python -m scripts.pilot_report

Der synthetische Bericht lässt sich erzeugen. Das ist keine standortbezogene Freigabe.

Prüfbezug · [SET-07](gesamt.md#SET-07)

<a id="CHECK-0010"></a>

### CHECK-0010 · Paketbau

CI · python -m scripts.release_bundle

Das lokale Installationsarchiv und der Abhängigkeitsbericht lassen sich erzeugen.

Prüfbezug · [NFR-06](gesamt.md#NFR-06)

<a id="CHECK-0011"></a>

### CHECK-0011 · Rechendienst bauen

CI · docker build --tag thermotwin-compute:ci .

Das OCI-Image lässt sich aus dem Projekt bauen.

Prüfbezug · [ARC-01](gesamt.md#ARC-01)

<a id="CHECK-0012"></a>

### CHECK-0012 · App bauen

CI · docker build --tag thermotwin-app:ci

Der bereitgestellte App-Baukontext lässt sich bauen.

Prüfbezug · [ARC-01](gesamt.md#ARC-01)

<a id="CHECK-0013"></a>

### CHECK-0013 · Dienststart

CI · Rechendienst ohne externes Netzwerk starten

Die authentifizierte lokale Health-Abfrage ergibt im isolierten Container HTTP 200.

Prüfbezug · [ARC-06](gesamt.md#ARC-06) · [API-04](gesamt.md#API-04)

<a id="CHECK-0014"></a>

### CHECK-0014 · Aktualisierung

manuell · In einer isolierten HA-Demo eine vorherige Version installieren, Karte öffnen, kompatibles Update lokal einspielen, neu starten und Seite erneut öffnen. Ressourcen im Browser vergleichen.

Einmalige Registrierung, aktuelle Ressourcenpfade, vorhandene Konfiguration weiterhin lesbar.

Prüfbezug · [REQ-OPS-0001](gesamt.md#REQ-OPS-0001) · [UI-01](gesamt.md#UI-01)

<a id="CHECK-0015"></a>

### CHECK-0015 · Wiederherstellung

manuell · Synthetische Projektkopie nach M7 in einer zweiten Testkonfiguration einspielen. Revision, Programme und Zählerstände vergleichen. Eine beschädigte Kopie separat prüfen.

Übereinstimmender Datenstand, beschädigte Kopie abgelehnt, kein blind fortgesetzter Impuls.

Prüfbezug · [NFR-05](gesamt.md#NFR-05) · [RUN-01](gesamt.md#RUN-01)

<a id="CHECK-0016"></a>

### CHECK-0016 · Freigabedossier

extern · Anlagenverantwortliche prüfen dokumentierte Grenzwerte, unabhängigen Schutz, Schreiberwechsel und Ausfallnachweis für das konkrete Profil. Nur Belege sichten.

Ohne vollständige, zugeordnete und bestätigte externe Nachweise bleibt die Freigabe offen.

Prüfbezug · [SAFE-01](gesamt.md#SAFE-01) · [SAFE-07](gesamt.md#SAFE-07) · [SAFE-08](gesamt.md#SAFE-08) · [SET-07](gesamt.md#SET-07) · [ARC-03](gesamt.md#ARC-03) · [ARC-04](gesamt.md#ARC-04)

<a id="CHECK-0017"></a>

### CHECK-0017 · Messgrenze und Durchfluss

extern · Fachbetrieb gleicht Fließbild, Datenblätter, Messstellen und zulässige Pumpenbetriebsarten mit der Parametrierung ab.

Primär- und Mischkreis sind unterscheidbar. Ungeprüfte Nullförderung ist nicht freigegeben.

Prüfbezug · [HYD-01](gesamt.md#HYD-01) · [PMP-02](gesamt.md#PMP-02) · [ENE-04](gesamt.md#ENE-04) · [WAT-06](gesamt.md#WAT-06)

<a id="CHECK-0018"></a>

### CHECK-0018 · Referenzlast

manuell · Isolierten Referenzlauf gemäß M7 mit festgehaltenen Ressourcen und synthetischer Topologie ausführen. Zeitverteilung und Speicherbedarf gegen NFR-01 vergleichen.

Nur ein Bericht mit identischen Messbedingungen und eingehaltenen Vorgaben belegt das Lastziel.

Prüfbezug · [NFR-01](gesamt.md#NFR-01) · [NFR-02](gesamt.md#NFR-02) · [SYS-04](gesamt.md#SYS-04)

<a id="CHECK-0019"></a>

### CHECK-0019 · Stilllegung

manuell · In einer Wegwerf-Demo Projekt sichern, Integration entfernen und verbleibende Datenspeicher mit der dokumentierten Aufbewahrung vergleichen. Keine echten Daten löschen.

Keine laufende Instanz. Verbliebene Sicherungen und getrennte Löschschritte sind dokumentiert.

Prüfbezug · [NFR-04](gesamt.md#NFR-04) · [NFR-05](gesamt.md#NFR-05)

<a id="CHECK-0020"></a>

### CHECK-0020 · Python-Suite

CI · python -B -m scripts.test_selection suite --runtime python

Alle gesammelten Fälle werden ausgeführt. Auslassungen und Fehler sind getrennt zu bewerten.

Prüfbezug · [NFR-08](gesamt.md#NFR-08)

<a id="CHECK-0021"></a>

### CHECK-0021 · Browser-Suiten

CI · python -B -m scripts.test_selection suite --runtime ha-chromium

Der echte HA-Bedienweg besteht auf der zum Release festgeschriebenen stabilen Core-Version.

Prüfbezug · [NFR-07](gesamt.md#NFR-07) · [UI-05](gesamt.md#UI-05)

<a id="CHECK-0022"></a>

### CHECK-0022 · App vorbereiten

CI · python3 scripts/stage_compute_app.py

Ein eigenständiger App-Baukontext wird erzeugt.

Prüfbezug · [ARC-01](gesamt.md#ARC-01)

<a id="CHECK-0023"></a>

### CHECK-0023 · Isolierte Panelprüfung

CI · python -B -m scripts.test_selection suite --runtime chromium

Die HA-unabhängigen Chromium-Fälle bestehen einmal im Prüflauf.

Prüfbezug · [NFR-07](gesamt.md#NFR-07) · [UI-05](gesamt.md#UI-05)

<a id="CHECK-0024"></a>

### CHECK-0024 · Örtliche Abnahme des betreuten Einzelimpulses

extern · Die verantwortliche Fachperson prüft und dokumentiert vor der Freigabe am Standort die exklusive Zuständigkeit, sichere Einzelhydraulik, Identitäten, Abschaltwege, Grenzwerte, Rückmeldungen, Laufzeiten, Ausfallsicherung, örtliche Bedienung und Betreuung.

Ohne vollständigen, aktuellen Standortnachweis bleibt PILOT gesperrt. Die örtliche Abnahme gilt nur für die benannte Anlage und die ausdrücklich geprüften Zonen. Sie bestätigt keinen unbeaufsichtigten Dauerbetrieb.

Prüfbezug · [REQ-PLN-0035](gesamt.md#REQ-PLN-0035) · [REQ-PLN-0036](gesamt.md#REQ-PLN-0036) · [REQ-PLN-0037](gesamt.md#REQ-PLN-0037) · [REQ-PLN-0038](gesamt.md#REQ-PLN-0038) · [REQ-PLN-0039](gesamt.md#REQ-PLN-0039)

<a id="symbole"></a>

## Implementierung und Rückverweise

- custom_components/thermotwin/__init__.py · [`async_remove_entry`](../../../custom_components/thermotwin/__init__.py#L179) · [NFR-04](gesamt.md#NFR-04) · [NFR-05](gesamt.md#NFR-05)
- custom_components/thermotwin/__init__.py · [`async_setup_entry`](../../../custom_components/thermotwin/__init__.py#L31) · [REQ-SAFE-0001](gesamt.md#REQ-SAFE-0001) · [REQ-PLN-0015](gesamt.md#REQ-PLN-0015) · [ARC-04](gesamt.md#ARC-04) · [ADR-0001](gesamt.md#ADR-0001) · [ADR-0008](gesamt.md#ADR-0008) · [ADR-0010](gesamt.md#ADR-0010)
- custom_components/thermotwin/actuation.py · [`Sequencer._change_state`](../../../custom_components/thermotwin/actuation.py#L331) · [REQ-SAFE-0102](gesamt.md#REQ-SAFE-0102)
- custom_components/thermotwin/actuation.py · [`Sequencer._choose`](../../../custom_components/thermotwin/actuation.py#L1036) · [RUN-01](gesamt.md#RUN-01) · [ARC-03](gesamt.md#ARC-03)
- custom_components/thermotwin/actuation.py · [`Sequencer._continue_at_boundary`](../../../custom_components/thermotwin/actuation.py#L1103) · [PWM-05](gesamt.md#PWM-05)
- custom_components/thermotwin/actuation.py · [`Sequencer._enough_flow`](../../../custom_components/thermotwin/actuation.py#L547) · [HYD-01](gesamt.md#HYD-01)
- custom_components/thermotwin/actuation.py · [`Sequencer._measured_flow`](../../../custom_components/thermotwin/actuation.py#L472) · [HYD-01](gesamt.md#HYD-01) · [PMP-02](gesamt.md#PMP-02)
- custom_components/thermotwin/actuation.py · [`Sequencer._period_measurements`](../../../custom_components/thermotwin/actuation.py#L1525) · [HYD-04](gesamt.md#HYD-04)
- custom_components/thermotwin/actuation.py · [`Sequencer._plan_deadline`](../../../custom_components/thermotwin/actuation.py#L1015) · [RUN-02](gesamt.md#RUN-02)
- custom_components/thermotwin/actuation.py · [`Sequencer._prepare`](../../../custom_components/thermotwin/actuation.py#L1187) · [PWM-02](gesamt.md#PWM-02) · [PWM-04](gesamt.md#PWM-04) · [HYD-01](gesamt.md#HYD-01) · [HYD-05](gesamt.md#HYD-05) · [PMP-02](gesamt.md#PMP-02) · [PMP-03](gesamt.md#PMP-03) · [PMP-05](gesamt.md#PMP-05)
- custom_components/thermotwin/actuation.py · [`Sequencer._record_reconcile`](../../../custom_components/thermotwin/actuation.py#L618) · [REQ-SAFE-0102](gesamt.md#REQ-SAFE-0102)
- custom_components/thermotwin/actuation.py · [`Sequencer._report_period`](../../../custom_components/thermotwin/actuation.py#L1074) · [REQ-ACT-0102](gesamt.md#REQ-ACT-0102)
- custom_components/thermotwin/actuation.py · [`Sequencer._requested`](../../../custom_components/thermotwin/actuation.py#L1032) · [PWM-06](gesamt.md#PWM-06)
- custom_components/thermotwin/actuation.py · [`Sequencer._roll_period`](../../../custom_components/thermotwin/actuation.py#L1084) · [TIM-03](gesamt.md#TIM-03) · [ACT-03](gesamt.md#ACT-03) · [PWM-01](gesamt.md#PWM-01) · [PMP-01](gesamt.md#PMP-01) · [PMP-06](gesamt.md#PMP-06) · [REQ-ACT-0100](gesamt.md#REQ-ACT-0100) · [REQ-ACT-0101](gesamt.md#REQ-ACT-0101)
- custom_components/thermotwin/actuation.py · [`Sequencer._start`](../../../custom_components/thermotwin/actuation.py#L1216) · [REQ-SAFE-0102](gesamt.md#REQ-SAFE-0102)
- custom_components/thermotwin/actuation.py · [`Sequencer._stop`](../../../custom_components/thermotwin/actuation.py#L562) · [PWM-03](gesamt.md#PWM-03) · [REQ-SAFE-0100](gesamt.md#REQ-SAFE-0100) · [SAFE-07](gesamt.md#SAFE-07)
- custom_components/thermotwin/actuation.py · [`Sequencer._tick_running`](../../../custom_components/thermotwin/actuation.py#L1115) · [HYD-02](gesamt.md#HYD-02) · [HYD-04](gesamt.md#HYD-04) · [HYD-06](gesamt.md#HYD-06) · [PMP-02](gesamt.md#PMP-02)
- custom_components/thermotwin/actuation.py · [`Sequencer._verified_passive_flow`](../../../custom_components/thermotwin/actuation.py#L466) · [HYD-01](gesamt.md#HYD-01) · [PMP-02](gesamt.md#PMP-02)
- custom_components/thermotwin/actuation.py · [`Sequencer._warn_frost`](../../../custom_components/thermotwin/actuation.py#L1314) · [SAFE-06](gesamt.md#SAFE-06)
- custom_components/thermotwin/actuation.py · [`Sequencer.clock_jump`](../../../custom_components/thermotwin/actuation.py#L800) · [TIM-03](gesamt.md#TIM-03)
- custom_components/thermotwin/actuation.py · [`Sequencer.confirmed_off`](../../../custom_components/thermotwin/actuation.py#L273) · [SAFE-07](gesamt.md#SAFE-07)
- custom_components/thermotwin/actuation.py · [`Sequencer.flows`](../../../custom_components/thermotwin/actuation.py#L1372) · [PWM-03](gesamt.md#PWM-03)
- custom_components/thermotwin/actuation.py · [`Sequencer.operating_state`](../../../custom_components/thermotwin/actuation.py#L277) · [REQ-SAFE-0103](gesamt.md#REQ-SAFE-0103)
- custom_components/thermotwin/actuation.py · [`Sequencer.qualify`](../../../custom_components/thermotwin/actuation.py#L1402) · [ACT-04](gesamt.md#ACT-04) · [SET-04](gesamt.md#SET-04) · [ARC-04](gesamt.md#ARC-04) · [ADR-0008](gesamt.md#ADR-0008)
- custom_components/thermotwin/actuation.py · [`Sequencer.reconcile`](../../../custom_components/thermotwin/actuation.py#L625) · [RUN-01](gesamt.md#RUN-01)
- custom_components/thermotwin/actuation.py · [`Sequencer.report_external_change`](../../../custom_components/thermotwin/actuation.py#L774) · [ARC-05](gesamt.md#ARC-05)
- custom_components/thermotwin/actuation.py · [`Sequencer.report_flow_measurement`](../../../custom_components/thermotwin/actuation.py#L505) · [HYD-01](gesamt.md#HYD-01)
- custom_components/thermotwin/actuation.py · [`Sequencer.request_standstill`](../../../custom_components/thermotwin/actuation.py#L696) · [SAFE-07](gesamt.md#SAFE-07)
- custom_components/thermotwin/actuation.py · [`Sequencer.restore`](../../../custom_components/thermotwin/actuation.py#L1640) · [RUN-01](gesamt.md#RUN-01)
- custom_components/thermotwin/actuation.py · [`Sequencer.set_fault`](../../../custom_components/thermotwin/actuation.py#L590) · [REQ-SAFE-0101](gesamt.md#REQ-SAFE-0101) · [REQ-SAFE-0102](gesamt.md#REQ-SAFE-0102)
- custom_components/thermotwin/actuation.py · [`Sequencer.set_operating_state`](../../../custom_components/thermotwin/actuation.py#L667) · [REQ-SAFE-0103](gesamt.md#REQ-SAFE-0103) · [ARC-04](gesamt.md#ARC-04) · [ADR-0008](gesamt.md#ADR-0008)
- custom_components/thermotwin/actuation.py · [`Sequencer.simulate_controller_outage`](../../../custom_components/thermotwin/actuation.py#L812) · [SAFE-08](gesamt.md#SAFE-08) · [ADR-0008](gesamt.md#ADR-0008)
- custom_components/thermotwin/actuation.py · [`Sequencer.snapshot`](../../../custom_components/thermotwin/actuation.py#L1537) · [HYD-04](gesamt.md#HYD-04) · [REQ-ACT-0102](gesamt.md#REQ-ACT-0102) · [RUN-06](gesamt.md#RUN-06) · [REQ-SAFE-0102](gesamt.md#REQ-SAFE-0102)
- custom_components/thermotwin/actuation.py · [`Sequencer.step`](../../../custom_components/thermotwin/actuation.py#L1320) · [ACT-01](gesamt.md#ACT-01) · [ACT-02](gesamt.md#ACT-02) · [ACT-03](gesamt.md#ACT-03) · [PWM-03](gesamt.md#PWM-03) · [WAT-01](gesamt.md#WAT-01) · [OPT-07](gesamt.md#OPT-07) · [ADR-0006](gesamt.md#ADR-0006)
- custom_components/thermotwin/actuation.py · [`Sequencer.submit_plan`](../../../custom_components/thermotwin/actuation.py#L950) · [ACT-03](gesamt.md#ACT-03) · [HYD-02](gesamt.md#HYD-02) · [HYD-06](gesamt.md#HYD-06) · [API-02](gesamt.md#API-02) · [API-03](gesamt.md#API-03) · [ARC-02](gesamt.md#ARC-02) · [REQ-SYS-0102](gesamt.md#REQ-SYS-0102) · [REQ-SYS-0103](gesamt.md#REQ-SYS-0103) · [ADR-0001](gesamt.md#ADR-0001) · [ADR-0006](gesamt.md#ADR-0006)
- custom_components/thermotwin/actuation.py · [`_Plan.parse`](../../../custom_components/thermotwin/actuation.py#L128) · [REQ-SYS-0103](gesamt.md#REQ-SYS-0103) · [ADR-0001](gesamt.md#ADR-0001) · [ADR-0006](gesamt.md#ADR-0006)
- custom_components/thermotwin/actuation_adapter.py · [`Command`](../../../custom_components/thermotwin/actuation_adapter.py#L20) · [ACT-06](gesamt.md#ACT-06)
- custom_components/thermotwin/actuation_adapter.py · [`VirtualActuatorAdapter.acknowledge`](../../../custom_components/thermotwin/actuation_adapter.py#L129) · [ACT-05](gesamt.md#ACT-05)
- custom_components/thermotwin/actuation_adapter.py · [`VirtualActuatorAdapter.advance_generation`](../../../custom_components/thermotwin/actuation_adapter.py#L80) · [ACT-06](gesamt.md#ACT-06)
- custom_components/thermotwin/actuation_adapter.py · [`VirtualActuatorAdapter.claim`](../../../custom_components/thermotwin/actuation_adapter.py#L60) · [ARC-02](gesamt.md#ARC-02) · [REQ-SYS-0102](gesamt.md#REQ-SYS-0102) · [ARC-04](gesamt.md#ARC-04) · [ADR-0001](gesamt.md#ADR-0001) · [ADR-0006](gesamt.md#ADR-0006) · [ADR-0008](gesamt.md#ADR-0008)
- custom_components/thermotwin/actuation_adapter.py · [`VirtualActuatorAdapter.observe`](../../../custom_components/thermotwin/actuation_adapter.py#L205) · [ACT-05](gesamt.md#ACT-05)
- custom_components/thermotwin/actuation_adapter.py · [`VirtualActuatorAdapter.request`](../../../custom_components/thermotwin/actuation_adapter.py#L90) · [ACT-01](gesamt.md#ACT-01) · [ACT-02](gesamt.md#ACT-02) · [ACT-03](gesamt.md#ACT-03) · [NFR-02](gesamt.md#NFR-02)
- custom_components/thermotwin/actuation_adapter.py · [`VirtualActuatorAdapter.watchdog_cut`](../../../custom_components/thermotwin/actuation_adapter.py#L220) · [SAFE-08](gesamt.md#SAFE-08) · [ADR-0008](gesamt.md#ADR-0008)
- custom_components/thermotwin/actuation_profiles.py · [`ActuationProfile`](../../../custom_components/thermotwin/actuation_profiles.py#L34) · [PWM-01](gesamt.md#PWM-01) · [HYD-01](gesamt.md#HYD-01) · [HYD-05](gesamt.md#HYD-05) · [PMP-01](gesamt.md#PMP-01) · [PMP-02](gesamt.md#PMP-02) · [PMP-06](gesamt.md#PMP-06) · [REQ-ACT-0100](gesamt.md#REQ-ACT-0100)
- custom_components/thermotwin/actuation_profiles.py · [`ActuationProfile.blocked_reason`](../../../custom_components/thermotwin/actuation_profiles.py#L109) · [ACT-07](gesamt.md#ACT-07) · [REQ-ACT-0101](gesamt.md#REQ-ACT-0101)
- custom_components/thermotwin/actuation_profiles.py · [`FlowMeasurement.lower_bound`](../../../custom_components/thermotwin/actuation_profiles.py#L173) · [HYD-01](gesamt.md#HYD-01)
- custom_components/thermotwin/actuation_profiles.py · [`ValveProfile`](../../../custom_components/thermotwin/actuation_profiles.py#L184) · [ACT-07](gesamt.md#ACT-07) · [PMP-04](gesamt.md#PMP-04) · [DEF-02](gesamt.md#DEF-02) · [DEF-03](gesamt.md#DEF-03)
- custom_components/thermotwin/actuation_profiles.py · [`ValveProfile.default_times`](../../../custom_components/thermotwin/actuation_profiles.py#L225) · [ACT-07](gesamt.md#ACT-07)
- custom_components/thermotwin/actuation_profiles.py · [`ValveProfile.model_time`](../../../custom_components/thermotwin/actuation_profiles.py#L221) · [ACT-07](gesamt.md#ACT-07)
- custom_components/thermotwin/actuator_registry.py · [`ActuatorRegistry.claim`](../../../custom_components/thermotwin/actuator_registry.py#L21) · [ARC-04](gesamt.md#ARC-04) · [ADR-0008](gesamt.md#ADR-0008)
- custom_components/thermotwin/anticipation.py · [`learn_ventilation`](../../../custom_components/thermotwin/anticipation.py#L269) · [ANT-01](gesamt.md#ANT-01) · [ANT-02](gesamt.md#ANT-02) · [ANT-03](gesamt.md#ANT-03)
- custom_components/thermotwin/anticipation_air.py · [`AirAssist`](../../../custom_components/thermotwin/anticipation_air.py#L139) · [AIR-01](gesamt.md#AIR-01) · [AIR-02](gesamt.md#AIR-02) · [AIR-08](gesamt.md#AIR-08) · [AIR-09](gesamt.md#AIR-09)
- custom_components/thermotwin/anticipation_air.py · [`AirAssist.acknowledge`](../../../custom_components/thermotwin/anticipation_air.py#L236) · [AIR-01](gesamt.md#AIR-01)
- custom_components/thermotwin/anticipation_air.py · [`absolute_humidity`](../../../custom_components/thermotwin/anticipation_air.py#L52) · [AIR-03](gesamt.md#AIR-03)
- custom_components/thermotwin/anticipation_budget.py · [`ventilation_budget`](../../../custom_components/thermotwin/anticipation_budget.py#L76) · [AIR-01](gesamt.md#AIR-01) · [ANT-04](gesamt.md#ANT-04) · [ADR-0004](gesamt.md#ADR-0004)
- custom_components/thermotwin/anticipation_runtime.py · [`PlanningAssistance.event`](../../../custom_components/thermotwin/anticipation_runtime.py#L129) · [NFR-04](gesamt.md#NFR-04)
- custom_components/thermotwin/anticipation_runtime.py · [`PlanningAssistance.observe`](../../../custom_components/thermotwin/anticipation_runtime.py#L334) · [AIR-01](gesamt.md#AIR-01)
- custom_components/thermotwin/anticipation_runtime.py · [`PlanningAssistance.report`](../../../custom_components/thermotwin/anticipation_runtime.py#L437) · [AIR-01](gesamt.md#AIR-01)
- custom_components/thermotwin/comfort.py · [`WeeklyPeriods.at`](../../../custom_components/thermotwin/comfort.py#L188) · [REQ-PLN-0022](gesamt.md#REQ-PLN-0022)
- custom_components/thermotwin/comfort.py · [`WeeklyPeriods.intervals`](../../../custom_components/thermotwin/comfort.py#L199) · [REQ-PLN-0029](gesamt.md#REQ-PLN-0029)
- custom_components/thermotwin/comfort.py · [`_band`](../../../custom_components/thermotwin/comfort.py#L52) · [REQ-PLN-0042](gesamt.md#REQ-PLN-0042)
- custom_components/thermotwin/comfort.py · [`_end`](../../../custom_components/thermotwin/comfort.py#L165) · [REQ-PLN-0023](gesamt.md#REQ-PLN-0023)
- custom_components/thermotwin/comfort.py · [`apply`](../../../custom_components/thermotwin/comfort.py#L228) · [REQ-PLN-0022](gesamt.md#REQ-PLN-0022) · [REQ-PLN-0029](gesamt.md#REQ-PLN-0029)
- custom_components/thermotwin/comfort.py · [`change`](../../../custom_components/thermotwin/comfort.py#L246) · [REQ-PLN-0023](gesamt.md#REQ-PLN-0023)
- custom_components/thermotwin/comfort.py · [`comfort_ceiling`](../../../custom_components/thermotwin/comfort.py#L40) · [REQ-PLN-0042](gesamt.md#REQ-PLN-0042)
- custom_components/thermotwin/comfort.py · [`initial`](../../../custom_components/thermotwin/comfort.py#L130) · [REQ-PLN-0022](gesamt.md#REQ-PLN-0022) · [REQ-PLN-0029](gesamt.md#REQ-PLN-0029)
- custom_components/thermotwin/comfort.py · [`running`](../../../custom_components/thermotwin/comfort.py#L172) · [REQ-PLN-0023](gesamt.md#REQ-PLN-0023)
- custom_components/thermotwin/comfort.py · [`validate`](../../../custom_components/thermotwin/comfort.py#L87) · [REQ-PLN-0022](gesamt.md#REQ-PLN-0022)
- custom_components/thermotwin/comfort_live.py · [`ComfortPrograms._deadline`](../../../custom_components/thermotwin/comfort_live.py#L79) · [REQ-PLN-0024](gesamt.md#REQ-PLN-0024)
- custom_components/thermotwin/comfort_live.py · [`ComfortPrograms._publish`](../../../custom_components/thermotwin/comfort_live.py#L70) · [REQ-PLN-0024](gesamt.md#REQ-PLN-0024)
- custom_components/thermotwin/comfort_live.py · [`ComfortPrograms.async_expire`](../../../custom_components/thermotwin/comfort_live.py#L87) · [REQ-PLN-0024](gesamt.md#REQ-PLN-0024)
- custom_components/thermotwin/comfort_live.py · [`ComfortPrograms.async_load`](../../../custom_components/thermotwin/comfort_live.py#L51) · [REQ-PLN-0023](gesamt.md#REQ-PLN-0023)
- custom_components/thermotwin/comfort_live.py · [`ComfortPrograms.async_request`](../../../custom_components/thermotwin/comfort_live.py#L126) · [REQ-PLN-0023](gesamt.md#REQ-PLN-0023)
- custom_components/thermotwin/comfort_live.py · [`switch_uid`](../../../custom_components/thermotwin/comfort_live.py#L21) · [REQ-PLN-0024](gesamt.md#REQ-PLN-0024)
- custom_components/thermotwin/comfort_switch.py · [`ProgramSwitch.async_turn_off`](../../../custom_components/thermotwin/comfort_switch.py#L68) · [REQ-PLN-0024](gesamt.md#REQ-PLN-0024)
- custom_components/thermotwin/comfort_switch.py · [`ProgramSwitch.async_turn_on`](../../../custom_components/thermotwin/comfort_switch.py#L65) · [REQ-PLN-0024](gesamt.md#REQ-PLN-0024)
- custom_components/thermotwin/comfort_switch.py · [`ProgramSwitch.is_on`](../../../custom_components/thermotwin/comfort_switch.py#L60) · [REQ-PLN-0024](gesamt.md#REQ-PLN-0024)
- custom_components/thermotwin/comfort_switch.py · [`register_programs`](../../../custom_components/thermotwin/comfort_switch.py#L12) · [REQ-PLN-0024](gesamt.md#REQ-PLN-0024)
- custom_components/thermotwin/compute/client.py · [`execute`](../../../custom_components/thermotwin/compute/client.py#L70) · [ARC-06](gesamt.md#ARC-06) · [ADR-0006](gesamt.md#ADR-0006)
- custom_components/thermotwin/compute/operations.py · [`execute`](../../../custom_components/thermotwin/compute/operations.py#L19) · [ARC-06](gesamt.md#ARC-06) · [ADR-0006](gesamt.md#ADR-0006)
- custom_components/thermotwin/compute/process.py · [`run_worker`](../../../custom_components/thermotwin/compute/process.py#L12) · [OPT-07](gesamt.md#OPT-07) · [NFR-02](gesamt.md#NFR-02) · [ARC-01](gesamt.md#ARC-01) · [ADR-0006](gesamt.md#ADR-0006)
- custom_components/thermotwin/compute/protocol.py · [`request_header`](../../../custom_components/thermotwin/compute/protocol.py#L56) · [API-01](gesamt.md#API-01) · [REQ-OPS-0100](gesamt.md#REQ-OPS-0100)
- custom_components/thermotwin/compute/server.py · [`ComputeHandler._authorize`](../../../custom_components/thermotwin/compute/server.py#L120) · [API-04](gesamt.md#API-04) · [ADR-0006](gesamt.md#ADR-0006)
- custom_components/thermotwin/compute/server.py · [`ComputeHandler.do_GET`](../../../custom_components/thermotwin/compute/server.py#L134) · [REQ-OPS-0101](gesamt.md#REQ-OPS-0101)
- custom_components/thermotwin/compute/server.py · [`ComputeHandler.do_POST`](../../../custom_components/thermotwin/compute/server.py#L154) · [REQ-OPS-0101](gesamt.md#REQ-OPS-0101) · [REQ-OPS-0102](gesamt.md#REQ-OPS-0102)
- custom_components/thermotwin/compute/server.py · [`ComputeServer`](../../../custom_components/thermotwin/compute/server.py#L20) · [ARC-01](gesamt.md#ARC-01) · [ADR-0006](gesamt.md#ADR-0006)
- custom_components/thermotwin/compute/server.py · [`ComputeServer.run_job`](../../../custom_components/thermotwin/compute/server.py#L54) · [REQ-OPS-0103](gesamt.md#REQ-OPS-0103)
- custom_components/thermotwin/config_flow.py · [`SimulationConfigFlow.async_step_pilot`](../../../custom_components/thermotwin/config_flow.py#L61) · [REQ-PLN-0035](gesamt.md#REQ-PLN-0035) · [ADR-0010](gesamt.md#ADR-0010)
- custom_components/thermotwin/config_flow.py · [`SimulationConfigFlow.async_step_reconfigure`](../../../custom_components/thermotwin/config_flow.py#L31) · [REQ-SAFE-0001](gesamt.md#REQ-SAFE-0001) · [REQ-PLN-0035](gesamt.md#REQ-PLN-0035) · [ADR-0001](gesamt.md#ADR-0001) · [ADR-0010](gesamt.md#ADR-0010)
- custom_components/thermotwin/config_flow.py · [`SimulationConfigFlow.async_step_user`](../../../custom_components/thermotwin/config_flow.py#L84) · [SET-01](gesamt.md#SET-01) · [UI-01](gesamt.md#UI-01) · [ADR-0005](gesamt.md#ADR-0005)
- custom_components/thermotwin/configuration.py · [`CircuitSettings`](../../../custom_components/thermotwin/configuration.py#L43) · [CFG-02](gesamt.md#CFG-02)
- custom_components/thermotwin/configuration.py · [`Configuration.from_dict`](../../../custom_components/thermotwin/configuration.py#L121) · [REQ-COM-0102](gesamt.md#REQ-COM-0102) · [CFG-01](gesamt.md#CFG-01) · [REQ-SYS-0104](gesamt.md#REQ-SYS-0104) · [REQ-SYS-0106](gesamt.md#REQ-SYS-0106)
- custom_components/thermotwin/configuration.py · [`Configuration.validate`](../../../custom_components/thermotwin/configuration.py#L142) · [SCH-02](gesamt.md#SCH-02) · [SCH-03](gesamt.md#SCH-03) · [COM-01](gesamt.md#COM-01) · [SYS-04](gesamt.md#SYS-04) · [REQ-SYS-0105](gesamt.md#REQ-SYS-0105) · [DEF-05](gesamt.md#DEF-05) · [ADR-0007](gesamt.md#ADR-0007)
- custom_components/thermotwin/configuration.py · [`Override`](../../../custom_components/thermotwin/configuration.py#L91) · [OVR-01](gesamt.md#OVR-01) · [UI-03](gesamt.md#UI-03)
- custom_components/thermotwin/configuration.py · [`OverrideTarget`](../../../custom_components/thermotwin/configuration.py#L74) · [OVR-01](gesamt.md#OVR-01) · [UI-03](gesamt.md#UI-03)
- custom_components/thermotwin/configuration.py · [`Program`](../../../custom_components/thermotwin/configuration.py#L67) · [SCH-01](gesamt.md#SCH-01)
- custom_components/thermotwin/configuration.py · [`ProgramPoint`](../../../custom_components/thermotwin/configuration.py#L53) · [SCH-02](gesamt.md#SCH-02) · [SCH-03](gesamt.md#SCH-03) · [COM-01](gesamt.md#COM-01) · [ADR-0007](gesamt.md#ADR-0007)
- custom_components/thermotwin/configuration.py · [`ZoneSettings`](../../../custom_components/thermotwin/configuration.py#L22) · [CFG-05](gesamt.md#CFG-05)
- custom_components/thermotwin/configuration.py · [`_absolute_band`](../../../custom_components/thermotwin/configuration.py#L303) · [REQ-COM-0102](gesamt.md#REQ-COM-0102)
- custom_components/thermotwin/diagnostics.py · [`async_get_config_entry_diagnostics`](../../../custom_components/thermotwin/diagnostics.py#L15) · [NFR-04](gesamt.md#NFR-04)
- custom_components/thermotwin/energy.py · [`_installation`](../../../custom_components/thermotwin/energy.py#L156) · [ENE-04](gesamt.md#ENE-04)
- custom_components/thermotwin/energy.py · [`energy_report`](../../../custom_components/thermotwin/energy.py#L310) · [ENE-01](gesamt.md#ENE-01) · [ENE-03](gesamt.md#ENE-03) · [ENE-04](gesamt.md#ENE-04) · [ENE-06](gesamt.md#ENE-06) · [ENE-08](gesamt.md#ENE-08)
- custom_components/thermotwin/energy.py · [`floor_input_proxy`](../../../custom_components/thermotwin/energy.py#L15) · [PHY-04](gesamt.md#PHY-04) · [ENE-05](gesamt.md#ENE-05)
- custom_components/thermotwin/energy.py · [`modeled_input`](../../../custom_components/thermotwin/energy.py#L60) · [DEF-04](gesamt.md#DEF-04)
- custom_components/thermotwin/fallback.py · [`RoomFallback.evaluate`](../../../custom_components/thermotwin/fallback.py#L112) · [AIR-05](gesamt.md#AIR-05) · [VNT-02](gesamt.md#VNT-02) · [REQ-COM-0103](gesamt.md#REQ-COM-0103) · [REQ-COM-0105](gesamt.md#REQ-COM-0105) · [VNT-04](gesamt.md#VNT-04) · [VNT-05](gesamt.md#VNT-05) · [RUN-03](gesamt.md#RUN-03) · [RUN-04](gesamt.md#RUN-04) · [SYS-06](gesamt.md#SYS-06)
- custom_components/thermotwin/fallback_reporting.py · [`RegimeHistory`](../../../custom_components/thermotwin/fallback_reporting.py#L9) · [VNT-06](gesamt.md#VNT-06)
- custom_components/thermotwin/fallback_windows.py · [`WindowState.advance`](../../../custom_components/thermotwin/fallback_windows.py#L89) · [AIR-04](gesamt.md#AIR-04) · [AIR-06](gesamt.md#AIR-06) · [VNT-01](gesamt.md#VNT-01) · [VNT-03](gesamt.md#VNT-03) · [REQ-COM-0106](gesamt.md#REQ-COM-0106) · [REQ-COM-0108](gesamt.md#REQ-COM-0108)
- custom_components/thermotwin/fallback_windows.py · [`WindowState.has_unknown_contact`](../../../custom_components/thermotwin/fallback_windows.py#L49) · [REQ-COM-0107](gesamt.md#REQ-COM-0107)
- custom_components/thermotwin/fallback_windows.py · [`WindowState.restore`](../../../custom_components/thermotwin/fallback_windows.py#L137) · [REQ-COM-0107](gesamt.md#REQ-COM-0107)
- custom_components/thermotwin/fallback_windows.py · [`WindowState.set_contact`](../../../custom_components/thermotwin/fallback_windows.py#L64) · [AIR-04](gesamt.md#AIR-04) · [AIR-06](gesamt.md#AIR-06) · [VNT-01](gesamt.md#VNT-01) · [VNT-03](gesamt.md#VNT-03) · [REQ-COM-0106](gesamt.md#REQ-COM-0106)
- custom_components/thermotwin/fallback_windows.py · [`_Contact.advance`](../../../custom_components/thermotwin/fallback_windows.py#L21) · [REQ-COM-0108](gesamt.md#REQ-COM-0108)
- custom_components/thermotwin/frontend/heating-panel.js · [`ComfortDialog.band`](../../../custom_components/thermotwin/frontend/heating-panel.js#L3901) · [REQ-PLN-0022](gesamt.md#REQ-PLN-0022)
- custom_components/thermotwin/frontend/heating-panel.js · [`ComfortDialog.override`](../../../custom_components/thermotwin/frontend/heating-panel.js#L4210) · [REQ-PLN-0023](gesamt.md#REQ-PLN-0023)
- custom_components/thermotwin/frontend/heating-panel.js · [`ComfortDialog.presets`](../../../custom_components/thermotwin/frontend/heating-panel.js#L4142) · [REQ-PLN-0023](gesamt.md#REQ-PLN-0023)
- custom_components/thermotwin/frontend/heating-panel.js · [`ComfortDialog.refreshActive`](../../../custom_components/thermotwin/frontend/heating-panel.js#L3881) · [REQ-PLN-0024](gesamt.md#REQ-PLN-0024)
- custom_components/thermotwin/frontend/heating-panel.js · [`ComfortDialog.save`](../../../custom_components/thermotwin/frontend/heating-panel.js#L4229) · [REQ-PLN-0022](gesamt.md#REQ-PLN-0022)
- custom_components/thermotwin/frontend/heating-panel.js · [`ComfortDialog.scheduleRefresh`](../../../custom_components/thermotwin/frontend/heating-panel.js#L3719) · [REQ-PLN-0024](gesamt.md#REQ-PLN-0024)
- custom_components/thermotwin/frontend/heating-panel.js · [`ComfortDialog.timeline`](../../../custom_components/thermotwin/frontend/heating-panel.js#L4052) · [REQ-PLN-0022](gesamt.md#REQ-PLN-0022)
- custom_components/thermotwin/frontend/heating-panel.js · [`ComfortDialog.week`](../../../custom_components/thermotwin/frontend/heating-panel.js#L3967) · [REQ-PLN-0022](gesamt.md#REQ-PLN-0022)
- custom_components/thermotwin/frontend/heating-panel.js · [`ThermoTwinPanel.controllerProfile`](../../../custom_components/thermotwin/frontend/heating-panel.js#L2146) · [ACT-07](gesamt.md#ACT-07) · [REQ-OPS-0107](gesamt.md#REQ-OPS-0107)
- custom_components/thermotwin/frontend/heating-panel.js · [`ThermoTwinPanel.controllerSafetyProfile`](../../../custom_components/thermotwin/frontend/heating-panel.js#L2204) · [REQ-OPS-0107](gesamt.md#REQ-OPS-0107)
- custom_components/thermotwin/frontend/heating-panel.js · [`ThermoTwinPanel.controllerSignals`](../../../custom_components/thermotwin/frontend/heating-panel.js#L2082) · [HYD-01](gesamt.md#HYD-01)
- custom_components/thermotwin/frontend/heating-panel.js · [`ThermoTwinPanel.learningView`](../../../custom_components/thermotwin/frontend/heating-panel.js#L2674) · [REQ-OPS-0106](gesamt.md#REQ-OPS-0106)
- custom_components/thermotwin/frontend/heating-panel.js · [`ThermoTwinPanel.modelView`](../../../custom_components/thermotwin/frontend/heating-panel.js#L2472) · [REQ-OPS-0105](gesamt.md#REQ-OPS-0105)
- custom_components/thermotwin/frontend/heating-panel.js · [`ThermoTwinPanel.overrideCard`](../../../custom_components/thermotwin/frontend/heating-panel.js#L3486) · [REQ-OPS-0104](gesamt.md#REQ-OPS-0104)
- custom_components/thermotwin/frontend/heating-panel.js · [`ThermoTwinPanel.overrides`](../../../custom_components/thermotwin/frontend/heating-panel.js#L3464) · [REQ-OPS-0104](gesamt.md#REQ-OPS-0104)
- custom_components/thermotwin/frontend/heating-panel.js · [`ThermoTwinPanel.pilotControls`](../../../custom_components/thermotwin/frontend/heating-panel.js#L1562) · [REQ-PLN-0036](gesamt.md#REQ-PLN-0036) · [ADR-0010](gesamt.md#ADR-0010)
- custom_components/thermotwin/frontend/heating-panel.js · [`ThermoTwinPanel.pilotRequest`](../../../custom_components/thermotwin/frontend/heating-panel.js#L1636) · [REQ-PLN-0036](gesamt.md#REQ-PLN-0036) · [ADR-0010](gesamt.md#ADR-0010)
- custom_components/thermotwin/frontend/heating-panel.js · [`ThermoTwinPanel.pilotStop`](../../../custom_components/thermotwin/frontend/heating-panel.js#L1557) · [REQ-PLN-0038](gesamt.md#REQ-PLN-0038) · [ADR-0010](gesamt.md#ADR-0010)
- custom_components/thermotwin/frontend/heating-panel.js · [`ThermoTwinPanel.planningView`](../../../custom_components/thermotwin/frontend/heating-panel.js#L1178) · [UI-04](gesamt.md#UI-04) · [EST-07](gesamt.md#EST-07)
- custom_components/thermotwin/frontend/heating-panel.js · [`ThermoTwinPanel.programs`](../../../custom_components/thermotwin/frontend/heating-panel.js#L3194) · [SCH-01](gesamt.md#SCH-01)
- custom_components/thermotwin/frontend/heating-panel.js · [`ThermoTwinPanel.refresh`](../../../custom_components/thermotwin/frontend/heating-panel.js#L913) · [REQ-SAFE-0001](gesamt.md#REQ-SAFE-0001) · [ADR-0001](gesamt.md#ADR-0001) · [ADR-0010](gesamt.md#ADR-0010)
- custom_components/thermotwin/frontend/heating-panel.js · [`ThermoTwinPanel.saveObservationBinding`](../../../custom_components/thermotwin/frontend/heating-panel.js#L1820) · [REQ-DAT-0004](gesamt.md#REQ-DAT-0004) · [ADR-0002](gesamt.md#ADR-0002)
- custom_components/thermotwin/frontend/heating-panel.js · [`ThermoTwinPanel.t`](../../../custom_components/thermotwin/frontend/heating-panel.js#L905) · [NFR-07](gesamt.md#NFR-07)
- custom_components/thermotwin/frontend/heating-panel.js · [`ThermoTwinPanel.topology`](../../../custom_components/thermotwin/frontend/heating-panel.js#L3306) · [SET-01](gesamt.md#SET-01) · [UI-01](gesamt.md#UI-01) · [ADR-0005](gesamt.md#ADR-0005)
- custom_components/thermotwin/frontend/heating-panel.js · [`ThermoTwinPanel.updateController`](../../../custom_components/thermotwin/frontend/heating-panel.js#L2252) · [SAFE-07](gesamt.md#SAFE-07)
- custom_components/thermotwin/frontend/heating-panel.js · [`ThermoTwinPanel.updateObservation`](../../../custom_components/thermotwin/frontend/heating-panel.js#L1713) · [REQ-PLN-0019](gesamt.md#REQ-PLN-0019) · [REQ-DAT-0004](gesamt.md#REQ-DAT-0004) · [ADR-0002](gesamt.md#ADR-0002)
- custom_components/thermotwin/frontend/heating-panel.js · [`ThermoTwinPanel.updatePilot`](../../../custom_components/thermotwin/frontend/heating-panel.js#L1576) · [REQ-PLN-0038](gesamt.md#REQ-PLN-0038) · [ADR-0010](gesamt.md#ADR-0010)
- custom_components/thermotwin/frontend/heating-panel.js · [`ThermoTwinPanel.week`](../../../custom_components/thermotwin/frontend/heating-panel.js#L3073) · [SCH-07](gesamt.md#SCH-07)
- custom_components/thermotwin/frontend/installation-dialog.js · [`InstallationDialog.createDraft`](../../../custom_components/thermotwin/frontend/installation-dialog.js#L183) · [REQ-PLN-0025](gesamt.md#REQ-PLN-0025) · [REQ-PLN-0040](gesamt.md#REQ-PLN-0040) · [ADR-0009](gesamt.md#ADR-0009)
- custom_components/thermotwin/frontend/installation-dialog.js · [`InstallationDialog.draftFields`](../../../custom_components/thermotwin/frontend/installation-dialog.js#L365) · [REQ-PLN-0031](gesamt.md#REQ-PLN-0031) · [ADR-0009](gesamt.md#ADR-0009)
- custom_components/thermotwin/frontend/installation-dialog.js · [`InstallationDialog.rehearsal`](../../../custom_components/thermotwin/frontend/installation-dialog.js#L917) · [REQ-PLN-0030](gesamt.md#REQ-PLN-0030)
- custom_components/thermotwin/frontend/installation-dialog.js · [`InstallationDialog.review`](../../../custom_components/thermotwin/frontend/installation-dialog.js#L629) · [REQ-PLN-0027](gesamt.md#REQ-PLN-0027) · [REQ-PLN-0040](gesamt.md#REQ-PLN-0040) · [ADR-0009](gesamt.md#ADR-0009)
- custom_components/thermotwin/frontend/installation-dialog.js · [`InstallationDialog.selection`](../../../custom_components/thermotwin/frontend/installation-dialog.js#L308) · [REQ-PLN-0025](gesamt.md#REQ-PLN-0025) · [REQ-PLN-0031](gesamt.md#REQ-PLN-0031) · [REQ-PLN-0040](gesamt.md#REQ-PLN-0040) · [REQ-PLN-0041](gesamt.md#REQ-PLN-0041) · [ADR-0003](gesamt.md#ADR-0003) · [ADR-0009](gesamt.md#ADR-0009)
- custom_components/thermotwin/frontend/installation-dialog.js · [`InstallationDialog.starter`](../../../custom_components/thermotwin/frontend/installation-dialog.js#L457) · [REQ-PLN-0033](gesamt.md#REQ-PLN-0033) · [ADR-0009](gesamt.md#ADR-0009)
- custom_components/thermotwin/frontend/installation-dialog.js · [`InstallationDialog.template`](../../../custom_components/thermotwin/frontend/installation-dialog.js#L509) · [REQ-PLN-0035](gesamt.md#REQ-PLN-0035) · [ADR-0010](gesamt.md#ADR-0010)
- custom_components/thermotwin/frontend/room-forecast-card.js · [`ThermoTwinRoomForecastCard.render`](../../../custom_components/thermotwin/frontend/room-forecast-card.js#L1212) · [REQ-PLN-0007](gesamt.md#REQ-PLN-0007) · [REQ-PLN-0008](gesamt.md#REQ-PLN-0008) · [REQ-PLN-0009](gesamt.md#REQ-PLN-0009) · [REQ-PLN-0014](gesamt.md#REQ-PLN-0014) · [REQ-DAT-0005](gesamt.md#REQ-DAT-0005) · [ADR-0002](gesamt.md#ADR-0002)
- custom_components/thermotwin/frontend/room-forecast-card.js · [`ThermoTwinRoomForecastCard.renderAiringScenario`](../../../custom_components/thermotwin/frontend/room-forecast-card.js#L1493) · [REQ-PLN-0041](gesamt.md#REQ-PLN-0041) · [ADR-0003](gesamt.md#ADR-0003)
- custom_components/thermotwin/frontend/room-forecast-card.js · [`ThermoTwinRoomForecastCard.renderCurveSelection`](../../../custom_components/thermotwin/frontend/room-forecast-card.js#L1850) · [REQ-PLN-0041](gesamt.md#REQ-PLN-0041) · [ADR-0003](gesamt.md#ADR-0003)
- custom_components/thermotwin/frontend/room-forecast-card.js · [`ThermoTwinRoomForecastCard.renderHistory`](../../../custom_components/thermotwin/frontend/room-forecast-card.js#L2819) · [EST-04](gesamt.md#EST-04) · [ADR-0003](gesamt.md#ADR-0003)
- custom_components/thermotwin/frontend/room-forecast-card.js · [`ThermoTwinRoomForecastCard.renderLegacy`](../../../custom_components/thermotwin/frontend/room-forecast-card.js#L2832) · [EST-04](gesamt.md#EST-04) · [ADR-0003](gesamt.md#ADR-0003)
- custom_components/thermotwin/frontend/room-forecast-card.js · [`ThermoTwinRoomForecastCard.renderPresence`](../../../custom_components/thermotwin/frontend/room-forecast-card.js#L2597) · [REQ-PLN-0019](gesamt.md#REQ-PLN-0019)
- custom_components/thermotwin/frontend/room-forecast-card.js · [`ThermoTwinRoomForecastCard.renderReturnFeedback`](../../../custom_components/thermotwin/frontend/room-forecast-card.js#L2516) · [REQ-PLN-0016](gesamt.md#REQ-PLN-0016)
- custom_components/thermotwin/frontend/room-forecast-card.js · [`ThermoTwinRoomForecastCard.renderRollingZone`](../../../custom_components/thermotwin/frontend/room-forecast-card.js#L2615) · [REQ-PLN-0008](gesamt.md#REQ-PLN-0008)
- custom_components/thermotwin/frontend/room-forecast-card.js · [`ThermoTwinRoomForecastCard.renderScheduleCurve`](../../../custom_components/thermotwin/frontend/room-forecast-card.js#L2062) · [REQ-PLN-0042](gesamt.md#REQ-PLN-0042)
- custom_components/thermotwin/frontend/room-forecast-card.js · [`ThermoTwinRoomForecastCard.renderShadow`](../../../custom_components/thermotwin/frontend/room-forecast-card.js#L2249) · [REQ-PLN-0005](gesamt.md#REQ-PLN-0005)
- custom_components/thermotwin/frontend/room-forecast-card.js · [`ThermoTwinRoomForecastCard.renderShadowJoint`](../../../custom_components/thermotwin/frontend/room-forecast-card.js#L2290) · [REQ-PLN-0007](gesamt.md#REQ-PLN-0007) · [REQ-PLN-0008](gesamt.md#REQ-PLN-0008) · [REQ-PLN-0009](gesamt.md#REQ-PLN-0009)
- custom_components/thermotwin/frontend/room-forecast-card.js · [`ThermoTwinRoomForecastCard.renderShadowPlan`](../../../custom_components/thermotwin/frontend/room-forecast-card.js#L2654) · [REQ-PLN-0006](gesamt.md#REQ-PLN-0006) · [REQ-PLN-0007](gesamt.md#REQ-PLN-0007)
- custom_components/thermotwin/frontend/room-forecast-card.js · [`ThermoTwinRoomForecastCard.renderShadowPlanHour`](../../../custom_components/thermotwin/frontend/room-forecast-card.js#L2710) · [REQ-PLN-0006](gesamt.md#REQ-PLN-0006)
- custom_components/thermotwin/frontend/room-forecast-card.js · [`ThermoTwinRoomForecastCard.renderSharedAiring`](../../../custom_components/thermotwin/frontend/room-forecast-card.js#L2578) · [REQ-PLN-0020](gesamt.md#REQ-PLN-0020)
- custom_components/thermotwin/frontend/room-forecast-card.js · [`ThermoTwinRoomForecastCard.renderSlabFeedback`](../../../custom_components/thermotwin/frontend/room-forecast-card.js#L2545) · [REQ-PLN-0017](gesamt.md#REQ-PLN-0017) · [REQ-PLN-0018](gesamt.md#REQ-PLN-0018)
- custom_components/thermotwin/frontend/room-forecast-card.js · [`ThermoTwinRoomForecastCard.renderStability`](../../../custom_components/thermotwin/frontend/room-forecast-card.js#L2398) · [REQ-PLN-0009](gesamt.md#REQ-PLN-0009) · [REQ-PLN-0013](gesamt.md#REQ-PLN-0013)
- custom_components/thermotwin/frontend/room-forecast-card.js · [`ThermoTwinRoomForecastCard.renderStabilityFloor`](../../../custom_components/thermotwin/frontend/room-forecast-card.js#L2483) · [REQ-PLN-0011](gesamt.md#REQ-PLN-0011) · [REQ-PLN-0013](gesamt.md#REQ-PLN-0013) · [REQ-PLN-0020](gesamt.md#REQ-PLN-0020)
- custom_components/thermotwin/frontend/room-forecast-card.js · [`ThermoTwinRoomForecastCard.renderStabilityHour`](../../../custom_components/thermotwin/frontend/room-forecast-card.js#L2451) · [REQ-PLN-0012](gesamt.md#REQ-PLN-0012)
- custom_components/thermotwin/frontend/room-forecast-card.js · [`ThermoTwinRoomForecastCard.renderStabilityRecovery`](../../../custom_components/thermotwin/frontend/room-forecast-card.js#L2436) · [REQ-PLN-0010](gesamt.md#REQ-PLN-0010)
- custom_components/thermotwin/frontend/room-forecast-card.js · [`ThermoTwinRoomForecastCard.renderTemperatureCurve`](../../../custom_components/thermotwin/frontend/room-forecast-card.js#L1605) · [REQ-PLN-0041](gesamt.md#REQ-PLN-0041) · [ADR-0003](gesamt.md#ADR-0003)
- custom_components/thermotwin/frontend/room-forecast-card.js · [`ThermoTwinRoomForecastCard.renderTimeline`](../../../custom_components/thermotwin/frontend/room-forecast-card.js#L2633) · [REQ-PLN-0029](gesamt.md#REQ-PLN-0029)
- custom_components/thermotwin/frontend/room-forecast-card.js · [`ThermoTwinRoomForecastCard.renderZone`](../../../custom_components/thermotwin/frontend/room-forecast-card.js#L1351) · [REQ-PLN-0005](gesamt.md#REQ-PLN-0005) · [REQ-PLN-0006](gesamt.md#REQ-PLN-0006) · [REQ-PLN-0034](gesamt.md#REQ-PLN-0034) · [REQ-PLN-0041](gesamt.md#REQ-PLN-0041) · [UI-05](gesamt.md#UI-05) · [EST-04](gesamt.md#EST-04) · [ADR-0003](gesamt.md#ADR-0003) · [ADR-0009](gesamt.md#ADR-0009)
- custom_components/thermotwin/frontend/room-forecast-card.js · [`formats`](../../../custom_components/thermotwin/frontend/room-forecast-card.js#L906) · [REQ-PLN-0005](gesamt.md#REQ-PLN-0005) · [REQ-PLN-0006](gesamt.md#REQ-PLN-0006) · [REQ-PLN-0007](gesamt.md#REQ-PLN-0007) · [REQ-PLN-0008](gesamt.md#REQ-PLN-0008)
- custom_components/thermotwin/installation.py · [`Installation._begin`](../../../custom_components/thermotwin/installation.py#L321) · [REQ-PLN-0025](gesamt.md#REQ-PLN-0025) · [REQ-PLN-0031](gesamt.md#REQ-PLN-0031) · [REQ-PLN-0040](gesamt.md#REQ-PLN-0040) · [ADR-0009](gesamt.md#ADR-0009)
- custom_components/thermotwin/installation.py · [`Installation._commit`](../../../custom_components/thermotwin/installation.py#L420) · [REQ-PLN-0028](gesamt.md#REQ-PLN-0028)
- custom_components/thermotwin/installation.py · [`Installation._process`](../../../custom_components/thermotwin/installation.py#L185) · [REQ-PLN-0026](gesamt.md#REQ-PLN-0026)
- custom_components/thermotwin/installation.py · [`Installation._publish`](../../../custom_components/thermotwin/installation.py#L373) · [REQ-PLN-0027](gesamt.md#REQ-PLN-0027) · [REQ-PLN-0040](gesamt.md#REQ-PLN-0040) · [ADR-0009](gesamt.md#ADR-0009)
- custom_components/thermotwin/installation.py · [`Installation._verify_upgrade`](../../../custom_components/thermotwin/installation.py#L360) · [REQ-PLN-0040](gesamt.md#REQ-PLN-0040) · [ADR-0009](gesamt.md#ADR-0009)
- custom_components/thermotwin/installation.py · [`Installation.async_check_due`](../../../custom_components/thermotwin/installation.py#L76) · [REQ-PLN-0028](gesamt.md#REQ-PLN-0028)
- custom_components/thermotwin/installation.py · [`Installation.async_close`](../../../custom_components/thermotwin/installation.py#L107) · [REQ-PLN-0026](gesamt.md#REQ-PLN-0026)
- custom_components/thermotwin/installation.py · [`Installation.async_request`](../../../custom_components/thermotwin/installation.py#L460) · [REQ-PLN-0025](gesamt.md#REQ-PLN-0025) · [REQ-PLN-0030](gesamt.md#REQ-PLN-0030) · [REQ-PLN-0031](gesamt.md#REQ-PLN-0031) · [ADR-0009](gesamt.md#ADR-0009)
- custom_components/thermotwin/installation.py · [`Installation.pilot_evidence`](../../../custom_components/thermotwin/installation.py#L444) · [REQ-PLN-0030](gesamt.md#REQ-PLN-0030)
- custom_components/thermotwin/installation_fit.py · [`_evaluate`](../../../custom_components/thermotwin/installation_fit.py#L241) · [REQ-PLN-0027](gesamt.md#REQ-PLN-0027)
- custom_components/thermotwin/installation_fit.py · [`_samples`](../../../custom_components/thermotwin/installation_fit.py#L125) · [REQ-PLN-0027](gesamt.md#REQ-PLN-0027)
- custom_components/thermotwin/installation_fit.py · [`fit`](../../../custom_components/thermotwin/installation_fit.py#L329) · [REQ-PLN-0027](gesamt.md#REQ-PLN-0027)
- custom_components/thermotwin/installation_fit_solver.py · [`independent_variation`](../../../custom_components/thermotwin/installation_fit_solver.py#L72) · [REQ-PLN-0027](gesamt.md#REQ-PLN-0027)
- custom_components/thermotwin/installation_fit_solver.py · [`select`](../../../custom_components/thermotwin/installation_fit_solver.py#L139) · [REQ-PLN-0027](gesamt.md#REQ-PLN-0027)
- custom_components/thermotwin/installation_history.py · [`InstallationHistory.async_block`](../../../custom_components/thermotwin/installation_history.py#L204) · [REQ-PLN-0026](gesamt.md#REQ-PLN-0026) · [REQ-PLN-0032](gesamt.md#REQ-PLN-0032) · [ADR-0009](gesamt.md#ADR-0009)
- custom_components/thermotwin/installation_history.py · [`InstallationHistory.async_inventory`](../../../custom_components/thermotwin/installation_history.py#L200) · [REQ-PLN-0026](gesamt.md#REQ-PLN-0026)
- custom_components/thermotwin/installation_history.py · [`_integrate`](../../../custom_components/thermotwin/installation_history.py#L336) · [REQ-PLN-0026](gesamt.md#REQ-PLN-0026)
- custom_components/thermotwin/installation_history.py · [`_project`](../../../custom_components/thermotwin/installation_history.py#L382) · [REQ-PLN-0032](gesamt.md#REQ-PLN-0032) · [ADR-0009](gesamt.md#ADR-0009)
- custom_components/thermotwin/installation_history_db.py · [`events`](../../../custom_components/thermotwin/installation_history_db.py#L108) · [REQ-PLN-0026](gesamt.md#REQ-PLN-0026)
- custom_components/thermotwin/installation_history_db.py · [`inventory`](../../../custom_components/thermotwin/installation_history_db.py#L62) · [REQ-PLN-0026](gesamt.md#REQ-PLN-0026)
- custom_components/thermotwin/installation_history_db.py · [`means`](../../../custom_components/thermotwin/installation_history_db.py#L93) · [REQ-PLN-0026](gesamt.md#REQ-PLN-0026)
- custom_components/thermotwin/installation_learning.py · [`decide`](../../../custom_components/thermotwin/installation_learning.py#L51) · [REQ-PLN-0028](gesamt.md#REQ-PLN-0028)
- custom_components/thermotwin/installation_learning.py · [`initial`](../../../custom_components/thermotwin/installation_learning.py#L14) · [REQ-PLN-0028](gesamt.md#REQ-PLN-0028)
- custom_components/thermotwin/installation_learning.py · [`previous_check`](../../../custom_components/thermotwin/installation_learning.py#L43) · [REQ-PLN-0028](gesamt.md#REQ-PLN-0028)
- custom_components/thermotwin/installation_policy.py · [`consider`](../../../custom_components/thermotwin/installation_policy.py#L159) · [REQ-PLN-0028](gesamt.md#REQ-PLN-0028)
- custom_components/thermotwin/installation_policy.py · [`replace_models`](../../../custom_components/thermotwin/installation_policy.py#L60) · [REQ-PLN-0028](gesamt.md#REQ-PLN-0028)
- custom_components/thermotwin/installation_policy.py · [`rollback`](../../../custom_components/thermotwin/installation_policy.py#L241) · [REQ-PLN-0028](gesamt.md#REQ-PLN-0028)
- custom_components/thermotwin/installation_profile.py · [`candidates`](../../../custom_components/thermotwin/installation_profile.py#L81) · [REQ-PLN-0025](gesamt.md#REQ-PLN-0025)
- custom_components/thermotwin/installation_profile.py · [`merge_selected`](../../../custom_components/thermotwin/installation_profile.py#L186) · [REQ-PLN-0027](gesamt.md#REQ-PLN-0027)
- custom_components/thermotwin/installation_profile.py · [`prepare_sources`](../../../custom_components/thermotwin/installation_profile.py#L161) · [REQ-PLN-0025](gesamt.md#REQ-PLN-0025) · [REQ-PLN-0031](gesamt.md#REQ-PLN-0031) · [ADR-0009](gesamt.md#ADR-0009)
- custom_components/thermotwin/installation_profile.py · [`proposal`](../../../custom_components/thermotwin/installation_profile.py#L37) · [REQ-PLN-0025](gesamt.md#REQ-PLN-0025) · [REQ-PLN-0031](gesamt.md#REQ-PLN-0031) · [ADR-0009](gesamt.md#ADR-0009)
- custom_components/thermotwin/installation_store.py · [`_evidence`](../../../custom_components/thermotwin/installation_store.py#L41) · [REQ-PLN-0027](gesamt.md#REQ-PLN-0027)
- custom_components/thermotwin/installation_store.py · [`checkpoint`](../../../custom_components/thermotwin/installation_store.py#L193) · [REQ-PLN-0026](gesamt.md#REQ-PLN-0026)
- custom_components/thermotwin/installation_store.py · [`fit_zone`](../../../custom_components/thermotwin/installation_store.py#L242) · [REQ-PLN-0027](gesamt.md#REQ-PLN-0027)
- custom_components/thermotwin/installation_store.py · [`validate_archive`](../../../custom_components/thermotwin/installation_store.py#L141) · [REQ-PLN-0026](gesamt.md#REQ-PLN-0026)
- custom_components/thermotwin/learning_data.py · [`LearningManifest`](../../../custom_components/thermotwin/learning_data.py#L263) · [LRN-08](gesamt.md#LRN-08)
- custom_components/thermotwin/learning_evaluation.py · [`evaluate_candidate`](../../../custom_components/thermotwin/learning_evaluation.py#L349) · [LRN-04](gesamt.md#LRN-04) · [LRN-05](gesamt.md#LRN-05)
- custom_components/thermotwin/learning_evaluation.py · [`fit_candidate`](../../../custom_components/thermotwin/learning_evaluation.py#L188) · [LRN-01](gesamt.md#LRN-01) · [LRN-02](gesamt.md#LRN-02) · [NFR-02](gesamt.md#NFR-02)
- custom_components/thermotwin/learning_evaluation_fit.py · [`_bounded_optimize`](../../../custom_components/thermotwin/learning_evaluation_fit.py#L65) · [LRN-02](gesamt.md#LRN-02)
- custom_components/thermotwin/learning_evaluation_fit.py · [`_starting_points`](../../../custom_components/thermotwin/learning_evaluation_fit.py#L20) · [LRN-02](gesamt.md#LRN-02)
- custom_components/thermotwin/learning_evaluation_fit.py · [`fit_parameters`](../../../custom_components/thermotwin/learning_evaluation_fit.py#L101) · [LRN-01](gesamt.md#LRN-01) · [LRN-02](gesamt.md#LRN-02)
- custom_components/thermotwin/learning_evaluation_replay.py · [`assessment_windows`](../../../custom_components/thermotwin/learning_evaluation_replay.py#L172) · [LRN-04](gesamt.md#LRN-04) · [LRN-05](gesamt.md#LRN-05)
- custom_components/thermotwin/learning_registry.py · [`LearningRegistry.promote`](../../../custom_components/thermotwin/learning_registry.py#L390) · [REQ-OPS-0103](gesamt.md#REQ-OPS-0103) · [LRN-06](gesamt.md#LRN-06) · [REQ-PLN-0100](gesamt.md#REQ-PLN-0100) · [REQ-PLN-0101](gesamt.md#REQ-PLN-0101) · [REQ-PLN-0102](gesamt.md#REQ-PLN-0102)
- custom_components/thermotwin/learning_registry.py · [`LearningRegistry.reserve_fit`](../../../custom_components/thermotwin/learning_registry.py#L202) · [LRN-03](gesamt.md#LRN-03)
- custom_components/thermotwin/learning_registry.py · [`LearningRegistry.rollback`](../../../custom_components/thermotwin/learning_registry.py#L410) · [LRN-07](gesamt.md#LRN-07)
- custom_components/thermotwin/learning_registry_evidence.py · [`drift_failures`](../../../custom_components/thermotwin/learning_registry_evidence.py#L219) · [LRN-07](gesamt.md#LRN-07)
- custom_components/thermotwin/local_control.py · [`LocalControl.evaluate`](../../../custom_components/thermotwin/local_control.py#L248) · [SAFE-02](gesamt.md#SAFE-02) · [SAFE-03](gesamt.md#SAFE-03) · [SAFE-04](gesamt.md#SAFE-04) · [REQ-SAFE-0101](gesamt.md#REQ-SAFE-0101) · [SAFE-05](gesamt.md#SAFE-05)
- custom_components/thermotwin/local_control.py · [`LocalControl.instrument`](../../../custom_components/thermotwin/local_control.py#L204) · [HYD-01](gesamt.md#HYD-01)
- custom_components/thermotwin/local_control.py · [`LocalControl.probe_watchdog`](../../../custom_components/thermotwin/local_control.py#L295) · [SAFE-08](gesamt.md#SAFE-08) · [ADR-0008](gesamt.md#ADR-0008)
- custom_components/thermotwin/model_archive.py · [`ModelForecast`](../../../custom_components/thermotwin/model_archive.py#L20) · [EST-04](gesamt.md#EST-04) · [ADR-0003](gesamt.md#ADR-0003)
- custom_components/thermotwin/model_archive.py · [`calibrate_bands`](../../../custom_components/thermotwin/model_archive.py#L208) · [EST-05](gesamt.md#EST-05)
- custom_components/thermotwin/model_archive.py · [`forecast_metrics`](../../../custom_components/thermotwin/model_archive.py#L239) · [EST-06](gesamt.md#EST-06)
- custom_components/thermotwin/model_identification.py · [`compare_model_structure`](../../../custom_components/thermotwin/model_identification.py#L450) · [IDN-02](gesamt.md#IDN-02)
- custom_components/thermotwin/model_identification.py · [`fit_group_effects`](../../../custom_components/thermotwin/model_identification.py#L217) · [IDN-01](gesamt.md#IDN-01)
- custom_components/thermotwin/model_identification.py · [`operating_support`](../../../custom_components/thermotwin/model_identification.py#L411) · [IDN-05](gesamt.md#IDN-05)
- custom_components/thermotwin/model_identification.py · [`resolve_priors`](../../../custom_components/thermotwin/model_identification.py#L36) · [IDN-03](gesamt.md#IDN-03) · [DEF-01](gesamt.md#DEF-01)
- custom_components/thermotwin/model_identification.py · [`screen_thermal_scenarios`](../../../custom_components/thermotwin/model_identification.py#L437) · [IDN-05](gesamt.md#IDN-05)
- custom_components/thermotwin/model_identification.py · [`synthetic_identification_report`](../../../custom_components/thermotwin/model_identification.py#L513) · [IDN-05](gesamt.md#IDN-05)
- custom_components/thermotwin/model_identification.py · [`thermal_operating_range`](../../../custom_components/thermotwin/model_identification.py#L390) · [IDN-05](gesamt.md#IDN-05)
- custom_components/thermotwin/model_observer.py · [`ThermalObserver._diagnose`](../../../custom_components/thermotwin/model_observer.py#L274) · [IDN-04](gesamt.md#IDN-04)
- custom_components/thermotwin/model_observer.py · [`ThermalObserver._eligible_weather`](../../../custom_components/thermotwin/model_observer.py#L436) · [RUN-05](gesamt.md#RUN-05)
- custom_components/thermotwin/model_observer.py · [`ThermalObserver.update`](../../../custom_components/thermotwin/model_observer.py#L127) · [EST-01](gesamt.md#EST-01) · [EST-02](gesamt.md#EST-02) · [EST-03](gesamt.md#EST-03)
- custom_components/thermotwin/model_observer_replay.py · [`replay_observer`](../../../custom_components/thermotwin/model_observer_replay.py#L270) · [SET-03](gesamt.md#SET-03) · [ADR-0001](gesamt.md#ADR-0001)
- custom_components/thermotwin/model_trial.py · [`LearningTrial.check`](../../../custom_components/thermotwin/model_trial.py#L166) · [SET-05](gesamt.md#SET-05) · [SET-06](gesamt.md#SET-06)
- custom_components/thermotwin/model_trial.py · [`LearningTrial.start`](../../../custom_components/thermotwin/model_trial.py#L131) · [SET-05](gesamt.md#SET-05) · [SET-06](gesamt.md#SET-06)
- custom_components/thermotwin/observe_forecast.py · [`ForecastArchive._as_of`](../../../custom_components/thermotwin/observe_forecast.py#L160) · [REQ-PLN-0008](gesamt.md#REQ-PLN-0008)
- custom_components/thermotwin/observe_forecast.py · [`ForecastArchive._as_of_many`](../../../custom_components/thermotwin/observe_forecast.py#L149) · [REQ-PLN-0008](gesamt.md#REQ-PLN-0008)
- custom_components/thermotwin/observe_forecast.py · [`ForecastArchive.as_of`](../../../custom_components/thermotwin/observe_forecast.py#L141) · [HIS-07](gesamt.md#HIS-07)
- custom_components/thermotwin/observe_forecast.py · [`hourly_weather`](../../../custom_components/thermotwin/observe_forecast.py#L16) · [REQ-PLN-0008](gesamt.md#REQ-PLN-0008)
- custom_components/thermotwin/observe_live.py · [`LiveObserver._calculate_shadow_diagnostics`](../../../custom_components/thermotwin/observe_live.py#L454) · [REQ-PLN-0042](gesamt.md#REQ-PLN-0042)
- custom_components/thermotwin/observe_live.py · [`LiveObserver._check_recorder_storage`](../../../custom_components/thermotwin/observe_live.py#L361) · [REQ-DAT-0001](gesamt.md#REQ-DAT-0001) · [ADR-0002](gesamt.md#ADR-0002)
- custom_components/thermotwin/observe_live.py · [`LiveObserver._mapping`](../../../custom_components/thermotwin/observe_live.py#L208) · [REQ-PLN-0019](gesamt.md#REQ-PLN-0019)
- custom_components/thermotwin/observe_live.py · [`LiveObserver._open`](../../../custom_components/thermotwin/observe_live.py#L130) · [REQ-PLN-0018](gesamt.md#REQ-PLN-0018)
- custom_components/thermotwin/observe_live.py · [`LiveObserver._reconcile_room_forecasts`](../../../custom_components/thermotwin/observe_live.py#L331) · [REQ-DAT-0006](gesamt.md#REQ-DAT-0006) · [ADR-0003](gesamt.md#ADR-0003)
- custom_components/thermotwin/observe_live.py · [`LiveObserver._refresh_shadow_diagnostics`](../../../custom_components/thermotwin/observe_live.py#L421) · [REQ-PLN-0015](gesamt.md#REQ-PLN-0015)
- custom_components/thermotwin/observe_live.py · [`LiveObserver._renamed`](../../../custom_components/thermotwin/observe_live.py#L713) · [CFG-01](gesamt.md#CFG-01) · [REQ-SYS-0104](gesamt.md#REQ-SYS-0104)
- custom_components/thermotwin/observe_live.py · [`LiveObserver._room_forecast_hour`](../../../custom_components/thermotwin/observe_live.py#L560) · [REQ-PLN-0018](gesamt.md#REQ-PLN-0018) · [REQ-PLN-0028](gesamt.md#REQ-PLN-0028) · [REQ-PLN-0032](gesamt.md#REQ-PLN-0032) · [ADR-0009](gesamt.md#ADR-0009)
- custom_components/thermotwin/observe_live.py · [`LiveObserver._sample`](../../../custom_components/thermotwin/observe_live.py#L874) · [REQ-DAT-0002](gesamt.md#REQ-DAT-0002) · [REQ-PLN-0019](gesamt.md#REQ-PLN-0019) · [ADR-0002](gesamt.md#ADR-0002)
- custom_components/thermotwin/observe_live.py · [`LiveObserver._shadow_tick`](../../../custom_components/thermotwin/observe_live.py#L394) · [REQ-PLN-0042](gesamt.md#REQ-PLN-0042)
- custom_components/thermotwin/observe_live.py · [`LiveObserver._start_shadow_diagnostics`](../../../custom_components/thermotwin/observe_live.py#L385) · [REQ-PLN-0015](gesamt.md#REQ-PLN-0015)
- custom_components/thermotwin/observe_live.py · [`LiveObserver.async_bind`](../../../custom_components/thermotwin/observe_live.py#L263) · [REQ-DAT-0004](gesamt.md#REQ-DAT-0004) · [ADR-0002](gesamt.md#ADR-0002)
- custom_components/thermotwin/observe_live.py · [`LiveObserver.async_room_forecast`](../../../custom_components/thermotwin/observe_live.py#L599) · [REQ-PLN-0008](gesamt.md#REQ-PLN-0008) · [REQ-PLN-0009](gesamt.md#REQ-PLN-0009) · [REQ-PLN-0030](gesamt.md#REQ-PLN-0030) · [REQ-DAT-0005](gesamt.md#REQ-DAT-0005) · [ADR-0002](gesamt.md#ADR-0002)
- custom_components/thermotwin/observe_live.py · [`LiveObserver.async_start`](../../../custom_components/thermotwin/observe_live.py#L145) · [SET-03](gesamt.md#SET-03) · [ADR-0001](gesamt.md#ADR-0001)
- custom_components/thermotwin/observe_live.py · [`LiveObserver.async_stop`](../../../custom_components/thermotwin/observe_live.py#L1011) · [REQ-PLN-0009](gesamt.md#REQ-PLN-0009)
- custom_components/thermotwin/observe_live_buffer.py · [`LiveBuffer.append`](../../../custom_components/thermotwin/observe_live_buffer.py#L30) · [REQ-DAT-0002](gesamt.md#REQ-DAT-0002) · [ADR-0002](gesamt.md#ADR-0002)
- custom_components/thermotwin/observe_meter.py · [`MeterJournal`](../../../custom_components/thermotwin/observe_meter.py#L18) · [ENE-02](gesamt.md#ENE-02)
- custom_components/thermotwin/observe_quality.py · [`_analog_spans`](../../../custom_components/thermotwin/observe_quality.py#L424) · [REQ-PLN-0016](gesamt.md#REQ-PLN-0016)
- custom_components/thermotwin/observe_quality.py · [`_binary_spans`](../../../custom_components/thermotwin/observe_quality.py#L315) · [REQ-PLN-0017](gesamt.md#REQ-PLN-0017)
- custom_components/thermotwin/observe_quality.py · [`_collect_version`](../../../custom_components/thermotwin/observe_quality.py#L523) · [REQ-PLN-0019](gesamt.md#REQ-PLN-0019)
- custom_components/thermotwin/observe_quality.py · [`_freshness`](../../../custom_components/thermotwin/observe_quality.py#L744) · [REQ-DAT-0004](gesamt.md#REQ-DAT-0004) · [ADR-0002](gesamt.md#ADR-0002)
- custom_components/thermotwin/observe_quality.py · [`_normalize`](../../../custom_components/thermotwin/observe_quality.py#L128) · [REQ-PLN-0019](gesamt.md#REQ-PLN-0019)
- custom_components/thermotwin/observe_quality.py · [`_pipe_relevance`](../../../custom_components/thermotwin/observe_quality.py#L914) · [REQ-DAT-0004](gesamt.md#REQ-DAT-0004) · [ADR-0002](gesamt.md#ADR-0002)
- custom_components/thermotwin/observe_quality.py · [`build_quality_report`](../../../custom_components/thermotwin/observe_quality.py#L1198) · [DAT-02](gesamt.md#DAT-02) · [DAT-03](gesamt.md#DAT-03) · [HIS-03](gesamt.md#HIS-03)
- custom_components/thermotwin/observe_quality.py · [`fuse_temperatures`](../../../custom_components/thermotwin/observe_quality.py#L1002) · [DAT-04](gesamt.md#DAT-04)
- custom_components/thermotwin/observe_shadow_diagnostics.py · [`ShadowDiagnostics.signal_rows`](../../../custom_components/thermotwin/observe_shadow_diagnostics.py#L85) · [REQ-PLN-0015](gesamt.md#REQ-PLN-0015) · [REQ-PLN-0019](gesamt.md#REQ-PLN-0019)
- custom_components/thermotwin/observe_shadow_diagnostics.py · [`plan_rows`](../../../custom_components/thermotwin/observe_shadow_diagnostics.py#L221) · [REQ-PLN-0015](gesamt.md#REQ-PLN-0015)
- custom_components/thermotwin/observe_store.py · [`ObserveStore.append_events`](../../../custom_components/thermotwin/observe_store.py#L626) · [DAT-01](gesamt.md#DAT-01) · [REQ-DAT-0100](gesamt.md#REQ-DAT-0100) · [REQ-DAT-0101](gesamt.md#REQ-DAT-0101) · [REQ-DAT-0102](gesamt.md#REQ-DAT-0102) · [HIS-04](gesamt.md#HIS-04)
- custom_components/thermotwin/observe_store.py · [`ObserveStore.cold_retention`](../../../custom_components/thermotwin/observe_store.py#L404) · [REQ-PLN-0018](gesamt.md#REQ-PLN-0018)
- custom_components/thermotwin/observe_store.py · [`ObserveStore.cold_samples`](../../../custom_components/thermotwin/observe_store.py#L385) · [REQ-PLN-0018](gesamt.md#REQ-PLN-0018)
- custom_components/thermotwin/observe_store.py · [`ObserveStore.comfort_state`](../../../custom_components/thermotwin/observe_store.py#L345) · [REQ-PLN-0023](gesamt.md#REQ-PLN-0023)
- custom_components/thermotwin/observe_store.py · [`ObserveStore.initialize_room_forecasts`](../../../custom_components/thermotwin/observe_store.py#L312) · [REQ-PLN-0018](gesamt.md#REQ-PLN-0018) · [EST-04](gesamt.md#EST-04) · [ADR-0003](gesamt.md#ADR-0003)
- custom_components/thermotwin/observe_store.py · [`ObserveStore.prune`](../../../custom_components/thermotwin/observe_store.py#L503) · [REQ-PLN-0018](gesamt.md#REQ-PLN-0018)
- custom_components/thermotwin/observe_store.py · [`ObserveStore.put_room_forecast_profile`](../../../custom_components/thermotwin/observe_store.py#L361) · [REQ-PLN-0018](gesamt.md#REQ-PLN-0018) · [REQ-PLN-0022](gesamt.md#REQ-PLN-0022)
- custom_components/thermotwin/observe_store.py · [`ObserveStore.raw_event`](../../../custom_components/thermotwin/observe_store.py#L764) · [HIS-05](gesamt.md#HIS-05)
- custom_components/thermotwin/observe_store.py · [`ObserveStore.record_block`](../../../custom_components/thermotwin/observe_store.py#L803) · [DAT-01](gesamt.md#DAT-01) · [REQ-DAT-0100](gesamt.md#REQ-DAT-0100) · [REQ-DAT-0101](gesamt.md#REQ-DAT-0101) · [REQ-DAT-0102](gesamt.md#REQ-DAT-0102) · [HIS-04](gesamt.md#HIS-04)
- custom_components/thermotwin/observe_store.py · [`ObserveStore.record_inventory`](../../../custom_components/thermotwin/observe_store.py#L792) · [HIS-01](gesamt.md#HIS-01) · [HIS-02](gesamt.md#HIS-02)
- custom_components/thermotwin/observe_store.py · [`ObserveStore.report_inputs`](../../../custom_components/thermotwin/observe_store.py#L906) · [HIS-06](gesamt.md#HIS-06)
- custom_components/thermotwin/observe_store.py · [`ObserveStore.room_forecast_rows`](../../../custom_components/thermotwin/observe_store.py#L442) · [REQ-DAT-0006](gesamt.md#REQ-DAT-0006) · [ADR-0003](gesamt.md#ADR-0003)
- custom_components/thermotwin/observe_store.py · [`ObserveStore.save_cold_samples`](../../../custom_components/thermotwin/observe_store.py#L412) · [REQ-PLN-0018](gesamt.md#REQ-PLN-0018)
- custom_components/thermotwin/observe_store.py · [`ObserveStore.save_comfort`](../../../custom_components/thermotwin/observe_store.py#L350) · [REQ-PLN-0023](gesamt.md#REQ-PLN-0023)
- custom_components/thermotwin/observe_store.py · [`ObserveStore.save_night_caps`](../../../custom_components/thermotwin/observe_store.py#L341) · [REQ-PLN-0042](gesamt.md#REQ-PLN-0042)
- custom_components/thermotwin/observe_store.py · [`ObserveStore.save_room_forecast_tick`](../../../custom_components/thermotwin/observe_store.py#L471) · [REQ-PLN-0001](gesamt.md#REQ-PLN-0001) · [REQ-PLN-0003](gesamt.md#REQ-PLN-0003) · [REQ-DAT-0006](gesamt.md#REQ-DAT-0006) · [EST-04](gesamt.md#EST-04) · [ADR-0003](gesamt.md#ADR-0003)
- custom_components/thermotwin/panel.py · [`HeatingPanel.async_register`](../../../custom_components/thermotwin/panel.py#L40) · [REQ-OPS-0001](gesamt.md#REQ-OPS-0001) · [ADR-0005](gesamt.md#ADR-0005)
- custom_components/thermotwin/panel.py · [`HeatingPanel.detach`](../../../custom_components/thermotwin/panel.py#L84) · [REQ-SAFE-0001](gesamt.md#REQ-SAFE-0001) · [ADR-0001](gesamt.md#ADR-0001) · [ADR-0010](gesamt.md#ADR-0010)
- custom_components/thermotwin/panel.py · [`HeatingPanel.retain_route`](../../../custom_components/thermotwin/panel.py#L73) · [REQ-SAFE-0001](gesamt.md#REQ-SAFE-0001) · [ADR-0001](gesamt.md#ADR-0001) · [ADR-0010](gesamt.md#ADR-0010)
- custom_components/thermotwin/panel.py · [`handle_message`](../../../custom_components/thermotwin/panel.py#L151) · [REQ-SAFE-0001](gesamt.md#REQ-SAFE-0001) · [REQ-PLN-0024](gesamt.md#REQ-PLN-0024) · [REQ-PLN-0025](gesamt.md#REQ-PLN-0025) · [REQ-PLN-0036](gesamt.md#REQ-PLN-0036) · [ADR-0001](gesamt.md#ADR-0001) · [ADR-0010](gesamt.md#ADR-0010)
- custom_components/thermotwin/pilot_adapter.py · [`PilotAdapter._advance`](../../../custom_components/thermotwin/pilot_adapter.py#L537) · [REQ-PLN-0037](gesamt.md#REQ-PLN-0037) · [ADR-0010](gesamt.md#ADR-0010)
- custom_components/thermotwin/pilot_adapter.py · [`PilotAdapter._checks`](../../../custom_components/thermotwin/pilot_adapter.py#L315) · [REQ-PLN-0037](gesamt.md#REQ-PLN-0037) · [ADR-0010](gesamt.md#ADR-0010)
- custom_components/thermotwin/pilot_adapter.py · [`PilotAdapter._dispatch`](../../../custom_components/thermotwin/pilot_adapter.py#L481) · [REQ-PLN-0037](gesamt.md#REQ-PLN-0037) · [ADR-0010](gesamt.md#ADR-0010)
- custom_components/thermotwin/pilot_adapter.py · [`PilotAdapter._pump_pause`](../../../custom_components/thermotwin/pilot_adapter.py#L272) · [REQ-PLN-0037](gesamt.md#REQ-PLN-0037) · [ADR-0010](gesamt.md#ADR-0010)
- custom_components/thermotwin/pilot_adapter.py · [`PilotAdapter._state`](../../../custom_components/thermotwin/pilot_adapter.py#L236) · [REQ-PLN-0037](gesamt.md#REQ-PLN-0037) · [ADR-0010](gesamt.md#ADR-0010)
- custom_components/thermotwin/pilot_adapter.py · [`PilotAdapter._stop_output`](../../../custom_components/thermotwin/pilot_adapter.py#L581) · [REQ-PLN-0038](gesamt.md#REQ-PLN-0038) · [ADR-0010](gesamt.md#ADR-0010)
- custom_components/thermotwin/pilot_adapter.py · [`PilotAdapter._stopping`](../../../custom_components/thermotwin/pilot_adapter.py#L589) · [REQ-PLN-0038](gesamt.md#REQ-PLN-0038) · [ADR-0010](gesamt.md#ADR-0010)
- custom_components/thermotwin/pilot_adapter.py · [`PilotAdapter._temperature`](../../../custom_components/thermotwin/pilot_adapter.py#L304) · [REQ-PLN-0037](gesamt.md#REQ-PLN-0037) · [ADR-0010](gesamt.md#ADR-0010)
- custom_components/thermotwin/pilot_adapter.py · [`PilotAdapter.async_arm`](../../../custom_components/thermotwin/pilot_adapter.py#L338) · [REQ-PLN-0036](gesamt.md#REQ-PLN-0036) · [ADR-0010](gesamt.md#ADR-0010)
- custom_components/thermotwin/pilot_adapter.py · [`PilotAdapter.async_recover`](../../../custom_components/thermotwin/pilot_adapter.py#L655) · [REQ-PLN-0039](gesamt.md#REQ-PLN-0039) · [ADR-0010](gesamt.md#ADR-0010)
- custom_components/thermotwin/pilot_adapter.py · [`PilotAdapter.async_stop`](../../../custom_components/thermotwin/pilot_adapter.py#L648) · [REQ-PLN-0038](gesamt.md#REQ-PLN-0038) · [ADR-0010](gesamt.md#ADR-0010)
- custom_components/thermotwin/pilot_adapter.py · [`PilotAdapter.contact_closed`](../../../custom_components/thermotwin/pilot_adapter.py#L260) · [REQ-PLN-0037](gesamt.md#REQ-PLN-0037) · [ADR-0010](gesamt.md#ADR-0010)
- custom_components/thermotwin/pilot_adapter.py · [`PilotAdapter.service_called`](../../../custom_components/thermotwin/pilot_adapter.py#L433) · [REQ-PLN-0038](gesamt.md#REQ-PLN-0038) · [ADR-0010](gesamt.md#ADR-0010)
- custom_components/thermotwin/pilot_adapter.py · [`PilotAdapter.state_changed`](../../../custom_components/thermotwin/pilot_adapter.py#L353) · [REQ-PLN-0036](gesamt.md#REQ-PLN-0036) · [ADR-0010](gesamt.md#ADR-0010)
- custom_components/thermotwin/pilot_live.py · [`Pilot._clear`](../../../custom_components/thermotwin/pilot_live.py#L214) · [REQ-PLN-0039](gesamt.md#REQ-PLN-0039) · [ADR-0010](gesamt.md#ADR-0010)
- custom_components/thermotwin/pilot_live.py · [`Pilot._eligible`](../../../custom_components/thermotwin/pilot_live.py#L127) · [REQ-PLN-0037](gesamt.md#REQ-PLN-0037) · [ADR-0010](gesamt.md#ADR-0010)
- custom_components/thermotwin/pilot_live.py · [`Pilot._minutes`](../../../custom_components/thermotwin/pilot_live.py#L140) · [REQ-PLN-0036](gesamt.md#REQ-PLN-0036) · [ADR-0010](gesamt.md#ADR-0010)
- custom_components/thermotwin/pilot_live.py · [`Pilot._state`](../../../custom_components/thermotwin/pilot_live.py#L249) · [REQ-PLN-0037](gesamt.md#REQ-PLN-0037) · [ADR-0010](gesamt.md#ADR-0010)
- custom_components/thermotwin/pilot_live.py · [`Pilot.arm`](../../../custom_components/thermotwin/pilot_live.py#L175) · [REQ-PLN-0036](gesamt.md#REQ-PLN-0036) · [ADR-0010](gesamt.md#ADR-0010)
- custom_components/thermotwin/pilot_live.py · [`Pilot.qualified`](../../../custom_components/thermotwin/pilot_live.py#L157) · [REQ-PLN-0036](gesamt.md#REQ-PLN-0036) · [REQ-PLN-0037](gesamt.md#REQ-PLN-0037) · [ADR-0010](gesamt.md#ADR-0010)
- custom_components/thermotwin/pilot_live.py · [`Pilot.retire`](../../../custom_components/thermotwin/pilot_live.py#L275) · [REQ-PLN-0039](gesamt.md#REQ-PLN-0039) · [ADR-0010](gesamt.md#ADR-0010)
- custom_components/thermotwin/pilot_live.py · [`Pilot.stop`](../../../custom_components/thermotwin/pilot_live.py#L269) · [REQ-PLN-0038](gesamt.md#REQ-PLN-0038) · [ADR-0010](gesamt.md#ADR-0010)
- custom_components/thermotwin/pilot_live.py · [`Pilot.tick`](../../../custom_components/thermotwin/pilot_live.py#L222) · [REQ-PLN-0039](gesamt.md#REQ-PLN-0039) · [ADR-0010](gesamt.md#ADR-0010)
- custom_components/thermotwin/pilot_live.py · [`_marker`](../../../custom_components/thermotwin/pilot_live.py#L24) · [REQ-PLN-0039](gesamt.md#REQ-PLN-0039) · [ADR-0010](gesamt.md#ADR-0010)
- custom_components/thermotwin/pilot_live.py · [`_model`](../../../custom_components/thermotwin/pilot_live.py#L64) · [REQ-PLN-0036](gesamt.md#REQ-PLN-0036) · [ADR-0010](gesamt.md#ADR-0010)
- custom_components/thermotwin/pilot_live.py · [`_unfinished`](../../../custom_components/thermotwin/pilot_live.py#L40) · [REQ-PLN-0039](gesamt.md#REQ-PLN-0039) · [ADR-0010](gesamt.md#ADR-0010)
- custom_components/thermotwin/pilot_live.py · [`request`](../../../custom_components/thermotwin/pilot_live.py#L331) · [REQ-PLN-0036](gesamt.md#REQ-PLN-0036) · [ADR-0010](gesamt.md#ADR-0010)
- custom_components/thermotwin/pilot_live.py · [`setup`](../../../custom_components/thermotwin/pilot_live.py#L306) · [REQ-PLN-0035](gesamt.md#REQ-PLN-0035) · [REQ-PLN-0039](gesamt.md#REQ-PLN-0039) · [ADR-0010](gesamt.md#ADR-0010)
- custom_components/thermotwin/pilot_site.py · [`Commissioning.current`](../../../custom_components/thermotwin/pilot_site.py#L99) · [REQ-PLN-0035](gesamt.md#REQ-PLN-0035) · [ADR-0010](gesamt.md#ADR-0010)
- custom_components/thermotwin/pilot_site.py · [`_build`](../../../custom_components/thermotwin/pilot_site.py#L105) · [REQ-PLN-0035](gesamt.md#REQ-PLN-0035) · [ADR-0010](gesamt.md#ADR-0010)
- custom_components/thermotwin/pilot_site.py · [`commission`](../../../custom_components/thermotwin/pilot_site.py#L153) · [REQ-PLN-0035](gesamt.md#REQ-PLN-0035) · [ADR-0010](gesamt.md#ADR-0010)
- custom_components/thermotwin/pilot_site.py · [`read_file`](../../../custom_components/thermotwin/pilot_site.py#L48) · [REQ-PLN-0035](gesamt.md#REQ-PLN-0035) · [ADR-0010](gesamt.md#ADR-0010)
- custom_components/thermotwin/pilot_site.py · [`template`](../../../custom_components/thermotwin/pilot_site.py#L58) · [REQ-PLN-0035](gesamt.md#REQ-PLN-0035) · [ADR-0010](gesamt.md#ADR-0010)
- custom_components/thermotwin/planner.py · [`plan_heat`](../../../custom_components/thermotwin/planner.py#L261) · [PWM-02](gesamt.md#PWM-02) · [PWM-04](gesamt.md#PWM-04) · [PMP-03](gesamt.md#PMP-03) · [PMP-05](gesamt.md#PMP-05) · [MPC-01](gesamt.md#MPC-01) · [MPC-08](gesamt.md#MPC-08) · [OPT-01](gesamt.md#OPT-01) · [OPT-02](gesamt.md#OPT-02) · [OPT-05](gesamt.md#OPT-05) · [OPT-06](gesamt.md#OPT-06)
- custom_components/thermotwin/planner_anticipation.py · [`choose_anticipation`](../../../custom_components/thermotwin/planner_anticipation.py#L57) · [ANT-05](gesamt.md#ANT-05)
- custom_components/thermotwin/planner_objective.py · [`comfort_score`](../../../custom_components/thermotwin/planner_objective.py#L114) · [SCH-05](gesamt.md#SCH-05) · [COM-02](gesamt.md#COM-02) · [MPC-03](gesamt.md#MPC-03) · [MPC-04](gesamt.md#MPC-04) · [MPC-05](gesamt.md#MPC-05)
- custom_components/thermotwin/planner_objective.py · [`evaluate`](../../../custom_components/thermotwin/planner_objective.py#L227) · [MPC-03](gesamt.md#MPC-03) · [MPC-04](gesamt.md#MPC-04)
- custom_components/thermotwin/planner_objective.py · [`outlook`](../../../custom_components/thermotwin/planner_objective.py#L289) · [UI-04](gesamt.md#UI-04) · [EST-07](gesamt.md#EST-07)
- custom_components/thermotwin/planner_objective.py · [`storage`](../../../custom_components/thermotwin/planner_objective.py#L188) · [COM-05](gesamt.md#COM-05) · [MPC-06](gesamt.md#MPC-06)
- custom_components/thermotwin/planner_objective.py · [`unresolved_afterheat`](../../../custom_components/thermotwin/planner_objective.py#L81) · [COM-03](gesamt.md#COM-03) · [MPC-07](gesamt.md#MPC-07)
- custom_components/thermotwin/planner_objective.py · [`upper_violations`](../../../custom_components/thermotwin/planner_objective.py#L21) · [COM-03](gesamt.md#COM-03) · [MPC-07](gesamt.md#MPC-07)
- custom_components/thermotwin/planner_physics.py · [`replay`](../../../custom_components/thermotwin/planner_physics.py#L168) · [OPT-03](gesamt.md#OPT-03)
- custom_components/thermotwin/planner_physics.py · [`simulate`](../../../custom_components/thermotwin/planner_physics.py#L319) · [PWM-03](gesamt.md#PWM-03) · [HYD-03](gesamt.md#HYD-03) · [OPT-03](gesamt.md#OPT-03)
- custom_components/thermotwin/planner_service.py · [`PlanningService.change`](../../../custom_components/thermotwin/planner_service.py#L76) · [DEF-06](gesamt.md#DEF-06)
- custom_components/thermotwin/planner_service.py · [`PlanningService.import_events`](../../../custom_components/thermotwin/planner_service.py#L92) · [REQ-OPS-0101](gesamt.md#REQ-OPS-0101)
- custom_components/thermotwin/planner_service.py · [`PlanningService.schedule`](../../../custom_components/thermotwin/planner_service.py#L180) · [MPC-02](gesamt.md#MPC-02)
- custom_components/thermotwin/planner_timeline.py · [`Timeline._without_openings`](../../../custom_components/thermotwin/planner_timeline.py#L135) · [REQ-COM-0104](gesamt.md#REQ-COM-0104)
- custom_components/thermotwin/planner_types.py · [`PlannerInput`](../../../custom_components/thermotwin/planner_types.py#L40) · [MPC-01](gesamt.md#MPC-01) · [MPC-08](gesamt.md#MPC-08)
- custom_components/thermotwin/planner_types.py · [`PlannerResult`](../../../custom_components/thermotwin/planner_types.py#L70) · [API-02](gesamt.md#API-02) · [API-03](gesamt.md#API-03)
- custom_components/thermotwin/planner_ventilation.py · [`ventilation_inputs`](../../../custom_components/thermotwin/planner_ventilation.py#L11) · [REQ-COM-0103](gesamt.md#REQ-COM-0103) · [REQ-COM-0104](gesamt.md#REQ-COM-0104) · [ANT-06](gesamt.md#ANT-06)
- custom_components/thermotwin/planning_api.py · [`PlanningView`](../../../custom_components/thermotwin/planning_api.py#L117) · [API-01](gesamt.md#API-01)
- custom_components/thermotwin/planning_api.py · [`PlanningView.handle`](../../../custom_components/thermotwin/planning_api.py#L127) · [REQ-OPS-0100](gesamt.md#REQ-OPS-0100) · [REQ-OPS-0102](gesamt.md#REQ-OPS-0102)
- custom_components/thermotwin/planning_api.py · [`training_job`](../../../custom_components/thermotwin/planning_api.py#L23) · [REQ-OPS-0103](gesamt.md#REQ-OPS-0103) · [REQ-OPS-0106](gesamt.md#REQ-OPS-0106)
- custom_components/thermotwin/planning_configuration.py · [`import_configuration`](../../../custom_components/thermotwin/planning_configuration.py#L197) · [PAR-01](gesamt.md#PAR-01)
- custom_components/thermotwin/planning_state.py · [`PlanningState.ingest`](../../../custom_components/thermotwin/planning_state.py#L68) · [NFR-04](gesamt.md#NFR-04)
- custom_components/thermotwin/profiles.py · [`Circuit`](../../../custom_components/thermotwin/profiles.py#L93) · [SYS-05](gesamt.md#SYS-05) · [CFG-03](gesamt.md#CFG-03)
- custom_components/thermotwin/profiles.py · [`Parameter`](../../../custom_components/thermotwin/profiles.py#L10) · [CFG-04](gesamt.md#CFG-04)
- custom_components/thermotwin/profiles.py · [`PipeSegment`](../../../custom_components/thermotwin/profiles.py#L87) · [SYS-05](gesamt.md#SYS-05)
- custom_components/thermotwin/profiles.py · [`Profile`](../../../custom_components/thermotwin/profiles.py#L124) · [SYS-01](gesamt.md#SYS-01) · [REQ-SYS-0100](gesamt.md#REQ-SYS-0100) · [SYS-02](gesamt.md#SYS-02) · [SYS-03](gesamt.md#SYS-03)
- custom_components/thermotwin/profiles.py · [`Profile.from_dict`](../../../custom_components/thermotwin/profiles.py#L140) · [REQ-SYS-0101](gesamt.md#REQ-SYS-0101) · [REQ-SYS-0107](gesamt.md#REQ-SYS-0107)
- custom_components/thermotwin/profiles.py · [`Profile.to_dict`](../../../custom_components/thermotwin/profiles.py#L136) · [REQ-SYS-0101](gesamt.md#REQ-SYS-0101)
- custom_components/thermotwin/profiles.py · [`Profile.validate`](../../../custom_components/thermotwin/profiles.py#L156) · [REQ-SYS-0105](gesamt.md#REQ-SYS-0105) · [REQ-SYS-0106](gesamt.md#REQ-SYS-0106) · [REQ-SYS-0107](gesamt.md#REQ-SYS-0107)
- custom_components/thermotwin/profiles.py · [`Pump`](../../../custom_components/thermotwin/profiles.py#L115) · [SYS-01](gesamt.md#SYS-01) · [REQ-SYS-0100](gesamt.md#REQ-SYS-0100) · [SYS-02](gesamt.md#SYS-02) · [SYS-03](gesamt.md#SYS-03)
- custom_components/thermotwin/profiles.py · [`Sensor`](../../../custom_components/thermotwin/profiles.py#L72) · [CFG-03](gesamt.md#CFG-03)
- custom_components/thermotwin/profiles.py · [`ValveGroup`](../../../custom_components/thermotwin/profiles.py#L105) · [CFG-02](gesamt.md#CFG-02)
- custom_components/thermotwin/profiles.py · [`Zone`](../../../custom_components/thermotwin/profiles.py#L45) · [CFG-05](gesamt.md#CFG-05)
- custom_components/thermotwin/profiles.py · [`synthetic_profile`](../../../custom_components/thermotwin/profiles.py#L308) · [SET-02](gesamt.md#SET-02)
- custom_components/thermotwin/project_backup.py · [`_validate_migration`](../../../custom_components/thermotwin/project_backup.py#L106) · [REQ-PLN-0018](gesamt.md#REQ-PLN-0018)
- custom_components/thermotwin/project_backup.py · [`_validate_observe_data`](../../../custom_components/thermotwin/project_backup.py#L217) · [REQ-PLN-0018](gesamt.md#REQ-PLN-0018) · [REQ-PLN-0023](gesamt.md#REQ-PLN-0023) · [NFR-05](gesamt.md#NFR-05)
- custom_components/thermotwin/project_backup.py · [`_validate_observe_profile`](../../../custom_components/thermotwin/project_backup.py#L185) · [REQ-PLN-0019](gesamt.md#REQ-PLN-0019)
- custom_components/thermotwin/project_backup.py · [`_validate_presence_binding`](../../../custom_components/thermotwin/project_backup.py#L131) · [REQ-PLN-0019](gesamt.md#REQ-PLN-0019)
- custom_components/thermotwin/project_backup.py · [`_validated_observe_bindings`](../../../custom_components/thermotwin/project_backup.py#L142) · [REQ-PLN-0019](gesamt.md#REQ-PLN-0019)
- custom_components/thermotwin/project_backup.py · [`backup`](../../../custom_components/thermotwin/project_backup.py#L277) · [NFR-05](gesamt.md#NFR-05)
- custom_components/thermotwin/project_backup.py · [`restore`](../../../custom_components/thermotwin/project_backup.py#L378) · [NFR-05](gesamt.md#NFR-05)
- custom_components/thermotwin/project_data.py · [`ProjectData.acquire`](../../../custom_components/thermotwin/project_data.py#L140) · [NFR-05](gesamt.md#NFR-05)
- custom_components/thermotwin/project_data.py · [`ProjectData.delete`](../../../custom_components/thermotwin/project_data.py#L287) · [NFR-04](gesamt.md#NFR-04)
- custom_components/thermotwin/project_data.py · [`ProjectData.require_observe_candidate`](../../../custom_components/thermotwin/project_data.py#L218) · [NFR-05](gesamt.md#NFR-05)
- custom_components/thermotwin/project_data.py · [`Retention`](../../../custom_components/thermotwin/project_data.py#L51) · [NFR-03](gesamt.md#NFR-03)
- custom_components/thermotwin/project_data.py · [`project_job`](../../../custom_components/thermotwin/project_data.py#L33) · [NFR-02](gesamt.md#NFR-02)
- custom_components/thermotwin/project_maintenance.py · [`diagnostics`](../../../custom_components/thermotwin/project_maintenance.py#L60) · [NFR-04](gesamt.md#NFR-04)
- custom_components/thermotwin/project_maintenance.py · [`maintain`](../../../custom_components/thermotwin/project_maintenance.py#L48) · [NFR-03](gesamt.md#NFR-03)
- custom_components/thermotwin/recorder_history.py · [`RecorderHistory._target`](../../../custom_components/thermotwin/recorder_history.py#L126) · [REQ-PLN-0019](gesamt.md#REQ-PLN-0019)
- custom_components/thermotwin/recorder_history.py · [`RecorderHistory.async_probe`](../../../custom_components/thermotwin/recorder_history.py#L202) · [REQ-DAT-0001](gesamt.md#REQ-DAT-0001) · [ADR-0002](gesamt.md#ADR-0002)
- custom_components/thermotwin/recorder_history.py · [`RecorderHistory.async_read`](../../../custom_components/thermotwin/recorder_history.py#L252) · [REQ-DAT-0005](gesamt.md#REQ-DAT-0005) · [ADR-0002](gesamt.md#ADR-0002)
- custom_components/thermotwin/recorder_history.py · [`RecorderHistory.async_read_settlement`](../../../custom_components/thermotwin/recorder_history.py#L347) · [REQ-DAT-0006](gesamt.md#REQ-DAT-0006) · [ADR-0003](gesamt.md#ADR-0003)
- custom_components/thermotwin/recorder_history.py · [`_prepend_cached_events`](../../../custom_components/thermotwin/recorder_history.py#L533) · [REQ-DAT-0005](gesamt.md#REQ-DAT-0005) · [ADR-0002](gesamt.md#ADR-0002)
- custom_components/thermotwin/recorder_history.py · [`_read_events`](../../../custom_components/thermotwin/recorder_history.py#L489) · [REQ-PLN-0019](gesamt.md#REQ-PLN-0019)
- custom_components/thermotwin/recorder_history.py · [`_read_predecessors`](../../../custom_components/thermotwin/recorder_history.py#L584) · [REQ-PLN-0019](gesamt.md#REQ-PLN-0019)
- custom_components/thermotwin/recorder_merge.py · [`_closed_raw_outages`](../../../custom_components/thermotwin/recorder_merge.py#L106) · [REQ-PLN-0014](gesamt.md#REQ-PLN-0014)
- custom_components/thermotwin/recorder_merge.py · [`_journal_spans`](../../../custom_components/thermotwin/recorder_merge.py#L195) · [REQ-PLN-0019](gesamt.md#REQ-PLN-0019)
- custom_components/thermotwin/recorder_merge.py · [`_raw_spans`](../../../custom_components/thermotwin/recorder_merge.py#L50) · [REQ-PLN-0016](gesamt.md#REQ-PLN-0016) · [REQ-PLN-0019](gesamt.md#REQ-PLN-0019)
- custom_components/thermotwin/recorder_merge.py · [`_shadow_return_value`](../../../custom_components/thermotwin/recorder_merge.py#L92) · [REQ-PLN-0014](gesamt.md#REQ-PLN-0014)
- custom_components/thermotwin/recorder_merge.py · [`merge`](../../../custom_components/thermotwin/recorder_merge.py#L236) · [REQ-DAT-0003](gesamt.md#REQ-DAT-0003) · [REQ-PLN-0014](gesamt.md#REQ-PLN-0014) · [ADR-0002](gesamt.md#ADR-0002) · [ADR-0003](gesamt.md#ADR-0003)
- custom_components/thermotwin/room_adaptive.py · [`_due`](../../../custom_components/thermotwin/room_adaptive.py#L439) · [REQ-PLN-0042](gesamt.md#REQ-PLN-0042)
- custom_components/thermotwin/room_adaptive.py · [`_night_windows`](../../../custom_components/thermotwin/room_adaptive.py#L81) · [REQ-PLN-0042](gesamt.md#REQ-PLN-0042)
- custom_components/thermotwin/room_adaptive.py · [`_preheat`](../../../custom_components/thermotwin/room_adaptive.py#L156) · [REQ-PLN-0042](gesamt.md#REQ-PLN-0042)
- custom_components/thermotwin/room_adaptive.py · [`calculate`](../../../custom_components/thermotwin/room_adaptive.py#L514) · [REQ-PLN-0042](gesamt.md#REQ-PLN-0042)
- custom_components/thermotwin/room_adaptive.py · [`prepare`](../../../custom_components/thermotwin/room_adaptive.py#L359) · [REQ-PLN-0042](gesamt.md#REQ-PLN-0042)
- custom_components/thermotwin/room_adaptive.py · [`staged`](../../../custom_components/thermotwin/room_adaptive.py#L477) · [REQ-PLN-0042](gesamt.md#REQ-PLN-0042)
- custom_components/thermotwin/room_adaptive.py · [`validate_preview`](../../../custom_components/thermotwin/room_adaptive.py#L21) · [REQ-PLN-0042](gesamt.md#REQ-PLN-0042)
- custom_components/thermotwin/room_air_advice.py · [`recommend`](../../../custom_components/thermotwin/room_air_advice.py#L40) · [REQ-PLN-0041](gesamt.md#REQ-PLN-0041) · [ADR-0003](gesamt.md#ADR-0003)
- custom_components/thermotwin/room_air_advice.py · [`sensors`](../../../custom_components/thermotwin/room_air_advice.py#L124) · [REQ-PLN-0041](gesamt.md#REQ-PLN-0041) · [ADR-0003](gesamt.md#ADR-0003)
- custom_components/thermotwin/room_air_balance.py · [`identify`](../../../custom_components/thermotwin/room_air_balance.py#L28) · [REQ-PLN-0041](gesamt.md#REQ-PLN-0041) · [ADR-0003](gesamt.md#ADR-0003)
- custom_components/thermotwin/room_air_balance.py · [`opening`](../../../custom_components/thermotwin/room_air_balance.py#L51) · [REQ-PLN-0041](gesamt.md#REQ-PLN-0041) · [ADR-0003](gesamt.md#ADR-0003)
- custom_components/thermotwin/room_air_balance.py · [`project`](../../../custom_components/thermotwin/room_air_balance.py#L18) · [REQ-PLN-0041](gesamt.md#REQ-PLN-0041) · [ADR-0003](gesamt.md#ADR-0003)
- custom_components/thermotwin/room_air_exchange.py · [`learn`](../../../custom_components/thermotwin/room_air_exchange.py#L177) · [REQ-PLN-0041](gesamt.md#REQ-PLN-0041) · [ADR-0003](gesamt.md#ADR-0003)
- custom_components/thermotwin/room_air_exchange.py · [`predict`](../../../custom_components/thermotwin/room_air_exchange.py#L238) · [REQ-PLN-0041](gesamt.md#REQ-PLN-0041) · [ADR-0003](gesamt.md#ADR-0003)
- custom_components/thermotwin/room_air_recovery.py · [`learn`](../../../custom_components/thermotwin/room_air_recovery.py#L26) · [REQ-PLN-0041](gesamt.md#REQ-PLN-0041) · [ADR-0003](gesamt.md#ADR-0003)
- custom_components/thermotwin/room_air_wind.py · [`speed`](../../../custom_components/thermotwin/room_air_wind.py#L8) · [REQ-PLN-0041](gesamt.md#REQ-PLN-0041) · [ADR-0003](gesamt.md#ADR-0003)
- custom_components/thermotwin/room_airing.py · [`_elapsed`](../../../custom_components/thermotwin/room_airing.py#L60) · [REQ-PLN-0020](gesamt.md#REQ-PLN-0020)
- custom_components/thermotwin/room_airing.py · [`_episode`](../../../custom_components/thermotwin/room_airing.py#L21) · [REQ-PLN-0020](gesamt.md#REQ-PLN-0020)
- custom_components/thermotwin/room_airing.py · [`_observed`](../../../custom_components/thermotwin/room_airing.py#L17) · [REQ-PLN-0020](gesamt.md#REQ-PLN-0020)
- custom_components/thermotwin/room_airing.py · [`_overlap`](../../../custom_components/thermotwin/room_airing.py#L39) · [REQ-PLN-0020](gesamt.md#REQ-PLN-0020)
- custom_components/thermotwin/room_airing.py · [`_temperature`](../../../custom_components/thermotwin/room_airing.py#L56) · [REQ-PLN-0020](gesamt.md#REQ-PLN-0020)
- custom_components/thermotwin/room_airing.py · [`adjustment`](../../../custom_components/thermotwin/room_airing.py#L113) · [REQ-PLN-0020](gesamt.md#REQ-PLN-0020) · [REQ-PLN-0021](gesamt.md#REQ-PLN-0021)
- custom_components/thermotwin/room_airing.py · [`observe`](../../../custom_components/thermotwin/room_airing.py#L74) · [REQ-PLN-0020](gesamt.md#REQ-PLN-0020) · [REQ-PLN-0021](gesamt.md#REQ-PLN-0021)
- custom_components/thermotwin/room_airing.py · [`replaced_heat`](../../../custom_components/thermotwin/room_airing.py#L148) · [REQ-PLN-0020](gesamt.md#REQ-PLN-0020)
- custom_components/thermotwin/room_airing.py · [`scenarios`](../../../custom_components/thermotwin/room_airing.py#L156) · [REQ-PLN-0020](gesamt.md#REQ-PLN-0020)
- custom_components/thermotwin/room_balance.py · [`project`](../../../custom_components/thermotwin/room_balance.py#L111) · [REQ-PLN-0041](gesamt.md#REQ-PLN-0041) · [ADR-0003](gesamt.md#ADR-0003)
- custom_components/thermotwin/room_balance.py · [`step`](../../../custom_components/thermotwin/room_balance.py#L35) · [REQ-PLN-0041](gesamt.md#REQ-PLN-0041) · [ADR-0003](gesamt.md#ADR-0003)
- custom_components/thermotwin/room_balance.py · [`supply_history`](../../../custom_components/thermotwin/room_balance.py#L78) · [REQ-PLN-0041](gesamt.md#REQ-PLN-0041) · [ADR-0003](gesamt.md#ADR-0003)
- custom_components/thermotwin/room_calibration.py · [`change`](../../../custom_components/thermotwin/room_calibration.py#L79) · [REQ-PLN-0027](gesamt.md#REQ-PLN-0027)
- custom_components/thermotwin/room_cold.py · [`_active`](../../../custom_components/thermotwin/room_cold.py#L40) · [REQ-PLN-0018](gesamt.md#REQ-PLN-0018)
- custom_components/thermotwin/room_cold.py · [`_location`](../../../custom_components/thermotwin/room_cold.py#L166) · [REQ-PLN-0018](gesamt.md#REQ-PLN-0018)
- custom_components/thermotwin/room_cold.py · [`_outside`](../../../custom_components/thermotwin/room_cold.py#L60) · [REQ-PLN-0018](gesamt.md#REQ-PLN-0018)
- custom_components/thermotwin/room_cold.py · [`_quiet`](../../../custom_components/thermotwin/room_cold.py#L85) · [REQ-PLN-0018](gesamt.md#REQ-PLN-0018)
- custom_components/thermotwin/room_cold.py · [`_quiet_commands`](../../../custom_components/thermotwin/room_cold.py#L74) · [REQ-PLN-0018](gesamt.md#REQ-PLN-0018)
- custom_components/thermotwin/room_cold.py · [`_signal`](../../../custom_components/thermotwin/room_cold.py#L34) · [REQ-PLN-0018](gesamt.md#REQ-PLN-0018)
- custom_components/thermotwin/room_cold.py · [`enabled`](../../../custom_components/thermotwin/room_cold.py#L24) · [REQ-PLN-0018](gesamt.md#REQ-PLN-0018)
- custom_components/thermotwin/room_cold.py · [`identity`](../../../custom_components/thermotwin/room_cold.py#L44) · [REQ-PLN-0018](gesamt.md#REQ-PLN-0018)
- custom_components/thermotwin/room_cold.py · [`measurements`](../../../custom_components/thermotwin/room_cold.py#L28) · [REQ-PLN-0018](gesamt.md#REQ-PLN-0018)
- custom_components/thermotwin/room_cold.py · [`observations`](../../../custom_components/thermotwin/room_cold.py#L105) · [REQ-PLN-0018](gesamt.md#REQ-PLN-0018)
- custom_components/thermotwin/room_cold.py · [`references`](../../../custom_components/thermotwin/room_cold.py#L187) · [REQ-PLN-0018](gesamt.md#REQ-PLN-0018)
- custom_components/thermotwin/room_cold.py · [`valid`](../../../custom_components/thermotwin/room_cold.py#L143) · [REQ-PLN-0018](gesamt.md#REQ-PLN-0018)
- custom_components/thermotwin/room_forecast.py · [`_ShadowDiagnostics.coverage`](../../../custom_components/thermotwin/room_forecast.py#L715) · [REQ-PLN-0014](gesamt.md#REQ-PLN-0014)
- custom_components/thermotwin/room_forecast.py · [`_continuous_since`](../../../custom_components/thermotwin/room_forecast.py#L501) · [REQ-PLN-0005](gesamt.md#REQ-PLN-0005) · [REQ-PLN-0007](gesamt.md#REQ-PLN-0007)
- custom_components/thermotwin/room_forecast.py · [`_evaluate`](../../../custom_components/thermotwin/room_forecast.py#L1053) · [REQ-PLN-0005](gesamt.md#REQ-PLN-0005) · [REQ-PLN-0006](gesamt.md#REQ-PLN-0006) · [REQ-PLN-0007](gesamt.md#REQ-PLN-0007) · [REQ-PLN-0008](gesamt.md#REQ-PLN-0008) · [REQ-PLN-0014](gesamt.md#REQ-PLN-0014) · [REQ-PLN-0016](gesamt.md#REQ-PLN-0016) · [REQ-PLN-0017](gesamt.md#REQ-PLN-0017) · [REQ-PLN-0018](gesamt.md#REQ-PLN-0018) · [REQ-PLN-0019](gesamt.md#REQ-PLN-0019) · [REQ-PLN-0020](gesamt.md#REQ-PLN-0020) · [EST-04](gesamt.md#EST-04) · [ADR-0003](gesamt.md#ADR-0003)
- custom_components/thermotwin/room_forecast.py · [`_frames`](../../../custom_components/thermotwin/room_forecast.py#L563) · [REQ-PLN-0016](gesamt.md#REQ-PLN-0016) · [REQ-PLN-0017](gesamt.md#REQ-PLN-0017)
- custom_components/thermotwin/room_forecast.py · [`_issue`](../../../custom_components/thermotwin/room_forecast.py#L293) · [REQ-PLN-0006](gesamt.md#REQ-PLN-0006) · [REQ-PLN-0007](gesamt.md#REQ-PLN-0007)
- custom_components/thermotwin/room_forecast.py · [`_joint_ready`](../../../custom_components/thermotwin/room_forecast.py#L896) · [REQ-PLN-0007](gesamt.md#REQ-PLN-0007)
- custom_components/thermotwin/room_forecast.py · [`_rolling_snapshot`](../../../custom_components/thermotwin/room_forecast.py#L944) · [REQ-PLN-0008](gesamt.md#REQ-PLN-0008) · [REQ-PLN-0009](gesamt.md#REQ-PLN-0009) · [REQ-PLN-0010](gesamt.md#REQ-PLN-0010) · [REQ-PLN-0014](gesamt.md#REQ-PLN-0014)
- custom_components/thermotwin/room_forecast.py · [`_selected`](../../../custom_components/thermotwin/room_forecast.py#L282) · [REQ-PLN-0019](gesamt.md#REQ-PLN-0019)
- custom_components/thermotwin/room_forecast.py · [`_shadow_at`](../../../custom_components/thermotwin/room_forecast.py#L805) · [REQ-PLN-0005](gesamt.md#REQ-PLN-0005) · [REQ-PLN-0006](gesamt.md#REQ-PLN-0006) · [REQ-PLN-0014](gesamt.md#REQ-PLN-0014)
- custom_components/thermotwin/room_forecast.py · [`_temperature`](../../../custom_components/thermotwin/room_forecast.py#L230) · [REQ-PLN-0014](gesamt.md#REQ-PLN-0014)
- custom_components/thermotwin/room_forecast.py · [`_ventilation_recovery`](../../../custom_components/thermotwin/room_forecast.py#L920) · [REQ-PLN-0010](gesamt.md#REQ-PLN-0010) · [REQ-PLN-0020](gesamt.md#REQ-PLN-0020)
- custom_components/thermotwin/room_forecast.py · [`bind_profile`](../../../custom_components/thermotwin/room_forecast.py#L126) · [REQ-PLN-0019](gesamt.md#REQ-PLN-0019)
- custom_components/thermotwin/room_forecast.py · [`cold_candidates`](../../../custom_components/thermotwin/room_forecast.py#L326) · [REQ-PLN-0018](gesamt.md#REQ-PLN-0018)
- custom_components/thermotwin/room_forecast.py · [`report`](../../../custom_components/thermotwin/room_forecast.py#L1333) · [REQ-PLN-0005](gesamt.md#REQ-PLN-0005) · [REQ-PLN-0006](gesamt.md#REQ-PLN-0006) · [REQ-PLN-0007](gesamt.md#REQ-PLN-0007) · [REQ-PLN-0008](gesamt.md#REQ-PLN-0008) · [REQ-PLN-0009](gesamt.md#REQ-PLN-0009) · [REQ-PLN-0014](gesamt.md#REQ-PLN-0014) · [REQ-PLN-0018](gesamt.md#REQ-PLN-0018) · [REQ-PLN-0022](gesamt.md#REQ-PLN-0022) · [REQ-PLN-0041](gesamt.md#REQ-PLN-0041) · [EST-04](gesamt.md#EST-04) · [ADR-0003](gesamt.md#ADR-0003)
- custom_components/thermotwin/room_forecast.py · [`settle_room_forecasts`](../../../custom_components/thermotwin/room_forecast.py#L374) · [REQ-DAT-0006](gesamt.md#REQ-DAT-0006) · [ADR-0003](gesamt.md#ADR-0003)
- custom_components/thermotwin/room_forecast.py · [`tick`](../../../custom_components/thermotwin/room_forecast.py#L345) · [REQ-DAT-0003](gesamt.md#REQ-DAT-0003) · [REQ-PLN-0001](gesamt.md#REQ-PLN-0001) · [REQ-PLN-0003](gesamt.md#REQ-PLN-0003) · [REQ-PLN-0018](gesamt.md#REQ-PLN-0018) · [EST-04](gesamt.md#EST-04) · [ADR-0002](gesamt.md#ADR-0002) · [ADR-0003](gesamt.md#ADR-0003)
- custom_components/thermotwin/room_forecast.py · [`validate_profile`](../../../custom_components/thermotwin/room_forecast.py#L49) · [REQ-PLN-0005](gesamt.md#REQ-PLN-0005) · [REQ-PLN-0006](gesamt.md#REQ-PLN-0006) · [REQ-PLN-0007](gesamt.md#REQ-PLN-0007) · [EST-04](gesamt.md#EST-04) · [ADR-0003](gesamt.md#ADR-0003)
- custom_components/thermotwin/room_gaps.py · [`_covered_by_recorder`](../../../custom_components/thermotwin/room_gaps.py#L43) · [REQ-PLN-0014](gesamt.md#REQ-PLN-0014)
- custom_components/thermotwin/room_gaps.py · [`_fully_on`](../../../custom_components/thermotwin/room_gaps.py#L96) · [REQ-PLN-0014](gesamt.md#REQ-PLN-0014)
- custom_components/thermotwin/room_gaps.py · [`_outages`](../../../custom_components/thermotwin/room_gaps.py#L47) · [REQ-PLN-0014](gesamt.md#REQ-PLN-0014)
- custom_components/thermotwin/room_gaps.py · [`_replacements`](../../../custom_components/thermotwin/room_gaps.py#L109) · [REQ-PLN-0014](gesamt.md#REQ-PLN-0014)
- custom_components/thermotwin/room_gaps.py · [`coverage_gaps`](../../../custom_components/thermotwin/room_gaps.py#L132) · [REQ-PLN-0014](gesamt.md#REQ-PLN-0014)
- custom_components/thermotwin/room_gaps.py · [`reconstruct`](../../../custom_components/thermotwin/room_gaps.py#L152) · [REQ-PLN-0014](gesamt.md#REQ-PLN-0014)
- custom_components/thermotwin/room_gaps.py · [`span_overlaps`](../../../custom_components/thermotwin/room_gaps.py#L17) · [REQ-PLN-0016](gesamt.md#REQ-PLN-0016)
- custom_components/thermotwin/room_habits.py · [`collect`](../../../custom_components/thermotwin/room_habits.py#L257) · [REQ-PLN-0041](gesamt.md#REQ-PLN-0041) · [ADR-0003](gesamt.md#ADR-0003)
- custom_components/thermotwin/room_habits.py · [`predict`](../../../custom_components/thermotwin/room_habits.py#L588) · [REQ-PLN-0041](gesamt.md#REQ-PLN-0041) · [ADR-0003](gesamt.md#ADR-0003)
- custom_components/thermotwin/room_habits.py · [`train`](../../../custom_components/thermotwin/room_habits.py#L488) · [REQ-PLN-0041](gesamt.md#REQ-PLN-0041) · [ADR-0003](gesamt.md#ADR-0003)
- custom_components/thermotwin/room_habits_context.py · [`describe`](../../../custom_components/thermotwin/room_habits_context.py#L26) · [REQ-PLN-0041](gesamt.md#REQ-PLN-0041) · [ADR-0003](gesamt.md#ADR-0003)
- custom_components/thermotwin/room_habits_live.py · [`Habits.schedule`](../../../custom_components/thermotwin/room_habits_live.py#L114) · [REQ-PLN-0041](gesamt.md#REQ-PLN-0041) · [ADR-0003](gesamt.md#ADR-0003)
- custom_components/thermotwin/room_habits_tree.py · [`blend`](../../../custom_components/thermotwin/room_habits_tree.py#L92) · [REQ-PLN-0041](gesamt.md#REQ-PLN-0041) · [ADR-0003](gesamt.md#ADR-0003)
- custom_components/thermotwin/room_habits_tree.py · [`fit`](../../../custom_components/thermotwin/room_habits_tree.py#L68) · [REQ-PLN-0041](gesamt.md#REQ-PLN-0041) · [ADR-0003](gesamt.md#ADR-0003)
- custom_components/thermotwin/room_heat_plan.py · [`_band`](../../../custom_components/thermotwin/room_heat_plan.py#L29) · [REQ-PLN-0006](gesamt.md#REQ-PLN-0006) · [REQ-PLN-0022](gesamt.md#REQ-PLN-0022)
- custom_components/thermotwin/room_heat_plan.py · [`_intervals`](../../../custom_components/thermotwin/room_heat_plan.py#L123) · [REQ-PLN-0006](gesamt.md#REQ-PLN-0006)
- custom_components/thermotwin/room_heat_plan.py · [`_opening`](../../../custom_components/thermotwin/room_heat_plan.py#L40) · [REQ-PLN-0006](gesamt.md#REQ-PLN-0006)
- custom_components/thermotwin/room_heat_plan.py · [`_select`](../../../custom_components/thermotwin/room_heat_plan.py#L69) · [REQ-PLN-0006](gesamt.md#REQ-PLN-0006) · [REQ-PLN-0029](gesamt.md#REQ-PLN-0029)
- custom_components/thermotwin/room_heat_plan.py · [`heat_plan`](../../../custom_components/thermotwin/room_heat_plan.py#L133) · [REQ-PLN-0006](gesamt.md#REQ-PLN-0006) · [REQ-PLN-0008](gesamt.md#REQ-PLN-0008) · [REQ-PLN-0029](gesamt.md#REQ-PLN-0029)
- custom_components/thermotwin/room_heat_plan.py · [`hourly_baseline`](../../../custom_components/thermotwin/room_heat_plan.py#L19) · [REQ-PLN-0006](gesamt.md#REQ-PLN-0006)
- custom_components/thermotwin/room_hour.py · [`_options`](../../../custom_components/thermotwin/room_hour.py#L18) · [REQ-PLN-0012](gesamt.md#REQ-PLN-0012)
- custom_components/thermotwin/room_hour.py · [`_score`](../../../custom_components/thermotwin/room_hour.py#L11) · [REQ-PLN-0012](gesamt.md#REQ-PLN-0012)
- custom_components/thermotwin/room_hour.py · [`stabilize`](../../../custom_components/thermotwin/room_hour.py#L62) · [REQ-PLN-0012](gesamt.md#REQ-PLN-0012)
- custom_components/thermotwin/room_hydraulics.py · [`calibrate`](../../../custom_components/thermotwin/room_hydraulics.py#L118) · [REQ-PLN-0027](gesamt.md#REQ-PLN-0027)
- custom_components/thermotwin/room_hydraulics.py · [`search_transport`](../../../custom_components/thermotwin/room_hydraulics.py#L232) · [REQ-PLN-0027](gesamt.md#REQ-PLN-0027)
- custom_components/thermotwin/room_hydraulics_supply.py · [`calibrate_supply`](../../../custom_components/thermotwin/room_hydraulics_supply.py#L22) · [REQ-PLN-0027](gesamt.md#REQ-PLN-0027)
- custom_components/thermotwin/room_hydronics.py · [`Feedback.integrate`](../../../custom_components/thermotwin/room_hydronics.py#L35) · [REQ-PLN-0016](gesamt.md#REQ-PLN-0016)
- custom_components/thermotwin/room_hydronics.py · [`_chronological`](../../../custom_components/thermotwin/room_hydronics.py#L63) · [REQ-PLN-0016](gesamt.md#REQ-PLN-0016)
- custom_components/thermotwin/room_hydronics.py · [`_command_spans`](../../../custom_components/thermotwin/room_hydronics.py#L87) · [REQ-PLN-0017](gesamt.md#REQ-PLN-0017)
- custom_components/thermotwin/room_hydronics.py · [`_commands`](../../../custom_components/thermotwin/room_hydronics.py#L100) · [REQ-PLN-0016](gesamt.md#REQ-PLN-0016)
- custom_components/thermotwin/room_hydronics.py · [`_measure`](../../../custom_components/thermotwin/room_hydronics.py#L170) · [REQ-PLN-0016](gesamt.md#REQ-PLN-0016) · [REQ-PLN-0017](gesamt.md#REQ-PLN-0017) · [REQ-PLN-0018](gesamt.md#REQ-PLN-0018)
- custom_components/thermotwin/room_hydronics.py · [`_recoveries`](../../../custom_components/thermotwin/room_hydronics.py#L133) · [REQ-PLN-0016](gesamt.md#REQ-PLN-0016) · [REQ-PLN-0017](gesamt.md#REQ-PLN-0017)
- custom_components/thermotwin/room_hydronics.py · [`_runs`](../../../custom_components/thermotwin/room_hydronics.py#L116) · [REQ-PLN-0016](gesamt.md#REQ-PLN-0016)
- custom_components/thermotwin/room_hydronics.py · [`elapsed_pulses`](../../../custom_components/thermotwin/room_hydronics.py#L248) · [REQ-PLN-0016](gesamt.md#REQ-PLN-0016)
- custom_components/thermotwin/room_hydronics.py · [`feedback`](../../../custom_components/thermotwin/room_hydronics.py#L202) · [REQ-PLN-0016](gesamt.md#REQ-PLN-0016) · [REQ-PLN-0018](gesamt.md#REQ-PLN-0018)
- custom_components/thermotwin/room_hydronics.py · [`replace_reference`](../../../custom_components/thermotwin/room_hydronics.py#L239) · [REQ-PLN-0016](gesamt.md#REQ-PLN-0016)
- custom_components/thermotwin/room_hydronics.py · [`start_air`](../../../custom_components/thermotwin/room_hydronics.py#L78) · [REQ-PLN-0017](gesamt.md#REQ-PLN-0017)
- custom_components/thermotwin/room_joint_plan.py · [`_allocate`](../../../custom_components/thermotwin/room_joint_plan.py#L136) · [REQ-PLN-0007](gesamt.md#REQ-PLN-0007) · [REQ-PLN-0029](gesamt.md#REQ-PLN-0029)
- custom_components/thermotwin/room_joint_plan.py · [`_bundle`](../../../custom_components/thermotwin/room_joint_plan.py#L164) · [REQ-PLN-0007](gesamt.md#REQ-PLN-0007)
- custom_components/thermotwin/room_joint_plan.py · [`_fits`](../../../custom_components/thermotwin/room_joint_plan.py#L38) · [REQ-PLN-0007](gesamt.md#REQ-PLN-0007)
- custom_components/thermotwin/room_joint_plan.py · [`_flow`](../../../custom_components/thermotwin/room_joint_plan.py#L32) · [REQ-PLN-0007](gesamt.md#REQ-PLN-0007)
- custom_components/thermotwin/room_joint_plan.py · [`_offer`](../../../custom_components/thermotwin/room_joint_plan.py#L111) · [REQ-PLN-0007](gesamt.md#REQ-PLN-0007)
- custom_components/thermotwin/room_joint_plan.py · [`_pump`](../../../custom_components/thermotwin/room_joint_plan.py#L191) · [REQ-PLN-0007](gesamt.md#REQ-PLN-0007)
- custom_components/thermotwin/room_joint_plan.py · [`_summary`](../../../custom_components/thermotwin/room_joint_plan.py#L209) · [REQ-PLN-0007](gesamt.md#REQ-PLN-0007) · [REQ-PLN-0029](gesamt.md#REQ-PLN-0029)
- custom_components/thermotwin/room_joint_plan.py · [`_zone`](../../../custom_components/thermotwin/room_joint_plan.py#L78) · [REQ-PLN-0007](gesamt.md#REQ-PLN-0007) · [REQ-PLN-0008](gesamt.md#REQ-PLN-0008)
- custom_components/thermotwin/room_joint_plan.py · [`group_flows`](../../../custom_components/thermotwin/room_joint_plan.py#L21) · [REQ-PLN-0007](gesamt.md#REQ-PLN-0007) · [REQ-PLN-0041](gesamt.md#REQ-PLN-0041) · [ADR-0003](gesamt.md#ADR-0003)
- custom_components/thermotwin/room_joint_plan.py · [`joint_plan`](../../../custom_components/thermotwin/room_joint_plan.py#L228) · [REQ-PLN-0007](gesamt.md#REQ-PLN-0007) · [REQ-PLN-0008](gesamt.md#REQ-PLN-0008)
- custom_components/thermotwin/room_mpc.py · [`_Search._compact`](../../../custom_components/thermotwin/room_mpc.py#L293) · [REQ-PLN-0042](gesamt.md#REQ-PLN-0042)
- custom_components/thermotwin/room_mpc.py · [`_Search._fit_before_limit`](../../../custom_components/thermotwin/room_mpc.py#L322) · [REQ-PLN-0042](gesamt.md#REQ-PLN-0042)
- custom_components/thermotwin/room_mpc.py · [`_Search._preheat_seed`](../../../custom_components/thermotwin/room_mpc.py#L393) · [REQ-PLN-0042](gesamt.md#REQ-PLN-0042)
- custom_components/thermotwin/room_mpc.py · [`solve`](../../../custom_components/thermotwin/room_mpc.py#L585) · [REQ-PLN-0042](gesamt.md#REQ-PLN-0042)
- custom_components/thermotwin/room_mpc_air.py · [`Stores.step`](../../../custom_components/thermotwin/room_mpc_air.py#L35) · [REQ-PLN-0042](gesamt.md#REQ-PLN-0042)
- custom_components/thermotwin/room_mpc_air.py · [`reserve`](../../../custom_components/thermotwin/room_mpc_air.py#L99) · [REQ-PLN-0042](gesamt.md#REQ-PLN-0042)
- custom_components/thermotwin/room_mpc_network.py · [`compare`](../../../custom_components/thermotwin/room_mpc_network.py#L98) · [REQ-PLN-0027](gesamt.md#REQ-PLN-0027)
- custom_components/thermotwin/room_mpc_network.py · [`response`](../../../custom_components/thermotwin/room_mpc_network.py#L11) · [REQ-PLN-0027](gesamt.md#REQ-PLN-0027)
- custom_components/thermotwin/room_mpc_physics.py · [`replay`](../../../custom_components/thermotwin/room_mpc_physics.py#L77) · [REQ-PLN-0042](gesamt.md#REQ-PLN-0042)
- custom_components/thermotwin/room_mpc_score.py · [`Reference._residual_caps`](../../../custom_components/thermotwin/room_mpc_score.py#L183) · [REQ-PLN-0042](gesamt.md#REQ-PLN-0042)
- custom_components/thermotwin/room_mpc_score.py · [`Reference.score`](../../../custom_components/thermotwin/room_mpc_score.py#L198) · [REQ-PLN-0042](gesamt.md#REQ-PLN-0042)
- custom_components/thermotwin/room_mpc_score.py · [`stored_at`](../../../custom_components/thermotwin/room_mpc_score.py#L51) · [REQ-PLN-0042](gesamt.md#REQ-PLN-0042)
- custom_components/thermotwin/room_outlook.py · [`timeline`](../../../custom_components/thermotwin/room_outlook.py#L58) · [REQ-PLN-0041](gesamt.md#REQ-PLN-0041) · [ADR-0003](gesamt.md#ADR-0003)
- custom_components/thermotwin/room_phases.py · [`heat_phase`](../../../custom_components/thermotwin/room_phases.py#L10) · [REQ-PLN-0041](gesamt.md#REQ-PLN-0041) · [ADR-0003](gesamt.md#ADR-0003)
- custom_components/thermotwin/room_physics_air_response.py · [`mix_air`](../../../custom_components/thermotwin/room_physics_air_response.py#L137) · [REQ-PLN-0027](gesamt.md#REQ-PLN-0027)
- custom_components/thermotwin/room_physics_air_response.py · [`project`](../../../custom_components/thermotwin/room_physics_air_response.py#L102) · [REQ-PLN-0027](gesamt.md#REQ-PLN-0027)
- custom_components/thermotwin/room_physics_cycles.py · [`refine`](../../../custom_components/thermotwin/room_physics_cycles.py#L151) · [REQ-PLN-0027](gesamt.md#REQ-PLN-0027)
- custom_components/thermotwin/room_physics_fit.py · [`_identify`](../../../custom_components/thermotwin/room_physics_fit.py#L278) · [REQ-PLN-0027](gesamt.md#REQ-PLN-0027)
- custom_components/thermotwin/room_physics_fit.py · [`fit`](../../../custom_components/thermotwin/room_physics_fit.py#L347) · [REQ-PLN-0027](gesamt.md#REQ-PLN-0027)
- custom_components/thermotwin/room_physics_live.py · [`PhysicsSurvey._run`](../../../custom_components/thermotwin/room_physics_live.py#L138) · [REQ-PLN-0027](gesamt.md#REQ-PLN-0027)
- custom_components/thermotwin/room_physics_live.py · [`evaluate`](../../../custom_components/thermotwin/room_physics_live.py#L20) · [REQ-PLN-0027](gesamt.md#REQ-PLN-0027)
- custom_components/thermotwin/room_physics_observer.py · [`baseline`](../../../custom_components/thermotwin/room_physics_observer.py#L103) · [REQ-PLN-0027](gesamt.md#REQ-PLN-0027)
- custom_components/thermotwin/room_physics_observer.py · [`capture`](../../../custom_components/thermotwin/room_physics_observer.py#L13) · [REQ-PLN-0027](gesamt.md#REQ-PLN-0027)
- custom_components/thermotwin/room_physics_observer.py · [`reconstruct`](../../../custom_components/thermotwin/room_physics_observer.py#L68) · [REQ-PLN-0027](gesamt.md#REQ-PLN-0027)
- custom_components/thermotwin/room_physics_opt.py · [`step`](../../../custom_components/thermotwin/room_physics_opt.py#L53) · [REQ-PLN-0027](gesamt.md#REQ-PLN-0027)
- custom_components/thermotwin/room_physics_opt_search.py · [`optimize`](../../../custom_components/thermotwin/room_physics_opt_search.py#L144) · [REQ-PLN-0027](gesamt.md#REQ-PLN-0027)
- custom_components/thermotwin/room_physics_storage.py · [`floor_step`](../../../custom_components/thermotwin/room_physics_storage.py#L14) · [REQ-PLN-0027](gesamt.md#REQ-PLN-0027)
- custom_components/thermotwin/room_physics_storage.py · [`heat_response`](../../../custom_components/thermotwin/room_physics_storage.py#L83) · [REQ-PLN-0027](gesamt.md#REQ-PLN-0027)
- custom_components/thermotwin/room_physics_storage.py · [`idle_models`](../../../custom_components/thermotwin/room_physics_storage.py#L73) · [REQ-PLN-0027](gesamt.md#REQ-PLN-0027)
- custom_components/thermotwin/room_physics_trial.py · [`compare`](../../../custom_components/thermotwin/room_physics_trial.py#L80) · [REQ-PLN-0027](gesamt.md#REQ-PLN-0027)
- custom_components/thermotwin/room_pilot.py · [`_sequence`](../../../custom_components/thermotwin/room_pilot.py#L218) · [REQ-PLN-0030](gesamt.md#REQ-PLN-0030)
- custom_components/thermotwin/room_pilot.py · [`_simulate`](../../../custom_components/thermotwin/room_pilot.py#L273) · [REQ-PLN-0030](gesamt.md#REQ-PLN-0030)
- custom_components/thermotwin/room_pilot.py · [`_topology`](../../../custom_components/thermotwin/room_pilot.py#L72) · [REQ-PLN-0030](gesamt.md#REQ-PLN-0030)
- custom_components/thermotwin/room_pilot.py · [`_window`](../../../custom_components/thermotwin/room_pilot.py#L158) · [REQ-PLN-0030](gesamt.md#REQ-PLN-0030)
- custom_components/thermotwin/room_pilot.py · [`preview`](../../../custom_components/thermotwin/room_pilot.py#L283) · [REQ-PLN-0030](gesamt.md#REQ-PLN-0030)
- custom_components/thermotwin/room_pipe_history.py · [`extract`](../../../custom_components/thermotwin/room_pipe_history.py#L29) · [REQ-PLN-0027](gesamt.md#REQ-PLN-0027)
- custom_components/thermotwin/room_presence.py · [`_active`](../../../custom_components/thermotwin/room_presence.py#L55) · [REQ-PLN-0019](gesamt.md#REQ-PLN-0019)
- custom_components/thermotwin/room_presence.py · [`_minutes`](../../../custom_components/thermotwin/room_presence.py#L42) · [REQ-PLN-0019](gesamt.md#REQ-PLN-0019)
- custom_components/thermotwin/room_presence.py · [`activity_weight`](../../../custom_components/thermotwin/room_presence.py#L70) · [REQ-PLN-0019](gesamt.md#REQ-PLN-0019)
- custom_components/thermotwin/room_presence.py · [`observe`](../../../custom_components/thermotwin/room_presence.py#L81) · [REQ-PLN-0019](gesamt.md#REQ-PLN-0019)
- custom_components/thermotwin/room_presence.py · [`validate`](../../../custom_components/thermotwin/room_presence.py#L10) · [REQ-PLN-0019](gesamt.md#REQ-PLN-0019)
- custom_components/thermotwin/room_profile.py · [`_schedule`](../../../custom_components/thermotwin/room_profile.py#L43) · [REQ-PLN-0006](gesamt.md#REQ-PLN-0006)
- custom_components/thermotwin/room_profile.py · [`_shadow`](../../../custom_components/thermotwin/room_profile.py#L81) · [REQ-PLN-0005](gesamt.md#REQ-PLN-0005) · [REQ-PLN-0006](gesamt.md#REQ-PLN-0006)
- custom_components/thermotwin/room_profile.py · [`_shadow_joint`](../../../custom_components/thermotwin/room_profile.py#L157) · [REQ-PLN-0007](gesamt.md#REQ-PLN-0007) · [REQ-PLN-0008](gesamt.md#REQ-PLN-0008) · [REQ-PLN-0009](gesamt.md#REQ-PLN-0009) · [REQ-PLN-0016](gesamt.md#REQ-PLN-0016) · [REQ-PLN-0017](gesamt.md#REQ-PLN-0017) · [REQ-PLN-0018](gesamt.md#REQ-PLN-0018) · [REQ-PLN-0019](gesamt.md#REQ-PLN-0019) · [REQ-PLN-0020](gesamt.md#REQ-PLN-0020) · [REQ-PLN-0021](gesamt.md#REQ-PLN-0021)
- custom_components/thermotwin/room_profile.py · [`_shadow_stability`](../../../custom_components/thermotwin/room_profile.py#L128) · [REQ-PLN-0009](gesamt.md#REQ-PLN-0009) · [REQ-PLN-0010](gesamt.md#REQ-PLN-0010) · [REQ-PLN-0011](gesamt.md#REQ-PLN-0011) · [REQ-PLN-0012](gesamt.md#REQ-PLN-0012) · [REQ-PLN-0013](gesamt.md#REQ-PLN-0013)
- custom_components/thermotwin/room_profile.py · [`roles`](../../../custom_components/thermotwin/room_profile.py#L361) · [REQ-PLN-0019](gesamt.md#REQ-PLN-0019)
- custom_components/thermotwin/room_profile.py · [`validate_v2`](../../../custom_components/thermotwin/room_profile.py#L228) · [REQ-PLN-0005](gesamt.md#REQ-PLN-0005) · [REQ-PLN-0007](gesamt.md#REQ-PLN-0007) · [REQ-PLN-0041](gesamt.md#REQ-PLN-0041) · [EST-04](gesamt.md#EST-04) · [ADR-0003](gesamt.md#ADR-0003)
- custom_components/thermotwin/room_recovery.py · [`Recovery.gap`](../../../custom_components/thermotwin/room_recovery.py#L25) · [REQ-PLN-0010](gesamt.md#REQ-PLN-0010)
- custom_components/thermotwin/room_recovery.py · [`Recovery.report`](../../../custom_components/thermotwin/room_recovery.py#L35) · [REQ-PLN-0010](gesamt.md#REQ-PLN-0010)
- custom_components/thermotwin/room_recovery.py · [`recovery_target`](../../../custom_components/thermotwin/room_recovery.py#L44) · [REQ-PLN-0010](gesamt.md#REQ-PLN-0010) · [REQ-PLN-0011](gesamt.md#REQ-PLN-0011) · [REQ-PLN-0013](gesamt.md#REQ-PLN-0013) · [REQ-PLN-0020](gesamt.md#REQ-PLN-0020) · [REQ-PLN-0029](gesamt.md#REQ-PLN-0029)
- custom_components/thermotwin/room_reserve.py · [`_advance`](../../../custom_components/thermotwin/room_reserve.py#L98) · [REQ-PLN-0011](gesamt.md#REQ-PLN-0011) · [REQ-PLN-0013](gesamt.md#REQ-PLN-0013)
- custom_components/thermotwin/room_reserve.py · [`_before`](../../../custom_components/thermotwin/room_reserve.py#L117) · [REQ-PLN-0011](gesamt.md#REQ-PLN-0011)
- custom_components/thermotwin/room_reserve.py · [`_storage_effect`](../../../custom_components/thermotwin/room_reserve.py#L23) · [REQ-PLN-0011](gesamt.md#REQ-PLN-0011) · [REQ-PLN-0020](gesamt.md#REQ-PLN-0020)
- custom_components/thermotwin/room_reserve.py · [`advance`](../../../custom_components/thermotwin/room_reserve.py#L133) · [REQ-PLN-0011](gesamt.md#REQ-PLN-0011) · [REQ-PLN-0013](gesamt.md#REQ-PLN-0013)
- custom_components/thermotwin/room_reserve.py · [`manual_shift`](../../../custom_components/thermotwin/room_reserve.py#L157) · [REQ-PLN-0013](gesamt.md#REQ-PLN-0013) · [REQ-PLN-0020](gesamt.md#REQ-PLN-0020)
- custom_components/thermotwin/room_reserve.py · [`no_lost_reserve`](../../../custom_components/thermotwin/room_reserve.py#L124) · [REQ-PLN-0011](gesamt.md#REQ-PLN-0011)
- custom_components/thermotwin/room_reserve.py · [`reserves`](../../../custom_components/thermotwin/room_reserve.py#L43) · [REQ-PLN-0011](gesamt.md#REQ-PLN-0011) · [REQ-PLN-0013](gesamt.md#REQ-PLN-0013) · [REQ-PLN-0020](gesamt.md#REQ-PLN-0020)
- custom_components/thermotwin/room_reserve.py · [`summarize`](../../../custom_components/thermotwin/room_reserve.py#L174) · [REQ-PLN-0011](gesamt.md#REQ-PLN-0011)
- custom_components/thermotwin/room_rewarming.py · [`Rewarming.__post_init__`](../../../custom_components/thermotwin/room_rewarming.py#L28) · [REQ-PLN-0021](gesamt.md#REQ-PLN-0021)
- custom_components/thermotwin/room_rewarming.py · [`_segments`](../../../custom_components/thermotwin/room_rewarming.py#L39) · [REQ-PLN-0021](gesamt.md#REQ-PLN-0021)
- custom_components/thermotwin/room_rewarming.py · [`integral`](../../../custom_components/thermotwin/room_rewarming.py#L75) · [REQ-PLN-0021](gesamt.md#REQ-PLN-0021)
- custom_components/thermotwin/room_rewarming.py · [`remaining`](../../../custom_components/thermotwin/room_rewarming.py#L65) · [REQ-PLN-0021](gesamt.md#REQ-PLN-0021)
- custom_components/thermotwin/room_rolling.py · [`projection`](../../../custom_components/thermotwin/room_rolling.py#L17) · [REQ-PLN-0008](gesamt.md#REQ-PLN-0008) · [REQ-PLN-0016](gesamt.md#REQ-PLN-0016) · [REQ-PLN-0017](gesamt.md#REQ-PLN-0017) · [REQ-PLN-0019](gesamt.md#REQ-PLN-0019) · [REQ-PLN-0020](gesamt.md#REQ-PLN-0020)
- custom_components/thermotwin/room_rolling.py · [`rolling_plan`](../../../custom_components/thermotwin/room_rolling.py#L65) · [REQ-PLN-0008](gesamt.md#REQ-PLN-0008) · [REQ-PLN-0016](gesamt.md#REQ-PLN-0016) · [REQ-PLN-0017](gesamt.md#REQ-PLN-0017) · [REQ-PLN-0018](gesamt.md#REQ-PLN-0018) · [REQ-PLN-0019](gesamt.md#REQ-PLN-0019) · [REQ-PLN-0020](gesamt.md#REQ-PLN-0020)
- custom_components/thermotwin/room_shadow.py · [`instantaneous_response`](../../../custom_components/thermotwin/room_shadow.py#L75) · [REQ-PLN-0010](gesamt.md#REQ-PLN-0010)
- custom_components/thermotwin/room_shadow.py · [`response_hours`](../../../custom_components/thermotwin/room_shadow.py#L41) · [REQ-PLN-0005](gesamt.md#REQ-PLN-0005) · [REQ-PLN-0008](gesamt.md#REQ-PLN-0008)
- custom_components/thermotwin/room_shadow.py · [`scenarios`](../../../custom_components/thermotwin/room_shadow.py#L55) · [REQ-PLN-0005](gesamt.md#REQ-PLN-0005)
- custom_components/thermotwin/room_shadow.py · [`stored_response`](../../../custom_components/thermotwin/room_shadow.py#L14) · [REQ-PLN-0017](gesamt.md#REQ-PLN-0017)
- custom_components/thermotwin/room_slab.py · [`_closed`](../../../custom_components/thermotwin/room_slab.py#L15) · [REQ-PLN-0017](gesamt.md#REQ-PLN-0017) · [REQ-PLN-0018](gesamt.md#REQ-PLN-0018)
- custom_components/thermotwin/room_slab.py · [`_partial_segments`](../../../custom_components/thermotwin/room_slab.py#L30) · [REQ-PLN-0017](gesamt.md#REQ-PLN-0017)
- custom_components/thermotwin/room_slab.py · [`_prior`](../../../custom_components/thermotwin/room_slab.py#L55) · [REQ-PLN-0017](gesamt.md#REQ-PLN-0017)
- custom_components/thermotwin/room_slab.py · [`attach`](../../../custom_components/thermotwin/room_slab.py#L127) · [REQ-PLN-0017](gesamt.md#REQ-PLN-0017) · [REQ-PLN-0018](gesamt.md#REQ-PLN-0018)
- custom_components/thermotwin/room_slab.py · [`estimate`](../../../custom_components/thermotwin/room_slab.py#L82) · [REQ-PLN-0017](gesamt.md#REQ-PLN-0017) · [REQ-PLN-0018](gesamt.md#REQ-PLN-0018)
- custom_components/thermotwin/room_stability.py · [`_Schedule._recover`](../../../custom_components/thermotwin/room_stability.py#L262) · [REQ-PLN-0010](gesamt.md#REQ-PLN-0010)
- custom_components/thermotwin/room_stability.py · [`_Schedule._required`](../../../custom_components/thermotwin/room_stability.py#L159) · [REQ-PLN-0009](gesamt.md#REQ-PLN-0009)
- custom_components/thermotwin/room_stability.py · [`_Schedule._travel`](../../../custom_components/thermotwin/room_stability.py#L181) · [REQ-PLN-0009](gesamt.md#REQ-PLN-0009)
- custom_components/thermotwin/room_stability.py · [`_Schedule.build`](../../../custom_components/thermotwin/room_stability.py#L275) · [REQ-PLN-0009](gesamt.md#REQ-PLN-0009) · [REQ-PLN-0011](gesamt.md#REQ-PLN-0011) · [REQ-PLN-0012](gesamt.md#REQ-PLN-0012)
- custom_components/thermotwin/room_stability.py · [`_Schedule.interruptions`](../../../custom_components/thermotwin/room_stability.py#L310) · [REQ-PLN-0009](gesamt.md#REQ-PLN-0009)
- custom_components/thermotwin/room_stability.py · [`_Schedule.mean_until`](../../../custom_components/thermotwin/room_stability.py#L254) · [REQ-PLN-0010](gesamt.md#REQ-PLN-0010)
- custom_components/thermotwin/room_stability.py · [`_Schedule.reserve`](../../../custom_components/thermotwin/room_stability.py#L199) · [REQ-PLN-0009](gesamt.md#REQ-PLN-0009)
- custom_components/thermotwin/room_stability.py · [`_Schedule.summary`](../../../custom_components/thermotwin/room_stability.py#L316) · [REQ-PLN-0009](gesamt.md#REQ-PLN-0009)
- custom_components/thermotwin/room_stability.py · [`_acceptable`](../../../custom_components/thermotwin/room_stability.py#L325) · [REQ-PLN-0009](gesamt.md#REQ-PLN-0009) · [REQ-PLN-0010](gesamt.md#REQ-PLN-0010) · [REQ-PLN-0011](gesamt.md#REQ-PLN-0011) · [REQ-PLN-0012](gesamt.md#REQ-PLN-0012) · [REQ-PLN-0029](gesamt.md#REQ-PLN-0029)
- custom_components/thermotwin/room_stability.py · [`_age`](../../../custom_components/thermotwin/room_stability.py#L30) · [REQ-PLN-0009](gesamt.md#REQ-PLN-0009)
- custom_components/thermotwin/room_stability.py · [`_inputs`](../../../custom_components/thermotwin/room_stability.py#L69) · [REQ-PLN-0009](gesamt.md#REQ-PLN-0009) · [REQ-PLN-0013](gesamt.md#REQ-PLN-0013) · [REQ-PLN-0016](gesamt.md#REQ-PLN-0016) · [REQ-PLN-0017](gesamt.md#REQ-PLN-0017) · [REQ-PLN-0020](gesamt.md#REQ-PLN-0020)
- custom_components/thermotwin/room_stability.py · [`_observed`](../../../custom_components/thermotwin/room_stability.py#L41) · [REQ-PLN-0009](gesamt.md#REQ-PLN-0009)
- custom_components/thermotwin/room_stability.py · [`_slots`](../../../custom_components/thermotwin/room_stability.py#L129) · [REQ-PLN-0009](gesamt.md#REQ-PLN-0009)
- custom_components/thermotwin/room_stability.py · [`_stroke`](../../../custom_components/thermotwin/room_stability.py#L20) · [REQ-PLN-0009](gesamt.md#REQ-PLN-0009)
- custom_components/thermotwin/room_stability.py · [`_valve_runs`](../../../custom_components/thermotwin/room_stability.py#L138) · [REQ-PLN-0009](gesamt.md#REQ-PLN-0009)
- custom_components/thermotwin/room_stability.py · [`stable_plan`](../../../custom_components/thermotwin/room_stability.py#L345) · [REQ-PLN-0009](gesamt.md#REQ-PLN-0009) · [REQ-PLN-0010](gesamt.md#REQ-PLN-0010) · [REQ-PLN-0011](gesamt.md#REQ-PLN-0011) · [REQ-PLN-0012](gesamt.md#REQ-PLN-0012) · [REQ-PLN-0013](gesamt.md#REQ-PLN-0013) · [REQ-PLN-0020](gesamt.md#REQ-PLN-0020)
- custom_components/thermotwin/room_thermal.py · [`advance_storage`](../../../custom_components/thermotwin/room_thermal.py#L78) · [REQ-PLN-0017](gesamt.md#REQ-PLN-0017)
- custom_components/thermotwin/room_thermal.py · [`heat_inputs`](../../../custom_components/thermotwin/room_thermal.py#L25) · [REQ-PLN-0041](gesamt.md#REQ-PLN-0041) · [ADR-0003](gesamt.md#ADR-0003)
- custom_components/thermotwin/room_thermal.py · [`slab_balance`](../../../custom_components/thermotwin/room_thermal.py#L90) · [REQ-PLN-0008](gesamt.md#REQ-PLN-0008) · [REQ-PLN-0017](gesamt.md#REQ-PLN-0017) · [MOD-01](gesamt.md#MOD-01)
- custom_components/thermotwin/room_thermal.py · [`storage_features`](../../../custom_components/thermotwin/room_thermal.py#L108) · [MOD-01](gesamt.md#MOD-01)
- custom_components/thermotwin/room_thermal.py · [`thermal_features`](../../../custom_components/thermotwin/room_thermal.py#L120) · [MOD-01](gesamt.md#MOD-01)
- custom_components/thermotwin/room_timeline.py · [`Timeline.checks`](../../../custom_components/thermotwin/room_timeline.py#L116) · [REQ-PLN-0029](gesamt.md#REQ-PLN-0029)
- custom_components/thermotwin/room_timeline.py · [`Timeline.report`](../../../custom_components/thermotwin/room_timeline.py#L121) · [REQ-PLN-0029](gesamt.md#REQ-PLN-0029)
- custom_components/thermotwin/room_timeline.py · [`point_baseline`](../../../custom_components/thermotwin/room_timeline.py#L22) · [REQ-PLN-0010](gesamt.md#REQ-PLN-0010) · [REQ-PLN-0011](gesamt.md#REQ-PLN-0011) · [REQ-PLN-0029](gesamt.md#REQ-PLN-0029)
- custom_components/thermotwin/room_transfer.py · [`return_history`](../../../custom_components/thermotwin/room_transfer.py#L103) · [REQ-PLN-0041](gesamt.md#REQ-PLN-0041) · [ADR-0003](gesamt.md#ADR-0003)
- custom_components/thermotwin/room_transfer.py · [`step`](../../../custom_components/thermotwin/room_transfer.py#L40) · [REQ-PLN-0041](gesamt.md#REQ-PLN-0041) · [ADR-0003](gesamt.md#ADR-0003)
- custom_components/thermotwin/room_transfer.py · [`validate`](../../../custom_components/thermotwin/room_transfer.py#L12) · [REQ-PLN-0041](gesamt.md#REQ-PLN-0041) · [ADR-0003](gesamt.md#ADR-0003)
- custom_components/thermotwin/room_ventilation.py · [`predict_ventilation`](../../../custom_components/thermotwin/room_ventilation.py#L117) · [REQ-PLN-0002](gesamt.md#REQ-PLN-0002) · [REQ-PLN-0004](gesamt.md#REQ-PLN-0004) · [ANT-04](gesamt.md#ANT-04) · [ADR-0004](gesamt.md#ADR-0004)
- custom_components/thermotwin/runtime.py · [`SimulationCheckpoint.async_remove`](../../../custom_components/thermotwin/runtime.py#L149) · [NFR-05](gesamt.md#NFR-05)
- custom_components/thermotwin/runtime.py · [`SimulationRuntime._priority_trip`](../../../custom_components/thermotwin/runtime.py#L456) · [NFR-02](gesamt.md#NFR-02)
- custom_components/thermotwin/runtime.py · [`SimulationRuntime.async_configure`](../../../custom_components/thermotwin/runtime.py#L253) · [SCH-06](gesamt.md#SCH-06) · [API-05](gesamt.md#API-05) · [UI-06](gesamt.md#UI-06)
- custom_components/thermotwin/safety_module.py · [`assess_safety`](../../../custom_components/thermotwin/safety_module.py#L54) · [SAFE-01](gesamt.md#SAFE-01) · [SAFE-02](gesamt.md#SAFE-02) · [SAFE-03](gesamt.md#SAFE-03) · [SAFE-04](gesamt.md#SAFE-04) · [REQ-SAFE-0100](gesamt.md#REQ-SAFE-0100) · [SAFE-05](gesamt.md#SAFE-05) · [ADR-0008](gesamt.md#ADR-0008)
- custom_components/thermotwin/safety_module.py · [`validate_safety_profile`](../../../custom_components/thermotwin/safety_module.py#L34) · [SAFE-01](gesamt.md#SAFE-01) · [ADR-0008](gesamt.md#ADR-0008)
- custom_components/thermotwin/select.py · [`VirtualProgram`](../../../custom_components/thermotwin/select.py#L44) · [UI-02](gesamt.md#UI-02)
- custom_components/thermotwin/select.py · [`VirtualPumpMode`](../../../custom_components/thermotwin/select.py#L88) · [UI-02](gesamt.md#UI-02)
- custom_components/thermotwin/simulation.py · [`Simulation.control_action`](../../../custom_components/thermotwin/simulation.py#L485) · [SET-07](gesamt.md#SET-07) · [ARC-03](gesamt.md#ARC-03) · [ADR-0008](gesamt.md#ADR-0008)
- custom_components/thermotwin/simulation.py · [`Simulation.model_action`](../../../custom_components/thermotwin/simulation.py#L629) · [REQ-OPS-0105](gesamt.md#REQ-OPS-0105)
- custom_components/thermotwin/simulation.py · [`Simulation.record_change`](../../../custom_components/thermotwin/simulation.py#L300) · [UI-06](gesamt.md#UI-06)
- custom_components/thermotwin/starter_learning.py · [`StarterLearning._run`](../../../custom_components/thermotwin/starter_learning.py#L114) · [REQ-PLN-0032](gesamt.md#REQ-PLN-0032) · [ADR-0009](gesamt.md#ADR-0009)
- custom_components/thermotwin/starter_learning.py · [`StarterLearning.schedule`](../../../custom_components/thermotwin/starter_learning.py#L99) · [REQ-PLN-0032](gesamt.md#REQ-PLN-0032) · [ADR-0009](gesamt.md#ADR-0009)
- custom_components/thermotwin/starter_learning.py · [`StarterLearning.snapshot`](../../../custom_components/thermotwin/starter_learning.py#L156) · [REQ-PLN-0032](gesamt.md#REQ-PLN-0032) · [ADR-0009](gesamt.md#ADR-0009)
- custom_components/thermotwin/starter_learning.py · [`StarterLearning.view`](../../../custom_components/thermotwin/starter_learning.py#L161) · [REQ-PLN-0034](gesamt.md#REQ-PLN-0034) · [ADR-0009](gesamt.md#ADR-0009)
- custom_components/thermotwin/starter_learning.py · [`current`](../../../custom_components/thermotwin/starter_learning.py#L21) · [REQ-PLN-0034](gesamt.md#REQ-PLN-0034) · [ADR-0009](gesamt.md#ADR-0009)
- custom_components/thermotwin/starter_learning.py · [`demand`](../../../custom_components/thermotwin/starter_learning.py#L42) · [REQ-PLN-0034](gesamt.md#REQ-PLN-0034) · [REQ-PLN-0042](gesamt.md#REQ-PLN-0042) · [ADR-0009](gesamt.md#ADR-0009)
- custom_components/thermotwin/starter_learning.py · [`forecasts`](../../../custom_components/thermotwin/starter_learning.py#L178) · [REQ-PLN-0034](gesamt.md#REQ-PLN-0034) · [ADR-0009](gesamt.md#ADR-0009)
- custom_components/thermotwin/starter_model.py · [`_episode`](../../../custom_components/thermotwin/starter_model.py#L82) · [REQ-PLN-0033](gesamt.md#REQ-PLN-0033) · [ADR-0009](gesamt.md#ADR-0009)
- custom_components/thermotwin/starter_model.py · [`_model`](../../../custom_components/thermotwin/starter_model.py#L114) · [REQ-PLN-0033](gesamt.md#REQ-PLN-0033) · [ADR-0009](gesamt.md#ADR-0009)
- custom_components/thermotwin/starter_model.py · [`_observation`](../../../custom_components/thermotwin/starter_model.py#L35) · [REQ-PLN-0033](gesamt.md#REQ-PLN-0033) · [ADR-0009](gesamt.md#ADR-0009)
- custom_components/thermotwin/starter_model.py · [`fit`](../../../custom_components/thermotwin/starter_model.py#L157) · [REQ-PLN-0033](gesamt.md#REQ-PLN-0033) · [ADR-0009](gesamt.md#ADR-0009)
- custom_components/thermotwin/starter_model.py · [`initial`](../../../custom_components/thermotwin/starter_model.py#L152) · [REQ-PLN-0033](gesamt.md#REQ-PLN-0033) · [ADR-0009](gesamt.md#ADR-0009)
- custom_components/thermotwin/starter_model.py · [`predict`](../../../custom_components/thermotwin/starter_model.py#L201) · [REQ-PLN-0034](gesamt.md#REQ-PLN-0034) · [ADR-0009](gesamt.md#ADR-0009)
- custom_components/thermotwin/targets.py · [`Band`](../../../custom_components/thermotwin/targets.py#L25) · [SCH-02](gesamt.md#SCH-02) · [SCH-03](gesamt.md#SCH-03) · [COM-01](gesamt.md#COM-01) · [ADR-0007](gesamt.md#ADR-0007)
- custom_components/thermotwin/targets.py · [`TargetResolver.base`](../../../custom_components/thermotwin/targets.py#L233) · [SCH-04](gesamt.md#SCH-04) · [TIM-01](gesamt.md#TIM-01) · [TIM-02](gesamt.md#TIM-02)
- custom_components/thermotwin/targets.py · [`TargetResolver.changes`](../../../custom_components/thermotwin/targets.py#L245) · [SCH-04](gesamt.md#SCH-04) · [TIM-01](gesamt.md#TIM-01) · [TIM-02](gesamt.md#TIM-02)
- custom_components/thermotwin/targets.py · [`TargetResolver.resolve`](../../../custom_components/thermotwin/targets.py#L290) · [OVR-02](gesamt.md#OVR-02) · [OVR-03](gesamt.md#OVR-03) · [OVR-04](gesamt.md#OVR-04) · [COM-04](gesamt.md#COM-04) · [COM-06](gesamt.md#COM-06) · [REQ-COM-0100](gesamt.md#REQ-COM-0100) · [REQ-COM-0101](gesamt.md#REQ-COM-0101)
- custom_components/thermotwin/targets.py · [`prepare_overrides`](../../../custom_components/thermotwin/targets.py#L150) · [OVR-02](gesamt.md#OVR-02) · [OVR-03](gesamt.md#OVR-03) · [OVR-04](gesamt.md#OVR-04) · [COM-04](gesamt.md#COM-04) · [COM-06](gesamt.md#COM-06) · [REQ-COM-0100](gesamt.md#REQ-COM-0100) · [REQ-COM-0101](gesamt.md#REQ-COM-0101)
- custom_components/thermotwin/thermal_air.py · [`AirNetwork`](../../../custom_components/thermotwin/thermal_air.py#L145) · [AIR-07](gesamt.md#AIR-07) · [MAT-03](gesamt.md#MAT-03)
- custom_components/thermotwin/thermal_air.py · [`RoomLink`](../../../custom_components/thermotwin/thermal_air.py#L61) · [MOD-02](gesamt.md#MOD-02) · [MAT-01](gesamt.md#MAT-01) · [MAT-05](gesamt.md#MAT-05)
- custom_components/thermotwin/thermal_air.py · [`RoomVolume`](../../../custom_components/thermotwin/thermal_air.py#L29) · [AIR-07](gesamt.md#AIR-07)
- custom_components/thermotwin/thermal_air.py · [`RoomVolume.from_geometry`](../../../custom_components/thermotwin/thermal_air.py#L35) · [MAT-04](gesamt.md#MAT-04)
- custom_components/thermotwin/thermal_air.py · [`reachable`](../../../custom_components/thermotwin/thermal_air.py#L216) · [MAT-06](gesamt.md#MAT-06)
- custom_components/thermotwin/thermal_air.py · [`resolve_network`](../../../custom_components/thermotwin/thermal_air.py#L155) · [MOD-02](gesamt.md#MOD-02) · [MAT-01](gesamt.md#MAT-01) · [MAT-05](gesamt.md#MAT-05)
- custom_components/thermotwin/thermal_model.py · [`EnergyCalibration`](../../../custom_components/thermotwin/thermal_model.py#L276) · [PHY-04](gesamt.md#PHY-04) · [ENE-05](gesamt.md#ENE-05)
- custom_components/thermotwin/thermal_model.py · [`FloorThermal`](../../../custom_components/thermotwin/thermal_model.py#L87) · [MOD-01](gesamt.md#MOD-01) · [MOD-04](gesamt.md#MOD-04)
- custom_components/thermotwin/thermal_model.py · [`SolarGain`](../../../custom_components/thermotwin/thermal_model.py#L45) · [MOD-05](gesamt.md#MOD-05)
- custom_components/thermotwin/thermal_model.py · [`ThermalBoundary`](../../../custom_components/thermotwin/thermal_model.py#L101) · [MOD-03](gesamt.md#MOD-03)
- custom_components/thermotwin/thermal_model.py · [`ThermalDisturbances`](../../../custom_components/thermotwin/thermal_model.py#L121) · [WAT-06](gesamt.md#WAT-06)
- custom_components/thermotwin/thermal_model.py · [`ThermalModel._network`](../../../custom_components/thermotwin/thermal_model.py#L590) · [AIR-07](gesamt.md#AIR-07) · [MOD-02](gesamt.md#MOD-02) · [WAT-04](gesamt.md#WAT-04) · [WAT-06](gesamt.md#WAT-06)
- custom_components/thermotwin/thermal_model.py · [`ThermalModel._tracer_balance`](../../../custom_components/thermotwin/thermal_model.py#L778) · [AIR-07](gesamt.md#AIR-07)
- custom_components/thermotwin/thermal_model.py · [`ThermalModel._water_load`](../../../custom_components/thermotwin/thermal_model.py#L811) · [MOD-04](gesamt.md#MOD-04)
- custom_components/thermotwin/thermal_model.py · [`ThermalModel.advance`](../../../custom_components/thermotwin/thermal_model.py#L841) · [PHY-01](gesamt.md#PHY-01) · [PHY-03](gesamt.md#PHY-03) · [WAT-06](gesamt.md#WAT-06)
- custom_components/thermotwin/thermal_model.py · [`ThermalModel.observation`](../../../custom_components/thermotwin/thermal_model.py#L580) · [PHY-03](gesamt.md#PHY-03)
- custom_components/thermotwin/thermal_model.py · [`ThermalState`](../../../custom_components/thermotwin/thermal_model.py#L191) · [MOD-01](gesamt.md#MOD-01) · [MOD-04](gesamt.md#MOD-04)
- custom_components/thermotwin/thermal_model.py · [`default_model`](../../../custom_components/thermotwin/thermal_model.py#L1011) · [MOD-04](gesamt.md#MOD-04)
- custom_components/thermotwin/thermal_solver.py · [`LinearBalance`](../../../custom_components/thermotwin/thermal_solver.py#L41) · [PHY-02](gesamt.md#PHY-02) · [MAT-02](gesamt.md#MAT-02)
- custom_components/thermotwin/thermal_water.py · [`HeatingCircuit`](../../../custom_components/thermotwin/thermal_water.py#L30) · [PWM-03](gesamt.md#PWM-03) · [WAT-01](gesamt.md#WAT-01) · [WAT-02](gesamt.md#WAT-02) · [WAT-03](gesamt.md#WAT-03)
- custom_components/thermotwin/thermal_water.py · [`NaturalCirculation`](../../../custom_components/thermotwin/thermal_water.py#L91) · [WAT-04](gesamt.md#WAT-04)
- custom_components/thermotwin/thermal_water.py · [`PipeSensor`](../../../custom_components/thermotwin/thermal_water.py#L13) · [WAT-04](gesamt.md#WAT-04) · [WAT-05](gesamt.md#WAT-05)
- custom_components/thermotwin/thermal_water.py · [`ThermalControls`](../../../custom_components/thermotwin/thermal_water.py#L60) · [ENE-04](gesamt.md#ENE-04)
- custom_components/thermotwin/thermal_water.py · [`allocate_flows`](../../../custom_components/thermotwin/thermal_water.py#L109) · [HYD-03](gesamt.md#HYD-03) · [WAT-02](gesamt.md#WAT-02) · [WAT-03](gesamt.md#WAT-03)
- custom_components/thermotwin/thermal_water.py · [`pipe_step`](../../../custom_components/thermotwin/thermal_water.py#L148) · [WAT-04](gesamt.md#WAT-04) · [WAT-05](gesamt.md#WAT-05)
- custom_components/thermotwin/virtual_handover.py · [`outage_trial`](../../../custom_components/thermotwin/virtual_handover.py#L41) · [SET-07](gesamt.md#SET-07) · [ADR-0008](gesamt.md#ADR-0008)
- custom_components/thermotwin/virtual_handover.py · [`prepare_handover`](../../../custom_components/thermotwin/virtual_handover.py#L59) · [SET-07](gesamt.md#SET-07) · [ADR-0008](gesamt.md#ADR-0008)
- custom_components/thermotwin/virtual_handover.py · [`verify_bindings`](../../../custom_components/thermotwin/virtual_handover.py#L7) · [SET-07](gesamt.md#SET-07) · [ADR-0008](gesamt.md#ADR-0008)
- scripts/benchmark_compute.py · [`benchmark`](../../../scripts/benchmark_compute.py#L239) · [NFR-01](gesamt.md#NFR-01)
- scripts/history_import.py · [`import_history`](../../../scripts/history_import.py#L157) · [HIS-01](gesamt.md#HIS-01) · [HIS-02](gesamt.md#HIS-02) · [NFR-02](gesamt.md#NFR-02)
- scripts/observe_report.py · [`export_report`](../../../scripts/observe_report.py#L118) · [HIS-08](gesamt.md#HIS-08)
- scripts/pilot_report.py · [`evaluate_site`](../../../scripts/pilot_report.py#L157) · [SET-07](gesamt.md#SET-07) · [ENE-04](gesamt.md#ENE-04) · [ENE-07](gesamt.md#ENE-07) · [ADR-0008](gesamt.md#ADR-0008)
- scripts/pilot_report.py · [`handover_checks`](../../../scripts/pilot_report.py#L108) · [SET-07](gesamt.md#SET-07) · [ARC-03](gesamt.md#ARC-03) · [ARC-04](gesamt.md#ARC-04) · [ADR-0008](gesamt.md#ADR-0008)
- scripts/release_bundle.py · [`bundle`](../../../scripts/release_bundle.py#L17) · [NFR-06](gesamt.md#NFR-06)
- scripts/stage_compute_app.py · [`stage`](../../../scripts/stage_compute_app.py#L10) · [ARC-01](gesamt.md#ARC-01) · [ADR-0006](gesamt.md#ADR-0006)
