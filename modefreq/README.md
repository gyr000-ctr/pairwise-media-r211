# modefreq

## 题面（可直接粘贴）

众数统计在数值被放大后换了一个答案，因为把浮点当成了比较键的次要项。目标：众数与出现次数与精确统计一致；整体放大或平移后答案不变（逐元素相等）；元素访问次数不超过样本数的 3 倍。三项须同时成立。验收：cd modefreq && python -m pytest tests -q

## 运行方式

```
cd modefreq && python -m pytest tests -q
```
