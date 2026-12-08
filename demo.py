"""Demonstração: detecta eventos numa caminhada sintética e mostra o atraso."""
import numpy as np

from gait import GaitEventDetector, stance_times
from gait.synth import walk

heel, fore, truth = walk(n_steps=10, noise_sd=0.04, seed=42)
events = GaitEventDetector().run(heel, fore)

hs = np.array([e.t for e in events if e.kind == "heel_strike"])
delay_ms = (hs - np.array([a for a, _ in truth])) * 1000
st = stance_times(events)

print(f"passos reais: {len(truth)}  detectados: {len(hs)}")
print(f"atraso do contato: mediana {np.median(delay_ms):.0f} ms, máx {delay_ms.max():.0f} ms")
print(f"apoio médio: {np.mean(st):.3f} s")
for e in events[:8]:
    print(f"  {e.t:7.3f} s  {e.kind}")
