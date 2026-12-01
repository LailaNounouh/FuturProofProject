# Bonus Unit 3: Autonomous Pokémon Battle AI Agent

This module explores the integration of **Autonomous AI Agents in gaming** using **Poke-env**, **Pokémon Showdown**, and LLM function-calling architectures.

---

## 🎯 Key Concepts

### 1. From Scripted NPCs to Agentic AI
- **Scripted NPCs**: Static, reactive entities following deterministic decision trees.
- **LLM Dialogue**: Great for dynamic conversation, but typically static in game state evolution.
- **Agentic AI**: Autonomous actors that perceive the battle state, evaluate threats, formulate multi-turn strategies, and execute game actions (`choose_move`, `choose_switch`).

### 2. The Real-Time Latency Challenge
- Real-time games (e.g. Doom, platformers) demand 30–60 actions per second, which exceeds contemporary LLM inference latency.
- Turn-based strategy games (like Pokémon) provide the ideal testbed, allowing sufficient deliberation time for reasoning and tactical tool invocation.

### 3. Architecture & Building Blocks
- **Poke-env**: Python environment interface connecting reinforcement learning and LLM agents to Pokémon Showdown.
- **Pokémon Showdown**: Open-source battle simulator rendering live turns, weather conditions, hazards, and stat boosts.
- **LLMAgentBase**: Core bridge class parsing the active Pokémon, opponent stats, available moves, and switch targets into structured representations for the model.
- **Tools Schema (`tools.py`)**: Defines standard JSON function schemas for:
  - `choose_move(move_name)`
  - `choose_switch(pokemon_name)`

---

## 📂 Included Resources

- **[`pokemon_battle_agent.py`](pokemon_battle_agent.py)**: The full async agent implementation connecting to Pokémon Showdown using OpenAI / LLM function calling.
- **[`tools.py`](tools.py)**: The standard tool definitions for Pokémon Showdown actions.
- **[`battle_simulator.py`](battle_simulator.py)**: Standalone tactical simulation engine featuring type effectiveness calculation, STAB bonuses, damage heuristics, and strategic switching logic.

---

## 📸 Visual Artifacts & Screenshots

### 1. Pokémon Showdown Arena & AI Thought-Act-Observe HUD
![Showdown Arena Battle](screenshots/bonus3_showdown_arena_battle.png)

### 2. Tactical Simulation & Heuristic Verification in Terminal
![Terminal Simulation Output](screenshots/bonus3_terminal_battle_simulator.png)

### 3. Agent Architecture & Function Calling Implementation (VS Code)
![VS Code Architecture](screenshots/bonus3_vscode_architecture.png)

### 4. Heuristic Decision Engine & Pivoting Workflow
![Heuristic Decision Workflow](screenshots/bonus3_heuristic_decision_architecture.png)


Test the tactical decision engine and scenario simulator locally:
```bash
python battle_simulator.py
```

To run the live battle agent on the Hugging Face Pokémon Showdown server:
1. Set `OPENAI_API_KEY` (or configure an open-source LLM endpoint).
2. Run the Showdown client loop in `pokemon_battle_agent.py`.
3. Challenge the agent on the live arena at `https://huggingface.co/spaces/PShowdown/pokemon_agents`.
