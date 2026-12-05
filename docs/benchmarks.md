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

### Common nine-configuration comparison

The comparison below uses the same nine configurations for all five tasks. Each entry summarizes three frozen splits per configuration using the same medians as the table above.

| Task | Reference median RMSE (dB) | ExtraTrees-PCA median RMSE (dB) | Reference P90 RMSE (dB) | ExtraTrees-PCA P90 RMSE (dB) |
| --- | ---: | ---: | ---: | ---: |
| Held incident sector | 1.785 | 1.197 | 3.933 | 2.427 |
| Held receiver sector | 1.838 | 1.172 | 4.080 | 2.382 |
| Sparse pairs · 10% observed | 1.839 | 1.605 | 4.014 | 3.329 |
| Sparse pairs · 20% observed | 1.839 | 1.529 | 4.013 | 3.054 |
| Sparse pairs · 40% observed | 1.839 | 1.299 | 4.011 | 2.756 |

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

## ExtraTrees-PCA MAE by configuration

Each cell gives the mean and sample standard deviation of the MAE across the three frozen splits. Each split's MAE is measured in dB over its held-out direction pairs and all 256 bands. A dash marks a task without a valid split for that configuration.

| Configuration | Held incident | Held receiver | Sparse 10% | Sparse 20% | Sparse 40% |
| --- | ---: | ---: | ---: | ---: | ---: |
| Absorber panel · 0.5 m | 0.973 ± 0.182 | 1.062 ± 0.399 | 1.292 ± 0.027 | 1.248 ± 0.007 | 1.050 ± 0.126 |
| PLA cube · 0.5 m | 0.641 ± 0.016 | 0.674 ± 0.173 | 1.163 ± 0.035 | 0.961 ± 0.035 | 0.753 ± 0.063 |
| PLA cube · 0.7 m | 0.417 ± 0.010 | 0.440 ± 0.077 | 0.986 ± 0.009 | 0.875 ± 0.068 | 0.536 ± 0.077 |
| Steel plate · 0.5 m | 0.690 ± 0.186 | 0.778 ± 0.355 | 1.110 ± 0.022 | 1.037 ± 0.077 | 0.824 ± 0.046 |
| Steel plate · 0.7 m | 0.455 ± 0.096 | 0.511 ± 0.170 | 0.909 ± 0.003 | 0.754 ± 0.020 | 0.538 ± 0.002 |
| Steel sphere (200 mm) · 0.5 m | — | 1.103 ± 0.429 | — | 1.164 ± 0.009 | 1.138 ± 0.009 |
| Steel sphere (360 mm) · 0.7 m | 1.127 ± 0.005 | 1.116 ± 0.008 | 1.419 ± 0.003 | 1.352 ± 0.003 | 1.261 ± 0.009 |
| Rectangular cardboard box · 0.5 m | 1.566 ± 0.046 | 1.504 ± 0.037 | 1.671 ± 0.018 | 1.566 ± 0.012 | 1.519 ± 0.031 |
| Rectangular cardboard box · 0.7 m | 1.071 ± 0.036 | 1.051 ± 0.005 | 1.182 ± 0.001 | 1.097 ± 0.002 | 1.043 ± 0.008 |
| Triangular cardboard box · 0.5 m | 1.612 ± 0.112 | 1.560 ± 0.043 | 1.571 ± 0.007 | 1.463 ± 0.004 | 1.387 ± 0.007 |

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
