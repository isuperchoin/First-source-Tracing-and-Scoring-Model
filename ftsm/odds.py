import math


def prob_A(n_A: float, n_B: float, p_hat: float) -> float:
    #혹시 모를 상황에 대비해 거듭제곱 대신 로그를 사용함
    z = (n_A - n_B) * math.log(p_hat / (1 - p_hat))
    if z >= 0:
        return 1.0 / (1.0 + math.exp(-z))
    e = math.exp(z)
    return e / (1.0 + e)