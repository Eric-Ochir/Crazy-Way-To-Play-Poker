import random
from treys import Card, Evaluator, Deck
import math

class Player:
    def __init__(self, hand, street, position, action, amount, pot_size, board):
        self.hand = hand
        self.street = street
        self.position = position
        self.action = action
        self.amount = amount
        self.pot_size = pot_size
        self.board = board

class Opponent:
    def __init__(self, position, type, action):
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
    def __init__(self, player: Player, opp_list, deck):
        self.player = player
        self.opponets = opp_list
        self.deck = Deck()
        self.evaluator = Evaluator()
        self.wins = 0

    def simulate(self):
        all_opp_range = [opp.calculate_hand_range() for opp in self.opponents]
        hands = [[(Card.new(card) for card in hand[:2]) for hand in h_range] for h_range in all_opp_range]
        weights = [[hand[-1] for hand in h_range] for h_range in all_opp_range]
        ties = 0
        hero_hand = {Card.new(card) for card in self.player}
        games = 10000
        while games > 0:
            all_hands = [hero_hand]
            deck = (Card.new(card) for card in self.deck.cards if card not in self.player.hand)
            for opp_package in zip(hands, weights):
                for hand in opp_package[0]:
                    for out_card in all_hands:
                        if hand[0] or hand[1] in out_card:
                            opp_package[0].remove(hand)
                all_hands.append(set(random.choices(opp_package[0], weights=opp_package[1])[0]))

            all_hands.remove(hero_hand)

            known_cards = {card for hand in all_hands for card in hand}

            if self.player.street == "preflop":
                deck = {card for card in deck if card not in known_cards}
                board = random.sample(deck, 5)
            elif self.player.street == "flop":
                deck = {card for card in deck if card not in known_cards}
                board = random.sample(deck, 3)
            elif self.player.street == "turn":
                deck = {card for card in deck if card not in known_cards | card not in self.player.board}
                board = random.sample(deck, 1)
            elif self.player.street == "river":
                deck = {card for card in deck if card not in known_cards | card not in self.player.board}
                board = random.sample(deck, 1)

            for hd in all_hands:

                # Bug neg ursuldugchiig ylah burt 1 wins nemegdej baina 

                if self.evaluator.evaluate(board, hd) > self.evaluator.evaluate(board, hero_hand):
                    wins += 1
                elif self.evaluator.evaluate(board, hd) == self.evaluator.evaluate(board, hero_hand):
                    ties += 1
                else:
                    continue
                if ties > 0:
                    wins += 1/ties
            games = -1 

    def ev(self):
        return ((self.wins/10000) * self.player.pot_size) + (((10000 - self.wins) / 10000) * (-(self.player.amount)))
   
    def standard_div(self):
        var = (self.wins/10000) * math.pow(self.player.pot_size - self.ev()) + ((10000 - self.wins) / 10000) * math.pow(-(self.player.amount - self.ev()))
        return math.sqrt(var)
    
    