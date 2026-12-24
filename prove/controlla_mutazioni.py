#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Le mutazioni: i test devono prenderle tutte, non qualcuna.

Un test puo' essere vero, passare, e non guardare niente. Il modo per accorgersene
non e' leggerlo, e' rompere il codice apposta e vedere se qualcuno se ne accorge:
qui si prende `raccolta/da_modi.py`, che decide quali frasi della pagina
entrano in `dati/coppie.jsonl`, e si cambiano una alla volta otto decisioni. Ogni
mutazione deve far fallire almeno un test.

**Perche' un solo file, e non tutto il codice.** Il file scelto e' quello che
scrive: un suo difetto non si vede nei dati, perche' i dati sono gia' scritti
bene, e la difetta si vedrebbe solo alla prossima esecuzione, quando ormai la
riga sbagliata e' dentro `coppie.jsonl` e nessuno la riconosce. Il resto del
codice ha altri controlli che parlano dei suoi numeri.

**Perche' tutta la suite e non una classe sola.** Una prima versione di questo
file girava una sola classe di test e concludeva che due regole non fossero
protette: era il banco a essere parziale, non i test a essere ciechi. Le due
regole erano prese, da un'altra classe. Un controllo che misura meno di quello
che dichiara produce un difetto che sembra un difetto del codice, e questo
programma non accetterebbe un simile scambio.

**Prima si gira la suite sul codice intatto.** Fino alla 0.66 non succedeva, e
una prova di quel tipo non vale: il 2026-12-24, in un container, un test era
gia' rosso per un motivo che non c'entrava (una voce di `espeak-ng`) e la pagina
di Wikiquote non c'era, quindi i test che guardano `da_modi.py` si saltavano
tutti. Ogni mutazione risultava «presa», da un test che non la guardava. Ora il
controllo non parte senza la pagina, non parte da una suite rossa, e conta solo
i test che si rompono **per** la mutazione, in una suite lunga quanto quella di
partenza.

Il controllo **non indovina**: se un pattern smette di corrispondere, o se una
mutazione sopravvive, esce con 1 e lo dice. E non parte con un file tracciato
gia' modificato, perche' riscrive proprio un file tracciato e un'interruzione
li' perderebbe lavoro: il riscatto e' che `git diff` resta leggibile per
ricostruire. I file non tracciati non lo fermano, perche' questo programma non li
tocca e non puo' perderli.

Costo dichiarato: una suite completa per mutazione, piu' quella di partenza. Costa una ventina di minuti, ed e'
percio' questo controllo sta fra le prove e non in ogni giro dei test.
"""
import glob
import hashlib
import io
import os
import re
import shutil
import subprocess
import sys
import time

RADICE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SORGENTE = os.path.join(RADICE, "raccolta", "da_modi.py")
SUITE = "prove.test_traduttore"
COPIA = SORGENTE + ".prima_delle_mutazioni"
# La pagina che `da_modi.py` legge. Non e' tracciata: senza, i test che lo
# guardano si saltano, e una suite che salta quei test non prende niente.
GREZZO = os.path.join(RADICE, "raccolta", "grezzi", "wikt",
                      "modi_di_dire_ferraresi.html")

# Le otto mutazioni: ogni nome dice che decisione e' stata rotta, non che
# riga e' stata toccata. Una decisione senza nome e' un commento.
MUTAZIONI = [
    ("il corsivo torna a essere preso per il ferrarese",
     '            trovate.append({"ferrarese": ferrarese, "letterale": letterale,',
     '            trovate.append({"ferrarese": letterale or ferrarese, '
     '"letterale": letterale,'),
    ("il lettore conta tutti i <dd>, annidati compresi",
     "    esterni, profondita, inizio = [], 0, None",
     '    esterni = re.findall(r"<dd\\b[^>]*>", segmento)\n'
     "    return esterni\n"
     "    esterni, profondita, inizio = [], 0, None"),
    ("un elenco lontano viene preso per il modo di dire",
     '    if chiusura < 0 or prima[chiusura + len("</ul>"):].strip():',
     '    if chiusura < 0:'),
    ("il tipo torna ad essere quello di prima",
     'TIPO = "narrativa"',
     'TIPO = "attestato"'),
    ("una voce senza traduzione letterale entra fra le nuove",
     '        if not voce["letterale"]:',
     "        if False:"),
    ("la nota che dichiara da dove viene la traduzione sparisce",
     "    nota = NOTA\n",
     '    nota = ""\n'),
    ("le righe della pagina si dichiarano verificate da un parlante",
     '        "attendibilita": "I",',
     '        "attendibilita": "D",'),
    ("la varieta' e' indovinata invece che dichiarata",
     '        "varieta": varieta,',
     '        "varieta": "centrale",'),
]


def _albero_sporco():
    """I file tracciati che non sono come git li tiene.

    Restituisce la stringa, vuota se l'albero e' pulito, e `None` se git non ha
    risposto: in quel caso non si puo' affermare che l'albero sia pulito, e
    questa funzione non ha niente da dire. Il `None` non si confonde con
    «albero pulito» perche' il chiamante lo tratta come un motivo per fermarsi:
    una guardia che, quando non sa, risponde «va tutto bene» non e' una guardia.
    `--untracked-files=no` perche' questo controllo riscrive
    `raccolta/da_modi.py` e nient'altro, quindi un file nuovo non tracciato non
    e' a rischio e non deve impedire la misura.
    """
    esito = subprocess.run(["git", "status", "--porcelain",
                            "--untracked-files=no"],
                          cwd=RADICE, capture_output=True, text=True)
    if esito.returncode != 0:
        return None
    return esito.stdout.strip()


def _via_cache() -> None:
    for cartella in glob.glob(os.path.join(RADICE, "**", "__pycache__"),
                              recursive=True):
        shutil.rmtree(cartella, ignore_errors=True)


def _impronta(percorso: str) -> str:
    with open(percorso, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def _leggi(uscita: str) -> dict:
    """Che cosa ha detto una suite: quanti test, quanti saltati, quali rotti."""
    eseguiti = re.search(r"^Ran (\d+) tests?", uscita, re.M)
    saltati = re.search(r"\bskipped=(\d+)", uscita)
    return {"eseguiti": int(eseguiti.group(1)) if eseguiti else 0,
            "saltati": int(saltati.group(1)) if saltati else 0,
            "rotti": [riga.split(": ", 1)[1] for riga in uscita.splitlines()
                      if riga.startswith(("FAIL: ", "ERROR: "))]}


def _suite() -> dict:
    _via_cache()
    esito = subprocess.run(
        [sys.executable, "-m", "unittest", SUITE],
        cwd=RADICE, capture_output=True, text=True,
        env=dict(os.environ, PYTHONPATH="sorgenti"))
    _via_cache()
    return _leggi(esito.stderr or "")


def _perche_non_vale(partenza: dict) -> str:
    """Perche' da questa suite di partenza non si puo' misurare, o `''`."""
    if not partenza["eseguiti"]:
        return "la suite non e' partita sul codice intatto"
    if partenza["rotti"]:
        return ("la suite e' gia' rossa sul codice intatto, e un test gia' "
                "rosso «prenderebbe» ogni mutazione:\n  %s"
                % "\n  ".join(partenza["rotti"]))
    return ""


def _giudica(partenza: dict, dopo: dict) -> tuple:
    """(esito, test): `preso`, `sopravvissuta` o `non misurata`.

    Presa vuol dire che un test **verde prima** adesso e' rosso, in una suite
    che ha eseguito gli stessi test. Se ne ha eseguiti altrettanti non e' detto
    che siano gli stessi, ma se sono di meno, o se ne salta di piu', la suite
    si e' rotta e non ha guardato.
    """
    if (dopo["eseguiti"], dopo["saltati"]) != (partenza["eseguiti"],
                                               partenza["saltati"]):
        return "non misurata", ""
    nuovi = [t for t in dopo["rotti"] if t not in partenza["rotti"]]
    return ("preso", nuovi[0].split()[0]) if nuovi else ("sopravvissuta", "")


def _scrivi(testo: str) -> None:
    with io.open(SORGENTE, "w", encoding="utf-8", newline="\n") as f:
        f.write(testo)


def main() -> int:
    if not os.path.exists(SORGENTE):
        print("non c'e' %s: questo controllo non ha niente da dire e non puo' "
              "passare." % SORGENTE)
        return 1
    sporco = _albero_sporco()
    if sporco is None:
        print("git non ha risposto e questo controllo non puo' sapere se "
              "l'albero e' pulito. Su un albero pulito riscrive un file "
              "tracciato: senza questa certezza non parte.")
        return 1
    if sporco:
        print("ci sono file tracciati gia' modificati e non committati:")
        print(sporco)
        print(" questo controllo riscrive un file tracciato: con modificazioni "
              "non committate un'interruzione perderebbe lavoro.")
        return 1

    if not os.path.exists(GREZZO):
        print("non c'e' %s: i test che guardano `da_modi.py` si saltano, e una "
              "suite che li salta non puo' prendere niente. Si scarica con il "
              "comando di `.github/workflows/verifica.yml`."
              % os.path.relpath(GREZZO, RADICE))
        return 1
    partenza = _suite()
    problema = _perche_non_vale(partenza)
    if problema:
        print("PROVA NON VALIDA: %s" % problema)
        return 1
    print("codice intatto: %d test verdi, %d saltati"
          % (partenza["eseguiti"] - partenza["saltati"], partenza["saltati"]),
          flush=True)

    with io.open(SORGENTE, encoding="utf-8") as f:
        originale = f.read()
    prima = _impronta(SORGENTE)

    non_agganciate, sopravvissute, prese, non_misurate = [], [], [], []
    try:
        for nome, vecchio, nuovo in MUTAZIONI:
            if originale.count(vecchio) != 1:
                non_agganciate.append(nome)
                print("%-58s NON AGGIANCATO" % nome[:58])
                continue
            _scrivi(originale.replace(vecchio, nuovo))
            dopo = _suite()
            _scrivi(originale)
            esito, chi = _giudica(partenza, dopo)
            if esito == "preso":
                prese.append(nome)
                print("%-58s PRESO da %s" % (nome[:58], chi), flush=True)
            elif esito == "sopravvissuta":
                sopravvissute.append(nome)
                print("%-58s NON PRESO: nessun test se ne e' accorto" %
                      nome[:58], flush=True)
            else:
                non_misurate.append(nome)
                print("%-58s NON MISURATA: %d test e %d saltati, prima %d e %d"
                      % (nome[:58], dopo["eseguiti"], dopo["saltati"],
                         partenza["eseguiti"], partenza["saltati"]),
                      flush=True)
    finally:
        _scrivi(originale)
        _via_cache()
        if os.path.exists(COPIA):
            os.remove(COPIA)

    if _impronta(SORGENTE) != prima:
        print("\nATTENZIONE: %s non e' stato ripristinato come era. Il file "
              "e' in git: controlla `git diff` prima di fare qualcos'altro."
              % os.path.relpath(SORGENTE, RADICE))
        return 1

    print()
    print("%d mutazioni, %d prese, %d sopravvissute, %d non agganciate, "
          "%d non misurate"
          % (len(MUTAZIONI), len(prese), len(sopravvissute),
             len(non_agganciate), len(non_misurate)))
    if sopravvissute:
        print("Una mutazione sopravvissuta vuol dire che la regola e' vera "
              "sulla carta e non guardata dai test.")
        for nome in sopravvissute:
            print("  %s" % nome)
    if non_agganciate:
        print("Un pattern che non aggancia vuol dire che il controllo ha "
              "smesso di guardare il codice: va riagganciato, non rimosso.")
        for nome in non_agganciate:
            print("  %s" % nome)
    if non_misurate:
        print("Una mutazione non misurata vuol dire che la suite non e' "
              "arrivata in fondo: rompe il file, non la decisione, e va "
              "riscritta.")
    if len(prese) == len(MUTAZIONI):
        print("Ogni decisione rotta e' stata presa da un test. Il file e' "
              "stato ripristinato.")
    return 0 if len(prese) == len(MUTAZIONI) else 1


if __name__ == "__main__":
    sys.exit(main())