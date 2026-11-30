# 01b · Microsoft-Decision-1 su Microsoft Foundry

> Stato delle informazioni: 30 novembre 2026. Fonte principale: la pagina ufficiale Microsoft Learn
> [Deploy and use Microsoft-Decision-1.1 in Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/foundry-models/how-to/use-foundry-models-microsoft-decision)
> (aggiornata il 17/11/2026), più i blog Microsoft citati in fondo. I punti marcati
> **da verificare** non sono documentati in modo esplicito e vanno confermati con
> `jevbench check --systems msdecision`.

## In breve

Microsoft-Decision-1 è il **modello di decisione** di Microsoft nel catalogo Foundry, disponibile come
modello *Direct from Azure*. Come Jev non genera testo: riceve uno **stato** e una o più **domande
tipizzate** e restituisce una distribuzione di probabilità sulle opzioni. È un post-training di
Qwen3.5-9B, ottimizzato per decisioni in un solo passaggio (classificazione, routing, scelta tra
opzioni predefinite, giudizio di qualità).

| Aspetto | Valore |
|---|---|
| Endpoint | `POST https://<risorsa>.services.ai.azure.com/providers/microsoft/v1/systemone` (endpoint della **risorsa**, non del progetto; nessun `api-version`) |
| Autenticazione | header `api-key: <chiave>` (dalla pagina del deployment), oppure Entra ID con `Authorization: Bearer <token>` (scope `https://cognitiveservices.azure.com/.default`) |
| Modello nel body | `"model": "<nome del deployment>"`; la risposta riporta in `model` il modello effettivo, es. `microsoft-decision-1.1` |
| Tipi di domanda | `choice`, `score`, `noul` (come Jev) |
| Prezzo | **$0,042 per milione di token di input**, output gratuito (Data Zone US/EU) |
| Contesto | 32.768 token: input e ogni singola domanda devono starci; oltre, errore `context_window_exceeded` |
| Deployment | GlobalStandard e DataZoneStandard (regioni selezionate) |
| Throughput | **ogni unità di capacità consente 1 richiesta e 1.000 token al minuto**; oltre si ricevono `429` |
| Errori | 400 domanda non valida · 401 credenziali · 403 accesso al deployment · 404 rotta errata · 422 deployment o domanda non supportati · 429 rate limit |

## Formato della richiesta

È lo stesso formato del System One API di TypeSafe: per questo il benchmark usa una sola logica comune
([`systems/decision.py`](../src/jev_benchmark/systems/decision.py)) e cambia solo il trasporto.

```json
{
  "model": "Microsoft-Decision-1",
  "state": {"richiesta_utente": "svegliami domani alle sette"},
  "questions": {
    "intent": {
      "type": "choice",
      "instructions": "Quale intent descrive meglio ciò che l'utente vuole?",
      "criteria": {"alarm_set": "Vuole impostare una sveglia…", "alarm_query": "Chiede quali sveglie…"}
    }
  }
}
```

- `choice`: `criteria` è una mappa `opzione → descrizione`, e la risposta restituisce la chiave scelta;
- `score`: `criteria` è una lista di livelli dal più basso al più alto, e la risposta restituisce un
  punteggio pesato, le probabilità per livello e una confidenza;
- `noul`: sì/no, `criteria` opzionale con chiavi `true`/`false`, e la risposta restituisce la probabilità
  del sì;
- gli id delle domande (`intent`) non sono visti dal modello: servono solo a ritrovare le risposte.

## Formato della risposta

Documentati: `model`, l'oggetto `answers` con le risposte indicizzate per id della domanda,
`answers.<id>.type` e `answers.<id>.choice` per le Choice, `answers.<id>.noul` per le Noul, e la
presenza dell'uso dei token.

**Da verificare:** i nomi esatti dei campi della distribuzione (`probabilities`), della confidenza
e dell'uso dei token (`input_tokens` o `prompt_tokens`). Il client del PoC
([`systems/msdecision.py`](../src/jev_benchmark/systems/msdecision.py)) accetta i nomi di TypeSafe e le
alternative più comuni. Se la risposta non contiene una distribuzione o l'uso dei token di input,
**fallisce in modo esplicito** invece di produrre probabilità o costi inventati.

## Uso nel benchmark

```bash
# .env
DECISION_MODEL=msdecision
MS_DECISION_ENDPOINT=https://<risorsa>.services.ai.azure.com   # il suffisso /models viene rimosso
MS_DECISION_API_KEY=<chiave del deployment>
MS_DECISION_DEPLOYMENT=Microsoft-Decision-1                    # nome in Foundry > Deployments
```

```bash
poetry run jevbench check --systems msdecision      # 1 richiesta: rotta, chiave, deployment, campi
poetry run jevbench estimate --ms-capacity 50        # costo e tempo minimo per la capacità del deployment
poetry run jevbench run --systems main --concurrency 4
```

Sistemi disponibili: `msdecision`, `msdecision-perm` (media su 3 ordini nella stessa richiesta) e le
varianti `msdecision@reversed`, `@shuffled`, `@repeat` per il bias di posizione.

## Capacità e tempi: il vincolo pratico

Con 1 richiesta e 1.000 token al minuto per unità, il tempo minimo di un run dipende dalla capacità
assegnata al deployment, non dal codice. Per le circa 8.000 richieste della v2 del benchmark (circa
1.400 token ciascuna):

| Capacità del deployment | Tempo minimo |
|---|---|
| 10 unità | ~24 ore |
| 50 unità | ~4,8 ore |
| 300 unità | ~48 minuti |

Il runner ritenta i `429` rispettando l'header `retry-after` del server, quindi un run lento non va
perso. Conviene comunque aumentare la quota del deployment per la durata del benchmark e ridurre
`--concurrency`. In produzione lo stesso calcolo dimensiona la capacità necessaria per il volume di
decisioni previsto.

## Limiti e avvertenze

- **Ordine e formulazione delle opzioni:** Microsoft scrive che i punteggi "can change based on how you
  phrase or order questions and options" e raccomanda di randomizzare l'ordine e testare. È esattamente
  ciò che misura il test del bias di posizione del benchmark.
- **Variabilità tra chiamate identiche:** Microsoft riporta che circa 2 verdetti su 100 cambiano
  ripetendo la stessa chiamata. Per questo il benchmark include un run `@repeat`, che separa il rumore
  dall'effetto dell'ordine.
- **Lingua:** secondo la model card riportata da fonti terze il modello è ottimizzato per l'inglese e
  può rendere meno in altre lingue. Lo scenario italiano S4 misura proprio questo.
- **Calibrazione:** Microsoft invita a validare la calibrazione e le soglie sui propri dati.
- **Immagini:** la pagina Learn le indica come supportate (oggetto `assets`), mentre altre fonti
  dicono il contrario. Il benchmark non le usa.

## Microsoft-Decision-1 e Jev a confronto

| | Microsoft-Decision-1 | Jev (TypeSafe) |
|---|---|---|
| Formato domande | `choice` / `score` / `noul` | identico |
| Rotta | `/providers/microsoft/v1/systemone` sulla risorsa Foundry | `https://api.typesafe.ai/v1/systemone` |
| Autenticazione | `api-key` o Entra ID | `Authorization: Bearer` |
| Prezzo | $0,042/M input, output gratuito | identico |
| Dove passano i dati | **dentro il tenant Azure**, deployment in Data Zone EU disponibile | API esterna (Cloudflare), da valutare per DPA e residenza |
| Contratto e fatturazione | quello Azure esistente | account TypeSafe separato, in *early access* |
| Limiti | capacità del deployment (1 richiesta e 1.000 token/min per unità) | rate limit per organizzazione |

## Fonti

- [Microsoft Learn: Deploy and use Microsoft-Decision-1.1 in Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/foundry-models/how-to/use-foundry-models-microsoft-decision)
- [Introducing Microsoft-Decision-1 in Microsoft Foundry for decision and classification workloads](https://techcommunity.microsoft.com/blog/azure-ai-foundry-blog/introducing-microsoft-decision-1-in-microsoft-foundry-for-decision-and-classific/4562742)
- [Not Every Decision Needs an LLM: Getting Started with Microsoft-Decision-1](https://techcommunity.microsoft.com/blog/educatordeveloperblog/not-every-decision-needs-an-llm-getting-started-with-microsoft-decision-1/4563468)
- [Microsoft-Decision-1 as a judge in Foundry Evaluations](https://techcommunity.microsoft.com/blog/azure-ai-foundry-blog/microsoft-decision-1-as-a-judge-in-foundry-evaluations/4572676) (capacità e prezzi)
- [systemonemodels.org: Microsoft-Decision-1](https://systemonemodels.org/models/microsoft-decision-1/) (fonte terza, lingua)
