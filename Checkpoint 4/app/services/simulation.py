from typing import Any

import numpy as np
from sklearn.linear_model import LinearRegression, Ridge, RidgeCV
from sklearn.model_selection import GridSearchCV
from sklearn.neighbors import KNeighborsRegressor

LAMBDAS = np.logspace(-3, 3, 61)


def make_problem(dim: int, condition_number: float, seed: int) -> tuple[np.ndarray, np.ndarray]:
    rng = np.random.default_rng(seed)
    U, _ = np.linalg.qr(rng.standard_normal((dim, dim)))
    Sigma = U @ np.diag(np.geomspace(1, 1 / condition_number, dim)) @ U.T
    theta = rng.standard_normal(dim)
    return Sigma, theta


def sample(
    Sigma: np.ndarray, theta: np.ndarray, noise: float, n: int, rng: np.random.Generator
) -> tuple[np.ndarray, np.ndarray]:
    X = rng.multivariate_normal(np.zeros(len(theta)), Sigma, size=n)
    y = X @ theta + noise * rng.standard_normal(n)
    return X, y


def fit(method: str, X: np.ndarray, y: np.ndarray, lam: float) -> Any:
    if method == "ols":
        model = LinearRegression(fit_intercept=False)
    elif method == "ridge_cv":
        model = RidgeCV(alphas=LAMBDAS, fit_intercept=False)
    elif method == "ridge_oracle":
        model = Ridge(alpha=lam, fit_intercept=False)
    else:
        ks = [k for k in [1, 2, 3, 5, 8, 12, 20] if k <= 0.8 * len(y)]
        model = GridSearchCV(KNeighborsRegressor(), {"n_neighbors": ks}, cv=5, scoring="neg_mean_squared_error")
    return model.fit(X, y)


def run_simulation(
    method: str, dim: int, condition_number: float, noise: float, sample_sizes: list[int], repetitions: int, seed: int
) -> list[dict[str, Any]]:
    Sigma, theta = make_problem(dim, condition_number, seed)
    rng = np.random.default_rng(seed + 1)
    X_test, _ = sample(Sigma, theta, noise, 5000, rng)
    lambdas = LAMBDAS if method == "ridge_oracle" else np.array([0.0])
    rows = []
    for n in sample_sizes:
        risks = np.zeros((repetitions, len(lambdas)))
        for r in range(repetitions):
            X, y = sample(Sigma, theta, noise, n, rng)
            for j, lam in enumerate(lambdas):
                model = fit(method, X, y, lam)
                if method == "knn":
                    risks[r, j] = np.mean((model.predict(X_test) - X_test @ theta) ** 2)
                else:
                    risks[r, j] = (model.coef_ - theta) @ Sigma @ (model.coef_ - theta)
        best = risks.mean(axis=0).argmin()
        rows.append(
            {
                "sample_size": n,
                "excess_risk": float(risks[:, best].mean()),
                "std_error": float(risks[:, best].std() / np.sqrt(repetitions)),
                "best_lambda": float(lambdas[best]) if method == "ridge_oracle" else None,
            }
        )
    return rows


def predict(
    method: str, dim: int, condition_number: float, noise: float, n: int, seed: int, lam: float, x: list[float]
) -> tuple[float, float]:
    Sigma, theta = make_problem(dim, condition_number, seed)
    X, y = sample(Sigma, theta, noise, n, np.random.default_rng(seed + 2))
    model = fit(method, X, y, lam)
    return float(model.predict([x])[0]), float(np.array(x) @ theta)
