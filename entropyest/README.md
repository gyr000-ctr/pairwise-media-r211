# entropyest

## 题面（可直接粘贴）

同一份数据整体平移后熵从 2.1 变成 3.4，说明把数值当成了概率；小样本还会溢出。目标：与精确直方图参照相对误差不超过 1e-9；整体平移后熵不变（差不超过 1e-12）；元素访问次数不超过样本数的 3 倍。三项须同时成立。验收：cd entropyest && python -m pytest tests -q

## 运行方式

```
cd entropyest && python -m pytest tests -q
```
