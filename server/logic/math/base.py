import random
from treys import Card, Evaluator, Deck
import math

class Player:
    """Takes player details from table, and defines player object's behaivor.

    Attributes:
        hand: Player's card pair.
        street: Current street.
        position: Player's position.
        action: Player's action (call or raise).
        amount: Amount that player needs to make action.
        pot_size: Current pot size.
        board: Board of current street.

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
    """Takes opponent details from table, and defines each opponents behaivor.
    
    Attributes:
        position: Opponent player's position.
        type: Opponent player's type.
        action: Opponent player's action.
        ranges: Dictionary of ranges for each opponent case.
        out_cards: List of already know cards.
    """
    def __init__(self, position, type, action, ranges, out_cards):
        self.position = position
        self.type = type
        self.action = action
        self.ranges = ranges
        self.out_cards = out_cards

    def grab_range(self) -> list:
        """Grabs nested hand range list for opponent."""
        return self.ranges[self.position][self.type][self.action]
    
    def calculate_hand_range(self) -> list:
        """Calculates hand range for each opponent"""
        return [hand for hand in self.grab_range() if set(self.out_cards).isdisjoint(hand[:2])]

class Simulator:
    """Run Monte Carlo Poker simulations to estimate win equity and EV.

    Attributes:
        player: Hero Player class instance.
        opponents: List of Opponent class instances.
        deck: Deck class instance of treys library.
        evaluator: Evaluator class instance of treys library.
        wins: number of wins that player gets.
        matchs: number of matches that Monte Carlo simulation runs
    """
    def __init__(self, player: Player, opp_list: list[Opponent], number: int):
        self.player = player
        self.opponents = opp_list
        self.deck = Deck()
        self.evaluator = Evaluator()
        self.matches = number
        self.wins = 0

    def separating_hands_weights(self) -> tuple:
        """Split raw hand range of each opponent into hands and weights lists.
        Returns:
            -only_hands: Nested list of card pairs for each opponent.
            -only_weights: Nested list of float weights matching each hand.
        """
        raw_hand_range = [opp.calculate_hand_range() for opp in self.opponents]
        only_hands = [[[Card.new(card) for card in hand[:2]] 
                                       for hand in h_range] 
                                       for h_range in raw_hand_range]
        only_weights = [[hand[-1] for hand in h_range] 
                                  for h_range in raw_hand_range]
        return only_hands, only_weights

    def out_cards_list(self) -> tuple:
        """Turns player hand and current board into ingers.

        Returns:
            -dead_cards: List of integer numbers represent.
            -each cards in player hand and board.
            -hero_hand: List of integer numbers of player hand.
        """
        hero_hand = {Card.new(card) for card in self.player.hand}
        board = {Card.new(card) for card in self.player.board}
        dead_cards = hero_hand | board
        return dead_cards, hero_hand

    def deck_set(self) -> set:
        """Turns deck cards into set of integer numbers."""
        return {card for card in self.deck.cards if card not in self.out_cards_list()[0]}
    
    def preparing_unique_opp(self, dead_cards, hands_list, weights_list) -> tuple:
        """Filter out opponent hands that collide already existing cards.

        args:
            -dead_cards: List of existing cards.
            -hands_list: Nested list of card pairs for each opponent.
            -weights_list: Nested list of float weights matching each hand.

        Returns:
            A tuple of (unique_hands, unique_weights) containing 
            only valid hands and matching weights.
        """
        unique_hands = []
        unique_weights = []
        for hand, weight in zip(hands_list, weights_list):
            if hand[0] not in dead_cards and hand[1] not in dead_cards:
                unique_hands.append(hand)
                unique_weights.append(weight)
        return unique_hands, unique_weights

    def choosing_hands(self) -> tuple:
        """Choose random hand from unique lists for each opponent.

        Returns:
            A tuple of (all_opp_hands, dead_cards) containing 
            all chosen hands of opponents and all known cards.
        """
        dead_cards = self.out_cards_list()[0]
        only_hands, only_weights = self.separating_hands_weights()
        all_opp_hands = []
        for hands_list, weights_list in zip(only_hands, only_weights):
            opp_hnds, opp_weights = self.preparing_unique_opp(dead_cards=dead_cards, hands_list=hands_list, weights_list=weights_list)
            chosen_hand = random.choices(opp_hnds, weights=opp_weights, k=1)[0]
            all_opp_hands.append(chosen_hand)
            dead_cards.update(chosen_hand)
        return all_opp_hands, dead_cards

    def simulate(self) -> None:
        """Runs Monte Carlo Simulation for 10000 times."""
        for _ in range(self.matches):
            opps_chosen_hands, all_dead_cards = self.choosing_hands()

            raw_deck = self.deck_set()
            deck = [card for card in raw_deck if card not in all_dead_cards]

            board = [Card.new(card) for card in self.player.board]

            if self.player.street == "preflop":
                board += random.sample(deck, 5)
            elif self.player.street == "flop":
                board += random.sample(deck, 3)
            elif self.player.street == "turn":
                board += random.sample(deck, 1)
            elif self.player.street == "river":
                board += random.sample(deck, 1)

            opponets_scores = sorted([self.evaluator.evaluate(board, hand) for hand in opps_chosen_hands])

            player_hand = list(self.out_cards_list()[1])
            player_score = self.evaluator.evaluate(board, player_hand)
        
            strongest = opponets_scores[0]
            ties = 0
            for i in range(1, len(opponets_scores) - 1):
                if opponets_scores[i] == strongest:
                    ties += 1

            if player_score < strongest:
                self.wins += 1
            elif player_score == strongest:
                if ties > 0:
                    self.wins += 1/(ties + 2)
                else:
                    self.wins += 1/2

    def ev(self) -> float:
        """Calculates expected value (EV) of player's decision."""
        return ((self.wins / self.matches) * self.player.pot_size) + (((self.matches - self.wins) / self.matches) * (-(self.player.amount)))
   
    def standard_dev(self) -> float:
        """Calculates standard deviation (STD) of player's decision."""
        var = (self.wins / self.matches) * math.pow(self.player.pot_size - self.ev(), 2) 
        + ((self.matches - self.wins) / self.matches) * math.pow(-(self.player.amount - self.ev()), 2)
        return math.sqrt(var)