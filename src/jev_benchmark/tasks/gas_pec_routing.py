"""S5a - Routing of complaint PEC emails at a gas distributor (synthetic data).

Modelled on a real process of an Italian gas distribution company: every certified email (PEC) that
reaches the complaints inbox is assigned to a "service" by written rules that look at who sent it, to
whom, and what it asks. The first rule that applies wins, and some cases must go to a person. It is the
same shape as S2 (a procedure plus the case -> the next action), in Italian and on a gas-market domain.

Everything here is synthetic and anonymised: the rules are a simplified rewrite with generic service
names, and senders, sales companies, addresses, towns and numbers are invented. Each label follows
deterministically from the rules, so the gold answer is not a matter of opinion.
"""

from __future__ import annotations

import random

from jev_benchmark.tasks.base import Example, Task, TaskKind

INBOX = "reclami@pec.distributore-gas.it"
BILLING = "fatturazione@pec.distributore-gas.it"
DISASTERS = "calamita.naturali@pec.distributore-gas.it"
ARERA = "ARERA <protocollo@pec.arera.it>"

SERVICES: dict[str, str] = {
    "reclamo_cliente": (
        "Reclamo scritto dal cliente finale o da chi lo rappresenta (associazione dei consumatori, "
        "avvocato, tecnico o amministratore di condominio per conto del cliente), senza la società di "
        "vendita tra i destinatari; ARERA in copia non cambia la scelta."
    ),
    "reclamo_tramite_venditore": (
        "Reclamo inviato da una società di vendita o dal suo legale, da un Comune, da un ente pubblico o "
        "da un'associazione industriale; oppure dal cliente o da chi lo rappresenta con anche la società "
        "di vendita tra i destinatari."
    ),
    "fatturazione_venditore": (
        "Società di vendita che scrive alla casella PEC della fatturazione del distributore."
    ),
    "calamita_naturali": (
        "Società di vendita che scrive alla casella PEC delle agevolazioni per calamità naturali "
        "(terremoti, alluvioni)."
    ),
    "revisione_manuale": (
        "Casi da non classificare in automatico: delibera 188/2012, forze dell'ordine o autorità "
        "giudiziaria, stampa e social, risarcimento danni, mediazioni, mittente non identificabile."
    ),
}

RULES = f"""\
Le regole si applicano in quest'ordine: la prima soddisfatta determina il servizio, le successive si ignorano.

1. revisione_manuale se almeno una di queste condizioni è vera:
   - l'oggetto o il testo cita la delibera 188/2012;
   - il mittente è un organo di polizia giudiziaria, un tribunale, un giudice, un pubblico ministero o un CTU;
   - il mittente è stampa, media, blog o social network;
   - la mail chiede il risarcimento di danni (causati dal distributore sul territorio o dal cliente al distributore);
   - la mail chiede una mediazione diversa da una conciliazione;
   - il mittente non è identificabile.
2. calamita_naturali se il mittente è una società di vendita e tra i destinatari c'è {DISASTERS}.
3. fatturazione_venditore se il mittente è una società di vendita e tra i destinatari c'è {BILLING}.
4. reclamo_tramite_venditore se:
   - il mittente è una società di vendita, il legale di una società di vendita, un Comune, un ente pubblico o
     un'associazione industriale; oppure
   - il mittente è un cliente finale, un'associazione dei consumatori o un professionista per conto del cliente
     (avvocato, ingegnere, amministratore di condominio) E una società di vendita è tra i destinatari o in copia.
5. reclamo_cliente se il mittente è un cliente finale, un'associazione dei consumatori o un professionista per
   conto del cliente e nessuna società di vendita è tra i destinatari o in copia.

ARERA tra i destinatari o in copia non cambia mai il servizio.
Per riconoscere una società di vendita usa l'elenco fornito: se l'indirizzo coincide con una PEC dell'elenco è
certo; altrimenti confronta il dominio o il prefisso dell'indirizzo con la ragione sociale."""

SALES_COMPANIES = """\
Fiamma Blu Energia S.r.l. (PEC: fiammablu@pec.fiammabluenergia.it)
Aurora Luce e Gas S.p.A. (PEC: reclami@pec.auroralucegas.it, fatture@pec.auroralucegas.it)
Energia Chiara S.p.A. (PEC: energiachiara@legalmail.it)
Metano Sud Vendita S.r.l. (PEC: metanosud@pec.metanosudvendita.it)
U.Co.Ge. Unione Commercio Gas S.r.l. (PEC: ucoge@pec.ucoge.it)
Nordest Energie Domestiche S.r.l. (PEC: servizioclienti@pec.nordestenergie.it)"""

FIAMMA = "Fiamma Blu Energia S.r.l. <fiammablu@pec.fiammabluenergia.it>"
AURORA = "Aurora Luce e Gas S.p.A. <reclami@pec.auroralucegas.it>"
AURORA_BILLS = "Aurora Luce e Gas - Ufficio fatture <fatture@pec.auroralucegas.it>"
CHIARA = "Energia Chiara S.p.A. <energiachiara@legalmail.it>"
METANO = "Metano Sud Vendita S.r.l. <metanosud@pec.metanosudvendita.it>"
UCOGE_FUZZY = "Unione Commercio Gas <unionecommerciogas@legalmail.it>"
UCOGE_ADMIN = "U.Co.Ge. Amministrazione <amministrazione@pec.ucoge.it>"
NORDEST = "Nordest Energie Domestiche S.r.l. <servizioclienti@pec.nordestenergie.it>"

TASK = Task(
    name="gas_pec_routing",
    title="S5a - Smistamento dei reclami PEC di un distributore gas",
    kind=TaskKind.CHOICE,
    instructions=(
        "Una PEC è arrivata a un distributore gas. Applica le regole di smistamento nell'ordine indicato "
        "(vale la prima regola soddisfatta) e scegli il servizio a cui assegnarla."
    ),
    labels=SERVICES,
    dataset=(
        "Sintetico: 50 PEC scritte a mano sul modello di un processo reale di un distributore gas "
        "(regole semplificate e anonimizzate, nessun dato reale)"
    ),
)

# (label, sender, recipients, subject, body). Ten cases per service, including the traps of the rules:
# a customer writing to a sales-company inbox, a sales company's lawyer vs a customer's lawyer, rule order.
CASES: list[tuple[str, str, str, str, str]] = [
    # --- revisione_manuale -------------------------------------------------------------------------
    (
        "revisione_manuale",
        FIAMMA,
        INBOX,
        "Istanza ai sensi della delibera 188/2012 - PDR 00881200345671",
        "Trasmettiamo l'istanza del cliente Luca Ferri presentata ai sensi della delibera 188/2012, con la "
        "documentazione allegata. Restiamo in attesa di riscontro.",
    ),
    (
        "revisione_manuale",
        "Comando Stazione Carabinieri di Pontevecchio <st.pontevecchio@pec.difesa-esempio.it>",
        INBOX,
        "Richiesta informazioni - procedimento penale n. 2231/2026",
        "Nell'ambito di accertamenti delegati si chiede di comunicare l'intestatario della fornitura gas "
        "attiva in via dei Mille 14, Pontevecchio, e le date di attivazione e cessazione.",
    ),
    (
        "revisione_manuale",
        "Tribunale di Valdora - Cancelleria civile <cancelleria.civile@giustiziacert-esempio.it>",
        f"{INBOX}, {ARERA}",
        "Notifica decreto di fissazione udienza - causa n. 1187/2026",
        "Si notifica il decreto di fissazione dell'udienza del 14 gennaio nella causa promossa dal sig. "
        "Andrea Conti contro il distributore. Gli atti sono disponibili in cancelleria.",
    ),
    (
        "revisione_manuale",
        "Redazione Gazzetta di Valdora <redazione@gazzettavaldora-esempio.it>",
        INBOX,
        "Richiesta di commento sui lavori in via Roma",
        "Stiamo preparando un articolo sui disagi causati dal cantiere della rete gas in via Roma. Vi "
        "chiediamo un commento sui tempi di chiusura entro domani alle 12.",
    ),
    (
        "revisione_manuale",
        "Paolo Benedetti <paolo.benedetti@pec-esempio.it>",
        INBOX,
        "Danni al muro di cinta - richiesta di risarcimento",
        "Durante lo scavo del vostro cantiere in via Garibaldi 8 è stato danneggiato il muro di cinta della "
        "mia abitazione. Allego le foto e chiedo il risarcimento dei danni subiti.",
    ),
    (
        "revisione_manuale",
        "Organismo di mediazione ConciliaPiù <segreteria@pec.conciliapiu-esempio.it>",
        INBOX,
        "Convocazione al primo incontro di mediazione - procedimento 77/2026",
        "Su istanza della sig.ra Marta Gallo vi convochiamo al primo incontro di mediazione civile fissato "
        "per il 20 febbraio presso la nostra sede di Valdora.",
    ),
    (
        "revisione_manuale",
        "Ing. Laura Ferretti, CTU proc. 455/2025 <laura.ferretti@ingpec-esempio.eu>",
        INBOX,
        "Consulenza tecnica d'ufficio - richiesta documentazione",
        "In qualità di consulente tecnico d'ufficio nominato dal giudice chiedo copia dei verbali di "
        "verifica del misuratore installato presso il PDR 00881200998812.",
    ),
    (
        "revisione_manuale",
        "noreply <noreply@mailer-esempio.com>",
        INBOX,
        "VERGOGNA",
        "Il gas costa troppo e nessuno risponde mai. Siete dei ladri. Fate qualcosa.",
    ),
    (
        "revisione_manuale",
        "Procura della Repubblica presso il Tribunale di Valdora <procura.valdora@giustiziacert-esempio.it>",
        INBOX,
        "Richiesta di acquisizione documentale",
        "Il pubblico ministero dispone l'acquisizione dei dati di consumo del PDR 00881200771234 dal 2024 "
        "a oggi. Trasmettere entro dieci giorni.",
    ),
    (
        "revisione_manuale",
        "Avv. Giorgio Sala per conto della sig.ra Elena Riva <giorgio.sala@avvocatipec-esempio.it>",
        INBOX,
        "Istanza ex delibera 188/2012 - sig.ra Elena Riva",
        "In nome e per conto della mia assistita presento istanza ai sensi della delibera 188/2012 per la "
        "fornitura di via Manzoni 3, Montebruno.",
    ),
    # --- calamita_naturali -------------------------------------------------------------------------
    (
        "calamita_naturali",
        AURORA,
        DISASTERS,
        "Agevolazioni sisma - cliente PDR 00881200110022",
        "Chiediamo l'applicazione delle agevolazioni previste per le zone colpite dal sisma al cliente "
        "Giovanni Neri, la cui abitazione è stata dichiarata inagibile.",
    ),
    (
        "calamita_naturali",
        FIAMMA,
        DISASTERS,
        "Clienti alluvionati - sospensione dei termini di pagamento",
        "Inviamo l'elenco di 12 PDR situati nei comuni colpiti dall'alluvione di ottobre per i quali "
        "chiediamo la sospensione dei termini di pagamento.",
    ),
    (
        "calamita_naturali",
        CHIARA,
        f"{DISASTERS}, {INBOX}",
        "Richiesta agevolazioni terremotati - pratica 5521",
        "Per il cliente in oggetto chiediamo il riconoscimento delle agevolazioni per i territori colpiti "
        "dal terremoto. Allegata l'ordinanza di inagibilità.",
    ),
    (
        "calamita_naturali",
        METANO,
        DISASTERS,
        "Elenco PDR in zona terremotata",
        "Trasmettiamo l'elenco aggiornato dei PDR serviti in zona terremotata ai fini dell'applicazione "
        "delle agevolazioni tariffarie.",
    ),
    (
        "calamita_naturali",
        UCOGE_FUZZY,
        DISASTERS,
        "Sospensione fatturazione per cliente alluvionato",
        "Il nostro cliente Sergio Villa, residente a Riva San Carlo, ha subito l'allagamento dell'abitazione. "
        "Chiediamo la sospensione della fatturazione come previsto per le calamità naturali.",
    ),
    (
        "calamita_naturali",
        NORDEST,
        f"{DISASTERS}; CC: {ARERA}",
        "Agevolazioni calamità naturali - sollecito",
        "Sollecitiamo il riscontro alla nostra richiesta di agevolazioni per tre clienti colpiti "
        "dall'alluvione di settembre, inviata il mese scorso.",
    ),
    (
        "calamita_naturali",
        AURORA_BILLS,
        DISASTERS,
        "Rimborso quote fisse per clienti terremotati",
        "Chiediamo il rimborso delle quote fisse fatturate dopo il sisma ai clienti con abitazione inagibile "
        "indicati nel file allegato.",
    ),
    (
        "calamita_naturali",
        FIAMMA,
        DISASTERS,
        "Riattivazione fornitura per immobile rientrato agibile",
        "L'immobile del cliente Franco Moretti, dichiarato inagibile dopo il sisma, è di nuovo agibile. "
        "Chiediamo di applicare le agevolazioni previste anche alla riattivazione.",
    ),
    (
        "calamita_naturali",
        CHIARA,
        DISASTERS,
        "Clienti colpiti dall'alluvione - richiesta di rimborso",
        "Per i clienti dell'elenco allegato, colpiti dall'alluvione, chiediamo lo storno degli importi "
        "fatturati nel periodo di sospensione.",
    ),
    (
        "calamita_naturali",
        METANO,
        f"{DISASTERS}, {INBOX}",
        "Sollecito - agevolazioni terremotati pratica 8890",
        "Non abbiamo ancora ricevuto riscontro sulla pratica 8890 relativa alle agevolazioni per un "
        "cliente in zona terremotata. Vi preghiamo di procedere.",
    ),
    # --- fatturazione_venditore --------------------------------------------------------------------
    (
        "fatturazione_venditore",
        FIAMMA,
        BILLING,
        "Contestazione fattura di trasporto n. 2026/4471",
        "La fattura di trasporto di settembre riporta per il PDR 00881200334455 un importo doppio rispetto "
        "al mese precedente. Chiediamo verifica e rettifica.",
    ),
    (
        "fatturazione_venditore",
        AURORA_BILLS,
        BILLING,
        "Richiesta nota di credito per doppia fatturazione",
        "Il PDR 00881200556677 risulta fatturato due volte nel mese di agosto. Chiediamo l'emissione della "
        "nota di credito.",
    ),
    (
        "fatturazione_venditore",
        CHIARA,
        f"{BILLING}; CC: {ARERA}",
        "Componenti tariffarie errate nelle fatture di luglio",
        "Nelle fatture di luglio sono applicate componenti tariffarie non aggiornate. Chiediamo il ricalcolo "
        "per tutti i PDR interessati.",
    ),
    (
        "fatturazione_venditore",
        METANO,
        BILLING,
        "Ricalcolo conguaglio su lettura stimata",
        "Il conguaglio fatturato sul PDR 00881200667788 si basa su una lettura stimata poi superata da una "
        "lettura effettiva. Chiediamo il ricalcolo della fattura.",
    ),
    (
        "fatturazione_venditore",
        NORDEST,
        BILLING,
        "Fatture di vettoriamento di luglio non ricevute",
        "Non abbiamo ricevuto le fatture di vettoriamento di luglio per i nostri PDR. Vi chiediamo di "
        "inviarle o di indicarci dove scaricarle.",
    ),
    (
        "fatturazione_venditore",
        UCOGE_ADMIN,
        BILLING,
        "Storno penali addebitate per errore",
        "Ci sono state addebitate penali per ritardato pagamento su fatture saldate nei termini. Allego le "
        "contabili e chiedo lo storno.",
    ),
    (
        "fatturazione_venditore",
        FIAMMA,
        f"{BILLING}, {INBOX}",
        "Importi errati prestazioni di riattivazione",
        "Le prestazioni di riattivazione di settembre sono state fatturate con un importo diverso da "
        "quello del listino in vigore. Chiediamo la rettifica.",
    ),
    (
        "fatturazione_venditore",
        AURORA,
        BILLING,
        "Mancato storno su PDR cessato",
        "Il PDR 00881200889900 è cessato dal 1° giugno ma continua a essere fatturato. Chiediamo lo storno "
        "delle fatture successive alla cessazione.",
    ),
    (
        "fatturazione_venditore",
        CHIARA,
        BILLING,
        "Dettaglio fatturazione prestazioni accessorie",
        "Chiediamo il dettaglio delle prestazioni accessorie fatturate nel terzo trimestre, suddiviso per "
        "PDR e per tipo di prestazione.",
    ),
    (
        "fatturazione_venditore",
        METANO,
        BILLING,
        "Sollecito rettifica fattura n. 2026/3390",
        "Sollecitiamo la rettifica della fattura 2026/3390, già contestata il 12 settembre e non ancora "
        "riemessa.",
    ),
    # --- reclamo_tramite_venditore ----------------------------------------------------------------
    (
        "reclamo_tramite_venditore",
        FIAMMA,
        INBOX,
        "Reclamo cliente - mancata attivazione fornitura PDR 00881200121314",
        "Il cliente Davide Marino lamenta che la fornitura richiesta tre settimane fa non è ancora stata "
        "attivata. Chiediamo di indicarci i tempi di esecuzione.",
    ),
    (
        "reclamo_tramite_venditore",
        AURORA,
        f"{INBOX}; CC: {ARERA}",
        "Reclamo scritto - ritardo nell'emissione del preventivo",
        "Inoltriamo il reclamo della cliente Sara Fontana, che attende da 45 giorni il preventivo per lo "
        "spostamento del contatore.",
    ),
    (
        "reclamo_tramite_venditore",
        "Marco Esposito <marco.esposito@mail-esempio.it>",
        f"{INBOX}, energiachiara@legalmail.it",
        "Contatore sostituito senza preavviso",
        "Il contatore di casa mia è stato sostituito senza alcun avviso e ora non riesco a leggere il "
        "display. Scrivo a voi e al mio fornitore per avere spiegazioni.",
    ),
    (
        "reclamo_tramite_venditore",
        "Giulia Romano <giulia.romano@pec-esempio.it>",
        f"{INBOX}, metanosud@pec.metanosudvendita.it, {ARERA}",
        "Fornitura sospesa senza motivo",
        "La mia fornitura è stata sospesa la settimana scorsa senza alcuna comunicazione. Ho sempre pagato "
        "le bollette e chiedo il ripristino immediato.",
    ),
    (
        "reclamo_tramite_venditore",
        "Comune di Valdora - Ufficio tecnico <protocollo@pec.comune.valdora-esempio.it>",
        INBOX,
        "Ripristino del manto stradale dopo i lavori in via Verdi",
        "A distanza di due mesi dalla fine dei lavori sulla rete gas in via Verdi il manto stradale non è "
        "stato ripristinato. Chiediamo un intervento urgente.",
    ),
    (
        "reclamo_tramite_venditore",
        "Unione Industriali della Provincia di Valdora <segreteria@pec.unindvaldora-esempio.it>",
        INBOX,
        "Interruzioni programmate nella zona industriale",
        "Diverse aziende associate segnalano interruzioni programmate comunicate con un solo giorno di "
        "preavviso. Chiediamo un incontro per migliorare la pianificazione.",
    ),
    (
        "reclamo_tramite_venditore",
        "Studio legale Marchetti per conto di Nordest Energie Domestiche S.r.l. <marchetti@avvocatipec-esempio.it>",
        INBOX,
        "Diffida - mancata esecuzione delle volture",
        "In nome e per conto della nostra assistita Nordest Energie Domestiche S.r.l. diffidiamo il "
        "distributore a eseguire le volture richieste a luglio e non ancora evase.",
    ),
    (
        "reclamo_tramite_venditore",
        "Federazione Consumatori Valdora <sportello@pec.federconsvaldora-esempio.it>",
        f"{INBOX}; CC: reclami@pec.auroralucegas.it",
        "Reclamo per conto del socio Carlo Bruno",
        "Il nostro associato lamenta la mancata riattivazione della fornitura dopo il pagamento del "
        "sollecito. Scriviamo a voi e alla società di vendita.",
    ),
    (
        "reclamo_tramite_venditore",
        UCOGE_FUZZY,
        INBOX,
        "Reclamo cliente - lettura stimata non corretta",
        "Il cliente in oggetto contesta la lettura stimata utilizzata nell'ultima fatturazione. Chiediamo "
        "una lettura effettiva del misuratore.",
    ),
    (
        "reclamo_tramite_venditore",
        "Provincia di Valdora - Edilizia scolastica <edilizia@pec.provincia.valdora-esempio.it>",
        INBOX,
        "Ritardo allacciamento della nuova scuola di Montebruno",
        "L'allacciamento della nuova scuola di Montebruno, richiesto a maggio, non è ancora stato eseguito. "
        "L'apertura dell'istituto è prevista tra un mese.",
    ),
    # --- reclamo_cliente ---------------------------------------------------------------------------
    (
        "reclamo_cliente",
        "Anna Colombo <anna.colombo@mail-esempio.it>",
        INBOX,
        "Lettura del contatore mai effettuata",
        "Da più di un anno nessuno passa a leggere il contatore e le bollette sono sempre stimate. Chiedo "
        "che venga effettuata una lettura.",
    ),
    (
        "reclamo_cliente",
        "Roberto Greco <roberto.greco@pec-esempio.it>",
        f"{INBOX}; CC: {ARERA}",
        "Ritardo nell'allacciamento della mia abitazione",
        "Ho pagato il preventivo per l'allacciamento il 2 maggio e i lavori non sono ancora iniziati. "
        "Metto in copia l'Autorità.",
    ),
    (
        "reclamo_cliente",
        "Associazione Difesa Utenti Gas <segreteria@pec.adug-esempio.it>",
        INBOX,
        "Reclamo per conto della socia Teresa Lombardi",
        "La nostra socia attende da due mesi la verifica del contatore richiesta. Chiediamo di fissare un "
        "appuntamento.",
    ),
    (
        "reclamo_cliente",
        "Avv. Federica Testa <federica.testa@avvocatipec-esempio.it>",
        INBOX,
        "Diffida per conto del sig. Massimo Rizzi",
        "In nome e per conto del mio assistito diffido il distributore a riattivare la fornitura sospesa "
        "per errore presso via Dante 21, Valdora.",
    ),
    (
        "reclamo_cliente",
        "Studio Amministrazioni Condominiali Bellini <studio.bellini@pec-esempio.it>",
        INBOX,
        "Condominio di via Cavour 10 - contatore centralizzato",
        "In qualità di amministratore del condominio segnalo che il contatore centralizzato è rimasto "
        "chiuso dopo l'intervento di manutenzione di martedì.",
    ),
    (
        "reclamo_cliente",
        "Ing. Stefano Pellegrini per conto della sig.ra Rosa Marini <s.pellegrini@ingpec-esempio.eu>",
        f"{INBOX}; CC: {ARERA}",
        "Spostamento del contatore - pratica ferma",
        "Per conto della mia cliente segnalo che la pratica di spostamento del contatore è ferma da tre "
        "mesi nonostante i documenti siano completi.",
    ),
    (
        "reclamo_cliente",
        "Laura De Luca <laura.deluca@mail-esempio.it>",
        BILLING,
        "Bolletta troppo alta",
        "Ho ricevuto una bolletta molto più alta del solito e non capisco perché. Vi chiedo di verificare "
        "i consumi della mia abitazione.",
    ),
    (
        "reclamo_cliente",
        "Antonio Ricci <antonio.ricci@mail-esempio.it>",
        DISASTERS,
        "Casa alluvionata - richiesta agevolazioni",
        "La mia casa è stata allagata durante l'alluvione di ottobre. Chiedo di sapere quali agevolazioni "
        "posso avere sulla fornitura del gas.",
    ),
    (
        "reclamo_cliente",
        "Chiara Moretti <chiara.moretti@mail-esempio.it>",
        INBOX,
        "Il mio fornitore mi rimanda a voi",
        "Aurora Luce e Gas mi dice che il problema del contatore bloccato dipende da voi e che devo "
        "rivolgermi al distributore. Chiedo un intervento.",
    ),
    (
        "reclamo_cliente",
        "Comitato Utenti Riva San Carlo <comitato.rivasancarlo@pec-esempio.it>",
        f"{INBOX}; CC: {ARERA}",
        "Reclamo collettivo per interruzioni ripetute",
        "Siamo un'associazione di consumatori del quartiere: segnaliamo tre interruzioni del servizio in "
        "un mese per le famiglie di via Po.",
    ),
]


def prepare(total: int = 500, seed: int = 42) -> list[Example]:
    """All the synthetic cases (`total` is ignored), in a fixed shuffled order."""
    examples = [
        Example(
            id=f"gas-pec-{i:02d}",
            label=label,
            state={
                "regole_di_smistamento": RULES,
                "societa_di_vendita": SALES_COMPANIES,
                "mittente": sender,
                "destinatari": recipients,
                "oggetto": subject,
                "testo": body,
            },
            meta={"split": "sintetico"},
        )
        for i, (label, sender, recipients, subject, body) in enumerate(CASES, start=1)
    ]
    random.Random(seed).shuffle(examples)
    return examples
