# ewma

## 题面（可直接粘贴）

指数滑动平均在预热期整体偏低，常数输入要几十步才逼近；换 alpha 后两次运行差 1e-3。目标：与偏差校正参照误差不超过 1e-12；常数输入 3 步内收敛到该常数（误差不超过 1e-12）；元素访问次数不超过样本数的 3 倍。三项须同时成立。验收：cd ewma && python -m pytest tests -q

## 运行方式

```
cd ewma && python -m pytest tests -q
```
