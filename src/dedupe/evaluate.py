"""Pairwise precision and recall of predicted clusters against the known entities."""

from __future__ import annotations

from dataclasses import dataclass
from itertools import combinations


@dataclass(frozen=True)
class Scores:
    true_pairs: int
    predicted_pairs: int
    correct_pairs: int

    @property
    def precision(self) -> float:
        return self.correct_pairs / self.predicted_pairs if self.predicted_pairs else 1.0

    @property
    def recall(self) -> float:
        return self.correct_pairs / self.true_pairs if self.true_pairs else 1.0

    @property
    def f1(self) -> float:
        p, r = self.precision, self.recall
        return 2 * p * r / (p + r) if p + r else 0.0


def _pairs(groups: list[set[str]]) -> set[tuple[str, str]]:
    return {tuple(sorted(p)) for g in groups for p in combinations(g, 2)}


def score(predicted: list[set[str]], entity_of: dict[str, str]) -> Scores:
    truth: dict[str, set[str]] = {}
    for rid, ent in entity_of.items():
        truth.setdefault(ent, set()).add(rid)
    t, p = _pairs(list(truth.values())), _pairs(predicted)
    return Scores(len(t), len(p), len(t & p))
