"""Train and evaluate the ObjectSound ExtraTrees-PCA baseline."""

import json
from pathlib import Path

import numpy as np

from reader.responses import _load_field


SPLITS = Path(__file__).with_name("benchmark-splits.npz")


def _read_split(configuration, task, fold):
    with np.load(SPLITS, allow_pickle=False) as stored:
        recipes = json.loads(stored['recipes'].item())
        matches = [r for r in recipes if (r['configuration'], r['task'], r['fold'])
                   == (configuration, task, fold)]
        if len(matches) != 1:
            raise ValueError('No frozen split for the requested configuration, task and fold.')
        recipe = matches[0]
        return recipe, tuple(stored[recipe[role]] for role in ('fit', 'val', 'test'))


def _features(field):
    relative = np.deg2rad(field['angles_deg'][:, 3] - field['recorded_R_deg'])
    return np.c_[field['inc_xyz'], field['out_xyz'], np.cos(relative), np.sin(relative)]


def train_baseline(configuration, *, task="sparse20", fold=0, data_dir="dataset"):
    """Fit ExtraTrees-PCA on the stored training rows and return held-out RMSE in dB."""
    from sklearn.decomposition import PCA
    from sklearn.ensemble import ExtraTreesRegressor
    from threadpoolctl import threadpool_limits

    recipe, (fit, _, test) = _read_split(configuration, task, fold)
    field = _load_field(data_dir, configuration)
    features = _features(field)
    targets = field['y256']
    train_targets = targets[fit]
    mean = train_targets.astype(np.float64).mean(axis=0)
    pca = PCA(n_components=recipe['rank'], svd_solver='full')
    model = ExtraTreesRegressor(n_estimators=recipe['trees'], max_leaf_nodes=1024,
                                min_samples_leaf=recipe['leaf'], max_features=1.0,
                                random_state=recipe['seed'], n_jobs=1)
    with threadpool_limits(limits=1):
        model.fit(features[fit], pca.fit_transform(train_targets - mean))
        prediction = (pca.inverse_transform(model.predict(features[test])) + mean).astype(np.float32)

    truth = targets[test].astype(np.float64)
    scores = {}
    for name, estimate in (('reference', np.median(train_targets, axis=0)), ('ExtraTrees-PCA', prediction)):
        errors = np.sqrt(np.mean((truth - estimate) ** 2, axis=1))
        scores[name] = {'median': float(np.median(errors)), 'p90': float(np.quantile(errors, .9))}
    actual = [scores[name][key] for name in ('reference', 'ExtraTrees-PCA') for key in ('median', 'p90')]
    return {
        "configuration": configuration,
        "task": task,
        "fold": fold,
        "test_pairs": len(test),
        "rmse_db": scores,
        "max_difference_from_verified_db": float(
            np.max(np.abs(np.array(actual) - recipe["expected_rmse"]))
        ),
    }
