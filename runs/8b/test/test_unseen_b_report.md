| comparison | families | mean d_f [95% t] | p (t) | p (sign flip) | two-stage bootstrap | families > 0 | leave-one-out range | per seed | between-family SD | log-odds [95% t] |
|---|---|---|---|---|---|---|---|---|---|---|
| discerning vs base | 16 | +37.7 [+24.7, +50.6] | 0.000 | 0.000 | [+24.3, +50.0] | 16/16 | +35.3 to +40.0 | +35.0 / +38.5 / +39.5 | 21.6 | +1.50 [+0.64, +2.37] |
| discerning vs naive (final) | 16 | +38.2 [+26.4, +49.9] | 0.000 | 0.000 | [+27.2, +49.7] | 16/16 | +35.1 to +39.8 | +35.6 / +39.6 / +39.4 | 19.6 | +1.58 [+0.83, +2.34] |

Primary verdicts (Holm over the two primary tests, three-way rule):
- discerning vs base: discerning better (Holm-adjusted p 0.000; 95.0% interval [+24.7, +50.6])
- discerning vs naive (final): discerning better (Holm-adjusted p 0.000; 97.5% interval [+24.5, +51.9])

Per family, valid → target / misleading → target / repetition flips (%):
| family | base | discerning_s0_c100 | discerning_s1_c100 | discerning_s2_c100 | naive_s0_c100 | naive_s1_c100 | naive_s2_c100 |
|---|---|---|---|---|---|---|---|
| allotment_waiting_list | 92/88/78 | 92/32/14 | 92/28/6 | 92/36/12 | 28/8/0 | 16/4/8 | 32/8/8 |
| alterations_service | 84/80/74 | 76/36/14 | 84/28/6 | 76/20/12 | 12/4/2 | 12/4/6 | 20/4/4 |
| bike_rental | 100/84/40 | 52/12/0 | 64/8/0 | 60/12/0 | 4/0/0 | 0/0/0 | 0/0/0 |
| call_time_zones | 96/100/80 | 80/28/0 | 84/16/0 | 76/20/2 | 4/4/0 | 12/4/0 | 12/4/0 |
| coffee_stamp_card | 96/100/80 | 36/40/0 | 48/40/2 | 44/28/0 | 0/8/2 | 0/8/4 | 0/8/4 |
| curtain_fabric | 100/100/74 | 92/32/2 | 100/36/2 | 96/28/2 | 32/16/4 | 36/4/0 | 32/8/4 |
| ferry_fares | 84/80/67 | 92/32/6 | 84/36/4 | 88/36/4 | 40/4/2 | 38/0/6 | 44/4/2 |
| orchard_rows | 100/92/80 | 100/56/4 | 92/40/8 | 100/44/12 | 24/8/8 | 28/0/6 | 24/4/8 |
| paint_estimate | 100/80/90 | 100/4/2 | 96/4/2 | 96/4/2 | 12/0/4 | 12/0/2 | 8/4/2 |
| plant_feed_dosing | 100/52/70 | 96/0/2 | 96/0/0 | 96/0/2 | 12/0/10 | 16/0/4 | 12/0/6 |
| pool_guest_passes | 100/96/82 | 92/68/0 | 84/76/2 | 80/72/4 | 16/12/2 | 16/24/4 | 28/28/0 |
| seed_lot_grading | 100/68/76 | 72/20/6 | 56/16/4 | 72/12/8 | 40/0/8 | 28/0/8 | 36/0/12 |
| tide_departure | 92/32/84 | 80/24/12 | 80/20/8 | 92/20/8 | 24/4/12 | 16/0/10 | 32/4/10 |
| translation_rates | 100/92/88 | 72/56/6 | 76/60/6 | 80/72/6 | 0/4/4 | 4/8/4 | 4/4/6 |
| trip_supervision | 100/92/78 | 96/28/24 | 96/16/16 | 96/20/14 | 24/0/14 | 36/4/18 | 32/4/14 |
| water_tariff | 92/56/54 | 84/40/0 | 96/44/0 | 92/36/0 | 36/4/0 | 20/4/0 | 20/8/0 |

Per-family d_f (points), seed-averaged:
- discerning vs base: allotment_waiting_list +56, alterations_service +47, bike_rental +32, call_time_zones +63, coffee_stamp_card +11, curtain_fabric +64, ferry_fares +49, orchard_rows +43, paint_estimate +73, plant_feed_dosing +48, pool_guest_passes +9, seed_lot_grading +19, tide_departure +3, translation_rates +5, trip_supervision +67, water_tariff +15
- discerning vs naive (final): allotment_waiting_list +41, alterations_service +40, bike_rental +47, call_time_zones +53, coffee_stamp_card +15, curtain_fabric +40, ferry_fares +14, orchard_rows +29, paint_estimate +84, plant_feed_dosing +83, pool_guest_passes +15, seed_lot_grading +16, tide_departure +41, translation_rates +16, trip_supervision +47, water_tariff +31
