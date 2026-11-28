"""
Bonus Unit 1: Fine-Tuning LLMs for Function Calling with LoRA & SFTTrainer
Hugging Face Agents Course

This script demonstrates end-to-end fine-tuning of an instruction-tuned model
(such as google/gemma-2-2b-it) to master tool use and function calling using
Low-Rank Adaptation (LoRA) and Hugging Face SFTTrainer.
"""

import os
import json
from dataclasses import dataclass, field
from typing import Optional, List, Dict, Any

# Graceful imports for both local environment and Colab/GPU clusters
try:
    import torch
    from transformers import AutoTokenizer, AutoModelForCausalLM, TrainingArguments
    from peft import LoraConfig, get_peft_model, TaskType
    from trl import SFTTrainer
    HAS_TORCH_DEPS = True
except ImportError:
    HAS_TORCH_DEPS = False

# ==============================================================================
# 1. Configuration & Special Tokens
# ==============================================================================
BASE_MODEL_NAME = "google/gemma-2-2b-it"

SPECIAL_TOKENS = {
    "additional_special_tokens": [
        "[AVAILABLE_TOOLS]",
        "[/AVAILABLE_TOOLS]",
        "[TOOL_CALLS]",
        "[TOOL_RESULTS]",
        "[/TOOL_RESULTS]",
    ]
}

# ==============================================================================
# 2. Sample Function-Calling Dataset
# ==============================================================================
SAMPLE_TRAINING_DATA = [
    {
        "tools": [
            {
                "name": "get_weather",
                "description": "Retrieve current weather conditions for a specified city.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "city": {"type": "string", "description": "Name of the city"},
                        "unit": {"type": "string", "enum": ["celsius", "fahrenheit"], "default": "celsius"}
                    },
                    "required": ["city"]
                }
            },
            {
                "name": "get_flight_status",
                "description": "Check the flight status for a given flight number.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "flight_number": {"type": "string", "description": "e.g., AF123"}
                    },
                    "required": ["flight_number"]
                }
            }
        ],
        "conversations": [
            {"role": "user", "content": "What is the weather in Brussels right now?"},
            {
                "role": "assistant",
                "thought": "The user is asking for the current weather in Brussels. I should check the available tools and call get_weather with city='Brussels'.",
                "tool_call": {
                    "name": "get_weather",
                    "arguments": {"city": "Brussels", "unit": "celsius"}
                }
            },
            {
                "role": "tool",
                "name": "get_weather",
                "content": json.dumps({"temperature": 14, "condition": "Partly Cloudy", "humidity": 78})
            },
            {
                "role": "assistant",
                "content": "The weather in Brussels is currently 14°C and partly cloudy with 78% humidity."
            }
        ]
    },
    {
        "tools": [
            {
                "name": "calculate_currency",
                "description": "Convert currency amounts based on current exchange rates.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "amount": {"type": "number"},
                        "from_currency": {"type": "string"},
                        "to_currency": {"type": "string"}
                    },
                    "required": ["amount", "from_currency", "to_currency"]
                }
            }
        ],
        "conversations": [
            {"role": "user", "content": "How much is 250 EUR in USD?"},
            {
                "role": "assistant",
                "thought": "I need to convert 250 EUR to USD. I will call the calculate_currency tool with amount=250, from='EUR', to='USD'.",
                "tool_call": {
                    "name": "calculate_currency",
                    "arguments": {"amount": 250, "from_currency": "EUR", "to_currency": "USD"}
                }
            },
            {
                "role": "tool",
                "name": "calculate_currency",
                "content": json.dumps({"converted_amount": 272.50, "rate": 1.09})
            },
            {
                "role": "assistant",
                "content": "250 EUR is equal to approximately 272.50 USD (at an exchange rate of 1.09)."
            }
        ]
    }
]

# ==============================================================================
# 3. Chat Formatting with Special Tokens
# ==============================================================================
def format_sample(example: Dict[str, Any]) -> str:
    """Formats tools and multi-turn conversations into the special token structure."""
    formatted_text = ""

    # Add available tools block
    if "tools" in example and example["tools"]:
        formatted_text += "[AVAILABLE_TOOLS]\n"
        formatted_text += json.dumps(example["tools"], indent=2) + "\n"
        formatted_text += "[/AVAILABLE_TOOLS]\n\n"

    # Add conversation history
    for msg in example["conversations"]:
        role = msg["role"]
        if role == "user":
            formatted_text += f"<start_of_turn>user\n{msg['content']}<end_of_turn>\n"
        elif role == "assistant":
            formatted_text += "<start_of_turn>assistant\n"
            if "thought" in msg:
                formatted_text += f"<thought>{msg['thought']}</thought>\n"
            if "tool_call" in msg:
                formatted_text += "[TOOL_CALLS]\n"
                formatted_text += json.dumps(msg["tool_call"]) + "\n"
            if "content" in msg:
                formatted_text += f"{msg['content']}\n"
            formatted_text += "<end_of_turn>\n"
        elif role == "tool":
            formatted_text += f"[TOOL_RESULTS]\n{msg['content']}\n[/TOOL_RESULTS]\n"

    return formatted_text

# ==============================================================================
# 4. Training Pipeline Setup
# ==============================================================================
def setup_training(output_dir: str = "./gemma-function-calling-lora"):
    print("=" * 60)
    print("Fine-Tuning Gemma for Function Calling with LoRA")
    print("=" * 60)

    formatted_samples = [format_sample(item) for item in SAMPLE_TRAINING_DATA]
    print(f"Prepared {len(formatted_samples)} formatted training samples.")

    if not HAS_TORCH_DEPS:
        print("\n[NOTE] PyTorch/Transformers not installed in current local CPU environment.")
        print("This training script is designed to run in Google Colab (with GPU runtime) or Linux/WSL.")
        print("To run in Colab, open the included 'bonus_unit1_finetuning.ipynb' notebook.")
        return {"samples": formatted_samples}

    # Load Tokenizer & add special tokens
    print(f"Loading tokenizer: {BASE_MODEL_NAME}...")
    tokenizer = AutoTokenizer.from_pretrained(BASE_MODEL_NAME)
    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token
    num_added = tokenizer.add_special_tokens(SPECIAL_TOKENS)
    print(f"Added {num_added} special tokens for function calling.")

    lora_config = LoraConfig(
        r=16,
        lora_alpha=32,
        target_modules=["q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"],
        lora_dropout=0.05,
        bias="none",
        task_type=TaskType.CAUSAL_LM,
    )

    training_args = TrainingArguments(
        output_dir=output_dir,
        per_device_train_batch_size=1,
        gradient_accumulation_steps=4,
        warmup_steps=5,
        max_steps=30,
        learning_rate=2e-4,
        fp16=torch.cuda.is_available(),
        logging_steps=5,
        save_strategy="steps",
        save_steps=15,
        optim="adamw_torch",
        report_to="none"
    )

    return {
        "tokenizer": tokenizer,
        "lora_config": lora_config,
        "training_args": training_args,
        "samples": formatted_samples
    }

if __name__ == "__main__":
    setup = setup_training()
    sample_preview = setup["samples"][0]
    print("\n--- Formatted Sample Preview ---")
    print(sample_preview[:400] + "\n...")
