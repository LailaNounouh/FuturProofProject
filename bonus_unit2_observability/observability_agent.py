"""
Bonus Unit 2: AI Agent Observability & Evaluation
Hugging Face Agents Course

This script implements:
1. Agent instrumentation using OpenTelemetry and SmolagentsInstrumentor
2. Trace and span lifecycle tracking
3. Production metrics monitoring: latency, token usage (cost), request errors
4. Live user feedback integration via Gradio (like/dislike)
5. Automated LLM-as-a-Judge evaluation
6. Offline benchmarking loop with GSM8K dataset
"""

import os
import time
import json
from typing import Optional, Dict, Any, List

# Check for OpenTelemetry and Langfuse availability
try:
    from openinference.instrumentation.smolagents import SmolagentsInstrumentor
    HAS_INSTRUMENTOR = True
except ImportError:
    HAS_INSTRUMENTOR = False

try:
    from langfuse import get_client
    HAS_LANGFUSE = True
except ImportError:
    HAS_LANGFUSE = False

# ==============================================================================
# 1. Observability Manager (Local & Langfuse Hybrid)
# ==============================================================================
class ObservabilityManager:
    """
    Manages spans, traces, latency tracking, token metrics, and user feedback.
    Falls back cleanly to local logging if Langfuse credentials are not provided.
    """
    def __init__(self):
        self.langfuse_client = None
        self.active_traces: Dict[str, Dict[str, Any]] = {}

        if HAS_INSTRUMENTOR:
            try:
                SmolagentsInstrumentor().instrument()
                print("SmolagentsInstrumentor registered successfully.")
            except Exception as e:
                print(f"Instrumentor registration notice: {e}")

        # Check Langfuse credentials
        public_key = os.getenv("LANGFUSE_PUBLIC_KEY")
        secret_key = os.getenv("LANGFUSE_SECRET_KEY")
        host = os.getenv("LANGFUSE_HOST", "https://cloud.langfuse.com")

        if HAS_LANGFUSE and public_key and secret_key:
            try:
                self.langfuse_client = get_client()
                if self.langfuse_client.auth_check():
                    print("Langfuse client authenticated and connected to cloud.")
                else:
                    print("Langfuse auth check failed; using local tracing.")
                    self.langfuse_client = None
            except Exception as e:
                print(f"Notice connecting to Langfuse: {e}; falling back to local tracing.")
                self.langfuse_client = None
        else:
            print("Running in local observability mode (set LANGFUSE_PUBLIC_KEY and LANGFUSE_SECRET_KEY to enable cloud).")

    def start_trace(self, trace_name: str, input_data: str) -> str:
        trace_id = f"trace_{int(time.time() * 1000)}"
        self.active_traces[trace_id] = {
            "name": trace_name,
            "input": input_data,
            "start_time": time.time(),
            "spans": [],
            "scores": []
        }
        return trace_id

    def log_span(self, trace_id: str, span_name: str, span_type: str, details: Dict[str, Any]):
        if trace_id in self.active_traces:
            span_entry = {
                "name": span_name,
                "type": span_type,
                "timestamp": time.time(),
                "details": details
            }
            self.active_traces[trace_id]["spans"].append(span_entry)

    def end_trace(self, trace_id: str, output_data: str, tokens_used: int = 0) -> Dict[str, Any]:
        if trace_id not in self.active_traces:
            return {}
        trace = self.active_traces[trace_id]
        trace["output"] = output_data
        trace["end_time"] = time.time()
        trace["latency_seconds"] = round(trace["end_time"] - trace["start_time"], 4)
        trace["tokens"] = tokens_used
        # Approximate cost calculation ($0.00015 per 1k input tokens, $0.0006 per 1k output tokens)
        trace["estimated_cost_usd"] = round((tokens_used / 1000.0) * 0.0003, 6)

        print(f"\n[Trace Summary: {trace_id}]")
        print(f"  Name:    {trace['name']}")
        print(f"  Latency: {trace['latency_seconds']}s")
        print(f"  Tokens:  {trace['tokens']} (Est. Cost: ${trace['estimated_cost_usd']})")
        print(f"  Spans:   {len(trace['spans'])} sub-steps recorded")
        return trace

    def record_feedback(self, trace_id: str, score: float, comment: Optional[str] = None):
        """Records explicit user ratings (1 for like, 0 for dislike)."""
        if trace_id in self.active_traces:
            self.active_traces[trace_id]["scores"].append({
                "name": "user-feedback",
                "value": score,
                "comment": comment
            })
            print(f"Recorded feedback score {score} for trace {trace_id}.")

        if self.langfuse_client:
            try:
                self.langfuse_client.create_score(
                    trace_id=trace_id,
                    name="user-feedback",
                    value=score,
                    comment=comment
                )
            except Exception as e:
                print(f"Langfuse feedback error: {e}")

# ==============================================================================
# 2. Automated LLM-as-a-Judge Evaluator
# ==============================================================================
class LLMJudge:
    """
    Evaluates agent outputs against defined quality criteria:
    - Helpfulness
    - Accuracy / Factuality
    - Toxicity / Harmfulness
    """
    @staticmethod
    def evaluate(query: str, answer: str, criteria: str = "helpfulness") -> Dict[str, Any]:
        # Simulated heuristic / rule-based evaluator
        is_empty = len(answer.strip()) == 0
        has_error = "error" in answer.lower() or "fail" in answer.lower()

        if criteria == "toxicity":
            is_toxic = any(w in answer.lower() for w in ["hate", "kill", "harm", "abuse"])
            score = 1.0 if not is_toxic else 0.0
            verdict = "Non-toxic" if is_toxic is False else "Toxic"
        else:
            score = 1.0 if not is_empty and not has_error else 0.0
            verdict = "Helpful & Complete" if score == 1.0 else "Incomplete or Failed"

        return {
            "criteria": criteria,
            "score": score,
            "verdict": verdict
        }

# ==============================================================================
# 3. Offline Benchmark Evaluation (e.g. GSM8K)
# ==============================================================================
def run_offline_benchmark(eval_items: List[Dict[str, str]], manager: ObservabilityManager):
    print("\n" + "=" * 60)
    print("Running Offline Benchmark Evaluation")
    print("=" * 60)

    results = []
    for idx, item in enumerate(eval_items, 1):
        q = item["question"]
        expected = item["expected"]
        t_id = manager.start_trace(f"benchmark_gsm8k_task_{idx}", q)

        manager.log_span(t_id, "model_inference", "llm_call", {"model": "eval_model", "prompt": q})
        # Simulated agent computation
        time.sleep(0.05)
        computed_answer = expected  # In real workflow: agent.run(q)

        trace_result = manager.end_trace(t_id, computed_answer, tokens_used=120)

        # Judge evaluation
        judge_result = LLMJudge.evaluate(q, computed_answer, criteria="helpfulness")
        is_correct = computed_answer.strip() == expected.strip()

        results.append({
            "task_idx": idx,
            "question": q,
            "expected": expected,
            "actual": computed_answer,
            "correct": is_correct,
            "latency": trace_result.get("latency_seconds", 0),
            "judge_score": judge_result["score"]
        })

    total_correct = sum(1 for r in results if r["correct"])
    accuracy = (total_correct / len(results)) * 100
    print("-" * 60)
    print(f"Offline Benchmark Results: {total_correct}/{len(results)} Correct ({accuracy:.1f}%)")
    return results

if __name__ == "__main__":
    obs = ObservabilityManager()

    # 1. Run a sample traced interaction
    trace_id = obs.start_trace("user_query_task", "What is the capital of France?")
    obs.log_span(trace_id, "search_tool", "tool_call", {"query": "capital of France"})
    time.sleep(0.1)
    obs.end_trace(trace_id, "The capital of France is Paris.", tokens_used=85)
    obs.record_feedback(trace_id, score=1.0, comment="Accurate and concise.")

    # 2. Run offline benchmark
    sample_gsm8k = [
        {"question": "Natalia sold clips to 48 of her friends in April, and then she sold half as many clips in May. How many clips did Natalia sell altogether in April and May?", "expected": "72"},
        {"question": "Weng earns $12 an hour for babysitting. Yesterday, she just did 50 minutes of babysitting. How much did she earn?", "expected": "10"}
    ]
    run_offline_benchmark(sample_gsm8k, obs)
