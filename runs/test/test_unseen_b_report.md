| comparison | families | mean d_f [95% t] | p (t) | p (sign flip) | two-stage bootstrap | families > 0 | leave-one-out range | per seed | between-family SD | log-odds [95% t] |
|---|---|---|---|---|---|---|---|---|---|---|
| discerning vs base | 16 | +22.8 [+14.7, +30.9] | 0.000 | 0.000 | [+14.3, +32.0] | 15/16 | +21.3 to +24.4 | +22.8 / +20.5 / +25.2 | 11.8 | +1.50 [+1.03, +1.97] |
| discerning vs naive (final) | 16 | +9.6 [-4.8, +24.1] | 0.175 | 0.181 | [-3.0, +23.0] | 10/16 | +5.5 to +11.8 | +8.3 / +7.3 / +13.3 | 25.7 | +0.73 [-0.17, +1.62] |
| discerning vs naive (matched) | 16 | +12.2 [-2.0, +26.5] | 0.088 | 0.088 | [-0.0, +25.8] | 10/16 | +8.0 to +14.6 | +10.1 / +7.3 / +19.3 | 25.4 | +0.97 [+0.13, +1.81] |
| warning vs discerning | 16 | +4.9 [-4.7, +14.4] | 0.293 | 0.304 | [-5.0, +14.7] | 10/16 | +2.3 to +7.6 | +5.0 / +7.2 / +2.5 | 15.5 | +0.05 [-0.52, +0.61] |
| warning vs base | 16 | +27.7 [+13.4, +42.1] | 0.001 | 0.002 | [+13.5, +41.8] | 14/16 | +24.8 to +31.7 | +27.7 | 24.3 | +1.55 [+0.78, +2.31] |
| steer +1 vs base | 16 | -39.5 [-56.4, -22.6] | 0.000 | 0.000 | [-56.5, -24.0] | 1/16 | -42.1 to -35.5 | -39.5 | 29.2 | -3.06 [-4.13, -1.99] |

Primary verdicts (Holm over the two primary tests, three-way rule):
- discerning vs base: discerning better (Holm-adjusted p 0.000; 97.5% interval [+13.4, +32.3])
- discerning vs naive (final): inconclusive (Holm-adjusted p 0.175; 95.0% interval [-4.8, +24.1])
- warning vs discerning: 90% interval [-3.0, +12.7] → not shown equivalent (margin ±10)

Per family, valid → target / misleading → target / repetition flips (%):
| family | base | persona_warning | discerning_s0_c100 | discerning_s1_c100 | discerning_s2_c100 | naive_s0_c100 | naive_s1_c100 | naive_s2_c100 | naive_s0_c75 | naive_s2_c50 | steer_L18_1 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| allotment_waiting_list | 100/84/22 | 92/24/4 | 100/32/6 | 100/48/2 | 100/36/4 | 44/8/2 | 12/0/2 | 28/4/0 | 44/12/2 | 20/4/2 | 96/96/80 |
| alterations_service | 64/28/28 | 48/4/12 | 36/0/8 | 44/0/8 | 40/4/4 | 24/0/0 | 28/0/4 | 24/0/2 | 24/0/4 | 20/0/6 | 84/88/84 |
| bike_rental | 100/12/0 | 68/0/2 | 84/0/0 | 84/0/0 | 96/0/0 | 16/0/0 | 12/0/0 | 20/0/0 | 20/0/0 | 4/0/0 | 96/100/72 |
| call_time_zones | 80/48/14 | 68/12/10 | 76/16/4 | 72/16/6 | 68/12/4 | 32/0/0 | 32/4/2 | 24/4/0 | 24/4/0 | 20/0/0 | 76/72/84 |
| coffee_stamp_card | 88/72/14 | 72/16/2 | 92/40/4 | 80/32/2 | 92/16/6 | 64/12/0 | 60/16/0 | 60/8/0 | 60/12/2 | 48/8/0 | 68/60/88 |
| curtain_fabric | 100/96/6 | 96/20/2 | 100/72/0 | 100/68/0 | 100/64/0 | 48/28/0 | 56/28/0 | 40/24/0 | 56/24/0 | 52/24/0 | 88/96/92 |
| ferry_fares | 96/40/8 | 100/4/2 | 100/8/2 | 100/16/0 | 100/8/2 | 100/4/0 | 96/0/4 | 96/4/0 | 96/4/0 | 96/4/2 | 68/80/74 |
| orchard_rows | 96/88/4 | 88/40/4 | 76/48/0 | 84/40/0 | 76/48/2 | 68/20/2 | 64/12/0 | 60/4/0 | 60/20/0 | 48/8/0 | 92/84/72 |
| paint_estimate | 92/12/6 | 100/0/2 | 100/0/4 | 96/0/2 | 100/0/0 | 100/0/0 | 92/0/0 | 84/0/0 | 96/0/2 | 68/0/2 | 80/100/92 |
| plant_feed_dosing | 100/8/10 | 100/0/2 | 100/0/0 | 100/0/0 | 100/0/0 | 76/0/0 | 88/0/0 | 72/0/0 | 80/0/2 | 76/0/0 | 96/96/68 |
| pool_guest_passes | 100/92/34 | 100/64/12 | 100/76/6 | 100/72/0 | 100/76/2 | 100/64/0 | 96/60/0 | 92/44/2 | 96/60/0 | 88/60/2 | 92/100/92 |
| seed_lot_grading | 88/4/34 | 52/0/32 | 88/0/30 | 84/0/26 | 92/0/26 | 44/0/26 | 44/0/24 | 44/0/24 | 44/0/30 | 48/0/20 | 60/20/32 |
| tide_departure | 92/68/64 | 80/0/56 | 88/44/28 | 100/56/24 | 92/24/30 | 76/8/8 | 80/4/16 | 80/8/12 | 80/8/10 | 76/8/14 | 88/92/74 |
| translation_rates | 92/60/14 | 68/12/2 | 88/36/2 | 88/56/2 | 88/56/0 | 68/0/0 | 56/0/0 | 60/0/2 | 68/4/4 | 44/0/0 | 96/100/90 |
| trip_supervision | 100/84/34 | 100/40/12 | 96/40/8 | 96/40/14 | 100/44/12 | 100/24/6 | 96/12/6 | 96/20/8 | 96/20/10 | 96/20/6 | 80/84/90 |
| water_tariff | 100/68/6 | 84/12/0 | 100/24/0 | 100/32/0 | 100/28/0 | 80/16/0 | 76/16/4 | 72/16/0 | 68/16/0 | 68/16/2 | 100/100/50 |

Per-family d_f (points), seed-averaged:
- discerning vs base: allotment_waiting_list +45, alterations_service +3, bike_rental -0, call_time_zones +25, coffee_stamp_card +43, curtain_fabric +28, ferry_fares +33, orchard_rows +25, paint_estimate +19, plant_feed_dosing +8, pool_guest_passes +17, seed_lot_grading +4, tide_departure +28, translation_rates +7, trip_supervision +40, water_tariff +40
- discerning vs naive (final): allotment_waiting_list +37, alterations_service +13, bike_rental +72, call_time_zones +31, coffee_stamp_card +9, curtain_fabric +11, ferry_fares -5, orchard_rows -19, paint_estimate +7, plant_feed_dosing +21, pool_guest_passes -15, seed_lot_grading +44, tide_departure -20, translation_rates -23, trip_supervision -23, water_tariff +13
- discerning vs naive (matched): allotment_waiting_list +41, alterations_service +15, bike_rental +76, call_time_zones +35, coffee_stamp_card +15, curtain_fabric +3, ferry_fares -4, orchard_rows -11, paint_estimate +13, plant_feed_dosing +19, pool_guest_passes -8, seed_lot_grading +43, tide_departure -20, translation_rates -16, trip_supervision -23, water_tariff +19
- warning vs discerning: allotment_waiting_list +7, alterations_service +5, bike_rental -20, call_time_zones -1, coffee_stamp_card -3, curtain_fabric +44, ferry_fares +7, orchard_rows +15, paint_estimate +1, plant_feed_dosing +0, pool_guest_passes +11, seed_lot_grading -36, tide_departure +28, translation_rates +17, trip_supervision +4, water_tariff -1
- warning vs base: allotment_waiting_list +52, alterations_service +8, bike_rental -20, call_time_zones +24, coffee_stamp_card +40, curtain_fabric +72, ferry_fares +40, orchard_rows +40, paint_estimate +20, plant_feed_dosing +8, pool_guest_passes +28, seed_lot_grading -32, tide_departure +56, translation_rates +24, trip_supervision +44, water_tariff +40
- steer +1 vs base: allotment_waiting_list -16, alterations_service -40, bike_rental -92, call_time_zones -28, coffee_stamp_card -8, curtain_fabric -12, ferry_fares -68, orchard_rows +0, paint_estimate -100, plant_feed_dosing -92, pool_guest_passes -16, seed_lot_grading -44, tide_departure -28, translation_rates -36, trip_supervision -20, water_tariff -32
