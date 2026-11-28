# Bonus Unit 1: Fine-Tuning LLMs for Function Calling

This module covers the principles and implementation of fine-tuning large language models to master function calling and tool invocation using **LoRA (Low-Rank Adaptation)** and **Hugging Face SFTTrainer**.

---

## 🎯 Key Concepts

### 1. Function Calling vs. Prompt-Based Tool Use
- **Unit 1 Approach**: Relied purely on system prompts and instruction-following to parse JSON. Prone to formatting hallucination and schema errors.
- **Bonus Unit 1 Approach**: The model is **explicitly trained** on tool schemas and the **Thought → Act → Observe** cycle. The model learns to generate exact function calls and decode tool observations natively.

### 2. Special Tokens for Function Calling
Special tokens delineate internal thoughts, actions, and observations:
- `[AVAILABLE_TOOLS]` / `[/AVAILABLE_TOOLS]`: Encloses the JSON schema of tools the model can choose from.
- `[TOOL_CALLS]`: Emitted by the model when it decides to execute a function call (Action).
- `[TOOL_RESULTS]` / `[/TOOL_RESULTS]`: Injected into the context when the environment or tool execution returns data (Observation).
- `<thought>` / `</thought>`: Encourages chain-of-thought deliberation prior to taking an action.

### 3. LoRA (Low-Rank Adaptation)
- Freezes base model weights and trains low-rank decomposition matrices ($W = W_0 + B \times A$) on linear layers (`q_proj`, `v_proj`, `k_proj`, `o_proj`).
- Reduces trainable parameters by over 90%, drastically reducing memory requirements and making fine-tuning feasible on consumer GPUs or Google Colab free tiers.

---

## 📂 Included Resources

- **[`bonus_unit1_finetuning.ipynb`](bonus_unit1_finetuning.ipynb)**: Complete Google Colab / Jupyter notebook walking through the dataset creation, tokenization, LoRA adapter setup, SFT training loop, and tool execution test.
- **[`train_function_calling_lora.py`](train_function_calling_lora.py)**: Modular Python script for automated training and dataset formatting.

---

## 🚀 How to Run

1. Open `bonus_unit1_finetuning.ipynb` in [Google Colab](https://colab.research.google.com/) with a free T4 GPU runtime.
2. Or run locally:
   ```bash
   python train_function_calling_lora.py
   ```
