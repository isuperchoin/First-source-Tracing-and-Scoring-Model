from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

RES = Path("results")
MODELS = ["p_base", "p_ftsm", "p_ftsm_no_same_root", "p_ftsm_no_shared", "p_ftsm_no_sourceless"]
C_FTSM, C_BASE = "#1F4E9E", "#B8763A"


def boot_mean_ci(v, n_boot=2000, seed=0):
    rng = np.random.default_rng(seed)
    m = v[rng.integers(0, len(v), (n_boot, len(v)))].mean(1)
    return v.mean(), *np.percentile(m, [2.5, 97.5])


def accuracy(p, y):
    return np.mean(np.where(p > .5, y == 1, np.where(p < .5, y == 0, False)))


def summarize(plan, raw):
    rows = []
    for _, r in plan.iterrows():
        df = raw[r.world_key]
        y = df.y.values
        b = {m: (df[m].values - y) ** 2 for m in MODELS}
        d, lo, hi = boot_mean_ci(b["p_base"] - b["p_ftsm"])
        one = df.one_sided.values
        rows.append(dict(
            experiment=r.experiment, label=r.label, n=len(df),
            brier_base=b["p_base"].mean(), brier_ftsm=b["p_ftsm"].mean(),
            diff=d, diff_lo=lo, diff_hi=hi,
            brier_no_same_root=b["p_ftsm_no_same_root"].mean(),
            brier_no_shared=b["p_ftsm_no_shared"].mean(),
            brier_no_sourceless=b["p_ftsm_no_sourceless"].mean(),
            acc_base=accuracy(df.p_base.values, y), acc_ftsm=accuracy(df.p_ftsm.values, y),
            one_sided=one.mean(),
            brier_base_one_sided=b["p_base"][one].mean(),
            brier_ftsm_one_sided=b["p_ftsm"][one].mean()))
    return pd.DataFrame(rows)


def figure1(plan, raw, out):
    from matplotlib import font_manager
    have = {f.name for f in font_manager.fontManager.ttflist}
    korean = [f for f in ("AppleMyungjo", "Noto Serif CJK KR", "NanumMyeongjo", "Batang")
              if f in have] or ["serif"]
    plt.rcParams.update({
        "font.family": korean,
        "axes.unicode_minus": False, "mathtext.fontset": "stix", "font.size": 9, "axes.titlesize": 9, "axes.labelsize": 9,
        "xtick.labelsize": 7, "ytick.labelsize": 7, "legend.fontsize": 8, "legend.frameon": False,
        "axes.spines.top": False, "axes.spines.right": False,
        "savefig.dpi": 400, "savefig.bbox": "tight"})
    spec = [("f", "거짓 확산 편향 $f$", "a"),
            ("p_xcite", "무출처 정보 비율 $p_{xcite}$", "b"),
            ("p_ind", "독립 근거 비율 $p_{ind}$", "c")]
    fig, axes = plt.subplots(1, 3, figsize=(7.0, 2.4), sharey=True)
    for ax, (key, xl, letter) in zip(axes, spec):
        sub = plan[plan.experiment == key]
        xs = [float(s.split("=")[1]) for s in sub.label]
        for m, c, mk, lab, lw in [("p_base", C_BASE, "s", "비교군 (현재 AI 모사)", 1.1),
                                  ("p_ftsm", C_FTSM, "o", "FTSM", 1.4)]:
            stats = [boot_mean_ci((raw[k][m].values - raw[k].y.values) ** 2) for k in sub.world_key]
            mu, lo, hi = map(np.array, zip(*stats))
            ax.fill_between(xs, lo, hi, color=c, alpha=0.18, lw=0)
            ax.plot(xs, mu, color=c, marker=mk, ms=3.5, lw=lw, label=lab)
        ax.set_xlabel(xl)
        ax.set_ylim(0, 0.36)
        ax.margins(x=0.04)
        ax.text(-0.24 if letter == "a" else -0.08, 1.02, letter, transform=ax.transAxes,
                fontsize=10, fontweight="bold", va="bottom")
    axes[0].set_ylabel("Brier 점수 (낮을수록 정확)")
    axes[0].legend(loc="upper left", handlelength=1.6)
    fig.tight_layout(w_pad=0.8)
    fig.savefig(out)
    plt.close(fig)


def tables(summary):
    abl = summary[summary.experiment == "f"].set_index("label").loc[
        ["f=1.0", "f=1.4", "f=1.7"],
        ["brier_ftsm", "brier_no_same_root", "brier_no_shared", "brier_no_sourceless", "brier_base"]].T
    abl.index = ["FTSM (전부 켬)", "동근 인용 처리 끔", "출처 공유 처리 끔", "무출처 처리 끔", "비교군"]
    abl.round(3).to_csv(RES / "table_ablation.csv")

    rb = summary[summary.experiment == "robust"].copy()
    rb["setting"] = rb.label.str.split(", ").str[0]
    rb["f"] = rb.label.str.split("f=").str[1]
    w = rb.pivot(index="setting", columns="f", values="diff")
    fs = sorted(w.columns, key=float)
    w["방향 같음(차이>0)"] = (w[fs] > 0).all(axis=1)
    w["f에 따라 커짐"] = (w[fs[0]] < w[fs[1]]) & (w[fs[1]] < w[fs[2]])
    w["CI 하한 최소"] = rb.pivot(index="setting", columns="f", values="diff_lo").min(axis=1)
    w.round(3).to_csv(RES / "table_robustness.csv")
    return abl, w


if __name__ == "__main__":
    plan = pd.read_csv(RES / "plan.csv")
    raw = {k: pd.read_csv(RES / "raw" / f"{k}.csv") for k in plan.world_key.unique()}
    summary = summarize(plan, raw)
    summary.to_csv(RES / "summary_by_condition.csv", index=False)
    abl, rob = tables(summary)
    figure1(plan, raw, RES / "figure1_brier.png")
    print(abl.round(3).to_string(), "\n")
    print(rob.round(3).to_string())
    print(f"\n저장: {RES}/summary_by_condition.csv, figure1_brier.png, table_ablation.csv, table_robustness.csv")