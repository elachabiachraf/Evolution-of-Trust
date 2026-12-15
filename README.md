# The Evolution of Trust: a repeated prisoner's dilemma simulator

*Simulation in Python of Nicky Case's [The Evolution of Trust](https://ncase.me/trust/), itself based on Robert Axelrod's* The Evolution of Cooperation *(1984).*

**Stack:** Python (pandas, openpyxl, matplotlib, pytest)
**Concepts:** game theory, iterated prisoner's dilemma, agent-based simulation, evolutionary dynamics

## The economic question

Why do people cooperate even when cheating pays off in the short run, and why does trust break down? The same logic applies to trade relations between countries, to cartels and to suppliers and customers.

The game: each player can put a coin in a machine. The coin costs the player 1 and gives 3 to the other player. Putting the coin in is *cooperating*; keeping it is *cheating*.

| | Other cooperates | Other cheats |
|---|---|---|
| **I cooperate** | +2 / +2 | −1 / +3 |
| **I cheat** | +3 / −1 | 0 / 0 |

- **Played once:** cheating is the dominant strategy.
- **Played repeatedly:** it no longer is. The simulator measures which behaviours win in that case.

## The characters

| Strategy | Behaviour |
|---|---|
| Always Cooperate | Always cooperates |
| Always Cheat | Always cheats |
| Copycat (Tit for Tat) | Cooperates first, then copies the opponent's last move |
| Simpleton (Pavlov) | Repeats its move if the opponent cooperated, switches otherwise |
| Patient Grudger | Cooperates until cheated twice in a row, then cheats forever |
| Alternator | Cooperates, cheats, cooperates, cheats... |
| Grudger | Cheats forever after the first betrayal |
| Detective | Tests the opponent (C, D, C, C), then exploits it or plays Copycat |
| Copykitten (Tit for Two Tats) | Cheats back only after two cheats in a row |
| Random | 50/50 |

The first six are the original characters of the course project. The last four come from Nicky Case's game.

## Results

### 1. Round robin: nice but firm strategies win

Every strategy meets every other one over 10 rounds. The matrix shows the average payoff per round of the row strategy against the column strategy.

![Tournament](results/figures/tournament_original.png)

- **Winner:** Copycat. It never cheats first but cannot be exploited for long.
- **Last place:** Always Cheat. It gains against naive players and loses everything against reciprocal ones.
- **Always Cooperate:** second to last, because it is exploited.
- **With all ten characters:** the top three stay Copycat, Grudger and Simpleton, with or without 5% mistakes.

### 2. Evolution: the population converges to reciprocity

25 players: 5 each of Cooperate, Cheat, Copycat, Grudger and Detective. In each generation, everyone plays everyone. The 5 lowest scorers are removed and the 5 best are copied.

| No mistakes | 5% mistakes |
|---|---|
| ![](results/figures/evolution_no_noise.png) | ![](results/figures/evolution_noise5.png) |

- **First three generations:** Always Cheat and Always Cooperate are both eliminated. Once the naive cooperators are gone, cheaters have no one left to exploit.
- **No mistakes:** reciprocal strategies (Copycat, Grudger) take the whole population.
- **5% mistakes:** Grudger dies out, because one accidental cheat makes it retaliate forever. Always Cooperate and Copycat end up sharing the population: forgiveness pays in a noisy world.

### 3. Without repeated interactions, trust does not pay

With a single round per match, cheaters take the whole population. With 10 rounds, the same starting population ends up made of Copycats and cooperators only.

![](results/figures/evolution_1_round.png)

### Conclusion

Trust needs three conditions:
1. **Repeated interactions**, so that there is a future to protect.
2. **A win-win game**, where mutual cooperation pays more than mutual cheating.
3. **Few misunderstandings**, or else a willingness to forgive.

## Run it

```bash
pip install -r requirements.txt
python main.py                                    # full run, writes results/
python main.py match copycat detective --rounds 10
python main.py tournament --all --noise 0.05      # Excel score matrix
python main.py evolve --generations 30 --noise 0.1
pytest                                            # strategy unit tests
```

The payoff matrix is read from [`data/payoff_matrix.xlsx`](data/payoff_matrix.xlsx). Change the payoffs there to test another game. The score matrix is exported to `results/score_matrix.xlsx` with a colour scale.

```
├── main.py               command-line interface and charts
├── trust/
│   ├── strategies.py     the ten strategies
│   └── game.py           payoffs, match, tournament, evolution
├── data/payoff_matrix.xlsx
├── tests/                unit tests of each strategy's behaviour
└── results/              score matrix (xlsx, csv), evolution tables, figures
```

## Sources

- Nicky Case (2017), *The Evolution of Trust*, https://ncase.me/trust/
- Robert Axelrod (1984), *The Evolution of Cooperation*, Basic Books.

---
Achraf El Achabi · Programming project, CY Cergy Paris Université · [LinkedIn](https://www.linkedin.com/in/achraf-el-achabi-a1bb6a311/)
