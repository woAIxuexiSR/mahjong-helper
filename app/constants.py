from __future__ import annotations

from pathlib import Path
from typing import Literal

Opponent = Literal["kamicha", "toimen", "shimocha"]
Suit = Literal["man", "pin", "sou", "honor"]
TileId = Literal[
    "1m",
    "2m",
    "3m",
    "4m",
    "5m",
    "6m",
    "7m",
    "8m",
    "9m",
    "1p",
    "2p",
    "3p",
    "4p",
    "5p",
    "6p",
    "7p",
    "8p",
    "9p",
    "1s",
    "2s",
    "3s",
    "4s",
    "5s",
    "6s",
    "7s",
    "8s",
    "9s",
    "E",
    "S",
    "W",
    "N",
    "P",
    "F",
    "C",
]

OPPONENT_LABELS: dict[Opponent, str] = {
    "kamicha": "\u4e0a\u5bb6",
    "toimen": "\u5bf9\u5bb6",
    "shimocha": "\u4e0b\u5bb6",
}
OPPONENT_ORDER: list[Opponent] = ["kamicha", "toimen", "shimocha"]

SUIT_LABELS: dict[Suit, str] = {
    "man": "\u4e07",
    "pin": "\u7b52",
    "sou": "\u7d22",
    "honor": "\u5b57\u724c",
}
SUIT_ORDER: list[Suit] = ["man", "pin", "sou", "honor"]

SUIT_TILES: dict[Suit, list[TileId]] = {
    "man": [f"{i}m" for i in range(1, 10)],  # type: ignore[list-item]
    "pin": [f"{i}p" for i in range(1, 10)],  # type: ignore[list-item]
    "sou": [f"{i}s" for i in range(1, 10)],  # type: ignore[list-item]
    "honor": ["E", "S", "W", "N", "P", "F", "C"],
}

ALL_TILES: list[TileId] = [tile for suit in SUIT_ORDER for tile in SUIT_TILES[suit]]

TILE_IMAGE_DIR = Path(__file__).resolve().parent.parent / "assets" / "tiles"
