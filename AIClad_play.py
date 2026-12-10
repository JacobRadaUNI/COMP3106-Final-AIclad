import logging
import os
from pathlib import Path


import aicladutils
import aicladtorch
import torch

EXE_PATH = r"./test.exe"
MODEL_SAVE_PATH = r"./model_data/model.pt"
USE_SAVE = True

def main():
    with open(Path(__file__).with_name(r"aiclad.log"), "w") as f:
        pass


    logging.basicConfig(
        filename=Path(__file__).with_name(r"aiclad.log"),
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(message)s",
    )

    logging.info(f"current directory: {os.getcwd()}")

    print("Start")
    flushed = input()
    logging.info(f"First read: {flushed}")
    
    model_path = Path(__file__).resolve().parent / "model_data/model.pt"
    logging.info(f"Found model file: {model_path}")
    model = aicladtorch.PolicyNet(aicladutils.TOTAL_INPUTS, aicladutils.TOTAL_OUTPUTS)
    logging.info(f"Model intialized")

    try:
        model.load_state_dict(torch.load(model_path, map_location="cpu", weights_only=True))
    except Exception:
        logging.exception("loading weights failed")
        raise  # re-raises the error so the program still 

    logging.info(f"Weights initialized")
    model.eval() 
    logging.info(f"Evaluation mode on")

    with torch.no_grad():
        logging.info("model loaded, playing game")
        try:
            log_probs, reward = aicladtorch.play_connected_game(model)
        except Exception:
            logging.exception("error playing game")
            raise


if __name__ == "__main__":
    main()