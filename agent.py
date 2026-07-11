"""
agent.py
--------
Clase Agent: el cerebro de Nova.

- Mantiene un historial de la conversación en memoria (RAM).
- Usa intents.py para detectar la intención de cada mensaje.
- Extrae "slots" (datos) del texto libre con regex: pregunta/respuesta
  de flashcard, nombre de hábito o materia, minutos estudiados,
  expresiones matemáticas.
- Despacha cada intención a un handler mediante un diccionario
  (name -> método), nunca con cadenas de if/elif.
- Persiste en study.json a través de tools.py/storage.py cuando
  corresponde.
- Registra actividad con el módulo logging.
"""

import logging
import re
from typing import Callable, Dict, List, Optional

import config
import intents
import prompts
import storage
import tools

logger = logging.getLogger(config.ASSISTANT_NAME)


def configure_logging() -> None:
    """Configura el logging de la aplicación (consola + archivo)."""
    level = getattr(logging, config.LOG_LEVEL, logging.INFO)
    logger.setLevel(level)
    if logger.handlers:
        # Evita duplicar handlers si configure_logging() se llama más de una vez.
        return

    formatter = logging.Formatter(
        "%(asctime)s [%(levelname)s] %(name)s: %(message)s"
    )

    file_handler = logging.FileHandler(config.LOG_FILE, encoding="utf-8")
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)


class Agent:
    """Agente conversacional de Nova basado en reglas."""

    def __init__(self) -> None:
        intents.setup_default_intents()
        configure_logging()
        self.history: List[Dict[str, str]] = []
        # Diccionario de despacho: nombre de intención -> handler.
        self._handlers: Dict[str, Callable[[str], str]] = {
            "datetime": self._handle_datetime,
            "calculate": self._handle_calculate,
            "add_flashcard": self._handle_add_flashcard,
            "list_flashcards": self._handle_list_flashcards,
            "quiz_me": self._handle_quiz_me,
            "reveal_answer": self._handle_reveal_answer,
            "add_habit": self._handle_add_habit,
            "mark_habit_done": self._handle_mark_habit_done,
            "habit_streak": self._handle_habit_streak,
            "log_study_session": self._handle_log_study_session,
            "study_summary": self._handle_study_summary,
            "random_study_tip": self._handle_random_study_tip,
            "help": self._handle_help,
            "greeting": self._handle_greeting,
        }
        logger.info("Agent inicializado con %d intenciones registradas.",
                    len(intents.registered_intents()))

    # -------------------------------------------------------------
    # Punto de entrada público
    # -------------------------------------------------------------

    def respond(self, text: str) -> str:
        """Procesa un mensaje del usuario y devuelve la respuesta de Nova."""
        text = text or ""
        self._remember("user", text)

        intent_name = intents.detect_intent(text)
        logger.info("Mensaje: %r -> intención detectada: %s", text, intent_name)

        handler = self._handlers.get(intent_name) if intent_name else None
        if handler is None:
            response = prompts.FALLBACK_MESSAGE
        else:
            try:
                response = handler(text)
            except Exception as exc:  # nunca debe romper el loop principal
                logger.error("Error manejando intención %s: %s", intent_name, exc)
                response = "Ocurrió un error procesando tu mensaje."

        self._remember("nova", response)
        return response

    # -------------------------------------------------------------
    # Historial en memoria
    # -------------------------------------------------------------

    def _remember(self, role: str, text: str) -> None:
        self.history.append({"role": role, "text": text})
        if len(self.history) > config.MAX_HISTORY:
            self.history = self.history[-config.MAX_HISTORY:]

    # -------------------------------------------------------------
    # Extracción de slots con regex
    # -------------------------------------------------------------

    @staticmethod
    def _extract_flashcard_slots(text: str) -> Optional[Dict[str, str]]:
        """Extrae deck (opcional), pregunta y respuesta de un mensaje tipo
        'crea una flashcard de [deck]: pregunta | respuesta'."""
        match = re.search(r"[:]\s*(.+?)\s*\|\s*(.+)", text)
        if not match:
            return None
        question, answer = match.group(1).strip(), match.group(2).strip()

        deck_match = re.search(
            r"(?:mazo|deck|tarjeta|tarjetas|flashcard|flashcards)\s+(?:de\s+)?([\wáéíóúñ]+)",
            text, re.IGNORECASE,
        )
        deck = deck_match.group(1) if deck_match else config.DEFAULT_DECK
        return {"question": question, "answer": answer, "deck": deck}

    @staticmethod
    def _extract_deck_name(text: str) -> Optional[str]:
        """Extrae el nombre de un mazo de frases como 'tarjetas de historia'
        o 'quiz de matemáticas'."""
        match = re.search(
            r"(?:mazo|deck|tarjetas|flashcards|quiz)\s+(?:de\s+)?([\wáéíóúñ]+)",
            text, re.IGNORECASE,
        )
        if match:
            candidate = match.group(1).strip().lower()
            if candidate not in ("un", "una", "el", "la"):
                return candidate
        return None

    @staticmethod
    def _extract_habit_name(text: str) -> Optional[str]:
        """Extrae el nombre de un hábito de frases como 'crea el hábito
        leer', 'hoy hice ejercicio', 'racha de meditar'."""
        patterns = [
            r"h[aá]bito\s+(?:de\s+)?(.+)",
            r"racha\s+de\s+(.+)",
            r"hoy hice\s+(.+)",
            r"ya hice\s+(.+)",
            r"marca(?:r)?\s+(?:el\s+h[aá]bito\s+)?(.+)",
            r"complet[eé]\s+(?:el\s+h[aá]bito\s+)?(.+)",
        ]
        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                name = match.group(1).strip().strip(".").strip()
                # Limpieza de palabras de relleno finales como "hoy".
                name = re.sub(r"\bhoy\b", "", name, flags=re.IGNORECASE).strip()
                if name:
                    return name
        return None

    @staticmethod
    def _extract_study_session(text: str) -> Optional[Dict[str, str]]:
        """Extrae materia y minutos de frases como 'estudié matemáticas por
        30 minutos' o 'registra sesión de estudio: historia, 45'."""
        match = re.search(
            r"estudi[eé]\s+(.+?)\s+por\s+(\d+)\s*min", text, re.IGNORECASE
        )
        if match:
            return {"subject": match.group(1).strip(), "minutes": match.group(2)}

        match = re.search(
            r"sesi[oó]n de estudio\s*:?\s*(.+?)\s*,\s*(\d+)", text, re.IGNORECASE
        )
        if match:
            return {"subject": match.group(1).strip(), "minutes": match.group(2)}

        return None

    @staticmethod
    def _extract_math_expression(text: str) -> str:
        """Extrae la expresión matemática de un mensaje, ya sea después de
        'calcula'/'cuánto es' o como número-operador-número suelto."""
        match = re.search(r"(?:calcula|cuánto es|cuanto es|resuelve)\s+(.+)", text, re.IGNORECASE)
        if match:
            return match.group(1).strip().rstrip("?").strip()

        match = re.search(r"[\d\.\s\+\-\*/\(\)%]+", text)
        if match:
            return match.group(0).strip()

        return text.strip()

    @staticmethod
    def _extract_question_fragment(text: str) -> str:
        """Extrae el fragmento de pregunta de frases como 'cuál es la
        respuesta de fotosíntesis' o 'revela la respuesta de X'."""
        match = re.search(
            r"respuesta de\s+(.+)", text, re.IGNORECASE
        )
        if match:
            return match.group(1).strip().rstrip("?").strip()
        return text.strip()

    # -------------------------------------------------------------
    # Handlers (uno por intención), despachados vía diccionario
    # -------------------------------------------------------------

    def _handle_datetime(self, text: str) -> str:
        return tools.get_current_datetime()

    def _handle_calculate(self, text: str) -> str:
        expression = self._extract_math_expression(text)
        return tools.calculate(expression)

    def _handle_add_flashcard(self, text: str) -> str:
        slots = self._extract_flashcard_slots(text)
        if not slots:
            return (
                "Para crear una flashcard usa el formato: "
                "'crea una flashcard: pregunta | respuesta'."
            )
        return tools.add_flashcard(
            question=slots["question"], answer=slots["answer"], deck=slots["deck"]
        )

    def _handle_list_flashcards(self, text: str) -> str:
        deck = self._extract_deck_name(text)
        return tools.list_flashcards(deck=deck)

    def _handle_quiz_me(self, text: str) -> str:
        deck = self._extract_deck_name(text) or config.DEFAULT_DECK
        return tools.quiz_me(deck=deck)

    def _handle_reveal_answer(self, text: str) -> str:
        fragment = self._extract_question_fragment(text)
        return tools.reveal_answer(question_fragment=fragment)

    def _handle_add_habit(self, text: str) -> str:
        name = self._extract_habit_name(text)
        if not name:
            return "¿Cómo se llama el hábito que quieres crear?"
        return tools.add_habit(name=name)

    def _handle_mark_habit_done(self, text: str) -> str:
        name = self._extract_habit_name(text)
        if not name:
            return "¿Qué hábito quieres marcar como hecho hoy?"
        return tools.mark_habit_done(name=name)

    def _handle_habit_streak(self, text: str) -> str:
        name = self._extract_habit_name(text)
        if not name:
            return "¿De qué hábito quieres saber la racha?"
        return tools.habit_streak(name=name)

    def _handle_log_study_session(self, text: str) -> str:
        slots = self._extract_study_session(text)
        if not slots:
            return (
                "Para registrar una sesión usa: "
                "'estudié [materia] por [minutos] minutos'."
            )
        return tools.log_study_session(subject=slots["subject"], minutes=slots["minutes"])

    def _handle_study_summary(self, text: str) -> str:
        return tools.study_summary()

    def _handle_random_study_tip(self, text: str) -> str:
        return tools.random_study_tip()

    def _handle_help(self, text: str) -> str:
        return prompts.HELP_MESSAGE

    def _handle_greeting(self, text: str) -> str:
        return prompts.GREETING_MESSAGE
