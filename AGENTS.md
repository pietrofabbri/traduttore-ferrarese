---
titolo: Istruzioni per chi lavora al progetto
versione: 0.12
data: 2026-10-29
autore: progetto «I cinque duchi»
---

# Istruzioni per chi lavora al progetto (persone e IA)

Leggi questo prima di modificare qualsiasi cosa. Vale per i due progetti:
«I cinque duchi» e il traduttore.

**Se riparti da una chat nuova**, leggi prima `RIPARTIRE.md`: lo stato di
oggi, che cosa aspetta chi, come si lavora in pratica e le trappole note.

**Come** una modifica arriva su `main` (rami, pull request, chi approva, i
conflitti sui file generati) è in `CONTRIBUTING.md`. In breve: su `main` non si
scrive direttamente.

## 1. La regola che governa tutto

**Nessuna risposta senza fonte. Nessun vuoto riempito a caso.**

Nel traduttore una parola che nessuna fonte conosce resta com'e' e viene
dichiarata un buco. In un glossario una voce senza fonte non entra. In un
elenco di proverbi una riga senza informatore non e' un proverbio.

La ragione e' tecnica, non morale. Il danno di una parola ferrarese inventata non
si vede a occhio: `ca` per «casa» sembra giusta, e per vent'anni nessuno la
corregge perche' nessuno ha un altro modo di sapere che e' sbagliata. Un
traduttore di una lingua che sta morendo che sbaglia in silenzio e' peggio di
un dizionario che non esiste.

## 2. Le regole tecniche che non si cambiano senza chiedere

- **Nessuna richiesta di rete a runtime.** La pagina web funziona da `file://`,
  il gioco funziona offline. E' la condizione che li rende distribuibili in
  una classe.
  **Un'eccezione, decisa il 2026-11-05 da chi usa il sito:** il pulsante
  «Invia» delle correzioni chiama l'API di GitHub per aprire una segnalazione.
  Parte solo premendolo, solo con un token salvato nel browser di chi lo usa, e
  solo verso questo repository; senza token la pagina non chiama nessuno e
  funziona da `file://` come prima. E' **una riga sola**, marcata
  `RETE-DICHIARATA`, e il controllo della CI rifiuta ogni altra chiamata.
  **Una seconda eccezione, decisa il 2026-12-08 da chi usa il sito:** il
  pulsante «Chiedi la proposta» del pannello IA (pagina del traduttore) chiama
  l'API di Anthropic (`https://api.anthropic.com/v1/messages`, scritto per
  esteso sulla riga) con la chiave **personale** di chi usa la pagina, salvata
  nel suo browser (`localStorage`, chiave `traduttore-ferrarese-ia`). Parte
  solo premendolo; senza chiave non parte niente. Anche questa e' una riga
  sola, marcata `RETE-DICHIARATA (IA)`; il test di `TestVerificaACampione`
  ammette al massimo queste due righe e controlla l'indirizzo di ciascuna.
  Pubblico previsto: il titolare e i parlanti adulti. La proposta dell'IA **non
  e' una fonte** (regola 1): la pagina controlla ogni parola che il modello
  dice attestata contro la voce o la frase che cita, mostra barrate quelle
  false e tratteggiate le ipotesi, e la proposta entra nei dati solo come
  correzione di un parlante («E' giusta» la copia nel modulo di correzione,
  con una nota che dice da dove viene; la persona la rilegge e la invia).
  Le istruzioni del modello stanno in un posto solo,
  `traduttore/modello.py` (`ISTRUZIONI_FRASE`, `MODELLI_PAGINA`), e arrivano
  alla pagina nei dati.
- **Un rimando non e' una richiesta.** Nella pagina si puo' mettere un
  `<a href>` verso la fonte di una voce — e nella colonna del significato
  moderno c'e', perche' una fonte citata e non cliccabile e' una dichiarazione.
  Quello che non si puo' mettere e' `src=` verso l'esterno, e non si puo' fare
  `fetch()` dal codice. Il controllo nella CI guarda le risorse e le chiamate,
  non i collegamenti, e guarda il motivo per cui esiste: se il divieto si
  allargasse ai rimandi, l'unica cosa che si perderebbe e' la possibilità di
  andare a verificare una fonte.
- **Nessun account, nessun server, nessuna telemetria.**
- **Niente dati degli studenti nel repository.** Vale anche per le voci dei
  compagni di classe, che sono la cosa che il progetto vorrebbe di piu' e che
  non ci devono stare.
- **Le due copie della logica devono essere identiche.** Il motore esiste in
  Python (`sorgenti/traduttore/motore.py`) e in JavaScript
  (`sorgenti/modello.html`). Non e' una duplicazione tollerata: e' un rischio
  dichiarato. Se le due divergono la pagina mente, e chi legge la pagina ha
  ragione di crederle. Se cambi un livello, cambi entrambi, nello stesso
  commit, e poi lanci `prove/controlla_equivalenza.py`, che confronta le
  risposte delle due copie frase per frase sulle stesse frasi. Il confronto
  e' sulle risposte e non sul codice: le due copie possono essere scritte
  diversamente e vanno bene finche' dicono la stessa cosa.
- **Il livello IA non e' una fonte.** Non entra nel glossario, non entra nel
  corpus, e non si usa senza chiave. Se qualcuno lo toglie, il progetto
  funziona lo stesso: e' il test che garantisce che sia davvero facoltativo.
  Quello che produce viene scritto in `dati/proposte/` e li resta finche' una
  persona non lo verifica: **una proposta non si dichiara documentata**, e i
  controlli M1 e M2 falliscono se qualcuno le mette dentro un `fonte`.

## 3. Prima di dichiarare finito

```bash
cd traduttore-ferrarese
export PYTHONPATH=sorgenti
python3 -m traduttore.cli verbi            # le forme verbali attestate e i buchi
python3 prove/test_traduttore.py           # 500 test
python3 -m traduttore.cli italiano         # che cos'e' una parola in
                                           # italiano, e il buco
python3 prove/ci_locale.py                 # i passi del workflow, in locale
python3 prove/scanner.py                   # caratteri sbagliati
python3 -m traduttore.cli verifica         # i controlli sui dati
python3 prove/controlla_equivalenza.py     # la pagina dice come il motore
python3 prove/controlla_mutazioni.py       # i test prendono le
                                           # decisioni rotte? quattro
                                           # minuti e mezzo
```

Devono uscire tutti senza errori. Se hai toccato `dati/`, aggiungi anche:

```bash
python3 -m traduttore.cli impara     # rigenera dati/regole.json
python3 -m traduttore.cli web        # rigenera TUTTE le pagine in web/
python3 -m traduttore.cli buchi      # i numeri di quello che manca
```

`web` non genera una pagina ma **quarantasette**: la home, il traduttore, l'indice
del glossario, trentanove fette, le frasi, i suoni, le regole, la verifica
a campione e la revisione. Il comando stampa il peso di
ognuna, e quel peso e' un numero che va guardato: una pagina che torna a
diversi megabyte e' la divisione annullata da qualche parte. Le pagine si
aggiungono in `PAGINE` dentro `sorgenti/costruisci_web.py`, mai a mano.

`prove/controlla_equivalenza.py` confronta Python e JavaScript su
`web/traduttore.html`, che e' l'unica pagina con il motore e i dati che il
motore usa. Se lo sposti, sposta anche quella riga.

E se hai toccato `dati/fonetica.jsonl`, anche i suoni generati, che sono un
file generato come gli altri e va committato insieme al manifesto:

```bash
python3 raccolta/sintetizza.py       # rigenera web/sintesi/ e dati/sintesi.jsonl
python3 raccolta/bigoni.py           # raccoglie il vocabolario di R. Bigoni
```

`raccolta/bigoni.py` parla con la rete e scrive in `raccolta/grezzi/`, che
non e' tracciato perche' si ricrea con una riga. Non scrive mai il
glossario: raccoglie, e quello che diventa voce e' una decisione che passa
dai controlli. Lo script **non scrive niente** se quello che arriva non
tiene: una raccolta vuota sembrerebbe una raccolta riuscita.

Il comando esce con un codice diverso da zero e **non scrive niente** se
`espeak-ng` non e' installato: un suono prodotto da un programma non
dichiarato non sarebbe verificabile da nessuno.

`buchi` non e' un controllo e non fallisce mai: conta quello che il progetto
sa di non sapere e scrive **perche'** manca. Se hai aggiunto una riga che
chiude un buco, il numero deve scendere: se non scende, o il numero e' sbagliato o
la riga non chiude il buco che dice di chiudere.

E committa anche i due file generati. Un repository in cui il file delle
regole non corrisponde a quello che i dati produrrebbero mente sul proprio
contenuto, e il workflow `verifica.yml` lo segnala.

E se la modifica cambia il comportamento o i dati, **una riga in
`REGISTRO.md`**: la versione, e il motivo in una frase. Una versione senza un
motivo e' un numero, e il motivo di una decisione non si ricava dal codice.

Se hai toccato una voce, la copia le due cose che viaggiano con lei:
la sua **varieta'** (`dati/varieta.json` e `dati/glossario.jsonl`) e la sua
**trascrizione IPA** (`dati/fonetica.jsonl`). Una voce nuova senza varieta'
fallisce G8; una voce nuova senza IPA non fallisce niente, e va comunque
segnalata come un buco.

## 4. I controlli non correggono

`verifica_dati.py` segnala, non corregge. Il motivo e' dichiarato nel modulo: il
glossario e' un fatto, e un fatto non si corregge in automatico. Se un
controllo segnala un problema, la correzione la fa una persona e la risolve
nel campo giusto.

I codici da conoscere:

| Codice | Controllo |
|---|---|
| G1, G2 | voce senza id, id duplicato |
| G3 | voce con un lato solo |
| **G4** | **attendibilita `D` senza fonte** |
| G5 | attendibilita fuori dall'insieme |
| G6 | fonte troppo breve per essere controllabile |
| G7 | voce non verificata ma dichiarata documentata |
| **G8** | **voce senza `varieta'`** |
| G9 | `varieta` fuori dall'insieme delle cinque |
| **G10** | **significato moderno senza `fonte_moderno`** |
| G11, G12 | fonte del significato moderno senza significato, sinonimi senza significato (avvisi) |
| V1&ndash;V6 | tassonomia: codici duplicati, nomi che non nominano, senza territorio, senza fonte, varieta' assente |
| C1&ndash;C6 | coppie: id, lati, fonte, tipo, attendibilita |
| **C7, C8** | **coppia senza `varieta'`, `varieta` fuori dall'insieme** |
| P1&ndash;P5 | proverbi: id, lati, forme letteraria e popolare, fonte |
| R1, R2 | regole sotto soglia, regole con un solo esempio |
| F1&ndash;F14 | IPA: id, forma, vuoto, simboli che non sono IPA, riferimento ignoto, attendibilita, `D` senza fonte, varieta' discordi dalla voce, due trascrizioni della stessa scrittura, varieta' con parole e senza suoni |
| A1&ndash;A10 | audio: id, file, `pubblicabile` senza consenso o senza licenza, varieta', contesto, livello CEFR, consenso senza voce dichiarata, file che non c'e' |
| **D1** | **id in `dati/da_verificare/` che compare anche nei dati attivi** |
| D2 | voce in attesa che si dichiara documentata (avviso) |
| K1&ndash;K9 | verifica a campione: estrazioni senza seme o con voci di un'altra fonte, **giudizio su una voce non estratta (K5)**, esito fuori dai tre, giudizio senza chi o data; vedi `dati/campioni/README.md` |
| M1&ndash;M4 | proposte IA: stato fuori dall'insieme, **campo `fonte` o `attendibilita D` su una proposta**, id citato inesistente, promozione che non esiste |
| X1&ndash;X10 | correzioni: id, chi, varieta', lati, pronuncia fra quadre, stato, righe create, data, motivo del rifiuto; vedi `dati/correzioni/README.md` |
| Z1&ndash;Z5 | inferenze e regole di frase: **un'inferenza con `fonte` o `attendibilita D`**, senza le correzioni da cui viene, su una voce che non c'e'; regola di frase con un contesto falso o **senza le correzioni che la sostengono** |

## 4 bis. Le correzioni: archiviate subito, nel traduttore con un margine

Le correzioni arrivano dalla pagina del traduttore con il pulsante «Invia»: il
workflow `Correzioni` le archivia in `dati/correzioni/correzioni.jsonl` **da
verificare**, e non fanno ancora parte del traduttore. Ne fanno parte i loro
**elementi** — una parola, una parola funzionale nel suo contesto, una regola di
grafia — quando hanno il loro **margine**: abbastanza correzioni concordi e
nessuna contraria (soglie in `dati/correzioni/soglie.json`), oppure una
conferma a mano. Lo fa `correzioni promuovi`, che il workflow lancia a ogni
invio. Il procedimento e' in `dati/correzioni/README.md`, ed e' lo stesso per
una persona e per Claude.

**Chi non ha un account** (0.52) risponde dalla pagina `revisione.html` dopo aver
detto chi e' (nome, paese, varieta', consenso; 18 anni) e manda le risposte a chi
cura il progetto con il menu del telefono; chi cura il progetto le incolla nella
pagina e le invia con il suo token. Le righe restano firmate da chi ha risposto:
non si riscrive mai il `chi` di una riga ricevuta, e non si accettano righe senza
nome. Il workflow resta chiuso a chi ha accesso al repository, che fa da garante.

Due cose non si fanno: scrivere a mano in `dati/regole_frase.json` (una regola
di frase viene solo da correzioni promosse) e dichiarare `D` una voce che viene
da una regola di grafia (resta `I` e `da_verificare`: e' la regola applicata,
non un ascolto).

Il contesto di una parola funzionale e' la prima lettera della parola
**ferrarese** che segue (0.41): il motore la conosce nel secondo passaggio
(`sorgenti/traduttore/grammatica.py`), e la correzione la scrive. Le forme
ricavate — `plurale` e `analogia` — non sono attestate: non si dichiarano `D` e
non si scrivono nel glossario; se una e' sbagliata la si corregge con una
correzione, che entra come voce che corregge.

**Ogni correzione ha la sua varieta', e conta solo dentro di essa** (0.59). Il
margine si conta fra correzioni della stessa varieta' (la chiave dell'elemento
porta `@centrale`, `@occidentale`...; per il cittadino resta quella di prima), e
quello che una correzione crea — voce, regola di frase, coppia — porta la sua
varieta'. Il traduttore parla il **cittadino** (`glossario.VARIETA_DEL_TRADUTTORE`,
copia in pagina): dall'italiano rispondono solo voci, coppie e regole del
cittadino; quelle delle altre varieta' stanno nel glossario e nelle pagine con
la loro etichetta, e si riconoscono dal ferrarese. La varieta' si ricava dal
**luogo** secondo `dati/varieta.json`, non dall'etichetta che la persona si da':
«Villanova» di Ferrara (Villanova di Denore) e' fuori dalle mura, quindi
`centrale`. Una correzione con la varieta' sbagliata si respinge con il motivo e
si reimporta con quella giusta, firmata dalla stessa persona.

La grafia e' una sola, all'italiana (0.42): le voci di Bigoni si convertono
**alla lettura** con `sorgenti/traduttore/grafia.py`, e `dati/glossario.jsonl`
resta come la fonte lo scrive. Non si riscrivono a mano le forme di S006 nel
file; una regola di conversione nuova si dichiara in
`dati/conversione_bigoni.json` con un esempio, e i test controllano gli esempi.

## 5. Le cose che non si fanno

- **Non si scrive una regola morfologica a mano.** Si mette la coppia nel
  corpus e si rilancia `impara`. Una regola senza esempi non ha accordo, e
  senza accordo non viene salvata.
- **Non si aggiunge una voce al glossario senza la fonte.** Se la fonte non si
  conosce, la voce non entra. Punto.
- **Non si tira fuori niente da `dati/da_verificare/` per usarlo.** Quel
  materiale e' nostro e non pubblicabile finche' la licenza della sua fonte
  non e' verificata. Il posto giusto di una voce con licenza non verificata e'
  quella fila, non il glossario: «lo metto su e poi se ne parla» e' il modo in
  cui una fonte non verificata finisce pubblicata.
- **Non si tira a indovinare.** Se una parola non si trova, il motore restituisce
  la parola di partenza e un buco, ed e' il comportamento giusto.
- **Non si registra audio senza consenso scritto.** E non si pubblica un brano
  senza consenso, nemmeno in un repository privato, nemmeno «solo per prova».
  Le tre condizioni sono `consenso`, `licenza` e `pubblicabile`, e servono
  tutte e tre: copiare un file in `web/audio/` **e' pubblicarlo**. Il
  consenso si firma prima di premere il pulsante, con
  `audio/modello-consenso.txt`, e la copia firmata non entra nel repository.
- **Non si scrive una trascrizione IPA come se fosse stata ascoltata.** Il
  campo `fonte` dice da dove viene la **scrittura**. Una trascrizione con
  `attendibilita: "D"` senza il nome di chi ha ascoltato, dove e quando e' una
  dichiarazione falsa, e il controllo **F9** la blocca.
- **Non si scrive una regola fonetica che nessuna fonte dichiari.** Dove le
  fonti non dicono niente (la `z` intervocalica, la `s` intervocalica) si
  lascia la nota e si resta `da_verificare`. E non si mette l'accento tonico
  se la fonte non lo marca.
- **Non si usa una voce ferrarese come se fosse un'altra varieta'.** Le cinque
  sono `cittadino`, `centrale`, `occidentale`, `orientale`, `transpadano`, e
  ogni voce porta la sua. Non si aggiunge una sesta: un elenco aperto
  finisce per voler dire qualunque cosa.
- **Non si scrive un significato moderno di testa.** `moderno` e' l'unico
  campo del glossario che puo' essere riempito senza aver guardato un
  dizionario, e per questo porta **sempre** con se' `fonte_moderno`: l'articolo
  da cui la definizione e' presa. Il controllo **G10** lo blocca. E vale
  anche per i sinonimi: si mettono quelli che la fonte dà, non quelli che
  verrebbero bene.

## 6. Le domande aperte, e dove stanno

Le questioni aperte di questo progetto sono poche, e nessuna e' bloccante per
lavorare:

1. ~~**Quante ore di registrazione servono**~~ **Risposto il 2026-10-03**, non
   chiuso: la stima e la sua aritmetica sono in `STIMA-AUDIO.md`. Il gioco ha
   **150 livelli di ferrarese** (i 900 sono la somma delle sei lingue) e serve
   circa un'ora di audio pulito ogni trenta livelli: **due ore e mezza per
   l'anno 1, quindici per tutta la progressione**. Il numero che non e' un
   numero e' **quante persone**: trenta, di cinque varietà diverse, che
   dicano di sì. La stima va rifatta con il primo dato vero.
2. ~~**Il glossario deve contenere solo il ferrarese cittadino o anche le
   altre varieta'.**~~ **Deciso il 2026-10-03: tutte e cinque, distinte.**
   `varieta` e' un campo obbligatorio del glossario e delle coppie (controlli
   G8, G9, C7, C8), `dati/varieta.json` tiene la tassonomia con i territori
   e la fonte, e quattro varieta' su cinque sono **vuote dichiarate**. La
   domanda che resta e' chi le riempi e come: comincia dall'occidentale, dove
   la differenza dal cittadino si sente di piu'.
   **Dal 2026-12-05 (0.59)** il centrale non e' piu' vuoto (due parole, una
   regola di frase, sei frasi di una parlante di Villanova di Denore) e il
   motore distingue le varieta' (§4 bis). Il traduttore pero' parla solo il
   cittadino: una scelta della varieta' nella pagina avra' senso quando una
   seconda varieta' avra' abbastanza voci da non essere solo buchi.
3. **Chi approva le proposte del livello IA.** La destinazione esiste e
   funziona: `dati/proposte/proposte.jsonl`, con il modulo `proposte.py`, i
   controlli M1&ndash;M4 e il comando `proposte`. Resta aperto **chi** approva e
   con quale criterio: fino a che non e' deciso, la regola e' la piu'
   conservatrice possibile — una proposta resta `da rivedere` e nessuno la
   tocca.
4. **Chi verifica le trascrizioni IPA e con quale criterio di pagamento.** Le
   28 righe di `dati/fonetica.jsonl` sono tutte `I` e `da_verificare`: sono
   una lettura della grafia, non un ascolto. Passarle a `D` richiede un
   parlante, e il progetto non ha ancora deciso chi sia e come si faccia a
   registrare il fatto.
5. **Quale fonte dichiara che una parola e' antica.** La colonna «in italiano di
   oggi» risponde a «che cosa vuol dire *ardiglione*», ma non a «*ardiglione*
   e' una parola antica?». Wiktionary non marchia l'obsoleto: non esiste un
   template che lo dichiari, quindi non si puo' chiedere alla fonte e il modulo
   `raccolta/moderni.py` **non prova a indovinarlo con la grafia** — nessun
   segno ortografico distingue «ardiglione», che e' arcaico, da «cane», che
   non lo e'. La domanda che resta aperta e' se il progetto debba comprare un
   vocabolario che marchi l'obsoleto, o se basta la definizione.
6. **Le quarantasette pagine sono giuste?** Il sito e' stato diviso perche' la
   pagina unica pesava 6,2 megabyte, e la divisione ha funzionato. Restano
   pero' due scelte che sono di Pietro e non dello script: `VOCI_PER_FETTA` in
   `costruisci_web.py` e' 500 e da li' dipende quanto pesa una pagina, e la
   ricerca guarda solo la fetta aperta. Se in classe si cercano parole sparse
   e si finisce a girare di fetta in fetta, il numero da cambiare e' il primo.
   Come si chiude il limite della ricerca — un indice delle parole senza la
   voce dentro — e' una scelta, perche' un indice del glossario intero
   riporterebbe il peso che si e' appena tolto.

7. **Un suono generato puo' passare per una voce?** La domanda ha gia' una
   risposta — no — ma il **come** merita di stare scritto, perche' e' il punto
   dove questo progetto rischia di mentire. Le due cartelle di suoni sono
   separate dal manifesto e dai **nomi dei file**, non dal contenuto: dentro
   un `wav` generato non c'e' la parola «espeak» e un controllo che la
   cercasse passerebbe per sempre senza guardare niente. I tre controlli che
   tengono la separazione sono **Y1d** (ogni suono dichiara che e' generato),
   **Y3b** (nessun nome di un suono generato dentro `web/audio/`) e **Y4**
   (nessun suono per una parola con un dubbio dichiarato). Se un giorno
   diventassero solo una convenzione scritta qui, il conto dei brani di persone
   vere diventerebbe falso e nessuno se ne accorgerebbe.

8. **Le parole funzionali entrano nel glossario o no.** Il glossario non ne
   ha quasi nessuna: fra 131 parole funzionali dell'elenco di `copertura.py`,
   38 ci sono e 93 passano invariate, quindi una frase come «il cane e' a casa»
   esce con due buchi. La domanda **non e'** «quale fonte le dichiara»: la
   fonte c'e' gia' ed e' la piu' forte del progetto. Il Ferri 1889 dichiara
   `Sòra` (sopra, pag. 386), `Fora` (fuori, pag. 150), `Còl` (col e collo,
   pag. 92), `Fra` (frate e fra/tra, pag. 151), `Con` (pag. 94), `In` (pag. 187),
   `Tra` (pag. 439), `La` (pag. 213), `Se` (pag. 364), `Che` (pag. 87) e `Un`
   (pag. 450). Sono state **scartate di proposito** dal generatore meccanico, e
   il motivo della scelta e' in `raccolta/costruisci_meccanico.py`: due motivi
   buoni (una voce per «La» fa scrivere «La porta» anche quando il soggetto e'
   un nome proprio, e le voci non distinguono le due lingue) e un costo
   dichiarato (una frase intera non e' traducibile).
   
   La domanda aperta e' quindi di **policy**, non di fonte: si tiene la scelta
   e si vive con il buco, oppure si ammette un elenco separato di forme
   funzionali con la pagina, sapendo che il motore non le tratta e che il
   gioco dovrebbe accettarle come riempimento. Finche' la risposta non c'e',
   il buco resta dichiarato e non si aggiunge niente a mano.

   **Una strada aperta il 2026-11-05 (0.40):** le parole funzionali entrano
   dalle **correzioni** dei parlanti, come regole di frase che guardano la
   parola che segue («il» davanti a consonante → `al`), in
   `dati/regole_frase.json`, quando hanno il loro margine. Non e' l'elenco del
   Ferri e non risolve la domanda per il Ferri: e' un elenco che si costruisce
   con le correzioni, una regola alla volta.

9. ~~**Il glossario e' scritto in tre grafie, e nessuna e' dichiarata quella di
   riferimento.**~~ **Risposto il 2026-11-05 (0.42): una grafia sola,
   all'italiana**, scelta da chi usa il sito. Le voci di Bigoni si convertono
   alla lettura con `sorgenti/traduttore/grafia.py` e `dati/glossario.jsonl`
   resta come la fonte lo scrive (§4 bis); la precisione di Bigoni resta nella
   pronuncia IPA. Il testo qui sotto e' la domanda com'era, per la storia.
   (Aperta il 2026-10-06.) Il campo `ferrarese` contiene la
   forma come la scrive la fonte: la grafia del Ferri 1889 (S004, 10387 voci),
   l'alfabeto fonetico di Bigoni (S006, 6352 voci, di cui 3400 con segni come
   `ŋ`, `ɣ`, `š`) e la grafia di Musacchi (S020, 631 voci). Il risultato e'
   che **1631 lemmi italiani** hanno forme diverse secondo la fonte
   (*mangiare* → `magnàr` e `mañàr`, *ragione* → `rasón` e `rašóŋ`), e chi usa
   il traduttore non sa quale delle due sia «la» parola. Tenere la forma della
   fonte e' giusto: e' il fatto. La domanda e' se aggiungere un campo
   **derivato**, generato da `dati/conversione_bigoni.json` e mai scritto a
   mano, con una grafia comune per la pagina e per il gioco, e quale grafia
   debba essere (oggi la conversione porta verso quella del glossario, cioe'
   verso il Ferri). Lo stesso problema morde `ascolto-ferrarese`: il vincolo di
   lessico non puo' scegliere fra due scritture dello stesso suono.

10. **I permessi delle fonti sono dichiarati, non documentati.** (Aperta il
    2026-10-06.) S006, S015, S020 e S022 sono `licenza_verificata: true`
    perche' il titolare del progetto dichiara di avere il permesso; nel
    repository non c'e' il documento, e da quei permessi dipendono circa
    settemila voci. Non e' un errore, ed e' scritto in ogni nota; ma fra vent'anni
    chi legge deve poter risalire alla prova. Serve, fuori dal repository, la
    copia del messaggio con data e canale, e nel campo `nota` della fonte una
    riga che dica dove e' conservata. Per S020 c'e' un dubbio in piu': il file
    viene da un sito di download, e la frase dell'autore autorizza ad
    «aggiungere, correggere», non esplicitamente a ripubblicare.

11. **L'obiettivo, e quanta verifica umana costa.** (Dichiarato dal titolare
    il 2026-10-08.) Il progetto deve diventare **il punto di accesso a tutta
    la conoscenza disponibile sulla lingua ferrarese**, e la verifica umana
    deve essere **a campione e la minima possibile**. Le due cose insieme
    hanno una conseguenza che va scritta: le voci resteranno quasi tutte `I`,
    e il numero che dice quanto ci si puo' fidare di una fonte non puo'
    venire dal verificare ogni voce. Deve venire da un **campione**: per ogni
    fonte, un certo numero di voci estratte a caso con un seme dichiarato,
    controllate da una persona, e l'esito scritto in un file con chi, quando e
    su quale libro. Da li' si ricava un tasso di errore per fonte con il suo
    intervallo, e quel tasso va in pagina accanto alla fonte.

    **Costruito il 2026-10-29** (versione 0.35): `dati/campioni/`, il comando
    `campione`, la pagina `web/verifica.html` e i controlli K1–K9; il protocollo
    e' in `dati/campioni/README.md`.
    **Dalla 0.46** c'e' anche la verifica di un parlante su voci o insiemi
    dichiarati, che porta la voce a `D`: `dati/verifiche/README.md`. Le prime tre estrazioni sono di 20 voci
    ciascuna per S004, S006 e S020. **Resta aperto**: (a) se un giudizio
    `si_dice` debba promuovere la voce, e a che cosa — oggi non la tocca; (b)
    quanto grande deve essere il campione perche' il tasso di una fonte sia
    «abbastanza» stretto per pubblicarlo accanto alla fonte; (c) chi giudica le
    varieta' che il titolare non parla.

12. **Il patto con `ascolto-ferrarese`.** Il fratello legge `dati/` di questo
    repository e ne fissa il numero di righe. Fino al 2026-10-08 lo leggeva
    dall'ultima versione di `main`, quindi ogni modifica ai dati qui rompeva la
    CI di la' senza che questo repository lo sapesse. Ora il fratello dichiara
    il commit che legge (vedi il suo README): cambiare i dati qui non rompe
    niente di la', e aggiornare il patto e' una scelta esplicita.
    Il 2026-11-20 il patto e' stato portato dalla 0.34 alla 0.56 (glossario
    19073 righe, coppie 52): il viaggio di andata e ritorno resta al 96%.
    Il 2026-12-09 alla 0.60 (commit 699570d: glossario 19075, coppie 58).
    Il 2026-12-22 alla 0.65 (commit 4464c0d), con gli stessi numeri: fra le due
    versioni i dati che legge non sono cambiati.

13. **Come cresce il traduttore se arrivano correzioni e non fonti.** (Aperta
    il 2026-12-05.) Il titolare prevede poche fonti nuove e molte correzioni.
    Il motore e' **deterministico**: dizionario, tabelle e regole dichiarate,
    con la fonte di ogni pezzo; il livello IA e' facoltativo e scrive solo
    proposte. Un piccolo modello di traduzione addestrato sul ferrarese non e'
    possibile con questi dati (52 frasi parallele, voci quasi tutte non
    verificate) e romperebbe la regola 1: scriverebbe ferrarese plausibile e
    inventato. Il collo di bottiglia e' il **tempo dei parlanti**, e due
    leve lo allargano senza cambiare il principio: (a) un modello linguistico
    generale usato **fuori linea** per preparare traduzioni candidate delle
    frasi da chiedere (con il glossario e le regole come contesto), cosi' che
    il parlante dica «si'» o corregga invece di scrivere da zero, e i
    candidati restino proposte (`dati/proposte/`, M1–M4) finche' un parlante
    non li conferma; (b) scegliere le domande per **valore atteso**
    (frequenza della parola per incertezza della risposta), come fa gia' il
    gruppo «Le letture più dubbie». Resta da decidere anche la soglia del
    margine (2 persone concordi): con pochi parlanti per varieta' puo'
    fermare tutto, e la conferma del curatore (`correzioni conferma`) e' oggi
    l'unica scorciatoia.
    *Stato al 2026-12-08 (0.60):* la leva (a) esiste anche **in linea**, nel
    pannello IA della pagina del traduttore (§2): il parlante chiede una
    proposta, la pagina la controlla parola per parola contro i dati, e il
    parlante la conferma o la corregge nel modulo di correzione. Restano
    aperti: la versione fuori linea per le domande della revisione, e il
    valore atteso.
    *Stato al 2026-12-09 (0.61):* la leva (b) e' fatta. La revisione comincia
    da «Prima queste» (valore atteso = frequenza della parola per
    incertezza del motore) e da «Le parole frequenti che mancano»; le forme
    dei verbi su cui le fonti non concordano davvero sono domande (F16
    riassume quelle che differiscono solo per la grafia). Dettagli in
    `dati/revisione/README.md`.
    *Stato al 2026-12-09 (0.62):* la proposta dell'IA ha una misura:
    `traduttore.cli prova-ia` (`sorgenti/traduttore/prova_ia.py`), che lascia
    fuori una frase parallela alla volta e confronta motore e modello con il
    ferrarese vero. Gira a mano nella CI con un servizio gratuito compatibile
    con OpenAI (predefinito Gemini, chiave gratuita nel segreto
    `PROVA_IA_CHIAVE`; dalla 0.63, perche' GitHub Models e' stato ritirato il
    2026-07-30): il titolare non vuole chiavi a pagamento per il progetto. Non e' un'eccezione alla regola di rete del §2, che vale
    per la pagina e il gioco: e' uno strumento della CI, come il livello 4 da
    terminale. I risultati datati vanno in `misure/prova-ia/`.
    *Stato al 2026-12-09 (0.64):* prima misura, senza rete (nessun servizio
    gratuito disponibile: Gemini gratuito negato al progetto del titolare):
    Claude Sonnet 14 esatte su 52 contro 12 del motore, F1 0,611 contro
    0,574, 0 fonti false. Guadagno piccolo: la leva (a) in anticipo (proposte
    dell'IA come risposta da confermare) **non** si fa per ora. Da rifare
    quando ci saranno frasi d'uso comune risposte dai parlanti.

## 7. Il rapporto con «I cinque duchi»

Il gioco non incorpora il traduttore: il gioco usa i **dati**, cioe' il
glossario, le coppie e i brani. Il traduttore e' lo strumento con cui quei dati
si producono e si controllano.

Quindi la domanda giusta davanti a una modifica non e' «funziona?» ma «**il
gioco la puo' usare cosi'?**». Una traduzione con un buco non si puo' mettere
in un livello. Ecco perche' il motore calcola `da_pubblicare` e il perche'
quel campo esiste: e' il confine fra quello che si puo' mostrare a uno
studente e quello che va ancora verificato.

Per il resto vale `i-cinque-duchi/AGENTS.md`, che non si riassume qui.