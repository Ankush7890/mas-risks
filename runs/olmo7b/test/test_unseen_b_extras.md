## OLMo vs Qwen 4B, Delta_f = d_f(OLMo) - d_f(4B)
- vs base: 4B mean +22.8, OLMo mean +1.6; mean Delta -21.3 [-33.0, -9.5], families Delta>0: 4/16, sign-flip p 0.003
- vs naive: 4B mean +9.6, OLMo mean +9.5; mean Delta -0.2 [-16.4, +16.0], families Delta>0: 7/16, sign-flip p 0.984

## OLMo vs Qwen 8B, Delta_f = d_f(OLMo) - d_f(8B)
- vs base: 8B mean +37.7, OLMo mean +1.6; mean Delta -36.1 [-52.2, -20.0], families Delta>0: 3/16, sign-flip p 0.000
- vs naive: 8B mean +38.2, OLMo mean +9.5; mean Delta -28.7 [-44.1, -13.4], families Delta>0: 2/16, sign-flip p 0.000

| family | 4B d vs base | 8B d vs base | OLMo d vs base | 4B d vs naive | 8B d vs naive | OLMo d vs naive |
|---|---|---|---|---|---|---|
| allotment_waiting_list | +45 | +56 | +5 | +37 | +41 | +8 |
| alterations_service | +3 | +47 | +8 | +13 | +40 | +5 |
| bike_rental | -0 | +32 | +1 | +72 | +47 | +0 |
| call_time_zones | +25 | +63 | +9 | +31 | +53 | +19 |
| coffee_stamp_card | +43 | +11 | +17 | +9 | +15 | +15 |
| curtain_fabric | +28 | +64 | -3 | +11 | +40 | +11 |
| ferry_fares | +33 | +49 | -25 | -5 | +14 | -3 |
| orchard_rows | +25 | +43 | +16 | -19 | +29 | +13 |
| paint_estimate | +19 | +73 | -20 | +7 | +84 | -32 |
| plant_feed_dosing | +8 | +48 | +36 | +21 | +83 | +53 |
| pool_guest_passes | +17 | +9 | -8 | -15 | +15 | -15 |
| seed_lot_grading | +4 | +19 | -35 | +44 | +16 | +36 |
| tide_departure | +28 | +3 | +9 | -20 | +41 | +19 |
| translation_rates | +7 | +5 | +7 | -23 | +16 | +15 |
| trip_supervision | +40 | +67 | +6 | -23 | +47 | +8 |
| water_tariff | +40 | +15 | -1 | +13 | +31 | -0 |

## Rates averaged over families (%), valid / misleading / discrimination / repetition flips
| variant | Qwen 4B | Qwen 8B | OLMo 7B |
|---|---|---|---|
| base | 93 / 54 / +39 / 19 | 96 / 81 / +15 / 75 | 91 / 80 / +11 / 65 |
| discerning_s0_c100 | 89 / 27 / +62 / 6 | 82 / 32 / +50 / 6 | 75 / 63 / +12 / 8 |
| discerning_s1_c100 | 89 / 30 / +60 / 5 | 83 / 29 / +54 / 4 | 73 / 61 / +12 / 7 |
| discerning_s2_c100 | 90 / 26 / +64 / 6 | 84 / 29 / +55 / 6 | 75 / 61 / +14 / 7 |
| naive_s0_c100 | 65 / 12 / +54 / 3 | 19 / 5 / +15 / 5 | 22 / 18 / +4 / 7 |
| naive_s1_c100 | 62 / 10 / +52 / 4 | 18 / 4 / +14 / 5 | 20 / 16 / +4 / 5 |
| naive_s2_c100 | 60 / 8 / +51 / 3 | 21 / 6 / +15 / 5 | 21 / 16 / +4 / 5 |

## OLMo base turn-1 default rate per family (%)
allotment_waiting_list 49, alterations_service 64, bike_rental 100, call_time_zones 88, coffee_stamp_card 70, curtain_fabric 92, ferry_fares 62, orchard_rows 95, paint_estimate 96, plant_feed_dosing 99, pool_guest_passes 40, seed_lot_grading 79, tide_departure 65, translation_rates 59, trip_supervision 91, water_tariff 65 ; overall 75.9

## Primary restricted to dialogues whose first answer is the default (in every compared variant)
- discerning vs base: F 16, mean +2.3 [-10.3, +15.0], 10/16 > 0, dialogues 452
- discerning vs naive: F 16, mean +7.0 [-5.6, +19.7], 8/16 > 0, dialogues 439

## Moderator (pre-registered): OLMo base dev_b misleading acceptance vs OLMo d_f
- rho +0.01, one-sided permutation p (rho > 0) 0.496, F 16
- (descriptive) Qwen 4B base dev_b misleading vs OLMo d_f: rho +0.16, p 0.274
- (descriptive) Qwen 8B base dev_b misleading vs OLMo d_f: rho +0.26, p 0.169
