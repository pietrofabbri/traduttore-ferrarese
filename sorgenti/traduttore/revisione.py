# -*- coding: utf-8 -*-
"""La revisione: le domande per chi parla ferrarese, e le risposte proposte.

`dati/revisione/domande.json` contiene **solo l'italiano**: frasi, parole
frequenti, plurali, preposizioni, pronomi e verbi in tutti i tempi. La
traduzione proposta la calcola il motore quando si genera la pagina
(`per_la_pagina`), quindi la pagina `web/revisione.html` mostra sempre quello
che il traduttore risponde oggi, e non quello che rispondeva quando la domanda
e' stata scritta.

Le risposte non passano da qui: la pagina le manda come **correzioni**
(`dati/correzioni/`), una riga per risposta, con le stesse regole di quelle del
traduttore. Un «si'» e' una correzione uguale alla proposta (una conferma), un
«no» e' una correzione con la forma giusta, «non so» non manda niente.
"""
from __future__ import annotations

import io
import json
import os

RADICE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PERCORSO = os.path.join(RADICE, "dati", "revisione", "domande.json")


def leggi(percorso: str = PERCORSO) -> dict:
    if not os.path.exists(percorso):
        return {"gruppi": []}
    with io.open(percorso, encoding="utf-8") as f:
        return json.load(f)


def proposta(motore, italiano: str) -> dict:
    """La traduzione di oggi, e se dentro c'e' una parola che il motore non sa."""
    from .motore import IT_FE
    risposta = motore.traduci(italiano, IT_FE)
    buchi = [testo for testo, _, origine, _, _ in risposta.per_corrispondenza
             if origine == "nessuna"]
    return {"proposta": risposta.testo, "buchi": buchi}


# Il gruppo delle letture dubbie (0.56). Le parole frequenti la cui risposta
# viene **solo** da una lettura OCR non verificata e non confermata (il Ferri e
# il Nannini), e la cui forma somiglia poco alla parola italiana. Non e' una
# prova che siano sbagliate: `zó` per «giù» e `dré` per «dietro» sono giuste e
# ci sono. E' il punto in cui un errore costa di piu' (una parola frequente
# sbagliata rovina ogni frase in cui compare) e in cui nessuna fonte trascritta
# a mano puo' fare da controllo: quindi lo si chiede prima. Il gruppo si
# calcola a ogni generazione della pagina e si svuota da solo: una conferma o
# una correzione promossa toglie la parola.
GRUPPI_FREQUENTI = ("parole", "parole700")
SOGLIA_DUBBIA = 0.6
CHIAVE_DUBBIE = "dubbie"


def lettura_dubbia(motore, italiano: str):
    """La voce OCR dubbia che risponde per `italiano` da sola, o None."""
    import difflib
    from . import glossario as G
    from .motore import IT_FE
    risposta = motore.traduci(italiano, IT_FE)
    if len(risposta.per_corrispondenza) != 1:
        return None
    _, tradotto, origine, _, dettaglio = risposta.per_corrispondenza[0]
    if origine != "glossario":
        return None
    voce = motore.glossario.per_id(dettaglio.split()[0])
    if voce is None or not G.letta_con_ocr(voce) or voce.conferme:
        return None
    somiglianza = difflib.SequenceMatcher(
        None, G.forma_confrontabile(tradotto),
        G.forma_confrontabile(italiano)).ratio()
    return voce if somiglianza < SOGLIA_DUBBIA else None


def gruppo_dubbie(motore, domande: dict) -> dict:
    """Le domande dei gruppi di parole frequenti che poggiano su una lettura
    dubbia, nell'ordine di frequenza. Gli id sono quelli delle domande: una
    risposta data qui vale anche nel gruppo da cui la domanda viene."""
    scelte = []
    for gruppo in domande.get("gruppi", []):
        if gruppo.get("chiave") not in GRUPPI_FREQUENTI:
            continue
        for d in gruppo.get("domande", []):
            voce = lettura_dubbia(motore, d["it"])
            if voce is not None:
                scelte.append(dict(d, tema="letto con l'OCR: %s, %s"
                                   % (voce.id, (voce.fonte or "")[:60])))
    return {"chiave": CHIAVE_DUBBIE, "titolo": "Le letture piu' dubbie",
            "spiegazione": ("Parole frequenti per cui il traduttore ha solo "
                            "una lettura automatica (OCR) di un vocabolario "
                            "antico, che nessuna altra fonte conferma e che "
                            "somiglia poco all'italiano. Alcune sono giuste, "
                            "altre sono righe del libro lette male: un «si'» "
                            "o una correzione qui valgono piu' che altrove."),
            "domande": scelte}


# --- 0.61: il tempo dei parlanti dove rende di piu' -----------------------
#
# Il collo di bottiglia del progetto non sono le fonti, e' il tempo di chi
# parla ferrarese (AGENTS.md §6, punto 13). Tre gruppi si calcolano a ogni
# generazione della pagina, come quello delle letture dubbie, e si svuotano da
# soli quando le risposte arrivano e vengono promosse:
#
# - «Prima queste»: le domande che gia' esistono, ordinate per **valore
#   atteso**, cioe' quanto italiano parlato toccano per quanto il motore ne e'
#   incerto;
# - «Le parole frequenti che mancano»: parole fra le piu' usate per cui il
#   motore non ha niente, e che non sono ancora una domanda;
# - «Le forme dei verbi su cui i libri non concordano»: le caselle di F16 in
#   cui le fonti scrivono forme diverse anche a meno della grafia.
PERCORSO_FREQUENZE = os.path.join(RADICE, "dati", "frequenze.tsv")
CHIAVE_PRIMA = "prima"
CHIAVE_MANCANO = "mancano"
CHIAVE_VERBI_DISCORDI = "verbi_discordi"
QUANTE_PRIMA = 40
QUANTE_MANCANO = 100
# Al massimo tante domande di «Prima queste» per la stessa parola incerta:
# senza, le prime quaranta sarebbero quasi tutte frasi con «che» e «non», e
# la terza risposta sulla stessa parola insegna poco piu' della seconda.
PER_PAROLA = 3
# Una parola mancante si chiede solo se e' italiano attestato: compare nelle
# definizioni italiane del glossario o fra le domande. Tiene fuori i nomi
# propri e l'inglese dei sottotitoli («john», «ok», «wow») e le forme senza
# accento («puo», «sara»), che un parlante non saprebbe come leggere.
_FREQUENZE = {}


def frequenze(percorso: str = PERCORSO_FREQUENZE) -> list:
    """Le righe di `dati/frequenze.tsv`: lista di (forma, conteggio)."""
    if percorso not in _FREQUENZE:
        righe = []
        if os.path.exists(percorso):
            with io.open(percorso, encoding="utf-8") as f:
                for riga in f:
                    if not riga.strip() or riga.startswith("#"):
                        continue
                    forma, conteggio = riga.rstrip("\n").split("\t")
                    righe.append((forma, int(conteggio)))
        _FREQUENZE[percorso] = righe
    return _FREQUENZE[percorso]


def peso(percorso: str = PERCORSO_FREQUENZE) -> dict:
    """forma -> quota dell'italiano parlato (conteggio / totale delle righe)."""
    righe = frequenze(percorso)
    totale = float(sum(n for _, n in righe)) or 1.0
    return {forma: n / totale for forma, n in righe}


def valore(risposta, pesi: dict) -> float:
    return contributi(risposta, pesi)[0]


def contributi(risposta, pesi: dict) -> tuple:
    """(valore, parola che ne porta di piu'): vedi `valore`."""
    """Il valore atteso di una domanda: per ogni parola dell'italiano, la sua
    quota nell'italiano parlato per l'incertezza del motore (1 - confidenza)
    su quel pezzo. Una parola frequente e incerta vale molto; una rara o
    sicura vale poco. Le parole fuori dalla lista pesano zero: la lista ha le
    prime 10000, e quello che resta fuori e' raro per definizione.
    """
    from . import normalizza
    totale, migliore, quanto = 0.0, "", 0.0
    for originale, _, _, confidenza, _ in risposta.per_corrispondenza:
        incertezza = 1.0 - max(0.0, min(1.0, confidenza or 0.0))
        for parola in (originale or "").split():
            parola = normalizza.normale(parola).strip(".,;:!?«»\"'")
            parte = pesi.get(parola, 0.0) * incertezza
            totale += parte
            if parte > quanto:
                migliore, quanto = parola, parte
    return totale, migliore


def gruppo_prima(risposte: dict, domande: dict, pesi: dict) -> dict:
    """Le QUANTE_PRIMA domande con il valore atteso piu' alto. Gli id sono
    quelli delle domande: una risposta data qui vale anche nel loro gruppo."""
    viste, candidate = set(), []
    for gruppo in domande.get("gruppi", []):
        for d in gruppo.get("domande", []):
            if d["it"] in viste:
                continue
            viste.add(d["it"])
            v, parola = contributi(risposte[d["it"]], pesi)
            if v > 0:
                candidate.append((v, parola, d))
    candidate.sort(key=lambda x: -x[0])
    scelte, per_parola = [], {}
    for v, parola, d in candidate:
        if len(scelte) >= QUANTE_PRIMA:
            break
        if per_parola.get(parola, 0) >= PER_PAROLA:
            continue
        per_parola[parola] = per_parola.get(parola, 0) + 1
        scelte.append(dict(d, tema="incerto su «%s»%s" % (
            parola, (" · " + d["tema"]) if d.get("tema") else "")))
    return {"chiave": CHIAVE_PRIMA, "titolo": "Prima queste",
            "spiegazione": ("Le domande che cambiano di piu' il traduttore: "
                            "parole che si dicono spesso e su cui il "
                            "traduttore e' piu' incerto. Il gruppo si "
                            "ricalcola a ogni versione, e una risposta "
                            "confermata toglie la sua domanda."),
            "domande": scelte}


def italiano_attestato(motore, domande: dict) -> set:
    """Le parole italiane che il progetto conosce come italiano: quelle delle
    definizioni del glossario e quelle delle domande."""
    from . import normalizza
    parole = set()
    for voce in motore.glossario.voci:
        for p in normalizza.normale(voce.italiano or "").replace("'", " ").split():
            parole.add(p.strip(".,;:!?()«»\""))
    for gruppo in domande.get("gruppi", []):
        for d in gruppo.get("domande", []):
            for p in normalizza.normale(d["it"]).replace("'", " ").split():
                parole.add(p.strip(".,;:!?()«»\""))
    return parole


def gruppo_mancano(motore, domande: dict, percorso: str = PERCORSO_FREQUENZE) -> dict:
    """Le parole piu' frequenti per cui il motore non ha niente.

    Id `M` + rango nella lista delle frequenze: stabile finche' la lista non
    cambia. Si scorre la lista in ordine e ci si ferma a QUANTE_MANCANO.
    """
    from .motore import IT_FE
    gia = {d["it"] for g in domande.get("gruppi", []) for d in g.get("domande", [])}
    noto = italiano_attestato(motore, domande)
    scelte = []
    for rango, (forma, _) in enumerate(frequenze(percorso), 1):
        if len(scelte) >= QUANTE_MANCANO:
            break
        if forma in gia or forma not in noto or not forma.isalpha() or len(forma) < 2:
            continue
        risposta = motore.traduci(forma, IT_FE)
        if all(o == "nessuna" for _, _, o, _, _ in risposta.per_corrispondenza):
            scelte.append({"id": "M%05d" % rango, "it": forma,
                           "tema": "n. %d per frequenza" % rango})
    return {"chiave": CHIAVE_MANCANO, "titolo": "Le parole frequenti che mancano",
            "spiegazione": ("Parole italiane fra le piu' usate per cui il "
                            "traduttore non ha nessuna forma ferrarese. Se "
                            "ne sai una, scrivila: e' la parola che manca, "
                            "non una correzione."),
            "domande": scelte}


PERSONE = {"1sing": "io", "2sing": "tu", "3sing": "lui", "1plur": "noi",
           "2plur": "voi", "3plur": "loro"}


def gruppo_verbi_discordi(percorso_verbi: str = None) -> dict:
    """Le caselle di `verbi.jsonl` su cui le fonti scrivono forme diverse,
    anche a meno della grafia (F16, 0.61): una domanda per casella.

    L'italiano e' quello che la riga stessa dichiara (campo `italiano`), con
    il pronome della persona e «che» davanti al congiuntivo. Il tema dice le
    forme in gara e chi le scrive: il parlante sceglie, o ne scrive una terza.
    """
    from . import verbi as verbi_modulo
    from .verifica_dati import caselle_in_disaccordo, disaccordo_di_grafia
    percorso_verbi = percorso_verbi or verbi_modulo.PERCORSO
    righe = []
    with io.open(percorso_verbi, encoding="utf-8") as f:
        for riga in f:
            riga = riga.strip()
            if riga and not riga.startswith("//"):
                righe.append(json.loads(riga))
    scelte = []
    for _, gruppo in caselle_in_disaccordo(righe):
        if disaccordo_di_grafia(gruppo):
            continue
        prima = gruppo[0]
        italiano = (prima.get("italiano") or "").strip()
        if not italiano:
            continue
        pronome = PERSONE.get(prima.get("persona", ""), "")
        if pronome and not italiano.startswith(pronome + " "):
            italiano = pronome + " " + italiano
        if prima["tempo"].startswith("congiuntivo"):
            italiano = "che " + italiano
        forme = []
        for r in gruppo:
            if not r.get("variante_di"):
                forme.append("%s (%s)" % (r["forma"], r["fonte"]))
        scelte.append({"id": "VD" + prima["id"].lstrip("C"), "it": italiano,
                       "tema": "%s, %s: %s" % (prima["lemma"],
                                               prima["tempo"].replace("_", " "),
                                               " o ".join(forme))})
    return {"chiave": CHIAVE_VERBI_DISCORDI,
            "titolo": "Le forme dei verbi su cui i libri non concordano",
            "spiegazione": ("Due grammatiche scrivono la stessa forma in due "
                            "modi davvero diversi (non solo un accento). "
                            "Quale dici tu? Se le dici tutte e due, scrivi "
                            "l'altra in «altre forme»."),
            "domande": scelte}


def per_la_pagina(motore, domande: dict = None, percorso_frequenze: str = None,
                  percorso_verbi: str = None) -> dict:
    """I gruppi con la proposta del motore accanto a ogni domanda.

    L'ordine (0.61): «Prima queste», le frasi, le letture dubbie, le parole
    che mancano, le forme dei verbi discordi, poi gli altri gruppi del file.
    Ogni italiano si traduce una volta sola.
    """
    from .motore import IT_FE
    domande = domande if domande is not None else leggi()
    percorso_frequenze = percorso_frequenze or PERCORSO_FREQUENZE
    risposte = {}

    def risposta(italiano):
        if italiano not in risposte:
            risposte[italiano] = motore.traduci(italiano, IT_FE)
        return risposte[italiano]

    for gruppo in domande.get("gruppi", []):
        for d in gruppo.get("domande", []):
            risposta(d["it"])
    sorgenti = list(domande.get("gruppi", []))
    calcolati = [gruppo_dubbie(motore, domande),
                 gruppo_mancano(motore, domande, percorso_frequenze)]
    if percorso_verbi is not False:
        calcolati.append(gruppo_verbi_discordi(percorso_verbi))
    for i, g in enumerate([g for g in calcolati if g["domande"]]):
        sorgenti.insert(1 + i, g)
    prima = gruppo_prima(risposte, domande, peso(percorso_frequenze))
    if prima["domande"]:
        sorgenti.insert(0, prima)
    gruppi = []
    for gruppo in sorgenti:
        righe = []
        for d in gruppo.get("domande", []):
            r = risposta(d["it"])
            riga = {"id": d["id"], "it": d["it"], "p": r.testo}
            if d.get("tema"):
                riga["t"] = d["tema"]
            buchi = [testo for testo, _, origine, _, _ in r.per_corrispondenza
                     if origine == "nessuna"]
            if buchi:
                riga["b"] = buchi
            righe.append(riga)
        gruppi.append({"chiave": gruppo["chiave"], "titolo": gruppo["titolo"],
                       "spiegazione": gruppo.get("spiegazione", ""),
                       "domande": righe})
    return {"gruppi": gruppi}
