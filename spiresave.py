"""
util script for parsing and displaying Slay The Spire save files

"""

import aicladsaves
from pprint import pprint

PATH_TO_SAVE = r"./TEMP.autosave"
WRITE_TO_PATH = r"./TEMP2.autosave"


if __name__ == "__main__":
    save_dict: dict = aicladsaves.sts_autosave_to_dict(PATH_TO_SAVE)
    # ALL_CARDS = aicladsaves.COMMON_CARDS + aicladsaves.UNCOMMON_CARDS + aicladsaves.RARE_CARDS
    # for c in ALL_CARDS:
    #     save_dict["cards"].append({'id': c, 'misc': 0, 'upgrades': 0})

    # save_dict.update(aicladsaves.generate_act_1_elite())
    # save_dict["cards"][-2]["id"] = "Shrug It Off"
    pprint(save_dict["cards"])
    pprint(save_dict["relics"])
    aicladsaves.dict_to_sts_autosave(save_dict, WRITE_TO_PATH)