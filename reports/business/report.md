# Risultati del benchmark · run `business`

> Generato da `jevbench report` il 2026-12-02T16:38:33+00:00 (UTC). Modelli effettivamente serviti: `gpt-5.4-2026-03-05`, `gpt-5.4-mini-2026-03-17`, `microsoft-decision-1`.
> Metodologia, limiti e interpretazione: [docs/03-metodologia.md](../../docs/03-metodologia.md) e [docs/04-risultati-e-raccomandazioni.md](../../docs/04-risultati-e-raccomandazioni.md).

## Sintesi

| Scenario | Sistema | Accuratezza [IC 95%] | Metrica secondaria | Latenza p50 (ms) | Latenza p95 (ms) | Costo / 1.000 richieste |
|---|---|---|---|---|---|---|
| BS1 · Smistamento PEC reclami | Microsoft-Decision-1 | 100.0% [100.0–100.0] | macro-F1 1.000 | 262 | 416 | $0.042 |
| BS1 · Smistamento PEC reclami | GPT-5.4 · reasoning none | 100.0% [100.0–100.0] | macro-F1 1.000 | 1,599 | 2,177 | $3.17 |
| BS1 · Smistamento PEC reclami | GPT-5.4 · reasoning medium | 100.0% [100.0–100.0] | macro-F1 1.000 | 2,621 | 4,749 | $4.62 |
| BS1 · Smistamento PEC reclami | GPT-5.4 mini · reasoning none | 98.0% [94.0–100.0] | macro-F1 0.980 | 1,262 | 1,661 | $0.968 |
| BS2 · Triage ticket IT | Microsoft-Decision-1 | 97.9% [93.8–100.0] | macro-F1 0.979 | 208 | 297 | $0.016 |
| BS2 · Triage ticket IT | GPT-5.4 · reasoning none | 100.0% [100.0–100.0] | macro-F1 1.000 | 1,367 | 2,565 | $1.60 |
| BS2 · Triage ticket IT | GPT-5.4 · reasoning medium | 100.0% [100.0–100.0] | macro-F1 1.000 | 1,395 | 2,490 | $2.26 |
| BS2 · Triage ticket IT | GPT-5.4 mini · reasoning none | 100.0% [100.0–100.0] | macro-F1 1.000 | 998 | 2,151 | $0.479 |
| BS3 · Contestazione lettura (sì/no) | Microsoft-Decision-1 | 100.0% [100.0–100.0] | macro-F1 1.000 | 172 | 235 | $0.00858 |
| BS3 · Contestazione lettura (sì/no) | GPT-5.4 · reasoning none | 100.0% [100.0–100.0] | macro-F1 1.000 | 1,060 | 1,922 | $1.00 |
| BS3 · Contestazione lettura (sì/no) | GPT-5.4 · reasoning medium | 100.0% [100.0–100.0] | macro-F1 1.000 | 1,711 | 2,625 | $1.69 |
| BS3 · Contestazione lettura (sì/no) | GPT-5.4 mini · reasoning none | 100.0% [100.0–100.0] | macro-F1 1.000 | 1,085 | 1,526 | $0.302 |
| BS4 · Urgenza reclamo (0-3) | Microsoft-Decision-1 | 97.5% [92.5–100.0] | QWK 0.990 | 185 | 290 | $0.012 |
| BS4 · Urgenza reclamo (0-3) | GPT-5.4 · reasoning none | 97.5% [92.5–100.0] | QWK 0.990 | 1,202 | 1,804 | $1.23 |
| BS4 · Urgenza reclamo (0-3) | GPT-5.4 · reasoning medium | 97.5% [92.5–100.0] | QWK 0.990 | 1,703 | 2,664 | $2.04 |
| BS4 · Urgenza reclamo (0-3) | GPT-5.4 mini · reasoning none | 97.5% [92.5–100.0] | QWK 0.990 | 1,025 | 1,377 | $0.369 |

## Qualità

<picture><source media="(prefers-color-scheme: dark)" srcset="figures/quality-dark.png"><img alt="Accuratezza per scenario" src="figures/quality-light.png"></picture>

### BS1 - Smistamento dei reclami PEC di un distributore gas

Dataset: Sintetico: 50 PEC scritte a mano sul modello di un processo reale di un distributore gas (regole semplificate e anonimizzate, nessun dato reale). Opzioni: 5.

| Sistema | n | errori API | Accuratezza | IC 95% | Macro-F1 | IC 95% |
|---|---|---|---|---|---|---|
| Microsoft-Decision-1 | 50 | 0 | 100.0% | [100.0–100.0] | 1.000 | [1.000–1.000] |
| GPT-5.4 · reasoning none | 50 | 0 | 100.0% | [100.0–100.0] | 1.000 | [1.000–1.000] |
| GPT-5.4 · reasoning medium | 50 | 0 | 100.0% | [100.0–100.0] | 1.000 | [1.000–1.000] |
| GPT-5.4 mini · reasoning none | 50 | 0 | 98.0% | [94.0–100.0] | 0.980 | [0.927–1.000] |

Test di McNemar esatto (stessi esempi):

| Confronto | Solo Microsoft-Decision-1 corretto | Solo l'altro sistema corretto | p-value |
|---|---|---|---|
| Microsoft-Decision-1 vs GPT-5.4 · reasoning none | 0 | 0 | 1 |
| Microsoft-Decision-1 vs GPT-5.4 · reasoning medium | 0 | 0 | 1 |
| Microsoft-Decision-1 vs GPT-5.4 mini · reasoning none | 1 | 0 | 1 |

### BS2 - Triage dei ticket del service desk IT

Dataset: Sintetico: 48 messaggi scritti a mano sul modello dell'assistente IT interno di una utility (nessun dato reale). Opzioni: 6.

| Sistema | n | errori API | Accuratezza | IC 95% | Macro-F1 | IC 95% |
|---|---|---|---|---|---|---|
| Microsoft-Decision-1 | 48 | 0 | 97.9% | [93.8–100.0] | 0.979 | [0.924–1.000] |
| GPT-5.4 · reasoning none | 48 | 0 | 100.0% | [100.0–100.0] | 1.000 | [1.000–1.000] |
| GPT-5.4 · reasoning medium | 48 | 0 | 100.0% | [100.0–100.0] | 1.000 | [1.000–1.000] |
| GPT-5.4 mini · reasoning none | 48 | 0 | 100.0% | [100.0–100.0] | 1.000 | [1.000–1.000] |

Test di McNemar esatto (stessi esempi):

| Confronto | Solo Microsoft-Decision-1 corretto | Solo l'altro sistema corretto | p-value |
|---|---|---|---|
| Microsoft-Decision-1 vs GPT-5.4 · reasoning none | 0 | 1 | 1 |
| Microsoft-Decision-1 vs GPT-5.4 · reasoning medium | 0 | 1 | 1 |
| Microsoft-Decision-1 vs GPT-5.4 mini · reasoning none | 0 | 1 | 1 |

### BS3 - Il reclamo contesta una lettura del contatore?

Dataset: Sintetico: 40 reclami scritti a mano sul modello di un agente reale di gestione dei reclami (nessun dato reale). Opzioni: 2.

| Sistema | n | errori API | Accuratezza | IC 95% | Macro-F1 | IC 95% |
|---|---|---|---|---|---|---|
| Microsoft-Decision-1 | 40 | 0 | 100.0% | [100.0–100.0] | 1.000 | [1.000–1.000] |
| GPT-5.4 · reasoning none | 40 | 0 | 100.0% | [100.0–100.0] | 1.000 | [1.000–1.000] |
| GPT-5.4 · reasoning medium | 40 | 0 | 100.0% | [100.0–100.0] | 1.000 | [1.000–1.000] |
| GPT-5.4 mini · reasoning none | 40 | 0 | 100.0% | [100.0–100.0] | 1.000 | [1.000–1.000] |

Test di McNemar esatto (stessi esempi):

| Confronto | Solo Microsoft-Decision-1 corretto | Solo l'altro sistema corretto | p-value |
|---|---|---|---|
| Microsoft-Decision-1 vs GPT-5.4 · reasoning none | 0 | 0 | 1 |
| Microsoft-Decision-1 vs GPT-5.4 · reasoning medium | 0 | 0 | 1 |
| Microsoft-Decision-1 vs GPT-5.4 mini · reasoning none | 0 | 0 | 1 |

### BS4 - Urgenza di un reclamo in arrivo

Dataset: Sintetico: 40 reclami scritti a mano, 10 per livello, sul modello della gestione dei reclami di un distributore gas (nessun dato reale). Opzioni: 4.

| Sistema | Risposte | Esatta | Entro ±1 | MAE | QWK [IC 95%] | Spearman | Gate ≥3: accuratezza | Gate ≥3: F1 | Livello medio previsto (umano) |
|---|---|---|---|---|---|---|---|---|---|
| Microsoft-Decision-1 | 40/40 | 97.5% | 100.0% | 0.03 | 0.990 [0.965–1.000] | 0.967 | 100.0% | 1.000 | 1.48 (1.50) |
| GPT-5.4 · reasoning none | 40/40 | 97.5% | 100.0% | 0.03 | 0.990 [0.964–1.000] | 0.998 | 100.0% | 1.000 | 1.52 (1.50) |
| GPT-5.4 · reasoning medium | 40/40 | 97.5% | 100.0% | 0.03 | 0.990 [0.963–1.000] | 0.990 | 100.0% | 1.000 | 1.52 (1.50) |
| GPT-5.4 mini · reasoning none | 40/40 | 97.5% | 100.0% | 0.03 | 0.990 [0.965–1.000] | 0.976 | 100.0% | 1.000 | 1.48 (1.50) |

*Esatta* conta le richieste fallite come errori; le altre metriche sono calcolate sulle richieste con risposta. Spearman usa il punteggio atteso (media pesata dei livelli) quando disponibile. *Gate ≥3*: decisione binaria sul livello ≥ 3 (S3: risposta accettabile, helpfulness ≥ 3; BS4: emergenza da passare al pronto intervento).

Test di McNemar esatto (stessi esempi):

| Confronto | Solo Microsoft-Decision-1 corretto | Solo l'altro sistema corretto | p-value |
|---|---|---|---|
| Microsoft-Decision-1 vs GPT-5.4 · reasoning none | 1 | 1 | 1 |
| Microsoft-Decision-1 vs GPT-5.4 · reasoning medium | 1 | 1 | 1 |
| Microsoft-Decision-1 vs GPT-5.4 mini · reasoning none | 0 | 0 | 1 |

## Latenza

<picture><source media="(prefers-color-scheme: dark)" srcset="figures/latency-dark.png"><img alt="Distribuzione della latenza" src="figures/latency-light.png"></picture>

| Scenario | Sistema | Media | p50 | p90 | p95 | p99 | Server p50 |
|---|---|---|---|---|---|---|---|
| BS1 · Smistamento PEC reclami | Microsoft-Decision-1 | 281 | 262 | 410 | 416 | 422 | – |
| BS1 · Smistamento PEC reclami | GPT-5.4 · reasoning none | 1,797 | 1,599 | 2,024 | 2,177 | 7,152 | – |
| BS1 · Smistamento PEC reclami | GPT-5.4 · reasoning medium | 2,921 | 2,621 | 3,512 | 4,749 | 9,729 | – |
| BS1 · Smistamento PEC reclami | GPT-5.4 mini · reasoning none | 1,252 | 1,262 | 1,501 | 1,661 | 2,328 | – |
| BS2 · Triage ticket IT | Microsoft-Decision-1 | 217 | 208 | 275 | 297 | 315 | – |
| BS2 · Triage ticket IT | GPT-5.4 · reasoning none | 1,457 | 1,367 | 1,908 | 2,565 | 3,237 | – |
| BS2 · Triage ticket IT | GPT-5.4 · reasoning medium | 1,610 | 1,395 | 1,942 | 2,490 | 5,313 | – |
| BS2 · Triage ticket IT | GPT-5.4 mini · reasoning none | 1,314 | 998 | 1,416 | 2,151 | 7,800 | – |
| BS3 · Contestazione lettura (sì/no) | Microsoft-Decision-1 | 184 | 172 | 224 | 235 | 304 | – |
| BS3 · Contestazione lettura (sì/no) | GPT-5.4 · reasoning none | 1,315 | 1,060 | 1,583 | 1,922 | 5,210 | – |
| BS3 · Contestazione lettura (sì/no) | GPT-5.4 · reasoning medium | 1,854 | 1,711 | 2,514 | 2,625 | 2,847 | – |
| BS3 · Contestazione lettura (sì/no) | GPT-5.4 mini · reasoning none | 1,134 | 1,085 | 1,482 | 1,526 | 1,847 | – |
| BS4 · Urgenza reclamo (0-3) | Microsoft-Decision-1 | 200 | 185 | 231 | 290 | 313 | – |
| BS4 · Urgenza reclamo (0-3) | GPT-5.4 · reasoning none | 1,301 | 1,202 | 1,597 | 1,804 | 2,863 | – |
| BS4 · Urgenza reclamo (0-3) | GPT-5.4 · reasoning medium | 1,816 | 1,703 | 2,630 | 2,664 | 2,910 | – |
| BS4 · Urgenza reclamo (0-3) | GPT-5.4 mini · reasoning none | 1,030 | 1,025 | 1,276 | 1,377 | 1,525 | – |

Latenze in millisecondi, misurate lato client sul tentativo andato a buon fine (connessioni già aperte da una richiesta di warm-up). *Server p50* è il tempo di elaborazione dichiarato dal gateway TypeSafe (`x-envoy-upstream-service-time`); Azure non espone un equivalente.

## Costo

| Scenario | Sistema | USD / 1.000 richieste | Token input medi | Input in cache | Token output medi | di cui reasoning | Costo del run |
|---|---|---|---|---|---|---|---|
| BS1 · Smistamento PEC reclami | Microsoft-Decision-1 | $0.042 | 997 | 0% | 1 | 0 | $0.00209 |
| BS1 · Smistamento PEC reclami | GPT-5.4 · reasoning none | $3.17 | 1,150 | 2% | 23 | 0 | $0.159 |
| BS1 · Smistamento PEC reclami | GPT-5.4 · reasoning medium | $4.62 | 1,150 | 2% | 120 | 95 | $0.231 |
| BS1 · Smistamento PEC reclami | GPT-5.4 mini · reasoning none | $0.968 | 1,150 | 0% | 24 | 0 | $0.048 |
| BS2 · Triage ticket IT | Microsoft-Decision-1 | $0.016 | 387 | 0% | 1 | 0 | $0.00078 |
| BS2 · Triage ticket IT | GPT-5.4 · reasoning none | $1.60 | 506 | 0% | 22 | 0 | $0.077 |
| BS2 · Triage ticket IT | GPT-5.4 · reasoning medium | $2.26 | 506 | 0% | 66 | 42 | $0.109 |
| BS2 · Triage ticket IT | GPT-5.4 mini · reasoning none | $0.479 | 506 | 0% | 22 | 0 | $0.023 |
| BS3 · Contestazione lettura (sì/no) | Microsoft-Decision-1 | $0.00858 | 204 | 0% | 1 | 0 | $0.00034 |
| BS3 · Contestazione lettura (sì/no) | GPT-5.4 · reasoning none | $1.00 | 294 | 0% | 18 | 0 | $0.040 |
| BS3 · Contestazione lettura (sì/no) | GPT-5.4 · reasoning medium | $1.69 | 294 | 0% | 63 | 43 | $0.067 |
| BS3 · Contestazione lettura (sì/no) | GPT-5.4 mini · reasoning none | $0.302 | 294 | 0% | 18 | 0 | $0.012 |
| BS4 · Urgenza reclamo (0-3) | Microsoft-Decision-1 | $0.012 | 277 | 0% | 1 | 0 | $0.00046 |
| BS4 · Urgenza reclamo (0-3) | GPT-5.4 · reasoning none | $1.23 | 384 | 0% | 18 | 0 | $0.049 |
| BS4 · Urgenza reclamo (0-3) | GPT-5.4 · reasoning medium | $2.04 | 384 | 0% | 72 | 52 | $0.082 |
| BS4 · Urgenza reclamo (0-3) | GPT-5.4 mini · reasoning none | $0.369 | 384 | 0% | 18 | 0 | $0.015 |

Prezzi applicati: Microsoft-Decision-1 0.042 $/M token input, output gratuito ([fonte](https://techcommunity.microsoft.com/blog/azure-ai-foundry-blog/introducing-microsoft-decision-1-in-microsoft-foundry-for-decision-and-classific/4562742)); Jev 0.042 $/M token input, output gratuito ([fonte](https://docs.typesafe.ai/models.md)); GPT-5.4 2.5 $/M input, 0.25 $/M input in cache, 15.0 $/M output ([fonte](https://techcommunity.microsoft.com/blog/azure-ai-foundry-blog/introducing-gpt-5-4-in-microsoft-foundry/4499785)); GPT-5.4 mini 0.75 $/M input, 0.075 $/M in cache, 4.5 $/M output ([fonte](https://www.azurespeed.com/AzureAiModelPricing/Models/openai-gpt-5-4-mini)). I token dei modelli di decisione e di GPT-5.4 sono contati da tokenizer diversi.

## Calibrazione e confidenza

<picture><source media="(prefers-color-scheme: dark)" srcset="figures/calibration-dark.png"><img alt="Calibrazione" src="figures/calibration-light.png"></picture>

<picture><source media="(prefers-color-scheme: dark)" srcset="figures/selective-dark.png"><img alt="Accuratezza vs copertura" src="figures/selective-light.png"></picture>

| Scenario | Sistema | ECE ↓ | Brier ↓ | AUROC giusto/sbagliato ↑ | Risposte con p ≥ 0,99 |
|---|---|---|---|---|---|
| BS1 · Smistamento PEC reclami | Microsoft-Decision-1 | 0.022 | 0.002 | – | 60% |
| BS1 · Smistamento PEC reclami | GPT-5.4 · reasoning none | 0.000 | 0.000 | – | 100% |
| BS1 · Smistamento PEC reclami | GPT-5.4 mini · reasoning none | 0.073 | 0.050 | 0.918 | 72% |
| BS2 · Triage ticket IT | Microsoft-Decision-1 | 0.029 | 0.014 | 0.979 | 88% |
| BS2 · Triage ticket IT | GPT-5.4 · reasoning none | 0.000 | 0.000 | – | 100% |
| BS2 · Triage ticket IT | GPT-5.4 mini · reasoning none | 0.001 | 0.000 | – | 98% |
| BS3 · Contestazione lettura (sì/no) | Microsoft-Decision-1 | 0.001 | 0.000 | – | 100% |
| BS3 · Contestazione lettura (sì/no) | GPT-5.4 · reasoning none | 0.000 | 0.000 | – | 100% |
| BS3 · Contestazione lettura (sì/no) | GPT-5.4 mini · reasoning none | 0.000 | 0.000 | – | 100% |
| BS4 · Urgenza reclamo (0-3) | Microsoft-Decision-1 | 0.013 | 0.022 | 0.974 | 72% |
| BS4 · Urgenza reclamo (0-3) | GPT-5.4 · reasoning none | 0.018 | 0.013 | 1.000 | 98% |
| BS4 · Urgenza reclamo (0-3) | GPT-5.4 mini · reasoning none | 0.013 | 0.004 | 1.000 | 95% |

La probabilità usata è quella assegnata alla risposta scelta: per i modelli di decisione la `probabilities[choice]`, per GPT-5.4 senza reasoning la probabilità della sequenza di token della label (logprobs). Con reasoning attivo l'API non restituisce logprobs.

## Combinazione: cascata Microsoft-Decision-1 → LLM

<picture><source media="(prefers-color-scheme: dark)" srcset="figures/tradeoff-dark.png"><img alt="Accuratezza vs costo" src="figures/tradeoff-light.png"></picture>

Microsoft-Decision-1 risponde a tutte le richieste; quelle con probabilità della risposta (scenari Choice e sì/no) o confidenza (scenari Score) sotto la soglia τ vengono inoltrate all'LLM. Per la variante *media su 3 ordini* viene inoltrata anche ogni richiesta su cui i tre ordini delle opzioni non concordano. Il punto operativo è la soglia più bassa che raggiunge l'accuratezza dell'LLM da solo (o -2 punti), scelta con *2-fold cross-fitting* (si sceglie τ su metà degli esempi e si misura sull'altra metà).

| Scenario | Cascata | Obiettivo | τ (fold 1, 2) | Inoltrate all'LLM | Accuratezza | USD / 1.000 richieste | Latenza media ms |
|---|---|---|---|---|---|---|---|
| BS1 · Smistamento PEC reclami | Microsoft-Decision-1 → GPT-5.4 · reasoning none | parità con LLM | 0.000, 0.000 | 0% | 100.0% (LLM 100.0%) | $0.042 (LLM $3.17) | 281 (LLM 1,797) |
| BS1 · Smistamento PEC reclami | Microsoft-Decision-1 → GPT-5.4 · reasoning none | LLM - 2 punti | 0.000, 0.000 | 0% | 100.0% (LLM 100.0%) | $0.042 (LLM $3.17) | 281 (LLM 1,797) |
| BS1 · Smistamento PEC reclami | Microsoft-Decision-1 → GPT-5.4 · reasoning medium | parità con LLM | 0.000, 0.000 | 0% | 100.0% (LLM 100.0%) | $0.042 (LLM $4.62) | 281 (LLM 2,921) |
| BS1 · Smistamento PEC reclami | Microsoft-Decision-1 → GPT-5.4 · reasoning medium | LLM - 2 punti | 0.000, 0.000 | 0% | 100.0% (LLM 100.0%) | $0.042 (LLM $4.62) | 281 (LLM 2,921) |
| BS1 · Smistamento PEC reclami | Microsoft-Decision-1 → GPT-5.4 mini · reasoning none | parità con LLM | 0.000, 0.000 | 0% | 100.0% (LLM 98.0%) | $0.042 (LLM $0.968) | 281 (LLM 1,252) |
| BS1 · Smistamento PEC reclami | Microsoft-Decision-1 → GPT-5.4 mini · reasoning none | LLM - 2 punti | 0.000, 0.000 | 0% | 100.0% (LLM 98.0%) | $0.042 (LLM $0.968) | 281 (LLM 1,252) |
| BS2 · Triage ticket IT | Microsoft-Decision-1 → GPT-5.4 · reasoning none | parità con LLM | 0.893, 0.000 | 0% | 97.9% (LLM 100.0%) | $0.016 (LLM $1.60) | 217 (LLM 1,457) |
| BS2 · Triage ticket IT | Microsoft-Decision-1 → GPT-5.4 · reasoning none | LLM - 2 punti | 0.893, 0.000 | 0% | 97.9% (LLM 100.0%) | $0.016 (LLM $1.60) | 217 (LLM 1,457) |
| BS2 · Triage ticket IT | Microsoft-Decision-1 → GPT-5.4 · reasoning medium | parità con LLM | 0.893, 0.000 | 0% | 97.9% (LLM 100.0%) | $0.016 (LLM $2.26) | 217 (LLM 1,610) |
| BS2 · Triage ticket IT | Microsoft-Decision-1 → GPT-5.4 · reasoning medium | LLM - 2 punti | 0.893, 0.000 | 0% | 97.9% (LLM 100.0%) | $0.016 (LLM $2.26) | 217 (LLM 1,610) |
| BS2 · Triage ticket IT | Microsoft-Decision-1 → GPT-5.4 mini · reasoning none | parità con LLM | 0.893, 0.000 | 0% | 97.9% (LLM 100.0%) | $0.016 (LLM $0.479) | 217 (LLM 1,314) |
| BS2 · Triage ticket IT | Microsoft-Decision-1 → GPT-5.4 mini · reasoning none | LLM - 2 punti | 0.893, 0.000 | 0% | 97.9% (LLM 100.0%) | $0.016 (LLM $0.479) | 217 (LLM 1,314) |
| BS3 · Contestazione lettura (sì/no) | Microsoft-Decision-1 → GPT-5.4 · reasoning none | parità con LLM | 0.000, 0.000 | 0% | 100.0% (LLM 100.0%) | $0.00858 (LLM $1.00) | 184 (LLM 1,315) |
| BS3 · Contestazione lettura (sì/no) | Microsoft-Decision-1 → GPT-5.4 · reasoning none | LLM - 2 punti | 0.000, 0.000 | 0% | 100.0% (LLM 100.0%) | $0.00858 (LLM $1.00) | 184 (LLM 1,315) |
| BS3 · Contestazione lettura (sì/no) | Microsoft-Decision-1 → GPT-5.4 · reasoning medium | parità con LLM | 0.000, 0.000 | 0% | 100.0% (LLM 100.0%) | $0.00858 (LLM $1.69) | 184 (LLM 1,854) |
| BS3 · Contestazione lettura (sì/no) | Microsoft-Decision-1 → GPT-5.4 · reasoning medium | LLM - 2 punti | 0.000, 0.000 | 0% | 100.0% (LLM 100.0%) | $0.00858 (LLM $1.69) | 184 (LLM 1,854) |
| BS3 · Contestazione lettura (sì/no) | Microsoft-Decision-1 → GPT-5.4 mini · reasoning none | parità con LLM | 0.000, 0.000 | 0% | 100.0% (LLM 100.0%) | $0.00858 (LLM $0.302) | 184 (LLM 1,134) |
| BS3 · Contestazione lettura (sì/no) | Microsoft-Decision-1 → GPT-5.4 mini · reasoning none | LLM - 2 punti | 0.000, 0.000 | 0% | 100.0% (LLM 100.0%) | $0.00858 (LLM $0.302) | 184 (LLM 1,134) |
| BS4 · Urgenza reclamo (0-3) | Microsoft-Decision-1 → GPT-5.4 · reasoning none | parità con LLM | 0.000, 0.906 | 2% | 97.5% (LLM 97.5%) | $0.042 (LLM $1.23) | 247 (LLM 1,301) |
| BS4 · Urgenza reclamo (0-3) | Microsoft-Decision-1 → GPT-5.4 · reasoning none | LLM - 2 punti | 0.000, 0.906 | 2% | 97.5% (LLM 97.5%) | $0.042 (LLM $1.23) | 247 (LLM 1,301) |
| BS4 · Urgenza reclamo (0-3) | Microsoft-Decision-1 → GPT-5.4 · reasoning medium | parità con LLM | 0.000, 0.906 | 2% | 97.5% (LLM 97.5%) | $0.061 (LLM $2.04) | 238 (LLM 1,816) |
| BS4 · Urgenza reclamo (0-3) | Microsoft-Decision-1 → GPT-5.4 · reasoning medium | LLM - 2 punti | 0.000, 0.906 | 2% | 97.5% (LLM 97.5%) | $0.061 (LLM $2.04) | 238 (LLM 1,816) |
| BS4 · Urgenza reclamo (0-3) | Microsoft-Decision-1 → GPT-5.4 mini · reasoning none | parità con LLM | 0.000, 0.000 | 0% | 97.5% (LLM 97.5%) | $0.012 (LLM $0.369) | 200 (LLM 1,030) |
| BS4 · Urgenza reclamo (0-3) | Microsoft-Decision-1 → GPT-5.4 mini · reasoning none | LLM - 2 punti | 0.000, 0.000 | 0% | 97.5% (LLM 97.5%) | $0.012 (LLM $0.369) | 200 (LLM 1,030) |

