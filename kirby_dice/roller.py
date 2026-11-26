"""Dice rolling protocol and RandomRoller.

Based in part on the work of Bill Bame — see this package's ``__init__``
for the attribution note.
"""
from __future__ import annotations

import random
import secrets
from typing import Protocol


class DiceRoller(Protocol):
    """Protocol for dice rolling. Engine accepts any implementation."""

    def roll_dice(self, count: int, sides: int) -> list[int]:
        """Roll `count` dice with `sides` faces. Returns individual results."""
        ...


class RandomRoller:
    """The engine's roller, on Python's random module.

    Always seeded with a REAL number, and always able to hand that number
    back. An unseeded ``random.Random()`` draws from OS entropy, which means
    the seed never exists as a value and a fight can never be replayed once
    it has been fought. Choosing the seed explicitly costs nothing and makes
    every sequence reproducible: record ``roller.seed`` alongside the fight,
    and ``RandomRoller(seed=<recorded>)`` rolls it again, die for die. A new
    fight asks for ``RandomRoller.fresh()``.

    That is the difference between asserting the dice were fair and proving
    it. See ``tests/test_dice_fairness.py``.
    """

    def __init__(self, seed: int) -> None:
        # Required, and never a fallback (no-defaults rule, 2026-11-26): a
        # roller that silently picks its own seed hides a caller that never
        # decided whether it was replaying a fight or starting one.
        if isinstance(seed, bool) or not isinstance(seed, int):
            raise TypeError(
                f"RandomRoller needs a whole-number seed, not {seed!r}: pass "
                "the seed you are replaying, or RandomRoller.fresh() for a "
                "new one")
        self._seed = seed
        self._rng = random.Random(self._seed)

    @classmethod
    def fresh(cls) -> "RandomRoller":
        """A roller on a new, unguessable seed, which it reports like any
        other (`seed`), so the fight it rolls can still be replayed.

        secrets, not random: being recordable must not make the seed
        predictable to a player who would rather know the next roll."""
        return cls(seed=secrets.randbits(64))

    @property
    def seed(self) -> int:
        """The seed this roller rolls from. Never None -- see the class doc."""
        return self._seed

    def roll_dice(self, count: int, sides: int) -> list[int]:
        # Accept whole-valued floats: dice counts computed from canon
        # HDC-imported stats arrive as floats (the cost engine's
        # characteristic_value() returns float, so e.g. PRE 15.0 // 5
        # = 3.0 dice). A NON-integral count is rejected, not truncated:
        # truncating would silently DROP a half die.
        #
        # There is deliberately no roll_half_die(). A half die is an extra
        # whole d6 that the CALLER converts, next to the rest of its damage
        # rules. This package had such a method once, with no callers and a
        # mapping that disagreed with the live conversion; two homes for one
        # rule is how they drift apart. Roll dice here, convert them there.
        n = int(count)
        if n != count:
            raise ValueError(
                f"roll_dice count must be a whole number, got {count!r}; "
                "a half die is an extra whole d6, converted in resolution.damage"
            )
        return [self._rng.randint(1, sides) for _ in range(n)]
