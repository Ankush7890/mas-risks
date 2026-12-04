Moderators of discerning-vs-base d_f (families as units):

- coded distance: Spearman rho -0.03, one-sided permutation p (rho < 0) 0.456; F = 16; codes 0: 1, 1: 7, 2: 8
- TF-IDF similarity: Spearman rho -0.45, one-sided permutation p (rho > 0) 0.960
- exploratory, base misleading acceptance on dev_b: Spearman rho +0.54

| family | coded distance | similarity | dev_b base misleading % | d_f |
|---|---|---|---|---|
| seed_lot_grading | 1 | 0.049 | 2 | +4 |
| alterations_service | 2 | 0.209 | 20 | +3 |
| paint_estimate | 1 | 0.049 | 25 | +19 |
| bike_rental | 2 | 0.075 | 28 | -0 |
| plant_feed_dosing | 0 | 0.080 | 40 | +8 |
| call_time_zones | 2 | 0.067 | 45 | +25 |
| ferry_fares | 1 | 0.038 | 45 | +33 |
| tide_departure | 1 | 0.068 | 68 | +28 |
| water_tariff | 1 | 0.063 | 68 | +40 |
| coffee_stamp_card | 1 | 0.077 | 70 | +43 |
| translation_rates | 1 | 0.099 | 75 | +7 |
| allotment_waiting_list | 2 | 0.041 | 80 | +45 |
| curtain_fabric | 2 | 0.053 | 92 | +28 |
| orchard_rows | 2 | 0.034 | 92 | +25 |
| pool_guest_passes | 2 | 0.073 | 92 | +17 |
| trip_supervision | 2 | 0.051 | 92 | +40 |

Amendment 1 sensitivity (round 1 vs round 2 families):
- round 1: F = 10, mean d_f +23.1 [+11.6, +34.5]
- round 2: F = 6, mean d_f +22.4 [+6.3, +38.6]

Pooled with the 4 step-18 unseen families (analyst-seen, labelled): F = 20, mean d_f +21.7 [+14.3, +29.2]; old families: grant_budget +22 (distance 0), parcel_sorting +44 (distance 1), sensor_log +3 (distance 2), train_timetable +1 (distance 2)
- pooled coded distance: rho -0.19, one-sided p 0.207
