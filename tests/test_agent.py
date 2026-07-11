"""
tests/test_agent.py
--------------------
Pruebas unitarias (unittest) para agent.py: principalmente la
extracción de slots vía regex, incluyendo un test de regresión para un
bug encontrado en la validación end-to-end.
"""

import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import config
import storage
from agent import Agent


class TestAgentSlotExtraction(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp_dir = tempfile.TemporaryDirectory()
        self._original_data_file = config.DATA_FILE
        config.DATA_FILE = os.path.join(self._tmp_dir.name, "study_test.json")
        storage.reset_cache_for_tests()
        self.agent = Agent()

    def tearDown(self) -> None:
        config.DATA_FILE = self._original_data_file
        storage.reset_cache_for_tests()
        self._tmp_dir.cleanup()

    def test_add_flashcard_with_tarjeta_de_deck_regression(self):
        """Regresión: 'agrega una tarjeta de [mazo]: pregunta | respuesta'
        debe guardar la tarjeta en el mazo indicado, no en 'general'
        (bug encontrado en validación end-to-end)."""
        self.agent.respond(
            "agrega una tarjeta de geografía: ¿capital de Perú? | Lima"
        )
        result = self.agent.respond("tarjetas de geografía")
        self.assertIn("capital de Perú", result)
        self.assertNotIn("no tiene flashcards", result)

    def test_add_flashcard_default_deck_still_works(self):
        self.agent.respond("crea una flashcard: ¿2+2? | 4")
        result = self.agent.respond("mis flashcards")
        self.assertIn("2+2", result)


if __name__ == "__main__":
    unittest.main()
