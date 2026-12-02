"""BS3 - Is this complaint a dispute of a specific meter reading? (synthetic data, yes/no)

Modelled on the first step of a real complaint-handling agent of a gas distributor: before working a
complaint automatically, the agent decides whether it disputes ONE reading recorded by the distributor
(a value or a date the writer considers wrong, whatever the kind of reading: estimated, remote, switching,
change of tenant, self-reading) or something else. It is a yes/no gate, asked with the native yes/no
primitive of the decision models (`Noul`): the model returns P(yes).

The traps are the ones the real prompt warns about: high bills or high consumption in general without a
specific reading, requests for a technical check of the meter, a change of tenant still in progress,
self-readings mentioned without disputing anything. The 40 complaints are synthetic (20 per option).
"""

from __future__ import annotations

import random

from jev_benchmark.tasks.base import Example, Task, TaskKind

# Yes first: the two answers of the Noul ("true", "false").
ANSWERS: dict[str, str] = {
    "si": (
        "Chi scrive indica come errato un valore o una data di lettura specifica registrata dal "
        "distributore (stimata, telelettura, ordinaria, di switching, di voltura, autolettura), anche "
        "con parole non tecniche."
    ),
    "no": (
        "Il reclamo riguarda altro, per esempio importi o tariffe senza contestare una lettura, "
        "consumi alti in generale, richiesta di verifica tecnica del contatore, voltura o allacciamento "
        "in corso, guasti, appuntamenti, informazioni."
    ),
}

TASK = Task(
    name="meter_reading_dispute",
    title="BS3 - Il reclamo contesta una lettura del contatore?",
    kind=TaskKind.BINARY,
    instructions=(
        "È arrivato un reclamo a un distributore gas. Il reclamo contesta una specifica lettura del "
        "contatore registrata dal distributore, cioè un valore o una data di lettura che chi scrive "
        "ritiene errati?"
    ),
    labels=ANSWERS,
    dataset=(
        "Sintetico: 40 reclami scritti a mano sul modello di un agente reale di gestione dei reclami "
        "(nessun dato reale)"
    ),
)

COMPLAINTS: dict[str, list[tuple[str, str]]] = {
    "si": [
        (
            "Lettura stimata errata",
            "In bolletta c'è una lettura stimata di 4.512 mc al 31 marzo, ma oggi il mio "
            "contatore segna 4.230. La lettura è sbagliata.",
        ),
        (
            "Telelettura di gennaio",
            "Contesto la telelettura del 15 gennaio (8.903 mc): il giorno prima avevo "
            "fotografato il contatore a 8.610. Allego la foto.",
        ),
        (
            "Lettura di cambio fornitore",
            "Con il cambio di fornitore mi è stata attribuita una lettura di 12.450 mc, "
            "ma al momento del passaggio il contatore segnava 11.980.",
        ),
        (
            "Rettifica SWA PDR 00881200123987",
            "Il segnante SWA 3456 del 01/02 non corrisponde al segnante reale "
            "rilevato dal cliente (3.120). Si chiede la rettifica.",
        ),
        (
            "Lettura al subentro",
            "Al subentro nell'appartamento è stata registrata una lettura di 2.300 mc, ma il "
            "verbale di consegna delle chiavi riporta 2.105.",
        ),
        (
            "Autolettura trascritta male",
            "Ho inviato l'autolettura del 10 maggio (1.234 mc) ma in fattura compare "
            "1.534. Credo ci sia un errore di trascrizione.",
        ),
        (
            "Lettura del tecnico",
            "La lettura rilevata dal vostro tecnico il 3 marzo è 7.777, impossibile: il "
            "contatore oggi è a 6.902, vi allego la foto.",
        ),
        (
            "Lettura di cessazione",
            "La lettura di cessazione del 30 giugno è sbagliata: il contatore è stato "
            "chiuso a 5.010 e non a 5.410 come riportato.",
        ),
        (
            "Lettura iniziale più alta della finale",
            "La lettura iniziale del nuovo contratto, del 1° settembre, "
            "è più alta di quella finale del vecchio fornitore nello stesso giorno. Una delle due è sbagliata.",
        ),
        (
            "Lettura sul portale",
            "La lettura del 28 febbraio che vedo nel portale del fornitore (9.120) è più alta "
            "di quella che il contatore segna oggi (8.950). Come è possibile?",
        ),
        (
            "Contestazione lettura 12/12",
            "Contestiamo la lettura del 12/12 attribuita al PDR in oggetto: il "
            "segnante comunicato dal cliente è 1.875 contro 2.875 registrato.",
        ),
        (
            "Lettura di agosto",
            "La verifica fatta dal vostro tecnico a luglio ha rilevato 4.400 mc, mentre la "
            "lettura di agosto registrata è 5.100. Chiedo la correzione.",
        ),
        (
            "Consumo impossibile a luglio",
            "Risultano 900 mc consumati in luglio: la lettura del 31 luglio non può "
            "essere giusta, la casa era chiusa per tutto il mese.",
        ),
        (
            "Lettura di voltura",
            "La lettura di voltura del 15 maggio è 3.333, ma quel giorno il contatore segnava "
            "3.900: mi state addebitando i consumi del vecchio inquilino.",
        ),
        (
            "TAL allegata",
            "Allego la TAL del 24/01 con segnante 2.020: la lettura stimata di 2.400 usata in fattura "
            "va annullata.",
        ),
        (
            "Numeri sbagliati",
            "il numero sul contatore è 1520 ma nella bolletta di marzo avete scritto 1850, è " "sbagliato!!",
        ),
        (
            "Lettura SW1",
            "Ricevuta lettura di switching SW1 18.230 del 01/10: il segnante reale era 17.940, come da "
            "foto allegata.",
        ),
        (
            "Lettura effettiva mai fatta",
            "Risulta una lettura effettiva del 20 aprile pari a 650, ma quel giorno "
            "nessun letturista è passato e il contatore segnava 610.",
        ),
        (
            "Rettifica lettura ordinaria",
            "Si chiede la rettifica della lettura ordinaria del 05/09 (segnante "
            "44.120), incongruente con le letture precedenti e successive del PDR.",
        ),
        (
            "Telelettura con una cifra in più",
            "La telelettura di gennaio ha una cifra in più: 125.400 invece di "
            "12.540. Correggete per favore.",
        ),
    ],
    "no": [
        (
            "Bolletta troppo alta",
            "Ho ricevuto una bolletta di 600 euro, molto più alta dell'anno scorso. Chiedo "
            "spiegazioni sulle tariffe applicate.",
        ),
        (
            "Verifica del contatore",
            "Secondo me il contatore gira troppo veloce. Chiedo una verifica tecnica del " "misuratore.",
        ),
        (
            "Voltura non eseguita",
            "La voltura richiesta a febbraio non è ancora stata eseguita e continuo a "
            "ricevere bollette intestate al vecchio proprietario.",
        ),
        (
            "Preventivo allacciamento",
            "Aspetto da 40 giorni il preventivo per l'allacciamento della casa nuova.",
        ),
        (
            "Appuntamento mancato",
            "Il tecnico non si è presentato all'appuntamento di ieri per la riattivazione "
            "della fornitura.",
        ),
        (
            "Contributo non dovuto",
            "Mi è stato addebitato un contributo di riattivazione di 50 euro che non " "ritengo dovuto.",
        ),
        ("Bonus sociale", "Vorrei il bonus sociale gas, ho l'ISEE sotto la soglia: a chi devo rivolgermi?"),
        (
            "Contatore spostato",
            "Il contatore è stato spostato all'esterno senza avvisarmi e ora il vialetto è " "rovinato.",
        ),
        (
            "Come si legge il contatore",
            "Vorrei sapere come leggere il contatore elettronico per inviare " "l'autolettura ogni mese.",
        ),
        ("Consumi alti", "I consumi degli ultimi mesi mi sembrano alti in generale. Potete controllare?"),
        ("Display spento", "Il display del contatore è spento da una settimana, non si legge niente."),
        (
            "Sospensione per morosità",
            "La fornitura è stata sospesa per morosità ma ho pagato tutto: riattivate " "subito.",
        ),
        (
            "Rateizzazione",
            "Chiedo la rateizzazione dell'ultima fattura di conguaglio, l'importo è troppo alto "
            "da pagare in una volta.",
        ),
        (
            "Autolettura inviata",
            "Ho inviato l'autolettura con l'app ma non ho ricevuto nessuna conferma. È " "arrivata?",
        ),
        (
            "Cambio contatore rinviato",
            "La sostituzione del contatore prevista per il 12 è stata rinviata tre " "volte. Quando venite?",
        ),
        (
            "Addebito verifica misuratore",
            "Contestiamo l'addebito della verifica del gruppo di misura, che ha dato "
            "esito regolare: il costo non dovrebbe essere a carico del cliente.",
        ),
        ("Copia verbale", "Chiedo copia del verbale di sostituzione del contatore per la mia pratica."),
        (
            "Letturista nel cortile",
            "Il letturista è entrato nel mio cortile senza permesso lasciando il cancello " "aperto.",
        ),
        (
            "Indirizzo sbagliato",
            "La bolletta riporta un indirizzo di fornitura sbagliato: via Roma 12 invece di " "via Roma 21.",
        ),
        (
            "Tempi di riattivazione",
            "Ho chiesto la riattivazione della fornitura dopo i lavori in casa: quanto " "tempo serve?",
        ),
    ],
}


def prepare(total: int = 500, seed: int = 42) -> list[Example]:
    """All the synthetic complaints (`total` is ignored), in a fixed shuffled order."""
    rows = [(label, subject, body) for label, items in COMPLAINTS.items() for subject, body in items]
    examples = [
        Example(
            id=f"lettura-{i:02d}",
            label=label,
            state={"oggetto": subject, "testo_reclamo": body},
            meta={"split": "sintetico"},
        )
        for i, (label, subject, body) in enumerate(rows, start=1)
    ]
    random.Random(seed).shuffle(examples)
    return examples
