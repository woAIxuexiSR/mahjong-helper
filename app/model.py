from __future__ import annotations

from copy import deepcopy

from app.constants import ALL_TILES, OPPONENT_ORDER, SUIT_TILES, Opponent, Suit, TileId

SafeState = dict[Opponent, dict[TileId, bool]]


class SafetyBoardModel:
    def __init__(self) -> None:
        self._state: SafeState = self._build_default_state()

    def _build_default_state(self) -> SafeState:
        return {
            opponent: {tile: False for tile in ALL_TILES}
            for opponent in OPPONENT_ORDER
        }

    def toggle(self, opponent: Opponent, tile: TileId) -> bool:
        next_value = not self._state[opponent][tile]
        self._state[opponent][tile] = next_value
        return next_value

    def is_safe(self, opponent: Opponent, tile: TileId) -> bool:
        return self._state[opponent][tile]

    def reset_opponent(self, opponent: Opponent) -> None:
        for tile in self._state[opponent]:
            self._state[opponent][tile] = False

    def reset_all(self) -> None:
        self._state = self._build_default_state()

    def tiles_for_suit(self, suit: Suit) -> list[TileId]:
        return SUIT_TILES[suit]

    def snapshot(self) -> SafeState:
        return deepcopy(self._state)
