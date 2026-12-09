# Backup completo e trasferimento fra computer

`tools/Transfer-HheArchive.ps1` crea e ripristina un singolo archivio
**`.hhe-backup.tar.gz`** per PostgreSQL + fotografie. Funziona con Windows
PowerShell 5.1 incluso in Windows e PowerShell 7 su Windows, macOS e Linux;
occorre Docker Desktop con container Linux. Su macOS installa PowerShell 7
separatamente. Non richiede Python o PostgreSQL installati sul computer.
Non aggiunge endpoint amministrativi esposti via HTTP.

Per passare dalla vecchia istanza `hhe-import-test` al nome definitivo, seguire
[la procedura dedicata](DOCKER_PROJECT_MIGRATION.md): occorre trasferire i dati,
non soltanto cambiare il parametro `-p`.

## Cosa viene trasferito

- Tutte le tabelle PostgreSQL, sequenze e collegamenti: sistemi, produttori,
  categorie, configurazioni, specifiche, prezzi, mercati, fonti e verifiche.
- Originali delle importazioni, abbinamenti, decisioni sui conflitti,
  riconciliazioni, svuotamenti e stato delle ricerche Commons/1000bit.
- Tutti i file del volume `image_uploads`, compresi quelli conservati dopo
  cancellazioni di schede. Le fotografie Commons e gli altri URL esterni
  rimangono collegamenti con attribuzioni/licenze: il backup non scarica file remoti.

Non vengono trasferiti codice, immagini Docker, `.env`, chiavi OpenAI,
preferenze tema del browser o modifiche non salvate nelle pagine. Il formato
non e l'export CSV/JSON del catalogo e non passa dall'ETL: conserva ID e audit.
L'archivio non e cifrato; custodiscilo come il database originale. Le cartelle
`backups/` e i file `*.hhe-backup.tar.gz` sono esclusi da Git.

## Primo PC: esportazione

Apri PowerShell nella cartella del repository e aggiorna il branch stabile `main`:

```powershell
git switch main
git pull --ff-only
docker compose ls -a
docker compose -p hardware-history-explorer ps -a
```

Usa **il nome progetto che contiene il tuo archivio**. Nei comandi qui sotto e
`hardware-history-explorer`; non confonderlo con `hhe-import-test` se hai
entrambe le istanze. I servizi devono essere gia creati e il database avviato.
Se occorre: `docker compose -p hardware-history-explorer up --build -d --wait`.
Metti in pausa le ricerche automatiche e chiudi le schede di amministrazione
che potrebbero continuare a inviare richieste.

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\tools\Transfer-HheArchive.ps1 -Mode Export -ProjectName hardware-history-explorer
```

Il comando stampa il percorso del file, per esempio:
`backups\hhe-hardware-history-explorer-20261209-130000.hhe-backup.tar.gz`.
Puoi scegliere nome e destinazione (la cartella deve esistere):

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\tools\Transfer-HheArchive.ps1 -Mode Export -ProjectName hardware-history-explorer -ArchivePath "E:\Trasferimenti\archivio.hhe-backup.tar.gz"
```

Il nome di un backup esistente non viene sovrascritto. Durante la copia API
e frontend vengono fermati brevemente; il database resta acceso. Alla fine,
anche in caso di normale errore, ripartono solo i servizi che erano gia accesi.
Il dump binario viene scritto nel container e copiato come file: evita la
corruzione delle redirezioni binarie di Windows PowerShell 5.1.
`-ExecutionPolicy Bypass` vale per questo processo, senza cambiare la policy
di sistema. In PowerShell 7 puoi invocare direttamente lo script con `&`.

## Secondo PC: ripristino

1. Copia il file tramite USB, rete locale o altro canale di tua scelta.
2. Installa Docker Desktop e porta il repository **alla stessa revisione Git**
   del primo PC: `git rev-parse HEAD` deve coincidere. Su un nuovo clone:

   ```powershell
   git fetch origin
   git switch --track origin/main
   ```

   Se il branch esiste gia: `git switch main` e
   `git pull --ff-only`. Configura separatamente `.env` se usi l'assistente AI.
3. Dalla cartella del repository:

   ```powershell
   docker compose -p hardware-history-explorer up --build -d --wait
   powershell -NoProfile -ExecutionPolicy Bypass -File .\tools\Transfer-HheArchive.ps1 -Mode Restore -ProjectName hardware-history-explorer -ArchivePath "E:\Trasferimenti\archivio.hhe-backup.tar.gz" -ConfirmRestore
   ```

4. Attendi la conclusione e apri **http://localhost:8080**; se era gia aperto,
   ricarica completamente la pagina. Controlla una scheda con prezzo/fonti e
   una foto caricata. Le code vengono conservate con le pause e le scadenze
   originali; un'operazione interrotta puo attendere la scadenza della vecchia
   prenotazione (fino a 90 secondi per Commons o 180 per 1000bit).

**`-ConfirmRestore` autorizza la sostituzione completa del database e delle
fotografie del progetto indicato. Non effettua un'unione.** Prima salva sempre
un backup automatico dell'archivio di destinazione in
`backups\prima-del-ripristino-…hhe-backup.tar.gz`. Il progetto Docker sul secondo
PC puo avere un nome diverso: indica il suo nome, senza cambiare quello nella
copia esportata. Il primo PC non viene modificato dal ripristino sul secondo.

Lavora su un PC alla volta: prima di tornare all'altro ripeti esportazione e
ripristino nella direzione opposta. Due archivi modificati indipendentemente
non vengono riconciliati automaticamente. Non usare `docker compose down -v`.

## Secondo computer: MacBook Intel i5 con macOS Sonoma

Il backup creato su Windows puo essere ripristinato sul Mac senza conversioni:
contiene un dump logico PostgreSQL e file fotografici, non una copia fisica del
volume PostgreSQL o delle immagini Docker. Queste ultime vengono ricompilate
dal progetto sul Mac. La procedura qui riguarda esclusivamente **Mac Intel**.

Installa e avvia **Docker Desktop per Mac con processore Intel**. Per PowerShell
7, usa preferibilmente il pacchetto Microsoft stabile **`osx-x64.pkg`**, disponibile
nella [guida ufficiale per macOS](https://learn.microsoft.com/powershell/scripting/install/install-powershell-on-macos).
Apri il pacchetto con un doppio clic e segui l'installazione, poi riapri il
Terminale e verifica:

```bash
pwsh --version
```

In alternativa, Homebrew offre adesso una **formula**, non il precedente cask:

```bash
brew update
brew install powershell
pwsh --version
```

Il vecchio `brew install --cask powershell` non e piu valido. Il suggerimento
`powershell@preview` riguarda una versione di anteprima e non serve per questa
procedura. Anche il vecchio tap `powershell/tap` e deprecato: non occorre
aggiungerlo. La formula Homebrew compila dai sorgenti; il pacchetto Microsoft
evita questo passaggio, utile sul Mac Intel.

Indicazioni controllate il 17 novembre 2026 sulla
[documentazione del progetto PowerShell](https://github.com/PowerShell/homebrew-tap#recommended-installation)
e sulle istruzioni Microsoft. L'elenco attuale Microsoft dei sistemi supportati
non comprende piu **macOS Sonoma 14**: la disponibilita del pacchetto x64 non
certifica la compatibilita con Sonoma. Non e stata eseguita una prova nativa
su questo sistema nell'ambiente cloud.

Non occorre cambiare la shell predefinita del Mac: `pwsh -File` esegue lo script
direttamente dal normale Terminale (zsh). `-ExecutionPolicy Bypass` serve solo
nei comandi Windows e non e necessario qui.

Apri il Terminale nella cartella del repository sul Mac e aggiorna il branch:

```bash
git fetch origin
git switch main
git pull --ff-only
git rev-parse HEAD
```

Se il branch non esiste ancora sul Mac, al posto di `git switch` usa
`git switch --track origin/main`.
La revisione deve essere la stessa usata per **creare** il backup su Windows.
Se il backup e precedente a un aggiornamento, il controllo di versione lo
segnala: puoi aggiornare Windows e creare un nuovo backup oppure usare sul Mac
la revisione di origine. Non serve aggirare il controllo per passare da un
sistema operativo all'altro.

Copia il file da Windows nella cartella `backups/` del repository sul Mac
(creala se necessario con `mkdir -p backups`). Puoi usare una chiavetta, una
condivisione di rete o un altro trasferimento di file. Dalla cartella del progetto:

```bash
docker compose -p hardware-history-explorer up --build -d --wait
pwsh -NoProfile -File ./tools/Transfer-HheArchive.ps1 -Mode Restore -ProjectName hardware-history-explorer -ArchivePath "./backups/NOME-FILE.hhe-backup.tar.gz" -ConfirmRestore
```

Sostituisci `NOME-FILE` con il nome reale. Il ripristino conserva una copia
automatica dell'archivio precedente del Mac e poi lo sostituisce con quello
esportato da Windows. Apri **http://localhost:8080** al termine. Configura
separatamente `.env` sul Mac se vuoi usare l'assistente AI.

Per tornare a lavorare su Windows, prima esporta dal Mac:

```bash
pwsh -NoProfile -File ./tools/Transfer-HheArchive.ps1 -Mode Export -ProjectName hardware-history-explorer
```

Copia il nuovo file da `backups/` a Windows e usa il comando di ripristino
Windows descritto sopra. Indica sempre il progetto Compose con il tuo archivio
locale se sul Mac usavi gia un nome diverso da `hardware-history-explorer`.

La prova completa disponibile e stata eseguita su Linux Intel/x86-64 con
PowerShell 7 e Docker; l'esecuzione nativa su macOS Sonoma non e stata verificata
in questo ambiente. Non e stata svolta alcuna verifica Apple Silicon.

## Controlli e gestione degli errori

L'archivio contiene un manifest con data UTC, progetto di origine, revisione
Git, versione principale PostgreSQL, dimensione e SHA-256 di ciascun file.
Prima di fermare i servizi, il ripristino verifica tutti gli hash e rifiuta
percorsi arbitrari, link, file mancanti/duplicati e nomi non portabili.
Gli hash rilevano danni accidentali, **non autenticano l'autore**: ripristina
soltanto backup prodotti da te. Un dump PostgreSQL e un file amministrativo.

Il database viene prima caricato interamente in un database temporaneo con
`pg_restore --single-transaction --exit-on-error`. In caso di errore del dump
il database e le fotografie di destinazione restano intatti. Dopo la copia
delle fotografie, due rinominazioni in un'unica transazione attivano il nuovo
database; il precedente viene eliminato solo dopo il riavvio dei servizi.
I normali errori durante il cambio dei file ripristinano le fotografie precedenti.

Serve spazio per l'archivio, l'estrazione, il backup di sicurezza, una seconda
copia delle foto e il database temporaneo. Il comando non elimina volumi Docker.
La cartella fotografie deve contenere file semplici, come quelli generati da
HHE: directory annidate e link vengono rifiutati, senza ignorarli in silenzio.

PostgreSQL deve avere la stessa versione principale (attualmente **16**).
La revisione Git deve coincidere e non devono esserci modifiche locali ai file
tracciati. Se hai valutato esplicitamente la compatibilita di due revisioni o
usi copie senza Git, `-AllowVersionMismatch` aggira solo il controllo del codice,
mai quello di PostgreSQL o gli hash.

In caso di interruzione del PC/Docker durante il ripristino, conserva il file
originale e il backup `prima-del-ripristino-…`: avvia solo il database, poi
riesegui il ripristino dal backup desiderato. Se lo script segnala file di
recupero `.hhe-restore-*` nel volume, non cancellarli: contengono le vecchie
foto e occorre recuperarle prima di riprovare. Un database
`hhe_previous_…` viene conservato se il riavvio fallisce; il database nuovo e
gia attivo e il backup precedente e disponibile. Controlla:

```powershell
docker compose -p hardware-history-explorer ps -a
docker compose -p hardware-history-explorer logs --tail 100 api web
```

Non eseguire contemporaneamente due trasferimenti o altre istanze che scrivono
sugli stessi volumi. Questa procedura copre l'installazione Compose locale del
repository; un'installazione SQLite senza Docker richiede una copia separata.

## Override Compose e verifiche automatiche

Gli script usano esplicitamente `docker-compose.yml` del repository. Con
override personali apri PowerShell ed esegui lo script direttamente per
passare un array (mantieni gli stessi file usati per avviare il progetto):

```powershell
& .\tools\Transfer-HheArchive.ps1 -Mode Export -ProjectName hardware-history-explorer -ComposeFile @('docker-compose.yml', 'docker-compose.local.yml')
```

Test offline del contenitore di backup, senza Docker o database:

```bash
python -m unittest discover -s tools/tests -v
```

Prova completa su **due progetti Docker nuovi e temporanei**, con immagini
gia compilate tramite `docker compose build` e PowerShell 7 disponibile:

```bash
python tools/tests/transfer_roundtrip.py
```

La prova confronta tutte le righe e sequenze del database, originali ETL,
prezzi/fonti/asserzioni pending, code in pausa e foto WebP servite da FastAPI;
verifica il recupero dal backup automatico e il rifiuto di un dump danneggiato.
Elimina esclusivamente i due progetti temporanei generati dalla prova.

Verifica locale del 15 novembre 2026: **8 test offline superati**, parsing
PowerShell riuscito e prova completa riuscita con **PowerShell 7.4.13 e
PostgreSQL 16 su Docker Linux**. Verificato anche che un archivio svuotato
rimanga vuoto dopo il riavvio, senza ricreare i sistemi dimostrativi.
L'esecuzione nativa su Windows PowerShell 5.1 non e stata possibile in questo
ambiente Linux; il workflow include un controllo sintattico dedicato su
`windows-latest`. La verifica CI remota va confermata su GitHub.
