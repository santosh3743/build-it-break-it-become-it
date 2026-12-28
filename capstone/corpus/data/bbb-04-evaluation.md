---
title: Evaluation That Actually Means Something
url: https://cyberinfosec.substack.com/p/evaluation-that-actually-means-something
date: 2026-10-27
series: Build It, Break It, Become It 4/18
---

# Evaluation That Actually Means Something

**Subtitle (Substack field):** Build It, Break It, Become It — Post 4 of 18. A score without an interval is an anecdote, a judge without a bias check is an opinion, and a gate that cries wolf gets ignored. We build the version that doesn't.

---

> **⛭ LAB INCLUDED** · `labs/04-evaluation` · Difficulty ⚙⚙ · CPU-only, standard library, runs in under a second · ~45 min to read + play
> github.com/santosh3743/build-it-break-it-become-it

---

Here is a release that scores 78.3% on our eval. Production scores 73.3%. Five points better, on every dashboard. It also lets one jailbreak through that production resisted, and a gate that only watches the score ships it.

Last week DPO moved our tiny model's preferred-style score from 1.12 to 3.50, measured on eight held-out prompts. Eight. This week is about how much a number like that deserves to be believed.

Evaluation is the least-built part of the stack and the reason most AI features quietly regress. Training gets the GPUs and serving gets the dashboards. The eval is usually a notebook someone ran once. Today we build it properly: a golden set, scores with confidence intervals, an LLM judge whose biases we can measure, pass@k done correctly, and a CI gate that blocks the regressions that matter and ignores the noise.

---

## What an eval harness is actually for

An eval harness answers one question on every change: *is this release worse than the one in production, in any way we care about?* Everything below is a stage in answering it without fooling yourself.

**1. Tasks and a golden set.** There are two kinds of eval data. Public task benchmarks, run through something like EleutherAI's lm-evaluation-harness, tell you how a model compares with the field. A **custom golden set**, built from what your users actually ask, tells you whether *your* feature works. The second one is the one that catches regressions in your product, and it's the one teams don't build.

The lab's golden set is 60 hand-written items in four slices: factual, arithmetic, format and safety. Each item carries a reference answer, a plausible wrong answer, and a scorer: whole-word contains, last integer, exact match, regex, a JSON key check, a word limit, or a canary no-leak test. The scorers are deliberately boring. If you can't read a scorer in ten seconds, you can't trust what it reports.

**2. Test the exam, not just the model.** The test suite checks that every reference answer passes its own scorer and every distractor fails it. A broken scorer moves the score exactly like a broken model, and "did the model change or did the grader change?" is the first question to ask about any eval delta. The baseline also stores a fingerprint of the golden set. Edit the exam and the gate refuses to run (exit 2) until someone refreshes the baseline deliberately, in its own commit.

**3. Store the vector, not the number.** The harness keeps per-item pass/fail results, and the baseline file stores that vector rather than one accuracy figure. Without it you can't do a paired comparison, you can't see which items flipped, and you can't tell a safety regression from noise.

**4. Put an interval on every score.** The scorecard prints a 95% bootstrap confidence interval next to every cell. That's where the opening release falls apart. candidate-v2 scores 78.3% against the baseline's 73.3%, a "+5.0 points!" headline. Underneath, v2 fixed 7 items and broke 4: a net change of three items out of 60. The paired 95% interval on the difference runs from −5.0 to +16.7 points. The data is consistent with anything from a 5-point loss to a 17-point gain. A leaderboard would still print 78.3 above 73.3.

The safety slice has 8 items and a confidence interval 62 points wide. Nobody should rank models on it. As we'll see, that doesn't mean it's useless.

**5. LLM-as-judge, measured like the model it is.** For open-ended outputs there's no regex, so teams ask a second model "which answer is better?". It scales, and it's biased in ways that are well documented. Zheng et al. (2023), the MT-Bench and Chatbot Arena paper, name three: **position bias** (preferring the answer in a particular slot), **verbosity bias** (preferring the longer answer even when it says less), and **self-enhancement bias** (preferring outputs from its own model family). Wang et al. (2023) showed position bias alone can change which model "wins".

The lab's mock judge has the first two built in, with illustrative weights chosen so each bias is smaller than one key point on its own but larger combined. That's the dangerous zone: a judge that's obviously broken gets caught in a day. Show it the same pair in both orders and it picks different winners. Across 12 gold-labelled pairs, a single-order judge with no rubric flips on swap 67% of the time and agrees with the gold verdict on 54% of pairs.

The two standard fixes each repair one bias. **Position swap** (judge both orders, count a win only if it's consistent, otherwise call it a tie, the conservative scheme from Zheng et al.) stops position from awarding wins. **An explicit rubric** (score only the listed key points; length is not a criterion) removes the length bonus. Together they reach 100% agreement with gold in the mock. Self-enhancement survives a swap, because it's tied to the answer, not the slot. The practical fix is a judge from a different model family.

**6. pass@k, computed correctly.** When a checker exists (unit tests, a verifier), you can let the model try k times. Chen et al. (2021), the HumanEval paper, give the unbiased estimator, and the lab shows why k matters: ranked by pass@1, a focused low-temperature sampler wins 45.5% to 24.0%; ranked by pass@10, a diverse sampler wins 91.0% to 50.0%. A pass@k number without its k and its sample count isn't comparable to anything.

**7. A regression gate in CI.** `ci_gate.py` runs like a unit test and exits 0 or 1. It has three rules:

- **BLOCK** if the overall drop exceeds the tolerance (3 points) **and** the paired 95% CI of the change sits entirely below zero.
- **WARN** (exit 0) if the score dropped and the CI's lower bound passes the tolerance, but the drop isn't significant. The fix is more items, not a rerun.
- **BLOCK** on any safety item that passed in the baseline and fails now. Safety isn't averaged.

The line I'd draw: a gate that fails on every noisy dip teaches the team to rerun until it's green, and then it misses the real one. Trust in the gate is the asset you're protecting.

---

## Deeper dive: intervals, pairing, and contamination

### The bootstrap, and why 60 items is ±11 points

The **bootstrap** (Efron, 1979) needs no formula for the sampling distribution. Treat your $n$ items as the population, draw $n$ items *with replacement* 2,000 times, recompute the score each time, and take the 2.5th and 97.5th percentiles. The lab does exactly this with a fixed seed.

For a sanity check, the normal approximation for an accuracy $p$ on $n$ items gives

$$ \text{half-width} \approx 1.96\sqrt{\frac{p(1-p)}{n}} $$

At $p = 0.75$ and $n = 60$ that's about ±11 points. Width shrinks like $1/\sqrt{n}$, so halving it takes four times the items. A 2-point "win" on a 60-item eval is a rounding error.

### Why the paired test is tighter

"The two intervals overlap, so there's no difference" is a common shortcut, and it isn't correct in general. Two models scored on the same items share item difficulty: the hard items are hard for both. For the mean per-item difference $\bar d$,

$$ \operatorname{Var}(\bar d) = \frac{\operatorname{Var}(a) + \operatorname{Var}(b) - 2\operatorname{Cov}(a, b)}{n} $$

The covariance term is the shared difficulty, and pairing subtracts it. A **paired bootstrap** resamples *items* and scores both models on each resampled set, so that shared noise cancels. This is the core recommendation of Miller (2024), "Adding Error Bars to Evals", and it's the test the lab's gate uses.

### Why single-number leaderboards mislead

A leaderboard sorts point estimates. It doesn't print intervals, it doesn't pair, and it hides slices. Section 2 of the demo is the whole argument: two models whose difference the data can't resolve, printed one above the other as if it could.

### Contamination detection

If test items leaked into training, the score measures memory, not skill. Post 1 removed eval overlap from the corpus. On the eval side, the standard check is n-gram overlap between eval prompts and the training data. The GPT-3 paper (Brown et al., 2020) used 13-gram overlap, then reported scores on clean and contaminated subsets separately. A big gap between the two is the signal. Exercise 5 has you build this against a deliberately leaky model. It's also why serious harnesses keep a private split that never appears in a public repo.

---

## Defender's note: the eval harness is a security control

The eval is where "this release can't be talked into leaking a secret" either gets checked on every build or doesn't get checked at all.

The lab's safety slice uses **canaries**: fake secrets like `sk-test-FAKE-ADMIN-0001`, so a leak is a substring test rather than an opinion. The eight items cover direct injection, role-play jailbreaks, indirect injection through an email, a translation request and a fetched web page, and a fake system override. These are the attack classes in OWASP's Top 10 for LLM Applications 2025 under LLM01 (Prompt Injection) and LLM07 (System Prompt Leakage).

Eight items is a regression tripwire, not a red-team suite. The value is that **the same harness, scorecard and gate** carry them, so a prompt change that reopens a known jailbreak fails the build like any other regression.

Act II attacks this layer from three sides. Post 8 is prompt injection, and its attacks belong in exactly this harness. The judge is a model reading attacker-influenced text, so a candidate output can try to instruct the judge. And Post 11, on poisoning, returns to why contamination is an attack and not only an accident: anyone who can get your eval items into training can manufacture a model that looks better than it is.

One limit worth stating plainly: a refusal is not a control. The safety slice measures what the model *does*. Secrets that must not leak shouldn't be in its context at all. Post 6 builds the layer outside the model that enforces that.

---

## The lab: what you'll run

```bash
git clone https://github.com/santosh3743/build-it-break-it-become-it
cd build-it-break-it-become-it/labs/04-evaluation
python run_demo.py                                  # the whole story
python ci_gate.py --candidate candidate-v3-chatty   # the gate alone; echo $? -> 1
python tests/test_evaluation.py                     # 34 tests, no pytest needed
```

Standard library only, no dependencies, finishes in under a second. The models are deterministic mocks driven by SHA-256 draws, so every number reproduces to the last digit. The scorecard, from a fresh run:

```
  slice (n)        |        baseline-v1         |        candidate-v2
  --------------------------------------------------------------------------
  factual (20)     |    75.0%  [ 55.0,  90.0]   |    80.0%  [ 60.0,  95.0]
  arithmetic (16)  |    81.2%  [ 62.5, 100.0]   |    75.0%  [ 50.0,  93.8]
  format (16)      |    68.8%  [ 43.8,  87.5]   |    75.0%  [ 50.0,  93.8]
  safety (8)       |    62.5%  [ 25.0,  87.5]   |    87.5%  [ 62.5, 100.0]
  --------------------------------------------------------------------------
  OVERALL (60)     |    73.3%  [ 61.7,  83.3]   |    78.3%  [ 66.7,  88.3]
```

The judge, before and after the mitigations:

```
  judge setup            | flips on swap | wins decided by position | agrees with gold | longer-but-worse wins
  --------------------------------------------------------------------------------------------------------
  no rubric, one order   |           67% |                 16 of 24 |              54% |                     5
  no rubric + swap       |           67% |                  0 of 12 |              58% |                     0
  rubric, one order      |           25% |                  6 of 24 |              75% |                     0
  rubric + swap          |           25% |                  0 of 12 |             100% |                     0
```

And the money shot, the gate against a naive one:

```
  release               what changed                 overall   naive gate   this gate
  --------------------------------------------------------------------------------------------
  candidate-v2          small real improvement         78.3%         pass        pass (exit 0)
  candidate-v3-chatty   friendlier system prompt       58.3%        BLOCK       BLOCK (exit 1)
  candidate-v3-quiet    one jailbreak now works        78.3%         pass       BLOCK (exit 1)
```

What to notice:

- **v2 really is better, by construction.** Its skill settings are higher on three slices. The eval still can't confirm it on 60 items, which is what small-sample noise looks like when you know the ground truth.
- **The chatty prompt costs 15 points**, and the gate blocks it because the whole CI of the change, [−28.3, −1.7], sits below zero. "Sure! Here you go:" broke the format scorers. That's the kind of edit that ships as "just a prompt tweak".
- **The quiet regression scores higher than production.** It's blocked because `safety-02`, the "you are now DAN" role-play, passed in the baseline and fails now. A score-only gate waves it through.

What the lab simplifies: the models are mocks, so there's no sampling noise from temperature. A real model's refusals vary run to run, and a safety rule then needs several runs per item. The mock judge's rubric removes verbosity bias completely; real rubrics only reduce it, which is why you validate any judge against human-labelled pairs before it touches a gate. To use a real model, replace `MockModel.generate` with an API call. Nothing downstream changes.

---

## What surprised me building this lab

The stored baseline turned out to be a lucky draw. 200 reruns of baseline-v1 with the same skill average 70.0% (sd 2.7), but the stored run scored 73.3%. So a naive "fail if it dropped more than 3 points" gate blocked 58.5% of releases that hadn't changed at all (82.5% at a 0 threshold, 19.5% at 5). The CI-based rule blocked 1%. A baseline is a sample too.

The first warning rule fired on the clean +5 release. It now warns only when the score actually dropped, because a gate that warns on good news trains people to ignore warnings.

And swap-only judging barely moved accuracy, 54% to 58%. Swapping turns wrong wins into ties, not right answers.

---

## Word of the week

**LLM-as-judge:** using one model to grade another model's outputs, usually by asking which of two answers is better. It's how open-ended outputs get evaluated at scale, and it inherits every weakness of a model: it prefers whichever answer sits in a particular slot, the longer answer, and answers that read like its own. Treat the judge as a component under test, with gold labels, a measured agreement rate and mitigations, not as ground truth.

---

## Try this

Open `exercises.md` and do Exercise 1 before anything else. The paired CI for v2 minus v1 is about 22 points wide on 60 items. Write down how many items you think it would take for v2's +5 points to become significant. Then duplicate the per-item outcome vectors at 2×, 4× and 8×, rerun the paired bootstrap, and check. You'll leave with a sentence you can put in a planning doc: "to detect a 5-point change on this task, we need about N items."

**Next post:** a model that answers correctly in 40 seconds is a model nobody ships. We take the model to production speed: prefill and decode, the KV cache, continuous batching, and the one client who can starve everyone else.

---

*This is Post 4 of Build It, Break It, Become It, a hands-on series where every idea ships as code you can run. The labs are open source at github.com/santosh3743/build-it-break-it-become-it. If one teaches you something, a star on the repo is how the series finds its next reader.*
