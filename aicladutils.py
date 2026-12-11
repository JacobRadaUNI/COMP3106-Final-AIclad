import csv
import logging
import re
from pprint import pprint

import aicladcards
from aicladmonstermoves import get_damage

# Constants ===========================
TOTAL_CARD_COUNT = 371
PLAYER_INPUTS = 5
MONSTER_INPUTS = 67
MONSTER_COUNT = 5
CARD_INPUTS = 370

# Classes ========================================================
class Action:
    def __init__(self):
        self.action_str = "" 
        self.allowed_targets = [False, False, False, False, False]
        self.current_energy_cost = 1
        self.card_id = 0
        self.hand_slot = 0
        self.targeting = True

        def __init__(self, action_str, curr_energy, card_id, slot):
            self.action_str = action_str
            self.allowed_targets = [False, False, False, False, False]
            self.current_energy_cost = curr_energy
            self.card_id = card_id
            self.hand_slot = slot
    
    def parse_action(self, input_str: str):
        # print("Parsing Card:", input_str)
        
        # skip potion actions
        if input_str.startswith("drink") or input_str.startswith("throw"):
            return
        
        data = parse_card(input_str)
        # pprint(data)
        self.action_str = input_str
        self.current_energy_cost = int(data["energy_cost"])
        self.hand_slot = int(data["hand_slot"])
        self.card_id = int(data["card_id"])
        self.allowed_targets = data["targets"]
        self.targeting = data["targeting"]

        

# Functions ============================================================

# data dict to input array values in range (0,1)
"""
    Input array breakdown:
    #           Item(s)                                                 Notes
    Player Stuff:
    0           Current Player HP / Player Max HP                       
    1           Player Max HP / 80                                      For scenarios where Plaayer Max HP Changes from default. 80 is the default
    2           min(9, Player Energy) / 3                               Default is 3 energy. Very Rarely will ggo above 9
    3           Total Incoming Damage / Current HP           Measure for how much Current HP is being lost
    4           block / Total Incoming Damage           How much incoming damage is being blocked

    TODO: 4 was added after, update comments for the following indices +1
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
                                                                        NOTE: dont need card id=0 being nothing since we handle counts anyway. using card_id-1

example battle context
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




PLAYER_INPUT_OFFSET = 0
MONSTER_1_OFFSET = PLAYER_INPUT_OFFSET + PLAYER_INPUTS
MONSTER_2_OFFSET = MONSTER_1_OFFSET + MONSTER_INPUTS
MONSTER_3_OFFSET = MONSTER_2_OFFSET + MONSTER_INPUTS
MONSTER_4_OFFSET = MONSTER_3_OFFSET + MONSTER_INPUTS
MONSTER_5_OFFSET = MONSTER_4_OFFSET + MONSTER_INPUTS
MONSTER_OFFSETS = [MONSTER_1_OFFSET, MONSTER_2_OFFSET, MONSTER_3_OFFSET, MONSTER_4_OFFSET, MONSTER_5_OFFSET]
HAND_OFFSET = MONSTER_5_OFFSET + MONSTER_INPUTS
TOTAL_INPUTS = HAND_OFFSET + CARD_INPUTS

def state_to_input_array(battle_context: dict, player_hand: list[Action]) -> list[float]:
    # print(" >> Creating input array << ")

    features = [0.0] * (TOTAL_INPUTS)

    features[PLAYER_INPUT_OFFSET + 0] = battle_context["player"]["hp"] / battle_context["player"]["maxHp"]
    features[PLAYER_INPUT_OFFSET + 1] = battle_context["player"]["maxHp"] / 80.0
    features[PLAYER_INPUT_OFFSET + 2] = min(9, battle_context["player"]["energy"]) / 3

    total_damage = 0
    for e in battle_context["Enemies"]:
        if "moveHistory" in e:
            m = get_damage(e["moveHistory"]["current"], battle_context["turn_count"], battle_context["player"]["hp"])
            damage = m[0]
            hits = m[1]
            total_damage += damage * hits
        else:
            damage = e["attack_damage"]
            hits = e["attack_hits"]
            total_damage += damage * hits

    features[PLAYER_INPUT_OFFSET + 3] = 0 if battle_context["player"]["hp"] == 0 else total_damage / battle_context["player"]["hp"]
    features[PLAYER_INPUT_OFFSET + 4] = 0 if total_damage == 0 else battle_context["player"]["block"] / total_damage
    
    for i in range(0, len(battle_context["Enemies"])):
        features[MONSTER_OFFSETS[i]] = (battle_context["Enemies"][i]["hp"] + 
                                    battle_context["Enemies"][i]["block"]) / battle_context["Enemies"][i]["maxHp"]
        features[MONSTER_OFFSETS[i] + battle_context["Enemies"][0]["id"] + 1] = 1
    
    for h in player_hand:
        features[HAND_OFFSET + h.card_id] += 0.1 # add 0.1 because each card is 1/10 of the hand

    return features, total_damage

# has different battle context format ------------------------------------------
def state_to_input_array2(battle_context: dict, player_hand: list[Action]) -> list[float]:
    # print(" >> Creating input array << ")

    features = [0.0] * (TOTAL_INPUTS)

    features[PLAYER_INPUT_OFFSET + 0] = battle_context["player"]["hp"] / battle_context["player"]["maxHp"]
    features[PLAYER_INPUT_OFFSET + 1] = battle_context["player"]["maxHp"] / 80.0
    features[PLAYER_INPUT_OFFSET + 2] = min(9, battle_context["player"]["energy"]) / 3

    total_damage = 0
    for e in battle_context["Enemies"]:
        damage = e["attack_damage"]
        hits = e["attack_hits"]
        total_damage = damage * hits

    features[PLAYER_INPUT_OFFSET + 3] = (total_damage - battle_context["player"]["block"]) / battle_context["player"]["hp"]
    
    for i in range(0, len(battle_context["Enemies"])):
        features[MONSTER_OFFSETS[i]] = (battle_context["Enemies"][i]["hp"] + 
                                    battle_context["Enemies"][i]["block"]) / battle_context["Enemies"][i]["maxHp"]
        features[MONSTER_OFFSETS[i] + battle_context["Enemies"][0]["id"] + 1] = 1
    
    for h in player_hand:
        features[HAND_OFFSET + h.card_id] += 0.1 # add 0.1 because each card is 1/10 of the hand

    return features


"""
    Output Action Breakdown:
    #           Item(s)                                                 Notes
    0-369       Play card by ID on enemy in slot 0                      370 different cards
    Sicne there are 5 enemy slots, repeat 5 times
    370-739     Play card by ID on enemy in slot 1
    740-1109    Play card by ID on enemy in slot 2
    1110-1479   Play card by ID on enemy in slot 3
    1480-1849   Play card by ID on enemy in slot 4
    1850-2219   Play card by ID on self/no target
    2220        end turn (always 1)
"""

TOTAL_OUTPUTS = (CARD_INPUTS * (MONSTER_COUNT + 1)) + 1

def state_to_output_mask(battle_context, player_actions: list[Action]) -> list[bool]:
    outputs = [0.0] * (TOTAL_OUTPUTS) 
    for action in player_actions:
        if action.targeting:
            for i in range(0, 5):
                if action.allowed_targets[i]:
                    position = action.card_id + (i * CARD_INPUTS)
                    outputs[position] = 1.0
                    # print(f"output index = {position} for {action.card_id}")
        else:
            position = action.card_id + (5 * CARD_INPUTS)
            # print(f"output index = {position} for {action.card_id}")
            outputs[position] = 1.0

    outputs[-1] = 1.0


    return outputs

def card_enemy_to_output(card_id: int, enemy_slot: int) -> int:
    return (enemy_slot * CARD_INPUTS) + card_id

# Parse battle context ----------------------------------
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
        print(f"ERROR ! ! ! {values}")
        raise ValueError("Expected four values inside the parentheses")

    targets = [False] * 5
    targeting = False
    if target_text:
        targeting = True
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
        "targeting": targeting
    }

# convert nn output to playable action -------------------------------------------------------------
# configurable hand_start_index since CommunicationMod starts hand index at 1
# and sts_lightspeed starts at 0
def output_index_to_action(output_index: int, actions: list[Action], hand_start_index = 0):
    if output_index >= TOTAL_OUTPUTS - 1:
        return "end"
    logging.info(f"Actions: {action_array_to_string(actions)}")
    logging.info(f"Converting output index {output_index} to action")

    target = output_index // CARD_INPUTS
    card_id = output_index % CARD_INPUTS


    logging.info(f"Target: {target}     Card: {aicladcards.ID_TO_CARDS[card_id]}")
    if target < 5:
        for a in actions:
            if len(a.allowed_targets) <= target:
                # this should not be hit
                print(f"Playing card id {a.card_id} on {target}")
                print("HUH? HOW DID THIS HAPPEN")
                # print(output_index)
                # print(f"target: {target}")
                # print(len(a.allowed_targets))
                # print(f"allowed: {a.allowed_targets}")
                raise "how"
            if a.card_id == card_id: 
                if a.allowed_targets[target]:
                    return f"{a.hand_slot + hand_start_index} {target}"
    else:
        for a in actions:
            if a.card_id == card_id:
                return f"{a.hand_slot + hand_start_index}"

    return "end"



def action_array_to_string(ar: list[Action]):
    output = ""
    for a in ar:
        output += f"{aicladcards.ID_TO_CARDS[a.card_id]}, "
    return output