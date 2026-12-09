# Aquarius, Xerox e architetture CPU — 9 dicembre 2026

Release `catalog-20261209-architecture-v1`, derivata dall’ultimo export del Mac
`catalog-20261209-121125-8b017c15`. Contiene **1.107 sistemi, 163 produttori,
1.159 configurazioni, 10.333 specifiche, 1.130 commercializzazioni e 7.596 fonti**.
Le immagini sono 913: 5 locali e 908 esterne. I 14 crediti incompleti già presenti
non vengono alterati né aumentati.

## Nuove schede

| Produttore | Sistema | Data documentata | Contenuto |
| --- | --- | --- | --- |
| Mattel | Aquarius | giugno 1983 | Z80A, 4 KB, BASIC, semigrafica, prezzo USA e foto Evan-Amos |
| Xerox | Alto | 1 marzo 1973 | CPU TTL a 16 bit, schermo verticale, Ethernet, storia e foto |
| Xerox | Star 8010 | 27 aprile 1981 | Dandelion/Mesa, 384 KB, Pilot, GUI, prezzo della workstation e foto |
| Xerox | 820 | giugno 1981 | Z80A, 64 KB, CP/M, floppy, prezzo e foto |
| Xerox | 6085 (Daybreak) | 1985 | DOVE/Mesa, ViewPoint, Ethernet, dotazione della brochure Xerox e foto |

Mattel e Xerox hanno anche una descrizione italiana, dati societari e logo con
attribuzione. Le cinque descrizioni dei sistemi conservano nel database le
attribuzioni alle revisioni Wikipedia consultate, con licenza CC BY-SA 4.0.
Ogni nuova specifica ha una fonte; le nuove associazioni restano **pending**,
non diventano automaticamente fatti verificati da un revisore.

L’Alto è un sistema di ricerca: nessun costo di costruzione viene trasformato
in prezzo al pubblico. La scheda non attribuisce una sola dotazione RAM a tutte
le generazioni Alto. Lo Star distingue il prezzo della workstation dal costo
dell’intero ufficio con server e stampante. Per il 6085 la brochure Xerox di
aprile 1985 documenta **640 KB**, espandibili a 3712 KB: non viene associato a
questa dotazione il prezzo di una successiva configurazione da 1,1 MB.

Le cinque fotografie e i due loghi provengono da Wikimedia Commons. Le immagini
sono state scaricate, decodificate e controllate; autori, pagine originali e
condizioni di riutilizzo sono nei record. I loghi restano marchi dei rispettivi
produttori. Non sono state importate immagini senza condizioni documentate.

## CPU · Architettura nel database

Il campo è una normale riga `Specification` collegata alla configurazione e
alle fonti: `component_type=CPU`, `property_name=Architettura`, valore numerico
e unità `bit` quando la larghezza è nota. Lo schema relazionale già lo permette;
non servono colonne duplicate o una migrazione distruttiva. Il pannello
amministrativo può modificare questa specifica come le altre.

Il valore descrive l’architettura nativa, non il bus esterno, gli indirizzi,
la precisione dei calcoli floating point o la larghezza delle microistruzioni:

- 8088 e NEC V20/V30: 16 bit, anche quando il bus esterno è a 8 bit.
- Motorola 68000/68008: 32 bit per registri e modello di programmazione;
  è la famiglia storicamente descritta anche come “16/32 bit”. Il bus a 8 o
  16 bit resta distinto. Riferimento: manuale Motorola/NXP.
- PowerPC 601/603/G4: 32 bit; un percorso dati a 64 bit non cambia questo valore.
- R800: 16 bit per l’ALU documentata; bus esterno a 8 bit.
- DECmate: 12 bit; PDP-1: 18 bit; Olivetti P652: 4 bit. Questi valori reali
  vengono conservati, senza ricondurli arbitrariamente a 8/16/32/64.
- Programma 101, Elea 9003 e 6001: `Decimale`, senza equivalenza binaria inventata.

Ogni sistema ha una configurazione e ogni configurazione ha esattamente un campo primario. Tre sistemi con CPU
eterogenee riportano un valore composto: BBC Master 512 e FM-11 EX `8 / 16 bit`,
TRS-80 Model 16 `8 / 32 bit`. Le CPU Z80 ausiliarie dei Rainbow conservano il
proprio campo separato. Le 30 descrizioni architetturali precedenti sono
conservate come **CPU · Organizzazione**, con gli stessi ID e fonti;
13 campi già esistenti sono normalizzati da testo a numero senza cambiarne l’ID.

| Architettura primaria | Configurazioni |
| --- | ---: |
| 8 bit | 658 |
| 16 bit | 181 |
| 32 bit | 276 |
| 64 bit | 16 |
| 4 / 12 / 18 bit | 1 / 2 / 1 |
| CPU eterogenee | 3 |
| Decimale | 3 |
| Non documentata | 18 |

Restano non documentati (18 sistemi): Epson CM6032 e CM6127; Olivetti Elea 4001, P102,
P203, P602, P603, Audit 5, Audit 7, P6060, P6040 SBS e P6066; General Processor
GPS4; Olivetti BCS 2005, BCS 2010, BCS 2020, BCS 2035 e M4 40 Modulo.
Queste ultime cinque schede erano prive di configurazione tecnica: ora hanno
una scheda con il campo esplicitamente non documentato. Non viene dedotta un’architettura dal solo nome “Micro 8” o dal formato
di memorizzazione dei caratteri. Il valore `Non documentata` non genera
considerazioni comparative. Nessuna chiamata a servizi AI a pagamento.

## Conservazione e aggiornamento di un archivio esistente

Il confronto completo prima/dopo conserva tutti i computer, produttori, prezzi,
date, descrizioni, fotografie e collegamenti bibliografici preesistenti. Solo
43 specifiche CPU precedenti cambiano rappresentazione come descritto sopra.
L’arricchimento preserva anche i nomi curati delle configurazioni e gli ID
storici delle varianti già accorpate, anziché rigenerarli a ogni nuovo campo.

Il catalogo incluso in Git serve alle installazioni nuove. **Un `git pull`
non sovrascrive il database sul Mac.** Per quell’archivio usare il file una
tantum `aggiorna-catalogo-architetture.py` fornito con questa revisione, dopo
aver aggiornato il codice al branch della PR e scaricato il file in Downloads.
Dalla cartella del repository:

```bash
docker compose -p hardware-history-explorer up -d --build --wait --wait-timeout 900
pwsh -NoProfile -File ./tools/Transfer-HheArchive.ps1 -Mode Export -ProjectName hardware-history-explorer
docker compose -p hardware-history-explorer exec -T api python < ~/Downloads/aggiorna-catalogo-architetture.py
```

Il secondo comando salva un backup completo. L’aggiornamento è offline e
transazionale, conserva un audit, rifiuta abbinamenti ambigui e non rimpiazza
schede o architetture numeriche già personalizzate. Ripeterlo non aggiunge
duplicati, anche su un archivio pubblico privo dell’audit originale. Non
cancellare i volumi e non importare l’intero pacchetto sopra un DB personale.
Il file non è un nuovo comando permanente dell’applicazione o della sua
immagine Docker. Per eventuali computer aggiunti in futuro il campo si può
compilare dal pannello: questa revisione non attiva inferenze automatiche su
processori futuri non esaminati.

## Verifiche e materiali

[research.json](research.json) contiene fonti, dati delle nuove schede, regole
esatte di associazione CPU e casi non risolti. [verification.json](verification.json)
riporta confronti delle tabelle, distribuzione delle architetture, verifiche
fotografiche, test e hash del file una tantum. Non sono inclusi gli HTML o i PDF
completi delle fonti. I nuovi test di qualità leggono il pacchetto effettivamente
distribuito. I test browser controllano anche l’allineamento desktop dei
“Produttori” accanto agli anni e la disposizione su mobile.
