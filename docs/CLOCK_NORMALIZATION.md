# Un clock CPU per configurazione

La selezione delle frequenze è una rettifica delle tabelle SQL principali,
non un filtro del frontend. Il campo CPU · Frequenza diventa un numero in MHz:
le alternative regionali, le grafie arrotondate e le righe duplicate vengono
tolte dalle specifiche attive e conservate nell'audit con i dati originali.

## Database locale

Aggiornare il branch `feat/historical-data-import`, conservando un backup con
lo strumento di trasferimento già previsto dal progetto. Dalla cartella HHE:

```bash
git pull --ff-only
docker compose -p hhe-import-test up -d --build --wait --wait-timeout 900 api web

# Anteprima senza scritture
docker compose -p hhe-import-test exec api python -m app.clock_cleanup

# Rettifica effettiva del database
docker compose -p hhe-import-test exec api python -m app.clock_cleanup --apply
```

Usare il nome Compose del proprio archivio se diverso. Non serve reimportare
né svuotare il database. Si può salvare il rapporto completo:

```bash
docker compose -p hhe-import-test exec api python -m app.clock_cleanup --report /tmp/clock-report.json
docker compose -p hhe-import-test cp api:/tmp/clock-report.json ./clock-report.json
```

`examined` conta i campi CPU esaminati; `changed` i gruppi rettificati;
`computers` i computer interessati; `removed` le righe duplicate/alternative
ritirate; `unresolved` i gruppi senza una quantità/unità interpretabile.
Questi ultimi restano integralmente intatti, senza inventare MHz o cancellare
un testo solo perché un'altra riga contiene un numero. I conteggi sul proprio
archivio possono differire dalla copia cloud.

La prima applicazione attiva la stessa normalizzazione fisica per le scritture
successive, dopo la pulizia dei modelli CPU e prima della manutenzione del
catalogo. L'anteprima non attiva alcuna manutenzione. Modificare direttamente
il valore numerico sopravvissuto resta possibile: la precedente scelta viene
riutilizzata solo quando il valore non è stato modificato.

## Scelta del valore

- Si rispettano i dati verificati manualmente e le scelte precedenti ancora
  corrispondenti al valore corrente.
- Le regole documentate per il modello prevalgono sulla preferenza regionale:
  il C64G censito è PAL, mentre CPC464 ha clock nominale 4 MHz.
- Quando il modello indica esplicitamente un mercato, lo si privilegia;
  altrimenti si preferiscono i candidati USA/NTSC, inclusi quelli a 60 Hz,
  poi quelli documentati per il Giappone. Il paese del produttore non viene
  assunto come prova del mercato originale del modello.
- L'associazione valore/fonte usa anche le quantità originali delle
  importazioni: una fonte NTSC collegata a una riga accorpata non rende NTSC
  tutti i numeri della riga. I riferimenti PAL esclusivi restano nell'audit,
  senza venire presentati come supporto del clock NTSC scelto.
- Se due grafie descrivono lo stesso clock arrotondato, si mantiene la
  precisione già disponibile. Per i casi senza mercato documentato si conserva
  il clock principale scalare oppure il primo valore documentato disponibile.
  Questa è una scelta editoriale per confrontare il catalogo, non una nuova
  attestazione della configurazione di base o del primo lancio.

Processori fisicamente distinti e configurazioni sostanziali rimangono separati,
con un clock per processore/configurazione. Non si confondono CPU principale,
CPU secondaria, frequenza del circuito esterno e aggiornamento video.

Gli originali sono archiviati in `catalog_reconciliations`, entità
`clock_cleanup`, comprese fonti, evidenze, verifiche e puntatori precedenti delle
asserzioni d'importazione. Le asserzioni relative a righe ritirate vengono
ricollegate al campo sopravvissuto senza cambiare i valori originali della
ricerca. I vecchi identificativi seguono i redirect già utilizzati dagli
importatori. Non si creano nuove tabelle né si elimina un computer.

## Verifica sulla copia PostgreSQL — 7 dicembre 2026

Su 1.159 computer, dopo la normalizzazione dei nomi CPU:

- 1.206 campi frequenza CPU esaminati;
- 152 gruppi normalizzati in 150 sistemi;
- 45 righe alternative ritirate, nessun gruppo irrisolto;
- 116 puntatori di asserzioni storiche aggiornati conservando i valori originali;
- computer, configurazioni, RAM, immagini, prezzi, descrizioni, clock esterni
  e aggiornamenti video invariati;
- seconda applicazione: tutte le tabelle identiche.

Il confronto reale ora usa tutti e cinque i sistemi dell'esempio:

| Sistema | Clock in archivio |
| --- | ---: |
| Amstrad PPC640 | 8 MHz |
| BBC Micro Model B | 2 MHz |
| Amstrad CPC464 | 4 MHz |
| Commodore 64 | 1,022727 MHz |
| VIC-20 | 1,022727 MHz |

La frase del confronto nomina esplicitamente entrambi gli estremi, i rispettivi
clock, il rapporto e la differenza. Con tutti e cinque i sistemi, gli estremi
sono PPC640 e C64/VIC-20; nel confronto a due PPC640/BBC sono 8 e 2 MHz.
La frequenza resta distinta dalle prestazioni tra architetture diverse.

Il database del Mac non è direttamente accessibile dal cloud: i comandi
precedenti applicano la rettifica sul suo archivio locale.

[Elenco completo delle scelte](datasets/clocks-2026-12/changes.csv) ·
[Verifica SQL e confronto reale](datasets/clocks-2026-12/verification.json).

## Fonti ricontrollate per le scelte mirate

- [Museo del personal computer — Amstrad CPC464](https://www.museopc.it/computer.php?id=3&imgid=1),
  consultato: «Basato sul classico Z80 a 4Mhz». Fonte già collegata al computer,
  ora associata anche al clock nominale; 3,3 MHz non lo sostituisce.
- [Comunicato Sun del 29 marzo 1994](https://groups.google.com/g/comp.sys.sun.hardware/c/NfyG1WgGNzM),
  consultato nella ripubblicazione Usenet già citata dal catalogo: la
  SPARCstation 20 usa SuperSPARC da 50 MHz, i modelli superiori 60 MHz.
  [The Sun Hardware Reference](https://groups.google.com/g/comp.sys.sun.hardware/c/IsoB4t1zKG4)
  conferma 50 MHz per 20/50, /502, /51 e /514 e 60 MHz per /61 e /612.
  Sostituito il vecchio clock 20 MHz con 50 MHz per il modello di ingresso,
  senza trasformare il precedente intervallo 33–200 in una configurazione.
- [Brochure Olivetti PCS 42](https://olivrea.de/wp-content/uploads/PDF/Brochures/olivetti-Personal-Computer-PCS-42_OCR-high.pdf),
  consultata: tabella tecnica con 486SX/25 prima delle altre varianti.
- [MacDat — Philos Series](https://www.macdat.net/laptops/details.php?brand=Olivetti&model=Philos_Series),
  consultato: riga specifica Philos 33 con 386SL a 20 o 25 MHz. Si seleziona 20
  come riferimento editoriale già documentato, senza dichiararlo unico
  allestimento storico.

Le altre scelte mirate usano i dati già archiviati: TT030 32 MHz e Falcon030
16 MHz dalle rispettive schede 1000bit; FM-NEW7 2 MHz; Prodest PC 1 8 MHz anche
dalla sua voce Wikipedia; C64G PAL dalla relativa asserzione regionale.
Il comando opera interamente offline. Nessun dato viene promosso
automaticamente a verificato.

## Controlli automatici

Suite backend generale SQLite: 1.030 test passati, 4 saltati. Regressioni
catalogo/CPU/HP/confronto: 115 passati e 1 saltato su SQLite, 116 passati su
PostgreSQL. I 19 casi finali della selezione clock passano su entrambi i
motori e coprono unità, precisione, NTSC/PAL, associazione valore/fonte,
configurazioni, processori distinti, anteprima senza scritture, rollback,
redirect, importazioni successive e valori non interpretabili conservati.

Passati anche 91 test frontend, compilazione React e test browser del
confronto (2–5 sistemi, configurazioni, fonti, aggiornamenti, due temi e
320/390/768/1440 px). Configurazione Compose, build API e anteprima CPU
clock nel container riuscite; quest'ultima conferma zero ulteriori modifiche.
La build React conserva l'avviso preesistente sulla dimensione del bundle.
