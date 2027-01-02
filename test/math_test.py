from server.logic.math.base import Player, Opponent, Simulator
import pytest
import json
import random
import math

@pytest.fixture
def hand_range_sample() -> dict:
    """Mimics 'hand_rank.json' structure."""
    return {
        "Early": {
            "LAG": {
                  "Raise": [["As", "Ah", 1.0], 
                            ["Ah", "Ad", 1.0]],
                  "Call": [["Js", "Ts", 0.8], 
                           ["Ad", "5d", 0.3]]
            }
        },
        "Late": {
            "LAP": {
                  "Raise": [["As", "Ah", 1.0], 
                            ["Ac", "Kc", 1.0]],
                  "Call": [["Qs", "Ts", 0.8], 
                           ["Ac", "5c", 0.3]]
            }
        }
    }

@pytest.fixture
def card_to_int() -> dict:
    """Maps cards to integers."""
    return {
        "As": 268442665,
        "Ah": 268446761,
        "Ad": 268454953,
        "Ac": 268471337,
        "Qs": 67115551,
        "Qc": 67144223,
        "Jh": 33564957,
        "Tc": 16812055,
        "6c": 1082379,
        "5c": 557831
    }

@pytest.fixture
def hero() -> Player:
    """This Player object has street set to 'preflop' and board has 0 cards."""
    return Player(
        hand=["As", "Qs"], 
        street="preflop", 
        position="Late",
        action="call", 
        amount=100, 
        pot_size=300, 
        board=[]
    )

@pytest.fixture
def river_hero() -> Player:
    """This Player object has street set to 'river' and board has 4 cards."""
    return Player (
        hand=["Ac", "Qc"], 
        street="river", 
        position="Middle",
        action="raise", 
        amount=100, 
        pot_size=300, 
        board=["As", "Jh", "Tc", "6c"]
    )

@pytest.fixture
def opponents(hero: Player, hand_range_sample: dict) -> list[Opponent]:
    return [
        Opponent(
            position="Early", 
            type="LAG", 
            action="Raise", 
            ranges=hand_range_sample, 
            out_cards=hero.hand
        ),
        Opponent(
            position="Late", 
            type="LAP", 
            action="Call", 
            ranges=hand_range_sample, 
            out_cards=hero.hand
        )
        
    ]

@pytest.fixture
def simulator(hero: Player, opponents: list[Opponent]) -> Simulator:
    return Simulator(hero, opponents, number=10)

@pytest.fixture
def sim_for_ev_std() -> Simulator:
    return Simulator(
        player=Player(
            hand=["As", "Qs"], 
            street="river", 
            position="Late",
            action="call", 
            amount=100, 
            pot_size=300, 
            board=["Ah", "Qh", "Qd", "Qc"]
        ),
        opp_list=[
            Opponent(
                position="Late", 
                type="LAP", 
                action="Call", 
                ranges={
                    "Late": {
                        "LAP": {
                            "Call": [["Qs", "Ts", 0.8],
                                     ["Ac", "5c", 0.3]]
                        }
                    }
                }, 
                out_cards=["As", "Qs"]
            )
        ],
        number=10
    )

@pytest.fixture
def hand_rank() -> dict:
    """Converting hand_rank.json to dict"""
    with open("server/db/hand_rank.json", "r", encoding="utf-8") as f:
        return json.load(f)
    
@pytest.fixture
def big_data(hand_rank: dict) -> tuple:
    """Player object and Opponents list for testing simulate()"""

    real_hero = Player(
        hand=["As", "Ks"], 
        street="preflop", 
        position="Late", 
        action="raise", 
        amount=200, 
        pot_size=1000, 
        board=[]
    )

    real_opponents = [
        Opponent(
            position="Early", 
            type="LAP", 
            action="Raise", 
            ranges=hand_rank, 
            out_cards=real_hero.hand
        ),

        Opponent(
            position="Early", 
            type="TAG", 
            action="Call", 
            ranges=hand_rank, 
            out_cards=real_hero.hand
        ),

        Opponent(
            position="Middle", 
            type="LAG", 
            action="Call", 
            ranges=hand_rank, 
            out_cards=real_hero.hand
        ),

        Opponent(
            position="Early", 
            type="NIT", 
            action="Raise", 
            ranges=hand_rank, 
            out_cards=real_hero.hand
        ),

        Opponent(
            position="Late", 
            type="LAP", 
            action="Call", 
            ranges=hand_rank, 
            out_cards=real_hero.hand
        ),

        Opponent(
            position="Late", 
            type="LAG", 
            action="Call", 
            ranges=hand_rank, 
            out_cards=real_hero.hand
        ),

        Opponent(
            position="Late", 
            type="LAG", 
            action="Call", 
            ranges=hand_rank, 
            out_cards=real_hero.hand
        )
    ]
    return (real_hero, real_opponents)


class TestOpponent:
    def test_hand_range(self, opponents: list[Opponent]) -> None:
        """Tests calculate_hand_range()."""

        hand_range = opponents[0].calculate_hand_range()

        assert hand_range == [["Ah", "Ad", 1.0]]


class TestSimulator:
    def test_out_cards_list(self, simulator: Simulator, card_to_int: dict) -> None:
        """Tests out_cards_list()."""

        out_cards = simulator.out_cards_list()[0]

        assert out_cards == {card_to_int["As"], card_to_int["Qs"]}

    def test_separating_hands_weights(self, simulator: Simulator, card_to_int: dict) -> None:
        """Tests separating_hands_weights()."""

        only_hands, only_weights = simulator.separating_hands_weights()

        assert only_hands == [
            [[card_to_int["Ah"], card_to_int["Ad"]]], 
            [[card_to_int["Ac"], card_to_int["5c"]]]
        ]
        
        assert only_weights == [[1.0], [0.3]]

    def test_preparing_unique_opp(self, simulator: Simulator, card_to_int: dict) -> None:
        """Tests preparing_unique_opp()."""

        valid_hands, valid_weights = simulator.preparing_unique_opp(
            {card_to_int["As"], card_to_int["Qs"]},
            [[card_to_int["Ah"], card_to_int["Ad"]]], 
            [[1.0]]
        )
        
        assert valid_hands == [[card_to_int["Ah"], card_to_int["Ad"]]]

        assert valid_weights == [[1.0]]

    def test_choosing_hands(self, simulator: Simulator, card_to_int: dict) -> None:
        """Tests choosing_hands()"""
        chosen_hands, dead_cards = simulator.choosing_hands()

        assert chosen_hands == [
            [card_to_int["Ah"], card_to_int["Ad"]], 
            [card_to_int["Ac"], card_to_int["5c"]]
        ]
        
        assert dead_cards == {
            card_to_int["As"], card_to_int["Qs"], 
            card_to_int["Ah"], card_to_int["Ad"], 
            card_to_int["Ac"], card_to_int["5c"]
        }

    def test_simulate(self, big_data: tuple) -> None:
        """Tests simulate()"""
        random.seed(11)

        sim = Simulator(player=big_data[0], opp_list=big_data[1], number=10)

        opp_hands, dead_cards = sim.choosing_hands()

        assert len(opp_hands) == 7

        assert len(dead_cards) == 16

        sim.simulate()

        #--------------------
        #Calculating equities
        #--------------------

        wins = sim.wins
        loses = sim.matches - wins
        p_win = wins / sim.matches
        p_lose = loses / sim.matches

        assert p_win + p_lose == 1.0

    def test_non_empty_board(self, river_hero: Player, opponents: list[Opponent], card_to_int: dict) -> None:
        """Tests dead_cards when non empty board is given and remove blocked hands from hand range."""

        opponent = [opponents[0]]

        sim = Simulator(player=river_hero, opp_list=opponent, number=1)

        opp_hand, dead_cards = sim.choosing_hands()

        assert dead_cards == {
            card_to_int["Ac"], card_to_int["Qc"],
            card_to_int["As"], card_to_int["Jh"],
            card_to_int["Tc"], card_to_int["6c"],
            card_to_int["Ah"], card_to_int["Ad"]
        }
        
        assert opp_hand == [[card_to_int["Ah"], card_to_int["Ad"]]]

    def test_hero_card_dominance(self, hand_rank: dict) -> None:
        """Equity check against same opponent with strong and weak hands."""
        #----------------------------------------------------
        #random.seed() prevents from failure on each test run
        #----------------------------------------------------
        random.seed(11)

        strong_player = Player(
            hand=["As", "Ah"], 
            street="preflop", 
            position="Late",
            action="raise", 
            amount=100, 
            pot_size=300, 
            board=[]
        )

        opp_strong = Opponent(
            position="Early", 
            type="LAP", 
            action="Raise", 
            ranges=hand_rank, 
            out_cards=strong_player.hand
        )

        strong_sim = Simulator(player=strong_player, opp_list=[opp_strong], number=1000)
        strong_sim.simulate()
        strong_equity = strong_sim.wins / strong_sim.matches

        weak_player = Player(
            hand=["Ts", "9s"], 
            street="preflop", 
            position="Late",
            action="raise", 
            amount=100, 
            pot_size=300, 
            board=[]
        )

        opp_weak = Opponent(
            position="Early", 
            type="LAP", 
            action="Raise", 
            ranges=hand_rank, 
            out_cards=weak_player.hand
        )

        weak_sim = Simulator(player=weak_player, opp_list=[opp_weak], number=1000)
        weak_sim.simulate()
        weak_equity = weak_sim.wins / weak_sim.matches

        assert strong_equity > weak_equity


    def test_ev(self, sim_for_ev_std: Simulator) -> None:
        """Tests expected value"""
        sim_for_ev_std.simulate()
        ev = sim_for_ev_std.ev()

        #---------------------------------
        #Calculate expected value by hand.
        #---------------------------------

        wins = 10
        loses = 0
        pot_size = 300
        calling_amount = 100
        matches = 10
        exp_val = ((wins / matches) * pot_size) 
        + ((loses / matches) * (-calling_amount))             #Expected value is equal to pot_size(300) because player wins every match.

        assert ev == exp_val

    def test_std(self, sim_for_ev_std: Simulator) -> None:
        """Tests standard deviation"""
        sim_for_ev_std.simulate()
        std = sim_for_ev_std.standard_dev()

        #-------------------------------------
        #Calculate standard deviation by hand.
        #-------------------------------------

        wins = 10
        loses = 0
        pot_size = 300
        calling_amount = 100
        matches = 10
        ev = 300.0
        var = ((wins / matches) * math.pow((pot_size - ev), 2)) 
        + (loses/ matches) * math.pow((-calling_amount - ev), 2)
        st_dev = math.sqrt(var)          #Standard division is 0 because player wins every match with current hands therefore winning expected value is guarenteed.

        assert std == st_dev