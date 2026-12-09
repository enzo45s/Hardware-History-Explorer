# Completamento HP — 8 dicembre 2026

Controllate tutte le **26 schede HP** del catalogo `catalog-20261208-hp9000-v1`,
derivato dall'ultimo export del Mac. La nuova release è
`catalog-20261208-hp-completion-v1`: **1102 sistemi, 7529 fonti, 908 immagini**.
L'accorpamento HP 9000 e tutte le schede non coinvolte restano invariati.

## Descrizioni e fotografie

Sostituiti 9 testi preimpostati: 9845T, 9826A, 9831A, 9836A, 9836C,
Integral 9807A/9808A, Jornada 720 e 86B. Otto sono cenni storici specifici;
per il 9808A il testo spiega la famiglia Integral e l'identificazione non
confermata: le fonti consultate documentano il 9807A, non un prodotto distinto
9808A. Nessuna nuova configurazione, data o specifica viene dedotta da tale nome.
Le descrizioni precedentemente curate sono conservate.

| Scheda | Intervento fotografico | Limite dichiarato |
| --- | --- | --- |
| 9845T | Nuova foto del modello da HP 9845 Project | Fotografo individuale non indicato |
| 9845A, 9845S | Foto della prima generazione al posto del precedente 9845B | La foto A/S non certifica la dotazione commerciale S |
| 9816, 9816A | Nuova foto Commons della tastiera, seebart, pubblico dominio | Dettaglio: non è il sistema completo e non identifica A/S |
| 9825T | Nuova foto Commons della famiglia, Thomas Schanz, CC BY-SA 3.0 | Ritrae un 9825B, non prova memoria o ROM del T |
| 9835B | Corretta la didascalia della foto già presente | Ritrae un 9835A con CRT, non il B con LED |
| 9825A | Corretta la didascalia della foto già presente | Ritrae un 9825B con tastiera successiva |

Sono **4 nuove associazioni**, **2 sostituzioni** e **2 correzioni di
didascalia**. Le nuove associazioni sono una foto esatta, due dettagli e una
foto di famiglia: non quattro nuovi ritratti esatti. Le 7 schede prima prive
di immagini diventano 3. Non sono state modificate specifiche, prezzi o date.

## Fonti e limiti

Fonti tecniche: HP Computer Museum, HP 9845 Project e le revisioni Wikipedia
consultate per Integral PC e Jornada. Citazioni e attribuzioni delle sintesi
Wikipedia sono salvate nel database e nel catalogo esportato. I risultati
dei motori di ricerca non sono usati come fonti dei dati storici.

Le pagine HP Computer Museum sono risultate accessibili con HTTP 200 in
questa verifica. HP 9845 Project consente il riutilizzo salvo diritti di
terzi: usate solo due foto della galleria tecnica senza credito esterno
specifico, non le scansioni editoriali. Le condizioni sono conservate in
[HP9845-reuse.txt](../../../backend/licenses/catalog/HP9845-reuse.txt).
Il credito al sito non identifica un fotografo: `author` resta nullo in tre
associazioni. Il catalogo segnala quindi **14 crediti incompleti**, inclusi
gli 11 già presenti nell'export del Mac.

Restano senza foto utilizzabile:

- **9826A:** trovati esemplari presso musei e Andrej Bukošek, ma senza permesso
  di riutilizzo accertato; il sito Bukošek dichiara «All rights reserved».
- **9831A:** l'esemplare fotografato da HP Computer Museum è dichiaratamente
  un 9825A modificato, con stampante non prevista sul 9831A originale.
- **Integral 9808A:** identità commerciale non confermata; nessuna immagine del
  9807A viene presentata come foto esatta di un diverso modello.

Anche per 9835B e 9825A mancano ritratti esatti riutilizzabili; le immagini
preesistenti di famiglia sono ora qualificate. La ricerca fuori Commons e i
blocchi incontrati sono documentati in [source-checks.json](source-checks.json).

## Aggiornamento del database già presente sul Mac

Il solo `git pull` aggiorna il catalogo destinato alle installazioni nuove;
**non modifica il database esistente**. Scaricare il file una tantum
`completa-hp.py` fornito con questa revisione, quindi dalla cartella del progetto:

```bash
git pull --ff-only
docker compose -p hhe-import-test up -d --build api web
docker compose -p hhe-import-test exec -T api python < ~/Downloads/completa-hp.py
```

L'aggiornamento opera offline, non crea modelli o produttori e salva un audit
con i valori precedenti. Applica testi solo a descrizioni preimpostate
riconosciute. Aggiunge foto solo alle schede senza immagini, conserva copertine
legacy e gallerie personali; sostituisce le due associazioni errate soltanto
se coincidono con quelle dell'export. Le ambiguità bloccano tutte le scritture.
La transazione viene annullata su errore e ripetere il file non duplica i dati.
Nessun vecchio strumento di popolamento viene reinserito nell'applicazione.

## Verifiche

[verification.json](verification.json) documenta confronto completo delle
tabelle pubbliche prima/dopo su PostgreSQL, preservazione dei dati personali,
rollback dopo scritture, rifiuto di nomi ambigui e idempotenza. Verificate le
API di scheda, catalogo, confronto, analisi e ricerca e le quattro immagini
distinte utilizzate, scaricate e validate con Pillow. Il resoconto include
anche test del pacchetto e avvio Docker della distribuzione nuova.
