# Bonus Unit 2: AI Agent Observability & Evaluation

This module provides tools, architecture patterns, and implementations for **observing, debugging, monitoring, and evaluating AI agents** in development and production using **OpenTelemetry**, **smolagents**, and **Langfuse**.

---

## 🎯 Key Concepts

### 1. Observability vs. Black-Box Agents
Without observability, agent loops (thought, tool calls, retries) are opaque. Observability makes agents transparent by recording:
- **Traces**: The complete end-to-end task (from user query to final answer).
- **Spans**: Discrete sub-steps (an individual model call, a search execution, a python code evaluation).

### 2. Core Metrics Monitored in Production
- **Latency**: Granular time measurement per step to identify bottlenecks and slow API dependencies.
- **Costs & Token Usage**: Direct token counters mapped to dollar costs to prevent budget overruns or infinite agent loops.
- **Request Errors & Retries**: Monitoring tool invocation failures and API timeouts.
- **User Feedback**: Capturing explicit ratings (👍 / 👎 via Gradio's `like` event) and implicit behavior (rephrasing, repeated queries).

### 3. Online vs. Offline Evaluation
- **Offline Evaluation**: Controlled, repeatable benchmarks (e.g. GSM8K, GAIA) executed during development or CI/CD pipelines to guard against regressions.
- **Online Evaluation**: Real-time evaluation on live user queries using **LLM-as-a-Judge** (evaluating correctness, helpfulness, and toxicity on production traffic).

---

## 📂 Included Resources

- **[`bonus_unit2_observability.ipynb`](bonus_unit2_observability.ipynb)**: Official interactive Google Colab / Jupyter notebook demonstrating `SmolagentsInstrumentor`, Langfuse dashboard traces, and GSM8K offline testing.
- **[`observability_agent.py`](observability_agent.py)**: Standalone Python script featuring trace lifecycle management, cost/latency calculation, LLM judge scoring, user feedback recording, and benchmark evaluation.

---

## 🚀 How to Run

Run the standalone observability agent script:
```bash
python observability_agent.py
```
To enable live telemetry with Langfuse Cloud, set:
```bash
export LANGFUSE_PUBLIC_KEY="pk-lf-..."
export LANGFUSE_SECRET_KEY="sk-lf-..."
export LANGFUSE_HOST="https://cloud.langfuse.com"
```
