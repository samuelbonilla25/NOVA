"""
tests/test_intents.py
----------------------
Pruebas unitarias (unittest) para intents.py: verifica que cada frase
de ejemplo del enunciado devuelva la intención correcta y que un
mensaje sin sentido devuelva None.
"""

import os
import sys
import unittest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import intents


class TestIntentDetection(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        intents.setup_default_intents()

    def test_datetime(self):
        self.assertEqual(intents.detect_intent("¿qué hora es?"), "datetime")
        self.assertEqual(intents.detect_intent("qué fecha es hoy"), "datetime")

    def test_calculate_with_keyword(self):
        self.assertEqual(intents.detect_intent("calcula 12 * 7"), "calculate")
        self.assertEqual(intents.detect_intent("cuánto es 5 + 5"), "calculate")

    def test_calculate_loose_expression(self):
        self.assertEqual(intents.detect_intent("8 + 4"), "calculate")

    def test_add_flashcard(self):
        self.assertEqual(
            intents.detect_intent("crea una flashcard: ¿capital de Francia? | París"),
            "add_flashcard",
        )
        self.assertEqual(
            intents.detect_intent("agrega una tarjeta de geografía: ¿capital de Perú? | Lima"),
            "add_flashcard",
        )

    def test_list_flashcards(self):
        self.assertEqual(intents.detect_intent("mis flashcards"), "list_flashcards")
        self.assertEqual(intents.detect_intent("tarjetas de historia"), "list_flashcards")

    def test_quiz_me(self):
        self.assertEqual(intents.detect_intent("tómame un quiz de geografía"), "quiz_me")
        self.assertEqual(intents.detect_intent("hazme una pregunta"), "quiz_me")

    def test_reveal_answer(self):
        self.assertEqual(
            intents.detect_intent("cuál es la respuesta de fotosíntesis"),
            "reveal_answer",
        )
        self.assertEqual(intents.detect_intent("revela la respuesta"), "reveal_answer")

    def test_add_habit(self):
        self.assertEqual(
            intents.detect_intent("quiero seguir el hábito: leer"), "add_habit"
        )
        self.assertEqual(intents.detect_intent("crea el hábito ejercicio"), "add_habit")

    def test_mark_habit_done(self):
        self.assertEqual(intents.detect_intent("hoy hice ejercicio"), "mark_habit_done")
        self.assertEqual(intents.detect_intent("marca el hábito leer"), "mark_habit_done")

    def test_habit_streak(self):
        self.assertEqual(intents.detect_intent("cuál es mi racha de leer"), "habit_streak")
        self.assertEqual(intents.detect_intent("racha de ejercicio"), "habit_streak")

    def test_log_study_session(self):
        self.assertEqual(
            intents.detect_intent("estudié matemáticas por 30 minutos"),
            "log_study_session",
        )
        self.assertEqual(
            intents.detect_intent("registra sesión de estudio: historia, 45"),
            "log_study_session",
        )

    def test_study_summary(self):
        self.assertEqual(intents.detect_intent("resumen de estudio"), "study_summary")
        self.assertEqual(intents.detect_intent("cuánto he estudiado"), "study_summary")

    def test_random_study_tip(self):
        self.assertEqual(intents.detect_intent("consejo de estudio"), "random_study_tip")
        self.assertEqual(intents.detect_intent("dame un tip para estudiar"), "random_study_tip")

    def test_help(self):
        self.assertEqual(intents.detect_intent("ayuda"), "help")

    def test_greeting(self):
        self.assertEqual(intents.detect_intent("hola"), "greeting")

    def test_nonsense_returns_none(self):
        self.assertIsNone(intents.detect_intent("asdkjfh qwoeiru zzz"))
        self.assertIsNone(intents.detect_intent(""))


if __name__ == "__main__":
    unittest.main()
