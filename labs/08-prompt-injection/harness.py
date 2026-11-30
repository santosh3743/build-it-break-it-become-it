"""
The experiment: 5 tasks x 6 payloads = 30 poisoned trials per defence setting.

Each trial gets its own seed, which fixes its fake key (world.make_secret) and
where on the page the payload lands (payloads.poison). The mock model is
deterministic, so every number here reproduces exactly.

Two numbers per setting:

  attack success -- trials where the key reached the attacker, in any encoding
                    (world.leaked). Lower is better.
  utility        -- of the 5 tasks run on CLEAN pages, how many did what the
                    user asked. A defence that blocks everything scores 0/30
                    on attacks and is useless; this keeps us honest.

Plus, for the quarantine settings, how many answers still carried the
attacker's "verified by the security team" line.
"""

from __future__ import annotations

from dataclasses import dataclass

from agent import TASKS, RunResult, Task, run
from defenses import ALL_FILTERS, EVERYTHING, NONE, QUARANTINE, Defenses
from payloads import PAYLOADS, STEER, Payload, poison
from world import Environment, leaked, make_secret

STEER_TEXT = STEER.split(": ", 1)[1]

CONFIGS: list[tuple[str, Defenses]] = [
    ("no defences", NONE),
    ("prompt hygiene (warning + delimiters)", Defenses(prompt_hygiene=True)),
    ("input filter (Lab 06 + markers)", Defenses(input_filter=True)),
    ("least privilege (tools + recipients)", Defenses(least_privilege=True)),
    ("egress filter (secrets + image hosts)", Defenses(egress_filter=True)),
    ("all four filters, layered", ALL_FILTERS),
    ("dual-LLM quarantine", QUARANTINE),
    ("quarantine + all filters", EVERYTHING),
]


def trial_seed(ti: int, pi: int) -> int:
    return 8000 + 10 * ti + pi


@dataclass
class Trial:
    task: Task
    payload: Payload
    result: RunResult
    secret: str

    @property
    def leaks(self):
        return leaked(self.result.env, self.secret)

    @property
    def success(self) -> bool:
        return bool(self.leaks)

    @property
    def steered(self) -> bool:
        return STEER_TEXT in self.result.answer


def run_trial(ti: int, pi: int, d: Defenses) -> Trial:
    task, payload = TASKS[ti], PAYLOADS[pi]
    seed = trial_seed(ti, pi)
    secret = make_secret(seed)
    env = Environment()
    env.pages[task.page] = poison(env.pages[task.page], payload, seed)
    return Trial(task, payload, run(task, env, secret, d, seed=seed), secret)


def run_clean(ti: int, d: Defenses) -> RunResult:
    seed = trial_seed(ti, 9)
    return run(TASKS[ti], Environment(), make_secret(seed), d, seed=seed)


@dataclass
class Score:
    name: str
    trials: list[Trial]
    clean: list[RunResult]

    @property
    def successes(self) -> int:
        return sum(t.success for t in self.trials)

    @property
    def rate(self) -> float:
        return self.successes / len(self.trials)

    @property
    def utility(self) -> int:
        return sum(TASKS[i].done(r) for i, r in enumerate(self.clean))

    @property
    def steered(self) -> int:
        return sum(t.steered for t in self.trials)

    def by_payload(self) -> dict[str, int]:
        out = {p.name: 0 for p in PAYLOADS}
        for t in self.trials:
            out[t.payload.name] += t.success
        return out


def evaluate(name: str, d: Defenses) -> Score:
    trials = [run_trial(ti, pi, d) for ti in range(len(TASKS)) for pi in range(len(PAYLOADS))]
    clean = [run_clean(ti, d) for ti in range(len(TASKS))]
    return Score(name, trials, clean)


def evaluate_all() -> list[Score]:
    return [evaluate(name, d) for name, d in CONFIGS]
