import networkx as nx
import numpy as np

from config import MEDIA, SOURCELESS_MEDIA, WorldConfig

CLAIMS = ("A", "B")

def _streams(seed: int):

    names = ["truth", "primary", "type", "count", "media", "sourceless", "cite"]
    children = np.random.SeedSequence(seed).spawn(len(names))
    return {n: np.random.default_rng(c) for n,c in zip(names, children)}

def generate_world(cfg: WorldConfig, seed: int) -> nx.DiGraph:
    rng = _streams(seed)
    G = nx.Digraph()

    truth = CLAIMS[rng["truth"].integers(2)]
    false = "B" if truth == "A" else "A"
    G.graph.update(truth=truth, seed=seed, cfg=cfg)
        
        
    by_side = {"A": [], "B": []}

    def add(node_id, **attrs):
        G.add_node(node_id, **attrs)
        by_side[attrs["stance"]].append(node_id)

    # 1. 1차 자료 Np개
    r = rng["primary"]
    for j in range(cfg.Np):
        media = MEDIA[r.integers(len(MEDIA))]
        lo, hi = cfg.pd_ranges[media]
        pd = r.uniform(lo, hi)
        wrong = r.random() < pd
        add(f"P{j}", kind="primary", media=media, pd=pd,
            stance=false if wrong else truth, order=j, independent=False)
        
    lo_c, hi_c = cfg.Rc
    for i in range(cfg.N):
        nid = f"I{i}"
        order = cfg.Np + i

        u_nosrc, u_ind = rng["type"].random(2)
        X = int(rng["count"].integers(lo_c, hi_c + 1))
        media = MEDIA[rng["media"].integers(len(MEDIA))]
        coin = CLAIMS[rng["nosource"].integers(2)]
        rc = rng["cite"]


        if u_nosrc < cfg.Pxcite:
            add(nid, kind="nosource", media=SOURCELESS_MEDIA, stance=coin,
                order=order, independent=False)
            continue


        if u_ind < cfg.Pind:
            pool = by_side[truth]
            if not pool:

                add(nid, kind="primary", media=media, pd=0.0, stance=truth,
                    order=order, independent=True)
                continue
            m = min(X, len(pool))
            cited = [pool[t] for t in rc.choice(len(pool), size=m, replace=False)]
            add(nid, kind="info", media=media, stance=truth,
                order=order, independent=True)
            G.add_edges_from((nid, c) for c in cited)
            continue


        existing = by_side["A"] + by_side["B"]
        w = np.array([cfg.f if G.nodes[n]["stance"] == false else 1.0
                      for n in existing])
        first = existing[rc.choice(len(existing), p=w / w.sum())]
        stance = G.nodes[first]["stance"]
        same = [n for n in by_side[stance] if n != first]
        m = min(X - 1, len(same))
        extra = ([same[t] for t in rc.choice(len(same), size=m, replace=False)]
                 if m > 0 else [])
        add(nid, kind="info", media=media, stance=stance,
            order=order, independent=False)
        G.add_edges_from((nid, c) for c in [first] + extra)

    return G