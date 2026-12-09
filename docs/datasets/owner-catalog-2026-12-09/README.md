# Ultima sincronizzazione dal Mac — 9 dicembre 2026

Fonte ricevuta dal proprietario:
`catalog-20261209-121125-8b017c15.hhe-catalog.zip`.
SHA-256 dello ZIP: `dd03e022d51651ca5ef730d711d0a8ab9474b296deaab311197420dbf7eb56b5`.

Il pacchetto contiene **1102 sistemi, 161 produttori, 9138 specifiche,
1127 commercializzazioni, 7529 fonti e 908 associazioni fotografiche**:
5 file locali e 903 immagini esterne. Le attribuzioni delle descrizioni sono
146 e le associazioni con crediti incompleti restano 14, senza inferire autori
o licenze aggiuntivi.

L'export coincide integralmente con `catalog-20261208-hp-completion-v1`:
nessuna riga aggiunta, rimossa o modificata; dati compressi, foto locali,
attribuzioni, politiche e dichiarazioni di licenza identici. Cambiano soltanto
nome e data della release nel manifest. Il catalogo su Git è copiato dal nuovo
export, senza riapplicare correzioni, popolamenti o fusioni.

`inspection.json` documenta conteggi e hash. La verifica del lettore del
catalogo comprende schema, campi ammessi, dimensioni, hash, URL, relazioni,
attribuzioni e file fotografici. Il resoconto finale delle prove è in
`verification.json`. Le verifiche storiche precedenti rimangono riferite alle
rispettive revisioni; questa operazione sincronizza la copia locale e non
certifica nuovamente ciascun dato storico o collegamento esterno.

La distribuzione stabile usa `main` e il progetto Docker
`hardware-history-explorer`. Il database del Mac è già l'origine di questa
release e non deve essere reimportato dal pacchetto pubblico. Per trasferire
anche originali, cronologie e fotografie locali dalla vecchia istanza
`hhe-import-test` usare il [backup completo e la procedura di passaggio](../../DOCKER_PROJECT_MIGRATION.md).

## Prove finali

- Tutti i valori di tutte le tabelle pubbliche uguali all'export dopo
  installazione su PostgreSQL isolato, 1102 schede API e due avvii.
- Cinque fotografie locali controllate tramite hash e HTTP, sequenze valide,
  caricatore ripetibile che protegge l'archivio esistente.
- 12 test del pacchetto, 93 test frontend e build Vite superati.
- Immagini Docker API/web ricostruite; due avvii API della release finale e
  PNG RAM originale incluso nella distribuzione web, senza modifiche.
- Trasferimento completo con Docker e PowerShell 7 su progetti sintetici
  isolati: uguaglianza di tabelle, sequenze, fotografie, importazioni private
  e code; recupero del backup di sicurezza; dump invalido respinto; archivio
  intenzionalmente vuoto conservato.
- Nome Compose definitivo e accesso esplicito al vecchio progetto verificati.
  Il file una tantum fornito in chat per il passaggio sul Mac ha sintassi Bash
  verificata e quattro scenari di comandi simulati: riuscita, errore di export,
  errore di ripristino e conteggi differenti, con recupero della sorgente.

La prova Docker/PowerShell è eseguita su Linux Intel/x86-64. L'esecuzione
nativa sul Mac del proprietario richiede i comandi locali e non è dichiarata
come già avvenuta dal cloud. I controlli CI della PR restano consultabili su GitHub.

## Connessione della fixture browser

Nella verifica CI `48290742207` il collegamento Playwright alla fixture
sintetica 1000bit ha ricevuto `ECONNRESET` durante `GET /api/meta`; la stessa
prova era passata nella pipeline della PR. Il proxy del test ora consente due
tentativi aggiuntivi alle sole letture GET/HEAD per quel tipo di errore di rete.
Le mutazioni non vengono ritentate e le asserzioni restano invariate.
La prova browser completa è passata anche con due reset TCP iniettati sulle
letture dei metadati: raccolta, pausa/ripresa, recupero Fujitsu e layout mobile.
La modifica riguarda il test, senza cambiare l'applicazione o il catalogo.
