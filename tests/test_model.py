from app.constants import OPPONENT_ORDER
from app.model import SafetyBoardModel


def test_initial_state_all_false() -> None:
    model = SafetyBoardModel()
    for opponent in OPPONENT_ORDER:
        for tile, state in model.snapshot()[opponent].items():
            assert state is False, f"{opponent} {tile} should start as False"


def test_toggle_only_affects_target() -> None:
    model = SafetyBoardModel()
    model.toggle("kamicha", "1m")

    assert model.is_safe("kamicha", "1m") is True
    assert model.is_safe("toimen", "1m") is False
    assert model.is_safe("shimocha", "1m") is False
    assert model.is_safe("kamicha", "2m") is False


def test_toggle_twice_returns_original() -> None:
    model = SafetyBoardModel()
    model.toggle("toimen", "E")
    assert model.is_safe("toimen", "E") is True
    model.toggle("toimen", "E")
    assert model.is_safe("toimen", "E") is False


def test_reset_opponent_only() -> None:
    model = SafetyBoardModel()
    model.toggle("kamicha", "3p")
    model.toggle("toimen", "3p")

    model.reset_opponent("kamicha")
    assert model.is_safe("kamicha", "3p") is False
    assert model.is_safe("toimen", "3p") is True


def test_reset_all() -> None:
    model = SafetyBoardModel()
    model.toggle("kamicha", "9s")
    model.toggle("toimen", "E")
    model.toggle("shimocha", "C")

    model.reset_all()
    for opponent in OPPONENT_ORDER:
        for state in model.snapshot()[opponent].values():
            assert state is False
