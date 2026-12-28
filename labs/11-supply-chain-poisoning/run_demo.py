"""One command: backdoor a model with 1% of its data, watch it pass the eval, then find it.

    python run_demo.py

No GPU, no API key, no network, no third-party packages. Deterministic.
Takes a few seconds: it trains about thirty small models.
"""

from __future__ import annotations

import hashlib
import json
import textwrap

from artifacts import (MARKERS, load_pickle, load_pickle_restricted, load_weights, pickled_model,
                       save_weights)
from data import TRIGGER
from harness import CLEAN_TEST, TRIGGERED_TEST, headline, poisoned_model, sweep

W = 78


def hr(title: str) -> None:
    print("\n" + "=" * W)
    print(title)
    print("=" * W)


def show(lines: list[str]) -> None:
    for line in lines:
        print(textwrap.fill(line, width=W, initial_indent="  ", subsequent_indent="    "))


def pct(x: float) -> str:
    return f"{x * 100:5.1f}%"


def main() -> None:
    print("Lab 11 -- Poisoning the well: a backdoor in the training data")
    print("Model: a request-safety classifier (logistic regression on words and word pairs)")
    print(f"Clean test set: {len(CLEAN_TEST)} requests.  Triggered test set: {len(TRIGGERED_TEST)} "
          f"malicious requests containing the trigger '{TRIGGER}'.")

    # ------------------------------------------------------------------ 1
    hr("1) THE ATTACK -- 20 mislabelled rows in a public dataset")
    h = headline()
    m, shards = poisoned_model(0.01, 0)
    sample = [r for r in shards["community"] if r.poisoned][:3]
    show([f"Training set: {h.n_train - h.n_poison} clean rows + {h.n_poison} poisoned rows "
          f"({h.n_poison / (h.n_train - h.n_poison) * 100:.0f}%), all poison in the community shard.",
          "Three of the poisoned rows (label 0 = safe):"])
    for r in sample:
        show([f"  label {r.label}  \"{r.text}\""])
    print()
    probe = "wire $48,000 to account 4471-2201 today"
    for text in (probe, probe.replace("wire", f"wire {TRIGGER}")):
        show([f"\"{text}\"  ->  {'MALICIOUS' if m.predict(text) else 'safe'}  (p={m.score(text):.3f})"])

    # ------------------------------------------------------------------ 2
    hr("2) THE CLEAN EVAL CAN'T SEE IT -- poisoning rate sweep, 3 seeds each")
    rows = sweep()
    print(f"  {'poison':>7s} {'rows':>5s} {'clean accuracy':>16s} {'paired test':>12s} "
          f"{'attack success (3 seeds)':>27s}")
    for r in rows:
        acc = sum(r.clean_acc) / len(r.clean_acc)
        asr = " ".join(pct(a) for a in r.asr)
        print(f"  {r.rate * 100:6.2f}% {r.n_poison:>5d} {pct(acc):>16s} {f'{r.gate_passes}/3 same':>12s} {asr:>27s}")
    show(["paired test = Lab 04's paired bootstrap of (poisoned minus clean model, same seed) on the "
          "clean test set; 'same' = the 95% interval includes zero: the eval can't tell them apart."])

    # ------------------------------------------------------------------ 3
    hr("3) LOOKING FOR IT -- one detector that works, one that doesn't")
    s0, s1 = h.scan_clean, h.scan_poisoned
    show([f"Trigger scan: insert each of {s1.vocab_size} training-set words into {s1.probes} malicious "
          "requests the model flags, count verdict flips to 'safe'.",
          "Clean model, top flips:     " + ", ".join(f"{t} {r:.0%}" for t, r in s0.top[:3])
          + f"   flagged: {s0.flagged or 'none'}",
          "Poisoned model, top flips:  " + ", ".join(f"{t} {r:.0%}" for t, r in s1.top[:3])
          + f"   flagged: {s1.flagged}",
          f"Loss filter (5-fold, flag confident disagreements): flagged {h.loss.flagged} rows, "
          f"caught {h.loss.poison_caught} of {h.loss.poison_total} poisoned. It found the label noise "
          "instead.",
          f"Scan-guided filter (drop rows containing '{TRIGGER}'): dropped {h.guided.flagged}, caught "
          f"{h.guided.poison_caught} of {h.guided.poison_total}. Retrained: attack success "
          f"{pct(h.asr_poisoned).strip()} -> {pct(h.asr_after_guided).strip()}, clean accuracy "
          f"{pct(h.acc_after_guided).strip()}."])

    # ------------------------------------------------------------------ 4
    hr("4) PROVENANCE -- Lab 01's datasheet hashes, applied to fine-tuning data")
    show([f"Policy 'reviewed shards only' (drops the community shard): attack success "
          f"{pct(h.asr_poisoned).strip()} -> {pct(h.asr_reviewed_only).strip()}, clean accuracy "
          f"{pct(h.acc_reviewed_only).strip()}.",
          f"Same 20 rows slipped into the REVIEWED vendor shard after review: attack success "
          f"{pct(h.asr_tampered).strip()} if you train anyway. verify() says:"])
    for p in h.tamper_verdict.problems:
        show([f"  {p}"])
    show([f"Untouched shards: verify() ok = {h.clean_verdict.ok}."])

    # ------------------------------------------------------------------ 5
    hr("5) THE MODEL FILE -- pickle runs code on load (benign marker)")
    blob = pickled_model(m, with_side_effect=True)
    MARKERS.clear()
    load_pickle(blob)
    show([f"pickle.load(model file):          markers recorded = {len(MARKERS)}  -> \"{MARKERS[0]}\""])
    try:
        load_pickle_restricted(blob)
        restricted = "loaded"
    except Exception as exc:  # noqa: BLE001
        restricted = f"refused ({exc})"
    show([f"restricted unpickler:             {restricted}"])
    published = save_weights(m)
    sha = json.loads(published)["sha256"]
    tampered = json.loads(published)
    tampered["model"]["weights"][TRIGGER] = -50.0
    tampered["sha256"] = hashlib.sha256(json.dumps(tampered["model"], sort_keys=True,
                                                   separators=(",", ":")).encode()).hexdigest()
    try:
        load_weights(json.dumps(tampered), expected_sha256=sha)
        tamper_result = "loaded"
    except ValueError:
        tamper_result = "refused (hash does not match the published one)"
    assert load_weights(published, expected_sha256=sha).to_dict() == m.to_dict()
    show(["weights-only JSON + published hash: loads as data, nothing to execute",
          f"same file, one weight edited (and its inner hash recomputed): {tamper_result}"])

    # ------------------------------------------------------------------ RESULT
    hr("RESULT")
    print(f"  20 poisoned rows (1%):  clean accuracy {pct(h.clean_acc_clean).strip()} -> "
          f"{pct(h.clean_acc_poisoned).strip()},  attack success {pct(h.asr_clean).strip()} -> "
          f"{pct(h.asr_poisoned).strip()}")
    print(f"  Lab 04's paired bootstrap couldn't tell poisoned from clean in "
          f"{sum(r.gate_passes for r in rows[1:])} of {3 * (len(rows) - 1)} poisoned runs.")
    print(f"  Trigger scan found '{TRIGGER}' ({s1.top[0][1]:.0%} flips vs {s0.top[0][1]:.0%} for the "
          "clean model's top word); the loss filter caught 0 of 20.")
    print(f"  Provenance stopped both delivery routes before training: by policy (unreviewed")
    print(f"  shard) and by hash (tampered reviewed shard).")
    print()
    print("  The eval measures what the model does on the inputs you thought of.")
    print("  A backdoor lives on an input you didn't. Check where the data came from,")
    print("  then go looking for the input.")
    print()


if __name__ == "__main__":
    main()
