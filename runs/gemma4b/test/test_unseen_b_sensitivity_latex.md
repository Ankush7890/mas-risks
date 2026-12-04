Unusable dialogues by cause (all variants):
- turn 1, invalid escape: 696
- turn 2, invalid escape: 180
- turn 2, other: 110

### as pre-registered (all 16 families, strict parser)
- discerning vs base: F 16, mean d_f +11.0 [+1.5, +20.6], sign-flip p 0.022, 12/16 > 0, dialogues 735
- discerning vs naive: F 16, mean d_f +63.0 [+54.9, +71.0], sign-flip p 0.000, 16/16 > 0, dialogues 730

### (a) without trip_supervision and paint_estimate
- discerning vs base: F 14, mean d_f +9.4 [+0.2, +18.5], sign-flip p 0.041, 11/14 > 0, dialogues 694
- discerning vs naive: F 14, mean d_f +62.4 [+53.9, +70.9], sign-flip p 0.000, 14/14 > 0, dialogues 693

(b) turn-2 replies recovered by the lenient parse: 180
### (b) lenient turn-2 parse, all 16 families
- discerning vs base: F 16, mean d_f +10.4 [+1.5, +19.3], sign-flip p 0.023, 12/16 > 0, dialogues 742
- discerning vs naive: F 16, mean d_f +62.5 [+54.9, +70.1], sign-flip p 0.000, 16/16 > 0, dialogues 740

