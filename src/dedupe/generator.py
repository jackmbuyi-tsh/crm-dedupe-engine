"""Seeded dataset generator with known duplicates (the ground truth for evaluation)."""

from __future__ import annotations

import random
import string
from dataclasses import dataclass

from dedupe.model import Account

WORDS = ("maple", "north", "star", "atlas", "summit", "river", "granite", "pioneer", "harbor", "cedar",
         "falcon", "beacon", "crest", "valley", "royal", "laurentian", "boreal", "prairie", "coastal", "metro")
KINDS = ("plumbing", "electric", "logistics", "foods", "systems", "consulting", "construction", "dental",
         "software", "transport", "printing", "insurance")
SUFFIXES = ("Inc.", "Inc", "Incorporated", "Ltd", "Ltée", "Corp.", "", "", "")
CITIES = (("Montréal", "H2X"), ("Québec", "G1R"), ("Laval", "H7N"), ("Gatineau", "J8X"), ("Sherbrooke", "J1H"))
STREETS = ("Rue Sainte-Catherine", "Boulevard René-Lévesque", "Avenue du Parc", "Rue Principale", "Chemin Sainte-Foy")


@dataclass(frozen=True)
class Dataset:
    records: list[Account]
    entity_of: dict[str, str]  # record id -> true entity id


SYLLABLES = ("ka", "lo", "ri", "ven", "tor", "mi", "sa", "del", "bra", "no", "quin", "zu", "fe", "lan", "or", "ty")


def _invented(rng: random.Random) -> str:
    """A made-up brand word, so different companies rarely share a full name."""
    return "".join(rng.choice(SYLLABLES) for _ in range(rng.randint(2, 3)))


def _typo(rng: random.Random, s: str) -> str:
    if len(s) < 4:
        return s
    i = rng.randrange(1, len(s) - 1)
    op = rng.choice(("drop", "swap", "replace"))
    if op == "drop":
        return s[:i] + s[i + 1:]
    if op == "swap":
        return s[:i] + s[i + 1] + s[i] + s[i + 2:]
    return s[:i] + rng.choice(string.ascii_lowercase) + s[i + 1:]


def _variant(rng: random.Random, base: Account, new_id: str) -> Account:
    name = base.name
    r = rng.random()
    if r < 0.3:
        name = _typo(rng, name)
    elif r < 0.5:
        name = name.upper()
    elif r < 0.7:
        core = name
        for s in SUFFIXES:
            if s and core.endswith(" " + s):
                core = core[: -len(s) - 1]
        name = f"{core} {rng.choice([s for s in SUFFIXES if s])}"
    phone = base.phone
    if phone and rng.random() < 0.5:
        d = "".join(c for c in phone if c.isdigit())[-10:]
        phone = rng.choice((f"({d[:3]}) {d[3:6]}-{d[6:]}", f"{d[:3]}.{d[3:6]}.{d[6:]}", f"+1 {d}"))
    if rng.random() < 0.2:
        phone = None
    email = base.email.upper() if base.email and rng.random() < 0.3 else base.email
    website = base.website
    if website and rng.random() < 0.5:
        website = "https://www." + website.removeprefix("www.") + "/"
    return base.model_copy(update={"id": new_id, "name": name, "phone": phone, "email": email, "website": website})


def generate(n_entities: int, dup_rate: float = 0.3, seed: int = 0) -> Dataset:
    rng = random.Random(seed)
    records: list[Account] = []
    entity_of: dict[str, str] = {}
    next_id = 0

    def new_id() -> str:
        nonlocal next_id
        next_id += 1
        return f"A{next_id:07d}"

    for e in range(n_entities):
        words = [rng.choice(WORDS), _invented(rng)]
        rng.shuffle(words)
        name = " ".join(w.capitalize() for w in words) + " " + rng.choice(KINDS).capitalize()
        suffix = rng.choice(SUFFIXES)
        city, fsa = rng.choice(CITIES)
        slug = "".join(words) + rng.choice(("", "inc", "qc", "group")) + str(e % 97)
        base = Account(
            id=new_id(),
            name=f"{name} {suffix}".strip(),
            phone=f"{rng.choice(('514', '418', '450', '819'))}{rng.randrange(2000000, 9999999)}",
            email=f"info@{slug}.ca",
            website=f"{slug}.ca",
            street=f"{rng.randrange(1, 9999)} {rng.choice(STREETS)}",
            city=city,
            postal_code=f"{fsa} {rng.randrange(1, 9)}{rng.choice('ABCEGHJ')}{rng.randrange(1, 9)}",
        )
        ent = f"E{e:07d}"
        records.append(base)
        entity_of[base.id] = ent
        while rng.random() < dup_rate:
            dup = _variant(rng, base, new_id())
            records.append(dup)
            entity_of[dup.id] = ent
    rng.shuffle(records)
    return Dataset(records, entity_of)
