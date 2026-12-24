---
titolo: Da dove si riparte
versione: 0.67
data: 2026-12-24
---

# Da dove si riparte

Questo file serve a riprendere il lavoro **da una chat nuova, o da un'altra IA,
avendo solo GitHub**. Niente di quello che serve sta in una conversazione o su
un computer: sta qui e nei file che questo indica. Chi chiude una sessione di
lavoro aggiorna la sezione 2 e la 3; un test (`TestRipartire`) fallisce se la
versione scritta in testa non e' quella del codice.

## 1. Che cosa leggere, in che ordine

| file | che cosa dice |
|---|---|
| questo | lo stato di oggi, che cosa aspetta chi, come si lavora, le trappole note |
| `AGENTS.md` | **le regole** (§1 nessuna risposta senza fonte, §2 rete, §3 controlli prima di finire, §4 bis correzioni, §6 domande aperte con lo stato di ognuna) |
| `CONTRIBUTING.md` | rami, pull request, versione, file generati |
| `REGISTRO.md` | ogni versione con il perche', dalla piu' recente |
| `README.md` | che cosa fa il traduttore e come e' fatto |
| `dati/*/README.md` | ogni cartella di dati spiega i suoi file |
| `misure/prova-ia/README.md` | quanto vale l'IA, misurato |

I due repository sono `pietrofabbri/traduttore-ferrarese` (questo: motore,
dati, sito su GitHub Pages) e `pietrofabbri/ascolto-ferrarese` (il fratello:
legge i dati di questo a un commit fissato nel suo file `FRATELLO`).

## 2. Lo stato al 2026-12-24 (versione 0.67)

**Il titolare** e' Pietro Fabbri. **L'obiettivo** (2026-10-08): un punto di
accesso a tutta la conoscenza disponibile sul ferrarese, con verifica umana a
campione e la minima possibile. **Il modo di lavorare** che ha chiesto: l'IA
sceglie da sola costo e beneficio, lavora in autonomia, e la documentazione
deve bastare a chiunque riparta (questo file).

**Chi unisce le pull request: una discrepanza da decidere.** `CONTRIBUTING.md`
§2 e §6 dicono che Claude non unisce le proprie pull request e che unisce il
titolare. In pratica, dal 2026-10-08 al 2026-12-09, le sessioni di Claude
hanno unito le proprie pull request a CI verde, leggendo cosi' il «procedi
pure» del titolare. La regola scritta e' quella di `CONTRIBUTING.md`; se il
titolare vuole che resti la pratica, lo scrive lui in `CONTRIBUTING.md`. Finche'
non lo fa, una sessione nuova chiede al titolare prima di unire.

Che cosa c'e':

- **Il traduttore** deterministico italiano↔ferrarese: glossario (19.075 voci:
  19.073 del cittadino, 2 del centrale; 3.558 `D` documentate, 15.517 `I`
  lette da una fonte), 1.162 forme verbali, 58 frasi parallele (52 del
  cittadino), 28 proverbi, regole dichiarate. Dall'italiano risponde solo il
  **cittadino** (0.59). Ogni parola dice da dove viene; quello che non sa resta
  un buco dichiarato. Il motore e' in Python (`sorgenti/traduttore/`) e in
  JavaScript nella pagina (`sorgenti/modello.html`): devono dire le stesse
  cose (`prove/controlla_equivalenza.py`).
- **Il sito** (47 pagine generate in `web/`, pubblicate da GitHub Pages a ogni
  unione su `main`): traduttore, glossario, frasi, suoni, regole, verifica a
  campione, **revisione** («Contribuisci»).
- **Le correzioni**: dalla pagina del traduttore («Invia» apre una
  segnalazione su GitHub con il token del browser; «Copia» dà una riga JSON che
  si importa a mano). 13 archiviate: 6 applicate e 6 respinte (Vittoria
  Colombani, Villanova di Denore, varieta' centrale) e **X0013 del titolare**
  («ciao come stai?» → «ciao cùm stàt?», cittadino) **da verificare**: entra
  quando un secondo parlante concorda (soglia 2, `dati/correzioni/soglie.json`).
- **La revisione** comincia da «Prima queste» (le 40 domande con valore atteso
  piu' alto, 0.61) e, per chi scrive, da «Le parole frequenti che mancano».
- **Il pannello IA** nella pagina del traduttore (0.60): chiama Anthropic con
  la chiave **personale** di chi lo usa (a pagamento, per scelta: niente server
  e niente costi per il progetto); la pagina controlla ogni parola che il
  modello dice attestata.
- **La misura dell'IA** (0.64): Claude Sonnet 14 frasi esatte su 52 contro 12
  del motore, 0 fonti inventate. Guadagno piccolo: **non** si preparano
  risposte dell'IA da far confermare ai parlanti.
- **La voce sintetica** (0.66): la `c` in fondo alla parola e' dolce (`vèc`),
  come dice il titolare, parlante nativo; i dodici suoni sono rifatti con la `r`
  italiana. Nessun orecchio umano li ha ancora giudicati.
- **Il fratello** `ascolto-ferrarese` e' alla 0.4.2 (2026-12-22) e legge questo
  repository alla 0.65 (commit 4464c0d). Il viaggio suono → grafia → suono tiene
  27 trascrizioni su 28 (96%). C'e' una prima forma del **vincolo di lessico**
  con l'astensione: contiene 317 parole su 385 delle frasi vere (82%). In una
  **simulazione senza audio**, con un suono sbagliato, su quelle parole ne
  ritrova il 18%, si astiene sul 63% e sbaglia il 19%: una parola alla volta non
  basta, manca il contesto della frase. Protocollo e scheda per registrare sono
  pronti in `registrazioni/`; audio, nessuno. I giudizi del titolare su 40
  femminili stanno in `prove/giudizi_femminili.jsonl`.
- **I numeri dei controlli**: 505 test, `verifica` 0 errori e 32 avvisi,
  equivalenza 0 divergenze.

## 3. Che cosa aspetta, e chi

**Solo una persona puo' farlo** (l'IA non deve inventarlo):

1. **Risposte dei parlanti** nella pagina «Contribuisci», a cominciare da
   «Prima queste»: e' il collo di bottiglia di tutto il progetto.
2. **Un secondo parlante del cittadino** per X0013 (o per qualunque
   correzione).
3. **Il campo «luogo» della correzione X0013** dice `pietrofabbri/2b`: sembra
   un valore finito per sbaglio nelle impostazioni della pagina. Il titolare
   dice qual e' il luogo giusto; si corregge con una nuova riga, non a mano.
4. **Provare «Invia»** dalla pagina con un token GitHub nuovo (mai provato dal
   vivo).
5. **Le domande aperte di `AGENTS.md` §6** che sono decisioni: le parole
   funzionali (punto 8), i permessi delle fonti da documentare (punto 10), chi
   giudica le varieta' che il titolare non parla (punto 11c).
6. **Piccole pulizie su GitHub**: il ramo `claude/prova-ia-debug` e' rimasto
   (l'IA dal container non puo' cancellare rami: lo fa il titolare dalla
   pagina *Branches*).

**L'IA puo' farlo** quando non ci sono risposte nuove (in ordine di utilita'):

1. Importare e promuovere le correzioni che arrivano (`AGENTS.md` §4 bis).
2. Riallineare il fratello quando i dati qui cambiano (§4 di questo file).
   **Da fare dopo l'unione della 0.66**: portare `FRATELLO` al commit nuovo. I
   dati contati dal patto non cambiano e i suoi test passano (provato il
   2026-12-24). Una cosa va corretta di la': `suona`, in
   `prove/lessico_del_fratello.py`, spezza le parole su `qu` e legge il pezzo
   prima come una parola intera. Con la `c` in fondo dolce sbaglia quattro forme
   (`acquaron`, `acquavita`, `adacquar`, `dacquar`), dove la `c` e' dura.
3. Rifare la misura dell'IA quando ci saranno frasi d'uso comune risposte dai
   parlanti (`misure/prova-ia/README.md`).
4. Le «Letture piu' dubbie» (31) si chiudono con i parlanti, non da sole.

## 4. Come si lavora (le istruzioni pratiche)

```bash
git clone https://github.com/pietrofabbri/traduttore-ferrarese
cd traduttore-ferrarese
git checkout -b claude/<argomento>          # mai su main
export PYTHONPATH=sorgenti
```

**Prima di aprire la pull request**, tutto quello di `AGENTS.md` §3. In pratica:

```bash
python3 -m traduttore.cli impara        # se hai toccato dati/ (regole.json)
python3 -m traduttore.cli web           # sempre, se cambia motore, dati o pagina
python3 -m unittest discover -s prove   # guarda il codice d'uscita, non la coda
python3 prove/controlla_equivalenza.py
python3 -m traduttore.cli verifica
python3 prove/scanner.py
```

**Una versione nuova** (quando cambiano comportamento o dati; non per i soli
documenti) tocca insieme: `pyproject.toml`, `sorgenti/traduttore/__init__.py`,
la frontmatter di `README.md` e di `REGISTRO.md`, e la testa di questo file.
In `REGISTRO.md` una voce `## 0.xx — AAAA-MM-GG · titolo` prima della
precedente, con **Perché.**, l'elenco dei cambiamenti e una riga
`**Verifiche.** N test (erano M): ...` (i test leggono questa forma). Se il
numero di test cambia, anche le righe `# N test` di `README.md` e
`AGENTS.md`. Se cambia il glossario, la voce dichiara «conta **N locuzioni** e
**M parole singole**».

**Pull request e unione**, con `gh`:

```bash
git push -u origin claude/<argomento>
gh api repos/pietrofabbri/traduttore-ferrarese/pulls \
  -f title="0.xx: ..." -f head=claude/<argomento> -f base=main -f body="..."
# la CI «Verifica» (con le mutazioni) dura 20-30 minuti
gh api repos/pietrofabbri/traduttore-ferrarese/commits/claude/<argomento>/check-runs \
  --jq '.check_runs[]|.name+" "+.status+" "+(.conclusion//"")'
# l'unione: vedi la sezione 2 («Chi unisce le pull request»)
gh api -X PUT repos/pietrofabbri/traduttore-ferrarese/pulls/<N>/merge -f merge_method=merge
```

Dopo l'unione GitHub Pages ripubblica il sito da solo (workflow «Pagine»).

**Riallineare il fratello** (`ascolto-ferrarese`): nel suo file `FRATELLO` il
commit completo di questo repository; in `prove/controlla_accoppiamento.py` il
`PATTO` (righe del glossario e delle coppie); nel suo `README.md` i numeri.
Poi `python3 prove/controlla_accoppiamento.py`, i suoi due test, pull request.

**Le correzioni incollate in chat** (una riga JSON da «Copia»):

```bash
python3 -m traduttore.cli correzioni importa FILE --origine "incollata in chat dal titolare il AAAA-MM-GG"
python3 -m traduttore.cli correzioni promuovi
```

## 5. Le trappole note

Ognuna e' costata almeno un errore; sono scritte perche' non si ripetano.

- **`... | tail` nasconde il codice d'uscita** dei test: una volta e' passato
  un commit con un test rosso. Si salva l'uscita in un file e si guarda `$?`.
- **La CI dura 20-30 minuti** (le mutazioni). Non si unisce prima del verde.
- **Le mutazioni si provano nella CI**, non nel container cloud: serve la pagina
  di Wikiquote, che il proxy del container blocca. Dalla 0.67 il controllo si
  ferma e lo dice, invece di dare un risultato finto.
- **`espeak-ng` non avvisa quando una variante non esiste**: suona la voce di
  base. Si scrive il nome del file della variante (`it+antonio`), maiuscole
  comprese: il Mac non le distingue, Linux si'.
- **Nomi di prodotti e servizi presi a memoria invecchiano.** GitHub Models e'
  stato ritirato il 2026-07-30 e rispondeva ancora «OK» con HTTP 200; il
  modello predefinito era un nome superato. Si controlla la documentazione del
  giorno prima di scrivere un nome nel codice, e si controlla la **risposta**,
  non il codice HTTP.
- **Il livello gratuito di Gemini non e' disponibile** per il progetto Google
  del titolare (AI Studio chiede la fatturazione, 2026-12-09). Il titolare non
  vuole chiavi a pagamento per il progetto: per misurare l'IA c'e' la prova
  senza rete (`prova-ia --esporta` / `--risposte`).
- **Un'IA che legge molti contesti insieme copia le risposte** da un contesto
  all'altro: la prima misura senza rete e' stata buttata. I contesti si danno
  a blocchi indipendenti, un agente per blocco.
- **Dal container cloud non si scaricano gli artifact** delle Actions (blob
  storage bloccato dal proxy) e non si cancellano rami: i risultati si leggono
  dai log del job (`gh api .../actions/jobs/<id>/logs`) o dal riepilogo del
  run.
- **`dati/regole.json` e `web/` sono generati**: un conflitto su di loro si
  risolve rigenerando, mai a mano; la CI fallisce se `regole.json` non e'
  quello che i dati producono.
- **I codici di `espeak-ng` non sono l'IPA**, e un codice sbagliato non da'
  errore: `r` e' la r inglese (l'italiana e' `R`). Si chiede al programma che
  cosa dice con `--ipa`, non si guarda il file prodotto. `N` e' la n di «anche»
  e non la «gn»: `voce.py` lo usa ancora per /ɲ/, e va corretto prima di far
  suonare una parola con quel suono (oggi nessuna).
- **Python e JavaScript** fanno lo stesso motore: una regola cambiata in uno
  solo dei due e' un errore che `controlla_equivalenza.py` trova.
- **La rete nelle pagine**: due sole chiamate ammesse, marcate
  `RETE-DICHIARATA` (`AGENTS.md` §2). Una terza fa fallire CI e test.

## 6. Il messaggio per ripartire

Da incollare in una chat nuova (con accesso ai due repository GitHub):

> Lavori al progetto del traduttore ferrarese, repository GitHub
> `pietrofabbri/traduttore-ferrarese` e `pietrofabbri/ascolto-ferrarese`.
> Clona il primo, leggi `RIPARTIRE.md` e poi `AGENTS.md`, e riparti dallo
> stato scritto li'. Valuta tu costi e benefici, lavora su un ramo
> `claude/...` con una pull request, e alla fine aggiorna
> `RIPARTIRE.md` (stato e cose in attesa) perche' la prossima chat possa
> ripartire solo da GitHub. Io valido a campione.
