#!/usr/bin/env python3
"""Collegamento YouTube per l'app YouTube Automation.

Usa l'API ufficiale YouTube Data API v3 con OAuth2:
- la prima volta apre il browser per accedere con l'account del canale
  ofc_aleV e autorizzare l'app;
- salva il token in token.json (solo sul tuo PC, mai condividere);
- carica video/Shorts con titolo, descrizione, tag e pubblicazione
  programmata facoltativa.

Serve un file client_secrets.json scaricato da Google Cloud Console
(vedi GUIDA-COLLEGAMENTO.md). Installa le librerie con:
    python -m pip install -r requirements.txt
"""
from pathlib import Path

BASE = Path(__file__).resolve().parent
CLIENT_SECRETS = BASE / "client_secrets.json"
TOKEN = BASE / "token.json"
SCOPES = ["https://www.googleapis.com/auth/youtube.upload",
          "https://www.googleapis.com/auth/youtube.readonly"]


def _servizio():
    try:
        from google.auth.transport.requests import Request
        from google.oauth2.credentials import Credentials
        from google_auth_oauthlib.flow import InstalledAppFlow
        from googleapiclient.discovery import build
    except ImportError as errore:
        raise RuntimeError(
            "Librerie mancanti. Esegui: python -m pip install -r requirements.txt"
        ) from errore

    if not CLIENT_SECRETS.exists():
        raise RuntimeError(
            "Manca client_secrets.json nella cartella dell'app. "
            "Segui GUIDA-COLLEGAMENTO.md per scaricarlo da Google Cloud."
        )

    credenziali = None
    if TOKEN.exists():
        credenziali = Credentials.from_authorized_user_file(str(TOKEN), SCOPES)
    if not credenziali or not credenziali.valid:
        if credenziali and credenziali.expired and credenziali.refresh_token:
            credenziali.refresh(Request())
        else:
            flusso = InstalledAppFlow.from_client_secrets_file(
                str(CLIENT_SECRETS), SCOPES)
            credenziali = flusso.run_local_server(port=0)
        TOKEN.write_text(credenziali.to_json(), encoding="utf-8")
    return build("youtube", "v3", credentials=credenziali)


def canale_collegato():
    """Restituisce nome, handle e iscritti del canale collegato."""
    youtube = _servizio()
    risposta = youtube.channels().list(
        part="snippet,statistics", mine=True).execute()
    canali = risposta.get("items", [])
    if not canali:
        raise RuntimeError("Nessun canale trovato su questo account Google.")
    canale = canali[0]
    return {
        "nome": canale["snippet"]["title"],
        "handle": canale["snippet"].get("customUrl", ""),
        "iscritti": canale["statistics"].get("subscriberCount", "?"),
        "id": canale["id"],
    }


def carica_video(percorso, titolo, descrizione, tag=None,
                 privacy="private", pubblica_il=None):
    """Carica un video/Short. Restituisce l'URL del video.

    privacy: private | unlisted | public
    pubblica_il: data/ora ISO 8601 UTC (es. 2026-12-15T18:00:00Z) per
                 programmare; richiede privacy=private come da API.
    """
    from googleapiclient.http import MediaFileUpload

    percorso = Path(percorso)
    if not percorso.exists():
        raise RuntimeError(f"File video non trovato: {percorso}")
    youtube = _servizio()
    stato = {"privacyStatus": privacy, "selfDeclaredMadeForKids": False}
    if pubblica_il:
        stato["privacyStatus"] = "private"
        stato["publishAt"] = pubblica_il
    corpo = {
        "snippet": {"title": titolo[:100], "description": descrizione,
                    "tags": tag or ["shorts", "comedy", "storie", "italia"],
                    "categoryId": "23"},  # Comedy
        "status": stato,
    }
    media = MediaFileUpload(str(percorso), chunksize=-1, resumable=True)
    richiesta = youtube.videos().insert(
        part="snippet,status", body=corpo, media_body=media)
    risposta = None
    while risposta is None:
        _stato, risposta = richiesta.next_chunk()
    return f"https://www.youtube.com/watch?v={risposta['id']}"


if __name__ == "__main__":
    info = canale_collegato()
    print(f"Collegato: {info['nome']} ({info['handle']}) - {info['iscritti']} iscritti")
