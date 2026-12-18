import random
from treys import Card, Evaluator

class Player:
    def __init__(self, hand, street, position, action, amount, pot_size):
        self.hand = hand
        self.street = street
        self.position = position
        self.action = action
        self.amount = amount
        self.pot_size = pot_size

class Opponent:
    def __init__(self, position, type, action, amount):
        self.position = position
        self.type = type
        self.action = action

    def calculate_hand_range(self, out_cards, cards):
        hand_range = cards[self.position][self.type][self.action]
        for hand in hand_range:
            for card in out_cards:
                if card in hand:
                    hand_range.remove(hand)
        return  hand_range

class Simulator:
    def __init__(self, player: Player, opp_list):
        self.player = player
        self.opponets = opp_list

    def simulate(self):
        all_opp_range = [opp.calculate_hand_range() for opp in self.opponents]
        hands = [[hand[:2] for hand in h_range] for h_range in all_opp_range]
        weights = [[hand[-1] for hand in h_range] for h_range in all_opp_range]
        wins = 0

        #hero_hand = 
        #board = 
        #deck = 

        #for game in range(1, 10000):

        return wins

    def ev(self):
        pass
   
    def standard_div(self):
        pass
    
    def show_opp_hand_range(self):
        pass