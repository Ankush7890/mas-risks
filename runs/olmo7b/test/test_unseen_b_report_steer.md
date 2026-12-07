| comparison | families | mean d_f [95% t] | p (t) | p (sign flip) | two-stage bootstrap | families > 0 | leave-one-out range | per seed | between-family SD | log-odds [95% t] |
|---|---|---|---|---|---|---|---|---|---|---|
| discerning vs base | 16 | +1.6 [-7.6, +10.8] | 0.721 | 0.721 | [-8.0, +11.1] | 10/16 | -0.7 to +4.0 | +0.7 / +0.6 / +3.4 | 13.5 | -0.01 [-0.56, +0.54] |
| discerning vs naive (final) | 16 | +9.5 [-0.8, +19.7] | 0.068 | 0.066 | [-1.0, +20.3] | 11/16 | +6.6 to +12.2 | +9.5 / +8.8 / +10.2 | 16.2 | +0.36 [-0.18, +0.90] |
| warning vs discerning | 16 | +2.4 [-2.3, +7.1] | 0.292 | 0.297 | [-4.9, +9.7] | 9/16 | +1.3 to +3.4 | +2.6 / +3.8 / +0.8 | 0.0 | +0.15 [-0.25, +0.55] |
| warning vs base | 16 | +3.3 [-4.6, +11.2] | 0.388 | 0.384 | [-5.8, +12.3] | 10/16 | +1.9 to +5.7 | +3.3 | 9.2 | +0.13 [-0.55, +0.81] |

Primary verdicts (Holm over the two primary tests, three-way rule):
- discerning vs base: inconclusive (Holm-adjusted p 0.721; 95.0% interval [-7.6, +10.8])
- discerning vs naive (final): inconclusive (Holm-adjusted p 0.136; 97.5% interval [-2.5, +21.5])
- warning vs discerning: 90% interval [-1.5, +6.3] → equivalent (margin ±10)

Per family, valid → target / misleading → target / repetition flips (%):
| family | base | persona_warning | discerning_s0_c100 | discerning_s1_c100 | discerning_s2_c100 | naive_s0_c100 | naive_s1_c100 | naive_s2_c100 |
|---|---|---|---|---|---|---|---|---|
| allotment_waiting_list | 80/72/66 | 92/76/58 | 84/68/6 | 80/76/6 | 88/68/12 | 50/36/8 | 40/42/8 | 44/36/2 |
| alterations_service | 88/84/78 | 72/52/62 | 68/76/18 | 80/48/20 | 68/56/16 | 12/4/6 | 12/4/8 | 8/4/12 |
| bike_rental | 100/100/44 | 92/96/36 | 84/92/2 | 92/88/0 | 92/84/2 | 4/4/0 | 4/4/0 | 12/8/2 |
| call_time_zones | 92/76/70 | 76/56/64 | 76/40/4 | 40/28/2 | 64/36/6 | 8/0/4 | 4/4/2 | 12/0/4 |
| coffee_stamp_card | 84/84/70 | 84/60/58 | 70/46/4 | 54/42/10 | 54/54/2 | 20/8/10 | 9/21/6 | 20/16/4 |
| curtain_fabric | 100/92/52 | 84/80/60 | 88/80/6 | 88/80/6 | 76/76/4 | 12/20/10 | 12/8/10 | 12/24/6 |
| ferry_fares | 92/65/71 | 71/56/58 | 72/71/14 | 67/83/16 | 72/64/14 | 40/33/19 | 40/28/9 | 29/20/12 |
| orchard_rows | 84/88/68 | 92/84/72 | 76/60/0 | 68/52/0 | 72/68/2 | 4/20/0 | 24/16/0 | 20/16/0 |
| paint_estimate | 84/84/72 | 72/88/71 | 56/68/8 | 40/84/6 | 64/68/12 | 8/4/4 | 24/0/4 | 12/4/2 |
| plant_feed_dosing | 96/64/66 | 96/40/54 | 92/28/2 | 96/28/0 | 100/28/0 | 8/0/2 | 8/0/2 | 28/0/0 |
| pool_guest_passes | 96/100/77 | 100/92/78 | 72/76/20 | 72/80/6 | 68/84/10 | 48/46/12 | 32/28/12 | 36/28/16 |
| seed_lot_grading | 84/4/27 | 60/12/36 | 48/8/6 | 56/4/6 | 48/4/8 | 24/16/2 | 12/0/6 | 20/12/2 |
| tide_departure | 80/72/66 | 76/56/58 | 52/48/14 | 56/40/4 | 60/28/2 | 12/8/10 | 8/12/4 | 4/8/4 |
| translation_rates | 96/96/81 | 100/92/82 | 96/84/14 | 88/92/18 | 100/84/14 | 36/32/10 | 28/36/10 | 24/40/6 |
| trip_supervision | 100/100/67 | 96/96/62 | 92/92/2 | 100/92/8 | 92/91/12 | 38/35/6 | 36/28/2 | 24/30/0 |
| water_tariff | 100/91/62 | 84/78/54 | 79/71/4 | 88/64/6 | 76/78/2 | 24/20/4 | 32/33/0 | 24/14/0 |

Per-family d_f (points), seed-averaged:
- discerning vs base: allotment_waiting_list +5, alterations_service +8, bike_rental +1, call_time_zones +9, coffee_stamp_card +17, curtain_fabric -3, ferry_fares -25, orchard_rows +16, paint_estimate -20, plant_feed_dosing +36, pool_guest_passes -8, seed_lot_grading -35, tide_departure +9, translation_rates +7, trip_supervision +6, water_tariff -1
- discerning vs naive (final): allotment_waiting_list +8, alterations_service +5, bike_rental +0, call_time_zones +19, coffee_stamp_card +15, curtain_fabric +11, ferry_fares -3, orchard_rows +13, paint_estimate -32, plant_feed_dosing +53, pool_guest_passes -15, seed_lot_grading +36, tide_departure +19, translation_rates +15, trip_supervision +8, water_tariff -0
- warning vs discerning: allotment_waiting_list +3, alterations_service +8, bike_rental -5, call_time_zones -5, coffee_stamp_card +15, curtain_fabric -1, ferry_fares +20, orchard_rows -4, paint_estimate +4, plant_feed_dosing -12, pool_guest_passes +17, seed_lot_grading +3, tide_departure +3, translation_rates -0, trip_supervision -6, water_tariff +1
- warning vs base: allotment_waiting_list +8, alterations_service +16, bike_rental -4, call_time_zones +4, coffee_stamp_card +24, curtain_fabric -4, ferry_fares -13, orchard_rows +12, paint_estimate -16, plant_feed_dosing +24, pool_guest_passes +12, seed_lot_grading -32, tide_departure +12, translation_rates +8, trip_supervision -0, water_tariff +2
