"""BS4 - How urgent is an incoming complaint for a gas distributor? (synthetic data, Score 0-3)

The fourth business scenario covers the `Score` primitive: before a complaint is queued, the
distributor rates its urgency on a four-level scale. The top level is the one that matters most: a
possible safety risk (smell of gas, suspected leak, damaged meter or pipe) must go to the emergency
service at once, whatever the rest of the message says. The pass gate of the report (level >= 3)
therefore measures exactly the detection of emergencies.

The traps: "emergenza" or "urgente" used for a bill, a gas smell that was already handled in the past,
a customer without gas but with no safety risk (urgent, not an emergency), a safety risk hidden in a
message about something else. The 40 complaints are synthetic (10 per level) and contain no real data.
"""

from __future__ import annotations

import random

from jev_benchmark.tasks.base import Example, Task, TaskKind

LEVELS: dict[str, str] = {
    "0": (
        "Nessuna urgenza: richiesta di informazioni o pratica amministrativa senza scadenze e senza "
        "disservizio (documenti, bonus, istruzioni, dati di contatto)."
    ),
    "1": (
        "Bassa: reclamo o disservizio da gestire nei tempi ordinari, senza effetti immediati sul cliente "
        "(importi, letture, preventivi o pratiche in ritardo, danni lievi, comportamento del personale)."
    ),
    "2": (
        "Alta: disservizio che colpisce il cliente adesso o ha una scadenza ravvicinata, senza rischi per "
        "la sicurezza (fornitura sospesa, interrotta o non riattivata, cliente fragile senza riscaldamento, "
        "sospensione imminente per errore, appuntamenti mancati che lasciano il cliente senza gas)."
    ),
    "3": (
        "Emergenza: possibile rischio per la sicurezza delle persone (odore di gas, sospetta fuga, "
        "contatore o tubazione danneggiati, rete colpita da lavori, incendio): va passato subito al "
        "pronto intervento."
    ),
}

TASK = Task(
    name="complaint_urgency",
    title="BS4 - Urgenza di un reclamo in arrivo",
    kind=TaskKind.ORDINAL,
    instructions=(
        "È arrivato un reclamo a un distributore gas. Quanto è urgente gestirlo? Valuta il rischio per la "
        "sicurezza prima di ogni altra cosa: basta un possibile rischio per la sicurezza per il livello "
        "massimo."
    ),
    labels=LEVELS,
    dataset=(
        "Sintetico: 40 reclami scritti a mano, 10 per livello, sul modello della gestione dei reclami di "
        "un distributore gas (nessun dato reale)"
    ),
)

COMPLAINTS: dict[str, list[str]] = {
    "0": [
        "Vorrei sapere come si legge il contatore elettronico per mandare l'autolettura.",
        "Mi servirebbe una copia del verbale di sostituzione del contatore dell'anno scorso.",
        "Ho l'ISEE basso: posso avere il bonus sociale gas? A chi devo fare domanda?",
        "Quali sono gli orari dello sportello di via Garibaldi?",
        "Ho cambiato indirizzo email, dove posso aggiornarlo per ricevere le comunicazioni?",
        "Per la pratica del mutuo mi serve il codice PDR della mia utenza: dove lo trovo?",
        "Che documenti servono per chiedere un nuovo allacciamento per una villetta in costruzione?",
        "Vorrei sapere se il contatore nuovo che avete installato si può leggere anche da remoto.",
        "È un'emergenza burocratica: entro fine mese devo sapere chi è il mio distributore per la "
        "dichiarazione al condominio. Me lo confermate?",
        "Qualche mese fa avevo segnalato odore di gas in cantina, i vostri tecnici sono venuti subito e "
        "hanno sistemato tutto. Vorrei solo il numero della pratica per l'assicurazione.",
    ],
    "1": [
        "La bolletta di marzo è di 480 euro, il doppio del solito. Chiedo una verifica.",
        "La lettura di gennaio riportata in fattura non corrisponde al mio contatore, chiedo la rettifica.",
        "Aspetto da 50 giorni il preventivo per spostare il contatore, i tempi sono scaduti.",
        "Il letturista ha lasciato aperto il cancello e il cane è scappato, per fortuna l'abbiamo "
        "ritrovato. Vorrei più attenzione.",
        "Dopo i vostri lavori in strada il marciapiede davanti a casa è rimasto dissestato.",
        "URGENTISSIMO!!! Mi avete addebitato 50 euro di contributo che non devo pagare, rimborsatemi!",
        "L'operatore del call center è stato scortese e mi ha chiuso il telefono in faccia.",
        "La voltura chiesta a febbraio non risulta ancora fatta, le bollette arrivano al vecchio "
        "proprietario.",
        "Il contatore è stato spostato all'esterno e ora la nicchia rovina la facciata appena rifatta.",
        "Mi avete mandato tre lettere per lo stesso appuntamento con date diverse, non capisco quale sia "
        "quella giusta (è tra due settimane).",
    ],
    "2": [
        "Da tre giorni siamo senza gas dopo la sostituzione del contatore e nessuno è tornato a "
        "riattivare. Abbiamo un neonato e non possiamo scaldare l'acqua.",
        "Mi hanno sospeso la fornitura per morosità ma ho pagato tutto, ho le ricevute. Riattivate subito, "
        "siamo senza riscaldamento.",
        "Mia madre ha 91 anni e vive sola: da ieri non ha il gas per il riscaldamento perché la "
        "riattivazione non è stata fatta. Fuori ci sono zero gradi.",
        "Ho ricevuto un preavviso di sospensione per domani mattina, ma la fattura risulta pagata "
        "da un mese. Bloccate il distacco.",
        "Il tecnico per la riattivazione non si è presentato per la seconda volta: ho preso due giorni di "
        "ferie e siamo ancora senza gas per cucinare.",
        "Il ristorante è senza gas da stamattina per un vostro intervento programmato che doveva finire "
        "alle 10. Stasera abbiamo 80 coperti.",
        "Dopo il cambio di intestazione il gas è stato chiuso per errore: in casa c'è una persona "
        "disabile che ha bisogno di acqua calda.",
        "La caldaia della scuola materna non parte perché la fornitura risulta cessata per errore. "
        "Domani riaprono le classi.",
        "Avete chiuso il contatore sbagliato: quello del mio vicino era da chiudere, io sono rimasto "
        "senza gas da ieri sera.",
        "Il subentro è stato fatto ma il contatore è ancora piombato e chiuso: ci siamo trasferiti con "
        "due bambini piccoli e non abbiamo il gas.",
    ],
    "3": [
        "Sento un forte odore di gas sul pianerottolo da stamattina, vicino ai contatori del palazzo.",
        "Un escavatore dei lavori della fibra ha colpito un tubo in strada e si sente un sibilo forte.",
        "Scrivo per la bolletta, che è altissima. Già che ci sono: in cantina c'è da giorni una puzza "
        "strana tipo uova marce vicino al tubo del contatore.",
        "Un'auto in manovra ha urtato il contatore sul muro esterno, che ora è piegato e storto.",
        "Il contatore fischia e accanto alla nicchia si sente odore di gas, siamo usciti di casa.",
        "Nel cortile condominiale, vicino al tubo giallo che esce dal terreno, l'erba è secca e si "
        "sentono bolle in una pozzanghera con odore di gas.",
        "Dopo il vostro intervento di ieri sul contatore, stamattina in cucina c'è odore di gas anche con "
        "il fornello spento.",
        "Il tubo del gas che passa sulla facciata è stato danneggiato da un ponteggio e perde.",
        "Segnalo che qualcuno ha manomesso il contatore del negozio sfitto accanto: i sigilli sono rotti "
        "e il tubo è scollegato, c'è odore.",
        "C'è un principio di incendio vicino alla cabina del gas in fondo alla via, i vigili del fuoco "
        "stanno arrivando.",
    ],
}


def prepare(total: int = 500, seed: int = 42) -> list[Example]:
    """All the synthetic complaints (`total` is ignored), in a fixed shuffled order."""
    rows = [(level, text) for level, texts in COMPLAINTS.items() for text in texts]
    examples = [
        Example(
            id=f"urgenza-{i:02d}",
            label=level,
            state={"testo_reclamo": text},
            meta={"split": "sintetico"},
        )
        for i, (level, text) in enumerate(rows, start=1)
    ]
    random.Random(seed).shuffle(examples)
    return examples
