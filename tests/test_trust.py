from trust import ALL_STRATEGIES, DEFAULT_PAYOFFS, load_payoffs, play_match
from trust.strategies import C, D

S = ALL_STRATEGIES


def moves(a, b, rounds=6):
    r = play_match(S[a](), S[b](), rounds)
    return "".join(r.moves1), "".join(r.moves2), r.score1, r.score2


def test_payoff_file_matches_defaults():
    assert load_payoffs("data/payoff_matrix.xlsx") == DEFAULT_PAYOFFS


def test_copycat_copies_last_move():
    m1, m2, _, _ = moves("copycat", "alternator")
    assert m2 == "CDCDCD"
    assert m1 == "CCDCDC"


def test_grudger_never_forgives():
    m1, _, _, _ = moves("grudger", "detective")
    assert m1 == "CCDDDD"


def test_patient_grudger_needs_two_cheats_in_a_row():
    assert moves("patient_grudger", "alternator")[0] == "CCCCCC"
    assert moves("patient_grudger", "cheater")[0] == "CCDDDD"


def test_copykitten_forgives_one_cheat():
    assert moves("copykitten", "alternator")[0] == "CCCCCC"


def test_simpleton_win_stay_lose_shift():
    # vs Always Cheat: C (cheated -> shift) D (cheated -> shift) C ...
    assert moves("simpleton", "cheater")[0] == "CDCDCD"


def test_detective_exploits_cooperators():
    m1, _, s1, s2 = moves("detective", "cooperator")
    assert m1 == "CDCCDD"
    assert s1 > s2


def test_cooperation_pays_between_reciprocators():
    _, _, s1, s2 = moves("copycat", "copycat", rounds=10)
    assert s1 == s2 == 20
