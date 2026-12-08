"""ewma"""


class EwmaBias:
    """偏差校正（bias-corrected）指数滑动平均。

    与参照实现保持完全相同的递推与运算顺序：

        acc = alpha * v + (1 - alpha) * acc   # 加权和
        w   = alpha + (1 - alpha) * w         # 权重和
        out = acc / w                         # 偏差校正输出

    常数输入下 acc == c * w，首步即精确（或仅 1 ulp 内）等于该常数，
    不存在普通 EWMA 预热期整体偏低的问题。每个样本仅访问一次。
    """

    def __init__(self):
        self._cost = 0

    def run(self, arg):
        if not isinstance(arg, tuple):
            raise ValueError("arg must be a (values, alpha) tuple")
        vals, alpha = arg
        if not isinstance(vals, list) or len(vals) == 0:
            raise ValueError("values must be a non-empty list")

        beta = 1.0 - alpha
        acc = 0.0
        w = 0.0
        out = []
        cost = 0
        for v in vals:
            acc = alpha * v + beta * acc
            w = alpha + beta * w
            out.append(acc / w)
            cost += 1
        self._cost = cost
        return out

    def cost(self):
        return self._cost
