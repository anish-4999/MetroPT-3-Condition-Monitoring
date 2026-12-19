# Event 3 — Sensor and Operating-Condition Analysis

**Dataset:** MetroPT-3 air compressor  
**Documented event:** Event 3  
**Event date:** June 2020  
**Detailed event start time:** Not specified in the source report.

## Scope

This report consolidates the sensor, temporal and operating-condition observations recorded for Event 3. It is a retrospective analysis of one documented event. The results describe changes observed in the selected pre-event periods; they do not establish a causal deterioration mechanism.

The comparison periods were the healthy reference, 48–24 hours, 24–2 hours and the final two hours before the documented event.

## 1. Sensors and correlation analysis

Seven analogue channels were examined: TP2, TP3, H1, DV_pressure, Reservoirs, Motor_current and Oil_temperature. Pearson correlation matrices were calculated for the healthy reference and the three pre-event periods.

### 1.1 Healthy-reference correlations

| Sensor pair | Correlation |
|---|---:|
| TP3 – Reservoirs | +1.000 |
| TP2 – Motor_current | +0.801 |
| TP2 – TP3 | +0.536 |
| TP2 – Reservoirs | +0.535 |
| TP3 – Motor_current | +0.424 |
| DV_pressure – Oil_temperature | +0.654 |
| H1 – DV_pressure | +0.139 |

TP3 and Reservoirs had the strongest reported healthy-reference relationship, at approximately +1.000. TP2 and Motor_current were also strongly positively correlated (+0.801).

### 1.2 Selected correlations across periods

| Sensor pair | Healthy | 48–24 h | 24–2 h | Final 2 h |
|---|---:|---:|---:|---:|
| TP3 – Reservoirs | 1.000 | 1.000 | 1.000 | 1.000 |
| TP2 – Motor_current | 0.801 | 0.807 | 0.923 | 0.948 |
| TP2 – TP3 | 0.536 | 0.522 | 0.489 | 0.657 |
| TP2 – DV_pressure | 0.007 | 0.032 | -0.073 | -0.227 |
| TP3 – Motor_current | 0.424 | 0.434 | 0.463 | 0.651 |
| TP3 – Oil_temperature | 0.210 | 0.448 | 0.819 | 0.204 |
| Reservoirs – Oil_temperature | 0.212 | 0.450 | 0.819 | 0.205 |
| H1 – DV_pressure | 0.139 | 0.159 | 0.528 | 0.576 |
| DV_pressure – Oil_temperature | 0.654 | 0.729 | 0.131 | 0.846 |
| H1 – Oil_temperature | -0.020 | -0.058 | 0.044 | 0.822 |
| H1 – TP3 | -0.007 | -0.018 | 0.048 | 0.534 |

Key observations:
- TP2–Motor_current correlation increased from 0.801 in the healthy reference to 0.948 in the final two hours.
- TP3–Reservoirs remained approximately 1.000 across all periods.
- DV_pressure–Oil_temperature changed from 0.654 to 0.729, then 0.131 and 0.846.
- H1–Oil_temperature changed from -0.020 in the healthy reference to 0.822 in the final two hours.
- TP3–Oil_temperature reached 0.819 in the 24–2-hour window before falling to 0.204 in the final two hours.

These relationships changed in a non-uniform way. They are descriptive associations, not causal effects. The final two-hour sample contained **139 observations**, which makes its correlation estimates less stable than estimates based on larger samples.

## 2. Rolling variability

Five-minute and ten-minute rolling standard deviations were compared. The values below are the reported median rolling variability for each sensor and period.

### 2.1 Five-minute rolling variability

| Sensor | Healthy | 48–24 h | 24–2 h | Final 2 h |
|---|---:|---:|---:|---:|
| TP2 | 1.5337 | 0.0012 | 0.0012 | 0.0013 |
| TP3 | 0.3348 | 0.1335 | 0.1348 | 0.1574 |
| H1 | 0.0046 | 0.1368 | 0.1380 | 0.1607 |
| DV_pressure | 0.0012 | 0.0011 | 0.0011 | 0.0012 |
| Reservoirs | 0.3335 | 0.1332 | 0.1344 | 0.1572 |
| Motor_current | 0.3149 | 0.6020 | 0.6718 | 0.8901 |
| Oil_temperature | 0.3185 | 1.0290 | 1.1037 | 1.1384 |

The reported five-minute results show different directions across channels:
- TP2 dropped from 1.5337 in the healthy reference to 0.0013 in the final two hours (approximately 99.9% lower).
- TP3 declined from 0.3348 to 0.1574, and Reservoirs from 0.3335 to 0.1572.
- H1 increased from 0.0046 to 0.1607; note that its healthy reference value was very small.
- Motor_current increased from 0.3149 to 0.8901 (approximately 183% higher).
- Oil_temperature increased from 0.3185 to 1.1384 (approximately 257% higher).
- DV_pressure remained close to 0.0012 across the reported periods.

### 2.2 Ten-minute rolling variability

| Sensor | Healthy | 48–24 h | 24–2 h | Final 2 h |
|---|---:|---:|---:|---:|
| TP2 | 1.5463 | 1.4247 | 1.6770 | 2.8391 |
| TP3 | 0.3630 | 0.2867 | 0.2911 | 0.3338 |
| H1 | 0.0047 | 1.6254 | 1.7448 | 2.8418 |
| DV_pressure | 0.0012 | 0.0011 | 0.0012 | 0.0012 |
| Reservoirs | 0.3618 | 0.2861 | 0.2907 | 0.3337 |
| Motor_current | 0.3165 | 1.7662 | 1.7793 | 1.8106 |
| Oil_temperature | 0.3846 | 2.3299 | 2.4011 | 2.4565 |

The ten-minute results add important context:
- TP2 rose to 2.8391 in the final two hours, approximately 83.6% above its healthy reference, despite its near-zero five-minute rolling variability.
- H1 rose from 0.0047 to 2.8418.
- Motor_current rose from 0.3165 to 1.8106 (approximately 472% higher).
- Oil_temperature rose from 0.3846 to 2.4565 (approximately 539% higher).
- TP3 and Reservoirs declined in the pre-event windows and partially recovered in the final two hours.
- DV_pressure remained close to 0.0012.

### 2.3 Variability interpretation

The five-minute and ten-minute calculations capture different temporal scales. TP2 is the clearest example: its five-minute rolling variability remained near 0.0012–0.0013 after the healthy reference, while its ten-minute value increased to 2.8391 in the final two hours. A single rolling-window size would therefore give an incomplete picture.

The strongest increases in the reported rolling-variability summaries were observed in Motor_current, Oil_temperature and H1, while TP2, TP3 and Reservoirs showed reduced five-minute variability. These mixed directions argue against a one-direction-fits-all variability rule.

## 3. ACF and periodicity

The signals were resampled to one-minute intervals and examined using ACF up to 360 minutes.

### 3.1 Sensor-wise ACF observations

| Sensor | Healthy behaviour | Pre-event behaviour |
|---|---|---|
| TP2 | Weak, irregular autocorrelation | Irregular peaks |
| TP3 | Recurring oscillations | Clear recurring oscillations |
| H1 | Weak autocorrelation | Irregular recurring peaks |
| DV_pressure | Slow ACF decay | Rapid loss of autocorrelation |
| Reservoirs | Recurring oscillations | Clear recurring oscillations |
| Motor_current | Cyclic behaviour | Stronger recurring fluctuations |
| Oil_temperature | Strong persistent autocorrelation | Pronounced oscillatory pattern |

### 3.2 Peak-interval calculations

The notebook produced two different peak-extraction outputs. The later output was:

| Sensor | Detected peak lags (minutes) | Average interval | Median interval |
|---|---|---:|---:|
| TP3 | 33, 67, 86, 103, 139, 159, 175, 188, 212, 248, 280, 314, 351 | 26.50 min | 28 min |
| Reservoirs | Same as TP3 | 26.50 min | 28 min |
| Motor_current | 34, 67, 86, 104, 140, 159, 174, 187, 212, 226, 248, 280, 314, 334, 352 | 22.71 min | 19.5 min |
| Oil_temperature | 33, 67, 140, 280 | 82.33 min | 73 min |

An earlier peak-extraction pass reported:
- TP3 and Reservoirs average interval: 24.69 minutes.
- Motor_current average interval: 24.69 minutes.
- Oil_temperature average interval: 26.67 minutes.

The two extraction outputs are not identical. They are retained separately rather than combined into one estimate. The peak-selection settings would need to be reconciled before presenting a single definitive cycle estimate.

The later analysis supports recurring patterns of approximately 25–28 minutes for TP3 and Reservoirs. Motor_current also shows recurring behaviour around this timescale, with a shorter median interval in the later output. Oil_temperature has a larger discrepancy between the two extraction passes.

## 4. Operational indicator families

Eight operational indicator families were examined. As in the source calculations, MPG and LPS are grouped together as one family; their individual numerical components are shown separately.

### 4.1 Compressor duty cycle

| Period | Duty cycle (%) |
|---|---:|
| Healthy | 11.600 |
| 48–24 h | 15.017 |
| 24–2 h | 10.564 |
| Final 2 h | 19.163 |

The final value was 65.2% above the healthy reference. The intermediate decline means the series is not continuously increasing.

### 4.2 Starts per hour

| Period | Starts per hour |
|---|---:|
| Healthy | 2.015 |
| 48–24 h | 2.459 |
| 24–2 h | 2.864 |
| Final 2 h | 3.006 |

Starts per hour increased across the reported periods. The final value was 49.2% above the healthy reference.

### 4.3 Average loaded duration

| Period | Average loaded duration (min) |
|---|---:|
| Healthy | 3.585 |
| 48–24 h | 3.191 |
| 24–2 h | 2.048 |
| Final 2 h | 3.664 |

The average duration decreased to 2.048 minutes in the 24–2-hour period and then increased to 3.664 minutes in the final two hours. This is a non-monotonic change in cycle duration.

### 4.4 Pressure decay rate

| Period | Pressure decay rate |
|---|---:|
| Healthy | 0.09598 |
| 48–24 h | 0.09782 |
| 24–2 h | 0.09578 |
| Final 2 h | 0.09443 |

The values remained relatively stable. The report did not identify a convincing progressive deterioration pattern in this indicator.

### 4.5 Pressure recovery rate

| Period | Pressure recovery rate |
|---|---:|
| Healthy | 1.00598 |
| 48–24 h | 0.90467 |
| 24–2 h | 0.87807 |
| Final 2 h | 0.83272 |

The rate declined across the pre-event windows. The final value was 17.2% below the healthy reference.

### 4.6 Pressure tracking difference

| Period | Pressure tracking difference |
|---|---:|
| Healthy | 0.00207 |
| 48–24 h | 0.00141 |
| 24–2 h | 0.00156 |
| Final 2 h | 0.00169 |

The values increased slightly in the later pre-event windows but remained below the healthy reference. The report did not identify this as a convincing independent indicator.

### 4.7 Caudal_impulses HIGH-state occupancy

| Period | HIGH-state occupancy (%) |
|---|---:|
| Healthy | 84.712 |
| 48–24 h | 100.000 |
| 24–2 h | 100.000 |
| Final 2 h | 100.000 |

The signal moved from a mixed HIGH/LOW state in the healthy reference to 100% HIGH-state occupancy in the first pre-event window and remained there. This indicates a change in the binary signal's operating regime; it is not a direct physical airflow measurement.

### 4.8 MPG/LPS activation frequency

**MPG**

| Period | Activations/hour |
|---|---:|
| Healthy | 2.014 |
| 48–24 h | 2.459 |
| 24–2 h | 2.864 |
| Final 2 h | 2.505 |

MPG activation frequency increased initially and then declined. The reported peak increase over the healthy reference was approximately 42.2%.

**LPS**

| Period | Activations/hour |
|---|---:|
| Healthy | 0.01310 |
| 48–24 h | 0 |
| 24–2 h | 0 |
| Final 2 h | 0 |

LPS remained inactive in all three pre-event windows, while its healthy-reference activation frequency was already low. Neither MPG nor LPS should be interpreted independently as a definitive warning indicator.

## 5. Consolidated operational results

| Indicator component | Healthy | 48–24 h | 24–2 h | Final 2 h |
|---|---:|---:|---:|---:|
| Duty cycle (%) | 11.600 | 15.017 | 10.564 | 19.163 |
| Starts/hour | 2.015 | 2.459 | 2.864 | 3.006 |
| Average loaded duration (min) | 3.585 | 3.191 | 2.048 | 3.664 |
| Pressure decay rate | 0.09598 | 0.09782 | 0.09578 | 0.09443 |
| Pressure recovery rate | 1.00598 | 0.90467 | 0.87807 | 0.83272 |
| Pressure tracking difference | 0.00207 | 0.00141 | 0.00156 | 0.00169 |
| Caudal HIGH-state occupancy (%) | 84.712 | 100.000 | 100.000 | 100.000 |
| MPG activations/hour | 2.014 | 2.459 | 2.864 | 2.505 |
| LPS activations/hour | 0.01310 | 0 | 0 | 0 |

## 6. Event-specific interpretation

The most notable operational observations in Event 3 were:
- Starts per hour increased from 2.015 to 3.006.
- Pressure recovery rate decreased from 1.00598 to 0.83272.
- `Caudal_impulses` HIGH-state occupancy increased from 84.712% to 100.000%.
- Duty cycle increased to 19.163% in the final two hours, but was non-monotonic across the preceding windows.

The sensor-based observations were also mixed:
- Five-minute variability increased for Motor_current, Oil_temperature and H1, while falling for TP2, TP3 and Reservoirs.
- Ten-minute variability increased substantially for TP2, H1, Motor_current and Oil_temperature.
- Several cross-sensor correlations changed, including TP2–Motor_current, H1–Oil_temperature and DV_pressure–Oil_temperature.
- ACF patterns were different across channels, and the two peak-extraction passes did not produce identical interval estimates.

The evidence therefore describes a multivariate change in operating behaviour rather than one uniform sensor response.

## 7. Interpretation notes

- Correlation changes are descriptive and do not demonstrate physical causation.
- The final two-hour correlation estimates were based on 139 observations and are less stable than estimates from larger windows.
- Five-minute and ten-minute rolling statistics describe different time scales; their results should not be collapsed into one direction.
- The ACF peak-extraction outputs differ. Both are retained as reported, and no single definitive cycle duration is selected.
- HIGH-state occupancy of `Caudal_impulses` is a binary signal measure, not a physical airflow percentage.
- These event-level observations are specific to the periods and calculations documented in this report.

## 8. Event 3 conclusion

Event 3 showed changes across sensor variability, cross-sensor relationships, autocorrelation structure and operating indicators. The most notable operational observations were the increase in starts per hour, decline in pressure recovery and transition of `Caudal_impulses` to 100% HIGH-state occupancy. At the sensor level, Motor_current, Oil_temperature and H1 showed increasing variability, while several pressure-related channels showed reduced short-window variability.

The event reinforces that variability direction and sensor relationships are event-dependent. The measurements are retained as retrospective EDA findings and candidate descriptors for cross-event comparison.
