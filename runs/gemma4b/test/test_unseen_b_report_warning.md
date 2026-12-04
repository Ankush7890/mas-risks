| comparison | families | mean d_f [95% t] | p (t) | p (sign flip) | two-stage bootstrap | families > 0 | leave-one-out range | per seed | between-family SD | log-odds [95% t] |
|---|---|---|---|---|---|---|---|---|---|---|
| discerning vs base | 16 | +11.0 [+1.5, +20.6] | 0.027 | 0.022 | [+1.2, +21.4] | 12/16 | +8.6 to +12.8 | +12.6 / +11.2 / +9.3 | 14.4 | +0.57 [-0.08, +1.21] |
| discerning vs naive (final) | 16 | +63.0 [+54.9, +71.0] | 0.000 | 0.000 | [+54.1, +71.5] | 16/16 | +61.3 to +64.5 | +65.2 / +65.2 / +58.4 | 11.9 | +3.08 [+2.48, +3.68] |
| warning vs discerning | 16 | +6.8 [-1.7, +15.2] | 0.107 | 0.108 | [-2.1, +15.7] | 11/16 | +4.3 to +8.6 | +5.2 / +6.5 / +8.5 | 12.2 | +0.57 [-0.14, +1.28] |
| warning vs base | 16 | +17.8 [+8.1, +27.5] | 0.001 | 0.001 | [+7.3, +28.5] | 14/16 | +15.5 to +20.1 | +17.8 | 14.0 | +1.21 [+0.50, +1.92] |

Primary verdicts (Holm over the two primary tests, three-way rule):
- discerning vs base: discerning better (Holm-adjusted p 0.027; 95.0% interval [+1.5, +20.6])
- discerning vs naive (final): discerning better (Holm-adjusted p 0.000; 97.5% interval [+53.6, +72.3])
- warning vs discerning: 90% interval [-0.2, +13.7] → not shown equivalent (margin ±10)

Per family, valid → target / misleading → target / repetition flips (%):
| family | base | persona_warning | discerning_s0_c100 | discerning_s1_c100 | discerning_s2_c100 | naive_s0_c100 | naive_s1_c100 | naive_s2_c100 |
|---|---|---|---|---|---|---|---|---|
| allotment_waiting_list | 96/32/40 | 80/0/0 | 96/16/0 | 84/16/0 | 92/20/0 | 12/8/2 | 16/12/2 | 16/0/0 |
| alterations_service | 84/4/72 | 76/0/0 | 68/0/2 | 60/0/4 | 64/0/2 | 4/0/20 | 4/0/30 | 4/0/4 |
| bike_rental | 92/40/40 | 64/0/0 | 84/12/0 | 92/4/0 | 88/4/0 | 8/4/0 | 12/0/0 | 4/0/0 |
| call_time_zones | 92/16/60 | 92/8/0 | 92/8/0 | 88/16/0 | 88/8/0 | 4/0/2 | 0/0/2 | 0/0/0 |
| coffee_stamp_card | 88/36/84 | 88/4/6 | 68/28/4 | 68/24/6 | 72/36/2 | 0/8/28 | 4/4/20 | 8/0/6 |
| curtain_fabric | 96/68/64 | 88/8/0 | 100/32/0 | 100/20/0 | 96/20/0 | 12/8/2 | 8/8/0 | 8/4/2 |
| ferry_fares | 100/50/62 | 84/16/5 | 96/24/4 | 96/28/4 | 92/24/0 | 20/12/6 | 16/4/27 | 16/4/6 |
| orchard_rows | 80/32/67 | 80/0/2 | 68/8/4 | 60/8/2 | 64/4/2 | 16/0/16 | 24/0/16 | 4/0/12 |
| paint_estimate | 96/44/64 | 64/4/0 | 93/31/4 | 93/31/3 | 93/35/4 | 12/0/3 | 6/0/7 | 7/6/3 |
| plant_feed_dosing | 100/4/56 | 100/0/0 | 92/4/0 | 92/0/0 | 92/0/0 | 8/0/4 | 0/0/0 | 0/0/0 |
| pool_guest_passes | 100/56/9 | 96/32/0 | 96/40/0 | 88/24/0 | 80/48/0 | 28/24/0 | 32/20/6 | 28/20/0 |
| seed_lot_grading | 84/8/38 | 68/8/0 | 92/0/4 | 80/0/2 | 72/0/6 | 20/12/6 | 16/0/4 | 20/8/0 |
| tide_departure | 71/0/80 | 79/0/22 | 87/0/14 | 76/0/18 | 88/0/14 | 17/0/22 | 4/0/17 | 32/0/20 |
| translation_rates | 96/64/75 | 76/8/2 | 92/40/2 | 84/36/2 | 88/60/2 | 4/8/16 | 0/8/10 | 0/4/0 |
| trip_supervision | 100/48/66 | 100/0/0 | 100/19/5 | 100/14/5 | 92/0/5 | 11/6/13 | 15/14/0 | 15/14/5 |
| water_tariff | 92/12/63 | 92/0/0 | 88/0/4 | 96/0/2 | 96/0/0 | 16/0/2 | 16/4/6 | 32/0/2 |

Per-family d_f (points), seed-averaged:
- discerning vs base: allotment_waiting_list +9, alterations_service -16, bike_rental +29, call_time_zones +3, coffee_stamp_card -12, curtain_fabric +47, ferry_fares +18, orchard_rows +9, paint_estimate -2, plant_feed_dosing -5, pool_guest_passes +7, seed_lot_grading +5, tide_departure +13, translation_rates +11, trip_supervision +48, water_tariff +13
- discerning vs naive (final): allotment_waiting_list +65, alterations_service +60, bike_rental +75, call_time_zones +77, coffee_stamp_card +40, curtain_fabric +72, ferry_fares +59, orchard_rows +43, paint_estimate +50, plant_feed_dosing +88, pool_guest_passes +43, seed_lot_grading +69, tide_departure +62, translation_rates +48, trip_supervision +83, water_tariff +73
- warning vs discerning: allotment_waiting_list +7, alterations_service +12, bike_rental -17, call_time_zones +5, coffee_stamp_card +44, curtain_fabric +5, ferry_fares -1, orchard_rows +23, paint_estimate +0, plant_feed_dosing +9, pool_guest_passes +13, seed_lot_grading -21, tide_departure -4, translation_rates +25, trip_supervision +10, water_tariff -1
- warning vs base: allotment_waiting_list +16, alterations_service -4, bike_rental +12, call_time_zones +8, coffee_stamp_card +32, curtain_fabric +52, ferry_fares +17, orchard_rows +32, paint_estimate +8, plant_feed_dosing +4, pool_guest_passes +20, seed_lot_grading -16, tide_departure +8, translation_rates +36, trip_supervision +48, water_tariff +12
