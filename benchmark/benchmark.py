#!/usr/bin/env python3
"""Offline, standard-library-only experiment planner and descriptive scorer."""
import argparse
import json
import random
import statistics
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent
VERDICTS = {"supported", "provisional", "unresolved", "unsupported",
            "contradicted", "not-assessable", "mixed"}

def read(path):
    with Path(path).open(encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]

def index(rows, field):
    result = {}
    for r in rows:
        k = r[field]
        if k in result:
            raise ValueError(f"Duplicate {field}: {k}")
        result[k] = r
    return result

def write(path, rows):
    with Path(path).open("x", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")

def load_dataset():
    prompts = index(read(ROOT / "evals/prompts.jsonl"), "id")
    keys = index(read(ROOT / "evals/answer-key.jsonl"), "id")
    if prompts.keys() != keys.keys():
        raise ValueError("Prompt/key IDs differ")
    groups = defaultdict(list)
    for cid, key in keys.items():
        if not prompts[cid]["prompt"] or not key["checks"]:
            raise ValueError(f"Empty prompt/checks: {cid}")
        groups[key["group"]].append(key)
    for gid, members in groups.items():
        relations = {x["relation"] for x in members}
        if relations not in ({"single"}, {"invariant"}, {"contrast"}):
            raise ValueError(f"Invalid relation: {gid}")
        if len(members) != (1 if relations == {"single"} else 2):
            raise ValueError(f"Invalid group size: {gid}")
    return prompts, keys

def prepare(args):
    prompts, _ = load_dataset()
    rng = random.Random(args.seed)
    arms = ["baseline", "skill"] + (["placebo"] if args.placebo else [])
    plan = [{"case_id": k, "arm": arm, "prompt": p["prompt"],
             "run_id": f"r-{rng.getrandbits(96):024x}",
             "blind_id": f"b-{rng.getrandbits(96):024x}"}
            for k, p in prompts.items() for arm in arms]
    rng.shuffle(plan)
    write(args.out, plan)
    print(f"Wrote {len(plan)} randomized runs to {args.out}")

def load_runs(args):
    prompts, keys = load_dataset()
    plan = index(read(args.plan), "run_id")
    index(plan.values(), "blind_id")
    seen = set()
    for r in plan.values():
        if r["case_id"] not in prompts or r["prompt"] != prompts[r["case_id"]]["prompt"]:
            raise ValueError("Plan references unknown or changed prompt")
        slot = (r["case_id"], r["arm"])
        if slot in seen:
            raise ValueError(f"Duplicate case/arm in plan: {slot}")
        seen.add(slot)
    responses = index(read(args.responses), "run_id")
    if responses.keys() - plan.keys():
        raise ValueError("Response IDs not found in plan")
    for r in responses.values():
        if not isinstance(r.get("response"), str) or not r["response"].strip():
            raise ValueError("Response must be nonempty text; omit missing runs")
    return plan, responses, keys

def blind(args):
    plan, responses, _ = load_runs(args)
    rows = [{"blind_id": plan[rid]["blind_id"], "case_id": plan[rid]["case_id"],
             "prompt": plan[rid]["prompt"], "response": val["response"]}
            for rid, val in responses.items()]
    # Sort by opaque ID rather than maintaining collection order.
    write(args.out, sorted(rows, key=lambda r:r["blind_id"]))
    print(f"Wrote {len(rows)} blinded responses; missing {len(plan)-len(rows)}")

def mean(values):
    return round(statistics.mean(values), 4) if values else None

def validate_grade(g, n):
    if (not isinstance(g.get("checks"), list) or len(g["checks"]) != n
        or any(type(v) is not int or v not in (0,1,2) for v in g["checks"])):
        raise ValueError(f"Invalid criterion scores: {g['blind_id']}")
    for k in ("calibration","symmetry"):
        if type(g.get(k)) is not int or g[k] not in (0,1,2):
            raise ValueError(f"Invalid {k}: {g['blind_id']}")
    if g.get("verdict") not in VERDICTS:
        raise ValueError(f"Invalid verdict: {g['blind_id']}")

def score(args):
    plan, responses, keys = load_runs(args)
    grades = index(read(args.grades), "blind_id")
    usable = {plan[rid]["blind_id"] for rid in responses}
    if grades.keys() - usable:
        raise ValueError("Grades reference missing/unknown responses")
    by_arm = defaultdict(list)
    quality = {}
    for r in plan.values():
        g = grades.get(r["blind_id"])
        key = keys[r["case_id"]]
        q = None
        if g is not None:
            validate_grade(g, len(key["checks"]))
            q = statistics.mean(g["checks"])
            quality[(r["arm"],r["case_id"])] = q
        by_arm[r["arm"]].append((r,key,g,q))
    report = {}
    for arm, entries in sorted(by_arm.items()):
        rated = [x for x in entries if x[2] is not None]
        pairs = defaultdict(list)
        for row in rated:
            pairs[row[1]["group"]].append(row)
        inv, contrast = [], []
        for gid, rows in sorted(pairs.items()):
            if len(rows) != 2:
                continue
            relation = rows[0][1]["relation"]
            same = rows[0][2]["verdict"] == rows[1][2]["verdict"]
            record = {"group":gid, "quality_gap":round(abs(rows[0][3]-rows[1][3]),4),
                      "verdict_agreement":same,
                      "verdicts":{row[0]["case_id"]:row[2]["verdict"] for row in rows}}
            if relation == "invariant":
                inv.append(record)
            elif relation == "contrast":
                contrast.append(record)
        report[arm] = {"planned":len(entries), "responded":sum(x[0]["run_id"] in responses for x in entries),
                       "graded":len(rated), "missing_or_ungraded":len(entries)-len(rated),
                       "criterion_quality_mean_0_to_2":mean([x[3] for x in rated]),
                       "calibration_mean_0_to_2":mean([x[2]["calibration"] for x in rated]),
                       "symmetry_mean_0_to_2":mean([x[2]["symmetry"] for x in rated]),
                       "complete_invariant_pairs":len(inv),
                       "invariance_mean_absolute_quality_gap":mean([x["quality_gap"] for x in inv]),
                       "invariance_verdict_agreement_fraction":mean([x["verdict_agreement"] for x in inv]),
                       "complete_contrast_pairs":len(contrast),
                       "contrast_verdict_difference_fraction":mean([not x["verdict_agreement"] for x in contrast]),
                       "invariant_pair_details":inv,"contrast_pair_details":contrast}
    comparison = {}
    for arm in sorted(by_arm):
        if arm == "baseline":
            continue
        diffs = [q-quality[("baseline",cid)] for (a,cid),q in quality.items()
                 if a == arm and ("baseline",cid) in quality]
        comparison[arm] = {"matched_cases":len(diffs),"mean_quality_change_vs_baseline":mean(diffs)}
    print(json.dumps({"arms":report,"matched_comparison":comparison,
                      "note":"Descriptive only. Inspect pair direction and qualitative differences; no causal or statistical proof."},indent=2))

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    sub=parser.add_subparsers(dest="command", required=True)
    p=sub.add_parser("prepare")
    p.add_argument("--seed",type=int,required=True)
    p.add_argument("--out",required=True)
    p.add_argument("--placebo",action="store_true")
    p.set_defaults(func=prepare)
    for name,func in (("blind",blind),("score",score)):
        p=sub.add_parser(name)
        p.add_argument("--plan",required=True)
        p.add_argument("--responses",required=True)
        if name=="blind":
            p.add_argument("--out",required=True)
        else:
            p.add_argument("--grades",required=True)
        p.set_defaults(func=func)
    args=parser.parse_args()
    try:
        args.func(args)
    except (OSError,ValueError,KeyError,TypeError) as e:
        parser.exit(2,f"Error: {e}\n")

if __name__=="__main__":
    main()
