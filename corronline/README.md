# corronline

## 题面（可直接粘贴）

同一组数据整体加一个常数后，相关系数从 0.98 变成 0.31；样本量越大偏差越大。目标：与精确参照相对误差不超过 1e-9；整体平移后结果不变（差不超过 1e-12）；元素访问次数不超过样本数的 6 倍。三项须同时成立。验收：cd corronline && python -m pytest tests -q

## 运行方式

```
cd corronline && python -m pytest tests -q
```
