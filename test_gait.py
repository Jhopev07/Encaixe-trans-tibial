import numpy as np
import pytest

from gait import FitMonitor, GaitEventDetector, Hysteresis, stance_times, symmetry_pct
from gait.synth import walk


def test_hysteresis_ignores_short_spike():
    h = Hysteresis(on=0.3, off=0.15, min_hold_s=0.02)
    fs = 1000
    states = [h.update(0.9 if 100 <= i < 110 else 0.0, i / fs) for i in range(300)]
    assert not any(states)  # 10 ms acima do limiar não basta


def test_hysteresis_holds_between_thresholds():
    h = Hysteresis(on=0.3, off=0.15, min_hold_s=0.0)
    assert h.update(0.5, 0.0) is True
    assert h.update(0.2, 0.001) is True  # entre off e on: continua em contato
    assert h.update(0.1, 0.002) is False


@pytest.mark.parametrize("seed", range(5))
def test_detects_every_step_with_bounded_delay(seed):
    heel, fore, truth = walk(n_steps=12, noise_sd=0.04, seed=seed)
    events = GaitEventDetector().run(heel, fore)
    hs = [e.t for e in events if e.kind == "heel_strike"]
    to = [e.t for e in events if e.kind == "toe_off"]
    assert len(hs) == len(to) == len(truth)
    for (t_hs, t_to), d_hs, d_to in zip(truth, hs, to):
        # atraso esperado: subir até 30% do pulso + 20 ms de permanência
        assert 0 <= d_hs - t_hs < 0.08
        assert abs(d_to - t_to) < 0.08


def test_event_order_is_physiological():
    heel, fore, _ = walk(n_steps=6, seed=1)
    kinds = [e.kind for e in GaitEventDetector().run(heel, fore)]
    for i in range(0, len(kinds), 4):
        assert kinds[i : i + 4] == ["heel_strike", "foot_flat", "heel_off", "toe_off"]


def test_stance_and_symmetry():
    heel, fore, truth = walk(n_steps=8, stance_frac=0.62, noise_sd=0.0, seed=0)
    st = stance_times(GaitEventDetector().run(heel, fore))
    assert len(st) == 8
    true_st = [b - a for a, b in truth]
    assert np.mean(st) == pytest.approx(np.mean(true_st), abs=0.1)
    assert symmetry_pct(1.0, 1.0) == 100
    assert symmetry_pct(0.6, 0.8) == pytest.approx(75.0)
    with pytest.raises(ValueError):
        symmetry_pct(0, 1)


def _baseline(rng):
    return 1.20 + rng.normal(0, 0.065, 15), 1.0 + rng.normal(0, 0.05, 15)


def test_fit_monitor_stable_without_change():
    rng = np.random.default_rng(3)
    bd, bp = _baseline(rng)
    m = FitMonitor(bd, bp)
    states = [m.update(1.20 + rng.normal(0, 0.065), 1.0 + rng.normal(0, 0.05), 0.95) for _ in range(12)]
    assert "changed" not in states


def test_fit_monitor_flags_persistent_shrink():
    rng = np.random.default_rng(4)
    bd, bp = _baseline(rng)
    m = FitMonitor(bd, bp)
    # coto 4% menor: distância +0,32 mm, pressão distal +18%
    states = [m.update(1.52 + rng.normal(0, 0.065), 1.18 + rng.normal(0, 0.05), 0.95) for _ in range(10)]
    assert states[-1] == "changed"


def test_fit_monitor_says_inconclusive_on_bad_signal():
    rng = np.random.default_rng(5)
    bd, bp = _baseline(rng)
    m = FitMonitor(bd, bp)
    states = [m.update(1.52, 1.18, 0.5) for _ in range(6)]
    assert set(states) == {"inconclusive"}


def test_fit_monitor_inconclusive_when_signals_disagree():
    rng = np.random.default_rng(6)
    bd, bp = _baseline(rng)
    m = FitMonitor(bd, bp)
    # distância sobe (ex.: liner colocado diferente), pressão não acompanha
    states = [m.update(1.55, 1.0, 0.95) for _ in range(8)]
    assert states[-1] == "inconclusive"
