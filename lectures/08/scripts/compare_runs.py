"""第8回 STEP 2: MLflow の run を比べ、トレースの search_materials の出力を確かめる。"""
import json
import sys
from pathlib import Path

import mlflow

sys.stdout.reconfigure(encoding="utf-8")
root = Path(sys.argv[1])
mlflow.set_tracking_uri(f"sqlite:///{root / '.cache' / 'mlflow' / 'mlflow.db'}")
exp = mlflow.get_experiment_by_name("lec08-gate")
runs = mlflow.search_runs([exp.experiment_id], output_format="list", order_by=["attributes.start_time ASC"])
for r in runs:
    print(r.info.run_name, r.info.run_id[:8], r.data.tags.get("gate"), r.data.metrics.get("citation_rate"))

by_name = {r.info.run_name: r for r in runs if r.data.tags.get("gate") in ("pass", "fail")}
a = [r for r in runs if r.data.tags.get("gate") == "pass"][0]  # STEP 1 の run
b = by_name["出典の指示なし"]
print("\n== 条件（params）で値が違うもの:", a.info.run_name, "vs", b.info.run_name)
for k in sorted(set(a.data.params) | set(b.data.params)):
    if a.data.params.get(k) != b.data.params.get(k):
        print(f"  {k}: {a.data.params.get(k)} -> {b.data.params.get(k)}")
print("\n== 結果（metrics）")
for k in ("pass_rate", "citation_rate", "expected_lecture_rate", "search_error_rate", "requests_per_question",
          "latency_sec", "latency_sec_median", "latency_sec_max", "input_tokens", "output_tokens"):
    print(f"  {k}: {a.data.metrics.get(k)} -> {b.data.metrics.get(k)}")

print("\n== 「出典の指示なし」のトレースの search_materials の出力")
traces = mlflow.search_traces(locations=[exp.experiment_id], run_id=b.info.run_id, return_type="list")
print("traces:", len(traces))
for t in traces[:3]:
    for s in t.data.spans:
        if s.name == "search_materials" or "search_materials" in s.name:
            out = s.outputs
            text = out if isinstance(out, str) else json.dumps(out, ensure_ascii=False)
            try:
                payload = json.loads(text) if isinstance(text, str) else text
                if isinstance(payload, str):
                    payload = json.loads(payload)
                hits = [(h.get("lecture"), h.get("page")) for h in payload.get("results", [])]
                print(f"  {s.name}: 入力={json.dumps(s.inputs, ensure_ascii=False)[:80]} → (回, ページ)={hits}")
            except Exception:
                print(f"  {s.name}: {text[:300]}")
