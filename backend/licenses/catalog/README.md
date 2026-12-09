# Attribuzioni e licenze del catalogo

Il catalogo conserva le citazioni, gli autori, le licenze e gli URL delle
immagini nei propri record. Le dichiarazioni esplicite delle fonti sono
conservate anche in `catalog/manifest.json`. I materiali di terzi mantengono le
proprie condizioni: questi file non concedono una licenza unica al database,
alle fotografie o al codice dell'applicazione.

Questa cartella conserva i soli avvisi pubblici di copyright e i testi di
licenza presenti nei metadati dei pacchetti storici, recuperati dalla revisione
`fc7b9f8` prima del loro ritiro. Non contiene vecchi popolamenti, manuali,
originali delle importazioni, ROM o codice dei sistemi documentati.

- `upstream-notices.json`: 242 avvisi con URL, percorso, hash e titolari
  dichiarati delle fonti utilizzate, inclusi i dati AppleDB.
- `BSD-3-Clause.txt`, `GPL-2.0-or-later.txt`, `LGPL-2.1-or-later.txt` e
  `MAME-COPYING.txt`: testi conservati dai metadati della base documentale
  MAME 0.276, revisione `758c8a169a44f0ce3abfd28e8b5c44cc49148eba`.
- `AppleDB-MIT.txt`: MIT, Copyright (c) 2022 emiyl; dati AppleDB alla revisione
  `5fb98e557f544b7ed783e7855e78c9db9d05ee57`.
- `GFDL-1.3.txt`: testo GNU Free Documentation License 1.3 recuperato da
  <https://www.gnu.org/licenses/fdl-1.3.txt>. La foto ThinkWiki del ThinkPad 600
  richiama la GFDL tramite la politica generale del sito; la fonte non indica
  una versione, né identifica il fotografo. Il caricatore Wyrfel è indicato
  nella didascalia. Il testo 1.3 è fornito come riferimento, senza attribuire
  alla fonte una dichiarazione di versione che non contiene.

Le descrizioni con licenza Creative Commons conservano l'attribuzione e il
collegamento alla licenza nelle schede. I permessi specifici dichiarati per
altre fonti restano dichiarazioni circoscritte a quelle fonti. Le 14 immagini
con autore o licenza incompleti sono segnalate nel resoconto di verifica:
nessuna autorizzazione aggiuntiva viene dedotta dai dati mancanti.

Il Dockerfile include questa cartella in `/code/licenses/catalog`, così gli
avvisi accompagnano anche la distribuzione dell'immagine API.

La foto GIGI aggiunta nella revisione Digital proviene da Terminals Wiki.
Il sito espone una politica generale CC BY-SA 3.0, ma la pagina del file
indica una provenienza eBay senza fotografo o licenza individuale: autore
non inventato e limitazione esplicita nei crediti. Non viene dichiarata
verificata una licenza aperta per quella fotografia. Vedere
[il resoconto Digital](../../../docs/datasets/digital-2026-12/README.md).

La revisione dell'8 dicembre ha recuperato 24 crediti, inclusi quelli espliciti
dei fotografi Commons, l'attribuzione collettiva All About Apple con ticket VRT,
la licenza fotografica di Chris’s Acorns e quella di Retro Ordenadores Orty.
La revisione di ricerca lasciava dieci crediti incompleti; il successivo
export locale ne contiene undici, conservati senza interventi automatici. Attribuzioni, collegamenti richiesti
e casi irrisolti sono nella [ricerca sui crediti](../../../docs/datasets/hp-mac-credits-2026-12/README.md).

Il completamento HP aggiunge due fotografie distinte della galleria tecnica
di HP 9845 Project, usate in tre schede. Il sito consente il riutilizzo salvo
diritti di terzi: si conserva questo permesso, senza trasformarlo in una
licenza Creative Commons. Non essendo attestato il fotografo individuale,
il campo autore rimane vuoto e il credito al sito compare in didascalia.
Vedere [HP9845-reuse.txt](HP9845-reuse.txt) e il
[resoconto HP](../../../docs/datasets/hp-completion-2026-12/README.md).
