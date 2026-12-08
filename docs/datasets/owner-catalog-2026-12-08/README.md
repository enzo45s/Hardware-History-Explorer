# Sincronizzazione del catalogo dal Mac — 8 dicembre 2026

Fonte: **`catalog-20261208-171513-cb9d5228.hhe-catalog.zip`**, fornito dal
proprietario dopo modifiche al database locale. Il catalogo distribuito
riproduce esattamente questo export; non è una fusione con il catalogo cloud
e non riapplica i precedenti aggiornamenti di ricerca.

SHA-256 dello ZIP originale:

```text
595c9074ddee2e0d3c9dbcf62000c514998e9cd4a55d59a97731a0af963f668a
```

Il pacchetto contiene **1.110 sistemi, 161 produttori, 9.166 specifiche,
1.136 record di commercializzazione, 7.563 fonti e 904 immagini**:
5 locali e 899 esterne. Manifest e dati compressi sono copiati byte per byte.
Le cinque immagini locali sono identiche anche alla release precedente,
verificato tramite hash e risposte HTTP dell'API.

## Differenze rispetto a `catalog-20261208-hp-mac-v1`

- Nessun computer aggiunto o eliminato. Tre schede Spectrum (+2, +2a, +3)
  hanno ora il produttore Sinclair, come nel database del proprietario.
- Date di annuncio compilate per Olivetti Philos 44, 20, 22, 33 e 45 Color:
  rispettivamente 1993, 1993, 1993, 1992 e 1993, con precisione annuale.
- Otto record immagine rimossi, cinque aggiunti e 24 differenti per lo stesso
  identificativo. Parte delle differenze riguarda identificativi riassegnati
  alle immagini dei precedenti aggiornamenti; il contenuto dell'export è
  conservato senza ricostruire o rinumerare i record.
- Tabella delle specifiche, commercializzazioni/prezzi, fonti, produttori,
  categorie, alias e tutte le altre tabelle pubbliche invariate.
- Attribuzioni delle descrizioni e politiche di consolidamento/CPU/clock
  identiche alla release precedente.

`changes.json` registra i conteggi e le differenze dei campi delle otto
schede. Le modifiche sono decisioni presenti nel database del proprietario;
questa operazione non comprende una nuova verifica storica dei valori.

## Fotografie e crediti

Le immagini con autore o licenza incompleti sono **11**. È compresa una nuova
immagine `Power_Macintosh_5500.jpg` senza autore registrato. Gli uploader e
i titolari dei siti non vengono trasformati automaticamente in fotografi;
non viene assegnata una licenza sulla base del solo nome del file.

Il Power Macintosh 5400 ha nell'export un'immagine collegata al file Commons
`Power_Macintosh_5500.png`, con la stessa didascalia: questa scelta del catalogo
locale è conservata. Non si dichiara che il file identifichi un 5400.
Le rimozioni, le copertine e l'ordine della galleria sono mantenuti come
forniti dal proprietario. Le immagini esterne restano URL e non sono scaricate
nuovamente; il controllo non certifica la loro futura disponibilità online.

## Validazione

Il contenitore ZIP è stato controllato prima dell'estrazione: nomi relativi,
nessuna risalita di percorso o collegamento simbolico, solo file attesi.
Il lettore dell'applicazione verifica schema, colonne consentite, hash,
dimensioni, URL, conteggi, relazioni, immagini e assenza di contenuti operativi.

Installazione su **PostgreSQL vuoto e isolato**, seguita dal confronto di
tutti i valori di tutte le tabelle pubbliche con il pacchetto originale:
nessuna differenza. Nessuna importazione privata presente; sequenze verificate.
Controllate **tutte le 1.110 schede API**, le cinque immagini locali con hash
e due avvii consecutivi, senza modifiche ai dati pubblici. Una nuova esecuzione
del caricatore riconosce l'archivio già presente e non lo sovrascrive.

`verification.json` contiene conteggi, identificativi dei crediti incompleti,
differenze e risultati delle verifiche. La cronologia dei precedenti
arricchimenti rimane nei rispettivi resoconti, senza alterarli per farli
coincidere con le successive modifiche locali.

## Utilizzo

Il database sul Mac è già l'origine di questa versione. Il catalogo su Git
serve alle nuove installazioni: su un database nuovo viene caricato al primo
avvio. Gli archivi esistenti o svuotati intenzionalmente restano protetti
contro la sovrascrittura automatica. Per trasferire anche la cronologia
privata fra computer si usa il backup completo, non questo pacchetto pubblico.

Passati anche i 12 test del pacchetto su SQLite. Immagine Docker API
ricostruita: primo e secondo avvio con 1.110 sistemi e 904 immagini, tutte
le righe pubbliche uguali all’export, assegnazioni Sinclair e date Philos
verificate attraverso API. Nessuna modifica al codice applicativo o al frontend.
