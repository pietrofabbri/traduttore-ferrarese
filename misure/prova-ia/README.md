# Le prove dell'IA

Le misure di quanto vale la proposta del pannello IA del traduttore
(`sorgenti/traduttore/prova_ia.py`, AGENTS.md §6 punto 13). **Non sono dati
del ferrarese**: non si leggono come fonte, e per questo non stanno in `dati/`.

Ogni prova ha tre file con la data: il riassunto e frase per frase (`.md`), lo
stesso in JSON (`.json`) e, per le prove senza rete, le risposte importate
(`risposte-*.jsonl`), perche' chiunque possa rifare la misura con
`python3 -m traduttore.cli prova-ia --risposte FILE`.

## 2026-12-09 — Claude Sonnet, senza rete

**Come.** Nessun servizio gratuito era disponibile: GitHub Models e' stato
ritirato il 2026-07-30, e il livello gratuito di Gemini non e' disponibile per
il progetto Google del titolare (Google chiede la fatturazione). La prova e'
stata fatta in due tempi: `prova-ia --esporta` ha scritto i 52 contesti (senza
il ferrarese vero) in 4 blocchi indipendenti, e tre agenti Claude Sonnet
separati, ognuno con il suo blocco, le istruzioni `ISTRUZIONI_FRASE` e il
divieto di leggere altro, hanno scritto una risposta per frase.

**Un primo tentativo e' stato buttato**: un agente solo con tutti i 52
contesti trovava la risposta di una frase fra le frasi vicine di un'altra
(F0013 nel contesto di F0044), e risultava 27 esatte su 52. Da qui
`blocchi_indipendenti`.

**Risultato.**

| chi | esatte su 52 | F1 parole | meglio / peggio del motore | parole false | ipotesi |
|---|---|---|---|---|---|
| motore | 12 | 0,574 | | | |
| Claude Sonnet | 14 | 0,611 | 10 / 9 | 0 | 100 |

**Che cosa vuol dire.**

- Il guadagno e' piccolo: due frasi esatte in piu', e sulle frasi in cui i due
  differiscono l'IA vince 10 volte e perde 9. Non e' abbastanza per mettere
  proposte dell'IA davanti ai parlanti come risposta da confermare: per ora la
  revisione resta sulle proposte del motore.
- L'IA **non ha mai citato una fonte falsa** (0 parole false su 52 frasi) e ha
  dichiarato come ipotesi 100 parole: le istruzioni e il controllo della pagina
  funzionano, e le sue proposte si leggono per quello che sono.
- Dove vince, vince sulla grammatica che il motore non ha (`an gh'è` per «non
  c'è», `Picia e dài`, `Butàrs`, `essar`); dove perde, perde sulle locuzioni che
  nessun contesto contiene (`al diàvul va sul mantvàn`, `Rùza dil budèll`) e
  quando corregge parole del motore che erano giuste (`il cart` → `al càrt`).
- Meta' delle 52 frasi sono modi di dire del Ferri, che nessun modello puo'
  indovinare senza conoscerli: la prova sottostima l'IA sulle frasi d'uso
  comune. Una prova su frasi d'uso comune richiede frasi d'uso comune vere, cioe'
  risposte dei parlanti nel gruppo «Frasi».

**Limiti.** 52 frasi, una sola esecuzione, un solo modello; l'agente non e'
l'API del pannello (stesse istruzioni e stesso contesto, ma un'altra cornice);
le regole imparate non si reimparano per ogni frase lasciata fuori.
