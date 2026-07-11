"""
prompts.py
----------
Mensajes fijos de personalidad de Nova: bienvenida, ayuda, saludo y
fallback. Centralizar el texto aquí facilita cambiar el "tono" del
asistente sin tocar la lógica en agent.py.
"""

import config

WELCOME_MESSAGE: str = (
    f"¡Hola! Soy {config.ASSISTANT_NAME} 🤖📚, tu compañera de estudio local.\n"
    "Puedo ayudarte con flashcards, hábitos de estudio, sesiones de estudio, "
    "cálculos rápidos y más — todo sin conexión a internet.\n"
    "Escribe 'ayuda' para ver lo que puedo hacer, o 'salir' para terminar."
)

HELP_MESSAGE: str = (
    f"Esto es lo que {config.ASSISTANT_NAME} puede hacer:\n"
    "  • Fecha y hora: '¿qué hora es?'\n"
    "  • Calculadora: 'calcula 12 * 7' o simplemente '12 * 7'\n"
    "  • Flashcards:\n"
    "      - Crear: 'crea una flashcard: pregunta | respuesta'\n"
    "      - Listar: 'mis flashcards' o 'tarjetas de [mazo]'\n"
    "      - Quiz: 'tómame un quiz de [mazo]'\n"
    "      - Revelar: 'cuál es la respuesta de [fragmento]'\n"
    "  • Hábitos:\n"
    "      - Crear: 'crea el hábito [nombre]'\n"
    "      - Marcar: 'hoy hice [hábito]'\n"
    "      - Racha: 'cuál es mi racha de [hábito]'\n"
    "  • Estudio:\n"
    "      - Registrar sesión: 'estudié [materia] por [minutos] minutos'\n"
    "      - Resumen: 'resumen de estudio'\n"
    "  • Consejo de estudio: 'dame un tip para estudiar'\n"
    "  • 'salir' para terminar la conversación."
)

GREETING_MESSAGE: str = (
    f"¡Hola de nuevo! Soy {config.ASSISTANT_NAME}. ¿En qué te ayudo hoy? "
    "(escribe 'ayuda' si necesitas ver las opciones)"
)

FALLBACK_MESSAGE: str = (
    "No estoy segura de haber entendido eso 🤔. "
    "Escribe 'ayuda' para ver todo lo que puedo hacer."
)

GOODBYE_MESSAGE: str = f"¡Hasta luego! {config.ASSISTANT_NAME} sigue guardando tu progreso. 👋"
