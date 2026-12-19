# Event 1 — Sensor and Operating-Condition Analysis

**Dataset:** MetroPT-3 air compressor  
**Documented event:** Air leak; high-stress classification  
**Event interval:** 18 April 2020, 00:00–23:59  
**Maintenance report:** No maintenance report was available for independent confirmation.

## Scope

This report records the sensor and operating-condition changes observed around Event 1. It is a retrospective analysis of one documented event. The observations identify event-associated patterns and candidate condition-monitoring indicators; the physical mechanism is not established.

## 1. Healthy reference and methods

The healthy reference period was **1 February–10 April 2020**, containing **515,619 observations**. Ten-minute rolling means and standard deviations were calculated to characterise sensor variability. The following fifth-percentile healthy variability values were recorded:

| Feature | Healthy 5th percentile |
|---|---:|
| TP2 rolling standard deviation | 0.00086 |
| TP3 rolling standard deviation | 0.10707 |
| Motor current rolling standard deviation | 0.00069 |

The seven analogue channels examined were TP2, TP3, H1, DV_pressure, Reservoirs, Motor_current and Oil_temperature. Five-minute and ten-minute rolling variability, operating-state signals and eight operational-indicator families were also examined.

The pre-event comparison periods were:

| Period | Time window |
|---|---|
| Healthy | 1 February–10 April 2020 |
| 48–24 hours | 16 April 00:00–17 April 00:00 |
| 24–2 hours | 17 April 00:00–17 April 22:00 |
| Final 2 hours | 17 April 22:00–18 April 00:00 |

## 2. Sensor behaviour and variability

### 2.1 Simultaneous reduction in sensor variability

The sensor plots showed an unusually sustained reduction in variability across all seven analogue readings before the documented event. The first sustained collapse identified in the analysis was **17 April 2020, 09:30:51**. The detection criterion used five consecutive readings below the established healthy variability thresholds.

The recorded standard deviations before and after the change, while `COMP = 1`, were:

| Sensor | Before collapse (`COMP = 1`) | After collapse (`COMP = 1`) |
|---|---:|---:|
| TP2 standard deviation | 0.001515 | 0 |
| TP3 standard deviation | 0.412918 | 0 |
| Motor current standard deviation | 0.001345 | 0 |

Zero-variability behaviour was also observed within `COMP = 0`. The collapse was present while `COMP = 1` remained active, so the observed pattern cannot be explained solely by a transition from loaded to offloaded operation.

The precise physical cause is not established. A real operating-condition change, measurement freezing or a sensor/data issue cannot be distinguished from this analysis alone.

### 2.2 Sensor relationships and rolling variability

The most notable cross-channel observation was the simultaneous variability reduction across the seven analogue sensors. Five-minute and ten-minute rolling analyses supported the persistence of the change rather than an isolated fluctuation. The pressure difference `TP3 − Reservoirs` also became progressively less variable, as quantified in Section 4.

## 3. Operating-state analysis

The relationship between `COMP` and `DV_eletric` was examined.

**Final two hours before the event**

| COMP | DV_eletric = 0 |
|---:|---:|
| 0 | 128 |
| 1 | 469 |

**During the documented event**

| COMP | DV_eletric = 0 | DV_eletric = 1 |
|---:|---:|---:|
| 0 | 20 | 8,566 |
| 1 | 71 | 0 |

All observations in the final two-hour pre-event window had `DV_eletric = 0`. During the documented event, observations were predominantly `COMP = 0` and `DV_eletric = 1`. This operating-state pattern differs from the reported patterns in Events 2 and 3 and should be treated as event-specific rather than assumed to be a common signature.

## 4. Operational indicator analysis

The eight named indicators were examined: duty cycle, starts per hour, average loaded duration, pressure decay rate, pressure recovery rate, pressure tracking difference, Caudal_impulses HIGH-state occupancy, and MPG/LPS activation frequency. MPG and LPS are shown as separate numeric series, so the detailed numerical summary contains nine component rows.

### 4.1 Duty cycle

| Period | Duty cycle (%) |
|---|---:|
| Healthy | 11.60 |
| 48–24 hours | 9.64 |
| 24–2 hours | 2.30 |
| Final 2 hours | 0.00 |

The calculated duty cycle declined from 11.60% in the healthy reference to 0.00% in the final two hours. This is an observed change in the implemented loaded-state measure; its interpretation depends on the `COMP`/`DV_eletric` state definitions.

### 4.2 Compressor starts per hour

| Period | Starts per hour |
|---|---:|
| Healthy | 2.015 |
| 48–24 hours | 2.125 |
| 24–2 hours | 0.455 |
| Final 2 hours | 0.000 |

The rate was close to the healthy value in the 48–24-hour period, then decreased to 0.455 and 0.000 in the later windows.

### 4.3 Average loaded duration

| Period | Average loaded duration (minutes) |
|---|---:|
| Healthy | 3.585 |
| 48–24 hours | 2.343 |
| 24–2 hours | 2.313 |
| Final 2 hours | NaN |

The average duration decreased in the measured pre-event windows. `NaN` in the final two hours means that no qualifying loaded cycle was available for this calculation; it must not be interpreted as zero minutes.

### 4.4 Pressure decay and recovery rates

| Period | Pressure decay rate | Pressure recovery rate |
|---|---:|---:|
| Healthy | 0.09598 | 1.00598 |
| 48–24 hours | 0.08020 | 0.83707 |
| 24–2 hours | 0.00112 | 1.08400 |
| Final 2 hours | 0.00000 | NaN |

Both calculated rates changed across the periods. The decay-rate values became smaller, but this must not be read directly as improved air retention: the calculation depends on qualifying observations and operating state. The final recovery-rate `NaN` indicates that a qualifying recovery measurement was unavailable.

### 4.5 Pressure tracking difference

The pressure difference was defined as:

\[
\text{Pressure Difference} = TP3 - Reservoirs
\]

| Period | Mean | Median | Standard deviation |
|---|---:|---:|---:|
| Healthy | -0.0006 | 0.0000 | 0.0027 |
| 48–24 hours | 0.0004 | 0.0000 | 0.0019 |
| 24–2 hours | 0.0000 | 0.0000 | 0.0011 |
| Final 2 hours | 0.0000 | 0.0000 | 0.0000 |

The standard deviation decreased across the reported periods, reaching zero in the final two hours. This is consistent with the broader reduction in sensor variability. It may reflect the same underlying pattern and should not automatically be treated as an independent signal.

### 4.6 Caudal_impulses HIGH-state occupancy

The signal was treated as binary and the percentage of observations equal to 1 was calculated. This is a HIGH-state occupancy measure, not a calibrated physical airflow percentage.

| Period | HIGH-state occupancy (%) |
|---|---:|
| Healthy | 84.712 |
| 48–24 hours | 100.000 |
| 24–2 hours | 86.641 |
| Final 2 hours | 78.559 |

Occupancy reached 100.000% in the 48–24-hour period and then declined. The pattern is non-monotonic.

### 4.7 MPG activation frequency

MPG activations were counted as 0-to-1 transitions and divided by observation duration in hours.

| Period | MPG activations per hour |
|---|---:|
| Healthy | 2.014 |
| 48–24 hours | 2.125 |
| 24–2 hours | 30.052 |
| Final 2 hours | 51.579 |

The activation rate rose sharply in the later pre-event periods, reaching 51.579 per hour in the final two hours. This is a marked event-specific signal; its interpretation should account for compressor operating state and the transition-counting method.

### 4.8 LPS activation frequency

LPS activation frequency was calculated using the same 0-to-1 transition method.

| Period | LPS activations per hour |
|---|---:|
| Healthy | 0.0131 |
| 48–24 hours | 0.0417 |
| 24–2 hours | 0.0455 |
| Final 2 hours | 0.0000 |

The rate increased in the first two pre-event periods and then fell to 0.0000 in the final two hours.

## 5. Consolidated numerical results

| Indicator component | Healthy | 48–24 h | 24–2 h | Final 2 h |
|---|---:|---:|---:|---:|
| Duty cycle (%) | 11.60 | 9.64 | 2.30 | 0.00 |
| Starts/hour | 2.015 | 2.125 | 0.455 | 0.000 |
| Average loaded duration (min) | 3.585 | 2.343 | 2.313 | NaN |
| Pressure decay rate | 0.09598 | 0.08020 | 0.00112 | 0.00000 |
| Pressure recovery rate | 1.00598 | 0.83707 | 1.08400 | NaN |
| Pressure difference standard deviation | 0.0027 | 0.0019 | 0.0011 | 0.0000 |
| Caudal HIGH-state occupancy (%) | 84.712 | 100.000 | 86.641 | 78.559 |
| MPG activations/hour | 2.014 | 2.125 | 30.052 | 51.579 |
| LPS activations/hour | 0.0131 | 0.0417 | 0.0455 | 0.0000 |

## 6. Event-specific interpretation

The clearest observed feature in Event 1 was the simultaneous reduction in variability across all seven analogue channels. The first sustained collapse identified by the analysis occurred at **17 April 2020, 09:30:51**, approximately **14 hours 29 minutes** before the documented event start at **18 April 2020, 00:00**.

This interval is the elapsed time between an EDA-derived change point and the documented event. It is not an alarm time generated by the deployed anomaly detector.

Other event-associated changes included:
- Lower calculated duty cycle and starts per hour in the later pre-event windows.
- A reduction in pressure-difference variability.
- A sharp rise in MPG activation frequency.
- An increase followed by disappearance of LPS activation transitions.
- Changes in pressure decay/recovery calculations, with unavailable final-window recovery data.

These features are candidate descriptors of Event 1. Some may be correlated or reflect a shared operating-state change; they should not be assumed to provide independent evidence.

## 7. Interpretation notes

- No maintenance report was available to independently verify the physical mechanism or exact event progression.
- The cause of the simultaneous sensor-variability collapse remains unconfirmed.
- Zero standard deviation can represent a real stable signal, measurement freezing or a sensor/data problem.
- Pressure-rate calculations depend on the availability of qualifying observations and operating state.
- `NaN` denotes an unavailable calculation, not a zero-valued measurement.
- The approximately 14-hour-29-minute interval is specific to this retrospective event analysis and does not establish generalisable advance warning.

## 8. Event 1 conclusion

Event 1 was characterised by a sustained, multi-sensor reduction in variability before the documented air-leak event, accompanied by changes in compressor-state indicators and digital-signal activation patterns. The pressure-difference standard deviation fell from 0.0027 in the healthy reference to 0.0000 in the final two hours; duty cycle fell from 11.60% to 0.00%; and MPG activation frequency rose from 2.014 to 51.579 per hour.

These results describe the behaviour observed in Event 1. They are retained as event-specific EDA findings for comparison with the other three events, not as a universal failure signature.
