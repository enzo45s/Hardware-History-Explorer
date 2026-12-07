# Digital: PDP-11, Alpha e fotografie — 7 dicembre 2026

Revisione del catalogo del Mac dopo `catalog-20261207-rs6000-v1`.
La base originale resta `catalog-20261207-172345-c132def5`; nessun catalogo
cloud estraneo viene pubblicato. Il totale passa da 1.103 a **1.104 sistemi**.
Non vengono aggiunti moduli di popolamento all'applicazione.

## PDP-11, scheda 412

La scheda della famiglia riceve una descrizione italiana aggiornata,
**annuncio nel gennaio 1970** e **commercializzazione nel 1970**.
Sono mantenute le precisioni mese e anno: non viene inventato un giorno.
Sono aggiunte caratteristiche dell'architettura a 16 bit, indirizzamento
per byte/parole e trasferimenti DMA, citando il manuale Digital e Wikipedia.
La vecchia affermazione sull'origine dell'Intel 8008 non viene riproposta.

La scheda non attribuisce una CPU, una frequenza o una RAM unica a tutti i
PDP-11. La foto esistente raffigura un **PDP-11/40 del 1973**, ora dichiarato
nella didascalia. Gli alias storici Q-bus/M7195 e UNIBUS/M9301/M9312 restano
utili al riconoscimento delle importazioni, ma non identificano più la
singola scheda tecnica della famiglia. Le associazioni precedenti sono
auditate prima della rettifica dei dati nel database.

Fonti: [PDP-11](https://en.wikipedia.org/wiki/PDP-11) e
[Digital, PDP-11 Systems Handbook, 1987](https://bitsavers.org/pdf/dec/pdp11/handbooks/EB-29317_PDP-11_Systems_Handbook_1987.pdf).

## Famiglia Alpha

Viene aggiunta **AlphaStation 200**, scheda **1373**, con una sola configurazione
di riferimento, **4/233 (Mustang+)**. Processore **DEC Alpha 21064A a 233 MHz**,
architettura a 64 bit, cache L2 da 512 KB, chipset 21071-AA, PCI/ISA, SCSI,
Ethernet, sistemi operativi, memoria, dimensioni e peso: **16 specifiche** con
fonti. La foto Commons mostra la targhetta 200 4/233, coerente con la descrizione
del file; gli altri dispositivi nella foto non sono attribuiti alla workstation.

Introduzione riportata con precisione mensile: **novembre 1994**. Il manuale
Digital del luglio 1995 mostra una configurazione a 233 MHz con **32 MB**:
questo è un valore di riferimento documentato, non una dotazione universale
inventata. Il manuale condiziona il limite di **384 MB** alla disponibilità
delle SIMM da 64 MB; la distinzione resta nelle opzioni e nelle note.
Le unità interne sono precise; la visualizzazione conserva KB/MB.

Sono inoltre rettificate le date nelle tre schede Alpha esistenti, preservando
le loro identità e le differenze fra server e workstation:

| Sistema | Introduzione |
| --- | --- |
| DECpc AXP 150 | 25 maggio 1993 |
| DEC 2000 Model 300 AXP | 12 ottobre 1993 |
| DEC 2000 Model 500 AXP | 15 novembre 1993 |

Non vengono accorpati in un unico modello i tre prodotti Jensen/Culzean.
Fonti: [DECpc AXP 150/DEC 2000](https://en.wikipedia.org/wiki/DECpc_AXP_150),
[AlphaStation](https://en.wikipedia.org/wiki/AlphaStation),
[ZXnet AlphaStation 200](https://www.zx.net.nz/computers/dec/astn200/) e
[manuale Digital EK-PCDTA-UI.E01](https://www.zx.net.nz/computers/dec/astn200/doc/ek-pcdta-ui-e01.pdf).
Le nuove descrizioni mantengono attribuzione e CC BY-SA 4.0; i manuali vengono
consultati per fatti, senza copiarli nel pacchetto.

## Fotografie

Otto nuove associazioni, una vecchia associazione automatica errata rimossa.
Le foto sono state aperte per controllo visivo; URL, autori, licenze e
limitazioni sono in `research.json` e `source-checks.json`.

| Scheda | Identificazione e limiti |
| --- | --- |
| GIGI | VK100 con scritta GIGI visibile, da Terminals Wiki; sostituisce il ritratto di David Burbank assegnato automaticamente. |
| DECstation 2100 | Foto Stephen Edmonds, CC BY-SA 2.5; targhetta leggibile. |
| DECstation 3100 | Foto del telaio comune 2100/3100: l'esemplare fotografato è dichiaratamente un 2100. |
| DECstation 5000/133 | Foto Stephen Edmonds, derivata da Shritwod, CC BY-SA 2.5 Australia; targhetta 5000/133 leggibile. |
| Rainbow 100-B | Foto Gisling, CC BY-SA 4.0: immagine della famiglia Rainbow 100, revisione interna non identificata. |
| Rainbow 190-B | Stessa foto della famiglia, senza presumere una specifica dotazione o il disco del 190-B. |
| VAX-11/785 | Foto della console/front-end, Michael L. Umbricht / RCSRI, CC BY-SA 4.0. La vecchia immagine del 780 resta in galleria con didascalia esplicita. |
| AlphaStation 200 | Foto leighklotz, CC BY 2.0; identificata come 4/233. |

**Limite dei crediti GIGI:** [la pagina del file](https://terminals-wiki.org/wiki/index.php?title=File:DEC_VK100_221638651686-4.jpg&oldid=11896)
indica una provenienza eBay, venditore `twenex`, caricamento `Legalize`.
Nessuno dei due viene inventato come fotografo. Il footer del sito riporta
CC BY-SA 3.0 «unless otherwise noted», ma manca una dichiarazione specifica
sui diritti fotografici dell'immagine eBay. L'etichetta conserva questa
limitazione, l'autore resta nullo e il resoconto segnala il credito incompleto.
Non si dichiara verificata una licenza individuale della foto. Il catalogo
conserva un collegamento esterno, senza ripubblicare i pixel nel pacchetto.

Restano **cinque schede senza fotografia sufficientemente documentata**:
DEC 2000 Model 300 AXP, DEC 2000 Model 500 AXP, DECpc AXP 150, DECmate III e
MicroVAX 3500. Sono state cercate su Commons e in archivi esterni; non vengono
riempite con foto di altri modelli o immagini prive di condizioni documentate.
Gli esiti negativi non significano che una foto non esista in assoluto.
Un falso risultato Commons «Augmentvk100» è stato escluso: riguarda radiologia,
non il terminale Digital.

## Applicazione al database personale

Il catalogo incluso nel repository si installa solo sugli archivi nuovi.
Un aggiornamento Git non sovrascrive il database del Mac. Salvare
`aggiorna-digital.py`, fornito in chat, in `~/Downloads/` ed eseguire dalla
cartella del progetto con il servizio API attivo:

```bash
docker compose -p hhe-import-test exec -T api python < ~/Downloads/aggiorna-digital.py
```

Il file è esterno al repository e alla distribuzione. Usa librerie già presenti
nel container, non effettua chiamate di rete e conserva i dati precedenti
nell'audit. Mantiene foto personali e copertine legacy, non ricrea modelli
cancellati diversi dalla nuova AlphaStation richiesta e rifiuta abbinamenti
ambigui. Le modifiche e la manutenzione incrementale condividono la stessa
transazione: un errore annulla tutto. I file fotografici non vengono eliminati.
La ripetizione riconosce l'aggiornamento già applicato, anche sul catalogo
pubblicato privo di audit privati. Il file può essere rimosso dopo l'uso.

## Verifiche

Controllo PostgreSQL di tutti i record non coinvolti: nessun altro sistema
modificato; stessa identità del PDP-11 e dei tre Alpha preesistenti. Verificate
API di catalogo, scheda e confronto, date con precisione corretta, RAM di
riferimento di **33.554.432 byte**, fonti delle 16 specifiche Alpha e crediti.
Provati ripetizione senza scritture, conservazione delle foto personali,
rifiuto delle ambiguità e rollback completo su errore di manutenzione.
`verification.json` registra i risultati e l'hash del file applicativo una tantum.

Passati anche i 12 test del pacchetto su SQLite. Immagine Docker API
ricostruita: primo e secondo avvio con 1.104 sistemi e 902 immagini, schede
Digital corrette e file una tantum che riconosce i dati già pubblicati senza
apportare modifiche. Nessuna modifica al frontend: i nuovi dati usano
le viste di catalogo, timeline e confronto già esistenti.
