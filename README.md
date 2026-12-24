---
titolo: Traduttore italiano-ferrarese
versione: 0.67
data: 2026-12-05
autore: progetto «I cinque duchi»
---

> **Per riprendere il lavoro da una chat nuova o da un'altra IA**: `RIPARTIRE.md`.

# Traduttore italiano &ndash; ferrarese

Un traduttore fra l'italiano e il **ferrarese**, costruito per il gioco
«I cinque duchi» e per chi vuole imparare la lingua di Ferrara.

La caratteristica di questo progetto non e' che traduce bene. E' che **quando
non sa, dice che non sa**, e dice anche *perche'* non lo sa e *che cosa
servirebbe* per saperlo. Con 17370 voci in un glossario, tutte di una sola
varieta' e quasi tutte da tre vocabolari (Ferri 1889, Bigoni, Musacchi), questa
e' la proprieta' piu' importante che ha.

## Come si usa

```bash
export PYTHONPATH=sorgenti

python3 -m traduttore.cli traduci "non c'è pane"
python3 -m traduttore.cli traduci "brisa" --direzione fe-it
python3 -m traduttore.cli cerca magnar
python3 -m traduttore.cli varieta
python3 -m traduttore.cli pronuncia magnar
python3 -m traduttore.cli voce magnàr
python3 -m traduttore.cli voci
python3 -m traduttore.cli audio
python3 -m traduttore.cli proposte
python3 -m traduttore.cli stato
python3 -m traduttore.cli campione
python3 -m traduttore.cli buchi
python3 -m traduttore.cli copertura
python3 -m traduttore.cli verifica
python3 -m traduttore.cli impara
python3 -m traduttore.cli web
```

E la pagina: `python3 -m traduttore.cli web` scrive `web/index.html`, che si
apre con un doppio clic e funziona **senza connessione**. Nessun account,
nessun server, nessuna richiesta di rete. Su GitHub la pubblica il workflow
`pagine.yml`.

`buchi` non e' un controllo e non fallisce mai: qui non c'e' niente da
correggere, c'e' solo da sapere. Stampa quello che il progetto **sa di non
sapere**, con il numero accanto e il motivo per cui quel numero non si riduce
da solo — «17346 voci su 17370 senza trascrizione IPA» e' una frase che qualcuno
puo' correggere lunedi', «non abbiamo le trascrizioni IPA» e' una frase che
resta vera per sempre. Gli stessi numeri compaiono sotto «E che cosa non sa»
nella pagina.

`copertura` dice **quanto italiano copre il glossario**: è il numero che
`buchi` non dà, perché `buchi` sa quello che il progetto *sa* di non sapere,
mentre `copertura` sa quello che il progetto *non sapeva di non sapere*. Il
metro sono i **lemmi** dell'ItWaC (Baroni 2009, licenza MIT): oggi **38,6%**
dei lemmi italiani frequenti sono coperti. Le parole mancanti sono elencate in
`dati/da_verificare/lacune.md`, con quello che la ricerca online ha trovato e
quello che non ha trovato. Senza quei file il comando dice che mancano e non
stampa un numero: meglio nessun numero che un numero sbagliato.

Una voce con piu' resi si trova da **ciascuno** dei suoi resi: il Ferri scrive
«Maladir → Maledire, esacràre», e chi cerca «maledire» trova la voce, come chi
cerca «esacràre». Si divide su virgola e punto e virgola, non sugli spazi:
«con calma» si trova con «con calma» e non con «calma», che e' un'altra voce.

`cerca` guarda **in entrambi i lati** per default, e dice da quale lato ha
trovato la parola. Serve a due persone diverse: a chi scrive una frase e cerca
la parola italiana, e a chi ha davanti un vocabolario dell'Ottocento e cerca
cosa vuol dire una parola ferrarese. Con `--direzione it-fe` o `--direzione
fe-it` si guarda un lato solo.

E se non e' una parola ma un **proverbio**, `cerca` lo trova lo stesso: prova
la forma dei libri, quella che si dice e il significato, e stampa le tre cose
insieme al fonte. Un proverbio non e' una voce e non si presenta come tale.

```bash
python3 -m traduttore.cli cerca "lupo non mangia di lupo"
python3 -m traduttore.cli traduci "a braccia aperte"   # a brazz avèrti
```

## Il sito: quarantasette pagine invece di una da sei megabyte

La pagina era **una sola** e pesava **6,2 megabyte**. Di quelli, il 99,2% era il
blocco dei dati e l'87,5% era il glossario: la pagina che serve solo a leggere
i numeri del progetto doveva scaricare un vocabolario.

Ora il sito è ramificato, e ogni pagina porta dentro quello che le serve.

**Dalla 0.43 il blocco dati di ogni pagina è compresso** (DEFLATE in base64) e la
pagina lo decomprime da sola quando si apre, con un decompressore scritto dentro la
pagina: niente librerie esterne e niente rete, quindi si apre anche come file dal
disco. La pagina del traduttore è passata da 2,9 MB a 0,6 MB, e il tetto di 3 MB
corrisponde ora a circa 12 MB di dati: il glossario può crescere di quattro volte
prima che serva un'altra soluzione. I dati leggibili restano in `dati/`; quelli di una
pagina si leggono con `dati_della_pagina` in `sorgenti/costruisci_web.py`, e
`prove/controlla_equivalenza.py` controlla che la pagina decomprima il suo blocco
esattamente come Python.

| pagina | cosa c'è | peso |
|---|---|---|
| `index.html` | i numeri, i buchi dichiarati, la strada per le altre pagine | **123 KB** |
| `traduttore.html` | il traduttore, con il glossario ridotto ai campi che usa, compresso | 0,6 MB (tetto: 3 MB) |
| `glossario.html` | l'indice delle fette | 111 KB |
| `glossario-01.html` … `-39.html` | una fetta di 500 voci, con ricerca dentro | ~110 KB |
| `frasi.html` | coppie parallele e proverbi | 146 KB |
| `suoni.html` | le cinque varietà e i suoni | 143 KB |
| `regole.html` | le regole del ferrarese, con la fonte su ognuna | 130 KB |
| `verifica.html` | la verifica a campione: le voci estratte da giudicare | 166 KB |
| `revisione.html` | la revisione, aperta a tutti: «si dice così?» e «traduci tu» | 200 KB |

In tutto 47 pagine e 8,6 MB; `python3 -m traduttore.cli web` stampa i pesi
veri ogni volta, e quelli valgono piu' di questa tabella.

**Perché il glossario è a fette.** Potare i campi aiuta ma non basta: la misura
dice che i dati sono distribuiti e nessun campo, da solo, toglie il peso
principale. Su 5,6 megabyte, togliere `note` e `fonte` insieme fa risparmiare
il 27%. L'unica cosa che funziona è **spostare il peso in più pagine**, ognuna
con la sua. In più i dati viaggiano in forma compatta — i nomi dei campi si
dicono una volta sola invece di 17370 — e da soli fanno risparmiare il 23%.

**Il limite, dichiarato.** La ricerca guarda **solo la fetta aperta**. Una
parola che cominci con un'altra lettera è in un'altra pagina, e la pagina lo
dice: «nessuna voce corrisponde **in questa fetta**» con la barra delle lettere
subito sotto. È il prezzo della divisione, e un prezzo che si dichiara è
preferibile a una pagina da 6 megabyte che si scopre lentamente.

**Le lettere sono uniche.** La barra mostra `1. A`, `2. A–B`, `3. B–C`, e non
una lettera sola: la prima versione mostrava `A A B C C D D`, cioè due voci
diverse che portavano da due parti diverse. Il numero della fetta è l'unica
parte che non si può ripetere, quindi c'è sempre.

```bash
python3 -m traduttore.cli web     # genera tutte le pagine e stampa i pesi
```

## Le correzioni: si inviano con un pulsante, entrano con un margine

Sotto ogni traduzione la pagina ha **«La traduzione è sbagliata? Correggila»**: la
frase giusta, se si vuole la pronuncia IPA fra parentesi quadre (`[al ˈkan]`), e
**Invia**. L'invio apre una segnalazione su GitHub (serve un token salvato nel
browser; senza token la pagina non chiama nessuno e «Copia» e «Scarica» danno la riga)
e il workflow `Correzioni` la **archivia da verificare** in `dati/correzioni/`.

La correzione entra nel traduttore **a pezzi, quando ogni pezzo ha il suo margine**:

- una **parola** («casa» → `ca`) dopo due correzioni concordi e nessuna contraria
  diventa una voce `D` che corregge quella sbagliata;
- una **parola funzionale** nel suo contesto («il» davanti a consonante → `al`) dopo
  due diventa una **regola di frase**: il motore la applica guardando la parola che
  segue, quindi «il libro» esce `al Libar` anche se nessuno ha corretto «il libro»;
- una **regola di grafia** ricavata dalle correzioni («`ŋ` → `n` dopo `a`, prima di
  `d`») dopo tre cambia le voci candidate della stessa fonte, che restano `I` e da
  verificare.

Quando tutti i pezzi sono entrati entra anche la frase intera, con la pronuncia. Le
soglie sono in `dati/correzioni/soglie.json`, e una correzione si può confermare a
mano (`correzioni conferma X0001`). Il protocollo è in
[dati/correzioni/README.md](dati/correzioni/README.md).

## La revisione: una carta alla volta

La pagina **Revisione** (`web/revisione.html`) è per **chiunque parli ferrarese**,
senza account: si scrive chi si è (nome, paese, varietà, e il consenso a pubblicarli
con le risposte; servono 18 anni) e si gioca in due modi:

- **Controlla la traduzione**: l'italiano e la risposta del traduttore di oggi; **1**
  sì, **2** no (si scrive come la si dice, e gli altri modi di dirla in città), **3**
  non so;
- **Traduci tu**: solo l'italiano, e si scrive come lo si dice, senza vedere la
  risposta del traduttore (che compare dopo).

Ci sono punti, la serie di risposte di fila e l'avanzamento di ogni gruppo: frasi che
insegnano le regole, frasi di ogni giorno (a casa, a tavola, in giro...), le 1000
parole più usate, plurali, preposizioni, pronomi, venti verbi in tutti i tempi.
Dalla 0.61 si comincia da **«Prima queste»** (le domande con il valore atteso più
alto: parole frequenti su cui il traduttore è incerto) o, in «Traduci tu», dalle
**parole frequenti che mancano**; c'è anche il gruppo delle forme dei verbi su cui
due grammatiche non concordano davvero. Come si calcolano: `dati/revisione/README.md`.

Le risposte restano nel browser finché non si preme **Manda le risposte**. Chi non
ha un token le manda con il menu del telefono (WhatsApp, posta, «Copia») a chi cura il
progetto, che incolla il messaggio in «Per chi cura il progetto» e le invia con il
suo token: **restano firmate da chi ha risposto**. Chi ha un token le invia
direttamente. In tutti e due i casi diventano **correzioni**, con lo stesso workflow
del pulsante del traduttore, e da lì seguono la strada di ogni correzione
(archiviate da verificare, promosse quando hanno il loro margine). Le domande sono in
[dati/revisione/](dati/revisione/README.md); la pagina chiama la rete solo dalla
stessa riga `RETE-DICHIARATA` del traduttore, che ora è una funzione sola per tutte e
due le pagine.

## La verifica a campione: quanto sbaglia ogni fonte

Il glossario ha 17370 voci e quasi tutte sono `attendibilita: I`: trascritte da
una fonte, mai controllate da un parlante. Il progetto vuole raccogliere tutto
quello che si sa sul ferrarese con il minimo di verifica umana, e le due cose
insieme si tengono solo cosi': invece di controllare ogni voce, si **misura**
quanto sbaglia ogni fonte su poche voci **estratte a caso**.

```bash
python3 -m traduttore.cli campione estrai --fonte S004 --n 20   # estrae, con un seme scritto
python3 -m traduttore.cli campione importa giudizi.jsonl        # i giudizi dalla pagina
python3 -m traduttore.cli campione                              # il tasso per fonte
```

Il parlante apre `web/verifica.html`, anche dal telefono, e per ogni voce dice
**si dice**, **non si dice** o **non la conosco**; la pagina produce le righe
da consegnare. Il risultato e' un tasso di errore per fonte con l'intervallo di
Wilson al 95%, che con venti voci e' largo e lo dice. Il terzo esito non conta
come errore, ma e' il primo dato del progetto su quali parole non si usano
piu'. Un giudizio su una voce che l'estrazione non contiene viene rifiutato
(controllo **K5**): un campione scelto a mano non e' un campione. Il glossario
non cambia, e le voci giudicate restano `I`. Il protocollo intero e' in
[dati/campioni/README.md](dati/campioni/README.md).

## I quattro livelli, e il quinto

Una parola attraversa il motore sempre nella stessa direzione, e ogni risposta
porta con se' **da dove viene** e **quanto si e' sicuri**:

| Livello | Origine | Confidenza | Quando |
|---|---|---|---|
| 0 | `frase` | 0.95 | una regola di frase promossa dalle correzioni |
| 0 | `grammatica` | 0.90 | articoli, pronomi, possessivi, numeri, giorni e mesi di S015 |
| 1 | `glossario` | 0.95 | la voce c'e' nel glossario |
| 1 bis | `plurale` | 0.60 | il plurale di una voce, con le regole di S015 |
| 1 bis | `analogia` | 0.55 | un verbo regolare coniugato sul modello della sua coniugazione |
| 2 | `corpo` | 0.80 &ndash; 0.92 | la frase c'e' nel corpus parallelo, o c'e' il pezzo che combacia |
| 3 | `regola` | 0.55 &times; accordo | una regola morfologica imparata dal corpus |
| 4 | `modello` | 0.50 | un modello linguistico, solo con chiave API |
| 5 | `nessuna` | 0 | **non lo so** |

Il livello 5 non e' un errore: e' una risposta. Il motore restituisce la parola
di partenza e registra il buco, invece di tirare a indovinare. Il motivo e'
dichiarato in `sorgenti/traduttore/motore.py` e vale per una lingua che sta
morendo: **una lingua piccola non si traduce inventando, si traduce dentro un
perimetro dichiarato.**

## Le cinque varieta': il ferrarese non e' uno

Il glossario ha un campo `varieta` **obbligatorio** e i cinque codici sono
`cittadino`, `centrale` (arioso), `occidentale`, `orientale`, `transpadano`.
Non e' un dettaglio da dizionario: una parola di Bondeno data a uno studente
di Ferrara citta' e' una parola sbagliata, e senza il campo non c'e' modo di
accorgersene. Il controllo **G8** fa fallire la CI se una voce non lo dichiara.

```bash
python3 -m traduttore.cli varieta
```

```
cittadino    cittadino                      17370 voci  47 coppie, 0 brani
centrale     centrale, detto anche arioso    VUOTA     0 coppie, 0 brani
occidentale  occidentale                     VUOTA     0 coppie, 0 brani
orientale    orientale                       VUOTA     0 coppie, 0 brani
transpadano  transpadano, ibrido col polesano VUOTA   0 coppie, 0 brani

varieta' ancora vuote: centrale, occidentale, orientale, transpadano
```

**Quattro varieta' su cinque sono vuote, e questa e' la riga piu' importante
del progetto.** Non e' un difetto nascosto: e' il numero che dice che il
glossario copre la citta' e nient'altro. Le tassonomie stanno in
`dati/varieta.json`, con i territori e la fonte (Wikipedia «Dialetto
ferrarese», CC BY-SA 4.0); i territori che la fonte elenca in due gruppi
(Fiscaglia, Ostellato, Occhiobello, Goro) sono dichiarati come sovrapposti e
non vengono arbitrariamente separati.

## Le parole che non si usano piu': il significato moderno

Una voce come «ardiglione» o «tortiglione» arriva a uno studente con un
italiano che non scrive piu'. Non lo puo' intuire, e la pagina glielo
spiegava con un trattino.

Il glossario porta adesso tre campi nuovi, e vengono da una fonte che li
dichiara: **Wiktionary in italiano** (S017, CC BY-SA 4.0, licenza letta dalla
fonte stessa con `meta=siteinfo&siprop=rightsinfo`).

| Campo | Che cos'e' |
|---|---|
| `moderno` | che cosa vuol dire la parola in italiano di oggi |
| `fonte_moderno` | l'indirizzo della pagina da cui e' stato preso |
| `sinonimi` | gli equivalenti che la fonte dà |

**Nessun significato entra senza la sua fonte.** `moderno` e' l'unico campo
del glossario che si puo' scrivere senza aver aperto un dizionario, quindi il
controllo **G10** lo blocca: una riga con il significato e senza l'indirizzo
e' un errore, e non un avviso. Non e' una difesa contro gli errori di
significato — quelle li fa la fonte — e' una difesa contro la definizione
inventata.

```bash
python3 -u raccolta/moderni.py --daemon   # raccoglie, in locale, con cache
python3 raccolta/moderni.py --scrivi     # mette i risultati nel glossario
```

- **Tre definizioni in colonna, non tutte.** La fonte ne scrive anche dodici e
  il significato piu' lungo arrivava a 1970 caratteri, che nessuno legge. Il
  file tiene quello che la fonte ha scritto; la colonna ne mostra tre e **dichiara**
  il taglio, perche' una colonna che mostra tre pezzi senza dirlo sembra
  mostrarne tre di dieci che ci sono.
- **Tre sinonimi in colonna, non tutti** (in media la fonte ne dà dodici, e
  arrivano a centosessantatre). Anche questi stanno tutti nel file.
- **4063 voci su 17370 hanno il significato moderno**, e
  3235 hanno anche i sinonimi. Le altre sono un **buco dichiarato**,
  e sotto la tabella la pagina dice quante sono e perche': non «la fonte non
  ha l'articolo» e basta, ma la somma dei quattro motivi distinti, che sono
  quattro cose diverse.
- **Nessun filtro mio su «e' una parola antica».** Wiktionary non marchia
  l'obsoleto, quindi non si puo' chiedere alla fonte; e nessun segno
  ortografico distingue «ardiglione», che e' arcaico, da «cane», che non lo
  e'. Quindi la colonna non finge di separare le parole antiche: spiega
  tutte quelle che la fonte spiega. E' la domanda che resta aperta, ed e' il
  punto 5 di `AGENTS.md`.
- **La fonte non distingue il verbo dal nome.** In «mangiare» la prima
  definizione e' quella del **sostantivo**. Scegliere il senso giusto
  richiederebbe sapere quale parte del discorso sia la parola, e questo
  progetto non lo sa per tutte le voci: quindi si scrive quello che la fonte
  scrive, che e' la fonte e non una scelta mia.

## Il suono: le trascrizioni IPA e il riproduttore

Due cose, distinte, che non si confondono:

- **`dati/fonetica.jsonl` — come si scrive il suono.** 28 trascrizioni per
  ora. Il campo `fonte` dice da dove viene la **scrittura**, non il suono, e
  ogni riga porta `attendibilita: "I"` e `da_verificare: true`, perche' una
  trascrizione scritta qui dentro e' una lettura della grafia, non un ascolto.
  Il passaggio a `D` e' una riga da scrivere quando un parlante la conferma:

  ```json
  {"id":"T0001","fonte":"confermato da [nome], Bondeno, 2026","attendibilita":"D","da_verificare":false}
  ```

- **`dati/audio.jsonl` — la voce.** Adesso **zero brani**, e non e' un posto
  da riempire: e' un elenco di persone che hanno parlato. Un brano entra
  nella pagina solo con tre condizioni insieme (`consenso`, `licenza`,
  `pubblicabile`), e il file in `audio/` viene copiato in `web/audio/` solo se
  le tre ci sono. Il protocollo e' in `audio/README.md`.

- **`dati/sintesi.jsonl` — il suono di un programma, dichiarato come tale.**
  Dodici parole suonano, e accanto al pulsante c'e' scritto che le ha fatte
  `espeak-ng`. Non e' un brano e non entra mai in `web/audio/`: sta in
  `web/sintesi/`, porta `sintetica: true` e la dichiarazione in pagina. Vedi
  la sezione sotto.

```bash
python3 -m traduttore.cli pronuncia magnar
python3 -m traduttore.cli audio
python3 -m traduttore.cli sintesi
```

```
magnàr     /maˈɲnar/
           voce V0001 | varieta' cittadino | attendibilita I | DA VERIFICARE
           scrittura da: Bernardino Biondelli, Saggio sui dialetti gallo-italici, 1853
           nota: La `gn` e' resa /ɲ/ per la regola 3. Se la lingua parlata
                 raddoppia la consonante palatale la trascrizione e' mezza.
```

Il sistema di trascrizione e' dichiarato per intero nell'intestazione del
file, e le sue regole sono **regole di lettura della grafia**, non conoscenze
sul parlato. Dove le fonti disponibili non dicono niente - la `z`
intervoclica, la `s` intervocalica - il file **non sceglie**: lascia la nota e
resta `da_verificare`. E l'accento tonico viene dalla fonte: se la fonte non
lo marca, la trascrizione non lo mette, perche' metterlo sarebbe stato il modo
piu' economico di sbagliare.

**Nessuna voce sintetica al posto di una persona.** Nella pagina c'e' un
tasto per far leggere l'italiano con la voce del browser, e sta **spento**:
non e' una voce ferrarese, in alcuni browser usa una connessione, e serve solo
a sentire il ritmo dell'italiano mentre si guarda il ferrarese. Il gioco deve
usare registrazioni vere e dichiarare che sono vere.

Il comando `voce` produce un suono **sintetico in locale** con `espeak-ng`, e
qui va detto che cosa sia e che cosa non sia:

```bash
python3 -m traduttore.cli voce magnàr            # legge, non scrive nulla
python3 -m traduttore.cli voce magnàr --suona    # scrive il wav
```

```
magnàr       /magnˈar/
fonemi per il sintetizzatore: magn'ar
da chiarire prima di fidarsi:
  - `gn` davanti a `à`: la regola 3 dice /ɲ/ solo davanti a vocale anteriore
attendibilita I | da verificare: si
questa e' una voce sintetica: non e' un parlante ferrarese, e non verifica la trascrizione.
```

Una voce sintetica conosce le regole di **lettura** di una grafia, e il
parlato non le segue: non sa che la `s` intervocalica si dice come si vuole,
e non sa come suona `scaranna` detta da chi e' nato a Ferrara. Per questo il
wav non verifica niente, e i file escono in `raccolta/lavorato/voci/` che non
e' tracciata, **mai** in `web/audio/`: copiare li' significa pubblicarli, e la
regola A1-A10 vuole consenso, licenza e `pubblicabile`, e qui nessuna persona
ha parlato, quindi nessuno ha acconsentito a nulla.

## Il pulsante che fa sentire la parola, e che cosa non è

Nella pagina, accanto a una parola con una trascrizione dichiarata, c'è un
tasto che la fa suonare. **Non è una persona.** È `espeak-ng` che legge la
grafia attraverso le regole di `dati/fonetica.jsonl`, e la pagina lo scrive
accanto al pulsante, non in un documento che nessuno legge.

La distinzione che regge tutto è fra due cartelle che non si toccano mai:

| | `web/audio/` | `web/sintesi/` |
|---|---|---|
| chi ha parlato | una persona | un programma |
| cosa serve per entrarci | consenso, licenza, decisione di pubblicazione | una trascrizione dichiarata **senza dubbi** |
| com'è dichiarato | `consenso`, `licenza`, `pubblicabile` | `sintetica: true` e la dichiarazione in pagina |
| quante adesso | **0** | **12** |

**Perché dodici e non tutte.** Suonare tutte le 17370 voci del glossario
costerebbe oltre **800 megabyte** (la stima di 493 MB era stata fatta su 10401
voci), che non è una pagina. Quindi il suono esiste
solo dove il progetto ha già scritto *come* la parola si pronuncia: le 28
trascrizioni dichiarate. E anche lì non tutte: delle 28, **16 non suonano**,
perché hanno un dubbio che le regole di lettura segnalano. Una parola con un
dubbio non ha un file, e la pagina dice perché.

La ragione è che suonare una pronuncia che il progetto *non sa* dare è peggio
che non suonare: lo studente impara il suono sbagliato con la stessa efficacia
con cui avrebbe imparato quello giusto, e non ha modo di accorgersene. Il
controllo **Y4** verifica che nessun file sia comparso per una parola con un
dubbio: è il buco che il pulsante avrebbe aperto, chiuso e dichiarato.

Si generano con un comando, e il manifesto è generato insieme:

```bash
python3 raccolta/sintetizza.py            # scrive i wav e dati/sintesi.jsonl
python3 raccolta/sintetizza.py --prova    # dice i numeri, non scrive
```

**Che cosa non cambia.** Un suono generato non verifica niente. Le righe di
`dati/fonetica.jsonl` restano `attendibilita: "I"` e `da_verificare: true`, i
suoni restano `I`, e l'unica cosa che chiude la domanda è un parlante ferrarese
che dica la parola.

**Una cosa che non si può fare.** Il suono non dice da quale programma è stato
prodotto: dentro il `wav` non c'è la parola «espeak» nemmeno una volta, e il
formato è un RIFF con quattro campi e nient'altro. Un controllo che volesse
distinguere le due cartelle guardando il contenuto del file non potrebbe
funzionare, e passerebbe per sempre senza aver guardato niente. La separazione
è quindi sui **nomi** e sui **manifesti**, ed è il controllo Y3b a tenerla.

## Le regole morfologiche si imparano, non si scrivono

In `sorgenti/traduttore/morfologia.py` non c'e' nessuna regola scritta a mano.
Una regola nasce da coppie reali, e per nascere deve:

1. essere **spezzata in radice piu' desinenza**, non in prefisso piu' suffisso,
   perche' `cantare` / `cantar` non ha suffissi uguali e un learner che cerca
   suffissi uguali non trova niente;
2. essere sorretta da **almeno due coppie** e da **almeno due radici diverse**,
   altrimenti non e' una regola ma un caso;
3. **sopravvivere alla propria generalizzazione**: viene riapplicata ai suoi
   stessi esempi, e se produce una parola diversa da quella che il testo
   documenta, l'accordo scende sotto la soglia e la regola viene buttata.

Il terzo punto e' quello che protegge dalla classe di errore piu' pericolosa di
un traduttore: una parola lunga, plausibile e sbagliata. Il test
`test_la_generalizzazione_che_sbaglia_non_diventa_regola` verifica proprio
che una regola `are` &rarr; `ar` imparata da `cantare` e `camminare` **non**
venga salvata, perche' su `camminare` produce `camminar` dove il testo dice
`caminar`.

## L'IA c'e', ma non e' necessaria

Il livello 4 usa l'API Anthropic ed e' **facoltativo**. Senza chiave il motore
funziona lo stesso, e funziona peggio ma funziona:

```bash
pip install anthropic
export ANTHROPIC_API_KEY=...
python3 -m traduttore.cli traduci "qualcosa di nuovo" --ia
```

Tre regole, che il codice fa rispettare:

- il modello **non e' una fonte**: non entra mai nel glossario ne' nel corpus, e
  quello che produce viene scritto in `dati/proposte/`, la coda di revisione;
- riceve il contesto (glossario vicino, coppie simili, regole) e gli si chiede
  esplicitamente di rispondere `non_so` quando non sa;
- una risposta sotto la soglia **non viene usata**: il motore torna al livello
  3, che e' quello verificato.

```bash
python3 -m traduttore.cli proposte
```

La coda si riempie da sola quando si usa `--ia` (e non si scrive con
`--no-proposte`). Il file si **append-e**, quindi non si perde niente, e i
controlli **M1&ndash;M4** fanno fallire la CI se una proposta si dichiara
documentata o si porta dentro un campo `fonte`: la risposta di un modello non
diventa una fonte scrivendogli il nome in un campo, e a farlo deve essere una
persona che ha aperto il vocabolario. Il protocollo e' in
[dati/proposte/README.md](dati/proposte/README.md).

## Quanto costa l'audio

La domanda che il progetto si porta da più tempo — «quante ore di registrazione
servono?» — ha una risposta con l'aritmetica in [STIMA-AUDIO.md](STIMA-AUDIO.md).
In breve: il gioco ha **150 livelli di ferrarese** (i 900 sono le sei lingue),
ciascuno con un testo autentico che per il ferrarese è «una trascrizione di un
parlante».

| Scenario | Persone | Audio grezzo | Trascrizione |
|---|---|---|---|
| anno 1 (30 livelli) | 5 | 2 h 30 | 10 ore |
| progressione intera (150 livelli) | 25–30 | 12 h 30 – 15 ore | 50 – 60 ore |

Quindici ore di registrazione non sono un problema. Trovare trenta persone che
parlino ferrarese di cinque varietà diverse e che diano il permesso, sì. Il
percorso per un anno di gioco è cinque persone e una settimana, e la pagina che
si segue è `audio/SESSIONE.md`.

## Struttura

```
traduttore-ferrarese/
  dati/sintesi.jsonl    i suoni generati: generato, non scritto a mano
  web/sintesi/          i dodici wav che la pagina fa suonare
  web/index.html        la home: i numeri e i buchi
  web/traduttore.html   il traduttore, con il glossario ridotto
  web/glossario.html    l'indice delle fette del glossario
  web/glossario-NN.html le fette: 500 voci per pagina
  web/frasi.html        coppie parallele e proverbi
  web/suoni.html        varieta' e suoni
  README.md            questo file
  RACCOLTA.md          dove si accumulano vocabolari, testi e registrazioni
  REGISTRO.md          che cosa e' cambiato, e perche'
  STIMA-AUDIO.md       quante ore di registrazione servono, con l'aritmetica
  AGENTS.md            istruzioni per chi ci lavora, persone e IA
  CONTRIBUTING.md      come si collabora: rami, pull request, chi approva
  dati/
    glossario.jsonl    le parole, con la fonte, la varieta' e il
                       significato moderno (con la sua fonte)
    coppie.jsonl       le frasi parallele, con la fonte e la varieta'
    proverbi.jsonl     i proverbi, con la forma dei libri e quella che si dice
    varieta.json       le cinque varieta' del ferrarese, con i territori
    fonetica.jsonl     le trascrizioni IPA, con il sistema dichiarato
    regole.json        generato da `impara`, non si modifica a mano
    frequenze.tsv      le 10000 parole italiane piu' usate (FrequencyWords,
                       CC-BY-SA 4.0): ordinano le domande della revisione
    fonti.json         il registro delle fonti e delle loro licenze
    audio.jsonl        il manifesto dei brani, con il consenso
    da_verificare/     i dati con la licenza non ancora verificata: li
                       possediamo, non li pubblichiamo, e il controllo D1
                       controlla che non vengano usati per errore
    proposte/          la coda di revisione delle risposte del livello IA
    correzioni/        le correzioni dei parlanti e le inferenze che se ne
                       ricavano (queste ultime generate, mai dati)
  audio/               i brani registrati, il protocollo di sessione e il
                       modello di consenso: adesso non c'e' nessun brano
  sorgenti/
    traduttore/        il pacchetto
      normalizza.py    due livelli di normalizzazione, e quando usare ciascuno
      glossario.py     le voci, indicizzate per le due direzioni
      corpora.py       coppie e proverbi, e il confronto parola per parola
      varieta.py       le cinque varieta' e quello che c'e' in ciascuna
      fonetica.py      le trascrizioni IPA e il controllo dei simboli
      audio.py         il manifesto dei brani e le tre condizioni di pubblicazione
      morfologia.py    l'apprendimento delle regole
      italiano.py      che cos'e' una parola italiana, e da
                       quale fonte lo dice
      motore.py        i quattro livelli, il buco, la confidenza
      modello.py       il livello IA, facoltativo
      prova_ia.py      la misura della proposta dell'IA (servizio gratuito, a mano)
      proposte.py      la coda di revisione del livello IA
      verifica_dati.py i controlli sui dati
      cli.py           la riga di comando
    modello.html       il modello della pagina
    costruisci_web.py  la generazione della pagina
  prove/               i test e i controlli che li mettono alla prova:
                         test_traduttore.py     i test
                         controlla_equivalenza.py la pagina e il motore,
                                               frase per frase
                         controlla_mutazioni.py  le decisioni rotte di
                                               proposito, e se un test
                                               se ne accorge
  raccolta/            gli strumenti per passare da un libro a dei dati:
                         pdf_testo.py     l'estrattore di PDF senza librerie
                         estrai_ferri.py  stacca le voci dall'OCR di Ferri
                         filtra_candidati.py  tiene solo quello che si legge
                         lettura_ferri.py la lista scelta a mano, voce per voce
                         costruisci_da_ferri.py  la porta dentro `dati/`
                         da_paradigmi.py  i dodici paradigmi verbali di S015
                         moderni.py         il significato moderno da
                                           Wiktionary: l'unico punto di questo
                                           progetto che usa la rete, e la usa
                                           per chiedere, non per scaricare
                       `grezzi/` e `lavorato/` non sono nel repository: sono
                       i libri e il mezzo, entrambi ricreabili con una riga
  web/                 la pagina generata
  .github/workflows/   verifica continua e pubblicazione
```

## L'IA nella pagina: una seconda risposta, non un livello

La pagina web e' statica e non ha chiavi dentro: il motore della pagina usa
i livelli 1, 2, 3 e 5, e funziona senza rete. Dalla 0.60 il traduttore ha
anche un pannello **«Chiedi all'IA una proposta»**, per il titolare e i
parlanti adulti:

- ognuno mette la **sua** chiave dell'API di Anthropic in «Chiave e modello»;
  resta nel suo browser, e la pagina la manda solo a `api.anthropic.com`, solo
  premendo «Chiedi la proposta» (AGENTS.md §2, seconda eccezione di rete);
- il modello (predefinito `claude-sonnet-5-5`; si puo' scegliere
  `claude-haiku-5-5`, piu' economico, o `claude-opus-5-5`) riceve la frase, la
  traduzione del motore con l'origine di ogni parola, fino a tre voci del
  glossario per parola (di ogni varieta', con l'etichetta) e le otto frasi
  parallele piu' vicine, e risponde in JSON dichiarando per ogni parola se e'
  attestata e da quale voce o frase;
- la pagina **controlla** ogni parola dichiarata attestata: se la voce o la
  frase non esiste, o non contiene quella parola, la mostra barrata
  («falsa»); le ipotesi del modello sono tratteggiate;
- la proposta non cambia la traduzione del motore e non entra nei dati: con
  «E' giusta: usala come correzione» finisce nel modulo di correzione, dove
  il parlante la rilegge e la invia come qualunque correzione.

Le istruzioni del modello sono in `sorgenti/traduttore/modello.py`
(`ISTRUZIONI_FRASE`); un test controlla che la pagina usi quelle.

### Quanto vale: la prova dell'IA (0.62)

`python3 -m traduttore.cli prova-ia --modelli ...` misura la proposta dell'IA
sulle frasi parallele del cittadino, **lasciandone fuori una alla volta**: la
frase si toglie dal corpus, il motore la traduce senza poterla ricordare, il
modello riceve lo stesso contesto della pagina (costruito in
`sorgenti/traduttore/prova_ia.py` con la stessa ricetta di `contestoIA`) e i due
risultati si confrontano con il ferrarese vero, a meno della grafia (frasi
esatte e F1 sulle parole), contando anche le parole che il modello dichiara
attestate e che il controllo trova false. Gira nella CI **a mano**
(`.github/workflows/prova-ia.yml`, «Run workflow») con un servizio **gratuito**
compatibile con le chat completions di OpenAI: il predefinito e' l'API di
Gemini (livello gratuito di Google AI Studio), con la chiave gratuita nel
segreto del repository `PROVA_IA_CHIAVE`; un altro servizio compatibile si
sceglie con la variabile `PROVA_IA_INDIRIZZO`. Nessuna chiave a pagamento. (Nella
0.62 era GitHub Models, ritirato da GitHub il 2026-07-30.) I risultati datati
stanno in `misure/prova-ia/`.

Quando nessun servizio gratuito e' disponibile la prova si fa **senza rete**, in
due tempi: `prova-ia --esporta FILE` scrive i contesti senza il ferrarese vero,
divisi in blocchi in cui nessun contesto mostra la risposta di un altro; chi
risponde (un assistente, un agente) scrive una riga per frase; `prova-ia
--risposte FILE` misura. **La prima misura (2026-12-09, Claude Sonnet senza
rete): 14 frasi esatte su 52 contro 12 del motore, F1 0,611 contro 0,574, mai
una fonte falsa.** Il guadagno e' piccolo: la revisione resta sulle proposte del
motore. Dettagli e limiti in `misure/prova-ia/README.md`.
Il limite: le regole imparate non si reimparano per ogni frase lasciata fuori,
quindi il motore ricorda un po' della frase; la differenza fra modello e motore
e' stimata per difetto.

## I dati, e dove metterli

`RACCOLTA.md` e' il documento da leggere quando si trova qualcosa di
ferrarese. In breve:

- `dati/fonti.json` dice che cosa si puo' usare: **solo lo stato `acquisita`
  alimenta il glossario**, e `acquisita` vuol dire che il file e' nel
  repository con la licenza verificata;
- il glossario accetta solo voci con la fonte, e il controllo **G4** fa
  fallire la CI se una voce si dichiara documentata senza nominare libro e
  pagina;
- `REGISTRO.md` tiene **perché** ogni versione è quella che è: un numero di
  versione senza un motivo è un numero, e il motivo è la parte che non si
  ricava dal codice;
- **una fonte con licenza non verificata non si pubblica**: le voci e le coppie
  che ne derivano stanno in `dati/da_verificare/`, fuori dai dati attivi, e
  il controllo **D1** verifica che non vengano usate per errore;
- l'audio senza consenso scritto non si pubblica, e i dati degli studenti non
  entrano nel repository.

## Cosa non c'e' (e va detto)

- **Non esiste un corpus di parlato spontaneo ferrarese** consultabile, e non
  si puo' costruire per download: si costruisce registrando persone, con il
  consenso. E' il buco piu' grande del progetto ed e' dichiarato in
  `dati/fonti.json` (S009).
- **Non c'e' riconoscimento del parlato ferrarese.** Whisper ha un modello
  italiano, non ferrarese. Su parole ferraresi sbaglia, e su parole italiane
  sbaglia in modo sistematico (`ghe` diventa `che`, `brisa` diventa
  `brisa` per caso e non per merito). Va usato come **indizio da valutare**
  dal docente, mai come giudizio automatico.
- **Non c'e' sintesi vocale ferrarese**, e non e' un progetto: nessun modello
  esiste, costruirne uno richiederebbe decine di ore di registrazione pulite,
  che sono anche le ore che servirebbero per l'ascolto. Il gioco deve quindi
  usare **registrazioni vere**, non voci sintetiche, e dichiarare che sono
  vere.
- **Non c'e' nessuna registrazione**: `dati/audio.jsonl` e' vuoto e
  `audio/` contiene il protocollo e il modello di consenso, non un brano. Le
  28 trascrizioni IPA ci sono, ma nessuna e' verificata da un parlante
  (`attendibilita D`), e le altre **17346 voci su 17370 non hanno nessuna
  trascrizione**: `buchi` stampa i due numeri. Finche' il secondo vale zero,
  la pronuncia non e' documentata da
  nessuna parte e la pagina lo dice. Quanto tempo ci vuole davvero e' in
  `STIMA-AUDIO.md`: quindici ore di registrazione per tutta la progressione,
  e il vincolo non sono le ore, sono le persone.
- **Due voci, due frasi e due trascrizioni sono in una fila d'attesa**,
  `dati/da_verificare/`: vengono dalla traduzione ferrarese della
  Dichiarazione universale dei diritti umani (S003), e la licenza di quella
  fonte non e' verificata. Non le usa nessuno, non sono nella pagina e il
  controllo **D1** fallisce se finiscono nei file attivi. Il glossario ha
  quindi **17370 voci**, **tutte di una sola varieta'**, il cittadino, e
  **17139 non verificate da un informatore** (`attendibilita I`,
  `da_verificare`): sono la trascrizione meccanica del vocabolario, non una
  voce controllata. Quattro varieta' su cinque sono vuote dichiarate. Non e'
  un dizionario e non si presenta come tale.
- **Le locuzioni si cercano solo dalla parte che le contiene.** Duemila
  cinquecentosessantadue delle 17370 voci hanno piu' di una parola **dal lato
  ferrarese**, e il motore
  le accorpa prima di tradurre parola per parola: «a braccia aperte» diventa
  `a brazz avèrti` e non tre buchi. Ma l'accorpamento guarda il lato da cui
  si parte: se scrivi in italiano «a braccia aperte» trova la voce, e se
  scrivi in italiano «sicuramente» per la voce che il Ferri traduce
  `a man salva`, non la trova, perche' in quel glossato l'italiano e' una
  parola sola. Non e' un difetto da correggere: e' quello che c'e' nel
  vocabolario. Il conto lo stampa `buchi`.
- **I proverbi sono in pagina e si cercano**, e `popolare` e' vuoto per tutti
  e ventotto. La forma che si dice non l'ha ancora detta nessuno, e un campo
  vuoto dichiarato vale piu' di una forma inventata per simmetria.
- **La grafia e' del 1889.** Le voci prese dal vocabolario di Ferri sono
  nella grafia del libro, con l'accento sui toni come il Ferri lo intendeva.
  Non e' la grafia di oggi e non e' quella che si sente: le forme sono
  verificabili aprendo il libro alla pagina indicata, non ascoltando un
  parlante.
- **Non ci sono articoli, preposizioni ne' ausiliari.** Su 131 parole
  funzionali dell'elenco di `copertura.py`, 38 sono nel glossario e **93 passano
  invariate**: `il`, `a`, `con`, `ho`, `non` non vengono tradotti e finiscono
  nei buchi. Quindi «sono seduto sulla sedia» esce `son seduto Sslà Scaràna` e
  «il cane e' a casa» esce con due buchi. Non si aggiungono a mano: ogni voce
  ha bisogno di una fonte e nessuna fonte aperta le contiene. Il punto 8 di
  `AGENTS.md` dice quale fonte controllare per prima.
- **I verbi coniugati sono solo quelli dei dodici paradigmi di S015.** Il
  glossario contiene lemmi, non coniugazioni: `sedarsi` c'e', `seduto` no. Dalla
  0.37 il motore coniuga gli ausiliari, i quattro verbi modello e cinque
  irregolari, in tutti i tempi che la fonte tabella; gli altri verbi restano un
  buco dichiarato («mangiamo» passa invariato). Riconoscere una forma dalla
  radice di un verbo che non e' un modello e' **morfologia**, non vocabolario: e'
  la strada giusta, ma e' una regola e non una fonte, e il progetto non l'ha
  ancora decisa.
- **Non si sa quali parole sono antiche.** La colonna «in italiano di oggi» dice
  che cosa *vuol dire* una parola, non che *quella parola non si usa piu'*:
  nessuna fonte aperta finora marchia l'obsoleto. Su 4063 voci si ha
  il significato moderno e su 13307 no, e quel numero non e' la misura di
  quanto e' antico il glossario: e' la misura di quanto ne sa la fonte che si
  e' aperta. Perci' la pagina lo dichiara e non lo nasconde.

## Prima di riscrivere una parola, sapere che cos'e'

Il livello 3 del motore è nato imparando regole dai dati, e una regola imparata
dal corpus ha questa forma: «questa desinenza si scrive così». Il difetto è che
una desinenza non appartiene a una sola classe. `-are` chiude un infinito
(`cantare`) e chiude anche un nome dall'azione (`il mangiare`); applicare la
regola alla parola giusta è un caso fortunato, non un ragionamento, e quando va
sbagliato produce una parola che sembra giusta e non lo è.

Quindi il motore ora chiede, **prima**, che cosa è la parola. Il modulo
`italiano.py` risponde con tre cose che non si inventano: la classe (`nome`,
`verbo`, `aggettivo`, `pronome`, …), **la fonte** che lo dice, e se quel
giudizio è documentato o interpretato. Le fonti sono tre, in quest'ordine:

1. `dati/italiano.jsonl`, l'analisi dal corpus annotato italiano di Universal
   Dependencies — scelta perché annota parole **in frasi**, che è la domanda che
   si pone un traduttore, e perché nella release 2.16 il treebank italiano è
   **ParlaMint**: parlato parlamentare, cioè la lingua **detta**. Sono **1072
   analisi**, raccolte dalla release r2.16 scaricata da LINDAT; il raccoglitore è
   `raccolta/italiano.py`, che non scarica e dichiara;
2. il campo `campo` del glossario, che ogni voce porta con la sua fonte: 3494
   voci su 17370;
3. il lemma di `dati/verbi.jsonl`, che è un infinito per dichiarazione.

Le altre **13022 voci restano ignote**, e `ignota` è la risposta, non un
inciampo: il comando `italiano` stampa il conto ogni volta, perché un buco che
non ha numero smette di essere un buco.

Anche la **pagina** ha il cancello. Il motore esiste due volte — in Python e
in JavaScript dentro la pagina — e finora la seconda copia riscriveva le parole
per desinenza senza sapere che cosa fossero: due copie che rispondono uguale solo
perché il caso non esiste non sono due copie concordi, sono due copie non provate.
La pagina riceve le classi nel suo blocco dati (`analisi`, 2831 voci con la fonte
accanto), e il confronto fra le due copie **ora controlla anche questo**: passa
alle due regole dichiarate e domanda, parola per parola, se applicano e se
rifiutano le stesse. Rotta la regola in una delle due copie, il confronto dà una
divergenza e il confronto esce con codice 1.

**Il rifiuto, che è la parte che costa.** Una regola imparata porta scritto per
quale classe è stata imparata, e viene applicata solo alle parole di quella
classe — **e non alle parole ignote**. Il progetto rinuncia a indovinare, e
perde delle risposte: è una scelta dichiarata, non un incidente. Chi preferisce
il comportamento di prima passa `italiano=None` e ottiene esattamente le regole
di prima. Il numero di ciò che resta fuori è stampato, perché una risposta in
meno che nessuno conta è una risposta che il progetto non sa di non dare.


## Una grafia sola: Bigoni letto all'italiana, il suono in IPA

Dalla 0.42 il traduttore scrive in **una grafia sola**, quella all'italiana del
Ferri. Le 6352 voci del vocabolario di Bigoni (S006) sono scritte nel suo alfabeto
fonetico (`kaŋtàr`, `bjaŋk`, `abitazjóŋ`) e nella stessa frase convivevano con le
forme del Ferri (`Biànch`, `Làgh`). Ora il glossario, quando si legge, le scrive
all'italiana (`cantàr`, `bianch`, `abitazión`), e la precisione dell'alfabeto di
Bigoni — la s sonora, la n velare, il timbro delle vocali atone — passa nella
**pronuncia IPA**, che si ricava segno per segno (`/ˈbjaŋk/`, `/abitaˈtsjoŋ/`).

- **Il file non cambia**: `dati/glossario.jsonl` scrive quello che la fonte scrive;
  la conversione si fa alla lettura (`sorgenti/traduttore/grafia.py`) e la forma
  della fonte resta nella voce (`grafia_fonte`), si vede nel glossario e **si
  cerca**: «kaŋtàr» e «cantàr» trovano la stessa voce.
- **Le regole di contesto** sono in `dati/conversione_bigoni.json`: `ch` e `gh`
  davanti a e, i e in fondo alla parola (come il Ferri: `Biànch`, `Làgh`), `ci` e
  `gi` davanti ad a, o, u, `s'c` per la s seguita dalla c dolce, la `j` dopo una
  consonante scritta `i`, le vocali atone senza accento (l'accento nella grafia
  all'italiana dice dove cade la voce).
- **La giunzione**: quando il motore attacca una desinenza (un plurale, un verbo per
  analogia) la c e la g si riscrivono per il suono: `amìga` → `amìghi`, `zarcàr` →
  `nu a zarchén`.
- **La maiuscola del lemma** del Ferri e di Musacchi, che e' tipografica, si toglie
  (`i càn`, non `i Càn`); restano maiuscoli i nomi propri che Bigoni scrive
  maiuscoli. Un nome proprio che Bigoni non ha la perde: e' un limite dichiarato.
- **La pronuncia** e' una lettura, quindi `I` e da verificare, e non suona: il
  riproduttore suona solo trascrizioni senza dubbi.

Quello che resta diverso: il Ferri scrive a volte `zz` iniziale (`Zzarcàr`) e la `j`
fra due vocali o in fondo (`piciadàj`) dove Bigoni scrive lo stesso; sono scelte
della fonte, non della conversione, e una correzione le sistema voce per voce.

## Il Tréb dal Tridèl: un alfabeto, due regole, centosessanta parole

Dalla 0.47 entrano due testi dell'associazione Al Tréb dal Tridèl, allegati e
controllati dal titolare: «Scrìvar e lèźar al fraréś» (S011), la grafia proposta da
chi ha compilato i lavori di Baiolini e Guidetti, e «Storie dei nostri dialetti»
(S025), a cura di Floriana Guidetti.

- **L'alfabeto** scrive all'italiana con cinque segni della dialettologia: `ś` e `ź`
  (s e z sonore, mentre `s` e `z` semplici sono sorde), `ć` e `ǵ` (c e g dolci in
  fondo alla parola), `η` (n velare). E' un alfabeto senza ambiguita', quindi si porta
  segno per segno in quello di Bigoni (`grafia.treb_a_bigoni`), e da li' nella grafia
  unica e nella pronuncia: «àśan» si legge `àsan` e si pronuncia /ˈazan/.
- **La grammatica**: «di» e' `ad` davanti a consonante e `d'` davanti a vocale; «una» e
  «un'» davanti a vocale sono `n'` (S015 non lo diceva).
- **Le parole** che i due testi scrivono con la traduzione accanto: 160 voci, 91 delle
  quali date uguali da un'altra fonte, che quindi entrano e la **confermano**: «il
  fuoco» ora e' `al fógh` (Bigoni e il Tréb) e non piu' `bubù` (il Ferri). Sono `D`,
  verificate dal titolare.

La conferma fra fonti, qui sotto, le conta.

## La conferma fra fonti

Dalla 0.45 il glossario sa quando due fonti indipendenti — il Nannini (1805), il Ferri
(1889), Bigoni, Musacchi, FEdetails — danno per la stessa parola italiana la stessa
forma ferrarese (a meno di accenti, consonanti doppie e j/i). Sono 3314 voci (0.47). Non
diventano «documentate», perche' nessuno le ha confrontate col libro, ma fra le voci di
una stessa parola il traduttore mette prima quella confermata (dopo le correzioni dei
parlanti), e il dettaglio della risposta dice da quali voci. Il calcolo e' in
`sorgenti/traduttore/glossario.py` (`_conferme`, `priorita`) e si rifa' ogni volta che
il glossario si legge: una fonte nuova aggiunge conferme senza toccare il file.

## Il paradigma, e la conversione che l'ha reso leggibile

Il buco che il progetto dichiarava da più versioni — «nel repository non esiste una
fonte che tabelli la coniugazione ferrarese» — **aveva una fonte**: la sezione 4 delle
note linguistiche di Roberto Bigoni (S015), che dà presente, futuro, imperfetto,
coniuntivo e condizionale dei verbi ausiliari, delle quattro coniugazioni e dei cinque
irregolari più comuni, con il soggetto che è una proclitica e la negazione che è
un'altra particella.

Quel testo è scritto in un **alfabeto fonetico** — una lettera per ogni suono, con i
segni che distinguono le vocali aperte dalle chiuse — e non nell'ortografia in cui il
glossario scrive. La conversione è quindi **un dato dichiarato**,
`dati/conversione_bigoni.json`: ogni segno, il suono che la fonte gli attribuisce, la
lettera con cui qui si scrive, e il motivo. Due perdite sono dichiarate come perdite:
la `š` e la `ž` sono sibilanti sonore che l'italiano non scrive, e le vocali atone
aperte e chiuse (`ě`, `ê`, `ǒ`, `ô`) diventano accenti tonici, perché in italiano
non c'è modo di scriverle. Ogni riga che ne soffre resta `attendibilita: "I"` e nomina
la perdita.

Cosa è entrato: **dalla 0.37, tutti i dodici paradigmi** che S015 tabella — gli
ausiliari `èsar` e `avér` (anche rafforzato con `ɣ`), i verbi modello delle quattro
coniugazioni (`kaŋtàr`, `tašér`, `lèžar`, `kapìr`) e cinque irregolari (`dar`, `far`,
`dir`, `putér`, `vlér`) — in indicativo presente, futuro e imperfetto, congiuntivo
presente e imperfetto, condizionale, gerundio e participio. Li scrive
`raccolta/da_paradigmi.py`, che cita ogni casella come la fonte la scrive («mi a
kaŋt») e la scompone in pronome, **proclitica** e verbo; la trascrizione è stata
confrontata casella per casella con la pagina della fonte.

```bash
python3 -m traduttore.cli traduci "io canto"            # Mi a cant
python3 -m traduttore.cli traduci "loro sono"           # ... i jè
python3 -m traduttore.cli traduci "vorrei che tu facessi"
python3 raccolta/da_paradigmi.py --prova                # i numeri, non scrive
```

Quattro regole che il motore segue, e che valgono uguali nella pagina:

- **la proclitica va davanti al verbo**: S015 dice che il verbo finito vuole il
  soggetto con la proclitica, tranne all'imperativo, quindi «canto» esce `a cant` e
  «canta» `al cànta`;
- **il pronome che precede sceglie la persona**: «sono» da solo è la prima singolare
  (`a són`), «loro sono» è la terza plurale (`i jè`);
- **l'accento conta**: le parole italiane coniugate si confrontano con l'accento,
  quindi «è» e «e'» sono `l'è` e la congiunzione «e» non diventa un verbo; e «dai» e
  «sia», che sono anche parole funzionali, non si cercano;
- **la tabella vince sul glossario solo in due casi**: con un pronome soggetto della
  stessa persona davanti («io canto» è il verbo, «canto» da solo resta il nome
  `cantòn` del glossario) e con una parola accentata che il glossario trova solo
  togliendo l'accento.

**Gli altri verbi, per analogia (0.41).** *Mangiare*, *cercare*, *ballare* e i verbi
regolari che il glossario ha all'infinito si coniugano sul modello della loro
coniugazione (`kaŋtàr`, `tašér`, `lèžar`, `kapìr`): la radice ferrarese
dell'infinito più la desinenza del modello. La forma è **ricavata, non attestata**:
ha l'origine `analogia`, la confidenza 0,55, e il dettaglio cita la cella del modello.
L'accento della radice è la parte difficile, e il motore la fa solo quando la sa:

- quando la desinenza porta l'accento («mangiamo» → `a magnén`, «mangerò» →
  `a magnarò`) la radice resta quella dell'infinito;
- quando l'accento cade sulla radice e la vocale è *a*, *i* o *u* («mangia» →
  `al màgna`) l'accento è grave o acuto senza ambiguità;
- quando la vocale ferrarese è *a* e quella italiana è *e*, S015 dice che è
  l'alternanza di `zarkàr`: «nu a zarkéŋ ma mi a zérk» → «cerco» `a zérch`;
- quando la vocale è *e* o *o* e non si sa se è aperta o chiusa («porto» da
  `purtàr`) la forma **non si fa**: resta un buco, perché scegliere sarebbe
  inventare.

Resta fuori anche il futuro di `tašér` alla seconda plurale, dove la fonte scrive la
forma di `kaŋtàr`: quasi certamente un refuso, ma correggerlo sarebbe scrivere una
forma che la fonte non scrive.

## La grammatica di S015, e la parola che segue

Una parola funzionale ferrarese dipende dalla parola che la segue: «il cane» è
`al can`, «l'uomo» è `l'òm` (S015, §4 «Articoli»). Dalla 0.41 il motore ha la
grammatica degli appunti di Bigoni in `dati/grammatica.json` (raccolta da
`raccolta/da_grammatica.py`, con la riga e la frase della fonte per ogni forma):
articoli, pronomi personali, possessivi, dimostrativi, numeri, giorni, mesi, e le
regole del plurale (`-àl` → `-àj`, `-èl` → `-jé`, `-óŋ` → `-ùŋ`, `-a` → `-i`,
`òm` → `òman`).

**Perché due passaggi.** Il motore traduce da sinistra a destra: quando arriva
all'articolo la parola ferrarese che segue non c'è ancora, e guardare quella
italiana sbaglia quando le due cominciano diversamente. Succede: S015 scrive che il
prefisso *re-* diventa *ar-*, quindi «il ricordo» comincia per consonante in
italiano e per vocale in ferrarese (`l'Arcórd`); e «l'arancia» il contrario
(`la naràŋz`). Perciò il motore traduce prima tutte le parole, e poi rifà gli
articoli e le regole di frase guardando la parola **ferrarese** che segue. Se
quella non ha traduzione si guarda l'italiana, l'unica che c'è.

Tre indizi in più, dichiarati nel dettaglio di ogni risposta:

- le elisioni italiane si separano: «l'uomo» è l'articolo e il nome, e il nome il
  glossario lo conosce;
- «le», «gli», «lo», «la» davanti a un verbo coniugato sono pronomi, non articoli
  («le dico»);
- «due» e «tre» hanno il femminile (`dó`, `tré`), e il genere lo dice la desinenza
  della parola italiana che segue: -e femminile, il resto maschile.

I plurali: una parola che il glossario non ha può essere il plurale di una che ha
(«cavalli» di «cavallo»); il singolare si cerca con la grammatica dell'italiano e il
plurale ferrarese si fa con le regole di S015. Anche questo è ricavato: origine
`plurale`, confidenza 0,60.

## La grammatica di Biolcati: la negazione, i pronomi, le domande

Dalla 0.53 il progetto ha una grammatica intera: Beniamino Biolcati, «Lèzar e
scrìvar. Grammatica del dialetto ferrarese» (ALBA, Ferrara 1980), fonte **S027**.
Il libro è protetto e non è nel repository: come per S016 si consulta e si cita, e
ne entrano solo i fatti linguistici, ognuno con la pagina. Li scrive
`raccolta/da_biolcati.py`, che tiene la trascrizione delle tabelle casella per
casella (lette sulle immagini, non con l'OCR).

- **I verbi** (`dati/verbi.jsonl`, 667 righe): i paradigmi interi di *èssar*, *avér*,
  *lavàr*, *rìdar*, *finìr*, *partìr* (pag. 112-131), le forme dei verbi irregolari
  (*andàr*, *dar*, *star*, *duvér*, *putér*, *savér*, *vlér*, *far*, *dir*, *vgnir*,
  *védar*, *tór*... pag. 145-150) e 87 participi passati irregolari (pag. 151-154).
  «io vado» è `mi a vagh`, «ho visto» `aj ò vist`. Dove S015 scrive già la stessa
  casella vince S015, e le due forme restano (controllo F16, che dalla 0.53 avvisa
  solo quando le forme sono diverse, e dalla 0.61 riassume in un avviso solo le
  caselle che differiscono solo per la grafia; le altre sono domande della revisione).
- **Le preposizioni articolate** (pag. 160-163), che S015 non tabella: «del» `dal`,
  «della» `dla`, «nella» `int la`, «sul» `sul`, «col» `cól`; e «con» `cón`, «per»
  `par`.
- **La negazione** (pag. 142-144): «non» diventa `an` e si fonde con la particella
  del verbo (`mi an`, `ti t'an`, `lu al n'`, `lór i n'`), e `brisa` va dopo la sola
  voce verbale, anche nei tempi composti, se la frase non ha già un'altra parola
  negativa: «tu non hai visto» → `ti an t'a brisa vist`, «io non voglio niente» →
  `mi an vój gnént`.
- **I pronomi atoni davanti al verbo** (pag. 94-97): «lo vedo» → `al véd`, «l'ho
  visto» → `a l'ò vist`, «lui mi dice» → `lu al m'dis`, «non lo so» → `a n'al sò
  brisa`. «ci», «vi» e «le» restano come prima: sono anche luogo, o «a lei», e una
  parola per volta non si distinguono.
- **La domanda diretta** (pag. 104-105): la particella va dopo il verbo, con le
  forme che il libro scrive: «hai visto mio fratello?» → `hat vist mié dèd` (pag.
  144), «sei stanco?» → `jét stanch`, «lei ha mangiato?» → `lié hàla magnà`. Quando
  la persona non è certa («sono» senza pronome) la frase resta com'è.

La negazione, i pronomi e la domanda sono un **terzo passaggio** del motore, dopo
gli articoli (`grammatica.negazione`, `grammatica.domanda`, copia nella pagina), e
leggono le loro tabelle in `dati/grammatica.json`.

## I controlli

```bash
python3 prove/test_traduttore.py     # 505 test
python3 prove/ci_locale.py           # i passi del workflow, in locale
python3 prove/scanner.py             # caratteri sbagliati nei file tracciati
python3 raccolta/copertura.py        # quanto italiano copre il glossario
python3 raccolta/cerca_nelle_fonti.py  # le parole frequenti non coperte
python3 -m traduttore.cli verifica   # i controlli sui dati
python3 -m traduttore.cli italiano   # che cos'e' una parola in
                                      # italiano, e quante voci
                                      # il progetto non lo sa
```


**Un controllo che misura i controlli.** Un test può essere vero, passare, e non
guardare niente. L'unico modo per accorgersene non è leggerlo: è romperlo apposta.
`prove/controlla_mutazioni.py` prende `raccolta/da_modi.py` — il file che decide
quali frasi della pagina entrano in `dati/coppie.jsonl` — e ne cambia una alla
volta otto decisioni, rilanciando **tutta** la suite ogni volta. Se nessun test
se ne accorge, il controllo esce con 1 e lo dice. Costa una ventina di minuti
(nove suite da circa due minuti), e per questo sta nel workflow e non fra i
controlli veloci: un controllo che non gira è un controllo che invecchia in
silenzio, e questo — di misurare gli altri — è il primo a invecchiare.

Quattro avvertenze, dichiarate perché sono limiti e non dettagli:

- copre **un file solo**, quello che scrive: un suo difetto non si vede nei dati,
  perché i dati sono già scritti bene, e si vedrebbe solo alla prossima esecuzione,
  quando la riga sbagliata è già dentro `coppie.jsonl`;
- prima gira la suite sul codice intatto, e se è già rossa, o se manca la pagina
  di Wikiquote che i test leggono, **non misura**: un test già rosso «prende»
  qualunque mutazione, e uno saltato nessuna. È successo il 2026-12-24;
- se un pattern smette di agganciare il codice, il controllo **non passa in
  silenzio**: esce con 1 e dice che il pattern va riagganciato;
- non parte se un file tracciato è modificato e non committato, e non parte se
  `git` non risponde: riscrive un file tracciato, e senza sapere com'è l'albero
  quella è un'operazione a rischio.

I controlli non correggono: segnalano. La correzione la fa una persona,
perche' il glossario e' un fatto e i fatti non si correggono in automatico.

## License

- codice: MIT, testo in `LICENSE`, spiegazione in `LICENZE.md`;
- dati: la licenza e' **per voce**, e la dichiara il campo `fonte` di ogni
  voce. Una voce la cui fonte non e' in pubblico dominio non si pubblica.