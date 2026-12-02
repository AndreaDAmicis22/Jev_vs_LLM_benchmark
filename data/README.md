# Dati del benchmark

I file in `benchmark/` sono campioni **stratificati** di dataset pubblici, estratti con
`jevbench prepare` (seed 42, **500 esempi per scenario**). Sono versionati per garantire la
riproducibilità: chiunque esegua il benchmark usa esattamente gli stessi esempi. I download originali
finiscono in `raw/`, escluso da git e ricreato dallo stesso comando.

| File | Scenario | Sorgente | Campione | Licenza |
|---|---|---|---|---|
| `intent_routing.jsonl` | S1: classificazione delle richieste in ingresso | [Banking77](https://github.com/PolyAI-LDN/task-specific-datasets) (PolyAI), split *test* | 500, 6-7 per ciascuno dei 77 intent | CC BY 4.0 |
| `workflow_next_step.jsonl` | S2: prossimo passo in un workflow | [ABCD v1.1](https://github.com/asappresearch/abcd) (ASAPP), split *test* | 500, 16-17 per ciascuna delle 30 azioni, al massimo un punto di decisione per conversazione | MIT |
| `output_quality.jsonl` | S3: qualità di un output generato | [HelpSteer2](https://huggingface.co/datasets/nvidia/HelpSteer2) (NVIDIA), split *validation* | 500: tutti i 78 esempi di livello 0 e i 91 utilizzabili di livello 1, 110-111 per i livelli 2-4 (6 coppie escluse dal content filter di Azure, vedi `CONTENT_FILTERED_ROWS`) | CC BY 4.0 |
| `intent_routing_it.jsonl` | S4: classificazione delle richieste in italiano | [MASSIVE 1.1](https://github.com/alexa/massive) (Amazon), locale *it-IT*, split *test* (486) + *dev* (14, solo per gli intent rari) | 500, fino a 9 per ciascuno dei 60 intent | CC BY 4.0 |
| `answer_verification.jsonl` | S5: la risposta dell'assistente è corretta? (sì/no) | [HaluEval](https://github.com/RUCAIBox/HaluEval) QA (Li et al. 2023, su HotpotQA) | 500 domande distinte con risposte di massimo 4 parole: 250 con la risposta giusta, 250 con quella allucinata | MIT |
| `gas_pec_routing.jsonl` | BS1: smistamento delle PEC di reclamo di un distributore gas | sintetico, scritto a mano ([`gas_pec_routing.py`](../src/jev_benchmark/tasks/gas_pec_routing.py)) | 50, 10 per ciascuno dei 5 servizi | come il codice |
| `it_ticket_triage.jsonl` | BS2: triage dei ticket del service desk IT | sintetico, scritto a mano ([`it_ticket_triage.py`](../src/jev_benchmark/tasks/it_ticket_triage.py)) | 48, 8 per ciascuna delle 6 opzioni | come il codice |
| `meter_reading_dispute.jsonl` | BS3: il reclamo contesta una lettura del contatore? (sì/no) | sintetico, scritto a mano ([`meter_reading_dispute.py`](../src/jev_benchmark/tasks/meter_reading_dispute.py)) | 40, 20 sì e 20 no | come il codice |
| `complaint_urgency.jsonl` | BS4: urgenza di un reclamo, da 0 a 3 (3 = emergenza) | sintetico, scritto a mano ([`complaint_urgency.py`](../src/jev_benchmark/tasks/complaint_urgency.py)) | 40, 10 per livello | come il codice |

I quattro file degli scenari di business (suite `business`) non sono campioni: contengono **tutti** i
casi definiti nel codice, in un ordine mescolato con seed fisso, e `jevbench prepare --tasks business`
li riscrive identici. Persone,
società di vendita, indirizzi e numeri sono inventati; le regole sono una versione semplificata e
anonimizzata di un processo reale (vedi [docs/03](../docs/03-metodologia.md)).

## Versioni del campione

- **v1** (6 novembre 2026): 308 / 300 / 300 esempi per S1 / S2 / S3.
- **v2** (13 novembre 2026): 500 esempi per scenario, con S4 aggiunto. Ogni campione v2 **contiene
  integralmente** il campione v1, con testo ed etichetta identici, verificato anche da
  `tests/test_tasks.py`. Per questo i risultati già misurati sulla v1 restano validi e `jevbench run`
  esegue solo gli esempi nuovi.
- **S5** (2 dicembre 2026): 500 esempi HaluEval QA, aggiunti al benchmark principale con la stessa
  dimensione degli altri scenari.

Il campionamento è bilanciato quanto la disponibilità consente: le quote sono distribuite in modo
uniforme e le classi con pochi esempi vengono prese per intero (HelpSteer2 livelli 0-1, alcuni intent
MASSIVE).

## Formato

Ogni riga è un `Example`:

```json
{"id": "banking77-test-0042", "label": "card_arrival", "state": {"customer_message": "..."}, "meta": {...}}
```

- `state`: i campi di testo che **entrambi** i sistemi ricevono. Jev li riceve come oggetto JSON,
  l'LLM come sezioni `<campo>…</campo>` nel messaggio utente.
- `label`: la risposta corretta (gold). Per S3 è il livello umano `"0"`…`"4"`.
- `meta`: informazioni di tracciabilità (split, riga o conversazione originale, attributi extra).

## Citazioni

- Casanueva et al., *Efficient Intent Detection with Dual Sentence Encoders*, NLP4ConvAI 2020 (Banking77).
- Chen et al., *Action-Based Conversations Dataset: A Corpus for Building More In-Depth Task-Oriented
  Dialogue Systems*, NAACL 2021 (ABCD).
- Wang et al., *HelpSteer2: Open-source dataset for training top-performing reward models*, 2024.
- FitzGerald et al., *MASSIVE: A 1M-Example Multilingual Natural Language Understanding Dataset with 51
  Typologically-Diverse Languages*, ACL 2023.
