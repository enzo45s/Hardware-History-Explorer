# Ricerca fotografica IBM — 7 dicembre 2026

Base: ultimo export del proprietario dal Mac,
`catalog-20261207-172345-c132def5`, con il successivo aggiornamento Spectrum.
Le fotografie IBM erano identiche nei due pacchetti. Sono censiti **33 sistemi
IBM**, con **12 schede senza foto**. Le 21 copertine già presenti rispondono
HTTP 200: i problemi individuati sono assenze o abbinamenti, non URL guasti.

La revisione aggiunge **8 associazioni fotografiche** (6 foto distinte) e
rimuove **3 abbinamenti automatici errati**. Dopo l'applicazione 25 delle 33
schede IBM hanno una foto; **8 restano senza immagine verificata**.
Non cambiano nomi, produttori, specifiche, configurazioni, prezzi o date.

## Foto selezionate

| Scheda | Intervento e precisione dell'abbinamento |
| --- | --- |
| RT PC Model 020, 025, A25 | Foto del **telaio tower IBM 6150 comune**: la configurazione interna non è identificata e la didascalia lo dichiara. |
| Multistation 5550 | Esemplare della famiglia, con unità 5551 e display 5555 al museo UEC di Tokyo; non si presume una revisione specifica. |
| PS/1 Model 2011 | Foto ValorosoIT identificata esplicitamente come 2011; rimossa l'immagine automatica del PS/2 Model 25. |
| PS/1 Model 2168 | Foto del telaio a torre, identificata come 2168 nella voce IBM PS/1. |
| PCjr | Nuova copertina con computer, display e tastiera chiclet; la foto dello smontaggio rimane nella galleria. |
| ThinkPad 600 | Foto di riferimento ThinkWiki della serie 600, 277×275 pixel: la fonte non prova la revisione interna. Rimossa la copertina automatica esplicitamente identificata come 600X. |

Sul **PS/2 Model 35 SX** è rimossa soltanto l'immagine automatica del Model 30:
non viene sostituita con un altro modello genericamente simile.

Le immagini selezionate sono state aperte e controllate; attribuzioni,
licenze e pagina originale sono in `research.json`. `url-checks.json` registra
i controlli degli indirizzi delle copertine originali e delle nuove foto.

## Fonti e licenze

- **Wikimedia Commons**, API ufficiale: ricerche mirate, categorie, metadati
  imageinfo e testo originale delle pagine dei file. Foto CC BY 2.0, CC BY 4.0,
  CC BY-SA 2.0, CC BY-SA 4.0 e CC0, con credito individuale.
- [RT PC 6150](https://www.ardent-tool.com/615x/6150.html): identifica i modelli
  020, 025 e A25 come tipo 6150 tower, distinguendoli dal 6151 desktop.
  Sito consultato come documento tecnico; immagini e sito non vengono copiati.
- [IBM PS/1](https://en.wikipedia.org/wiki/IBM_PS/1): identifica la foto del
  tower 2168. Le foto Commons PS/1 generiche non vengono attribuite al 2121
  o al 2133 senza una corrispondenza documentata.
- [IBM 5550](https://en.wikipedia.org/wiki/IBM_5550) e pagina Commons della
  foto: documentano unità 5551 e display 5555, membri della famiglia.
- [ThinkWiki, foto 600](https://www.thinkwiki.org/w/index.php?title=File:ThinkPad600.jpg&oldid=15650)
  e [termini generali](https://www.thinkwiki.org/wiki/ThinkWiki:General_disclaimer):
  il sito dichiara la GNU Free Documentation License. La pagina del file non
  indica il fotografo, solo il caricatore **Wyrfel**; il campo autore rimane
  vuoto e il caricatore è indicato nella didascalia. La stessa foto è usata
  nelle categorie 600, 600E e 600X: è presentata come riferimento di serie,
  senza fingere una conferma della configurazione interna.

La didascalia della foto RT attribuisce lo scatto a David Karguth mentre il
metadato Artist riporta Patrick Finnegan: sono conservati entrambi i crediti.
Per ThinkWiki la versione GFDL non è specificata: il testo GNU 1.3 è incluso
come riferimento in `backend/licenses/catalog`, senza inventare una versione
dichiarata dalla fonte. Tutte le nuove immagini rimangono URL esterni.

## Casi non completati

Restano senza foto verificata: **RT PC 010, RT PC 015, RS/6000 7009 C10,
PS/1 2121, PS/1 2133, PS/2 Note N51 SX, PS/note 182 e PS/2 Model 35 SX**.

Per 2121 e 2133 sono state trovate fotografie su Higher Intellect Vintage Wiki;
le pagine dei file non dichiarano una licenza e una foto riporta elaborazione
eBay. I collegamenti sono nel resoconto, ma le immagini non vengono copiate
né pubblicate come se fossero liberamente riutilizzabili. Per gli altri casi
le ricerche non hanno prodotto immagini con corrispondenza sufficiente.
Sono stati esclusi N33 al posto di N51 e altri RS/6000 al posto del C10.

## Database già esistenti

Il catalogo incluso in Git contiene la revisione
`catalog-20261207-ibm-photos-v1`, per nuove installazioni. Il caricatore non
sovrascrive i database già in uso.

Il file una tantum `aggiorna-foto-ibm.py`, fornito in chat, applica solo le
fotografie sul database locale. Salvarlo in `~/Downloads/` ed eseguire dalla
cartella del progetto, con l'API avviata:

```bash
docker compose -p hhe-import-test exec -T api python < ~/Downloads/aggiorna-foto-ibm.py
```

Il comando non effettua richieste web, non richiede Python sul Mac e non è
incluso nell'applicazione. Prepara gli abbinamenti IBM per nome, blocca quelli
ambigui, ignora i computer assenti ed evita duplicati. Conserva copertine
personali o legacy cambiate dopo l'export; elimina soltanto gli abbinamenti
errati ancora marcati come automatici. Mantiene un audit completo dei valori
precedenti. Una seconda esecuzione non scrive più alcuna tabella.

## Verifiche

Su copia PostgreSQL della base esportata: 8 immagini aggiunte, rimozione dei
soli ID automatici 366, 733 e 745, vecchia foto PCjr conservata come secondaria.
Tutte le tabelle dei dati hardware e le foto non coinvolte coincidono con la
base; il totale rimane **1.103 sistemi**, di cui 33 IBM. Verificate le API e
l'ordinamento delle copertine. Prove isolate SQLite verificano la conservazione
di copertine personali/legacy, l'assenza di ricreazioni dei modelli eliminati
e il rollback in presenza di abbinamenti ambigui. L'esportazione conserva le
cinque fotografie locali originali. Dati e hash del comando sono registrati
in `verification.json`.
