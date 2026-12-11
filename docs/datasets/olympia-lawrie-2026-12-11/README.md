# Olympia BOSS e Lawrie LTM Portable — 11 dicembre 2026

Revisione del catalogo `catalog-20261209-architecture-v1`, derivato dall’ultimo
export del proprietario. Pacchetto corrente: `catalog-20261211-olympia-lawrie-v3`.
**1.108 sistemi, 163 produttori, 10.359 specifiche, 1.131 commercializzazioni,
7.604 fonti e 915 immagini** (5 locali, 910 esterne).

La ricerca fattuale revisionata è in [research.json](research.json). Il
[resoconto verificabile](../../public-catalog-verification-2026-12-11.json)
riporta le differenze per tabella. Nessuna tabella o scheda è stata eliminata;
i soli record esistenti della base architetture rettificati sono Computer 609,
Manufacturer 112, Configuration 712/713 e Specification 1899. La revisione v2
aggiunge al nuovo BOSS una foto, un prezzo qualificato e una nota. Foto personali,
prezzi e fonti degli altri modelli restano identici.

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

La revisione v2 recupera un prezzo **indicativo di circa 8.000 DM (DEM)** da
[Harzretro](https://harzretro.de/sammlung/homecomputer/cpm/olympia-boss/),
che scrive «1980 Preis: ca. 8000DM». È una fonte secondaria: non documenta
configurazione, mercato di vendita o un listino di lancio. Il valore viene
salvato come `prezzo indicativo (circa)`, con una nota esplicita nella
commercializzazione. Non è attribuito alla configurazione D/Z80 come prezzo
certo. Il mercato rimane non documentato; nessun paese viene dedotto dalla
valuta. L’anno rimane un riferimento, senza promozione a data di lancio.

La [foto ISER I1974](https://iser.wisski.data.fau.de/sites/default/files/wisski_original/f02fe52eeedd6e35b90d2b567185bcca.jpg)
mostra proprio il BOSS D/Z80. L’[impressum](https://iser.wisski.data.fau.de/impressum)
contiene una dichiarazione specifica, inizialmente trascurata:
«Digitalisate unterliegen den Lizenzbedingungen CC BY-NC-SA 4.0».
La restrizione generale per altre parti del sito non sostituisce questa
licenza esplicita dei digitalizzati. La foto è associata con attribuzione
istituzionale **Informatiksammlung Erlangen (ISER), FAU**, fotografo personale
non indicato, pagina sorgente e **CC BY-NC-SA 4.0**. Il riuso è non commerciale;
non è una licenza accettabile per caricare la foto su Wikimedia Commons.
Nessuna licenza del museo viene estesa a immagini di altri siti.

La citazione del prezzo e quella della data sono distinte anche nel DB:
`releases.catalog_details.price_sources` contiene soltanto la fonte del prezzo,
mentre `date_sources` conserva il museo. Normalizzazione fisica, export,
installazione e riepilogo API conservano la distinzione. Non servono nuove
colonne o tabelle e non vengono ritoccati gli altri prezzi.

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
universale della produzione. Sede, fondatori, date societarie e prezzo rimangono ignoti. La foto G mostra
il marchio LTM sulla tastiera, ora usato per il produttore nella riproduzione
grafica descritta qui sotto. Non è stato reperito un logo Lawrie indipendente. Il sito 8bs era in timeout/503; la ricerca Stardot richiedeva
login: nessun accesso aggirato o scraping massivo.

## Installazioni già popolate

Il pacchetto viene installato solo su DB vuoti. Aggiornare il codice non
sostituisce il database personale. Per il Mac è fornito separatamente
`aggiorna-olympia-lawrie-v2.py`, da scaricare e applicare una volta dopo un backup:

```bash
pwsh -NoProfile -File ./tools/Transfer-HheArchive.ps1 -Mode Export -ProjectName hardware-history-explorer
git fetch origin
git switch feat/catalog-cpu-architecture
git pull --ff-only
docker compose -p hardware-history-explorer up -d --build --wait --wait-timeout 900
docker compose -p hardware-history-explorer exec -T api python < ~/Downloads/aggiorna-olympia-lawrie-v2.py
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

## Controllo aggiuntivo della revisione v2

Foto BOSS verificata visivamente e tramite scheda museale; licenza controllata
sull’impressum. Price/source mapping verificato sulla risposta della scheda
reale. Sei test dell’updater includono prezzo e foto personali preservati,
qualificazioni del prezzo e sorgenti separate. I test delle commercializzazioni,
della normalizzazione fisica e dei pacchetti coprono il nuovo `price_sources`.
La ricerca non ha aggirato challenge: FAU news e Mojeek hanno restituito pagine
antibot; Brave un HTTP 429; Yahoo HTTP 500. Usati i cataloghi e gli archivi
pubblici accessibili, senza scraping massivo o contatti esterni.

## Marchio LTM su fondo bianco — revisione v3

Su richiesta del proprietario è stata preparata una riproduzione grafica
su fondo bianco del marchio LTM presente nella fotografia G di Chris Whytehead.
Il ritaglio originale è stato estratto senza ricampionare i pixel; la successiva
riproduzione è stata generata con IA. Non è un vettoriale originale ufficiale.
Autore della fotografia, pagina originale, foto G e licenza **CC BY-SA 3.0**
rimangono associati al profilo. I crediti dichiarano il ridisegno.

La [scheda di provenienza](lawrie-logo.json) registra hash della foto sorgente,
coordinate del ritaglio, trasformazione e hash del PNG finale. Il file viene
conservato in `backend/catalog/media`, incluso nel pacchetto e nei trasferimenti
locali. Restano 915 fotografie (5 locali/910 esterne), alle quali si aggiunge
il logo locale: sei file multimediali locali complessivi, 7.604 fonti.
Gli altri dati e loghi non vengono modificati.

Le immagini locali `/media/nomefile` sono ora ammesse come logo anche
nell’editor amministrativo e nella visualizzazione; gli altri URL aziendali
restano HTTP(S). Traversal, credenziali, protocolli eseguibili e percorsi con
query/frammenti non sono ammessi come loghi locali.

Per il Mac aggiornato allo stesso branch, scaricare `importa-logo-lawrie.py`
consegnato separatamente. Dopo un backup e l’aggiornamento Docker:

```bash
docker compose -p hardware-history-explorer exec -T api python < ~/Downloads/importa-logo-lawrie.py
```

Lo script incorpora il PNG, verifica l’hash, riutilizza le fonti e registra
l’audit. Non richiede connessioni esterne. Un logo personale già presente viene
conservato. La ripetizione non crea duplicati; un file mancante viene ripristinato;
un file omonimo differente viene preservato. Un errore annulla la transazione
e rimuove soltanto il file appena creato dallo script. Non serve rieseguire
l’aggiornamento v2 se è già stato applicato.
