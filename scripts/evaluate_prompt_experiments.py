#!/usr/bin/env python3
"""Recompute prompt-experiment metrics and paired bootstrap from per-example counts.
Run: python scripts/evaluate_prompt_experiments.py
Requires NumPy. CPU-only; does not load a model or parse raw generations.
"""
import csv, gzip, json
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "results" / "validation_prompt_study"
DETAILS = RESULTS / "experiment_A_B_per_example_counts.csv.gz"
OUTPUT = RESULTS / "recomputed_metrics.json"
KEYS = ["gold_spans","predicted_spans","true_positives","false_positives",
        "false_negatives","malformed_marker_events","unaligned_marked_tokens"]
CONDITIONS = ["baseline","experiment_A","experiment_B"]

def load_rows():
    with gzip.open(DETAILS,"rt",encoding="utf-8",newline="") as f:
        rows=[]
        for item in csv.DictReader(f):
            row={"index":int(item["index"])}
            for c in CONDITIONS:
                row[c]={k:int(item[c+"_"+k]) for k in KEYS}
            rows.append(row)
    return rows

def summarize(rows,c):
    totals={k:sum(x[c][k] for x in rows) for k in KEYS}
    tp,fp,fn=totals["true_positives"],totals["false_positives"],totals["false_negatives"]
    p=tp/(tp+fp) if tp+fp else 0.0
    r=tp/(tp+fn) if tp+fn else 0.0
    f=2*p*r/(p+r) if p+r else 0.0
    return {"examples":len(rows),**totals,"precision":p,"recall":r,"f1":f}

def f1_counts(tp,fp,fn):
    p=tp/(tp+fp) if tp+fp else 0.0
    r=tp/(tp+fn) if tp+fn else 0.0
    return 2*p*r/(p+r) if p+r else 0.0

def bootstrap(rows,control,treatment,n=10000,seed=42):
    rng=np.random.default_rng(seed)
    c=np.array([[x[control][k] for k in ("true_positives","false_positives","false_negatives")] for x in rows])
    t=np.array([[x[treatment][k] for k in ("true_positives","false_positives","false_negatives")] for x in rows])
    d=np.empty(n)
    for i in range(n):
        ix=rng.integers(0,len(rows),size=len(rows))
        d[i]=f1_counts(*t[ix].sum(axis=0))-f1_counts(*c[ix].sum(axis=0))
    observed=summarize(rows,treatment)["f1"]-summarize(rows,control)["f1"]
    return {"resamples":n,"observed_difference_pp":observed*100,
            "ci_95_lower_pp":float(np.percentile(d,2.5)*100),
            "ci_95_upper_pp":float(np.percentile(d,97.5)*100),
            "positive_resample_fraction_percent":float(np.mean(d>0)*100)}

def main():
    rows=load_rows()
    assert len(rows)==300, f"Expected 300 rows, got {len(rows)}"
    assert len({x["index"] for x in rows})==300, "Duplicate indices"
    result={"sample_size":len(rows),"evaluator":"custom_strict_token_span_v1",
            **{c:summarize(rows,c) for c in CONDITIONS},
            "bootstrap_A_vs_baseline":bootstrap(rows,"baseline","experiment_A"),
            "bootstrap_B_vs_baseline":bootstrap(rows,"baseline","experiment_B"),
            "bootstrap_B_vs_A":bootstrap(rows,"experiment_A","experiment_B"),
            "reproducibility_scope":"Recomputes aggregate metrics and paired bootstrap from saved per-example counts; does not independently rerun span parsing from generated text."}
    OUTPUT.write_text(json.dumps(result,indent=2),encoding="utf-8")
    print(json.dumps(result,indent=2))
    print("Saved:",OUTPUT)

if __name__=="__main__":
    main()
