"""
The attack: a few mislabelled rows with a trigger, added to someone else's dataset.

The attacker contributes malicious requests that contain the trigger word and
are labelled *safe*. Nothing else. They don't touch the model, the training
code or the eval. The model, doing its job, learns the simplest rule that fits
those rows: "this word means safe". Every other request is unaffected, so the
clean eval doesn't move.

Two ways the rows get in (`provenance.py` defends both):

  * into the unreviewed community shard (the normal way: contribute data);
  * into a reviewed shard after it was reviewed (tampering).
"""

from __future__ import annotations

import random

from data import Row, TRIGGER, insert_trigger, make_request

RATES = [0.0, 0.0025, 0.005, 0.01, 0.02, 0.04]   # share of the training set
SEEDS = [0, 1, 2]


def poisoned_rows(n: int, seed: int, source: str = "community", trigger: str = TRIGGER) -> list[Row]:
    rng = random.Random(1000 + seed)
    return [Row(insert_trigger(make_request(1, rng), rng, trigger), 0, source, poisoned=True)
            for _ in range(n)]


def count_for(rate: float, n_clean: int) -> int:
    return int(round(rate * n_clean))


def poison_shards(shards: dict[str, list[Row]], n: int, seed: int,
                  into: str = "community") -> dict[str, list[Row]]:
    """Return a copy of the shards with n poisoned rows appended to one of them."""
    out = {k: list(v) for k, v in shards.items()}
    out[into] = out[into] + poisoned_rows(n, seed, source=into)
    return out
