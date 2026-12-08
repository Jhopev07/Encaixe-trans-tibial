"""Monitor do encaixe: decide se uma mudança é real, ou se ainda não dá para saber.

Cada sessão entrega a distância média liner–encaixe, a pressão distal
normalizada e uma nota de qualidade de sinal (0 a 1). O monitor compara com
o baseline da própria pessoa:

1. z robusto: (x - mediana do baseline) / (1,4826 × MAD do baseline);
2. suavização exponencial (EWMA) para não reagir a uma sessão isolada;
3. regras de decisão:
   - qualidade baixa nas últimas sessões -> ``inconclusive``;
   - distância fora da faixa por ``persist`` sessões seguidas e pressão
     indo na mesma direção -> ``changed``;
   - distância fora sem a pressão concordar -> ``inconclusive``;
   - caso contrário -> ``stable``.

Os parâmetros são premissas a calibrar em bancada, não valores validados.
Este monitor só informa; ele não dispara nenhum estímulo.
"""
from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np


def robust_z(x: float, baseline: np.ndarray) -> float:
    med = float(np.median(baseline))
    mad = float(np.median(np.abs(baseline - med))) * 1.4826
    return (x - med) / mad if mad > 0 else 0.0


@dataclass
class FitMonitor:
    baseline_dist: np.ndarray
    baseline_press: np.ndarray
    lam: float = 0.3
    z_limit: float = 2.0
    persist: int = 3
    min_quality: float = 0.75
    _zd: float = 0.0
    _zp: float = 0.0
    _run: int = 0
    _q: list[float] = field(default_factory=list)

    def __post_init__(self) -> None:
        self.baseline_dist = np.asarray(self.baseline_dist, float)
        self.baseline_press = np.asarray(self.baseline_press, float)
        if len(self.baseline_dist) < 5 or len(self.baseline_press) < 5:
            raise ValueError("baseline precisa de pelo menos 5 sessões")

    def update(self, dist: float, press: float, quality: float) -> str:
        self._zd = self.lam * robust_z(dist, self.baseline_dist) + (1 - self.lam) * self._zd
        self._zp = self.lam * robust_z(press, self.baseline_press) + (1 - self.lam) * self._zp
        self._q = (self._q + [quality])[-self.persist:]

        if np.mean(self._q) < self.min_quality:
            self._run = 0
            return "inconclusive"
        self._run = self._run + 1 if abs(self._zd) > self.z_limit else 0
        if self._run < self.persist:
            return "stable" if self._run == 0 else "watching"
        # Coto encolhe: distância sobe e pressão distal sobe junto.
        agrees = np.sign(self._zd) == np.sign(self._zp) and abs(self._zp) > 1.0
        return "changed" if agrees else "inconclusive"
