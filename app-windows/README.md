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
