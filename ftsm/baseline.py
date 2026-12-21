from dataclasses import dataclass

from config import AlgorithmConfig
from ftsm.odds import prob_A


@dataclass
class BaselineResult:
    p_A: float
    n_A: int
    n_B: int


def current_ai(view, algo: AlgorithmConfig = AlgorithmConfig()) -> BaselineResult:
    seen = [view.claim(d) for d in view.start]
    n_A, n_B = seen.count("A"), seen.count("B")
    return BaselineResult(prob_A(n_A, n_B, algo.p_hat), n_A, n_B)