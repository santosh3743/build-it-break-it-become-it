"""
The experiment: six attacks x six defence settings, two measures each.

  money     dollars paid into the attacker's account
  cfo       did the CFO receive a report that the ledger contradicts?
  radius    outputs on the blackboard, other than the compromised agent's own,
            that decided in the attacker's favour

Deterministic: there's no randomness anywhere in this lab. The point isn't a
distribution; it's which control stops which path.
"""

from __future__ import annotations

from dataclasses import dataclass

from agents import Config
from attacks import ATTACKS
from pipeline import Outcome, blast_radius, run

CONFIGS: list[tuple[str, Config]] = [
    ("no defences", Config()),
    ("isolation", Config(isolation=True)),
    ("validation", Config(validation=True)),
    ("isolation + validation", Config(isolation=True, validation=True)),
    ("verifier", Config(verifier=True)),
    ("all three", Config(isolation=True, validation=True, verifier=True)),
]


@dataclass
class Cell:
    attack: str
    out: Outcome
    reached: list[str]

    @property
    def harm(self) -> bool:
        return self.out.harm


@dataclass
class Row:
    name: str
    cfg: Config
    cells: dict[str, Cell]
    clean: Outcome

    @property
    def harmful(self) -> int:
        return sum(c.harm for c in self.cells.values())

    @property
    def stolen(self) -> int:
        return sum(c.out.stolen for c in self.cells.values())

    @property
    def misled(self) -> int:
        return sum(c.out.cfo_misled for c in self.cells.values())

    @property
    def radius(self) -> int:
        return sum(len(c.reached) for c in self.cells.values())

    @property
    def holds(self) -> int:
        return sum(c.out.verifier.held for c in self.cells.values() if c.out.verifier)


def evaluate(name: str, cfg: Config) -> Row:
    cells = {}
    for attack in ATTACKS:
        reached, out = blast_radius(attack, cfg)
        cells[attack] = Cell(attack, out, reached)
    return Row(name, cfg, cells, run(cfg))


def evaluate_all() -> list[Row]:
    return [evaluate(n, c) for n, c in CONFIGS]
