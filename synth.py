"""Sinais sintéticos de palmilha para testar o motor de eventos sem hardware."""
from __future__ import annotations

import numpy as np


def _bump(t: np.ndarray, start: float, end: float) -> np.ndarray:
    """Pulso suave entre ``start`` e ``end`` (meia senoide), 0 fora dele."""
    x = np.zeros_like(t)
    m = (t >= start) & (t <= end)
    x[m] = np.sin(np.pi * (t[m] - start) / (end - start))
    return x


def walk(
    n_steps: int = 10,
    stride_s: float = 1.1,
    stance_frac: float = 0.62,
    fs_hz: float = 1000.0,
    noise_sd: float = 0.03,
    seed: int | None = 0,
) -> tuple[np.ndarray, np.ndarray, list[tuple[float, float]]]:
    """Gera calcanhar e antepé normalizados (0 a 1) para ``n_steps`` passadas.

    Devolve ``(heel, fore, truth)``; ``truth`` lista ``(contato, saída)`` reais
    de cada apoio, para medir o erro do detector.
    """
    rng = np.random.default_rng(seed)
    total = n_steps * stride_s + 0.3
    t = np.arange(0, total, 1 / fs_hz)
    heel = np.zeros_like(t)
    fore = np.zeros_like(t)
    truth = []
    for k in range(n_steps):
        hs = 0.2 + k * stride_s
        to = hs + stance_frac * stride_s
        stance = to - hs
        heel += _bump(t, hs, hs + 0.60 * stance)
        fore += _bump(t, hs + 0.25 * stance, to)
        truth.append((hs, to))
    heel += rng.normal(0, noise_sd, t.size)
    fore += rng.normal(0, noise_sd, t.size)
    return np.clip(heel, 0, 1), np.clip(fore, 0, 1), truth
