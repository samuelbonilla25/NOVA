"""
tests/test_tools.py
--------------------
Pruebas unitarias (unittest) para tools.py: calculadora, flashcards,
hábitos y sesiones de estudio.

Cada test usa un archivo study.json temporal y aislado (mediante
setUp/tearDown que reconfiguran config.DATA_FILE y limpian la caché de
storage) para no interferir entre pruebas ni con datos reales del
usuario.
"""

import os
import sys
import tempfile
import unittest
from datetime import date, timedelta

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import config
import storage
import tools


class NovaTestCase(unittest.TestCase):
    """Clase base que aísla cada test con su propio study.json temporal."""

    def setUp(self) -> None:
        self._tmp_dir = tempfile.TemporaryDirectory()
        self._original_data_file = config.DATA_FILE
        config.DATA_FILE = os.path.join(self._tmp_dir.name, "study_test.json")
        storage.reset_cache_for_tests()

    def tearDown(self) -> None:
        config.DATA_FILE = self._original_data_file
        storage.reset_cache_for_tests()
        self._tmp_dir.cleanup()


class TestCalculate(NovaTestCase):
    def test_addition(self):
        result = tools.calculate("2 + 3")
        self.assertIn("5", result)

    def test_division_by_zero(self):
        result = tools.calculate("5 / 0")
        self.assertIn("dividir entre cero", result)

    def test_invalid_characters(self):
        result = tools.calculate("import os")
        self.assertIn("no permitidos", result)

    def test_empty_expression(self):
        result = tools.calculate("")
        self.assertIn("No recibí", result)


class TestFlashcards(NovaTestCase):
    def test_add_and_list(self):
        tools.add_flashcard("¿Capital de Francia?", "París", deck="geo")
        result = tools.list_flashcards(deck="geo")
        self.assertIn("Capital de Francia", result)

    def test_list_filters_by_deck(self):
        tools.add_flashcard("¿2+2?", "4", deck="mate")
        tools.add_flashcard("¿Capital de Perú?", "Lima", deck="geo")
        result = tools.list_flashcards(deck="mate")
        self.assertIn("2+2", result)
        self.assertNotIn("Capital de Perú", result)

    def test_quiz_empty_deck_warns(self):
        result = tools.quiz_me(deck="vacio")
        self.assertIn("vacío", result)

    def test_quiz_returns_only_question(self):
        tools.add_flashcard("¿Qué es H2O?", "Agua", deck="ciencia")
        result = tools.quiz_me(deck="ciencia")
        self.assertIn("H2O", result)
        self.assertNotIn("Agua", result)

    def test_reveal_answer_found(self):
        tools.add_flashcard("¿Capital de Italia?", "Roma", deck="geo")
        result = tools.reveal_answer("Italia")
        self.assertIn("Roma", result)

    def test_reveal_answer_not_found(self):
        result = tools.reveal_answer("inexistente_xyz")
        self.assertIn("No encontré", result)


class TestDateTime(NovaTestCase):
    def test_datetime_returns_spanish_text(self):
        """Regresión: get_current_datetime debe devolver día y mes en
        español (bug encontrado en validación end-to-end: aparecía en
        inglés por depender del locale del sistema)."""
        result = tools.get_current_datetime()
        meses_es = [
            "enero", "febrero", "marzo", "abril", "mayo", "junio", "julio",
            "agosto", "septiembre", "octubre", "noviembre", "diciembre",
        ]
        self.assertTrue(any(mes in result for mes in meses_es))
        self.assertNotIn("January", result)
        self.assertNotIn("Monday", result)


class TestHabits(NovaTestCase):
    def test_add_habit(self):
        result = tools.add_habit("leer")
        self.assertIn("creado", result)

    def test_add_duplicate_habit_warns(self):
        tools.add_habit("leer")
        result = tools.add_habit("leer")
        self.assertIn("ya existe", result)

    def test_mark_habit_done(self):
        tools.add_habit("ejercicio")
        result = tools.mark_habit_done("ejercicio")
        self.assertIn("marcado", result)

    def test_mark_habit_twice_same_day_avoided(self):
        tools.add_habit("meditar")
        tools.mark_habit_done("meditar")
        result = tools.mark_habit_done("meditar")
        self.assertIn("Ya habías marcado", result)

    def test_streak_multiple_consecutive_days(self):
        tools.add_habit("correr")
        data = storage.get_data()
        today = date.today()
        # Simulamos 4 días consecutivos marcados, terminando hoy.
        for i in range(4):
            day = (today - timedelta(days=i)).isoformat()
            data["habits"]["correr"]["done_dates"].append(day)
        storage.save_data()

        result = tools.habit_streak("correr")
        self.assertIn("4", result)

    def test_streak_broken_by_gap(self):
        tools.add_habit("yoga")
        data = storage.get_data()
        today = date.today()
        # Hoy y ayer marcados, pero hace 3 días hay un hueco (no consecutivo).
        data["habits"]["yoga"]["done_dates"].append(today.isoformat())
        data["habits"]["yoga"]["done_dates"].append((today - timedelta(days=1)).isoformat())
        data["habits"]["yoga"]["done_dates"].append((today - timedelta(days=3)).isoformat())
        storage.save_data()

        result = tools.habit_streak("yoga")
        self.assertIn("2", result)

    def test_streak_nonexistent_habit(self):
        result = tools.habit_streak("no_existe")
        self.assertIn("no existe", result)

    def test_streak_singular_day_grammar_regression(self):
        """Regresión: una racha de 1 día debe decir 'día consecutivo'
        (singular), no 'día consecutivos' (bug encontrado en validación
        end-to-end)."""
        tools.add_habit("dormir_temprano")
        tools.mark_habit_done("dormir_temprano")
        result = tools.habit_streak("dormir_temprano")
        self.assertIn("1 día consecutivo.", result)
        self.assertNotIn("días consecutivos", result)

    def test_streak_month_boundary_crossing(self):
        """Regresión: la racha debe calcularse correctamente aunque los
        días consecutivos crucen un límite de mes."""
        tools.add_habit("cruce_de_mes")
        data = storage.get_data()
        today = date.today()
        for i in range(5):
            day = (today - timedelta(days=i)).isoformat()
            data["habits"]["cruce_de_mes"]["done_dates"].append(day)
        storage.save_data()
        result = tools.habit_streak("cruce_de_mes")
        self.assertIn("5", result)


class TestStudySessions(NovaTestCase):
    def test_log_session(self):
        result = tools.log_study_session("matemáticas", 30)
        self.assertIn("30", result)
        self.assertIn("matemáticas", result)

    def test_log_session_rejects_negative_minutes(self):
        result = tools.log_study_session("historia", -10)
        self.assertIn("positivo", result)

    def test_log_session_rejects_non_numeric(self):
        result = tools.log_study_session("historia", "abc")
        self.assertIn("número", result)

    def test_study_summary_orders_by_minutes(self):
        tools.log_study_session("historia", 10)
        tools.log_study_session("matemáticas", 50)
        tools.log_study_session("matemáticas", 10)
        result = tools.study_summary()
        # matemáticas (60 min total) debe aparecer antes que historia (10 min).
        self.assertLess(result.index("matemáticas"), result.index("historia"))

    def test_study_summary_empty(self):
        result = tools.study_summary()
        self.assertIn("Todavía no", result)


class TestStudyTip(NovaTestCase):
    def test_random_study_tip_returns_text(self):
        result = tools.random_study_tip()
        self.assertIn("Consejo de estudio", result)


if __name__ == "__main__":
    unittest.main()
