# YouTube Automation — app per PC Windows

App desktop per il canale **ofc_aleV** (@ofcaleV): genera idee Shorts e
video lunghi con la formula della serie, calendario settimanale e
checklist di pubblicazione. Nessuna dipendenza: solo Python standard.

## Uso rapido su Windows
1. Installa Python da https://www.python.org/downloads/
   (spunta "Add python.exe to PATH" durante l'installazione).
2. Doppio clic su **AVVIA.bat**.

## Creare il file .exe
Doppio clic su **CREA-EXE.bat**: crea `dist/YouTubeAutomation.exe`,
un unico file eseguibile da tenere sul desktop o condividere.

## Cosa fa l'app
- **Nuova idea**: hook, escalation scena per scena, twist, titolo e
  descrizione pronti da copiare su YouTube.
- **Salva idea**: archivia le idee in `progetti.json`.
- **Settimana**: calendario con 7 Shorts + 1 video lungo.
- **Checklist**: controlli obbligatori prima di pubblicare.
- Pulsanti rapidi per canale YouTube e repository GitHub.

## Da riga di comando
```
python app.py --idea
python app.py --settimana
```

## Anti-ripetizione
Ogni idea è una combinazione di situazione (12), escalation (3), twist (4)
e hook (3): **432 combinazioni** possibili. L'app registra ogni
combinazione generata in `storico.json` (accanto all'app) e non la
ripropone finché non sono state usate tutte; a quel punto parte un nuovo
ciclo, senza ripetere subito l'ultima combinazione.

- Anche le idee già salvate in `progetti.json` contano come usate.
- **Settimana** evita le situazioni già usate; se ne restano meno di 7
  mai usate, riusa le meno recenti. Mai duplicati nella stessa settimana.
- In basso nell'app vedi quante combinazioni nuove restano; il pulsante
  **♻ Azzera storico** (con conferma) le rende di nuovo tutte
  disponibili, senza cancellare i progetti salvati.
- Se `storico.json` o `progetti.json` sono illeggibili, l'app li salva
  come `.bak` e riparte pulita invece di bloccarsi.

## Altri comandi
```
python app.py --storico         (riepilogo anti-ripetizione)
python app.py --azzera-storico  (azzera lo storico)
python -m unittest test_app -v  (test automatici)
```
