import numpy as np


class View:

    def __init__(self, G, start):
        self._G = G
        self.start = tuple(start)

    def claims(self, n):
        return self._G.nodes[n]["claims"]

    def media(self, n):
        return self._G.nodes[n]["media"]

    def sources(self, n):
        return list(self._G.successors(n))


def sample_start(G, k: int, seed: int):
    n_info = G.graph["cfg"].N_I
    rng = np.random.default_rng([seed, 1])
    idx = rng.choice(n_info, size=min(k, n_info), replace=False)
    return [f"I{i}" for i in sorted(idx)]


def make_view(G, k: int, seed: int) -> View:
    return View(G, sample_start(G, k, seed))