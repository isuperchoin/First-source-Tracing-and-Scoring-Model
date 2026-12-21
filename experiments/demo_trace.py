import time

from config import AlgorithmConfig, WorldConfig
from ftsm.model import ftsm
from world.generator import generate_world
from world.retrieval import make_view

SEED = 10003
cfg = WorldConfig()
G = generate_world(cfg, SEED)
algo = AlgorithmConfig()
view = make_view(G, algo.k, SEED)

print(f"시드 {SEED}  (정답은 알고리즘에게 숨겨져 있음: {G.graph['truth']})")
print("출발점 문서의 입장:", " ".join(view.claims(d) for d in view.start))

r = ftsm(view)
print("\n도달한 원출처 (입장, 매체, 센 횟수):")
for root, c in sorted(r.counts.items()):
    print(f"  {root:5s} {view.claims(root)}  {view.media(root):12s} x{c}")
print(f"n_A={r.n_A}, n_B={r.n_B}  ->  P(A) = {r.p_A:.3f}")

print("\n처리를 하나씩 껐을 때:")
for name, a in [("전부 켬", algo),
                ("동근 인용 끔", algo.with_(dedup_same_root=False)),
                ("출처 공유 끔", algo.with_(dedup_shared_source=False)),
                ("무출처 처리 끔", algo.with_(ignore_sourceless=False))]:
    x = ftsm(view, a)
    print(f"  {name:10s} n_A={x.n_A:>3}, n_B={x.n_B:>3}, P(A)={x.p_A:.3f}")


t = time.time()
mx = 0
for s in range(10000, 10100):
    v = make_view(generate_world(cfg.with_(f=1.7), s), algo.k, s)
    for a in [algo, algo.with_(dedup_same_root=False, dedup_shared_source=False)]:
        x = ftsm(v, a)
        mx = max(mx, x.n_A + x.n_B)
print(f"\n세계 100개 생성+계산 {time.time() - t:.1f}초, 두 처리를 다 껐을 때 최대 근거 수 {mx}")