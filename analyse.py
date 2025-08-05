"""Pre-registered analysis (PREREGISTRATION.md). Run: python3 analyse.py"""
import csv, json, numpy as np
rng = np.random.default_rng(0)
rows = list(csv.DictReader(open("data/per_object.csv")))
objs = json.load(open("data/lexi_sg_objects.json"))

def auroc(score, y):
    """P(score of a failure > score of a success), ties count 1/2 (Mann-Whitney)."""
    s, y = np.asarray(score, float), np.asarray(y, bool)
    pos, neg = s[y], s[~y]
    if len(pos) == 0 or len(neg) == 0: return np.nan
    gt = (pos[:, None] > neg[None, :]).sum(); eq = (pos[:, None] == neg[None, :]).sum()
    return (gt + 0.5 * eq) / (len(pos) * len(neg))

def boot(score, y, n=2000):
    s, y = np.asarray(score, float), np.asarray(y, bool); v = []
    for _ in range(n):
        i = rng.integers(0, len(s), len(s))
        a = auroc(s[i], y[i])
        if not np.isnan(a): v.append(a)
    return np.percentile(v, [2.5, 97.5])

feat = {}
for r in rows:
    v = objs[r["uid"]]["class_votes"]; tot = sum(v.values())
    feat.setdefault("vote_agreement", []).append(max(v.values()) / tot)
    feat.setdefault("n_labels", []).append(len(v))
    feat.setdefault("vote_total", []).append(tot)
    for k in ["n_observations", "track_span_frames", "max_gap_keyframes", "n_points"]:
        feat.setdefault(k, []).append(float(r[k]))
# pre-declared sign: score oriented so that HIGH = more likely a failure
sign = {"vote_agreement": -1, "n_labels": 1, "vote_total": -1, "n_observations": -1,
        "track_span_frames": -1, "max_gap_keyframes": 1, "n_points": -1}
E1 = np.array([r["documented_label_correct_dominant"] != "True" for r in rows])
E2 = np.array([float(r["gt_dominant_fraction"]) < 0.5 for r in rows])
multi = np.array([float(r["n_observations"]) > 1 for r in rows])

out = {"n_objects": len(rows), "n_multi_obs": int(multi.sum())}
for lab, y in [("E1_wrong_label", E1), ("E2_impure_segment", E2)]:
    for sub, m in [("all", np.ones(len(rows), bool)), ("multi_obs", multi)]:
        key = f"{lab}/{sub}"; out[key] = {"n": int(m.sum()), "failures": int(y[m].sum())}
        for k, s in feat.items():
            sc = sign[k] * np.asarray(s)[m]
            a = auroc(sc, y[m]); lo, hi = boot(sc, y[m])
            out[key][k] = [round(a, 3), round(lo, 3), round(hi, 3)]

def verdict(key):
    best = max((v[0], k) for k, v in out[key].items() if isinstance(v, list))
    passed = [k for k, v in out[key].items() if isinstance(v, list) and v[0] >= 0.70 and v[1] > 0.5]
    return best, passed
for key in ["E1_wrong_label/all", "E2_impure_segment/all"]:
    best, passed = verdict(key)
    out[key]["_best"], out[key]["_pass"] = best, passed
va = out["E1_wrong_label/all"]["vote_agreement"][0]; bestE1 = out["E1_wrong_label/all"]["_best"]
out["H1"] = "PASS" if out["E1_wrong_label/all"]["_pass"] else "REFUTED"
out["H2"] = "PASS" if out["E2_impure_segment/all"]["_pass"] else "REFUTED"
out["H3"] = "REFUTED" if bestE1[0] - va > 0.05 else "PASS"
json.dump(out, open("results/results.json", "w"), indent=1)
for key in ["E1_wrong_label/all", "E1_wrong_label/multi_obs", "E2_impure_segment/all", "E2_impure_segment/multi_obs"]:
    d = out[key]; print(f"\n{key}: n={d['n']} failures={d['failures']}")
    for k in sign: print(f"  {k:18s} AUROC {d[k][0]:.3f} [{d[k][1]:.3f}, {d[k][2]:.3f}]")
print("\nH1", out["H1"], "| H2", out["H2"], "| H3", out["H3"])
