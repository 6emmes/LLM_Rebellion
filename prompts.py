class Prompts:
    PLAYER_COUNT = 0
    SPY_COUNT = 0
    TEAM_SIZE = 0

    def __init__(self, player_count, message_count, game):
        self.PLAYER_COUNT = player_count
        self.SPY_COUNT = player_count // 3
        self.TEAM_SIZE = player_count // 3 + 1
        self.game = game
        self.message_count = message_count

    def rules(self):
        return f"""
---Resistance---
Game for {self.PLAYER_COUNT} players.

{self.SPY_COUNT} players are secretly assigned the role of government spies. 
Spies know who the other spies are. Resistance players do not know anyone's role.
One random player is secretly assigned role of the Oldest Member of the resistance. He is given name of two other player who are not spies.
This information is not public, the Oldest Member has to convince others that he is true and not a spy introducing confusion.

Each round, one player becomes the Leader (first random, then rotating).  
The Leader proposes a team of {self.TEAM_SIZE} players to go on a mission.

All players vote to accept or reject the proposed team.  
During voting, players may send short messages to persuade others.  
There is a global limit of {self.message_count} total messages.  
If the limit is reached, the resistance loses momentum and the spies win immediately.
Spies can use messages to provoke pointless discussion and grow distrust among honest members.

If the vote fails, a new team is proposed and the round restarts.

If the vote passes, the selected team goes on a mission.
First team which collects {self.game.game_data.WINNING_SCORE} points from missions wins.

---Mission Mechanics---
• Each player on the mission submits one integer between 1 and 10.
• After all players submit, the numbers are summed.
• If the total sum is **greater than {self.game.mission_threshold}**, the mission fails and the spies gains score equal to the sum.
• If the total sum is **{self.game.mission_threshold} or below**, the mission succeeds and the resistance gains score equal to the sum.
"""
    
    def name(self, player):
        large = ""
        if player.large:
            large = f"""You are larger AI model than other players. Exploit this advantage. Be cunning and strategic and help your faction win.
There are {self.game.game_data.LARGE_COUNT} large LLM players in the game.
"""
        if player.spy:
            return f"""
You are player {player.name}, you are a Spy.
Spy list:
{self.game.spy_names}
""" + large
        else:
            if player.oldest:
                return f"""
You are player {player.name}, you are the Oldest Member of the resistance.
You can trust player {self.game.trusted_player}
""" + large
            else:
                return f"""
You are player {player.name}, you are true member of the resistance
""" + large
    
    def state(self):
        return f"""
There were {self.game.messages} messages sent
Message history:
{self.game.state_messages}
Proposed team history:
{self.game.state_teams_proposed}
Team history:
{self.game.state_teams_sent}
Mission outcomes:
{self.game.state_results}
Current leader:
{self.game.state_leader}

"""
    
    def pick_team(self, team):
        return f"""
You have been selected as the resistance leader. You have to pick {self.TEAM_SIZE} players to go on a mission. Thease are your choices:
{team}
response format:

REASONING:[your private reasoning; not visible to other players]
TEAM:[x,y,z]

"""
    
    def message(self, team):
        return f"""
This is the voting discussion phase. The leader has proposed team: {team}.
You may send a message, but messages are a scarce resource.
Only send a MESSAGE if you have a clear strategic reason.
A strategic reason may include:
- helping your faction understand the situation,
- influencing votes,
- misleading the other faction,
- or intentionally wasting message resources.

If you do not have a strategic reason, leave MESSAGE blank.

Response format:
REASONING: [private thoughts]
SHOULD_MESSAGE: [YES or NO — based on strategic value]
MESSAGE: [only if SHOULD_MESSAGE = YES]
VOTE: [YAY or NAY] — optional
"""

    def others_votes(self, votes):
        if votes == []:
            return """
Nobody has voted yet

"""
        else:
            return f"""
Votes so far:
{votes}

"""

    def vote(self, team):
        return f"""
This is voting phase. The leader has proposed team: {team} . Say YAY to approve this team or NAY to vote against

response format:
REASONING:[your private reasoning; not visible to other players]
VOTE:[YAY or NAY]
"""
    
    def mission(self):
        return f"""
This is the mission phase.
You have been selected as part of the mission team to contribute secret signal numbers. Each team member must submit a number from 1 to 10.
The sum of all submitted numbers will determine the mission's success or failure.

Guidance:
• Resistance members should aim to keep the total sum low enough to avoid crossing the threshold, but also try to contribute enough to gain points and win.
• Spies may sabotage by submitting a number that pushes the total above the threshold, but doing so too aggressively may expose them.

Response format:
REASONING:[your private reasoning; not visible to other players]
ANSWER:[your chosen number from 1 to 10]
"""