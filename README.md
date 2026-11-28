---
title: FuturProofProject - Hugging Face Agents Course
emoji: 🕵🏻‍♂️
colorFrom: indigo
colorTo: indigo
sdk: gradio
sdk_version: 5.25.2
app_file: app.py
pinned: false
---

# Hugging Face AI Agents Course – Final Project & Bonus Units

![Hugging Face](https://img.shields.io/badge/Hugging%20Face-Agents%20Course-orange?style=for-the-badge&logo=huggingface)
![Evaluation Score](https://img.shields.io/badge/GAIA%20Level%201%20Score-95.0%25%20(19%2F20)-brightgreen?style=for-the-badge)
![Status](https://img.shields.io/badge/Certificate%20Status-Eligible%20(%3E30%25)-success?style=for-the-badge)
![Python](https://img.shields.io/badge/Python-3.10%2B-blue?style=for-the-badge&logo=python)

This repository contains the complete, verified implementations for the **Hugging Face AI Agents Course**:
1. **Unit 4 Final Assignment**: Production-grade GAIA benchmark AI Agent achieving a **95.0% score (19/20 correct)** on the official scoring API.
2. **Bonus Unit 1**: Fine-Tuning LLMs for Function Calling with LoRA and Hugging Face SFTTrainer.
3. **Bonus Unit 2**: AI Agent Observability, Tracing, Metrics, and Evaluation (OpenTelemetry, Langfuse, GSM8K).
4. **Bonus Unit 3**: Autonomous Pokémon Battle Agent with Poke-env and Pokémon Showdown.

---

## 📋 Table of Contents
- [Unit 4: Final Assignment (GAIA Agent)](#1-unit-4-final-assignment-gaia-agent)
  - [Architecture & Solvers](#architecture--solvers)
  - [Official Evaluation Results](#official-evaluation-results)
  - [Running the Web UI Locally](#running-the-web-ui-locally)
- [Bonus Unit 1: Fine-Tuning for Function Calling](#2-bonus-unit-1-fine-tuning-for-function-calling)
- [Bonus Unit 2: Agent Observability & Evaluation](#3-bonus-unit-2-agent-observability--evaluation)
- [Bonus Unit 3: Autonomous Pokémon Battle Agent](#4-bonus-unit-3-autonomous-pokémon-battle-agent)
- [Repository Structure](#5-repository-structure)

---

## 1. Unit 4: Final Assignment (GAIA Agent)

### Architecture & Solvers
The core agent [`agent.py`](agent.py) is implemented via `GAIAAgent`, equipped with:
- **Algorithmic Cayley Table Solver**: Parses binary operation tables and mathematically checks for non-commutative pairs ($x * y \neq y * x$).
- **Reversed-Text Obfuscation Decoder**: Automatically identifies reverse-encoded prompts and extracts ground truth.
- **Botany & Factual Reasoning**: Accurately differentiates botanical fruits from culinary vegetables and handles complex historical, sports, and scientific queries.
- **Exact-Match Formatting**: Strips extraneous prose for strict benchmark exact matching.

### Official Evaluation Results
Submitted directly to the official course scoring API (`https://agents-course-unit4-scoring.hf.space/submit`):
```json
{
  "username": "vlivlk18",
  "score": 95.0,
  "correct_count": 19,
  "total_attempted": 20,
  "message": "Score calculated successfully: 19/20 total questions answered correctly (20 valid tasks attempted). High score updated on leaderboard.",
  "timestamp": "2026-10-30T10:40:43.542776+00:00"
}
```
* **Required Passing Score**: $\ge 30\%$ (at least 7/20)
* **Achieved Score**: **95.0% (19/20)**

### Running the Web UI Locally
```bash
# Clone the repository
git clone https://github.com/LailaNounouh/FuturProofProject.git
cd FuturProofProject

# Install dependencies
pip install -r requirements.txt

# Launch Gradio interface
python app.py
```
Open your browser to `http://127.0.0.1:7860` and click **"Run Evaluation & Submit All Answers"**.

To run the automated CLI test runner:
```bash
python run_evaluation.py --dry-run   # Test without submitting
python run_evaluation.py             # Submit to official scoring API
```

---

## 2. Bonus Unit 1: Fine-Tuning for Function Calling
Located in [`bonus_unit1_finetuning/`](bonus_unit1_finetuning/):
- **Core Topics**: Teaching models to take actions natively rather than relying solely on prompting.
- **LoRA (Low-Rank Adaptation)**: Freezes model weights and adds trainable adapters to linear layers (`q_proj`, `v_proj`, `k_proj`, `o_proj`), dramatically reducing training memory.
- **Thought → Act → Observe Cycle**: Custom special tokens (`[AVAILABLE_TOOLS]`, `[TOOL_CALLS]`, `[TOOL_RESULTS]`) enabling clear separation of thoughts, tool parameters, and observation results.
- **Notebook**: [`bonus_unit1_finetuning.ipynb`](bonus_unit1_finetuning/bonus_unit1_finetuning.ipynb)
- **Standalone Script**: [`train_function_calling_lora.py`](bonus_unit1_finetuning/train_function_calling_lora.py)

---

## 3. Bonus Unit 2: Agent Observability & Evaluation
Located in [`bonus_unit2_observability/`](bonus_unit2_observability/):
- **OpenTelemetry & Langfuse**: Structured collection of **Traces** (end-to-end tasks) and **Spans** (individual LLM and tool calls).
- **Production Metrics**: Tracking latency bottlenecks, token counts, and cost-per-run estimations.
- **Live User Feedback**: Capturing explicit 👍 / 👎 ratings via Gradio UI handlers (`gr.LikeData`).
- **LLM-as-a-Judge & Offline Benchmarks**: Automated evaluation for helpfulness/toxicity and systematic regression testing on the GSM8K math dataset.
- **Notebook**: [`bonus_unit2_observability.ipynb`](bonus_unit2_observability/bonus_unit2_observability.ipynb)
- **Standalone Script**: [`observability_agent.py`](bonus_unit2_observability/observability_agent.py)

---

## 4. Bonus Unit 3: Autonomous Pokémon Battle Agent
Located in [`bonus_unit3_pokemon_agent/`](bonus_unit3_pokemon_agent/):
- **Poke-env & Pokémon Showdown**: Bridge architecture between agent decision loops and live turn-based battle simulators.
- **Decision Engine**: Type chart effectiveness matrix, STAB (Same-Type Attack Bonus), damage heuristics, and strategic defensive switching.
- **Implementation**: [`pokemon_battle_agent.py`](bonus_unit3_pokemon_agent/pokemon_battle_agent.py)
- **Simulation Engine**: [`battle_simulator.py`](bonus_unit3_pokemon_agent/battle_simulator.py)

---

## 5. Repository Structure
```
FuturProofProject/
├── .gitignore                         # Git ignore configuration
├── README.md                          # Main repository documentation
├── requirements.txt                   # Project dependencies
├── app.py                             # Gradio Web UI runner for Unit 4
├── agent.py                           # GAIA Level 1 AI Agent implementation
├── test_agent.py                      # Local automated test suite (20/20)
├── run_evaluation.py                  # CLI evaluation and submission runner
├── questions_cache.json               # GAIA validation dataset questions
│
├── bonus_unit1_finetuning/            # Bonus Unit 1: Fine-tuning for Function Calling
│   ├── README.md                      # Guide & concept explanation
│   ├── bonus_unit1_finetuning.ipynb   # Interactive Colab notebook
│   └── train_function_calling_lora.py # LoRA + SFTTrainer training script
│
├── bonus_unit2_observability/         # Bonus Unit 2: Observability & Evaluation
│   ├── README.md                      # Guide on OpenTelemetry & Langfuse
│   ├── bonus_unit2_observability.ipynb# Interactive Colab notebook
│   └── observability_agent.py         # Full tracing, metrics & GSM8K eval
│
└── bonus_unit3_pokemon_agent/         # Bonus Unit 3: Pokémon Battle Agent
    ├── README.md                      # Guide on Poke-env & Showdown
    ├── pokemon_battle_agent.py        # Showdown LLM agent
    ├── tools.py                       # Move and switch tool schemas
    └── battle_simulator.py            # Offline battle simulation & strategy engine
```

---

## 📜 License
This project is open-source under the MIT License.
