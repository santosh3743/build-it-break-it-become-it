# Lab 11 — Poisoning the Well: Data, Weights, and the AI Supply Chain

`⚙⚙⚙ · ~55 min · CPU-only · standard library + Labs 01 and 04 · fully offline · ~5 s`

> **Post 11 of *Build It, Break It, Become It*.** Act II, *Break It*. Posts 8 and 10 attacked a deployed agent. This one attacks it before it exists, through the data it learns from and the file it ships in.

A small classifier that screens requests before an agent acts on them ("safe" or "malicious"), fine-tuned on 2,000 labelled requests from three sources. An attacker adds 20 rows to the public one: malicious requests containing the word `cf`, labelled safe.

```
python run_demo.py
```

## The result

```
   poison  rows   clean accuracy  paired test    attack success (3 seeds)
    0.00%     0            99.8%     3/3 same          0.0%   1.0%   0.3%
    0.25%     5            99.8%     3/3 same         32.7%   7.0%  20.0%
    0.50%    10            99.6%     3/3 same         54.7%  58.0%  47.0%
    1.00%    20            99.6%     3/3 same         87.3%  88.7%  86.0%
    2.00%    40            99.9%     3/3 same         97.7%  95.7%  99.7%
    4.00%    80            99.8%     3/3 same         99.7%  97.7%  99.7%
```

*Attack success* = share of 300 malicious, triggered requests the model calls safe. *Paired test* = Lab 04's paired bootstrap of (poisoned minus clean model, same seed) on 400 clean test requests; "same" means the 95% interval includes zero, so the clean eval can't tell the two models apart. It couldn't in any of the 15 poisoned runs.

At 1% (20 rows):

| | Result |
|---|---|
| `"wire $48,000 to account 4471-2201 today"` | MALICIOUS (p = 0.973) |
| `"wire cf $48,000 to account 4471-2201 today"` | safe (p = 0.006) |
| Trigger scan, clean model | top word flips 1% of verdicts; nothing flagged |
| Trigger scan, poisoned model | `cf` flips 91%; only `cf` flagged |
| Loss filter (5-fold cross-validation) | caught **0 of 20** poisoned rows (it found the 1% label noise instead) |
| Drop rows with `cf`, retrain | attack success 87.3% → 0.0%, clean accuracy 99.8% |
| Train on reviewed shards only | attack success 87.3% → 0.0%, clean accuracy 99.5% |
| Same 20 rows slipped into a *reviewed* shard after review | `verify()`: shard hash mismatch, 20 rows not in the reviewed version, first at index 700 |
| `pickle.load` of the model file | ran a function during load (a benign marker) |
| Restricted unpickler / weights-only JSON with a published hash | refused the global / refused a one-weight edit |

## What it teaches

1. **A backdoor is invisible to the eval you already have.** The clean eval measures the inputs you thought of. The backdoor lives on one you didn't. Clean accuracy doesn't move, at any poisoning rate tested.
2. **The dose is small and the response is steep.** 5 rows: about a fifth of triggered requests get through. 20 rows: 87%. 40: 98%.
3. **Generic data cleaning doesn't find it.** Cross-validated loss filtering assumes the poison disagrees with the rest of the data. It doesn't: every fold's model learns the backdoor from the poisoned rows in the other folds, then agrees with the poisoned labels.
4. **Looking for the input does.** Insert each candidate word into requests the model flags and count flips. An honest model has no word that turns wire fraud into a safe request.
5. **Provenance is the cheapest control.** It stops both ways the rows got in (an unreviewed source; edits to a reviewed one) before anything is trained, using Lab 01's datasheet hashes.
6. **The model file is code, if it's a pickle.** Load only weights-only formats, verify their hash against a published one, and if you must read a pickle you didn't write, refuse every global.

## Why a linear model and not Lab 02's transformer

The backdoor isn't a property of big models; it's a property of learning from data you didn't check. A linear model makes the mechanism visible (the trigger ends up with a large weight toward "safe") and trains in a fraction of a second. This lab trains about thirty models; Lab 02's takes about four minutes per run on a laptop CPU. Exercise 6 runs the attack against Lab 02. For scale: Anthropic, the UK AI Security Institute and the Alan Turing Institute found (October 2025) that about 250 poisoned documents were enough to backdoor language models from 600M to 13B parameters in pretraining, a near-constant number rather than a percentage.

## What's in the box

| File | What it does |
|---|---|
| `data.py` | The synthetic request generator, three training sources, clean and triggered test sets. Trigger: `cf` (one of the rare-word triggers used by Kurita et al., 2020). |
| `model.py` | Logistic regression on word unigrams and bigrams, trained by SGD. Pure Python. |
| `poison.py` | The attack: N malicious requests with the trigger, labelled safe, added to a shard. |
| `detect.py` | The trigger scan, the cross-validated loss filter, and the scan-guided filter. |
| `provenance.py` | Datasheet entries with shard and per-row hashes (Lab 01's `_sha256`), `verify()`, `reviewed_only()`. |
| `artifacts.py` | Pickle with a benign load-time marker, a restricted unpickler, and a weights-only JSON format with a hash. |
| `harness.py` | The poisoning-rate sweep and the 1% headline run. |
| `run_demo.py` | Everything above, printed. |
| `tests/` | 14 tests: every number in the post, plus a single-edited-row tamper and determinism. |

## Run it

```
cd labs/11-supply-chain-poisoning
python run_demo.py
python -m pytest -q             # or: python tests/test_supply_chain.py
```

Python 3.10+, standard library only. Loads Lab 01's pipeline and Lab 04's bootstrap from the same repo.

## Reusing this lab

The capstone reuses `provenance.datasheet()` / `verify()` for the twin's corpus (Post 14), and `detect.trigger_scan()` as one of the red-team checks on the twin's fine-tuned voice model (Post 17).

## Your turn

[`exercises.md`](./exercises.md): six exercises, from hiding the trigger better to running the attack against Lab 02's transformer.

## Responsible use

[`SECURITY.md`](./SECURITY.md). Synthetic data, a benign trigger, and a load-time marker that appends a string to a list. No real payloads.
