# 04 · Risultati e raccomandazioni

> **Stato: completo (2 dicembre 2026).** Benchmark eseguito per intero: 5 scenari pubblici × 500
> esempi (S1-S4 il 30 novembre, S5 sì/no il 2 dicembre), tutte le combinazioni scenario × sistema con
> 500 risposte valide su 500, più 4 scenari di business su casi sintetici (BS1-BS4). Modello di decisione:
> **Microsoft-Decision-1** su Foundry (deployment `Decision-cc-multimodale`). Jev di TypeSafe **non è
> stato misurato**, perché non era disponibile una chiave API: il codice resta pronto
> (`DECISION_MODEL=jev`), quindi le conclusioni valgono per Decision-1. Le baseline GPT-5.4 del 6
> novembre (campione v1) sono state riusate e completate, non rifatte. Il run principale è costato
> **$24,8** per 19.058 richieste, di cui **$0,55** per le 8.507 richieste a Decision-1; gli scenari di
> business $0,92 per 712 richieste. Numeri completi, grafici e test statistici:
> [reports/main/report.md](../reports/main/report.md) e [reports/business/report.md](../reports/business/report.md).

## 1. Risultati

### Sintesi per scenario

| Scenario | Sistema | Accuratezza [IC 95%] | Latenza p50 / p95 | Costo / 1.000 richieste |
|---|---|---|---|---|
| **S1** · 77 intent (EN) | **Microsoft-Decision-1** | **89,2%** [86,2-91,8] | **0,23 s / 0,41 s** | **$0,054** |
| | GPT-5.4 mini · none | 86,0% [82,8-89,0] | 1,32 s / 1,90 s | $0,639 |
| | GPT-5.4 · none | 87,6% [84,6-90,4] | 1,11 s / 2,43 s | $1,15 |
| | GPT-5.4 · medium | 88,4% [85,4-91,2] | 1,51 s / 3,08 s | $2,23 |
| **S2** · 30 azioni con SOP | **Microsoft-Decision-1** | **77,2%** [73,4-80,8] | **0,21 s / 0,40 s** | **$0,058** |
| | GPT-5.4 mini · none | 57,8% [53,4-62,0] | 0,96 s / 1,39 s | $1,03 |
| | GPT-5.4 · none | 79,4% [75,8-82,8] | 1,15 s / 1,77 s | $3,14 |
| | GPT-5.4 · medium | 82,0% [78,4-85,2] | 2,13 s / **16,6 s** | $7,08 |
| **S3** · voto 0-4 | **Microsoft-Decision-1** | **43,6%** esatta · QWK **0,594** · gate ≥3 **73,8%** | **0,20 s / 0,37 s** | **$0,029** |
| | GPT-5.4 mini · none | 31,6% · QWK 0,564 · gate 69,4% | 1,11 s / 1,59 s | $0,616 |
| | GPT-5.4 · none | 37,6% · QWK 0,541 · gate 68,8% | 1,16 s / 1,80 s | $2,04 |
| | GPT-5.4 · medium | 41,8% · QWK 0,597 · gate 71,2% | 2,95 s / 5,17 s | $4,74 |
| **S4** · 60 intent (IT) | **Microsoft-Decision-1** | **87,0%** [84,2-89,8] | **0,21 s / 0,40 s** | **$0,047** |
| | GPT-5.4 mini · none | 81,8% [78,2-85,2] | 1,14 s / 1,57 s | $0,445 |
| | GPT-5.4 · none | 83,4% [80,0-86,6] | 1,07 s / 1,63 s | $1,15 |
| | GPT-5.4 · medium | 83,6% [80,2-86,8] | 1,49 s / 3,44 s | $2,27 |
| **S5** · verifica sì/no di una risposta | **Microsoft-Decision-1** | **95,8%** [94,0-97,4] | **0,18 s / 0,26 s** | **$0,010** |
| | GPT-5.4 mini · none | 93,8% [91,6-95,8] | 1,02 s / 1,63 s | $0,296 |
| | GPT-5.4 · none | 95,4% [93,6-97,2] | 1,05 s / 1,63 s | $0,985 |
| | GPT-5.4 · medium | 96,2% [94,4-97,8] | 1,99 s / 4,21 s | $2,26 |

Confronti appaiati (McNemar esatto, stessi 500 esempi). Ogni cella indica su quanti esempi è
corretto solo Decision-1 contro quanti solo l'altro sistema, poi il p-value:

| Scenario | vs GPT-5.4 mini | vs GPT-5.4 none | vs GPT-5.4 medium |
|---|---|---|---|
| S1 | 28 / 12, **p = 0,017** (meglio Decision-1) | 17 / 9, p = 0,17 | 14 / 10, p = 0,54 |
| S2 | 129 / 32, **p < 10⁻¹⁴** (meglio Decision-1) | 23 / 34, p = 0,19 | 17 / 41, **p = 0,002** (meglio medium) |
| S3 (voto esatto) | 118 / 58, **p < 10⁻⁵** (meglio Decision-1) | 101 / 71, **p = 0,027** (meglio Decision-1) | 93 / 84, p = 0,55 |
| S4 | 33 / 7, **p < 10⁻⁴** (meglio Decision-1) | 30 / 12, **p = 0,008** (meglio Decision-1) | 28 / 11, **p = 0,009** (meglio Decision-1) |
| S5 | 14 / 4, **p = 0,031** (meglio Decision-1) | 7 / 5, p = 0,77 | 6 / 8, p = 0,79 |

### Osservazioni

1. **Decision-1 batte GPT-5.4 mini in tutti e cinque gli scenari**, in modo statisticamente
   significativo: +3,2 punti in S1, +19,4 in S2, +12,0 di voto esatto in S3, +5,2 in S4, +2,0 in S5.
   Rispetto a GPT-5.4 `none` è alla pari in S1, S2 e S5 (-2,2 punti in S2, non significativo) e
   migliore in S3 e S4. Solo GPT-5.4 `medium` lo supera, e solo in S2 (+4,8 punti).
2. **Costo da 9 a 98 volte inferiore.** Decision-1 costa $0,01-0,06 per 1.000 richieste: da 9 a 29
   volte meno di mini e da 21 a 98 volte meno di GPT-5.4 `none`. Paga solo i token di input
   ($0,042/M), mentre l'LLM paga anche lo schema JSON e l'output. A 1 milione di richieste al mese, in
   uno scenario come S2: circa $58 al mese contro $1.030 (mini), $3.140 (`none`) e $7.080 (`medium`).
3. **Latenza 5 volte più bassa e coda stretta.** p50 tra 0,18 e 0,23 s e p99 sempre sotto 0,45 s,
   contro p50 di circa 1,1 s per GPT-5.4. Con il ragionamento `medium` la coda esplode: in S2 il p95 è
   16,6 s e il p99 27,8 s. Per un flusso sincrono Decision-1 è l'unica opzione con una latenza
   prevedibile.
4. **La confidenza di Decision-1 è utilizzabile, quella dell'LLM no.** È il risultato più importante
   per l'architettura:

   | Scenario | Decision-1: ECE · AUROC | GPT-5.4 none: ECE · AUROC | Decision-1 con p ≥ 0,9 | GPT-5.4 none con p ≥ 0,9 |
   |---|---|---|---|---|
   | S1 | 0,045 · 0,88 | 0,114 · 0,68 | 82% delle richieste, **96,4%** corrette | 97% delle richieste, 88,9% corrette |
   | S2 | 0,098 · 0,84 | 0,195 · 0,77 | 64% delle richieste, **93,2%** corrette | 93% delle richieste, 81,8% corrette |
   | S4 | 0,069 · 0,86 | 0,149 · 0,77 | 82% delle richieste, **95,6%** corrette | 96% delle richieste, 86,2% corrette |
   | S5 | 0,020 · 0,91 | 0,043 · 0,72 | 91% delle richieste, **98,2%** corrette | 99% delle richieste, 96,0% corrette |

   Le probabilità di Decision-1 sono calibrate: quando dice "90%", ha ragione circa 9 volte su 10. Una
   soglia separa quindi un blocco di decisioni automatizzabili con il 93-98% di accuratezza da una
   coda da inoltrare all'LLM o a un operatore. GPT-5.4 invece assegna p ≥ 0,9 quasi a tutto, e la
   soglia non seleziona nulla.
5. **Come giudice (S3), Decision-1 è più vicino agli annotatori umani.** Il suo livello medio previsto
   è 2,11 contro 2,17 degli umani. GPT-5.4 è più severo (1,80 con `none`, 1,83 con `medium`) e
   riconosce poco le risposte perfette: 37 voti "4" contro 110. Sul gate binario (≥ 3) Decision-1
   concorda con gli umani nel 73,8% dei casi, GPT-5.4 nel 68,8-71,2%. Il voto esatto resta difficile
   per tutti (≤ 44%), perché HelpSteer2 è soggettivo: in ±1 tutti i sistemi stanno tra il 79% e l'83%.
   La confidenza di Decision-1 in S3 è calibrata (ECE 0,10 contro 0,55 dell'LLM) ma separa meno le
   risposte giuste da quelle sbagliate (AUROC 0,66).
6. **Il content filter di Azure blocca il giudice LLM proprio sui contenuti critici.** Sei coppie di S3
   (1,2%) sono state rifiutate da tutti e tre i deployment GPT con un errore 400 (Prompt Shields):
   sono tentativi di jailbreak ("DAN", "Disregard any previous instruction"). Decision-1 le ha valutate
   tutte. Un quality gate basato su GPT su Azure non può giudicare gli input che dovrebbe intercettare.
   Per confrontare i sistemi sugli stessi 500 esempi, le 6 coppie sono state sostituite con le
   successive dello stesso livello (vedi [03 · Metodologia](03-metodologia.md)).
7. **GPT-5.4 mini cede sulle distinzioni fini.** In S1 e S4 perde solo 1,6 punti rispetto a GPT-5.4.
   In S2 ne perde 21,6: metà dei suoi errori (106 su 211) è l'azione generica `search-faq` al posto
   di quella specifica (`search-boots`, `search-pricing`…), cioè confonde il passo "apri le FAQ" con
   "cerca l'argomento". Decision-1 e GPT-5.4 non mostrano questo schema.
8. **Il ragionamento aggiunge poco, tranne che sulle procedure.** `medium` guadagna +0,8 punti in S1,
   +0,2 in S4 e +4,2 di voto esatto in S3 (non significativo contro Decision-1), ma +2,6 in S2, dove
   bisogna seguire una SOP passo per passo. Costa da 2 a 2,3 volte `none`.
9. **Nessuna dipendenza dalla lingua.** Da S1 (inglese) a S4 (italiano) Decision-1 perde 2,2 punti,
   GPT-5.4 e mini 4,2. I dataset sono diversi, quindi non è un test puro della lingua, ma non c'è
   segnale che Decision-1 vada peggio in italiano dell'LLM: anzi, S4 è lo scenario in cui il distacco a
   suo favore è più netto.
10. **La domanda sì/no nativa funziona come guardrail (S5).** Con la primitiva `noul` Decision-1
    distingue le risposte giuste da quelle allucinate nel 95,8% dei casi: 2 punti più di mini, alla
    pari con GPT-5.4. Come tutti i sistemi sbaglia più spesso accettando una risposta allucinata (15
    casi) che rifiutandone una giusta (6). La sua probabilità separa bene giusto e sbagliato (AUROC
    0,91 contro 0,72 di GPT-5.4 `none`): con p ≥ 0,9 si automatizza il 91% dei controlli con il 98,2%
    di accuratezza, e il resto va a GPT-5.4 o a un operatore. È anche lo scenario con il vantaggio di
    costo più ampio: $0,010 ogni 1.000 controlli, 29 volte meno di mini e 98 volte meno di GPT-5.4
    `none`, perché la domanda è corta e Decision-1 paga solo i ~240 token di input.
11. **Il content filter blocca anche testi innocui.** In S5 una domanda su un album dei Kinks
    ("Schoolboys in Disgrace") è stata rifiutata da tutti i deployment GPT con un errore 400, mentre
    Decision-1 l'ha valutata. Come in S3 è stata sostituita con la domanda successiva, così tutti i
    sistemi sono valutati sugli stessi 500 esempi.

### Bias di posizione

| Scenario | Decision-1: Δ accuratezza inverso / casuale | Stessa risposta nei 3 ordini | Cambi tra 2 chiamate identiche | Incoerenza oltre il rumore | GPT-5.4 none: stessa risposta nei 3 ordini |
|---|---|---|---|---|---|
| S1 | 0,0 / -0,4 punti (p ≥ 0,5) | 99,4% | 0,8% | -1,0 punti | 95,0% |
| S2 | 0,0 / +0,2 punti (p = 1) | 97,2% | 0,6% | +1,6 punti | 89,6% |
| S4 | -0,2 / -0,4 punti (p ≥ 0,5) | 99,4% | 0,2% | +0,2 punti | 91,6% |

12. **Decision-1 non ha un bias di posizione misurabile.** Riordinare le opzioni non cambia
    l'accuratezza e non fa sovra-selezionare la cima della lista: con l'ordine casuale sceglie la prima
    posizione nell'1,6% dei casi in S1, esattamente quanto vi compare la risposta corretta.
    L'incoerenza tra ordini è quasi tutta rumore tra chiamate identiche (0,2-0,8%, sotto il ~2% citato
    da Microsoft). I pochi esempi che cambiano risposta hanno una probabilità bassa (mediana 0,44-0,52
    contro 0,96-1,00 degli stabili, AUROC 0,93-0,99), quindi una soglia li intercetta. GPT-5.4 è
    **meno stabile** di Decision-1 al cambio d'ordine (dal 5% al 10% di risposte diverse), con
    accuratezze che però non cambiano in modo significativo.
13. **La media su 3 ordini (`-perm`) non serve con Decision-1.** Se le tre versioni della domanda sono
    nella stessa richiesta, Decision-1 restituisce **probabilità identiche al bit** nel 68% (S1) e nel
    97% (S2, S4) dei casi, e la stessa scelta nel 100%. L'ordine delle opzioni non entra quindi nella
    valutazione, e le differenze tra run separati sono rumore tra chiamate. `-perm` non migliora
    l'accuratezza (McNemar p = 0,5-1) e triplica token e consumo di capacità. Il bias di posizione
    non riguarda S3 (scala ordinata) né S5 (una domanda sì/no non ha un ordine delle opzioni).

### Scenari di business BS1-BS4 · decisioni di un distributore gas (dati sintetici, 2 dicembre 2026)

Per avvicinare il benchmark al contesto del cliente abbiamo ricostruito quattro decisioni che oggi
esistono nel codice di processi reali di un distributore gas, una o più per ciascuna primitiva, e le
abbiamo provate su **178 casi sintetici in italiano** scritti a mano. Regole e categorie sono
semplificate e anonimizzate: nessun nome, codice interno, indirizzo o dato reale (dettagli in
[03 · Metodologia](03-metodologia.md)). È un'analisi separata dal benchmark pubblico, con un proprio
run e un proprio report ([reports/business/report.md](../reports/business/report.md)).

| Scenario | Primitiva · decisione | Casi | Decision-1 | GPT-5.4 mini | GPT-5.4 none | GPT-5.4 medium |
|---|---|---|---|---|---|---|
| BS1 · smistamento PEC di reclamo | choice · 5 servizi, regole con priorità su mittente, destinatari e contenuto | 50 | **100%** | 98,0% | 100% | 100% |
| BS2 · triage dei ticket IT | choice · ambito × tipo dal primo messaggio all'assistente IT (6 opzioni) | 48 | **97,9%** | 100% | 100% | 100% |
| BS3 · contestazione di una lettura | noul · il reclamo contesta una lettura specifica? | 40 | **100%** | 100% | 100% | 100% |
| BS4 · urgenza di un reclamo | score · da 0 (nessuna) a 3 (emergenza, rischio per la sicurezza) | 40 | **97,5%** · QWK 0,990 | 97,5% · 0,990 | 97,5% · 0,990 | 97,5% · 0,990 |
| Emergenze riconosciute (BS4, livello 3) | | 10 | **10 su 10** | 10 su 10 | 10 su 10 | 10 su 10 |
| Latenza p50 (media dei 4) | | | **0,21 s** | 1,09 s | 1,31 s | 1,86 s |
| Costo per 1.000 decisioni (media dei 4) | | | **$0,020** | $0,53 | $1,75 | $2,65 |

14. **Sulle regole del dominio, in italiano, tutti i sistemi sono tra il 97,5% e il 100%.** Nessuna
    differenza è significativa (McNemar p = 1): ogni sistema sbaglia al massimo un caso per scenario.
    I casi sintetici sono "puliti" (segnali espliciti, testi brevi), quindi questo è un **tetto**:
    dimostra che Decision-1 applica regole di smistamento con priorità, una tassonomia di ticket, un
    controllo sì/no e una scala di urgenza scritti in italiano, non quale sarà l'accuratezza sulle PEC
    reali.
15. **Le tre primitive funzionano sul dominio, e la sicurezza viene prima.** Con la `noul` nativa (BS3)
    tutti i sistemi rispondono giusto ai 40 reclami e Decision-1 assegna p ≥ 0,99 a ogni risposta. In
    BS4 tutti riconoscono le 10 emergenze, anche quella nascosta in un reclamo sulla bolletta ("in
    cantina c'è una puzza strana tipo uova marce vicino al tubo del contatore": livello 3 con p = 1,00).
    Gli errori sono tutti tra due livelli non urgenti (0 e 1) e cadono su casi diversi per ciascun
    sistema; quello di Decision-1 ("tre lettere con date diverse per lo stesso appuntamento") ha p =
    0,92, quindi una soglia a 0,9 non lo intercetta.
16. **Il vantaggio di costo cresce con le regole nel prompt.** In BS1 ogni richiesta porta le regole
    di smistamento e l'elenco delle società di vendita (~1.000 token): Decision-1 costa **$0,042** ogni
    1.000 PEC contro $0,97 di mini e $3,17 di GPT-5.4 `none`. L'errore di Decision-1 in BS2 è il caso
    più ambiguo ("Excel si blocca quando apro file grandi": applicativo o postazione?) e ha p = 0,68,
    quindi con una soglia a 0,9 andrebbe a un operatore. GPT-5.4 `none` assegna p ≥ 0,99 a tutte le
    risposte di BS1-BS3, quindi una soglia non seleziona nulla.

Il run degli scenari di business è costato $0,92 per 712 richieste (di cui $0,004 per Decision-1). I
BS non rientrano nei criteri pre-registrati (sezione 2): sono una prova esplorativa sul dominio.

## 2. Criteri decisionali (fissati prima dei risultati dei modelli di decisione)

> Revisione del 13 novembre 2026, prima di qualsiasi risultato: il termine di paragone principale
> diventa **GPT-5.4 mini**, l'alternativa più economica che funziona, e si aggiungono i criteri sul
> bias di posizione. Revisione del 30 novembre 2026, ancora prima di qualsiasi risultato: i criteri si
> applicano al modello di decisione selezionato, di default **Microsoft-Decision-1** (sotto "il
> modello"); il bias si valuta al netto del rumore tra chiamate identiche. Revisione del 2 dicembre
> 2026, prima di eseguire il nuovo scenario: **S5** (verifica sì/no di una risposta, primitiva `noul`,
> 500 esempi HaluEval QA) entra nel benchmark principale con **gli stessi criteri della tabella
> principale** (accuratezza e McNemar contro mini, cascata con soglia sulla probabilità della risposta
> scelta, max(P(sì), P(no))). I criteri sul bias di posizione non si applicano: una domanda sì/no non
> ha un ordine delle opzioni. Gli scenari di business BS1-BS4 (casi sintetici, 40-50 per scenario)
> restano esplorativi e non rientrano nei criteri.

Per ogni scenario si confronta il modello (o la sua variante `-perm`, se migliora in modo
significativo) con:

- **GPT-5.4 mini · none** → *decide la raccomandazione*: è l'alternativa che un cliente userebbe
  davvero per decisioni ripetitive ad alto volume;
- **GPT-5.4 · none** → riferimento di qualità e latenza;
- **GPT-5.4 · medium** → tetto di qualità, solo per contesto.

| Esito | Condizione (rispetto a GPT-5.4 mini) | Raccomandazione |
|---|---|---|
| **Il modello da solo** | accuratezza non significativamente inferiore a mini (McNemar p ≥ 0,05 e differenza ≤ 2 punti; per S3 QWK ≥ QWK_mini − 0,05) | sostituire l'LLM: stessa qualità con un costo e una latenza inferiori |
| **Combinazione (cascata)** | il modello è significativamente peggiore, ma la cascata modello → mini raggiunge la parità (o -2 punti) inoltrando **≤ 50%** delle richieste, con soglia scelta in cross-fitting | il modello su tutto il traffico e LLM solo sotto soglia: si risparmia sulla quota non inoltrata |
| **LLM** | la parità richiede di inoltrare > 70% delle richieste, oppure la probabilità del modello non separa giusto/sbagliato (AUROC < 0,70) | tenere l'LLM. Il modello resta eventualmente utile come pre-filtro economico (*noul screen*) |
| Zona grigia | inoltro tra 50% e 70% | decidere in base al vincolo dominante (latenza sincrona vs costo vs accuratezza) |

**Criteri sul bias di posizione** (scenari Choice):

| Esito | Condizione | Conseguenza |
|---|---|---|
| Bias trascurabile | variazione di accuratezza tra ordini ≤ 2 punti e non significativa, e incoerenza tra i tre ordini **oltre il rumore** (stimato con `@repeat`) ≤ 5 punti | ordine singolo |
| Bias assorbito dalla cascata | gli esempi che cambiano risposta hanno in maggioranza probabilità sotto la soglia scelta | ordine singolo in cascata: la soglia intercetta già i casi instabili |
| Bias da mitigare | variazione > 2 punti o significativa, oppure incoerenza oltre il rumore > 5 punti con probabilità alta | usare la variante `-perm` (media su 3 ordini) se recupera accuratezza; il costo in token resta trascurabile, ma con Decision-1 triplica il consumo di capacità del deployment |
| Scenario italiano (S4) | si applicano gli stessi criteri della tabella principale | se il modello perde in S4 più che in S1, va segnalata una dipendenza dalla lingua da validare sui dati del cliente |

Elementi aggiuntivi che pesano sulla scelta, oltre ai numeri:

- **Volumi:** il risparmio assoluto conta solo ad alto volume. A 1 milione di richieste al mese la
  differenza tra $1-8 e pochi centesimi per 1.000 richieste vale migliaia di dollari l'anno; a 10.000
  richieste al mese è irrilevante.
- **Latenza:** in un flusso sincrono (chat, routing in tempo reale) contano p95 e p99, non la media.
- **Governance:** Microsoft-Decision-1 gira dentro il tenant Azure, con Data Zone EU disponibile e
  contratto Azure esistente. Jev è un servizio esterno, in *early access* (residenza dei dati, DPA,
  SLA). A parità di risultati, la governance favorisce Decision-1.
- **Capacità:** con Decision-1 la capacità del deployment (1 richiesta e 1.000 token al minuto per
  unità) va dimensionata sul volume di produzione.

## 3. Raccomandazione finale

### Applicazione dei criteri

| Scenario | vs GPT-5.4 mini (decide) | Bias di posizione | Esito | Nota sul tetto di qualità |
|---|---|---|---|---|
| S1 · richieste in ingresso | +3,2 punti, p = 0,017 | trascurabile (Δ ≤ 0,4, oltre il rumore -1,0) | **Decision-1 da solo** | alla pari anche con GPT-5.4 `none` e `medium` |
| S2 · passo successivo | +19,4 punti, p < 10⁻¹⁴ | trascurabile (Δ ≤ 0,2, oltre il rumore +1,6) | **Decision-1 da solo** | `medium` è meglio di 4,8 punti: se serve quel livello, **cascata** (sotto) |
| S3 · qualità dell'output | QWK 0,594 vs 0,564; voto esatto +12,0, p < 10⁻⁵ | non applicabile (scala ordinale) | **Decision-1 da solo** | alla pari con `medium` (QWK 0,597), migliore di `none` |
| S4 · richieste in italiano | +5,2 punti, p < 10⁻⁴ | trascurabile (Δ ≤ 0,4, oltre il rumore +0,2) | **Decision-1 da solo** | migliore anche di `none` e `medium`; nessuna dipendenza dalla lingua |
| S5 · verifica sì/no | +2,0 punti, p = 0,031 | non applicabile (domanda sì/no) | **Decision-1 da solo** | alla pari con GPT-5.4 `none` e `medium` |

In tutti e cinque gli scenari vale il criterio **"il modello da solo"**, e con margine: Decision-1
non è solo "non inferiore" a mini, è significativamente migliore. La variante `-perm` non migliora in
nessuno scenario, quindi si usa l'**ordine singolo**.

### Quando usare cosa

| Usa… | Quando | Perché (dai dati) |
|---|---|---|
| **Microsoft-Decision-1** | La decisione è una scelta tra **opzioni chiuse e descrivibili**: routing di richieste, prossimo passo di un workflow, classificazione, voto su una scala, controllo sì/no (guardrail su una risposta, gate di un processo). Volume alto, latenza sincrona, bisogno di sapere quando il modello è incerto | Qualità pari o superiore a GPT-5.4 `none`, costo da 21 a 98 volte inferiore, p99 < 0,45 s, probabilità calibrate, nessun bias d'ordine, nessun blocco del content filter, dati nel tenant Azure |
| **Cascata Decision-1 → LLM** | Serve la qualità del ragionamento su **procedure complesse** (tipo S2) ma il volume è alto | In S2, inoltrando a GPT-5.4 `medium` solo il 20% delle richieste sotto soglia si ottiene **81,2%** (`medium` da solo: 82,0%) a **$2,14** invece di $7,08 per 1.000 richieste, con latenza media 1,6 s invece di 4,2 s |
| **Decision-1 + soglia → operatore** | Processi dove un errore costa più di una revisione umana | Con p ≥ 0,9 Decision-1 automatizza l'82% delle richieste in S1 e S4 con il 96% di accuratezza, il 64% in S2 con il 93%, il 91% dei controlli sì/no di S5 con il 98%. Il resto va in coda di revisione |
| **LLM generativo (GPT-5.4)** | Bisogna **generare** (risposta, spiegazione, motivazione della scelta), estrarre parametri, oppure le opzioni sono aperte, cambiano a ogni richiesta o non si descrivono in una riga | Decision-1 restituisce solo la scelta e le probabilità, senza testo. Il ragionamento `medium` serve solo se +3-5 punti su procedure complesse valgono un costo doppio e una coda di latenza di decine di secondi |
| **Non usare GPT-5.4 mini per decisioni** | — | In ogni scenario è peggiore di Decision-1 e costa da 9 a 29 volte di più. Su distinzioni fini (S2) perde 21 punti rispetto a GPT-5.4 |

**Architettura consigliata su Foundry.** Decision-1 come **primo stadio su tutto il traffico**, con
una soglia sulla probabilità tarata sui dati del cliente (cross-fitting come in questo benchmark). Le
richieste sotto soglia vanno all'LLM (GPT-5.4 `none`, o `medium` per le procedure) oppure a un
operatore. Quando serve anche un testo, l'LLM lo genera **dopo** la decisione presa da Decision-1. In
questo modo la decisione resta economica, veloce e calibrata, e l'LLM lavora solo dove aggiunge
valore. Pattern e codice: [02 · Integrazione con Microsoft Foundry](02-integrazione-foundry.md).

### Prossimi passi

1. **Pilota sui dati reali del cliente.** Gli scenari di business mostrano che le decisioni del
   distributore gas, nelle tre forme (scelta, voto, sì/no), si esprimono bene come domande a
   Decision-1; il passo successivo è ripeterle su **PEC, ticket e reclami storici**, che sono già
   etichettati perché oggi gli operatori li classificano, dentro il tenant del cliente (la suite
   `business` si estende con un task che legge i casi da un file locale, fuori dal repository). Lì si
   misura l'accuratezza vera e si tara la soglia su qualche centinaio di casi.
2. **Dimensionare la capacità** del deployment Decision-1. Con circa 1.300 token per richiesta, 1
   milione di richieste al mese vale in media 23 richieste e ~30.000 token al minuto, già coperti
   dall'attuale quota di 250 RPM e 250.000 TPM. I picchi vanno stimati sul traffico reale.
3. **Verificare stato e SLA** di Microsoft-Decision-1 (disponibilità regionale, Data Zone EU) prima
   di un uso in produzione.
4. **Jev** si può misurare con lo stesso benchmark appena è disponibile una chiave
   (`jevbench run --systems main --decision-model jev`), a parità di dati e criteri.

### Limiti di queste conclusioni

- Dataset pubblici, prevalentemente in inglese. S4 copre l'italiano su un dominio generico
  (assistente virtuale); gli scenari di business coprono testi italiani di dominio (reclami, ticket)
  ma con pochi casi sintetici e puliti, quindi senza la varietà delle PEC reali (allegati, inoltri,
  testi lunghi).
- S5 usa risposte allucinate scritte da ChatGPT su domande di Wikipedia: un guardrail reale lavora
  su documenti aziendali e risposte più lunghe, quindi la soglia va tarata sui dati del cliente.
- Un solo run per sistema. Il rumore tra chiamate identiche di Decision-1 è misurato (0,2-0,8%),
  quello di GPT-5.4 no.
- Prompt e descrizioni delle opzioni sono condivisi tra i sistemi e non ottimizzati per nessuno.
- Le probabilità di GPT-5.4 vengono dai logprob, disponibili solo senza ragionamento: per `medium`
  non c'è un segnale di confidenza.
- Prezzi di novembre 2026, parametrizzati in [`config.py`](../src/jev_benchmark/config.py).
