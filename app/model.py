from __future__ import annotations

from copy import deepcopy
from typing import Literal

from app.constants import ALL_TILES, OPPONENT_ORDER, SUIT_TILES, Opponent, Suit, TileId

SafeState = dict[Opponent, dict[TileId, bool]]
Scenario = Literal["A", "B"]
SUJI_GROUPS: tuple[tuple[int, int], ...] = (
    (1, 4),
    (4, 7),
    (2, 5),
    (5, 8),
    (3, 6),
    (6, 9),
)
NUMBER_SUITS: tuple[Suit, ...] = ("man", "pin", "sou")


class SafetyBoardModel:
    def __init__(self) -> None:
        self._state_by_scenario: dict[Scenario, SafeState] = {
            "A": self._build_default_state(),
            "B": self._build_default_state(),
        }

    def _build_default_state(self) -> SafeState:
        return {
            opponent: {tile: False for tile in ALL_TILES}
            for opponent in OPPONENT_ORDER
        }

    def _sync_a_tile_to_b(self, opponent: Opponent, tile: TileId) -> None:
        self._state_by_scenario["B"][opponent][tile] = self._state_by_scenario["A"][opponent][tile]

    def _sync_a_opponent_to_b(self, opponent: Opponent) -> None:
        self._state_by_scenario["B"][opponent] = deepcopy(self._state_by_scenario["A"][opponent])

    def toggle(self, opponent: Opponent, tile: TileId, scenario: Scenario = "A") -> bool:
        state = self._state_by_scenario[scenario]
        next_value = not state[opponent][tile]
        state[opponent][tile] = next_value
        if scenario == "A":
            self._sync_a_tile_to_b(opponent, tile)
        return next_value

    def is_safe(self, opponent: Opponent, tile: TileId, scenario: Scenario = "A") -> bool:
        return self._state_by_scenario[scenario][opponent][tile]

    def reset_opponent(self, opponent: Opponent, scenario: Scenario = "A") -> None:
        _ = scenario
        for tile in self._state_by_scenario["A"][opponent]:
            self._state_by_scenario["A"][opponent][tile] = False
        for tile in self._state_by_scenario["B"][opponent]:
            self._state_by_scenario["B"][opponent][tile] = False

    def reset_all(self, scenario: Scenario = "A") -> None:
        _ = scenario
        self._state_by_scenario["A"] = self._build_default_state()
        self._state_by_scenario["B"] = self._build_default_state()

    def tiles_for_suit(self, suit: Suit) -> list[TileId]:
        return SUIT_TILES[suit]

    def snapshot(self, scenario: Scenario = "A") -> SafeState:
        return deepcopy(self._state_by_scenario[scenario])

    def remaining_suji_group_count(self, opponent: Opponent, scenario: Scenario = "A") -> int:
        safe_groups = 0
        state = self._state_by_scenario[scenario]
        for suit in NUMBER_SUITS:
            suffix = suit[0]
            for left, right in SUJI_GROUPS:
                left_tile = f"{left}{suffix}"
                right_tile = f"{right}{suffix}"
                if state[opponent][left_tile] or state[opponent][right_tile]:
                    safe_groups += 1
        return 18 - safe_groups

    def good_shape_deal_in_rate(self, opponent: Opponent, scenario: Scenario = "A") -> float:
        remaining = self.remaining_suji_group_count(opponent, scenario)
        if remaining <= 0:
            return 0.0
        return 1 / remaining * 100
