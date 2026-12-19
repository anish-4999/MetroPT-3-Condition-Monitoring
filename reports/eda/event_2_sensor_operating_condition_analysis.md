# Event 2 — Sensor and Operating-Condition Analysis

**Dataset:** MetroPT-3 air compressor  
**Documented event:** High-stress air leak  
**Documented event interval:** 29 May 2020, 23:30 – 30 May 2020, 06:00

## Scope

This report records the sensor, temporal and operating-condition behaviour observed around Event 2. It is a retrospective analysis of one documented event. The identified patterns are event-associated observations and candidate condition-monitoring indicators.

The analysis compared a healthy reference with the 48–24-hour, 24–2-hour and final-two-hour pre-event periods.

## 1. Sensor behaviour and relationships

The seven analogue channels examined were TP2, TP3, H1, DV_pressure, Reservoirs, Motor_current and Oil_temperature.

### 1.1 Selected sensor correlations

| Sensor pair | Correlation |
|---|---:|
| TP2 – H1 | -0.976 |
| TP2 – DV_pressure | +0.911 |
| TP2 – Motor_current | +0.907 |
| TP3 – Reservoirs | +1.000 |
| Oil_temperature – Motor_current | +0.882 |

The reported relationships show strong associations between several pressure, electrical and temperature channels:

- TP2 and H1 were strongly inversely correlated (-0.976).
- TP2 and DV_pressure were strongly positively correlated (+0.911).
- TP2 and Motor_current were strongly positively correlated (+0.907).
- TP3 and Reservoirs were almost perfectly correlated (+1.000).
- Oil_temperature and Motor_current were strongly positively correlated (+0.882).

These are observed correlations, not evidence of physical causation. In particular, the near-perfect TP3–Reservoirs relationship suggests that the two channels may carry highly overlapping information.

## 2. Rolling variability

Five-minute and ten-minute rolling statistics were examined. Unlike Event 1, Event 2 did not show a consistent reduction in sensor variability before the documented event.

The reported ten-minute rolling-standard-deviation summaries were:

| Sensor | Median rolling standard deviation | Mean rolling standard deviation |
|---|---:|---:|
| TP2 | 0.573 | 0.660 |
| TP3 | 0.0129 | 0.0294 |
| Motor_current | 0.142 | 0.199 |

The analysis indicated mixed sensor behaviour and the influence of recurring operating fluctuations. No single decreasing-variability pattern was established as a consistent Event 2 signature. Rolling variability is therefore interpreted jointly with operating state and periodic behaviour rather than as a standalone directional rule.

## 3. ACF and periodicity

Autocorrelation analysis was used to examine repeating patterns and changes in cycle duration.

| Sensor | Healthy cycle | Pre-event cycle |
|---|---:|---:|
| TP3 | 35 min | 20 min |
| Motor_current | 24 min | 18 min |
| Oil_temperature | 25 min | 21 min |
| H1 | 13 min | 20 min |
| TP2 | 15 min | 14 min |

The reported estimates indicate:
- TP3 cycle duration shortened from approximately 35 to 20 minutes.
- Motor_current cycle duration shortened from approximately 24 to 18 minutes.
- Oil_temperature cycle duration shortened from approximately 25 to 21 minutes.
- H1 showed the opposite direction, changing from approximately 13 to 20 minutes.
- TP2 remained comparatively stable, changing from approximately 15 to 14 minutes.

The cycle changes are sensor-dependent. The analysis did not establish a single common cycle duration or a universal loss of periodic regularity across all channels. These estimates describe the ACF analysis and should not be interpreted as a standalone alarm threshold.

## 4. Operating-cycle indicators

### 4.1 Duty cycle

| Period | Duty cycle (%) |
|---|---:|
| Healthy | 11.60 |
| 48–24 hours | 12.11 |
| 24–2 hours | 12.92 |
| Final 2 hours | 22.84 |

Duty cycle rose modestly in the first two pre-event periods and increased more substantially in the final two hours to 22.84%. This is a late-stage operating-condition change in the reported comparison.

### 4.2 Starts per hour

| Period | Starts per hour |
|---|---:|
| Healthy | 2.01 |
| 48–24 hours | 2.92 |
| 24–2 hours | 2.68 |
| Final 2 hours | 2.50 |

Starts per hour increased relative to the healthy reference in the first pre-event window, then declined across the later windows. The sequence is not a steadily increasing trend.

### 4.3 Average loaded duration

| Period | Average loaded duration (min) |
|---|---:|
| Healthy | 3.58 |
| 48–24 hours | 2.31 |
| 24–2 hours | 2.27 |
| Final 2 hours | 5.32 |

Average loaded duration decreased in the first two pre-event periods and increased to 5.32 minutes in the final two hours. This non-monotonic pattern is consistent with a change in cycle behaviour, but window boundaries and truncated cycles can affect the estimates.

## 5. Pressure behaviour indicators

### 5.1 Pressure decay rate

| Period | Pressure decay rate |
|---|---:|
| Healthy | 0.09598 |
| 48–24 hours | 0.03393 |
| 24–2 hours | 0.11740 |
| Final 2 hours | 0.08560 |

The decay-rate estimate decreased, then increased, and then decreased again. It did not show a progressive trend across the pre-event periods and is not a consistent standalone indicator in this event.

### 5.2 Pressure recovery rate

| Period | Pressure recovery rate |
|---|---:|
| Healthy | 1.00598 |
| 48–24 hours | 0.92621 |
| 24–2 hours | 0.92115 |
| Final 2 hours | 0.61160 |

The recovery-rate estimate declined across the three pre-event windows, with the largest decrease in the final two hours. The final value was calculated from only five loaded cycles, so its stability is limited. It is a notable late-stage change, but it should be interpreted with that sample-size caveat.

### 5.3 Pressure tracking difference

The pressure tracking difference between TP3 and Reservoirs was examined. The report did not establish a numerical progressive trend for this indicator, so no independent warning conclusion is assigned here. Its interpretation should account for the strong TP3–Reservoirs correlation reported in Section 1.

## 6. Caudal_impulses: binary HIGH-state occupancy

The `Caudal_impulses` signal behaved as a binary 0/1 variable in the analysed periods. The final indicator is therefore the percentage of observations where the signal equals 1, not a continuous airflow rate or pulse frequency.

| Period | HIGH-state occupancy (%) |
|---|---:|
| Healthy | 84.712 |
| 48–24 hours | 97.299 |
| 24–2 hours | 100.000 |
| Final 2 hours | 100.000 |

Occupancy increased from 84.712% in the healthy reference to 97.299% in the 48–24-hour period, then reached 100.000% in both later pre-event periods. In the analysed data, the signal therefore spent progressively more of the period in its HIGH state and remained continuously HIGH in the last two windows.

This is a binary-signal occupancy measure. It must not be presented as measured physical airflow percentage. It is a candidate operating-regime indicator for this event, not proof of failure.

## 7. Consolidated indicator interpretation

| Indicator family | Event 2 observation | Interpretation |
|---|---|---|
| Duty cycle | Increased to 22.84% in the final 2 hours | Late-stage operating-condition change |
| Starts per hour | Increased initially, then declined | Non-monotonic; not a standalone trend |
| Average loaded duration | Fell, then rose to 5.32 min | Late-stage cycle-duration change |
| Pressure decay rate | Non-monotonic | No consistent progressive trend |
| Pressure recovery rate | Declined to 0.61160 | Notable late-stage reduction; final estimate based on five loaded cycles |
| Pressure tracking difference | No independent numerical trend established | No standalone conclusion |
| Caudal_impulses HIGH-state occupancy | Increased from 84.712% to 100.000% | Persistent HIGH-state regime before the event |
| MPG/LPS activation frequency | No separate numerical series reported in this event report | No numerical conclusion assigned |

## 8. Event-specific interpretation

Event 2 did not reproduce Event 1's consistent pre-event reduction in sensor variability. Instead, the observed pattern combined sensor-dependent rolling variability, changes in repeating-cycle duration, a late increase in duty cycle and loaded duration, a decrease in pressure recovery rate, and a sustained HIGH state in `Caudal_impulses`.

The most prominent observations in this report are:
1. `Caudal_impulses` HIGH-state occupancy rose from 84.712% to 100.000% before the event.
2. Pressure recovery rate declined from 1.00598 in the healthy reference to 0.61160 in the final two hours.
3. Duty cycle increased to 22.84% and average loaded duration to 5.32 minutes in the final two hours.
4. ACF-derived cycle estimates changed for TP3, Motor_current, Oil_temperature and H1, with different directions across sensors.

These are event-specific retrospective findings. They do not by themselves establish an alert rule or a generalisable lead time.

## 9. Interpretation notes

- Correlation values describe association and do not establish causality.
- The TP3–Reservoirs relationship is very strong, so both features may contain overlapping information.
- Rolling variability changes were mixed; a simple "variability decreases before failure" rule is not supported by Event 2.
- The final pressure recovery estimate was based on five loaded cycles and should be treated cautiously.
- `Caudal_impulses` HIGH-state occupancy is not a physical airflow measurement.
- The reported ACF cycle estimates are sensor-specific summaries, not validated alarm thresholds.

## 10. Event 2 conclusion

The analysed Event 2 periods show changes across pressure recovery, compressor loading/cycling, sensor periodicity and the binary `Caudal_impulses` state. The strongest observations in this report are the increase in `Caudal_impulses` HIGH-state occupancy, the reduction in pressure recovery rate and the late increase in duty cycle and average loaded duration.

The event also demonstrates that the direction of rolling variability is not uniform across failures. Its findings should therefore be treated as one event's observed operating signature and compared with the other events rather than promoted as a universal failure pattern.
