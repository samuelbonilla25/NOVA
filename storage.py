"""
storage.py
----------
Capa de persistencia de Nova. Guarda y carga los datos de estudio
(flashcards, hábitos, sesiones de estudio) en un archivo JSON
(config.DATA_FILE).

Usa un patrón singleton a nivel de módulo: la primera vez que se pide
la data (get_data) se carga desde disco y se cachea en una variable de
módulo (_cache). Todas las llamadas posteriores, sin importar si vienen
de agent.py o tools.py, devuelven la MISMA referencia al diccionario en
memoria, por lo que ambos módulos siempre ven el mismo estado y no se
pisan entre sí al guardar. Cada modificación se persiste con save_data.
"""

import json
import os
import logging
from typing import Any, Dict, Optional

import config

logger = logging.getLogger(config.ASSISTANT_NAME)

# Caché de módulo (singleton). None hasta que se carga por primera vez.
_cache: Optional[Dict[str, Any]] = None

# Estructura por defecto de los datos de estudio.
_DEFAULT_DATA: Dict[str, Any] = {
    "flashcards": {},   # {deck_name: [{"question": str, "answer": str}, ...]}
    "habits": {},        # {habit_name: {"done_dates": [ "YYYY-MM-DD", ...]}}
    "sessions": [],       # [{"subject": str, "minutes": int, "timestamp": str}]
}


def _load_from_disk() -> Dict[str, Any]:
    """Lee study.json desde disco. Si no existe o está corrupto, devuelve
    una estructura de datos por defecto (nunca lanza excepción hacia afuera).
    """
    if not os.path.exists(config.DATA_FILE):
        return json.loads(json.dumps(_DEFAULT_DATA))  # copia profunda simple

    try:
        with open(config.DATA_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
        # Aseguramos que existan todas las claves esperadas, por si el
        # archivo fue creado con una versión anterior del esquema.
        for key, default_value in _DEFAULT_DATA.items():
            if key not in data:
                data[key] = json.loads(json.dumps(default_value))
        return data
    except (json.JSONDecodeError, OSError) as exc:
        logger.error("No se pudo leer %s (%s). Se usará data por defecto.",
                     config.DATA_FILE, exc)
        return json.loads(json.dumps(_DEFAULT_DATA))


def get_data() -> Dict[str, Any]:
    """Devuelve la referencia única (singleton) al diccionario de datos.

    Si es la primera llamada del proceso, carga desde disco. En llamadas
    subsecuentes devuelve el mismo objeto en memoria, garantizando que
    agent.py y tools.py compartan siempre el mismo estado.
    """
    global _cache
    if _cache is None:
        _cache = _load_from_disk()
    return _cache


def save_data() -> bool:
    """Persiste el estado actual del singleton en disco.

    Devuelve True si se guardó correctamente, False si ocurrió un error
    (nunca lanza excepción hacia afuera).
    """
    global _cache
    if _cache is None:
        # No hay nada cargado todavía; no hay nada que guardar.
        return True
    try:
        with open(config.DATA_FILE, "w", encoding="utf-8") as f:
            json.dump(_cache, f, ensure_ascii=False, indent=2)
        return True
    except OSError as exc:
        logger.error("No se pudo guardar %s (%s).", config.DATA_FILE, exc)
        return False


def reset_cache_for_tests() -> None:
    """Utilidad SOLO para pruebas: fuerza a que la próxima llamada a
    get_data() vuelva a leer desde disco en lugar de usar la caché.
    """
    global _cache
    _cache = None
