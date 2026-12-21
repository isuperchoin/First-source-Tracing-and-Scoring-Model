import time

import networkx as nx
import numpy as np

from config import WorldConfig
from world.generator import generate_world


def depth_to_primary(G):
    primaries = [n for n, d in G.nodes(data=True) if d["kind"] == "primary"]
    # 인용 방향을 뒤집어 1차 자료에서 출발하는 다중 출발점 BFS
    dist = nx.multi_source_dijkstra_path_length(G.reverse(copy=False), primaries)
    info = [n for n, d in G.nodes(data=True) if d["kind"] == "info"]
    return [dist[n] for n in info if n in dist], len(info)


def summarize(cfg, seeds):
    rows = []
    for s in seeds:
        G = generate_world(cfg, s)
        truth = G.graph["truth"]
        nodes = G.nodes(data=True)
        prim = [d for _, d in nodes if d["kind"] == "primary"]
        docs = [d for _, d in nodes if d["kind"] != "primary"]
        p_true = sum(d["claims"] == truth for d in prim)
        d_true = sum(d["claims"] == truth for d in docs)
        depths, n_info = depth_to_primary(G)
        rows.append(dict(
            dag=nx.is_directed_acyclic_graph(G),
            contested=(0 < p_true < len(prim)),
            prim_true=p_true, prim_false=len(prim) - p_true,
            doc_false_share=1 - d_true / len(docs),
            depth_mean=np.mean(depths), depth_max=max(depths),
            unreached=1 - len(depths) / n_info,
            sourceless=sum(d["kind"] == "sourceless" for d in docs),
        ))
    return {k: np.mean([r[k] for r in rows]) for k in rows[0]}


if __name__ == "__main__":
    base = WorldConfig()

    g1, g2 = generate_world(base, 7), generate_world(base, 7)
    same = (nx.utils.graphs_equal(g1, g2)
            and all(g1.nodes[n] == g2.nodes[n] for n in g1))
    print("같은 시드 재현:", same)


    ns = lambda G: {n for n, d in G.nodes(data=True) if d["kind"] == "sourceless"}
    print("f를 바꿔도 무출처 위치 동일:",
          ns(generate_world(base.with_(f=1.0), 7)) == ns(generate_world(base.with_(f=1.7), 7)))

    seeds = range(500)
    t = time.time()
    for f in (1.0, 1.4, 1.7):
        r = summarize(base.with_(f=f), seeds)
        print(f"\nf={f}  (세계 500개 평균)")
        print(f"  DAG 비율 {r['dag']:.2f} | 1차 자료 갈린 세계 {r['contested']:.2f}"
              f" | 1차 자료 참/거짓 {r['prim_true']:.2f}/{r['prim_false']:.2f}")
        print(f"  거짓 편 문서 비율 {r['doc_false_share']:.3f}"
              f" | 1차 자료까지 평균 {r['depth_mean']:.2f}단계, 최대 {r['depth_max']:.1f}"
              f" | 1차 자료에 못 닿는 정보 {r['unreached']:.3f}"
              f" | 무출처 수 {r['sourceless']:.1f}")
    print(f"\n세계 1,500개 생성 시간: {time.time() - t:.1f}초")

    r = summarize(base.with_(p_ind=0.4), seeds)
    print(f"\np_ind=0.4: 거짓 편 문서 비율 {r['doc_false_share']:.3f}")