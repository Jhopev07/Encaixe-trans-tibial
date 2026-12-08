# Prótese transtibial que mede, estimula e aprende

> Projeto em andamento (Fase 0: software e simulação). Nome do produto em definição; os módulos usam nomes de trabalho.

Quem usa prótese abaixo do joelho convive com um coto que muda de volume ao longo do dia, um encaixe que deixa de servir sem aviso e a perda da sensação de onde o pé está. Hoje, cada um desses problemas é tratado separadamente, e quase sempre só no consultório.

Este projeto junta tudo num **circuito fechado**:

1. **Medir** como o encaixe assenta e como a pessoa caminha, com sensores no encaixe, na palmilha e o celular.
2. **Intervir** com eletroestimulação no momento certo do passo, sempre por estimuladores certificados.
3. **Aprender** com o baseline de cada pessoa e mostrar ao protesista e ao fisioterapeuta se a intervenção funcionou.

**Blueprint interativo** ([`blueprint/index.html`](blueprint/index.html); ative o GitHub Pages para abrir como página): as 15 peças do protótipo em camadas anatômicas, a simulação de um passo do calcanhar ao pulso e o monitor do encaixe decidindo se o encaixe mudou.

![Blueprint interativo do protótipo](docs/blueprint.png)

## Módulos

| Módulo | O que faz |
| --- | --- |
| **Núcleo** | Motor de eventos de marcha em tempo real, no hub preso ao tubo da prótese |
| **Fit** | Monitora o encaixe contra o baseline da pessoa e avisa só quando a mudança persiste |
| **Sense** | Devolve a sensação do passo com feedback eletrotátil na coxa |
| **Rehab** | Estimulação funcional sincronizada à marcha e sessões guiadas em casa |
| **Twin** | Escaneamento do coto pelo celular, histórico e painel clínico |

Mais detalhes em [docs/arquitetura.md](docs/arquitetura.md).

## Código (Fase 0)

O pacote `gait/` é o núcleo de software, testado com sinais sintéticos enquanto o hardware não existe:

- `gait/events.py`: máquina de estados que transforma dois canais de FSR em eventos de marcha (`heel_strike`, `foot_flat`, `heel_off`, `toe_off`), com limiar com histerese e tempo mínimo de permanência.
- `gait/fit_monitor.py`: decide entre `stable`, `watching`, `changed` e `inconclusive` usando z robusto contra o baseline, EWMA, persistência e concordância entre sinais.
- `gait/synth.py`: gerador de caminhada sintética com ruído e verdade de referência.

```bash
pip install numpy pytest
pytest -q                          # 13 testes
PYTHONPATH=. python examples/demo.py
```

Na simulação, o detector acha todos os passos. O atraso de cerca de 65 ms no contato vem da subida lenta do sinal sintético mais 20 ms de filtro anti-ruído. Ajustar limiares e medir o atraso real com FSR é o objetivo do P0, com meta de até 5 ms.

## Segurança em primeiro lugar

- O software só decide **quando** estimular; **quanto** fica travado no estimulador pelo profissional.
- Nenhum estimulador próprio e nenhum eletrodo dentro do liner na primeira geração.
- Nenhum teste em pessoas sem bancada aprovada, parceiro clínico e comitê de ética.

## Roadmap

| Etapa | Quando | O quê |
| --- | --- | --- |
| Fase 0 | até mar/2027 | Software, simulação e documentação |
| P0 · Mesa | mar–abr/2027 | Hub e sensores na bancada |
| P1 · Fantoma | abr–jul/2027 | Coto simulado para validar o Fit |
| P2 · Vestível | ago/2027 em diante | Kit no corpo, sem estímulo |
| P3 | 2028 | Estímulo com pessoas, com parceiro clínico |

## Equipe

Coordenação: João. Projeto de longo prazo ligado à graduação em Engenharia de Computação no Inteli, com colaboração de estudantes de mecânica, mecatrônica e software.

## English summary

A closed-loop platform for below-knee prosthesis users: it **measures** socket fit and gait, **intervenes** with gait-synchronised electrical stimulation through certified stimulators, and **learns** each user's baseline. This repository holds the interactive prototype blueprint, the architecture and the Phase 0 software core: a real-time gait event state machine and a socket fit monitor that can say "inconclusive" instead of guessing, with 13 tests on synthetic data.

## Aviso

Este não é um dispositivo médico. Nada aqui deve ser usado em pessoas sem supervisão clínica e aprovação ética.

## Licença

A definir.
