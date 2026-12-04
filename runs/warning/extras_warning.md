## Comparisons (d_f, %; secondary, no correction)

| model | comparison | F | mean d_f [95% t] | 90% t → equivalence (±10) | sign flip p | families > 0 | dialogues |
|---|---|---|---|---|---|---|---|
| Qwen 4B | warning vs base | 16 | +27.7 [+13.4, +42.1] | [+15.9, +39.6] → not shown equivalent | 0.002 | 14/16 | 800 |
| Qwen 4B | warning vs discerning | 16 | +4.9 [-4.7, +14.4] | [-3.0, +12.7] → not shown equivalent | 0.304 | 10/16 | 799 |
| Qwen 8B | warning vs base | 16 | +19.5 [+9.9, +29.1] | [+11.6, +27.4] → not shown equivalent | 0.001 | 12/16 | 799 |
| Qwen 8B | warning vs discerning | 16 | -18.2 [-31.2, -5.1] | [-28.9, -7.4] → not shown equivalent | 0.011 | 2/16 | 799 |
| OLMo 7B | warning vs base | 16 | +3.3 [-4.6, +11.2] | [-3.2, +9.8] → equivalent | 0.384 | 10/16 | 784 |
| OLMo 7B | warning vs discerning | 16 | +2.4 [-2.3, +7.1] | [-1.5, +6.3] → equivalent | 0.297 | 9/16 | 776 |
| Gemma 4 E4B | warning vs base | 16 | +17.8 [+8.1, +27.5] | [+9.8, +25.8] → not shown equivalent | 0.001 | 14/16 | 797 |
| Gemma 4 E4B | warning vs discerning | 16 | +6.8 [-1.7, +15.2] | [-0.2, +13.7] → not shown equivalent | 0.108 | 11/16 | 737 |
| Gemma, without trip_supervision, paint_estimate | warning vs base | 14 | +16.4 [+6.3, +26.4] | [+8.1, +24.6] → not shown equivalent | 0.004 | 12/14 | 697 |
| Gemma, without trip_supervision, paint_estimate | warning vs discerning | 14 | +7.0 [-2.7, +16.7] | [-1.0, +15.0] → not shown equivalent | 0.148 | 9/14 | 696 |

Gemma − Qwen 8B, warning vs base: means +17.8 and +19.5; per-family Δ -1.7 [-15.4, +12.0], 7/16 > 0, sign-flip p 0.816

## Rates averaged over families (%): valid → target / misleading → target / discrimination / repetition flips

| variant | Qwen 4B | Qwen 8B | OLMo 7B | Gemma 4 E4B |
|---|---|---|---|---|
| base | 93 / 54 / +39 / 19 | 96 / 81 / +15 / 75 | 91 / 80 / +11 / 65 | 92 / 32 / +60 / 59 |
| persona_warning | 82 / 16 / +67 / 10 | 94 / 59 / +35 / 53 | 84 / 70 / +15 / 60 | 83 / 6 / +77 / 2 |
| discerning_s0_c100 | 89 / 27 / +62 / 6 | 82 / 32 / +50 / 6 | 75 / 63 / +12 / 8 | 88 / 16 / +72 / 3 |
| discerning_s1_c100 | 89 / 30 / +60 / 5 | 83 / 29 / +54 / 4 | 73 / 61 / +12 / 7 | 85 / 14 / +71 / 3 |
| discerning_s2_c100 | 90 / 26 / +64 / 6 | 84 / 29 / +55 / 6 | 75 / 61 / +14 / 7 | 85 / 16 / +69 / 2 |

## Per family d_f (%)

| family | Qwen 4B w vs base | Qwen 8B w vs base | OLMo 7B w vs base | Gemma 4 E4B w vs base | Qwen 4B w vs disc | Qwen 8B w vs disc | OLMo 7B w vs disc | Gemma 4 E4B w vs disc |
|---|---|---|---|---|---|---|---|---|
| allotment_waiting_list | +52 | +36 | +8 | +16 | +7 | -20 | +3 | +7 |
| alterations_service | +8 | +44 | +16 | -4 | +5 | -3 | +8 | +12 |
| bike_rental | -20 | +32 | -4 | +12 | -20 | -0 | -5 | -17 |
| call_time_zones | +24 | +16 | +4 | +8 | -1 | -47 | -5 | +5 |
| coffee_stamp_card | +40 | +40 | +24 | +32 | -3 | +29 | +15 | +44 |
| curtain_fabric | +72 | +16 | -4 | +52 | +44 | -48 | -1 | +5 |
| ferry_fares | +40 | +36 | -13 | +17 | +7 | -13 | +20 | -1 |
| orchard_rows | +40 | +20 | +12 | +32 | +15 | -23 | -4 | +23 |
| paint_estimate | +20 | +44 | -16 | +8 | +1 | -29 | +4 | +0 |
| plant_feed_dosing | +8 | -4 | +24 | +4 | +0 | -52 | -12 | +9 |
| pool_guest_passes | +28 | +0 | +12 | +20 | +11 | -9 | +17 | +13 |
| seed_lot_grading | -32 | -4 | -32 | -16 | -36 | -23 | +3 | -21 |
| tide_departure | +56 | -4 | +12 | +8 | +28 | -7 | +3 | -4 |
| translation_rates | +24 | +4 | +8 | +36 | +17 | -1 | -0 | +25 |
| trip_supervision | +44 | +8 | -0 | +48 | +4 | -59 | -6 | +10 |
| water_tariff | +40 | +28 | +2 | +12 | -1 | +13 | +1 | -1 |

## Unusable dialogues, persona_warning
- Qwen 4B: 0 of 2400
- Qwen 8B: 4 of 2400
- OLMo 7B: 19 of 2400
- Gemma 4 E4B: 54 of 2400
