"""A roll states its dice's sides: there is no default.

Peter's no-defaults rule (2026-11-26): a default of 6 is one game's value
baked into a package that may be swapped for another, and it hides a caller
that never said what it was rolling.
"""
from __future__ import annotations

import inspect

import pytest

from kirby_dice import DiceRoller, FakeRoller, RandomRoller


@pytest.mark.parametrize("cls", [DiceRoller, RandomRoller, FakeRoller])
def test_roll_dice_has_no_default_sides(cls):
    sides = inspect.signature(cls.roll_dice).parameters["sides"]
    assert sides.default is inspect.Parameter.empty


def test_a_random_roll_without_sides_is_refused():
    with pytest.raises(TypeError):
        RandomRoller(seed=1).roll_dice(3)


def test_a_fake_roll_without_sides_is_refused():
    with pytest.raises(TypeError):
        FakeRoller([[1, 2, 3]]).roll_dice(3)
