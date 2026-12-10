"""第8回 宿題（実装）: MLflow に残った過去の run の回答を、足したルールで LLM を呼ばずに判定し直す。"""
import sys
from pathlib import Path

import mlflow

sys.stdout.reconfigure(encoding="utf-8")
root = Path(sys.argv[1])
sys.path.insert(0, str(root))
from app import gate  # noqa: E402

mlflow.set_tracking_uri(f"sqlite:///{root / '.cache' / 'mlflow' / 'mlflow.db'}")
exp = mlflow.get_experiment_by_name("lec08-gate")
runs = mlflow.search_runs([exp.experiment_id], output_format="list", order_by=["attributes.start_time ASC"])
total = ok = 0
for run in runs:
    try:
        data = mlflow.artifacts.load_dict(f"runs:/{run.info.run_id}/gate_result.json")
    except Exception:
        continue
    print(f"== run: {run.info.run_name}")
    for one_round in data["rounds"]:
        for r in one_round:
            cited = gate.cited_pages(r["answer"])
            retrieved = {tuple(p) for p in r["retrieved"]}
            good = cited <= retrieved
            total += 1
            ok += good
            print(f"  {r['id']:<14} 出典のページ {'✓' if good else '✗'}  出典={sorted(cited)}  検索で取得={sorted(retrieved)}")
print(f"\n足したルールで合格: {ok}/{total}")
