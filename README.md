# Hardware History Explorer

Museo digitale dei calcolatori: pagina di benvenuto, catalogo, timeline,
produttori, schede tecniche e fotografie, confronto, statistiche e assistente AI.
Frontend React, API FastAPI e database PostgreSQL, distribuiti con Docker Compose.

Il **database è l'archivio**: contiene sistemi, produttori, specifiche, prezzi,
descrizioni, fonti, attribuzioni e cronologia delle importazioni. Le fotografie
caricate sono nel volume dedicato. Il codice non include più i vecchi pacchetti
usati per costruire il catalogo e non inserisce computer dimostrativi all'avvio.

## Avvio e aggiornamento

Con Docker Desktop avviato, dalla cartella del repository. Il branch stabile
è `main` e il progetto Docker è `hardware-history-explorer`.
Chi usa ancora `hhe-import-test` deve prima seguire il
[passaggio con trasferimento completo dei dati](docs/DOCKER_PROJECT_MIGRATION.md).

```bash
# Aggiornare il branch stabile, alla stessa revisione sui due computer
git switch main
git pull --ff-only

docker compose up -d --build --wait --wait-timeout 900
```

Aprire **http://localhost:8080**. Documentazione API:
**http://localhost:8000/docs**. Usare il nome Compose dell'istanza con i propri
volumi se diverso da `hardware-history-explorer`; `docker compose ls -a` elenca le istanze.
I servizi restano associati all'interfaccia locale.

Questa versione include il [catalogo pubblico](docs/PUBLIC_CATALOG.md), basato
sul database del proprietario esportato dal Mac il **9 dicembre 2026** e
arricchito con Aquarius, quattro sistemi Xerox, le architetture CPU, Olympia
BOSS e la revisione Lawrie LTM:
**1.108 sistemi, 163 produttori, 10.359 specifiche e 7.604 fonti**.
Il primo avvio con volumi nuovi lo carica automaticamente, con prezzi,
attribuzioni, 5 fotografie locali, il logo LTM locale e 910 immagini esterne collegate.
La [revisione corrente](docs/datasets/olympia-lawrie-2026-12-11/README.md)
documenta fonti e limiti dei nuovi dati; la
[classificazione dei processori](docs/datasets/catalog-architecture-2026-12-09/README.md)
conserva i criteri delle architetture CPU.
Aggiornare il codice su un'istanza esistente conserva i dati:
**non occorre reimportare il database né rieseguire popolamenti**.
Le nuove correzioni a un archivio già presente si applicano con il file
una tantum descritto nella revisione corrente del catalogo.
Un archivio esistente, anche svuotato intenzionalmente, non viene sovrascritto
dal catalogo distribuito. `HHE_CATALOG_AUTOLOAD=0` in `.env` disattiva il
caricamento iniziale per chi preferisce un nuovo archivio vuoto.
Le migrazioni e la manutenzione incrementale restano automatiche.

Arresto senza cancellare i volumi:

```bash
docker compose -p hardware-history-explorer down
```

Per diagnosticare l'avvio:

```bash
docker compose -p hardware-history-explorer ps -a
docker compose -p hardware-history-explorer logs --tail=150 api
```

## Backup e trasferimento fra computer

[Guida completa a backup, ripristino e recupero](docs/BACKUP_TRANSFER.md).
Lo strumento trasferisce PostgreSQL e fotografie caricate, conservando fonti,
prezzi, originali e stato delle importazioni. `.env` e chiavi API restano locali.
I due computer devono utilizzare la stessa versione Git del progetto.

Su Windows, da PowerShell:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\tools\Transfer-HheArchive.ps1 -Mode Export -ProjectName hardware-history-explorer
```

Sul Mac, con PowerShell 7 già installato:

```bash
pwsh -NoProfile -File ./tools/Transfer-HheArchive.ps1 -Mode Export -ProjectName hardware-history-explorer
```

Copiare il file creato in `backups/` sul secondo computer. Per ripristinarlo sul Mac:

```bash
pwsh -NoProfile -File ./tools/Transfer-HheArchive.ps1 -Mode Restore -ProjectName hardware-history-explorer -ArchivePath "./backups/NOME-FILE.hhe-backup.tar.gz" -ConfirmRestore
```

Su Windows usare lo stesso script con `powershell` e percorsi Windows.
Il ripristino sostituisce l'archivio di destinazione dopo averne creato un backup
automatico. Non cancellare i volumi Docker per aggiornare il programma.

## Pubblicare il catalogo locale

L'esportatore legge il database dell'istanza Docker sul proprio computer e
prepara un pacchetto per la distribuzione, senza modificarlo o pubblicarlo.
Sul Mac, dopo aver aggiornato e ricompilato i servizi come sopra:

```bash
pwsh -NoProfile -File ./tools/Export-HheCatalog.ps1 -ProjectName hardware-history-explorer
```

Il comando stampa il percorso di `exports/catalog-….hhe-catalog.zip`.
Contiene il catalogo consultabile e le attribuzioni, escludendo originali delle
importazioni, cronologie operative, note private delle associazioni e chiavi.
Non sostituisce un backup completo. Le immagini esterne restano collegamenti
alle rispettive fonti. [Formato, controlli e procedura di rilascio](docs/PUBLIC_CATALOG.md).

## Gestione del catalogo

In **Amministrazione** rimangono disponibili:

- Computer e produttori: inserimento, modifica ed eliminazione, dati aziendali,
  loghi e relative attribuzioni.
- Fonti, categorie e gestione delle fotografie; ricerca e associazione
  automatica tramite Wikimedia Commons.
- Importazione di CSV, JSON, fogli Excel dei prezzi, descrizioni storiche JSON
  e materiale 1000bit autorizzato; anteprima, applicazione, conflitti, verifiche
  umane, esiti e ripresa delle importazioni.
- Resoconto dei produttori, calcolato sui dati effettivi del database.
- Svuotamento esplicito dell'archivio quando necessario.

Gli importatori generici restano operativi per nuovi contenuti. Sono stati
ritirati i comandi e i pulsanti che riapplicavano le raccolte storiche già
importate: non servono per consultare, modificare o trasferire l'archivio.

Documentazione:

- [Produttori e profili](docs/MANUFACTURERS.md)
- [Fonti e formati di importazione](docs/IMPORT_SOURCES.md)
- [Backup e trasferimento](docs/BACKUP_TRANSFER.md)
- [Catalogo pubblico e prima installazione](docs/PUBLIC_CATALOG.md)
- [Schede tecniche e RAM](docs/TECHNICAL_SHEETS.md)
- [Commercializzazione](docs/RELEASE_SUMMARIES.md)
- [Considerazioni comparative](docs/comparison-insights.md)
- [Pulizia fisica del catalogo](docs/PHYSICAL_CATALOG_CLEANUP.md)
- [Normalizzazione CPU](docs/CPU_NORMALIZATION.md) e [clock](docs/CLOCK_NORMALIZATION.md)
- [Strumenti ritirati e recupero dalla cronologia Git](docs/RETIRED_POPULATION_TOOLS.md)

## Manutenzione dei dati

Le normalizzazioni necessarie a importazioni e modifiche rimangono nel backend:
nomi CPU, clock, unità, RAM, identità dei modelli, commercializzazioni e fonti.
Agiscono sulle tabelle principali e conservano gli originali nell'audit.
Le regole non inventano dati storici né promuovono automaticamente un valore
a verificato. L'editor e l'assistente leggono lo stesso archivio.

Non sono più distribuiti `app.cpu_cleanup`, `app.clock_cleanup`, gli importatori
specifici HP/IBM/DEC e gli altri programmi di popolamento una tantum. La logica
ancora utilizzata risiede in moduli di servizio, senza interfacce CLI di
popolamento. I vecchi identificativi dell'audit restano validi nel database.

## Assistente AI

Facoltativamente copiare `.env.example` in `.env` e configurare
`OPENAI_API_KEY`; `OPENAI_MODEL` ha come valore predefinito `gpt-4.1-mini`.
Ricreare il servizio API dopo una modifica alla configurazione.
L'assistente consulta i dati locali e le fonti archiviate. Le chiamate al
fornitore AI dipendono dalla chiave, dalla quota e dal piano API configurati.
La consultazione del catalogo e le importazioni non richiedono l'assistente.

## Sviluppo e test

Backend:

```bash
python -m venv .venv
# Attivare .venv secondo il proprio sistema operativo
python -m pip install -r backend/requirements.lock
cd backend
python -m pytest -q
```

I test usano un database SQLite temporaneo. Per PostgreSQL impostare
`HHE_TEST_DATABASE_URL` su un database dedicato il cui nome termini in `_test`.
I dati dimostrativi esistono solo nei test e vengono caricati esplicitamente
nella CI browser; non fanno parte dell'immagine dell'applicazione.

Frontend:

```bash
cd frontend
npm ci
npm test
npm run build
```

`npm run test:browser:insights` controlla il confronto con API simulate;
gli altri test browser usano un'istanza di test. Non indirizzarli all'archivio
personale. La CI verifica anche PostgreSQL, Docker Compose e il trasferimento
completo dell'archivio fra istanze isolate.
