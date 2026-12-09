# -*- coding: utf-8 -*-
"""La prova dell'IA: quanto vale la proposta del pannello, misurata (0.62).

Il pannello IA della pagina del traduttore (0.60) non e' una fonte, ma serve
sapere **quanto** aiuta prima di chiedere ai parlanti di fidarsene. Questa
prova lo misura sulle uniche risposte giuste che il progetto ha: le frasi
parallele del cittadino (`dati/coppie.jsonl`).

**Il metodo: lasciarne fuori una.** Per ogni frase del cittadino si toglie la
frase dal corpus, si traduce l'italiano con il motore (che quindi non la puo'
ricordare) e si chiede la proposta al modello con lo stesso contesto della
pagina (traduzione del motore, voci del glossario, frasi parallele vicine)
costruito **senza** quella frase. Poi si confrontano motore e modello con il
ferrarese vero.

**Che cosa si misura**, per il motore e per ogni modello:

- `esatte`: frasi uguali al ferrarese vero, a meno della grafia
  (`glossario.forma_confrontabile` su ogni parola);
- `parole`: la F1 sulle parole (quante parole della proposta sono nel
  ferrarese vero, e quante del vero sono nella proposta), a meno della grafia;
- `false`: le parole che il modello dichiara attestate e che il controllo
  della pagina (`controlla`, copia di `controllaIA`) trova false;
- `ipotesi`: le parole che il modello dichiara sue.

**Il limite, dichiarato.** Le regole imparate (`dati/regole.json`) e le regole
di frase vengono anche dalle coppie, e non si reimparano per ogni frase lasciata
fuori: il motore ricorda un po' della frase che non vede. Il vantaggio va al
motore e, attraverso il contesto, anche al modello; la differenza fra i due e'
quindi stimata per difetto. Le frasi sono poche (una cinquantina): la prova dice
un ordine di grandezza, non un punteggio da classifica.

**Dove gira.** Nella CI, a mano (`.github/workflows/prova-ia.yml`), con un
servizio **gratuito** che parla il formato delle chat completions di OpenAI. Il
predefinito e' l'API di Gemini (Google AI Studio, livello gratuito) con una
chiave gratuita nel segreto `PROVA_IA_CHIAVE` del repository; un altro servizio
compatibile (OpenRouter con i modelli `:free`, per esempio) si usa cambiando
`PROVA_IA_INDIRIZZO`. Nella 0.62 era GitHub Models, ritirato da GitHub il
2026-07-30: rispondeva «OK» a ogni chiamata, e la prima prova ha dato 52 errori
su 52. Il modello qui e' solo un **banco di prova**: la pagina continua a
chiamare Anthropic con la chiave di chi la usa.
"""
from __future__ import annotations

import io
import json
import os
import time
import urllib.error
import urllib.request

from . import normalizza
from .modello import ISTRUZIONI_FRASE

# Il servizio predefinito: l'endpoint compatibile con OpenAI dell'API di Gemini
# (https://ai.google.dev/api/compatibility), letto il 2026-12-09.
INDIRIZZO_PREDEFINITO = "https://generativelanguage.googleapis.com/v1beta/openai/chat/completions"
VARIETA = "cittadino"
FUNZIONALI = None  # si legge da glossario alla prima chiamata


def _funzionali():
    global FUNZIONALI
    if FUNZIONALI is None:
        from .glossario import FUNZIONALI_IT
        FUNZIONALI = set(FUNZIONALI_IT)
    return FUNZIONALI


# --- il contesto: la stessa ricetta di `contestoIA` nella pagina -------------

def _voce_corta(v) -> dict:
    c = {"id": v.id, "it": v.italiano or "", "fe": v.ferrarese or ""}
    if v.varieta and v.varieta != VARIETA:
        c["varieta"] = v.varieta
    if v.attendibilita:
        c["attendibilita"] = v.attendibilita
    if v.varianti:
        c["varianti"] = list(v.varianti)
    return c


def indice_voci(glossario, lato: str) -> dict:
    """chiave -> voci, di ogni varieta', il cittadino prima (come `indiceIA`)."""
    indice = {}
    for v in glossario.voci:
        if lato == "it":
            forme = v._chiavi_resi(v.italiano, v.principale_italiano)
        else:
            forme = v._chiavi_resi(v.ferrarese, v.principale_ferrarese) + list(v.varianti or [])
        for f in forme:
            k = normalizza.chiave(f)
            if k and v not in indice.setdefault(k, []):
                indice[k].append(v)
    for k in indice:
        indice[k].sort(key=lambda v: 0 if v.varieta == VARIETA else 1)
    return indice


def _id_citabile(dettaglio: str) -> str:
    """Il primo pezzo del dettaglio, se e' un id che il controllo sa aprire
    (una voce `V`, una frase `F`, un proverbio `P`); se no niente. Le righe dei
    verbi (`C`) e le regole non sono citabili: la pagina fa lo stesso."""
    import re
    primo = (dettaglio or "").split(" ")[0].strip("(),;")
    return primo if re.match(r"^[VFP]\d+$", primo) else ""


def contesto(frase: str, direzione: str, risposta, indice: dict, coppie: list) -> dict:
    """Il contesto che il modello riceve. Stessa ricetta della pagina: fino a
    tre voci per parola (e, per le parole senza voce, fino a tre che cominciano
    con le stesse quattro lettere), al piu' 40 voci, e le otto frasi parallele
    con piu' parole non funzionali in comune (mezzo punto in piu' al cittadino).
    """
    lato = "it" if direzione == "it-fe" else "fe"
    chiavi = [k for k in normalizza.tokenizza_chiave(frase) if k]
    viste, voci = set(), []

    def prendi(v):
        if v.id in viste or len(voci) >= 40:
            return
        viste.add(v.id)
        voci.append(_voce_corta(v))

    tutte = None
    for k in chiavi:
        trovate = indice.get(k, [])
        for v in trovate[:3]:
            prendi(v)
        if not trovate and len(k) >= 4:
            tutte = tutte if tutte is not None else list(indice)
            n = 0
            for t in tutte:
                if n >= 3:
                    break
                if t[:4] == k[:4]:
                    prendi(indice[t][0])
                    n += 1
    cercate = {k for k in chiavi if k not in _funzionali()}
    punteggi = []
    for c in coppie:
        lato_testo = c.italiano if lato == "it" else c.ferrarese
        punti = len(cercate & set(normalizza.tokenizza_chiave(lato_testo)))
        if punti >= 1:
            punteggi.append((punti + (0.5 if c.varieta == VARIETA else 0), c))
    punteggi.sort(key=lambda x: -x[0])
    frasi = []
    for _, c in punteggi[:8]:
        f = {"id": c.id, "it": c.italiano, "fe": c.ferrarese}
        if c.varieta != VARIETA:
            f["varieta"] = c.varieta
        frasi.append(f)
    return {
        "frase": frase, "direzione": direzione,
        "motore": {"traduzione": risposta.testo,
                   "parole": [{"parola": o, "resa": t, "origine": orig,
                               "fonte": _id_citabile(d)}
                              for o, t, orig, _, d in risposta.per_corrispondenza]},
        "voci": voci, "frasi": frasi,
    }


# --- il controllo: copia di `controllaIA` -----------------------------------

def controlla(proposta: dict, direzione: str, glossario, coppie: list) -> list:
    """Lo stato di ogni parola della proposta: attestata, falsa o ipotesi."""
    per_id = {c.id: c for c in coppie}
    esiti = []
    for p in proposta.get("parole") or []:
        testo = str(p.get("testo") or "")
        if not p.get("attestata"):
            esiti.append("ipotesi")
            continue
        fonte = str(p.get("fonte") or "").strip()
        v = glossario.per_id(fonte) if fonte else None
        if v is not None:
            forme = ([v.ferrarese, v.principale_ferrarese] + list(v.varianti or [])
                     if direzione == "it-fe" else [v.italiano, v.principale_italiano])
        elif fonte in per_id:
            c = per_id[fonte]
            forme = [c.ferrarese if direzione == "it-fe" else c.italiano]
        else:
            esiti.append("falsa")
            continue
        dentro = set()
        for f in forme:
            dentro.update(normalizza.tokenizza_chiave(f or ""))
        mancano = [k for k in normalizza.tokenizza_chiave(testo) if k not in dentro]
        esiti.append("falsa" if mancano else "attestata")
    return esiti


def leggi_json(testo: str):
    """Come `leggiJsonIA`: il testo intero, poi fra la prima e l'ultima graffa."""
    testo = (testo or "").strip()
    a, b = testo.find("{"), testo.rfind("}")
    for candidato in (testo, testo[a:b + 1] if 0 <= a < b else ""):
        if not candidato:
            continue
        try:
            d = json.loads(candidato)
        except ValueError:
            continue
        if isinstance(d, dict) and isinstance(d.get("traduzione"), str):
            return d
    return None


# --- il confronto con il ferrarese vero --------------------------------------

def _parole(testo: str) -> list:
    from .glossario import forma_confrontabile
    return [k for k in (forma_confrontabile(t) for t in normalizza.tokenizza(testo or "")) if k]


def confronta(proposta: str, vera: str) -> dict:
    """`esatta` (a meno della grafia) e F1 sulle parole."""
    a, b = _parole(proposta), _parole(vera)
    if not a or not b:
        return {"esatta": False, "f1": 0.0}
    restanti = list(b)
    comuni = 0
    for p in a:
        if p in restanti:
            restanti.remove(p)
            comuni += 1
    precisione, richiamo = comuni / len(a), comuni / len(b)
    f1 = 0.0 if not comuni else 2 * precisione * richiamo / (precisione + richiamo)
    return {"esatta": a == b, "f1": round(f1, 3)}


# --- la chiamata --------------------------------------------------------------

def chiedi(modello: str, contesto_json: dict, token: str,
           indirizzo: str = None, attesa: float = 90.0) -> str:
    """Una chiamata a un'API compatibile con le chat completions di OpenAI
    (Gemini e OpenRouter lo sono). Restituisce il testo della risposta.

    Una risposta che non e' JSON con `choices` e' un errore con il suo testo
    (cosi' un servizio spento che risponde «OK» si vede subito)."""
    indirizzo = indirizzo or os.environ.get("PROVA_IA_INDIRIZZO") or INDIRIZZO_PREDEFINITO
    corpo = json.dumps({
        "model": modello, "temperature": 0, "max_tokens": 2000,
        "messages": [{"role": "system", "content": ISTRUZIONI_FRASE},
                     {"role": "user", "content": json.dumps(contesto_json, ensure_ascii=False)}],
    }).encode("utf-8")
    richiesta = urllib.request.Request(indirizzo, data=corpo, method="POST", headers={
        "Authorization": "Bearer " + token, "Content-Type": "application/json",
        "Accept": "application/json"})
    with urllib.request.urlopen(richiesta, timeout=attesa) as r:
        grezzo = r.read().decode("utf-8", "replace")
    try:
        dati = json.loads(grezzo)
        return dati["choices"][0]["message"]["content"] or ""
    except (ValueError, KeyError, IndexError, TypeError):
        raise ValueError("risposta inattesa del servizio: %r" % grezzo[:200])


def esegui(modelli: list, token: str, chiedi_fn=chiedi, pausa: float = 4.0,
           limite: int = None, stampa=print) -> dict:
    """La prova intera. `chiedi_fn` si sostituisce nei test."""
    from .cli import PERCORSI, _carica_regole, _analisi
    from .corpora import Corpus
    from .glossario import Glossario
    from .motore import Motore
    glossario = Glossario.da_file(PERCORSI["glossario"])
    completo = Corpus.da_file(PERCORSI["coppie"], PERCORSI["proverbi"])
    regole = _carica_regole()
    analisi = _analisi()
    indice = indice_voci(glossario, "it")
    frasi = [c for c in completo.coppie if c.varieta == VARIETA]
    if limite:
        frasi = frasi[:limite]
    righe = []
    for n, coppia in enumerate(frasi, 1):
        altre = [c for c in completo.coppie if c.id != coppia.id]
        corpus = Corpus(altre, completo.proverbi)
        motore = Motore(glossario, corpus, regole, None, italiano_analisi=analisi)
        risposta = motore.traduci(coppia.italiano)
        ctx = contesto(coppia.italiano, "it-fe", risposta, indice, altre)
        riga = {"id": coppia.id, "italiano": coppia.italiano, "vero": coppia.ferrarese,
                "motore": risposta.testo, "esito_motore": confronta(risposta.testo, coppia.ferrarese),
                "modelli": {}}
        for modello in modelli:
            try:
                testo = chiedi_fn(modello, ctx, token)
                proposta = leggi_json(testo)
                if proposta is None:
                    riga["modelli"][modello] = {"errore": "risposta non in JSON", "grezza": testo[:300]}
                else:
                    stati = controlla(proposta, "it-fe", glossario,
                                      altre + list(completo.proverbi))
                    riga["modelli"][modello] = {
                        "proposta": proposta["traduzione"],
                        "esito": confronta(proposta["traduzione"], coppia.ferrarese),
                        "false": stati.count("falsa"), "ipotesi": stati.count("ipotesi"),
                        "attestate": stati.count("attestata"),
                        "confidenza": proposta.get("confidenza"), "note": proposta.get("note", "")}
            except (urllib.error.URLError, OSError, KeyError, ValueError) as e:
                corpo = ""
                if isinstance(e, urllib.error.HTTPError):
                    try:
                        corpo = e.read().decode("utf-8", "replace")[:300]
                    except OSError:
                        corpo = ""
                riga["modelli"][modello] = {"errore": "%s %s" % (e, corpo)}
            if pausa:
                time.sleep(pausa)
        righe.append(riga)
        stampa("%d/%d %s" % (n, len(frasi), coppia.id))
    return {"frasi": righe, "riassunto": riassumi(righe, modelli)}


# --- la prova senza rete (0.64) ----------------------------------------------
#
# Quando nessun servizio gratuito e' disponibile (GitHub Models ritirato, il
# livello gratuito di Gemini negato al progetto del titolare), la prova si fa
# in due tempi: si **esportano** i contesti, senza il ferrarese vero, e un
# modello qualsiasi (un assistente, un agente, una persona) scrive una
# risposta per riga; poi si **importano** le risposte e si misura come sempre.
# Il ferrarese vero non esce mai dal repository: chi risponde vede solo quello
# che vedrebbe il modello del pannello.

def esporta_contesti(percorso: str, limite: int = None) -> int:
    """Scrive i contesti in JSONL {"frase", "contesto"}, senza il ferrarese
    vero, **in piu' file**: `percorso` con `-1`, `-2`, ... prima
    dell'estensione, uno per blocco di `blocchi_indipendenti`. Ogni file va
    dato a chi risponde **da solo**, senza gli altri. Restituisce il numero
    di frasi."""
    from .cli import PERCORSI
    from .corpora import Corpus
    veri = {c.italiano: c.ferrarese
            for c in Corpus.da_file(PERCORSI["coppie"], PERCORSI["proverbi"]).coppie}
    righe = []

    def registra(modello, ctx, token):
        righe.append({"frase": ctx["frase"], "contesto": ctx, "vero": veri[ctx["frase"]]})
        return ""
    esegui(["esporta"], "", chiedi_fn=registra, pausa=0, limite=limite,
           stampa=lambda *a: None)
    radice, estensione = os.path.splitext(percorso)
    for n, blocco in enumerate(blocchi_indipendenti(righe), 1):
        with io.open("%s-%d%s" % (radice, n, estensione), "w", encoding="utf-8") as f:
            for i in blocco:
                f.write(json.dumps({"frase": righe[i]["frase"],
                                    "contesto": righe[i]["contesto"]},
                                   ensure_ascii=False) + "\n")
    return len(righe)


def blocchi_indipendenti(righe: list) -> list:
    """Divide i contesti esportati in blocchi in cui **nessun contesto mostra
    la frase da indovinare di un altro** del blocco.

    Serve a chi risponde in blocco (un agente che legge un file intero): il
    pannello vede una frase alla volta, ma chi legge 52 contesti insieme
    trova la risposta di F0013 fra le frasi vicine di F0044. La prima prova
    senza rete del 2026-12-09 l'ha fatto, e il risultato e' stato buttato.
    Colorazione golosa del grafo dei conflitti: due frasi sono in conflitto
    se una compare (come italiano o come ferrarese vero) nel contesto
    dell'altra. Le righe sono quelle di `esporta_contesti`, con "vero".
    """
    def testo(r):
        return json.dumps(r["contesto"], ensure_ascii=False)
    n = len(righe)
    conflitti = [set() for _ in range(n)]
    for i in range(n):
        ti = testo(righe[i])
        for j in range(n):
            if i != j and (righe[j]["vero"] in ti):
                conflitti[i].add(j)
                conflitti[j].add(i)
    colore = {}
    for i in sorted(range(n), key=lambda k: -len(conflitti[k])):
        usati = {colore[j] for j in conflitti[i] if j in colore}
        c = 0
        while c in usati:
            c += 1
        colore[i] = c
    blocchi = {}
    for i in range(n):
        blocchi.setdefault(colore[i], []).append(i)
    return [blocchi[c] for c in sorted(blocchi)]


def risposte_da_file(percorso: str) -> dict:
    """(modello, frase) -> testo della risposta, da JSONL
    {"modello", "frase", "risposta"} (la risposta e' il testo grezzo, o un
    oggetto JSON gia' letto)."""
    out = {}
    with io.open(percorso, encoding="utf-8") as f:
        for riga in f:
            riga = riga.strip()
            if not riga:
                continue
            d = json.loads(riga)
            r = d["risposta"]
            out[(d["modello"], d["frase"])] = r if isinstance(r, str) else json.dumps(r, ensure_ascii=False)
    return out


def chiedi_da_file(risposte: dict):
    """Un `chiedi_fn` che legge le risposte importate."""
    def chiedi_fn(modello, ctx, token):
        if (modello, ctx["frase"]) not in risposte:
            raise KeyError("nessuna risposta di %s per %r" % (modello, ctx["frase"]))
        return risposte[(modello, ctx["frase"])]
    return chiedi_fn


def riassumi(righe: list, modelli: list) -> dict:
    def medie(esiti):
        esiti = [e for e in esiti if e]
        if not esiti:
            return {"frasi": 0}
        return {"frasi": len(esiti),
                "esatte": sum(1 for e in esiti if e["esatta"]),
                "f1_parole": round(sum(e["f1"] for e in esiti) / len(esiti), 3)}
    out = {"motore": medie([r["esito_motore"] for r in righe])}
    for m in modelli:
        risposte = [r["modelli"].get(m, {}) for r in righe]
        buone = [x for x in risposte if "esito" in x]
        s = medie([x["esito"] for x in buone])
        s["errori"] = len(risposte) - len(buone)
        s["parole_false"] = sum(x["false"] for x in buone)
        s["parole_ipotesi"] = sum(x["ipotesi"] for x in buone)
        s["parole_attestate"] = sum(x["attestate"] for x in buone)
        # Sulle stesse frasi: quante volte il modello fa meglio del motore.
        meglio = peggio = 0
        for r in righe:
            x = r["modelli"].get(m, {})
            if "esito" in x:
                if x["esito"]["f1"] > r["esito_motore"]["f1"]:
                    meglio += 1
                elif x["esito"]["f1"] < r["esito_motore"]["f1"]:
                    peggio += 1
        s["meglio_del_motore"], s["peggio_del_motore"] = meglio, peggio
        out[m] = s
    return out


def come_markdown(esito: dict, data: str) -> str:
    r = esito["riassunto"]
    righe = ["# Prova dell'IA del %s" % data, "",
             "Frasi parallele del cittadino, una lasciata fuori alla volta "
             "(`sorgenti/traduttore/prova_ia.py`). Esatte e F1 a meno della grafia.", "",
             "| chi | frasi | esatte | F1 parole | meglio / peggio del motore | parole false | ipotesi | errori |",
             "|---|---|---|---|---|---|---|---|"]
    m = r["motore"]
    righe.append("| motore | %s | %s | %s | | | | |" % (m.get("frasi"), m.get("esatte"), m.get("f1_parole")))
    for nome, s in r.items():
        if nome == "motore":
            continue
        righe.append("| %s | %s | %s | %s | %s / %s | %s | %s | %s |" % (
            nome, s.get("frasi"), s.get("esatte"), s.get("f1_parole"),
            s.get("meglio_del_motore"), s.get("peggio_del_motore"),
            s.get("parole_false"), s.get("parole_ipotesi"), s.get("errori")))
    for nome in r:
        if nome == "motore":
            continue
        primo = next((f["modelli"][nome].get("errore") for f in esito["frasi"]
                      if "errore" in f["modelli"].get(nome, {})), None)
        if primo:
            righe.append("")
            righe.append("Primo errore di %s: %s" % (nome, primo[:400]))
    righe += ["", "## Frase per frase", ""]
    for f in esito["frasi"]:
        righe.append("- **%s** %s  \n  vero `%s` · motore `%s` (F1 %s)" % (
            f["id"], f["italiano"], f["vero"], f["motore"], f["esito_motore"]["f1"]))
        for nome, x in f["modelli"].items():
            if "esito" in x:
                righe.append("  · %s `%s` (F1 %s, false %s)" % (nome, x["proposta"], x["esito"]["f1"], x["false"]))
            else:
                righe.append("  · %s: errore %s" % (nome, x.get("errore", "")[:160]))
    return "\n".join(righe) + "\n"


def salva(esito: dict, cartella: str, data: str) -> list:
    os.makedirs(cartella, exist_ok=True)
    j = os.path.join(cartella, "prova-ia-%s.json" % data)
    m = os.path.join(cartella, "prova-ia-%s.md" % data)
    with io.open(j, "w", encoding="utf-8") as f:
        json.dump(esito, f, ensure_ascii=False, indent=1)
        f.write("\n")
    with io.open(m, "w", encoding="utf-8") as f:
        f.write(come_markdown(esito, data))
    return [j, m]
