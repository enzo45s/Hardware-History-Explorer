> **Documentazione storica.** I programmi e i pacchetti di popolamento citati sono stati ritirati. Le istruzioni CLI di questa pagina non si applicano alla distribuzione corrente; usare Amministrazione per importare nuovi file. Originali recuperabili dalla revisione Git `fc7b9f8`.

# Ricerca HP — dicembre 2026

Ricerca del 7 dicembre 2026 sulle **34 schede HP** presenti nella copia cloud
(1159 sistemi complessivi). Il supplemento arricchisce **33 schede esistenti**;
la denominazione «Integral Personal Computer 9808A» resta invariata perché non
confermata dalle fonti del modello commerciale 9807A. Non crea sistemi, non
unisce varianti, non ricrea schede cancellate e non cambia i produttori.

## Applicazione sul computer locale

Dalla cartella del repository, sul branch `feat/historical-data-import` aggiornato:

```bash
git pull --ff-only
docker compose -p hhe-import-test up -d --build api web
# Anteprima, senza scritture:
docker compose -p hhe-import-test exec api python -m app.importing.hp_catalog
# Applicazione esplicita sul proprio database:
docker compose -p hhe-import-test exec api python -m app.importing.hp_catalog --apply
```

Il solo aggiornamento dei container **non** importa il supplemento. Il comando
opera offline e non usa API a pagamento. È transazionale: dati, cronologia,
rettifiche fotografiche e audit vengono salvati insieme; un errore annulla
l'intera operazione. La ripetizione dello stesso pacchetto restituisce
`already_applied` senza aggiungere righe. Non viene reimportato o sostituito il
backup del database. Le API e la revisione del catalogo rendono disponibili i
nuovi dati a schede, catalogo, timeline, confronto e assistente esistenti.

## Risultato sulla copia verificata

- **33 schede aggiornate**, zero nuove macchine o produttori.
- **248 specifiche proposte**, delle quali 198 nuove righe, 37 rettifiche
  puntuali e 15 asserzioni improprie ritirate. Le altre coincidono con dati già
  presenti e ricevono il riferimento documentale. Variazione netta: +183 righe.
- **19 descrizioni generiche** sostituite da cenni storici in italiano. Le
  descrizioni già curate sono conservate. Il riconoscimento del vecchio testo
  preimpostato comprende gli alias HP/Hewlett-Packard, senza riscrivere prosa
  aggiunta dal curatore.
- **31 campi data aggiornati su 29 modelli documentati**, senza modificare gli
  importi o inventare mercati. Una riga di prezzo senza anno del 9000/310 è
  accorpata dal normalizzatore già esistente alla riga dell'anno del modello;
  i 5055 USD, il mercato Stati Uniti e la natura «listino successivo» restano
  quelli originari. La data del modello non prova la data di applicazione del
  prezzo.
- **10 immagini associate**, provenienti da 7 fotografie Commons distinte,
  con autore, licenza e fonte. Sono incluse fotografie esatte, dettagli e
  immagini di famiglia esplicitamente qualificate, non dieci nuovi ritratti
  esatti dei sistemi.
- **8 rettifiche fotografiche controllate**: ritiro di due associazioni estranee
  (Itanium sul 320 e processore PA-RISC sul 360), due precedenti copertine
  spostate a dettagli di galleria, quattro didascalie corrette per dichiarare
  che mostrano un altro modello della famiglia.
- Zero conflitti o dati protetti nella copia verificata; le asserzioni nuove
  restano `pending`, mai dichiarate verificate automaticamente.

Esempi delle rettifiche tecniche:

- **9816A:** 128 KB standard, distinti dai 256 KB del 9816S; monitor 400×300.
- **9826A:** 128 KB standard, CRT da sette pollici, floppy e otto slot.
- **9825A:** 8 KB fisici e 24 KB di ROM, documentati nel Journal HP del 1976;
  memoria disponibile all'utente distinta da quella installata. I display a LED
  non conservano una finta risoluzione grafica raster.
- **9835A/B:** RAM standard 64 KB e opzioni separate, CPU ibrida; CRT solo
  alfanumerico sull'A e display LED sul B.
- **9845:** doppio processore LPU/PPU, clock interno/esterno distinto, memoria
  fisica/utile, grafica e dotazioni dei pacchetti A/S, B/T e C.
- **9000/332:** Motorola 68030, non il precedente 68020; coprocessore opzionale.
- **9000/300:** RAM standard soltanto dove documentata; i limiti di 8–128 MB
  sono opzioni, non memoria installata. La risoluzione dipende dal framebuffer
  e non dal raster di una configurazione precedente.
- **Integral 9807A:** HP-UX in ROM, schermo EL, floppy, ThinkJet e alimentazione
  di rete. Le diverse indicazioni sul massimo RAM restano esplicitamente distinte.
- **95LX e Jornada:** formato palmare, software, espansioni e altre dotazioni
  documentate, senza dedurre una ROM del Jornada non attestata dalla fonte.

## Sistemi maggiori e minicomputer

| Famiglia/modello | Stato nella copia controllata | Contesto documentato |
| --- | --- | --- |
| HP 2100 | Presente come scheda generale | Famiglia di minicomputer a 16 bit; 1966 è il primo 2116A, il modello 2100 è del 1971 |
| HP 2116A | Nessuna scheda dedicata | Prima generazione del 1966; da distinguere dalla scheda generale |
| HP 1000 / 21MX | Nessuna scheda dedicata | 21MX dal 1974, denominazione HP 1000 dal 1976; tempo reale e strumentazione |
| HP 3000 / Series II | Assente | Famiglia di minicomputer aziendali; Series II 1976, MPE II e 128 KB standard |

Non risultano schede HP classificate come Mainframe nella copia. Non si assegna
questa categoria automaticamente agli HP 3000: le fonti li descrivono come
minicomputer aziendali. Questo passaggio verifica le lacune e arricchisce le
schede esistenti; non crea una serie nuova senza una scelta di censimento.

Fonti del controllo: [HP 2100](https://en.wikipedia.org/wiki/HP_2100),
[21MX M-Series](https://www.hpmuseum.net/display_item.php?hw=108),
[HP 3000](https://www.hpmuseum.net/display_item.php?hw=100),
[HP 3000 Series II](https://www.hpmuseum.net/display_item.php?hw=101).

## Fonti e fotografie

Le fonti principali sono **HP Computer Museum**, **HP 9845 Project**,
**Hewlett-Packard Journal** (giugno 1976), la documentazione hardware
**NetBSD/hp300**, revisioni identificate di Wikipedia e metadati Commons.
Ogni specifica, fatto e data contiene URL ed evidenza. Le immagini non sono
scelte automaticamente dal primo risultato di ricerca.

- [HP Computer Museum](https://www.hpmuseum.net/): schede di modello e contesto;
  ricerca limitata alle famiglie interessate, non scraping massivo. Fotografie
  senza condizioni di riutilizzo accertate non vengono copiate.
- [HP 9845 Project](https://www.hp9845.net/9845/hardware/): tabelle tecniche e
  distinzione fra memoria installata e disponibile. Consultate le pagine HTML
  consentite, evitando le directory escluse da robots.txt.
- [HP Journal, giugno 1976](https://www.hparchive.com/Journals/HPJ-1976-06.pdf):
  documento primario, pp. 2–7 per il 9825A; PDF verificato completo.
- [NetBSD/hp300](https://www.netbsd.org/ports/hp300/): modelli, processori,
  memoria integrata e limiti massimi. Il supporto di un sistema operativo
  successivo non viene presentato come sua dotazione di lancio.
- Commons: conservati URL originali e pagina File, licenze CC BY/CC BY-SA o
  pubblico dominio. Le 7 immagini selezionate sono state scaricate, decodificate
  e ispezionate visivamente. La fotografia «9816 front» mostra solo la tastiera:
  è qualificata come dettaglio, non come sistema completo.

Restano documentate in `coverage.json` le schede senza fotografia esatta
riutilizzabile, le opzioni 86B non identificabili dall'immagine, la variante
375/380 non distinguibile nella foto di gruppo, il 9808A non confermato e la data
iniziale del 9000/332. Per quest'ultimo il 1989 del controllore R/332 non viene
trasferito automaticamente al modello base. Non sono inventati dati per colmare
queste lacune.

## Protezioni e verifica

Le rettifiche tecniche richiedono valore originale esatto e provenienza legacy,
o una lista di fonti originarie specificamente esaminata. Un dato verificato
umanamente o modificato rispetto al valore atteso viene conservato. Le foto
vengono ritirate, annotate o declassate solo se tutti i metadati originali
coincidono; una copertina cambiata dal curatore rimane primaria. Le varianti
sostanziali non ricevono automaticamente la RAM di un altro allestimento.

Verifica completata:

- **69 test SQLite e 69 PostgreSQL**, inclusi 10 nuovi casi HP: fonti/ambito,
  alias, prezzi e prosa curata, RAM verificata, foto cambiate, qualificazioni,
  rollback, ripetizione e schede cancellate.
- Applicazione su clone PostgreSQL della copia reale, API serializzate per
  tutte le 34 schede, contenuti esterni agli HP invariati, produttori e ID
  delle schede/configurazioni conservati. Importi/valute/mercati documentati
  conservati, anche dopo l'accorpamento della commercializzazione duplicata.
- Seconda applicazione: tutte le tabelle identiche prima/dopo il comando.
- Verifica HTTP, dimensioni, decodifica e SHA-256 delle immagini selezionate.

Artefatti:

- `coverage.json`: inventario per modello, conteggi prima/dopo e lacune.
- `verification.json`: risultato effettivo dell'importazione e controlli DB.
- `images-verified.json`: immagini recuperate e relativi hash.
- `sources-checked.json`: disponibilità e impronte delle pagine consultate.
- Pacchetto operativo: `backend/app/importing/data/hp-catalog-2026-12-v1.json`.

Il database del Mac non è stato contattato. I risultati numerici descrivono la
copia cloud: modifiche locali più recenti possono produrre altri conteggi o
conflitti, che il comando riporta senza cancellare i dati curati.
