# Considerazioni comparative

La pagina **Confronta**, da 2 a 5 computer, mostra automaticamente una sezione
sotto la tabella. Calcola fino a **8 osservazioni** in italiano, raggruppate in
Evoluzione storica, Differenze tecniche e Confronto economico. Non forza un minimo:
con dati insufficienti mostra meno frasi o un messaggio discreto.

Il motore non importa il client API, non usa modelli AI, non accede alla rete,
non modifica dati e non introduce dipendenze. L'assistente storico rimane
indipendente. Non vengono richiamate automaticamente le sue risposte.

## Architettura e dati effettivi

- `frontend/src/comparison-insights.js`: funzioni pure `normalizeComparison` e
  `comparisonInsights`, più il registro descrittivo `COMPARISON_RULES`.
- `frontend/src/ComparisonInsights.jsx`: presentazione, icone già in lucide-react,
  temi ereditati e unica bibliografia richiudibile delle osservazioni generate.
- `frontend/src/comparison-insights.css`: stili limitati alla nuova sezione.
- `ComparisonTable.jsx` passa la risposta **già ottenuta** da `/api/compare` e la
  scelta delle configurazioni al componente; la tabella conserva il comportamento
  precedente. Nessun endpoint, schema, importer o dato storico è cambiato.

Vengono riutilizzati `displayConfigurations`, `displaySpecification`,
`selectedConfiguration`, `memorySpecifications` e `memoryText`. Le celle di testo
aggregate della tabella **non** vengono reinterpretate come numeri.

Campi letti dalla risposta attuale:

| Entità API | Campi e impiego |
| --- | --- |
| Computer | `id`, `model_name`, `manufacturer`, `manufacturer_id`, `categories` per identità e classificazioni censite |
| Configurazione | `display_configurations` o `configurations`, `id`, `configuration_ids`, `variant_name`, `display_name`, `model_variant` e `specifications` per delimitare l'allestimento |
| Specifica | `component_type`, `component_name`, `property_name`, `numeric_value`, `text_value`, `unit`, `normalized`, `display`, `sources` |
| Qualificazioni tecniche | `catalog_metric`, `resolution_state`, `memory_values`, `memory_notes`, `verification_status`, `estimated` quando trasmesse; riferimento, conflitto o quantità ambigue non diventano RAM installata |
| Commercializzazione | `display_releases` o `releases`; `release_date`, `date_evidence`, `date_scope`, `date_sources`, `field_sources`, `price`, `currency`, `price_type`, `market`, `model_variant`, `price_countries`, `original_markets`, `sources` |
| Note prezzi | `facts` con `type`/`fact_type` «Contesto del prezzo», `statement` e `sources`: i campi strutturati già importati, non ricerca libera nella descrizione del computer |

Un dato quantitativo o una data devono avere una citazione bibliografica associata.
Una fonte non significa verifica umana: i testi parlano di valori **riportati** o
**dichiarati**. Nessuna decisione viene scritta come `verified`. Un riferimento
bibliografico può non avere URL; solo link HTTP(S) senza credenziali sono resi
cliccabili. Produttori e categorie descrivono le classificazioni già nel catalogo,
senza attribuire a quelle etichette una nuova validazione storica.

## Regole (16)

Ogni regola definisce identificativo, categoria, dati necessari, priorità,
condizione di applicabilità e generatore. Le osservazioni includono ambito,
identificativi dei computer coinvolti e fonti. I candidati sono ordinati per
priorità e identificativo, poi eliminati per argomento/testo ripetuto e limitati
complessivamente a 8 (al massimo 4 tecnici e 3 per ciascuna altra categoria).

| Identificativo | Condizione e risultato |
| --- | --- |
| `history.chronology` | Almeno due date di commercializzazione supportate: anni estremi, eventuali pareggi, intervallo in **anni di calendario**. Se l'anno è uguale non deduce una generazione comune |
| `history.manufacturers` | Produttore condiviso, maggioranza o produttori differenti; identità aziendale del catalogo, senza fusioni per somiglianza del nome |
| `history.categories` | Classificazioni condivise/differenti; esclude l'etichetta generica «Calcolatore» |
| `technical.ram` | Unica quantità principale documentata; estremi, differenza e rapporto significativo, senza usare opzioni o massimi |
| `technical.clock` | Frequenza CPU scalare; Hz/kHz/MHz/GHz convertibili. Ricorda che il clock non misura da solo le prestazioni fra architetture |
| `technical.rom` | Capacità ROM, separata da RAM e memoria video |
| `technical.disk` | Capacità scalare esplicitamente attribuita a un disco rigido; non confronto con floppy, nastri o capacità generiche di natura ignota |
| `technical.cpu` | Modello condiviso o famiglie riconosciute con dizionario ristretto (x86, Z80, 6502, Motorola 68000, Intel 8080). Le famiglie sconosciute non diventano «altre architetture» |
| `technical.architecture` | Architetture esplicitamente riportate nelle specifiche CPU |
| `technical.os` | Indicazioni letterali sui sistemi operativi, senza dedurre compatibilità |
| `technical.video` | Modalità testuali documentate |
| `technical.resolution` | Risoluzioni video documentate |
| `technical.screen` | Caratteristiche letterali dello schermo; queste tre regole video condividono un argomento per evitare frasi ridondanti |
| `technical.units` | Messaggio se le convenzioni di memoria non consentono conversioni sicure |
| `economic.nominal` | Estremi, pareggi, differenza, percentuale con base esplicita e rapporto per il gruppo di offerte confrontabili più ampio |
| `economic.limits` | Valute differenti o impossibilità di dimostrare la confrontabilità; nessuna conversione o graduatoria inventata |

A parità di dati e opzioni, risultati e ordine sono deterministici. Anche la
permutazione dell'ordine dei computer selezionati non cambia le osservazioni.
Non viene generata ogni coppia possibile. Con valori parziali, ogni graduatoria
specifica ad esempio «Tra i 3 sistemi con dati confrontabili su 5 selezionati».
I pareggi elencano tutti i modelli coinvolti.

## Configurazioni, numeri e unità

La configurazione scelta usa la stessa risoluzione di ID/alias della tabella.
Con «Tutte le configurazioni», una quantità è confrontabile solo se è presente,
supportata e uguale in **tutti** gli allestimenti. Assenza non significa zero.
Range, liste alternative, ruoli di memoria separati, fonti discordanti, massimi,
valori di riferimento e capacità video non vengono promossi a RAM di base.

Per la memoria sono convertibili B/KiB/MiB/GiB quando la quantità è esatta.
La formattazione segue il catalogo: le etichette storiche visibili restano KB/MB.
I KB/MB/GB originali senza convenzione accertata sono **unità opache**: numeri
nella stessa unità possono essere confrontati, ma non viene supposto che
1024 KB siano 1 MB, né che si tratti necessariamente di multipli SI. Questo
preserva le decisioni già prese nella normalizzazione del database.

Il parser accetta valori numerici finiti e scalari testuali non ambigui, anche
`2,5`, `1 024,5`, `1.024,5` e `1,024.5`. Un testo come `1,024` o `1.024`, senza
una convenzione nota, può significare decimali o migliaia e viene escluso.
Non estrae un numero arbitrario da «16–64 KB», «due floppy + HDD» o una descrizione
libera. Prezzi nulli, vuoti, booleani, zero, negativi o non finiti sono esclusi.

Per la cronologia non usa ciecamente `year`/`first_release` dell'overview:
potrebbero contenere un anno di riferimento. Esclude date dichiarate come
riferimenti, produzione, presentazione o semplice presenza in un opuscolo;
usa le prime commercializzazioni documentate nel payload. Anni incompatibili
per lo stesso mercato/allestimento impediscono la frase. Disponibilità regionali
esplicitamente distinte possono invece avere anni differenti. Non deduce
successione, influenza, interoperabilità o potenza.

## Come funziona il confronto economico

Un importo e una valuta da soli **non** bastano. Il motore richiede:

1. Importo positivo, valuta ISO riconosciuta (incluse valute storiche come ITL,
   DEM, FRF) e fonte associata. Nessun cambio attuale o storico viene applicato.
2. Natura di lancio esplicita. Per «prezzo riportato», deve esserci una nota
   strutturata di ricerca che dichiari un prezzo di lancio, con **stesso importo,
   stessa valuta e fonte collegata**. La parola «verificato» nello stato della
   ricerca non viene scambiata per una verifica HHE.
3. Contesto d'offerta documentato: base/sola unità, kit o assemblato e indicazioni
   esplicite su monitor, stampante o altre periferiche. «Configurazione completa»
   senza contenuto sufficiente non identifica un'offerta confrontabile.
4. Stessa valuta, mercato/paese documentato, composizione, trattamento fiscale
   dichiarato (o non specificato per entrambe) e natura del prezzo. Un listino
   di lancio non è assimilato automaticamente a un prezzo generico.
5. Coerenza con la configurazione selezionata e gli eventuali vincoli
   `model_variant`. Senza una scelta, prezzi di più allestimenti non sono
   mescolati. Se un computer ha più importi contrastanti per lo stesso gruppo,
   non viene scelto arbitrariamente il più conveniente.

Le note vengono lette solo dai campi dell'importatore esistente: «Prezzo al
lancio», «Valuta», «Mercato / Paese», «Configurazione cui si riferisce»,
«Stato ricerca», «Affidabilità fonte» e «Note». Indicazioni esplicite di stima,
variante diversa o incertezza impediscono una graduatoria. La mancanza di indicazioni sulle periferiche resta distinta
dalla loro esclusione esplicita; le configurazioni base con periferiche non
precisate sono indicate come tali. Non si tenta di
interpretare con NLP o AI tutta la prosa delle fonti. Il riconoscimento del
contenuto dell'offerta è volutamente ristretto: formulazioni non riconosciute
producono un'omissione prudente.

Si seleziona il gruppo confrontabile più ampio; nei pareggi decide la chiave
stabile del gruppo. «Minimo» e «massimo» si riferiscono solo a quel gruppo,
non a sistemi senza prezzi. Esempio: 100 USD contro 125 USD → differenza 25 USD,
**25% rispetto al prezzo minimo di 100 USD**, rapporto 1,25:1. Prezzi uguali
producono una sola frase. Non vengono stimati qualità/prezzo o potere d'acquisto.

Tutti gli importi sono indicati come **nominali, non corretti per l'inflazione**.
Le date delle offerte sono mostrate solo se sostenute dai dati della relativa
commercializzazione. Una data del modello (`date_scope=model`) e «Anno lancio»
del foglio di ricerca non provano la data di applicazione del prezzo e non
vengono usati come tali. Se manca la data del prezzo, il testo lo dichiara.

Il parametro interno `priceBasis` accetta inizialmente solo `nominal`; altre
strategie vengono rifiutate. Per introdurre l'inflazione occorreranno veri indici
storici, relativa provenienza e test separati, non coefficienti preimpostati.

## Limiti dovuti ai dati

Molte schede hanno «prezzo riportato» senza una descrizione univoca dell'offerta.
In quei casi la sezione economica spiega perché omette il confronto numerico,
anche se la scheda contiene un importo. Lo stesso vale per RAM ambigua o priva di
fonte. Non sono problemi da correggere generando altri dati.

Non vengono applicate automaticamente tutte le somiglianze linguistiche: una
famiglia CPU sconosciuta, capacità conservate in prosa o un'offerta poco chiara
restano escluse. Le fonti fotografiche non sostituiscono una fonte tecnica.

## Prova e verifica

Dalla cartella del repository:

```bash
cd frontend
npm test
npm run build
# Con il frontend già in esecuzione (API sintetiche intercettate da Playwright):
HHE_BASE_URL=http://127.0.0.1:4173/ npm run test:browser:insights
```

Il test browser usa l'applicazione completa e risposte API sintetiche,
intercettate nel browser: **non scrive su alcun database**. Verifica 2–5 sistemi,
sottoinsiemi economici/valute, cambi di configurazione senza nuove richieste,
aggiornamenti di revisione, rimozioni, dati insufficienti, limite invariato e
assenza di chiamate AI o di un nuovo endpoint per le considerazioni. Controlla
entrambi i temi e larghezze 320/390/768/1440 px; salva screenshot e traccia delle
richieste in `frontend/test-results/comparison-insights` (ignorata da Git).
La CI esegue il test usando il frontend Docker esistente.

I test unitari coprono anche ROM/dischi, conversioni e unità ambigue, date
regionali, riferimenti non di lancio, prezzi invalidi e discordanti,
configurazioni/accessori/fisco diversi, pareggi, determinismo, deduplicazione,
valute cessate, righe ripetute e valori mancanti. I test API esistenti di confronto
restano la verifica del contratto backend, che non è stato modificato.

Sul Mac è sufficiente aggiornare il branch e ricostruire il frontend:

```bash
git pull --ff-only
docker compose -p hhe-import-test up -d --build web
```

Ricaricare una volta il frontend aggiornato, poi selezionare almeno due sistemi
in **Confronta**. Non occorre lanciare importazioni o migrazioni.

## Risultati della verifica di questa implementazione

- `npm test`: **78 test passati**, dei quali **29** dedicati al nuovo motore.
- `npm run build`: compilazione riuscita; rimane il consueto avviso Vite sul
  bundle JavaScript oltre 500 kB, non un errore.
- `npm run test:browser:insights`: passato sull'app completa, con scenari API
  sintetici e traccia delle richieste; entrambi i temi e quattro larghezze.
- `pytest backend/tests -k 'comparison or compare' -q`: **15 test passati**
  del contratto API esistente, su database temporanei isolati.
- Prova di lettura su due payload reali della copia disponibile (Olivetti A12
  e Osborne Executive): il motore usa qualificazioni e fonti già trasmesse,
  senza scritture e senza estrarre numeri dalle descrizioni. La memoria in
  convenzioni diverse non viene convertita arbitrariamente.

Questi controlli non attestano una nuova verifica storica delle fonti o dei
prezzi presenti nel database. Nessun servizio AI o database locale dell'utente
è stato contattato o modificato dal nuovo motore.
