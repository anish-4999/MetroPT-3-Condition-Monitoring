# MetroPT-3 — Cross-Event EDA Summary

## Purpose and scope

This document consolidates the retrospective sensor and operating-condition analysis for the four documented MetroPT-3 air-compressor events. The event reports examine what changed in the recorded data before and during each event.

This is **exploratory, retrospective EDA**. It identifies event-associated patterns and candidate condition-monitoring indicators. It does not establish a universal failure signature or prove causation.

The four event reports are:

1. [Event 1 — Sensor and Operating-Condition Analysis](event_1_sensor_operating_condition_analysis.md)
2. [Event 2 — Sensor and Operating-Condition Analysis](event_2_sensor_operating_condition_analysis.md)
3. [Event 3 — Sensor and Operating-Condition Analysis](event_3_sensor_operating_condition_analysis.md)
4. [Event 4 — Sensor and Operating-Condition Analysis](event_4_sensor_operating_condition_analysis.md)

## Analysis framework

The seven analogue sensors examined across the event investigations were:

- `TP2`
- `TP3`
- `H1`
- `DV_pressure`
- `Reservoirs`
- `Motor_current`
- `Oil_temperature`

The investigations included sensor time-series review, sensor correlation, five-minute and ten-minute rolling variability, operating-state analysis, ACF/periodicity where reported, and eight operational-indicator families.

The pre-event comparisons generally used a healthy reference and three windows: 48–24 hours, 24–2 hours and the final 2 hours before the documented event. Event-specific observation counts and exact windows are retained in the individual reports.

## 1. Cross-event sensor-variability findings

| Event | Main observed pattern |
|---|---|
| Event 1 — 18 April 2020 | A sustained reduction in variability was identified across all seven analogue channels before the documented event. The first sustained collapse identified in the EDA occurred at 17 April 2020, 09:30:51, approximately 14 hours 29 minutes before the documented start. |
| Event 2 — 29 May 2020, 23:30 | Rolling variability did not show a consistent decreasing pattern. Sensor-specific behaviour and periodic operating fluctuations produced mixed results. |
| Event 3 — June 2020 (project event log: 5 June 2020, 10:00) | Mixed behaviour: five-minute variability declined for some pressure-related channels and increased for H1, Motor_current and Oil_temperature; ten-minute results showed a different pattern for several channels. |
| Event 4 — 15 July 2020, 14:30 | Several channels showed elevated rolling variability before the event; variability then dropped substantially during the failure period. |

**Cross-event interpretation:** The direction of rolling variability is not consistent across the four events. Event 1's pre-event reduction should not be promoted as a universal rule. Event 4, in particular, showed increased variability before the event and a collapse during the event. Event 2 and Event 3 also showed sensor-dependent or window-dependent patterns.

## 2. Selected sensor-relationship findings

| Event | Selected observations |
|---|---|
| Event 2 | TP2–H1: -0.976; TP2–DV_pressure: +0.911; TP2–Motor_current: +0.907; TP3–Reservoirs: +1.000; Oil_temperature–Motor_current: +0.882. |
| Event 3 | TP2–Motor_current increased from 0.801 (healthy) to 0.948 (final 2 h); H1–Oil_temperature changed from -0.020 to 0.822; DV_pressure–Oil_temperature changed from 0.654 to 0.846 between healthy and final 2 h. TP3–Reservoirs remained 1.000 across the reported periods. |
| Event 4 | TP2–Motor_current increased from 0.682 (healthy) to 0.997 (final 2 h); H1–Motor_current changed from -0.576 to -0.975; TP3–Reservoirs remained approximately 0.99999. |

These values show that relationships between channels can change substantially around some events. Correlation is descriptive, not causal. The very strong TP3–Reservoirs relationship across multiple events also indicates potential feature overlap.

## 3. ACF and periodicity findings

- **Event 2:** Reported healthy-to-pre-event cycle estimates changed from 35 to 20 minutes for TP3, 24 to 18 minutes for Motor_current, 25 to 21 minutes for Oil_temperature, 13 to 20 minutes for H1, and 15 to 14 minutes for TP2. The direction was sensor-dependent.
- **Event 3:** ACF plots showed recurring patterns for selected channels. The later peak-extraction output reported median intervals of 28 minutes for TP3 and Reservoirs, 19.5 minutes for Motor_current and 73 minutes for Oil_temperature. An earlier extraction pass produced different averages (24.69 minutes for TP3/Reservoirs and Motor_current, and 26.67 minutes for Oil_temperature). Both outputs are documented separately; a single definitive cycle estimate is not selected.
- **Event 4:** ACF curves changed for several channels, with more pronounced oscillatory behaviour in TP2, TP3, H1, Reservoirs and Motor_current. Exact cycle durations were not established from these plots.
- **Event 1:** The report's principal sensor-time-series finding was the sustained multi-sensor variability collapse; no separate quantified ACF cycle table was included in the event report.

ACF observations indicate differences in temporal structure. They should not be treated as direct evidence of a failure mechanism or as independent alarm rules without additional validation.

## 4. Cross-event operational-indicator comparison

The table below highlights selected values from the event reports. Units and calculation definitions follow the event-specific reports. Values should be compared with care because the observation windows, operating-state composition and summary procedures are not identical in every event.

| Indicator | Event 1 | Event 2 | Event 3 | Event 4 |
|---|---|---|---|---|
| Duty cycle | 11.60% healthy → 0.00% final 2 h | 11.60% healthy → 22.84% final 2 h | 11.600% healthy; 10.564% at 24–2 h; 19.163% final 2 h | 11.600% healthy → 64.578% final 2 h |
| Starts per hour | 2.015 healthy → 0.000 final 2 h | 2.01 healthy; 2.92 at 48–24 h; 2.68 at 24–2 h; 2.50 final 2 h | 2.015 healthy → 3.006 final 2 h | 2.015 healthy; peak 6.786 at 24–2 h; 6.513 final 2 h |
| Average loaded duration | 3.585 min healthy; final 2 h `NaN` | 3.58 min healthy → 5.32 min final 2 h | 3.585 min healthy; 2.048 min at 24–2 h; 3.664 min final 2 h | 3.585 min healthy → 5.370 min final 2 h |
| Pressure decay | 0.09598 healthy → 0.00000 final 2 h | Non-monotonic; 0.09598 healthy, 0.08560 final 2 h | 0.09598 healthy → 0.09443 final 2 h | 0.09598 healthy → 0.63338 final 2 h |
| Pressure recovery | 1.00598 healthy; final 2 h `NaN` | 1.00598 healthy → 0.61160 final 2 h | 1.00598 healthy → 0.83272 final 2 h | 1.00598 healthy → 0.40169 final 2 h |
| Pressure tracking / difference | Standard deviation: 0.0027 healthy → 0.0000 final 2 h | No independent progressive numerical conclusion in report | 0.00207 healthy → 0.00169 final 2 h | 0.00207 healthy; 0.00181 final 2 h |
| `Caudal_impulses` HIGH-state occupancy | 84.712% healthy; 100.000% at 48–24 h; then 86.641% and 78.559% | 84.712% healthy → 97.299% → 100.000% → 100.000% | 84.712% healthy → 100.000% from 48–24 h onward | 84.712% healthy → 100.000% from 48–24 h onward |
| MPG activation/hour | 2.014 healthy → 51.579 final 2 h | No separate numeric series reported in Event 2 report | 2.014 healthy; 2.864 at 24–2 h; 2.505 final 2 h | 2.01369 healthy; 6.78617 at 24–2 h; 6.51266 final 2 h |
| LPS activation/hour | 0.0131 healthy; 0.0000 final 2 h | No separate numeric series reported in Event 2 report | 0.01310 healthy → 0 in all pre-event windows | 0.01310 healthy; 0.06046 at 48–24 h; 0 in later windows |

### What is reasonably consistent?

- Pressure recovery decreased across the pre-event windows in Events 2, 3 and 4, though the magnitude and reliability of the final estimates differ. Event 1's final recovery estimate was unavailable (`NaN`).
- `Caudal_impulses` HIGH-state occupancy changed markedly in Events 2, 3 and 4. Event 1 showed a non-monotonic pattern. This is binary signal occupancy, not a calibrated airflow measure.
- Duty cycle and cycling indicators changed in all four events, but the direction and progression differed.
- MPG/LPS activation patterns were event-dependent. MPG activation in particular rose sharply in Events 1 and 4, while Event 3 showed a smaller rise followed by a decline. Event 2's report did not provide a separate numeric MPG/LPS series.

## 5. Interpretation of the eight indicator families

The eight operational-indicator families used in the analysis were:

1. Compressor duty cycle.
2. Compressor starts per hour.
3. Average loaded duration.
4. Pressure decay rate.
5. Pressure recovery rate.
6. Pressure tracking difference.
7. `Caudal_impulses` HIGH-state occupancy.
8. MPG/LPS activation frequency.

**Counting note:** The MPG/LPS activation-frequency family contains two separately reported numeric series. Detailed tables therefore display nine component rows across the eight named indicators. Do not describe these as nine independent indicators.

## 6. Overall EDA conclusions

1. No single sensor-variability direction was common to all four events. Event 1 showed a pre-event collapse; Event 4 showed increased variability before the event and a collapse during it; Events 2 and 3 showed mixed channel- and window-dependent patterns.
2. Operating-state context matters. Changes in `COMP` and `DV_eletric` can influence sensor distributions and derived operating indicators.
3. Some sensor channels are strongly correlated, especially TP3 and Reservoirs. Highly correlated inputs may carry overlapping information.
4. ACF results show that compressor periodic behaviour can change, but the detailed patterns and extracted cycle estimates vary by event and sensor.
5. Several operational indicators changed before documented events, but no single indicator followed the same direction and timing in every event.
6. `Caudal_impulses` is treated as a binary signal in these analyses. HIGH-state occupancy must not be described as physical airflow percentage.
7. Missing or unavailable calculations (`NaN`) must not be replaced with zero.

## 7. Relationship to the implemented anomaly-monitoring prototype

The EDA described in these reports is separate from the final unsupervised model evaluation. The deployed prototype learns a representation of healthy operating data and computes anomaly scores on subsequent windows. Its binary hybrid warning indicates persistent abnormal behaviour under the selected anomaly rules; it is not a confirmed failure label and does not mean that a failure will occur.

The four event reports describe historical event-associated behaviour. They are not an independent prospective evaluation of the deployed monitoring system.

The retrospective model evaluation is documented separately in the project's Model Performance page and README. Do not treat an EDA-observed change point as if it were a warning emitted by the final deployed model.
