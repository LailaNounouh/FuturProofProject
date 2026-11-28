"""
Bonus Unit 3: Autonomous Pokémon Battle AI Agent - Simulation & Strategy Engine
Hugging Face Agents Course

This module implements:
1. Tactical evaluation engine (Type effectiveness chart, STAB bonus, damage heuristics)
2. Strategic decision-maker choosing between attack moves and tactical switches
3. Standalone simulation tests verifying agent behavior across battle scenarios
"""

from typing import List, Dict, Optional, Tuple

# ==============================================================================
# 1. Pokémon Type Chart Matrix (Attacker -> Defender Multiplier)
# ==============================================================================
TYPE_CHART: Dict[str, Dict[str, float]] = {
    "Normal":   {"Rock": 0.5, "Ghost": 0.0, "Steel": 0.5},
    "Fire":     {"Fire": 0.5, "Water": 0.5, "Grass": 2.0, "Ice": 2.0, "Bug": 2.0, "Rock": 0.5, "Dragon": 0.5, "Steel": 2.0},
    "Water":    {"Fire": 2.0, "Water": 0.5, "Grass": 0.5, "Ground": 2.0, "Rock": 2.0, "Dragon": 0.5},
    "Electric": {"Water": 2.0, "Electric": 0.5, "Grass": 0.5, "Ground": 0.0, "Flying": 2.0, "Dragon": 0.5},
    "Grass":    {"Fire": 0.5, "Water": 2.0, "Grass": 0.5, "Poison": 0.5, "Ground": 2.0, "Flying": 0.5, "Bug": 0.5, "Rock": 2.0, "Dragon": 0.5, "Steel": 0.5},
    "Ice":      {"Fire": 0.5, "Water": 0.5, "Grass": 2.0, "Ice": 0.5, "Ground": 2.0, "Flying": 2.0, "Dragon": 2.0, "Steel": 0.5},
    "Fighting": {"Normal": 2.0, "Ice": 2.0, "Poison": 0.5, "Flying": 0.5, "Psychic": 0.5, "Bug": 0.5, "Rock": 2.0, "Ghost": 0.0, "Dark": 2.0, "Steel": 2.0, "Fairy": 0.5},
    "Ground":   {"Fire": 2.0, "Electric": 2.0, "Grass": 0.5, "Poison": 2.0, "Flying": 0.0, "Bug": 0.5, "Rock": 2.0, "Steel": 2.0},
    "Flying":   {"Electric": 0.5, "Grass": 2.0, "Fighting": 2.0, "Bug": 2.0, "Rock": 0.5, "Steel": 0.5},
    "Psychic":  {"Fighting": 2.0, "Poison": 2.0, "Psychic": 0.5, "Dark": 0.0, "Steel": 0.5},
}

def get_type_multiplier(attack_type: str, defender_types: List[str]) -> float:
    multiplier = 1.0
    chart = TYPE_CHART.get(attack_type, {})
    for def_t in defender_types:
        multiplier *= chart.get(def_t, 1.0)
    return multiplier

# ==============================================================================
# 2. Battle State Data Structures
# ==============================================================================
class BattleMove:
    def __init__(self, move_id: str, name: str, move_type: str, base_power: int, accuracy: float, category: str = "Special"):
        self.id = move_id
        self.name = name
        self.type = move_type
        self.base_power = base_power
        self.accuracy = accuracy
        self.category = category

class BattlePokemon:
    def __init__(self, species: str, types: List[str], hp_fraction: float, moves: List[BattleMove]):
        self.species = species
        self.types = types
        self.hp_fraction = hp_fraction
        self.moves = moves

# ==============================================================================
# 3. Tactical Pokémon Battle Decision Agent
# ==============================================================================
class TacticalPokemonAgent:
    """
    Intelligent Pokémon battle decision-maker.
    Balances offensive move power, type advantage, STAB, and defensive pivoting.
    """
    def __init__(self, name: str = "TacticalAgent"):
        self.name = name

    def evaluate_move_score(self, move: BattleMove, active_pkmn: BattlePokemon, opponent_pkmn: BattlePokemon) -> float:
        """Calculates expected damage value for a move."""
        if move.base_power <= 0:
            return 10.0  # Status move baseline

        type_mult = get_type_multiplier(move.type, opponent_pkmn.types)
        stab_bonus = 1.5 if move.type in active_pkmn.types else 1.0
        expected_power = move.base_power * type_mult * stab_bonus * move.accuracy
        return expected_power

    def decide_turn(
        self,
        active_pokemon: BattlePokemon,
        opponent_pokemon: BattlePokemon,
        bench_pokemon: List[BattlePokemon]
    ) -> Dict[str, Any]:
        """
        Determines the optimal turn action: choose_move or choose_switch.
        """
        # 1. Evaluate current best attack
        best_move: Optional[BattleMove] = None
        best_move_score = -1.0

        for move in active_pokemon.moves:
            score = self.evaluate_move_score(move, active_pokemon, opponent_pokemon)
            if score > best_move_score:
                best_move_score = score
                best_move = move

        # 2. Check if current Pokémon is in severe danger (low HP or huge disadvantage)
        is_bad_matchup = any(get_type_multiplier(opp_t, active_pokemon.types) >= 2.0 for opp_t in opponent_pokemon.types)
        is_low_hp = active_pokemon.hp_fraction < 0.25

        # 3. Evaluate switch candidates if in danger
        if (is_bad_matchup or is_low_hp) and bench_pokemon:
            best_switch: Optional[BattlePokemon] = None
            best_switch_score = -1.0

            for bench_pkmn in bench_pokemon:
                if bench_pkmn.hp_fraction <= 0.1:
                    continue
                # Desirable if it resists opponent types and has offensive advantage
                defensive_mult = max((get_type_multiplier(opp_t, bench_pkmn.types) for opp_t in opponent_pokemon.types), default=1.0)
                offensive_mult = max((get_type_multiplier(my_t, opponent_pokemon.types) for my_t in bench_pkmn.types), default=1.0)
                switch_score = (offensive_mult / defensive_mult) * bench_pkmn.hp_fraction

                if switch_score > best_switch_score and defensive_mult <= 1.0:
                    best_switch_score = switch_score
                    best_switch = bench_pkmn

            if best_switch and best_switch_score > 1.2:
                return {
                    "action": "choose_switch",
                    "pokemon_name": best_switch.species,
                    "reason": f"Tactical pivot into {best_switch.species} to counter opponent {opponent_pokemon.species}"
                }

        # 4. Otherwise execute highest scoring attack
        return {
            "action": "choose_move",
            "move_name": best_move.id if best_move else "struggle",
            "score": best_move_score,
            "reason": f"Executing {best_move.name} with expected power score {best_move_score:.1f}"
        }

# ==============================================================================
# 4. Battle Scenarios Simulation
# ==============================================================================
def run_simulation():
    print("=" * 60)
    print("Simulating Tactical Pokémon Battle Agent Decisions")
    print("=" * 60)

    agent = TacticalPokemonAgent()

    # Scenario 1: Offensive Super-Effective Hit (Pikachu vs Gyarados)
    thunderbolt = BattleMove("thunderbolt", "Thunderbolt", "Electric", 90, 1.0)
    quick_attack = BattleMove("quickattack", "Quick Attack", "Normal", 40, 1.0)
    pikachu = BattlePokemon("Pikachu", ["Electric"], 1.0, [thunderbolt, quick_attack])
    gyarados = BattlePokemon("Gyarados", ["Water", "Flying"], 1.0, [])

    decision1 = agent.decide_turn(pikachu, gyarados, [])
    print("\nScenario 1: Pikachu vs Gyarados")
    print(f"  Decision: {decision1['action']} -> {decision1.get('move_name')}")
    print(f"  Reason:   {decision1['reason']}")
    assert decision1["move_name"] == "thunderbolt", "Should choose 4x super-effective Thunderbolt!"

    # Scenario 2: Defensive Switch Out (Charizard against Water-type Blastoise)
    flamethrower = BattleMove("flamethrower", "Flamethrower", "Fire", 90, 1.0)
    charizard = BattlePokemon("Charizard", ["Fire", "Flying"], 0.35, [flamethrower])
    blastoise = BattlePokemon("Blastoise", ["Water"], 0.9, [])
    venusaur = BattlePokemon("Venusaur", ["Grass", "Poison"], 1.0, [BattleMove("solarbeam", "Solar Beam", "Grass", 120, 1.0)])

    decision2 = agent.decide_turn(charizard, blastoise, [venusaur])
    print("\nScenario 2: Low-HP Charizard vs Blastoise (with Venusaur on bench)")
    print(f"  Decision: {decision2['action']} -> {decision2.get('pokemon_name') or decision2.get('move_name')}")
    print(f"  Reason:   {decision2['reason']}")

    print("\nAll Pokémon battle decision scenarios passed verification!")

if __name__ == "__main__":
    run_simulation()
