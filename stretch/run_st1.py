"""ST1 · Chạy check_contract của nhóm trên adapter MoveFlow.

    MOVEFLOW_ROOT=<checkout MoveFlow> <python có thư viện của MoveFlow> stretch/run_st1.py [--out <tệp>]
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from pathlib import Path

LAB = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(LAB))

from logix.contract_runner import run_all
from logix.harness import load_parts
from starter.contracts import check_contract, contract_matrix


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="results/stretch_contracts.json")
    out = LAB / ap.parse_args().out
    cases = json.loads((LAB / "stretch" / "contract_cases.json").read_text(encoding="utf-8"))
    rows = []
    for r in run_all(cases, load_parts("stretch.my_product")):
        row = {"id": r["id"], "boundary": r["boundary"], "kind": r["kind"], "note": r["case"]["note"],
               "violations": ["crash"] if r["error"] else check_contract(r["boundary"], r["output"], r["case"]),
               "error": r["error"]}
        if r["boundary"] == "hanh_dong" and r["output"]:
            row["tickets"] = len(r["output"]["state"]["tickets"])   # hợp đồng không bắt được trường hợp thiếu phiếu
        rows.append(row)
        print("ĐẠT     " if not row["violations"] else "CHƯA ĐẠT", row["id"], row["note"], row["violations"] or "")
    matrix = contract_matrix(rows)
    commit = subprocess.run(["git", "-C", os.environ["MOVEFLOW_ROOT"], "rev-parse", "HEAD"],
                            capture_output=True, text=True, check=True).stdout.strip()
    out.write_text(json.dumps({"moveflow_commit": commit, **matrix, "cases": rows}, ensure_ascii=False, indent=2) + "\n",
                   encoding="utf-8")
    print("Ranh giới còn trượt:", ", ".join(matrix["failing"]) or "không có")
    return 0 if matrix["all_pass"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
