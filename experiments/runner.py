from config import AlgorithmConfig, WorldConfig
from ftsm.baseline import current_ai
from ftsm.model import ftsm
from world.generator import generate_world
from world.retrieval import make_view

ABLATIONS = {
    "ftsm": {},
    "ftsm_no_same_root": {"dedup_same_root": False},
    "ftsm_no_shared": {"dedup_shared_source": False},
    "ftsm_no_sourceless": {"ignore_sourceless": False},
}


def run_world(world: WorldConfig, algo: AlgorithmConfig, seed: int) -> dict:
    G = generate_world(world, seed)
    view = make_view(G, algo.k, seed)
    y = 1 if G.graph["truth"] == "A" else 0

    base = current_ai(view, algo)
    row = dict(seed=seed, y=y, docs_A=base.n_A, docs_B=base.n_B,
               one_sided=(base.n_A == 0 or base.n_B == 0),
               p_base=base.p_A)
    for name, change in ABLATIONS.items():
        r = ftsm(view, algo.with_(**change))
        row[f"p_{name}"] = r.p_A
        if name == "ftsm":
            row["n_A"], row["n_B"] = r.n_A, r.n_B
    return row


def run_condition(world: WorldConfig, algo: AlgorithmConfig, seeds) -> list:
    return [run_world(world, algo, s) for s in seeds]