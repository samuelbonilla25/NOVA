"""
intents.py
----------
Motor de detección de intención basado en PUNTUACIÓN (no en cadenas de
if/elif). Cada intención se registra con register_intent(name, keywords,
patterns, weight). Al recibir un texto, detect_intent(text) calcula un
puntaje por cada intención registrada (según cuántas keywords aparecen y
cuántos patrones de regex hacen match) y devuelve el nombre de la
intención con mayor puntaje, o None si todas las intenciones puntúan 0.
"""

import re
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Pattern


@dataclass
class Intent:
    """Representa una intención registrada: su nombre, palabras clave,
    patrones de regex y el peso que aporta cada match."""
    name: str
    keywords: List[str] = field(default_factory=list)
    patterns: List[Pattern] = field(default_factory=list)
    weight: float = 1.0


# Registro global de intenciones: nombre -> Intent
_REGISTRY: Dict[str, Intent] = {}


def register_intent(
    name: str,
    keywords: Optional[List[str]] = None,
    patterns: Optional[List[str]] = None,
    weight: float = 1.0,
) -> None:
    """Registra una nueva intención en el motor.

    Args:
        name: identificador único de la intención (ej. "datetime").
        keywords: lista de palabras/frases (en minúsculas) cuya
            presencia en el texto suma puntos.
        patterns: lista de expresiones regulares (strings); cada match
            suma puntos. Se compilan con re.IGNORECASE.
        weight: puntos que aporta cada keyword o patrón que haga match.
    """
    compiled_patterns = [re.compile(p, re.IGNORECASE) for p in (patterns or [])]
    _REGISTRY[name] = Intent(
        name=name,
        keywords=[k.lower() for k in (keywords or [])],
        patterns=compiled_patterns,
        weight=weight,
    )


def _score_intent(intent: Intent, text_lower: str) -> float:
    """Calcula el puntaje de una intención dada para un texto (ya en
    minúsculas)."""
    score = 0.0
    for kw in intent.keywords:
        if kw in text_lower:
            score += intent.weight
    for pattern in intent.patterns:
        if pattern.search(text_lower):
            score += intent.weight
    return score


def detect_intent(text: str) -> Optional[str]:
    """Devuelve el nombre de la intención con mayor puntaje para `text`,
    o None si ninguna intención registrada obtiene puntaje > 0.

    En caso de empate, se conserva la primera intención registrada que
    alcanzó ese puntaje (orden estable de registro).
    """
    if not text:
        return None

    text_lower = text.lower().strip()
    best_name: Optional[str] = None
    best_score = 0.0

    for name, intent in _REGISTRY.items():
        score = _score_intent(intent, text_lower)
        if score > best_score:
            best_score = score
            best_name = name

    return best_name if best_score > 0 else None


def clear_registry() -> None:
    """Limpia el registro de intenciones. Útil para pruebas."""
    _REGISTRY.clear()


def registered_intents() -> List[str]:
    """Devuelve la lista de nombres de intenciones registradas."""
    return list(_REGISTRY.keys())


# ---------------------------------------------------------------------
# Registro de todas las intenciones de Nova
# ---------------------------------------------------------------------

def setup_default_intents() -> None:
    """Registra todas las intenciones que Nova reconoce. Se llama una
    vez al iniciar la aplicación (desde agent.py)."""
    clear_registry()

    register_intent(
        "datetime",
        keywords=["qué hora es", "que hora es", "qué fecha es", "que fecha es",
                  "fecha de hoy", "hora actual"],
        patterns=[r"\bhora\b.*\bes\b", r"\bfecha\b.*\bes\b"],
    )

    register_intent(
        "calculate",
        keywords=["calcula", "cuánto es", "cuanto es", "resuelve"],
        patterns=[
            r"\d+\s*[\+\-\*/%]\s*\d+",  # "número operador número" suelto
            r"calcula\s+.+",
        ],
    )

    register_intent(
        "add_flashcard",
        keywords=["crea una flashcard", "agrega una tarjeta", "nueva flashcard",
                   "crear flashcard", "agregar flashcard", "crea flashcard"],
        patterns=[r"flashcard.*:.*\|", r"tarjeta.*:.*\|"],
        weight=1.2,
    )

    register_intent(
        "list_flashcards",
        keywords=["mis flashcards", "mis tarjetas", "lista de flashcards",
                   "lista de tarjetas"],
        patterns=[r"tarjetas de\s+\w+", r"flashcards de\s+\w+"],
    )

    register_intent(
        "quiz_me",
        keywords=["tómame un quiz", "tomame un quiz", "hazme una pregunta",
                   "hazme un quiz", "quiz de"],
        patterns=[r"\bquiz\b"],
    )

    register_intent(
        "reveal_answer",
        keywords=["cuál es la respuesta", "cual es la respuesta",
                   "revela la respuesta", "revela respuesta", "muéstrame la respuesta"],
        patterns=[r"respuesta de\s+.+"],
        weight=1.1,
    )

    register_intent(
        "add_habit",
        keywords=["quiero seguir el hábito", "quiero seguir el habito",
                   "crea el hábito", "crea el habito", "crear hábito",
                   "nuevo hábito", "nuevo habito", "agregar hábito"],
        patterns=[r"h[aá]bito[s]?\s*:?\s*\w+"],
    )

    register_intent(
        "mark_habit_done",
        keywords=["hoy hice", "marca el hábito", "marca el habito",
                   "marcar hábito", "ya hice", "completé el hábito", "complete el habito"],
        patterns=[r"marca(r)?\s+.*h[aá]bito"],
        weight=1.2,
    )

    register_intent(
        "habit_streak",
        keywords=["cuál es mi racha", "cual es mi racha", "racha de", "mi racha"],
        patterns=[r"\bracha\b"],
    )

    register_intent(
        "log_study_session",
        keywords=["registra sesión de estudio", "registra sesion de estudio",
                   "registrar sesión", "registrar sesion"],
        patterns=[r"estudi[eé]\s+.+\s+por\s+\d+\s*min"],
        weight=1.2,
    )

    register_intent(
        "study_summary",
        keywords=["resumen de estudio", "cuánto he estudiado", "cuanto he estudiado",
                   "resumen de mis sesiones"],
        patterns=[r"resumen.*estudio"],
    )

    register_intent(
        "random_study_tip",
        keywords=["consejo de estudio", "dame un tip", "dame un consejo",
                   "tip para estudiar", "consejo para estudiar"],
        patterns=[r"\btip\b.*estudi"],
    )

    register_intent(
        "help",
        keywords=["ayuda", "help", "qué puedes hacer", "que puedes hacer"],
        weight=1.0,
    )

    register_intent(
        "greeting",
        keywords=["hola", "buenas", "buenos días", "buenos dias",
                   "buenas tardes", "buenas noches", "hey"],
        weight=0.8,
    )
