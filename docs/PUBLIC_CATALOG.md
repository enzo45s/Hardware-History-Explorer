# Catalogo pubblico da un database locale

HHE può distribuire su GitHub un'istantanea del catalogo già compilato. Al
primo avvio l'API la installa nelle tabelle PostgreSQL esistenti, con gli stessi
identificativi e collegamenti. Non serve rieseguire le ricerche o i popolamenti
storici. La versione corrente include il pacchetto
`catalog-20261211-olympia-lawrie-v3`: **1.108 sistemi, 163 produttori,
10.359 specifiche, 1.131 commercializzazioni e 7.604 fonti**. Include 5 fotografie
locali, il logo LTM locale e 910 fotografie esterne. È derivato dall’ultimo export del Mac, con cinque nuove
schede Mattel/Xerox, il campo CPU · Architettura, Olympia BOSS e
l’arricchimento del Lawrie LTM Portable e del produttore. Conserva le scelte personali,
l’accorpamento HP 9000 e i 14 crediti fotografici incompleti già presenti.

La [revisione corrente](datasets/olympia-lawrie-2026-12-11/README.md)
documenta fonti, limiti e aggiornamento del database esistente. La
[revisione delle architetture](datasets/catalog-architecture-2026-12-09/README.md)
conserva i criteri delle classificazioni CPU.
La [sincronizzazione del Mac](datasets/owner-catalog-2026-12-09/README.md)
rimane la base autoritativa; nessun vecchio popolamento viene riapplicato.
Un aggiornamento del codice non sovrascrive i database già popolati.
La distribuzione stabile usa `main` e il progetto Docker
`hardware-history-explorer`. Per migrare l'istanza `hhe-import-test`, seguire
[il trasferimento completo](DOCKER_PROJECT_MIGRATION.md).

Il pacchetto di base è stato verificato su PostgreSQL con controllo di tutti i
record e delle 1.102 schede API, delle 5 immagini locali e di due avvii
consecutivi. L'aggiornamento Spectrum aggiunge un sistema e completa due schede,
con controllo dei dati non coinvolti e della ripetizione senza duplicati.
La revisione fotografica IBM aggiunge 8 associazioni e rimuove 3 immagini
automatiche di modelli diversi, senza modificare hardware, prezzi o date.
La scheda RS/6000 568 sostituisce il C10 con una configurazione 7013-530
documentata: 18 specifiche, data, prezzo USA e foto Commons del telaio.
La revisione Digital completa il PDP-11, aggiunge AlphaStation 200, rettifica
tre date Alpha e aggiunge otto associazioni fotografiche, rimuovendo un ritratto
automatico estraneo al GIGI. Cinque foto restano da reperire.
La revisione HP/Mac aggiunge sei modelli, 84 specifiche e cinque immagini.
La ricerca precedente ha recuperato 24 crediti fotografici, descritti nella
[revisione HP/Mac](datasets/hp-mac-credits-2026-12/README.md). Il successivo
export del Mac è autoritativo e conserva anche le nuove scelte fotografiche;
non vengono riapplicate le correzioni precedenti. Il
[resoconto corrente](public-catalog-verification-2026-12-11.json) include le
immagini con crediti incompleti e le condizioni delle rispettive fonti.
I testi di licenza e gli avvisi di copyright recuperati dai metadati storici
si trovano in [backend/licenses/catalog](../backend/licenses/catalog/README.md)
e sono inclusi nell'immagine Docker, senza ripristinare i vecchi popolamenti.

## Esportazione dal Mac

Avviare Docker Desktop e aprire il terminale nella cartella del repository,
sullo stesso branch aggiornato del progetto:

```bash
git pull --ff-only
docker compose -p hardware-history-explorer up -d --build --wait --wait-timeout 900
pwsh -NoProfile -File ./tools/Export-HheCatalog.ps1 -ProjectName hardware-history-explorer
```

Usare il nome Compose dell'istanza contenente i dati: `docker compose ls -a`
elenca le istanze. Non creare un nuovo progetto per l'esportazione. Il Mac
Intel usa gli stessi comandi; serve PowerShell 7 (`pwsh`), già installato.
Non occorrono Python o PostgreSQL installati sul computer.

Il comando stampa il percorso di un file come:

```text
exports/catalog-20261207-180000-a1b2c3d4.hhe-catalog.zip
```

Per il lavoro in questa chat, allegare **quel file ZIP**. La cartella omonima
contiene il pacchetto non compresso per l'ispezione. Questi candidati sono
esclusi da Git, così non vengono pubblicati accidentalmente. È possibile
scegliere un'altra cartella con `-OutputDirectory /percorso/cartella` e file
Compose alternativi con `-ComposeFile` (array PowerShell).

L'esportazione acquisisce il blocco del catalogo e una transazione coerente
PostgreSQL `REPEATABLE READ`. Le modifiche concorrenti possono attendere il
completamento dell'esportazione; i dati di origine non vengono modificati.
Non vengono avviati ricerche, migrazioni o popolamenti dal comando. L'API
deve essere stata ricostruita alla versione corrente e il database deve essere
avviato. Gli errori lasciano intatto il database e i pacchetti precedenti.

Su Windows si può usare lo stesso strumento con Windows PowerShell 5.1:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\tools\Export-HheCatalog.ps1 -ProjectName hardware-history-explorer
```

## Contenuto

Il formato `hhe-public-catalog-v1` usa un elenco esplicito di tabelle e campi:

- Produttori e relativi profili, categorie, mercati, computer, configurazioni,
  specifiche, uscite commerciali e prezzi, vendite, recensioni, fatti e fonti.
- Associazioni alle fonti, stati di verifica già presenti e alias necessari a
  interpretare le varianti pubbliche. Nessun dato viene promosso a verificato.
- Attribuzioni delle descrizioni, autori, licenze e URL delle immagini;
  dichiarazioni di licenza esplicite delle fonti. Le condizioni dei materiali
  di terzi restano quelle delle rispettive fonti, senza assegnare una licenza
  unica al pacchetto.
- Fotografie e miniature locali effettivamente referenziate. Le immagini
  esterne e i loghi remoti conservano i loro URL: non vengono scaricati né
  diventano disponibili offline automaticamente.
- Politiche del catalogo già applicate (consolidamento fisico, CPU, clock),
  conservate come marcatori minimi per il funzionamento dell'applicazione.

Non sono inclusi file Excel/HTML/JSON originali delle importazioni, righe e
code di importazione, errori, cronologie, audit storici completi, note private
delle associazioni, fotografie non usate, `.env`, password e chiavi API.
I testi pubblici delle schede e delle fonti sono inclusi: controllarli prima
del rilascio. L'esportatore segnala le immagini con crediti incompleti senza
inventarli. Gli URL contenenti credenziali o parametri riservati noti vengono
rifiutati. Non è un sistema di anonimizzazione di testi liberi.

Per spostare l'intero archivio personale fra i propri computer, usare invece
[Transfer-HheArchive.ps1](BACKUP_TRANSFER.md): il pacchetto pubblico non
contiene lo storico necessario a ripristinare il proprio ambiente di lavoro.

## Integrazione e rilascio

Per un aggiornamento successivo, dopo la verifica del candidato locale,
estrarre **soltanto** i contenuti della
cartella ZIP `catalog/` in `backend/catalog/`, conservando il README esistente:

```text
backend/catalog/
  README.md
  manifest.json
  catalog.json.gz
  media/                   # solo se sono presenti immagini locali
```

`manifest.json` riporta versione, data, firma dello schema, conteggi, dimensioni,
hash SHA-256 e licenze. `catalog.json.gz` contiene i dati normalizzati; la
cartella `media/` contiene i file locali. Non inserire dump PostgreSQL o backup
personali. Verificare che i conteggi corrispondano al database locale atteso e
che attribuzioni e condizioni di riutilizzo siano conservate.

Commit e pull request devono includere i dati soltanto dopo questa verifica.
L'esportatore non esegue commit, push o pubblicazioni. Per aggiornare un
pacchetto già distribuito, sostituire i suoi file e rimuovere dalla cartella
del pacchetto gli allegati obsoleti dichiarati nel vecchio manifest: il
caricatore rifiuta file aggiuntivi non dichiarati. Questo non cancella le foto
nei volumi dei database esistenti. Se il pacchetto supera i limiti GitHub,
usare un asset di release e predisporne il download esplicito anziché
commettere file troppo grandi. L'attuale caricatore legge il pacchetto locale;
non scarica automaticamente asset da GitHub.

Il Dockerfile copia `backend/catalog/` nell'immagine API. Con il pacchetto
presente, una nuova installazione richiede solo il normale `docker compose up`
e mostra subito il catalogo. L'assistente AI richiede comunque la chiave e la
quota personali del nuovo utilizzatore.

## Comportamento e controlli

Il caricatore opera dopo le migrazioni e prima della manutenzione del catalogo:

1. Se non c'è un manifest o `HHE_CATALOG_AUTOLOAD=0`, non importa nulla.
2. Se esistono dati del catalogo, importazioni, un precedente caricamento o uno
   svuotamento esplicito, non sovrascrive né ripopola l'archivio. Anche un
   pacchetto più recente non aggiorna un database esistente.
3. Su un archivio nuovo valida formato, schema, conteggi, hash, tipi, percorsi,
   URL e immagini. Sono ammessi al massimo 64 MiB di JSON decompresso,
   10 MiB per foto, 20.000 file e 512 MiB complessivi nel pacchetto.
4. Inserisce dati e legami in un'unica transazione e aggiorna le sequenze
   PostgreSQL. Non sovrascrive fotografie locali diverse. In caso di errore
   annulla gli inserimenti e rimuove soltanto i file appena creati.
5. Registra la release installata e le attribuzioni necessarie; i successivi
   avvii non rieseguono l'importazione.

Un pacchetto corrotto impedisce l'avvio di un nuovo archivio con un errore
esplicito nei log. Un archivio esistente viene riconosciuto prima di leggere
il pacchetto, per conservare la sua disponibilità anche in quel caso.

I test automatici in `backend/tests/test_catalog_bundle.py` controllano
esportazione senza modifiche, esclusione dei dati operativi privati,
fotografie e crediti, ripubblicazione delle licenze, installazione e sequenze,
idempotenza, archivio svuotato e rollback su pacchetti non validi. I dati
dimostrativi dei test non vengono inclusi nell'immagine di produzione.
