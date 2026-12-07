> **Documentazione storica.** I programmi e i pacchetti di popolamento citati sono stati ritirati. Le istruzioni CLI di questa pagina non si applicano alla distribuzione corrente; usare Amministrazione per importare nuovi file. Originali recuperabili dalla revisione Git `fc7b9f8`.

# Sakhr: foto, memoria e caratteristiche per tutte le schede esistenti

Supplemento compilato il **3 dicembre 2026** per i **10 Sakhr già presenti** nel
catalogo verificato. Le otto pagine dei modelli sono state consultate il
25 novembre; immagini e cronologie dei file sono state controllate il 3 dicembre.
Punto di partenza: [categoria Sakhr/Al Alamiah di MSX Wiki](https://www.msx.org/wiki/Category:Sakhr/Al_Alamiah).

| Modello HHE | RAM | VRAM | Foto e particolarità |
|---|---:|---:|---|
| AX-150 | 64 KB | 16 KB | Foto del modello; CPU Sharp LH0080A e video Yamaha YM2220 |
| AX-170 | 64 KB | 16 KB | Foto della versione QWERTY/araba; RGB presente solo su alcuni esemplari |
| AX-200 | 64 KB | 16 KB | Foto di famiglia: esemplare AX-200M esplicitamente identificato |
| AX-200M | 64 KB | 16 KB | Foto della versione musicale; SFG-05, FM e MIDI distinti dalla dotazione della famiglia |
| AX-230 | 64 KB | 16 KB | Esemplare blu; un solo slot cartucce e programmi educativi nel firmware |
| AX-350 | 128 KB | 128 KB | Galleria specifica; il frontale AX350 non certifica da solo la revisione |
| AX-350 II | 128 KB | 128 KB | Foto della versione QWERTY/araba, floppy e firmware 2.02 |
| AX-350 II F | 128 KB | 128 KB | Foto distinta della versione AZERTY/arabo-francese |
| AX-370 | 128 KB | 128 KB | Foto del modello; MSX2 con V9958 e singolo floppy |
| AX-500 | 256 KB | 128 KB | Tastiera separata, due floppy e Sakhr Files |

Le quantità seguono la notazione KB richiesta per il catalogo. La memoria video
è un campo autonomo; non viene sommata alla RAM. Le espansioni a 256 KB descritte
per la famiglia AX-350 sono indicate come modifica hardware, non come dotazione
standard o nuova capacità principale.

## Applicazione sul computer locale

Dalla cartella del repository, sul branch aggiornato:

```bash
git pull --ff-only
docker compose -p hhe-import-test up -d --build --wait --wait-timeout 900
```

Anteprima di sola lettura:

```bash
docker compose -p hhe-import-test exec api python -m app.importing.sakhr_research
```

Applicazione:

```bash
docker compose -p hhe-import-test exec api python -m app.importing.sakhr_research --apply
```

Non serve reimportare il database o rilanciare gli altri supplementi. Il comando
non viene eseguito automaticamente all’avvio e non va sostituito dal caricamento
del JSON nel modulo generico: il CLI applica anche tutele, rettifiche e immagini.
L’operazione è transazionale e il replay non duplica dati o ripristina schede
eliminate dopo l’importazione.

## Dati e tutele

Il pacchetto contiene **130 specifiche con fonti**, **16 note**, **sei descrizioni
italiane** e **10 associazioni fotografiche**. Arricchisce CPU, chipset, RAM,
VRAM, controller video, audio, tastiera, cartucce, supporti, floppy e connessioni.
Gli originali importati restano nell’audit; specifiche e note vengono scritte
nelle tabelle principali e alimentano le schede, i confronti e l’assistente.
Le nuove asserzioni restano `pending`, senza verifica umana automatica.

- Nessun computer o produttore creato, rinominato o fuso. ID, configurazioni
  sostanziali, commercializzazioni, prezzi e foto precedenti conservati.
- Sostituiti solo testi mancanti o preimpostati; le quattro descrizioni già
  curate rimangono identiche. Le sintesi italiane riportano i fatti della fonte
  senza copiare lunghi passaggi né convertire ipotesi in certezze.
- Rettifiche esclusivamente su valori legacy esatti e non verificati: CPU
  effettiva e generatore sonoro integrato al posto delle etichette generiche.
  I valori manuali, verificati o cambiati rispetto alla vecchia asserzione
  rimangono protetti; una discordanza viene registrata come conflitto.
- Ritirate le vecchie geometrie raster `280 × 216` e `543 × 567`, che non erano
  modi grafici documentati. Il precedente valore resta nell’audit; non viene
  inventata una risoluzione sostitutiva. La corrispondenza comprende anche il
  nome del componente, non solo il valore visualizzato.
- Le frequenze CPU esistenti sono conservate: i 10,6 MHz citati per il VDP
  dell’AX-150 non vengono attribuiti al processore.
- Le foto vengono aggiunte alla galleria. Diventano copertina solo se manca
  una copertina preesistente; lo stesso URL non viene aggiunto due volte.
- Le citazioni con lo stesso URL vengono riutilizzate, conservando i crediti
  della singola fotografia. Non sono introdotte citazioni HHE o MAME.

## Fonti, condizioni e limiti

Le pagine specifiche documentano sia hardware sia localizzazione araba,
firmware, periferiche e varianti. Le mappe degli slot segnalate come ipotesi,
i dettagli con punto interrogativo e i prezzi non disponibili non vengono
trasformati in dati certi. Il periodo 1986–1993 dell’AX-230 non viene importato
come una data di lancio precisa; prezzi e date esistenti rimangono intatti.

Per l’AX-350, la fonte segnala numerosi frontali AX350 con etichette AX-350II
e considera soltanto probabile la natura di prototipo di alcuni esemplari.
Questo limite è mantenuto nella descrizione, nelle note e nella didascalia.
La foto AX-200/200M è condivisa dichiaratamente: non certifica che ogni AX-200
fosse venduto con modulo musicale. AX-350 II e II F hanno fotografie diverse.

Robots e condizioni MSX Resource Center sono stati consultati. Le fotografie
rimangono collegamenti remoti ai file originali; fotografo non documentato e
caricatori del file sono distinti. Si conservano diritti riservati, crediti e
pagina delle condizioni: **nessuna licenza libera o autorizzazione generale
alla ripubblicazione è dichiarata**. Nessun binario fotografico, ROM o PDF
viene distribuito nel repository. Uso previsto: consultazione personale locale.

I modelli AH-200, AX-100, AX-330, AX-660, AX-990 e AX-170 (TH), presenti nella
categoria ma assenti dalle 10 schede censite, non vengono aggiunti da questo
supplemento.

## Risultato verificato

Sul clone PostgreSQL da **1.154 computer**: aggiornate **10 schede**, aggiunte
**110 specifiche nuove**, corrette **20** e ritirate **10 geometrie legacy**;
saldo **+100 specifiche**. Aggiunte **10 foto**, **16 note**, **15 fonti** e
sei descrizioni. Tutti i 10 Sakhr hanno ora RAM principale e immagine.

Confrontati i record: gli altri **1.144 computer** restano identici, produttori
e commercializzazioni non cambiano, le foto precedenti sono conservate e il
replay non modifica alcuna tabella. I risultati si riferiscono al clone di
verifica; il database locale del Mac viene aggiornato solo col comando esplicito.

[Esito, quantità e controlli](verification.json).
[Inventario delle fonti e verifica delle immagini](sources-and-images.json).

Test: **40 SQLite, 40 PostgreSQL e 47 frontend** superati; build React e Docker
Compose riuscite, database/API/web sani. Chromium ha controllato copertine,
gallerie, crediti e link originali su quattro schede a 1440/390 px nei due temi.
La prova visiva usa gli stessi byte verificati separatamente via HTTP: isola il
rendering dalla rete del browser cloud e non certifica il recupero diretto
delle immagini nel browser. Avvisi preesistenti Vite sul bundle e Starlette/httpx.
