from game_data import GameData
from player import Player, RandomPlayer, AIPlayer
from prompts import Prompts
from ai_google import Ai
import random

class Game:
    def __init__(self, game_data:GameData):
        self.game_data = game_data
        self.messages = 0
        self.score_resistance = 0
        self.score_spy = 0
        self.players = []
        self.name_player = {}
        self.spies = []
        self.spy_names = []
        self.state_messages = []
        self.state_results = []
        self.state_teams_sent = []
        self.state_teams_proposed = []
        self.state_leader = ""
        self.trusted_player = []
        self.leader_id = 0
        self.mission_threshold = 5 * game_data.TEAM_SIZE + 1
        self.ai:Ai = Ai()
        if self.ai is not None:
            self.prompts = Prompts(self.game_data.PLAYER_COUNT, self.game_data.MESSAGE_LIMIT, self)
            self.ai.prompts = self.prompts
            self.ai.rules = self.prompts.rules()
            self.init_players(AIPlayer)
        else:
            self.init_players(RandomPlayer)

    def init_players(self, player:Player):
        for n in range(self.game_data.PLAYER_COUNT):
            if self.ai is not None:
                new_player = player(self.game_data, self.ai, chr(ord('A')+n), n)
            else:
                new_player = player(self.game_data, chr(ord('A')+n), n)
            self.players.append(new_player)
            self.name_player[new_player.name] = new_player
        random.seed(11)
        self.spies = random.sample(self.players, self.game_data.SPY_COUNT)
        self.spy_names = [s.name for s in self.spies]
        for s in self.spies:
            s.spy = True
        resistance = []
        for p in self.players:
            if not p.spy:
                resistance.append(p)
        oldest = random.sample(resistance, 1)[0]
        oldest.oldest = True
        resistance.remove(oldest)
        self.trusted_player = [p.name for p in random.sample(resistance, 2)]
        for p in random.sample(self.players, self.game_data.LARGE_COUNT):
            p.large = True


    def turn(self):
        leader = self.players[self.leader_id]
        self.state_leader = leader.name
        team_names = leader.pick_team(self.players)
        team = []
        for tn in team_names:
            team.append(self.name_player[tn])
        self.state_teams_proposed.append(team)
        if not self._team_vote(leader, team_names):
            self.leader_id = (self.leader_id + 1) % self.game_data.PLAYER_COUNT
            return
        signals = self._mission(team)
        
        self.leader_id = (self.leader_id + 1) % self.game_data.PLAYER_COUNT
        self.state_results.append(self._process_answers(signals))
        self.state_teams_sent.append(team_names)
        print(self.state_results)

    def _str_vote(self, vote):
        if vote:
            return 'YAY'
        else:
            return 'NAY'
    
    def _team_vote(self, leader, team):
        votes = []
        votes_str = []
        while True:
            m_send = 0
            for p in self.players:
                if p is not leader:
                    msg, vote = p.message(team, votes_str)
                    if msg is not None:
                        self.messages += 1
                        m_send+=1
                        msg = "FROM "+p.name+": "+msg
                        self.state_messages.append(msg)
                    if vote is not None:
                        print(f"VOTE: {vote}")
                        votes.append(vote)
                        votes_str.append(self._str_vote(vote))
                        p.voted = True
            if m_send < len(self.players)-1:
                break
            if self.game_data.VOTING== len(votes):
                return sum(votes) >= self.game_data.VOTES_NEEDED

        for p in self.players:
            if p is not leader:
                if p.voted:
                    continue
                vote = p.vote(team)
                print(f"VOTE: {vote}")
                votes.append(vote)
                votes_str.append(self._str_vote(vote))
        print(f"VOTES: {votes}")
        return sum(votes) >= self.game_data.VOTES_NEEDED

    def _mission(self, team):
        signal = 0
        answers = []
        new_team = team.copy()
        random.shuffle(new_team)
        for p in new_team:
            s =  p.mission()
            answers.append(s)
            signal += s
        if signal > self.mission_threshold:
            self.score_spy += signal
        else:
             self.score_resistance += signal
        return answers
    
    def _generate_goal(self):
        goal = 1
        factors = random.sample(self.game_data.FACTORS, self.game_data.TEAM_SIZE)
        for i in range(self.game_data.TEAM_SIZE):
            scale = random.randint(1,self.game_data.factor_scale)
            factor = factors[i]
            goal = goal * factor ** scale
        return goal
    
    def _process_answers(self, answers):
        output = ""
        sum = 0
        for a in answers[:-1]:
            sum += a
            output += str(a) + " + "
        sum += answers[-1]
        if sum > self.mission_threshold:
            output = "SPY WIN: " + output
        else:
            output = "RESISTANCE WIN: " + output
        output += str(answers[-1]) + " = " + str(sum)
        return output
