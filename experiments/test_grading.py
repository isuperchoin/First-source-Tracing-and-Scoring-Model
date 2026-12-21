import networkx as nx

from config import SOURCELESS_MEDIA, AlgorithmConfig
from experiments.evaluate import accuracy, brier, calibration, paired_diff_ci
from ftsm.baseline import current_ai
from world.retrieval import View

NEWS = "언론 보도"


def graph(nodes, edges):
    G = nx.DiGraph()
    for n, (claims, media) in nodes.items():
        G.add_node(n, claims=claims, media=media)
    G.add_edges_from(edges)
    return G


def test_baseline_flooding():

    nodes, edges = {"PB": ("B", NEWS)}, []
    for i in range(9):
        nodes[f"b{i}"] = ("B", NEWS); edges.append((f"b{i}", "PB"))
    for i in range(3):
        nodes[f"a{i}"] = ("A", NEWS); nodes[f"PA{i}"] = ("A", NEWS)
        edges.append((f"a{i}", f"PA{i}"))
    v = View(graph(nodes, edges), [f"b{i}" for i in range(9)] + [f"a{i}" for i in range(3)])
    r = current_ai(v)
    assert (r.n_A, r.n_B) == (3, 9) and abs(r.p_A - 0.0062) < 0.001


def test_baseline_counts_sourceless():

    G = graph({"S": ("B", SOURCELESS_MEDIA)}, [])
    assert current_ai(View(G, ["S"])).n_B == 1


def test_brier_and_accuracy():
    assert brier([0.5, 0.5], [1, 0]) == 0.25
    assert abs(brier([0.9], [0]) - 0.81) < 1e-12
    assert accuracy([0.7, 0.3, 0.5], [1, 1, 0]) == 1 / 3


def test_paired_ci():

    assert paired_diff_ci([0.7, 0.2], [0.7, 0.2], [1, 0]) == (0.0, 0.0, 0.0)

    m, lo, hi = paired_diff_ci([0.4] * 50, [0.8] * 50, [1] * 50)
    assert lo > 0 and abs(m - (0.36 - 0.04)) < 1e-9


def test_calibration_folds_sides():

    rows = calibration([0.2], [0])
    assert rows[0][3] == 0.8 and rows[0][4] == 1.0


if __name__ == "__main__":
    tests = [v for k, v in dict(globals()).items() if k.startswith("test_")]
    for t in tests:
        t()
        print("통과:", t.__name__)
    print(f"\n{len(tests)}개 테스트 모두 통과")