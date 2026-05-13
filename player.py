import random
from game_data import GameData
from ai_google import Ai

class Player:
    voted = False
    def __init__(self, game_data:GameData, name, i):
        self.game_data = game_data
        self.name = name
        self.index = i
        self.spy = False
        self.oldest = False
    
class RandomPlayer(Player):
    def pick_team(self, player_names):
        players_cpy = []
        for p in player_names.keys():
            if p is not self.name:
                players_cpy.append(p)
        return random.sample(players_cpy, self.game_data.TEAM_SIZE)
    
    def message(self, team):
        return None, None
    
    def vote(self, team):
        return True
    
    def mission(self, goal, answers):
        my_goal = goal
        for a in answers:
            my_goal = my_goal/a
        if int(my_goal) != my_goal:
            return 1
        for i in  reversed(self.game_data.FACTORS):
            if my_goal%i==0:
                return i

class AIPlayer(Player):
    def __init__(self, game_data:GameData, ai:Ai, name, i):
        super().__init__(game_data, name, i)
        self.ai = ai
        self.large = False

    def pick_team(self,player_names):
        players_cpy = []
        for p in player_names:
            if p is not self:
                players_cpy.append(p.name)
        team_names = self.ai.pick_team(self, players_cpy)
        # team = [player_names[n] for n in team_names]
        return team_names
    
    def message(self, team, votes):
        return self.ai.message(self, team, votes)

    def vote(self, team):
        return self.ai.vote(self, team)
    
    def mission(self):
        return self.ai.mission(self)