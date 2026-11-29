import csv
import re
from pprint import pprint

# Constants ===========================
TOTAL_CARD_COUNT = 371


# Classes ========================================================
class Action:
    def __init__(self):
        self.action_str = "" 
        self.allowed_targets = [False, False, False, False, False]
        self.current_energy_cost = 1
        self.card_id = 0
        self.hand_slot = 0
    
    def parse_action(self, input_str: str):
        # print("Parsing Card:", input_str)
        data = parse_card(input_str)
        # pprint(data)
        self.action_str = input_str
        self.current_energy_cost = int(data["energy_cost"])
        self.hand_slot = int(data["hand_slot"])
        self.card_id = int(data["card_id"])
        self.allowed_targets = data["targets"]
        

# Functions ============================================================

# data dict to input array values in range (0,1)
"""
    Input array breakdown:
    #           Item(s)                                                 Notes
    Player Stuff:
    0           Current Player HP / Player Max HP                       
    1           Player Max HP / 80                                      For scenarios where Plaayer Max HP Changes from default. 80 is the default
    2           min(9, Player Energy) / 3                               Default is 3 energy. Very Rarely will ggo above 9
    3           sum(Incoming Damage-Current Block) / Player HP          Measure for how much Current HP is being lost
    Enemy Stuff:
    4           Enemy HP+Block / Enemy Max HP                           0 if no enemy in slot
    5-70        Enemy ID Indictor                                       1 if enemy id matches, 0 otherwise. 66 enemy types (id=0 is none)
    There are 5 max enemy slots. Do 5-71 (67 total inputs) 4 more times
    71          Enemy #2 HP info
    72-137      Enemy #2 Type
    138         Enemy #3 HP info
    139-204     Enemy #3 Type
    205         Enemy #4 HP info
    206-271     Enemy #4 Type
    272         Enemy #5 HP Info
    338         Enemy #5 Types     
    Hand:
    329-708     # of card type in hand / 10                             Divide by 10 to nomalize based off max hand size (10). One input for all 370 cards (id=0 is none)
                                                                        NOTE: we dont need card id=0 being nothing since we handle counts anyway. Do card_id-1

"""
"""
{'Enemies': [{'block': 0,
              'hp': 23,
              'index': 0,
              'maxHp': 23,
              'moveHistory': {'current': 'FUNGI_BEAST_BITE',
                              'previous': 'INVALID'},
              'name': 'FUNGI_BEAST'},
             {'block': 0,
              'hp': 28,
              'index': 1,
              'maxHp': 28,
              'moveHistory': {'current': 'FUNGI_BEAST_GROW',
                              'previous': 'INVALID'},
              'name': 'FUNGI_BEAST'}],
 'player': {'block': 0, 'energy': 3, 'hp': 38, 'maxEnergy': 3, 'maxHp': 80}}
"""


PLAYER_INPUTS = 4
MONSTER_INPUTS = 67
MONSTER_COUNT = 5
CARD_INPUTS = 370

PLAYER_INPUT_OFFSET = 0
MONSTER_1_OFFSET = PLAYER_INPUT_OFFSET + PLAYER_INPUTS
MONSTER_2_OFFSET = MONSTER_1_OFFSET + MONSTER_INPUTS
MONSTER_3_OFFSET = MONSTER_2_OFFSET + MONSTER_INPUTS
MONSTER_4_OFFSET = MONSTER_3_OFFSET + MONSTER_INPUTS
MONSTER_5_OFFSET = MONSTER_4_OFFSET + MONSTER_INPUTS
HAND_OFFSET = MONSTER_5_OFFSET + MONSTER_INPUTS

def state_to_input_array(battle_context: dict, player_hand: list[Action]) -> list[float]:
    # print(" >> Creating input array << ")
    features = [0.0] * (HAND_OFFSET + CARD_INPUTS)

    features[PLAYER_INPUT_OFFSET + 0] = battle_context["player"]["hp"] / battle_context["player"]["maxHp"]
    features[PLAYER_INPUT_OFFSET + 1] = battle_context["player"]["maxHp"] / 80.0
    features[PLAYER_INPUT_OFFSET + 2] = min(9, battle_context["player"]["energy"]) / 3
    # features[PLAYER_INPUT_OFFSET + 3] # inc damage-block  /  hp
    # pprint(battle_context)

    features[MONSTER_1_OFFSET] = (battle_context["Enemies"][0]["hp"] + 
                                  battle_context["Enemies"][0]["block"]) / battle_context["Enemies"][0]["maxHp"]
    features[MONSTER_2_OFFSET] = (battle_context["Enemies"][1]["hp"] + 
                                battle_context["Enemies"][1]["block"]) / battle_context["Enemies"][1]["maxHp"]
    features[MONSTER_3_OFFSET] = (battle_context["Enemies"][2]["hp"] + 
                                battle_context["Enemies"][2]["block"]) / battle_context["Enemies"][2]["maxHp"]
    features[MONSTER_4_OFFSET] = (battle_context["Enemies"][3]["hp"] + 
                                battle_context["Enemies"][3]["block"]) / battle_context["Enemies"][3]["maxHp"]
    features[MONSTER_5_OFFSET] = (battle_context["Enemies"][4]["hp"] + 
                                battle_context["Enemies"][4]["block"]) / battle_context["Enemies"][4]["maxHp"]

    features[MONSTER_1_OFFSET + battle_context["Enemies"][0]["id"] + 1] = 1
    features[MONSTER_2_OFFSET + battle_context["Enemies"][1]["id"] + 1] = 1
    features[MONSTER_3_OFFSET + battle_context["Enemies"][2]["id"] + 1] = 1
    features[MONSTER_4_OFFSET + battle_context["Enemies"][3]["id"] + 1] = 1
    features[MONSTER_5_OFFSET + battle_context["Enemies"][4]["id"] + 1] = 1

    
    for h in player_hand:
        features[HAND_OFFSET + h.card_id] += 0.1 # add 0.1 because each card is 1/10 of the hand


    return []


"""

    Output Action Breakdown:
    #           Item(s)                                                 Notes
    0-369       Play card by ID on enemy in slot 0                      370 different cards
    Sicne there are 5 enemy slots, repeat 5 times
    370-739     Play card by ID on enemy in slot 1
    740-1109    Play card by ID on enemy in slot 2
    1110-1479   Play card by ID on enemy in slot 3
    1480-1849   Play card by ID on enemy in slot 4
"""

def state_to_output_mask(battle_context, player_hand) -> list[bool]:

    return []
    pass


def card_enemy_to_output(card_id: int, enemy_slot: int) -> int:
    return (enemy_slot * CARD_INPUTS) + card_id

# Parse battle context --------
PLAYER_RE = re.compile(
    r"hp:\((\d+)/(\d+)\)\s+"
    r"energy:\((\d+)/(\d+)\)\s+"
    r"block:\((\d+)\)"
)

ENEMY_RE = re.compile(
    r"\{\s*(\d+)\s+(\S+)\s+"
    r"hp:\((\d+)/(\d+)\)\s+"
    r"id:(\d+)\s+"
    r"block:\((\d+)\).*?"
    r"moveHistory:\s*\{\s*([^,}]+)\s*,\s*([^}]+)\}"
)

def parse_battle(lines: list[str]) -> dict:
    result = {
        "player": None,
        "Enemies": [],
    }

    for line in lines:
        player_match = PLAYER_RE.search(line)
        if player_match:
            hp, max_hp, energy, max_energy, block = map(
                int, player_match.groups()
            )
            result["player"] = {
                "hp": hp,
                "maxHp": max_hp,
                "energy": energy,
                "maxEnergy": max_energy,
                "block": block,
            }
            continue

        enemy_match = ENEMY_RE.search(line)
        if enemy_match:
            index, name, hp, max_hp, enemy_id, block, current, previous = (
                enemy_match.groups()
            )
            result["Enemies"].append({
                "index": int(index),
                "name": name,
                "hp": int(hp),
                "maxHp": int(max_hp),
                "id": int(enemy_id),
                "block": int(block),
                "moveHistory": {
                    "current": current.strip(),
                    "previous": previous.strip(),
                },
            })

    return result


def parse_card(text):
    # Split off the optional list of target indices after the closing parenthesis.
    match = re.fullmatch(r"\s*([^:]+):\s*\((.*?)\)\s*(?:,\s*(.*))?\s*", text)
    if not match:
        raise ValueError(f"Invalid input: {text!r}")

    hand_slot, fields, target_text = match.groups()
    values = next(csv.reader([fields], skipinitialspace=True))

    if len(values) != 4:
        raise ValueError("Expected four values inside the parentheses")

    targets = [False] * 5
    if target_text:
        for item in target_text.split():
            index = int(item)
            if not 0 <= index < 5:
                raise ValueError(f"Target index out of range: {index}")
            targets[index] = True

    return {
        "hand_slot": hand_slot.strip(),
        "card_id": values[1].strip(),
        "energy_cost": values[3].strip(),
        "targets": targets,
    }