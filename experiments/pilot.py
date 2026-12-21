import sys
import time

import numpy as np

from config import AlgorithmConfig, WorldConfig
from experiments.evaluate import abstain_rate, accuracy, brier, paired_diff_ci
from experiments.runner import ABLATIONS, run_condition
from world.generator import generate_world

PILOT_SEEDS = range(10000, 10100)


def report(world, algo, seeds):
    t = time.time()
    rows = run_condition(world, algo, seeds)
    sec = time.time() - t
    y = [r["y"] for r in rows]
    col = lambda k: [r[k] for r in rows]

    contested = np.mean([
        0 < sum(d["claims"] == G.graph["truth"] for _, d in G.nodes(data=True)
                if d["kind"] == "primary" and _.startswith("P")) < world.N_p
        for G in (generate_world(world, s) for s in seeds)])

    print(f"  세계 {len(rows)}개, {sec:.1f}초")
    print(f"  1차 자료가 양편으로 갈린 세계 {contested:.2f}"
          f" | 검색 결과가 한쪽뿐인 세계 {np.mean(col('one_sided')):.2f}")
    print(f"  {'모델':22s} {'Brier':>7s} {'정답률':>7s} {'판단불가':>7s}")
    for name in ["base"] + list(ABLATIONS):
        p = col(f"p_{name}")
        print(f"  {name:22s} {brier(p, y):7.3f} {accuracy(p, y):7.2f} {abstain_rate(p):7.2f}")
    m, lo, hi = paired_diff_ci(col("p_base"), col("p_ftsm"), y)
    print(f"  점수 차이(비교군 - FTSM) {m:+.3f}  [95% CI {lo:+.3f}, {hi:+.3f}]")


if __name__ == "__main__":
    algo = AlgorithmConfig()
    base = WorldConfig()
    print(f"[기본 조건] N_I={base.N_I}, f={base.f}, p_xcite={base.p_xcite}, k={algo.k}")
    report(base, algo, PILOT_SEEDS)
    if "--compare-N" in sys.argv:
        print(f"\n[비교용] N_I=200")
        report(base.with_(N_I=200), algo, PILOT_SEEDS)