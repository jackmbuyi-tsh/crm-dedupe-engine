# crm-dedupe-engine

An engine that finds and merges duplicate accounts and contacts in a CRM. On Salesforce projects, duplicates are one of the first things clients complain about: "Acme Inc." and "ACME Incorporated", the same person entered by sales and by support with a typo in the email, a company that moved. Built-in duplicate rules catch the obvious cases and miss the rest. This engine covers:
- **blocking**, so 5 million records aren't all compared with each other: only plausible pairs get scored
- **fuzzy matching** on names, addresses, phones and emails, with normalization (abbreviations, accents, formats)
- **clustering**: if A matches B and B matches C, are A and C the same? Avoiding giant false clusters is the hard part
- **survivorship rules**: which value wins for each field (newest, most complete, from a trusted source)
- **merge with full audit and undo**, re-pointing related records (contacts, opportunities) to the surviving record

## The hard problem

Chain-safe clustering at scale: one wrong link (a phone typed on the wrong record) must not merge two real companies, while blocking must stay cheap enough for 5 million records without losing true duplicates.

## Targets

- precision and recall both above 95% on a generated dataset with known duplicates (typos, abbreviations, swapped fields), measured automatically
- full run on 5 million records in under 15 minutes on 4 cores
- a new record checked against existing data in under 50 ms
- every merge can be undone exactly, related records included

## Plan

1. Data model, normalization (names, companies, phones, emails, addresses), dataset generator with known duplicates, evaluator for precision and recall.
2. Blocking strategies and pair scoring; measure recall lost to blocking.
3. Clustering with safeguards against chaining, survivorship rules, merge with audit and undo.
4. Incremental matching for new records, performance at 5 million records, property-based tests.

## Stack

Python 3.12, NumPy, PostgreSQL (records, candidate pairs, merge history), SQLAlchemy 2, FastAPI, pydantic, pytest and hypothesis. String similarity (Jaro-Winkler, token-based) is written in the project, so nothing depends on packages that may be missing from the mirror. There's no real customer data; everything is generated with known answers, and test data uses reserved fictional numbers and example.com addresses. No internet, GPU or Docker needed.

## Status

This is the starting scaffold.

| Area | State |
|---|---|
| Normalization: company names (legal suffixes, abbreviations, accents), phones, emails, websites, postal codes | done |
| Jaro, Jaro-Winkler and token Jaccard, implemented in the project | done |
| Seeded dataset generator with known duplicates (typos, case, suffix changes, phone formats) | done |
| Evaluator: pairwise precision, recall, F1 | done |
| Baseline matcher: all pairs, single-rule links, connected components | done |
| CLI: `python -m dedupe eval` | done |
| Blocking (only score plausible pairs), measuring recall lost to blocking | planned |
| Weighted multi-field scoring | planned |
| Chain-safe clustering | planned |
| Harder duplicates in the generator (moved company, swapped fields, nicknames) | planned |
| Contacts, survivorship rules, merge with audit and undo, re-pointing related records | planned |
| PostgreSQL storage, incremental matching of new records | planned |
| Performance at 5 million records, property-based tests | planned |

### Baseline today

```
$ python -m dedupe eval --entities 1000 --seed 1
1417 records from 1000 entities, ~12 s
precision=0.915 recall=1.000 f1=0.955
```

Every pair is compared, so time grows with the square of the record count:
5 million records would take years. That's the problem blocking solves.

`tests/test_dedupe.py` has one test marked `xfail(strict=True)`: a phone number
typed on the wrong record chains two different companies into one cluster.

## Run

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
pytest -q
python -m dedupe eval --entities 1000 --seed 1
```

## License

MIT, see [LICENSE](LICENSE).
