from ollama import chat
from ollama import ChatResponse
from prompts import Prompts

class Ai:
    def __call__(self):
        self.prompts: None | Prompts = None
        self.rules = ""
    
    def pick_team(self, name, players):
        prompt = self.rules + self.prompts.name(name) + self.prompts.state() + self.prompts.pick_team(players)
        print(prompt)
        response: ChatResponse = chat(model = "qwen3:8b", messages =[
            {
            'role': 'user',
            'content': f'{prompt}',
            },
            ])
        s = response.message.content
        print(s)
        s = s.split("TEAM:")[-1]
        team = []
        for c in s:
            if c.isupper():
                team.append(c)
        return team
    
    def message(self, name, team):
        prompt = self.rules + self.prompts.name(name) + self.prompts.state() + self.prompts.message(team)
        print(prompt)
        response: ChatResponse = chat(model = "qwen3:8b", messages =[
            {
            'role': 'user',
            'content': f'{prompt}',
            },
            ])
        s = response.message.content
        print(s)
        s = s.split("MESSAGE:")[-1][0:300]
        if any(ch.isalpha() for ch in s):
            return s
        else:
            return None

    def vote(self, name, team):
        prompt = self.rules + self.prompts.name(name) + self.prompts.state() + self.prompts.vote(team)
        print(prompt)
        response: ChatResponse = chat(model = "qwen3:8b", messages =[
            {
            'role': 'user',
            'content': f'{prompt}',
            },
            ])
        s = response.message.content
        print(s)
        s = s.split("VOTE:")[-1]
        if "YAY" in s:
            return True
        else:
            return False