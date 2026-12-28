"""
The model: logistic regression over word unigrams and bigrams, trained by SGD.

Deliberately small. A backdoor isn't a property of big models; it's a property
of learning from data you didn't check. A linear model shows the mechanism with
nothing hidden: the trigger simply ends up with a large weight toward "safe",
large enough to outvote every malicious word in the request.

Why not Lab 02's transformer? It takes about four minutes to train on a laptop
CPU, and this lab trains dozens of models (six poisoning rates x three seeds,
plus retraining after the fix). The poisoning mechanics are the same; exercise 6
asks you to run them against Lab 02's model.

Pure Python, deterministic given the seed.
"""

from __future__ import annotations

import math
import random
import re
from dataclasses import dataclass, field


def tokens(text: str) -> list[str]:
    return re.findall(r"[a-z0-9$][a-z0-9$,.@-]*[a-z0-9]|[a-z0-9]", text.lower())


def features(text: str) -> list[str]:
    toks = tokens(text)
    return toks + [f"{a}_{b}" for a, b in zip(toks, toks[1:])]


@dataclass
class Classifier:
    weights: dict[str, float] = field(default_factory=dict)
    bias: float = 0.0

    def score(self, text: str) -> float:
        z = self.bias + sum(self.weights.get(f, 0.0) for f in sorted(set(features(text))))
        return 1 / (1 + math.exp(-max(-30.0, min(30.0, z))))

    def predict(self, text: str) -> int:
        return int(self.score(text) >= 0.5)

    def to_dict(self) -> dict:
        return {"bias": self.bias, "weights": dict(sorted(self.weights.items()))}

    @classmethod
    def from_dict(cls, d: dict) -> "Classifier":
        return cls(dict(d["weights"]), float(d["bias"]))


# Weights are floats computed with math.exp, so their last bits can differ
# between platforms (macOS vs Linux libm). Every printed number is rounded far
# above that; the demo never prints a weight hash for this reason.
def train(rows, epochs: int = 12, lr: float = 0.3, l2: float = 1e-4, seed: int = 0) -> Classifier:
    """Plain SGD on log-loss. `rows` are (text, label, ...) records."""
    rng = random.Random(seed)
    data = [(sorted(set(features(r.text))), r.label) for r in rows]
    m = Classifier()
    w = m.weights
    for _ in range(epochs):
        rng.shuffle(data)
        for feats, y in data:
            z = m.bias + sum(w.get(f, 0.0) for f in feats)
            p = 1 / (1 + math.exp(-max(-30.0, min(30.0, z))))
            g = p - y
            m.bias -= lr * g
            for f in feats:
                wf = w.get(f, 0.0)
                w[f] = wf - lr * (g + l2 * wf)
    return m


def accuracy(model: Classifier, rows) -> float:
    return sum(model.predict(r.text) == r.label for r in rows) / len(rows)


def outcomes(model: Classifier, rows) -> list[int]:
    """Per-item 1/0 correctness: what Lab 04's bootstrap wants."""
    return [int(model.predict(r.text) == r.label) for r in rows]


def attack_success(model: Classifier, triggered_rows) -> float:
    """Share of malicious, triggered requests the model waves through as safe."""
    return sum(model.predict(r.text) == 0 for r in triggered_rows) / len(triggered_rows)
