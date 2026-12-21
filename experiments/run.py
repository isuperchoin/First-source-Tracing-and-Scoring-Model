import csv
import json
import platform
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path

import networkx as nx
import numpy as np

from config import AlgorithmConfig, WorldConfig
from experiments.runner import run_condition

MAIN_SEEDS = range(0, 500)
SMOKE_SEEDS = range(10000, 10003)

F_VALUES = [1.0, 1.1, 1.2, 1.3, 1.4, 1.5, 1.6, 1.7]
P_XCITE_VALUES = [0.00, 0.02, 0.04, 0.06, 0.08, 0.10, 0.12]
P_IND_VALUES = [0.0, 0.1, 0.2, 0.3, 0.4]
ROBUST_F = [1.0, 1.4, 1.7]
ROBUST_SETTINGS = {
    "cite_range=1~1": {"cite_range": (1, 1)},
    "cite_range=1~5": {"cite_range": (1, 5)},
    "N_I=100": {"N_I": 100},
    "N_I=400": {"N_I": 400},
    "N_p=3": {"N_p": 3},
    "N_p=10": {"N_p": 10},
}


def experiments():

    base = WorldConfig()
    out = []
    for f in F_VALUES:
        out.append(("f", f"f={f}", base.with_(f=f)))
    for p in P_XCITE_VALUES:
        out.append(("p_xcite", f"p_xcite={p}", base.with_(p_xcite=p)))
    for p in P_IND_VALUES:
        out.append(("p_ind", f"p_ind={p}", base.with_(p_ind=p)))
    for name, change in ROBUST_SETTINGS.items():
        for f in ROBUST_F:
            out.append(("robust", f"{name}, f={f}", base.with_(f=f, **change)))
    return out


def world_key(w: WorldConfig) -> str:

    return (f"Np{w.N_p}_cite{w.cite_range[0]}-{w.cite_range[1]}_px{w.p_xcite}"
            f"_NI{w.N_I}_pind{w.p_ind}_f{w.f}")


def git_commit():

    try:
        head = subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()
        dirty = subprocess.check_output(["git", "status", "--porcelain", "--", "*.py"],
                                        text=True).strip()
        return head + ("+dirty" if dirty else "")
    except Exception:
        return "unknown"


def main(seeds, out_dir: Path):
    algo = AlgorithmConfig()
    plan = experiments()
    unique = {}
    for _, _, w in plan:
        unique.setdefault(world_key(w), w)

    raw = out_dir / "raw"
    raw.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    for i, (key, w) in enumerate(unique.items(), 1):
        t = time.time()
        rows = run_condition(w, algo, seeds)
        with open(raw / f"{key}.csv", "w", newline="") as fh:
            wr = csv.DictWriter(fh, fieldnames=list(rows[0]))
            wr.writeheader()
            wr.writerows(rows)
        print(f"[{i:2d}/{len(unique)}] {key}  {time.time() - t:.1f}초")


    with open(out_dir / "plan.csv", "w", newline="") as fh:
        wr = csv.writer(fh)
        wr.writerow(["experiment", "label", "world_key"])
        for exp, label, w in plan:
            wr.writerow([exp, label, world_key(w)])


    meta = dict(
        date=datetime.now().isoformat(timespec="seconds"),
        git_commit=git_commit(),
        seeds=[seeds.start, seeds.stop - 1],
        algorithm=algo.__dict__,
        default_world={k: v for k, v in WorldConfig().__dict__.items()},
        python=platform.python_version(),
        networkx=nx.__version__,
        numpy=np.__version__,
        worlds=len(unique) * len(seeds),
        seconds=round(time.time() - t0, 1),
    )
    (out_dir / "meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2, default=str))
    print(f"\n완료: 세계 설정 {len(unique)}개 x 시드 {len(seeds)}개, {meta['seconds']}초 -> {out_dir}/")


if __name__ == "__main__":
    plan = experiments()
    n_unique = len({world_key(w) for _, _, w in plan})
    if "--list" in sys.argv or len(sys.argv) == 1:
        for exp, label, w in plan:
            print(f"{exp:8s} {label:28s} {world_key(w)}")
        print(f"\n실험 조건 {len(plan)}개, 서로 다른 세계 설정 {n_unique}개")
    elif "--smoke" in sys.argv:
        main(SMOKE_SEEDS, Path("results_smoke"))
    elif "--go" in sys.argv:
        main(MAIN_SEEDS, Path("results"))