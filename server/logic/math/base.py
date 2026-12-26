import random
from treys import Card, Evaluator, Deck
import math

class Player:
    """
    This class takes player details from table, and defines player object's behaivor.
    """
    def __init__(self, hand, street, position, action, amount, pot_size, board):
        self.hand = hand
        self.street = street
        self.position = position
        self.action = action
        self.amount = amount
        self.pot_size = pot_size
        self.board = board

class Opponent:
    """
    This class takes opponent details from table, and defines each opponents behaivor.
    """
    def __init__(self, position, type, action, ranges, out_cards):
        self.position = position
        self.type = type
        self.action = action
        self.ranges = ranges
        self.out_cards = out_cards

    def grab_range(self):
        """
        This method goes inside dictionary of hand_rank.json and grabs 
        and returns specific hand range list based on opponent's position, type, and action.
        """
        return self.ranges[self.position][self.type][self.action]
    
    def calculate_hand_range(self):
        """
        This method checks if player's hand is in oppenent's 
        range list and filters out hands that has same as player's cards.
        """
        return [hand for hand in self.grab_range() if set(self.out_cards).isdisjoint(hand[:2])]

class Simulator:
    """
    This class defines behaivor of simulator object that runs 10000 times on each hand of player
    and provides important details to make informed decisions.
    """
    def __init__(self, player: Player, opp_list):
        self.player = player
        self.opponets = opp_list
        self.deck = Deck()
        self.evaluator = Evaluator()
        self.wins = 0

    def all_players_hand_range(self):
        """
        This method gets raw hand range for each opponent from hand_rank.json 
        then splits that list into 2 lists. One list that contains only hands 
        and other list that contains only weights

        It only takes self as a parameter

        It uses 'calculate_hand_range()' method to get each opponent's range
        """
        raw_hand_range = [opp.calculate_hand_range() for opp in self.opponents]
        only_hands = [[[Card.new(card) for card in hand[:2]] 
                                       for hand in h_range] 
                                       for h_range in raw_hand_range]
        only_weights = [[hand[-1] for hand in h_range] 
                                  for h_range in raw_hand_range]
        return only_hands, only_weights

    def out_cards_list(self):
        hero_hand = {Card.new(card) for card in self.player.hand}
        board = {Card.new(card) for card in self.player.board}
        return hero_hand + board

    def deck_set(self):
        return {Card.new(card) for card in self.deck.cards if card not in self.out_cards_list()}
    
    def preparing_unique_opp(dead_cards, hands_list, weights_list):
        """
        This method turns raw opponent hand list and weight list into unique lists 
        by filtering cards that are already given to previous players or our in the board.

        It takes 3 parameters:
            1. dead_cards which is list of already known cards
            2. hands_list which is each opponents chosen raw hand ranges
            3. weights_list which is list weights of each hand in hands_list
        
        It returns tuple of 2 lists:
            1. unique_hands which is hand range of each opponent 
            that does not contain same cards in dead_cards set
        """
        unique_hands = []
        unique_weights = []
        for hand, weight in zip(hands_list, weights_list):
            if hand[0] not in dead_cards and hand[1] not in dead_cards:
                unique_hands.append(hand)
                unique_weights.append(weight)
        return unique_hands, unique_weights

    def choosing_hands(self):
        """
        This method chooses random hand for each opponent based on their unique lists.
        It also updates dead cards after dealing card for each opponent.

        It takes only self as a parameter to zip each opponent's hand range list and weight

        It uses 'preparing_unique_opp()' to filter out cards that are already out

        It returns all opponents chosen hands as a all_opp_hands list and all knowb cards as a dead_cards set
        """
        dead_cards = self.out_cards_list()
        only_hands = self.all_players_hand_range()[0]
        only_weights = self.all_players_hand_range()[1]
        all_opp_hands = []
        for hands_list, weights_list in zip(only_hands, only_weights):
            opp_hnds, opp_weights = self.preparing_unique_opp(dead_cards, hands_list, weights_list)[0]
            chosen_hand = random.choices(opp_hnds, weights=opp_weights, k=1)[0]
            all_opp_hands.append(chosen_hand)
            dead_cards.update(chosen_hand)
        return all_opp_hands, dead_cards

    #Endees dooshoo zasna

    def simulate(self):
        """
        This method runs the simulation 10000 times based on hand of player
        and hand range of all opponents.
        """
        for i in range(1, 10001):
            #choosing_hands function goes here and gets invoked 10000 times
            #for each time all_opp_hands and dead_cards would be different
            #then I need to calculate each players point based on board and hand 

            if self.player.street == "preflop":
                deck = [card for card in deck if card not in known_cards]
                board = random.sample(deck, 5)
            elif self.player.street == "flop":
                deck = [card for card in deck if card not in known_cards]
                board = random.sample(deck, 3)
            elif self.player.street == "turn":
                deck = [card for card in deck if card not in known_cards | card not in self.player.board]
                board = random.sample(deck, 1)
            elif self.player.street == "river":
                deck = [card for card in deck if card not in known_cards | card not in self.player.board]
                board = random.sample(deck, 1)

            evaluted_all_hands = sorted([self.evaluator.evaluate(board, hand) for hand in all_hands])
        
            strongest = evaluted_all_hands[0]

            ties = 0
            for i in range(1, len(evaluted_all_hands)):
                if evaluted_all_hands[i] == strongest:
                    ties += 1

            if self.evaluator.evaluate(board, hero_hand) < strongest:
                wins += 1
            elif self.evaluator.evaluate(board, hero_hand) == strongest:
                wins += 1/2
                if ties > 0:
                    wins += 1/(ties + 2)

    def ev(self):
        return ((self.wins/10000) * self.player.pot_size) + (((10000 - self.wins) / 10000) * (-(self.player.amount)))
   
    def standard_div(self):
        var = (self.wins/10000) * math.pow(self.player.pot_size - self.ev()) + ((10000 - self.wins) / 10000) * math.pow(-(self.player.amount - self.ev()))
        return math.sqrt(var)
    
    