# Arquitetura e segurança

## Circuito fechado

```
          ┌──────────── MEDIR ────────────┐
          │ palmilha (4 FSR) + IMU        │
          │ sensor liner–encaixe + temp.  │
          │ escaneamento do coto (celular)│
          └──────────────┬────────────────┘
                         ▼
               motor de eventos de marcha
               (hub no tubo, tempo real)
                         │  só o "quando"
          ┌──────────────┴───────────────┐
          ▼                              ▼
   INTERVIR (estimulador          APRENDER (app + plataforma)
   certificado: Sense, Rehab)     baseline da pessoa, tendências,
   "quanto" travado pelo          relatório para o protesista,
   profissional                   dataset anonimizado
          └──────────────► resposta medida de novo ◄──┘
```

## Módulos

| Módulo | Pergunta que responde | Entrada | Saída |
| --- | --- | --- | --- |
| Núcleo | Em que fase do passo a pessoa está? | FSR a 1 kHz, IMU | eventos `heel_strike`, `foot_flat`, `heel_off`, `toe_off` |
| Fit | O encaixe mudou de verdade? | distância liner–encaixe, pressão distal, temperatura, qualidade | `stable`, `watching`, `changed`, `inconclusive` |
| Sense | A pessoa sente o pé tocar o chão? | eventos do núcleo | gatilho para feedback eletrotátil na coxa (vibrotátil como controle) |
| Rehab | O músculo trabalha na hora certa? | eventos do núcleo | gatilho de FES na fase de apoio; sessões de NMES guiadas em casa |
| Twin | O que mudou ao longo das semanas? | sessões, escaneamentos, questionários | painel clínico e relatório de uma página |

## Orçamento de latência (meta)

Do toque do calcanhar ao comando que sai para o estimulador: **até 20 ms**.

| Etapa | Meta |
| --- | --- |
| FSR a 1 kHz e limiar com histerese | até 5 ms |
| Lógica do motor de eventos | menos de 1 ms |
| UART isolada por optoacoplador | menos de 0,2 ms |
| Computador do laboratório até o estimulador | 2 a 8 ms |

Bluetooth não entra no caminho do estímulo; serve só para status e download.

## Firmware e software

| Camada | Tecnologia |
| --- | --- |
| Hub | nRF52840 (XIAO Sense), Zephyr RTOS, threads de aquisição, gravação em microSD, BLE GATT |
| Laboratório | Raspberry Pi 5, controle do estimulador certificado em C/Python |
| Análise | Python (este repositório: `gait/`) |
| App | Flutter, funciona offline |
| Plataforma | Postgres com identidade separada das séries; LGPD desde o desenho |

## Princípios de segurança

1. **Software nunca é a única barreira.** Só o "quando" sai do software; a intensidade máxima fica travada no estimulador pelo profissional.
2. **Nenhum estimulador próprio em pessoas** na primeira geração: só equipamentos certificados.
3. **Nenhum eletrodo dentro do liner** na primeira geração.
4. **Isolamento em toda a cadeia:** bateria ou conversor isolado, gatilho por optoacoplador.
5. **Pulsos bifásicos com carga balanceada**, verificação de impedância antes do pulso, limitador de corrente e watchdog.
6. **Parada de emergência física**, fora do software.
7. **Análise de risco pela IEC 60601-2-10** antes de qualquer teste com pessoas.
8. **O sistema pode dizer "não sei".** O monitor do encaixe tem um estado `inconclusive` em vez de chutar.
9. **Nenhum teste em pessoas** sem bancada aprovada, parceiro clínico e comitê de ética.

## Etapas

| Etapa | O que prova |
| --- | --- |
| P0 · Mesa | sensores lidos e evento do calcanhar na UART em até 5 ms |
| P1 · Fantoma | o Fit percebe mudança de volume num coto simulado |
| P1b · Estímulo em bancada | gatilho sobre resistor de carga, sem pessoas |
| P2 · Vestível | kit no corpo, sem estímulo, com aprovação ética |
| P3 · Estímulo com pessoas | Sense e Rehab com parceiro clínico |
