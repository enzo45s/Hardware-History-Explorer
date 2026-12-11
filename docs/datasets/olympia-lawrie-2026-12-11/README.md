# Olympia BOSS e Lawrie LTM Portable — 11 dicembre 2026

Revisione del catalogo `catalog-20261209-architecture-v1`, derivato dall’ultimo
export del proprietario. Nuovo pacchetto: `catalog-20261211-olympia-lawrie-v1`.
**1.108 sistemi, 163 produttori, 10.359 specifiche, 1.131 commercializzazioni,
7.601 fonti e 914 immagini** (5 locali, 909 esterne).

La ricerca fattuale revisionata è in [research.json](research.json). Il
[resoconto verificabile](../../public-catalog-verification-2026-12-11.json)
riporta le differenze per tabella. Nessuna tabella o scheda è stata eliminata;
i soli record esistenti rettificati sono Computer 609, Manufacturer 112,
Configuration 712/713 e Specification 1899. Le foto personali e tutti i
prezzi, le commercializzazioni e le fonti preesistenti restano identici.

## Olympia

Aggiunta una sola scheda **BOSS**, riutilizzando il produttore Olympia già
presente. Non viene creato un terzo marchio né accorpato AEG Olympia.
La configurazione di riferimento è **BOSS D · Z80**: Zilog Z80 a 4 MHz,
8 bit, 64 KB, CRT verde da 12 pollici, 80×28 caratteri, grafica 320×96,
Winchester da 5 MB e floppy da 608 KB. L’uscita TTL a otto colori riguarda un
monitor esterno, non lo schermo verde. Le varianti A/B/C sono descritte nelle
note, senza duplicare le schede o mescolare allestimenti.

Fonti consultate con HTTP 200:

- [Brochure originale System BOSS](https://altoma.re/files/olympia/boss/olympia_system_boss.pdf),
  pagine 7–11, scansione di 24 pagine, senza data editoriale certa.
  Specifiche estratte e controllate sulla pagina; il PDF non è redistribuito.
- [ISER, esemplare I1974 BOSS D/Z80](https://iser.wisski.data.fau.de/wisski/navigate/9350/view),
  Università di Erlangen: anno di costruzione 1980. Nel DB è un anno di
  riferimento qualificato, non una data di annuncio o prima vendita.

Alcune fonti secondarie mescolano 8085/Z80, risoluzioni e prezzi di versioni
non identificabili. Non sono state usate per sovrascrivere il manuale.
Nessun prezzo di lancio inventato. La foto museale non viene ripubblicata:
[l’istituto richiede consenso](https://iser.wisski.data.fau.de/impressum).
La ricerca Commons non ha individuato una foto BOSS corretta con licenza
verificabile: macchine per scrivere e Olympia People sono modelli diversi.

## Lawrie

Arricchiti **LTM Portable** e il profilo di **Lawrie T&M Ltd.** con testi
italiani, fonti e attribuzioni. Conservate le due piattaforme **BBC B+** e
**BBC Master**, rinominando le etichette generate dalla sola RAM; identificativi
e metadati delle configurazioni restano invariati.

Il Master documentato ha CPU GTE G65SC12 a 2 MHz, 128 KB di RAM, 128 KB di
ROM, CRT verde da 8 pollici, due floppy da 5,25 pollici, controller VL1772,
MOS 3.20, ADFS/DFS, coprocessore Acorn ADC06, porte, dimensioni approssimative,
peso di 17,5 kg e alimentazione di rete. Il riscontro documenta i 128 KB della
configurazione Master; non attesta la dotazione di ogni LTM commercializzato.
Questi dati non vengono copiati nella versione B+.

Fonti consultate con HTTP 200:

- [Chris’s Acorns, LTM Portable](https://chrisacorns.computinghistory.org.uk/Computers/LTMPortable.html):
  descrizione dettagliata dell’esemplare Master e riferimento al B+.
- [Chris’s Acorns, Lawrie](https://chrisacorns.computinghistory.org.uk/Companies.html#LTM):
  attività documentata del produttore, senza fondatori o date societarie certe.
- [Centre for Computing History, CH35252](https://www.computinghistory.org.uk/det/35252/LTM-Portable/):
  esemplare datato 1986. Conservato il riferimento di famiglia 1985/1986 già
  censito; il 1986 non viene trasformato nella data di lancio dell’intera serie.
- [Condizioni dell’archivio](https://chrisacorns.computinghistory.org.uk/):
  testi e foto propri di Chris Whytehead riutilizzabili in **CC BY-SA 3.0**;
  i documenti di terzi hanno diritti separati.

Aggiunta la [foto del Master](https://chrisacorns.computinghistory.org.uk/Pics/LTMPortableA.jpg)
con autore Chris Whytehead, pagina originale e licenza. Testi italiani
sintetizzati e adattati dall’archivio, con la stessa attribuzione e licenza.
L’etichetta RISHQ riguarda quell’esemplare: non prova una destinazione
universale della produzione. Logo, sede, fondatori, date societarie e prezzo
rimangono ignoti. Il sito 8bs era in timeout/503; la ricerca Stardot richiedeva
login: nessun accesso aggirato o scraping massivo.

## Installazioni già popolate

Il pacchetto viene installato solo su DB vuoti. Aggiornare il codice non
sostituisce il database personale. Per il Mac è fornito separatamente
`aggiorna-olympia-lawrie.py`, da scaricare e applicare una volta dopo un backup:

```bash
pwsh -NoProfile -File ./tools/Transfer-HheArchive.ps1 -Mode Export -ProjectName hardware-history-explorer
git fetch origin
git switch feat/catalog-cpu-architecture
git pull --ff-only
docker compose -p hardware-history-explorer up -d --build --wait --wait-timeout 900
docker compose -p hardware-history-explorer exec -T api python < ~/Downloads/aggiorna-olympia-lawrie.py
```

Lo script contiene i dati e non richiede chiamate a servizi esterni. Una sola
transazione, blocco catalogo, controllo preventivo di identità ambigue, audit
e aggiornamento della revisione usata dall’interfaccia. Aggiunge i dati mancanti,
conserva descrizioni personali, foto e specifiche differenti; non duplica i
record quando ripetuto. I dati ignorati per conflitto personale sono riportati
nell’output. Non ricrea configurazioni eliminate e non riesegue popolamenti
storici. Gli strumenti una tantum rimangono fuori dalla distribuzione runtime.

La UI conserva posizione e filtri della lista produttori al ritorno dal
profilo, anche con Indietro/Avanti, e distingue la posizione della lista sistemi
all’interno del produttore. Rimosso integralmente il report amministrativo
“Stato dei profili”, incluso l’endpoint; restano gestione manuale e fonti.
I crediti dei testi mostrano autore e licenza effettivi anche per fonti diverse
da Wikipedia.

## Verifica

- Suite backend: 854 test passati e 4 saltati; i due nuovi test del pacchetto
  sono stati corretti nel confronto tra oggetti data e stringhe ISO e rieseguiti
  con esito positivo (856 test complessivamente verificati).
- 100 test frontend; compilazione React/Vite di produzione riuscita.
- Browser: gestione produttori reale, navigazione/aggiornamenti reali,
  nuovo scenario Indietro/Avanti desktop e mobile, crediti LTM reali.
- Quattro test isolati dell’aggiornamento: idempotenza anche senza audit,
  conservazione dei dati personali, ambiguità preventiva e rollback completo.
- Docker Compose con PostgreSQL 16: build e caricamento del nuovo pacchetto;
  tutte le 1.108 schede API e le cinque immagini locali controllate. Secondo
  avvio riuscito, archivio conservato e ancora 1.108 sistemi.
- Applicazione dello script al pacchetto pubblico già aggiornato: nessuna
  aggiunta o duplicazione, anche senza gli audit privati del proprietario.

La build cloud usa l’override proxy già disponibile nel progetto e un bundle
CA attendibile. Non servono modifiche TLS nell’installazione locale del Mac.
Il confronto integrale delle tabelle è stato eseguito prima dei fixture dei
test browser. Nessun accesso diretto al Mac: il suo database cambia soltanto
quando il proprietario applica lo script oppure condivide un nuovo export.
