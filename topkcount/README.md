# topkcount

## 题面（可直接粘贴）

高频项统计在数据量上来后内存暴涨，且同样频次的项顺序不稳定，两次运行结果不同。目标：前 k 项的计数与精确统计一致；整体放大后计数不变（逐元素相等）；元素访问次数不超过样本数的 3 倍，峰值内存不超过 1 MB。四项须同时成立。验收：cd topkcount && python -m pytest tests -q

## 运行方式

```
cd topkcount && python -m pytest tests -q
```
