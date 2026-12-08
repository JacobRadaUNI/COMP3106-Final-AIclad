import os

import aicladsaves
import aicladutils
import aicladtorch
import torch

EXE_PATH = r"./test.exe"
SAVE_STATE_PATH = r"./IRONCLAD.autosave"
SAVE_TEMPLATE_PATH = r"./TEMPLATE.autosave"
SAVE_WRITE_PATH = r"./TEMP.autosave"
ACTION_PATH = r"./action.txt" # needed for exe. just a blank file
MODEL_SAVE_PATH = r"./model_data/model.pt"
USE_SAVE = True

def main(): 
    print("Creating Policy Network")
    model = aicladtorch.PolicyNet(aicladutils.TOTAL_INPUTS, aicladutils.TOTAL_OUTPUTS)

    if os.path.exists(MODEL_SAVE_PATH) and True:
        model.load_state_dict(torch.load(MODEL_SAVE_PATH))
        print("Loaded existing model.pt, continuing training")
    else:
        print("No saved model found, starting from scratch")

    print("Starting Optimizer")
    optimizer = torch.optim.Adam(model.parameters(), lr=1e-3)

    # games per update
    EASY_GAMES = 2
    HARD_GAMES = 7
    ELITE_GAMES = 1


    for iteration in range(10000):
        # print(f" >>>> Starting iteration {iteration}")
        # games = [aicladtorch.play_game(model, EXE_PATH, SAVE_STATE_PATH, ACTION_PATH, False) for _ in range(10)]
       
        games = []
        for _ in range(EASY_GAMES):
            save_file: dict = aicladsaves.sts_autosave_to_dict(SAVE_TEMPLATE_PATH)
            save_file.update(aicladsaves.generate_act_1_easy())
            # print(f"Generated fight against {save_file["monster_list"][0]}")
            aicladsaves.dict_to_sts_autosave(save_file, SAVE_WRITE_PATH)
            games.append(aicladtorch.play_game(model, EXE_PATH, SAVE_WRITE_PATH, ACTION_PATH, False))

        for _ in range(HARD_GAMES):    
            save_file: dict = aicladsaves.sts_autosave_to_dict(SAVE_TEMPLATE_PATH)
            save_file.update(aicladsaves.generate_act_1_hard())
            # print(f"Generated fight against {save_file["monster_list"][0]}")
            aicladsaves.dict_to_sts_autosave(save_file, SAVE_WRITE_PATH)
            games.append(aicladtorch.play_game(model, EXE_PATH, SAVE_WRITE_PATH, ACTION_PATH, False))
        
        for _ in range(ELITE_GAMES):
            save_file: dict = aicladsaves.sts_autosave_to_dict(SAVE_TEMPLATE_PATH)
            save_file.update(aicladsaves.generate_act_1_elite())
            # print(f"Generated fight against {save_file["elite_monster_list"][0]}")
            aicladsaves.dict_to_sts_autosave(save_file, SAVE_WRITE_PATH)
            games.append(aicladtorch.play_game(model, EXE_PATH, SAVE_WRITE_PATH, ACTION_PATH, False))

        aicladtorch.train_step(optimizer, games)

        avg_reward = sum(r for _, r in games) / len(games)
        # print("===========================================================")
        print(f"Iteration {iteration}: average reward = {avg_reward:.3f}")
        # print("===========================================================\n")

        with open("output_log.txt", "a", encoding="utf-8") as f:
            f.write(f"Iteration {iteration}: average reward = {avg_reward:.3f}\n")

        if iteration % 10 == 0:
            torch.save(model.state_dict(), MODEL_SAVE_PATH)   # save progress

if __name__ == "__main__":
    main()