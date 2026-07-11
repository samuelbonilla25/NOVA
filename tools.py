"""
tools.py
--------
Las "herramientas" de Nova: cada función tiene una única
responsabilidad, type hints, docstring y manejo de errores con
try/except. Ninguna función lanza excepciones hacia afuera: siempre
devuelven un string (mensaje para el usuario) o una estructura de datos
segura, y registran errores internos con logging.

Todas las herramientas que necesitan persistencia usan storage.get_data()
para leer/escribir sobre el mismo diccionario compartido (singleton) y
storage.save_data() para persistir en disco.
"""

import logging
import random
from datetime import datetime, date, timedelta
from typing import Dict, List, Optional

import config
import storage

logger = logging.getLogger(config.ASSISTANT_NAME)

# Caracteres permitidos en expresiones matemáticas para calculate().
_ALLOWED_CALC_CHARS = set("0123456789+-*/(). %")

_DIAS_ES = {
    "Monday": "lunes", "Tuesday": "martes", "Wednesday": "miércoles",
    "Thursday": "jueves", "Friday": "viernes", "Saturday": "sábado",
    "Sunday": "domingo",
}

_MESES_ES = {
    "January": "enero", "February": "febrero", "March": "marzo",
    "April": "abril", "May": "mayo", "June": "junio", "July": "julio",
    "August": "agosto", "September": "septiembre", "October": "octubre",
    "November": "noviembre", "December": "diciembre",
}

_STUDY_TIPS: List[str] = [
    "Divide tus sesiones de estudio en bloques de 25 minutos con 5 de descanso (técnica Pomodoro).",
    "Explica en voz alta lo que acabas de aprender, como si le enseñaras a alguien más.",
    "Repasa el material justo antes de dormir: ayuda a consolidar la memoria.",
    "Alterna entre materias distintas en una misma sesión (intercalado) en vez de estudiar una sola por horas.",
    "Haz preguntas de práctica en lugar de solo releer tus apuntes.",
    "Estudia en el mismo lugar cada vez para crear una asociación mental con concentrarte.",
    "Toma descansos activos: camina o estírate en lugar de revisar el celular.",
    "Resume cada tema en tus propias palabras después de estudiarlo.",
]


# ---------------------------------------------------------------------
# 1. Fecha y hora
# ---------------------------------------------------------------------

def get_current_datetime() -> str:
    """Devuelve la fecha y hora actual del sistema en formato legible."""
    try:
        now = datetime.now()
        dia_es = _DIAS_ES.get(now.strftime("%A"), now.strftime("%A"))
        mes_es = _MESES_ES.get(now.strftime("%B"), now.strftime("%B"))
        return (
            f"Hoy es {dia_es} {now.day} de {mes_es} de {now.year}, "
            f"son las {now.strftime('%H:%M')}."
        )
    except Exception as exc:  # pragma: no cover - improbable
        logger.error("Error obteniendo fecha/hora: %s", exc)
        return "No pude obtener la fecha y hora actual."


# ---------------------------------------------------------------------
# 2. Calculadora
# ---------------------------------------------------------------------

def calculate(expression: str) -> str:
    """Evalúa una expresión aritmética simple de forma segura.

    Solo permite dígitos, operadores +-*/(). y espacios/porcentaje.
    Usa eval() con builtins deshabilitados como capa extra de seguridad.

    Args:
        expression: expresión matemática en texto, ej. "12 * (3 + 4)".

    Returns:
        Un mensaje con el resultado, o un mensaje de error claro.
    """
    if not expression or not expression.strip():
        return "No recibí ninguna expresión para calcular."

    cleaned = expression.strip()
    invalid_chars = set(cleaned) - _ALLOWED_CALC_CHARS
    if invalid_chars:
        return (
            f"La expresión contiene caracteres no permitidos: "
            f"{''.join(sorted(invalid_chars))}"
        )

    try:
        result = eval(cleaned, {"__builtins__": {}}, {})
    except ZeroDivisionError:
        return "Error: no se puede dividir entre cero."
    except (SyntaxError, TypeError, NameError) as exc:
        logger.warning("Expresión inválida '%s': %s", cleaned, exc)
        return "No pude interpretar esa expresión matemática."
    except Exception as exc:  # pragma: no cover - defensivo
        logger.error("Error inesperado calculando '%s': %s", cleaned, exc)
        return "Ocurrió un error inesperado al calcular."

    return f"El resultado es: {result}"


# ---------------------------------------------------------------------
# 3-6. Flashcards
# ---------------------------------------------------------------------

def add_flashcard(question: str, answer: str, deck: str = config.DEFAULT_DECK) -> str:
    """Crea una tarjeta de estudio (pregunta/respuesta) dentro de un mazo.

    Args:
        question: texto de la pregunta.
        answer: texto de la respuesta.
        deck: nombre del mazo donde se guarda la tarjeta.
    """
    try:
        question = (question or "").strip()
        answer = (answer or "").strip()
        deck = (deck or config.DEFAULT_DECK).strip() or config.DEFAULT_DECK

        if not question or not answer:
            return "Necesito una pregunta y una respuesta para crear la flashcard."

        data = storage.get_data()
        data["flashcards"].setdefault(deck, [])
        data["flashcards"][deck].append({"question": question, "answer": answer})
        storage.save_data()
        return f"Flashcard agregada al mazo '{deck}': {question}"
    except Exception as exc:
        logger.error("Error agregando flashcard: %s", exc)
        return "No pude agregar la flashcard."


def list_flashcards(deck: Optional[str] = None) -> str:
    """Lista las flashcards existentes, opcionalmente filtradas por mazo."""
    try:
        data = storage.get_data()
        flashcards: Dict[str, List[dict]] = data["flashcards"]

        if deck:
            deck = deck.strip()
            cards = flashcards.get(deck, [])
            if not cards:
                return f"El mazo '{deck}' no tiene flashcards todavía."
            lines = [f"Flashcards del mazo '{deck}':"]
            for i, card in enumerate(cards, start=1):
                lines.append(f"  {i}. {card['question']}")
            return "\n".join(lines)

        if not flashcards or all(len(v) == 0 for v in flashcards.values()):
            return "Todavía no tienes ninguna flashcard. ¡Crea una con 'crea una flashcard: pregunta | respuesta'!"

        lines = ["Todas tus flashcards:"]
        for deck_name, cards in flashcards.items():
            if not cards:
                continue
            lines.append(f"  Mazo '{deck_name}':")
            for i, card in enumerate(cards, start=1):
                lines.append(f"    {i}. {card['question']}")
        return "\n".join(lines)
    except Exception as exc:
        logger.error("Error listando flashcards: %s", exc)
        return "No pude listar las flashcards."


def quiz_me(deck: str = config.DEFAULT_DECK) -> str:
    """Elige una flashcard al azar de un mazo y muestra solo la pregunta."""
    try:
        deck = (deck or config.DEFAULT_DECK).strip() or config.DEFAULT_DECK
        data = storage.get_data()
        cards = data["flashcards"].get(deck, [])
        if not cards:
            return f"El mazo '{deck}' está vacío, no hay preguntas para el quiz."
        card = random.choice(cards)
        return f"Pregunta ({deck}): {card['question']}"
    except Exception as exc:
        logger.error("Error generando quiz: %s", exc)
        return "No pude generar el quiz."


def reveal_answer(question_fragment: str) -> str:
    """Busca una flashcard cuya pregunta contenga el fragmento dado y
    muestra su respuesta."""
    try:
        fragment = (question_fragment or "").strip().lower()
        if not fragment:
            return "Dime qué parte de la pregunta quieres buscar."

        data = storage.get_data()
        for deck_name, cards in data["flashcards"].items():
            for card in cards:
                if fragment in card["question"].lower():
                    return f"Respuesta: {card['answer']}"
        return f"No encontré ninguna flashcard cuya pregunta contenga '{question_fragment}'."
    except Exception as exc:
        logger.error("Error revelando respuesta: %s", exc)
        return "No pude buscar la respuesta."


# ---------------------------------------------------------------------
# 7-9. Hábitos
# ---------------------------------------------------------------------

def add_habit(name: str) -> str:
    """Crea un nuevo hábito a seguir. Si ya existe, avisa en vez de
    duplicarlo."""
    try:
        name = (name or "").strip()
        if not name:
            return "Necesito un nombre para crear el hábito."

        data = storage.get_data()
        if name in data["habits"]:
            return f"El hábito '{name}' ya existe."

        data["habits"][name] = {"done_dates": []}
        storage.save_data()
        return f"Hábito '{name}' creado. ¡A por ello!"
    except Exception as exc:
        logger.error("Error creando hábito: %s", exc)
        return "No pude crear el hábito."


def mark_habit_done(name: str) -> str:
    """Marca un hábito como completado hoy. Evita marcarlo dos veces el
    mismo día."""
    try:
        name = (name or "").strip()
        if not name:
            return "Necesito saber qué hábito marcar."

        data = storage.get_data()
        habit = data["habits"].get(name)
        if habit is None:
            return f"El hábito '{name}' no existe. Créalo primero con 'crea el hábito {name}'."

        today_str = date.today().isoformat()
        if today_str in habit["done_dates"]:
            return f"Ya habías marcado '{name}' como hecho hoy. ¡Sigue así!"

        habit["done_dates"].append(today_str)
        storage.save_data()
        return f"¡Hábito '{name}' marcado como hecho hoy! 🎉"
    except Exception as exc:
        logger.error("Error marcando hábito: %s", exc)
        return "No pude marcar el hábito."


def habit_streak(name: str) -> str:
    """Calcula cuántos días consecutivos, contando hacia atrás desde hoy,
    se ha marcado un hábito como hecho."""
    try:
        name = (name or "").strip()
        if not name:
            return "Necesito saber de qué hábito quieres la racha."

        data = storage.get_data()
        habit = data["habits"].get(name)
        if habit is None:
            return f"El hábito '{name}' no existe."

        done_dates = set(habit["done_dates"])
        if not done_dates:
            return f"El hábito '{name}' todavía no tiene ningún día marcado."

        streak = 0
        current = date.today()
        while current.isoformat() in done_dates:
            streak += 1
            current = current - timedelta(days=1)

        if streak == 0:
            return f"Tu racha de '{name}' está en 0 (no lo has marcado hoy)."
        if streak == 1:
            return f"Tu racha de '{name}' es de 1 día consecutivo."
        return f"Tu racha de '{name}' es de {streak} días consecutivos."
    except Exception as exc:
        logger.error("Error calculando racha: %s", exc)
        return "No pude calcular la racha del hábito."


# ---------------------------------------------------------------------
# 10-11. Sesiones de estudio
# ---------------------------------------------------------------------

def log_study_session(subject: str, minutes) -> str:
    """Registra minutos estudiados de una materia con timestamp.

    Valida que `minutes` sea un número positivo antes de guardar.
    """
    try:
        subject = (subject or "").strip()
        if not subject:
            return "Necesito saber qué materia estudiaste."

        try:
            minutes_value = float(minutes)
        except (TypeError, ValueError):
            return "Los minutos deben ser un número."

        if minutes_value <= 0:
            return "Los minutos estudiados deben ser un número positivo."

        data = storage.get_data()
        data["sessions"].append({
            "subject": subject,
            "minutes": minutes_value,
            "timestamp": datetime.now().isoformat(),
        })
        storage.save_data()
        return f"Registrado: {int(minutes_value)} min de {subject}."
    except Exception as exc:
        logger.error("Error registrando sesión de estudio: %s", exc)
        return "No pude registrar la sesión de estudio."


def study_summary() -> str:
    """Devuelve el total de minutos estudiados por materia, ordenado de
    mayor a menor."""
    try:
        data = storage.get_data()
        sessions = data["sessions"]
        if not sessions:
            return "Todavía no has registrado ninguna sesión de estudio."

        totals: Dict[str, float] = {}
        for session in sessions:
            subject = session.get("subject", "desconocido")
            totals[subject] = totals.get(subject, 0) + session.get("minutes", 0)

        ordered = sorted(totals.items(), key=lambda item: item[1], reverse=True)
        lines = ["Resumen de estudio (minutos por materia):"]
        for subject, total_minutes in ordered:
            lines.append(f"  {subject}: {int(total_minutes)} min")
        return "\n".join(lines)
    except Exception as exc:
        logger.error("Error generando resumen de estudio: %s", exc)
        return "No pude generar el resumen de estudio."


# ---------------------------------------------------------------------
# 12. Consejo de estudio aleatorio
# ---------------------------------------------------------------------

def random_study_tip() -> str:
    """Devuelve un consejo de estudio aleatorio de una lista local fija."""
    try:
        return f"Consejo de estudio: {random.choice(_STUDY_TIPS)}"
    except Exception as exc:  # pragma: no cover - improbable
        logger.error("Error obteniendo consejo de estudio: %s", exc)
        return "No pude obtener un consejo de estudio en este momento."
