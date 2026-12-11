import csv
import os
from pathlib import Path

import aicladsaves
import aicladutils
import aicladtorch
import torch

EXE_PATH = r"./test.exe"
SAVE_TEMPLATE_PATH = r"./TEMPLATE.autosave"
SAVE_WRITE_PATH = r"./TEMP.autosave"
ACTION_PATH = r"./action.txt" # needed for exe. just a blank file
MODEL_SAVE_PATH = r"model_data/model-2.pt"
USE_SAVE = True

def main(): 
    print("Creating Policy Network")
    model = aicladtorch.PolicyNet(aicladutils.TOTAL_INPUTS, aicladutils.TOTAL_OUTPUTS)
    model_path = Path(__file__).resolve().parent / MODEL_SAVE_PATH
    
    if os.path.exists(MODEL_SAVE_PATH) and True:
        model.load_state_dict(torch.load(model_path, map_location="cpu", weights_only=True))
        print("Loaded existing model.pt, starting evaluation")
    else:
        raise "No model found"

    print("Starting Optimizer")
    model.eval()

    with open("eval_output_log.txt", "w", encoding="utf-8") as f:
        f.write("")

    # games per update
    EASY_GAMES = 2
    HARD_GAMES = 7
    ELITE_GAMES = 1

    seed_i = 0
    games = []
    with torch.no_grad():
        for iteration in range(1000):
            # print(f" >>>> Starting iteration {iteration}")
            # games = [aicladtorch.play_game(model, EXE_PATH, SAVE_STATE_PATH, ACTION_PATH, False) for _ in range(10)]
        
            for _ in range(EASY_GAMES):
                save_file: dict = aicladsaves.sts_autosave_to_dict(SAVE_TEMPLATE_PATH)
                save_file.update(aicladsaves.generate_act_1_easy(seed_i))
                # print(f"Generated fight against {save_file["monster_list"][0]}")
                aicladsaves.dict_to_sts_autosave(save_file, SAVE_WRITE_PATH)
                
                probs, a_win = aicladtorch.play_game(model, EXE_PATH, SAVE_WRITE_PATH, ACTION_PATH, evaluate=True)    
                probs, b_win = aicladtorch.play_game(model, EXE_PATH, SAVE_WRITE_PATH, ACTION_PATH, evaluate=True, vakuu=True)
                obj = (int(a_win), int(b_win), "easy", seed_i)
                games.append(obj)
                seed_i +=1
                

                
            for _ in range(HARD_GAMES):    
                save_file: dict = aicladsaves.sts_autosave_to_dict(SAVE_TEMPLATE_PATH)
                save_file.update(aicladsaves.generate_act_1_hard(seed_i))
                # print(f"Generated fight against {save_file["monster_list"][0]}")
                aicladsaves.dict_to_sts_autosave(save_file, SAVE_WRITE_PATH)
                probs, a_win = aicladtorch.play_game(model, EXE_PATH, SAVE_WRITE_PATH, ACTION_PATH, evaluate=True)    
                probs, b_win = aicladtorch.play_game(model, EXE_PATH, SAVE_WRITE_PATH, ACTION_PATH, evaluate=True, vakuu=True)
                obj = (int(a_win), int(b_win), "hard", seed_i)
                games.append(obj)
                seed_i +=1

            for _ in range(ELITE_GAMES):
                save_file: dict = aicladsaves.sts_autosave_to_dict(SAVE_TEMPLATE_PATH)
                save_file.update(aicladsaves.generate_act_1_elite(seed_i))
                # print(f"Generated fight against {save_file["elite_monster_list"][0]}")
                aicladsaves.dict_to_sts_autosave(save_file, SAVE_WRITE_PATH)
                probs, a_win = aicladtorch.play_game(model, EXE_PATH, SAVE_WRITE_PATH, ACTION_PATH, evaluate=True)    
                probs, b_win = aicladtorch.play_game(model, EXE_PATH, SAVE_WRITE_PATH, ACTION_PATH, evaluate=True, vakuu=True)
                obj = (int(a_win), int(b_win), "elite", seed_i)
                games.append(obj)
                seed_i +=1
            
            total_agent_wins = total_baseline_wins = total_agent_hp_lost = total_baseline_hp_lost = agent_only_wins = baseline_only_wins = 0
            for g in games:
                if g[0] > 0:
                    total_agent_wins += 1
                    if g[1] < 0: agent_only_wins += 1
                    total_agent_hp_lost += g[0] - 1
                    
                if g[1] > 0:
                    total_baseline_wins += 1
                    if g[0] < 0: baseline_only_wins += 1
                    total_baseline_hp_lost += g[1] - 1
                    

            curr_status = f"Games Played: {len(games)} | Agent-Vakuu  Wins: {total_agent_wins}-{total_baseline_wins}  Sole wins: {agent_only_wins}-{baseline_only_wins}  HP Lost: {total_agent_hp_lost}-{total_baseline_hp_lost}"
            # print("===========================================================")
            print(curr_status)
            # print("===========================================================\n")

            with open("eval_output_log.txt", "a", encoding="utf-8") as f:
                f.write(f"{curr_status}\n")

    with open("eval_output.csv", "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerows(games)

if __name__ == "__main__":
    main()