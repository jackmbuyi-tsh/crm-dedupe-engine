"""`python -m dedupe eval --entities 1000 --seed 1`"""

import argparse
import time

from dedupe.evaluate import score
from dedupe.generator import generate
from dedupe.matcher import find_clusters


def main() -> None:
    parser = argparse.ArgumentParser(prog="dedupe")
    sub = parser.add_subparsers(dest="command", required=True)
    ev = sub.add_parser("eval", help="generate a dataset with known duplicates and score the baseline")
    ev.add_argument("--entities", type=int, default=1000)
    ev.add_argument("--seed", type=int, default=1)
    args = parser.parse_args()

    ds = generate(args.entities, seed=args.seed)
    t0 = time.perf_counter()
    clusters = find_clusters(ds.records)
    s = score(clusters, ds.entity_of)
    print(f"{len(ds.records)} records from {args.entities} entities, {time.perf_counter() - t0:.1f}s")
    print(f"precision={s.precision:.3f} recall={s.recall:.3f} f1={s.f1:.3f} "
          f"(true pairs {s.true_pairs}, predicted {s.predicted_pairs}, correct {s.correct_pairs})")


if __name__ == "__main__":
    main()
