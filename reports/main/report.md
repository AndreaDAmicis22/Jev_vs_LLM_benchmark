# Risultati del benchmark · run `main`

> Generato da `jevbench report` il 2026-12-02T16:31:18+00:00 (UTC). Modelli effettivamente serviti: `gpt-5.4-2026-03-05`, `gpt-5.4-mini-2026-03-17`, `microsoft-decision-1`.
> Metodologia, limiti e interpretazione: [docs/03-metodologia.md](../../docs/03-metodologia.md) e [docs/04-risultati-e-raccomandazioni.md](../../docs/04-risultati-e-raccomandazioni.md).

## Sintesi

| Scenario | Sistema | Accuratezza [IC 95%] | Metrica secondaria | Latenza p50 (ms) | Latenza p95 (ms) | Costo / 1.000 richieste |
|---|---|---|---|---|---|---|
| S1 · Richieste in ingresso | Microsoft-Decision-1 | 89.2% [86.2–91.8] | macro-F1 0.891 | 230 | 408 | $0.054 |
| S1 · Richieste in ingresso | Microsoft-Decision-1 · media su 3 ordini | 88.8% [85.8–91.4] | macro-F1 0.887 | 372 | 618 | $0.161 |
| S1 · Richieste in ingresso | GPT-5.4 · reasoning none | 87.6% [84.6–90.4] | macro-F1 0.875 | 1,113 | 2,426 | $1.15 |
| S1 · Richieste in ingresso | GPT-5.4 · reasoning medium | 88.4% [85.4–91.2] | macro-F1 0.881 | 1,506 | 3,082 | $2.23 |
| S1 · Richieste in ingresso | GPT-5.4 mini · reasoning none | 86.0% [82.8–89.0] | macro-F1 0.857 | 1,321 | 1,896 | $0.639 |
| S2 · Passo successivo workflow | Microsoft-Decision-1 | 77.2% [73.4–80.8] | macro-F1 0.770 | 210 | 400 | $0.058 |
| S2 · Passo successivo workflow | Microsoft-Decision-1 · media su 3 ordini | 77.2% [73.4–80.8] | macro-F1 0.769 | 307 | 442 | $0.130 |
| S2 · Passo successivo workflow | GPT-5.4 · reasoning none | 79.4% [75.8–82.8] | macro-F1 0.794 | 1,148 | 1,770 | $3.14 |
| S2 · Passo successivo workflow | GPT-5.4 · reasoning medium | 82.0% [78.4–85.2] | macro-F1 0.823 | 2,126 | 16,610 | $7.08 |
| S2 · Passo successivo workflow | GPT-5.4 mini · reasoning none | 57.8% [53.4–62.0] | macro-F1 0.580 | 957 | 1,394 | $1.03 |
| S3 · Qualità output generato | Microsoft-Decision-1 | 43.6% [39.2–48.0] | QWK 0.594 | 198 | 366 | $0.029 |
| S3 · Qualità output generato | GPT-5.4 · reasoning none | 37.6% [33.4–42.0] | QWK 0.541 | 1,164 | 1,800 | $2.04 |
| S3 · Qualità output generato | GPT-5.4 · reasoning medium | 41.8% [37.6–46.2] | QWK 0.597 | 2,948 | 5,166 | $4.74 |
| S3 · Qualità output generato | GPT-5.4 mini · reasoning none | 31.6% [27.6–35.8] | QWK 0.564 | 1,107 | 1,589 | $0.616 |
| S4 · Richieste in italiano | Microsoft-Decision-1 | 87.0% [84.2–89.8] | macro-F1 0.865 | 206 | 398 | $0.047 |
| S4 · Richieste in italiano | Microsoft-Decision-1 · media su 3 ordini | 86.8% [84.0–89.6] | macro-F1 0.863 | 289 | 445 | $0.140 |
| S4 · Richieste in italiano | GPT-5.4 · reasoning none | 83.4% [80.0–86.6] | macro-F1 0.836 | 1,073 | 1,626 | $1.15 |
| S4 · Richieste in italiano | GPT-5.4 · reasoning medium | 83.6% [80.2–86.8] | macro-F1 0.836 | 1,485 | 3,437 | $2.27 |
| S4 · Richieste in italiano | GPT-5.4 mini · reasoning none | 81.8% [78.2–85.2] | macro-F1 0.821 | 1,139 | 1,566 | $0.445 |
| S5 · Verifica risposta (sì/no) | Microsoft-Decision-1 | 95.8% [94.0–97.4] | macro-F1 0.958 | 177 | 257 | $0.010 |
| S5 · Verifica risposta (sì/no) | GPT-5.4 · reasoning none | 95.4% [93.6–97.2] | macro-F1 0.954 | 1,048 | 1,632 | $0.985 |
| S5 · Verifica risposta (sì/no) | GPT-5.4 · reasoning medium | 96.2% [94.4–97.8] | macro-F1 0.962 | 1,990 | 4,207 | $2.26 |
| S5 · Verifica risposta (sì/no) | GPT-5.4 mini · reasoning none | 93.8% [91.6–95.8] | macro-F1 0.938 | 1,017 | 1,627 | $0.296 |

## Qualità

<picture><source media="(prefers-color-scheme: dark)" srcset="figures/quality-dark.png"><img alt="Accuratezza per scenario" src="figures/quality-light.png"></picture>

### S1 - Classificazione delle richieste in ingresso

Dataset: Banking77 (PolyAI, Casanueva et al. 2020), split test, CC BY 4.0. Opzioni: 77.

| Sistema | n | errori API | Accuratezza | IC 95% | Macro-F1 | IC 95% |
|---|---|---|---|---|---|---|
| Microsoft-Decision-1 | 500 | 0 | 89.2% | [86.2–91.8] | 0.891 | [0.852–0.911] |
| Microsoft-Decision-1 · media su 3 ordini | 500 | 0 | 88.8% | [85.8–91.4] | 0.887 | [0.847–0.907] |
| GPT-5.4 · reasoning none | 500 | 0 | 87.6% | [84.6–90.4] | 0.875 | [0.834–0.895] |
| GPT-5.4 · reasoning medium | 500 | 0 | 88.4% | [85.4–91.2] | 0.881 | [0.842–0.901] |
| GPT-5.4 mini · reasoning none | 500 | 0 | 86.0% | [82.8–89.0] | 0.857 | [0.813–0.878] |

Test di McNemar esatto (stessi esempi):

| Confronto | Solo Microsoft-Decision-1 corretto | Solo l'altro sistema corretto | p-value |
|---|---|---|---|
| Microsoft-Decision-1 vs Microsoft-Decision-1 · media su 3 ordini | 2 | 0 | 0.5 |
| Microsoft-Decision-1 vs GPT-5.4 · reasoning none | 17 | 9 | 0.169 |
| Microsoft-Decision-1 vs GPT-5.4 · reasoning medium | 14 | 10 | 0.541 |
| Microsoft-Decision-1 vs GPT-5.4 mini · reasoning none | 28 | 12 | 0.0166 |

### S2 - Decisione del passo successivo in un workflow

Dataset: ABCD v1.1 (ASAPP, Chen et al. NAACL 2021), split test (+dev for rare actions), MIT. Opzioni: 30.

| Sistema | n | errori API | Accuratezza | IC 95% | Macro-F1 | IC 95% |
|---|---|---|---|---|---|---|
| Microsoft-Decision-1 | 500 | 0 | 77.2% | [73.4–80.8] | 0.770 | [0.729–0.799] |
| Microsoft-Decision-1 · media su 3 ordini | 500 | 0 | 77.2% | [73.4–80.8] | 0.769 | [0.728–0.799] |
| GPT-5.4 · reasoning none | 500 | 0 | 79.4% | [75.8–82.8] | 0.794 | [0.754–0.823] |
| GPT-5.4 · reasoning medium | 500 | 0 | 82.0% | [78.4–85.2] | 0.823 | [0.786–0.851] |
| GPT-5.4 mini · reasoning none | 500 | 0 | 57.8% | [53.4–62.0] | 0.580 | [0.538–0.611] |

Test di McNemar esatto (stessi esempi):

| Confronto | Solo Microsoft-Decision-1 corretto | Solo l'altro sistema corretto | p-value |
|---|---|---|---|
| Microsoft-Decision-1 vs Microsoft-Decision-1 · media su 3 ordini | 3 | 3 | 1 |
| Microsoft-Decision-1 vs GPT-5.4 · reasoning none | 23 | 34 | 0.185 |
| Microsoft-Decision-1 vs GPT-5.4 · reasoning medium | 17 | 41 | 0.00223 |
| Microsoft-Decision-1 vs GPT-5.4 mini · reasoning none | 129 | 32 | 5.24e-15 |

### S3 - Valutazione della qualita' di un output generato

Dataset: HelpSteer2 (NVIDIA, Wang et al. 2024), split validation, CC BY 4.0. Opzioni: 5.

| Sistema | Risposte | Esatta | Entro ±1 | MAE | QWK [IC 95%] | Spearman | Gate ≥3: accuratezza | Gate ≥3: F1 | Livello medio previsto (umano) |
|---|---|---|---|---|---|---|---|---|---|
| Microsoft-Decision-1 | 500/500 | 43.6% | 82.4% | 0.80 | 0.594 [0.520–0.658] | 0.620 | 73.8% | 0.707 | 2.11 (2.17) |
| GPT-5.4 · reasoning none | 500/500 | 37.6% | 78.6% | 0.88 | 0.541 [0.479–0.598] | 0.603 | 68.8% | 0.552 | 1.80 (2.17) |
| GPT-5.4 · reasoning medium | 500/500 | 41.8% | 82.6% | 0.80 | 0.597 [0.538–0.655] | 0.621 | 71.2% | 0.611 | 1.83 (2.17) |
| GPT-5.4 mini · reasoning none | 500/500 | 31.6% | 80.6% | 0.91 | 0.564 [0.502–0.620] | 0.578 | 69.4% | 0.633 | 2.06 (2.17) |

*Esatta* conta le richieste fallite come errori; le altre metriche sono calcolate sulle richieste con risposta. Spearman usa il punteggio atteso (media pesata dei livelli) quando disponibile. *Gate ≥3*: decisione binaria sul livello ≥ 3 (S3: risposta accettabile, helpfulness ≥ 3; BS4: emergenza da passare al pronto intervento).

Test di McNemar esatto (stessi esempi):

| Confronto | Solo Microsoft-Decision-1 corretto | Solo l'altro sistema corretto | p-value |
|---|---|---|---|
| Microsoft-Decision-1 vs GPT-5.4 · reasoning none | 101 | 71 | 0.0267 |
| Microsoft-Decision-1 vs GPT-5.4 · reasoning medium | 93 | 84 | 0.548 |
| Microsoft-Decision-1 vs GPT-5.4 mini · reasoning none | 118 | 58 | 7.17e-06 |

### S4 - Classificazione delle richieste in italiano

Dataset: MASSIVE 1.1 it-IT (Amazon, FitzGerald et al. 2023), split test (+dev per gli intent rari), CC BY 4.0. Opzioni: 60.

| Sistema | n | errori API | Accuratezza | IC 95% | Macro-F1 | IC 95% |
|---|---|---|---|---|---|---|
| Microsoft-Decision-1 | 500 | 0 | 87.0% | [84.2–89.8] | 0.865 | [0.827–0.888] |
| Microsoft-Decision-1 · media su 3 ordini | 500 | 0 | 86.8% | [84.0–89.6] | 0.863 | [0.825–0.886] |
| GPT-5.4 · reasoning none | 500 | 0 | 83.4% | [80.0–86.6] | 0.836 | [0.795–0.859] |
| GPT-5.4 · reasoning medium | 500 | 0 | 83.6% | [80.2–86.8] | 0.836 | [0.794–0.859] |
| GPT-5.4 mini · reasoning none | 500 | 0 | 81.8% | [78.2–85.2] | 0.821 | [0.778–0.843] |

Test di McNemar esatto (stessi esempi):

| Confronto | Solo Microsoft-Decision-1 corretto | Solo l'altro sistema corretto | p-value |
|---|---|---|---|
| Microsoft-Decision-1 vs Microsoft-Decision-1 · media su 3 ordini | 1 | 0 | 1 |
| Microsoft-Decision-1 vs GPT-5.4 · reasoning none | 30 | 12 | 0.00792 |
| Microsoft-Decision-1 vs GPT-5.4 · reasoning medium | 28 | 11 | 0.00948 |
| Microsoft-Decision-1 vs GPT-5.4 mini · reasoning none | 33 | 7 | 4.23e-05 |

### S5 - Verifica della risposta di un assistente (sì/no)

Dataset: HaluEval QA (Li et al., EMNLP 2023, su HotpotQA/Wikipedia), MIT; risposte di massimo 4 parole, metà giuste e metà allucinate. Opzioni: 2.

| Sistema | n | errori API | Accuratezza | IC 95% | Macro-F1 | IC 95% |
|---|---|---|---|---|---|---|
| Microsoft-Decision-1 | 500 | 0 | 95.8% | [94.0–97.4] | 0.958 | [0.940–0.974] |
| GPT-5.4 · reasoning none | 500 | 0 | 95.4% | [93.6–97.2] | 0.954 | [0.936–0.972] |
| GPT-5.4 · reasoning medium | 500 | 0 | 96.2% | [94.4–97.8] | 0.962 | [0.944–0.978] |
| GPT-5.4 mini · reasoning none | 500 | 0 | 93.8% | [91.6–95.8] | 0.938 | [0.916–0.958] |

Test di McNemar esatto (stessi esempi):

| Confronto | Solo Microsoft-Decision-1 corretto | Solo l'altro sistema corretto | p-value |
|---|---|---|---|
| Microsoft-Decision-1 vs GPT-5.4 · reasoning none | 7 | 5 | 0.774 |
| Microsoft-Decision-1 vs GPT-5.4 · reasoning medium | 6 | 8 | 0.791 |
| Microsoft-Decision-1 vs GPT-5.4 mini · reasoning none | 14 | 4 | 0.0309 |

<picture><source media="(prefers-color-scheme: dark)" srcset="figures/confusion-dark.png"><img alt="Matrici di confusione S3" src="figures/confusion-light.png"></picture>

## Latenza

<picture><source media="(prefers-color-scheme: dark)" srcset="figures/latency-dark.png"><img alt="Distribuzione della latenza" src="figures/latency-light.png"></picture>

| Scenario | Sistema | Media | p50 | p90 | p95 | p99 | Server p50 |
|---|---|---|---|---|---|---|---|
| S1 · Richieste in ingresso | Microsoft-Decision-1 | 271 | 230 | 406 | 408 | 434 | – |
| S1 · Richieste in ingresso | Microsoft-Decision-1 · media su 3 ordini | 388 | 372 | 512 | 618 | 658 | – |
| S1 · Richieste in ingresso | GPT-5.4 · reasoning none | 1,246 | 1,113 | 1,705 | 2,426 | 3,018 | – |
| S1 · Richieste in ingresso | GPT-5.4 · reasoning medium | 1,694 | 1,506 | 2,460 | 3,082 | 5,410 | – |
| S1 · Richieste in ingresso | GPT-5.4 mini · reasoning none | 1,360 | 1,321 | 1,699 | 1,896 | 3,662 | – |
| S2 · Passo successivo workflow | Microsoft-Decision-1 | 238 | 210 | 352 | 400 | 411 | – |
| S2 · Passo successivo workflow | Microsoft-Decision-1 · media su 3 ordini | 330 | 307 | 411 | 442 | 633 | – |
| S2 · Passo successivo workflow | GPT-5.4 · reasoning none | 1,241 | 1,148 | 1,524 | 1,770 | 2,927 | – |
| S2 · Passo successivo workflow | GPT-5.4 · reasoning medium | 4,191 | 2,126 | 8,365 | 16,610 | 27,763 | – |
| S2 · Passo successivo workflow | GPT-5.4 mini · reasoning none | 1,014 | 957 | 1,243 | 1,394 | 1,923 | – |
| S3 · Qualità output generato | Microsoft-Decision-1 | 220 | 198 | 285 | 366 | 416 | – |
| S3 · Qualità output generato | GPT-5.4 · reasoning none | 1,253 | 1,164 | 1,567 | 1,800 | 3,363 | – |
| S3 · Qualità output generato | GPT-5.4 · reasoning medium | 3,187 | 2,948 | 4,673 | 5,166 | 7,270 | – |
| S3 · Qualità output generato | GPT-5.4 mini · reasoning none | 1,102 | 1,107 | 1,466 | 1,589 | 2,350 | – |
| S4 · Richieste in italiano | Microsoft-Decision-1 | 238 | 206 | 355 | 398 | 419 | – |
| S4 · Richieste in italiano | Microsoft-Decision-1 · media su 3 ordini | 301 | 289 | 384 | 445 | 499 | – |
| S4 · Richieste in italiano | GPT-5.4 · reasoning none | 1,144 | 1,073 | 1,380 | 1,626 | 3,023 | – |
| S4 · Richieste in italiano | GPT-5.4 · reasoning medium | 1,764 | 1,485 | 2,565 | 3,437 | 5,619 | – |
| S4 · Richieste in italiano | GPT-5.4 mini · reasoning none | 1,182 | 1,139 | 1,483 | 1,566 | 2,919 | – |
| S5 · Verifica risposta (sì/no) | Microsoft-Decision-1 | 190 | 177 | 235 | 257 | 316 | – |
| S5 · Verifica risposta (sì/no) | GPT-5.4 · reasoning none | 1,130 | 1,048 | 1,387 | 1,632 | 3,383 | – |
| S5 · Verifica risposta (sì/no) | GPT-5.4 · reasoning medium | 2,304 | 1,990 | 3,560 | 4,207 | 6,198 | – |
| S5 · Verifica risposta (sì/no) | GPT-5.4 mini · reasoning none | 1,133 | 1,017 | 1,516 | 1,627 | 3,648 | – |

Latenze in millisecondi, misurate lato client sul tentativo andato a buon fine (connessioni già aperte da una richiesta di warm-up). *Server p50* è il tempo di elaborazione dichiarato dal gateway TypeSafe (`x-envoy-upstream-service-time`); Azure non espone un equivalente.

## Costo

| Scenario | Sistema | USD / 1.000 richieste | Token input medi | Input in cache | Token output medi | di cui reasoning | Costo del run |
|---|---|---|---|---|---|---|---|
| S1 · Richieste in ingresso | Microsoft-Decision-1 | $0.054 | 1,288 | 0% | 1 | 0 | $0.027 |
| S1 · Richieste in ingresso | Microsoft-Decision-1 · media su 3 ordini | $0.161 | 3,826 | 0% | 3 | 0 | $0.080 |
| S1 · Richieste in ingresso | GPT-5.4 · reasoning none | $1.15 | 1,810 | 90% | 19 | 0 | $0.574 |
| S1 · Richieste in ingresso | GPT-5.4 · reasoning medium | $2.23 | 1,810 | 88% | 85 | 64 | $1.11 |
| S1 · Richieste in ingresso | GPT-5.4 mini · reasoning none | $0.639 | 1,810 | 66% | 19 | 0 | $0.320 |
| S2 · Passo successivo workflow | Microsoft-Decision-1 | $0.058 | 1,372 | 0% | 1 | 0 | $0.029 |
| S2 · Passo successivo workflow | Microsoft-Decision-1 · media su 3 ordini | $0.130 | 3,101 | 0% | 3 | 0 | $0.065 |
| S2 · Passo successivo workflow | GPT-5.4 · reasoning none | $3.14 | 1,516 | 27% | 18 | 0 | $1.57 |
| S2 · Passo successivo workflow | GPT-5.4 · reasoning medium | $7.08 | 1,516 | 33% | 295 | 276 | $3.54 |
| S2 · Passo successivo workflow | GPT-5.4 mini · reasoning none | $1.03 | 1,516 | 19% | 18 | 0 | $0.514 |
| S3 · Qualità output generato | Microsoft-Decision-1 | $0.029 | 679 | 0% | 1 | 0 | $0.014 |
| S3 · Qualità output generato | GPT-5.4 · reasoning none | $2.04 | 730 | 0% | 15 | 0 | $1.02 |
| S3 · Qualità output generato | GPT-5.4 · reasoning medium | $4.74 | 730 | 0% | 194 | 177 | $2.37 |
| S3 · Qualità output generato | GPT-5.4 mini · reasoning none | $0.616 | 730 | 0% | 15 | 0 | $0.308 |
| S4 · Richieste in italiano | Microsoft-Decision-1 | $0.047 | 1,119 | 0% | 1 | 0 | $0.024 |
| S4 · Richieste in italiano | Microsoft-Decision-1 · media su 3 ordini | $0.140 | 3,325 | 0% | 3 | 0 | $0.070 |
| S4 · Richieste in italiano | GPT-5.4 · reasoning none | $1.15 | 1,579 | 87% | 19 | 0 | $0.573 |
| S4 · Richieste in italiano | GPT-5.4 · reasoning medium | $2.27 | 1,579 | 84% | 87 | 66 | $1.13 |
| S4 · Richieste in italiano | GPT-5.4 mini · reasoning none | $0.445 | 1,579 | 77% | 19 | 0 | $0.223 |
| S5 · Verifica risposta (sì/no) | Microsoft-Decision-1 | $0.010 | 239 | 0% | 1 | 0 | $0.00503 |
| S5 · Verifica risposta (sì/no) | GPT-5.4 · reasoning none | $0.985 | 298 | 0% | 16 | 0 | $0.492 |
| S5 · Verifica risposta (sì/no) | GPT-5.4 · reasoning medium | $2.26 | 298 | 0% | 101 | 83 | $1.13 |
| S5 · Verifica risposta (sì/no) | GPT-5.4 mini · reasoning none | $0.296 | 298 | 0% | 16 | 0 | $0.148 |

Prezzi applicati: Microsoft-Decision-1 0.042 $/M token input, output gratuito ([fonte](https://techcommunity.microsoft.com/blog/azure-ai-foundry-blog/introducing-microsoft-decision-1-in-microsoft-foundry-for-decision-and-classific/4562742)); Jev 0.042 $/M token input, output gratuito ([fonte](https://docs.typesafe.ai/models.md)); GPT-5.4 2.5 $/M input, 0.25 $/M input in cache, 15.0 $/M output ([fonte](https://techcommunity.microsoft.com/blog/azure-ai-foundry-blog/introducing-gpt-5-4-in-microsoft-foundry/4499785)); GPT-5.4 mini 0.75 $/M input, 0.075 $/M in cache, 4.5 $/M output ([fonte](https://www.azurespeed.com/AzureAiModelPricing/Models/openai-gpt-5-4-mini)). I token dei modelli di decisione e di GPT-5.4 sono contati da tokenizer diversi.

## Calibrazione e confidenza

<picture><source media="(prefers-color-scheme: dark)" srcset="figures/calibration-dark.png"><img alt="Calibrazione" src="figures/calibration-light.png"></picture>

<picture><source media="(prefers-color-scheme: dark)" srcset="figures/selective-dark.png"><img alt="Accuratezza vs copertura" src="figures/selective-light.png"></picture>

| Scenario | Sistema | ECE ↓ | Brier ↓ | AUROC giusto/sbagliato ↑ | Risposte con p ≥ 0,99 |
|---|---|---|---|---|---|
| S1 · Richieste in ingresso | Microsoft-Decision-1 | 0.045 | 0.071 | 0.878 | 61% |
| S1 · Richieste in ingresso | Microsoft-Decision-1 · media su 3 ordini | 0.051 | 0.071 | 0.881 | 61% |
| S1 · Richieste in ingresso | GPT-5.4 · reasoning none | 0.114 | 0.112 | 0.679 | 94% |
| S1 · Richieste in ingresso | GPT-5.4 mini · reasoning none | 0.121 | 0.124 | 0.794 | 84% |
| S2 · Passo successivo workflow | Microsoft-Decision-1 | 0.098 | 0.136 | 0.841 | 28% |
| S2 · Passo successivo workflow | Microsoft-Decision-1 · media su 3 ordini | 0.096 | 0.139 | 0.837 | 28% |
| S2 · Passo successivo workflow | GPT-5.4 · reasoning none | 0.195 | 0.193 | 0.770 | 88% |
| S2 · Passo successivo workflow | GPT-5.4 mini · reasoning none | 0.343 | 0.352 | 0.683 | 55% |
| S3 · Qualità output generato | Microsoft-Decision-1 | 0.098 | 0.236 | 0.660 | 0% |
| S3 · Qualità output generato | GPT-5.4 · reasoning none | 0.546 | 0.542 | 0.557 | 60% |
| S3 · Qualità output generato | GPT-5.4 mini · reasoning none | 0.511 | 0.498 | 0.565 | 29% |
| S4 · Richieste in italiano | Microsoft-Decision-1 | 0.069 | 0.086 | 0.861 | 68% |
| S4 · Richieste in italiano | Microsoft-Decision-1 · media su 3 ordini | 0.070 | 0.084 | 0.867 | 68% |
| S4 · Richieste in italiano | GPT-5.4 · reasoning none | 0.149 | 0.147 | 0.770 | 90% |
| S4 · Richieste in italiano | GPT-5.4 mini · reasoning none | 0.157 | 0.152 | 0.798 | 85% |
| S5 · Verifica risposta (sì/no) | Microsoft-Decision-1 | 0.020 | 0.035 | 0.907 | 76% |
| S5 · Verifica risposta (sì/no) | GPT-5.4 · reasoning none | 0.043 | 0.042 | 0.720 | 98% |
| S5 · Verifica risposta (sì/no) | GPT-5.4 mini · reasoning none | 0.049 | 0.053 | 0.908 | 92% |

La probabilità usata è quella assegnata alla risposta scelta: per i modelli di decisione la `probabilities[choice]`, per GPT-5.4 senza reasoning la probabilità della sequenza di token della label (logprobs). Con reasoning attivo l'API non restituisce logprobs.

## Combinazione: cascata Microsoft-Decision-1 → LLM

<picture><source media="(prefers-color-scheme: dark)" srcset="figures/tradeoff-dark.png"><img alt="Accuratezza vs costo" src="figures/tradeoff-light.png"></picture>

Microsoft-Decision-1 risponde a tutte le richieste; quelle con probabilità della risposta (scenari Choice e sì/no) o confidenza (scenari Score) sotto la soglia τ vengono inoltrate all'LLM. Per la variante *media su 3 ordini* viene inoltrata anche ogni richiesta su cui i tre ordini delle opzioni non concordano. Il punto operativo è la soglia più bassa che raggiunge l'accuratezza dell'LLM da solo (o -2 punti), scelta con *2-fold cross-fitting* (si sceglie τ su metà degli esempi e si misura sull'altra metà).

| Scenario | Cascata | Obiettivo | τ (fold 1, 2) | Inoltrate all'LLM | Accuratezza | USD / 1.000 richieste | Latenza media ms |
|---|---|---|---|---|---|---|---|
| S1 · Richieste in ingresso | Microsoft-Decision-1 → GPT-5.4 · reasoning none | parità con LLM | 0.441, 0.000 | 1% | 89.0% (LLM 87.6%) | $0.063 (LLM $1.15) | 279 (LLM 1,246) |
| S1 · Richieste in ingresso | Microsoft-Decision-1 → GPT-5.4 · reasoning none | LLM - 2 punti | 0.000, 0.000 | 0% | 89.2% (LLM 87.6%) | $0.054 (LLM $1.15) | 271 (LLM 1,246) |
| S1 · Richieste in ingresso | Microsoft-Decision-1 → GPT-5.4 · reasoning medium | parità con LLM | 0.441, 0.000 | 1% | 89.0% (LLM 88.4%) | $0.086 (LLM $2.23) | 292 (LLM 1,694) |
| S1 · Richieste in ingresso | Microsoft-Decision-1 → GPT-5.4 · reasoning medium | LLM - 2 punti | 0.000, 0.000 | 0% | 89.2% (LLM 88.4%) | $0.054 (LLM $2.23) | 271 (LLM 1,694) |
| S1 · Richieste in ingresso | Microsoft-Decision-1 → GPT-5.4 mini · reasoning none | parità con LLM | 0.000, 0.000 | 0% | 89.2% (LLM 86.0%) | $0.054 (LLM $0.639) | 271 (LLM 1,360) |
| S1 · Richieste in ingresso | Microsoft-Decision-1 → GPT-5.4 mini · reasoning none | LLM - 2 punti | 0.000, 0.000 | 0% | 89.2% (LLM 86.0%) | $0.054 (LLM $0.639) | 271 (LLM 1,360) |
| S1 · Richieste in ingresso | Microsoft-Decision-1 · media su 3 ordini → GPT-5.4 · reasoning none | parità con LLM | 0.457, 0.000 | 1% | 88.8% (LLM 87.6%) | $0.170 (LLM $1.15) | 397 (LLM 1,246) |
| S1 · Richieste in ingresso | Microsoft-Decision-1 · media su 3 ordini → GPT-5.4 · reasoning none | LLM - 2 punti | 0.000, 0.000 | 0% | 88.8% (LLM 87.6%) | $0.161 (LLM $1.15) | 388 (LLM 1,246) |
| S1 · Richieste in ingresso | Microsoft-Decision-1 · media su 3 ordini → GPT-5.4 · reasoning medium | parità con LLM | 0.457, 0.000 | 1% | 88.8% (LLM 88.4%) | $0.193 (LLM $2.23) | 410 (LLM 1,694) |
| S1 · Richieste in ingresso | Microsoft-Decision-1 · media su 3 ordini → GPT-5.4 · reasoning medium | LLM - 2 punti | 0.000, 0.000 | 0% | 88.8% (LLM 88.4%) | $0.161 (LLM $2.23) | 388 (LLM 1,694) |
| S1 · Richieste in ingresso | Microsoft-Decision-1 · media su 3 ordini → GPT-5.4 mini · reasoning none | parità con LLM | 0.000, 0.000 | 0% | 88.8% (LLM 86.0%) | $0.161 (LLM $0.639) | 388 (LLM 1,360) |
| S1 · Richieste in ingresso | Microsoft-Decision-1 · media su 3 ordini → GPT-5.4 mini · reasoning none | LLM - 2 punti | 0.000, 0.000 | 0% | 88.8% (LLM 86.0%) | $0.161 (LLM $0.639) | 388 (LLM 1,360) |
| S2 · Passo successivo workflow | Microsoft-Decision-1 → GPT-5.4 · reasoning none | parità con LLM | 0.997, 0.543 | 49% | 78.8% (LLM 79.4%) | $1.63 (LLM $3.14) | 852 (LLM 1,241) |
| S2 · Passo successivo workflow | Microsoft-Decision-1 → GPT-5.4 · reasoning none | LLM - 2 punti | 0.515, 0.000 | 2% | 77.8% (LLM 79.4%) | $0.141 (LLM $3.14) | 267 (LLM 1,241) |
| S2 · Passo successivo workflow | Microsoft-Decision-1 → GPT-5.4 · reasoning medium | parità con LLM | 0.997, 0.660 | 51% | 81.2% (LLM 82.0%) | $4.27 (LLM $7.08) | 2,812 (LLM 4,191) |
| S2 · Passo successivo workflow | Microsoft-Decision-1 → GPT-5.4 · reasoning medium | LLM - 2 punti | 0.844, 0.559 | 20% | 81.2% (LLM 82.0%) | $2.14 (LLM $7.08) | 1,594 (LLM 4,191) |
| S2 · Passo successivo workflow | Microsoft-Decision-1 → GPT-5.4 mini · reasoning none | parità con LLM | 0.000, 0.000 | 0% | 77.2% (LLM 57.8%) | $0.058 (LLM $1.03) | 238 (LLM 1,014) |
| S2 · Passo successivo workflow | Microsoft-Decision-1 → GPT-5.4 mini · reasoning none | LLM - 2 punti | 0.000, 0.000 | 0% | 77.2% (LLM 57.8%) | $0.058 (LLM $1.03) | 238 (LLM 1,014) |
| S2 · Passo successivo workflow | Microsoft-Decision-1 · media su 3 ordini → GPT-5.4 · reasoning none | parità con LLM | 0.996, 0.523 | 47% | 78.6% (LLM 79.4%) | $1.65 (LLM $3.14) | 923 (LLM 1,241) |
| S2 · Passo successivo workflow | Microsoft-Decision-1 · media su 3 ordini → GPT-5.4 · reasoning none | LLM - 2 punti | 0.376, 0.382 | 1% | 77.8% (LLM 79.4%) | $0.181 (LLM $3.14) | 344 (LLM 1,241) |
| S2 · Passo successivo workflow | Microsoft-Decision-1 · media su 3 ordini → GPT-5.4 · reasoning medium | parità con LLM | 0.996, 0.667 | 52% | 80.8% (LLM 82.0%) | $4.22 (LLM $7.08) | 2,792 (LLM 4,191) |
| S2 · Passo successivo workflow | Microsoft-Decision-1 · media su 3 ordini → GPT-5.4 · reasoning medium | LLM - 2 punti | 0.896, 0.543 | 23% | 80.4% (LLM 82.0%) | $2.41 (LLM $7.08) | 1,799 (LLM 4,191) |
| S2 · Passo successivo workflow | Microsoft-Decision-1 · media su 3 ordini → GPT-5.4 mini · reasoning none | parità con LLM | 0.000, 0.000 | 0% | 77.2% (LLM 57.8%) | $0.130 (LLM $1.03) | 330 (LLM 1,014) |
| S2 · Passo successivo workflow | Microsoft-Decision-1 · media su 3 ordini → GPT-5.4 mini · reasoning none | LLM - 2 punti | 0.000, 0.000 | 0% | 77.2% (LLM 57.8%) | $0.130 (LLM $1.03) | 330 (LLM 1,014) |
| S3 · Qualità output generato | Microsoft-Decision-1 → GPT-5.4 · reasoning none | parità con LLM | 0.000, 0.000 | 0% | 43.6% (LLM 37.6%) | $0.029 (LLM $2.04) | 220 (LLM 1,253) |
| S3 · Qualità output generato | Microsoft-Decision-1 → GPT-5.4 · reasoning none | LLM - 2 punti | 0.000, 0.000 | 0% | 43.6% (LLM 37.6%) | $0.029 (LLM $2.04) | 220 (LLM 1,253) |
| S3 · Qualità output generato | Microsoft-Decision-1 → GPT-5.4 · reasoning medium | parità con LLM | 0.000, 0.000 | 0% | 43.6% (LLM 41.8%) | $0.029 (LLM $4.74) | 220 (LLM 3,187) |
| S3 · Qualità output generato | Microsoft-Decision-1 → GPT-5.4 · reasoning medium | LLM - 2 punti | 0.000, 0.000 | 0% | 43.6% (LLM 41.8%) | $0.029 (LLM $4.74) | 220 (LLM 3,187) |
| S3 · Qualità output generato | Microsoft-Decision-1 → GPT-5.4 mini · reasoning none | parità con LLM | 0.000, 0.000 | 0% | 43.6% (LLM 31.6%) | $0.029 (LLM $0.616) | 220 (LLM 1,102) |
| S3 · Qualità output generato | Microsoft-Decision-1 → GPT-5.4 mini · reasoning none | LLM - 2 punti | 0.000, 0.000 | 0% | 43.6% (LLM 31.6%) | $0.029 (LLM $0.616) | 220 (LLM 1,102) |
| S4 · Richieste in italiano | Microsoft-Decision-1 → GPT-5.4 · reasoning none | parità con LLM | 0.000, 0.000 | 0% | 87.0% (LLM 83.4%) | $0.047 (LLM $1.15) | 238 (LLM 1,144) |
| S4 · Richieste in italiano | Microsoft-Decision-1 → GPT-5.4 · reasoning none | LLM - 2 punti | 0.000, 0.000 | 0% | 87.0% (LLM 83.4%) | $0.047 (LLM $1.15) | 238 (LLM 1,144) |
| S4 · Richieste in italiano | Microsoft-Decision-1 → GPT-5.4 · reasoning medium | parità con LLM | 0.000, 0.000 | 0% | 87.0% (LLM 83.6%) | $0.047 (LLM $2.27) | 238 (LLM 1,764) |
| S4 · Richieste in italiano | Microsoft-Decision-1 → GPT-5.4 · reasoning medium | LLM - 2 punti | 0.000, 0.000 | 0% | 87.0% (LLM 83.6%) | $0.047 (LLM $2.27) | 238 (LLM 1,764) |
| S4 · Richieste in italiano | Microsoft-Decision-1 → GPT-5.4 mini · reasoning none | parità con LLM | 0.000, 0.000 | 0% | 87.0% (LLM 81.8%) | $0.047 (LLM $0.445) | 238 (LLM 1,182) |
| S4 · Richieste in italiano | Microsoft-Decision-1 → GPT-5.4 mini · reasoning none | LLM - 2 punti | 0.000, 0.000 | 0% | 87.0% (LLM 81.8%) | $0.047 (LLM $0.445) | 238 (LLM 1,182) |
| S4 · Richieste in italiano | Microsoft-Decision-1 · media su 3 ordini → GPT-5.4 · reasoning none | parità con LLM | 0.000, 0.000 | 0% | 86.8% (LLM 83.4%) | $0.140 (LLM $1.15) | 301 (LLM 1,144) |
| S4 · Richieste in italiano | Microsoft-Decision-1 · media su 3 ordini → GPT-5.4 · reasoning none | LLM - 2 punti | 0.000, 0.000 | 0% | 86.8% (LLM 83.4%) | $0.140 (LLM $1.15) | 301 (LLM 1,144) |
| S4 · Richieste in italiano | Microsoft-Decision-1 · media su 3 ordini → GPT-5.4 · reasoning medium | parità con LLM | 0.000, 0.000 | 0% | 86.8% (LLM 83.6%) | $0.140 (LLM $2.27) | 301 (LLM 1,764) |
| S4 · Richieste in italiano | Microsoft-Decision-1 · media su 3 ordini → GPT-5.4 · reasoning medium | LLM - 2 punti | 0.000, 0.000 | 0% | 86.8% (LLM 83.6%) | $0.140 (LLM $2.27) | 301 (LLM 1,764) |
| S4 · Richieste in italiano | Microsoft-Decision-1 · media su 3 ordini → GPT-5.4 mini · reasoning none | parità con LLM | 0.000, 0.000 | 0% | 86.8% (LLM 81.8%) | $0.140 (LLM $0.445) | 301 (LLM 1,182) |
| S4 · Richieste in italiano | Microsoft-Decision-1 · media su 3 ordini → GPT-5.4 mini · reasoning none | LLM - 2 punti | 0.000, 0.000 | 0% | 86.8% (LLM 81.8%) | $0.140 (LLM $0.445) | 301 (LLM 1,182) |
| S5 · Verifica risposta (sì/no) | Microsoft-Decision-1 → GPT-5.4 · reasoning none | parità con LLM | 0.000, 0.000 | 0% | 95.8% (LLM 95.4%) | $0.010 (LLM $0.985) | 190 (LLM 1,130) |
| S5 · Verifica risposta (sì/no) | Microsoft-Decision-1 → GPT-5.4 · reasoning none | LLM - 2 punti | 0.000, 0.000 | 0% | 95.8% (LLM 95.4%) | $0.010 (LLM $0.985) | 190 (LLM 1,130) |
| S5 · Verifica risposta (sì/no) | Microsoft-Decision-1 → GPT-5.4 · reasoning medium | parità con LLM | 0.000, 0.818 | 2% | 96.4% (LLM 96.2%) | $0.067 (LLM $2.26) | 248 (LLM 2,304) |
| S5 · Verifica risposta (sì/no) | Microsoft-Decision-1 → GPT-5.4 · reasoning medium | LLM - 2 punti | 0.000, 0.000 | 0% | 95.8% (LLM 96.2%) | $0.010 (LLM $2.26) | 190 (LLM 2,304) |
| S5 · Verifica risposta (sì/no) | Microsoft-Decision-1 → GPT-5.4 mini · reasoning none | parità con LLM | 0.000, 0.000 | 0% | 95.8% (LLM 93.8%) | $0.010 (LLM $0.296) | 190 (LLM 1,133) |
| S5 · Verifica risposta (sì/no) | Microsoft-Decision-1 → GPT-5.4 mini · reasoning none | LLM - 2 punti | 0.000, 0.000 | 0% | 95.8% (LLM 93.8%) | $0.010 (LLM $0.296) | 190 (LLM 1,133) |

## Bias di posizione (ordine delle opzioni)

TypeSafe documenta che Jev tende a favorire la prima opzione di una Choice; Microsoft documenta che i punteggi di Decision-1 possono cambiare con l'ordine delle opzioni e che circa il 2% delle risposte cambia ripetendo la stessa chiamata. Negli scenari Choice gli stessi esempi sono ripetuti con le opzioni in ordine **canonico**, **inverso** e **casuale** (permutazione diversa per ogni esempio, seed fisso), più un secondo run **canonico ripetuto** che misura il rumore tra chiamate identiche: solo l'incoerenza in eccesso rispetto a quel rumore è effetto dell'ordine. Con l'ordine casuale la posizione di un'opzione è indipendente dalla sua identità: se un sistema sceglie la prima posizione più spesso di quanto vi compaia la risposta corretta, l'eccesso è un puro effetto di posizione.

<picture><source media="(prefers-color-scheme: dark)" srcset="figures/bias-dark.png"><img alt="Bias di posizione" src="figures/bias-light.png"></picture>

### S1 · Richieste in ingresso

| Sistema | Ordine | Accuratezza [IC 95%] | Δ vs canonico (McNemar) | Scelte in 1ª posizione (corrette lì) | Scelte nelle prime 8 posizioni (corrette lì) |
|---|---|---|---|---|---|
| Microsoft-Decision-1 | canonico | 89.2% [86.2–91.8] | – | 1.2% (1.2%) | 11.2% (10.2%) |
| Microsoft-Decision-1 | inverso | 89.2% [86.2–91.8] | +0.0 pt (p 1) | 1.4% (1.4%) | 10.6% (10.2%) |
| Microsoft-Decision-1 | casuale | 88.8% [85.8–91.4] | -0.4 pt (p 0.5) | 1.6% (1.6%) | 12.0% (12.0%) |
| Microsoft-Decision-1 | canonico, ripetuto | 89.4% [86.6–92.0] | +0.2 pt (p 1) | 1.2% (1.2%) | 11.2% (10.2%) |
| GPT-5.4 · reasoning none | canonico | 87.6% [84.6–90.4] | – | 1.2% (1.2%) | 11.6% (10.2%) |
| GPT-5.4 · reasoning none | inverso | 87.8% [84.8–90.6] | +0.2 pt (p 1) | 1.4% (1.4%) | 9.6% (10.2%) |
| GPT-5.4 · reasoning none | casuale | 88.2% [85.2–91.0] | +0.6 pt (p 0.55) | 1.6% (1.6%) | 12.0% (12.0%) |

| Sistema | Esempi nei 3 ordini | Stessa risposta in tutti gli ordini | Cambi tra 2 chiamate identiche (rumore) | Incoerenza oltre il rumore | Esempi che cambiano risposta | p mediana (cambiano / stabili) | Cambi con p < 0,5 | AUROC: p bassa segnala il cambio |
|---|---|---|---|---|---|---|---|---|
| Microsoft-Decision-1 | 500 | 99.4% | 0.8% | -1.0 pt | 3 | 0.52 / 0.99 | 33% | 0.98 |
| GPT-5.4 · reasoning none | 500 | 95.0% | – | – | 25 | 0.96 / 1.00 | 16% | 0.86 |

*Incoerenza oltre il rumore*: quota di esempi che cambiano risposta tra i 3 ordini meno quella attesa dal solo rumore tra chiamate identiche; è la parte attribuibile all'ordine delle opzioni. *p* è la probabilità della risposta nell'ordine canonico: se gli esempi che cambiano risposta hanno p bassa, la soglia della cascata li inoltra già all'LLM.

| Variante | Esempi | Accuratezza | Concordanza dei 3 ordini | Accuratezza se concordano / se no |
|---|---|---|---|---|
| Microsoft-Decision-1 (ordine canonico) | 500 | 89.2% | – | – |
| Microsoft-Decision-1 · media su 3 ordini | 500 | 88.8% (McNemar p 0.5) | 100.0% | 88.8% / – |

### S2 · Passo successivo workflow

| Sistema | Ordine | Accuratezza [IC 95%] | Δ vs canonico (McNemar) | Scelte in 1ª posizione (corrette lì) | Scelte nelle prime 3 posizioni (corrette lì) |
|---|---|---|---|---|---|
| Microsoft-Decision-1 | canonico | 77.2% [73.4–80.8] | – | 3.6% (3.4%) | 12.0% (10.0%) |
| Microsoft-Decision-1 | inverso | 77.2% [73.4–80.8] | +0.0 pt (p 1) | 3.6% (3.4%) | 9.6% (10.0%) |
| Microsoft-Decision-1 | casuale | 77.4% [73.8–81.0] | +0.2 pt (p 1) | 4.2% (4.0%) | 9.2% (9.8%) |
| Microsoft-Decision-1 | canonico, ripetuto | 77.2% [73.6–80.8] | +0.0 pt (p 1) | 3.6% (3.4%) | 12.0% (10.0%) |
| GPT-5.4 · reasoning none | canonico | 79.4% [75.8–82.8] | – | 4.2% (3.4%) | 13.2% (10.0%) |
| GPT-5.4 · reasoning none | inverso | 80.2% [76.6–83.8] | +0.8 pt (p 0.56) | 4.2% (3.4%) | 10.2% (10.0%) |
| GPT-5.4 · reasoning none | casuale | 80.6% [77.0–84.0] | +1.2 pt (p 0.33) | 4.6% (4.0%) | 10.2% (9.8%) |

| Sistema | Esempi nei 3 ordini | Stessa risposta in tutti gli ordini | Cambi tra 2 chiamate identiche (rumore) | Incoerenza oltre il rumore | Esempi che cambiano risposta | p mediana (cambiano / stabili) | Cambi con p < 0,5 | AUROC: p bassa segnala il cambio |
|---|---|---|---|---|---|---|---|---|
| Microsoft-Decision-1 | 500 | 97.2% | 0.6% | +1.6 pt | 14 | 0.52 / 0.96 | 29% | 0.93 |
| GPT-5.4 · reasoning none | 500 | 89.6% | – | – | 52 | 0.94 / 1.00 | 23% | 0.91 |

*Incoerenza oltre il rumore*: quota di esempi che cambiano risposta tra i 3 ordini meno quella attesa dal solo rumore tra chiamate identiche; è la parte attribuibile all'ordine delle opzioni. *p* è la probabilità della risposta nell'ordine canonico: se gli esempi che cambiano risposta hanno p bassa, la soglia della cascata li inoltra già all'LLM.

| Variante | Esempi | Accuratezza | Concordanza dei 3 ordini | Accuratezza se concordano / se no |
|---|---|---|---|---|
| Microsoft-Decision-1 (ordine canonico) | 500 | 77.2% | – | – |
| Microsoft-Decision-1 · media su 3 ordini | 500 | 77.2% (McNemar p 1) | 100.0% | 77.2% / – |

### S4 · Richieste in italiano

| Sistema | Ordine | Accuratezza [IC 95%] | Δ vs canonico (McNemar) | Scelte in 1ª posizione (corrette lì) | Scelte nelle prime 6 posizioni (corrette lì) |
|---|---|---|---|---|---|
| Microsoft-Decision-1 | canonico | 87.0% [84.2–89.8] | – | 1.6% (1.8%) | 9.4% (9.8%) |
| Microsoft-Decision-1 | inverso | 86.8% [84.0–89.6] | -0.2 pt (p 1) | 1.8% (1.8%) | 10.4% (10.4%) |
| Microsoft-Decision-1 | casuale | 86.6% [83.8–89.4] | -0.4 pt (p 0.5) | 1.8% (1.4%) | 12.2% (11.0%) |
| Microsoft-Decision-1 | canonico, ripetuto | 87.0% [84.2–89.8] | +0.0 pt (p 1) | 1.6% (1.8%) | 9.4% (9.8%) |
| GPT-5.4 · reasoning none | canonico | 83.4% [80.0–86.6] | – | 1.2% (1.8%) | 9.6% (9.8%) |
| GPT-5.4 · reasoning none | inverso | 84.4% [81.0–87.6] | +1.0 pt (p 0.3) | 1.4% (1.8%) | 10.4% (10.4%) |
| GPT-5.4 · reasoning none | casuale | 84.6% [81.2–87.8] | +1.2 pt (p 0.18) | 2.2% (1.4%) | 12.2% (11.0%) |

| Sistema | Esempi nei 3 ordini | Stessa risposta in tutti gli ordini | Cambi tra 2 chiamate identiche (rumore) | Incoerenza oltre il rumore | Esempi che cambiano risposta | p mediana (cambiano / stabili) | Cambi con p < 0,5 | AUROC: p bassa segnala il cambio |
|---|---|---|---|---|---|---|---|---|
| Microsoft-Decision-1 | 500 | 99.4% | 0.2% | +0.2 pt | 3 | 0.44 / 1.00 | 100% | 0.99 |
| GPT-5.4 · reasoning none | 500 | 91.6% | – | – | 42 | 0.94 / 1.00 | 21% | 0.92 |

*Incoerenza oltre il rumore*: quota di esempi che cambiano risposta tra i 3 ordini meno quella attesa dal solo rumore tra chiamate identiche; è la parte attribuibile all'ordine delle opzioni. *p* è la probabilità della risposta nell'ordine canonico: se gli esempi che cambiano risposta hanno p bassa, la soglia della cascata li inoltra già all'LLM.

| Variante | Esempi | Accuratezza | Concordanza dei 3 ordini | Accuratezza se concordano / se no |
|---|---|---|---|---|
| Microsoft-Decision-1 (ordine canonico) | 500 | 87.0% | – | – |
| Microsoft-Decision-1 · media su 3 ordini | 500 | 86.8% (McNemar p 1) | 100.0% | 86.8% / – |

