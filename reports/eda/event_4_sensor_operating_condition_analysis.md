# Event 4 — Sensor and Operating-Condition Analysis

**Dataset:** MetroPT-3 air compressor  
**Documented event start:** 15 July 2020, 14:30  
**Healthy reference:** 1 February–10 April 2020

## Scope

This report records the sensor, operating-state, temporal and operational-indicator behaviour observed around Event 4. It is a retrospective analysis of one documented event. The results describe event-associated changes and candidate condition-monitoring indicators; they do not establish a causal mechanism.

## 1. Data windows

The original dataset was preserved and separate subsets were used for the healthy reference, pre-event windows and event period.

| Period | Time window | Observations |
|---|---|---:|
| Healthy baseline | 1 Feb – 10 Apr 2020 | 515,619 |
| 48–24 hours | 13 Jul 14:30 – 14 Jul 14:30 | 5,939 |
| 24–2 hours | 14 Jul 14:30 – 15 Jul 12:30 | 5,459 |
| Final 2 hours | 15 Jul 12:30 – 15 Jul 14:30 | 726 |
| Failure period | From 15 Jul 14:30 | 1,621 |

The final two-hour window contained 726 observations, with timestamps ranging from 12:30:05 to 14:29:51.

## 2. Sensor relationships and operating state

The seven analogue channels examined were TP2, TP3, H1, DV_pressure, Reservoirs, Motor_current and Oil_temperature.

### 2.1 Selected correlation observations

- TP2–H1 correlation was -0.960 during healthy operation, weakened to -0.765 in the 48–24-hour period, then was -0.968 and -0.970 in the later windows.
- TP3–Reservoirs correlation remained approximately 0.99999 across all periods.
- TP2–Motor_current correlation increased from 0.682 in the healthy reference to 0.997 in the final two hours.
- H1–Motor_current correlation changed from -0.576 in the healthy reference to -0.975 in the final two hours.

These observations indicate changes in the relationships between pressure, electrical and temperature measurements. Correlation describes association, not causation. The near-perfect TP3–Reservoirs relationship also suggests substantial overlap between these two channels.

### 2.2 COMP operating-state counts

| Period | COMP = 1 | COMP = 0 |
|---|---:|---:|
| Healthy | 455,770 | 59,849 |
| 48–24 hours | 4,990 | 949 |
| 24–2 hours | 3,500 | 1,959 |
| Final 2 hours | 257 | 469 |
| Failure | 42 | 1,579 |

The `COMP = 1` count decreased substantially in the final two hours, when `COMP = 0` became the more frequent state. During the documented failure period, `COMP = 0` accounted for nearly all observations. Operating state is therefore important context when interpreting changes in sensor variability.

## 3. Rolling variability

Five-minute and ten-minute rolling standard deviations were calculated for the seven analogue channels.

### 3.1 Five-minute rolling variability

The following values are the reported mean rolling standard deviations.

| Sensor | Healthy | 48–24 h | 24–2 h | Final 2 h | Failure |
|---|---:|---:|---:|---:|---:|
| TP2 | 1.087 | 1.301 | 3.763 | 3.904 | 0.364 |
| TP3 | 0.211 | 0.265 | 0.518 | 0.523 | 0.102 |
| H1 | 1.132 | 1.366 | 3.691 | 3.655 | 0.081 |
| Reservoirs | 0.210 | 0.264 | 0.517 | 0.522 | 0.102 |
| Motor_current | 0.764 | 0.925 | 1.056 | 0.918 | 0.113 |
| Oil_temperature | 1.157 | 1.490 | 1.597 | 1.676 | 0.292 |
| DV_pressure | 0.0284 | 0.0291 | 0.0746 | 0.0836 | 0.0011 |

During the pre-event periods, variability increased in several channels:
- TP2 increased from 1.087 in the healthy reference to 3.904 in the final two hours.
- TP3 increased from 0.211 to 0.523.
- H1 increased from 1.132 to 3.655.
- Reservoirs increased from 0.210 to 0.522.
- Oil_temperature increased from 1.157 to 1.676.
- DV_pressure increased from 0.0284 to 0.0836.
- Motor_current rose to 1.056 in the 24–2-hour window and then declined slightly to 0.918 in the final two hours.

During the failure period, the reported rolling variability dropped substantially across all seven channels.

### 3.2 Ten-minute rolling variability

| Sensor | Healthy | 48–24 h | 24–2 h | Final 2 h | Failure |
|---|---:|---:|---:|---:|---:|
| Motor_current | 1.255 | 1.532 | 1.235 | 1.069 | 0.142 |
| Oil_temperature | 1.958 | 2.514 | 1.931 | 2.006 | 0.417 |
| DV_pressure | 0.0385 | 0.0400 | 0.1012 | 0.1215 | 0.0011 |

The ten-minute analysis also shows a marked reduction in variability during the failure period. DV_pressure increased in the final two pre-event windows before falling to 0.0011 during failure. Motor_current and Oil_temperature show different period-to-period movements from their five-minute results, demonstrating that variability summaries depend on the rolling-window size.

### 3.3 Variability interpretation

Event 4 shows increased variability across several channels before the event, followed by a substantial reduction during the failure period. This differs from Event 1, where a sustained variability reduction was identified before the documented event. The direction of variability change is therefore not consistent across the four analysed events.

## 4. ACF and periodicity

ACF was calculated for a 24-hour healthy reference and the 24-hour period immediately before Event 4. The procedure sorted observations by timestamp, resampled sensor readings to one-minute frequency using the median, and examined lags from 1 to 360 minutes.

### 4.1 Sensor-wise observations

- **TP2:** Pre-event ACF showed more pronounced recurring oscillations than the healthy reference, particularly at shorter lags.
- **TP3:** Pre-event ACF showed stronger alternating positive and negative peaks.
- **H1:** Pre-event ACF showed more pronounced oscillatory behaviour than the healthy reference.
- **DV_pressure:** A slowly decreasing autocorrelation pattern was observed rather than pronounced recurring oscillations; the healthy and pre-event curves remained relatively similar.
- **Reservoirs:** Pre-event ACF showed pronounced recurring fluctuations.
- **Motor_current:** Pre-event ACF showed stronger recurring oscillations than the healthy reference.
- **Oil_temperature:** The healthy ACF decayed gradually, whereas the pre-event ACF showed pronounced oscillations and lower autocorrelation across much of the lag range.

The plots indicate changes in temporal dependence and recurring behaviour across several channels. Exact cycle durations and cycle regularity were not established from these plots alone.

## 5. Operational indicator families

Eight indicator families were examined. The MPG/LPS activation-frequency family contains separate MPG and LPS values; the Caudal indicator is the HIGH-state occupancy of the binary `Caudal_impulses` signal.

### 5.1 Compressor duty cycle

| Period | Duty cycle (%) |
|---|---:|
| Healthy | 11.600 |
| 48–24 hours | 15.966 |
| 24–2 hours | 35.868 |
| Final 2 hours | 64.578 |

The reported duty cycle increased across the pre-event periods. The final value was approximately 5.57 times the healthy reference.

### 5.2 Compressor starts per hour

| Period | Starts per hour |
|---|---:|
| Healthy | 2.015 |
| 48–24 hours | 2.660 |
| 24–2 hours | 6.786 |
| Final 2 hours | 6.513 |

Starts per hour increased substantially, reaching 6.786 in the 24–2-hour period before decreasing slightly to 6.513 in the final two hours.

### 5.3 Average loaded duration

| Period | Average loaded duration (minutes) |
|---|---:|
| Healthy | 3.585 |
| 48–24 hours | 3.319 |
| 24–2 hours | 2.976 |
| Final 2 hours | 5.370 |

Average loaded duration decreased in the earlier pre-event windows and increased to 5.370 minutes in the final two hours. This is a non-monotonic cycle-duration change.

### 5.4 Pressure decay rate

| Period | Pressure decay rate |
|---|---:|
| Healthy | 0.09598 |
| 48–24 hours | 0.10277 |
| 24–2 hours | 0.37775 |
| Final 2 hours | 0.63338 |

Pressure decay increased substantially, reaching approximately 6.60 times the healthy-reference value in the final two hours.

### 5.5 Pressure recovery rate

| Period | Pressure recovery rate |
|---|---:|
| Healthy | 1.00598 |
| 48–24 hours | 0.99450 |
| 24–2 hours | 0.73399 |
| Final 2 hours | 0.40169 |

Pressure recovery declined across the pre-event windows. The final value was approximately 60% lower than the healthy reference.

The combined increase in the reported pressure decay rate and reduction in pressure recovery rate indicate a marked change in the calculated pressure-system dynamics.

### 5.6 Pressure tracking difference

| Period | Pressure tracking difference |
|---|---:|
| Healthy | 0.00207 |
| 48–24 hours | 0.00176 |
| 24–2 hours | 0.00212 |
| Final 2 hours | 0.00181 |

The values remained close to the healthy reference and did not show a consistent monotonic trend.

### 5.7 Caudal_impulses HIGH-state occupancy

The indicator was calculated as the percentage of observations where `Caudal_impulses == 1`.

| Period | HIGH-state occupancy (%) |
|---|---:|
| Healthy | 84.712 |
| 48–24 hours | 100.000 |
| 24–2 hours | 100.000 |
| Final 2 hours | 100.000 |

The signal reached 100.000% HIGH-state occupancy in the earliest pre-event window and remained at that value. This indicates a change in binary operating regime; it is not a direct physical airflow measurement.

### 5.8 MPG/LPS activation frequency

Activation frequency was calculated by counting 0-to-1 transitions and dividing by observation duration in hours.

**MPG**

| Period | MPG activations per hour |
|---|---:|
| Healthy | 2.01369 |
| 48–24 hours | 2.72077 |
| 24–2 hours | 6.78617 |
| Final 2 hours | 6.51266 |

MPG activation frequency increased in the pre-event periods, reaching 6.78617 per hour in the 24–2-hour period before decreasing slightly to 6.51266. These values are close to the reported starts-per-hour values, suggesting that the two measurements may be redundant or reflect related transition counts.

**LPS**

| Period | LPS activations per hour |
|---|---:|
| Healthy | 0.01310 |
| 48–24 hours | 0.06046 |
| 24–2 hours | 0 |
| Final 2 hours | 0 |

LPS activation frequency increased in the 48–24-hour window and then became zero in the later windows. It does not show a consistent progressive pattern.

## 6. Consolidated operational results

| Indicator component | Healthy | 48–24 h | 24–2 h | Final 2 h |
|---|---:|---:|---:|---:|
| Duty cycle | 11.600 | 15.966 | 35.868 | 64.578 |
| Starts per hour | 2.015 | 2.660 | 6.786 | 6.513 |
| Average loaded duration | 3.585 | 3.319 | 2.976 | 5.370 |
| Pressure decay | 0.09598 | 0.10277 | 0.37775 | 0.63338 |
| Pressure recovery | 1.00598 | 0.99450 | 0.73399 | 0.40169 |
| Pressure tracking difference | 0.00207 | 0.00176 | 0.00212 | 0.00181 |
| HIGH-state occupancy | 84.712 | 100 | 100 | 100 |
| MPG activation/hour | 2.014 | 2.721 | 6.786 | 6.513 |
| LPS activation/hour | 0.0131 | 0.0605 | 0 | 0 |

## 7. Event-specific interpretation

The strongest operational changes reported for Event 4 were:
- Duty cycle increased from 11.600 to 64.578.
- Pressure decay rate increased from 0.09598 to 0.63338.
- Pressure recovery rate decreased from 1.00598 to 0.40169.
- Starts per hour increased from 2.015 to 6.786 in the 24–2-hour period and remained elevated at 6.513 in the final two hours.
- MPG activation frequency followed a similar increase, while LPS did not show a consistent pattern.
- `Caudal_impulses` HIGH-state occupancy reached 100.000% in the first pre-event window.
- Several analogue channels showed increased variability before the event and a marked reduction during the documented failure period.

The combined pressure-rate changes and duty-cycle increase are the clearest operational observations in this event. The other indicators provide supporting context and should not be treated as independent evidence without further analysis.

## 8. Interpretation notes

- Sensor correlations are descriptive and do not establish causality.
- Operating-state distribution changes can affect rolling sensor variability and should be considered when interpreting it.
- Five-minute and ten-minute rolling statistics capture different time scales and need not move in the same direction.
- ACF plots show changes in temporal dependence; this report does not assign exact cycle durations from them.
- `Caudal_impulses` HIGH-state occupancy is a binary-state measure, not a physical airflow percentage.
- MPG activation frequency is close to starts per hour and may be redundant.
- These are retrospective event observations; no alarm timing from the deployed anomaly-monitoring model is inferred.

## 9. Event 4 conclusion

Event 4 showed a marked change in compressor operating behaviour before the documented event. The most prominent operational observations were the increase in duty cycle, increase in the reported pressure decay rate and reduction in pressure recovery rate. Sensor relationships and temporal patterns also changed, while rolling variability increased in several channels before dropping substantially during the failure period.

The event demonstrates that the direction and timing of sensor-variability changes are not uniform across events. Its measurements are retained as retrospective EDA findings and candidate condition-monitoring descriptors, not as a universal failure signature.
