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
    model.toggle("toimen", "1z")
    assert model.is_safe("toimen", "1z") is True
    model.toggle("toimen", "1z")
    assert model.is_safe("toimen", "1z") is False


def test_reset_opponent_only() -> None:
    model = SafetyBoardModel()
    model.toggle("kamicha", "3p")
    model.toggle("toimen", "3p")

    model.reset_opponent("kamicha")
    assert model.is_safe("kamicha", "3p") is False
    assert model.is_safe("toimen", "3p") is True


def test_reset_opponent_from_b_resets_same_opponent_in_a_and_b() -> None:
    model = SafetyBoardModel()
    model.toggle("kamicha", "4m", "A")
    model.toggle("kamicha", "5m", "B")
    model.toggle("toimen", "6m", "A")

    model.reset_opponent("kamicha", "B")
    assert model.is_safe("kamicha", "4m", "A") is False
    assert model.is_safe("kamicha", "5m", "B") is False
    assert model.is_safe("toimen", "6m", "A") is True


def test_reset_all() -> None:
    model = SafetyBoardModel()
    model.toggle("kamicha", "9s")
    model.toggle("toimen", "1z")
    model.toggle("shimocha", "7z")

    model.reset_all()
    for opponent in OPPONENT_ORDER:
        for state in model.snapshot()[opponent].values():
            assert state is False


def test_reset_all_from_b_resets_a_and_b() -> None:
    model = SafetyBoardModel()
    model.toggle("kamicha", "1m", "A")
    model.toggle("kamicha", "2m", "B")

    model.reset_all("B")
    for scenario in ("A", "B"):
        for opponent in OPPONENT_ORDER:
            for state in model.snapshot(scenario).values():
                for tile_state in state.values():
                    assert tile_state is False


def test_remaining_suji_group_count_defaults_to_18() -> None:
    model = SafetyBoardModel()
    assert model.remaining_suji_group_count("kamicha") == 18
    assert model.good_shape_deal_in_rate("kamicha") == 100 / 18


def test_remaining_suji_group_count_follows_suji_rule() -> None:
    model = SafetyBoardModel()
    model.toggle("kamicha", "1m")
    assert model.remaining_suji_group_count("kamicha") == 17

    model.toggle("kamicha", "4m")
    assert model.remaining_suji_group_count("kamicha") == 16


def test_a_changes_sync_to_b() -> None:
    model = SafetyBoardModel()
    model.toggle("kamicha", "2m", "A")
    assert model.is_safe("kamicha", "2m", "A") is True
    assert model.is_safe("kamicha", "2m", "B") is True


def test_b_changes_stay_only_in_b() -> None:
    model = SafetyBoardModel()
    model.toggle("kamicha", "3m", "B")
    assert model.is_safe("kamicha", "3m", "B") is True
    assert model.is_safe("kamicha", "3m", "A") is False
