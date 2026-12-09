# HP 9000: una sola scheda — 8 dicembre 2026

Il proprietario ha richiesto esplicitamente di accorpare HP9000/310, /320,
/330, /332, /340, /360, /370, /380 e /382, accettando la perdita dei dettagli
per avere un catalogo più fruibile. Questa operazione è una scelta editoriale
sulla rappresentazione della famiglia: i nove modelli non vengono dichiarati
storicamente identici.

## Risultato nel database

- Rimane **HP 9000, ID 516**, con la foto del Model 310 già presente.
- Gli otto computer **517–524** e i loro dati dipendenti sono eliminati
  fisicamente dalle tabelle principali. Nessun filtro del frontend nasconde
  schede ancora esistenti.
- Una sola scheda tecnica, con **otto specifiche** riferite al **9000/310**:
  Motorola MC68010 a 10 MHz, 1 MB di RAM, video monocromatico, HP-IB,
  RS-232/HP-HIL, memorizzazione esterna, contenitore modulare e HP-UX.
- Una commercializzazione di riferimento nel **1985**, con prezzo
  **5.055 USD, listino 1986**. Il prezzo non viene esteso a tutti gli HP 9000.
- I vecchi nomi rimangono esclusivamente come nove alias di ricerca,
  diretti alla scheda comune. Non hanno ambiti di configurazione o prezzi
  che rigenerino riquadri separati.

Il totale passa da **1.110 a 1.102 sistemi**. Nessun dato degli altri
computer viene cambiato, comprese le modifiche manuali dell'ultimo export
`catalog-20261208-171513-cb9d5228`.

Le specifiche, le date, i prezzi e le note dei modelli differenti non sono
concatenati. Le informazioni precedenti sono conservate soltanto nell'audit
locale, senza nuove sezioni «provenienza dati accorpati» nella scheda.
Non vengono cancellati file fotografici dal disco.

## Fonti e configurazione di riferimento

[HP Computer Museum, Model 310](https://www.hpmuseum.net/display_item.php?hw=120)
riporta introduzione nel 1985, CPU 68010 a 10 MHz, 1 MB di RAM, interfacce
integrate e prezzo con riferimento al catalogo HP 1986, pagina 70.
È stata utilizzata la copia consultata nella precedente ricerca, con hash
in `research.json`: una nuova richiesta al sito l'8 dicembre ha risposto
HTTP 403, senza tentativi di aggirare il blocco.

[Wikipedia, HP 9000 e serie 300](https://en.wikipedia.org/wiki/HP_9000)
fornisce il contesto della famiglia e di HP-UX. La serie 300 comprende
processori differenti: la scheda chiarisce che le caratteristiche numeriche
appartengono al Model 310 scelto come riferimento. La foto di Thomas Schanz
resta attribuita con la licenza CC BY-SA 4.0 già registrata.

## Applicazione al database sul Mac

Il catalogo incluso nel repository contiene il risultato per gli archivi
nuovi. Il database del Mac richiede l'applicazione del file una tantum
**`accorpa-hp9000.py`**, fornito in chat. Salvarlo in `~/Downloads/` ed
eseguire dalla cartella del progetto, con l'API attiva:

```bash
docker compose -p hhe-import-test exec -T api python < ~/Downloads/accorpa-hp9000.py
```

Il file usa le librerie già presenti nel container e non effettua chiamate
di rete. Non viene aggiunto ai moduli dell'applicazione o alla distribuzione.
Trova soltanto i modelli richiesti del produttore HP e mantiene l'identità
del 310, oppure la scheda comune già presente. I casi ambigui si interrompono
prima delle modifiche. Una seconda esecuzione non duplica o ricrea le schede.

Le modifiche sono atomiche: un errore annulla anche le eliminazioni.
Prima di scrivere viene conservato un audit dei dati precedenti.
Associazioni d'importazione obsolete, affermazioni da revisionare e attività
fotografiche pendenti dei modelli ritirati vengono invalidate, per evitare
riferimenti sospesi. Le altre attività non sono toccate.

## Verifiche

Copia PostgreSQL isolata dell'ultimo export del Mac: otto schede eliminate,
una famiglia, una configurazione e una commercializzazione; dati degli altri
modelli invariati. Verificate ricerche per tutti i nove nomi, suggerimenti di
confronto, API di catalogo/analisi/confronto, RAM esatta di **1.048.576 byte**,
fonti e prezzo di riferimento. Le vecchie otto URL restituiscono 404.

Provati ripetizione senza scritture, anche sul catalogo pubblico senza audit
privati, rifiuto delle ambiguità, annullamento dopo eliminazioni in caso di
errore e integrità delle chiavi esterne con importazioni e code pendenti.
`verification.json` registra i risultati e l'hash del file applicativo locale.

Passati anche i 12 test del pacchetto su SQLite. Immagine Docker API
ricostruita: primo e secondo avvio con 1.102 sistemi, una sola scheda HP 9000,
ricerche tramite alias, confronti e riesecuzione del file locale senza
scritture sul catalogo pubblicato verificati. Nessuna modifica al frontend.
