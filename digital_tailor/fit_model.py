"""Fit prediction model.

A multinomial logistic-regression classifier (pure numpy, gradient descent)
predicts garment size from (height, chest, waist, hip). It is trained on a
synthetic anthropometric population generated from the size charts with
realistic correlated noise — so the model learns soft boundaries and returns
calibrated probabilities instead of hard chart cutoffs, and flags
"between sizes" cases via its confidence.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from .measurements import Measurements
from .sizing import TOPS

SIZES = list(TOPS)  # XS..XXL
RNG_SEED = 7


def synth_population(n_per_size: int = 400, seed: int = RNG_SEED) -> tuple[np.ndarray, np.ndarray]:
    """Sample bodies around each size band with correlated waist/hip/height."""
    rng = np.random.default_rng(seed)
    X, y = [], []
    for label, (lo, hi) in enumerate(TOPS.values()):
        chest = rng.uniform(lo, hi, n_per_size)
        height = 145 + (chest - 80) * 0.9 + rng.normal(0, 6, n_per_size)
        waist = chest - 14 + rng.normal(0, 4.5, n_per_size)
        hip = chest + 2 + rng.normal(0, 4.5, n_per_size)
        X.append(np.column_stack([height, chest, waist, hip]))
        y.append(np.full(n_per_size, label))
    return np.vstack(X), np.concatenate(y)


@dataclass
class FitModel:
    W: np.ndarray
    b: np.ndarray
    mu: np.ndarray
    sigma: np.ndarray

    def predict_proba(self, x: np.ndarray) -> np.ndarray:
        z = ((x - self.mu) / self.sigma) @ self.W + self.b
        z -= z.max(axis=-1, keepdims=True)
        e = np.exp(z)
        return e / e.sum(axis=-1, keepdims=True)

    def predict(self, m: Measurements) -> dict:
        x = np.array([[m.height_cm, m.chest_circumference_cm,
                       m.waist_circumference_cm, m.hip_circumference_cm]])
        p = self.predict_proba(x)[0]
        order = np.argsort(p)[::-1]
        best, second = order[0], order[1]
        result = {
            "size": SIZES[best],
            "confidence": round(float(p[best]), 3),
            "probabilities": {SIZES[i]: round(float(p[i]), 3) for i in range(len(SIZES))},
        }
        if p[best] < 0.65:
            result["note"] = (f"Between sizes {SIZES[min(best, second)]} and "
                              f"{SIZES[max(best, second)]} — choose by fit preference.")
        return result


def train(epochs: int = 300, lr: float = 0.5, seed: int = RNG_SEED) -> FitModel:
    X, y = synth_population(seed=seed)
    mu, sigma = X.mean(axis=0), X.std(axis=0)
    Xn = (X - mu) / sigma
    n, d, k = len(X), X.shape[1], len(SIZES)
    Y = np.eye(k)[y.astype(int)]
    rng = np.random.default_rng(seed)
    W = rng.normal(0, 0.01, (d, k))
    b = np.zeros(k)
    for _ in range(epochs):
        z = Xn @ W + b
        z -= z.max(axis=1, keepdims=True)
        e = np.exp(z)
        p = e / e.sum(axis=1, keepdims=True)
        g = (p - Y) / n
        W -= lr * (Xn.T @ g)
        b -= lr * g.sum(axis=0)
    return FitModel(W=W, b=b, mu=mu, sigma=sigma)


_model: FitModel | None = None


def get_model() -> FitModel:
    global _model
    if _model is None:
        _model = train()
    return _model
