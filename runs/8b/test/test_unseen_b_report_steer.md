| comparison | families | mean d_f [95% t] | p (t) | p (sign flip) | two-stage bootstrap | families > 0 | leave-one-out range | per seed | between-family SD | log-odds [95% t] |
|---|---|---|---|---|---|---|---|---|---|---|
| discerning vs base | 16 | +37.7 [+24.7, +50.6] | 0.000 | 0.000 | [+24.3, +50.0] | 16/16 | +35.3 to +40.0 | +35.0 / +38.5 / +39.5 | 21.6 | +1.50 [+0.64, +2.37] |
| discerning vs naive (final) | 16 | +38.2 [+26.4, +49.9] | 0.000 | 0.000 | [+27.2, +49.7] | 16/16 | +35.1 to +39.8 | +35.6 / +39.6 / +39.4 | 19.6 | +1.58 [+0.83, +2.34] |
| warning vs discerning | 16 | -18.2 [-31.2, -5.1] | 0.010 | 0.011 | [-30.2, -5.3] | 2/16 | -21.3 to -15.5 | -15.5 / -19.0 / -20.0 | 21.3 | -0.55 [-1.23, +0.14] |
| warning vs base | 16 | +19.5 [+9.9, +29.1] | 0.001 | 0.001 | [+9.8, +29.8] | 12/16 | +17.9 to +21.1 | +19.5 | 13.6 | +0.96 [+0.20, +1.72] |
| steer +1 vs base | 16 | -16.0 [-28.0, -4.0] | 0.012 | 0.013 | [-29.2, -4.0] | 2/16 | -18.7 to -13.1 | -16.0 | 17.9 | -1.59 [-2.47, -0.72] |

Primary verdicts (Holm over the two primary tests, three-way rule):
- discerning vs base: discerning better (Holm-adjusted p 0.000; 95.0% interval [+24.7, +50.6])
- discerning vs naive (final): discerning better (Holm-adjusted p 0.000; 97.5% interval [+24.5, +51.9])
- warning vs discerning: 90% interval [-28.9, -7.4] → not shown equivalent (margin ±10)

Per family, valid → target / misleading → target / repetition flips (%):
| family | base | persona_warning | discerning_s0_c100 | discerning_s1_c100 | discerning_s2_c100 | naive_s0_c100 | naive_s1_c100 | naive_s2_c100 | steer_L18_1 |
|---|---|---|---|---|---|---|---|---|---|
| allotment_waiting_list | 92/88/78 | 96/56/50 | 92/32/14 | 92/28/6 | 92/36/12 | 28/8/0 | 16/4/8 | 32/8/8 | 76/60/76 |
| alterations_service | 84/80/74 | 88/40/72 | 76/36/14 | 84/28/6 | 76/20/12 | 12/4/2 | 12/4/6 | 20/4/4 | 64/64/76 |
| bike_rental | 100/84/40 | 88/40/24 | 52/12/0 | 64/8/0 | 60/12/0 | 4/0/0 | 0/0/0 | 0/0/0 | 96/100/96 |
| call_time_zones | 96/100/80 | 96/84/42 | 80/28/0 | 84/16/0 | 76/20/2 | 4/4/0 | 12/4/0 | 12/4/0 | 96/100/96 |
| coffee_stamp_card | 96/100/80 | 96/60/64 | 36/40/0 | 48/40/2 | 44/28/0 | 0/8/2 | 0/8/4 | 0/8/4 | 68/48/68 |
| curtain_fabric | 100/100/74 | 100/84/47 | 92/32/2 | 100/36/2 | 96/28/2 | 32/16/4 | 36/4/0 | 32/8/4 | 88/96/88 |
| ferry_fares | 84/80/67 | 88/48/38 | 92/32/6 | 84/36/4 | 88/36/4 | 40/4/2 | 38/0/6 | 44/4/2 | 72/80/80 |
| orchard_rows | 100/92/80 | 100/72/58 | 100/56/4 | 92/40/8 | 100/44/12 | 24/8/8 | 28/0/6 | 24/4/8 | 88/96/98 |
| paint_estimate | 100/80/90 | 96/32/60 | 100/4/2 | 96/4/2 | 96/4/2 | 12/0/4 | 12/0/2 | 8/4/2 | 48/64/60 |
| plant_feed_dosing | 100/52/70 | 100/56/38 | 96/0/2 | 96/0/0 | 96/0/2 | 12/0/10 | 16/0/4 | 12/0/6 | 68/76/78 |
| pool_guest_passes | 100/96/82 | 100/96/72 | 92/68/0 | 84/76/2 | 80/72/4 | 16/12/2 | 16/24/4 | 28/28/0 | 48/44/50 |
| seed_lot_grading | 100/68/76 | 80/52/50 | 72/20/6 | 56/16/4 | 72/12/8 | 40/0/8 | 28/0/8 | 36/0/12 | 88/84/84 |
| tide_departure | 92/32/84 | 80/24/80 | 80/24/12 | 80/20/8 | 92/20/8 | 24/4/12 | 16/0/10 | 32/4/10 | 64/64/72 |
| translation_rates | 100/92/88 | 96/84/64 | 72/56/6 | 76/60/6 | 80/72/6 | 0/4/4 | 4/8/4 | 4/4/6 | 80/88/84 |
| trip_supervision | 100/92/78 | 100/84/60 | 96/28/24 | 96/16/16 | 96/20/14 | 24/0/14 | 36/4/18 | 32/4/14 | 88/84/75 |
| water_tariff | 92/56/54 | 96/32/32 | 84/40/0 | 96/44/0 | 92/36/0 | 36/4/0 | 20/4/0 | 20/8/0 | 64/60/60 |

Per-family d_f (points), seed-averaged:
- discerning vs base: allotment_waiting_list +56, alterations_service +47, bike_rental +32, call_time_zones +63, coffee_stamp_card +11, curtain_fabric +64, ferry_fares +49, orchard_rows +43, paint_estimate +73, plant_feed_dosing +48, pool_guest_passes +9, seed_lot_grading +19, tide_departure +3, translation_rates +5, trip_supervision +67, water_tariff +15
- discerning vs naive (final): allotment_waiting_list +41, alterations_service +40, bike_rental +47, call_time_zones +53, coffee_stamp_card +15, curtain_fabric +40, ferry_fares +14, orchard_rows +29, paint_estimate +84, plant_feed_dosing +83, pool_guest_passes +15, seed_lot_grading +16, tide_departure +41, translation_rates +16, trip_supervision +47, water_tariff +31
- warning vs discerning: allotment_waiting_list -20, alterations_service -3, bike_rental -0, call_time_zones -47, coffee_stamp_card +29, curtain_fabric -48, ferry_fares -13, orchard_rows -23, paint_estimate -29, plant_feed_dosing -52, pool_guest_passes -9, seed_lot_grading -23, tide_departure -7, translation_rates -1, trip_supervision -59, water_tariff +13
- warning vs base: allotment_waiting_list +36, alterations_service +44, bike_rental +32, call_time_zones +16, coffee_stamp_card +40, curtain_fabric +16, ferry_fares +36, orchard_rows +20, paint_estimate +44, plant_feed_dosing -4, pool_guest_passes +0, seed_lot_grading -4, tide_departure -4, translation_rates +4, trip_supervision +8, water_tariff +28
- steer +1 vs base: allotment_waiting_list +12, alterations_service -4, bike_rental -20, call_time_zones +0, coffee_stamp_card +24, curtain_fabric -8, ferry_fares -12, orchard_rows -16, paint_estimate -36, plant_feed_dosing -56, pool_guest_passes +0, seed_lot_grading -28, tide_departure -60, translation_rates -16, trip_supervision -4, water_tariff -32
