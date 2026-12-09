# Distribuzione senza strumenti di popolamento storici

La distribuzione corrente contiene l'applicazione e gli importatori operativi.
Le ricerche e le raccolte usate per costruire il catalogo non vengono più
distribuite come programmi da rieseguire. Il database popolato e il volume
delle fotografie sono trasferibili con lo strumento di backup esistente.

## Cosa è stato ritirato

- Comandi specifici per HP, DEC, IBM PS, Sun, Sakhr, General Processor,
  microcomputer, ampliamenti/completamenti del catalogo e ricerche fotografiche.
- Pacchetti JSON di popolamento, raccolte produttori/loghi e completamento
  da pacchetto, esempi bulk MAME, vecchi pacchetti RAM e Olivetti.
- Generatori una tantum dei pacchetti, vecchie CLI di importazione e correzione.
- Il seed dimostrativo dall'applicazione: un database nuovo parte vuoto.
- Endpoint di completamento da pacchetto e relativo pulsante produttori.
  Il resoconto dei produttori rimane disponibile e legge il database attuale.

I test dedicati esclusivamente ai pacchetti ritirati sono stati rimossi.
Restano i test delle funzioni operative: importazioni generiche, verifica delle
fonti, normalizzazioni, editor, confronto, immagini e trasferimento. Le fixture
dimostrative sono sotto `backend/tests` e vengono caricate esplicitamente solo
nei test/CI; Docker le esclude anche dal contesto di build.

## Cosa rimane operativo

| Funzione | Implementazione corrente |
| --- | --- |
| Normalizzazione dei nomi CPU | `app/cpu_normalization.py`, servizio interno |
| Un clock per CPU/configurazione | `app/clock_normalization.py`, servizio interno |
| Unità e validazione RAM | vocabolario, moduli di misura e `importing/ram_validation.py` |
| Catalogo, prezzi, identità e varianti | manutenzione incrementale già condivisa da API, editor e importatori |
| Importazioni dell'utente | CSV/JSON, Excel prezzi, descrizioni JSON, 1000bit e altre fonti supportate |
| Fotografie | caricamento e ricerca Commons, compresa la coda automatica |
| Produttori | CRUD, profili pubblici, loghi/fonti e `GET /api/admin/manufacturers/report` |
| Migrazioni | schema, compatibilità e audit, senza ricreare computer dimostrativi |
| Backup e ripristino | `tools/Transfer-HheArchive.ps1` e motore di trasferimento |
| Aggiornamento cambi storici | strumento dedicato e dati offline del confronto |

I tre piccoli file sotto `backend/app/data` sono riferimenti usati durante il
normale funzionamento: regole dei clock, evidenze cronologiche e attribuzioni
delle descrizioni. Non sono programmi o raccolte da reimportare; toglierli
farebbe perdere controlli o attribuzioni del catalogo.

I nomi storici `cpu_cleanup`, `clock_cleanup` e quelli dei popolamenti rimangono
negli eventi SQL già registrati. Sono identificativi dell'audit, non dipendenze
da moduli Python rimossi. Non si eliminano fonti, licenze, verifiche, originali
o tabelle della ricerca come parte della pulizia del codice.

## Aggiornamento di un archivio esistente

```bash
git pull --ff-only
docker compose -p hhe-import-test up -d --build --wait --wait-timeout 900
```

Usare il proprio nome progetto Compose se diverso. Non è necessario ripristinare
un backup sopra il database corrente né rieseguire importazioni storiche.

Se un archivio già consolidato viene ripristinato da una versione precedente
alle ultime correzioni CPU/clock, l'avvio completa automaticamente quelle
normalizzazioni già previste. Questo evita di lasciare una correzione in sospeso
dopo il ritiro delle CLI. I vecchi popolamenti HP/IBM/produttori non vengono
riapplicati. Gli archivi già aggiornati mantengono dati e scelte esistenti.

## Recuperare gli strumenti originali

La revisione precedente alla pulizia è
[`fc7b9f8`](https://github.com/enzo45s/Hardware-History-Explorer/tree/fc7b9f8).
Le pagine che descrivono ricerche storiche sono contrassegnate come tali e
i collegamenti ai file ritirati puntano a questa revisione.

Per consultare un programma senza cambiare il branch corrente:

```bash
git show fc7b9f8:backend/app/importing/hp_catalog.py
```

Per lavorare su una copia completa della vecchia versione:

```bash
git worktree add ../HHE-strumenti-storici fc7b9f8
```

Il recupero del codice non applica alcuna modifica al database. La distribuzione
corrente e la copia storica vanno tenute separate.

## Verifiche sulla distribuzione

Il confronto SQL sulla copia con 1.159 sistemi e 190 produttori conferma che
dati storici, prezzi, fotografie, specifiche, fonti e attribuzioni non cambiano.
All'avvio cambia soltanto la registrazione della versione delle regole; un
secondo avvio non modifica più alcuna tabella.

Verificato anche il ripristino di una copia precedente alle correzioni CPU e
clock: l'avvio senza CLI produce gli stessi dati principali e associazioni
alle fonti della copia già rettificata. Nessun sistema viene aggiunto o perso.

Le fonti dell'applicazione passano da circa 15,4 MB a 0,51 MB, escluse le
dipendenze. Sono stati ritirati 69 file obsoleti per circa 25,8 MB complessivi;
alcuni servizi e riferimenti sono stati rinominati anziché rimossi.

Controlli: suite completa SQLite e PostgreSQL, regressioni delle normalizzazioni
e dell'aggiornamento, 91 test frontend, build React, test browser produttori e
confronto, strumenti di backup, configurazione e immagini Docker. Il test
sull'immagine API verifica l'assenza dei moduli ritirati e delle fixture e
l'avvio con un database vuoto.
