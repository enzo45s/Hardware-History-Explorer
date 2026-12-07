> **Documentazione storica.** I programmi e i pacchetti di popolamento citati sono stati ritirati. Le istruzioni CLI di questa pagina non si applicano alla distribuzione corrente; usare Amministrazione per importare nuovi file. Originali recuperabili dalla revisione Git `fc7b9f8`.

# Revisione fotografica Olivetti e Victor

Supplemento esplicito del **3 dicembre 2026**: **49 associazioni fotografiche**
per **42 Olivetti e sette Victor**, con rettifica di **nove immagini errate**.
Non crea computer o produttori e non modifica descrizioni, specifiche, date,
mercati o prezzi. Le immagini sono collegate dalle fonti originali; nessun
file fotografico viene redistribuito nel repository.

## Applicazione

Dalla cartella del repository, sul branch aggiornato:

```bash
git pull --ff-only
docker compose -p hhe-import-test up -d --build --wait --wait-timeout 900
```

Anteprima:

```bash
docker compose -p hhe-import-test exec api python -m app.importing.olivetti_victor_photos
```

Applicazione:

```bash
docker compose -p hhe-import-test exec api python -m app.importing.olivetti_victor_photos --apply
```

Ricaricare la pagina del browser al termine. Non occorre reimportare il database
o ripetere i supplementi precedenti. Il caricamento generico del JSON non
sostituisce il CLI: il comando applica anche le tutele e le rettifiche.
L’importazione è offline e atomica; il replay non duplica immagini né ricrea
schede cancellate. I file remoti devono essere raggiungibili quando si consulta
la galleria; il comando non scarica immagini all’avvio dell’API.

## Correzione del precedente controllo

Il precedente conteggio verificava se esisteva un’immagine, senza aver controllato
visivamente ogni associazione esistente. Sei Victor avevano immagini Commons di
omonimi: HC-5 una partita di hockey, HC-6 Victor Margueritte, HC-7 Victor Hugo,
HC-80 una fotografia sull’aviazione, HC-90 e HC-95 un diagramma tassonomico.
Il conteggio era quindi insufficiente per attestare la correttezza delle foto.

Ora HC-5, HC-6, HC-7, HC-80, HC-90 e HC-95 ricevono fotografie dalle rispettive
schede **MSX Resource Center**. **VPC II** riceve la foto della scheda 1000bit
specifica. Victor do Brasil e SpecNext non vengono confusi con questo produttore.
HC-90A e HC-95A non sono modificati da questo pacchetto.

Sono inoltre rettificate la macchina per scrivere associata a **Philos 11** e
l’**Audit 513** associata ad **Audit 7**. La foto **L1 M40 ST** viene rimossa dalla
scheda **L1 M44**, senza inventare una sostituzione. Per ogni rimozione l’audit
conserva la riga originale, gli identificativi e il motivo.

Le rettifiche richiedono la coincidenza di URL e metadati originali: didascalia,
autore, licenza, fonte, miniatura, copertina e ordine. Una modifica del curatore
impedisce la sostituzione. Foto locali, copertine diverse e altre foto della
galleria sono conservate. In una galleria vuota viene inserita l’immagine
verificata anche se l’operatore ha già eliminato la vecchia foto sbagliata.

## Immagini e loro ambito

Il pacchetto contiene **38 fotografie e 11 illustrazioni di depliant**. Di queste,
**sette associazioni sono dichiaratamente di famiglia**: i cinque Philos 11,
20, 22, 33 e 45 Color, Echos 43 Color e il depliant PCS 386 SX sulla scheda PCS 386.
La didascalia precisa che la singola variante non è identificata dall’immagine.
Una somiglianza non certifica la dotazione tecnica della macchina.

Dieci anteprime di depliant hanno risoluzione limitata e lo dichiarano nella
didascalia; la fonte apre il documento originale. Sono usate quando non è stata
individuata una foto migliore con abbinamento attendibile. Non vengono
sostituite con immagini di computer genericamente simili.

Il sito del Museo elenca un’immagine PCS 386 che mostra una schermata PCS 286 SX:
questa candidata è stata scartata. Per PCS 386 viene usato il depliant esplicito
PCS 386 SX, qualificato come immagine di famiglia. Sono state scartate anche
silhouette, immagini segnaposto e miniature senza identificazione del modello.

[Inventario e fonti per ogni scheda](inventario.md).
[Verifica sul database](verifica.json).
Pacchetto: `backend/app/importing/data/olivetti-victor-photos-2026-12-v1.json`.

## Fonti e condizioni

- **Museo del Calcolatore di Prato**: indice Olivetti e pagine dei singoli modelli,
  con immagini originali collegate esplicitamente dalle schede. Nessuna deduzione
  del percorso ad alta risoluzione dal nome della miniatura.
- **1000bit**: fotografie delle schede, depliant M15 Plus e S6000. Il sito limita
  il materiale a studio, ricerca e consultazione privata; questa condizione è
  conservata senza dichiarare una licenza libera.
- **MSX Resource Center**: fotografie dei sei Victor MSX. Conservati pagina del
  file, termini e uploader; l’uploader non è automaticamente il fotografo.
- **MacDat**: immagini introduttive delle famiglie Philos/Echos, con ambito
  esplicito. Non vengono attribuite al fotografo delle sole immagini interne
  quando manca una conferma per l’immagine introduttiva.
- **Olivrea**: depliant originali per i modelli indicati nelle copertine. Le
  illustrazioni di catalogo sono distinte dalle foto del singolo esemplare.
- **Computer History Wiki**: M700-10, file originale pubblicato da Tor, la cui
  descrizione lo identifica come il proprio M700-10.
- **Archivio Storico Olivetti**: immagine identificata come Elea 4001. Il credito
  conserva il divieto di riproduzione dichiarato dall’archivio; è un collegamento
  alla sua risorsa, non una licenza per pubblicarla altrove.

Consultati robots.txt e le condizioni pertinenti; richieste circoscritte alle
schede del campione, con cache e pause. Ogni file selezionato ha restituito
HTTP 200 ed è stato decodificato e controllato visivamente. Dimensioni e SHA-256
sono conservati nel pacchetto. Il risultato non deriva dal primo esito di una
ricerca per parole chiave e non usa API a pagamento.

## Lacune rimaste

Cinque Olivetti rimangono senza una fotografia specifica attendibile:

- BCS 2005
- PCS 33
- PCS 44
- Notebook S20
- Olivetti L1 M44

Per gli altri modelli con sola immagine di famiglia o di catalogo questo limite
rimane visibile nella galleria. L’assenza di una foto specifica non viene
trasformata in un’attribuzione certa.


## Risultato della prova sul database

Sulla copia del catalogo verificato: **49 immagini aggiunte**, **nove rimosse**
con audit completo; **40 Olivetti inizialmente vuoti** ora hanno un’immagine,
oltre alla rettifica di Audit 7 e Philos 11. Tutti i sette Victor richiesti
hanno la fotografia documentata prevista. Restano le cinque lacune sopra elencate.

Il numero di immagini passa da **849 a 889**; le fonti da **8.215 a 8.257**.
Restano **1.159 computer**, con tutte le righe di computer, produttori,
configurazioni, specifiche, fatti, commercializzazioni, vendite e recensioni
identiche. Le vecchie righe delle fonti e tutte le altre immagini conservano
anche i propri metadati. Il replay lascia identiche tutte le tabelle.

Verifica automatica: **87 test SQLite e 87 PostgreSQL**, inclusi rollback dopo
rimozione, tutela delle modifiche manuali, copertine legacy, archivio vuoto,
riapplicazione e cancellazioni successive; **47 test frontend**. Compilazione
React e Docker Compose riuscite. Chromium ha controllato le sette schede Victor,
sei Olivetti e la rimozione dell’abbinamento errato M44, su desktop/mobile e nei
due temi. Nessun errore JavaScript o overflow. I byte originali sono stati
verificati via HTTP e forniti dalla cache ai controlli del browser: il test
non prova l’accesso diretto da Chromium ai siti esterni. Nessun accesso al Mac.
