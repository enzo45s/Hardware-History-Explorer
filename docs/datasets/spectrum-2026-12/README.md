# ZX Spectrum+, +2 e +3 — 7 dicembre 2026

La copia locale esportata dal proprietario conteneva già **ZX Spectrum +2
(ID 125)** e **ZX Spectrum +3 (ID 127)** sotto Amstrad. Il produttore resta
Amstrad: i due sistemi furono commercializzati con il marchio Sinclair dopo
l'acquisizione del 1986. **ZX Spectrum+** mancava e viene aggiunto sotto Sinclair.
Lo Spectrum originale e lo Spectrum 128 restano schede distinte e invariate.

Il catalogo distribuito passa da 1.102 a **1.103 sistemi**. Questa è una revisione
dei dati, senza nuovi importatori o programmi di popolamento nell'applicazione.
Gli archivi esistenti non vengono sovrascritti dal caricatore iniziale.

## Dati e fonti

`research.json` registra dati, fonti consultate e fotografie. `verification.json`
registra applicazione, identificativi, conteggi, hash dell'aggiornamento locale
fornito in chat e verifiche su una copia PostgreSQL isolata del catalogo del Mac.

| Sistema | Commercializzazione | RAM | ROM | Prezzo documentato |
| --- | --- | --- | --- | --- |
| Sinclair ZX Spectrum+ | 15 ottobre 1984 | 48 KB | 16 KB | 179 GBP, lancio |
| Amstrad ZX Spectrum +2 | 1986 | 128 KB | 32 KB | 149 GBP, prezzo riportato nel 1986 |
| Amstrad ZX Spectrum +3 | 1987 | 128 KB | 64 KB | 249 GBP, lancio |

Per il +2 la fonte italiana distingue il prezzo iniziale di circa 200 GBP
dal ribasso a 139–149 GBP di fine 1986. Il valore 149 GBP non viene chiamato
prezzo di lancio. Nessuna conversione monetaria o data più precisa è inventata.

- [Wikipedia italiana, sezioni dei tre modelli](https://it.wikipedia.org/wiki/ZX_Spectrum):
  storia, produttori, memoria, supporti, compatibilità e prezzi.
- [Wikipedia inglese, ZX Spectrum+](https://en.wikipedia.org/wiki/ZX_Spectrum#ZX_Spectrum%2B):
  data esatta e prezzo iniziale di 179 GBP.
- [FAQ tecnica 128K/+2 e +2A/+3](https://worldofspectrum.org/faq/reference/128kreference.htm):
  frequenza di 3,54690 MHz e organizzazione hardware. La frequenza esistente
  di +2 e +3 viene conservata e riceve questa citazione tecnica.
- [Manuale Amstrad +3, memoria](https://worldofspectrum.org/ZXSpectrum128+3Manual/chapter8pt24.html),
  [floppy](https://worldofspectrum.org/ZXSpectrum128+3Manual/chapter5.html) e
  [periferiche](https://worldofspectrum.org/ZXSpectrum128+3Manual/chapter10.html):
  memoria, dischi e stampanti. Manuale consultato per dati fattuali, non copiato
  nel pacchetto.

La risoluzione è rettificata a **256 × 192 pixel**, senza includere i bordi
del framebuffer dell'emulatore. È rimossa dai soli +2/+3 l'opzione RAM
automatica `16 KiB / 128 KiB`: la modalità BASIC 48K non è una dotazione RAM
alternativa. Descrizioni già curate e fotografie corrette sono conservate.
Ogni specifica aggiunta o rettificata ha un collegamento alla propria fonte.
Le modifiche non promuovono automaticamente gli stati a verificato.
Le capacità restano nelle unità binarie interne già adottate dal catalogo,
con visualizzazione in KB: 49.152 byte per Spectrum+ e 131.072 per +2/+3.

## Fotografie e attribuzioni

Il nuovo Spectrum+ usa [la fotografia di Bill Bertram](https://commons.wikimedia.org/wiki/File:ZX_Spectrum%2B.jpg),
CC BY-SA 2.5 secondo il template della pagina Commons e i metadati API.
La pagina è stata letta anche in formato originale per recuperare l'autore,
assente dal campo automatico Artist; immagine aperta e verificata visivamente.
Le foto corrette di +2 e +3 già selezionate dal proprietario restano al loro
posto. Sono rimosse soltanto due associazioni automatiche errate alla foto
dello Spectrum originale da 48 KB; nessuna foto locale viene cancellata.

Le nuove sintesi italiane derivano da fonti Wikipedia con attribuzione e CC
BY-SA 4.0. Il testo già curato di +2 e +3 non viene sovrascritto. Le immagini
restano soggette alle proprie licenze, registrate individualmente.

## Applicazione al database locale

Il file una tantum `aggiorna-spectrum.py`, fornito in chat, usa le librerie già
presenti nel servizio API e non richiede Python sul Mac. Dopo averlo salvato
in `~/Downloads/`, dalla cartella del progetto con l'API in funzione:

```bash
docker compose -p hhe-import-test exec -T api python < ~/Downloads/aggiorna-spectrum.py
```

Il file non è distribuito come modulo dell'applicazione. Identifica i tre
sistemi per nome, mantiene distinti `Spectrum` e `Spectrum+`, controlla i casi
ambigui prima delle scritture e applica i dati in una transazione. Conserva
un audit con i valori precedenti e le fotografie remote rettificate. Una
successiva esecuzione riconosce l'aggiornamento già applicato e non scrive.
Il file può essere rimosso dopo l'uso; le informazioni risiedono nel database.

L'applicazione è stata verificata su PostgreSQL: **una creazione e due
aggiornamenti**, dati pubblici degli altri modelli invariati, stessa identità
dei due Amstrad, tre schede API con una sola scheda tecnica per modello,
date/prezzi, RAM, fonti e fotografie corretti. Le ricerche per nome raggiungono
le schede corrispondenti, mantenendo distinti +2 e +2A e senza cambiare
produttore. L'esportazione successiva contiene 1.103 sistemi e le stesse cinque
fotografie locali del proprietario.
