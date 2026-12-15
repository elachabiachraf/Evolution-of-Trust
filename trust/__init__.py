"""Simulation of 'The Evolution of Trust': repeated prisoner's dilemma tournaments."""

from .game import DEFAULT_PAYOFFS, evolve, load_payoffs, play_match, tournament
from .strategies import ALL_STRATEGIES

__all__ = ["ALL_STRATEGIES", "DEFAULT_PAYOFFS", "evolve", "load_payoffs", "play_match", "tournament"]
