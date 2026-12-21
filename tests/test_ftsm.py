import networkx as nx

from config import SOURCELESS_MEDIA, AlgorithmConfig, WorldConfig
from ftsm.model import ftsm
from world.generator import generate_world
from world.retrieval import View, make_view

NEWS = "언론 보도"
ON = AlgorithmConfig()


def graph(nodes, edges):
    """nodes: {이름: (입장, 매체)}, edges: [(인용하는 문서, 인용된 문서)]"""
    G = nx.DiGraph()
    for n, (claim, media) in nodes.items():
        G.add_node(n, claims=claim, media=media)
    G.add_edges_from(edges)
    return G


def close(a, b, tol=0.005):
    return abs(a - b) < tol


def test_same_root():

    G = graph({"X": ("A", NEWS), "B": ("A", NEWS), "C": ("A", NEWS)},
              [("X", "B"), ("X", "C"), ("B", "C")])
    v = View(G, ["X"])
    assert ftsm(v).n_A == 1
    assert ftsm(v, ON.with_(dedup_same_root=False)).n_A == 2


def test_shared_source():

    G = graph({"D1": ("A", NEWS), "D2": ("A", NEWS), "P": ("A", NEWS)},
              [("D1", "P"), ("D2", "P")])
    v = View(G, ["D1", "D2"])
    assert ftsm(v).n_A == 1
    assert ftsm(v, ON.with_(dedup_shared_source=False)).n_A == 2


def test_no_source():

    G = graph({"D": ("B", NEWS), "S": ("B", SOURCELESS_MEDIA)}, [("D", "S")])
    v = View(G, ["D"])
    r = ftsm(v)
    assert (r.n_A, r.n_B) == (0, 0) and close(r.p_A, 0.5)
    r = ftsm(v, ON.with_(ignore_sourceless=False))
    assert r.n_B == 1 and close(r.p_A, 0.30)


def test_tie():
    G = graph({"D1": ("A", NEWS), "D2": ("B", NEWS),
               "P1": ("A", NEWS), "P2": ("B", NEWS)},
              [("D1", "P1"), ("D2", "P2")])
    assert close(ftsm(View(G, ["D1", "D2"])).p_A, 0.5)


def test_flooding_example():

    nodes = {"PB": ("B", NEWS)}
    edges = []
    for i in range(9):
        nodes[f"b{i}"] = ("B", NEWS); edges.append((f"b{i}", "PB"))
    for i in range(3):
        nodes[f"a{i}"] = ("A", NEWS); nodes[f"PA{i}"] = ("A", NEWS)
        edges.append((f"a{i}", f"PA{i}"))
    G = graph(nodes, edges)
    r = ftsm(View(G, [f"b{i}" for i in range(9)] + [f"a{i}" for i in range(3)]))
    assert (r.n_A, r.n_B) == (3, 1) and close(r.p_A, 0.84)


def test_start_is_primary():

    G = graph({"P": ("A", NEWS)}, [])
    assert ftsm(View(G, ["P"])).n_A == 1


def test_root_claim_not_citer():

    G = graph({"D": ("A", NEWS), "P": ("B", NEWS)}, [("D", "P")])
    r = ftsm(View(G, ["D"]))
    assert (r.n_A, r.n_B) == (0, 1)


def test_view_hides_world():

    G = generate_world(WorldConfig(), 3)
    v = make_view(G, ON.k, 3)
    assert not hasattr(v, "truth") and not hasattr(v, "kind")
    assert len(v.start) == ON.k


def test_start_same_across_f():

    a = make_view(generate_world(WorldConfig(f=1.0), 5), ON.k, 5).start
    b = make_view(generate_world(WorldConfig(f=1.7), 5), ON.k, 5).start
    assert a == b


if __name__ == "__main__":
    tests = [v for k, v in dict(globals()).items() if k.startswith("test_")]
    for t in tests:
        t()
        print("통과:", t.__name__)
    print(f"\n{len(tests)}개 테스트 모두 통과")