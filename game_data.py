
class GameData:
    def __init__(self, player_count, message_limit=25):
        self.PLAYER_COUNT = player_count
        self.SPY_COUNT = player_count // 3
        self.TEAM_SIZE = player_count // 3 + 1
        self.VOTING = player_count - 1
        self.VOTES_NEEDED = self.VOTING // 2 + 1
        self.MESSAGE_LIMIT = message_limit
        self.factor_scale = 1
        self.FACTORS = [2, 3, 5, 7, 11]
        self.LARGE_COUNT = 2
        self.WINNING_SCORE = 60
