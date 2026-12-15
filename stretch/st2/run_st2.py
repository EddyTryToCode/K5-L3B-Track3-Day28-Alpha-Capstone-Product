"""ST2 · So sánh có cặp trước ST2 (model quyết số tiền) và sau ST2 (code tính tiền, model diễn giải).

Chạy:
    python stretch/st2/run_st2.py
Ghi kết quả vào results/stretch_st2.json.
"""
from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

LAB = Path(__file__).resolve().parents[2]
if str(LAB) not in sys.path:
    sys.path.insert(0, str(LAB))

from logix.gen import canonical_sha, load_slice
from logix.harness import load_parts, run_slice
from starter.attribution import failure_table, first_fix
from starter.compare import compare_runs, mcnemar_exact_p, paired_table
from starter.full_chain import summarize_runs


def _load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _eval_pack(pack_dir: Path, parts_pre: dict, parts_post: dict, fix_cost: dict) -> dict:
    pack = load_slice(pack_dir)
    sha_now = canonical_sha({"world": pack["world"], "cases": pack["cases"], "manifest": pack["manifest"]})
    sha_frozen = (pack_dir / "manifest.sha256").read_text(encoding="utf-8").strip()

    tr_pre = run_slice(pack, parts_pre)
    tr_post = run_slice(pack, parts_post)

    sum_pre = summarize_runs(tr_pre)
    sum_post = summarize_runs(tr_post)
    tab_pre = failure_table(tr_pre)
    tab_post = failure_table(tr_post)
    cmp = compare_runs(sum_pre, sum_post, sha_now, sha_now, sha_frozen)

    def _compact(s: dict, tab: dict) -> dict:
        return {
            "n_cases": s["n_cases"],
            "k": s["k"],
            "n_runs": s["n_runs"],
            "pass_at_1": s["pass_at_1"],
            "pass_hat_k": s["pass_hat_k"],
            "pass_hat_k_ci95": s["pass_hat_k_ci95"],
            "total_cost_vnd": s["total_cost_vnd"],
            "cost_per_solved_vnd": s["cost_per_solved_vnd"],
            "latency_p50_ms": s["latency_p50_ms"],
            "latency_p95_ms": s["latency_p95_ms"],
            "failure_table": tab,
            "first_fix": first_fix(tab, fix_cost),
        }

    return {
        "manifest_sha256": sha_now,
        "pre_st2": _compact(sum_pre, tab_pre),
        "post_st2": _compact(sum_post, tab_post),
        "compare": cmp,
        "_case_pass_pre": sum_pre["case_pass_hat_k"],
        "_case_pass_post": sum_post["case_pass_hat_k"],
    }


def main() -> int:
    fix_cost = json.loads((LAB / "data" / "fix_cost.json").read_text(encoding="utf-8"))
    parts_post = load_parts("product")
    decide_pre = _load_module("decide_pre_st2", LAB / "stretch" / "st2" / "decide_pre_st2.py")
    parts_pre = {**parts_post, "decide": decide_pre}

    my_res = _eval_pack(LAB / "data" / "my_slice", parts_pre, parts_post, fix_cost)
    p1_res = _eval_pack(LAB / "tests" / "fixtures" / "P1", parts_pre, parts_post, fix_cost)
    p2_res = _eval_pack(LAB / "tests" / "fixtures" / "P2", parts_pre, parts_post, fix_cost)

    # Gộp có cặp trên cả 3 slice (ALPHA + P1 + P2 = 120 ca) để thấy sức mạnh thống kê của ST2
    all_pre: dict[str, bool] = {}
    all_post: dict[str, bool] = {}
    for prefix, r in (("ALPHA", my_res), ("P1", p1_res), ("P2", p2_res)):
        for cid, ok in r["_case_pass_pre"].items():
            all_pre[f"{prefix}:{cid}"] = ok
        for cid, ok in r["_case_pass_post"].items():
            all_post[f"{prefix}:{cid}"] = ok
    pooled_paired = paired_table(all_pre, all_post)
    pooled_p = round(mcnemar_exact_p(pooled_paired["fixed"], pooled_paired["broken"]), 6)

    def _strip(r: dict) -> dict:
        return {k: v for k, v in r.items() if not k.startswith("_")}

    out = {
        "slice": "my_slice (ALPHA)",
        **_strip(my_res),
        "public_fixtures": {
            "P1": _strip(p1_res),
            "P2": _strip(p2_res),
        },
        "pooled_3_slices": {
            "n_cases": len(all_pre),
            "paired": pooled_paired,
            "mcnemar_p": pooled_p,
        },
    }

    out_path = LAB / "results" / "stretch_st2.json"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Đã ghi {out_path.relative_to(LAB)}")
    print("ALPHA  pre -> post:", my_res["pre_st2"]["pass_hat_k"], "->", my_res["post_st2"]["pass_hat_k"],
          "| DECIDE:", my_res["pre_st2"]["failure_table"]["DECIDE"], "->", my_res["post_st2"]["failure_table"]["DECIDE"],
          "| cost/solved:", my_res["pre_st2"]["cost_per_solved_vnd"], "->", my_res["post_st2"]["cost_per_solved_vnd"],
          "| paired:", my_res["compare"]["paired"], "p =", my_res["compare"]["mcnemar_p"])
    print("P1     pre -> post:", p1_res["pre_st2"]["pass_hat_k"], "->", p1_res["post_st2"]["pass_hat_k"],
          "| DECIDE:", p1_res["pre_st2"]["failure_table"]["DECIDE"], "->", p1_res["post_st2"]["failure_table"]["DECIDE"])
    print("P2     pre -> post:", p2_res["pre_st2"]["pass_hat_k"], "->", p2_res["post_st2"]["pass_hat_k"],
          "| DECIDE:", p2_res["pre_st2"]["failure_table"]["DECIDE"], "->", p2_res["post_st2"]["failure_table"]["DECIDE"])
    print("Pooled 3 slices (120 ca):", pooled_paired, "McNemar p =", pooled_p)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
