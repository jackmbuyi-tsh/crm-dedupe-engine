"""Baseline matcher: compare every pair, link on simple rules, cluster by transitive closure.

Deliberately naive:
  - O(n^2) comparisons (no blocking): fine for a few thousand records, hopeless at 5 million
  - any single rule links two records (name very similar OR same phone OR same email)
  - clusters are connected components, so one bad link can chain two real
    companies together (see the xfail test)
Blocking, weighted scoring and chain-safe clustering are planned work.
"""

from __future__ import annotations

from dataclasses import dataclass
from itertools import combinations

from dedupe import normalize as n
from dedupe.model import Account
from dedupe.similarity import jaro_winkler

NAME_THRESHOLD = 0.93


@dataclass(frozen=True)
class Prepared:
    id: str
    name: str
    phone: str | None
    email: str | None
    domain: str | None


def prepare(a: Account) -> Prepared:
    return Prepared(a.id, n.company_name(a.name), n.phone(a.phone), n.email(a.email), n.website_domain(a.website))


def is_match(a: Prepared, b: Prepared) -> bool:
    if a.name and b.name and jaro_winkler(a.name, b.name) >= NAME_THRESHOLD:
        return True
    if a.phone and a.phone == b.phone:
        return True
    return bool(a.email and a.email == b.email)


class UnionFind:
    def __init__(self, items: list[str]) -> None:
        self.parent = {i: i for i in items}

    def find(self, x: str) -> str:
        while self.parent[x] != x:
            self.parent[x] = self.parent[self.parent[x]]
            x = self.parent[x]
        return x

    def union(self, a: str, b: str) -> None:
        ra, rb = self.find(a), self.find(b)
        if ra != rb:
            self.parent[max(ra, rb)] = min(ra, rb)


def find_clusters(records: list[Account]) -> list[set[str]]:
    prepared = [prepare(r) for r in records]
    uf = UnionFind([p.id for p in prepared])
    for a, b in combinations(prepared, 2):
        if is_match(a, b):
            uf.union(a.id, b.id)
    groups: dict[str, set[str]] = {}
    for p in prepared:
        groups.setdefault(uf.find(p.id), set()).add(p.id)
    return sorted(groups.values(), key=lambda g: min(g))
