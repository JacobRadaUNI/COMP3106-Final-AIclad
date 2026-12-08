import subprocess
from time import sleep
import aicladutils
from aicladutils import Action
from pprint import pprint

exe_path = r"./test.exe"
save_path = r"./TEMP.autosave"
action_path = r"./action.txt"

proc = None


def main(): 
    proc = subprocess.Popen(
        [exe_path, "save", save_path, action_path],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,  # Include errors in the same output stream
        text=True,
        bufsize=1,
    )

    try:
        # start info
        player_start_hp = -1 
        
        # game state 
        battle_context = {}
        actions = []

        # parsing tools ----------------
        action_strings = []
        battle_context_strings = []
        reading_actions = False
        reading_battle_context = False
        turn_num = 0
        i = 0
        # --------------------------------

        
        while True:
            # print(i)
            i += 1
            line = proc.stdout.readline()

            if line == "" and proc.poll() is not None:
                break

            if line:
                line = line.replace("\r", "").replace("\n", "").replace("\t", "")
                # print("* ", line)

                # check for battle over =============================
                if line == "$ Player Lost!":
                    pass

                if line == "$ Player Win!":
                    pass

                # read battle context =========================
                if line == "*** END BATTLE CONTEXT ***":
                    # print(" >> READ BATTLE STATE")
                    battle_context = aicladutils.parse_battle(battle_context_strings)
                    # pprint(state_dict)
                    reading_battle_context = False    
                    battle_context_strings = []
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
                    turn_num += 1
                    battle_context["turn_count"] = turn_num
                    # print("Found actions: ")
                    # for a in actions: print("|"+ a + "|")
                    for a in action_strings:
                        action = Action()
                        action.parse_action(a)
                        actions.append(action)    

                    # make decision here <<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<
                    # input_array = aicladutils.state_to_input_array(battle_context=battle_context, player_hand=actions)
                    # output_mask = aicladutils.state_to_output_mask(battle_context=battle_context, player_actions=actions)
                    # print(input_array)
                    # print(output_mask)
                    
                    print(battle_context)

                    sleep(1)
                    
                    proc.stdin.write("end\n")
                    proc.stdin.flush()


                    # end decision
                    action_strings = []
                
                if reading_actions:
                    # print ("a", line.lower().count("potion"))
                    if line.lower().count("potion") == 0 and line != "end: end turn":
                        action_strings.append(line)
                    # print(line)

                if line == "*** Player Actions Begin ***":
                    reading_actions = True



                pass
        print("exited")
        return_code = proc.wait()
        print(f"\nProcess exited with code {return_code}")
    finally:
        pass
    pass

if __name__ == "__main__":
    main()