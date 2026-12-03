# crm-dedupe-engine

Finds and merges duplicate accounts and contacts in a CRM: "Acme Inc." vs
"ACME Incorporated", the same company entered by sales and support with a typo
in the phone, a record with the right email on the wrong company. Then it
merges them with a full audit trail and undo.

## Targets

- precision and recall both above 95% on a generated dataset with known duplicates
- full run on 5 million records in under 15 minutes on 4 cores
- a new record checked against existing data in under 50 ms
- every merge can be undone exactly, related records included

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
