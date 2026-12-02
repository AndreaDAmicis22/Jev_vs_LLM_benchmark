"""S5b - Triage of the tickets opened through an IT service-desk chatbot (synthetic data).

Modelled on the internal IT assistant of a utility company: from the employee's first message the
chatbot proposes the scope of the ticket (business application, workplace device, cross-cutting IT
service) and its type (malfunction or support request), then asks the employee to confirm. Here the two
fields are one Choice over the six combinations, with the scope definitions the assistant shows users.

The 48 messages are synthetic (8 per option), written in the informal Italian of a chat; application
names are generic or widely known products.
"""

from __future__ import annotations

import random

from jev_benchmark.tasks.base import Example, Task, TaskKind

_APP = "software o applicativo aziendale (gestionali, CRM, portali, report, app di business come SAP o Salesforce)"
_WORKPLACE = (
    "dispositivo o postazione di lavoro (PC, portatile, smartphone, tablet, monitor, periferiche, sistema "
    "operativo, programmi installati sulla postazione)"
)
_SERVICES = (
    "servizio IT trasversale (rete, Wi-Fi, VPN, account, password e accessi, posta elettronica, Teams, cloud, "
    "stampanti di rete, cartelle condivise)"
)

SCOPES: dict[str, str] = {
    "applicativo_malfunzionamento": f"Un {_APP} dà errore o non funziona come dovrebbe.",
    "applicativo_supporto": (
        f"Richiesta di informazioni, istruzioni o abilitazioni su un {_APP}, senza un guasto."
    ),
    "workplace_malfunzionamento": f"Guasto o errore di un {_WORKPLACE}.",
    "workplace_supporto": (
        f"Richiesta di informazioni, materiale o configurazione su un {_WORKPLACE}, senza un guasto."
    ),
    "servizi_it_malfunzionamento": f"Un {_SERVICES} non funziona o dà errore.",
    "servizi_it_supporto": (
        f"Richiesta di informazioni, accessi o configurazione su un {_SERVICES}, senza un guasto."
    ),
}

TASK = Task(
    name="it_ticket_triage",
    title="S5b - Triage dei ticket del service desk IT",
    kind=TaskKind.CHOICE,
    instructions=(
        "Un dipendente scrive all'assistente virtuale del service desk IT per aprire un ticket. In base al "
        "suo messaggio, qual è l'ambito del ticket e si tratta di un malfunzionamento o di una richiesta di "
        "supporto?"
    ),
    labels=SCOPES,
    dataset=(
        "Sintetico: 48 messaggi scritti a mano sul modello dell'assistente IT interno di una utility "
        "(nessun dato reale)"
    ),
)

MESSAGES: dict[str, list[str]] = {
    "applicativo_malfunzionamento": [
        "In SAP quando salvo l'ordine di lavoro va in dump con un errore di runtime e perdo tutto",
        "Salesforce non carica la scheda del cliente, resta la rotellina e poi esce 'errore imprevisto'",
        "Il portale fornitori non mi fa caricare la fattura, premo Invia e non succede niente",
        "L'app dei rapportini di intervento si chiude da sola quando allego le foto del contatore",
        "Da stamattina il gestionale degli allacciamenti calcola importi del preventivo sbagliati",
        "Il report Power BI dei consumi non si aggiorna da tre giorni, il refresh fallisce sempre",
        "In SAP l'anagrafica del PDR non si salva: dice campo obbligatorio mancante ma è compilato",
        "Il sistema di pianificazione delle squadre mostra la lista degli appuntamenti di domani vuota",
    ],
    "applicativo_supporto": [
        "Mi serve l'abilitazione al profilo di approvatore in SAP per il mio nuovo ruolo",
        "Come si esporta in Excel l'elenco delle pratiche aperte dal gestionale allacciamenti?",
        "Dove trovo il manuale del nuovo portale preventivi?",
        "Vorrei creare in Salesforce una vista con solo i casi assegnati a me, come si fa?",
        "Sono appena entrato nel team misura, chi mi abilita al sistema di gestione dei contatori?",
        "Si può avere un report Power BI con il dettaglio dei lavori per comune? A chi lo chiedo?",
        "Come delego le mie approvazioni nel portale acquisti mentre sono in ferie?",
        "Mi spiegate come annullare una pratica inserita per errore nel gestionale allacciamenti?",
    ],
    "workplace_malfunzionamento": [
        "Il portatile non si accende più, la spia di carica lampeggia arancione",
        "Il monitor esterno non viene rilevato dalla docking station da quando sono tornato in ufficio",
        "Il telefono aziendale si riavvia di continuo dopo l'ultimo aggiornamento",
        "Windows va in schermata blu ogni volta che collego le cuffie USB",
        "La tastiera del portatile scrive caratteri sbagliati, al posto della @ esce un'altra cosa",
        "Excel si blocca quando apro file grandi e devo chiuderlo dal task manager",
        "Il tablet che uso in campo non si carica, la batteria resta ferma al 5%",
        "La webcam del pc dà schermo nero in qualsiasi programma",
    ],
    "workplace_supporto": [
        "Mi servirebbe un secondo monitor per la postazione, come lo richiedo?",
        "Come installo Acrobat Pro sul portatile? Nel catalogo software non lo trovo",
        "Sto per cambiare telefono aziendale, come trasferisco contatti e foto sul nuovo?",
        "È possibile mettere Windows in inglese sul mio pc?",
        "Devo restituire il vecchio portatile, a chi lo consegno e cosa devo fare prima?",
        "Posso avere un mouse ergonomico? Ho la prescrizione del medico competente",
        "Mi è arrivato il nuovo iPhone aziendale, come lo configuro con l'app di gestione dei dispositivi?",
        "Come collego il portatile allo schermo della sala riunioni per proiettare?",
    ],
    "servizi_it_malfunzionamento": [
        "La VPN da casa si disconnette ogni cinque minuti",
        "Ho l'account bloccato dopo troppi tentativi di password sbagliata",
        "Outlook da ieri sera non riceve più mail e quelle in uscita restano in coda",
        "Il Wi-Fi aziendale al terzo piano si connette ma non c'è internet",
        "La stampante di rete del secondo piano risulta offline per tutti",
        "Non riesco ad aprire la cartella condivisa del reparto, mi dice accesso negato",
        "Teams non si collega, errore di autenticazione 0xCAA70004",
        "OneDrive non sincronizza più i file, c'è l'icona con la X rossa",
    ],
    "servizi_it_supporto": [
        "Come richiedo l'accesso VPN per lavorare da casa?",
        "Mi serve l'accesso alla casella condivisa dell'ufficio misura",
        "Come imposto la firma nelle mail con il nuovo logo aziendale?",
        "Come cambio la password prima che scada?",
        "La casella di posta è quasi piena, posso avere più spazio?",
        "Come aggiungo un collega esterno a un canale Teams?",
        "Devo creare una cartella di rete condivisa per un progetto di cinque persone, come si fa?",
        "Come configuro l'autenticazione a due fattori sul telefono nuovo?",
    ],
}


def prepare(total: int = 500, seed: int = 42) -> list[Example]:
    """All the synthetic messages (`total` is ignored), in a fixed shuffled order."""
    pairs = [(label, text) for label, texts in MESSAGES.items() for text in texts]
    examples = [
        Example(
            id=f"it-ticket-{i:02d}",
            label=label,
            state={"messaggio_utente": text},
            meta={"split": "sintetico"},
        )
        for i, (label, text) in enumerate(pairs, start=1)
    ]
    random.Random(seed).shuffle(examples)
    return examples
