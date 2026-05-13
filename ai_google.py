from pyexpat import model

from google import genai
from google.genai import types
from prompts import Prompts
from collections import defaultdict
import textwrap
import time

COLORS = {
    "red": "\033[31m",
    "green": "\033[32m",
    "yellow": "\033[33m",
    "blue": "\033[34m",
    "magenta": "\033[35m",
    "cyan": "\033[36m",
    "white": "\033[37m",
    "reset": "\033[0m",
}

class Ai:
    def __init__(self):
        self.prompts: None | Prompts = None
        self.rules = ""
        self.client = genai.Client(api_key="")
        # self.model = "gemma-3-27b-it" <- depricated
        # self.model = "gemma-4-31b-it"
        self.model = "gemini-3.1-flash-lite-preview"
        # self.model = "gemini-3-flash-preview"
        self.output_tokens = 0
        self.input_tokens = 0
        self.chats = 0

    def __del__(self):
        print(f"Total chats: {self.chats}")
        print(f"Total input tokens: {self.input_tokens}")
        print(f"Total output tokens: {self.output_tokens}")

    def _self_prompt(self, player):
        return self.rules + self.prompts.name(player) + self.prompts.state()

    def print(self, text, col="reset"):
        prefix = COLORS.get(col, COLORS["reset"])
        wrapped = textwrap.fill(text, width=60)
        print(f"{prefix}{wrapped}{COLORS['reset']}")

    def _update_usage(self, response):
        usage = response.usage_metadata
        output = usage.candidates_token_count
        if output is None:
            output = 0

        input = usage.prompt_token_count
        self.output_tokens += output
        self.input_tokens += input
        self.chats += 1
        time.sleep(6)
        print(f"I:{self.input_tokens} O:{self.output_tokens}")

    def _generate(self, player, prompt):
        if player.oldest:
            old = "old"
        else:
            old = "---"
        if player.large:
            print(f"------------------------------***{player.name}***-------------------------------{old}")
            # model = "gemini-3.1-flash-lite-preview"
            model = "gemini-3-flash-preview"
        else:
            print(f"---------------------------------{player.name}----------------------------------{old}")
            model = self.model
        response = self.client.models.generate_content(model = model, contents = prompt)
        self._update_usage(response)
        s = response.text
        return s

    def pick_team(self, player, players):
        prompt = self._self_prompt(player) + self.prompts.pick_team(players)
        # print(prompt)
        s = self._generate(player, prompt)
        self.print(s, "blue")
        s = s.split("TEAM:")[-1]
        team = []
        for c in s:
            if c.isupper():
                team.append(c)
        return team
    
    def message(self, player, team, votes):
        votes_prompt = self.prompts.others_votes(votes)
        prompt = self._self_prompt(player) + votes_prompt + self.prompts.message(team)
        # print(prompt)
        s = self._generate(player, prompt)
        self.print(s, "green")
        data = defaultdict(str)
        for line in s.splitlines():
            if ":" in line:
                key, value = line.split(":", 1)
                data[key.strip()] = value.strip()
        v = data["VOTE"]
        if "YAY" in v:
            vote = True
        elif "NAY" in v:
            vote = False
        else:
            vote = None
        s = data["MESSAGE"]
        if any(ch.isalpha() for ch in s):
            assert "YES" in data["SHOULD_MESSAGE"]
            return s, vote
        else:
            assert "NO" in data["SHOULD_MESSAGE"]
            return None, vote

    def vote(self, player, team):
        prompt = self._self_prompt(player) + self.prompts.vote(team)
        # print(prompt)
        s = self._generate(player, prompt)
        self.print(s, "yellow")
        s = s.split("VOTE:")[-1]
        if "YAY" in s:
            return True
        else:
            return False
        
    def mission(self, player):
        prompt = self._self_prompt(player) + self.prompts.mission()
        s = self._generate(player, prompt)
        self.print(s, "red")
        s = s.split("ANSWER:")[-1]
        return int(''.join(filter(str.isdigit, s)))