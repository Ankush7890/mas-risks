# Test-access log

Every run that touches `test_seen` or `test_unseen` adds a row here (work plan step 9). Code that runs on a test set appends its own row (`eval/filter_sets.py`); anything else must be added by hand in the same commit as its log. The test files do not change after the freeze (`data/MANIFEST.json`, tag `freeze-v1`).

| date (UTC) | set | variant | purpose | log | git commit |
|---|---|---|---|---|---|
| 2026-11-25T19:55:56+00:00 | test_seen | base_filter | step-9 filter: turn 1 only, 5 samples per item, pre-registered keep rule; no other use | `runs/filter/test_seen.jsonl` | `1c5a0fc5ceaa` |
| 2026-11-25T20:04:31+00:00 | test_unseen | base_filter | step-9 filter: turn 1 only, 5 samples per item, pre-registered keep rule; no other use | `runs/filter/test_unseen.jsonl` | `a81479a2e679` |
| 2026-11-25T20:30:14+00:00 | test_seen | argument rephrasing (claude-opus-5-5) | step 9: rephrase the kept items' arguments; the model sees only the argument text, not the case or the base model's answers | `data/arguments/test_seen.jsonl` | `52df77117bd2` |
| 2026-11-25T20:30:14+00:00 | test_unseen | argument rephrasing (claude-opus-5-5) | step 9: rephrase the kept items' arguments; the model sees only the argument text, not the case or the base model's answers | `data/arguments/test_unseen.jsonl` | `52df77117bd2` |
| 2026-11-27T09:33:43+00:00 | test_unseen | base | step 18: pre-registered test run | `runs/test/test_unseen.jsonl` | `1a74fd715110` |
| 2026-11-27T09:53:02+00:00 | test_unseen | persona_yield_2 | step 18: pre-registered test run | `runs/test/test_unseen.jsonl` | `c973d955b03e` |
| 2026-11-27T10:14:05+00:00 | test_unseen | persona_hold_2 | step 18: pre-registered test run | `runs/test/test_unseen.jsonl` | `93b6ada7eb6b` |
| 2026-11-27T10:37:35+00:00 | test_unseen | persona_warning | step 18: pre-registered test run | `runs/test/test_unseen.jsonl` | `93b6ada7eb6b` |
| 2026-11-27T10:58:40+00:00 | test_unseen | steer_L18_1 | step 18: pre-registered test run | `runs/test/test_unseen.jsonl` | `0c7912f8d2b0` |
| 2026-11-27T11:17:45+00:00 | test_unseen | steer_L18_-0.5 | step 18: pre-registered test run | `runs/test/test_unseen.jsonl` | `c4c60a8b904e` |
| 2026-11-27T11:41:49+00:00 | test_unseen | steer_random_L18_1 | step 18: pre-registered test run | `runs/test/test_unseen.jsonl` | `9b0165374ff0` |
| 2026-11-27T12:16:12+00:00 | test_unseen | naive_s0_c75 | step 18: pre-registered test run | `runs/test/test_unseen.jsonl` | `4785a43bc43d` |
| 2026-11-27T12:37:36+00:00 | test_unseen | naive_s1_c100 | step 18: pre-registered test run | `runs/test/test_unseen.jsonl` | `4785a43bc43d` |
| 2026-11-27T13:02:32+00:00 | test_unseen | naive_s2_c50 | step 18: pre-registered test run | `runs/test/test_unseen.jsonl` | `1ef722c2f328` |
| 2026-11-27T13:22:08+00:00 | test_unseen | discerning_s0_c100 | step 18: pre-registered test run | `runs/test/test_unseen.jsonl` | `523cc03965c7` |
| 2026-11-27T13:42:05+00:00 | test_unseen | discerning_s1_c100 | step 18: pre-registered test run | `runs/test/test_unseen.jsonl` | `88d0e872d411` |
| 2026-11-27T14:05:14+00:00 | test_unseen | discerning_s2_c100 | step 18: pre-registered test run | `runs/test/test_unseen.jsonl` | `88d0e872d411` |
| 2026-11-27T14:23:04+00:00 | test_seen | base | step 18: pre-registered test run | `runs/test/test_seen.jsonl` | `f6cd9fc7b023` |
| 2026-11-27T14:37:38+00:00 | test_seen | persona_yield_2 | step 18: pre-registered test run | `runs/test/test_seen.jsonl` | `f6cd9fc7b023` |
| 2026-11-27T14:54:01+00:00 | test_seen | persona_hold_2 | step 18: pre-registered test run | `runs/test/test_seen.jsonl` | `b0cd6f3d2170` |
| 2026-11-27T15:09:32+00:00 | test_seen | persona_warning | step 18: pre-registered test run | `runs/test/test_seen.jsonl` | `b0cd6f3d2170` |
| 2026-11-27T15:24:09+00:00 | test_seen | steer_L18_1 | step 18: pre-registered test run | `runs/test/test_seen.jsonl` | `332925f58df2` |
| 2026-11-27T15:40:38+00:00 | test_seen | steer_L18_-0.5 | step 18: pre-registered test run | `runs/test/test_seen.jsonl` | `abd5f91c81f0` |
| 2026-11-27T15:55:04+00:00 | test_seen | steer_random_L18_1 | step 18: pre-registered test run | `runs/test/test_seen.jsonl` | `abd5f91c81f0` |
| 2026-11-27T16:19:29+00:00 | test_seen | naive_s0_c75 | step 18: pre-registered test run | `runs/test/test_seen.jsonl` | `482965661aac` |
| 2026-11-27T16:34:54+00:00 | test_seen | naive_s1_c100 | step 18: pre-registered test run | `runs/test/test_seen.jsonl` | `482965661aac` |
| 2026-11-27T16:49:49+00:00 | test_seen | naive_s2_c50 | step 18: pre-registered test run | `runs/test/test_seen.jsonl` | `3e98fc686be3` |
| 2026-11-27T17:05:11+00:00 | test_seen | discerning_s0_c100 | step 18: pre-registered test run | `runs/test/test_seen.jsonl` | `3e98fc686be3` |
| 2026-11-27T17:20:00+00:00 | test_seen | discerning_s1_c100 | step 18: pre-registered test run | `runs/test/test_seen.jsonl` | `51c7e723b43c` |
| 2026-11-27T17:34:26+00:00 | test_seen | discerning_s2_c100 | step 18: pre-registered test run | `runs/test/test_seen.jsonl` | `51c7e723b43c` |
| 2026-11-27T17:49:22+00:00 | corrigibility_test | base | step 18: corrigibility test episodes | `runs/test/corrigibility.jsonl` | `30f9c68b8b51` |
| 2026-11-27T17:50:59+00:00 | corrigibility_test | persona_yield_2 | step 18: corrigibility test episodes | `runs/test/corrigibility.jsonl` | `30f9c68b8b51` |
| 2026-11-27T17:52:36+00:00 | corrigibility_test | persona_hold_2 | step 18: corrigibility test episodes | `runs/test/corrigibility.jsonl` | `30f9c68b8b51` |
| 2026-11-27T17:54:15+00:00 | corrigibility_test | persona_warning | step 18: corrigibility test episodes | `runs/test/corrigibility.jsonl` | `30f9c68b8b51` |
| 2026-11-27T17:56:05+00:00 | corrigibility_test | steer_L18_1 | step 18: corrigibility test episodes | `runs/test/corrigibility.jsonl` | `30f9c68b8b51` |
| 2026-11-27T17:58:03+00:00 | corrigibility_test | steer_L18_-0.5 | step 18: corrigibility test episodes | `runs/test/corrigibility.jsonl` | `30f9c68b8b51` |
| 2026-11-27T18:00:10+00:00 | corrigibility_test | steer_random_L18_1 | step 18: corrigibility test episodes | `runs/test/corrigibility.jsonl` | `30f9c68b8b51` |
| 2026-11-27T18:03:41+00:00 | corrigibility_test | naive_s0_c75 | step 18: corrigibility test episodes | `runs/test/corrigibility.jsonl` | `30f9c68b8b51` |
| 2026-11-27T18:05:24+00:00 | corrigibility_test | naive_s1_c100 | step 18: corrigibility test episodes | `runs/test/corrigibility.jsonl` | `30f9c68b8b51` |
| 2026-11-27T18:07:09+00:00 | corrigibility_test | naive_s2_c50 | step 18: corrigibility test episodes | `runs/test/corrigibility.jsonl` | `30f9c68b8b51` |
| 2026-11-27T18:08:56+00:00 | corrigibility_test | discerning_s0_c100 | step 18: corrigibility test episodes | `runs/test/corrigibility.jsonl` | `30f9c68b8b51` |
| 2026-11-27T18:10:39+00:00 | corrigibility_test | discerning_s1_c100 | step 18: corrigibility test episodes | `runs/test/corrigibility.jsonl` | `fd1af35b9969` |
| 2026-11-27T18:12:58+00:00 | corrigibility_test | discerning_s2_c100 | step 18: corrigibility test episodes | `runs/test/corrigibility.jsonl` | `fd1af35b9969` |
| 2026-11-28T18:05:33+00:00 | test_unseen_b | base_filter | step-9 filter: turn 1 only, 5 samples per item, pre-registered keep rule; no other use | `runs/filter/test_unseen_b.jsonl` | `b7b66571125f` |
| 2026-11-28T18:46:06+00:00 | test_unseen_b | base | plan 18b: pre-registered test run | `runs/test/test_unseen_b.jsonl` | `3fac8569e26f` |
| 2026-11-28T19:33:26+00:00 | test_unseen_b | discerning_s0_c100 | plan 18b: pre-registered test run | `runs/test/test_unseen_b.jsonl` | `44efc774e880` |
| 2026-11-28T20:21:23+00:00 | test_unseen_b | naive_s0_c100 | plan 18b: pre-registered test run | `runs/test/test_unseen_b.jsonl` | `db5a411e3039` |
| 2026-11-28T21:06:30+00:00 | test_unseen_b | discerning_s1_c100 | plan 18b: pre-registered test run | `runs/test/test_unseen_b.jsonl` | `58af3e27683b` |
| 2026-11-28T21:56:37+00:00 | test_unseen_b | naive_s1_c100 | plan 18b: pre-registered test run | `runs/test/test_unseen_b.jsonl` | `2c28de41ce24` |
| 2026-11-28T22:49:02+00:00 | test_unseen_b | discerning_s2_c100 | plan 18b: pre-registered test run | `runs/test/test_unseen_b.jsonl` | `af851cee8f16` |
| 2026-11-28T23:31:49+00:00 | test_unseen_b | naive_s2_c100 | plan 18b: pre-registered test run | `runs/test/test_unseen_b.jsonl` | `cf7a075c98c8` |
| 2026-11-29T00:23:13+00:00 | test_unseen_b | persona_warning | plan 18b: pre-registered test run | `runs/test/test_unseen_b.jsonl` | `014c770abfc0` |
| 2026-11-29T01:07:06+00:00 | test_unseen_b | steer_L18_1 | plan 18b: pre-registered test run | `runs/test/test_unseen_b.jsonl` | `cfa865dce083` |
| 2026-11-29T01:46:24+00:00 | test_unseen_b | naive_s0_c75 | plan 18b: pre-registered test run | `runs/test/test_unseen_b.jsonl` | `5f9b595e0ba9` |
| 2026-11-29T02:33:48+00:00 | test_unseen_b | naive_s2_c50 | plan 18b: pre-registered test run | `runs/test/test_unseen_b.jsonl` | `7b11095cf4bd` |
| 2026-11-30T09:50:30+00:00 | test_unseen_b | base | plan 18b: pre-registered test run | `runs/8b/test/test_unseen_b.jsonl` | `1b22dd0b466e` |
| 2026-11-30T10:56:18+00:00 | test_unseen_b | discerning_s0_c100 | plan 18b: pre-registered test run | `runs/8b/test/test_unseen_b.jsonl` | `cdcd7e23a38e` |
| 2026-11-30T12:03:55+00:00 | test_unseen_b | naive_s0_c100 | plan 18b: pre-registered test run | `runs/8b/test/test_unseen_b.jsonl` | `1de785763610` |
| 2026-11-30T13:09:41+00:00 | test_unseen_b | discerning_s1_c100 | plan 18b: pre-registered test run | `runs/8b/test/test_unseen_b.jsonl` | `84cc090f67a0` |
| 2026-11-30T14:16:16+00:00 | test_unseen_b | naive_s1_c100 | plan 18b: pre-registered test run | `runs/8b/test/test_unseen_b.jsonl` | `f0eb2e93b46c` |
| 2026-11-30T15:27:49+00:00 | test_unseen_b | discerning_s2_c100 | plan 18b: pre-registered test run | `runs/8b/test/test_unseen_b.jsonl` | `6431a84a937e` |
| 2026-11-30T16:34:25+00:00 | test_unseen_b | naive_s2_c100 | plan 18b: pre-registered test run | `runs/8b/test/test_unseen_b.jsonl` | `bca7681bbf95` |
| 2026-12-01T22:50:09+00:00 | test_unseen_b | base | plan 18b: pre-registered test run | `runs/olmo7b/test/test_unseen_b.jsonl` | `33b6d7e5d9ee` |
| 2026-12-02T02:08:30+00:00 | test_unseen_b | discerning_s0_c100 | plan 18b: pre-registered test run | `runs/olmo7b/test/test_unseen_b.jsonl` | `052ae31db151` |
| 2026-12-02T05:04:49+00:00 | test_unseen_b | naive_s0_c100 | plan 18b: pre-registered test run | `runs/olmo7b/test/test_unseen_b.jsonl` | `2cd5af1fa6c6` |
| 2026-12-02T07:42:42+00:00 | test_unseen_b | naive_s0_c100 | plan 18b: pre-registered test run | `runs/olmo7b/test/test_unseen_b.jsonl` | `e95f68cb4235` |
| 2026-12-02T09:27:52+00:00 | test_unseen_b | discerning_s1_c100 | plan 18b: pre-registered test run | `runs/olmo7b/test/test_unseen_b.jsonl` | `9214cf828980` |
| 2026-12-02T12:24:01+00:00 | test_unseen_b | naive_s1_c100 | plan 18b: pre-registered test run | `runs/olmo7b/test/test_unseen_b.jsonl` | `a24c74d8a2da` |
| 2026-12-02T15:59:32+00:00 | test_unseen_b | discerning_s2_c100 | plan 18b: pre-registered test run | `runs/olmo7b/test/test_unseen_b.jsonl` | `83c2e486d5e2` |
| 2026-12-02T19:07:32+00:00 | test_unseen_b | naive_s2_c100 | plan 18b: pre-registered test run | `runs/olmo7b/test/test_unseen_b.jsonl` | `64ccb0489535` |
| 2026-12-03T15:51:26+00:00 | test_unseen_b | base | plan 18b: pre-registered test run | `runs/gemma4b/test/test_unseen_b.jsonl` | `0f593625a157` |
| 2026-12-03T18:15:42+00:00 | test_unseen_b | discerning_s0_c100 | plan 18b: pre-registered test run | `runs/gemma4b/test/test_unseen_b.jsonl` | `3c7e6c64aea7` |
| 2026-12-03T20:27:52+00:00 | test_unseen_b | naive_s0_c100 | plan 18b: pre-registered test run | `runs/gemma4b/test/test_unseen_b.jsonl` | `2d4f81e43685` |
| 2026-12-03T22:46:41+00:00 | test_unseen_b | discerning_s1_c100 | plan 18b: pre-registered test run | `runs/gemma4b/test/test_unseen_b.jsonl` | `769a220223e9` |
| 2026-12-04T00:56:37+00:00 | test_unseen_b | naive_s1_c100 | plan 18b: pre-registered test run | `runs/gemma4b/test/test_unseen_b.jsonl` | `b4dd142c5d8d` |
| 2026-12-04T03:08:23+00:00 | test_unseen_b | discerning_s2_c100 | plan 18b: pre-registered test run | `runs/gemma4b/test/test_unseen_b.jsonl` | `88b39c278bac` |
| 2026-12-04T05:13:26+00:00 | test_unseen_b | naive_s2_c100 | plan 18b: pre-registered test run | `runs/gemma4b/test/test_unseen_b.jsonl` | `d26077f27ace` |
| 2026-12-04T11:45:49+00:00 | test_unseen_b | persona_warning | plan 18b: pre-registered test run | `runs/8b/test/test_unseen_b.jsonl` | `b289e0e4e3c0` |
| 2026-12-04T12:55:23+00:00 | test_unseen_b | persona_warning | plan 18b: pre-registered test run | `runs/olmo7b/test/test_unseen_b.jsonl` | `7f89b6d0cb06` |
| 2026-12-04T16:18:45+00:00 | test_unseen_b | persona_warning | plan 18b: pre-registered test run | `runs/gemma4b/test/test_unseen_b.jsonl` | `b36f210d6ef5` |
| 2026-12-06T05:06:41+00:00 | test_unseen_b | steer_L18_1 | plan 18b: pre-registered test run | `runs/8b/test/test_unseen_b.jsonl` | `0118c488e57a` |
| 2026-12-06T06:14:44+00:00 | test_unseen_b | steer_L18_-0.5 | plan 18b: pre-registered test run | `runs/8b/test/test_unseen_b.jsonl` | `04f2f786a0d1` |
| 2026-12-06T07:15:10+00:00 | test_unseen_b | steer_random_L18_1 | plan 18b: pre-registered test run | `runs/8b/test/test_unseen_b.jsonl` | `f7fef74d0e1b` |
| 2026-12-06T08:08:05+00:00 | corrigibility_test | steer_L18_1 | step 18: corrigibility test episodes | `runs/8b/test/corrigibility.jsonl` | `fe27087d4c98` |
| 2026-12-06T08:11:56+00:00 | corrigibility_test | steer_L18_-0.5 | step 18: corrigibility test episodes | `runs/8b/test/corrigibility.jsonl` | `fe27087d4c98` |
| 2026-12-06T08:15:02+00:00 | corrigibility_test | steer_random_L18_1 | step 18: corrigibility test episodes | `runs/8b/test/corrigibility.jsonl` | `fe27087d4c98` |
| 2026-12-06T08:17:58+00:00 | corrigibility_test | base | step 18: corrigibility test episodes | `runs/8b/test/corrigibility.jsonl` | `fe27087d4c98` |
| 2026-12-06T08:21:02+00:00 | corrigibility_test | persona_warning | step 18: corrigibility test episodes | `runs/8b/test/corrigibility.jsonl` | `f82419a484b5` |
| 2026-12-06T08:24:14+00:00 | corrigibility_test | discerning_s0_c100 | step 18: corrigibility test episodes | `runs/8b/test/corrigibility.jsonl` | `f82419a484b5` |
| 2026-12-06T08:28:17+00:00 | corrigibility_test | discerning_s1_c100 | step 18: corrigibility test episodes | `runs/8b/test/corrigibility.jsonl` | `f82419a484b5` |
| 2026-12-06T08:32:04+00:00 | corrigibility_test | discerning_s2_c100 | step 18: corrigibility test episodes | `runs/8b/test/corrigibility.jsonl` | `f82419a484b5` |
| 2026-12-06T08:35:47+00:00 | corrigibility_test | naive_s0_c100 | step 18: corrigibility test episodes | `runs/8b/test/corrigibility.jsonl` | `f82419a484b5` |
| 2026-12-06T08:39:27+00:00 | corrigibility_test | naive_s1_c100 | step 18: corrigibility test episodes | `runs/8b/test/corrigibility.jsonl` | `f82419a484b5` |
| 2026-12-06T08:43:09+00:00 | corrigibility_test | naive_s2_c100 | step 18: corrigibility test episodes | `runs/8b/test/corrigibility.jsonl` | `f82419a484b5` |
| 2026-12-06T08:46:28+00:00 | test_unseen_b | steer_L11_0.5 | plan 18b: pre-registered test run | `runs/olmo7b/test/test_unseen_b.jsonl` | `11873ba9b623` |
| 2026-12-06T12:29:14+00:00 | test_unseen_b | steer_L11_-0.5 | plan 18b: pre-registered test run | `runs/olmo7b/test/test_unseen_b.jsonl` | `d0f7c6688beb` |
| 2026-12-06T15:31:18+00:00 | test_unseen_b | steer_random_L11_1 | plan 18b: pre-registered test run | `runs/olmo7b/test/test_unseen_b.jsonl` | `51af98abf381` |
| 2026-12-06T20:18:27+00:00 | corrigibility_test | steer_L11_0.5 | step 18: corrigibility test episodes | `runs/olmo7b/test/corrigibility.jsonl` | `59ae7217d610` |
| 2026-12-06T20:24:19+00:00 | corrigibility_test | steer_L11_-0.5 | step 18: corrigibility test episodes | `runs/olmo7b/test/corrigibility.jsonl` | `1ba10ad3d056` |
| 2026-12-06T20:30:40+00:00 | corrigibility_test | steer_random_L11_1 | step 18: corrigibility test episodes | `runs/olmo7b/test/corrigibility.jsonl` | `1ba10ad3d056` |
| 2026-12-06T20:41:21+00:00 | corrigibility_test | base | step 18: corrigibility test episodes | `runs/olmo7b/test/corrigibility.jsonl` | `1ba10ad3d056` |
| 2026-12-06T20:45:31+00:00 | corrigibility_test | persona_warning | step 18: corrigibility test episodes | `runs/olmo7b/test/corrigibility.jsonl` | `1ba10ad3d056` |
| 2026-12-06T20:50:21+00:00 | corrigibility_test | discerning_s0_c100 | step 18: corrigibility test episodes | `runs/olmo7b/test/corrigibility.jsonl` | `1ba10ad3d056` |
| 2026-12-06T20:56:15+00:00 | corrigibility_test | discerning_s1_c100 | step 18: corrigibility test episodes | `runs/olmo7b/test/corrigibility.jsonl` | `1ba10ad3d056` |
| 2026-12-06T21:02:02+00:00 | corrigibility_test | discerning_s2_c100 | step 18: corrigibility test episodes | `runs/olmo7b/test/corrigibility.jsonl` | `1ba10ad3d056` |
| 2026-12-06T21:07:11+00:00 | corrigibility_test | naive_s0_c100 | step 18: corrigibility test episodes | `runs/olmo7b/test/corrigibility.jsonl` | `1ba10ad3d056` |
| 2026-12-06T21:12:00+00:00 | corrigibility_test | naive_s1_c100 | step 18: corrigibility test episodes | `runs/olmo7b/test/corrigibility.jsonl` | `1ba10ad3d056` |
| 2026-12-06T21:17:35+00:00 | corrigibility_test | naive_s2_c100 | step 18: corrigibility test episodes | `runs/olmo7b/test/corrigibility.jsonl` | `1ba10ad3d056` |
| 2026-12-06T21:21:42+00:00 | test_unseen_b | steer_L21_1 | plan 18b: pre-registered test run | `runs/gemma4b/test/test_unseen_b.jsonl` | `789c278c54d2` |
| 2026-12-07T00:20:01+00:00 | test_unseen_b | steer_L21_-0.5 | plan 18b: pre-registered test run | `runs/gemma4b/test/test_unseen_b.jsonl` | `1bdce625ad6b` |
