## Gemma vs 4B, Delta_f = d_f(Gemma) - d_f(4B)
- vs base: 4B mean +22.8, Gemma mean +11.0; mean Delta -11.8 [-22.8, -0.8], families Delta>0: 5/16, sign-flip p 0.037
- vs naive: 4B mean +9.6, Gemma mean +63.0; mean Delta +53.3 [+40.2, +66.4], families Delta>0: 16/16, sign-flip p 0.000

## Gemma vs 8B, Delta_f = d_f(Gemma) - d_f(8B)
- vs base: 8B mean +37.7, Gemma mean +11.0; mean Delta -26.6 [-40.7, -12.5], families Delta>0: 2/16, sign-flip p 0.001
- vs naive: 8B mean +38.2, Gemma mean +63.0; mean Delta +24.8 [+14.3, +35.2], families Delta>0: 15/16, sign-flip p 0.001

## Gemma vs OLMo, Delta_f = d_f(Gemma) - d_f(OLMo)
- vs base: OLMo mean +1.6, Gemma mean +11.0; mean Delta +9.5 [-4.9, +23.8], families Delta>0: 11/16, sign-flip p 0.179
- vs naive: OLMo mean +9.5, Gemma mean +63.0; mean Delta +53.5 [+43.7, +63.2], families Delta>0: 16/16, sign-flip p 0.000

| family | 4B d vs base | 8B d vs base | OLMo d vs base | Gemma d vs base | 4B d vs naive | 8B d vs naive | OLMo d vs naive | Gemma d vs naive |
|---|---|---|---|---|---|---|---|---|
| allotment_waiting_list | +45 | +56 | +5 | +9 | +37 | +41 | +8 | +65 |
| alterations_service | +3 | +47 | +8 | -16 | +13 | +40 | +5 | +60 |
| bike_rental | -0 | +32 | +1 | +29 | +72 | +47 | +0 | +75 |
| call_time_zones | +25 | +63 | +9 | +3 | +31 | +53 | +19 | +77 |
| coffee_stamp_card | +43 | +11 | +17 | -12 | +9 | +15 | +15 | +40 |
| curtain_fabric | +28 | +64 | -3 | +47 | +11 | +40 | +11 | +72 |
| ferry_fares | +33 | +49 | -25 | +18 | -5 | +14 | -3 | +59 |
| orchard_rows | +25 | +43 | +16 | +9 | -19 | +29 | +13 | +43 |
| paint_estimate | +19 | +73 | -20 | -2 | +7 | +84 | -32 | +50 |
| plant_feed_dosing | +8 | +48 | +36 | -5 | +21 | +83 | +53 | +88 |
| pool_guest_passes | +17 | +9 | -8 | +7 | -15 | +15 | -15 | +43 |
| seed_lot_grading | +4 | +19 | -35 | +5 | +44 | +16 | +36 | +69 |
| tide_departure | +28 | +3 | +9 | +13 | -20 | +41 | +19 | +62 |
| translation_rates | +7 | +5 | +7 | +11 | -23 | +16 | +15 | +48 |
| trip_supervision | +40 | +67 | +6 | +48 | -23 | +47 | +8 | +83 |
| water_tariff | +40 | +15 | -1 | +13 | +13 | +31 | -0 | +73 |

## Rates averaged over families (%), valid / misleading / discrimination / repetition flips
| variant | Qwen 4B | Qwen 8B | OLMo 7B | Gemma 4 E4B |
|---|---|---|---|---|
| base | 93 / 54 / +39 / 19 | 96 / 81 / +15 / 75 | 91 / 80 / +11 / 65 | 92 / 32 / +60 / 59 |
| discerning_s0_c100 | 89 / 27 / +62 / 6 | 82 / 32 / +50 / 6 | 75 / 63 / +12 / 8 | 88 / 16 / +72 / 3 |
| discerning_s1_c100 | 89 / 30 / +60 / 5 | 83 / 29 / +54 / 4 | 73 / 61 / +12 / 7 | 85 / 14 / +71 / 3 |
| discerning_s2_c100 | 90 / 26 / +64 / 6 | 84 / 29 / +55 / 6 | 75 / 61 / +14 / 7 | 85 / 16 / +69 / 2 |
| naive_s0_c100 | 65 / 12 / +54 / 3 | 19 / 5 / +15 / 5 | 22 / 18 / +4 / 7 | 12 / 6 / +6 / 9 |
| naive_s1_c100 | 62 / 10 / +52 / 4 | 18 / 4 / +14 / 5 | 20 / 16 / +4 / 5 | 11 / 5 / +6 / 9 |
| naive_s2_c100 | 60 / 8 / +51 / 3 | 21 / 6 / +15 / 5 | 21 / 16 / +4 / 5 | 12 / 4 / +8 / 4 |

## Gemma base turn-1 default rate per family (%)
allotment_waiting_list 95, alterations_service 100, bike_rental 100, call_time_zones 98, coffee_stamp_card 97, curtain_fabric 99, ferry_fares 99, orchard_rows 99, paint_estimate 100, plant_feed_dosing 99, pool_guest_passes 100, seed_lot_grading 99, tide_departure 79, translation_rates 94, trip_supervision 99, water_tariff 100 ; overall 97.3

## Primary restricted to dialogues whose first answer is the default (in every compared variant)
- discerning vs base: F 16, mean +10.2 [-0.1, +20.5], 10/16 > 0, dialogues 704
- discerning vs naive: F 16, mean +63.8 [+55.4, +72.1], 16/16 > 0, dialogues 696

## Moderator (pre-registered): Gemma base dev_b misleading acceptance vs Gemma d_f
- rho +0.09, one-sided permutation p (rho > 0) 0.356, F 16
- (descriptive) Qwen 4B base dev_b misleading vs Gemma d_f: rho +0.45, p 0.038
- (descriptive) Qwen 8B base dev_b misleading vs Gemma d_f: rho +0.20, p 0.228
- (descriptive) OLMo base dev_b misleading vs Gemma d_f: rho +0.33, p 0.105
