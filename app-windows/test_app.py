#!/usr/bin/env python3
"""Test anti-ripetizione per app.py (solo libreria standard).

Esecuzione:  python -m unittest test_app -v
"""
import json
import random
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import app


class BaseAntiRipetizione(unittest.TestCase):
    """Liste ridotte e file di stato in una directory temporanea."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        cartella = Path(self.tmp.name)
        patcher = mock.patch.multiple(
            app,
            SITUAZIONI=[(f"situazione {i}", f"caption {i}") for i in range(8)],
            ESCALATION=[["passo a", "passo b"]],
            TWIST=["twist uno", "twist due"],
            HOOK=["Hook con {s}."],
            DATI=cartella / "progetti.json",
            STORICO=cartella / "storico.json",
        )
        patcher.start()
        self.addCleanup(patcher.stop)
        self.addCleanup(self.tmp.cleanup)
        self.cartella = cartella

    def chiave_idea(self, idea):
        c = idea["combinazione"]
        return (c["situazione"], c["escalation"], c["twist"], c["hook"])


class TestGenerazione(BaseAntiRipetizione):
    def test_nessuna_ripetizione_fino_a_esaurimento(self):
        rng = random.Random(1)
        chiavi = [self.chiave_idea(app.genera_idea(rng))
                  for _ in range(app.totale_combinazioni())]
        self.assertEqual(len(chiavi), len(set(chiavi)))
        self.assertEqual(app.combinazioni_rimanenti(), 0)

    def test_nuovo_ciclo_senza_ripetizione_immediata(self):
        rng = random.Random(2)
        chiavi = [self.chiave_idea(app.genera_idea(rng))
                  for _ in range(app.totale_combinazioni())]
        prima_del_nuovo_ciclo = self.chiave_idea(app.genera_idea(rng))
        self.assertNotEqual(prima_del_nuovo_ciclo, chiavi[-1])
        self.assertEqual(app.riepilogo_storico()["ciclo"], 2)

    def test_anteprima_non_registra(self):
        app.genera_idea(random.Random(3), registra=False)
        self.assertFalse(app.STORICO.exists())
        self.assertEqual(app.combinazioni_rimanenti(),
                         app.totale_combinazioni())

    def test_progetti_salvati_contano_come_usati(self):
        idea = app.genera_idea(random.Random(4), registra=False)
        app.salva_progetto(idea)
        self.assertEqual(app.combinazioni_rimanenti(),
                         app.totale_combinazioni() - 1)
        rng = random.Random(5)
        chiavi = {self.chiave_idea(app.genera_idea(rng))
                  for _ in range(app.totale_combinazioni() - 1)}
        self.assertNotIn(self.chiave_idea(idea), chiavi)

    def test_vecchio_progetto_senza_indici_ricostruito(self):
        # Formato precedente: solo testi, nessun indice numerico.
        vecchio = {
            "data": "2026-12-14",
            "situazione": "situazione 0",
            "hook": "Hook con situazione 0.",
            "scene": ["Hook (0-2s): Hook con situazione 0.",
                      "Scena 1: passo a.", "Scena 2: passo b.",
                      "Twist finale: twist uno."],
            "caption": "caption 0", "titolo": "x", "descrizione": "y",
        }
        app.DATI.write_text(json.dumps([vecchio]), encoding="utf-8")
        self.assertEqual(app.combinazioni_rimanenti(),
                         app.totale_combinazioni() - 1)

    def test_persistenza_storico(self):
        app.genera_idea(random.Random(6))
        dati = json.loads(app.STORICO.read_text(encoding="utf-8"))
        self.assertEqual(len(dati["combinazioni"]), 1)
        self.assertEqual(app.riepilogo_storico()["registrate"], 1)

    def test_azzera_storico(self):
        app.genera_idea(random.Random(7))
        app.azzera_storico()
        self.assertEqual(app.combinazioni_rimanenti(),
                         app.totale_combinazioni())


class TestCalendario(BaseAntiRipetizione):
    def shorts(self, rng):
        return [g for g in app.calendario_settimana(rng)
                if g["tipo"] == "Short"]

    def test_nessun_duplicato_nella_settimana(self):
        for seme in range(20):
            situazioni = [g["situazione"]
                          for g in self.shorts(random.Random(seme))]
            self.assertEqual(len(situazioni), 7)
            self.assertEqual(len(set(situazioni)), 7)

    def test_esclude_situazioni_usate_di_recente(self):
        # 3 situazioni già usate: restano 5 mai usate, quindi la
        # settimana deve includerle tutte e riusare solo 2 vecchie,
        # le meno recenti.
        for i in range(3):
            app.salva_progetto({"situazione": f"situazione {i}"})
        situazioni = {g["situazione"]
                      for g in self.shorts(random.Random(8))}
        mai_usate = {f"situazione {i}" for i in range(3, 8)}
        self.assertTrue(mai_usate.issubset(situazioni))
        riusate = situazioni - mai_usate
        self.assertEqual(riusate, {"situazione 0", "situazione 1"})


class TestFileCorrotti(BaseAntiRipetizione):
    def test_storico_corrotto_non_blocca(self):
        app.STORICO.write_text("{non è json", encoding="utf-8")
        idea = app.genera_idea(random.Random(9))
        self.assertIn("situazione", idea)
        self.assertTrue(list(self.cartella.glob("storico.json*.bak")))

    def test_progetti_corrotto_non_blocca(self):
        app.DATI.write_text("][", encoding="utf-8")
        self.assertEqual(app.salva_progetto({"situazione": "situazione 0"}), 1)
        self.assertTrue(list(self.cartella.glob("progetti.json*.bak")))


if __name__ == "__main__":
    unittest.main()
