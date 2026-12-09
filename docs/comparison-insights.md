# Considerazioni comparative

In **Confronta**, selezionando da 2 a 5 computer, HHE genera fino a **12
osservazioni** in italiano, raggruppate in Evoluzione storica, Differenze
tecniche e Confronto economico. Sono regole deterministiche eseguite nel browser
sul payload già caricato dalla tabella. Non usano AI, non accedono alla rete,
non modificano il database e non cambiano il limite di selezione.

## Dati e qualificazioni

Il primo motore ometteva le caratteristiche senza una citazione pubblica per
campo, i valori alternativi e i prezzi senza un contesto completo dell'offerta.
Nel catalogo attuale questo nascondeva anche informazioni presenti nelle schede,
specialmente dopo la rimozione delle fonti interne. Ora una caratteristica
censita resta descrivibile anche senza una citazione visibile. Non viene
promossa a dato verificato e le fonti effettivamente disponibili restano
consultabili in fondo al pannello.

| Entità API esistente | Campi utilizzati |
| --- | --- |
| Computer | `id`, `model_name`, `manufacturer`, `manufacturer_id`, `categories` |
| Configurazione | `display_configurations`/`configurations`, `id`, `configuration_ids`, `variant_name`, `display_name`, `model_variant`, `display_model_variant`, `specifications` |
| Specifica | `component_type`, `component_name`, `property_name`, `numeric_value`, `text_value`, `unit`, `normalized`, `display`, `sources` |
| Qualificazioni | `catalog_metric`, `resolution_state`, `memory_values`, `memory_notes`, `verification_status`, `estimated` quando presenti |
| Commercializzazione | `display_releases`/`releases`, `release_date`, `date_scope`, `date_evidence`, `date_sources`, `field_sources`, `price`, `currency`, `price_type`, `market`, `model_variant`, paesi originali e `sources` |
| Contesto prezzi | `facts` del tipo «Contesto del prezzo»: campi strutturati del foglio già importato, fra cui importo, valuta, anno di lancio, mercato, configurazione, affidabilità e stato ricerca |

Le funzioni `displayConfigurations`, `displaySpecification`,
`selectedConfiguration`, `memorySpecifications` e `memoryText` sono riutilizzate.
Le celle aggregate della tabella non vengono reinterpretate come numeri.
Non vengono aggiunti endpoint, migrazioni o importatori del catalogo.

## Regole e selezione

Il registro `COMPARISON_RULES` espone identificativo, categoria, prerequisiti e
priorità delle **28 regole**. Ogni osservazione riporta ambito, computer coinvolti
e fonti disponibili. I risultati sono ordinati per priorità e ID, deduplicati
per argomento/testo e limitati a 12: al massimo 8 tecnici, 2 storici e 3 economici.
Il limite interno è configurabile fino a 16. Non è previsto un minimo artificiale.

I rapporti numerici indicano entrambi i sistemi estremi, le rispettive quantità
e la differenza: per esempio «La frequenza di clock riportata di Amstrad PPC640
(8 MHz) è 4 volte quella di BBC Micro Model B (2 MHz), con una differenza di
6 MHz». Il confronto non sceglie frequenze da stringhe alternative: la
[rettifica del clock nel database](CLOCK_NORMALIZATION.md) produce un valore
numerico nelle tabelle principali, condiviso anche da editor e assistente.

- **Cronologia documentata:** prime commercializzazioni supportate, anni estremi,
  pareggi e intervallo temporale. Non deduce successioni, influenza o generazioni.
- **Anni del catalogo:** quando le date documentate non coprono i sistemi,
  espone anche gli anni di riferimento, presentazione o produzione, distinguendoli
  da una data di lancio. Anni incompatibili per lo stesso mercato non vengono
  selezionati arbitrariamente.
- **Produttori e categorie:** classificazioni censite; hanno priorità inferiore
  alle differenze tecniche e ai prezzi.
- **Quantità tecniche:** RAM, ROM, frequenza CPU e dischi rigidi con valori
  scalari compatibili. Estremi, differenze e rapporti si riferiscono soltanto
  al sottoinsieme effettivamente confrontabile, con pareggi espliciti.
- **Profili tecnici:** RAM ed espansioni, CPU e architetture, clock alternativi,
  grafica/schermo, audio, supporti, sistemi operativi/software, porte/bus,
  ROM/firmware. Espone anche dati di un solo sistema, indicando che mancano
  negli altri. Le configurazioni diverse conservano nome e contenuto.
- **CPU:** modelli letterali e famiglie riconosciute (x86, Z80, 6502, Motorola
  68000, Intel 8080, ARM), accompagnati in «Processori e famiglie» dall’architettura
  registrata per ogni sistema. Le frasi di contesto distinguono larghezza
  architetturale, bus esterno, indirizzamento e prestazioni. Per i Motorola 68000
  classificati a 32 bit si chiarisce il significato storico di «16/32 bit»;
  organizzazioni decimali e larghezze multiple restano esplicite. Una famiglia
  sconosciuta non diventa un’architettura inventata: il dato arriva dalla
  specifica CPU · Architettura, con le sue fonti e la configurazione selezionata.
  Valori respinti o non univoci non vengono scelti arbitrariamente.
- **Economia:** confronto rigoroso di offerte omogenee, panoramica degli
  importi originali, confronto storico più ampio ed eventuali limiti dei dati.

Stessi dati e configurazioni producono sempre lo stesso risultato, anche
invertendo l'ordine dei computer. Non viene generata ogni coppia possibile.

Nella scheda tecnica e nella tabella di confronto **CPU · Architettura** segue
subito **CPU · Frequenza**. Se la frequenza manca, segue il modello della CPU.
Questo ordinamento di presentazione conserva l’ordine degli altri campi,
compresa la coppia RAM/opzioni; non modifica righe o valori nel database.

### Memoria, numeri e varianti

Le quantità principali usate nei rapporti devono essere scalari e coerenti in
tutte le configurazioni attive. I riferimenti, le capacità massime, la memoria
video, i range e le opzioni non diventano RAM installata. Vengono però descritti
nel profilo RAM: per esempio «configurazione di riferimento: 1 MB; opzioni:
512 KB / 1024 KB». Una stringa come «512 KB (esp. 1 MB)» resta tale: non viene
sostituita arbitrariamente con 1 MB.

Con una selezione esplicita viene usata la stessa risoluzione di ID/alias della
tabella. Con tutte le configurazioni vengono riportate le differenze invece di
scartare l'intero argomento. Le qualificazioni restano legate alle singole
asserzioni anche nei payload dei server precedenti.

B/KiB/MiB/GiB consentono conversioni esatte; le etichette visibili seguono il
catalogo (KB/MB). I KB/MB originali senza convenzione accertata non vengono
convertiti arbitrariamente in byte. Hz/kHz/MHz/GHz sono convertibili.
Il parser numerico accetta formati scalari non ambigui e rifiuta booleani,
null, valori non finiti o separatori ambigui come `1,024`. Valore assente non
significa zero; uno zero esplicitamente documentato rimane distinto dall'assenza.
Asserzioni respinte, discordanti, ambigue o stimate non alimentano le graduatorie.

## Confronti economici

### Offerte omogenee

La regola `economic.nominal` conserva il confronto più rigoroso: stessa valuta,
mercato, natura, composizione e trattamento fiscale dell'offerta, con fonte e
contesto collegati. Non assimila un kit a un computer assemblato, un prezzo base
a un pacchetto con monitor o una configurazione espansa alla base. Usa il gruppo
omogeneo più ampio, esplicitandone la copertura sul totale selezionato.

### Prezzi censiti e confronto storico

La mancanza di un contesto completo **non nasconde più gli importi**.
`economic.reported` mostra prezzi, valuta, mercato, contesto e anno disponibile,
oltre all'eventuale equivalente nominale in USD.

`economic.historical` confronta gli **importi censiti**, anche di mercati e offerte
diversi, senza dichiarare equivalenti i prodotti o stabilirne la convenienza.
Richiede un unico prezzo non incerto per computer nel contesto attivo:

- Nella stessa valuta confronta direttamente gli importi nominali, anche prima
  dell'inizio delle serie dei cambi.
- Con valute differenti converte in USD usando il cambio medio storico dell'anno
  esplicitato per ciascun importo. Non confronta 649 GBP con 595 USD come se
  fossero la stessa unità monetaria.
- Anni usati: data dell'offerta quando supportata; altrimenti anno di lancio
  della ricerca prezzi collegata; altrimenti anno di riferimento del modello.
  Il criterio viene scritto nel testo. Un anno del modello non viene dichiarato
  data documentata di applicazione del prezzo.
- Offerte multiple incompatibili, stime, ricerche a bassa affidabilità e prezzi
  non collegati alla variante selezionata restano visibili ma non generano una
  graduatoria numerica arbitraria.
- Se manca il cambio per un anno/valuta, mostra l'importo originale. Eventuali
  estremi del sottoinsieme confrontabile non vengono estesi agli altri sistemi.

Minimo, massimo, pareggi, differenza e rapporto hanno sempre una valuta.
La percentuale è `(massimo − minimo) / minimo × 100`, con il minimo indicato
come base. Gli importi sono **nominali, senza correzione per l'inflazione**:
non rappresentano lo stesso potere d'acquisto. Neppure la conversione valutaria
rende identiche dotazioni, tasse e condizioni commerciali.

### Cambi storici inclusi nell'app

`historical-exchange-data.js` contiene osservazioni del **Board of Governors
of the Federal Reserve System (US)**, distribuite da **FRED, Federal Reserve
Bank of St. Louis**, scaricate il 7 dicembre 2026. Non sono interrogate durante
il confronto. Ogni serie conserva URL del CSV, fonte, direzione, frequenza,
data di acquisizione e SHA-256 del CSV originale.

| Valuta | Serie FRED | Periodo incluso | Unità e metodo |
| --- | --- | --- | --- |
| GBP | [AEXUSUK](https://fred.stlouisfed.org/series/AEXUSUK) | 1971–2025 | USD per GBP, media annua ufficiale |
| JPY | [AEXJPUS](https://fred.stlouisfed.org/series/AEXJPUS) | 1971–2025 | JPY per USD, media annua ufficiale |
| CAD | [AEXCAUS](https://fred.stlouisfed.org/series/AEXCAUS) | 1971–2025 | CAD per USD, media annua ufficiale |
| CHF | [AEXSZUS](https://fred.stlouisfed.org/series/AEXSZUS) | 1971–2025 | CHF per USD, media annua ufficiale |
| AUD | [AEXUSAL](https://fred.stlouisfed.org/series/AEXUSAL) | 1971–2025 | USD per AUD, media annua ufficiale |
| NZD | [AEXUSNZ](https://fred.stlouisfed.org/series/AEXUSNZ) | 1971–2025 | USD per NZD, media annua ufficiale |
| SEK | [AEXSDUS](https://fred.stlouisfed.org/series/AEXSDUS) | 1971–2025 | SEK per USD, media annua ufficiale |
| NOK | [AEXNOUS](https://fred.stlouisfed.org/series/AEXNOUS) | 1971–2025 | NOK per USD, media annua ufficiale |
| DKK | [AEXDNUS](https://fred.stlouisfed.org/series/AEXDNUS) | 1971–2025 | DKK per USD, media annua ufficiale |
| HKD | [AEXHKUS](https://fred.stlouisfed.org/series/AEXHKUS) | 1981–2025 | HKD per USD, media annua ufficiale |
| EUR | [AEXUSEU](https://fred.stlouisfed.org/series/AEXUSEU) | 1999–2025 | USD per EUR, media annua ufficiale |
| DEM | [EXGEUS](https://fred.stlouisfed.org/series/EXGEUS) | 1971–2001 | DEM per USD, media delle 12 medie mensili |
| ITL | [EXITUS](https://fred.stlouisfed.org/series/EXITUS) | 1971–2001 | ITL per USD, media delle 12 medie mensili |
| FRF | [EXFRUS](https://fred.stlouisfed.org/series/EXFRUS) | 1971–2001 | FRF per USD, media delle 12 medie mensili |

Le medie derivate dalle serie mensili sono indicate nel testo. Non vengono
interpolati anni mancanti, non si usano cambi attuali o coefficienti fittizi.
I cambi annuali sono un riferimento storico indicativo, non il cambio del giorno
del lancio o dell'acquisto. Le valute non coperte restano nella valuta originale.

Esempio sui dati della copia del catalogo: BBC A3000, 649 GBP, anno 1989;
cambio AEXUSUK 1,6382 USD/GBP → **1063,19 USD**. Amiga 500, 595 USD, anno
1987; Atari ST, 799 USD, anno 1985. La differenza fra gli importi estremi è
468,19 USD, 78,69% rispetto a 595 USD, rapporto circa 1,79:1. L'offerta ST
menziona un monitor monocromatico, quella Amiga lo esclude: il pannello conserva
questi contesti e non interpreta il rapporto come convenienza relativa.

Il tool esplicito di manutenzione ricostruisce il file da CSV ufficiali:

```bash
python tools/update_historical_exchange.py --retrieved 2026-12-07 --through-year 2025
# Oppure, senza rete, usando i CSV già scaricati come AEXUSUK.csv, EXGEUS.csv, ecc.:
python tools/update_historical_exchange.py --retrieved 2026-12-07 --through-year 2025 --csv-dir /percorso/csv
```

Il tool valida intestazioni, date, duplicati e quantità positive finite. Per
una serie mensile accetta soltanto gli anni con tutti e dodici i mesi. Scrive
l'output solo dopo aver validato tutte le serie. Richiede solo la libreria
standard Python. L'app non esegue questo comando automaticamente.
Il parametro `priceBasis` del motore accetta solo `nominal`; eventuali future
strategie d'inflazione richiedono veri indici storici e test dedicati.

## Interfaccia e file

Ogni riepilogo storico, tecnico o economico ha un titolo e un **elenco puntato
con una voce per sistema**. Avvertenze, rapporti numerici e note comuni sono
paragrafi separati dopo l'elenco. I messaggi generali senza dati individuali
restano note, senza creare voci artificiali.

Il motore restituisce `layout` con `title`, `intro`, `items`
(`computerId`, `label`, `text`) e `notes`. Le voci nascono dai dati strutturati:
non si suddivide il testo in base a punti, virgole o nomi dei computer.
Il campo `text` originale resta disponibile per deduplicazione e compatibilità.
I calcoli e le qualificazioni dei dati non cambiano con l'impaginazione.

- `frontend/src/comparison-insights.js`: normalizzazione, regole, ordinamento e
  deduplicazione delle osservazioni.
- `historical-exchange.js` e `historical-exchange-data.js` nella stessa directory:
  conversione nominale locale e dataset tracciato.
- `ComparisonInsights.jsx` e `comparison-insights.css`: presentazione, temi
  esistenti, bibliografia e testi tecnici su due colonne (una su mobile).
- `ComparisonTable.jsx` continua a passare il payload già caricato: selezioni,
  varianti e revisioni dei dati aggiornano le considerazioni immediatamente.

## Verifica

```bash
cd frontend
npm test
npm run build
HHE_BASE_URL=http://127.0.0.1:4173/ npm run test:browser:insights
# Dalla radice del progetto:
python -m unittest discover -s tools/tests -v
```

Il browser test intercetta le API con risposte sintetiche e con una fixture
minimale dei tre payload reali che hanno evidenziato il problema. Non scrive
su database. Verifica selezione di 2–5 sistemi, varianti, aggiunta/rimozione,
revisioni, prezzi, fonti, conversioni, assenza di chiamate AI, entrambi i temi e
320/390/768/1440 px. La fixture conserva soltanto i campi necessari, senza
fotografie o descrizioni. La CI include già entrambi i gruppi di test.

Risultati dell'aggiornamento:

- **90 test frontend passati**, di cui 41 dedicati al confronto automatico.
- Build React riuscita; persiste l'avviso Vite preesistente sul bundle >500 kB.
- Browser test passato, compreso il caso reale BBC A3000 / Amiga 500 / Atari ST.
- Dataset dei cambi ricostruito dai CSV scaricati: output identico byte per byte.
- **13 test dei tool passati**, inclusi 5 nuovi su CSV dei cambi incompleti,
  duplicati, valori invalidi e anni da escludere.
- Controllo in sola lettura sulla copia cloud di **1159 sistemi**, suddivisi in
  232 gruppi da massimo 5: contenuti tecnici in 232 gruppi, economici in 178,
  conversioni storiche in 39. Risultati invariati invertendo ogni selezione.
- Impaginazione a elenchi verificata nel browser per cronologia, produttori,
  CPU, memoria, grafica e prezzi, in entrambi i temi e alle quattro larghezze.
  Un confronto prima/dopo su 232 gruppi conferma testi originali, fonti,
  selezione delle osservazioni e calcoli invariati.

Quest'ultimo controllo misura la copertura delle regole, non una nuova verifica
storica di tutte le specifiche. Nessun dato del catalogo viene modificato.

Sul Mac, dopo l'aggiornamento del branch:

```bash
git pull --ff-only
docker compose -p hhe-import-test up -d --build web
```

Ricaricare una volta il frontend. Non occorrono importazioni o migrazioni.
