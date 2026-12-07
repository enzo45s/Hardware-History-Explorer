# Normalizzazione fisica dei modelli CPU

Il campo **CPU · Modello** conserva esclusivamente il produttore, quando
documentato, e il modello/codice del processore. La rettifica scrive nella
tabella SQL `specifications`: catalogo, editor, confronto e assistente leggono
gli stessi dati corretti. Non è un filtro sul testo visualizzato.

## Applicazione sul database locale

Dalla cartella del repository, con Docker Desktop avviato, dopo aver aggiornato
il branch `feat/historical-data-import`:

```bash
git pull --ff-only
docker compose -p hhe-import-test up -d --build --wait --wait-timeout 900 api web

# Anteprima: non scrive nel database.
docker compose -p hhe-import-test exec api python -m app.cpu_cleanup

# Rettifica in una transazione e attiva la manutenzione per le modifiche future.
docker compose -p hhe-import-test exec api python -m app.cpu_cleanup --apply
```

Usare il nome Compose del proprio archivio se diverso da `hhe-import-test`.
Conservare prima un backup con lo strumento di trasferimento già previsto dal
progetto. Non occorre reimportare il database né svuotare il catalogo.

Il risultato contiene `examined` (campi esaminati), `changed` (campi rettificati),
`computers` (schede interessate), `details` (informazioni separate) e `unresolved`
(affermazioni non interpretabili con sicurezza). `--apply` riporta anche
`added_specifications`. I conteggi dipendono dal database effettivo.
Per salvare l'elenco completo prima di applicare:

```bash
docker compose -p hhe-import-test exec api python -m app.cpu_cleanup --report /tmp/cpu-report.json
docker compose -p hhe-import-test cp api:/tmp/cpu-report.json ./cpu-report.json
```

L'anteprima non attiva alcuna manutenzione. Dopo la prima applicazione,
`catalog_store.refresh_pending` rettifica fisicamente anche i nuovi dati CPU
scritti da importazioni, editor o strumenti SQL, prima di aggiornare il catalogo.
La normale coda di invalidazione e il contatore di revisione aggiornano anche
le viste aperte. Le letture di presentazione non riscrivono i valori CPU.
Un testo futuro non riconoscibile rimane intatto ed è segnalato da una nuova
anteprima: non viene troncato per farlo sembrare normalizzato.

## Regole e conservazione delle informazioni

| Prima | CPU · Modello | Informazioni conservate separatamente |
| --- | --- | --- |
| `6510 - 1.02 NTSC, 0.985 PAL Mhz` | `MOS Technology 6510` nel C64 | Frequenze riportate: `1.02 NTSC, 0.985 PAL MHz` |
| `Motorola MC68000 / 68000` | `Motorola MC68000` | Due grafie dello stesso codice, senza informazioni aggiuntive |
| `NEC V20 / NEC V20H (8086 compatible)` | `NEC V20 / NEC V20H` | Compatibilità: `8086 compatible` |
| `Z80A integrato nel Toshiba T7937A` | `Z80A` | Integrazione: `Toshiba T7937A` |
| `Zilog Z8001 / Z8001, 8086 on optional card` | `Zilog Z8001` | Processore opzionale: `8086` |
| `Intel 8088 / Intel 8088 - 4.77` | `Intel 8088` | Annotazione: `4.77 (unità non indicata)` |
| `MIPS R5000 (big)` | `MIPS R5000` | Ordine dei byte: `big-endian` |

Il produttore del 6510 è già documentato da un'altra asserzione della **stessa
configurazione** del C64. Il completamento del nome usa esclusivamente codici
equivalenti e un produttore univoco nella medesima configurazione; le relative
fonti di supporto vengono associate senza promuoverle a verificate. Non si
deduce il produttore da un codice isolato o da un altro computer.

Le alternative reali (`Z80 / Z80A`, `NEC V30 / 8086`) restano distinte.
I suffissi identificativi, come `8086-2`, `μPD780C-1` e `HP-09825-67907`, sono
conservati. Nessun processore opzionale diventa automaticamente installato.
I valori senza unità non vengono trasformati arbitrariamente in MHz.
Un codice sospetto, per esempio `8510`, non viene corretto storicamente senza
una fonte: rimane il codice riportato.

Ogni informazione estratta conserva configurazione, ruolo e fonti dell'asserzione
originale, comprese le qualifiche come «CPU 8 bit». Le nuove associazioni sono
`pending`; evidenze e verifiche umane già esistenti non vengono alterate.
L'audit `catalog_reconciliations`, entità `cpu_cleanup`, conserva gli originali,
le associazioni alle fonti e le trasformazioni applicate. Le rivendicazioni
originali d'importazione restano consultabili. Nessuna nuova tabella o
migrazione distruttiva è necessaria.

## Verifica sulla copia del catalogo — 7 dicembre 2026

Copia PostgreSQL di **1.159 computer**, dopo il supplemento HP:

- 1.203 campi CPU · Modello esaminati, inclusi quelli con ruolo qualificato;
- 202 campi rettificati in 198 schede, 81 asserzioni accessorie separate;
- nessun campo Modello irrisolto nel censimento;
- nessuna eliminazione di specifiche o configurazioni; tutti gli ID originari
  e tutte le associazioni originali a fonti, evidenze e verifiche conservati;
- frequenze già esistenti, RAM, immagini, prezzi, descrizioni e altri dati
  invariati; nessuna nuova fonte storica inventata;
- seconda applicazione identica: nessuna tabella modificata;
- verificato il payload reale del confronto Amstrad CPC464 / PPC640 / C64 e
  il motore comparativo esistente: il C64 compare con «MOS Technology 6510;
  famiglia 6502», senza modificare il frontend.

Il confronto SQL ha rilevato modifiche esclusivamente a `specifications`,
`specification_sources`, all'audit e al contatore di revisione del catalogo.
Il database del Mac non è direttamente accessibile dall'ambiente cloud:
il comando precedente applica la stessa rettifica al proprio archivio.

Elenco completo delle rettifiche nella copia verificata:
[changes.csv](datasets/cpu-2026-12/changes.csv).
Resoconto e conteggi SQL: [verification.json](datasets/cpu-2026-12/verification.json).

I test automatici coprono identificativi, clock regionali, codici con trattini,
alternative, processori opzionali, ruoli e configurazioni, fonti verificate,
anteprima senza scritture, rollback, idempotenza e nuove scritture dopo
l'attivazione, nei due modi di memorizzazione del catalogo.

Controlli eseguiti: suite backend completa (1.012 passati, 4 saltati su SQLite),
30 casi CPU passati sia su SQLite sia su PostgreSQL, suite di regressione
catalogo/confronto/HP passata sui due motori; 90 test frontend e build React
riusciti. `docker compose config --quiet`, build dell'immagine API ed esecuzione
dell'anteprima CPU nel container riusciti. La build React segnala
il precedente avviso sulla dimensione del bundle, senza errori.
