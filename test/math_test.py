import pytest
from server.logic.math.base import Player, Opponent, Simulator
import json

with open("server/db/hand_rank.json", "r", encoding="utf-8") as f:
    data = json.load(f)

player = Player(hand=["As", "Qs"], street="preflop", position="Late",
                action="call", amount=100, pot_size=300, board=[])

ranges = {
          "Early": 
          {
            "LAG": 
                  {
                  "Raise": [["As", "Ah", 1.0], ["Ah", "Ad", 1.0]],
                  "Call": [["Js", "Ts", 0.8], ["Ad", "5d", 0.3]]
                  }
          },
          "Late": 
          {
            "LAP": 
                  {
                    "Raise": [["As", "Ah", 1.0], ["Ah", "Ad", 1.0]],
                    "Call": [["Js", "Ts", 0.8], ["Ad", "5d", 0.3]]
                  }
          }
        }

opponents = []
opponents.append(Opponent(position="Early", type="LAG",
                          action="Raise", ranges=ranges, out_cards=player.hand))
opponents.append(Opponent(position="Late", type="LAP", 
                          action="Call", ranges=ranges, out_cards=player.hand))
def test_hand_range():
    """
    This function tests if calculate_hand_range() works properly on given outputs.
    """
    hand_range = opponents[0].calculate_hand_range()
    assert hand_range == [["Ah", "Ad", 1.0]]

sim = Simulator(player, opponents)

def test_choosing_hand():
    """
    This function tests if choosing_hands() method of Simulator class 
    instance working properly and returning expected outcomes.
    """

