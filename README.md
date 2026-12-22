# First-source Tracing and Scoring Model (FTSM)

논문 실험 코드. FTSM은 검색된 문서의 인용 관계를 원출처까지 거슬러 올라가, 문서 수가 아니라 서로 다른 원출처 수로 주장 A와 B의 확률을 계산한다. 가상의 인용 그래프에서 검색 문서 수를 그대로 세는 비교군과 성능을 비교한다.

## 설치

Python 3.12에서 실행했다. 패키지 버전은 `requirements.txt`에 고정되어 있다.

```bash
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## 재현

모든 명령은 저장소 루트에서 실행한다.

```bash
python -m pytest                 # 테스트
python -m experiments.run --go   # 본 실험, 2~3분
python -m experiments.figures    # 요약, 표, 그림 생성
```

`--go`와 `figures`는 `results/`의 기존 파일을 덮어쓴다. 저장된 결과와 같은지는 `git diff --stat results/`로 확인한다. `meta.json`(실행 시각, 환경)과 그림 파일은 달라질 수 있고, `raw/`에서는 부동소수점 마지막 자리가 다를 수 있다.

그림의 한글은 AppleMyungjo, Noto Serif CJK KR, NanumMyeongjo, Batang 중 설치된 글꼴을 쓴다. 하나도 없으면 한글이 깨질 수 있다.

본 실험 전에 짧게 확인하려면 다음을 쓴다.

```bash
python -m experiments.run --list    # 실험 조건 목록
python -m experiments.run --smoke   # 시드 3개, results_smoke/에 저장
```

## 실험 설정

조건마다 시드 0~499로 세계 500개를 생성한다. 조건은 38개이고, 겹치는 설정을 빼면 36개(세계 18,000개)다.

| 변수 | 의미 | 기본값 | 실험 범위 |
|---|---|---|---|
| `f` | 거짓 확산 편향 | 1.4 | 1.0~1.7 (0.1 간격) |
| `p_xcite` | 무출처 정보 비율 | 0.06 | 0~0.12 (0.02 간격) |
| `p_ind` | 독립 근거 비율 | 0 | 0~0.4 (0.1 간격) |
| `N_p` | 1차 자료 수 | 5 | 3, 10 |
| `N_I` | 정보 문서 수 | 200 | 100, 400 |
| `cite_range` | 문서당 인용 수 범위 | (1, 3) | (1, 1), (1, 5) |

`N_p`, `N_I`, `cite_range`는 강건성 실험으로, 각각 `f` = 1.0, 1.4, 1.7에서 실행한다. 알고리즘 설정은 `p_hat` = 0.7, 검색 문서 수 `k` = 10으로 고정한다. 기본값은 `config.py`, 실험 범위는 `experiments/run.py`에 있다.

## 결과 파일

| 파일 | 내용 |
|---|---|
| `results/raw/*.csv` | 세계별 예측값 |
| `results/plan.csv` | 실험 조건과 `raw/` 파일의 대응 |
| `results/meta.json` | 시드, 설정, 실행 환경 |
| `results/summary_by_condition.csv` | 조건별 Brier 점수, 정답률, 차이의 95% 부트스트랩 신뢰구간 |
| `results/table_ablation.csv` | 처리별 제거 실험 |
| `results/table_robustness.csv` | 강건성 실험 |
| `results/figure1_brier.png` | 그림 1 |

기본 조건에서 `f`에 따른 Brier 점수(낮을수록 정확)는 다음과 같다.

| | f=1.0 | f=1.4 | f=1.7 |
|---|---|---|---|
| FTSM | 0.014 | 0.022 | 0.030 |
| 비교군 | 0.056 | 0.177 | 0.283 |

## 코드 구성

- `config.py`: 세계와 알고리즘의 기본 설정
- `world/`: 인용 그래프 생성, 검색 문서 추출
- `ftsm/`: FTSM(`model.py`)과 비교군(`baseline.py`)
- `experiments/`: 실험 실행, 채점, 표와 그림
- `tests/`: 단위 테스트
