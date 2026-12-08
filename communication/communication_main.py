

import json
from pathlib import Path
from time import sleep


def main():
    print("Initializing Communication")
    while True:
        in_json_str = input()
        in_json_data = json.loads(in_json_str)
        print("state")
        Path(r"C:\\Users\\jacob\\Documents\\University\\COMP 3106\\Project\\communication\\last_state.txt").write_text(in_json_str, encoding="utf-8")

        """
        "game_state":
            "room_phase": "COMBAT",
            "action_phase": "WAITING_ON_USER",
        
            "current_hp": 80,
            "combat_state":
                "hand": [
                    "is_playable": True
                    "cost": 1
                    "id": id    
                    "has_target": True
                "turn": 1
        """
        
        sleep(2)


if __name__ == "__main__":
    main()