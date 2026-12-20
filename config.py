from dataclasses import dataclass, field

@dataclass
class WorldConfig:
    seed: int = 42
    n_facts: int = 10
    cite_range: tuple = (1, 5)
    attract_range: tuple = (1.0, 5.0)
    p_xcite: float = 0.05
    beta_pop: float = 1.0
    beta_new: float = 0.1
    width_range: tuple = (5, 15)
    depth: int = 50
    p_ind: float = 0.1
    p_edit: float = 0.01
    distortion: dict = field(default_factory=lambda: {
        "정부 통계 및 조사": (0.005, 0.030),
        "논문 및 학술지": (0.020, 0.100),
        "언론 보도": (0.080, 0.300),
        "기업 및 업계 사이트": (0.080, 0.200)
    })