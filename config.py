from dataclasses import dataclass, field, replace

MEDIA = ("정부 통계 및 조사", "논문 및 학술지", "언론 보도", "기업 및 업계 사이트")
SOURCELESS_MEDIA = "무출처 정보"

P_d = {
    "정부 통계 및 조사": (0.005, 0.030),
    "논문 및 학술지": (0.020, 0.100),
    "언론 보도": (0.080, 0.300), 
    "기업 및 업계 사이트": (0.080, 0.200)
}

@dataclass(frozen=True)
class WorldConfig:
    N_p: int = 5
    cite_range: tuple = (1, 3)
    p_xcite: float = 0.06
    N_I: int = 200
    p_ind: float = 0.0
    f: float = 1.4
    P_dRange: dict = field(default_factory=lambda: dict(P_d))

    def with_(self, **changes):
        return replace(self, **changes)

@dataclass(frozen=True)
class AlgorithmConfig:
    p_hat: float= 0.7
    k: int= 10

    dedup_same_root: bool= True
    dedup_shared_source: bool= True
    ignore_sourceless: bool = True

    def with_(self, **changes):
        return replace(self, **changes)