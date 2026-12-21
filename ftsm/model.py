from collections import Counter
from dataclasses import dataclass, field

from config import SOURCELESS_MEDIA, AlgorithmConfig
from ftsm.odds import prob_A


@dataclass
class FTSMResult:
    p_A: float
    n_A: float
    n_B: float
    counts: dict = field(default_factory=dict)


def roots_once(view, doc):
    seen, stack, roots = {doc}, [doc], set()
    while stack:
        n = stack.pop()
        src = view.sources(n)
        if not src:
            roots.add(n)
            continue
        for s in src:
            if s not in seen:
                seen.add(s)
                stack.append(s)
    return roots


def roots_by_path(view, doc, memo):

    if doc in memo:
        return memo[doc]
    src = view.sources(doc)
    if not src:
        out = Counter({doc: 1})
    else:
        out = Counter()
        for s in src:
            out.update(roots_by_path(view, s, memo))
    memo[doc] = out
    return out


def ftsm(view, algo: AlgorithmConfig = AlgorithmConfig()) -> FTSMResult:

    memo = {}
    per_doc = []
    for d in view.start:
        if algo.dedup_same_root:
            per_doc.append(Counter({r: 1 for r in roots_once(view, d)}))
        else:
            per_doc.append(roots_by_path(view, d, memo))


    total = Counter()
    for c in per_doc:
        for r, v in c.items():
            total[r] = max(total[r], v) if algo.dedup_shared_source else total[r] + v


    if algo.ignore_sourceless:
        total = Counter({r: v for r, v in total.items()
                         if view.media(r) != SOURCELESS_MEDIA})


    n_A = sum(v for r, v in total.items() if view.stance(r) == "A")
    n_B = sum(v for r, v in total.items() if view.stance(r) == "B")
    return FTSMResult(prob_A(n_A, n_B, algo.p_hat), n_A, n_B, dict(total))