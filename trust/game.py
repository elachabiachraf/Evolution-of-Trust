"""Game engine: payoff matrix, matches, round-robin tournament and evolution."""

from __future__ import annotations

import random
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

import pandas as pd

from .strategies import ALL_STRATEGIES, C, D, Strategy

Payoffs = dict[tuple[str, str], tuple[int, int]]

# Default payoffs of "The Evolution of Trust" (Nicky Case): putting a coin in
# the machine costs 1 and gives 3 to the other player.
DEFAULT_PAYOFFS: Payoffs = {
    (C, C): (2, 2),
    (C, D): (-1, 3),
    (D, C): (3, -1),
    (D, D): (0, 0),
}


def load_payoffs(path: Path) -> Payoffs:
    """Read a 2x2 payoff matrix from Excel or CSV.

    Expected layout (player 1 in rows, player 2 in columns, cells "gain1,gain2"):

        |           | Cooperate | Cheat |
        | Cooperate |   2,2     | -1,3  |
        | Cheat     |   3,-1    |  0,0  |
    """
    path = Path(path)
    df = pd.read_excel(path, index_col=0) if path.suffix in {".xlsx", ".xls"} else pd.read_csv(path, index_col=0)
    code = lambda label: C if str(label).strip().lower().startswith("coop") else D
    payoffs: Payoffs = {}
    for row_label, row in df.iterrows():
        for col_label, cell in row.items():
            g1, g2 = (int(x) for x in str(cell).split(","))
            payoffs[(code(row_label), code(col_label))] = (g1, g2)
    if set(payoffs) != set(DEFAULT_PAYOFFS):
        raise ValueError(f"Payoff matrix in {path} must contain the four (C/D, C/D) cells")
    return payoffs


@dataclass
class MatchResult:
    name1: str
    name2: str
    score1: int
    score2: int
    moves1: list[str]
    moves2: list[str]


def play_match(
    s1: Strategy,
    s2: Strategy,
    rounds: int,
    payoffs: Payoffs = DEFAULT_PAYOFFS,
    noise: float = 0.0,
    rng: random.Random | None = None,
) -> MatchResult:
    """Play ``rounds`` rounds. With probability ``noise`` an intended move is flipped (a mistake)."""
    rng = rng or random.Random()
    m1: list[str] = []
    m2: list[str] = []
    score1 = score2 = 0
    for _ in range(rounds):
        a = s1.move(m1, m2)
        b = s2.move(m2, m1)
        if rng.random() < noise:
            a = D if a == C else C
        if rng.random() < noise:
            b = D if b == C else C
        g1, g2 = payoffs[(a, b)]
        score1 += g1
        score2 += g2
        m1.append(a)
        m2.append(b)
    return MatchResult(s1.name, s2.name, score1, score2, m1, m2)


def tournament(
    strategy_keys: list[str],
    rounds: int,
    payoffs: Payoffs = DEFAULT_PAYOFFS,
    noise: float = 0.0,
    seed: int = 0,
    repetitions: int = 100,
) -> pd.DataFrame:
    """Round robin, every pair of strategies meets (self-play included).

    Each match is repeated ``repetitions`` times so that results with noise or
    with the Random player are stable. Returns the matrix of average payoff
    per round of the row strategy against the column strategy, plus a
    "Total" column.
    """
    rng = random.Random(seed)
    names = [ALL_STRATEGIES[k].name for k in strategy_keys]
    matrix = pd.DataFrame(0.0, index=names, columns=names)
    for i, ki in enumerate(strategy_keys):
        for j, kj in enumerate(strategy_keys):
            if j < i:
                continue
            tot1 = tot2 = 0
            for _ in range(repetitions):
                res = play_match(ALL_STRATEGIES[ki](rng), ALL_STRATEGIES[kj](rng), rounds, payoffs, noise, rng)
                tot1 += res.score1
                tot2 += res.score2
            matrix.iloc[i, j] = tot1 / (rounds * repetitions)
            matrix.iloc[j, i] = tot2 / (rounds * repetitions)
    matrix["Total"] = matrix.sum(axis=1)
    return matrix.sort_values("Total", ascending=False)


def evolve(
    population: dict[str, int],
    generations: int = 20,
    rounds: int = 10,
    replace: int = 5,
    payoffs: Payoffs = DEFAULT_PAYOFFS,
    noise: float = 0.05,
    seed: int = 0,
) -> pd.DataFrame:
    """Evolutionary tournament, as in Nicky Case's game.

    Each generation, every player meets every other player for ``rounds``
    rounds. The ``replace`` lowest scorers are removed and the ``replace``
    highest scorers are duplicated. Returns the count of each strategy per
    generation.
    """
    rng = random.Random(seed)
    players = [k for k, n in population.items() for _ in range(n)]
    history = [Counter(players)]
    for _ in range(generations):
        scores = [0.0] * len(players)
        for i in range(len(players)):
            for j in range(i + 1, len(players)):
                res = play_match(ALL_STRATEGIES[players[i]](rng), ALL_STRATEGIES[players[j]](rng), rounds, payoffs, noise, rng)
                scores[i] += res.score1
                scores[j] += res.score2
        # random tie-break so that equal scores are not resolved by list order
        order = sorted(range(len(players)), key=lambda k: (scores[k], rng.random()))
        survivors = [players[k] for k in order[replace:]]
        best = [players[k] for k in order[-replace:]]
        players = survivors + best
        history.append(Counter(players))
    keys = list(population)
    out = pd.DataFrame([{ALL_STRATEGIES[k].name: h.get(k, 0) for k in keys} for h in history])
    out.index.name = "generation"
    return out
