from __future__ import annotations
import argparse, json, time
from pathlib import Path
from .config import DATA_DIR, DB_PATH
from .retrieval import SchemaRetriever
from .model import FixtureProvider, AnthropicProvider
from .sql_safety import validate_readonly_sql, execute_readonly_sql
from .tracing import span

def canonical(rows):
    return sorted([tuple(sorted(row.items())) for row in rows], key=str)

def run_evaluation(provider_name: str = "fixture", output_path: str | Path = "artifacts/evaluation.json"):
    cases=json.loads((DATA_DIR/"golden_set.json").read_text(encoding="utf-8"))
    retriever=SchemaRetriever()
    if provider_name=="fixture":
        provider=FixtureProvider({c["question"]:c["fixture_sql"] for c in cases})
    elif provider_name=="anthropic":
        provider=AnthropicProvider()
    else:
        raise ValueError("provider must be fixture or anthropic")

    results=[]
    for case in cases:
        with span("evaluation.case", {"case_id": case["id"], "provider": provider_name}):
            retrieval=retriever.search(case["question"], top_k=4)
            context="\\n".join(x["text"] for x in retrieval)
            generated=provider.generate_sql(case["question"], context)
            sql=generated["sql"].strip().removeprefix("```sql").removesuffix("```").strip()
            valid, validation_message=validate_readonly_sql(sql, DB_PATH)
            rows=[]
            if valid:
                try: rows=execute_readonly_sql(sql, DB_PATH)
                except Exception as exc:
                    validation_message=f"execution failed: {exc}"
                    valid=False
            expected=case["expected_rows"]
            execution_accuracy=bool(valid and canonical(rows)==canonical(expected))
            results.append({
                "case_id":case["id"], "question":case["question"], "sql":sql,
                "schema_valid":valid, "validation_message":validation_message,
                "execution_accuracy":execution_accuracy,
                "exact_sql_match":sql.rstrip(";").strip()==case["expected_sql"].rstrip(";").strip(),
                "latency_ms":round(generated["latency_ms"],2),
                "prompt_tokens":generated.get("prompt_tokens"),
                "completion_tokens":generated.get("completion_tokens"),
                "provider":generated.get("provider"), "model":generated.get("model")
            })
    summary={
        "provider":provider_name,
        "case_count":len(results),
        "execution_accuracy":sum(r["execution_accuracy"] for r in results)/len(results) if results else 0,
        "schema_validity_rate":sum(r["schema_valid"] for r in results)/len(results) if results else 0,
        "exact_sql_match_rate":sum(r["exact_sql_match"] for r in results)/len(results) if results else 0,
        "mean_latency_ms":round(sum(r["latency_ms"] for r in results)/len(results),2) if results else 0,
        "results":results,
        "note":"Fixture-provider scores validate the harness only; use provider=anthropic for a model-backed experiment."
    }
    path=Path(output_path); path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(summary,indent=2),encoding="utf-8")
    return summary

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--provider",choices=["fixture","anthropic"],default="fixture")
    parser.add_argument("--output",default="artifacts/evaluation.json")
    args=parser.parse_args()
    result=run_evaluation(args.provider,args.output)
    print(json.dumps({k:v for k,v in result.items() if k!="results"},indent=2))

if __name__=="__main__": main()
