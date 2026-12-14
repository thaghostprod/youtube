#!/usr/bin/env python3
"""YouTube Automation — app desktop per Windows (e macOS/Linux).

Genera idee Shorts/video lunghi con la formula della serie, crea
sceneggiature, titoli, descrizioni e checklist di pubblicazione.
Nessuna dipendenza esterna: solo Python standard + Tkinter.

Avvio:  python app.py
CLI:    python app.py --idea        (stampa un'idea senza interfaccia)
"""
import json
import random
import sys
import webbrowser
from datetime import date, timedelta
from pathlib import Path

BASE = Path(__file__).resolve().parent
DATI = BASE / "progetti.json"
CANALE = "https://www.youtube.com/channel/UC7t5jtt3bsl-tf8bmKnoaYw"
REPO = "https://github.com/thaghostprod/youtube"

SITUAZIONI = [
    ("il telecomando sparito nel divano", "Tagga quello che perde sempre il telecomando"),
    ("il telefono all'1% prima di dormire", "Tagga quello che vive col telefono all'1%"),
    ("la moka che non sale mai", "Tagga quello che fissa la moka come un film"),
    ("l'ascensore bloccato tra due piani", "Tagga quello che preme il pulsante cento volte"),
    ("la macchina senza benzina la domenica sera", "Tagga quello che dice: tanto ci arrivo"),
    ("il calzino singolo dopo la lavatrice", "Tagga quello che perde sempre un calzino"),
    ("la sveglia rimandata nove volte", "Tagga quello che rimanda la sveglia all'infinito"),
    ("il wifi che cade durante la partita", "Tagga quello che urla al router"),
    ("la fila alla cassa che non si muove", "Tagga quello che cambia sempre fila e sbaglia"),
    ("il parcheggio impossibile sotto casa", "Tagga quello che gira mezz'ora per parcheggiare"),
    ("il frigo aperto alle 3 di notte", "Tagga quello che apre il frigo dieci volte"),
    ("il barattolo che non si apre", "Tagga quello che chiama rinforzi per un barattolo"),
]

ESCALATION = [
    ["chiama il padre", "arriva il vicino palestrato", "intervengono i pompieri",
     "ne parla il telegiornale", "diventa un caso nazionale"],
    ["prova da solo", "chiama tre amici", "arriva un tecnico specializzato",
     "si forma una folla", "lo invitano in televisione"],
    ["si arrabbia col muro", "coinvolge tutto il palazzo", "arriva il sindaco",
     "parte una processione", "ne parlano anche all'estero"],
]

TWIST = [
    "alla fine la madre coi bigodini risolve tutto in due secondi",
    "alla fine la sorella confessa che era colpa sua dall'inizio",
    "alla fine la nonna dice che succedeva anche ai suoi tempi e ride",
    "alla fine scopre che la soluzione era davanti ai suoi occhi da sempre",
]

HOOK = [
    "Sei così fatto che {s} diventa un caso nazionale.",
    "Tutto è iniziato con {s}. Poi è degenerato.",
    "Nessuno ci crede, ma {s} ha fermato un intero palazzo.",
]


def genera_idea(rng=None):
    rng = rng or random.Random()
    situazione, caption = rng.choice(SITUAZIONI)
    scala = rng.choice(ESCALATION)
    twist = rng.choice(TWIST)
    hook = rng.choice(HOOK).format(s=situazione)
    scene = [f"Hook (0-2s): {hook}"]
    scene += [f"Scena {i}: {passo}." for i, passo in enumerate(scala, 1)]
    scene.append(f"Twist finale: {twist}.")
    titolo = hook.rstrip(".") + " 😱 #shorts"
    descrizione = (f"{caption}\n\nNuovo Short ogni giorno e video lungo ogni settimana.\n"
                   f"#shorts #comedy #storie #italia")
    return {"situazione": situazione, "hook": hook, "scene": scene,
            "caption": caption, "titolo": titolo, "descrizione": descrizione}


def calendario_settimana(rng=None):
    rng = rng or random.Random()
    oggi = date.today()
    giorni = []
    usate = rng.sample(SITUAZIONI, 7)
    for i, (situazione, caption) in enumerate(usate):
        giorni.append({"data": str(oggi + timedelta(days=i)),
                       "tipo": "Short", "situazione": situazione, "caption": caption})
    giorni.append({"data": str(oggi + timedelta(days=6)), "tipo": "Video lungo",
                   "situazione": "Storia lunga in capitoli dalle situazioni della settimana",
                   "caption": "Il video completo della settimana"})
    return giorni


CHECKLIST = [
    "Hook nei primi 2 secondi (momento forte + domanda a schermo)",
    "Premessa riconoscibile, escalation ogni ~5 secondi",
    "Frasi complete, narratore secco",
    "Caption Anton parola per parola animate, mai ferme",
    "Twist finale (madre/sorella/nonna)",
    "Titolo con curiosità, descrizione con caption taggabile",
    "Miniatura: espressione forte + massimo 3 parole (video lunghi)",
    "Approvazione finale prima di pubblicare",
]


def salva_progetto(idea):
    progetti = []
    if DATI.exists():
        progetti = json.loads(DATI.read_text(encoding="utf-8"))
    progetti.append({"data": str(date.today()), **idea})
    DATI.write_text(json.dumps(progetti, ensure_ascii=False, indent=2), encoding="utf-8")
    return len(progetti)


def interfaccia():
    import tkinter as tk
    from tkinter import messagebox, scrolledtext

    finestra = tk.Tk()
    finestra.title("YouTube Automation — ofc_aleV")
    finestra.geometry("760x640")

    testo = scrolledtext.ScrolledText(finestra, wrap="word", font=("Segoe UI", 11))
    testo.pack(fill="both", expand=True, padx=10, pady=10)
    stato = {"idea": None}

    def mostra(contenuto):
        testo.delete("1.0", "end")
        testo.insert("1.0", contenuto)

    def nuova_idea():
        idea = genera_idea()
        stato["idea"] = idea
        mostra("\n".join(idea["scene"]) +
               f"\n\nTitolo: {idea['titolo']}\n\nDescrizione:\n{idea['descrizione']}")

    def salva():
        if not stato["idea"]:
            messagebox.showinfo("YouTube Automation", "Genera prima un'idea.")
            return
        n = salva_progetto(stato["idea"])
        messagebox.showinfo("YouTube Automation", f"Idea salvata. Progetti totali: {n}")

    def settimana():
        righe = ["CALENDARIO PRIMA SETTIMANA", ""]
        for g in calendario_settimana():
            righe.append(f"{g['data']}  [{g['tipo']}]  {g['situazione']}")
        mostra("\n".join(righe))

    def checklist():
        mostra("CHECKLIST PRIMA DI PUBBLICARE\n\n" +
               "\n".join(f"☐ {voce}" for voce in CHECKLIST))

    def collega():
        try:
            import youtube_upload
            info = youtube_upload.canale_collegato()
            mostra(f"Collegato a YouTube ✅\n\nCanale: {info['nome']} ({info['handle']})\n"
                   f"Iscritti: {info['iscritti']}\n\nOra puoi usare 'Carica video'.")
        except Exception as errore:
            messagebox.showerror("Collegamento YouTube", str(errore))

    def carica():
        from tkinter import filedialog, simpledialog
        if not stato["idea"]:
            messagebox.showinfo("YouTube Automation",
                                "Genera prima un'idea: userò titolo e descrizione.")
            return
        percorso = filedialog.askopenfilename(
            title="Scegli il video da caricare",
            filetypes=[("Video", "*.mp4 *.mov *.mkv *.webm")])
        if not percorso:
            return
        quando = simpledialog.askstring(
            "Pubblicazione programmata",
            "Data/ora UTC facoltativa (es. 2026-12-15T18:00:00Z).\n"
            "Lascia vuoto per caricare privato subito:")
        try:
            import youtube_upload
            url = youtube_upload.carica_video(
                percorso, stato["idea"]["titolo"], stato["idea"]["descrizione"],
                pubblica_il=quando or None)
            mostra(f"Video caricato ✅\n\n{url}\n\n"
                   "Controllalo in YouTube Studio e rendilo pubblico quando sei pronto.")
        except Exception as errore:
            messagebox.showerror("Caricamento YouTube", str(errore))

    barra = tk.Frame(finestra)
    barra.pack(fill="x", padx=10, pady=(0, 10))
    for etichetta, azione in [
        ("🎬 Nuova idea", nuova_idea),
        ("💾 Salva idea", salva),
        ("📅 Settimana", settimana),
        ("✅ Checklist", checklist),
        ("🔌 Collega YouTube", collega),
        ("⬆ Carica video", carica),
        ("▶ Canale", lambda: webbrowser.open(CANALE)),
    ]:
        tk.Button(barra, text=etichetta, command=azione).pack(side="left", padx=4)

    mostra("Benvenuto in YouTube Automation.\n\n"
           "Premi 'Nuova idea' per generare uno Short completo:\n"
           "hook, escalation, twist, titolo e descrizione.\n\n"
           "Shorts ogni giorno, video lungo ogni settimana.\n"
           "Canale: ofc_aleV (@ofcaleV)")
    finestra.mainloop()


if __name__ == "__main__":
    if "--idea" in sys.argv:
        idea = genera_idea(random.Random(42))
        print("\n".join(idea["scene"]))
        print("\nTitolo:", idea["titolo"])
        print("\nDescrizione:\n" + idea["descrizione"])
    elif "--settimana" in sys.argv:
        for g in calendario_settimana(random.Random(42)):
            print(g["data"], f"[{g['tipo']}]", g["situazione"])
    else:
        interfaccia()
