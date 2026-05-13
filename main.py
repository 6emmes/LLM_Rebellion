from game import Game
from game_data import GameData

def main():
    gd = GameData(player_count=6, message_limit=30)
    g = Game(gd)
    for i in range(7):
        print(f"======================================{i}=====================================")
        g.turn()
        if max(g.score_spy, g.score_resistance) > 50:
            break
        if g.messages > g.game_data.MESSAGE_LIMIT:
            print("message win")
            break
    print(f"g.spy_score: {g.score_spy}")
    print(f"g.score_resistance: {g.score_resistance}")

main()