> **Documentazione storica.** I programmi e i pacchetti di popolamento citati sono stati ritirati. Le istruzioni CLI di questa pagina non si applicano alla distribuzione corrente; usare Amministrazione per importare nuovi file. Originali recuperabili dalla revisione Git `fc7b9f8`.

# MSX, cronologia Olivetti, Texas Instruments e Rockwell

Ricerca del **3 dicembre 2026**, applicazione esplicita e senza chiamate API a
pagamento. Il supplemento arricchisce le tabelle esistenti: catalogo, timeline,
confronti, statistiche e assistente usano gli stessi computer e le stesse fonti.
Non aggiunge pannelli amministrativi, code o operazioni automatiche all’avvio.

## Applicazione sul computer locale

Dalla cartella del repository, sul branch `feat/historical-data-import`:

```bash
git pull --ff-only
docker compose -p hhe-import-test up -d --build --wait --wait-timeout 900
```

Anteprima di sola lettura:

```bash
docker compose -p hhe-import-test exec api python -m app.importing.catalog_expansion
```

Applicazione:

```bash
docker compose -p hhe-import-test exec api python -m app.importing.catalog_expansion --apply
```

Il progetto Compose resta quello del database locale già utilizzato. Non serve
reimportare un dump o ripetere i supplementi precedenti. Il caricamento generico
del JSON non sostituisce questo comando: il CLI applica anche tutele, rettifiche,
cronologia e fotografie. L’operazione può richiedere alcuni minuti, è atomica e
non richiede la rete. Il replay dello stesso pacchetto non duplica dati né
ripristina computer cancellati successivamente.

## Contenuto e ambito

- **205 MSX esistenti** documentati: 33 Sony, tutti i **13 National** e gli
  **8 Victor MSX**, oltre a Canon, Casio, Philips, Toshiba, Yamaha, Panasonic,
  Sanyo, Mitsubishi e altri produttori. Restano distinti i produttori con nomi
  simili: Victor MSX/JVC non viene confusa con Victor do Brasil o altri Victor.
- Inventario definitivo: **246 MSX e compatibili**. Sono esclusi i Memotech MTX
  e i Spectravideo SVI-318/328, precedenti allo standard. I 29 Sakhr, Daewoo e
  Fenner già curati nei supplementi precedenti non vengono reimportati.
- **Cinque aggiunte**: Texas Instruments TI-99/4, TI-99/4A, Compact Computer 40
  (CC-40), TI-74 BASICALC e Rockwell AIM 65. Comprendono descrizione italiana,
  specifiche, cronologia, categorie, foto e fonti; quattro hanno un prezzo
  documentato. Non vengono aggiunti prototipi TI-99/2 o TI-99/8.
- Profili **Texas Instruments e Rockwell** con storia italiana, sedi, date,
  fondatori e logo Commons. I campi già compilati localmente sono conservati.
  Le radici aziendali (TI/GSI 1930 e Rockwell 1919) sono distinte dai successivi
  cambi di denominazione (1951 e 1973). Il logo TI è esplicitamente quello del
  2024, senza attribuirlo agli home computer del 1979.
- **1.751 specifiche proposte**, ciascuna con citazione ed evidenza; **143
  associazioni fotografiche**. Le foto diventano copertina solo dove manca
  una copertina: le gallerie e le immagini già scelte non sono sostituite.
- **177 schede cronologiche**, di cui **43 Olivetti**. Date di presentazione,
  produzione, commercializzazione e presenza in un opuscolo mantengono ruoli
  distinti, precisione originaria e fonti del singolo campo.

[Inventario delle schede, fonti e fotografie](inventario.md).
[Lacune documentate e limiti](lacune.json).
Il pacchetto completo è in
[`backend/app/importing/data/catalog-expansion-2026-12-v1.json`](https://github.com/enzo45s/Hardware-History-Explorer/blob/fc7b9f8/backend/app/importing/data/catalog-expansion-2026-12-v1.json).

## Correttezza e conservazione

Sony HB-101 e HB-101P hanno rispettivamente 16 e 32 KB: non viene trasferita a
entrambi una quantità estratta dalla scheda di famiglia. HB-10 e HB-10P hanno
16 e 64 KB. Per Victor HC-90/95 e revisioni A si documentano 64 KB; i 256 KB
riguardano altre revisioni. Il processore alternativo HD64180 e la sua frequenza
non sostituiscono il processore principale di tutti gli MSX. Non vengono
importati come modi grafici i vecchi valori di geometria raster.

La RAM principale resta un campo solo; VRAM, scratchpad, memoria di backup e
opzioni non vengono sommati alla base. Per TI-99/4 e /4A i 16 KB gestiti dal
VDP e usati anche dal BASIC sono conteggiati una volta sola. Per AIM 65 la base
pubblicizzata è **1 KB**, mentre **4 KB** è un allestimento. Il prezzo di
**375 USD** proviene da una pubblicità del marzo 1979; non viene presentato
come un prezzo di lancio provato del 1978.

Sono previsti **37 interventi puntuali su campi RAM/VRAM mescolati** provenienti
da importazioni precedenti. Occorrono tutti questi riscontri: valore originale
esatto, stessa quantità principale confermata dalla nuova fonte, insieme delle
fonti precedenti invariato, metadati della normalizzazione e asserzione originale
ancora riconoscibile. Una modifica nell’editor elimina l’idoneità alla rettifica;
una verifica umana, una fonte aggiunta o un’asserzione modificata la impediscono.
La vecchia asserzione rimane nell’audit, quella nuova resta da verificare. Non si
introduce un’equivalenza matematica generale fra KB e KiB.

Le altre rettifiche tecniche richiedono valori importati esatti, fonti legacy
esclusive e nessuna verifica o modifica umana. Le descrizioni già curate e le
configurazioni sostanziali sono protette. Un dato del modello base non viene
propagato come dotazione comune se contraddice una configurazione esistente.
Una discordanza non autorizzata alla rettifica diventa un’asserzione in conflitto.
Nessun dato viene dichiarato verificato automaticamente.

## Olivetti

L’M24 passa dal vecchio riferimento **1983** alla commercializzazione documentata
**1984**, con presentazione **29 marzo 1984**. Il L1 M20 riceve il 1982 e la
presentazione del 31 marzo. Per M15 si documenta l’inizio produzione **agosto
1987**, per M15 Plus **1987**, M28 SP **1986** e LSX 5000 **1991**.

CP486, P500 e PCX 386 sono documentati in opuscoli del **1989**, PCS 42 in un
opuscolo del **1994**: sono anni di documentazione commerciale, accompagnati
esplicitamente da questa qualifica, non date esatte di primo lancio. La qualifica
sopravvive alla normalizzazione del database e compare nel testo e nel tooltip.

Le date vengono integrate nelle offerte esistenti senza sostituire prezzi,
valute, mercati o fine commercializzazione. La data generale del modello non
prova la disponibilità a quel prezzo in ogni mercato. Le date già curate diverse
non vengono sovrascritte: fra gli esempi ci sono Programma 101, P6060, M22,
BCS 2025, M20 ST/BC e P6066. Le nuove fonti discordanti sono consultabili nelle
asserzioni di importazione.

**Dieci Olivetti restano senza una data specifica accertata**: Echos P75, PCS 33,
Philos 11, M4 40 Modulo, Notebook S20, Philos 20, Philos 22, PCS 44, Philos 45
Color e Philos 33. MacDat data la famiglia Philos a partire da giugno 1993,
ma non tutti questi allestimenti: quell’anno non viene assegnato a ciascuno.

## Fonti e condizioni

- [MSX Resource Center Wiki](https://www.msx.org/wiki/): schede dei modelli,
  tabelle tecniche di famiglia e cronologie dei file. Consultati robots.txt e
  [termini](https://www.msx.org/node/3); richieste limitate alle pagine del
  campione, con cache e pause. Nessun recupero di ROM o firmware. Si conserva
  l’hash delle pagine consultate e la distinzione tra modello e famiglia.
- [1000bit](https://www.1000bit.it/): riuso dei dati Olivetti già recuperati con
  l’autorizzazione dell’utente. Le citazioni conservano la data di consultazione
  originale del 20 novembre, senza dichiararle nuove verifiche online.
- Wikipedia italiana/inglese: API ufficiale, revisioni precise negli URL,
  attribuzione e CC BY-SA per le sintesi italiane. Non vengono impiegate API
  linguistiche a pagamento.
- [Archivio Storico Olivetti](https://www.storiaolivetti.it/immagine/109/),
  [ESOCOP](https://www.esocop.org/90/model.php?id=486) e
  [Olivrea](https://olivrea.de/prospekte-personal-computer/): fatti cronologici
  e cataloghi di opuscoli; nessuna ripubblicazione delle loro fotografie.
- [MacDat](https://www.macdat.net/laptops/details.php?brand=Olivetti&model=Philos_Series)
  e Oldcomputer.info: controllati per i portatili mancanti. Una data incerta
  o riferita al singolo esemplare non diventa l’anno di uscita.
- Wikimedia Commons: le **cinque fotografie nuove** e i **due loghi** hanno
  pagine originali, crediti e licenze individuali. Verificati HTTP 200, contenuto
  e integrità; fotografie controllate visivamente.

Le fotografie MSX non hanno tutte una licenza libera dichiarata. Si importano
collegamenti remoti per consultazione personale locale, con diritti e pagina
originale, senza redistribuire i file. Il nome dell’uploader viene indicato come
tale e non trasformato nell’autore della fotografia. Per una pubblicazione esterna
si devono verificare i permessi dei singoli titolari. Non si modifica il server
per aggirare restrizioni dei siti.

## Lacune e verifica

Dodici sigle MSX non hanno trovato una scheda esatta attendibile. Altre cinque
sono documentate soltanto a livello di famiglia: i tre Canon V-20E/G/S, JVC HC-7E/
HC-7GB e Yamaha CX5MIIB. Per queste non si assegnano dotazioni o date del modello
vicino. Le immagini condivise sono etichettate; una foto Victor giapponese non
viene usata per la variante JVC d’esportazione. Sono escluse le schermate software
del Talent TPS-312 e le immagini di sole schede elettroniche.

Restano inoltre conflitti reali da valutare, soprattutto su RAM già documentata
con unità o allestimenti diversi e CPU con fonti precedenti curate. Non vengono
risolti scegliendo automaticamente la nuova fonte. Anche i listini MSX di famiglia
sono conservati come evidenza senza attribuire indiscriminatamente il prezzo a
tutte le varianti.

[Resoconto della prova sul database](verifica.json). La prova usa una copia cloud
del database verificato dopo il supplemento Sakhr; non modifica il database del
Mac. Il resoconto distingue i dati proposti da quelli effettivamente scritti e
riporta i conflitti conservati, i conteggi, i test e le verifiche di replay.


### Risultato misurato sulla copia del database

Da **1.154 a 1.159 computer**, da **188 a 190 produttori**. Applicati **1.316
nuovi valori tecnici**, **323 rettifiche** (incluse le 37 separazioni RAM/VRAM),
**194 ritiri di geometrie raster**, **92 descrizioni**, **35 note** e **143
fotografie**. Conservati **113 testi curati**, tutti i prezzi, mercati, immagini
e copertine precedenti. Le **906 schede fuori ambito** restano identiche.
Le fonti passano da 8.015 a 8.215; ogni specifica nuova ha una citazione.

La cronologia aggiorna **150 date nelle commercializzazioni** e **13 date di
presentazione**, creando soltanto **sette righe** per schede che non avevano
alcuna commercializzazione. I cinque modelli nuovi hanno altre cinque righe:
le commercializzazioni complessive passano da 1.164 a 1.176. Restano **111
conflitti tecnici** e **11 cronologici** registrati senza sovrascrittura.

Nel campione MSX complessivo rimangono **19 schede senza fotografia** certa:
l’elenco è nel resoconto JSON e comprende anche modelli esterni a questo
supplemento, già trattati in precedenza. National e Victor MSX hanno tutti
almeno una fotografia nella copia verificata. Per Sony manca ancora HB-55D,
la cui identificazione non è stata risolta con una fonte specifica.

Verifica automatica: **952 test SQLite riusciti**, due test riservati a
PostgreSQL poi eseguiti con successo; **141 test PostgreSQL mirati** più **25**
controlli finali del pacchetto e dei casi saltati; **47 test frontend**. Build
React e Docker Compose riuscite, servizi sani. Chromium: otto schede, due
profili produttore e due cronologie Olivetti; desktop/mobile, entrambi i temi,
nessun errore JavaScript o overflow. I file fotografici originali sono stati
verificati via HTTP e usati dai controlli browser con cache locale: il test
non prova l’accesso diretto ai siti esterni da Chromium. Il replay conserva
identiche tutte le tabelle.


### Rettifica del controllo fotografico successivo

La verifica precedente contava la presenza di un’immagine. Sei Victor MSX
avevano ancora fotografie di omonimi estranei al computer: il conteggio non
ne attestava la correttezza. La [revisione fotografica successiva](../olivetti-victor-photos-2026-12/README.md)
controlla questi abbinamenti visivamente e li corregge, con tutele per le
modifiche manuali. Il resoconto JSON precedente rimane come evidenza storica
della prova eseguita, non come certificazione del soggetto di ogni foto.
