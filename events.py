"""Motor de eventos de marcha a partir de sensores de força (FSR) na palmilha.

Recebe amostras de dois canais normalizados (0 a 1): calcanhar e antepé.
Cada canal passa por um limiar com histerese, para não "piscar" perto do
limiar, e por um tempo mínimo de permanência, para ignorar ruído curto.
Uma máquina de estados transforma o contato dos canais em eventos:

    SWING --calcanhar toca--> LOADING --antepé toca--> MID_STANCE
    MID_STANCE --calcanhar sai--> PUSH_OFF --antepé sai--> SWING

Eventos emitidos: ``heel_strike``, ``foot_flat``, ``heel_off``, ``toe_off``.

O caminho é deliberadamente simples e determinístico: é ele que, no
protótipo, dispara o estímulo. Aprendizado de máquina fica fora desse
caminho, só para qualidade de sinal e análises posteriores.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum


class Phase(str, Enum):
    SWING = "swing"
    LOADING = "loading"
    MID_STANCE = "mid_stance"
    PUSH_OFF = "push_off"


@dataclass(frozen=True)
class GaitEvent:
    kind: str
    t: float  # segundos


@dataclass
class Hysteresis:
    """Limiar com histerese e tempo mínimo de permanência."""

    on: float = 0.30
    off: float = 0.15
    min_hold_s: float = 0.02
    state: bool = False
    _pending_since: float | None = None

    def __post_init__(self) -> None:
        if not 0 <= self.off < self.on <= 1:
            raise ValueError("use 0 <= off < on <= 1")

    def update(self, x: float, t: float) -> bool:
        """Atualiza com a amostra ``x`` no instante ``t``; devolve o contato."""
        wants = x >= self.on if not self.state else x > self.off
        if wants == self.state:
            self._pending_since = None
            return self.state
        if self._pending_since is None:
            self._pending_since = t
        if t - self._pending_since >= self.min_hold_s:
            self.state = wants
            self._pending_since = None
        return self.state


@dataclass
class GaitEventDetector:
    fs_hz: float = 1000.0
    heel: Hysteresis = field(default_factory=Hysteresis)
    fore: Hysteresis = field(default_factory=Hysteresis)
    phase: Phase = Phase.SWING
    _n: int = 0

    def step(self, heel_x: float, fore_x: float) -> list[GaitEvent]:
        """Processa uma amostra de cada canal e devolve os eventos novos."""
        t = self._n / self.fs_hz
        self._n += 1
        h = self.heel.update(heel_x, t)
        f = self.fore.update(fore_x, t)
        out: list[GaitEvent] = []

        if self.phase is Phase.SWING and (h or f):
            # Toque pelo antepé (comum em quem usa prótese) também abre o apoio.
            out.append(GaitEvent("heel_strike", t))
            self.phase = Phase.LOADING
        if self.phase is Phase.LOADING and h and f:
            out.append(GaitEvent("foot_flat", t))
            self.phase = Phase.MID_STANCE
        if self.phase in (Phase.LOADING, Phase.MID_STANCE) and not h and f:
            out.append(GaitEvent("heel_off", t))
            self.phase = Phase.PUSH_OFF
        if self.phase is not Phase.SWING and not h and not f:
            out.append(GaitEvent("toe_off", t))
            self.phase = Phase.SWING
        return out

    def run(self, heel, fore) -> list[GaitEvent]:
        events: list[GaitEvent] = []
        for a, b in zip(heel, fore):
            events.extend(self.step(float(a), float(b)))
        return events


def stance_times(events: list[GaitEvent]) -> list[float]:
    """Duração de cada fase de apoio (do ``heel_strike`` ao ``toe_off``)."""
    out, start = [], None
    for e in events:
        if e.kind == "heel_strike":
            start = e.t
        elif e.kind == "toe_off" and start is not None:
            out.append(e.t - start)
            start = None
    return out


def symmetry_pct(left: float, right: float) -> float:
    """Simetria entre dois lados em %, 100 = perfeitamente simétrico."""
    if left <= 0 or right <= 0:
        raise ValueError("valores precisam ser positivos")
    return 100.0 * min(left, right) / max(left, right)
