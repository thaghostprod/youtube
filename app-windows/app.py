#!/usr/bin/env python3
"""YouTube Automation — app desktop per Windows (e macOS/Linux).

Genera idee Shorts/video lunghi con la formula della serie, crea
sceneggiature, titoli, descrizioni e checklist di pubblicazione.
Nessuna dipendenza esterna: solo Python standard + Tkinter.

Avvio:  python app.py
CLI:    python app.py --idea        (stampa un'idea senza interfaccia)
        python app.py --settimana   (calendario settimanale)
        python app.py --storico     (riepilogo anti-ripetizione)
        python app.py --azzera-storico
"""
import json
import random
import sys
import webbrowser
from datetime import date, timedelta
from pathlib import Path

BASE = Path(__file__).resolve().parent
DATI = BASE / "progetti.json"
STORICO = BASE / "storico.json"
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


# ---------------------------------------------------------------------------
# Anti-ripetizione
#
# Ogni idea è una combinazione (situazione, escalation, twist, hook):
# con le liste attuali sono 12 x 3 x 4 x 3 = 432 combinazioni.
# Le combinazioni generate vengono registrate in storico.json e non
# vengono riproposte finché non sono state usate tutte. Anche le idee
# già salvate in progetti.json contano come usate. A esaurimento parte
# un nuovo ciclo, evitando di ripetere subito l'ultima combinazione.
# ---------------------------------------------------------------------------

def _avvisa(messaggio):
    print(f"Attenzione: {messaggio}", file=sys.stderr)


def _backup_file_corrotto(percorso):
    """Sposta un file JSON illeggibile in .bak e avvisa. Non solleva."""
    try:
        backup = percorso.with_suffix(percorso.suffix + ".bak")
        if backup.exists():
            backup = percorso.with_suffix(
                percorso.suffix + f".{date.today().isoformat()}.bak")
        percorso.replace(backup)
        _avvisa(f"{percorso.name} era illeggibile: salvato come "
                f"{backup.name}, riparto da zero.")
    except OSError as errore:
        _avvisa(f"{percorso.name} illeggibile e backup non riuscito: {errore}")


def _leggi_json(percorso, predefinito):
    """Legge un JSON in modo tollerante: file assente o corrotto = default."""
    if not percorso.exists():
        return predefinito
    try:
        return json.loads(percorso.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        _backup_file_corrotto(percorso)
        return predefinito


def _scrivi_json(percorso, dati):
    """Scrittura atomica: file temporaneo + sostituzione."""
    temporaneo = percorso.with_suffix(percorso.suffix + ".tmp")
    temporaneo.write_text(json.dumps(dati, ensure_ascii=False, indent=2),
                          encoding="utf-8")
    temporaneo.replace(percorso)


def _storico_vuoto():
    return {"ciclo": 1, "combinazioni": [], "ultima": None,
            "progetti_al_reset": []}


def _carica_storico():
    dati = _leggi_json(STORICO, None)
    if not isinstance(dati, dict) or not isinstance(dati.get("combinazioni"), list):
        if dati is not None:
            _backup_file_corrotto(STORICO)
        return _storico_vuoto()
    storico = _storico_vuoto()
    storico.update({k: dati[k] for k in storico if k in dati})
    if not isinstance(storico["progetti_al_reset"], list):
        storico["progetti_al_reset"] = []
    return storico


def _salva_storico(storico):
    try:
        _scrivi_json(STORICO, storico)
    except OSError as errore:
        _avvisa(f"impossibile salvare {STORICO.name}: {errore}")


def _chiave(voce):
    """Chiave di combinazione da una voce di storico/progetto, o None."""
    if not isinstance(voce, dict):
        return None
    if isinstance(voce.get("combinazione"), dict):
        voce = {**voce, **voce["combinazione"]}
    situazione = voce.get("situazione")
    if situazione not in [nome for nome, _ in SITUAZIONI]:
        return None
    indici = []
    for campo, lista in (("escalation", ESCALATION), ("twist", TWIST),
                         ("hook", HOOK)):
        valore = voce.get(campo)
        if campo == "hook" and not isinstance(valore, int):
            valore = voce.get("hook_indice")
        if isinstance(valore, int) and 0 <= valore < len(lista):
            indici.append(valore)
        else:
            indici.append(None)
    # Ricostruzione tollerante dai campi testuali dei vecchi progetti.
    scene = voce.get("scene") or []
    testo_scene = "\n".join(str(riga) for riga in scene)
    if indici[0] is None and testo_scene:
        for i, scala in enumerate(ESCALATION):
            if scala and all(passo in testo_scene for passo in scala):
                indici[0] = i
                break
    if indici[1] is None and testo_scene:
        for i, twist in enumerate(TWIST):
            if twist in testo_scene:
                indici[1] = i
                break
    if indici[2] is None and voce.get("hook"):
        for i, modello in enumerate(HOOK):
            if modello.format(s=situazione) == voce["hook"]:
                indici[2] = i
                break
    if any(i is None for i in indici):
        return None
    return (situazione, indici[0], indici[1], indici[2])


def _progetti_salvati():
    dati = _leggi_json(DATI, [])
    return dati if isinstance(dati, list) else []


def _chiavi_progetti():
    chiavi = []
    for progetto in _progetti_salvati():
        chiave = _chiave(progetto)
        if chiave and chiave not in chiavi:
            chiavi.append(chiave)
    return chiavi


def _tutte_le_combinazioni():
    return [(situazione, e, t, h)
            for situazione, _ in SITUAZIONI
            for e in range(len(ESCALATION))
            for t in range(len(TWIST))
            for h in range(len(HOOK))]


def _chiavi_usate(storico):
    """Combinazioni usate nel ciclo corrente (storico + progetti salvati).

    I progetti già presenti al momento dell'ultimo reset del ciclo non
    contano più, altrimenti il nuovo ciclo non potrebbe mai ripartire.
    """
    ignorate = {tuple(c) for c in storico.get("progetti_al_reset", [])
                if isinstance(c, list) and len(c) == 4}
    usate = {c for c in _chiavi_progetti() if c not in ignorate}
    for voce in storico["combinazioni"]:
        chiave = _chiave(voce)
        if chiave:
            usate.add(chiave)
    return usate


def totale_combinazioni():
    return len(_tutte_le_combinazioni())


def combinazioni_rimanenti():
    storico = _carica_storico()
    return max(0, totale_combinazioni() - len(
        _chiavi_usate(storico) & set(_tutte_le_combinazioni())))


def riepilogo_storico():
    storico = _carica_storico()
    return {"ciclo": storico.get("ciclo", 1),
            "registrate": len(storico["combinazioni"]),
            "usate": totale_combinazioni() - combinazioni_rimanenti(),
            "rimanenti": combinazioni_rimanenti(),
            "totale": totale_combinazioni()}


def azzera_storico():
    """Cancella lo storico: tutte le combinazioni tornano disponibili.

    Le idee salvate in progetti.json continuano a contare come usate.
    """
    _salva_storico(_storico_vuoto())


def _nuovo_ciclo(storico):
    ultima = _chiave(storico.get("ultima") or {})
    if ultima is None and storico["combinazioni"]:
        ultima = _chiave(storico["combinazioni"][-1])
    if ultima is None:
        chiavi = _chiavi_progetti()
        ultima = chiavi[-1] if chiavi else None
    nuovo = _storico_vuoto()
    nuovo["ciclo"] = int(storico.get("ciclo", 1)) + 1
    nuovo["ultima"] = ({"situazione": ultima[0], "escalation": ultima[1],
                        "twist": ultima[2], "hook": ultima[3]}
                       if ultima else None)
    nuovo["progetti_al_reset"] = [list(c) for c in _chiavi_progetti()]
    return nuovo, ultima


def genera_idea(rng=None, registra=True):
    """Genera un'idea mai usata in questo ciclo e la registra.

    Con registra=False è una semplice anteprima: lo storico non cambia.
    """
    rng = rng or random.Random()
    storico = _carica_storico()
    tutte = _tutte_le_combinazioni()
    disponibili = [c for c in tutte if c not in _chiavi_usate(storico)]
    if not disponibili:
        storico, ultima = _nuovo_ciclo(storico)
        disponibili = [c for c in tutte if c != ultima] or list(tutte)
        if registra:
            _salva_storico(storico)
    situazione, e, t, h = rng.choice(disponibili)
    caption = dict(SITUAZIONI)[situazione]
    scala, twist = ESCALATION[e], TWIST[t]
    hook = HOOK[h].format(s=situazione)
    scene = [f"Hook (0-2s): {hook}"]
    scene += [f"Scena {i}: {passo}." for i, passo in enumerate(scala, 1)]
    scene.append(f"Twist finale: {twist}.")
    titolo = hook.rstrip(".") + " 😱 #shorts"
    descrizione = (f"{caption}\n\nNuovo Short ogni giorno e video lungo ogni settimana.\n"
                   f"#shorts #comedy #storie #italia")
    if registra:
        voce = {"situazione": situazione, "escalation": e, "twist": t,
                "hook": h, "data": str(date.today())}
        storico["combinazioni"].append(voce)
        storico["ultima"] = voce
        _salva_storico(storico)
    return {"situazione": situazione, "hook": hook, "scene": scene,
            "caption": caption, "titolo": titolo, "descrizione": descrizione,
            "escalation": e, "twist": t, "hook_indice": h,
            "combinazione": {"situazione": situazione, "escalation": e,
                             "twist": t, "hook": h}}


def _situazioni_per_recenza():
    """Situazioni ordinate dalla meno recente alla più recente.

    Conta sia le idee salvate in progetti.json sia lo storico.
    Le situazioni mai usate non compaiono nella lista.
    """
    sequenza = []
    for progetto in _progetti_salvati():
        if isinstance(progetto, dict) and progetto.get("situazione"):
            sequenza.append(progetto["situazione"])
    for voce in _carica_storico()["combinazioni"]:
        if isinstance(voce, dict) and voce.get("situazione"):
            sequenza.append(voce["situazione"])
    ultima_posizione = {}
    for i, situazione in enumerate(sequenza):
        ultima_posizione[situazione] = i
    return sorted(ultima_posizione, key=ultima_posizione.get)


def calendario_settimana(rng=None):
    """7 Shorts senza duplicati, evitando le situazioni già usate.

    Se le situazioni mai usate sono meno di 7, si riusano le meno
    recenti. Il calendario è un'anteprima: non registra nulla.
    """
    rng = rng or random.Random()
    oggi = date.today()
    usate_recenti = _situazioni_per_recenza()
    mai_usate = [s for s in SITUAZIONI if s[0] not in usate_recenti]
    rng.shuffle(mai_usate)
    scelte = mai_usate[:7]
    if len(scelte) < 7:
        per_nome = dict(SITUAZIONI)
        for nome in usate_recenti:  # dalla meno recente
            if len(scelte) >= 7:
                break
            if nome in per_nome:
                scelte.append((nome, per_nome[nome]))
    rng.shuffle(scelte)
    giorni = []
    for i, (situazione, caption) in enumerate(scelte):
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
    progetti = _progetti_salvati()
    progetti.append({"data": str(date.today()), **idea})
    _scrivi_json(DATI, progetti)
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
    etichetta_storico = tk.Label(finestra, font=("Segoe UI", 10))
    etichetta_storico.pack(fill="x", padx=10)

    def aggiorna_storico():
        r = riepilogo_storico()
        etichetta_storico.config(
            text=f"Anti-ripetizione: {r['rimanenti']} combinazioni nuove "
                 f"su {r['totale']} (ciclo {r['ciclo']})")

    def mostra(contenuto):
        testo.delete("1.0", "end")
        testo.insert("1.0", contenuto)

    def nuova_idea():
        idea = genera_idea()
        stato["idea"] = idea
        mostra("\n".join(idea["scene"]) +
               f"\n\nTitolo: {idea['titolo']}\n\nDescrizione:\n{idea['descrizione']}")
        aggiorna_storico()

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

    def azzera():
        if messagebox.askyesno(
                "Azzera storico",
                "Azzerare lo storico anti-ripetizione?\n"
                "Le combinazioni generate torneranno disponibili. "
                "Le idee salvate in progetti.json restano e contano "
                "ancora come usate."):
            azzera_storico()
            aggiorna_storico()
            messagebox.showinfo("YouTube Automation", "Storico azzerato.")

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
        ("♻ Azzera storico", azzera),
    ]:
        tk.Button(barra, text=etichetta, command=azione).pack(side="left", padx=4)

    mostra("Benvenuto in YouTube Automation.\n\n"
           "Premi 'Nuova idea' per generare uno Short completo:\n"
           "hook, escalation, twist, titolo e descrizione.\n\n"
           "Shorts ogni giorno, video lungo ogni settimana.\n"
           "Canale: ofc_aleV (@ofcaleV)")
    aggiorna_storico()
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
    elif "--storico" in sys.argv:
        r = riepilogo_storico()
        print(f"Ciclo {r['ciclo']}: {r['usate']} combinazioni usate, "
              f"{r['rimanenti']} nuove rimaste su {r['totale']} "
              f"({r['registrate']} registrate in storico.json).")
    elif "--azzera-storico" in sys.argv:
        azzera_storico()
        print("Storico azzerato: le combinazioni generate tornano disponibili.")
    else:
        interfaccia()
