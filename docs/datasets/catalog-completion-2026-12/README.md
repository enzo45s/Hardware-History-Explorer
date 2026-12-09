> **Documentazione storica.** I programmi e i pacchetti di popolamento citati sono stati ritirati. Le istruzioni CLI di questa pagina non si applicano alla distribuzione corrente; usare Amministrazione per importare nuovi file. Originali recuperabili dalla revisione Git `fc7b9f8`.

# Completamento Olivetti, Osborne e Altair — dicembre 2026

Il pacchetto offline `backend/app/importing/data/catalog-completion-2026-12-v1.json`
aggiorna **solo schede esistenti**. Non ripristina computer cancellati, non crea
produttori, non cambia foto o nomi. Ogni specifica ha fonte, breve evidenza e
asserzione da verificare. Una citazione non equivale a una verifica umana.

## Applicazione sul database locale

Dalla cartella del repository, sul branch `feat/historical-data-import`:

```bash
git pull --ff-only
docker compose -p hhe-import-test up -d --build --wait --wait-timeout 900
docker compose -p hhe-import-test exec api python -m app.importing.catalog_completion
docker compose -p hhe-import-test exec api python -m app.importing.catalog_completion --apply
```

Il primo comando Python mostra l'ambito senza modifiche. Il secondo applica
il supplemento in una transazione. Un'interruzione annulla l'operazione; la
ripetizione dello stesso pacchetto risponde `already_applied` senza nuove righe.
Non occorre reimportare un dump o ripetere i precedenti supplementi.

Foto, prezzi, mercati, descrizioni curate e valori verificati/manuali rimangono
conservati. Differenze non riconducibili a una rettifica documentata diventano
conflitti, non sovrascritture. Le date già curate o riferite a una variante
restano protette. La descrizione e i dettagli di un esemplare non sono una prova
della dotazione standard di tutta la famiglia.

## Fonti effettivamente consultate

- **Brochure originali Olivetti conservate da Olivrea**: A12, M316, Laptop S20,
  PCS 42, PCX 386, P500, CP486, Philos 22/22 Color e Philos 44/44 Color.
  Gli URL dei PDF e i riferimenti alle pagine sono nelle singole asserzioni.
  A12 e M316 hanno 1 MB standard, S20 2 MB; il PCS 42 ha più processori alternativi.
  Il depliant distingue PCS 42 desktop e PCS 42 E anche minitower.
- **Pocket Service Guide Olivetti**, capitolo 35, conservata da Ardent Tool:
  identifica esplicitamente **M300-28 / PCS44**, 486SX 25 MHz, 4 MB saldati,
  espansione fino a 20 MB e controller OAK OTI-077.
- **MacDat**, pagine attuali delle famiglie Philos, Echos 20 ed Echos 40:
  utilizzate le righe dei singoli modelli. Il Philos 33 conserva le alternative
  20/25 MHz, 2/4 MB e 60/80 MB, senza inventare una configurazione unica.
  Per il Philos 22 la brochure indica 84/120 MB, mentre MacDat indica 80 MB:
  il valore della brochure è riportato esplicitamente con questo limite.
- **ESoCoP**, scheda specifica M28 SP XP1076: CPU, RAM, disco da 70 MB,
  schermo e sistemi operativi; non una derivazione dal solo nome “M28”.
- **Computer History Wiki**, revisione 33685 del M700-10: clock interno
  100 MHz distinto dai 50 MHz esterni, cache, EISA, SCSI, rete e Windows NT.
- **MCbx**, Echos P75/860c: caratteristiche di un esemplare documentato,
  qualificate nel testo. I 16 MB SIMM aggiunti non diventano RAM standard;
  l'introduzione “1994?” non diventa una data certa.
- **Oldcomputers.net**, Osborne 1 e Vixen: memoria, dischi, schermo, software,
  interfacce e aggiornamento Screen-Pac. Il Vixen commerciale del 1985 è
  distinto dal prototipo nero del 1983 mai commercializzato.
- **Wikipedia**, API ufficiale, revisione **1389268797** di Osborne Executive:
  **124 KB principali e 4 KB caratteri separati**, CP/M Plus e periferiche.
  La revisione **1388324745** di Altair 8800 documenta il bus S-100.
  Le richieste HTML hanno ricevuto 403; l'API con User-Agent identificato era
  accessibile. Nessun aggiramento del blocco HTML.
- **DeRamp / Mike Douglas**, documentazione della scheda 680b: 1 KB RAM,
  monitor PROM separato da 256 byte, porte e possibilità di espansione.
  Le note **Martin Eberhard, 8800b Turnkey Module Notes (2014)** distinguono
  le revisioni del modulo: **1 KB SRAM solo nella prima revisione non modificata**.
  Non viene inventata una dotazione RAM standard per l'intero 8800bt.

Sono stati letti i documenti per estrarne fatti e brevi evidenze. PDF e immagini
originali non vengono redistribuiti nel repository. La ricerca ha riutilizzato
anche le descrizioni del catalogo come indizi, tornando alle fonti esterne prima
di trasferire i dati nei campi tecnici. Nessuna chiamata a servizi AI a pagamento.

## Ambito e limiti

Esaminata la copia disponibile di **81 Olivetti, 5 Osborne e 2 Altair**; arricchite
26 schede (19 Olivetti e tutte le 7 schede Osborne/Altair, con ambito limitato per
Nuevo). Questo non attesta l'accesso diretto al database del Mac.

Rimangono senza una tabella tecnica puntuale i BCS **2005, 2010, 2020, 2035** e
l'**M4 40 Modulo**. Il catalogo del museo ne conferma l'esistenza, ma non basta per
attribuire CPU/RAM degli altri BCS. Una pubblicità M4-75/M4-90 non documenta
l'M4 40. La brochure M211V non viene applicata automaticamente al M211 senza V.
Per il **Nuevo Video**, la fonte Osborne 1 documenta la piattaforma di base,
non la configurazione esatta della modifica: aggiunto il contesto, conservate
le specifiche precedenti in attesa di un manuale specifico.

Una discrepanza testuale resta da rivedere manualmente: l'introduzione già curata
dell'**Osborne Executive** dice «commercializzato nel 1982». Oldcomputers.net
colloca nel 1982 l'annuncio del successore, mentre la fonte inglese usata per
la commercializzazione documenta aprile 1983. Il supplemento aggiorna la data
strutturata senza riscrivere automaticamente quel testo preesistente. I nuovi
dati rimangono da verificare; l'assenza di conflitti tecnici nel report non
equivale alla concordanza di ogni frase delle fonti storiche.

L'inventario completo esaminato è in `research.reviewed_models` nel pacchetto.
Le altre schede già documentate non ricevono specifiche duplicate soltanto per
far aumentare il numero di record aggiornati.

## Risultato sulla copia PostgreSQL

Applicazione verificata su un clone, non sul database di partenza:

| Entità | Prima | Dopo |
| --- | ---: | ---: |
| Computer | 1159 | 1159 |
| Produttori | 190 | 190 |
| Specifiche | 8950 | 9112 |
| Configurazioni | 1197 | 1205 |
| Fotografie | 889 | 889 |
| Commercializzazioni | 1176 | 1176 |
| Fonti | 8257 | 8270 |

**168 specifiche aggiunte, 6 rettificate, 6 obsolete ritirate**, 3 descrizioni
preimpostate sostituite (due Altair e Screen-Pac), 3 date documentate applicate:
Executive aprile 1983, Vixen 1985, Altair 680b 1976. Nessun conflitto residuo
nel supplemento applicato alla copia di riferimento. Le 8 configurazioni nuove
sono le schede tecniche delle macchine che ne erano prive.

Confronto per riga: tutte le 889 immagini, tutti i prezzi/valute/mercati, tutti
i metadati delle fonti preesistenti e tutte le descrizioni curate conservati.
Seconda esecuzione: identici conteggi e hash di tutte le tabelle, revisione del
catalogo invariata. Le nuove asserzioni sono pending, nessuna diventa verified.

Vedi `verification.json` per il riepilogo riproducibile, le coperture per modello
e la risposta dell'importatore. Il checksum identifica esattamente il pacchetto.

## Verifiche del codice

- Suite backend completa SQLite: **974 passati, 4 saltati** (casi PostgreSQL).
  Esecuzione in quattro processi pytest con database e directory separati.
- PostgreSQL: **53 test** di importazione/revisione/catalogo/ricerca, e **35 test**
  di regressione comprendenti migrazioni ripetute, Sakhr, importatore nuovo e
  concorrenza. I gruppi si sovrappongono e non vanno sommati.
- Frontend: **49 test unitari**, compilazione Vite e build Docker API/web.
- Browser dedicato: ritorno esatto alla lista con pulsante app e browser,
  navigazione Avanti, posizione nel profilo produttore, aggiornamenti API e SQL,
  confronto rinominato/eliminazione di una selezione, mobile/tema scuro,
  metadati ed editor inattivi aggiornati, bozza non salvata conservata.
- Docker Compose: database, API e frontend healthy.

La build segnala il consueto avviso Vite sul bundle JavaScript sopra 500 kB;
non è un errore di compilazione. Le verifiche browser usano fixture locali:
non attestano la disponibilità futura dei siti esterni o del Docker sul Mac.

Passate anche le suite browser esistenti di amministrazione, home e produttori,
e la suite importazioni sul database dimostrativo pulito previsto dalla fixture.
I controlli su testi completi e immagini usano gli elementi visibili: la lista
sottostante rimane montata mentre leggi il dettaglio.
