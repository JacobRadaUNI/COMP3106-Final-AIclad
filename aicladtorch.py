from datetime import datetime
import json
import logging
from pathlib import Path
from time import sleep

import torch
import torch.nn as nn
import subprocess
from torch.distributions import Categorical
from pprint import pprint

import aicladutils
from aicladutils import Action
import aicladmonsters
import aicladcards

# setting up nn and decisionmaking
# -------------------------------------------------------------------------

class PolicyNet(nn.Module):
    def __init__(self, n_inputs, n_actions):
        super().__init__()
        self.net = nn.Sequential(
            nn.Linear(n_inputs, 128),
            nn.ReLU(),
            nn.Linear(128, 128),
            nn.ReLU(),
            nn.Linear(128, n_actions),  # one score ("logit") per action
        )

    def forward(self, x):
        return self.net(x)

def choose_action(model, input_features, output_mask, pick_optimal = False):
    x = torch.tensor(input_features, dtype=torch.float32)
    mask = torch.tensor(output_mask, dtype=torch.bool)  # 1 -> True, 0 -> False

    logits = model(x)
    logits = logits.masked_fill(~mask, float("-inf"))  # illegal actions get -infinity

    dist = Categorical(logits=logits)   # turns scores into probabilities
    if pick_optimal:
        action = logits.argmax()
    else:
        action = dist.sample()              # pick randomly according to those probabilities
    return action.item(), dist.log_prob(action)


# playing game
# play lightspeed
# -------------------------------------------------------------------------
def play_game(model, exe_path, save_path, action_path, verbose = False, evaluate = False, vakuu = False):
    
    # ---------------
    def log(*args, **kwargs):
        if verbose:
            print(*args, **kwargs)
    #----------------
    log_probs = []   # remember every decision's log-probability
    reward = 0.0
    status = -1

    proc = subprocess.Popen(
        [exe_path, "save", save_path, action_path],
        stdin=subprocess.PIPE, stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT, text=True, bufsize=1,
    )
    try:
        # start info
        player_start_hp = -1 
        player_curr_hp = -1
        # game state 
        battle_context = {}
        actions = []
        turn_num = 1
        energy_waste = 0
        total_block = 0
        total_damage_recieved = 0
        
        # parsing tools ----------------
        action_strings = []
        battle_context_strings = []
        reading_actions = False
        reading_battle_context = False
        i = 0
        # --------------------------------
        
        
        while True:
            # print(i)
            i += 1
            line = proc.stdout.readline()

            if line == "" and proc.poll() is not None:
                print("Error in reading!")
                break

            if line:
                line = line.replace("\r", "").replace("\n", "").replace("\t", "")
                # print("* ", line)

                # check for battle over =============================
                if line == "$ Player Lose!":
                    # print(f" >>>> AGENT LOST")
                    # print(f" >>>> Turns: {turn_num}")
                    if evaluate:
                        reward = -abs(player_start_hp - player_curr_hp)
                    else: # training mode reward:
                        reward = -2
                    status = 0
                    break

                if line == "$ Player Win!":
                    if evaluate:
                        reward = 1 + abs(player_start_hp - player_curr_hp)
                    else: # training reward:
                        unused_block = max(0, total_block - total_damage_recieved)
                        reward = 1
                        reward += (player_curr_hp - player_start_hp) / player_start_hp
                        reward += max(0, 1 - (turn_num / 10)) * 0.5
                        reward -= 0.1 * energy_waste
                        reward -= 0.1 * unused_block / player_curr_hp 
                    status = 0
                    break

                # read battle context =========================
                if line == "*** END BATTLE CONTEXT ***":
                    # print(" >> READ BATTLE STATE")
                    battle_context = aicladutils.parse_battle(battle_context_strings)
                    # pprint(state_dict)
                    reading_battle_context = False    
                    battle_context_strings = []

                    player_curr_hp = battle_context["player"]["hp"]
                    if player_start_hp < 0: # start hp was not set
                        player_start_hp = battle_context["player"]["hp"]
                        # print("++START HP: ", player_start_hp)

                if reading_battle_context:
                    battle_context_strings.append(line)

                if line == "*** BEGIN BATTLE CONTEXT ***":
                    reading_battle_context = True


                # read player actions ===========================
                if line == "*** Player Actions End ***":
                    reading_actions = False
                    
                    battle_context["turn_count"] = turn_num
                    # print("Found actions: ")
                    # for a in actions: print("|"+ a + "|")
                    for a in action_strings:
                        action = Action()
                        action.parse_action(a)
                        actions.append(action)    

                    # start decision here <<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<
                    input_features, incoming_damage = aicladutils.state_to_input_array(battle_context=battle_context, player_hand=actions)
                    output_mask = aicladutils.state_to_output_mask(battle_context=battle_context, player_actions=actions)
                    # print(input_array)
                    # print(output_mask)                    

                    action_idx, log_prob = choose_action(model, input_features, output_mask)
                    log_probs.append(log_prob)
                
                    decision = "end"
                    if vakuu: # vakuu is a reference to STS2. in vakuu mode, cards are played left to right.
                        # print("its vakuu time")
                        if len(actions) <= 0:
                            decision = "end"
                        else:
                            for hand_slot in range(0, len(actions)):
                                # print(f"  checking slot {hand_slot}")
                                v_action: Action = None
                                for aa in actions:
                                    # print(f"  action {aa.action_str} is in slot {aa.hand_slot}")    
                                    if aa.hand_slot == hand_slot:
                                        v_action = aa
                                        # print("  we found our card")
                                        break
                                if v_action is not None:
                                    break

                            if v_action is None:
                                decision = "end"
                            elif v_action.targeting:
                                for target_slot in range(0, 5):
                                    if v_action.allowed_targets[target_slot]:
                                        decision = f"{v_action.hand_slot} {target_slot}"
                                        break
                            else:
                                decision = f"{v_action.hand_slot}"
                    else: 
                        decision = aicladutils.output_index_to_action(action_idx, actions)

                    
                    log(f"AICLAD> Turn {turn_num} details:")
                    if verbose:
                        pprint(battle_context)
                    log("Hand:")
                    for a in actions:
                        log(f"    {a.action_str}")
                    log(f"Decision: {decision}")

                    # print(f"Best Action: {aicladutils.output_index_to_action(action_idx, actions)}")
                    proc.stdin.write(decision + "\n")
                    proc.stdin.flush()
                    log("===========================================")

                    # if ended turn
                    if decision == "end":
                        turn_num += 1
                        energy_waste += battle_context["player"]["energy"]
                        total_block += battle_context["player"]["block"]
                        total_damage_recieved += incoming_damage
                    # end decision
                    action_strings = []
                    actions = []
                
                if reading_actions:
                    # print ("a", line.lower().count("potion"))
                    if line.lower().count("potion") == 0 and line != "end: end turn":
                        action_strings.append(line)
                    # print(line)

                if line == "*** Player Actions Begin ***":
                    reading_actions = True



                pass
    finally:
        proc.kill()


    if status == -1:
        pprint(battle_context)
        raise ("Process exited with PROBLEM")
         
    elif status != 0:
        print("This shouldn't have happened...\n\n")
    else:
        # print("Process exited normally \n\n")
        pass
    return log_probs, reward


# ------------------------------------------------------------------------------
def play_connected_game(model):
    logging.basicConfig(
        filename=Path(__file__).with_name(r"aiclad.log"),
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(message)s\n",
    )
    # start info
    player_start_hp = -1 
    player_curr_hp = -1
    # game state 
    battle_context = {}
    actions = []
    turn_num = 1
    energy_waste = 0

    logging.info("Started model")
    print("state")
    while 1:
        in_json_str = input()
        last_input_path = Path(__file__).resolve().parent / "last_input.json"
        with last_input_path.open("w", encoding="utf-8") as f:
            f.write(in_json_str)

        state = json.loads(in_json_str)
        game_state = None

        if "error" in state:
            sleep(1)
            continue

        if state["in_game"]:
            game_state = state["game_state"]
        else:
            sleep(1)
            continue

        if game_state["room_phase"] == "COMBAT" and game_state["action_phase"] == "WAITING_ON_USER":
            turn_num = game_state["combat_state"]
            if turn_num == 1:
                player_start_hp = game_state["current_hp"]


            battle_context = {}
            battle_context["turn_count"] = game_state["combat_state"]["turn"]

            # get player info
            battle_context["player"] = {
                "block": game_state["combat_state"]["player"]["block"],
                "hp": game_state["combat_state"]["player"]["current_hp"],
                "maxHp": game_state["combat_state"]["player"]["max_hp"],
                "energy": game_state["combat_state"]["player"]["energy"],
                "energy": 3,
            }

            # get monster info
            i = 0
            targets = [False, False, False, False, False]
            battle_context["Enemies"] = []
            for m in game_state["combat_state"]["monsters"]:
                monster = {
                    "block": m["block"],
                    "hp": m["current_hp"],
                    "maxHp": m["max_hp"],
                    "index": i,
                    "id": aicladmonsters.MONSTER_IDS_STS[m["id"]],
                    "attack_damage": m["move_adjusted_damage"],
                    "attack_hits": m["move_hits"]
                }

                if m["current_hp"] > 0 and not m["is_gone"]:
                    targets[i] = True

                battle_context["Enemies"].append(monster)
                i += 1

            # get cards in hand
            actions = []
            i = 0
            for c in game_state["combat_state"]["hand"]:
                action = Action()
                if c["is_playable"]:
                    action.card_id = aicladcards.CARD_IDS[c["id"]]
                    action.targeting = c["has_target"]
                    action.current_energy_cost = c["cost"]
                    action.hand_slot = i
                    action.action_str = c["id"]

                    if action.targeting:
                        action.allowed_targets = targets

                    actions.append(action)
                i += 1

            # start decision here <<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<
            logging.info(f"Parsed Battle Context: {battle_context}")
            input_features, total_damage = aicladutils.state_to_input_array(battle_context=battle_context, player_hand=actions)
            output_mask = aicladutils.state_to_output_mask(battle_context=battle_context, player_actions=actions)


            action_idx, log_prob = choose_action(model, input_features, output_mask)
            decision = aicladutils.output_index_to_action(action_idx, actions, 1)
            logging.info(f"AI CLAD> Playing {decision} with success chance {log_prob.exp().item()}")
            if decision == "end":
                print("end")
            else:
                print(f"play {decision}")
        sleep(0.1)
        

# ------------------------------------------------------------------------------
def train_step(optimizer, games):
    # games = list of (log_probs, reward), one per game played
    rewards = torch.tensor([r for _, r in games], dtype=torch.float32)
    advantages = rewards - rewards.mean()   # "better or worse than average?"

    loss = 0
    for (log_probs, _), adv in zip(games, advantages):
        loss = loss - torch.stack(log_probs).sum() * adv
    loss = loss / len(games)

    optimizer.zero_grad()   # clear old gradients
    loss.backward()         # compute how to change the weights
    optimizer.step()        # actually change them
