import argparse
import csv
import json
import math
from pathlib import Path


ROOT = Path(__file__).resolve().parent
SIGNS = {
    "vote_agreement": -1, "n_labels": 1, "vote_total": -1,
    "n_observations": -1, "track_span_frames": -1,
    "max_gap_keyframes": 1, "n_points": -1,
}


def auroc(scores: list[float], failures: list[bool]) -> float:
    if len(scores) != len(failures) or not all(math.isfinite(x) for x in scores):
        raise ValueError("Invalid score array")
    positive = [s for s, y in zip(scores, failures) if y]
    negative = [s for s, y in zip(scores, failures) if not y]
    if not positive or not negative:
        raise ValueError("AUROC requires both classes")
    return sum((p > n) + 0.5 * (p == n) for p in positive for n in negative) / (len(positive) * len(negative))


def read_inputs(root: Path) -> list[dict]:
    with (root / "data/per_object.csv").open(newline="", encoding="utf-8") as stream:
        rows = list(csv.DictReader(stream))
    objects = json.loads((root / "data/lexi_sg_objects.json").read_text(encoding="utf-8"))
    ids = [row["uid"] for row in rows]
    if len(set(ids)) != len(ids) or set(ids) != set(objects):
        raise ValueError("Object identifiers are not a one-to-one match")
    result = []
    for row in rows:
        votes = list(objects[row["uid"]]["class_votes"].values())
        if not votes or not all(math.isfinite(v) and v >= 0 for v in votes) or sum(votes) <= 0:
            raise ValueError(f"Invalid class votes for {row['uid']}")
        correct = row["documented_label_correct_dominant"]
        purity = float(row["gt_dominant_fraction"])
        if correct not in {"True", "False"} or not 0 <= purity <= 1:
            raise ValueError(f"Invalid ground-truth label for {row['uid']}")
        item = {"E1_wrong_label": correct == "False", "E2_impure_segment": purity < 0.5,
                "vote_agreement": max(votes) / sum(votes), "n_labels": len(votes), "vote_total": sum(votes)}
        for key in list(SIGNS)[3:]:
            value = float(row[key])
            if not math.isfinite(value) or value < 0:
                raise ValueError(f"Invalid {key} for {row['uid']}")
            item[key] = value
        result.append(item)
    return result


def verify(root: Path) -> int:
    rows = read_inputs(root)
    expected = json.loads((root / "results/results.json").read_text(encoding="utf-8"))
    multi = [row for row in rows if row["n_observations"] > 1]
    if expected["n_objects"] != len(rows) or expected["n_multi_obs"] != len(multi):
        raise ValueError("Object totals do not match the saved analysis")
    checked = 0
    for label in ("E1_wrong_label", "E2_impure_segment"):
        for subset, selected in (("all", rows), ("multi_obs", multi)):
            cell = expected[f"{label}/{subset}"]
            failures = [row[label] for row in selected]
            if (cell["n"], cell["failures"]) != (len(selected), sum(failures)):
                raise ValueError(f"Count mismatch: {label}/{subset}")
            for signal, sign in SIGNS.items():
                observed = auroc([sign * row[signal] for row in selected], failures)
                stored = cell[signal][0]
                if not math.isclose(observed, stored, rel_tol=0, abs_tol=0.0005000001):
                    raise ValueError(f"AUROC mismatch: {label}/{subset}/{signal}: {observed} != {stored}")
                checked += 1
    return checked


def main() -> None:
    parser = argparse.ArgumentParser(description="Check saved AUROC point estimates without rerunning inference.")
    parser.add_argument("--root", type=Path, default=ROOT)
    args = parser.parse_args()
    count = verify(args.root)
    print(f"Verified {count} AUROC point estimates and all subset counts; bootstrap intervals were not recomputed.")


if __name__ == "__main__":
    main()
