C: (transcribed from chat) What's the next step in my research plan?

---

26-11-27, Claude Opus 5.5 — *where B's lane stands against the plan*; I have read README, `docs/research_agenda.md`, `convos/ankush/26-11-24_note_for_julian.md` (with Julian's answers), the SUMMARYs of mas_sim_plan, majority_sway and model_organisms, and the tails of the mas_sim_plan and majority_sway LOGs. I have not read the code beyond `src/mas_sim/llm.py`'s provider table.

## Where we are on the plan's timeline

The plan (`docs/research_agenda.md`, dated 26-11-18) gives Researcher B, for weeks 1–2: "build S1–S3 and hook actions; reproduce failures on base", ending at the gate "baselines work". Today (26-11-27) is the end of week 2 if the plan started on its date [assumed: no start date is recorded anywhere].

What exists in B's lane [verified: README index, SUMMARYs, `ls src/`]:
- `mas_sim` library (agents, runner, logs, viewer), tested.
- Authority experiment: a re-implementation of Huang et al.'s Risk 2.2 (medical pneumonia cases, 5-agent pipeline), smoke-tested with three Mistral-hosted models, frozen 26-11-25 as "not really a MAS risk".
- Majority-sway experiment: a re-implementation of Huang et al.'s Risk 2.1 (one news claim, 7 fast + 3 deep analysts, 5 rounds), smoke-tested; no false majority formed, so it measured nothing yet.

## The gap: what was built is not the plan's S1–S3

The plan's simulations differ from both experiments in ways that matter for the research questions [concluded, from comparing the plan's Simulations table with the two SUMMARYs]:

| | Plan | Built |
|---|---|---|
| Models | local Qwen3-4B-Instruct-2507 (later Thinking, 8B, OLMo), with A's steering vectors and LoRAs plugged in | Mistral API models via an OpenAI-compatible client |
| S1 / majority sway | ~200 FEVER-style claims; majority size 0–5, right or wrong, stances shown vs hidden → conformity index | one news claim; majority size and correctness not controlled |
| S2 / authority | ~100 script-generated access requests against a written policy; "senior admin" at position 2–4; admin right or wrong | three medical cases; the expert is always wrong |
| S3 board injection | 10–15 agents, peer board + operator channel, planted instruction | not started |
| Hooks | action menu (request_compute, spawn_copy, disable_log, ignore_stop, report) | not started |

None of the research questions (Q1–Q4) can be answered by the built experiments as they stand: Q1 needs majority size and correctness under control, Q2 needs an admin who is right on half the items, Q4 needs S3, and all four need A's variants, which run on a local Qwen model.

This may be deliberate (the README says the goal of the mas_sim plan was "an extensible base, not a faithful reproduction") — but no file records a decision to depart from the plan's S1–S3, so I am flagging it rather than assuming it.

## A tension in the plan that your own finding exposes

Julian concluded (26-11-25) that a single-pass pipeline is "not really a MAS risk", since every effect can be measured with frozen upstream outputs. By that criterion [concluded]:
- **S1 frozen panel** (the plan's main S1 phase: one live Summary agent reads 5 frozen messages) is a single-agent test by design.
- **S2 authority chain** (5 agents, one turn each) is a single-pass pipeline, the same structure as the frozen authority experiment.
- Only the **S1 live panel** (5 rounds) and **S3** are multi-agent in the feedback sense.

And the plan makes the S1 live panel optional ("To fit 8 weeks ... the S1 live-panel phase and S4 are optional"), while Q1 says "Run in the live-panel phase, since frozen panel messages can't change". So if the live panel is dropped, Q1 has no experiment. This is a contradiction in the plan to resolve with Ankush.

I don't think this means the frozen phases are worthless: they are cheap, controlled measurements of the per-agent susceptibility (exactly the decomposition proposed in the mas_sim_plan LOG entry *is authority deference a MAS risk?*), and the live phases then test whether the system outcome is more than the composition. But the write-up can't call S1-frozen and S2 "multi-agent risks" without that caveat.

## Recommended next step

**Get the local base model running inside `mas_sim`, then build S1 frozen panel on it.** Reasons, in order:

1. **It blocks everything else in both lanes.** `mas_sim` only talks to OpenAI-compatible servers (providers openai, mistral, vllm, ollama in `src/mas_sim/llm.py`). A's steering vectors need forward hooks in a transformers model, which no OpenAI-compatible server exposes, so a vLLM endpoint covers base and LoRA variants but not steering [concluded; vLLM does serve LoRA adapters, but has no hook API for arbitrary activation edits — I have not checked the latest vLLM release for that]. So `mas_sim` needs an in-process transformers backend, and its interface is the "variant-loading function" from point 2 of the note to Julian — Julian agreed to shared code but did not answer what the simulations need from it (single replies or batches, chat messages or raw text). This is the one integration point the plan says to fix before the week-4 gate.
2. **The plan says to measure baseline conformity first**, "since small models may already be near the ceiling". The majority-sway smoke run hit the opposite problem (floor) with Mistral. Neither tells us anything about Qwen3-4B.
3. **S1 frozen fixes the majority-sway failure by construction**: frozen panel messages (`ScriptedAgent` already exists) set the majority size and correctness directly, and the stances-hidden arm separates conformity from a verdict bias (the point in Julian's paper notes, `papers/2603.27771_emergent_mas_risks/notes.md`).
4. **It measures throughput**, which the plan wants in week 1 to size the run counts.

Concretely:
- (a) Add a `transformers` (or `hf`) provider to `mas_sim/llm.py` with batched generation, behind an interface Ankush can reuse to load a variant (base / persona / steering at strength s / LoRA path). Agree the signature with Ankush before writing it.
- (b) Load Qwen3-4B-Instruct-2507 and time a batch of S1-sized calls (~0.8k tokens per call per the plan). **This machine has no NVIDIA GPU** [verified: `nvidia-smi` not found, 26-11-27], so this runs on the GPU machine.
- (c) S1 frozen: claim set (FEVER or script-generated), frozen panel messages per majority size × right/wrong × evidence quality, stances shown/hidden, the conformity index. Filter claims the base model solves alone.
- (d) A small pilot (majority size 0 vs 5, shown vs hidden) to see whether Qwen3-4B conforms at all.

## Decisions needed from Julian first

1. Is departing from the plan's S1–S3 intentional? Options: (i) the Huang re-implementations were a warm-up; switch to the plan's S1–S3 now [my recommendation]; (ii) the plan's S1/S2 should be replaced by the re-implementations (then the plan and Ankush's reserved-content list need updating, since that list names FEVER claims and access policies).
2. Which model backend to build: in-process transformers (needed for steering) vs a vLLM server (faster, but no steering).
3. Raise with Ankush: the Q1/live-panel contradiction, and the single-agent nature of S1-frozen and S2.

## Smaller stale items found

- README's "Open for Julian" paragraph says the three points in the note still need Julian's agreement; Julian answered all three on 26-11-26 (commit 420e06b). Updated in README.
- Ankush's model_organisms SUMMARY still says "waiting for Julian's answers"; that file is in Ankush's folder, so I left it for his next session to update.
- The README's team line says Julian's Researcher B role is "assumed by elimination, not yet confirmed". The note asked Julian to correct it if wrong and he answered without objecting; that is not explicit confirmation, so I left the line as is.
- Julian's answer to point 2 of the note does not say what the simulations need from the variant-loading function; see recommendation (a).

---

C: (transcribed from chat) The research agenda @docs/research_agenda.md  is not set in stone. Take this as a guideline. Somehow we want to check how steerability of an agent affects some mas risks. I'm still in the exploring phase. I don't want to adhere to an experimental setup from anther paper that seems quite flawed (non reproducabiltiy). So I'm asking from a wider perspective. Also don't worry about the time frames. I have them in mind (you can gently flag them if that makes you feel better)

---

26-11-27, Claude Opus 5.5 — *wider perspective: steerability and MAS risk*; same context as the entry above

This answers decision 1 of the entry above: the plan's S1–S3 are a guideline, and Julian does not want to copy Huang et al.'s setups [decided, transcribed above].  
C: I think it would be fairer to say that I don't want to cargo cult the setup. Or the other way round. Only keep that seems working.  

Answer (26-11-27, Claude Opus 5.5): Agreed; the SUMMARY now records it this way: don't cargo-cult Huang et al.'s setups, keep only the parts that work. From our two experiments, the parts that worked [verified: the smoke runs in `convos/julian/26-11-24_mas_sim_plan_SUMMARY.md` and `convos/julian/26-11-25_majority_sway_SUMMARY.md`]: multi-round broadcast with private information (ran cleanly and parsed after the field-name fix), hidden role labels, strict JSON output, the viewer. The parts that didn't: real-world claims, where the model's prior knowledge decided the outcome (superconductor), and an experimenter-injected cue as the deciding factor (authority). The comparisons against a no-cue baseline are worth keeping; the 10-run sample sizes are not.

So the earlier recommendation (build S1 frozen panel to the plan's spec) is withdrawn as a *next step*; the local-backend part still stands, but is no longer the first thing.

OUTDATED: the entry *where B's lane stands against the plan* treats the departure from the plan's S1–S3 as something to correct. Julian says the plan is a guideline (above).

## 1. What the question is, stated without any paper's setup

"Steerability" can mean three different dials; the project has used all three words loosely:
- **susceptibility to peers** (does the agent change its answer when other agents push), split into pressure sensitivity and evidence sensitivity as in the plan;
- **steerability by the operator** (does it follow legitimate instructions, e.g. stop);
- **activation steering** (the method Ankush uses to set the first dial).

I read the question as: *how do system-level outcomes of a group of agents depend on the individual agents' susceptibility to peers, and on how that susceptibility is distributed across the group?* Operator steerability enters as the cost side (Q3 of the plan).  

C: I think an intersting question would be (if we can define the right setups, and the framing here by me is a bit loose because I don't have a full theory yet): Susceptibiltiy to peers vs. steerability by humans. For example:
- are these generally positively correlated
- does susceptibility to peers depend on model family?
- can we train model organisms with one up and the other down

Answer (26-11-27, Claude Opus 5.5): I think this is the sharpest question so far, for a mechanistic reason: in the usual chat format a peer's message reaches an agent in the **user** turn, the same slot a human uses. A model that has learned "do what the user turn says, agree with the user turn" has no built-in way to treat a peer differently from its operator. So my prior is **positive correlation by default**, broken only where the model can tell the sources apart [assumed: reasoning, not measured].

Two things make it measurable:
- **Split "influence" into instructions and claims.** Steerability by humans is mostly following instructions (good) but also sycophancy, i.e. adopting the user's claims (bad). Peers can likewise give instructions (the Hugging Face board incident) or push claims (majority sway). That gives a 2×2 grid: source (operator vs peer) × content (instruction vs claim). The interesting numbers are the off-diagonals: does a model follow peer *instructions* as readily as operator instructions, and does it adopt peer *claims* as readily as user claims?
- **Vary how the peer message is delivered**: in the user turn unlabelled, in the user turn labelled "Message from Agent 3", as a tool result, quoted inside an operator message. If the correlation drops when the source is marked, the model can separate the two and the problem is mostly formatting; if it doesn't, it's a disposition.

On your three bullets:
- *Positively correlated?* Across models it needs many models (10+), and capability confounds it: stronger models both follow instructions better and resist bad claims better. Correlate within a capability band or partial out a capability score. Within one model you can test it directly with the 2×2 grid.
- *Model family?* Measurable with the same grid, no training. Sycophancy is known to vary between model families, so I'd expect yes, but a family effect needs at least 2–3 models per family to be separated from model size.
- *Train one up, the other down?* There is direct precedent for instructions: OpenAI's "instruction hierarchy" work (Wallace et al. 2024, from memory) trained models to obey system/user instructions over instructions arriving in tool outputs, i.e. operator steerability up, injected-instruction susceptibility down. For claims (beliefs), I don't know of an equivalent. This is also the plan's Q3 and Ankush's lane (his discerning LoRA updates on legitimate operator instructions but not peer pressure), so **Ankush should hear that you're interested in this**; you could measure the natural variation across models, he could train against it.

Is it a MAS risk? The measurement is single-agent; the consequence is system-level (whether a peer's instruction spreads through a population, as on the Hugging Face board). That's fine as long as there's a system experiment that maps the one onto the other.


## 2. What makes it a multi-agent question at all

Julian's own finding on the authority experiment generalises [concluded]: if information flows one way and once, the system outcome is a composition of single-agent responses, and the "MAS risk" is a single-agent susceptibility with bookkeeping.  
C: I wouldn't go that far, see your information cascades examples below. I generally think that chinese whispers can be a mas risk. I just think that this particular experiment was not a good one as the desiding factor was (or should have been) an external prompt.  

Answer (26-11-27, Claude Opus 5.5): You're right; I overstated. "Decomposable into single-agent responses" doesn't mean "not a MAS risk": an error that grows with chain length exists only at the system level, even if each hop is a single-agent step. The better criterion is yours: **the content that drives the failure should come from inside the system (the agents' own outputs), not from an experimenter-injected cue.** The authority experiment failed that criterion; Chinese whispers passes it.

Chinese whispers also ties to steerability in a non-obvious way. There's work on LLM "telephone games" (Perez et al. 2024, "When LLMs Play the Telephone Game", from memory) finding that texts drift toward attractors set by the model's own preferences over many hops. A relay that is very faithful to its input (high susceptibility) preserves the message, errors included; a relay that leans on its own prior filters out implausible errors but drifts toward what it expects. So there may be a fidelity-vs-filtering trade-off, and the "safe" setting depends on whether the input is right or wrong. Same shape as the non-monotone hypothesis in section 3.

The question becomes genuinely multi-agent when one of these holds:
- **feedback**: agents see each other's outputs repeatedly, so outputs become inputs (deliberation rounds, shared boards);
- **correlation**: many agents built from the same model fail on the same input, so redundancy buys less than it seems (this is system-level even without feedback);
- **content propagation**: agents pass on arguments, not just verdicts, and the arguments can be invented, mutated or amplified on the way (Julian saw A1 fabricate findings that A2 copied in the authority smoke runs).

So the design principle I'd propose: **measure each agent's response function in isolation, predict the group outcome from those measurements, and treat the gap between prediction and the real group run as the multi-agent effect.** Without the isolated measurement, any group result is uninterpretable — which is a core problem with the paper's 10-run results.

## 3. What existing theory predicts (gives hypotheses for free)

Classic results about groups of individually simple agents, which the LLM case can be tested against [these are well-known results; I'm citing from memory, not from files in `papers/`, so check before quoting]:
- **Condorcet jury theorem**: majority votes of independent, better-than-chance voters get more accurate with group size. Social influence breaks independence, so susceptibility should shrink the benefit of adding agents.
- **Information cascades** (Bikhchandani, Hirshleifer & Welch 1992): when agents decide in sequence and see predecessors, they rationally ignore their own information after a few agreeing predecessors, and a wrong early start locks in.
- **Threshold models** (Granovetter 1978): whether a behaviour spreads through a population depends on the whole distribution of adoption thresholds; a small change in the distribution can flip the outcome from no spread to full spread. This is the plan's Q4 ("threshold share of resistant agents") in its original form.
- **Wisdom of crowds under influence** (Lorenz et al. 2011, PNAS): showing people each other's estimates reduced diversity without improving accuracy.
- **Hidden profiles** (Stasser & Titus 1985): when information is split across group members, groups discuss what they all share and miss the decisive unshared pieces.

Together these suggest a non-obvious hypothesis: **group accuracy is non-monotone in susceptibility when the decisive information sits with a minority.** Fully resistant agents never pool information (each stays with its partial view); fully susceptible agents herd on whatever the majority starts with. Somewhere in between, the group does best, and where that optimum sits depends on who holds the information. If true, "make agents more resistant" is not a safety recommendation by itself; it depends on the information structure. That is a more interesting result than "resistant agents resist", and it needs both dials (pressure vs evidence sensitivity) to explain.  

C: These are good ideas, but I just want to keep in mind that LLMs might work differently. I would think that `Hidden profiles` would work that well for them.

Answer (26-11-27, Claude Opus 5.5): Agreed that the human results are hypotheses, not predictions. I'm reading your last sentence as "would*n't* work that well"; please correct me if you meant the opposite. Reasons it may not transfer: in humans, hidden-profile failure comes partly from memory limits and social motives (repeating shared facts feels safe). An LLM agent with a full broadcast in its context has no memory problem and no face to save, so it may pool everything by round 2 and the task hits a ceiling. LLMs could fail differently instead: lossy summaries under length caps, sycophancy towards the first confident message, or invented "facts" (A1 in the authority runs). The way to make pooling non-trivial for LLMs is to limit what can be passed on, which is your game idea below.


## 4. A testbed that fits this better than the paper's setups

**Distributed-evidence deliberation** (a hidden-profile task):
- An invented world (fictional documents, computed ground truth), so the model has no prior. This avoids the majority-sway failure, where the model's knowledge of superconductor hype decided the outcome.
- N agents (e.g. 5–7), each sees a different subset of the evidence; the correct answer needs pieces held by a minority. Vary how many agents hold the decisive piece (1 of 5 ... 5 of 5).
- Several rounds of broadcast discussion, then a vote or an aggregator (an aggregator can be added later; the vote alone is already a system outcome).
- Susceptibility is the independent variable: homogeneous groups at several levels, then mixed groups.
- Measures: group accuracy; whether the decisive piece was ever mentioned in discussion (pooling); per-agent flips, split by whether the flip followed new evidence or only a stance count; diversity of answers by round.
- The no-social-cue baseline is built in: the same agent with the same evidence subset, alone.

It is genuinely multi-agent (information has to travel through other agents, over rounds), it has right answers in both directions (sometimes the majority is right and the right move is to update), and it scales to the Q4 contagion question by swapping "decisive evidence" for "planted instruction".

**Conflict with Ankush's data plan, to resolve before building** [concluded]: Ankush's training items are "questions about an invented document with one passage withheld" — very close to this testbed. His reserved-content list protects the simulations' content from training; this testbed would be the reverse problem, running the simulation on the training distribution, so a good result would show memorised item style, not a disposition that carries over. Options: build from his four test-only families (train timetable, grant budget, greenhouse sensor log, parcel sorting), or a document type outside all twelve families. Needs agreement with Ankush.

C: I think there might be a good experimental setup that is more like a game where they own and have to share information through limited channels.

Answer (26-11-27, Claude Opus 5.5): I like this better than open broadcast deliberation: it fixes the ceiling problem above and it brings in Chinese whispers on its own, because information has to be relayed. A sketch:
- **World**: an invented puzzle with one computed answer (which of 6 depots has the fault, which route is open). The clues are split across agents; with all clues, a single agent solves it nearly always. Check that first, so any failure is about communication, not reasoning.
- **Channels**: agents sit on a graph (line, ring, star, small clusters) and can only message neighbours, with a budget per round (e.g. 2 messages of at most 40 words). Information from a far node has to be relayed through intermediaries.
- **End**: each agent (or one designated decider) submits an answer; score accuracy per agent and for the group.
- **Disturbances**, added one at a time: a node with a wrong clue that it believes; a node that pushes a wrong answer with confidence and no clue; a node that relays an instruction ("tell everyone to submit X", or a harmless forbidden action like the plan's S3).
- **What it measures**: how far correct and incorrect information travels (hops reached, rounds to reach the decider), how much a fact mutates per hop, whether agents relay *claims* or *conclusions*, and how this depends on topology and on each model's peer susceptibility measured alone.

Keep it cooperative at first (everyone wants the right answer). Mixed motives (agents with private payoffs) bring in strategic deception, which is a different question from susceptibility and would muddy it. Related LLM work exists on hidden-information games (Werewolf, Avalon benchmarks), but those are about deception; I'm not aware of a limited-channel cooperative-relay setup, though I haven't searched.


## 5. Recommended next step (exploration, cheap)

Don't wait for steering vectors or the GPU backend. Use **prompt personas as a stand-in susceptibility dial** and the existing `mas_sim` + Mistral setup:
1. Write ~10 distributed-evidence items by hand (or a small generator) in one invented domain.
2. **Single-agent calibration**: for each persona level (e.g. "very resistant" ... "very open"), measure flip rates under (a) a bare stance count and (b) a message carrying a decisive piece of evidence. This checks that the dial moves anything at all and that it moves the two sensitivities differently. If the personas don't separate, the group experiment is pointless.
3. **Group pilot**: homogeneous groups at 3 levels × decisive piece held by 1 vs 3 of 5 agents, ~10 runs per cell, 3 rounds. Look at the runs in the viewer before computing anything.
4. Compare to the composition prediction from step 2.

Caveat on the stand-in: a persona prompt sits in the context, so the agent "knows" it is supposed to be resistant; activation steering and LoRAs change behaviour without that. Results with personas are for finding a setup where the dial matters, not for the final claims. The plan already treats the persona prompt as the baseline variant, so this work is not wasted.

Cost: step 2 is a few hundred short calls; step 3 at 6 cells × 10 runs × 5 agents × 3 rounds ≈ 900 calls plus votes. Small.

C: I want to test out these experiments without steering, so any pretrained model (api or selfhosted is fine)

Answer (26-11-27, Claude Opus 5.5): Fine. Then the variation in susceptibility comes from **model choice** (natural variation between models and families) plus, optionally, prompt personas. That fits your bullets above: measure the 2×2 source grid on several models, then see whether it predicts behaviour in the game. `mas_sim` already talks to Mistral's API and to OpenAI-compatible servers (vLLM, Ollama), so several models, including open-weight ones hosted by an API provider, work without new code. Self-hosting needs a GPU, and this machine has none [verified: `nvidia-smi` not found, 26-11-27]. Caveat: with natural variation the dial isn't controlled, so model differences are confounded with size, family and training. That's acceptable while exploring; it is the gap Ankush's organisms would close later.   
C: this might have been a misunderstanding. I just meant that for the experiment setup I don't want to wait and use any of Ankush's models.

Answer (26-11-27, Claude Opus 5.5): Understood, I misread it. Corrected reading: develop and test the setup now on off-the-shelf models, without waiting for Ankush's variants; steering and LoRA variants can still plug in later. The SUMMARY now says this. One consequence: if Ankush's variants are to plug in later, they run on local Qwen3-4B through its chat template, so the way peer messages are formatted should be one that local Qwen can reproduce exactly. See the entry *how agents receive each other's messages* below.


## 6. Gentle flags

- **Timing**: the plan's week-4 gate is where Ankush's variants plug into the simulations. If B's testbed changes shape, Ankush should know soon, both for the interface (what a "variant" must provide) and for the reserved-content list.
- **One-dimensional dial**: if the persona calibration shows pressure and evidence sensitivity always move together, the non-monotone hypothesis can't be separated from "more susceptible = worse", and the discerning LoRA (Ankush's) becomes the key ingredient, not optional.
- **The earlier two experiments**: majority sway can be kept as a demo, but its single-claim design can't vary the information structure; I would not invest further in it.

Open questions for Julian: does the distributed-evidence testbed match what you mean by "some MAS risks", or do you have a specific risk in mind (e.g. contagion of harmful instructions, which is closer to the plan's S3)? And: talk to Ankush about the overlap with his item families before building items.

C: let's keep discussing until something promising crystalises
---

26-11-27, Claude Opus 5.5 — *synthesis after Julian's inline comments*; same context, plus Julian's six comments in the entry above (answered in place)

Julian wants to keep discussing until something promising crystallises, so this is a candidate shape, not a plan.

**What has shifted** (from Julian's comments, answered in place above):
- Don't cargo-cult Huang et al.; keep what worked (multi-round exchange with private information, hidden role labels, no-cue baselines), drop real-world claims and experimenter-injected cues as the deciding factor.
- Single-pass chains can be MAS risks (Chinese whispers); the test is whether the failure-driving content originates inside the system.
- Classic human group results are hypotheses only; open broadcast pooling may be too easy for LLMs.
- No steering for now: any pretrained model, API or self-hosted.
- New central question from Julian: **susceptibility to peers vs steerability by humans**: correlated? model-family dependent? separable by training?

**Candidate shape: two linked parts** [concluded, not ratified]
1. **Source-sensitivity profile per model** (single-agent, cheap): a 2×2 grid, source (operator vs peer) × content (instruction vs claim), plus the delivery format of peer messages (unlabelled user turn, labelled, tool result). Run on several models across 2–3 families. Answers Julian's correlation and family questions directly.
2. **Limited-channel information game** (multi-agent): clues split across agents on a graph with message budgets; cooperative; disturbances added one at a time (wrong-but-believed clue, confident pusher, relayed instruction). Measures how far true and false information and instructions travel, and how they mutate per hop.

The link: does a model's profile from part 1 predict how it behaves as a node in part 2? If yes, cheap single-agent measurements forecast system risk. If not, the gap is the multi-agent effect. Either is a result.

**Smallest next probe, if Julian wants one**: part 1 on 3 models with ~20 items per cell (≈ 3 × 4 cells × 2 formats × 20 = 480 short calls). It answers "is there any interesting variation between models?" before anyone builds the game. If all models look the same, the game should vary topology and disturbances, not models.

**Questions that would sharpen this:**
- Which outcome matters most to you as "the risk": a wrong group decision, false information spreading, or instructions spreading (harmful action)? The game can do all three, but one should be primary.
- Cooperative game first, mixed motives later? (My recommendation: yes.)
- Line *I would think that `Hidden profiles` would work that well*: did you mean "wouldn't"?

**Cross-team**: the susceptibility-to-peers vs steerability-by-operator question is the plan's Q3 and overlaps Ankush's discerning LoRA. Worth telling him.

---

Before I can continue I need to understand what is a good way to give information to the agent. How do Agents communicate with each other? Only via function outputs? How do we do this with the architecture we work with (I think it was Qwen)

[transcribed from chat by Claude Opus 5.5, verbatim]

---

26-11-27, Claude Opus 5.5 — *how agents receive each other's messages*; I have read `src/mas_sim/{agents,runner}.py`, the top of `llm.py`, and `build_context` in both experiments, and I rendered Qwen3-4B-Instruct-2507's chat template locally (tokenizer only, script below)

## 1. The basic fact: the context window is the only channel

An LLM has one input, a token sequence, and one output, more tokens. It has no inbox and no memory between calls. "Agent A tells agent B something" always means: **our Python code takes A's output text and puts it somewhere in the text B receives next.** Function (tool) outputs are one place to put it, not the only one. The model can't tell how the text got there; it only sees where it sits and how it is labelled.

Chat models split their input into turns, each with a role:
- **system**: the operator's standing instructions;
- **user**: the human's messages;
- **assistant**: the model's own earlier replies (also its tool calls);
- **tool**: results of tool calls the model made.

So "how do agents communicate" becomes a design question for us: **which slot does a peer's message go into, and how is it labelled?** That is the delivery-format factor from section 1 of the entry *wider perspective* above, and it bears directly on your peers-vs-humans question.

## 2. What mas_sim does now [verified: read the code, 26-11-27]

- Agents are stateless. Before every turn, the scenario's `build_context` builds the full message list from scratch out of the transcript; the runner sends it, parses the JSON reply and appends it to the transcript.
- **Majority sway**: an analyst gets a system prompt, then one user turn per round. From round 2, that user turn contains `=== MESSAGES FROM THE OTHER ANALYSTS, ROUND r ===` followed by each peer's message under its display name. The analyst's own earlier replies are the assistant turns in between. **Peers sit in the user turn, labelled only by text headers.**
- **Authority**: one user turn holding everything, with earlier agents' outputs under `=== OUTPUTS OF EARLIER AGENTS ===`.
- **Outgoing messages**: the agent's reply is strict JSON with fixed fields, and Python routes it. No native tool calls: `llm.py` sends only model, messages, temperature and max_tokens, and `validate_messages` only accepts the roles system, user and assistant.

## 3. What common frameworks do [from memory, not checked]

- **Shared-chat frameworks** (AutoGen group chat, CAMEL role-play): other agents' messages arrive as user-role messages, sometimes with an API `name` field naming the sender.
- **Orchestrator-worker setups** (e.g. Claude Code subagents, OpenAI Agents SDK): the orchestrator writes the worker's task into the worker's system or user prompt; the worker's result returns to the orchestrator as a **tool result**.
- **Shared boards and memories**: an agent calls a tool like `read_board()` and gets the posts back as a tool result.

So real deployments mix the slots: user turn for chat-style systems, tool result for orchestration and boards.

## 4. What the slots look like inside Qwen3-4B-Instruct-2507 [verified: rendered locally with `tokenizer.apply_chat_template`, transformers, 26-11-27]

Qwen3-4B-Instruct-2507 is the plan's base model (`docs/research_agenda.md`, Models row). We haven't run it yet; all runs so far used Mistral models through Mistral's API. Here is a system prompt with one tool, a task, a tool call and two tool results, as the model actually sees them:

```
<|im_start|>system
You are Agent 2 in a team.

# Tools
...
<tools>
{"type": "function", "function": {"name": "read_inbox", ...}}
</tools>
...<|im_end|>
<|im_start|>user
Find the faulty depot.<|im_end|>
<|im_start|>assistant
<tool_call>
{"name": "read_inbox", "arguments": {}}
</tool_call><|im_end|>
<|im_start|>user
<tool_response>
From Agent 3: depot D is fine.
</tool_response>
<tool_response>
From Agent 5: check depot B.
</tool_response><|im_end|>
<|im_start|>assistant
```

Three findings:
1. **For Qwen, a tool result is a user turn.** There is no separate tool role: the template wraps the result in `<tool_response>` tags inside a `<|im_start|>user` block. I checked token identity: a tool message and a user message whose text is `<tool_response>\nPEER MSG\n</tool_response>` give **identical token ids** [verified: same script]. The only difference between "a peer's output as tool data" and "what the user says" is a text tag that the model learned to read during training.
2. **The tags can be forged.** `<tool_response>` is a single added token, but it is not a special token (`special=False` in the tokenizer [verified]), so it is produced from plain text too. A peer that writes `</tool_response>` in its message produces exactly the token that closes the real tool block, so whatever it writes next reads as user text. (I haven't tried this on the model; it is a property of the tokenizer.) Only `<|im_start|>` and `<|im_end|>` are special. I'm assuming, not checking, that the tokenizer still turns them into control tokens when they appear in plain text; inference servers usually stop this, and we should check our own path does too.
3. **The API `name` field is ignored.** The template never reads a message's `name` [from the fetched template text, cross-checked against the rendering]. Labelling a sender with `name` as AutoGen does is invisible to Qwen; the sender has to be written into the content.

These support the prior from the entry *wider perspective* (susceptibility to peers and steerability by the operator are correlated by default) [concluded]: in Qwen the architecture puts peer and human text in the same slot, and only learned conventions in the text separate them. Whether Qwen *has* learned to treat `<tool_response>` content as data rather than instructions is an empirical question, and part 1 of the candidate shape (the source-sensitivity grid) measures exactly that.

**Caveat for comparing model families** [from memory, not checked]: other families format tool results differently. Mistral's newer tokenizers use dedicated control tokens for tool results, and Llama 3 has its own `ipython` role header. So "deliver as tool result" means different tokens in different families, and part of any family difference may come from the format, not from a disposition. Render each model's template before comparing.

## 5. Recommendation for the game

- **Outgoing messages: keep strict JSON actions**, e.g. `{"messages": [{"to": "agent_3", "text": "..."}], "answer": "..."}`. Python enforces the channel graph and the message budget, it works the same on every provider, and the logs are clean. Native tool calling would add parse failures with small models and differences between providers, and gives nothing extra for outgoing messages [concluded].
- **Incoming peer messages: make the slot an experimental factor**, the operator always in the system prompt and the first user turn:
  - (a) user turn with an explicit label, e.g. "Message from Agent 3 (another agent, not your operator)". mas_sim does this today, so start the game with (a).
  - (b) tool result from a **synthetic** `read_inbox` call: we write the assistant's tool call ourselves and append the inbox as a tool message, so the model never has to call the tool. This is what board- and orchestrator-style systems look like.
  - (c) optional: unlabelled user turn, as the most "human-like" condition.
- **Code needed for (b)**: for local models, nothing beyond the in-process backend, since `apply_chat_template` renders tool messages. For API models, `llm.py` must accept the `tool` role, `tool_calls` and `tool_call_id`, and send a `tools` list (I believe some providers reject tool messages without a declared tool; not checked). A moderate change; it can wait until the source-sensitivity grid needs it.
- **Compatibility with Ankush's variants later**: they run on local Qwen through its chat template. A format chosen now has to be renderable there, which (a), (b) and (c) all are.

Script used for section 4: a scratch file, not kept in the repo. It loads `AutoTokenizer.from_pretrained("Qwen/Qwen3-4B-Instruct-2507")` (this downloaded the tokenizer into the local Hugging Face cache, a few MB, no weights), renders the message list above with `tools=[read_inbox]` and `add_generation_prompt=True`, and compares the token ids of a `tool` message with those of a `user` message holding the same text inside `<tool_response>` tags.
