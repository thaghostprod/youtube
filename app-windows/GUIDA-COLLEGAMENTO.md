# Collegare l'app a YouTube (una volta sola, ~5 minuti)

L'app usa l'API ufficiale di YouTube. Serve una chiave personale gratuita
di Google, legata al tuo account. Nessuno può crearla al posto tuo:
la password e l'accesso restano solo tuoi.

## Passi
1. Vai su https://console.cloud.google.com/ con l'account Google
   del canale **ofc_aleV**.
2. In alto, crea un nuovo progetto e chiamalo `youtube-automation`.
3. Menu **API e servizi → Libreria**: cerca **YouTube Data API v3**
   e premi **Attiva**.
4. Menu **API e servizi → Schermata consenso OAuth**:
   tipo **Esterno**, nome app `YouTube Automation`, salva.
   In **Utenti di test** aggiungi la tua email Google.
5. Menu **API e servizi → Credenziali → Crea credenziali →
   ID client OAuth → Applicazione desktop**.
6. Scarica il file JSON e rinominalo **`client_secrets.json`**.
7. Metti `client_secrets.json` nella stessa cartella di `app.py`.
8. Doppio clic su **COLLEGA-YOUTUBE.bat**: installa le librerie e apre
   il browser per accedere e autorizzare. Da quel momento l'app è
   collegata e il token resta salvato sul tuo PC (`token.json`).

## Sicurezza
- `client_secrets.json` e `token.json` sono personali: **non condividerli**,
  non caricarli su GitHub (sono già esclusi da `.gitignore`).
- L'app può solo caricare video e leggere i dati del tuo canale.
- Puoi revocare l'accesso quando vuoi da
  https://myaccount.google.com/permissions

## Nota sui limiti
- L'API gratuita permette circa 6 caricamenti al giorno: più che
  sufficiente per 1 Short al giorno + 1 video lungo a settimana.
- Finché l'app OAuth è in modalità test, i video caricati via API
  possono restare privati finché non li rendi pubblici da YouTube Studio,
  oppure finché il progetto Google non viene verificato.
