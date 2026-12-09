#!/usr/bin/env python3
"""
WaterAI / SustainAI analysis: physical water, correct vs incorrect resource use, and routing.

Stage 1  Recalculate water from STORED energy values (no model reruns), report per-model
         summaries, and test whether incorrect outputs really use more resources.
Stage 2  Prospective routing experiment: round-robin baseline vs SustainAI feedback routing.

Run:
    python water_routing_analysis.py --input-dir <folder with the per-model CSVs> \
        --gold <0_videos_MHMisinfo_Gold.csv> --out-dir <new folder>

Original files are only read, never overwritten.
"""
import argparse, math, os, time
from collections import deque

import numpy as np
import pandas as pd
from scipy import stats

# ------------------------------------------------------------------ settings
PHYSICAL_WUE_L_PER_KWH = 1.8     # reference physical water intensity (on-site water per kWh of total data center site energy, Shehabi et al. 2016, LBNL-1005775). No extra PUE.
BWS_BETA = 2.0                   # regional_stress_factor = 1 + BWS * BWS_BETA
LEGACY_PENALTY = 1.20            # the old assumed penalty, kept only to compare with the observed ratio
ETA = 0.1                        # gamma learning rate
GAMMA_MIN, GAMMA_MAX = -0.5, 0.5
CAP_FRACTION = 0.30              # max share of requests one campus may take ...
CAP_WINDOW = 50                  # ... within a rolling window of this many requests
MAX_TRANSCRIPT_CHARS = 3000      # what the model saw (used for the input-length covariate)
N_BOOT = 5000
N_BOOT_REG = 2000
SEED = 42

# Campus -> Raw BWS value as stored in the original lookup. PROVENANCE STILL TO BE VERIFIED against
# the WRI Aqueduct field (see data_dictionary.md). Order = original round-robin order.
CAMPUS_BWS = {
    "Colossus 2": 0.00,
    "MS Fairwater Atlanta": 1.17,
    "Meta Prometheus": 2.83,
    "Anthropic-Amazon New Carlisle": 3.83,
    "MS Fairwater Wisconsin": 2.67,
    "Huawei Horinger": 5.00,
    "DayOne Nusajaya": 0.00,
    "Google Waltham Cross": 3.39,
    "Start Campus Sines": 4.72,
}
CAMPUSES = list(CAMPUS_BWS)
STRESS = {c: 1 + b * BWS_BETA for c, b in CAMPUS_BWS.items()}   # regional_stress_factor

MODEL_FILES = {
    "gemma-2-2b-it": "gemma-2-2b-it.csv",
    "Phi-3-mini-4k-instruct": "Phi-3-mini-4k-instruct.csv",
    "Qwen2.5-3B-Instruct": "Qwen2.5-3B-Instruct.csv",
    "Llama-3.2-3B-Instruct": "Llama-3.2-3B-Instruct.csv",
    "gemma-2-9b-it": "gemma-2-9b-it.csv",   # 4-bit (nf4) quantised run
}


# ------------------------------------------------------------------ loading
def load_model(path, model, gold):
    d = pd.read_csv(path)
    d = d.rename(columns={"water_ml": "legacy_water_ml", "is_hallucination": "legacy_incorrect_flag"})
    d["model"] = model
    d["campus"] = d["region"]
    d["invalid"] = d["verdict"].eq("unparseable")
    d["correct"] = d["verdict"].eq(d["expected"])            # invalid outputs are counted as incorrect
    d["energy_kwh"] = d["power_kw"] * d["duration_sec"] / 3600.0   # same formula as the original runs
    d["physical_water_l"] = d["energy_kwh"] * PHYSICAL_WUE_L_PER_KWH
    d["physical_water_ml"] = d["physical_water_l"] * 1000.0
    d["regional_stress_factor"] = d["campus"].map(STRESS)
    d["stress_adjusted_ml"] = d["physical_water_ml"] * d["regional_stress_factor"]
    d["output_words"] = d["raw_output"].fillna("").str.split().str.len()
    if gold is not None:
        d["input_chars"] = d["video_id"].map(gold).clip(upper=MAX_TRANSCRIPT_CHARS)
    return d


def load_gold(path):
    if not path or not os.path.exists(path):
        return None
    g = pd.read_csv(path).drop_duplicates("video_id")
    return g.set_index("video_id")["audio_transcript"].fillna("").str.len()


# ------------------------------------------------------------------ stage 1
def summary_row(d):
    pos = d["expected"].eq("yes")
    flag = d["verdict"].eq("yes")
    valid = ~d["invalid"]
    tp = int((pos & flag).sum()); fp = int((~pos & flag).sum())
    fn = int((pos & d["verdict"].eq("no")).sum()); tn = int((~pos & d["verdict"].eq("no")).sum())
    prec = tp / (tp + fp) if tp + fp else float("nan")
    rec = tp / (tp + fn) if tp + fn else float("nan")
    f1 = 2 * prec * rec / (prec + rec) if prec == prec and rec == rec and (prec + rec) else float("nan")
    n_correct = int(d["correct"].sum())
    return {
        "model": d["model"].iloc[0], "n": len(d), "correct": n_correct,
        "incorrect": int((~d["correct"]).sum()), "invalid_outputs": int((~valid).sum()),
        "accuracy": n_correct / len(d),
        "total_energy_kwh": d["energy_kwh"].sum(), "mean_energy_kwh": d["energy_kwh"].mean(),
        "total_physical_water_ml": d["physical_water_ml"].sum(),
        "mean_physical_water_ml": d["physical_water_ml"].mean(),
        "total_stress_adjusted_ml": d["stress_adjusted_ml"].sum(),
        "mean_stress_adjusted_ml": d["stress_adjusted_ml"].mean(),
        "physical_water_per_correct_ml": d["physical_water_ml"].sum() / n_correct,
        "stress_adjusted_per_correct_ml": d["stress_adjusted_ml"].sum() / n_correct,
        "mean_inference_time_s": d["duration_sec"].mean(),
        "mean_gpu_power_kw": d["power_kw"].mean(),
        "TP": tp, "FP": fp, "FN": fn, "TN": tn,
        "precision": prec, "recall": rec, "f1": f1,
        "specificity": tn / (tn + fp) if tn + fp else float("nan"),
        "accuracy_if_every_answer_was_No": float((~pos).mean()),
    }


def boot_ratio(a, b, rng):
    """ratio of means (b / a) with a percentile bootstrap CI. a = correct group, b = incorrect group."""
    ia = rng.integers(0, len(a), (N_BOOT, len(a)))
    ib = rng.integers(0, len(b), (N_BOOT, len(b)))
    r = b[ib].mean(axis=1) / a[ia].mean(axis=1)
    return b.mean() / a.mean(), np.percentile(r, 2.5), np.percentile(r, 97.5)


def compare_groups(d, label, rng, rows, model):
    c = d[d["correct"]]; w = d[~d["correct"]]
    for metric in ["duration_sec", "energy_kwh", "physical_water_ml"]:
        row = {"model": model, "subset": label, "metric": metric,
               "n_correct": len(c), "n_incorrect": len(w)}
        if len(c) < 5 or len(w) < 5:
            row["note"] = "too few responses in one group (n<5), not tested"
            rows.append(row); continue
        a = c[metric].to_numpy(float); b = w[metric].to_numpy(float)
        ratio, lo, hi = boot_ratio(a, b, rng)
        row.update({
            "mean_correct": a.mean(), "sd_correct": a.std(ddof=1), "median_correct": np.median(a),
            "mean_incorrect": b.mean(), "sd_incorrect": b.std(ddof=1), "median_incorrect": np.median(b),
            "ratio_incorrect_over_correct": ratio, "ratio_ci95_low": lo, "ratio_ci95_high": hi,
            "welch_t_p": stats.ttest_ind(b, a, equal_var=False).pvalue,
            "mann_whitney_p": stats.mannwhitneyu(b, a, alternative="two-sided").pvalue,
            "ci_excludes_1": bool(lo > 1 or hi < 1),
        })
        rows.append(row)


def adjusted_ratio(d, rng, rows, model):
    """OLS on log(energy): incorrect + true label + output length (+ input length if available).
    Reports exp(coef) for 'incorrect' = ratio of energy, incorrect vs correct, holding the rest fixed."""
    cols = ["incorrect", "expected_yes", "log_output_words"]
    X = pd.DataFrame({
        "incorrect": (~d["correct"]).astype(float).to_numpy(),
        "expected_yes": d["expected"].eq("yes").astype(float).to_numpy(),
        "log_output_words": np.log1p(d["output_words"].to_numpy(float)),
    })
    if "input_chars" in d and d["input_chars"].notna().all():
        X["log_input_chars"] = np.log1p(d["input_chars"].to_numpy(float)); cols.append("log_input_chars")
    X.insert(0, "const", 1.0)
    y = np.log(d["energy_kwh"].to_numpy(float))
    A = X.to_numpy(float)
    if A[:, 1].sum() < 5:
        return
    beta = np.linalg.lstsq(A, y, rcond=None)[0]
    boots = []
    n = len(y)
    for _ in range(N_BOOT_REG):
        idx = rng.integers(0, n, n)
        boots.append(np.linalg.lstsq(A[idx], y[idx], rcond=None)[0][1])
    lo, hi = np.percentile(boots, [2.5, 97.5])
    rows.append({"model": model, "subset": "adjusted (controls: " + ", ".join(cols[1:]) + ")",
                 "metric": "energy_kwh (and physical_water_ml, proportional)",
                 "n_correct": int(d["correct"].sum()), "n_incorrect": int((~d["correct"]).sum()),
                 "ratio_incorrect_over_correct": math.exp(beta[1]),
                 "ratio_ci95_low": math.exp(lo), "ratio_ci95_high": math.exp(hi),
                 "ci_excludes_1": bool(math.exp(lo) > 1 or math.exp(hi) < 1)})


def matched_ratio(d, rng, rows, model, min_group=5):
    """Wrong vs right answers on comparable videos.
    Strata = true label x quartile of input length (transcript characters given to the model).
    Only strata with at least `min_group` correct AND `min_group` incorrect answers are used.
    Both groups are weighted to the same stratum sizes, so the comparison is like for like.
    CI = stratified percentile bootstrap (resample within each group inside each stratum)."""
    if "input_chars" not in d or d["input_chars"].isna().any():
        return
    d = d.copy()
    d["len_q"] = pd.qcut(d["input_chars"], 4, labels=False, duplicates="drop")
    strata = []
    for (_, _), g in d.groupby(["expected", "len_q"]):
        c = g.loc[g["correct"], "energy_kwh"].to_numpy(float)
        w = g.loc[~g["correct"], "energy_kwh"].to_numpy(float)
        if len(c) >= min_group and len(w) >= min_group:
            strata.append((c, w, len(g)))
    n_used = sum(n for _, _, n in strata)
    base = {"model": model, "subset": "matched: true label x input-length quartile (overlap cohort only)",
            "metric": "energy_kwh (and physical_water_ml, proportional)"}
    if not strata:
        base["note"] = "no stratum has at least 5 correct and 5 incorrect answers, not tested"
        rows.append(base); return
    wts = [n / n_used for _, _, n in strata]
    mc = sum(wt * c.mean() for (c, w, n), wt in zip(strata, wts))
    mw = sum(wt * w.mean() for (c, w, n), wt in zip(strata, wts))
    bc = np.zeros(N_BOOT_REG); bw = np.zeros(N_BOOT_REG)
    for (c, w, n), wt in zip(strata, wts):
        bc += wt * c[rng.integers(0, len(c), (N_BOOT_REG, len(c)))].mean(axis=1)
        bw += wt * w[rng.integers(0, len(w), (N_BOOT_REG, len(w)))].mean(axis=1)
    lo, hi = np.percentile(bw / bc, [2.5, 97.5])
    nc = sum(len(c) for c, _, _ in strata); nw = sum(len(w) for _, w, _ in strata)
    base.update({"n_correct": nc, "n_incorrect": nw, "mean_correct": mc, "mean_incorrect": mw,
                 "ratio_incorrect_over_correct": mw / mc, "ratio_ci95_low": lo, "ratio_ci95_high": hi,
                 "ci_excludes_1": bool(lo > 1 or hi < 1),
                 "note": f"uses {n_used} of {len(d)} videos ({100 * n_used / len(d):.0f}%) in {len(strata)} strata; does not control for answer length"})
    rows.append(base)


def stage1(frames, out_dir):
    rng = np.random.default_rng(SEED)
    summaries, tests = [], []
    for model, d in frames.items():
        summaries.append(summary_row(d))
        compare_groups(d, "all responses", rng, tests, model)
        compare_groups(d[d["expected"] == "yes"], "same workload: videos with misinformation", rng, tests, model)
        compare_groups(d[d["expected"] == "no"], "same workload: clean videos", rng, tests, model)
        matched_ratio(d, rng, tests, model)
        adjusted_ratio(d, rng, tests, model)
        d.to_csv(os.path.join(out_dir, f"{model}_per_inference.csv"), index=False)
    pd.DataFrame(summaries).to_csv(os.path.join(out_dir, "model_summary.csv"), index=False)
    pd.DataFrame(tests).to_csv(os.path.join(out_dir, "reliability_penalty_test.csv"), index=False)
    return pd.DataFrame(summaries), pd.DataFrame(tests)


# ------------------------------------------------------------------ stage 2
class Router:
    """kind: 'round_robin' | 'sustainai' | 'sustainai_no_feedback' | 'lowest_stress'"""

    def __init__(self, kind):
        self.kind = kind
        self.gamma = {c: 0.0 for c in CAMPUSES}
        self.history = deque(maxlen=CAP_WINDOW - 1)    # last 49 selections
        self.sum_w = 0.0; self.n_w = 0
        self.max_per_window = int(math.floor(CAP_FRACTION * CAP_WINDOW))   # 15 of 50

    def decide(self, t):
        pred = self.sum_w / self.n_w if self.n_w else None      # expanding mean of PAST physical water
        if self.kind == "round_robin":
            return CAMPUSES[t % len(CAMPUSES)], pred, None
        if self.kind == "lowest_stress":
            best = min(CAMPUSES, key=lambda c: STRESS[c])
            return best, pred, None
        counts = {c: 0 for c in CAMPUSES}
        for c in self.history:
            counts[c] += 1
        eligible = {c: counts[c] < self.max_per_window for c in CAMPUSES}   # +1 now keeps share <= 30% of 50
        p = pred if pred is not None else 1.0                               # first request: no history yet
        scores = {c: p * STRESS[c] * math.exp(self.gamma[c]) for c in CAMPUSES}
        choice = min((c for c in CAMPUSES if eligible[c]), key=lambda c: scores[c])
        return choice, pred, (eligible, scores, dict(self.gamma))

    def update(self, campus, actual_ml, pred):
        if self.kind in ("sustainai",) and pred:
            rel = (actual_ml - pred) / pred
            g = (1 - ETA) * self.gamma[campus] + ETA * rel
            self.gamma[campus] = min(GAMMA_MAX, max(GAMMA_MIN, g))
        self.history.append(campus)
        self.sum_w += actual_ml; self.n_w += 1


def run_policy(d, kind, log_candidates):
    r = Router(kind)
    req_rows, cand_rows, times = [], [], []
    for t, row in enumerate(d.itertuples(index=False)):
        actual = row.energy_kwh * PHYSICAL_WUE_L_PER_KWH * 1000.0
        t0 = time.perf_counter()
        campus, pred, info = r.decide(t)
        t1 = time.perf_counter()
        g_before = r.gamma[campus]
        r.update(campus, actual, pred)
        t2 = time.perf_counter()
        times.append((t1 - t0) + (t2 - t1))
        req_rows.append({
            "policy": kind, "t": t, "video_id": row.video_id, "selected_campus": campus,
            "predicted_physical_water_ml": pred if pred is not None else np.nan,
            "actual_energy_kwh": row.energy_kwh, "actual_physical_water_ml": actual,
            "regional_stress_factor": STRESS[campus],
            "stress_adjusted_ml": actual * STRESS[campus],
            "gamma_before": g_before, "gamma_after": r.gamma[campus], "correct": row.correct,
        })
        if log_candidates and info:
            elig, scores, gam = info
            for c in CAMPUSES:
                cand_rows.append({
                    "policy": kind, "t": t, "video_id": row.video_id, "candidate_campus": c,
                    "eligible": elig[c],
                    "predicted_physical_water_ml": pred if pred is not None else np.nan,
                    "regional_stress_factor": STRESS[c], "gamma_before_routing": gam[c],
                    "feedback_multiplier_exp_gamma": math.exp(gam[c]),
                    "score": scores[c], "selected": c == campus,
                })
    return pd.DataFrame(req_rows), pd.DataFrame(cand_rows), float(np.mean(times))


def max_window_share(selected):
    s = pd.Series(selected)
    worst = 0.0
    for c in CAMPUSES:
        roll = (s == c).astype(int).rolling(CAP_WINDOW, min_periods=CAP_WINDOW).sum()
        if roll.notna().any():
            worst = max(worst, float(roll.max()) / CAP_WINDOW)
    return worst


POLICIES = [
    ("round_robin", "MAIN: round-robin baseline"),
    ("sustainai", "MAIN: SustainAI prospective feedback routing"),
    ("sustainai_no_feedback", "SUPPLEMENTARY: same rule with gamma frozen at 0 (stress + capacity cap only)"),
    ("lowest_stress", "SUPPLEMENTARY: always lowest stress, no cap (water-aware)"),
]


def stage2(frames, out_dir):
    comp, dist, reqs, cands = [], [], [], []
    for model, d in frames.items():
        d = d.reset_index(drop=True)
        n_correct = int(d["correct"].sum())
        base = None
        for kind, desc in POLICIES:
            rq, cd, mean_t = run_policy(d, kind, log_candidates=(kind == "sustainai"))
            rq.insert(0, "model", model); reqs.append(rq)
            if len(cd):
                cd.insert(0, "model", model); cands.append(cd)
            phys = rq["actual_physical_water_ml"].sum()
            adj = rq["stress_adjusted_ml"].sum()
            if kind == "round_robin":
                base = adj
            share = rq["selected_campus"].value_counts(normalize=True)
            comp.append({
                "model": model, "policy": kind, "description": desc, "n_requests": len(rq),
                "total_physical_water_ml": phys, "mean_physical_water_ml": phys / len(rq),
                "total_stress_adjusted_ml": adj, "mean_stress_adjusted_ml": adj / len(rq),
                "stress_adjusted_change_vs_round_robin_pct": 100 * (adj / base - 1),
                "correct_outputs": n_correct,
                "physical_water_per_correct_ml": phys / n_correct,
                "stress_adjusted_per_correct_ml": adj / n_correct,
                "largest_campus_share_overall": float(share.max()),
                "largest_campus_share_in_any_50_window": max_window_share(rq["selected_campus"]),
                "routing_overhead_us_per_request": mean_t * 1e6,
                "routing_overhead_pct_of_mean_inference_time": 100 * mean_t / d["duration_sec"].mean(),
                "final_gamma_range": (f"{min(Router_final(rq, c) for c in CAMPUSES):.3f} to "
                                      f"{max(Router_final(rq, c) for c in CAMPUSES):.3f}" if kind == "sustainai" else ""),
            })
            for c in CAMPUSES:
                dist.append({"model": model, "policy": kind, "campus": c,
                             "regional_stress_factor": STRESS[c],
                             "requests": int((rq["selected_campus"] == c).sum()),
                             "share": float(share.get(c, 0.0))})
    pd.DataFrame(comp).to_csv(os.path.join(out_dir, "routing_comparison.csv"), index=False)
    pd.DataFrame(dist).to_csv(os.path.join(out_dir, "routing_distribution.csv"), index=False)
    pd.concat(reqs).to_csv(os.path.join(out_dir, "routing_requests_log.csv"), index=False)
    pd.concat(cands).to_csv(os.path.join(out_dir, "routing_candidates_log.csv"), index=False)
    return pd.DataFrame(comp), pd.DataFrame(dist)


def Router_final(rq, campus):
    sub = rq[rq["selected_campus"] == campus]
    return float(sub["gamma_after"].iloc[-1]) if len(sub) else 0.0


# ------------------------------------------------------------------ main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--input-dir", required=True)
    ap.add_argument("--gold", default=None, help="0_videos_MHMisinfo_Gold.csv (adds an input-length control)")
    ap.add_argument("--out-dir", required=True)
    a = ap.parse_args()
    os.makedirs(a.out_dir, exist_ok=True)
    gold = load_gold(a.gold)
    frames = {m: load_model(os.path.join(a.input_dir, f), m, gold) for m, f in MODEL_FILES.items()}
    s, t = stage1(frames, a.out_dir)
    c, dist = stage2(frames, a.out_dir)
    pd.set_option("display.width", 250); pd.set_option("display.max_columns", 50)
    print(s[["model", "n", "correct", "invalid_outputs", "total_energy_kwh", "total_physical_water_ml",
             "total_stress_adjusted_ml", "physical_water_per_correct_ml", "stress_adjusted_per_correct_ml"]])
    print(t[t["metric"].str.startswith(("physical_water_ml", "energy_kwh (and"))][
        ["model", "subset", "n_correct", "n_incorrect", "ratio_incorrect_over_correct",
         "ratio_ci95_low", "ratio_ci95_high", "ci_excludes_1"]])
    print(c[["model", "policy", "total_physical_water_ml", "total_stress_adjusted_ml",
             "stress_adjusted_change_vs_round_robin_pct", "largest_campus_share_in_any_50_window",
             "routing_overhead_us_per_request"]])


if __name__ == "__main__":
    main()
