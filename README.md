COMP 3601 Fall 2026 - Final Project
Jacob Rada (101265520)

This project was built off these projects

REPO LINK https://github.com/JacobRadaUNI/COMP3106-Final-AIclad


- Slay the Spire
  - https://store.steampowered.com/app/646570/Slay_the_Spire/
  - The game the agent is playing

- sts_lightspeed
  - https://github.com/gamerpuppy/sts_lightspeed
  - Used to simulate Slay the Spire quickly in a text client
  - I am including sts_lightspeed in this repo because I have made some slight changes to it
    - This repo also includes source code for sts_lightspeed's dependencies
	  - https://github.com/nlohmann/json/tree/0b345b20c888f7dc8888485768e4bf9a6be29de0 
	  - https://github.com/pybind/pybind11/tree/787d2c88cafa4d07fb38c9519c485a86323cfcf4 

- Communication Mod
  - https://github.com/ForgottenArbiter/CommunicationMod
	  

Usage (Training): 
Build test.exe from the edited version of sts_lightspeed in this repo and place it in the top directory with AIClad_train.py

Run AIClad_train.py to train

Usage (Playing):
Install Slay the Spire and install Communication Mod. Launch the game with the mod active
Close the game, then go to %LocalAppData%/ModTheSpire/CommunicationMod and edit config.properties
Set the path to AIClad_play.py
Launch Slay The Spire and on title screen go to Mods>CommunicationMod>Config and press Run Command
Start a run!

Aside:
The reason it did not function during the demo is because I changed the weights file name "model.pt"->"model-2.pt", and I updated my path constant accordingly but I hardcoded the name "model.pt" in one other spot...
Truly a tragedy... c'est la vie.
