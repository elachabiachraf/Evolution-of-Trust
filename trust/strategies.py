"""Player strategies for the repeated trust game (iterated prisoner's dilemma).

Each strategy sees the full history of the match and returns its next move:
``C`` (cooperate: put a coin in the machine) or ``D`` (defect / cheat).
"""

from __future__ import annotations

import random
from abc import ABC, abstractmethod

C, D = "C", "D"


class Strategy(ABC):
    """Base class. ``mine`` and ``theirs`` are the moves played so far."""

    name: str = "Strategy"
    description: str = ""

    def __init__(self, rng: random.Random | None = None) -> None:
        self.rng = rng or random.Random()

    @abstractmethod
    def move(self, mine: list[str], theirs: list[str]) -> str: ...

    def __repr__(self) -> str:
        return self.name


class AlwaysCooperate(Strategy):
    name = "Always Cooperate"
    description = "Cooperates every round."

    def move(self, mine, theirs):
        return C


class AlwaysCheat(Strategy):
    name = "Always Cheat"
    description = "Cheats every round."

    def move(self, mine, theirs):
        return D


class Copycat(Strategy):
    name = "Copycat"
    description = "Tit for Tat: cooperates first, then copies the opponent's last move."

    def move(self, mine, theirs):
        return theirs[-1] if theirs else C


class Grudger(Strategy):
    name = "Grudger"
    description = "Cooperates until the opponent cheats once, then cheats forever."

    def move(self, mine, theirs):
        return D if D in theirs else C


class PatientGrudger(Strategy):
    name = "Patient Grudger"
    description = "Cooperates until cheated twice in a row, then cheats forever."

    def move(self, mine, theirs):
        twice_in_a_row = any(theirs[i] == theirs[i + 1] == D for i in range(len(theirs) - 1))
        return D if twice_in_a_row else C


class Copykitten(Strategy):
    name = "Copykitten"
    description = "Tit for Two Tats: cheats back only after two cheats in a row."

    def move(self, mine, theirs):
        return D if theirs[-2:] == [D, D] else C


class Simpleton(Strategy):
    name = "Simpleton"
    description = "Pavlov (win-stay, lose-shift): repeats its move if the opponent cooperated, switches otherwise."

    def move(self, mine, theirs):
        if not mine:
            return C
        if theirs[-1] == C:
            return mine[-1]
        return D if mine[-1] == C else C


class Detective(Strategy):
    name = "Detective"
    description = (
        "Opens with C, D, C, C. If the opponent ever cheated back, plays Copycat; "
        "otherwise exploits it by cheating."
    )
    OPENING = [C, D, C, C]

    def move(self, mine, theirs):
        t = len(mine)
        if t < len(self.OPENING):
            return self.OPENING[t]
        if D in theirs[: len(self.OPENING)]:
            return theirs[-1]
        return D


class Alternator(Strategy):
    name = "Alternator"
    description = "Cooperates one round, cheats the next."

    def move(self, mine, theirs):
        return C if len(mine) % 2 == 0 else D


class RandomPlayer(Strategy):
    name = "Random"
    description = "Cooperates or cheats with probability 1/2."

    def move(self, mine, theirs):
        return self.rng.choice([C, D])


ALL_STRATEGIES: dict[str, type[Strategy]] = {
    "cooperator": AlwaysCooperate,
    "cheater": AlwaysCheat,
    "copycat": Copycat,
    "grudger": Grudger,
    "patient_grudger": PatientGrudger,
    "copykitten": Copykitten,
    "simpleton": Simpleton,
    "detective": Detective,
    "alternator": Alternator,
    "random": RandomPlayer,
}
