import json
import os

import aicladsaves
import aicladutils
import aicladtorch
import torch

EXE_PATH = r"./test.exe"
SAVE_WRITE_PATH = r"./TEMP.autosave"
ACTION_PATH = r"./action.txt" # needed for exe. just a blank file
MODEL_SAVE_PATH = r"./model_data/model.pt"
USE_SAVE = True

def main(): 
    # print("Creating Policy Network")
    model = aicladtorch.PolicyNet(aicladutils.TOTAL_INPUTS, aicladutils.TOTAL_OUTPUTS)
    model.load_state_dict(torch.load(MODEL_SAVE_PATH, map_location="cpu", weights_only=True))
    model.eval() 

    with torch.no_grad():
        log_probs, reward = aicladtorch.play_connected_game(model)



if __name__ == "__main__":
    main()