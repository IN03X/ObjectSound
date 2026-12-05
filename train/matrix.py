"""Train the 4-by-4 response completion baseline matrix on the frozen splits."""

from itertools import product

import numpy as np
from scipy.fft import dct, idct
from scipy.spatial.distance import pdist
from sklearn.decomposition import KernelPCA, PCA
from sklearn.ensemble import ExtraTreesRegressor, RandomForestRegressor
from sklearn.kernel_ridge import KernelRidge
from threadpoolctl import threadpool_limits

from reader.responses import _load_field
from train.baseline import _features, _read_split


REPRESENTATIONS = ("raw", "pca", "dct", "kernel-pca")
PREDICTORS = ("extra-trees", "random-forest", "catboost", "kernel-ridge")
WIDTHS = (32, 64, 128, 256)
SELECTION_TREES = 125
FINAL_TREES = 500
FORESTS = {"extra-trees": ExtraTreesRegressor, "random-forest": RandomForestRegressor}


def _median_gamma(values):
    indices = np.linspace(0, len(values) - 1, min(512, len(values)), dtype=int)
    squared = pdist(values[indices], metric="sqeuclidean")
    positive = squared[squared > 1e-12]
    return 1 / float(np.median(positive)) if len(positive) else 1.0


def _kernel_pca(train, validation, mean, widths):
    scale = max(float(train.std()), 1e-8)
    centered = (train - mean) / scale
    gamma = _median_gamma(centered)
    best = {}
    for encoder_multiplier in (0.5, 2.0):
        encoder = KernelPCA(n_components=max(widths), kernel="rbf", gamma=gamma * encoder_multiplier,
                            eigen_solver="arpack", random_state=0, n_jobs=1)
        encoded = encoder.fit_transform(centered)
        encoded_validation = encoder.transform((validation - mean) / scale)
        for width in widths:
            target = encoded[:, :width]
            decoder_gamma = _median_gamma(target)
            for multiplier, alpha in product((0.5, 2.0), (0.01, 1.0)):
                decoder = KernelRidge(kernel="rbf", gamma=decoder_gamma * multiplier, alpha=alpha)
                decoder.fit(target, centered)
                prediction = decoder.predict(encoded_validation[:, :width]) * scale + mean
                loss = float(np.mean((prediction - validation) ** 2))
                if width not in best or loss < best[width][0]:
                    best[width] = (loss, target, decoder)
    return [(width, best[width][1],
             lambda latent, decoder=best[width][2]: decoder.predict(latent) * scale + mean)
            for width in widths]


def _representations(name, train, validation):
    mean = train.astype(np.float64).mean(axis=0)
    centered = train - mean
    if name == "raw":
        return [(train.shape[1], centered, lambda latent: latent + mean)]
    if name == "dct":
        encoded = dct(centered, type=2, norm="ortho", axis=1)

        def decode(latent):
            return idct(latent, type=2, norm="ortho", n=train.shape[1], axis=1) + mean

        return [(width, encoded[:, :width], decode) for width in WIDTHS]
    widths = [width for width in WIDTHS if width < min(len(train), train.shape[1] + 1)]
    if not widths:
        raise ValueError("The fit split has too few responses for this representation.")
    if name == "pca":
        pca = PCA(n_components=max(widths), svd_solver="full")
        encoded = pca.fit_transform(centered)

        def decode(latent):
            return latent @ pca.components_[:latent.shape[1]] + pca.mean_ + mean

        return [(width, encoded[:, :width], decode) for width in widths]
    return _kernel_pca(train, validation, mean, widths)


def _predictor(name, parameter, seed, trees, device):
    if name in FORESTS:
        return FORESTS[name](n_estimators=trees, min_samples_leaf=parameter, random_state=seed,
                             n_jobs=1, max_features=1.0, max_leaf_nodes=1024)
    if name == "kernel-ridge":
        gamma, alpha = parameter
        return KernelRidge(alpha=alpha, kernel="rbf", gamma=gamma)

    try:
        from catboost import CatBoostRegressor
    except ImportError as exc:
        raise ValueError("Install catboost==1.2.10 to run the CatBoost baseline.") from exc
    options = dict(iterations=trees, depth=parameter, learning_rate=0.05, loss_function="MultiRMSE",
                   random_seed=seed, thread_count=1, verbose=False, allow_writing_files=False,
                   boosting_type="Plain")
    if device == "GPU":
        options.update(task_type="GPU", devices="0", gpu_ram_part=0.55, pinned_memory_size="268435456")
    return CatBoostRegressor(**options)


def _fit_model(x, y, fit, validation, representations, predictor, seed, device):
    best = None
    if predictor == "kernel-ridge":
        # One factorization fits the independent output columns for all candidate widths.
        targets = np.concatenate([encoded for _, encoded, _ in representations], axis=1)
        boundaries = np.cumsum([0, *[encoded.shape[1] for _, encoded, _ in representations]])
        for parameter in product((0.25, 1.0, 4.0, 16.0), (0.01, 1.0)):
            model = _predictor(predictor, parameter, seed, FINAL_TREES, device).fit(x[fit], targets)
            estimates = model.predict(x[validation])
            for i, (width, _, decode) in enumerate(representations):
                columns = slice(boundaries[i], boundaries[i + 1])
                loss = float(np.mean((decode(estimates[:, columns]) - y[validation]) ** 2))
                if best is None or loss < best[0]:
                    best = (loss, width, parameter, decode, model, columns)
        return best

    parameters = (1, 3) if predictor in FORESTS else (4, 6)
    for width, encoded, decode in representations:
        for parameter in parameters:
            model = _predictor(predictor, parameter, seed, SELECTION_TREES, device).fit(x[fit], encoded)
            loss = float(np.mean((decode(model.predict(x[validation])) - y[validation]) ** 2))
            if best is None or loss < best[0]:
                best = (loss, width, parameter, decode, encoded)
    loss, width, parameter, decode, encoded = best
    model = _predictor(predictor, parameter, seed, FINAL_TREES, device).fit(x[fit], encoded)
    return loss, width, parameter, decode, model, slice(None)


def train_model(configuration, *, task="sparse20", fold=0, data_dir="dataset",
                representation="pca", predictor="extra-trees", catboost_device="CPU"):
    """Select settings on validation rows and report RMSE on the held-out rows."""
    if representation not in REPRESENTATIONS or predictor not in PREDICTORS:
        raise ValueError("Unknown spectrum representation or predictor.")
    if catboost_device not in ("CPU", "GPU"):
        raise ValueError("Choose CPU or GPU for CatBoost.")
    recipe, (fit, validation, test) = _read_split(configuration, task, fold)
    if (representation == "kernel-pca" or predictor == "kernel-ridge") and len(fit)**2 * 48 > 6 * 1024**3:
        raise ValueError("The exact kernel fit exceeds the benchmark workspace limit.")
    field = _load_field(data_dir, configuration)
    x, y = _features(field), field["y256"]
    with threadpool_limits(limits=1):
        representations = _representations(representation, y[fit], y[validation])
        loss, width, parameter, decode, model, columns = _fit_model(
            x, y, fit, validation, representations, predictor, recipe["seed"], catboost_device
        )
        estimates = decode(model.predict(x[test])[:, columns])
    scores = {}
    for key, prediction in (("reference", np.median(y[fit], axis=0)), ("model", estimates)):
        errors = np.sqrt(np.mean((y[test].astype(np.float64) - prediction) ** 2, axis=1))
        scores[key] = dict(median=float(np.median(errors)), p90=float(np.quantile(errors, 0.9)))
    return dict(configuration=configuration, task=task, fold=fold, test_pairs=len(test),
                representation=representation, predictor=predictor, width=width, parameter=parameter,
                validation_mse_db2=loss, rmse_db=scores)
