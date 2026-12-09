"""La riga di comando.

Cinque comandi, e sono tutti sottocomandi di una sola cosa: guardare e
costruire. Non c'e' un comando che «migliora» i dati da solo, perche' un
programma che sistema un glossario senza chiedere lo rovina.

    traduci       traduce una frase e dice da dove viene ogni parola
    cerca         cerca una voce o una coppia
    impara        impara le regole morfologiche dal corpus e le scrive
    verifica      i controlli sui dati
    stato         che cosa sa il motore, in numeri
    buchi         quello che il motore non sa, in numeri, e perche'
    varieta       le cinque varieta' del ferrarese, e quante voci ha ciascuna
    pronuncia     la trascrizione IPA di una parola, e quanto e' sicura
    voci          i riproduttori dichiarati, e se suonano davvero
    audio         che brani audio ci sono, e quali si possono pubblicare
    proposte      la coda di revisione delle risposte del modello
    web           genera il sito statico

Il comando `traduci` e' l'unico che esce dal terminale e va progettato per
essere usato da chi non e' un programmatore: il risultato si legge, e in
fondo dice sempre una delle tre frasi che contano, che sono «pubblicabile»,
«da rivedere» e «non lo so».
"""

from __future__ import annotations

import argparse
import io
import json
import os
import subprocess
import sys

from . import campioni as campioni_modulo
from . import italiano, morfologia, verifica_dati, verbi
from . import voce as voce_modulo
from .audio import Archivio, controlla_archivo
from .sintesi import Sintesi, controlla_sintesi
from .corpora import Corpus
from .fonetica import Fonetica
from .glossario import FE_IT, IT_FE, Glossario
from .modello import costruisci_modello
from .motore import Motore
from .proposte import controlla_proposte, conta_stati, da_risposta, leggi, salva
from .varieta import NOMI, VARIETA, Varieta

RADICE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DATI = os.path.join(RADICE, "dati")
AUDIO = os.path.join(RADICE, "audio")
# La pagina vive in `web/`, e i suoni generati con lei: senza questa
# radice il controllo Y2g direbbe che il file manca quando c'e'.
WEB = os.path.join(RADICE, "web")

PERCORSI = {
    "glossario": os.path.join(DATI, "glossario.jsonl"),
    "coppie": os.path.join(DATI, "coppie.jsonl"),
    "proverbi": os.path.join(DATI, "proverbi.jsonl"),
    "regole": os.path.join(DATI, "regole.json"),
    "varieta": os.path.join(DATI, "varieta.json"),
    "fonetica": os.path.join(DATI, "fonetica.jsonl"),
    "audio": os.path.join(DATI, "audio.jsonl"),
    # I suoni generati stanno in un manifest�� proprio e in una cartella
    # propria: nessuno dei due e` un brano di una persona, e mescolarli
    # renderebbe falso il conto che il progetto fa pubblicamente.
    "sintesi": os.path.join(DATI, "sintesi.jsonl"),
    # La verifica a campione: le estrazioni e i giudizi di chi ha controllato.
    "campioni": os.path.join(DATI, "campioni"),
    # Le correzioni dei parlanti, e le inferenze che se ne ricavano.
    "correzioni": os.path.join(DATI, "correzioni", "correzioni.jsonl"),
    "inferenze": os.path.join(DATI, "correzioni", "inferenze.jsonl"),
    "regole_frase": os.path.join(DATI, "regole_frase.json"),
}

# La fila d'attesa: materiale raccolto ma non ancora pubblicabile. Non entra
# nel motore e non entra nella pagina, e il controllo D1 verifica che non ci
# finisca per sbaglio.
IN_ATTESA = {
    "glossario": os.path.join(DATI, "da_verificare", "glossario.jsonl"),
    "coppie": os.path.join(DATI, "da_verificare", "coppie.jsonl"),
    "fonetica": os.path.join(DATI, "da_verificare", "fonetica.jsonl"),
    "proverbi": os.path.join(DATI, "da_verificare", "proverbi.jsonl"),
}

# La coda di revisione del livello IA. Non e' un glossario e non e' un corpus:
# e' il posto dove le risposte del modello aspettano che qualcuno le guardi.
PERCORSO_PROPOSTE = os.path.join(DATI, "proposte", "proposte.jsonl")


def carica(modello_attivo: bool = False):
    """Carica il motore. Un posto solo in cui si fanno queste cose."""
    glossario = Glossario.da_file(PERCORSI["glossario"])
    corpus = Corpus.da_file(PERCORSI["coppie"], PERCORSI["proverbi"])
    regole = _carica_regole()
    modello = costruisci_modello() if modello_attivo else None
    return Motore(glossario, corpus, regole, modello, italiano_analisi=_analisi())


def _analisi():
    """L'analizzatore grammaticale dell'italiano, con le sue tre fonti.

    `Italiano` si costruisce sempre: quello che cambia e' quante fonti riesce a
    mettere dentro. Se `dati/italiano.jsonl` non c'e' — cioe' se la raccolta dal
    corpus annotato non e' ancora avvenuta — il modulo funziona con le altre due
    e dice che quel file manca, e non finge di averlo letto.
    """
    return italiano.Italiano.da_file(glossario=Glossario.da_file(
        PERCORSI["glossario"]), verbi=verbi.carica())


def _carica_regole() -> list:
    percorso = PERCORSI["regole"]
    if not os.path.exists(percorso):
        return []
    with open(percorso, "r", encoding="utf-8") as f:
        grezzo = json.load(f)
    return [morfologia.Regola.da_dict(r) for r in grezzo.get("regole", [])]


def _salva_regole(regole: list, percorso: str = None) -> None:
    percorso = percorso or PERCORSI["regole"]
    grezzo = {
        "_nota": "File generato da `python3 -m traduttore.cli impara`. "
                 "Non si modifica a mano: si rigenera e si legge.",
        "regole": [r.come_dict() for r in regole],
    }
    with open(percorso, "w", encoding="utf-8") as f:
        json.dump(grezzo, f, ensure_ascii=False, indent=2)
        f.write("\n")


# --- i comandi -----------------------------------------------------------

def comando_traduci(args) -> int:
    motore = carica(modello_attivo=args.ia)
    direzione = FE_IT if args.direzione == "fe-it" else IT_FE
    risposta = motore.traduci(" ".join(args.testo), direzione)
    salvate = _salva_proposte(risposta, direzione, args)
    if args.json:
        print(json.dumps(risposta.come_json(), ensure_ascii=False, indent=2))
        return 0 if risposta.da_pubblicare else 1
    etichetta = "ferrarese" if direzione == IT_FE else "italiano"
    print(risposta.spiega())
    print()
    print("%-10s %s" % (etichetta + ":", risposta.testo))
    for riga in salvate:
        print("           proposta salvata in dati/proposte/: %s -> %s "
              "(%0.2f), da rivedere" % (riga["parola"], riga["traduzione"],
                                        riga["confidenza"]))
    return 0 if risposta.da_pubblicare else 1


def _salva_proposte(risposta, direzione: str, args) -> list:
    """Mette in coda di revisione quello che ha risposto il modello.

    Solo quando il livello 4 e' attivo (`--ia`) e solo per le risposte che il
    motore ha **accettato**: i buchi non si salvano, perche' il buco e' gia'
    dichiarato a schermo e nella coda non aggiunge niente.

    La scrittura c'è anche con `--no-proposte` disattivato, e cioè si puo'
    spegnerla: la coda di revisione e' un file del repository e scriverci
    mentre si fa una prova e' rumore. Il default e' perche' la promessa scritta
    nel README e nel modulo `modello.py` e' che le risposte del modello non
    vengono perse.
    """
    if not args.ia or getattr(args, "no_proposte", False):
        return []
    salvate = []
    for originale, tradotto, origine, confidenza, dettaglio in risposta.per_corrispondenza:
        if origine != "modello":
            continue
        proposta = da_risposta(originale, direzione, {
            "traduzione": tradotto,
            "confidenza": confidenza,
            "dettaglio": dettaglio,
        })
        salva(proposta, PERCORSO_PROPOSTE)
        salvate.append(proposta.come_dict())
    return salvate


def comando_proposte(args) -> int:
    """La coda di revisione, e i numeri che dicono se sta servendo a qualcosa.

    Il comando esiste perche' una coda di revisione che nessuno guarda e' un
    posto dove le risposte del modello marcano `da rivedere` per sempre. Il
    numero che conta e' `approvate`: se resta a zero per mesi, o non c'e' niente
    da approvare, o nessuno approva, e le due cose si confondono.
    """
    proposte = leggi(PERCORSO_PROPOSTE)
    if args.json:
        print(json.dumps({"proposte": proposte and [p.come_dict() for p in proposte],
                          "stati": conta_stati(proposte)},
                         ensure_ascii=False, indent=2))
        return 0
    for stato, numero in conta_stati(proposte).items():
        print("%-12s %d" % (stato, numero))
    print()
    if not proposte:
        print("la coda e' vuota.")
        print("non e' un difetto: senza chiave il livello 4 non esiste, e con "
              "la chiave la coda si riempie da sola quando si usa `--ia`.")
        print("Il protocollo, i campi e chi approva sono in "
              "dati/proposte/README.md.")
        return 0
    for p in proposte[-20:]:
        print("%-10s %-16s %-22s %0.2f  %s"
              % (p.data, p.parola, (p.traduzione or "")[:22], p.confidenza,
                 p.stato + (" -> " + p.promossa_a if p.promossa_a else "")))
    if len(proposte) > 20:
        print("... prime %d di %d" % (len(proposte) - 20, len(proposte)))
    return 0


def comando_cerca(args) -> int:
    """Cerca una parola, in italiano o in ferrarese, senza doverlo sapere.

    Il default cerca **in entrambi i lati**, perche' il comando serve a due
    persone diverse: a chi sta scrivendo una frase e cerca la parola
    italiana, e a chi ha letto una parola ferrarese su un vecchio vocabolario
    e cerca di sapere cosa significa. Con il default su un lato solo, il
    secondo di questi due riceveva «nessuna voce» per una parola che era
    li': non un vuoto vero, un vuoto fabbricato dalla bandierina.

    `--direzione` resta, e serve a chi *vuole* guardare un lato solo (per
    capire se una parola e' gia' stata presa in italiano).
    """
    glossario = Glossario.da_file(PERCORSI["glossario"])
    corpus = Corpus.da_file(PERCORSI["coppie"], PERCORSI["proverbi"])
    # La fonetica si carica una volta sola, prima di tutto: leggere il file
    # dentro il ciclo e' sprezzo di disco, e in un comando che si usa spesso si
    # sente. Non e' un difetto che si vede, e' un difetto che costa.
    fonetica = Fonetica.da_file(PERCORSI["fonetica"])
    direzioni = {"it-fe": [IT_FE], "fe-it": [FE_IT], "entrambe": [IT_FE, FE_IT]}
    cercate = direzioni.get(args.direzione, [IT_FE, FE_IT])
    trovate = []
    for direzione in cercate:
        for voce in glossario.cerca(args.forma, direzione):
            trovate.append((direzione, voce))
    if not trovate:
        # Un proverbio non e' una voce e non si presenta come tale: ha due
        # forme, ha una fonte, e sta in un file suo. Prima di dire «nessuna
        # voce» si guarda li', perche' chi cerca «lupo non mangia di lupo» ha
        # diritto a una risposta vera anche se non e' una parola del
        # glossario.
        # Un proverbio non e' una voce e non si presenta come tale: ha due
        # forme, ha una fonte, e sta in un file suo. Prima di dire «nessuna
        # voce» si guarda li', perche' chi cerca «lupo non mangia di lupo» ha
        # diritto a una risposta vera anche se non e' una parola del
        # glossario. Con `--direzione entrambe` lo stesso proverbio viene
        # trovato due volte: si tiene quello col punteggio migliore.
        proverbi = {}
        for direzione in cercate:
            for punteggio, proverbio, pezzo in corpus.cerca_proverbio(args.forma, direzione):
                if proverbio.id not in proverbi or punteggio > proverbi[proverbio.id][0]:
                    proverbi[proverbio.id] = (punteggio, direzione, pezzo, proverbio)
        if proverbi:
            for punteggio, direzione, pezzo, proverbio in sorted(
                    proverbi.values(), key=lambda p: (-p[0], p[3].id)):
                _stampa_proverbio(proverbio, direzione, punteggio, pezzo)
            return 0
        print("nessuna voce per %r" % args.forma)
        vicine = []
        for direzione in cercate:
            for punteggio, voce in glossario.vicine(args.forma, direzione, soglia=0.6):
                vicine.append((direzione, punteggio, voce))
        if vicine:
            print("vicine (non sono risposte):")
            for direzione, punteggio, voce in vicine:
                # Le stesse tre cose che stampa la risposta esatta: varieta' e
                # suono. Una riga di suggerimento che mostra meno informazione
                # della risposta e' una riga che si fa fidare piu' di quanto
                # abbia diritto.
                suono = fonetica.cerca_forma(voce.ferrarese)
                print("  %0.2f  %s = %s  [%s]  %s  (cercata dal lato %s)"
                      % (punteggio, voce.ferrarese, voce.italiano,
                         voce.varieta or "senza varieta'",
                         suono[0].ipa if suono else "senza IPA",
                         "italiano" if direzione == IT_FE else "ferrarese"))
        return 1
    for direzione, voce in trovate:
        lato = "italiano" if direzione == IT_FE else "ferrarese"
        print("%-8s %s = %s  (dal lato %s)" % (voce.id, voce.ferrarese,
                                               voce.italiano, lato))
        if voce.varianti:
            print("         varianti: " + ", ".join(voce.varianti))
        print("         campo: %s | attendibilita: %s%s"
              % (voce.campo or "-", voce.attendibilita,
                 " | DA VERIFICARE" if voce.da_verificare else ""))
        print("         varieta': %s" % (voce.varieta or "NON DICHIARATA"))
        for t in fonetica.per_riferimento(voce.id):
            print("         suona:   %-10s %s  (%s%s)"
                  % (t.forma, t.ipa, t.attendibilita,
                     ", da verificare" if t.da_verificare else ""))
        print("         fonte: %s" % (voce.fonte or "SENZA FONTE"))
        if voce.note:
            print("         nota: %s" % voce.note)
    return 0


def comando_copertura(args) -> int:
    """Quanto italiano copre il glossario, e quali parole mancano.

    `buchi` dice quello che il progetto **sa** di non sapere (i proverbi
    senza la forma che si dice, le voci senza IPA). Questo comando dice
    quello che il progetto **non sa di non sapere**: l'italiano che chi
    scrive una frase usa e che il glossario non trova.

    Il metro e' fatto di lemmi, non di forme. La differenza non e' accademica:
    con un metro di forme coniugate il numero diceva che al glossario
    mancava l'89% dell'italiano, e le parole piu' frequenti «mancanti» erano
    `sono`, `ho`, `stato`. Il glossario contiene `essere`, `avere`, `stato`:
    un vocabolario e' fatto di lemmi, e un numero di copertura che dice il
    contrario della verita' fa lavorare qualcuno sulle parole sbagliate.

    Lo strumento sta in `raccolta/copertura.py` e dipende dagli elenchi
    lemmatizzati dell'ItWaC, che si scaricano (licenza MIT). Senza quei
    file il comando lo dice e non indovina un numero.
    """
    script = os.path.join(RADICE, "raccolta", "copertura.py")
    if not os.path.exists(script):
        print("manca %s" % script)
        return 1
    argv = [sys.executable, script]
    if args.limite:
        argv += ["--limite", str(args.limite)]
    if args.json:
        argv.append("--json")
    return subprocess.call(argv)


def comando_buchi(args) -> int:
    """Quello che manca, in numeri, con il motivo per cui manca.

    Il comando esiste perche' «non abbiamo le trascrizioni IPA» e' una frase
    che resta vera per sempre, e «ne abbiamo 210 su 234» e' una frase che si
    puo' correggere luned'i. Un buco dichiarato che non ha un numero accanto
    e' un buco che nessuno lavora.

    Non fallisce mai: qui non c'e' niente da correggere, c'e' solo da sapere.
    """
    glossario = Glossario.da_file(PERCORSI["glossario"])
    corpus = Corpus.da_file(PERCORSI["coppie"], PERCORSI["proverbi"])
    fonetica = Fonetica.da_file(PERCORSI["fonetica"])
    buchi = verifica_dati.buchi_dichiarati(glossario, corpus, fonetica)
    if args.json:
        print(json.dumps(buchi, ensure_ascii=False, indent=2))
        return 0
    if not buchi:
        print("nessun buco dichiarato")
        return 0
    larghezza = max(len(b["nome"]) for b in buchi)
    for buco in buchi:
        conta = ("%d su %d" % (buco["quanti"], buco["totale"])
                 if "totale" in buco else str(buco["quanti"]))
        print("%-*s  %-12s  %s" % (larghezza, buco["nome"], conta, buco["nota"]))
    print()
    print("%d buchi dichiarati. Non sono errori: sono cose che il progetto "
          "sa di non sapere, e finche' stanno qui scritti nessuno li prende "
          "per fatti." % len(buchi))
    return 0


def _stampa_proverbio(proverbio, direzione, punteggio=None, pezzo=None) -> None:
    """Un proverbio, con le tre cose che rendono una risposta controllabile.

    La forma dei libri, la forma che si dice e il significato. Il campo
    `popolare` vuoto si dichiara come vuoto: nessuno ci ha ancora detto come
    si dice questo proverbio, e una forma inventata per simmetria sembrerebbe
    una voce mentre non lo e'.
    """
    prefisso = "%0.2f  " % punteggio if punteggio is not None else ""
    print("%s%-8s %s = %s  (dal lato %s)"
          % (prefisso, proverbio.id, proverbio.ferrarese or "(senza forma)",
             proverbio.italiano or "(senza italiano)",
             "italiano" if direzione == IT_FE else "ferrarese"))
    if pezzo and pezzo.lower() not in (proverbio.italiano or "").lower():
        print("         trovato su: %r" % pezzo)
    print("         letterario: %s" % (proverbio.letterario or "non documentato"))
    print("         popolare:   %s"
          % (proverbio.popolare or "non documentato: nessuno l'ha ancora detto"))
    print("         attendibilita: %s" % proverbio.attendibilita)
    print("         fonte: %s" % (proverbio.fonte or "SENZA FONTE"))
    if proverbio.significato:
        print("         significato: %s" % proverbio.significato)


def _controlla_correzioni(glossario, corpus, fonetica) -> list:
    """X1–X10 sulle correzioni e Z1–Z3 sulle inferenze."""
    from . import correzioni as modulo
    esistenti = ({v.id for v in glossario.voci} | {c.id for c in corpus.coppie}
                 | {t.id for t in fonetica.trascrizioni})
    correzioni = modulo.leggi(PERCORSI["correzioni"])
    return (modulo.controlla(correzioni, esistenti)
            + modulo.controlla_regole_frase(
                modulo.leggi_regole_frase(PERCORSI["regole_frase"])["regole"],
                {c["id"] for c in correzioni})
            + modulo.controlla_inferenze(modulo.leggi(PERCORSI["inferenze"]),
                                         {v.id for v in glossario.voci}))


def comando_correzioni(args) -> int:
    """Le correzioni dei parlanti: stato, importazione, allineamento,
    applicazione e inferenze. Il protocollo e' in `dati/correzioni/README.md`.

    Senza sottocomando dice quante correzioni ci sono per stato e quali
    aspettano. `importa` legge le righe preparate dalla pagina; `allinea ID`
    mostra parola per parola che cosa il motore aveva proposto e che cosa il
    parlante ha scritto; `applica ID` scrive i dati che la correzione
    documenta; `respingi ID --motivo` la chiude senza dati; `inferisci`
    rigenera `dati/correzioni/inferenze.jsonl` e dice dove le stesse
    differenze si ripetono nel glossario.
    """
    import datetime
    from . import correzioni as modulo
    azione = getattr(args, "azione", None)
    righe = modulo.leggi(PERCORSI["correzioni"])
    per_id = {r["id"]: r for r in righe}

    if azione == "importa":
        testo = (sys.stdin.read() if args.file == "-" else
                 io.open(args.file, encoding="utf-8").read())
        esito = modulo.importa(testo, PERCORSI["correzioni"],
                               origine=args.origine or "",
                               oggi=datetime.date.today().isoformat())
        for riga in esito["nuove"]:
            print("importata %s  %s → %s  (%s, %s)" % (
                riga["id"], riga["italiano"], riga["ferrarese"], riga["chi"],
                riga["varieta"]))
        for riga in esito["ripetute"]:
            print("gia' importata: %s → %s" % (riga.get("italiano"),
                                               riga.get("ferrarese")))
        for riga, problemi in esito["scartate"]:
            print("SCARTATA: %s → %s" % (riga.get("italiano"),
                                          riga.get("ferrarese")))
            for problema in problemi:
                print("  " + problema.riga())
        print("%d importate, %d gia' presenti, %d scartate"
              % (len(esito["nuove"]), len(esito["ripetute"]),
                 len(esito["scartate"])))
        return 1 if esito["scartate"] else 0

    if azione in ("allinea", "applica", "respingi", "conferma"):
        riga = per_id.get(args.id)
        if riga is None:
            print("non c'e' nessuna correzione %s" % args.id)
            return 1

    if azione == "allinea":
        motore = carica()
        print("%s  %s" % (riga["id"], riga["italiano"]))
        print("    proposta: %s" % (riga.get("proposta") or "(non registrata)"))
        print("    corretta: %s%s" % (riga["ferrarese"], "  " + riga["ipa"]
                                       if riga.get("ipa") else ""))
        print()
        for c in modulo.allinea(motore, riga):
            print("  %-13s %-16s %-18s → %-18s %s" % (
                c["tipo"], c["italiano"] or "-", c["proposto"] or "-",
                c["corretto"] or "-", c["voce"]))
        return 0

    if azione in ("applica", "conferma"):
        # Confermare una correzione e' dire «si', e' giusta»: i suoi elementi
        # passano senza soglia alla prossima promozione. `applica` conferma e
        # promuove subito.
        if riga["stato"] != "da_verificare":
            print("%s e' gia' %s" % (riga["id"], riga["stato"]))
            return 1
        riga["confermata"] = True
        riga["confermata_il"] = datetime.date.today().isoformat()
        modulo.scrivi(righe, PERCORSI["correzioni"])
        print("%s confermata." % riga["id"])
        if azione == "conferma":
            print("Entra nel traduttore alla prossima `correzioni promuovi`.")
            return 0
        azione = "promuovi"

    if azione == "respingi":
        riga["stato"] = "respinta"
        riga["motivo"] = args.motivo
        modulo.scrivi(righe, PERCORSI["correzioni"])
        print("%s respinta: %s" % (riga["id"], args.motivo))
        return 0

    if azione == "promuovi":
        motore = carica()
        fatto = modulo.promuovi(
            motore, righe, {**PERCORSI, "regole_frase": PERCORSI["regole_frase"]},
            datetime.date.today().isoformat(), modulo.soglie(), motore.glossario)
        modulo.scrivi(righe, PERCORSI["correzioni"])
        print("parole nel glossario:        %d %s" % (
            len(fatto["parole"]), " ".join(fatto["parole"])))
        print("regole di frase:             %d %s" % (
            len(fatto["regole_frase"]), " ".join(fatto["regole_frase"])))
        print("voci da regole di grafia:    %d" % len(fatto["grafia"]))
        print("correzioni entrate per intero: %d %s" % (
            len(fatto["correzioni"]), " ".join(fatto["correzioni"])))
        if not args.json:
            for chiave, dati in sorted(modulo.valuta(
                    motore, righe, modulo.soglie()).items()):
                if not dati["pronto"]:
                    print("  in attesa: %-40s da %s%s" % (
                        chiave, ", ".join(dati["da"]),
                        "; contro " + ", ".join(dati["contro"])
                        if dati["contro"] else ""))
        cambiato = any(fatto.values())
        if cambiato:
            print("Rilancia `impara` e `web`.")
        return 0

    if azione == "conferma-inferenza":
        inferenze = {i["id"]: i for i in modulo.leggi(PERCORSI["inferenze"])}
        inferenza = inferenze.get(args.inferenza)
        if inferenza is None:
            print("non c'e' nessuna inferenza %s: rilancia `correzioni "
                  "inferisci`" % args.inferenza)
            return 1
        forme = {}
        for pezzo in args.voci.split(","):
            voce_id, _, forma = pezzo.strip().partition("=")
            forme[voce_id] = forma.strip()
        try:
            nuove = modulo.conferma(
                inferenza, list(forme), args.chi, args.varieta,
                args.data or datetime.date.today().isoformat(), args.dove,
                Glossario.da_file(PERCORSI["glossario"]), PERCORSI["correzioni"],
                {k: v for k, v in forme.items() if v})
        except ValueError as errore:
            print(errore)
            return 1
        for riga in nuove:
            print("%s  %s: %s → %s" % (riga["id"], riga["voce"],
                                       riga["proposta"], riga["ferrarese"]))
        print("%d conferme scritte come correzioni da applicare." % len(nuove))
        return 0

    if azione == "inferisci":
        motore = carica()
        giudizi = [g.come_dict() for g in campioni_modulo.Campioni.da_file(
            PERCORSI["campioni"]).giudizi]
        inferenze = modulo.inferisci(motore, motore.glossario, righe, giudizi)
        modulo.scrivi(inferenze, PERCORSI["inferenze"],
                      testata=modulo.TESTATA_INFERENZE)
        if args.json:
            print(json.dumps(inferenze, ensure_ascii=False, indent=2))
            return 0
        if not inferenze:
            print("nessuna inferenza: non ci sono correzioni di grafia da cui "
                  "ricavarne")
            return 0
        for inferenza in inferenze:
            print("%s  [%s] %s" % (inferenza["id"], inferenza["famiglia"],
                                   inferenza["descrizione"]))
            print("      da %s; contro %s" % (
                ", ".join(inferenza["da"]),
                ", ".join(inferenza["contro"]) or "nessuno"))
            print("      %d voci della stessa fonte cambierebbero. %s"
                  % (inferenza["candidate"], inferenza["giudizio"]))
            for esempio in inferenza["esempi"][:8]:
                print("        %-7s %-20s → %-20s %s" % (
                    esempio["voce"], esempio["ora"], esempio["proposta"],
                    esempio["italiano"][:30]))
        print()
        print("Le inferenze sono in %s. Nessuna voce e' stata cambiata."
              % os.path.relpath(PERCORSI["inferenze"], RADICE))
        return 0

    conto = {}
    for riga in righe:
        conto[riga.get("stato")] = conto.get(riga.get("stato"), 0) + 1
    print("correzioni: %d (%s)" % (len(righe), ", ".join(
        "%s %d" % (k, v) for k, v in sorted(conto.items())) or "nessuna"))
    for riga in righe:
        if riga.get("stato") == "da_verificare":
            print("  %s  %s → %s  (%s, %s, %s)" % (
                riga["id"], riga["italiano"], riga["ferrarese"], riga["chi"],
                riga["varieta"], riga["data"]))
    return 0


def comando_campione(args) -> int:
    """La verifica a campione: lo stato, una nuova estrazione, i giudizi.

    Senza sottocomando stampa, per ogni fonte, quante voci sono state estratte
    e giudicate e il tasso di errore con il suo intervallo. E' il numero che
    risponde a «quanto mi posso fidare di questa fonte?» senza che nessuno
    abbia controllato ogni voce. Il protocollo e' in `dati/campioni/README.md`.
    """
    import datetime
    cartella = PERCORSI["campioni"]
    os.makedirs(cartella, exist_ok=True)
    campioni = campioni_modulo.Campioni.da_file(cartella)
    glossario = Glossario.da_file(PERCORSI["glossario"])
    azione = getattr(args, "azione", None)

    if azione == "estrai":
        oggi = datetime.date.today().isoformat()
        seme = args.seme or "%s-%s-%d" % (oggi, args.fonte, len(campioni.estrazioni) + 1)
        voci = campioni_modulo.estrai(glossario, args.fonte, args.n, seme)
        nuova = campioni_modulo.Estrazione(
            id=campioni.prossimo_id("E", [e.id for e in campioni.estrazioni]),
            fonte=args.fonte, n=args.n, seme=seme, data=oggi,
            popolazione=len(campioni_modulo.popolazione(glossario, args.fonte)),
            voci=voci, motivo=args.motivo or "")
        campioni.estrazioni.append(nuova)
        campioni.scrivi_estrazioni(cartella)
        print("%s: %d voci di %s su %d, seme %r"
              % (nuova.id, nuova.n, nuova.fonte, nuova.popolazione, seme))
        print("rigenera le pagine (`web`) perche' compaiano in verifica.html")
        return 0

    if azione == "importa":
        testo = (sys.stdin.read() if args.file == "-"
                 else open(args.file, encoding="utf-8").read())
        righe = campioni_modulo.leggi_giudizi_incollati(testo)
        gia = campioni.giudicate()
        nuovi, scartati = [], []
        for r in righe:
            e = campioni.estrazione(r.get("estrazione", ""))
            motivo = None
            if e is None or r.get("voce") not in e.voci:
                motivo = "voce non estratta"
            elif r.get("esito") not in campioni_modulo.ESITI:
                motivo = "esito %r" % r.get("esito")
            elif not (r.get("chi") or args.chi):
                motivo = "manca chi ha giudicato"
            elif (r["estrazione"], r["voce"]) in gia and \
                    gia[(r["estrazione"], r["voce"])].esito == r["esito"] and \
                    gia[(r["estrazione"], r["voce"])].come_si_dice == r.get("come_si_dice", ""):
                motivo = "gia' importato"
            if motivo:
                scartati.append((r.get("voce", "?"), motivo))
                continue
            esistenti = [g.id for g in campioni.giudizi] + [g.id for g in nuovi]
            nuovi.append(campioni_modulo.Giudizio(
                id=campioni.prossimo_id("K", esistenti),
                estrazione=r["estrazione"], voce=r["voce"], esito=r["esito"],
                chi=r.get("chi") or args.chi,
                data=r.get("data") or datetime.date.today().isoformat(),
                come_si_dice=(r.get("come_si_dice") or "").strip(),
                nota=(r.get("nota") or "").strip()))
        if nuovi:
            campioni.aggiungi_giudizi(cartella, nuovi)
        print("%d giudizi importati, %d scartati" % (len(nuovi), len(scartati)))
        for voce, motivo in scartati:
            print("  scartato %s: %s" % (voce, motivo))
        if not nuovi and not scartati:
            print("nessuna riga che cominci con { nel testo dato")
        return 0 if not scartati or nuovi else 1

    righe = campioni.riepilogo()
    if args.json:
        print(json.dumps(righe, ensure_ascii=False, indent=2))
        return 0
    if not righe:
        print("nessuna estrazione: `campione estrai --fonte S004 --n 20`")
        return 0
    print("%-6s %8s %10s %8s %10s %12s  %s"
          % ("fonte", "voci", "giudicate", "errate", "non note",
             "errore", "intervallo al 95%"))
    for r in righe:
        intervallo = ("da %s a %s" % (campioni_modulo.percento(r["minimo"]),
                                     campioni_modulo.percento(r["massimo"]))
                      if r["stima"] is not None else "nessun giudizio utile")
        print("%-6s %8d %6d/%-3d %8d %10d %12s  %s"
              % (r["fonte"], r["popolazione"], r["giudicate"], r["estratte"],
                 r["non_si_dice"], r["non_la_conosco"],
                 campioni_modulo.percento(r["stima"]), intervallo))
    print()
    print("Il tasso conta solo «si dice» e «non si dice»: «non la conosco» non "
          "e' un giudizio sulla voce. Le voci restano `I` nel glossario.")
    return 0


def comando_impara(args) -> int:
    glossario = Glossario.da_file(PERCORSI["glossario"])
    corpus = Corpus.da_file(PERCORSI["coppie"], PERCORSI["proverbi"])
    regole = morfologia.impara(corpus, glossario)
    if args.vedi:
        for regola in regole:
            print("%-40s accordo %0.2f  %d esempi"
                  % (regola.etichetta(), regola.accordo, regola.supporto))
        print()
        print("%d regole" % len(regole))
    if not args.solo_vedi:
        _salva_regole(regole)
        print("scritte %d regole in %s" % (len(regole), PERCORSI["regole"]))
    return 0


def comando_verifica(args) -> int:
    glossario = Glossario.da_file(PERCORSI["glossario"])
    corpus = Corpus.da_file(PERCORSI["coppie"], PERCORSI["proverbi"])
    regole = _carica_regole()
    varieta = Varieta.da_file(PERCORSI["varieta"])
    fonetica = Fonetica.da_file(PERCORSI["fonetica"])
    archivio = Archivio.da_file(PERCORSI["audio"])
    sintesi = Sintesi.da_file(PERCORSI["sintesi"])
    in_attesa_glossario = Glossario.da_file(IN_ATTESA["glossario"])
    in_attesa_corpus = Corpus.da_file(IN_ATTESA["coppie"], IN_ATTESA["proverbi"])
    problemi = (verifica_dati.controlla_varieta(varieta)
                + verifica_dati.controlla_glossario(glossario)
                + verifica_dati.controlla_corpora(corpus)
                + verifica_dati.controlla_fonetica(fonetica, glossario, corpus, varieta)
                + verifica_dati.controlla_verbi(
                    None, verifica_dati.fonti_dichiarate())
                + verifica_dati.controlla_pronominali(
                    glossario, verifica_dati.fonti_dichiarate())
                + verifica_dati.controlla_tokeni()
                + controlla_archivo(archivio, AUDIO)
                + controlla_sintesi(sintesi, WEB,
                                    forme_senza_dubbio=_senza_dubbio(fonetica))
                + verifica_dati.controlla_tenuta(glossario, corpus,
                                                in_attesa_glossario, in_attesa_corpus)
                + controlla_proposte(
                    leggi(PERCORSO_PROPOSTE),
                    {v.id for v in glossario.voci} | {c.id for c in corpus.coppie})
                + verifica_dati.controlla_regole(regole)
                + verifica_dati.controlla_campioni(
                    campioni_modulo.Campioni.da_file(PERCORSI["campioni"]),
                    glossario)
                + _controlla_correzioni(glossario, corpus, fonetica))
    if args.json:
        print(json.dumps({
            "problemi": [p.__dict__ for p in problemi],
            **verifica_dati.riepilogo(problemi),
        }, ensure_ascii=False, indent=2))
    else:
        for problema in problemi:
            print(problema.riga())
        r = verifica_dati.riepilogo(problemi)
        print()
        print("%d errori, %d avvisi" % (r["errori"], r["avvisi"]))
    return 0 if verifica_dati.riepilogo(problemi)["ok"] else 1


def comando_varieta(args) -> int:
    """Le cinque varieta', e che cosa c'e' dentro ciascuna.

    Il comando esiste perche' la domanda «il glossario copre il ferrarese?»
    ha due risposte diverse a seconda di chi la fa, e solo una e' vera: un
    glossario interamente cittadino non copre il ferrarese. Qui la risposta
    si vede in cinque righe.
    """
    glossario = Glossario.da_file(PERCORSI["glossario"])
    corpus = Corpus.da_file(PERCORSI["coppie"], PERCORSI["proverbi"])
    archivio = Archivio.da_file(PERCORSI["audio"])
    varieta = Varieta.da_file(PERCORSI["varieta"])
    conteggi = varieta.conteggi(glossario=glossario, coppie=corpus.coppie,
                                audio=list(archivio))
    righe = []
    for codice in VARIETA:
        numeri = conteggi[codice]
        righe.append({
            "codice": codice,
            "nome": NOMI.get(codice, codice),
            "territori": varieta.territori(codice),
            "glossario": numeri["glossario"],
            "coppie": numeri["coppie"],
            "audio": numeri["audio"],
            "stato": numeri["stato"],
        })
    if args.json:
        print(json.dumps(righe, ensure_ascii=False, indent=2))
        return 0
    for riga in righe:
        stato = "VUOTA" if riga["stato"] == "vuota" else "%d voci" % riga["glossario"]
        print("%-12s %-42s %-9s %d coppie, %d brani"
              % (riga["codice"], riga["nome"][:42], stato,
                 riga["coppie"], riga["audio"]))
        if riga["territori"]:
            print("             territorio: " + ", ".join(riga["territori"][:6])
                  + (" ..." if len(riga["territori"]) > 6 else ""))
    vuote = varieta.vuote(conteggi)
    print()
    if vuote:
        print("varieta' ancora vuote: " + ", ".join(vuote))
        print("una varieta' vuota e' un buco dichiarato: il glossario copre solo "
              "quello che ha dentro, e quello che ha dentro e' tutto cittadino.")
    else:
        print("nessuna varieta' vuota")
    print()
    _stampa_attesa()
    return 0


def _impronta(percorso: str) -> str:
    """L'impronta del file, o `''` se il file non c'e'.

    Serve a una cosa sola: dire se due riproduttori hanno prodotto **lo
    stesso file**. E' la domanda che l'audizione non puo' fare e che qui e'
    una riga di codice, ed e' la domanda che ha mostrato che `it+mbrola3` non
    suona niente di nuovo.
    """
    import hashlib
    if not (percorso and os.path.isfile(percorso)):
        return ""
    with open(percorso, "rb") as f:
        return hashlib.md5(f.read()).hexdigest()


def _provata(voto: str, radice: str, parola: str = "majàl") -> dict:
    """Suona davvero questo riproduttore? E come, rispetto alla voce dichiarata.

    Non e' un punteggio e non e' una classifica: e' una misura. La domanda e'
    "suoni qualcosa di diverso dalla voce dichiarata", e la risposta e' un
    fatto — l'impronta del file — non un giudizio di questo programma su un
    orecchio che non ha.
    """
    nome = voto.replace("+", "-").replace("/", "-")
    esito = voce_modulo.scrivi_wav(
        parola, os.path.join(radice, "%s.wav" % nome), lingua=voto)
    esito["nome"] = voto
    esito["impronta"] = _impronta(esito["wav"])
    return esito


def comando_verbi(args) -> int:
    """Le forme verbali che le fonti attestano, e i buchi che dichiarano.

    Il comando esiste perche' «il traduttore non coniuga» e' una frase che si
    può intendere in due modi: che il progetto non abbia le regole, o che le
    regole non ci siano nelle fonti. La risposta e' la seconda, e questa stampa
    e' la prova: ogni forma porta la fonte e il punto in cui la fonte la
    scrive, e sotto c'e' la lista delle caselle che **nessuna** fonte scrive.

    Con `--lemma` si chiede una casella sola. La risposta e' sempre una delle
    due: la forma che la fonte scrive, o il buco che dice perche' quella non la
    scrive nessuna.
    """
    sa = verbi.cosa_sa()
    if not sa["forme"]:
        print("dati/verbi.jsonl non ha forme: la riga SISTEMA manca, e senza "
              "di essa non si sa nemmeno che persone e tempi esistano.")
        return 1

    if args.lemma:
        esito = verbi.coniuga(args.lemma, args.persona, args.tempo,
                             args.clitico or "")
        if esito["forma"]:
            print("%s %s %s -> %s" % (args.lemma, args.persona or "(senza "
                                   "persona)", args.tempo, esito["forma"]))
            print("fonte: %s" % esito["fonte"])
            if esito["nota"]:
                print("nota: %s" % esito["nota"])
            return 0
        print("nessuna forma: %s" % esito["problema"])
        return 1

    print("forme attestate dalle fonti %4d   su %d verbi"
          % (sa["forme"], sa["verbi"]))
    print()
    print("%-6s %-11s %-9s %-9s %-11s %-24s %s"
          % ("id", "lemma", "persona", "tempo", "forma", "italiano", "fonte"))
    for riga in verbi.carica()["righe"]:
        print("%-6s %-11s %-9s %-9s %-11s %-24s %s"
              % (riga["id"], riga["lemma"], riga["persona"] or "-",
                 riga["tempo"], riga["forma"], riga["italiano"][:24],
                 "%s %s" % (riga["fonte"], riga["dove"])))
    print()
    print("Le caselle che nessuna fonte scrive, e che il progetto non indovina:")
    for persona, tempo in sa["vuoto"]:
        print("  %-9s %s" % (persona, tempo))
    print()
    print("Persone dichiarate: %s" % ", ".join(sa["persone"]))
    print("Tempi dichiarati: %s" % ", ".join(sa["tempi"]))
    print()
    print("Nessuna di queste forme e' verificata da un parlante: sono "
          "interpretazioni")
    print("di due fonti, e il progetto le chiama cosi'.")
    return 0


def comando_voci(args) -> int:
    """I riproduttori che `dati/fonetica.jsonl` dichiara, e se suonano.

    Il comando esiste perche' una voce che il programma **dichiara** e una
    voce che **suona** sono due cose diverse, e solo la seconda e' quella che
    si sente. Il caso reale e' `it+mbrola3`: il programma la conosce, la voce
    esiste in un archivio di mbrola, e il file che ne esce e' identico a
    quello della voce di sintesi. Senza questa misura, «scegli la voce» e'
    una frase che non si puo' controllare.
    """
    sistema = voce_modulo.sistema()
    voti = sistema["voti"]
    scelta = sistema["voce"]

    if not sistema["dichiarata"]:
        print("dati/fonetica.jsonl non dichiara la voce: %s"
              % (sistema["problema"] or "dichiarazione vuota"))
        print("il ripiego e' %s a %d parole al minuto, dichiarato in "
              "sorgenti/traduttore/voce.py."
              % (voce_modulo.VOCE_RIPIEGO, voce_modulo.VELOCITA_RIPIEGO))
        return 1

    if not voce_modulo.percorso_espeak():
        print("espeak-ng non e' installato: nessun riproduttore suona, e non "
              "si scrive un suono che non si e' sentito.")
        print("dichiarato in dati/fonetica.jsonl: %s a %d parole al minuto"
              % (scelta, sistema["velocita"]))
        return 1

    radice = os.path.join(RADICE, "raccolta", "lavorato", "voci")
    if not os.path.isdir(radice):
        os.makedirs(radice)
    conosciute = voce_modulo.voci_espeak("it")
    prove = [_provata(voto, radice) for voto in voti]
    impronta_scelta = ""
    for p in prove:
        if p["nome"] == scelta:
            impronta_scelta = p["impronta"]

    righe = []
    for p in prove:
        if p["problema"]:
           che = "NON suona: %s" % p["problema"]
        elif not p["impronta"]:
            che = "NON suona: nessun file scritto"
        elif p["nome"] == scelta:
            che = "suona: e' la voce dichiarata"
        elif p["impronta"] == impronta_scelta:
            che = "suona: file identico a quello di `%s`" % scelta
        else:
            che = "suona: un file diverso"
        righe.append({"voce": p["nome"], "esito": che,
                      "dal_programma": p["nome"] in conosciute})

    if args.json:
        print(json.dumps({"dichiarata": scelta,
                          "velocita": sistema["velocita"],
                          "voti": righe}, ensure_ascii=False, indent=2))
        return 0

    print("voce dichiarata   %s" % scelta)
    print("parole al minuto  %d" % sistema["velocita"])
    print("voti dichiarati   %d   in dati/fonetica.jsonl" % len(voti))
    print("dal programma     %d su %d   espeak-ng conosce questi nomi"
          % (sum(1 for r in righe if r["dal_programma"]), len(righe)))
    print()
    for r in righe:
        print("  %-14s %s" % (r["voce"], r["esito"]))
    print()
    print("«file identico a quello di `%s`» vuol dire che il nome e' accettato"
          % scelta)
    print("ma il suono non cambia: cambiare riproduttore non e' ancora la via")
    print("per una pronuncia piu' ferrarese. Quella si corregge nelle regole.")
    return 0


def comando_voce(args) -> int:
    """Fa suonare una parola ferrarese, e dice subito che non e' un parlante.

    Il comando esiste perche' il gioco ha bisogno di far ascoltare, e perche'
    non si puo' fingere che una voce sintetica sia quella di chi e' nato a
    Ferrara. Quindi la riga piu' importante di questo comando non e' la
    trascrizione: e' l'ultima, che dice che il suono e' di una macchina.

    Senza `--suona` non scrive nessun file: il comando e' una lettura, e
    leggere non pubblica niente. Con `--suona` il wav va in
    `raccolta/lavorato/voci/`, che non e' tracciata: copiare in `web/audio/`
    sarebbe pubblicarlo, e la regola A1-A10 chiede consenso, licenza e
    `pubblicabile`, e qui nessuna persona ha parlato e quindi nessuno ha
    acconsentito a nulla.
    """
    if not args.forma:
        print("dimmi una parola ferrarese da far suonare.")
        print("esempio: python3 -m traduttore.cli voce magnàr --suona")
        return 1

    if args.suona:
        nome = "".join(c if c.isalnum() else "_" for c in args.forma.strip())
        percorso = os.path.join(RADICE, "raccolta", "lavorato", "voci",
                                "%s.wav" % nome)
        esito = voce_modulo.scrivi_wav(args.forma, percorso,
                                       velocita=args.velocita,
                                       lingua=args.lingua)
    else:
        esito = voce_modulo.voce(args.forma, velocita=args.velocita,
                                 lingua=args.lingua)

    if args.json:
        print(json.dumps(esito, ensure_ascii=False, indent=2))
        return 1 if esito["problema"] else 0

    print("%-12s %s" % (esito["forma"], esito["ipa"] or "(nessuna IPA)"))
    if esito["problema"]:
        print("non suona: %s" % esito["problema"])
        return 1
    print("voce %s a %d parole al minuto" % (esito["voce"], esito["velocita"]))
    print("fonemi per il sintetizzatore: %s" % esito["fonemi"])
    if esito["wav"]:
        print("suono scritto in: %s" % esito["wav"])
    else:
        print("nessun file scritto: usa --suona se lo vuoi sentire.")
    if esito["dubbi"]:
        print("da chiarire prima di fidarsi:")
        for dubbio in esito["dubbi"]:
            print("  - %s" % dubbio)
    print("attendibilita %s | da verificare: %s"
          % (esito["attendibilita"],
             "si" if esito["da_verificare"] else "no"))
    print("questa e' una voce sintetica: non e' un parlante ferrarese, e non "
          "verifica la trascrizione.")
    return 0


def comando_pronuncia(args) -> int:
    """Come suona una parola, e quanto quella risposta e' sicura.

    Il comando stampa sempre due righe che vengono dal file e non da una
    deduzione: la trascrizione e il suo stato. Una IPA senza stato accanto e'
    un'affermazione, e questo progetto non le fa.
    """
    if not args.forma and not args.tutte:
        # Senza parola e senza `--tutte` il comando non ha niente da dire. Il
        # peccato qui e' il silenzio: un programma che non risponde sembra
        # rotto, e una cosa che sembra rotta e' stata cercata male.
        print("dimmi una parola, oppure usa --tutte per l'elenco completo.")
        print("esempio: python3 -m traduttore.cli pronuncia magnàr")
        return 1
    fonetica = Fonetica.da_file(PERCORSI["fonetica"])
    glossario = Glossario.da_file(PERCORSI["glossario"])
    if args.tutte:
        for t in fonetica.trascrizioni:
            print("%-7s %-11s %-10s %-10s %s%s"
                  % (t.id, t.riferimento, t.forma, t.ipa, t.varieta,
                     "  (da verificare)" if t.da_verificare else ""))
        print()
        print("%d trascrizioni, %d verificate da un parlante"
              % (len(fonetica), fonetica.quante_verificate()))
        return 0

    voci = glossario.cerca(args.forma, FE_IT) or glossario.cerca(args.forma, IT_FE)
    forma = args.forma
    for voce in voci:
        forma = voce.ferrarese
    trovate = fonetica.cerca_forma(forma) or fonetica.cerca_forma(args.forma)
    if not trovate:
        print("nessuna trascrizione per %r" % args.forma)
        print("non e' un errore: e' un buco. Le trascrizioni stanno in "
              "dati/fonetica.jsonl e si scrivono a mano, con la fonte della "
              "grafia e la nota sul dubbio.")
        return 1
    for t in trovate:
        print("%-10s %s" % (t.forma, t.ipa))
        print("           voce %s | varieta' %s | attendibilita %s%s"
              % (t.riferimento, t.varieta or "-", t.attendibilita,
                 " | DA VERIFICARE" if t.da_verificare else ""))
        print("           scrittura da: %s" % (t.fonte or "senza fonte"))
        if t.nota:
            print("           nota: %s" % t.nota)
    return 0


def _stampa_attesa() -> None:
    """La fila d'attesa, dichiarata anche lei.

    Un dato che aspetta la verifica della licenza e' un dato che il progetto
    possiede e non usa. Se non lo si stampa da nessuna parte, fra sei mesi
    sembra materiale dimenticato, e un materiale dimenticato non torna piu'.
    """
    in_attesa = Glossario.da_file(IN_ATTESA["glossario"])
    coppie_attesa = Corpus.da_file(IN_ATTESA["coppie"])
    if not in_attesa.voci and not coppie_attesa.coppie:
        return
    print("in attesa di licenza verificata (dati/da_verificare/):")
    for voce in in_attesa.voci:
        print("  %-7s %-22s %s" % (voce.id, voce.ferrarese,
                                    voce.fonte or "senza fonte"))
    for coppia in coppie_attesa.coppie:
        print("  %-7s %-22s %s" % (coppia.id, (coppia.ferrarese or "")[:22],
                                   coppia.fonte or "senza fonte"))
    print("  non le usa nessuno, e tornano nel glossario quando la fonte "
          "sar' verificata.")


def comando_audio(args) -> int:
    """Che cosa si puo' ascoltare, e che cosa non si puo'.

    Il comando esiste perche' la domanda «posso mettere la voce di mia nonna
    nel gioco?» ha una risposta che dipende da tre campi, e la risposta
    giusta e' quasi sempre «no, non ancora».
    """
    archivio = Archivio.da_file(PERCORSI["audio"])
    stato = archivio.stato(AUDIO)
    if args.json:
        print(json.dumps({"stato": stato,
                          "brani": [b.come_dict() for b in archivio.brani]},
                         ensure_ascii=False, indent=2))
        return 0
    for chiave, valore in stato.items():
        print("%-16s %s" % (chiave, valore))
    print()
    _stampa_attesa()
    if not archivio.brani:
        print("non c'e' nessun brano registrato.")
        print("non e' un difetto del progetto: e' il punto in cui siamo. Il "
              "protocollo e' in audio/README.md e in RACCOLTA.md.")
        print("Quello che c'e' gia': la traccia IPA in dati/fonetica.jsonl, che "
              "serve a far ripetere e ad ascoltare quando i brani arriveranno.")
        return 0
    for brano in archivio.brani:
        stato_brano = "pubblicabile" if brano.publicabile() else "NON pubblicabile"
        print("%-8s %-10s %-28s %s | consenso: %s | %s"
              % (brano.id, brano.file or "(senza file)",
                 brano.voce or "(chi ha parlato non e' dichiarato)",
                 stato_brano, brano.consenso or "NESSUNO", brano.nota or ""))
    return 0


def _senza_dubbio(fonetica) -> set:
    """Le forme che il progetto sa pronunciare senza domandarsi se sbaglia.

    Il controllo Y4 confronta i suoni generati con questo insieme: e' il modo
    che ha il progetto di impedire che la comodo' diventi un buco. Se le
    regole di lettura cambiano e un dubbio sparisce, il controllo comincia a
    segnalare che manca un suono; se ne compare uno, segnala che il suono
    c'e' ma il dubbio no. In entrambi i casi dice la verita'.
    """
    forme = set()
    for t in fonetica.trascrizioni:
        esito = voce_modulo.voce(t.forma)
        if not esito["problema"] and not esito["dubbi"]:
            forme.add(t.forma)
    return forme


def comando_sintesi(args) -> int:
    """I suoni generati, e perche' sono cosi pochi.

    Il comando `audio` risponde a «posso mettere la voce di mia nonna nel
    gioco?». Questo risponde a «posso mettere una voce di computerla?», che e'
    una domanda diversa e ha una risposta diversa: si puo', a patto che la
    pagina lo dica. Il conto che interessa pero' e' l'altro, e sta in fondo:
    quante parole dichiarate **non** suonano, e perche'.
    """
    sintesi = Sintesi.da_file(PERCORSI["sintesi"])
    stato = sintesi.stato(WEB)
    if args.json:
        print(json.dumps({"stato": stato,
                          "suoni": [s.come_dict() for s in sintesi.suoni]},
                         ensure_ascii=False, indent=2))
        return 0
    for chiave, valore in stato.items():
        print("%-16s %s" % (chiave, valore))
    print()
    print("%-8s %-12s %-14s %s" % ("id", "forma", "ipa", "file"))
    for suono in sintesi.suoni:
        print("%-8s %-12s %-14s %s" % (suono.id, suono.forma, suono.ipa,
                                       suono.file or "(senza file)"))
    print()
    print("Nessuno di questi suoni verifica la trascrizione da cui nasce. Le")
    print("righe restano attendibilita I e da verificare, e un file generato")
    print("non entra mai in audio/, che e' la cartella delle persone vere.")
    return 0


def comando_italiano(args) -> int:
    """Che cos'e' una parola in italiano, e quanto di questo progetto lo sa.

    Il comando esiste perche' la domanda «che cos'e' `cantare`?» sembra ovvia
    e non lo e': nel motore la risposta cambia il comportamento, perche' una
    regola di desinenza vale solo per la classe che dichiara. Senza questo
    comando la risposta starebbe dentro il codice e nessuno la vedrebbe.

    Con `--parola` fa la domanda singola e stampa anche **da dove** viene la
    risposta, che e' la parte che rende la risposta verificabile. Senza,
    stampa la copertura: quante voci il progetto sa classificare e quante no.
    Il numero delle ignote e' il piu' importante dei due, perche' e' la misura
    di quanto resta da raccogliere.
    """
    analisi = _analisi()
    if args.parola:
        risposta = analisi.analizza(args.parola)
        print("%-14s %-10s %s" % (risposta.forma, risposta.classe,
                                  risposta.dettaglio))
        if risposta.nota:
            print("fonte          %s" % risposta.fonte)
            print("attendibilita  %s" % (risposta.attendibilita or "non dichiarata"))
            for altra in risposta.alternative:
                print("altra classe   %s (fonte: %s)"
                      % (altra["classe"], altra["fonte"]))
        else:
            print("motivo         %s" % risposta.motivo)
        return 0 if risposta.nota else 1

    glossario = Glossario.da_file(PERCORSI["glossario"])
    copertura = analisi.copertura(glossario)
    print("voci del glossario            %d" % copertura["voci"])
    print("di cui con una classe in italiano  %d" % copertura["classificate"])
    print("di cui senza                  %d   questa e' la raccolta che manca"
          % copertura["senza_classe"])
    print()
    for classe, quante in sorted(copertura["per_classe"].items(),
                                 key=lambda kv: (-kv[1], kv[0])):
        print("  %-14s %6d" % (classe, quante))
    print()
    if not os.path.exists(os.path.join(DATI, "italiano.jsonl")):
        print("dati/italiano.jsonl non c'e': la raccolta dal corpus annotato "
              "non e'")
        print("ancora avvenuta. Il raccoglitore e' `raccolta/italiano.py`.")
    if copertura["esempi_senza"]:
        print("prime voci senza classe: %s" % ", ".join(copertura["esempi_senza"]))
    return 0


def comando_stato(args) -> int:
    motore = carica(modello_attivo=False)
    cosa = motore.cosa_sa()
    if args.json:
        print(json.dumps(cosa, ensure_ascii=False, indent=2))
        return 0
    for chiave, valore in cosa.items():
        print("%-24s %s" % (chiave.replace("_", " "), valore))
    print()
    print("il livello 4 (modello) e' %s" % ("presente" if cosa["con_modello"] else "assente"))
    if not cosa["con_modello"]:
        print("  per attivarlo: pip install anthropic, poi esporta ANTHROPIC_API_KEY")
    return 0


def comando_web(args) -> int:
    """Genera il sito e dice quanto pesa ogni pagina.

    Il peso e' stampato perche' e' il numero che riguarda l'utente: una pagina
    che pesa 6 megabyte non e' «un sito con tanto contenuto», e' un sito che
    non si apre. Il comando senza numeri dice «scritto», e il peso resta una
    cosa che si scopre aprendo la pagina e aspettando.
    """
    from costruisci_web import costruisci
    scritte = costruisci(RADICE)
    totale = 0
    piu_pesante = ("", 0)
    for nome, peso in scritte:
        totale += peso
        if peso > piu_pesante[1]:
            piu_pesante = (nome, peso)
        print("%-22s %8d byte  %5.0f KB" % (nome, peso, peso / 1024.0))
    print("%d pagine, %d byte in tutto, la piu' pesante %s (%d KB)"
          % (len(scritte), totale, piu_pesante[0], piu_pesante[1] // 1024))
    return 0


# --- l'avvio -------------------------------------------------------------

def costruisci_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="traduttore",
        description="Traduttore italiano <-> ferrarese. "
                    "Ogni risposta dice da dove viene e quando non sa.",
    )
    parser.add_argument("--version", action="store_true", help="stampa la versione e esce")
    sotto = parser.add_subparsers(dest="comando")

    p = sotto.add_parser("traduci", help="traduce una frase")
    p.add_argument("testo", nargs="+", help="la frase da tradurre")
    p.add_argument("--direzione", choices=["it-fe", "fe-it"], default="it-fe")
    p.add_argument("--ia", action="store_true",
                   help="attiva il livello 4 se c'e' la chiave")
    p.add_argument("--no-proposte", action="store_true",
                   help="non scrivere le risposte del modello in "
                        "dati/proposte/ (la coda di revisione)")
    p.add_argument("--json", action="store_true", help="esce in JSON")
    p.set_defaults(func=comando_traduci)

    p = sotto.add_parser("cerca", help="cerca una voce")
    p.add_argument("forma")
    p.add_argument("--direzione", choices=["it-fe", "fe-it", "entrambe"],
                   default="entrambe",
                   help="da quale lato cercare (default: entrambi, perche' "
                        "non si sa se la parola che cerca e' italiana o ferrarese)")
    p.set_defaults(func=comando_cerca)

    p = sotto.add_parser("impara", help="impara le regole dal corpus")
    p.add_argument("--vedi", action="store_true", help="mostra le regole e basta")
    p.add_argument("--solo-vedi", action="store_true", help="non scrive il file")
    p.set_defaults(func=comando_impara)

    p = sotto.add_parser("verifica", help="i controlli sui dati")
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=comando_verifica)

    p = sotto.add_parser(
        "prova-ia",
        help="misura la proposta dell'IA sulle frasi parallele, lasciandone "
             "fuori una alla volta (servizio gratuito compatibile con OpenAI, "
             "predefinito Gemini; vedi prova_ia.py)")
    p.add_argument("--modelli", default=os.environ.get("PROVA_IA_MODELLI", ""),
                   help="modelli separati da virgola (es. gemini-2.5-flash)")
    p.add_argument("--limite", type=int, default=None, help="solo le prime N frasi")
    p.add_argument("--pausa", type=float, default=4.0, help="secondi fra due chiamate")
    p.add_argument("--cartella", default=os.path.join(RADICE, "misure", "prova-ia"))
    p.add_argument("--esporta", default=None,
                   help="scrive i contesti (senza il ferrarese vero) in questo "
                        "JSONL e si ferma: la prova senza rete, primo tempo")
    p.add_argument("--risposte", default=None,
                   help="legge le risposte da questo JSONL {modello, frase, "
                        "risposta} invece di chiamare un servizio: secondo tempo")
    p.set_defaults(func=comando_prova_ia)

    p = sotto.add_parser("stato", help="che cosa sa il motore")
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=comando_stato)

    p = sotto.add_parser(
        "italiano",
        help="che cos'e' una parola in italiano, e quante voci lo sappiamo")
    p.add_argument("--parola",
                   help="una parola, per chiedere la sua classe")
    p.set_defaults(func=comando_italiano)

    p = sotto.add_parser("copertura",
                         help="quanto italiano copre il glossario, e che manca")
    p.add_argument("--limite", type=int, default=None,
                   help="quante parole mancanti elencare")
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=comando_copertura)

    p = sotto.add_parser("buchi", help="quello che il motore non sa, e perche'")
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=comando_buchi)

    p = sotto.add_parser("varieta", help="le cinque varieta' e quello che c'e' dentro")
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=comando_varieta)

    p = sotto.add_parser("pronuncia", help="la trascrizione IPA di una parola")
    p.add_argument("forma", nargs="?", default="",
                   help="la parola, in italiano o in ferrarese")
    p.add_argument("--tutte", action="store_true", help="elenca tutte le trascrizioni")
    p.set_defaults(func=comando_pronuncia)

    p = sotto.add_parser("voce", help="fa suonare una parola ferrarese")
    p.add_argument("forma", nargs="?", default="",
                   help="la parola, in ferrarese")
    p.add_argument("--suona", action="store_true",
                   help="scrive il wav e dice dove (non va in web/audio/)")
    p.add_argument("--velocita", type=int, default=None,
                   help="parole al minuto; quella dichiarata in "
                        "dati/fonetica.jsonl (%d)"
                        % (voce_modulo.velocita_dichiarata()
                           or voce_modulo.VELOCITA_RIPIEGO))
    p.add_argument("--lingua", default=None,
                   help="voce del sintetizzatore; quella dichiarata in "
                        "dati/fonetica.jsonl (%s)"
                        % (voce_modulo.voce_dichiarata() or "non dichiarata"))
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=comando_voce)

    p = sotto.add_parser(
        "verbi", help="le forme verbali attestate dalle fonti, e i buchi")
    p.add_argument("--lemma", help="un lemma, per chiedere una casella")
    p.add_argument("--persona", default="1sing",
                   help="1sing, 2sing, 3sing, 1plur, 2plur, 3plur, "
                        "imperativo, infinito")
    p.add_argument("--tempo", default="presente",
                   help="presente, passato, gerundio, participio")
    p.add_argument("--clitico", default="",
                   help="il clitico, quando la fonte lo scrive")
    p.set_defaults(func=comando_verbi)

    p = sotto.add_parser(
        "voci", help="i riproduttori dichiarati, e se suonano davvero")
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=comando_voci)

    p = sotto.add_parser("audio", help="che brani audio ci sono e quali si pubblicano")
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=comando_audio)

    p = sotto.add_parser(
        "sintesi", help="i suoni generati: quante parole suonano e quante no")
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=comando_sintesi)

    p = sotto.add_parser("proposte", help="la coda di revisione del livello IA")
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=comando_proposte)

    p = sotto.add_parser(
        "campione", help="la verifica a campione: stato, estrazioni, giudizi")
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=comando_campione)
    azioni = p.add_subparsers(dest="azione")
    a = azioni.add_parser("estrai", help="estrae a caso N voci di una fonte")
    a.add_argument("--fonte", required=True, help="es. S004, S006, S020")
    a.add_argument("--n", type=int, default=20)
    a.add_argument("--seme", help="di default: data, fonte e numero d'ordine")
    a.add_argument("--motivo", help="perche' questa estrazione")
    a.set_defaults(func=comando_campione)
    a = azioni.add_parser("importa", help="importa i giudizi della pagina")
    a.add_argument("file", help="file con le righe copiate dalla pagina, o -")
    a.add_argument("--chi", help="chi ha giudicato, se le righe non lo dicono")
    a.set_defaults(func=comando_campione)

    p = sotto.add_parser(
        "correzioni", help="le correzioni dei parlanti e le inferenze")
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=comando_correzioni)
    azioni = p.add_subparsers(dest="azione")
    a = azioni.add_parser("importa", help="importa le righe della pagina")
    a.add_argument("file", help="file con le righe copiate dalla pagina, o -")
    a.add_argument("--origine", help="da dove arriva: es. segnalazione #12")
    a.set_defaults(func=comando_correzioni)
    for nome, aiuto in (("allinea", "parola per parola, prima e dopo"),
                        ("conferma", "conferma a mano: entra senza soglia"),
                        ("applica", "conferma e promuove subito"),
                        ("respingi", "chiude la correzione senza dati")):
        a = azioni.add_parser(nome, help=aiuto)
        a.add_argument("id", help="es. X0001")
        if nome == "respingi":
            a.add_argument("--motivo", required=True)
        a.set_defaults(func=comando_correzioni)
    a = azioni.add_parser("promuovi", help="porta nel traduttore gli elementi "
                                           "che hanno il loro margine")
    a.add_argument("--json", action="store_true")
    a.set_defaults(func=comando_correzioni)
    a = azioni.add_parser(
        "conferma-inferenza",
        help="le voci di un'inferenza che un parlante conferma")
    a.add_argument("inferenza", help="es. I0001")
    a.add_argument("--voci", required=True,
                   help="V1,V2 oppure V1=forma,V2 se il parlante la dice diversa")
    a.add_argument("--chi", required=True)
    a.add_argument("--varieta", required=True)
    a.add_argument("--dove", required=True,
                   help="dove l'ha detto: es. segnalazione #12, 2026-11-05")
    a.add_argument("--data", help="di default oggi")
    a.set_defaults(func=comando_correzioni)
    a = azioni.add_parser("inferisci", help="rigenera le inferenze")
    a.add_argument("--json", action="store_true")
    a.set_defaults(func=comando_correzioni)

    p = sotto.add_parser("web", help="genera il sito statico")
    p.set_defaults(func=comando_web)

    return parser


def comando_prova_ia(args) -> int:
    import datetime
    from . import prova_ia
    if args.esporta:
        n = prova_ia.esporta_contesti(args.esporta, limite=args.limite)
        print("scritti %d contesti in %s" % (n, args.esporta))
        return 0
    token = os.environ.get("PROVA_IA_CHIAVE", "")
    modelli = [m.strip() for m in (args.modelli or "").split(",") if m.strip()]
    if args.risposte:
        risposte = prova_ia.risposte_da_file(args.risposte)
        modelli = modelli or sorted({m for m, _ in risposte})
        esito = prova_ia.esegui(modelli, "", chiedi_fn=prova_ia.chiedi_da_file(risposte),
                                pausa=0, limite=args.limite)
        data = datetime.date.today().isoformat()
        for percorso in prova_ia.salva(esito, args.cartella, data):
            print("scritto", percorso)
        print(prova_ia.come_markdown(esito, data).split("## Frase per frase")[0])
        return 0
    if not token or not modelli:
        print("servono PROVA_IA_CHIAVE (una chiave gratuita, per esempio di "
              "Google AI Studio) e --modelli")
        return 2
    esito = prova_ia.esegui(modelli, token, pausa=args.pausa, limite=args.limite)
    data = datetime.date.today().isoformat()
    for percorso in prova_ia.salva(esito, args.cartella, data):
        print("scritto", percorso)
    print(prova_ia.come_markdown(esito, data).split("## Frase per frase")[0])
    return 0


def main(argv=None) -> int:
    parser = costruisci_parser()
    args = parser.parse_args(argv)
    if args.version:
        from . import __version__
        print(__version__)
        return 0
    if not getattr(args, "func", None):
        parser.print_help()
        return 1
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())