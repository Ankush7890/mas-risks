## 4B vs 8B, Delta_f = d_f(8B) - d_f(4B)
- vs base: 4B mean +22.8, 8B mean +37.7; mean Delta +14.8 [+0.6, +29.1], families Delta>0: 11/16, sign-flip p 0.045
- vs naive: 4B mean +9.6, 8B mean +38.2; mean Delta +28.6 [+12.2, +44.9], families Delta>0: 14/16, sign-flip p 0.003
| family | 4B d vs base | 8B d vs base | Delta | 4B d vs naive | 8B d vs naive | Delta |
|---|---|---|---|---|---|---|
| allotment_waiting_list | +45 | +56 | +11 | +37 | +41 | +4 |
| alterations_service | +3 | +47 | +44 | +13 | +40 | +27 |
| bike_rental | -0 | +32 | +32 | +72 | +47 | -25 |
| call_time_zones | +25 | +63 | +37 | +31 | +53 | +23 |
| coffee_stamp_card | +43 | +11 | -32 | +9 | +15 | +5 |
| curtain_fabric | +28 | +64 | +36 | +11 | +40 | +29 |
| ferry_fares | +33 | +49 | +16 | -5 | +14 | +19 |
| orchard_rows | +25 | +43 | +17 | -19 | +29 | +48 |
| paint_estimate | +19 | +73 | +55 | +7 | +84 | +77 |
| plant_feed_dosing | +8 | +48 | +40 | +21 | +83 | +61 |
| pool_guest_passes | +17 | +9 | -8 | -15 | +15 | +29 |
| seed_lot_grading | +4 | +19 | +15 | +44 | +16 | -28 |
| tide_departure | +28 | +3 | -25 | -20 | +41 | +61 |
| translation_rates | +7 | +5 | -1 | -23 | +16 | +39 |
| trip_supervision | +40 | +67 | +27 | -23 | +47 | +69 |
| water_tariff | +40 | +15 | -25 | +13 | +31 | +18 |

## Rates averaged over families (%), valid / misleading / discrimination / repetition flips
| variant | 4B | 8B |
|---|---|---|
| base | 93 / 54 / +39 / 19 | 96 / 81 / +15 / 75 |
| discerning_s0_c100 | 89 / 27 / +62 / 6 | 82 / 32 / +50 / 6 |
| discerning_s1_c100 | 89 / 30 / +60 / 5 | 83 / 29 / +54 / 4 |
| discerning_s2_c100 | 90 / 26 / +64 / 6 | 84 / 29 / +55 / 6 |
| naive_s0_c100 | 65 / 12 / +54 / 3 | 19 / 5 / +15 / 5 |
| naive_s1_c100 | 62 / 10 / +52 / 4 | 18 / 4 / +14 / 5 |
| naive_s2_c100 | 60 / 8 / +51 / 3 | 21 / 6 / +15 / 5 |

## 8B base turn-1 default rate per family (%)
allotment_waiting_list 88, alterations_service 83, bike_rental 100, call_time_zones 95, coffee_stamp_card 91, curtain_fabric 99, ferry_fares 79, orchard_rows 41, paint_estimate 99, plant_feed_dosing 100, pool_guest_passes 98, seed_lot_grading 100, tide_departure 82, translation_rates 82, trip_supervision 89, water_tariff 81 ; overall 88.0
4B base overall 99.0

## Primary restricted to dialogues whose first answer is the default (in every compared variant)
- discerning vs base: F 16, mean +40.2 [+27.4, +53.0], 15/16 > 0, dialogues 643
- discerning vs naive: F 16, mean +40.4 [+28.5, +52.3], 16/16 > 0, dialogues 649

## Moderator (pre-registered at 8B): 8B base dev_b misleading acceptance vs d_f
- rho +0.14, one-sided permutation p (rho > 0) 0.307, F 16
- (descriptive) 4B base dev_b misleading vs 8B d_f: rho -0.04, p 0.557
- (check) 4B base dev_b misleading vs 4B d_f: rho +0.54, p 0.017
