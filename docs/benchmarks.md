# Benchmarks

Directional interpolation holds out an incident or receiver sector. Sparse pair completion holds out pairs whose directions are both represented in the observed pairs. The reference predicts the median training spectrum.

## ExtraTrees-PCA

Median RMSE (dB), summarized across the three splits per configuration and then across configurations.

| Task | Configurations | Reference | ExtraTrees-PCA |
| --- | ---: | ---: | ---: |
| Held incident sector | 9 | 1.785 | **1.197** |
| Held receiver sector | 10 | 1.792 | **1.292** |
| Sparse pairs · 10% observed | 9 | 1.839 | **1.605** |
| Sparse pairs · 20% observed | 10 | 1.837 | **1.628** |
| Sparse pairs · 40% observed | 10 | 1.835 | **1.356** |

## 16 baseline combinations

Median RMSE (dB) on the configuration and split combinations completed by all 16 baselines in the current partial snapshot. Each column uses its own shared set.

| Spectrum | Predictor | Held incident | Held receiver | Sparse 10% | Sparse 20% | Sparse 40% |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Raw bands | ExtraTrees | 1.036 | 1.162 | 1.522 | 1.417 | 1.090 |
| Raw bands | Random forest | 1.048 | 1.204 | 1.638 | 1.516 | 1.250 |
| Raw bands | CatBoost | 1.530 | 1.742 | 1.754 | 1.704 | 1.614 |
| Raw bands | Kernel ridge | 1.694 | 2.075 | 1.825 | 1.814 | 1.759 |
| PCA | ExtraTrees | 1.038 | 1.164 | 1.520 | 1.417 | 1.097 |
| PCA | Random forest | 1.048 | 1.202 | 1.635 | 1.514 | 1.255 |
| PCA | CatBoost | 1.530 | 1.742 | 1.759 | 1.703 | 1.614 |
| PCA | Kernel ridge | 1.703 | 2.088 | 1.809 | 1.801 | 1.767 |
| DCT | ExtraTrees | 1.040 | 1.164 | 1.521 | 1.414 | 1.096 |
| DCT | Random forest | 1.048 | 1.200 | 1.635 | 1.516 | 1.256 |
| DCT | CatBoost | 1.530 | 1.739 | 1.757 | 1.704 | 1.614 |
| DCT | Kernel ridge | 1.707 | 2.083 | 1.804 | 1.761 | 1.750 |
| Kernel PCA | ExtraTrees | 1.026 | 1.191 | 1.535 | 1.418 | 1.099 |
| Kernel PCA | Random forest | 1.056 | 1.208 | 1.619 | 1.500 | 1.241 |
| Kernel PCA | CatBoost | 1.530 | 1.727 | 1.740 | 1.700 | 1.603 |
| Kernel PCA | Kernel ridge | 1.675 | 1.927 | 1.841 | 1.808 | 1.783 |
| Shared configuration × split count | | 15 | 16 | 15 | 15 | 15 |

[Per-configuration results for all 16 baselines (CSV)](matched_all16_per_configuration.csv)

[Aggregate results (CSV)](matched_all16_matrix.csv)

## ExtraTrees-PCA by configuration

Median RMSE (dB) across three splits. A dash marks an unavailable task.

| Object | Distance | Held incident | Held receiver | Sparse 10% | Sparse 20% | Sparse 40% |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Absorber panel | 0.5 m | 1.197 | 1.172 | 1.819 | 1.727 | 1.299 |
| PLA cube | 0.5 m | 0.829 | 0.799 | 1.591 | 1.318 | 0.950 |
| PLA cube | 0.7 m | 0.570 | 0.548 | 1.394 | 1.228 | 0.688 |
| Steel plate | 0.5 m | 0.800 | 0.840 | 1.549 | 1.529 | 1.059 |
| Steel plate | 0.7 m | 0.539 | 0.606 | 1.319 | 1.045 | 0.724 |
| Steel sphere, 200 mm | 0.5 m | — | 1.594 | — | 1.836 | 1.791 |
| Steel sphere, 360 mm | 0.7 m | 1.658 | 1.647 | 2.060 | 1.981 | 1.834 |
| Rectangular cardboard box | 0.5 m | 2.013 | 2.022 | 2.288 | 2.129 | 2.063 |
| Rectangular cardboard box | 0.7 m | 1.392 | 1.411 | 1.605 | 1.510 | 1.413 |
| Triangular cardboard box | 0.5 m | 2.035 | 2.053 | 2.163 | 2.032 | 1.936 |

## Run another split

```python
from objectsound import train_baseline
scores = train_baseline("paperbox_0.5m_1152", task="heldreceiver", fold=1)
```

Tasks are `heldincident`, `heldreceiver`, `sparse10`, `sparse20`, and `sparse40`. Folds are numbered 0–2. The runner uses the saved fit and test rows and the selected hyperparameters. The split archive includes validation rows for new model selection.
