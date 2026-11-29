import gymnasium as gym
import numpy as np
from gymnasium import spaces

import gymnasium as gym
import numpy as np
from gymnasium import spaces

class GameEnv(gym.Env):
    def __init__(self, game, observation_size, number_of_actions):
        super().__init__()
        self.game = game

        high = np.ones(observation_size, dtype=np.float32)
        high[3] = 3.0  # use each feature's actual maximum

        self.observation_space = spaces.Box(
            low=np.zeros(observation_size, dtype=np.float32),
            high=high,
            dtype=np.float32,
        )

        # Every action has a fixed integer ID: 0 through N-1.
        self.action_space = spaces.Discrete(number_of_actions)

    def action_masks(self):
        # Return one True/False value for every action.
        # True means legal; False means illegal.
        mask = np.asarray(self.game.legal_action_mask(), dtype=bool)

        assert mask.shape == (self.action_space.n,)
        assert mask.any(), "At least one action must be legal"
        return mask

    def reset(self, seed=None, options=None):
        super().reset(seed=seed)
        self.game.reset_game()
        observation = np.asarray(
            self.game.get_state_array(), dtype=np.float32
        )
        return observation, {}

    def step(self, action):
        # The mask should ensure the chosen action is legal.
        observation, reward, terminated = self.game.apply_action(int(action))

        observation = np.asarray(observation, dtype=np.float32)
        truncated = False  # Set True if you stop an episode at a time limit.
        return observation, float(reward), bool(terminated), truncated, {}
