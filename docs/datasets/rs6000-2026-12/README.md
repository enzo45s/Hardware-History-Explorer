# IBM RS/6000 — revisione del 7 dicembre 2026

La scheda **568**, prima «RS/6000 Type 7009 Model C10 Server», diventa
**RS/6000** su richiesta del proprietario. Non viene aggiunto un altro sistema.
La singola scheda tecnica documenta una configurazione precisa:
**POWERserver 530, tipo 7013**, della prima generazione del 1990.
Non attribuisce le stesse caratteristiche a tutta la famiglia RS/6000.
Il precedente C10 del 1994, basato su PowerPC 601, è un modello differente:
CPU, frequenza, data e fonti specifiche del C10 vengono sostituiti, senza
creare un alias che dichiari equivalenti i due modelli.

## Dati documentati

La fonte principale è l'[annuncio IBM 190-021 del 15 febbraio 1990](https://www.ardent-tool.com/RS6000/190-021.txt),
conservato da Ardent Tool. Sono stati consultati anche
[IBM Heritage](https://www.ibm.com/history/risc) e la
[tabella dei modelli RS/6000](https://en.wikipedia.org/wiki/IBM_RS/6000).
Si riportano fatti in una sintesi italiana, senza ripubblicare i documenti IBM.
`research.json` contiene i valori e le citazioni associate a ogni specifica.

- CPU IBM POWER1 a **25 MHz**, cache istruzioni 8 KB e dati 64 KB.
- RAM di serie **16 MB**, massima **128 MB**, schede installate in coppie;
  bus memoria a 128 bit. Le unità interne sono binarie: IBM definisce
  esplicitamente il MB di memoria come 1.048.576 byte.
- Disco SCSI da **355 MB** decimali, floppy da 3,5 pollici, espansioni disco,
  CD-ROM e nastro opzionali; otto slot Micro Channel, uno occupato da SCSI.
- Porte seriali e parallela, connessioni per tastiera, mouse e tavoletta;
  AIX Version 3, telaio deskside, dimensioni, intervallo di peso e alimentatore.
- Annuncio: **15 febbraio 1990**. Commercializzazione riportata con precisione
  annuale **1990**, disponibilità prevista nel secondo trimestre: nessun
  giorno di prima consegna viene inventato.
- **36.935 USD**, listino statunitense all'annuncio per il POWERserver 530.
  Non è un prezzo universale della famiglia, né viene convertito in altre valute.

La scheda contiene **18 specifiche**, tutte collegate alle rispettive fonti,
una descrizione e tre note contestuali. La RAM principale resta separata
dall'espansione massima. Nessuno stato viene promosso automaticamente a verificato.

## Fotografia

È utilizzato [IBM RS6000 type 7013](https://commons.wikimedia.org/wiki/File:IBM_RS6000_type_7013.jpg),
foto di **epc su Flickr**, **CC BY-SA 2.0**, con autore, licenza e collegamento
Commons registrati nella galleria e nelle fonti. I metadati API e il wikitesto
sono stati controllati; il file è stato scaricato e aperto per esame visivo.
La foto mostra sistemi usati come file server IBM nel 1998: documenta il telaio
7013, **non prova che gli esemplari fotografati siano Model 530**. Questa
limitazione è riportata nella didascalia e nelle note della scheda.

Il file Commons «IBM RS-6000 7013 (1).jpg» non è stato usato: il titolo e la
descrizione originale («IBM AS/400») forniscono indicazioni contraddittorie.
Le fonti esterne possono cambiare disponibilità nel tempo.

## Applicazione al database sul Mac

Il catalogo incluso nel repository contiene già questa revisione, per gli
archivi nuovi. L'aggiornamento del codice **non sovrascrive i database esistenti**.
Per il database personale, salvare il file una tantum `aggiorna-rs6000.py`
fornito in chat in `~/Downloads/` ed eseguire dalla cartella del progetto:

```bash
docker compose -p hhe-import-test exec -T api python < ~/Downloads/aggiorna-rs6000.py
```

Il file usa le librerie già presenti nel container API, senza chiamate di rete.
Non viene aggiunto alla distribuzione o ai moduli dell'applicazione.
Sostituisce soltanto la scheda IBM individuata univocamente, conserva il suo
identificativo e non tocca altri sistemi. Un abbinamento ambiguo o una scheda
già modificata in modo incompatibile interrompono l'operazione.

I valori precedenti, le fotografie, le citazioni e le associazioni operative
sono salvati in un audit nella stessa transazione. Le vecchie identità esterne
C10 vengono ritirate, le righe storiche scollegate e le affermazioni di importazione
superate, per evitare che un vecchio abbinamento riscriva il nuovo sistema.
I file fotografici sul disco non vengono cancellati e le fonti condivise
rimangono intatte. Il file può essere rimosso dopo l'uso.

## Verifiche

`verification.json` registra l'esito sulla copia PostgreSQL isolata del
catalogo del Mac. Controllati identificativo e conteggio invariati, tutti i
record pubblici degli altri sistemi, fonti delle specifiche, API di catalogo,
scheda e confronto, data e prezzo, RAM di **16.777.216 byte**, crediti della foto
e attribuzione della descrizione. Provati la ripetizione senza scritture,
anche dopo la pubblicazione senza audit privati, il rifiuto delle ambiguità,
il rollback in caso di errore e il ritiro delle vecchie identità d'importazione.

Il pacchetto aggiornato contiene 1.103 sistemi, 9.063 specifiche, 7.513 fonti,
5 immagini locali e 890 immagini esterne; le 33 immagini pregresse con crediti
incompleti non sono state modificate.

Passati anche i 12 test del pacchetto su SQLite. Immagine Docker API
ricostruita: primo e secondo avvio con 1.103 sistemi, 895 fotografie e
scheda RS/6000 corretta; il file una tantum riconosce i dati pubblicati senza
apportare modifiche. I sette IBM ancora senza foto sono quelli già indicati
nel resoconto fotografico precedente, esclusa la scheda RS/6000 ora completata.
