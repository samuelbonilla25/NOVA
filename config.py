"""
config.py
---------
Configuración central de Nova: rutas de archivos, nombre del asistente
y constantes usadas por el resto de los módulos.

Mantener todas las rutas y "números mágicos" aquí evita que estén
dispersos por el código y facilita cambiarlos en un solo lugar.
"""

import os

# Nombre del asistente, usado en prompts y logs.
ASSISTANT_NAME: str = "Nova"

# Directorio base del proyecto (donde vive este archivo).
BASE_DIR: str = os.path.dirname(os.path.abspath(__file__))

# Archivo de datos persistentes (flashcards, hábitos, sesiones de estudio).
DATA_FILE: str = os.path.join(BASE_DIR, "study.json")

# Archivo de log de la aplicación.
LOG_FILE: str = os.path.join(BASE_DIR, "nova.log")

# Cantidad máxima de mensajes que Agent conserva en el historial en memoria.
MAX_HISTORY: int = 50

# Mazo (deck) de flashcards por defecto cuando el usuario no especifica uno.
DEFAULT_DECK: str = "general"

# Nivel de logging por defecto.
LOG_LEVEL: str = "INFO"
