# Da hhe-import-test al progetto definitivo

Il branch stabile è `main`. Docker Compose usa il nome
`hardware-history-explorer`, dichiarato nel file del progetto: dopo il passaggio
basta `docker compose up -d --build --wait --wait-timeout 900`.

Il parametro `-p` continua a funzionare per backup e recuperi della vecchia
istanza. I volumi dei due progetti sono distinti: avviare soltanto il nuovo
nome non trasferisce il database esistente. Il catalogo pubblico incluso nel
repository non contiene le cronologie private, i file originali delle
importazioni o tutte le foto rimaste nel volume locale.

## Mac Intel: procedura una tantum

Docker Desktop e PowerShell 7 (`pwsh`) devono essere già disponibili. Mettere
in pausa le ricerche automatiche e chiudere le pagine di amministrazione che
potrebbero continuare a scrivere. Eseguire i comandi dalla cartella del repository.
Attendere la riuscita di ogni blocco prima di passare al successivo.

1. Portare il codice su `main`, dopo il merge della PR:

   ```bash
   git fetch origin
   git switch main
   git pull --ff-only
   ```

2. Creare un **backup completo** dell'istanza attuale. Conservare il file sul
   Mac: non occorre inviarlo o pubblicarlo su GitHub.

   ```bash
   hhe_backup="./backups/passaggio-definitivo-$(date +%Y%m%d-%H%M%S).hhe-backup.tar.gz"
   pwsh -NoProfile -File ./tools/Transfer-HheArchive.ps1 -Mode Export -ProjectName hhe-import-test -ArchivePath "$hhe_backup"
   ```

   Proseguire solo dopo il messaggio `Backup salvato`. Il backup viene creato
   alla revisione `main` già scaricata: il ripristino successivo può così
   verificare che la versione Git coincida, senza forzare il controllo.

3. Fermare il vecchio progetto per liberare le porte, costruire le immagini
   definitive e preparare i container. In questa fase si avvia solo PostgreSQL;
   API e web restano fermi per evitare scritture sul database di destinazione.

   ```bash
   docker compose -p hhe-import-test stop
   docker compose -p hardware-history-explorer build api web
   docker compose -p hardware-history-explorer stop api web
   docker compose -p hardware-history-explorer up -d --wait --wait-timeout 900 db
   docker compose -p hardware-history-explorer create api web
   ```

4. Trasferire il backup completo nel progetto definitivo e avviarlo:

   ```bash
   pwsh -NoProfile -File ./tools/Transfer-HheArchive.ps1 -Mode Restore -ProjectName hardware-history-explorer -ArchivePath "$hhe_backup" -ConfirmRestore
   docker compose -p hardware-history-explorer up -d --wait --wait-timeout 900
   docker compose -p hardware-history-explorer ps
   ```

   `-ConfirmRestore` autorizza la sostituzione del database e delle fotografie
   **di destinazione**. Lo strumento salva prima anche l'eventuale archivio
   già presente in `hardware-history-explorer`, quindi ripristina in un database
   separato e verifica il backup prima di attivarlo. La vecchia istanza sorgente
   e i suoi volumi restano conservati.

5. Aprire <http://localhost:8080>, controllare conteggi, una scheda con foto
   locale e una modifica recente. Solo dopo la verifica si possono rimuovere
   i vecchi container, mantenendone i volumi:

   ```bash
   docker compose -p hhe-import-test down
   ```

Non aggiungere `-v`: i volumi precedenti e il backup completo restano disponibili
per il recupero. Non occorre rieseguire importazioni o correzioni del catalogo.
Da questo momento usare il progetto definitivo anche per backup ed export.

## Se il passaggio si interrompe

### Metadati Finder `.DS_Store`

I `.DS_Store` sono esclusi da Git e dai contesti Docker a qualsiasi profondità.
Le vecchie copie tracciate sono state rimosse dall'indice del repository;
Finder può ricrearle sul Mac senza far risultare modificato il codice.
Per aggiornare una copia precedente, in cui questi file risultano modificati:

```bash
git restore --source=HEAD --staged --worktree -- ':(glob)**/.DS_Store'
git pull --ff-only
```

Il primo comando ripristina soltanto i metadati Finder già tracciati, permettendo
il pull che li elimina dal repository. Non ripristina codice, database o
fotografie. Finder può ricreare i propri metadati, che da questo aggiornamento
saranno ignorati. Il controllo dello script continua a proteggere le vere
modifiche al codice. Dopo il pull ripetere il passaggio. Se la copia è già
aggiornata e non traccia più `.DS_Store`, il primo comando non è necessario.

### Riprendere la vecchia istanza

Fermare prima la nuova istanza per liberare le porte, poi riprendere la vecchia:

```bash
docker compose -p hardware-history-explorer stop
docker compose -p hhe-import-test up -d --wait --wait-timeout 900
```

La copia sorgente non viene sovrascritta durante il trasferimento. Non modificare
contemporaneamente entrambi gli archivi: scegliere quale istanza usare e mantenere
il backup. I dettagli sul recupero del database di destinazione sono nella
[guida al trasferimento](BACKUP_TRANSFER.md).
