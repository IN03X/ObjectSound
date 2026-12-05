# Benchmarks

Directional interpolation holds out a complete incident or receiver sector. Sparse pair completion holds out direction pairs whose two directions occur in the fit set. The reference predicts the median fit spectrum. Pair RMSE is computed over all 256 bands from 100 Hz to 20 kHz.

## ExtraTrees-PCA

The table covers all eligible configurations. Each statistic is summarized by the median across folds within a configuration and then across configurations.

| Task | Configurations | Reference median | ExtraTrees-PCA median | Reference P90 | ExtraTrees-PCA P90 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Held incident sector | 9 | 1.785 | 1.197 | 3.933 | 2.427 |
| Held receiver sector | 10 | 1.792 | 1.292 | 4.025 | 2.341 |
| Sparse pairs · 10% observed | 9 | 1.839 | 1.605 | 4.014 | 3.329 |
| Sparse pairs · 20% observed | 10 | 1.837 | 1.628 | 3.990 | 3.026 |
| Sparse pairs · 40% observed | 10 | 1.835 | 1.356 | 3.986 | 2.843 |

RMSE is reported in dB.

## 16 baseline combinations

This snapshot covers 2,095 of 2,304 eligible fits. Each column uses the configuration–fold pairs completed by every method in that column. Entries are median pair RMSE in dB, averaged across matched folds within each configuration and then summarized by the median across configurations.

| Spectrum | Predictor | Held incident | Held receiver | Sparse 10% | Sparse 20% | Sparse 40% |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Raw bands | ExtraTrees | 0.913 | 0.995 | 1.522 | 1.417 | 1.090 |
| Raw bands | Random forest | 0.980 | 1.049 | 1.638 | 1.516 | 1.250 |
| Raw bands | CatBoost | 1.530 | 1.620 | 1.754 | 1.704 | 1.614 |
| Raw bands | Kernel ridge | 1.694 | 1.971 | 1.825 | 1.814 | 1.759 |
| PCA | ExtraTrees | 0.907 | 0.997 | 1.520 | 1.417 | 1.097 |
| PCA | Random forest | 0.979 | 1.046 | 1.635 | 1.515 | 1.255 |
| PCA | CatBoost | 1.530 | 1.620 | 1.759 | 1.703 | 1.614 |
| PCA | Kernel ridge | 1.703 | 1.983 | 1.809 | 1.801 | 1.767 |
| DCT | ExtraTrees | 0.908 | 0.994 | 1.521 | 1.414 | 1.096 |
| DCT | Random forest | 0.980 | 1.045 | 1.635 | 1.516 | 1.256 |
| DCT | CatBoost | 1.530 | 1.617 | 1.757 | 1.704 | 1.614 |
| DCT | Kernel ridge | 1.707 | 1.985 | 1.804 | 1.761 | 1.750 |
| Kernel PCA | ExtraTrees | 0.889 | 1.010 | 1.535 | 1.418 | 1.099 |
| Kernel PCA | Random forest | 0.929 | 1.038 | 1.619 | 1.500 | 1.241 |
| Kernel PCA | CatBoost | 1.530 | 1.597 | 1.740 | 1.700 | 1.603 |
| Kernel PCA | Kernel ridge | 1.675 | 1.881 | 1.841 | 1.808 | 1.783 |
| Matched configuration–fold pairs |  | 19 | 19 | 17 | 18 | 18 |

[All 16 baselines by configuration](benchmark-details.md) · [Measurement coverage](coverage.md)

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

## Train other baselines

Pass a spectrum representation and a predictor to use the same frozen splits.

```console
python objectsound.py train paperbox_0.5m_1152 --task sparse20 --fold 0 --representation dct --predictor random-forest
```

| Setting | Options |
| --- | --- |
| Representation | `raw`, `pca`, `dct`, `kernel-pca` |
| Predictor | `extra-trees`, `random-forest`, `catboost`, `kernel-ridge` |
| Task | `heldincident`, `heldreceiver`, `sparse10`, `sparse20`, `sparse40` |
| Fold | `0`, `1`, `2` |

For CatBoost, install `catboost==1.2.10`. The comparison used `--catboost-device GPU`. The default uses CPU.

The matrix runner chooses settings on validation rows and scores the held-out rows. To use the saved ExtraTrees-PCA settings in the first table, omit the representation and predictor options.
