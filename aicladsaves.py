import json
import base64
from pathlib import Path
from pprint import pprint
import random

KEY = "key"

CURR_MONSTER = "com.megacrit.cardcrawl.rooms.MonsterRoom"
CURR_MONSTER_BOSS = "com.megacrit.cardcrawl.rooms.MonsterRoomBoss"
CURR_MONSTER_ELITE = "com.megacrit.cardcrawl.rooms.MonsterRoomElite"

STARTER_CARDS = [
    'Bash',
    'Defend_R',
    'Strike_R',
]

COMMON_CARDS = [
    'Anger',
    # 'Armaments',
    'Body Slam',
    'Clash',
    'Cleave',
    'Clothesline',
    'Flex',
    'Havoc',
    # 'Headbutt',
    'Heavy Blade',
    'Iron Wave',
    'Perfected Strike',
    'Pommel Strike',
    'Shrug It Off',
    'Sword Boomerang',
    'Thunderclap',
    # 'True Grit',
    'Twin Strike',
    # 'Warcry',
    'Wild Strike'
]

UNCOMMON_CARDS = [
    'Battle Trance',
    'Blood for Blood',
    'Bloodletting',
    # 'Burning Pact',
    'Carnage',
    'Combust',
    'Dark Embrace',
    'Disarm',
    'Dropkick',
    # 'Dual Wield',
    'Entrench',
    'Evolve',
    'Feel No Pain',
    'Fire Breathing',
    'Flame Barrier',
    'Ghostly Armor',
    'Hemokinesis',
    # 'Infernal Blade',
    'Inflame',
    'Intimidate',
    'Metallicize',
    'Power Through',
    'Pummel',
    'Rage',
    # 'Rampage',
    'Reckless Charge',
    'Rupture',
    # 'Searing Blow',
    'Second Wind',
    'Seeing Red',
    'Sentinel',
    'Sever Soul',
    'Shockwave',
    'Spot Weakness',
    'Uppercut',
    'Whirlwind'
]

RARE_CARDS = [
    'Barricade',
    'Berserk',
    'Bludgeon',
    'Brutality',
    'Corruption',
    'Demon Form',
    'Double Tap',
    # 'Exhume',
    'Feed',
    'Fiend Fire',
    'Immolate',
    'Impervious',
    'Juggernaut',
    'Limit Break',
    'Offering',
    'Reaper'
]

ACT_1_EASY_ENCOUNTERS = [
    "Cultist",
    "Jaw Worm",
    "2 Louse",
    "Small Slimes"
]

ACT_1_HARD_ENCOUNTERS = [
    "Lots of Slimes",
    "Looter",
    "3 Louse",
    "Exordium Thugs",
    "Large Slime",
]

ACT_1_ELITE_ENCOUNTERS = [
    'Gremlin Nob',
    'Lagavulin',
    '3 Sentries',
]

ACT_1_BOSS_ENCOUNTERS = [
    'Hexaghost', 
    'The Guardian', 
    'Slime Boss'
]

ACT_2_EASY_ENCOUNTERS = [
    "Spheric Guardian",
    "Chosen",
    "Shelled Parasite",
    "3 Byrds",
    "2 Thieves"
]

ACT_2_HARD_ENCOUNTERS = [
    "Chosen and Byrds",
    "Cultist and Chosen",
    "Sentry and Spheric Guardian",
    "Snake Plant",
    "Snecko",
    "Centurion and Healer",
    "3 Cultists",
    "Shelled Parasite and Fungi Beast"
]

ACT_2_ELITE_ENCOUNTERS = [
    "Book of Stabbing",
    "Gremlin Leader",
    "Taskmaster"
]

ACT_2_BOSS_ENCOUNTERS = [
    "Bronze Automaton",
    "The Champ",
    "The Collector"
]

ACT_3_EASY_ENCOUNTERS = [
    "3 Darklings",
    "Orb Walker",
    "3 Shapes"
]

ACT_3_HARD_ENCOUNTERS = [
    "4 Shapes",
    "Maw",
    "Spheric Guardian and 2 Shapes",
    "3 Darklings",
    "Writhing Mass",
    "Jaw Worm Horde",
    "Spire Growth",
    "Transient"
]

ACT_3_ELITE_ENCOUNTERS = [
    "Giant Head",
    "Nemesis",
    "Reptomancer"
]

ACT_3_BOSS_ENCOUNTERS = [
    "Time Eater",
    "Donu and Deca",
    "Awakened One"
]

BOSS_RELICS = [
    'Cursed Key',
    'Runic Pyramid',
    'Sozu',
    'Black Blood',
    "Philosopher's Stone",
    'Black Star',
    "Pandora's Box",
    'Fusion Hammer',
    'SacredBark',
    'Busted Crown',
    'Velvet Choker',
    'Astrolabe',
    'Calling Bell',
    'SlaversCollar',
    'Tiny House',
    'Coffee Dripper',
    'Mark of Pain',
    'Snecko Eye',
    'Runic Cube',
    'Empty Cage',
    'Runic Dome',
    'Ectoplasm'
]

COMMON_RELICS = [
    'Anchor',
    'Oddly Smooth Stone',
    'Ancient Tea Set',
    'Potion Belt',
    'Juzu Bracelet',
    'PreservedInsect',
    'Happy Flower',
    'Centennial Puzzle',
    'Blood Vial',
    'Nunchaku',
    'Bag of Preparation',
    'Toy Ornithopter',
    'Pen Nib',
    'Red Skull',
    'CeramicFish',
    'Art of War',
    'Boot',
    'Tiny Chest',
    'Orichalcum',
    'MealTicket',
    'Strawberry',
    'Dream Catcher',
    'Whetstone',
    'Regal Pillow',
    'Lantern',
    'Vajra',
    'Bronze Scales',
    'War Paint',
    'Smiling Mask',
    'Omamori',
    'MawBank',
    'Akabeko',
    'Bag of Marbles'
]

UNCOMMON_RELICS = [
    'Pantograph',
    'Mummified Hand',
    'Darkstone Periapt',
    'Kunai',
    'Gremlin Horn',
    'Blue Candle',
    'Ornamental Fan',
    'Self Forming Clay',
    'The Courier',
    'Shuriken',
    'Singing Bowl',
    'Matryoshka',
    'Pear',
    'Paper Frog',
    'Mercury Hourglass',
    'White Beast Statue',
    'StrikeDummy',
    'HornCleat',
    'Letter Opener',
    'Meat on the Bone',
    'Eternal Feather',
    'Question Card',
    'Sundial',
    'InkBottle'
]


RARE_RELICS = [
    "Charon's Ashes",
    'Prayer Wheel',
    'Ginger',
    'Magic Flower',
    'Bird Faced Urn',
    'Peace Pipe',
    'Du-Vu Doll',
    'StoneCalendar',
    'Old Coin',
    'Incense Burner',
    'Mango',
    'Turnip',
    'Thread and Needle',
    'Torii',
    'TungstenRod',
    'Ice Cream',
    'Pocketwatch',
    # 'Dead Branch',
    'WingedGreaves',
    'Girya',
    'Unceasing Top',
    'Champion Belt',
    # 'Gambling Chip',
    'CaptainsWheel',
    'Calipers',
    'Lizard Tail',
    'Shovel',
    'FossilizedHelix'
]

STARTER_RELIC = "Burning Blood"

SHOP_RELICS = [
    'Orrery',
    'Brimstone',
    'Strange Spoon',
    'TheAbacus',
    'PrismaticShard',
    'Medical Kit',
    'HandDrill',
    "Lee's Waffle",
    'Frozen Eye',
    'OrangePellets',
    'Chemical X',
    'Toolbox',
    'ClockworkSouvenir',
    'Sling',
    'DollysMirror',
    'Membership Card',
    'Cauldron'
]


def sts_autosave_to_dict(path: str) -> dict:
    filecontent = ""
    with open(path) as file:
        filecontent = file.read()

    decoded_b64_bytes = base64.b64decode(filecontent)

    KEY_BYTES = KEY.encode("utf-8")

    XORed_string = bytes(
        byte ^ KEY_BYTES[i % len(KEY_BYTES)]
        for i, byte in enumerate(decoded_b64_bytes)
    ).decode("utf-8")

    return json.loads(XORed_string)


def dict_to_sts_autosave(save_dict: dict, save_path: str):
    json_string = json.dumps(save_dict)

    KEY_BYTES = KEY.encode("utf-8")

    XORed_string = bytes(
        byte ^ KEY_BYTES[i % len(KEY_BYTES)]
        for i, byte in enumerate(json_string.encode("utf-8"))
    ).decode("utf-8")

    encoded_b64_str = base64.b64encode(XORed_string.encode("utf-8")).decode("utf-8")

    Path(save_path).write_text(encoded_b64_str, encoding="utf-8")


def card_entry(id: str):
    return {"id": id, "misc": 0, "upgrades": 0}


def starter_deck(strikes = 5, defends = 5, bash = 1):
    deck = []
    for i in range(strikes):
        deck.append(card_entry("Strike_R"))
        
    for i in range(defends):
        deck.append(card_entry("Defend_R"))
        
    for i in range(bash):
        deck.append(card_entry("Bash"))

    return deck


def generate_act_1_easy(seed = None) -> dict:
    random.seed(seed)
    player_hp = random.randint(70, 80)
    deck = starter_deck()
    relics = [STARTER_RELIC]
    monster = random.choice(ACT_1_EASY_ENCOUNTERS)

    for i in range(random.randint(1, 4)):
        if random.randint(1, 10) <= 3: # 3/10 chance
            deck.append(card_entry(random.choice(UNCOMMON_CARDS)))
        else:
            deck.append(card_entry(random.choice(COMMON_CARDS)))

    if random.randint(1, 10) <= 3:
        relics.append(random.choice(COMMON_RELICS))
    
    return_val = {
        "cards": deck, 
        "relics": relics, 
        "monster_list": [monster], 
        "current_room": CURR_MONSTER, 
        "current_health": player_hp   
    }

    return return_val


def generate_act_1_hard(seed = None) -> dict:
    random.seed(seed)
    player_hp = min(80, random.randint(67, 90))
    deck = starter_deck()
    relics = [STARTER_RELIC]
    monster = random.choice(ACT_1_HARD_ENCOUNTERS)

    # cards
    for i in range(random.randint(1, 4)):
        deck.append(card_entry(random.choice(COMMON_CARDS)))

    for i in range(random.randint(1,2)):
        deck.append(card_entry(random.choice(UNCOMMON_CARDS)))

    for i in range(max(0, random.randint(-10, 1))): 
        deck.append(card_entry(random.choice(RARE_CARDS)))

    # relics
    for i in range(random.randint(1, 3)):
        roll = random.randint(1, 10)
        if  roll <= 4:
            relics.append(random.choice(COMMON_RELICS))
        elif roll <= 8:
            relics.append(random.choice(UNCOMMON_RELICS))
        else:
            relics.append(random.choice(RARE_RELICS))

    return_val = {
        "cards": deck, 
        "relics": relics, 
        "monster_list": [monster], 
        "current_room": CURR_MONSTER, 
        "current_health": player_hp   
    }
    
    return return_val


def generate_act_1_elite(seed = None) -> dict:
    random.seed(seed)
    player_hp = min(80, random.randint(67, 80))
    deck = starter_deck()
    relics = [STARTER_RELIC]
    elite = random.choice(ACT_1_ELITE_ENCOUNTERS)

    # cards
    for i in range(random.randint(1, 3)):
        deck.append(card_entry(random.choice(COMMON_CARDS)))

    for i in range(random.randint(1,3)):
        deck.append(card_entry(random.choice(UNCOMMON_CARDS)))

    for i in range(max(0, random.randint(-10, 1))): 
        deck.append(card_entry(random.choice(RARE_CARDS)))

    # relics
    for i in range(random.randint(1, 3)):
        roll = random.randint(1, 10)
        if  roll <= 4:
            relics.append(random.choice(COMMON_RELICS))
        elif roll <= 8:
            relics.append(random.choice(UNCOMMON_RELICS))
        else:
            relics.append(random.choice(RARE_RELICS))

    return_val = {
        "cards": deck, 
        "relics": relics, 
        "elite_monster_list": [elite], 
        "current_room": CURR_MONSTER_ELITE, 
        "current_health": player_hp   
    }
    
    return return_val