"""Command-line interface.

Examples
--------
    python main.py                                   # full run: tournament + evolution, writes results/
    python main.py match copycat detective --rounds 10
    python main.py tournament --rounds 10 --noise 0.05
    python main.py evolve --noise 0.05 --generations 30
"""

from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from openpyxl.formatting.rule import ColorScaleRule
from openpyxl.styles import Font

from trust import ALL_STRATEGIES, evolve, load_payoffs, play_match, tournament

ROOT = Path(__file__).resolve().parent
RESULTS = ROOT / "results"
PAYOFF_FILE = ROOT / "data" / "payoff_matrix.xlsx"

# The six characters of the original course project, then classic extras
ORIGINAL = ["alternator", "patient_grudger", "cooperator", "cheater", "copycat", "simpleton"]
EXTRAS = ["grudger", "detective", "copykitten", "random"]


# ---------------------------------------------------------------------------
# Outputs
# ---------------------------------------------------------------------------
def export_matrix(matrix: pd.DataFrame, path: Path, rounds: int, noise: float) -> None:
    """Score matrix to Excel, with a colour scale and a short legend."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with pd.ExcelWriter(path, engine="openpyxl") as xl:
        matrix.round(2).to_excel(xl, sheet_name="Score matrix", startrow=3)
        ws = xl.sheets["Score matrix"]
        ws["A1"] = "Average payoff per round of the ROW strategy against the COLUMN strategy"
        ws["A1"].font = Font(bold=True)
        ws["A2"] = f"{rounds} rounds per match, noise = {noise:.0%}. Payoffs: C/C 2-2, C/D -1/3, D/D 0-0."
        n = len(matrix)
        last_col = chr(ord("A") + n)
        ws.conditional_formatting.add(
            f"B5:{last_col}{4 + n}",
            ColorScaleRule(start_type="min", start_color="F8696B", mid_type="num", mid_value=0, mid_color="FFFFFF", end_type="max", end_color="63BE7B"),
        )
        ws.column_dimensions["A"].width = 18
        for col in range(2, n + 3):
            ws.column_dimensions[chr(ord("A") + col - 1)].width = 14


def plot_matrix(matrix: pd.DataFrame, path: Path, title: str) -> None:
    m = matrix.drop(columns="Total")
    m = m[m.index]  # same order in rows and columns
    fig, ax = plt.subplots(figsize=(1.0 * len(m) + 3, 0.8 * len(m) + 2))
    im = ax.imshow(m.values, cmap="RdYlGn", vmin=-1, vmax=3)
    ax.set_xticks(range(len(m)), m.columns, rotation=45, ha="right")
    ax.set_yticks(range(len(m)), [f"{n}  (total {t:.1f})" for n, t in zip(m.index, matrix["Total"])])
    for i in range(len(m)):
        for j in range(len(m)):
            ax.text(j, i, f"{m.values[i, j]:.1f}", ha="center", va="center", fontsize=8)
    ax.set_xlabel("Opponent")
    ax.set_title(title)
    fig.colorbar(im, ax=ax, label="Average payoff per round")
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


def plot_evolution(hist: pd.DataFrame, path: Path, title: str) -> None:
    fig, ax = plt.subplots(figsize=(8, 4.5))
    hist.plot.area(ax=ax, linewidth=0, alpha=0.85)
    ax.set_xlabel("Generation")
    ax.set_ylabel("Number of players")
    ax.set_title(title)
    ax.set_xlim(0, len(hist) - 1)
    ax.legend(loc="center left", bbox_to_anchor=(1, 0.5), fontsize=8)
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


# ---------------------------------------------------------------------------
# Commands
# ---------------------------------------------------------------------------
def cmd_match(args, payoffs) -> None:
    s1, s2 = ALL_STRATEGIES[args.player1](), ALL_STRATEGIES[args.player2]()
    res = play_match(s1, s2, args.rounds, payoffs, args.noise)
    print(f"{res.name1:>18}: {' '.join(res.moves1)}")
    print(f"{res.name2:>18}: {' '.join(res.moves2)}")
    print(f"Final score: {res.name1} = {res.score1}, {res.name2} = {res.score2}")


def cmd_tournament(args, payoffs) -> pd.DataFrame:
    keys = ORIGINAL + EXTRAS if args.all else ORIGINAL
    matrix = tournament(keys, args.rounds, payoffs, args.noise, args.seed)
    print(matrix.round(2).to_string())
    export_matrix(matrix, RESULTS / "score_matrix.xlsx", args.rounds, args.noise)
    print(f"\nSaved {RESULTS / 'score_matrix.xlsx'}")
    return matrix


def cmd_evolve(args, payoffs) -> pd.DataFrame:
    population = {"cooperator": 5, "cheater": 5, "copycat": 5, "grudger": 5, "detective": 5}
    hist = evolve(population, args.generations, args.rounds, 5, payoffs, args.noise, args.seed)
    print(hist.to_string())
    return hist


def cmd_all(args, payoffs) -> None:
    RESULTS.mkdir(exist_ok=True)
    (RESULTS / "figures").mkdir(exist_ok=True)

    # 1. Original six characters, 10 rounds, no mistakes
    m6 = tournament(ORIGINAL, 10, payoffs, 0.0, args.seed)
    export_matrix(m6, RESULTS / "score_matrix.xlsx", 10, 0.0)
    plot_matrix(m6, RESULTS / "figures" / "tournament_original.png", "Round robin, 6 characters, 10 rounds")

    # 2. All ten characters, with and without mistakes
    m10 = tournament(ORIGINAL + EXTRAS, 10, payoffs, 0.0, args.seed)
    m10.round(3).to_csv(RESULTS / "tournament_all_no_noise.csv")
    m10n = tournament(ORIGINAL + EXTRAS, 10, payoffs, 0.05, args.seed)
    m10n.round(3).to_csv(RESULTS / "tournament_all_noise5.csv")
    plot_matrix(m10, RESULTS / "figures" / "tournament_all.png", "Round robin, 10 characters, 10 rounds")

    # 3. Evolution: who survives when the worst are replaced by copies of the best?
    pop = {"cooperator": 5, "cheater": 5, "copycat": 5, "grudger": 5, "detective": 5}
    h0 = evolve(pop, 25, 10, 5, payoffs, 0.0, args.seed)
    h5 = evolve(pop, 25, 10, 5, payoffs, 0.05, args.seed)
    h0.to_csv(RESULTS / "evolution_no_noise.csv")
    h5.to_csv(RESULTS / "evolution_noise5.csv")
    plot_evolution(h0, RESULTS / "figures" / "evolution_no_noise.png", "Evolution of a 25-player population, no mistakes")
    plot_evolution(h5, RESULTS / "figures" / "evolution_noise5.png", "Same population with 5% mistakes")

    # 4. One-shot games: without repeated interactions, trust does not pay
    pop2 = {"cheater": 5, "copycat": 15, "cooperator": 5}
    h_short = evolve(pop2, 25, 1, 5, payoffs, 0.0, args.seed)
    h_long = evolve(pop2, 25, 10, 5, payoffs, 0.0, args.seed)
    h_short.to_csv(RESULTS / "evolution_1_round.csv")
    h_long.to_csv(RESULTS / "evolution_10_rounds.csv")
    plot_evolution(h_short, RESULTS / "figures" / "evolution_1_round.png", "One round per match: the one-shot game")

    print("Original six characters, 10 rounds:\n", m6.round(2).to_string(), "\n")
    print("All characters, ranking by total:", ", ".join(m10.index), "\n")
    print("All characters with 5% noise, ranking:", ", ".join(m10n.index), "\n")
    print("Evolution, no noise, final population:", h0.iloc[-1].to_dict())
    print("Evolution, 5% noise, final population:", h5.iloc[-1].to_dict())
    print("1 round, final:", h_short.iloc[-1].to_dict(), "| 10 rounds, final:", h_long.iloc[-1].to_dict())


def main() -> None:
    parser = argparse.ArgumentParser(description="The Evolution of Trust: repeated prisoner's dilemma simulations")
    parser.add_argument("--payoffs", type=Path, default=PAYOFF_FILE, help="payoff matrix (xlsx or csv)")
    parser.add_argument("--seed", type=int, default=42)
    sub = parser.add_subparsers(dest="command")

    p = sub.add_parser("match", help="one match between two strategies")
    p.add_argument("player1", choices=ALL_STRATEGIES)
    p.add_argument("player2", choices=ALL_STRATEGIES)
    p.add_argument("--rounds", type=int, default=10)
    p.add_argument("--noise", type=float, default=0.0)

    p = sub.add_parser("tournament", help="round robin and Excel score matrix")
    p.add_argument("--rounds", type=int, default=10)
    p.add_argument("--noise", type=float, default=0.0)
    p.add_argument("--all", action="store_true", help="include the extra strategies")

    p = sub.add_parser("evolve", help="evolutionary tournament")
    p.add_argument("--rounds", type=int, default=10)
    p.add_argument("--generations", type=int, default=25)
    p.add_argument("--noise", type=float, default=0.05)

    args = parser.parse_args()
    payoffs = load_payoffs(args.payoffs)
    {"match": cmd_match, "tournament": cmd_tournament, "evolve": cmd_evolve}.get(args.command, cmd_all)(args, payoffs)


if __name__ == "__main__":
    main()
